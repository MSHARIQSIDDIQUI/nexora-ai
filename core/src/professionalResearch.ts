import type {ResearchSnapshot} from "./professionalModel";

const limits={leads:100,audience:500};
export const researchScopes={
 leads:"Saved Overture business shortlist, source-listed fields and manually recorded review notes. Website unknown does not mean no website exists. Not a live search or verification.",
 audience:"Imported aggregate audience reports, as supplied by the operator. No social platform connection or independent demographic verification."
};
export function safeUrl(value:unknown){
 if(typeof value!=="string"||value.length>2048)return "";
 try{const u=new URL(value);return ["https:","http:"].includes(u.protocol)&&!u.username&&!u.password?u.href:""}catch{return ""}
}
function field(value:unknown,max=2000){return typeof value==="string"?value.slice(0,max):""}
const leadKeys=["id","business","category","address","website","websiteStatus","publicPhone","operatingStatus","release","source","review","reviewedWebsite","notes","findings"];
const audienceKeys=["platform","account","audience","start_date","end_date","dimension","segment","value","unit"];
export function snapshotRows(kind:ResearchSnapshot["kind"],raw:unknown):Record<string,string>[]{
 if(!Array.isArray(raw))throw Error("Invalid saved research data");
 if(kind==="leads"){
  const rows:Record<string,string>[]=[];
  for(const item of raw){
   if(!item||typeof item!=="object")continue;
   const r=item.record;if(!r||typeof r.id!=="string"||!r.id.trim()||typeof r.name!=="string"||!r.name.trim()||!safeUrl(r.source)||typeof r.release!=="string"||!r.release.trim())continue;
   rows.push({id:field(r.id),business:field(r.name),category:field(r.category),address:field(r.address),website:safeUrl(r.website),websiteStatus:safeUrl(r.website)?"Listed":"Unknown",publicPhone:field(r.phone),operatingStatus:field(r.status),release:field(r.release),source:safeUrl(r.source),review:field(item.websiteReview),reviewedWebsite:safeUrl(item.reviewedWebsite),notes:field(item.notes),findings:field(item.websiteFindings)});
  }
  return [...new Map(rows.map(r=>[r.id,r])).values()];
 }
 const dateOk=(v:string)=>/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
 return raw.filter(r=>r&&typeof r==="object"&&audienceKeys.every(k=>typeof r[k]==="string"&&r[k].trim()&&r[k].length<=100)&&dateOk(r.start_date)&&dateOk(r.end_date)&&r.start_date<=r.end_date&&["age","city","country"].includes(r.dimension)&&["count","percent"].includes(r.unit)&&Number.isFinite(Number(r.value))&&Number(r.value)>=0&&(r.unit==="percent"?Number(r.value)<=100:Number.isInteger(Number(r.value)))).map(r=>Object.fromEntries(audienceKeys.map(k=>[k,r[k]])));
}
export function readResearch(kind:ResearchSnapshot["kind"]){
 const key=kind==="leads"?"nexora-real-leads-v1":"nexora-social-audience-v1";
 return snapshotRows(kind,JSON.parse(localStorage.getItem(key)??"[]"));
}
export function createSnapshot(kind:ResearchSnapshot["kind"],rows:Record<string,string>[]):ResearchSnapshot{
 if(!rows.length||rows.length>limits[kind])throw Error("Select 1–"+limits[kind]+" records");
 const keys=kind==="leads"?leadKeys:audienceKeys;
 if(rows.some(r=>keys.some(k=>typeof r[k]!=="string"||r[k].length>2048)))throw Error("Invalid research record");
 return {id:crypto.randomUUID(),kind,captured:new Date().toISOString(),scope:researchScopes[kind],rows:rows.map(r=>Object.fromEntries(keys.map(k=>[k,r[k]])))};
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
