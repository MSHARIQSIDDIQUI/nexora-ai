"""Curated font recommendations and original decorative asset recipes.
Font names are recommendations, not bundled files or verified licenses.
"""
PAIR_GROUPS=[
("luxury",["Cormorant Garamond","Bodoni Moda","Playfair Display","DM Serif Display","Libre Baskerville"],["Inter","Montserrat","DM Sans","Manrope"]),
("technology",["Space Grotesk","Sora","Outfit","Plus Jakarta Sans","IBM Plex Sans"],["Inter","DM Sans","Manrope","Source Sans 3"]),
("editorial",["Fraunces","Lora","Literata","Newsreader","Spectral"],["Work Sans","Public Sans"]),
]
def typography_catalog():
    result=[]
    for style,headings,bodies in PAIR_GROUPS:
        for heading in headings:
            for body in bodies:
                result.append({"style":style,"heading":heading,"body":body,"language":"Latin","fallback_heading":"Georgia" if style!="technology" else "Arial","fallback_body":"Arial","status":"recommended; font files not bundled"})
    result.extend([
        {"style":"Urdu editorial","heading":"Noto Nastaliq Urdu","body":"Noto Sans Arabic","language":"Urdu","direction":"rtl","status":"recommended; font files not bundled"},
        {"style":"Arabic editorial","heading":"Amiri","body":"Noto Sans Arabic","language":"Arabic","direction":"rtl","status":"recommended; font files not bundled"},
        {"style":"Arabic modern","heading":"Cairo","body":"Tajawal","language":"Arabic","direction":"rtl","status":"recommended; font files not bundled"},
    ])
    return result

DECORATIONS={
 "soft-glow":"radial-gradient(ellipse at top right,var(--accent),transparent 65%)",
 "diagonal":"linear-gradient(135deg,var(--accent),transparent 70%)",
 "fine-lines":"repeating-linear-gradient(45deg,transparent 0 12px,var(--accent) 12px 13px)",
 "dots":"radial-gradient(var(--accent) 1px,transparent 1px)",
 "editorial-frame":"none",
}
def visual_catalog():
    return {"decorations":[{"id":k,"background":v,"background_size":"20px 20px" if k=="dots" else "auto","border":"1px solid var(--accent)" if k=="editorial-frame" else "none"} for k,v in DECORATIONS.items()],"asset_policy":{"client_uploads":"planned; require permission and validation","stock_photography":"planned; record source and license before use","fonts":"verify each font license and retain notices before bundling","remote_loading":False}}
