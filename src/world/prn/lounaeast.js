// Pärnu south of the Kesklinna bridge, batch 5 (Martin, 8 Dec 2026, kaardista): Lõuna tn east of Nikolai to Kuninga,
// from his Street View shots (Aug 2018) and the Land Board's oblique air photos of 2023 and 2024 (measured, never pasted):
//   - Pühavaimu 17: the white gable to Lõuna with its big sea mural, the low red-brick wing beside it with whales on it;
//   - Pühavaimu 19 across the street: white Art Nouveau with red brick plinth, corners and window heads;
//   - Nikolai 26: the red-brick school with its white bands;
//   - Lõuna 20: the red-brick school of three storeys with green-framed windows, and its black glass wing to Pühavaimu;
//   - the mural wall by Kuninga 23 and the little domed kiosk at the Kuninga corner;
//   - Kuninga 25 (Hotel Victoria): cream, the arched windows of Café Grand, white window surrounds, its green sign.
// Walls are painted a wall at a time through skinHouses (12 to 14 px a metre), the kiosk in one plain-colour mesh, when the
// car comes within 420 m. Window counts are fitted to each wall (guessed where no shot shows the wall).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 336, base: 325, base: 314, base: 411, base: 338, base: 409)
const RED = 0xa86a58;
const GLASS = '#5a6a7c';

export function lounaEastWalls(walls) {
  const e = (base, x, z, wall, roof, reach = 16) => ({ base, x, z, wall, roof, reach, plain: true });
  addHouseColours(walls, '5_4', 2400, 1760, [
    e(336, 3013, 2238, 0xeeeae2, 0x7d8085, 24),           // Pühavaimu 17
    e(325, 3016, 2306, 0xf1eee6, 0x8a5a4c, 22),           // Pühavaimu 19
    e(314, 2973, 2315, 0xb0604c, RED, 24),                // Nikolai 26
  ]);
  addHouseColours(walls, '6_4', 3040, 1760, [
    e(411, 3060, 2245, 0xb0604c, 0x8a8d90, 24),           // Lõuna 20
    e(338, 3081, 2202, 0xece3cc, 0x8a5a4c, 16),           // Kuninga 25
    e(409, 3076, 2219, 0xeeeae2, RED, 14),                // the mural wall
  ]);
}

// ------------------------------------------------------------------------------------------------ painters
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
const BRICK = [176, 96, 76];

// a sea mural: pale ground, a big blue whale, fish, a pink figure; pastel
function sea(P, x0, x1, y0, y1, seed) {
  const w = x1 - x0, h = y1 - y0;
  P.grad(x0, y0, x1, y1, '#eef2f0', '#cfe3ea');
  P.poly([[x0 + w * 0.08, y0 + h * 0.25], [x0 + w * 0.45, y0 + h * 0.12], [x0 + w * 0.8, y0 + h * 0.3], [x0 + w * 0.9, y0 + h * 0.55], [x0 + w * 0.55, y0 + h * 0.6], [x0 + w * 0.2, y0 + h * 0.5]], '#7fa6cf');
  P.poly([[x0 + w * 0.82, y0 + h * 0.45], [x0 + w * 0.97, y0 + h * 0.62], [x0 + w * 0.95, y0 + h * 0.35]], '#7fa6cf');
  P.arc(x0 + w * 0.3, y0 + h * 0.42, Math.min(w, h) * 0.03, '#f6f6f2');
  for (let k = 0; k < 7; k++) { const fx = x0 + w * ((k * 0.37 + seed * 0.13) % 1), fy = y0 + h * (0.65 + ((k * 0.23) % 0.3)); P.poly([[fx, fy], [fx + 0.7, fy + 0.25], [fx + 0.7, fy - 0.25]], k % 2 ? '#e7a3b4' : '#8fb9c9'); }
  P.poly([[x0 + w * 0.55, y0 + h * 0.66], [x0 + w * 0.62, y0 + h * 0.92], [x0 + w * 0.68, y0 + h * 0.66]], '#e7a3b4');
  P.arc(x0 + w * 0.615, y0 + h * 0.94, Math.min(w, h) * 0.04, '#f0d9c4');
}

// Pühavaimu 17: the white gable with the mural, the red-brick wing with whales
function p17(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
  if (W.nz > 0.9 && mz > 2259 && mx < 3013) {                            // the gable to Lõuna
    P.r(0, P.y0, len, P.y1, '#eeeae2'); P.weather(0, P.y0, len, P.y1, 0.15, 336);
    sea(P, 0.3, len - 0.3, 0.6, P.y1 - 1.0, 1);
    P.r(len * 0.3, 0, len * 0.55, 2.6, '#5f9a96');
    return;
  }
  if (!raised && mx > 3012.5 && W.nx > -0.9 && (W.peak < 14 || W.eaves < 11)) {           // the red-brick wing
    P.brick(0, P.y0, len, P.y1, BRICK, Math.round(mx + mz));
    const m = n(len - 1, 3.2);
    for (let k = 0; k < m; k++) { const x = 0.5 + ((k + 0.5) * (len - 1)) / m; P.r(x - 0.6, 4.0, x + 0.6, 5.6, '#5d5a57'); P.brick(x - 0.75, 5.6, x + 0.75, 5.9, [150, 72, 56], k); }
    for (let k = 0; k < Math.max(1, Math.round(len / 12)); k++) { const x = len * (0.2 + 0.6 * ((k * 0.61) % 1)); P.poly([[x - 1.6, 1.2], [x + 0.8, 1.0], [x + 1.8, 1.8], [x + 0.6, 2.2], [x - 1.4, 1.8]], '#8fb3cf'); P.poly([[x + 1.7, 1.7], [x + 2.4, 2.3], [x + 2.4, 1.2]], '#8fb3cf'); }
    return;
  }
  P.r(0, P.y0, len, P.y1, '#eeeae2'); P.weather(0, P.y0, len, P.y1, 0.18, Math.round(mx));
  if (raised) return;
  const m = n(len - 0.6, 3.0);
  for (let y = 1.4; y + 1.6 < top - 0.5; y += 3.4) for (let k = 0; k < m; k++) { const x = ((k + 0.5) * len) / m; P.win(x - 0.6, y, x + 0.6, y + 1.6, { frame: '#f4f2ec', glass: GLASS, bars: 1, sill: 0.05 }); }
}

// White Art Nouveau with red brick (Pühavaimu 19) / red brick with white bands (Nikolai 26, Lõuna 20's school)
function nouveau(o) {
  return (P, W) => {
    const len = W.len, top = Math.min(P.y1, W.eaves), [mx, mz] = W.mid, raised = W.foot > 1.6;
    const wing = o.glassWing && o.glassWing(W);
    if (wing) {                                                          // Lõuna 20's black glass wing
      P.r(0, P.y0, len, P.y1, '#33373c');
      P.grad(0.2, 0.3, len - 0.2, top - 0.5, '#4a5560', '#2b3238');
      for (let x = 0.6; x < len; x += 1.1) P.r(x - 0.09, 0.3, x + 0.09, top - 0.3, '#1f2327');
      for (let y = 3.6; y < top; y += 3.6) P.r(0, y - 0.06, len, y + 0.06, '#1f2327');
      return;
    }
    if (o.brick) P.brick(0, P.y0, len, P.y1, o.brick, Math.round(mx + mz)); else { P.r(0, P.y0, len, P.y1, o.wall); P.weather(0, P.y0, len, P.y1, 0.1, Math.round(mx)); }
    if (raised) { if (P.y1 - W.foot > 1.4 && len > 1.6) P.win(len / 2 - 0.45, W.foot + 0.35, len / 2 + 0.45, Math.min(P.y1 - 0.25, W.foot + 1.5), { frame: o.frame, glass: GLASS, bars: 1, sill: 0 }); return; }
    if (o.trimBrick) { P.brick(0, P.y0, len, 1.4, o.trimBrick, 3); P.brick(0, 1.4, 0.6, top, o.trimBrick, 4); P.brick(len - 0.6, 1.4, len, top, o.trimBrick, 5); }
    else { P.r(0, P.y0, len, 1.2, '#8f6a5c'); }
    const m = n(len - 1.2, o.pitch);
    for (let y = 1.8, f = 0; y + 1.9 < top - 0.6; y += 3.6, f++) {
      if (o.band) P.r(0.6, y - 0.45, len - 0.6, y - 0.3, o.band);
      for (let k = 0; k < m; k++) {
        const x = 0.6 + ((k + 0.5) * (len - 1.2)) / m;
        P.win(x - 0.6, y, x + 0.6, y + 1.9, { frame: o.frame, glass: GLASS, T: true, sill: 0.08 });
        if (o.trimBrick) P.brick(x - 0.78, y + 1.9, x + 0.78, y + 2.25, o.trimBrick, k);
        else if (o.band) P.r(x - 0.75, y + 1.9, x + 0.75, y + 2.1, o.band);
      }
    }
    if (o.trimBrick) P.brick(0, top - 0.5, len, top, o.trimBrick, 6); else P.r(0, top - 0.5, len, top, o.band || '#f2ede2');
    if (P.y1 > top + 2 && len < 16) {                                      // the gable: a pair of arched windows
      for (const f of [0.38, 0.62]) { const x = len * f, y = top + 0.8; P.r(x - 0.4, y, x + 0.4, y + 1.4, GLASS); P.arc(x, y + 1.4, 0.4, GLASS, Math.PI, Math.PI * 2); }
    }
  };
}
const P19 = nouveau({ wall: '#f1eee6', trimBrick: [168, 84, 64], frame: '#f6f3ec', pitch: 2.8 });
const N26 = nouveau({ brick: BRICK, band: '#efe9de', frame: '#f6f3ec', pitch: 2.6 });
const L20 = nouveau({ brick: BRICK, band: '#d9cdb8', frame: '#6f9a78', pitch: 2.5, glassWing: (W) => W.mid[0] < 3051 && W.peak < 16 });

// Kuninga 25: cream, Café Grand's arched windows, white surrounds, the green sign at the corner
function victoria(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 1.6;
  P.r(0, P.y0, len, P.y1, '#ece3cc'); P.weather(0, P.y0, len, P.y1, 0.1, 338);
  if (raised) { if (P.y1 - W.foot > 1.4 && len > 1.6) P.win(len / 2 - 0.5, W.foot + 0.35, len / 2 + 0.5, Math.min(P.y1 - 0.25, W.foot + 1.6), { frame: '#f6f3ec', glass: GLASS, bars: 1, sill: 0 }); return; }
  P.r(0, P.y0, len, 0.8, '#b3a892');
  const m = n(len - 1.0, 2.9);
  for (let k = 0; k < m; k++) {
    const x = 0.5 + ((k + 0.5) * (len - 1.0)) / m;
    P.r(x - 0.95, 0.8, x + 0.95, 3.6, '#f6f3ec'); P.arc(x, 3.6, 0.95, '#f6f3ec', Math.PI, Math.PI * 2);
    P.r(x - 0.8, 0.9, x + 0.8, 3.6, '#55636e'); P.arc(x, 3.6, 0.8, '#55636e', Math.PI, Math.PI * 2);
    P.r(x - 0.02, 0.9, x + 0.02, 4.3, '#f6f3ec'); P.r(x - 0.8, 2.6, x + 0.8, 2.66, '#f6f3ec');
    for (let y = 6.0; y + 1.7 < top - 0.6; y += 3.4) P.win(x - 0.6, y, x + 0.6, y + 1.7, { frame: '#f6f3ec', glass: GLASS, T: true, surround: 0.14, sc: '#faf8f2', sill: 0.1 });
  }
  P.r(0, 5.0, len, 5.25, '#faf8f2');
  P.r(0, top - 0.6, len, top, '#faf8f2');
  if (W.nx > 0.9 && len > 20) { P.r(len - 4.6, 4.2, len - 0.8, 4.9, '#5f8f6a'); P.text('Café Grand', len - 2.7, 4.55, 0.45, '#f3efe2', 'italic 700 %px Georgia, serif'); }
}

// the mural wall by Kuninga 23: white with a yellow and blue sea picture
function muralWall(P, W) {
  const len = W.len;
  P.r(0, P.y0, len, P.y1, '#eeeae2'); P.weather(0, P.y0, len, P.y1, 0.15, 409);
  if (W.foot > 1.6) return;
  if (len > 12) { sea(P, 0.5, len - 0.5, 0.8, Math.min(P.y1, W.eaves) - 1.0, 3); P.r(0.5, 0.8, len * 0.35, 3.0, 'rgba(233,203,110,0.55)'); }
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z);
  // the domed kiosk at the Kuninga corner: white octagon, cornice, copper dome, finial
  const x = 3089.5, z = 2239.5, g = h(x, z);
  K.post(x, z, g - 0.2, g + 0.5, 2.0, 0xb9b3a8, 8);
  K.post(x, z, g + 0.5, g + 3.3, 1.85, 0xf1eee6, 8);
  K.post(x, z, g + 3.3, g + 3.6, 2.15, 0xe2ddd3, 8);
  K.post(x, z, g + 3.6, g + 4.5, 1.9, 0xa0705a, 8, 1.4);
  K.post(x, z, g + 4.5, g + 5.4, 1.4, 0xa0705a, 8, 0.2);
  K.post(x, z, g + 5.4, g + 6.0, 0.06, 0x8f8a7f, 5);
  for (let k = 0; k < 8; k += 2) { const a = (k / 8) * Math.PI * 2 + Math.PI / 8; K.box(x + Math.cos(a) * 1.86, z + Math.sin(a) * 1.86, g + 0.9, g + 2.7, 0.9, 0.04, -a + Math.PI / 2, 0x55636e, 0x55636e); }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 600; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const F = (name, sec, base, x, z, r, only) => ({ name, sec, base, at: [x, z], r, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only }] });
const SITES = [
  { name: 'louna east', ppm: 13, at: [3030, 2265], need: [[3013, 2238], [3060, 2245], [2973, 2315]], build: parts, fronts: [
    F('puhavaimu 17', '5_4', 336, 3013, 2238, 26, p17),
    F('puhavaimu 19', '5_4', 325, 3016, 2306, 22, P19),
    F('nikolai 26', '5_4', 314, 2973, 2315, 26, N26),
    F('louna 20', '6_4', 411, 3057, 2242, 27, L20),
  ] },
  { name: 'kuninga 25', ppm: 13, at: [3080, 2215], need: [[3081, 2202], [3076, 2219]], fronts: [
    F('kuninga 25', '6_4', 338, 3081, 2202, 16, victoria),
    F('kuninga mural', '6_4', 409, 3076, 2219, 15, muralWall),
  ] },
];

export function createLounaEast(scene, world, { shadows = true } = {}) {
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
