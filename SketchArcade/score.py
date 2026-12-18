"""Rescore fixed inputs without inference. Optional fresh run prints JSON to stdout."""
import hashlib
import itertools
import json
import sys
from collections import Counter

from .engine import SAMPLES, contract, infer, interpret

# Human answer key used ONLY for scoring. 0 cat, 1 fish, 2 dog.
KEY = ["0124", "1023", "2105", "0124", "1203", "0124", "2012"]


def cases():
    for perm in itertools.permutations("012"):
        order = "".join(perm)
        png = (SAMPLES / f"{order}.png").read_bytes()
        for i, key in enumerate(KEY):
            roles = "".join("ABC"[order.index(n)] for n in key[:3])
            yield f"{order}-{i}", (SAMPLES / f"{i}.wav").read_bytes(), png, roles + key[3]


def score(records, variant):
    counts = Counter()
    for name, wav, png, answer in cases():
        trace = records[variant][name]
        if (trace["image_hash"] != hashlib.sha256(png).hexdigest()
                or trace["audio_hash"] != hashlib.sha256(wav).hexdigest()
                or trace["prompt"] != contract(variant)[0]
                or trace["response"]["model"] != "gemma4:e2b-it-q4_K_M"):
            raise ValueError("Input mismatch in " + name)
        try:
            game = interpret(trace, variant)
        except ValueError:
            counts["invalid"] += 1
            continue
        picked = game["player"] + game["target"] + game["threat"]
        if picked != answer[:3]:
            counts["wrong roles"] += 1
        elif str(game["win"]) != answer[3]:
            counts["wrong goal only"] += 1
        else:
            counts["correct"] += 1
    return counts


if __name__ == "__main__":
    if "--live" in sys.argv:
        print(json.dumps({v: {name: infer(w, p, v) for name, w, p, _ in cases()}
                          for v in ["first", "stage"]}))
    else:
        records = json.loads((SAMPLES / "runs.json").read_text(encoding="utf-8"))
        for variant in records:
            print(variant, dict(score(records, variant)))
