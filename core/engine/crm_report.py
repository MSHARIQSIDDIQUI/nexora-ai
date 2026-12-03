from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from io import BytesIO
from decimal import Decimal

def crm_report(crm):
    wb=Workbook()
    summary=wb.active
    summary.title="Pipeline"
    summary.append(["Currency","Stage","Opportunities","Estimated value"])
    for p in crm.pipeline():
        summary.append([p["currency"],p["stage"],p["count"],float(Decimal(p["amount"]))])
        summary.cell(summary.max_row,4).number_format='#,##0.00'
    detail=wb.create_sheet("Opportunities")
    detail.append(["Customer","Opportunity","Currency","Estimated value","Stage","Follow-up"])
    for name,title,currency,amount,stage,due in crm.db.execute("SELECT c.name,o.title,o.currency,o.amount_minor,o.stage,o.follow_up FROM opportunities o JOIN customers c ON c.id=o.customer_id ORDER BY o.title,o.id"):
        detail.append([name,title,currency,float(Decimal(amount)/100),stage,due])
        for col in (1,2): detail.cell(detail.max_row,col).data_type="s"
        detail.cell(detail.max_row,4).number_format='#,##0.00'
    for ws in wb:
        ws.freeze_panes="A2"
        ws.auto_filter.ref=ws.dimensions
        for cell in ws[1]:
            cell.font=Font(bold=True,color="FFFFFF")
            cell.fill=PatternFill("solid",fgColor="17365D")
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width=min(60,max(18,max(len(str(c.value or "")) for c in col)+2))
    out=BytesIO()
    wb.save(out)
    return out.getvalue()
