// Tartu's street furniture as Blender made it, near the car (tools/tartu/blender/street.py; Martin, 22 Dec 2026: "review all
// the elements that have been created by hand earlier, and use blender to convert these. essentially all of it. start with
// the toomemägi lap and then continue over all tartu map"). A page with TOOME_PREVIEW (?city=tartu&fin=1), and Tallinn's
// with TLN_PREVIEW; what stands by the Pirita-Kose lap with LAP_BLEND.
//
// The map's lamps, poles, signs, benches and the rest stay what they were in src/world/props.js: a map square's plain boxes
// and tubes in one merged piece, seen from far and in every rule of the physics. Within some 80 m of the car (a phone 40)
// each is a copy of its kind's Blender shape in the same place, and its corners in the merged piece go 50 m down meanwhile,
// as a knocked one's do. The copies are filled again every STEP metres driven, in the work queue, and put in place in one
// go. What casts their shadows and what the car's paint mirrors is the plain shape in the same places: the fine ones are
// drawn in the frame alone.
//
// One file for all kinds (260 KB), fetched once, one material a grain, one shader program. A thing knocked loose or a pole
// that snaps shows the Blender shape too, while its weight, corners and bounces are the plain shape's (props.js makeBody).
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze, roundPlaces } from '../still.js';
import { grainy, metreUV } from './grain.js';
import { WHOLE_FX } from './rpl/grassfx.js';
import { RIGA } from '../city.js';
import { NEAR_REACH } from './nearreach.js';

const FILE = '/data/tartu/bake/street.bin';
const OWN = RIGA ? '/data/riga/bake/street.bin' : null;      // (Riga's own things, and its lamp post: tools/riga/blender/streetthings.py)
const STEP = 8;                                   // m driven between two fillings
//        seen fine to (m), the same on a phone, room for copies, its grain
const UNITS = {
  light: [80, 42, 64, 'metal'], pole: [80, 42, 40, 'wood'], signal: [70, 40, 48, 'metal'], lantern: [70, 40, 40, 'metal'],
  sign: [52, 30, 110, 'metal'], bench: [48, 28, 32, 'wood'], bin: [48, 28, 32, 'metal'], rack: [48, 28, 20, 'metal'], cabinet: [48, 28, 28, 'metal'],
  bollard: [48, 28, 110, 'metal'], raised: [48, 28, 40, 'metal'], park: [70, 40, 48, 'metal'], parkbin: [70, 40, 20, 'metal'],
  roadlamp: [80, 42, 56, 'metal'], crosslamp: [80, 42, 16, 'metal'], islelamp: [70, 40, 20, 'metal'], islepost: [48, 28, 28, 'metal'],
  polelamp: [80, 42, 24, 'metal'], hung: [70, 38, 40, 'metal'], walllamp: [60, 32, 30, 'metal'], adpillar: [70, 36, 6, 'metal'], poster: [55, 30, 12, 'metal'],
  locker: [48, 28, 8, 'metal'], lockerred: [48, 28, 8, 'metal'], lockeryellow: [48, 28, 8, 'metal'], terrace: [52, 28, 44, 'wood'], planter: [42, 24, 40, 'concrete'],
  bistro: [44, 26, 30, 'wood'], menuboard: [40, 24, 16, 'wood'], tub: [44, 26, 40, 'wood'],
  kuunibench: [55, 30, 20, 'wood'], kvass: [70, 40, 2, 'metal'], parasol: [60, 34, 12, 'metal'], stool: [48, 28, 40, 'metal'],
};

// ------------------------------------------------------------------ the file
const lin = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
// one unit: { all, body, shaft, low } geometries over the same corners (body: what goes with a snapped pole's top)
function unitOf(dv, u, v0, i0, grain, up) {
  const P = Object.entries(u.pieces), n = P.reduce((s, [, p]) => s + p[1], 0), m = P.reduce((s, [, p]) => s + p[3], 0);
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Float32Array(n * 3), idx = new Uint16Array(m), out = {};
  let at = 0, j = 0;
  const ranges = [];
  for (const [name, [v, count, t, k]] of P) {
    const glow = name === 'lit' ? 3.2 : 1;                 // (a candle's flame, brighter than the evening's light alone would draw it)
    for (let i = 0, o = v0 + v * 12; i < count; i++, o += 12) {
      const q = at + i;
      for (let c = 0; c < 3; c++) { pos[q * 3 + c] = dv.getInt16(o + c * 2, true) / 2000; nor[q * 4 + c] = dv.getInt8(o + 6 + c); col[q * 3 + c] = lin[dv.getUint8(o + 9 + c)] * glow; }
    }
    ranges.push([name, j, k]);
    for (let i = 0; i < k; i++) idx[j++] = dv.getUint16(i0 + (t + i) * 2, true) + at;
    at += count;
  }
  const g = out.all = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  metreUV(g, grain);
  if (up) { const U = g.attributes.uv.array; for (let i = 0; i < U.length; i += 2) { const t = U[i]; U[i] = U[i + 1]; U[i + 1] = t; } }      // (a pole's grain runs up it)
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  if (ranges.length > 1) for (const [name, start, count] of ranges) {
    const p = out[name] = new THREE.BufferGeometry();
    for (const a of ['position', 'normal', 'color', 'uv']) p.setAttribute(a, g.attributes[a]);
    p.setIndex(g.index); p.setDrawRange(start, count);
    p.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 5, 0), 12);
  }
  return out;
}
let file = null;
const read = (url) => fetch(url).then((r) => { if (!r.ok) throw new Error(`${url} ${r.status}`); return r.arrayBuffer(); });
function unpack(buf, byName, byKind) {
  const dv = new DataView(buf), hn = dv.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hn)));
  const v0 = 4 + hn, i0 = v0 + head.corners * 12;
  for (const [name, u] of Object.entries(head.units)) {
    if (!UNITS[name] || byName[name]) continue;                 // (a city's own form of a thing comes first and stays)
    byName[name] = { ...unitOf(dv, u, v0, i0, UNITS[name][3], name === 'pole'), name, grain: UNITS[name][3] };
    for (const k of u.kinds) byKind[k] = name;
  }
}
// { byName, byKind: kind of props.js ('sign' for all signs) -> name } of every unit, or null when it cannot be had
export function streetUnits() {
  return file ||= Promise.all([OWN && read(OWN).catch(() => null), read(FILE)]).then(([own, all]) => {
    const byName = {}, byKind = {};
    if (own) unpack(own, byName, byKind);
    unpack(all, byName, byKind);
    return { byName, byKind };
  }).catch((e) => { console.warn('street furniture stays plain:', e.message); return null; });
}

// ------------------------------------------------------------------ a stretch of a shaft (a pole that snapped)
// the shaft's triangles between the heights y0 and y1, and a face over each break
export function cut(g, y0, y1, h, inside) {
  const { position: P, normal: N, color: C, uv: U } = g.attributes, I = g.index.array, { start, count } = g.drawRange, pos = [], nor = [], col = [], uv = [];
  const V = (i) => [P.getX(i), P.getY(i), P.getZ(i), N.getX(i), N.getY(i), N.getZ(i), C.getX(i), C.getY(i), C.getZ(i), U.getX(i), U.getY(i)];
  const put = (v) => { pos.push(v[0], v[1], v[2]); nor.push(v[3], v[4], v[5]); col.push(v[6], v[7], v[8]); uv.push(v[9], v[10]); };
  const clip = (poly, y, s) => {
    const out = [];
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length], da = (a[1] - y) * s, db = (b[1] - y) * s;
      if (da >= 0) out.push(a);
      if (da >= 0 !== db >= 0) { const t = da / (da - db); out.push(a.map((v, k) => v + (b[k] - v) * t)); }
    }
    return out;
  };
  const lo = y0 <= 0 ? -1 : y0, hi = y1 >= h ? 99 : y1;
  let r0 = 0, r1 = 0;
  for (let t = start; t < start + count; t += 3) {
    let p = clip([V(I[t]), V(I[t + 1]), V(I[t + 2])], lo, 1);
    if (p.length > 2) p = clip(p, hi, -1);
    for (const v of p) { if (v[1] < lo + 0.001) r0 = Math.max(r0, Math.hypot(v[0], v[2])); if (v[1] > hi - 0.001) r1 = Math.max(r1, Math.hypot(v[0], v[2])); }
    for (let k = 1; k + 1 < p.length; k++) { put(p[0]); put(p[k]); put(p[k + 1]); }
  }
  for (const [y, r, s] of [[lo, r0 * 0.96, -1], [hi, r1 * 0.96, 1]]) if (r > 0) for (let i = 0; i < 10; i++) {
    const a = i / 10 * 2 * Math.PI, b = (i + 1) / 10 * 2 * Math.PI, e = [[0, 0], [Math.sin(s > 0 ? a : b) * r, Math.cos(s > 0 ? a : b) * r], [Math.sin(s > 0 ? b : a) * r, Math.cos(s > 0 ? b : a) * r]];
    for (const [x, z] of e) put([x, y, z, 0, s, 0, ...inside, x, z]);
  }
  const out = new THREE.BufferGeometry();
  for (const [name, a, k] of [['position', pos, 3], ['normal', nor, 3], ['color', col, 3], ['uv', uv, 2]]) out.setAttribute(name, new THREE.Float32BufferAttribute(a, k));
  return out;
}
export const PALE = [0.42, 0.3, 0.18], DARK = [0.03, 0.03, 0.035];      // (a wooden pole breaks pale, a steel one shows its dark inside)

// ------------------------------------------------------------------ the copies near the car
const TWIN = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
TWIN.name = 'street shadows';
function twinShown() { this.count = this.userData.shade; }
function twinHidden() { this.count = 0; }
const GONE = new THREE.Matrix4().makeScale(0, 0, 0);

// scene: where the copies stand; plain(kind) the parts of props.js of a kind, [{ pos, nor, col }]; live: its squares
// plainOnly(x, z): where they stay plain (Tallinn's Pirita-Kose lap without LAP_BLEND)
export function createStreetForms(scene, { phone = false, shadows = true, plain, live, meta, kindOf, plainOnly = null }) {
  let units = null, stale = true, busy = false, lx = 1e9, lz = 1e9, fills = 0, free = 0;     // (free: m the car may go from (lx, lz) before a thing comes or goes)
  const kits = {}, mats = {}, group = new THREE.Group();
  let fine = new Set(), next = new Set();
  group.name = 'street furniture';
  const matOf = (grain) => (mats[grain] ||= grainy(Object.assign(new THREE.MeshLambertMaterial({ vertexColors: true }), { name: `street furniture ${grain}` }), grain));

  // the plain shape of a kind as one geometry with the fine one's attributes (so one program draws both)
  function simple(kind, grain) {
    const pos = [], nor = [], col = [];
    for (const p of plain(kind)) for (let i = 0; i < p.pos.length; i += 3) { pos.push(p.pos[i], p.pos[i + 1], p.pos[i + 2]); nor.push(p.nor[i], p.nor[i + 1], p.nor[i + 2]); col.push(...p.col); }
    const g = new THREE.BufferGeometry();
    for (const [name, a] of [['position', pos], ['normal', nor], ['color', col]]) g.setAttribute(name, new THREE.Float32BufferAttribute(a, 3));
    return metreUV(g, grain);
  }
  streetUnits().then((got) => {
    if (!got) return;
    jobs.add(function* () {
      for (const [kind, name] of Object.entries(got.byKind)) {
        if (kits[name]) continue;
        const u = got.byName[name], cap = phone ? Math.ceil(UNITS[name][2] * 0.45) : UNITS[name][2], low = simple(kind, u.grain);
        const im = new THREE.InstancedMesh(u.all, matOf(u.grain), cap);
        im.name = `street ${name}`;
        im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        im.receiveShadow = shadows; im.castShadow = false;
        const same = (geo, mat, label) => { const s = new THREE.InstancedMesh(geo, mat, 1); s.instanceMatrix = im.instanceMatrix; s.name = `street ${name}, ${label}`; return s; };
        const look = same(low, im.material, 'in a look');
        look.receiveShadow = shadows;
        haze.inAside(im, false); haze.inAside(look, true);
        const all = [im, look], places = im.instanceMatrix.array.subarray(12);
        roundPlaces(im, places, 16, 0);
        if (!u.all.boundingSphere) u.all.computeBoundingSphere();
        const ball = u.all.boundingSphere, room = (ball.center.length() + ball.radius) * 1.4 + 1;      // (a plate set higher has its post drawn out)
        if (shadows) {
          const twin = same(low, TWIN, 'shadow');
          twin.castShadow = true; twin.onBeforeShadow = twinShown; twin.onAfterShadow = twinHidden;
          twin.userData.shadowStill = true;                // (filled again as the car goes: that is no moving thing, src/shadowcache.js)
          haze.inAside(twin, false);
          all.push(twin);
        }
        for (const m of all) { m.count = 0; m.boundingSphere = im.boundingSphere; m.matrixAutoUpdate = false; if (m !== look) m.visible = false; group.add(m); }
        kits[name] = { im, places, room, look, twin: all[2] || null, cap, n: 0, reach: UNITS[name][phone ? 1 : 0] * NEAR_REACH, list: [] };
        if (jobs.late()) yield;
      }
      units = got; stale = true;
      scene.add(group);
    }, 'street furniture');
  });

  // an entry's plain corners down out of sight, or back where they stand
  function sink(rec, e, down) {
    const m = rec.meshes[0];
    if (!m) return;
    const at = m.geometry.attributes.position, A = at.array, a = e.r0[0] * 3, b = e.r1[0] * 3;
    if (down) for (let i = a; i < b; i += 3) { A[i] = e.x; A[i + 1] = e.y - 50; A[i + 2] = e.z; }
    else {
      let i = a;
      for (const p of plain(kindOf(e.kind))) for (let k = 0, q = p.pos; k < q.length; k += 3, i += 3) { A[i] = e.x + q[k] * e.cs + q[k + 2] * e.sn; A[i + 1] = e.y + q[k + 1]; A[i + 2] = e.z - q[k] * e.sn + q[k + 2] * e.cs; }
    }
    at.addUpdateRange(a, b - a);
    at.needsUpdate = true;
  }

  // (a square's things: those within reach on their kinds' lists, and how far the car may go before one of them comes into reach or
  // leaves it, `gap`. A plain function, its square's thousands gone over in one go of some 0.1 ms)
  // (nearer: the share of its reach a kind is seen fine to, under one on a computer's bottom rungs)
  let gap = 0, nearer = 1;
  WHOLE_FX.heard.add(() => { stale = true; });
  function within(rec, cx, cz) {
    const l = rec.entries;
    for (let i = 0; i < l.length; i++) {
      const e = l[i];
      if (e.gone) continue;
      const kit = kits[units.byKind[kindOf(e.kind)]];
      if (!kit) continue;
      const x = e.x - cx, z = e.z - cz, d = Math.sqrt(x * x + z * z), off = d - kit.reach * nearer;
      if (off > gap || (plainOnly && plainOnly(e.x, e.z))) continue;
      if (Math.abs(off) < gap) gap = Math.abs(off);
      if (off < 0) { e.near = d; e.rec = rec; kit.list.push(e); }      // (`near` for the sort alone)
    }
  }
  function* fill(cx, cz) {
    nearer = WHOLE_FX.value ? 0.5 : 1;
    const S = meta.size, G0 = meta.grid0, far = (phone ? 42 : 80) * nearer;
    for (const n in kits) kits[n].list.length = 0;
    gap = 200;
    for (const [key, rec] of live) {
      const [sx, sz] = key.split('_').map(Number), x0 = G0 + sx * S, z0 = G0 + sz * S;
      const out = Math.max(x0 - cx, cx - x0 - S, z0 - cz, cz - z0 - S);      // (m to the square, negative inside)
      if (out > far) { gap = Math.min(gap, out - far); continue; }
      within(rec, cx, cz);
      if (jobs.late()) yield;
    }
    let to = gap;
    for (const n in kits) if (kits[n].list.length > kits[n].cap) { kits[n].list.sort((a, b) => a.near - b.near); kits[n].list.length = kits[n].cap; to = 0; }
    if (jobs.late(2)) yield;
    // (all of it at once: a thing changes its shape in one frame, never gone and never twice)
    next.clear();
    for (const n in kits) {
      const kit = kits[n], M = kit.im.instanceMatrix.array;
      let k = 0;
      for (const e of kit.list) {
        if (e.gone || !live.has(e.rec.key)) continue;
        const o = k * 16, tall = e.lift ? (2.5 + e.lift) / 2.5 : 1;        // (a plate set higher on its post: the post with it)
        M.fill(0, o, o + 16);
        M[o] = e.cs; M[o + 2] = -e.sn; M[o + 5] = tall; M[o + 8] = e.sn; M[o + 10] = e.cs; M[o + 12] = e.x; M[o + 13] = e.y; M[o + 14] = e.z; M[o + 15] = 1;
        e.kit = kit; e.slot = k++;
        next.add(e);
        if (!fine.has(e)) sink(e.rec, e, true);
      }
      show(kit, k);
    }
    for (const e of fine) if (!next.has(e)) { e.kit = null; if (!e.gone && live.has(e.rec.key)) sink(e.rec, e, false); }
    [fine, next] = [next, fine];
    fills++; free = to;
  }
  function show(kit, n) {
    const { im, look, twin } = kit;
    if (!n && !kit.n) return;
    kit.n = n;
    im.count = look.count = n; im.visible = n > 0;
    roundPlaces(im, kit.places, 16, n, kit.room);          // (one ball for all three)
    if (twin) { twin.userData.shade = n; twin.visible = n > 0; }
    im.instanceMatrix.clearUpdateRanges();
    im.instanceMatrix.addUpdateRange(0, n * 16);
    im.instanceMatrix.needsUpdate = true;
  }

  return {
    get ready() { return !!units; },
    get fills() { return fills; },
    get count() { return fine.size; },
    // a square has come or gone: gathered again at the next look
    touched() { stale = true; },
    // each frame
    update(x, z) {
      // (nothing comes or goes within `free` m: out on a track with no lamp or sign near, a filling now and then, not one each 8 m)
      if (!units || busy || (!stale && (x - lx) ** 2 + (z - lz) ** 2 < Math.max(STEP, free) ** 2)) return;
      lx = x; lz = z; stale = false; busy = true;
      jobs.add(function* () { try { yield* fill(x, z); } finally { busy = false; } }, 'street furniture near the car');
    },
    // an entry knocked: its copy goes with its plain corners
    drop(e) {
      if (!e.kit) return;
      const a = e.kit.im.instanceMatrix;
      e.kit.im.setMatrixAt(e.slot, GONE);
      a.addUpdateRange(e.slot * 16, 16); a.needsUpdate = true;
      if (e.kit.twin) e.kit.twin.userData.shadowNow = true;      // (and its shadow at once: src/shadowcache.js)
      e.kit = null; fine.delete(e);
    },
    // what a loose thing looks like: meshes in the plain shape's frame (turned by cs, sn), or null to keep the plain ones.
    // sh: the pole's shaft { h }; y0, y1 the stretch of it (whole when y0 is null). Those with `own` are let go with the body.
    loose(kind, cs, sn, lift, sh, y0, y1) {
      const u = units?.byName[units.byKind[kindOf(kind)]];
      if (!u) return null;
      const out = [], turn = Math.atan2(sn, cs), mat = matOf(u.grain);
      const add = (g, own, tall = 1) => { const m = new THREE.Mesh(g, mat); m.rotation.y = turn; m.scale.y = tall; m.receiveShadow = shadows; m.castShadow = shadows; m.userData.own = own; out.push(m); return m; };
      const tall = lift ? (2.5 + lift) / 2.5 : 1;
      if (y0 === null || !u.shaft) { add(u.all, false, tall); return out; }
      add(cut(u.shaft, y0, y1, sh.h, u.name === 'pole' ? PALE : DARK), true);
      if (y0 === 0 && u.low) add(u.low, false);
      if (y1 >= sh.h && u.body) { const m = add(u.body, false); m.position.y = lift || 0; }
      return out;
    },
  };
}
