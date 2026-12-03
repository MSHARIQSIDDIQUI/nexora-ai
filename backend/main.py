from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pathlib import Path
from pydantic import BaseModel, Field
from decimal import Decimal, ROUND_HALF_UP
import csv, io, re, datetime
app=FastAPI(title='Nexora API',version='0.1.0')
class Job(BaseModel):
    tool: str
    csv: str = Field(max_length=500000)
HEAD={'lead':'name,email,company,budget','invoice':'invoice,customer,quantity,unit_price,tax_percent,paid','sales':'date,product,quantity,unit_price,unit_cost'}
def number(s):
    n=Decimal(s.strip())
    if not n.is_finite() or n<0 or n>10**12: raise ValueError('Invalid nonnegative number')
    return n
def money(n): return n.quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
@app.get('/api/health')
def health(): return {'status':'ok','mode':'rule-based','paid_api':False}
@app.post('/api/process')
def process(job:Job):
    try:
        h=HEAD[job.tool].split(','); rows=list(csv.reader(io.StringIO(job.csv.lstrip('\ufeff')),strict=True)); rows=[r for r in rows if any(x.strip() for x in r)]
        if not rows or [x.strip().lower() for x in rows.pop(0)]!=h or not 1<=len(rows)<=10000: raise ValueError('Invalid header or record count')
        out=[]; seen=set()
        for i,r in enumerate(rows,1):
            if len(r)!=len(h) or not r[0].strip(): raise ValueError(f'Invalid record {i}')
            if job.tool=='lead':
                e=r[1].strip().lower(); valid=bool(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',e)); dup=bool(e and e in seen); seen.add(e); score=40*valid+20*bool(r[2].strip())+40*(number(r[3])>=1000); extra=[valid,dup,score,'Duplicate' if dup else 'Qualified' if valid and score>=80 else 'Review']; cols=['email_valid','duplicate','score','status']
            elif job.tool=='invoice':
                key=r[0].strip(); q,p,t,paid=map(number,r[2:]); sub=money(q*p); tax=money(sub*t/100); total=sub+tax
                if key in seen or not r[1].strip() or t>100 or paid>total: raise ValueError(f'Invalid invoice {i}')
                seen.add(key); extra=[str(x) for x in (sub,tax,total,money(total-paid))]+['Paid' if paid==total else 'Partial' if paid else 'Unpaid']; cols=['subtotal','tax','total','outstanding','status']
            else:
                if datetime.date.fromisoformat(r[0]).isoformat()!=r[0] or not r[1].strip(): raise ValueError(f'Invalid sale {i}')
                q,p,c=map(number,r[2:]); rev=money(q*p); cost=money(q*c); extra=[str(x) for x in (rev,cost,rev-cost)]; cols=['revenue','cost','gross_profit']
            out.append(r+extra)
        return {'columns':h+cols,'rows':out,'count':len(out),'mode':'server'}
    except (ValueError,ArithmeticError,KeyError,csv.Error) as e: raise HTTPException(422,detail='Invalid CSV or record values') from e
@app.get('/',response_class=HTMLResponse)
def home():
    p=Path(__file__).resolve().parent.parent/'index.html'
    if not p.exists(): return '<h1>Nexora backend</h1><a href="/docs">API documentation</a>'
    return p.read_text(encoding='utf-8').replace('</body>', '''<section style="max-width:1150px;margin:auto;padding:24px"><h2>Server processing</h2><p>Optional: sends the current CSV to this server. No AI API or storage.</p><button class="btn" id="server-run">Process on server</button><pre id="server-result" style="white-space:pre-wrap;overflow-wrap:anywhere" aria-live="polite"></pre></section><script>document.getElementById('server-run').onclick=async()=>{const o=document.getElementById('server-result');o.textContent='Processing…';try{const tool=document.querySelector('[data-tool]:not(.outline)').dataset.tool;const r=await fetch('/api/process',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tool,csv:document.getElementById('csvdata').value})});const d=await r.json();o.textContent=r.ok?JSON.stringify(d,null,2):JSON.stringify(d.detail)}catch(e){o.textContent='Server unavailable'}}</script></body>''')
