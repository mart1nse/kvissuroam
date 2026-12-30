// Pirita convent (St Bridget's, 1407-1436, burnt 1577), the ruin beside Kloostri tee, seen from the Pirita-Kose lap
// (Martin's landmark list, 28 Nov 2026). From the Maa-amet oblique air photos of May 2024 (four sides), the stamp-free
// air photo for the plan and the LOD2 model for the heights. The model had the church as a closed box with a gable
// and the convent's low ruins as little houses, all with generated windows; they are hidden (bases 501, 377, 478, 520,
// 527 for the church, 462, 207, 514 for the ruins in '0_0') and drawn again (the gatehouse on Kloostri tee keeps its
// block, white with its orange roof):
//   - the roofless church, 62.8 x 28.7 m: limestone walls 16.3 m high with their tall pointed window openings, the
//     wall pillars inside between the side chapels, the dark floor with its pale middle walk;
//   - the west gable rising to 36 m with its blind niches, its door and windows and the red capping on its slopes;
//   - the low walls of the convent round the cloister north of the church and the rooms south and east of it.
// Open to the sky for the cars too: the hidden blocks' roofs are left out of the roof grids and their footprints freed
// of the map's walls, so a car that jumps in comes down on the church's floor and leaves by the west door.
// Built in steps through the work queue when the car comes within 600 m (the lap passes 120 m away).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const KEY = '0_0', X0 = -800, Z0 = -800;
const W = -638.7, E = -575.9, N = -393.5, S = -364.8, H = 16.3, T = 1.6;   // the church's outer faces, wall height
const ZM = (N + S) / 2;
const PILLARS = [-632, -625, -618, -611, -604, -597, -590, -583];          // the wall pillars inside, along both sides
const COL = { stone: 0x9b978d, stone2: 0x8f8b82, low: 0xa29e94, floor: 0x5e6064, walk: 0xb4b1a8, cap: 0xa4412f, niche: 0x6d6a63, hole: 0x3b3a38 };
// the convent's low walls, [x0, z0, x1, z1, height] (measured on the air photo)
const LOW = [
  [-621, -446, -621, -408, 1.6], [-614, -442, -614, -408, 1.4], [-621, -445, -564, -445, 1.8], [-614, -440, -587, -440, 1.2],
  [-587, -440, -587, -408, 1.6], [-572, -442, -572, -410, 1.5], [-587, -433, -572, -433, 1.1], [-587, -426, -572, -426, 1.1],
  [-587, -417, -572, -417, 1.1], [-621, -408, -614, -408, 1.0], [-587, -409, -572, -409, 1.0],
  [-630, -419, -620, -419, 0.9], [-630, -419, -630, -410, 0.9], [-630, -410, -620, -410, 0.9], [-620, -419, -620, -410, 0.9],
  [-605, -422, -595, -422, 0.9], [-595, -422, -595, -412, 0.9], [-610, -412, -595, -412, 0.9], [-610, -419, -610, -412, 0.9],
  [-563, -439, -563, -342, 1.8], [-576, -390, -560, -390, 1.0], [-576, -382, -563, -382, 1.0],
  [-637, -363, -572, -363, 1.2], [-636, -356, -608, -356, 1.0], [-636, -363, -636, -356, 1.0], [-626, -363, -626, -356, 0.9],
  [-616, -363, -616, -356, 0.9], [-608, -363, -608, -356, 1.0],
  [-589, -362, -589, -339, 1.6], [-576, -362, -576, -339, 1.6], [-589, -339, -576, -339, 1.6], [-589, -350, -576, -350, 1.0],
];

const HIDDEN = [501, 377, 478, 520, 527, 462, 207, 514];                      // the map's blocks of the church and the ruins
export function piritaKloosterWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [
    { base: 501, x: -607, z: ZM, wall: COL.stone, roof: COL.stone, reach: 40, hide: true },
    { base: 377, x: -607, z: -397, wall: COL.stone, roof: COL.stone, reach: 35, hide: true },
    { base: 478, x: -575, z: -376, wall: COL.stone, roof: COL.stone, reach: 14, hide: true },
    { base: 520, x: -582.6, z: -363.5, wall: COL.stone, roof: COL.stone, reach: 10, hide: true },
    { base: 527, x: -635, z: -399, wall: COL.stone, roof: COL.stone, reach: 10, hide: true },
    { base: 462, x: -590, z: -418, wall: COL.low, roof: COL.low, reach: 32, hide: true },
    { base: 207, x: -573, z: -390, wall: COL.low, roof: COL.low, reach: 50, hide: true },
    { base: 514, x: -582.5, z: -351, wall: COL.low, roof: COL.low, reach: 14, hide: true },
    // the white gatehouse with its orange roof on Kloostri tee, as the photos show it
    { base: 602, x: -689.1, z: -376.7, wall: 0xefece4, roof: 0xc8642e, reach: 6, plain: true },
    { base: 605, x: -686, z: -370.6, wall: 0xefece4, roof: 0xc8642e, reach: 6, plain: true },
  ]);
}

export function createPiritaKlooster(scene, world, { shadows = true, busy = () => false } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const inChurch = (x, z) => x > W - 1 && x < E + 1 && z > N - 1 && z < S + 1;
  world.addClearing({ test: inChurch });
  // open to the sky (Martin, 29 Nov 2026: "can i jump into the roofless ruins with the tesla?"): the map's blocks
  // here are hidden, so their roofs are no ground for a car either, and their footprints are freed of the map's
  // walls; the walls drawn here stand in for them (their solids, put in when it is built)
  world.dropRoofs?.(HIDDEN.map((base) => ({ base, x0: -645, z0: -460, x1: -555, z1: -330 })));
  world.addFree([{ x: -600, z: -396, yaw: 0, hx: 42, hz: 59 }]);

  function* build() {
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    // a wall from a to b, `t` thick and `h` high, its foot at the lowest ground along it; openings [along, width, y0, y1]
    // get pointed heads (two narrowing steps above y1)
    // (its top and openings measured from `ref`, the church's own ground, or else the ground along it on average)
    const wall = (a, b, t, h, col, openings = [], solid = true, ref = null) => {
      const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L, yaw = Math.atan2(-dz, dx);
      let lo = Infinity, sum = 0;
      for (let k = 0; k <= 4; k++) { const y = world.heightAt(a[0] + dx * k / 4, a[1] + dz * k / 4); lo = Math.min(lo, y); sum += y / 5; }
      const base = ref ?? sum, g = Math.min(lo, base) - 0.4, top = base + h;
      const piece = (s0, s1, y0, y1) => {
        if (s1 - s0 < 0.02 || y1 - y0 < 0.02) return;
        const sm = (s0 + s1) / 2; p.box(s1 - s0, y1 - y0, t, col, a[0] + ux * sm, (y0 + y1) / 2, a[1] + uz * sm, yaw);
      };
      let s = 0;
      for (const [c, w, o0, o1] of openings.slice().sort((q, r) => q[0] - r[0])) {
        const y0 = base + o0, y1 = base + o1;
        piece(s, c - w / 2, g, top);
        piece(c - w / 2, c + w / 2, g, y0);
        for (const [f, ya, yb] of [[0.3, y1, y1 + 0.9], [0.65, y1 + 0.9, y1 + 1.7]]) {
          const fw = (w * f) / 2; piece(c - w / 2, c - w / 2 + fw, ya, yb); piece(c + w / 2 - fw, c + w / 2, ya, yb);
        }
        piece(c - w / 2, c + w / 2, Math.min(top, y1 + 1.7), top);
        s = c + w / 2;
      }
      piece(s, L, g, top);
      if (solid) solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw, hx: L / 2, hz: t / 2 + 0.1, tall: h });
      return base;
    };
    // ---- the long walls, a window in each bay
    const G = world.heightAt(-607, ZM);                                                 // the church's floor
    const bays = PILLARS.slice(0, -1).map((x, k) => (x + PILLARS[k + 1]) / 2 - W);
    const sideWin = [[3.2, 1.7, 6.5, 11.6], ...bays.map((c) => [c, 1.9, 6, 11.8]), [E - 3.2 - W, 1.7, 6.5, 11.6]];
    wall([W, N + T / 2], [E, N + T / 2], T, H, COL.stone, sideWin, true, G);
    yield;
    wall([W, S - T / 2], [E, S - T / 2], T, H, COL.stone, sideWin, true, G);
    yield;
    // ---- the east wall with its three tall windows, the west front below the gable with its door and two windows
    const span = S - N;
    wall([E - T / 2, N + T], [E - T / 2, S - T], T, H, COL.stone, [[span / 2 - 7.5, 2.4, 4.5, 12.5], [span / 2 - T, 2.8, 3.8, 13.2], [span / 2 + 4.3, 2.4, 4.5, 12.5]], true, G);
    yield;
    const gw = wall([W + 0.9, N], [W + 0.9, S], 1.8, H, COL.stone2, [[span / 2 - 7, 2.2, 5, 11.5], [span / 2, 3.6, 0, 6.5], [span / 2 + 7, 2.2, 5, 11.5]], false, G);
    // (the west door is open: a car drives in through it, the wall either side of it a solid)
    for (const [z0, z1] of [[N, ZM - 1.8], [ZM + 1.8, S]]) solids.push({ x: W + 0.9, z: (z0 + z1) / 2, yaw: Math.PI / 2, hx: (z1 - z0) / 2, hz: 1, tall: H });
    yield;
    // the gable: a triangle up to 36 m, its red capping and the blind niches in it
    {
      const half = span / 2, top = 36 - H;
      const tri = new THREE.Shape([new THREE.Vector2(-half, 0), new THREE.Vector2(half, 0), new THREE.Vector2(0, top)]);
      const gx = keep(new THREE.ExtrudeGeometry(tri, { depth: 1.8, bevelEnabled: false }).rotateY(Math.PI / 2));
      const y0 = gw + H - 0.05;
      p.add(gx, COL.stone2, W, y0, ZM);
      const cap = new THREE.Shape([new THREE.Vector2(-half - 0.25, -0.1), new THREE.Vector2(0, top + 0.45), new THREE.Vector2(half + 0.25, -0.1),
        new THREE.Vector2(half - 0.45, -0.1), new THREE.Vector2(0, top - 0.25), new THREE.Vector2(-half + 0.45, -0.1)]);
      p.add(keep(new THREE.ExtrudeGeometry(cap, { depth: 2.2, bevelEnabled: false }).rotateY(Math.PI / 2)), COL.cap, W - 0.2, y0, ZM);
      for (const [dz, w, h0, h1] of [[0, 2.2, 1.5, 15.5], [-3.6, 1.8, 1.5, 11.5], [3.6, 1.8, 1.5, 11.5], [-7.2, 1.6, 1.5, 7.5], [7.2, 1.6, 1.5, 7.5], [-10.6, 1.3, 1.2, 3.6], [10.6, 1.3, 1.2, 3.6]]) {
        p.box(0.12, h1 - h0, w, COL.niche, W - 0.04, y0 + (h0 + h1) / 2, ZM + dz);
        p.box(0.12, 0.6, w * 0.55, COL.niche, W - 0.04, y0 + h1 + 0.3, ZM + dz);
      }
      p.box(0.12, 1.3, 1.3, COL.hole, W - 0.05, y0 + 9, ZM - 1.6); p.box(0.12, 1.3, 1.3, COL.hole, W - 0.05, y0 + 9, ZM + 1.6);
    }
    yield;
    // ---- inside: the wall pillars between the chapels, the floor and its middle walk
    for (const x of PILLARS) {
      for (const [z0, dir] of [[N + T, 1], [S - T, -1]]) {
        const z = z0 + dir * 1.6, g = Math.min(world.heightAt(x, z), G) - 0.4;
        p.box(1.3, G + H - g, 3.2, COL.stone2, x, (g + G + H) / 2, z);
        solids.push({ x, z, yaw: 0, hx: 0.65, hz: 1.6, tall: H });
      }
    }
    {
      const g = G;
      p.box(E - W - 2 * T, 0.3, S - N - 2 * T, COL.floor, (W + E) / 2 + 0.1, g + 0.02, ZM);
      p.box(E - W - 2 * T - 1, 0.32, 3, COL.walk, (W + E) / 2 + 0.6, g + 0.04, ZM);
      for (let x = W + 8; x < E - 4; x += 7) for (const dz of [-5, 5]) p.box(0.8, 0.34, 0.8, COL.walk, x, g + 0.05, ZM + dz);   // grave slabs
    }
    // a small chapel south of the east end
    wall([-588.2, -363.6], [-577, -363.6], 4.6, 10, COL.stone2);
    yield;
    // ---- the convent's low walls
    for (const [x0, z0, x1, z1, h] of LOW) {
      wall([x0, z0], [x1, z1], 1.0, h, COL.low);
      if (jobs.late()) yield;
    }
    yield 'frame';

    const m = yield* p.meshSteps(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const q of geos) q.dispose();
    yield;
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  const MID = [-607, -395];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 600) return;
      if (![[W, N], [E, S], [-621, -446], [-563, -342]].every((q) => world.ready(q[0], q[1]))) return;
      if (busy()) return;                                        // (out of sight from the velodrome, so never on a lap of it)
      built = true;
      jobs.add(build, 'piritaklooster');
    },
  };
}
