from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

def invoice_template(currency: str = "USD") -> bytes:
    if currency not in ("USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"):
        raise ValueError("Unsupported currency")
    w=Workbook()
    s=w.active
    s.title="Invoice"
    s.merge_cells("A1:E1")
    s["A1"]="INVOICE"
    s["A1"].font=Font(size=26,bold=True,color="302653")
    for row,label in [(3,"Business name"),(4,"Business address"),(5,"Business contact"),(7,"Bill to"),(8,"Client address"),(9,"Invoice number"),(10,"Invoice date"),(11,"Due date")]:
        s.cell(row,1,label)
        s.merge_cells(start_row=row,start_column=2,end_row=row,end_column=5)
    s["B10"].number_format=s["B11"].number_format="yyyy-mm-dd"
    s["A12"]="Currency"; s["B12"]=currency
    for c,v in enumerate(["Item","Description","Quantity","Unit price","Amount"],1):
        cell=s.cell(14,c,v)
        cell.font=Font(bold=True,color="FFFFFF")
        cell.fill=PatternFill("solid",fgColor="302653")
    for r in range(15,35):
        s.cell(r,5,f'=IF(OR(C{r}="",D{r}=""),"",ROUND(C{r}*D{r},2))')
    for r,label,value in [(36,"Subtotal","=SUM(E15:E34)"),(37,"Discount rate",0),(38,"Discount amount","=ROUND(E36*E37,2)"),(39,"Tax rate",0),(40,"Tax amount","=ROUND((E36-E38)*E39,2)"),(41,"Total","=E36-E38+E40"),(42,"Amount paid",0),(43,"Balance due","=E41-E42")]:
        s.cell(r,4,label); s.cell(r,5,value)
    for r in range(15,44):
        s.cell(r,5).number_format="#,##0.00"
    for r in (37,39): s.cell(r,5).number_format="0.00%"
    for r in (41,43):
        for c in (4,5):
            s.cell(r,c).font=Font(bold=True,color="FFFFFF")
            s.cell(r,c).fill=PatternFill("solid",fgColor="302653")
    for area,upper in [("C15:D34",None),("E42",None),("E37",1),("E39",1)]:
        dv=DataValidation(type="decimal",operator="between" if upper else "greaterThanOrEqual",formula1=0,formula2=upper,showErrorMessage=True,errorStyle="stop")
        s.add_data_validation(dv); dv.add(area)
    s["A45"]="Payment instructions / notes"
    s.merge_cells("A46:E48")
    s["A46"].alignment=Alignment(wrap_text=True,vertical="top")
    for col,width in zip("ABCDE",[24,40,14,20,20]): s.column_dimensions[col].width=width
    s.print_area="A1:E48"
    s.sheet_properties.pageSetUpPr.fitToPage=True
    s.page_setup.fitToWidth=1; s.page_setup.fitToHeight=1
    s.sheet_view.showGridLines=False
    info=w.create_sheet("Instructions")
    for line in ["Enter business and client details, dates and up to 20 invoice items.","Use one currency throughout; no currency conversion is performed.","Enter discount and tax rates as percentages, e.g. 10%.","Tax is calculated after discount. Verify local tax rules before use.","Amounts are rounded to two decimals. Negative balance indicates overpayment.","Open in Excel to recalculate. Do not overwrite formula cells."]:
        info.append([line])
    info.column_dimensions["A"].width=105
    out=BytesIO(); w.save(out); return out.getvalue()
