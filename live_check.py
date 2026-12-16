"""Exercise all 144 combinations with real inference. Run separately from offline tests."""
import argparse
import json
from collections import Counter
from itertools import product

from benchmark import LARGER
from lab import CASES, MODEL, run


def check(model):
    counts = Counter()
    rows = product(range(len(CASES)), (False, True), (False, True),
                   (False, True), (False, True), ("none", "once", "always"))
    for i, compact, verify, reuse, restrict, fault in rows:
        result = run(i, compact, verify, reuse, "live", fault, restrict, model=model)
        retry = verify and fault != "none"
        persisted = fault == "none" or (verify and fault == "once")
        selected = json.loads(result["calls"][-1]["raw"])["save"]
        agenda = [selected] if persisted else []
        correct = agenda == [CASES[i][1]]
        if (len(result["calls"]) != 1 + int(retry and not reuse)
                or result["attempts"] != 1 + retry
                or result["tools"] != (1 + retry) * (1 + verify)
                or result["agenda"] != agenda or result["success"] != correct):
            raise AssertionError(result)
        counts["checked"] += 1
        counts["empty" if not persisted else "correct" if correct else "wrong"] += 1
        if persisted and not correct:
            print(f"Task {i+1} chose {selected}, expected {CASES[i][1]} "
                  f"({compact=}, {verify=}, {reuse=}, {restrict=}, {fault=})")
        if compact and verify and reuse and restrict and fault == "once":
            print(f"Task {i+1} final: {agenda}, {result['tokens']} tokens", flush=True)
            counts["final misses"] += not correct
            counts["over budget"] += result["tokens"] >= 200
    print(model, dict(counts))
    return not (counts["final misses"] or counts["over budget"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--larger", action="store_true")
    raise SystemExit(0 if check(LARGER if parser.parse_args().larger else MODEL) else 1)
