import unittest
from io import BytesIO
from zipfile import ZipFile
from website import WebsiteInput, compose, website_zip
from website_qa import audit_html

def trial_site():
    return WebsiteInput(brief={"business":"Atelier Vale (fictional)","niche":"interior design","mandatory":["Three services","Contact information","Responsive layout"],"acceptance":["Working internal navigation","Readable text"]},approved=True,preset="luxury-editorial",title="Spaces with a sense of belonging",description="Thoughtful residential interiors, from concept to completion.",contact="hello@example.com",services=[{"title":"Residential design","description":"Considered living spaces."},{"title":"Space planning","description":"Practical and elegant layouts."},{"title":"Material consultation","description":"A cohesive palette of finishes."}],hero="editorial")

class CommercialWebsiteTrial(unittest.TestCase):
    def test_static_quality(self):
        html,css,warnings=compose(trial_site())
        report=audit_html(html)
        self.assertEqual(report["counts"].get("fail",0),0)
        self.assertEqual(report["counts"].get("warning",0),0)
        self.assertIn("hello@example.com",html)
        for name in ("Residential design","Space planning","Material consultation"):
            self.assertIn(name,html)
        self.assertIn("@media",css)
        self.assertTrue(warnings)
    def test_delivery_archive(self):
        with ZipFile(BytesIO(website_zip(trial_site()))) as z:
            self.assertEqual(set(z.namelist()),{"index.html","style.css","README.txt"})
            self.assertIsNone(z.testzip())
            self.assertIn("Working internal navigation",z.read("README.txt").decode())
    def test_low_contrast_rejected(self):
        site=trial_site()
        site.brief.colors={"text":"#ffffff","background":"#ffffff"}
        with self.assertRaises(ValueError):
            compose(site)
