// Pärnu, Papiniidu tn and Riia mnt south-east of the Kaubamajakas junction, batch 3 (Martin, 8 Dec 2026, kaardista "some
// facades on riia (all the stores and malls and buildings), papiniidu (mai kino etc)"), from his Street View shots (Sept
// and Oct 2025, Aug 2024 and 2026) and the Land Board's oblique air photos (measured, never pasted):
//   - where Mai kino stood: the new Papiniidu 50 (OpenStreetMap's outline and heights: three storeys of shops, 12 m, and the
//     eight-storey block of flats beside it, 28 m), white panels, the shops' glass, the long window band upstairs, the
//     tall blank sign panel on the corner, the flats' stacked balconies with their brown fronts; built as finished, with
//     no building site fences (his shots are of August 2024);
//   - Mai Selver: light grey ribbed panels, the red and white striped awning along its car park front, the yellow wall
//     with its round decals, the red entrance frame and SELVER in red (the brand red stays strong), Apotheka's sign;
//   - on Riia mnt past the junction: the new black standing-seam shop with its red band at the Metsa corner, the Kamina
//     keskus ruin (red brick, broken render, its sign) and the long two-storey board house.
// Walls are painted through skinHouses (10 px a metre); Papiniidu 50's two seen faces in one small picture; the rest
// plain coloured shapes in one mesh, when the car comes within 420 m. No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses, paintTexture } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { keepColour } from '../pastel.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 521, base: 557, base: 567, base: 586)
const GLASS = '#55657a';
const S_RED = '#d4232c';
keepColour(S_RED);                                   // (the Selver red stays red: src/world/pastel.js)

export function riiaPapWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 14) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '10_7', 5600, 3680, [
    e(586, 5841, 3835, 0x2b2d31, 0x26282b, 10),        // the black shop
    e(567, 5785, 3782, 0xa45a44, 0x5d5f62, 12),        // Kamina keskus
    e(557, 5771, 3767, 0x8a7560, 0x5a5c5e, 12),        // the long board house
    e(521, 5682, 3902, 0xc6c8ca, 0x8a8c8f, 50),        // Mai Selver
  ]);
}

// the map's sign boards these walls replace: the old car wash sign on the black shop's end
export function riiaPapSigns(world) {
  const prev = world.signSkip;
  world.signSkip = (x, z) => Math.hypot(x - 5836.05, z - 3830.5) < 3 || (prev ? prev(x, z) : false);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const street = (W) => W.nx > 0.5 && W.nz < -0.5;               // the south-west side's faces to Riia mnt (north-east)
function row(P, W, y0, y1, pitch, win, w = 1.0, edge = 0.9) {
  const len = W.len, m = n(len - 2 * edge, pitch);
  if (len < 2.4) return;
  for (let k = 0; k < m; k++) {
    const x = edge + ((k + 0.5) * (len - 2 * edge)) / m;
    if (W.topAt(x) < y1 + 0.35) continue;
    P.win(x - w / 2, y0, x + w / 2, y1, win);
  }
}

// the black shop: black standing-seam metal, a grey stone foot, its glass under the red band on the road side
function blackShop(P, W) {
  const len = W.len;
  P.r(0, P.y0, len, P.y1, '#2a2c30');
  for (let x = 0.2; x < len; x += 0.45) P.r(x, P.y0, x + 0.04, P.y1, '#393c41');
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.7, '#8e8c88');
  for (let x = 0.3; x < len; x += 1.2) P.r(x, 0.05, x + 0.02, 0.7, '#77756f');
  if (street(W) && len > 9) {
    P.r(0.8, 2.75, len - 0.8, 3.15, '#c8352f');
    P.r(1.0, 0.75, len - 1.0, 2.65, '#1c1e22');
    const m = n(len - 2, 1.6);
    for (let k = 0; k < m; k++) { const a = 1.0 + (k * (len - 2)) / m; P.grad(a + 0.08, 0.82, a + (len - 2) / m - 0.08, 2.58, '#7e93a3', '#475866'); }
  } else if (len > 6 && W.nx < 0) P.r(len / 2 - 0.6, 0, len / 2 + 0.6, 2.2, '#1c1e22');     // a door on the end
}

// Kamina keskus: red brick gone ragged, the render left in patches up top, dark empty windows, its sign
function kamina(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.brick(0, P.y0, len, P.y1, [164, 84, 62], 567);
  P.weather(0, P.y0, len, P.y1, 0.5, 567);
  if (W.foot > 1.6) return;
  // what is left of the render: pale patches with broken edges
  for (let x = 1.2, k = 0; x < len - 2; x += 7.3, k++) {          // (few and close to the brick: big pale ones read as holes)
    const a = x + (k % 2) * 0.9, b = Math.min(len - 0.6, a + 1.1 + (k % 3) * 0.4), y = top - 0.9 - (k % 2) * 0.3;
    P.poly([[a, y], [b, y + 0.2], [b - 0.15, top - 0.25], [a + 0.25, top - 0.3]], '#b48f7f');
  }
  P.r(0, P.y0, len, 0.45, '#6f5a50');
  const win = { frame: '#3a3330', glass: '#26282b', bars: 1, sill: 0.05, fw: 0.08 };
  row(P, W, 0.9, 2.4, 2.8, win, 1.1);
  if (top > 5) row(P, W, 3.6, 4.9, 2.8, win, 1.0);
  if (street(W) && len > 10) {
    P.r(len * 0.62 - 1.9, 1.3, len * 0.62 + 1.9, 3.5, '#efe6d6');
    P.r(len * 0.62 - 1.75, 1.45, len * 0.62 + 1.75, 3.35, '#e9dfcd');
    P.text('KAMINA', len * 0.62, 3.0, 0.5, '#b8433a', '700 %px Georgia, serif');
    P.text('KESKUS', len * 0.62, 2.4, 0.5, '#b8433a', '700 %px Georgia, serif');
    P.text('KAMINAD · PLIIDID · AHJUD', len * 0.62, 1.8, 0.16, '#6f5a50', '700 %px Arial, sans-serif');
  }
}

// the long board house: brown boards gone grey, white windows on two floors, the gable's window
function boardHouse(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, [128, 110, 92], 0.17);
  P.weather(0, P.y0, len, P.y1, 0.5, 557);
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.5, '#76706a');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.5, x + 0.1, top, '#6c5a4a');
  const win = { frame: '#f0ede6', glass: GLASS, T: true, sill: 0.06, surround: 0.1, sc: '#e6e1d6' };
  row(P, W, 0.9, 2.3, 2.1, win, 0.9);
  if (top > 4.6) row(P, W, 3.4, 4.6, 2.1, win, 0.9);
  if (street(W) && len > 10) P.door(len * 0.4, len * 0.4 + 1.0, 2.1, '#5a4a3c', { frame: '#e6e1d6', panels: 3, light: 0.3 });
}

// Mai Selver: light grey ribbed panels; on the car park front the striped awning, the yellow wall, the red entrance and SELVER
const SEL_YEL = '#e8c63a';
function selver(P, W) {
  const len = W.len, top = Math.min(P.y1, W.peak);
  P.r(0, P.y0, len, P.y1, '#c8cacc');
  for (let x = 0.3; x < len; x += 0.5) P.r(x, P.y0, x + 0.04, P.y1, '#b6b9bc');
  if (W.foot > 1.6) return;
  P.r(0, P.y0, len, 0.35, '#8d9096');
  const front = W.nx < -0.5 && W.nz < -0.5;
  if (!front || len < 12) {
    if (len > 20) for (let x = 3; x < len - 3; x += 6) P.r(x, 2.2, x + 2.4, 2.9, '#4b5864');
    return;
  }
  const a = 1.5, b = len - 1.2;
  // the shop floor: glass on the left, the yellow wall on the right, the entrance in its red frame near the right end
  const y1 = Math.min(top - 0.6, 2.9);
  P.r(a, 0.3, b, y1, '#3b4046');
  P.grad(a + 0.1, 0.4, len * 0.45, y1 - 0.1, '#8ea2b2', '#4d606e');
  for (let x = a + 0.1; x < len * 0.45; x += 1.8) P.r(x, 0.4, x + 0.07, y1 - 0.1, '#3b4046');
  P.r(len * 0.45, 0.3, len * 0.84, y1, SEL_YEL);
  for (let x = len * 0.5, k = 0; x < len * 0.8; x += 2.6, k++) { P.arc(x, 1.6, 0.42, '#ffffff'); P.arc(x, 1.6, 0.32, ['#3d8f55', '#c8352f', '#2c6db5'][k % 3]); }
  P.r(len * 0.84, 0, len * 0.96, y1 + 0.4, S_RED);
  P.grad(len * 0.84 + 0.25, 0.05, len * 0.96 - 0.25, y1 - 0.1, '#8ea2b2', '#4d606e');
  // the awning: red and white stripes along the front, its red edge
  const ya = y1 + 0.05, yb = y1 + 0.55;
  for (let x = a, k = 0; x < len * 0.84; x += 0.4, k++) P.r(x, ya, Math.min(len * 0.84, x + 0.4), yb, k % 2 ? '#f2f0ec' : S_RED);
  P.r(a, ya - 0.08, len * 0.84, ya, S_RED);
  // the signs up top
  // SELVER on the fascia over the awning (a low wall has only that band), the small signs when there is room
  const room = top - yb - 0.1;
  if (room > 0.5) P.text('SELVER', len * 0.72, yb + 0.05 + room / 2, Math.min(1.25, room * 0.85), S_RED, '900 %px Arial Black, Arial, sans-serif');
  if (top > 4.2) {
    P.r(len * 0.55, top - 1.35, len * 0.63, top - 0.75, '#2f3a4a'); P.text('ONOFF', len * 0.59, top - 1.05, 0.34, '#ffffff', '900 %px Arial, sans-serif');
    P.r(len * 0.12, top - 1.3, len * 0.26, top - 0.75, '#f4f2ee'); P.text('Apotheka', len * 0.19, top - 1.03, 0.32, '#c8352f', '700 %px Arial, sans-serif');
  }
}

// ------------------------------------------------------------------------------------------------ Papiniidu 50
// OpenStreetMap's outlines (way 1520732232, 12 m; way 1521074863, 28 m), the shops' notch on the north-east left out
const P50 = [[5548.4, 3962.6], [5586.2, 3923.7], [5628.6, 3964.9], [5590.4, 4004.3]], P50_H = 12;
const FLATS = [[5538.4, 3978.5], [5525.0, 3992.5], [5551.6, 4018.2], [5565.1, 4004.3]], FLATS_H = 28;
const len2 = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
// the shops' two seen faces in one picture: the Papiniidu front (north-west), then the Mai tn end (south-west)
function p50Faces(P) {
  const L1 = len2(P50[0], P50[1]), L2 = len2(P50[3], P50[0]), b = L1 + 1, H = P50_H;
  const panels = (x0, x1) => {
    P.r(x0, P.y0, x1, H, '#e9eae8');
    for (let x = x0; x < x1; x += 1.5) P.r(x, 4.6, x + 0.03, H - 0.4, '#d3d5d6');
    for (let y = 5.8; y < H - 0.4; y += 1.2) P.r(x0, y, x1, y + 0.03, '#d7d9da');
    P.r(x0, H - 0.4, x1, H, '#8d9196');
    P.r(x0, P.y0, x1, 0.3, '#7d8186');
  };
  panels(0, L1); panels(b, b + L2);
  // the Papiniidu front: the tall blank panel on the left corner, the shops' glass under a grey canopy, the window band
  P.r(0.4, 4.6, 11.5, H - 0.6, '#f4f4f2');
  P.r(11.8, 0.3, L1 - 0.6, 4.1, '#3b4046');
  P.grad(11.95, 0.4, L1 - 0.75, 4.0, '#8ea2b2', '#4d606e');
  for (let x = 11.95; x < L1 - 0.75; x += 2.0) P.r(x, 0.4, x + 0.08, 4.0, '#3b4046');
  P.r(0.4, 0.3, 11.5, 4.1, '#d0d2d3');
  P.r(4.5, 0.3, 7.5, 3.0, '#3b4046'); P.grad(4.65, 0.4, 7.35, 2.9, '#8ea2b2', '#4d606e');
  P.r(11.8, 4.1, L1 - 0.4, 4.5, '#6c7076');
  P.r(13.5, 6.4, L1 - 2.0, 8.6, '#3b4046');
  P.grad(13.6, 6.5, L1 - 2.1, 8.5, '#8296a6', '#4e5f6c');
  for (let x = 13.6; x < L1 - 2.1; x += 1.4) P.r(x, 6.5, x + 0.06, 8.5, '#3b4046');
  // the Mai tn end: the glass corner and a few windows upstairs
  P.r(b + L2 - 9, 0.3, b + L2 - 0.6, 4.1, '#3b4046'); P.grad(b + L2 - 8.85, 0.4, b + L2 - 0.75, 4.0, '#8ea2b2', '#4d606e');
  for (let x = b + 3; x < b + L2 - 10; x += 4.2) P.r(x, 6.6, x + 2.6, 8.4, '#4b5864');
}

function* papParts(world, group, shadows) {
  const K = shapes(), H = P50_H;
  const gs = P50.map(([x, z]) => world.heightAt(x, z)), g = Math.max(...gs), g0 = Math.min(...gs);
  for (let k = 0; k < 4; k++) K.wall(P50[k], P50[(k + 1) % 4], g0 - 1.0, g + H, 0xe4e5e3, k % 2 ? 0.9 : 1);
  K.quad(...P50.map(([x, z]) => [x, g + H, z]), 0xb9bbbd);
  // the flats: white, a dark window band a floor, the stacked balconies on the Papiniidu end and the long south-west side
  const fg = Math.max(...FLATS.map(([x, z]) => world.heightAt(x, z))), fg0 = Math.min(...FLATS.map(([x, z]) => world.heightAt(x, z)));
  for (let k = 0; k < 4; k++) K.wall(FLATS[k], FLATS[(k + 1) % 4], fg0 - 1.0, fg + FLATS_H, 0xeeeeec, k % 2 ? 0.9 : 1);
  K.quad(...FLATS.map(([x, z]) => [x, fg + FLATS_H, z]), 0xa9abad);
  yield;
  for (let k = 0; k < 4; k++) {
    const a = FLATS[k], b = FLATS[(k + 1) % 4], L = len2(a, b), ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
    const cx = (FLATS[0][0] + FLATS[2][0]) / 2, cz = (FLATS[0][1] + FLATS[2][1]) / 2;
    let nx = -uz, nz = ux;
    if ((a[0] - cx) * nx + (a[1] - cz) * nz < 0) { nx = -nx; nz = -nz; }
    const at = (s, o) => [a[0] + ux * s + nx * o, a[1] + uz * s + nz * o];
    const yaw = Math.atan2(-uz, ux), balc = k === 0 || k === 1;
    for (let f = 0; f < 8; f++) {
      const y = fg + 0.6 + f * 3.3;
      const m = n(L - 2, 3.2);
      for (let j = 0; j < m; j++) { const s = 1 + ((j + 0.5) * (L - 2)) / m; K.wall(at(s - 0.8, 0.03), at(s + 0.8, 0.03), y + 0.9, y + 2.5, 0x3e4650); }
      if (balc && f > 0) {
        const c = at(L / 2, 0.8), w = L - 1.2;
        K.box(c[0], c[1], y - 0.25, y, w, 1.6, yaw, 0xdcdcda);
        const r = at(L / 2, 1.58);
        K.box(r[0], r[1], y, y + 1.05, w, 0.06, yaw, f % 2 ? 0x6b4a36 : 0x5a3e2e);
      }
    }
    if (k % 2 === 0) yield;
  }
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 900; group.add(mesh); }
  const sol = (q, h) => {
    const cx = (q[0][0] + q[2][0]) / 2, cz = (q[0][1] + q[2][1]) / 2, L = len2(q[0], q[1]), D = len2(q[1], q[2]);
    const ux = (q[1][0] - q[0][0]) / L, uz = (q[1][1] - q[0][1]) / L;
    return { x: cx, z: cz, yaw: Math.atan2(-uz, ux), hx: L / 2, hz: D / 2 };
  };
  world.addSolids([sol(P50), sol(FLATS)]);
  yield 'frame';
  // the shops' two seen faces in one picture
  const L1 = len2(P50[0], P50[1]), L2 = len2(P50[3], P50[0]), T = L1 + 1 + L2, y0 = -0.6, tex = paintTexture(T, y0, H, 7, p50Faces);
  const pos = [], uv = [];
  const out = (a, b, o) => { const L = len2(a, b), nx = (b[1] - a[1]) / L, nz = -(b[0] - a[0]) / L; return [[a[0] + nx * o, a[1] + nz * o], [b[0] + nx * o, b[1] + nz * o]]; };
  const quad = ([a, b], u0, u1) => {
    pos.push(a[0], g + y0, a[1], b[0], g + y0, b[1], b[0], g + H, b[1], a[0], g + y0, a[1], b[0], g + H, b[1], a[0], g + H, a[1]);
    uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
  };
  quad(out(P50[0], P50[1], 0.06), 0, L1 / T);              // the Papiniidu front, its left end at the west corner
  quad(out(P50[3], P50[0], 0.06), (L1 + 1) / T, 1);        // the Mai tn end, from the south corner to the west corner
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  const face = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide }));
  face.matrixAutoUpdate = false;
  face.receiveShadow = shadows;
  group.add(face);
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
const SITES = [
  { name: 'riia south-east', ppm: 12, at: [5800, 3800], need: [[5841, 3835], [5771, 3767]], fronts: [
    F('riia black shop', '10_7', 586, 5841, 3835, 12, blackShop),
    F('kamina keskus', '10_7', 567, 5785, 3782, 13, kamina),
    F('riia board house', '10_7', 557, 5771, 3767, 12, boardHouse),
  ] },
  { name: 'mai selver', ppm: 10, at: [5640, 3930], need: [[5682, 3902], [5590, 3964]], build: papParts, fronts: [
    F('mai selver', '10_7', 521, 5682, 3902, 48, selver),
  ] },
];

export function createRiiaPap(scene, world, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    update(car) {
      if (!car) return;
      for (const [i, s] of SITES.entries()) {
        if (built[i] || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 420 || !world.ready(...s.at) || !s.need.every((q) => world.ready(...q))) continue;
        built[i] = true;
        const group = still(new THREE.Group());
        scene.add(group);
        if (s.fronts) skinHouses(world, group, s.fronts, { label: 'prn ' + s.name, shadows, ppm: s.ppm || 16, far: s.ppm || 16 });
        if (s.build) jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
