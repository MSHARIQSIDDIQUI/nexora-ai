import unittest
from io import BytesIO
from base64 import b64encode
from hashlib import sha256
from openpyxl import load_workbook
from inventory import inventory_template
from artifact_qa import inspect_artifact
import artifact_qa
import external_checks

import re
import zipfile


def _transaction_formula(r,end):
    escaped=f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(B{r},"~","~~"),"*","~*"),"?","~?")'
    lookup="Inventory!$A$2:$A$"+str(end)
    count=f'COUNTIF({lookup},{escaped})'
    return (f'=IF(COUNTA(A{r}:D{r})=0,"",IF(B{r}="","MISSING SKU",IF({count}=0,"UNKNOWN SKU",'
            f'IF({count}>1,"DUPLICATE SKU",IF(AND(C{r}<>"Receipt",C{r}<>"Issue"),"INVALID TYPE",'
            f'IF(NOT(ISNUMBER(D{r})),"INVALID QTY",IF(OR(D{r}<0,MOD(D{r},1)<>0),"INVALID QTY",'
            f'IF(NOT(ISNUMBER(A{r})),"INVALID DATE",IF(OR(A{r}<1,A{r}>2958465,MOD(A{r},1)<>0),'
            f'"INVALID DATE","OK")))))))))')


def _hardened_inventory(capacity):
    workbook=load_workbook(BytesIO(inventory_template(capacity)))
    inventory=workbook["Inventory"]
    transactions=workbook["Transactions"]
    end=capacity+1
    sku_range="A$2:A$"+str(end)
    for r in range(2,end+1):
        escaped=f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(A{r},"~","~~"),"*","~*"),"?","~?")'
        inventory.cell(r,5,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,{escaped},Transactions!C$2:C$2001,"Receipt",Transactions!E$2:E$2001,"OK"))')
        inventory.cell(r,6,f'=IF(A{r}="","",SUMIFS(Transactions!D$2:D$2001,Transactions!B$2:B$2001,{escaped},Transactions!C$2:C$2001,"Issue",Transactions!E$2:E$2001,"OK"))')
        inventory.cell(r,8,f'=IF(A{r}="","",IF(COUNTIF({sku_range},{escaped})>1,"DUPLICATE SKU",IF(G{r}<0,"NEGATIVE STOCK",IF(G{r}<=D{r},"REORDER","OK"))))')
        inventory.cell(r,10,f'=IF(A{r}="","",IF(K{r}="OK",G{r}*I{r},""))')
        inventory.cell(r,11,f'=IF(A{r}="","",IF(ISNUMBER(I{r}),IF(I{r}>=0,"OK","INVALID COST"),"MISSING COST"))')
    transactions.cell(1,5,"Transaction check")
    for r in range(2,2002):
        transactions.cell(r,5,_transaction_formula(r,end))
    output=BytesIO()
    workbook.save(output)
    workbook.close()
    return _strip_worksheet_dimensions(output.getvalue())


def _strip_worksheet_dimensions(data):
    output=BytesIO()
    with zipfile.ZipFile(BytesIO(data),"r") as source:
        with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED) as target:
            for item in source.infolist():
                raw=source.read(item.filename)
                if item.filename.startswith("xl/worksheets/") and item.filename.endswith(".xml"):
                    raw=re.sub(br'<dimension ref="[^"]+"/>',b"",raw)
                target.writestr(item,raw)
    return output.getvalue()

class ArtifactInspectionTests(unittest.TestCase):
    def test_chart_package_path_variants_are_recognized(self):
        for path in ("xl/charts/chart1.xml","xl/drawings/charts/chart1.xml"):
            with self.subTest(path=path):
                names={path}
                self.assertTrue(artifact_qa._has_chart_part(names))
                self.assertEqual(external_checks._chart_part_count(names),1)
        self.assertFalse(artifact_qa._has_chart_part({"xl/drawings/drawing1.xml"}))
        self.assertEqual(external_checks._chart_part_count({"xl/drawings/drawing1.xml"}),0)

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

    def test_hardened_inventory_and_dimensionless_sheets_are_supported(self):
        data=_hardened_inventory(100)
        workbook=load_workbook(BytesIO(data),read_only=True,data_only=False)
        self.assertIsNone(workbook["Inventory"].max_row)
        self.assertIsNone(workbook["Instructions"].max_row)
        workbook.close()

        result=inspect_artifact("inventory",100,b64encode(data).decode())
        checks={c["requirement"]:c["status"] for c in result["checks"]}
        self.assertEqual(checks["Product master and capacity"],"Pass",result)
        self.assertEqual(checks["Stock, alert and valuation formula contract"],"Pass",result)
        self.assertEqual(checks["Transaction validation formula contract"],"Pass",result)
        self.assertEqual(checks["Dashboard formulas and chart"],"Pass",result)
        self.assertEqual(checks["Restricted inventory formula calculation scenarios"],"Pass",result)
        self.assertEqual(checks["User instructions"],"Pass",result)
        self.assertEqual(checks["Independent arithmetic scenarios (not Excel)"],"Pass",result)
        self.assertNotIn("Artifact inspection completed",checks)
        self.assertEqual(checks["Actual Excel recalculation and interaction"],"Blocked")
        self.assertNotIn("Fail",checks.values())

    def test_hardened_transaction_formula_regression_detected(self):
        workbook=load_workbook(BytesIO(_hardened_inventory(100)))
        workbook["Transactions"]["E100"]="=1"
        output=BytesIO()
        workbook.save(output)
        workbook.close()
        checks=inspect_artifact("inventory",100,b64encode(output.getvalue()).decode())["checks"]
        self.assertEqual(next(c["status"] for c in checks if c["requirement"]=="Transaction validation formula contract"),"Fail")
        self.assertEqual(next(c["status"] for c in checks if c["requirement"]=="Restricted inventory formula calculation scenarios"),"Fail")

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
