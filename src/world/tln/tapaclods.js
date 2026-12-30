// What lies loose on the clay of Tapa's autocross and flies as a car goes over it (Martin, 30 Dec 2026: "lets add marbles to autocross and bikernieki track too"): clods and crumbs
// of dry earth where a tarmac track has its rubber, heaped along the outer side of the worn groove in its bends, thinner on out to the border and few inside; the groove itself is
// clean. It lies on the clods painted into the clay (tapaclay.js) and has their colour. How a tyre throws it is src/race/litter.js, as on every track. Only for the eye: no wheel,
// grip or lap knows of it. `?tapaclods=0` without.
import { jobs } from '../../jobs.js';
import { BITS, LITTER, createLitter } from '../../race/litter.js';
import GROOVE from './tapagroove.json';

const ON = typeof location === 'undefined' || !/[?&]tapaclods=0/.test(location.search);
const HEAP = 44, LOOSE = 4.5, PHONE = 0.4;              // bits a metre where the ridge is at its thickest; a metre anywhere between groove and border; a phone's share
const EDGE = 2;                                       // m from the groove's middle to its side
const CLAY = { see: 34, pale: 2.1, glow: 0.25, shade: 0.6, tint: [0xd2bd92, 0x66543a] };
const KINDS = { clod: { ...BITS.clod, of: 'stone', rough: 'lump', ...CLAY, see: 44 }, soil: { ...BITS.soil, ...CLAY } };

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };

// at(m, off): the place m metres along and off to the left of the course's middle; half(m, side): how far its border is there; h(x, z): the clay's height as it is drawn; may(x, z)
export function createTapaClods({ world, phone = false, sun, P, at, half, h, may }) {
  const litter = ON && LITTER && sun ? createLitter({ world, phone, sun, kinds: KINDS, mayLand: may }) : null;
  const N = P.length, share = phone ? PHONE : 1;
  // how much of a ridge the last bend has left at a metre: + on the left side, - on the right
  function thrown(m) {
    let best = 0;
    for (let k = 0; k <= 24; k += 4) {
      const i = m - k + N, a = P[(i - 9) % N], b = P[i % N], c = P[(i + 9) % N], ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1];
      const t = Math.atan2(ux * vz - uz * vx, ux * vx + uz * vz) / 9, w = Math.min(1, Math.max(0, (Math.abs(t) - 0.008) / 0.03)) * (1 - k / 28);
      if (w > Math.abs(best)) best = t > 0 ? w : -w;
    }
    return best;
  }
  function put(bits, m, off, kind, size, q) {
    const side = off > 0 ? 1 : -1;
    if (Math.abs(off) > half(m, side) - 0.25) return;
    const [x, z] = at(m + hash(q, 5), off), y = h(x, z), gx = world.heightAt(x + 0.5, z) * 2 - world.heightAt(x, z) * 2, gz = world.heightAt(x, z + 0.5) * 2 - world.heightAt(x, z) * 2;
    if (Math.abs(gx) > 0.45 || Math.abs(gz) > 0.45) return;
    bits.put(kind, x, y + 0.01, z, hash(q, 3) * 6.283, size, hash(q, 7), gx, gz);
  }
  function lay(bits, m) {
    const g = -GROOVE.right[m], t = thrown(m), s = t > 0 ? 1 : -1, blot = 0.35 + 1.1 * swell(m / 7, 61);
    for (let j = Math.floor(HEAP * Math.abs(t) * blot * share + hash(m, 62)); j > 0; j--) {
      const q = m * 31 + j * 7.3, u = hash(q, 27), d = u < 0.65 ? 0.8 + 0.8 * (hash(q, 28) + hash(q, 29) - 1) : 0.4 + 3.6 * hash(q, 30) ** 1.5, big = hash(q, 31) < 0.3;
      put(bits, m, g + s * (EDGE + d), big ? 'clod' : 'soil', big ? 1.8 + 3 * hash(q, 32) ** 2 : 1 + 2.4 * hash(q, 32) ** 2, q);
    }
    for (let j = Math.floor(LOOSE * (0.3 + 1.2 * swell(m / 11, 63)) * share + hash(m, 64)); j > 0; j--) {
      const q = m * 23 + j * 9.1, side = hash(q, 41) < 0.5 ? 1 : -1, big = hash(q, 42) < 0.12;
      put(bits, m, g + side * (EDGE + 0.2 + 4 * hash(q, 43)), big ? 'clod' : 'soil', big ? 1.2 + 1.6 * hash(q, 32) ** 2 : 0.6 + 1.3 * hash(q, 32) ** 2, q);
    }
  }
  return {
    *build(group) {
      if (!litter) return;
      const bits = litter.list();
      for (let m = 0; m < N; m++) { lay(bits, m); if (jobs.late()) yield; }
      yield* litter.build(group, bits);
      // (the clay is drawn a little nearer than it lies, over the ground: what lies on it goes nearer still, or all but the largest are under it)
      for (const m of group.children) if (m.name.startsWith('track litter')) { m.material.polygonOffset = true; m.material.polygonOffsetFactor = m.material.polygonOffsetUnits = -4; }
    },
    drive(round, own, dt, others) { if (round) litter?.update(round, own, dt, others); },
    info: () => litter?.info() || null,
  };
}
