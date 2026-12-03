"""Private commercial trial: consolidate compatible sales CSV files into a report."""
import csv
import io
from decimal import Decimal
from processor import sales_summary
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

def build_report(inputs: list[str]) -> bytes:
    if not 1 <= len(inputs) <= 20:
        raise ValueError("Supply 1–20 CSV files")
    if sum(len(x.encode("utf-8")) for x in inputs) > 2_000_000:
        raise ValueError("Combined input exceeds 2 MB")
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["Source", "Records", "Revenue", "Cost", "Gross profit"])
    detail = wb.create_sheet("Transactions")
    detail.append(["Source", "Product", "Quantity", "Unit price", "Unit cost"])
    total = [0, Decimal(0), Decimal(0), Decimal(0)]
    for i, data in enumerate(inputs, 1):
        result = sales_summary(data)
        total[0] += result["records"]
        if total[0] > 10000:
            raise ValueError("Combined row limit exceeded")
        amounts = [Decimal(result[k]) for k in ("revenue", "cost", "gross_profit")]
        for j, amount in enumerate(amounts, 1):
            total[j] += amount
        ws.append([f"File {i}", result["records"], *map(float, amounts)])
        for row in csv.DictReader(io.StringIO(data)):
            detail.append([i, row["product"], int(Decimal(row["quantity"])), float(Decimal(row["unit_price"])), float(Decimal(row["unit_cost"]))])
            detail.cell(detail.max_row, 2).data_type = "s"
    ws.append(["Total", total[0], *map(float, total[1:])])
    for sheet in (ws, detail):
        sheet.freeze_panes = "A2"
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="24354B")
        for col in "ABCDE":
            sheet.column_dimensions[col].width = 23
    for row in ws.iter_rows(min_row=2,min_col=3,max_col=5):
        for cell in row:
            cell.number_format = "#,##0.00"
    detail.auto_filter.ref = detail.dimensions
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
