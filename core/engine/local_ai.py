"""Optional local Ollama adapter. No cloud fallback, model download or tool execution."""
import json
import urllib.request
from pydantic import BaseModel, Field

class LocalAIInput(BaseModel):
    model: str = Field(min_length=1,max_length=120,pattern=r"^[a-zA-Z0-9_.:/-]+$")
    prompt: str = Field(min_length=1,max_length=60000)

def generate_local(request: LocalAIInput):
    body=json.dumps({"model":request.model,"prompt":request.prompt,"stream":False,"options":{"num_predict":2048}}).encode()
    req=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=body,headers={"Content-Type":"application/json"})
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req,timeout=120) as response:
        raw=response.read(1000001)
    if len(raw)>1000000:
        raise ValueError("Model response exceeds limit")
    result=json.loads(raw)
    if not isinstance(result.get("response"),str):
        raise ValueError("Invalid model response")
    return {"text":result["response"],"provider":"local-ollama","model":request.model,"done":result.get("done") is True}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
