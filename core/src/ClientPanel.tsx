import {useState,useEffect} from "react";
import {clientStages,clientCurrencies,validateClient,generate,download,type ClientRecord,type Project} from "./professionalModel";
import {capturedLeads,leadClient,quotationPayload} from "./professionalCRM";
const empty:ClientRecord={organization:"",contact:"",stage:"Prospect",currency:"USD",estimate:"0",followUp:"",notes:""};
export function ClientPanel({project,busy,onSave}:{project:Project;busy:boolean;onSave:(record:ClientRecord|undefined)=>void}){
 const [form,F]=useState<ClientRecord>(project.client??empty),[message,M]=useState(""),[leadIndex,LeadIndex]=useState(""),[scope,Scope]=useState(""),[terms,Terms]=useState(""),[drafting,Drafting]=useState(false);
 const leads=capturedLeads(project.research??[]);
 useEffect(()=>{F(project.client??empty);M("")},[project.id,project.client]);
 useEffect(()=>{LeadIndex("");Scope("");Terms("")},[project.id]);
 async function quoteDraft(){if(drafting||busy)return;try{const payload=quotationPayload(project,scope,terms);Drafting(true);const output=await generate({id:"quotation-draft",kind:"docx",payload});download(output.blob,"nexora-draft-quotation.docx");M("Draft quotation downloaded. Review independently; it is not recorded as delivery or funding.")}catch(e){M(String(e))}finally{Drafting(false)}}
 const set=<K extends keyof ClientRecord,>(key:K,value:ClientRecord[K])=>F(old=>({...old,[key]:value}));
 return <section className="pro-card"><h2>Client and opportunity</h2><p className="pro-muted">Local project-level records only. No automated contact, billing, payment processing or verification of funded milestones. Keep backups private.</p>
 {leads.length>0&&<details><summary>Use a captured business lead</summary><p className="pro-muted">Creates a prospect draft in this form only. Review and save explicitly.</p><label>Captured business<select value={leadIndex} onChange={e=>LeadIndex(e.target.value)} disabled={busy}><option value="">Choose a lead</option>{leads.map(({row},i)=><option key={i} value={i}>{row.business} · {row.provider||"Unspecified"}</option>)}</select></label><button disabled={busy||leadIndex===""||!leads[Number(leadIndex)]} onClick={()=>{try{const x=leads[Number(leadIndex)];if(form.organization&&!confirm("Replace the current client form with this prospect draft?"))return;F(leadClient(x.row,x.captured));M("Prospect drafted. Review and save client record.")}catch(e){M(String(e))}}}>Use selected lead</button></details>}
 {form.lead&&<p className="pro-muted">Lead origin: {form.lead.provider} · <a href={form.lead.source} target="_blank" rel="noopener noreferrer">Source record</a> · Release {form.lead.release||"not supplied"}</p>}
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
 {project.client&&<details><summary>Draft client quotation</summary><p className="pro-muted">Uses the saved client record and estimate, not unsaved edits. No automatic taxes, invoicing, contact or payment.</p><label>Quotation scope<textarea rows={4} maxLength={12000} value={scope} onChange={e=>Scope(e.target.value)}/></label><label>Quotation terms<textarea rows={3} maxLength={4000} value={terms} onChange={e=>Terms(e.target.value)}/></label><button disabled={busy||drafting||!scope.trim()} onClick={()=>void quoteDraft()}>Download draft quotation DOCX</button></details>}
 </section>
}
