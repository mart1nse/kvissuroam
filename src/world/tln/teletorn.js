// Tallinna teletorn, the TV tower in Kloostrimetsa (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (four sides) and the LOD2 model. The model has it as one 278 m block (base 2413 in '4_-1') that the
// map drew as a windowed skyscraper; it is hidden and drawn again here, all heights from the LOD2 levels:
//   - the round podium (r 25 m, 11 m): a white ground floor with narrow windows in pairs, the balcony round it, the
//     glazed upper floor set back under the dark saucer of its roof, the plant on the roof (Street View, 30 Nov 2026);
//   - the concrete shaft (r 7.4 m at the podium to 5.8 m), its round windows in pairs on each side;
//   - under the pod the dark windowed ring and the dark collar with its white ribs fanning out to the deck at 168 m;
//   - the deck with its glass band, the terrace's white edge and floor, the storey above with its white panels;
//   - the red lattice with the dishes from 179 to 190 m and the mast to 314 m in seven red and white bands.
// The entrance gateway in front (its glass wall, lawn roof), the playground and the car park, and the tower's near detail
// (the terrace's rail and net, the storey's glass, the antennas): src/world/tln/teletornfront.js, built near only.
// Seen from far away like the map's own block was, so it is built (in steps, through the work queue) as soon as its
// map square is there rather than when the car comes near; one merged mesh of about 7000 triangles.
// The car lift on its north-east side (Martin, 29 Nov 2026), its bridge through a gap in the terrace's rail and the
// terrace to drive round: src/world/tln/teletornlift.js, built in the same job after the tower.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { createTeletornLift, LIFT_AT } from './teletornlift.js';
import { createTeletornFront } from './teletornfront.js';
import { createTeletornJump } from './teletornjump.js';
import { NOTHING, TT_BLEND, askTower, towerSteps } from './teletornblend.js';

const C = [2307.2, -940.2];
const KEY = '4_-1', BASE = 2413, X0 = 1760, Z0 = -1440;
const R0 = 7.4, R1 = 5.8, SH0 = 11, SH1 = 152;            // the shaft: radius at its foot and top, from 11 to 152 m
const COL = {
  concrete: 0xbfbdb6, concrete2: 0xb3b1aa, white: 0xebeae5, glass: 0x3f4b58, glass2: 0x56636f, roof: 0x4b4d52,
  plant: 0x9a9ca1, win: 0x2f343b, rail: 0xc4ccd2, red: 0xb33a2c, lattice: 0x963829, dish: 0xe9e8e3, mullion: 0xe2e2de,
  hole: 0x24282d, floor: 0xc8c2b5, soffit: 0x3a3e45, fascia: 0x2c2f35, inside: 0x39414b, joint: 0xc9c9c4,
};

const rAt = (h) => R0 + ((R1 - R0) * (h - SH0)) / (SH1 - SH0);

export function teletornWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: C[0], z: C[1], wall: COL.concrete, roof: COL.roof, reach: 40, hide: true }]);
}

// a ring (open tube) between two heights, as a cylinder without its ends
const tube = (r0, r1, h, n = 40, a0 = 0, al = Math.PI * 2) => new THREE.CylinderGeometry(r1, r0, h, n, 1, true, a0, al);
const disc = (r, h, n = 40) => new THREE.CylinderGeometry(r, r, h, n);
// the shaft's concrete: one tile 5 m round and 11.75 m up (the shaft 41 m round at its foot, 141 m tall: 8 by 12 tiles)
function shaftTex() {
  const W = paintScale() < 0.8 ? 64 : 128, H = W * 2, c = document.createElement('canvas');
  c.width = W; c.height = H;
  const x = c.getContext('2d'), img = x.createImageData(W, H), d = img.data;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  // the grey, mottled in blocks of 4 px, lighter and darker a little
  const B = 4, bw = W / B, bh = H / B, blk = Array.from({ length: bw * bh }, () => (rnd() - 0.5) * 18);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const v = blk[((j / B) | 0) * bw + ((i / B) | 0)] + (rnd() - 0.5) * 6, o = (j * W + i) * 4;
    d[o] = 196 + v; d[o + 1] = 194 + v; d[o + 2] = 186 + v; d[o + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  const py = H / 11.75, px = W / 5;
  // the formwork's boards: faint seams up the shaft every 0.6 m
  x.fillStyle = 'rgba(70,68,62,0.08)';
  for (let k = 0; k < 8; k++) x.fillRect(Math.round(k * 0.625 * px), 0, 1, H);
  // streaks down from the joints, rust and rain
  for (let k = 0; k < 14; k++) {
    const sx = rnd() * W, sy = Math.floor(rnd() * 8) * 1.47 * py, len = (0.6 + rnd() * 2.2) * py, rust = rnd() < 0.35;
    const gr = x.createLinearGradient(0, sy, 0, sy + len);
    gr.addColorStop(0, rust ? 'rgba(140,96,62,0.3)' : 'rgba(80,80,78,0.24)'); gr.addColorStop(1, 'rgba(80,80,78,0)');
    x.fillStyle = gr; x.fillRect(sx, sy, 1 + rnd() * 2.5 * (W / 128), len);
  }
  // the pour joints every 1.47 m: a dark line and a lighter lip under it
  for (let k = 0; k < 8; k++) {
    const y = Math.round(k * 1.47 * py);
    x.fillStyle = 'rgba(60,58,54,0.45)'; x.fillRect(0, y, W, Math.max(1, W / 128));
    x.fillStyle = 'rgba(255,255,250,0.16)'; x.fillRect(0, y + Math.max(1, W / 128), W, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(8, 12);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function createTeletorn(scene, world, { shadows = true, note, busy = () => false, onLap, onLapStart, record } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // (and the car lift on the south-west side, src/world/tln/teletornlift.js, with room round it)
  world.addClearing({ test: (x, z) => Math.hypot(x - C[0], z - C[1]) < 27 || Math.hypot(x - LIFT_AT[0], z - LIFT_AT[1]) < 12 });
  const lift = createTeletornLift(scene, world, { shadows, note, onLap, onLapStart, record });
  // the jump off the terrace: a board through the rail, a parachute, a target below (src/world/tln/teletornjump.js)
  const jump = createTeletornJump(scene, world, { shadows, note });
  // the gateway, the playground and the car park in front, and the tower's near detail: built only near, never
  // while racing (the Pirita lap is 1.1 km away at its nearest), src/world/tln/teletornfront.js
  const front = createTeletornFront(scene, world, { shadows, busy, TOWER: C });

  function* build() {
    const blend = TT_BLEND && (yield* towerSteps(group, world.heightAt(C[0], C[1]), C, { shadows }));
    const p = blend ? NOTHING : new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    const g = world.heightAt(C[0], C[1]);
    const [cx, cz] = C;
    // ---- the podium (the photos of 30 Nov: a white ground floor with narrow windows in pairs, a balcony round it at
    // the gateway's height, the glazed upper floor set back under a dark saucer of a roof that overhangs it)
    p.add(keep(tube(24.4, 24.4, 4.4, 48)), COL.white, cx, g + 2.2, cz);               // the ground floor's wall
    for (let k = 0; k < 22; k++) {                                                      // its narrow windows, in pairs
      const a = ((k + 0.25) / 22) * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a);
      for (const o of [-0.45, 0.45]) {
        const b = a + o / 24.4;
        p.box(0.5, 1.7, 0.12, COL.win, cx + Math.cos(b) * 24.43, g + 2.1, cz + Math.sin(b) * 24.43, Math.atan2(dx, dz));
      }
    }
    p.add(keep(disc(25, 0.3, 48)), COL.white, cx, g + 4.55, cz);                       // the balcony's slab
    p.add(keep(tube(24.9, 24.9, 0.95, 48)), COL.rail, cx, g + 5.2, cz);                // its glass rail
    p.add(keep(tube(24.95, 24.95, 0.08, 48)), COL.mullion, cx, g + 5.7, cz);
    p.add(keep(tube(23.4, 23.4, 3.6, 48)), COL.glass2, cx, g + 6.5, cz);                // the glazed upper floor
    for (let k = 0; k < 60; k++) {
      const a = (k / 60) * Math.PI * 2;
      p.box(0.14, 3.6, 0.16, COL.mullion, cx + Math.cos(a) * 23.45, g + 6.5, cz + Math.sin(a) * 23.45, -a);
    }
    for (let k = 0; k < 9; k++) {                                                       // air units on the balcony, west side
      const a = Math.PI * (0.55 + k * 0.045);
      p.box(0.9, 0.7, 0.6, 0xd6d7d4, cx + Math.cos(a) * 24.3, g + 5.05, cz + Math.sin(a) * 24.3, -a);
    }
    p.add(keep(tube(23.4, 26.3, 0.9, 48)), COL.soffit, cx, g + 8.75, cz);              // the roof's underside, flaring out
    p.add(keep(tube(26.3, 26.0, 1.1, 48)), COL.fascia, cx, g + 9.75, cz);              // its dark edge
    p.add(keep(disc(26.0, 0.12, 48)), COL.roof, cx, g + 10.3, cz);                      // the roof
    // the plant on the roof: rows of grey boxes east and south-west of the shaft, white domes, as the photos show
    for (const [dx, dz, w, d] of [[11, 3, 7, 3.2], [11.5, -3, 5, 2.6], [-8, 12, 3, 6], [-12, 8, 5, 2.4], [4, 13, 2.6, 2.6], [-3, -13, 6, 2.4]]) {
      p.box(w, 1.6, d, COL.plant, cx + dx, g + 11.15, cz + dz);
    }
    for (const [dx, dz] of [[8, 6], [9.5, 4.5], [6.5, 8], [-9, 2], [-8, 4], [2, 9.5]]) p.add(keep(new THREE.SphereGeometry(0.55, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2)), COL.dish, cx + dx, g + 10.36, cz + dz);
    for (let k = 0; k < 16; k++) {                                                      // (the podium's wall, for the car)
      const a = ((k + 0.5) / 16) * Math.PI * 2;
      solids.push({ x: cx + Math.cos(a) * 24.4, z: cz + Math.sin(a) * 24.4, yaw: Math.PI / 2 - a, hx: 5.2, hz: 0.9, tall: 11.3 });
    }
    yield;
    // (the entrance gateway north of the podium, its glass wall and lawn roof: src/world/tln/teletornfront.js; a
    // plain stand-in for it here, seen from afar, hidden while the near one is shown)
    const gp = new Parts();
    front.farGate(gp);
    // ---- the shaft and its round windows, in pairs. Its concrete in a picture of its own (Martin, 1 Dec 2026: "detail
    // the tower long part itself, the shaft. when moving up perhaps some more texture would be good"): the pour joints
    // every 1.5 m, the formwork's boards, rust and rain streaks down from the joints, the grey mottled; a small tile,
    // repeated round and up it
    {
      const geo = tube(R0, R1, SH1 - SH0, 36);
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: shaftTex() }));
      m.position.set(cx, g + (SH0 + SH1) / 2, cz);
      m.castShadow = shadows; m.receiveShadow = true;
      m.updateMatrix(); m.matrixAutoUpdate = false;
      group.add(m);
    }
    yield;
    const hole = keep(new THREE.CircleGeometry(0.42, 10));
    for (let k = 0; k < 4; k++) {
      for (const off of [-0.11, 0.11]) {
        const a = (k / 4) * Math.PI * 2 + Math.PI / 4 + off;
        for (let h = 13; h < SH1 - 4; h += h < 60 ? 3.3 : 6.6) {
          const r = rAt(h) + 0.04, dx = Math.cos(a), dz = Math.sin(a);
          p.add(hole, COL.hole, cx + dx * r, g + h, cz + dz * r, Math.atan2(dx, dz));
        }
      }
      if (jobs.late()) yield;
    }
    solids.push({ x: cx, z: cz, yaw: 0, hx: 6.6, hz: 6.6 }, { x: cx, z: cz, yaw: Math.PI / 4, hx: 6.6, hz: 6.6 });
    yield;
    // ---- under the pod: the dark windowed ring, the dark underside of the collar and its white ribs fanning out
    p.add(keep(tube(R1 + 0.25, R1 + 0.25, 8, 36)), COL.glass, cx, g + SH1 + 4, cz);
    for (let k = 0; k < 24; k++) {
      const a = (k / 24) * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a);
      p.box(0.35, 8, 0.35, COL.concrete, cx + dx * (R1 + 0.4), g + SH1 + 4, cz + dz * (R1 + 0.4));  // the ring's mullions
    }
    p.add(keep(tube(R1 + 0.3, 18.5, 8.3, 40)), COL.soffit, cx, g + 164.15, cz);         // the collar
    {
      const run = 18.5 - (R1 + 0.3), rise = 8.3, len = Math.hypot(run, rise), tilt = Math.atan2(rise, run);
      const rib = keep(new THREE.BoxGeometry(0.75, 0.5, len).rotateX(-tilt));
      for (let k = 0; k < 32; k++) {
        const a = ((k + 0.5) / 32) * Math.PI * 2, dx = Math.cos(a), dz = Math.sin(a), rm = (R1 + 0.3 + 18.5) / 2;
        // (just under the collar's face: out from its middle by a little, along the face's normal)
        const nx = -Math.sin(tilt) * 0.3, ny = -Math.cos(tilt) * 0.3;
        p.add(rib, COL.white, cx + dx * (rm - nx), g + 164.15 + ny, cz + dz * (rm - nx), Math.atan2(dx, dz));
      }
    }
    yield;
    // ---- the deck with its ribbon of windows, the terrace's white edge and floor; the storey above it: dark inside
    // (its leaning glass, the terrace's rail and the net over the walk round it are the near detail, teletornfront.js)
    p.add(keep(disc(20, 0.9)), COL.white, cx, g + 168.75, cz);
    p.add(keep(tube(19.6, 19.6, 2.8)), COL.glass, cx, g + 170.6, cz);
    p.add(keep(disc(18.8, 2.8)), COL.win, cx, g + 170.6, cz);
    for (let k = 0; k < 48; k++) {
      const a = (k / 48) * Math.PI * 2;
      p.box(0.22, 2.8, 0.3, COL.white, cx + Math.cos(a) * 19.65, g + 170.6, cz + Math.sin(a) * 19.65, -a);
    }
    p.add(keep(disc(21.6, 0.7)), COL.floor, cx, g + 172.35, cz);                         // the terrace floor, worn concrete
    p.add(keep(tube(21.65, 21.65, 1.0, 48)), COL.white, cx, g + 172.0, cz);              // its edge
    p.add(keep(disc(12.4, 5)), COL.inside, cx, g + 175.2, cz);                           // the storey above, seen through its glass
    p.add(keep(tube(13.5, 13.5, 1.8, 48)), COL.white, cx, g + 176.8, cz);                // its band of white panels
    for (let k = 0; k < 40; k++) {
      const a = (k / 40) * Math.PI * 2;
      p.box(0.05, 1.8, 0.1, COL.joint, cx + Math.cos(a) * 13.52, g + 176.8, cz + Math.sin(a) * 13.52, -a);
    }
    p.add(keep(disc(13.7, 0.5)), COL.white, cx, g + 177.95, cz);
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
    // the mast in three steps, banded red and white in seven bands from the lattice to the tip (the photo of June 2012)
    const mast = [[190.2, 232, 2.4, 2.1], [232, 276, 1.6, 1.3], [276, 313, 0.75, 0.45]];
    const band = (h) => Math.floor(((h - 190.2) / (313 - 190.2)) * 7) % 2 ? COL.white : COL.red;
    for (const [h0, h1, r0, r1] of mast) {
      const n = Math.round((h1 - h0) / 4);
      for (let k = 0; k < n; k++) {
        const a = h0 + ((h1 - h0) * k) / n, b = h0 + ((h1 - h0) * (k + 1)) / n;
        const ra = r0 + ((r1 - r0) * k) / n, rb = r0 + ((r1 - r0) * (k + 1)) / n;
        p.add(keep(new THREE.CylinderGeometry(rb, ra, b - a, 12, 1, true)), band((a + b) / 2), cx, g + (a + b) / 2, cz);
      }
      p.add(keep(disc(r0 + 0.25, 0.5, 12)), COL.red, cx, g + h0 + 0.25, cz);           // the step's collar
    }
    p.add(keep(new THREE.SphereGeometry(0.55, 10, 6)), COL.red, cx, g + 313.6, cz);      // the light on top
    yield 'frame';

    const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    const m = blend ? null : p.mesh(mat);
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    const gm = gp.mesh(mat);
    if (gm) { gm.castShadow = shadows; gm.receiveShadow = true; gm.matrixAutoUpdate = false; group.add(gm); front.setFar(gm); }
    for (const q of geos) q.dispose();
    yield;
    yield* world.addSolidsSteps(solids);
    yield;
    yield* lift.build();
    done = true;
  }
  // (the jump's board, canopy and target: for a drive up there only, so built once nobody is racing or hotlapping,
  // after the tower. Built in the tower's job they went up mid-lap on the Pirita-Kose lap, 1.1 km away, Martin 1 Dec 2026)
  function* buildJump() { yield* jump.build(); }

  let built = false, done = false, jumpQueued = false;
  return {
    info: () => ({ built, ...front.info() }),
    lift,
    jump,
    front,
    // every frame with the car that hits things: the glass that breaks (teletornfront.js)
    tick: (car, dt, sound) => front.tick(car, dt, sound),
    update(car) {
      front.update(car);
      jump.update(car, busy());
      if (done && !jumpQueued && car && !busy()) { jumpQueued = true; jobs.add(buildJump, 'teletorn jump'); }
      if (built || !car || !world.ready(C[0], C[1]) || !world.ready(2285, -1050)) return;
      // (Blender's: from as near as the haze shows it, and never on a lap)
      if (TT_BLEND && !askTower(car, C, busy())) return;
      built = true;
      jobs.add(build, 'teletorn');
    },
  };
}
