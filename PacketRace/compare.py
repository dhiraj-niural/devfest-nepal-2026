"""Replay or measure the same three updates with two actual inference pipelines."""
import argparse
import hashlib
import json
from pathlib import Path

import model
from agent import Session, check_board, check_update, deliver
from rules import winner

FILE = model.ROOT / "recordings" / "comparison.json"
TAG = model.MODELS["E2B"]


def measure(image, notes):
    session = Session(TAG)
    return {"model": TAG, "original": [model.run("E2B", wav, image) for wav in notes],
            "optimized": [session.observe(image, wav) for wav in notes]}


def score(data, image, notes):
    expected = ["River", "Hill", "Park"]  # Used only for scoring, never for inference.
    rows = []
    for mode in ("original", "optimized"):
        traces = data[mode]
        if len(traces) != len(expected) or data["model"] != TAG:
            raise ValueError("Expected three E2B notes.")
        routes = None
        guesses, checked = [], []
        calls = tokens = 0
        for trace, wav in zip(traces, notes):
            if (hashlib.sha256(image).hexdigest() != trace["image_hash"]
                    or hashlib.sha256(wav).hexdigest() != trace["audio_hash"]):
                raise ValueError("The inputs changed. Record again.")
            calls += 1  # Voice endpoint returns no token counts.
            for kind in ["board", "quiz", "update"]:
                if kind in trace:
                    calls += 1
                    tokens += trace[kind]["input"] + trace[kind]["output"]
            if "board" in trace:
                routes = check_board(trace["board"]["call"])
            if routes is None:
                raise ValueError("Missing initial board")
            names = [r["name"] for r in routes]
            if mode == "original":
                quiz = trace["quiz"]["call"]["arguments"]
                guesses.append(quiz["fastest"])
                closed = quiz["offline"]
                if not isinstance(closed, list) or any(x not in names for x in closed):
                    closed = None
            else:
                closed = check_update(trace.get("update", {}).get("call", {}), names)
            checked.append("Review" if closed is None else winner(routes, closed, None))
        def row(title, answers):
            return dict(title=title, answers=answers, calls=calls, tokens=tokens,
                        correct=sum(a == b for a, b in zip(answers, expected)))
        if mode == "original":
            rows.append(row("Trust the prediction", guesses))
            rows.append(row("Compute the winner", checked))
        else:
            rows.append(row("Reuse the board and ask only about closures", checked))
    return rows


def simulate(data, status):
    path = []
    def send(name):
        path.append(name)
        return status if len(path) == 1 else "delivered"
    # Note 02 starts with all routes open. Simulate a new failure at send time.
    first, second = data["optimized"][:2]
    routes = check_board(first["board"]["call"])
    names = [r["name"] for r in routes]
    closed = check_update(second.get("update", {}).get("call", {}), names)
    result = deliver(routes, closed, send)
    return {"path": path, "result": result}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--save", type=Path, help="New JSON file for a live comparison")
    args = parser.parse_args()
    image = (model.ASSETS / "board.png").read_bytes()
    notes = [(model.ASSETS / f"note{i}.wav").read_bytes() for i in range(3)]
    if args.live:
        data = measure(image, notes)
        if args.save:
            with args.save.open("x") as f:
                json.dump(data, f, indent=2)
    else:
        data = json.loads(FILE.read_text(encoding="utf-8"))
    print("Live" if args.live else "Replay", TAG, "• three notes, one whiteboard")
    for r in score(data, image, notes):
        print(f"{r['correct']}/3   {r['calls']} calls   {r['tokens']} chat tokens   "
              f"{', '.join(r['answers']):20}   {r['title']}")
    print("First two rows share the same calls. Audio counts as a call only.")
    for status in ["rejected before send", "timeout"]:
        print("Simulation •", status, simulate(data, status))


if __name__ == "__main__":
    main()
