// Tallinna teletorn, the TV tower in Kloostrimetsa (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (four sides) and the LOD2 model. The model has it as one 278 m block (base 2413 in '4_-1') that the
// map drew as a windowed skyscraper; it is hidden and drawn again here, all heights from the LOD2 levels:
//   - the round podium (r 25 m, 11 m): a glazed ground floor, a white upper floor with its window band, a dark roof
//     with the plant on it, and the long glass-roofed entrance gallery running north to Kloostrimetsa tee;
//   - the concrete shaft (r 7.4 m at the podium to 5.8 m), its two rows of small round windows on each side;
//   - under the pod the dark windowed ring and the collar of ribs flaring out to the deck at 168 m;
//   - the deck with its glass band, the open terrace round it with its rail, the smaller white storey above;
//   - the red lattice with the dishes from 179 to 190 m and the red and white mast to 314 m.
// Seen from far away like the map's own block was, so it is built (in steps, through the work queue) as soon as its
// map square is there rather than when the car comes near; one merged mesh of about 7000 triangles.
// The car lift on its north-east side (Martin, 29 Nov 2026), its bridge through a gap in the terrace's rail and the
// terrace to drive round: src/world/tln/teletornlift.js, built in the same job after the tower.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { createTeletornLift, LIFT_AT, RAIL_GAP } from './teletornlift.js';

const C = [2307.2, -940.2];
const KEY = '4_-1', BASE = 2413, X0 = 1760, Z0 = -1440;
const R0 = 7.4, R1 = 5.8, SH0 = 11, SH1 = 152;            // the shaft: radius at its foot and top, from 11 to 152 m
const RAMP = { x0: 2280, x1: 2298, z0: -1050, z1: -956 };  // the entrance gallery, north of the podium
const COL = {
  concrete: 0xbfbdb6, concrete2: 0xb3b1aa, white: 0xebeae5, glass: 0x3f4b58, glass2: 0x56636f, roof: 0x4b4d52,
  plant: 0x9a9ca1, win: 0x2f343b, rail: 0xc4ccd2, red: 0xb33a2c, lattice: 0x963829, dish: 0xe9e8e3, mullion: 0xe2e2de,
};

const rAt = (h) => R0 + ((R1 - R0) * (h - SH0)) / (SH1 - SH0);
const inRamp = (x, z) => x > RAMP.x0 - 3 && x < RAMP.x1 + 3 && z > RAMP.z0 - 3 && z < RAMP.z1;

export function teletornWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: C[0], z: C[1], wall: COL.concrete, roof: COL.roof, reach: 40, hide: true }]);
}

// a ring (open tube) between two heights, as a cylinder without its ends
const tube = (r0, r1, h, n = 40, a0 = 0, al = Math.PI * 2) => new THREE.CylinderGeometry(r1, r0, h, n, 1, true, a0, al);
const disc = (r, h, n = 40) => new THREE.CylinderGeometry(r, r, h, n);
// a tube's faces turned to look inwards (its winding and normals reversed)
function inward(geo) {
  const ix = geo.index.array, nr = geo.attributes.normal.array;
  for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 2]; ix[i + 2] = t; }
  for (let i = 0; i < nr.length; i++) nr[i] = -nr[i];
  return geo;
}

export function createTeletorn(scene, world, { shadows = true, note } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // (and the car lift on the north-east side, src/world/tln/teletornlift.js, with room round it)
  world.addClearing({ test: (x, z) => Math.hypot(x - C[0], z - C[1]) < 27 || inRamp(x, z) || Math.hypot(x - LIFT_AT[0], z - LIFT_AT[1]) < 12 });
  const lift = createTeletornLift(scene, world, { shadows, note });

  function* build() {
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    const g = world.heightAt(C[0], C[1]);
    const [cx, cz] = C;
    // ---- the podium
    p.add(keep(disc(24.4, 3.8)), COL.glass, cx, g + 1.9 - 0.3, cz);                    // the glazed ground floor, set back
    p.add(keep(tube(25, 25, 7.2)), COL.white, cx, g + 3.8 + 3.6, cz);                   // the upper floor
    p.add(keep(tube(25.06, 25.06, 2.1)), COL.win, cx, g + 6.9, cz);                     // its window band
    p.add(keep(disc(25, 0.35)), COL.white, cx, g + 3.8, cz);                            // the slab between
    p.add(keep(disc(24.9, 0.4)), COL.roof, cx, g + 10.8, cz);                           // the roof
    p.add(keep(tube(25.1, 25.1, 0.6)), COL.white, cx, g + 11.1, cz);                    // the parapet
    for (let k = 0; k < 16; k++) {                                                      // window piers in front of the glass
      const a = (k / 16) * Math.PI * 2;
      p.box(0.5, 3.8, 0.5, COL.white, cx + Math.cos(a) * 24.75, g + 1.6, cz + Math.sin(a) * 24.75, -a);
    }
    // the plant on the roof: rows of grey boxes east and south-west of the shaft, as the photos show
    for (const [dx, dz, w, d] of [[11, 3, 7, 3.2], [11.5, -3, 5, 2.6], [-8, 12, 3, 6], [-12, 8, 5, 2.4], [4, 13, 2.6, 2.6], [-3, -13, 6, 2.4]]) {
      p.box(w, 1.6, d, COL.plant, cx + dx, g + 11.8, cz + dz);
    }
    for (let k = 0; k < 16; k++) {                                                      // (the podium's wall, for the car)
      const a = ((k + 0.5) / 16) * Math.PI * 2;
      solids.push({ x: cx + Math.cos(a) * 24.4, z: cz + Math.sin(a) * 24.4, yaw: Math.PI / 2 - a, hx: 5.2, hz: 0.9, tall: 11.3 });
    }
    yield;
    // ---- the entrance gallery: a long low roof rising from the street to the podium, its east strip glazed
    for (let z = RAMP.z0; z < RAMP.z1 - 0.1; z += 8) {
      const z1 = Math.min(z + 8, RAMP.z1), zm = (z + z1) / 2, t = (zm - RAMP.z0) / (RAMP.z1 - RAMP.z0);
      const gw = Math.min(world.heightAt(RAMP.x0, zm), world.heightAt(RAMP.x1, zm)) - 0.5;
      const top = Math.max(world.heightAt(RAMP.x0, z), world.heightAt(RAMP.x1, z1)) + 0.9 + 3.4 * t;
      const xg = RAMP.x1 - 6;
      p.box(xg - RAMP.x0, top - gw, z1 - z + 0.02, COL.concrete2, (RAMP.x0 + xg) / 2, (top + gw) / 2, zm);
      p.box(RAMP.x1 - xg, top - 0.25 - gw, z1 - z + 0.02, COL.glass2, (xg + RAMP.x1) / 2, (top - 0.25 + gw) / 2, zm);
      for (let m = z + 1; m < z1; m += 2.4) p.box(RAMP.x1 - xg, 0.12, 0.14, COL.mullion, (xg + RAMP.x1) / 2, top - 0.2, m);
      p.box(0.4, top - gw + 0.3, z1 - z + 0.02, COL.white, RAMP.x1 + 0.1, (top + gw + 0.3) / 2, zm);
      solids.push({ x: (RAMP.x0 + RAMP.x1) / 2, z: zm, yaw: 0, hx: (RAMP.x1 - RAMP.x0) / 2, hz: (z1 - z) / 2, tall: top - world.heightAt((RAMP.x0 + RAMP.x1) / 2, zm) });
    }
    yield;
    // ---- the shaft
    p.add(keep(tube(R0, R1, SH1 - SH0, 36)), COL.concrete, cx, g + (SH0 + SH1) / 2, cz);
    for (let k = 0; k < 4; k++) {                                                       // two rows of small windows a side
      for (const off of [-0.13, 0.13]) {
        const a = (k / 4) * Math.PI * 2 + Math.PI / 4 + off;
        for (let h = 13; h < SH1 - 4; h += h < 60 ? 3.3 : 13.2) {
          const r = rAt(h) + 0.05, dx = Math.cos(a), dz = Math.sin(a);
          p.box(0.75, 0.95, 0.3, COL.win, cx + dx * r, g + h, cz + dz * r, Math.atan2(dx, dz));
        }
      }
      if (jobs.late()) yield;
    }
    solids.push({ x: cx, z: cz, yaw: 0, hx: 6.6, hz: 6.6 }, { x: cx, z: cz, yaw: Math.PI / 4, hx: 6.6, hz: 6.6 });
    yield;
    // ---- under the pod: the dark windowed ring, the collar of ribs and its underside
    p.add(keep(tube(R1 + 0.25, R1 + 0.25, 8, 36)), COL.glass, cx, g + SH1 + 4, cz);
    for (let k = 0; k < 24; k++) {
      const a = (k / 24) * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a);
      p.box(0.35, 8, 0.35, COL.concrete, cx + dx * (R1 + 0.4), g + SH1 + 4, cz + dz * (R1 + 0.4));  // the ring's mullions
      p.box(0.5, 2.6, 6, COL.concrete2, cx + dx * 10, g + 163, cz + dz * 10, Math.atan2(dx, dz));  // the ribs under the collar
    }
    p.add(keep(tube(R1 + 0.3, 18.5, 8.3, 40)), COL.concrete2, cx, g + 164.15, cz);    // the collar
    yield;
    // ---- the deck, the terrace and the storey above
    p.add(keep(disc(20, 0.9)), COL.white, cx, g + 168.75, cz);
    p.add(keep(tube(19.6, 19.6, 2.8)), COL.glass, cx, g + 170.6, cz);
    p.add(keep(disc(18.8, 2.8)), COL.win, cx, g + 170.6, cz);
    for (let k = 0; k < 32; k++) {
      const a = (k / 32) * Math.PI * 2;
      p.box(0.25, 2.8, 0.3, COL.white, cx + Math.cos(a) * 19.65, g + 170.6, cz + Math.sin(a) * 19.65, -a);
    }
    p.add(keep(disc(21.6, 0.7)), COL.white, cx, g + 172.35, cz);                         // the terrace floor
    // its glass rail and the handrail, open where the lift's bridge comes in
    const gap = [RAIL_GAP.at + RAIL_GAP.half, Math.PI * 2 - 2 * RAIL_GAP.half];
    p.add(keep(tube(21.4, 21.4, 1.1, 40, ...gap)), COL.rail, cx, g + 173.25, cz);
    p.add(keep(tube(21.45, 21.45, 0.12, 40, ...gap)), COL.dish, cx, g + 173.8, cz);
    p.add(keep(inward(tube(21.36, 21.36, 1.1, 40, ...gap))), COL.rail, cx, g + 173.25, cz);   // (its inner face: cars drive on the terrace)
    p.add(keep(disc(13, 5)), COL.white, cx, g + 175.2, cz);                              // the storey above
    p.add(keep(tube(13.06, 13.06, 2.2)), COL.glass, cx, g + 175.4, cz);
    p.add(keep(disc(13.5, 0.5)), COL.white, cx, g + 177.95, cz);
    yield;
    // ---- the red lattice with the dishes, the mast
    p.add(keep(disc(5, 11, 20)), COL.dish, cx, g + 184.2, cz);                           // the equipment core
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * Math.PI * 2;
      p.box(0.45, 11.5, 0.45, COL.lattice, cx + Math.cos(a) * 8.2, g + 184, cz + Math.sin(a) * 8.2);
    }
    for (const h of [180.6, 184.2, 187.8]) p.add(keep(tube(8.4, 8.4, 0.45, 24)), COL.red, cx, g + h, cz);
    {                                                                                   // the braces, crossed in each bay
      const bay = 2 * 8.2 * Math.sin(Math.PI / 12), tilt = Math.atan2(bay, 3.6), len = Math.hypot(bay, 3.6);
      const X = [keep(new THREE.BoxGeometry(0.22, len, 0.22).rotateZ(tilt)), keep(new THREE.BoxGeometry(0.22, len, 0.22).rotateZ(-tilt))];
      for (let k = 0; k < 12; k++) {
        const a = ((k + 0.5) / 12) * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a), r = 8.2 * Math.cos(Math.PI / 12);
        for (const h of [182.4, 186]) for (const q of X) p.add(q, COL.lattice, cx + dx * r, g + h, cz + dz * r, Math.atan2(dx, dz));
      }
    }
    p.add(keep(disc(9, 0.5, 24)), COL.lattice, cx, g + 189.9, cz);
    for (let k = 0; k < 7; k++) {                                                       // dishes on the lattice, facing out
      const a = (k / 7) * Math.PI * 2 + 0.4, dx = Math.cos(a), dz = Math.sin(a);
      const d = keep(new THREE.CylinderGeometry(1.3, 1.1, 0.35, 14).rotateX(Math.PI / 2));
      p.add(d, COL.dish, cx + dx * 8.9, g + 181.5 + (k % 3) * 2.8, cz + dz * 8.9, Math.atan2(dx, dz));
    }
    const mast = [[190.2, 232, 2.4, 2.1], [232, 276, 1.6, 1.3], [276, 313, 0.75, 0.45]];
    for (const [h0, h1, r0, r1] of mast) {
      const n = Math.round((h1 - h0) / 5.2);
      for (let k = 0; k < n; k++) {
        const a = h0 + ((h1 - h0) * k) / n, b = h0 + ((h1 - h0) * (k + 1)) / n;
        const ra = r0 + ((r1 - r0) * k) / n, rb = r0 + ((r1 - r0) * (k + 1)) / n;
        p.add(keep(new THREE.CylinderGeometry(rb, ra, b - a, 12)), k % 2 ? COL.white : COL.red, cx, g + (a + b) / 2, cz);
      }
    }
    p.add(keep(new THREE.SphereGeometry(0.55, 10, 6)), COL.red, cx, g + 313.6, cz);      // the light on top
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const q of geos) q.dispose();
    yield;
    world.addSolids(solids);
    yield;
    yield* lift.build();
  }

  let built = false;
  return {
    info: () => ({ built }),
    lift,
    update(car) {
      if (built || !car || !world.ready(C[0], C[1]) || !world.ready((RAMP.x0 + RAMP.x1) / 2, RAMP.z0)) return;
      built = true;
      jobs.add(build, 'teletorn');
    },
  };
}
