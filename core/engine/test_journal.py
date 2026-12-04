import unittest,base64,io
from openpyxl import load_workbook
from journal import journal_workbook
from artifact_qa import inspect_artifact
HEADER="entry_id,date,account,description,debit,credit\n"
DATA=HEADER+"E1,2026-01-01,Cash,Opening,100.10,0\nE1,2026-01-01,Capital,Opening,0,100.10\nE2,2026-01-02,Expense,Purchase,12.35,0\nE2,2026-01-02,Cash,Purchase,0,12.35\n"
class JournalTests(unittest.TestCase):
    def test_actual_workbook_and_tampered_balance(self):
        b=journal_workbook(DATA,"PKR")
        w=load_workbook(io.BytesIO(b));rows=list(w["Trial Balance"].values)
        self.assertIn(("Cash",100.1,12.35,87.75,0),rows)
        self.assertEqual(rows[-1],("TOTAL",112.45,112.45,100.1,100.1))
        def checks(data):
            return {x["requirement"]:x["status"] for x in inspect_artifact("journal",None,base64.b64encode(data).decode())["checks"]}
        self.assertEqual(checks(b)["Trial balance reconciliation"],"Pass")
        w["Trial Balance"]["D3"]=999
        out=io.BytesIO();w.save(out);w.close()
        self.assertEqual(checks(out.getvalue())["Trial balance reconciliation"],"Fail")
    def test_reject_unbalanced_and_invalid(self):
        for data in [DATA.replace("0,12.35","0,12.34"),DATA.replace("100.10,0","100.101,0"),DATA.replace("2026-01-01","2026-02-30")]:
            with self.assertRaises(ValueError):journal_workbook(data,"USD")
    def test_formula_injection_prevented(self):
        w=load_workbook(io.BytesIO(journal_workbook(DATA.replace("Cash","=1+1"),"USD")))
        self.assertEqual(w["Journal"]["C2"].data_type,"s");w.close()
