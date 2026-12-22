// Tartu's hand-made places as Blender made them again (tools/tartu/blender/forge.py; Martin, 22 Dec 2026: "review all the
// elements that have been created by hand earlier, and use blender to convert these. essentially all of it. start with the
// toomemägi lap and then continue over all tartu map"). A page with TOOME_PREVIEW (?city=tartu&fin=1; &forge=0 without),
// and Tallinn's with TLN_PREVIEW: its places the same way, but for the Pirita-Kose lap's own.
//
// A place still builds itself as it did, its boxes and tubes through Parts (src/race/landmarks.js) into one merged piece,
// so everything that asks about it (its walls for the car, its lists, its place in the queue) is what it was. That piece is
// then looked up here by how many corners it has and what they add up to; if Blender made it, its file is fetched, and once
// the warmer has its buffers on the card the mesh is given the new shape for the old: eased edges, the shade baked in
// where things meet, the same outline. A piece changed in the code since, moved or bent by its place afterwards, or drawn with
// something else than a plain solid material keeps the shape it has.
import * as THREE from 'three';
import { TOWN_PREVIEW, PRN_PREVIEW, TLN_PREVIEW, RPL_PREVIEW } from '../city.js';
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { metreUV, grainy } from './grain.js';
import { paintScale } from './paintscale.js';
import { cardOnly } from './cardonly.js';

export const FORGE = TOWN_PREVIEW && new URLSearchParams(location.search).get('forge') !== '0';
const DIR = `/data/${PRN_PREVIEW ? 'prn' : TLN_PREVIEW ? 'tln' : RPL_PREVIEW ? 'rpl' : 'tartu'}/bake/forge/`;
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
const METRES = { brick: 1.04, plaster: 2.4, stone: 1, concrete: 2, wood: 1.4 };
function* faceUV(g, groups) {
  const P = g.attributes.position.array, N = g.attributes.normal, I = g.index.array, uv = new Float32Array(P.length / 3 * 2), done = new Uint8Array(P.length / 3);
  for (const [kind, start, count] of groups) {
    const k = 1 / (METRES[kind] || 1), up = kind === 'wood';
    for (let t = start; t < start + count; t++) {
      if ((t & 4095) === 4095 && jobs.late()) yield;
      const i = I[t];
      if (done[i]) continue;
      done[i] = 1;
      const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i), l = Math.hypot(nx, nz), x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2];
      const flat = Math.abs(ny) > 0.8 || l < 1e-3, a = flat ? x : (x * nz - z * nx) / l, b = flat ? z : y;
      uv[i * 2] = (up && !flat ? b : a) * k; uv[i * 2 + 1] = (up && !flat ? a : b) * k;
    }
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

function swap(mesh, plain, buf, key) {
  return function* () {
    const same = () => mesh.geometry === plain && !!mesh.parent && !plain.attributes.position.version && plain.attributes.position.usage === THREE.StaticDrawUsage;
    if (!same()) { forged.left.push(key); return; }
    const dv = new DataView(buf), hn = dv.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hn)));
    const n = head.corners, v0 = 4 + hn, bytes = new Uint8Array(buf, v0, n * 12), words = new Uint16Array(buf, v0, n * 6);
    const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint16Array(n * 4);
    let i = 0;
    for (const [x, y, z, step, count] of head.squares) for (const e = i + count; i < e; i++) {
      const a = i * 6, b = i * 12, p = i * 3, q = i * 4;
      pos[p] = x + words[a] * step; pos[p + 1] = y + words[a + 1] * step; pos[p + 2] = z + words[a + 2] * step;
      nor[q] = bytes[b + 6]; nor[q + 1] = bytes[b + 7]; nor[q + 2] = bytes[b + 8];
      col[q] = lin[bytes[b + 9]]; col[q + 1] = lin[bytes[b + 10]]; col[q + 2] = lin[bytes[b + 11]];
      if ((i & 2047) === 2047 && jobs.late()) yield;
    }
    const at = v0 + ((n * 12 + 3) & ~3), g = new THREE.BufferGeometry();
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
    cardOnly(g);                                              // (a phone's page lets its own copy go: 15 MB along the Toomemägi lap)
    g.computeBoundingSphere(); g.computeBoundingBox();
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
    plain.dispose();
    forged.swapped++;
  };
}
