import unittest, base64, io, zipfile
from artifact_qa import inspect_artifact
from openpyxl import Workbook
from docx import Document

def inspect(kind,data):
    return inspect_artifact(kind,None,base64.b64encode(data).decode())

class ExternalArtifactTests(unittest.TestCase):
    def test_workbook(self):
        w=Workbook(); w.active["A1"]="Synthetic"; w.active["A2"]="=1+2"; b=io.BytesIO(); w.save(b)
        r=inspect("external_xlsx",b.getvalue())
        self.assertFalse(any(c["status"]=="Fail" for c in r["checks"]))
        self.assertTrue(any(c["status"]=="Blocked" for c in r["checks"]))
    def test_docx(self):
        d=Document();d.add_paragraph("Synthetic document");b=io.BytesIO();d.save(b)
        self.assertFalse(any(c["status"]=="Fail" for c in inspect("external_docx",b.getvalue())["checks"]))
    def test_pdf(self):
        r=inspect("external_pdf",b"%PDF-1.4\n%%EOF")
        self.assertTrue(any(c["status"]=="Blocked" for c in r["checks"]))
    def test_zip(self):
        for name,expected in [("README.md","Blocked"),("../bad","Fail")]:
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:z.writestr(name,"Synthetic")
            self.assertTrue(any(c["status"]==expected for c in inspect("external_zip",b.getvalue())["checks"]))

    def test_formula_scan(self):
        w=Workbook();w.active["A1"]="=#REF!";w.active["A2"]="#DIV/0!";b=io.BytesIO();w.save(b)
        r=inspect("external_xlsx",b.getvalue())
        self.assertTrue(any(c["requirement"]=="Formula reference and stored-error scan" and c["status"]=="Fail" for c in r["checks"]))
    def test_data_formats(self):
        for kind,data,failed in [
            ("external_csv",b"id,name\n1,A\n2,B",False),
            ("external_csv",b"id,name\n1",True),
            ("external_csv",b"id,ID\n1,2",True),
            ("external_json",b'{"id":1}',False),
            ("external_json",b'{"id":1,"id":2}',True),
            ("external_json",b'{"id":NaN}',True),
        ]:
            with self.subTest(kind=kind,data=data):
                r=inspect(kind,data)
                self.assertEqual(any(c["status"]=="Fail" for c in r["checks"]),failed)
                if not failed:self.assertTrue(any(c["status"]=="Blocked" for c in r["checks"]))
