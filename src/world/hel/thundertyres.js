// Helsinki Thunder's 24 rows of tyres before the concrete, and its road cones (Martin, 26 Dec 2026: "review where the barriers have non concrete parts like tires
// etc, and have them be soft and bouncy and move etc"). Until then a row was a hard box 0.74 m deep with tyres painted on, so to speak. Now each of its 1,280 stacks
// is a body a car shoves (src/cars/tyrewall.js): it gives a hand's breadth to the wall behind, is squeezed there, springs the car off again and is drawn back towards its place by
// the belt, and a hard hit throws tyres off its top. Its 0.6 m of the yellow and black belt goes with it.
//
// Drawn as copies, a stretch of a row at a time: Blender's stacks near the car, a plain column past that (tools/hel/thunder/blender/things.py: stack, stackfar), the
// plain one's shadow for both. Only what moved is written again. The rows stand in the world from the start (thunderWorld), drawn or not.
import { haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import * as THREE from 'three';
import { addTyreWall, flying, mendTyreWalls, tickTyreWalls } from '../../cars/tyrewall.js';
import { createCones } from '../../race/dragcones.js';
import { bakedCopies, bakeMat } from '../tln/bake.js';
import { CONES, ESCAPE, ROW_IN, STACK, edgeAt, tyreStacks } from './thunderplan.js';

const RUN = 52, HIGH = 5, LOOSE = 24;                    // stacks a stretch at most; tyres in the model; loose tyres that are drawn
const NEAR = 26, REACH = 320;                            // m: the fine form, the plain one (a phone's half)
const _m = new THREE.Matrix4(), _r = new THREE.Matrix4(), _v = new THREE.Vector3();

// their bodies, as the world is made
export function thunderRows(world) {
  const rows = tyreStacks();
  // (low: the streets that go over the course are not in them)
  for (const row of rows) row.W = addTyreWall(world, row.map((T) => ({ x: T.x, z: T.z, bx: T.bx, bz: T.bz, room: T.room, tyres: T.tyres, low: 1 })), STACK);
  world.thunderRows = rows;
}

export function createThunderTyres(world, { shadows, phone }) {
  const rows = world.thunderRows, runs = [];
  let loose = null, cones = null, drawn = 0, clock = 0, thump = -1, bounce = -1;

  // a stack as it stands now: shoved, leaning, flat where it is squeezed (its back stays at the wall), as many tyres over the ground as it has left
  function pose(T, W, i) {
    const lx = W.lx[i], lz = W.lz[i], la = Math.sqrt(lx * lx + lz * lz), q = W.sq[i], back = STACK.r * (1 - q);
    _m.makeRotationY(T.yaw).scale(_v.set(T.k, 1, q));
    if (la > 1e-4) _m.premultiply(_r.makeRotationAxis(_v.set(lz / la, 0, -lx / la), la));
    return _m.setPosition(T.x + W.dx[i] + T.bx * back, T.y - (HIGH - W.tyres[i]) * STACK.h, T.z + W.dz[i] + T.bz * back);
  }
  function* build(group, M, h) {
    const f = phone ? 0.5 : 1;
    for (const row of rows) {
      for (const T of row) T.y = h(T.x, T.z) - 0.02;
      for (let from = 0; from < row.length; from += RUN) {
        const n = Math.min(RUN, row.length - from), R = { row, from, n, slot: new Int32Array(n), kind: new Uint8Array(n), im: [[], []] }, lists = [[], []];
        // (two yellow, two black: a bay's belt)
        for (let k = 0; k < n; k++) { const T = row[from + k], b = (from + k) & 2 ? 1 : 0; R.kind[k] = b; R.slot[k] = lists[b].length; lists[b].push([T.x, T.y, T.z, T.yaw, undefined, [T.k, 1, 1]]); }
        const ball = new THREE.Sphere(), all = [];
        for (const b of [0, 1]) {
          if (!lists[b].length) continue;
          const far = bakedCopies(M[b ? 'stackbfar' : 'stackyfar'], lists[b], { shadows, within: REACH * f, beyond: NEAR * f, name: 'thunder tyres far' });
          for (const m of far) { m.userData.casts = true; m.userData.shadowStill = 'now'; }
          R.im[b].push(...far, ...bakedCopies(M[b ? 'stackb' : 'stacky'], lists[b], { within: NEAR * f, name: 'thunder tyres' }));
          all.push(...R.im[b]);
        }
        ball.copy(all[0].boundingSphere);
        for (const m of all) ball.union(m.boundingSphere);
        ball.radius += STACK.most;
        for (const m of all) { m.boundingSphere = ball; group.add(m); }
        runs.push(R);
        if (jobs.late()) yield;
      }
    }
    yield;
    loose = bakedCopies(M.onetyre, Array.from({ length: LOOSE }, () => [0, 0, 0, 0]), { shadows, name: 'thunder loose tyres' })[0];
    loose.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    loose.count = 0; loose.visible = false; loose.boundingSphere = new THREE.Sphere(new THREE.Vector3(1320, 5, 8260), 900);
    haze.inAside(loose, false); group.add(loose);
    // ---- the cones: a car sends them off (dragcones.js)
    const spots = [...CONES.map(([side, st, inn]) => [...edgeAt(side, st, -inn).slice(0, 2), st]), ...ESCAPE.cones.map(([x, z]) => [x, z, x])];
    const mid = [0, 1].map((a) => spots.reduce((s, p) => s + p[a], 0) / spots.length), far = Math.max(...spots.map((p) => Math.hypot(p[0] - mid[0], p[1] - mid[1])));
    cones = createCones({ group, spots, groundY: (x, z) => world.heightAt(x, z), mid, near: far + 80, own: { forms: M.cone.map(({ part, geo }) => [geo, bakeMat(part, ' copies')]), hx: 0.2, hz: 0.2, h: 0.6, mass: 2, free: true } });
    for (const m of cones.meshes) { m.name = 'thunder cones'; m.userData.within = far + 90 * f; haze.inAside(m, false); }
  }

  function moved(R) {
    const W = R.row.W;
    let any = 0;
    for (let k = 0; k < R.n; k++) {
      const i = R.from + k;
      if (!W.dirty[i]) continue;
      W.dirty[i] = 0;
      pose(R.row[i], W, i);
      const l = R.im[R.kind[k]];
      for (let j = 0; j < l.length; j++) l[j].setMatrixAt(R.slot[k], _m);
      any |= 1 << R.kind[k];
    }
    for (let b = 0; b < 2; b++) if (any & (1 << b)) for (let j = 0; j < R.im[b].length; j++) R.im[b][j].instanceMatrix.needsUpdate = true;
  }
  function looseOnes() {
    const n = Math.min(LOOSE, flying.length);
    if (!n && !drawn) return;
    for (let k = 0; k < n; k++) {
      const T = flying[k];
      _m.makeRotationY(T.yaw).premultiply(_r.makeRotationAxis(_v.set(T.ax, 0, T.az), T.ang)).setPosition(T.x, T.y, T.z);
      loose.setMatrixAt(k, _m);
    }
    loose.count = n; loose.visible = n > 0; drawn = n;
    loose.instanceMatrix.needsUpdate = true;
  }

  return {
    build,
    info: () => ({ runs: runs.length, stacks: rows.reduce((s, r) => s + r.length, 0), loose: drawn, cones: cones?.knocked ?? 0 }),
    // every frame after the car has moved: what slides, flies and springs back, and its sound (car: whichever is met here, own: ours)
    tick(car, dt, sound, own, others) {
      clock += dt;
      const r = tickTyreWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      if (!loose) return;
      for (let k = 0; k < runs.length; k++) if (runs[k].row.W.anyDirty) moved(runs[k]);
      for (let k = 0; k < rows.length; k++) rows[k].W.anyDirty = false;
      looseOnes();
      cones?.update(car, dt, others);
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - thump > 0.15) { thump = clock; sound.rubber('thump', Math.min(1.3, 0.2 + hit / 9)); }
      if ((r.landed > 2.2 || r.kicked) && clock - bounce > 0.08) { bounce = clock; sound.rubber('bounce', Math.min(1, Math.max(r.landed / 9, r.kicked / 25))); }
    },
    mend() { mendTyreWalls(world); cones?.reset(); },
  };
}
