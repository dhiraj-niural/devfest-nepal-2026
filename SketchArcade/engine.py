"""One local tool call. No drawing names, transcripts or correct answers in the input."""
import json
from pathlib import Path

from .model import function, multimodal

ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "samples"
TEXT = {"type": "string"}
CARD = {"type": "string", "enum": list("ABC")}


def contract(variant="stage"):
    if variant == "first":
        fields = dict(words=TEXT, A=TEXT, B=TEXT, C=TEXT, player=CARD, catch=CARD,
                      avoid=CARD, goal={"type": "integer"})
        prompt = """Listen to the English voice and look at the three sketches. Call start_game once.
words: transcribe exactly what was said.
A, B, C: name the objects drawn above each letter, left to right.
player: letter of the object the speaker wants to be.
catch: letter of the object they want to collect.
avoid: letter of the danger. Use each letter once.
goal: number of points requested, default 5."""
    elif variant == "stage":
        fields = dict(heard=TEXT, A=TEXT, B=TEXT, C=TEXT, player=CARD, target=CARD,
                      threat=CARD, win={"type": "integer"})
        prompt = """Listen to the English voice and look at the three sketches. Call start_game once.
 heard: transcribe exactly what was said.
A, B, C: name the objects drawn above each letter, left to right.
player: letter of the object the speaker wants to be.
target: letter of the object they want to collect.
threat: letter of the danger. Use each letter once.
win: how many targets to collect as an integer."""
    else:
        raise ValueError("Unknown contract")
    return prompt, function("start_game", "Assign the three different sketches to roles for a game.", fields)


def infer(wav, png, variant="stage"):
    return multimodal("E2B", wav, png, *contract(variant))


def interpret(trace, variant="stage"):
    """Only the fixed game can run. Never execute model text or repair a bad role."""
    try:
        choice, = trace["response"]["choices"]
        call, = choice["message"]["tool_calls"]
        fn = call["function"]
        if fn["name"] != "start_game" or choice["finish_reason"] != "tool_calls":
            raise ValueError()
        data = json.loads(fn["arguments"])
        fields = contract(variant)[1]["function"]["parameters"]["properties"]
        if not isinstance(data, dict) or data.keys() != fields.keys():
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        raise ValueError("Gemma didn't return one complete start_game call.") from None
    if variant == "first":
        for old, new in zip(("words", "catch", "avoid", "goal"), ("heard", "target", "threat", "win")):
            data[new] = data.pop(old)
    roles = [data[k] for k in ("player", "target", "threat")]
    if not all(isinstance(x, str) for x in roles) or sorted(roles) != list("ABC"):
        raise ValueError("Gemma must use each drawing exactly once. Try naming all three roles.")
    if type(data["win"]) != int or not 1 <= data["win"] <= 9:
        raise ValueError("Choose a goal from 1 to 9 and try again.")
    for key in ["A", "B", "C", "heard"]:
        value = data[key]
        if not isinstance(value, str) or not value.strip() or len(value) > (500 if key == "heard" else 45):
            raise ValueError("Gemma didn't give a short name and transcript. Try a clearer clue.")
    return data


def result(trace):
    try:
        return dict(trace=trace, game=interpret(trace))
    except ValueError as exc:
        return dict(trace=trace, error=str(exc))
