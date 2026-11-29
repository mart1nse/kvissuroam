// Toomkirik, the Dome Church on Toompea (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air photos
// of May 2024 (from the west and the south), Mapillary photos round Kiriku plats (2022, 2023) and the LOD2 model.
// The LOD2 block keeps the nave, the aisles and the chapels (white, under grey sheet metal: centre.js LANDMARKS);
// its west tower keeps its white shaft to the cornice, 32 m up, and what the model has above (a rough box of the helm)
// is cut away and drawn again as it is, to 69 m: the baroque copper helm of 1779, bell-cast on the square tower, the
// open octagonal lantern with its arches, the second smaller bell and lantern, the needle spire with the gilt ball and
// the cockerel. On the shaft: the clock faces under the cornice on all four sides, a pair of round-arched louvred bell
// openings on each side below them, the slit windows, and the pointed west portal at its foot.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

// the tower: its middle, its sides along U (east) and W (south), half widths, the cornice and the ground
const C = [-6078.87, 2964.87], U = [0.9978, 0.0667], W = [-0.0667, 0.9978], HU = 6.07, HW = 6.43;
const TOP = 78.7, FOOT = 46.5;
const YAW = Math.atan2(-U[1], U[0]);
const at = (a, b) => [C[0] + a * U[0] + b * W[0], C[1] + a * U[1] + b * W[1]];
const KEY = '-9_5', BASE = 4649, X0 = -6560, Z0 = 2400;
const COL = {
  white: 0xf1eee6, white2: 0xe3dfd5, cornice: 0xd6d1c6, copper: 0x5f3f31, copper2: 0x6c4837, copper3: 0x4f3429,
  hole: 0x24222b, louvre: 0x4a3a32, clock: 0x1f2430, gold: 0xf0c75e, door: 0x4e3626, stone: 0xb9b2a5,
};

const inTower = (x, z) => {
  const dx = x - C[0], dz = z - C[1];
  return Math.abs(dx * U[0] + dz * U[1]) < HU + 0.6 && Math.abs(dx * W[0] + dz * W[1]) < HW + 0.6;
};

export function toomkirikWalls(walls) {
  // the church's LOD2 block: its colours come from LANDMARKS (centre.js); here only the tower's top is taken away
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -6053, z: 2966, wall: 0xeae6dc, roof: 0x6f7873, reach: 60, cut: (x, z, top) => top > TOP + 1.7 && inTower(x, z) }]);
}

// a lathe of `n` sides from [radius, y] pairs, faceted (its sides flat), the first corner at angle a0
function lathe(prof, n, a0 = 0) {
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), n, a0).toNonIndexed();
  g.computeVertexNormals();
  return g;
}

export function createToomkirik(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const p = new Parts(), glow = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // the cornice: a moulded band round the shaft's top
    p.box(HU * 2 + 0.5, 0.45, HW * 2 + 0.5, COL.cornice, C[0], TOP - 0.25, C[1], YAW);
    p.box(HU * 2 + 0.8, 0.3, HW * 2 + 0.8, COL.white2, C[0], TOP + 0.12, C[1], YAW);
    // the first bell: four-sided, swept out over the cornice, in to a waist and bulging, up to the lantern
    // (a square lathe: its corners on the diagonals, the half widths scaled to the shaft's)
    const R2 = Math.SQRT2;
    const bell = [[6.55, 0], [6.1, 0.45], [5.55, 1.2], [5.4, 2.0], [5.55, 3.0], [5.6, 3.9], [5.3, 5.0], [4.5, 6.2], [3.5, 7.2], [2.85, 8.0], [2.7, 8.6]].map(([h, y]) => [h * R2, y]);
    const sq = keep(lathe(bell, 4, Math.PI / 4));
    sq.scale(1, 1, HW / HU);                        // (the shaft is a little deeper than wide)
    p.add(sq, COL.copper, C[0], TOP + 0.27, C[1], YAW);
    yield;
    const B0 = TOP + 0.27 + 8.6;                    // top of the first bell (87.6, as the LOD2 model's)
    // the lantern: eight sides, an arch open in each, posts between, a cornice and a balustrade round its foot
    const LR = 2.75, L0 = B0, L1 = B0 + 6.3;
    p.add(keep(lathe([[3.25, 0], [3.25, 0.35], [0, 0.35]], 8, Math.PI / 8)), COL.copper3, C[0], L0, C[1], YAW);
    p.add(keep(lathe([[LR, 0], [LR, L1 - L0 - 0.6]], 8, Math.PI / 8)), COL.copper2, C[0], L0 + 0.35, C[1], YAW);
    const arch = (w, hh) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(-w / 2, hh - w / 2); s.absarc(0, hh - w / 2, w / 2, Math.PI, 0, true); s.lineTo(w / 2, 0); return keep(new THREE.ShapeGeometry(s, 6)); };
    const larch = arch(1.25, 3.7), inR = LR * Math.cos(Math.PI / 8) + 0.03;
    for (let k = 0; k < 8; k++) {
      const a = YAW + (k * Math.PI) / 4 + Math.PI / 2;      // (each face's outward direction)
      p.add(larch, COL.hole, C[0] + Math.sin(a) * inR, L0 + 1.3, C[1] + Math.cos(a) * inR, a);
      // a little balustrade along the lantern's foot
      p.box(2.1, 0.75, 0.12, COL.copper3, C[0] + Math.sin(a) * 3.15, L0 + 0.72, C[1] + Math.cos(a) * 3.15, a);
    }
    p.add(keep(lathe([[LR - 0.05, 0], [LR + 0.4, 0.3], [LR + 0.45, 0.6], [LR - 0.1, 0.65]], 8, Math.PI / 8)), COL.copper3, C[0], L1 - 0.3, C[1], YAW);
    yield;
    // the second bell (round), a small lantern, the needle spire
    const S0 = L1 + 0.35;
    p.add(keep(lathe([[2.65, 0], [2.9, 0.6], [2.85, 1.4], [2.3, 2.4], [1.4, 3.3], [0.95, 3.9], [0.9, 4.3]], 16)), COL.copper, C[0], S0, C[1]);
    const S1 = S0 + 4.3;
    p.add(keep(lathe([[0.95, 0], [0.95, 2.1]], 8, Math.PI / 8)), COL.copper2, C[0], S1, C[1], YAW);
    const sarch = arch(0.42, 1.25);
    for (let k = 0; k < 8; k++) {
      const a = YAW + (k * Math.PI) / 4 + Math.PI / 2, r = 0.95 * Math.cos(Math.PI / 8) + 0.02;
      p.add(sarch, COL.hole, C[0] + Math.sin(a) * r, S1 + 0.45, C[1] + Math.cos(a) * r, a);
    }
    const S2 = S1 + 2.1;
    p.add(keep(lathe([[1.15, 0], [1.2, 0.3], [0.95, 0.9], [0.7, 1.3]], 8, Math.PI / 8)), COL.copper3, C[0], S2, C[1], YAW);
    const S3 = S2 + 1.3, TIP = FOOT + 66.2;
    p.add(keep(lathe([[0.7, 0], [0.42, (TIP - S3) * 0.35], [0.18, (TIP - S3) * 0.8], [0.04, TIP - S3]], 8, Math.PI / 8)), COL.copper, C[0], S3, C[1], YAW);
    // the gilt ball, the rod and the cockerel (to 69 m)
    glow.add(keep(new THREE.SphereGeometry(0.32, 10, 8)), COL.gold, C[0], TIP - 0.6, C[1]);
    p.add(keep(new THREE.CylinderGeometry(0.04, 0.05, 2.6, 6)), COL.copper3, C[0], TIP + 1.0, C[1]);
    {
      const s = new THREE.Shape();     // a cockerel in profile, about 1 m
      s.moveTo(-0.5, 0); s.lineTo(0.35, 0); s.lineTo(0.45, 0.3); s.lineTo(0.55, 0.6); s.lineTo(0.42, 0.62); s.lineTo(0.35, 0.82);
      s.lineTo(0.22, 0.7); s.lineTo(0.1, 0.4); s.lineTo(-0.25, 0.42); s.lineTo(-0.45, 0.85); s.lineTo(-0.6, 0.55); s.lineTo(-0.5, 0.25); s.lineTo(-0.5, 0);
      glow.add(keep(new THREE.ShapeGeometry(s)), COL.gold, C[0], TIP + 1.9, C[1], YAW + 0.6);
    }
    yield;
    // on the shaft, all four sides: the clock under the cornice, the pair of bell openings, slits below
    for (let k = 0; k < 4; k++) {
      const n = [[1, 0], [0, 1], [-1, 0], [0, -1]][k];
      const half = n[0] ? HU : HW;
      const off = half + 0.04;
      const [ox, oz] = at(n[0] * off, n[1] * off);
      const dirx = ox - C[0], dirz = oz - C[1];
      const a = Math.atan2(dirx, dirz);
      const put = (side, y, geo, hex, d = 0) => {
        const t = [Math.cos(a), -Math.sin(a)];              // (along the face)
        p.add(geo, hex, ox + t[0] * side + Math.sin(a) * d, y, oz + t[1] * side + Math.cos(a) * d, a);
      };
      // the clock: a dark face in a pale ring, gold marks and hands
      const cy = TOP - 2.6;
      p.add(keep(new THREE.CircleGeometry(1.55, 24)), COL.cornice, ox + Math.sin(a) * 0.01, cy, oz + Math.cos(a) * 0.01, a);
      p.add(keep(new THREE.CircleGeometry(1.35, 24)), COL.clock, ox + Math.sin(a) * 0.03, cy, oz + Math.cos(a) * 0.03, a);
      for (let h = 0; h < 12; h++) {
        const q = (h / 12) * Math.PI * 2, t = [Math.cos(a), -Math.sin(a)];
        const lx = Math.sin(q) * 1.15, ly = Math.cos(q) * 1.15;
        glow.box(0.08, 0.22, 0.02, COL.gold, ox + t[0] * lx + Math.sin(a) * 0.05, cy + ly, oz + t[1] * lx + Math.cos(a) * 0.05, a);
      }
      glow.box(0.08, 0.8, 0.02, COL.gold, ox + Math.sin(a) * 0.07, cy + 0.38, oz + Math.cos(a) * 0.07, a);
      glow.box(0.6, 0.08, 0.02, COL.gold, ox + Math.cos(a) * 0.28 + Math.sin(a) * 0.07, cy, oz - Math.sin(a) * 0.28 + Math.cos(a) * 0.07, a);
      // the bell openings: two round arches, louvres inside, a sill under each
      for (const s of [-1.6, 1.6]) {
        put(s, TOP - 9.6, arch(1.5, 4.0), COL.cornice);
        put(s, TOP - 9.45, arch(1.15, 3.7), COL.louvre, 0.01);
        for (let j = 0; j < 6; j++) p.box(1.12, 0.07, 0.06, COL.hole, ox + Math.cos(a) * s + Math.sin(a) * 0.04, TOP - 9.0 + j * 0.5, oz - Math.sin(a) * s + Math.cos(a) * 0.04, a);
        p.box(1.7, 0.18, 0.3, COL.cornice, ox + Math.cos(a) * s + Math.sin(a) * 0.12, TOP - 9.7, oz - Math.sin(a) * s + Math.cos(a) * 0.12, a);
      }
      // slit windows up the shaft, in its middle
      for (const y of [FOOT + 13, FOOT + 19]) put(0, y, arch(0.4, 1.6), COL.hole);
      yield;
    }
    // the west portal: a pointed arch in a stone frame, the door, two steps (ground at the tower's west side)
    {
      const [wx, wz] = at(-HU - 0.04, 0), a = Math.atan2(wx - C[0], wz - C[1]);
      const g0 = world.heightAt(...at(-HU - 1.5, 0));
      const pointed = (w, hh) => {
        const s = new THREE.Shape(), r = w * 0.8, sp = hh - Math.sqrt(r * r - (r - w / 2) ** 2);
        s.moveTo(-w / 2, 0); s.lineTo(-w / 2, sp);
        s.absarc(-w / 2 + r, sp, r, Math.PI, Math.acos((w / 2 - r) / r), true);
        s.absarc(w / 2 - r, sp, r, Math.acos((r - w / 2) / r), 0, true);
        s.lineTo(w / 2, 0);
        return keep(new THREE.ShapeGeometry(s, 8));
      };
      p.add(pointed(3.4, 5.2), COL.stone, wx + Math.sin(a) * 0.02, g0, wz + Math.cos(a) * 0.02, a);
      p.add(pointed(2.5, 4.4), COL.door, wx + Math.sin(a) * 0.05, g0, wz + Math.cos(a) * 0.05, a);
      for (let k = 0; k < 2; k++) p.box(3.6 - k * 0.3, 0.16, 0.45, COL.stone, wx + Math.sin(a) * (0.25 + k * 0.4), g0 - 0.08 - k * 0.16, wz + Math.cos(a) * (0.25 + k * 0.4), a);
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: THREE.DoubleSide }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); }
    for (const g of geos) g.dispose();
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - C[0], car.z - C[1]) > 450 || !world.ready(C[0], C[1]) || !world.ready(C[0] + 20, C[1]) || !world.ready(C[0] - 20, C[1])) return;
      built = true;
      jobs.add(build, 'toomkirik');
    },
  };
}
