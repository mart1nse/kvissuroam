// What runs along Tartu's streets in bays, as Blender made it (tools/tartu/blender/rows.py -> public/data/tartu/bake/rows.bin;
// Martin, 22 Dec 2026: "cover the visual side of the hand built stuff also in toomemägi lap ... if the shape stays the same
// then just remake them in blender to look good"): the garden walls of field stones, the steel guard rail, the garden fences.
// A page with TOOME_PREVIEW alone. The places say where a row runs, how high and in what colour, as they did for their plain
// boxes and pictures; what a car meets there is theirs too and knows nothing of this. The file is asked for with the page
// (main.js), so a place knows as it builds whether it is there: without it each call here gives false and the place draws what
// it drew before.
//
// A straight row is copies of its bays, a piece of them for some 30 m of street, drawn within NEAR metres of the camera
// (userData.within); past that the row is what it was: a fence its flat picture, a wall the bay's simple form (userData.beyond, the
// same sphere, so one of the two is drawn). The far form throws the shadow of both (`casts`, src/still.js). A row round a
// bend is bays bent along its line in one piece.
import * as THREE from 'three';
import { loadUnits, tinted } from '../blenderkit.js';
import { grainy, metreUV } from '../grain.js';
import { cardOnly } from '../cardonly.js';
import { jobs } from '../../jobs.js';

const NEAR = { wall: 60, fence: 46 }, PHONE = { wall: 26, fence: 24 }, LONG = 30;      // m
let file = null, small = false;
export const rowsFile = (phone) => { small = !!phone; return loadUnits('/data/tartu/bake/rows.bin').then((f) => (file = f)); };
export const rowsReady = () => !!file;
const bay = (unit) => file.head.units[unit].kinds;                        // (a bay's length, m)

// the pieces of a bay by their grain (a phone: all in one, no grain), each a geometry shared by all rows of that colour
const GRAIN = { stone: 'stone', mortar: 'stone', brick: 'stone', wood: 'wood', wall: 'concrete' };
const shapes = new Map(), mats = new Map();
function matOf(kind) {
  if (!mats.has(kind)) {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true });
    m.name = `street row ${kind}`; m.userData.shared = true;
    mats.set(kind, kind ? grainy(m, kind) : m);
  }
  return mats.get(kind);
}
function shapeOf(unit, tint, far) {
  const key = `${unit} ${tint} ${far}`;
  if (!shapes.has(key)) {
    const by = {};
    for (const p in file.head.units[unit].pieces) if ((p === 'far') === !!far) (by[(!small && !far && GRAIN[p]) || ''] ||= {})[p] = tint;
    shapes.set(key, Object.entries(by).map(([kind, pieces]) => { const g = tinted(file, unit, pieces); return [kind ? metreUV(g, kind) : g, matOf(kind)]; }));
  }
  return shapes.get(key);
}

// a line of [x, z] walked by its length: at(s) -> [x, z, the way it runs there (a unit vector)]
function walk(pts) {
  const S = [0];
  for (let i = 1; i < pts.length; i++) S.push(S[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const len = S[S.length - 1], way = pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; });
  let k = 1;
  return { len, S, at(s) {
    if (s < S[k - 1]) k = 1;
    while (k < pts.length - 1 && S[k] < s) k++;
    const t = (s - S[k - 1]) / (S[k] - S[k - 1] || 1), f = Math.max(0, Math.min(1, t)), a = pts[k - 1], b = pts[k];
    const wx = way[k - 1][0] * (1 - f) + way[k][0] * f, wz = way[k - 1][1] * (1 - f) + way[k][1] * f, l = Math.hypot(wx, wz) || 1;
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, wx / l, wz / l];
  } };
}

// a sphere round some bays, and their copies in one piece a shape under it
function copies(group, list, unit, tint, far, sphere, name) {
  for (const [g, m] of shapeOf(unit, tint, far)) {
    const im = new THREE.InstancedMesh(g, m, list.length);
    list.forEach((b, i) => im.instanceMatrix.array.set(b.m, i * 16));
    im.boundingSphere = sphere.clone(); im.name = name;
    im.receiveShadow = true;
    if (far) { im.userData.beyond = near('wall'); im.userData.casts = im.castShadow = true; } else im.userData.within = near(name.startsWith('wall') ? 'wall' : 'fence');
    group.add(im);
  }
}
const near = (what) => (small ? PHONE : NEAR)[what];

// A bay from a to b ([x, z] each, the street at the right hand), its foot at ya and yb: x along it, leaning with the ground, y straight
// up (sy times as high as in the file), z to the street
function bayAt(unit, a, b, ya, yb, sy) {
  const L = bay(unit) || 1, dx = b[0] - a[0], dz = b[1] - a[1], d = Math.hypot(dx, dz) || 1;
  return { unit, a, b, ya, yb, l: d, x: (a[0] + b[0]) / 2, y: (ya + yb) / 2, z: (a[1] + b[1]) / 2,
    m: [dx / L, (yb - ya) / L, dz / L, 0, 0, sy, 0, 0, -dz / d, 0, dx / d, 0, a[0], ya, a[1], 1] };
}
// the bays along pts, their ends at height y(x, z): units one or some, taken in turn
function baysAlong(pts, units, y, sy = 1) {
  const w = walk(pts), n = Math.max(1, Math.round(w.len / bay(units[0]))), P = Array.from({ length: n + 1 }, (_, i) => w.at(i * w.len / n));
  return P.slice(1).map((q, i) => { const p = P[i]; return bayAt(units[(i * 2 + (i / 3 | 0)) % units.length], p, q, y(p[0], p[1]), y(q[0], q[1]), sy); });
}
// lots of some LONG metres of them, each with the sphere its two forms share
function* lots(bays) {
  for (let i = 0; i < bays.length;) {
    const list = [], c = new THREE.Vector3();
    for (let l = 0; i < bays.length && l < LONG; i++) { list.push(bays[i]); l += bays[i].l; c.add(bays[i]); }
    c.divideScalar(list.length); c.y += 0.9;
    yield { list, sphere: new THREE.Sphere(c, Math.max(...list.map((b) => Math.hypot(b.x - c.x, b.y - c.y, b.z - c.z) + b.l / 2 + 1.4))) };
  }
}

// a garden wall along pts: units its bays ('garden0' ...), end one more piece where it stops (an arch wall's last pier)
// (in steps, inside a queued build: a unit's stones are read out of the file when a row first asks for them)
export function* wallSteps(group, pts, units, y, end = null) {
  if (!file) return false;
  for (const { list, sphere } of lots(baysAlong(pts, units, y))) {
    for (const u of units) { const own = list.filter((b) => b.unit === u); if (own.length) copies(group, own, u, 0xffffff, false, sphere, `wall ${u}`); if (jobs.late()) yield; }
    copies(group, list, units[0], 0xffffff, true, sphere, `wall ${units[0]}, far`);
    if (jobs.late()) yield;
  }
  if (end) single(group, end, pts[pts.length - 1], pts[pts.length - 1][0] - pts[pts.length - 2][0], pts[pts.length - 1][1] - pts[pts.length - 2][1], y);
  return true;
}
// posts, piers: [x, z, the way the row runs there (ux, uz)] each, its foot at y(x, z)
export function posts(group, unit, list, y) {
  if (!file) return false;
  for (let i = 0; i < list.length;) {
    const at = [], c = new THREE.Vector3(), [x0, z0] = list[i];
    for (; i < list.length && Math.hypot(list[i][0] - x0, list[i][1] - z0) < LONG; i++) {
      const [x, z, ux, uz] = list[i], l = Math.hypot(ux, uz) || 1, h = y(x, z);
      at.push({ m: [ux / l, 0, uz / l, 0, 0, 1, 0, 0, -uz / l, 0, ux / l, 0, x, h, z, 1] });
      c.add(_v.set(x, h + 1, z));
    }
    c.divideScalar(at.length);
    const sphere = new THREE.Sphere(c, 1.6 + Math.max(...at.map(({ m }) => Math.hypot(m[12] - c.x, m[13] + 1 - c.y, m[14] - c.z))));
    copies(group, at, unit, 0xffffff, false, sphere, `wall ${unit}`);
    copies(group, at, unit, 0xffffff, true, sphere, `wall ${unit}, far`);
  }
  return true;
}
const _v = new THREE.Vector3();
// A wall by its top, for one that stays level while the ground falls away under it: list of { unit, a, b, ta, tb (its top at both ends),
// hang (a unit that lies on the top: how many times as high as made) }, y the ground: a bay is as high as the lowest ground under it asks
const TALL = { bot: 2.63, graniteBay: 0.72 };                                // (m from the foot to the top, as made)
export function topRow(group, list, y, name = '') {
  if (!file) return false;
  const bays = list.map(({ unit, a, b, ta, tb, hang }) => {
    const g = Math.min(y(a[0], a[1]), y(b[0], b[1])), H = hang ? 0 : TALL[unit.replace(/\d+$/, '')], sy = hang || (Math.min(ta, tb) - g) / H, q = bayAt(unit, a, b, ta - H * sy, tb - H * sy, sy);
    q.y = hang ? (ta + tb) / 2 - 1.3 : g;
    return q;
  });
  for (const { list: some, sphere } of lots(bays)) for (const u of new Set(some.map((b) => b.unit))) {
    const own = some.filter((b) => b.unit === u);
    copies(group, own, u, 0xffffff, false, sphere, `wall ${u}${name}`); copies(group, own, u, 0xffffff, true, sphere, `wall ${u}${name}, far`);
  }
  return true;
}
// a line moved d metres to its right hand (to the street)
export const aside = (pts, d) => pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [p[0] - (b[1] - a[1]) / l * d, p[1] + (b[0] - a[0]) / l * d]; });
// a line as n pieces of one length: the points between them
export const parts = (pts, n) => { const w = walk(pts); return Array.from({ length: n + 1 }, (_, i) => { const [x, z] = w.at(w.len * i / n); return [x, z, w.len * i / n]; }); };
export const single = (group, unit, p, ux, uz, y) => posts(group, unit, [[p[0], p[1], ux, uz]], y);
// a pier of a wall's stones where it turns: at the middle one of three points
export function wallCorner(group, unit, [a, p, b], y) {
  const l0 = Math.hypot(p[0] - a[0], p[1] - a[1]) || 1, l1 = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1;
  single(group, unit, p, (p[0] - a[0]) / l0 + (b[0] - p[0]) / l1, (p[1] - a[1]) / l0 + (b[1] - p[1]) / l1, y);
}

// A fence along pts, its foot at y(x, z), or of bays laid one by one ([a, b, ya, yb]). hh, tw, mat: the flat picture it was (its height,
// how wide it is drawn, its material, see-through between the slats), kept as what is seen from afar and what throws the shadow.
// The board fence at the end of Veski (Martin, 23 Dec 2026: "the fence is perhaps would need more character"): segs [[a, b] ...] in
// the lap's way, the street at their right hand: runs of rust-red boards on their rails under a cap, uncut grass along the foot
export function boardFence(group, segs, y) {
  if (!file) return false;
  for (let i = 0; i < segs.length;) {
    const run = [segs[i][0], segs[i][1]];
    for (i++; i < segs.length && Math.hypot(segs[i][0][0] - run.at(-1)[0], segs[i][0][1] - run.at(-1)[1]) < 0.05; i++) run.push(segs[i][1]);
    jobs.run(wallSteps(group, run, ['rustBoards'], y, 'rustCorner'));
    jobs.run(wallSteps(group, run, ['grassFoot'], y));
  }
  return true;
}
export function fenceRow(group, pts, unit, y, o) { return file ? fenceBays(group, baysAlong(pts, [unit], y, o.sy), unit, o) : false; }
export function fencePanels(group, panels, unit, o) { return file ? fenceBays(group, panels.map(([a, b, ya, yb]) => bayAt(unit, a, b, ya, yb, o.sy ?? 1)), unit, o) : false; }
function fenceBays(group, bays, unit, { hh, tw, mat, tint = 0xffffff, shadows = true }) {
  let u = 0;
  for (const { list, sphere } of lots(bays)) {
    copies(group, list, unit, tint, false, sphere, `fence ${unit}`);
    const pos = [], uv = [], col = [], c = new THREE.Color(tint);
    for (const { a, b, ya, yb, l } of list) {
      const u1 = u + l / tw, q = [[a[0], ya, a[1], u, 0], [b[0], yb, b[1], u1, 0], [b[0], yb + hh, b[1], u1, 1], [a[0], ya + hh, a[1], u, 1]];
      for (const k of [0, 1, 2, 0, 2, 3]) { pos.push(q[k][0], q[k][1], q[k][2]); uv.push(q[k][3], q[k][4]); col.push(c.r, c.g, c.b); }
      u = u1;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    if (mat.vertexColors) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    g.boundingSphere = sphere.clone();
    const m = new THREE.Mesh(cardOnly(g), mat);
    m.name = `fence ${unit}, far`; m.castShadow = shadows; m.receiveShadow = true;
    m.userData.beyond = near('fence'); m.userData.casts = true;
    group.add(m);
  }
  return true;
}

// Pieces bent along a line, all in one mesh: items [{ unit, s (where its u = 0 comes), k (its length's stretch), turn (its other end
// first), tint, H and top (a wall by its top: made H high, it reaches top(s) from the ground wherever that lies) }], y(x, z, s) the ground.
const rise = (p, foot, top, H) => (p <= 0 ? foot + p : p < H ? foot + p * (top - foot) / H : top + p - H);
// (one item's corners from corner v of the piece's lists on: a plain loop, which the browser speeds up as it does not a generator's)
function bend(g, it, w, y, v, pos, nor) {
  const P = g.attributes.position.array, N = g.attributes.normal.array, k = it.k ?? 1, f = it.turn ? -1 : 1, n = P.length / 3;
  for (let i = 0; i < n; i++) {
    const u = P[i * 3] * k * f, s = it.s + u, [x, z, ux, uz] = w.at(s), o = (v + i) * 3, d = P[i * 3 + 2], a = N[i * 3] * f, c = N[i * 3 + 2];
    pos[o] = x - uz * d; pos[o + 1] = it.top ? rise(P[i * 3 + 1], y(x, z, s), it.top(s), it.H) : y(x, z, s) + P[i * 3 + 1]; pos[o + 2] = z + ux * d;
    nor[o] = ux * a - uz * c; nor[o + 1] = N[i * 3 + 1]; nor[o + 2] = uz * a + ux * c;
  }
  return n;
}
export function* bentSteps(group, pts, items, y, { far = false, name = 'bent row' } = {}) {
  if (!file) return null;
  const w = walk(pts), by = new Map();
  for (const it of items) for (const [g, m] of shapeOf(it.unit, it.tint ?? 0xffffff, far)) { if (!by.has(m)) by.set(m, []); by.get(m).push([g, it]); }
  const out = [];
  for (const [mat, list] of by) {
    const nv = list.reduce((n, [g]) => n + g.attributes.position.count, 0), ni = list.reduce((n, [g]) => n + g.index.count, 0);
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), col = new Float32Array(nv * 3), uv = mat.map ? new Float32Array(nv * 2) : null, idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let v = 0, t = 0;
    for (const [g, it] of list) {
      if (jobs.late()) yield;
      const n = bend(g, it, w, y, v, pos, nor);
      if (jobs.late()) yield;
      col.set(g.attributes.color.array, v * 3);
      if (uv) uv.set(g.attributes.uv.array, v * 2);
      const I = g.index.array;
      for (let i = 0; i < I.length; i += 3) { idx[t + i] = I[i] + v; idx[t + i + 1] = I[i + (it.turn ? 2 : 1)] + v; idx[t + i + 2] = I[i + (it.turn ? 1 : 2)] + v; }
      v += n; t += I.length;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    if (uv) g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    const m = new THREE.Mesh(cardOnly(g), mat);
    m.name = name; m.castShadow = m.receiveShadow = true;
    group?.add(m); out.push(m);
  }
  return out;
}
// a fine bent row and its simple form, one of the two drawn as with the straight ones: a generator for the work queue (the wall
// round the Lai corner is 45 thousand corners: a tenth of a second in one go), the ground asked each 0.25 m of the line
export function* bentWall(group, pts, items, ground, name) {
  if (!file) return;
  const w = walk(pts), n = Math.max(1, Math.ceil(w.len / 0.25)), h = Float32Array.from({ length: n + 1 }, (_, i) => { const [x, z] = w.at(i * w.len / n); return ground(x, z); });
  const y = (x, z, s) => { const t = Math.max(0, Math.min(n - 1e-6, s / w.len * n)), i = Math.floor(t); return h[i] + (h[i + 1] - h[i]) * (t - i); };
  yield;
  const fine = yield* bentSteps(null, pts, items, y, { name });
  const far = yield* bentSteps(null, pts, items, y, { name: `${name}, far`, far: true });
  far[0].geometry.computeBoundingSphere();
  for (const m of fine) { m.geometry.boundingSphere = far[0].geometry.boundingSphere.clone(); m.userData.within = near('wall'); m.castShadow = false; }
  for (const m of far) { m.userData.beyond = near('wall'); m.userData.casts = true; }
  group.add(...fine, ...far);
}
export const lengthOf = (pts) => walk(pts).len;
export const bayOf = (unit) => bay(unit);
// a bay's shape for a fence whose panels a car can knock off (breakfence.js): its middle at 0
export function panelOf(unit, tint = 0xffffff) {
  if (!file) return null;
  return shapeOf(unit, tint, false).map(([g, m]) => [g.clone().translate(-bay(unit) / 2, 0, 0), m, bay(unit)]);
}
export const nearFence = () => near('fence');
