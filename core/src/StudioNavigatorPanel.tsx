import {useState} from "react";
import {studioScopes,studioContext,type StudioId} from "./studioNavigator";
export function StudioNavigatorPanel({id,busy,hasProject,onApply,onDismiss}:{id:StudioId;busy:boolean;hasProject:boolean;onApply:(value:string)=>void;onDismiss:()=>void}){
 const [goal,G]=useState(""),[error,E]=useState("");
 const [name,scope]=studioScopes[id];
 return <section className="pro-card" aria-label="Studio assistance"><h2>Get help with {name}</h2><p>{scope}</p><p>Choose an existing professional project from the library, or create one below. Your studio records, files and test results are not automatically transferred. Describe the actual problem using redacted details.</p><label>What do you need help with?<textarea rows={4} maxLength={3000} value={goal} onChange={e=>G(e.target.value)} placeholder="What are you trying to achieve? What did you expect? What actually happened?"/></label><div className="pro-actions"><button disabled={busy||!hasProject||!goal.trim()} onClick={()=>{try{onApply(studioContext(id,goal))}catch(e){E(String(e))}}}>Prepare studio-specific guidance</button><button disabled={busy} onClick={onDismiss}>Dismiss studio assistance</button></div>{!hasProject&&<p>Open or create a project first; no project is created automatically.</p>}{error&&<p role="alert">{error}</p>}</section>
}
