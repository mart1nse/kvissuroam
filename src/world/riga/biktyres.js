// The Biķernieki circuit's free stacks of tyres (Martin, 27 Dec 2026: "make tyre stacks bounce around, but make them fairly heavy"). Until then each
// line of them was a hard box with tyres drawn on it. Now every stack that no belt holds is a body (src/cars/tyrewall.js, `free`): a car sends it
// off, it hops, rocks, comes back off the fence behind and off the next one, and a hard hit throws its tyres about. They weigh STACK.mass each, some
// three times what five bare tyres do (sand and water in them), so they cost a car its speed. The rows under a belt stand as before.
//
// Which stand where is the plan's (bikernieki-plan.json: runs and things whose name FREE knows; tools/riga/bikernieki/plan.py gives them no box).
// Drawn as copies, a stretch of a row at a time: Blender's three stacks near the car, one plain column past that, whose shadow is both's. Only what
// moved is written again; nothing runs while all of them stand.
import * as THREE from 'three';
import { addTyreWall, flying, mendTyreWalls, pickUpTyres, roomTo, tickTyreWalls } from '../../cars/tyrewall.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { bakedCopies, bakeMat } from '../tln/bake.js';
import { LIT, tyreOne } from '../tln/tyrewear.js';
import { baysOf } from './bikbays.js';
import { outlines } from './bikpacks.js';
import { find, RX, RZ } from './biktrack.js';
import { BOUNCE, STACK } from './bikstack.js';
import { RX_RISE, risingRows, rxWay, rxLook, sunk } from './bikrxrise.js';
import PLAN, { SETS } from './bikplan.js';

export const FREE = /^tyre(stack|red|block|row|short)\d*$/;
const RUN = 52, NEAR = 26, REACH = 420;                  // stacks a stretch at most; m: the fine form, the plain one
// a model's plain form, how many tyres, how high each, rusty red ones
const KIND = {
  tyrestack1: ['tyrestackfar', 5, 0.205, 0], tyrestack2: ['tyrestackfar', 5, 0.21, 0], tyrestack3: ['tyrestackfar', 4, 0.215, 0], tyrered1: ['tyreredfar', 3, 0.205, 1],
  tyreshort1: ['tyreshort1far', 3, 0.198, 0], tyreshort2: ['', 2, 0.198, 0], tyreshort3: ['', 2, 0.198, 1],
};
const rnd = (i, k) => { const n = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return n - Math.floor(n); };
const _m = new THREE.Matrix4(), _r = new THREE.Matrix4(), _v = new THREE.Vector3(), BLACK = new THREE.Color(1, 1, 1), RED = new THREE.Color(1.75, 1.1, 0.9);

// every free stack, a list a row: { x, z, bx, bz (away from the track), yaw, kind, tone, y (its foot, once built), g (the ground there) }
function lay() {
  const rows = [], loose = new Map();
  let no = 0;
  const put = (row, x, z, yaw, bx, bz, kind) => { no++; row.push({ x, z, bx, bz, yaw, kind: kind || `tyrestack${1 + Math.floor(rnd(no, 2) * 3)}`, tone: 0.88 + 0.2 * rnd(no, 1), y: 0, g: NaN }); };
  // a bay's stacks: [how far along it, how far back], m
  const ROW = Array.from({ length: 8 }, (_, k) => [(k - 3.5) * 0.65, 0.34]), BLOCK = Array.from({ length: 8 }, (_, k) => [((k >> 1) - 1.5) * 0.63, 0.31 + (k & 1) * 0.63]);
  const bay = (row, name, x, z, yaw, k) => {
    const c = Math.cos(yaw), s = Math.sin(yaw);
    for (const [u, v] of name.startsWith('tyrerow') ? ROW : name.startsWith('tyreblock') ? BLOCK : [[0, 0]]) put(row, x + u * k * c + v * s, z - u * k * s + v * c, yaw, s, c, /red|short/.test(name) ? name.replace(/d$/, 'd1') : '');
  };
  for (const run of PLAN.runs) {
    if (!FREE.test(run[0])) continue;
    const row = [];
    for (const [x, z, yaw, , k] of baysOf(run, run[0] === 'tyrerow' ? 5.2 : run[0] === 'tyreblock' ? 2.4 : 0.64)) bay(row, run[0], x, z, yaw, k);
    rows.push(row);
  }
  // (what stands by itself: together with what stands near it)
  for (const [name, x, z, yaw] of PLAN.things) {
    if (!FREE.test(name)) continue;
    const key = `${Math.floor(x / 40)} ${Math.floor(z / 40)}`;
    let row = loose.get(key);
    if (!row) { loose.set(key, (row = [])); rows.push(row); }
    const from = row.length;
    bay(row, name, x, z, yaw, 1);
    const f = find(x, z), side = f.q > 0 ? 1 : -1;
    if (f.i >= 0) for (let k = from; k < row.length; k++) { row[k].bx = RX[f.i] * side; row[k].bz = RZ[f.i] * side; }
  }
  // (those that come up out of the circuit's road for whoever drives the rallycross track: bikrxrise.js)
  for (const at of risingRows()) {
    const row = [];
    for (const { x, z, bx, bz } of at) put(row, x, z, Math.atan2(bx, bz), bx, bz);
    row.rise = true;
    rows.push(row);
  }
  return rows.filter((row) => row.length);
}

// their bodies, as the world is made: each may go back as far as what stands behind it lets it
export function bikStacks(world) {
  const rows = lay(), firm = [...PLAN.solids, ...SETS.norx, ...outlines(world)];
  for (const row of rows) {
    const boxes = firm.filter(([x, z, , hx, hz]) => row.some((T) => (T.x - x) ** 2 + (T.z - z) ** 2 < (hx + hz + STACK.most + 1) ** 2));
    row.W = addTyreWall(world, row.map((T) => ({ x: T.x, z: T.z, bx: T.bx, bz: T.bz, room: roomTo(boxes, T.x, T.z, T.bx, T.bz, STACK.r, STACK.most), tyres: KIND[T.kind][1] })), { ...STACK, free: { ...BOUNCE, boxes, most: 36 } });
    row.W.off = !!row.rise;
  }
  world.bikStacks = rows;
}

export function createBikTyres(world, { shadows = true, phone = false } = {}) {
  const rows = world.bikStacks, runs = [], risen = [], LOOSE = phone ? 18 : 36, near = NEAR * (phone ? 0.55 : 1);
  if (phone) for (const row of rows) row.W.LOOSE = LOOSE;
  let loose = null, drawn = 0, clock = 0, thump = -1, bounce = -1;

  // a stack as it stands now: gone somewhere, up in the air, turned, leaning on its foot's edge, pressed flat; what it has lost is under the ground
  function pose(row, i) {
    const T = row[i], W = row.W;
    const lx = W.lx[i], lz = W.lz[i], la = Math.sqrt(lx * lx + lz * lz), dx = W.dx[i], dz = W.dz[i], q = W.sq[i];
    let y = T.y + W.hy[i] - (W.tyres0[i] - W.tyres[i]) * KIND[T.kind][2];
    if (dx !== 0 || dz !== 0) { if (T.g !== T.g) T.g = world.heightAt(T.x, T.z); y += world.heightAt(T.x + dx, T.z + dz) - T.g; }
    if (row.rise) y -= sunk();
    _m.makeRotationY(T.yaw + W.ya[i]);
    if (q < 1) _m.scale(_v.set(2 - q, 1, q));
    if (la > 1e-4) { _m.premultiply(_r.makeRotationAxis(_v.set(lz / la, 0, -lx / la), la)); y += Math.sin(la) * STACK.r * 0.85; }
    return _m.setPosition(T.x + dx, y, T.z + dz);
  }
  function* build(group, M, h) {
    for (const row of rows) for (let from = 0; from < row.length; from += RUN) {
      const n = Math.min(RUN, row.length - from), R = { row, from, n, at: Array.from({ length: n }, () => []), ball: null }, lists = new Map();
      for (let k = 0; k < n; k++) {
        const T = row[from + k], g = h(T.x, T.z), low = Math.min(g, h(T.x - 0.25, T.z), h(T.x + 0.25, T.z), h(T.x, T.z - 0.25), h(T.x, T.z + 0.25));
        T.y = Math.max(low, g - 0.12) - 0.02;
        const e = [T.x, T.y, T.z, T.yaw, new THREE.Color(T.tone, T.tone * 0.995, T.tone * 0.98)];
        for (const name of [T.kind, KIND[T.kind][0]]) { if (!name) continue; let l = lists.get(name); if (!l) lists.set(name, (l = [])); l.push([k, e]); }
      }
      for (const [name, l] of lists) {
        if (!M[name]) { console.warn(`bikernieki: no model ${name}`); continue; }
        const far = name.endsWith('far'), only = !KIND[name]?.[0] && !far;
        for (const m of bakedCopies(M[name], l.map((p) => p[1]), { shadows: shadows && (far || only), within: far ? REACH : only ? 120 : near, beyond: far ? near : 0, name: `bikernieki ${name}` })) {
          if (R.ball) R.ball.union(m.boundingSphere); else R.ball = m.boundingSphere.clone();
          if (far) m.userData.casts = true;
          if (far || only) m.userData.shadowStill = 'now';
          l.forEach(([k], j) => R.at[k].push(m, j));
          (R.all ||= []).push(m);
        }
      }
      if (!R.ball) continue;
      R.ball.radius += 1;
      for (const m of R.all) { m.boundingSphere = R.ball; group.add(m); }
      if (row.rise) { for (const m of R.all) { m.userData.copies = m.count; m.count = 0; } risen.push(R); }
      runs.push(R);
      if (jobs.late()) yield;
    }
    // a tyre by itself: the lap's other cities' own shape, black
    const one = new THREE.BufferGeometry(), base = tyreOne(), c = base.attributes.color.array;
    one.setAttribute('position', base.attributes.position.clone());
    one.setAttribute('normal', base.attributes.normal.clone());
    one.setAttribute('color', new THREE.BufferAttribute(Float32Array.from(c, (v) => (v / LIT) * 1.05 + 0.004), 3));
    one.setIndex(base.index.clone());
    loose = new THREE.InstancedMesh(one, bakeMat('paint', ' copies coloured'), LOOSE);
    loose.setColorAt(0, BLACK);
    loose.name = 'bikernieki loose tyres';
    loose.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    loose.count = 0; loose.visible = false; loose.castShadow = shadows; loose.receiveShadow = true; loose.matrixAutoUpdate = false;
    loose.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
    haze.inAside(loose, false); group.add(loose);
  }

  function moved(R) {
    const W = R.row.W;
    for (let k = 0; k < R.n; k++) {
      const i = R.from + k;
      if (!W.dirty[i]) continue;
      W.dirty[i] = 0;
      pose(R.row, i);
      const l = R.at[k];
      for (let j = 0; j < l.length; j += 2) { l[j].setMatrixAt(l[j + 1], _m); l[j].instanceMatrix.needsUpdate = true; }
      // (one that went further than the piece's bounds takes them along)
      const x = _m.elements[12] - R.ball.center.x, z = _m.elements[14] - R.ball.center.z, d = Math.sqrt(x * x + z * z) + 1;
      if (d > R.ball.radius) R.ball.radius = d;
    }
  }
  function looseOnes(car) {
    const n = Math.min(LOOSE, flying.length);
    if (!n && !drawn) return;
    let tinted = false;
    for (let k = 0; k < n; k++) {
      const T = flying[k];
      if (T.drawn !== k) { T.drawn = k; tinted = true; loose.setColorAt(k, KIND[rowOf(T.wall)?.[T.stack]?.kind]?.[3] ? RED : BLACK); }
      _m.makeRotationY(T.yaw).premultiply(_r.makeRotationAxis(_v.set(T.ax, 0, T.az), T.ang)).setPosition(T.x, T.y, T.z);
      loose.setMatrixAt(k, _m);
    }
    loose.count = n; loose.visible = n > 0; drawn = n;
    loose.boundingSphere.center.set(car.x, car.y || 0, car.z); loose.boundingSphere.radius = 200;
    loose.instanceMatrix.needsUpdate = true;
    if (tinted) loose.instanceColor.needsUpdate = true;
  }
  // the rows of the rallycross's way: whole as they come up, there while the car is on it
  let up = 0;
  function rising() {
    if (RX_RISE.up === up) return;
    const from = up;
    up = RX_RISE.up;
    for (const R of risen) {
      const W = R.row.W;
      if (from === 0) mendTyreWalls(world, W);
      // (down again: the tyres knocked off them go too, or they lie on the circuit's straight for good)
      if (up === 0) pickUpTyres((T) => T.wall === W);
      W.off = up < 0.5;
      W.dirty.fill(1); W.anyDirty = true;
      for (const m of R.all) m.count = up > 0 ? m.userData.copies : 0;
    }
  }
  let shut = false;         // (another car is watched: the rows are a picture, met by nobody)
  const rowOf = (W) => { for (let k = 0; k < rows.length; k++) if (rows[k].W === W) return rows[k]; return null; };

  return {
    build,
    info: () => ({ rows: rows.length, stacks: rows.reduce((s, r) => s + r.length, 0), loose: drawn }),
    // every frame after the car has moved: what slides, hops and flies, and its sound (car: whichever is met here, own: ours; drift: it is on a drift run, or round its loop)
    tick(car, dt, sound, own, drift = false) {
      clock += dt;
      const r = tickTyreWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      if (!loose) return;
      rxWay(car.x, car.z, car.yaw, dt, drift);
      rising();
      if (shut) { shut = false; for (const R of risen) R.row.W.off = up < 0.5; }
      for (let k = 0; k < runs.length; k++) if (runs[k].row.W.anyDirty) moved(runs[k]);
      for (let k = 0; k < rows.length; k++) rows[k].W.anyDirty = false;
      looseOnes(car);
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - thump > 0.15) { thump = clock; sound.rubber('thump', Math.min(1.4, 0.3 + hit / 8)); }
      if ((r.landed > 1.6 || r.kicked) && clock - bounce > 0.08) { bounce = clock; sound.rubber('bounce', Math.min(1, Math.max(r.landed / 8, r.kicked / 25))); }
    },
    // while another car is watched (at: main.js's seenTrack): the rows of its way up or down, none of them solid, as our own car may stand parked where they come up
    look(at, dt) {
      if (!loose) return;
      rxLook(at, dt);
      rising();
      shut = true;
      for (let k = 0; k < risen.length; k++) { const W = risen[k].row.W; W.off = true; if (W.anyDirty) { moved(risen[k]); W.anyDirty = false; } }
    },
    mend() { mendTyreWalls(world); },
    mendOne(W) { mendTyreWalls(world, W); },
  };
}
