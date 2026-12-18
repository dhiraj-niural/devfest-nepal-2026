"""Derive the offline workshop view from the same records scored on the CLI."""
from audit.score import HERE, NOTES, parse, decision, winner, load, summarize, frontier
from base64 import b64encode

def view():
    results=summarize("E2B")+summarize("E4B")
    trials=load('E2B')
    cases=[]
    for i in [0,4]:
        group=[t for t in trials if t['board']==0 and t['note']==i
               and t['arm']=='together' and t['rep']]
        picks=[parse(t) for t in group]
        checked=[decision(t,winner)[1] for t in group]
        sound=b64encode((HERE/'inputs'/f'{i}.wav').read_bytes()).decode()
        cases.append(dict(text=NOTES[i][0],picks=picks,checked=checked,audio='data:audio/wav;base64,'+sound))
    return dict(rows=results,cases=cases,frontier=frontier(results),time=frontier(results,'mean_ms'))
