import assert from "node:assert/strict";
import {chromium} from "playwright";
import {spawnSync} from "node:child_process";
import {readFile} from "node:fs/promises";
const base="http://127.0.0.1:8765";
const password=process.env.NEXORA_HOST_PASSWORD;assert.ok(password);
const browser=await chromium.launch({headless:true});
const results=[];
function workbook(file,sheet){const path=file;const p=spawnSync("python",["-c","import sys,json; from openpyxl import load_workbook; w=load_workbook(open(sys.argv[1],\'rb\'),read_only=True,data_only=True); print(json.dumps(list(w[sys.argv[2]].values),default=str)); w.close()",path,sheet],{encoding:"utf8"});assert.equal(p.status,0,p.stderr);return JSON.parse(p.stdout)}
async function trial(id,fn){
 const context=await browser.newContext({httpCredentials:{username:"owner",password},acceptDownloads:true,viewport:{width:390,height:844}});
 const page=await context.newPage();page.on("dialog",d=>d.accept());
 try{const actual=await fn(page,context);results.push({id,status:"PASS",actual});}
 catch(e){results.push({id,status:"FAIL",actual:String(e).slice(0,1000)});}
 finally{await context.close();console.log("OUTCOME "+JSON.stringify(results.at(-1)))}
}
try{
 await trial("REPORT-01",async page=>{
  await page.goto(base+"/#reporting-studio");const root=page.locator("#panel-reporting-studio");
  await root.getByLabel("Select sales CSV files").setInputFiles([{name:"jan.csv",mimeType:"text/csv",buffer:Buffer.from("product,quantity,unit_price,unit_cost\nA,10,12.50,8.25\n")},{name:"feb.csv",mimeType:"text/csv",buffer:Buffer.from("product,quantity,unit_price,unit_cost\nB,3,100,60\n")}]);
  const [d]=await Promise.all([page.waitForEvent("download"),root.getByRole("button",{name:"Generate Excel report",exact:true}).click()]);
  const rows=workbook(await d.path(),"Summary");
  assert.deepEqual(rows.at(-1),["Total",2,425,262.5,162.5]);
  return {file:d.suggestedFilename(),total:rows.at(-1)};
 });
 await trial("JOURNAL-01",async page=>{
  await page.goto(base+"/");await page.getByLabel("Project name").fill("Synthetic accounting outcome");await page.getByLabel("Client brief").fill("Journal and trial balance with opening cash 1000.00 and expense 125.50.");
  await page.getByRole("button",{name:"Create project →"}).click();
  await page.getByLabel("Deliverable type").selectOption("journal");
  await page.getByLabel("Journal currency").selectOption("PKR");
  await page.getByLabel("Journal CSV").fill("entry_id,date,account,description,debit,credit\nE1,2026-01-01,Cash,Opening,1000.00,0\nE1,2026-01-01,Capital,Opening,0,1000.00\nE2,2026-01-02,Expense,Purchase,125.50,0\nE2,2026-01-02,Cash,Purchase,0,125.50\n");
  await page.getByRole("button",{name:"Add to execution plan"}).click();
  await page.getByRole("button",{name:"Approve plan →"}).click();
  await page.getByRole("button",{name:"Generate deliverables",exact:true}).click();
  const [d]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download draft file"}).click()]);
  const rows=workbook(await d.path(),"Trial Balance");assert.deepEqual(rows.find(r=>r[0]==="Cash"),["Cash",1000,125.5,874.5,0]);assert.deepEqual(rows.at(-1),["TOTAL",1125.5,1125.5,1000,1000]);
  return {file:d.suggestedFilename(),cash:rows.find(r=>r[0]==="Cash"),total:rows.at(-1)};
 });
 await trial("COMMERCE-01",async page=>{
  await page.goto(base+"/#commerce-studio");const r=page.locator("#panel-commerce-studio");
  await r.getByLabel("SKU",{exact:true}).fill("TEST-A");await r.getByLabel("Product name",{exact:true}).fill("Synthetic product");await r.getByLabel("Category",{exact:true}).fill("Fixture");await r.getByLabel("Unit price",{exact:true}).fill("100");await r.getByLabel("Stock quantity",{exact:true}).fill("5");await r.getByRole("button",{name:"Save SKU",exact:true}).click();
  await r.getByLabel("Quantity for TEST-A",{exact:true}).fill("2");
  await r.getByLabel("Discount",{exact:true}).fill("10");await r.getByLabel("Tax rate %",{exact:true}).fill("15");await r.getByLabel("Shipping",{exact:true}).fill("10");
  await r.getByRole("button",{name:"Calculate cart estimate"}).click();await r.getByText("USD 217.00",{exact:true}).waitFor();
  await r.getByRole("button",{name:"Record simulated order"}).click();await r.getByText("confirmed · USD 217.00",{exact:true}).waitFor();
  const read=()=>page.evaluate(()=>JSON.parse(localStorage.getItem("nexora-commerce-workspace-v2")));
  let s=await read();assert.equal(s.items[0].stock,3);assert.equal(s.orders[0].payment_status,"not_processed");
  await page.reload();await r.getByRole("button",{name:"Void simulation"}).click();await r.getByText("voided · USD 217.00",{exact:true}).waitFor();s=await read();assert.equal(s.items[0].stock,5);assert.equal(s.orders[0].state,"voided");
  return {total:"217.00",initialStock:5,afterOrder:3,afterVoid:5,payment:s.orders[0].payment_status};
 });
 await trial("AUTOMATION-01",async page=>{
  await page.goto(base+"/#automation-studio");const r=page.locator("#panel-automation-studio");
  await r.getByRole("button",{name:"Load synthetic workflow"}).click();await r.getByText("2 nodes · 1 connections · 0 blocking issue(s)",{exact:true}).waitFor();
  const [d]=await Promise.all([page.waitForEvent("download"),r.getByRole("button",{name:"Download inactive workflow JSON"}).click()]);
  const w=JSON.parse(await readFile(await d.path(),"utf8"));assert.equal(w.active,false);assert.equal(w.nodes.length,2);assert.equal(w.connections["Manual Trigger"].main[0][0].node,"Prepare synthetic fields");
  await r.locator("label").filter({hasText:/^Workflow JSON/}).locator("textarea").fill(JSON.stringify({...w,active:true}));await r.getByText("Workflow must explicitly have active:false",{exact:true}).waitFor();assert.equal(await r.getByRole("button",{name:"Download inactive workflow JSON"}).isEnabled(),false);
  return {file:d.suggestedFilename(),nodes:w.nodes.length,active:w.active,activeImportBlocked:true,scope:"Export and static validation only; n8n runtime not tested"};
 });
 await trial("SEO-01",async page=>{
  await page.goto(base+"/#seo-studio");const r=page.locator("#panel-seo-studio");
  await r.getByText("Load a discovered business",{exact:true}).click();await r.getByLabel("Business name",{exact:true}).fill("Synthetic website");await r.getByLabel("Website or page reference (optional)").fill("https://example.invalid/");
  await r.locator("label").filter({hasText:/^Page HTML/}).locator("textarea").fill("<html><head></head><body><img src='example.png'><a href='#'>Link</a></body></html>");await r.getByRole("button",{name:"Run SEO audit"}).click();await r.getByText("Page title — review",{exact:true}).waitFor();
  await r.getByText("Compare before and after audit",{exact:true}).click();await r.getByRole("button",{name:"Save current audit as baseline"}).click();
  await r.locator("label").filter({hasText:/^Page HTML/}).locator("textarea").fill("<html lang='en'><head><title>Fixture</title><meta name='description' content='Example'><meta name='viewport' content='width=device-width'><link rel='canonical' href='https://example.invalid/'></head><body><h1>Fixture</h1><img src='example.png' alt='Example' width='100' height='50'><a href='/about'>About</a></body></html>");await r.getByRole("button",{name:"Run SEO audit"}).click();await r.getByText("0 checks need review",{exact:true}).waitFor();
  // Details may remain closed after result is replaced.
  const summary=r.getByText("Compare before and after audit",{exact:true});if(!(await summary.evaluate(el=>el.parentElement.open)))await summary.click();
  await r.getByText("Page title: review → pass",{exact:true}).waitFor();
  const comparison=await r.getByText(/Review-to-pass:/).innerText();assert.match(comparison,/pass-to-review: 0/);
  return {comparison,remainingReview:0,scope:"Supplied HTML only"};
 });
}finally{await browser.close()}
console.log("OUTCOME_REGISTER "+JSON.stringify(results));
if(results.some(r=>r.status!=="PASS"))process.exitCode=1;
