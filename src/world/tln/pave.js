// Tallinn's pavements and kerbs at their real place, shape and size (Martin, 22 Dec 2026: "real life location of and shape and
// size and visuals of sidewalk kerbs and streets", "pavement: type, high kerbs, sidewalks"; behind ?fin=1, `&pave=0` without).
// Where each lies, what it is laid of and which road edges have a kerb comes from the city's base map (tools/tln/pave.py). For
// each 160 m tile near the car one piece is built in the work queue:
// - a pavement is its own outline laid over the map's ground (cut on the ground's 2 m squares, so it follows it), raised by the
//   kerb's height near a kerb and level with the ground from 12 m off; where the kerb is let down for a crossing or a drive it
//   comes down over a metre; its stones laid along the nearest kerb or house wall; darker at the foot of a wall;
// - a granite kerb stands along every road edge that has one, with grass or earth behind it where no pavement is.
// One material for all of it: the pictures of real stones (src/world/tiles.js, tools/tln/blender/tiles.py) as the layers of
// one array picture, 256 px each. And what is drawn is what the wheels meet: the same triangles say how high the ground is
// (`world.addBump`).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { TILES } from '../tiles.js';
import { PAVE, paveSquares } from './pavefile.js';

const KERB = 0.12, CAP = 0.15, BEVEL = 0.016, FACE = 0.03, FALL = 0.5;      // m: the kerb's height, its top's width, its worn edge, its face to a wheel, the ground's fall behind one that stands alone
const RAMP = 1.0, LIFT = 0.014, PROUD = 0.008;                              // m: a let-down's length, the pavement over the ground, a kerb over its pavement
const TILE = 160, G = 80, CELL = 2, S = 640, G0 = -800;                     // a tile, its cells of the ground's grid
const NEAR = 230, NEAR_PHONE = 110;                                         // m from the car to a tile

// the layers: a picture, the metres it covers, the stones' own colour (linear)
const LAYERS = [
  ['slabs', [0.40, 0.385, 0.365]], ['pavers', [0.37, 0.35, 0.345]], ['setts', [0.33, 0.3, 0.28]], ['flags', [0.46, 0.43, 0.375]],
  ['tarmac', [0.17, 0.165, 0.17]], ['grit', [0.4, 0.355, 0.29]], ['kerb', [0.43, 0.425, 0.43]],
].map(([name, colour]) => [name, TILES[name].m, colour]);
const L_KERB = 6, L_EARTH = 5, EARTH = [0.13, 0.15, 0.07];
const MEAN = 0.52;                                                          // (the pictures' mean in linear light)

// ------------------------------------------------------------------ the material
let made = null;
function material(phone) {
  if (made) return made;
  made = { mat: null, ready: false };
  const px = phone ? 128 : 256;
  Promise.all(LAYERS.map(([name]) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => no(new Error(name)); im.src = `${import.meta.env.BASE_URL}data/tiles/${name}.jpg`; }))).then((ims) => {
    const data = new Uint8Array(px * px * 4 * ims.length), cv = document.createElement('canvas');
    cv.width = cv.height = px;
    const cx = cv.getContext('2d', { willReadFrequently: true });
    ims.forEach((im, k) => { cx.drawImage(im, 0, 0, px, px); data.set(cx.getImageData(0, 0, px, px).data, k * px * px * 4); });
    const tex = new THREE.DataArrayTexture(data, px, px, ims.length);
    tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = true; tex.anisotropy = phone ? 2 : 8; tex.name = 'pavements'; tex.needsUpdate = true;
    const mat = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
    mat.name = 'pavements'; mat.userData.pastel = true; mat.userData.shared = true;
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uTiles = { value: tex };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aLayer;\nattribute vec2 aSt;\nvarying vec3 vSt;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvSt = vec3(aSt / 256.0, aLayer);')
        // (a kerb a hand nearer to the eye than it is: the ground under it and under the pavement is cut at other points)
        .replace('#include <project_vertex>', '#include <project_vertex>\nif (aLayer > 5.5) gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - 0.06 / max(1.0, length(mvPosition.xyz))), 1.0);');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform highp sampler2DArray uTiles;\nvarying vec3 vSt;')
        .replace('#include <map_fragment>', `diffuseColor.rgb *= texture(uTiles, vec3(vSt.xy, floor(vSt.z + 0.5))).rgb * ${(1 / MEAN).toFixed(3)};`);
    };
    mat.customProgramCacheKey = () => 'pavements';
    made.tex = tex; made.mat = mat; made.ready = true;
  }).catch((e) => { console.warn(`the pavements' pictures could not be loaded (${e.message})`); made.ready = true; });
  return made;
}

// ------------------------------------------------------------------ a tile's record (tools/tln/pave.py)
function readTile(v, o) {
  const nW = v.getUint16(o + 2, true), nK = v.getUint16(o + 4, true), nR = v.getUint16(o + 6, true), nG = v.getUint16(o + 8, true), buf = v.buffer;
  o += 14;
  const t = { keep: new Uint8Array(buf, o, 41 * 41), walks: [], kerbs: [], ramps: null, guides: null };
  o += 1682;
  const pts = (n) => { const a = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) a[i] = v.getInt16(o + i * 2, true) / 100; o += n * 4; return a; };
  const bytes = (n) => { const a = new Uint8Array(buf, o, n); o += n + (n & 1); return a; };
  for (let i = 0; i < nW; i++) {
    const w = { kind: v.getUint8(o), shade: v.getUint8(o + 1) / 128, rings: [] }, nr = v.getUint16(o + 2, true);
    o += 4;
    for (let k = 0; k < nr; k++) { const n = v.getUint16(o, true); o += 2; w.rings.push({ p: pts(n), f: bytes(n) }); }
    t.walks.push(w);
  }
  for (let i = 0; i < nK; i++) { const n = v.getUint16(o, true), ends = v.getUint8(o + 2); o += 4; t.kerbs.push({ ends, p: pts(n), b: bytes(n) }); }
  t.ramps = pts(nR * 2); t.guides = pts(nG * 2);
  return t;
}

const segDist2 = (a, i, x, z) => {
  const ax = a[i], az = a[i + 1], ex = a[i + 2] - ax, ez = a[i + 3] - az, l2 = ex * ex + ez * ez;
  let s = l2 > 0 ? ((x - ax) * ex + (z - az) * ez) / l2 : 0;
  s = s < 0 ? 0 : s > 1 ? 1 : s;
  const dx = x - ax - ex * s, dz = z - az - ez * s;
  return dx * dx + dz * dz;
};
// how much of the kerb's height a point has: near a kerb, and not at an edge level with the road
function riseIn(t) {
  const K = t.keep, R = t.ramps;
  return (x, z) => {
    const u = Math.min(39.999, Math.max(0, x / 4)), w = Math.min(39.999, Math.max(0, z / 4)), i = u | 0, j = w | 0, a = u - i, b = w - j, q = j * 41 + i;
    const k = ((K[q] * (1 - a) + K[q + 1] * a) * (1 - b) + (K[q + 41] * (1 - a) + K[q + 42] * a) * b) / 255;
    if (k <= 0) return 0;
    let d = RAMP * RAMP;
    for (let s = 0; s < R.length; s += 4) { const e = segDist2(R, s, x, z); if (e < d) d = e; }
    return KERB * k * Math.sqrt(d) / RAMP;
  };
}

// a smooth unevenness of the stones' colour (no picture: worked out at the corners)
const hash = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x, z) => {
  const i = Math.floor(x), j = Math.floor(z), a = x - i, b = z - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b);
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
};

// growing lists
class List {
  constructor(T, n) { this.T = T; this.a = new T(n); this.n = 0; }
  room(k) { if (this.n + k > this.a.length) { const b = new this.T(Math.max(this.a.length * 2, this.n + k)); b.set(this.a); this.a = b; } }
  cut() { return this.a.slice(0, this.n); }
}
const PA = new Float64Array(64), PB = new Float64Array(64);
// the part of a shape (n points in A) on one side of a line x = c or z = c (sign 1: over it), into B
function clip(A, n, ax, c, sign, B) {
  let m = 0;
  for (let i = 0; i < n; i++) {
    const j = i + 1 === n ? 0 : i + 1, p = (A[i * 2 + ax] - c) * sign, q = (A[j * 2 + ax] - c) * sign;
    if (p >= 0) { B[m * 2] = A[i * 2]; B[m * 2 + 1] = A[i * 2 + 1]; m++; }
    if ((p > 0 && q < 0) || (p < 0 && q > 0)) { const f = p / (p - q); B[m * 2] = A[i * 2] + (A[j * 2] - A[i * 2]) * f; B[m * 2 + 1] = A[i * 2 + 1] + (A[j * 2 + 1] - A[i * 2 + 1]) * f; m++; }
  }
  return m;
}

// ------------------------------------------------------------------ a tile's piece and its rise
function* tileSteps(t, ox, oz, raw) {
  const rise = riseIn(t), P = new List(Float32Array, 9000), N = new List(Int8Array, 12000), C = new List(Uint8Array, 12000), U = new List(Int16Array, 6000), I = new List(Uint32Array, 24000);
  const X = new List(Float32Array, 9000), cellOf = new List(Uint16Array, 8000);                // (a corner's place and rise, a walk's triangle's cell)
  let nv = 0;
  const put = (x, z, y, nx, ny, nz, layer, c, f, u, v) => {
    P.room(3); N.room(4); C.room(4); U.room(2); X.room(3);
    P.a[P.n] = x; P.a[P.n + 1] = y; P.a[P.n + 2] = z; P.n += 3;
    N.a[N.n] = nx * 127; N.a[N.n + 1] = ny * 127; N.a[N.n + 2] = nz * 127; N.a[N.n + 3] = layer; N.n += 4;
    C.a[C.n] = Math.min(255, c[0] * f * 255); C.a[C.n + 1] = Math.min(255, c[1] * f * 255); C.a[C.n + 2] = Math.min(255, c[2] * f * 255); C.a[C.n + 3] = 255; C.n += 4;
    U.a[U.n] = Math.round(u * 256); U.a[U.n + 1] = Math.round(v * 256); U.n += 2;
    X.a[X.n] = x; X.a[X.n + 1] = z; X.n += 3;
    return nv++;
  };
  const tri = (a, b, c) => { I.room(3); I.a[I.n] = a; I.a[I.n + 1] = b; I.a[I.n + 2] = c; I.n += 3; };
  // the edge its stones are laid along, for each cell when first wanted: the kerb beside it, with the metres run so far, so the
  // rows go on from one stretch to the next, else the nearest straight wall
  const gs = [];
  for (const { p } of t.kerbs) for (let i = 0, run = 0; i + 3 < p.length; i += 2) { gs.push(p[i], p[i + 1], p[i + 2], p[i + 3], run); run += Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]); }
  const nKerb = gs.length;
  for (let i = 0; i < t.guides.length; i += 4) gs.push(t.guides[i], t.guides[i + 1], t.guides[i + 2], t.guides[i + 3], 0);
  const near = new Int32Array(G * G).fill(-2), Gd = Float32Array.from(gs);
  const guideAt = (c) => {
    if (near[c] !== -2) return near[c];
    const x = ((c % G) + 0.5) * CELL, z = (Math.floor(c / G) + 0.5) * CELL;
    let best = 20, k = -1;
    for (let i = 0; i < Gd.length; i += 5) { const d = Math.sqrt(segDist2(Gd, i, x, z)), q = i < nKerb ? d : 3 + d * 2; if (q < best) { best = q; k = i; } }
    return (near[c] = k);
  };
  for (const w of t.walks) {
    const rings = w.rings.map((r) => { const q = []; for (let i = 0; i < r.p.length; i += 2) q.push(new THREE.Vector2(r.p[i], r.p[i + 1])); return q; });
    const all = rings.flat(), faces = THREE.ShapeUtils.triangulateShape(rings[0], rings.slice(1));
    if (jobs.late()) yield;
    const [, m, col] = LAYERS[w.kind], seen = new Map(), walls = [];
    for (const r of w.rings) for (let i = 0, n = r.f.length; i < n; i++) if (r.f[i] === 2) { const j = (i + 1) % n; walls.push(r.p[i * 2], r.p[i * 2 + 1], r.p[j * 2], r.p[j * 2 + 1]); }
    const corner = (x, z, g) => {
      const key = (Math.round(x * 100) * 16384 + Math.round(z * 100)) * 8192 + g / 5 + 1, was = seen.get(key);
      if (was !== undefined) return was;
      const up = rise(x, z);
      let d = 0.81;
      for (let i = 0; i < walls.length; i += 4) { const e = segDist2(walls, i, x, z); if (e < d) d = e; }
      const f = w.shade * (0.7 + 0.3 * Math.sqrt(d) / 0.9) * (0.88 + 0.16 * noise((x + ox) / 6, (z + oz) / 6) + 0.1 * noise((x + ox) / 1.7 + 9, (z + oz) / 1.7));
      let u = x, v = z;
      if (g >= 0) { const ex = Gd[g + 2] - Gd[g], ez = Gd[g + 3] - Gd[g + 1], l = Math.hypot(ex, ez); u = Gd[g + 4] % m + ((x - Gd[g]) * ex + (z - Gd[g + 1]) * ez) / l; v = ((x - Gd[g]) * -ez + (z - Gd[g + 1]) * ex) / l; }
      const k = put(x, z, raw(x + ox, z + oz) + up + LIFT, 0, 1, 0, w.kind, col, f, u / m, v / m);
      X.a[k * 3 + 2] = up;
      seen.set(key, k);
      return k;
    };
    for (const [a, b, c] of faces) {
      const A = all[a], B = all[b], D = all[c];
      const i0 = Math.max(0, Math.floor(Math.min(A.x, B.x, D.x) / CELL)), i1 = Math.min(G - 1, Math.floor(Math.max(A.x, B.x, D.x) / CELL));
      for (let i = i0; i <= i1; i++) {
        PA[0] = A.x; PA[1] = A.y; PA[2] = B.x; PA[3] = B.y; PA[4] = D.x; PA[5] = D.y;
        let n = clip(PA, 3, 0, i * CELL, 1, PB);
        n = clip(PB, n, 0, (i + 1) * CELL, -1, PA);
        if (n < 3) continue;
        let z0 = 1e9, z1 = -1e9;
        for (let q = 0; q < n; q++) { z0 = Math.min(z0, PA[q * 2 + 1]); z1 = Math.max(z1, PA[q * 2 + 1]); }
        const strip = PA.slice(0, n * 2), j0 = Math.max(0, Math.floor(z0 / CELL)), j1 = Math.min(G - 1, Math.floor(z1 / CELL));
        for (let j = j0; j <= j1; j++) {
          let e = clip(strip, n, 1, j * CELL, 1, PA);
          e = clip(PA, e, 1, (j + 1) * CELL, -1, PB);
          if (e < 3) continue;
          const cell = j * G + i, g = guideAt(cell);
          let first = -1, last = -1;
          for (let q = 0; q < e; q++) {
            const k = corner(PB[q * 2], PB[q * 2 + 1], g);
            if (q === 0) first = k;
            else if (q > 1 && k !== last && k !== first && last !== first) {
              // (facing up: the corners turning the other way from x to z)
              const s = (X.a[last * 3] - X.a[first * 3]) * (X.a[k * 3 + 1] - X.a[first * 3 + 1]) - (X.a[last * 3 + 1] - X.a[first * 3 + 1]) * (X.a[k * 3] - X.a[first * 3]);
              if (Math.abs(s) > 1e-5) { if (s > 0) tri(first, k, last); else tri(first, last, k); cellOf.room(1); cellOf.a[cellOf.n++] = cell; }
            }
            last = k;
          }
        }
        if (jobs.late()) yield;
      }
      if (jobs.late()) yield;
    }
    if (jobs.late()) yield;
  }
  const nWalk = cellOf.n, kerbs = [];
  // a raised pavement's edge over open ground: the earth falling away from it
  for (const w of t.walks) for (const r of w.rings) for (let i = 0, n = r.f.length; i < n; i++) {
    if (r.f[i] !== 3) continue;
    const j = (i + 1) % n, ax = r.p[i * 2], az = r.p[i * 2 + 1], ex = r.p[j * 2] - ax, ez = r.p[j * 2 + 1] - az, l = Math.hypot(ex, ez);
    if (l < 0.05) continue;
    const nx = ez / l, nz = -ex / l, cuts = Math.ceil(l / 4);
    let a = -1;
    for (let c = 0; c <= cuts; c++) {
      const x = ax + ex * c / cuts, z = az + ez * c / cuts, up = rise(x, z), k = put(x, z, raw(x + ox, z + oz) + up + LIFT, nx * 0.3, 0.95, nz * 0.3, L_EARTH, EARTH, 0.9, x, z);
      put(x + nx * 0.4, z + nz * 0.4, raw(x + nx * 0.4 + ox, z + nz * 0.4 + oz) - 0.04, nx * 0.3, 0.95, nz * 0.3, L_EARTH, EARTH, 1, x + nx * 0.4, z + nz * 0.4);
      if (c && (up > 0.02 || X.a[a * 3 + 2] > 0.02)) { tri(a, a + 1, k); tri(k, a + 1, k + 1); }
      X.a[k * 3 + 2] = up; a = k;
    }
    if (jobs.late()) yield;
  }
  yield;
  // the kerbs
  const kc = LAYERS[L_KERB][2], mk = LAYERS[L_KERB][1];
  for (const { p, b, ends } of t.kerbs) {
    const n = p.length / 2, len = new Float32Array(n);
    for (let i = 1; i < n; i++) len[i] = len[i - 1] + Math.hypot(p[i * 2] - p[i * 2 - 2], p[i * 2 + 1] - p[i * 2 - 1]);
    const L = len[n - 1], round = n > 3 && Math.hypot(p[0] - p[n * 2 - 2], p[1] - p[n * 2 - 1]) < 0.03;
    // the way in from the road at each point (its left, x east and z south), shared by the two pieces that meet there
    const way = (i) => { const l = len[i + 1] - len[i] || 1; return [(p[i * 2 + 3] - p[i * 2 + 1]) / l, -(p[i * 2 + 2] - p[i * 2]) / l]; };
    const ins = [];
    for (let i = 0; i < n; i++) {
      const a = i > 0 ? way(i - 1) : round ? way(n - 2) : way(0), c = i < n - 1 ? way(i) : round ? way(0) : a, sx = a[0] + c[0], sz = a[1] + c[1], l = Math.hypot(sx, sz) || 1, k = Math.max(0.5, (sx * a[0] + sz * a[1]) / l);
      ins.push([sx / l / k, sz / l / k]);
    }
    const down = (s) => Math.min(ends & 1 ? s / 0.8 : 1, ends & 2 ? (L - s) / 0.8 : 1, 1);
    let row = -1;
    for (let i = 0; i + 1 < n; i++) {
      const l = len[i + 1] - len[i], cuts = Math.max(1, Math.ceil(l / 2)), alone = b[i] === 1, v0 = 0.125 + 0.25 * ((i * 7 + (len[i] | 0)) % 4);      // (one of the picture's four rows of blocks)
      let was = 0;
      for (let c = 0; c <= cuts; c++) {
        const f = c / cuts, x = p[i * 2] + (p[i * 2 + 2] - p[i * 2]) * f, z = p[i * 2 + 1] + (p[i * 2 + 3] - p[i * 2 + 1]) * f;
        const mx = ins[i][0] + (ins[i + 1][0] - ins[i][0]) * f, mz = ins[i][1] + (ins[i + 1][1] - ins[i][1]) * f, ml = Math.hypot(mx, mz) || 1, qx = mx / ml, qz = mz / ml;
        const s = len[i] + l * f, up = Math.max(0, rise(x + mx * 0.05, z + mz * 0.05) * Math.max(0, down(s))), h = up + LIFT + PROUD, bv = Math.min(BEVEL, h);
        const y0 = raw(x + ox, z + oz), y1 = raw(x + mx * CAP + ox, z + mz * CAP + oz), u = s / mk - Math.floor(len[i] / mk), tone = 0.92 + 0.12 * noise((s + ox) / 1.01, oz + i);
        const k = put(x, z, y0 - 0.05, -qx, 0, -qz, L_KERB, kc, 0.55, u, v0 - 0.09);
        put(x, z, y0 + h - bv, -qx, 0, -qz, L_KERB, kc, 0.86 * tone, u, v0);
        put(x, z, y0 + h - bv, -qx * 0.6, 0.8, -qz * 0.6, L_KERB, kc, 1.1 * tone, u, v0);
        put(x + mx * BEVEL, z + mz * BEVEL, y0 + h, -qx * 0.3, 0.95, -qz * 0.3, L_KERB, kc, 1.12 * tone, u, v0 + 0.008);
        put(x + mx * CAP, z + mz * CAP, y1 + h, 0, 1, 0, L_KERB, kc, tone, u, v0 + 0.075);
        if (alone) {
          put(x + mx * CAP, z + mz * CAP, y1 + h - 0.01, qx * 0.2, 0.97, qz * 0.2, L_EARTH, EARTH, 0.85, x, z);
          put(x + mx * (CAP + FALL), z + mz * (CAP + FALL), raw(x + mx * (CAP + FALL) + ox, z + mz * (CAP + FALL) + oz) - 0.04, qx * 0.2, 0.97, qz * 0.2, L_EARTH, EARTH, 1, x + mx, z + mz);
        }
        if (c) {
          for (const e of alone ? [0, 2, 3, 5] : [0, 2, 3]) { tri(row + e, k + e, row + e + 1); tri(row + e + 1, k + e, k + e + 1); }
          const fa = (c - 1) / cuts, xa = p[i * 2] + (p[i * 2 + 2] - p[i * 2]) * fa, za = p[i * 2 + 1] + (p[i * 2 + 3] - p[i * 2 + 1]) * fa;
          kerbs.push(xa, za, x, z, was, up, alone ? 1 : 0);
        }
        row = k; was = up;
      }
      if (jobs.late()) yield;
    }
  }
  yield;
  // ---- what the wheels ask: the walks' triangles and the kerbs' pieces by the cells they lie in
  const heads = new Uint32Array(G * G + 1), order = new Uint32Array(nWalk);
  for (let i = 0; i < nWalk; i++) heads[cellOf.a[i] + 1]++;
  for (let i = 0; i < G * G; i++) heads[i + 1] += heads[i];
  { const at = heads.slice(); for (let i = 0; i < nWalk; i++) order[at[cellOf.a[i]]++] = i; }
  const tv = new Uint32Array(nWalk * 3);
  for (let i = 0; i < nWalk; i++) for (let k = 0; k < 3; k++) tv[i * 3 + k] = I.a[order[i] * 3 + k];
  yield;
  const kSeg = Float32Array.from(kerbs), nSeg = kSeg.length / 7, kHead = new Uint32Array(G * G + 1);
  const each = (i, fn) => {
    const o = i * 7, r = kSeg[o + 6] ? CAP + FALL : 0.1, a0 = Math.max(0, Math.floor((Math.min(kSeg[o], kSeg[o + 2]) - r) / CELL)), a1 = Math.min(G - 1, Math.floor((Math.max(kSeg[o], kSeg[o + 2]) + r) / CELL));
    const b0 = Math.max(0, Math.floor((Math.min(kSeg[o + 1], kSeg[o + 3]) - r) / CELL)), b1 = Math.min(G - 1, Math.floor((Math.max(kSeg[o + 1], kSeg[o + 3]) + r) / CELL));
    for (let q = b0; q <= b1; q++) for (let a = a0; a <= a1; a++) fn(q * G + a);
  };
  for (let i = 0; i < nSeg; i++) each(i, (c) => { kHead[c + 1]++; });
  for (let i = 0; i < G * G; i++) kHead[i + 1] += kHead[i];
  const kAt = kHead.slice(), kItem = new Uint16Array(kHead[G * G]);
  for (let i = 0; i < nSeg; i++) each(i, (c) => { kItem[kAt[c]++] = i; });
  yield;

  const geo = new THREE.BufferGeometry(), nb = new THREE.InterleavedBuffer(N.cut(), 4);
  geo.setAttribute('position', new THREE.BufferAttribute(P.cut(), 3));
  geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(nb, 3, 0, true));
  geo.setAttribute('aLayer', new THREE.InterleavedBufferAttribute(nb, 1, 3, false));
  if (jobs.late()) yield;
  geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(C.cut(), 4), 3, 0, true));
  geo.setAttribute('aSt', new THREE.BufferAttribute(U.cut(), 2));
  geo.setIndex(new THREE.BufferAttribute(nv > 65535 ? I.cut() : Uint16Array.from(I.a.subarray(0, I.n)), 1));
  if (jobs.late()) yield;
  geo.computeBoundingSphere();
  return { geo, feel: { heads, tv, xz: X.cut(), kHead, kItem, kSeg, k: 0 } };
}

// the rise at a point of a tile (its own metres)
function feelAt(F, x, z) {
  const c = Math.min(G - 1, Math.floor(z / CELL)) * G + Math.min(G - 1, Math.floor(x / CELL)), T = F.tv, V = F.xz;
  let h = 0;
  for (let i = F.heads[c]; i < F.heads[c + 1]; i++) {
    const a = T[i * 3] * 3, b = T[i * 3 + 1] * 3, d = T[i * 3 + 2] * 3;
    const x0 = V[a], z0 = V[a + 1], ux = V[b] - x0, uz = V[b + 1] - z0, wx = V[d] - x0, wz = V[d + 1] - z0, px = x - x0, pz = z - z0, det = ux * wz - uz * wx;
    const p = (px * wz - pz * wx) / det, q = (ux * pz - uz * px) / det;
    if (p < -1e-4 || q < -1e-4 || p + q > 1.0001) continue;
    h = V[a + 2] + (V[b + 2] - V[a + 2]) * p + (V[d + 2] - V[a + 2]) * q;
    break;
  }
  for (let i = F.kHead[c]; i < F.kHead[c + 1]; i++) {
    const o = F.kItem[i] * 7, K = F.kSeg, ex = K[o + 2] - K[o], ez = K[o + 3] - K[o + 1], l = Math.sqrt(ex * ex + ez * ez);
    if (l < 1e-3) continue;
    const px = x - K[o], pz = z - K[o + 1], s = (px * ex + pz * ez) / l;
    if (s < 0 || s > l) continue;
    const d = (px * ez - pz * ex) / l;                      // in from the road's edge
    if (d < 0) continue;
    if (K[o + 6] === 0) { if (d < FACE) h = Math.min(h, (K[o + 4] + (K[o + 5] - K[o + 4]) * s / l) * d / FACE); continue; }
    if (d > CAP + FALL) continue;
    const top = K[o + 4] + (K[o + 5] - K[o + 4]) * s / l, r = d < FACE ? top * d / FACE : d < CAP ? top : top * (1 - (d - CAP) / FALL);
    if (r > h) h = r;
  }
  return h;
}

export function createPave(scene, world, { phone = false, shadows = true } = {}) {
  if (!PAVE) return null;
  const group = still(new THREE.Group()), near = phone ? NEAR_PHONE : NEAR, keys = paveSquares().map((k) => k.split('_').map(Number));
  group.name = 'pavements';
  scene.add(group);
  // every tile's place in one table, so the wheels find theirs by two divisions
  const sx0 = Math.min(...keys.map((k) => k[0])), sx1 = Math.max(...keys.map((k) => k[0])) + 1, sz0 = Math.min(...keys.map((k) => k[1])), sz1 = Math.max(...keys.map((k) => k[1])) + 1;
  const X0 = G0 + sx0 * S, Z0 = G0 + sz0 * S, NX = (sx1 - sx0) * 4, table = new Array(NX * (sz1 - sz0) * 4).fill(null), live = new Map(), easing = new Set();
  world.addBump({
    x0: X0, z0: Z0, x1: G0 + sx1 * S - 0.001, z1: G0 + sz1 * S - 0.001,
    at(x, z) {
      const a = Math.floor((x - X0) / TILE), b = Math.floor((z - Z0) / TILE), F = table[b * NX + a];
      return F === null ? 0 : F.k * feelAt(F, x - X0 - a * TILE, z - Z0 - b * TILE);
    },
  });
  const raw = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);
  let lastX = 1e9, lastZ = 1e9, again = 0, was = 0, at = null;
  function* build(k, e, sq, rec) {
    const M = material(phone);
    while (!M.ready) yield 'wait';
    if (!M.mat) return;
    if (M.tex && !M.sent) { M.sent = true; jobs.upload(M.tex); yield 'frame'; }
    const { geo, feel } = yield* tileSteps(readTile(sq.view, rec.at), e.x, e.z, (x, z) => raw(Math.min(e.x + TILE - 0.001, Math.max(e.x, x)), Math.min(e.z + TILE - 0.001, Math.max(e.z, z))));      // (its own ground alone: the next square's may still be on its way)
    if (live.get(k) !== e) { geo.dispose(); return; }             // (the car has gone on meanwhile)
    const m = new THREE.Mesh(geo, M.mat);
    m.name = 'pavement'; m.position.set(e.x, 0, e.z); m.receiveShadow = shadows; m.userData.within = near + TILE; m.userData.ahead = true;
    haze.inAside(m, false);
    group.add(m);
    e.mesh = m; e.feel = feel; table[e.cell] = feel;
    // (under the car's own wheels it comes up over a second, not at once)
    if (at && at.x > e.x - 4 && at.x < e.x + TILE + 4 && at.z > e.z - 4 && at.z < e.z + TILE + 4) easing.add(feel); else feel.k = 1;
  }
  return {
    info: () => { let tris = 0, n = 0; for (const e of live.values()) if (e.mesh) { n++; tris += e.mesh.geometry.index.count / 3; } return { tiles: live.size, built: n, tris, easing: easing.size, keys: [...live.keys()] }; },
    update(car) {
      if (!car) return;
      at = car;
      const now = performance.now(), dt = Math.min(0.1, (now - was) / 1000);
      was = now;
      for (const F of easing) { F.k = Math.min(1, F.k + dt); if (F.k === 1) easing.delete(F); }
      if (Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) < 16 && (again === 0 || now < again)) return;
      lastX = car.x; lastZ = car.z; again = 0;
      if (car.x < X0 - near || car.z < Z0 - near || car.x > G0 + sx1 * S + near || car.z > G0 + sz1 * S + near) { if (live.size === 0) return; }
      for (const [sx, sz] of keys) {
        const x0 = G0 + sx * S, z0 = G0 + sz * S;
        if (Math.max(x0 - car.x, car.x - x0 - S, z0 - car.z, car.z - z0 - S) > near) continue;
        const sq = world.paveOf(sx, sz);
        if (sq === undefined) { again = now + 500; continue; }    // (its square still on its way)
        if (!sq) continue;
        for (const rec of sq.tiles) {
          const x = x0 + rec.tx * TILE, z = z0 + rec.tz * TILE, k = `${x}_${z}`;
          if (live.has(k)) continue;
          const dx = Math.max(x - car.x, 0, car.x - x - TILE), dz = Math.max(z - car.z, 0, car.z - z - TILE);
          if (dx * dx + dz * dz > near * near) continue;
          const e = { mesh: null, feel: null, x, z, cell: Math.round((z - Z0) / TILE) * NX + Math.round((x - X0) / TILE) };
          live.set(k, e);
          jobs.add(function* () { yield* build(k, e, sq, rec); }, 'pavements');
        }
      }
      for (const [k, e] of live) {
        if (Math.max(e.x - car.x, car.x - e.x - TILE, e.z - car.z, car.z - e.z - TILE) < near + 60) continue;
        live.delete(k);
        if (e.mesh) { group.remove(e.mesh); e.mesh.geometry.dispose(); table[e.cell] = null; easing.delete(e.feel); }
      }
    },
  };
}
