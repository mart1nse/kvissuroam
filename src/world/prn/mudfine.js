// The Mud Baths and their garden in the Pärnu preview (PRN_PREVIEW): the units of tools/prn/blender/mud.py and street.py
// (Martin's photos of Sept 2023, the Land Board's oblique air photos of May 2024). The map's block keeps its roofs and what
// stops a car; its front gables, the sides of the portico and of the two porches, the drum and the dome are the page's
// (`mudCut` takes the block's own out), as the columns really stand under the roofs' edge with the walls set back behind.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { grassTex, leafyPlants } from '../streetkit.js';
import { groundTextures, groundTexturesSteps } from '../arhitekti.js';
import { fieldLitterOn } from '../terrain.js';
import { cardOnly } from '../cardonly.js';
import { createLay, cutOut } from './blend.js';
import { DRIVE_IN } from '../../city.js';
import { dressWalls } from './dress.js';
import { raise, rawOf, sheet, rounded, along, kerbs, outOf, within, edgeOf } from './plates.js';

const G = 1.9, C = [2737.5, 3086.9], U = [0.85, 0.52], N = [0.52, -0.85], B = [-0.52, 0.85], W = [-0.85, -0.52], E = [0.85, 0.52];
const YAW = Math.atan2(N[0], N[1]);
const at = (p, s, t) => [p[0] + U[0] * s + N[0] * t, p[1] + U[1] * s + N[1] * t];
const PAV = [[2710.65, 3078.8], [2756.9, 3107.3]];                     // the two pavilions' gables, their middles
const COLS = [-6.75, -4.05, DRIVE_IN ? -1.95 : -1.35, DRIVE_IN ? 1.95 : 1.35, 4.05, 6.75];          // the portico's columns (the middle two 0.6 m further out for a car, halls/mudin.json)
const PORCH = 2.0;                                                     // how deep their porches are

// the walls of the block the page stands for: [a, b] on the map
const GONE = [
  [[2730.2, 3082.4], [2744.8, 3091.4]], [[2724.8, 3091.2], [2730.2, 3082.4]], [[2739.4, 3100.2], [2744.8, 3091.4]],
  [[2707.0, 3076.6], [2714.3, 3081.0]], [[2753.2, 3105.0], [2760.6, 3109.6]],
  [[2695.3, 3095.6], [2707.0, 3076.6]], [[2712.6, 3083.7], [2714.3, 3081.0]], [[2751.6, 3107.6], [2753.2, 3105.0]], [[2751.2, 3125.0], [2760.6, 3109.6]],
];
const off = (x, z, a, b) => {
  const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), s = ((x - a[0]) * dx + (z - a[1]) * dz) / l;
  return s < -0.3 || s > l + 0.3 ? 9 : Math.abs((x - a[0]) * dz - (z - a[1]) * dx) / l;
};
export function mudCut(x, z, top, foot) {
  if (top - foot > 1 && GONE.some(([a, b]) => off(x, z, a, b) < 0.32)) return true;
  const dx = x - C[0], dz = z - C[1], s = dx * U[0] + dz * U[1], t = dx * N[0] + dz * N[1];
  return Math.abs(s) < 4.95 && t < -4.9 && t > -15.3 && top > 13.05;          // the drum and the dome
}

export function* layMud(page, group, mat, { shadows, phone }) {
  const lay = createLay(page, { cell: 48, near: phone ? 45 : 130, name: 'mud baths' });
  // the block in the middle: portico, its six columns, the drum
  if (DRIVE_IN) cutOut(page, 'mtemple', [[-1.72, 1.72, 0.8, 6.19, -4.6, -3.98]]);      // (its door, open)
  lay.put('mtemple', C[0], G, C[1], YAW);
  for (const s of COLS) { const [x, z] = at(C, s, -0.45); lay.put('mcol', x, G + 0.82, z, YAW); }
  { const [x, z] = at(C, 0, -10.05); lay.put('mdrum', x, G, z, YAW); }
  for (const sd of [-1, 1]) for (let k = 0; k < 5; k++) {
    const n = sd < 0 ? W : E, p = at(C, sd * 8.73, -10.42 - k * 1.98), q = at(C, sd * 8.73, -10.42 - (k + 1) * 1.98);
    lay.stretch('mtcorn', ...(sd < 0 ? [q, p] : [p, q]), G, G, n, n);
  }
  // the pavilions
  for (const c of PAV) {
    lay.put('mpav', c[0], G, c[1], YAW);
    for (const s of [-3.95, -1.32, 1.32, 3.95]) { const [x, z] = at(c, s, -0.28); lay.put('mcols', x, G + 0.32, z, YAW); }
  }
  // every other wall: the wings, the pavilions' sides from behind their porches, the back
  const back = (p, d) => [p[0] - N[0] * d, p[1] - N[1] * d];
  const inner = [[[2712.6, 3083.7], back([2714.3, 3081.0], PORCH), E], [[2751.6, 3107.6], back([2753.2, 3105.0], PORCH), W]];
  const walls = [
    [[2712.6, 3083.7], [2724.8, 3091.2], N], [[2739.4, 3100.2], [2751.6, 3107.6], N],
    [[2695.3, 3095.6], back([2707.0, 3076.6], PORCH), W], [[2686.8, 3098.6], [2690.4, 3092.6], W], [[2690.4, 3092.6], [2695.3, 3095.6], N],
    [[2678.9, 3111.4], [2682.4, 3105.7], W], [[2678.2, 3122.6], [2683.4, 3114.2], W],
    [[2751.2, 3125.0], back([2760.6, 3109.6], PORCH), E], [[2750.3, 3131.8], [2753.6, 3126.5], E], [[2746.8, 3139.9], [2751.4, 3132.4], E], [[2743.0, 3144.2], [2746.0, 3139.4], E],
    [[2733.0, 3138.0], [2746.2, 3116.4], W], [[2734.8, 3109.5], [2746.2, 3116.4], B], [[2717.2, 3136.4], [2733.1, 3110.6], E],
    [[2707.2, 3092.2], [2718.7, 3099.4], B], [[2702.6, 3127.4], [2718.5, 3101.7], W], [[2692.7, 3120.1], [2704.4, 3101.2], E],
    [[2733.9, 3140.0], [2740.8, 3144.2], B],
  ];
  const temple = [[[2724.8, 3091.2], [2730.2, 3082.4], W], [[2739.4, 3100.2], [2744.8, 3091.4], E]];
  dressWalls(lay, walls, G, { bays: ['mw0', 'mw1', 'mw2'], pil: 'mpil', cor: 'mcor', corn: 'mcorn', cornq: 'mcornq', beside: [...temple, ...inner] });
  dressWalls(lay, inner, G, { bays: ['mwall'], w: 1, corn: 'mcorn', beside: walls });
  yield;
  for (const m of yield* lay.meshes(mat, { shadows })) group.add(m);
}

// what a car meets of it past the block's own walls: the portico's steps, the bowls (the block's front stops it at the columns)
export function mudSolids() {
  const out = [], yaw = Math.atan2(-U[1], U[0]);
  for (const [s, hx] of DRIVE_IN ? [[-3.7, 1.9], [3.7, 1.9]] : [[0, 5.6]]) { const [x, z] = at(C, s, 0.85); out.push({ x, z, yaw, hx, hz: 0.85, tall: 0.55 }); }      // (a ramp down their middle)
  return out;
}

// ------------------------------------------------------------------------------------------------ the garden
// The oval in front of it, traced from the Land Board's air photo of 2024 (tools/prn/airview.py): a granite kerb along
// Supeluse's loop, a walk of dark tarmac 3 m wide inside it, four lawns between the paths, each with begonias along its
// street sides, dusty miller round its corners and along the paths, a round lawn in the middle with the four-leafed basin,
// white benches round it, globe lamps with balls of flowers, a clipped bush here and there; before the house the two
// beds beside the steps and the strips under the wings, and between them the two drives up to the portico's side arches.
const KERB = rounded([[2725.6, 3060.2], [2727.3, 3056.3], [2729.8, 3052.2], [2732.6, 3047.6], [2735.6, 3043], [2738.6, 3039.2], [2742, 3036.3], [2746, 3034.3],
  [2750.5, 3033], [2755.5, 3032.5], [2760.5, 3032.9], [2765.5, 3034.3], [2770, 3036.7], [2774, 3040.3], [2777.2, 3045.2], [2779, 3050.5], [2779.6, 3056.5], [2779, 3062.5],
  [2777.2, 3068.5], [2774.3, 3074.5], [2771.2, 3079.8], [2767.8, 3085], [2765.4, 3087], [2762.2, 3087.2], [2757, 3084.3], [2746, 3077.7], [2735, 3071], [2729.2, 3067], [2726.4, 3063.9]], 1);
const HUB = [2755.2, 3057.7], RIN = 5.7;
// a lawn's sides in turn: [what grows along it: b begonias, s dusty miller; its points]
const LAWNS = [
  [['b', [[2741.2, 3041.4], [2745, 3038.3], [2750, 3036.2], [2755, 3035.5], [2760, 3035.8], [2764.2, 3036.9]]], ['s', [[2764.2, 3036.9], [2765, 3037.4], [2764.8, 3038.1], [2758.8, 3047.9]]],
    ['s', [[2758.8, 3047.9], [2756, 3047.4], [2753.4, 3047.5], [2750.4, 3048.5], [2747.8, 3050.2]]], ['s', [[2747.8, 3050.2], [2739.3, 3045.7], [2738.9, 3044.9], [2739.5, 3043.6], [2741.2, 3041.4]]]],
  [['b', [[2769.4, 3040.3], [2772, 3042.6], [2774.4, 3046], [2776, 3050.7], [2776.6, 3056], [2776, 3061.2], [2774.7, 3065.2]]], ['s', [[2774.7, 3065.2], [2774.1, 3066], [2773.2, 3065.9], [2765.4, 3061.4]]],
    ['s', [[2765.4, 3061.4], [2765.8, 3058], [2764.9, 3053.6], [2762.4, 3050.3]]], ['s', [[2762.4, 3050.3], [2768.1, 3040.8], [2768.7, 3040], [2769.4, 3040.3]]]],
  [['b', [[2729.4, 3060.6], [2732.6, 3055.3], [2736, 3049.7]]], ['s', [[2736, 3049.7], [2736.5, 3049], [2737.3, 3049.2], [2745.1, 3054]]], ['s', [[2745.1, 3054], [2744.7, 3057.8], [2745.6, 3062.1], [2748, 3065.2]]],
    ['s', [[2748, 3065.2], [2744.1, 3072.3], [2743.5, 3073], [2742.7, 3072.7]]], ['b', [[2742.7, 3072.7], [2736.5, 3068.9], [2730.9, 3065.5]]], ['s', [[2730.9, 3065.5], [2729.1, 3064.2], [2728.6, 3062.4], [2729.4, 3060.6]]]],
  [['s', [[2752.2, 3067.8], [2755, 3068.3], [2758.8, 3067.6], [2762.2, 3066.2]]], ['s', [[2762.2, 3066.2], [2769, 3069.7], [2770, 3070.6], [2769.9, 3072.6]]], ['b', [[2769.9, 3072.6], [2767.8, 3077.4], [2764.9, 3082.4]]],
    ['s', [[2764.9, 3082.4], [2763.8, 3084.1], [2762.4, 3084.6], [2760.9, 3083.9]]], ['b', [[2760.9, 3083.9], [2754.5, 3079.8], [2748.2, 3075.8]]], ['s', [[2748.2, 3075.8], [2747.4, 3075.1], [2747.8, 3074.2], [2752.2, 3067.8]]]],
];
const ringOf = (L) => L.flatMap(([, p]) => p.slice(0, -1));
const HUBRING = Array.from({ length: 28 }, (_, k) => [HUB[0] + Math.cos(k / 28 * Math.PI * 2) * RIN, HUB[1] + Math.sin(k / 28 * Math.PI * 2) * RIN]);
// the beds before the house in its own frame (s along the front, t out from it), the right one; the left is its mirror
const BED = [[4.3, 4.45], [18.8, 4.5], [18.7, 2.7], [17.5, 1.2], [15.2, 0.2], [12, -0.6], [8.95, -1.1], [8.95, 0.2], [5.75, 0.2], [5.75, 1.75], [4.3, 1.75]];
const STRIP = [[8.95, -10.3], [8.95, -7.6], [12.5, -7.9], [15.8, -7.5], [19, -6.2], [22, -4.6], [25, -3.7], [28.5, -3.6], [31.5, -4.6], [33.2, -6.8], [34.2, -10], [34.3, -15], [31.6, -15], [31.6, -6.9], [23.3, -6.9], [23.3, -10.3]];
const onMap = (ring, sd) => { const r = ring.map(([s, t]) => at(C, s * sd, t)); return sd < 0 ? r.reverse() : r; };
const FRONT = [onMap(BED, 1), onMap(BED, -1), onMap(STRIP, 1), onMap(STRIP, -1)];
const LAMPS = [[2729.8, 3061.5, 1], [2740.4, 3045, 1], [2758.6, 3036.7, 1], [2773.3, 3045, 1], [2763.5, 3082, 1], [2774, 3064.5, 1], [2732.8, 3079.6, 0], [2746, 3088.1, 0], [2760.9, 3106.3, 0]];
const BENCHES = [[2752.9, 3048.2], [2745.8, 3060.1], [2757.6, 3067.2], [2764.6, 3055.4]];
const BUSHES = [[2761.7, 3037.9], [2757.2, 3045.2], [2746.5, 3047.8], [2768.9, 3042.6], [2764.7, 3049.9], [2736.3, 3051.6], [2742.1, 3055.3], [2759.4, 3069.6], [2767.4, 3071.2], [2750.6, 3073]];
const WALK = 0.115, LAWN = 0.135;

// what is raised there (before the map's squares load)
export function mudGround(world) {
  raise(world, [{ ring: KERB, lift: WALK }, ...LAWNS.map((l) => ({ ring: ringOf(l), lift: LAWN })), { ring: HUBRING, lift: LAWN }]);
  raise(world, FRONT.map((ring) => ({ ring, lift: LAWN })));
}
// the map's own lamps, benches and signs there (read off passing cars' photographs, a metre or two out, some twice over)
export function mudClear(data) {
  const out = new Set();
  for (const [key, a] of Object.entries(data.sectors)) {
    if (key !== '5_6' && key !== '5_5') continue;
    for (let k = 0; k < a.length; k += data.stride) {
      const kind = a[k], x = a[k + 1], z = a[k + 2], dx = x - C[0], dz = z - C[1], s = dx * U[0] + dz * U[1], t = dx * N[0] + dz * N[1];
      if ((kind !== 7 && within(KERB, x, z)) || (Math.abs(s) < 34 && t > -10 && t < 4.6 && kind !== 7)) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}

// (a soft unevenness: 0 to 1, some `m` metres across)
const H2 = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
export function mottle(x, z, m) {
  const u = x / m, v = z / m, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b);
  return (H2(i, j) * (1 - p) + H2(i + 1, j) * p) * (1 - q) + (H2(i, j + 1) * (1 - p) + H2(i + 1, j + 1) * p) * q;
}

export function* layGarden(page, group, world, mat, { shadows, phone }) {
  const y = rawOf(world), lay = createLay(page, { cell: 40, near: phone ? 40 : 110, name: 'mud garden' });
  yield* groundTexturesSteps();
  const tar = groundTextures().tarmac;
  const add = (g, m, name) => { cardOnly(g); const o = new THREE.Mesh(g, m); o.name = name; o.receiveShadow = true; o.matrixAutoUpdate = false; group.add(o); };
  const rings = LAWNS.map(ringOf);
  // the walk and the paths: old dark tarmac, a paler patch here and there, dirt along the kerb
  const walk = new THREE.MeshLambertMaterial({ map: tar.map, vertexColors: true });
  add(yield* sheet(KERB, y, { lift: WALK, tile: tar.tile, holes: [...rings, HUBRING],
    tone: (x, z, e) => { const v = (0.58 + 0.3 * mottle(x, z, 5.5) + 0.1 * mottle(x, z, 1.4)) * (0.72 + 0.28 * Math.min(1, e / 0.7)); return [v, v * 0.94, v * 0.85]; } }), walk, 'mud garden walk');
  // the lawns: kept grass, greener and paler stretches, darker along the flowers
  const lawn = fieldLitterOn(new THREE.MeshLambertMaterial({ map: grassTex(4), vertexColors: true }));
  const green = (x, z, e) => { const a = mottle(x, z, 7), b = mottle(x + 40, z, 2.2), k = (0.74 + 0.28 * a + 0.12 * b) * (0.7 + 0.3 * Math.min(1, e / 1.3)); return [k * (0.62 + 0.16 * b), k * 0.86, k * 0.5]; };
  for (const ring of [...rings, HUBRING, ...FRONT]) { add(yield* sheet(ring, y, { lift: LAWN, tile: 4, tone: green, field: -0.75 }), lawn, 'mud garden lawn'); if (jobs.late()) yield; }
  // kerbs, and what grows along each side
  kerbs(lay, KERB, y);
  for (const ring of FRONT) kerbs(lay, ring, y, { up: 0, skip: (x, z) => { const dx = x - C[0], dz = z - C[1], s = Math.abs(dx * U[0] + dz * U[1]), t = dx * N[0] + dz * N[1]; return s < 9.1 && t < 1.85 || t < -10 || s > 23 && s < 31.8 && t < -6.8; } });
  let k = 0;
  const grow = (x, z) => y(x, z) + WALK;
  LAWNS.forEach((L, i) => { const out = outOf(rings[i]); for (const [what, pts] of L) along(lay, pts, what === 'b' ? ['beg0', 'beg1'] : ['sil0', 'sil1'], grow, { out, seed: k++ }); });
  yield;
  const circle = (r, n = 24) => Array.from({ length: n }, (_, j) => [HUB[0] + Math.cos(j / n * Math.PI * 2) * r, HUB[1] + Math.sin(j / n * Math.PI * 2) * r]);
  { const c = circle(3.75); along(lay, c, ['beg0', 'beg1'], grow, { closed: true, out: outOf(c) }); }
  // the bed's street side before the house: begonias
  for (const sd of [1, -1]) { const p = [[4.6, 4.2], [18.4, 4.25]].map(([s, t]) => at(C, s * sd, t)), ring = FRONT[sd > 0 ? 0 : 1]; along(lay, sd > 0 ? p : p.reverse(), ['beg0', 'beg1'], grow, { out: outOf(ring) }); }
  // the basin, benches facing it, lamps, bushes, what stands by the steps and in the porches
  const g = (x, z) => world.heightAt(x, z);
  lay.put('basin', HUB[0], y(...HUB) + LAWN + 0.05, HUB[1], 0.5);
  for (const [x, z] of BENCHES) lay.put('bench', x, g(x, z), z, Math.atan2(HUB[0] - x, HUB[1] - z));
  const head = [];
  for (const [x, z, ball] of LAMPS) { lay.put('lamp', x, g(x, z), z, YAW); if (ball) lay.put('basket', x, g(x, z) + 2.05, z, x); head.push([x, g(x, z) + 4.15, z]); }
  for (const s of [-1, 1]) {
    const o = (a, b) => at(C, a * s, b);
    { const [x, z] = o(6.6, 1.0); lay.put('urn', x, g(x, z), z, YAW); }
    for (const a of [4.75, 6.0]) { const [x, z] = o(a, 2.35); if (s > 0 || a > 5) lay.put('balls', x, g(x, z), z, a); }
  }
  { const [x, z] = at(C, -7.4, 1.9); lay.put('rack', x, g(x, z), z, YAW); }
  for (const c of PAV) { const [x, z] = at(c, 0, -1.25); lay.put('bowl', x, G + 0.32, z, YAW); }
  for (const m of yield* lay.meshes(mat, { shadows })) group.add(m);
  yield;
  // the globes alight (the picture's finish lets them glow), and the clipped bushes
  const ball = new THREE.InstancedMesh(new THREE.SphereGeometry(0.247, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9c4 }), head.length), m4 = new THREE.Matrix4();
  head.forEach(([x, yy, z], j) => ball.setMatrixAt(j, m4.makeTranslation(x, yy, z)));
  ball.computeBoundingSphere(); ball.name = 'globe lamps'; ball.matrixAutoUpdate = false; group.add(ball);
  const leafy = leafyPlants(group, shadows);
  BUSHES.forEach(([x, z], j) => { const w = 1.5 + 0.35 * H2(x, z); leafy.bush(x, g(x, z) - 0.4, z, w, w * 0.85 + 0.35, j * 1.7, [0.72, 0.86, 0.7]); });
  // low evergreens under the wings' windows and round the basin
  for (const sd of [1, -1]) for (const [a, b] of [[10, -9.6], [12.9, -9.7], [15.7, -9.6], [18.6, -9.7], [21.4, -9.6]]) { const [x, z] = at(C, a * sd, b); leafy.bush(x, g(x, z) - 0.3, z, 1.5 + 0.5 * H2(x, z), 1.0 + 0.3 * H2(z, x), a, [0.85, 0.95, 0.78]); }
  for (let j = 0; j < 9; j++) { const a = j / 9 * Math.PI * 2 + 0.3, x = HUB[0] + Math.cos(a) * 4.7, z = HUB[1] + Math.sin(a) * 4.7; leafy.bush(x, g(x, z) - 0.25, z, 0.8 + 0.3 * H2(x, z), 0.8, a, [0.9, 1, 0.8]); }
  leafy.finish();
  world.addSolids([...LAMPS.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.21, hz: 0.21, tall: 4 })), { x: HUB[0], z: HUB[1], yaw: 0.5, hx: 1.9, hz: 1.9, tall: 0.6, low: true }]);
}
