import {parseImportedJson} from "./jsonImport.ts";
type Obj=Record<string,unknown>;
function obj(v:unknown):v is Obj{return !!v&&typeof v==="object"&&!Array.isArray(v)}
export const templates={
 "Lead intake":{business:"Synthetic business",category:"Retail",status:"review_required"},
 "Invoice follow-up draft":{reference:"DEMO-001",amount:"100.00",currency:"USD",status:"draft_only"},
 "Report intake":{report:"Synthetic monthly report",period:"2026-01",status:"review_required"}
};
export function template(name:keyof typeof templates){
 const assignments=Object.entries(templates[name]).map(([name,value])=>({id:crypto.randomUUID(),name,value,type:"string"}));
 return {name:"Nexora "+name+" fixture",active:false,nodes:[{id:crypto.randomUUID(),name:"Manual Trigger",type:"n8n-nodes-base.manualTrigger",typeVersion:1,position:[0,0],parameters:{}},{id:crypto.randomUUID(),name:"Prepare synthetic fields",type:"n8n-nodes-base.set",typeVersion:3.4,position:[260,0],parameters:{assignments:{assignments},options:{}}}],connections:{"Manual Trigger":{main:[[{node:"Prepare synthetic fields",type:"main",index:0}]]}},settings:{executionOrder:"v1"}};
}
export function inspectWorkflow(raw:string){
 if(!raw.trim()||raw.length>500000)throw Error("Supply one workflow JSON under 500,000 characters");
 const w:unknown=parseImportedJson(raw,500000);
 if(!obj(w)||typeof w.name!=="string"||!w.name.trim()||w.name.length>200||!Array.isArray(w.nodes)||w.nodes.length<1||w.nodes.length>100||!obj(w.connections))throw Error("Expected a named n8n workflow with 1–100 nodes and connections");
 const errors:string[]=[],warnings:string[]=[],names=new Set<string>(),ids=new Set<string>(),types=new Set<string>();
 const edges:{from:string;to:string;channel:string}[]=[];
 if(w.active!==false)errors.push("Workflow must explicitly have active:false");
 if(obj(w.pinData)&&Object.keys(w.pinData).length)errors.push("Remove pinned execution data before export");
 if(w.staticData!=null&&(!obj(w.staticData)||Object.keys(w.staticData).length))errors.push("Remove saved runtime data before export");
 const sensitive=/^(?:authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret|client[_-]?secret|private[_-]?key)$/i;
 let visited=0;
 function scan(value:unknown,depth=0){
  if(depth>40||++visited>50000)throw Error("Workflow nesting or property count exceeds inspection bounds");
  if(Array.isArray(value)){for(const v of value)scan(v,depth+1)}
  else if(obj(value)){for(const [k,v] of Object.entries(value)){if(sensitive.test(k)&&v!=null&&v!=="")errors.push("Potential credential-bearing field: "+k);scan(v,depth+1)}}
 }
 for(const n of w.nodes){
  if(!obj(n)||typeof n.name!=="string"||!n.name.trim()||n.name.length>200||typeof n.id!=="string"||!n.id.trim()||typeof n.type!=="string"||!n.type.trim()||typeof n.typeVersion!=="number"||!Number.isFinite(n.typeVersion)||n.typeVersion<=0||!Array.isArray(n.position)||n.position.length!==2||!n.position.every(v=>typeof v==="number"&&Number.isFinite(v))||!obj(n.parameters)){errors.push("Malformed node identity, version, position or parameters");continue}
  if(names.has(n.name)||ids.has(n.id))errors.push("Duplicate node name or ID: "+n.name);names.add(n.name);ids.add(n.id);types.add(n.type);
  if(n.credentials!=null&&(!obj(n.credentials)||Object.keys(n.credentials).length))errors.push("Remove credential references from "+n.name);
  if(/(?:code|executeCommand|ssh|httpRequest|webhook|scheduleTrigger|email|gmail|agent|langchain)/i.test(n.type))warnings.push("Execution, external action or trigger review required: "+n.name+" ("+n.type+")");
  if(!["n8n-nodes-base.manualTrigger","n8n-nodes-base.set"].includes(n.type))warnings.push("Node compatibility and effects not established: "+n.type);
  scan(n.parameters);
 }
 for(const [from,channels] of Object.entries(w.connections)){
  if(!names.has(from)||!obj(channels)){errors.push("Unknown or malformed connection source: "+from);continue}
  for(const [channel,groups] of Object.entries(channels)){
   if(!Array.isArray(groups)){errors.push("Invalid connection groups: "+from);continue}
   for(const group of groups){if(group===null)continue;if(!Array.isArray(group)){errors.push("Invalid output connection list");continue}
    for(const e of group){if(edges.length>=1000)throw Error("Connection limit exceeded");if(!obj(e)||typeof e.node!=="string"||!names.has(e.node)||e.type!==channel||typeof e.index!=="number"||!Number.isInteger(e.index)||e.index<0||e.index>100){errors.push("Invalid destination or connection index: "+from);continue}edges.push({from,to:e.node,channel})}
   }
  }
 }
 const connected=new Set(edges.flatMap(e=>[e.from,e.to]));
 if(w.nodes.length>1)for(const name of names)if(!connected.has(name))warnings.push("Unconnected node: "+name);
 warnings.push("Structural review only. Node versions, expressions, secrets in arbitrary text, loops, dependencies and runtime behavior are not verified. No execution or activation occurred.");
 return {workflow:w,nodes:w.nodes.length,types:[...types],edges,errors:[...new Set(errors)].slice(0,100),warnings:[...new Set(warnings)].slice(0,100)};
}
