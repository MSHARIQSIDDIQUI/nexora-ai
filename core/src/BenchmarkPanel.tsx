import {useState} from "react";
import {canReview,type Project} from "./professionalModel";
export const benchmarkCategories=["Software development","Website development","Excel and spreadsheets","Power BI and analytics","Accounting systems","SEO services","Lead generation","Market research","Document preparation","Presentations","Graphic design","Video production","Database development","Business automation","AI applications","Business consulting"] as const;
export type BenchmarkSource={source:string;category:typeof benchmarkCategories[number];recorded:string};
export function validateBenchmark(value:unknown):BenchmarkSource{
 if(!value||typeof value!=="object")throw Error("Missing benchmark source");
 const b=value as BenchmarkSource;
 if(typeof b.source!=="string"||b.source.length>2048||!benchmarkCategories.includes(b.category))throw Error("Invalid benchmark source or category");
 const u=new URL(b.source);
 if(!["http:","https:"].includes(u.protocol)||!u.hostname||u.username||u.password)throw Error("Enter the genuine public listing URL");
 if(typeof b.recorded!=="string"||!Number.isFinite(Date.parse(b.recorded)))throw Error("Invalid benchmark date");
 return {source:u.href,category:b.category,recorded:b.recorded};
}
export function BenchmarkPanel({projects,busy,onCreate}:{projects:Project[];busy:boolean;onCreate:(title:string,brief:string,source:BenchmarkSource)=>void}){
 const [title,T]=useState(""),[source,S]=useState(""),[category,C]=useState<BenchmarkSource["category"]>("Software development"),[brief,B]=useState(""),[message,M]=useState("");
 const cases=projects.filter(p=>p.benchmark),unique=new Map<string,Project>();
 for(const p of cases){const key=p.benchmark!.source;const prior=unique.get(key);if(!prior||(!prior.reviewed&&p.reviewed))unique.set(key,p)}
 const entries=[...unique.values()],reviewed=entries.filter(p=>p.reviewed&&canReview(p));
 return <section className="pro-card"><h2>Commercial readiness benchmark</h2><p className="pro-muted">Record actual public freelance requirements, then produce and review real project outputs. User-recorded listing URLs are not independently verified. No bidding or outreach.</p>
 <div className="pro-metrics"><div><small>Distinct listing URLs</small><strong>{entries.length}/100</strong></div><div><small>Generated cases</small><strong>{entries.filter(p=>p.jobs.length&&p.jobs.every(j=>j.output)).length}</strong></div><div><small>Human-reviewed cases</small><strong>{reviewed.length}</strong></div><div><small>Categories represented</small><strong>{new Set(entries.map(p=>p.benchmark!.category)).size}/16</strong></div></div>
 <details><summary>Category coverage</summary>{benchmarkCategories.map(c=><p key={c}>{c}: {entries.filter(p=>p.benchmark!.category===c).length} recorded / {reviewed.filter(p=>p.benchmark!.category===c).length} reviewed</p>)}</details>
 <details><summary>Register a genuine listing</summary><label>Listing title<input value={title} maxLength={200} onChange={e=>T(e.target.value)}/></label><label>Public listing URL<input type="url" value={source} maxLength={2048} onChange={e=>S(e.target.value)}/></label><label>Service category<select value={category} onChange={e=>C(e.target.value as BenchmarkSource["category"])}>{benchmarkCategories.map(c=><option key={c}>{c}</option>)}</select></label><label>Actual listing requirements<textarea rows={6} value={brief} maxLength={30000} onChange={e=>B(e.target.value)}/></label><button disabled={busy||!title.trim()||!source.trim()||!brief.trim()} onClick={()=>{try{const b=validateBenchmark({source,category,recorded:new Date().toISOString()});if(entries.some(p=>p.benchmark!.source===b.source))throw Error("This listing is already registered");onCreate(title,brief,b);M("Project request submitted.")}catch(e){M(String(e))}}}>Create benchmark project</button><p role="status">{message}</p></details>
 <p><a href="#market-benchmark" target="_blank" rel="noopener noreferrer">Open existing benchmark register ↗</a></p><p className="pro-muted">Synthetic regression fixtures never count as genuine listings. Human review is recorded evidence, not independent certification or proof of commercial demand.</p>
 </section>
}
