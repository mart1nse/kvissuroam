// Rapla, batch 3 (Martin, 12 Dec 2026, kaardista "create rapla city"): the north end of Tallinna mnt from the Uusküla
// roundabout to the centre, from his Street View shots (May 2023, July and September 2025) and the Land Board's
// oblique air photos (measured, never pasted):
//   - Prisma: dark grey panels, the name in tall white letters with its triangle on three sides, the white canopy
//     band, the green price-and-hours pylon at the car park's corner (Circle K beside it and Neste across the road
//     are the map's own brand kits);
//   - Magaziin (new, not in the map's blocks): the black box with its red and blue wedges at the door;
//   - Selver in the Rappeli centre: the long grey hall with coloured upright stripes, the red name, the centre's name
//     on the end to Tallinna mnt;
//   - the Hepa station: pink canopy fascia and pylon, the shop; the old steam traction engine on its concrete blocks
//     on the grass by Kagu tn (black boiler, tall chimney with its spark cage, flywheel, four red spoked wheels);
//   - Espak's yellow office and blue-grey hall, the Jazz car wash, the brown row with the country shop's green letters
//     (Tallinna mnt 3), the dark board front of the culture club beside it (5).
// Walls are painted a wall at a time through skinHouses (9 to 11 px a metre) when the car comes within 420 m. Window
// counts are fitted to each wall (guessed where no shot shows the wall). No street name anywhere.
import { addHouseColours } from '../streetkit.js';
import { F, H, n, row, shopWin, sheet, gate, looks, mesh, board, shapes, createSites, cyl, wheel, GLASS, DGLASS } from './kit.js';
import { hepaCanopy } from './jaama.js';

// (for tools/rpl/roadfronts.py, which leaves out the blocks hand-made places paint: base: 6108, base: 6093, base: 6334, base: 6174, base: 6237, base: 6405, base: 6322, base: 6466, base: 6236)
const PINK = '#e2457c', PGREY = '#4c4f55';

export function northWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '-3_3', -2720, 1120, [
    e(6108, -2700, 1395, 0x4c4f55, 0xa9acae, 34), e(6108, -2670, 1410, 0x4c4f55, 0xa9acae, 34), e(6108, -2660, 1380, 0x4c4f55, 0xa9acae, 24), e(6093, -2700, 1375, 0x4c4f55, 0xa9acae, 14),
    e(6237, -2550, 1455, 0xd9c98e, 0x6f7276, 26), e(6237, -2515, 1420, 0x7f8fa3, 0x6f7276, 30), e(6237, -2530, 1450, 0x7f8fa3, 0x6f7276, 24),
    e(6405, -2708, 1538, 0xd9cdb4, 0x8d9299, 18),
    e(6322, -2640, 1550, 0x7a5a48, 0x55585c, 30), e(6322, -2625, 1535, 0x7a5a48, 0x55585c, 22),
    e(6466, -2667, 1593, 0x4a3c34, 0x5c5e62, 20),
    e(6236, -2555, 1403, 0xe9edf0, 0x4c7fc4, 12),
  ]);
  addHouseColours(walls, '-4_3', -3360, 1120, [
    e(6174, -2840, 1510, 0x9a9da2, 0x55585c, 34), e(6174, -2800, 1530, 0x9a9da2, 0x55585c, 34), e(6174, -2765, 1555, 0x9a9da2, 0x55585c, 30), e(6174, -2820, 1545, 0x9a9da2, 0x55585c, 30),
    e(6334, -2727, 1392, 0x4c4f55, 0xa9acae, 10),
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const prismaName = (P, x, y, s, small = true) => {
  P.poly([[x - s * 2.6, y - s * 0.5], [x - s * 1.5, y - s * 0.5], [x - s * 2.05, y + s * 0.55]], '#e6337a'); P.poly([[x - s * 2.33, y - s * 0.5], [x - s * 1.77, y - s * 0.5], [x - s * 2.05, y + s * 0.05]], '#f7d23e');
  P.text('PRISMA', x + s * 0.55, y, s, '#f4f5f6', '700 %px Arial, sans-serif');
  if (small) P.text('SUPERMARKET', x + s * 0.55, y - s * 0.85, s * 0.32, '#f4f5f6', '700 %px Arial, sans-serif');
};
function prisma(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, PGREY);
  for (let x = 0; x < len; x += 1.2) P.r(x, P.y0, x + 0.03, P.y1, '#45484d');
  if (raised) { if (len > 30) prismaName(P, len * 0.5, (P.y0 + P.y1) / 2, Math.min(1.0, (P.y1 - P.y0) * 0.5), false); return; }
  P.r(0, P.y0, len, 0.4, '#3a3c40');
  const south = looks(W, -0.5, 0.87), east = looks(W, 0.87, 0.5), north = looks(W, 0.5, -0.87);
  if ((south || east) && len > 25) {
    prismaName(P, south ? len * 0.78 : len * 0.5, top - 2.0, 1.5);
    P.r(0, 3.3, len * (south ? 0.6 : 1), 3.75, '#eceeef');                    // the white canopy band over the doors and boards
    if (east) { P.r(len * 0.35, 0, len * 0.65, 3.2, '#2e3136'); P.grad(len * 0.37, 0.1, len * 0.63, 3.0, '#a9bccb', '#526476'); for (let k = 1; k < 5; k++) P.r(len * (0.37 + 0.052 * k) - 0.04, 0.1, len * (0.37 + 0.052 * k) + 0.04, 3.0, '#2e3136'); }
    else for (let x = 3, k = 0; x + 4.5 < len * 0.58; x += 6.5, k++) { P.r(x, 0.9, x + 4.5, 3.0, '#f4f5f6'); P.r(x + 0.15, 1.05, x + 4.35, 2.85, ['#7fb65a', '#f1f1ee', '#e6337a', '#f7d23e'][k % 4]); P.r(x + 0.5, 1.4, x + 2.2, 2.5, '#f4f5f6'); }
  } else if (north && len > 20) { for (let x = 4; x + 3.6 < len; x += 9) gate(P, x, x + 3.6, 3.6, '#6a6d72'); }
}
// Selver in the Rappeli centre
function selver(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  sheet(P, 0, P.y0, len, P.y1, '#9a9da2', '#8f9297', 0.4);
  if (raised) return;
  P.r(0, P.y0, len, 0.5, '#6c6f74');
  const front = W.nz < -0.6 && W.nx > 0.4 && len > 30;
  if (front) {
    const cols = ['#d6337a', '#e58a2f', '#7fb65a', '#3f8fd0', '#f1c232', '#8a5ab4'];
    for (let x = 1.2, k = 0; x < len; x += 2.4 + ((k * 7) % 5) * 0.9, k++) P.r(x, 0.5, x + 0.5 + (k % 3) * 0.25, top - 0.4, cols[k % cols.length]);
    if (W.nx > 0.65) {                                     // the hall to the car park: the red name, the glass door
      P.r(len * 0.36, 4.2, len * 0.64, top - 0.3, '#eceeef'); P.text('SELVER', len * 0.5, (4.2 + top - 0.3) / 2, Math.min(2.2, top - 5.2), '#d2232a', '700 %px Arial, sans-serif');
      P.r(len * 0.4, 0, len * 0.6, 3.6, '#3a3d42'); P.grad(len * 0.41, 0.1, len * 0.59, 3.4, '#a9bccb', '#526476'); for (let k = 1; k < 4; k++) P.r(len * (0.41 + 0.045 * k) - 0.04, 0.1, len * (0.41 + 0.045 * k) + 0.04, 3.4, '#3a3d42');
    } else { P.r(len * 0.52, top - 2.6, len - 2, top - 0.6, '#eceeef'); P.text('rappeli keskus', (len * 0.52 + len - 2) / 2, top - 1.6, 1.25, '#55585c', '700 %px Arial, sans-serif'); for (let x = 4; x + 3 < len * 0.5; x += 5) shopWin(P, x, 0.6, x + 3.4, 3.0, '#3a3d42', 2); }
  } else if (len > 30 && looks(W, -0.51, 0.86)) for (let x = 8; x + 3.6 < len; x += 18) gate(P, x, x + 3.6, 3.6, '#7c7f84');
}
// Espak: the yellow office with its ribbons of windows and the orange name, the blue-grey hall
function espak(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6, office = W.mid[0] < -2540 && W.mid[1] > 1430;
  if (!office) { sheet(P, 0, P.y0, len, P.y1, '#7f8fa3', '#74849a', 0.35); P.r(0, top - 0.6, len, top, '#dfe3e6'); if (!raised) { P.r(0, P.y0, len, 0.5, '#5f6770'); if (len > 25) for (let x = 6; x + 4 < len; x += 13) gate(P, x, x + 4.0, 4.2, '#dfe3e6'); } return; }
  P.r(0, P.y0, len, P.y1, '#d9c98e');
  if (raised || len < 4) return;
  P.r(0, P.y0, len, 0.6, '#8a8780');
  for (let y = 1.3; y + 2.0 < top; y += 3.0) { P.r(0.6, y - 0.1, len - 0.6, y + 1.6, '#8f9296'); for (let x = 0.7; x + 1.4 < len - 0.6; x += 1.6) P.grad(x, y, x + 1.4, y + 1.5, '#8fa0b0', '#526171'); }
  if (len > 20) { P.r(len * 0.55, top - 1.5, len * 0.92, top - 0.3, '#e9762b'); P.text('ESPAK', len * 0.735, top - 0.9, 0.8, '#fbfaf6', '700 %px Arial, sans-serif'); }
}
// Hepa's shop on Tallinna mnt
const hepaShop = { kind: 'smooth', wall: '#d9cdb4', trim: PINK, plinth: { h: 0.4, col: '#8d8a86' }, corners: false, eaves: 0.4, attic: false, door: '#e9e6e0', win: { w: 1.7, pitch: 3.2, T: false, bars: 1, surround: 0, frame: PINK, glass: '#6f8296', sill: 0.05 }, floors: [{ sill: 0.9, h: 1.5 }] };
const hepaPer = (W) => (looks(W, 0.19, -0.98) && W.len > 10 ? { doors: [{ x: W.len * 0.5, w: 1.8, h: 2.3, col: '#7f93a6', frame: PINK, light: 0.3, panels: 1 }], draw: (P) => P.text('Pood', W.len * 0.5, 2.95, 0.42, PINK) } : {});
// the car wash: white sheet, a blue band, the name
function jazz(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  sheet(P, 0, P.y0, len, P.y1, '#e9edf0', '#dbe0e4', 0.4); P.r(0, top - 1.3, len, top, '#3f7fd0');
  if (W.foot > 1.6) return;
  if (len > 10) { P.text('jazz', len * 0.5, top - 0.65, 0.8, '#fdfdfb', 'italic 700 %px Arial, sans-serif'); for (let x = 1.5; x + 3.2 < len; x += 4.2) { P.r(x, 0, x + 3.2, 3.4, '#2e3a48'); P.grad(x + 0.1, 0.1, x + 3.1, 3.3, '#7f93a6', '#3f4c5a'); } }
}
// Tallinna mnt 3: the brown row, dark piers, shop glass, the country shop's green letters
function maarahva(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [128, 92, 72], 6);
  if (raised || len < 3) return;
  P.r(0, P.y0, len, 0.5, '#5a4a40');
  const road = looks(W, -0.86, -0.51);
  for (let x = 0.2; x < len; x += 4.4) P.r(x, 0.5, x + 0.5, top, '#4a3a32');
  for (let x = 0.9; x + 3.4 < len; x += 4.4) { if (road) shopWin(P, x, 0.7, x + 3.4, 3.0, '#3a302a', 2); else P.win(x + 0.9, 1.3, x + 2.5, 2.8, { frame: '#e9e2d6', glass: GLASS, bars: 1, sill: 0.06 }); if (top > 6.4) P.win(x + 0.5, 4.5, x + 2.9, 6.0, { frame: '#e9e2d6', glass: GLASS, bars: 2, sill: 0.06 }); }
  if (road && len > 18) { P.r(len * 0.2, 3.25, len * 0.8, 4.05, '#efe9da'); P.text('MAARAHVA POOD', len * 0.5, 3.65, 0.55, '#2e7d4f', '700 %px Arial, sans-serif'); }
}
// Tallinna mnt 5: dark boards, the club's name
function baas(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [74, 60, 52], 0.2, true);
  if (raised || len < 3) return;
  P.r(0, P.y0, len, 0.4, '#3a3230');
  if (looks(W, -0.86, -0.51) && len > 20) {
    for (let x = 2; x + 3 < len; x += 6.2) shopWin(P, x, 0.6, x + 3.2, 2.9, '#2e2826', 2);
    P.r(len * 0.08, 4.0, len * 0.3, 6.6, '#e9dfc8'); P.text('SARIN', len * 0.19, 5.3, 0.9, '#3a302a', '700 %px Georgia, serif');
    P.text('Kultuuriklubi', len * 0.72, 5.9, 0.5, '#efe6d2', '600 %px Arial, sans-serif'); P.text('BAAS', len * 0.72, 4.9, 1.1, '#efe6d2', '700 %px Arial, sans-serif');
  } else row(P, 1, len - 1, 1.4, 1.3, 1.2, { frame: '#d9d0c0', glass: DGLASS, bars: 1 }, n(len - 2, 5));
}

// ------------------------------------------------------------------------------------------------ parts
function hepaFace(P) {
  P.r(0, 0, 2, 7.6, PINK); P.r(0.12, 5.0, 1.88, 7.45, '#f6f3f1');
  P.poly([[0.55, 6.9], [1.0, 7.3], [1.45, 6.9], [1.0, 6.5]], PINK); P.text('hepa', 1.0, 5.75, 0.72, PINK, '700 %px Arial, sans-serif');
  for (const [k, lab, pr] of [[0, '95', '1.609'], [1, '98', '1.749'], [2, 'D', '1.399']]) { const y = 4.2 - k * 1.05; P.r(0.15, y - 0.42, 1.85, y + 0.42, '#3a2a32'); P.text(lab, 0.4, y, 0.42, '#f6f3f1'); P.text(pr, 1.3, y, 0.4, '#ffd9e6', '700 %px Arial, sans-serif'); }
}
function prismaFace(P) {                                  // the green pylon: 2.2 wide, 9 high
  P.r(0, 0, 2.2, 9, '#2f9e4f'); P.poly([[0.5, 7.7], [1.7, 7.7], [1.1, 8.7]], '#e6337a'); P.poly([[0.8, 7.7], [1.4, 7.7], [1.1, 8.2]], '#f7d23e');
  P.text('PRISMA', 1.1, 4.6, 1.15, '#f6f8f4', '700 %px Arial, sans-serif', 'center', -Math.PI / 2);
  P.r(0.2, 0.5, 2.0, 1.7, '#f6f8f4'); P.text('8-23', 1.1, 1.1, 0.75, '#2f9e4f', '700 %px Arial, sans-serif');
}
function* hepaParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  hepaCanopy(K, group, [[-2701.4, 1522.6], [-2697.8, 1506.8], [-2689.4, 1508.6], [-2692.8, 1524.2]], 68.55, 69.55);
  yield;
  { const px = -2677.8, pz = 1528.3, g = h(px, pz), yaw = Math.atan2(-0.86, 0.51) + Math.PI / 2;      // the pylon on the grass south of the parcel lockers, its faces along Tallinna mnt
    K.box(px, pz, g, g + 7.6, 2.0, 0.34, yaw, 0xe2457c);
    world.addSolids([{ x: px, z: pz, yaw, hx: 1.0, hz: 0.3 }]);
    for (const s of [1, -1]) board(group, px + 0.51 * 0.18 * s, pz + 0.86 * 0.18 * s, g, g + 7.6, 2.0, yaw + (s > 0 ? 0 : Math.PI), 34, hepaFace, { both: false, within: 420 }); }
  yield;
  // the steam traction engine on its concrete blocks: boiler, firebox, chimney with its spark cage, flywheel, red wheels
  const cx = -2666.0, cz = 1495.0, g = h(cx, cz), ux = 0.87, uz = 0.5, nx = -uz, nz = ux, BLK = 0x2a2c2e, RED = 0xb8322a;
  const at = (a, y, o = 0) => [cx + ux * a + nx * o, g + y, cz + uz * a + nz * o];
  for (const [a, o] of [[-1.7, 0.95], [-1.7, -0.95], [1.9, 0.75], [1.9, -0.75]]) { const p = at(a, 0, o); K.box(p[0], p[2], g, g + 0.55, 0.7, 0.5, Math.atan2(-uz, ux), 0xb9b6ae, 0xc6c3bb); }
  cyl(K, at(-1.2, 1.95), at(2.5, 1.95), 0.55, BLK, 12);                                     // the boiler
  cyl(K, at(2.5, 1.95), at(2.95, 1.95), 0.6, BLK, 12);                                      // the smokebox
  { const p = at(-1.75, 0, 0); K.box(p[0], p[2], g + 1.2, g + 2.75, 1.3, 1.35, Math.atan2(-uz, ux), BLK, 0x34373a); }       // the firebox
  cyl(K, at(2.7, 2.4), at(2.7, 5.0), 0.2, BLK, 8, 0.17); cyl(K, at(2.7, 5.0), at(2.7, 5.55), 0.3, 0x3a3c3e, 8, 0.34); cyl(K, at(2.7, 5.55), at(2.7, 5.75), 0.34, 0x3a3c3e, 8, 0.1);
  cyl(K, at(0.4, 2.45), at(0.4, 2.95), 0.22, BLK, 8, 0.16);                                 // the steam dome
  cyl(K, at(-0.1, 2.75, -0.2), at(1.3, 2.75, -0.2), 0.13, 0x3a3c3e, 6);                    // the cylinder on the boiler's top
  wheel(K, at(-0.6, 2.85, 0.95), nx, nz, 0.72, 0.14, BLK, BLK, 6);                          // the flywheel
  for (const o of [1.0, -1.0]) wheel(K, at(-1.7, 0.55 + 0.82, o), nx, nz, 0.82, 0.3, RED, RED, 12);
  for (const o of [0.8, -0.8]) wheel(K, at(1.9, 0.55 + 0.5, o), nx, nz, 0.5, 0.18, RED, RED, 10);
  cyl(K, at(-1.7, 1.37, -1.0), at(-1.7, 1.37, 1.0), 0.07, BLK, 6); cyl(K, at(1.9, 1.05, -0.8), at(1.9, 1.05, 0.8), 0.06, BLK, 6);
  K.bar(at(1.9, 1.05), at(1.9, 1.45), 0.14, BLK);
  world.addSolids([{ x: cx, z: cz, yaw: Math.atan2(-uz, ux), hx: 2.6, hz: 1.2 }]);
  yield;
  mesh(K, group, shadows, 450);
}
function* prismaParts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  const px = -2657.9, pz = 1472.0, g = h(px, pz), yaw = Math.atan2(-0.86, 0.51) + Math.PI / 2;
  K.box(px, pz, g, g + 9, 2.2, 0.36, yaw, 0x2f9e4f);
  world.addSolids([{ x: px, z: pz, yaw, hx: 1.1, hz: 0.3 }]);
  for (const s of [1, -1]) board(group, px + 0.51 * 0.19 * s, pz + 0.86 * 0.19 * s, g, g + 9, 2.2, yaw + (s > 0 ? 0 : Math.PI), 30, prismaFace, { both: false, within: 450 });
  yield;
  mesh(K, group, shadows, 500);
}
// Magaziin: the black box, the red and the blue wedge leaning out at its door on the car park's corner
function* magaziin(world, group, shadows) {
  const K = shapes();
  const ring = [[-2813.2, 1352.4], [-2789.7, 1329.2], [-2759.9, 1353.8], [-2782.6, 1375.9]], g = Math.min(...ring.map((p) => world.heightAt(p[0], p[1]))), top = g + 7.6;
  K.prism(ring, g - 0.5, top, 0x1f2124, 0x3a3c40);
  world.addSolids([{ x: -2786.4, z: 1352.6, yaw: Math.atan2(-24.6, 29.8), hx: 19.3, hz: 16.5 }]);
  yield;
  // the wedges at the south corner: each a slab leaning out from the wall, its top edge higher than the roof line
  const S = ring[3], toE = [(ring[2][0] - S[0]) / 31.7, (ring[2][1] - S[1]) / 31.7], toW = [(ring[0][0] - S[0]) / 38.6, (ring[0][1] - S[1]) / 38.6];
  const wedge = (dir, out, hex) => {
    const a = [S[0] + dir[0] * 1.5, S[1] + dir[1] * 1.5], b = [S[0] + dir[0] * 9.5, S[1] + dir[1] * 9.5];
    const A = [a[0] + out[0] * 0.4, a[1] + out[1] * 0.4], B = [b[0] + out[0] * 3.2, b[1] + out[1] * 3.2];
    K.quad([A[0], g, A[1]], [B[0], g, B[1]], [B[0], top + 1.2, B[1]], [A[0], top - 2.5, A[1]], hex);
    K.quad([a[0], g, a[1]], [A[0], g, A[1]], [A[0], top - 2.5, A[1]], [a[0], top - 2.5, a[1]], hex, 0.85); K.quad([b[0], g, b[1]], [B[0], g, B[1]], [B[0], top + 1.2, B[1]], [b[0], top + 1.2, b[1]], hex, 0.8);
    K.quad([a[0], top - 2.5, a[1]], [A[0], top - 2.5, A[1]], [B[0], top + 1.2, B[1]], [b[0], top + 1.2, b[1]], hex, 0.9);
  };
  wedge(toE, [-toW[0], -toW[1]], 0xd2232a); wedge(toW, [-toE[0], -toE[1]], 0x2f5fd0);
  yield;
  mesh(K, group, shadows, 800);
}

// ------------------------------------------------------------------------------------------------ the place
const SITES = [
  { name: 'prisma', ppm: 9, at: [-2684, 1401], need: [[-2684, 1401], [-2727, 1392]], build: prismaParts, fronts: [
    F('prisma', '-3_3', 6108, -2684, 1401, 62, prisma), F('prisma north', '-3_3', 6093, -2700, 1375, 16, prisma), F('prisma west', '-4_3', 6334, -2727, 1392, 12, prisma),
  ] },
  { name: 'magaziin', at: [-2786, 1353], need: [[-2786, 1353]], build: magaziin },
  { name: 'selver', ppm: 9, at: [-2800, 1523], need: [[-2800, 1523], [-2760, 1560]], fronts: [
    F('selver', '-4_3', 6174, -2800, 1523, 90, selver),
  ] },
  { name: 'hepa', ppm: 12, at: [-2690, 1515], need: [[-2708, 1538], [-2666, 1495]], build: hepaParts, fronts: [
    H('hepa shop', '-3_3', 6405, -2708, 1538, 24, hepaShop, hepaPer),
  ] },
  { name: 'espak', ppm: 9, at: [-2545, 1435], need: [[-2531, 1441], [-2555, 1403]], fronts: [
    F('espak', '-3_3', 6237, -2531, 1441, 64, espak),
    F('jazz', '-3_3', 6236, -2555, 1403, 13, jazz),
  ] },
  { name: 'tallinna mnt 3-5', ppm: 10, at: [-2650, 1570], need: [[-2636, 1547], [-2667, 1593]], fronts: [
    F('maarahva pood', '-3_3', 6322, -2636, 1547, 40, maarahva),
    F('baas', '-3_3', 6466, -2667, 1593, 24, baas),
  ] },
];

export function createNorth(scene, world, opts) { return createSites(scene, world, SITES, 'rpl', opts); }
