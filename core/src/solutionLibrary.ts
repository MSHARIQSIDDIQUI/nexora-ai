import {validateGuide,createRequest,context,type GuideProgress,type Guide} from "./navigatorModel.ts";
import type {Project} from "./professionalModel.ts";
export const solutionKey="nexora-solutions-v1";
export const solutionCategories=["Spreadsheet","Accounting","Reporting","Website","Automation","SEO and research","Documents","Database","Design and media","Other"] as const;
type Category=typeof solutionCategories[number];
export type Solution={id:string;title:string;category:Category;recorded:string;language:"English"|"Urdu";guide:Guide;reviewNote:string;environment:string;status:"Draft"|"Operator tested"};
const maxSize=1800000;
function obj(v:unknown):Record<string,unknown>{if(!v||typeof v!=="object"||Array.isArray(v))throw Error("Expected solution record");return v as Record<string,unknown>}
function text(v:unknown,name:string,max:number,empty=false){if(typeof v!=="string"||v.length>max||(!empty&&!v.trim()))throw Error("Invalid "+name);return v.trim()}
export function validateSolution(v:unknown):Solution{
 const a=obj(v);const id=text(a.id,"solution ID",80);
 if(!/^[a-f0-9-]{36}$/i.test(id)||!solutionCategories.includes(a.category as Category)||!["English","Urdu"].includes(String(a.language))||!["Draft","Operator tested"].includes(String(a.status))||typeof a.recorded!=="string"||!Number.isFinite(Date.parse(a.recorded)))throw Error("Invalid solution metadata");
 const g=obj(a.guide);const guide=validateGuide(JSON.stringify({...g,requestId:id}),{id,projectId:"library",revision:1,language:a.language as Solution["language"],mode:"Plan my task",context:""});
 const status=a.status as Solution["status"],reviewNote=text(a.reviewNote,"review note",2500,true),environment=text(a.environment,"environment",500,true);
 if(status==="Operator tested"&&(!reviewNote||!environment||guide.route==="blocked"))throw Error("An operator-tested solution needs actual observations and an environment; blocked routes cannot be marked tested.");
 return {id,title:text(a.title,"title",150),category:a.category as Category,recorded:a.recorded,language:a.language as Solution["language"],guide,reviewNote,environment,status};
}
export function makeSolution(progress:GuideProgress,fields:{title:string;category:Category;environment:string;reviewNote:string;tested:boolean;redactedGuide:string}):Solution{
 if(fields.tested&&!progress.guide.steps.every((_,i)=>progress.observations[String(i)]?.trim()))throw Error("Record an actual observation at every step before saving as operator tested.");
 const id=crypto.randomUUID();
 const guide=validateGuide(fields.redactedGuide,progress.request);
 if(fields.tested&&JSON.stringify(guide)!==JSON.stringify(progress.guide))throw Error("Edited guidance must be saved as Draft and tested again.");
 // Deliberately exclude original brief, job files, project identity and observations.
 return validateSolution({id,title:fields.title,category:fields.category,recorded:new Date().toISOString(),language:progress.request.language,guide:{...guide,requestId:id},reviewNote:fields.reviewNote,environment:fields.environment,status:fields.tested?"Operator tested":"Draft"});
}
export function decodeSolutions(raw:string):Solution[]{
 if(raw.length>maxSize)throw Error("Solution library exceeds local size limit");
 const a=obj(JSON.parse(raw));
 if(a.format!=="nexora-solutions-v1"||!Array.isArray(a.solutions)||a.solutions.length>40)throw Error("Expected a Nexora solution library with up to 40 entries");
 const rows=a.solutions.map(validateSolution);
 if(new Set(rows.map(s=>s.id)).size!==rows.length)throw Error("Duplicate solution IDs");
 return rows;
}
export function encodeSolutions(rows:Solution[]){const raw=JSON.stringify({format:"nexora-solutions-v1",solutions:rows});decodeSolutions(raw);return raw}
export function addSolution(rows:Solution[],entry:Solution){const next=[validateSolution(entry),...rows];encodeSolutions(next);return next}
export function mergeImported(rows:Solution[],raw:string){
 const incoming=decodeSolutions(raw).filter(s=>!rows.some(r=>r.id===s.id)).map(s=>({...s,status:"Draft" as const}));
 const next=[...rows,...incoming];encodeSolutions(next);return next;
}
export function searchSolutions(rows:Solution[],query:string,category:string){const q=query.trim().toLowerCase();return rows.filter(s=>(category==="All"||s.category===category)&&(!q||[s.title,s.category,s.guide.summary,...s.guide.steps.map(t=>t.title)].join(" ").toLowerCase().includes(q)))}
export function reuseSolution(p:Project,s:Solution):GuideProgress{
 const r=createRequest(p,s.language,"Plan my task",context(p));
 return {request:r,guide:validateGuide(JSON.stringify({...s.guide,requestId:r.id}),r),index:0,observations:{}};
}
