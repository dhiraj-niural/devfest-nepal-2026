"""Local Gemma client for Sketch Arcade. No external service or API key."""
import base64
import hashlib
import json
import os
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
MODELS = {"E2B": "gemma4:e2b-it-q4_K_M"}
HOST = "http://127.0.0.1:%d" % int(os.getenv("OLLAMA_PORT", "11434"))
# Even with system proxies enabled, keep the inputs on the loopback interface.
client = urllib.request.build_opener(urllib.request.ProxyHandler(), urllib.request.HTTPHandler())


def post(path, data, mime):
    req = urllib.request.Request(HOST + path, data, {"Content-Type": mime})
    with client.open(req, timeout=150) as response:
        return json.load(response)


def multimodal(size, wav, png, prompt, tool=None, *, max_tokens=450):
    """Send raw image and audio in one user message. Keep the original reply for replay."""
    content = []
    if png:
        url = "data:image/png;base64," + base64.b64encode(png).decode()
        content.append({"type":"image_url", "image_url":{"url":url}})
    if wav:
        content.append({"type":"input_audio","input_audio":{
            "format":"wav","data":base64.b64encode(wav).decode()}})
    content.append({"type":"text","text":prompt})
    body = dict(model=MODELS[size], messages=[dict(role="user",content=content)],
                temperature=0, seed=42, max_tokens=max_tokens, reasoning_effort="none", stream=False)
    if tool:
        body["tools"] = [tool]
    start = time.perf_counter()
    response = post("/v1/chat/completions",json.dumps(body).encode(),"application/json")
    return dict(model=body["model"], audio_hash=hashlib.sha256(wav).hexdigest(),
                image_hash=hashlib.sha256(png).hexdigest(), prompt=prompt,
                ms=round((time.perf_counter()-start)*1000), response=response)


def function(name, description, fields):
    schema = {"type": "object", "properties": fields, "required": list(fields)}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": schema}}
