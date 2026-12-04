import base64, binascii, hmac, os
from pathlib import Path
from starlette.responses import JSONResponse
from starlette.staticfiles import StaticFiles
from main import app as engine

PASSWORD = os.environ.get("NEXORA_HOST_PASSWORD", "")
if len(PASSWORD) < 24:
    raise RuntimeError("Set a random NEXORA_HOST_PASSWORD of at least 24 characters")
os.environ["NEXORA_ENABLE_CLOUD_AI"] = "0"
for key in ("NEXORA_OPENAI_KEY", "NEXORA_GEMINI_KEY", "NEXORA_DEEPSEEK_KEY"):
    os.environ.pop(key, None)
engine.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent / "dist", html=True), name="frontend")

async def app(scope, receive, send):
    if scope["type"] != "http":
        return await engine(scope, receive, send)
    headers = dict(scope["headers"])
    path = scope["path"]
    async def secured_send(message):
        if message["type"] == "http.response.start":
            message["headers"] = list(message.get("headers", [])) + [(b"cache-control", b"no-store"), (b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"no-referrer"), (b"x-frame-options", b"DENY")]
        await send(message)
    async def reply(status, detail, extra=None):
        await JSONResponse({"detail":detail}, status_code=status, headers=extra)(scope, receive, secured_send)
    if path == "/health" and scope["method"] == "GET":
        return await JSONResponse({"status":"ok"})(scope, receive, secured_send)
    try:
        scheme, encoded = headers.get(b"authorization", b"").split(b" ", 1)
        supplied = base64.b64decode(encoded, validate=True)
        valid = scheme.lower() == b"basic" and hmac.compare_digest(supplied, ("owner:"+PASSWORD).encode())
    except (ValueError, binascii.Error):
        valid = False
    if not valid:
        return await reply(401, "Authentication required", {"WWW-Authenticate": 'Basic realm="Nexora private pilot", charset="UTF-8"'})
    if path == "/v1/release" and scope["method"] == "GET":
        stamp = Path(__file__).with_name("build-time.txt")
        return await JSONResponse({"version":"0.2.0-rc.1","commit":os.getenv("RENDER_GIT_COMMIT",os.getenv("NEXORA_BUILD_COMMIT","not reported")),"built_at":stamp.read_text().strip() if stamp.exists() else "not reported"})(scope, receive, secured_send)
    if path.rstrip("/") in ("/v1/ai/cloud/generate", "/v1/ai/local/generate"):
        return await reply(403, "Model execution disabled in free hosted pilot")
    if scope["method"] not in ("GET", "HEAD", "OPTIONS"):
        origin = headers.get(b"origin", b"").decode("latin1")
        host = headers.get(b"host", b"").decode("latin1")
        expected = os.environ.get("RENDER_EXTERNAL_HOSTNAME", host)
        if origin != "https://" + expected and not (os.environ.get("NEXORA_TEST_HTTP") == "1" and origin == "http://" + host):
            return await reply(403, "Same-origin request required")
        chunks = []
        total = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body = message.get("body", b"")
            total += len(body)
            if total > 8 * 1024 * 1024:
                return await reply(413, "Request exceeds 8 MiB")
            chunks.append(body)
            if not message.get("more_body", False):
                break
        sent = False
        original_receive = receive
        async def replay():
            nonlocal sent
            if not sent:
                sent = True
                return {"type":"http.request","body":b"".join(chunks),"more_body":False}
            return await original_receive()
        receive = replay
    await engine(scope, receive, secured_send)
