"""Synthetic client-style acceptance trials; no client data or external services."""
import unittest
from io import BytesIO
from openpyxl import load_workbook
from report_consolidation import build_report
from seo_audit import audit_seo
from commerce import CheckoutInput, quote

class CommercialRound(unittest.TestCase):
    def test_reporting_three_branches(self):
        header="product,quantity,unit_price,unit_cost\n"
        inputs=[header+"A,10,12.50,8.00\n",header+"B,5,20,12\n",header+"C,3,15,9\n"]
        w=load_workbook(BytesIO(build_report(inputs)))
        self.assertEqual(list(w["Summary"].values)[-1],("Total",3,270,167,103))
        self.assertEqual(w["Transactions"].max_row,4)
        self.assertEqual(w["Transactions"].freeze_panes,"A2")
        with self.assertRaises(ValueError): build_report([header+"A,-1,10,5\n"])
    def test_seo_actionable_report(self):
        r=audit_seo('<html><head><title>Demo</title></head><body><h1>Demo</h1><img src="a.png"><a href="#">Contact</a></body></html>')
        self.assertEqual(len(r["findings"]),12)
        flags={f["check"] for f in r["findings"] if f["status"]=="review"}
        self.assertTrue({"Meta description","Image alternatives","Mobile viewport","Link destinations"}<=flags)
        self.assertTrue(all(o["evidence"] for o in r["opportunities"]))
        self.assertIn("no live crawl",r["scope"])
    def test_checkout_client_pricing(self):
        base={"lines":[{"sku":"A","quantity":2,"unit_price":"30"},{"sku":"B","quantity":1,"unit_price":"40"}],"currency":"GBP","discount":"10","tax_rate":"20","shipping":"5"}
        r=quote(CheckoutInput(**base))
        self.assertEqual((r["subtotal"],r["discount"],r["tax"],r["total"]),("100.00","10.00","18.00","113.00"))
        self.assertEqual(r["payment_status"],"not_processed")
        r=quote(CheckoutInput(**{**base,"tax_mode":"inclusive"}))
        self.assertEqual((r["tax"],r["total"]),("15.00","95.00"))
        with self.assertRaises(ValueError): quote(CheckoutInput(**{**base,"discount":"101"}))
