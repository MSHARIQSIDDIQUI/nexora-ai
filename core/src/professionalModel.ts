/**
 * Professional project workflow. Files, evidence and job definitions are scoped
 * to one project and one revision. No model is called, no arbitrary code is run.
 */
export const catalog = {
  inventory:{label:"Inventory workbook",url:"/v1/inventory/template",ext:"xlsx",mime:"spreadsheetml",limit:"1–500 products, 2,000 transaction rows; current-unit-cost valuation. Excel recalculation required."},
  financial:{label:"Financial workbook",url:"/v1/financial/template",ext:"xlsx",mime:"spreadsheetml",limit:"Cash-flow management template; not audited financial statements."},
  invoice:{label:"Invoice workbook",url:"/v1/invoice/template",ext:"xlsx",mime:"spreadsheetml",limit:"20 line items; local tax rules require review."},
  website:{label:"Single-page website",url:"/v1/website/export",ext:"zip",mime:"application/zip",limit:"Static website; browser and content review required."},
  multipage:{label:"Multi-page website",url:"/v1/website/multipage/export",ext:"zip",mime:"application/zip",limit:"Static pages; no backend or payment integration."},
  docx:{label:"Word document",url:"/v1/documents/generate",ext:"docx",mime:"wordprocessingml",limit:"Uses supplied content; review accuracy and layout."},
  pdf:{label:"PDF report",url:"/v1/pdf/generate",ext:"pdf",mime:"application/pdf",limit:"Uses supplied content; review every page."},
  sql:{label:"Database schema",url:"/v1/sql/schema",ext:"sql",mime:"text/plain",limit:"Schema generation only; database execution requires review."},
  clean:{label:"CSV data cleaning",url:"/v1/data/clean",ext:"json",mime:"application/json",limit:"Supplied CSV; review source-to-output transformations."},
  seo:{label:"SEO HTML audit",url:"/v1/seo/audit",ext:"json",mime:"application/json",limit:"Supplied HTML only; no live search rankings or crawl."}
} as const;
export type Kind=keyof typeof catalog;
export type Spec={id:string;kind:Kind;parameter?:number|string;payload?:Record<string,unknown>};
export type Check={requirement:string;status:"Pass"|"Fail"|"Blocked";actual:string};
export type Inspection={kind:Kind;sha256:string;bytes:number;checks:Check[];method:string};
export type Output={blob:Blob;filename:string;created:string;inspection?:Inspection;blockedEvidence?:Record<string,string>};
export type Job=Spec&{output?:Output;error?:string};
export type Requirement={id:string;text:string;evidence:string;status:"Pending"|"Pass"|"Fail"|"Blocked"};
export type ResearchSnapshot={id:string;kind:"leads"|"audience";captured:string;rows:Record<string,string>[];scope:string};
export type Project={id:string;title:string;brief:string;revision:number;version:number;updated:string;approved:boolean;jobs:Job[];requirements:Requirement[];reviewed:boolean;research?:ResearchSnapshot[]};
export function createProject(title:string,brief:string):Project{
 if(!title.trim()||title.length>200||!brief.trim()||brief.length>30000)throw Error("Enter a project title and brief (maximum 30,000 characters).");
 return {id:crypto.randomUUID(),title:title.trim(),brief:brief.trim(),revision:1,version:0,updated:new Date().toISOString(),approved:false,jobs:[],requirements:[],reviewed:false};
}
export function route(spec:Spec):{url:string;init?:RequestInit}{
 if(!Object.prototype.hasOwnProperty.call(catalog,spec.kind))throw Error("Unsupported engine");
 const base=catalog[spec.kind].url,p=spec.parameter;
 if(spec.kind==="inventory"||spec.kind==="financial"||spec.kind==="invoice"){
   const n=spec.kind==="inventory"?"capacity":spec.kind==="financial"?"year":"currency";
   if(spec.kind==="inventory"&&!(typeof p==="number"&&Number.isInteger(p)&&p>=1&&p<=500))throw Error("Capacity must be an integer from 1 to 500");
   if(spec.kind==="financial"&&!(typeof p==="number"&&Number.isInteger(p)&&p>=1900&&p<=2100))throw Error("Year must be from 1900 to 2100");
   if(spec.kind==="invoice"&&!(typeof p==="string"&&["USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"].includes(p)))throw Error("Unsupported currency");
   return {url:base+"?"+n+"="+encodeURIComponent(String(p))};
 }
 if(!spec.payload||typeof spec.payload!=="object"||Array.isArray(spec.payload)||JSON.stringify(spec.payload).length>1000000)throw Error("A valid engine payload is required (maximum 1 MB)");
 return {url:base,init:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(spec.payload)}};
}
export function parseJobs(raw:string):Spec[]{
 const cleaned=raw.trim().replace(/^\x60\x60\x60(?:json)?\s*/i,"").replace(/\s*\x60\x60\x60$/,"");
 const x=JSON.parse(cleaned);
 if(!Array.isArray(x)||x.length>10)throw Error("Expected an array of at most ten execution jobs");
 const seen=new Set<string>();
 return x.map(j=>{
  if(!j||typeof j!=="object"||typeof j.id!=="string"||!j.id.trim()||j.id.length>80||seen.has(j.id))throw Error("Missing or duplicate job ID");
  if(!Object.prototype.hasOwnProperty.call(catalog,j.kind))throw Error("Unknown job type");
  const spec:Spec={id:j.id,kind:j.kind,parameter:j.parameter,payload:j.payload};route(spec);seen.add(spec.id);return spec;
 });
}
export function invalidate(p:Project):Project{return {...p,revision:p.revision+1,approved:false,reviewed:false,jobs:p.jobs.map(({output,error,...spec})=>spec),requirements:p.requirements.map(r=>({...r,status:"Pending",evidence:""}))}}
export function canReview(p:Project):boolean{
 return p.approved&&p.jobs.length>0&&p.jobs.every(j=>!!j.output?.inspection&&!j.error&&j.output.inspection.checks.every((c,i)=>c.status==="Pass"||(c.status==="Blocked"&&!!j.output?.blockedEvidence?.[String(i)]?.trim())))&&p.requirements.length>0&&p.requirements.every(r=>r.status==="Pass"&&r.evidence.trim().length>0);
}
function db():Promise<IDBDatabase>{
 return new Promise((resolve,reject)=>{const r=indexedDB.open("nexora-professional-v1",1);r.onupgradeneeded=()=>{r.result.createObjectStore("projects",{keyPath:"id"})};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error("Close other Nexora tabs to open storage"))});
}
export async function listProjects():Promise<Project[]>{
 const d=await db();try{return await new Promise((resolve,reject)=>{const tx=d.transaction("projects","readonly");const r=tx.objectStore("projects").getAll();r.onsuccess=()=>resolve((r.result as Project[]).sort((a,b)=>b.updated.localeCompare(a.updated)));r.onerror=()=>reject(r.error)})}finally{d.close()}
}
export async function saveProject(p:Project):Promise<Project>{
 const d=await db();const next={...p,version:p.version+1,updated:new Date().toISOString()};
 try{return await new Promise((resolve,reject)=>{const tx=d.transaction("projects","readwrite"),store=tx.objectStore("projects");let conflict=false;const r=store.get(p.id);
  r.onsuccess=()=>{const existing=r.result as Project|undefined;if((existing&&existing.version!==p.version)||(!existing&&p.version!==0)){conflict=true;tx.abort();return}store.put(next)};
  tx.oncomplete=()=>resolve(next);tx.onabort=()=>reject(conflict?Error("Project changed in another tab. Reopen before editing."):tx.error||Error("Project storage transaction failed"));tx.onerror=()=>reject(tx.error)
 })}finally{d.close()}
}
export async function generate(spec:Spec):Promise<Output>{
 const {url,init}=route(spec),res=await fetch(url,init);
 if(!res.ok)throw Error("Engine rejected this job (HTTP "+res.status+"). Check inputs and engine limitations.");
 const c=catalog[spec.kind];
 if(!res.headers.get("content-type")?.includes(c.mime))throw Error("Unexpected response format");
 const blob=await res.blob();if(!blob.size||blob.size>4000000)throw Error("Output is empty or exceeds the 4 MB project limit");
 if(["xlsx","zip","docx"].includes(c.ext)){const sig=new Uint8Array(await blob.slice(0,4).arrayBuffer());if(sig.join(",")!=="80,75,3,4")throw Error("Invalid ZIP-based artifact")}
 if(c.ext==="pdf"&&await blob.slice(0,5).text()!=="%PDF-")throw Error("Invalid PDF header");
 if(c.ext==="json")JSON.parse(await blob.text());
 return {blob,filename:"nexora-"+spec.kind+"."+c.ext,created:new Date().toISOString()};
}
export async function inspect(spec:Spec,out:Output):Promise<Inspection>{
 const bytes=new Uint8Array(await out.blob.arrayBuffer());let encoded="";for(let i=0;i<bytes.length;i+=16384)encoded+=String.fromCharCode(...bytes.subarray(i,i+16384));
 const res=await fetch("/v1/artifacts/inspect",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({kind:spec.kind,parameter:spec.parameter,content_base64:btoa(encoded)})});
 if(!res.ok)throw Error("Inspection rejected (HTTP "+res.status+")");
 const x=await res.json();
 if(!x||x.kind!==spec.kind||x.bytes!==out.blob.size||typeof x.sha256!=="string"||!/^[a-f0-9]{64}$/.test(x.sha256)||typeof x.method!=="string"||!Array.isArray(x.checks)||!x.checks.length||!x.checks.every((c:Check)=>c&&typeof c.requirement==="string"&&typeof c.actual==="string"&&["Pass","Fail","Blocked"].includes(c.status)))throw Error("Invalid inspection evidence");
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),v=>v.toString(16).padStart(2,"0")).join("");
 if(hash!==x.sha256)throw Error("Evidence does not match this file");
 return x;
}
export function download(blob:Blob,name:string){const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
export function report(p:Project){return {format:"nexora-professional-review-v1",title:p.title,brief:p.brief,projectId:p.id,revision:p.revision,reviewed:p.reviewed,research:p.research?.map(s=>({id:s.id,kind:s.kind,captured:s.captured,rows:s.rows.length,scope:s.scope})),requirements:p.requirements,jobs:p.jobs.map(j=>({id:j.id,kind:j.kind,filename:j.output?.filename,inspection:j.output?.inspection,blockedEvidence:j.output?.blockedEvidence,error:j.error})),note:"Recorded review is not independent certification. No automatic client delivery."}}
