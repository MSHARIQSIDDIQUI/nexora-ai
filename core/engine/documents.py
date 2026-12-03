from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor

def document_template(kind, title, author, sections):
    if kind not in ("Proposal","Quotation","Report","Letter","Project documentation"):
        raise ValueError("Unsupported document type")
    if not title.strip() or len(title)>200 or len(author)>200 or not 1<=len(sections)<=30:
        raise ValueError("Invalid document metadata")
    if sum(len(h)+len(b) for h,b in sections)>100000:
        raise ValueError("Document exceeds content limit")
    d=Document()
    s=d.sections[0]
    s.top_margin=s.bottom_margin=Inches(.8)
    s.left_margin=s.right_margin=Inches(.85)
    normal=d.styles["Normal"]
    normal.font.name="Calibri"
    normal.font.size=Pt(11)
    normal.paragraph_format.space_after=Pt(8)
    for name in ("Title","Heading 1"):
        d.styles[name].font.color.rgb=RGBColor.from_string("302653")
    d.core_properties.title=title
    d.core_properties.author=author
    d.add_paragraph(kind.upper())
    d.add_heading(title,0)
    if author.strip(): d.add_paragraph(author)
    for heading,body in sections:
        if heading.strip(): d.add_heading(heading,1)
        for paragraph in body.splitlines():
            if paragraph.strip(): d.add_paragraph(paragraph)
    s.footer.paragraphs[0].text="Nexora | "+kind
    out=BytesIO()
    d.save(out)
    return out.getvalue()
