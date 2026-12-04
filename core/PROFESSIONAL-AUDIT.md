# Professional overhaul: capability audit and release gates

Baseline: production RC preserved. Professional branch is a separate development workspace. Audit is partial; source review and synthetic regression tests do not prove commercial fitness.

## Evidence
- Latest confirmed pre-expansion integration run: https://github.com/MSHARIQSIDDIQUI/nexora-ai/actions/runs/47257305226 (successful engine suite, frontend build, model tests and inventory browser integration).
- Expanded ten-engine integration run: https://github.com/MSHARIQSIDDIQUI/nexora-ai/actions/runs/47257970960 (in progress when this document was written; check actual result).
- Reviewed source: professionalModel.ts, Professional.tsx, artifact_qa.py, inventory.py, financial.py, invoice.py, documents.py, pdf_reports.py, website.py, multipage.py, website_qa.py, sql_studio.py, seo_audit.py, lead-intelligence/custom-search/provider.js, trends/trends.js, crm.py, commerce.py and main.py.

## Capability matrix
| Area | Decision | Actual scope / remaining acceptance |
| --- | --- | --- |
| Project intake and navigation | Replace old fragmented entry | Unified flow exists; remove duplicate legacy project workflows only after migration/compatibility review. |
| Native inventory | Retain enhanced engine | Fixed capacity, transaction limit, current-unit-cost valuation, dashboard; verify Excel behavior on actual client workbooks. |
| Financial | Retain and strengthen QA | Cash-flow and budget template; not a full accounting system. Compare financial formulas and all dates; external recalculation required. |
| Invoice | Retain and strengthen QA | Twenty lines, single currency; validate formula contract and tax/discount assumptions. |
| Word/PDF | Correct and retain | Guided job type corrected from report to Report. Supplied content only; PDF Western European text limitation. Rendering and fidelity review needed. |
| Website/multipage | Retain static engines | Added packaged local-link and static QA checks. No backend, ecommerce payments or general web app generation. Test exported sites in isolated browsers. |
| Database | Retain schema engine | Generator validates SQLite DDL in memory; actual artifact verifier does not execute supplied SQL. Test constraints with real fixture inserts and review requested database dialect. |
| CSV cleaning | Retain | Row accounting, shape, source comparisons; current professional output is JSON with cleaned CSV embedded. Add direct CSV export and input fidelity checks. |
| SEO | Retain static audit | Added report-structure checks. Live SEO tool remains separate; rankings, backlink and traffic measurement are unsupported. |
| Lead discovery | Audit and retain cautiously | Public Overture/STAC ranges and FSA dataset. Live provider availability, regional coverage, cost-free request limits and accuracy need actual tests; missing website is unknown, not verified absence. |
| Market intelligence | Clarify scope | Google Trends link-out plus imported social aggregate CSV. Not a live social analytics connector; verify parsing and comparable period calculation. |
| CRM | Audit storage and safety | SQLite demo database under server home; persistence across free-host redeploy not guaranteed. Do not put real client data here; need project isolation, backup and restore testing. |
| Commerce | Retain calculator/starter | Quote estimate only, no payment processing; test pricing, exports and checkout scope. |
| Analytics & Power BI | Partial / external | Reporting studio and CSV engine; no native PBIX authoring. |
| Custom applications & automation | External assisted | Source bundle and reviewed previews, no arbitrary execution or autonomous repair. |
| Presentation, graphic design, video | External assisted / unsupported native | Do not advertise independent production without tested tools. |
| Research and consulting | External assisted | Require actual sources and reviewed deliverable; no autonomous research engine. |
| Project file management | Strengthen | IndexedDB stores blobs and evidence; backup/restore, revision history, storage quota, migration and cross-device behavior not verified. |
| Delivery | Strengthen | Human approval plus evidence gate; no bundled binary final package or automatic delivery. |
| AI coordination | Preserve no-cost manual bridge | ChatGPT Plus is not API access. No paid model calls; no fake autonomous agent. |

## Release blockers
1. Expanded native integration suite must succeed on the exact final commit.
2. Genuine provider tests for lead discovery; source attribution and no demo substitution.
3. CRM, commerce, reporting, social CSV and legacy tool integration/persistence verification.
4. Project backup/restore and safe version history; no misleading persistence guarantee.
5. Acceptance benchmark across all 16 service categories; only offer verified capabilities.
6. Explicit approval before production deploy. No extra spending or paid model activation.

This record describes the scope observed in source and verified tests separately. No client brief, credentials, or private data included.
