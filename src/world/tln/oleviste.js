// Oleviste, St Olaf's church on Lai street (Martin's landmark list, 28 Nov 2026: "once among the world's tallest"), from
// the Maa-amet oblique air photos of May 2024 (all four sides) and the LOD2 model. The LOD2 block keeps the nave and the
// tower's shaft to its top at 72.5 m (whitewashed, under dark grey roofs: centre.js LANDMARKS); the spire it has above
// (a rough faceted cone to 160 m, the laser's reading of the lightning rod) is cut away and drawn again as it is:
//   - the cornice and the gallery's parapet round the shaft's top, where the spire's foot is the viewing walk;
//   - the four tall green pinnacles on the shaft's corners;
//   - the octagonal copper-green spire, flared at its foot, with a small gabled dormer on each side, up to 123.7 m
//     over the street, the gilt ball and the cross on its tip;
//   - the row of four tall round-arched bell openings high on each side of the shaft.
// Built in steps through the work queue when the car comes within 900 m (it is seen from far over the roofs).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const KEY = '-8_5', BASE = 1509, X0 = -5920, Z0 = 2400;
// the shaft: x -5599..-5584, z 2476..2492 (the LOD2 model), its top and the spire's tip (123.7 m over the street)
const SX0 = -5599, SX1 = -5584, SZ0 = 2476, SZ1 = 2492, TOP = 72.5, TIP = 138.8;
const C = [(SX0 + SX1) / 2, (SZ0 + SZ1) / 2], HX = (SX1 - SX0) / 2, HZ = (SZ1 - SZ0) / 2;
const COL = { white: 0xe9e7e0, white2: 0xd9d6cd, green: 0x3f7d6e, green2: 0x356a5d, hole: 0x2a2c33, gold: 0xf0c75e, rail: 0x4a4f52 };

const inShaft = (x, z) => x > SX0 - 0.8 && x < SX1 + 0.8 && z > SZ0 - 0.8 && z < SZ1 + 0.8;

export function olevisteWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -5562, z: 2488, wall: COL.white, roof: 0x4b5052, reach: 60, cut: (x, z, top) => top > TOP + 1.7 && inShaft(x, z) }]);
}

function lathe(prof, n, a0 = 0) {
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), n, a0).toNonIndexed();
  g.computeVertexNormals();
  return g;
}

export function createOleviste(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const p = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // ---- the shaft's top: the cornice and the parapet of the gallery
    p.box(HX * 2 + 0.7, 0.55, HZ * 2 + 0.7, COL.white2, C[0], TOP - 0.25, C[1], 0);
    for (const s of [-1, 1]) {
      p.box(HX * 2 + 0.7, 1.0, 0.25, COL.white, C[0], TOP + 0.5, C[1] + s * (HZ + 0.22), 0);
      p.box(0.25, 1.0, HZ * 2 + 0.7, COL.white, C[0] + s * (HX + 0.22), TOP + 0.5, C[1], 0);
    }
    // ---- the bell openings: four tall round-arched ones high on each side
    for (const [ax, az, half, along] of [[0, -1, HZ, HX], [0, 1, HZ, HX], [-1, 0, HX, HZ], [1, 0, HX, HZ]]) {
      for (let k = 0; k < 4; k++) {
        const t = (k - 1.5) * (along * 2 / 4.6), x = C[0] + (ax ? ax * (half + 0.04) : t), z = C[1] + (az ? az * (half + 0.04) : t);
        const w = ax ? 0.1 : 1.3, d = ax ? 1.3 : 0.1;
        p.box(w, 5.2, d, COL.hole, x, TOP - 9.4, z, 0);
        p.box(ax ? 0.1 : 0.95, 0.45, ax ? 0.95 : 0.1, COL.hole, x, TOP - 6.6, z, 0);
        p.box(ax ? 0.1 : 0.5, 0.3, ax ? 0.5 : 0.1, COL.hole, x, TOP - 6.25, z, 0);
      }
    }
    yield;
    // ---- the spire: octagonal, flared at its foot, a flat to each side
    const H = TIP - TOP - 0.3;
    const spire = keep(lathe([[0, 0], [7.4, 0], [6.6, 1.0], [6.0, 2.6], [4.4, H * 0.3], [2.6, H * 0.56], [0.9, H * 0.85], [0.22, H - 1.2], [0, H]], 8, Math.PI / 8));
    p.add(spire, COL.green, C[0], TOP + 0.3, C[1]);
    // a small gabled dormer on each side, low on the spire
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const yaw = Math.atan2(dx, dz), x = C[0] + dx * 5.4, z = C[1] + dz * 5.4, y = TOP + 4.2;
      p.box(1.5, 2.0, 1.6, COL.green2, x, y + 1.0, z, yaw);
      p.add(keep(lathe([[0, 0], [1.15, 0], [0, 1.0]], 4, Math.PI / 4)), COL.green, x, y + 2.0, z, yaw);
      p.box(0.7, 1.1, 0.08, COL.hole, x + dx * 0.82, y + 0.9, z + dz * 0.82, yaw);
    }
    // the four pinnacles on the shaft's corners
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const x = C[0] + sx * (HX - 0.7), z = C[1] + sz * (HZ - 0.7);
      p.add(keep(lathe([[0, 0], [0.85, 0], [0.85, 3.4], [0.95, 3.6], [0.7, 4.2], [0.08, 10.5], [0, 11]], 8, Math.PI / 8)), COL.green, x, TOP, z);
      p.add(keep(new THREE.SphereGeometry(0.16, 8, 6)), COL.gold, x, TOP + 11.1, z);
    }
    // the gilt ball and the cross on the tip
    p.add(keep(new THREE.SphereGeometry(0.5, 12, 8)), COL.gold, C[0], TIP - 0.2, C[1]);
    p.box(0.14, 3.0, 0.14, COL.gold, C[0], TIP + 1.4, C[1], 0);
    p.box(1.3, 0.14, 0.14, COL.gold, C[0], TIP + 2.2, C[1], 0);
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - C[0], car.z - C[1]) > 900 || !world.ready(C[0], C[1])) return;
      built = true;
      jobs.add(build, 'oleviste');
    },
  };
}
