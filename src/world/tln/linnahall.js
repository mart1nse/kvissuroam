// Linnahall (the 1980 concert hall and ice rink by the sea, Martin's landmark list, 28 Nov 2026), from the Maa-amet
// oblique air photos of May 2024 (four sides), the stamp-free air photo for the plan and the LOD2 model with the ground
// for the levels. The LOD2 block (base 185 in '-7_4') keeps its stepped shape: it gets the grey limestone with no
// generated windows (the colour survey's nine points on it all get the same look). Drawn here:
//   - on the promenade roof (10.3 m) the row of ten planters down its middle, each with its dark north wall, the bench
//     along it and two lamp posts, and the two stair hatches near the south end;
//   - on the pier the heliport building (its LOD2 piece, base 234 in '-7_3', is hidden): the west wing, the dark glass
//     roof at the north, the raised helipad with its yellow ring and H, the east part with its row of arches;
//   - the south stairs up from the street onto the promenade roof are a ramp for the car over the map's steps;
//   - the pier's tip: the two arms with their picnic tables, the broad steps down to the round platform at the water
//     and the concrete blocks on the deck. The arms, steps and platform are ground for the car (a slab).
// Built in steps through the work queue when the car comes within 500 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const KEY = '-7_4', BASE = 185, X0 = -5280, Z0 = 1760;
const KEY2 = '-7_3', BASE2 = 234, Z02 = 1120;
const YP = 0.073;                                                           // the promenade's axis: 4 degrees off north
const AX = [Math.sin(YP), Math.cos(YP)], AC = [Math.cos(YP), -Math.sin(YP)];   // along it (to the south), across (to the east)
const COL = {
  wall: 0xa9a69e, roof: 0x8e8c86, rim: 0x8d8f8f, bed: 0x77784a, dark: 0x4f5256, wood: 0x6b5a48, post: 0x3a3c40, lamp: 0xdedbd0,
  hatch: 0x9c9a94, well: 0x34363a, step: 0x6d6f72,
  deck: 0xa8a49a, deck2: 0x9a968d, disc: 0xb3afa6, block: 0xb9b5ab, table: 0x8a6a48,
  heli: 0xb8b4aa, heliRoof: 0x8f8d88, westRoof: 0x5f6266, eastRoof: 0xa3a19b, glass: 0x26303c, rib: 0xd8d8d4, pink: 0xb58a78,
  paint: 0xfafaf5, yellow: 0xd9b43a, arch: 0x2e3034,
};
const SEA = -1.5;                                                           // where the pier's walls go down to
const DECK = 2.5, LOW = 1.1;                                                // the arms' top, the round platform's

// the pier's tip as ground: [x0, x1, z0, z1, top] (measured on the air photo, in the map's x and z)
const ARMS = [[-5300.6, -5282.5, 1664.8, 1689.5], [-5320.6, -5315, 1667, 1689.5], [-5315, -5300.6, 1666, 1669.2], [-5261.25, -5241.25, 1660.3, 1686]];
const STEPS = { x0: -5281.9, x1: -5258.5, z0: 1678, z1: 1689.5, n: 7 };
const NECK = [-5275, -5268, 1673.5, 1678];
const DISC = { x: -5271.75, z: 1669, r: 5.6 };
const stepTop = (z) => LOW + (Math.min(STEPS.n - 1, Math.max(0, Math.floor(((z - STEPS.z0) / (STEPS.z1 - STEPS.z0)) * STEPS.n))) + 1) * ((DECK - LOW) / STEPS.n);
const inR = (r, x, z) => x >= r[0] && x <= r[1] && z >= r[2] && z <= r[3];
function pierTop(x, z) {
  for (const r of ARMS) if (inR(r, x, z)) return DECK;
  if (x >= STEPS.x0 && x <= STEPS.x1 && z >= STEPS.z0 && z <= STEPS.z1) return stepTop(z);
  if (inR(NECK, x, z) || Math.hypot(x - DISC.x, z - DISC.z) <= DISC.r) return LOW;
  return -Infinity;
}
// picnic tables on the arms, the concrete blocks on the deck
const TABLES = [[-5292.6, 1671.5], [-5292.6, 1676.5], [-5292.6, 1681.5], [-5292.6, 1685.5], [-5251.5, 1667], [-5251.5, 1670.5], [-5251.5, 1674], [-5251.5, 1678.5]];
const BLOCKS = [[-5308.5, 1695.9], [-5301.5, 1694.8], [-5296.3, 1694.4], [-5287.8, 1694], [-5267.9, 1695], [-5265.4, 1696.5], [-5251.6, 1697.5], [-5243.1, 1696], [-5234.3, 1697.9],
  [-5297.3, 1702.8], [-5292.8, 1705.6], [-5261.3, 1704], [-5256.9, 1704], [-5233, 1705], [-5305.9, 1713.8], [-5303, 1722.5], [-5226.1, 1719.4]];
// the heliport building, boxes [x0, x1, z0, z1, top, roof colour]
const HELI = [
  [-5294.6, -5279, 1716, 1746.9, 6.3, COL.westRoof],                       // the west wing, its dark roof
  [-5280.25, -5255.25, 1706.25, 1719.4, 5.6, COL.heli],                    // under the glass roof
  [-5255.25, -5239.4, 1708.5, 1722, 6.0, COL.eastRoof],
  [-5255.25, -5240.6, 1704.75, 1708.5, 4.2, COL.pink],
  [-5278.75, -5253.5, 1719.4, 1750, 7.2, COL.heliRoof],                    // the helipad
  [-5254.4, -5239.4, 1722, 1751, 6.0, COL.eastRoof],
  [-5294.6, -5276.6, 1746.9, 1755, 4.8, COL.eastRoof],
  [-5278.75, -5253.5, 1750, 1755, 6.0, COL.eastRoof],
];
const PAD = { x: -5266.25, z: 1737.1, top: 7.2 };
// the two broad flights of stairs at the south end, up from the street to the promenade roof (Martin, 29 Nov 2026: "can
// I drive up the stairs of the linnahall and then on top of it?"), in the promenade's frame from O: s along it (to the
// south), v across (to the east). The map has them as steps 0.6 m to the metre with two landings, from the street at
// s 8 to the roof at s -8.4; a car drives a ramp over the steps' noses (never more than 0.45 m over a landing), their
// footprint freed of the map's wall, on a little further onto the roof so that the car is up on it before the wall
// ends
const O_ST = [-5236, 2106];
const STAIRS = [[-27.4, -3.7], [3.5, 26.7]], S_TOP = -8.4, S_FOOT = 8, S_IN = -11, ROOF = 10.42;
const stairSV = (x, z) => [(x - O_ST[0]) * AX[0] + (z - O_ST[1]) * AX[1], (x - O_ST[0]) * AC[0] + (z - O_ST[1]) * AC[1]];
const stairXZ = (s, v) => [O_ST[0] + AX[0] * s + AC[0] * v, O_ST[1] + AX[1] * s + AC[1] * v];

export function linnahallWalls(walls) {
  const look = { roof: COL.roof, reach: 250, plain: true };
  const a = walls && walls.sectors && walls.sectors[KEY];
  const extra = a && ((walls.extra ||= {})[KEY] ||= {});
  let seen = false;
  if (a) for (let i = 0; i < a.length; i += 4) if (a[i] === BASE) { a[i + 3] = (a[i + 3] & 0x1000000) | COL.wall; extra[i / 4] = { ...extra[i / 4], ...look }; seen = true; }
  if (!seen) addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -5255, z: 1940, wall: COL.wall, ...look }]);
  // the heliport's LOD2 piece: drawn here
  const b = walls && walls.sectors && walls.sectors[KEY2];
  const extra2 = b && ((walls.extra ||= {})[KEY2] ||= {});
  seen = false;
  if (b) for (let i = 0; i < b.length; i += 4) if (b[i] === BASE2) { extra2[i / 4] = { ...extra2[i / 4], roof: COL.heli, reach: 30, hide: true }; seen = true; }
  if (!seen) addHouseColours(walls, KEY2, X0, Z02, [{ base: BASE2, x: -5268, z: 1714, wall: COL.heli, roof: COL.heli, reach: 30, hide: true }]);
}

export function createLinnahall(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  world.addSlab({ x0: -5321, x1: -5241, z0: 1660, z1: 1690, at: pierTop });
  // the south stairs: ramps over the steps (the street's height at their foot, read as it is asked: the map may
  // not be there yet), their footprint free of the map's wall
  for (const [v0, v1] of STAIRS) {
    const cs = [[S_IN, v0], [S_IN, v1], [S_FOOT, v0], [S_FOOT, v1]].map(([a, b]) => stairXZ(a, b));
    world.addSlab({
      x0: Math.min(...cs.map((c) => c[0])), x1: Math.max(...cs.map((c) => c[0])), z0: Math.min(...cs.map((c) => c[1])), z1: Math.max(...cs.map((c) => c[1])),
      at(x, z) {
        const [s, v] = stairSV(x, z);
        if (s < S_TOP || s > S_FOOT || v < v0 || v > v1) return -Infinity;
        const [fx, fz] = stairXZ(S_FOOT, v), g = world.heightAt(fx, fz);
        return g + ((ROOF - g) * (S_FOOT - s)) / (S_FOOT - S_TOP);
      },
    });
    const [cx, cz] = stairXZ((S_IN + S_FOOT + 1) / 2, (v0 + v1) / 2);
    world.addFree([{ x: cx, z: cz, yaw: YP, hx: (v1 - v0) / 2, hz: (S_FOOT + 1 - S_IN) / 2 }]);
  }

  function* build() {
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    const g0 = (x, z) => world.heightAt(x, z);
    // a box over a map rectangle from `bot` to `top`, standing as a solid
    const rect = (x0, x1, z0, z1, bot, top, col, solid = true) => {
      const x = (x0 + x1) / 2, z = (z0 + z1) / 2;
      p.box(x1 - x0, top - bot, z1 - z0, col, x, (top + bot) / 2, z, 0);
      if (solid) solids.push({ x, z, yaw: 0, hx: (x1 - x0) / 2, hz: (z1 - z0) / 2, tall: top - g0(x, z) });
    };

    // ---- the promenade: ten planters down the middle, with a dark wall, a bench and two lamps at each north end
    const at = (c, a, b) => [c[0] + AC[0] * a + AX[0] * b, c[1] + AC[1] * a + AX[1] * b];
    const roof = (x, z, fb) => { const r = world.roofTop(x, z, 16); return r > 8 && r < 13 ? r : fb; };
    for (let k = 0; k < 10; k++) {
      const c = [-5246.6 + 0.88 * k, 1975 + 12 * k], R = roof(c[0], c[1], 10.32 + 0.005 * k);
      const box = (w, h, d, col, a, b, y) => { const [x, z] = at(c, a, b); p.box(w, h, d, col, x, R + y, z, YP); };
      box(7.7, 0.5, 6.4, COL.rim, 0, 0, 0.25);
      box(7.3, 0.06, 6.0, COL.bed, 0, 0, 0.52);
      box(7.9, 0.85, 0.45, COL.dark, 0, -3.4, 0.425);
      box(7.2, 0.1, 0.55, COL.wood, 0, -3.95, 0.45);
      box(7.2, 0.4, 0.1, COL.dark, 0, -4.15, 0.2);
      for (const b of [-2.8, 1.2]) { box(0.12, 3.2, 0.12, COL.post, 4.05, b, 1.6); box(0.36, 0.26, 0.36, COL.lamp, 4.05, b, 3.3); }
      const [x, z] = at(c, 0, -0.2), [bx, bz] = at(c, 0, -3.95);
      solids.push({ x, z, yaw: YP, hx: 3.95, hz: 3.45, tall: R + 0.85 - g0(x, z) });
      solids.push({ x: bx, z: bz, yaw: YP, hx: 3.6, hz: 0.3, tall: R + 0.5 - g0(bx, bz) });
      if (jobs.late()) yield;
    }
    // the two stair hatches near the south end: a low parapet round a dark stairwell
    for (const c of [[-5257, 2058.5], [-5223, 2056]]) {
      const R = roof(c[0], c[1], 10.34);
      const box = (w, h, d, col, a, b, y) => { const [x, z] = at(c, a, b); p.box(w, h, d, col, x, R + y, z, YP); };
      for (const s of [-1, 1]) { box(10, 1.0, 0.4, COL.hatch, 0, s * 4.8, 0.5); box(0.4, 1.0, 9.2, COL.hatch, s * 4.8, 0, 0.5); }
      box(9.2, 0.04, 9.2, COL.well, 0, 0, 0.03);
      for (let i = 0; i < 7; i++) box(8.6, 0.03, 0.45, COL.step, 0, -3.6 + i * 1.2, 0.06);
      solids.push({ x: c[0], z: c[1], yaw: YP, hx: 5, hz: 5, tall: R + 1.0 - g0(c[0], c[1]) });
    }
    yield;

    // ---- the pier's tip: the arms, the steps, the round platform
    for (const r of ARMS) { p.box(r[1] - r[0], DECK - SEA, r[3] - r[2], COL.deck, (r[0] + r[1]) / 2, (DECK + SEA) / 2, (r[2] + r[3]) / 2, 0); }
    for (let k = 0; k < STEPS.n; k++) {
      const z0 = STEPS.z0 + ((STEPS.z1 - STEPS.z0) * k) / STEPS.n, top = stepTop(z0 + 0.01);
      p.box(STEPS.x1 - STEPS.x0, top - SEA, STEPS.z1 - z0, k % 2 ? COL.deck : COL.deck2, (STEPS.x0 + STEPS.x1) / 2, (top + SEA) / 2, (z0 + STEPS.z1) / 2, 0);
    }
    p.box(NECK[1] - NECK[0], LOW - SEA, NECK[3] - NECK[2] + 1, COL.disc, (NECK[0] + NECK[1]) / 2, (LOW + SEA) / 2, (NECK[2] + NECK[3]) / 2, 0);
    p.add(keep(new THREE.CylinderGeometry(DISC.r, DISC.r, LOW - SEA, 40)), COL.disc, DISC.x, (LOW + SEA) / 2, DISC.z);
    p.add(keep(new THREE.CylinderGeometry(DISC.r + 0.05, DISC.r + 0.05, 0.25, 40, 1, true)), COL.deck2, DISC.x, LOW - 0.1, DISC.z);
    // picnic tables on the arms
    for (const [x, z] of TABLES) {
      p.box(0.8, 0.06, 1.8, COL.table, x, DECK + 0.75, z, 0);
      p.box(0.5, 0.72, 0.5, COL.table, x, DECK + 0.36, z, 0);
      for (const s of [-1, 1]) p.box(0.3, 0.45, 1.8, COL.table, x + s * 0.75, DECK + 0.225, z, 0);
      solids.push({ x, z, yaw: 0, hx: 0.95, hz: 0.95, tall: DECK + 0.8 - g0(x, z) });
    }
    // the concrete blocks on the deck
    for (const [x, z] of BLOCKS) { const g = g0(x, z); p.box(1.2, 1.2, 1.2, COL.block, x, g + 0.5, z, 0); solids.push({ x, z, yaw: 0, hx: 0.6, hz: 0.6, tall: 1.1 }); }
    yield 'frame';

    // ---- the heliport building
    for (const [x0, x1, z0, z1, top, rc] of HELI) {
      rect(x0, x1, z0, z1, 1.2, top, COL.heli);
      p.box(x1 - x0 - 0.2, 0.08, z1 - z0 - 0.2, rc, (x0 + x1) / 2, top + 0.04, (z0 + z1) / 2, 0);
    }
    // the glass roof at the north: seven dark strips between white ribs
    {
      const [x0, x1, z0, z1, top] = HELI[1], n = 7, w = (x1 - x0) / n;
      for (let i = 0; i < n; i++) p.box(w - 0.3, 0.5, z1 - z0 - 0.6, COL.glass, x0 + w * (i + 0.5), top + 0.3, (z0 + z1) / 2, 0);
      for (let i = 0; i <= n; i++) p.box(0.3, 0.7, z1 - z0 - 0.4, COL.rib, x0 + w * i, top + 0.35, (z0 + z1) / 2, 0);
    }
    // the helipad: its white square, the yellow ring and the H (lying on its side, read from the sea)
    {
      const [x0, x1, z0, z1] = HELI[4], y = PAD.top + 0.1;
      for (const s of [-1, 1]) {
        p.box(x1 - x0 - 2, 0.03, 0.3, COL.paint, (x0 + x1) / 2, y, (z0 + z1) / 2 + s * ((z1 - z0) / 2 - 1.2), 0);
        p.box(0.3, 0.03, z1 - z0 - 2.4, COL.paint, (x0 + x1) / 2 + s * ((x1 - x0) / 2 - 1), y, (z0 + z1) / 2, 0);
      }
      p.add(keep(new THREE.RingGeometry(4.3, 5, 40).rotateX(-Math.PI / 2)), COL.yellow, PAD.x, y, PAD.z);
      for (const s of [-1, 1]) p.box(3.4, 0.03, 0.5, COL.yellow, PAD.x, y, PAD.z + s * 1.0, 0);
      p.box(0.5, 0.03, 2.0, COL.yellow, PAD.x, y, PAD.z, 0);
    }
    // the row of arches along the east side
    {
      const x = -5239.4 + 0.06, g = 2.3;
      for (let i = 0; i < 9; i++) {
        const z = 1712.5 + i * 4.4;
        p.box(0.12, 2.6, 2.6, COL.arch, x, g + 1.3, z, 0);
        p.box(0.12, 0.45, 2.0, COL.arch, x, g + 2.8, z, 0);
        p.box(0.12, 0.35, 1.1, COL.arch, x, g + 3.15, z, 0);
      }
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 40) { world.addSolids(solids.slice(i, i + 40)); yield; }
  }

  let built = false;
  const MID = [-5265, 1880];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 500) return;
      if (!world.ready(...MID) || !world.ready(-5250, 2080) || !world.ready(-5270, 1680) || !world.ready(-5265, 1735)) return;
      built = true;
      jobs.add(build, 'linnahall');
    },
  };
}
