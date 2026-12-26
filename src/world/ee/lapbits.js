// What lies loose on the timed laps of Tartu, Tallinn, Pärnu and Rapla, and what a car does to it (Martin, 26 Dec 2026, of the table's "loose rubber, stones and leaves on the track":
// "34 (tartu too actually)"): rubber in an uneven ridge past the worn line's outer side in a turn, stones where cars run wide onto bare ground, on the gravel laps stones all over but
// where the wheels go. The rules are Ahvenisto's (src/world/hml/tracklitter.js), a good deal thinner. The leaves are there already, from the trees that stand by.
// `?lapbits=0` without.
//
// Nothing is made for it: the bits go into the one engine the page's leaves have (createLitter in nature.js), 16 m of a lap at a time as the car comes, in the queue, and are let go of
// behind it. Where the line runs is read off its own picture (LINES in src/race/lapline.js), so nothing lies where the cars go. For the eye and the ear alone: no grip and no time knows of it.
import { SURFACE } from '../data.js';
import { jobs } from '../../jobs.js';
import { BITS } from '../../race/litter.js';
import { LINES } from '../../race/lapline.js';

export const LAP_BITS = typeof location === 'undefined' || !/[?&]lapbits=0/.test(location.search);
// (`cap`: the most of a kind that are ever round a car)
export const LAP_KINDS = { roll: { ...BITS.roll, cap: 420 }, crumb: { ...BITS.crumb, cap: 640 }, stone: { ...BITS.stone, cap: 520 }, pebble: { ...BITS.pebble, cap: 300 } };
const TARMAC = ['toome line', 'pirita line', 'audru line', 'rapla kart line'], GRAVEL = ['rallycross line', 'rapla supermoto line'];
const HEAP = 9, LONG = 16, NEAR = 58;                    // rubber bits a metre pair where the ridge is thickest; m of a lap a piece; m from the car a piece is laid

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };
const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export function createLapBits(litter, world) {
  let laps = null, seen = 0, job = null, ax = 1e9, az = 1e9;
  const want = [];
  // a lap's line, cut in pieces of LONG metres: from point to point, its middle
  function known() {
    if (laps && seen === LINES.length) return;
    seen = LINES.length; laps ??= [];
    for (const l of LINES) {
      const gravel = GRAVEL.includes(l.label);
      if ((!gravel && !TARMAC.includes(l.label)) || laps.some((q) => q.l === l)) continue;
      const P = l.lap.pts, N = P.length, cells = [];
      for (let i = 0, s = l.SS[0]; i < N;) { let j = i + 1; while (j < N && l.SS[j] - s < LONG) j++; const m = P[(i + j) >> 1]; cells.push({ i, j, x: m[0], z: m[1], h: null }); i = j; s = l.SS[j]; }
      laps.push({ l, P, N, gravel, cells });
    }
  }
  const O = { x: 0, z: 0, nx: 0, nz: 0 };
  function at(L, i, along) {                            // (the way across the lap at a point, to the driver's right)
    const a = L.P[(i - 1 + L.N) % L.N], b = L.P[(i + 1) % L.N], p = L.P[i], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz) || 1;
    O.nx = -dz / l; O.nz = dx / l; O.x = p[0] + dx / l * along; O.z = p[1] + dz / l * along;
  }
  // how much a lap turns at a point, over some 14 m each way: + to the right, a figure a metre
  function turnAt(L, i, m) {
    const S = L.l.SS, k = Math.max(1, Math.round(m / Math.max(0.5, S[L.N] / L.N))), a = L.P[(i - k + L.N) % L.N], b = L.P[i], c = L.P[(i + k) % L.N];
    const ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1];
    return Math.atan2(ux * vz - uz * vx, ux * vx + uz * vz) / (k * S[L.N] / L.N);
  }
  function lay(L, c, bits) {
    const S = L.l.SS, worn = L.l.worn;
    for (let i = c.i; i < c.j; i++) {
      const len = S[i + 1] - S[i], s = S[i], t = turnAt(L, i, 14), out = t > 0 ? -1 : 1, before = Math.abs(turnAt(L, (i - Math.round(14 / Math.max(0.5, len)) + L.N) % L.N, 14));
      let lo = 0, hi = 0, top = 0;
      for (let o = -7; o <= 7; o += 0.5) { const w = worn(s, o); if (w > 0.12) { if (o < lo || !top) lo = o; if (o > hi || !top) hi = o; top = Math.max(top, w); } }
      if (!top) { lo = -1.2; hi = 1.2; }
      const edge = out > 0 ? hi : -lo, much = len * 0.5, blot = 0.5 + 0.7 * swell(s / 11, 91);
      const put = (kind, o, size, q) => {
        at(L, i, (hash(q, 5) - 0.5) * len);
        const x = O.x + O.nx * o, z = O.z + O.nz * o;
        if (world.surfaceAt(x, z) !== SURFACE.PAVED && !L.gravel) return;
        const y = world.heightAt(x, z), gx = world.heightAt(x + 0.4, z) - world.heightAt(x - 0.4, z), gz = world.heightAt(x, z + 0.4) - world.heightAt(x, z - 0.4);
        if (Math.abs(gx) > 0.12 || Math.abs(gz) > 0.12) return;      // (a kerb's edge)
        bits.put(kind, x, y, z, hash(q, 3) * 6.283, size, hash(q, 7), gx / 0.8, gz / 0.8);
      };
      const some = (n, k) => Math.floor(n + hash(i * 3.7, k));
      if (!L.gravel) {
        // the ridge: heaped some three quarters of a metre past the line, thinner on out
        const r = step(0.006, 0.03, Math.abs(t)) * blot;
        for (let j = some(HEAP * r * much, 26); j > 0; j--) {
          const q = i * 31 + j * 7.3, u = hash(q, 27), d = u < 0.72 ? 0.9 + 0.8 * (hash(q, 28) + hash(q, 29) - 1) : 0.6 + 3.2 * hash(q, 30) ** 1.7;
          if (d > 0.15) put(hash(q, 31) < 0.4 ? 'roll' : 'crumb', out * (edge + d), 1.2 + 2.1 * hash(q, 32) ** 1.8, q);
        }
        // stones on the way out of a bend, and a few anywhere off the line
        const g = step(0.008, 0.03, before) * (0.3 + swell(s / 6, 71));
        for (let j = some((1.5 * g + 0.12) * much, 13); j > 0; j--) { const q = i * 17 + j * 5.1, d = 1.2 + 3 * hash(q, 33); put(hash(q, 34) < 0.7 ? 'stone' : 'pebble', out * (edge + d), 0.7 + 1.4 * hash(q, 35) ** 2, q); }
      } else for (let j = some(2.6 * blot * much, 14); j > 0; j--) {
        const q = i * 13 + j * 9.7, o = (hash(q, 36) - 0.5) * 9;
        if (worn(s, o) < 0.25) put(hash(q, 37) < 0.6 ? 'stone' : 'pebble', o, 0.8 + 1.9 * hash(q, 38) ** 2, q);
      }
    }
  }
  function* build() {
    for (const L of laps) for (const c of L.cells) if (c.h !== null) { const dx = c.x - ax, dz = c.z - az; if (dx * dx + dz * dz > (NEAR + 26) * (NEAR + 26)) { litter.drop(c.h); c.h = null; if (jobs.late()) yield; } }
    while (want.length) {
      const [, L, c] = want.pop();
      if (c.h !== null || !world.ready(c.x, c.z)) continue;
      const bits = litter.list();
      lay(L, c, bits); c.h = litter.add(bits);
      if (jobs.late()) yield;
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
        for (let q = 0; q < L.cells.length; q++) {
          const c = L.cells[q], dx = c.x - ax, dz = c.z - az, d = dx * dx + dz * dz;
          if (c.h === null ? d < NEAR * NEAR : false) want.push([d, L, c]); else if (c.h !== null && d > (NEAR + 26) * (NEAR + 26)) old = true;
        }
      }
      if (!want.length && !old) return;
      want.sort((a, b) => b[0] - a[0]);
      job = jobs.add(build, 'loose bits on the lap');
    },
    info: () => ({ laps: laps?.map((L) => `${L.l.label} ${L.cells.filter((c) => c.h !== null).length}/${L.cells.length}${L.l.loaded() ? '' : ' (no line yet)'}`) }),
  };
}
