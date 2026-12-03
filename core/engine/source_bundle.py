"""Package untrusted source as inert ZIP data; never extract or execute."""
import re
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from pydantic import BaseModel, Field

class SourceFile(BaseModel):
    path: str = Field(min_length=1,max_length=200)
    content: str = Field(max_length=2000000)

class SourceBundle(BaseModel):
    files: list[SourceFile] = Field(min_length=1,max_length=100)

def package_source(bundle: SourceBundle):
    seen=set()
    total=0
    reserved={"con","prn","aux","nul",*(f"com{i}" for i in range(1,10)),*(f"lpt{i}" for i in range(1,10))}
    for f in bundle.files:
        parts=f.path.split("/")
        key=f.path.lower()
        if key in seen or any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*",p) or p.endswith(".") or p.split(".")[0].lower() in reserved for p in parts):
            raise ValueError("Unsafe or duplicate path")
        seen.add(key)
        total+=len(f.content.encode("utf-8"))
        if total>2000000: raise ValueError("Bundle exceeds 2 MB")
    if any("/".join(k.split("/")[:i]) in seen for k in seen for i in range(1,len(k.split("/")))):
        raise ValueError("File and directory conflict")
    out=BytesIO()
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        for f in bundle.files: z.writestr(f.path,f.content)
    return out.getvalue()
