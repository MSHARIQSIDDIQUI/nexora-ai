from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

def pdf_report(kind, title, author, sections):
    if kind not in ("Report","Proposal","Quotation","Project summary","Client documentation"):
        raise ValueError("Unsupported report type")
    if not title.strip() or len(title)>200 or len(author)>200 or not 1<=len(sections)<=30:
        raise ValueError("Invalid report metadata")
    if sum(len(h)+len(b) for h,b in sections)>100000:
        raise ValueError("Report exceeds content limit")
    # Standard PDF fonts: deliberately reject unsupported scripts.
    for value in [title,author]+[v for pair in sections for v in pair]:
        try: value.encode("cp1252")
        except UnicodeEncodeError: raise ValueError("This version supports Western European text only") from None
        if any(ord(c)<32 and c not in "\n\r\t" for c in value):
            raise ValueError("Unsupported control character")
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=48,title=title,author=author)
    styles=getSampleStyleSheet()
    for name in ("Title","Heading1"):
        styles[name].textColor=HexColor("#302653")
    story=[Paragraph(escape(kind.upper()),styles["Normal"]),Spacer(1,12),Paragraph(escape(title),styles["Title"])]
    if author.strip(): story.append(Paragraph(escape(author),styles["Normal"]))
    for heading,body in sections:
        if heading.strip(): story.append(Paragraph(escape(heading),styles["Heading1"]))
        for line in body.splitlines():
            if line.strip(): story.extend([Paragraph(escape(line),styles["BodyText"]),Spacer(1,5)])
    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica",9)
        canvas.setFillColor(HexColor("#666666"))
        canvas.drawString(48,28,"Nexora | "+kind)
        canvas.drawRightString(A4[0]-48,28,str(document.page))
        canvas.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return out.getvalue()
