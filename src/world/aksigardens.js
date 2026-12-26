// What grows in the gardens of Angerja tänav in Äksi, and what a car meets there beside the houses' own walls (Martin, 26 Dec 2026: "runners in äksi
// and the houses aeround them ... do it all in blender"). The houses, decks, greenhouses, trampolines, stacks and the play house are Blender's
// (tools/heroes/blender/aksi, set down by tartu/landmarks.js); this is lists alone, laid in the same frames: s metres along a house's front to the
// right as seen from before it, r out from it. The hedges and rows of thujas stand where the air photographs of 2024 have them; which flowers stand
// under the walls is made up. Plants go to the map square as it comes (greenfile.js `handGreen`), nothing is built for them here.
import { handGreen } from './tln/greenfile.js';

const PHLOX = 5, DAHLIA = 7, HOSTA = 8, ASTER = 9, BORDER = 10, ROSE = 12, HYDRANGEA = 13, SHRUB = 14, FINE = 15, CONIFER = 18, HEDGE = 9;      // (cells of prn/greens.js; a line's kind of prn/yards.js)
const WHITE = 0xe9e4da, ROSY = 0xd98aa6, WINE = 0x8e3355, VIOLET = 0x8b6bb8, YELLOW = 0xdfc056, PEACH = 0xe0a27c;

const lot = (x, z, dx, dz) => { const l = Math.hypot(dx, dz), a = dx / l, b = dz / l, f = (s, r) => [x + a * s - b * r, z + b * s + a * r]; f.yaw = Math.atan2(-b, a); return f; };
const yellow = lot(-1783, -13259.1, 9.6, -5), white = lot(-1767, -13288, 10.3, 9), grey = lot(-1763.8, -13259.9, 0.878, -0.479), corner = lot(-1761.97, -13308.06, 0.9166, -0.3997);
const barn = lot(-1761.7, -13238, 13.3, -10.1), brown = lot(-1747.6, -13217.2, 0.7855, -0.619), wing = lot(-1757.9, -13232.8, 0.619, 0.7855), cream = lot(-1804.8, -13215.8, 0.763, -0.647);
const steps = lot(-1820, -13277.1, 0.788, -0.616), blue = lot(-1806, -13304.5, 8, 7);
const tunnel = lot(-1747.2, -13256.8, 0.775, -0.63), glass = lot(-1749.7, -13264.6, 0.77, -0.635), long = lot(-1729.5, -13214.3, -0.59, -0.807), play = lot(-1727.2, -13244.8, 0.45, 0.89), sacks = lot(-1824.1, -13301.5, 0.84, 0.55), garage = lot(-1759.6, -13252.4, 6.1, -4.6), line = lot(-1823, -13238.8, 0.67, 0.74);

const PLANTS = [], LINES = [], rnd = (a, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
// flowers and low shrubs along a wall, from (s0, r0) to (s1, r1) of a house
const FULL = [[HYDRANGEA, 1.05, 0.95, WHITE], [HOSTA, 0.8, 0.5, WHITE], [PHLOX, 0.8, 0.8, ROSY], [ROSE, 0.95, 0.85, ROSY], [ASTER, 0.8, 0.55, VIOLET], [SHRUB, 1.15, 1.05, 0], [DAHLIA, 0.85, 0.85, WINE], [BORDER, 0.85, 0.36, WHITE], [HYDRANGEA, 1, 0.9, ROSY], [FINE, 0.9, 0.7, 0]];
const GREEN = [[SHRUB, 1.3, 1.25, 0], [HOSTA, 0.85, 0.52, WHITE], [FINE, 1, 0.85, 0], [SHRUB, 1.15, 0.95, 0], [ROSE, 1, 0.95, PEACH], [CONIFER, 0.95, 1.15, 0], [BORDER, 0.85, 0.36, YELLOW]];
const LOW = [[HOSTA, 0.75, 0.45, WHITE], [BORDER, 0.8, 0.34, VIOLET], [FINE, 0.7, 0.5, 0], [ASTER, 0.75, 0.5, WHITE], [CONIFER, 0.6, 0.6, 0]];
let bed = 0;
function border(f, s0, r0, s1, r1, kinds) {
  const l = Math.hypot(s1 - s0, r1 - r0), n = Math.max(1, Math.round(l / 0.78)), id = ++bed;
  for (let i = 0; i <= n; i++) {
    const v = rnd(id, i), [cell, w, h, flower] = kinds[Math.floor(rnd(i, id * 3) * kinds.length)], t = i / n, k = 0.86 + 0.3 * v;
    PLANTS.push([cell, ...f(s0 + (s1 - s0) * t, r0 + (r1 - r0) * t), w * k, h * k, 0, flower]);
  }
}
// a row of thujas, `gap` metres apart, points on the map
function thujas(pts, high, wide, gap = 0.95) {
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / gap));
    for (let k = i ? 1 : 0; k <= n; k++) { const v = 0.9 + 0.2 * rnd(k, ax); PLANTS.push([CONIFER, ax + (bx - ax) * k / n, az + (bz - az) * k / n, wide * v, high * v, 0, 0]); }
  }
}
const hedge = (cell, half, ...p) => LINES.push({ kind: HEDGE, x: half, cell, sure: true, p });

border(yellow, 0.9, 0.2, 9.9, 0.2, FULL); border(yellow, -0.15, -8.2, -0.15, -0.9, GREEN); border(yellow, 0.8, -9.3, 4, -9.3, LOW); border(yellow, 6.4, -9.3, 9.9, -9.3, GREEN);
border(white, 0.7, -9.25, 6.7, -9.25, GREEN); border(white, 8.6, -9.25, 13, -9.25, GREEN); border(white, -0.25, -8.2, -0.25, -0.9, LOW);
border(grey, -0.2, -8.4, -0.2, -3, GREEN); border(grey, 1, -9.35, 9, -9.35, GREEN);
border(corner, -6, -6.95, 5.9, -6.95, LOW); border(corner, -7.1, -3, -7.1, 3.8, LOW);
border(barn, 1, 0.5, 8.8, 0.5, FULL); border(barn, 1, -8.65, 13.5, -8.65, GREEN);
border(brown, 1, 0.5, 4.7, 0.5, FULL); border(brown, 8.2, 0.5, 12.2, 0.5, FULL); border(brown, 0.15, -5.7, 0.15, -1.2, GREEN); border(wing, 0.8, 0.3, 8.4, 0.3, FULL);
border(cream, 0.8, 0.2, 4, 0.2, FULL); border(cream, 8.15, -10.7, 8.15, -0.9, FULL); border(cream, 8.15, -17.4, 8.15, -13.8, GREEN); border(cream, 0.8, -18.45, 7.2, -18.45, GREEN); border(cream, -6, -17.25, 0, -17.25, GREEN); border(cream, -6.75, -16.2, -6.75, -9.8, FULL);
border(steps, 0.9, 0.15, 6.6, 0.15, FULL); border(steps, -3.2, -1.5, 0.3, -1.5, LOW); border(steps, 0.9, -12.15, 13.8, -12.15, GREEN); border(steps, 14.65, -5, 14.65, -0.9, LOW);
border(blue, 3.9, 0.3, 9.9, 0.3, FULL); border(blue, 10.8, -7.5, 10.8, -0.7, GREEN); border(blue, 0.7, -8.5, 3.8, -8.5, LOW); border(blue, -0.25, -7.5, -0.25, -0.7, FULL);

// the hedges between the gardens, the young thujas by the greenhouse, the tall slim ones behind the white house
hedge(FINE, 38, -1825, -13271.5, 1.35, -1818, -13274.6, 1.45, -1809.5, -13278.5, 1.35);
hedge(FINE, 40, -1822.2, -13302, 1.5, -1816.5, -13298.2, 1.6, -1811.2, -13294.7, 1.55, -1803.2, -13289.6, 1.45);
hedge(SHRUB, 42, -1821.5, -13307.4, 1.6, -1814.6, -13311.2, 1.75, -1807.5, -13307.6, 1.6);
hedge(FINE, 36, -1797.5, -13216, 1.15, -1790.5, -13210.5, 1.2);
thujas([[-1754, -13259], [-1743.3, -13266.5]], 1.15, 0.62, 1.1);
thujas([[-1774, -13289], [-1768, -13293.8], [-1761.5, -13294.9], [-1758.5, -13293.3]], 2.5, 0.85, 1.05);
// behind the big cream house currant bushes in a row, cabbages, flowers for cutting
for (let i = 0; i <= 9; i++) {
  const z = -13231.6 + i * 1.05, v = 0.88 + 0.24 * rnd(i, 7);
  if (i % 2 === 0) PLANTS.push([SHRUB, -1830.8, z, 1.35 * v, 1.2 * v, 0, 0]);
  PLANTS.push([HOSTA, -1828.4, z, 0.66 * v, 0.42 * v, 0, WHITE], [i % 3 ? DAHLIA : PHLOX, -1826, z, 0.85 * v, 0.85 * v, 0, [WINE, ROSY, YELLOW, WHITE][i % 4]]);
}

// (what a trampoline, a greenhouse or a new house stands on now had trees in the laser flight)
const NOTREE = [[-1749, -13240.7, 2.4], [-1722.4, -13216.6, 2.9], [-1815.7, -13306, 2.6], [-1727.2, -13244.8, 1.6]];

export function aksiGardens(world) {
  world.addClearing({ x0: -1830, z0: -13316, x1: -1712, z1: -13204, test: (x, z) => NOTREE.some(([a, b, r]) => (x - a) * (x - a) + (z - b) * (z - b) < r * r) });
  handGreen((G, s) => {
    if (s.sx !== -2 || s.sz !== -20) return;
    for (const l of LINES) G.lines.push({ ...l, p: Float32Array.from(l.p) });
    G.plants = [...(G.plants || []), ...PLANTS];
  });
}

const box = (f, s0, s1, r0, r1) => { const [x, z] = f((s0 + s1) / 2, (r0 + r1) / 2); return { x, z, yaw: f.yaw, hx: (s1 - s0) / 2, hz: (r1 - r0) / 2 }; };
const ring = (x, z, r) => ({ x, z, yaw: 0, hx: r * 0.86, hz: r * 0.86 });
export const AKSI_SOLIDS = [
  box(corner, -6.53, 6.36, -6.32, -0.3), box(corner, -6.53, -0.3, -0.3, 4.12), box(corner, -0.3, 5.5, -0.3, 1.6), box(corner, -0.3, 2.6, 1.6, 3.9),      // (the new white house, not on the map, and its deck)
  box(white, 13.4, 16, -7.2, 1.2), box(white, 8.4, 13.4, -0.3, 1.2), box(white, 4.4, 4.7, 7.8, 8.1),                                                      // (decks, the hoop's pole)
  box(tunnel, -3, 3, -1.45, 1.45), box(glass, -2.1, 2.1, -1.5, 1.5), box(long, -7.6, 7.6, -2.35, 2.35),                                                   // (the greenhouses)
  ring(-1749, -13240.7, 1.85), ring(-1722.4, -13216.6, 2.35), ring(-1815.7, -13306, 2.1), box(play, -3.9, 1.05, -0.85, 0.85), box(play, -6.1, -4.3, 0.9, 1.8), box(sacks, 0, 4.3, -0.6, 0.6),
  box(brown, 12.4, 14.5, -9.4, -2.1), box(brown, 18.35, 18.65, -9.8, -1.5), box(wing, -6.45, 0.3, -0.22, 0.06), box(barn, 14.3, 16.3, 0, 1.25),            // (the glazed porch, the terrace's posts, the garden wall, boards under a sheet)
  box(cream, -2.25, -2.05, -8.8, -0.8), box(cream, 6.2, 8.5, -13.15, -11.25), box(steps, 16.75, 18.1, -8.5, 3.2), box(steps, 15.2, 16.5, 2.9, 3.7), box(steps, 14.05, 15.7, -8.5, -5.5),
  box(blue, 4.25, 6.95, -10.25, -7.95), box(blue, 0, 3.35, 2.65, 2.8), box(blue, 7.4, 12.3, -10.2, -9.2), { x: -1798.2, z: -13260.8, yaw: 0, hx: 0.14, hz: 0.14 },
  box(yellow, 10.45, 11.8, -5.1, -0.35), box(barn, 0.3, 16.4, -8.1, -7.2), box(garage, 0, 2.6, 0.7, 1.95), box(grey, 9.6, 10.8, -0.1, 1.35),             // (the lean-to with the firewood, the barn's back, panels on the ground, blue barrels)
  box(brown, 15.6, 17.5, -6.6, -4.6), box(cream, -5.45, -3.35, -5.2, -3.5), box(blue, 0.9, 2.3, 0.9, 1.7),                                                  // (tables)
  ring(-1727.4, -13219.5, 0.65), { x: -1744.3, z: -13240.3, yaw: 0, hx: 1.1, hz: 0.25 }, box(white, 7.3, 8.9, 4.2, 5.7),                                    // (a tank, a seesaw, the children's bicycles)
  ...[[8.05, 7.2], [-0.4, 8.75], [-7, 10.3]].map(([a, b]) => box(white, a - 0.2, a + 0.2, b - 0.2, b + 0.2)), ...[-5, 0.4].map((a) => box(line, a - 0.05, a + 0.05, -0.05, 0.05)),      // (pots, the washing line's posts)
];
