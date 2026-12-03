"""Generate editable CRM quotations using the existing commerce calculation engine."""
from pydantic import BaseModel, Field
from commerce import CheckoutInput, quote
from docx import Document
from io import BytesIO

class CRMQuote(BaseModel):
    customer_id: str
    reference: str = Field(min_length=1,max_length=80)
    terms: str = Field(default="",max_length=4000)
    checkout: CheckoutInput

def quotation(crm,body:CRMQuote,invoice=False):
    customer=crm.db.execute("SELECT name,company,email FROM customers WHERE id=?",(body.customer_id,)).fetchone()
    if customer is None: raise ValueError("Unknown customer")
    totals=quote(body.checkout)
    doc=Document()
    doc.add_heading("Draft invoice" if invoice else "Quotation",0)
    doc.add_paragraph("Reference: "+body.reference)
    doc.add_paragraph("\n".join(x for x in customer if x))
    table=doc.add_table(rows=1,cols=3)
    table.style="Light Shading Accent 1"
    for cell,label in zip(table.rows[0].cells,("Item / SKU","Quantity","Unit price")): cell.text=label
    for line in body.checkout.lines:
        for cell,value in zip(table.add_row().cells,(line.sku,str(line.quantity),str(line.unit_price))): cell.text=value
    doc.add_heading("Calculation summary ("+body.checkout.currency+")",1)
    for key,value in totals.items():
        if key not in ("payment_status","currency"): doc.add_paragraph(str(key).replace("_"," ").capitalize()+": "+str(value))
    doc.add_paragraph("Draft invoice. Payment not recorded; review before issuing." if invoice else "Quotation only. No payment processed.")
    if body.terms:
        doc.add_heading("Terms",1)
        doc.add_paragraph(body.terms)
    stream=BytesIO()
    doc.save(stream)
    return stream.getvalue()
