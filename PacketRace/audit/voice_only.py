"""Exploratory deployment variant. One update is reused on two reviewed maps."""
import json,time,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit.collect import model, IN, b64, sha

PROMPT=("Use the spoken network report. Call report_closures with all unavailable route names. "
        "When all routes are open, return an empty list. When all are down, list all three.")
TOOL=model.function("report_closures","Identify unavailable routes.",{
    "offline":{"type":"array","items":{"type":"string","enum":["River","Hill","Park"]}}})

def one(size,n,r):
    wav=(IN/f'{n}.wav').read_bytes()
    seed=1000+100*r+n
    contents=[dict(type="text",text=PROMPT),dict(type="input_audio",
                  input_audio=dict(data=b64(wav),format="wav"))]
    tag=model.MODELS[size]
    body=dict(model=tag,stream=False,tools=[TOOL],temperature=.3,seed=seed,top_p=.95,
              reasoning_effort="none",max_tokens=160,messages=[dict(role="user",content=contents)])
    item=dict(model=tag,note=n,rep=r,wav=sha(wav),seed=seed,temperature=.3,calls=1)
    start=time.perf_counter()
    try:
        item['response']=model.post('/v1/chat/completions',json.dumps(body).encode(),'application/json')
    except Exception as e:
        item['error']=str(e)[:250]
    item['ms']=round((time.perf_counter()-start)*1000,1)
    return item

if __name__=='__main__':
    size=sys.argv[1]
    with Path(sys.argv[2]).open('x') as log:
        one(size,0,1)
        for r in range(1,6):
            order=list(range(8))
            random.Random(830+r).shuffle(order)
            for n in order:
                print(json.dumps(one(size,n,r),separators=(',',':')),file=log,flush=True)
