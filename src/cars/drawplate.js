// The car models' number plate picture (kit.js) and a player's own plate (plate.js).
// Every plate is the country's the car is in (Martin, 27 Dec 2026: "location specific number plates? parking and driving. FIN EST and LV for the blue
// eu part"): the page and the car worker say which once (setPlateCountry in cars/models/index.js), and whatever a model has written on its plate comes
// out in that country's order, letters and band (net/plates.js, platetype.js). So a new car writes "123 ABC" as ever.
import { plateIn } from '../net/plates.js';
import { FACES, plateText } from './platetype.js';

let here = 'EST';
export function setPlateCountry(c) { here = c; }
export const plateCountry = () => here;

function stars(g, x, y, r, dot) {
  g.fillStyle = '#f5c400';
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.arc(x + Math.cos(a) * r, y + Math.sin(a) * r, dot, 0, 7); g.fill(); }
}

// Finland's and Latvia's, in millimetres of a plate as high as theirs, so nothing is stretched whatever the rect. `old`: before the blue band (Latvia
// until 2004: the flag over a black LV; Finland none), `black`: Finland's of before 1972 and for old cars, white on black.
function drawCountryPlate(g, x, y, w, h, text, country, { old = false, black = false } = {}) {
  const fin = country === 'FIN', H = fin ? 118 : 110, W = w * H / h, F = FACES[country], ink = black ? '#eeeeea' : '#0d0d0d', white = black ? '#0b0b0c' : '#f4f4f1';
  g.save(); g.translate(x, y); g.scale(h / H, h / H);
  // a dark edge as every plate here has (a scan's black trim reads its colour off it), Latvia's own frame line; Finland's stands 5 mm in from it
  g.fillStyle = '#111'; g.beginPath(); g.roundRect(0, 0, W, H, 10); g.fill();
  const b = fin ? 2.4 : 4;
  g.fillStyle = white; g.beginPath(); g.roundRect(b, b, W - 2 * b, H - 2 * b, 8); g.fill();
  const band = fin && old ? 0 : fin ? 44 : 46, e = fin ? 8.5 : 2.5;
  if (band && !old) {
    g.save(); g.beginPath(); g.roundRect(b, b, W - 2 * b, H - 2 * b, 8); g.clip(); g.fillStyle = '#12399c'; g.fillRect(0, 0, band, H); g.restore();
    stars(g, band / 2 + 1, H * 0.34, 13.5, 2.3);
  } else if (band) {
    g.fillStyle = '#9d2235'; g.fillRect(12, 20, 30, 7.5); g.fillRect(12, 31.5, 30, 7.5);
  }
  g.strokeStyle = ink; g.lineWidth = 3;
  if (fin) { g.beginPath(); g.roundRect(e, e, W - 2 * e, H - 2 * e, 6); g.stroke(); }
  if (band) {
    g.fillStyle = old ? ink : '#fff'; g.font = `bold ${fin ? 23 : 27}px Arial, Helvetica, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillText(country, band / 2 + (old ? 4 : fin ? 1.5 : 2), H - 18);
  }
  g.fillStyle = g.strokeStyle = ink;
  const x0 = band ? band + 4 : e + 4, x1 = W - e - 4;
  plateText(g, F, text, (x0 + x1) / 2, (H - F.h) / 2, x1 - x0 - 14, fin ? 0 : 4);
  g.restore();
}

// The figures with their middle at `a`, the letters ending at `b` (side 1) or with their middle there; no space in the text: all of it in the middle
function estText(g, text, a, b, side, y, mid) {
  const F = FACES.EST, sp = text.indexOf(' ');
  if (sp < 0) { plateText(g, F, text, mid, y, 420); return; }
  plateText(g, F, text.slice(0, sp), a, y, 157); plateText(g, F, text.slice(sp + 1), b, y, 226, 0, side);
}

// An Estonian plate: white, black border, blue EU strip with "EST"; or the plate of the country the page is in, or of the one named (the bus's own).
// Draws into rect (x,y,w,h).
export function drawPlate(g, x, y, w, h, text, country = here) {
  text = plateIn(country, text);
  if (country !== 'EST') { drawCountryPlate(g, x, y, w, h, text, country); return; }
  // in the millimetres of the real one, 520 x 113 (Riigi Teataja, minister's order 49 of 2011, annex 3): a band of 50, the figures' field 157 wide from 81, the letters
  // ending 24 from the rim, 25 or more between the two; what is narrower (a 1) stands in the middle of the figures' field, as photographs of plates have it
  g.save(); g.translate(x, y); g.scale(w / 520, h / 113);
  g.fillStyle = '#111'; g.beginPath(); g.roundRect(0, 0, 520, 113, 10); g.fill();
  g.beginPath(); g.roundRect(5, 5, 510, 103, 6); g.fillStyle = '#f4f4f1'; g.fill(); g.save(); g.clip();
  g.fillStyle = '#12399c'; g.fillRect(0, 0, 57, 113); g.restore();
  g.fillStyle = '#f5c400';
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.arc(31.5 + Math.sin(a) * 17, 38 - Math.cos(a) * 17, 2.3, 0, 7); g.fill(); }
  g.fillStyle = '#fff'; g.font = 'bold 26px Arial, Helvetica, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.fillText(country, 31.5, 94.5, 45);
  g.fillStyle = g.strokeStyle = '#0c0c0c';
  estText(g, text, 159.5, 489, 1, 17.5, 276);
  g.restore();
}

// Estonia's older plate (before the EU strip, still common; Martin's own 190E's front plate, 333 ALJ): white, a thin
// black frame line, no strip, the same lettering, the digits left and the letters right with a wide gap between.
// (Finland's and Latvia's of the same years where the page is there)
export function drawOldPlate(g, x, y, w, h, text, black = false) {
  if (here !== 'EST') { drawCountryPlate(g, x, y, w, h, plateIn(here, text), here, { old: true, black: black && here === 'FIN' }); return; }
  g.save(); g.translate(x, y);
  g.fillStyle = '#111'; g.beginPath(); g.roundRect(0, 0, w, h, h * 0.08); g.fill();
  const b = h * 0.03, i = h * 0.07;
  g.fillStyle = '#f2f2ee'; g.beginPath(); g.roundRect(b, b, w - 2 * b, h - 2 * b, h * 0.06); g.fill();
  g.strokeStyle = '#141414'; g.lineWidth = Math.max(1, h * 0.022); g.beginPath(); g.roundRect(i, i, w - 2 * i, h - 2 * i, h * 0.05); g.stroke();
  g.fillStyle = g.strokeStyle = '#0e0e0e'; g.scale(w / 520, h / 113);
  estText(g, text, 148, 370, 0, 18, 260);
  g.restore();
}
