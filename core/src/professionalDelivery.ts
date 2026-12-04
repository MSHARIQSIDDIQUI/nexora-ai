import {canReview,catalog,isExternal,safeExternalName,type Project} from "./professionalModel";

/** Stored ZIP, bounded to the supported project size. No external service. */
export async function deliveryZip(p:Project):Promise<Blob>{
 if(!p.reviewed||!canReview(p))throw Error("Complete verification and final review before packaging");
 const entries:{name:string;bytes:Uint8Array}[]=[];
 for(let i=0;i<p.jobs.length;i++){
  const j=p.jobs[i],o=j.output!;
  const bytes=new Uint8Array(await o.blob.arrayBuffer());
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes.buffer)),v=>v.toString(16).padStart(2,"0")).join("");
  if(hash!==o.inspection!.sha256)throw Error("File changed after verification: "+j.id);
  entries.push({name:String(i+1).padStart(2,"0")+"-"+(isExternal(j.kind)?safeExternalName(o.filename,catalog[j.kind].ext):catalog[j.kind].label.toLowerCase().replace(/[^a-z0-9]+/g,"-")+"."+catalog[j.kind].ext),bytes});
 }
 const manifest={format:"nexora-client-delivery-v1",files:entries.map((e,i)=>({name:e.name,bytes:e.bytes.length,sha256:p.jobs[i].output!.inspection!.sha256})),note:"Files reviewed by the project operator. This manifest does not certify independent testing."};
 entries.push({name:"delivery-manifest.json",bytes:new TextEncoder().encode(JSON.stringify(manifest,null,2))});
 const parts:ArrayBuffer[]=[],central:ArrayBuffer[]=[];
 const crcTable=Uint32Array.from({length:256},(_,i)=>{let c=i;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0);return c>>>0});
 const crc=(b:Uint8Array)=>{let c=0xffffffff;for(const v of b)c=(c>>>8)^crcTable[(c^v)&255];return (c^0xffffffff)>>>0};
 let offset=0,centralSize=0;
 const header=(size:number)=>{const buffer=new ArrayBuffer(size);return {buffer,d:new DataView(buffer)}};
 for(const e of entries){
  const name=new TextEncoder().encode(e.name),n=e.bytes.length,checksum=crc(e.bytes);
  const l=header(30);l.d.setUint32(0,0x04034b50,true);l.d.setUint16(4,20,true);l.d.setUint16(6,0x800,true);l.d.setUint16(12,33,true);l.d.setUint32(14,checksum,true);l.d.setUint32(18,n,true);l.d.setUint32(22,n,true);l.d.setUint16(26,name.length,true);
  const c=header(46);c.d.setUint32(0,0x02014b50,true);c.d.setUint16(4,20,true);c.d.setUint16(6,20,true);c.d.setUint16(8,0x800,true);c.d.setUint16(14,33,true);c.d.setUint32(16,checksum,true);c.d.setUint32(20,n,true);c.d.setUint32(24,n,true);c.d.setUint16(28,name.length,true);c.d.setUint32(42,offset,true);
  parts.push(l.buffer,new Uint8Array(name).buffer,new Uint8Array(e.bytes).buffer);
  central.push(c.buffer,new Uint8Array(name).buffer);
  offset+=30+name.length+n;centralSize+=46+name.length;
  if(offset>45_000_000)throw Error("Delivery package exceeds 45 MB");
 }
 const end=header(22);end.d.setUint32(0,0x06054b50,true);end.d.setUint16(8,entries.length,true);end.d.setUint16(10,entries.length,true);end.d.setUint32(12,centralSize,true);end.d.setUint32(16,offset,true);
 return new Blob([...parts,...central,end.buffer],{type:"application/zip"});
}
