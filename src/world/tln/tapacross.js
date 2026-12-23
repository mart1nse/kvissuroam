// Tapa's autocross track (a Tallinn page with ?fin=1, src/city.js TAPA; Martin 23 Dec 2026: "recreate the 2023 autokross
// tapa etapp track, its layout, the look and feel of the whole track with all the details ... and modeled in blender ... do
// not add people"). The ground itself (its real heights, the clay, the banks, what a wheel is on) is in the map's squares
// (tools/tapa/cross/); here is what stands on it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import TX from '../../race/tapacross.json';

const P = TX.pts, N = P.length;
export const CENTRE = [13350, 3450];
const NEAR = 700;                                     // m from the middle: built as the car comes this near (the track is 0.5 km across)

// ---- where a point is by the course: its nearest middle point, how far to the left of it and how far past the nearer
// border (m, <= 0 inside); -1 where the course is over 16 m off
const CELL = 8, grid = new Map(), key = (c, r) => c * 100003 + r;
export const NX = new Float32Array(N), NZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
for (let i = 0; i < N; i++) {
  const p = P[(i + N - 1) % N], q = P[(i + 1) % N], l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) || 1;
  NX[i] = (q[1] - p[1]) / l; NZ[i] = -(q[0] - p[0]) / l;                // (to the left)
  WL[i] = Math.sqrt((TX.L[i][0] - P[i][0]) ** 2 + (TX.L[i][1] - P[i][1]) ** 2);
  WR[i] = Math.sqrt((TX.R[i][0] - P[i][0]) ** 2 + (TX.R[i][1] - P[i][1]) ** 2);
  const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
  for (let dc = -2; dc <= 2; dc++) for (let dr = -2; dr <= 2; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
}
const near = { i: -1, off: 0, out: 0 };
export function find(x, z) {
  near.i = -1;
  const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
  if (!a) return near;
  let best = Infinity, bi = -1;
  for (let j = 0; j < a.length; j++) { const i = a[j], dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
  const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
  near.i = bi; near.off = off; near.out = off >= 0 ? off - WL[bi] : -off - WR[bi];
  return near;
}

// before the map squares load (main.js): no tree or bush of the map's on the course or its start straight
export function tapaWorld(world) {
  const C = TX.corridor.pts;
  world.addClearing({ bushes: true, test: (x, z) => {
    if (x < 13100 || x > 13600 || z < 3230 || z > 3690) return false;
    const w = find(x, z);
    if (w.i >= 0 && w.out < 2) return true;
    for (let k = 0; k < C.length; k++) if ((x - C[k][0]) ** 2 + (z - C[k][1]) ** 2 < 144) return true;
    return false;
  } });
}

export function createTapaCross(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  group.name = 'tapa autocross';
  scene.add(group);
  let built = false, done = false;
  function* build() {
    yield;
    done = true;
  }
  return {
    group,
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.abs(car.x - CENTRE[0]) > NEAR || Math.abs(car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(P[0][0], P[0][1]) || !world.ready(P[840][0], P[840][1])) return;
      built = true;
      jobs.add(build, 'tapa autocross');
    },
  };
}
