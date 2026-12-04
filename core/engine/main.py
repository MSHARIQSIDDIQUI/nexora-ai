from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from processor import sales_summary

app = FastAPI(title="Nexora Local Engine", version="0.26.1")

class SalesInput(BaseModel):
    csv: str = Field(max_length=1000000)

@app.get("/health")
def health():
    return {"status":"ok","version":"0.26.1","ai_enabled":False}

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

from journal import journal_workbook
class JournalInput(BaseModel):
    csv: str = Field(min_length=1,max_length=1000000)
    currency: str = Field(max_length=3)

@app.post("/v1/accounting/journal")
def generate_journal(body: JournalInput):
    try:
        data=journal_workbook(body.csv,body.currency)
    except (ValueError, __import__("csv").Error) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
    return Response(data,media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":"attachment; filename=nexora-journal.xlsx"})

from documents import document_template

class DocumentSection(BaseModel):
    heading: str = Field(max_length=200)
    body: str = Field(max_length=20000)

class DocumentInput(BaseModel):
    kind: str = Field(max_length=50)
    title: str = Field(min_length=1,max_length=200)
    author: str = Field(default="",max_length=200)
    sections: list[DocumentSection] = Field(min_length=1,max_length=30)

@app.post("/v1/documents/generate")
def generate_document(body: DocumentInput):
    try:
        data = document_template(body.kind,body.title,body.author,[(s.heading,s.body) for s in body.sections])
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
    return Response(data,media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",headers={"Content-Disposition":"attachment; filename=nexora-document.docx"})

from pdf_reports import pdf_report

@app.post("/v1/pdf/generate")
def generate_pdf(body: DocumentInput):
    try:
        data = pdf_report(body.kind,body.title,body.author,[(s.heading,s.body) for s in body.sections])
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
    return Response(data,media_type="application/pdf",headers={"Content-Disposition":"attachment; filename=nexora-report.pdf"})

from data_cleaning import clean_csv

class CleaningInput(BaseModel):
    csv: str = Field(max_length=1000000)
    trim: bool = True
    deduplicate: bool = True

@app.post("/v1/data/clean")
def clean_data(body: CleaningInput):
    try:
        return clean_csv(body.csv,body.trim,body.deduplicate)
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None

from sql_studio import generate_schema

class ForeignReference(BaseModel):
    table: str = Field(max_length=63)
    column: str = Field(max_length=63)

class SchemaColumn(BaseModel):
    name: str = Field(max_length=63)
    type: str = Field(max_length=10)
    primary_key: bool = False
    nullable: bool = True
    references: ForeignReference | None = None

class SchemaTable(BaseModel):
    name: str = Field(max_length=63)
    columns: list[SchemaColumn] = Field(min_length=1,max_length=50)

class SchemaInput(BaseModel):
    tables: list[SchemaTable] = Field(min_length=1,max_length=30)

@app.post("/v1/sql/schema")
def sql_schema(body: SchemaInput):
    try:
        sql=generate_schema([t.model_dump() for t in body.tables])
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
    return Response(sql,media_type="text/plain",headers={"Content-Disposition":"attachment; filename=nexora-schema.sql"})

from design_intelligence import catalog
from fastapi import Query

@app.get("/v1/design/catalog")
def design_catalog(niche: str = Query(default="",max_length=100)):
    return {"presets":catalog(niche),"method":"curated exact niche matching; not AI-generated"}

from ui_components import component_catalog

@app.get("/v1/design/components")
def design_components():
    return {"components":component_catalog()}

from client_brief import ClientBrief, prepare_brief

@app.post("/v1/design/brief")
def design_brief(brief: ClientBrief):
    return prepare_brief(brief)

from website import WebsiteInput, compose, website_zip
from fastapi import HTTPException, Response

@app.post("/v1/website/compose")
def compose_website(site: WebsiteInput):
    try:
        html,css,warnings=compose(site)
        return {"html":html,"css":css,"warnings":warnings}
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

@app.post("/v1/website/export")
def export_website(site: WebsiteInput):
    try:
        return Response(website_zip(site),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=nexora-website.zip"})
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

from reference_design import ReferenceInput, inspect_reference

@app.post("/v1/design/reference")
def analyze_reference(source: ReferenceInput):
    return inspect_reference(source)

from visual_assets import typography_catalog, visual_catalog

@app.get("/v1/design/typography")
def design_typography():
    return {"pairings":typography_catalog()}

@app.get("/v1/design/assets")
def design_assets():
    return visual_catalog()

from multipage import MultiPageInput, build_pages, multipage_zip

@app.post("/v1/website/multipage/compose")
def compose_multipage(site: MultiPageInput):
    try:
        pages,css,warnings=build_pages(site)
        return {"pages":pages,"css":css,"warnings":warnings}
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

@app.post("/v1/website/multipage/export")
def export_multipage(site: MultiPageInput):
    try:
        return Response(multipage_zip(site),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=nexora-multipage.zip"})
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

from website_qa import AuditInput, audit_html

@app.post("/v1/website/audit")
def audit_website(source: AuditInput):
    return audit_html(source.html)

from source_bundle import SourceBundle, package_source

@app.post("/v1/projects/package")
def package_project(bundle: SourceBundle):
    try:
        return Response(package_source(bundle),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=nexora-project.zip"})
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


from local_ai import LocalAIInput, generate_local
import urllib.error

@app.post("/v1/ai/local/generate")
def local_generate(request: LocalAIInput):
    try:
        return generate_local(request)
    except (OSError, ValueError, urllib.error.URLError):
        raise HTTPException(status_code=503, detail="Local model unavailable or invalid response. Start Ollama and install a suitable model separately.")


from cloud_ai import CloudInput, configured, generate_cloud
import os

@app.get("/v1/ai/cloud/status")
def cloud_status():
    return {"enabled":os.getenv("NEXORA_ENABLE_CLOUD_AI")=="1","configured":configured()}

@app.post("/v1/ai/cloud/generate")
def cloud_generate(request: CloudInput):
    try:
        return generate_cloud(request)
    except PermissionError:
        raise HTTPException(status_code=403,detail="Cloud AI disabled or provider not configured")
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502,detail="Provider request failed; check model, quota and provider configuration. No automatic retry.")

from report_consolidation import build_report
class ReportInput(BaseModel):
    files: list[str] = Field(min_length=1,max_length=20)
@app.post("/v1/reports/consolidate")
def consolidate_report(body: ReportInput):
    try:
        return Response(build_report(body.files),media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None

from catalogue import Catalogue, Selection, price_cart
from commerce import CheckoutInput
class DemoCartInput(BaseModel):
    catalogue: Catalogue
    selections: list[Selection] = Field(min_length=1,max_length=100)
    options: CheckoutInput
@app.post("/v1/commerce/demo-quote")
def demo_cart(body: DemoCartInput):
    try:
        return price_cart(body.catalogue,body.selections,**body.options.model_dump(exclude={"lines"}))
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None

from commerce_export import commerce_export
@app.get("/v1/commerce/starter")
def download_commerce_starter():
    return Response(content=commerce_export(),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=nexora-commerce-starter.zip"})

from crm import CRM, Customer, Opportunity
import sqlite3
from pathlib import Path
from datetime import date
from contextlib import contextmanager

@contextmanager
def local_crm():
    folder=Path.home()/".nexora-local"
    folder.mkdir(mode=0o700,exist_ok=True)
    db=sqlite3.connect(folder/"crm-demo.sqlite3")
    try:
        yield CRM(db)
    except (ValueError,sqlite3.IntegrityError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
    finally:
        db.close()

@app.get("/v1/crm/customers")
def crm_customers(q:str=""):
    with local_crm() as c: return c.customers(q[:254])
@app.post("/v1/crm/customers")
def crm_add_customer(body:Customer):
    with local_crm() as c: return {"id":c.add_customer(body)}
@app.put("/v1/crm/customers/{key}")
def crm_update_customer(key:str,body:Customer):
    with local_crm() as c: c.update_customer(key,body); return {"updated":True}
@app.get("/v1/crm/opportunities")
def crm_opportunities():
    with local_crm() as c: return c.opportunities()
@app.post("/v1/crm/opportunities")
def crm_add_opportunity(body:Opportunity):
    with local_crm() as c: return {"id":c.add_opportunity(body)}
class CRMStage(BaseModel):
    stage:str
@app.put("/v1/crm/opportunities/{key}/stage")
def crm_stage(key:str,body:CRMStage):
    with local_crm() as c: c.change_stage(key,body.stage); return {"updated":True}
@app.get("/v1/crm/summary")
def crm_summary():
    with local_crm() as c: return {"pipeline":c.pipeline(),"due":c.due(date.today())}

from crm_quote import CRMQuote, quotation
@app.post("/v1/crm/quotation")
def crm_quotation(body:CRMQuote):
    with local_crm() as c:
        return Response(quotation(c,body),media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",headers={"Content-Disposition":"attachment; filename=quotation.docx"})

@app.post("/v1/crm/invoice")
def crm_invoice(body:CRMQuote):
    with local_crm() as c:
        return Response(quotation(c,body,invoice=True),media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",headers={"Content-Disposition":"attachment; filename=draft-invoice.docx"})

class CRMFields(BaseModel):
    fields:dict[str,str]
@app.get("/v1/crm/customers/{key}/fields")
def crm_fields(key:str):
    with local_crm() as c: return c.custom_fields(key)
@app.put("/v1/crm/customers/{key}/fields")
def crm_set_fields(key:str,body:CRMFields):
    with local_crm() as c: c.set_custom_fields(key,body.fields); return {"updated":True}

from crm_report import crm_report
@app.get("/v1/crm/report")
def crm_report_download():
    with local_crm() as c:
        return Response(crm_report(c),media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":"attachment; filename=crm-report.xlsx"})

from crm_backup import CRMBackup, export_backup, restore_backup
from typing import Literal
class CRMRestore(BaseModel):
    confirmed:Literal[True]
    backup:CRMBackup
@app.get("/v1/crm/backup")
def crm_backup_download():
    with local_crm() as c:
        return Response(export_backup(c).model_dump_json(),media_type="application/json",headers={"Content-Disposition":"attachment; filename=crm-backup.json"})
@app.post("/v1/crm/restore")
def crm_restore(body:CRMRestore):
    with local_crm() as c: restore_backup(c,body.backup); return {"restored":True}

from crm_export import crm_starter
@app.get("/v1/crm/starter")
def crm_starter_download():
    return Response(crm_starter(),media_type="application/zip",headers={"Content-Disposition":"attachment; filename=nexora-crm-starter.zip"})

from seo_audit import audit_seo
class SEOInput(BaseModel):
    html:str=Field(min_length=1,max_length=500000)
@app.post("/v1/seo/audit")
def seo_audit_endpoint(body:SEOInput):
    try: return audit_seo(body.html)
    except ValueError as exc: raise HTTPException(status_code=422,detail=str(exc)) from None

from seo_fetch import fetch_page
import http.client
class SEOLiveInput(BaseModel):
    url:str=Field(min_length=1,max_length=2048)
    approved:Literal[True]
@app.post("/v1/seo/live")
def seo_live(body:SEOLiveInput):
    try:
        return {"source":body.url,"retrieval":"direct HTTPS","audit":audit_seo(fetch_page(body.url))}
    except (ValueError,OSError,http.client.HTTPException) as exc:
        raise HTTPException(status_code=422,detail=str(exc)[:300]) from None


from artifact_qa import inspect_artifact

class ArtifactInspectionInput(BaseModel):
    kind: str = Field(max_length=20)
    parameter: int | str | None = None
    content_base64: str = Field(min_length=1,max_length=5333336)

@app.post("/v1/artifacts/inspect")
def inspect_generated_artifact(body: ArtifactInspectionInput):
    try:
        return inspect_artifact(body.kind,body.parameter,body.content_base64)
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from None
