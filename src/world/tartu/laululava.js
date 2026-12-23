// Tartu's song festival grounds from Blender (tools/tartu/blender/laululava.py), on a page with TOOME_PREVIEW (?city=tartu&fin=1):
// the arch on its two towers, open under it, the singers' steps, the ring bridge on its columns, the benches, the control house
// and the fire (Martin, 23 Dec 2026: "revamp it. It is hollow under the laulukaar"). The map had the arch as one closed house.
// Here: the models set down, what a car drives on and what it meets. The numbers are the recipe's own (laululavaplan.json), in
// the arch's frame: u away from the benches, v to the right as seen from them.
// - What is driven on are slabs (`world.addSlab`), so there is a way under each of them as well: the steps as a ramp under their
//   noses up to the terrace, the bridge, the benches (over their seats, down into the ways between them), the arch itself as a
//   roof to come down on.
// - Walls, parapets and railings are ledges with a top, and a foot where there is a way under them; the bridge's columns and the
//   arch's legs are piers.
import * as THREE from 'three';
import { TOOME_PREVIEW } from '../../city.js';
import PLAN from './laululavaplan.json';
import { still, haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { askBake, bakedMesh, bakedModels } from '../tln/bake.js';
import { setHouseColours } from '../streetkit.js';

const FILE = 'tartu/bake/laululava', { o: O, u: U, v: V, y0: Y0, steps: S, seats: B } = PLAN, YAW = Math.atan2(-U[1], U[0]), DEG = 180 / Math.PI;
const X = (u, v) => O[0] + U[0] * u + V[0] * v, Z = (u, v) => O[1] + U[1] * u + V[1] * v;
const uOf = (x, z) => (x - O[0]) * U[0] + (z - O[1]) * U[1], vOf = (x, z) => (x - O[0]) * V[0] + (z - O[1]) * V[1];

// a line given by points [x...], [y...], read at x (level past its ends)
function line(X, Y, x) {
  if (x <= X[0]) return Y[0];
  for (let i = 1; i < X.length; i++) if (x < X[i]) return Y[i - 1] + ((Y[i] - Y[i - 1]) * (x - X[i - 1])) / (X[i] - X[i - 1]);
  return Y[Y.length - 1];
}
// the same a degree at a time, for what is asked every step: { at0, T }
const degrees = (X, Y) => ({ at0: X[0], T: Float32Array.from({ length: Math.round(X[X.length - 1] - X[0]) + 1 }, (_, i) => line(X, Y, X[0] + i)) });
function read(D, t) {
  const k = Math.max(0, Math.min(D.T.length - 1.001, t - D.at0)), i = k | 0;
  return D.T[i] + (D.T[i + 1] - D.T[i]) * (k - i);
}
const TEN = Array.from({ length: 19 }, (_, i) => i * 10);
const EDGE = degrees(TEN, PLAN.edge), EDGEY = degrees(TEN, PLAN.edgey), PODIUM = degrees(S.podium[0], S.podium[1]);
const ARMS = PLAN.arms.map((a) => ({ s: a.s, t0: a.t0, inn: degrees(...a.inn), out: degrees(...a.out), y: degrees(...a.y) }));
const SIDE_U = S.side.map((p) => p[0]), SIDE_V = S.side.map((p) => p[1]);

// the arch's roof, its rim with it
const C = new Float64Array(15);
for (const [i, j, c] of PLAN.roof) C[(j / 2) * 5 + i] = c;
function shellY(u, v) {
  const r = Math.sqrt(u * u + v * v);
  if (r > 28.1) return -Infinity;
  const a = Math.abs(Math.atan2(v, u)) * DEG, e = read(EDGE, a);
  if (r > e) return -Infinity;
  if (r > e - PLAN.rim) return read(EDGEY, a) - 0.15;
  const w = v * v;
  let y = 0, p = 1;
  for (let j = 0; j < 15; j += 5, p *= w) y += p * (C[j] + u * (C[j + 1] + u * (C[j + 2] + u * (C[j + 3] + u * C[j + 4]))));
  return y;
}

// the singers' steps, the terrace behind them out to the bridge, and the stand under the arch
const [SR, SY, SN] = S.stand, HALF = Float32Array.from(S.half), FRONT = S.r0 + S.run * 8, TOP = S.r0 + S.run * (S.y.length - 1), RISE = S.y[1] - S.y[0];
function stepsY(u, v) {
  const q = Math.abs(v), a = u - S.c, r = Math.sqrt(a * a + v * v);
  if (r < S.r0 - 0.9) return -Infinity;
  const n = Math.sqrt(u * u + v * v);
  if (r >= SR && r < SR + S.run * SN && q < HALF[Math.floor((r - SR) / S.run)]) return SY + RISE * Math.max(0, Math.min(SN - 1, (r - SR) / S.run - 0.25));
  if (r >= TOP) {
    if (u > 2.9 ? n < read(PODIUM, Math.atan2(q, u) * DEG) : q < 27.05) return S.terrace;
    return -Infinity;
  }
  if (u > SIDE_U[SIDE_U.length - 1] || q > line(SIDE_U, SIDE_V, u) - 0.05) return -Infinity;
  if (r < FRONT && Math.atan2(q, a) * DEG < S.tin && q < line([S.inner[0][0], S.inner[1][0]], [S.inner[0][1], S.inner[1][1]], u)) return -Infinity;
  const k = (r - S.r0) / S.run + 0.75, i = Math.floor(k);
  return i < 0 ? -Infinity : i === 0 ? S.y[0] - RISE * (1 - k) : S.y[i - 1] + (S.y[Math.min(S.y.length - 1, i)] - S.y[i - 1]) * (k - i);
}

// the ring bridge, one arm a side, and its wide end by the arch
function bridgeY(A, u, v) {
  const a = u - PLAN.cc[0], b = v * A.s - PLAN.cc[1], r = Math.sqrt(a * a + b * b);
  if (r > 35.2 || r < 24) return r < 24 || u < -9 || u > 3 || v * A.s < 26 || v * A.s > 34 ? -Infinity : S.terrace;
  const t = Math.atan2(a, b) * DEG;
  if (t < A.t0 || t > 96) return -Infinity;
  if (t <= PLAN.close) return r > read(A.inn, t) && r < read(A.out, t) ? read(A.y, t) : -Infinity;
  return r < read(A.out, t) && v * A.s > line(SIDE_U, SIDE_V, u) - 0.4 ? S.terrace : -Infinity;
}

// the benches: over the seats' tops, the ways between the blocks on the steps, a ramp of 1.2 m to each side of them
const FANS = B.fans.map((f) => ({ r: f.r, run: f.run, edge: f.edge, y: Float32Array.from(f.y), blocks: f.blocks, end: f.r + f.run * f.y.length }));
function seatsY(u, v) {
  const a = B.c - u, r = Math.sqrt(a * a + v * v);
  if (a <= 0 || r < FANS[0].r - 1.3 || r > FANS[1].end) return -Infinity;
  const upper = r >= FANS[1].r - 1.3, F = FANS[upper ? 1 : 0], k = (r - F.r) / F.run, i = Math.max(0, Math.min(F.y.length - 1, Math.floor(k)));
  if (r > F.end) return -Infinity;
  const t = Math.atan2(v, a) * DEG, m = r / DEG, thin = upper && i >= B.short[0], edge = thin ? B.short[1] : F.edge;
  const past = (Math.abs(t) - edge) * m;                            // (how far out over the fan's side, in metres)
  if (past > 1) return -Infinity;
  // the line through the steps' middles, down to the ground at the lowest row's foot
  const y = k < 0 ? F.y[0] + k * F.run * 0.7 : F.y[i] + (F.y[Math.min(F.y.length - 1, i + 1)] - F.y[i]) * (k - i);
  if (past > 0) return y - past * 0.6;
  let lift = 0;
  for (let q = 0; q < F.blocks.length; q++) {
    const b = F.blocks[q], d = Math.min((t - b[0]) * m - (b[0] === 0 ? 3 : 0), (b[1] - t) * m - (b[1] === 0 ? 3 : 0));
    if (d > lift) lift = d;
  }
  return y + B.bench * Math.min(1, lift / 1.2) * Math.min(1, Math.max(0, k + 0.6));
}

const HOUSES = [[754, 240, 1991, 40], [674, 162, 1978, 30], [1890, 179, 2064, 50]];            // the map's: the arch, the control house, the back wall
export function laululavaWalls(walls) {
  if (TOOME_PREVIEW) setHouseColours(walls, '1_4', -160, 1760, HOUSES.map(([base, x, z, reach]) => ({ base, x, z, wall: 0xf1efea, roof: 0xb4c1cc, reach, hide: true })));
}

// nothing of the map's trees and bushes in the arch, on the steps, the bridge and the benches or in the control house
function taken(x, z) {
  const u = uOf(x, z), v = vOf(x, z);
  if (u > 28.5 || u < -109 || Math.abs(v) > 78) return false;
  if (u * u + v * v < 800 || stepsY(u, v) > 0 || seatsY(u, v) > 0) return true;
  for (let k = 0; k < 2; k++) {
    const A = ARMS[k], a = u - PLAN.cc[0], b = v * A.s - PLAN.cc[1], r = Math.sqrt(a * a + b * b), t = Math.atan2(a, b) * DEG;
    if (t > A.t0 - 2 && t < 96 && r > 23.6 && r < 34.2) return true;
  }
  return u > -46 && u < -21.5 && v > -77.5 && v < -61;
}

export function laululavaWorld(world) {
  if (!TOOME_PREVIEW) return;
  const cx = X(-40, 0), cz = Z(-40, 0);
  world.addClearing({ x0: cx - 100, x1: cx + 100, z0: cz - 100, z1: cz + 100, test: taken, bushes: true });
}

export function createLaululava(scene, world, { shadows = true, touch = !shadows } = {}) {
  if (!TOOME_PREVIEW) return { info: () => null, update() {} };
  const slab = (u0, u1, v0, v1, f) => {
    const x = [X(u0, v0), X(u1, v0), X(u0, v1), X(u1, v1)], z = [Z(u0, v0), Z(u1, v0), Z(u0, v1), Z(u1, v1)];
    world.addSlab({ x0: Math.min(...x), x1: Math.max(...x), z0: Math.min(...z), z1: Math.max(...z), at: (px, pz) => f(uOf(px, pz), vOf(px, pz)) });
  };
  slab(-28.2, 28.2, -28.2, 28.2, shellY);
  slab(-23, 27, -34, 34, stepsY);
  slab(-66, 6, 26, 66, (u, v) => bridgeY(ARMS[1], u, v));
  slab(-66, 6, -66, -26, (u, v) => bridgeY(ARMS[0], u, v));
  slab(-108, -30, -60, 60, seatsY);
  for (const [u0, u1, v0, v1, y] of PLAN.roofs) slab(u0, u1, v0, v1, (u, v) => (u > u0 && u < u1 && v > v0 && v < v1 ? y : -Infinity));
  // the map's own houses there are hidden (laululavaWalls): their ground and their roofs go too
  const free = (u, v, hx, hz) => ({ x: X(u, v), z: Z(u, v), yaw: YAW, hx, hz });
  world.addFree([free(-2, 0, 32, 36), free(-40, -69, 23, 13), free(-100, 0, 14, 48), free(-32, 46, 38, 22), free(-32, -46, 38, 14)]);
  world.dropRoofs([{ base: 754, x0: 205, z0: 1955, x1: 275, z1: 2025 }, { base: 674, x0: 138, z0: 1954, x1: 188, z1: 2003 }, { base: 1890, x0: 138, z0: 2028, x1: 221, z1: 2100 }]);
  const ledges = PLAN.walls.map(([u0, v0, u1, v1, top, low]) => {
    const x0 = X(u0, v0), z0 = Z(u0, v0), x1 = X(u1, v1), z1 = Z(u1, v1), l = Math.hypot(u1 - u0, v1 - v0), nu = (v1 - v0) / l, nv = -(u1 - u0) / l;
    const nx = U[0] * nu + V[0] * nv, nz = U[1] * nu + V[1] * nv;                              // (the way out of the wall, to the car)
    return { x: (x0 + x1) / 2 - nx * 0.1, z: (z0 + z1) / 2 - nz * 0.1, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: 0.1, top, low };
  });
  world.addLedges(ledges);
  world.addPiers(PLAN.posts.map(([u, v, hu, hv, top]) => [X(u, v), Z(u, v), U[0], U[1], hv, top, hu]));

  let built = false, group = null;
  function* build() {
    const M = yield* bakedModels(FILE);
    if (!M) return;
    group = still(new THREE.Group());
    scene.add(group);
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      // (the steps under the benches are hidden by them from afar, the lattice's fine bars and the railings are under a pixel)
      const fine = id.endsWith('_fine'), within = !fine ? 0 : id.startsWith('steps_') && id !== 'steps_fine' ? (touch ? 90 : 190) : touch ? 45 : 130;
      const m = bakedMesh(part, geo, { x: O[0], y: Y0, z: O[1], yaw: YAW, shadows: shadows && !fine, within, name: `laululava ${id}` });
      if (fine) haze.inAside(m, false);
      group.add(m);
      yield;
    }
  }
  const CORNERS = [[0, 0], [30, 30], [30, -30], [-60, 70], [-60, -80], [-110, 0]].map(([u, v]) => [X(u, v), Z(u, v)]);
  return {
    info: () => ({ built, there: !!group }),
    update(car) {
      if (built || !car) return;
      const dx = car.x - X(-40, 0), dz = car.z - Z(-40, 0), far = dx * dx + dz * dz;
      if (far > 650 * 650) return;
      askBake(FILE);
      if (far > 520 * 520) return;
      for (let i = 0; i < CORNERS.length; i++) if (!world.ready(CORNERS[i][0], CORNERS[i][1])) return;
      built = true;
      jobs.add(build, 'laululava');
    },
  };
}
