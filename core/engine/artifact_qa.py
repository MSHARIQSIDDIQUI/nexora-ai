"""Bounded inspection of generated artifacts. Never runs uploaded code."""
import base64
import binascii
import csv
import hashlib
import io
import json
import re
import zipfile
import stat
from openpyxl import load_workbook
from docx import Document
from website_qa import audit_html
from datetime import datetime
from urllib.parse import urlsplit, unquote
import posixpath
from html.parser import HTMLParser

KINDS = {"journal","inventory","financial","invoice","website","multipage","docx","pdf","sql","clean","seo","source","external_xlsx","external_docx","external_pdf","external_zip","external_csv","external_json","external_pptx"}

def inspect_artifact(kind, parameter, encoded):
    if kind not in KINDS:
        raise ValueError("Unsupported job kind")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError("Invalid artifact encoding") from None
    if not 0 < len(data) <= 4_000_000:
        raise ValueError("Artifact must be between 1 byte and 4 MB")
    checks = []
    def check(name, ok, actual):
        checks.append({"requirement":name,"status":"Pass" if ok else "Fail","actual":actual})
    def blocked(name, why):
        checks.append({"requirement":name,"status":"Blocked","actual":why})
    def result():
        return {"kind":kind,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
                "checks":checks,"method":"Artifact inspection; no arbitrary code execution. Blocked checks require external evidence."}
    check("Nonempty artifact",True,f"{len(data)} bytes")
    archive = None
    names = set()
    try:
        if kind in {"journal","inventory","financial","invoice","website","multipage","docx","source","external_xlsx","external_docx","external_zip","external_pptx"}:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                entries=z.infolist()
                if len(entries)>500 or sum(x.file_size for x in entries)>24_000_000:
                    raise ValueError("Archive inspection limit exceeded")
                if any(x.flag_bits&1 or x.filename.startswith(("/", "\\")) or ".." in x.filename.replace("\\","/").split("/") for x in entries):
                    raise ValueError("Unsafe archive member")
                names=set(z.namelist())
                if len({n.casefold() for n in z.namelist()}) != len(entries):
                    raise ValueError("Duplicate archive member")
                if any(stat.S_ISLNK(x.external_attr >> 16) or re.match(r"^[A-Za-z]:", x.filename) or "\\" in x.filename for x in entries):
                    raise ValueError("Unsafe archive member type or path")
                if kind in {"journal","inventory","financial","invoice","docx","external_xlsx","external_docx"} and any("vbaproject" in n.lower() or n.lower().startswith(("xl/embeddings/","word/embeddings/","xl/activex/","word/activex/")) for n in names):
                    raise ValueError("Unexpected active or embedded Office content")
                check("Archive integrity",z.testzip() is None,f"{len(entries)} ZIP entries read and CRC checked")
            if kind=="external_pptx":
                from presentation_checks import inspect_presentation
                inspect_presentation(data,names,check,blocked)
            elif kind=="external_zip":
                if "index.html" in names:
                    html=sorted(n for n in names if n.lower().endswith((".html",".htm")))
                    _website_checks(data,names,html,check,blocked)
                    blocked("Imported website browser behavior","Website candidate detected from root index.html. Test reviewed scripts, navigation, responsive layout and forms in an isolated browser before delivery.")
                from software_checks import is_source_candidate, inspect_source
                if is_source_candidate(names):inspect_source(data,names,check,blocked)
                blocked("Archive contents and functionality","Archive paths and CRC were inspected; files were not extracted or executed. Review contents and test in an isolated environment.")
            elif kind=="source":
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    from source_bundle import SourceBundle, package_source
                    files=[{"path":n,"content":z.read(n).decode("utf-8")} for n in z.namelist()]
                    package_source(SourceBundle(files=files))
                    check("Source bundle structure",True,f"{len(files)} UTF-8 files validated against source path and size rules")
                    check("Development instructions",any(n.lower()=="readme.md" for n in names),"README.md is required for custom project delivery")
                from software_checks import inspect_source
                from software_checks import is_source_candidate
                if is_source_candidate(names):inspect_source(data,names,check,blocked)
                blocked("Custom application execution and security","Run reviewed source in a disposable external environment. Verify dependencies, functional tests and client requirements; source was not executed.")
            elif kind in {"docx","external_docx"}:
                check("Word document structure",{"word/document.xml","[Content_Types].xml"}<=names,"Required document parts checked")
                doc=Document(io.BytesIO(data))
                paragraphs=[p.text for p in doc.paragraphs if p.text.strip()]
                check("Readable document content",len(paragraphs)>=3 if kind=="docx" else bool(paragraphs or doc.tables),f"{len(paragraphs)} nonempty paragraphs parsed")
                from document_checks import word_checks
                word_checks(data,doc,names,check,blocked)
                blocked("Document content and layout","Review actual document against the brief in a word processor. Pagination, grammar, factual accuracy and client requirements are not certified.")
            elif kind in {"website","multipage"}:
                html=[n for n in names if n.lower().endswith(".html")]
                check("Website entry point","index.html" in names,"HTML files: "+", ".join(sorted(html)[:20]))
                if kind=="multipage":
                    check("Multiple pages",len(html)>=2,f"{len(html)} HTML pages")
                _website_checks(data,names,html,check,blocked)
                blocked("Browser functionality and visual layout","Run reviewed website in an isolated browser; verify links, forms, responsive behavior and client requirements.")
            else:
                if "xl/workbook.xml" not in names:
                    raise ValueError("Missing XLSX workbook part")
                w=load_workbook(io.BytesIO(data),read_only=True,data_only=False,keep_links=False)
                try:
                    check("Workbook opens",True,"Sheets: "+", ".join(w.sheetnames))
                    if kind=="external_xlsx":
                        check("Workbook contains worksheets",bool(w.sheetnames),f"{len(w.sheetnames)} worksheets parsed; not a native template contract")
                        from external_checks import workbook_checks
                        workbook_checks(data,names,check,blocked)
                        blocked("Workbook calculation and client functionality","Open in a trusted spreadsheet environment; verify formulas, recalculation, external links, input validation and client requirements. No formulas executed.")
                    elif kind=="journal":
                        from journal import inspect_journal
                        inspect_journal(w,check,blocked)
                    elif kind=="inventory":
                        _inventory_checks(w,names,parameter,check,blocked)
                    elif kind=="financial":
                        required={"Transactions","Budget","Monthly Report","Instructions"}
                        ok=required<=set(w.sheetnames)
                        check("Financial sheets",ok,"Required transaction, budget and reporting sheets inspected")
                        if ok:
                            rows=list(w["Monthly Report"].iter_rows(min_row=2,max_row=14,max_col=6,values_only=True))
                            _financial_checks(rows,parameter,check)
                            check("Financial year",len(rows)>0 and getattr(rows[0][0],"year",None)==parameter,"First reporting month: "+str(rows[0][0]))
                        blocked("Financial calculation accuracy","Excel recalculation and client-specific accounting review required.")
                    else:
                        ok={"Invoice","Instructions"}<=set(w.sheetnames)
                        check("Invoice sheets",ok,"Invoice and instructions sheets checked")
                        if ok:
                            sheet=w["Invoice"]
                            check("Requested currency",sheet["B12"].value==parameter,str(sheet["B12"].value))
                            rows=list(sheet.iter_rows(min_row=15,max_row=43,min_col=5,max_col=5,values_only=True))
                            _invoice_checks(rows,check)
                        blocked("Invoice calculation accuracy","Excel recalculation and client tax/discount rules require review.")
                finally:
                    w.close()
        elif kind in {"pdf","external_pdf"}:
            check("PDF signature and end marker",data.startswith(b"%PDF-") and b"%%EOF" in data[-2048:],"Header and end marker inspected; not a full PDF parser")
            blocked("PDF rendering and content","Review every rendered page at full size, compare content against the brief, and verify accessibility and layout. Low-resolution rendering is not a visual quality certification.")
            from document_checks import pdf_checks
            pdf_checks(data,check,blocked)
        elif kind in {"external_csv","external_json"}:
            from external_checks import data_checks
            data_checks(kind,data,check,blocked)
        elif kind=="sql":
            source=data.decode("utf-8")
            check("SQL schema text",bool(re.search(r"\bCREATE\s+TABLE\b",source,re.I)),"CREATE TABLE statement presence checked")
            blocked("SQL execution and constraints","Execute reviewed schema in an isolated disposable database; no uploaded SQL was executed.")
        else:
            obj=json.loads(data)
            check("JSON object",isinstance(obj,dict),"JSON parsed")
            if kind=="clean" and isinstance(obj,dict):
                rows=list(csv.reader(io.StringIO(obj.get("cleaned_csv","")),strict=True))
                check("CSV row count and widths",bool(rows) and obj.get("output_rows")==len(rows)-1 and all(len(row)==len(rows[0]) for row in rows),"Exported CSV parsed; "+str(max(0,len(rows)-1))+" data rows")
                check("Row accounting",isinstance(obj.get("input_rows"),int) and isinstance(obj.get("output_rows"),int) and obj.get("input_rows")==obj.get("output_rows")+obj.get("duplicates_removed",-1),"Input/output/removed counts compared")
                blocked("Source data accuracy","Compare against original client CSV and requested transformations.")
            elif kind=="seo":
                _seo_checks(obj,check)
                blocked("SEO findings and scope","Review findings against supplied HTML; no live crawl or ranking validation performed.")
    except Exception as exc:
        check("Artifact inspection completed",False,"Inspection rejected or failed: "+type(exc).__name__)
    return result()

def _has_chart_part(names):
    # Excel libraries place chart XML in either of these package locations.
    return any(n.endswith(".xml") and
               (n.startswith("xl/charts/chart") or n.startswith("xl/drawings/charts/chart"))
               for n in names)


def _inventory_checks(w,names,capacity,check,blocked):
    ok={"Inventory","Transactions","Instructions","Dashboard"}<=set(w.sheetnames)
    check("Inventory sheets",ok,"Master, transaction, dashboard and instructions sheets inspected")
    if not ok or type(capacity) is not int or not 1<=capacity<=500:
        check("Requested capacity",False,"Missing sheets or invalid requested capacity")
        return

    # Spreadsheet producers may omit the optional worksheet <dimension> element.
    # In read-only mode OpenPyXL then reports max_row/max_column as None. Recompute
    # dimensions from worksheet XML before relying on those metadata properties.
    for sheet_name in ("Inventory","Transactions","Instructions","Dashboard"):
        w[sheet_name].calculate_dimension(force=True)

    end=capacity+1
    rows=list(w["Inventory"].iter_rows(min_row=1,max_row=end,max_col=11,values_only=True))
    header=("SKU","Product","Opening","Reorder level","Received","Issued","Stock","Alert","Unit cost","Stock value","Cost check")
    check("Product master and capacity",w["Inventory"].max_row==end and len(rows)==end and rows[0]==header,
          f"{len(rows)-1} requested product rows; headers inspected")
    tx=w["Transactions"]
    tx_header=tuple(next(tx.iter_rows(min_row=1,max_row=1,max_col=4,values_only=True)))
    check("Purchase and sales transaction fields",tx_header==("Date","SKU","Type","Quantity"),
          "Receipt/Issue transaction columns inspected")

    # Two deliberately bounded formula families are supported: the original
    # native template and the hardened repaired workbook. Unknown or mixed
    # formulas still fail; the validator does not accept arbitrary expressions.
    formula_columns=(4,5,6,7,9,10)  # zero-based E, F, G, H, J, K
    native_match=True
    hardened_match=True
    mismatches=[]
    for r,row in enumerate(rows[1:],2):
        sku_range="A$2:A$"+str(end)
        native={
            4:f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Receipt"))',
            5:f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Issue"))',
            6:f'=IF(A{r}="","",C{r}+E{r}-F{r})',
            7:f'=IF(A{r}="","",IF(COUNTIF({sku_range},A{r})>1,"DUPLICATE SKU",IF(G{r}<0,"NEGATIVE STOCK",IF(G{r}<=D{r},"REORDER","OK"))))',
            9:f'=IF(A{r}="","",G{r}*I{r})',
            10:f'=IF(A{r}="","",IF(ISNUMBER(I{r}),"OK","MISSING COST"))'}
        escaped=f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(A{r},"~","~~"),"*","~*"),"?","~?")'
        hardened={
            4:f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,{escaped},Transactions!C$2:C$2001,"Receipt",Transactions!E$2:E$2001,"OK"))',
            5:f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,{escaped},Transactions!C$2:C$2001,"Issue",Transactions!E$2:E$2001,"OK"))',
            6:f'=IF(A{r}="","",C{r}+E{r}-F{r})',
            7:f'=IF(A{r}="","",IF(COUNTIF({sku_range},{escaped})>1,"DUPLICATE SKU",IF(G{r}<0,"NEGATIVE STOCK",IF(G{r}<=D{r},"REORDER","OK"))))',
            9:f'=IF(A{r}="","",IF(K{r}="OK",G{r}*I{r},""))',
            10:f'=IF(A{r}="","",IF(ISNUMBER(I{r}),IF(I{r}>=0,"OK","INVALID COST"),"MISSING COST"))'}
        for col in formula_columns:
            value=row[col]
            native_match=native_match and value==native[col]
            hardened_match=hardened_match and value==hardened[col]
            if value not in (native[col],hardened[col]):
                mismatches.append(f"row {r}, column {col+1}")
    formula_contract="native" if native_match else "hardened" if hardened_match else None
    if formula_contract is None and not mismatches:
        mismatches.append("mixed native and hardened formula variants")
    formula_ok=formula_contract is not None
    formula_detail=(f"{capacity*6} formula cells compared; {formula_contract} contract recognized"
                    if formula_ok else
                    f"{capacity*6} formula cells compared; unsupported or mixed formulas: {len(mismatches)}"
                    +("; "+", ".join(mismatches[:8]) if mismatches else ""))
    check("Stock, alert and valuation formula contract",formula_ok,formula_detail)

    tx_contract_ok=False
    if formula_contract=="hardened":
        tx_rows=list(tx.iter_rows(min_row=1,max_row=2001,max_col=5,values_only=True))
        tx_header_ok=bool(tx_rows) and tuple(tx_rows[0])==("Date","SKU","Type","Quantity","Transaction check")
        tx_mismatches=[]
        for r,row in enumerate(tx_rows[1:],2):
            escaped=f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(B{r},"~","~~"),"*","~*"),"?","~?")'
            lookup="Inventory!$A$2:$A$"+str(end)
            count_formula=f'COUNTIF({lookup},{escaped})'
            expected=(f'=IF(COUNTA(A{r}:D{r})=0,"",IF(B{r}="","MISSING SKU",IF({count_formula}=0,"UNKNOWN SKU",'
                      f'IF({count_formula}>1,"DUPLICATE SKU",IF(AND(C{r}<>"Receipt",C{r}<>"Issue"),"INVALID TYPE",'
                      f'IF(NOT(ISNUMBER(D{r})),"INVALID QTY",IF(OR(D{r}<0,MOD(D{r},1)<>0),"INVALID QTY",'
                      f'IF(NOT(ISNUMBER(A{r})),"INVALID DATE",IF(OR(A{r}<1,A{r}>2958465,MOD(A{r},1)<>0),'
                      f'"INVALID DATE","OK")))))))))')
            if len(row)<5 or row[4]!=expected:
                tx_mismatches.append(f"row {r}, column 5")
        tx_contract_ok=tx_header_ok and len(tx_rows)==2001 and not tx_mismatches
        detail=f"2,000 transaction validation formulas compared; mismatches: {len(tx_mismatches)}"
        if not tx_header_ok: detail+="; transaction-check header mismatch"
        if tx_mismatches: detail+="; "+", ".join(tx_mismatches[:8])
        check("Transaction validation formula contract",tx_contract_ok,detail)
    elif formula_contract=="native":
        tx_contract_ok=tx_header==("Date","SKU","Type","Quantity")
        check("Transaction validation formula contract",tx_contract_ok,
              "Base template uses four transaction columns; no transaction-status formula extension is expected.")
    else:
        check("Transaction validation formula contract",False,
              "Not evaluated because the inventory formula family is not recognized.")

    d=list(w["Dashboard"].iter_rows(min_row=2,max_row=8,max_col=2,values_only=True))
    formulas=[f'=COUNTA(Inventory!A2:A{end})',f'=SUM(Inventory!G2:G{end})',f'=SUM(Inventory!J2:J{end})',f'=COUNTIF(Inventory!H2:H{end},"REORDER")',f'=COUNTIF(Inventory!H2:H{end},"NEGATIVE STOCK")',f'=COUNTIF(Inventory!H2:H{end},"DUPLICATE SKU")',f'=COUNTIF(Inventory!K2:K{end},"MISSING COST")']
    dashboard_ok=len(d)==7 and [row[1] for row in d]==formulas and _has_chart_part(names)
    check("Dashboard formulas and chart",dashboard_ok,"Seven summary formulas compared; chart part inspected")

    if formula_contract and dashboard_ok and tx_contract_ok:
        from inventory_calculation import inventory_fixture
        try:
            observations=inventory_fixture(rows,d,capacity)
            check("Restricted inventory formula calculation scenarios",all(ok for ok,_ in observations),
                  "; ".join(description for _,description in observations))
        except (ValueError, TypeError, IndexError, ArithmeticError) as exc:
            check("Restricted inventory formula calculation scenarios",False,
                  "Restricted evaluator failed: "+type(exc).__name__)
    else:
        check("Restricted inventory formula calculation scenarios",False,
              "Supported inventory, transaction and dashboard contracts must match before restricted calculation; no arbitrary formulas executed.")

    check("User instructions",w["Instructions"].max_row>=6,
          "Instructions sheet contains usage guidance; dimensions recalculated from cell data.")
    # Independent arithmetic demonstrates the specification, not execution by Excel.
    cases=[(0,50,20,100,10,30,3000,"OK"),(0,50,45,100,10,5,500,"REORDER"),(0,0,1,100,10,-1,-100,"NEGATIVE STOCK")]
    observed=[]
    for opening,receipts,issues,cost,reorder,stock,value,alert in cases:
        actual_stock=opening+receipts-issues
        actual_value=actual_stock*cost
        actual_alert="NEGATIVE STOCK" if actual_stock<0 else "REORDER" if actual_stock<=reorder else "OK"
        observed.append((actual_stock,actual_value,actual_alert)==(stock,value,alert))
    check("Independent arithmetic scenarios (not Excel)",all(observed),
          "3 reference calculations: 30 units / 3000; 5 / 500 / REORDER; -1 / -100 / NEGATIVE STOCK.")
    blocked("Actual Excel recalculation and interaction",
            "Restricted calculation is not Excel execution. Open a private test copy in trusted Excel; enter SKU TEST-SKU, opening 0, reorder 10, cost 100, receipt 50 and issue 20. Recalculate: stock 30, value 3000, alert OK; change issue to 45: stock 5, value 500, alert REORDER. Verify dashboard, validation dropdowns, save/reopen and record actual results. Do not overwrite the deliverable.")

def _financial_checks(rows,year,check):
    expected=[]
    for r in range(2,14):
        expected.append([f'=SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,"{kind}",Transactions!A$2:A$2001,">="&A{r},Transactions!A$2:A$2001,"<"&DATE(YEAR(A{r}),MONTH(A{r})+1,1))' for kind in ("Income","Expense")]+[f"=B{r}-C{r}",f"=Budget!B{r}-Budget!C{r}",f"=D{r}-E{r}"])
    expected.append([f"=SUM({col}2:{col}13)" for col in "BCDEF"])
    check("Financial reporting formulas",len(rows)==13 and all(list(row[1:])==exp for row,exp in zip(rows,expected)),"65 monthly and annual formula cells compared to contract")
    check("Monthly date sequence",type(year) is int and 1900<=year<=2100 and len(rows)>=12 and all(isinstance(row[0],datetime) and (row[0].year,row[0].month,row[0].day)==(year,i,1) for i,row in enumerate(rows[:12],1)),"All twelve reporting months compared")

def _invoice_checks(rows,check):
    expected={r:f'=IF(OR(C{r}="",D{r}=""),"",ROUND(C{r}*D{r},2))' for r in range(15,35)}
    expected.update({36:"=SUM(E15:E34)",38:"=ROUND(E36*E37,2)",40:"=ROUND((E36-E38)*E39,2)",41:"=E36-E38+E40",43:"=E41-E42"})
    check("Invoice formula cells",len(rows)==29 and all(rows[r-15][0]==formula for r,formula in expected.items()),"25 line amount and total formula cells compared to contract")

def _website_checks(data,names,html,check,blocked):
    from website_package_checks import inspect_website
    inspect_website(data,names,html,check,blocked)

def _seo_checks(obj,check):
    if not isinstance(obj,dict):
        check("SEO report structure",False,"Expected a report object");return
    findings=obj.get("findings")
    valid=isinstance(findings,list) and len(findings)==12 and all(isinstance(f,dict) and isinstance(f.get("check"),str) and f.get("status") in ("pass","review") and isinstance(f.get("evidence"),str) and isinstance(f.get("recommendation"),str) for f in findings)
    check("SEO findings and evidence structure",valid,"Expected twelve evidence-backed static HTML checks")
    if valid:
        check("SEO review count",len({f["check"] for f in findings})==12 and obj.get("review_count")==sum(f["status"]=="review" for f in findings),"Unique findings and review count reconciled")
