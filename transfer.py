"""Additional live-only cases. Keep the original lab and model unchanged."""
import argparse
import json
from benchmark import MODEL, LARGER
from lab import SESSIONS, choose, eligible, observe

EXAMPLES = [
    ("Save the morning lab on offline agents.", "B2"),
    ("Save the afternoon lab on offline agents.", "F6"),
    ("Save the morning workshop about accessible forms.", "C3"),
    ("Save the afternoon talk about accessible forms.", "H8"),
    ("Save the afternoon talk about SQL performance.", "G7"),
    ("Save the morning talk about a cloud chatbot.", "A1"),
]


def by_request(task):
    kind = "talk" if "talk" in task.split() else "lab"
    return [code for code, hour, _, format_ in SESSIONS
            if format_ == kind
            and ("morning" not in task or hour < "12:00")
            and ("afternoon" not in task or hour >= "12:00")]


def compare(model=MODEL):
    print(f"\n  {model}    LIVE    Selection only, no saves\n")
    print("  Request                                          Goal    Lab only    By format")
    hits = [0, 0]
    for task, goal in EXAMPLES:
        results = []
        for index, rule in enumerate((eligible, by_request)):
            allowed = rule(task)
            prompt = task + "\nChoose one session ID to save. Return JSON with key save.\n" + observe(True)
            choice = json.loads(choose(prompt, "live", allowed, model)["raw"])["save"]
            results.append(choice)
            hits[index] += int(choice == goal)
        print(f"  {task:<49}{goal:>3}       {results[0]:>3}         {results[1]:>3}", flush=True)
    print(f"\n  Correct choices out of {len(EXAMPLES)}{'':33}{hits[0]}           {hits[1]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--larger", action="store_true")
    compare(LARGER if parser.parse_args().larger else MODEL)
