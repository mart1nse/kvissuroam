// Pärnu, Riia mnt between Suur-Jõe and Kaubamajakas, batch 2 (Martin, 8 Dec 2026, kaardista "some facades on riia (all the
// stores and malls and buildings), papiniidu (mai kino etc)"), from his Street View shots of July 2026 and the Land Board's
// oblique air photos of 2023 (measured, never pasted):
//   - the old wooden houses on Riia mnt's south-west side: Riia mnt 149 (light lilac-grey boards, dark green trim, the
//     glazed bay in its gable, its number on the end), the olive board house next to it, the weathered grey board house
//     and the long sand-lime brick house with its dormer (the camera's 157);
//   - Lidl: a box the map did not have (its blocks were surveyed before it was built), grey ribbed walls, the entrance glass
//     and the logos on the car park's corner;
//   - Toru-Jüri's white house by the Alexela: TORU-JÜRI in red on the car park end, Humana's yellow band and windows above.
//   - the twin-gabled houses across the road get their colours from the air photos (they are not in his shots).
// Walls are painted a wall at a time through skinHouses (12 px a metre), Lidl's two seen faces in one small picture, when the
// car comes within 420 m. No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours, setHouseColours } from '../streetkit.js';
import { skinHouses, paintTexture } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 593, base: 588, base: 587, base: 592, base: 649)
const GLASS = '#55657a';

export function riiaMidWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 14) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '9_6', 4960, 3040, [
    e(593, 5416, 3436, 0xb2b4c0, 0x7a3a36),            // Riia mnt 149
    e(588, 5445, 3463, 0x96946a, 0x50565c),            // the olive house
    e(587, 5495, 3509, 0x8a867c, 0x55585a, 10),        // the weathered board house
    e(592, 5509, 3521, 0xcdc8ba, 0x3c3e40, 11),        // the sand-lime brick house
  ]);
  // across the road, from the air photos: four twin-gabled houses and the red-roofed one at the Suur-Jõe end
  setHouseColours(walls, '9_6', 4960, 3040, [
    { base: 617, x: 5487, z: 3418, wall: 0x9a8e80, roof: 0xb0574a },
    { base: 628, x: 5513, z: 3443, wall: 0xb8b6ae, roof: 0x707378 },
    { base: 626, x: 5539, z: 3467, wall: 0x8e9092, roof: 0x484b50 },
    { base: 627, x: 5566, z: 3492, wall: 0x7f8f6c, roof: 0x6a6d70 },
    { base: 631, x: 5592, z: 3516, wall: 0x9e8f84, roof: 0xbd6656 },
  ]);
  addHouseColours(walls, '10_6', 5600, 3040, [
    { base: 617, x: 5614, z: 3545, hide: true, reach: 14 },                 // the old block where Lidl stands now
    e(649, 5706, 3616, 0xe9e8e4, 0x7c7f83, 28),                            // Toru-Jüri
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const street = (W) => W.nx > 0.5 && W.nz < -0.5;               // the south-west side's faces to Riia mnt (north-east)

// a row of windows fitted to a wall between y0 and y1, where the wall reaches above them
function row(P, W, y0, y1, pitch, win, w = 1.0, edge = 0.9, skip = () => false) {
  const len = W.len, m = n(len - 2 * edge, pitch);
  if (len < 2.4) return;
  for (let k = 0; k < m; k++) {
    const x = edge + ((k + 0.5) * (len - 2 * edge)) / m;
    if (skip(x) || W.topAt(x) < y1 + 0.35) continue;
    P.win(x - w / 2, y0, x + w / 2, y1, win);
  }
}
// the window in a gable: where the wall rises well over its eaves
function gableWin(P, W, win, h = 1.0, w = 0.8) {
  let best = -1, at = 0;
  for (let x = 0.5; x < W.len - 0.5; x += 0.25) if (W.topAt(x) > best) { best = W.topAt(x); at = x; }
  if (best - W.eaves < 2.2) return;
  const y = W.eaves + 0.5;
  if (best > y + h + 0.6) P.win(at - w / 2, y, at + w / 2, y + h, win);
}

// Riia mnt 149: light lilac-grey boards, dark green-grey trim and belt, white frames, the glazed bay in the gable
function h149(P, W) {
  const len = W.len, raised = W.foot > 1.6, trim = '#3e4946';
  P.boards(0, P.y0, len, P.y1, [178, 180, 192], 0.16);
  P.weather(0, P.y0, len, P.y1, 0.2, 149);
  if (raised) return;
  P.r(0, P.y0, len, 0.5, '#8d8f93');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.5, x + 0.1, Math.min(W.eaves, P.y1), trim);
  P.r(0, 3.05, len, 3.25, trim);                                            // the belt between the floors
  const win = { frame: '#f4f2ec', glass: GLASS, T: true, sill: 0.07, surround: 0.12, sc: trim, hood: 0.08 };
  if (street(W) && len > 18) {
    // the gable part on the left: the bay of small diamond panes over the door
    const g0 = 1.0, g1 = 9.6;
    P.r(g0 + 2.2, 3.25, g0 + 6.0, 5.3, trim);
    P.r(g0 + 2.35, 3.4, g0 + 5.85, 5.15, '#f4f2ec');
    for (let k = 0; k < 4; k++) {
      const a = g0 + 2.45 + k * 0.85, b = a + 0.7;
      P.r(a, 3.5, b, 5.05, GLASS);
      P.line(a, 3.5, b, 5.05, '#f4f2ec', 0.04); P.line(a, 5.05, b, 3.5, '#f4f2ec', 0.04);
    }
    P.door(g0 + 3.6, g0 + 4.6, 2.3, '#4d5a56', { frame: '#f4f2ec', panels: 3, light: 0.4 });
    for (const x of [g0 + 1.2, g0 + 7.0, g0 + 8.2]) { P.win(x - 0.45, 0.95, x + 0.45, 2.4, win); P.win(x - 0.45, 3.7, x + 0.45, 5.0, win); }
    gableWin(P, W, win, 0.9, 0.7);
    const m = n(len - g1 - 1.0, 1.75);
    for (let k = 0; k < m; k++) {
      const x = g1 + ((k + 0.5) * (len - g1 - 1.0)) / m;
      P.win(x - 0.42, 0.95, x + 0.42, 2.4, win);
      if (W.topAt(x) > 5.4) P.win(x - 0.42, 3.7, x + 0.42, 5.0, win);
    }
    return;
  }
  row(P, W, 0.95, 2.4, 2.0, win, 0.84);
  row(P, W, 3.7, 5.0, 2.0, win, 0.84);
  gableWin(P, W, win, 0.9, 0.7);
  if (W.nx > 0.6 && W.nz > 0.5 && len > 8) P.text('149', 1.6, 3.15, 0.34, '#f4f2ec', '700 %px Georgia, serif');   // its number on the driveway end
}

// the olive board house: olive boards, white frames and corner boards, the gable's windows
function olive(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [152, 150, 104], 0.15);
  P.weather(0, P.y0, len, P.y1, 0.18, 588);
  if (raised) return;
  P.r(0, P.y0, len, 0.55, '#8c8a80');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.55, x + 0.1, Math.min(W.eaves, P.y1), '#ece9e0');
  P.r(0, Math.min(W.eaves, P.y1) - 0.18, len, Math.min(W.eaves, P.y1), '#ece9e0');
  const win = { frame: '#f2f0ea', glass: GLASS, T: true, sill: 0.07, surround: 0.1, sc: '#ece9e0' };
  row(P, W, 0.95, 2.35, 2.2, win, 0.95);
  if (W.eaves > 4.6) row(P, W, 3.4, 4.6, 2.6, win, 0.9);
  gableWin(P, W, win);
  if (street(W) && len > 20) P.door(len * 0.55, len * 0.55 + 1.0, 2.2, '#6f6a58', { frame: '#ece9e0', panels: 3, light: 0.35 });
}

// the weathered board house: grey boards gone silver, white T windows, the gable's window
function weathered(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.boards(0, P.y0, len, P.y1, [140, 136, 126], 0.17);
  P.weather(0, P.y0, len, P.y1, 0.55, 587);
  if (raised) return;
  P.r(0, P.y0, len, 0.5, '#7d7a74');
  for (const x of [0.1, len - 0.1]) P.r(x - 0.1, 0.5, x + 0.1, Math.min(W.eaves, P.y1), '#a6a197');
  const win = { frame: '#efece4', glass: GLASS, T: true, sill: 0.06, surround: 0.1, sc: '#8a5e48' };
  row(P, W, 0.95, 2.3, 1.9, win, 0.9);
  gableWin(P, W, win, 1.0, 0.85);
  if (W.nx < -0.5 && len > 6) P.r(len - 2.6, 0, len - 0.4, 2.0, '#b48f84');      // the pink board gate by its end
}

// the long sand-lime brick house: pale grey-yellow bricks, dark brown frames, the dark door under its little hood
function silicate(P, W) {
  const len = W.len, raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [206, 201, 186], 592);
  if (raised) return;
  P.r(0, P.y0, len, 0.35, '#8e8a80');
  const win = { frame: '#4a3a30', glass: '#4f5b68', bars: 1, sill: 0.06, fw: 0.08 };
  if (street(W) && len > 14) {
    P.door(3.0, 3.9, 2.05, '#4a2f26', { frame: '#4a3a30', panels: 4, light: 0 });
    P.r(2.7, 2.15, 4.2, 2.3, '#3a3a3a');
    for (const x of [1.4, 5.3, 7.7, 10.6, 13.3]) if (x < len - 0.8) P.win(x - 0.6, 0.85, x + 0.6, 2.05, win);
    return;
  }
  row(P, W, 0.85, 2.05, 2.6, win, 1.1);
  gableWin(P, W, win, 1.0, 1.0);
}

// Toru-Jüri: white render, TORU-JÜRI in red on the car park end, Humana's yellow band, its shop windows upstairs
const TJ_RED = '#e0453f', H_YEL = '#f2d23a';
function toru(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#ecebe7');
  P.weather(0, P.y0, len, P.y1, 0.12, 649);
  if (raised || len < 4) return;
  P.r(0, P.y0, len, 0.3, '#a3a4a6');
  const end = W.nx < -0.6 && W.nz < -0.5, side = W.nx < -0.5 && W.nz > 0.6;
  if (!end && !side) {                                                     // the back and the Alexela end: a few windows
    row(P, W, 4.4, 5.8, 4.5, { frame: '#e4e4e0', glass: '#4a5866', bars: 1, sill: 0.05 }, 1.6, 1.5);
    return;
  }
  // upstairs: Humana's shop windows (clothes in them), its yellow band under them
  const yb = 3.75;
  P.r(0.2, yb, len - 0.2, yb + 0.55, H_YEL);
  for (let x = 1.0; x < len - 1.0; x += 3.1) P.text('HUMANA', x + 1.2, yb + 0.28, 0.32, '#c8302a', '900 %px Arial, sans-serif');
  const m = n(len - 1.4, end ? 2.6 : 3.2);
  for (let k = 0; k < m; k++) {
    const x = 0.7 + ((k + 0.5) * (len - 1.4)) / m;
    if (top < 5.9) break;
    P.r(x - 1.0, 4.6, x + 1.0, 5.9, '#2f3338');
    P.grad(x - 0.92, 4.68, x + 0.92, 5.82, '#7f8c98', '#4c5864');
    for (let j = 0; j < 4; j++) P.r(x - 0.8 + j * 0.42, 4.75, x - 0.55 + j * 0.42, 5.3, ['#c84f3c', '#e9e7e2', '#3b4048', '#d7b05a'][(k + j) % 4]);
  }
  // downstairs: a row of small dark windows, the name in big red letters
  for (let x = 1.2; x < len - 1.6; x += 2.4) P.r(x, 2.95, x + 1.6, 3.45, '#3b444e');
  if (end) {
    P.text('SOOJUSPUMBAD', 0.5, 2.55, 0.3, TJ_RED, '800 %px Arial, sans-serif', 'left');
    P.text('TORU-JÜRI', len * 0.55, 1.75, 1.25, TJ_RED, '900 %px Arial, sans-serif');
    P.r(len - 1.6, 0, len - 0.4, 2.2, '#5b6570');
  } else {
    P.text('TORU-JÜRI', len * 0.3, 1.75, 1.0, TJ_RED, '900 %px Arial, sans-serif');
    P.door(len * 0.62, len * 0.62 + 1.6, 2.3, '#5b6570', { frame: '#cfd2d4', panels: 1, light: 0.5 });
  }
}

// ------------------------------------------------------------------------------------------------ Lidl
// The roof's corners on the air photo: west 5606,3536, north 5655,3485, east 5679,3507, south 5631,3557.
const LIDL = { x: 5642.75, z: 3521.25, ux: 0.6928, uz: -0.7211, L: 70.5, D: 32.6, H: 7.3 };
const LB = '#0050aa';
function lidlLogo(P, x, y, s) {
  P.r(x - s / 2, y - s / 2, x + s / 2, y + s / 2, LB);
  P.arc(x, y, s * 0.42, '#e60a14'); P.arc(x, y, s * 0.38, '#fff000');
  P.text('LIDL', x, y - s * 0.04, s * 0.3, LB, '900 %px Arial, sans-serif');
}
function lidlWall(P, x0, x1, top) {
  P.r(x0, P.y0, x1, top, '#c3c6c9');
  for (let x = x0; x < x1; x += 0.6) P.r(x, 0.6, x + 0.05, top - 0.4, '#b3b7ba');
  P.r(x0, top - 0.45, x1, top, '#a9adb1');
  P.r(x0, P.y0, x1, 0.6, '#6f7378');
}
// both seen faces in one picture: the car park face (69 m, left end at the south corner), a gap, the Riia mnt end (33 m)
function lidlFaces(P) {
  const { L, D, H } = LIDL, b = L + 1;
  lidlWall(P, 0, L, H); lidlWall(P, b, b + D, H);
  // the car park face: the glass entrance at the corner with its dark frame, the logo over it, the long low window band
  P.r(0.4, 0, 11.0, 4.3, '#3b4046');
  P.grad(0.6, 0.05, 10.8, 4.1, '#8ea2b2', '#4d606e');
  for (let x = 0.6; x < 10.8; x += 1.7) P.r(x, 0.05, x + 0.08, 4.1, '#3b4046');
  P.r(0.6, 2.6, 10.8, 2.7, '#3b4046');
  P.r(3.6, 0, 6.6, 2.5, '#2e3740');
  lidlLogo(P, 5.6, 5.6, 2.6);
  P.r(13, 0.6, 46, 2.6, '#3b4046');
  P.grad(13.15, 0.75, 45.85, 2.45, '#8296a6', '#4e5f6c');
  for (let x = 13.15; x < 45.85; x += 2.2) P.r(x, 0.75, x + 0.07, 2.45, '#3b4046');
  P.r(L - 6.5, 0, L - 4.5, 2.3, '#8b9096');                                 // the goods door at the far end
  // the Riia mnt end: plain ribs, the logo near the entrance corner
  lidlLogo(P, b + D - 4.2, 5.4, 2.6);
}

function* lidlParts(world, group, shadows) {
  const { x, z, ux, uz, L, D, H } = LIDL, vx = -uz, vz = ux, yaw = Math.atan2(-uz, ux);
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + ux * a * L / 2 + vx * b * D / 2, z + uz * a * L / 2 + vz * b * D / 2]);
  const gs = corners.map(([cx, cz]) => world.heightAt(cx, cz)), g = Math.max(...gs), g0 = Math.min(...gs);
  const K = shapes();
  K.box(x, z, g0 - 1.0, g + H, L, D, yaw, 0xc3c6c9, 0xd6d8da);
  K.box(x, z, g + H, g + H + 0.35, L + 0.3, D + 0.3, yaw, 0xa9adb1, 0xd6d8da);        // the parapet
  const mesh = K.mesh(shadows);
  if (mesh) group.add(mesh);
  world.addSolids([{ x, z, yaw, hx: L / 2, hz: D / 2 }]);
  yield 'frame';
  // the faces' picture: two quads just off the car park face and the Riia mnt end
  const T = L + 1 + D, y0 = -0.6, tex = paintTexture(T, y0, H, 9, lidlFaces);
  const pos = [], uv = [], o = 0.06;
  const quad = (a, b, u0, u1) => {
    pos.push(a[0], g + y0, a[1], b[0], g + y0, b[1], b[0], g + H, b[1], a[0], g + y0, a[1], b[0], g + H, b[1], a[0], g + H, a[1]);
    uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
  };
  const S = corners[3], E = corners[2], Wc = corners[0];
  quad([S[0] + vx * o, S[1] + vz * o], [E[0] + vx * o, E[1] + vz * o], 0, L / T);                 // car park face, left end at the south corner
  quad([Wc[0] - ux * o, Wc[1] - uz * o], [S[0] - ux * o, S[1] - uz * o], (L + 1) / T, 1);          // the Riia mnt end, west corner to south corner
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  const face = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: tex }));
  face.matrixAutoUpdate = false;
  face.receiveShadow = shadows;
  group.add(face);
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
const SITES = [
  { name: 'riia wooden houses', ppm: 12, at: [5465, 3480], need: [[5416, 3436], [5509, 3521]], fronts: [
    F('riia 149', '9_6', 593, 5416, 3436, 16, h149),
    F('riia olive house', '9_6', 588, 5445, 3463, 17, olive),
    F('riia weathered house', '9_6', 587, 5495, 3509, 10, weathered),
    F('riia brick house', '9_6', 592, 5509, 3521, 11, silicate),
  ] },
  { name: 'lidl toru-juri', ppm: 10, at: [5670, 3570], need: [[5643, 3521], [5706, 3616]], build: lidlParts, fronts: [
    F('toru-juri', '10_6', 649, 5706, 3616, 30, toru),
  ] },
];

export function createRiiaMid(scene, world, { shadows = true } = {}) {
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
