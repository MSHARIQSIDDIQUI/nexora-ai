import {clientStages,validateClient,type ClientRecord,type Project,type ResearchSnapshot} from "./professionalModel.ts";
export function leadClient(row:Record<string,string>,captured:string):ClientRecord{
 return validateClient({organization:row.business.slice(0,200),contact:"",stage:"Prospect",currency:"USD",estimate:"0",followUp:"",notes:"Public-source prospect; verify current business details and permissions before contact.",lead:{id:row.id,provider:row.provider||"Legacy / unspecified",source:row.source,release:row.release,address:row.address,captured}});
}
export function localDay(date=new Date()){return [date.getFullYear(),String(date.getMonth()+1).padStart(2,"0"),String(date.getDate()).padStart(2,"0")].join("-")}
export function moneyMinor(v:string){if(!/^\d{1,9}(\.\d{1,2})?$/.test(v))throw Error("Invalid amount");const [a,b=""]=v.split(".");return BigInt(a)*100n+BigInt(b.padEnd(2,"0"))}
export function moneyText(n:bigint){return (n/100n).toString()+"."+String(n%100n).padStart(2,"0")}
export function pipeline(projects:Project[],today=localDay()){
 const rows=projects.filter(p=>p.client).map(p=>({project:p,client:p.client!}));
 const active=rows.filter(x=>!["Closed","Lost"].includes(x.client.stage));
 const totals=new Map<string,bigint>();for(const x of active){const c=validateClient(x.client);totals.set(c.currency,(totals.get(c.currency)||0n)+moneyMinor(c.estimate))}
 const stages=clientStages.map(stage=>({stage,count:rows.filter(x=>x.client.stage===stage).length}));
 const due=active.filter(x=>x.client.followUp&&x.client.followUp<=today).sort((a,b)=>a.client.followUp.localeCompare(b.client.followUp));
 return {rows,active,stages,due,totals:[...totals].sort(([a],[b])=>a.localeCompare(b)).map(([currency,value])=>({currency,value:moneyText(value)}))};
}
export function quotationPayload(p:Project,scope:string,terms:string){
 if(!p.client)throw Error("Save a client record first");const c=validateClient(p.client);
 if(!scope.trim()||scope.length>12000||terms.length>4000)throw Error("Enter the agreed quotation scope and review terms");
 if(moneyMinor(c.estimate)<=0n)throw Error("Enter a positive estimated project value before drafting a quotation");
 return {kind:"Quotation",title:"Draft quotation — "+p.title.slice(0,170),author:"",sections:[{heading:"Client and reference",body:c.organization+"\nProject: "+p.title+"\nReference: "+p.id+"\nDate: "+localDay()},{heading:"Proposed scope",body:scope.trim()},{heading:"Proposed amount",body:c.currency+" "+moneyText(moneyMinor(c.estimate))+"\nDraft estimate only. Taxes, expenses and payment terms are not calculated or implied."},{heading:"Terms and review",body:(terms.trim()||"Terms to be agreed.")+"\nNot an invoice, funding confirmation or payment receipt. Review before issuing."}]};
}
export function capturedLeads(snapshots:ResearchSnapshot[]){return snapshots.filter(s=>s.kind==="leads").flatMap(s=>s.rows.map(row=>({row,captured:s.captured})))}
