
export const palettes=["Midnight Violet","Emerald Night","Sapphire Night","Black and Gold","Soft Ivory"] as const;
export type Palette=typeof palettes[number];
export function readPalette():Palette{try{return palettes.find(x=>x===localStorage.getItem("nexora-core-palette"))??"Midnight Violet"}catch{return "Midnight Violet"}}
export function storePalette(p:Palette){try{localStorage.setItem("nexora-core-palette",p)}catch{}}
export const toolGroups=[
 {title:"Discover",tools:[{name:"Business discovery",url:"./lead-intelligence/custom-search/",note:"Public-source search; verify coverage",external:true},{name:"UK food businesses",url:"./lead-intelligence/",note:"Government data and snapshots",external:true},{name:"Market and audience",url:"./lead-intelligence/trends/",note:"Imported audience data; not live demographics",external:true},{name:"SEO audit",url:"#seo-studio",note:"Supplied HTML or permitted public page"}]},
 {title:"Build",tools:[{name:"Website Studio",url:"#website-studio",note:"Static website design and export"},{name:"Custom software",url:"#custom-project",note:"Reviewed source bundles; no hosted runtime"},{name:"Reporting",url:"#reporting-studio",note:"CSV consolidation and XLSX reports"},{name:"Automation Studio",url:"#automation-studio",note:"Inactive n8n workflow preparation and inspection"},{name:"Design tools",url:"#design-tools",note:"Design research and static QA"}]},
 {title:"Manage",tools:[{name:"CRM demo",url:"#crm-studio",note:"Fictional records only"},{name:"Commerce demo",url:"#commerce-studio",note:"Simulated checkout, no real payments"},{name:"Freelance benchmark",url:"#market-benchmark",note:"Track feasibility, not claimed delivery"},{name:"All existing tools",url:"#legacy",note:"Retained older workflows and records"}]}
] as const;
