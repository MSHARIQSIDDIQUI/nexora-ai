"""Multi-page static export with shared design and safe internal navigation."""
from html import escape
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from typing import Literal
from pydantic import BaseModel, Field
from website import WebsiteInput, compose

class PageSection(BaseModel):
    heading: str = Field(min_length=1,max_length=200)
    body: str = Field(max_length=10000)

class ExtraPage(BaseModel):
    slug: Literal["about","services","portfolio","products","gallery","faq","contact","privacy"]
    label: str = Field(min_length=1,max_length=80)
    title: str = Field(min_length=1,max_length=200)
    description: str = Field(default="",max_length=500)
    sections: list[PageSection] = Field(min_length=1,max_length=20)

class MultiPageInput(BaseModel):
    home: WebsiteInput
    pages: list[ExtraPage] = Field(min_length=1,max_length=8)

def build_pages(site: MultiPageInput):
    home,css,warnings=compose(site.home)
    slugs=[p.slug for p in site.pages]
    if len(slugs)!=len(set(slugs)): raise ValueError("Page slugs must be unique")
    links=[("index.html","Home")]+[(p.slug+".html",p.label) for p in site.pages]
    def header(active):
        nav="".join('<a href="'+url+'"'+(' aria-current="page"' if url==active else '')+'>'+escape(label)+'</a>' for url,label in links)
        return '<header class="navigation navigation--'+site.home.navigation+'"><a class="brand" href="index.html">'+escape(site.home.brief.business)+'</a><nav aria-label="Main navigation">'+nav+'</nav></header>'
    start=home.index("<header")
    end=home.index("</header>",start)+len("</header>")
    files={"index.html":home[:start]+header("index.html")+home[end:]}
    for p in site.pages:
        filename=p.slug+".html"
        sections="".join("<section><h2>"+escape(s.heading)+"</h2><p>"+escape(s.body)+"</p></section>" for s in p.sections)
        files[filename]='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(p.title)+'</title><meta name="description" content="'+escape(p.description,quote=True)+'"><link rel="stylesheet" href="style.css"></head><body>'+header(filename)+'<main><section><h1>'+escape(p.title)+'</h1><p>'+escape(p.description)+'</p></section>'+sections+'</main><footer><strong>'+escape(site.home.brief.business)+'</strong></footer></body></html>'
    css+="\nnav a[aria-current=page]{font-weight:bold;text-decoration-thickness:2px}main section p{white-space:pre-line;overflow-wrap:anywhere}"
    return files,css,warnings

def multipage_zip(site: MultiPageInput):
    files,css,warnings=build_pages(site)
    out=BytesIO()
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        for name,html in files.items(): z.writestr(name,html)
        z.writestr("style.css",css)
        z.writestr("README.txt","Open index.html. Keep all files together.\n"+"\n".join(warnings)+"\nMandatory requirements:\n"+"\n".join(site.home.brief.mandatory)+"\nAcceptance criteria:\n"+"\n".join(site.home.brief.acceptance))
    return out.getvalue()
