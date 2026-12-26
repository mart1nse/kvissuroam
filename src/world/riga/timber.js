// The carved parts of Riga's wooden houses near the car (26 Dec 2026, of Martin's picks for Riga: "wooden Riga: carved timber houses with
// gardens"): window cases with fluted pilasters, sawn sunbursts or curled heads, shutters, lace under the eaves, a gable's sawn boards with its king
// post and spire, knees, corner boards, carved doors, glazed verandas, galleries. One set of 14 parts made in Blender
// (tools/riga/blender/timber.py), copies of them on the houses of the kinds timber and stonetimber (src/world/partkit.js, as tenements.js does
// for the stone ones); what a house wears goes by its own seed, `wears`. Its steps, gutters, pipes and chimneys are houseparts.js's, which leaves the
// windows and doors of these kinds to this file. Of all of it a car meets the verandas alone, which stand in gardens.
import { createPartCopies } from '../partkit.js';
import { EDGE, FRONT, KIND, LOOK, SHOP, SPARSE, FIREWALL, WINDOWLESS, DORMER, further, hash } from '../tartu/houses.js';
import { squareHouses, veranda } from '../tartu/houseparts.js';
import { RIGA } from '../../city.js';
import { SURFACE } from '../data.js';
import { frontAt } from '../houseskin.js';

// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone (0: none there), whether it casts, half its width as a solid
const UNITS = [
  ['plain', 45, 320, 0, 0, false], ['pilasters', 60, 200, 0, 0, false], ['sunburst', 60, 200, 0, 0, false], ['curled', 60, 160, 0, 0, false], ['shutters', 60, 160, 0, 0, false],
  ['lace', 70, 380, 38, 90, false], ['barge', 110, 420, 70, 90, false], ['peak', 170, 60, 100, 24, false], ['bracket', 75, 300, 0, 0, false], ['corner', 80, 220, 0, 0, false],
  ['doorway', 90, 50, 60, 14, false], ['leaves', 60, 50, 0, 0, false], ['veranda', 150, 30, 90, 12, true, 1.32], ['gallery', 150, 24, 90, 8, true],
];
const U = Object.fromEntries(UNITS.map(([n], k) => [n, k]));
const SC = 80, MID = 320;                         // (a corner's figures: 1.25 cm from the square's middle)
const SHUTTER = [0x6d8872, 0x5f7d8e, 0x8c5049, 0x4f6a5a, 0xa58a5a, 0x7d7290];
const DOOR = [0x8a7462, 0x7f9a88, 0xa8786c, 0x8097a5, 0xb59a6c, 0x84918a];
const W = [], RAKE = [];
const part = (v, a, b) => { const q = v * a + b; return q - Math.floor(q); };

// Estonia's towns (Martin, 26 Dec 2026, of the table's row 28: Karlova and Supilinn, Kalamaja and Kassisaba, Pärnu's summer villas): the same parts, plainer. Most houses have a plain moulded
// case, a house of flats sometimes the pilasters, only a villa here and there a sunburst with its lace; shutters are rare. On a phone the eaves and gables alone.
const EE = !RIGA;
let eavesOnly = false;

// What a house wears: a villa (a small house of one or two storeys) the richest, a long house of flats the town's pilasters
const DRESS = { plain: 0, pilasters: 1, sunburst: 2, curled: 3, shutters: 4 };
export function wears(rows, o, r) {
  const a = part(rows[o + 19] / 255, 9.13, 0.37), b = part(rows[o + 19] / 255, 4.61, 0.83), villa = rows[o + 7] < 3 && r < 12.5;
  if (EE) {
    const windows = villa ? (a < 0.18 ? DRESS.sunburst : a < 0.36 ? DRESS.curled : a < 0.42 ? DRESS.shutters : a < 0.62 ? DRESS.pilasters : DRESS.plain) : a < 0.2 ? DRESS.pilasters : a < 0.34 ? DRESS.curled : DRESS.plain;
    return { windows, lace: windows === DRESS.sunburst || windows === DRESS.curled || villa && b < 0.25, knees: windows === DRESS.pilasters || b > 0.78, gallery: b > 0.6, colour: rows[o + 19] };
  }
  const windows = villa ? (a < 0.46 ? DRESS.sunburst : a < 0.7 ? DRESS.curled : a < 0.88 ? DRESS.shutters : DRESS.pilasters) : a < 0.48 ? DRESS.pilasters : a < 0.68 ? DRESS.curled : a < 0.8 ? DRESS.shutters : DRESS.plain;
  return { windows, lace: windows === DRESS.sunburst || windows === DRESS.curled || villa && b < 0.5, knees: windows === DRESS.pilasters || b > 0.6, gallery: b > 0.35, colour: rows[o + 19] };
}

function partsOf(world, s, D, rows, row0, H, out) {
  const { h, w0, w1, p0, e0, e1 } = H, o = (row0 + D.h32[h * 3 + 2]) * 32, rec = rows[o + 3];
  if (rec !== KIND.timber && rec !== KIND.stonetimber) return;
  const X = s.x0 + MID, Z = s.z0 + MID, y0 = D.h16[h * 4] * 0.01, pl = rows[o + 15] * 0.02, seed = rows[o + 19] / 255, d = wears(rows, o, H.r), trim = (rows[o + 4] << 16) | (rows[o + 5] << 8) | rows[o + 6];
  const add = (u, x, y, z, yaw, pitch, sx, sy, sz, col, solid = 0) => { out.push(U[u], x, y, z, yaw, pitch, sx, sy, sz, col, solid); };
  W.length = 0; RAKE.length = 0;
  let faces = 0;
  for (let w = w0; w < w1; w++) {
    const a = w * 7, b = w * 5, ax = X + D.w16[a] / SC, az = Z + D.w16[a + 1] / SC, dx = D.w16[a + 2] / SC - D.w16[a] / SC, dz = D.w16[a + 3] / SC - D.w16[a + 1] / SC, l = Math.sqrt(dx * dx + dz * dz) || 1;
    const v = { ax, az, L: l, ux: dx / l, uz: dz / l, top: D.w16[a + 4] * 0.01, foot: D.w16[a + 6] * 0.01, nc: D.w8[b], nf: Math.max(1, D.w8[b + 1]), door: D.w8[b + 2], style: D.w8[b + 3] };
    W.push(v);
    if (v.style & FRONT && !(v.style & DORMER)) faces++;
  }
  // ---- the eaves and the gables
  const E = D.e16;
  for (let e = e0; e < e1; e++) {
    const a = e * 13 + 1, ax = X + E[a + 6] / SC, ay = E[a + 7] / SC, az = Z + E[a + 8] / SC, bx = X + E[a + 9] / SC, by = E[a + 10] / SC, bz = Z + E[a + 11] / SC;
    const dx = bx - ax, dz = bz - az, run = Math.sqrt(dx * dx + dz * dz), rise = by - ay;
    if (run < 0.9) continue;
    const ux = dx / run, uz = dz / run, nx = -uz, nz = ux;
    if (frontAt((ax + bx) / 2, (az + bz) / 2, nx, nz)) continue;
    const reach = (ax - X - E[a] / SC) * nx + (az - Z - E[a + 2] / SC) * nz;
    if (Math.abs(rise) > run * 0.12) {
      const m = Math.max(1, Math.round(Math.sqrt(run * run + rise * rise) / 1.2)), k = 1 / m, l = Math.sqrt(run * run + rise * rise) / m / 1.2;
      for (let i = 0; i < m; i++) { const t = (i + 0.5) * k; add('barge', ax + dx * t + nx * 0.03, ay + rise * t, az + dz * t + nz * 0.03, Math.atan2(ux, uz), -Math.atan2(rise, run), 1, 1, l, trim); }
      RAKE.push([rise > 0 ? bx : ax, Math.max(ay, by), rise > 0 ? bz : az, nx, nz, Math.abs(rise) / run, run]);
      continue;
    }
    if (Math.abs(rise) > 0.1) continue;
    if (d.lace) { const m = Math.max(1, Math.round(run / 1.2)); for (let i = 0; i < m; i++) add('lace', ax + dx * (i + 0.5) / m - nx * 0.03, ay - 0.02, az + dz * (i + 0.5) / m - nz * 0.03, Math.atan2(nx, nz), 0, run / m / 1.2, 1, 1, trim); }
    if (d.knees && reach > 0.28 && run > 2) {
      const m = Math.max(1, Math.round((run - reach * 2) / 2.1)), k = Math.min(1.2, (reach - 0.04) / 0.6);
      for (let i = 0; i <= m; i++) { const t = (reach + 0.1 + (run - 2 * reach - 0.2) * i / m) / run; add('bracket', ax + dx * t - nx * reach, ay + 0.02, az + dz * t - nz * reach, Math.atan2(nx, nz), 0, 1, Math.max(0.75, k), k, trim); }
    }
  }
  // (two gable boards that meet: the king post between them)
  for (let i = 0; i < RAKE.length; i++) for (let j = i + 1; j < RAKE.length; j++) {
    const p = RAKE[i], q = RAKE[j];
    if (Math.abs(p[0] - q[0]) + Math.abs(p[2] - q[2]) > 0.5 || Math.abs(p[1] - q[1]) > 0.3 || p[3] * q[3] + p[4] * q[4] < 0.9) continue;
    const size = Math.min(1.25, Math.min(p[6], q[6]) / 1.9);
    if (size > 0.45) add('peak', p[0] + p[3] * 0.03, p[1], p[2] + p[4] * 0.03, Math.atan2(p[3], p[4]), 0, size, size * Math.min(1.5, (p[5] + q[5]) / 1.6), 1, trim);
  }
  if (eavesOnly) return;
  // ---- the walls
  for (const w of W) {
    if (w.style & DORMER || (w.style & 3) === FIREWALL || w.top < 1.9 || w.L < 1.2) continue;
    const nx = -w.uz, nz = w.ux, yaw = Math.atan2(nx, nz), sh = w.top / w.nf, n = w.nc, face = (w.style & FRONT) !== 0 || !faces;
    if (frontAt(w.ax + w.ux * w.L / 2, w.az + w.uz * w.L / 2, nx, nz)) continue;
    const at = (u, y, unit, sx, sy, sz, col, solid) => add(unit, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, 0, sx, sy, sz, col, solid);
    if (w.L > 2.4 && w.foot < 0.5 && w.top > 2.3) for (const u of [0.115, w.L - 0.115]) at(u, 0, 'corner', 1, (w.top - 0.02) / 3, 1, trim);
    if (!n || (w.style & 3) === WINDOWLESS || w.L <= 2 * EDGE) continue;
    const cw = (w.L - 2 * EDGE) / n, ow = Math.min(LOOK.w[rec], cw - 0.46), hh = Math.min(LOOK.h[rec], sh - LOOK.sill[rec] - 0.42), shop = (w.style & SHOP) !== 0;
    // (a head stands up to 0.9 m over its window, the shutters 0.65 m out to each side)
    const kind = !face || d.windows === DRESS.shutters && cw < ow + 1.4 ? DRESS.plain : d.windows, over = sh - LOOK.sill[rec] - hh, room = kind === DRESS.sunburst ? 0.92 : kind === DRESS.curled ? 0.52 : 0.36;
    let glass = -9;
    if (w.door < n) {
      const x = EDGE + (w.door + 0.5) * cw, wx = w.ax + w.ux * x, wz = w.az + w.uz * x, th = -Math.min(pl, 0.3), g = world.heightAt(wx + nx * 0.4, wz + nz * 0.4) - y0;
      const dh = Math.min(2.15, sh - 0.6), head = dh + Math.min(0.5, Math.max(0, sh - 0.55 - dh)), dw = Math.min(0.7, cw * 0.5 + 0.2);
      if (g < th + 0.5 && g > th - 2.2) {
        const own = veranda(world, seed, w.nf, wx, wz, nx, nz), leaf = DOOR[(d.colour >> 1) % DOOR.length];
        if (own && x > 1.5 && x < w.L - 1.5) { glass = x; at(x, th, 'veranda', 1, Math.min(1, Math.max(0.84, (sh + (w.nf > 1 ? 0.3 : 0) - th) / 3.35)), 1, trim, 1.65); }
        else if (own === null) { if (part(seed, 5.19, 0.7) >= 0.34 || x < 1.2 || x > w.L - 1.2) at(x, 0, 'doorway', dw / 0.7, Math.min(1, head / 2.65), 1, trim); at(x, 0, 'leaves', dw / 0.7, head / 2.65, 1, leaf); }
      }
    }
    // a gallery over the street or the garden, at the upper floor's middle window
    const mid = n >> 1, open = d.gallery && face && w.nf === 2 && n > 2 && n < 8 && w.L > 6 && w.door !== mid && sh > 2.6 && w.top - sh > 2.5 ? mid : -1;
    if (open >= 0) at(EDGE + (open + 0.5) * cw, sh + 0.06, 'gallery', Math.min(1, (cw + 0.5) / 2.5), Math.min(1.1, (w.top - sh - 0.3) / 2.95), 1, trim);
    for (let i = 0; i < n; i++) {
      const x = EDGE + (i + 0.5) * cw;
      if (i === w.door || further(i, w.door, n, w.style, rec, cw) || ow < 0.4 || hh < 0.5) continue;
      if ((w.style & 3) === SPARSE && hash(i + 31, rows[o + 19] * 3 + n) % 16 < 4) continue;                 // (as houses.js leaves them out)
      for (let j = shop ? 1 : 0; j < w.nf; j++) {
        if (j === 0 && Math.abs(x - glass) < 1.35 + ow / 2 || i === open && j === 1) continue;
        const k = j === w.nf - 1 && over < room || j > 0 && kind === DRESS.sunburst && w.nf > 2 ? DRESS.plain : kind;
        at(x, j * sh + LOOK.sill[rec], k === DRESS.shutters ? 'plain' : UNITS[k][0], ow / 1.02, hh / 1.62, 1, trim);
        if (k === DRESS.shutters) at(x, j * sh + LOOK.sill[rec], 'shutters', ow / 1.02, hh / 1.62, 1, SHUTTER[d.colour % SHUTTER.length]);
      }
    }
  }
}

// houses: what houses.js's builder keeps of the squares (`houses` of createTartuHouses)
export function createTimber(scene, world, houses, { phone = false, shadows = true, send = null } = {}) {
  eavesOnly = EE && phone;
  return createPartCopies(scene, world, {
    units: UNITS, fars: true, url: '/data/riga/bake/timber', name: 'carved timber', phone, shadows, send,
    index: (s) => squareHouses(houses, s),
    items(I, h, s, out) { partsOf(world, s, I.D, houses.rows(), I.row0, h, out); },
  });
}
