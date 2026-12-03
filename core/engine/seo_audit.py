from html.parser import HTMLParser
from urllib.parse import urlsplit

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles=[]; self.title=False; self.description=[]; self.canonical=[]; self.robots=[]; self.h1=0; self.images=0; self.missing_alt=0; self.viewport=False; self.lang=False; self.links=[]; self.scripts=0; self.blocking_scripts=0; self.structured=0; self.image_dimensions_missing=0; self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag=="a": self.links.append(a.get("href") or "")
        if tag=="script":
            self.scripts+=1
            if (a.get("type") or "").lower()=="application/ld+json": self.structured+=1
            if a.get("src") and "async" not in a and "defer" not in a and a.get("type")!="module": self.blocking_scripts+=1
        if tag=="title": self.title=True; self.titles.append("")
        if tag=="h1": self.h1+=1
        if tag=="html": self.lang=bool(a.get("lang"))
        if tag=="img":
            self.images+=1
            if not a.get("width") or not a.get("height"): self.image_dimensions_missing+=1
            if "alt" not in a: self.missing_alt+=1
        if tag=="meta":
            name=(a.get("name") or "").lower()
            if name=="description": self.description.append(a.get("content") or "")
            if name=="robots": self.robots.append(a.get("content") or "")
            if name=="viewport": self.viewport=True
        if tag=="link" and "canonical" in (a.get("rel") or "").lower().split(): self.canonical.append(a.get("href") or "")
    def handle_endtag(self,tag):
        if tag=="title": self.title=False
    def handle_data(self,data):
        if self.title and self.titles: self.titles[-1]+=data

def audit_seo(html):
    if not html.strip() or len(html)>500000: raise ValueError("HTML must contain 1–500000 characters")
    p=Page(); p.feed(html); p.close()
    findings=[]
    def check(name,ok,evidence,action):
        findings.append({"check":name,"status":"pass" if ok else "review","evidence":evidence,"recommendation":"" if ok else action})
    check("Page title",len(p.titles)==1 and bool(p.titles[0].strip()),str(p.titles),"Provide one descriptive title.")
    check("Meta description",len(p.description)==1 and bool(p.description[0].strip()),str(p.description),"Write a relevant page description.")
    check("Main heading",p.h1==1,str(p.h1),"Review heading hierarchy and main topic.")
    check("Image alternatives",p.missing_alt==0,f"{p.missing_alt} of {p.images} images missing alt attributes","Add appropriate text alternatives; decorative images may use empty alt.")
    check("Mobile viewport",p.viewport,str(p.viewport),"Configure a responsive viewport and test mobile layout.")
    check("Document language",p.lang,str(p.lang),"Declare the document language.")
    check("Canonical",len(p.canonical)==1 and bool(p.canonical[0].strip()),str(p.canonical),"Review whether a canonical URL is appropriate.")
    check("Robots directives",not any("noindex" in x.lower() for x in p.robots),str(p.robots),"Confirm whether noindex is intentional.")
    check("Link destinations",all(x.strip() and x.strip()!="#" for x in p.links),f"{sum(not x.strip() or x.strip()==chr(35) for x in p.links)} empty or placeholder links","Review placeholder links; this is not a broken-link network test.")
    check("Unique element IDs",len(set(p.ids))==len(p.ids),f"{len(p.ids)-len(set(p.ids))} repeated IDs","Use unique IDs for reliable navigation and accessibility.")
    check("Image dimensions",p.image_dimensions_missing==0,f"{p.image_dimensions_missing} images lack explicit width or height","Review reserved image space to reduce potential layout shifts; CSS may already handle this.")
    check("Script loading",p.blocking_scripts==0,f"{p.blocking_scripts} external scripts without async/defer/module","Review script loading and dependencies; measure actual performance before changing.")
    services={"SEO metadata review":["Page title","Meta description","Canonical","Robots directives"],"Accessibility review":["Main heading","Image alternatives","Document language","Unique element IDs"],"Responsive layout review":["Mobile viewport","Image dimensions"],"Website maintenance":["Link destinations"],"Performance investigation":["Script loading"]}
    opportunities=[]
    for service,names in services.items():
        evidence=[f for f in findings if f["status"]=="review" and f["check"] in names]
        if evidence: opportunities.append({"service":service,"evidence":evidence,"next_step":"Confirm findings in context before proposing work.","status":"candidate, not confirmed client demand"})
    return {"opportunities":opportunities,"observations":{"html_bytes":len(html.encode("utf-8")),"links":len(p.links),"scripts":p.scripts,"json_ld_blocks":p.structured},"findings":findings,"review_count":sum(f["status"]=="review" for f in findings),"scope":"Supplied static HTML only; no live crawl, rankings, traffic, backlinks or performance measurements."}
