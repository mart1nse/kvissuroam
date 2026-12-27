// The parts of the houses of Tartu's centre and Karlova, made once in Blender (tools/tartu/blender/houseparts.py) and set on
// the houses near the car, only on ?city=tartu&fin=1 (22 Dec 2026, Martin: "perhaps try the city centre streets and houses ...
// also do karlova aswell"): the boards and cornices round Karlova's windows, the belts between its floors, its door frames and
// the tin roofs over some doors; the old town's plaster frames, hoods and pediments, portals, gateways' stone arches, string
// courses and eaves' mouldings, a balcony here and there, lanterns, hanging signs, awnings; gutters, rain pipes, chimney
// heads, a ladder up a roof. Where a window, a door or an eave is comes from the square's file and the rules the walls are
// drawn by (houses.js), so a part stands on its painted self; past its reach the paint is what is seen.
// Copies and filling: src/world/partkit.js. Only a garden porch is known to the world (a car stops at it), so within 45 m of the
// Toomemägi lap no house has one: nothing there may stand that did not when its records were driven (tools/toome-parity.mjs).
import { WALLS, wallsOf } from '../housewalls.js';
import { createPartCopies } from '../partkit.js';
import { KIND, LOOK, EDGE, PLATE, FRAMED, CANOPY, RAIL, WINDOWLESS, SPARSE, FIREWALL, SHOP, DORMER, FRONT, hash, further } from './houses.js';
import { SURFACE } from '../data.js';
import { frontAt, frontsCount } from '../houseskin.js';
import { kitFronts } from '../relief.js';
import { parts } from '../../cities/parts.js';
import { CITY, EE_MORE, NEW_PREVIEW, RAPLA, RIGA, TARTU } from '../../city.js';
import { GLOW, LAMP, ROOMS } from '../rooms.js';
import { PIECE, ungated } from '../riga/dress.js';
import { bareTo } from './bare.js';
import { inDoorway } from './hollow.js';
import TRACK from '../../race/track.json';
import STAGE from '../../race/raadi.json';
import DRAG from '../../race/dragpath.json';
import ERMLAND from '../../race/ermland.json';

// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone (0: none there), whether it casts
const UNITS = [
  ['casing', 60, 460, 0, 0, false], ['casingGable', 60, 260, 0, 0, false], ['surround', 60, 460, 0, 0, false], ['hood', 80, 200, 0, 0, false], ['pediment', 80, 110, 0, 0, false],
  ['doorcase', 80, 80, 0, 0, false], ['tinroof', 130, 50, 80, 16, true], ['glassroof', 130, 30, 80, 12, true], ['portal', 90, 50, 0, 0, false], ['gatearch', 110, 24, 0, 0, false],
  ['step', 70, 200, 0, 0, false], ['porch', 150, 40, 90, 14, true], ['belt', 100, 200, 0, 0, false], ['cornice', 130, 120, 0, 0, false], ['string', 100, 100, 0, 0, false],
  ['balcony', 160, 24, 100, 10, true], ['balcSolid', 190, 160, 110, 50, true], ['balcRail', 160, 90, 100, 30, true], ['lantern', 90, 40, 0, 0, false], ['sign', 110, 40, 60, 12, true],
  ['awning', 140, 60, 80, 20, true], ['gutter', 90, 260, 0, 0, false], ['pipe', 90, 200, 0, 0, false], ['pipetop', 60, 150, 0, 0, false], ['pipeshoe', 45, 110, 0, 0, false],
  ['ladder', 110, 110, 0, 0, false], ['cap', 120, 90, 0, 0, false], ['stack', 140, 170, 0, 0, false],
  // (the new houses': a roof over the door, a railing, sills, the box round a window, a lamp, a heat pump, a steel chimney)
  ['slab', 110, 60, 70, 16, true], ['rail', 90, 80, 0, 0, false], ['sill', 50, 360, 0, 0, false], ['shelf', 110, 60, 0, 0, true], ['fin', 110, 60, 0, 0, true], ['updown', 60, 60, 0, 0, false],
  ['pump', 90, 40, 0, 0, false], ['flue', 140, 60, 0, 0, false],
];
const U = Object.fromEntries(UNITS.map(([n], k) => [n, k]));
const PIPE = [0x8d9195, 0x8d9195, 0x7a5f52, 0xd9d6cd, 0x5f6f62];
// (the balconies' sheets on Riga's panel estates, a colour a house: ochre, blue-grey, brick red, sand, grey, as at Imanta, Purvciems and Mezciems)
const ESTATE = [0xd9b45e, 0xccc9c2, 0x8fa9bb, 0xe0cf9c, 0xb9755c, 0xccc9c2, 0xa9b89a, 0xd7c7b0];
const CLOTH = [0xb06a72, 0x6c7fa0, 0x7f9a82, 0xb58b5a, 0x8a6f96];
const BOARD = [0x6f4b57, 0x44546f, 0x4f6a58, 0x8a5c3e, 0x5b4a72, 0x3d3f47];
const frac = (v) => v - Math.floor(v);
const fract7 = (v, a, b) => frac(v * a + b);
const LAP = TARTU ? [TRACK, STAGE, DRAG, ERMLAND].flatMap((t) => t.pts.filter((_, i) => i % 5 === 0)) : [];     // (Toomemägi, Majoraadi, the drag strip, the ERM jump's landing ground, a point some 10 m; Pärnu's circuit has no such house near it)
// (and Tallinn's Pirita-Kose lap, its houses recipes too since 27 Dec 2026: out of its own city's file, asked for when the first house is built)
let laps = null;
const byLap = (x, z) => { laps ||= LAP.length ? LAP : parts[CITY].lapSpots?.() || LAP; for (let i = 0; i < laps.length; i++) { const p = laps[i], a = p[0] - x, b = p[1] - z; if (a * a + b * b < 2500) return true; } return false; };
// A town whose wooden houses are carved (src/world/riga/timber.js): Riga, and Tartu, Tallinn and Pärnu with what came to them later (Martin, 26 Dec 2026, of the table's row 28; `&timber=0`
// without). There their windows and doors are left to those parts, on a phone in Estonia only what stands along the eaves is theirs.
export const TIMBER = RIGA || EE_MORE && !RAPLA && new URLSearchParams(location.search).get('timber') !== '0';
let cases = RIGA;
const SC = 80, MID = 320;                        // (a corner's figures: 1.25 cm from the square's middle, as in houses.js)

// A wooden house's glazed porch in a town of carved ones (src/world/riga/timber.js): true where its door opens on a garden, false where the porch of this file stands
// there, null where a street or a yard lies before the door (or a lap runs near: nothing solid is new there)
export function veranda(world, seed, nf, x, z, nx, nz) {
  if (byLap(x, z)) return null;
  if (nf > 2 || fract7(seed, 7.31, 0.13) <= 0.3 || world.surfaceAt(x + nx * 2.6, z + nz * 2.6) !== SURFACE.GRASS || world.surfaceAt(x + nx * 5, z + nz * 5) !== SURFACE.GRASS) return null;
  return fract7(seed, 3.77, 0.41) > 0.35;
}

// the granite steps from a door's threshold down to the ground before it; false where the door stands too high or in the ground
function stepsTo(world, at, out, w, y0, u, y, d, k) {
  const nx = -w.uz, nz = w.ux, x = w.ax + w.ux * u, z = w.az + w.uz * u, g = world.heightAt(x + nx * (d + 0.4), z + nz * (d + 0.4)) - y0;
  if (g > y + 0.5 || g < y - 2.2) return false;
  // (a race course laid along a house's foot: `world.noSteps(x, z)` says where none may come down, src/world/hel/thunder.js; the door stays)
  if (world.noSteps) { const e = d + 0.4 + 0.31 * Math.max(0, Math.ceil((y - g) / 0.16)); if (world.noSteps(x + nx * e, z + nz * e)) return true; }
  let v = d, t = y;
  for (let q = 0; q < 12 && t > world.heightAt(x + nx * (v + 0.25), z + nz * (v + 0.25)) - y0 + 0.05; q++) { at(u, t, 'step', k, 1, 1, -1); const i = out.length - 11; out[i + 1] += nx * v; out[i + 3] += nz * v; v += 0.31; t -= 0.16; }
  return true;
}

// ------------------------------------------------------------------ what one house has
// Walls of the house at hand, filled again (each its place, its way, its windows)
const W = [];
function partsOf(world, s, D, rows, row0, H, out) {
  const { h, w0, w1, p0, e0, e1, c0, c1 } = H, o = (row0 + D.h32[h * 3 + 2]) * 32, rec = rows[o + 3];
  if (rec === KIND.shed || rec === KIND.hall) return;
  const X = s.x0 + MID, Z = s.z0 + MID, y0 = D.h16[h * 4] * 0.01, sd = rows[o + 19], seed = sd / 255, pl = rows[o + 15] * 0.02;
  const s7 = fract7(seed, 7.31, 0.13), s3 = fract7(seed, 3.77, 0.41), s5 = fract7(seed, 5.19, 0.7);
  const rgb = (a, k = 1) => (Math.round(rows[o + a] * k) << 16) | (Math.round(rows[o + a + 1] * k) << 8) | Math.round(rows[o + a + 2] * k);
  const base = rgb(0), trim = rgb(4), old = rec >= KIND.timber && rec <= KIND.stonetimber, carved = cases && old && rec !== KIND.cottage, classic = rec === KIND.classic, flats = rec === KIND.block || rec === KIND.silicate || rec === KIND.element;
  const pipeCol = rec === KIND.funkis ? rgb(24) : PIPE[sd % PIPE.length];
  const add = (u, x, y, z, yaw, pitch, sx, sy, sz, col, solid = 0) => { if (!inDoorway(x, y, z)) out.push(U[u], x, y, z, yaw, pitch, sx, sy, sz, col, solid); };
  W.length = 0;
  for (let w = w0, p = p0; w < w1; p += D.w8[w * 5 + 4], w++) {
    const a = w * 7, b = w * 5, np = D.w8[b + 4], style = D.w8[b + 3];
    const ax = X + D.w16[a] / SC, az = Z + D.w16[a + 1] / SC, dx = D.w16[a + 2] / SC - D.w16[a] / SC, dz = D.w16[a + 3] / SC - D.w16[a + 1] / SC, l = Math.hypot(dx, dz) || 1;
    let level = true;
    for (let i = 0; i < np; i++) if (Math.abs(D.pts[(p + i) * 2 + 1] - D.w16[a + 4]) > 12) level = false;
    W.push({ ax, az, lc: D.pts[(p + np - 1) * 2] || 1, L: l, ux: dx / l, uz: dz / l, top: D.w16[a + 4] * 0.01, foot: D.w16[a + 6] * 0.01, nc: D.w8[b], nf: Math.max(1, D.w8[b + 1]), door: D.w8[b + 2], style, level, bare: NEW_PREVIEW && bareTo(ax, az, ax + dx, az + dz) > y0 + D.w16[a + 4] * 0.01 - 2 });       // (bare: a landmark's own front stands in its place, bare.js)
  }
  // how far a moulding goes on past a wall's end: round the house's own corner, not into a neighbour
  const past = (w, end) => {
    const x = w.ax + (end ? w.ux * w.L : 0), z = w.az + (end ? w.uz * w.L : 0);
    for (const v of W) {
      if (v === w || v.style & DORMER || v.top < w.top - 1) continue;
      const vx = end ? v.ax : v.ax + v.ux * v.L, vz = end ? v.az : v.az + v.uz * v.L;
      if (Math.abs(vx - x) + Math.abs(vz - z) < 0.5) { const c = w.ux * v.uz - w.uz * v.ux; if (end ? c > 0.3 : c < -0.3) return true; }
    }
    return false;
  };

  let climbs = null, hung = 0;
  const fun = rec === KIND.funkis;
  if (fun) {
    // a new house: what its plates ask for (tools/tartu/funkis.py), a heat pump by a wall no street sees, a steel chimney
    const metal = rgb(24), low = rows[o + 7] < 3;
    let cold = s5 < 0.75;
    for (let q = H.q0, w = w0; w < w1; w++) {
      const v = W[w - w0], nx = -v.uz, nz = v.ux, yaw = Math.atan2(nx, nz), from = q;
      const at = (u, y, unit, sx, sy, sz, col, solid) => add(unit, v.ax + v.ux * u, y0 + y, v.az + v.uz * u, yaw, 0, sx, sy, sz, col, solid);
      for (; q < H.q1 && D.p16[q * 5 + 4] === w; q++) {
        const a = D.p16[q * 5] * 0.01, b = D.p16[q * 5 + 1] * 0.01, lo = D.p16[q * 5 + 2] * 0.01, hi = D.p16[q * 5 + 3] * 0.01, code = D.p8[q * 2], what = code & 15, u = (a + b) / 2, l = b - a;
        if (frontAt(v.ax + v.ux * u, v.az + v.uz * u, nx, nz)) continue;
        if (what === PLATE.door) {
          stepsTo(world, at, out, v, y0, u, -Math.min(pl, 0.3), 0, (l + 0.5) / 1.7);
          if (code & CANOPY) at(u, hi + 0.14, 'slab', (l + 0.75) / 1.9, 1, 1, metal);
          const s = u + (u < v.L / 2 ? 1 : -1) * (l / 2 + 0.3);
          if (s > 0.2 && s < v.L - 0.2) at(s, 1.95, 'updown', 1, 1, 1, metal);
        } else if (what === PLATE.window || what === PLATE.slit || what === PLATE.glass) {
          if (code & FRAMED) {
            for (const y of [lo - 0.03, hi + 0.03]) at(u, y, 'shelf', l + 0.12, 1, 1, metal);
            for (const x of [a - 0.03, b + 0.03]) at(x, lo, 'fin', 1, hi - lo, 1, metal);
          } else if (lo > 0.4) at(u, lo, 'sill', l + 0.06, 1, 1, metal);
          if (code & RAIL) { if (low || l < 1.5) at(u, lo, 'rail', l + 0.12, 1, 1, -1); else at(u, lo - 0.04, 'balcRail', Math.min(1.1, (l + 0.9) / 3), 1, 1, base); }
        }
      }
      if (cold && low && !(v.style & (FRONT | DORMER)) && v.L > 3 && v.foot < 0.2 && !frontAt(v.ax + v.ux * v.L / 2, v.az + v.uz * v.L / 2, nx, nz)) {
        // (between its low windows, where there is room for a metre)
        for (let k = 0; k < 4 && cold; k++) {
          const u = 0.8 + (v.L - 1.6) * fract7(seed, 3 + k, 0.17 * k);
          let free = true;
          for (let i = from; i < q; i++) if ((D.p8[i * 2] & 15) !== PLATE.panel && D.p16[i * 5 + 2] < 110 && D.p16[i * 5] * 0.01 < u + 0.7 && D.p16[i * 5 + 1] * 0.01 > u - 0.7) free = false;
          const g = world.heightAt(v.ax + v.ux * u + nx * 0.4, v.az + v.uz * u + nz * 0.4) - y0;
          if (free && g > -1 && g < 0.4) { at(u, g, 'pump', 1, 1, 1, -1); cold = false; }
        }
      }
    }
  }
  for (const w of W) {
    if (fun || w.bare || w.style & DORMER || (w.style & 3) === FIREWALL || w.top < 1.9 || w.L < 1.2 || RIGA && (w.style & PIECE) === PIECE) continue;
    const nx = -w.uz, nz = w.ux, yaw = Math.atan2(nx, nz), sh = w.top / w.nf, kind = w.style & 3, face = (w.style & FRONT) !== 0, own = RIGA && classic && face;      // (own: what a Riga tenement wears is src/world/riga/tenements.js's)
    const at = (u, y, unit, sx, sy, sz, col, solid) => add(unit, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, 0, sx, sy, sz, col, solid);
    // (a light in this wall, for the pavement before it: src/world/alive.js)
    const lit = (u, y, win, wide, lamp, col = 0) => { if (ROOMS) out.push(GLOW, w.ax + w.ux * u, y0 + y, w.az + w.uz * u, yaw, win, sd * 977 + rec, wide, lamp, col, -w.lc); };
    // ---- mouldings along the wall (none where a place has painted the front by hand: the paint has its own, and
    // src/world/relief.js gives them depth)
    if (!frontAt(w.ax + w.ux * w.L / 2, w.az + w.uz * w.L / 2, nx, nz) && ((old && (rec !== KIND.stonetimber || w.nf > 1)) || (classic && face))) {
      const k = classic ? 0.24 : 0.07, a = past(w, false) ? k : 0, b = past(w, true) ? k : 0, l = w.L + a + b, u = (w.L + b - a) / 2;
      if (old) for (let j = 1; j < w.nf; j++) at(u, j * sh - 0.04, 'belt', l, 1, 1, trim);
      else {
        if (w.nf > 1) at(u, sh - 0.19, 'string', l, 1, 1, trim);
        if (w.level && !own) at(u, w.top - 0.02, 'cornice', l, Math.min(1, w.top / 6), 1, trim);
      }
    }
    const n = w.nc, bare = (u) => !frontAt(w.ax + w.ux * u, w.az + w.uz * u, nx, nz);
    if (!n || kind === WINDOWLESS || w.L <= 2 * EDGE) continue;
    const cw = (w.L - 2 * EDGE) / n;
    // an old town balcony over the street, on some houses, where no door stands under it
    const bal = classic && face && !own && w.nf > 1 && n >= 3 && sh > 3.3 && s7 > 0.66 && w.L > 7 && w.door !== n >> 1 && !(w.style & SHOP) ? n >> 1 : -1;
    if (bal >= 0 && bare(EDGE + (bal + 0.5) * cw)) at(EDGE + (bal + 0.5) * cw, sh + 0.06, 'balcony', Math.min(1, (cw - 0.1) / 2.5), 1, 1, trim);
    let signed = false;
    if (w.style & SHOP && w.nf > 1 && w.L > 4) lit(w.L / 2, sh, w.nf, w.L, LAMP.wall);
    for (let i = 0; i < n; i++) {
      const x = EDGE + (i + 0.5) * cw, two = further(i, w.door, n, w.style, rec, cw), door = i === w.door || two;
      if (!bare(x)) continue;
      if (door) {
        if (flats) lit(x, 0, 0, 1.5, LAMP.stairs);
        const gate = two && classic, th = -Math.min(pl, 0.3);
        const dh = gate ? Math.min(3.1, sh - 0.4) : Math.min(2.15, sh - 0.6), head = dh + (gate ? 0 : Math.min(classic ? 0.75 : 0.5, Math.max(0, sh - 0.55 - dh)));
        const dw = Math.min(gate ? Math.min(1.35, cw * 0.62) : flats ? 0.85 : old || classic ? 0.7 : 0.55, cw * 0.5 + 0.2);
        const wx = w.ax + w.ux * x, wz = w.az + w.uz * x, garden = world.surfaceAt(wx + nx * 2.6, wz + nz * 2.6) === SURFACE.GRASS && world.surfaceAt(wx + nx * 5, wz + nz * 5) === SURFACE.GRASS;
        if (gate) { at(x, 0, 'gatearch', dw / 1.35, dh / 3.1, 1, trim); continue; }
        const porch = garden && !classic && !flats && w.nf < 3 && s7 > 0.3 && !byLap(wx, wz);
        const glazed = porch && carved && x > 1.5 && x < w.L - 1.5 && veranda(world, seed, w.nf, wx, wz, nx, nz);
        if (!stepsTo(world, at, out, w, y0, x, th, glazed ? 1.72 : porch ? 1.35 : 0, dw / 0.7) || glazed) continue;
        if (porch && x > 1.3 && x < w.L - 1.3) at(x, th, 'porch', 1, Math.min(1, (sh - 0.1 - th) / 3.05), 1, old ? trim : 0xd8d2c6, 1.3);
        else if (old) {
          if (s5 < 0.34 && x > 1.2 && x < w.L - 1.2) at(x, head + 0.12, 'tinroof', 1, 1, 1, trim); else if (!carved) at(x, 0, 'doorcase', dw / 0.7, head / 2.65, 1, trim);
        } else if (classic) {
          if (!own || w.nf < 3) at(x, 0, 'portal', dw / 0.7, head / 2.9, 1, trim);
          if (s3 > 0.45) { const u = x + (i < n / 2 ? 1 : -1) * (dw + 0.55); if (u > 0.3 && u < w.L - 0.3) { at(u, 2.35, 'lantern', 1, 1, 1, -1); lit(u, 2.5, 0, 0, LAMP.lantern); } }
        } else if (rec !== KIND.modern && rec !== KIND.office && rec !== KIND.modernwood) at(x, head + 0.05, s3 > 0.5 || flats ? 'glassroof' : 'tinroof', flats ? 1.15 : 1, 1, 1, 0xcfc9bd);
        continue;
      }
      const shop = (w.style & SHOP) !== 0;
      if (shop) {
        const y1 = Math.min(sh - 0.62, 2.75), wd = classic || old ? Math.min(cw * 0.5 - 0.3, 1.05) : cw * 0.5 - 0.16;
        lit(x, 0.4, i, wd * 2, LAMP.shop);
        if (s5 > 0.62 && wd > 0.5) at(x, y1 + 0.16 - 2.95, 'awning', (wd * 2 + 0.24) / 3, 1, 1, CLOTH[sd % CLOTH.length]);
        else if ((!ROOMS || RIGA) && !signed && hung < 2 && w.L > 4) { signed = true; hung++; at(s3 > 0.5 ? 0.42 : w.L - 0.42, Math.min(3.35, sh - 0.25), 'sign', 1, 1, 1, BOARD[(sd >> 2) % BOARD.length]); }
      }
      if (kind === SPARSE && hash(i + 31, sd * 3 + n) % 16 < (old ? 4 : 3)) continue;
      const ow = Math.min(LOOK.w[rec], cw - 0.46), hh = Math.min(LOOK.h[rec], sh - LOOK.sill[rec] - 0.42);
      if (ow < 0.4 || hh < 0.5) continue;
      if (!shop) lit(x, LOOK.sill[rec], i, ow, rec === KIND.office ? LAMP.office : LAMP.home);
      for (let j = shop ? 1 : 0; j < w.nf; j++) {
        const y = j * sh + LOOK.sill[rec];
        if (carved) continue;                                    // (src/world/riga/timber.js's)
        if (old) at(x, y, s3 > 0.6 ? 'casingGable' : 'casing', ow / 1.02, hh / 1.62, 1, trim);
        else if ((classic && face && !own) || rec === KIND.redbrick) {
          at(x, y, 'surround', ow / 1.12, hh / 1.95, 1, classic ? trim : rgb(0, 0.86));
          if (classic && (j === 1 || w.nf === 1) && s7 > 0.3 && i !== bal) at(x, y + hh + 0.17, s5 > 0.55 ? 'pediment' : 'hood', ow / 1.12, 1, 1, trim);
        }
        if ((rec === KIND.element || rec === KIND.silicate) && j > 0 && w.nf > 2 && w.door === 255 && n > 3 && w.L > 14 && (i + (sd & 1)) % 2 === 0) at(x, j * sh, 'balcSolid', (cw - 0.24) / 3, sh / 2.8, 1, rec === KIND.element ? (RIGA ? ESTATE[sd % ESTATE.length] : 0xccc9c2) : base);
        else if (RIGA && rec === KIND.element && j > 0 && w.nf > 4 && w.door !== 255 && n > 6 && i !== w.door && !further(i, w.door, n, w.style, rec, cw) && (i + (sd & 3)) % 5 === 2) at(x, j * sh, 'balcSolid', (cw - 0.24) / 3, sh / 2.8, 1, ESTATE[sd % ESTATE.length]);
        // (the stepped towers of the 1980s, series 602 and 119: a stack on every step of the front)
        else if (RIGA && rec === KIND.element && j > 0 && w.nf > 6 && (w.door === 255 ? n > 1 && w.L > 4.5 && w.L < 10.5 && i === (sd & 1 ? 0 : n - 1) : n > 3 && n < 7 && i === (w.door > n / 2 ? 0 : n - 1))) at(x, j * sh, 'balcSolid', Math.min(1.1, (cw - 0.24) / 3), sh / 2.8, 1, ESTATE[sd % ESTATE.length]);
        else if (rec === KIND.block && j > 0 && w.nf > 2 && w.door !== 255 && n > 4 && i !== w.door && (i === 1 || i === n - 2)) at(x, j * sh, 'balcRail', Math.min(1, (cw - 0.2) / 3), 1, 1, base);
      }
    }
  }

  // ---- which of its walls something climbs (src/world/housewalls.js): old brick and stone, the bare gables most, never a shop front or one painted by hand
  if (WALLS.grown && !fun) wallsOf(H.x, H.z, y0, W, (w) => (w.bare || w.style & (DORMER | SHOP) || w.foot > 0.6 || frontAt(w.ax + w.ux * w.L / 2, w.az + w.uz * w.L / 2, -w.uz, w.ux) ? 0
    : (rec === KIND.redbrick ? 0.32 : classic ? (w.style & FRONT ? 0.05 : 0.13) : rec === KIND.stonetimber || rec === KIND.plaster ? 0.1 : rec === KIND.silicate ? 0.04 : 0) * (!w.nc || (w.style & 3) === WINDOWLESS || (w.style & 3) === FIREWALL ? 2 : 1)), (w, h) => {
    const n = w.nc, cw = (w.L - 2 * EDGE) / (n || 1), sh = w.top / w.nf, ow = Math.min(LOOK.w[rec], cw - 0.46), hh = Math.min(LOOK.h[rec], sh - LOOK.sill[rec] - 0.42);
    if (!n || (w.style & 3) === WINDOWLESS || (w.style & 3) === FIREWALL) return;
    for (let i = 0; i < n; i++) {
      const x = EDGE + (i + 0.5) * cw, door = i === w.door || further(i, w.door, n, w.style, rec, cw);
      if (door) h.push(x - 1.1, x + 1.1, -2, Math.min(sh, 3.4));
      for (let j = door ? 1 : 0; j < w.nf; j++) h.push(x - ow / 2 - 0.05, x + ow / 2 + 0.05, j * sh + LOOK.sill[rec] - 0.05, j * sh + LOOK.sill[rec] + hh + 0.1);
    }
  });

  // ---- the eaves: gutters, rain pipes, the ladder
  const E = D.e16, ends = [];
  for (let e = e0; e < e1; e++) {
    const a = e * 13 + 1;
    if (Math.abs(E[a + 1] - E[a + 4]) > 5) continue;               // (a gable's edge runs up)
    const ax = X + E[a + 6] / SC, az = Z + E[a + 8] / SC, dx = (E[a + 9] - E[a + 6]) / SC, dz = (E[a + 11] - E[a + 8]) / SC, L = Math.hypot(dx, dz);
    if (L < 1.6) continue;
    const ux = dx / L, uz = dz / L, nx = -uz, nz = ux, yaw = Math.atan2(nx, nz), y = E[a + 7] / SC;
    const reach = (ax - (X + E[a] / SC)) * nx + (az - (Z + E[a + 2] / SC)) * nz, rise = (E[a + 1] - E[a + 7]) / SC;
    if (reach < -0.05 || reach > 1.4) continue;
    ends.push({ ax, az, ux, uz, nx, nz, L, y, yaw, reach, k: reach > 0.08 ? rise / reach : 0 });
    add('gutter', ax + ux * L / 2, y - 0.04, az + uz * L / 2, yaw, 0, L, 1, 1, pipeCol);
  }
  for (const b of ends) {
    for (let e = 0; e < 2; e++) {
      if (b.L < 13 && e === (sd >> 2 & 1)) continue;
      const x1 = b.ax + (e ? b.ux * b.L : 0), z1 = b.az + (e ? b.uz * b.L : 0);
      if (ends.some((q) => q !== b && q.ux * b.ux + q.uz * b.uz > 0.98 && Math.hypot((e ? q.ax : q.ax + q.ux * q.L) - x1, (e ? q.az : q.az + q.uz * q.L) - z1) < 1.2)) continue;
      const q = e ? b.L - Math.min(0.75, b.reach + 0.28) : Math.min(0.75, b.reach + 0.28), x = b.ax + b.ux * q - b.nx * b.reach, z = b.az + b.uz * q - b.nz * b.reach;
      const g = world.heightAt(x + b.nx * 0.2, z + b.nz * 0.2), k = (Math.max(0.1, b.reach) + 0.04) / 1, len = b.y - 0.55 - g - 0.5;
      // (only where the house's own wall stands under this end, down to the ground)
      if (len < 1.2 || !W.some((w) => w.ux * b.ux + w.uz * b.uz > 0.98 && w.foot < 0.4 && Math.abs((x - w.ax) * b.nx + (z - w.az) * b.nz) < 0.25 && (x - w.ax) * w.ux + (z - w.az) * w.uz > -0.1 && (x - w.ax) * w.ux + (z - w.az) * w.uz < w.L + 0.1)) continue;
      if (frontAt(x, z, b.nx, b.nz, true)) continue;
      add('pipetop', x, b.y - 0.05, z, b.yaw, 0, 1, 1, k, pipeCol);
      add('pipe', x, g + 0.5, z, b.yaw, 0, 1, len, 1, pipeCol);
      add('pipeshoe', x, g, z, b.yaw, 0, 1, 1, 1, pipeCol);
    }
    if (!climbs || b.L > climbs.L) climbs = b;
  }

  // ---- chimneys' heads, and up to one of them a ladder
  const C = D.c16;
  let first = null;
  for (let c = c0; c < c1; c++) {
    const a = c * 8, x = X + C[a + 1] / SC, z = Z + C[a + 2] / SC, y = y0 + C[a + 4] * 0.01;
    first ||= [x, z];
    if (rec === KIND.modern || rec === KIND.modernwood || rec === KIND.office) continue;
    if (fun) { add('flue', x, y, z, 0, 0, 1, 1, 1, -1); continue; }
    const brick = s5 < 0.62;
    if (brick || sd & 1) add(brick ? 'stack' : 'cap', x, y, z, C[a + 7] / 1000, 0, C[a + 5] * 0.02 / 0.8, 1, C[a + 6] * 0.02 / 0.6, -1);
  }
  if (climbs && first && climbs.k > 0.35 && (old || rec === KIND.plaster) && s3 > 0.35) {
    const b = climbs, u = (first[0] - b.ax) * b.ux + (first[1] - b.az) * b.uz, v = -((first[0] - b.ax) * b.nx + (first[1] - b.az) * b.nz);
    if (u > 1 && u < b.L - 1 && v > 1.4 && v < 9) {
      const f = Math.atan(b.k), run = (v - 0.6) / Math.cos(f), m = Math.max(1, Math.round(run / 2.4)), dl = run / m, off = u + (u > b.L / 2 ? -0.75 : 0.75);
      for (let i = 0; i < m; i++) {
        const t = 0.15 + i * dl, cx = Math.cos(f) * t, cy = Math.sin(f) * t;
        add('ladder', b.ax + b.ux * off - b.nx * cx, b.y + cy, b.az + b.uz * off - b.nz * cx, b.yaw, f - Math.PI / 2, 1, dl / 2.4, 1, -1);
      }
    }
  }
}

// ------------------------------------------------------------------ what the game asks for
// a square's houses, each with where its walls, eaves, chimneys and plates begin; null while it cannot say yet (Riga's fronts ask it too)
export function squareHouses(houses, s) {
  const key = `${s.sx}_${s.sz}`, f = houses.has(key) ? houses.ask(key) : null;
  if (!f) return { l: [] };
  if (!f.done || (f.D && !f.own)) return null;
  const D = f.D, l = [];
  if (!D) return { l };
  // the walls, eaves and chimneys of a house stand together in the file
  const first = (n, of) => { const a = new Int32Array(D.houses + 1).fill(-1); for (let i = n - 1; i >= 0; i--) a[of(i)] = i; a[D.houses] = n; for (let h = D.houses - 1; h >= 0; h--) if (a[h] < 0) a[h] = a[h + 1]; return a; };
  const fw = first(D.walls, (i) => D.w16[i * 7 + 5]), fe = first(D.eaves, (i) => D.e16[i * 13]), fc = first(D.chims, (i) => D.c16[i * 8]), fq = first(D.plates, (i) => D.w16[D.p16[i * 5 + 4] * 7 + 5]);
  const pt = new Int32Array(D.walls + 1);
  for (let w = 0; w < D.walls; w++) pt[w + 1] = pt[w] + D.w8[w * 5 + 4];
  for (let h = 0; h < D.houses; h++) {
    if (f.own[h] || fw[h] === fw[h + 1]) continue;
    const x = s.x0 + D.h16[h * 4 + 2] * 0.05, z = s.z0 + D.h16[h * 4 + 3] * 0.05;
    let r = 0;
    for (let w = fw[h]; w < fw[h + 1]; w++) r = Math.max(r, Math.hypot(s.x0 + MID + D.w16[w * 7] / SC - x, s.z0 + MID + D.w16[w * 7 + 1] / SC - z));
    l.push({ x, z, r, h, w0: fw[h], w1: fw[h + 1], p0: pt[fw[h]], e0: fe[h], e1: fe[h + 1], c0: fc[h], c1: fc[h + 1], q0: fq[h], q1: fq[h + 1] });
  }
  return { l, D, row0: houses.first[key] };
}

// houses: what houses.js's builder keeps of the squares (`houses` of createTartuHouses)
export function createTartuParts(scene, world, houses, { phone = false, shadows = true, send = null } = {}) {
  cases = RIGA || TIMBER && !phone;
  // a front painted by hand: the frames and hoods of its painted windows (src/world/relief.js)
  const painted = (h, out) => {
    for (const w of h.front.wins) {
      out.push(U.surround, w.x, w.y, w.z, h.front.yaw, 0, w.w / 1.12, w.h / 1.95, 1, w.col, 0);
      if (w.hood) out.push(U.hood, w.x, w.y + w.h + 0.17 * w.h / 1.95, w.z, h.front.yaw, 0, w.w / 1.12, 1, 1, w.col, 0);
    }
  };
  function index(s) {
    const I = own(s), size = world.meta.sector.size;
    if (I) for (const f of kitFronts) if (f.x >= s.x0 && f.x < s.x0 + size && f.z >= s.z0 && f.z < s.z0 + size) I.l.push({ x: f.x, z: f.z, r: f.r, front: f });
    return I;
  }
  const own = (s) => squareHouses(houses, s);
  const parts = createPartCopies(scene, world, {
    units: UNITS, fars: true, url: '/data/tartu/bake/houseparts', name: 'tartu', phone, shadows, index, send,
    items(I, h, s, out) { if (h.front) painted(h, out); else partsOf(world, s, I.D, houses.rows(), I.row0, h, out); if (RIGA || EE_MORE) ungated(h, out, 0, U.sign); },
  });
  let fronts = 0;
  return { ...parts, timber: TIMBER, update(car) { const n = frontsCount() + kitFronts.length; if (n !== fronts) { fronts = n; parts.again(); } if (car) houses.nearer?.(car.x, car.z); parts.update(car); } };
}
