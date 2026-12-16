"""Measure the same harness on installed local Gemma models. Never pull weights."""
import argparse
import json
from statistics import median
from urllib.error import URLError
from urllib.request import urlopen

from demo import STAGES
from lab import API, CASES, MODEL, run

LARGER = "gemma4:e4b-it-q4_K_M"


def measure(model, repeats):
    for stage, flags in STAGES.items():
        for trial in range(1, repeats + 1):
            for i in range(len(CASES)):
                r = run(i, model=model, **flags)
                calls = r["calls"]
                yield dict(model=model, stage=stage, trial=trial, task=i+1,
                           expected=r["expected"], agenda=r["agenda"], passed=r["success"],
                           choices=[json.loads(c["raw"])["save"] for c in calls],
                           inputs=sum(c["inputs"] for c in calls),
                           outputs=sum(c["outputs"] for c in calls),
                           seconds=r["seconds"], attempts=r["attempts"])


def summary(rows):
    passed = sum(r["passed"] for r in rows)
    tokens = sum(r["inputs"] + r["outputs"] for r in rows)
    per_goal = f"{tokens / passed:.1f}" if passed else "n/a"
    return (f"{rows[0]['stage']:<10} {passed:2}/{len(rows):<3} {tokens:7} {per_goal:>12} "
            f"{median(r['seconds'] for r in rows):9.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--both", action="store_true", help="also run " + LARGER)
    parser.add_argument("--repeat", type=int, choices=range(1, 11), default=3)
    parser.add_argument("--jsonl", action="store_true", help="one JSON object per trial and case")
    args = parser.parse_args()
    models = [MODEL, LARGER] if args.both else [MODEL]
    with urlopen(API.rsplit("/", 1)[0] + "/tags", timeout=10) as response:
        installed = {m["name"]: m["digest"] for m in json.load(response)["models"]}
    for model in models:
        if model not in installed:
            raise SystemExit(f"Missing local model {model}. Check ollama list or run demo.py compare --replay.")
    for model in models:
        # Exclude a single warm-up booking per model from all reported totals.
        run(0, model=model)
        if not args.jsonl:
            print(f"\n{model}  LIVE  first save lost  ({args.repeat} x {len(CASES)} tasks)")
            print("Stage       Hits   Tokens  Tokens/hit  Median s", flush=True)
        rows = []
        for row in measure(model, args.repeat):
            if args.jsonl:
                print(json.dumps(dict(row, digest=installed[model])), flush=True)
            else:
                rows.append(row)
                if len(rows) == args.repeat * len(CASES):
                    print(summary(rows), flush=True)
                    rows.clear()


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        raise SystemExit(str(exc))
    except (URLError, TimeoutError) as exc:
        raise SystemExit(f"Ollama at {API} failed ({exc}). Check ollama serve and OLLAMA_PORT.")
