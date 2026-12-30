// Riga's landmarks, squares and bridges made in Blender (tools/riga/blender/*.py; Martin, 24 Dec 2026: "go for full realism with blender", "Add 5 POI
// points and detail them highly"). A recipe writes three things: its models (public/data/riga/bake/<name>.bin), its line in remaster.json (what of the
// map's own houses it takes the place of) and its line in plan.json (what a car meets there that the map does not have; its lists are told in
// src/world/placeplan.js). So a new place is a recipe and nothing here. Three lists more are Riga's own:
//   level [[y, x, z, x, z ...]]   the map's ground inside that outline laid at y as its square comes: where the laser scan took a monument's own mound of steps for the
//                                 ground, which would stand up through the steps made here (the Freedom Monument, the Opera's ramp)
//   decks [[x, z, rails]]         the map's bridge whose middle line passes there is the recipe's: only its top is still the map's (`bare`, src/world/decks.js), and which of its
//                                 sides hold a car at the edge (0 none: the parapets are the recipe's own walls; 1 and 2 one side, 3 both)
//   lamps [[x, z, x, z ...]]      inside that outline none of the city's own lanterns, benches and bins stand (the recipe has its own; a bridge's stood in the water under it)
import AREAS from './remaster.json';
import PLAN from './plan.json';
import LOOSE from './loose.json';
import { RIGA_PREVIEW } from '../../city.js';
import { planWorld, standFirm } from '../placeplan.js';
import { layAreas } from '../tln/remasterkit.js';

export function marksWorld(world) {
  if (!RIGA_PREVIEW) return;
  planWorld(AREAS, PLAN, world, LOOSE);
  for (const p of Object.values(PLAN)) for (const [x, z, rails] of p.decks || []) for (const d of world.decks) if (middle(d.pts, x, z) < 1.5) { d.bare = 1; if (rails !== undefined) d.rs = d.pts.map(() => rails); }
  const L = [], B = [];
  for (const p of Object.values(PLAN)) { for (const l of p.level || []) L.push(Float64Array.from(l)); for (const l of p.lamps || []) B.push([0, ...l]); }
  world.onSectorGround((s) => { for (let i = 0; i < L.length; i++) level(s, L[i], world.meta.height); if (s.bm && s.bm.lamps) s.bm.lamps = without(s.bm.lamps, B); });
}

// the square's own list of lamps (five figures each: kind, x, z ...; src/world/props.js) less those inside an outline
function without(a, B) {
  const out = [];
  for (let i = 0; i < a.length; i += 5) { let on = false; for (let j = 0; j < B.length && !on; j++) on = inside(B[j], a[i + 1], a[i + 2]); if (!on) out.push(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4]); }
  return out.length < a.length ? out : a;
}

// is a point inside an outline: [a figure of its own, x, z, x, z ...]
function inside(l, x, z) {
  let on = false;
  for (let i = 1, m = l.length, j = m - 2; i < m; j = i, i += 2) if (l[i + 1] > z !== l[j + 1] > z && x < ((l[j] - l[i]) * (z - l[i + 1])) / (l[j + 1] - l[i + 1]) + l[i]) on = !on;
  return on;
}

// how far a point lies from a line of points
function middle(P, x, z) {
  let best = Infinity;
  for (let i = 0; i < P.length - 1; i++) {
    const ax = P[i][0], az = P[i][1], dx = P[i + 1][0] - ax, dz = P[i + 1][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
    best = Math.min(best, Math.hypot(x - ax - dx * t, z - az - dz * t));
  }
  return best;
}

function level(s, l, { n, res, scale, offset }) {
  const H = s.H, m = l.length;
  if (!H) return;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (let i = 1; i < m; i += 2) { x0 = Math.min(x0, l[i]); x1 = Math.max(x1, l[i]); z0 = Math.min(z0, l[i + 1]); z1 = Math.max(z1, l[i + 1]); }
  const raw = Math.round((l[0] - offset) / scale), c0 = Math.max(0, Math.ceil((x0 - s.x0) / res)), c1 = Math.min(n - 1, Math.floor((x1 - s.x0) / res));
  for (let r = Math.max(0, Math.ceil((z0 - s.z0) / res)), r1 = Math.min(n - 1, Math.floor((z1 - s.z0) / res)); r <= r1; r++) for (let c = c0; c <= c1; c++) {
    if (inside(l, s.x0 + c * res, s.z0 + r * res)) H[r * n + c] = raw;
  }
}

export const createMarks = (scene, world, o) => (RIGA_PREVIEW ? layAreas(AREAS, scene, world, { ...o, loose: LOOSE, firm: (name, e) => standFirm(PLAN[name], e, world) }) : null);
