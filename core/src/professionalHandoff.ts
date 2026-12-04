import {parseAssessment,type AssessmentContext,type Assessment} from "./capabilityAssessment.ts";
import {toolNames} from "./executionCatalogue.ts";
import {createProject,type Project} from "./professionalModel.ts";
export const HANDOFF_KEY="nexora-professional-handoff-v1";
export function makeHandoff(requestId:string,inputs:AssessmentContext,assessment:Assessment){
 return {format:"nexora-professional-handoff-v1",requestId,inputs,assessment};
}
export function readHandoff(raw:string):Project{
 if(raw.length>230000)throw Error("Handoff exceeds local draft limit");
 const d=JSON.parse(raw);
 if(!d||d.format!=="nexora-professional-handoff-v1"||typeof d.requestId!=="string"||!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(d.requestId))throw Error("Invalid handoff ID");
 const inputs=d.inputs;
 const limits={brief:30000,criteria:12000,constraints:12000,context:30000,kind:40} as const;
 if(!inputs||Object.entries(limits).some(([key,max])=>typeof inputs[key]!=="string"||inputs[key].length>max)||!inputs.brief.trim())throw Error("Invalid project inputs");
 const assessment=parseAssessment(JSON.stringify({requestId:d.requestId,requirements:d.assessment}),d.requestId,inputs,toolNames);
 const summary=assessment.map(r=>r.disposition.toUpperCase()+": "+r.requirement+(r.gap?" — "+r.gap:"")+"; Limitation: "+r.limitation).join("\n");
 const brief=[inputs.brief,"Acceptance criteria: "+inputs.criteria,"Constraints: "+inputs.constraints,"Context: "+inputs.context,"Execution stage: "+inputs.kind,"Assessment scope guidance (not evidence):\n"+summary].join("\n\n");
 if(brief.length>30000)throw Error("Combined handoff exceeds 30,000 characters. Shorten the brief or assessment before importing; no text was silently discarded.");
 const p=createProject(inputs.brief.split(/\r?\n/)[0].trim().slice(0,160)||"Assessed project",brief);
 return {...p,id:d.requestId,requirements:assessment.filter(r=>r.disposition!=="excluded").map(r=>({id:crypto.randomUUID(),text:r.requirement,evidence:"",status:"Pending" as const}))};
}
