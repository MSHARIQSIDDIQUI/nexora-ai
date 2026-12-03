import unittest
from processor import sales_summary

HEADER = "product,quantity,unit_price,unit_cost\n"
class SalesTests(unittest.TestCase):
    def test_totals(self):
        self.assertEqual(sales_summary(HEADER+"A,2,10.50,4.25\nB,3,2,1\n"), {"records":2,"revenue":"27.00","cost":"11.50","gross_profit":"15.50"})
    def test_empty(self):
        self.assertEqual(sales_summary(HEADER)["records"],0)
    def test_invalid(self):
        for row in ["A,-1,2,1","A,1,NaN,1","A,1,2","A,1,2,1,extra","A,1.5,2,1"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                sales_summary(HEADER+row)
    def test_header(self):
        with self.assertRaises(ValueError):
            sales_summary("bad,header\n")
if __name__ == "__main__":
    unittest.main()
