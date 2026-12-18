// Replays use their own canvases, leaving the studio and its undo history alone.
const gallery = $('gallery'), round = $('round');
let selectedGame;
DATA.games.forEach((game,i) => round.add(new Option((i+1)+' / '+DATA.games.length+' · '+game.label,i)));

function selectRound(i) {
  round.selectedIndex = i;
  const run = DATA.games[i];
  $('prevRound').disabled = i === 0;
  $('nextRound').disabled = i === DATA.games.length-1;
  $('premise').textContent = run.idea;
  $('premise').lang = /[\u0900-\u097f]/.test(run.idea) ? 'ne' : 'en';
  $('answer').hidden = true;
  $('reveal').hidden = false;
  $('blind').open = false;
  $('editCopy').hidden = !live();
  $('sketches').replaceChildren();
  gallery.scrollTop = 0;
}
$('examples').onclick = () => {
  sound.pause();
  selectRound(round.selectedIndex);
  gallery.showModal();
};
$('exitGallery').onclick = () => gallery.close();
round.onchange = () => selectRound(round.selectedIndex);
$('prevRound').onclick = () => selectRound(round.selectedIndex-1);
$('nextRound').onclick = () => selectRound(round.selectedIndex+1);
$('editCopy').onclick = () => {
  gallery.close();
  $('idea').value = DATA.games[round.selectedIndex].idea;
  $('ask').click();
  $('idea').focus();
};

$('revealCast').onclick = async () => {
  const i = round.selectedIndex, run = DATA.games[i], {names,title,trace} = run.plan;
  const calls = [['Interpret the idea',trace], ...letters.map(k=>[k+' · '+names[k],run[k].trace])];
  const ms = calls.reduce((total, [,t])=>total+t.ms,0);
  const cards = letters.map((k,j)=>{
    const box = document.createElement('div'), canvas = document.createElement('canvas');
    const role = document.createElement('b'), name = document.createElement('strong');
    role.textContent = ['You','Catch','Dodge'][j];
    name.textContent = names[k];
    canvas.width = canvas.height = 480;
    box.append(role,canvas,name);
    $('sketches').append(box);
    return canvas;
  });
  const replay = {cards,calls,ms,game:{...names,title,player:'A',target:'B',threat:'C',win:3}};
  selectedGame = replay;
  $('comparison').hidden = i === 0 || DATA.games[i-1].png !== run.png;
  $('comparison').textContent = 'The picture is identical to the previous round, down to the last pixel.';
  $('recordTime').textContent = '4 recorded calls · '+(ms/1000).toFixed(2)+' s';
  $('blindSheet').src = 'data:image/png;base64,'+run.png;
  $('blindPrompt').textContent = run.read.prompt;
  $('blindReply').textContent = '“'+run.read.response.choices[0].message.content+'” · '+run.read.ms+' ms recorded';
  $('reveal').hidden = true;
  $('answer').hidden = false;
  $('openSaved').disabled = true;
  const duration = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 950;
  await Promise.all(cards.map((canvas,j)=>plot(canvas,run[letters[j]].paths,duration)));
  if (selectedGame === replay) $('openSaved').disabled = false;
};
$('openSaved').onclick = () => {
  gallery.close();
  showGame(selectedGame.game,selectedGame.ms,true,selectedGame);
};
if (location.hash === '#examples') $('examples').click();
