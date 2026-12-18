// A fixed, local game. The model supplies data, never executable code.
function arcade(canvas, launch, pause) {
  const ctx = canvas.getContext('2d');
  const sky = ctx.createLinearGradient(0,0,0,620);
  sky.addColorStop(0,'#1d1a48'); sky.addColorStop(1,'#5041a0');
  const colors = {player:'#ffda63', target:'#78f8cb', threat:'#ff899a'};
  const keys = new Set();
  let state = 'off', sprites, goal, items, sparks, x, aim, score, lives, flash;
  let elapsed, due, count, frame, last, lean;
  function setState(next) {
    state = next;
    keys.clear();
    aim = null;
    launch.hidden = state === 'playing';
    pause.disabled = state !== 'playing';
    launch.textContent = {ready:'Play now →', paused:'Resume →', won:'Play again', lost:'Try again'}[state] || '';
  }
  function reset() {
    items = []; sparks = []; x = 500; lean = score = flash = elapsed = due = count = 0; lives = 3;
  }
  function open(images, win) {
    cancelAnimationFrame(frame);
    sprites = images; goal = win;
    reset(); setState('ready');
    last = performance.now(); frame = requestAnimationFrame(draw);
  }
  function close() { cancelAnimationFrame(frame); setState('off'); }
  function start() {
    if (state === 'won' || state === 'lost') reset();
    setState('playing');
  }
  function stop() { if (state === 'playing') setState('paused'); }
  launch.onclick = start;
  pause.onclick = stop;
  window.addEventListener('blur', stop);
  window.addEventListener('keydown', e => {
    if (state === 'off' || document.querySelector('dialog[open]')) return;
    if (e.code === 'Space' && !e.repeat && e.target.tagName !== 'BUTTON') {
      e.preventDefault();
      if (state === 'playing') stop(); else start();
    }
    if (!['ArrowLeft','ArrowRight','KeyA','KeyD'].includes(e.code)) return;
    e.preventDefault();
    if (state === 'ready') start();
    aim = null; keys.add(e.code);
  });
  window.addEventListener('keyup', e => keys.delete(e.code));
  function pointer(e) {
    const box = canvas.getBoundingClientRect();
    aim = 1000*(e.clientX-box.left)/box.width;
  }
  canvas.onpointerdown = e => {
    if (state === 'ready') start();
    canvas.setPointerCapture(e.pointerId); pointer(e);
  };
  canvas.onpointermove = e => { if (canvas.hasPointerCapture(e.pointerId)) pointer(e); };

  function tick(dt) {
    elapsed += dt;
    const right = keys.has('ArrowRight') || keys.has('KeyD');
    const left = keys.has('ArrowLeft') || keys.has('KeyA');
    const dir = aim === null ? Number(right)-Number(left) : Math.max(-1,Math.min(1,(aim-x)/28));
    x = Math.max(54,Math.min(946,x + dir * 700 * dt));
    lean += (dir*.19 - lean)*Math.min(1,dt*11);
    flash = Math.max(0, flash-dt);
    if (elapsed >= due) {
      const role = count % 2 ? 'threat' : 'target';
      const start = count === 0 ? 500 : 72 + Math.random()*856;
      items.push({role,x:start,y:-45,v:185+Math.min(100,elapsed*4),angle:Math.random()*6});
      count++; due = elapsed + Math.max(.68,1.08 - elapsed*.015);
    }
    for (const item of items) {
      item.y += dt*item.v; item.angle += dt*3;
      if (Math.hypot(x-item.x,535-item.y) > 78) continue;
      item.hit = true;
      for(let j=0;j<20;j++) {
        const a = j*Math.PI/10;
        sparks.push({x:item.x,y:item.y,vx:180*Math.cos(a),vy:200*Math.sin(a),life:.48,color:colors[item.role]});
      }
      if (item.role === 'target') score++;
      else { lives--; flash = .24; }
      if (!lives || score >= goal) { setState(lives ? 'won' : 'lost'); break; }
    }
    items = items.filter(i=> !i.hit && i.y<675);
  }
  function ball(cx,cy,r,color) {
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(cx,cy,r,0,Math.PI*2); ctx.fill();
  }
  function sprite(role,cx,cy,r,angle) {
    ctx.save(); ctx.translate(cx,cy); ctx.rotate(angle);
    ball(0,6,r+2,'#17153f88');
    ball(0,0,r,colors[role]); ball(0,0,r-7,'white');
    ctx.drawImage(sprites[role],-r*.83,-r*.83,r*1.66,r*1.66);
    ctx.restore();
  }
  function label(s,cx,cy,size,color='white') {
    ctx.font = 'bold '+size+'px Inter, sans-serif'; ctx.textAlign = 'center';
    ctx.fillStyle = color; ctx.fillText(s,cx,cy);
  }
  function draw(now) {
    const dt = Math.min(.04,(now-last)/1000); last = now;
    if (state === 'playing') tick(dt);
    ctx.fillStyle = sky; ctx.fillRect(0,0,1000,620);
    for(let i=0;i<100;i++) {
      ball((i*137)%1000,(i*i*17)%605,1.6+Math.sin(i+now*.002),'#c8c3ff88');
    }
    ctx.fillStyle = '#7060bf';
    ctx.fill(new Path2D('M0 515 L160 375 292 492 435 403 620 540 821 359 1000 497 V620 H0Z'));
    ctx.fillStyle = '#c0b9ff';
    ctx.fill(new Path2D('M103 425 L160 375 219 427 165 403 140 423 144 405 Z M749 424 L821 359 889 411 821 391 790 414 796 395Z'));
    ctx.fillStyle = '#38317c';
    ctx.fill(new Path2D('M0 448 L200 529 318 458 542 560 717 478 839 529 1000 440 V620 H0Z'));
    ctx.fillStyle = '#211d50'; ctx.fillRect(0,581,1000,39);
    ctx.fillStyle = '#9c8bf2'; ctx.fillRect(0,581,1000,5);
    for(const i of items) sprite(i.role,i.x,i.y,43,.2*Math.sin(i.angle));
    sprite('player',x,535,53,lean);
    for (const p of sparks) {
      p.life -= dt; p.x += dt*p.vx; p.y += dt*p.vy; p.vy += 490*dt;
      ball(p.x,p.y,Math.max(0,p.life*12),p.color);
    }
    sparks = sparks.filter(p=>p.life>0);
    if (flash>0) { ctx.fillStyle='#fb467644';ctx.fillRect(0,0,1000,620); }
    ctx.fillStyle='#201c4f';ctx.fillRect(0,0,1000,70);
    label('SCORE   '+score+' / '+goal,128,46,27,colors.target);
    label('♥ '.repeat(lives),902,48,35,colors.threat);
    if (state !== 'playing') {
      if (state === 'ready') {
        sprite('target',200,185+10*Math.sin(now*.003),53,-.2);
        sprite('threat',800,265+8*Math.cos(now*.003),53,.16);
        label('CATCH',200,107,21,colors.target);
        label('DODGE',800,187,21,colors.threat);
        label('YOU',500,462,21,colors.player);
      } else {ctx.fillStyle='#16133aaa';ctx.fillRect(0,70,1000,550);}
      label({ready:'Ready?',paused:'Paused',won:'You did it!',lost:'Game over'}[state],500,237,55);
    }
    frame = requestAnimationFrame(draw);
  }
  return {open, close, stop};
}
