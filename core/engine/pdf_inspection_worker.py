"""Fixed-purpose isolated PDFium worker. Receives PDF bytes, emits counts only."""
import json
import math
import resource
import sys

def main():
    resource.setrlimit(resource.RLIMIT_AS,(320_000_000,320_000_000))
    resource.setrlimit(resource.RLIMIT_CPU,(8,9))
    resource.setrlimit(resource.RLIMIT_FSIZE,(0,0))
    import pypdfium2 as pdfium
    data=sys.stdin.buffer.read(4_000_001)
    if not data or len(data)>4_000_000:
        raise ValueError("size")
    doc=pdfium.PdfDocument(data)
    try:
        pages=len(doc)
        if not 1<=pages<=50:
            raise ValueError("page limit")
        blank=[]; text_pages=0; characters=0
        for i in range(pages):
            page=doc[i]
            try:
                w,h=page.get_size()
                if not all(math.isfinite(x) and 0<x<=20000 for x in (w,h)):
                    raise ValueError("page geometry")
                tp=page.get_textpage()
                try:
                    text=tp.get_text_range()
                    if text.strip(): text_pages+=1
                    characters+=len(text)
                    if characters>2_000_000: raise ValueError("text limit")
                finally: tp.close()
                bitmap=page.render(scale=min(1,600/max(w,h)))
                try:
                    img=bitmap.to_pil().convert("L")
                    try:
                        lo,hi=img.getextrema()
                        if lo==hi: blank.append(i+1)
                    finally: img.close()
                finally: bitmap.close()
            finally: page.close()
        return {"ok":True,"pages":pages,"text_pages":text_pages,"characters":characters,"blank":blank}
    finally: doc.close()

if __name__=="__main__":
    try: print(json.dumps(main()))
    except Exception: print('{"ok":false}')
