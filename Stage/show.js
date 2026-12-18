const $=id=>document.getElementById(id), main=$('main');
const localOrigin='http://127.0.0.1:8793';
const onLaptop=location.origin===localOrigin;
const repo='https://github.com/dhiraj-niural/devfest-nepal-2026';
let live=false, page=0, audio, version=0;
const routes={
 start:['Cover',()=>bookend(false)],hook:['The game',cover],why:['Why Gemma 4?',why],arcade:['Sketch Arcade',()=>embedded('games')],
 studio:['Voice studio',()=>embedded('studio')],race:['Packet Race',raceView],
 receipt:['Receipt to draft',()=>embedded('receipt')],title:['Every Cent Counts',titleView],
 consistency:['Consistency',consistency],retry:['Retry budget',metric],cost:['Cost per success',costs],
 close:['Discussion',closeView],end:['Closing',()=>bookend(true)],agenda:['Bonus · Booking',agenda]
};
const ids=Object.keys(routes), chapters=Object.values(routes).map(([label])=>label);
const btn=(text,action,cl='',other='')=>`<button class="${cl}" data-act="${action}" ${other}>${text}</button>`;
const choice=(text,action,sel)=>btn(text,action,'',`aria-pressed="${!!sel}"`);
const option=(v,t,b)=>`<option value="${v}" ${b?'selected':''}>${t}</option>`;
const wrap=html=>`<section class="wrap">${html}</section>`;
const hero=html=>`<div class="hero">${wrap(html)}</div>`;
const say=(title,detail)=>`<div class="summary"><h3>${title}</h3><p>${detail}</p></div>`;
const status=(ok,text)=>`<b class="${ok?'hit':'miss'}">${ok?'✓':'×'} ${text}</b>`;
const link=(href,label)=>`<a href="${href}" rel="noopener noreferrer" target="_blank">${label}</a>`;

const talkTitle='Building AI Agents<br>When <strong>Every Cent Counts</strong>';
function bookend(closing){
 return `<div class="hero bookend">${wrap(`
 <h1>${talkTitle}</h1>
 ${closing?`<p>${link(repo,'github.com/dhiraj-niural/devfest-nepal-2026')}</p>`
 :'<p>Dhiraj Khanal &nbsp; · &nbsp; Niural AI Labs</p>'}`)}</div>`
}
function cover(){
 return hero(`<div class="split intro"><div><div class="tag">Dhiraj Khanal &nbsp; · &nbsp; Niural AI Labs</div>
 <h1>Can a laptop turn a sentence into <strong>a&nbsp;game?</strong></h1>
 <p>“I’m a cat. I catch a star and dodge a clock.”</p>
 <div class="row">${btn('See Gemma draw','go:arcade')}${btn('Why Gemma 4 E2B?','go:why','ghost')}</div></div>
 <div class="art"><svg viewBox="0 0 420 418" role="img" aria-label="Gemma’s recorded cat, star and clock drawings">
 <defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1.5" fill="#897ec7"/></pattern></defs>
 <rect width="420" height="418" fill="url(#dots)" opacity=".65"/>
 <g fill="none" stroke-linecap="round" stroke-linejoin="round">
 <path d="M36 390H385 M52 54v30m20-20v35m260 90v24m23-36v24" stroke="#9489dd" stroke-width="4"/>
 <g class="star" transform="translate(72 90) rotate(-12) scale(1.45)" fill="#4d3b74" stroke="#ffda72" stroke-width="4"><path d="M50 5 L61 35 L95 35 L68 55 L85 95 L50 75 L15 95 L22 55 L5 35 L39 35 Z"/></g>
 <g transform="translate(257 28) rotate(16 60 60) scale(1.17)" stroke="#f4acdd" stroke-width="5"><circle cx="50" cy="50" r="45" fill="#473273"/><circle cx="50" cy="50" r="3"/><path d="M50 50V25M50 50V75"/></g>
 <g transform="translate(130 186) scale(2.13)" stroke="#8df3d5" stroke-width="3.3" fill="#2d276e">
 <circle cx="50" cy="35" r="20"/><path d="M35 15H45L40 30Z M65 15H55L60 30Z M30 55Q50 75 70 55V85Q50 95 30 85Z"/>
 <circle cx="40" cy="35" r="2"/><circle cx="60" cy="35" r="2"/><path d="M50 40L48 45H52Z"/></g></g></svg>
 <small>Drawn by Gemma 4 E2B · Recorded locally</small></div></div>`)
}
function why(){
 return wrap(`<div class="tag">Gemma 4 &nbsp; · &nbsp; Released 2 April 2026</div>
 <h2>Why use the smallest Gemma 4?</h2>
 <div class="why"><div><strong>E2B</strong><p>Open weights under the open-source ${link('https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/','Apache 2.0 license')}</p></div>
 <div><strong>4.6 GB</strong><p>Download for text, pictures and speech</p></div></div>
 <p>Ollama Q4_K_M &nbsp; / &nbsp; Demo laptop &nbsp; · &nbsp; M5 Pro MacBook Pro, 48 GB</p>
 <div class="promise">By the end, you’ll know how to <b>measure success</b> and <b>decide when to retry.</b></div>
 <details class="evidence"><summary>How do larger models compare?</summary>
 <table><thead><tr><th>Published evaluation</th><th>Gemma 4 E2B</th><th>Gemma 4 12B</th></tr></thead><tbody>
 <tr><td>MMMU Pro · visual reasoning</td><td>44.2%</td><td>69.1%</td></tr>
 <tr><td>FLEURS · English word error rate (lower is better)</td><td>8.0%</td><td>6.3%</td></tr>
 <tr><td>τ²-bench · simulated airline tasks</td><td>31.0</td><td>75.0</td></tr></tbody></table>
 <p>${link('https://arxiv.org/html/2607.02770v1','Google’s Gemma 4 report, tables 5–8')} covers different settings from our laptop runs.</p>
 <p>For computer use, ${link('https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_model_evaluation.pdf#page=5','Google reports')} average rubric scores of 69.0% for Gemini 4 Argon and 77.4% for Carbon on Agents’ Last Exam v1.1. It gives no comparable E2B score. Our receipt demo uses a known form.</p></details>`)
}
function titleView(){
 return hero(`<div class="tag">From a playable game to a correct result</div>
 <h1>${talkTitle}</h1>
 <p>Would you spend another call to recover a total you already have?</p>
 <details class="checks"><summary>What should we check?</summary>
 <p><strong>Grounding</strong> &nbsp; Does the receipt actually say NPR 750?</p>
 <p><strong>Faithfulness</strong> &nbsp; Did the form keep the amount Gemma returned?</p>
 <p><strong>Utility</strong> &nbsp; Is the draft ready for someone to review?</p></details>`)
}
function embedded(name,auto=false){
 const fresh=live&&!auto;
 $('restore').hidden=!live||!auto;
 let doc=name==='receipt'?D.receipt.replace('__LIVE__',String(fresh)):D.sketch;
 if(name!=='receipt'){
   if(!fresh)doc=doc.replace('"live": true','"live": false');
   doc=doc.replace('</style>',`#castCalls,#drawingLog,#inspect,#failed,#history,#info,#trace{display:none!important}
   #artist::backdrop,#gallery::backdrop{background:#f6f5fe}
   #artist,#gallery{border:1px solid #ddd8f5;box-shadow:0 6px 30px #2823630d}
   #artist{max-height:96vh}#prompts{display:none}
   @media(min-width:850px){#artist{width:min(88vw,930px)}#artist p,#artist button,#artist textarea{font-size:clamp(16px,1.5vw,25px)}#artist textarea{min-height:5em}#artist #ideaStatus{font-size:16px}}
   @media(max-height:675px) and (min-width:720px){#artist{padding:20px 28px}#artist textarea{height:5em}#artist h2{font-size:32px}.card canvas{width:min(100%,32vh)}.sound{margin-top:12px;padding:10px}main .title{margin:12px 0}}
   .brand,.event{display:none} header{background:#e8e5fa}.mode{color:#30285f;margin:auto}nav{min-height:42px}.mode select{padding:6px}
   #gallery{width:min(980px,94vw);padding:20px 26px;max-height:96vh}#gallery .rounds{margin:10px 0}#gallery .title h2{font-size:28px}#gallery #premise{font-size:clamp(18px,2vw,26px)}#sketches canvas{width:min(100%,18vh)}#gallery .foot{margin:8px 0}
   #blindSheet{max-height:16vh;object-fit:contain}#blindReply{font-size:24px}#blind[open] ~ .foot{display:none}
   @media(max-height:675px) and (min-width:850px){#gallery{padding:14px 24px}#gallery button,#gallery select{padding:8px 12px}#gallery #premise{font-size:20px;margin:.25em 0}#gallery .title h2{font-size:23px}#sketches canvas{max-height:15vh}#sketches>div{padding:6px}#sketches{margin-top:6px}#blind{margin:6px 0}#gallery .foot{margin:5px 0}}
   </style>`);
   if(name==='games')doc=doc.replace('</html>',`<script>
    const catIndex=DATA.games.findIndex(g=>g.plan.names.A==='Cat');
    [DATA.games[0],DATA.games[catIndex]]=[DATA.games[catIndex],DATA.games[0]];
    DATA.games.forEach((game,i)=>round.options[i].text=game.label);
    selectRound(0);$('examples').click();
    $('galleryTitle').textContent='Sketch Arcade';
    $('exitGallery').textContent='Studio';
    $('openSaved').textContent='Play saved game';
    $('nextRound').textContent='Next game';
    $('blind').ontoggle=()=>{if($('blind').open) $('blindReply').scrollIntoView({block:'end'})};
    $('revealCast').click();
   <\/script></html>`);
   if(name==='studio'){
     doc=doc.replace('▶ Try the diner example','Use sample voice live')
       .replace('▶ Replay an idea','Replay voice')
       .replace('Could not get the idea. Check audio and the local server, or type a theme.', 'Voice unavailable. Choose Replay voice above or type an idea.');
     if(fresh)doc=doc.replace('</html>','<script>$("ask").click()<\/script></html>');
     else doc=doc.replace('</html>',`<script>
       const caption='“Invent three goofy characters for an underwater diner.”';
       $('castReplay').onclick=async()=>{
         if(busy)return;
         sound.pause();lock(true);
         const line=document.createElement('div');
         line.setAttribute('role','status');
         line.style.cssText='position:fixed;inset:0;background:#2d276e;color:white;padding:7vw;display:grid;align-content:center;gap:1em;font:600 clamp(25px,4vw,76px)/1.2 Inter;z-index:12';
         const label=document.createElement('small');
         label.style.cssText='font-size:.5em;color:#8df3d5';
         label.textContent='Synthetic voice · Recorded Gemma 4 E2B response';
         line.append(label,caption);
         document.body.append(line);
         try{
           await example(DATA.cast.wav).catch(()=>new Promise(resolve=>setTimeout(resolve,4000)));
           line.remove();
           const cast=DATA.cast.plan;
           await illustrate(cast.names,cast.trace,cast);
         }finally{line.remove();lock(false);$('mode').disabled=true}
       };
       ${auto?"$('castReplay').click();":""}
     <\/script></html>`);
   }
 }else{
   doc=doc.replace('</style>',`header img,header span{display:none}header{padding:.36rem 4vw;background:#e8e5fa;color:#30285f}#source{margin:0 auto 0 0}header button{color:white}.intro{margin:.6rem 0}#bar{margin:.75rem auto} @media(min-width:721px){:root{font-size:clamp(12px,min(1.43vw,2.17vh),26px)}.form{padding:1.4rem}.trace{padding:.8rem 1.35rem}} </style>`);
   if(auto)doc=doc.replace('</html>','<script>byId("start").click()<\/script></html>')
 }
 main.innerHTML=`<iframe title="${chapters[page]}" allow="microphone"></iframe>`;
 main.firstChild.srcdoc=doc
}
async function send(url,obj){
 const r=await fetch(url,{method:'POST',body:JSON.stringify(obj),headers:{'Content-Type':'application/json'}});
 if(!r.ok)throw Error();return r.json()
}
const rows=D.rows['E2B-together'], labels=['All routes open','River down','Hill down','Park down','Only Park','Only Hill','Only River','All down'];
let race={n:0,runs:[]};
function newRace(n){race={n,vote:null,runs:[],source:'',error:false,busy:false,shown:false};render()}
function raceView(){
 const {n,vote,runs,busy,error,source,shown}=race, b=Math.floor(n/8),i=n%8;
 const routes=D.maps[b],key=D.keys[b][i],closed=D.notes[i][1],first=runs[0],a=first?.raw;
 const tracks=Object.entries(routes).map(([k,[x,y]])=>`<div class="route"><b>${k}</b><div class="track"><i class="${k===key?'best':''} ${closed.includes(k)?'down':''}" style="--speed:${(x+y)*.095}s"></i></div><span>${closed.includes(k)?'Closed':`${x} + ${y} = ${x+y} ms`}</span></div>`).join('');
 return wrap(`<div class="line"><h2>Which route wins?</h2><div class="row"><select id="map" aria-label="Diagram">${[0,1].map(z=>option(z,'Map '+(z+1),z===b)).join('')}</select><select id="note" aria-label="Voice message">${labels.map((l,n)=>option(n,`Message ${n+1}`,i===n)).join('')}</select></div></div>
 <div class="split race"><div><img class="board" src="${D.boards[b]}" alt="${Object.entries(routes).map(([k,t])=>k+' '+t.join(' plus ')).join(', ')}">
 ${shown?`<div class="races">${tracks}</div>`:''}</div>
 <div class="stack">
 <div class="line"><span class="tag">Network update &nbsp; · &nbsp; Synthetic voice</span>${btn('▶ Listen','listen')}</div>
 <blockquote class="question">“${D.notes[i][0]}”</blockquote>
 ${runs.length?'':'<p>Add the two delays on each open route. Vote for the fastest.</p>'}
 <div class="row">${['River','Hill','Park','None'].map(k=>choice(k,'vote:'+k,vote===k)).join('')}</div>
 ${busy?'<p role="status">Gemma is looking at the map and listening on this laptop…</p>':`<div class="row">${live?btn(source?.startsWith('Live')&&runs.length&&runs.length<5?'Ask again live':'Ask Gemma live','run','primary'):''}${btn('Recorded pick','one',live?'':'primary')}${btn('Five recorded tries','five')}</div>`}
 ${error?'<p role="alert">Live request unavailable. Choose a recorded pick.</p>':''}
 ${runs.length?`<div class="pad stack"><div class="line"><b>${source}</b><small>${runs.length===1?first.ms+' ms':'Same inputs · different seeds'}</small></div>
 <div class="picks">${runs.map(t=>`<b class="${shown?(t.correct?'good':'bad'):'void'}">${t.raw?t.raw[1]:'Invalid'}</b>`).join('')}</div>
 <p>${a?'Reported closed'+(runs.length>1?' on attempt 1':'')+' · '+(a[0].join(', ')||'No routes'):'No usable decision on the first attempt.'}</p>
 ${shown?`<div>${'<b>Answer · '+(key==='None'?'No route':key)+'</b>'} ${vote?'&nbsp; / &nbsp; '+status(vote===key,'Room · '+vote):''}<br>${runs.filter(t=>t.correct).length} of ${runs.length} got the closures and winner right.</div>`:btn('Race the routes','answer','primary')}</div>`:''}
 <div class="row">${btn('Try message 5','park')}${btn('Reset race','reset')}</div>
 </div></div>`)
}
function consistency(){
 const s=rows.raw;
 return wrap(`<div class="tag">Gemma 4 E2B &nbsp; · &nbsp; Recorded map and voice decisions</div>
 <h2>Can an agent be consistently wrong?</h2>
 <p class="question">Two maps, eight messages per map, five attempts each.</p>
 <div class="grid three">${[
 [s.perfect,'Always right','Five identical, correct decisions.','good'],
 [s.wrong_same,'Always wrong','Five identical decisions that missed the goal.','bad'],
 [16-s.consistent,'No valid decision','All five attempts failed the response checks.','void']
 ].map(([n,title,sub,cl])=>`<div class="stat"><div class="big ${cl}">${n} of 16</div><h3>${title}</h3><p>${sub}</p></div>`).join('')}</div>
 <div class="grid">${say(s.consistent+' of 16 cases repeated the same decision','Consistency asks whether the same valid answer came back every time.')}${say(s.hits+' of 80 attempts were correct','Reliability asks how often the whole task succeeded. The closures and the fastest route both had to match.')}</div>
 <p>Would you trust a majority vote if nobody checked the map?</p>`)
}
function sets(n,k,lo=0){
 if(!k)return [[]];let out=[];
 for(let i=lo;i<=n-k;i++)for(let rest of sets(n,k-1,i+1))out.push([i,...rest]);
 return out
}
let k=2, sample=0;
const trials=[['E2B-transcribe',2,'One missed closure','Two requests per attempt. Gemma transcribed the message first.'],['E2B-together',0,'Five identical misses','One request per attempt with the picture and voice together.'],['E4B-previous',10,'Three hits, two misses','One E4B request per attempt with the audio before the instruction.']];
function metric(){
 const [id,n,label,setup]=trials[sample],group=D.rows[id].groups[n],all=sets(5,k);
 const tests=all.map(g=>g.map(i=>group[i].correct)),any=tests.filter(a=>a.some(Boolean)).length,every=tests.filter(a=>a.every(Boolean)).length;
 const unit=id.includes('transcribe')?2:1;
 const score=(title,ex,hits)=>`<div class="stat"><div class="line"><h3>${title}</h3><span class="big">${Math.round(100*hits/all.length)}%</span></div><div class="bar"><b style="width:${100*hits/all.length}%"></b></div><p>${ex} &nbsp;·&nbsp; ${hits} of ${all.length} groups</p></div>`;
 return wrap(`<div class="line"><h2>What does another try buy?</h2><select id="metric" aria-label="Recorded example">${trials.map((t,i)=>option(i,t[2],sample===i)).join('')}</select></div>
 <div><div class="tag">Gemma 4 ${id.split('-')[0]} · Five recorded attempts</div><p>${setup} ${sample===0?'All five picked River. Attempt 3 missed the Hill closure.':`Map ${1+Math.floor(n/8)} · ${D.notes[n%8][0]}`}</p></div>
 <div class="picks">${group.map((t,i)=>`<b class="${t.correct?'good':'bad'}">${i+1} &nbsp; ${t.raw?t.raw[1]:'Invalid'} &nbsp; ${t.correct?'✓':'×'}</b>`).join('')}</div>
 <div class="line"><div class="row"><b>Attempts per group (k)</b>${[1,2,3,4,5].map(v=>choice(v,'k:'+v,k===v)).join('')}</div><b>${k*unit} ${k*unit===1?'request':'requests'} · ${k*unit}¢ if each costs 1¢</b></div>
 <div class="grid">${score('pass@'+k,'At least one correct',any)}${score(`pass<sup>${k}</sup>`,'Every attempt correct',every)}</div>
 <div class="samples" aria-label="All groups of attempts">${all.map(g=>`<div>${g.map(i=>`<span class="${group[i].correct?'hit':'miss'}">${i+1}${group[i].correct?'✓':'×'}</span>`).join(' ')}</div>`).join('')}</div>
 <small>One recorded case. Groups can overlap. The price is hypothetical.</small>
 <h3>Who picks the correct answer?</h3>`)
}


const strategies=['baseline','verify','trim','reuse','limit'];
const tactics=['Trust the reply','Check the agenda','Shorten the prompt','Reuse the choice','Limit eligible sessions'];
let task=2, strategy=0, saved=null, guess='',checking=false;
function agenda(){
 const r=saved?.data, [request,want]=D.tasks[task];
 const session=id=>D.sessions.find(s=>s[0]===id).slice(0,3).join(' · ');
 return wrap(`<div class="line"><h2>Did the right session get saved?</h2>
 <select aria-label="Booking request" id="task">${['Offline agents','Database queries','Accessible forms'].map((t,i)=>option(i,t,i===task)).join('')}</select></div>
 <div class="split"><div class="stack"><div class="tag">Fictional schedule · Room vote</div><div class="schedule">
 ${D.sessions.map(([id,time,name,type])=>choice(`<b>${id}</b><span>${time}</span><span>${name}</span><small>${type}</small>`,'guess:'+id,guess===id).replace('class=""','class="session"')).join('')}</div></div>
 <div class="stack"><blockquote class="question">“${request}”</blockquote>
 <p>Pick a session. The first save gets a confirmation but never reaches the agenda.</p>
 <div class="row"><select id="step" aria-label="Strategy">${tactics.map((t,i)=>option(i,(i+1)+' · '+t,i===strategy)).join('')}</select>
 ${live?btn('Run live','book','primary'):''}${btn('Replay','saved',live?'':'primary')}</div>
 ${checking?'<p>Gemma is picking a session…</p>':!r?say('What would you check first?',saved?'Live request unavailable. Use Replay.':'Is a confirmation enough to tell the attendee they have a seat?'):
 `<div class="pad stack"><div class="line"><b>${saved.label} · ${r.calls} model ${r.calls===1?'call':'calls'}</b><small>${r.tokens} tokens</small></div>
 <p>First choice · ${r.pick} &nbsp; / &nbsp; ${r.attempts} save ${r.attempts===1?'attempt':'attempts'}</p>
 ${status(r.correct,r.agenda.length?'Saved · '+session(r.agenda[0]):'The agenda is empty')}
 <div>Requested · ${session(want)}</div>${guess?status(guess===want,'Room · '+guess):''}</div>
 ${strategy<4?btn('Try “'+tactics[strategy+1]+'”','step','primary'):btn('Start over','again')}`}
 </div></div>`)
}
let cost=0;
function costs(){
 const opts=[['E2B-together','raw','E2B alone'],['E2B-together','checked','E2B + map check'],['E4B-previous','checked','E4B + map, audio first']];
 const tr=opts.slice(0,cost+1).map(([id,field,name],i)=>{
   const d=D.rows[id][field];
   return `<tr class="${i===cost?'chosen':''}"><td>${name}</td><td>${d.hits} / 80</td><td>${d.calls}</td><td>${d.calls_per_hit.toFixed(2)}</td><td>${Math.round(d.mean_ms)} ms</td></tr>`
 }).join('');
 return wrap(`<div class="tag">Packet Race · 16 cases × 5 attempts · Recorded on a 48 GB Mac</div><h2>Which setup would you choose with 800 ms?</h2>
 <p>Each decision needs both the right closures and the fastest open route.</p>
 <table><thead><tr><th>Setup</th><th>Correct</th><th>Calls</th><th>Calls per success</th><th>Mean time</th></tr></thead><tbody>${tr}</tbody></table>
 ${[say('Can we fix the route without asking again?','Keep Gemma’s list of closed routes. Use a human-checked map to add both delays and pick the fastest open route.'),say('30 more correct decisions. Zero new calls.','The same 80 outputs now give 65 correct decisions. Ten responses were unusable and five got the closures wrong. Adding delays can’t fix either problem.'),say('Which errors are worth the extra wait?','E4B with a different input order and the map check got 77 right. Its mean request time exceeded 800 ms. Averages do not guarantee a deadline.')][cost]}
 <div class="line">${btn(['Check the map','Allow more time','Reset comparison'][cost],'cost','primary')}<small>Local request time excludes map review. Dollar savings were not measured.</small></div>`)
}
function closeView(){
 return hero(`<div class="tag">Discussion</div>
 <h1>What can you <strong>check</strong><br>before you retry?</h1>
 <p>Measure the cost per correct result. Check the evidence before acting.</p>
 <div class="row">${link(repo,'Get the demos on GitHub')}${btn('Bonus booking demo','go:agenda','ghost')}</div>`)
}
function render(){
 const html=routes[ids[page]][1]();
 if(typeof html==='string')main.innerHTML=html;
}
function go(n){
 if(n<0||n>=chapters.length)return;
 if(n===0){cost=0;strategy=0;task=2;guess='';saved=null;k=2;sample=0;race={n:0,runs:[]}}
 version++;audio?.pause();page=n;race.busy=false;checking=false;
 const name=ids[n], last=name==='end'||name==='agenda';
 $('restore').hidden=true;
 $('prev').disabled=n===0;$('next').textContent=last?'Start over':chapters[n+1];
 $('chapters').value=n;
 $('track').innerHTML=chapters.slice(0,-1).map((_,i)=>`<b class="${i===n?'here':i<n?'past':''}"></b>`).join('');
 $('openLocal').href=localOrigin+'/#'+name;
 $('stock').hidden=!['arcade','studio','race','receipt','agenda'].includes(name);
 $('stock').textContent=({arcade:'Replay cat',studio:'Replay voice',race:'Replay race',receipt:'Replay form',agenda:'Replay booking'})[name]||'Replay';
 if(location.hash!=='#'+name)try{history.replaceState(null,'','#'+name)}catch{}
 render();main.scrollTop=0
}
function stock(){
 const name=ids[page];
 if(name==='agenda')return book(false);
 if(name==='race'){
  const vote=race.vote;newRace(race.n);race.vote=vote;
  race.runs=rows.groups[race.n].slice(0,5);
  race.source='Recorded · Gemma 4 E2B';race.shown=true;render();
  audio?.pause();audio=new Audio(D.clips[race.n%8]);audio.play().catch(()=>{});
  return;
 }
 embedded(name==='arcade'?'games':name,true)
}
async function book(useLive){
 const token=++version, step=strategies[strategy];checking=true;saved=null;render();
 try{
   const data=useLive?await send('/book',{n:task,step}):D.bookings[task][step];
   if(token===version)saved={label:useLive?'Live':'Recorded',data}
 }catch{if(token===version)saved={}}
 finally{if(token===version){checking=false;render()}}
}
main.addEventListener('click',async e=>{
 const trigger=e.target.closest('[data-act]');if(!trigger)return;
 const [act,v]=trigger.dataset.act.split(':');
 switch(act){
  case 'go':return go(ids.indexOf(v));
  case 'listen':audio?.pause();audio=new Audio(D.clips[race.n%8]);return audio.play().catch(()=>trigger.textContent='Use the transcript');
  case 'vote':race.vote=v;break;
  case 'reset':return newRace(race.n);
  case 'park':audio?.pause();return newRace(4);
  case 'run':{
    const ref=race,token=++version;ref.busy=true;ref.shown=ref.error=false;
    if(ref.source!=='Live · Gemma 4 E2B'||ref.runs.length>=5)ref.runs=[];
    ref.source='Live · Gemma 4 E2B';render();
    try{const turn=await send('/race',{n:ref.n,attempt:ref.runs.length+1});if(token===version)ref.runs.push(turn)}
    catch{ref.error=true}finally{ref.busy=false}
    if(token!==version||ref!==race)return;
    break}
  case 'one':case 'five':race.runs=rows.groups[race.n].slice(0,act==='one'?1:5);race.source='Recorded · Gemma 4 E2B';race.shown=race.error=false;break;
  case 'answer':race.shown=true;break;
  case 'k':k=+v;break;
  case 'guess':guess=v;break;
  case 'book':case 'saved':return book(act==='book');
  case 'step':strategy++;return book(saved.label==='Live');
  case 'again':strategy=0;saved=null;guess='';break;
  case 'cost':cost=(cost+1)%3;break;
 }
 render()
});
main.addEventListener('change',e=>{
 const el=e.target,v=+el.value;
 if(el.id==='note'||el.id==='map'){audio?.pause();return newRace(el.id==='note'?8*Math.floor(race.n/8)+v:8*v+race.n%8)}
 if(el.id==='metric'){sample=v;render()}
 if(el.id==='step'||el.id==='task'){
  version++;checking=false;saved=null;
  if(el.id==='task'){task=v;guess='';strategy=0}else strategy=v;
  render()
 }
});
// Voice is part of cue 3. Booking stays outside the presentation.
const cueNumbers=['00','01','02','03','03b','04','05','06','07','08','09','10','11'];
$('chapters').innerHTML=chapters.map((t,i)=>option(i,(cueNumbers[i]?cueNumbers[i]+'  ·  ':'')+t,false)).join('');
$('chapters').onchange=e=>go(+e.target.value);$('next').onclick=()=>go(page>=ids.indexOf('end')?0:page+1);
$('prev').onclick=()=>go(page-1);
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{$('full').textContent='Use browser full screen'}};
document.onfullscreenchange=()=>$('full').textContent=document.fullscreenElement?'Exit full screen':'Full screen';
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey||e.repeat||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
 if(['ArrowRight','PageDown','ArrowLeft','PageUp'].includes(e.key)){
  e.preventDefault();if(['ArrowRight','PageDown'].includes(e.key))$('next').click();else go(page-1)
 }
});
$('stock').onclick=stock;
$('restore').onclick=()=>go(page);
$('local').hidden=onLaptop;
$('local').onclick=()=>$('handoff').showModal();
function route(){go(Math.max(0,ids.indexOf(location.hash.slice(1))))}
async function start(){
 if(onLaptop){
  const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),3000);
  try{
   const info=await (await fetch('/status',{signal:controller.signal})).json();
   if(info.show==='DevFest'&&info.live){
    live=true;$('health').textContent='Local Gemma available';$('health').classList.add('up')
   }
  }catch{}finally{clearTimeout(timer)}
 }
 route();window.addEventListener('hashchange',route);
}
start();
