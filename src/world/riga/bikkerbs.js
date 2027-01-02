// The kerbs of the Biķernieki circuit (src/world/riga/bikernieki.js), each as long, wide and high as it lies in 2026: the plan's `kerbs`
// [side, from, to, how far out it begins, how wide, how high at its back, metres a block, what kind, level behind it] (tools/riga/bikernieki/plan.py).
//
// What is drawn is what the wheels feel: the same cross-section is the shape and world.addBump's height. One picture for all of them
// (tools/riga/bikernieki/kerb.py: red, white, bare concrete, yellow, red bleached to pink, three of each), one shape cut by squares of ground.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { packedPhoto } from '../packfront.js';
import { cutSquares } from '../cutsquares.js';
import { slimNormals } from '../slim.js';
import { ktx2Ready } from '../../ktx2.js';
import { DATA } from '../../city.js';
import { addRattle, RIB_SOFT } from '../../race/rattle.js';
import { CIRCUIT, PACKED, RXT } from './biktrack.js';
import PLAN from './bikernieki-plan.json';
import RALLY from './bikrx-plan.json';
import DRIFT from './bikdrift-plan.json';

const STEP = 0.5, BACK = 0.26, TAPER = 1.2, PIECE = 20;   // m between stations; m behind it down to the grass; m it comes up over at each end; stations a bump
// across it: [metres in from its track side as a share of its width, height as a share of its top]
const ACROSS = [[0, 0.05], [0.14, 0.3], [0.5, 0.74], [0.88, 1], [1, 0.97]];
const LOOKS = { redwhite: [0, 1, 0.95], worn: [4, 1, 0.95], white: [1, 1, 0.93], bare: [2, 2, 0.95], yellow: [3, 3, 0.95] };     // (the picture's columns block by block, how clean)

// (T: the track whose border it lies along; the rallycross track's own are the second list, tools/riga/bikernieki/rx/plan.py)
const made = (T, list) => list.map(([side, from, to, begins, wide, top, block, look, level, grow = 0]) => {
  const n = Math.max(1, Math.round((to - from) / STEP)), X = new Float64Array(n + 1), Z = new Float64Array(n + 1), OX = new Float64Array(n + 1), OZ = new Float64Array(n + 1), M = new Float64Array(n + 1);
  for (let j = 0; j <= n; j++) {
    const [x, z, ox, oz] = T.border(from + ((to - from) * j) / n, side);
    X[j] = x; Z[j] = z; OX[j] = ox; OZ[j] = oz;
    if (j) M[j] = M[j - 1] + Math.sqrt((x - X[j - 1]) ** 2 + (z - Z[j - 1]) ** 2);
  }
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let j = 0; j <= n; j++) for (const d of [begins, begins + wide + BACK]) { const x = X[j] + OX[j] * d, z = Z[j] + OZ[j] * d; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  return { T, box: [x0, z0, x1, z1], white: look === 'white', side, from, to, begins, ends: begins + wide, wide, grow, top, block: block || 1, look: LOOKS[look] ? look : 'redwhite', level: !!level, n, X, Z, OX, OZ, M, len: M[n], head: 0, tail: 0 };
});
// a kerb of the corner the three tracks share that is on nobody's border (tools/riga/bikernieki/drift/plan.py): its line [x, z, ...] as a track with that one border
function along(flat) {
  const n = flat.length / 2, D = new Float64Array(n), T = [];
  for (let i = 1; i < n; i++) D[i] = D[i - 1] + Math.sqrt((flat[i * 2] - flat[i * 2 - 2]) ** 2 + (flat[i * 2 + 1] - flat[i * 2 - 1]) ** 2);
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1) * 2, b = Math.min(n - 1, i + 1) * 2, x = flat[b] - flat[a], z = flat[b + 1] - flat[a + 1], l = Math.sqrt(x * x + z * z); T.push([x / l, z / l]); }
  return {
    LEN: 1e9, long: D[n - 1], by: RXT,
    border(m, side) {
      let i = 1;
      while (i < n - 1 && D[i] < m) i++;
      const t = (m - D[i - 1]) / (D[i] - D[i - 1]), mix = (a, b) => a + (b - a) * t, x = mix(T[i - 1][0], T[i][0]), z = mix(T[i - 1][1], T[i][1]), l = Math.sqrt(x * x + z * z);
      return [mix(flat[i * 2 - 2], flat[i * 2]), mix(flat[i * 2 - 1], flat[i * 2 + 1]), (-z / l) * side, (x / l) * side];
    },
  };
}
export const KERBS = [...made(CIRCUIT, PLAN.kerbs), ...made(RXT, RALLY.kerbs), ...DRIFT.kerbs.flatMap(([flat, side, ...rest]) => { const T = along(flat); return made(T, [[side, 0, T.long, 0, ...rest]]); })];
// where the next kerb of that side goes straight on there is no way down and up again between the two: the lower of both tops, as a share of its own
const by = (a, b, T) => { const d = Math.abs(a - b) % T.LEN; return Math.min(d, T.LEN - d) < 0.4; };
for (const K of KERBS) for (const o of KERBS) if (o !== K && o.T === K.T && o.side === K.side && Math.abs(o.begins - K.begins) < 0.25) {
  if (by(o.to, K.from, K.T)) K.head = Math.min(1, o.top / K.top);
  if (by(o.from, K.to, K.T)) K.tail = Math.min(1, o.top / K.top);
}
// a white tail runs out to a point: how wide a kerb is m along it
function wideAt(K, m) {
  if (m < K.grow) return K.wide * (0.35 + 0.65 * (m / K.grow));          // (one that widens from a narrow beginning)
  if (!K.white || K.len > 9 || !K.head === !K.tail) return K.wide;
  return K.wide * (1 - 0.8 * (K.head ? m : K.len - m) / K.len);
}
// (as src/race/trackedge.js wants them: runs of [x, z, the way out, where it begins, where it ends])
export const kerbRuns = (T = CIRCUIT) => KERBS.filter((K) => (K.T.by || K.T) === T).map((K) => Array.from(K.X, (x, j) => [x, K.Z[j], K.OX[j], K.OZ[j], K.begins, K.begins + wideAt(K, K.M[j])]));

const ease = (t, from) => (t >= 1 ? 1 : t <= 0 ? from : from + (1 - from) * t * (2 - t));
const ends = (K, m) => Math.min(ease(m / TAPER, K.head), ease((K.len - m) / TAPER, K.tail));
// a kerb's height e metres out from its track side, m along it
function rise(K, m, e) {
  const wide = wideAt(K, m);
  if (e <= 0 || e >= wide + BACK) return 0;
  const h = K.top * ends(K, m);
  if (e > wide) return h * ACROSS[4][1] * (1 - (e - wide) / BACK);
  const u = e / wide;
  let k = 1;
  while (k < 4 && u > ACROSS[k][0]) k++;
  const a = ACROSS[k - 1], b = ACROSS[k];
  return h * (a[1] + ((b[1] - a[1]) * (u - a[0])) / (b[0] - a[0]));
}
function pieceAt(K, j0, j1, x, z) {
  let best = 0;
  for (let j = j0; j < j1; j++) {
    const ax = K.X[j + 1] - K.X[j], az = K.Z[j + 1] - K.Z[j], px = x - K.X[j], pz = z - K.Z[j], t = (px * ax + pz * az) / (ax * ax + az * az);
    if (t < -0.03 || t > 1.03) continue;
    const u = t < 0 ? 0 : t > 1 ? 1 : t, ox = K.OX[j] + (K.OX[j + 1] - K.OX[j]) * u, oz = K.OZ[j] + (K.OZ[j + 1] - K.OZ[j]) * u;
    const v = rise(K, K.M[j] + (K.M[j + 1] - K.M[j]) * u, (px - ax * u) * ox + (pz - az * u) * oz - K.begins);
    if (v > best) best = v;
  }
  return best;
}

// into the physics, as the page starts: the bumps under the wheels, and the tyres' sound on them (src/race/rattle.js)
export function kerbBumps(world) {
  for (const K of KERBS) for (let j = 0; j < K.n; j = Math.min(K.n, j + 2)) {
    const e = Math.min(K.n, j + 2), at = (i, d) => [K.X[i] + K.OX[i] * d, K.Z[i] + K.OZ[i] * d];
    addRattle([at(j, K.begins - 0.1), at(j, K.begins + wideAt(K, K.M[j]) + 0.05), at(e, K.begins + wideAt(K, K.M[e]) + 0.05), at(e, K.begins - 0.1)], RIB_SOFT);
  }
  for (const K of KERBS) for (let j0 = 0; j0 < K.n; j0 += PIECE) {
    const j1 = Math.min(K.n, j0 + PIECE), far = K.ends + BACK;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (let j = j0; j <= j1; j++) for (const d of [K.begins, far]) { const x = K.X[j] + K.OX[j] * d, z = K.Z[j] + K.OZ[j] * d; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    world.addBump({ x0: x0 - 0.05, z0: z0 - 0.05, x1: x1 + 0.05, z1: z1 + 0.05, at: (x, z) => pieceAt(K, j0, j1, x, z) });
  }
}
export function kerbHeight(x, z) {
  let h = 0;
  for (let k = 0; k < KERBS.length; k++) { const b = KERBS[k].box; if (x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3]) h = Math.max(h, pieceAt(KERBS[k], 0, KERBS[k].n, x, z)); }
  return h;
}

function askPicture() {
  const t = { map: null, done: false }, url = `${DATA}bake/bik-kerbs`;
  const have = (map) => { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; map.name = 'bikernieki kerbs'; t.map = map; t.done = true; };
  const jpg = () => new THREE.TextureLoader().load(`${url}.jpg`, (map) => { map.flipY = false; have(map); }, undefined, () => { t.done = true; });
  const packed = PACKED && !/[?&]ktx2=0/.test(location.search) ? ktx2Ready() : null;
  if (packed) packed.load(`${url}.ktx2`, have, undefined, jpg); else jpg();
  return t;
}

const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
// their shape, in the place's queued job. h(x, z): the ground without the kerbs
export function* kerbMeshes(group, h, { phone = false } = {}) {
  if (!KERBS.length) return;
  const pic = askPicture(), rnd = rndOf(23), inset = 0.006, across = phone ? [0, 2, 3, 4] : [0, 1, 2, 3, 4], cols = across.length + 1;
  // (cast in pieces of half a block, so a colour ends where a piece does; a phone's are whole blocks)
  const per = (K) => (phone || K.block < 1.3 ? 1 : 2), slabsOf = (K) => Math.max(1, Math.round((K.len * per(K)) / K.block));
  let slabs = 0;
  for (const K of KERBS) slabs += slabsOf(K);
  const nv = slabs * 2 * cols, pos = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), col = new Uint8Array(nv * 4), idx = new (nv > 65535 ? Uint32Array : Uint16Array)(slabs * (cols - 1) * 6);
  let v = 0, q = 0;
  for (const K of KERBS) {
    const many = slabsOf(K), long = K.len / many, [even, odd, clean] = LOOKS[K.look];
    for (let s = 0; s < many; s++) {
      const kind = Math.floor(s / per(K)) % 2 ? odd : even, no = Math.floor(rnd() * 3), flip = rnd() < 0.5, tone = clean + rnd() * 0.07, first = v;
      for (const f of [0, 1]) {
        const m = (s + f) * long, wide = wideAt(K, m), [x, z, ox, oz] = K.T.border(K.from + ((K.to - K.from) * m) / K.len, K.side);
        for (let c = 0; c < cols; c++) {
          const back = c === across.length, u = back ? 1 : ACROSS[across[c]][0], e = K.begins + wide * u + (back ? 0.03 : 0), X = x + ox * e, Z = z + oz * e;
          pos[v * 3] = X; pos[v * 3 + 1] = h(X, Z) + (back && !K.level ? -0.05 : 0.004 + rise(K, m, Math.max(0.0001, wide * u))); pos[v * 3 + 2] = Z;
          uv[v * 2] = (kind + inset + (back ? 0.96 : u) * (1 - 2 * inset)) / 5; uv[v * 2 + 1] = (no + inset + (flip ? 1 - f : f) * (1 - 2 * inset)) / 3;
          const l = Math.round(255 * Math.min(1, back ? 0.55 : tone));
          col[v * 4] = l; col[v * 4 + 1] = l; col[v * 4 + 2] = l; col[v * 4 + 3] = 255;
          v++;
        }
      }
      for (let c = 0; c + 1 < cols; c++) {
        const a = first + c, b = a + cols;
        // (wound to face up on either side of the lap)
        if (K.side > 0) { idx[q++] = a; idx[q++] = a + 1; idx[q++] = b; idx[q++] = b; idx[q++] = a + 1; idx[q++] = b + 1; }
        else { idx[q++] = a; idx[q++] = b; idx[q++] = a + 1; idx[q++] = b; idx[q++] = b + 1; idx[q++] = a + 1; }
      }
      if (jobs.late()) yield;
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  geo.computeVertexNormals();
  slimNormals(geo);
  yield 'frame';
  while (!pic.done) yield 'wait';
  if (phone && pic.map) { pic.map = yield* packedPhoto(pic.map); yield 'frame'; }
  const mat = new THREE.MeshLambertMaterial({ map: pic.map, vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  if (pic.map) { jobs.upload(pic.map); yield; }
  for (const g of cutSquares(geo, 60)) {
    const m = new THREE.Mesh(g, mat);
    m.name = 'bikernieki kerbs'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.ahead = true; m.userData.within = 600;
    group.add(m);
  }
}
