import assert from "node:assert/strict";
const root="http://127.0.0.1:8765";
const auth="Basic "+Buffer.from("owner:"+process.env.NEXORA_HOST_PASSWORD).toString("base64");
const headers={Authorization:auth,Origin:root,"Content-Type":"application/json"};
async function status(path,expected,init={}){
 const r=await fetch(root+path,init);assert.equal(r.status,expected,path+" HTTP status");return r;
}
await status("/health",200);
await status("/",401);
await status("/v1/crm/customers",401);
const home=await status("/",200,{headers:{Authorization:auth}});
for(const [key,value] of Object.entries({"cache-control":"no-store","x-content-type-options":"nosniff","x-frame-options":"DENY","referrer-policy":"no-referrer"}))assert.equal(home.headers.get(key),value);
await status("/v1/ai/cloud/generate",403,{method:"POST",headers,body:"{}"});
await status("/v1/ai/local/generate",403,{method:"POST",headers,body:"{}"});
await status("/v1/data/clean",403,{method:"POST",headers:{...headers,Origin:"https://example.invalid"},body:"{}"});
await status("/v1/data/clean",403,{method:"POST",headers:{Authorization:auth,"Content-Type":"application/json"},body:"{}"});
await status("/v1/data/clean",413,{method:"POST",headers,body:"x".repeat(8*1024*1024+1)});
await status("/v1/artifacts/inspect",422,{method:"POST",headers,body:JSON.stringify({kind:"source",content_base64:"!"})});
await status("/v1/projects/package",422,{method:"POST",headers,body:JSON.stringify({files:[{path:"../unsafe.txt",content:"fixture"}]})});
console.log("Hosted security regression: authentication, response headers, disabled model execution, origin checks, request bounds and invalid artifact/source rejection.");
