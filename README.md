# Nexora dashboard compatibility fix

This is a small follow-up patch for the current `fix/revision-validation-contract` branch. It addresses the remaining false failure seen when inspecting `nexora-inventory-repaired.xlsx`.

## Confirmed issue

The repaired workbook stores its chart at `xl/drawings/charts/chart1.xml`, while the validator only recognizes `xl/charts/chart*.xml`. The first seven dashboard formulas match the existing approved contract, but the workbook also includes three approved guarded metrics: invalid unit costs, transaction errors, and data quality. The old validator reads only seven rows and rejects the chart path.

The restricted evaluator only needs the first seven dashboard formulas for its existing stock/valuation scenarios. The patch therefore validates all seven or ten dashboard formulas against exact allow-listed contracts, recognizes either chart path, and passes only the first seven formulas to the bounded evaluator. Unknown formulas remain failures.

## Apply

1. Check out `fix/revision-validation-contract`.
2. Extract this ZIP into the repository root.
3. Run `python apply_nexora_dashboard_fix.py` from the repository root.
4. Run `cd core/engine && python -m unittest discover -v`.
5. Review the diff and wait for the full GitHub Actions workflow to pass before deployment.

The script backs up `core/engine/artifact_qa.py` in `core/engine/.nexora_dashboard_fix_backups/`. It does not commit, push, or deploy.

## Scope

This patch does not certify Excel recalculation, validation dropdown interaction, or client acceptance. Those remain blocked until checked in a trusted spreadsheet application.
