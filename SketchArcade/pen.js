// The server discards markup. A detached path provides arc length for the moving pen.
function plot(canvas, paths, duration = 1150) {
  const xs = [], ys = [];
  let total = 0;
  const strokes = paths.map(d => {
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', d);
    const length = path.getTotalLength();
    if (!Number.isFinite(length) || length > 5000) throw Error('Invalid stroke length');
    for (let j = 0; j <= 80; j++) {
      const point = path.getPointAtLength(length*j/80);
      xs.push(point.x); ys.push(point.y);
    }
    total += length;
    return {path, length, ink:new Path2D(d)};
  });
  const left = Math.min(...xs), top = Math.min(...ys);
  const width = Math.max(...xs)-left, height = Math.max(...ys)-top;
  const scale = 380 / Math.max(width,height);
  if (!total || !Number.isFinite(scale) || scale > 380) throw Error('Empty sketch');
  const ctx = canvas.getContext('2d'), begin = performance.now();
  return new Promise(resolve => {
    function render(now) {
      const fraction = duration ? Math.min(1,(now-begin)/duration) : 1;
      let remaining = total*fraction;
      ctx.clearRect(0,0,480,480);
      ctx.save();
      ctx.translate(240,240);
      ctx.scale(scale,scale);
      ctx.translate(-left-width/2,-top-height/2);
      ctx.strokeStyle = '#262153'; ctx.lineWidth = 13/scale;
      ctx.lineCap = ctx.lineJoin = 'round';
      for (const stroke of strokes) {
        if (fraction < 1 && remaining < stroke.length) {
          ctx.setLineDash([Math.max(0,remaining),total+1]);
          ctx.stroke(stroke.ink);
          const tip = stroke.path.getPointAtLength(remaining);
          ctx.fillStyle = '#8462ff'; ctx.beginPath();
          ctx.arc(tip.x,tip.y,15/scale,0,2*Math.PI); ctx.fill();
          break;
        }
        ctx.stroke(stroke.ink);
        remaining -= stroke.length;
      }
      ctx.restore();
      if (fraction < 1) requestAnimationFrame(render); else resolve();
    }
    render(begin);
  });
}
