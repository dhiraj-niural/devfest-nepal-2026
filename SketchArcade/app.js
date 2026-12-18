const $ = id => document.getElementById(id);
const game = arcade($('arena'), $('launch'), $('pause'));
const sound = new Audio();
const cards = [];
const histories = new Map();
let busy = false, saved, custom, recorder, note, previous, announced = false;
const live = () => $('mode').value === 'live';

function status(text, error=false) {
  $('status').textContent = text;
  $('status').classList.toggle('error',error);
}
function lock(value) {
  busy = value;
  for(const el of document.querySelectorAll('#studio button, select')) el.disabled = value;
  if (!DATA.live) $('mode').disabled = true;
  for(const c of cards) c.style.pointerEvents = value || !live() ? 'none' : '';
}
function clear(c) { c.getContext('2d').clearRect(0,0,c.width,c.height); }
function saveStroke(c) {
  const undo = histories.get(c);
  if (undo.length >= 16) undo.shift();
  undo.push(c.getContext('2d').getImageData(0,0,c.width,c.height));
}
function drawCard(letter) {
  const card = document.createElement('div');
  card.className = 'card';
  card.innerHTML = '<b>'+letter+'</b><canvas width="480" height="480" aria-label="Sketch '+letter+'"></canvas>'+
    '<div class="tools"><button>Undo</button><button>Clear</button></div>';
  const c = card.querySelector('canvas'), ctx = c.getContext('2d',{willReadFrequently:true});
  histories.set(c,[]);
  const [undo, erase] = card.querySelectorAll('button');
  undo.onclick = () => {
    const image = histories.get(c).pop();
    if (image) ctx.putImageData(image,0,0);
  };
  erase.onclick = () => { saveStroke(c); clear(c); };
  const point = e => {
    const rect = c.getBoundingClientRect();
    return [480*(e.clientX-rect.left)/rect.width,480*(e.clientY-rect.top)/rect.height];
  };
  ctx.strokeStyle = '#262153'; ctx.lineWidth = 12; ctx.lineJoin = ctx.lineCap = 'round';
  c.onpointerdown = e => {
    if (busy || !live() || !e.isPrimary) return;
    saveStroke(c); c.setPointerCapture(e.pointerId);
    const [x,y] = point(e);
    ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+.1,y); ctx.stroke();
  };
  c.onpointermove = e => {
    if (busy || !c.hasPointerCapture(e.pointerId)) return;
    ctx.lineTo(...point(e)); ctx.stroke();
  };
  cards.push(c); $('cards').append(card);
}
for (const letter of 'ABC') drawCard(letter);
function samples() {
  cards.forEach((c,i) => { clear(c); paintSample(c,i); histories.set(c,[]); });
}
$('reset').onclick = () => {
  samples(); $('voice').value = '0'; changeNote(); $('drawingLog').hidden = true;
};
$('shuffle').onclick = () => {
  const images = cards.map(c=>c.getContext('2d').getImageData(0,0,480,480));
  const orders = ['021','102','120','201','210'];
  const order = orders[Math.floor(Math.random()*orders.length)];
  cards.forEach((c,i)=>{saveStroke(c);c.getContext('2d').putImageData(images[+order[i]],0,0);});
};
function changeMode() {
  document.body.classList.toggle('replay',!live());
  $('drawingLog').hidden = true;
  $('castReplay').hidden = live();
  $('ask').textContent = live() ? '✦ Draw with Gemma' : '▶ Replay drawing';
  $('hint').textContent = live() ? 'Draw or ask Gemma. Then say what to catch and dodge.' :
    'Play a recorded Gemma response with the original sketches and voice.';
  $('run').textContent = live() ? 'Build my game →' : 'Replay game →';
  $('failed').hidden = true;
  if (!live()) {
    previous = {
      drawings:cards.map(c=>c.getContext('2d').getImageData(0,0,480,480)),
      undo:cards.map(c=>histories.get(c)),
      voice:$('voice').value, demoHidden:$('voice').options[5].hidden
    };
    samples();
    if (+$('voice').value >= 4) $('voice').value = '0';
    $('voice').options[5].hidden = true;
  } else if (previous) {
    cards.forEach((c,i)=>{
      c.getContext('2d').putImageData(previous.drawings[i],0,0);
      histories.set(c,previous.undo[i]);
    });
    $('voice').options[5].hidden = previous.demoHidden;
    $('voice').value = previous.voice;
    previous = null;
  }
  $('voice').options[4].hidden = !custom || !live();
  changeNote(); lock(false);
}
function audioUrl(wav) { return 'data:audio/wav;base64,'+wav; }
function changeNote() {
  sound.pause(); announced = false;
  const choice = $('voice').value;
  note = choice === '4' ? {wav:custom} : choice === '5' ?
    {wav:DATA.demo['game.wav'], ...DATA.demo.play} : DATA.notes[+choice];
  sound.src = audioUrl(note.wav);
  const pcm = new Int16Array(Uint8Array.from(atob(note.wav), c=>c.charCodeAt(0)).buffer,44);
  $('duration').textContent = (pcm.length/16000).toFixed(1)+' s';
  $('wave').replaceChildren();
  const step = Math.floor(pcm.length / 56);
  for(let i=0;i<56;i++) {
    const peak = pcm.subarray(i*step,(i+1)*step).reduce((mx,v)=>Math.max(mx,Math.abs(v)),0);
    const bar = document.createElement('i');
    bar.style.height = Math.max(8,Math.sqrt(peak/32768)*100)+'%';
    $('wave').append(bar);
  }
  status((note.wav === custom ? 'Your recording' : 'Synthetic English voice')+
    (live() ? '   ·   Say a goal from 1 to 9. One local request sends the picture and sound together.' :
              '   ·   Saved run on a 48 GB Mac. No model runs during replay.'));
}
sound.ontimeupdate = () => [...$('wave').children].forEach((b,i)=>
  b.classList.toggle('lit',i/56 < sound.currentTime/sound.duration));
sound.onplay = () => { $('listen').textContent = 'Ⅱ'; $('listen').ariaLabel = 'Pause voice note'; };
sound.onpause = () => { $('listen').textContent = '▶'; $('listen').ariaLabel = 'Play voice note'; };
sound.onended = () => { announced = true; };
$('listen').onclick = () => sound.paused ? sound.play().catch(()=>status('Could not play the note.',true)) : sound.pause();
$('voice').onchange = () => {
  if (!live()) {
    if ($('voice').value === '5') cards.forEach((c,i)=>plot(c,DATA.demo['ABC'[i]].paths,0));
    else samples();
  }
  changeNote();
};
$('mode').onchange = changeMode;
if (!DATA.live) { $('mode').value = 'replay'; $('mode').disabled = true; $('mode').options[0].remove(); }
samples(); changeMode();

async function encodeRecording(chunks) {
  const ctx = new AudioContext({sampleRate:16000});
  let samples;
  try { samples = (await ctx.decodeAudioData(await new Blob(chunks).arrayBuffer())).getChannelData(0); }
  finally { await ctx.close(); }
  if (samples.length < 5000) throw Error('Speak for at least one second.');
  const length = Math.min(samples.length,192000), buf = new ArrayBuffer(44+length*2), v = new DataView(buf);
  const str = (p,s) => [...s].forEach((c,i)=>v.setUint8(p+i,c.charCodeAt(0)));
  const u32 = (p,n) => v.setUint32(p,n,true), u16 = (p,n) => v.setUint16(p,n,true);
  str(0,'RIFF'); u32(4,36+length*2); str(8,'WAVEfmt '); u32(16,16); u16(20,1); u16(22,1);
  u32(24,16000); u32(28,32000); u16(32,2); u16(34,16); str(36,'data'); u32(40,length*2);
  for(let i=0;i<length;i++) v.setInt16(44+2*i,Math.max(-1,Math.min(1,samples[i]))*32767,true);
  const url = await new Promise((resolve,reject)=>{
    const reader = new FileReader();
    reader.onload = ()=>resolve(reader.result); reader.onerror = reject;
    reader.readAsDataURL(new Blob([buf]));
  });
  return url.split(',')[1];
}
async function capture(button, started) {
  const caption = button.textContent;
  const stream = await navigator.mediaDevices.getUserMedia({audio:true});
  let timer;
  try {
    const chunks = [];
    recorder = new MediaRecorder(stream);
    const stopped = new Promise((resolve,reject) => {
      recorder.ondataavailable = e => chunks.push(e.data);
      recorder.onstop = resolve;
      recorder.onerror = reject;
    });
    recorder.start();
    timer = setTimeout(stopRecording,12000);
    button.disabled = false; button.classList.add('active'); button.textContent = '■ Stop';
    started();
    await stopped;
    button.disabled = true;
    return encodeRecording(chunks);
  } finally {
    clearTimeout(timer);
    stream.getTracks().forEach(t=>t.stop());
    recorder = null; button.classList.remove('active'); button.textContent = caption;
  }
}
function stopRecording() { if (recorder?.state === 'recording') recorder.stop(); }
$('mic').onclick = async () => {
  if (recorder) return stopRecording();
  sound.pause(); lock(true);
  try {
    custom = await capture($('mic'),()=>status('Recording up to 12 seconds. “I’m the … Catch three … Dodge the …”'));
    $('voice').options[4].hidden = false; $('voice').value = '4'; changeNote();
  } catch { status('Could not record. Pick a sample voice or allow microphone access.',true); }
  finally { lock(false); }
};

let playingExample = null;
function showGame(g, ms, cast=false, example=null) {
  playingExample = example;
  $('back').textContent = example ? '← Saved games' : '← Change the rules';
  $('mode').hidden = !!example;
  $('mode').disabled = true;
  const images = {};
  $('roles').replaceChildren();
  for (const [role, label] of [['player','You'],['target','Catch'],['threat','Dodge']]) {
    const id = g[role], c = (example ? example.cards : cards)['ABC'.indexOf(id)];
    images[role] = c;
    const row = document.createElement('div'), image = new Image(), name = document.createElement('strong');
    image.src = c.toDataURL(); image.alt = id;
    name.textContent = g[id]; row.className = 'role'; row.append(image,label,name); $('roles').append(row);
  }
  $('castCalls').hidden = !cast;
  $('inspect').hidden = cast;
  $('gameSource').textContent = example ? 'SAVED GAME · GEMMA 4 E2B' : cast ? 'GEMMA’S GAME' : 'GEMMA HEARD';
  $('mission').textContent = cast ? g.title : 'Catch '+g.win+' · Dodge the '+g[g.threat].toLowerCase();
  $('quote').textContent = cast ? 'Catch three to win. Dodge the red sketches.' : '“'+g.heard+'”';
  const calls = cast ? (live() && !example ? '4 local calls' : '4 recorded calls') : (live() ? '1 game call' : 'Recorded call');
  $('timing').textContent = calls+'   ·   '+(ms/1000).toFixed(2)+' s   ·   0 calls during play';
  $('studio').hidden = true; $('stage').hidden = false;
  game.open(images,g.win);
  window.scrollTo(0,0);
}
$('run').onclick = async () => {
  $('failed').hidden = true;
  if (live() && cards.some(c=>!c.getContext('2d').getImageData(0,0,480,480).data.some(v=>v))) {
    status('Fill all three cards before you start.',true); return;
  }
  lock(true);
  const caption = $('run').textContent;
  try {
    if (!announced) {
      $('run').textContent = 'Playing note…';
      status('Playing the voice note…');
      await sound.play();
      if (!sound.ended) await new Promise((resolve,reject)=>{
        sound.addEventListener('ended',resolve,{once:true});
        sound.addEventListener('error',()=>reject(Error('Audio playback failed.')),{once:true});
      });
    } else sound.pause();
    const png = live() ? contactSheet(cards).split(',')[1] : ($('voice').value === '5' ? DATA.demo.sheet : DATA.sheet);
    const wav = note.wav;
    let outcome = note;
    if (live()) {
      $('run').textContent = 'Asking Gemma…';
      status('Gemma 4 E2B is reading the drawing and listening on this laptop…');
      const response = await fetch('/play',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({png,wav})});
      outcome = await response.json();
    }
    if (outcome.trace) saved = {png,wav,trace:outcome.trace,live:live()};
    if (outcome.error) { $('failed').hidden = !outcome.trace; throw Error(outcome.error); }
    showGame(outcome.game,outcome.trace.ms);
  } catch(e) { status(e.message === 'Failed to fetch' ? 'Local server unavailable. Choose Recorded replay.' : e.message,true); }
  finally { $('run').textContent = caption; lock(false); $('mode').disabled = !DATA.live || !$('stage').hidden; }
};
$('back').onclick = () => {
  game.close(); $('stage').hidden = true; $('studio').hidden = false;
  $('mode').disabled = !DATA.live; $('mode').hidden = false;
  if (playingExample) {
    playingExample = null;
    $('gallery').showModal();
    return;
  }
  if (!live() && !$('castCalls').hidden) {
    $('voice').value = '0'; samples(); $('drawingLog').hidden = true;
  }
  changeNote();
};
$('inspect').onclick = $('failed').onclick = () => {
  game.stop(); sound.pause();
  $('source').textContent = (saved.live ? 'Live local inference' : 'Saved inference')+' · Gemma 4 E2B · PNG + WAV in one request';
  $('sheet').src = 'data:image/png;base64,'+saved.png; $('input').src = audioUrl(saved.wav);
  const fn = saved.trace.response.choices?.[0]?.message?.tool_calls?.[0]?.function;
  try { $('args').textContent = fn.name+'('+ JSON.stringify(JSON.parse(fn.arguments),null,2)+')'; }
  catch { $('args').textContent = 'No complete call. Inspect the full response below.'; }
  $('raw').textContent = JSON.stringify({tool:DATA.tool,...saved.trace},null,2);
  $('detail').showModal(); $('detail').scrollTop = 0;
};
$('close').onclick = () => $('detail').close();
$('detail').onclose = () => $('input').pause();
