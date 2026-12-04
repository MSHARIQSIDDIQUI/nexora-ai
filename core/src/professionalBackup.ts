import {catalog,createProject,parseJobs,isExternal,safeExternalName,validateBenchmark,validateClient,validateVerification,type Project,type Job,type Spec,type Requirement} from "./professionalModel";

import {restoreResearch} from "./professionalResearch";
const LIMIT=65_000_000;
async function hash(bytes:Uint8Array){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new Uint8Array(bytes).buffer)),v=>v.toString(16).padStart(2,"0")).join("")}
function encode(bytes:Uint8Array){let s="";for(let i=0;i<bytes.length;i+=16384)s+=String.fromCharCode(...bytes.subarray(i,i+16384));return btoa(s)}
function decode(s:unknown){if(typeof s!=="string"||s.length>5_333_336||!/^[A-Za-z0-9+/]*={0,2}$/.test(s))throw Error("Invalid backup artifact encoding");const bytes=Uint8Array.from(atob(s),c=>c.charCodeAt(0));if(!bytes.length||bytes.length>4_000_000)throw Error("Invalid backup artifact size");return bytes}
export async function exportBackup(project:Project):Promise<Blob>{
 const jobs=await Promise.all(project.jobs.map(async ({output,...job})=>{
  if(!output)return job;
  const bytes=new Uint8Array(await output.blob.arrayBuffer());
  const {blob,...metadata}=output;
  return {...job,output:{...metadata,content:encode(bytes),sha256:await hash(bytes)}};
 }));
 const blob=new Blob([JSON.stringify({format:"nexora-professional-backup-v1",project:{...project,jobs}})],{type:"application/json"});
 if(blob.size>LIMIT)throw Error("Backup exceeds 65 MB");
 return blob;
}
export async function restoreBackup(file:Blob):Promise<Project>{
 if(file.size>LIMIT||!file.size)throw Error("Invalid backup size");
 const data=JSON.parse(await file.text());
 if(data?.format!=="nexora-professional-backup-v1")throw Error("Unsupported backup format");
 const p=data.project;
 if(!p||typeof p.title!=="string"||typeof p.brief!=="string"||!Array.isArray(p.jobs)||p.jobs.length>10||!Array.isArray(p.requirements)||p.requirements.length>100)throw Error("Invalid project backup");
 const restored=createProject(p.title,p.brief);
 const ids=new Set<string>();
 const specs:Spec[]=p.jobs.map((j:Job):Spec=>{if(!j||typeof j.id!=="string"||!j.id.trim()||j.id.length>80||ids.has(j.id))throw Error("Invalid backup job ID");ids.add(j.id);if(["external_xlsx","external_docx","external_pdf","external_zip","external_csv","external_json","external_pptx"].includes(j.kind)){if(!j.output)throw Error("Missing imported file");return {id:j.id,kind:j.kind};}return parseJobs(JSON.stringify([{id:j.id,kind:j.kind,parameter:j.parameter,payload:j.payload}]))[0];});
 const jobs:Job[]=[];
 for(let i=0;i<specs.length;i++){
  const spec=specs[i],old=p.jobs[i].output;
  if(!old){jobs.push(spec);continue}
  const bytes=decode(old.content);
  if(await hash(bytes)!==old.sha256)throw Error("Backup file checksum mismatch: "+spec.id);
  const c=catalog[spec.kind],blob=new Blob([new Uint8Array(bytes).buffer]);
  if(["xlsx","docx","zip","pptx"].includes(c.ext)&&Array.from(bytes.subarray(0,4)).join(",")!=="80,75,3,4")throw Error("Invalid restored archive");
  if(c.ext==="pdf"&&await blob.slice(0,5).text()!=="%PDF-")throw Error("Invalid restored PDF");
  if(c.ext==="json"&&!isExternal(spec.kind))JSON.parse(await blob.text());
  if(isExternal(spec.kind)&&["csv","json"].includes(c.ext))new TextDecoder("utf-8",{fatal:true}).decode(bytes);
  jobs.push({...spec,verification:validateVerification(p.jobs[i].verification,spec.kind),output:{blob,filename:isExternal(spec.kind)?safeExternalName(String(old.filename),c.ext):"nexora-"+spec.kind+"."+c.ext,created:new Date().toISOString()}});
 }
 const requirements:Requirement[]=p.requirements.map((r:Requirement)=>{
  if(!r||typeof r.text!=="string"||!r.text.trim()||r.text.length>2000)throw Error("Invalid requirement in backup");
  return {id:crypto.randomUUID(),text:r.text,status:"Pending",evidence:""};
 });
 // Imported files are untrusted. Preserve bytes but never import approval or test claims.
 return {...restored,jobs,requirements,research:restoreResearch(p.research),benchmark:p.benchmark===undefined?undefined:validateBenchmark(p.benchmark),client:p.client===undefined?undefined:validateClient(p.client),approved:false,reviewed:false};
}
