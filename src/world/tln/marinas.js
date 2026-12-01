// The two marinas either side of Iglupark (Martin, 1 Dec 2026: "Also add some details on the port and some boats
// perhaps"): Noblessner's pontoons west of the sauna pods and the Seaplane Harbour's three pontoons and three jetties
// by the icebreaker, measured on the Land Board's 10 cm air photo of 2024. Tallinn only.
//   - the pontoons: grey decking on floats, finger piers every second berth, a post now and then;
//   - the yachts, bows in on both sides (about two in five berths empty, one in five a motor boat), their masts, booms and
//     furled sails; along the jetties motor boats lie side on; the big white motor yacht on the harbour's east pier,
//     a white ship and a grey one along Noblessner's breakwater;
// all in one mesh of plain colours (the shapes from piritasild.js), built in a few steps when the car comes within
// 450 m of either marina.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { shapes, boat } from './piritasild.js';

// pontoons with boats both sides: [from, to] on the map
const NOBLESSNER = [
  [[-6578.8, 1100.0], [-6496.3, 1150.0]], [[-6607.5, 1148.8], [-6542.5, 1188.8]], [[-6625.0, 1201.3], [-6572.5, 1233.8]],
  [[-6635.0, 1236.3], [-6593.8, 1262.5]], [[-6452.5, 1006.3], [-6375.0, 1053.8]], [[-6460.0, 1048.8], [-6397.5, 1088.8]],
];
const NOBLESSNER_EMPTY = [[[-6523.8, 1081.3], [-6476.3, 1111.3]]];        // the wide pier with its fingers and no boats
const HARBOUR = [[[-6128, 1050], [-6054, 1050]], [[-6126, 1096], [-6056, 1096]], [[-6128, 1136.8], [-6056, 1136.8]]];
const JETTIES = [[[-6210, 1136.8], [-6210, 1184]], [[-6182, 1138], [-6182, 1184.8]], [[-6152, 1140], [-6152, 1186]]];
// the big ones: middle, the way the bow points, length, beam, hull colour
const BIG = [
  { x: -6036, z: 1069, dx: 0, dz: -1, len: 46, wid: 8.5, hull: 0xf4f4f1 },
  { x: -6616, z: 1090, dx: 0.433, dz: -0.901, len: 30, wid: 6.5, hull: 0xf2f2ef },
  { x: -6595, z: 1042, dx: 0.433, dz: -0.901, len: 36, wid: 6.5, hull: 0x7d858b },
];
const SPOTS = [[-6540, 1150], [-6090, 1110]];

export function createMarinas(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const wl = (x, z) => (world.waterLevelAt ? world.waterLevelAt(x, z) : world.meta.riverLevel);
  const water = (x, z) => world.heightAt(x, z) < wl(x, z) - 0.25;

  function* build() {
    const K = shapes();
    const all = [...NOBLESSNER, ...HARBOUR], DECK = 0x8f8a82, FLOAT = 0x5f646a;
    // a pontoon: the deck on its floats, posts, fingers every second berth on each side with boats (or every 7 m)
    const pontoon = (a, b, r, list, boats) => {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, nx = -uz, nz = ux;
      const y = wl(...a), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], yaw = Math.atan2(-uz, ux);
      K.box(m[0], m[1], y - 0.15, y + 0.15, l, 1.9, yaw, FLOAT, null);
      K.box(m[0], m[1], y + 0.15, y + 0.35, l + 0.2, 2.4, yaw, 0x86817a, DECK);
      for (let s = 0; s <= l; s += 9) for (const sd of [-1, 1]) K.post(a[0] + ux * s + nx * sd * 1.25, a[1] + uz * s + nz * sd * 1.25, y - 0.4, y + 0.85, 0.1, 0x6b6660);
      for (const side of [-1, 1]) {
        // how far the water goes on that side before the next pontoon
        let room = 30;
        for (const [c0, c1] of list) {
          if (c0 === a) continue;
          const cm = [(c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2], d = ((cm[0] - m[0]) * nx + (cm[1] - m[1]) * nz) * side;
          const along = Math.abs((cm[0] - m[0]) * ux + (cm[1] - m[1]) * uz);
          if (d > 0 && along < l) room = Math.min(room, d);
        }
        const len = Math.min(11, (room < 28 ? (room - 2.4) / 2 : 12) - 0.6);
        if (len < 5) continue;
        let k = r * 7 + (side > 0 ? 3 : 0), j = 0;
        for (let s = 2.4; s < l - 1.5; s += 3.9, k++, j++) {
          const fx = a[0] + ux * (s + 1.95) + nx * side * (1.2 + len * 0.35), fz = a[1] + uz * (s + 1.95) + nz * side * (1.2 + len * 0.35);
          if (j % 2 === 0 && water(fx, fz)) K.box(fx, fz, y + 0.1, y + 0.3, len * 0.7, 0.6, Math.atan2(-nz * side, nx * side), 0x86817a, DECK);
          if (!boats || ((k * 37 + 11) % 10) < 4) continue;                          // (about two berths in five empty, as on the air photo)
          const L2 = len - (k % 3) * 0.7, c = [a[0] + ux * s + nx * side * (1.3 + L2 / 2), a[1] + uz * s + nz * side * (1.3 + L2 / 2)];
          if (!water(...c) || !water(c[0] + nx * side * L2 * 0.45, c[1] + nz * side * L2 * 0.45)) continue;
          const sail = k % 5 === 2 ? 0 : 10 + ((k * 3) % 6);
          boat(K, c[0], c[1], -nx * side, -nz * side, L2, 2.8 + (k % 2) * 0.5, y, k % 6 === 1 ? 0x2d3a52 : k % 7 === 3 ? 0xd9d4c6 : 0xf3f3f1, sail, k);
        }
      }
    };
    NOBLESSNER.forEach(([a, b], r) => pontoon(a, b, r, all, true));
    yield;
    NOBLESSNER_EMPTY.forEach(([a, b], r) => pontoon(a, b, 20 + r, all, false));
    HARBOUR.forEach(([a, b], r) => pontoon(a, b, 10 + r, all, true));
    yield;
    // the jetties: a narrow deck, motor boats side on along both sides
    JETTIES.forEach(([a, b], r) => {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, nx = -uz, nz = ux, y = wl(...a);
      K.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, y - 0.2, y + 0.4, l, 2.6, Math.atan2(-uz, ux), 0x86817a, DECK);
      let k = 40 + r * 5;
      for (const side of [-1, 1]) for (let s = 7; s < l - 4; s += 15, k++) {
        if ((k * 3) % 7 === 0) continue;
        const L2 = 11 + (k % 3) * 2, c = [a[0] + ux * s + nx * side * 3.2, a[1] + uz * s + nz * side * 3.2];
        if (water(...c)) boat(K, c[0], c[1], ux, uz, L2, 3.6, y, k % 2 ? 0xf4f4f2 : 0xe6e3da, 0, k);
      }
    });
    yield;
    for (const [i, B] of BIG.entries()) {
      if (!water(B.x, B.z)) continue;
      const y = wl(B.x, B.z);
      boat(K, B.x, B.z, B.dx, B.dz, B.len, B.wid, y, B.hull, 0, i * 3 + 1);
      // the upper decks: two white blocks stepping back, dark windows along them
      const nx = -B.dz, nz = B.dx, yaw = Math.atan2(-B.dz, B.dx);
      K.box(B.x - B.dx * B.len * 0.08, B.z - B.dz * B.len * 0.08, y + 1.6, y + 3.6, B.len * 0.5, B.wid * 0.7, yaw, B.hull === 0x7d858b ? 0x9aa1a6 : 0xf6f6f3);
      K.box(B.x - B.dx * B.len * 0.02, B.z - B.dz * B.len * 0.02, y + 3.6, y + 5.4, B.len * 0.28, B.wid * 0.55, yaw, B.hull === 0x7d858b ? 0xa7aeb2 : 0xf6f6f3);
      for (const sd of [-1, 1]) {
        const o = B.wid * 0.35 + 0.02, p = [B.x - B.dx * B.len * 0.3 + nx * sd * o, B.z - B.dz * B.len * 0.3 + nz * sd * o], q = [B.x + B.dx * B.len * 0.16 + nx * sd * o, B.z + B.dz * B.len * 0.16 + nz * sd * o];
        K.wall(p, q, y + 2.3, y + 3.2, 0x2f3a46);
      }
      K.post(B.x + B.dx * B.len * 0.02, B.z + B.dz * B.len * 0.02, y + 5.4, y + 8.5, 0.12, 0xdadcdd);
    }
    yield;
    const m = K.mesh(shadows);
    if (m) group.add(m);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || !SPOTS.some(([x, z]) => Math.hypot(car.x - x, car.z - z) < 450) || !SPOTS.every(([x, z]) => world.ready(x, z)) || !world.ready(-6420, 1030) || !world.ready(-6610, 1240)) return;
      built = true;
      jobs.add(build, 'marinas');
    },
  };
}
