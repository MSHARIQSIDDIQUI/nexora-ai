"""Offline package checks. Never fetch links, evaluate scripts, or submit forms."""
import re
import posixpath
import zipfile
import io
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from website_qa import audit_html

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets=[]
        self.ids=set()
        self.forms=0
        self.scripts=0
        self.base=False
        self.style_parts=[]
        self.in_style=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag=="a" and a.get("name"): self.ids.add(a["name"])
        if tag=="base": self.base=True
        if tag=="form": self.forms+=1
        if tag=="script": self.scripts+=1
        if tag=="style": self.in_style=True
        if a.get("style"): self.style_parts.append(a["style"])
        for attr in ("href","src","poster","action","formaction","data"):
            if a.get(attr) and (attr!="data" or tag=="object"):
                self.targets.append((attr,a[attr]))
        # srcset with data URIs or unusual grammar is deliberately left for browser review.
        if a.get("srcset") and "data:" not in a["srcset"].lower():
            for part in a["srcset"].split(","):
                tokens=part.strip().split()
                if tokens:self.targets.append(("srcset",tokens[0]))
    def handle_endtag(self,tag):
        if tag=="style": self.in_style=False
    def handle_data(self,data):
        if self.in_style:self.style_parts.append(data)

def css_targets(source):
    # A bounded literal-reference heuristic, not a full CSS parser.
    source=re.sub(r"/\*[\s\S]*?\*/","",source)
    pattern=r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)\s]+))\s*\)|@import\s+(?:"([^"]*)"|'([^']*)')"""
    for match in re.finditer(pattern,source,re.I):
        value=next((x for x in match.groups() if x is not None),"")
        if value and not value.startswith("#"):
            yield value

def inspect_website(data,names,html,check,blocked):
    if not html or len(html)>100:
        raise ValueError("Website inspection supports 1–100 HTML pages")
    parsed={}; failures=[]; warnings=[]; missing=[]; external=0; risky=0; forms=0; scripts=0; bases=0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in html:
            source=z.read(name).decode("utf-8-sig")
            audit=audit_html(source)
            failures.extend(name+": "+c["check"] for c in audit["checks"] if c["status"]=="fail")
            warnings.extend(name+": "+c["check"] for c in audit["checks"] if c["status"]=="warning")
            p=Links();p.feed(source);p.close();parsed[name]=p
            forms+=p.forms;scripts+=p.scripts;bases+=int(p.base)
        def examine(name,link,attr):
            nonlocal external,risky
            try:url=urlsplit(link.strip())
            except ValueError:
                missing.append(name+": malformed URL");return
            scheme=url.scheme.lower()
            if scheme in ("javascript","vbscript","file"):
                risky+=1;return
            if scheme or url.netloc:
                if scheme!="data":external+=1
                return
            path=unquote(url.path)
            if "\\" in path or "\x00" in path:
                missing.append(name+": invalid path");return
            if path.startswith("/"):
                target=posixpath.normpath(path.lstrip("/"))
            elif path:
                target=posixpath.normpath(posixpath.join(posixpath.dirname(name),path))
            else:target=name
            if target in ("","."):target="index.html"
            if path.endswith("/") and target!="index.html":target=posixpath.join(target,"index.html")
            if target not in names and target+"/index.html" in names:target+="/index.html"
            if attr in ("action","formaction"):
                # A form endpoint is not necessarily a packaged file.
                return
            if target not in names or (target in parsed and url.fragment and unquote(url.fragment) not in parsed[target].ids):
                missing.append(name+": "+link[:100])
        for name,p in parsed.items():
            if not p.base:
                for attr,link in p.targets:examine(name,link,attr)
                for style in p.style_parts:
                    for link in css_targets(style):examine(name,link,"css")
        for name in sorted(n for n in names if n.lower().endswith(".css")):
            for link in css_targets(z.read(name).decode("utf-8-sig")):examine(name,link,"css")
    check("Local website links and assets",not missing,f"{len(missing)} unresolved literal local targets"+("; "+", ".join(missing[:8]) if missing else ""))
    check("Static website QA",not failures,f"{len(failures)} hard failures across {len(html)} HTML pages"+("; "+", ".join(failures[:8]) if failures else ""))
    check("Disallowed executable or local URL schemes",risky==0,f"{risky} javascript/vbscript/file URL references found")
    if warnings:blocked("Static website warnings",", ".join(warnings[:20]))
    if bases:blocked("HTML base URL resolution",f"{bases} pages use base elements; their local HTML reference checks were skipped because resolution depends on the base.")
    if external or forms or scripts:
        blocked("Website external links, forms and scripts",f"{external} non-data external/special references; {forms} forms; {scripts} script tags. No external destinations accessed, forms submitted or scripts executed.")
    blocked("CSS and browser layout coverage","Literal CSS URL checks are not a complete CSS parser. Verify computed layout, focus order, responsive behavior, dynamic assets and interactions in a reviewed browser session.")
