// The Mud Baths and their garden in the Pärnu preview (PRN_PREVIEW): the units of tools/prn/blender/mud.py and street.py
// (Martin's photos of Sept 2023, the Land Board's oblique air photos of May 2024). The map's block keeps its roofs and what
// stops a car; its front gables, the sides of the portico and of the two porches, the drum and the dome are the page's
// (`mudCut` takes the block's own out), as the columns really stand under the roofs' edge with the walls set back behind.
import { createLay } from './blend.js';
import { dressWalls } from './dress.js';

const G = 1.9, C = [2737.5, 3086.9], U = [0.85, 0.52], N = [0.52, -0.85], B = [-0.52, 0.85], W = [-0.85, -0.52], E = [0.85, 0.52];
const YAW = Math.atan2(N[0], N[1]);
const at = (p, s, t) => [p[0] + U[0] * s + N[0] * t, p[1] + U[1] * s + N[1] * t];
const PAV = [[2710.65, 3078.8], [2756.9, 3107.3]];                     // the two pavilions' gables, their middles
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
  lay.put('mtemple', C[0], G, C[1], YAW);
  for (const s of [-6.75, -4.05, -1.35, 1.35, 4.05, 6.75]) { const [x, z] = at(C, s, -0.45); lay.put('mcol', x, G + 0.5, z, YAW); }
  { const [x, z] = at(C, 0, -10.05); lay.put('mdrum', x, G, z, YAW); }
  for (const sd of [-1, 1]) for (let k = 0; k < 5; k++) {
    const n = sd < 0 ? W : E, p = at(C, sd * 8.73, -10.42 - k * 1.98), q = at(C, sd * 8.73, -10.42 - (k + 1) * 1.98);
    lay.stretch('mtcorn', ...(sd < 0 ? [q, p] : [p, q]), G, G, n, n);
  }
  // the pavilions
  for (const c of PAV) {
    lay.put('mpav', c[0], G, c[1], YAW);
    for (const s of [-3.95, -1.32, 1.32, 3.95]) { const [x, z] = at(c, s, -0.28); lay.put('mcols', x, G + 0.05, z, YAW); }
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
  { const [x, z] = at(C, 0, 0.75); out.push({ x, z, yaw, hx: 5.6, hz: 0.75, tall: 0.45 }); }
  return out;
}
