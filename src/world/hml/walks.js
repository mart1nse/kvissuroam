// Hämeenlinna's kerbs and raised walks, the whole city (22 Dec 2026, Martin: "city kerbs also should actually impact car
// so that it drives actually over them", "start doing the whole city"). Where they are comes from tools/fin/walks.py:
// 130 km of walks and 30 km of kerbs with grass behind, as lines along the carriageways' edges, round the corners, down
// at the zebras and the drives (public/data/hml/walks.bin, 0.2 MB). This lays them:
// - for the car, and for all that stands on the ground, one raised shape of the world's ground (`world.addBump`), asked
//   through a grid of cells: a place with no walk near costs one look into a list;
// - for the eye, a piece for each 160 m square near the car, built in the work queue: a granite kerb of metre stones, its
//   bevel, the walk of asphalt (slabs in the centre) and the ground behind it, all from one picture painted once.
// `?walks=0` the flat streets with a painted kerb line, as before.
// And Tartu's centre and Karlova under ?fin=1 (22 Dec 2026, Martin: "include in these areas real life pavement, kerbs, with
// correct heights etc. do not change any kerbs in the track"): the same lines from a laser flight (tools/tartu/walks.py,
// 'TWK1'), each point with its measured kerb, the grass strip between the kerb and the
// pavement and how high the pavement's back lies over the map's ground. All of Tartu's and Pärnu's come a map square at a time
// (tartu/walks/<square>.bin, tools/tartu/walks.py `squares`): asked for with the square and gone with it, 0.3 MB on the page
// round the car where the whole city's lists held 7; a square is not ready before its kerbs are, so nothing stands on
// the flat ground. A line's marked parts are a neighbour's, reaching in: felt, not drawn.
import * as THREE from 'three';
import { MOSSY, MOSS_GLSL } from '../fin/moss.js';
import { STONE_3D, stoneTop } from '../stone3d.js';
import { DATA } from '../../city.js';
import { jobs } from '../../jobs.js';
import { warm } from '../../warm.js';
import { haze, still } from '../../still.js';
import { SURFACE } from '../data.js';
import { calmAt } from '../terrain.js';
import { underLeaves } from '../leaftop.js';
import { outside } from '../../hitches.js';
import { cardOnly } from '../cardonly.js';

export const WALKS = !(typeof location !== 'undefined' && /[?&]walks=0/.test(location.search));

const CAP = 0.15, BEVEL = 0.014, FACE = 0.03;      // the kerb stone's top, its bevel; its face for the wheels (m)
const BACK = [0, 0.3, 0.6];                        // how far the ground takes to fall behind a walk, and behind a kerb alone
const OUT = -1;                                    // (which side of a line is out, as the tool wrote them: the right)
const CELL = 160, NEAR = 230, NEAR_PHONE = 120;    // a piece's square; built within (m from the car to the square)
const LAWN = [0.876, 1.09, 0.487];                  // a lawn's hue in the ground's program (Pärnu)
const TOP = 32, SUB = 8;                           // the grid of the rise: squares of 32 m with 8 m ones in them

// ------------------------------------------------------------------ the lines
// (kept as small as the file has them, a whole city's 240,000 points: the widths, heights, strips and backs in bytes of
// so many metres, the ways out in 16 bits)
const KW = 0.05, KH = 0.001, KB = 0.002, KM = 1 / 16000;
function read(buf) {
  const v = new DataView(buf), lines = v.getUint32(4, true), full = v.getUint8(0) === 84, size = full ? 8 : 6;   // ('TWK1': each point's grass strip and back too)
  let o = 8, n = 0;
  for (let i = 0; i < lines; i++) { const m = v.getUint16(o + 8, true); n += m; o += 16 + m * size; }
  const L = {
    n, x: new Float32Array(n), z: new Float32Array(n), w: new Uint8Array(n), h: new Uint8Array(n), s: new Float32Array(n),
    mx: new Int16Array(n), mz: new Int16Array(n), line: new Uint16Array(n), felt: new Uint8Array(lines),       // the way out at the point, mitred
    kind: new Uint8Array(lines), slab: new Uint8Array(lines), tone: new Uint8Array(lines * 3),
    v: full ? new Uint8Array(n) : null, b: full ? new Uint8Array(n) : null, grass: new Uint8Array(lines),       // the grass strip's width; the rise at the back; lines with such a strip
  };
  o = 8;
  let k = 0;
  for (let i = 0; i < lines; i++) {
    let x = v.getInt32(o, true), z = v.getInt32(o + 4, true);
    const m = v.getUint16(o + 8, true), a = k;
    L.kind[i] = v.getUint8(o + 10); L.slab[i] = v.getUint8(o + 11); L.felt[i] = v.getUint8(o + 15);
    for (let c = 0; c < 3; c++) L.tone[i * 3 + c] = v.getUint8(o + 12 + c);
    o += 16;
    for (let j = 0; j < m; j++, k++, o += size) {
      x += v.getInt16(o, true); z += v.getInt16(o + 2, true);
      L.x[k] = x / 100; L.z[k] = z / 100; L.w[k] = v.getUint8(o + 4); L.h[k] = v.getUint8(o + 5); L.line[k] = i;
      if (full) { L.v[k] = v.getUint8(o + 6); L.b[k] = v.getUint8(o + 7); if (L.v[k] > 0) L.grass[i] = 1; }
      if (j) L.s[k] = L.s[k - 1] + Math.hypot(L.x[k] - L.x[k - 1], L.z[k] - L.z[k - 1]);
    }
    // the way out from the carriageway (it lies on the line's left), at a corner of the line shared by its two pieces
    const b = k - 1, round = Math.hypot(L.x[a] - L.x[b], L.z[a] - L.z[b]) < 0.05 && b - a > 2;
    for (let j = a; j <= b; j++) {
      const p = j > a ? j - 1 : round ? b - 1 : -1, q = j < b ? j + 1 : round ? a + 1 : -1;
      let ax = 0, az = 0, bx = 0, bz = 0;
      if (p >= 0) { ax = L.x[j] - L.x[p]; az = L.z[j] - L.z[p]; const l = Math.hypot(ax, az) || 1; ax /= l; az /= l; }
      if (q >= 0) { bx = L.x[q] - L.x[j]; bz = L.z[q] - L.z[j]; const l = Math.hypot(bx, bz) || 1; bx /= l; bz /= l; }
      if (p < 0) { ax = bx; az = bz; } else if (q < 0) { bx = ax; bz = az; }
      const tx = ax + bx, tz = az + bz, l = Math.hypot(tx, tz) || 1, c = Math.max(0.5, (tx * ax + tz * az) / l);
      L.mx[j] = Math.round(OUT * -tz / l / c / KM); L.mz[j] = Math.round(OUT * tx / l / c / KM);
    }
  }
  return L;
}

// ------------------------------------------------------------------ the rise
// The walk's height over the map's ground at a point: the kerb's face over 3 cm, its top and the walk, and the fall
// behind. The pieces of line near a place are found through two grids, one inside the other.
function riseOf(L) {
  let X0 = 1e9, Z0 = 1e9, x1 = -1e9, z1 = -1e9;
  for (let i = 0; i < L.n; i++) { X0 = Math.min(X0, L.x[i]); x1 = Math.max(x1, L.x[i]); Z0 = Math.min(Z0, L.z[i]); z1 = Math.max(z1, L.z[i]); }
  X0 = Math.floor(X0 / TOP - 1) * TOP; Z0 = Math.floor(Z0 / TOP - 1) * TOP;
  const NX = Math.ceil((x1 - X0) / TOP + 1), NZ = Math.ceil((z1 - Z0) / TOP + 1);
  const top = new Uint16Array(NX * NZ), per = (TOP / SUB) ** 2;
  let blocks = 0;
  const each = (i, put) => {
    // every 8 m square the piece's strip can touch
    const r = Math.max(L.w[i], L.w[i + 1]) * KW * 1.5 + 0.8;
    const x0 = Math.floor((Math.min(L.x[i], L.x[i + 1]) - r - X0) / SUB), x1 = Math.floor((Math.max(L.x[i], L.x[i + 1]) + r - X0) / SUB);
    const z0 = Math.floor((Math.min(L.z[i], L.z[i + 1]) - r - Z0) / SUB), z1 = Math.floor((Math.max(L.z[i], L.z[i + 1]) + r - Z0) / SUB);
    const dx = L.x[i + 1] - L.x[i], dz = L.z[i + 1] - L.z[i], l = Math.hypot(dx, dz) || 1, far = r + SUB * 0.71;
    for (let b = z0; b <= z1; b++) for (let a = x0; a <= x1; a++) {
      const cx = X0 + (a + 0.5) * SUB - L.x[i], cz = Z0 + (b + 0.5) * SUB - L.z[i];
      if (Math.abs(cx * dz - cz * dx) / l > far) continue;
      const u = a >> 2, v = b >> 2;
      if (u >= 0 && v >= 0 && u < NX && v < NZ) put(v * NX + u, (b & 3) * 4 + (a & 3));
    }
  };
  for (let i = 0; i + 1 < L.n; i++) if (L.line[i] === L.line[i + 1]) each(i, (t) => { if (!top[t]) top[t] = ++blocks; });
  const start = new Uint32Array(blocks * per + 1);
  for (let i = 0; i + 1 < L.n; i++) if (L.line[i] === L.line[i + 1]) each(i, (t, c) => { start[(top[t] - 1) * per + c + 1]++; });
  for (let i = 0; i < blocks * per; i++) start[i + 1] += start[i];
  const at = start.slice(), item = new (L.n > 65535 ? Uint32Array : Uint16Array)(start[blocks * per]);
  for (let i = 0; i + 1 < L.n; i++) if (L.line[i] === L.line[i + 1]) each(i, (t, c) => { item[at[(top[t] - 1) * per + c]++] = i; });
  const { x: X, z: Z, w: Wd, h: H, mx, mz, line, kind, v: V, b: B } = L;
  // (way: is it the pavement there, not its kerb's grass or the fall behind? 1 or 0)
  const ask = (x, z, way) => {
    const a = Math.floor((x - X0) / SUB), b = Math.floor((z - Z0) / SUB), u = a >> 2, v = b >> 2;
    if (u < 0 || v < 0 || u >= NX || v >= NZ) return 0;
    const t = top[v * NX + u];
    if (t === 0) return 0;
    const c = (t - 1) * per + (b & 3) * 4 + (a & 3);
    let best = 0;
    for (let k = start[c]; k < start[c + 1]; k++) {
      const i = item[k], j = i + 1;
      const ex = X[j] - X[i], ez = Z[j] - Z[i], l = Math.sqrt(ex * ex + ez * ez);
      if (l < 1e-4) continue;
      const tx = ex / l, tz = ez / l, px = x - X[i], pz = z - Z[i];
      const o = OUT * (-px * tz + pz * tx);                 // out from the kerb's line
      if (o <= 0) continue;
      const kd = kind[line[i]], fall = BACK[kd], s = px * tx + pz * tz;
      // (between the two ends' own cross lines, which lean where the line turns)
      const s0 = o * KM * (mx[i] * tx + mz[i] * tz), s1 = l + o * KM * (mx[j] * tx + mz[j] * tz);
      if (s1 - s0 < 1e-3) continue;
      const f = (s - s0) / (s1 - s0);
      if (f < 0 || f > 1) continue;
      const w = (Wd[i] + (Wd[j] - Wd[i]) * f) * KW;
      if (o > w + fall) continue;
      let h = (H[i] + (H[j] - H[i]) * f) * KH;
      if (way) { if (kd === 1 && o < w && (V === null || o < CAP || o > (V[i] + (V[j] - V[i]) * f) * KW)) return 1; continue; }
      if (B !== null && o > CAP) h += ((B[i] + (B[j] - B[i]) * f) * KB - h) * Math.min(1, (o - CAP) / Math.max(0.01, w - CAP));
      if (o < FACE) h *= o / FACE; else if (o > w) h *= 1 - (o - w) / fall;
      if (h > best) best = h;
    }
    return best;
  };
  return { x0: X0, z0: Z0, x1: X0 + NX * TOP, z1: Z0 + NZ * TOP, at: (x, z) => ask(x, z, false), way: (x, z) => ask(x, z, true) === 1 };
}

// ------------------------------------------------------------------ the picture
// One picture 2 m along a walk and 8 m across, in three bands: the kerb's granite with a joint each metre, asphalt with
// its patches and grit, and slabs of half a metre (what multiplies the pieces' own colours; painted once).
const BAND = { stone: [0.02, 0.055], tar: [0.08, 0.5], slab: [0.53, 0.97] };      // (v from, to; what lies between is the bands' own spread, for the small copies)
const BANDM = { stone: 0.28, tar: 3.36, slab: 3.5 };                              // the metres each band is
// (Tartu's is half as tall again: under those three, small granite setts and a strip's grass)
const BAND2 = { stone: [0.013, 0.037], tar: [0.053, 0.333], slab: [0.353, 0.647], sett: [0.677, 0.843], grass: [0.863, 0.99] };
const BANDM2 = { ...BANDM, sett: 2, grass: 1.5 };
// (in steps: 60 ms in one go on a slow computer, as the first square with kerbs came up on the road)
function* picture(phone, more) {
  const w = phone ? 128 : 256, tall = more ? 12 : 8, h = w * tall / 2, cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const cx = cv.getContext('2d'), im = cx.createImageData(w, h), d = im.data;
  let s = 7177;
  const rnd = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  const G = 16, grid = Float32Array.from({ length: G * G * 4 }, rnd);
  const soft = (u, v, m) => {                       // (value noise that comes round after the picture's 2 m)
    const x = u * m, y = v * m * 4, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, fa = a * a * (3 - 2 * a), fb = b * b * (3 - 2 * b);
    const q = (p, r) => grid[((r % (G * 4)) * G + (p % m)) % grid.length];
    return (q(i, j) * (1 - fa) + q(i + 1, j) * fa) * (1 - fb) + (q(i, j + 1) * (1 - fa) + q(i + 1, j + 1) * fa) * fb;
  };
  const stone = Array.from({ length: 64 }, rnd);
  const high = (e, gap, round) => { const k = Math.min(1, Math.max(0, 1 - (e - gap) / round)); return e < gap ? 0 : 1 - k * k; };      // (a stone's height e from its joint's middle: the joint, then its worn round edge)
  const line = (y) => {
    const v = y / h * tall / 8, band = v < 0.067 ? 0 : v < 0.515 ? 1 : v < 1 ? 2 : v < 1.28 ? 3 : 4, my = v * 8;
    for (let x = 0; x < w; x++) {
      const u = x / w, mx = u * 2;
      let g, warm = 0, up = 1;                      // (up: how high it stands, src/world/stone3d.js)
      if (band === 0) {
        const joint = Math.min(mx % 1, 1 - (mx % 1));
        g = 0.86 + 0.1 * (soft(u, v, 16) - 0.5) + 0.12 * (rnd() - 0.5) - (rnd() < 0.05 ? 0.16 : 0) - (mx < 1 ? 0.05 : 0);
        if (joint < 0.012) g *= 0.42;
      } else if (band === 1) {
        g = 0.84 + 0.14 * (soft(u, v, 4) - 0.5) + 0.1 * (soft(u, v, 16) - 0.5) + 0.16 * (rnd() - 0.5) + (rnd() < 0.02 ? 0.12 : 0);
      } else if (band === 3) {                      // setts of a hand's width, their joints dark, no two alike
        const row = Math.floor(my / 0.1), sh = (row & 1) * 0.05 + 0.02 * (stone[row & 63] - 0.5), q = Math.floor((mx + sh) / 0.1) % 20, jx = Math.abs(((mx + sh) % 0.1) - 0.05), jz = Math.abs((my % 0.1) - 0.05);
        g = 0.72 + 0.36 * (stone[(row * 11 + q * 5) & 63] - 0.5) + 0.1 * (rnd() - 0.5);
        warm = 0.05 * (stone[(row * 3 + q * 17 + 5) & 63] - 0.4);
        if (Math.max(jx, jz) > 0.041) g *= 0.55;
        up = high(0.05 - Math.max(jx, jz), 0.007, 0.018) * (0.84 + 0.16 * stone[(row * 7 + q * 23 + 3) & 63]);
      } else if (band === 4) {                      // short grass: blades light over dark gaps, a paler tuft here and there
        const tuft = soft(u, v, 8);
        g = 0.7 + 0.18 * (tuft - 0.5) + 0.5 * (rnd() - 0.45);         // (more of the tufts and a wide strip shows the picture coming round every 2 m)
        warm = 0.06 * (soft(u, v, 4) - 0.45);
      } else {
        const a = Math.floor(mx / 0.5), row = Math.floor(my / 0.5), sh = (row & 1) * 0.25, m2 = (mx + sh) % 0.5, q = Math.floor((mx + sh) / 0.5) % 4;
        const jx = Math.min(m2, 0.5 - m2), jz = Math.min(my % 0.5, 0.5 - (my % 0.5)), tint = stone[(row * 7 + q * 13 + a * 0) & 63];
        g = 0.84 + 0.12 * (tint - 0.5) + 0.07 * (soft(u, v, 16) - 0.5) + 0.08 * (rnd() - 0.5);
        warm = 0.02 * (stone[(row * 5 + q * 3 + 11) & 63] - 0.5);
        if (Math.min(jx, jz) < 0.009) g *= 0.6;
        up = high(Math.min(jx, jz), 0.006, 0.009) * (0.8 + 0.2 * stone[(row * 3 + q * 29 + 17) & 63]);
      }
      const i = (y * w + x) * 4;
      d[i] = 255 * Math.min(1, g + warm); d[i + 1] = 255 * Math.min(1, g); d[i + 2] = 255 * Math.min(1, g - warm); d[i + 3] = STONE_3D ? 128 + 127 * up : 255;
    }
  };
  for (let y = 0; y < h; y++) { line(y); if (jobs.late()) yield; }
  cx.putImageData(im, 0, 0);
  if (more) {                                       // (and the grass's own blades over its grain, across the picture's end too)
    const y0 = Math.ceil(1.28 / 1.5 * h), k = w / 256;
    const blade = () => {
      const x = rnd() * w, y = y0 + rnd() * (h - y0), a = (rnd() - 0.5) * 2.6, l = (4 + 8 * rnd()) * k, lit = rnd();
      cx.strokeStyle = lit < 0.42 ? `rgba(38,44,24,${0.25 + 0.3 * rnd()})` : `rgba(${240 + 15 * rnd() | 0},255,${190 + 40 * rnd() | 0},${0.22 + 0.4 * rnd()})`; cx.lineWidth = (0.8 + 0.7 * rnd()) * Math.max(k, 0.7);
      const at = (o) => { cx.moveTo(x + o, y); cx.lineTo(x + o + Math.sin(a) * l, y - Math.cos(a) * l * 0.6); };
      cx.beginPath(); at(0); if (x < 14 * k) at(w); else if (x > w - 14 * k) at(-w); cx.stroke();
    };
    cx.save(); cx.beginPath(); cx.rect(0, y0, w, h - y0); cx.clip(); cx.lineCap = 'round';
    for (let i = 0; i < 2400; i++) { blade(); if (i % 32 === 31 && jobs.late()) yield; }
    cx.restore();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = phone ? 2 : 8; t.flipY = false;
  return t;
}

// ------------------------------------------------------------------ a square's piece
const lin = (v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const STONE = [0.62, 0.62, 0.655], TAR = [0.3, 0.295, 0.305], SLAB = [0.47, 0.455, 0.45], SETT = [0.46, 0.44, 0.44];
// corners a cross-section, two to each edge between two faces: the stone's 6, a grass strip's 2, the walk's 6, the fall's 2
const rowsOf = (L, ln) => (L.v === null ? 14 : 8 + (L.grass[ln] ? 2 : 0) + (L.kind[ln] === 1 ? 6 : 0));

// is the ground under a piece of line cut in n more than 2 cm off the straight between the cuts?
function uneven(L, i, n, raw) {
  const j = i + 1;
  if ((L.s[j] - L.s[i]) / n < 1.2) return false;
  for (let e = 0; e < 2; e++) {
    const f = e ? 1 : 0.4;
    let was = 0;
    for (let c = 0; c <= 2 * n; c++) {
      const t = c / (2 * n), o = (L.w[i] + (L.w[j] - L.w[i]) * t) * KW * f;
      const y = raw(L.x[i] + (L.x[j] - L.x[i]) * t + (L.mx[i] + (L.mx[j] - L.mx[i]) * t) * KM * o, L.z[i] + (L.z[j] - L.z[i]) * t + (L.mz[i] + (L.mz[j] - L.mz[i]) * t) * KM * o);
      YS[c % 3] = y;
      if (c && (c & 1) === 0) { if (Math.abs(YS[(c - 1) % 3] - (was + y) / 2) > 0.02) return true; }
      if ((c & 1) === 0) was = y;
    }
  }
  return false;
}
const YS = new Float64Array(3);

function* squareSteps(L, segs, raw) {
  // the sections: a piece of line cut every 4 m at most, or 2 or 1 where the ground is not that even, so the walk
  // follows the ground (a hump of it stood through the slabs)
  let nVert = 0, nIdx = 0;
  const BAND_ = L.v === null ? BAND : BAND2, BM_ = L.v === null ? BANDM : BANDM2, PAVED = [BAND_.tar, BAND_.slab, BAND_.sett], PM = [BM_.tar, BM_.slab, BM_.sett];
  const cuts = new Uint8Array(segs.length);
  for (let k = 0; k < segs.length; k++) {
    const i = segs[k];
    let n = Math.max(1, Math.ceil((L.s[i + 1] - L.s[i]) / 4));
    for (let g = 0; g < 2 && uneven(L, i, n, raw); g++) n = Math.min(120, n * 2);
    const r = rowsOf(L, L.line[i]);
    cuts[k] = n; nVert += (n + 1) * r; nIdx += n * r * 3;
    if (jobs.late()) yield;
  }
  const pos = new Float32Array(nVert * 3), nor = new Int8Array(nVert * 4), col = new Uint8Array(nVert * 4), uv = new Float32Array(nVert * 2);
  const idx = new (nVert > 65535 ? Uint32Array : Uint16Array)(nIdx);
  let p = 0, q = 0;
  const put = (x, y, z, nx, ny, nz, c, f, u, v) => {
    const a = p * 3, b = p * 4;
    pos[a] = x; pos[a + 1] = y; pos[a + 2] = z;
    nor[b] = nx * 127; nor[b + 1] = ny * 127; nor[b + 2] = nz * 127;
    col[b] = Math.min(255, c[0] * f * 255); col[b + 1] = Math.min(255, c[1] * f * 255); col[b + 2] = Math.min(255, c[2] * f * 255); col[b + 3] = 255;
    uv[p * 2] = u; uv[p * 2 + 1] = v; p++;
  };
  const grass = [0, 0, 0], way = [0, 0, 0];
  // (a piece of line, a plain function: written out in the generator it ran slow, 20 ms a step)
  const lay = (k) => {
    const i = segs[k], j = i + 1, ln = L.line[i], kd = L.kind[ln], pav = L.slab[ln], ROWS = rowsOf(L, ln);
    // the walk's own shade by the photo's there, a little; behind a kerb the photo's own ground
    const r = lin(L.tone[ln * 3]), g = lin(L.tone[ln * 3 + 1]), b = lin(L.tone[ln * 3 + 2]), lum = 0.3 * r + 0.59 * g + 0.11 * b;
    const f = kd === 1 ? 0.88 + 0.24 * Math.min(1, lum / 0.35) : 1, top = pav === 2 ? SETT : pav === 1 ? SLAB : TAR;
    for (let c = 0; c < 3; c++) { way[c] = top[c]; grass[c] = (L.v === null ? 0.82 : 1.9) * (c === 0 ? r : c === 1 ? g : b); }
    // (Pärnu's lawns, and Tartu's off the lap, are told from the photo's shade by the ground's own program, PHOTO_CALM in terrain.js: a strip beside them the same)
    const calm = L.v === null ? 0 : calmAt(L.x[i], L.z[i]);
    if (calm > 0) { const pl = Math.max(lum, 0.012), gl = 3.3 * 0.105 * (pl / 0.105) ** 0.35; for (let c = 0; c < 3; c++) grass[c] += (gl * (0.2 * Math.min(1.7, Math.max(0.4, (c === 0 ? r : c === 1 ? g : b) / pl)) + 0.8 * LAWN[c]) - grass[c]) * calm; }
    const band = PAVED[pav], bm = PM[pav], STN = BAND_.stone, GR = BAND_.grass || BAND_.tar;
    for (let c = 0; c <= cuts[k]; c++) {
      const t = c / cuts[k], x = L.x[i] + (L.x[j] - L.x[i]) * t, z = L.z[i] + (L.z[j] - L.z[i]) * t;
      const mx = (L.mx[i] + (L.mx[j] - L.mx[i]) * t) * KM, mz = (L.mz[i] + (L.mz[j] - L.mz[i]) * t) * KM, w = Math.max(CAP + 0.01, (L.w[i] + (L.w[j] - L.w[i]) * t) * KW), h = (L.h[i] + (L.h[j] - L.h[i]) * t) * KH;
      const u = (L.s[i] + (L.s[j] - L.s[i]) * t) / 2, nl = Math.hypot(mx, mz) || 1, ox = mx / nl, oz = mz / nl, fall = BACK[kd], bv = Math.min(BEVEL, h);
      const y0 = raw(x, z), y1 = raw(x + mx * CAP, z + mz * CAP), y2 = raw(x + mx * w, z + mz * w), y3 = raw(x + mx * (w + fall), z + mz * (w + fall));
      const v0 = STN[0], v1 = STN[1], vm = v0 + (v1 - v0) * 0.42;
      // the kerb's face, its bevel, its top; the walk; the fall behind
      put(x, y0 - 0.08, z, -ox, 0, -oz, STONE, 0.62, u, v0); put(x, y0 + h - bv, z, -ox, 0, -oz, STONE, 0.9, u, vm);
      put(x, y0 + h - bv, z, -ox * 0.7, 0.7, -oz * 0.7, STONE, 1.08, u, vm); put(x + mx * bv, y0 + h, z + mz * bv, -ox * 0.7, 0.7, -oz * 0.7, STONE, 1.08, u, vm);
      put(x + mx * bv, y0 + h, z + mz * bv, 0, 1, 0, STONE, 1, u, vm); put(x + mx * CAP, y1 + h, z + mz * CAP, 0, 1, 0, STONE, 0.96, u, v1);
      // (over the map's ground the back lies as the flight has it, and what is between on the line from the kerb's top to it)
      const hb = L.b === null ? h : (L.b[i] + (L.b[j] - L.b[i]) * t) * KB, up = (o) => h + (hb - h) * (o - CAP) / Math.max(0.01, w - CAP);
      const gv = L.v === null || L.grass[ln] === 0 ? 0 : Math.min(w, Math.max(CAP + 0.01, (L.v[i] + (L.v[j] - L.v[i]) * t) * KW)), oa = Math.max(CAP, gv);
      let yv = y1;
      if (gv) {
        yv = raw(x + mx * gv, z + mz * gv);
        const gn = 1 + 0.12 * Math.sin(x * 0.53 + z * 0.21) + 0.1 * Math.sin(x * 0.17 - z * 0.44);         // (greener and paler stretches)
        put(x + mx * CAP, y1 + h, z + mz * CAP, 0, 1, 0, grass, 0.8 * gn, u, GR[0]); put(x + mx * gv, yv + up(gv), z + mz * gv, 0, 1, 0, grass, gn, u, GR[0] + (GR[1] - GR[0]) * Math.min(1, (gv - CAP) / 1.5));
      }
      const vw = band[0] + (band[1] - band[0]) * Math.min(1, (w - oa) / bm);
      // (the walk in three strips across, each edge on its own ground)
      const wd = (w - oa) / 3, dv = (vw - band[0]) / 3;
      let ya = yv;
      if (kd === 1 || L.v === null) for (let e = 0; e < 3; e++) {
        const o0 = oa + wd * e, o1 = oa + wd * (e + 1), yb = e === 2 ? y2 : raw(x + mx * o1, z + mz * o1);
        put(x + mx * o0, ya + up(o0), z + mz * o0, 0, 1, 0, way, e ? f : f * 0.86, u, band[0] + dv * e); put(x + mx * o1, yb + up(o1), z + mz * o1, 0, 1, 0, way, e === 2 ? f * 0.9 : f, u, band[0] + dv * (e + 1));
        ya = yb;
      }
      put(x + mx * w, y2 + hb, z + mz * w, ox * 0.3, 0.95, oz * 0.3, grass, 0.9, u, GR[0]); put(x + mx * (w + fall), y3 - 0.05, z + mz * (w + fall), ox * 0.3, 0.95, oz * 0.3, grass, 1, u, GR[0] + 0.05);
      if (c) {
        const a = p - ROWS * 2, d = p - ROWS;
        for (let e = 0; e < ROWS; e += 2) {
          idx[q++] = a + e; idx[q++] = d + e; idx[q++] = a + e + 1; idx[q++] = a + e + 1; idx[q++] = d + e; idx[q++] = d + e + 1;
        }
      }
    }
  };
  for (let k = 0; k < segs.length; k++) { lay(k); if (jobs.late()) yield; }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
  geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  geo.computeBoundingSphere();
  return cardOnly(geo);             // (a phone's page lets its copy go once sent: nothing reads or changes it after this)
}

// (and the ground's painter lays the gutter along the stones: each line's points, and its box; src/world/roadtex.js)
function kerbLines(L) {
  const from = [0], boxes = [];
  for (let i = 0, a = 0; i < L.n; i++) {
    if (i + 1 < L.n && L.line[i + 1] === L.line[i]) continue;
    const b = [1e9, 1e9, -1e9, -1e9];
    for (let j = a; j <= i; j++) { b[0] = Math.min(b[0], L.x[j]); b[1] = Math.min(b[1], L.z[j]); b[2] = Math.max(b[2], L.x[j]); b[3] = Math.max(b[3], L.z[j]); }
    boxes.push(...b); from.push(a = i + 1);
  }
  return { x: L.x, z: L.z, mx: L.mx, mz: L.mz, m: KM, from, boxes: new Float32Array(boxes), laid: L.v !== null };
}

// (keep(x, z, r): a piece whose middle is there stays though the car has left it, r m the reach it is seen from: a lap going on)
export function createWalks(scene, world, { phone = false, shadows = true, keep = null } = {}) {
  let L = null, mat = null, squares = null, lastX = 1e9, lastZ = 1e9, again = 0;
  const near = phone ? NEAR_PHONE : NEAR, live = new Map(), group = still(new THREE.Group());
  group.name = 'walks';
  scene.add(group);
  // the lines' pieces by the squares of 160 m they are drawn in: { L, segs, box } (home: the map square they came with, whose
  // own four by four squares they stay in)
  const pieces = (L, home) => {
    for (let i = 0; i + 1 < L.n; i++) {
      if (L.line[i] !== L.line[i + 1] || L.felt[L.line[i]]) continue;
      let a = Math.floor((L.x[i] + L.x[i + 1]) / 2 / CELL), b = Math.floor((L.z[i] + L.z[i + 1]) / 2 / CELL);
      if (home) { a = Math.min(Math.max(a, home.x0 / CELL), home.x1 / CELL - 1); b = Math.min(Math.max(b, home.z0 / CELL), home.z1 / CELL - 1); }
      const k = `${a}_${b}`;
      let e = squares.get(k);
      if (!e) { squares.set(k, (e = { L, segs: [], box: [1e9, 1e9, -1e9, -1e9] })); home?.walks.cells.push(k); }
      e.segs.push(i);
      const q = e.box;
      for (let j = i; j <= i + 1; j++) { q[0] = Math.min(q[0], L.x[j]); q[1] = Math.min(q[1], L.z[j]); q[2] = Math.max(q[2], L.x[j]); q[3] = Math.max(q[3], L.z[j]); }
    }
  };
  // (a pavement the flight measured is hard ground under the wheels, where the map's 1 m squares have a lawn)
  const paved = (rise, way) => {
    const was = world.surfaceAt;
    world.surfaceAt = function (x, z, y) {
      const s = was.call(this, x, z, y);
      return s === SURFACE.GRASS && x > rise.x0 && x < rise.x1 && z > rise.z0 && z < rise.z1 && way(x, z) ? SURFACE.PAVED : s;
    };
    if (was.map) world.surfaceAt.map = was.map;          // (a kart track's own way to the grid under it, for its tests)
  };
  const start = (buf) => {
    if (!buf) return;
    L = read(buf);
    const rise = riseOf(L), lines = kerbLines(L);
    world.addBump({ x0: rise.x0, z0: rise.z0, x1: rise.x1, z1: rise.z1, at: rise.at });
    if (L.v !== null) paved(rise, rise.way);
    world.kerbLines = () => lines;
    squares = new Map();
    pieces(L, null);
  };
  // a map square at a time: s.walks = { L, rise, lines, cells } while the square is there
  const startSquares = async ({ url, list }) => {
    const has = new Set(list), S = world.meta.sector.size, xs = list.map((k) => +k.split('_')[0]), zs = list.map((k) => +k.split('_')[1]);
    const a = Math.min(...xs), b = Math.min(...zs), nx = Math.max(...xs) - a + 1, nz = Math.max(...zs) - b + 1, grid = new Array(nx * nz).fill(null);
    let o = null;
    squares = new Map();
    const ask = async (s) => {
      if (!o) o = [s.x0 - (s.sx - a) * S, s.z0 - (s.sz - b) * S];
      if (!has.has(`${s.sx}_${s.sz}`)) return;
      const buf = await fetch(`${url}${s.sx}_${s.sz}.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)).then(plain).catch((e) => { console.warn(`kerbs ${s.sx}_${s.sz}: ${e.message}`); return null; });
      if (!buf) return;
      const t0 = performance.now(), l = read(buf);
      s.walks = { L: l, rise: riseOf(l), lines: kerbLines(l), cells: [] };
      grid[(s.sz - b) * nx + s.sx - a] = s.walks.rise;
      pieces(l, s);
      lastX = 1e9;                                    // (looked at again, the car standing or not)
      outside.note('kerbs', t0);
    };
    world.onSectorAsk(ask);
    world.onSectorUnload((s) => {
      if (!s.walks) return;
      for (const k of s.walks.cells) squares.delete(k);
      grid[(s.sz - b) * nx + s.sx - a] = null;
      s.walks = null;
    });
    // (what came or is on its way from before)
    const first = [...world.sectors.values()].filter((s) => s.state === 'ready' || s.state === 'loading');
    if (first.length) await Promise.all(first.map(ask));
    const rise = (x, z) => { if (o === null) return null; const i = Math.floor((x - o[0]) / S), j = Math.floor((z - o[1]) / S); return i < 0 || j < 0 || i >= nx || j >= nz ? null : grid[j * nx + i]; };
    const box = { x0: -1e6, z0: -1e6, x1: 1e6, z1: 1e6 };
    world.addBump({ ...box, at: (x, z) => { const q = rise(x, z); return q === null ? 0 : q.at(x, z); } });
    paved(box, (x, z) => { const q = rise(x, z); return q !== null && q.way(x, z); });
    world.kerbLines = (s) => s.walks?.lines || null;
  };
  const raw = (x, z) => world.bareAt(x, z);
  // (the one material, made as the city starts, its program with it: src/warm.js `soon`)
  function* surface() {
      if (!mat) {
        mat = new THREE.MeshLambertMaterial({ vertexColors: true, map: yield* picture(phone, !L || L.v !== null) });
        if (MOSSY || STONE_3D) {
          // (the picture is 2 m by `tall` m, its slabs from 4.12 m down and its setts from 8 m; its fourth channel from a half up is how high they stand)
          const tall = !L || L.v !== null ? 12 : 8, w = mat.map.image.width, V = (m) => (m / tall).toFixed(5);
          mat.onBeforeCompile = (sh) => {
            if (STONE_3D) stoneTop(sh, {
              px: [w, w * tall / 2], uv: 'vMapUv', head: 'vec2 stB2 = vec2(0.0);', first: `stB2 = vMapUv.y < ${V(8)} ? vec2(${V(4.13)}, ${V(7.99)}) : vec2(${V(8.01)}, ${V(10.23)});`,
              deep: `(vMapUv.y > ${V(4.12)} && vMapUv.y < ${V(10.24)} ? (vMapUv.y < ${V(8)} ? 0.015 : 0.026) : 0.0)`, hold: 'stU.y = clamp(stU.y, stB2.x, stB2.y);',
              read: (uv, lod) => `(textureLod(map, ${uv}, ${lod}).a * 2.0 - 1.0)`, plain: 'texture2D(map, stU)', use: 'diffuseColor.rgb *= stT.rgb;',
            });
            if (!MOSSY) return;
            sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vMoss;').replace('#include <project_vertex>', '#include <project_vertex>\nvMoss = (modelMatrix * vec4(transformed, 1.0)).xz;');
            sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${MOSS_GLSL}`)
              .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = mossy(diffuseColor.rgb, ' + (STONE_3D ? 'stT.g' : 'texture2D(map, vMapUv).g') + ', vMoss);');
          };
          mat.customProgramCacheKey = () => `walks ${MOSSY} ${STONE_3D}`;
        }
        underLeaves(mat);
        warm.soon(mat, { shadows });
        yield 'frame';
      }
  }
  const build = (k, sq) => {
    live.set(k, { mesh: null, x: sq[0], z: sq[1] });
    jobs.add(function* () {
      yield* surface();
      const e = squares.get(k);
      if (!e) { live.delete(k); return; }
      const geo = yield* squareSteps(e.L, e.segs, raw);
      if (!live.has(k)) { geo.dispose(); return; }        // (the car has gone on meanwhile)
      const m = new THREE.Mesh(geo, mat);
      m.name = 'walk'; m.receiveShadow = shadows; m.userData.within = near + CELL;
      haze.inAside(m, false);
      group.add(m);
      live.get(k).mesh = m;
    }, 'walks');
  };
  return {
    // (the file is asked for as the page starts and waited for, so the ground is the raised one before anything stands on it)
    load: async (buf) => { const f = await buf; if (f?.list) await startSquares(f); else start(f); jobs.add(surface, 'walks'); },
    info: () => ({ points: L?.n || [...world.sectors.values()].reduce((n, s) => n + (s.walks?.L.n || 0), 0), squares: live.size, tris: [...live.values()].reduce((a, e) => a + (e.mesh ? e.mesh.geometry.index.count / 3 : 0), 0) }),
    update(car) {
      if (!squares || !car) return;
      if (Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) < 16 && (again === 0 || performance.now() < again)) return;
      lastX = car.x; lastZ = car.z; again = 0;
      const a = Math.floor(car.x / CELL), b = Math.floor(car.z / CELL), r = Math.ceil(near / CELL);
      for (let j = b - r; j <= b + r; j++) for (let i = a - r; i <= a + r; i++) {
        const k = `${i}_${j}`;
        if (live.has(k) || !squares.has(k)) continue;
        const dx = Math.max(i * CELL - car.x, 0, car.x - (i + 1) * CELL), dz = Math.max(j * CELL - car.z, 0, car.z - (j + 1) * CELL);
        if (dx * dx + dz * dz > near * near) continue;
        const g = squares.get(k).box;                 // (its ground still on its way: asked again half a second on)
        if (!world.ready(g[0], g[1]) || !world.ready(g[2], g[1]) || !world.ready(g[0], g[3]) || !world.ready(g[2], g[3])) { again = performance.now() + 500; continue; }
        build(k, [(i + 0.5) * CELL, (j + 0.5) * CELL]);
      }
      for (const [k, e] of live) {
        if (Math.max(Math.abs(e.x - car.x), Math.abs(e.z - car.z)) < near + CELL * 1.5 || keep?.(e.x, e.z, near + CELL)) continue;
        live.delete(k);
        if (e.mesh) { group.remove(e.mesh); e.mesh.geometry.dispose(); }
      }
    },
  };
}

// (a whole city's file is sent packed; a server may have unpacked it for us)
const plain = (buf) => (buf && new DataView(buf).getUint16(0) === 0x1f8b ? new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : buf);
export const walksFile = (file = `${DATA}walks.bin`) => (WALKS ? fetch(file).then((r) => (r.ok ? r.arrayBuffer() : null)).then(plain).catch(() => null) : null);
// (a city whose kerbs come with its map squares: the list of those that have any)
export const walksList = (url) => (WALKS ? fetch(`${url}list.json`).then((r) => (r.ok ? r.json() : null)).then((list) => (list?.length ? { url, list } : null)).catch(() => null) : null);
