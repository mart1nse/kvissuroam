// Niguliste, St Nicholas' church below Toompea (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 and the LOD2 model. The LOD2 block keeps the nave under its orange tiles and the limestone tower's
// shaft to its top at 75.2 m (centre.js LANDMARKS); the rough helm the model has above is cut away and drawn again, the
// baroque copper helm to the LOD2 model's tip at 109.6 m: the square bell swept out over the cornice, the open octagonal
// lantern with its arches and little balustrade, the second round bell, the small lantern, the cap and the needle
// spire with the gilt ball and the cross. On the shaft: two rows of three round-arched bell openings on each side.
// Built in steps through the work queue when the car comes within 800 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const KEY = '-8_6', BASE = 2122, X0 = -5920, Z0 = 3040;
const SX0 = -5884, SX1 = -5866.7, SZ0 = 3081, SZ1 = 3099.6, TOP = 75.2, TIP = 109.6;
const C = [(SX0 + SX1) / 2, (SZ0 + SZ1) / 2], HX = (SX1 - SX0) / 2, HZ = (SZ1 - SZ0) / 2;
const COL = { stone: 0xc9c6bd, cornice: 0xb8b4aa, copper: 0x4f8a74, copper2: 0x447a66, copper3: 0x36604f, hole: 0x24222b, louvre: 0x4a3a32, gold: 0xf0c75e };
const inShaft = (x, z) => x > SX0 - 0.8 && x < SX1 + 0.8 && z > SZ0 - 0.8 && z < SZ1 + 0.8;

export function nigulisteWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -5846, z: 3100, wall: COL.stone, roof: 0xb4613f, reach: 70, cut: (x, z, top) => top > TOP + 1.7 && inShaft(x, z) }]);
}

function lathe(prof, n, a0 = 0) {
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), n, a0).toNonIndexed();
  g.computeVertexNormals();
  return g;
}

export function createNiguliste(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const p = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    const arch = (w, hh) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(-w / 2, hh - w / 2); s.absarc(0, hh - w / 2, w / 2, Math.PI, 0, true); s.lineTo(w / 2, 0); return keep(new THREE.ShapeGeometry(s, 6)); };
    // ---- the cornice
    p.box(HX * 2 + 0.5, 0.5, HZ * 2 + 0.5, COL.cornice, C[0], TOP - 0.25, C[1], 0);
    p.box(HX * 2 + 0.8, 0.3, HZ * 2 + 0.8, COL.stone, C[0], TOP + 0.12, C[1], 0);
    // ---- the first bell: four-sided, swept out over the cornice, in to a waist and bulging, up to the lantern
    const R2 = Math.SQRT2, k = HX / 6.07;
    const bell = [[6.55, 0], [6.1, 0.5], [5.55, 1.3], [5.4, 2.2], [5.55, 3.3], [5.6, 4.3], [5.3, 5.5], [4.5, 6.8], [3.5, 7.9], [2.85, 8.8], [2.7, 9.4]].map(([h, y]) => [h * R2 * k, y]);
    const sq = keep(lathe(bell, 4, Math.PI / 4));
    sq.scale(1, 1, HZ / HX);
    p.add(sq, COL.copper, C[0], TOP + 0.27, C[1], 0);
    yield;
    // ---- the lantern: eight sides, an arch open in each, a cornice and a balustrade round its foot
    const L0 = TOP + 0.27 + 9.4, LR = 3.6, L1 = L0 + 7.0;
    p.add(keep(lathe([[4.2, 0], [4.2, 0.35], [0, 0.35]], 8, Math.PI / 8)), COL.copper3, C[0], L0, C[1]);
    p.add(keep(lathe([[LR, 0], [LR, L1 - L0 - 0.6]], 8, Math.PI / 8)), COL.copper2, C[0], L0 + 0.35, C[1]);
    const larch = arch(1.6, 4.3), inR = LR * Math.cos(Math.PI / 8) + 0.03;
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4 + Math.PI / 2;
      p.add(larch, COL.hole, C[0] + Math.sin(a) * inR, L0 + 1.4, C[1] + Math.cos(a) * inR, a);
      p.box(2.8, 0.8, 0.12, COL.copper3, C[0] + Math.sin(a) * 4.05, L0 + 0.75, C[1] + Math.cos(a) * 4.05, a);
    }
    p.add(keep(lathe([[LR - 0.05, 0], [LR + 0.45, 0.3], [LR + 0.5, 0.6], [LR - 0.1, 0.65]], 8, Math.PI / 8)), COL.copper3, C[0], L1 - 0.3, C[1]);
    yield;
    // ---- the second bell (round), the small lantern, the cap, the needle
    const S0 = L1 + 0.35;
    p.add(keep(lathe([[3.4, 0], [3.7, 0.7], [3.6, 1.7], [2.9, 2.9], [1.8, 4.0], [1.2, 4.6], [1.15, 5.0]], 16)), COL.copper, C[0], S0, C[1]);
    const S1 = S0 + 5.0;
    p.add(keep(lathe([[1.2, 0], [1.2, 2.5]], 8, Math.PI / 8)), COL.copper2, C[0], S1, C[1]);
    const sarch = arch(0.55, 1.5);
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4 + Math.PI / 2, r = 1.2 * Math.cos(Math.PI / 8) + 0.02;
      p.add(sarch, COL.hole, C[0] + Math.sin(a) * r, S1 + 0.5, C[1] + Math.cos(a) * r, a);
    }
    const S2 = S1 + 2.5;
    p.add(keep(lathe([[1.45, 0], [1.5, 0.35], [1.2, 1.0], [0.85, 1.5]], 8, Math.PI / 8)), COL.copper3, C[0], S2, C[1]);
    const S3 = S2 + 1.5;
    p.add(keep(lathe([[0.85, 0], [0.5, (TIP - S3) * 0.35], [0.2, (TIP - S3) * 0.8], [0.04, TIP - S3]], 8, Math.PI / 8)), COL.copper, C[0], S3, C[1]);
    p.add(keep(new THREE.SphereGeometry(0.38, 10, 8)), COL.gold, C[0], TIP - 0.8, C[1]);
    p.box(0.12, 2.4, 0.12, COL.gold, C[0], TIP + 1.0, C[1], 0);
    p.box(1.0, 0.12, 0.12, COL.gold, C[0], TIP + 1.6, C[1], 0);
    yield;
    // ---- on the shaft, each side: two rows of three round-arched bell openings with louvres
    for (const [nx, nz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const half = nx ? HX : HZ, a = Math.atan2(nx, nz), t = [Math.cos(a), -Math.sin(a)];
      const ox = C[0] + nx * (half + 0.04), oz = C[1] + nz * (half + 0.04);
      for (const s of [-3.4, 0, 3.4]) {
        p.add(arch(1.7, 4.0), COL.cornice, ox + t[0] * s, TOP - 6.2, oz + t[1] * s, a);
        p.add(arch(1.3, 3.7), COL.louvre, ox + t[0] * s + nx * 0.01, TOP - 6.05, oz + t[1] * s + nz * 0.01, a);
        p.add(arch(1.2, 4.4), COL.hole, ox + t[0] * s, TOP - 13.0, oz + t[1] * s, a);
      }
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - C[0], car.z - C[1]) > 800 || !world.ready(C[0], C[1])) return;
      built = true;
      jobs.add(build, 'niguliste');
    },
  };
}
