// The kerbs of Vantaa's kart track (src/world/hel/vantaa.js): eighteen of them, where his video of September 2026 has them
// (vantaathings.json `kerbs`), freshly painted red and white, two metres a band. Each is a concrete strip that comes up out of the
// tarmac to a hand's breadth at the grass; two on the outside of bends are ribbed across every 25 cm and rattle.
//
// What is drawn is what the wheels feel: the same cross-section is the shape and world.addBump's height, so a kerb lifts the
// car by what the eye sees. One picture for all of them (tools/hel/vantaa/kerb.py), one shape cut by squares of ground.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { cutSquares } from '../cutsquares.js';
import { slimNormals } from '../slim.js';
import { addRattleStrip, RIB } from '../../race/rattle.js';
import { ktx2Ready } from '../../ktx2.js';
import { DATA } from '../../city.js';
import { border } from './vantaatrack.js';
import THINGS from './vantaathings.json';

const STEP = 0.5;                                        // m between a kerb's stations
const BACK = 0.24;                                       // m behind it over which the bump comes down to the grass
const TAPER = 1.4;                                       // m along at each end over which it comes up
const PIECE = 20;                                        // stations a bump: a small box each, so few are asked anywhere
// across it: [metres in from its track side as a share of its width, height as a share of its top]
const ACROSS = [[0, 0.06], [0.16, 0.36], [0.5, 0.78], [0.86, 1], [1, 0.96]];
const top = (look) => (look === 'ribbed' ? 0.055 : 0.078);

// each kerb: its stations along the border, its measures
export const KERBS = THINGS.kerbs.map(([side, from, to, begins, ends, look]) => {
  const n = Math.round((to - from) / STEP), X = new Float64Array(n + 1), Z = new Float64Array(n + 1), OX = new Float64Array(n + 1), OZ = new Float64Array(n + 1), M = new Float64Array(n + 1);
  for (let j = 0; j <= n; j++) {
    const [x, z, ox, oz] = border(from + (to - from) * j / n, side);
    X[j] = x; Z[j] = z; OX[j] = ox; OZ[j] = oz;
    if (j) M[j] = M[j - 1] + Math.sqrt((x - X[j - 1]) ** 2 + (z - Z[j - 1]) ** 2);
  }
  return { side, from, to, begins, ends, look, n, X, Z, OX, OZ, M, len: M[n], top: top(look) };
});
// (as src/race/trackedge.js wants them: runs of [x, z, the way out, where it begins, where it ends])
export const kerbRuns = () => KERBS.map((K) => Array.from(K.X, (x, j) => [x, K.Z[j], K.OX[j], K.OZ[j], K.begins, K.ends]));

const ends = (K, m) => { const t = Math.min(1, m / TAPER, (K.len - m) / TAPER); return t <= 0 ? 0 : t * (2 - t); };
// a kerb's height e metres out from its track side, m along it
function rise(K, m, e) {
  const w = K.ends - K.begins;
  if (e <= 0 || e >= w + BACK) return 0;
  const h = K.top * ends(K, m);
  if (e > w) return h * ACROSS[4][1] * (1 - (e - w) / BACK);
  const u = e / w;
  let k = 1;
  while (k < 4 && u > ACROSS[k][0]) k++;
  const a = ACROSS[k - 1], b = ACROSS[k];
  return h * (a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]));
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

// into the physics, as the page starts: the bumps under the wheels, the ribs' rattle
export function kerbBumps(world) {
  for (const K of KERBS) {
    for (let j0 = 0; j0 < K.n; j0 += PIECE) {
      const j1 = Math.min(K.n, j0 + PIECE), far = K.ends + BACK;
      let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
      for (let j = j0; j <= j1; j++) for (const d of [K.begins, far]) { const x = K.X[j] + K.OX[j] * d, z = K.Z[j] + K.OZ[j] * d; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      world.addBump({ x0: x0 - 0.05, z0: z0 - 0.05, x1: x1 + 0.05, z1: z1 + 0.05, at: (x, z) => pieceAt(K, j0, j1, x, z) });
    }
    if (K.look === 'ribbed') addRattleStrip(Array.from(K.X, (x, j) => [x, K.Z[j]]), Array.from(K.OX, (x, j) => [x, K.OZ[j]]), K.begins, K.ends, RIB);
  }
}
export function kerbHeight(x, z) {
  let h = 0;
  for (const K of KERBS) h = Math.max(h, pieceAt(K, 0, K.n, x, z));
  return h;
}

// the picture: four kinds across (smooth red and white, ribbed red and white), four faces of each down, a metre each; packed for the
// card where the page has a loader for it, else the JPG
function askPicture() {
  const t = { map: null, done: false }, url = `${DATA}vantaa-kerbs`;
  const have = (map) => { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; map.name = 'vantaa kerbs'; t.map = map; t.done = true; };
  const jpg = () => new THREE.TextureLoader().load(`${url}.jpg`, (map) => { map.flipY = false; have(map); }, undefined, () => { t.done = true; });
  const packed = ktx2Ready();
  if (packed) packed.load(`${url}.ktx2`, have, undefined, jpg); else jpg();
  return t;
}

const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
// their shape, in the place's queued job. h(x, z): the ground without the kerbs
export function* kerbMeshes(group, h, { phone = false } = {}) {
  const pic = askPicture(), rnd = rndOf(23), inset = 0.006, across = phone ? [0, 2, 3, 4] : [0, 1, 2, 3, 4], cols = across.length + 1, lines = phone ? [0, 1] : [0, 0.5, 1];
  let slabs = 0;
  for (const K of KERBS) slabs += Math.ceil(K.len);
  const nv = slabs * lines.length * cols, pos = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), col = new Uint8Array(nv * 4), idx = new Uint16Array(slabs * (lines.length - 1) * (cols - 1) * 6);
  let v = 0, q = 0;
  for (const K of KERBS) {
    const w = K.ends - K.begins, ribbed = K.look === 'ribbed' ? 2 : 0, many = Math.ceil(K.len), long = K.len / many;
    for (let s = 0; s < many; s++) {
      const kind = ribbed + (Math.floor(s / 2) % 2), no = Math.floor(rnd() * 4), flip = rnd() < 0.5, tone = (K.look === 'worn' ? 0.8 : 0.94) + rnd() * 0.08, first = v;
      for (const f of lines) {
        const m = (s + f) * long, p = K.from + (K.to - K.from) * m / K.len, [x, z, ox, oz] = border(p, K.side);
        for (let c = 0; c < cols; c++) {
          const back = c === across.length, [u] = back ? [1] : ACROSS[across[c]], e = K.begins + w * u + (back ? 0.03 : 0), X = x + ox * e, Z = z + oz * e;
          pos[v * 3] = X; pos[v * 3 + 1] = h(X, Z) + (back ? -0.05 : 0.004 + rise(K, m, Math.max(0.0001, w * u))); pos[v * 3 + 2] = Z;
          uv[v * 2] = (kind + inset + (back ? 0.96 : u) * (1 - 2 * inset)) / 4; uv[v * 2 + 1] = (no + inset + (flip ? 1 - f : f) * (1 - 2 * inset)) / 4;
          const l = Math.round(255 * Math.min(1, back ? 0.5 : tone));
          col[v * 4] = l; col[v * 4 + 1] = Math.round(l * (K.look === 'worn' ? 0.97 : 1)); col[v * 4 + 2] = Math.round(l * (K.look === 'worn' ? 0.92 : 1)); col[v * 4 + 3] = 255;
          v++;
        }
      }
      for (let r = 0; r + 1 < lines.length; r++) for (let c = 0; c + 1 < cols; c++) {
        const a = first + r * cols + c, b = a + cols;
        // (wound to face up on either side of the lap)
        if (K.side < 0) { idx[q++] = a; idx[q++] = a + 1; idx[q++] = b; idx[q++] = b; idx[q++] = a + 1; idx[q++] = b + 1; }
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
  const mat = new THREE.MeshLambertMaterial({ map: pic.map, vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  if (pic.map) { jobs.upload(pic.map); yield; }
  for (const g of cutSquares(geo, 60)) {
    const m = new THREE.Mesh(g, mat);
    m.name = 'vantaa kerbs'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.ahead = true;
    group.add(m);
  }
}
