// Linnahall from Blender on a page with TLN_PREVIEW (live since 24 Dec 2026): its limestone walls under their broad concrete copings, the arches
// and gates in them, the stairs, the old paving with its moss, the halls' worn felt, the blue barrel over the doors on the sea
// side (tools/tln/blender/linnahall.py, laid out on the Land Board's laser model of it; Martin, 22 Dec 2026: "go over all the POI
// points and all what has been created by hand previously").
// linnahall.js, linnahalltop.js and rumbi.js leave out what they drew of that themselves; the map's block (base 185) keeps no
// triangle. The ramps up the stairs, the decks and the tunnel are theirs as before, the walls the map's own. What a car meets anew
// is what the map had wrong or not at all (linnahallplan.json, the recipe's own numbers): the four stairs up the banks and the
// walls beside them, the two down into the southern courts, the two courts it had a lid over, and the west side's roofs, which lie more than 32 m outside the map square
// they belong to, so a car went through them.
import PLAN from './linnahallplan.json';
import { RICH_TOWN, TLN_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';

export const LH_BLEND = TLN_PREVIEW;
export const LH_YAW = PLAN.yaw;                           // (the building's own axis: a third of a degree off the promenade's old one)
const AX = [Math.sin(PLAN.yaw), Math.cos(PLAN.yaw)], AC = [AX[1], -AX[0]];
const O = PLAN.o;
const xz = (u, v) => [O[0] + AX[0] * v + AC[0] * u, O[1] + AX[1] * v + AC[1] * u];
const uv = (x, z) => [(x - O[0]) * AC[0] + (z - O[1]) * AC[1], (x - O[0]) * AX[0] + (z - O[1]) * AX[1]];
const CREST = 1.3;                                        // m: a stair's ramp is rounded this far each side of its head, as linnahalltop.js's
const NEAR = RICH_TOWN ? 700 : 2200, ASK = NEAR + 600;    // m: as remaster.js has them (the haze hides what is farther)
const MID = [-5262, 1890], BASE = 185, WEST = -5310;      // (the map's block; west of there its roofs are not looked for)

export function createLinnahallBlend(world, group, { shadows = true } = {}) {
  if (!LH_BLEND) return null;
  // ---- for a car, at once
  // a floor over a box of the plan, `y(u, v)` its height
  const floor = (u0, u1, v0, v1, y, east = Infinity) => {
    const c = [xz(u0, v0), xz(u0, v1), xz(u1, v0), xz(u1, v1)], xs = c.map((p) => p[0]), zs = c.map((p) => p[1]);
    world.addSlab({ x0: Math.min(...xs), x1: Math.min(east, Math.max(...xs)), z0: Math.min(...zs), z1: Math.max(...zs),
      at(x, z) { const [u, v] = uv(x, z); return u < u0 || u > u1 || v < v0 || v > v1 ? -Infinity : y(u, v); } });
  };
  for (const [u0, u1, a, b, top, foot, on] of PLAN.stairs) {
    const d = Math.sign(b - a), w = a - 4.4 * d;                                  // (and 4.4 m of the floor it comes up to, or the map's ragged edge there stops the car)
    floor(u0, u1, Math.min(w, b), Math.max(w, b), (u, v) => {
      const t = (v - a) * d, g = (top - foot) / ((b - a) * d);
      return t > CREST ? top - g * t : Math.min(top + ((on - top) * t) / -4.4, t > -CREST ? top - (g * (CREST + t) ** 2) / (4 * CREST) : Infinity);
    });
  }
  for (const [u0, u1, v0, v1, a, b] of PLAN.yard) floor(u0, u1, v0, v1, (u) => a + ((b - a) * (u - u0)) / (u1 - u0));
  for (const [u0, u1, v0, v1, y] of PLAN.west) floor(u0, u1, v0, v1, () => y, WEST);
  for (const [u0, u1, v0, v1, y] of PLAN.beds) floor(u0, u1, v0, v1, () => y);
  const [n0, n1, n2, n3, ny] = PLAN.bump;
  floor(n0, n1, n2 + 0.9, n3 - 1.1, () => ny);
  // the map's lids over the two courts and the false step at the ring's corner: boxes along the map's axes, so in strips across
  const lids = [];
  for (const [u0, u1, v0, v1] of [...PLAN.lids, PLAN.bump]) for (let u = u0, n = Math.ceil((u1 - u0) / 5), d = (u1 - u0) / n, i = 0; i < n; i++, u += d) {
    const [x, z] = xz(u + d / 2, (v0 + v1) / 2);
    lids.push({ base: BASE, x0: x - d / 2 - 0.3, x1: x + d / 2 + 0.3, z0: z - (v1 - v0) / 2, z1: z + (v1 - v0) / 2 });
  }
  world.dropRoofs?.(lids);
  // the map's walls gone from the courts, and where a stair comes up to a floor
  const free = (u0, u1, v0, v1) => { const [x, z] = xz((u0 + u1) / 2, (v0 + v1) / 2); return { x, z, yaw: PLAN.yaw, hx: Math.abs(u1 - u0) / 2, hz: Math.abs(v1 - v0) / 2 }; };
  world.addFree([...PLAN.open.map((b) => free(...b)),
    ...PLAN.yard.filter((f) => Math.max(f[4], f[5]) > 13).map(([u0, u1, v0, v1, a, b]) => free((a > b ? u0 : u1) - 3, (a > b ? u0 : u1) + 3, v0 + 0.3, v1))]);

  let asked = false, built = false, done = false, solid = false;

  function* build() {
    const M = yield* bakedModels('linnahall');
    if (!M) return;
    for (const [id, parts] of Object.entries(M)) {
      const fine = id.endsWith('_fine'), at = PLAN.at[fine ? id.slice(0, -5) : id], [x, z] = xz(at[0], at[1]);
      for (const { part, geo } of parts) {
        const m = bakedMesh(part, geo, { x, z, yaw: PLAN.yaw, shadows: shadows && !fine, within: fine ? (shadows ? 230 : 120) : 0, name: `linnahall ${id}` });
        if (fine) haze.inAside(m, false);
        group.add(m);
        yield;
      }
    }
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (!car || (built && solid)) return;
      const d = Math.hypot(car.x - MID[0], car.z - MID[1]);
      if (d > ASK) return;
      if (!asked) { asked = true; askBake('linnahall'); }
      if (!built && d < NEAR) { built = true; jobs.add(build, 'linnahall blender'); }
      // (the walls beside the stairs up the banks and the parapets, once the ground they stand on is in)
      if (!solid && d < 500 && world.ready(...MID) && world.ready(-5250, 2080)) {
        solid = true;
        jobs.add(function* () {
          const box = ([u, v, hu, hv], tall, low) => { const [x, z] = xz(u, v); return { x, z, yaw: PLAN.yaw, hx: hu, hz: hv, tall: tall(x, z), ...(low ? { low } : null) }; };
          const all = [...PLAN.walls.map((w) => box(w, (x, z) => w[4] - world.heightAt(x, z))), ...PLAN.edges.map((w) => box(w, () => w[4], w[5]))];       // (w[5]: a car in the halls below drives under it)
          for (let i = 0; i < all.length; i += 4) { world.addSolids(all.slice(i, i + 4)); if (jobs.late()) yield; }
        }, 'linnahall walls');
      }
    },
  };
}
