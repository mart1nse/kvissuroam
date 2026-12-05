// Pärnu's river mouth (Martin, 5 Dec 2026: "high definition replicas of the top10"): the stone mole out into the bay,
// the yacht harbour on the river, and the villa quarter's two big houses in their own colours, from the Land Board's
// oblique air photos of 2023 and 2024 (measured, never pasted).
//   - the mole: the map has it as a bare strip; the real one is a heap of granite boulders either side of the path, so
//     boulders are laid along both edges where the ground meets the water, a light on its post at the tip;
//   - the yacht harbour: four floating piers with finger berths and yachts, the long pier beside them, the club house in
//     pale plaster under red-brown roofs;
//   - Ammende villa in its ochre brick under pale metal roofs, the Kuursaal in pale yellow boards under grey-blue roofs.
// The mole is built in four stretches, each when the car comes within 450 m, all in plain colours (one mesh a stretch).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { rnd } from '../../race/landmarks.js';
import { shapes, boat } from '../tln/piritasild.js';

export function riverWalls(walls) {
  addHouseColours(walls, '4_4', 1760, 1760, [
    ...[1955, 1980].map((z) => ({ base: 172, x: 2313, z, wall: 0xe8e2d2, roof: 0x9a5f4e, reach: 30 })),
  ]);
  addHouseColours(walls, '5_5', 2400, 2400, [
    ...[2463, 2478, 2492].flatMap((x) => [2570, 2588].map((z) => ({ base: 180, x, z, wall: 0xc9906f, roof: 0xdfe2e4, reach: 20 }))),
    ...[2572, 2594, 2616].flatMap((x) => [2990, 3012, 3034].map((z) => ({ base: 212, x, z, wall: 0xefe3b4, roof: 0x9fb0bf, reach: 24 }))),
  ]);
}

const MOLE = [[1773, 2832], [1712, 2939], [1667, 3016], [1316, 3609], [925, 4079], [868, 4169]];
const ROCK = [0x8d8a86, 0x9a9690, 0x7f7d7b, 0xa39c93, 0x8a8479];

// a boulder: a six-sided lump, its top smaller and off-centre
function rock(K, R, x, z, y0, r, h) {
  const n = 6, a0 = R() * 6.28, hex = ROCK[(R() * ROCK.length) | 0], tx = (R() - 0.5) * r * 0.5, tz = (R() - 0.5) * r * 0.5, sq = 0.7 + R() * 0.5;
  const lo = [], hi = [];
  for (let j = 0; j < n; j++) {
    const a = a0 + (j / n) * Math.PI * 2, rr = r * (0.8 + R() * 0.4);
    lo.push([x + Math.cos(a) * rr, y0, z + Math.sin(a) * rr * sq]);
    hi.push([x + tx + Math.cos(a) * rr * 0.55, y0 + h * (0.85 + R() * 0.3), z + tz + Math.sin(a) * rr * 0.55 * sq]);
  }
  for (let j = 0; j < n; j++) K.quad(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j], hex, 0.78 + 0.22 * Math.abs(Math.cos(a0 + j)));
  for (let j = 1; j < n - 1; j++) K.tri(hi[0], hi[j], hi[j + 1], hex, 1.04);
}

function moleAt(s) {
  for (let i = 0; i + 1 < MOLE.length; i++) {
    const a = MOLE[i], b = MOLE[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (s <= l || i + 2 === MOLE.length) { const f = Math.min(1, s / l); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
    s -= l;
  }
  return MOLE[0];
}
// the mole from s0 to s1 metres along its line
function moleStretch(s0, s1, seed) {
  return function* (world, group, shadows) {
    const K = shapes(), R = rnd(seed), wl = world.waterLevelAt ? world.waterLevelAt(900, 4100) : world.meta.riverLevel;
    let s = 0;
    for (let i = 0; i + 1 < MOLE.length; i++) {
      const a = MOLE[i], b = MOLE[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
      for (let t = Math.max(0, s0 - s); t < l && s + t < s1; t += 1.9) {
        const cx = a[0] + ux * t, cz = a[1] + uz * t;
        for (const sd of [-1, 1]) {
          // out from the path to where the ground goes under the water: the boulders lie on that slope
          let e = 2.2;
          while (e < 14 && world.heightAt(cx - uz * sd * e, cz + ux * sd * e) > wl + 0.25) e += 0.6;
          if (e >= 14) continue;                                                     // (dry land beside it: the mole's root)
          for (let k = 0; k < 2; k++) {
            const o = e - 0.9 + k * 1.5 + (R() - 0.5) * 0.8, x = cx - uz * sd * o + (R() - 0.5), z = cz + ux * sd * o + (R() - 0.5);
            const g = Math.max(world.heightAt(x, z), wl - 0.5), r = 0.9 + R() * 0.8;
            rock(K, R, x, z, g - 0.35, r, (k ? 0.55 : 0.95) * r + 0.25);
          }
        }
        if (jobs.late()) yield;
      }
      s += l;
    }
    if (s1 > 1700) {
      // the light at the tip: a white post with a green band and its lamp
      const [x, z] = [870.5, 4165], g = world.heightAt(x, z);
      K.box(x, z, g - 0.2, g + 0.5, 1.6, 1.6, 0.5, 0xb9b6b0);
      K.post(x, z, g + 0.5, g + 5.2, 0.22, 0xeeeeea, 8); K.post(x, z, g + 3.4, g + 4.2, 0.24, 0x6fae8c, 8); K.post(x, z, g + 5.2, g + 5.7, 0.3, 0x4a4f55, 8, 0.2);
    }
    yield 'frame';
    const m = K.mesh(false);
    if (m) { m.userData.within = 900; group.add(m); }
  };
}

// --------------------------------------------------------------------------------------------------- the yacht harbour
const PIERS = [[[2152.6, 1918.0], [2190.2, 1984.7]], [[2213.8, 1881.7], [2250.3, 1949.7]], [[2263.0, 1855.2], [2299.7, 1923.1]], [[2314.0, 1843.7], [2338.9, 1892.1]]];
const LONG = [[2152.4, 2018.6], [2102.9, 1964.8]];
function* harbour(world, group, shadows) {
  const K = shapes(), DECK = 0x8f8a82, FLOAT = 0x5f646a;
  const wl = (x, z) => (world.waterLevelAt ? world.waterLevelAt(x, z) : world.meta.riverLevel);
  const water = (x, z) => world.heightAt(x, z) < wl(x, z) - 0.25;
  const pontoon = (a, b, r, gap) => {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, nx = -uz, nz = ux;
    const y = wl(...a), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], yaw = Math.atan2(-uz, ux);
    K.box(m[0], m[1], y - 0.15, y + 0.15, l, 1.9, yaw, FLOAT, null);
    K.box(m[0], m[1], y + 0.15, y + 0.35, l + 0.2, 2.4, yaw, 0x86817a, DECK);
    for (let s = 0; s <= l; s += 9) for (const sd of [-1, 1]) K.post(a[0] + ux * s + nx * sd * 1.25, a[1] + uz * s + nz * sd * 1.25, y - 0.4, y + 0.85, 0.1, 0x6b6660);
    const len = Math.min(11, (gap - 2.4) / 2 - 0.6);
    for (const side of [-1, 1]) {
      let k = r * 7 + (side > 0 ? 3 : 0), j = 0;
      for (let s = 2.4; s < l - 1.5; s += 3.9, k++, j++) {
        const fx = a[0] + ux * (s + 1.95) + nx * side * (1.2 + len * 0.35), fz = a[1] + uz * (s + 1.95) + nz * side * (1.2 + len * 0.35);
        if (j % 2 === 0 && water(fx, fz)) K.box(fx, fz, y + 0.1, y + 0.3, len * 0.7, 0.6, Math.atan2(-nz * side, nx * side), 0x86817a, DECK);
        if (((k * 37 + 11) % 10) < 4) continue;                                      // (about two berths in five empty)
        const L2 = len - (k % 3) * 0.7, c = [a[0] + ux * s + nx * side * (1.3 + L2 / 2), a[1] + uz * s + nz * side * (1.3 + L2 / 2)];
        if (!water(...c) || !water(c[0] + nx * side * L2 * 0.45, c[1] + nz * side * L2 * 0.45)) continue;
        boat(K, c[0], c[1], -nx * side, -nz * side, L2, 2.8 + (k % 2) * 0.5, y, k % 6 === 1 ? 0x2d3a52 : k % 7 === 3 ? 0xd9d4c6 : 0xf3f3f1, k % 5 === 2 ? 0 : 10 + ((k * 3) % 6), k);
      }
    }
  };
  for (const [r, [a, b]] of PIERS.entries()) { pontoon(a, b, r, r === 3 ? 30 : 26); yield; }
  pontoon(LONG[0], LONG[1], 5, 22);
  yield 'frame';
  const m = K.mesh(shadows);
  if (m) { m.userData.within = 1200; group.add(m); }
}

const stretch = (name, s0, s1, seed) => ({ name, at: moleAt((s0 + s1) / 2), need: [moleAt(s0), moleAt(s1)], build: moleStretch(s0, s1, seed) });
const SITES = [
  stretch('mole root', 0, 430, 11), stretch('mole 2', 430, 860, 12), stretch('mole 3', 860, 1290, 13), stretch('mole tip', 1290, 1800, 14),
  { name: 'yacht harbour', at: [2240, 1930], need: [[2110, 1970], [2335, 1850]], build: harbour },
];

export function createRiver(scene, world, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    update(car) {
      if (!car) return;
      for (const [i, s] of SITES.entries()) {
        if (built[i] || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 450 || !world.ready(...s.at) || !s.need.every((q) => world.ready(...q))) continue;
        built[i] = true;
        const group = still(new THREE.Group());
        scene.add(group);
        jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
