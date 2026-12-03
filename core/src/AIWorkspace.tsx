import {useState,useEffect} from "react";
import {readSharedBrief} from "./SharedBrief";
const tools=[
["Website","website-studio","website|landing page|html|web design"],
["SEO","seo-studio","seo|search engine|audit"],
["Data and reporting","reporting-studio","csv|sales report|analytics"],
["Spreadsheet, documents and SQL","execution-engine","excel|spreadsheet|inventory|invoice|pdf|docx|sql|database"],
["CRM","crm-studio","crm|customer management"],
["Commerce","commerce-studio","ecommerce|e-commerce|shopping cart"],
["Custom development","custom-project","software|application|automation|react|python"]
];
const stages=[["Assess with ChatGPT","chatgpt-execution"],["Approve plan and generate","execution-engine"],["Verify deliverables","acceptance-tests"],["Review and package","delivery-workspace"]];
export default function AIWorkspace(){
const [brief,B]=useState(readSharedBrief),[status,S]=useState("");
useEffect(()=>{const sync=()=>B(readSharedBrief());window.addEventListener("nexora-brief-changed",sync);window.addEventListener("nexora-project-changed",sync);return()=>{window.removeEventListener("nexora-brief-changed",sync);window.removeEventListener("nexora-project-changed",sync)}},[]);
const matches=tools.filter(t=>new RegExp(t[2],"i").test(brief));
function open(id:string){try{const old=readSharedBrief();if(old&&old!==brief&&!confirm("Replace the shared brief? Existing studio drafts are retained."))return;localStorage.setItem("nexora-shared-brief-v1",brief);window.dispatchEvent(new Event("nexora-brief-changed"));location.hash=id}catch{S("Unable to save brief. Copy your requirements before leaving.")}}
return <section className="nx-ai"><div className="nx-ai-message"><small>NEXORA · AI WORKSPACE</small><h2>Tell me what your client needs.</h2><p>Start with a real ChatGPT assessment, then approve the plan and use supported tools. This workspace does not call a model automatically.</p></div><label>Client requirement<textarea rows={5} maxLength={30000} value={brief} onChange={e=>B(e.target.value)} placeholder="Describe the project, expected deliverables and constraints…"/></label><button className="nx-primary" disabled={!brief.trim()} onClick={()=>open("chatgpt-execution")}>Start ChatGPT assessment →</button><p>Manual bridge · No additional API charges · Your ChatGPT usage limits apply. In the bridge, choose Use shared brief to load your request.</p>{brief.trim()&&<div><h3>Possible tools</h3><p>Keyword suggestions only, not AI conclusions. Confirm suitability with ChatGPT.</p>{matches.length?matches.map(([name,id])=><button key={id} onClick={()=>open(id)}>{name}</button>):<p>No direct match. Start with ChatGPT to assess custom development.</p>}</div>}<h3>Project workflow</h3><div className="nx-steps">{stages.map(([label,id],i)=><button key={id} disabled={!brief.trim()} onClick={()=>open(id)}>{i+1}. {label}</button>)}</div><p>Each stage requires real evidence and user review. Opening a stage does not mark it complete.</p><p role="status">{status}</p></section>}
