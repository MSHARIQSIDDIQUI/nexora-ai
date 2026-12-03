import unittest
import sqlite3
from io import BytesIO
from zipfile import ZipFile
from docx import Document
from openpyxl import load_workbook
from crm import CRM, Customer, Opportunity
from crm_quote import CRMQuote, quotation
from crm_report import crm_report
from crm_backup import export_backup, restore_backup
from crm_export import crm_starter

class CRMDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.crm=CRM(self.db)
        self.key=self.crm.add_customer(Customer(name="=1+1",company="Synthetic"))
        self.crm.add_opportunity(Opportunity(customer_id=self.key,title="=2+2",amount="123.45"))
        self.crm.set_custom_fields(self.key,{"Location":"Demo"})
    def tearDown(self): self.db.close()
    def test_backup(self):
        b=export_backup(self.crm)
        self.crm.update_customer(self.key,Customer(name="Changed"))
        restore_backup(self.crm,b)
        self.assertEqual(self.crm.customers()[0]["name"],"=1+1")
        self.assertEqual(self.crm.custom_fields(self.key),{"Location":"Demo"})
        self.assertEqual(self.crm.pipeline()[0]["amount"],"123.45")
        b.opportunities[0].customer_id="missing"
        with self.assertRaises(ValueError): restore_backup(self.crm,b)
        self.assertEqual(self.crm.pipeline()[0]["amount"],"123.45")
    def test_report(self):
        w=load_workbook(BytesIO(crm_report(self.crm)))
        self.assertEqual(w["Pipeline"]["D2"].value,123.45)
        self.assertEqual(w["Opportunities"]["A2"].data_type,"s")
        self.assertEqual(w["Opportunities"]["B2"].data_type,"s")
    def test_documents(self):
        b=CRMQuote(customer_id=self.key,reference="DEMO-1",checkout={"lines":[{"sku":"Service","quantity":2,"unit_price":"20"}],"discount":"10","tax_rate":"15","shipping":"10"})
        for invoice in (False,True):
            d=Document(BytesIO(quotation(self.crm,b,invoice)))
            content=" ".join(p.text for p in d.paragraphs)
            self.assertIn("51.40",content)
            self.assertIn("Draft invoice" if invoice else "Quotation",content)
    def test_archive(self):
        with ZipFile(BytesIO(crm_starter())) as z:
            self.assertIsNone(z.testzip())
            self.assertIn("crm_backup.py",z.namelist())
            self.assertFalse(any(n.endswith(".sqlite3") for n in z.namelist()))
