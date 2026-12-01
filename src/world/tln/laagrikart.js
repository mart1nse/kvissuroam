// The Laagri kart centre (Pärnu mnt 558a, Tallinn's south-west edge), on the list of Tallinn's car places. Martin, 30
// Nov 2026: "very nice expert detailing ... Tone of the tarmac, lines, facades kerbstones everything".
//
// The kart track is on the roof of a supermarket. The roof was a car park before, and its ramp is still there: in
// under the brown tower at the building's north corner, up along the north-west wall between brown walls, onto the
// deck by the black office block. Here the map's plain block is taken away and the building made by hand, so that
// a car drives up that ramp and round the track:
//  - the deck with the track's tyre rows as they lie in the air photo (about 1270 stacks: black, red and white where
//    the red and white barriers stand), the nine lamp posts of the old car park, the footbridge over the track, the
//    pit building and the karts waiting beside it, the stores in the corner behind the ramp's top;
//  - the ramp, its walls and the height bar over its door;
//  - the walls: blue sheet with the shop's red boards to the north-east and south-east, black to the south-west, the
//    brown north tower with its sign over the ramp's door, the black office block and the south tower, the sign
//    frame on the east corner.
// The physics (the slabs, the walls a car meets, the tyres) is in laagrideck.js.
//
// Measured: the block, its towers and the ramp from the map's own model (block 4003), the track from the Land Board's
// 2025 air photo at 10 cm a pixel (nothing of the photo is pasted), the walls' colours, boards and openings from the
// Land Board's slanted air photos of 2024. Not measured: the ramp's own slope (it is drawn from the ground at the
// door to the deck at the end of its wall), the windows' places, the footbridge's height. The boards carry the
// shop's name and the plain word for the place, not the sponsor's.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { setHouseColours } from '../streetkit.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { painterFor, glass, wallQuads, instanced } from './culture.js';
import { kartShape } from './fkkart.js';
import { DECK, SEC, SX0, SZ0, BASE, O, U, at, MID, BW, BD, NOTCH, RAMP, GATE, rampY, TOWERS, STORES, LAMPS, BRIDGE, KARTS, TYRES, laagriDeck } from './laagrideck.js';

const F = frame(O, U);
const COL = { blue: 0x4f6f9f, brown: 0x6f4a35, black: 0x303338, base: 0x8f918f, concrete: 0xcbc5b6, ramp: 0xa6a39b, red: 0xc23a40, steel: 0x7d8288, glass: 0x27313b, green: 0x4faa68 };
const WALL_TOP = DECK + 1.1, FOOT = 37.8;                 // the walls' top (a parapet round the deck) and how far down they go
// the tower over the ramp's lane: its underside steps up with the ramp, [v0, v1, underside]
const SOFFIT = [[0, 7, 45.6], [7, 13, 46.6], [13, 19.4, 47.6]];

// The map's own block is not drawn (and the two canopies beside it are plain)
export function lgWalls(walls) {
  if (!walls || !walls.sectors) return;
  // (the map square's own colour survey has the block three times, by the north tower: a hand-set entry takes a
  // surveyed one's place only within 30 m of it, and a triangle goes to the nearest entry, so each of them is named)
  setHouseColours(walls, SEC, SX0, SZ0, [
    ...[MID, [-12997.6, 13437.4], [-12994.3, 13434.4], [-12985.7, 13426.2]].map(([x, z]) => ({ base: BASE, x, z, wall: 0x8f918f, roof: 0xcbc5b6, reach: 130, hide: true })),
    { base: 4623, x: at(24.5, -8)[0], z: at(24.5, -8)[1], wall: 0xc8787c, roof: 0x8e9196, reach: 16, plain: true },       // the drive-in's canopy
  ]);
  setHouseColours(walls, '-19_22', -12960, SZ0, [{ base: 4673, x: at(64, 17)[0], z: at(64, 17)[1], wall: 0x8f949a, roof: 0x8a8d92, reach: 30, plain: true }]);
}

// a light tyre pile for a roof full of them: six sides, the tread's groove, the hole
function lightPile() {
  const pos = [], col = [], idx = [], SIDES = 6, R = 0.31;
  const ring = (y, r, c) => { const o = pos.length / 3; for (let k = 0; k < SIDES; k++) { const a = (k / SIDES) * Math.PI * 2; pos.push(Math.cos(a) * r, y, Math.sin(a) * r); col.push(c, c, c); } return o; };
  const rows = [ring(0, R, 0.62), ring(0.19, R, 0.8), ring(0.2, R - 0.03, 0.4), ring(0.21, R, 0.8), ring(0.4, R, 0.92), ring(0.4, 0.17, 1.15), ring(0.3, 0.17, 0.25)];
  for (let j = 0; j < rows.length - 1; j++) for (let k = 0; k < SIDES; k++) { const a = rows[j], b = rows[j + 1], k2 = (k + 1) % SIDES; idx.push(a + k, a + k2, b + k, b + k, a + k2, b + k2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// the boards' picture: regions in metres, 24 pixels a metre in a 1024 x 512 picture
const PPM = 24, AW = 1024, AH = 512;
const REG = {
  rimi: { x: 0.2, y: 0.2, w: 6.4, h: 2.2 }, hours: { x: 7.0, y: 0.2, w: 10.4, h: 3.4 }, kart: { x: 17.8, y: 0.2, w: 8.4, h: 3.6 }, park: { x: 26.6, y: 0.2, w: 1.7, h: 1.7 },
  fruit: { x: 28.8, y: 0.2, w: 10.4, h: 3.4 }, banner: { x: 0.2, y: 4.2, w: 12, h: 0.9 }, windows: { x: 12.6, y: 4.2, w: 14, h: 1.4 }, doors: { x: 27, y: 4.2, w: 9, h: 3.4 },
  band: { x: 0.2, y: 6.0, w: 12, h: 2.4 }, bar: { x: 12.6, y: 6.0, w: 7, h: 0.3 }, deck: { x: 0.2, y: 9.0, w: 12, h: 12 },
};

export function createLaagriKart(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const deck = laagriDeck(world);
  const tyreGroup = still(new THREE.Group());
  group.add(tyreGroup);

  function* build() {
    const k = paintScale();
    // ---- the boards' picture
    const cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.fillStyle = '#8f918f'; g.fillRect(0, 0, cv.width, cv.height);
    const P = (r) => painterFor(g, r, PPM, k);
    {
      let p = P(REG.rimi);
      p.r(0, 0, 6.4, 2.2, '#c23a40'); p.text('Rimi', 2.4, 1.2, 1.5, '#ffffff', 'italic 800'); p.text('HYPER', 4.9, 0.72, 0.5, '#ffffff', '700');
      p = P(REG.hours);
      p.r(0, 0, 10.4, 3.4, '#c23a40'); p.text('Rimi', 3.4, 1.8, 2.3, '#ffffff', 'italic 800'); p.text('8–22', 7.9, 1.75, 1.5, '#ffffff', '700');
      p = P(REG.kart);
      p.r(0, 0, 8.4, 3.6, '#22262b'); p.r(0, 0, 8.4, 1.25, '#4faa68'); p.text('KARDIKESKUS', 4.2, 0.62, 0.78, '#ffffff', '800'); p.text('LAAGRI', 4.2, 2.4, 1.3, '#ffffff', '800', 1.15);
      p = P(REG.park);
      p.r(0, 0, 1.7, 1.7, '#3f72b8'); p.text('P', 0.85, 0.82, 1.3, '#ffffff', '700');
      // a board of fruit: red on a pale ground, as the shop's picture boards
      p = P(REG.fruit);
      p.r(0, 0, 10.4, 3.4, '#e9d5d2');
      let seed = 5;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (let j = 0; j < 46; j++) { const s = rnd() * 10.4, y = rnd() * 3.4, r = 0.32 + rnd() * 0.3; p.disc(s, y, r, j % 3 ? '#c8454a' : '#d86a62'); p.disc(s - r * 0.3, y + r * 0.55, r * 0.28, '#7fa46a'); }
      p = P(REG.banner);
      p.r(0, 0, 12, 0.9, '#4faa68'); for (let s = 1.5; s < 12; s += 3) p.text('KARDIKESKUS', s, 0.45, 0.34, '#ffffff', '800');
      p = P(REG.windows);
      p.r(0, 0, 14, 1.4, '#303338'); for (let s = 0.5; s < 13.5; s += 2) glass(p, s, 0.2, s + 1.1, 1.2, { bay: 1.1, sky: true, frame: '#565a60' });
      p = P(REG.doors);
      p.r(0, 0, 9, 3.4, '#303338'); for (const s of [0.6, 4.9]) { p.r(s - 0.1, 0, s + 3.6, 3.1, '#5d6066'); p.r(s, 0, s + 3.5, 3.0, '#8d9197'); for (let y = 0.5; y < 3; y += 0.5) p.r(s, y - 0.015, s + 3.5, y + 0.015, 'rgba(0,0,0,0.2)'); }
      p = P(REG.band);
      p.r(0, 0, 12, 2.4, '#6f4a35'); glass(p, 0.3, 0.25, 11.7, 2.15, { bay: 1.3, ys: [1.2], sky: true, frame: '#3a2a22' });
      p = P(REG.bar);
      for (let s = 0; s < 7; s += 0.5) p.r(s, 0, s + 0.5, 0.3, Math.round(s * 2) % 2 ? '#22262b' : '#e3c24d');
    }
    yield;
    {
      // the deck: pale concrete in fields of 7.5 m, the joints between them, rubber and rain on it
      const p = P(REG.deck);
      p.r(0, 0, 12, 12, '#cbc5b6');
      let seed = 23;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (let j = 0; j < 90; j++) { const s = rnd() * 12, y = rnd() * 12, r = 0.3 + rnd() * 1.1; g.globalAlpha = 0.05 + rnd() * 0.05; p.disc(s, y, r, rnd() < 0.5 ? '#a9a498' : '#ddd8cb'); }
      g.globalAlpha = 1;
      for (let s = 0; s <= 12; s += 1.2) { p.r(s - 0.012, 0, s + 0.012, 12, 'rgba(120,116,106,0.55)'); p.r(0, s - 0.012, 12, s + 0.012, 'rgba(120,116,106,0.55)'); }
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex });
    yield 'frame';

    const foot = deck.footY() ?? world.heightAt(...at(4, 1.5));
    const A = areaKit(world, group, { shadows }), p = A.p;
    // a box of the building's frame between heights over the sea
    const B = (u0, v0, u1, v1, y0, y1, c) => A.box(F, (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0, y0, y1, c, 0);
    const Q = wallQuads(AW, AH, PPM);
    // a board on a wall: from (u0, v0) to (u1, v1) along the wall, its face away from the building's middle (or
    // from `mid`, a point of the frame, for a wall that is not one of the outer ones)
    const board = (a, b, y0, y1, r, m0 = 0, m1 = r.w, mid = null) => Q.wall(at(a[0], a[1]), at(b[0], b[1]), mid ? at(mid[0], mid[1]) : MID, y0, y1, r, 0.07, m0, m1);

    // ---- the deck: its floor in the picture's concrete (a field of the picture is 12 m, laid again and again)
    {
      const pos = [], uv = [], idx = [], R = REG.deck, u0 = R.x / (AW / PPM), v1 = 1 - R.y / (AH / PPM), du = R.w / (AW / PPM), dv = R.h / (AH / PPM);
      const rect = (a0, b0, a1, b1) => {
        for (let a = a0; a < a1 - 0.01; a += 12) for (let b = b0; b < b1 - 0.01; b += 12) {
          const a2 = Math.min(a1, a + 12), b2 = Math.min(b1, b + 12), o = pos.length / 3;
          for (const [s, t] of [[a, b], [a2, b], [a2, b2], [a, b2]]) { const [x, z] = at(s, t); pos.push(x, DECK + 0.005, z); uv.push(u0 + (du * (s - a)) / 12, v1 - (dv * (t - b)) / 12); }
          idx.push(o, o + 2, o + 1, o, o + 3, o + 2);
        }
      };
      rect(RAMP.wall, 0, BW, NOTCH[1]); rect(RAMP.wall, NOTCH[1], NOTCH[0], BD); rect(0.5, RAMP.v1, RAMP.wall, BD);
      const gm = new THREE.BufferGeometry();
      gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      gm.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      gm.setIndex(idx);
      gm.computeVertexNormals(); gm.computeBoundingSphere();
      const m = new THREE.Mesh(gm, mat);
      m.receiveShadow = shadows; m.matrixAutoUpdate = false;
      group.add(m);
    }
    yield;

    // ---- the ramp: its lane from the door to the deck, the walls beside it
    {
      const pos = [], col = [], c = new THREE.Color();
      // a..d: [u, v, y] round a face
      const quad = (a, b, d, e, hex) => {
        c.set(hex);
        const pt = [a, b, d, e].map(([u, v, y]) => { const [x, z] = at(u, v); return [x, y, z]; });
        for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(pt[i][0], pt[i][1], pt[i][2]); col.push(c.r, c.g, c.b); }
      };
      const yAt = (v) => (v <= RAMP.v0 ? foot : rampY(v, foot)) + 0.03;
      const cuts = [-1.2, RAMP.v0];
      for (let v = RAMP.v0 + 3; v < RAMP.v1; v += 3) cuts.push(v);
      cuts.push(RAMP.v1);
      for (let j = 0; j + 1 < cuts.length; j++) {
        const v0 = cuts[j], v1 = cuts[j + 1], y0 = yAt(v0), y1 = yAt(v1);
        quad([RAMP.u0, v0, y0], [RAMP.u1, v0, y0], [RAMP.u1, v1, y1], [RAMP.u0, v1, y1], COL.ramp);
        // a drain's line down the middle
        quad([3.85, v0, y0 + 0.01], [4.05, v0, y0 + 0.01], [4.05, v1, y1 + 0.01], [3.85, v1, y1 + 0.01], 0x8d8a83);
        if (v0 < 0) continue;
        // the outer wall: concrete up to the lane, brown over it; the wall on the deck's side: brown up to the deck's parapet
        const out0 = v0 < 19.4 ? Math.max(y0, SOFFIT.find((q) => v0 < q[1])[2]) : y0 + 1.15, out1 = v1 <= 19.4 ? Math.max(y1, SOFFIT.find((q) => v1 <= q[1])[2]) : y1 + 1.15;
        if (v0 >= 7 - 0.01) {
          quad([0, v0, FOOT], [0, v1, FOOT], [0, v1, y1], [0, v0, y0], COL.base);
          quad([0, v0, y0], [0, v1, y1], [0, v1, out1], [0, v0, out0], COL.brown);
          quad([RAMP.u0, v0, y0], [RAMP.u0, v1, y1], [RAMP.u0, v1, out1], [RAMP.u0, v0, out0], COL.brown);
          quad([0, v0, out0], [0, v1, out1], [RAMP.u0, v1, out1], [RAMP.u0, v0, out0], COL.steel);
        }
        quad([RAMP.u1, v0, y0], [RAMP.u1, v1, y1], [RAMP.u1, v1, WALL_TOP], [RAMP.u1, v0, WALL_TOP], COL.brown);
      }
      // the top of the wall between the ramp and the deck, and its end at the way onto the deck
      quad([RAMP.u1, 19.4, WALL_TOP], [RAMP.wall, 19.4, WALL_TOP], [RAMP.wall, GATE[0] - 0.2, WALL_TOP], [RAMP.u1, GATE[0] - 0.2, WALL_TOP], COL.steel);
      quad([RAMP.wall, 19.4, DECK], [RAMP.wall, GATE[0] - 0.2, DECK], [RAMP.wall, GATE[0] - 0.2, WALL_TOP], [RAMP.wall, 19.4, WALL_TOP], COL.brown);
      quad([RAMP.u1, GATE[0] - 0.2, DECK], [RAMP.wall, GATE[0] - 0.2, DECK], [RAMP.wall, GATE[0] - 0.2, WALL_TOP], [RAMP.u1, GATE[0] - 0.2, WALL_TOP], COL.brown);
      // the ramp's level end runs on into the deck's corner; its outer wall up there
      quad([0, RAMP.v1, FOOT], [0, 58, FOOT], [0, 58, WALL_TOP], [0, RAMP.v1, WALL_TOP], COL.brown);
      const gm = new THREE.BufferGeometry();
      gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      gm.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      gm.computeVertexNormals(); gm.computeBoundingSphere();
      const m = new THREE.Mesh(gm, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
      m.receiveShadow = shadows; m.castShadow = shadows; m.matrixAutoUpdate = false;
      group.add(m);
    }
    yield;

    // ---- the north tower: brown, on a pillar over the ramp's door; the plant on its roof
    {
      const T = 54.3;
      B(RAMP.wall, 0, 14.1, 10, FOOT, T, COL.brown);                                   // beside the lane
      B(RAMP.u1, 10, 8.6, 19.4, FOOT, T, COL.brown);
      B(RAMP.u1, 0, RAMP.wall, 10, FOOT, T, COL.brown);
      for (const [v0, v1, y] of SOFFIT) B(0, v0, RAMP.u1, v1, y, T, COL.brown);         // over the lane
      B(0, 0, 0.5, 0.5, FOOT, SOFFIT[0][2], COL.brown);                                // the corner pillar
      B(0, 0, 14.1, 0.25, T, T + 0.35, COL.steel); B(0, 0, 0.25, 19.4, T, T + 0.35, COL.steel); B(13.85, 0, 14.1, 10, T, T + 0.35, COL.steel);
      B(3.1, 3.9, 8.4, 5.9, T, T + 1.7, 0xb9bdc2); B(1.8, 15.5, 6.6, 17.9, T, T + 1.5, 0xd5d8dc); B(9.6, 2, 12.6, 4.4, T, T + 0.9, 0xaeb2b7);
      // the height bar over the door, the sign over it, the P at the corner, the kart board on the side to the canopy
      board([0.7, -0.02], [7.2, -0.02], SOFFIT[0][2] - 0.75, SOFFIT[0][2] - 0.45, REG.bar);
      board([0.9, 0], [7.3, 0], 47.3, 49.5, REG.rimi);
      board([14.1, 0.5], [14.1, 2.2], 51.9, 53.6, REG.park, 0, REG.park.w, [5, 5]);
      board([14.1, 2.9], [14.1, 9.6], 50.3, 53.2, REG.kart, 0, REG.kart.w, [5, 5]);
      // the glazing along the lane's side of the tower
      board([0, 7.5], [0, 19], 48.6, 51, REG.band);
    }
    yield;

    // ---- the outer walls, with the parapet round the deck: blue sheet to the car parks, black to the back
    B(14.1, 0, BW, 0.3, FOOT, WALL_TOP, COL.blue);                                      // north-east
    B(BW - 0.3, 0, BW, NOTCH[1], FOOT, WALL_TOP, COL.blue);                             // south-east
    B(NOTCH[0], NOTCH[1] - 0.3, BW, NOTCH[1], FOOT, WALL_TOP, COL.blue);
    B(NOTCH[0] - 0.3, NOTCH[1], NOTCH[0], 63.7, FOOT, WALL_TOP, COL.black);
    B(0.6, BD - 0.3, 61.5, BD, FOOT, WALL_TOP, COL.black);                              // south-west
    // a pale strip under the parapet's edge and the plinth along the car parks
    B(14.1, -0.03, BW + 0.03, 0.3, WALL_TOP, WALL_TOP + 0.08, COL.steel); B(BW - 0.3, 0, BW + 0.03, NOTCH[1], WALL_TOP, WALL_TOP + 0.08, COL.steel); B(0.6, BD - 0.3, 61.5, BD + 0.03, WALL_TOP, WALL_TOP + 0.08, COL.steel);
    // the boards: the shop's hours on both sides of the east corner, fruit along the walls, its name by the drive-in
    board([62.4, 0], [72.8, 0], 46.2, 49.6, REG.hours);
    board([BW, 0.6], [BW, 11], 46.2, 49.6, REG.hours);
    board([BW, 13], [BW, 23.4], 46.2, 49.6, REG.fruit);
    board([BW, 25], [BW, 35.4], 46.2, 49.6, REG.fruit);
    board([15.2, 0], [21.6, 0], 47.3, 49.5, REG.rimi);
    board([31, 0], [41.4, 0], 46.2, 49.6, REG.fruit);
    // the row of small windows high in the back wall
    for (const u of [6, 22, 38]) board([u, BD], [u + 14, BD], 46.6, 48, REG.windows);
    yield;

    // ---- the black office block at the west corner and the south tower
    {
      const [w] = TOWERS.west, [s] = TOWERS.south;
      B(w[0], w[1], w[2], w[3], FOOT - 1.5, w[4], COL.black);
      B(w[0] - 0.05, w[1] - 0.05, w[2] + 0.05, w[3] + 0.05, w[4], w[4] + 0.3, COL.steel);
      B(-12, 62, -5, 66, w[4], w[4] + 1.3, 0xd5d8dc);                                  // the coolers on its roof
      for (const y of [43.4, 47.2]) { board([w[0], 58.6], [w[0], 71.5], y, y + 1.4, REG.windows, 0, 12.9); board([-20.6, w[3]], [-6.6, w[3]], y, y + 1.4, REG.windows); }
      board([-19.6, w[1]], [-10.6, w[1]], 40.4, 43.8, REG.doors, 0, REG.doors.w, [-10, 65]);                        // two garage doors to the yard beside the ramp
      board([-19.6, w[1]], [-5.6, w[1]], 47.2, 48.6, REG.windows, 0, REG.windows.w, [-10, 65]);
      B(s[0], s[1], s[2], s[3], FOOT, s[4], COL.black);
      B(s[0] - 0.05, s[1] - 0.05, s[2] + 0.05, s[3] + 0.05, s[4], s[4] + 0.3, COL.steel);
      board([NOTCH[0], 64.4], [NOTCH[0], 71.4], 46.6, 48, REG.windows, 0, 7);
    }
    yield;

    // ---- the sign frame on the east corner: a steel lattice with the kart centre's board to the main road
    {
      const [r] = TOWERS.frame, y0 = DECK, y1 = r[4];
      for (const u of [r[0] + 0.1, (r[0] + r[2]) / 2, r[2] - 0.4]) for (const v of [0.35, r[3] - 0.1]) B(u - 0.08, v - 0.08, u + 0.08, v + 0.08, y0, y1, COL.steel);
      for (const y of [y0 + 1.1, y1 - 0.1]) { B(r[0], 0.3, r[2] - 0.3, 0.42, y, y + 0.12, COL.steel); B(r[0], r[3] - 0.18, r[2] - 0.3, r[3] - 0.06, y, y + 0.12, COL.steel); }
      // (it faces the deck and the main road's traffic coming into town beyond it)
      B(r[0] + 0.2, r[3] - 0.14, r[2] - 0.5, r[3] - 0.06, y0 + 1.25, y1 - 0.1, 0x22262b);
      board([r[0] + 0.2, r[3] - 0.06], [r[2] - 0.5, r[3] - 0.06], y0 + 1.3, y1 - 0.15, REG.kart, 0, REG.kart.w, [69, -5]);
      board([r[0] + 0.2, r[3] - 0.14], [r[2] - 0.5, r[3] - 0.14], y0 + 1.3, y1 - 0.15, REG.kart, 0, REG.kart.w, [69, 9]);
    }
    // ---- the pit building on the deck: pale cabins, a blue roof over the counter, the glazed stair head
    {
      const [a, b] = TOWERS.pit;
      B(a[0], a[1], a[2] - 0.3, a[3], DECK, a[4], 0xd9dbde);
      B(a[0] - 0.9, 43, a[0] + 3.2, 50.4, a[4], a[4] + 0.12, 0x5b8fd0);
      for (const v of [43.2, 50.2]) B(a[0] - 0.85, v - 0.05, a[0] - 0.75, v + 0.05, DECK, a[4], COL.steel);
      for (const [v0, v1] of [[39, 41.6], [44, 49.4]]) B(a[0] - 0.04, v0, a[0], v1, DECK + 0.9, DECK + 2.0, COL.glass);
      B(b[0], b[1], b[2], b[3], DECK, b[4], 0x39424d);
      B(b[0] - 0.04, b[1] + 0.4, b[0], b[3] - 0.4, DECK + 0.2, b[4] - 0.3, 0x56677a);
    }
    // the stores in the corner behind the ramp's top: a white cabin, a heap under a blue cover
    B(...STORES[0].slice(0, 4), DECK, DECK + STORES[0][4], 0xe1e2e0);
    B(...STORES[1].slice(0, 4), DECK, DECK + STORES[1][4], 0x5b8fd0);
    // the green banners on the wall along the ramp
    for (const [v0, v1] of [[22, 34], [36, 48]]) Q.face(at(RAMP.wall + 0.03, v1), at(RAMP.wall + 0.03, v0), DECK + 0.12, DECK + 1.02, REG.banner);
    group.add(Q.mesh(mat));
    yield 'frame';
    jobs.upload(tex);
    yield;

    // ---- the lamp posts of the old car park: two heads each
    for (const [u, v] of LAMPS) {
      const [x, z] = at(u, v);
      p.add(new THREE.CylinderGeometry(0.07, 0.11, 8, 8), 0x8d9096, x, DECK + 4, z);
      p.box(2.6, 0.08, 0.08, 0x8d9096, x, DECK + 8, z, F.YAW);
      for (const s of [-1, 1]) { const [hx, hz] = at(u + s * 1.3, v); p.box(0.6, 0.12, 0.28, 0x6d7076, hx, DECK + 7.95, hz, F.YAW); }
    }
    // ---- the footbridge over the track: a stair at each end, the span between, its rails
    {
      const { a, b, w, y, stair } = BRIDGE, l = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
      const pa = at(a[0], a[1]), pb = at(b[0], b[1]), yaw = Math.atan2(-(pb[1] - pa[1]), pb[0] - pa[0]);
      const P2 = (s) => at(a[0] + d[0] * s, a[1] + d[1] * s);
      const piece = (s0, s1, y0, y1, wid, c, off = 0) => { const [x, z] = P2((s0 + s1) / 2), n = [-(pb[1] - pa[1]) / l, (pb[0] - pa[0]) / l]; p.box(s1 - s0, y1 - y0, wid, c, x + n[0] * off, DECK + (y0 + y1) / 2, z + n[1] * off, yaw); };
      piece(stair, l - stair, y - 0.14, y, w, 0x7b7f85);
      const N = 8;
      for (let j = 0; j < N; j++) { const t0 = (stair * j) / N, t1 = (stair * (j + 1)) / N, top = (y * (j + 1)) / N; piece(t0, t1, top - 0.14, top, w, 0x7b7f85); piece(l - t1, l - t0, top - 0.14, top, w, 0x7b7f85); }
      for (const side of [-1, 1]) {
        piece(stair, l - stair, y + 1.0, y + 1.06, 0.06, 0x4a4d53, side * (w / 2));
        piece(stair, l - stair, y + 0.5, y + 0.54, 0.04, 0x4a4d53, side * (w / 2));
        for (let s = stair; s <= l - stair + 0.01; s += (l - 2 * stair) / 4) piece(s - 0.04, s + 0.04, 0, y + 1.06, 0.08, 0x4a4d53, side * (w / 2));
      }
      // the board across it, as the start's board
      piece(l / 2 - 2.6, l / 2 + 2.6, y + 1.1, y + 1.9, 0.08, 0x4faa68, -w / 2);
    }
    // ---- the karts in the pit lane
    {
      const kartMat = new THREE.MeshLambertMaterial({ vertexColors: true });
      const list = KARTS.map(([u, v, du, dv], j) => { const [x, z] = at(u, v), dx = U[0] * du - U[1] * dv, dz = U[1] * du + U[0] * dv; return [x, DECK + 0.02, z, Math.atan2(-dz, dx) + (j % 3 - 1) * 0.04, 1, null]; });
      for (const im of instanced(kartShape(), kartMat, list, 32)) { im.castShadow = shadows; group.add(im); }
    }
    yield;

    // ---- the tyres: one light shape, in clumps along the rows so that those out of sight are not drawn
    {
      const C = [new THREE.Color(0x3d3a47), new THREE.Color(0xc96a6a), new THREE.Color(0xe8e6de)];
      let seed = 41;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      const list = TYRES.map(([x, z, c]) => [x + (rnd() - 0.5) * 0.05, DECK, z + (rnd() - 0.5) * 0.05, rnd() * 6.283, rnd() < 0.25 ? 0.75 : 1, C[c]]);
      yield;
      const pile = lightPile(), tyreMat = new THREE.MeshLambertMaterial({ vertexColors: true });
      for (const im of instanced(pile, tyreMat, list, 128)) { tyreGroup.add(im); yield; }
    }
    yield* A.finishSteps();
    done = true;
  }

  let built = false, done = false;
  const NEED = [at(4, -10), at(36, 36), at(70, 70), at(-15, 65), at(70, 5)];
  return {
    deck,
    info: () => ({ built, done, tyres: TYRES.length, ledged: deck.ledged }),
    update(car) {
      if (!car) return;
      deck.update(car);
      const far = Math.hypot(car.x - MID[0], car.z - MID[1]);
      // (the tyres lie behind the parapet: seen from the deck and from the air above it, not from the car parks)
      tyreGroup.visible = far < 140 || (far < 420 && car.y > DECK - 2);
      if (built || far > 420 || !NEED.every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'laagri kart centre');
    },
  };
}
