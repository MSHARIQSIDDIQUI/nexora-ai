import unittest
from data_cleaning import clean_csv

class CleaningTests(unittest.TestCase):
    def test_clean(self):
        r=clean_csv("name,amount\n A ,10\nA,10\nB,\n")
        self.assertEqual(r["output_rows"],2)
        self.assertEqual(r["duplicates_removed"],1)
        self.assertEqual(r["missing_cells"],1)
        self.assertEqual(r["completeness_percent"],75)
        self.assertEqual(r["columns"][1]["mean"],"10")
    def test_preserve_duplicates(self):
        self.assertEqual(clean_csv("a\nx\nx\n",deduplicate=False)["output_rows"],2)
    def test_formula(self):
        self.assertEqual(clean_csv("a\n=1+1\n")["spreadsheet_escaped_cells"],1)
    def test_invalid(self):
        for data in ("a,a\n1,2","a,b\n1",""):
            with self.subTest(data=data), self.assertRaises(ValueError):
                clean_csv(data)
