// Pärnu Haigla, the county hospital at Ristiku 1 (Martin, 8 Dec 2026: "also detail pärnu haigla which is a bit more far
// away"), from his two Street View shots (the main entrance from the south, July 2023; the south-west side from Oja tn,
// Sept 2025) and the Land Board's oblique air photos of 2023 and 2024 (measured, never pasted):
//   - the tall slab in the middle: white, its rows of dark windows a storey apart, grey bands between them;
//   - the glass stair tower over the entrance: grey, a blue-green glass strip up its middle, the hospital's blue
//     four-petal sign at its foot;
//   - the main entrance on the south: a dark curved front, glass doors at the bottom, the name in white along its top;
//   - the three- to five-storey wings: light grey with white floor bands and the thin pastel green lines of his
//     Oja tn shot, rows of paired windows; the low white blocks to the east with long window bands; the glazed ground
//     floor of the west wing;
//   - three white flags on the island in front of the entrance, the tower's pointed glass top.
// The map's block (LOD2 10_4 base 488) is painted a wall at a time through skinHouses at 6 px a metre (it is big and
// seen from far; the entrance at 18 for its name), the flags and the glass top are one small plain-colour mesh, when the car comes within 450 m.
// Window counts are fitted to each wall (guessed where no shot shows it). No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { setHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { PRN_PREVIEW } from '../../city.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 488)
export function haiglaWalls(walls) {
  setHouseColours(walls, '10_4', 5600, 1760, [{ base: 488, x: 5735, z: 1757, wall: 0xe8eae9, roof: 0x8d9093, reach: 125, plain: true }]);
}

const GLASS = '#4f5d6c', WHITE = '#eceeed', GREY = '#c5c9ca', BAND = '#f4f5f4', GREEN = '#9ccaa3', DARK = '#33383e';
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const near = (W, x, z, r) => Math.hypot(W.mid[0] - x, W.mid[1] - z) < r;
const STOREY = 3.3;
// the storeys' window rows, on one grid for every wall; a window only where the wall stands round it (one plane of the
// block can be a low wing at one end and the slab at the other)
function rows(W, f) { for (let y = 0.9; y + 1.5 < W.peak - 0.6; y += STOREY) f(y); }
const fits = (W, x0, x1, y0, y1) => Math.min(W.topAt(x0), W.topAt(x1), W.topAt((x0 + x1) / 2)) > y1 + 0.5 && Math.max(W.botAt(x0), W.botAt(x1)) < y0 - 0.25;
// (in the Blender preview a pane is told to the painter as a window, so it gets a sash and a sill: frontfine.js)
const glazed = (P, x0, y0, x1, y1, col, o) => (PRN_PREVIEW ? P.win(x0, y0, x1, y1, { frame: '#e9ebea', glass: col, bars: 0, ...o }) : P.r(x0, y0, x1, y1, col));
const pane = (P, W, x0, x1, y0, y1, col, o) => { if (fits(W, x0, x1, y0, y1)) glazed(P, x0, y0, x1, y1, col, o); };

// the entrance's curved front: its pieces in order from the west, where each begins along the curve (m)
const CURVE = [[5726.9, 1799.4, 0], [5729.6, 1800.0, 2.4], [5732.7, 1799.7, 5.6], [5735.2, 1798.8, 8.8], [5737.2, 1797.1, 11.0], [5738.8, 1795.1, 14.1]];
const NAME_AT = 5.4;   // the name's middle, along the curve

function entrance(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.r(0, P.y0, len, P.y1, DARK);
  const c = CURVE.find((q) => Math.hypot(q[0] - W.mid[0], q[1] - W.mid[1]) < 1.0);
  // tall dark glass between thin mullions, the doors at the bottom of the front pieces
  for (let x = 0.6; x < len - 0.3; x += 1.2) P.r(x, 0.2, x + 0.06, top - 2.2, '#4a535c');
  P.r(0, top - 2.2, len, top - 0.15, '#2a2e33');
  if (c && c[2] > 1 && c[2] < 9) { P.r(0.2, P.y0, len - 0.2, 3.2, '#7f97a8'); for (let x = 0.2; x < len - 0.2; x += 1.0) P.r(x, P.y0, x + 0.07, 3.2, '#2e3237'); P.r(0, 3.2, len, 3.6, '#d9dcdd'); }
  // (the preview's: the same panes in Blender's frames)
  if (PRN_PREVIEW) {
    const n = Math.max(1, Math.round(len / 2.4)), front = c && c[2] > 1 && c[2] < 9;
    for (let k = 0; k < n; k++) {
      const x0 = 0.12 + ((len - 0.24) * k) / n, x1 = 0.12 + ((len - 0.24) * (k + 1)) / n;
      P.win(x0, front ? 3.65 : 0.3, x1, top - 2.25, { frame: '#3c434a', glass: DARK, bars: 1 });
      if (front) P.win(x0, 0.25, x1, 3.1, { frame: '#3c434a', glass: '#7f97a8', bars: 1 });
    }
  }
  if (c) P.text('Pärnu Haigla', NAME_AT - c[2], top - 1.15, 1.0, '#f4f6f7', '700 %px Arial, sans-serif');
}

// the stair tower: grey, the glass strip up its middle, the blue sign at its foot to the south
function tower(P, W) {
  const len = W.len;
  P.r(0, P.y0, len, P.y1, '#c3c7c9');
  const a = len * 0.3, b = len * 0.7;
  P.r(a, P.y0, b, P.y1, '#5d8e9c');
  for (let y = W.foot + 1.0; y < P.y1; y += 1.1) P.r(a, y, b, y + 0.06, '#8fb3bc');
  P.r(a + (b - a) / 2 - 0.03, P.y0, a + (b - a) / 2 + 0.03, P.y1, '#8fb3bc');
  if (W.nz > 0.85 && len > 3.5) {          // the sign: four blue petals
    const cx = len / 2, cy = W.foot + 2.4;
    for (const [dx, dy] of [[0, 0.75], [0, -0.75], [0.75, 0], [-0.75, 0]]) P.poly([[cx, cy], [cx + dx + dy * 0.35, cy + dy - dx * 0.35], [cx + dx * 1.6, cy + dy * 1.6], [cx + dx - dy * 0.35, cy + dy + dx * 0.35]], '#2f6fb6');
  }
}

// the tall slab: white, a row of dark windows a storey, grey bands joining them
function slab(P, W) {
  const len = W.len;
  P.r(0, P.y0, len, P.y1, WHITE);
  const m = n(len - 1.2, 2.4);
  rows(W, (y) => {
    P.r(0.6, y + 0.15, len - 0.6, y + 1.55, '#d3d6d7');
    for (let k = 0; k < m; k++) { const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m; if (fits(W, x - 0.7, x + 0.7, y, y + 1.5)) { glazed(P, x - 0.7, y, x + 0.7, y + 1.5, GLASS, { bars: 1 }); if (!PRN_PREVIEW) P.r(x - 0.7, y + 1.2, x + 0.7, y + 1.5, '#6c7a88'); } }
  });
}

// the wings: light grey, white floor bands with a thin green line, paired windows
function wing(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, GREY);
  const hall = !raised && W.mid[0] < 5700 && W.nz > 0.2;               // the west wing's glazed ground floor (Oja tn shot)
  const m = n(len - 1.6, 2.8);
  rows(W, (y) => {
    P.r(0, y - 0.6, len, y - 0.25, BAND); P.r(0, y - 0.45, len, y - 0.2, GREEN);
    if (hall && y < 2 && PRN_PREVIEW) { const c = Math.max(1, Math.round((len - 0.8) / 4.5)), w = (len - 0.8) / c; for (let i = 0; i < c; i++) pane(P, W, 0.4 + i * w, 0.4 + (i + 1) * w, 0.36, 3.0, '#617384', { bars: 2, sill: 0 }); return; }
    if (hall && y < 2) { pane(P, W, 0.4, len - 0.4, 0.2, 3.0, '#617384'); for (let x = 0.4; x < len - 0.4; x += 1.5) pane(P, W, x, x + 0.08, 0.2, 3.0, '#d9dcdd'); return; }
    for (let k = 0; k < m; k++) { const x = 0.8 + ((k + 0.5) * (len - 1.6)) / m; pane(P, W, x - 1.2, x - 0.08, y, y + 1.5, GLASS); pane(P, W, x + 0.08, x + 1.2, y, y + 1.5, GLASS); }
  });
  if (!raised) P.r(0, P.y0, len, 0.35, '#a9adae');
}

// the low white blocks: long window bands
function low(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, WHITE);
  rows(W, (y) => { if (!fits(W, 0.5, len - 0.5, y + 0.1, y + 1.4)) return; if (PRN_PREVIEW) { const c = Math.max(1, Math.round((len - 1) / 5.4)), w = (len - 1) / c; for (let i = 0; i < c; i++) glazed(P, 0.5 + i * w, y + 0.1, 0.5 + (i + 1) * w, y + 1.4, '#5a6774', { bars: 2 }); return; } P.r(0.5, y + 0.1, len - 0.5, y + 1.4, '#5a6774'); for (let x = 0.5; x < len - 0.5; x += 1.8) P.r(x, y + 0.1, x + 0.08, y + 1.4, '#e4e6e6'); });
  if (!raised) P.r(0, P.y0, len, 0.3, '#b5b8b9');
}

// The map's block stands with its feet about 5 m under the ground here, and a front's picture is stretched over the
// whole wall from its ground line down: draw in true heights and squash them to that (the name keeps its shape)
function trueHeights(P, W) {
  const gl = W.ylo - W.yref;
  if (gl > P.y0 - 0.05) return P;
  const k = (P.y1 - P.y0) / (P.y1 - gl), m = (y) => P.y0 + (y - gl) * k, c = P.c;
  return {
    ...P, y0: gl,
    r: (x0, a, x1, b, col) => P.r(x0, m(a), x1, m(b), col),
    win: (x0, a, x1, b, o) => P.win(x0, m(a), x1, m(b), o),
    poly: (pts, col) => P.poly(pts.map(([x, y]) => [x, m(y)]), col),
    text(str, x, y, size, col, font) {
      c.save(); c.translate(P.X(x), P.Y(m(y))); c.scale(1, k);
      c.font = font.replace('%', Math.max(4, Math.round(size * P.ppm))); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(str, 0, 0); c.restore();
      P.said(x - str.length * size * 0.29, m(y - size / 2), x + str.length * size * 0.29, m(y + size / 2));
    },
  };
}

function paint(P0, W) {
  const P = trueHeights(P0, W);
  if (W.foot < 1.6 && CURVE.some((q) => Math.hypot(q[0] - W.mid[0], q[1] - W.mid[1]) < 1.0)) return entrance(P, W);
  if (W.len < 7 && W.peak > 22 && near(W, 5725.5, 1773, 5.5)) return tower(P, W);
  if (W.peak > 21) return slab(P, W);
  if (W.mid[0] > 5770 && W.peak < 10) return low(P, W);
  return wing(P, W);
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes();
  // the three flags on the island in front of the entrance (white, the hospital's blue sign; ~7 m from the drive)
  for (const x of [5733.6, 5735.6, 5737.6]) {
    const z = 1808.6, g = world.heightAt(x, z);
    K.post(x, z, g - 0.2, g + 8.0, 0.05, 0xeeeeee, 6);
    K.post(x, z, g + 8.0, g + 8.12, 0.08, 0xd8d8d8, 6);
    K.box(x + 0.58, z, g + 5.6, g + 7.9, 1.05, 0.03, 0, 0xf4f4f2, 0xf4f4f2);
    K.box(x + 0.58, z + 0.02, g + 6.5, g + 7.0, 0.5, 0.03, 0, 0x2f6fb6, 0x2f6fb6);
  }
  yield;
  // the stair tower's pointed glass top (at the LOD block's own height: its feet are sunk under the ground here)
  K.post(5725.9, 1773.9, 37.0, 37.4, 3.0, 0xc3c7c9, 4);
  K.post(5725.9, 1773.9, 37.4, 41.0, 2.8, 0x5d8e9c, 4, 0.12);
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 900; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const SITE = { name: 'haigla', ppm: 6, at: [5735, 1757], need: [[5650, 1700], [5825, 1700], [5650, 1815], [5825, 1815]] };
const FRONTS = [{ name: 'parnu haigla', sec: '10_4', base: 488, at: SITE.at, r: 125, spec: { kind: 'smooth', belts: false }, walls: [{ near: [5732.5, 1798.5], within: 8, ppm: 18, skip: (W) => W.len < 1.0, only: paint }, { near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || W.yhi - W.ylo < 1.6, only: paint }] }];      // (the roofs' low parapets keep the block's plain white)

export function createHaigla(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (!car || built || Math.hypot(car.x - SITE.at[0], car.z - SITE.at[1]) > 450 || !world.ready(...SITE.at) || !SITE.need.every((q) => world.ready(...q))) return;
      built = true;
      const group = still(new THREE.Group());
      scene.add(group);
      skinHouses(world, group, FRONTS, { label: 'prn haigla', shadows, ppm: SITE.ppm, far: SITE.ppm });
      jobs.add(function* () { yield* parts(world, group, shadows); }, 'prn haigla');
    },
  };
}
