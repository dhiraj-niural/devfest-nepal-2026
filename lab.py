"""DevFest Nepal • standard library only. Every agenda lives for one run."""
import hashlib
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
MODEL = "gemma4:e2b-it-q4_K_M"
API = "http://127.0.0.1:" + str(int(os.getenv("OLLAMA_PORT", "11434"))) + "/api/chat"
RECORDS = ROOT / "replay.json"
SESSIONS = [
    ("A1", "09:00", "Building a cloud chatbot", "talk"),
    ("B2", "10:00", "Running agents offline", "lab"),
    ("C3", "11:00", "Designing accessible forms", "lab"),
    ("D4", "12:00", "Offline agents on phones", "talk"),
    ("E5", "13:00", "Debugging slow SQL queries", "lab"),
    ("F6", "14:00", "Running agents offline", "lab"),
    ("G7", "15:00", "SQL performance in production", "talk"),
    ("H8", "16:00", "Accessible forms for everyone", "talk"),
]
# Expected IDs are for grading only. The agent never sees this key.
CASES = [
    ("Save the afternoon lab on offline agents.", "F6"),
    ("Save the hands-on session about speeding up database queries.", "E5"),
    ("Save the morning workshop about accessible forms.", "C3"),
]

STAGES = {
    "baseline": {},
    "verify": dict(verify=True),
    "trim": dict(verify=True, compact=True),
    "reuse": dict(verify=True, compact=True, reuse=True),
    "limit": dict(verify=True, compact=True, reuse=True, restrict=True),
}


def observe(compact):
    lines = []
    for code, hour, title, kind in SESSIONS:
        row = f"{code} | {hour} | {kind} | {title}"
        if not compact:
            row = (f'<article class="session-card"><header>DevFest • Demo schedule</header>'
                   f'<h2>{row}</h2><p>Islington College, Kathmandu. Bring your laptop '
                   'and charger. Check the information desk for room updates.</p>'
                   f'<button aria-label="Save session {code}">Save</button>'
                   '<footer>Code of conduct · Venue · Sponsors · Share</footer></article>')
        lines.append(row)
    return "\n".join(lines)


def eligible(task):
    # This small schedule uses "lab" for both workshops and hands-on sessions.
    return [code for code, hour, _title, kind in SESSIONS
            if kind == "lab"
            and ("morning" not in task or hour < "12:00")
            and ("afternoon" not in task or hour >= "12:00")]


def choose(prompt, mode, allowed, model=MODEL):
    body = dict(model=model, stream=False, think=False,
                messages=[dict(role="user", content=prompt)],
                options=dict(temperature=0, seed=42, num_ctx=2048, num_predict=32),
                format=dict(type="object", properties={"save": dict(
                    type="string", enum=allowed)}, required=["save"]))
    data = json.dumps(body, sort_keys=True).encode()
    key = hashlib.sha256(data).hexdigest()
    if mode == "replay":
        records = json.loads(RECORDS.read_text(encoding="utf-8"))
        if key not in records:
            raise ValueError("No recording for this input. Use live mode.")
        return records[key]
    start = time.monotonic()
    try:
        with urlopen(Request(API, data, {"Content-Type": "application/json"}), timeout=180) as r:
            result = json.load(r)
    except HTTPError as exc:
        detail = exc.read(512).decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama rejected {model} ({exc.code}): {detail}. "
                           "Check ollama list or use Replay.") from None
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Cannot reach Ollama at {API} ({exc}). "
                           "Check ollama serve and OLLAMA_PORT or use Replay.") from None
    item = dict(raw=result["message"]["content"], inputs=result["prompt_eval_count"],
                outputs=result["eval_count"], seconds=round(time.monotonic()-start, 3))
    if mode == "record":
        records = json.loads(RECORDS.read_text(encoding="utf-8")) if RECORDS.exists() else {}
        records[key] = item
        RECORDS.write_text(json.dumps(records, indent=2) + "\n")
    return item


def run(case=0, compact=False, verify=False, reuse=False, mode="live", fault="once", restrict=False, *, model=MODEL):
    task, expected = CASES[case]
    allowed = eligible(task) if restrict else [s[0] for s in SESSIONS]
    prompt = task + "\nChoose one session ID to save. Return JSON with key save.\n" + observe(compact)
    calls, trace, agenda = [], [], set()
    if restrict:
        trace.append("Eligible IDs → " + ", ".join(allowed))
    selected = None
    for attempt in range(2):
        # Reuse only within this run, while the task and schedule are unchanged.
        if not reuse or selected is None:
            reply = choose(prompt, mode, allowed, model)
            calls.append(reply)
            selected = json.loads(reply["raw"])["save"]
            if selected not in allowed:
                raise ValueError("Unknown session ID")
            trace.append("Gemma → " + reply["raw"])
        else:
            trace.append("Reused decision → " + selected)
        # Simulated tool. An acknowledgement can arrive before persistence.
        if fault == "none" or (fault == "once" and attempt > 0):
            agenda.add(selected)
        trace.append(f"save({selected}) → accepted")
        if not verify:
            trace.append("Stopped on acknowledgement")
            break
        trace.append("read_agenda() → " + (", ".join(sorted(agenda)) or "empty"))
        if selected in agenda:
            break
    return dict(task=task, prompt=prompt, trace=trace, calls=calls, agenda=sorted(agenda),
                expected=expected, success=agenda == {expected}, attempts=attempt+1,
                tools=(attempt+1)*(1+int(verify)),
                tokens=sum(c["inputs"]+c["outputs"] for c in calls),
                seconds=round(sum(c["seconds"] for c in calls), 3))


class Handler(BaseHTTPRequestHandler):
    def send_data(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + ("; charset=utf-8" if mime.startswith("text/") else ""))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        assets = {
            "/receipt/Inter-Regular.ttf": "font/ttf",
            "/receipt/Inter-SemiBold.ttf": "font/ttf",
            "/receipt/niural.png": "image/png",
        }
        if self.path in assets:
            return self.send_data((ROOT / self.path[1:]).read_bytes(), assets[self.path])
        if self.path == "/":
            html = (ROOT / "index.html").read_text(encoding="utf-8")
        elif self.path == "/progress":
            html = (ROOT / "progress.html").read_text(encoding="utf-8")
            html = html.replace("/*STAGES*/", json.dumps(STAGES))
            html = html.replace("/*SESSIONS*/", json.dumps(SESSIONS))
        else:
            return self.send_error(404)
        html = html.replace("/*TASKS*/", json.dumps([c[0] for c in CASES]))
        self.send_data(html.encode(), "text/html")

    def do_POST(self):
        if (self.path != "/run" or self.headers.get("Content-Type") != "application/json"
                or self.headers.get("Host") != "127.0.0.1:8787"
                or self.headers.get("Origin") != "http://127.0.0.1:8787"):
            return self.send_error(403)
        try:
            args = json.loads(self.rfile.read(min(1024, int(self.headers["Content-Length"]))))
            if set(args) - {"case", "compact", "verify", "reuse", "restrict", "mode", "fault"}:
                raise ValueError("Unexpected lab option")
            if args["mode"] not in ("live", "replay"):
                raise ValueError("Invalid mode")
            self.send_data(json.dumps(run(**args)).encode(), "application/json")
        except Exception as exc:
            self.send_data(str(exc).encode(), "text/plain", 400)


if __name__ == "__main__":
    if "--record" in sys.argv:
        for i in range(len(CASES)):
            for short in (False, True):
                r = run(i, short, True, True, "record", restrict="--restricted" in sys.argv)
                print(i, short, r["success"], r["calls"], flush=True)
    else:
        print("Open http://127.0.0.1:8787", flush=True)
        HTTPServer(("127.0.0.1", 8787), Handler).serve_forever()
