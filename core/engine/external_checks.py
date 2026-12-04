"""Bounded static checks. No formula execution, external link fetching or arbitrary code."""
import csv
import io
import json
import re
import zipfile
from xml.etree import ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def _chart_part_count(names):
    return sum(1 for name in names if name.endswith(".xml") and
               (name.startswith("xl/charts/chart") or name.startswith("xl/drawings/charts/chart")))
def workbook_checks(data, names, check, blocked):
    cells = formulas = errors = bad_refs = cached = validations = 0
    samples = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in sorted(names):
            if not re.fullmatch(r"xl/worksheets/[^/]+\.xml", name):
                continue
            raw = z.read(name)
            if re.search(br"<!\s*(?:DOCTYPE|ENTITY)", raw, re.I):
                raise ValueError("Unsafe XML declaration")
            for _, node in ET.iterparse(io.BytesIO(raw), events=("end",)):
                if node.tag == NS + "c":
                    cells += 1
                    if cells > 250_000:
                        raise ValueError("Workbook cell scan limit exceeded")
                    f = node.find(NS+"f")
                    v = node.find(NS+"v")
                    if f is not None:
                        formulas += 1
                        if v is not None and v.text is not None:
                            cached += 1
                        # Literal text may intentionally mention #REF!, so exclude quoted strings.
                        text = re.sub(r'"(?:[^"]|"")*"', "", f.text or "")
                        if "#REF!" in text.upper():
                            bad_refs += 1
                            if len(samples)<10: samples.append(name+":"+str(node.get("r","?")))
                    if node.get("t") == "e":
                        errors += 1
                        if len(samples)<10: samples.append(name+":"+str(node.get("r","?")))
                    node.clear()
                elif node.tag == NS+"dataValidation":
                    validations += 1
                    node.clear()
                elif node.tag == NS+"row":
                    node.clear()
    check("Formula reference and stored-error scan",errors==0 and bad_refs==0,
          f"{cells} serialized cells; {formulas} formulas; {bad_refs} explicit broken references; {errors} stored error cells."
          + (" Locations: "+", ".join(samples) if samples else ""))
    check("Workbook structure inventory",True,f"{cached}/{formulas} formula cells have stored results; {validations} validation rules; {_chart_part_count(names)} chart parts. Presence is not functional proof.")
    if any(n.startswith("xl/externalLinks/") or n=="xl/connections.xml" for n in names):
        blocked("External workbook dependencies","External link or connection parts detected. Review authorized dependencies before opening; no connection was made.")

def _unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("Duplicate JSON key")
        result[k]=v
    return result

def _invalid_constant(value):
    raise ValueError("Non-standard JSON numeric constant")

def data_checks(kind,data,check,blocked):
    text=data.decode("utf-8-sig",errors="strict")
    if kind=="external_json":
        value=json.loads(text,object_pairs_hook=_unique,parse_constant=_invalid_constant)
        check("Strict JSON syntax",True,f"Root type: {type(value).__name__}; duplicate keys and non-standard constants rejected.")
        blocked("JSON schema and source accuracy","Compare against client schema and original data; successful parsing is not semantic validation.")
        return
    reader=csv.reader(io.StringIO(text,newline=""),strict=True)
    header=next(reader,[])
    if len(header)>1000: raise ValueError("CSV column limit exceeded")
    good=bool(header) and all(x.strip() for x in header) and len({x.strip().casefold() for x in header})==len(header)
    check("CSV header",good,f"{len(header)} columns; nonblank unique headers required for this data-table profile.")
    count=bad=blank=0
    for row in reader:
        count+=1
        if count>100_000: raise ValueError("CSV row limit exceeded")
        if len(row)!=len(header): bad+=1
        blank+=sum(not x.strip() for x in row)
    check("CSV record widths",bad==0,f"{count} data rows; {bad} inconsistent widths; {blank} blank fields. Blanks may be legitimate.")
    blocked("CSV schema and source accuracy","Review required fields, types, duplicates, spreadsheet formula injection risks and source reconciliation against the client brief.")
