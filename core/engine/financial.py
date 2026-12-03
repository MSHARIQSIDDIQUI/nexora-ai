from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, Reference

def financial_template(year: int) -> bytes:
    if type(year) is not int or not 1900 <= year <= 9998:
        raise ValueError("Year must be 1900–9998")
    w = Workbook()
    info = w.active
    info.title = "Instructions"
    for line in ["Nexora financial management template", "Use one currency throughout. Enter actual Excel dates and positive amounts.", "Classify transactions as Income or Expense; maximum 2000 rows.", "Enter monthly planned income and expense in Budget.", "This is a management cash-flow-style report, not audited accrual accounts or tax advice.", "Formulas require recalculation in Excel. Do not overwrite formula cells."]:
        info.append([line])
    info.column_dimensions["A"].width=110
    t=w.create_sheet("Transactions")
    t.append(["Date","Type","Category","Amount"])
    b=w.create_sheet("Budget")
    b.append(["Month","Planned income","Planned expense"])
    s=w.create_sheet("Monthly Report")
    s.append(["Month","Income","Expense","Net","Budget net","Variance"])
    from datetime import date
    for m in range(1,13):
        r=m+1
        b.append([date(year,m,1),0,0])
        b.cell(r,1).number_format="mmm yyyy"
        s.cell(r,1,date(year,m,1)).number_format="mmm yyyy"
        for col,kind in [(2,"Income"),(3,"Expense")]:
            s.cell(r,col,f'=SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,"{kind}",Transactions!A$2:A$2001,">="&A{r},Transactions!A$2:A$2001,"<"&DATE(YEAR(A{r}),MONTH(A{r})+1,1))')
        s.cell(r,4,f"=B{r}-C{r}")
        s.cell(r,5,f"=Budget!B{r}-Budget!C{r}")
        s.cell(r,6,f"=D{r}-E{r}")
    s.cell(14,1,"Annual total")
    for col in "BCDEF":
        s[f"{col}14"]=f"=SUM({col}2:{col}13)"
    dv=DataValidation(type="list",formula1='"Income,Expense"',showErrorMessage=True)
    t.add_data_validation(dv); dv.add("B2:B2001")
    for sheet,area in [(t,"D2:D2001"),(b,"B2:C13")]:
        dv=DataValidation(type="decimal",operator="greaterThanOrEqual",formula1=0,showErrorMessage=True)
        sheet.add_data_validation(dv); dv.add(area)
    for sheet in [t,b,s]:
        sheet.freeze_panes="A2"
        for c in sheet[1]:
            c.font=Font(bold=True,color="FFFFFF")
            c.fill=PatternFill("solid",fgColor="302653")
            sheet.column_dimensions[c.column_letter].width=22
    for row in s.iter_rows(min_row=2,min_col=2,max_row=14,max_col=6):
        for c in row: c.number_format='#,##0.00;[Red](#,##0.00)'
    chart=BarChart()
    chart.title="Monthly income and expense"
    chart.add_data(Reference(s,min_col=2,max_col=3,min_row=1,max_row=13),titles_from_data=True)
    chart.set_categories(Reference(s,min_col=1,min_row=2,max_row=13))
    s.add_chart(chart,"H2")
    out=BytesIO(); w.save(out); return out.getvalue()
