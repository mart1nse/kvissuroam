// Vabaduse väljak from Blender (tools/tln/blender/vabaduse.py: measured from the Land Board's low laser flights) on a page with
// TLN_PREVIEW (live since 24 Dec 2026): the Victory Column with the Cross of Liberty, its terrace, stairs and the pits over the old moat, the
// bastion's limestone wall, the square's concrete, the amphitheatre, the lamp masts, the stairs up Harju hill (Martin, 22 Dec 2026:
// "add some detail and blender wizardry to vabaduse väljak"). The numbers are the recipe's own (vabaplan.json).
// - The map's ground is a 2 m grid, which smeared every wall here into a bank. As its squares come, the points under the place's
//   floors are taken down below them (`nodes`), and the floors, ramps under the stairs and seats too, are laid over that for the
//   wheels (`world.addBump`, noKerb: what stands up is a wall, not a kerb).
// - Every wall is a box with a top of its own (`world.addSolids`, `tall`): a car stops at it from both sides, one in the air comes
//   down on it. (A ledge, `world.addLedges`, stops from one side only: a car on the terrace went over the pit's wall.)
// - What the map had is left out: its low walls, plain lamps and bins, and OpenStreetMap's town wall, which stood 11 m high where
//   the bastion's own wall holds up the hill (citywalls.js).
import * as THREE from 'three';
import { TLN_PREVIEW } from '../../city.js';
import PLAN from './vabaplan.json';
import { still, haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { leafyPlants } from '../streetkit.js';
import { askBake, bakedCopies, bakedMesh, bakedModels } from './bake.js';

const O = [-5800, 3320], Y0 = 18, C0 = [-5832.6, 3301.4], A = [0.9545, 0.298], YAW = Math.atan2(-A[1], A[0]);
const N = PLAN.nodes, BOX = { x0: N.x, z0: N.z, x1: N.x + (N.w - 1) * 2, z1: N.z + (N.h - 1) * 2 };
const here = (p, pad = 0) => p[0] > -5852 - pad && p[0] < -5742 + pad && p[1] > 3282 - pad && p[1] < 3396 + pad;

// the map's own low walls round the pits and the amphitheatre, and the town wall drawn along the bastion
export const vabaWallHide = (p) => TLN_PREVIEW && (here(p, 2) || Math.hypot(p[0] + 5981.8, p[1] - 3300.8) < 3);
export const vabaCityWall = (P) => TLN_PREVIEW && P.some((p) => Math.hypot(p[0] + 5893.7, p[1] - 3374.8) < 2);
export function vabaClear(data) {
  const out = new Set();
  if (TLN_PREVIEW) for (const key of ['-8_6']) { const l = data.sectors[key] || []; for (let k = 0; k < l.length; k += data.stride) if ((l[k] === 0 || l[k] === 4) && here([l[k + 1], l[k + 2]]) && !(l[k] === 4 && l[k + 2] < 3345)) out.add(`${key}:${k / data.stride}`); }
  return out;
}

// ---- the floors: each its outline as a flat list, its box, and its height (the square's surface, a level, or heights along a way)
const REGS = PLAN.reg.map((r) => {
  const p = r.p.flat(), xs = r.p.map((q) => q[0]), zs = r.p.map((q) => q[1]);
  return { p, n: p.length, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), y: r.y ?? null, t: r.t ? r.t.flat() : null, ox: r.o ? r.o[0] : 0, oz: r.o ? r.o[1] : 0, dx: r.d ? r.d[0] : 0, dz: r.d ? r.d[1] : 0 };
});
const S = PLAN.sq;
function squareY(x, z) {
  const u = (x + 5790) / 50, v = (z - 3335) / 50;
  return S[0] + v * (S[1] + v * (S[2] + v * (S[3] + v * S[4]))) + u * (S[5] + v * (S[6] + v * (S[7] + v * S[8])) + u * (S[9] + v * (S[10] + v * S[11]) + u * (S[12] + v * S[13] + u * S[14])));
}
function inside(p, n, x, z) {
  let c = false;
  for (let i = 0, j = n - 2; i < n; j = i, i += 2) if ((p[i + 1] > z) !== (p[j + 1] > z) && x < ((p[j] - p[i]) * (z - p[i + 1])) / (p[j + 1] - p[i + 1]) + p[i]) c = !c;
  return c;
}
function levelOf(r, x, z) {
  if (r.y !== null) return r.y;
  if (r.t === null) return squareY(x, z);
  const q = (x - r.ox) * r.dx + (z - r.oz) * r.dz, t = r.t, m = t.length;
  if (q <= t[0]) return t[1];
  for (let i = 2; i < m; i += 2) if (q <= t[i]) return t[i - 1] + ((t[i + 1] - t[i - 1]) * (q - t[i - 2])) / (t[i] - t[i - 2]);
  return t[m - 1];
}
// the bank behind the bastion's edge: its strip as triangles x, z, y three times, a segment's after another
const BANK = (() => {
  const { p, y } = PLAN.bank, out = [];
  for (let i = 0; i + 1 < y.length; i++) for (let o = 0; o + 1 < p.length; o++) {
    const q = [[...p[o][i], y[i][o]], [...p[o][i + 1], y[i + 1][o]], [...p[o + 1][i + 1], y[i + 1][o + 1]], [...p[o + 1][i], y[i][o + 1]]];
    out.push(...q[0], ...q[1], ...q[2], ...q[0], ...q[2], ...q[3]);
  }
  return new Float64Array(out);
})();
function bankY(x, z) {
  const T = BANK;
  for (let k = 0; k < T.length; k += 9) {
    const ax = T[k + 3] - T[k], az = T[k + 4] - T[k + 1], bx = T[k + 6] - T[k], bz = T[k + 7] - T[k + 1], px = x - T[k], pz = z - T[k + 1], d = ax * bz - az * bx;
    const u = (px * bz - pz * bx) / d, v = (ax * pz - az * px) / d;
    if (u >= 0 && v >= 0 && u + v <= 1) return T[k + 2] + (T[k + 5] - T[k + 2]) * u + (T[k + 8] - T[k + 2]) * v;
  }
  return -Infinity;
}
// the place's own height at (x, z), -Infinity where the map's ground is the ground
function floorY(x, z) {
  for (let i = 0; i < REGS.length; i++) {
    const r = REGS[i];
    if (x < r.x0 || x > r.x1 || z < r.z0 || z > r.z1 || !inside(r.p, r.n, x, z)) continue;
    return levelOf(r, x, z);
  }
  return x < -5848 ? bankY(x, z) : -Infinity;
}

function vabaGround(world) {
  const { n, res, scale, offset } = world.meta.height, span = (n - 1) * res, squares = [];
  const raw = atob(N.d), want = new Uint16Array(N.w * N.h);
  for (let i = 0; i < want.length; i++) want[i] = raw.charCodeAt(i * 2) | (raw.charCodeAt(i * 2 + 1) << 8);
  world.onSectorLoad((s) => {
    if (!s.H || s.x0 > BOX.x1 || s.x0 + span < BOX.x0 || s.z0 > BOX.z1 || s.z0 + span < BOX.z0) return;
    const c0 = Math.max(0, (BOX.x0 - s.x0) / res), c1 = Math.min(n - 1, (BOX.x1 - s.x0) / res), r1 = Math.min(n - 1, (BOX.z1 - s.z0) / res);
    for (let r = Math.max(0, (BOX.z0 - s.z0) / res); r <= r1; r++) for (let c = c0; c <= c1; c++) {
      const y = want[((s.z0 + r * res - N.z) / 2) * N.w + (s.x0 + c * res - N.x) / 2];
      if (y) s.H[r * n + c] = Math.round((y / 100 - offset) / scale);
    }
    squares.push(s);
  });
  world.onSectorUnload((s) => { const i = squares.indexOf(s); if (i >= 0) squares.splice(i, 1); });
  world.addBump({ ...BOX, noKerb: true, at(x, z) {
    const y = floorY(x, z);
    if (y === -Infinity) return 0;
    for (let i = 0; i < squares.length; i++) {
      const s = squares[i];
      if (x < s.x0 || x >= s.x0 + span || z < s.z0 || z >= s.z0 + span || !s.H) continue;
      let fx = (x - s.x0) / res, fz = (z - s.z0) / res;
      const c = Math.min(n - 2, Math.floor(fx)), r = Math.min(n - 2, Math.floor(fz)), k = r * n + c, H = s.H;
      fx -= c; fz -= r;
      return y - (((H[k] * (1 - fx) + H[k + 1] * fx) * (1 - fz) + (H[k + n] * (1 - fx) + H[k + n + 1] * fx) * fz) * scale + offset);
    }
    return 0;
  } });
}

export function createVabaduse(scene, world, { shadows = true, touch = !shadows } = {}) {
  if (!TLN_PREVIEW) return null;
  const line = ([x0, z0, x1, z1, half, top]) => ({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(z0 - z1, x1 - x0), hx: Math.hypot(x1 - x0, z1 - z0) / 2, hz: half, top });
  vabaGround(world);
  // what the map's own walls and lamps stopped is freed; the place's own walls are boxes set down as it is built
  const E = PLAN.bank.p[1];
  world.addFree([{ x: -5797, z: 3338, yaw: 0, hx: 54, hz: 57 }, ...E.slice(1).map((q, i) => { const l = line([...E[i], ...q, 5]); return { ...l, hx: l.hx + 2 }; })]);
  const boxes = [...PLAN.walls.map(line), ...PLAN.solids.map(([x, z, hx, hz, f, top]) => ({ x, z, yaw: f === 1 ? YAW : f === 2 ? 0.42 : 0, hx, hz, top }))];

  let built = false, group = null;
  function* build() {
    // (each stands as high as its own top over whatever ground is under its middle)
    for (let i = 0; i < boxes.length; i++) {
      world.addSolids(boxes.slice(i, i + 1).map(({ top, ...b }) => ({ ...b, tall: top - world.heightAt(b.x, b.z) })));
      if (jobs.late(3)) yield;
    }
    const M = yield* bakedModels('vabaduse');
    if (!M) return;
    group = still(new THREE.Group());
    scene.add(group);
    const near = touch ? 50 : 130;
    for (const id of ['column', 'terrace', 'square', 'amph', 'harju', 'bastion', 'column_fine', 'terrace_fine', 'amph_fine']) for (const { part, geo } of M[id]) {
      const fine = id.endsWith('_fine'), o = id === 'bastion' ? PLAN.borg : O;
      const m = bakedMesh(part, geo, { x: o[0], y: Y0, z: o[1], shadows: shadows && !fine && id !== 'square', within: fine ? near : 0, name: `vabaduse ${id}` });
      if (fine) haze.inAside(m, false);
      group.add(m);
      yield;
    }
    const lay = (id, list, o = {}) => { for (const m of bakedCopies(M[id], list, { shadows, name: `vabaduse ${id}`, ...o })) { if (o.within) haze.inAside(m, false); group.add(m); } };
    const mast = PLAN.masts.map(([x, z, y]) => [x, y, z, 0]);
    lay('mast', mast); lay('mast_fine', mast, { shadows: false, within: near });
    lay('flag', PLAN.flags.map(([x, z, y], i) => [x, y, z, YAW + 0.2 * Math.sin(i * 2.3)]), { within: touch ? 160 : 320 });
    lay('vase', PLAN.vases.filter((v) => !v[3]).map(([x, y, z]) => [x, y, z, YAW]), { within: touch ? 80 : 200 });
    lay('lantern', PLAN.vases.filter((v) => v[3]).map(([x, y, z]) => [x, y, z, YAW]), { within: touch ? 80 : 200 });
    lay('boulder', PLAN.boulders.map(([x, z, y], i) => [x, y, z, i * 1.9, null, 0.95 + 0.25 * Math.sin(i * 4.1)]), { within: touch ? 80 : 200 });
    yield;
    // juniper, spiraea and forsythia over the bastion's edge and in the bed under the hill's stairs
    const leafy = leafyPlants(group, shadows), TINT = [[0.72, 0.86, 0.66], [0.92, 1.02, 0.74], [1.02, 1.0, 0.72], [1.18, 1.08, 0.62]];
    for (const [i, [x, y, z, h, k]] of PLAN.shrubs.entries()) {
      leafy.bush(x, y - 0.15, z, h * 1.35, h, i * 1.7, TINT[k]);
      if (jobs.late()) yield;
    }
    leafy.finish();
  }
  const MID = [-5815, 3325], CORNERS = [[-5744, 3290], [-5744, 3392], [-5850, 3345], [-5925, 3390]];
  return {
    info: () => ({ built, there: !!group }),
    update(car) {
      if (built || !car) return;
      const far = Math.hypot(car.x - MID[0], car.z - MID[1]);
      if (far < 750) askBake('vabaduse');
      if (far > 600 || !world.ready(...MID) || CORNERS.some((c) => !world.ready(...c))) return;
      built = true;
      jobs.add(build, 'vabaduse');
    },
  };
}
