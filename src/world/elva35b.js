// What grows round Elva 35b and what a car meets of it where the house is Blender's (tools/tartu/blender/elva/elva35b.py, set down by
// tartu/landmarks.js; Martin, 27 Dec 2026: "make a revamp of the leva tn house in tartu, where the kia stands"). Lists alone, in the street frame of
// elva.js (s along Elva towards the lane, v in from the road's middle), after street photographs of June 2026 and the slanted air photographs of
// 2024. Which flowers stand where the pictures do not show them is made up.
import { handGreen } from './tln/greenfile.js';

const MEADOW = 4, PHLOX = 5, HOSTA = 8, ASTER = 9, BORDER = 10, ROSE = 12, HYDRANGEA = 13, SHRUB = 14, FINE = 15, CONIFER = 18;      // (cells of prn/greens.js)
const WHITE = 0xe9e4da, ROSY = 0xd98aa6, PINK = 0xcf6f95, WINE = 0x8e3355, VIOLET = 0x8b6bb8, YELLOW = 0xdfc056;
const rnd = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };

// trees: [s, v, height, crown, 1 a conifer]
export const TREES_35B = [
  [-11.7, 5.6, 17.4, 6.8, 1],                                                                                      // the blue spruce at the corner to 35c
  [9.2, 24.3, 4.8, 3.4, 0], [7.6, 26.4, 5.2, 3.8, 0], [6.2, 23.8, 4.4, 3.2, 0], [9.4, 27.4, 4.4, 3.2, 0],         // plums by the lane, over the fence
  [-4.4, 31.4, 4.6, 3.6, 0], [-8.4, 28.6, 4.0, 3.2, 0],
];

const PLANTS = [];
// [cell, wide, high, flowers] in turn from one point to another, `gap` metres apart
function row(s0, v0, s1, v1, kinds, gap = 0.75) {
  const n = Math.max(1, Math.round(Math.hypot(s1 - s0, v1 - v0) / gap));
  for (let i = 0; i <= n; i++) {
    const [cell, w, h, flower] = kinds[Math.floor(rnd(i, s0 * 3 + v0) * kinds.length)], k = 0.85 + 0.3 * rnd(i, v1 + s1);
    PLANTS.push([cell, s0 + (s1 - s0) * i / n + 0.16 * (rnd(i, 5) - 0.5), v0 + (v1 - v0) * i / n + 0.16 * (rnd(i, 9) - 0.5), w * k, h * k, flower]);
  }
}
const ROSES = [[ROSE, 1.0, 1.05, ROSY], [ROSE, 0.95, 0.9, WHITE], [HYDRANGEA, 1.05, 0.9, PINK], [PHLOX, 0.8, 0.85, WINE], [HOSTA, 0.8, 0.48, WHITE]];
const LOW = [[HOSTA, 0.75, 0.45, WHITE], [BORDER, 0.8, 0.34, VIOLET], [ASTER, 0.75, 0.5, WHITE], [FINE, 0.75, 0.6, 0], [BORDER, 0.8, 0.34, YELLOW]];
const GRASS = [[MEADOW, 0.95, 0.5, 0], [MEADOW, 0.8, 0.36, 0], [MEADOW, 1.05, 0.62, 0]];
const WEEDS = [[BORDER, 0.55, 0.24, WHITE], [ASTER, 0.5, 0.3, WHITE], [HOSTA, 0.4, 0.22, WHITE], [BORDER, 0.5, 0.2, YELLOW]];
row(6.05, 10.2, 6.05, 13.4, ROSES, 0.7); row(8.15, 14.4, 8.15, 16.4, ROSES, 0.65);                              // (roses and peonies by the plinth)
row(5.0, 9.35, 1.9, 9.35, LOW); row(-3.8, 9.35, -6.9, 9.35, ROSES); row(-7.75, 14.3, -7.75, 19.2, LOW);
row(0.4, 8.75, -2.5, 8.75, LOW); row(5.2, 24.1, 0.2, 24.1, ROSES);
row(-10.2, 4.32, 8.8, 4.32, WEEDS, 1.7); row(11.32, 7.4, 11.32, 13.8, WEEDS, 1.1); row(10.95, 24.6, 10.65, 33.4, WEEDS, 1.0);
row(-10.2, 4.26, 8.9, 4.26, GRASS, 0.6); row(9.4, 4.4, 11.2, 6.9, GRASS, 0.45); row(11.34, 7.2, 11.2, 15.6, GRASS, 0.5); row(11.0, 23.6, 10.6, 33.6, GRASS, 0.5);     // (what nobody mows along the fence)
// the column of thuja in the corner, as high as the eaves (four lumps, one over another), and the two small conifers beside it
for (const [s, v, w, h, up] of [[8.3, 6.6, 2.5, 2.9, 0], [8.36, 6.5, 2.35, 2.9, 1.5], [8.24, 6.62, 1.95, 2.6, 3.1], [8.3, 6.56, 1.25, 2.1, 4.6], [9.3, 8.7, 1.8, 2.0, 0], [8.9, 10.3, 1.6, 1.75, 0]]) PLANTS.push([CONIFER, s, v, w, h, 0, up]);
for (let i = 0; i <= 5; i++) PLANTS.push([SHRUB, 9.6 - 0.55 * i, 5.25 + 0.05 * rnd(i), 1.0, 0.95 + 0.25 * rnd(i, 3), 0]);
PLANTS.push([SHRUB, 2.6, 6.4, 1.5, 1.2, 0], [HYDRANGEA, 3.9, 6.9, 1.2, 1.0, WHITE], [ROSE, 1.4, 6.9, 1.1, 1.0, ROSY], [SHRUB, -5.2, 6.2, 1.6, 1.4, 0]);
// the clipped thuja hedge to 35c, and the one at the garden's end
for (let v = 9.2; v < 33.6; v += 0.8) PLANTS.push([CONIFER, -10.3, v, 1.25, 2.1 + 0.12 * rnd(v), 0]);
for (let s = -9.6; s < 6; s += 0.85) PLANTS.push([CONIFER, s, 33.7, 1.25, 1.9 + 0.15 * rnd(s, 2), 0]);

// the man who finishes the terrace (elvabuilder.js): s, v, the boards' height
export const BUILDER_35B = [-1.12, 23.15, 39.42];
// what steams there, as steamplaces.js takes it: the barrel sauna's chimney, and its door
export const STEAM_35B = [[-2.68, 26.83, 41.68, 'chimney', 4.2], [-2.6, 26.78, 41.74, 'stall', 3], [-1.1, 27.2, 40.5, 'stall', 1.6]];

// boxes a car meets, [s0, s1, v0, v1, high]: the map's own walls have the house; these are what stands out from them, the fence and the garden's things
const BOXES = [
  [5.5, 7.6, 14.0, 23.2], [-3.1, 1.35, 9.3, 9.9], [-7.2, 5.5, 9.85, 19.6], [-0.3, 5.5, 19.6, 23.5],
  [-10.6, 9.0, 4.5, 4.62, 1.1], [10.98, 11.12, 7.0, 12.0, 1.3], [10.86, 11.05, 12.0, 14.4, 1.3], [10.72, 10.95, 14.4, 17.3, 1.3], [10.68, 10.86, 17.3, 23.05, 1.3],
  [10.57, 10.75, 22.9, 27, 1.3], [10.42, 10.6, 27, 30, 1.3], [10.1, 10.38, 30, 34, 1.3],
  [7.0, 9.4, 28.0, 30.4], [6.6, 9.2, 31.0, 33.6], [2.35, 4.45, 27.3, 29.1], [-0.3, 2.35, 27.9, 28.5], [5.4, 7.1, 23.9, 24.5], [-5.75, -3.45, 25.1, 26.1], [-5.75, -3.45, 26.7, 27.7], [-3.1, -1.3, 28.9, 30.7],
  [-8.1, -0.3, 19.6, 24.4], [-3.45, -1.95, 24.4, 25.5], [-3.35, -0.75, 25.8, 28.15],                              // the terrace, its steps, the sauna
];

export function garden35b(world, L, yaw) {
  handGreen((G, sq) => {
    if (sq.sx !== 1 || sq.sz !== 8) return;
    G.plants = [...(G.plants || []), ...PLANTS.map(([cell, s, v, w, h, flower, up = 0]) => [cell, ...L(s, v), w, h, up, flower])];
  });
  const box = ([s0, s1, v0, v1, high]) => { const [x, z] = L((s0 + s1) / 2, (v0 + v1) / 2); return { x, z, yaw, hx: (s1 - s0) / 2, hz: (v1 - v0) / 2, high }; };
  // (the fence's round corner in three pieces)
  const turn = [[9.0, 4.55], [10.1, 5.0], [10.75, 5.75], [11.05, 7.0]].map(([s, v]) => L(s, v));
  world.addSolids([...BOXES.map(box), ...turn.slice(1).map(([x1, z1], i) => { const [x0, z0] = turn[i], l = Math.hypot(x1 - x0, z1 - z0); return { x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(-(z1 - z0), x1 - x0), hx: l / 2, hz: 0.07, high: 1.2 }; })]);
}
