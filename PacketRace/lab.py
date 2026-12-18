"""One interface for the live model and the six recorded examples."""
import argparse
import json
import hashlib
import model


class Gemma:
    def __init__(self, name, replay):
        self.name = name
        self.replay = replay

    def hear(self, wav):
        if self.replay:
            if hashlib.sha256(wav).hexdigest() != self.replay["audio_hash"]:
                raise ValueError("Pass the original voice note to hear().")
            return self.replay["voice"]
        return model.transcribe(self.name, wav)

    def see(self, png):
        if self.replay:
            if hashlib.sha256(png).hexdigest() != self.replay["image_hash"]:
                raise ValueError("Pass the original board to see().")
            result = self.replay["board"]
        else:
            result = model.read_board(self.name, png)
        return result["call"]["arguments"]["routes"]

    def quiz(self, routes, words):
        if self.replay:
            expected = self.replay["board"]["call"]["arguments"]["routes"]
            if routes != expected or words != self.replay["voice"]:
                raise ValueError("Use the extracted routes and transcript for this recording.")
            result = self.replay["quiz"]
        else:
            result = model.make_quiz(self.name, routes, words)
        return result["call"]["arguments"]


def start():
    parser = argparse.ArgumentParser()
    parser.add_argument("--note", type=int, choices=[1,2,3], default=2)
    parser.add_argument("--model", choices=model.MODELS, default="E2B")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    n = args.note - 1
    data = None
    if not args.live:
        data = json.loads((model.ROOT / "recordings" / f"{args.model}-{n}.json").read_text(encoding="utf-8"))
    print("Live" if args.live else "Replay", args.model, "note", args.note)
    return (Gemma(model.MODELS[args.model], data), (model.ASSETS/f"note{n}.wav").read_bytes(),
            (model.ASSETS/"board.png").read_bytes())


def checkpoint(step, value):
    if value is None:
        print(f"Next step: {step}. Edit build.py, save and run again.")
        raise SystemExit(0)
    valid = [lambda x: isinstance(x,str) and bool(x.strip()),
             lambda x: isinstance(x,list) and len(x)==3 and
                all(isinstance(r,dict) and {'name','left_ms','right_ms'} <= r.keys() for r in x),
             lambda x: isinstance(x,dict) and {'offline','fastest'} <= x.keys()]
    if not valid[step-1](value):
        raise SystemExit(f"Check the result type for step {step}.")
    print(f"Step {step}/3", value)
