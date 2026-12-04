import {useState,useEffect} from "react";
import {catalog,isExternal,download,listRevisions,repairContext,reviseJob,fileRepairContext,compareInspection,importExternal,type Project,type RevisionRecord} from "./professionalModel";
import {exportBackup} from "./professionalBackup";

export function RepairPanel({project,busy,onRepair}:{project:Project;busy:boolean;onRepair:(next:Project)=>void}){
 const [id,I]=useState(project.jobs[0]?.id??""),[raw,R]=useState(""),[param,P]=useState(""),[msg,M]=useState(""),[history,H]=useState<RevisionRecord[]>([]);
 const selected=project.jobs.find(j=>j.id===id)??project.jobs[0];
 useEffect(()=>{let active=true;listRevisions(project.id).then(rows=>{if(active)H(rows)}).catch(e=>{if(active)M(String(e))});return()=>{active=false}},[project.id,project.version]);
 useEffect(()=>{R("");P(String(selected?.parameter??""))},[selected?.id,selected?.parameter,project.revision]);
 function apply(value:string){
  if(!selected||busy)return;
  try{const next=reviseJob(project,selected.id,value);if(confirm("Archive the current revision and replace only this job? Other generated files remain available. Fresh plan approval and client acceptance evidence are required."))onRepair(next)}catch(e){M(e instanceof Error?e.message:String(e))}
 }
 async function copyFileRepair(){
  if(!selected||busy)return;
  if(!confirm("This prompt includes the project brief and recorded evidence. Confirm you may share these with ChatGPT; remove confidential information first."))return;
  try{const prompt=fileRepairContext(project,selected.id);try{await navigator.clipboard.writeText(prompt);M("File repair prompt copied. Attach the original file in ChatGPT only if authorized.")}catch{download(new Blob([prompt],{type:"text/plain"}),"nexora-file-repair-request.txt");M("File repair prompt exported.")}}catch(e){M(String(e))}
 }
 async function copy(){
  if(!selected)return;
  try{
   let prompt=repairContext(project,selected.id);
   const res=await fetch("/openapi.json");
   if(res.ok){const schema=await res.json();prompt+="\nEngine endpoint schema: "+JSON.stringify(schema.paths?.[catalog[selected.kind].url]??{})+"\nSchema definitions: "+JSON.stringify(schema.components?.schemas??{})}
   try{await navigator.clipboard.writeText(prompt);M("Diagnostic prompt copied. Paste into ChatGPT for a proposed correction.")}catch{download(new Blob([prompt],{type:"text/plain"}),"nexora-repair-request.txt");M("Diagnostic prompt exported.")}
  }catch(e){M(String(e))}
 }
 const prior=selected?history.find(h=>h.project.jobs.some(j=>j.id===selected.id&&j.output?.inspection))?.project.jobs.find(j=>j.id===selected.id)?.output?.inspection:undefined;
 const comparison=compareInspection(prior,selected?.output?.inspection);
 const replaceable=selected&&["xlsx","docx","pdf","zip","csv","json","pptx"].includes(catalog[selected.kind].ext);
 return <section className="pro-card"><h2>Repair and revision history</h2><p className="pro-muted">Diagnose actual execution errors or failed checks. Retrying a deterministic engine cannot fix its source code; unsupported requirements need an external solution or reviewed engine changes.</p>
 {selected&&<><label>Job to repair<select disabled={busy} value={selected.id} onChange={e=>{I(e.target.value);M("")}}>{project.jobs.map(j=><option key={j.id} value={j.id}>{catalog[j.kind].label} — {j.error||j.output?.inspection?.checks.some(c=>c.status==="Fail")?"Needs attention":j.output?"Generated":"Not generated"}</option>)}</select></label>
 {selected.error&&<p role="alert">{selected.error}</p>}
 {selected.output?.inspection?.checks.filter(c=>c.status!=="Pass").map((c,i)=><p key={i}><strong>{c.status}: {c.requirement}</strong> — {c.actual}</p>)}
 {["inventory","financial","invoice"].includes(selected.kind)&&<><label>Corrected {selected.kind==="inventory"?"capacity":selected.kind==="financial"?"year":"currency"}<input value={param} onChange={e=>P(e.target.value)} disabled={busy}/></label><button disabled={busy||!param.trim()} onClick={()=>apply(JSON.stringify([{id:selected.id,kind:selected.kind,parameter:selected.kind==="invoice"?param.trim().toUpperCase():Number(param)}]))}>Save targeted correction</button></>}
 {replaceable&&<div className="pro-item"><h3>Repair actual file with ChatGPT</h3><p>Use observed failures to request a corrected file. Imported corrections retain the original verification contract and must pass fresh checks on the new bytes; previous results are never reused.</p><button disabled={busy} onClick={()=>void copyFileRepair()}>Copy file repair prompt</button> {selected.output&&<button disabled={busy} onClick={()=>download(selected.output!.blob,selected.output!.filename)}>Download original for repair</button>}<label>Import corrected file<input type="file" accept={"."+catalog[selected.kind].ext} disabled={busy} onChange={e=>{const file=e.target.files?.[0];e.target.value="";if(file&&confirm("Archive current revision, preserve other files and clear approval and acceptance evidence?"))void importExternal(project,file,selected.id).then(onRepair).catch(e=>M(String(e)))}}/></label></div>}
 {selected.verification&&<p className="pro-muted">Regression contract: {selected.verification.native?catalog[selected.verification.native.kind].label:"Imported file"} · {selected.verification.required.length} previously recorded checks retained. Verify after approval.</p>}
 {comparison&&<details><summary>Compare previous and current inspection</summary><p className="pro-muted">Recorded checks only; a changed check contract or absent check is not a proven fix. Prior checksum: {comparison.previousHash}; current checksum: {comparison.currentHash}</p>{comparison.rows.map(row=><p key={row.requirement}>{row.requirement}: {row.before} → {row.after}</p>)}</details>}
 {isExternal(selected.kind)?<p>Replace the imported file here or under Plan. The previous revision remains archived.</p>:<details><summary>Advanced repair with ChatGPT</summary><button disabled={busy} onClick={()=>void copy()}>Copy observed failure and repair prompt</button> <a href="https://chatgpt.com/" target="_blank" rel="noreferrer">Open ChatGPT ↗</a><label>Corrected single-job response<textarea rows={5} value={raw} onChange={e=>R(e.target.value)} disabled={busy}/></label><button disabled={busy||!raw.trim()} onClick={()=>apply(raw)}>Apply corrected job</button></details>}
 <p className="pro-muted">After approval, Build generates only missing or failed jobs. Verify inspects the files again. Existing unaffected files are retained.</p></>}
 {msg&&<p role="status">{msg}</p>}
 <h3>Previous revisions</h3><p className="pro-muted">Revisions are stored on this device, including prior files and evidence. Export each archived revision separately; the current project backup does not include historical copies. Keep private backups.</p>
 {!history.length&&<p>No previous revisions archived.</p>}
 {history.map(h=><div className="pro-item" key={h.id}><strong>Revision {h.revision} · {h.project.jobs.filter(j=>j.output).length} files</strong><p>{h.captured}</p><button disabled={busy} onClick={()=>void exportBackup(h.project).then(blob=>download(blob,"nexora-revision-"+h.revision+".json")).catch(e=>M(String(e)))}>Download revision backup</button>{h.project.jobs.map(j=>j.output&&<button key={j.id} disabled={busy} onClick={()=>download(j.output!.blob,"revision-"+h.revision+"-"+j.output!.filename)}>Download prior {catalog[j.kind].label}</button>)}</div>)}
 </section>
}
