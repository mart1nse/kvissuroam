// Two ferries at Tallinn's passenger port, at their own berths by the D-terminal (Martin, 25 Dec 2026: "add a tallink and a silja
// line ship to tallinn port aswell, blender realism"): Tallink's Megastar with her bow to the car ramp, and the Silja Europa across
// the quay from her in Silja Line's colours of 2011. Ships, quay, gangways and ramp are Blender's (tools/tln/blender/ferries.py and
// dquay.py), where they lie measured on the Land Board's laser flight of 2020, when both lay there side by side; the numbers a car
// meets come from the same recipe (ferryplan.json). With TLN_PREVIEW, live for every Tallinn page since 24 Dec 2026.
//
// Built in the work queue as the car comes within NEAR; no lap passes within 4 km. The ships' small things (windows' frames,
// railings, boats) are pieces of their own by where they stand along her, seen only near.
import { RICH_TOWN, TLN_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { surfaceArea, SURFACE } from '../data.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';
import PLAN from './ferryplan.json';

const ON = TLN_PREVIEW && new URLSearchParams(location.search).get('ferries') !== '0';     // (`&ferries=0`: the bare quays)
const TOP = PLAN.top, O = PLAN.o;
const NEAR = RICH_TOWN ? 700 : 1500, ASK = NEAR + 500;    // m from the quay's middle (as remaster.js has them; the haze hides what is farther)
const WATER = PLAN.water, RING = [...PLAN.water, ...PLAN.land], DEEP = -1.6;
const box = (Q, m = 0) => ({ x0: Math.min(...Q.map((p) => p[0])) - m, x1: Math.max(...Q.map((p) => p[0])) + m, z0: Math.min(...Q.map((p) => p[1])) - m, z1: Math.max(...Q.map((p) => p[1])) + m });
const RB = box(RING), WB = box(WATER, 14), AB = box(PLAN.apron);

// is (x, z) inside the outline Q ([[x, z], ...])
function inside(Q, x, z) {
  let c = false;
  for (let i = 0, j = Q.length - 1; i < Q.length; j = i++) {
    const zi = Q[i][1], zj = Q[j][1];
    if (zi > z !== zj > z && x < Q[i][0] + ((Q[j][0] - Q[i][0]) * (z - zi)) / (zj - zi)) c = !c;
  }
  return c;
}
// how far (x, z) is from the quay's edge
function offEdge(x, z) {
  let best = Infinity;
  for (let i = 0; i < WATER.length - 1; i++) {
    const ax = WATER[i][0], az = WATER[i][1], dx = WATER[i + 1][0] - ax, dz = WATER[i + 1][1] - az;
    const k = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))), ex = x - ax - dx * k, ez = z - az - dz * k;
    best = Math.min(best, ex * ex + ez * ez);
  }
  return Math.sqrt(best);
}

// The map's ground runs down into the water over some metres where the quay has a wall: under the concrete strip along the edge
// (5.2 m wide, Blender's) it dives behind the wall, and past the strip it is level with it and comes back to the map's own height.
function quayGround(x, z, h) {
  const e = offEdge(x, z);
  if (!inside(RING, x, z)) return e < 9 ? Math.min(h, DEEP) : h;
  if (e < 2.2) return Math.min(h, DEEP);
  if (e < 4) return TOP - 0.08;
  return e > 13 ? h : e < 6 ? TOP : TOP + (h - TOP) * ((e - 6) / 7);
}
function levelGround(world) {
  world.onSectorGround(function* (s) {
    const { n, res, scale, offset } = world.meta.height, H = s.H, span = (n - 1) * res;
    if (!H || s.x0 > WB.x1 || s.x0 + span < WB.x0 || s.z0 > WB.z1 || s.z0 + span < WB.z0) return;
    for (let r = Math.max(0, Math.ceil((WB.z0 - s.z0) / res)); r < n && s.z0 + r * res <= WB.z1; r++) {
      levelRow(H, r * n, n, s.x0, s.z0 + r * res, res, scale, offset);
      if (jobs.late()) yield;
    }
  });
}
function levelRow(H, i, n, x0, z, res, scale, offset) {
  for (let c = Math.max(0, Math.ceil((WB.x0 - x0) / res)); c < n && x0 + c * res <= WB.x1; c++) {
    const h = H[i + c] * scale + offset, y = quayGround(x0 + c * res, z, h);
    if (y !== h) H[i + c] = Math.round((y - offset) / scale);
  }
}

// The survey's lamps and signs that stand where the ramp is now (its half width and half a metre to each side).
export function fyClear(data) {
  const out = new Set();
  if (!ON) return out;
  const P = PLAN.ramp.pts, near = PLAN.ramp.hw + 0.5, B = box(P, near);
  const onRamp = (x, z) => x > B.x0 && x < B.x1 && z > B.z0 && z < B.z1 && P.some((p, i) => {
    if (!i) return false;
    const [ax, az] = P[i - 1], dx = p[0] - ax, dz = p[1] - az, k = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)));
    return Math.hypot(x - ax - dx * k, z - az - dz * k) < near;
  });
  for (const [key, l] of Object.entries(data.sectors)) for (let k = 0; k < l.length; k += data.stride) if (l[k] >= 0 && onRamp(l[k + 1], l[k + 2])) out.add(`${key}:${k / data.stride}`);
  return out;
}

// ---------------------------------------------------------------- the quay's tarmac: the air photo has the gangways' roofs, the
// ships' shadows and lorries printed flat on it; the ground's own tarmac, a paler age of it, and the port's white lines
const ALONG = [[-4418, 2146, -4258, 1974], [-4246, 1985.4, -4333, 2168.4]];       // the lanes' edges, some metres in from both berths
export function fyVectors(vectors) {
  if (!ON) return;
  (vectors.overPaint ||= []).push({ cover: '#f00', outer: RING });
  (vectors.toneOver ||= []).push({ outer: RING, tone: 'rgb(178,123,60)' });
  const bars = (vectors.extraBars ||= []), bar = (ax, az, bx, bz, w = 0.14) => bars.push(ax, az, bx, bz, w, 0);
  ALONG.forEach(([ax, az, bx, bz], q) => {
    const l = Math.sqrt((bx - ax) ** 2 + (bz - az) ** 2), dx = (bx - ax) / l, dz = (bz - az) / l, s = q ? 1 : -1, nx = -dz * s * 7.4, nz = dx * s * 7.4;
    for (let a = 0; a < l - 4; a += 9) bar(ax + nx + dx * a, az + nz + dz * a, ax + nx + dx * (a + 4), az + nz + dz * (a + 4));
  });
  // bays for trailers: by the row that waits there, and across the yard from it
  for (let i = 0; i <= 10; i++) { const x = -4382.2 + 2.64 * 1.25 * i, z = 2170.6 + 1.98 * 1.25 * i; bar(x + 4.5, z - 6, x - 4.5, z + 6, 0.16); }
  // the lanes before the ramp: five to wait in, and the line to stop at
  for (let i = 0; i <= 5; i++) { const x = -4338.5 - 3.6 * i; for (let a = 0; a < 40; a += 10) bar(x + a * 0.06, 2252 - a, x + (a + 10) * 0.06, 2242 - a); }
  bar(-4336.4, 2211.4, -4354.2, 2211.4, 0.4);
}
if (ON) surfaceArea(RING, SURFACE.PAVED);

// ---------------------------------------------------------------- what a car meets
// The ramp up to Megastar's bow as a deck to drive on (its own drawing is Blender's): railings all the way, low ends closed.
function ramp(world) {
  const { hw, pts } = PLAN.ramp, b = box(pts, hw + 2), n = pts.length, ledges = [];
  world.decks.push({ kind: 1, hw, pts: pts.map(([x, z, y]) => [x, z, y, y]), ws: null, rs: null, wall: 0, pr: null, rail: [0, n - 1], w: 0, land: 0, b: '', name: 'ferry ramp', own: true, ri: 0.1, railH: 1.5, os: 0, nr: 0, ...b });
  for (let k = 0; k < n - 1 && pts[k][2] < TOP + 3; k++) {
    const p = pts[k], q = pts[k + 1], l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), tx = (q[0] - p[0]) / l, tz = (q[1] - p[1]) / l;
    if (q[2] < TOP + 0.3) continue;
    for (const s of [1, -1]) ledges.push({ x: (p[0] + q[0]) / 2 + tz * s * (hw - 0.05), z: (p[1] + q[1]) / 2 - tx * s * (hw - 0.05), yaw: Math.atan2(-tz * s, tx * s), hx: l / 2 + 0.15, hz: 0.3, top: Math.min(p[2], q[2]) - 0.2 });
  }
  world.addLedges(ledges);
  world.addPiers(PLAN.piers);                                  // (what it stands on: only a car under it meets those)
  // the gate at its end, a car's height over the deck: past it is the ship
  const e = pts[n - 1], f = pts[n - 2], l = Math.sqrt((e[0] - f[0]) ** 2 + (e[1] - f[1]) ** 2);
  world.addPiers([[e[0] - ((e[0] - f[0]) / l) * 0.6, e[1] - ((e[1] - f[1]) / l) * 0.6, (e[0] - f[0]) / l, (e[1] - f[1]) / l, hw, e[2] + 3]]);
}
// Each hull as boxes along her at the quay's height: [from, to, half her width], metres ahead of her middle
const HULLS = {
  megastar: [[-105, -80, 15.4], [-80, -55, 15.45], [-55, -30, 15.45], [-30, -5, 15.45], [-5, 20, 15.45], [20, 45, 15.4], [45, 60, 14.6], [60, 70, 13], [70, 80, 10.4], [80, 88, 7.6], [88, 96, 4.8], [96, 103, 2]],
  silja: [[-100, -88, 13.6], [-88, -65, 16.2], [-65, -40, 16.3], [-40, -15, 16.3], [-15, 10, 16.3], [10, 35, 16.3], [35, 52, 15.6], [52, 62, 13.8], [62, 72, 11], [72, 80, 7.8], [80, 88, 4.2]],
};

export function createFerries(scene, world, { shadows = true } = {}) {
  if (!ON) return null;
  let asked = false, built = false, solid = false, done = 0;
  levelGround(world);
  world.addSlab({ ...RB, at: (x, z) => (inside(RING, x, z) && offEdge(x, z) < 6 ? TOP : -Infinity) });      // (the wheels stand on the strip)
  world.addSlab({ ...AB, at: (x, z) => (inside(PLAN.apron, x, z) ? TOP : -Infinity) });
  ramp(world);

  function* lay(name, at, near) {
    const M = yield* bakedModels(name);
    if (!M) return;
    for (const [id, parts] of Object.entries(M)) {
      const fine = id.startsWith('fine');
      for (const { part, geo } of parts) {
        const m = bakedMesh(part, geo, { ...at, shadows: shadows && !fine, within: fine ? near : 0, name: `${name} ${id}` });
        if (fine) haze.inAside(m, false);
        scene.add(m);
        yield;
      }
    }
    done++;
  }
  function* build() {
    yield* lay('dquay', { x: O[0], z: O[1] }, shadows ? 150 : 70);
    for (const [name, [x, z, yaw]] of Object.entries(PLAN.ships)) yield* lay(name, { x, z, yaw }, shadows ? 170 : 80);
  }
  function* walls() {
    const list = PLAN.solids.map(([x, z, yaw, hx, hz, top]) => ({ x, z, yaw, hx, hz, tall: top - TOP }));
    for (const [name, [x, z, yaw]] of Object.entries(PLAN.ships)) {
      const c = Math.cos(yaw), s = Math.sin(yaw);
      for (const [a, b, w] of HULLS[name]) list.push({ x: x + (c * (a + b)) / 2, z: z - (s * (a + b)) / 2, yaw, hx: (b - a) / 2, hz: w, tall: 32 });
    }
    for (let i = 0; i < list.length; i += 8) { world.addSolids(list.slice(i, i + 8)); yield; }
  }

  return {
    info: () => ({ asked, built, solid, done }),
    update(car) {
      if (!car || (built && solid)) return;
      const dx = car.x - O[0], dz = car.z - O[1], d2 = dx * dx + dz * dz;
      if (d2 > ASK * ASK) return;
      if (!asked) { asked = true; for (const k of ['dquay', ...Object.keys(PLAN.ships)]) askBake(k); }
      if (!built && d2 < NEAR * NEAR) { built = true; jobs.add(build, 'ferries'); }
      if (!solid && d2 < 400 * 400 && world.ready(-4366, 2121) && world.ready(-4270, 2080) && world.ready(-4440, 1980)) { solid = true; jobs.add(walls, 'ferries walls'); }
    },
  };
}
