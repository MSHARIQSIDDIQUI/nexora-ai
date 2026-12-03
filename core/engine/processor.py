from decimal import Decimal, InvalidOperation
import csv
import io

def sales_summary(data: str) -> dict:
    if len(data.encode("utf-8")) > 1_000_000:
        raise ValueError("CSV exceeds 1 MB")
    reader = csv.DictReader(io.StringIO(data))
    if reader.fieldnames != ["product", "quantity", "unit_price", "unit_cost"]:
        raise ValueError("Expected product,quantity,unit_price,unit_cost")
    revenue = cost = Decimal("0")
    count = 0
    for row in reader:
        count += 1
        if count > 10000 or None in row or not row["product"] or not row["product"].strip():
            raise ValueError("Invalid record or row limit exceeded")
        try:
            q, p, c = (Decimal(row[k]) for k in ("quantity", "unit_price", "unit_cost"))
            if any(not x.is_finite() or x < 0 or x > 10**9 or x.as_tuple().exponent < -2 for x in (q,p,c)):
                raise ValueError("Invalid numeric range or precision")
            if q != q.to_integral_value():
                raise ValueError("Quantity must be integral")
        except (InvalidOperation, TypeError):
            raise ValueError("Invalid numeric value") from None
        revenue += q*p
        cost += q*c
    return {"records":count,"revenue":format(revenue,".2f"),"cost":format(cost,".2f"),"gross_profit":format(revenue-cost,".2f")}
