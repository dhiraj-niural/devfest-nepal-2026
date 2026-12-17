"""Fixed-image vision demo. Run with python3 receipt/server.py."""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
OLLAMA = "http://127.0.0.1:%d/api/chat" % int(os.getenv("OLLAMA_PORT", "11434"))
ADDRESS = ("127.0.0.1", 8790)
MODEL = "gemma4:e2b-it-q4_K_M"
COMMAND = "Turn this receipt into an expense draft."
FIELDS = {
    "merchant": {"type": "string"},
    "date": {"type": "string", "description": "YYYY-MM-DD"},
    "currency": {"type": "string", "description": "Three-letter currency code"},
    "total": {"type": "number", "description": "Grand total"},
}


def request_bytes(command=COMMAND):
    image = base64.b64encode((ROOT / "cafe.png").read_bytes()).decode()
    payload = {
        "model": MODEL, "stream": False, "think": False,
        "options": {"temperature": 0, "num_ctx": 2048, "num_predict": 96},
        "messages": [{
            "role": "user", "images": [image],
            "content": command + "\nCall fill_expense once. Copy merchant exactly as printed.",
        }],
        "tools": [{"type": "function", "function": {
            "name": "fill_expense", "description": "Fill an expense draft.",
            "parameters": {"type": "object", "properties": FIELDS, "required": list(FIELDS)},
        }}],
    }
    return json.dumps(payload, sort_keys=True).encode()


def infer(data):
    req = urllib.request.Request(OLLAMA, data, {"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as res:
        result = json.load(res)
    return {
        "request_sha256": hashlib.sha256(data).hexdigest(),
        "ms": round(1000 * (time.perf_counter() - start)),
        "input": result["prompt_eval_count"], "output": result["eval_count"],
        "calls": result["message"].get("tool_calls", []),
    }


def run(mode, command=COMMAND):
    if not isinstance(command, str) or not command.strip() or len(command) > 180:
        raise ValueError("Enter a command up to 180 characters long.")
    data = request_bytes(command)
    if mode == "live":
        result = infer(data)
    elif mode == "replay":
        result = json.loads((ROOT / "replay.json").read_text())
        if result["request_sha256"] != hashlib.sha256(data).hexdigest():
            raise ValueError("Replay does not match this request.")
    else:
        raise ValueError("Unknown mode.")
    calls = result["calls"]
    if len(calls) != 1 or calls[0]["function"]["name"] != "fill_expense":
        raise ValueError("Expected one fill_expense call.")
    args = calls[0]["function"]["arguments"]
    if (set(args) != set(FIELDS)
            or type(args["total"]) not in (int, float)
            or not 0 < args["total"] < 1e9
            or any(not isinstance(args[k], str) or not 0 < len(args[k]) <= 40
                   for k in ("merchant", "date", "currency"))):
        raise ValueError("Invalid expense fields.")
    return dict(result, mode=mode)


class Handler(BaseHTTPRequestHandler):
    def send(self, code, mime, payload):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        files = {"/": ("index.html", "text/html; charset=utf-8"),
                 "/app.js": ("app.js", "text/javascript"),
                 "/style.css": ("style.css", "text/css"),
                 "/niural.png": ("niural.png", "image/png"),
                 "/niural-cover.jpg": ("niural-cover.jpg", "image/jpeg"),
                 "/Inter-Regular.ttf": ("Inter-Regular.ttf", "font/ttf"),
                 "/Inter-SemiBold.ttf": ("Inter-SemiBold.ttf", "font/ttf"),
                 "/cafe.png": ("cafe.png", "image/png")}
        if self.path not in files:
            return self.send_error(404)
        name, mime = files[self.path]
        self.send(200, mime, (ROOT / name).read_bytes())

    def do_POST(self):
        host = "%s:%s" % ADDRESS
        if (self.headers.get("Host") != host
                or self.headers.get("Origin") != "http://" + host
                or self.path not in ("/live", "/replay")):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 2048:
                return self.send_error(400)
            command = json.loads(self.rfile.read(size))["command"]
            result = run(self.path[1:], command)
            self.send(200, "application/json", json.dumps(result).encode())
        except (OSError, KeyError, ValueError, TypeError) as error:
            self.log_error("%s", error)
            self.send(502, "application/json", b'{"error":"Request failed"}')


if __name__ == "__main__":
    print("Open http://%s:%d" % ADDRESS, flush=True)
    ThreadingHTTPServer(ADDRESS, Handler).serve_forever()
