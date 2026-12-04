import assert from "node:assert/strict";
import {chromium} from "playwright";
const browser=await chromium.launch({headless:true});
const password=process.env.NEXORA_HOST_PASSWORD;
assert.ok(password,"Test password required");
const results=[];
try {
 const context=await browser.newContext({httpCredentials:{username:"owner",password},acceptDownloads:true});
 const page=await context.newPage();
 async function check(name,fn){try{const evidence=await fn();results.push({name,status:"PASS",evidence})}catch(e){results.push({name,status:"NOT VERIFIED",evidence:String(e).slice(0,600)})}}
 const root="http://127.0.0.1:8765/";
 await check("FSA Westminster live restaurant data through browser",async()=>{
  await page.goto(root+"lead-intelligence/");
  await page.getByText("Update FSA records",{exact:true}).click();
  await page.locator("#liveSearch").waitFor();
  await page.locator("#discoveryArea").selectOption("533");
  await page.locator("#liveSearch").click({timeout:30000});
  await page.waitForFunction(()=>!document.querySelector("#liveSearch").disabled&&!(document.querySelector("#liveStatus").textContent||"").includes("Requesting records"),null,{timeout:30000});
  const status=await page.locator("#liveStatus").innerText();
  assert.match(status,/^Live FSA API · Retrieved /,"Live source failed or fallback was displayed: "+status);
  const ids=await page.locator('#liveResults a[href*="ratings.food.gov.uk/business/"]').evaluateAll(a=>a.map(x=>x.href));
  assert.equal(ids.length,100,"Expected 100 real records");assert.equal(new Set(ids).size,100);
  const [csv]=await Promise.all([page.waitForEvent("download"),page.locator("#liveExport").click()]);
  assert.equal(csv.suggestedFilename(),"nexora-london-businesses.csv");
  return {source:"https://api.ratings.food.gov.uk/Establishments",count:ids.length,status,export:csv.suggestedFilename()};
 });
 await check("Overture live business search through browser",async()=>{
  await page.goto(root+"lead-intelligence/custom-search/");
  await page.locator("#businessForm").waitFor();
  await page.getByText("Enter coordinates instead",{exact:true}).click();
  await page.locator("#lat").fill("51.5074");
  await page.locator("#lon").fill("-0.1278");
  await page.locator("#radius").fill("0.5");
  await page.locator("#category").fill("restaurant");
  await page.getByRole("button",{name:"Search businesses",exact:true}).click();
  await page.waitForFunction(()=>!(document.querySelector("#status")?.textContent||"").includes("Reading business records"),null,{timeout:90000});
  const status=await page.locator("#status").innerText();
  assert.match(status,/^Showing [1-9]\d* of \d+ matching businesses · Overture release /,"No verified live results: "+status);
  const count=await page.locator("#results details").count();
  assert.ok(count>0&&count<=100);
  return {source:"https://docs.overturemaps.org/guides/places/",count,status};
 });
 await context.close();
}finally{await browser.close()}
console.log("LIVE PROVIDER EVIDENCE "+JSON.stringify(results));
if(results.some(r=>r.status!=="PASS"))process.exitCode=1;
