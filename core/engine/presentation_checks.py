"""Read bounded PPTX XML without rendering, resolving network links or executing content."""
import io
import re
import posixpath
import zipfile
from xml.etree import ElementTree as ET

P="{http://schemas.openxmlformats.org/presentationml/2006/main}"
A="{http://schemas.openxmlformats.org/drawingml/2006/main}"
R="{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL="{http://schemas.openxmlformats.org/package/2006/relationships}"

def inspect_presentation(data,names,check,blocked):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        def xml(name):
            raw=z.read(name)
            if re.search(br"<!\s*(?:DOCTYPE|ENTITY)",raw,re.I) or b"\x00" in raw:
                raise ValueError("Unsupported or unsafe XML encoding")
            return ET.fromstring(raw)
        if not {"[Content_Types].xml","ppt/presentation.xml","ppt/_rels/presentation.xml.rels"}<=names:
            check("Presentation structure",False,"Missing required presentation parts")
            return
        root=xml("ppt/presentation.xml")
        rels=xml("ppt/_rels/presentation.xml.rels")
        mapping={r.get("Id"):r for r in rels.iter(REL+"Relationship")}
        slide_ids=root.findall(P+"sldIdLst/"+P+"sldId")
        if not 1<=len(slide_ids)<=100:
            raise ValueError("Presentation slide count outside 1–100")
        size=root.find(P+"sldSz")
        width=int(size.get("cx","0")) if size is not None else 0
        height=int(size.get("cy","0")) if size is not None else 0
        check("Slide dimensions",width>0 and height>0,f"Slide size {width} × {height} EMU")
        targets=[]; missing=0
        for item in slide_ids:
            rel=mapping.get(item.get(R+"id"))
            if rel is None or rel.get("TargetMode","").lower()=="external" or not rel.get("Type","").endswith("/slide"):
                missing+=1;continue
            target=rel.get("Target","")
            path=posixpath.normpath(target.lstrip("/") if target.startswith("/") else posixpath.join("ppt",target))
            if path not in names or not re.fullmatch(r"ppt/slides/[^/]+\.xml",path):
                missing+=1;continue
            targets.append(path)
        check("Presentation slide relationships",missing==0 and len(set(targets))==len(targets),f"{len(slide_ids)} declared slides; {missing} unresolved slide relationships")
        active=[n for n in names if "vbaproject" in n.lower() or n.lower().startswith(("ppt/embeddings/","ppt/activex/"))]
        check("Embedded executable or OLE content",not active,f"{len(active)} macro/embedded/ActiveX parts detected")
        external=0;broken=0
        for name in sorted(n for n in names if n.startswith("ppt/") and n.endswith(".rels")):
            base_dir=posixpath.dirname(posixpath.dirname(name))
            for rel in xml(name).iter(REL+"Relationship"):
                if rel.get("TargetMode","").lower()=="external":
                    external+=1;continue
                target=rel.get("Target","")
                # package-relative relationship target; percent escapes require manual review
                path=posixpath.normpath(target.lstrip("/") if target.startswith("/") else posixpath.join(base_dir,target))
                if not target or path not in names:broken+=1
        check("Internal presentation relationships",broken==0,f"{broken} unresolved internal relationship targets")
        empty=[];placeholders=[];outside=[];characters=0;shapes=0
        for i,name in enumerate(targets,1):
            slide=xml(name)
            text=" ".join(n.text or "" for n in slide.iter(A+"t"))
            characters+=len(text)
            if not text.strip():empty.append(i)
            if re.search(r"\b(?:TODO|TBD|lorem ipsum)\b|\[insert [^\]\n]{1,80}\]",text,re.I):placeholders.append(i)
            tree=slide.find(P+"cSld/"+P+"spTree")
            if tree is None:continue
            for shape in tree:
                if shape.tag not in (P+"sp",P+"pic",P+"graphicFrame"):continue
                shapes+=1
                transform=shape.find(P+"spPr/"+A+"xfrm")
                if transform is None:transform=shape.find(P+"xfrm")
                if transform is None:continue
                off=transform.find(A+"off");ext=transform.find(A+"ext")
                if off is None or ext is None or width<=0 or height<=0:continue
                x=int(off.get("x","0"));y=int(off.get("y","0"));w=int(ext.get("cx","0"));h=int(ext.get("cy","0"))
                if x<0 or y<0 or x+w>width or y+h>height:
                    if i not in outside:outside.append(i)
        check("Slide content inventory",True,f"{len(targets)} slide parts parsed; {shapes} top-level shapes/pictures/frames; {characters} extracted text characters")
        if empty:blocked("Slides without extracted text","Review image-only or empty slides: "+", ".join(map(str,empty)))
        if placeholders:blocked("Potential unfinished slide text","Review placeholder-like text on slides "+", ".join(map(str,placeholders)))
        if outside:blocked("Potential off-slide objects","Unrotated top-level shape bounds extend beyond slides "+", ".join(map(str,outside))+". May be intentional bleed; grouped/rotated objects not evaluated.")
        if external:blocked("External presentation relationships",f"{external} external targets; no links accessed.")
        blocked("Presentation visual and functional review","Render every slide in a trusted presentation tool; check text overflow, fonts, layouts, accessibility, animations, transitions, links and client requirements. XML inspection is not rendering.")
