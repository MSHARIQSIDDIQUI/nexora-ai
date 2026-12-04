"""Independent acceptance probes against actual hosted Nexora API. Client briefs are public; all input data is synthetic."""
import os, json, base64, urllib.request, urllib.error, io, csv, zipfile
from openpyxl import load_workbook
from html.parser import HTMLParser
BASE="http://127.0.0.1:8765"
AUTH="Basic "+base64.b64encode(("owner:"+os.environ["NEXORA_HOST_PASSWORD"]).encode()).decode()
def request(path,payload=None):
    body=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(BASE+path,data=body,headers={"Authorization":AUTH,"Origin":BASE,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as r:return r.read()
def workbook(path,payload=None):
    return load_workbook(io.BytesIO(request(path,payload)))
def test_inventory():
    w=workbook("/v1/inventory/template?capacity=100")
    s=w["Inventory"]
    assert s.max_row==101
    for col,value in {"A":"STEEL-A","B":"Steel stock fixture","C":100,"D":40,"I":12.5}.items():s[f"{col}2"]=value
    for row in [["2026-01-02","STEEL-A","Receipt",20],["2026-01-03","STEEL-A","Issue",85]]:w["Transactions"].append(row)
    buf=io.BytesIO();w.save(buf);w.close()
    cached=load_workbook(io.BytesIO(buf.getvalue()),data_only=True)
    observed=cached["Inventory"]["G2"].value
    sheets=cached.sheetnames;cached.close()
    return {"tested":"actual 100-product XLSX; populated with 100+20-85 units","expected_stock":35,"expected_reorder":True,"cached_stock":observed,"sheets":sheets,"gap":"No spreadsheet calculation engine, weekly forecast, incoming order schedule or lead-time logic verified."}
def test_accounting():
    data=[]
    for year,opening,expense in [(2023,1000,125.5),(2024,2000,300),(2025,500,75)]:
        journal=f"entry_id,date,account,description,debit,credit\nA,{year}-01-01,Cash,Opening,{opening},0\nA,{year}-01-01,Capital,Opening,0,{opening}\nB,{year}-02-01,Expense,Purchase,{expense},0\nB,{year}-02-01,Cash,Purchase,0,{expense}\n"
        w=workbook("/v1/accounting/journal",{"currency":"CAD","csv":journal})
        rows=list(w["Trial Balance"].values);w.close()
        cash=next(r for r in rows if r[0]=="Cash")
        assert cash[3]==opening-expense and rows[-1][1]==rows[-1][2] and rows[-1][3]==rows[-1][4]
        data.append({"year":year,"cash":cash[3],"balanced":True})
    return {"actual":data,"gap":"Input is already coded balanced journal, not original bank statements or receipts; no CRA review or PDF summaries."}
class Tags(HTMLParser):
    def __init__(self):super().__init__();self.tags=[]
    def handle_starttag(self,tag,attrs):self.tags.append(tag)
def test_website():
    b=request("/v1/website/export",{"brief":{"business":"Synthetic consulting company"},"approved":True,"preset":"corporate","title":"Consulting services","description":"Fixture only","contact":"hello@example.invalid","services":[{"title":"Consulting","description":"Example"}]})
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None
        names=z.namelist();h=z.read("index.html").decode();p=Tags();p.feed(h)
        assert "<title>Consulting services</title>" in h and "viewport" in h and "style.css" in names
    return {"actual_files":names,"metadata_present":True,"form_present":"form" in p.tags,"gap":"No spam-protected contact backend or delivery test. Client's essential requirement not satisfied."}
def test_clean():
    input_csv="name,date,amount\n Alice ,2026-01-02,12.50\nAlice,2026-01-02,12.50\n,,\nBob,03/04/26,5\n"
    result=json.loads(request("/v1/data/clean",{"csv":input_csv,"trim":True,"deduplicate":True}))
    rows=list(csv.reader(io.StringIO(result["cleaned_csv"])))
    assert result["input_rows"]==4 and result["duplicates_removed"]==1
    return {"actual_rows":rows,"removed_duplicates":result["duplicates_removed"],"blank_row_retained":["","",""] in rows,"gap":"No multi-workbook schema mapping, date normalization or Issues sheet; output is JSON with CSV string, not XLSX master."}
def test_seo():
    bad="<html><head></head><body><img src='x.png'><a href='#'>Link</a></body></html>"
    good="<html lang='en'><head><title>Fixture</title><meta name='description' content='Example'><meta name='viewport' content='width=device-width'><link rel='canonical' href='https://example.invalid/'></head><body><h1>Fixture</h1><img src='x.png' alt='Example' width='100' height='50'><a href='/about'>About</a></body></html>"
    a,b=[json.loads(request("/v1/seo/audit",{"html":s})) for s in (bad,good)]
    assert a["review_count"]>0 and b["review_count"]==0
    return {"before_flags":a["review_count"],"after_flags":b["review_count"],"gap":"No full site crawl, search console analytics, verified internal link map, review URL or ranking evidence."}
for key,fn in [("40600202",test_inventory),("40826564",test_accounting),("40484415",test_website),("40771072",test_clean),("40134308",test_seo)]:
    try: print("FREELANCE_TRIAL "+json.dumps({"id":key,"probe":"PASS","full_brief":"PARTIAL","actual":fn()}),flush=True)
    except Exception as e: print("FREELANCE_TRIAL "+json.dumps({"id":key,"probe":"FAIL","full_brief":"NOT VERIFIED","error":str(e)[:1000]}),flush=True)
