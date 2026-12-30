// Ahvenisto's buildings by the stadium, by hand (Martin, 21 Dec 2026, after the furniture: "Do them all as much as
// possible"; the brief: "the long narrow paddock structure and the larger south-end building ..., grandstand").
// Each from the Topographic Database's outline (FIDs 8334, 8387, 8465, 8466, left out of the bake: tools/fin/bake.py
// HAND), the 2026 scan's roof heights and the 2026 air photo; the look from Martin's reference photos (the green-roofed
// hall with its teal band, blue and white everywhere). The grandstand east of the main straight and the stand row west
// of the paddock loop are not in the register: their outlines are read off the air photo, their heights off the scan.
// One merged piece of boxes for the walls and one for the metal, each with the shared grain; built in the circuit's job.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { Parts } from '../../race/landmarks.js';
import { grainy, metreUV } from '../grain.js';
import { cardOnly } from '../cardonly.js';
import { DATA } from '../../city.js';
import { bakeMat } from '../tln/bake.js';
import { placeRooms, roomSteps, takeGlass } from '../landrooms.js';
import { ROOMS } from '../rooms.js';
import { askWallLamps, wallLamps } from '../walllamps.js';
import { BOARDS } from './bank.js';                    // (the white boards west of the paddock loop, bleachers east)

// Stage one of the film-like pass (Martin, 22 Dec 2026, of ChatGPT's brief: "Target is to increase film like realism"):
// race control and the garage row made in Blender with real depth (doors in reveals, recessed glazing behind mullions, a
// deep roof fascia, the balcony on brackets, roller doors' slats) and their contact shade baked (tools/fin/blender/
// build.py -> public/data/hml/bake/). On by default (`?finBake=0` the boxes); the footprints, heights
// and collisions are the boxes' own (the same outlines, frames and feet). On any failure the boxes are built instead.
// (on by default since 22 Dec 2026, Martin: "should i see the changes now under regular fin=1?"; `?finBake=0` the boxes)
export const FIN_BAKE = !(typeof location !== 'undefined' && /[?&]finBake=0\b/.test(location.search));
const BAKE_URL = `${DATA}bake/`;

// one baked building: its triangles (tools/fin/blender/build.py `export`) and its shade picture; null if either fails
// (a phone takes the shapes alone: the shade's pictures are 1.3 megapixels, some 7 MB on the card with their mipmaps)
// (asked for together before the first is built, `askBaked`: one after another each waited for its own trip, and the
// grandstand, the last, stood some 20 s after the rest on a slow machine)
const asked = new Map();
function ask(name, phone) {
  let got = asked.get(name);
  if (got) return got;
  asked.set(name, (got = {}));
  Promise.all([
    fetch(`${BAKE_URL}${name}.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)),
    phone ? null : new THREE.TextureLoader().loadAsync(`${BAKE_URL}${name}-ao.png`),
  ]).then(([buf, tex]) => { got.buf = buf; got.tex = tex; }, () => { got.buf = null; });
  return got;
}
export function askBaked(phone) {
  if (!FIN_BAKE) return;
  askWallLamps();
  for (const name of [...(phone ? [] : ['rail', 'wallblock', 'tyres', 'fencepost', 'lamppost', 'marshal']), 'railcrash', 'railcrashl', 'racecontrol', 'garages', 'hall', 'south', 'southhi', 'standbay']) ask(name, phone);
}
export function* bakedBuilding(name, phone) {
  const got = ask(name, phone);
  asked.delete(name);
  const t0 = performance.now();
  while (got.buf === undefined && performance.now() - t0 < 120000) yield 'wait';
  if (!got.buf) return null;
  const dv = new DataView(got.buf), pieces = [];
  let o = 4;
  for (let p = 0, np = dv.getUint32(0, true); p < np; p++) {
    const n = dv.getUint32(o, true); o += 4;
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), uv = new Float32Array(n * 2);
    for (let i = 0; i < n; i++, o += 20) {
      for (let k = 0; k < 3; k++) {
        pos[i * 3 + k] = dv.getInt16(o + k * 2, true) / 200;
        nor[i * 3 + k] = dv.getInt8(o + 8 + k) / 127;
        col[i * 3 + k] = dv.getUint8(o + 12 + k) / 255;
      }
      uv[i * 2] = dv.getUint16(o + 16, true) / 65535; uv[i * 2 + 1] = dv.getUint16(o + 18, true) / 65535;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setAttribute('uv1', new THREE.BufferAttribute(uv, 2));
    pieces.push(g);
    if (jobs.late()) yield;
  }
  const tex = got.tex;
  if (tex) { tex.channel = 1; tex.flipY = true; tex.colorSpace = THREE.NoColorSpace; }
  return { pieces, tex };
}

// a frame along a line: u metres along a -> b, v across (+v to the right of the way a -> b seen from above, z south)
function frame(a, b) {
  const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz), ux = dx / len, uz = dz / len;
  return { len, yaw: Math.atan2(-uz, ux), at: (u, v) => [a[0] + ux * u - uz * v, a[1] + uz * u + ux * v] };
}

// the outlines (frame metres; x = E - 360365, z = 6765950 - N): [a, b, depth], the face a -> b the one to the track or
// the paddock, the building lying on its -v side (to the left of the way a -> b seen from above)
export const TOWER = [[20.1, 10.3], [9.7, -6.0], 5.3];                    // race control by the main straight (FID 8334), faces east
export const HALL = [[159.0, 140.2], [177.8, 170.2], 15.2];               // the green-roofed hall (FID 8387), a long side to the west
export const GARAGES = [[19.4, 69.9], [26.3, 135.2], 5.6];                // the long narrow paddock structure (FID 8466), doors east
const SOUTH = [[99.5, 228.3], [69.6, 217.9], 10.0];                // the south-end building's lower part (FID 8465), glazed north
const SOUTH_HI = [[90.9, 236.0], [71.5, 229.2], 11.6];             // and its two-storey block, 5.5 to 6 m
// the grandstand, front edge along the straight, 12 m deep. It stood 75 m long, from (85.4, 70.4) to (125.8, 133.3): both its ends stood on the
// rallycross's first gravel (src/race/ahvrx.json), so it is the 35 m that lie clear between that and the straight
export const STAND = [[100.5, 93.9], [119.5, 123.5], 12.1];

// what stops a car: each building's box (no height of its own: src/world/data.js addSolids)
export function paddockSolids() {
  const out = [];
  const add = ([a, b, d], side = 1, extra = 0) => {
    const f = frame(a, b), c = f.at(f.len / 2, side * d / 2);
    out.push({ x: c[0], z: c[1], yaw: f.yaw, hx: f.len / 2 + extra, hz: d / 2 + extra });
  };
  add(TOWER, -1); add(HALL, -1); add(GARAGES, -1); add(SOUTH, -1); add(SOUTH_HI, -1); add(STAND, -1);
  add([BOARDS[0], BOARDS[1], 0.4], -1);
  return out;
}

const C = {
  wall: 0xe6e3df, wallGrey: 0xc9c7c6, base: 0x8d8c90, glass: 0x2b3440, door: 0x6f7a86, doorDark: 0x4d5560,
  roof: 0x77787c, roofLight: 0xd4d4d2, green: 0x5f8c63, greenDark: 0x4c7350, teal: 0x3e9aa6, tealLight: 0x7cc3c9,
  blue: 0x4f78b8, white: 0xeef0f2, steel: 0x9aa0a8, steelDark: 0x55595f, seatBlue: 0x6b8fc8, seatRed: 0xb86a6a,
  alu: 0xbfc4c9, concrete: 0xb5b2b0, dark: 0x43484e, darkBase: 0x35393f, sheet: 0x9fa4a8, roofPale: 0x93aa92, roofLine: 0x7f977f,
};

// a gable roof over w x len, rise h: a prism along local x, ridge at local z 0
function gable(len, w, h, eave = 0.4) {
  const L = len / 2 + eave, W = w / 2 + eave, p = [];
  const tri = (a, b, c) => p.push(...a, ...b, ...c);
  const A = [-L, 0, -W], B = [L, 0, -W], Cc = [L, h, 0], D = [-L, h, 0], E = [-L, 0, W], F = [L, 0, W];
  tri(A, D, Cc); tri(A, Cc, B);         // one slope
  tri(E, F, Cc); tri(E, Cc, D);         // the other
  tri(A, E, D); tri(B, Cc, F);          // the gable ends (under the eaves: hidden by the walls' own gables)
  tri(A, B, F); tri(A, F, E);           // the soffit
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

// their glass in the bake (0x232b35 in linear light), and the lamps on their walls, where tools/fin/blender/build.py leaves room for them: on every other pier
// between the garage doors, over the hall's wide doors and its long side, by race control's doors, under the canopy and on the south block's back
const GLASS = [4, 6, 9], PANE = [20, 30, 43];
function lampsOf(name, f, y, out) {
  const L = f.len, put = (kind, u, v, h, turn) => { const c = f.at(u, v); out.push([kind, c[0], y + h, c[1], f.yaw + turn]); };
  if (name === 'garages') for (let u = 2.4 + 2.175; u < L - 1; u += 8.7) put('cage', u, -GARAGES[2], 1.92, Math.PI);
  else if (name === 'racecontrol') for (let u = 3.05; u < L - 1; u += 4.5) put('cage', u, 0, 2.05, 0);
  else if (name === 'hall') { for (const [u, t] of [[-0.02, -Math.PI / 2], [L + 0.02, Math.PI / 2]]) put('goose', u, -HALL[2] / 2, 3.95, t); for (let u = 6.5; u < L - 3; u += 10) put('goose', u, 0.02, 3.0, 0); put('cage', L - 3.1, -HALL[2] - 0.02, 2.0, Math.PI); }
  else if (name === 'southhi') for (let u = 3.0; u < L - 1; u += 5) put('cage', u, -SOUTH_HI[2], 2.0, Math.PI);
}

export function* buildPaddock(world, group, { shadows = true, phone = false } = {}) {
  const wall = new Parts(), metal = new Parts();
  const ground = (pts) => Math.min(...pts.map((q) => world.heightAt(q[0], q[1])));
  // a box in a frame: centred at (u, v), its foot at y, w along, d across, h up
  const boxIn = (p, f, u, v, y, w, d, h, hex) => { const c = f.at(u, v); p.box(w, h, d, hex, c[0], y + h / 2, c[1], f.yaw); };
  const footOf = ([a, b, d], side = -1) => { const f = frame(a, b); return [f, ground([a, b, f.at(0, side * d), f.at(f.len, side * d), f.at(f.len / 2, side * d / 2)])]; };

  // the baked buildings (stage one of the film-like pass), placed in the same frames as the boxes they stand for
  const baked = {}, lamps = [];
  if (FIN_BAKE) {
    // (the south block stands on the lower of its own foot and the one-storey part's, as its boxes did)
    const southY = footOf(SOUTH)[1];
    // (a piece with no picture of its own shade, on a phone all of them, is of one material a kind, not one a building)
    const plain = {}, matOf = (kind, tex) => (tex ? grainy(new THREE.MeshLambertMaterial({ vertexColors: true, aoMap: tex, aoMapIntensity: 1 }), kind) : plain[kind] ||= grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), kind));
    const stand = frame(STAND[0], STAND[1]), bays = Math.round(stand.len / 3), bw = stand.len / bays;
    for (const [name, outline] of [['racecontrol', TOWER], ['garages', GARAGES], ['hall', HALL], ['south', SOUTH], ['southhi', SOUTH_HI], ['standbay', STAND]]) {
      const b = yield* bakedBuilding(name, phone);
      if (!b) continue;
      const piece = new THREE.Group();
      piece.name = `ahvenisto baked ${name}`;
      // where each copy stands: one for a building, one a bay of the grandstand, each bay on its own ground
      const places = [];
      if (name === 'standbay') {
        for (let k = 0; k < bays; k++) { const c = stand.at(k * bw, 0); places.push([c[0], world.heightAt(...stand.at((k + 0.5) * bw, -0.5)), c[1], stand.yaw]); }
      } else {
        const [f, y] = footOf(outline), c = f.at(0, 0);
        places.push([c[0], name === 'southhi' ? Math.min(y, southY) : y, c[1], f.yaw]);
      }
      // (the glass, a dark blue among the metal's colours, drawn as windows with rooms behind them: src/world/landrooms.js)
      const glass = ROOMS && name !== 'standbay' ? takeGlass(b.pieces[1], GLASS, PANE) : null;
      if (glass) {
        yield* roomSteps(glass, `ahvenisto ${name}`, name === 'south', name === 'south' ? 6 : 12);            // (a café; half of race control's rooms lit)
        const m = new THREE.Mesh(glass, bakeMat('glass')), [x, y, z, yaw] = places[0];
        m.position.set(x, y, z); m.rotation.y = yaw; m.name = `ahvenisto baked ${name} windows`; m.updateMatrix(); m.matrixAutoUpdate = false; m.userData.ahead = true;
        placeRooms(glass, x, y, z, yaw);
        piece.add(m);
        lampsOf(name, frame(outline[0], outline[1]), y, lamps);          // (y: the place's own, as the piece stands)
      }
      const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
      b.pieces.forEach((g, i) => {
        // (pieces: the walls, the metal, and what is too fine for the shade's picture: slats, seams)
        const kind = i === 0 ? 'concrete' : 'metal';
        metreUV(g, kind);
        g.computeBoundingSphere();
        const mat = matOf(kind, i < 2 ? b.tex : null);
        let m;
        if (places.length === 1) {
          m = new THREE.Mesh(g, mat);
          const [x, y, z, yaw] = places[0];
          m.position.set(x, y, z); m.rotation.y = yaw;
        } else {
          m = new THREE.InstancedMesh(g, mat, places.length);
          places.forEach(([x, y, z, yaw], k) => m.setMatrixAt(k, mtx.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, yaw), one)));
          m.computeBoundingSphere();
        }
        m.name = `ahvenisto baked ${name} ${kind}`; m.castShadow = shadows; m.receiveShadow = true;
        m.updateMatrix(); m.matrixAutoUpdate = false; m.userData.ahead = true;       // (its buffers to the card before it is let in)
        piece.add(m);
      });
      piece.updateMatrixWorld(true);
      group.add(piece);
      baked[name] = true;
      yield;
    }
    yield* wallLamps(group, lamps, { phone, name: 'ahvenisto lamps' });
  }

  // ---- race control by the start line: a concrete ground floor, a glazed upper floor over the pit wall, a flat roof
  if (!baked.racecontrol) {
    const [f, y] = footOf(TOWER), L = f.len, D = TOWER[2];
    boxIn(wall, f, L / 2, -D / 2, y - 0.5, L, D, 3.4, C.dark);
    boxIn(wall, f, L / 2, -D / 2, y + 2.9, L, D, 0.25, C.darkBase);                        // the floor's edge
    boxIn(wall, f, L / 2, -D / 2, y + 3.15, L - 0.4, D - 0.4, 2.5, C.dark);
    boxIn(metal, f, L / 2, -0.17, y + 3.45, L - 0.8, 0.08, 1.9, C.glass);               // the glass over the track
    boxIn(metal, f, L / 2, -D + 0.17, y + 3.6, L - 2, 0.08, 1.2, C.glass);
    for (const u of [0.17, L - 0.17]) boxIn(metal, f, u, -D / 2, y + 3.6, 0.08, D - 2, 1.2, C.glass);
    boxIn(wall, f, L / 2, -D / 2, y + 5.65, L + 0.8, D + 0.8, 0.35, C.darkBase);            // the roof slab
    boxIn(metal, f, L / 2, 0.55, y + 2.95, L, 1.1, 0.12, C.steel);                       // a balcony over the pit wall
    for (let u = 0.6; u < L; u += 1.6) boxIn(metal, f, u, 1.05, y + 3.07, 0.05, 0.05, 1.0, C.steelDark);
    boxIn(metal, f, L / 2, 1.05, y + 4.05, L, 0.06, 0.06, C.steel);
    for (let u = 2; u < L - 1; u += 4.5) boxIn(metal, f, u, -0.03, y - 0.4, 1.0, 0.06, 2.1, C.door);
  }
  yield;

  // ---- the green-roofed hall: grey sheet metal walls, a pale green standing-seam roof
  if (!baked.hall) {
    const [f, y] = footOf(HALL), L = f.len, D = HALL[2], eave = 4.1, rise = 1.1;
    boxIn(wall, f, L / 2, -D / 2, y - 0.6, L, D, eave + 0.6, C.sheet);
    for (const v of [-0.03, -D + 0.03]) boxIn(wall, f, L / 2, v, y - 0.6, L, 0.06, 1.0, C.base);
    // the gables' triangles as stepped boxes (seen low from the track)
    for (const u of [0.03, L - 0.03]) for (let k = 0; k < 4; k++) boxIn(wall, f, u, -D / 2, y + eave + k * rise / 4, 0.06, D * (1 - k / 4), rise / 4, C.sheet);
    // wide doors in the gable ends, a door and windows along the far side
    for (const u of [-0.04, L + 0.04]) boxIn(wall, f, u, -D / 2, y, 0.06, 5, 3.6, C.door);
    for (let u = 4; u < L - 3; u += 5) boxIn(metal, f, u, -D - 0.04, y + 1.6, 2.2, 0.06, 1.1, C.glass);
    const g = gable(L, D, rise, 0.45), c = f.at(L / 2, -D / 2);
    metal.add(g, C.roofPale, c[0], y + eave, c[1], f.yaw);
    g.dispose();
    for (let u = 0.4; u < L; u += 0.6) { const q = f.at(u, -D / 2); metal.box(0.04, 0.05, D + 0.9, C.roofLine, q[0], y + eave + rise + 0.01, q[1], f.yaw); }
  }
  yield;

  // ---- the long narrow paddock structure: a row of pit garages, roller doors to the paddock (east)
  if (!baked.garages) {
    const [f, y] = footOf(GARAGES), L = f.len, D = GARAGES[2], H = 2.55;
    boxIn(wall, f, L / 2, -D / 2, y - 0.4, L, D, H + 0.4, C.wall);
    boxIn(wall, f, L / 2, -D / 2, y + H, L + 0.5, D + 0.6, 0.18, C.roofLight);
    for (const v of [-0.03, -D + 0.03]) boxIn(wall, f, L / 2, v, y - 0.4, L, 0.06, 0.65, C.base);
    let k = 0;
    for (let u = 2.4; u < L - 2; u += 4.35, k++) {
      boxIn(metal, f, u, -D - 0.04, y, 3.2, 0.06, 2.15, k % 2 ? C.door : C.doorDark);
      boxIn(metal, f, u, -D - 0.07, y + 2.2, 3.4, 0.05, 0.14, C.blue);
    }
    for (let u = 6; u < L - 4; u += 9) boxIn(metal, f, u, 0.04, y + 1.2, 1.6, 0.06, 0.8, C.glass);
  }
  yield;

  // ---- the south-end building: a one-storey part to the paddock and a two-storey block, dark roofs
  if (!baked.south || !baked.southhi) {
    const [f, y] = footOf(SOUTH), L = f.len, D = SOUTH[2];
    boxIn(wall, f, L / 2, -D / 2, y - 0.6, L, D, 4.3, C.wall);
    boxIn(wall, f, L / 2, -D / 2, y + 3.7, L + 0.4, D + 0.4, 0.2, C.roof);
    for (let u = 1.6; u < L - 1; u += 2.6) boxIn(metal, f, u, 0.04, y + 0.9, 1.9, 0.06, 1.9, C.glass);      // glazed to the paddock
    boxIn(metal, f, L / 2, 1.4, y + 2.95, L - 2, 2.8, 0.12, C.steel);                                     // the canopy
    for (let u = 1.5; u < L; u += 4.5) boxIn(metal, f, u, 2.6, y, 0.12, 0.12, 2.95, C.steelDark);
    const [g, yh] = footOf(SOUTH_HI), Lh = g.len, Dh = SOUTH_HI[2], y2 = Math.min(y, yh);
    boxIn(wall, g, Lh / 2, -Dh / 2, y2 - 0.6, Lh, Dh, 6.4, C.wallGrey);
    boxIn(wall, g, Lh / 2, -Dh / 2, y2 + 5.8, Lh + 0.4, Dh + 0.4, 0.25, C.roof);
    for (const [v, n] of [[-Dh - 0.04, 1], [0.04, 1]]) for (let u = 1.4; u < Lh - 1; u += 2.2) boxIn(metal, g, u, v, y2 + 3.5, 1.5 * n, 0.06, 1.3, C.glass);
    for (let u = 2; u < Lh - 1; u += 5) boxIn(metal, g, u, -Dh - 0.04, y2, 1.2, 0.06, 2.2, C.door);
  }
  yield;

  // ---- the grandstand east of the main straight: ten rows of benches on a steel frame, a walkway and rail at the back
  if (!baked.standbay) {
    const f = frame(STAND[0], STAND[1]), L = f.len, D = STAND[2], ROWS = 10, TREAD = 0.9, RISE = 0.42, FRONT = 0.7;
    const bays = Math.round(L / 3), bw = L / bays;
    for (let b = 0; b < bays; b++) {
      const u = (b + 0.5) * bw, y = world.heightAt(...f.at(u, -0.5));
      boxIn(wall, f, u, -0.15, y - 0.3, bw, 0.3, FRONT + 0.3 + 0.25, C.white);                          // the front wall
      boxIn(wall, f, u, -0.32, y + FRONT - 0.05, bw, 0.04, 0.3, C.blue);
      for (let r = 0; r < ROWS; r++) {
        const v = -(0.6 + r * TREAD + TREAD / 2), top = y + FRONT + r * RISE;
        boxIn(metal, f, u, v, top, bw - 0.02, TREAD, 0.08, C.alu);                                         // the tread
        boxIn(metal, f, u, v - TREAD / 2 + 0.02, top, bw - 0.02, 0.04, RISE, C.steel);                     // the riser behind it
        boxIn(metal, f, u, v - 0.12, top + 0.08, bw - 0.12, 0.38, 0.36, (b + r) % 7 ? C.seatBlue : C.white); // the bench
      }
      const back = -(0.6 + ROWS * TREAD), topB = y + FRONT + ROWS * RISE;
      boxIn(metal, f, u, (back - D) / 2, topB, bw - 0.02, D + back, 0.1, C.alu);                           // the walkway
      boxIn(metal, f, u, -D + 0.05, topB + 0.6, bw, 0.05, 0.05, C.steel);
      boxIn(metal, f, u, -D + 0.05, topB + 1.1, bw, 0.06, 0.06, C.steel);
      // the frame under it: legs at each bay's end, at the front, the middle, the back of the rows and the walkway's back
      for (const v of [-0.6, -0.6 - ROWS * TREAD / 2, back, -D + 0.1]) {
        const top = v === -0.6 ? y + FRONT : v === back || v < back ? topB : y + FRONT + ROWS * RISE / 2;
        const yy = Math.min(world.heightAt(...f.at(b * bw, v)), top - 0.3);
        boxIn(metal, f, b * bw + 0.06, v, yy - 0.3, 0.1, 0.1, top - yy + 0.3, C.steelDark);
      }
      boxIn(metal, f, u, -D + 0.1, topB - 1.6, bw, 0.08, 0.08, C.steelDark);                               // a brace
      for (let x = 0; x < 2; x++) boxIn(metal, f, b * bw + 0.06 + x * bw * 0.5, -D + 0.05, topB + 0.1, 0.05, 0.05, 1.05, C.steel);
      if (jobs.late()) yield;
    }
    // the open ends: two more posts under the rows at each end
    for (const u0 of [0.06, L - 0.06]) {
      const y = world.heightAt(...f.at(u0, -0.5));
      for (const v of [-0.6 - ROWS * TREAD / 4, -0.6 - ROWS * TREAD * 0.75]) { const top = y + FRONT + RISE * ROWS * (-v - 0.6) / (ROWS * TREAD); boxIn(metal, f, u0, v, y - 0.3, 0.1, 0.1, top - y + 0.3, C.steelDark); }
    }
  }
  yield;

  // ---- west of the paddock loop: a white board wall holding the bank (the 2026 scan: its top 2.7 m over the flat terrace
  // before it, the ground behind it at that height) and red and grey bleachers before it
  {
    const f = frame(BOARDS[0], BOARDS[1]), L = f.len;
    for (let u = 0; u < L; u += 4) {
      const w = Math.min(4, L - u), y = world.heightAt(...f.at(u + w / 2, 0.5));
      boxIn(wall, f, u + w / 2, 0, y - 0.3, w - 0.05, 0.25, 3, C.white);
      if (u > 56) boxIn(wall, f, u + w / 2, 0.14, y + 1.5, w - 0.2, 0.02, 0.7, (Math.floor(u / 4) % 3) ? C.blue : C.tealLight);
      boxIn(metal, f, u, -0.2, y - 0.3, 0.12, 0.12, 3.1, C.steelDark);
    }
    // the bleachers from 6 to 55 m along (the photo's red and grey blocks), facing east to the loop, high at the boards
    const U0 = 6.3, U1 = 54.6, seg = (U1 - U0) / 7;
    for (let s = 0; s < 7; s++) {
      const u = U0 + (s + 0.5) * seg, y = world.heightAt(...f.at(u, 1.8)), seat = s % 2 ? C.seatRed : C.alu;
      for (let r = 0; r < 5; r++) {
        boxIn(metal, f, u, 3.2 - r * 0.6, y + 0.3 + r * 0.33, seg - 0.4, 0.6, 0.06, C.alu);
        boxIn(metal, f, u, 3.1 - r * 0.6, y + 0.36 + r * 0.33, seg - 0.6, 0.3, 0.3, seat);
      }
      for (const v of [0.6, 3.4]) for (const du of [-seg / 2 + 0.3, seg / 2 - 0.3]) boxIn(metal, f, u + du, v, y - 0.2, 0.08, 0.08, (v < 1 ? 1.9 : 0.5) + 0.2, C.steelDark);
    }
  }
  yield;

  const finish = (p, kind, name) => {
    const mat = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), kind);
    const m = p.mesh(mat);
    if (!m) return;
    metreUV(m.geometry, kind);
    m.geometry.computeBoundingSphere();
    cardOnly(m.geometry);
    m.name = name; m.matrixAutoUpdate = false; m.castShadow = shadows; m.receiveShadow = true;
    group.add(m);
  };
  finish(wall, 'concrete', 'ahvenisto buildings');
  finish(metal, 'metal', 'ahvenisto stands and metal');
}
