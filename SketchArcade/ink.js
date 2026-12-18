// The sample artwork is just ink. Only pixels leave the drawing surface.
function paintSample(canvas, index) {
  const ctx = canvas.getContext('2d');
  ctx.save();
  ctx.scale(canvas.width/240,canvas.height/240);
  ctx.lineWidth = 7;
  ctx.lineJoin = ctx.lineCap = 'round';
  ctx.strokeStyle = ctx.fillStyle = '#262153';
  const line = d => ctx.stroke(new Path2D(d));
  const fill = d => ctx.fill(new Path2D(d));
  const dot = (x,y,r) => {
    ctx.beginPath(); ctx.arc(x,y,r,0,2*Math.PI); ctx.fill();
  };
  if (index === 0) {
    line('M48 107 Q37 79 42 36 Q62 42 91 70 Q123 61 148 69 Q169 45 195 34 Q202 68 191 103 C232 216 8 225 48 107Z');
    line('M58 75 L57 60 L74 73 M168 73 L182 58 L181 78');
    line('M102 70 l5 16 M121 67 l1 22 M139 70 l-3 14');
    dot(86,118,7); dot(154,117,7);
    fill('M108 134 Q122 129 132 134 L120 145Z');
    line('M120 142 Q110 162 99 147 M120 142 Q132 160 141 146 M69 137 L16 127 M69 149 L19 158 M171 134 L222 121 M171 146 L223 154');
  } else if (index === 1) {
    line('M169 111 C128 49 49 69 20 127 Q78 215 168 137 Q185 158 218 167 L209 123 L221 81 Q192 85 169 111Z');
    line('M87 75 Q110 41 143 50 L133 82 M90 171 Q115 199 135 186 L128 163 M78 84 Q109 120 82 164 M115 107 l-8 12 8 11 M140 109 l-9 11 7 9 M26 134 Q42 139 51 128');
    dot(58,110,7);
  } else {
    line('M60 67 C80 33 159 30 180 65 Q199 110 190 154 C176 213 63 207 51 156 Q44 112 60 67Z');
    fill('M72 53 Q28 44 14 126 Q13 155 44 146 Q65 135 72 53 M165 50 Q214 41 226 131 Q218 155 196 141 Q177 127 165 50');
    dot(88,106,8); dot(150,105,8);
    fill('M101 131 C98 115 143 116 139 130 Q121 159 101 131');
    line('M120 141 Q108 163 88 148 M120 141 Q134 163 150 148 M108 155 C106 189 137 187 135 155 M122 157 L122 165');
  }
  ctx.restore();
}

function contactSheet(cards) {
  const sheet = document.createElement('canvas');
  sheet.width = 960; sheet.height = 380;
  const ctx = sheet.getContext('2d');
  ctx.fillStyle = 'white'; ctx.fillRect(0,0,960,380);
  ctx.fillStyle = '#262153'; ctx.font = 'bold 52px sans-serif';
  ctx.textAlign = 'center';
  cards.forEach((canvas,i) => {
    ctx.drawImage(canvas, i*320+10, 8, 300, 300);
    ctx.fillText('ABC'[i],i*320+160,358);
  });
  return sheet.toDataURL();
}
