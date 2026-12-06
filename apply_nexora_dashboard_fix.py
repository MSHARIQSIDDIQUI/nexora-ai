from pathlib import Path
import shutil
import sys

ROOT = Path.cwd()
ENGINE = ROOT / "core" / "engine"
PAYLOAD = Path(__file__).resolve().parent / "patch" / "core" / "engine"

OLD = '''    d=list(w["Dashboard"].iter_rows(min_row=2,max_row=8,max_col=2,values_only=True))
    formulas=[f'=COUNTA(Inventory!A2:A{end})',f'=SUM(Inventory!G2:G{end})',f'=SUM(Inventory!J2:J{end})',f'=COUNTIF(Inventory!H2:H{end},"REORDER")',f'=COUNTIF(Inventory!H2:H{end},"NEGATIVE STOCK")',f'=COUNTIF(Inventory!H2:H{end},"DUPLICATE SKU")',f'=COUNTIF(Inventory!K2:K{end},"MISSING COST")']
    dashboard_ok=len(d)==7 and [row[1] for row in d]==formulas and any(n.startswith("xl/charts/chart") and n.endswith(".xml") for n in names)
    check("Dashboard formulas and chart",dashboard_ok,"Seven summary formulas compared; chart part inspected")
'''

NEW = '''    dashboard=w["Dashboard"]
    d=list(dashboard.iter_rows(min_row=2,max_row=dashboard.max_row or 8,max_col=2,values_only=True))
    while d and not any(value is not None for value in d[-1]):
        d.pop()
    formulas=[f'=COUNTA(Inventory!A2:A{end})',f'=SUM(Inventory!G2:G{end})',f'=SUM(Inventory!J2:J{end})',f'=COUNTIF(Inventory!H2:H{end},"REORDER")',f'=COUNTIF(Inventory!H2:H{end},"NEGATIVE STOCK")',f'=COUNTIF(Inventory!H2:H{end},"DUPLICATE SKU")',f'=COUNTIF(Inventory!K2:K{end},"MISSING COST")']
    extended=[f'=COUNTIF(Inventory!K2:K{end},"INVALID COST")',
              '=SUM(COUNTIF(Transactions!E2:E2001,"MISSING SKU"),COUNTIF(Transactions!E2:E2001,"UNKNOWN SKU"),COUNTIF(Transactions!E2:E2001,"DUPLICATE SKU"),COUNTIF(Transactions!E2:E2001,"INVALID TYPE"),COUNTIF(Transactions!E2:E2001,"INVALID QTY"),COUNTIF(Transactions!E2:E2001,"INVALID DATE"))',
              '=IF(SUM(B6:B10)>0,"REVIEW REQUIRED","OK")']
    actual_dashboard=[row[1] for row in d]
    dashboard_formula_ok=(actual_dashboard==formulas or
                          (formula_contract=="hardened" and actual_dashboard==formulas+extended))
    chart_parts=[n for n in names if n.lower().endswith(".xml") and "/charts/" in n.lower()]
    dashboard_ok=dashboard_formula_ok and bool(chart_parts)
    check("Dashboard formulas and chart",dashboard_ok,
          f"{len(actual_dashboard)} summary formulas compared; {len(chart_parts)} chart part(s) inspected")
'''


def main():
    artifact_qa = ENGINE / "artifact_qa.py"
    if not artifact_qa.is_file():
        raise SystemExit("Run from the Nexora repository root; core/engine/artifact_qa.py was not found.")
    test_payload = PAYLOAD / "test_inventory_dashboard_compat.py"
    if not test_payload.is_file():
        raise SystemExit("Patch test payload is missing. No files were changed.")

    source = artifact_qa.read_text(encoding="utf-8")
    if NEW.strip() in source:
        updated = source
        print("Dashboard compatibility fix is already installed.")
    else:
        if source.count(OLD) != 1:
            raise SystemExit("Could not find the expected dashboard validation block exactly once. No files were changed.")
        updated = source.replace(OLD, NEW, 1)

    # The extended dashboard formulas are checked as an exact approved contract.
    # The restricted evaluator intentionally evaluates only the first seven
    # inventory summary formulas; pass that bounded subset to it.
    old_call = "observations=inventory_fixture(rows,d,capacity)"
    new_call = "observations=inventory_fixture(rows,d[:7],capacity)"
    if old_call in updated:
        updated = updated.replace(old_call, new_call, 1)
    elif new_call not in updated:
        raise SystemExit("Could not locate the restricted inventory fixture call. No files were changed.")

    backup_dir = ENGINE / ".nexora_dashboard_fix_backups"
    backup_dir.mkdir(exist_ok=True)
    backup = backup_dir / "artifact_qa.py.before-dashboard-compat-fix"
    if not backup.exists():
        shutil.copy2(artifact_qa, backup)
    shutil.copy2(test_payload, ENGINE / "test_inventory_dashboard_compat.py")
    artifact_qa.write_text(updated, encoding="utf-8")

    print("Dashboard compatibility fix installed locally.")
    print("Backup: core/engine/.nexora_dashboard_fix_backups/artifact_qa.py.before-dashboard-compat-fix")
    print("Run: cd core/engine && python -m unittest discover -v")
    print("No commit, push, or Render deployment was performed.")


if __name__ == "__main__":
    main()
