from fastapi.testclient import TestClient
from main import app
c=TestClient(app)
def test_health(): assert c.get('/api/health').json()['status']=='ok'
def run(tool,csv): return c.post('/api/process',json={'tool':tool,'csv':csv})
def test_lead():
 r=run('lead','name,email,company,budget\nA,a@b.com,C,1000\nB,A@B.COM,C,1000'); assert r.json()['rows'][0][-1]=='Qualified' and r.json()['rows'][1][-1]=='Duplicate'
def test_invoice(): assert run('invoice','invoice,customer,quantity,unit_price,tax_percent,paid\n1,A,4,125,10,200').json()['rows'][0][-2]=='350.00'
def test_sales(): assert run('sales','date,product,quantity,unit_price,unit_cost\n2026-01-01,A,3,200,80').json()['rows'][0][-1]=='360.00'
def test_invalid(): assert run('sales','date,product,quantity,unit_price,unit_cost\n2026-02-30,A,3,200,80').status_code==422
def test_negative(): assert run('lead','name,email,company,budget\nA,a@b.com,C,-1').status_code==422
def test_frontend_integration(monkeypatch,tmp_path):
 import main
 (tmp_path/'backend').mkdir(); (tmp_path/'index.html').write_text('<html><body>Existing frontend</body></html>')
 monkeypatch.setattr(main,'__file__',str(tmp_path/'backend'/'main.py'))
 r=c.get('/'); assert 'Existing frontend' in r.text and '/api/process' in r.text and 'server-run' in r.text
