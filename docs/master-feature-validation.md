# Master feature validation register — baseline 2026-12-04
Production baseline: 43d7cce461536adc12b78f19ced8f76aea87eeeb.
Freeze feature expansion while outcome coverage is audited. A suite pass is not certification of every feature. PASS means observed result matched the stated expectation only. PARTIAL means a narrower behavior passed; BLOCKED means external dependency/evidence unavailable. Tests use synthetic data except labeled public provider retrieval. No real clients, payments, outreach, production mutation, or additional expenditure authorized.

## Verified baseline
Evidence: GitHub Actions run 47337927912, job 145057977840; 84 Python and 16 Node tests passed; hosted mobile/desktop step passed. Live providers: run 47335772480 (previous release 0a2b0a1).
| ID | Advertised feature | Fixture and expected result | Observed evidence | Status | Remaining validation |
|---|---|---|---|---|---|
| INV-01 | Inventory workbook | 50 product rows, stock/reorder formulas | test_inventory_template_structure passed | PARTIAL | Populate products, recalculate in Excel, compare totals, negative stock, invalid SKU, dashboard |
| FIN-01 | Financial workbook | Monthly income/expense and budget formulas | test_all_ten_real_outputs and altered formula rejection passed | PARTIAL | Actual spreadsheet recalculation and year boundaries |
| INVCE-01 | Invoice workbook | 20 lines, discount/tax formulas | generated file inspection, altered formula rejection | PARTIAL | Actual recalculation including discounts, tax, payment and overpayment |
| REPORT-01 | Sales consolidation | 2 supplied CSVs: revenue 425, cost 262.50, profit 162.50 | test_reconciliation passed | PASS engine | New browser-download trial scheduled in audit CI |
| JOURNAL-01 | Double-entry journal | 100.10 opening, 12.35 expense, cash 87.75 | test_actual_workbook_and_tampered_balance passed; modified cell detected | PASS engine | New end-to-end project trial, source completeness and account coding |
| COMMERCE-01 | Shopping cart | 2 × 100, 10% discount, 15% tax, shipping 10, total 217 | test_tax_modes passed; local model stock/void case passed | PARTIAL | New browser trial checks actual quote, persistence, stock and void; no live payments |
| SEO-01 | Static page audit | Missing metadata flagged, corrections retested | test_advanced, test_missing, SEO model and API tests passed | PARTIAL | New before/after browser trial; real ranking/speed not measured |
| AUTOMATION-01 | n8n workflow preparation | inactive two-node fixture, reject active or broken connections | model tests passed | PARTIAL | New browser export trial; runtime import and execution not tested |
| WEB-01 | Static website | multipage navigation at mobile/desktop widths | website-functional.test.mjs passed | PARTIAL | Actual client content, interactive forms, backend, accessibility and visual review |
| DOC-01 | Word and PDF | actual file generated; structure and bounded page rendering | backend and hosted regression passed | PARTIAL | Read/render all pages at intended resolution; client content acceptance |
| PPT-01 | PowerPoint | imported synthetic slide package | test_imported_presentation passed | PARTIAL | Presentation rendering, animations and client content |
| SRC-01 | Software source | static Python/JSON checks, source ZIP | test_source_static_checks passed | PARTIAL | Actual runtime/build of reviewed client code; Docker runner independent verification |
| SQL-01 | SQL schema | relational schema constraints | test_relationship passed | PARTIAL | End-to-end actual client database query/reconciliation |
| DATA-01 | CSV cleaning | duplicates and formulas | test_clean, test_formula, test_preserve_duplicates passed | PARTIAL | Compare downloaded output with source fixture, encoding and row-limit edge cases |
| CRM-01 | CRM opportunities | saved prospect, quote, pipeline totals, backup | hosted test recorded 250.50 USD and draft DOCX download | PARTIAL | Read quote content and lead conversion, filter due and multi-currency, recovery |
| LEAD-01 | FSA discovery | Westminster 100 distinct live records | live run 47335772480 PASS (2026-12-04) | PASS scoped | Other areas, source freshness, capture/export, fallback and errors |
| LEAD-02 | Overture discovery | London 0.5 km restaurant search | 100 of 522 matching, release 2026-11-18.0 | PASS scoped | Karachi and other geography, category quality, website review evidence |
| MARKET-01 | Audience reports | equal duration, nonoverlapping periods | synthetic project capture passed | PARTIAL | Actual imported CSV, conflicting rows, period deltas, no live demographics |
| WORK-01 | Project delivery and recovery | saved file, revision, restore, final export gates | hosted mobile/desktop regression passed | PARTIAL | complete requirement coverage, every interaction, real client scope |
| AI-01 | ChatGPT bridge | assessment JSON to draft, repair replacement | model tests passed | PARTIAL | Human usability and actual corrected deliverables; no autonomous AI |
| DESIGN-01 | Design/media | static design tools | curated preset tests passed | PARTIAL | Actual image/video/voice production not verified |
| SEC-01 | Security | archive rejection and hosted auth | regression suite passed | PARTIAL | full security assessment and actual deployed instance verification |
| LIVE-01 | Render deployment | current tested commit served at actual production URL | not checked | BLOCKED | manual deployment and live identity verification |

## New outcome tests
core/tests/studio-outcomes.test.mjs executes the real hosted UI and reads downloaded XLSX/JSON content. REPORT-01, JOURNAL-01, COMMERCE-01, AUTOMATION-01, SEO-01 emit actual results separately. Their results are PENDING until the exact audit commit's CI log is inspected. Do not count these as pass merely because authored. More individual UI and external-runtime cases are still needed.
