// The bus's liveries in Rapla, Hämeenlinna, Helsinki and Riga, from photographs of the towns' own buses (Martin, 25 Dec
// 2026: "Create city specific bus liveries for each city"). Tartu's, Tallinn's and Pärnu's are in bus.js. Each says its
// body paint, draws its atlas (one 2048 x 1024 picture, as the others) and lays its shapes on the body (`dress`).
//   Rapla: the county's buses of Põhja-Eesti Ühistranspordikeskus, white over light blue, four big thin rings at the back
//   Hämeenlinna: Länsilinjat's white bus with a red ribbon round Aulanko's tower and the castle
//   Helsinki: HSL's blue, the last third pale grey behind a curved edge
//   Riga: Rīgas satiksme, white over a deep blue skirt that rises round the wheels
// What a livery needs only a colour of is a shape that reads one of the atlas's plain patches (PATCH), so its edge is as
// sharp as the body's and costs no picture; only lettering and drawings are painted.
// A new city: its livery here, its line in BUS (src/garage.js) with the picture of tools/car-shots (its id in shots.js), and its
// colour from afar in src/net/standins.js.
import { canvasTex, drawPlate, rect } from './kit.js';

export const AW = 2048, AH = 1024;
export const uvr = (x, y, w, h) => [x / AW, 1 - (y + h) / AH, (x + w) / AW, 1 - y / AH];
export const flipU = (r) => [r[2], r[1], r[0], r[3]];
// the places of the atlas every city's has (the same as in bus.js, which reads them from here)
export const A_FRONT = uvr(0, 180, 1024, 323), A_REAR = uvr(1040, 180, 1000, 316), A_NUM = uvr(1560, 700, 220, 90);
// these four cities' own: plain patches (the reads stay 10 px inside, so a far mipmap mixes in little) and the top row for art
const PATCH = [0, 1, 2, 3].map((i) => uvr(1470 + i * 140, 530, 100, 120));
const ART = (x, w, y = 4, h = 152) => uvr(x, y, w, h);
const SANS = '"Helvetica Neue", Helvetica, Arial, sans-serif', LED = '"DIN Alternate", "Arial Narrow", Arial, sans-serif';

// ---------------------------------------------------------------- what the four share
// a region of drawings that are cut out: a hint of their own colour behind them, so their edges do not go dark
const ground = (g, x, y, w, h, rgb, a = 0.36) => { g.save(); g.globalCompositeOperation = 'destination-over'; g.fillStyle = `rgba(${rgb},${a})`; g.fillRect(x, y, w, h); g.restore(); };
function text(g, t, x, y, px, { font = SANS, weight = 'bold', align = 'center', sx = 1, fill } = {}) {
  g.save(); g.translate(x, y); g.scale(sx, 1);
  if (fill) g.fillStyle = fill;
  g.font = `${weight} ${px}px ${font}`; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(t, 0, 0);
  const w = g.measureText(t).width * sx;
  g.restore();
  return w;
}
// a row of LEDs: the letters under a dark mesh
function mesh(g, x0, y0, w, h, step) {
  g.fillStyle = 'rgba(0,0,0,0.45)';
  for (let y = y0; y < y0 + h; y += step) g.fillRect(x0, y, w, 2);
  for (let x = x0; x < x0 + w; x += step) g.fillRect(x, y0, 2, h);
}
// what is alike on all four: the signs, the plate, the chrome lettering, the slats, the fleet number and the patches
function common(g, { line, dest, led, plate, country, num, ink, inkRgb, patches }) {
  g.fillStyle = '#060606'; g.fillRect(0, 520, 1024, 112); g.fillRect(1040, 520, 400, 150);
  text(g, line, 100, 580, 84, { font: LED, fill: led });
  text(g, dest, 580, 579, 54, { font: LED, fill: led });
  text(g, line, 1240, 601, 120, { font: LED, fill: led });
  mesh(g, 0, 520, 1024, 112, 6); mesh(g, 1040, 520, 400, 150, 7);
  drawPlate(g, 0, 650, 832, 181, plate, country);
  const gr = g.createLinearGradient(0, 710, 0, 780); gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.5, '#a9adb2'); gr.addColorStop(1, '#eceef0');
  g.save(); g.translate(1290, 745); g.scale(1.3, 1); g.font = `bold 66px ${SANS}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = gr; g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeText('SCANIA', 0, 0); g.fillText('SCANIA', 0, 0); g.restore();
  ground(g, 1556, 696, 228, 98, inkRgb);
  text(g, num, 1670, 748, num.length > 4 ? 66 : 74, { fill: ink });
  g.fillStyle = '#1a1b1d'; g.fillRect(1400, 850, 300, 150);
  g.fillStyle = '#050505'; for (let i = 0; i < 9; i++) g.fillRect(1408, 858 + i * 16, 284, 9);
  patches.forEach((c, i) => {
    let f = c;
    // (a pair of colours: the lower one at the patch's foot, the upper at its top)
    if (Array.isArray(c)) { f = g.createLinearGradient(0, 650, 0, 530); f.addColorStop(0, c[0]); f.addColorStop(0.45, c[0]); f.addColorStop(1, c[1]); }
    g.fillStyle = f; g.fillRect(1460 + i * 140, 520, 120, 140);
  });
}
// the nose's lower panel in metres: x +1.3 at the picture's left to -1.3, y 0.28 .. 1.1; the tail's: x -1.3 .. 1.3, y 0.3 .. 1.12
const nose = { X: (m) => (m + 1.3) / 2.6 * 1024, Y: (m) => 180 + (1.1 - m) / 0.82 * 323, x: 0, w: 1024, y: 180, h: 323, k: 394 };
const back = { X: (m) => 1040 + (m + 1.3) / 2.6 * 1000, Y: (m) => 180 + (1.12 - m) / 0.82 * 316, x: 1040, w: 1000, y: 180, h: 316, k: 385 };
const fillPanel = (g, p, top, foot, footY) => {
  g.fillStyle = top; g.fillRect(p.x, p.y, p.w, p.h);
  if (foot) { g.fillStyle = foot; g.fillRect(p.x, p.Y(footY), p.w, p.y + p.h - p.Y(footY)); }
};
// a line through points (z, y) as a list of convex pieces, `width` wide (a number, or one a point), smooth in between
function ribbon(pts, width, seg = 7) {
  const at = (i) => pts[Math.max(0, Math.min(pts.length - 1, i))], wd = (i) => (Array.isArray(width) ? width[Math.max(0, Math.min(pts.length - 1, i))] : width);
  const line = [];
  for (let i = 0; i < pts.length - 1; i++) for (let k = 0; k < seg + (i === pts.length - 2 ? 1 : 0); k++) {
    const t = k / seg, a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    const f = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t);
    line.push([f(0), f(1), wd(i) + (wd(i + 1) - wd(i)) * t]);
  }
  return band(line);
}
function band(line, closed = false) {
  const n = line.length, side = [];
  for (let i = 0; i < n; i++) {
    const p = closed ? line[(i + n - 1) % n] : line[Math.max(0, i - 1)], q = closed ? line[(i + 1) % n] : line[Math.min(n - 1, i + 1)];
    const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, h = line[i][2] / 2;
    side.push([[line[i][0] - dy / l * h, line[i][1] + dx / l * h], [line[i][0] + dy / l * h, line[i][1] - dx / l * h]]);
  }
  const out = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) { const a = side[i], b = side[(i + 1) % n]; out.push([a[0], a[1], b[1], b[0]]); }
  return out;
}
const ring = (z, y, r, w, n = 52) => band(Array.from({ length: n }, (_, i) => [z + Math.cos(i / n * 2 * Math.PI) * r, y + Math.sin(i / n * 2 * Math.PI) * r, w]), true);

// a decal whose picture lies on its side in the atlas, its foot to the left (up on the body is along the picture)
function turned(s, left) {
  for (let i = 0; i < s.uv.length; i += 2) { const u = s.uv[i]; s.uv[i] = s.uv[i + 1]; s.uv[i + 1] = left ? 1 - u : u; }
  return s;
}

// ---------------------------------------------------------------- Rapla
const RPL_BLUE = '#43a3d2';
// the transport centre's mark: rings laid over one another into a knot, its name in two lines beside it
function drawPeutk(g, x, cy, h, ink = '#fbfdff') {
  g.strokeStyle = ink; g.lineWidth = Math.max(1.4, h * 0.035);
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; g.beginPath(); g.arc(x + h / 2 + Math.cos(a) * h * 0.17, cy + Math.sin(a) * h * 0.17, h * 0.3, 0, 7); g.stroke(); }
  text(g, 'Põhja-Eesti', x + h * 1.18, cy - h * 0.2, h * 0.36, { weight: '500', align: 'left', fill: ink });
  text(g, 'Ühistranspordikeskus', x + h * 1.18, cy + h * 0.2, h * 0.36, { weight: '500', align: 'left', fill: ink });
}
// GO Bus: the two heavy round letters run together, 'Bus' written by hand after them with a long tail
function drawGoBus(g, x, cy, h, ink = '#fbfdff') {
  const r = h * 0.29, w = h * 0.17, y = cy - h * 0.06;
  g.save(); g.strokeStyle = ink; g.lineCap = 'butt'; g.lineJoin = 'round';
  g.lineWidth = w;
  g.beginPath(); g.arc(x + r + w / 2, y, r, -0.75, Math.PI * 2 - 0.02 - Math.PI * 2 + 0.02, true); g.stroke();
  g.beginPath(); g.moveTo(x + r + w * 0.5, y); g.lineTo(x + 2 * r + w, y); g.stroke();
  g.beginPath(); g.arc(x + 3 * r + w * 1.1, y, r, 0, 7); g.stroke();
  // the hand: B, u, s and the tail, in units of the logo's height
  const X = (v) => x + h * (1.42 + v), Y = (v) => cy + h * v;
  g.lineWidth = h * 0.05; g.lineCap = 'round';
  const go = (...c) => { g.beginPath(); g.moveTo(X(c[0]), Y(c[1])); for (let i = 2; i < c.length; i += 6) g.bezierCurveTo(X(c[i]), Y(c[i + 1]), X(c[i + 2]), Y(c[i + 3]), X(c[i + 4]), Y(c[i + 5])); g.stroke(); };
  go(0.2, -0.42, 0.16, -0.1, 0.08, 0.2, 0, 0.46);
  go(0.06, -0.3, 0.2, -0.52, 0.52, -0.46, 0.44, -0.2, 0.38, -0.04, 0.24, 0, 0.16, 0.02, 0.36, 0, 0.44, 0.14, 0.34, 0.28, 0.24, 0.42, 0.08, 0.44, 0.02, 0.34);
  go(0.56, 0.02, 0.5, 0.2, 0.48, 0.36, 0.56, 0.34, 0.66, 0.32, 0.7, 0.14, 0.74, 0.02, 0.7, 0.18, 0.68, 0.34, 0.78, 0.32);
  go(1.0, 0.04, 0.86, 0, 0.84, 0.12, 0.92, 0.18, 1.0, 0.24, 0.96, 0.38, 0.8, 0.34);
  go(0.92, 0.3, 1.2, 0.26, 1.4, 0.1, 1.72, 0.06);
  g.restore();
}
const RAPLA = {
  paint: 0xf4f5f3,
  // blue up to the windows' foot, all round
  second: { at: (z, y) => 1.1 - y, colour: 'raplablue' },
  tex: () => canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    common(g, { line: '37', dest: 'Märjamaa', led: '#ff9a1a', plate: '037 RPL', num: '26', ink: '#fbfdff', inkRgb: '255,255,255', patches: [RPL_BLUE, ['#f4fafd', '#6fb2df'], ['#d3e9f5', '#3f86c4'], '#358ab6'] });
    // the two marks for the sides, on the blue they lie on
    g.fillStyle = RPL_BLUE; g.fillRect(0, 0, 1240, 160);
    drawPeutk(g, 14, 80, 128); drawGoBus(g, 790, 80, 126);
    fillPanel(g, nose, RPL_BLUE, '#358ab6', 0.36);
    drawPeutk(g, nose.X(-0.92), nose.Y(0.99), 48); drawGoBus(g, nose.X(0.42), nose.Y(0.985), 50);
    text(g, 'SCANIA', nose.X(0), nose.Y(0.8), 36, { sx: 1.35, fill: '#eaf4fa' });
    fillPanel(g, back, RPL_BLUE, '#358ab6', 0.4);
    drawPeutk(g, back.X(-0.94), back.Y(0.98), 66); drawGoBus(g, back.X(0.42), back.Y(0.78), 74);
  }),
  dress({ sideL, atlas }) {
    // from the front backwards: the transport centre's mark, then GO Bus (behind the front wheel on the door's side)
    const peutk = ART(0, 740), go = ART(780, 400), mark = (z0, z1, y0, y1, r, left) => (left
      ? atlas.add(sideL(rect(z0, y0, z1, y1), { offset: 0.0055 }).uvRect(r).mirrored()) : atlas.add(sideL(rect(z0, y0, z1, y1), { offset: 0.0055 }).uvRect(flipU(r))));
    mark(-5.0, -3.83, 0.74, 0.98, peutk, true); mark(-2.2, -1.32, 0.64, 0.97, go, true);
    mark(-2.28, -1.11, 0.74, 0.98, peutk); mark(-0.72, 0.16, 0.64, 0.97, go);
    // four rings round the last windows, white low down and bluer up on the glass, over the last door too
    const W = 0.034;
    [[2.62, 1.72, 0.98, 1], [3.55, 1.84, 0.92, 2], [4.35, 1.42, 1.0, 1], [4.98, 1.76, 0.94, 2]].forEach(([z, y, r, p]) => atlas.add(sideL(ring(z, y, r, W), { offset: 0.0115, minFacing: 0.4, box: [0, 0.4, 7, 2.75] }).uvRect(PATCH[p]).sym()));
  },
};

// ---------------------------------------------------------------- Hämeenlinna
const HML_RED = '#c2282d', HML_BLUE = '#2e86ad', HML_DARK = '#1f6a90', HML_PALE = '#9fd0e2';
// Länsilinjat's sign: an orange diamond with a white edge and a white flash
function drawDiamond(g, cx, cy, w, h) {
  const d = (k) => { g.beginPath(); g.moveTo(cx - w / 2 * k, cy); g.lineTo(cx, cy - h / 2 * k); g.lineTo(cx + w / 2 * k, cy); g.lineTo(cx, cy + h / 2 * k); g.closePath(); g.fill(); };
  g.fillStyle = '#ffffff'; d(1); g.fillStyle = '#e8952f'; d(0.86);
  g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(cx + w * 0.05, cy - h * 0.23); g.lineTo(cx - w * 0.07, cy + h * 0.03); g.lineTo(cx - w * 0.005, cy + h * 0.03); g.lineTo(cx - w * 0.04, cy + h * 0.24); g.lineTo(cx + w * 0.08, cy - h * 0.06); g.lineTo(cx + w * 0.015, cy - h * 0.06); g.closePath(); g.fill();
}
const flat = (g, pts, c) => { g.fillStyle = c; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); };
// the granite look-out tower of Aulanko (1907), one colour in shades as printed on the bus: 0 .. w across, 0 .. h down
function drawTower(g, w, h) {
  const X = (v) => v * w, Y = (v) => v * h;
  const body = [[0.36, 0.09], [0.36, 0.17], [0.4, 0.21], [0.36, 0.66], [0.2, 0.74], [0.1, 0.86], [0.12, 0.93], [0.5, 1], [0.86, 0.94], [0.94, 0.85], [0.82, 0.73], [0.68, 0.66], [0.64, 0.21], [0.68, 0.17], [0.68, 0.09]].map(([a, b]) => [X(a), Y(b)]);
  g.save(); g.lineJoin = 'round';
  g.strokeStyle = '#eef7fa'; g.lineWidth = w * 0.045; g.beginPath(); body.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.stroke();
  flat(g, body, HML_BLUE);
  g.beginPath(); body.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.clip();
  // the lit left face, the courses of stone, the slits of the windows, the dark spruces round the foot
  flat(g, [[X(0.34), Y(0.05)], [X(0.52), Y(0.05)], [X(0.53), Y(0.7)], [X(0.3), Y(0.7)]], '#6db4cf');
  g.fillStyle = HML_PALE; for (let i = 0; i < 46; i++) g.fillRect(X(0.36 + ((i * 37) % 11) / 60), Y(0.1 + i * 0.0125), X(0.06 + ((i * 23) % 7) / 60), Math.max(1, h * 0.0035));
  g.fillStyle = 'rgba(20,80,112,0.45)'; for (let i = 0; i < 40; i++) g.fillRect(X(0.53 + ((i * 29) % 9) / 90), Y(0.22 + i * 0.0115), X(0.05 + ((i * 17) % 5) / 70), Math.max(1, h * 0.003));
  g.fillStyle = '#18506f'; for (const [a, b] of [[0.43, 0.27], [0.57, 0.31], [0.45, 0.4], [0.58, 0.45], [0.44, 0.54], [0.57, 0.58]]) g.fillRect(X(a), Y(b), X(0.035), Y(0.032));
  g.fillStyle = HML_DARK; g.fillRect(X(0.3), Y(0.165), X(0.4), Y(0.012));
  for (let i = 0; i < 15; i++) { const x = 0.12 + ((i * 5) % 15) / 15 * 0.78, t = 0.76 + ((i * 7) % 6) / 6 * 0.1; flat(g, [[X(x), Y(t)], [X(x + 0.075), Y(1)], [X(x - 0.075), Y(1)]], i % 3 ? HML_DARK : '#287ba2'); }
  g.restore();
  // the battlements stand free over the top
  g.fillStyle = HML_BLUE; for (let i = 0; i < 4; i++) g.fillRect(X(0.355 + i * 0.086), Y(0.066), X(0.055), Y(0.03));
}
// Häme castle over its lake shore: the long roof, the two spires, the low wing and its reflection
function drawCastle(g, w, h) {
  const X = (v) => v * w, Y = (v) => v * h;
  const shapes = [
    [[[0.05, 0.42], [0.12, 0.27], [0.34, 0.27], [0.38, 0.42], [0.38, 0.62], [0.05, 0.62]], HML_BLUE], [[[0.33, 0.62], [0.33, 0.26], [0.42, 0.02], [0.51, 0.26], [0.51, 0.62]], '#5aa9c8'],
    [[[0.51, 0.62], [0.51, 0.3], [0.58, 0.3], [0.58, 0.62]], '#7cbdd5'], [[[0.57, 0.62], [0.57, 0.27], [0.645, 0.06], [0.72, 0.27], [0.72, 0.62]], HML_BLUE],
    [[[0.7, 0.62], [0.72, 0.47], [0.93, 0.47], [0.98, 0.62]], '#5aa9c8'],
  ];
  g.save(); g.lineJoin = 'round'; g.strokeStyle = '#eef7fa'; g.lineWidth = h * 0.035;
  for (const [p] of shapes) { g.beginPath(); p.forEach(([x, y], i) => (i ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y)))); g.closePath(); g.stroke(); }
  for (const [p, c] of shapes) flat(g, p.map(([x, y]) => [X(x), Y(y)]), c);
  flat(g, [[X(0.33), Y(0.26)], [X(0.42), Y(0.02)], [X(0.51), Y(0.26)]], HML_DARK); flat(g, [[X(0.57), Y(0.27)], [X(0.645), Y(0.06)], [X(0.72), Y(0.27)]], HML_DARK);
  flat(g, [[X(0.05), Y(0.42)], [X(0.12), Y(0.27)], [X(0.34), Y(0.27)], [X(0.34), Y(0.42)]], '#246f95');
  g.fillStyle = '#eaf6fa'; for (const [a, b] of [[0.1, 0.48], [0.17, 0.48], [0.24, 0.48], [0.4, 0.36], [0.4, 0.48], [0.45, 0.42], [0.63, 0.38], [0.63, 0.5], [0.78, 0.53], [0.85, 0.53]]) g.fillRect(X(a), Y(b), X(0.02), Y(0.05));
  // the shore's trees and the water's strokes
  g.fillStyle = HML_DARK; for (let i = 0; i < 22; i++) { const x = 0.03 + i * 0.044, r = 0.02 + ((i * 7) % 4) * 0.006; g.beginPath(); g.ellipse(X(x), Y(0.63), X(r), Y(r * 2.4), 0, 0, 7); g.fill(); }
  g.fillStyle = '#6db4cf'; for (let i = 0; i < 26; i++) g.fillRect(X(0.04 + ((i * 31) % 24) / 26 * 0.8), Y(0.7 + i * 0.0105), X(0.1 + ((i * 13) % 6) / 40), Math.max(2, h * 0.018));
  g.restore();
}
const HAMEENLINNA = {
  paint: 0xf5f6f5,
  tex: () => canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    common(g, { line: '1', dest: 'Loimalahti', led: '#f4f7ff', plate: 'HML-264', country: 'FIN', num: '264', ink: '#26292c', inkRgb: '60,64,68', patches: [HML_RED, HML_BLUE, '#ffffff', '#ffffff'] });
    // the tower lies on its side in the top row (its foot to the left), the castle and the name stand beside it
    ground(g, 0, 0, 780, 160, '90,160,190');
    g.save(); g.translate(424, 4); g.rotate(Math.PI / 2); drawTower(g, 152, 420); g.restore();
    g.save(); g.translate(440, 4); drawCastle(g, 330, 152); g.restore();
    ground(g, 800, 0, 700, 160, '255,255,255');
    drawDiamond(g, 868, 80, 112, 146);
    text(g, 'LÄNSILINJAT', 950, 84, 92, { weight: '800', align: 'left', sx: 0.86, fill: '#f6f8f8' });
    drawDiamond(g, 1620, 80, 200, 150);
    // the nose: white, a dark chin under the windscreen with the maker's name, a slot over the plate
    fillPanel(g, nose, '#f5f6f5');
    g.fillStyle = '#17191b'; g.beginPath(); g.moveTo(nose.X(-1.02), nose.Y(1.12)); g.lineTo(nose.X(1.02), nose.Y(1.12)); g.bezierCurveTo(nose.X(0.86), nose.Y(0.94), nose.X(0.78), nose.Y(0.88), nose.X(0.6), nose.Y(0.88));
    g.lineTo(nose.X(-0.6), nose.Y(0.88)); g.bezierCurveTo(nose.X(-0.78), nose.Y(0.88), nose.X(-0.86), nose.Y(0.94), nose.X(-1.02), nose.Y(1.12)); g.fill();
    text(g, 'SCANIA', nose.X(0), nose.Y(0.985), 34, { sx: 1.4, fill: '#cfd4d8' });
    g.fillStyle = '#1d2022'; g.beginPath(); g.roundRect(nose.X(-0.42), nose.Y(0.7), nose.X(0.42) - nose.X(-0.42), 22, 11); g.fill();
    text(g, '264', nose.X(0.62), nose.Y(0.55), 44, { fill: '#26292c' });
    // the tail: the ribbon goes on across it, over the name and the number
    fillPanel(g, back, '#f5f6f5', '#d9dcdc', 0.4);
    g.strokeStyle = HML_RED; g.lineCap = 'butt'; g.lineWidth = 0.085 * back.k;
    const B = (...c) => { g.beginPath(); g.moveTo(back.X(c[0]), back.Y(c[1])); for (let i = 2; i < c.length; i += 6) g.bezierCurveTo(back.X(c[i]), back.Y(c[i + 1]), back.X(c[i + 2]), back.Y(c[i + 3]), back.X(c[i + 4]), back.Y(c[i + 5])); g.stroke(); };
    B(-1.32, 1.02, -1.0, 0.98, -0.95, 0.62, -0.62, 0.62, -0.3, 0.62, -0.32, 0.98, -0.02, 0.98, 0.4, 0.98, 0.5, 0.66, 1.32, 0.86);
    text(g, 'LÄNSILINJAT', back.X(0.12), back.Y(0.75), 40, { weight: '800', align: 'left', sx: 0.86, fill: '#26292c' });
    drawDiamond(g, back.X(-0.62), back.Y(0.84), 62, 76);
    text(g, '264', back.X(0.93), back.Y(1.04), 40, { align: 'right', fill: '#26292c' });
  }),
  dress({ sideL, front, atlas, roundDoors, WIN1, ZR }) {
    const on = (polys, o = {}) => sideL(polys, { offset: 0.0065, minFacing: 0.2, ...o });
    // a piece with a drawing, lying the way it lies in the atlas on both sides
    const both = (z0, y0, z1, y1, r, left = true, right = true) => {
      if (right) atlas.add(on(rect(z0, y0, z1, y1), { offset: 0.007 }).uvRect(flipU(r)));
      if (left) atlas.add(on(rect(z0, y0, z1, y1), { offset: 0.007 }).uvRect(r).mirrored());
    };
    const tower = (z, y0, y1, left) => {
      const w = (y1 - y0) * 152 / 420, s = turned(on(rect(z - w / 2, y0, z + w / 2, y1), { offset: 0.007 }), left).uvRect(ART(4, 420));
      atlas.add(left ? s.mirrored() : s);
    };
    const W = [0.1, 0.1, 0.1, 0.11, 0.12, 0.11, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.11, 0.11, 0.1];
    // the left side ahead of the front wheel: down from the windscreen's corner, round the tower and into the arch
    const loop = [[-5.68, 1.5], [-5.36, 1.2], [-5.2, 0.86], [-4.85, 0.58], [-4.35, 0.5], [-3.92, 0.62], [-3.76, 0.9], [-3.92, 1.2], [-4.3, 1.36], [-4.66, 1.26], [-4.8, 0.98], [-4.62, 0.7], [-4.3, 0.52], [-3.95, 0.43], [-3.5, 0.41]];
    atlas.add(on(ribbon(loop, W)).uvRect(PATCH[0]).mirrored()); tower(-4.31, 0.5, 1.72, true);
    // the right side: the same loop behind the front wheel, between it and the middle door
    const back2 = loop.slice(1).map(([z, y]) => [z + 3.02, y]); back2[0] = [-2.42, 0.95];
    atlas.add(on(roundDoors(ribbon(back2, W))).uvRect(PATCH[0])); tower(-1.29, 0.5, 1.72, false);
    // over the left front wheel: out of the arch, up onto the window and back
    atlas.add(on(ribbon([[-2.38, 0.6], [-2.2, 0.86], [-2.16, 1.2], [-2.32, 1.44], [-2.54, 1.38], [-2.62, 1.09]], 0.09)).uvRect(PATCH[0]).mirrored());
    // the thin line from the roof down to the rear wheel, both sides
    atlas.add(on(rect(2.66, 0.9, 2.715, WIN1 + 0.02), { offset: 0.0068 }).uvRect(PATCH[0]).sym());
    // behind the rear wheel: from the arch into the loop round the castle and on to the tail
    const tail1 = [[3.52, 0.4], [3.86, 0.44], [4.12, 0.62], [4.26, 0.74]], tail2 = [[4.5, 1.32], [4.28, 1.45], [4.06, 1.36], [3.98, 1.1], [4.1, 0.78], [4.42, 0.54], [4.82, 0.47], [5.2, 0.62], [5.36, 0.92], [5.34, 1.24], [5.47, 1.5], [5.72, 1.58], [5.95, 1.44], [6.04, 1.2], [6.12, 1.04], [ZR - 0.05, 0.98]];
    atlas.add(on([...ribbon(tail1, 0.1), ...ribbon(tail2, 0.1)]).uvRect(PATCH[0]).mirrored());
    both(4.22, 0.78, 5.24, 1.25, ART(440, 330), true, false);
    // (the right side has its last door there: the castle stands behind it, the ribbon comes out from under the door)
    atlas.add(on(roundDoors([...ribbon([[4.9, 0.6], [5.2, 0.5], [5.65, 0.49], [5.93, 0.58], [6.08, 0.74], [ZR - 0.05, 0.83]], 0.1), ...ribbon(tail1, 0.1), ...ribbon([[3.98, 0.6], [3.66, 0.5]], 0.1)])).uvRect(PATCH[0]));
    both(4.99, 0.7, 5.93, 1.13, ART(440, 330), false, true);
    // the name up on the black over the front windows, the sign beside the destination, the number low by the front
    both(-3.75, WIN1 - 0.11, -2.75, WIN1 + 0.115, ART(804, 690));
    atlas.add(front(rect(0.86, 2.4, 1.08, 2.565), { offset: 0.0075, minFacing: 0.05 }).uvRect(ART(1520, 200)));
    both(-5.5, 0.4, -5.2, 0.52, A_NUM, true, false); both(-4.03, 0.86, -3.73, 0.98, A_NUM, false, true);
  },
};

// ---------------------------------------------------------------- Helsinki
const HSL_BLUE = '#0a75c6', HSL_GREY = '#dadedc';
// HSL's mark: a ring with eight small rings on it, a bar, HSL over HRT (the Swedish name in thin letters)
function drawHsl(g, x, cy, h, ink = '#fbfdff') {
  const r = h * 0.3, q = h * 0.085, cx = x + r + q * 2;
  g.strokeStyle = g.fillStyle = ink; g.lineWidth = h * 0.045;
  g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke();
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4, px = cx + Math.cos(a) * (r + q), py = cy + Math.sin(a) * (r + q);
    g.save(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(px, py, q, 0, 7); g.fill(); g.restore();
    g.beginPath(); g.arc(px, py, q, 0, 7); g.stroke();
  }
  const bx = cx + r + q * 2 + h * 0.2;
  g.save(); g.globalAlpha = 0.8; g.fillRect(bx, cy - h * 0.44, h * 0.085, h * 0.88); g.restore();
  text(g, 'HSL', bx + h * 0.27, cy - h * 0.22, h * 0.46, { weight: '800', align: 'left', fill: ink });
  text(g, 'HRT', bx + h * 0.27, cy + h * 0.24, h * 0.46, { weight: '300', align: 'left', fill: ink });
}
const HELSINKI = {
  paint: 0x0a75c6,
  // pale grey behind the rear axle's middle, round the corners and over the tail
  second: { at: (z) => z - 2.8, colour: 'hslgrey' },
  tex: () => canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    common(g, { line: '55', dest: 'Koskela', led: '#f4f7ff', plate: 'HSL-155', country: 'FIN', num: '1526', ink: '#fbfdff', inkRgb: '255,255,255', patches: [HSL_GREY, HSL_BLUE, '#c4cac9', '#ffffff'] });
    drawHsl(g, 14, 80, 144); ground(g, 0, 0, 420, 160, '255,255,255');
    fillPanel(g, nose, HSL_BLUE, '#0861a8', 0.36);
    g.fillStyle = '#12171c'; g.fillRect(nose.X(-1), nose.Y(1.1), nose.X(1) - nose.X(-1), 18);
    text(g, 'SCANIA', nose.X(0), nose.Y(0.98), 34, { sx: 1.35, fill: '#e8f1f8' });
    // (drawn apart: the mark's rings cut holes in what lies under them)
    const c = document.createElement('canvas'); c.width = 420; c.height = 160; drawHsl(c.getContext('2d'), 14, 80, 144);
    g.drawImage(c, nose.X(0) - 105, nose.Y(0.78) - 40, 210, 80);
    text(g, '1526', nose.X(0.62), nose.Y(0.53), 42, { fill: '#fbfdff' });
    fillPanel(g, back, HSL_GREY, '#c4cac9', 0.4);
    const d = document.createElement('canvas'); d.width = 420; d.height = 160; drawHsl(d.getContext('2d'), 14, 80, 144, HSL_BLUE);
    g.drawImage(d, back.X(-0.92), back.Y(1.06), 294, 112);
    text(g, '1526', back.X(0.94), back.Y(1.02), 44, { align: 'right', fill: '#2a3138' });
    text(g, 'hsl.fi', back.X(0.94), back.Y(0.82), 40, { align: 'right', weight: '500', fill: HSL_BLUE });
  }),
  // the roof's fairing is white from where the grey begins
  fairing: 1.7,
  dress({ sideL, top, atlas, both, YB, WIN0, WIN1, YR, ZR }) {
    // the last third is pale grey, its edge a curve from the window's foot down to the door
    const edge = Array.from({ length: 9 }, (_, i) => { const t = i / 8; return [2.78 - 0.6 * Math.pow(t, 1.7), WIN0 - t * (WIN0 - YB - 0.005)]; });
    both([[...edge, [2.81, YB + 0.005], [2.81, WIN0]]], PATCH[0]);
    both([[[2.2, WIN1 - 0.01], [2.81, WIN1 - 0.01], [2.81, YR + 0.02], [1.75, YR + 0.02]]], PATCH[0]);
    atlas.add(top([[-1.3, 1.95], [-0.9, 1.74], [0, 1.62], [0.9, 1.74], [1.3, 1.95], [1.3, 2.81], [-1.3, 2.81]], { offset: 0.003, minFacing: 0.05 }).uvRect(PATCH[0]));
    // the blue post behind the front door, up through the black of the windows
    atlas.add(sideL(rect(-4.115, WIN0 - 0.01, -3.9, YR), { offset: 0.0062, minFacing: 0.1 }).uvRect(PATCH[1]).sym());
    // the mark with the number under it, between the front door and the wheel
    const m = rect(-4.08, 0.8, -3.66, 0.96), n = rect(-3.95, 0.64, -3.73, 0.73), r = ART(0, 420, 0, 160);
    atlas.add(sideL(m, { offset: 0.008 }).uvRect(flipU(r)), sideL(m, { offset: 0.008 }).uvRect(r).mirrored(), sideL(n, { offset: 0.008 }).uvRect(flipU(A_NUM)), sideL(n, { offset: 0.008 }).uvRect(A_NUM).mirrored());
  },
};

// ---------------------------------------------------------------- Riga
const RIG_BLUE = '#2a3d9c', RIG_INK = '#23306f';
// Rīgas satiksme's sign: a blue quarter ring, a red dot in it, a golden S under both
function drawRs(g, cx, cy, h) {
  g.save(); g.translate(cx, cy); g.scale(h / 100, h / 100); g.lineCap = 'butt';
  g.strokeStyle = RIG_BLUE; g.lineWidth = 21; g.beginPath(); g.arc(-4, 2, 31, Math.PI, Math.PI * 1.62); g.stroke();
  g.strokeStyle = '#d59a2b'; g.lineWidth = 20; g.beginPath(); g.moveTo(-46, 37); g.lineTo(-10, 37); g.bezierCurveTo(30, 37, 26, 10, 29, -8); g.bezierCurveTo(32, -28, 40, -36, 56, -38); g.stroke();
  g.fillStyle = '#c8232c'; g.beginPath(); g.arc(-3, 5, 12.5, 0, 7); g.fill();
  g.restore();
}
// the city's small arms: a grey shield, crossed keys and a cross over them
function drawArms(g, cx, cy, h) {
  g.save(); g.translate(cx, cy); g.scale(h / 100, h / 100);
  const sh = (k) => { g.beginPath(); g.moveTo(-34 * k, -46 * k); g.lineTo(34 * k, -46 * k); g.lineTo(34 * k, 8 * k); g.bezierCurveTo(34 * k, 34 * k, 14 * k, 44 * k, 0, 50 * k); g.bezierCurveTo(-14 * k, 44 * k, -34 * k, 34 * k, -34 * k, 8 * k); g.closePath(); g.fill(); };
  g.fillStyle = '#6b7075'; sh(1); g.fillStyle = '#dfe2e3'; sh(0.88);
  g.strokeStyle = '#3c4247'; g.lineWidth = 7; g.beginPath(); g.moveTo(-18, 28); g.lineTo(16, -12); g.moveTo(18, 28); g.lineTo(-16, -12); g.moveTo(0, -36); g.lineTo(0, -16); g.moveTo(-8, -28); g.lineTo(8, -28); g.stroke();
  g.fillStyle = '#3c4247'; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 18, -14, 7, 0, 7); g.fill(); }
  g.restore();
}
const SKIRT = 0.7;
const RIGA = {
  paint: 0xf3f4f1, whiteEdge: true,
  // the blue skirt
  second: { at: (z, y) => SKIRT - y, colour: 'rigablue' },
  tex: () => canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    common(g, { line: '22', dest: 'Lidosta', led: '#ff9022', plate: 'RS-2201', country: 'LV', num: '69422', ink: RIG_INK, inkRgb: '35,48,111', patches: [RIG_BLUE, '#ffffff', '#ffffff', '#ffffff'] });
    ground(g, 0, 0, 620, 160, '60,70,120');
    text(g, 'Rīgas satiksme', 12, 84, 62, { weight: '500', align: 'left', fill: '#2d3350' }); drawRs(g, 540, 80, 130);
    // the nose: white, the blue along its foot dipping in the middle
    const foot = (p, y0, y1) => { g.fillStyle = RIG_BLUE; g.beginPath(); g.moveTo(p.X(-1.3), p.Y(y0)); g.bezierCurveTo(p.X(-0.9), p.Y(y0 - 0.02), p.X(-0.8), p.Y(y1), p.X(-0.5), p.Y(y1)); g.lineTo(p.X(0.5), p.Y(y1)); g.bezierCurveTo(p.X(0.8), p.Y(y1), p.X(0.9), p.Y(y0 - 0.02), p.X(1.3), p.Y(y0)); g.lineTo(p.X(1.3), p.y + p.h); g.lineTo(p.X(-1.3), p.y + p.h); g.closePath(); g.fill(); };
    fillPanel(g, nose, '#f3f4f1'); foot(nose, 0.7, 0.58);
    text(g, 'SCANIA', nose.X(0), nose.Y(0.92), 34, { sx: 1.35, fill: '#5c6066' });
    text(g, '69422', nose.X(-0.6), nose.Y(1.0), 40, { fill: RIG_INK });
    drawArms(g, nose.X(0.55), nose.Y(0.98), 52); drawRs(g, nose.X(0.71), nose.Y(0.98), 48);
    fillPanel(g, back, '#f3f4f1', RIG_BLUE, 0.7);
    text(g, '69422', back.X(0.94), back.Y(1.0), 46, { align: 'right', fill: RIG_INK });
    drawRs(g, back.X(-0.82), back.Y(0.93), 74); text(g, 'Rīgas satiksme', back.X(-0.67), back.Y(0.93), 36, { weight: '500', align: 'left', fill: '#2d3350' });
  }),
  dress({ sideL, atlas, both, WIN0, HZ, AY }) {
    // the skirt is humped over each wheel up to the windows' foot
    const R = 0.78, hump = (z) => { const o = []; for (let i = 0; i <= 16; i++) { const a = Math.PI - i / 16 * Math.PI, y = AY + Math.sin(a) * R; if (y > SKIRT) o.push([z + Math.cos(a) * R, Math.min(WIN0, y)]); } return o; };
    both([-HZ, HZ].map((z) => [[z - R * 0.96, SKIRT - 0.01], ...hump(z), [z + R * 0.96, SKIRT - 0.01]]), PATCH[0]);
    const sign = rect(-4.9, 0.83, -4.0, 1.055), num = rect(-2.1, 0.9, -1.72, 1.05), r = ART(0, 616, 0, 156);
    const on = (p) => sideL(p, { offset: 0.008 });
    atlas.add(on(sign).uvRect(r).mirrored(), on(num).uvRect(A_NUM).mirrored(), on(num).uvRect(flipU(A_NUM)), on(sign.map(([z, y]) => [z + 3.7, y])).uvRect(flipU(r)));
  },
};

export const LIVERIES = { rapla: RAPLA, hameenlinna: HAMEENLINNA, helsinki: HELSINKI, riga: RIGA };
