// The idea mode plays Gemma’s cast directly. The separate voice-rule mode sends only pixels and audio to /play.
const letters = [...'ABC'];
const fields = letters.map(k=>$('subject'+k));
const dialog = $('artist');
let pendingPlan, drawingCalls = [], requesting = false;
const hint = $('feedback').textContent;
function feedback(text) { $('feedback').textContent = text; }
function updatePaint() {
  const chosen = fields.filter(f=>f.value.trim()).length;
  $('paint').disabled = requesting || !chosen;
  $('paint').textContent = chosen ? 'Draw '+chosen+(chosen === 1 ? ' card' : ' cards')+' →' : 'Draw cards →';
}
function freeze(yes) {
  requesting = yes;
  for (const control of dialog.querySelectorAll('button,input,textarea')) control.disabled = yes;
  updatePaint();
  updateIdea();
}
async function postDrawing(url, data) {
  const response = await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  if (response.status === 409) throw Error('Gemma is busy in another window. Try again in a moment.');
  if (!response.ok) throw Error('Check the local server and Ollama, or use Recorded replay.');
  return response.json();
}
async function example(wav = DATA.demo['draw.wav']) {
  const clip = new Audio(audioUrl(wav));
  await new Promise((resolve,reject)=>{
    clip.onended = resolve; clip.onerror = reject;
    clip.play().catch(reject);
  });
  return wav;
}
async function listenForArt(sample) {
  if (recorder) return stopRecording();
  freeze(true);
  try {
    feedback(sample ? 'Playing a synthetic English drawing request…' : 'Waiting for the microphone…');
    const wav = sample ? await example() : await capture($('dictate'),()=>feedback('Listening for up to 12 seconds…'));
    feedback('Gemma is matching your words to the cards…');
    const plan = await postDrawing('/plan',{wav});
    if (plan.error) throw Error(plan.error);
    pendingPlan = plan.trace;
    fields.forEach((field,i)=>field.value = plan.names[letters[i]]);
    feedback('Check the assignments. You can edit any box before drawing.');
  } catch (e) {
    feedback(e.name === 'Error' ? e.message : 'Could not hear the request. Try typing it instead.');
  } finally { freeze(false); }
}
$('example').onclick = ()=>listenForArt(true);
$('dictate').onclick = ()=>listenForArt(false);
$('dismiss').onclick = ()=>dialog.close();
dialog.oncancel = e=>{ if (requesting) { e.preventDefault(); stopRecording(); } };
$('subjects').oninput = updatePaint;
$('ask').onclick = async () => {
  sound.pause();
  if (!live()) {
    lock(true);
    try {
      status('Playing the saved drawing request…');
      await example();
      await illustrate(DATA.demo.plan.names,DATA.demo.plan.trace);
    } catch { status('Could not play the recorded drawing.',true); }
    finally { lock(false); }
    return;
  }
  fields.forEach(f=>f.value='');
  pendingPlan = null;
  selectMode(true);
  feedback(hint); freeze(false);
  dialog.showModal();
};
$('subjects').onsubmit = async e => {
  e.preventDefault();
  if (requesting || $('paint').disabled) return;
  const names = Object.fromEntries(letters.map((k,i)=>[k,fields[i].value.trim()]));
  dialog.close();
  lock(true);
  try { await illustrate(names,pendingPlan); }
  finally { lock(false); }
};

async function illustrate(names,plan,cast=null) {
  const chosen = letters.filter(k=>names[k]);
  const errors = [];
  drawingCalls = plan ? [[cast ? 'Interpret the idea' : 'Voice request',plan]] : [];
  if (cast) status(cast.title+' · Drawing the cast…');
  $('failed').hidden = $('drawingLog').hidden = true;
  for (const k of chosen) {
    const canvas = cards[letters.indexOf(k)], card = canvas.parentNode;
    const badge = document.createElement('span');
    badge.className = 'pen-status';
    const role = cast ? ['You','Catch','Dodge'][letters.indexOf(k)]+' · ' : '';
    badge.textContent = role+names[k]+'…'; card.append(badge); card.classList.add('drawing');
    status((live()?'Gemma is drawing ':'Replaying ')+names[k]+' on card '+k+'…');
    try {
      const reply = live() ? await postDrawing('/draw',{name:names[k]}) : (cast ? DATA.cast : DATA.demo)[k];
      if (reply.trace) drawingCalls.push([k+' · '+names[k],reply.trace]);
      if (reply.error) throw Error(reply.error);
      if (live()) saveStroke(canvas);
      await plot(canvas, reply.paths, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1100);
    } catch (e) {
      errors.push(k+' — '+e.message);
    } finally { badge.remove(); card.classList.remove('drawing'); }
  }
  $('drawingLog').hidden = !drawingCalls.length;
  if (errors.length) { status(errors.join(' · '),true); return; }
  if (cast) {
    const ms = drawingCalls.reduce((total, [,trace])=>total+trace.ms,0);
    showGame({...names,title:cast.title,player:'A',target:'B',threat:'C',win:3},ms,true);
    return;
  }
  const demo = letters.every(k=>names[k].toLowerCase() === DATA.demo.plan.names[k]);
  if (demo) {
    $('voice').options[5].hidden = false;
    $('voice').value = '5'; changeNote();
  }
  const summary = drawingCalls.length+(live()?' local':' recorded')+' drawing call'+(drawingCalls.length===1?'':'s');
  status(summary+' · '+(demo ? (live() ? 'Star catcher is ready. Play the rules or record your own.' : 'Star catcher is ready. Replay the game below.') :
    'Check the drawings, then press Record to give the game its rules.'));
}
$('drawingLog').onclick = $('castCalls').onclick = () => {
  game.stop(); sound.pause();
  const calls = playingExample ? playingExample.calls : drawingCalls;
  $('count').textContent = (live() && !playingExample?'Live':'Recorded')+' · Gemma 4 E2B · '+calls.length+
    ' calls. The browser draws the shapes Gemma wrote. '+(calls[0][0] === 'Interpret the idea' ?
      'Gemma chooses the cast and title. The game uses the three assigned roles and a fixed goal of three.' :
      'The separate game request gets the picture and voice with the game prompt.');
  $('calls').replaceChildren();
  for (const [label,trace] of calls) {
    const details = document.createElement('details'), title = document.createElement('summary');
    const code = document.createElement('pre');
    title.textContent = label+' · '+(trace.ms/1000).toFixed(2)+' s';
    const message = trace.response.choices[0].message;
    code.textContent = 'PROMPT\n'+trace.prompt+'\n\nREPLY\n'+(message.content || JSON.stringify(message.tool_calls,null,2));
    details.append(title,code); $('calls').append(details);
  }
  $('history').showModal();
  $('history').scrollTop = 0;
};
$('hideHistory').onclick = ()=>$('history').close();

const ideaHint = $('ideaStatus').textContent;
function updateIdea() {
  $('createCast').disabled = requesting || !$('idea').value.trim();
  $('promptsText').textContent = ($('ideaPane').hidden ? DATA.prompts.exact :
    DATA.prompts.idea + ($('idea').value.trim() ? '\nIdea: '+$('idea').value.trim() : '')) +
    '\n\nONE DRAWING CALL PER CARD\n'+DATA.prompts.pen+'[subject for this card]';
}
function selectMode(idea) {
  $('ideaPane').hidden = !idea;
  $('exactPane').hidden = idea;
  $('ideaTab').setAttribute('aria-pressed', String(idea));
  $('exactTab').setAttribute('aria-pressed', String(!idea));
  $('ideaStatus').textContent = ideaHint;
  $('prompts').open = false;
  updateIdea();
}
$('ideaTab').onclick = ()=>selectMode(true);
$('exactTab').onclick = ()=>selectMode(false);
$('idea').oninput = updateIdea;

async function invent(source) {
  if (recorder) return stopRecording();
  if (requesting) return;
  const report = text => {
    if (dialog.open) $('ideaStatus').textContent = text;
    else status(text);
  };
  sound.pause(); freeze(true); lock(true);
  try {
    let input;
    if (source === 'text') {
      input = {text:$('idea').value.trim()};
    } else if (source === 'mic') {
      report('Waiting for the microphone…');
      input = {wav:await capture($('speakIdea'),()=>report('Describe a game in up to 12 seconds.'))};
    } else {
      report('Playing the synthetic voice example…');
      input = {wav:await example(DATA.cast.wav)};
    }
    report('Gemma is inventing a cast…');
    const cast = live() ? await postDrawing('/invent',input) : DATA.cast.plan;
    if (cast.error) throw Error(cast.error);
    dialog.close();
    await illustrate(cast.names,cast.trace,cast);
  } catch (e) {
    report(e.name === 'Error' ? e.message : 'Could not get the idea. Check audio and the local server, or type a theme.');
  } finally {
    freeze(false); lock(false);
    $('mode').disabled = !DATA.live || !$('stage').hidden;
  }
}
$('ideaForm').onsubmit = e => { e.preventDefault(); if (!$('createCast').disabled) invent('text'); };
$('speakIdea').onclick = ()=>invent('mic');
$('tryIdea').onclick = $('castReplay').onclick = ()=>invent('example');
