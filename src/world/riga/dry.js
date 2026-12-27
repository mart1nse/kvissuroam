// The dried part of Riga (Martin, 27 Dec 2026, with a green line drawn on the map round the forest park and its circuit: "have some part of
// riga more dried up, so they did not get that much rain. perhaps some smooth transition from the more rainy wet roads ... bikernieki circuit
// would be driven as dry. it can have some damp patches on tarmac, but mainly dry driven ideal line, but still some mirroring on the road
// (except not much on ideal trajectory). grass is still wet and there is the mist and everything").
// - Inside his line the roads are drying: a thin damp film that still mirrors, wet patches where the broad noise is highest and along kerbs,
//   and on the circuit a dry strip where the cars run (`dampAt` in src/world/wetground.js, the same lines for the ground, what lies on it, the
//   spray and the drops on the car). From SOFT[0] m outside his line to SOFT[1] m inside it the one goes over into the other.
// - The programs are told by three figures, how dry it is at the map's origin and how that grows along x and z: his line is near enough
//   straight within the few hundred metres round the camera, where the change shows (DRY in src/wetalpha.js, put a frame).
// - Where the cars run is a picture that is there already: the floor's mask of the circuit has nothing in its fourth channel (BIK_FLOOR in
//   src/cities/riga.js, `cover` in src/world/trackwoods.js): the distance to the nearer lap's worn line there (bikdry.json,
//   tools/riga/bikernieki/dryline.py; bikrxdry.json, rx/line.py, the rallycross's), 0 on it, 1 from 16 m on.
// Only a look: the grip is the dry road's everywhere in Riga, as it was.
import DRIVEN from './bikdry.json';
import DRIVEN_RX from './bikrxdry.json';
import { DRY, dried } from '../../wetalpha.js';

// his line, in the game's metres (off his screenshot of the map)
const RING = Float64Array.from([13760, -590, 13590, 850, 13160, 1750, 12070, 2810, 11160, 3330, 10640, 3380, 9120, 3110, 8180, 2770, 7760, 2480, 7410, 2120, 7160, 1680, 6570, 360, 6640, -590, 6270, -2820, 6550, -3330, 7120, -3600, 10110, -4150, 11510, -3980, 13010, -3500, 13440, -3150, 13760, -2700, 13870, -2150]);
const SOFT = [450, 400], WIDE = SOFT[0] + SOFT[1], N = RING.length;
const got = new Float64Array(3);
// how far inside his line (m, under 0 outside), and which way is further in
function inside(x, z) {
  let best = Infinity, bx = 0, bz = 0, within = false;
  for (let i = 0, j = N - 2; i < N; j = i, i += 2) {
    const ax = RING[j], az = RING[j + 1], ex = RING[i] - ax, ez = RING[i + 1] - az;
    if ((RING[i + 1] > z) !== (az > z) && x < ax + (z - az) * ex / ez) within = !within;
    const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez))), dx = x - ax - ex * t, dz = z - az - ez * t, d = dx * dx + dz * dz;
    if (d < best) { best = d; bx = dx; bz = dz; }
  }
  const d = Math.sqrt(best), s = within ? 1 : -1;
  got[0] = s * d; got[1] = d > 0.01 ? s * bx / d : 0; got[2] = d > 0.01 ? s * bz / d : 0;
  return got;
}
const smooth = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
dried.at = (x, z) => smooth((inside(x, z)[0] + SOFT[0]) / WIDE);
// (once a frame, by where the camera is: how dry it is there comes back)
dried.put = (x, z) => {
  const g = inside(x, z), sx = g[1] / WIDE, sz = g[2] / WIDE, k = (g[0] + SOFT[0]) / WIDE;
  DRY.value.set(k - x * sx - z * sz, sx, sz);
  return smooth(k);
};

const REACH = 16;
let grid = null;
// the mask's fourth channel: the way to the driven line in every cell of `m` ({ x0, z0, cell, n }), 255 from REACH m on
export function drivenCover(m) {
  const n = m.n, C = m.cell, out = new Uint8Array(n * n).fill(255);
  for (const L of [DRIVEN.line, DRIVEN_RX.line]) for (let i = 0; i < L.length; i++) {
    const [ax, az] = L[i], [bx, bz] = L[(i + 1) % L.length], ex = bx - ax, ez = bz - az, ll = ex * ex + ez * ez || 1;
    const c0 = Math.max(0, Math.floor((Math.min(ax, bx) - REACH - m.x0) / C)), c1 = Math.min(n - 1, Math.ceil((Math.max(ax, bx) + REACH - m.x0) / C));
    const r0 = Math.max(0, Math.floor((Math.min(az, bz) - REACH - m.z0) / C)), r1 = Math.min(n - 1, Math.ceil((Math.max(az, bz) + REACH - m.z0) / C));
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
      const x = m.x0 + (c + 0.5) * C, z = m.z0 + (r + 0.5) * C, t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / ll));
      const dx = x - ax - ex * t, dz = z - az - ez * t, v = Math.sqrt(dx * dx + dz * dz) / REACH * 255;
      if (v < out[r * n + c]) out[r * n + c] = v;
    }
  }
  grid = { m, out };
  return out;
}
// how far from the driven line (m, 16 at most), read as the ground's program reads it
dried.off = (x, z) => {
  if (!grid) return REACH;
  const { m, out } = grid, fx = (x - m.x0) / m.cell - 0.5, fz = (z - m.z0) / m.cell - 0.5, c = Math.floor(fx), r = Math.floor(fz);
  if (c < 0 || r < 0 || c >= m.n - 1 || r >= m.n - 1) return REACH;
  const i = r * m.n + c, tx = fx - c, tz = fz - r;
  return ((out[i] * (1 - tx) + out[i + 1] * tx) * (1 - tz) + (out[i + m.n] * (1 - tx) + out[i + m.n + 1] * tx) * tz) / 255 * REACH;
};
