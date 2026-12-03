import unittest
from io import BytesIO
from openpyxl import load_workbook
from inventory import inventory_template

class InventoryTests(unittest.TestCase):
    def test_workbook_structure(self):
        for n in (1, 50, 500):
            with self.subTest(capacity=n):
                w = load_workbook(BytesIO(inventory_template(n)))
                self.assertEqual(w.sheetnames, ["Instructions","Inventory","Transactions"])
                self.assertEqual(w["Inventory"].max_row,n+1)
                self.assertEqual(w["Inventory"].cell(n+1,7).value,f'=IF(A{n+1}="","",C{n+1}+E{n+1}-F{n+1})')
                self.assertEqual(len(w["Transactions"].data_validations.dataValidation),2)
    def test_invalid_capacity(self):
        for n in (0,501,True,1.5):
            with self.subTest(capacity=n), self.assertRaises(ValueError):
                inventory_template(n)

if __name__ == "__main__":
    unittest.main()
