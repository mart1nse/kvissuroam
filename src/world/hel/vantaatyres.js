// The tyre walls of Vantaa's kart track: black kart and car tyres four or five high, some 1.3 km of them round the track and between
// its legs, each where the air photo of 2026 has it (vantaathings.json `walls`, tools/hel/vantaa/things.py).
//
// A stack is a small body a car shoves (src/cars/tyrewall.js): bolted to the next and full of sand, so it gives a hand's breadth or
// two and holds, and a hard hit throws its top tyre off. Drawn as copies in stretches of 25 m: a plain column from afar, Blender's simple
// stack from 60 m on (their places are one list for both), and over the ones right by the car its fine one (tools/hel/vantaa/blender/
// things.py). A stack of four is one of five that stands a tyre deep in the ground, and so is one that lost its top.
// Round the marshals' huts and the lamp posts the stacks stand in rings; behind the pavers on the outside of bends lorry tyres lie flat,
// a single row and one two high behind it, and those go a couple of metres.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { addTyreWall, flying, mendTyreWalls, tickTyreWalls } from '../../cars/tyrewall.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { bakeMat } from '../tln/bake.js';
import { cardOnlyAttrs } from '../cardonly.js';
import { border, find } from './vantaatrack.js';
import THINGS from './vantaathings.json';

const GAP = 0.62, HIGH = 5, TYRE = 0.2, RUN = 40;       // m from stack to stack; tyres in the model; a tyre's height; stacks a stretch
const BODY = { r: 0.31, h: TYRE, mass: 260, bounce: 0.12, slide: 9, most: 0.45, hold: 4, give: 0.24, rock: 0.6, fly: 7, pop: 9 };
const LORRY = { r: 0.5, h: 0.28, mass: 85, bounce: 0.12, slide: 9, most: 2.2, side: 0.4, rock: 0.45, take: 0.7 };
const LOOSE = 24;                                        // tyres in the air or lying about that are drawn

const rndOf = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

// round a hut or a post: the ring's points, its stacks four high
function ring([cx, cz, r, a0 = 0, a1 = Math.PI * 2]) {
  const n = Math.max(6, Math.round(r * (a1 - a0) / 0.4));
  return { tyres: 4, pts: Array.from({ length: n + 1 }, (_, k) => { const a = a0 + (a1 - a0) * k / n; return [cx + r * Math.cos(a), cz - r * Math.sin(a)]; }) };
}

// every stack: { x, z, bx, bz (the way back from the track), tyres, room, kind (which model: 0 and 1 stacks of kart and car tyres, 2 a lorry tyre, 3 two of them), yaw, tone, warm, run, slot, fine }
function lay() {
  const rnd = rndOf(4711), list = [], walls = [...THINGS.walls, ...THINGS.huts.filter((h) => h.ring).map((h) => ring(h.ring)), ...THINGS.masts.filter((m) => m[2] > 0).map(ring)];
  for (const { tyres, pts } of walls) {
    let left = GAP / 2;
    for (let k = 0; k + 1 < pts.length; k++) {
      const a = pts[k], b = pts[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz);
      if (l < 1e-3) continue;
      const ux = dx / l, uz = dz / l;
      for (; left < l; left += GAP) {
        const x = a[0] + ux * left, z = a[1] + uz * left, w = find(x, z);
        // (across the wall's line, away from the track; by the paddock, where no track is near, either way)
        let bx = -uz, bz = ux;
        if (w.i >= 0) { const s = find(x + bx * 0.5, z + bz * 0.5).out, t = find(x - bx * 0.5, z - bz * 0.5).out; if (t > s) { bx = -bx; bz = -bz; } }
        list.push({ x: x + (rnd() - 0.5) * 0.05, z: z + (rnd() - 0.5) * 0.05, bx, bz, tyres, room: 0.4, kind: rnd() < 0.5 ? 0 : 1, yaw: rnd() * 6.283, tone: 0.8 + rnd() * 0.42, warm: rnd(), run: null, slot: 0, fine: -1, y: 0, follow: null });
      }
      left -= l;
    }
  }
  for (const { lap: [side, from, to, d0] } of THINGS.loose) {
    for (let r = 0; r < 2; r++) for (let m = from + r * 0.55; m <= to; m += 1.12) {
      const [x, z, ox, oz] = border(m + (rnd() - 0.5) * 0.1, side, d0 + 0.5 + r * 1.02 + (rnd() - 0.5) * 0.08);
      list.push({ x, z, bx: ox, bz: oz, tyres: r + 1, room: 1.8, kind: 2 + r, yaw: rnd() * 6.283, tone: 0.85 + rnd() * 0.4, warm: rnd(), run: null, slot: 0, fine: -1, y: 0, follow: null });
    }
  }
  return list;
}

const lorry = (T) => (T.kind < 2 ? 0 : T.kind);
const _m = new THREE.Matrix4(), _r = new THREE.Matrix4(), _v = new THREE.Vector3(), _c = new THREE.Color();

export function vantaaTyres(world, { phone = false, shadows = true } = {}) {
  const list = lay(), runs = [];
  for (let a = 0, from = 0; a <= list.length; a++) {
    const T = list[a], prev = list[a - 1];
    // (a stretch ends with its wall too)
    if (a > from && (a === list.length || a - from >= RUN || (T.x - prev.x) ** 2 + (T.z - prev.z) ** 2 > 1.4 || lorry(T) !== lorry(prev))) { runs.push({ from, n: a - from, lorry: lorry(prev), W: null, plain: null }); from = a; }
  }
  for (const R of runs) {
    const own = list.slice(R.from, R.from + R.n);
    own.forEach((T, k) => { T.run = R; T.slot = k; });
    R.W = addTyreWall(world, own.map((T) => ({ x: T.x, z: T.z, bx: T.bx, bz: T.bz, room: T.room, tyres: T.tyres })), { name: 'vantaa tyres', ...(R.lorry ? LORRY : BODY) });
  }

  // a stack as it stands now: shoved, leaning, as many tyres over the ground as it has left
  function pose(T, k) {
    const W = T.run.W, i = T.slot, lx = W.lx[i], lz = W.lz[i], la = Math.sqrt(lx * lx + lz * lz);
    _m.makeRotationY(T.yaw);
    if (k !== 1) _m.scale(_v.set(k, 1, k));
    if (la > 1e-4) _m.premultiply(_r.makeRotationAxis(_v.set(lz / la, 0, -lx / la), la));
    return _m.setPosition(T.x + W.dx[i], T.y - (T.kind > 1 ? 0.03 + (T.tyres - W.tyres[i]) * LORRY.h : (HIGH - W.tyres[i]) * TYRE) - (k === 1 ? 0 : 0.015), T.z + W.dz[i]);
  }
  const colour = (T) => _c.setRGB(T.tone * (1 + 0.1 * T.warm), T.tone, T.tone * (1 - 0.06 * T.warm));

  const byKind = [];
  let near = null, loose = null, lx = 1e9, lz = 1e9;
  const D2 = new Float32Array(list.length), WITHIN = phone ? 26 : 60;
  function* build(group, M) {
    for (let k = 0; k < list.length; k++) { const T = list[k]; T.y = Math.min(world.heightAt(T.x, T.z), world.heightAt(T.x + T.bx * 0.25, T.z + T.bz * 0.25)); if ((k & 63) === 0 && jobs.late()) yield; }
    // (a lorry tyre on another, a little to the side)
    const two = {};
    for (const n of ['lorry', 'lorryfar']) { const { part, geo } = M[n][0]; two[`${n}2`] = { part, geo: mergeGeometries([geo, geo.clone().rotateY(1.3).translate(0.05, LORRY.h, -0.04)]) }; }
    const copiesOf = (name, n, share) => {
      const { part, geo } = M[name] ? M[name][0] : two[name], im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies coloured'), n);
      if (share) { im.instanceMatrix = share.instanceMatrix; im.instanceColor = share.instanceColor; } else im.setColorAt(0, _c.setRGB(1, 1, 1));
      im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = `vantaa tyres ${name}`; im.userData.ahead = true;
      return im;
    };
    for (const R of runs) {
      const im = copiesOf(R.lorry ? (R.lorry === 3 ? 'lorryfar2' : 'lorryfar') : 'stackfar', R.n), far = R.lorry ? null : copiesOf('column', R.n, im);
      for (let k = 0; k < R.n; k++) { const T = list[R.from + k]; im.setMatrixAt(k, pose(T, 0.95)); im.setColorAt(k, colour(T)); }
      im.computeBoundingSphere(); im.boundingSphere.radius += 0.6;
      im.userData.within = R.lorry ? (phone ? 70 : 160) : WITHIN;
      R.plain = im; group.add(im);
      if (far) {
        far.instanceColor = im.instanceColor; far.boundingSphere = im.boundingSphere; far.userData.beyond = WITHIN;
        if (phone) far.userData.within = 260;
        if (shadows) { far.castShadow = true; far.userData.casts = true; far.userData.shadowStill = 'now'; }        // (the plain column casts for both; shoved by a car, its shadow goes with it at once)
        group.add(far);
      } else im.boundingSphere.radius += 2;
      R.W.anyDirty = false;
      if (jobs.late()) yield;
    }
    const pool = (name, room, reach, lo, hi) => {
      const im = copiesOf(name, room);
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor.setUsage(THREE.DynamicDrawUsage);
      im.count = 0; im.visible = false; im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1); im.userData.shadowStill = true;
      haze.inAside(im, false); group.add(im);
      return { im, room, reach, lo, hi, ids: [] };
    };
    const pools = phone ? [pool('stacklow', 18, 13, 0, 1), pool('lorry', 8, 13, 2, 2), pool('lorry2', 8, 13, 3, 3)]
      : [pool('stack', 34, 21, 0, 0), pool('stackb', 34, 21, 1, 1), pool('lorry', 22, 24, 2, 2), pool('lorry2', 22, 24, 3, 3)];
    for (const F of pools) for (let k = F.lo; k <= F.hi; k++) byKind[k] = F;
    yield;
    loose = copiesOf('lorryfar', LOOSE);
    loose.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    for (let k = 0; k < LOOSE; k++) loose.setColorAt(k, _c.setScalar(0.85));
    loose.count = 0; loose.visible = false; loose.frustumCulled = false; loose.castShadow = shadows;
    haze.inAside(loose, false); group.add(loose);
    for (const p of ['stack', 'stackb', 'stacklow', 'stackfar', 'column', 'lorry', 'lorryfar']) cardOnlyAttrs(M[p][0].geo, ['position', 'normal', 'color', 'uv']);
    for (const p of Object.values(two)) cardOnlyAttrs(p.geo, ['position', 'normal', 'color', 'uv']);
    near = pools; lx = 1e9;
  }

  const nearer = (a, b) => D2[a] - D2[b];
  function refill() {
    for (let k = 0; k < list.length; k++) { const T = list[k], dx = T.x - lx, dz = T.z - lz; D2[k] = dx * dx + dz * dz; }
    for (let p = 0; p < near.length; p++) {
      const F = near[p], r2 = F.reach * F.reach;
      for (let j = 0; j < F.ids.length; j++) list[F.ids[j]].fine = -1;
      F.ids.length = 0;
      for (let k = 0; k < list.length; k++) if (D2[k] < r2 && list[k].kind >= F.lo && list[k].kind <= F.hi) F.ids.push(k);
      if (F.ids.length > F.room) { F.ids.sort(nearer); F.ids.length = F.room; }
      const im = F.im, n = F.ids.length;
      let y = 0;
      for (let j = 0; j < n; j++) { const T = list[F.ids[j]]; T.fine = j; im.setMatrixAt(j, pose(T, 1)); im.setColorAt(j, colour(T)); y = T.y; }
      im.count = n; im.visible = n > 0;
      if (n) { im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; im.boundingSphere.center.set(lx, y, lz); im.boundingSphere.radius = F.reach + 2; }
    }
  }
  function moved(R) {
    const W = R.W;
    W.anyDirty = false;
    for (let k = 0; k < W.n; k++) {
      if (!W.dirty[k]) continue;
      W.dirty[k] = 0;
      const T = list[R.from + k];
      R.plain.setMatrixAt(k, pose(T, 0.95));
      if (T.follow) T.follow(W.dx[k], W.dz[k]);        // (a sheet of rubber screwed to it: vantaasides.js)
      if (T.fine >= 0) { const F = byKind[T.kind]; F.im.setMatrixAt(T.fine, pose(T, 1)); F.im.instanceMatrix.needsUpdate = true; }
    }
    R.plain.instanceMatrix.needsUpdate = true;
  }
  let drawn = 0;
  function looseOnes() {
    const n = Math.min(LOOSE, flying.length);
    if (!n && !drawn) return;
    for (let k = 0; k < n; k++) {
      const T = flying[k];
      _m.makeScale(0.62, 0.72, 0.62);
      _m.premultiply(_r.makeRotationY(T.yaw));
      _m.premultiply(_r.makeRotationAxis(_v.set(T.ax, 0, T.az), T.ang));
      // (its middle where the body is: the model stands on its foot)
      _v.set(0, -0.1, 0).applyMatrix4(_r);
      _m.setPosition(T.x + _v.x, T.y + _v.y, T.z + _v.z);
      loose.setMatrixAt(k, _m);
    }
    loose.count = n; loose.visible = n > 0; drawn = n;
    loose.instanceMatrix.needsUpdate = true;
  }

  let clock = 0, thump = -1, bounce = -1;
  return {
    list, runs, build,
    // every frame after the car has moved: the stacks and loose tyres sliding, their sound, the fine ones by the car
    tick(car, dt, sound, own) {
      clock += dt;
      const r = tickTyreWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      if (near !== null) {
        for (let k = 0; k < runs.length; k++) if (runs[k].W.anyDirty) moved(runs[k]);
        looseOnes();
        const dx = car.x - lx, dz = car.z - lz;
        if (dx * dx + dz * dz > 12) { lx = car.x; lz = car.z; refill(); }
      }
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - thump > 0.15) { thump = clock; sound.rubber('thump', Math.min(1.3, 0.2 + hit / 9)); }
      if (r.landed > 2.2 && clock - bounce > 0.07) { bounce = clock; sound.rubber('bounce', Math.min(1, r.landed / 9)); }
      if (r.kicked && clock - bounce > 0.1) { bounce = clock; sound.rubber('bounce', Math.min(0.8, r.kicked / 25)); }
    },
    mend() { mendTyreWalls(world); },
  };
}
