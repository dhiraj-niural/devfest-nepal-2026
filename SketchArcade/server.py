"""Run from the repository root with python3 -m SketchArcade.server."""
import base64
import hashlib
import io
import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .model import ASSETS, MODELS
from . import drawing
from .engine import ROOT, SAMPLES, contract, infer, result

ADDRESS = ("127.0.0.1", 8792)
HOST = "%s:%s" % ADDRESS
busy = threading.Lock()


def encoded(data):
    return base64.b64encode(data).decode("ascii")


def validate_cast(cast, prompt, audio=b""):
    trace = cast["plan"]["trace"]
    if (trace["audio_hash"] != hashlib.sha256(audio).hexdigest()
            or trace["model"] != MODELS["E2B"] or trace["prompt"] != prompt
            or drawing.cast_result(trace) != cast["plan"]):
        raise ValueError("Cast example differs from recorded response")
    for k, name in cast["plan"]["names"].items():
        output = cast[k]["trace"]
        svg = output["response"]["choices"][0]["message"]["content"]
        if (drawing.paths(svg) != cast[k]["paths"] or output["prompt"] != drawing.DRAW + name
                or output["model"] != MODELS["E2B"]):
            raise ValueError("Cast drawing mismatch")


def cast_demo():
    cast = json.loads((SAMPLES / "cast.json").read_text(encoding="utf-8"))
    audio = (SAMPLES / "cast.wav").read_bytes()
    validate_cast(cast, drawing.IDEA, audio)
    return dict(**cast, wav=encoded(audio))


def saved_games():
    directory = SAMPLES / "showcase"
    games = []
    for key, title in [("warmup", "Direct rules"), ("riddle", "The riddle"),
                       ("switch", "Reverse the roles"), ("nepali", "Switch to Nepali"),
                       ("robot", "The surprise"), ("smile", "A familiar face"),
                       ("cat", "Cat and clock")]:
        game = json.loads((directory / f"{key}.json").read_text(encoding="utf-8"))
        validate_cast(game, drawing.IDEA + "\nIdea: " + game["idea"])
        png = (directory / f"{key}.png").read_bytes()
        read = game["read"]
        if (read["model"] != MODELS["E2B"] or read["image_hash"] != hashlib.sha256(png).hexdigest()
                or read["audio_hash"] != hashlib.sha256(b"").hexdigest()
                or read["prompt"] != "Name the three drawings from left to right. Give just three short names separated by commas."):
            raise ValueError("Unexpected input to the recorded picture check")
        games.append(dict(**game, label=title, png=encoded(png)))
    return games


def bundle(live=False):
    sheet = (SAMPLES / "012.png").read_bytes()
    records = json.loads((SAMPLES / "runs.json").read_text(encoding="utf-8"))
    notes = []
    for number in [5, 1, 4, 3]:
        wav = (SAMPLES / f"{number}.wav").read_bytes()
        trace = records["stage"][f"012-{number}"]
        if (trace["image_hash"] != hashlib.sha256(sheet).hexdigest()
                or trace["audio_hash"] != hashlib.sha256(wav).hexdigest()
                or trace["prompt"] != contract()[0] or trace["model"] != MODELS["E2B"]):
            raise ValueError("Recording does not match the input")
        notes.append(dict(wav=encoded(wav), **result(trace)))
    demo = json.loads((SAMPLES / "drawing.json").read_text(encoding="utf-8"))
    for k in "ABC":
        svg = demo[k]["trace"]["response"]["choices"][0]["message"]["content"]
        if drawing.paths(svg) != demo[k]["paths"]:
            raise ValueError("Recorded strokes do not match the model output")
    for name, trace in [("draw.wav", demo["plan"]["trace"]), ("game.wav", demo["play"]["trace"])]:
        wav = (SAMPLES / name).read_bytes()
        if trace["audio_hash"] != hashlib.sha256(wav).hexdigest():
            raise ValueError("Drawing demo audio mismatch")
        demo[name] = encoded(wav)
    png = (SAMPLES / "drawing.png").read_bytes()
    if demo["play"]["trace"]["image_hash"] != hashlib.sha256(png).hexdigest():
        raise ValueError("Drawing sheet mismatch")
    demo["sheet"] = encoded(png)
    demo["play"] = result(demo["play"]["trace"])
    data = dict(live=live, notes=notes, sheet=encoded(sheet), tool=contract()[1], demo=demo,
                cast=cast_demo(), games=saved_games(),
                prompts=dict(idea=drawing.IDEA, exact=drawing.PLAN, pen=drawing.DRAW))
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for name in ["style.css", "ink.js", "game.js", "pen.js", "app.js", "studio.js", "examples.js"]:
        html = html.replace("{{" + name + "}}", (ROOT / name).read_text(encoding="utf-8"))
    for name in ["niural.png", "Inter-Regular.ttf", "Inter-SemiBold.ttf"]:
        html = html.replace("{{" + name + "}}", encoded((ASSETS / name).read_bytes()))
    return html.replace("{{data}}", json.dumps(data).replace("<", r"\u003c")).encode()


def voice(obj):
    wav = base64.b64decode(obj["wav"], validate=True)
    with wave.open(io.BytesIO(wav)) as audio:
        if (audio.getparams()[:3] != (1, 2, 16000) or not 5000 <= audio.getnframes() <= 192000
                or len(audio.readframes(192000)) != audio.getnframes() * 2 or len(wav) > 400000):
            raise ValueError("Expected up to 12 seconds of mono 16 kHz PCM.")
    return wav


def inputs(body):
    obj = json.loads(body)
    wav = voice(obj)
    png = base64.b64decode(obj["png"], validate=True)
    if (not png.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\x03\xc0\0\0\x01\x7c")
            or len(png) > 900000):
        raise ValueError("Expected a 960 by 380 sketch sheet.")
    return wav, png


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; connect-src 'self'; font-src data:; img-src data:; "
                         "media-src data:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != HOST or self.path != "/":
            return self.send_error(404)
        self.send(200, bundle(True), "text/html; charset=utf-8")

    def do_POST(self):
        if self.headers.get("Host") != HOST or self.headers.get("Origin") != "http://" + HOST:
            return self.send_error(403)
        if self.path not in ("/play", "/draw", "/plan", "/invent") or self.headers.get_content_type() != "application/json":
            return self.send_error(404)
        if not busy.acquire(False):
            return self.send(409, b'{"error":"The local model is already busy."}')
        try:
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1800000:
                    raise ValueError()
                body = self.rfile.read(size)
                if self.path == "/play":
                    action, args = infer, inputs(body)
                elif self.path == "/invent":
                    obj = json.loads(body)
                    if not isinstance(obj, dict) or set(obj) not in ({"text"}, {"wav"}):
                        raise ValueError()
                    action = drawing.invent
                    args = ("", voice(obj)) if "wav" in obj else (obj["text"], b"")
                elif self.path == "/plan":
                    action, args = drawing.plan, (voice(json.loads(body)),)
                else:
                    action, args = drawing.draw, (json.loads(body)["name"],)
            except (ValueError, TypeError, KeyError, wave.Error, EOFError):
                return self.send(400, b'{"error":"Invalid drawing sheet or voice note."}')
            try:
                reply = action(*args)
                if self.path == "/play":
                    reply = result(reply)
            except (OSError, ValueError):
                return self.send(503, b'{"error":"Check local Ollama and Gemma 4 E2B, or select Replay."}')
            self.send(200, json.dumps(reply).encode())
        finally:
            busy.release()


if __name__ == "__main__":
    import sys
    if "--offline" in sys.argv:
        (ROOT / "Sketch Arcade.html").write_bytes(bundle())
    else:
        print("Open http://" + HOST, flush=True)
        ThreadingHTTPServer(ADDRESS, Handler).serve_forever()
