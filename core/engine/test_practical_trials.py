import unittest
from io import BytesIO
from openpyxl import load_workbook
from inventory import inventory_template
from processor import sales_summary
from source_bundle import SourceBundle, package_source
from zipfile import ZipFile

class PracticalTrials(unittest.TestCase):
    def test_inventory_template_structure(self):
        wb=load_workbook(BytesIO(inventory_template(50)))
        ws=wb["Inventory"]
        self.assertEqual(ws.max_row,51)
        self.assertEqual(ws["G2"].value,'=IF(A2="","",C2+E2-F2)')
        self.assertIn("REORDER",ws["H51"].value)
        self.assertIn("NEGATIVE STOCK",ws["H51"].value)
        self.assertIn("DUPLICATE SKU",ws["H51"].value)
        self.assertTrue(wb["Transactions"].data_validations.dataValidation)
    def test_sales_reconciliation(self):
        result=sales_summary("product,quantity,unit_price,unit_cost\nA,10,12.50,8.25\nB,3,100,60\nC,0,5,2\n")
        self.assertEqual(result,{"records":3,"revenue":"425.00","cost":"262.50","gross_profit":"162.50"})
    def test_delivery_archive_integrity(self):
        files=[{"path":"index.html","content":"<h1>Example</h1>"},{"path":"NEXORA-acceptance-report.json","content":"{}"},{"path":"NEXORA-client-brief.txt","content":"Example"}]
        data=package_source(SourceBundle(files=files))
        with ZipFile(BytesIO(data)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),{f["path"] for f in files})
            for f in files:self.assertEqual(z.read(f["path"]).decode(),f["content"])
