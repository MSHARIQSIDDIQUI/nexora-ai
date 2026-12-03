import csv
import io
from decimal import Decimal, InvalidOperation

def clean_csv(data: str, trim: bool=True, deduplicate: bool=True) -> dict:
    if len(data.encode("utf-8"))>1_000_000:
        raise ValueError("CSV exceeds 1 MB")
    try:
        reader=csv.reader(io.StringIO(data.removeprefix("\ufeff")),strict=True)
        header=next(reader,[])
        header=[h.strip() for h in header]
        if not header or len(header)>100 or any(not h for h in header) or len(set(header))!=len(header):
            raise ValueError("Require 1–100 unique nonempty column names")
        rows=[]; seen=set(); duplicates=0; changed=0; total=0
        for row in reader:
            total+=1
            if total>10000 or len(row)!=len(header):
                raise ValueError("Row limit exceeded or inconsistent column count")
            cleaned=tuple(v.strip() if trim else v for v in row)
            changed+=sum(a!=b for a,b in zip(row,cleaned))
            if cleaned in seen:
                duplicates+=1
                if deduplicate: continue
            seen.add(cleaned); rows.append(cleaned)
    except csv.Error as exc:
        raise ValueError("Malformed CSV") from exc
    profiles=[]
    for i,name in enumerate(header):
        values=[r[i] for r in rows if r[i].strip()]
        profile={"column":name,"missing":len(rows)-len(values),"distinct_nonempty":len(set(values)),"type":"empty" if not values else "text_or_mixed"}
        if values:
            try:
                nums=[Decimal(v) for v in values]
                if all(n.is_finite() and abs(n)<=Decimal("1e18") and n.as_tuple().exponent>=-12 for n in nums):
                    profile.update(type="numeric_candidate",minimum=str(min(nums)),maximum=str(max(nums)),mean=str(sum(nums)/len(nums)))
            except (InvalidOperation, ValueError): pass
        profiles.append(profile)
    missing=sum(p["missing"] for p in profiles)
    cells=len(rows)*len(header)
    out=io.StringIO(newline="")
    writer=csv.writer(out)
    # Protect spreadsheet exports from formula injection; report changes separately.
    escaped=0
    for row in [header]+rows:
        safe=[]
        for v in row:
            if v.lstrip().startswith(("=","+","-","@")) or v.startswith(("\t","\r","\n")):
                try: numeric=Decimal(v).is_finite()
                except InvalidOperation: numeric=False
                if not numeric:
                    v="'"+v; escaped+=1
            safe.append(v)
        writer.writerow(safe)
    return {"input_rows":total,"output_rows":len(rows),"duplicates_detected":duplicates,"duplicates_removed":total-len(rows),"trimmed_cells":changed,"spreadsheet_escaped_cells":escaped,"missing_cells":missing,"completeness_percent":round(100*(cells-missing)/cells,2) if cells else None,"columns":profiles,"cleaned_csv":out.getvalue()}
