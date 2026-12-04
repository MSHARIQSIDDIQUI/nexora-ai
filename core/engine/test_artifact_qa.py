import unittest
from io import BytesIO
from base64 import b64encode
from hashlib import sha256
from openpyxl import load_workbook
from inventory import inventory_template
from artifact_qa import inspect_artifact

class ArtifactInspectionTests(unittest.TestCase):
    def test_inventory_generated_bytes_and_formula_contract(self):
        for capacity in (1,100,500):
            with self.subTest(capacity=capacity):
                data=inventory_template(capacity)
                result=inspect_artifact("inventory",capacity,b64encode(data).decode())
                self.assertEqual(result["sha256"],sha256(data).hexdigest())
                self.assertEqual(result["bytes"],len(data))
                checks={c["requirement"]:c["status"] for c in result["checks"]}
                self.assertEqual(checks["Product master and capacity"],"Pass")
                self.assertEqual(checks["Stock, alert and valuation formula contract"],"Pass")
                self.assertEqual(checks["Dashboard formulas and chart"],"Pass")
                self.assertEqual(checks["Restricted inventory formula calculation scenarios"],"Pass",result)
                self.assertEqual(checks["Actual Excel recalculation and interaction"],"Blocked")
                self.assertNotIn("Fail",checks.values())

    def test_formula_regression_detected(self):
        w=load_workbook(BytesIO(inventory_template(100)))
        w["Inventory"]["G50"]="=1"
        out=BytesIO()
        w.save(out)
        w.close()
        checks=inspect_artifact("inventory",100,b64encode(out.getvalue()).decode())["checks"]
        self.assertEqual(next(c["status"] for c in checks if c["requirement"]=="Stock, alert and valuation formula contract"),"Fail")
        self.assertEqual(next(c["status"] for c in checks if c["requirement"]=="Restricted inventory formula calculation scenarios"),"Fail")

    def test_wrong_capacity_rejected(self):
        data=inventory_template(50)
        checks=inspect_artifact("inventory",100,b64encode(data).decode())["checks"]
        self.assertTrue(any(c["status"]=="Fail" for c in checks))

    def test_fake_artifact_is_not_accepted(self):
        result=inspect_artifact("inventory",100,b64encode(b"not an xlsx").decode())
        self.assertTrue(any(c["status"]=="Fail" for c in result["checks"]))
        with self.assertRaises(ValueError):
            inspect_artifact("inventory",100,"not base64!")

if __name__=="__main__":
    unittest.main()
