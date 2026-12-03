"""Local CRM foundation; caller controls database location and access."""
import sqlite3
from uuid import uuid4
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Literal

class Customer(BaseModel):
    name: str = Field(min_length=1,max_length=200)
    email: str = Field(default="",max_length=254)
    company: str = Field(default="",max_length=200)

class Opportunity(BaseModel):
    customer_id: str
    title: str = Field(min_length=1,max_length=200)
    amount: Decimal = Field(ge=0,le=1000000000,decimal_places=2)
    currency: Literal["USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"]="USD"
    stage: Literal["New","Qualified","Proposal","Won","Lost"]="New"
    follow_up: date | None = None

class CRM:
    def __init__(self,db):
        self.db=db
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS customers(id TEXT PRIMARY KEY,name TEXT NOT NULL,email TEXT NOT NULL,company TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS opportunities(id TEXT PRIMARY KEY,customer_id TEXT NOT NULL REFERENCES customers(id),title TEXT NOT NULL,amount_minor INTEGER NOT NULL CHECK(amount_minor>=0),currency TEXT NOT NULL,stage TEXT NOT NULL CHECK(stage IN ('New','Qualified','Proposal','Won','Lost')),follow_up TEXT);
        """)
    def add_customer(self,c:Customer):
        if not c.name.strip(): raise ValueError("Customer name required")
        key=str(uuid4())
        with self.db:
            self.db.execute("INSERT INTO customers VALUES(?,?,?,?)",(key,c.name.strip(),c.email,c.company))
        return key
    def add_opportunity(self,o:Opportunity):
        key=str(uuid4())
        with self.db:
            self.db.execute("INSERT INTO opportunities VALUES(?,?,?,?,?,?,?)",(key,o.customer_id,o.title,int(o.amount*100),o.currency,o.stage,o.follow_up.isoformat() if o.follow_up else None))
        return key
    def change_stage(self,key,stage):
        if stage not in ("New","Qualified","Proposal","Won","Lost"): raise ValueError("Invalid stage")
        with self.db:
            if self.db.execute("UPDATE opportunities SET stage=? WHERE id=?",(stage,key)).rowcount!=1: raise ValueError("Unknown opportunity")
    def pipeline(self):
        return [{"currency":c,"stage":s,"count":n,"amount":format(Decimal(v)/100,".2f")} for c,s,n,v in self.db.execute("SELECT currency,stage,COUNT(*),SUM(amount_minor) FROM opportunities GROUP BY currency,stage ORDER BY currency,stage")]
    def due(self,through:date):
        return self.db.execute("SELECT id,customer_id,title,follow_up FROM opportunities WHERE follow_up<=? AND stage NOT IN ('Won','Lost') ORDER BY follow_up,id",(through.isoformat(),)).fetchall()

    def customers(self,query=""):
        pattern="%"+query.replace("!","!!").replace("%","!%").replace("_","!_")+"%"
        return [dict(zip(("id","name","email","company"),row)) for row in self.db.execute("SELECT id,name,email,company FROM customers WHERE name LIKE ? ESCAPE '!' OR company LIKE ? ESCAPE '!' OR email LIKE ? ESCAPE '!' ORDER BY name,id LIMIT 500",(pattern,pattern,pattern))]
    def update_customer(self,key,c:Customer):
        if not c.name.strip(): raise ValueError("Customer name required")
        with self.db:
            if self.db.execute("UPDATE customers SET name=?,email=?,company=? WHERE id=?",(c.name.strip(),c.email,c.company,key)).rowcount!=1: raise ValueError("Unknown customer")
    def opportunities(self):
        return [dict(zip(("id","customer_id","title","amount","currency","stage","follow_up"),(i,c,t,format(Decimal(a)/100,".2f"),u,s,f))) for i,c,t,a,u,s,f in self.db.execute("SELECT id,customer_id,title,amount_minor,currency,stage,follow_up FROM opportunities ORDER BY title,id LIMIT 500")]

    def custom_fields(self,key):
        if not self.db.execute("SELECT 1 FROM customers WHERE id=?",(key,)).fetchone(): raise ValueError("Unknown customer")
        self.db.execute("CREATE TABLE IF NOT EXISTS customer_fields(customer_id TEXT REFERENCES customers(id),label TEXT,value TEXT NOT NULL,PRIMARY KEY(customer_id,label))")
        return dict(self.db.execute("SELECT label,value FROM customer_fields WHERE customer_id=? ORDER BY label",(key,)))
    def set_custom_fields(self,key,fields):
        if len(fields)>30 or any(not k.strip() or len(k)>80 or len(v)>2000 for k,v in fields.items()): raise ValueError("Invalid custom fields")
        self.custom_fields(key)
        with self.db:
            self.db.execute("DELETE FROM customer_fields WHERE customer_id=?",(key,))
            self.db.executemany("INSERT INTO customer_fields VALUES(?,?,?)",[(key,k,v) for k,v in fields.items()])
