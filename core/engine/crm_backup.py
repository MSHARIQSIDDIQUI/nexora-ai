from pydantic import BaseModel, Field
from crm import Customer, Opportunity
from uuid import UUID

class BackupCustomer(Customer):
    id:str
    fields:dict[str,str]=Field(default_factory=dict)
class BackupOpportunity(Opportunity):
    id:str
class CRMBackup(BaseModel):
    format:str="nexora-crm-v1"
    customers:list[BackupCustomer]=Field(max_length=10000)
    opportunities:list[BackupOpportunity]=Field(max_length=50000)

def export_backup(crm):
    customers=[]
    for i,n,e,c in crm.db.execute("SELECT id,name,email,company FROM customers").fetchall():
        customers.append(BackupCustomer(id=i,name=n,email=e,company=c,fields=crm.custom_fields(i)))
    opportunities=[BackupOpportunity(id=i,customer_id=c,title=t,amount=str(a//100)+"."+str(a%100).zfill(2),currency=u,stage=s,follow_up=f) for i,c,t,a,u,s,f in crm.db.execute("SELECT id,customer_id,title,amount_minor,currency,stage,follow_up FROM opportunities")]
    return CRMBackup(customers=customers,opportunities=opportunities)

def restore_backup(crm,backup):
    if backup.format!="nexora-crm-v1": raise ValueError("Unsupported backup format")
    ids={c.id for c in backup.customers}
    if len(ids)!=len(backup.customers) or len({o.id for o in backup.opportunities})!=len(backup.opportunities): raise ValueError("Duplicate IDs")
    for c in backup.customers:
        UUID(c.id)
        if not c.name.strip() or len(c.fields)>30 or any(not k.strip() or len(k)>80 or len(v)>2000 for k,v in c.fields.items()): raise ValueError("Invalid customer")
    for o in backup.opportunities:
        UUID(o.id)
        if o.customer_id not in ids: raise ValueError("Missing customer relationship")
    with crm.db:
        crm.db.execute("CREATE TABLE IF NOT EXISTS customer_fields(customer_id TEXT REFERENCES customers(id),label TEXT,value TEXT NOT NULL,PRIMARY KEY(customer_id,label))")
        crm.db.execute("DELETE FROM customer_fields")
        crm.db.execute("DELETE FROM opportunities")
        crm.db.execute("DELETE FROM customers")
        crm.db.executemany("INSERT INTO customers VALUES(?,?,?,?)",[(c.id,c.name,c.email,c.company) for c in backup.customers])
        crm.db.executemany("INSERT INTO customer_fields VALUES(?,?,?)",[(c.id,k,v) for c in backup.customers for k,v in c.fields.items()])
        crm.db.executemany("INSERT INTO opportunities VALUES(?,?,?,?,?,?,?)",[(o.id,o.customer_id,o.title,int(o.amount*100),o.currency,o.stage,o.follow_up.isoformat() if o.follow_up else None) for o in backup.opportunities])
