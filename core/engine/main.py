from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from processor import sales_summary

app = FastAPI(title="Nexora Local Engine", version="0.4.0")

class SalesInput(BaseModel):
    csv: str = Field(max_length=1000000)

@app.get("/health")
def health():
    return {"status":"ok","version":"0.4.0","ai_enabled":False}

@app.post("/v1/sales/summary")
def summarize(body: SalesInput):
    try:
        return sales_summary(body.csv)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None

from fastapi.responses import Response
from inventory import inventory_template

@app.get("/v1/inventory/template")
def inventory(capacity: int = 50):
    try:
        data = inventory_template(capacity)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=nexora-inventory.xlsx"})

from financial import financial_template

@app.get("/v1/financial/template")
def financial(year: int):
    try:
        data = financial_template(year)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition":"attachment; filename=nexora-financial.xlsx"})

from invoice import invoice_template

@app.get("/v1/invoice/template")
def invoice(currency: str = "USD"):
    try:
        data = invoice_template(currency)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition":"attachment; filename=nexora-invoice.xlsx"})
