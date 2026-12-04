"""Risk-based outcome probes. Tests record limitations and mismatches, not blanket passes."""
import base64, io, json, os, urllib.request, urllib.error, csv
from decimal import Decimal
from openpyxl import load_workbook
BASE="http://127.0.0.1:8765"
AUTH="Basic "+base64.b64encode(("owner:"+os.environ["NEXORA_HOST_PASSWORD"]).encode()).decode()
def req(path,payload=None):
    r=urllib.request.Request(BASE+path,data=None if payload is None else json.dumps(payload).encode(),headers={"Authorization":AUTH,"Origin":BASE,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r,timeout=30) as x:return x.status,x.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
def sheet(path,payload,name):
    status,b=req(path,payload)
    if status!=200:raise ValueError(f"HTTP {status}: {b[:200]}")
    w=load_workbook(io.BytesIO(b),data_only=False)
    try:return list(w[name].values)
    finally:w.close()
def report_precision():
    # Within current documented source limits (quantity and price <= 1e9).
    rows=sheet("/v1/reports/consolidate",{"files":["product,quantity,unit_price,unit_cost\nA,1000000000,1000000000,999999999.99\nB,1,0.01,0\n"]},"Summary")
    expected=Decimal("1000000000000000000.01")
    actual=Decimal(str(rows[-1][2]))
    return {"status":"PASS" if actual==expected else "FAIL","expected_revenue":str(expected),"actual_revenue":str(actual),"difference":str(expected-actual),"note":"Large valid input exposes Excel numeric precision limits; reject or preserve exact totals rather than silently round."}
def duplicated_journal():
    h="entry_id,date,account,description,debit,credit\n"
    e="E1,2026-01-01,Cash,Opening,100.00,0\nE1,2026-01-01,Capital,Opening,0,100.00\n"
    rows=sheet("/v1/accounting/journal",{"currency":"PKR","csv":h+e+e},"Trial Balance")
    cash=next(r[3] for r in rows if r[0]=="Cash")
    return {"status":"LIMITATION","cash_expected_if_duplicate_removed":100,"actual_cash":cash,"note":"Balanced duplicate posting is accepted; engine explicitly requires manual duplicate review. Duplicates cannot be silently deleted because identical legitimate lines are possible."}
def rejects_unbalanced():
    status,_=req("/v1/accounting/journal",{"currency":"PKR","csv":"entry_id,date,account,description,debit,credit\nE,2026-01-01,Cash,Opening,100,0\nE,2026-01-01,Capital,Opening,0,99\n"})
    return {"status":"PASS" if status==422 else "FAIL","expected_http":422,"actual_http":status}
def inventory_unknown_sku():
    status,b=req("/v1/inventory/template?capacity=100")
    w=load_workbook(io.BytesIO(b));s=w["Inventory"];t=w["Transactions"]
    t.append(["2026-01-01","UNREGISTERED","Receipt",100])
    validators=[{"type":d.type,"range":str(d.sqref),"formula":d.formula1} for d in t.data_validations.dataValidation]
    sku_validation=any("B2" in d.sqref for d in t.data_validations.dataValidation)
    w.close()
    return {"status":"LIMITATION","sku_validation":sku_validation,"validators":validators,"note":"No registered-SKU validation rule on transaction column B; no Excel runtime test of invalid transaction or dashboard."}
def clean_different_records():
    status,b=req("/v1/data/clean",{"csv":"id,name,date\n1, Alice ,2026-01-02\n1,Alice,2026-01-02\n1,Alicia,2026-01-03\n,,\n","trim":True,"deduplicate":True})
    data=json.loads(b);rows=list(csv.reader(io.StringIO(data["cleaned_csv"])))
    return {"status":"LIMITATION","actual_rows":rows,"removed":data["duplicates_removed"],"note":"Exact row duplicates removed; conflicting business IDs and blank row remain. No key-based conflict resolution or date standardization."}
for name,fn in [("REPORT-PRECISION",report_precision),("JOURNAL-DUPLICATE",duplicated_journal),("JOURNAL-UNBALANCED",rejects_unbalanced),("INVENTORY-SKU",inventory_unknown_sku),("CLEAN-KEYS",clean_different_records)]:
    try:print("WEAKNESS "+json.dumps({"id":name,**fn()}),flush=True)
    except Exception as e:print("WEAKNESS "+json.dumps({"id":name,"status":"ERROR","detail":str(e)}),flush=True)
