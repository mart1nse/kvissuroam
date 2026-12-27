// The Pärnu preview's Blender units in the game (?city=parnu&fin=1, PRN_PREVIEW in src/city.js; Martin, 22 Dec 2026:
// "start pärnu blender realism revamp aswell ... real color, texture, 3d depth"). tools/prn/blender/kit.py makes them: a
// page is one picture (painted wear and Blender's contact shade together) and many units, each a small shape whose faces
// lie in that picture. So a page is one material, and what stands in one square of the map is one piece, whatever it is:
//
//   const page = yield* bakedPage('audru');                 // in a queued job; null when it cannot be had: build the plain shapes
//   const lay = createLay(page, { cell: 64, near: 140 });
//   lay.stretch('belt0', a, b, ya, yb, na, nb, tint);       // a 2 m unit laid from point a to b (na, nb: which way its front looks at each end)
//   lay.put('flag', x, y, z, yaw);                          // one standing by itself, its front to yaw (atan2(fx, fz))
//   for (const m of yield* lay.meshes(pageMaterial(page, { shine }), opts)) group.add(m);
//
// A unit with a simpler form of itself ('<name>.lo', the same places in the picture) is drawn as that past `near`
// metres (its `sphereOf` the fine piece: whoever moves one's corners gives the other the same sphere, or both or neither
// would be drawn). A computer reads the picture at full size (2048, packed: 5.6 MB on its card), a phone at half (1.4).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { ktx2Ready } from '../../ktx2.js';
import { DATA } from '../../city.js';
import { softHex } from '../pastel.js';
import { cardOnly, cardOnlyAttrs, bytes3 } from '../cardonly.js';

// (the windows and doors of painted fronts are every city's: they lie with Pärnu's)
const dirOf = (name) => (name === 'fronts' ? `${import.meta.env.BASE_URL}data/prn/bake/` : `${DATA}bake/`);
const pages = new Map();
const small = () => typeof window !== 'undefined' && matchMedia('(pointer: coarse)').matches;

async function picture(name, half) {
  const k = ktx2Ready();
  if (k && !/[?&]ktx2=0/.test(location.search)) {
    try { return await k.loadAsync(`${dirOf(name)}${name}${half ? '-s' : ''}.ktx2`); } catch (e) { console.warn(`blend: ${name}.ktx2`, e?.message || e); }
  }
  const t = await new THREE.TextureLoader().loadAsync(`${dirOf(name)}${name}-s.jpg`);
  t.flipY = false; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
// how rough and how metal each place of the page is (a computer's alone; without it one figure for all of the page)
async function glossOf(name) {
  const k = ktx2Ready();
  if (small() || !k || /[?&]ktx2=0/.test(location.search)) return null;
  try { return await k.loadAsync(`${dirOf(name)}${name}-m.ktx2`); } catch { return null; }
}
async function load(name) {
  const [buf, map, gloss] = await Promise.all([fetch(`${dirOf(name)}${name}.bin`).then((r) => { if (!r.ok) throw new Error(`${r.status}`); return r.arrayBuffer(); }), picture(name, small()), glossOf(name)]);
  const n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n;
  map.name = `blend ${name}`; map.anisotropy = small() ? 2 : 8;
  const units = new Map();
  for (const [k, u] of Object.entries(head.units)) {
    let o = base + u.at;
    const P = new Int16Array(buf.slice(o, o + u.v * 6)); o += Math.ceil(u.v * 6 / 4) * 4;
    const N = new Int8Array(buf, o, u.v * 4); o += u.v * 4;
    const T = new Uint16Array(buf, o, u.v * 2); o += u.v * 4;
    units.set(k, { P, N, T, I: new Uint16Array(buf, o, u.i), q: u.q, n: u.v });
  }
  if (gloss) gloss.name = `blend ${name} gloss`;
  return { name, head, map, gloss, units };
}
// ask for a page early (its files come while the place waits for its turn), and wait for it in a queued job
export function askPage(name) {
  if (!pages.has(name)) { const e = { done: false, page: null }; pages.set(name, e); load(name).then((p) => { e.page = p; }, (x) => { console.warn(`blend: ${name}`, x?.message || x); }).finally(() => { e.done = true; }); }
  return pages.get(name);
}
export function* bakedPage(name) {
  const e = askPage(name);
  while (!e.done) yield 'wait';
  return e.page;
}

// the page's one material: with the richer look on a computer (`shine`) a surface that takes the place's own light, each
// part as rough and as metal as the page says; a plain one anywhere else
export function pageMaterial(page, { shine = false, env = 1.1, rough = 0.62, colours = true } = {}) {
  const o = { map: page.map, vertexColors: colours };
  if (!shine) return new THREE.MeshLambertMaterial(o);
  const g = page.gloss ? { roughness: 1, metalness: 1, roughnessMap: page.gloss, metalnessMap: page.gloss } : { roughness: rough, metalness: 0 };
  return new THREE.MeshStandardMaterial({ ...o, ...g, envMapIntensity: env });
}

// A unit cut to x0..x1 along and y0..y1 up (a wall's module to the length that is left, or to what stands over a door), as
// a unit of its own, its x counted from x0; its simpler form the same. Triangles are cut at the lines, their corners'
// places in the picture with them, so the paint keeps its size.
export function cropped(page, name, x0, x1, y0 = -1e3, y1 = 1e3) {
  const key = `${name}@${x0.toFixed(2)},${x1.toFixed(2)},${y0.toFixed(2)},${y1.toFixed(2)}`;
  if (!page.units.has(key)) {
    page.units.set(key, cut(page.units.get(name), x0, x1, y0, y1));
    const lo = page.units.get(`${name}.lo`);
    if (lo) page.units.set(`${key}.lo`, cut(lo, x0, x1, y0, y1));
  }
  return key;
}
function cut(u, x0, x1, y0, y1) {
  const seen = new Map(), P = [], N = [], T = [], I = [], q = u.q, Q = q * 2;   // (twice as coarse a step: moved to its new start it may reach further out)
  const lim = [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]];
  const corner = (c) => {
    const k = c.map((v) => Math.round(v * 64)).join();
    let i = seen.get(k);
    if (i === undefined) { seen.set(k, i = P.length / 3); P.push(Math.round((c[0] - x0) / Q), Math.round(c[1] / Q), Math.round(c[2] / Q)); N.push(c[3], c[4], c[5], 0); T.push(Math.round(c[6]), Math.round(c[7])); }
    return i;
  };
  for (let t = 0; t < u.I.length; t += 3) {
    let poly = [0, 1, 2].map((j) => { const k = u.I[t + j]; return [u.P[k * 3] * q, u.P[k * 3 + 1] * q, u.P[k * 3 + 2] * q, u.N[k * 4], u.N[k * 4 + 1], u.N[k * 4 + 2], u.T[k * 2], u.T[k * 2 + 1]]; });
    for (const [ax, at, way] of lim) {
      const next = [];
      for (let j = 0; j < poly.length; j++) {
        const a = poly[j], b = poly[(j + 1) % poly.length], da = (a[ax] - at) * way, db = (b[ax] - at) * way;
        if (da >= -1e-6) next.push(a);
        if ((da > 1e-6 && db < -1e-6) || (da < -1e-6 && db > 1e-6)) { const f = da / (da - db); next.push(a.map((v, m) => v + (b[m] - v) * f)); }
      }
      poly = next;
      if (poly.length < 3) break;
    }
    if (poly.length < 3) continue;
    const c = poly.map(corner);
    for (let j = 1; j + 1 < c.length; j++) if (c[0] !== c[j] && c[j] !== c[j + 1] && c[0] !== c[j + 1]) I.push(c[0], c[j], c[j + 1]);
  }
  return { P: Int16Array.from(P), N: Int8Array.from(N), T: Uint16Array.from(T), I: Uint16Array.from(I), q: Q, n: P.length / 3 };
}

// what lies in a box is taken out of a unit, and of its simple form: a doorway one drives through (boxes: [x0, x1, y0, y1, z0, z1] in its own metres)
export function cutOut(page, name, boxes) {
  for (const key of [name, `${name}.lo`]) {
    const u = page.units.get(key);
    if (u) page.units.set(key, boxes.reduce(without, u));
  }
}
function without(u, [x0, x1, y0, y1, z0, z1]) {
  const P = [...u.P], N = [...u.N], T = [...u.T], I = [], q = u.q, lim = [[0, x0, -1], [0, x1, 1], [1, y0, -1], [1, y1, 1]];
  const corner = (c) => {
    if (c[8] !== undefined) return c[8];
    P.push(Math.round(c[0] / q), Math.round(c[1] / q), Math.round(c[2] / q)); N.push(c[3], c[4], c[5], 0); T.push(Math.round(c[6]), Math.round(c[7]));
    return P.length / 3 - 1;
  };
  const lay = (poly) => { const c = poly.map(corner); for (let j = 1; j + 1 < c.length; j++) I.push(c[0], c[j], c[j + 1]); };
  const side = (poly, ax, at, way) => {
    const out = [];
    for (let j = 0; j < poly.length; j++) {
      const a = poly[j], b = poly[(j + 1) % poly.length], da = (a[ax] - at) * way, db = (b[ax] - at) * way;
      if (da >= -1e-6) out.push(a);
      if ((da > 1e-6 && db < -1e-6) || (da < -1e-6 && db > 1e-6)) { const f = da / (da - db); out.push(a.slice(0, 8).map((v, m) => v + (b[m] - v) * f)); }
    }
    return out;
  };
  for (let t = 0; t < u.I.length; t += 3) {
    let poly = [0, 1, 2].map((j) => { const k = u.I[t + j]; return [P[k * 3] * q, P[k * 3 + 1] * q, P[k * 3 + 2] * q, N[k * 4], N[k * 4 + 1], N[k * 4 + 2], T[k * 2], T[k * 2 + 1], k]; });
    const z = (poly[0][2] + poly[1][2] + poly[2][2]) / 3;
    if (z < z0 || z > z1 || lim.some(([ax, at, way]) => poly.every((c) => (c[ax] - at) * way >= 0))) { I.push(u.I[t], u.I[t + 1], u.I[t + 2]); continue; }
    for (const [ax, at, way] of lim) {                 // (past each side in turn: that piece stays, what is left goes on to the next)
      const out = side(poly, ax, at, way);
      if (out.length > 2) lay(out);
      poly = side(poly, ax, at, -way);
      if (poly.length < 3) break;
    }
  }
  return { ...u, P: Int16Array.from(P), N: Int8Array.from(N), T: Uint16Array.from(T), I: Uint16Array.from(I), n: P.length / 3 };
}

// a unit with its corners moved, under another name (a room as wide, high and deep as its place): at(x, y, z) gives the
// new place, in metres
export function reshaped(page, name, key, at) {
  const as = `${name}@${key}`;
  if (!page.units.has(as)) {
    const u = page.units.get(name), q = u.q * 1.5, P = new Int16Array(u.P.length);
    for (let k = 0; k < P.length; k += 3) { const c = at(u.P[k] * u.q, u.P[k + 1] * u.q, u.P[k + 2] * u.q); for (let j = 0; j < 3; j++) P[k + j] = Math.round(c[j] / q); }
    page.units.set(as, { ...u, P, q });
  }
  return as;
}

// what a unit painted in the pages' light grey (0xd6d5d3) is multiplied by to come out as `hex`, softened as every colour
// painted by hand in Pärnu (src/world/pastel.js)
const _c = new THREE.Color(), GREY = new THREE.Color(0xd6d5d3);
export function tint(hex) { _c.setHex(softHex(hex)); return [Math.min(1, _c.r / GREY.r), Math.min(1, _c.g / GREY.g), Math.min(1, _c.b / GREY.b)]; }

// one unit as a shape of its own (for copies)
export function unitGeometry(page, name) {
  const u = page.units.get(name), g = new THREE.BufferGeometry(), p = new Float32Array(u.n * 3);
  for (let k = 0; k < p.length; k++) p[k] = u.P[k] * u.q;
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(u.N.slice(), 4, true));
  g.setAttribute('uv', new THREE.BufferAttribute(u.T.slice(), 2, true));
  g.setIndex(new THREE.BufferAttribute(u.I.slice(), 1));
  return g;
}

// (hot: every corner of every stretch) a unit's corners written into a piece's lists from corner o on; e: the
// stretch, [ax, ay, az, bx, by, bz, nax, naz, nbx, nbz, unit's length, height's scale, r, g, b]
function writeUnit(u, e, at, o, pos, nor, uv, col) {
  const P = u.P, N = u.N, T = u.T, n = u.n, q = u.q, r = at[e + 12], g = at[e + 13], b = at[e + 14];
  const ax = at[e], ay = at[e + 1], az = at[e + 2], dx = at[e + 3] - ax, dy = at[e + 4] - ay, dz = at[e + 5] - az;
  const mx = at[e + 6], mz = at[e + 7], ex = at[e + 8] - mx, ez = at[e + 9] - mz, L = at[e + 10], sy = at[e + 11];
  const l = Math.sqrt(dx * dx + dz * dz) || 1, ux = dx / l, uz = dz / l;
  for (let k = 0; k < n; k++) {
    const x = P[k * 3] * q / L, y = P[k * 3 + 1] * q * sy, z = P[k * 3 + 2] * q, nx = mx + ex * x, nz = mz + ez * x;
    const i = (o + k) * 3, j = (o + k) * 4, t = (o + k) * 2;
    pos[i] = ax + dx * x + nx * z; pos[i + 1] = ay + dy * x + y; pos[i + 2] = az + dz * x + nz * z;
    const lx = N[k * 4], lz = N[k * 4 + 2];
    nor[j] = lx * ux + lz * nx; nor[j + 1] = N[k * 4 + 1]; nor[j + 2] = lx * uz + lz * nz;
    uv[t] = T[k * 2]; uv[t + 1] = T[k * 2 + 1];
    col[j] = r; col[j + 1] = g; col[j + 2] = b;
  }
}
function writeIndex(u, o, at, idx) { const I = u.I; for (let k = 0; k < I.length; k++) idx[at + k] = I[k] + o; }

export function createLay(page, { cell = 64, near = 140, name = page.name } = {}) {
  const cells = new Map();                                      // square -> { units: [name...], at: [15 numbers each] }
  const box = (x, z) => { const k = `${Math.floor(x / cell)},${Math.floor(z / cell)}`; let c = cells.get(k); if (!c) cells.set(k, c = { units: [], at: [] }); return c; };
  const add = (unit, x, z, e) => { if (!page.units.has(unit)) { console.warn(`blend: no unit ${unit}`); return; } const c = box(x, z); c.units.push(unit); c.at.push(...e); };
  return {
    // na, nb: the front's way at each end ([x, z], level, one long); t: a grey the picture is multiplied by, 0..1, or [r, g, b]
    stretch(unit, a, b, ya, yb, na, nb, t = 1, { len = 2, sy = 1 } = {}) {
      const c = Array.isArray(t) ? t : [t, t, t];
      add(unit, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, [a[0], ya, a[1], b[0], yb, b[1], na[0], na[1], nb[0], nb[1], len, sy, ...c.map((v) => Math.min(255, Math.round(v * 255)))]);
    },
    put(unit, x, y, z, yaw, t = 1, { sy = 1 } = {}) {
      const c = Array.isArray(t) ? t : [t, t, t], fx = Math.sin(yaw), fz = Math.cos(yaw);
      add(unit, x, z, [x, y, z, x + fz, y, z - fx, fx, fz, fx, fz, 1, sy, ...c.map((v) => Math.min(255, Math.round(v * 255)))]);
    },
    // the pieces, a square's each (two where some unit has a simpler form: the fine one near, the simple one beyond);
    // `moves`: their corners are written again later (a phone's page keeps those, and lets go of all the rest once sent);
    // `simple`: the simple forms alone (a phone's)
    * meshes(mat, { shadows = false, within = 0, moves = false, simple = false } = {}) {
      const out = [];
      for (const c of cells.values()) {
        const lo = c.units.some((n) => page.units.has(`${n}.lo`));
        let sphere = null;
        for (const far of simple ? [true] : lo ? [false, true] : [false]) {
          const us = c.units.map((n) => (far && page.units.get(`${n}.lo`)) || page.units.get(n));
          let nv = 0, ni = 0;
          for (const u of us) { nv += u.n; ni += u.I.length; }
          const pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), uv = new Uint16Array(nv * 2), col = new Uint8Array(nv * 4), idx = nv < 65536 ? new Uint16Array(ni) : new Uint32Array(ni);
          let v = 0, i = 0;
          for (let k = 0; k < us.length; k++) {
            writeUnit(us[k], k * 15, c.at, v, pos, nor, uv, col); writeIndex(us[k], v, i, idx);
            v += us[k].n; i += us[k].I.length;
            if ((k & 7) === 7 && jobs.late()) yield;
          }
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
          g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
          g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true));
          g.setAttribute('color', bytes3(col));
          g.setIndex(new THREE.BufferAttribute(idx, 1));
          if (sphere) g.boundingSphere = sphere.clone(); else { g.computeBoundingSphere(); sphere = g.boundingSphere; }
          if (moves) cardOnlyAttrs(g, ['normal', 'uv', 'color']); else cardOnly(g);
          const m = new THREE.Mesh(g, mat);
          m.name = `${name} blend${far ? ' far' : ''}`; m.matrixAutoUpdate = false; m.receiveShadow = true; m.castShadow = shadows && !far; m.userData.noOcc = m.userData.ahead = true;
          if (simple) m.userData.within = within; else if (lo && far) { m.userData.beyond = near; m.userData.sphereOf = out[out.length - 1]; } else if (lo) m.userData.within = near; else if (within) m.userData.within = within;
          out.push(m);
          yield;
        }
      }
      cells.clear();
      return out;
    },
  };
}

// copies of one unit each in its own colour, list of [x, y, z, yaw, height's scale, colour]: the fine ones within `near`
// metres, the simple form (when it has one) beyond, clumps of `per` with one sphere for both
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export function copies(page, unit, mat, list, { per = 60, near = 120, within = 0, shadows = false, name = unit } = {}) {
  const out = [], fine = unitGeometry(page, unit), simple = page.units.has(`${unit}.lo`) ? unitGeometry(page, `${unit}.lo`) : null;
  for (let o = 0; o < list.length; o += per) {
    const part = list.slice(o, o + per);
    let sphere = null;
    for (const far of simple ? [false, true] : [false]) {
      const im = new THREE.InstancedMesh(far ? simple : fine, mat, part.length);
      part.forEach(([x, y, z, yaw, sy = 1, c], k) => { im.setMatrixAt(k, M.compose(V.set(x, y, z), Q.setFromAxisAngle(UP, yaw), S.set(1, sy, 1))); if (c) im.setColorAt(k, c); });
      if (sphere) im.boundingSphere = sphere.clone(); else { im.computeBoundingSphere(); sphere = im.boundingSphere; }
      im.name = `${name}${far ? ' far' : ''}`; im.matrixAutoUpdate = false; im.receiveShadow = true; im.castShadow = shadows && !far;
      if (simple && far) { im.userData.beyond = near; im.userData.sphereOf = out[out.length - 1]; } else if (simple) im.userData.within = near; else if (within) im.userData.within = within;
      out.push(im);
    }
  }
  return out;
}
