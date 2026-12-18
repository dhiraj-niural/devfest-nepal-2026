"""Read one recorded Gemma run, one step at a time. No installation needed."""
import json
from pathlib import Path
from challenge import choose


def lesson(note=2, model="E2B"):
    path = Path(__file__).parent / "recordings" / f"{model}-{note-1}.json"
    trace = json.loads(path.read_text(encoding="utf-8"))
    print("1. Voice note")
    print(trace["voice"])
    print("\n2. Whiteboard")
    routes = trace["board"]["call"]["arguments"]["routes"]
    for row in routes:
        print(row["name"], row["left_ms"], "+", row["right_ms"], "ms")
    print("\n3. Model tool call")
    call = trace["quiz"]["call"]
    print(call["name"], call["arguments"])
    print("\n4. My answer key")
    args = call["arguments"]
    print(choose(routes, args["offline"], args["fastest"]))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("note", nargs="?", default=2, type=int, choices=[1, 2, 3])
    parser.add_argument("--model", default="E2B", choices=["E2B", "E4B"])
    opts = parser.parse_args()
    lesson(opts.note, opts.model)
