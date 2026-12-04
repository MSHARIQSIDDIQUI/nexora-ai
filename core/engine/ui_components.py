"""Original reusable static website components. No remote dependencies."""
from html import escape
import re

COMPONENTS={
 "navigation":["classic","centered","minimal"],
 "hero":["editorial","centered","split","bold"],
 "services":["grid","list","bento"],
 "cta":["banner","centered"],
 "footer":["compact","columns"],
}
def component_catalog():
    return {k:list(v) for k,v in COMPONENTS.items()}

def render_component(kind, variant, data):
    if variant not in COMPONENTS.get(kind,[]): raise ValueError("Unknown component variant")
    def e(key): return escape(str(data.get(key,"")),quote=True)
    cls=f"{kind} {kind}--{variant}"
    if kind=="navigation":
        return f'<header class="{cls}"><a class="brand" href="#home">{e("brand")}</a><nav aria-label="Main navigation"><a href="#home">Home</a><a href="#services">Services</a><a href="#contact">Contact</a></nav></header>'
    if kind=="hero":
        return f'<section id="home" class="{cls}"><div><p class="eyebrow">{e("eyebrow")}</p><h1>{e("title")}</h1><p>{e("description")}</p><a class="action" href="#contact">{e("action") or "Contact us"}</a></div><div class="hero-art" aria-hidden="true"></div></section>'
    if kind=="services":
        items=data.get("items",[])
        if not isinstance(items,list) or len(items)>12: raise ValueError("Maximum 12 services")
        cards="".join('<article><h3>'+escape(str(i["title"]))+'</h3><p>'+escape(str(i["description"]))+'</p></article>' for i in items)
        return f'<section id="services" class="{cls}"><h2>{e("title") or "Our services"}</h2><div class="service-items">{cards}</div></section>'
    if kind=="cta":
        number=str(data.get("call_number",""))
        if number and not re.fullmatch(r"\+[1-9][0-9]{6,14}",number):
            raise ValueError("Supply an international phone number beginning with +")
        contact=f'<a class="action" href="tel:{number}">{number}</a>' if number else e("contact")
        return f'<section id="contact" class="{cls}"><h2>{e("title")}</h2><p>{e("description")}</p><p>{contact}</p></section>'
    return f'<footer class="{cls}"><strong>{e("brand")}</strong><p>{e("description")}</p></footer>'

CSS = """
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--body,Arial),sans-serif;line-height:1.6}h1,h2,h3{font-family:var(--heading,Georgia),serif;line-height:1.12;overflow-wrap:anywhere}h1{font-size:clamp(2.4rem,6vw,5rem);margin:.3em 0}h2{font-size:clamp(1.6rem,3vw,2.6rem)}a{color:inherit}a:focus-visible{outline:3px solid var(--accent);outline-offset:4px}header,section,footer{padding:clamp(1.25rem,5vw,5rem) max(5vw,calc((100vw - 1200px)/2))}.navigation{display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;border-bottom:1px solid currentColor;padding-block:1rem}.brand{font-weight:bold;text-decoration:none}.navigation nav{display:flex;gap:1.25rem;flex-wrap:wrap}.navigation--centered{justify-content:center}.navigation--minimal nav{font-size:.9rem}.hero{min-height:55vh;display:grid;align-items:center;gap:2rem}.hero--split,.hero--editorial{grid-template-columns:1.2fr 1fr}.hero--editorial .hero-art{border-radius:48% 48% 0 0}.hero--split .hero-art{border-radius:1rem}.hero-art{min-height:260px;background:linear-gradient(135deg,var(--accent),transparent);border:1px solid var(--accent)}.hero--centered,.hero--bold{text-align:center}.hero--centered .hero-art,.hero--bold .hero-art{display:none}.hero--bold h1{text-transform:uppercase}.eyebrow{letter-spacing:.15em;text-transform:uppercase;font-size:.8rem}.action{display:inline-block;border:2px solid var(--accent);padding:.7rem 1.2rem;text-decoration:none;font-weight:bold}.service-items{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}.service-items article{border:1px solid var(--accent);padding:1.5rem;border-radius:.5rem}.services--list .service-items{grid-template-columns:1fr}.services--bento .service-items article:first-child{grid-column:span 2}.cta{border-block:1px solid var(--accent)}.cta--centered{text-align:center}.footer--columns{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}@media(max-width:650px){.hero--split,.hero--editorial{grid-template-columns:1fr}.services--bento .service-items article:first-child{grid-column:auto}}@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""
