// What lies on Ahvenisto's tarmac beside the line, and where (Martin, 25 Dec 2026: "away from the ideal line, there is perhaps a bit of
// dust, some rubber bits, fine a nd a few coarser", then "1, 2, 3 and perhaps a not so dramatci 5 too": stones dragged onto the road where cars run
// wide, clods and grass at the inside of the bends, pine needles and cones by the woods, a powder streak over an oil spill). How it looks and
// what a car does to it is src/race/litter.js and litterfine.js; here is only what lies at which metre of the lap. `?litter=0` without.
//
// The line itself is swept clean: how worn the road is at each spot is asked of the worn line's own picture of the laps driven here (tarmac.js),
// so nothing lies where the cars go. The dust is thin and as dark as the road: Ahvenisto's tarmac stays dark (he, 23 Dec: "lighter is not better").
// Nothing of it is met by a car: a lap with it is a lap without it.
// Rubber builds up on the outer side of the line in a turn (he, 26 Dec 2026, with two pictures: "it usually happens in the outer sides of the ideal line in a
// turn ... but can be a lot less dramatic"): one uneven ridge just past where the cars go, a few bits on out to the road's edge, none on the inside. And the
// dust a wheel raises grows with the way from the line ("less intense near the ideal line and use the same intensity when going more far away").
// And the drift course's own (he, the same evening: "also more marble on the drift parts and the first [corner] near the drift line"): both sides of the black
// that src/world/hml/driftrubber.js lays there have a heap of it, the side the tails hang out to most, round the paddock's loop too, where no lap goes.
import { jobs } from '../../jobs.js';
import { createLitter, LITTER, BITS } from '../../race/litter.js';
import { bends, apexes } from './tarmac.js';
import { DRIFT_LINES } from './driftrubber.js';
import DRIFT from './ahvenisto-drift.json';
import { gravelUnder } from './rallycross.js';
import RUBBER from './drift-rubber.json';

export { LITTER };
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };
const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// beside the tarmac bare sand and gravel (metres along the lap / 2, the side: + right): what the cars drag in from there (seen in his recordings)
const SAND = [[600, 630, 1], [765, 805, 1], [1037, 1068, 1], [1345, 1395, -1]];
// the oil spills that somebody has swept powder over (two of tarmac.js's six): lap point, side, m along, how much
const HEAP = 25;                             // bits of rubber a lap point (2 m) where the ridge is at its thickest
const DRIFT_HEAP = 10;                       // ... and a metre of the drift course along the side the tails hang out to
const POWDER = [[425, -1, 19, 0.5], [913, -1, 15, 0.42]];

// d: { P, HW, NORM (the driver's right), Y, floor(x, z, i), kerbs [[side, from, to]], kerbWide, runs (rails and walls: { pts }), line (the worn line, or null) }
export function createTrackLitter({ world, phone, sun, sound, P, HW, NORM, Y, floor, kerbs, kerbWide, runs, line }) {
  const N = P.length, room = { 1: new Float32Array(N).fill(9), '-1': new Float32Array(N).fill(9) }, F = Float32Array.from(HW);
  let litter = null;
  // (a bit comes down on the road or its verge, never in a wall or behind a rail)
  const inLoop = (x, z) => { for (const c of COURSE) if (c.i < 0 && (c.x - x) * (c.x - x) + (c.z - z) * (c.z - z) < 20) return true; return false; };
  const mayLand = (x, z, i) => { if (i < 0) return true; const o = (x - P[i][0]) * NORM[i][0] + (z - P[i][1]) * NORM[i][1]; return Math.abs(o) < Math.min(F[i] + 2.6, room[o > 0 ? 1 : -1][i]) || inLoop(x, z); };
  // the drift course a metre at a time: its middle, its way to the right, the black's two sides, how much lies along each, the road's edges, the lap's
  // point it is by (`by`, for the ground's height; `i` the same where it runs on the lap's own road, or -1)
  const COURSE = [];
  if (DRIFT_LINES) {
    const M = DRIFT.mid, last = RUBBER.sides.length - 1.001;
    for (let k = 0, s = 0, from = 0; k + 1 < M.length; k++) {
      const [ax, az] = M[k], dx = M[k + 1][0] - ax, dz = M[k + 1][1] - az, l = Math.sqrt(dx * dx + dz * dz), E = DRIFT.edge[k] || [0, 0];
      for (; s < from + l; s++) {
        const u = (s - from) / l, q = Math.min(last, s / RUBBER.step), a = Math.floor(q), f = q - a, A = RUBBER.sides[a], B = RUBBER.sides[a + 1], v = (n) => A[n] + (B[n] - A[n]) * f;
        const c = { x: ax + dx * u, z: az + dz * u, nx: -dz / l, nz: dx / l, low: v(0), high: v(1), l: v(2), r: v(3), el: Math.min(9, E[0]), er: Math.min(9, E[1]), i: -1, by: 0 };
        let bd = 1e9; for (let i = 0; i < N; i++) { const d = (P[i][0] - c.x) ** 2 + (P[i][1] - c.z) ** 2; if (d < bd) { bd = d; c.by = i; } }
        if (c.l + c.r > 0.02) { if (bd < (F[c.by] + 1) ** 2) c.i = c.by; COURSE.push(c); }
      }
      from += l;
    }
  }
  if (LITTER) litter = createLitter({ world, phone, sun, sound, mayLand, kinds: { ...BITS, roll: { ...BITS.roll, see: 31 }, crumb: { ...BITS.crumb, see: 30 } },
    bed: (x, z) => (gravelUnder(world, x, z) ? 1 : 0), puffs: phone ? 40 : 110 });      // (a ridge is to be seen as one along the bend)

  function* build(group) {
    if (!litter) return;
    for (let k = 0; line && !line.loaded() && k < 400; k++) yield 'wait';               // (the worn line's file; without it the middle of the road counts as driven)
    // ---- how near a rail or a wall stands
    for (const r of runs) for (let k = 0; k + 1 < r.pts.length; k++) {
      const [ax, az] = r.pts[k], [bx, bz] = r.pts[k + 1], l = Math.sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az));
      for (let u = 0; u <= l; u += 1.5) {
        const x = ax + (bx - ax) * u / (l || 1), z = az + (bz - az) * u / (l || 1);
        for (let i = 0; i < N; i += 2) {
          const dx = x - P[i][0], dz = z - P[i][1];
          if (dx * dx + dz * dz > 100) continue;
          const o = dx * NORM[i][0] + dz * NORM[i][1], s = o > 0 ? 1 : -1;
          if (dx * dx + dz * dz - o * o < 4) for (let j = -1; j <= 2; j++) { const q = (i + j + N) % N; room[s][q] = Math.min(room[s][q], Math.max(0.5, Math.abs(o) - 0.3)); }
        }
      }
      if (jobs.late()) yield;
    }
    // ---- the lap read once: its bends, where cars run wide out of them, where they cut in, the trees beside it
    const turn = bends(P), tops = apexes(turn), side = (v) => ({ 1: new Float32Array(N).fill(v), '-1': new Float32Array(N).fill(v) });
    const wide = side(0), cut = side(0), wood = side(0), kerb = side(0);
    const spread = (a, from, to, much) => { for (let i = from; i <= to; i++) { const u = (i - from) / (to - from), q = (i + N * 2) % N; a[q] = Math.max(a[q], much * step(0, 0.3, u) * step(1, 0.45, u)); } };
    for (const i of tops) {
      const inn = Math.sign(turn[i]), t = Math.abs(turn[i]), sharp = Math.min(1, 0.35 + t * 1.6);
      spread(wide[-inn], i + 5, i + 34, sharp);
      spread(cut[inn], i - 9, i + 11, sharp);
    }
    for (const [a, b, s] of SAND) spread(wide[s], a - 6, b + 14, 0.8);
    for (const [s, a, b] of kerbs) for (let i = a; i <= b; i++) kerb[s][i % N] = 1;
    for (const s of [1, -1]) {
      let n = 0;
      for (let i = 0; i < N; i++) {
        if (i % 3 === 0) { n = 0; world.treesNear(P[i][0] + s * NORM[i][0] * (F[i] + 6), P[i][1] + s * NORM[i][1] * (F[i] + 6), 13, () => { n++; }); }
        wood[s][i] = Math.min(1, n / 5) * Math.max(0, swell(i / 11, s + 31) * 1.6 - 0.45);
        if (jobs.late()) yield;
      }
    }
    // how driven the road is at a spot (0 to 1), a metre to each side with it: the bits lie clear of it
    const LEN = new Float32Array(N + 1); for (let i = 0; i < N; i++) { const b = P[(i + 1) % N]; LEN[i + 1] = LEN[i] + Math.sqrt((b[0] - P[i][0]) ** 2 + (b[1] - P[i][1]) ** 2); }
    const known = !!line?.loaded(), worn = (i, o) => (known ? Math.max(line.worn(LEN[i], o), 0.8 * line.worn(LEN[i], o - 0.8), 0.8 * line.worn(LEN[i], o + 0.8)) : 1 - step(0.25, 0.6, Math.abs(o) / F[i]));
    const clear = (i, o) => 1 - step(0.06, 0.34, worn(i, o));
    // ---- where the line runs at each point, evened over some 14 m: its two sides (metres to the right of the road's middle)
    const low = new Float32Array(N), high = new Float32Array(N), even = (a) => { const b = a.slice(); for (let i = 0; i < N; i++) { let t = 0; for (let k = -3; k <= 3; k++) t += b[(i + k + N) % N]; a[i] = t / 7; } };
    for (let i = 0; i < N; i++) {
      let top = 0, at = 0;
      for (let o = -F[i]; known && o <= F[i]; o += 0.25) { const w = line.worn(LEN[i], o); if (w > top) { top = w; at = o; } }
      let a = at, b = at;
      if (top > 0.1) { while (a > -F[i] && line.worn(LEN[i], a - 0.25) > 0.12) a -= 0.25; while (b < F[i] && line.worn(LEN[i], b + 0.25) > 0.12) b += 0.25; } else { a = -0.35 * F[i]; b = -a; }
      low[i] = a; high[i] = b;
      if (jobs.late()) yield;
    }
    even(low); even(high);
    // ---- the rubber the bends leave: how much at each point (to 1), + where it lies to the line's right. A tyre sheds it as it is leaned on, and it comes to
    // rest a little further on; nothing where the line itself has taken all the road there is on that side
    const ridge = new Float32Array(N), lies = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      let t = 0;
      for (let k = -9; k <= 4; k++) t += turn[(i + k + N) % N] / 14;
      const out = t > 0 ? -1 : 1, left = out > 0 ? F[i] - high[i] : F[i] + low[i];
      ridge[i] = out * step(0.035, 0.2, Math.abs(t)) * step(0.4, 1.5, left) * (0.5 + 0.7 * swell(i / 5.3, 91));
      lies[i] = 0.75 + 0.55 * swell(i / 6.7, 93);
    }
    // (d: m past the line's outer side. Heaped within half a metre of its middle, then thinner and thinner)
    const heap = (i, o) => {
      const r = ridge[i];
      if (!r) return 0;
      const d = r > 0 ? o - high[i] : low[i] - o, q = d - lies[i];
      return Math.abs(r) * step(0.05, 0.5, d) * (1.7 * step(1.0, 0.1, Math.abs(q)) + 0.4 * step(4.2, 0.3, q));
    };
    // the drift course's black as the lap's points have it: its two sides there and how much lies along each
    const dLow = new Float32Array(N), dHigh = new Float32Array(N), dL = new Float32Array(N), dR = new Float32Array(N);
    for (const c of COURSE) if (c.i >= 0) { const o = (c.x - P[c.i][0]) * NORM[c.i][0] + (c.z - P[c.i][1]) * NORM[c.i][1]; dLow[c.i] = o + c.low; dHigh[c.i] = o + c.high; dL[c.i] = c.l; dR[c.i] = c.r; }
    const shed = (i, o) => { const a = dLow[i] - o, b = o - dHigh[i]; return 0.9 * (dL[i] * step(-0.5, 0.2, a) * step(2.6, 0.3, a) + dR[i] * step(-0.5, 0.2, b) * step(2.6, 0.3, b)); };
    // how readily dust flies up under a wheel there: next to none by the line, an eighth of the kit's own from some five metres off its middle (Martin, 29 Dec 2026: "the main
    // asphalt road is failry dusty and it rhows it up. reduce it on the asphalt circuit everywhere"). The rallycross's gravel has a cloud of its own (`bed` above)
    const airy = (i, o) => 0.01 + 0.12 * step(1.5, 4.8, Math.abs(o - 0.5 * (low[i] + high[i])));
    const powder = (i, o) => {
      let w = 0;
      for (const [s, sd, long, much] of POWDER) {
        const u = (LEN[i] - LEN[s]) / long;
        if (u < 0 || u > 1) continue;
        const mid = sd * (F[s] * 0.42 + 0.9) + 0.5 * Math.sin(u * 4) * sd, d = Math.abs(o - mid) / (0.55 + 0.45 * Math.sin(3.14 * u));
        w = Math.max(w, much * step(1.5, 0.35, d) * step(0, 0.12, u) * step(1, 0.6, u));
      }
      return w;
    };
    // ---- the fine bits: how much of each kind (rubber, grit, needles, soil, powder, dust) lies o metres to the right of lap point i
    const weigh = (i, o, W) => {
      const s = o > 0 ? 1 : -1, a = Math.abs(o), e = F[i] - a, f = a / F[i], c = clear(i, o), blot = 0.45 + 0.9 * swell(i / 7.3, s * 5 + 9), edge = step(2.6, 0.2, e);
      W[0] = Math.min(1, c * (0.05 + 0.08 * step(0.3, 0.8, f)) * blot + heap(i, o) + shed(i, o));
      W[1] = Math.min(1, c * (0.06 + 0.2 * edge) * blot + (0.35 + 0.65 * c) * 0.85 * wide[s][i] * step(3.4, 0.3, e) * (0.55 + 0.6 * swell(i / 3.1, s + 71)));
      W[2] = Math.min(1, (0.25 + 0.75 * c) * wood[s][i] * (0.95 * step(2.1, 0.15, e) + 0.10 * step(0.2, 0.7, f)));
      W[3] = Math.min(1, (0.45 + 0.55 * c) * (1.0 * cut[s][i] * step(1.9, 0.1, e) + 0.12 * step(0.8, 0.05, e) * blot));
      W[4] = powder(i, o);
      W[5] = c * Math.min(1, 0.16 + 0.8 * f * f * blot + 0.45 * wide[s][i] * edge + 0.3 * edge * blot);
      W[6] = airy(i, o);
    };
    // ---- the coarse ones
    const list = litter.list(), e = 0.5;
    let q = 0;
    const lay = (kind, i, o, size, on = 0) => { const t = (hash(++q, i) - 0.5) * 2; layAt(kind, i, P[i][0] + NORM[i][0] * o - NORM[i][1] * t, P[i][1] + NORM[i][1] * o + NORM[i][0] * t, size, on); };
    const layAt = (kind, i, x, z, size, on = 0) => {
      const y = floor(x, z, i);
      if (Math.abs(y - Y[i]) > 1.2) return;
      const gx = on ? 0 : (floor(x + e, z, i) - floor(x - e, z, i)) / (2 * e), gz = on ? 0 : (floor(x, z + e, i) - floor(x, z - e, i)) / (2 * e);
      list.put(kind, x, y, z, hash(q, 3) * 6.283, size, hash(q, 7), Math.abs(gx) < 0.3 ? gx : 0, Math.abs(gz) < 0.3 ? gz : 0);
    };
    // how many at a point: a number with a fraction, the fraction by chance
    const some = (n, i, k) => Math.floor(n + hash(i * 3.7, k)), big = (a, b, k) => a + (b - a) * hash(q + 0.5, k) ** 2.2;
    for (const s of [1, -1]) {
      for (let i = 0; i < N; i++) {
        const h = F[i], blot = 0.3 + 1.2 * swell(i / 6.1, s * 7 + 3), at = (from, to, p, k) => s * (h - from - (to - from) * hash(q * 1.7 + i, k) ** p);
        const drop = (kind, n, from, to, p, a, b, k, keep = 0) => { for (let j = some(n, i + j0, k); j > 0; j--) { const o = at(from, to, p, k + j); if (hash(q, k + 50) < Math.max(keep, clear(i, o))) lay(kind, i, o, big(a, b, k)); else q++; } }, j0 = s * 0.31;
        // rubber: a few anywhere off the line, and the ridge past it in a turn
        drop('roll', 0.13 * blot, 0.3, h * 0.72, 1, 0.9, 2.4, 11); drop('crumb', 0.17 * blot, 0.25, h * 0.78, 1, 0.8, 2.3, 12); drop('shred', 0.008, 0.3, h * 0.7, 1, 0.7, 1.3, 25);
        const r = ridge[i] * s;
        if (r > 0) for (let j = some(HEAP * r, i, 26); j > 0; j--) {
          const u = hash(q, 27), a = hash(q, 28) + hash(q, 29) - 1, d = u < 0.72 ? lies[i] + 0.75 * a : 0.5 + 4.2 * hash(q, 30) ** 1.7, o = s * ((s > 0 ? high[i] : -low[i]) + d), k = hash(q, 31);
          if (d > 0.1 && Math.abs(o) < h + 0.1) lay(k < 0.36 ? 'roll' : k < 0.985 ? 'crumb' : 'shred', i, o, k < 0.985 ? 1.3 + 2.5 * hash(q, 32) ** 1.8 : big(0.7, 1.3, 32)); else q++;
        }
        // stones: dragged in where cars run wide or bare sand lies beside the road
        const g = wide[s][i] * (0.4 + 0.9 * swell(i / 3.1, s + 71));
        drop('stone', 0.10 * blot + 5.5 * g, 0, 3.2, 1.6, 0.7, 2.4, 13); drop('pebble', 0.05 * blot + 2.2 * g, 0, 2.6, 1.7, 0.8, 2.5, 14);
        // earth and turf at the inside, where wheels cut in (not swept off by the line: each lap brings new)
        const c = cut[s][i];
        if (c > 0) {
          drop('soil', 5.5 * c * blot, -0.1, 2.4, 1.7, 0.8, 3.2, 15, 0.45); drop('clod', 0.7 * c, -0.05, 1.5, 1.5, 0.4, 1.05, 16, 0.5); drop('turf', 0.9 * c, -0.05, 1.7, 1.5, 0.6, 1.4, 17, 0.45);
          // (and some crumbs left on the kerb itself)
          if (kerb[s][i]) { for (let j = some(2.2 * c, i, 18); j > 0; j--) lay(hash(q, 19) < 0.8 ? 'soil' : 'turf', i, s * (h + 0.2 + (kerbWide - 0.3) * hash(q, 20)), big(0.6, 2.4, 21), 1); }
        }
        // needles in drifts along the edge by the woods, a cone and a twig now and then
        const w = wood[s][i];
        if (w > 0.02) { drop('needles', 5 * w, -0.1, 2.3, 1.8, 0.8, 1.7, 22, 0.2); drop('cone', 0.42 * w, 0, h * 0.7, 1.6, 0.8, 1.5, 23, 0.1); drop('twig', 0.5 * w, 0, h * 0.8, 1.6, 0.6, 1.8, 24, 0.1); }
        if (jobs.late()) yield;
      }
    }
    // along the drift course: heaped just past the black on both sides, then thinner out to the road's edge
    for (const c of COURSE) {
      for (const s of [-1, 1]) for (let j = some(DRIFT_HEAP * (s < 0 ? c.l : c.r) * (0.35 + 1.1 * swell(c.x / 6 + c.z / 9, s + 95)), c.x, 41 + s); j > 0; j--) {
        const u = hash(++q, 42), d = u < 0.7 ? 0.25 + 0.6 * (hash(q, 43) + hash(q, 44) - 1) : 0.3 + 3.2 * hash(q, 45) ** 1.6, o = s < 0 ? c.low - d : c.high + d, t = hash(q, 46), k = hash(q, 47);
        if (o < -c.el || o > c.er) continue;
        const x = c.x + c.nx * o - c.nz * t, z = c.z + c.nz * o + c.nx * t;
        if (c.i >= 0 && hash(q, 48) > 0.25 + 0.75 * clear(c.i, (x - P[c.i][0]) * NORM[c.i][0] + (z - P[c.i][1]) * NORM[c.i][1])) continue;      // (few where the laps themselves go)
        layAt(k < 0.36 ? 'roll' : k < 0.97 ? 'crumb' : 'shred', c.by, x, z, k < 0.97 ? 1.2 + 2.5 * hash(q, 49) ** 1.8 : big(0.7, 1.3, 49));
      }
      if (jobs.late()) yield;
    }
    yield* litter.build(group, list, { P, NORM, left: F, right: F, Y, y: floor, weigh });
  }
  return { build, update: (at, own, dt, others) => litter?.update(at, own, dt, others), info: () => litter?.info() || null, litter };
}
