"""Build a self-contained offline recording player. No weights or server required."""
from base64 import b64encode
from pathlib import Path
import hashlib
import json
import sys
import wave
import struct
from model import ASSETS, ROOT, MODELS
from rules import evaluate
from audit.view import view
from compare import score, simulate, FILE
from stress import scores
from combined import PROMPTS, TOOL


def asset(name, mime):
    return 'data:' + mime + ';base64,' + b64encode((ASSETS / name).read_bytes()).decode()


def peaks(path):
    with wave.open(str(path)) as f:
        samples = struct.unpack('<%dh' % f.getnframes(), f.readframes(f.getnframes()))
    stride = len(samples) // 54
    return [max(map(abs, samples[n*stride:(n+1)*stride])) for n in range(54)]


def diagnosis(size, saved):
    folder = ROOT/'recordings'
    record = json.loads((folder/f'{size}-probe.json').read_text(encoding="utf-8"))
    totals = json.loads((folder/f'{size}-totals.json').read_text(encoding="utf-8"))
    def args(probe):
        return probe['result']['call']['arguments']
    def pick(trace):
        if any(trace[k] != saved[k] for k in ['image_hash','audio_hash','model']):
            raise ValueError("Probes have different inputs")
        evaluate(trace, 1)
        return trace['quiz']['call']['arguments']['fastest']
    return dict(fresh=[pick(t) for t in record['fresh']],
                probes={p['kind']:args(p)['fastest'] for p in record['probes']},
                totals=[args(p) for p in totals])


def bundle(online=False, choose=None):
    demos = {}
    for size, model in MODELS.items():
        demos[size] = []
        for n in range(3):
            trace = json.loads((ROOT/'recordings'/f'{size}-{n}.json').read_text(encoding="utf-8"))
            if (trace['model'] != model or
                trace['image_hash'] != hashlib.sha256((ASSETS/'board.png').read_bytes()).hexdigest() or
                trace['audio_hash'] != hashlib.sha256((ASSETS/f'note{n}.wav').read_bytes()).hexdigest()):
                raise ValueError("Replay inputs have changed")
            demos[size].append(evaluate(trace, n, choose) if choose else evaluate(trace, n))
    data = dict(steps=json.loads((ROOT/'steps.json').read_text(encoding="utf-8")),online=online, student=choose is not None, demos=demos,
                audio=[asset(f'note{n}.wav','audio/wav') for n in range(3)],
                peaks=[peaks(ASSETS/f'note{n}.wav') for n in range(3)],
                code={f:(ROOT/f).read_text(encoding="utf-8") for f in ['model.py','challenge.py','rules.py']})
    combined = json.loads((ROOT/'recordings/combined.json').read_text(encoding="utf-8"))
    for size, tag in MODELS.items():
        for style, prompt in PROMPTS.items():
            for n in range(3):
                separate = demos[size][n]['trace']
                trial = combined[size][style][n]
                if (trial['prompt'] != prompt or trial['model'] != tag or
                    any(trial[k] != separate[k] for k in ['audio_hash', 'image_hash'])):
                    raise ValueError("Combined inputs changed")
    data.update(combined=combined, prompts=PROMPTS, combinedTool=TOOL)
    data['diagnosis'] = {s:diagnosis(s, demos[s][1]['trace']) for s in MODELS}
    traces = json.loads(FILE.read_text(encoding="utf-8"))
    notes = [(ASSETS/f'note{n}.wav').read_bytes() for n in range(3)]
    stress = json.loads((ROOT/'recordings/stress.json').read_text(encoding="utf-8"))
    data['cost'] = dict(rows=score(traces, (ASSETS/'board.png').read_bytes(), notes),
                        rejected=simulate(traces, 'rejected before send'),
                        timeout=simulate(traces, 'timeout'),
                        probes=list(scores(stress)), guarded=list(scores(stress, True)))
    html = (ROOT/'index.html').read_text(encoding="utf-8")
    data['audit'] = view()
    html = html.replace('<!--AUDIT-->', (ROOT/'audit/view.html').read_text(encoding="utf-8"))
    for name, mime in [('board.png','image/png'),('niural.png','image/png'),
                       ('Inter-Regular.ttf','font/ttf'),('Inter-SemiBold.ttf','font/ttf')]:
        html = html.replace('assets/'+name, asset(name, mime))
    return html.replace('/*DATA*/null',json.dumps(data).replace('<',r'\u003c')).encode()


if __name__ == "__main__":
    Path(sys.argv[1] if len(sys.argv)>1 else 'Packet Race.html').write_bytes(bundle())
