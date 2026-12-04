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

    def test_word_document_intelligence(self):
        d=Document();d.add_heading("Synthetic report",0);d.add_paragraph("TODO: review");d.add_table(rows=1,cols=2);b=io.BytesIO();d.save(b)
        checks={c["requirement"]:c["status"] for c in inspect("external_docx",b.getvalue())["checks"]}
        self.assertEqual(checks["Document content inventory"],"Pass")
        self.assertEqual(checks["Explicit page geometry"],"Pass")
        self.assertEqual(checks["Potential unfinished text"],"Blocked")
    def test_pdf_page_rendering(self):
        import sys
        if not sys.platform.startswith("linux"): self.skipTest("Linux bounded worker required")
        from reportlab.pdfgen import canvas
        b=io.BytesIO();c=canvas.Canvas(b);c.drawString(72,700,"Synthetic test report");c.showPage();c.showPage();c.save()
        result=inspect("external_pdf",b.getvalue())
        checks={c["requirement"]:c["status"] for c in result["checks"]}
        self.assertEqual(checks["PDF parsing and rendering"],"Pass",result)
        self.assertEqual(checks["Potential visually blank PDF pages"],"Blocked")
        self.assertEqual(checks["Pages without extractable text"],"Blocked")
        self.assertEqual(checks["PDF rendering and content"],"Blocked")
        self.assertNotIn("Fail",checks.values())
        fake=inspect("external_pdf",b"%PDF-1.4\n%%EOF")
        self.assertTrue(any(c["requirement"]=="PDF parsing and rendering" and c["status"]=="Fail" for c in fake["checks"]))

    def test_imported_website_package(self):
        for broken in (False,True):
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:
                z.writestr("index.html",'<html lang="en"><head><title>Fixture</title><meta name="description" content="Test"><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="/assets/style.css"></head><body><main><h1>Fixture</h1><a href="/about/#target">About</a></main></body></html>')
                z.writestr("about/index.html",'<html lang="en"><head><title>About</title><meta name="description" content="Test"><meta name="viewport" content="width=device-width"></head><body><main><h1 id="target">About</h1></main></body></html>')
                z.writestr("assets/style.css","body {background:url('"+("missing.png" if broken else "image.png")+"')}")
                z.writestr("assets/image.png",b"fixture")
            checks={c["requirement"]:c["status"] for c in inspect("external_zip",b.getvalue())["checks"]}
            self.assertEqual(checks["Local website links and assets"],"Fail" if broken else "Pass")
            self.assertEqual(checks["Imported website browser behavior"],"Blocked")

    def test_imported_presentation(self):
        ns='http://schemas.openxmlformats.org/presentationml/2006/main'
        a='http://schemas.openxmlformats.org/drawingml/2006/main'
        r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
        rel='http://schemas.openxmlformats.org/package/2006/relationships'
        for broken in (False,True):
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:
                z.writestr("[Content_Types].xml","<Types/>")
                z.writestr("ppt/presentation.xml",f'<p:presentation xmlns:p="{ns}" xmlns:r="{r}"><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst><p:sldSz cx="1000" cy="1000"/></p:presentation>')
                z.writestr("ppt/_rels/presentation.xml.rels",f'<Relationships xmlns="{rel}"><Relationship Id="rId1" Type="{r}/slide" Target="slides/slide1.xml"/></Relationships>')
                if not broken:z.writestr("ppt/slides/slide1.xml",f'<p:sld xmlns:p="{ns}" xmlns:a="{a}"><p:cSld><p:spTree><p:sp><p:spPr><a:xfrm><a:off x="900" y="0"/><a:ext cx="200" cy="200"/></a:xfrm></p:spPr><p:txBody><a:p><a:r><a:t>TODO</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:sld>')
            checks={c["requirement"]:c["status"] for c in inspect("external_pptx",b.getvalue())["checks"]}
            self.assertEqual(checks["Presentation slide relationships"],"Fail" if broken else "Pass")
            if not broken:
                self.assertEqual(checks["Potential unfinished slide text"],"Blocked")
                self.assertEqual(checks["Potential off-slide objects"],"Blocked")
                self.assertEqual(checks["Presentation visual and functional review"],"Blocked")

    def test_source_static_checks(self):
        for invalid in (False,True):
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:
                z.writestr("README.md","Synthetic fixture")
                z.writestr("app.py","def broken(:" if invalid else "def add(a,b):\n    return a+b\n")
                z.writestr("tests/test_app.py","import unittest\n")
                z.writestr("package.json",'{"scripts":{"test":"example"}}')
            for kind in ("source","external_zip"):
                checks={c["requirement"]:c["status"] for c in inspect(kind,b.getvalue())["checks"]}
                self.assertEqual(checks["Python syntax and JSON manifest parsing"],"Fail" if invalid else "Pass")
                self.assertEqual(checks["Software functional tests and dependency review"],"Blocked")
