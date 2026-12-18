"""Build the standalone site or serve it with live local inference."""

import argparse
import base64
import io
import json
from http.server import ThreadingHTTPServer
from pathlib import Path

from PacketRace.audit import score as audit
from PacketRace.audit import collect
from SketchArcade import model, server as sketch

from . import booking as lab
from .receipt import model as receipt

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "docs" / "index.html"
ADDRESS = ("127.0.0.1", 8793)
HOST = "%s:%s" % ADDRESS
URL = "http://" + HOST


def encode(data, kind):
    return "data:" + kind + ";base64," + base64.b64encode(data).decode()


def art(name, kind="image/png"):
    return encode((model.ASSETS / name).read_bytes(), kind)


def board(path):
    # Only the optional rebuild needs Pillow. Inference uses the original PNG.
    from PIL import Image
    with Image.open(path) as raw:
        image = raw.convert("RGB")
    image.thumbnail((1200, 880))
    buf = io.BytesIO()
    image.save(buf, "JPEG", quality=93)
    return encode(buf.getvalue(), "image/jpeg")


def packed(value):
    # Prevent a recorded prompt, HTML fragment or response ending the script.
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")


def booking(n, stage, mode):
    run = lab.run(n, mode=mode, fault="once", **lab.STAGES[stage])
    return {
        "pick": json.loads(run["calls"][0]["raw"])["save"],
        "agenda": run["agenda"],
        "attempts": run["attempts"],
        "correct": run["success"],
        "calls": len(run["calls"]),
        "tokens": run["tokens"],
    }


def result(trial):
    raw_status, raw = audit.inspect(trial, None)
    checked_status, checked = audit.inspect(trial, audit.winner)
    return dict(raw=raw, checked=checked, ms=round(trial["ms"]),
                correct=raw_status == "ok", fixed=checked_status == "ok")


def evidence():
    """Group the five sampled attempts for each map and note, excluding controls."""
    rows = {}
    for size in ("E2B", "E4B"):
        traces = audit.load(size)
        for arm in collect.ARMS:
            batch = [t for t in traces if t["arm"] == arm and t["rep"]]
            groups = [
                [result(t) for t in batch if t["board"] == b and t["note"] == n]
                for b in range(len(collect.BOARDS))
                for n in range(len(audit.NOTES))
            ]
            rows[size + "-" + arm] = dict(groups=groups, raw=audit.stats(batch, None),
                                          checked=audit.stats(batch, audit.winner))
    return rows


def receipt_app():
    folder = ROOT / "receipt"
    css = (folder / "style.css").read_text(encoding="utf-8")
    for font in ("Inter-Regular.ttf", "Inter-SemiBold.ttf"):
        css = css.replace("/" + font, art(font, "font/ttf"))
    cover = encode((folder / "niural-cover.jpg").read_bytes(), "image/jpeg")
    css = css.replace("/niural-cover.jpg", cover)
    html = (folder / "index.html").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="/style.css">',
                        "<style>" + css + "details{display:none}</style>")
    html = html.replace("/cafe.png", encode((folder / "cafe.png").read_bytes(), "image/png"))
    html = html.replace("/niural.png", art("niural.png"))
    js = "const LIVE=__LIVE__,RECORD=" + packed(receipt.run("replay")) + ";"
    js += (folder / "app.js").read_text(encoding="utf-8")
    return html.replace('<script src="/app.js"></script>', "<script>" + js + "</script>")


def bundle():
    data = dict(
        rows=evidence(),
        boards=[board(p) for p in collect.BOARDS],
        maps=audit.MAPS, notes=audit.NOTES, keys=audit.KEY,
        clips=[encode((collect.IN / f"{n}.wav").read_bytes(), "audio/wav")
               for n in range(len(audit.NOTES))],
        bookings=[{stage: booking(i, stage, "replay") for stage in lab.STAGES}
                  for i in range(len(lab.CASES))],
        sessions=lab.SESSIONS, tasks=lab.CASES, receipt=receipt_app(),
        sketch=sketch.bundle(True).decode(),
    )
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    page = page.replace("/*CSS*/", (ROOT / "stage.css").read_text(encoding="utf-8"))
    page = page.replace("/*JS*/", (ROOT / "show.js").read_text(encoding="utf-8"))
    replacements = dict(
        LOGO=art("niural.png"),
        COVER=encode((ROOT / "receipt" / "niural-cover.jpg").read_bytes(), "image/jpeg"),
        REGULAR=art("Inter-Regular.ttf", "font/ttf"),
        BOLD=art("Inter-SemiBold.ttf", "font/ttf"),
        DATA=packed(data),
    )
    for key, value in replacements.items():
        page = page.replace("{{" + key + "}}", value)
    return permissions(page, local=False)


def permissions(html, *, local):
    """Only the loopback server permits same-origin requests and microphone use."""
    policies = [
        ("connect-src 'self';", "connect-src 'none';"),
        ('allow="microphone"', 'allow="microphone &#39;none&#39;"'),
    ]
    for live, recorded in policies:
        source, target = (recorded, live) if local else (live, recorded)
        if html.count(source) != 1:
            raise ValueError("Check site template for " + source)
        html = html.replace(source, target)
    return html.encode()


def available():
    try:
        with model.client.open(model.HOST + "/api/tags", timeout=2) as response:
            return any(item["name"] == lab.MODEL for item in json.load(response)["models"])
    except (OSError, KeyError, TypeError, ValueError):
        return False


def live_request(path, payload):
    if path == "/receipt":
        return receipt.run("live", payload["command"])
    n = payload["n"]
    if type(n) is not int:
        raise ValueError("Expected an integer case number")
    if path == "/book" and n in range(len(lab.CASES)):
        return booking(n, payload["step"], "live")
    if path == "/race" and n in range(len(collect.BOARDS) * len(audit.NOTES)):
        attempt = payload["attempt"]
        if type(attempt) is int and attempt in range(1, 6):
            board_index, note = divmod(n, len(audit.NOTES))
            trial = collect.one("E2B", board_index, note, "together", attempt)
            if "error" not in trial:
                return result(trial)
    raise ValueError("Unknown demo case or failed request")


class Show(sketch.Handler):
    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self.send_error(403)
        if self.path == "/status":
            return self.send(200, packed(dict(show="DevFest", live=available())).encode())
        if self.path != "/":
            return self.send_error(404)
        content = permissions(OUT.read_text(encoding="utf-8"), local=True)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        if self.headers.get("Host") != HOST or self.headers.get("Origin") != URL:
            return self.send_error(403)
        if self.path in ("/play", "/plan", "/draw", "/invent"):
            return super().do_POST()
        if self.path not in ("/race", "/book", "/receipt"):
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        if not sketch.busy.acquire(False):
            return self.send(409, b'{"error":"The local model is busy."}')
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 2048:
                return self.send_error(400)
            answer = live_request(self.path, json.loads(self.rfile.read(size)))
            self.send(200, packed(answer).encode())
        except (OSError, RuntimeError, KeyError, TypeError, ValueError, IndexError):
            self.send(422, b'{"error":"Live request unavailable. Use the saved example."}')
        finally:
            sketch.busy.release()


def serve():
    # The sketch handler checks the local origin too.
    sketch.HOST = HOST
    with ThreadingHTTPServer(ADDRESS, Show) as server:
        print("Open " + URL + "/ in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="Start the local server")
    args = parser.parse_args()
    if args.serve:
        serve()
    else:
        OUT.write_bytes(bundle())
        print("Built", OUT)
