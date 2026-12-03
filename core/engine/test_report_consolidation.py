import io
import unittest
from openpyxl import load_workbook
from report_consolidation import build_report

HEADER = "product,quantity,unit_price,unit_cost\n"
class ReportTrial(unittest.TestCase):
    def test_reconciliation(self):
        w=load_workbook(io.BytesIO(build_report([HEADER+"A,10,12.50,8.25\n",HEADER+"B,3,100,60\n"])))
        self.assertEqual([c.value for c in w["Summary"][4]],["Total",2,425,262.5,162.5])
        self.assertEqual(w["Transactions"].max_row,3)
    def test_formula_as_text(self):
        w=load_workbook(io.BytesIO(build_report([HEADER+"=1+1,1,2,1\n"])))
        self.assertEqual(w["Transactions"]["B2"].data_type,"s")
    def test_invalid_input(self):
        for files in ([],[HEADER+"A,-1,2,1\n"],["wrong\n1\n"]):
            with self.assertRaises(ValueError):
                build_report(files)
