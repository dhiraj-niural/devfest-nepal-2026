"""Grade the exploratory closure-only condition, without treating two maps as two runs."""
import sys, json
from pathlib import Path
from statistics import mean, median
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit.score import HERE, IN, NOTES, NAMES, MODELS, odds
from audit.collect import sha


def observation(t):
    try:
        choice, = t['response']['choices']
        item, = choice['message']['tool_calls']
        call = item['function']
        args = json.loads(call['arguments'])
        if (item['type']!='function' or choice['finish_reason']=='length' or
            call['name']!='report_closures' or set(args)!={'offline'}):
            return None
        names = args['offline']
        if not isinstance(names,list) or len(set(names))!=len(names) or not set(names)<=NAMES:
            return None
        return set(names)
    except (KeyError, TypeError, ValueError):
        return None


def summarize_voice(size):
    records=[json.loads(row) for row in (HERE/f'{size}-voice.jsonl').read_text(encoding="utf-8").splitlines()]
    assert len(records)==40 and len({(r['note'],r['rep']) for r in records})==40
    for r in records:
        assert (r['model']==MODELS[size] and r['calls']==1 and r['temperature']==.3
                and r['seed']==1000+100*r['rep']+r['note']
                and r['wav']==sha((IN/('%s.wav'%r['note'])).read_bytes()))
    successes=[]
    for n,(_,closed) in enumerate(NOTES):
        group=[r for r in records if r['note']==n]
        assert sorted(r['rep'] for r in group)==[1,2,3,4,5]
        successes.append(sum(observation(r)==set(closed) for r in group))
    return dict(size=size,hits=sum(successes),by_note=successes,
        invalid=sum(observation(r) is None for r in records),
        perfect=successes.count(5),p50=median(r['ms'] for r in records),
        mean_ms=mean(r['ms'] for r in records),p95=sorted(r['ms'] for r in records)[37],
        any3=mean(odds(c,5,3)[0] for c in successes),
        all3=mean(odds(c,5,3)[1] for c in successes))

if __name__=='__main__':
    for size in MODELS:
        print(summarize_voice(size))
