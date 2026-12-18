"""One local request containing both raw inputs. No separate transcription."""
import base64
import hashlib
import json
import time

from model import ASSETS, MODELS, post, function

INSTRUCTION = ("Listen to the English voice note and look at the network diagram. "
               "Transcribe the speech verbatim. For each row copy the name and the two arrow delays, "
               "then add both for its total. Exclude paths the speaker says are down. "
               "Call report_race with the fastest open path (None if all are closed).")
ROW = {"type":"object", "properties":{"name":{"type":"string"},
       "left_ms":{"type":"integer"},"right_ms":{"type":"integer"},"total_ms":{"type":"integer"}},
       "required":["name","left_ms","right_ms","total_ms"]}
TOOL = function("report_race", "Report observations and the predicted winner.", {
       "transcript":{"type":"string"}, "routes":{"type":"array","items":ROW},
       "offline":{"type":"array","items":{"type":"string"}},"fastest":{"type":"string"}})


def request(size, wav, png, prompt=INSTRUCTION, tool=TOOL):
    content = []
    if png:
        url = "data:image/png;base64," + base64.b64encode(png).decode()
        content.append({"type":"image_url", "image_url":{"url":url}})
    if wav:
        content.append({"type":"input_audio","input_audio":{
            "format":"wav","data":base64.b64encode(wav).decode()}})
    content.append({"type":"text","text":prompt})
    body = dict(model=MODELS[size], messages=[dict(role="user",content=content)],
                temperature=0, seed=42, max_tokens=450, reasoning_effort="none", stream=False)
    if tool:
        body["tools"] = [tool]
    start = time.perf_counter()
    response = post("/v1/chat/completions",json.dumps(body).encode(),"application/json")
    return dict(model=body["model"], audio_hash=hashlib.sha256(wav).hexdigest(),
                image_hash=hashlib.sha256(png).hexdigest(), prompt=prompt,
                ms=round((time.perf_counter()-start)*1000), response=response)


PROMPTS = {
    "guided": ("Return exactly four lines.\n"
               "Words: quote what the person says in the audio, word for word.\n"
               "Board: copy all three names and add both delays on each row, even closed rows.\n"
               "Closed: list only routes explicitly unavailable according to the voice, or none if all are open.\n"
               "Winner: smallest total among open routes."),
    "full": ("Transcribe the English voice note verbatim. Read each route name and both delays "
             "from the whiteboard. Exclude offline routes. Add each pair and name the fastest open route."),
    "short": ("Use the voice note and the diagram. Name the offline routes, then give the fastest open "
              "route by total delay across both arrows. Do not transcribe the note. Answer in one sentence."),
    "tool": INSTRUCTION,
}


def run(size, wav, png, style="guided"):
    return request(size, wav, png, PROMPTS[style], TOOL if style == "tool" else None)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=MODELS, default="E2B")
    parser.add_argument("--note", type=int, choices=[1,2,3], default=2)
    parser.add_argument("--style", choices=PROMPTS, default="guided")
    args = parser.parse_args()
    trace = run(args.model, (ASSETS/f"note{args.note-1}.wav").read_bytes(),
                (ASSETS/"board.png").read_bytes(), args.style)
    print(json.dumps(trace, indent=2))
