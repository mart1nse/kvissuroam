// The car models' number plate picture (kit.js) and a player's own plate (plate.js).
// An Estonian plate: white, black border, blue EU strip with "EST" (or another country's letters: the bus in Finland and
// Latvia). Draws into rect (x,y,w,h).
export function drawPlate(g, x, y, w, h, text, country = 'EST') {
  g.save(); g.translate(x, y);
  const r = h * 0.1;
  g.fillStyle = '#111'; g.beginPath(); g.roundRect(0, 0, w, h, r); g.fill();
  const b = h * 0.035;
  g.fillStyle = '#f4f4f1'; g.beginPath(); g.roundRect(b, b, w - 2 * b, h - 2 * b, r * 0.7); g.fill();
  const sw = w * 0.085;
  g.save(); g.beginPath(); g.roundRect(b, b, w - 2 * b, h - 2 * b, r * 0.7); g.clip();
  g.fillStyle = '#12399c'; g.fillRect(0, 0, sw + b, h);
  g.restore();
  g.fillStyle = '#f5c400';
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.arc(b + sw / 2 + Math.cos(a) * sw * 0.27, h * 0.33 + Math.sin(a) * sw * 0.27, sw * 0.045, 0, 7); g.fill(); }
  g.fillStyle = '#fff'; g.font = `bold ${h * 0.2}px Arial, Helvetica, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(country, b + sw / 2, h * 0.76);
  g.fillStyle = '#0c0c0c'; g.font = `bold ${h * 0.74}px "DIN Alternate", "Arial Narrow", Arial, Helvetica, sans-serif`;
  const tx = sw + b + (w - sw - 2 * b) / 2;
  g.save(); g.translate(tx, h * 0.54); g.scale(0.86, 1); g.fillText(text, 0, 0); g.restore();
  g.restore();
}

// Estonia's older plate (before the EU strip, still common; Martin's own 190E's front plate, 333 ALJ): white, a thin
// black frame line, no strip, narrow black lettering, the digits left and the letters right with a wide gap between.
export function drawOldPlate(g, x, y, w, h, text) {
  g.save(); g.translate(x, y);
  g.fillStyle = '#111'; g.beginPath(); g.roundRect(0, 0, w, h, h * 0.08); g.fill();
  const b = h * 0.03, i = h * 0.07;
  g.fillStyle = '#f2f2ee'; g.beginPath(); g.roundRect(b, b, w - 2 * b, h - 2 * b, h * 0.06); g.fill();
  g.strokeStyle = '#141414'; g.lineWidth = Math.max(1, h * 0.022); g.beginPath(); g.roundRect(i, i, w - 2 * i, h - 2 * i, h * 0.05); g.stroke();
  g.fillStyle = '#0e0e0e'; g.font = `${h * 0.74}px "DIN Alternate", "Arial Narrow", Arial, Helvetica, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const sp = text.indexOf(' '), parts = sp > 0 ? [[text.slice(0, sp), 0.285], [text.slice(sp + 1), 0.705]] : [[text, 0.5]];
  for (const [t, cx] of parts) { g.save(); g.translate(w * cx, h * 0.54); g.scale(0.8, 1); g.fillText(t, 0, 0); g.restore(); }
  g.restore();
}
