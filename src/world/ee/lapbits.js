// What lies loose on the timed laps of Tartu, Tallinn, Pärnu and Rapla, and what a car does to it (Martin, 26 Dec 2026, of the table's "loose rubber, stones and leaves on the track":
// "34 (tartu too actually)"): rubber in an uneven ridge past the worn line's outer side in a turn, stones where cars run wide onto bare ground, on the gravel laps stones all over but
// where the wheels go. The rules are Ahvenisto's (src/world/hml/tracklitter.js). The leaves are there already, from the trees that stand by.
// `?lapbits=0` without.
//
// Nothing is made for it: the bits go into the one engine the page's leaves have (createLitter in nature.js), 16 m of a lap at a time as the car comes, in the queue, and are let go of
// behind it. Where the line runs is read off its own picture (LINES in src/race/lapline.js), so nothing lies where the cars go. For the eye and the ear alone: no grip and no time knows of it.
import { PARNU, RAPLA, RIGA } from '../../city.js';
import { TOUCH } from '../../touch.js';
import { SURFACE } from '../data.js';
import { jobs } from '../../jobs.js';
import { BITS } from '../../race/litter.js';
import { LINES } from '../../race/lapline.js';
import { createFarBits } from './farbits.js';

export const LAP_BITS = typeof location === 'undefined' || !/[?&]lapbits=0/.test(location.search);
// How much lies there, by the lap: `heap` bits of rubber a metre pair where the ridge is at its thickest, `loose` strewn from the
// ridge to the road's edge all the way round, `line` how much of a ridge lies along the straights too, `fine` how many small grains lie for each larger bit, `after` m past a bend that its ridge
// runs out over, `small` how seldom a bit is a big one (Martin, 27 Dec 2026: "add a greatful amount of marbling to pärnu. different size marbles. but nnot larger than current ones, add some smaller sizes perhaps too ... also a
// bit more to rapla"). No bit is larger than BIG times its model, the largest there was before that.
// (Audru, 29 Dec 2026: "the road ahead seems without marbles ... add more and more marbles": over three times as many, a computer draws them half as far again, and `far` paints the ridge
// on the road past them, farbits.js)
// (Pirita-Kose and Toomemägi: "Ahvenisto amount perhaps but some with smaller grain size": its 25, and grains. Streets: nothing strewn far out, none up on a pavement)
const STREET = { heap: 25, loose: 0, line: 0.06, fine: 1.2, after: 16, small: 2.2 };
const MUCH = { 'audru line': { heap: 200, loose: 32, line: 0.6, fine: 1.3, after: 60, small: 3, far: true }, // (Biķernieki's two in Riga, Martin, 30 Dec 2026: "lets add marbles to autocross and bikernieki track too": src/world/riga/bikmarbles.js; no loose stones there, under the cars' lamps rubber is to be told from them)
  'bikernieki line': { heap: 190, loose: 26, line: 0.45, fine: 1.2, after: 45, small: 2.6, far: true, clean: true }, 'bikernieki rallycross line': { heap: 160, loose: 18, line: 0.4, fine: 1.2, after: 25, small: 2.6, far: true, clean: true },
  'rapla kart line': { heap: 46, loose: 3, line: 0.16, fine: 1.2, after: 18, small: 2.2 } };
const BIG = 3.3, PHONE = 0.4;                            // (the share of the rubber a phone has: fewer are laid there, not thrown away again)
// (`cap`: the most of a kind that are ever round a car). A grain is a crumb a third to nine tenths of its size, drawn only where it is more than a pixel
const FAR_SEEN = (PARNU || RIGA) && !TOUCH;
const caps = RIGA ? (TOUCH ? [1500, 2300, 3600] : [3400, 5100, 5200]) : FAR_SEEN ? [3600, 5400, 5200] : PARNU ? [1500, 2300, 3600] : RAPLA ? [700, 1000, 1800] : [600, 900, 1300];
// Rapla alone in Estonia has lamps that light the road, and a low sun: the rubber's own brown grey (0x74716d) came out as pale rims in them and the big bits looked like stones
// (Martin, 30 Dec 2026, of Thunder's, then "check that they have the earlier fix for all worlds w front lights"). A third as light there, and in Riga
const SOOT = RAPLA || RIGA ? { pale: 0.3, glow: 0.02 } : {};
export const LAP_KINDS = { roll: { ...BITS.roll, see: FAR_SEEN ? 40 : 26, phone: 1, ...SOOT, cap: caps[0] }, crumb: { ...BITS.crumb, see: FAR_SEEN ? 38 : 26, phone: 1, ...SOOT, cap: caps[1] }, stone: { ...BITS.stone, cap: 520 }, pebble: { ...BITS.pebble, cap: 300 },
  grain: { ...BITS.crumb, of: 'crumb', see: 20, fine: 4, phone: 1, spare: 0, ...SOOT, cap: caps[2] } };
// how many bits the page's one engine keeps places for, beside its leaves
export const LAP_ROOM = (phone) => (PARNU ? (phone ? 17000 : 46000) : RIGA ? (phone ? 17000 : 46000) : RAPLA ? (phone ? 4000 : 9000) : phone ? 2400 : 5500);
const TARMAC = ['toome line', 'pirita line', 'audru line', 'rapla kart line', 'bikernieki line', 'bikernieki rallycross line'], GRAVEL = ['rallycross line', 'rapla supermoto line'];
const LONG = 16, NEAR = 58;                              // m of a lap a piece; m from the car a piece is laid

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };
const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// may(label, x, z): how much of a lap's rubber may lie at a place, 0 to 1, or null: all of it on any tarmac
export function createLapBits(litter, world, phone = false, group = null, may = null) {
  let laps = null, seen = 0, job = null, ax = 1e9, az = 1e9;
  const want = [], far = group ? createFarBits(group, world, phone, may) : null;
  // a lap's line, cut in pieces of LONG metres: from point to point, its middle
  function known() {
    if (laps && seen === LINES.length) return;
    seen = LINES.length; laps ??= [];
    for (const l of LINES) {
      const gravel = GRAVEL.includes(l.label);
      if ((!gravel && !TARMAC.includes(l.label)) || laps.some((q) => q.l === l)) continue;
      const P = l.lap.pts, N = P.length, cells = [];
      for (let i = 0, s = l.SS[0]; i < N;) { let j = i + 1; while (j < N && l.SS[j] - s < LONG) j++; const m = P[(i + j) >> 1]; cells.push({ i, j, x: m[0], z: m[1], h: null }); i = j; s = l.SS[j]; }
      laps.push({ l, P, N, gravel, cells, much: MUCH[l.label] || STREET, read: null, strips: far && MUCH[l.label]?.far ? far.cut(P, N) : [] });
    }
  }
  // how much a lap turns at a point, over some 14 m each way: + to the right, a figure a metre
  function turnAt(L, i, m) {
    const S = L.l.SS, k = Math.max(1, Math.round(m / Math.max(0.5, S[L.N] / L.N))), a = L.P[(i - k + L.N) % L.N], b = L.P[i], c = L.P[(i + k) % L.N];
    const ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1];
    return Math.atan2(ux * vz - uz * vx, ux * vx + uz * vz) / (k * S[L.N] / L.N);
  }
  // a lap read once, when the car first comes by: at each point its way across (nx, nz, to the driver's right), the worn line's two sides there (lo, hi: m to the right), how much of a ridge lies past
  // each (R to the right, Q to the left) and how many stones come out of a bend. Plain functions, a point each: in the generator itself each number would be garbage
  function* read(L) {
    const { P, N } = L, S = L.l.SS, worn = L.l.worn, F = () => new Float32Array(N), nx = F(), nz = F(), lo = F(), hi = F(), turn = F(), R = F(), Q = F(), was = F(), one = S[N] / N, m = L.much;
    const k8 = Math.max(1, Math.round(8 / one)), k14 = Math.round(14 / one), past = Math.max(1, Math.round(m.after / one));
    const first = (i) => {
      const a = P[(i - k8 + N) % N], b = P[(i + k8) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz) || 1;
      nx[i] = -dz / l; nz[i] = dx / l; turn[i] = turnAt(L, i, 14);
      let a0 = 0, b0 = 0, top = 0;
      for (let o = -7; o <= 7; o += 0.5) { const w = worn(S[i], o); if (w > 0.12) { if (o < a0 || !top) a0 = o; if (o > b0 || !top) b0 = o; top = Math.max(top, w); } }
      lo[i] = top ? a0 : -1.2; hi[i] = top ? b0 : 1.2;
    };
    for (let i = 0; i < N; i++) { first(i); if (jobs.late()) yield; }
    const even = (a) => { const b = a.slice(); for (let i = 0; i < N; i++) { let t = 0; for (let k = -2; k <= 2; k++) t += b[(i + k + N) % N]; a[i] = t / 5; } };
    even(lo); even(hi);
    // (a bend sheds rubber to its outer side, and for some way after it, less and less)
    const shares = (i) => {
      let r = 0, q = 0;
      for (let k = 0; k < past; k++) { const t = turn[(i - k + N) % N], w = step(0.006, 0.03, Math.abs(t)) * (1 - k / past); if (t < 0) r = Math.max(r, w); else q = Math.max(q, w); }
      const blot = (0.5 + 0.7 * swell(S[i] / 11, 91)) * (0.6 + 0.8 * hash(i, 95));
      R[i] = Math.min(1, r + m.line * swell(S[i] / 17, 92)) * blot; Q[i] = Math.min(1, q + m.line * swell(S[i] / 17, 93)) * blot;
      was[i] = step(0.008, 0.03, Math.abs(turn[(i - k14 + N) % N]));
    };
    for (let i = 0; i < N; i++) { shares(i); if (jobs.late()) yield; }
    L.read = { nx, nz, lo, hi, turn, R, Q, was };
  }
  // one bit o metres to the right of a lap's point
  function put(L, i, bits, kind, o, size, q) {
    const D = L.read, p = L.P[i], along = (hash(q, 5) - 0.5) * (L.l.SS[i + 1] - L.l.SS[i]), x = p[0] + D.nz[i] * along + D.nx[i] * o, z = p[1] - D.nx[i] * along + D.nz[i] * o;
    if (!L.gravel && world.surfaceAt(x, z) !== SURFACE.PAVED) return;
    if (L.much === STREET && world.kerbAt(x, z) > 0.03) return;                           // (a pavement)
    if (may && hash(q, 8) >= may(L.l.label, x, z)) return;
    const y = world.heightAt(x, z), gx = world.heightAt(x + 0.4, z) - y, gz = world.heightAt(x, z + 0.4) - y;
    if (Math.abs(gx) > 0.06 || Math.abs(gz) > 0.06) return;                              // (a kerb's edge)
    bits.put(kind, x, y, z, hash(q, 3) * 6.283, size, hash(q, 7), gx / 0.4, gz / 0.4);
  }
  const SOME = 40, some = (n, i, k) => Math.floor(n + hash(i * 3.7, k)), grain = (q) => 0.32 + 0.55 * hash(q, 40) ** 1.6;
  // the rubber on one side (s: 1 right) of a point, `SOME` bits of it at a time from the `from`th on: where the next lot begins, or -1 (a point of a heaped lap is hundreds of bits)
  function shed(L, i, s, bits, from) {
    const D = L.read, m = L.much, r = s > 0 ? D.R[i] : D.Q[i], edge = s > 0 ? D.hi[i] : -D.lo[i], len = (L.l.SS[i + 1] - L.l.SS[i]) * 0.5 * (phone ? PHONE : 1), kk = s > 0 ? 0 : 0.37;
    // the ridge: heaped some three quarters of a metre past the line, thinner on out, the small ones among the large
    const j = some(m.heap * r * len, i + kk, 26), n = Math.floor(j * (1 + m.fine)), to = Math.min(n, from + SOME);
    for (let k = from; k < to; k++) {
      const q = i * 31 + k * 7.3 + kk, u = hash(q, 27), d = u < 0.72 ? 0.9 + 0.8 * (hash(q, 28) + hash(q, 29) - 1) : 0.6 + 3.2 * hash(q, 30) ** 1.7;
      if (d < 0.15) continue;
      if (k >= j) put(L, i, bits, 'grain', s * (edge + d), grain(q), q); else put(L, i, bits, hash(q, 31) < 0.4 ? 'roll' : 'crumb', s * (edge + d), 0.7 + (BIG - 0.7) * hash(q, 32) ** m.small, q);
    }
    if (to < n) return to;
    // and a few on out to the road's edge, wherever that is
    if (m.loose) for (let j = some(m.loose * (0.4 + swell(L.l.SS[i] / 9, 94 + s)) * len, i + kk, 41); j > 0; j--) {
      const q = i * 23 + j * 9.1 + kk, small = hash(q, 42) < 0.45;
      put(L, i, bits, small ? 'grain' : hash(q, 31) < 0.4 ? 'roll' : 'crumb', s * (edge + 0.3 + 4.6 * hash(q, 43) ** 1.3), small ? grain(q) : 0.7 + 1.6 * hash(q, 32) ** 2, q);
    }
    return -1;
  }
  function lay(L, i, bits) {
    const D = L.read, S = L.l.SS, s = S[i], much = (S[i + 1] - s) * 0.5, out = D.turn[i] > 0 ? -1 : 1, edge = out > 0 ? D.hi[i] : -D.lo[i];
    if (!L.gravel) {
      // stones on the way out of a bend, and a few anywhere off the line
      const g = D.was[i] * (0.3 + swell(s / 6, 71));
      if (!L.much.clean) for (let j = some((1.5 * g + 0.12) * much, i, 13); j > 0; j--) { const q = i * 17 + j * 5.1, d = 1.2 + 3 * hash(q, 33); put(L, i, bits, hash(q, 34) < 0.7 ? 'stone' : 'pebble', out * (edge + d), 0.7 + 1.4 * hash(q, 35) ** 2, q); }
    } else for (let j = some(2.6 * (0.5 + 0.7 * swell(s / 11, 91)) * much, i, 14); j > 0; j--) {
      const q = i * 13 + j * 9.7, o = (hash(q, 36) - 0.5) * 9;
      if (L.l.worn(s, o) < 0.25) put(L, i, bits, hash(q, 37) < 0.6 ? 'stone' : 'pebble', o, 0.8 + 1.9 * hash(q, 38) ** 2, q);
    }
  }
  function* build() {
    for (const L of laps) for (const c of L.cells) if (c.h !== null) { const dx = c.x - ax, dz = c.z - az; if (dx * dx + dz * dz > (NEAR + 26) * (NEAR + 26)) { litter.drop(c.h); c.h = null; if (jobs.late()) yield; } }
    while (want.length) {
      const [, L, c] = want.pop();
      if (c.h !== null || !world.ready(c.x, c.z)) continue;
      if (!L.read) yield* read(L);
      const bits = litter.list();
      for (let i = c.i; i < c.j; i++) {
        if (!L.gravel) for (let s = 1; s > -2; s -= 2) if ((s > 0 ? L.read.R : L.read.Q)[i] > 0 || L.much.loose) for (let k = 0; k >= 0;) { k = shed(L, i, s, bits, k); if (jobs.late()) yield; }
        lay(L, i, bits); if (jobs.late()) yield;
      }
      c.h = litter.add(bits);
      if (jobs.late()) yield;
    }
    // (and what is seen of the rubber further off, painted: near ones first, kept once made)
    for (const L of laps) for (const t of L.strips) if (t.due && !t.done) {
      if (!L.read) yield* read(L);
      yield* far.build(t, L);
    }
    job = null;
  }
  return {
    update(car) {
      if (job && !job.done) return;
      const mx = car.x - ax, mz = car.z - az;
      if (mx * mx + mz * mz < 64) return;
      known(); ax = car.x; az = car.z; want.length = 0;
      let old = false;
      for (let k = 0; k < laps.length; k++) {
        const L = laps[k];
        if (!L.l.loaded()) continue;
        for (let q = 0; q < L.strips.length; q++) if (far.wants(L.strips[q], car)) old = true;
        for (let q = 0; q < L.cells.length; q++) {
          const c = L.cells[q], dx = c.x - ax, dz = c.z - az, d = dx * dx + dz * dz;
          if (c.h === null ? d < NEAR * NEAR : false) want.push([d, L, c]); else if (c.h !== null && d > (NEAR + 26) * (NEAR + 26)) old = true;
        }
      }
      if (!want.length && !old) return;
      want.sort((a, b) => b[0] - a[0]);
      job = jobs.add(build, 'loose bits on the lap');
    },
    info: () => ({ far: laps?.reduce((t, L) => t + L.strips.filter((q) => q.mesh).length, 0), lie: laps?.reduce((t, L) => t + L.cells.reduce((n, c) => n + (c.h ? c.h.length : 0), 0), 0), laps: laps?.map((L) => `${L.l.label} ${L.cells.filter((c) => c.h !== null).length}/${L.cells.length}${L.l.loaded() ? '' : ' (no line yet)'}`) }),
  };
}
