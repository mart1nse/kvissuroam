// The year's fallen leaves in Hämeenlinna and Helsinki (Martin, 25 Dec 2026: "seeing a lot of leaves here and then which play when you drive
// thorugh them and swirl around would be a perfect way to fill the athomsphere"), and the moss and grass that grow out of the
// foot of a kerb and a wall. `?leaves=0` without the leaves, `?moss=0` without the moss.
//
// Nothing is stored and nothing is asked of the maps' tools: a square of 16 m near the car works out for itself what lies there, the same each time
// one comes back, from the trees that stand round it (each kind's own leaves), the kerbs and the walls (the wind lays them along
// those), and what the ground is of (few on the lanes, where the cars' wind has blown them aside). Squares come and go in the
// work queue, a square some tenths of a millisecond. What a leaf does is src/race/litter.js: a wheel and a car's wind throw them up, the
// drifts give off leaves and grow smaller, a gust (src/world/wind.js) takes some along and brings new ones down from the trees.
// Only for the eye. The shapes are Blender's (tools/fin/blender/nature.py -> public/data/nature/ground.bin).
import { SURFACE } from '../data.js';
import { jobs } from '../../jobs.js';

const has = (k) => typeof location === 'undefined' || !new RegExp(`[?&]${k}=0`).test(location.search);
export const LEAVES = has('leaves'), MOSS = has('moss');

// (calm: straw, ochre and brown, no fire red; Martin, the same evening: "not too dramatic with the gold and red")
export const FALLEN = {
  birch: { rough: 'leaf', see: 34, lift: 1.7, out: 1.5, spin: 3, float: 2.4, sway: 0.25, curl: 0.8, whirl: 3.8, wind: 1, air: 2.4, cap: 1200, glow: 0.12, spare: 260, phone: 0.4, tint: [0xf2cf74, 0xc09a52] },
  lime: { rough: 'leaf', see: 36, lift: 1.6, out: 1.5, spin: 3, float: 2.4, sway: 0.25, curl: 0.8, whirl: 3.8, wind: 1, air: 2.4, cap: 1200, glow: 0.12, spare: 220, phone: 0.4, tint: [0xe0ca76, 0xab925a] },
  oak: { rough: 'leaf', see: 38, lift: 1.4, out: 1.5, spin: 2, float: 2.0, sway: 0.2, curl: 0.7, whirl: 3.8, wind: 0.9, air: 2.2, cap: 520, glow: 0.12, spare: 120, phone: 0.4, tint: [0xcfa067, 0x946c48] },
  maple: { rough: 'leaf', see: 42, lift: 1.5, out: 1.5, spin: 2, float: 2.8, sway: 0.3, curl: 0.9, whirl: 3.8, wind: 1, air: 2.4, cap: 1050, glow: 0.12, spare: 200, phone: 0.4, tint: [0xf0b765, 0xbd7a50] },
  small: { rough: 'leaf', see: 52, stay: true, shade: 0.3, breaks: ['birch', 7], wind: 0.8, air: 1.6, cap: 420, phone: 0.45, tint: [0xf0cd78, 0xbf9c5c] },
  large: { rough: 'leaf', see: 54, stay: true, shade: 0.3, breaks: ['maple', 6], wind: 0.8, air: 1.6, cap: 320, phone: 0.45, tint: [0xeab36c, 0xb98058] },
  smallrow: { rough: 'leaf', see: 52, stay: true, shade: 0, breaks: ['birch', 8], wind: 0.8, air: 1.8, cap: 300, phone: 0.5, tint: [0xf0cd78, 0xbf9c5c] },
  largerow: { rough: 'leaf', see: 54, stay: true, shade: 0, breaks: ['maple', 7], wind: 0.8, air: 1.8, cap: 260, phone: 0.5, tint: [0xeab36c, 0xb98058] },
  seam: { see: 24, stay: true, shade: 0.5, cap: 260, phone: 0.3 },
  tuft: { see: 26, stay: true, shade: 0.7, cap: 70, phone: 0.3 },
};
// a tree's kind (src/trees/kinds.js; the older maps' numbers under 16 alike) -> its leaf; a conifer has none
const LEAF_OF = { 0: 'lime', 1: 'birch', 2: 'oak', 3: 'birch', 7: 'maple', 8: 'birch', 9: 'lime', 10: 'birch' };

const C = 16, STEP = 1.6, N = C / STEP;
// a figure in 0..1 of a place, and the same drawn out smoothly over the ground
const part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
function broad(x, z, size) {
  const a = Math.floor(x / size), b = Math.floor(z / size), u = x / size - a, v = z / size - b, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v);
  return (part(a, b) * (1 - s) + part(a + 1, b) * s) * (1 - t) + (part(a, b + 1) * (1 - s) + part(a + 1, b + 1) * s) * t;
}
const soft = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

export function createFallen(litter, world, { phone = false, wind, keepOut = null }) {
  const R = phone ? 36 : 54, cells = new Map(), want = [], trees = new Float32Array(64 * 4), leafOf = new Array(64), G = new Float32Array(2);
  let nt = 0, job = null, ax = 1e9, az = 1e9, laid = 0, ms = 0;
  const DX = [1, -1, 0, 0], DZ = [0, 0, 1, -1];

  // the leafy trees whose leaves reach the square: x, z, how far they lie round it, its height
  function treesOf(x0, z0) {
    nt = 0;
    world.treesNear(x0 + C / 2, z0 + C / 2, C * 0.71 + 13, (s, i) => {
      const r = s.trees, o = i * 6, leaf = LEAF_OF[r[o + 5] & 15];
      if (leaf === undefined || nt >= 64) return;
      const k = nt * 4; trees[k] = r[o] + wind.x * 2.4; trees[k + 1] = r[o + 2] + wind.y * 2.4; trees[k + 2] = Math.max(2.5, r[o + 4] * 0.5) + 5; trees[k + 3] = r[o + 3]; leafOf[nt++] = leaf;
    });
  }
  let best = -1;
  function under(x, z) {
    let w = 0; best = -1;
    for (let k = 0; k < nt; k++) {
      const dx = x - trees[k * 4], dz = z - trees[k * 4 + 1], d = Math.sqrt(dx * dx + dz * dz) / trees[k * 4 + 2];
      if (d < 1.35) { const v = 1 - soft(0.55, 1.35, d); if (v > w) { w = v; best = k; } }
    }
    return w;
  }
  const slope = (x, z, ax, az) => { const g = (world.bareAt(x + ax * 0.5, z + az * 0.5) - world.bareAt(x - ax * 0.5, z - az * 0.5)); return Math.max(-0.5, Math.min(0.5, g)); };
  function footOf(x, z, q, k0, far) { let lo = 0, hi = far; for (let n = 0; n < 5; n++) { const m = (lo + hi) / 2; if (world.kerbAt(x + DX[q] * m, z + DZ[q] * m) - k0 > 0.05) hi = m; else lo = m; } return lo; }
  // the foot of a kerb within 0.9 m: G is the way to it, the answer how far (-1: none, or it stands on the kerb itself)
  function kerbFoot(x, z) {
    const k0 = world.kerbAt(x, z);
    for (let q = 0; q < 4; q++) if (world.kerbAt(x + DX[q] * 0.9, z + DZ[q] * 0.9) - k0 > 0.05) {
      // (which way it runs: straight across from two points beside the first, on the side where its foot is found)
      const lo = footOf(x, z, q, k0, 0.9), ex = DZ[q], ez = DX[q];
      let l2 = footOf(x + ex * 0.5, z + ez * 0.5, q, k0, 1.4), lean = (l2 - lo) / 0.5;
      if (l2 < 0.05 || l2 > 1.3) { l2 = footOf(x - ex * 0.5, z - ez * 0.5, q, k0, 1.4); lean = l2 < 0.05 || l2 > 1.3 ? 0 : (lo - l2) / 0.5; }
      const il = 1 / Math.sqrt(1 + lean * lean);
      G[0] = (DX[q] - ex * lean) * il; G[1] = (DZ[q] - ez * lean) * il;
      return lo * il;
    }
    return -1;
  }

  // one row of a square's points: what lies at each
  function row(bits, x0, z0, j) {
    for (let i = 0; i < N; i++) {
      const p = part(x0 + i * 7.13, z0 + j * 3.71), q = part(z0 + i * 5.3, x0 - j * 9.7), r = part(p * 91.7 + i, q * 57.1 + j);
      const x = x0 + (i + p) * STEP, z = z0 + (j + q) * STEP, w = under(x, z), lot = soft(0.34, 0.72, broad(x, z, 6.5)), here = soft(0.5, 0.85, broad(x + 400, z - 90, 37));
      const D = w * (0.75 + 1.1 * lot) + 0.34 * here * lot + 0.09;
      const wall = world.sdfAt(x, z);
      if (wall < 0.08) continue;                                               // (in a house)
      const grass = world.surfaceAt(x, z);
      if (grass === SURFACE.WATER || (keepOut && keepOut(x, z))) continue;
      const hard = grass === SURFACE.PAVED;
      // along a kerb or a wall they gather, and there the moss grows
      let foot = -1, wallFoot = false;
      if (hard) { foot = kerbFoot(x, z); }
      if (foot < 0 && wall < 1.1) { world.sdfGrad(x, z, G); G[0] = -G[0]; G[1] = -G[1]; foot = Math.max(0, wall - 0.04); wallFoot = true; }
      if (foot >= 0 && MOSS && r < (wallFoot ? 0.5 : 0.62) * (0.35 + 0.65 * soft(0.3, 0.7, broad(x, z, 11)))) {
        const sx = x + G[0] * (foot - 0.015), sz = z + G[1] * (foot - 0.015);
        bits.put('seam', sx, world.heightAt(sx - G[0] * 0.03, sz - G[1] * 0.03), sz, Math.atan2(-G[0], -G[1]) + (q > 0.5 ? Math.PI : 0), 0.75 + 0.6 * q, 0.5, slope(sx, sz, 1, 0), slope(sx, sz, 0, 1));
        if (p > 0.86) bits.put('tuft', sx - G[0] * 0.05, world.heightAt(sx - G[0] * 0.05, sz - G[1] * 0.05), sz - G[1] * 0.05, q * 6.283, 0.55 + 0.6 * r, 0.5);
      }
      if (!LEAVES || (nt === 0 && foot < 0 && r > 0.35)) continue;                // (out in the open, no leafy tree within some 20 m: a few that the wind brought, no heaps)
      const much = foot >= 0 ? D * 2.6 + 0.2 * lot : hard ? D * 0.7 : D;
      if (part(r * 37.3, p * 11.9) > much) continue;
      const leaf = best >= 0 ? leafOf[best] : ['birch', 'lime', 'maple'][(q * 3) | 0], big = leaf === 'maple' || leaf === 'oak';
      let lx = x, lz = z, turn = p * 6.283;
      if (foot >= 0) { const to = foot - (wallFoot ? 0.05 : 0.015); lx += G[0] * to; lz += G[1] * to; turn = Math.atan2(-G[0], -G[1]); }
      const y = foot >= 0 ? world.heightAt(lx - G[0] * 0.05, lz - G[1] * 0.05) : world.heightAt(lx, lz), gx = slope(lx, lz, 1, 0), gz = slope(lx, lz, 0, 1);
      if (foot >= 0 ? much > 0.25 : (!hard && r > 0.3 && nt > 0) || (w > 0.35 && lot > 0.25)) bits.put(foot >= 0 ? (big ? 'largerow' : 'smallrow') : big ? 'large' : 'small', lx, y, lz, turn, 0.8 + 0.5 * r, part(p, r), gx, gz);
      // and loose ones beside it
      for (let n = 1 + ((w * 3.4 + lot * 0.8 + r) | 0); n > 0; n--) {
        const a = part(n + p, q) * 6.283, d = 0.3 + 1.1 * part(q, n * 1.7 + r), ox = foot >= 0 ? lx - G[0] * (0.1 + d * 0.8) + G[1] * Math.cos(a) * d : lx + Math.cos(a) * d, oz = foot >= 0 ? lz - G[1] * (0.1 + d * 0.8) - G[0] * Math.cos(a) * d : lz + Math.sin(a) * d;
        bits.put(best >= 0 || n > 1 ? leaf : 'birch', ox, world.heightAt(ox, oz), oz, a * 3, 0.85 + 0.55 * part(a, r), part(a, q), gx, gz);
      }
    }
  }

  // (a pavement can come after its map square: the ground of a square is asked now and then whether it is still what its leaves were laid on)
  const ground = (a, b) => { let s = 0; for (let q = 0; q < 9; q++) s += world.heightAt((a + 0.17 + 0.33 * (q % 3)) * C, (b + 0.17 + 0.33 * ((q / 3) | 0)) * C); return s; };
  let asked = null;
  function check() {
    if (!asked) asked = cells.entries();
    const n = asked.next();
    if (n.done) { asked = null; return; }
    const [k, c] = n.value;
    if (Math.abs(ground(c.a, c.b) - c.g) < 0.02) return;
    litter.drop(c.h); cells.delete(k); want.again = 2;
  }

  function wanted(x, z) {
    want.length = 0;
    for (let a = Math.floor((x - R) / C); a <= Math.floor((x + R) / C); a++) for (let b = Math.floor((z - R) / C); b <= Math.floor((z + R) / C); b++) {
      const dx = (a + 0.5) * C - x, dz = (b + 0.5) * C - z, d = dx * dx + dz * dz;
      if (d < R * R && !cells.has(a * 65536 + b)) want.push([d, a, b]);
    }
    want.sort((p, q) => q[0] - p[0]);
  }
  function* lay() {
    for (const [k, c] of cells) {
      const dx = (c.a + 0.5) * C - ax, dz = (c.b + 0.5) * C - az;
      if (dx * dx + dz * dz > (R + 20) * (R + 20)) { litter.drop(c.h); cells.delete(k); if (jobs.late()) yield; }
    }
    wanted(ax, az);
    while (want.length) {
      const [, a, b] = want.pop(), x0 = a * C, z0 = b * C;
      if (!world.ready(x0 + 1, z0 + 1) || !world.ready(x0 + C - 1, z0 + C - 1)) continue;      // (its map square is not in yet: asked again as the car goes on)
      const t0 = performance.now(), bits = litter.list(); let used = 0;
      treesOf(x0, z0);
      for (let j = 0; j < N; j++) { row(bits, x0, z0, j); if (jobs.late()) { yield; treesOf(x0, z0); } }
      cells.set(a * 65536 + b, { a, b, g: ground(a, b), h: litter.add(bits) }); laid++; ms += performance.now() - t0;
      if (jobs.late()) yield;
    }
    job = null;
  }

  // a few come down from the trees while a gust goes through them
  let shedAt = 0;
  function shed(gustAt, now, x, z) {
    if (now < shedAt) return;
    shedAt = now + (phone ? 0.5 : 0.16);
    const a = Math.random() * 6.283, d = 4 + 22 * Math.random();
    let n = 0, tx = 0, tz = 0, th = 0, tr = 0, leaf = null;
    world.treesNear(x + Math.cos(a) * d, z + Math.sin(a) * d, 7, (s, i) => { const r = s.trees, l = LEAF_OF[r[i * 6 + 5] & 15]; if (l !== undefined && Math.random() * ++n < 1) { tx = r[i * 6]; tz = r[i * 6 + 2]; th = r[i * 6 + 3]; tr = r[i * 6 + 4] * 0.42; leaf = l; } });
    if (!leaf) return;
    const g = gustAt(tx, tz);
    if (Math.random() > 0.12 + g) return;
    const b = Math.random() * 6.283, px = tx + Math.cos(b) * tr, pz = tz + Math.sin(b) * tr;
    litter.fall(leaf, px, world.heightAt(px, pz) + th * (0.45 + 0.35 * Math.random()), pz, Math.random(), wind.x * (0.3 + 1.7 * g), wind.y * (0.3 + 1.7 * g));
  }

  return {
    // as the car goes: squares that come into reach are queued, those left behind let go
    update(car) {
      const dx = car.x - ax, dz = car.z - az;
      if (!job || job.done) check();
      if (job && !job.done) { if (dx * dx + dz * dz > 3600) { ax = car.x; az = car.z; wanted(ax, az); } return; }
      if (dx * dx + dz * dz < 36 && !(want.again > 0 && --want.again === 0)) return;
      ax = car.x; az = car.z;
      job = jobs.add(lay, 'fallen leaves');
      if (cells.size < 4) want.again = 60;                                      // (the ground was not in yet: soon again)
    },
    shed,
    info: () => ({ cells: cells.size, laid, ms: +(ms / Math.max(1, laid)).toFixed(2) }),
  };
}
