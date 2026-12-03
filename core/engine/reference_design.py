"""Offline reference inspection. Never fetch or execute supplied content."""
from html.parser import HTMLParser
from collections import Counter
import re
from pydantic import BaseModel, Field

class ReferenceInput(BaseModel):
    html: str = Field(min_length=1,max_length=500000)
    css: str = Field(default="",max_length=250000)

class Inspector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags=Counter()
        self.styles=[]
        self.in_style=False
        self.viewport=False
        self.external_stylesheets=0
        self.images_without_alt=0
    def handle_starttag(self,tag,attrs):
        self.tags[tag]+=1
        a=dict(attrs)
        if a.get("style"): self.styles.append(a["style"])
        if tag=="style": self.in_style=True
        if tag=="meta" and (a.get("name") or "").lower()=="viewport": self.viewport=True
        if tag=="link" and "stylesheet" in (a.get("rel") or "").lower().split(): self.external_stylesheets+=1
        if tag=="img" and "alt" not in a: self.images_without_alt+=1
    def handle_endtag(self,tag):
        if tag=="style": self.in_style=False
    def handle_data(self,data):
        if self.in_style: self.styles.append(data)

def inspect_reference(source: ReferenceInput):
    p=Inspector()
    p.feed(source.html)
    p.close()
    css="\n".join([source.css,*p.styles])
    colors=Counter(x.lower() for x in re.findall(r"(?<![\w-])#[0-9a-fA-F]{3,8}(?![\w-])",css) if len(x) in (4,5,7,9))
    fonts=Counter(x.strip()[:160] for x in re.findall(r"font-family\s*:\s*([^;{}]+)",css,re.I))
    return {
        "colors":[{"value":v,"occurrences":n} for v,n in colors.most_common(30)],
        "font_declarations":[{"value":v,"occurrences":n} for v,n in fonts.most_common(20)],
        "structure":{k:p.tags[k] for k in ("header","nav","main","section","article","aside","footer","h1","h2","h3","img","form","button")},
        "indicators":{"viewport_meta":p.viewport,"media_queries":len(re.findall(r"@media\b",css,re.I)),"grid_declarations":len(re.findall(r"display\s*:\s*(?:inline-)?grid\b",css,re.I)),"flex_declarations":len(re.findall(r"display\s*:\s*(?:inline-)?flex\b",css,re.I)),"external_stylesheets":p.external_stylesheets,"images_without_alt":p.images_without_alt},
        "limitations":["Static source inspection only; not a visual or accessibility audit.","Color matches are lexical candidates, not computed styles; some may be selectors.","External resources and scripts are not loaded or executed.","Use observations as inspiration, not permission to reproduce protected assets or designs."]
    }
