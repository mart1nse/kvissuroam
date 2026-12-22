// Depth for the painted house fronts along the Toomemägi lap: the remaster's first step, on a page with TOOME_PREVIEW
// alone (?city=tartu&fin=1; Martin, 22 Dec 2026, of ChatGPT's plan in agents/from-chatgpt.md: "recessed windows, sills,
// cornices ... Prefer modifying existing facade paint at its existing resolution"). A front is one flat picture a hand's
// breadth before the map's wall (houseskin.js, `facade` in vallistreet.js), so from the car its windows lie in the wall
// like stickers. The painters know where each window, belt and eave is, and that is all it takes:
//  - in the paint, on every device: shade in each window's reveal, under its sill and its head, under the eaves and at
//    the wall's foot. The same pictures at the same size: nothing more held or drawn.
//  - on a computer, near the car (NEAR metres): the casings, sills, heads, belts, eaves with their gutters and a rain
//    pipe as real shapes standing out of the front, so they shift against the glass as the car passes and catch the
//    light. One merged piece a CELL of the street, one material of a kind the page has already, out of the mirrors'
//    looks, casting no shadow. A phone and a weak computer (paintScale under 1) have the paint alone.
// Nothing here is solid or known to the world: no wall, ledge or prop is added or moved, and where a car can reach
// (under REACH) nothing stands out more than 4 cm of the painted front. tools/toome-parity.mjs holds that.
import * as THREE from 'three';
import { TOOME_PREVIEW, PRN_PREVIEW } from '../city.js';
import { layFronts } from './prn/frontfine.js';
import { paintScale } from './paintscale.js';
import { grainy } from './grain.js';
import LAP from '../race/track.json';

const REACH = 2.3, NEAR = 95, CELL = 48, LAP_R = 45;
let cells = null, material = null;

// is a wall within LAP_R of the lap (asked once a wall as it is painted; the lap's points in a grid made once)
function nearLap(x, z) {
  if (!cells) {
    cells = new Map();
    for (let i = 0; i < LAP.pts.length; i++) {
      const k = `${Math.floor(LAP.pts[i][0] / LAP_R)},${Math.floor(LAP.pts[i][1] / LAP_R)}`;
      const l = cells.get(k);
      if (l) l.push(i); else cells.set(k, [i]);
    }
  }
  const cx = Math.floor(x / LAP_R), cz = Math.floor(z / LAP_R);
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
    for (const i of cells.get(`${cx + a},${cz + b}`) || []) if ((LAP.pts[i][0] - x) ** 2 + (LAP.pts[i][1] - z) ** 2 < LAP_R * LAP_R) return true;
  }
  return false;
}

// a front's notes for its painter to write its windows and belts in, or null (another page, or far from the lap)
export function reliefFor(...at) {
  return PRN_PREVIEW || (TOOME_PREVIEW && at.some(([x, z]) => nearLap(x, z))) ? { wins: [], belts: [], doors: [], shops: [], w: 0, wall: null, plinth: 0, wood: false, brick: false } : null;
}

const DARK = '26,20,34';
function fade(P, x0, ya, x1, yb, a, up = false) {          // a shade strongest at its top (or its foot: up)
  const c = P.c, g = c.createLinearGradient(0, P.Y(yb), 0, P.Y(ya));
  g.addColorStop(up ? 1 : 0, `rgba(${DARK},${a})`); g.addColorStop(up ? 0 : 1, `rgba(${DARK},0)`);
  c.fillStyle = g; c.fillRect(P.X(x0), P.Y(yb), P.X(x1) - P.X(x0), P.Y(ya) - P.Y(yb));
}
// a painted window: called by the painters' `win` after its own paint, with the options it was painted by
export function notesWindow(P, x0, ya, x1, yb, { frame, fw, surround = 0, sc, hood = 0, sill = 0, lit = 0, T = false, bars = 0, rails = 0 }) {
  const w = x1 - x0, h = yb - ya, bot = ya - surround * 0.6 - sill;
  P.relief.wins.push({ x0, ya, x1, yb, m: surround || 0.055, col: surround ? sc : frame, sill, hood, under: 0, hid: false, frame, sc, surround, lit, T, bars, rails });
  if (w < 0.3 || h < 0.3) return;
  const k = lit ? 0.5 : 1;
  fade(P, x0 + fw, yb - fw - Math.min(0.34, h * 0.24), x1 - fw, yb - fw, 0.55 * k);                 // the head's shade on the glass
  P.r(x0 + fw, ya + fw, x0 + fw + 0.045, yb - fw, `rgba(${DARK},${0.3 * k})`);
  P.r(x1 - fw - 0.03, ya + fw, x1 - fw, yb - fw, `rgba(${DARK},${0.2 * k})`);
  if (sill) fade(P, x0 - surround - 0.04, bot - 0.3, x1 + surround + 0.04, bot, 0.36);               // under the sill
}
// anything painted later over a window it noted (a vine, a panel, a wall painted again with other windows): two of the
// eight points round its frame under paint and it gets no shapes, the paint's picture stands. Asked by the painters' own
// strokes; a wash (rgba) covers nothing.
export function covers(relief, x0, ya, x1, yb, col) {
  if (PRN_PREVIEW && x0 < 0.02 && x1 > relief.w - 0.02) bandOf(relief, ya, yb, col);
  const W = relief.wins;
  if (!W.length || (typeof col === 'string' && col.startsWith('rgba'))) return;
  for (let k = 0; k < W.length; k++) {
    const w = W[k];
    if (w.hid === true || x1 <= w.x0 || x0 >= w.x1 || yb <= w.ya || ya >= w.yb) continue;
    let n = 0;
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) {
      if (a === 1 && b === 1) continue;
      const x = w.x0 + 0.03 + (w.x1 - w.x0 - 0.06) * a / 2, y = w.ya + 0.03 + (w.yb - w.ya - 0.06) * b / 2;
      if (x > x0 && x < x1 && y > ya && y < yb) w.under |= 1 << (a * 3 + b);
      if (w.under >> (a * 3 + b) & 1) n++;
    }
    if (n >= 2) w.hid = true;
  }
}
// a stroke from end to end of a wall (Pärnu's painters, most of them written wall by wall): the first is its colour, one from
// under the ground its plinth, a narrow one a belt (the one at the eaves: the trim, frontfine.js)
function bandOf(R, ya, yb, col) {
  if (typeof col !== 'string' || col.startsWith('rgba')) return;
  const h = yb - ya;
  if (R.wall === null) R.wall = col;
  else if (ya < 0.05 && yb > 0.25 && yb < 1.4) R.plinth = yb;
  else if (h >= 0.07 && h < 0.5 && ya > 1.2) R.belts.push({ y0: ya, y1: yb, col });
}
// the wall as a whole, after everything on it is painted: under the eaves, at the foot
export function notesWall(P, { eaves = P.y1, foot = 0, deep = 0.3 }) {
  fade(P, 0, eaves - 0.75, P.w, eaves - 0.02, deep);
  fade(P, 0, foot, P.w, foot + 0.55, 0.26, true);
}

// ---------------------------------------------------------------- the shapes
function shapes() { return { pos: [], nor: [], col: [], uv: [], idx: [] }; }
const C = new THREE.Color();
const rgb = (v) => { if (typeof v === 'number') C.setHex(v); else C.set(v); return [C.r, C.g, C.b]; };
// a front's frame: s along it, y up from its ground line, n out of its painted face
function quad(G, F, a, b, c, d, n, col, k) {
  const at = G.pos.length / 3;
  for (const q of [a, b, c, d]) {
    const o = q[2] + (F.on ? F.on[0] * q[0] + F.on[1] * q[1] + F.on[2] : 0);
    G.pos.push(F.x + F.ux * q[0] + F.nx * o, F.y + (F.drawn && F.lay ? F.lay.y(q[0], q[1]) : q[1]), F.z + F.uz * q[0] + F.nz * o);
    G.nor.push(F.ux * n[0] + F.nx * n[2], n[1], F.uz * n[0] + F.nz * n[2]);
    G.col.push(col[0] * k, col[1] * k, col[2] * k);
    G.uv.push((q[0] + q[2]) / 2.4, (q[1] + q[2]) / 2.4);
  }
  // (which way round: seen from where its normal points)
  const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
  const cross = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]];
  if ((cross[0] * n[0] + cross[1] * n[1] + cross[2] * n[2]) * F.hand > 0) G.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
  else G.idx.push(at, at + 2, at + 1, at, at + 3, at + 2);
}
// (the narrow faces to the sides and under lean to the front and are near its tone: a few centimetres deep, they are under
// a pixel wide from the road, and square to the wall in a shade of their own they were a row of dark dashes along an edge;
// the shade itself is in the paint)
const LEFT = [-0.6, 0, 0.8], RIGHT = [0.6, 0, 0.8], UNDER = [0, -0.6, 0.8];
// a bar on the wall, its back open: front, top, underside and its two ends, the underside in its own shade
function bar(G, F, s0, s1, y0, y1, n, col, ends = true) {
  quad(G, F, [s0, y0, n], [s1, y0, n], [s1, y1, n], [s0, y1, n], [0, 0, 1], col, 1);
  quad(G, F, [s0, y1, 0], [s1, y1, 0], [s1, y1, n], [s0, y1, n], [0, 1, 0], col, 1);
  quad(G, F, [s0, y0, 0], [s1, y0, 0], [s1, y0, n], [s0, y0, n], UNDER, col, 0.78);
  if (!ends) return;
  quad(G, F, [s0, y0, 0], [s0, y0, n], [s0, y1, n], [s0, y1, 0], LEFT, col, 0.92);
  quad(G, F, [s1, y0, 0], [s1, y0, n], [s1, y1, n], [s1, y1, 0], RIGHT, col, 0.92);
}
function windowShape(G, F, w) {
  const col = rgb(w.col), low = (F.lay ? F.lay.y(w.x0, w.ya) : w.ya) < REACH, n = low ? 0.035 : 0.06, m = w.m, b = w.m * (w.sill ? 0.6 : 1);
  const o = [w.x0 - m, w.ya - b, w.x1 + m, w.yb + m], i = [w.x0, w.ya, w.x1, w.yb];
  // the casing's face, a ring; its inner sides (the reveal, dark at the head) and its outer ones
  quad(G, F, [o[0], o[1], n], [i[0], i[1], n], [i[0], i[3], n], [o[0], o[3], n], [0, 0, 1], col, 1);
  quad(G, F, [i[2], i[1], n], [o[2], o[1], n], [o[2], o[3], n], [i[2], i[3], n], [0, 0, 1], col, 1);
  quad(G, F, [i[0], i[3], n], [i[2], i[3], n], [o[2], o[3], n], [o[0], o[3], n], [0, 0, 1], col, 1);
  quad(G, F, [o[0], o[1], n], [o[2], o[1], n], [i[2], i[1], n], [i[0], i[1], n], [0, 0, 1], col, 1);
  quad(G, F, [i[0], i[1], 0], [i[0], i[1], n], [i[0], i[3], n], [i[0], i[3], 0], RIGHT, col, 0.84);
  quad(G, F, [i[2], i[1], 0], [i[2], i[1], n], [i[2], i[3], n], [i[2], i[3], 0], LEFT, col, 0.84);
  quad(G, F, [i[0], i[3], 0], [i[2], i[3], 0], [i[2], i[3], n], [i[0], i[3], n], UNDER, col, 0.78);
  quad(G, F, [o[0], o[1], 0], [o[0], o[1], n], [o[0], o[3], n], [o[0], o[3], 0], LEFT, col, 0.92);
  quad(G, F, [o[2], o[1], 0], [o[2], o[1], n], [o[2], o[3], n], [o[2], o[3], 0], RIGHT, col, 0.92);
  if (w.sill) bar(G, F, o[0] - 0.05, o[2] + 0.05, o[1] - w.sill, o[1], low ? 0.04 : 0.13, col);
  else quad(G, F, [i[0], i[1], 0], [i[2], i[1], 0], [i[2], i[1], n], [i[0], i[1], n], [0, 1, 0], col, 0.95);
  if (w.hood) bar(G, F, o[0] - 0.08, o[2] + 0.08, o[3], o[3] + w.hood, (F.lay ? F.lay.y(w.x0, o[3]) : o[3]) < REACH ? 0.04 : 0.13, col);
}
const TIN = [0.3, 0.285, 0.27];
// the eaves along a wall's top edge, [s, y] points from its left end to its right: a board under, a face, a gutter where
// the edge is level (a gable's edge has its boards alone)
function eaves(G, F, line, out, col) {
  for (let k = 1; k < line.length; k++) {
    const [s0, y0] = line[k - 1], [s1, y1] = line[k], ds = s1 - s0;
    if (ds < 0.2 || Math.abs(y1 - y0) > ds * 2.2 || Math.min(y0, y1) < REACH + 0.5) continue;
    F.on = F.lay ? F.lay.at((s0 + s1) / 2, (y0 + y1) / 2 - 0.15) : null;
    const t = 0.2, l = Math.hypot(ds, y1 - y0), nn = [-(y1 - y0) / l, ds / l];
    quad(G, F, [s0, y0 - t, 0], [s1, y1 - t, 0], [s1, y1 - t, out], [s0, y0 - t, out], [-nn[0], -nn[1], 0], col, 0.5);
    quad(G, F, [s0, y0 - t, out], [s1, y1 - t, out], [s1, y1, out], [s0, y0, out], [0, 0, 1], col, 1);
    quad(G, F, [s0, y0 + 0.02, -0.12], [s1, y1 + 0.02, -0.12], [s1, y1, out], [s0, y0, out], [nn[0], nn[1], 0], TIN, 1);
    if (k === 1) quad(G, F, [s0, y0 - t, 0], [s0, y0 - t, out], [s0, y0, out], [s0, y0, 0], [-1, 0, 0], col, 0.86);
    if (k === line.length - 1) quad(G, F, [s1, y1 - t, 0], [s1, y1 - t, out], [s1, y1, out], [s1, y1, 0], [1, 0, 0], col, 0.86);
    if (out > 0.15 && Math.abs(y1 - y0) < 0.1) {
      const f = out + 0.1, y = Math.min(y0, y1);
      quad(G, F, [s0, y - 0.12, out], [s1, y - 0.12, out], [s1, y - 0.12, f], [s0, y - 0.12, f], [0, -1, 0], TIN, 0.6);
      quad(G, F, [s0, y - 0.12, f], [s1, y - 0.12, f], [s1, y, f], [s0, y, f], [0, 0, 1], TIN, 1.15);
      quad(G, F, [s0, y - 0.12, out], [s0, y - 0.12, f], [s0, y, f], [s0, y, out], [-1, 0, 0], TIN, 0.9);
      quad(G, F, [s1, y - 0.12, out], [s1, y - 0.12, f], [s1, y, f], [s1, y, out], [1, 0, 0], TIN, 0.9);
    }
  }
}
// a wall's upper edge (samples of its height, one a bin) as few points: Douglas and Peucker's way, 12 cm
export function edgeOf(top, len) {
  const n = top.length, P = [];
  for (let k = 0; k < n; k++) if (top[k] > -1e8) P.push([(k + 0.5) * len / n, top[k]]);
  if (P.length < 2) return [];
  const ends = (a, b, s) => a[1] + (b[1] - a[1]) * (s - a[0]) / (b[0] - a[0]);
  P.unshift([0, ends(P[0], P[1], 0)]); P.push([len, ends(P[P.length - 2], P[P.length - 1], len)]);
  const keep = new Set([0, P.length - 1]), todo = [[0, P.length - 1]];
  while (todo.length) {
    const [a, b] = todo.pop();
    let far = 0.12, at = -1;
    for (let k = a + 1; k < b; k++) { const d = Math.abs(P[k][1] - ends(P[a], P[b], P[k][0])); if (d > far) { far = d; at = k; } }
    if (at > 0) { keep.add(at); todo.push([a, at], [at, b]); }
  }
  return [...keep].sort((a, b) => a - b).map((k) => P[k]);
}

// How a painted front lies on its wall of the map (skinHouses): the picture goes on the wall's own triangles, which step
// in and out by up to 0.3 m, and is drawn out downwards on a wall that goes deeper into the ground than the picture's
// last row (`ylo`), up to a metre at the ground floor. The shapes are laid the same way:
//   at(s, y): the plane under a point of the picture, as [a, b, c]: out = a s + b y + c; the outermost where two lie there
//   y(s, y):  the height a painted height really has
export function layOf(W, ylo) {
  const T = [];
  for (const tr of W.tris) {
    const q = tr.map((p) => [p[0] * W.ux + p[2] * W.uz - W.s0, Math.max(ylo, p[1]) - W.yref, p[1] - W.yref, p[0] * W.nx + p[2] * W.nz - W.d]);
    const [a, b, c] = q, d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]);
    if (Math.abs(d) < 1e-3) continue;
    const plane = (k) => {
      const e = ((b[1] - c[1]) * (a[k] - c[k]) + (c[1] - a[1]) * (b[k] - c[k])) / d, f = ((c[0] - b[0]) * (a[k] - c[k]) + (a[0] - c[0]) * (b[k] - c[k])) / d;
      return [e, f, c[k] - e * c[0] - f * c[1]];
    };
    T.push({ a, b, c, d, y: plane(2), n: plane(3) });
  }
  const find = (s, y) => {
    const x = Math.max(0.02, Math.min(W.len - 0.02, s));
    let hit = null, out = -1e9;
    for (let k = 0; k < T.length; k++) {
      const t = T[k], { a, b, c, d } = t;
      const u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d, v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d;
      if (u < -0.002 || v < -0.002 || u + v > 1.002) continue;
      const n = t.n[0] * x + t.n[1] * y + t.n[2];
      if (n > out) { out = n; hit = t; }
    }
    return hit;
  };
  return {
    at: (s, y) => find(s, y)?.n || null,
    y: (s, y) => { const t = find(s, y); return t ? t.y[0] * s + t.y[1] * y + t.y[2] : y; },
  };
}
// a run along the wall at height y, cut where the wall under it steps: each piece on its own plane
function along(F, s0, s1, y, each) {
  if (!F.lay) { F.on = null; each(s0, s1); return; }
  const n = Math.max(1, Math.ceil((s1 - s0) / 0.5)), out = (p, s) => p[0] * s + p[1] * y + p[2];
  let from = s0, on = F.lay.at(s0 + (s1 - s0) / n / 2, y);
  for (let k = 1; k <= n; k++) {
    const s = s0 + (s1 - s0) * k / n, next = k < n ? F.lay.at(s + (s1 - s0) / n / 2, y) : null;
    if (k < n && (!next || !on ? next === on : Math.abs(out(next, s) - out(on, s)) < 0.02 && Math.abs(next[0] - on[0]) < 0.01)) continue;
    if (on) { F.on = on; each(from, s); }
    from = s; on = next;
  }
  F.on = null;
}

// The shapes of a place's fronts, in the place's own job: `yield* addRelief(group, fronts, yielder)`.
// fronts: [{ relief (reliefFor's), x, z (the painted face at its left end), y (its ground line), ux, uz, nx, nz, len,
//   line ([s, y] points of its upper edge, or none), out (how far its eaves stand out), trim, pipe, lay (layOf's) }]
export function* addRelief(group, fronts, late) {
  if (PRN_PREVIEW) { yield* layFronts(group, fronts, late); return; }        // (Pärnu's: Blender-made parts, its phones too)
  if (!TOOME_PREVIEW || paintScale() < 1) return;
  const by = new Map();
  for (const f of fronts) {
    if (!f.relief) continue;
    const k = `${Math.round((f.x + f.ux * f.len / 2) / CELL)},${Math.round((f.z + f.uz * f.len / 2) / CELL)}`;
    const l = by.get(k);
    if (l) l.push(f); else by.set(k, [f]);
  }
  for (const list of by.values()) {
    const G = shapes();
    for (const f of list) {
      const F = { x: f.x, y: f.y, z: f.z, ux: f.ux, uz: f.uz, nx: f.nx, nz: f.nz, hand: -f.uz * f.nx + f.ux * f.nz > 0 ? 1 : -1, lay: f.lay || null, on: null, drawn: true };
      for (const w of f.relief.wins) if (!w.hid && w.x0 > -0.01 && w.x1 < f.len + 0.01 && w.x1 - w.x0 > 0.3 && w.yb - w.ya > 0.3) {
        if (F.lay && !(F.on = F.lay.at((w.x0 + w.x1) / 2, (w.ya + w.yb) / 2))) continue;
        windowShape(G, F, w);
      }
      for (const b of f.relief.belts) along(F, 0, f.len, b.y0, (s0, s1) => bar(G, F, s0, s1, b.y0, b.y1, b.y0 < REACH + 0.8 ? 0.035 : 0.08, rgb(b.col)));
      F.drawn = false;                    // (the eaves and the pipe go by the wall itself, not by its picture)
      if (f.line?.length && f.out) eaves(G, F, f.line, f.out, rgb(f.trim || '#e9e4da'));
      if (f.pipe && f.line?.length) { const y = f.line[0][1] - 0.2; F.on = F.lay ? F.lay.at(0.35, y / 2) : null; bar(G, F, 0.3, 0.39, 0.25, y, 0.04, TIN); }
      if (late()) yield;
    }
    if (!G.idx.length) continue;
    const g = new THREE.BufferGeometry(), nv = G.pos.length / 3;
    const nor = Int8Array.from(G.nor, (v) => Math.round(v * 127)), col = Uint8Array.from(G.col, (v) => Math.min(255, Math.round(v * 255)));
    g.setAttribute('position', new THREE.Float32BufferAttribute(G.pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3, true));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3, true));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(G.uv, 2));
    g.setIndex(nv > 65535 ? new THREE.Uint32BufferAttribute(G.idx, 1) : new THREE.Uint16BufferAttribute(G.idx, 1));
    g.computeBoundingSphere();
    material ||= grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'plaster');
    const m = new THREE.Mesh(g, material);
    m.name = 'relief';
    m.receiveShadow = true;
    m.userData.within = NEAR;
    group.add(m);
    yield 'frame';
  }
}
