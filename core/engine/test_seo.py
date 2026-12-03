import unittest
from unittest.mock import patch
from seo_audit import audit_seo
from seo_fetch import target, fetch_page

class SEOTests(unittest.TestCase):
    def test_audit(self):
        result=audit_seo('<html lang="en"><head><title>Example</title><meta name="description" content="Example"><meta name="viewport" content="width=device-width"><link rel="canonical" href="https://example.com/"></head><body><h1>Example</h1><img alt="" width="100" height="100"></body></html>')
        self.assertEqual(result["review_count"],0)
    def test_missing(self):
        result=audit_seo('<img src="x"><meta name="robots" content="noindex">')
        self.assertGreater(result["review_count"],0)
        self.assertEqual(next(f for f in result["findings"] if f["check"]=="Robots directives")["status"],"review")
    def test_invalid_urls(self):
        for url in ("http://example.com","https://user@example.com","https://example.com:8443","https://example.com/#x"):
            with self.assertRaises(ValueError): target(url)
    @patch("seo_fetch.socket.getaddrinfo",return_value=[(2,1,6,"",("127.0.0.1",443))])
    def test_private_address(self,mock):
        with self.assertRaises(ValueError): target("https://example.com")
    @patch("seo_fetch.target",return_value=("example.com","93.184.216.34","/"))
    @patch("seo_fetch.retrieve",return_value=("User-agent: *\nDisallow: /","text/plain"))
    def test_robots_denied(self,retrieve_mock,target_mock):
        with self.assertRaises(ValueError): fetch_page("https://example.com/")
        self.assertEqual(retrieve_mock.call_count,1)
    @patch("seo_fetch.target",return_value=("example.com","93.184.216.34","/"))
    @patch("seo_fetch.retrieve",side_effect=[(None,""),("<h1>Example</h1>","text/html")])
    def test_allowed_mock(self,retrieve_mock,target_mock):
        self.assertEqual(fetch_page("https://example.com/"),"<h1>Example</h1>")
    def test_advanced(self):
        result=audit_seo('<a href="#">Link</a><div id="x"></div><div id="x"></div><img alt=""><script src="app.js"></script><script type="application/ld+json">{}</script>')
        checks={f["check"]:f["status"] for f in result["findings"]}
        for name in ("Link destinations","Unique element IDs","Image dimensions","Script loading"):
            self.assertEqual(checks[name],"review")
        self.assertEqual(result["observations"]["json_ld_blocks"],1)
