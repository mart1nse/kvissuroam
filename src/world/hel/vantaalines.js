// What is painted on the tarmac of Vantaa's kart track, and what the years left in it (src/world/hel/vantaa.js): the start grid, the
// white lines along the straight and beside the kerbs, the seams and cracks. Read off the air photo of 2026 laid out straight along
// the lap, a line's width as in his video of September 2026.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { flatPaint } from '../tln/culture.js';
import { paintScale } from '../paintscale.js';
import { at, border, tarmacEdge } from './vantaatrack.js';
import THINGS from './vantaathings.json';

const WHITE = 0xe3e2dc, GREY = 0xc9c8c4, OLD = 0xb4b3b0, CREAM = 0xd9d2b4, TAR = 0x57565a;
// the start's lanes: metres along the lap (1286 is the line) and to the left of the middle
const LEFT_OUT = [[1178, 2.85], [1195, 2.95], [1202, 3.1], [1212, 3.15], [1220, 2.75], [1228, 2.55], [1236, 2.6], [1246, 2.85], [1260, 2.9], [1285.6, 2.9]];
const LEFT_IN = [[1178.4, 1.1], [1195, 1.2], [1201, 1.4], [1210, 1.35], [1216, 1.1], [1224, 0.62], [1231, 0.6], [1240, 0.9], [1250, 1.1], [1262, 1.2], [1285.6, 0.95]];
const RIGHT_IN = [[1178.4, -1.1], [1190, -1], [1200, -0.75], [1210, -0.75], [1220, -1], [1226, -1.28], [1232, -1.32], [1240, -1.1], [1250, -0.9], [1260, -0.8], [1272, -0.86], [1285.6, -1]];
const RIGHT_OUT = [[1176, -3], [1190, -2.9], [1200, -2.6], [1210, -2.6], [1220, -2.95], [1226, -3.12], [1233, -3.1], [1242, -2.95], [1250, -2.8], [1262, -2.75], [1285.6, -2.85]];
const offAt = (L, m) => { let k = 1; while (k < L.length - 1 && m > L[k][0]) k++; const a = L[k - 1], b = L[k]; return a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (m - a[0]) / (b[0] - a[0]))); };
// lines along the borders: [side, from, to, wide, how worn]
const EDGES = [[1, 1211, 1234.5, 0.3, 0.05], [1, 1245, 1303, 0.13, 0.3], [-1, 1290, 1366, 0.13, 0.35], [-1, 935, 963, 0.15, 0.25], [1, 996, 1040, 0.16, 0.2], [-1, 1040, 1066, 0.16, 0.3], [-1, 1072, 1092, 0.15, 0.3], [1, 1124, 1160, 0.16, 0.2], [-1, 1163, 1222, 0.15, 0.25],
  [1, 527, 560, 0.12, 0.55], [1, 576, 598, 0.12, 0.5], [-1, 724, 753, 0.12, 0.5], [-1, 182, 206, 0.12, 0.6]];
// seams right across (the tarmac laid in stages, trenches dug since), and cracks along it: [metres along, off] points, wide
const SEAMS = [[230.9, 0.045], [273, 0.03], [450.2, 0.045], [460.7, 0.08], [461.5, 0.035], [842, 0.03], [881.2, 0.04], [892, 0.045], [901.4, 0.06], [904.7, 0.045], [1015, 0.03], [1039.4, 0.03], [8.3, 0.03], [642, 0.025]];
const CRACKS = [
  [[285, 0.9], [297, 0.7], [312, 0.62], [327, 0.45], [338, 0.1], [352, -0.3]], [[1092, -0.4], [1104, 0.1], [1113, 0.35], [1123, 0.2], [1131, -0.2]], [[352, 1.8], [360, 1.2], [368, 1.35], [374, 0.7]],
  [[395.4, 3], [401, 1], [406, -0.9], [410.5, -3]], [[612, 0.5], [628, 0.35], [649, 0.55], [668, 0.4]], [[128, -1.5], [139, -1.1], [151, -1.3]], [[700, 1.4], [712, 0.9], [726, 1.2]], [[1048, 1.9], [1055, 1.2], [1063, 1.5]],
  [[36, 1.2], [58, 1.05], [79, 1.2]], [[815, -1.2], [838, -1.05], [856, -1.3]],
];
const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);

export function* lines(group, h, { phone = false } = {}) {
  const paint = flatPaint(h, 0.012), rnd = rndOf(91);
  // a strip along the lap between two offsets that change along it, a metre a piece; worn: how many of its pieces are half gone
  const along = (from, to, mid, wide, hex, worn = 0, step = 1) => {
    for (let m = from; m < to - 1e-6; m += step) {
      const e = Math.min(to, m + step), a = at(m, mid(m) + wide / 2), b = at(e, mid(e) + wide / 2), c = at(e, mid(e) - wide / 2), d = at(m, mid(m) - wide / 2), gone = rnd() < worn;
      if (gone && rnd() < 0.35) continue;
      paint.quad(a, b, c, d, gone ? OLD : hex, 1);
    }
  };
  for (const L of [LEFT_OUT, LEFT_IN, RIGHT_IN, RIGHT_OUT]) along(L[0][0], L[L.length - 1][0], (m) => offAt(L, m), 0.1, GREY, 0.12);
  yield;
  for (let m = 1179; m < 1285; m += 2) along(m, m + 0.8, (e) => (offAt(LEFT_IN, e) + offAt(RIGHT_IN, e)) / 2, 0.1, OLD, 0.2);
  // the places on the grid: a bar across a lane at each one's front, every four metres, the right hand row a little behind till the straight
  const across = (m, a, b, wide, hex) => { const p = at(m - wide / 2, a), q = at(m - wide / 2, b), r = at(m + wide / 2, b), s = at(m + wide / 2, a); paint.quad(p, q, r, s, hex, Math.max(1, Math.round(Math.abs(b - a)))); };
  for (let k = 0; k < 18; k++) {
    const l = 1216.7 + k * 3.97, r = l - Math.max(0, 1 - k * 0.3);
    across(l, offAt(LEFT_IN, l), offAt(LEFT_OUT, l), 0.13, GREY); across(r, offAt(RIGHT_OUT, r), offAt(RIGHT_IN, r), 0.13, GREY);
  }
  across(1260.6, -3.85, 3.9, 0.3, CREAM);
  across(1286, -4, 4, 0.5, WHITE);
  // the arrow against the lap's way (for the days they drive it backwards)
  { const bar = (m0, o0, m1, o1, w) => { const p = at(m0, o0), q = at(m1, o1), l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), nx = -(q[1] - p[1]) / l * w / 2, nz = (q[0] - p[0]) / l * w / 2; paint.quad([p[0] + nx, p[1] + nz], [q[0] + nx, q[1] + nz], [q[0] - nx, q[1] - nz], [p[0] - nx, p[1] - nz], WHITE, 1); };
    bar(1174.3, 0, 1176.3, 1.25, 0.32); bar(1174.3, 0, 1176.3, -1.25, 0.32); bar(1176.3, -1.25, 1176.3, 1.25, 0.32); bar(1178.1, -1.25, 1178.1, 1.25, 0.4); bar(1176.3, 1.1, 1178.1, 1.1, 0.3); bar(1176.3, -1.1, 1178.1, -1.1, 0.3); }
  if (jobs.late()) yield;
  // (a border's line a little inside it, or in the start's bend over it)
  for (const [side, from, to, wide, worn] of EDGES) {
    const inside = wide > 0.2 ? 0.12 : -0.12;
    for (let m = from; m < to; m += 1) {
      const gone = rnd() < worn;
      if (gone && rnd() < 0.4) continue;
      const a = border(m, side, inside - wide / 2), b = border(m + 1, side, inside - wide / 2), c = border(m + 1, side, inside + wide / 2), d = border(m, side, inside + wide / 2);
      paint.quad(a, b, c, d, gone ? OLD : WHITE, 1);
    }
    if (jobs.late()) yield;
  }
  if (!phone) {
    const run = (pts, wide) => {
      for (let k = 0; k + 1 < pts.length; k++) {
        const p = pts[k], q = pts[k + 1], l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) || 1, nx = -(q[1] - p[1]) / l, nz = (q[0] - p[0]) / l, w = wide * (0.5 + 0.7 * rnd()) / 2;
        paint.quad([p[0] + nx * w, p[1] + nz * w], [q[0] + nx * w, q[1] + nz * w], [q[0] - nx * w, q[1] - nz * w], [p[0] - nx * w, p[1] - nz * w], TAR, 1);
      }
    };
    for (const [m, wide] of SEAMS) {
      const pts = [], a = tarmacEdge(m, 1), b = tarmacEdge(m + (rnd() - 0.5) * 0.5, -1), n = 11;
      for (let k = 0; k <= n; k++) { const t = k / n, j = k && k < n ? (rnd() - 0.5) * 0.12 : 0, [, , tx, tz] = at(m, 0); pts.push([a[0] + (b[0] - a[0]) * t + tx * j, a[1] + (b[1] - a[1]) * t + tz * j]); }
      run(pts, wide);
    }
    for (const L of CRACKS) {
      const pts = [];
      let w = 0;                                                   // (it wanders, a crack does not saw)
      for (let m = L[0][0]; m <= L[L.length - 1][0]; m += 0.5) { w = w * 0.8 + (rnd() - 0.5) * 0.07; const p = at(m, offAt(L, m) + w); pts.push([p[0], p[1]]); }
      run(pts, 0.028);
      if (jobs.late()) yield;
    }
  }
  const m = paint.mesh();
  m.name = 'vantaa lines'; m.userData.within = phone ? 120 : 320; group.add(m);
}

// ---- the concrete lattice with grass in its holes on the outside of two bends: one small painted tile, a metre and a bit across
function latticeTile() {
  const S = Math.round(256 * paintScale()), cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const g = cv.getContext('2d'), rnd = rndOf(5), NX = 6, NY = 4, w = S / NX, d = S / NY;
  g.fillStyle = '#a59c8c'; g.fillRect(0, 0, S, S);
  for (let k = 0; k < 1500; k++) { const v = 130 + Math.round(rnd() * 60); g.fillStyle = `rgba(${v},${v - 6},${v - 18},0.35)`; g.fillRect(rnd() * S, rnd() * S, 1.4, 1.4); }
  // (each hole a rounded cross, every other row half a step on; earth in it, then grass)
  for (let r = -1; r <= NY; r++) for (let c = -1; c <= NX; c++) {
    const x = (c + 0.5 + (r & 1 ? 0.5 : 0)) * w, y = (r + 0.5) * d, bare = ((c + 7 * r + 29) % 5) === 0;
    g.fillStyle = 'rgba(60,54,46,0.55)'; g.beginPath(); g.ellipse(x, y + 1, w * 0.36, d * 0.42, 0, 0, 7); g.fill();
    g.fillStyle = bare ? '#8d8168' : '#69713f'; g.beginPath(); g.ellipse(x, y, w * 0.31, d * 0.37, 0, 0, 7); g.fill();
    for (let k = 0; k < (bare ? 10 : 34); k++) {
      const a = rnd() * 7, q = Math.sqrt(rnd()), px = x + Math.cos(a) * q * w * 0.31, py = y + Math.sin(a) * q * d * 0.37;
      g.strokeStyle = ['#7f8c48', '#5c6a35', '#93a058', '#4a5730'][Math.floor(rnd() * 4)]; g.lineWidth = Math.max(1, S / 200);
      g.beginPath(); g.moveTo(px, py); g.lineTo(px + (rnd() - 0.5) * w * 0.2, py - d * 0.1 * rnd()); g.stroke();
    }
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.name = 'vantaa pavers';
  return t;
}
export function* pavers(group, h, { phone = false } = {}) {
  const map = latticeTile(), mat = new THREE.MeshLambertMaterial({ map, vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  jobs.upload(map);
  yield;
  for (const [side, from, to, d0, d1] of THINGS.pavers) {
    const n = Math.round(to - from), k = Math.round(d1 - d0), pos = [], uv = [], col = [], idx = [], rnd = rndOf(from);
    for (let i = 0; i <= n; i++) {
      const e = Math.min(1, i / 3, (n - i) / 3);                      // (its ends rounded off, as they lie)
      for (let j = 0; j <= k; j++) {
        const d = d0 + (d1 - d0) * (0.55 + 0.45 * e) * j / k, [x, z] = border(from + i, side, d), v = (j === k ? 0.78 : 0.92) + 0.14 * rnd();
        pos.push(x, h(x, z) + 0.018, z); uv.push(i / 1.05, d / 1.05); col.push(v, v * 0.985, v * 0.95);
        if (i < n && j < k) { const o = i * (k + 1) + j, a = o, b = o + 1, c = o + k + 1, q = o + k + 2; if (side < 0) idx.push(a, b, c, c, b, q); else idx.push(a, c, b, c, q, b); }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    geo.setIndex(idx); geo.computeVertexNormals(); geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, mat);
    m.name = 'vantaa pavers'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = phone ? 90 : 260;
    group.add(m);
    if (jobs.late()) yield;
  }
}
