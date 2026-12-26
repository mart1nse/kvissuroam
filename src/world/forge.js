// Tartu's hand-made places as Blender made them again (tools/tartu/blender/forge.py; Martin, 22 Dec 2026: "review all the
// elements that have been created by hand earlier, and use blender to convert these. essentially all of it. start with the
// toomemägi lap and then continue over all tartu map"). A page with TOOME_PREVIEW (?city=tartu&fin=1; &forge=0 without),
// and Tallinn's with TLN_PREVIEW: its places the same way, the Pirita-Kose lap's own with LAP_BLEND (drawn alone: what a car meets is the old build's).
//
// A place still builds itself as it did, its boxes and tubes through Parts (src/race/landmarks.js) into one merged piece,
// so everything that asks about it (its walls for the car, its lists, its place in the queue) is what it was. That piece is
// then looked up here by how many corners it has and what they add up to; if Blender made it, its file is fetched, and once
// the warmer has its buffers on the card the mesh is given the new shape for the old: eased edges, the shade baked in
// where things meet, the same outline. A piece changed in the code since, moved or bent by its place afterwards, or drawn with
// something else than a plain solid material keeps the shape it has.
import * as THREE from 'three';
import { HEL_PREVIEW, RIGA_PREVIEW, TOWN_PREVIEW, PRN_PREVIEW, TLN_PREVIEW, RPL_PREVIEW } from '../city.js';
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { metreUV, grainy } from './grain.js';
import { paintScale } from './paintscale.js';
import { cardOnly } from './cardonly.js';
import { WHOLE_FX } from './rpl/grassfx.js';

export const FORGE = TOWN_PREVIEW && new URLSearchParams(location.search).get('forge') !== '0';
const DIR = `/data/${PRN_PREVIEW ? 'prn' : TLN_PREVIEW ? 'tln' : RPL_PREVIEW ? 'rpl' : HEL_PREVIEW ? 'hel' : RIGA_PREVIEW ? 'riga' : 'tartu'}/bake/forge/`;
const lin = Uint16Array.from({ length: 256 }, (_, i) => { const c = i / 255; return Math.round((c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4) * 65535); });
let index = null;
export const forged = { pieces: 0, swapped: 0, late: 0, left: [], world: null };     // (world: from main.js; the rest for tests)

const list = () => (index ||= fetch(`${DIR}index.json`).then((r) => (r.ok ? r.json() : {})).catch(() => ({})).then((all) => {
  const by = new Map();
  for (const [key, e] of Object.entries(all)) { if (!by.has(e.n)) by.set(e.n, []); by.get(e.n).push([key, e.s, e.g || []]); }
  return by;
}));
if (FORGE) list();

// a piece as Parts made it: P, C its corners' places and colours, n of them
export function offer(mesh, P, C, n) {
  let x = 0, y = 0, z = 0, c = 0;
  for (let i = 0, b = 0; i < n; b++) {
    const w = ((b * 40503) & 65535) / 65536 - 0.5;
    for (const e = Math.min(n, i + 36); i < e; i++) { const o = i * 3; x += P[o] * w; y += P[o + 1] * w; z += P[o + 2] * w; c += (C[o] + C[o + 1] + C[o + 2]) * w; }
  }
  const tol = 0.05 + n * 1e-6, plain = mesh.geometry;
  forged.pieces++;
  list().then((by) => {
    const hit = by.get(n)?.filter(([, s]) => Math.abs(s[0] - x) < tol && Math.abs(s[2] - z) < tol && Math.abs(s[3] - c) < tol).sort((a, b) => Math.abs(a[1][1] - y) - Math.abs(b[1][1] - y))[0];
    if (!hit) return;
    const get = () => fetch(`${DIR}${hit[0]}.bin`).then((r) => { if (!r.ok) throw new Error(`${hit[0]} ${r.status}`); return r.arrayBuffer(); })
      .then((buf) => jobs.add(swap(mesh, plain, buf, hit[0]), 'forge'))
      .catch((e) => console.warn('a piece stays plain:', e.message));
    if (Math.abs(hit[1][1] - y) < tol) { get(); return; }
    // the same piece at other heights: built before a neighbour's raised pavement, or while the map under some of it was not
    // in yet (then on the coarse ground there, metres off). Blender's stands on the real ground: taken once that is in, if
    // it is still the ground it was
    const wait = () => {
      const W = forged.world;
      if (mesh.geometry !== plain) return;
      if (!W || !hit[2].length || !hit[2].every(([a, b]) => W.ready(a, b))) { setTimeout(wait, 1500); return; }
      if (hit[2].every(([a, b, h]) => Math.abs(W.heightAt(a, b) - h) < 0.12)) { forged.late++; get(); } else forged.left.push(hit[0]);
    };
    wait();
  });
}

// the grains of a piece's parts (refine.py says which: bricks, plaster, boards, stone), shared pictures of 128 pixels: one
// material a grain for all places drawn alike, only on a computer. Each corner's place in the picture is its place on its own face, in metres.
const grained = new Map();
function* materials(mat, groups) {
  const out = [];
  for (const [kind] of groups) {
    const id = `${kind} ${mat.type} ${mat.side} ${mat.color.getHex()} ${mat.emissive?.getHex()} ${mat.flatShading} ${mat.roughness} ${mat.metalness} ${JSON.stringify(mat.userData)}`;
    if (kind && !grained.has(id)) { yield; const m = mat.clone(); m.name = `made by hand, ${kind}`; m.userData.shared = true; grained.set(id, grainy(m, kind)); }
    out.push(kind ? grained.get(id) : mat);
  }
  return out;
}
// Whether a triangle is of an upright round wall, its corners' normals turning with the curve, and the curve's radius (from its longest step
// across). A flat wall's measure along its own face runs wild there: each corner's face points another way, thousands of metres from the
// map's middle, and Kiek in de Kök's plaster came out as one stripe of zigzags up a plain tower (23 Dec 2026).
const CURVE = { r: 0 };
function round(P, N, I, t) {
  let far = 0;
  for (let a = 0; a < 3; a++) {
    const i = I[t + a], j = I[t + (a + 1) % 3], x = N.getX(i), z = N.getZ(i), X = N.getX(j), Z = N.getZ(j);
    if (Math.abs(N.getY(i)) > 0.6) return false;
    const turn = Math.abs(Math.atan2(x * Z - z * X, x * X + z * Z));
    if (turn > 1.2) return false;
    if (turn > 0.03 && turn > far) { far = turn; const dx = P[i * 3] - P[j * 3], dz = P[i * 3 + 2] - P[j * 3 + 2]; CURVE.r = Math.sqrt(dx * dx + dz * dz) / (2 * Math.sin(turn / 2)); }
  }
  return far > 0;
}
const METRES = { brick: 1.04, plaster: 2.4, stone: 1, concrete: 2, wood: 1.4 };
function* faceUV(g, groups) {
  const P = g.attributes.position.array, N = g.attributes.normal, I = g.index.array, uv = new Float32Array(P.length / 3 * 2), done = new Uint8Array(P.length / 3);
  for (const [kind, start, count] of groups) {
    const k = 1 / (METRES[kind] || 1), up = kind === 'wood';
    for (let t = start; t < start + count; t++) {
      if ((t & 4095) === 4095 && jobs.late()) yield;
      const i = I[t];
      if ((t - start) % 3 === 0 && round(P, N, I, t)) {      // (a tower's: along its curve)
        for (let c = t; c < t + 3; c++) { const j = I[c]; if (!done[j]) { done[j] = 1; const u = CURVE.r * Math.atan2(N.getX(j), N.getZ(j)) * k, v = P[j * 3 + 1] * k; uv[j * 2] = up ? v : u; uv[j * 2 + 1] = up ? u : v; } }
      }
      if (done[i]) continue;
      done[i] = 1;
      const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), l = Math.hypot(nx, nz), x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2];
      const flat = Math.abs(ny) > 0.8 || l < 1e-3, a = flat ? x : (x * nz - z * nx) / l, b = flat ? z : y;
      uv[i * 2] = (up && !flat ? b : a) * k; uv[i * 2 + 1] = (up && !flat ? a : b) * k;
    }
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

// A piece that reaches far (a bridge with its approaches, a street's fences) is drawn in parts (Martin, 23 Dec 2026, of ten ideas for
// Pärnu: "Do 1 2 3 4 5 6 7 8 10"): its list of triangles is sorted into places that lie together, halved along the longer way
// until each is small or short, and the mesh has a child for each that draws its own stretch of the one list on the one set of
// buffers, with its own bounds. So what is behind the camera, or behind a house (src/occlude.js), is left out.
const PART = 4000, SHORT = 45, WORTH = 6000;                 // (triangles a part has at most, or m it reaches; a piece under WORTH stays whole)
const CUT = new URLSearchParams(typeof location === 'undefined' ? '' : location.search).get('forgecut') !== '0';
function halve(X, Z, T, lo, hi) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, sx = 0, sz = 0;
  for (let i = lo; i < hi; i++) { const t = T[i], x = X[t], z = Z[t]; sx += x; sz += z; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  if (hi - lo <= PART || Math.max(x1 - x0, z1 - z0) < SHORT) return 0;
  const by = x1 - x0 > z1 - z0 ? X : Z, at = (by === X ? sx : sz) / (hi - lo);
  let a = lo, b = hi - 1;
  while (a <= b) { if (by[T[a]] < at) a++; else { const t = T[a]; T[a] = T[b]; T[b--] = t; } }
  return a > lo && a < hi ? a : 0;
}
function middles(P, I, X, Z) { for (let t = 0, i = 0; t < X.length; t++, i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3; X[t] = (P[a] + P[b] + P[c]) / 3; Z[t] = (P[a + 2] + P[b + 2] + P[c + 2]) / 3; } }
function boundsOf(P, I, i0, i1) {
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let i = i0; i < i1; i++) { const v = I[i] * 3; for (let k = 0; k < 3; k++) { const q = P[v + k]; if (q < lo[k]) lo[k] = q; if (q > hi[k]) hi[k] = q; } }
  return new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi));
}
// (the triangles of T[lo, hi) into the new list from index k, by the material each is drawn with; its stretches: [material, first index, how many])
function lay(I, T, lo, hi, kind, kinds, out, k) {
  const runs = [];
  for (let m = 0; m < kinds; m++) {
    const k0 = k;
    for (let i = lo; i < hi; i++) { const t = T[i]; if (kind && kind[t] !== m) continue; out[k++] = I[t * 3]; out[k++] = I[t * 3 + 1]; out[k++] = I[t * 3 + 2]; }
    if (k > k0) runs.push([m, k0, k - k0]);
  }
  return runs;
}
function* cutUp(g) {
  const P = g.attributes.position.array, I = g.index.array, n = I.length / 3, X = new Float32Array(n), Z = new Float32Array(n), T = Uint32Array.from({ length: n }, (_, i) => i);
  middles(P, I, X, Z);
  const kinds = Math.max(1, g.groups.length), kind = kinds > 1 ? new Uint8Array(n) : null;
  if (kind) for (const q of g.groups) kind.fill(q.materialIndex, q.start / 3, (q.start + q.count) / 3);
  yield;
  const parts = [], open = [[0, n]];
  while (open.length) {
    const [lo, hi] = open.pop(), at = halve(X, Z, T, lo, hi);
    if (at) open.push([lo, at], [at, hi]); else parts.push([lo, hi]);
    if (jobs.late()) yield;
  }
  if (parts.length < 2) return null;
  const out = I.slice(), list = [];
  let k = 0;
  for (const [lo, hi] of parts) {
    const runs = lay(I, T, lo, hi, kind, kinds, out, k);
    list.push({ start: k, count: (hi - lo) * 3, runs, box: boundsOf(P, out, k, k + (hi - lo) * 3) });
    k += (hi - lo) * 3;
    if (jobs.late()) yield;
  }
  g.setIndex(new THREE.BufferAttribute(out, 1));
  return list;
}
function hang(mesh, g, list) {
  const kids = [];
  for (const p of list) {
    const q = new THREE.BufferGeometry();
    for (const name in g.attributes) q.setAttribute(name, g.attributes[name]);
    q.setIndex(g.index);
    q.setDrawRange(p.start, p.count);
    let mat = mesh.material;
    if (Array.isArray(mat)) { if (p.runs.length > 1) for (const [m, start, count] of p.runs) q.addGroup(start, count, m); else mat = mat[p.runs[0][0]]; }
    q.boundingBox = q.userData.box = p.box; q.boundingSphere = p.box.getBoundingSphere(new THREE.Sphere());
    const c = new THREE.Mesh(q, mat);
    c.matrixAutoUpdate = false; c.matrixWorld.copy(mesh.matrixWorld);
    c.castShadow = mesh.castShadow; c.receiveShadow = mesh.receiveShadow; c.renderOrder = mesh.renderOrder; c.name = mesh.name;
    if (mesh.userData.within) c.userData.within = mesh.userData.within;
    c.userData.seen = true;                              // (its buffers and program are on the card: a look aside may show it, src/still.js)
    kids.push(c);
  }
  // (the piece itself draws nothing now; it stays what its place knows, and what lets the buffers go)
  // (but on a computer's bottom rungs it is drawn whole again, one piece for the four or five of its parts in view: WHOLE_FX)
  g.clearGroups(); mesh.userData.noOcc = true;
  const whole = () => {
    const w = WHOLE_FX.value && !Array.isArray(mesh.material);
    g.setDrawRange(0, w ? Infinity : 0);
    for (const c of kids) c.visible = !w;
  };
  whole(); WHOLE_FX.heard.add(whole);
  g.addEventListener('dispose', () => { WHOLE_FX.heard.delete(whole); for (const c of kids) { c.removeFromParent(); c.geometry.dispose(); } });
  warm.outside(() => { for (const c of kids) mesh.add(c); });
}

// Corners i0 to i1 of the file laid out for the card, from the square's own middle and step; box: what they reach, taken along
// (three.js's own two calls for a piece's bounds go over all its corners three times: 46 ms of an old laptop, 24 Dec 2026)
function corners(square, i0, i1, words, bytes, pos, nor, col, box) {
  const x = square[0], y = square[1], z = square[2], step = square[3], lo = box.min, hi = box.max;
  for (let i = i0; i < i1; i++) {
    const a = i * 6, b = i * 12, p = i * 3, q = i * 4;
    pos[p] = x + words[a] * step; pos[p + 1] = y + words[a + 1] * step; pos[p + 2] = z + words[a + 2] * step;
    nor[q] = bytes[b + 6]; nor[q + 1] = bytes[b + 7]; nor[q + 2] = bytes[b + 8];
    col[q] = lin[bytes[b + 9]]; col[q + 1] = lin[bytes[b + 10]]; col[q + 2] = lin[bytes[b + 11]];
    const px = pos[p], py = pos[p + 1], pz = pos[p + 2];
    if (px < lo.x) lo.x = px; if (px > hi.x) hi.x = px;
    if (py < lo.y) lo.y = py; if (py > hi.y) hi.y = py;
    if (pz < lo.z) lo.z = pz; if (pz > hi.z) hi.z = pz;
  }
}
// (how far from c the corners i0 to i1 reach, squared, r2 or more)
function reach(pos, c, i0, i1, r2) {
  for (let p = i0 * 3; p < i1 * 3; p += 3) { const x = c.x - pos[p], y = c.y - pos[p + 1], z = c.z - pos[p + 2], d = x * x + y * y + z * z; if (d > r2) r2 = d; }
  return r2;
}

function swap(mesh, plain, buf, key) {
  return function* () {
    const same = () => mesh.geometry === plain && !!mesh.parent && !plain.attributes.position.version && plain.attributes.position.usage === THREE.StaticDrawUsage;
    if (!same()) { forged.left.push(key); return; }
    const dv = new DataView(buf), hn = dv.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hn)));
    const n = head.corners, v0 = 4 + hn, bytes = new Uint8Array(buf, v0, n * 12), words = new Uint16Array(buf, v0, n * 6);
    const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint16Array(n * 4);
    const box = new THREE.Box3(), sphere = new THREE.Sphere();
    let i = 0, r2 = 0;
    for (const square of head.squares) for (const e = i + square[4]; i < e;) {
      const to = Math.min(e, i + 2048);
      corners(square, i, to, words, bytes, pos, nor, col, box);
      i = to;
      if (jobs.late()) yield;
    }
    box.getCenter(sphere.center);
    for (i = 0; i < n; i += 16384) { r2 = reach(pos, sphere.center, i, Math.min(n, i + 16384), r2); if (jobs.late()) yield; }
    sphere.radius = Math.sqrt(r2);
    const at = v0 + ((n * 12 + 3) & ~3), g = new THREE.BufferGeometry();
    g.boundingBox = box; g.boundingSphere = sphere;
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
    g.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
    g.setIndex(new THREE.BufferAttribute(head.wide ? new Uint32Array(buf.slice(at, at + head.indices * 4)) : new Uint16Array(buf.slice(at, at + head.indices * 2)), 1));
    yield;
    let mat = mesh.material;
    if (plain.attributes.uv) { metreUV(g, mat.userData.grain); yield; }
    else if (paintScale() === 1 && !mat.map && !Object.hasOwn(mat, 'onBeforeCompile') && head.groups.some(([k]) => k)) {
      yield* faceUV(g, head.groups);
      mat = yield* materials(mat, head.groups);
      if (mat.length === 1) mat = mat[0]; else head.groups.forEach(([, start, count], j) => g.addGroup(start, count, j));
      yield;
    }
    const parts = CUT && head.indices >= WORTH * 3 && !mesh.children.length ? yield* cutUp(g) : null;
    if (parts && Array.isArray(mat)) { g.clearGroups(); for (const p of parts) for (const [m, start, count] of p.runs) g.addGroup(start, count, m); }
    cardOnly(g);                                              // (a phone's page lets its own copy go: 15 MB along the Toomemägi lap)
    // its buffers go to the card with a stand-in nobody sees, then the mesh changes shape within a frame
    const ahead = new THREE.Mesh(g, mat);
    ahead.castShadow = mesh.castShadow; ahead.receiveShadow = mesh.receiveShadow; ahead.userData.ahead = true; ahead.renderOrder = mesh.renderOrder;
    ahead.name = `forged ${key}`;
    if (!same()) { forged.left.push(key); g.dispose(); return; }
    warm.scope(() => mesh.parent.add(ahead));
    while (warm.holding(ahead)) yield 'wait';
    ahead.removeFromParent();
    if (!same()) { forged.left.push(key); g.dispose(); return; }
    mesh.geometry = g; mesh.material = mat; mesh.userData.forged = key;
    if (parts) hang(mesh, g, parts);
    plain.dispose();
    forged.swapped++;
  };
}
