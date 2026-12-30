// Pärnu's places made whole in Blender on Helsinki's kit (tools/prn/blender/wasa.py with MARKS=prn; Martin, 30 Dec 2026: "revamp pärnu wasa in blender"):
// the Wasa spa hotel on Suvituse so far. A recipe writes the models (public/data/prn/bake/<name>.bin), its line in remaster.json and what a car meets
// there in plan.json, so a new place is a recipe and a line in WASA's place below for its plants. A page with PRN_PREVIEW alone (?blender=0 without).
import AREAS from './remaster.json';
import PLAN from './plan.json';
import { planWorld } from '../placeplan.js';
import { layAreas } from '../tln/remasterkit.js';
import { handGreen } from '../tln/greenfile.js';
import { PRN_PREVIEW } from '../../city.js';

// (the shop list's two neon signs of the hotel: its name stands on the lawn and by the door now)
const NEON = [[2665.39, 2891.13], [2707.43, 2884.01]];
export function prnMarksWorld(world) {
  planWorld(AREAS, PLAN, world);
  const prev = world.signSkip;
  world.signSkip = (x, z) => NEON.some((p) => Math.hypot(x - p[0], z - p[1]) < 1.5) || !!prev?.(x, z);
}
export const createPrnMarks = (scene, world, o) => layAreas(AREAS, scene, world, o);

// ---- what grows round the Wasa: u along its north front, v into the court, metres from its north-west corner
const C = Math.cos(22.85 * Math.PI / 180), D = Math.sin(22.85 * Math.PI / 180), at = (u, v) => [2705.2 + u * C - v * D, 2862.2 + u * D + v * C];
const plant = (cell, u, v, wide, high, over = 0, flower) => { const [x, z] = at(u, v); return [cell, x, z, wide, high, over, flower]; };
const row = (cell, u0, v0, u1, v1, n, wide, high, over, flowers) => Array.from({ length: n }, (_, i) => {
  const t = n > 1 ? i / (n - 1) : 0, k = 0.86 + 0.28 * ((i * 0.618) % 1);
  return plant(cell, u0 + (u1 - u0) * t + 0.12 * Math.sin(i * 2.4), v0 + (v1 - v0) * t + 0.12 * Math.cos(i * 1.7), wide * k, high * k, over, flowers && flowers[i % flowers.length]);
});
const PINK = 0xe7a3bd, WHITE = 0xf3efe6, LILAC = 0xb9a2d6, PEACH = 0xeebb9c;
const PLANTS = [
  ...[[-10.4, -8.7, 1.05], [-10.7, -7.5, 1.25], [-11.9, -7.0, 1.0], [-12.9, -6.4, 0.9]].map(([u, v, h]) => plant(18, u, v, 0.85, h)),          // the junipers on the lawn
  ...row(1, 16.2, -3.4, 22.4, -3.4, 12, 0.9, 1.5), ...row(0, 16.4, -3.0, 22.2, -3.0, 9, 0.8, 1.1), ...row(3, 38.2, -0.3, 43.0, -0.3, 9, 0.8, 1.35), ...row(1, 50.0, 0.4, 55.0, 0.4, 9, 0.9, 1.5),       // tall grass by the glass
  ...[[-0.9, -2.2], [7.9, -2.2], [12.6, -2.4], [27.6, -4.9], [29.2, -4.9], [30.8, -4.9]].flatMap(([u, v], i) => row(i % 2 ? 7 : 10, u - 0.18, v, u + 0.18, v, 3, 0.55, 0.5, 0.46, [PINK, WHITE, LILAC])),      // the tubs
  ...row(10, 57.15, -17.2, 57.45, -17.2, 3, 0.5, 0.42, 0.7, [WHITE]), ...row(9, -16.45, -6.9, -15.95, -6.9, 4, 0.5, 0.36, 0.42, [LILAC, PINK]),
  ...row(13, -5.6, 3.2, -5.6, 8.4, 6, 1.0, 0.95, 0, [WHITE, PINK]), ...row(5, -4.7, 3.4, -4.7, 8.2, 7, 0.6, 0.7, 0, [LILAC, PINK]),
  ...row(3, 37.4, 38.4, 40.6, 38.8, 5, 0.8, 1.0), ...row(9, 38.8, 45.2, 44.4, 45.2, 7, 0.6, 0.5, 0, [LILAC]), ...row(18, 45.2, 40.6, 46.6, 44.6, 4, 0.8, 0.9), ...row(4, 41.6, 40.2, 44.4, 40.2, 5, 0.7, 0.9),       // the dry garden in the court
  ...row(8, 27.0, 45.0, 30.8, 46.2, 6, 0.6, 0.5), ...row(12, 41.2, 24.6, 41.2, 29.4, 6, 0.8, 0.9, 0, [PEACH, WHITE]), ...row(14, 57.2, 31.4, 57.2, 37.2, 6, 1.1, 1.2),
  ...row(1, 9.0, 66.9, 23.6, 66.9, 14, 0.8, 1.1), ...row(13, 25.6, 47.0, 25.9, 61.6, 10, 1.0, 1.0, 0, [WHITE]),
];
const line = (cell, half, high, ...p) => ({ kind: 9, x: half * 100, cell, sure: true, p: p.flatMap(([u, v]) => [...at(u, v), high]) });
const LINES = [
  line(15, 0.45, 1.15, [-22.4, -3.4], [-22.4, 4], [-22.4, 11], [-22.4, 23]),
  line(15, 0.4, 0.9, [-6.6, 2.4], [-6.6, 9.4]),
];
const S = 640, FROM = -800, inside = (s, x, z) => x >= FROM + s.sx * S && x < FROM + s.sx * S + S && z >= FROM + s.sz * S && z < FROM + s.sz * S + S;
if (PRN_PREVIEW) handGreen((G, s) => {
  const mine = PLANTS.filter((p) => inside(s, p[1], p[2])), lines = LINES.filter((l) => inside(s, l.p[0], l.p[1]));
  if (!mine.length && !lines.length) return;
  for (const l of lines) G.lines.push({ ...l, p: Float32Array.from(l.p) });
  G.plants = [...(G.plants || []), ...mine];
});
