import assert from "node:assert/strict";
import {chromium} from "playwright";
const base="http://127.0.0.1:8765";
const username="owner",password=process.env.NEXORA_HOST_PASSWORD;
assert.ok(password,"Test-only host password required");
const browser=await chromium.launch({headless:true});
try{
 const context=await browser.newContext({httpCredentials:{username,password},viewport:{width:390,height:844},acceptDownloads:true});
 const page=await context.newPage();
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 page.on("dialog",d=>d.accept());
 const started=Date.now();
 await page.goto(base+"/");
 await page.getByRole("heading",{name:"Start with the client brief"}).waitFor();
 const initial=await page.evaluate(()=>performance.getEntriesByType("resource").filter(r=>r.name.endsWith(".js")).map(r=>({url:r.name,bytes:r.decodedBodySize})));
 assert.ok(initial.every(r=>!r.url.includes("LegacyWorkspace")),"Legacy tools loaded on initial route");
 console.log("PERFORMANCE initial workspace",JSON.stringify({elapsedMs:Date.now()-started,jsBytes:initial.reduce((a,r)=>a+r.bytes,0),resources:initial}));
 await page.getByLabel("Project name").fill("Inventory QA fixture");
 await page.getByLabel("Client brief").fill("Create a 100-product inventory workbook with stock formulas and dashboard.");
 await page.getByRole("button",{name:"Create project →"}).click();
 await page.getByRole("heading",{name:"Choose an execution engine"}).waitFor();
 await page.getByLabel("Product capacity").fill("100");
 await page.getByRole("button",{name:"Add to execution plan"}).click();
 await page.getByRole("button",{name:"Approve plan →"}).click();
 await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
 await page.getByRole("button",{name:"Download draft file"}).waitFor({timeout:30000});
 const [file]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download draft file"}).click()]);
 assert.equal(file.suggestedFilename(),"nexora-inventory.xlsx");
 await page.getByRole("button",{name:"Proceed to verification →"}).click();
 await page.getByRole("button",{name:"Run supported checks"}).click();
 await page.locator(".pro-check").filter({hasText:"Actual Excel recalculation and interaction"}).waitFor({timeout:30000});
 assert.equal(await page.locator(".pro-fail").count(),0);
 assert.ok(await page.locator(".pro-blocked").count()>0);
 await page.getByLabel("Requirement",{exact:true}).fill("Capacity is 100 products");
 await page.getByRole("button",{name:"Add requirement"}).click();
 await page.getByText("Capacity is 100 products",{exact:true}).waitFor();
 await page.getByRole("button",{name:"Review delivery →"}).click();
 assert.equal(await page.getByRole("button",{name:"Record final review"}).isEnabled(),false);
 await page.reload();
 await page.getByRole("button",{name:/Inventory QA fixture/}).click();
 await page.getByRole("button",{name:"3. Build"}).click();
 await page.getByRole("button",{name:"Download draft file"}).waitFor();
 await page.getByRole("button",{name:"4. Verify"}).click();
 await page.locator(".pro-check").filter({hasText:"Actual Excel recalculation and interaction"}).waitFor();
 assert.equal(await page.locator(".pro-fail").count(),0);
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+2),"Mobile layout overflows");
 await page.setViewportSize({width:1440,height:900});
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+2),"Desktop layout overflows");



 // Seed explicitly synthetic source records to verify project capture, not provider availability.
 await page.evaluate(()=>{
  localStorage.setItem("nexora-real-leads-v1",JSON.stringify([{record:{id:"fixture-1",name:"Synthetic studio",category:"design",address:"Fixture address",website:"",phone:"",status:"unknown",release:"fixture",source:"https://docs.overturemaps.org/guides/places/"},websiteReview:"Unchecked",notes:"Test fixture"}]));
  localStorage.setItem("nexora-social-audience-v1",JSON.stringify([{platform:"Meta",account:"Fixture account",audience:"followers",start_date:"2026-01-01",end_date:"2026-01-31",dimension:"city",segment:"Fixture city",value:"25",unit:"percent"}]));
 });
 await page.getByRole("button",{name:"1. Brief"}).click();
 await page.getByRole("button",{name:"Read saved research"}).click();
 await page.getByRole("button",{name:"Select displayed records"}).click();
 await page.getByRole("button",{name:"Attach 1 selected records"}).click();
 await page.getByText("Business leads · 1 records",{exact:true}).waitFor();
 await page.getByLabel("Research source").selectOption("audience");
 await page.getByRole("button",{name:"Read saved research"}).click();
 await page.getByRole("button",{name:"Select displayed records"}).click();
 await page.getByRole("button",{name:"Attach 1 selected records"}).click();
 await page.getByText("Audience reports · 1 records",{exact:true}).waitFor();

 // Project client metadata is local and included in the private backup.
 await page.getByLabel("Client organization").fill("Synthetic client fixture");
 await page.getByLabel("Opportunity stage").selectOption("Proposal");
 await page.getByLabel("Estimated project value").fill("250.50");
 await page.getByRole("button",{name:"Save client record"}).click();
 await page.getByText("Saved stage: Proposal · Estimated USD 250.50 · Follow-up not scheduled",{exact:true}).waitFor();

 // Export a real project backup and restore the file without trusting old approvals.
 await page.getByText("Backup and recovery",{exact:true}).click();
 const [backup]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download project backup"}).click()]);
 const backupPath=await backup.path();
 assert.ok(backupPath);
 await page.getByLabel("Restore project backup").setInputFiles(backupPath);
 await page.getByText("Restored as a new project. Review the plan and rerun tests before delivery.",{exact:true}).waitFor({timeout:30000});
 assert.equal(await page.getByRole("button",{name:/Inventory QA fixture/}).count(),2);
 await page.getByText("Saved stage: Proposal · Estimated USD 250.50 · Follow-up not scheduled",{exact:true}).waitFor();
 await page.getByText("Business leads · 1 records",{exact:true}).waitFor();
 await page.getByText("Audience reports · 1 records",{exact:true}).waitFor();
 await page.getByRole("button",{name:"3. Build"}).click();
 await page.getByRole("button",{name:"Download draft file"}).waitFor();
 assert.equal(await page.getByRole("button",{name:"Generate missing / failed files"}).isEnabled(),false);
 await page.getByRole("button",{name:"4. Verify"}).click();
 await page.getByText("No inspection evidence.",{exact:true}).waitFor();
 await page.getByRole("button",{name:"Review delivery →"}).click();
 assert.equal(await page.getByRole("button",{name:"Record final review"}).isEnabled(),false);
 console.log("Backup recovery preserves file bytes, creates separate project and clears approvals and inspection claims.");


 // Correct a single job and verify the prior generated file remains in history.
 await page.getByRole("button",{name:"4. Verify"}).click();
 await page.getByLabel("Corrected capacity").fill("120");
 await page.getByRole("button",{name:"Save targeted correction"}).click();
 await page.getByText("Targeted revision saved. Previous revision archived; approve the corrected plan before generating.",{exact:true}).waitFor();
 await page.getByText("Parameter: 120",{exact:true}).waitFor();
 await page.getByRole("button",{name:"4. Verify"}).click();
 await page.getByRole("button",{name:"Download prior Inventory workbook",exact:true}).waitFor();
 const [archivedFile]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download prior Inventory workbook",exact:true}).click()]);
 assert.ok(archivedFile.suggestedFilename().endsWith("nexora-inventory.xlsx"));
 await page.getByRole("button",{name:"2. Plan"}).click();
 await page.getByRole("button",{name:"Approve plan →"}).click();
 await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
 await page.getByRole("button",{name:"Download draft file"}).waitFor({timeout:30000});
 await page.getByRole("button",{name:"Proceed to verification →"}).click();
 await page.getByRole("button",{name:"Run supported checks"}).click();
 await page.getByText("120 requested product rows; headers inspected",{exact:true}).waitFor({timeout:30000});
 assert.equal(await page.locator(".pro-fail").count(),0);
 console.log("Targeted correction: archived original, reapproved, generated and inspected 120-product revision.");

 // Exercise the actual document forms, as well as the schema-based import path.
 await page.getByRole("button",{name:"+ New project",exact:true}).click();
 await page.getByLabel("Project name").fill("Document form QA fixture");
 await page.getByLabel("Client brief").fill("Create a Word and PDF report from supplied content.");
 await page.getByRole("button",{name:"Create project →"}).click();
 await page.getByLabel("Deliverable type").selectOption("docx");
 await page.getByLabel("Document title").fill("Document fixture");
 await page.getByLabel("Supplied report content").fill("Synthetic test content.");
 await page.getByRole("button",{name:"Add to execution plan"}).click();
 await page.getByLabel("Deliverable type").selectOption("pdf");
 await page.getByLabel("Document title").fill("PDF fixture");
 await page.getByLabel("Supplied report content").fill("Synthetic test content.");
 await page.getByRole("button",{name:"Add to execution plan"}).click();
 await page.getByRole("button",{name:"Approve plan →"}).click();
 await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
 await page.waitForFunction(()=>Array.from(document.querySelectorAll("button")).filter(b=>b.textContent==="Download draft file").length===2,{},{timeout:45000});
 await page.getByRole("button",{name:"Proceed to verification →"}).click();
 await page.getByRole("button",{name:"Run supported checks"}).click();
 await page.locator(".pro-check").filter({hasText:"PDF rendering and content"}).waitFor({timeout:45000});
 assert.equal(await page.locator(".pro-fail").count(),0);
 // All ten supported native job types through the unified workspace.
 await page.getByRole("button",{name:"+ New project",exact:true}).click();
 await page.getByLabel("Project name").fill("Ten-engine QA fixture");
 await page.getByLabel("Client brief").fill("Synthetic engine regression fixtures. No client data.");
 await page.getByRole("button",{name:"Create project →"}).click();
 await page.getByText("ChatGPT manual bridge for complex jobs",{exact:true}).click();
 const site={brief:{business:"Synthetic studio"},approved:true,preset:"corporate",title:"Test website",description:"Example description",contact:"hello@example.com",services:[{title:"Service",description:"Example"}]};
 const doc={kind:"Report",title:"Synthetic report",author:"QA",sections:[{heading:"Results",body:"Synthetic test content"}]};
 const jobs=[{id:"inventory",kind:"inventory",parameter:100},{id:"financial",kind:"financial",parameter:2026},{id:"invoice",kind:"invoice",parameter:"PKR"},{id:"website",kind:"website",payload:site},{id:"multipage",kind:"multipage",payload:{home:site,pages:[{slug:"about",label:"About",title:"About us",description:"Our studio",sections:[{heading:"History",body:"Example"}]}]}},{id:"docx",kind:"docx",payload:doc},{id:"pdf",kind:"pdf",payload:doc},{id:"sql",kind:"sql",payload:{tables:[{name:"customers",columns:[{name:"id",type:"INTEGER",primary_key:true}]}]}},{id:"clean",kind:"clean",payload:{csv:"name,age\nAlice,30\nAlice,30"}},{id:"seo",kind:"seo",payload:{html:"<html><head><title>Example</title></head><body><h1>Example</h1></body></html>"}}];
 await page.getByLabel("Paste ChatGPT job response").fill(JSON.stringify(jobs));
 await page.getByRole("button",{name:"Import job plan"}).click();
 await page.getByRole("button",{name:"Approve plan →"}).click();
 await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
 await page.waitForFunction(()=>Array.from(document.querySelectorAll("button")).filter(b=>b.textContent==="Download draft file").length===10,{},{timeout:90000});
 await page.getByRole("button",{name:"Proceed to verification →"}).click();
 await page.getByRole("button",{name:"Run supported checks"}).click();
 await page.locator(".pro-check").filter({hasText:"SEO findings and scope"}).waitFor({timeout:90000});
 assert.equal(await page.locator(".pro-fail").count(),0);
 assert.equal(await page.getByRole("button",{name:"Review delivery →"}).isEnabled(),true);
 await page.getByRole("button",{name:"Review delivery →"}).click();
 assert.equal(await page.getByRole("button",{name:"Record final review"}).isEnabled(),false);
 console.log("Ten native engines: generated and inspected real files through hosted UI; unverified requirements block delivery.");


 // Source packaging is inert. Use a benign synthetic source fixture, not client code.
 await page.getByRole("button",{name:"+ New project",exact:true}).click();
 await page.getByLabel("Project name").fill("Source package fixture");
 await page.getByLabel("Client brief").fill("Synthetic fixture: deliver README and a simple text source file.");
 await page.getByRole("button",{name:"Create project →"}).click();
 await page.getByLabel("Deliverable type").selectOption("source");
 await page.getByLabel("Source bundle JSON").fill(JSON.stringify({files:[{path:"README.md",content:"Synthetic fixture; no runtime needed."},{path:"example.txt",content:"Hello fixture"}]}));
 await page.getByRole("button",{name:"Add to execution plan"}).click();
 await page.getByRole("button",{name:"Approve plan →"}).click();
 await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
 await page.getByRole("button",{name:"Download draft file"}).waitFor({timeout:30000});
 await page.getByRole("button",{name:"Proceed to verification →"}).click();
 await page.getByRole("button",{name:"Run supported checks"}).click();
 await page.locator(".pro-check").filter({hasText:"Custom application execution and security"}).waitFor({timeout:30000});
 assert.equal(await page.locator(".pro-fail").count(),0);
 await page.getByLabel("External test evidence").fill("Synthetic test fixture consists only of text; no executable code. Manual evidence workflow test, not client certification.");
 await page.getByRole("button",{name:"Save external evidence"}).click();
 await page.getByLabel("Requirement",{exact:true}).fill("Package synthetic README and text source");
 await page.getByRole("button",{name:"Add requirement"}).click();
 await page.getByLabel("Observed evidence").fill("Synthetic fixture test; source archive contains two expected text files.");
 await page.getByLabel("Requirement result").selectOption("Pass");
 await page.getByRole("button",{name:"Save evidence"}).click();
 await page.getByRole("button",{name:"Review delivery →"}).click();
 assert.equal(await page.getByRole("button",{name:"Download complete delivery ZIP"}).isEnabled(),false);
 await page.getByRole("button",{name:"Record final review"}).click();
 const [delivery]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download complete delivery ZIP"}).click()]);
 assert.equal(delivery.suggestedFilename(),"nexora-client-delivery.zip");
 const {readFile}=await import("node:fs/promises");
 const bytes=await readFile(await delivery.path());
 assert.equal(bytes.readUInt32LE(0),0x04034b50);
 assert.equal(bytes.readUInt32LE(bytes.length-22),0x06054b50);
 assert.equal(bytes.readUInt16LE(bytes.length-12),2);
 assert.ok(bytes.includes(Buffer.from("delivery-manifest.json")));
 console.log("Source archive and gated delivery ZIP tested with synthetic fixture.");

 await page.goto(base+"/#crm-studio");
 await page.getByRole("heading",{name:"Local CRM demo",exact:true}).waitFor({timeout:30000});
 await page.goto(base+"/#professional");
 await page.getByRole("heading",{name:"Start with the client brief"}).waitFor();
 assert.deepEqual(errors,[]);
 console.log("Browser integration: create, generate, inspect, block premature approval, reload stored file and evidence, mobile and desktop layout passed.");
 await context.close();
}finally{await browser.close()}
