"""Bounded single-currency double-entry journal and static trial balance."""
import csv
import io
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

CURRENCIES={"USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"}
HEADERS=["entry_id","date","account","description","debit","credit"]

def amount(value):
    if not re.fullmatch(r"\d{1,9}(?:\.\d{1,2})?",value):
        raise ValueError("Amounts must be nonnegative decimal values, at most two decimal places")
    return int(Decimal(value)*100)

def parse_journal(source):
    if not isinstance(source,str) or not source or len(source.encode("utf-8"))>1_000_000:
        raise ValueError("Supply a journal CSV of at most 1 MB")
    reader=csv.reader(io.StringIO(source.removeprefix("\ufeff"),newline=""),strict=True)
    if next(reader,None)!=HEADERS:raise ValueError("Use exact journal header: "+",".join(HEADERS))
    entries=defaultdict(lambda:[0,0]); dates={}; balances=defaultdict(lambda:[0,0]); rows=[]
    for i,raw in enumerate(reader,2):
        if len(rows)>=5000:raise ValueError("Maximum 5,000 journal lines")
        if len(raw)!=6:raise ValueError(f"Row {i}: expected six fields")
        entry,day,account,description,debit,credit=[v.strip() for v in raw]
        if not entry or len(entry)>80 or not account or len(account)>160 or len(description)>500:
            raise ValueError(f"Row {i}: invalid reference, account or description")
        if any(any(ord(c)<32 and c not in "\t\n\r" for c in v) for v in (entry,account,description)):
            raise ValueError(f"Row {i}: unsupported control character")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",day) or not 1900<=date.fromisoformat(day).year<=2100:
            raise ValueError(f"Row {i}: invalid date")
        d,c=amount(debit),amount(credit)
        if (d>0)==(c>0):raise ValueError(f"Row {i}: exactly one side must be positive")
        if entry in dates and dates[entry]!=day:raise ValueError(f"Row {i}: entry date differs across lines")
        dates[entry]=day
        for k in range(2):
            value=(d,c)[k];entries[entry][k]+=value;balances[account][k]+=value
        rows.append((entry,day,account,description,d,c))
    if not rows:raise ValueError("Journal has no transactions")
    if any(d!=c for d,c in entries.values()):raise ValueError("One or more journal entries are unbalanced")
    if len(balances)>500:raise ValueError("Maximum 500 distinct account labels")
    return rows,balances

def journal_workbook(source,currency):
    if currency not in CURRENCIES:raise ValueError("Unsupported currency")
    rows,balances=parse_journal(source)
    wb=Workbook();info=wb.active;info.title="Instructions"
    for line in ["Journal and trial balance — "+currency,"Computed from the supplied journal only. Static numeric results; regenerate after corrections.","Each entry must balance. Include opening entries where required. Account labels are exact, case-sensitive.","No bank reconciliation, account classification, tax, accrual adjustments or financial statement certification.","Review journal completeness, duplicate transactions and accounting treatment before use."]:
        info.append([line])
    info.column_dimensions["A"].width=105
    j=wb.create_sheet("Journal");j.append(HEADERS)
    for entry,day,account,description,d,c in rows:
        j.append([entry,day,account,description,d/100,c/100])
        for col in range(1,5):j.cell(j.max_row,col).data_type="s"
    t=wb.create_sheet("Trial Balance");t.append(["Account","Debit movements","Credit movements","Debit balance","Credit balance"])
    totals=[0,0,0,0]
    for account,(d,c) in sorted(balances.items()):
        values=[d,c,max(d-c,0),max(c-d,0)]
        t.append([account,*[v/100 for v in values]]);t.cell(t.max_row,1).data_type="s"
        totals=[a+b for a,b in zip(totals,values)]
    t.append(["TOTAL",*[v/100 for v in totals]])
    for sheet,widths,money_start in [(j,[22,16,30,55,20,20],5),(t,[35,22,22,22,22],2)]:
        sheet.freeze_panes="A2";sheet.sheet_view.showGridLines=False
        sheet.auto_filter.ref=sheet.dimensions if sheet is j else f"A1:E{sheet.max_row-1}"
        for col,width in enumerate(widths,1):
            sheet.column_dimensions[get_column_letter(col)].width=width
            cell=sheet.cell(1,col);cell.font=Font(bold=True,color="FFFFFF");cell.fill=PatternFill("solid",fgColor="24354B")
        for row in sheet.iter_rows(min_row=2,min_col=money_start):
            for cell in row:cell.number_format='#,##0.00;[Red](#,##0.00)'
    for cell in t[t.max_row]:cell.font=Font(bold=True)
    out=io.BytesIO();wb.save(out);return out.getvalue()

def inspect_journal(w,check,blocked):
    required={"Instructions","Journal","Trial Balance"}
    ok=required<=set(w.sheetnames);check("Journal workbook sheets",ok,"Required journal and trial balance sheets")
    if not ok:return
    j=w["Journal"];t=w["Trial Balance"]
    if j.max_row>5001 or t.max_row>502 or j.max_column!=6 or t.max_column!=5:raise ValueError("Journal inspection bounds exceeded")
    # Independently accumulate integer cents from actual serialized worksheet cells.
    def cents(v):
        if isinstance(v,bool) or not isinstance(v,(int,float)):raise ValueError("Expected numeric amount")
        n=Decimal(str(v))*100
        if not n.is_finite() or n<0 or n!=n.to_integral_value():raise ValueError("Invalid numeric amount")
        return int(n)
    entries={};accounts={};valid=True;dates={}
    rows=list(j.values)
    if list(rows[0])!=HEADERS:raise ValueError("Unexpected journal header")
    for entry,day,account,description,debit,credit in rows[1:]:
        if not all(isinstance(v,str) for v in (entry,day,account)) or not entry or not account:raise ValueError("Invalid journal identity")
        d,c=cents(debit),cents(credit)
        if (d>0)==(c>0) or (entry in dates and dates[entry]!=day):valid=False
        dates[entry]=day
        entries[entry]=entries.get(entry,0)+d-c
        old=accounts.get(account,(0,0));accounts[account]=(old[0]+d,old[1]+c)
    check("Double-entry journal reconciliation",valid and bool(entries) and all(v==0 for v in entries.values()),f"{len(entries)} entry IDs; {sum(v!=0 for v in entries.values())} unbalanced")
    actual=list(t.values)
    expected={a:(d,c,max(d-c,0),max(c-d,0)) for a,(d,c) in accounts.items()}
    seen={};matches=True
    for account,*values in actual[1:-1]:
        if account in seen:matches=False
        seen[account]=tuple(cents(x) for x in values)
    total=tuple(sum(v[i] for v in expected.values()) for i in range(4))
    matches=matches and seen==expected and actual[-1][0]=="TOTAL" and tuple(cents(x) for x in actual[-1][1:])==total
    check("Trial balance reconciliation",matches and total[0]==total[1] and total[2]==total[3],f"{len(expected)} accounts recomputed; debit and credit movement totals compared")
    blocked("Journal source and accounting review","Compare with the original approved journal, review currency, duplicate entries, account coding, opening balances and completeness. Not bank reconciliation or certified financial statements.")
