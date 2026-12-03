import unittest
from io import BytesIO
from zipfile import ZipFile
from website import WebsiteInput, compose, website_zip
from multipage import MultiPageInput, multipage_zip
from website_qa import audit_html
from design_intelligence import catalog

class WebsiteReleaseTests(unittest.TestCase):
    def sample(self,preset="corporate"):
        return WebsiteInput(brief={"business":"Synthetic test business"},approved=True,preset=preset,title="Test website",description="Example description",contact="Example contact",services=[{"title":"Service","description":"Example"}])
    def test_all_presets(self):
        for p in catalog():
            with self.subTest(preset=p["id"]):
                html,css,warnings=compose(self.sample(p["id"]))
                self.assertIn("<h1>Test website</h1>",html)
                self.assertIn("@media",css)
                self.assertFalse(any(c["status"]=="fail" for c in audit_html(html)["checks"]))
    def test_zip(self):
        with ZipFile(BytesIO(website_zip(self.sample()))) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),{"index.html","style.css","README.txt"})
    def test_multipage(self):
        site=MultiPageInput(home=self.sample(),pages=[{"slug":"about","label":"About","title":"About us","sections":[{"heading":"History","body":"Example"}]}])
        with ZipFile(BytesIO(multipage_zip(site))) as z:
            self.assertIsNone(z.testzip())
            self.assertIn("about.html",z.namelist())
            self.assertIn('href="about.html"',z.read("index.html").decode())
            self.assertIn('href="index.html"',z.read("about.html").decode())
    def test_escape(self):
        site=self.sample()
        site.title="<script>alert(1)</script>"
        self.assertNotIn(site.title,compose(site)[0])
    def test_invalid_preset(self):
        with self.assertRaises(ValueError): compose(self.sample("invalid"))
    def test_audit_broken_link(self):
        report=audit_html('<a href="#missing">Broken</a>')
        self.assertTrue(any(c["check"]=="Local fragment links" and c["status"]=="fail" for c in report["checks"]))

if __name__=="__main__": unittest.main()
