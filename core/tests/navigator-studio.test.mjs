import assert from "node:assert/strict";
import {chromium} from "playwright";
const browser=await chromium.launch();
try{
 const ctx=await browser.newContext({httpCredentials:{username:"owner",password:process.env.NEXORA_HOST_PASSWORD},viewport:{width:390,height:844}});
 const page=await ctx.newPage();
 await page.goto("http://127.0.0.1:8765/");
 await page.getByLabel("Project name").fill("Studio handoff fixture");
 await page.getByLabel("Client brief").fill("Review synthetic report totals");
 await page.getByRole("button",{name:"Create project →"}).click();
 await page.getByRole("button",{name:"AI Navigator",exact:true}).waitFor();
 const routes=["reporting-studio","automation-studio","seo-studio","crm-studio","commerce-studio","website-studio","custom-project","design-tools"];
 for(const id of routes){
  await page.goto("http://127.0.0.1:8765/#"+id);
  const link=page.getByRole("link",{name:"AI Navigator help ↗",exact:true});
  await link.waitFor();assert.equal(await link.getAttribute("href"),"/#navigator/"+id);
 }
 for(const [path,id] of [["lead-intelligence/","uk-food-discovery"],["lead-intelligence/custom-search/","business-discovery"],["lead-intelligence/trends/","market-trends"],["legacy-tools.html","legacy-tools"]]){
  await page.goto("http://127.0.0.1:8765/"+path);
  assert.equal(await page.getByRole("link",{name:"AI Navigator help ↗",exact:true}).getAttribute("href"),"/#navigator/"+id);
 }
 await page.goto("http://127.0.0.1:8765/#reporting-studio");
 const [guidePage]=await Promise.all([ctx.waitForEvent("page"),page.getByRole("link",{name:"AI Navigator help ↗",exact:true}).click()]);
 const panel=guidePage.getByRole("region",{name:"Studio assistance"});
 await panel.getByRole("heading",{name:"Get help with Reporting Studio"}).waitFor();
 assert.equal(await panel.getByRole("button",{name:"Prepare studio-specific guidance"}).isEnabled(),false);
 await guidePage.getByRole("button",{name:/Studio handoff fixture/}).click();
 await panel.getByLabel("What do you need help with?").fill("Expected 425, actual 400 (synthetic fixture)");
 await panel.getByRole("button",{name:"Prepare studio-specific guidance"}).click();
 const navigator=guidePage.getByRole("region",{name:"AI Navigator"});
 await navigator.getByRole("button",{name:"Use studio context in AI prompt"}).click();
 const context=await navigator.getByLabel("Review and edit context before sharing").inputValue();
 assert.match(context,/Reporting Studio/);assert.match(context,/Expected 425, actual 400/);assert.match(context,/No actual file/);
 assert.equal(await navigator.getByRole("button",{name:"Prepare Navigator prompt"}).isEnabled(),false);
 assert.ok(await guidePage.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
 assert.match(page.url(),/#reporting-studio$/);
 console.log("STUDIO_NAVIGATOR_OUTCOME "+JSON.stringify({reactStudioLinks:routes.length,staticLinks:4,manualGoal:true,sourceTabPreserved:true,explicitProjectSelection:true,privacyGate:true,scope:"identity and operator description only"}));
}finally{await browser.close()}
