import assert from "node:assert/strict";
import {template,inspectWorkflow} from "../src/automationModel.ts";
const workflow=template("Lead intake");
const result=inspectWorkflow(JSON.stringify(workflow));
assert.equal(result.errors.length,0);
console.log("FREELANCE_TRIAL "+JSON.stringify({id:"40819762",probe:"PASS",full_brief:"PARTIAL",actual:{nodes:result.nodes,connections:result.edges.length,active:workflow.active,gap:"Manual synthetic fixture only, no landing page webhook integration or n8n runtime; NDA and client specifications unavailable."}}));
