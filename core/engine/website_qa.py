"""Static website QA; does not execute or retrieve untrusted content."""
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit
from pydantic import BaseModel, Field

class AuditInput(BaseModel):
    html: str = Field(min_length=1,max_length=500000)

class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=Counter()
        self.ids=Counter()
        self.links=[]
        self.labels=set()
        self.inputs=[]
        self.meta={}
        self.missing_alt=0
        self.unsafe=0
        self.lang=False
        self.in_title=False
        self.title=""
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        self.tags[tag]+=1
        if a.get("id"): self.ids[a["id"]]+=1
        if tag=="html": self.lang=bool(a.get("lang"))
        if tag=="title": self.in_title=True
        if tag=="meta": self.meta[(a.get("name") or "").lower()]=a.get("content") or ""
        if tag=="img" and "alt" not in a: self.missing_alt+=1
        if tag=="a": self.links.append(a.get("href") or "")
        if tag=="label" and a.get("for"): self.labels.add(a["for"])
        if tag in ("input","textarea","select") and a.get("type") not in ("hidden","submit","button","reset","image"): self.inputs.append(a)
        if any(k.startswith("on") for k in a) or any((a.get(k) or "").strip().lower().startswith("javascript:") for k in ("href","src","action")): self.unsafe+=1
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.title+=data

def audit_html(source):
    p=AuditParser()
    p.feed(source)
    p.close()
    checks=[]
    def add(name,ok,detail,severity="warning"):
        checks.append({"check":name,"status":"pass" if ok else severity,"detail":detail})
    add("Page title",bool(p.title.strip()),"Nonempty title")
    add("Meta description",bool(p.meta.get("description","").strip()),"Nonempty description")
    add("Viewport",bool(p.meta.get("viewport")),"Viewport declaration present; not a responsive test")
    add("Language",p.lang,"HTML language declared")
    add("Main heading",p.tags["h1"]==1,f'{p.tags["h1"]} H1 elements')
    add("Main landmark",p.tags["main"]==1,f'{p.tags["main"]} main elements')
    add("Image alt attributes",p.missing_alt==0,f"{p.missing_alt} images missing alt")
    duplicates=[k for k,v in p.ids.items() if v>1]
    add("Unique IDs",not duplicates,f"{len(duplicates)} duplicated IDs","fail")
    broken=[v for v in p.links if v.startswith("#") and len(v)>1 and v[1:] not in p.ids]
    add("Local fragment links",not broken,f"{len(broken)} unresolved fragment links","fail")
    unlabeled=[a for a in p.inputs if not (a.get("aria-label") or a.get("aria-labelledby") or a.get("id") in p.labels)]
    add("Explicit control labels",not unlabeled,f"{len(unlabeled)} controls need review; wrapping labels not evaluated")
    add("Inline executable attributes",p.unsafe==0,f"{p.unsafe} elements flagged for review")
    return {"checks":checks,"counts":dict(Counter(c["status"] for c in checks)),"manual_or_browser_tests":["Responsive overflow and layout","Computed contrast and keyboard navigation","External links and form submissions","JavaScript behavior and security review","Performance and client acceptance"],"scope":"Static heuristics only; no certification or delivery approval"}
