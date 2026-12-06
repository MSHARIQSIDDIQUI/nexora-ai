import re
import unittest
from base64 import b64encode
from io import BytesIO
from zipfile import ZipFile

from openpyxl import load_workbook

from artifact_qa import inspect_artifact
from test_artifact_qa import _hardened_inventory


def _extended_dashboard_with_nested_chart():
    workbook = load_workbook(BytesIO(_hardened_inventory(100)), data_only=False)
    dashboard = workbook["Dashboard"]
    dashboard["A9"] = "Invalid unit costs"
    dashboard["B9"] = '=COUNTIF(Inventory!K2:K101,"INVALID COST")'
    dashboard["A10"] = "Transaction errors"
    dashboard["B10"] = '=SUM(COUNTIF(Transactions!E2:E2001,"MISSING SKU"),COUNTIF(Transactions!E2:E2001,"UNKNOWN SKU"),COUNTIF(Transactions!E2:E2001,"DUPLICATE SKU"),COUNTIF(Transactions!E2:E2001,"INVALID TYPE"),COUNTIF(Transactions!E2:E2001,"INVALID QTY"),COUNTIF(Transactions!E2:E2001,"INVALID DATE"))'
    dashboard["A11"] = "Data quality"
    dashboard["B11"] = '=IF(SUM(B6:B10)>0,"REVIEW REQUIRED","OK")'
    output = BytesIO()
    workbook.save(output)
    workbook.close()

    rewritten = BytesIO()
    with ZipFile(BytesIO(output.getvalue()), "r") as source, ZipFile(rewritten, "w") as target:
        for item in source.infolist():
            name = item.filename
            raw = source.read(name)
            if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                raw = re.sub(br'<dimension ref="[^"]+"\s*/>', b"", raw)
            if name == "xl/drawings/_rels/drawing1.xml.rels":
                raw = raw.replace(b'Target="/xl/charts/chart1.xml"', b'Target="/xl/drawings/charts/chart1.xml"')
            if name == "[Content_Types].xml":
                raw = raw.replace(b'PartName="/xl/charts/chart1.xml"', b'PartName="/xl/drawings/charts/chart1.xml"')
            if name == "xl/charts/chart1.xml":
                name = "xl/drawings/charts/chart1.xml"
            target.writestr(name, raw)
    return rewritten.getvalue()


class InventoryDashboardCompatibilityTests(unittest.TestCase):
    def test_extended_dashboard_and_nested_chart_are_supported(self):
        data = _extended_dashboard_with_nested_chart()
        result = inspect_artifact("inventory", 100, b64encode(data).decode())
        checks = {item["requirement"]: item["status"] for item in result["checks"]}
        self.assertEqual(checks["Dashboard formulas and chart"], "Pass", result)
        self.assertEqual(checks["Restricted inventory formula calculation scenarios"], "Pass", result)
        self.assertEqual(checks["Stock, alert and valuation formula contract"], "Pass", result)
        self.assertEqual(checks["Transaction validation formula contract"], "Pass", result)
        self.assertNotIn("Fail", checks.values())
        self.assertEqual(checks["Actual Excel recalculation and interaction"], "Blocked")

    def test_modified_extended_dashboard_formula_is_rejected(self):
        data = _extended_dashboard_with_nested_chart()
        workbook = load_workbook(BytesIO(data), data_only=False)
        workbook["Dashboard"]["B10"] = "=1"
        output = BytesIO()
        workbook.save(output)
        workbook.close()
        result = inspect_artifact("inventory", 100, b64encode(output.getvalue()).decode())
        checks = {item["requirement"]: item["status"] for item in result["checks"]}
        self.assertEqual(checks["Dashboard formulas and chart"], "Fail", result)
        self.assertEqual(checks["Restricted inventory formula calculation scenarios"], "Fail", result)


if __name__ == "__main__":
    unittest.main()
