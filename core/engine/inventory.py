from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

def inventory_template(capacity: int = 50) -> bytes:
    if type(capacity) is not int or not 1 <= capacity <= 500:
        raise ValueError("Capacity must be 1–500")
    wb = Workbook()
    info = wb.active
    info.title = "Instructions"
    for line in ["Nexora Inventory — blank template", "Enter unique SKUs, product names, opening stock and reorder levels on Inventory.", "Enter receipts and issues in Transactions as nonnegative whole quantities.", "Use only existing SKUs. Review negative stock and duplicate SKU warnings.", "Capacity: "+str(capacity)+" products; 2000 transaction rows.", "Formulas calculate in Excel; do not overwrite formula columns."]:
        info.append([line])
    info.column_dimensions["A"].width = 110
    inv = wb.create_sheet("Inventory")
    tx = wb.create_sheet("Transactions")
    inv.append(["SKU","Product","Opening","Reorder level","Received","Issued","Stock","Alert"])
    tx.append(["Date","SKU","Type","Quantity"])
    for r in range(2,capacity+2):
        inv.cell(r,5,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Receipt"))')
        inv.cell(r,6,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,A{r},Transactions!C$2:C$2001,"Issue"))')
        inv.cell(r,7,f'=IF(A{r}="","",C{r}+E{r}-F{r})')
        inv.cell(r,8,f'=IF(A{r}="","",IF(COUNTIF(A$2:A${capacity+1},A{r})>1,"DUPLICATE SKU",IF(G{r}<0,"NEGATIVE STOCK",IF(G{r}<=D{r},"REORDER","OK"))))')
    dv=DataValidation(type="list",formula1='"Receipt,Issue"',showErrorMessage=True)
    tx.add_data_validation(dv)
    dv.add("C2:C2001")
    for ws, area in [(inv,f"C2:D{capacity+1}"),(tx,"D2:D2001")]:
        n=DataValidation(type="whole",operator="greaterThanOrEqual",formula1=0,showErrorMessage=True)
        ws.add_data_validation(n)
        n.add(area)
    for ws in [inv,tx]:
        ws.freeze_panes="A2"
        for cell in ws[1]:
            cell.font=Font(bold=True,color="FFFFFF")
            cell.fill=PatternFill("solid",fgColor="302653")
            ws.column_dimensions[cell.column_letter].width=22
    inv.auto_filter.ref=f"A1:H{capacity+1}"
    tx.auto_filter.ref="A1:D2001"
    out=BytesIO()
    wb.save(out)
    return out.getvalue()
