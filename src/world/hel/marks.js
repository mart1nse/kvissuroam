// Helsinki's landmarks, squares and quays made in Blender (tools/hel/blender/*.py; Martin, 24 Dec 2026: "Build a realistic city in blender", "Focus extra on
// main sightseeing places and of course city center"). A recipe writes three things: its models (public/data/hel/bake/<name>.bin), its line in
// remaster.json (what of the map's own houses it takes the place of) and its line in plan.json (what a car meets there that the map does not have). So a
// new place is a recipe and nothing here.
// plan.json, all in the game's metres:
//   slabs [[y, gx, gz(, top)], x, z, x, z ...]   a floor over that outline: y at its first point and how it rises towards x and z; `top`: a slope that comes
//                                                up to that height and goes on level there, its crest rounded over CREST metres to each side
//   walls [x0, z0, x1, z1, top(, low, half)]     stops a car below `top` (and above `low`) that comes from the side a walker from the first point to the second
//                                                has on the right hand (z runs south)
//   posts [x, z, r, top]    free [x, z, degrees, hx, hz] the map's own walls taken from there    drop [base, x0, z0, x1, z1] its roofs
//   clear [x, z, x, z ...]  no tree or bush of the map's in there
//   bare [x0, z0, x1, z1, y]  the map's own wall along there is not drawn up to y (src/world/tartu/bare.js): a front of the recipe stands in its place
import AREAS from './remaster.json';
import PLAN from './plan.json';
import { HEL_PREVIEW } from '../../city.js';
import { addBare } from '../tartu/bare.js';
import { layAreas, takeWalls } from '../tln/remasterkit.js';

const CREST = 1.4;

function box(P) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < P.length; i += 2) { x0 = Math.min(x0, P[i]); x1 = Math.max(x1, P[i]); z0 = Math.min(z0, P[i + 1]); z1 = Math.max(z1, P[i + 1]); }
  return { x0, z0, x1, z1 };
}
function inside(P, x, z) {
  let on = false;
  for (let i = 0, n = P.length, j = n - 2; i < n; j = i, i += 2) {
    const zi = P[i + 1], zj = P[j + 1];
    if (zi > z !== zj > z && x < ((P[j] - P[i]) * (z - zi)) / (zj - zi) + P[i]) on = !on;
  }
  return on;
}

function slab([[y0, gx, gz, top], ...xz]) {
  const P = Float64Array.from(xz), px = P[0], pz = P[1], g = Math.sqrt(gx * gx + gz * gz), slope = top !== undefined;
  return { ...box(P), at(x, z) {
    if (!inside(P, x, z)) return -Infinity;
    const y = y0 + gx * (x - px) + gz * (z - pz);
    if (!slope) return y;
    const t = (top - y) / g;                                  // (how far down the slope from its head)
    return t > CREST ? y : t < -CREST ? top : top - (g * (CREST + t) * (CREST + t)) / (4 * CREST);
  } };
}

function ledge([x0, z0, x1, z1, top, low, half = 0.15]) {
  const l = Math.hypot(x1 - x0, z1 - z0), nx = -(z1 - z0) / l, nz = (x1 - x0) / l;
  return { x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: half, top, ...(low === null || low === undefined ? {} : { low }) };
}

// what a car meets, all at the start: a few hundred figures
export function marksWorld(world) {
  if (!HEL_PREVIEW) return;
  takeWalls(AREAS, world.walls);
  for (const d of world.decks) if (d.name === 'Kruunuvuorensilta') d.own = 1;          // (drawn by blender/kruunu.py, tops and all: decks.js leaves it)
  const ledges = [], posts = [], free = [], drop = [];
  for (const p of Object.values(PLAN)) {
    if (p.bare) addBare(p.bare);
    for (const s of p.slabs || []) world.addSlab(slab(s));
    for (const w of p.walls || []) ledges.push(ledge(w));
    for (const [x, z, r, top] of p.posts || []) posts.push([x, z, 1, 0, r, top, r]);
    for (const [x, z, deg, hx, hz] of p.free || []) free.push({ x, z, yaw: (-deg * Math.PI) / 180, hx, hz });
    for (const [base, x0, z0, x1, z1] of p.drop || []) drop.push({ base, x0, z0, x1, z1 });
    for (const c of p.clear || []) { const P = Float64Array.from(c); world.addClearing({ ...box(P), test: (x, z) => inside(P, x, z), bushes: true }); }
  }
  world.addLedges(ledges); world.addPiers(posts);
  if (free.length) world.addFree(free);
  if (drop.length) world.dropRoofs(drop);
}

export const createMarks = (scene, world, o) => (HEL_PREVIEW ? layAreas(AREAS, scene, world, o) : null);
