// Helsinki's road tunnels (Martin, 24 Dec 2026: "Do in the new cities the usual underpass and overpass audit"): 14 tubes under the hills, each open from end to
// end (tools/hel/tunnels.py -> tunnels.json: where they run, their floors, walls and mouths). The map's ground is one height a place and stays the hill:
// - at each mouth the tool has laid the ground so that it steps up from the way's floor to the roof between two rows of heights. That step is made a clean edge
//   here (a raised shape for the wheels, world.groundCuts for what is drawn, src/world/groundcut.js), and a wall of concrete stands in it with the opening;
// - what asks for the ground at a height (world.groundAt, floorAt, surfaceAt) hears the tube's floor when it asks from inside one;
// - our own car's physics, the camera and the echoes get a world of their own while they are in one (`worldAt`): the tube's floor and walls, none of the houses, trees
//   and lamps over it. Out in the city nothing is asked but one look in a table a step;
// - a street close beside the open cutting before a mouth stands behind a wall of its own (`side`, streetWall);
// - a tube is built in the queue once the car is within NEAR of a mouth and goes with it past FAR: pieces of 80 m, drawn from inside, or through a mouth
//   that the camera looks into. Its light is in its corners' colours (lamps, and the daylight at the ends), so nothing of it is worked out in a frame.
// `&tunnels=0` without.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { lin, shape, strip } from '../railkit.js';
import { TILES, askTiles, tiled, tilesReady, tileToSend } from '../tiles.js';
import { bakeMat } from '../tln/bake.js';
import { thinFade } from '../thinfade.js';
import { addBare } from '../tartu/bare.js';
import { handGreen } from '../tln/greenfile.js';
import DATA from './tunnels.json';

export const TUNNELS = typeof location === 'undefined' || !/[?&]tunnels=0/.test(location.search);
const CELL = 8, EXT = 10;                                 // m: the squares a place is looked up by; how far before a mouth its front wall is met by a car
const NEAR = 520, FAR = 760, SEEN = 300, DEEP = 170;     // m: built and let go; how far off a mouth is looked into, and how deep then
const PIECE = 20;                                        // stations (of 4 m) a piece
const THICK = 0.2, PARAPET = 0.9;                        // m: a street's wall beside a cutting, from its middle to a side and over the street
const PAVED = 1, HEAD = 0.55, STEP = 2.9;                 // (m of front wall over the opening, and how far from a front the map's own heights may be part of its step)

const smooth = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const tubes = [], cells = new Map();
let hill = null;                                         // the world as it is without them

function read() {
  for (const d of DATA.tubes) {
    const n = d.st.length, T = { id: d.id, name: d.name, rock: d.kind === 'rock', h: d.h, n, lanes: d.lanes, rails: d.rails, m: [null, null], group: null, state: 0 };
    for (const k of ['X', 'Z', 'Y', 'L', 'R', 'TX', 'TZ', 'S']) T[k] = new Float64Array(n);
    T.open = new Uint8Array(n);
    d.st.forEach((s, k) => { T.X[k] = s[0]; T.Z[k] = s[1]; T.Y[k] = s[2]; T.L[k] = s[3]; T.R[k] = s[4]; T.open[k] = s[5]; });
    for (let k = 0; k < n; k++) {
      const a = Math.max(0, k - 1), b = Math.min(n - 1, k + 1), x = T.X[b] - T.X[a], z = T.Z[b] - T.Z[a], l = Math.sqrt(x * x + z * z);
      T.TX[k] = x / l; T.TZ[k] = z / l;
      if (k) T.S[k] = T.S[k - 1] + Math.sqrt((T.X[k] - T.X[k - 1]) ** 2 + (T.Z[k] - T.Z[k - 1]) ** 2);
    }
    for (const e of [0, 1]) {
      const m = d.m[e];
      if (!m) continue;
      // (a mouth in its own axes: out of the hill f, to the right of the way r; the front wall from a to b; `up` the way's slope into the hill)
      const k = e ? n - 1 : 0, s = e ? 1 : -1, w = d.wing[e];
      T.m[e] = { T, e, k, x: T.X[k], z: T.Z[k], y: T.Y[k], fx: T.TX[k] * s, fz: T.TZ[k] * s, rx: -T.TZ[k], rz: T.TX[k], up: m[3], wa: w[0], wb: w[1], l: T.L[k], r: T.R[k], a: T.L[k] - w[0], b: T.R[k] + w[1], house: d.house?.[e], g: d.g[e], side: d.side?.[e] || [null, null], state: 0 };
    }
    const t = tubes.push(T) - 1;
    for (let k = 0; k < n - 1; k++) {
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (const q of [k, k + 1]) for (const lat of [T.L[q] - 2, T.R[q] + 2]) {
        for (const o of [0, q === 0 && T.m[0] ? -EXT : 0, q === n - 1 && T.m[1] ? EXT : 0]) {
          const x = T.X[q] - T.TZ[q] * lat * (o ? 2 : 1) + T.TX[q] * o, z = T.Z[q] + T.TX[q] * lat * (o ? 2 : 1) + T.TZ[q] * o;
          x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z);
        }
      }
      for (let i = Math.floor(x0 / CELL); i <= Math.floor(x1 / CELL); i++) for (let j = Math.floor(z0 / CELL); j <= Math.floor(z1 / CELL); j++) {
        const c = i * 65536 + j, l = cells.get(c);
        if (l) l.push(t * 4096 + k); else cells.set(c, [t * 4096 + k]);
      }
    }
  }
}

// ---- where a place is in the tubes: the answer in AT
const AT = { T: null, k: 0, f: 0, lat: 0, floor: 0, wall: 0, out: Infinity, m: null };
const cellAt = (x, z) => cells.get(Math.floor(x / CELL) * 65536 + Math.floor(z / CELL));
// `wall`: how far the nearest wall of the tube it is in is (under 0: in the wall), and `out`: before a mouth, how far its front wall. False: in neither
function find(x, z) {
  AT.T = AT.m = null; AT.wall = -Infinity; AT.out = Infinity;
  const l = cellAt(x, z);
  if (l === undefined) return false;
  for (let i = 0; i < l.length; i++) {
    const T = tubes[l[i] >> 12], k = l[i] & 4095, ax = x - T.X[k], az = z - T.Z[k], bx = T.X[k + 1] - x, bz = T.Z[k + 1] - z;
    const p = ax * T.TX[k] + az * T.TZ[k], q = bx * T.TX[k + 1] + bz * T.TZ[k + 1];
    if (p < 0 || q < 0) {
      const m = p < 0 ? (k === 0 ? T.m[0] : null) : k === T.n - 2 ? T.m[1] : null;
      if (!m) continue;
      const u = p < 0 ? -p : -q, lat = (x - m.x) * m.rx + (z - m.z) * m.rz;
      if (u > EXT || lat < m.a - 1 || lat > m.b + 1) continue;
      const o = Math.max(m.l - lat, lat - m.r), side = Math.max(m.a - lat, lat - m.b, 0), d = o <= 0 ? Math.sqrt(u * u + o * o) : side > 0 ? Math.sqrt(u * u + side * side) : u;
      if (d < AT.out) { AT.out = d; AT.m = m; }
      continue;
    }
    const f = p / (p + q), nx = -T.TZ[k] + (T.TZ[k] - T.TZ[k + 1]) * f, nz = T.TX[k] + (T.TX[k + 1] - T.TX[k]) * f;
    const lat = ((x - T.X[k] - (T.X[k + 1] - T.X[k]) * f) * nx + (z - T.Z[k] - (T.Z[k + 1] - T.Z[k]) * f) * nz) / (nx * nx + nz * nz);
    const open = T.open[k] & T.open[k + 1];
    let a = lat - T.L[k] - (T.L[k + 1] - T.L[k]) * f, b = T.R[k] + (T.R[k + 1] - T.R[k]) * f - lat;
    // (a side open to another tube is no wall, and past it the place is the other's)
    if (open & 1) { if (a < 0) continue; a = 50; }
    if (open & 2) { if (b < 0) continue; b = 50; }
    const d = Math.min(a, b);
    if (d > AT.wall && d > -2) { AT.wall = d; AT.T = T; AT.k = k; AT.f = f; AT.lat = lat; AT.floor = T.Y[k] + (T.Y[k + 1] - T.Y[k]) * f; }
  }
  return AT.T !== null || AT.m !== null;
}
// is a point at a height in a tube (its floor in AT.floor)
const inTube = (x, y, z) => cellAt(x, z) !== undefined && find(x, z) && AT.T !== null && AT.wall > -0.6 && y < AT.floor + AT.T.h + 0.1 && y > AT.floor - 3;
// the lining's height over the floor, d m from its nearest wall, w its half width
function roof(T, d, w) {
  if (!T.rock) return T.h - Math.max(0, 0.45 - d);
  const s = 1 - Math.min(1, d / w);
  return T.h * (0.62 + 0.38 * Math.sqrt(Math.max(0, 1 - s * s)));
}

// ---- the world for whoever is in one: the hill's own, but for these
let under = null;
const NONE = [];
function makeUnder(world) {
  const W = Object.create(world), b = { ...world };
  const lie = (k, f) => { if (typeof world[k] === 'function') W[k] = f; };
  // (the physics clears and reads these on the world it is given)
  W.onRoof = false; W.topHit = null;
  lie('heightAt', (x, z) => (find(x, z) && AT.T !== null ? AT.floor : b.heightAt.call(world, x, z)));
  lie('floorAt', (x, z, y) => (find(x, z) && AT.T !== null ? AT.floor : b.floorAt.call(world, x, z, y)));
  lie('groundAt', (x, z, y, yAsk) => (find(x, z) && AT.T !== null ? AT.floor : hill.groundAt.call(world, x, z, y, yAsk)));
  lie('surfaceAt', (x, z, y) => (find(x, z) && AT.T !== null ? PAVED : hill.surfaceAt.call(world, x, z, y)));
  lie('topAt', (x, z, level) => (find(x, z) && AT.T !== null ? AT.floor : b.topAt.call(world, x, z, level)));
  lie('sdfAt', (x, z) => (!find(x, z) ? b.sdfAt.call(world, x, z) : AT.T !== null ? AT.wall : AT.m.house ? AT.out : Math.min(AT.out, b.sdfAt.call(world, x, z))));
  lie('wallTop', (x, z, y) => (find(x, z) ? 1e4 : b.wallTop.call(world, x, z, y)));
  lie('roofTop', () => -1e9);
  lie('roofAt', (x, z) => (find(x, z) && AT.T !== null ? -1e9 : b.roofAt.call(world, x, z)));
  lie('kerbAt', (x, z) => (find(x, z) && AT.T !== null ? 0 : b.kerbAt.call(world, x, z)));
  lie('gravelAt', (x, z) => (find(x, z) && AT.T !== null ? 0 : b.gravelAt.call(world, x, z)));
  lie('waterLevelAt', (x, z) => (find(x, z) && AT.T !== null ? -1e3 : b.waterLevelAt.call(world, x, z)));
  lie('deckUnder', (x, z, y) => (find(x, z) ? null : b.deckUnder.call(world, x, z, y)));
  for (const k of ['railPush', 'pierAt']) lie(k, (x, z, y, r, out, only) => (find(x, z) ? false : b[k].call(world, x, z, y, r, out, only)));
  lie('ledgePush', (x, z, y, r, out) => (find(x, z) ? false : b.ledgePush.call(world, x, z, y, r, out)));
  lie('trunksNear', (x, z, reach, out, tops) => { if (find(x, z) && AT.T !== null) { if (out) out.length = 0; if (tops) tops.length = 0; return out || NONE; } return b.trunksNear.call(world, x, z, reach, out, tops); });
  lie('solidsNear', (x, z, reach, out) => { if (find(x, z) && AT.T !== null) { if (out) out.length = 0; return out || NONE; } return b.solidsNear.call(world, x, z, reach, out); });
  return W;
}

// the ground at a mouth, u m in from its front (under 0: before it), `lat` to the right of the way: before the front as it is 3 m out, on the way's own floor;
// behind it as it is 3 m in (both in the mouth's own list: the map's next square may not be in yet); at the front wall's far ends it goes over into the map's own
let raw = null;
const off = (m, side, lat) => { const A = m.g[side], u = Math.min(A.length - 1.001, Math.max(0, (lat - m.a + 1) * 2)), i = Math.floor(u); return A[i] + (A[i + 1] - A[i]) * (u - i); };
function groundBy(m, u, lat, before) {
  const own = raw(m.x + m.rx * lat - m.fx * u, m.z + m.rz * lat - m.fz * u);
  let y;
  if (before) {
    if (u <= -STEP) return own;
    y = off(m, 0, lat) + m.up * (u + STEP);
    y += (m.y + m.up * u - y) * smooth(1 + Math.min(lat - m.l, m.r - lat) / 0.5) * smooth(1 + u / STEP);
  } else {
    if (u >= STEP) return own;
    y = off(m, 1, lat);
  }
  const by = Math.min(m.wa > 2 ? lat - m.a : 1, m.wb > 2 ? m.b - lat : 1);
  return by >= 1 ? y : own + (y - own) * smooth(by);
}

// A street close beside the open cutting before a mouth is held by a wall of its own (`side`: the wall's middle line from the front on out, [x, z, the way's floor
// beside it, the street's height]). Where a place is along one, in ON: its piece, the share of it, and how far off it, towards the street being more.
const ON = { i: 0, f: 0, d: 0 };
function beside(W, sg, x, z) {
  let best = Infinity;
  for (let i = 0; i + 1 < W.length; i++) {
    const ax = W[i][0], az = W[i][1], dx = W[i + 1][0] - ax, dz = W[i + 1][1] - az, l = dx * dx + dz * dz, t = ((x - ax) * dx + (z - az) * dz) / l, f = Math.min(1, Math.max(0, t));
    const ex = x - ax - dx * f, ez = z - az - dz * f, q = ex * ex + ez * ez;
    if (q < best - 1e-9) { best = q; ON.i = i; ON.f = f; ON.d = (sg * (dx * (z - az) - dz * (x - ax))) / Math.sqrt(l); ON.past = (i === 0 && t < 0) || (i === W.length - 2 && t > 1); }
  }
  return ON;
}
// the ground there: level to the wall from both sides, `street` which of the two
const levelBy = (W, street) => { const a = W[ON.i], b = W[ON.i + 1], k = street ? 3 : 2; return a[k] + (b[k] - a[k]) * ON.f; };

// no bush, hedge or fence of the city's lists across the way before a mouth (green: a map square's, src/world/tln/greenfile.js)
const WAY = 22;
function wayClear(green, s) {
  for (const T of tubes) for (const m of T.m) {
    if (!m || Math.abs(m.x - s.sx * 640 + 480) > 350 || Math.abs(m.z - s.sz * 640 + 480) > 350) continue;
    const a = m.l - 0.7, b = m.r + 0.7, U = (x, z) => (x - m.x) * m.fx + (z - m.z) * m.fz, V = (x, z) => (x - m.x) * m.rx + (z - m.z) * m.rz;
    const B = green.bushes, keep = [];
    for (let i = 0; i < B.length; i += 4) { const u = U(B[i], B[i + 1]), v = V(B[i], B[i + 1]); if (!(u > 0 && u < WAY && v > a && v < b)) keep.push(B[i], B[i + 1], B[i + 2], B[i + 3]); }
    if (keep.length < B.length) green.bushes = Float32Array.from(keep);
    const lines = [];
    for (const l of green.lines) {
      const P = l.p, parts = [];
      let on = [], cut = false;
      const end = () => { if (on.length > 3) parts.push(Float32Array.from(on)); on = []; };
      for (let i = 0; i + 3 < P.length; i += 3) {
        // (the length of this piece that lies in the way, as shares of it)
        const u = U(P[i], P[i + 1]), v = V(P[i], P[i + 1]), du = U(P[i + 3], P[i + 4]) - u, dv = V(P[i + 3], P[i + 4]) - v, at = (t) => [0, 1, 2].map((k) => P[i + k] + (P[i + 3 + k] - P[i + k]) * t);
        let t0 = 0, t1 = 1;
        for (const [p, d, lo, hi] of [[u, du, 0, WAY], [v, dv, a, b]]) {
          if (Math.abs(d) < 1e-6) { if (p < lo || p > hi) t1 = -1; continue; }
          const q0 = (lo - p) / d, q1 = (hi - p) / d;
          t0 = Math.max(t0, Math.min(q0, q1)); t1 = Math.min(t1, Math.max(q0, q1));
        }
        if (!on.length) on.push(...at(0));
        if (t0 < t1) { cut = true; if (t0 > 0) on.push(...at(t0)); else on = []; end(); if (t1 < 1) on.push(...at(t1)); }
        if (t0 >= t1 || t1 < 1) on.push(...at(1));
      }
      end();
      if (cut) for (const p of parts) lines.push({ ...l, p }); else lines.push(l);
    }
    green.lines = lines;
  }
}

// such a wall's edge in the ground, for the wheels and for what is drawn, and the wall a car meets from either side
function streetWall(world, m, j, cuts, wide) {
  // (the way's side of it is to the left or the right of the line as it goes out)
  const W = m.side[j], n = W.length, ux = W[1][0] - W[0][0], uz = W[1][1] - W[0][1], sg = ux * m.rz - uz * m.rx > 0 === (j === 1) ? 1 : -1, room = (m.r - m.l) / 2 + 0.7;
  // (across the line at each of its points, towards the street)
  const N = W.map((_, i) => { const a = W[Math.max(0, i - 1)], b = W[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz); return [-dz / l * sg, dx / l * sg]; });
  m.across ||= [null, null]; m.across[j] = N;
  const to = (i, d) => [W[i][0] + N[i][0] * d, W[i][1] + N[i][1] * d];
  for (const k of [0, 1]) for (let i = 0; i + 1 < n; i++) for (const street of [false, true]) {
    const d = street ? wide[k] : -Math.min(wide[k], room);
    cuts[k].push({ q: [to(i, 0), to(i, d), to(i + 1, d), to(i + 1, 0)], y: (x, z) => { beside(W, sg, x, z); return Math.abs(ON.d) < STEP ? levelBy(W, street) : raw(x, z); } });
  }
  const X = W.map((p) => p[0]), Z = W.map((p) => p[1]);
  world.addBump({ x0: Math.min(...X) - STEP, x1: Math.max(...X) + STEP, z0: Math.min(...Z) - STEP, z1: Math.max(...Z) + STEP, noKerb: true, clearOf: () => true, at(x, z) {
    beside(W, sg, x, z);
    if (ON.past || ON.d > STEP || ON.d < -Math.min(STEP, room)) return 0;
    // (right before the front that is the front's own)
    if (ON.d < 0 && (x - m.x) * m.fx + (z - m.z) * m.fz < STEP) return 0;
    return levelBy(W, ON.d >= 0) - raw(x, z);
  } });
  const boxes = [];
  for (let i = 0; i + 1 < n; i++) { const [a, b] = [W[i], W[i + 1]], dx = b[0] - a[0], dz = b[1] - a[1]; boxes.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: Math.sqrt(dx * dx + dz * dz) / 2 + 0.05, hz: THICK, tall: PARAPET }); }
  world.addSolids(boxes);
}

// before the first square of the map is in
export function tunnelsWorld(world) {
  if (!TUNNELS) return;
  read();
  hill = { heightAt: (x, z) => world.heightAt(x, z), groundAt: world.groundAt, surfaceAt: world.surfaceAt, floorAt: world.floorAt };
  raw = (x, z) => world.rawAt(x, z);
  const cuts = [[], []], wide = [STEP, 2 * STEP];       // (for ground drawn in squares of 2 m, and a phone's of 4)
  world.groundCuts = (step) => cuts[step > 2 ? 1 : 0];
  for (const T of tubes) {
    for (const m of T.m) {
      if (!m) continue;
      const c = (u, lat) => [m.x - m.fx * u + m.rx * lat, m.z - m.fz * u + m.rz * lat], U = (x, z) => -(x - m.x) * m.fx - (z - m.z) * m.fz, V = (x, z) => (x - m.x) * m.rx + (z - m.z) * m.rz;
      const a = m.a - (m.wa > 2 ? 0 : 0.03), b = m.b + (m.wb > 2 ? 0 : 0.03);                 // (two fronts side by side meet)
      for (const k of [0, 1]) for (const [u0, u1] of [[-wide[k], 0], [0, wide[k]]]) cuts[k].push({ q: [c(u0, a), c(u0, b), c(u1, b), c(u1, a)], y: (x, z) => groundBy(m, u0 ? Math.min(0, U(x, z)) : Math.max(0, U(x, z)), V(x, z), u0 !== 0) });
      const P = [c(-STEP, a), c(-STEP, b), c(STEP, a), c(STEP, b)], X = P.map((p) => p[0]), Z = P.map((p) => p[1]);
      world.addBump({ x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z), noKerb: true, clearOf: () => true, at(x, z) {
        const u = U(x, z), lat = V(x, z);
        return u < -STEP || u > STEP || lat < a || lat > b ? 0 : groundBy(m, u, lat, u < 0) - raw(x, z);
      } });
    }
    for (const m of T.m) if (m) for (const j of [0, 1]) if (m.side[j]) streetWall(world, m, j, cuts, wide);
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let k = 0; k < T.n; k++) { x0 = Math.min(x0, T.X[k] - 9); x1 = Math.max(x1, T.X[k] + 9); z0 = Math.min(z0, T.Z[k] - 9); z1 = Math.max(z1, T.Z[k] + 9); }
    world.addCeiling({ x0, x1, z0, z1, at: (x, z, y) => (inTube(x, y, z) && AT.T === T ? AT.floor + roof(T, Math.max(0, Math.min(AT.wall, 9)), (T.R[AT.k] - T.L[AT.k]) / 2) - 0.1 : Infinity) });
    // (a house's wall it opens in: not drawn up to the front wall's top)
    for (const m of T.m) if (m?.house) addBare([[...m.house, m.y + T.h + HEAD + 0.1]]);
    // (the street's name in there, and its line on both maps; s 4: not painted on the ground)
    if (T.name) {
      const pts = [];
      for (let k = 0; k < T.n; k += k + 5 < T.n ? 5 : Math.max(1, T.n - 1 - k)) pts.push([T.X[k], T.Z[k]]);
      world.vectors.roads.push({ name: T.name, type: 'Tugimaantee', w: Math.round((T.R[0] - T.L[0]) * 5) / 10 * 2 - 1, pts, e: -1, s: 4, nomark: true });
    }
  }
  world.groundAt = (x, z, y, yAsk) => (y !== undefined && inTube(x, y, z) ? AT.floor : hill.groundAt.call(world, x, z, y, yAsk));
  world.floorAt = (x, z, y) => (y !== undefined && inTube(x, y, z) ? AT.floor : hill.floorAt.call(world, x, z, y));
  world.surfaceAt = (x, z, y) => (y !== undefined && inTube(x, y, z) ? PAVED : hill.surfaceAt.call(world, x, z, y));
  // the world for something at a place and height: a tube's own if it is in one or right before its mouth
  world.at = (x, y, z) => {
    if (cellAt(x, z) === undefined || !find(x, z)) return world;
    const T = AT.T || AT.m.T, floor = AT.T ? AT.floor : AT.m.y;
    if (y > floor + T.h + 0.1 || y < floor - 3 || (AT.T !== null && AT.wall < -1.5)) return world;
    return (under ||= makeUnder(world));
  };
  world.inTunnel = inTube;
  // (the same where the trams run through, for their rails and wires: src/world/hel/rails.js)
  world.tramTunnel = (x, z) => (cellAt(x, z) !== undefined && find(x, z) && AT.T?.rails && AT.wall > 0 ? AT.floor : undefined);
  handGreen(wayClear);
  // (the height of a tunnel's floor at a place on its line, for a map tap on its street)
  world.tunnelFloor = (x, z) => (cellAt(x, z) !== undefined && find(x, z) && AT.T !== null && AT.wall > 0 ? AT.floor : undefined);
}

// ---- what is drawn
const C = { tar: lin(0x77727a), kerb: lin(0x8f8a8e), foot: lin(0x6c676c), panel: lin(0xd9d3cb), band: lin(0xb9a7b4), wall: lin(0x9c969a), top: lin(0x6f6a72), rock: lin(0x9d948f), rockTop: lin(0x7b7378), lamp: [1, 0.93, 0.8], line: lin(0xf2eee8), yellow: lin(0xf0c14a), exit: lin(0x49b98a), rail: lin(0x8f8b92), front: lin(0xb7b1b0), edge: lin(0xc9c4c1), grass: lin(0x8fa071) };
const uIn = { value: 0 };                                // 0..1: how far in the camera is: no haze in there
function inside(m, key) {
  m.onBeforeCompile = (s) => {
    s.uniforms.uTubeIn = uIn;
    s.fragmentShader = 'uniform float uTubeIn;\n' + s.fragmentShader.replace('#include <fog_fragment>', 'vec3 tubeRgb = gl_FragColor.rgb;\n#include <fog_fragment>\n  gl_FragColor.rgb = mix(gl_FragColor.rgb, tubeRgb, uTubeIn);');
  };
  m.customProgramCacheKey = () => key;
  m.userData.shared = m.userData.pastel = true;
  return m;
}
let mats = null;
const KINDS = ['tarmac', 'panels', 'grit'];

export function createTunnels(scene, world, { phone = false, shadows = true } = {}) {
  if (!TUNNELS || !tubes.length) return null;
  const MINE = phone ? 0.8 : 1;
  function* ready() {
    askTiles(KINDS);
    while (!tilesReady(KINDS)) yield 'wait';
    for (const k of KINDS) { const map = tileToSend(k); if (map) { jobs.sendNow(map); yield; } }
    if (mats) return;
    const pic = (kind) => inside(tiled(new THREE.MeshBasicMaterial({ vertexColors: true }), kind), 'tunnel');
    mats = { floor: pic('tarmac'), box: pic('panels'), rock: pic('grit'), lamp: inside(new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'tunnel lamps'),
      line: thinFade(inside(new THREE.MeshBasicMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 'tunnel lines')) };
  }

  // the lining's outline from the right wall's foot over the roof to the left one's: [how far in from the wall, height, colour, light of the lamps there]; two at one place: a hard edge
  function outline(T, w) {
    const h = T.h;
    if (!T.rock) {
      const side = [[0, 0, C.foot, 0.62], [0, 0.85, C.kerb, 0.72], [0, 0.85, C.panel, 0.8], [0, 2.9, C.panel, 0.98], [0, 2.9, C.band, 0.95], [0, 3.15, C.band, 0.95], [0, 3.15, C.wall, 0.9], [0, h - 0.45, C.wall, 0.86], [0.45, h, C.top, 0.8]];
      return [...side.map(([d, y, c, l]) => [1, d, y, c, l]), ...side.map(([d, y, c, l]) => [-1, d, y, c, l]).reverse()];
    }
    const side = [[0, 0, C.foot, 0.62], [0, 0.85, C.kerb, 0.72], [0, 0.85, C.rock, 0.8], [0, h * 0.62, C.rock, 0.95]];
    for (let i = 1; i < 6; i++) { const d = w * (1 - Math.cos((i / 6) * Math.PI / 2)); side.push([d, roof(T, d, w), i < 3 ? C.rock : C.rockTop, 0.95 - i * 0.03]); }
    return [...side.map(([d, y, c, l]) => [1, d, y, c, l]), [0, w, h, C.rockTop, 0.78], ...side.map(([d, y, c, l]) => [-1, d, y, c, l]).reverse()];
  }

  // a place in a tube, s m from its first station
  const P = { x: 0, y: 0, z: 0, nx: 0, nz: 0, l: 0, r: 0, s: 0 };
  function along(T, s) {
    let k = Math.min(T.n - 2, Math.max(0, Math.floor((s / T.S[T.n - 1]) * (T.n - 1))));
    while (k < T.n - 2 && T.S[k + 1] < s) k++;
    while (k > 0 && T.S[k] > s) k--;
    const f = (s - T.S[k]) / (T.S[k + 1] - T.S[k]), g = (A) => A[k] + (A[k + 1] - A[k]) * f;
    P.x = g(T.X); P.z = g(T.Z); P.y = g(T.Y); P.nx = -g(T.TZ); P.nz = g(T.TX); P.l = g(T.L); P.r = g(T.R);
    P.s = s;
    return P;
  }
  const day = (T, s) => Math.max(T.m[0] ? Math.exp(-s / 9) : 0, T.m[1] ? Math.exp(-(T.S[T.n - 1] - s) / 9) : 0);

  function* piece(T, k0, k1, x0, z0) {
    const floor = strip(), wall = strip(), lamp = strip(), line = strip(), N = k1 - k0 + 1, m = TILES.tarmac.m, mw = TILES[T.rock ? 'grit' : 'panels'].m * (T.rock ? 2 : 1);
    // (a lamp over every second station; the light between two is a little less)
    const lit = (k) => (k % 2 ? 0.66 : 1);
    // the floor: five corners a station, its middle worn paler
    const F = [[1, 0, 0.55], [1, 0.7, 0.8], [0, 0, 0.95], [-1, 0.7, 0.8], [-1, 0, 0.55]];
    for (let k = k0; k <= k1; k++) {
      const d = day(T, T.S[k]), l = 0.62 * lit(k), nx = -T.TZ[k], nz = T.TX[k], mid = (T.L[k] + T.R[k]) / 2, w = (T.R[k] - T.L[k]) / 2;
      for (const [side, by, b] of F) {
        const lat = side ? (side > 0 ? T.R[k] - Math.min(by, w) : T.L[k] + Math.min(by, w)) : mid, i = Math.min(1, Math.max(l * b, d * 0.95));
        floor.add(T.X[k] + nx * lat, T.Y[k], T.Z[k] + nz * lat, 0, 1, 0, C.tar[0] * i, C.tar[1] * i, C.tar[2] * i, lat / m, T.S[k] / m);
      }
    }
    for (let k = 0; k < N - 1; k++) for (let j = 0; j < 4; j++) { const a = k * 5 + j; floor.i.push(a, a + 6, a + 1, a, a + 5, a + 6); }
    // the lining: its outline a station, a strip between two of its points unless they are one place
    let O = outline(T, (T.R[k0] - T.L[k0]) / 2);
    const J = O.length;
    for (let k = k0; k <= k1; k++) {
      const w = (T.R[k] - T.L[k]) / 2, nx = -T.TZ[k], nz = T.TX[k], d = day(T, T.S[k]);
      if (T.rock) O = outline(T, w);
      let v = 0, px = 0, py = 0;
      for (let j = 0; j < J; j++) {
        const [side, by, y, c, l] = O[j], lat = side > 0 ? T.R[k] - Math.min(by, w) : side < 0 ? T.L[k] + Math.min(by, w) : (T.L[k] + T.R[k]) / 2, i = Math.min(1, Math.max(l * lit(k), d));
        if (j) v += Math.sqrt((lat - px) ** 2 + (y - py) ** 2);
        px = lat; py = y;
        wall.add(T.X[k] + nx * lat, T.Y[k] + y, T.Z[k] + nz * lat, 0, 1, 0, c[0] * i, c[1] * i, c[2] * i, T.S[k] / mw, v / mw);
      }
    }
    const half = J >> 1;
    for (let k = 0; k < N - 1; k++) {
      const open = T.open[k0 + k] & T.open[k0 + k + 1];
      for (let j = 0; j < J - 1; j++) {
        if (O[j][0] === O[j + 1][0] && O[j][1] === O[j + 1][1] && O[j][2] === O[j + 1][2]) continue;
        // (no wall where it is open to another tube, its roof goes on)
        if ((open & 2 && j < half && O[j + 1][1] === 0) || (open & 1 && j >= half && O[j][1] === 0)) continue;
        const a = k * J + j; wall.i.push(a, a + 1, a + J + 1, a, a + J + 1, a + J);
      }
    }
    yield;
    // lamps: one row, two in a wide tube; a green plate now and then low on the wall
    const flat = (S, s0, s1, lat0, lat1, up, c, n = 1) => {
      const k = S.n;
      for (let i = 0; i <= n; i++) {
        const s = s0 + ((s1 - s0) * i) / n, p = along(T, s), a = typeof lat0 === 'function' ? lat0(p) : lat0, b = typeof lat1 === 'function' ? lat1(p) : lat1;
        for (const lat of [a, b]) S.add(p.x + p.nx * lat, p.y + up, p.z + p.nz * lat, 0, 1, 0, ...c);
        if (i) S.i.push(k + 2 * i - 2, k + 2 * i - 1, k + 2 * i + 1, k + 2 * i - 2, k + 2 * i + 1, k + 2 * i);
      }
    };
    for (let k = k0 + (k0 % 2); k < k1; k += 2) {
      const w = (T.R[k] - T.L[k]) / 2, mid = (T.L[k] + T.R[k]) / 2;
      if (w < 0.8 || k === 0) continue;
      for (const o of w > 3.6 ? [-w * 0.45, w * 0.45] : [0]) flat(lamp, T.S[k] - 0.7, T.S[k] + 0.7, mid + o - 0.13, mid + o + 0.13, roof(T, w - Math.abs(o), w) - 0.06, C.lamp);
      if (k % 12 === 6 && !(T.open[k] & 2)) {
        const p = along(T, T.S[k] - 0.35), a = [p.x + p.nx * (p.r - 0.04), p.y + 1.5, p.z + p.nz * (p.r - 0.04)], q = along(T, T.S[k] + 0.35), n = lamp.n;
        for (const [x, y, z] of [a, [q.x + q.nx * (q.r - 0.04), q.y + 1.5, q.z + q.nz * (q.r - 0.04)]]) for (const up of [0, 0.32]) lamp.add(x, y + up, z, 0, 1, 0, ...C.exit);
        lamp.i.push(n, n + 1, n + 3, n, n + 3, n + 2);
      }
    }
    // the lanes' lines: edges whole, 3 m on and 9 off between lanes, a yellow one on and off between two ways
    const s0 = T.S[k0], s1 = T.S[k1];
    for (const [a, b, n, ways] of T.lanes) {
      const A = Math.max(a, s0), Z = Math.min(b, s1);
      if (Z - A < 1) continue;
      const lane = (p) => Math.min(3.5, (Math.min(-p.l, p.r) * 2 - 0.7) / n), at = (i, o) => (p) => (i - n / 2) * lane(p) + o;
      for (let i = 0; i <= n; i++) {
        const edge = i === 0 || i === n, c = ways === 2 && i * 2 === n ? C.yellow : C.line;
        if (edge) for (let s = A; s < Z - 0.01; s += 4) {
          const e = Math.min(Z, s + 4), p = along(T, (s + e) / 2), k = Math.min(T.n - 2, Math.floor((s / T.S[T.n - 1]) * (T.n - 1)));
          if (T.open[k] & T.open[k + 1] & (i ? 2 : 1)) { if (Math.floor(s / 4) % 2) continue; }
          if (p.r - p.l < 2) continue;
          flat(line, s, e, at(i, -0.06), at(i, 0.06), 0.012, c);
        } else for (let s = Math.ceil(A / 12) * 12; s + 3 < Z; s += 12) flat(line, s, s + 3, at(i, -0.06), at(i, 0.06), 0.012, c);
      }
    }
    // (the trams' rails, flush in the tarmac; outside they are rails.js's own)
    if (T.rails) for (const i of [0, 1]) for (const o of [-0.5, 0.5]) {
      const at = (d) => (p) => T.rails[0][i] + (T.rails[1][i] - T.rails[0][i]) * p.s / T.S[T.n - 1] + o + d;
      flat(line, s0, s1, at(-0.03), at(0.03), 0.016, C.rail, k1 - k0);
    }
    yield;
    const g = still(new THREE.Group());
    g.position.set(x0, 0, z0);
    for (const [S, mat, uv] of [[floor, mats.floor, true], [wall, T.rock ? mats.rock : mats.box, true], [lamp, mats.lamp, false], [line, mats.line, false]]) {
      if (!S.n) continue;
      const o = new THREE.Mesh(shape(S, x0, z0, uv), mat);
      o.castShadow = shadows && S === wall;
      o.userData.noOcc = true;
      if (S === line) o.renderOrder = 1;
      g.add(o);
      yield;
    }
    return g;
  }

  // a mouth: the wall across it with the opening, up to the ground over it, a coping along its top
  function* front(m, group) {
    const { T } = m, w = (m.r - m.l) / 2, S = strip(), mt = 3;
    const at = (u, lat) => [m.x - m.fx * u + m.rx * lat, m.z - m.fz * u + m.rz * lat], foot = (lat) => Math.min(groundBy(m, 0, lat, true), m.y) - 0.5;
    // (its top: over all of the ground behind it, evened along the wall)
    const H = [], M = [], N = Math.ceil((m.b - m.a) * 2), span = (A, i, f) => { let v = f(A[i], A[i]); for (let j = Math.max(0, i - 5); j <= Math.min(N, i + 5); j++) v = f(v, A[j]); return v; };
    for (let i = 0; i <= N; i++) H.push(m.house ? m.y + T.h + HEAD : groundBy(m, 0, m.a + ((m.b - m.a) * i) / N, false));
    for (let i = 0; i <= N; i++) M.push(span(H, i, Math.max));
    const even = M.map((_, i) => { let v = 0, n = 0; for (let j = Math.max(0, i - 5); j <= Math.min(N, i + 5); j++) { v += M[j]; n++; } return v / n; });
    const top = (lat) => { const u = Math.min(N - 1e-6, Math.max(0, ((lat - m.a) / (m.b - m.a)) * N)), i = Math.floor(u); return even[i] + (even[i + 1] - even[i]) * (u - i) + 0.1; };
    const turn = m.fx * m.rz - m.fz * m.rx > 0;
    // (in a house's wall it goes on along that wall from corner to corner, 4 cm before it: `deep` m in from the opening's plane)
    let from = m.a, to = m.b, deep = () => 0;
    if (m.house) {
      const [x0, z0, x1, z1] = m.house, U = (x, z) => (m.x - x) * m.fx + (m.z - z) * m.fz, V = (x, z) => (x - m.x) * m.rx + (z - m.z) * m.rz, u0 = U(x0, z0), v0 = V(x0, z0), v1 = V(x1, z1), k = (U(x1, z1) - u0) / (v1 - v0);
      from = Math.min(v0, v1); to = Math.max(v0, v1);
      deep = (lat) => (u0 + k * (lat - v0) - 0.04) * smooth(Math.max(m.l - lat, lat - m.r) / 0.4);
    }
    // (a strip of the wall from one place across to the next: its foot and its top at each)
    const face = (l0, a0, b0, l1, a1, b1) => {
      const k = S.n;
      for (const [lat, y] of [[l0, a0], [l1, a1], [l1, b1], [l0, b0]]) { const [x, z] = at(deep(lat), lat), c = 0.8 + 0.2 * smooth((y - m.y) / 1.6); S.add(x, y, z, m.fx, 0, m.fz, C.front[0] * c, C.front[1] * c, C.front[2] * c, lat / mt, y / mt); }
      if (turn) S.i.push(k, k + 2, k + 1, k, k + 3, k + 2); else S.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
    };
    for (const [a, b] of [[from, m.l], [m.r, to]]) { const n = Math.ceil((b - a) / (m.house ? 0.5 : 1)); for (let i = 0; i < n; i++) { const p = a + ((b - a) * i) / n, q = a + ((b - a) * (i + 1)) / n; face(p, foot(p), Math.max(top(p), foot(p)), q, foot(q), Math.max(top(q), foot(q))); } }
    // (over the opening: from each point of its outline up)
    const out = outline(T, w).filter((p, i, l) => !i || p[0] !== l[i - 1][0] || p[1] !== l[i - 1][1] || p[2] !== l[i - 1][2]).map(([side, by, y]) => [side > 0 ? m.r - Math.min(by, w) : side < 0 ? m.l + Math.min(by, w) : (m.l + m.r) / 2, m.y + y]).reverse();
    for (let i = 1; i < out.length; i++) if (out[i][0] - out[i - 1][0] > 0.01) face(out[i - 1][0], out[i - 1][1], top(out[i - 1][0]), out[i][0], out[i][1], top(out[i][0]));
    // (a line of paler concrete round the opening and along the top, where the wall stands over the ground before it)
    for (let i = 1; i < out.length; i++) { const [a, b] = [i - 1, i].map((j) => { const [x, z] = at(-0.03, out[j][0]); return [x, out[j][1], z]; }); S.bar(a, b, 0.09, C.edge); }
    const n = Math.max(2, Math.round((to - from) / 2));
    for (let i = 0; i < n; i++) {
      const p = from + ((to - from) * i) / n, q = from + ((to - from) * (i + 1)) / n;
      if (!m.house && Math.min(top(p) - groundBy(m, 0, p, true), top(q) - groundBy(m, 0, q, true)) < 0.4) continue;
      const [x0, z0] = at(deep(p) + 0.08, p), [x1, z1] = at(deep(q) + 0.08, q);
      S.bar([x0, top(p), z0], [x1, top(q), z1], 0.13, C.edge);
    }
    // (the walls of the streets beside the way, both their faces, their end and a coping)
    for (const j of [0, 1]) {
      const W = m.side[j], K = m.across?.[j];
      if (!W) continue;
      const wall = (x0, z0, a0, b0, x1, z1, a1, b1, nx, nz, u0, u1, low) => {
        const k = S.n, out = -(z1 - z0) * nx + (x1 - x0) * nz > 0;
        for (const [x, y, z, u] of [[x0, a0, z0, u0], [x1, a1, z1, u1], [x1, b1, z1, u1], [x0, b0, z0, u0]]) { const c = 0.8 + 0.2 * smooth((y - low) / 1.6); S.add(x, y, z, nx, 0, nz, C.front[0] * c, C.front[1] * c, C.front[2] * c, u / mt, y / mt); }
        if (out) S.i.push(k, k + 1, k + 2, k, k + 2, k + 3); else S.i.push(k, k + 2, k + 1, k, k + 3, k + 2);
      };
      let s = 0;
      for (let i = 0; i + 1 < W.length; i++) {
        const a = W[i], b = W[i + 1], [ax, az] = K[i], [bx, bz] = K[i + 1], l = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), up = [a[3] + PARAPET, b[3] + PARAPET];
        wall(a[0] - ax * THICK, a[1] - az * THICK, a[2] - 0.5, up[0], b[0] - bx * THICK, b[1] - bz * THICK, b[2] - 0.5, up[1], -ax, -az, s, s + l, a[2]);
        wall(a[0] + ax * THICK, a[1] + az * THICK, a[3] - 0.3, up[0], b[0] + bx * THICK, b[1] + bz * THICK, b[3] - 0.3, up[1], ax, az, s, s + l, a[3]);
        S.bar([a[0], up[0], a[1]], [b[0], up[1], b[1]], THICK + 0.04, C.edge);
        s += l;
      }
      const e = W.at(-1), p = W.at(-2), [nx, nz] = K.at(-1), l = Math.sqrt((e[0] - p[0]) ** 2 + (e[1] - p[1]) ** 2);
      wall(e[0] - nx * THICK, e[1] - nz * THICK, e[2] - 0.5, e[3] + PARAPET + 0.2, e[0] + nx * THICK, e[1] + nz * THICK, e[2] - 0.5, e[3] + PARAPET + 0.2, (e[0] - p[0]) / l, (e[1] - p[1]) / l, 0, 2 * THICK, e[2]);
    }
    yield;
    const o = new THREE.Mesh(shape(S, group.position.x, group.position.z, true), bakeMat('concrete'));
    o.receiveShadow = true; o.userData.within = phone ? 300 : 500;
    group.add(o);
    yield;
  }

  function* build(T) {
    yield* ready();
    const g = still(new THREE.Group()), mid = T.n >> 1;
    g.position.set(Math.round(T.X[mid]), 0, Math.round(T.Z[mid]));
    T.pieces = [];
    const x0 = g.position.x, z0 = g.position.z;
    for (let k = 0; k < T.n - 1;) {
      const e = T.n - 1 - k < PIECE * 1.5 ? T.n - 1 : k + PIECE, p = yield* piece(T, k, e, x0, z0);
      p.position.set(0, 0, 0);
      T.pieces.push({ g: p, from: T.S[k], to: T.S[e] });
      g.add(p);
      k = e;
    }
    if (T.state !== 1) return;                           // (the car has gone again)
    scene.add(g); T.group = g; T.state = 2;
  }
  // (a mouth's front wall when the map's square there is in: a long tunnel's two are seldom there together)
  function* mouth(m) {
    const { T } = m, g = T.group;
    if (!g) return;
    yield* front(m, g);
    if (T.group === g) m.state = 2; else g.traverse((o) => o.geometry?.dispose());
  }
  function drop(T) { for (const m of T.m) if (m) m.state = 0; if (T.group) { scene.remove(T.group); T.group.traverse((o) => o.geometry?.dispose()); } T.group = T.pieces = null; T.state = 0; }

  // ---- a frame: which pieces show, and how far in the camera is
  let last = NaN;
  function look(cam) {
    const c = cam.position, at = inTube(c.x, c.y, c.z) ? AT.T : null;
    let deep = 0;
    if (at) { const T = at, s = T.S[AT.k] + (T.S[AT.k + 1] - T.S[AT.k]) * AT.f; deep = Math.min(T.m[0] ? s : 99, T.m[1] ? T.S[T.n - 1] - s : 99); }
    uIn.value = smooth(deep / 14);
    for (const T of tubes) {
      if (T.state !== 2) continue;
      const R = SEEN * MINE;
      for (const p of T.pieces) {
        let on = at !== null && (T === at || T.id.startsWith(at.id) || at.id.startsWith(T.id));
        for (let e = 0; e < 2 && !on; e++) {
          const m = T.m[e];
          if (!m) continue;
          const x = c.x - m.x, z = c.z - m.z, u = x * m.fx + z * m.fz;
          on = u > -1 && x * x + z * z < R * R && (e ? T.S[T.n - 1] - p.to : p.from) < DEEP * MINE;
        }
        if (p.g.visible !== on) p.g.visible = on;
      }
    }
  }
  return {
    tubes,
    look,
    get deep() { return uIn.value; },
    update(car) {
      const here = Math.floor(car.x / 20) * 8192 + Math.floor(car.z / 20);
      if (here === last) return;
      last = here;
      let wait = false;
      for (const T of tubes) {
        let d = Infinity;
        for (let k = 0; k < T.n; k += 10) d = Math.min(d, (T.X[k] - car.x) ** 2 + (T.Z[k] - car.z) ** 2);
        d = Math.sqrt(d);
        if (T.state && d > FAR) drop(T);
        else if (!T.state && d < NEAR * MINE) {
          T.state = 1; wait = true;
          jobs.add(function* () { yield* build(T); }, 'helsinki tunnels');
        }
        if (T.state) for (const m of T.m) {
          if (!m || m.state || (m.x - car.x) ** 2 + (m.z - car.z) ** 2 > NEAR * NEAR) continue;
          wait = true;
          if (T.state === 2 && world.ready(m.x, m.z)) { m.state = 1; jobs.add(function* () { yield* mouth(m); }, 'helsinki tunnels'); }
        }
      }
      if (wait) last = NaN;
    },
    info: () => tubes.map((T) => ({ id: T.id, state: T.state, pieces: T.pieces?.length, shown: T.pieces?.filter((p) => p.g.visible).length })),
  };
}
