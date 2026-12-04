from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation

def inventory_template(capacity: int = 50) -> bytes:
    if type(capacity) is not int or not 1 <= capacity <= 500:
        raise ValueError("Capacity must be 1–500")
    wb = Workbook()
    info = wb.active
    info.title = "Instructions"
    for line in ["Nexora Inventory — blank template", "Enter unique SKUs, product names, opening stock and reorder levels on Inventory.", "Enter receipts and issues in Transactions as nonnegative whole quantities.", "Use only existing SKUs. Review negative stock and duplicate SKU warnings.", "Capacity: "+str(capacity)+" products; 2000 transaction rows.", "Enter a current unit cost in Inventory column I. Valuation = stock × current unit cost (not FIFO or weighted average).", "Dashboard summarizes stock, alerts and valuation. Blank costs are treated as zero; review missing-cost count.", "Formulas calculate in Excel; do not overwrite formula columns E:H or J:K."]:
        info.append([line])
    info.column_dimensions["A"].width = 110
    inv = wb.create_sheet("Inventory")
    tx = wb.create_sheet("Transactions")
    inv.append(["SKU","Product","Opening","Reorder level","Received","Issued","Stock","Alert","Unit cost","Stock value","Cost check"])
    tx.append(["Date","SKU","Type","Quantity"])
    for r in range(2,capacity+2):
        inv.cell(r,5,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Receipt"))')
        inv.cell(r,6,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Issue"))')
        inv.cell(r,7,f'=IF(A{r}="","",C{r}+E{r}-F{r})')
        inv.cell(r,8,f'=IF(A{r}="","",IF(COUNTIF(A$2:A${capacity+1},A{r})>1,"DUPLICATE SKU",IF(G{r}<0,"NEGATIVE STOCK",IF(G{r}<=D{r},"REORDER","OK"))))')
        inv.cell(r,10,f'=IF(A{r}="","",G{r}*I{r})')
        inv.cell(r,11,f'=IF(A{r}="","",IF(ISNUMBER(I{r}),"OK","MISSING COST"))')
        inv.cell(r,9).number_format='#,##0.00'
        inv.cell(r,10).number_format='#,##0.00'
    cost=DataValidation(type="decimal",operator="greaterThanOrEqual",formula1=0,showErrorMessage=True,errorStyle="stop")
    inv.add_data_validation(cost); cost.add(f"I2:I{capacity+1}")
    inv.conditional_formatting.add(f"H2:H{capacity+1}",FormulaRule(formula=['AND(H2<>"",H2<>"OK")'],fill=PatternFill("solid",fgColor="FFC7CE")))
    inv.conditional_formatting.add(f"K2:K{capacity+1}",FormulaRule(formula=['K2="MISSING COST"'],fill=PatternFill("solid",fgColor="FFC7CE")))
    dash=wb.create_sheet("Dashboard")
    dash.append(["Metric","Value"])
    end=capacity+1
    for label,formula in [
        ("Products",f'=COUNTA(Inventory!A2:A{end})'),
        ("Units in stock",f'=SUM(Inventory!G2:G{end})'),
        ("Stock valuation",f'=SUM(Inventory!J2:J{end})'),
        ("Reorder alerts",f'=COUNTIF(Inventory!H2:H{end},"REORDER")'),
        ("Negative stock",f'=COUNTIF(Inventory!H2:H{end},"NEGATIVE STOCK")'),
        ("Duplicate SKU rows",f'=COUNTIF(Inventory!H2:H{end},"DUPLICATE SKU")'),
        ("Missing unit costs",f'=COUNTIF(Inventory!K2:K{end},"MISSING COST")')]:
        dash.append([label,formula])
    dash["B4"].number_format='#,##0.00'
    chart=BarChart(); chart.title="Stock alerts"
    chart.add_data(Reference(dash,min_col=2,min_row=5,max_row=8))
    chart.set_categories(Reference(dash,min_col=1,min_row=5,max_row=8))
    dash.add_chart(chart,"D2")
    dv=DataValidation(type="list",formula1='"Receipt,Issue"',showErrorMessage=True)
    tx.add_data_validation(dv)
    dv.add("C2:C2001")
    for ws, area in [(inv,f"C2:D{capacity+1}"),(tx,"D2:D2001")]:
        n=DataValidation(type="whole",operator="greaterThanOrEqual",formula1=0,showErrorMessage=True)
        ws.add_data_validation(n)
        n.add(area)
    for ws in [inv,tx,dash]:
        ws.freeze_panes="A2"
        for cell in ws[1]:
            cell.font=Font(bold=True,color="FFFFFF")
            cell.fill=PatternFill("solid",fgColor="302653")
            ws.column_dimensions[cell.column_letter].width=22
    inv.auto_filter.ref=f"A1:K{capacity+1}"
    tx.auto_filter.ref="A1:D2001"
    out=BytesIO()
    wb.save(out)
    return out.getvalue()
