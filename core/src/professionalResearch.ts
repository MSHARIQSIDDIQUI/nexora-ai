import type {ResearchSnapshot} from "./professionalModel";

const limits={leads:100,audience:500};
export const researchScopes={
 leads:"Saved Overture and FSA records, source-listed fields and manually recorded review notes. Website unknown does not mean no website exists. Not a live search or verification.",
 audience:"Imported aggregate audience reports, as supplied by the operator. No social platform connection or independent demographic verification."
};
export function safeUrl(value:unknown){
 if(typeof value!=="string"||value.length>2048)return "";
 try{const u=new URL(value);return ["https:","http:"].includes(u.protocol)&&!u.username&&!u.password?u.href:""}catch{return ""}
}
function field(value:unknown,max=2000){return typeof value==="string"?value.slice(0,max):""}
const leadOptional=["provider","datasetSource","retrievalMethod","retrieved","websiteSource","websiteBasis","websiteExtractDate","attribution","licence","websiteAttribution","websiteLicence"];
const leadKeys=["id","business","category","address","website","websiteStatus","publicPhone","operatingStatus","release","source","review","reviewedWebsite","notes","findings",...leadOptional];
const audienceKeys=["platform","account","audience","start_date","end_date","dimension","segment","value","unit"];
export function snapshotRows(kind:ResearchSnapshot["kind"],raw:unknown):Record<string,string>[]{
 if(!Array.isArray(raw))throw Error("Invalid saved research data");
 if(kind==="leads"){
  const rows:Record<string,string>[]=[];
  for(const item of raw){
   if(!item||typeof item!=="object")continue;
   const r=item.record;if(!r||typeof r.id!=="string"||!r.id.trim()||typeof r.name!=="string"||!r.name.trim()||!safeUrl(r.source)||typeof r.release!=="string"||!r.release.trim())continue;
   rows.push({id:field(r.id),business:field(r.name),category:field(r.category),address:field(r.address),website:safeUrl(r.website),websiteStatus:safeUrl(r.website)?"Listed":"Unknown",publicPhone:field(r.phone),operatingStatus:field(r.status),release:field(r.release),source:safeUrl(r.source),review:field(item.websiteReview),reviewedWebsite:safeUrl(item.reviewedWebsite),notes:field(item.notes),findings:field(item.websiteFindings),provider:field(r.provider)||"Overture",datasetSource:safeUrl(r.datasetSource),retrievalMethod:field(r.retrievalMethod),retrieved:field(r.retrieved),websiteSource:safeUrl(r.websiteSource),websiteBasis:field(r.websiteBasis),websiteExtractDate:field(r.websiteExtractDate),attribution:field(r.attribution),licence:safeUrl(r.licence),websiteAttribution:field(r.websiteAttribution),websiteLicence:safeUrl(r.websiteLicence)});
  }
  return [...new Map(rows.map(r=>[r.id,r])).values()];
 }
 const dateOk=(v:string)=>/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
 return raw.filter(r=>r&&typeof r==="object"&&audienceKeys.every(k=>typeof r[k]==="string"&&r[k].trim()&&r[k].length<=100)&&dateOk(r.start_date)&&dateOk(r.end_date)&&r.start_date<=r.end_date&&["age","city","country"].includes(r.dimension)&&["count","percent"].includes(r.unit)&&Number.isFinite(Number(r.value))&&Number(r.value)>=0&&(r.unit==="percent"?Number(r.value)<=100:Number.isInteger(Number(r.value)))).map(r=>Object.fromEntries(audienceKeys.map(k=>[k,r[k]])));
}
export function readResearch(kind:ResearchSnapshot["kind"]){
 const key=kind==="leads"?"nexora-real-leads-v1":"nexora-social-audience-v1";
 const primary=JSON.parse(localStorage.getItem(key)??"[]");
 if(kind==="leads"){const fsa=JSON.parse(localStorage.getItem("nexora-fsa-research-v1")??"[]");if(!Array.isArray(primary)||!Array.isArray(fsa))throw Error("Invalid research storage");return snapshotRows(kind,[...primary,...fsa]);}
 return snapshotRows(kind,primary);
}
export function createSnapshot(kind:ResearchSnapshot["kind"],rows:Record<string,string>[]):ResearchSnapshot{
 if(!rows.length||rows.length>limits[kind])throw Error("Select 1–"+limits[kind]+" records");
 const keys=kind==="leads"?leadKeys:audienceKeys;
 if(rows.some(r=>keys.some(k=>!(kind==="leads"&&leadOptional.includes(k)&&r[k]===undefined)&&(typeof r[k]!=="string"||r[k].length>2048))))throw Error("Invalid research record");
 return {id:crypto.randomUUID(),kind,captured:new Date().toISOString(),scope:researchScopes[kind],rows:rows.map(r=>Object.fromEntries(keys.map(k=>[k,r[k]??""])))};
}
export function restoreResearch(raw:unknown):ResearchSnapshot[]{
 if(raw===undefined)return [];
 if(!Array.isArray(raw)||raw.length>10)throw Error("Invalid research snapshots");
 return raw.map(s=>{
  if(!s||!["leads","audience"].includes(s.kind)||!Array.isArray(s.rows)||typeof s.captured!=="string"||!Number.isFinite(Date.parse(s.captured)))throw Error("Invalid research snapshot");
  const result=createSnapshot(s.kind,s.rows);
  return {...result,captured:s.captured,scope:"Restored, unverified snapshot. "+result.scope};
 });
}
export function researchCsv(s:ResearchSnapshot){
 const keys=s.kind==="leads"?leadKeys:audienceKeys;
 const cell=(v:string)=>'"'+(/^[\s]*[=+@-]/.test(v)||/^[\t\r\n]/.test(v)?"'":"")+v.replaceAll('"','""')+'"';
 return new Blob(["\uFEFF",[keys,...s.rows.map(r=>keys.map(k=>r[k]??""))].map(r=>r.map(cell).join(",")).join("\r\n")],{type:"text/csv;charset=utf-8"});
}

export function summarizeResearch(kind:ResearchSnapshot["kind"],rows:Record<string,string>[]){
 if(kind==="leads"){
  const byProvider:Record<string,number>=Object.create(null);for(const r of rows){const p=r.provider||"Legacy / unspecified";byProvider[p]=(byProvider[p]||0)+1;}
  return {records:rows.length,listed:rows.filter(r=>r.websiteStatus==="Listed").length,unknown:rows.filter(r=>r.websiteStatus==="Unknown").length,reviewed:rows.filter(r=>r.review==="Website verified"&&safeUrl(r.reviewedWebsite)).length,byProvider};
 }
 return {records:rows.length,accounts:new Set(rows.map(r=>JSON.stringify([r.platform,r.account]))).size,periods:new Set(rows.map(r=>r.start_date+" / "+r.end_date)).size};
}
