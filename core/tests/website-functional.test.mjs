import assert from "node:assert/strict";
import {chromium,request} from "playwright";
import {spawnSync} from "node:child_process";
const api=await request.newContext({extraHTTPHeaders:{Origin:"http://127.0.0.1:8765"},httpCredentials:{username:"owner",password:process.env.NEXORA_HOST_PASSWORD}});
const home={brief:{business:"Synthetic browser fixture"},approved:true,preset:"corporate",title:"Synthetic website",description:"Synthetic description",contact:"hello@example.com",services:[{title:"Service",description:"Example"}]};
const res=await api.post("http://127.0.0.1:8765/v1/website/multipage/export",{data:{home,pages:[{slug:"about",label:"About",title:"About us",description:"About the fixture",sections:[{heading:"History",body:"Synthetic content"}]}]}});
assert.ok(res.ok(),"Native website generation HTTP "+res.status());
const unpack=spawnSync("python",["-c","import sys,io,zipfile,json; z=zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())); print(json.dumps({n:z.read(n).decode('utf-8') for n in z.namelist() if n.endswith(('.html','.css'))}))"],{input:await res.body(),maxBuffer:1_000_000});
assert.equal(unpack.status,0);const files=JSON.parse(unpack.stdout.toString());
const browser=await chromium.launch();
try{
 for(const width of [320,390,768,1440]){
  const ctx=await browser.newContext({viewport:{width,height:900},javaScriptEnabled:false});
  const failed=[];const page=await ctx.newPage();
  await ctx.route("**/*",async route=>{
    const u=new URL(route.request().url());const key=u.pathname.slice(1)||"index.html";
    if(u.origin!=="https://fixture.invalid"||!Object.hasOwn(files,key)){failed.push(u.href);await route.abort();return;}
    await route.fulfill({status:200,contentType:key.endsWith(".css")?"text/css":"text/html",body:files[key],headers:{"Content-Security-Policy":"default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'"}});
  });
  await page.goto("https://fixture.invalid/index.html");
  await page.getByRole("heading",{name:"Synthetic website",exact:true}).waitFor();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),"Home overflows at "+width);
  assert.ok(await page.evaluate(()=>document.styleSheets.length>0),"Stylesheet not loaded");
  await page.getByRole("link",{name:"About",exact:true}).first().click();
  await page.waitForURL("**/about.html");
  await page.getByRole("heading",{name:"About us",exact:true}).waitFor();
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),"About overflows at "+width);
  assert.deepEqual(failed,[]);
  await ctx.close();
 }
 console.log("Native multi-page website: actual Chromium navigation and layout at 320, 390, 768, 1440px passed; network intercepted, scripts disabled.");
}finally{await browser.close();await api.dispose()}
