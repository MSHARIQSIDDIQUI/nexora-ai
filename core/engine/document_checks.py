"""Static DOCX review and resource-bounded PDF rendering; no external link access."""
import io
import json
import math
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/package/2006/relationships}"

def word_checks(data, doc, names, check, blocked):
    paragraphs = [p for p in doc.paragraphs if p.text.strip()]
    headings = [p for p in paragraphs if p.style and (p.style.name.startswith("Heading") or p.style.name=="Title")]
    text_parts = []
    external = 0
    tracked = 0
    fields = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in sorted(names):
            if not name.startswith("word/") or not name.endswith((".xml",".rels")):
                continue
            raw = z.read(name)
            if re.search(br"<!\s*(?:DOCTYPE|ENTITY)",raw,re.I):
                raise ValueError("Unsafe XML declaration")
            root = ET.fromstring(raw)
            if name.endswith(".rels"):
                external += sum(x.get("TargetMode","").lower()=="external" for x in root.iter(R+"Relationship"))
            elif re.fullmatch(r"word/(?:document|header\d+|footer\d+|footnotes|endnotes)\.xml",name):
                for p in root.iter(W+"p"):
                    text_parts.append("".join(n.text or "" for n in p.iter(W+"t")))
                tracked += sum(1 for tag in ("ins","del","moveFrom","moveTo") for _ in root.iter(W+tag))
                fields += sum(1 for _ in root.iter(W+"instrText"))
    text="\n".join(text_parts)
    images=sum(n.startswith("word/media/") and not n.endswith("/") for n in names)
    check("Document content inventory",True,f"{len(paragraphs)} body paragraphs; {len(headings)} styled headings/titles; {len(doc.tables)} top-level tables; {images} media parts; {len(text.split())} whitespace-delimited words in main text/header/footer/note parts.")
    bad=0
    for section in doc.sections:
        width,height=section.page_width,section.page_height
        left,right,top,bottom=section.left_margin,section.right_margin,section.top_margin,section.bottom_margin
        if width is not None and height is not None:
            if width<=0 or height<=0 or (left is not None and right is not None and left+right>=width) or (top is not None and bottom is not None and top+bottom>=height):
                bad+=1
    check("Explicit page geometry",bad==0,f"{len(doc.sections)} sections; {bad} invalid explicit page dimensions or combined margins. Not a pagination test.")
    placeholders=len(re.findall(r"\b(?:TODO|TBD|lorem ipsum)\b|\[insert [^\]\n]{1,80}\]",text,re.I))
    if placeholders:
        blocked("Potential unfinished text",f"{placeholders} placeholder-like matches; confirm whether intentional.")
    if tracked or fields:
        blocked("Tracked changes and document fields",f"{tracked} revision elements; {fields} field instruction nodes. Review their intended final state; fields were not updated.")
    if external:
        blocked("External document relationships",f"{external} external relationships found. Verify links and dependencies; no target was accessed.")

def pdf_checks(data,check,blocked):
    # Use a trusted fixed worker, never uploaded code. Linux host limits memory and CPU.
    if not sys.platform.startswith("linux"):
        blocked("Bounded PDF rendering","This check requires the Linux worker resource limits; review externally.")
        return
    try:
        proc=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("pdf_inspection_worker.py"))],
                            input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=15,check=False)
        if proc.returncode!=0 or len(proc.stdout)>32000:
            raise ValueError("PDF worker failed or exceeded resource limits")
        result=json.loads(proc.stdout)
        if not result.get("ok"):
            raise ValueError("PDF parser could not inspect the document")
    except (subprocess.TimeoutExpired,OSError,ValueError):
        check("PDF parsing and rendering",False,"PDF worker rejected the file, timed out or exceeded inspection limits. No visual approval.")
        return
    pages=result["pages"]
    check("PDF parsing and rendering",True,f"{pages} pages parsed and rasterized at bounded preview resolution; every page included (maximum 50).")
    check("PDF text and image inventory",True,f"{result['text_pages']} pages with extracted text; {result['characters']} extracted characters. Text extraction is not OCR or proof of completeness.")
    if result["blank"]:
        blocked("Potential visually blank PDF pages","Low-resolution pixel scan found no variation on pages "+", ".join(map(str,result["blank"]))+". Confirm whether intentional.")
    if result["text_pages"]<pages:
        blocked("Pages without extractable text",f"{pages-result['text_pages']} pages need visual/OCR review if text is expected.")
    blocked("PDF actions and security","No embedded scripts, attachments, form actions or external destinations were executed. This render is not a malware or accessibility certification.")
