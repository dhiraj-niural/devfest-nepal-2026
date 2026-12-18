"""Run from PacketRace with python3 audit/collect.py E2B fresh.jsonl. Local Ollama only."""
from pathlib import Path
import sys, random, time, json, hashlib, base64, argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import model
HERE=Path(__file__).resolve().parent
IN=HERE/'inputs'
BOARDS=[model.ASSETS/'board.png',IN/'alternate.png']
ARMS=['together','transcribe','previous']
PROMPT=("Use the diagram and the network update. Call route_packet once. "
        "List every closed route in offline, or [] when all are open. "
        "For each open route add both arrow delays. Set fastest to the name with "
        "the smallest total delay, or None if every route is closed.")
TOOL=model.function('route_packet','Report closed paths and the fastest open path.',{
    'offline':{'type':'array','items':{'type':'string'}},'fastest':{'type':'string'}})
def b64(x):
    return base64.b64encode(x).decode()
def sha(x):
    return hashlib.sha256(x).hexdigest()
def one(size,board,n,arm,rep):
    tag=model.MODELS[size]
    image=BOARDS[board].read_bytes()
    wav=(IN/f'{n}.wav').read_bytes()
    seed=42 if rep==0 else 1000+rep*100+board*10+n
    out=dict(model=tag,board=board,note=n,arm=arm,rep=rep,seed=seed,temperature=.3 if rep else 0,
             png=sha(image),wav=sha(wav),calls=0)
    png=dict(type='image_url', image_url={'url':'data:image/png;base64,'+b64(image)})
    audio=dict(type='input_audio',input_audio=dict(data=b64(wav),format='wav'))
    text=dict(type='text',text=PROMPT)
    t=time.perf_counter()
    try:
        if arm=='transcribe':
            out['calls']+=1
            out['transcript']=model.transcribe(tag,wav)
            out['asr_ms']=round((time.perf_counter()-t)*1000,1)
            parts=[png,text,dict(type='text',text='\n'+out['transcript'])]
        else:
            parts=[png,text,audio] if arm=='together' else [png,audio,text]
        body=dict(model=tag,stream=False,tools=[TOOL],temperature=out['temperature'],
                  seed=seed,top_p=.95,reasoning_effort='none',max_tokens=160,
                  messages=[dict(role='user',content=parts)])
        out['calls']+=1
        out['response']=model.post('/v1/chat/completions',json.dumps(body).encode(),'application/json')
    except Exception as e:
        out['error']=str(e)[:250]
    out['ms']=round((time.perf_counter()-t)*1000,1)
    return out

def schedule():
    for rep in [1,2,3,4,5,0]:
        jobs=[(b,n,a,rep) for b in range(2) for n in range(8) for a in ARMS]
        random.Random(830+rep).shuffle(jobs)
        yield from jobs
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('size',choices=model.MODELS)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with args.output.open('x') as f:
        print('Warmup',args.size,flush=True)
        one(args.size,0,0,'together',0)
        one(args.size,0,0,'transcribe',0)
        for i,job in enumerate(schedule(),1):
            trace=one(args.size,*job)
            print(json.dumps(trace,separators=(',',':')),file=f,flush=True)
            if i%8==0 or 'error' in trace: print(i,time.strftime('%H:%M:%S'),trace.get('error',''),trace['ms'],flush=True)
