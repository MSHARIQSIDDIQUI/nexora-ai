"""Original curated design directions; no external assets or scraping."""
PRESETS = [
    ("luxury-editorial","Luxury Editorial","#181716","#F9F3E8","#785A30","Georgia","Arial",["fashion","jewellery","luxury"],"Editorial split hero","Restrained fades"),
    ("technology","Technology","#101827","#F4F7FC","#315AC7","Arial","Arial",["software","ai","technology"],"Product-led hero","Subtle transitions"),
    ("swiss","Swiss Minimalism","#171717","#FFFFFF","#A52121","Arial","Arial",["architecture","consulting"],"Asymmetric grid","Minimal motion"),
    ("bento","Bento Grid","#172033","#F4F6FA","#4D45AD","Arial","Arial",["saas","productivity"],"Modular grid","Card transitions"),
    ("cinematic","Cinematic Immersive","#201C19","#FFF8EF","#795637","Georgia","Arial",["hotel","events","real estate"],"Full-width hero","Gentle reveal"),
    ("organic","Organic Modern","#283D32","#F5F5E9","#49684C","Georgia","Arial",["beauty","wellness","lifestyle"],"Image and text split","Soft fades"),
    ("brutalist","Neo-Brutalism","#171717","#FFF8DA","#8C234C","Arial","Arial",["creative","agency"],"Bold stacked blocks","Direct transitions"),
    ("corporate","Corporate Elegance","#142D49","#FFFFFF","#245B87","Georgia","Arial",["finance","legal","business"],"Service-led hero","Minimal motion"),
]
def luminance(hex_color):
    rgb=[int(hex_color[i:i+2],16)/255 for i in (1,3,5)]
    rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    return sum(v*w for v,w in zip(rgb,(.2126,.7152,.0722)))
def contrast(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return round((y+.05)/(x+.05),2)
def catalog(niche=""):
    query=niche.strip().lower()
    result=[]
    for key,name,fg,bg,accent,heading,body,tags,layout,motion in PRESETS:
        result.append(dict(id=key,name=name,colors=dict(text=fg,background=bg,accent=accent),fonts=dict(heading=heading,body=body),niches=tags,layout=layout,motion=motion,match=bool(query and query in tags),text_contrast=contrast(fg,bg),accent_contrast=contrast(accent,bg),guidelines=["Use semantic landmarks and visible keyboard focus","Respect reduced-motion preferences","Use responsive layouts and descriptive labels","Verify contrast for every rendered component","Use licensed or client-provided assets"]))
    return sorted(result,key=lambda p:not p["match"])
