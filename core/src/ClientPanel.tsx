import {useState,useEffect} from "react";
import {clientStages,clientCurrencies,validateClient,type ClientRecord,type Project} from "./professionalModel";
const empty:ClientRecord={organization:"",contact:"",stage:"Prospect",currency:"USD",estimate:"0",followUp:"",notes:""};
export function ClientPanel({project,busy,onSave}:{project:Project;busy:boolean;onSave:(record:ClientRecord|undefined)=>void}){
 const [form,F]=useState<ClientRecord>(project.client??empty),[message,M]=useState("");
 useEffect(()=>{F(project.client??empty);M("")},[project.id,project.client]);
 const set=<K extends keyof ClientRecord,>(key:K,value:ClientRecord[K])=>F(old=>({...old,[key]:value}));
 return <section className="pro-card"><h2>Client and opportunity</h2><p className="pro-muted">Local project-level records only. No automated contact, billing, payment processing or verification of funded milestones. Keep backups private.</p>
 <label>Client organization<input maxLength={200} value={form.organization} disabled={busy} onChange={e=>set("organization",e.target.value)}/></label>
 <label>Contact reference (optional)<input maxLength={200} value={form.contact} disabled={busy} onChange={e=>set("contact",e.target.value)} placeholder="Client's public profile or preferred contact reference"/></label>
 <label>Opportunity stage<select value={form.stage} disabled={busy} onChange={e=>set("stage",e.target.value as ClientRecord["stage"])}>{clientStages.map(s=><option key={s}>{s}</option>)}</select></label>
 <label>Opportunity currency<select value={form.currency} disabled={busy} onChange={e=>set("currency",e.target.value as ClientRecord["currency"])}>{clientCurrencies.map(s=><option key={s}>{s}</option>)}</select></label>
 <label>Estimated project value<input type="number" min="0" max="999999999" step="0.01" value={form.estimate} disabled={busy} onChange={e=>set("estimate",e.target.value)}/></label>
 <label>Next follow-up date<input type="date" value={form.followUp} disabled={busy} onChange={e=>set("followUp",e.target.value)}/></label>
 <label>Private client notes<textarea maxLength={3000} rows={4} value={form.notes} disabled={busy} onChange={e=>set("notes",e.target.value)}/></label>
 <button disabled={busy||!form.organization.trim()} onClick={()=>{try{onSave(validateClient(form));M("")}catch(e){M(String(e))}}}>Save client record</button>
 {project.client&&<button disabled={busy} onClick={()=>{if(confirm("Remove this project's client record?"))onSave(undefined)}}>Remove client record</button>}
 {message&&<p role="alert">{message}</p>}
 {project.client&&<p className="pro-muted">Saved stage: {project.client.stage} · Estimated {project.client.currency} {project.client.estimate} · Follow-up {project.client.followUp||"not scheduled"}</p>}
 </section>
}
