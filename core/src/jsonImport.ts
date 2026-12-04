/** Normalize only an enclosing Markdown fence and escaped JSON delimiters outside strings. */
export function repairJson(raw: string, max=2000000) {
  if(raw.length>max) throw Error(`JSON exceeds ${max.toLocaleString()} characters; copy the complete response within the limit.`);
  let text=raw.trim();
  const fence=text.match(/^```(?:json)?[ \t]*\r?\n([\s\S]*?)\r?\n```$/i);
  if(fence) text=fence[1].trim();
  try { JSON.parse(text); return text; } catch {}
  let out="", quoted=false;
  for(let i=0;i<text.length;i++){
    const c=text[i];
    if(quoted){
      out+=c;
      if(c==="\\" && i+1<text.length) out+=text[++i];
      else if(c==='"') quoted=false;
    }else if(c==="\\" && /[\[\]{}]/.test(text[i+1]||"")){
      out+=text[++i];
    }else{
      out+=c;
      if(c==='"') quoted=true;
    }
  }
  try {JSON.parse(out);return out;}
  catch(e){
    const detail=e instanceof Error?e.message:String(e);
    const pos=detail.match(/position\s+(\d+)/i);
    const offset=pos?Number(pos[1]):-1;
    const before=offset>=0?out.slice(0,offset):"";
    const where=offset>=0?` (line ${before.split("\n").length}, column ${offset-before.lastIndexOf("\n")})`:"";
    throw Error(`Invalid JSON${where}: ${detail}. Copy the entire response, without surrounding prose. No missing content is invented.`);
  }
}
export function parseImportedJson(raw: string, max=2000000): any { return JSON.parse(repairJson(raw,max)); }
