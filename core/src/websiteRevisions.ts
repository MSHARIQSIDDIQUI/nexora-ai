export type Snapshot={id:string;created:string;note:string;data:Record<string,string>};
const KEY="nexora-website-revisions-v1";
export function readRevisions():Snapshot[]{
 try{const a=JSON.parse(localStorage.getItem(KEY)||"[]");return Array.isArray(a)?a.filter(x=>x&&typeof x.id==="string"&&typeof x.note==="string"&&typeof x.created==="string"&&x.data&&["business","title","description","contact","services","preset","hero","nav","layout"].every(k=>typeof x.data[k]==="string")).slice(0,30):[]}catch{return []}
}
export function saveRevision(data:Record<string,string>,note:string):Snapshot[]{
 const next=[{id:crypto.randomUUID(),created:new Date().toISOString(),note:note.trim().slice(0,500)||"Website revision",data},...readRevisions()].slice(0,30);
 localStorage.setItem(KEY,JSON.stringify(next));return next
}
export function removeRevision(id:string):Snapshot[]{const next=readRevisions().filter(x=>x.id!==id);localStorage.setItem(KEY,JSON.stringify(next));return next}
