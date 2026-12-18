"""Validate a proposed tool call against the expense form schema."""
import base64
import hashlib
import json
from pathlib import Path
import time
import urllib.request

from SketchArcade.model import HOST, MODELS, client

MODEL = MODELS["E2B"]
ROOT = Path(__file__).resolve().parent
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
    req = urllib.request.Request(HOST + "/api/chat", data, {"Content-Type": "application/json"})
    start = time.perf_counter()
    with client.open(req, timeout=120) as res:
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
        result = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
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
