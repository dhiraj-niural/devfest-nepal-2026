"""Offline scoring. No access to model or reference closures during routing."""
import json
from collections import Counter, defaultdict
from math import ceil, comb
from statistics import mean, median
from pathlib import Path
import hashlib
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from rules import winner
from model import MODELS
from audit.collect import ARMS, BOARDS, IN, schedule
# Each board was reviewed once. No voice labels are in this map.
MAPS=[{'River':(8,4),'Hill':(3,6),'Park':(7,9)},
      {'River':(2,7),'Hill':(8,6),'Park':(3,2)}]
NAMES=set(MAPS[0])
# Hand-checked answer key, separate from the learner's choice function.
KEY=[['Hill','Hill','River','Hill','Park','Hill','River','None'],
     ['Park','Park','Park','River','Park','Hill','River','None']]
NOTES=json.loads((IN/'notes.json').read_text(encoding="utf-8"))
def routes(b):
    return [dict(name=n,left_ms=l,right_ms=r) for n,(l,r) in MAPS[b].items()]

def odds(c,n,k):
    if not 0<=c<=n or not 1<=k<=n:
        raise ValueError('Invalid combination')
    return (1-comb(n-c,k)/comb(n,k),comb(c,k)/comb(n,k))

def parse(t):
    try:
        response=t['response']['choices'][0]
        calls=response['message']['tool_calls']
        if response.get('finish_reason')=='length' or len(calls)!=1:
            return None
        call=calls[0]
        if call['type']!='function' or call['function']['name']!='route_packet':
            return None
        a=json.loads(call['function']['arguments'])
        if not isinstance(a,dict) or set(a)!={'fastest','offline'}:
            return None
        closed=a['offline']
        if (a['fastest'] not in NAMES|{'None'} or type(closed)!=list
            or any(type(n)!=str or n not in NAMES for n in closed) or len(closed)!=len(set(closed))):
            return None
        return tuple(sorted(closed)),a['fastest']
    except (ValueError, KeyError, TypeError, IndexError):
        return None

def decision(t,choose):
    raw=parse(t)
    if raw is None:
        return None
    closed,pick=raw
    return closed,choose(routes(t['board']),list(closed),pick) if choose else pick

def expected(b,n):
    return tuple(sorted(NOTES[n][1])),KEY[b][n]

def inspect(t,choose):
    outcome=decision(t,choose)
    target=expected(t['board'],t['note'])
    return ('invalid' if outcome is None else 'closure' if outcome[0]!=target[0] else
            'rank' if outcome[1]!=target[1] else 'ok'),outcome

def verify(traces,size):
    hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in BOARDS]
    audio=[hashlib.sha256((IN/f'{n}.wav').read_bytes()).hexdigest() for n in range(8)]
    if [(t['board'],t['note'],t['arm'],t['rep']) for t in traces]!=list(schedule()):
        raise ValueError('Unexpected trial order, partial data or repeated task')
    for t in traces:
        r,b,n=t['rep'],t['board'],t['note']
        if (t['model']!=MODELS[size] or t['temperature']!=(.3 if r else 0)
            or t['seed']!=(1000+100*r+10*b+n if r else 42)
            or t['wav']!=audio[n] or t['png']!=hashes[b]):
            raise ValueError('Unexpected trial configuration')
    return traces

def stats(batch,choose):
    groups=defaultdict(list)
    errors=Counter()
    correct_winner=0
    for t in batch:
        status,outcome=inspect(t,choose)
        b,n=t['board'],t['note']
        groups[b,n].append((status,outcome))
        errors[status]+=1
        correct_winner+=int(bool(outcome and outcome[1]==KEY[b][n]))
    groups=[groups[i] for i in sorted(groups)]
    n=len(groups[0])
    if n not in [1,5] or len(groups)!=16 or any(len(g)!=n for g in groups):
        raise ValueError("Cannot report partial blocks")
    dots=[[s for s,_ in g] for g in groups]
    counts=[g.count('ok') for g in dots]
    same=[all(o is not None and o==g[0][1] for _,o in g) for g in groups]
    times=sorted(t['ms'] for t in batch)
    hits,calls=errors['ok'],sum(t['calls'] for t in batch)
    row=dict(hits=hits,attempts=len(batch),calls=calls,avg_calls=calls/len(batch),
        calls_per_hit=calls/hits if hits else None,pass1=hits/len(batch),
        winner_only=correct_winner,errors=dict(errors),p50=median(times),
        p95=times[ceil(.95*len(times))-1],ms_per_hit=sum(times)/hits if hits else None,
        dots=dots,mean_ms=mean(times))
    if n==5:
        row.update(consistent=sum(same),wrong_same=sum(a and c==0 for a,c in zip(same,counts)),
                   perfect=counts.count(5),never=counts.count(0),
                   any3=mean(odds(c,n,3)[0] for c in counts),
                   all3=mean(odds(c,n,3)[1] for c in counts),
                   curve=[[mean(odds(c,n,k)[j] for c in counts) for j in (0,1)] for k in range(1,6)])
    return row

def frontier(rows, cost='avg_calls'):
    return [r['id'] for r in rows if not any(
        s[cost]<=r[cost] and s['pass1']>=r['pass1'] and
        (s[cost]<r[cost] or s['pass1']>r['pass1']) for s in rows)]

def load(size):
    return verify([json.loads(line) for line in (HERE/f'{size}.jsonl').read_text(encoding="utf-8").splitlines()],size)

def summarize(size):
    traces=load(size)
    out=[]
    for arm in ARMS:
        group=[t for t in traces if t['arm']==arm]
        for method,choose in [('model',None),('map',winner)]:
            row=stats([t for t in group if t['rep']],choose)
            control=stats([t for t in group if not t['rep']],choose)
            row.update(id=f'{size}-{arm}-{method}',size=size,arm=arm,method=method,control=control['hits'])
            out.append(row)
    return out

if __name__=='__main__':
    rows=[]
    for size in (sys.argv[1:] or ['E2B','E4B']):
        rows+=summarize(size)
    for r in rows:
        print(r['id'],r['hits'],round(100*r['any3'],1),round(100*r['all3'],1),
              r['perfect'],r['wrong_same'],r['errors'],round(r['mean_ms']),r['control'])
    print('Request frontier',frontier(rows))
    print('Time frontier',frontier(rows,'mean_ms'))
