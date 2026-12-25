// Tartu city bus: Scania Citywide LF CNG (12 m, two axles, low floor) in GoBus white and red, on line 8.
// A tall box with a raked windscreen, a black glass band all round, red lower sides carrying white line
// drawings of the Tartu skyline, red front corners round a white centre panel, three double doors on the
// right, the gas tanks under a white fairing on the roof, rabbit-ear mirrors and twin rear wheels.
import * as THREE from 'three';
import { Soup, decals, rpoly, rect, grow, box, cyl, tube, fromGeo, canvasTex, drawPlate, plate, assembleCar, tintPaint, clipSoup } from './kit.js';
import { part, lathe, tyreAndRim } from './parts.js';
import { AW, AH, uvr, flipU, A_FRONT, A_REAR, A_NUM, LIVERIES } from './buslivery.js';

// real bus: 12 000 x 2 550 mm, about 3 300 mm over the gas tanks, wheelbase 5 950,
// overhangs 2 700 front / 3 350 rear, 275/70 R22.5 tyres, twin wheels at the back.
const DIMS = { length: 12.0, width: 2.55, height: 3.3, wheelbase: 5.95, track: 1.86, trackFront: 2.1, wheelRadius: 0.478 };
const HZ = DIMS.wheelbase / 2;
const ZF = -HZ - 2.7, ZR = HZ + 3.35;
const HW = DIMS.width / 2;
const YB = 0.3, YR = 2.95;                   // underside of the skirt, roof
const BEV = 0.17;                            // radius of the body's rounded edges
const AY = 0.478, ARF = 0.6, ARR = 0.62;     // wheel arches
const WIN0 = 1.1, WIN1 = 2.78;               // the black glass band
const PAINT = 0xf2f3f1;                      // white
// doors on the right side (z from, z to)
const DOORS = [[ZF + 0.32, ZF + 1.52], [0.95, 2.15], [HZ + 0.72, HZ + 1.92]];

// ---------------------------------------------------------------- textures
const A_SIDE = uvr(0, 0, 2048, 160);
const A_DEST = uvr(0, 520, 1024, 112), A_PLATE = uvr(0, 650, 832, 181), A_RDEST = uvr(1040, 520, 400, 150);
const A_GREEN = uvr(1460, 520, 560, 150), A_SCANIA = uvr(1040, 700, 500, 90), A_CNG = uvr(1800, 700, 90, 90);
const A_GOBUS = uvr(860, 850, 520, 150), A_LOUVRE = uvr(1400, 850, 300, 150);
const RED = '#d81c2a';
// Tallinn: TLT's teal, from Martin's photos of the buses (lit: about #4ccac6, in shade #2bb3ad)
export const TLT_TEAL = '#33c2bc';
const A_TLT = uvr(860, 850, 300, 150), A_TEAL = uvr(1740, 870, 40, 40);
// Tallinna Transport (round T badge and the name) for the upper rear of the sides, in the side band's row (unused in Tallinn)
const A_TTNAME = uvr(0, 4, 1000, 152);

// the tlt mark: 'tlt' in dark grey with a teal dot over the last t and a small teal arrow under the first
function drawTlt(g, cx, cy, h) {
  g.save();
  g.fillStyle = '#3c4144'; g.font = `600 ${h}px "Helvetica Neue", Helvetica, Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.fillText('tlt', cx, cy);
  const w = g.measureText('tlt').width;
  g.fillStyle = TLT_TEAL;
  g.beginPath(); g.arc(cx + w * 0.5 + h * 0.06, cy - h * 0.86, h * 0.14, 0, 7); g.fill();
  // the arrow: a chevron pointing up and right, under the first t
  const ax = cx - w * 0.5 + h * 0.02, ay = cy + h * 0.32, a = h * 0.3;
  g.beginPath(); g.moveTo(ax, ay); g.lineTo(ax + a, ay - a); g.lineTo(ax + a * 0.95, ay + a * 0.2); g.lineTo(ax + a * 0.55, ay - a * 0.18); g.closePath(); g.fill();
  g.restore();
}

// Tallinna Transport, from the real one: a black disc with TLT's double T inside (two T's, the upper one's bar curving
// down into the right stem and passing over the lower one, whose bar curves into the left stem), then the name in bold
// black. The T's are holes in the disc: `inside` is the colour behind it (white on the back, teal on the front), or
// null to cut them out of the picture so the body's own white shows through (Martin, 7 Dec: "empty from the inside").
// h = the disc's diameter; (x, cy) = its left edge and middle. Returns the width drawn.
export function drawTltName(g, x, cy, h, ink = '#000', inside = '#f4f5f3') {
  g.save();
  const r = h / 2, bx = x + r;
  g.fillStyle = ink; g.beginPath(); g.arc(bx, cy, r, 0, 7); g.fill();
  // the double T, in the units of TLT's 960 px drawing (the T spans 215..770 x 265..735 of it)
  g.save();
  g.translate(bx, cy); g.scale(h / 900, h / 900); g.translate(-492, -500);
  const hole = () => { if (inside) { g.globalCompositeOperation = 'source-over'; g.fillStyle = g.strokeStyle = inside; } else { g.globalCompositeOperation = 'destination-out'; g.fillStyle = g.strokeStyle = '#000'; } };
  const black = () => { g.globalCompositeOperation = 'source-over'; g.fillStyle = g.strokeStyle = ink; };
  const bar = (yt, yb, xl, xr, sl) => { g.beginPath(); g.moveTo(xl + sl, yt); g.lineTo(xr + sl, yt); g.lineTo(xr, yb); g.lineTo(xl, yb); g.closePath(); g.fill(); };
  // the lower T: its bar, then its band curving down into the left stem
  const lowBand = () => { g.beginPath(); g.moveTo(300, 399); g.lineTo(325, 399); g.quadraticCurveTo(417, 399, 417, 485); g.lineTo(417, 735); };
  const highBand = () => { g.beginPath(); g.moveTo(330, 292.5); g.lineTo(350, 292.5); g.quadraticCurveTo(530, 292.5, 530, 475); g.lineTo(530, 735); };
  g.lineCap = 'butt'; g.lineJoin = 'round';
  hole(); bar(373, 425, 215, 700, 55); g.lineWidth = 54; lowBand(); g.stroke();
  // the upper T's band passes over it, with a thin black edge where they cross
  black(); g.lineWidth = 56 + 2 * 15; highBand(); g.stroke();
  hole(); bar(373, 425, 500, 700, 55);
  hole(); g.lineWidth = 56; highBand(); g.stroke();
  bar(265, 320, 215, 712, 55);
  g.restore();
  g.fillStyle = ink; g.font = `bold ${Math.round(h * 0.62)}px "Helvetica Neue", Helvetica, Arial, sans-serif`;
  g.textAlign = 'left'; g.textBaseline = 'middle';
  const t = 'Tallinna Transport', tx = x + h * 1.28;
  g.fillText(t, tx, cy + h * 0.03);
  const w = tx + g.measureText(t).width - x;
  g.restore();
  return w;
}

// Tallinn's atlas: the pieces Tartu's has, in the same places (the side band is not used: the sides are white with
// teal panels laid on as shapes, A_TEAL)
function tallinnAtlasTex() {
  return canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    const W = '#f4f5f3', DARK = '#2a2e31';
    // --- front lower panel (x +1.3 .. -1.3, y 0.28..1.1): all teal, the dark grille across the middle with SCANIA on it,
    // Tallinna Transport and its round T badge low on the left
    {
      const x0 = 0, y0 = 180, w = 1024, h = 323, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.1 - m) / 0.82 * h;
      g.fillStyle = TLT_TEAL; g.fillRect(x0, y0, w, h);
      g.fillStyle = DARK; g.beginPath(); g.roundRect(X(-0.68), Y(1.02), X(0.68) - X(-0.68), Y(0.76) - Y(1.02), 18); g.fill();
      g.fillStyle = '#3d4347'; for (let i = 0; i < 5; i++) g.fillRect(X(-0.6), Y(0.9) + i * 10, X(0.6) - X(-0.6), 4);
      g.fillStyle = '#c9ced2'; g.font = 'bold 40px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(X(0), Y(0.95)); g.scale(1.35, 1); g.fillText('SCANIA', 0, 0); g.restore();
      // a slightly darker skirt along the bottom
      g.fillStyle = '#2aa9a4'; g.fillRect(x0, Y(0.36), w, Y(0.28) - Y(0.36));
      // round T badge and the name
      drawTltName(g, X(-0.62) - 15, Y(0.66), 30, '#000', TLT_TEAL);
    }
    // --- rear panel (x -1.3..1.3, y 0.3..1.12): white over a teal bumper; from TLT's livery drawing (Martin, 7 Dec): the
    // fleet number high on the right, Tallinna Transport in the middle low down, just over the bumper (no tlt mark)
    {
      const x0 = 1040, y0 = 180, w = 1000, h = 316, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.12 - m) / 0.82 * h;
      g.fillStyle = W; g.fillRect(x0, y0, w, h);
      g.fillStyle = TLT_TEAL; g.fillRect(x0, Y(0.55), w, Y(0.3) - Y(0.55));
      // (1.2 m across: measured once at size 100, then scaled to fit)
      const w100 = drawTltName(g, -9999, -9999, 100), d = 100 * (X(0.6) - X(-0.6)) / w100;
      drawTltName(g, X(0) - d / 100 * w100 / 2, Y(0.71), d);
      g.fillStyle = '#26292b'; g.font = 'bold 40px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'right'; g.textBaseline = 'middle';
      g.fillText('1408', X(0.94), Y(1.02));
    }
    // --- front destination display: amber LEDs on black
    {
      const x0 = 0, y0 = 520, w = 1024, h = 112;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.textBaseline = 'middle';
      g.font = 'bold 84px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.fillText('38', x0 + 110, y0 + h / 2 + 4);
      g.font = 'bold 54px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.fillText('Muuga', x0 + 560, y0 + h / 2 + 3);
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 6) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 6) g.fillRect(x, y0, 2, h);
    }
    drawPlate(g, 0, 650, 832, 181, '408 TAK');
    // --- rear route number display
    {
      const x0 = 1040, y0 = 520, w = 400, h = 150;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.font = 'bold 120px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('38', x0 + w / 2, y0 + h / 2 + 6);
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 7) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 7) g.fillRect(x, y0, 2, h);
    }
    // --- SCANIA in chrome for the rear, the fleet number for the sides
    {
      const gr = g.createLinearGradient(0, 710, 0, 780); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.5, '#a9adb2'); gr.addColorStop(1, '#eceef0');
      g.fillStyle = gr; g.strokeStyle = '#222'; g.lineWidth = 3; g.font = 'bold 66px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(1290, 745); g.scale(1.3, 1); g.strokeText('SCANIA', 0, 0); g.fillText('SCANIA', 0, 0); g.restore();
      // (on nothing: the white of the body shows round it)
      g.fillStyle = '#26292b'; g.font = 'bold 66px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.fillText('1408', 1670, 748);
    }
    // --- the tlt mark for the sides (on white)
    drawTlt(g, 1010, 958, 90);
    // --- Tallinna Transport for the upper rear of the sides (on nothing: the white fairing shows round it)
    {
      const d = Math.min(140, 100 * 990 / drawTltName(g, -9999, -9999, 100));
      drawTltName(g, 5, 80, d, '#000', null);
    }
    // --- engine louvres (dark slats) for the rear corner
    {
      g.fillStyle = '#1a1b1d'; g.fillRect(1400, 850, 300, 150);
      for (let i = 0; i < 9; i++) { g.fillStyle = '#050505'; g.fillRect(1408, 858 + i * 16, 284, 9); }
    }
    // --- plain teal, for the panels on the sides and the chequer along the roof edge
    g.fillStyle = TLT_TEAL; g.fillRect(1730, 860, 60, 60);
  });
}

// Pärnu: the city's buses (Mercedes Conecto, Martin's photos 7 Dec 2026) are bright blue all over, with white line
// drawings of linden (pärn, the town's tree) along the lower sides and big on the back: the long veined bracts, the
// five-petal blossoms with their stamens (yellow-tipped on the back), round buds. Body paint PRN_BLUE.
export const PRN_BLUE = '#0670cc';
const PRN_INK = '#fbfdff', PRN_POLLEN = '#e3cf4a', PRN_PANEL = '#0562bc';   // (the back's picture reads lighter than the paint)
const A_SESE = uvr(860, 860, 330, 120), A_ROHE = uvr(0, 850, 840, 120);
// a linden bract: a long leaf from (x0, y0) to (x1, y1), bowed by `bow` (share of its length, + to the left of the way
// it points), w wide, outlined, with its middle vein and slanting side veins
function lindenBract(g, x0, y0, x1, y1, w, bow = 0.12, lw = 2.4) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, nx = -uy, ny = ux;
  const P = (t, o) => [x0 + dx * t + nx * (o + bow * L * 4 * t * (1 - t)), y0 + dy * t + ny * (o + bow * L * 4 * t * (1 - t))];
  const half = (t) => w / 2 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.08)), 0.8);
  g.strokeStyle = PRN_INK; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
  g.beginPath();
  for (let i = 0; i <= 24; i++) { const t = i / 24, [x, y] = P(t, half(t)); i ? g.lineTo(x, y) : g.moveTo(x, y); }
  for (let i = 24; i >= 0; i--) { const t = i / 24, [x, y] = P(t, -half(t)); g.lineTo(x, y); }
  g.closePath(); g.stroke();
  g.beginPath(); for (let i = 0; i <= 20; i++) { const [x, y] = P(i / 20 * 0.96, 0); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
  g.lineWidth = lw * 0.7;
  for (let t = 0.12; t < 0.9; t += 0.085) for (const sd of [1, -1]) {
    const [ax, ay] = P(t, 0), [bx, by] = P(t + 0.06, sd * half(t + 0.06) * 0.8);
    g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
  }
}
// a linden blossom at (x, y): five pointed white petals of length r turned by rot, stamens fanning out between them
function lindenBlossom(g, x, y, r, rot = 0, pollen = null, lw = 2) {
  g.save(); g.translate(x, y); g.rotate(rot);
  g.strokeStyle = PRN_INK; g.lineWidth = lw * 0.6; g.lineCap = 'round';
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2 + 0.3, l = r * (1.05 + 0.25 * ((i * 5) % 3) / 2);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * l, Math.sin(a) * l); g.stroke();
    g.fillStyle = pollen || PRN_INK; g.beginPath(); g.arc(Math.cos(a) * l, Math.sin(a) * l, Math.max(1.5, r * 0.1), 0, 7); g.fill();
  }
  g.fillStyle = PRN_INK;
  for (let i = 0; i < 5; i++) {
    g.save(); g.rotate((i / 5) * Math.PI * 2);
    g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(r * 0.38, -r * 0.62, r, 0); g.quadraticCurveTo(r * 0.38, r * 0.62, 0, 0); g.fill();
    g.restore();
  }
  g.fillStyle = PRN_BLUE; g.beginPath(); g.arc(0, 0, r * 0.14, 0, 7); g.fill();
  g.restore();
}
function lindenBud(g, x, y, r) {
  g.fillStyle = PRN_INK; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  g.strokeStyle = PRN_BLUE; g.lineWidth = Math.max(1, r * 0.25); g.beginPath(); g.arc(x - r * 0.15, y, r * 0.5, -1.2, 1.6); g.stroke();
}
// a stem: a white curve through the points (quadratic through the middle ones)
function lindenStem(g, pts, lw) {
  g.strokeStyle = PRN_INK; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.moveTo(...pts[0]);
  if (pts.length === 2) g.lineTo(...pts[1]);
  else for (let i = 1; i < pts.length - 1; i++) { const [a, b] = pts[i], [c, d] = pts[i + 1]; const e = i === pts.length - 2 ? [c, d] : [(a + c) / 2, (b + d) / 2]; g.quadraticCurveTo(a, b, ...e); }
  g.stroke();
}
// one spray of linden at (x, base) on the side band, h tall: a bract, a stem branching to blossoms and buds;
// k picks one of a few arrangements, flip turns it round
function lindenSpray(g, x, base, h, k, flip) {
  const f = flip ? -1 : 1, X = (v) => x + v * f * h * 1.25, Y = (v) => base - v * h;
  g.strokeStyle = PRN_INK;
  if (k === 0) {
    lindenBract(g, X(-0.35), Y(0.82), X(0.45), Y(0.98), h * 0.2, 0.1 * f, h * 0.036);
    lindenStem(g, [[X(0.05), Y(0.86)], [X(0.0), Y(0.55)], [X(-0.12), Y(0.3)]], h * 0.032);
    lindenStem(g, [[X(0.0), Y(0.55)], [X(0.22), Y(0.4)]], h * 0.03);
    lindenBlossom(g, X(-0.14), Y(0.24), h * 0.27, 0.3, null, h * 0.045);
    lindenBlossom(g, X(0.26), Y(0.36), h * 0.25, 1.1, null, h * 0.045);
    lindenBud(g, X(0.08), Y(0.14), h * 0.05);
  } else if (k === 1) {
    lindenStem(g, [[X(0.0), Y(0.02)], [X(0.05), Y(0.4)], [X(-0.05), Y(0.7)]], h * 0.032);
    lindenStem(g, [[X(0.05), Y(0.4)], [X(0.28), Y(0.62)]], h * 0.03);
    lindenBlossom(g, X(-0.06), Y(0.76), h * 0.27, 0.7, null, h * 0.045);
    lindenBlossom(g, X(0.3), Y(0.68), h * 0.26, 0.1, null, h * 0.045);
    lindenBud(g, X(0.14), Y(0.86), h * 0.05);
    lindenBract(g, X(0.02), Y(0.36), X(0.22), Y(0.0), h * 0.19, -0.12 * f, h * 0.036);
  } else {
    lindenBract(g, X(-0.05), Y(0.02), X(0.02), Y(0.78), h * 0.18, 0.14 * f, h * 0.036);
    lindenStem(g, [[X(0.0), Y(0.5)], [X(0.2), Y(0.62)], [X(0.32), Y(0.7)]], h * 0.03);
    lindenBlossom(g, X(0.34), Y(0.74), h * 0.26, 0.5, null, h * 0.045);
    lindenBlossom(g, X(0.18), Y(0.3), h * 0.25, 1.3, null, h * 0.045);
    lindenStem(g, [[X(0.06), Y(0.42)], [X(0.18), Y(0.3)]], h * 0.028);
    lindenBud(g, X(0.38), Y(0.48), h * 0.045);
  }
}

// Pärnu's atlas: the same layout (the regions the shapes use), blue where Tartu's is red, the linden drawings in white
function parnuAtlasTex() {
  return canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    // --- side band (z along it, 12.05 m; y 0.3..1.08): the drawings only, on nothing (the body's blue shows through).
    // Drawn in metre-true units: the band has 170 px a metre along and 205 up, so the picture is squeezed upright
    {
      const sy = 205 / 170, H = 160 / sy;
      g.save(); g.scale(1, sy);
      for (let i = 0, x = 50; x < 2030; i++, x += 148 + ((i * 37) % 3) * 14) lindenSpray(g, x, H - 4, H - 10, i % 3, (i * 5) % 4 > 1);
      g.restore();
    }
    // --- front lower panel (x +1.3 .. -1.3, y 0.28..1.1): all blue, SCANIA in white across the middle
    {
      const x0 = 0, y0 = 180, w = 1024, h = 323, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.1 - m) / 0.82 * h;
      g.fillStyle = PRN_BLUE; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#0562bc'; g.fillRect(x0, Y(0.36), w, Y(0.28) - Y(0.36));
      g.fillStyle = '#e8f2fa'; g.font = 'bold 34px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(X(0), Y(0.82)); g.scale(1.35, 1); g.fillText('SCANIA', 0, 0); g.restore();
    }
    // --- rear panel (x -1.3..1.3, y 0.3..1.12): blue with the big linden drawing (from the photo of 613): a bract across
    // the top left with its stalk down to two blossoms, a spray of blossom, bud and bract on the right; the fleet number top right
    {
      const x0 = 1040, y0 = 180, w = 1000, h = 316, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.12 - m) / 0.82 * h;
      g.fillStyle = PRN_PANEL; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#0458a8'; g.fillRect(x0, Y(0.42), w, Y(0.3) - Y(0.42));
      // left: the bract across the top, its stalk down to two blossoms
      lindenBract(g, X(-0.96), Y(0.9), X(-0.08), Y(1.07), 50, 0.08, 5);
      lindenStem(g, [[X(-0.46), Y(0.97)], [X(-0.52), Y(0.84)], [X(-0.58), Y(0.76)]], 4.5);
      lindenStem(g, [[X(-0.58), Y(0.76)], [X(-0.7), Y(0.7)], [X(-0.76), Y(0.64)]], 4);
      lindenStem(g, [[X(-0.58), Y(0.76)], [X(-0.48), Y(0.68)], [X(-0.42), Y(0.62)]], 4);
      lindenBlossom(g, X(-0.78), Y(0.62), 36, 0.2, PRN_POLLEN, 5);
      lindenBlossom(g, X(-0.4), Y(0.6), 32, 1.0, PRN_POLLEN, 5);
      // right: a big bract low down, the stem rising from it to a blossom, a bud on a side shoot and one by itself
      lindenBract(g, X(0.1), Y(0.66), X(0.97), Y(0.5), 44, -0.1, 5);
      lindenStem(g, [[X(0.64), Y(0.6)], [X(0.54), Y(0.74)], [X(0.42), Y(0.88)]], 4.5);
      lindenStem(g, [[X(0.56), Y(0.72)], [X(0.68), Y(0.8)], [X(0.76), Y(0.86)]], 4);
      lindenBlossom(g, X(0.4), Y(0.9), 36, 0.9, PRN_POLLEN, 5);
      lindenBud(g, X(0.78), Y(0.88), 11); lindenBud(g, X(0.2), Y(0.76), 10);
      g.fillStyle = PRN_INK; g.font = 'bold 40px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'right'; g.textBaseline = 'middle';
      g.fillText('606', X(0.96), Y(1.04));
    }
    // --- front destination display: amber LEDs on black (line 6, Turg - Vana-Sauga)
    {
      const x0 = 0, y0 = 520, w = 1024, h = 112;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.textBaseline = 'middle';
      g.font = 'bold 84px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.fillText('6', x0 + 90, y0 + h / 2 + 4);
      g.font = 'bold 50px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.fillText('Turg - Vana-Sauga', x0 + 580, y0 + h / 2 + 3);
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 6) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 6) g.fillRect(x, y0, 2, h);
    }
    drawPlate(g, 0, 650, 832, 181, '446 BTH');
    // --- rear route number display
    {
      const x0 = 1040, y0 = 520, w = 400, h = 150;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.font = 'bold 120px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('6', x0 + w / 2, y0 + h / 2 + 6);
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 7) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 7) g.fillRect(x, y0, 2, h);
    }
    // --- SCANIA in chrome for the rear; the fleet number for the sides (white, on nothing)
    {
      const gr = g.createLinearGradient(0, 710, 0, 780); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.5, '#a9adb2'); gr.addColorStop(1, '#eceef0');
      g.fillStyle = gr; g.strokeStyle = '#222'; g.lineWidth = 3; g.font = 'bold 66px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(1290, 745); g.scale(1.3, 1); g.strokeText('SCANIA', 0, 0); g.fillText('SCANIA', 0, 0); g.restore();
      g.fillStyle = PRN_INK; g.font = 'bold 70px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.fillText('606', 1670, 748);
    }
    // --- 'sese' (the operator's mark) in white for the sides, on nothing
    {
      g.save(); g.translate(1025, 922); g.scale(1.15, 1);
      g.fillStyle = PRN_INK; g.font = '800 86px "Arial Rounded MT Bold", "Helvetica Neue", Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('sese', 0, 0); g.restore();
    }
    // --- ROHEGAAS (biogas) for the roof fairing: a blossom, the word, BIO / GAAS small beside it; on nothing
    {
      const cy = 910;
      g.strokeStyle = PRN_INK; lindenBlossom(g, 60, cy, 40, 0.3, null, 6);
      g.fillStyle = PRN_INK; g.font = 'bold 74px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle';
      g.fillText('ROHEGAAS', 130, cy + 3);
      const wd = g.measureText('ROHEGAAS').width;
      g.font = 'bold 30px "Helvetica Neue", Helvetica, Arial, sans-serif';
      g.fillText('BIO', 150 + wd, cy - 17); g.fillText('GAAS', 150 + wd, cy + 19);
      g.fillRect(142 + wd, cy - 34, 3, 70);
    }
    // --- engine louvres (dark slats) for the rear corner
    {
      g.fillStyle = '#1a1b1d'; g.fillRect(1400, 850, 300, 150);
      for (let i = 0; i < 9; i++) { g.fillStyle = '#050505'; g.fillRect(1408, 858 + i * 16, 284, 9); }
    }
  });
}

function atlasTex() {
  return canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    const W = '#fbfbf8';
    // --- side band: red, with the Tartu skyline in thin white lines along it
    {
      const x0 = 0, y0 = 0, w = 2048, h = 160, base = y0 + 132;
      g.fillStyle = RED; g.fillRect(x0, y0, w, h);
      g.strokeStyle = W; g.fillStyle = W; g.lineWidth = 2.4; g.lineJoin = 'round';
      const line = (pts) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); };
      // gabled wooden houses of Supilinn
      const house = (x, wd, ht, roof) => {
        line([[x, base], [x, base - ht], [x + wd / 2, base - ht - roof], [x + wd, base - ht], [x + wd, base]]);
        for (let i = 0; i < 2; i++) g.strokeRect(x + wd * (0.2 + i * 0.4), base - ht * 0.75, wd * 0.2, ht * 0.32);
      };
      // the town hall with its tower and the kissing-students fountain
      const townHall = (x) => {
        g.strokeRect(x, base - 60, 150, 60);
        for (let i = 0; i < 7; i++) g.strokeRect(x + 10 + i * 20, base - 50, 9, 16);
        for (let i = 0; i < 7; i++) g.strokeRect(x + 10 + i * 20, base - 26, 9, 16);
        line([[x - 4, base - 60], [x + 75, base - 78], [x + 154, base - 60]]);
        g.strokeRect(x + 63, base - 108, 24, 30);
        line([[x + 63, base - 108], [x + 75, base - 128], [x + 87, base - 108]]);
        g.beginPath(); g.arc(x + 75, base - 95, 6, 0, 7); g.stroke();
      };
      // the arched bridge over the Emajõgi
      const bridge = (x, wd) => {
        g.beginPath(); g.moveTo(x, base - 18); g.quadraticCurveTo(x + wd / 2, base - 70, x + wd, base - 18); g.stroke();
        line([[x - 10, base - 18], [x + wd + 10, base - 18]]);
        for (let i = 1; i < 10; i++) { const t = i / 10, xx = x + wd * t, yy = base - 18 - 52 * 4 * t * (1 - t) * 0.92; line([[xx, base - 18], [xx, yy]]); }
        for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(x - 30 + i * (wd + 60) / 6, base - 4); g.quadraticCurveTo(x - 15 + i * (wd + 60) / 6, base - 9, x + i * (wd + 60) / 6, base - 4); g.stroke(); }
      };
      // St John's church, the cathedral ruins on Toome hill, the observatory dome
      const church = (x) => {
        g.strokeRect(x, base - 50, 90, 50); line([[x, base - 50], [x + 45, base - 70], [x + 90, base - 50]]);
        g.strokeRect(x + 90, base - 100, 30, 100); line([[x + 90, base - 100], [x + 105, base - 124], [x + 120, base - 100]]);
        for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(x + 18 + i * 27, base - 26, 8, Math.PI, 0); g.lineTo(x + 26 + i * 27, base - 10); g.lineTo(x + 10 + i * 27, base - 10); g.closePath(); g.stroke(); }
      };
      const ruins = (x) => {
        g.strokeRect(x, base - 96, 34, 96); g.strokeRect(x + 40, base - 96, 34, 96);
        line([[x + 74, base - 70], [x + 180, base - 70], [x + 180, base]]);
        for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(x + 84 + i * 24, base); g.lineTo(x + 84 + i * 24, base - 44); g.arc(x + 94 + i * 24, base - 44, 10, Math.PI, 0); g.lineTo(x + 104 + i * 24, base); g.stroke(); }
        for (const xx of [x + 8, x + 48]) { g.beginPath(); g.arc(xx + 9, base - 72, 9, Math.PI, 0); g.lineTo(xx + 18, base - 52); g.lineTo(xx, base - 52); g.closePath(); g.stroke(); }
      };
      const observatory = (x) => {
        g.strokeRect(x, base - 46, 110, 46); g.beginPath(); g.arc(x + 55, base - 46, 26, Math.PI, 0); g.stroke();
        line([[x + 55, base - 72], [x + 55, base - 80]]);
        for (let i = 0; i < 4; i++) g.strokeRect(x + 10 + i * 26, base - 34, 12, 20);
      };
      const tree = (x, r) => { line([[x, base], [x, base - r * 1.4]]); g.beginPath(); g.arc(x, base - r * 1.8, r, 0, 7); g.stroke(); };
      // the scene, laid out along the band (it is seen running from the front of the bus to the back)
      house(40, 70, 40, 26); house(122, 60, 36, 22); tree(205, 16); townHall(240); tree(410, 14);
      bridge(450, 230); tree(712, 18); church(745); house(890, 66, 40, 24); house(968, 74, 44, 28); tree(1060, 15);
      ruins(1090); tree(1300, 20); observatory(1335); house(1470, 70, 42, 26); bridge(1560, 200); house(1790, 64, 38, 24); tree(1870, 14); house(1900, 70, 44, 26);
      line([[0, base], [w, base]]);
    }
    // --- front lower panel (x from +1.3 at the left of the picture to -1.3 at the right, y 0.28..1.1):
    // red corners curving round a white centre panel, a white strip along the bottom, the logo and SCANIA
    {
      const x0 = 0, y0 = 180, w = 1024, h = 323, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.1 - m) / 0.82 * h;
      g.fillStyle = RED; g.fillRect(x0, y0, w, h);
      g.fillStyle = W;
      g.beginPath();
      g.moveTo(X(-0.66), Y(1.1)); g.lineTo(X(0.66), Y(1.1));
      g.bezierCurveTo(X(0.75), Y(0.8), X(0.62), Y(0.56), X(0.82), Y(0.42));
      g.lineTo(X(1.3), Y(0.36)); g.lineTo(X(1.3), Y(0.28)); g.lineTo(X(-1.3), Y(0.28)); g.lineTo(X(-1.3), Y(0.36)); g.lineTo(X(-0.82), Y(0.42));
      g.bezierCurveTo(X(-0.62), Y(0.56), X(-0.75), Y(0.8), X(-0.66), Y(1.1));
      g.closePath(); g.fill();
      // GoBus script, upper left of the panel (grey), and the SCANIA lettering in the middle
      g.save(); g.translate(X(-0.33), Y(0.98)); g.transform(1, 0, -0.18, 1, 0, 0);
      g.fillStyle = '#9a9ea3'; g.font = 'italic 600 46px "Brush Script MT", "Segoe Script", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('GoBus', 0, 0); g.restore();
      g.fillStyle = '#5c6066'; g.font = 'bold 40px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(X(0), Y(0.8)); g.scale(1.35, 1); g.fillText('SCANIA', 0, 0); g.restore();
    }
    // --- rear panel (x -1.3..1.3, y 0.3..1.12): red, with the green gas sticker and a white message strip
    {
      const x0 = 1040, y0 = 180, w = 1000, h = 316, X = (m) => x0 + (m + 1.3) / 2.6 * w, Y = (m) => y0 + (1.12 - m) / 0.82 * h;
      g.fillStyle = RED; g.fillRect(x0, y0, w, h);
      // green sticker
      g.fillStyle = '#5bb432'; g.beginPath(); g.roundRect(X(-0.62), Y(1.04), X(0.62) - X(-0.62), Y(0.86) - Y(1.04), 30); g.fill();
      g.fillStyle = '#fff'; g.font = 'bold 34px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('Eestimaine', X(-0.08), Y(1.0)); g.fillText('rohegaas', X(-0.08), Y(0.91));
      g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.arc(X(0.45), Y(0.95), 22, 0, 7); g.stroke();
      // white message strip
      g.fillStyle = '#f7f7f5'; g.fillRect(X(-0.85), Y(0.82), X(0.85) - X(-0.85), Y(0.74) - Y(0.82));
      g.fillStyle = '#c4161f'; g.font = 'bold 20px "Helvetica Neue", Helvetica, Arial, sans-serif';
      g.fillText('JÄTA PAREM AUTO KOJU', X(-0.42), Y(0.78)); g.fillText('SÕIDA BUSSIGA', X(0.47), Y(0.78));
      // darker red bumper strip at the bottom
      g.fillStyle = '#a5121d'; g.fillRect(x0, Y(0.42), w, Y(0.3) - Y(0.42));
    }
    // --- front destination display: amber LEDs on black
    {
      const x0 = 0, y0 = 520, w = 1024, h = 112;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.textBaseline = 'middle';
      g.font = 'bold 84px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.fillText('8', x0 + 90, y0 + h / 2 + 4);
      g.font = 'bold 54px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.fillText('Kesklinn', x0 + 560, y0 + h / 2 + 3);
      // LED dot screen
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 6) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 6) g.fillRect(x, y0, 2, h);
    }
    drawPlate(g, 0, 650, 832, 181, '408 TNS');
    // --- rear route number display
    {
      const x0 = 1040, y0 = 520, w = 400, h = 150;
      g.fillStyle = '#060606'; g.fillRect(x0, y0, w, h);
      g.fillStyle = '#ff9a1a'; g.font = 'bold 120px "DIN Alternate", "Arial Narrow", Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('8', x0 + w / 2, y0 + h / 2 + 6);
      g.fillStyle = 'rgba(0,0,0,0.45)';
      for (let y = y0; y < y0 + h; y += 7) g.fillRect(x0, y, w, 2);
      for (let x = x0; x < x0 + w; x += 7) g.fillRect(x, y0, 2, h);
    }
    // --- green gas sticker for the roof fairing
    {
      const x0 = 1460, y0 = 520, w = 560, h = 150;
      g.fillStyle = '#5bb432'; g.beginPath(); g.roundRect(x0 + 4, y0 + 4, w - 8, h - 8, 34); g.fill();
      g.fillStyle = '#fff'; g.font = 'bold 50px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle';
      g.fillText('Eestimaine', x0 + 34, y0 + 52); g.fillText('rohegaas', x0 + 34, y0 + 106);
      g.strokeStyle = '#fff'; g.lineWidth = 6; g.beginPath(); g.arc(x0 + 470, y0 + 62, 30, 0, 7); g.stroke();
      g.font = 'bold 26px Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.fillText('BioCNG', x0 + 470, y0 + 116);
    }
    // --- SCANIA in chrome for the rear, fleet number, CNG diamond
    {
      const gr = g.createLinearGradient(0, 710, 0, 780); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.5, '#a9adb2'); gr.addColorStop(1, '#eceef0');
      g.fillStyle = gr; g.strokeStyle = '#222'; g.lineWidth = 3; g.font = 'bold 66px "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(1290, 745); g.scale(1.3, 1); g.strokeText('SCANIA', 0, 0); g.fillText('SCANIA', 0, 0); g.restore();
      g.fillStyle = '#fff'; g.fillRect(1560, 700, 220, 90);
      g.fillStyle = '#111'; g.font = 'bold 70px "Arial Narrow", Arial, sans-serif'; g.fillText('408', 1670, 748);
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(1845, 702); g.lineTo(1888, 745); g.lineTo(1845, 788); g.lineTo(1802, 745); g.closePath(); g.fill();
      g.fillStyle = '#1f8a3a'; g.beginPath(); g.moveTo(1845, 710); g.lineTo(1880, 745); g.lineTo(1845, 780); g.lineTo(1810, 745); g.closePath(); g.fill();
      g.fillStyle = '#fff'; g.font = 'bold 22px Arial, sans-serif'; g.fillText('CNG', 1845, 746);
    }
    // --- GoBus logo for the sides by the front door (white on the black band)
    {
      g.save(); g.translate(1120, 925); g.transform(1, 0, -0.18, 1, 0, 0);
      g.fillStyle = '#f2f2f2'; g.font = 'italic 600 92px "Brush Script MT", "Segoe Script", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('GoBus', 0, 0); g.restore();
    }
    // --- engine louvres (dark slats) for the rear corner
    {
      g.fillStyle = '#1a1b1d'; g.fillRect(1400, 850, 300, 150);
      for (let i = 0; i < 9; i++) { g.fillStyle = '#050505'; g.fillRect(1408, 858 + i * 16, 284, 9); }
    }
  });
}

// Lamps: tail = stacked round lamps (red over red over amber look comes from the palette discs; the map
// is a red lens), head = wide lens with two projectors and an LED brow.
function lampTextures() {
  const tail = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#8c0710'; g.fillRect(0, 0, w, h);
    const rg = g.createRadialGradient(w * 0.4, h * 0.4, 2, w / 2, h / 2, w * 0.55);
    if (glow) { rg.addColorStop(0, '#fff'); rg.addColorStop(0.7, '#ccc'); rg.addColorStop(1, '#222'); }
    else { rg.addColorStop(0, '#ff6a5c'); rg.addColorStop(0.5, '#cf1420'); rg.addColorStop(1, '#4a0307'); }
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
    if (!glow) { g.strokeStyle = 'rgba(40,0,0,0.5)'; g.lineWidth = 2; for (let i = 6; i < w; i += 8) { g.beginPath(); g.arc(w / 2, h / 2, i / 2, 0, 7); g.stroke(); } }
  };
  const head = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#15181b'; g.fillRect(0, 0, w, h);
    if (!glow) { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3d444b'); gr.addColorStop(1, '#14171a'); g.fillStyle = gr; g.fillRect(3, 3, w - 6, h - 6); }
    for (const cx of [0.3, 0.62]) {
      const x = cx * w, y = h * 0.55, R = h * 0.3;
      g.fillStyle = glow ? '#888' : '#d5dbe0'; g.beginPath(); g.arc(x, y, R * 1.15, 0, 7); g.fill();
      const rg = g.createRadialGradient(x - R * 0.2, y - R * 0.2, 1, x, y, R);
      rg.addColorStop(0, '#fff'); rg.addColorStop(0.5, glow ? '#eee' : '#9aa4ac'); rg.addColorStop(1, glow ? '#666' : '#1c2024');
      g.fillStyle = rg; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill();
    }
    // LED daytime brow along the top
    g.fillStyle = glow ? '#fff' : '#e9eef2'; g.fillRect(w * 0.08, h * 0.1, w * 0.84, h * 0.08);
  };
  return { tailMap: canvasTex(64, 64, tail(false)), tailGlow: canvasTex(64, 64, tail(true)), headMap: canvasTex(256, 96, head(false)), headGlow: canvasTex(256, 96, head(true)) };
}

// ---------------------------------------------------------------- helpers
// a side profile (world z, y), extruded across the car to width `wid` with rounded edges of radius `bev`
function extrudeSide(path, wid, bev, seg = 5) {
  const sh = new THREE.Shape();
  // (the shape's x is -z, so turning it about Y puts the extrusion across the car the right way round)
  path(sh, (z, y) => [-z, y]);
  const g = new THREE.ExtrudeGeometry(sh, { depth: wid - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: seg, curveSegments: 10 });
  g.rotateY(Math.PI / 2);
  g.translate(-(wid - 2 * bev) / 2, 0, 0);
  return fromGeo(g, null);
}

// Wheels: steel discs, ten studs. Axis on X, outer face +X.
function busWheel(R, width, rimR, twin) {
  const one = (face) => {
    const s = tyreAndRim(R, width, rimR, { lip: 'silver', disc: 0.6 });
    if (!face) return s;
    const hw = width / 2, x = hw * 0.72;
    s.add(lathe([[rimR - 0.012, x - 0.04], [rimR - 0.02, x], [rimR * 0.62, x + 0.004], [rimR * 0.45, x + 0.03], [rimR * 0.3, x + 0.035]], 'silver', 40));
    s.add(cyl(rimR * 0.3, rimR * 0.3, 0.012, 28, { p: [x + 0.04, 0, 0], r: [0, 0, Math.PI / 2] }, 'steel'));
    for (let i = 0; i < 10; i++) {
      const a = i * Math.PI / 5;
      s.add(cyl(0.017, 0.017, 0.03, 8, { p: [x + 0.045, Math.sin(a) * rimR * 0.4, Math.cos(a) * rimR * 0.4], r: [0, 0, Math.PI / 2] }, 'chrome'));
      // the hand holes in the disc
      const b = a + Math.PI / 10;
      s.add(cyl(0.028, 0.028, 0.01, 10, { p: [x + 0.012, Math.sin(b) * rimR * 0.68, Math.cos(b) * rimR * 0.68], r: [0, 0, Math.PI / 2] }, 'well'));
    }
    s.add(cyl(rimR * 0.18, rimR * 0.2, 0.05, 20, { p: [x + 0.06, 0, 0], r: [0, 0, Math.PI / 2] }, 'darkalloy'));
    return s;
  };
  if (!twin) return one(true);
  // twin rear tyres: the outer one shows its dished disc, the inner one sits behind it
  const s = new Soup();
  s.add(one(true).xform(new THREE.Matrix4().makeTranslation(width * 0.53, 0, 0)));
  s.add(one(false).xform(new THREE.Matrix4().makeTranslation(-width * 0.53, 0, 0)));
  return s;
}

// ---------------------------------------------------------------- the bus
// a polygon (z, y) cut to the part with a <= z <= b (null if nothing is left)
function clipZ(poly, a, b) {
  let out = poly;
  for (const [lim, keep] of [[a, (z) => z >= a], [b, (z) => z <= b]]) {
    const src = out; out = [];
    for (let i = 0; i < src.length; i++) {
      const P = src[i], Q = src[(i + 1) % src.length], pin = keep(P[0]), qin = keep(Q[0]);
      if (pin) out.push(P);
      if (pin !== qin) { const t = (lim - P[0]) / (Q[0] - P[0]); out.push([lim, P[1] + t * (Q[1] - P[1])]); }
    }
  }
  return out.length >= 3 ? out : null;
}

// polygons (z, y) of the right side, cut out where the doors are
const GAPS = [-99, ...DOORS.flatMap(([a, b]) => [a - 0.04, b + 0.04]), 99];
function roundDoors(polys) {
  const out = [];
  for (const poly of polys) for (let i = 0; i < GAPS.length; i += 2) { const c = clipZ(poly, GAPS[i], GAPS[i + 1]); if (c) out.push(c); }
  return out;
}

// opts.city: 'tallinn' wears TLT's white and teal, 'parnu' its blue, the towns in buslivery.js their own, anything else
// GoBus's red (Tartu)
export function buildBus(opts = {}) {
  const TLN = opts?.city === 'tallinn', PRN = opts?.city === 'parnu', OWN = LIVERIES[opts?.city] || null;
  const TRT = !TLN && !PRN && !OWN;
  // --- body: side profile with the raked windscreen, a rounded roof edge and the wheel arches
  const prof = (s, P) => {
    const m = (z, y) => s.moveTo(...P(z, y)), l = (z, y) => s.lineTo(...P(z, y)), q = (cz, cy, z, y) => s.quadraticCurveTo(...P(cz, cy), ...P(z, y));
    const zf = ZF + BEV, zr = ZR - BEV, yb = YB + BEV, yr = YR - BEV;
    m(zf + 0.12, yb);
    // front arch
    // (the shape's x is -z, so in shape space each arch runs from angle 0 over the top to angle pi;
    // the bevel grows the outline outward and so closes each arch by BEV, hence the larger radius)
    l(-HZ - ARF - BEV, yb);
    s.absarc(...P(-HZ, AY), ARF + BEV, 0, Math.PI, false);
    l(HZ - ARR - BEV, yb);
    s.absarc(...P(HZ, AY), ARR + BEV, 0, Math.PI, false);
    l(zr - 0.1, yb);
    // rear: a short undercut, then the flat tail
    q(zr, yb, zr, yb + 0.12);
    l(zr, yr - 0.22);
    q(zr, yr, zr - 0.28, yr);
    // roof
    l(zf + 0.5, yr);
    // windscreen header, then the screen raked back from the bumper
    q(zf + 0.16, yr, zf + 0.14, yr - 0.2);
    l(zf + 0.02, 1.1);
    l(zf, 0.62);
    q(zf, yb, zf + 0.12, yb);
  };
  const shell = extrudeSide(prof, DIMS.width, BEV);
  const paint = new Soup(), glass = new Soup(), pal = new Soup();
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  // (a town's second colour is the shell itself, cut where the colours meet: laid over it as panels, the first colour
  // showed as dotted hairlines round every corner. In the palette, so the windows and doors still lie over it)
  if (OWN?.second) { const { at, colour } = OWN.second; paint.add(clipSoup(shell, (q) => -at(q[2], q[1]))); pal.add(clipSoup(shell, (q) => at(q[2], q[1])).pal(colour)); }
  else paint.add(shell);
  // wheel houses: dark boxes inside the arches so the eye stops there
  for (const [z, r] of [[-HZ, ARF], [HZ, ARR]]) pal.add(box(1.8, r + 0.25, r * 2 - 0.05, { p: [0, YB + (r + 0.25) / 2 - 0.02, z] }, 'well'));

  const dcS = decals(part(shell, (x) => x > 0.9)), dcF = decals(part(shell, (x, y, z) => z < ZF + 0.5)), dcR = decals(part(shell, (x, y, z) => z > ZR - 0.5));
  const sideL = (poly, o = {}) => dcS.side(poly, { offset: 0.004, minFacing: 0.3, ...o });

  // --- the glass band, all round the sides (doors on the right break into it from below)
  {
    const z0 = ZF + 0.16, z1 = ZR - 0.17;
    pal.add(sideL(rect(z0, WIN0, z1, WIN1, 0.05), { offset: 0.003 }).pal('gloss').sym());
    // windows: the driver's side light, then the passenger windows between thin pillars
    const pillars = [ZF + 1.6, -2.15, -0.6, 0.85, 2.3, 3.6, 5.0];
    const panes = [];
    for (let i = 0; i < pillars.length - 1; i++) panes.push(rpoly([[pillars[i] + 0.05, WIN0 + 0.08], [pillars[i + 1] - 0.05, WIN0 + 0.08], [pillars[i + 1] - 0.05, WIN1 - 0.12], [pillars[i] + 0.05, WIN1 - 0.12]], 0.06, 3));
    panes.push(rpoly([[5.05, WIN0 + 0.08], [z1 - 0.12, WIN0 + 0.08], [z1 - 0.12, WIN1 - 0.12], [5.05, WIN1 - 0.12]], 0.06, 3));
    const front = rpoly([[z0 + 0.14, WIN0 + 0.08], [ZF + 1.55, WIN0 + 0.08], [ZF + 1.55, WIN1 - 0.12], [z0 + 0.2, WIN1 - 0.12]], 0.08, 3);
    glass.add(sideL([front, ...panes], { offset: 0.0055 }).sym());
    // narrow top lights over each pane (the hopper vents)
    pal.add(sideL(panes.map((p) => { const zs = p.map((q) => q[0]); return rect(Math.min(...zs), WIN1 - 0.42, Math.max(...zs), WIN1 - 0.4); }), { offset: 0.0065 }).pal('plastic').sym());
  }
  // --- red lower band with the skyline, continuous along each side (the doors are glass over it)
  if (TRT || PRN) {
    const bx = { box: [ZF - 0.05, YB, ZR, WIN0 - 0.02] };
    const segs = [];
    let z = ZF - 0.05;   // (round the front corner, to meet the red of the nose)
    for (const [a, b] of DOORS) { segs.push([z, a - 0.04]); z = b + 0.04; }
    segs.push([z, ZR - 0.1]);
    const right = segs.map(([a, b]) => rect(a, YB + 0.01, b, WIN0 - 0.02, 0.02));
    atlas.add(sideL(right, { ...bx, minFacing: 0.2 }).uvRect(flipU(A_SIDE)));
    atlas.add(sideL([rect(ZF - 0.05, YB + 0.01, ZR - 0.1, WIN0 - 0.02, 0.02)], { ...bx, minFacing: 0.2 }).uvRect(A_SIDE).mirrored());
  }
  // --- doors (right side): two glass leaves each in black frames, a rubber seal down the middle
  for (const [a, b] of DOORS) {
    const y0 = YB + 0.04, y1 = WIN1 - 0.18, mid = (a + b) / 2;
    pal.add(sideL(rect(a - 0.03, y0, b + 0.03, y1 + 0.03, 0.03), { offset: 0.0075 }).pal('gloss'));
    const leaf = (p, q) => rpoly([[p + 0.06, y0 + 0.08], [q - 0.06, y0 + 0.08], [q - 0.06, y1 - 0.08], [p + 0.06, y1 - 0.08]], 0.05, 3);
    glass.add(sideL([leaf(a, mid), leaf(mid, b)], { offset: 0.009 }));
    pal.add(sideL([rect(mid - 0.012, y0, mid + 0.012, y1, 0.004), rect(a + 0.02, y0 + 0.42, b - 0.02, y0 + 0.47, 0.01)], { offset: 0.01 }).pal('rubber'));
    // door step light strip and the push button
    pal.add(sideL(rect(a + 0.1, y0 + 0.02, b - 0.1, y0 + 0.04), { offset: 0.01 }).pal('lens'));
    pal.add(sideL(rect(b + 0.06, 1.1, b + 0.13, 1.2, 0.02), { offset: 0.009 }).pal('amber'));
  }
  // --- Tallinn: teal panels on the white lower sides (from the photos: the nose's teal running back to the front
  // wheel, a wide panel leaning back over the middle door, a narrow one behind the rear wheel and the rear corner),
  // cut round the doors on the right; the fleet number and the tlt mark behind the front wheel
  if (TLN) {
    const y0 = YB + 0.01, y1 = WIN0 - 0.02;
    const panels = [
      [[ZF - 0.05, y0], [-3.72, y0], [-3.3, y1], [ZF - 0.05, y1]],
      [[-1.0, y0], [0.3, y0], [2.25, y1], [0.3, y1]],
      [[4.0, y0], [4.95, y0], [5.25, y1], [4.45, y1]],
      [[5.7, y0], [ZR - 0.1, y0], [ZR - 0.1, y1], [5.95, y1]],
    ];
    const tealOn = (polys) => sideL(polys, { offset: 0.004, minFacing: 0.2 }).uvRect(A_TEAL);
    atlas.add(tealOn(roundDoors(panels)));
    atlas.add(tealOn(panels).mirrored());
    // fleet number just behind the front wheel arch, under the windows; the tlt mark under and behind it
    atlas.add(sideL(rect(-2.28, 0.93, -1.98, 1.05), { offset: 0.008 }).uvRect(flipU(A_NUM)));
    atlas.add(sideL(rect(-2.28, 0.93, -1.98, 1.05), { offset: 0.008 }).uvRect(A_NUM).mirrored());
    atlas.add(sideL(rect(-1.95, 0.5, -1.25, 0.85), { offset: 0.008 }).uvRect(flipU(A_TLT)));
    atlas.add(sideL(rect(-1.95, 0.5, -1.25, 0.85), { offset: 0.008 }).uvRect(A_TLT).mirrored());
    // the teal and white chequer along the roof edge, over the black band
    const cq = [];
    for (let z = ZF + 0.55; z + 0.16 < ZR - 0.5; z += 0.32) cq.push(rect(z, YR - 0.085, z + 0.16, YR - 0.01));
    atlas.add(sideL(cq, { offset: 0.005, minFacing: 0.1 }).uvRect(A_TEAL).sym());
  }
  // Pärnu: the fleet number by the front door and 'sese' just behind the front wheel, white on the blue, both sides
  if (PRN) {
    atlas.add(sideL(rect(ZF + 1.62, 0.93, ZF + 1.92, 1.05), { offset: 0.008 }).uvRect(flipU(A_NUM)));
    atlas.add(sideL(rect(ZF + 1.62, 0.93, ZF + 1.92, 1.05), { offset: 0.008 }).uvRect(A_NUM).mirrored());
    atlas.add(sideL(rect(-2.3, 0.94, -1.97, 1.06), { offset: 0.008 }).uvRect(flipU(A_SESE)));
    atlas.add(sideL(rect(-2.3, 0.94, -1.97, 1.06), { offset: 0.008 }).uvRect(A_SESE).mirrored());
  }
  // Rapla, Hämeenlinna, Helsinki, Riga: their shapes lie on the body as buslivery.js says; `both` puts coloured panels on
  // both sides, round the doors on the right one
  if (OWN) {
    const both = (polys, r, offset = 0.001) => { const o = { offset, minFacing: 0.2 }; atlas.add(sideL(roundDoors(polys), o).uvRect(r), sideL(polys, o).uvRect(r).mirrored()); };
    // (the wheel arches' insides are dark, not the body's colour: a light rim showed round each wheel)
    for (const z of [-HZ, HZ]) {
      const arch = part(shell, (x, y, w) => y > YB + 0.02 && y < AY + ARR + 0.06 && Math.abs(w - z) < ARR + 0.06), N = arch.n, P = arch.p;
      const lining = new Soup();
      for (let i = 0; i < P.length; i += 9) if (Math.abs(N[i] + N[i + 3] + N[i + 6]) < 0.9) for (let k = 0; k < 9; k++) { lining.p.push(P[i + k] + N[i + k] * 0.003); lining.n.push(N[i + k]); }
      pal.add(lining.pal('clad'));
    }
    OWN.dress({ sideL, front: dcF.front, top: decals(part(shell, (x, y) => y > 2.7)).top, atlas, both, roundDoors, ZF, ZR, HZ, AY, YB, YR, WIN0, WIN1 });
  }
  // fleet number, CNG diamond and GoBus logo by the front door, on both sides (Tartu)
  if (TRT) {
  atlas.add(sideL(rect(ZF + 1.62, 0.92, ZF + 1.92, 1.04), { offset: 0.008 }).uvRect(flipU(A_NUM)));
  atlas.add(sideL(rect(ZF + 1.62, 0.92, ZF + 1.92, 1.04), { offset: 0.008 }).uvRect(A_NUM).mirrored());
  atlas.add(sideL(rect(ZF + 2.0, 0.92, ZF + 2.12, 1.04), { offset: 0.008 }).uvRect(flipU(A_CNG)));
  atlas.add(sideL(rect(-1.0, WIN1 - 0.05, 0.2, WIN1 - 0.07 + 0.32), { offset: 0.0075, minFacing: 0.1 }).uvRect(flipU(A_GOBUS)));
  atlas.add(sideL(rect(-1.0, WIN1 - 0.05, 0.2, WIN1 - 0.07 + 0.32), { offset: 0.0075, minFacing: 0.1 }).uvRect(A_GOBUS).mirrored());
  }
  // engine louvres at the back of the left side, behind the last window
  atlas.add(sideL(rect(ZR - 1.2, YB + 0.18, ZR - 0.3, YB + 0.62, 0.03), { offset: 0.008 }).uvRect(A_LOUVRE).mirrored());
  // side marker lights along the skirt
  for (const z of [ZF + 2.2, -0.3, HZ + 2.3]) pal.add(sideL(rect(z, YB + 0.08, z + 0.07, YB + 0.12, 0.015), { offset: 0.008 }).pal('amber').sym());

  // --- front: big raked screen, destination display above it, the painted lower panel, lamps in the red corners
  {
    const fo = { minFacing: 0.05 };
    pal.add(dcF.front(rpoly([[-1.2, WIN0], [1.2, WIN0], [1.17, 2.62], [-1.17, 2.62]], 0.08, 3), { offset: 0.003, ...fo }).pal('gloss'));
    glass.add(dcF.front(rpoly([[-1.13, WIN0 + 0.05], [1.13, WIN0 + 0.05], [1.1, 2.6], [-1.1, 2.6]], 0.07, 3), { offset: 0.0055, ...fo }));
    // the slim black pillar splitting the screen and the destination display under the black header
    pal.add(dcF.front(rpoly([[-1.17, 2.62], [1.17, 2.62], [1.12, 2.93], [-1.12, 2.93]], 0.06, 3), { offset: 0.003, ...fo }).pal('gloss'));
    atlas.add(dcF.front(rect(-1.04, 2.66, 1.04, 2.88), { offset: 0.0055, ...fo }).uvRect(A_DEST));
    atlas.add(dcF.front(rect(-1.32, YB - 0.02, 1.32, WIN0), { offset: 0.004, minFacing: 0.02, box: [-1.3, 0.28, 1.3, 1.1] }).uvRect(A_FRONT));
    // headlamps set into the red corners
    const hl = rpoly([[-1.16, 0.76], [-0.83, 0.74], [-0.8, 0.86], [-1.14, 0.9]], 0.03, 3);
    pal.add(dcF.front(grow(hl, 0.01), { offset: 0.005, ...fo }).pal('gloss').sym());
    head.add(dcF.front(hl, { offset: 0.0065, box: [-0.8, 0.74, -1.16, 0.9], ...fo }));
    head.add(head.mirrored());
    pal.add(dcF.front(rect(-1.18, 0.66, -0.96, 0.7, 0.01), { offset: 0.006, ...fo }).pal('amber').sym());
    const fp = plate([0, 0.4, ZF - 0.006], A_PLATE, { front: true });
    atlas.add(fp.face); pal.add(fp.back);
    // wipers parked along the bottom of the screen
    for (const x0 of [-0.95, 0.12]) pal.add(tube([[x0, WIN0 + 0.12, ZF + 0.0], [x0 + 0.8, WIN0 + 0.14, ZF + 0.005]], 0.012, null, 'plastic', 5));
    // rabbit-ear mirrors on arms from the top corners
    for (const sx of [1, -1]) {
      const arm = [[sx * 1.16, 2.55, ZF + 0.25], [sx * 1.32, 2.6, ZF + 0.1], [sx * 1.38, 2.5, ZF - 0.18], [sx * 1.35, 2.25, ZF - 0.32]];
      pal.add(tube(arm, 0.025, null, 'gloss', 8));
      pal.add(box(0.2, 0.42, 0.08, { p: [sx * 1.33, 2.0, ZF - 0.36], r: [0, sx * -0.25, 0] }, 'gloss'));
      glass.add(box(0.17, 0.38, 0.01, { p: [sx * 1.33, 2.0, ZF - 0.31], r: [0, sx * -0.25, 0] }));
    }
  }
  // --- rear: black window with the route number, SCANIA, red panel, round lamps up the corners
  {
    const ro = { minFacing: 0.05 };
    pal.add(dcR.rear(rpoly([[-1.05, 1.16], [1.05, 1.16], [1.05, 2.78], [-1.05, 2.78]], 0.1, 3), { offset: 0.003, ...ro }).pal('gloss'));
    glass.add(dcR.rear(rpoly([[-0.95, 1.5], [0.95, 1.5], [0.95, 2.45], [-0.95, 2.45]], 0.08, 3), { offset: 0.0055, ...ro }));
    atlas.add(dcR.rear(rect(-0.32, 2.5, 0.32, 2.74), { offset: 0.0055, ...ro }).uvRect(A_RDEST));
    atlas.add(dcR.rear(rect(-0.3, 1.25, 0.3, 1.36), { offset: 0.0055, ...ro }).uvRect(A_SCANIA));
    atlas.add(dcR.rear(rect(-1.32, YB - 0.02, 1.32, 1.14), { offset: 0.004, minFacing: 0.02, box: [-1.3, 0.3, 1.3, 1.12] }).uvRect(A_REAR));
    chmsl.add(dcR.rear(rect(-0.4, 2.8, 0.4, 2.84), { offset: 0.006, ...ro }));
    const pl = plate([0, 0.52, ZR + 0.006], A_PLATE, {});
    atlas.add(pl.face); pal.add(pl.back);
    // lamp stacks: black pods with round lamps, tail / brake on top, indicator, reversing at the bottom
    for (const sx of [1, -1]) {
      const x = sx * 1.12;
      pal.add(dcR.rear(rpoly([[x - 0.08, 0.42], [x + 0.08, 0.42], [x + 0.08, 1.1], [x - 0.08, 1.1]], 0.06, 3), { offset: 0.005, ...ro }).pal('gloss'));
      const disc = (y, r) => fromGeo(new THREE.CircleGeometry(r, 24), { p: [x, y, ZR + 0.009] });
      tail.add(disc(1.0, 0.055)).add(disc(0.86, 0.055));
      pal.add(disc(0.72, 0.05).pal('amber'));
      reverse.add(disc(0.58, 0.045));
      pal.add(disc(0.47, 0.035).pal('reflector'));
    }
    // a little ladder of lights along the roof edge
    for (const sx of [1, -1]) pal.add(box(0.06, 0.04, 0.02, { p: [sx * 1.0, 2.88, ZR + 0.004] }, 'amber'));
  }

  // --- roof: the white fairing over the gas tanks and the air conditioning unit
  {
    const fprof = (s, P) => {
      const m = (z, y) => s.moveTo(...P(z, y)), l = (z, y) => s.lineTo(...P(z, y)), q = (cz, cy, z, y) => s.quadraticCurveTo(...P(cz, cy), ...P(z, y));
      const y0 = YR - 0.06;
      m(ZF + 0.85, y0);
      q(ZF + 1.1, y0 + 0.3, ZF + 1.5, y0 + 0.33);
      l(-0.9, y0 + 0.33); q(-0.75, y0 + 0.33, -0.7, y0 + 0.28); l(-0.6, y0 + 0.26);
      l(2.0, y0 + 0.26); q(2.15, y0 + 0.26, 2.2, y0 + 0.22);
      l(ZR - 0.6, y0 + 0.2); q(ZR - 0.3, y0 + 0.19, ZR - 0.25, y0);
      l(ZF + 0.85, y0);
    };
    const fair = extrudeSide(fprof, 2.2, 0.11, 4);
    // (Helsinki's is white from where the body turns pale)
    if (OWN?.fairing) { const z = OWN.fairing; paint.add(clipSoup(fair, (q) => z - q[2])); pal.add(clipSoup(fair, (q) => q[2] - z).pal(OWN.second.colour)); }
    else paint.add(fair);
    const dcFa = decals(part(fair, (x) => x > 0.6));
    if (TRT) {
      atlas.add(dcFa.side(rect(-4.2, YR + 0.03, -2.6, YR + 0.25), { offset: 0.005, minFacing: 0.3 }).uvRect(flipU(A_GREEN)));
      atlas.add(dcFa.side(rect(-4.2, YR + 0.03, -2.6, YR + 0.25), { offset: 0.005, minFacing: 0.3 }).uvRect(A_GREEN).mirrored());
    }
    // Pärnu: ROHEGAAS (biogas) with a blossom on the front fairing panel
    if (PRN) {
      const r = rect(-4.1, YR + 0.05, -3.05, YR + 0.05 + 1.05 * 120 / 840);
      atlas.add(dcFa.side(r, { offset: 0.005, minFacing: 0.2 }).uvRect(flipU(A_ROHE)));
      atlas.add(dcFa.side(r, { offset: 0.005, minFacing: 0.2 }).uvRect(A_ROHE).mirrored());
    }
    // Tallinn: Tallinna Transport along the last fairing panel, between its shut line and the slope down to the tail
    // (the panel's side shows from the roof, y 2.95, to 3.09)
    if (TLN) {
      const hh = 0.17, ww = hh * 1000 / 152, zc = 4.97;
      const r = rect(zc - ww / 2, YR + 0.005, zc + ww / 2, YR + 0.005 + hh);
      atlas.add(dcFa.side(r, { offset: 0.005, minFacing: 0.2 }).uvRect(flipU(A_TTNAME)));
      atlas.add(dcFa.side(r, { offset: 0.005, minFacing: 0.2 }).uvRect(A_TTNAME).mirrored());
    }
    // shut lines of the fairing panels
    for (const z of [-3.0, -0.65, 2.1, 4.2]) pal.add(dcFa.side(rect(z, YR - 0.03, z + 0.012, YR + 0.3), { offset: 0.004, minFacing: 0.2 }).pal('line').sym());
    // the black band above the windows, up to the roof edge under the fairing
    // (Tallinn: it stops under the chequer, which lies on the white; Riga's buses are white down to the windows;
    // Helsinki's ends slanting where the body turns pale)
    const y0 = WIN1 - 0.02, y1 = TLN ? YR - 0.1 : OWN?.whiteEdge ? WIN1 + 0.02 : YR - 0.02;
    pal.add(sideL(OWN?.fairing ? [[ZF + 0.16, y0], [2.2, y0], [1.75, y1], [ZF + 0.16, y1]] : rect(ZF + 0.16, y0, ZR - 0.45, y1, 0.02), { offset: 0.003 }).pal('gloss').sym());
  }

  const wheelFront = { soup: busWheel(0.478, 0.275, 0.2858, false) };
  const wheel = { soup: busWheel(0.478, 0.27, 0.2858, true) };
  const car = assembleCar({ id: 'bus', dims: DIMS, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas }, tex: { ...lampTextures(), atlas: OWN ? OWN.tex() : TLN ? tallinnAtlasTex() : PRN ? parnuAtlasTex() : atlasTex() }, wheel, wheelFront });
  return tintPaint(car, 'bus', OWN ? OWN.paint : PRN ? PRN_BLUE : PAINT, { metalness: 0.05, roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.12 }, OWN ? `bus.${opts.city}` : PRN ? 'bus.parnu' : 'bus');
}
