import test from "node:test";
import assert from "node:assert/strict";
import {route,parseJobs,createProject,invalidate,canReview,generate,inspect,reviseJob,repairContext,benchmarkCategories,validateBenchmark,importExternal,fileRepairContext,compareInspection,recoverVerification} from "../src/professionalModel.ts";

test("inventory capacity and other job limits",()=>{
 assert.equal(route({id:"a",kind:"inventory",parameter:100}).url,"/v1/inventory/template?capacity=100");
 for(const parameter of [0,501,1.5,"100",undefined])assert.throws(()=>route({id:"a",kind:"inventory",parameter}));
 assert.throws(()=>route({id:"a",kind:"financial",parameter:2101}));
 assert.throws(()=>route({id:"a",kind:"invoice",parameter:"XYZ"}));
 assert.throws(()=>route({id:"a",kind:"toString",payload:{}}));
 assert.equal(route({id:"a",kind:"seo",payload:{html:"<h1>Example</h1>"}}).init.method,"POST");
});
test("execution plan import rejects invalid jobs and duplicate ids",()=>{
 const a='[{"id":"a","kind":"inventory","parameter":100}]';
 assert.equal(parseJobs(a).length,1);
 assert.equal(parseJobs("\x60\x60\x60json\n"+a+"\n\x60\x60\x60")[0].parameter,100);
 assert.deepEqual(parseJobs("[]"),[]);
 assert.throws(()=>parseJobs('[{"requirement":"test","expected":"result"}]'));
 assert.throws(()=>parseJobs('[{"id":"a","kind":"inventory","parameter":100},{"id":"a","kind":"inventory","parameter":100}]'));
});
test("review requires actual output, evidence for blocked checks, and acceptance evidence",()=>{
 const p=createProject("Inventory","Build a workbook");
 assert.equal(canReview(p),false);
 p.approved=true;
 p.requirements=[{id:"r",text:"Capacity",status:"Pass",evidence:"Observed 100 rows"}];
 p.jobs=[{id:"j",kind:"inventory",parameter:100,output:{blob:new Blob(["file"]),filename:"x.xlsx",created:"now",inspection:{kind:"inventory",bytes:4,sha256:"0".repeat(64),method:"test fixture",checks:[{requirement:"Excel calculation",status:"Blocked",actual:"External check required"}]}}}];
 assert.equal(canReview(p),false);
 p.jobs[0].output.blockedEvidence={"0":"Observed result in Excel"};
 assert.equal(canReview(p),true);
 p.jobs[0].output.inspection.checks[0].status="Fail";
 assert.equal(canReview(p),false);
 p.jobs[0].output.inspection.checks[0].status="Pass";
 assert.equal(canReview(p),true);
 const next=invalidate(p);
 assert.equal(next.revision,2);assert.equal(next.approved,false);assert.equal(next.jobs[0].output,undefined);assert.equal(next.requirements[0].evidence,"");assert.equal(canReview(next),false);
});
test("generation rejects fake ZIP and inspection rejects mismatched hash",async()=>{
 const original=globalThis.fetch;
 try{
  globalThis.fetch=async()=>new Response("not a spreadsheet",{headers:{"content-type":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}});
  await assert.rejects(generate({id:"a",kind:"inventory",parameter:100}),/Invalid ZIP/);
  const blob=new Blob(["test"]);
  globalThis.fetch=async()=>Response.json({kind:"seo",sha256:"0".repeat(64),bytes:4,method:"fixture",checks:[{requirement:"structure",status:"Pass",actual:"fixture"}]});
  await assert.rejects(inspect({id:"a",kind:"seo",payload:{html:"a"}},{blob,filename:"audit.json",created:"now"}),/does not match/);
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",await blob.arrayBuffer())),v=>v.toString(16).padStart(2,"0")).join("");
  globalThis.fetch=async()=>Response.json({kind:"seo",sha256:hash,bytes:4,method:"fixture",checks:[{requirement:"structure",status:"Pass",actual:"fixture"}]});
  assert.equal((await inspect({id:"a",kind:"seo",payload:{html:"a"}},{blob,filename:"audit.json",created:"now"})).sha256,hash);
 }finally{globalThis.fetch=original}
});

test("targeted correction preserves unrelated files and clears approvals",()=>{
 const p=createProject("Repair fixture","Generate two files");
 const blob=new Blob(["previous"]);
 p.approved=true;p.reviewed=true;
 p.jobs=[{id:"a",kind:"inventory",parameter:100,error:"Observed HTTP 422",output:{blob,filename:"old.xlsx",created:"now"}},{id:"b",kind:"invoice",parameter:"PKR",output:{blob,filename:"other.xlsx",created:"now"}}];
 p.requirements=[{id:"r",text:"Check capacity",status:"Pass",evidence:"old evidence"}];
 assert.match(repairContext(p,"a"),/Observed HTTP 422/);
 assert.throws(()=>reviseJob(p,"a",'[{"id":"b","kind":"inventory","parameter":200}]'));
 assert.throws(()=>reviseJob(p,"a",'[{"id":"a","kind":"invoice","parameter":"PKR"}]'));
 assert.throws(()=>reviseJob(p,"a",'[{"id":"a","kind":"inventory","parameter":501}]'));
 const n=reviseJob(p,"a",'[{"id":"a","kind":"inventory","parameter":120}]');
 assert.equal(n.revision,p.revision+1);
 assert.equal(n.jobs[0].parameter,120);
 assert.equal(n.jobs[0].output,undefined);
 assert.equal(n.jobs[0].error,undefined);
 assert.equal(n.jobs[1].output.blob,blob);
 assert.equal(p.jobs[0].output.blob,blob);
 assert.equal(n.approved,false);
 assert.equal(n.reviewed,false);
 assert.equal(n.requirements[0].status,"Pending");
 assert.equal(canReview(n),false);
});

test("benchmark categories and listing validation",()=>{
 assert.equal(new Set(benchmarkCategories).size,16);
 const b={source:"https://example.invalid/project/fixture",category:"Software development",recorded:"2026-01-01T00:00:00Z"};
 assert.deepEqual(validateBenchmark(b),b);
 for(const source of ["javascript:alert(1)","file:///tmp/x","https://user:pass@example.invalid/","not a URL"])assert.throws(()=>validateBenchmark({...b,source}));
 assert.throws(()=>validateBenchmark({...b,category:"Unknown"}));
 assert.throws(()=>validateBenchmark({...b,recorded:"invalid"}));
});

test("external import and replacement invalidate review; no engine invocation",async()=>{
 const p=createProject("External","Review external workbook");
 p.approved=true;p.reviewed=true;p.requirements=[{id:"r",text:"Verify",status:"Pass",evidence:"old"}];
 const file=new File([new Uint8Array([80,75,3,4,1])],"client.xlsx");
 const a=await importExternal(p,file);
 assert.equal(a.jobs[0].kind,"external_xlsx");assert.equal(a.jobs[0].output.filename,"client.xlsx");
 assert.equal(a.approved,false);assert.equal(a.requirements[0].status,"Pending");
 assert.throws(()=>route(a.jobs[0]));assert.throws(()=>parseJobs(JSON.stringify([{id:"x",kind:"external_xlsx"}])));
 const b=await importExternal(a,new File([new Uint8Array([80,75,3,4,2])],"corrected.xlsx"),a.jobs[0].id);
 assert.equal(b.revision,a.revision+1);assert.equal(b.jobs[0].id,a.jobs[0].id);assert.equal(b.jobs[0].output.inspection,undefined);
 assert.equal(a.jobs[0].output.filename,"client.xlsx");
 await assert.rejects(importExternal(a,new File(["fake"],"bad.xlsx")),/signature/);
 await assert.rejects(importExternal(a,new File(["%PDF-1.4"],"other.pdf"),a.jobs[0].id),/match/);
});

test("structured external data imports cannot invoke native generation",async()=>{
 const p=createProject("Data","Inspect synthetic records");
 for(const [name,content,kind] of [["data.csv","id,name\\n1,A","external_csv"],["data.json",'{"id":1}',"external_json"]]){
   const next=await importExternal(p,new File([content],name));
   assert.equal(next.jobs[0].kind,kind);assert.throws(()=>route(next.jobs[0]));
 }
});

test("native file repair converts to imported artifact and resets all evidence",async()=>{
 const p=createProject("Repair workbook","Fix formulas");const blob=new Blob([new Uint8Array([80,75,3,4,1])]);
 const inspection={kind:"inventory",sha256:"a".repeat(64),bytes:5,method:"fixture",checks:[{requirement:"Formula check",status:"Fail",actual:"Observed mismatch"}]};
 p.approved=true;p.reviewed=true;p.jobs=[{id:"a",kind:"inventory",parameter:100,output:{blob,filename:"old.xlsx",created:"now",inspection}},{id:"b",kind:"inventory",parameter:100,output:{blob,filename:"other.xlsx",created:"now",inspection}}];
 p.requirements=[{id:"r",text:"Calculation",status:"Pass",evidence:"old"}];
 assert.match(fileRepairContext(p,"a"),/Observed mismatch/);
 await assert.rejects(importExternal(p,new File([blob],"unchanged.xlsx"),"a"),/byte-identical/);
 const n=await importExternal(p,new File([new Uint8Array([80,75,3,4,2])],"corrected.xlsx"),"a");
 assert.equal(n.jobs[0].kind,"external_xlsx");assert.equal(n.jobs[0].id,"a");assert.equal(n.jobs[0].output.inspection,undefined);
 assert.equal(n.jobs[1].output.blob,blob);assert.equal(n.jobs[1].output.inspection,undefined);assert.equal(n.requirements[0].status,"Pending");assert.equal(canReview(n),false);
 assert.equal(compareInspection(inspection,undefined),null);
 const comparison=compareInspection(inspection,{...inspection,sha256:"b".repeat(64),checks:[{requirement:"Formula check",status:"Pass",actual:"fixture"},{requirement:"New check",status:"Blocked",actual:"manual"}]});
 assert.deepEqual(comparison.rows,[{requirement:"Formula check",before:"Fail",after:"Pass"},{requirement:"New check",before:"Not checked",after:"Blocked"}]);
});

import {makeHandoff,readHandoff} from "../src/professionalHandoff.ts";
test("assessed project handoff keeps constraints and gaps, never transfers approval",()=>{
 const id="b5661115-27f7-4148-9219-c9b8cb63a996";
 const inputs={brief:"Build inventory",criteria:"100 products",constraints:"No paid services",context:"Synthetic data",kind:"Develop"};
 const rows=[{requirement:"Capacity",disposition:"partial",capabilities:["Spreadsheet tools"],gap:"Confirm 100 rows",limitation:"Test first",evidence:[{source:"criteria",quote:"100 products"}]},{requirement:"Paid services",disposition:"excluded",capabilities:[],gap:"",limitation:"Prohibited",evidence:[{source:"constraints",quote:"No paid services"}]}];
 const raw=JSON.stringify(makeHandoff(id,inputs,rows));
 const p=readHandoff(raw);assert.equal(p.id,id);assert.equal(p.approved,false);assert.equal(p.reviewed,false);assert.equal(p.jobs.length,0);assert.equal(p.requirements.length,1);assert.equal(p.requirements[0].status,"Pending");assert.match(p.brief,/Confirm 100 rows/);assert.match(p.brief,/No paid services/);assert.match(p.brief,/EXCLUDED/);
 assert.throws(()=>readHandoff(JSON.stringify(makeHandoff(id,inputs,[{...rows[0],evidence:[{source:"criteria",quote:"fabricated"}]}]))),/Evidence quote/);
});

import {snapshotRows,createSnapshot,summarizeResearch,restoreResearch} from "../src/professionalResearch.ts";
test("Research provenance and legacy snapshot compatibility",()=>{
 const rows=snapshotRows("leads",[{record:{id:"fsa:1",name:"Synthetic FSA fixture",source:"https://ratings.food.gov.uk/business/1",release:"2026-01-01",provider:"FSA",datasetSource:"https://api.ratings.food.gov.uk/Establishments",retrievalMethod:"snapshot",websiteSource:"https://www.openstreetmap.org/node/1",website:"https://example.invalid",licence:"https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"},websiteReview:"Unchecked"}]);
 const snap=createSnapshot("leads",rows);assert.equal(snap.rows[0].provider,"FSA");assert.equal(snap.rows[0].retrievalMethod,"snapshot");assert.equal(summarizeResearch("leads",rows).listed,1);
 const legacy={...snap,rows:rows.map(({provider,datasetSource,retrievalMethod,retrieved,websiteSource,websiteBasis,websiteExtractDate,attribution,licence,websiteAttribution,websiteLicence,...rest})=>rest)};
 assert.equal(restoreResearch([legacy])[0].rows[0].provider,"");
});

import {pipeline,leadClient,quotationPayload} from "../src/professionalCRM.ts";
test("project opportunities preserve provenance, sum exact amounts by currency and filter due",()=>{
 const p=createProject("One","Synthetic scope"),q=createProject("Two","Synthetic scope"),r=createProject("Three","Synthetic scope"),s=createProject("Closed","Synthetic scope");
 const lead=leadClient({id:"fsa:1",business:"Synthetic client",provider:"FSA",source:"https://ratings.food.gov.uk/business/1",release:"2026-01-01",address:"Example"},"2026-01-01T00:00:00Z");
 p.client={...lead,estimate:"0.10",followUp:"2026-01-01"};q.client={...lead,estimate:"0.20",stage:"Proposal"};r.client={...lead,currency:"PKR",estimate:"250.50"};s.client={...lead,estimate:"1000",stage:"Closed",followUp:"2026-01-01"};
 const x=pipeline([p,q,r,s],"2026-01-02");assert.deepEqual(x.totals,[{currency:"PKR",value:"250.50"},{currency:"USD",value:"0.30"}]);assert.equal(x.due.length,1);assert.equal(x.due[0].project.id,p.id);
 assert.equal(p.client.lead.provider,"FSA");const payload=quotationPayload(p,"Synthetic scope","Test terms");assert.match(payload.sections[2].body,/USD 0.10/);assert.ok(!JSON.stringify(payload).includes("ratings.food.gov.uk"));
});

import {seoSnapshot,compareSeo,seoProject} from "../src/seoProject.ts";
test("SEO improvement project starts as a prospect with original evidence and pending requirements",async()=>{
 const names=Array.from({length:12},(_,i)=>"Check "+i);
 const audit={scope:"Static fixture",review_count:1,findings:names.map((check,i)=>({check,status:i===0?"review":"pass",evidence:"Observed fixture "+i,recommendation:i===0?"Correct fixture":""}))};
 const s=seoSnapshot("Fixture","https://example.invalid/",false,audit);
 const p=await seoProject(s,["Check 0"]);
 assert.equal(p.client.stage,"Prospect");assert.equal(p.approved,false);assert.equal(p.requirements[0].status,"Pending");assert.equal(p.jobs[0].kind,"external_json");assert.equal(p.jobs[0].output.inspection,undefined);
 assert.match(await p.jobs[0].output.blob.text(),/Observed fixture 0/);
 await assert.rejects(seoProject(s,["Check 1"]),/Select only/);
 const next=seoSnapshot("Fixture","https://example.invalid/",false,{...audit,review_count:0,findings:audit.findings.map(f=>({...f,status:"pass"}))});
 assert.equal(compareSeo(s,next)[0].after,"pass");assert.throws(()=>compareSeo(s,{...next,retrieval:"direct HTTPS"}),/same business/);
});

test("journal job uses supplied CSV and no arbitrary execution",()=>{const r=route({id:"j",kind:"journal",payload:{csv:"fixture",currency:"PKR"}});assert.equal(r.url,"/v1/accounting/journal");assert.equal(r.init.method,"POST")});

import {initial as commerceInitial,setItem as commerceItem,setQuantity as commerceQuantity,fingerprint as commerceFingerprint,place as commercePlace,voidOrder as commerceVoid,setPromotion as commercePromotion,applyPromotion as commerceApply} from "../src/commerceModel.ts";
test("commerce stock, stale quote, promotions and one-time void",()=>{
 let s=commerceItem(commerceInitial(),{sku:"A",name:"Synthetic item",category:"Test",label:"Standard",price:"10.00",stock:5});
 assert.throws(()=>commerceItem(s,{...s.items[0],sku:"a"}),/Duplicate/);
 s=commerceQuantity(s,"A",2);s=commercePromotion(s,"SAVE","fixed","2");s=commerceApply(s,"save");assert.equal(s.options.discount,"2");
 const key=commerceFingerprint(s),quote={currency:"USD",total:"18.00",payment_status:"not_processed"};
 assert.throws(()=>commercePlace(commerceQuantity(s,"A",3),key,quote,"success"),/stale/);
 const failed=commercePlace(s,key,quote,"failure");assert.equal(failed.items[0].stock,5);
 const done=commercePlace(s,key,quote,"success");assert.equal(done.items[0].stock,3);assert.deepEqual(done.cart,{});
 const restored=commerceVoid(done,done.orders[0].id);assert.equal(restored.items[0].stock,5);assert.throws(()=>commerceVoid(restored,done.orders[0].id),/once/);
});

import {template as automationTemplate,inspectWorkflow} from "../src/automationModel.ts";
test("inactive automation fixture and malformed or unsafe workflow rejection",()=>{
 const w=automationTemplate("Lead intake");const a=inspectWorkflow(JSON.stringify(w));assert.equal(a.nodes,2);assert.equal(a.edges.length,1);assert.deepEqual(a.errors,[]);
 assert.ok(inspectWorkflow(JSON.stringify({...w,active:true})).errors.some(x=>x.includes("active:false")));
 assert.ok(inspectWorkflow(JSON.stringify({...w,nodes:[{...w.nodes[0],credentials:{demo:{id:"fixture"}}},w.nodes[1]]})).errors.some(x=>x.includes("credential references")));
 assert.ok(inspectWorkflow(JSON.stringify({...w,connections:{"Manual Trigger":{main:[[{node:"Missing",type:"main",index:0}]]}}})).errors.some(x=>x.includes("destination")));
});

import {createRequest as navRequest,validateGuide as navValidate,prompt as navPrompt,restoreProgress as navRestore,context as navContext} from "../src/navigatorModel.ts";
test("Navigator validates request identity, copy destination, and saved progress without acceptance claims",()=>{
 const p=createProject("Synthetic fixture","Verify stock balance");const r=navRequest(p,"English","Verify my work",navContext(p));
 const step={title:"Check stock",why:"Verify calculation",where:"Calc",instructions:["Open workbook","Read balance"],copyText:"35",pasteWhere:"Observation",expected:"35",troubleshoot:"Check rows",verify:"Compare to expected"};
 const g={requestId:r.id,route:"external",summary:"Recalculate",gaps:["Formula runtime"],prerequisites:["Calc installed"],cost:"No additional cost if installed",steps:[step]};
 const accepted=navValidate(JSON.stringify(g),r);assert.equal(accepted.steps[0].copyText,"35");assert.ok(navPrompt(r).includes(r.id));
 assert.throws(()=>navValidate(JSON.stringify({...g,requestId:"wrong"}),r),/another request/);
 assert.throws(()=>navValidate(JSON.stringify({...g,steps:[{...step,pasteWhere:""}]}),r),/destination/);
 const saved=navRestore(JSON.stringify({request:r,guide:g,index:0,observations:{"0":"35 displayed"}}),p);assert.equal(saved.observations["0"],"35 displayed");assert.throws(()=>navRestore(JSON.stringify(saved),{...p,revision:2}),/another revision/);
 assert.equal(p.reviewed,false);
});

import {restoreRequest,importGuideRecord,troubleContext} from "../src/navigatorModel.ts";
test("Navigator request recovery is scoped to project and revision",()=>{
 const p=createProject("Synthetic fixture","Check a workbook");const r=navRequest(p,"Urdu","Fix a problem",navContext(p));
 assert.equal(restoreRequest(JSON.stringify(r),p).id,r.id);
 assert.throws(()=>restoreRequest(JSON.stringify(r),{...p,id:"another"}),/another project/);
 const step={title:"Read cell",why:"Check result",where:"Calc",instructions:["Open cell"],copyText:"",pasteWhere:"",expected:"35",troubleshoot:"Check inputs",verify:"Read value"};
 const progress={request:r,guide:{requestId:r.id,route:"external",summary:"Verify",gaps:[],prerequisites:[],cost:"Free if installed",steps:[step]},index:0,observations:{"0":"30 displayed"}};
 const restored=importGuideRecord(JSON.stringify(progress),p);assert.equal(restored.index,0);assert.match(troubleContext(p,restored,"Windows","Observed 30 instead of 35"),/Observed 30 instead of 35/);
 assert.throws(()=>importGuideRecord(JSON.stringify(progress),{...p,revision:2}),/another revision/);
});

import {matches,toolContext} from "../src/externalTools.ts";
test("external tools match device and include explicit cost and limits",()=>{
 const win=matches("Spreadsheet calculation","Windows PC"),android=matches("Spreadsheet calculation","Android phone");
 assert.ok(win.some(t=>t.id==="calc"));assert.ok(!android.some(t=>t.id==="calc"));
 assert.ok(matches("Data analysis and dashboards","Windows PC").some(t=>t.id==="powerbi"));
 assert.ok(!matches("Data analysis and dashboards","Mac").some(t=>t.id==="powerbi"));
 const ctx=JSON.parse(toolContext("Spreadsheet calculation","Windows PC","Calc installed",win.find(t=>t.id==="calc")));
 assert.equal(ctx.selectedTool.name,"LibreOffice Calc");assert.match(ctx.warning,/not a verified installation/);
 assert.throws(()=>toolContext("Spreadsheet calculation","Android phone","",win.find(t=>t.id==="calc")),/selected device/);
});

import {makeSolution,encodeSolutions,decodeSolutions,mergeImported,reuseSolution,searchSolutions} from "../src/solutionLibrary.ts";
test("solution methods exclude old project context, require evidence for operator-tested status and reset on reuse",()=>{
 const p=createProject("PRIVATE-CLIENT","PRIVATE-BRIEF"),r=navRequest(p,"English","Verify my work",navContext(p));
 const step={title:"Check arithmetic",why:"Verify",where:"Calc",instructions:["Check value"],copyText:"35",pasteWhere:"Cell",expected:"35",troubleshoot:"Check inputs",verify:"Compare"};
 const guide={requestId:r.id,route:"external",summary:"Verify stock",gaps:[],prerequisites:[],cost:"Existing tools",steps:[step]};
 const progress={request:r,guide,index:0,observations:{"0":"PRIVATE-OBSERVATION"}};
 const opts={title:"Stock check",category:"Spreadsheet",environment:"Calc test fixture",reviewNote:"Observed result 35",tested:true,redactedGuide:JSON.stringify(guide)};
 assert.throws(()=>makeSolution({...progress,observations:{}},opts),/every step/);
 assert.throws(()=>makeSolution(progress,{...opts,redactedGuide:JSON.stringify({...guide,summary:"Edited"})}),/Draft/);
 const saved=makeSolution(progress,opts),raw=encodeSolutions([saved]);assert.equal(saved.status,"Operator tested");
 assert.ok(!raw.includes("PRIVATE-"));assert.equal(decodeSolutions(raw)[0].title,"Stock check");
 assert.equal(searchSolutions([saved],"stock","Spreadsheet").length,1);
 assert.equal(mergeImported([],raw)[0].status,"Draft");
 assert.equal(mergeImported([saved],raw).length,1);
 const next=createProject("New task","New scope"),reused=reuseSolution(next,saved);
 assert.equal(reused.request.projectId,next.id);assert.notEqual(reused.request.id,r.id);assert.deepEqual(reused.observations,{});assert.equal(next.reviewed,false);assert.equal(next.approved,false);
});

import {studioId,studioFromHash,studioHref,studioContext,studioScopes} from "../src/studioNavigator.ts";
test("studio assistance uses allowlisted identity and redacted user context, not imported evidence",()=>{
 assert.equal(studioFromHash("#navigator/reporting-studio"),"reporting-studio");assert.equal(studioFromHash("#navigator/__proto__"),undefined);assert.equal(studioId("constructor"),undefined);
 for(const id of Object.keys(studioScopes))assert.equal(studioFromHash(studioHref(id).slice(1)),id);
 const c=JSON.parse(studioContext("reporting-studio","Synthetic total mismatch"));assert.match(c.scope,/precision/);assert.equal(c.operatorReportedGoal,"Synthetic total mismatch");assert.match(c.limits,/No actual file/);
 assert.throws(()=>studioContext("reporting-studio",""),/Describe/);
});

test("repaired native workbook repeats original and generic validators; missing regression cannot pass",async()=>{
 const p=createProject("Inventory","100 products");
 const blob=new Blob([new Uint8Array([80,75,3,4,1])]);
 const oldCheck={requirement:"Inventory sheets",status:"Pass",actual:"fixture"};
 p.jobs=[{id:"a",kind:"inventory",parameter:100,output:{blob,filename:"old.xlsx",created:"now",inspection:{kind:"inventory",sha256:"0".repeat(64),bytes:5,method:"fixture",checks:[oldCheck,{requirement:"Historical test",status:"Pass",actual:"fixture"}]}}}];
 const n=await importExternal(p,new File([new Uint8Array([80,75,3,4,2])],"fixed.xlsx"),"a");
 const j=n.jobs[0];
 assert.equal(j.kind,"external_xlsx");assert.deepEqual(j.verification.native,{kind:"inventory",parameter:100});
 assert.equal(j.output.inspection,undefined);
 const legacy={...n,jobs:[{...j,verification:undefined}]};
 const migrated=recoverVerification(legacy,[{project:p}]);
 assert.deepEqual(migrated.jobs[0].verification,j.verification);
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",await j.output.blob.arrayBuffer())),v=>v.toString(16).padStart(2,"0")).join("");
 const original=globalThis.fetch,requests=[];
 try{
  globalThis.fetch=async(_url,init)=>{const body=JSON.parse(init.body);requests.push(body);return Response.json({kind:body.kind,sha256:hash,bytes:5,method:"fixture",checks:body.kind==="inventory"?[oldCheck]:[{requirement:"Workbook structure inventory",status:"Pass",actual:"fixture"}]})};
  const result=await inspect(j,j.output);
  assert.deepEqual(requests.map(x=>[x.kind,x.parameter]),[["external_xlsx",undefined],["inventory",100]]);
  assert.equal(requests[0].content_base64,requests[1].content_base64);
  assert.equal(result.checks.find(c=>c.requirement==="Inventory sheets").status,"Pass");
  assert.equal(result.checks.find(c=>c.requirement==="Historical test").status,"Fail");
  j.output.inspection=result;n.approved=true;n.requirements=[{id:"r",text:"inventory",status:"Pass",evidence:"fixture"}];
  assert.equal(canReview(n),false);
  const n2=await importExternal(n,new File([new Uint8Array([80,75,3,4,3])],"fixed2.xlsx"),"a");
  assert.equal(n2.jobs[0].verification.native.parameter,100);
  assert.ok(n2.jobs[0].verification.required.includes("Historical test"));
 }finally{globalThis.fetch=original}
});
