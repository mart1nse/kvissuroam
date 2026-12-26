// The old tyres round Tapa's autocross track: lorry tyres laid in rows along both edges of the clay, heaps of them in the pit's sand
// at the west corner, single ones on the grass, some half sunk in it. Where each lies is read off the slanted air photo of May 2023
// metre by metre along the lap (tools/tapa/cross/README.md); the photo itself is not in the repository.
//
// A tyre is a small body a car shoves about (src/cars/tyrewall.js): those in a row have a bank at their back and give half a metre,
// one on the grass goes a few metres, the tractors' stand like a rock. Drawn as copies: a simple shape of 63 triangles a stretch of
// the lap, and Blender's (tools/tapa/cross/blender/things.py) laid over the ones nearest the car, which take the simple ones' places.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { addTyreWall } from '../../cars/tyrewall.js';
import { bakeMat } from './bake.js';
import { cardOnlyAttrs } from '../cardonly.js';

// [kind, from, to (m along the lap), off, off at the end (m from the middle: + left, - right), how many, how far they stray along and across]
// kind: t a lorry's tyre, s a car's, b a tractor's, c the one painted cream
const ROWS = [
  // the start straight and the first bend, east
  ['t', 79, 79, -10.2, -10.2, 1], ['t', 100.5, 100.5, -9.9, -9.9, 1], ['t', 129, 129, -14, -14, 1], ['t', 156.5, 157.2, -9, -8.1, 2], ['t', 177, 177, -8.6, -8.6, 1],
  ['s', 116, 149, -16.5, -9, 33, 0.3, 0.25], ['s', 149, 155, -9, -8.5, 6, 0.2, 0.2],
  ['t', 163, 168, 8.2, 8.2, 6, 0.6, 0.7], ['b', 173.5, 173.5, 8.3, 8.3, 1], ['t', 170, 170, 8.4, 8.4, 1], ['t', 183, 187, 10, 10.4, 4, 0.5, 0.6], ['b', 191, 191, 9.6, 9.6, 1], ['t', 243, 243, 11.7, 11.7, 1],
  // the long side south
  ['b', 288.3, 289.5, -11.2, -12.4, 2], ['t', 291.5, 291.5, -9, -9, 1], ['t', 315, 315, -15.5, -15.5, 1], ['t', 321.5, 331.5, -9, -9.5, 2],
  ['t', 367, 376, 7, 7.2, 6, 0.4, 0.4], ['t', 413, 421, 7.3, 7.5, 5, 0.5, 0.4], ['t', 432, 432, 8, 8, 1], ['t', 419, 424, -12.5, -12.7, 4, 0.5, 0.5], ['t', 427, 434, -10, -16, 14, 0.6, 1.0],
  ['t', 447.5, 454, -7.2, -7.3, 3, 0.4, 0.2], ['t', 455, 471, -7.4, -7.9, 34, 0.35, 0.65], ['t', 461.5, 467.5, -11.3, -12.8, 2], ['t', 485, 498, -7.2, -7.2, 7, 0.4, 0.3], ['t', 498.5, 498.5, -11.7, -11.7, 1],
  // the south bend, up the west side of the arm
  ['t', 510, 520, -13, -14.5, 12, 0.6, 0.8], ['t', 514.5, 518.5, -10.6, -9, 2], ['t', 523, 529, -13.5, -8.3, 6, 0.3, 0.3], ['t', 535, 543, -8, -9.5, 2],
  ['t', 541, 558, 7.6, 7.9, 18, 0.4, 0.5], ['b', 559.3, 559.3, 9.6, 9.6, 1], ['t', 562, 573, 8, 8, 9, 0.4, 0.5], ['t', 576, 588, 7, 6.6, 14, 0.3, 0.4],
  ['t', 550, 558, -12.5, -9, 14, 0.6, 0.9], ['b', 556.6, 557.6, -10.6, -12, 2], ['s', 573, 585, -8, -6.7, 12, 0.3, 0.3], ['t', 585, 600, -6.6, -6.6, 12, 0.4, 0.2], ['t', 607.5, 618.5, -10, -7, 3, 0.8, 0.6],
  // the straight to the west
  ['t', 611, 614, 7, 7, 3, 0.3, 0.3], ['t', 620, 630, 6.6, 6.4, 5, 0.6, 0.3], ['t', 634, 660, 6.1, 6.1, 42, 0.35, 0.6], ['t', 660, 665, 6.3, 6.4, 6, 0.3, 0.3], ['t', 672, 677, 7, 7.8, 5, 0.4, 0.4], ['b', 674.5, 674.5, 8.6, 8.6, 1],
  ['t', 683, 692, 6.6, 6.6, 13, 0.3, 0.4], ['t', 695, 708, 6.3, 6.3, 20, 0.3, 0.5], ['t', 712, 714, 6.8, 6.9, 2, 0.3, 0.2],
  ['t', 627, 663, -6.4, -6.9, 46, 0.35, 0.5], ['b', 659.5, 659.5, -8.6, -8.6, 1], ['t', 671, 686, -6.0, -6.0, 5, 1.0, 0.3], ['t', 703, 706, -7, -10, 12, 0.6, 0.7], ['s', 707, 727, -7, -7.1, 12, 0.7, 0.3], ['t', 713, 718, -12, -15, 8, 0.6, 0.8],
  // the heap before the west corner
  ['t', 727, 745, -9.6, -10.6, 40, 0.6, 1.5], ['t', 729, 743, -10.6, -11.2, 26, 0.6, 0.9],
  ['t', 752.5, 753.6, 9.8, 9.9, 2], ['t', 757, 770, 16, 16, 12, 0.6, 0.8], ['t', 787, 796, 10, 10, 4, 0.8, 0.5], ['t', 816.5, 816.5, 9.2, 9.2, 1], ['t', 829, 829, 7.9, 7.9, 1],
  ['t', 771, 779, -7.2, -14, 26, 0.7, 1.0], ['b', 782, 782, -7.2, -7.2, 1], ['t', 787, 792, -8, -14.5, 18, 0.6, 0.8], ['t', 795, 803.5, -6.6, -6.5, 4, 0.3, 0.2], ['t', 808, 811, -9, -13, 9, 0.5, 0.6],
  // the north-west and the long side back
  ['b', 887.5, 887.5, -9, -9, 1], ['t', 884, 884, 7.8, 7.8, 1], ['t', 968.5, 968.5, 8.3, 8.3, 1], ['t', 962, 974, -7, -7, 2], ['t', 975, 978, -7, -13, 13, 0.7, 0.5],
  ['t', 975, 993, 7, 8.5, 14, 0.4, 0.5], ['t', 1008.5, 1015.5, 11, 8.7, 2], ['t', 1023, 1027, 7.5, 7.5, 5, 0.3, 0.3],
  ['t', 1003, 993, -8.4, -10.5, 11, 0.3, 0.3], ['t', 992.5, 992.5, -11.5, -16, 5, 0.3, 0.3], ['t', 998, 998, -12, -16, 5, 0.4, 0.4], ['t', 1003, 1025, -7.6, -6.7, 22, 0.2, 0.15],
  ['t', 1035, 1095, -6.6, -6.7, 104, 0.4, 0.5], ['t', 1095, 1102, -7.2, -7.2, 7, 0.3, 0.3], ['t', 1108, 1116, -11, -12.5, 12, 0.5, 0.8], ['t', 1137, 1140, -6.2, -6.2, 4, 0.3, 0.3], ['t', 1143, 1152, -6.4, -6.4, 15, 0.3, 0.5], ['t', 1160, 1175, -6.6, -6.8, 5, 1.0, 0.3],
  ['t', 1076, 1092, 6.2, 6.2, 22, 0.3, 0.5], ['t', 1093, 1101, 6.8, 7.4, 8, 0.4, 0.7], ['t', 1104, 1178, 6.9, 6.3, 112, 0.4, 0.55], ['t', 1181, 1195, 6.8, 7.8, 9, 0.6, 0.6], ['t', 1198.5, 1200, 10, 10.4, 3, 0.6, 0.5],
  // the last bends
  ['t', 1223, 1260, 7.8, 7.1, 46, 0.4, 0.4], ['b', 1265, 1265, 8.4, 8.4, 1], ['t', 1264, 1268, 7.0, 7.0, 6, 0.4, 0.4], ['t', 1278, 1285, 6.4, 6.4, 13, 0.3, 0.4], ['t', 1290, 1310, 6.0, 6.0, 5, 1.2, 0.4],
  ['t', 1270, 1282, -7, -12, 16, 0.7, 1.2], ['c', 1287, 1287, -7.6, -7.6, 1], ['t', 1312, 1312, -12, -14, 8, 0.8, 0.8], ['b', 1209, 1209.2, -8.6, -8.6, 2],
];
const KIND = { t: { r: 0.5, w: 0.28 }, c: { r: 0.5, w: 0.28 }, s: { r: 0.31, w: 0.19 }, b: { r: 0.86, w: 0.5 } };
const RUN = 75;                                          // m of the lap a stretch: one body list and one mesh each
const LORRY = { r: 0.5, h: 0.28, mass: 85, bounce: 0.12, slide: 9, most: 2.6, side: 0.4, rock: 0.45, take: 0.7 };
const TRACTOR = { r: 0.86, h: 0.5, mass: 900, bounce: 0.35, slide: 6, most: 0.8, hold: 8, give: 0.1, rock: 0.8 };

const rndOf = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

// every tyre: { x, z, kind, r, w, i (the lap's metre), side, up (how many lie under it), yaw, tilt [x, z], stand, tone, room }
// at(m, off): the place on the map; out(side, i): the course's half width there
function lay(at, half) {
  const rnd = rndOf(911), out = [], cells = new Map(), key = (x, z) => Math.floor(x) * 100003 + Math.floor(z);
  for (const [kind, a, b, oa, ob, n, along = 0, across = 0] of ROWS) {
    const K = KIND[kind], side = Math.sign(oa);
    for (let k = 0; k < n; k++) {
      const t = n > 1 ? k / (n - 1) : 0, m = a + (b - a) * t + (rnd() - 0.5) * 2 * along;
      // (never on the clay: its edge and a hand's breadth clear at least, a metre for a tractor's tyre, which hardly gives)
      const off = side * Math.max(half(m, side) + K.r + (kind === 'b' ? 1 : 0.12), Math.abs(oa + (ob - oa) * t + (rnd() - 0.5) * 2 * across));
      const [x, z, tx, tz] = at(m, off);
      // (one that comes down on others lies on them, tipped off them)
      let up = 0, px = 0, pz = 0;
      for (let c = -1; c <= 1; c++) for (let d = -1; d <= 1; d++) for (const o of cells.get(key(x + c, z + d)) || []) {
        const ex = x - o.x, ez = z - o.z, l = Math.sqrt(ex * ex + ez * ez), need = (o.r + K.r) * 0.84;
        if (l < need && o.top > up) { up = o.top; px = ex / (l || 1); pz = ez / (l || 1); }
      }
      if (up > 0.6) { up = 0.3; }
      const lone = n <= 2, stand = kind === 't' && !up && n > 3 && rnd() < 0.09;
      const T = { x, z, kind, r: K.r, w: K.w, i: Math.round(m), up, top: up + K.w * 0.86, yaw: rnd() * 6.283, stand, sink: kind === 'b' ? 0.05 : stand ? 0.42 : rnd() * 0.09 + (lone ? 0 : 0.02),
        tilt: up ? [pz * 0.3 + (rnd() - 0.5) * 0.2, -px * 0.3 + (rnd() - 0.5) * 0.2] : [(rnd() - 0.5) * 0.24, (rnd() - 0.5) * 0.24], tone: 0.78 + rnd() * 0.5, warm: rnd(),
        bx: tz * side, bz: -tx * side, room: lone ? 2.4 : 0.55 };
      out.push(T);
      const q = key(x, z); (cells.get(q) || cells.set(q, []).get(q)).push(T);
    }
  }
  return out;
}

const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _s = new THREE.Vector3(), _n = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), _e = new THREE.Euler(), _c = new THREE.Color();

// the bodies, at once (the car meets them before they are drawn). at, half: tapacross.js. Returns { list, runs, build(parts), update(car) }
export function tapaTyres(world, at, half) {
  const list = lay(at, half), runs = [], by = new Map();
  list.forEach((T, k) => {
    const big = T.kind === 'b', id = `${big ? 'b' : 't'}${Math.floor((((T.i % 1415) + 1415) % 1415) / RUN)}`;
    let R = by.get(id);
    if (!R) { by.set(id, (R = { big, ids: [], W: null, im: null })); runs.push(R); }
    T.run = R; T.slot = R.ids.length; T.fine = -1; R.ids.push(k);
  });
  for (const R of runs) {
    R.W = addTyreWall(world, R.ids.map((k) => { const T = list[k]; return { x: T.x, z: T.z, bx: T.bx, bz: T.bz, room: T.room, tyres: 1, ins: R.big ? 0 : 0.5 - T.r }; }), { name: 'tapa tyres', tyres: 1, ...(R.big ? TRACTOR : LORRY) });
  }

  // a tyre's place now: on its ground, leaning with it, shoved as far as its body has gone
  function pose(T, shrink) {
    const W = T.run.W, k = T.slot, x = T.x + W.dx[k], z = T.z + W.dz[k], e = T.r * 0.8;
    const h = world.heightAt(x, z), sx = (world.heightAt(x + e, z) - world.heightAt(x - e, z)) / (2 * e), sz = (world.heightAt(x, z + e) - world.heightAt(x, z - e)) / (2 * e);
    _n.set(-sx + T.tilt[1], 1, -sz - T.tilt[0]).normalize();
    _q.setFromUnitVectors(UP, _n).multiply(_q2.setFromAxisAngle(UP, T.yaw));
    const f = T.r / (T.run.big ? 0.86 : 0.5) * shrink;
    let y = h + T.up - T.sink + (T.kind === 'b' && T.on ? T.on : 0);
    if (T.stand) { _q.multiply(_q2.setFromEuler(_e.set(Math.PI / 2 - 0.2, 0, 0))); y = h + T.r - T.sink; _p.set(0, -T.w / 2, 0).applyQuaternion(_q); return _m.compose(_p.set(x + _p.x, y + _p.y, z + _p.z), _q, _s.setScalar(f)); }
    return _m.compose(_p.set(x, y + (1 - shrink) * T.w * 0.4, z), _q, _s.setScalar(f));
  }
  const colour = (T) => _c.setRGB(T.tone * (1.02 + 0.1 * T.warm), T.tone, T.tone * (1.02 - 0.08 * T.warm));

  const fine = [];                                       // the pools of Blender's: { kind test, im, room, ids }
  let lx = 1e9, lz = 1e9;
  function* build(group, M, { shadows, phone }) {
    for (const R of runs) {
      const { part, geo } = M[R.big ? 'bigfar' : 'tyrefar'][0], im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies coloured'), R.ids.length);
      for (let k = 0; k < R.ids.length; k++) { const T = list[R.ids[k]]; im.setMatrixAt(k, pose(T, 0.94)); im.setColorAt(k, T.kind === 'c' ? _c.setRGB(4.2, 3.9, 3.3) : colour(T)); if (jobs.late()) yield; }
      im.computeBoundingSphere(); im.boundingSphere.radius += 2.5;
      im.castShadow = shadows; im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = 'tapa tyres';
      im.userData.within = phone ? 130 : 280; im.userData.ahead = true; im.userData.shadowStill = 'now';      // (shoved by a car: its shadow with it, src/shadowcache.js)
      R.im = im; group.add(im); R.W.anyDirty = false;
      yield;
    }
    const pool = (name, test, room, reach) => {
      const { part, geo } = M[name][0], im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies coloured'), room);
      im.setColorAt(0, _c.setRGB(1, 1, 1));
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor.setUsage(THREE.DynamicDrawUsage);
      im.count = 0; im.visible = false; im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = `tapa tyres near ${name}`;
      im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1); im.userData.shadowStill = true; im.userData.ahead = true;
      haze.inAside(im, false); group.add(im);
      fine.push({ im, room, reach, ids: [], all: list.map((T, k) => k).filter((k) => test(list[k])) });
    };
    pool(phone ? 'tyrelow' : 'tyre', (T) => T.kind !== 'b' && T.kind !== 'c', phone ? 26 : 90, phone ? 22 : 38);
    pool('big', (T) => T.kind === 'b', phone ? 2 : 4, phone ? 40 : 70);
    pool('tyrecream', (T) => T.kind === 'c', 1, 60);
    for (const p of ['tyre', 'tyrelow', 'big', 'tyrecream', 'tyrefar', 'bigfar']) if (M[p]) cardOnlyAttrs(M[p][0].geo, ['position', 'normal', 'color', 'uv']);
    lx = 1e9;
  }
  const near = (a, b) => (list[a].x - lx) * (list[a].x - lx) + (list[a].z - lz) * (list[a].z - lz) - (list[b].x - lx) * (list[b].x - lx) - (list[b].z - lz) * (list[b].z - lz);
  function refill() {
    for (const F of fine) {
      for (const k of F.ids) list[k].fine = -1;
      F.ids.length = 0;
      for (let j = 0; j < F.all.length; j++) { const T = list[F.all[j]], dx = T.x - lx, dz = T.z - lz; if (dx * dx + dz * dz < F.reach * F.reach) F.ids.push(F.all[j]); }
      if (F.ids.length > F.room) { F.ids.sort(near); F.ids.length = F.room; }
      const im = F.im, n = F.ids.length;
      let y = 0;
      for (let j = 0; j < n; j++) { const T = list[F.ids[j]]; T.fine = j; im.setMatrixAt(j, pose(T, 1)); im.setColorAt(j, T.kind === 'c' ? _c.setRGB(1, 1, 1) : colour(T)); y = _m.elements[13]; }
      im.count = n; im.visible = n > 0;
      if (n) { im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; im.boundingSphere.center.set(lx, y, lz); im.boundingSphere.radius = F.reach + 4; }
    }
  }
  function update(car) {
    if (!fine.length) return;
    const dx = car.x - lx, dz = car.z - lz;
    if (dx * dx + dz * dz > 25) { lx = car.x; lz = car.z; refill(); }
    for (let r = 0; r < runs.length; r++) {
      const R = runs[r], W = R.W;
      if (!W.anyDirty) continue;
      W.anyDirty = false;
      for (let k = 0; k < W.n; k++) {
        if (!W.dirty[k]) continue;
        W.dirty[k] = 0;
        const T = list[R.ids[k]];
        R.im.setMatrixAt(k, pose(T, 0.94));
        if (T.fine >= 0) { const F = R.big ? fine[1] : T.kind === 'c' ? fine[2] : fine[0]; F.im.setMatrixAt(T.fine, pose(T, 1)); F.im.instanceMatrix.needsUpdate = true; }
      }
      R.im.instanceMatrix.needsUpdate = true;
    }
  }
  return { list, runs, build, update };
}
