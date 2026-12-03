"""Explicit opt-in cloud text generation. Keys are read from server environment only."""
import os
import json
import urllib.request
import urllib.error
from pydantic import BaseModel, Field
from typing import Literal
from local_ai import NoRedirect

PROVIDERS={
    "openai":("https://api.openai.com/v1/chat/completions","NEXORA_OPENAI_KEY"),
    "gemini":("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions","NEXORA_GEMINI_KEY"),
    "deepseek":("https://api.deepseek.com/chat/completions","NEXORA_DEEPSEEK_KEY"),
}
class CloudInput(BaseModel):
    provider: Literal["openai","gemini","deepseek"]
    model: str=Field(min_length=1,max_length=120,pattern=r"^[a-zA-Z0-9_.:/-]+$")
    prompt: str=Field(min_length=1,max_length=30000)
    approved: Literal[True]

def configured():
    return {name:bool(os.getenv(key)) for name,(_,key) in PROVIDERS.items()}

def generate_cloud(data: CloudInput):
    if os.getenv("NEXORA_ENABLE_CLOUD_AI")!="1":
        raise PermissionError("Cloud AI disabled")
    url,key=PROVIDERS[data.provider]
    token=os.getenv(key)
    if not token:
        raise PermissionError("Provider key not configured")
    body=json.dumps({"model":data.model,"messages":[{"role":"user","content":data.prompt}],"max_tokens":2048,"stream":False}).encode()
    req=urllib.request.Request(url,data=body,headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"})
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with opener.open(req,timeout=90) as response:
        raw=response.read(1000001)
    if len(raw)>1000000: raise ValueError("Response too large")
    result=json.loads(raw)
    text=result["choices"][0]["message"]["content"]
    if not isinstance(text,str): raise ValueError("Invalid model output")
    return {"text":text,"provider":data.provider,"model":data.model,"usage":result.get("usage"),"finish_reason":result["choices"][0].get("finish_reason")}
