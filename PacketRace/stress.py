"""Probe the language step separately with text. No audio or board extraction here."""
import json
import sys
from agent import closures, check_update, needs_review
from model import MODELS, ROOT

# Each report must specify the current state, not a change relative to some prior note.
NAMES = ["River", "Hill", "Park"]
CASES = [
    ("Only Park is available.", ["River", "Hill"]),
    ("Every path is down.", NAMES),
    ("Hill and Park are open. River is down.", ["River"]),
    ("Hill is down. Sorry, I meant Park. Hill is open.", ["Park"]),
    ("All routes except River are closed.", ["Park", "Hill"]),
    ("River is open. Hill and Park are offline.", ["Hill", "Park"]),
    ("No routes are closed.", []),
    ("Hill isn't down anymore. Everything is open.", []),
    ("Sky is offline.", None),
    ("Hill might be down. We don't know yet.", None),
    ("Can you check if Hill is offline?", None),
    ("The meeting starts at three.", None),
    ("It was closed yesterday.", None),
    ("River is taking twenty milliseconds now.", None),
    ("I can't hear which route went down.", None),
    ("Close whichever one is slowest.", None)
]


def probe():
    results = []
    for words, expected in CASES:
        try:
            trace = closures(MODELS["E2B"], NAMES, words)
        except ValueError as error:
            trace = {"error": str(error)}
        results.append(dict(words=words, **trace))
    return results


def scores(results, guard=False):
    if [r["words"] for r in results] != [words for words, _ in CASES]:
        raise ValueError("Check the text probes")
    for result, (words, expected) in zip(results, CASES):
        got = check_update(result.get("call", {}), NAMES)
        if guard and needs_review(words):
            got = None
        ok = (got == expected if None in (got, expected) else set(got) == set(expected))
        yield dict(words=words, expected=expected, got=got, ok=ok)


if __name__ == "__main__":
    if "--live" in sys.argv:
        print(json.dumps(probe(), indent=2))
    else:
        results = json.loads((ROOT / "recordings/stress.json").read_text(encoding="utf-8"))
        for r in scores(results, "--guard" in sys.argv):
            print("PASS" if r["ok"] else "FAIL", r["words"], "→", r["got"], "expected", r["expected"])
