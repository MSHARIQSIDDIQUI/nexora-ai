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
    ("heritage","Heritage Classic","#30251D","#FFF5E3","#80552B","Georgia","Arial",["heritage","museum","antiques"],"Editorial split hero","Restrained fades"),
    ("coastal","Coastal Calm","#173D49","#F0FAFA","#226D77","Georgia","Arial",["travel","resort","spa"],"Product-led hero","Minimal motion"),
    ("monochrome","Monochrome Studio","#161616","#FAFAFA","#555555","Arial","Arial",["photography","portfolio"],"Asymmetric grid","Subtle transitions"),
    ("botanical","Botanical Editorial","#243B29","#F4F8EC","#48673D","Georgia","Arial",["florist","garden","organic"],"Modular grid","Restrained fades"),
    ("industrial","Industrial Precision","#242A30","#F1F3F5","#87501F","Arial","Arial",["manufacturing","engineering"],"Editorial split hero","Minimal motion"),
    ("medical","Clinical Clarity","#163B4A","#F4FAFC","#176B75","Arial","Arial",["clinic","dentist","healthcare"],"Product-led hero","Subtle transitions"),
    ("academic","Academic Heritage","#242E43","#F8F5EC","#77502B","Georgia","Arial",["education","university","school"],"Asymmetric grid","Restrained fades"),
    ("culinary","Culinary Artisan","#34241C","#FFF5E8","#923C28","Georgia","Arial",["restaurant","bakery","cafe"],"Modular grid","Minimal motion"),
    ("sport","Athletic Energy","#18221C","#F4F8EE","#376522","Arial","Arial",["fitness","sports","gym"],"Editorial split hero","Subtle transitions"),
    ("playful","Playful Geometry","#29233D","#FFF3F8","#91416D","Arial","Arial",["children","toys","daycare"],"Product-led hero","Restrained fades"),
    ("gallery","Gallery White","#222222","#FFFFFF","#70564D","Georgia","Arial",["art","gallery","artist"],"Asymmetric grid","Minimal motion"),
    ("night","Midnight Digital","#F1F5FF","#141B30","#A9BFFF","Arial","Arial",["gaming","cybersecurity"],"Modular grid","Subtle transitions"),
    ("desert","Desert Modern","#3D2C25","#FFF0DF","#965032","Georgia","Arial",["interiors","ceramics"],"Editorial split hero","Restrained fades"),
    ("nordic","Nordic Simplicity","#29343B","#F4F6F4","#48666B","Arial","Arial",["furniture","homeware"],"Product-led hero","Minimal motion"),
    ("romantic","Romantic Editorial","#432A36","#FFF4F6","#8D4564","Georgia","Arial",["wedding","bridal"],"Asymmetric grid","Subtle transitions"),
    ("civic","Civic Trust","#17344D","#F6F9FC","#285F89","Arial","Arial",["nonprofit","community"],"Modular grid","Restrained fades"),
    ("retro","Retro Print","#382D23","#FFF1D5","#8B412B","Georgia","Arial",["vintage","record store"],"Editorial split hero","Minimal motion"),
    ("financial","Financial Modern","#17382F","#F2F8F5","#27664D","Arial","Arial",["accounting","investment"],"Product-led hero","Subtle transitions"),
    ("journal","Journal Editorial","#252525","#FAF7F0","#824136","Georgia","Arial",["news","blog","publishing"],"Asymmetric grid","Restrained fades"),
    ("hospitality","Hospitality Luxe","#332B23","#FFF9EE","#80613B","Georgia","Arial",["hospitality","guesthouse"],"Modular grid","Minimal motion"),
    ("urban","Urban Contemporary","#25252D","#F5F5F8","#59478C","Arial","Arial",["streetwear","music"],"Editorial split hero","Subtle transitions"),
    ("eco","Eco Future","#19382D","#EFF9F1","#326B4A","Arial","Arial",["sustainability","energy"],"Product-led hero","Restrained fades"),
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
