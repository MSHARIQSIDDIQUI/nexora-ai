import unittest
from website import WebsiteInput, compose, website_zip
from zipfile import ZipFile
from io import BytesIO

class CallLinkTests(unittest.TestCase):
    def fixture(self,**kwargs):
        return WebsiteInput(brief={"business":"Synthetic fixture"},approved=True,preset="corporate",title="Call our team",description="Synthetic QA",contact="Contact us",services=[{"title":"Service","description":"Fixture"}],**kwargs)
    def test_call_link_in_export(self):
        with ZipFile(BytesIO(website_zip(self.fixture(call_number="+12025550123")))) as z:
            self.assertIsNone(z.testzip())
            self.assertIn('href="tel:+12025550123"',z.read("index.html").decode())
    def test_invalid_phone_values(self):
        for n in ("javascript:alert(1)","+1\" onclick=\"x","123","++12345678"):
            with self.subTest(number=n):
                with self.assertRaises(ValueError):
                    self.fixture(call_number=n)
    def test_existing_contact_unchanged(self):
        html,_,_=compose(self.fixture())
        self.assertIn("<p>Contact us</p>",html)
        self.assertNotIn("href=\"tel:",html)
