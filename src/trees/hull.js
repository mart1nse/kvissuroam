// How a kind of tree fills its far sheet, and in which order a square's far trees are drawn.
//
// Martin, 29 Dec 2026, of two laps at Biķernieki: "not quite fully smooth". Weighed, the forest there was a third of a frame, twice Ahvenisto's, and
// two fifths of it one piece: the far trees of the map square one drives in (4,500 sheets, src/trees/views.js). They were drawn in the order the map
// has them, so every crown behind was worked out and then painted over, and half of each sheet is empty air: a pine's foot is one thin stem.
// Near trees first and the sheets cut close, it is the same picture.
import * as THREE from 'three';

const ON = typeof location === 'undefined' || !/[?&]treeorder=0/.test(location.search);
const CUTS = typeof location === 'undefined' || !/[?&]treehull=0/.test(location.search);
const ROWS = 48, LOW = -0.06, HIGH = 1.1;           // the sheet's height in the tree's own: a little more than CY -+ 1.1 CY of views.js

// The sheet as six corners: its foot, a knee and its top, [foot, knee, how high the knee is (-1 to 1), top], half widths of the whole sheet's (1: `rw`
// there, 1.1 crowns). The least area that holds every point of the tree seen from any side at eye level, with room for the views' own ways of
// looking (up to 7 degrees off) and for a small copy's soft rim.
export function sheetHull(geo, big, half) {
  if (!CUTS) return [1, 1, 0, 1];
  const P = geo.attributes.position, I = geo.index?.array, n = I ? I.length : P.count, wide = new Float32Array(ROWS), at = (y) => (y - LOW) / (HIGH - LOW) * ROWS;
  for (let i = 0; i < n; i += 3) {
    let lo = 1e9, hi = -1e9, r = 0;
    for (let k = 0; k < 3; k++) { const v = I ? I[i + k] : i + k, x = P.getX(v) * big, y = P.getY(v) * big, z = P.getZ(v) * big, d = Math.sqrt(x * x + z * z); if (d > r) r = d; if (y < lo) lo = y; if (y > hi) hi = y; }
    for (let k = Math.max(0, Math.floor(at(lo - 0.035))); k <= Math.min(ROWS - 1, Math.floor(at(hi + 0.035))); k++) if (r > wide[k]) wide[k] = r;
  }
  for (let k = 0; k < ROWS; k++) wide[k] = Math.min(1, wide[k] / (half * 1.1) * 1.04 + 0.05);
  let best = [1, 1, 0, 1], least = 2;
  const need = (from, to, a, c) => {          // (how wide the end at `to` is to be, the other at `from` being `a` wide)
    let w = 0; const s = to > from ? 1 : -1;
    for (let k = 0; k < ROWS; k++) for (const e of [k, k + 1]) { const t = (e - from) / (to - from); if (t <= 0.001 || t > 1.001 || (s > 0 ? k < from : k >= from)) continue; w = Math.max(w, a + (wide[k] - a) / t); }
    return Math.max(c, w);
  };
  for (let knee = 4; knee <= ROWS - 4; knee += 2) for (let a = 0.1; a <= 1.601; a += 0.05) {
    if (a < Math.max(wide[knee - 1], wide[knee])) continue;
    const foot = need(knee, 0, a, 0.05), top = need(knee, ROWS, a, 0.05), area = ((foot + a) * knee + (a + top) * (ROWS - knee)) / (2 * ROWS);
    if (area < least - 1e-6) { least = area; best = [foot, a, knee / ROWS * 2 - 1, top]; }
  }
  return least < 0.97 ? best : [1, 1, 0, 1];
}

// The far trees near first. Each piece is put in order anew once the camera has gone a good part of the way to it, one piece a frame at most: some
// 0.2 ms for 5,000 trees, and their 16 bytes each are sent once more.
const pieces = new Set(), BIN = 3, BINS = 512;
let count = null, bin = null, out = null;
export function keepOrder(im) {
  if (!ON || !im.geometry.attributes.pkIA || im.count < 24) return;
  im.userData.order = { x: Infinity, z: 0 };
  for (const k of ['pkIA', 'pkIB', 'pkIC']) im.geometry.attributes[k].setUsage(THREE.DynamicDrawUsage);
  pieces.add(im);
}
export const dropOrder = (im) => { pieces.delete(im); };
function sort(im, x, z) {
  const g = im.geometry.attributes, A = g.pkIA.array, n = A.length >> 2, step = im.scale.x, ox = im.position.x - x, oz = im.position.z - z;
  if (!count) count = new Uint32Array(BINS + 1);
  if (!bin || bin.length < n) { bin = new Uint16Array(n); out = new Uint32Array(n); }
  count.fill(0);
  for (let i = 0; i < n; i++) { const dx = A[i * 4] * step + ox, dz = A[i * 4 + 2] * step + oz, b = Math.min(BINS - 1, Math.sqrt(dx * dx + dz * dz) / BIN | 0); bin[i] = b; count[b + 1]++; }
  for (let b = 0; b < BINS; b++) count[b + 1] += count[b];
  for (let i = 0; i < n; i++) out[count[bin[i]]++] = i;
  place(g.pkIA, n, 2); place(g.pkIB, n, 1); place(g.pkIC, n, 1);
}
let spare = null;
function place(at, n, words) {
  // (as whole numbers of 32 bits, one or two a tree)
  const a = at.array, L = new Uint32Array(a.buffer, a.byteOffset, n * words);
  if (!spare || spare.length < n * 2) spare = new Uint32Array(n * 2);
  spare.set(L);
  if (words === 2) for (let k = 0; k < n; k++) { const i = out[k] * 2; L[k * 2] = spare[i]; L[k * 2 + 1] = spare[i + 1]; }
  else for (let k = 0; k < n; k++) L[k] = spare[out[k]];
  at.needsUpdate = true;
}
// each frame, the camera's place: one piece that wants it. busy: the frame has sent something big already
export function orderTrees(x, z, busy = false) {
  if (busy || !pieces.size) return;
  let want = null, most = 1;
  for (const im of pieces) {
    const o = im.userData.order, s = im.userData.sphere, dx = x - o.x, dz = z - o.z;
    if (im.parent === null) continue;
    const gone = o.x === Infinity ? 1e9 : Math.sqrt(dx * dx + dz * dz), ex = s.center.x - x, ez = s.center.z - z, off = Math.max(0, Math.sqrt(ex * ex + ez * ez) - s.radius);
    const due = gone / (20 + 0.4 * off);
    if (due > most) { most = due; want = im; }
  }
  if (!want) return;
  want.userData.order.x = x; want.userData.order.z = z;
  sort(want, x, z);
}

// The leafy trees one way from the car, [square, tree, square, tree ...], the near ones first (by 8 m: the list is sent again when its order changes)
const far = [];
export function nearFirst(list, x, z) {
  if (!ON) return;
  const n = list.length >> 1;
  for (let k = 0; k < n; k++) {
    const s = list[k * 2], i = list[k * 2 + 1], dx = s.trees[i * 6] - x, dz = s.trees[i * 6 + 2] - z, d = Math.sqrt(dx * dx + dz * dz) / 8 | 0;
    let j = k;
    for (; j > 0 && far[j - 1] > d; j--) { far[j] = far[j - 1]; list[j * 2] = list[j * 2 - 2]; list[j * 2 + 1] = list[j * 2 - 1]; }
    far[j] = d; list[j * 2] = s; list[j * 2 + 1] = i;
  }
}
