import {createProject,validateClient,importExternal,type Project} from "./professionalModel.ts";
export type SeoFinding={check:string;status:"pass"|"review";evidence:string;recommendation:string};
export type SeoAudit={findings:SeoFinding[];review_count:number;scope:string;opportunities?:{service:string;evidence:{check:string;evidence:string}[];next_step:string;status:string}[]};
export type SeoSnapshot={business:string;source:string;retrieval:"direct HTTPS"|"user-supplied HTML";captured:string;audit:SeoAudit};
export function seoSnapshot(business:string,source:string,live:boolean,audit:SeoAudit):SeoSnapshot{
 const name=business.trim(),reference=source.trim();if(!name||name.length>200||!reference||reference.length>2048)throw Error("Enter the business and exact page reference");
 const url=new URL(reference);if(!["https:","http:"].includes(url.protocol)||url.username||url.password||url.hash||live&&url.protocol!=="https:")throw Error("Use a public page URL without credentials or fragment");
 if(!Array.isArray(audit.findings)||audit.findings.length!==12||new Set(audit.findings.map(f=>f.check)).size!==12||audit.findings.some(f=>typeof f.check!=="string"||!f.check.trim()||f.check.length>200||!["pass","review"].includes(f.status)||typeof f.evidence!=="string"||typeof f.recommendation!=="string")||audit.review_count!==audit.findings.filter(f=>f.status==="review").length)throw Error("Invalid audit findings");
 return {business:name,source:url.href,retrieval:live?"direct HTTPS":"user-supplied HTML",captured:new Date().toISOString(),audit};
}
export function compareSeo(before:SeoSnapshot,after:SeoSnapshot){
 if(before.source!==after.source||before.business.toLowerCase()!==after.business.toLowerCase()||before.retrieval!==after.retrieval)throw Error("Compare the same business, exact page and retrieval method");
 const names=new Set([...before.audit.findings,...after.audit.findings].map(f=>f.check));
 return [...names].map(check=>{const a=before.audit.findings.find(f=>f.check===check),b=after.audit.findings.find(f=>f.check===check);return {check,before:a?.status??"not checked",after:b?.status??"not checked",previousEvidence:a?.evidence??"",currentEvidence:b?.evidence??""}});
}
export async function seoProject(snapshot:SeoSnapshot,selected:string[]):Promise<Project>{
 const s=seoSnapshot(snapshot.business,snapshot.source,snapshot.retrieval==="direct HTTPS",snapshot.audit);
 const checks=s.audit.findings.filter(f=>f.status==="review"&&selected.includes(f.check));
 if(!checks.length||checks.length!==new Set(selected).size)throw Error("Select only observed review findings");
 const brief=["Proposed website improvement project — unconfirmed client scope.", "Business: "+s.business,"Page: "+s.source,"Evidence method: "+s.retrieval,"Captured: "+snapshot.captured,"Review findings:",...checks.map(f=>f.check+": "+f.evidence.slice(0,800)+"; Proposed action: "+f.recommendation.slice(0,500)),"Confirm permission, business requirements and scope before any implementation. Static audit only; no claims of ranking, performance, buying intent or site-wide defects. No outreach, deployment or expenditure."].join("\n");
 const p=createProject(("Website improvement — "+s.business).slice(0,200),brief);
 p.client=validateClient({organization:s.business,contact:"",stage:"Prospect",currency:"USD",estimate:"0",followUp:"",notes:"Potential opportunity from a single-page static audit. No confirmed client demand."});
 p.requirements=checks.map(f=>({id:crypto.randomUUID(),text:"Confirm and address "+f.check+"; retest the agreed change and record observed evidence.",status:"Pending",evidence:""}));
 const content=JSON.stringify({format:"nexora-seo-baseline-v1",...snapshot,selectedChecks:checks.map(f=>f.check),note:"Baseline observations only; not acceptance or proof of client demand."},null,2);
 return importExternal(p,new File([content],"seo-baseline.json",{type:"application/json"}));
}
