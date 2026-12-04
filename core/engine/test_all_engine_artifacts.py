"""Real engine outputs, synthetic client fixtures, no live services."""
import json
import unittest
from base64 import b64encode
from io import BytesIO
from zipfile import ZipFile
from openpyxl import load_workbook
from inventory import inventory_template
from financial import financial_template
from invoice import invoice_template
from website import WebsiteInput, website_zip
from multipage import MultiPageInput, multipage_zip
from documents import document_template
from pdf_reports import pdf_report
from sql_studio import generate_schema
from data_cleaning import clean_csv
from seo_audit import audit_seo
from artifact_qa import inspect_artifact

def sample_site():
    return WebsiteInput(brief={"business":"Synthetic studio"},approved=True,preset="corporate",title="Test website",description="Example description",contact="hello@example.com",services=[{"title":"Service","description":"Example"}])

def inspect(kind,parameter,data):
    return inspect_artifact(kind,parameter,b64encode(data).decode())["checks"]

class AllEngineTests(unittest.TestCase):
    def test_all_ten_real_outputs(self):
        site=sample_site()
        multi=MultiPageInput(home=site,pages=[{"slug":"about","label":"About","title":"About us","description":"Our studio","sections":[{"heading":"History","body":"Example"}]}])
        sections=[("Results","Synthetic test content")]
        jobs=[
            ("inventory",100,inventory_template(100)),
            ("financial",2026,financial_template(2026)),
            ("invoice","PKR",invoice_template("PKR")),
            ("website",None,website_zip(site)),
            ("multipage",None,multipage_zip(multi)),
            ("docx",None,document_template("Report","Synthetic report","QA",sections)),
            ("pdf",None,pdf_report("Report","Synthetic report","QA",sections)),
            ("sql",None,generate_schema([{"name":"customers","columns":[{"name":"id","type":"INTEGER","primary_key":True}]}]).encode()),
            ("clean",None,json.dumps(clean_csv("name,age\nAlice,30\nAlice,30")).encode()),
            ("seo",None,json.dumps(audit_seo("<html><head><title>Example</title></head><body><h1>Example</h1></body></html>")).encode()),
        ]
        for kind,param,data in jobs:
            with self.subTest(kind=kind):
                checks=inspect(kind,param,data)
                self.assertFalse([c for c in checks if c["status"]=="Fail"],checks)
                self.assertTrue(any(c["status"]=="Pass" for c in checks))
                self.assertTrue(any(c["status"]=="Blocked" for c in checks))

    def test_altered_accounting_formula_is_rejected(self):
        for kind,param,data,sheet,cell in [
            ("financial",2026,financial_template(2026),"Monthly Report","D2"),
            ("invoice","USD",invoice_template("USD"),"Invoice","E41")]:
            with self.subTest(kind=kind):
                w=load_workbook(BytesIO(data))
                w[sheet][cell]="=1"
                out=BytesIO();w.save(out);w.close()
                self.assertTrue(any(c["status"]=="Fail" for c in inspect(kind,param,out.getvalue())))

    def test_broken_website_link_is_rejected(self):
        out=BytesIO()
        with ZipFile(out,"w") as z:
            z.writestr("index.html",'<html><head><title>Test</title></head><body><a href="missing.html">Missing</a></body></html>')
        self.assertTrue(any(c["requirement"]=="Local website links and assets" and c["status"]=="Fail" for c in inspect("website",None,out.getvalue())))

    def test_empty_seo_report_is_rejected(self):
        self.assertTrue(any(c["status"]=="Fail" for c in inspect("seo",None,b"{}")))

if __name__=="__main__":
    unittest.main()
