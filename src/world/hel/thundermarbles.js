// The rubber that races leave on the Helsinki Thunder circuit (Martin, 26 Dec 2026: "add marbles to thunder track, feel free ot be generous with them"): tyres shed it as
// they are leaned on, the cars sweep their own line clean of it, and between concrete walls it has nowhere to go. So a ridge of it lies along both sides of the
// line all the way round, thick on the outside of each bend from its middle to well past it, thicker too where they brake, and what rolls on ends at the wall's
// foot. The line itself is clean. The bits are Blender's (tools/race/blender/litter.py) and how a tyre throws them is src/race/litter.js; here is only
// where they lie. Only for the eye: no grip and no lap knows of them. `?marbles=0` without.
import { jobs } from '../../jobs.js';
import { BITS } from '../../race/litter.js';
import { bends } from '../hml/tarmac.js';
import { GAPS, HEIGHTS, N, P, find } from './thunderplan.js';
import { own } from './thunderwear.js';

export const MARBLES = !/[?&]marbles=0/.test(location.search);
// (from black to dark grey with dust. Three times as light until 30 Dec 2026, as black ones alone do not show on the new tarmac under that sky; but the cars' lamps came in the
// meantime and light whatever is pale: "the chunkier marbles looka bit liek stones, i think it comes from the front lights" (Martin). So the bigger a bit is the blacker: `dusty` below)
const DUSTY = { phone: 1, glow: 0.13, pale: 1.9, tint: [0x7a7875, 0xffffff] };
export const RUBBER = { roll: { ...BITS.roll, ...DUSTY, see: 29, cap: 1300 }, crumb: { ...BITS.crumb, ...DUSTY, see: 28, cap: 3400 }, shred: { ...BITS.shred, ...DUSTY, see: 34, cap: 120 } };

const HEAP = 54;                             // bits a station (2 m) where a ridge is at its thickest
const LOOSE = 7;                           // ... and strewn from there to the wall, on each side
const FOOT = 14;                             // ... and at the foot of the wall on the outside of a bend
const INSIDE = 0.5;                          // the share of all that which lies on the inside of a bend (30 Dec 2026, Martin: "remove half of the marbles from the inside lines")
const PHONE = 0.4;                           // (the share of them a phone has: fewer are laid there, not thrown away again)
const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return own(i, k) * (1 - w) + own(i + 1, k) * w; };
const at = (i) => (i + 2 * N) % N;

// L: the list the bits go on (litter.js); h(x, z): the road's height; line: the worn line (thunderline.js) or null. Gives back what the fine bits are laid by
// (litterfine.js). What goes over every station or bit is a plain function: in the generator itself each number of it is garbage, which a phone's memory holds for a while at the start
export function* layMarbles(L, h, line, phone) {
  for (let k = 0; line && !line.loaded() && k < 400; k++) yield 'wait';               // (its file; without it the middle of the road counts as driven)
  const known = !!line?.loaded(), LEN = new Float64Array(N + 1);
  for (let i = 0; i < N; i++) { const a = P[i], b = P[at(i + 1)]; LEN[i + 1] = LEN[i] + Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2); }
  // ---- each station's way across the road, evened over 16 m as the line's own picture has it (lapline.js), and how far the walls stand along it to the left (-) and the right (+)
  const NORM = [], left = new Float32Array(N), right = new Float32Array(N);
  const reach = (i, s, nx, nz) => {
    let o = 1;
    while (o < 13) { const q = find(P[i][0] + nx * s * (o + 0.5), P[i][1] + nz * s * (o + 0.5)); if (q.i < 0 || q.out > -0.05) break; o += 0.5; }
    for (let d = 0.25; d > 0.05; d /= 2) { const q = find(P[i][0] + nx * s * (o + d), P[i][1] + nz * s * (o + d)); if (q.i >= 0 && q.out < -0.05) o += d; }
    (s < 0 ? left : right)[i] = o;
  };
  const acrossAt = (i) => {
    const a = P[at(i - 4)], b = P[at(i + 4)], x = b[0] - a[0], z = b[1] - a[1], l = Math.sqrt(x * x + z * z) || 1;
    NORM.push([-z / l, x / l]); reach(i, -1, -z / l, x / l); reach(i, 1, -z / l, x / l);
  };
  for (let i = 0; i < N; i++) { acrossAt(i); if (jobs.late()) yield; }
  // ---- where the line runs: its two sides at each station (m to the right of the lap's own middle), evened over some 14 m
  const low = new Float32Array(N), high = new Float32Array(N), even = (a) => { const b = a.slice(); for (let i = 0; i < N; i++) { let t = 0; for (let k = -3; k <= 3; k++) t += b[at(i + k)]; a[i] = t / 7; } };
  const lineAt = (i) => {
    let top = 0, mid = 0;
    for (let o = -left[i]; known && o <= right[i]; o += 0.25) { const w = line.worn(LEN[i], o); if (w > top) { top = w; mid = o; } }
    let a = mid, b = mid;
    if (top > 0.1) { while (a > -left[i] && line.worn(LEN[i], a - 0.25) > 0.14) a -= 0.25; while (b < right[i] && line.worn(LEN[i], b + 0.25) > 0.14) b += 0.25; } else { a = -0.35 * left[i]; b = 0.35 * right[i]; }
    low[i] = a; high[i] = b;
  };
  for (let i = 0; i < N; i++) { lineAt(i); if (jobs.late()) yield; }
  even(low); even(high);
  // ---- how much lies on each side: a little all the way; the outside of a bend from its middle on, far more; both sides where they brake for one
  const turn = bends(P), lean = new Float32Array(N), INN = { 1: new Float32Array(N).fill(1), '-1': new Float32Array(N).fill(1) }, brake = new Float32Array(N), much = { 1: new Float32Array(N), '-1': new Float32Array(N) }, lies = { 1: new Float32Array(N), '-1': new Float32Array(N) }, room = (s, i) => (s > 0 ? right[i] - high[i] : left[i] + low[i]);
  const OUT = { 1: new Float32Array(N), '-1': new Float32Array(N) }, outer = (s, i) => OUT[s][i];
  const shares = () => {
    for (let i = 0; i < N; i++) { let t = 0; for (let k = -11; k <= 2; k++) t += turn[at(i + k)] / 14; lean[i] = t; }
    // (the inside, of a gentle bend too: what is left there goes down to the half and back over some 50 m, so no ridge ends at one spot)
    for (let i = 0; i < N; i++) { let t = 0; for (let k = -12; k <= 12; k++) t += lean[at(i + k)] / 25; INN[t > 0 ? 1 : -1][i] = 1 - (1 - INSIDE) * step(0.008, 0.035, Math.abs(t)); }
    for (let i = 0; i < N; i++) { let t = 0; for (let k = 5; k <= 26; k++) t = Math.max(t, Math.abs(lean[at(i + k)]) * step(27, 16, k)); brake[i] = step(0.09, 0.26, t) * step(0.12, 0.04, Math.abs(lean[i])); }
    // (the outside of a bend, and on past it for some 50 m, less and less: there the cars still slide out and what they shed is thrown that way)
    for (const s of [1, -1]) for (let i = 0; i < N; i++) { let t = 0; for (let k = 0; k < 26; k++) { const v = lean[at(i - k)]; if (v * s < 0) t = Math.max(t, step(0.03, 0.17, Math.abs(v)) * (1 - k / 26)); } OUT[s][i] = t; }
    for (const s of [1, -1]) for (let i = 0; i < N; i++) {
      const out = outer(s, i), inn = lean[i] * s > 0 ? step(0.05, 0.2, lean[i] * s) : 0;
      much[s][i] = INN[s][i] * step(0.35, 1.1, room(s, i)) * (0.45 + 0.85 * swell(i / 5.3, 91 + s)) * Math.min(1.15, 0.65 * (1 - 0.6 * inn) + 0.7 * out + 0.35 * brake[i]);
      lies[s][i] = Math.min(0.6 * room(s, i), 0.6 + 0.6 * swell(i / 6.7, 95 + s));                                       // (m past the line's side: the ridge's middle)
    }
  };
  shares();
  yield;
  // ---- the ones a wheel throws
  let q = 0;
  const lay = (s, i, d) => {
    const o = s > 0 ? high[i] + d : -low[i] + d, t = 2 * own(q, 96) - 1, k = own(q, 97), x = P[i][0] + NORM[i][0] * o * s - NORM[i][1] * t, z = P[i][1] + NORM[i][1] * o * s + NORM[i][0] * t, w = find(x, z);
    if (w.i < 0 || w.out > -0.04) return;
    const y = h(x, z), kind = k < 0.3 ? 'roll' : k < 0.986 ? 'crumb' : 'shred', big = own(q, 99), dusty = own(q, 100) ** 1.8 * (1 - 0.85 * step(0.15, 0.7, big));
    L.put(kind, x, y, z, own(q, 98) * 6.283, kind === 'shred' ? 0.8 + 0.7 * big : 1.2 + 1.5 * big + 1.2 * big ** 8, dusty, (h(x + 0.3, z) - y) / 0.3, (h(x, z + 0.3) - y) / 0.3);
  };
  const share = phone ? PHONE : 1, some = (n, i, k) => Math.floor(n * share + own(i * 3.7, k)), open = (s, i) => { for (const g of GAPS) if (g[0] === -s && i > g[1] - 1 && i < g[2] + 1) return true; return false; };
  const layAt = (s, i) => {
    const m = much[s][i], wide = room(s, i);
    if (wide < 0.15) return;
    for (let j = some(HEAP * m, i, 101 + s); j > 0; j--) { q++; lay(s, i, Math.max(0.08, lies[s][i] + 0.7 * (own(q, 102) + own(q, 103) - 1))); }
    for (let j = some(LOOSE * INN[s][i] * (0.35 + 0.65 * swell(i / 9.1, 104 + s) + 1.4 * outer(s, i)) * Math.min(1, wide / 3), i, 106 + s); j > 0; j--) { q++; lay(s, i, 0.3 + (wide - 0.3) * own(q, 107) ** 1.5); }
    // (what rolled on lies in the corner under the wall; none where a street comes in and there is no wall)
    if (!open(s, i)) for (let j = some(FOOT * INN[s][i] * (0.15 + 0.85 * outer(s, i)) * (0.3 + swell(i / 3.7, 108 + s)), i, 110 + s); j > 0; j--) { q++; lay(s, i, wide - 0.05 - 0.45 * own(q, 111) ** 2); }
  };
  for (const s of [1, -1]) for (let i = 0; i < N; i++) { layAt(s, i); if (jobs.late()) yield; }
  // ---- and the fine: how much of it o metres to the right of a station's middle
  const weigh = (i, o, W) => {
    const s = o > (low[i] + high[i]) / 2 ? 1 : -1, d = s > 0 ? o - high[i] : low[i] - o, u = d - lies[s][i], m = much[s][i], by = room(s, i) - d;
    W[0] = d < 0 ? 0 : Math.min(1, step(0.05, 0.45, d) * (m * (2.2 * step(1.4, 0.3, Math.abs(u)) + 0.9 * step(4.5, 0.3, u)) + INN[s][i] * (0.12 + 0.16 * swell(i / 7.3, 112 + s))) + (0.15 + 0.6 * outer(s, i)) * step(0.7, 0.1, by));
    // (and the dust nobody sweeps off with it, a little sand in it: on a dark new stretch the rubber shows on that)
    W[5] = d < 0 ? 0 : Math.min(1, step(0.1, 1.2, d) * (0.3 + 0.5 * m * step(2.4, 0.3, Math.abs(u)) + 0.3 * swell(i / 11.3, 114 + s)));
    W[1] = W[5] * 0.3;
  };
  // (asked and drawn at the ridge's own places: the wall, half a metre before it, half way, the ridge's outer slope, its crown on both sides, the line)
  const half = 7, cols = new Float32Array(N * half * 2);
  for (const s of [1, -1]) for (let i = 0; i < N; i++) {
    const wide = Math.max(0, room(s, i)), m = lies[s][i], d = [0, m - 0.4, m + 0.4, m + 1.25, 0.5 * (m + 1.25 + wide - 0.5), wide - 0.5, wide];
    for (let k = 0, v = 0; k < half; k++) { v = Math.max(v, Math.min(wide, d[k])); cols[i * half * 2 + (s > 0 ? half + k : half - 1 - k)] = s > 0 ? high[i] + v : low[i] - v; }
  }
  return { cols, P, NORM, left, right, Y: HEIGHTS, y: (x, z) => h(x, z), weigh, dust: false, pale: 2 };
}
