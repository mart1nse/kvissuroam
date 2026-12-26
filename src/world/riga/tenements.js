// The fronts of Riga's tenements near the car (24 Dec 2026, Martin: "go for full realism with blender in terms again of facades, colors, shapes"): masks,
// shells and keystones over the windows, garlands, pilasters, ribbons, bracketed cornices, iron balconies, great doorways, arched shop fronts, and
// what crowns their gables and turrets. One set of 22 parts made in Blender (tools/riga/blender/tenement.py), copies of them on the houses of the
// kind `classic` within some 50 to 200 m (src/world/partkit.js); the oriels, gables and turrets themselves are the houses' own walls and are
// seen from any distance (tools/riga/tenements.py, src/world/tartu/houses.js). dress.js says what a front wears. Nothing of it is met by a car.
import { createPartCopies } from '../partkit.js';
import { EDGE, FACET, FRONT, KIND, LOOK, SHOP, SPARSE, FIREWALL, WINDOWLESS, DORMER, further } from '../tartu/houses.js';
import { squareHouses } from '../tartu/houseparts.js';
import { frontAt } from '../houseskin.js';
import { HEAD, ORDER, PIECE, coversOf, covered, dress, headOf, ungated } from './dress.js';

// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone (0: none there), whether it casts
const UNITS = [
  ['finial', 260, 40, 110, 12, false], ['urn', 160, 90, 0, 0, false], ['sun', 200, 40, 110, 12, false], ['corbel', 90, 60, 0, 0, false], ['rail', 180, 60, 100, 16, false], ['ball', 160, 60, 0, 0, false], ['vane', 200, 20, 0, 0, false],
  ['arch', 75, 160, 0, 0, false], ['key', 65, 240, 0, 0, false], ['mask', 75, 130, 0, 0, false], ['swag', 60, 150, 0, 0, false], ['pilaster', 80, 90, 0, 0, false], ['drop', 80, 90, 0, 0, false],
  ['bracket', 130, 150, 0, 0, true], ['balcony', 150, 90, 90, 24, true], ['portal', 90, 30, 0, 0, true], ['shoparch', 75, 80, 0, 0, false], ['jframe', 46, 300, 0, 0, false],
  ['surround', 46, 300, 0, 0, false], ['hood', 70, 140, 0, 0, false], ['pediment', 70, 90, 0, 0, false], ['cornice', 110, 60, 0, 0, false],
];
const U = Object.fromEntries(UNITS.map(([n], k) => [n, k]));
const HEADS = [null, 'hood', 'pediment', 'arch', 'key', 'mask'];
const SC = 80, MID = 320, TOP = 4;                // (a corner's figures: 1.25 cm from the square's middle; no frame over the fourth storey: its paint shows the same from the street)
const W = [], C = [];

function frontsOf(world, s, D, rows, row0, H, out) {
  const { h, w0, w1, p0 } = H, o = (row0 + D.h32[h * 3 + 2]) * 32;
  if (rows[o + 3] !== KIND.classic || (rows[o + 27] & 7) === ORDER.church) return;
  const X = s.x0 + MID, Z = s.z0 + MID, y0 = D.h16[h * 4] * 0.01, pl = rows[o + 15] * 0.02, d = dress(rows, o);
  const rgb = (a) => (rows[o + a] << 16) | (rows[o + a + 1] << 8) | rows[o + a + 2];
  const base = rgb(0), trim = rgb(4), COL = [trim, base, rgb(8), rgb(24)];
  const add = (u, x, y, z, yaw, sx, sy, sz, col) => { out.push(U[u], x, y, z, yaw, 0, sx, sy, sz, col, 0); };
  // ---- what tenements.py has set: finials, urns, the balcony on an oriel, a gable's ornament
  for (let i = H.m0; i < H.m1; i++) {
    const a = i * 13 + 1, E = D.m16;
    out.push(D.m8[i] - FACET, X + E[a] / SC, E[a + 1] / SC, Z + E[a + 2] / SC, E[a + 3] / 1000, 0, E[a + 4] * 0.01, E[a + 5] * 0.01, E[a + 6] * 0.01, E[a + 7] < 0 ? -1 : COL[E[a + 7]], 0);
  }
  W.length = 0;
  for (let w = w0, p = p0; w < w1; p += D.w8[w * 5 + 4], w++) {
    const a = w * 7, b = w * 5, np = D.w8[b + 4], ax = X + D.w16[a] / SC, az = Z + D.w16[a + 1] / SC, dx = D.w16[a + 2] / SC - D.w16[a] / SC, dz = D.w16[a + 3] / SC - D.w16[a + 1] / SC, l = Math.sqrt(dx * dx + dz * dz) || 1;
    let level = true;
    for (let i = 0; i < np; i++) if (Math.abs(D.pts[(p + i) * 2 + 1] - D.w16[a + 4]) > 12) level = false;
    W.push({ ax, az, L: l, ux: dx / l, uz: dz / l, top: D.w16[a + 4] * 0.01, foot: D.w16[a + 6] * 0.01, nc: D.w8[b], nf: Math.max(1, D.w8[b + 1]), door: D.w8[b + 2], style: D.w8[b + 3], level });
  }
  for (let q = 0; q < W.length; q++) {
    const w = W[q], piece = (w.style & PIECE) === PIECE, kind = w.style & 3, nx = -w.uz, nz = w.ux, yaw = Math.atan2(nx, nz);
    if (w.style & DORMER || kind === FIREWALL || w.top < 2.5 || w.L < 1 || !piece && !(w.style & FRONT)) continue;
    if (piece && (w.top - w.foot < 1 || !w.nc)) continue;
    if (frontAt(w.ax + w.ux * w.L / 2, w.az + w.uz * w.L / 2, nx, nz)) continue;
    const at = (u, y, unit, sx, sy, sz, col) => add(unit, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, sx, sy, sz, col);
    const sh = w.top / w.nf, n = w.nc, edge = piece ? 0.14 : EDGE, cw = n ? (w.L - 2 * edge) / n : 9, ow = Math.min(LOOK.w[KIND.classic], cw - 0.46), hh = Math.min(LOOK.h[KIND.classic], sh - LOOK.sill[KIND.classic] - 0.42);
    coversOf(W, w, C);
    if (!piece) {
      // ---- the cornice, the pilasters at both ends, the ribbons between the windows
      if (w.level && d.crown && w.L > 2.4) {
        if (d.crown === 2 && w.nf > 2) { const m = Math.max(1, Math.round(w.L / 2.6)), l = w.L / m; for (let i = 0; i < m; i++) if (!covered(C, (i + 0.5) * l, l * 0.4, w.top - 0.6, w.top)) at((i + 0.5) * l, w.top, 'bracket', l / 2.6, 1, 1, trim); }
        else at(w.L / 2, w.top - 0.02, 'cornice', w.L, Math.min(1, w.top / 6), 1, trim);
      }
      if (d.pilasters && w.L > 7 && w.nf > 2) for (const u of [0.275, w.L - 0.275]) for (let j = 1; j < Math.min(w.nf, 5); j++) if (!covered(C, u, 0.3, j * sh, j * sh + sh)) at(u, j * sh + 0.03, 'pilaster', 1, (sh - 0.06 - (j === w.nf - 1 ? 0.55 : 0)) / 3.9, 1, trim);
      if (d.bands && n > 1 && w.nf > 3) for (let k = 1; k < n; k++) if ((k + d.shift) % d.each === 0 && !covered(C, edge + k * cw, 0.35, w.top - 3, w.top)) at(edge + k * cw, w.top - 1.0, 'drop', 1, 1, 1, trim);
    }
    if (!n || kind === WINDOWLESS || !piece && w.L <= 2 * EDGE || ow < 0.6 || hh < 1) continue;
    const mid = n >> 1, shop = (w.style & SHOP) !== 0;
    for (let i = 0; i < n; i++) {
      const x = edge + (i + 0.5) * cw, two = !piece && further(i, w.door, n, w.style, KIND.classic, cw), door = !piece && (i === w.door || two);
      for (let j = piece ? Math.max(1, Math.round(w.foot / sh)) : 0; j < w.nf; j++) {
        const y = j * sh + LOOK.sill[KIND.classic];
        if (piece ? y + hh > w.top : covered(C, x, 0.7, j * sh + 0.3, j * sh + sh - 0.3)) continue;
        if (j === 0) {
          if (door) { if (!two && w.nf > 2 && w.L > 8 && x > 1.5 && x < w.L - 1.5) { const dh = Math.min(2.15, sh - 0.6), th = -Math.min(pl, 0.3); at(x, th, 'portal', Math.min(0.7, cw * 0.5 + 0.2) / 0.7, (dh + Math.min(0.75, Math.max(0, sh - 0.55 - dh)) - th) / 2.9, 1, trim); } continue; }
          if (shop) { const sw = Math.min(cw * 0.5 - 0.3, 1.05); if (d.arches && sw > 0.55) at(x, 0, 'shoparch', sw, Math.min(sh - 0.62, 2.75) / 2.75, 1, trim); continue; }
        }
        if (d.hatch && i === mid && !piece && n > 2 && n < 8 && n % 2) continue;                 // (a loading hatch: the paint has it)
        const head = headOf(d, j, w.nf);
        if (d.frame && j < TOP) at(x, y, d.frame === 2 ? 'jframe' : 'surround', ow / 1.12, hh / 1.95, 1, trim);
        if (head && j < TOP + 1) at(x, y + hh + (head === HEAD.hood || head === HEAD.pediment ? 0.17 : d.frame === 1 ? 0.12 : 0.1), HEADS[head], ow / 1.12, 1, 1, trim);
        if (d.swag && j === d.swag && !piece && (sh > 4 || headOf(d, j - 1, w.nf) === HEAD.none || headOf(d, j - 1, w.nf) === HEAD.key)) at(x, y - 0.36, 'swag', Math.min(1, ow / 1.12), 1, 1, trim);
        // iron balconies: at the middle windows, or at the last but one from each end
        if (!piece && j > 0 && j <= d.balconies && n > 2 && cw > 1.9 && !(w.door === i && j === 1 && w.nf > 2) && (d.s3 > 0.5 && n > 4 ? i === 1 || i === n - 2 : i === mid) && !covered(C, x, 1.2, j * sh - 0.9, j * sh + 1.2)) at(x, j * sh + 0.08, 'balcony', Math.min(1, (cw + 0.1) / 2.4), 1, 1, trim);
      }
    }
  }
}

// houses: what houses.js's builder keeps of the squares (`houses` of createTartuHouses)
export function createTenements(scene, world, houses, { phone = false, shadows = true, send = null } = {}) {
  const index = (s) => {
    const I = squareHouses(houses, s);
    if (I?.D && I.D.marks !== undefined) {
      const D = I.D, a = new Int32Array(D.houses + 1).fill(-1);
      for (let i = D.marks - 1; i >= 0; i--) a[D.m16[i * 13]] = i;
      a[D.houses] = D.marks;
      for (let h = D.houses - 1; h >= 0; h--) if (a[h] < 0) a[h] = a[h + 1];
      for (const q of I.l) { q.m0 = a[q.h]; q.m1 = a[q.h + 1]; }
    } else if (I) for (const q of I.l) q.m0 = q.m1 = 0;
    return I;
  };
  return createPartCopies(scene, world, {
    units: UNITS, fars: true, url: '/data/riga/bake/tenement', name: 'riga tenement', phone, shadows, index, send,
    items(I, h, s, out) { frontsOf(world, s, I.D, houses.rows(), I.row0, h, out); ungated(h, out); },
  });
}
