"""Compose original static websites from approved structured designs."""
from html import escape
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from typing import Literal
from pydantic import BaseModel, Field
from client_brief import ClientBrief
from design_intelligence import catalog, contrast
from ui_components import render_component, CSS

class Service(BaseModel):
    title: str = Field(min_length=1,max_length=200)
    description: str = Field(max_length=2000)

class WebsiteInput(BaseModel):
    brief: ClientBrief
    approved: Literal[True]
    preset: str
    title: str = Field(min_length=1,max_length=200)
    description: str = Field(max_length=2000)
    contact: str = Field(max_length=500)
    call_number: str = Field(default="",max_length=16,pattern=r"^(?:\+[1-9][0-9]{6,14})?$")
    services: list[Service] = Field(min_length=1,max_length=12)
    navigation: Literal["classic","centered","minimal"]="classic"
    hero: Literal["editorial","centered","split","bold"]="split"
    service_layout: Literal["grid","list","bento"]="grid"
    cta: Literal["banner","centered"]="centered"
    footer: Literal["compact","columns"]="compact"

def compose(site: WebsiteInput):
    p=next((p for p in catalog() if p["id"]==site.preset),None)
    if p is None: raise ValueError("Unknown design preset")
    colors={**p["colors"],**site.brief.colors}
    if contrast(colors["text"],colors["background"])<4.5:
        raise ValueError("Text and background contrast must reach 4.5:1")
    fonts={**p["fonts"]}
    allowed={"Arial","Georgia","Verdana","Tahoma","Trebuchet MS","Times New Roman"}
    for key,value in (("heading",site.brief.heading_font),("body",site.brief.body_font)):
        if value:
            if value not in allowed: raise ValueError("Unsupported local font; choose a supported system font")
            fonts[key]=value
    css=":root{--bg:"+colors["background"]+";--fg:"+colors["text"]+";--accent:"+colors["accent"]+";--heading:'"+fonts["heading"]+"';--body:'"+fonts["body"]+"'}\n"+CSS
    brand=site.brief.business
    nav=render_component("navigation",site.navigation,{"brand":brand})
    hero=render_component("hero",site.hero,{"title":site.title,"description":site.description,"eyebrow":brand})
    services=render_component("services",site.service_layout,{"items":[s.model_dump() for s in site.services]})
    cta=render_component("cta",site.cta,{"title":"Contact us","contact":site.contact,"call_number":site.call_number})
    footer=render_component("footer",site.footer,{"brand":brand})
    html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(site.title)+'</title><meta name="description" content="'+escape(site.description,quote=True)+'"><link rel="stylesheet" href="style.css"></head><body>'+nav+'<main>'+hero+services+cta+'</main>'+footer+'</body></html>'
    warnings=["Static single-page website only. No booking, payment, login or backend functionality is implemented.","Free-text instructions and reference URLs require separate review.","All client requirements and acceptance criteria remain unverified."]
    if contrast(colors["accent"],colors["background"])<3: warnings.append("Accent contrast may be insufficient for focus indicators.")
    return html,css,warnings

def website_zip(site: WebsiteInput):
    html,css,warnings=compose(site)
    output=BytesIO()
    with ZipFile(output,"w",ZIP_DEFLATED) as z:
        z.writestr("index.html",html)
        z.writestr("style.css",css)
        z.writestr("README.txt","Open index.html in a browser.\n\n"+ "\n".join(warnings)+"\n\nMandatory requirements to verify:\n"+"\n".join(site.brief.mandatory)+"\n\nAcceptance criteria:\n"+"\n".join(site.brief.acceptance))
    return output.getvalue()
