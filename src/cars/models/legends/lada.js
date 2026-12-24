// Lada 1200 (VAZ-2101, 1970 to 1988): the boxy three box saloon of every folk rally's cheapest class, 4.07 x 1.61 m, wheelbase 2.424, here
// lowered by some 4 cm on white steel wheels, with two long range lamps on the bumper, mud flaps and an aerial.
import { classic, tube, lathe, rect, box, blob, cyl, fromGeo, CELL, THREE } from './classic.js';

export const buildLada = () => classic({
  id: 'lada',
  dims: { length: 4.07, width: 1.61, height: 1.4, wheelbase: 2.424, track: 1.38, wheelRadius: 0.288 }, fo: 0.66,
  body: (F, R) => ({
    ds: 0.075, dzMax: 0.17,
    top: [[F, 0.5], [F + 0.006, 0.6, 0.02], [F + 0.02, 0.785, 0.02], [F + 0.05, 0.812, 0.02], [F + 0.5, 0.862, 0.3], [-0.78, 0.908, 0.1], [-0.69, 0.92, 0.02], [-0.235, 1.345, 0.12],
      [0.2, 1.4, 0.5], [0.7, 1.395, 0.3], [1.0, 1.34, 0.12], [1.35, 0.96, 0.05], [1.7, 0.945, 0.2], [R - 0.06, 0.92, 0.025], [R - 0.02, 0.895, 0.02], [R - 0.004, 0.6, 0.02], [R, 0.5]],
    bottom: [[F, 0.5], [F + 0.006, 0.38, 0.03], [F + 0.06, 0.27, 0.04], [-1.0, 0.19, 0.1], [1.2, 0.19, 0.1], [R - 0.1, 0.29, 0.05], [R - 0.004, 0.38, 0.03], [R, 0.5]],
    w: [[F, 0.735], [F + 0.25, 0.768], [-0.9, 0.79], [0, 0.803], [1.0, 0.8], [R - 0.3, 0.775], [R, 0.74]],
    yWaist: 0.6, tuck: 0.05, ySill: 0.19, yBelt: [[F, 0.775], [-0.7, 0.83], [0.4, 0.84], [1.1, 0.848], [R, 0.845]], sh: 0.012, ledge: 0.024, th: 0.27, thc: 0.1,
    rr: [[F, 0.03], [-0.75, 0.035], [-0.25, 0.055], [0.9, 0.06], [1.4, 0.035], [R, 0.03]], crown: [[F, 0.012], [-0.7, 0.025], [0, 0.035], [1.3, 0.025], [R, 0.012]],
    bow: [[F, 0.05], [F + 0.3, 0.05], [-0.7, 0.12], [-0.2, 0.05], [0.5, 0], [1.0, 0.04], [1.4, 0.06], [R - 0.3, 0.05], [R, 0.05]], bowN: [[F, 4], [-0.6, 2.2], [1.3, 2.4], [R - 0.3, 4], [R, 4]],
  }),
  arch: { f: 0.33, r: 0.325, y: 0.305 },
  side: [[[-0.555, 0.915], [0.2, 0.92], [0.2, 1.293], [-0.165, 1.283]], [[0.265, 0.92], [0.93, 0.925], [0.955, 0.97], [0.83, 1.283], [0.265, 1.293]]],
  ws: [0.655, -0.665, 0.555, -0.26], rw: [0.64, 1.31, 0.57, 1.035], frameWs: 'chrome',
  lines: [[[-0.68, 0.24], [-0.69, 0.6], [-0.655, 0.91]], [[0.232, 0.24], [0.232, 0.92]], [[-0.68, 0.24], [0.232, 0.24]], [[0.232, 0.24], [0.8, 0.24], [0.87, 0.45], [0.97, 0.62], [0.985, 0.94]]],
  linesTop: [[[0.68, -1.8], [0.7, -0.77]], [[0, -0.77], [0.7, -0.77]], [[0.62, 1.42], [0.57, 1.95], [0.54, 2.17]], [[0, 1.42], [0.62, 1.42]]], linesRear: [[[0.54, 0.905], [0.54, 0.6]], [[0, 0.6], [0.54, 0.6]]],
  handles: [[0.11, 0.79], [0.86, 0.79]], gutter: [-0.2, 0.7, [[-0.66, 0.935], [-0.245, 1.305], [0.2, 1.327], [0.86, 1.314]]],
  bumperF: { y: 0.465, h: 0.08, out: 0.05, wrap: 0.33, over: [0.42], round: 0.25 }, bumperR: { y: 0.475, h: 0.08, out: 0.05, wrap: 0.36, over: [0.42], round: 0.25 },
  grille: { poly: [[-0.695, 0.585], [0.695, 0.585], [0.695, 0.755], [-0.695, 0.755]], ring: 'chrome', art: true },
  heads: [{ x: 0.58, y: 0.667, r: 0.086 }],
  frontBits: [['amber', [[0.5, 0.527], [0.68, 0.527], [0.68, 0.565], [0.5, 0.565]]], ['chrome', [[-0.03, 0.69], [0.03, 0.69], [0.03, 0.735], [-0.03, 0.735]]]],
  tails: [['chrome', [[0.57, 0.57], [0.69, 0.57], [0.69, 0.805], [0.57, 0.805]]], ['amber', [[0.58, 0.705], [0.68, 0.705], [0.68, 0.795], [0.58, 0.795]]], ['reflector', [[0.58, 0.58], [0.68, 0.58], [0.68, 0.697], [0.58, 0.697]]]],
  plate: { f: 0.355, fo: 0.02, r: 0.7, text: 'LAD-012', black: true, w: 0.4 }, mirror: { y: 0.91, z: -0.45, w: 0.05, h: 0.09, out: 0.1 },
  name: { at: [0.17, 0.825, 0.47, 0.875] },
  art: { grille: bars, lamp: spotArt, name: (g, w, h) => { g.fillStyle = '#f2f4f5'; g.font = `bold ${h * 0.86}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('LADA 1200', w / 2, h / 2, w * 0.98); } },
  wheel: { style: 'steel', rimR: 0.176, width: 0.165, pal: 'whitealloy', holes: 8 },
  extra: ({ dc, pr, pal, atlas, F, R, HZ }) => {
    // the quarter lights' bars, the air slots before the windscreen, the side winkers
    pal.add(dc.side([rect(-0.275, 0.915, -0.257, 1.2), rect(0.735, 0.92, 0.753, 1.29)], { offset: 0.0095 }).pal('chrome').sym());
    pal.add(dc.top([[-0.45, -0.748], [0.45, -0.748], [0.45, -0.728], [-0.45, -0.728]], { offset: 0.005, minFacing: 0.3 }).pal('line'));
    pal.add(blob(0.02, 0.028, 0.05, { p: [pr.sideX(F + 0.24, 0.68), 0.68, F + 0.24] }, 'amber', 3, 4).sym());
    pal.add(ring(0.58, 0.667, pr.frontZ(0.58, 0.667) - 0.012, 0.086, 0.05).sym());
    for (const x of [-0.21, 0.21]) spot(pal, atlas, x, 0.605, pr.frontZ(x, 0.605) - 0.115, 0.08);
    for (const [z, h] of [[-HZ + 0.37, 0.2], [HZ + 0.36, 0.22]]) pal.add(box(0.19, h, 0.008, { p: [0.68, 0.08 + h / 2, z], r: [0.08, 0, 0] }, 'reflector').sym());
    pal.add(cyl(0.018, 0.018, 0.5, 10, { p: [0.42, 0.274, R - 0.38], r: [Math.PI / 2, 0, 0] }, 'steel', true),
      cyl(0.016, 0.016, 0.01, 10, { p: [0.42, 0.274, R - 0.14], r: [Math.PI / 2, 0, 0] }, 'well'));
    const x = -0.66, z = -0.86, y = pr.topY(x, z);
    pal.add(tube([[x, y - 0.01, z], [x - 0.01, y + 0.3, z + 0.12], [x - 0.02, y + 0.78, z + 0.34]], 0.0035, null, 'steel', 4)); pal.add(blob(0.03, 0.02, 0.03, { p: [x, y, z] }, 'plastic', 2, 4));
  },
  paint: 0xd09a34,
});
// a round lamp's bright rim, d deep, its face towards the front
function ring(x, y, z, r, d) {
  const s = lathe([[r * 1.2, -d], [r * 1.18, 0.004], [r * 1.1, 0.012], [r, 0]], 'chrome', 24);
  return s.xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(x, y, z));
}
// a long range lamp on its foot: a black bowl, a bright ring, its yellow glass (the picture's square lamp place)
function spot(pal, atlas, x, y, z, r) {
  const turn = (s) => s.xform(new THREE.Matrix4().makeRotationY(Math.PI / 2)).xform(new THREE.Matrix4().makeTranslation(x, y, z));
  pal.add(ring(x, y, z, r * 0.9, 0.012), turn(lathe([[0.001, -0.075], [r * 0.5, -0.07], [r * 0.92, -0.045], [r * 1.06, -0.012]], 'gloss', 22)));
  pal.add(box(0.02, 0.09, 0.02, { p: [x, y - r * 1.05 - 0.03, z + 0.035] }, 'plastic'));
  const g = fromGeo(new THREE.CircleGeometry(r * 0.97, 22), { p: [x, y, z - 0.005], r: [0, Math.PI, 0] });
  atlas.add(g.uvRect(CELL.lamp.uv));
}
function spotArt(g, w, h) {
  g.fillStyle = '#6d5a12'; g.fillRect(0, 0, w, h);
  g.save(); g.scale(w, h);
  const r = g.createRadialGradient(0.45, 0.4, 0.02, 0.5, 0.5, 0.52);
  r.addColorStop(0, '#fffbe0'); r.addColorStop(0.4, '#f6e27a'); r.addColorStop(0.85, '#cfa92a'); r.addColorStop(1, '#8a6c14'); g.fillStyle = r; g.fillRect(0, 0, 1, 1); g.restore();
  g.strokeStyle = 'rgba(90,70,10,0.35)'; g.lineWidth = 3; for (let x = 14; x < w; x += 22) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
}
// the grille: fine bright bars over black, thin uprights between
function bars(g, w, h) {
  g.fillStyle = '#0a0b0c'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#c3c7cb'; for (let i = 0; i < 8; i++) g.fillRect(0, h * (i + 0.5) / 8 - 3.5, w, 7);
  g.fillStyle = '#2c2f32'; for (let i = 0; i < 30; i++) g.fillRect(w * (i + 0.5) / 30 - 1.5, 0, 3, h);
}
