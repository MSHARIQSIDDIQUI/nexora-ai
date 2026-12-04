export const capabilities = [
  ["Website Studio","Static responsive HTML/CSS, multi-page export; no backend","website,landing page,portfolio,html,css"],
  ["Custom Project","Reviewed source bundle and static preview; Python syntax and manifest checks; no hosted arbitrary runtime","application,software,react,api,database"],
  ["SEO Studio","Single-page HTML audit and manual AI design review","seo,audit,website,lead"],
  ["Spreadsheet tools","Inventory XLSX: 1–500 product master rows, 2,000 SKU-linked receipt/issue rows (purchases/sales as stock movements), SUMIFS stock balance, duplicate/negative/reorder alerts, current-unit-cost stock valuation (not FIFO/weighted average), dashboard with chart and instructions. No separate purchase/sales registers, supplier/customer invoice fields or live Excel recalculation. Finance, invoice and sales consolidation templates; supplied single-currency double-entry journal CSV generates static reconciled trial balance (not full accounting).","excel,spreadsheet,inventory,invoice,financial"],
  ["Data cleaning","CSV cleaning and descriptive statistics","csv,data,cleaning,analytics"],
  ["CRM Studio","Local demo customer and opportunity management","crm,customer,pipeline"],
  ["Commerce Studio","Flexible local product/variant catalogue, stock-aware simulated checkout, fixed/percentage promotion, tax and shipping estimates, order history and void/restock; no live payments or storefront","ecommerce,e-commerce,checkout,cart"],
  ["Automation Studio","Inactive n8n workflow JSON preparation, structural node/connection inspection, credential-reference checks and synthetic manual-trigger fixtures; runtime verification and activation external","n8n,automation,workflow"],
  ["Document tools","Word and PDF generation; imported DOCX structure and page geometry, PDF bounded page rendering and text extraction; visual and factual review required","report,proposal,document,pdf,word"],
  ["SQL Studio","Validated SQLite schema generation","sql,database,schema"],
  ["Acceptance Tests","Exact generated artifact inspection for supported engines, including inventory sheet structure, formula contract, dashboard and independent arithmetic; actual Excel recalculation, client-specific acceptance and final delivery remain manual evidence review.","test,verify,quality"],
  ["External deliverable integration","Import XLSX, DOCX, PDF, ZIP, CSV, JSON and PPTX up to 4 MB; inspect, archive revisions, manual ChatGPT repair and gated ZIP export. Not automatic generation or functional certification.","import,repair,deliverable,powerpoint,pptx,presentation"],
  ["Custom research","Manual ChatGPT research; business shortlist and audience aggregates can attach to professional project; verify coverage and provenance","research,market,leads"],
];
export const catalogue = capabilities.map(([tool, scope]) => ({tool, scope}));
export const toolNames = catalogue.map(({tool}) => tool);
