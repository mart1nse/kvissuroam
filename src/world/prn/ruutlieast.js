// Pärnu old town, batch 3 (Martin, 8 Dec 2026, kaardista): Rüütli east of Hommiku and the square at Aia, from his Street
// View shots (May 2023, June 2026) and the Land Board's oblique air photos of May 2024 (measured, never pasted):
//   - Rüütli 45 on the Hommiku corner: red brick Gothic Revival of 1900, pale stone courses, a corbel frieze under the
//     eaves, pointed gables, the domed tower on the corner and a little dome at its east end, the pizzeria's awnings;
//   - Rüütli 40 across the street: pink with white trim (its Rüütli front: ruutli.js), arched upper windows, the raised
//     corner to Hommiku with its white pinnacles;
//   - Rüütli 40a on the square: pale grey, the giant order of white pilasters between tall windows, the round medallion;
//   - Pärnu Hotell beyond Aia: the white slab of balconies over its low glass hall, its name on the top band;
//   - Rüütli 31's white glazed oriel over its door (its colours: ruutli.js).
// Walls are painted a wall at a time through skinHouses (10 to 14 px a metre), the towers, pinnacles and the oriel in one
// plain-colour mesh, when the car comes within 420 m. Window counts are fitted to each wall (guessed where no shot shows
// the wall). No street name anywhere.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 522, base: 489, base: 428, base: 313)
const GLASS = '#55657a';

export function ruutliEastWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '6_4', 3040, 1760, [
    e(522, 3170, 2110, 0x965040, 0x6c6e72, 14),            // Rüütli 45, red brick
    e(522, 3192, 2112, 0x965040, 0x6c6e72, 12),
    e(489, 3170, 2070, 0xecd2cc, 0xa05a46, 16),            // Rüütli 40, pink, red roof
    e(489, 3190, 2078, 0xecd2cc, 0xa05a46, 14),
    e(428, 3225, 2033, 0xe2e3df, 0x7d7f84, 14),            // Rüütli 40a
    e(428, 3250, 2032, 0xe2e3df, 0x7d7f84, 16),
    e(428, 3268, 2030, 0xe2e3df, 0x7d7f84, 12),
    e(313, 3342, 2056, 0xeef0f0, 0x9a9c9e, 16),            // Pärnu Hotell
    e(313, 3370, 2035, 0xeef0f0, 0x9a9c9e, 18),
    e(313, 3395, 2034, 0xeef0f0, 0x9a9c9e, 10),
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// Rüütli 45: red brick, pale courses, white-framed windows under brick arches, a corbel frieze, the pizzeria's awnings to
// Rüütli (its sign is the map's own)
function gothic(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.brick(0, P.y0, len, P.y1, [150, 72, 54], Math.round(W.mid[0]));
  for (let y = 4.1; y < top; y += 3.4) P.r(0, y, len, y + 0.18, '#d6c39c');
  if (raised) return;
  P.r(0, P.y0, len, 0.6, '#8f8a82');
  const front = W.nz < -0.9 && len > 20, m = n(len - 1, 2.4);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    if (front) P.win(x - 0.75, 0.9, x + 0.75, 3.4, { frame: '#3a3432', glass: GLASS, bars: 1, sill: 0.05 });
    else P.win(x - 0.5, 1.2, x + 0.5, 3.0, { frame: '#f2efe8', glass: GLASS, T: true, sill: 0.06 });
    for (let y = 4.7; y + 1.8 < top - 1.0; y += 3.4) {
      P.arc(x, y + 1.75, 0.62, '#7c3a2c', Math.PI, Math.PI * 2);
      P.win(x - 0.5, y, x + 0.5, y + 1.75, { frame: '#f2efe8', glass: GLASS, T: true, sill: 0.06 });
    }
  }
  for (let x = 0.15; x < len - 0.2; x += 0.55) P.r(x, top - 0.85, x + 0.3, top - 0.45, '#7c3a2c');       // the corbel frieze
  P.r(0, top - 0.45, len, top, '#8a4434');
  if (P.y1 > top + 2) { const c = len / 2; P.win(c - 0.6, top + 0.5, c + 0.6, top + 2.2, { frame: '#f2efe8', glass: GLASS, bars: 1 }); P.arc(c, top + 2.2, 0.6, '#f2efe8', Math.PI, Math.PI * 2); }
  if (front) {                                                              // the pizzeria: its awnings and its sign
    for (let x = 0.8; x + 3.2 < len; x += 4.0) { P.poly([[x, 3.55], [x + 3.2, 3.55], [x + 3.2, 3.05], [x, 3.05]], '#3a3c40'); P.r(x, 3.0, x + 3.2, 3.06, '#ece8e0'); }
  } else if (W.nx < -0.5 && len > 12) P.door(len / 2 - 0.8, len / 2 + 0.8, 3.0, '#6a4630', { frame: '#d6c39c', panels: 4, light: 0.7 });
}

// Rüütli 40's other sides: pink, white trim, the ground floor's rustication, arched windows above
function pink(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#ecd2cc'); P.weather(0, P.y0, len, P.y1, 0.1, 489);
  if (raised) return;
  P.r(0, P.y0, len, 0.8, '#d8d2ca');
  for (let y = 1.2; y < 4.6; y += 0.55) P.r(0, y, len, y + 0.04, '#f6f2ee');
  P.r(0, 4.6, len, 4.9, '#f8f6f2');
  const m = n(len - 1, 3.0);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1)) / m;
    P.win(x - 0.6, 1.3, x + 0.6, 3.6, { frame: '#f8f6f2', glass: GLASS, T: true, surround: 0.14, sc: '#f8f6f2', sill: 0.08 });
    for (let y = 5.7; y + 2.2 < top - 1.0; y += 3.6) {
      P.arc(x, y + 2.0, 0.72, '#f8f6f2', Math.PI, Math.PI * 2);
      P.win(x - 0.58, y, x + 0.58, y + 2.0, { frame: '#f8f6f2', glass: GLASS, T: true, surround: 0.12, sc: '#f8f6f2', sill: 0.08 });
      P.arc(x, y + 2.0, 0.58, GLASS, Math.PI, Math.PI * 2);
    }
  }
  P.r(0, 4.9, 0.5, top - 0.7, '#f8f6f2'); P.r(len - 0.5, 4.9, len, top - 0.7, '#f8f6f2');
  P.r(0, top - 0.7, len, top, '#f8f6f2');
}

// Rüütli 40a: pale grey, white pilasters of the giant order between tall windows, the medallion on its west wing
function col40a(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#e2e3df'); P.weather(0, P.y0, len, P.y1, 0.1, 428);
  if (raised) return;
  P.r(0, P.y0, len, 1.6, '#cfd0cb'); P.r(0, 1.6, len, 1.8, '#f4f4f1');
  P.r(0, top - 1.4, len, top - 1.1, '#f4f4f1'); P.r(0, top - 0.5, len, top, '#f4f4f1');
  const front = W.nz > 0.9 && len > 50;
  if (front) {
    const a = len * 0.22, b = len - 1.5;
    { const c = a / 2; P.arc(c, top - 4.2, 1.2, '#f4f4f1'); P.arc(c, top - 4.2, 0.95, '#d6d7d2'); for (const x of [c - 2.6, c + 2.6]) for (const y of [2.6, 6.0]) P.win(x - 0.6, y, x + 0.6, y + 1.9, { frame: '#f4f4f1', glass: GLASS, bars: 1, surround: 0.14, sc: '#f4f4f1', sill: 0.08 }); }
    P.r(a - 0.3, 1.8, a + 0.3, top - 1.1, '#f4f4f1');
    const m = n(b - a, 2.9);
    for (let k = 0; k <= m; k++) { const x = a + (k * (b - a)) / m; P.r(x - 0.32, 1.8, x + 0.32, top - 1.4, '#f6f6f3'); P.r(x - 0.42, top - 2.0, x + 0.42, top - 1.4, '#f6f6f3'); }
    for (let k = 0; k < m; k++) {
      const x = a + ((k + 0.5) * (b - a)) / m;
      P.win(x - 0.75, 2.4, x + 0.75, top - 3.0, { frame: '#f4f4f1', glass: GLASS, bars: 1, rails: 4, sill: 0.08 });
    }
    const d = a + ((Math.floor(m * 0.25) + 0.5) * (b - a)) / m;
    P.door(d - 0.8, d + 0.8, 2.6, '#4c5054', { frame: '#f4f4f1', panels: 2, light: 0.5 });
    return;
  }
  const m = n(len - 1, 2.8);
  for (let y = 2.6; y + 1.9 < top - 1.6; y += 3.6) for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.win(x - 0.6, y, x + 0.6, y + 1.9, { frame: '#f4f4f1', glass: GLASS, bars: 1, surround: 0.12, sc: '#f4f4f1', sill: 0.08 }); }
}

// Pärnu Hotell: the slab's floors of balconies, the low hall's glass, the name on the top band to the west
function hotel(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#eef0f0');
  if (top > 18) {
    for (let y = raised ? P.y0 : 3.2; y + 2.6 < top - 1.0; y += 2.9) {
      P.r(0.4, y + 0.2, len - 0.4, y + 2.3, '#5f7f9c');
      for (let x = 0.4; x < len - 0.4; x += 3.3) P.r(x, y + 0.2, x + 0.12, y + 2.3, '#dfe3e5');
      P.r(0, y + 1.3, len, y + 2.9, '#e2e5e6'); P.r(0, y + 2.75, len, y + 2.9, '#c9cdcf');
    }
    P.r(0, top - 1.0, len, top, '#f6f7f7');
    if (W.nx < -0.9) { P.text('PÄRNU', len * 0.3, top - 0.5, 0.75, '#3f9a5a', '800 %px Arial, sans-serif'); P.text('HOTELL', len * 0.72, top - 0.5, 0.75, '#3f9a5a', '800 %px Arial, sans-serif'); }
    if (raised) return;
  }
  if (raised) return;
  P.r(0, P.y0, len, 0.5, '#bfc2c3');
  P.r(0.3, 0.5, len - 0.3, 3.0, '#4c5c6c');
  for (let x = 0.3; x < len - 0.3; x += 1.8) P.r(x, 0.5, x + 0.1, 3.0, '#d9dcdd');
  P.r(0, 3.0, len, 3.6, '#f6f7f7');
  if (top <= 18) for (let y = 4.2; y + 1.6 < top - 0.6; y += 3.0) for (let x = 1.0; x + 1.4 < len - 0.5; x += 2.6) P.win(x, y, x + 1.4, y + 1.6, { frame: '#f6f7f7', glass: GLASS, bars: 1 });
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes();     // (roof-top parts stand at the LOD blocks' own eaves: their feet are sunk 2 m under the ground here)
  // Rüütli 45: the domed tower on the Hommiku corner and the little dome at its east end
  { const x = 3166.0, z = 2109.0, e = 17.4; K.post(x, z, e - 0.4, e + 2.6, 2.0, 0x8e4634, 8); K.post(x, z, e + 2.6, e + 2.9, 2.15, 0xd6c39c, 8); K.post(x, z, e + 2.9, e + 4.2, 2.0, 0x55595e, 8, 1.4); K.post(x, z, e + 4.2, e + 5.0, 1.4, 0x55595e, 8, 0.5); K.post(x, z, e + 5.0, e + 6.4, 0.06, 0x3c3c3c, 4); }
  { const x = 3197.0, z = 2107.0, e = 17.3; K.post(x, z, e - 0.4, e + 1.6, 1.2, 0x8e4634, 8); K.post(x, z, e + 1.6, e + 2.4, 1.2, 0x55595e, 8, 0.8); K.post(x, z, e + 2.4, e + 3.0, 0.8, 0x55595e, 8, 0.25); K.post(x, z, e + 3.0, e + 4.0, 0.05, 0x3c3c3c, 4); }
  yield;
  // Rüütli 40: the raised corner to Hommiku and its white pinnacles
  { const a = [3159.1, 2088.4], b = [3161.9, 2090.4], e = 16.25, yaw = -Math.atan2(b[1] - a[1], b[0] - a[0]);
    K.box(3160.4, 2089.2, e - 0.2, e + 1.6, 4.2, 0.5, yaw, 0xecd2cc, 0xf8f6f2);
    for (const [x, z] of [a, b, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]]) { K.post(x, z, e + 1.6, e + 2.0, 0.3, 0xf8f6f2, 6); K.post(x, z, e + 2.0, e + 4.2, 0.24, 0xf8f6f2, 6, 0.02); }
  }
  // Rüütli 31: the white glazed oriel over its door, out over the pavement to the north
  { const x = 2979.5, z = 2120.65, g = world.heightAt(x, z - 1.5), yaw = Math.atan2(1.6, 19.0), zf = z - 0.95;
    K.box(x, z - 0.45, g + 3.6, g + 9.2, 2.8, 0.9, yaw, 0xf4f2ec, 0xf4f2ec);
    for (const y of [4.3, 7.1]) for (const o of [-0.85, 0, 0.85]) K.box(x + o, zf + o * 0.084, g + y, g + y + 1.6, 0.7, 0.04, yaw, 0x55657a, 0x55657a);
    K.box(x, z - 0.5, g + 9.2, g + 9.45, 3.1, 1.1, yaw, 0xdedbd3, 0xdedbd3);
  }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 500; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
const SITES = [
  { name: 'ruutli east', ppm: 12, at: [3200, 2080], need: [[3166, 2110], [3175, 2072], [3245, 2031], [2979, 2121]], build: parts, fronts: [
    F('ruutli 45', '6_4', 522, 3178, 2117, 24, gothic, (x) => x > 3150),
    F('ruutli 40', '6_4', 489, 3177, 2076, 24, pink, null, (W) => W.nz > 0.8),
    F('ruutli 40a', '6_4', 428, 3245, 2031, 34, col40a),
  ] },
  { name: 'parnu hotell', ppm: 10, at: [3365, 2045], need: [[3342, 2056], [3380, 2035]], fronts: [
    F('parnu hotell', '6_4', 313, 3367, 2047, 42, hotel),
  ] },
];

export function createRuutliEast(scene, world, { shadows = true } = {}) {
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
