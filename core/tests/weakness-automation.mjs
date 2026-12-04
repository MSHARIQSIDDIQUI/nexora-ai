import {template,inspectWorkflow} from "../src/automationModel.ts";
const w=template("Lead intake"),raw="\x60\x60\x60json\n"+JSON.stringify(w)+"\n\x60\x60\x60";
const result=inspectWorkflow(raw);
let valid=true;try{JSON.parse(raw)}catch{valid=false}
console.log("WEAKNESS "+JSON.stringify({id:"AUTOMATION-FENCED",status:!result.errors.length&&!valid?"FAIL":"PASS",acceptedByInspector:result.errors.length===0,rawExportValidJson:valid,note:"AutomationStudio exports raw text instead of normalized parsed workflow. A fenced draft passes inspection but its downloaded JSON cannot be parsed as JSON."}));
