// The Kuursaal on Mere pst (Martin, 8 Dec 2026, kaardista of the beach front), from his Street View shots (Sept 2023)
// and the Land Board's oblique air photos (measured, never pasted):
//   - along Mere pst, from the north-west: the sage-green pavilion with the old grey brick showing through its plaster
//     under the north wing's fretwork gable; the Tanker veranda (white lattice rails, white posts, mauve curtains and
//     the pale lilac valance with TANKER on it) with the yellow boarded upper storey over it; the sage-green corner
//     pavilion with its arched door, the KUURSAAL board, the balustrades and globe lamps, under the hall's gable;
//   - the hall to the lawn: weathered pale boards, a dozen tall brown-framed windows, the big KUURSAAL board;
//   - the north wing's long side: pale boards, two rows of windows; the gables pale yellow with white fretwork and
//     a white spire on the two to the street.
// Walls are painted a wall at a time through skinHouses, the pavilions' cornices, balustrades, globe lamps, the
// veranda's roof edge and the spires in one plain-colour mesh, when the car comes within 420 m. (Window counts
// on the walls no shot shows are guessed.)
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { skinHouses } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';
import { DRIVE_IN } from '../../city.js';

// (for tools/prn/roadfronts.py, which leaves out the blocks hand-made places paint: base: 212)
const GLASS = '#55657a';
const SAGE = '#a9c79a', SAGE2 = '#98b98a', SAGE3 = '#86a678', TRIM = '#f5f2ea', BROWN = '#6f5646', PALE = [224, 224, 214], YEL = [236, 228, 190];
const n = (len, pitch) => Math.max(1, Math.round(len / pitch));

// Mere pst's front runs from the north-west corner to the south-east: where along it a wall's x is
const O = [2558.3, 3010.6], U = [0.81, 0.59], NF = [-0.59, 0.81];
const along = (W) => (W.a[0] - O[0]) * U[0] + (W.a[1] - O[1]) * U[1];
const facing = (W, v) => W.nx * v[0] + W.nz * v[1] > 0.96;

// ------------------------------------------------------------------------------------------------ painters
function pane(P, x0, y0, x1, y1, frame = BROWN) {
  P.win(x0, y0, x1, y1, { frame, glass: GLASS, bars: 1, rails: 2, fw: 0.08, surround: 0.1, sc: '#e9e6dc', sill: 0.08 });
}
// pale boards with a row of tall brown-framed windows (and a second row where the wall is high enough)
function boarded(P, W, rgb = PALE, pitch = 2.6) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  P.boards(0, P.y0, len, P.y1, rgb, 0.16);
  P.weather(0, P.y0, len, P.y1, 0.25, Math.round(W.mid[0]));
  P.r(0, P.y0, len, 0.45, '#a9a69c');
  P.r(0, 0, 0.16, top, TRIM); P.r(len - 0.16, 0, len, top, TRIM);
  if (W.foot > 1.2 || len < 2) return;
  const m = n(len - 0.8, pitch);
  for (let k = 0; k < m; k++) { const x = 0.4 + ((k + 0.5) * (len - 0.8)) / m; if (top > 3.4) pane(P, x - 0.6, 0.9, x + 0.6, Math.min(3.2, top - 0.5)); if (top > 6.6) pane(P, x - 0.45, 4.3, x + 0.45, Math.min(5.6, top - 0.6)); }
}
// a sage plaster pavilion between x0 and x1 up to `h`, its door in the middle (arched or square)
function pavilion(P, x0, x1, h, arched) {
  const w = x1 - x0, c = (x0 + x1) / 2;
  P.r(x0, P.y0, x1, h, SAGE);
  P.r(x0, P.y0, x1, 0.4, SAGE3);
  for (const x of [x0, x0 + w * 0.3, x1 - w * 0.3 - 0.35, x1 - 0.35]) P.r(x, 0.4, x + 0.35, h - 0.9, SAGE2);     // pilasters
  P.r(x0, h - 1.55, x1, h - 1.4, BROWN); P.r(x0, h - 1.15, x1, h - 1.02, BROWN);                           // the cornice's two lines
  P.r(x0, h - 0.3, x1, h, SAGE2);
  for (const x of [x0 + w * 0.15, x1 - w * 0.15]) pane(P, x - 0.85, 1.0, x + 0.85, 3.0, '#f1efe8');
  if (DRIVE_IN && arched) return;                                                    // (its doors stand open: halls/kuur.json cuts them into this wall and sets its own frames)
  if (arched) {
    P.r(c - 0.95, 0, c + 0.95, 2.5, '#7d6a5c'); P.arc(c, 2.5, 0.95, '#3f4650', Math.PI, Math.PI * 2);
    for (let k = 1; k < 6; k++) { const a = Math.PI + (k / 6) * Math.PI; P.line(c, 2.5, c + Math.cos(a) * 0.95, 2.5 - Math.sin(a) * 0.95, '#efece4', 0.05); }
    P.r(c - 0.95, 2.45, c + 0.95, 2.55, '#efece4');
    P.r(c - 0.02, 0, c + 0.02, 2.45, '#5b4c41');
    for (const s of [-1, 1]) { P.r(c - 0.8 + (s > 0 ? 0.85 : 0), 0.3, c - 0.1 + (s > 0 ? 0.85 : 0), 1.1, '#6b5a4d'); P.r(c - 0.8 + (s > 0 ? 0.85 : 0), 1.3, c - 0.1 + (s > 0 ? 0.85 : 0), 2.2, '#6b5a4d'); }
    for (const s of [-1, 1]) { const x = c + s * 1.75; P.poly([[x - 0.35, 2.4], [x, 2.75], [x + 0.35, 2.4]], '#8a6a52'); P.r(x - 0.32, 1.55, x + 0.32, 2.4, '#8a6a52'); P.r(x - 0.24, 1.65, x + 0.24, 2.3, '#e4ddc9'); }
    P.r(c - 1.9, h - 2.7, c + 1.9, h - 1.85, '#6b6a3e'); P.text('KUURSAAL', c, h - 2.25, 0.5, '#e8d58c', '700 %px Georgia, serif');
  } else {
    if (!DRIVE_IN) { P.r(c - 0.9, 0, c + 0.9, 2.6, '#2b2e33'); P.r(c - 0.75, 1.3, c - 0.1, 2.3, '#6b7078'); P.r(c + 0.1, 1.3, c + 0.75, 2.3, '#6b7078'); P.r(c - 1.1, 2.6, c + 1.1, 3.1, SAGE3); }
    P.brick(c - 2.0, h - 3.0, c + 2.0, h - 0.4, [154, 150, 142], 212);              // the old brick where the plaster fell off
    for (const [x, y] of [[x0 + 0.8, 1.6], [x0 + w * 0.25, 0.8], [x1 - 1.2, 1.1], [x1 - w * 0.33, 3.4]]) P.r(x, y, x + 0.6, y + 0.9, '#c9cbbf');
    P.r(x1 - 2.2, 2.0, x1 - 1.6, 2.9, '#2d3034');                                    // the plaque
  }
}
// the Tanker veranda between x0 and x1: posts, lattice rail, curtains, the valance, its roof edge; the boarded storey over it
function veranda(P, x0, x1, top) {
  P.grad(x0, P.y0, x1, 3.3, '#5c5058', '#3e353b');
  const m = n(x1 - x0, 3.1);
  for (let k = 0; k < m; k++) {
    const a = x0 + ((x1 - x0) * k) / m, b = x0 + ((x1 - x0) * (k + 1)) / m;
    P.r(a + 0.2, 1.0, a + 0.75, 2.55, '#b293ad'); P.r(b - 0.75, 1.0, b - 0.2, 2.55, '#b293ad');   // curtains drawn to the posts
    P.win(a + 0.9, 1.1, b - 0.9, 2.3, { frame: '#e9e4dc', glass: '#7f8b98', bars: 2, rails: 1, fw: 0.05, sill: 0 });                                                     // the windows inside
    P.r(a + 0.1, 0.12, b - 0.1, 0.2, '#f4f2ee'); P.r(a + 0.1, 0.92, b - 0.1, 1.0, '#f4f2ee');
    for (let x = a + 0.1; x < b - 0.4; x += 0.55) { P.line(x, 0.2, x + 0.55, 0.92, '#f4f2ee', 0.05); P.line(x + 0.55, 0.2, x, 0.92, '#f4f2ee', 0.05); }
    P.r(a - 0.09, P.y0, a + 0.09, 3.0, '#f6f4ef');
  }
  P.r(x1 - 0.09, P.y0, x1 + 0.09, 3.0, '#f6f4ef');
  P.r(x0, 2.55, x1, 3.05, '#e3d3e1');
  for (let x = x0 + 1.4; x < x1 - 0.8; x += 2.9) P.text('TANKER', x, 2.8, 0.3, '#6e4f6a', '700 %px Georgia, serif');
  P.r(x0, 3.05, x1, 3.3, '#f4f2ee');
  P.r(x0, 3.3, x1, Math.max(top, 3.9), '#9aa2a8'); for (let x = x0; x < x1; x += 0.5) P.r(x, 3.3, x + 0.03, Math.max(top, 3.9), '#868e94');
}
// the veranda's boarded upper storey, set back over it
function upper(P, W) {
  const len = W.len;
  P.boards(0, P.y0, len, P.y1, YEL, 0.15);
  P.weather(0, P.y0, len, P.y1, 0.2, 2576);
  P.r(0, W.eaves - 0.3, len, W.eaves, TRIM);
  for (let k = 0, q = n(len, 2.9); k < q; k++) { const x = ((k + 0.5) * len) / q; pane(P, x - 0.5, W.foot + 0.4, x + 0.5, Math.min(W.foot + 1.75, W.eaves - 0.35)); }
}
// the walls to Mere pst
function street(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), s0 = along(W);
  if (W.foot > 1.2 && W.peak - W.foot < 3) return upper(P, W);
  if (W.foot > 1.2) return gable(P, W);
  P.boards(0, P.y0, len, P.y1, YEL, 0.15);
  const seg = (a, b, f) => { const x0 = Math.max(0, a - s0), x1 = Math.min(len, b - s0); if (x1 - x0 > 0.5) f(x0, x1); };
  const hi = (x0, x1) => W.topAt((x0 + x1) / 2);
  seg(-1, 14.9, (x0, x1) => pavilion(P, x0, x1, hi(x0, x1), false));
  seg(14.9, 49.6, (x0, x1) => veranda(P, x0, x1, hi(x0, x1)));
  seg(49.6, 62, (x0, x1) => pavilion(P, x0, x1, hi(x0, x1), true));
}
// a gable: pale yellow upright boards, the white barge boards along the roof line, white fretwork under the apex
function gable(P, W) {
  const len = W.len;
  P.boards(0, P.y0, len, P.y1, YEL, 0.14, true);
  P.weather(0, P.y0, len, P.y1, 0.2, Math.round(W.mid[1]));
  let xp = 0, yp = -1e9;
  for (let x = 0; x <= len; x += 0.25) { const y = W.topAt(Math.min(len - 0.01, x)); P.r(x, y - 0.42, x + 0.26, y + 0.2, TRIM); if (y > yp) { yp = y; xp = x; } }
  if (W.peak - W.foot > 4 && W.peak > 11) {
    const R = Math.min(2.2, (W.peak - W.foot) * 0.3);
    // the lace: a white triangle under the apex, pierced with rings and leaves
    const sl = (W.peak - W.foot) / Math.max(1, Math.min(xp, len - xp)), H = R * 1.15;
    P.poly([[xp, yp - 0.3], [xp - (H / sl) * 1.0, yp - 0.3 - H], [xp + (H / sl) * 1.0, yp - 0.3 - H]], TRIM);
    for (let k = -3; k <= 3; k++) for (let j = 0; j < 2; j++) {
      const cx = xp + k * H * 0.32 / sl * 1.6, cy = yp - 0.3 - H * (0.42 + j * 0.36);
      if (Math.abs(cx - xp) > (yp - 0.3 - cy) / sl - 0.15) continue;
      P.arc(cx, cy, H * 0.11, '#dcd3b0'); P.arc(cx, cy, H * 0.05, TRIM);
    }
    P.r(xp - 0.08, yp - R * 1.6, xp + 0.08, yp, TRIM);
    P.r(xp - (H / sl), yp - 0.3 - H - 0.12, xp + (H / sl), yp - 0.3 - H, TRIM);
    P.win(xp - 0.45, yp - R * 1.6 - 2.0, xp + 0.45, yp - R * 1.6 - 0.6, { frame: TRIM, glass: GLASS, bars: 1, rails: 1, sill: 0.06 });
  }
}
// the hall to the lawn: weathered pale boards, a dozen tall windows, its board, doors at the north end
function hall(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves);
  if (W.foot > 1.2) return gable(P, W);
  P.boards(0, P.y0, len, P.y1, PALE, 0.16);
  P.weather(0, P.y0, len, P.y1, 0.35, 1212);
  P.r(0, P.y0, len, 0.5, '#a9a69c');
  P.r(0, top - 0.35, len, top, TRIM);
  const m = n(len - 3, 2.75);
  for (let k = 0; k < m; k++) {
    const x = 0.6 + ((k + 0.5) * (len - 4.2)) / m;
    pane(P, x - 0.62, 0.95, x + 0.62, Math.min(3.45, top - 0.9));
  }
  for (const x of DRIVE_IN ? [] : [len - 3.1, len - 1.2]) P.door(x - 0.5, x + 0.5, 2.3, '#8a6c58', { frame: '#e9e6dc', panels: 2, light: 0 });
  if (len > 20) {
    P.r(1.2, top - 1.85, 13.2, top - 0.45, '#7d8a63'); P.r(1.35, top - 1.72, 13.05, top - 0.58, '#ece4cc');
    P.text('KUURSAAL', 7.2, top - 0.98, 0.78, '#7e5a46', '700 %px Georgia, serif');
    P.text('EESTI SUURIM KÕRTS', 7.2, top - 1.5, 0.26, '#6f6a55', '700 %px Arial, sans-serif');
  }
}
function wall(P, W) {
  if (facing(W, NF)) return street(P, W);
  if (facing(W, [0.81, 0.59]) && W.mid[1] > 3014) return hall(P, W);
  if (W.foot > 1.2 && W.peak - W.foot > 3) return gable(P, W);
  return boarded(P, W, W.mid[0] < 2585 ? PALE : YEL);
}

// ------------------------------------------------------------------------------------------------ parts
function* parts(world, group, shadows) {
  const K = shapes(), h = (x, z) => world.heightAt(x, z), yaw = Math.atan2(-U[1], U[0]);
  const at = (s, out) => [O[0] + U[0] * s + NF[0] * out, O[1] + U[1] * s + NF[1] * out];
  // (heights as the map's block has them: the pavilions' fronts to 7.7 m, the veranda's to 6.1 m)
  // the pavilions: a cornice along each, balustrades between the globe lamps on the corner pavilion's top
  for (const [s0, s1, y] of [[0, 14.9, 7.7], [49.6, 61.0, 7.7]]) {
    const [x, z] = at((s0 + s1) / 2, 0.2);
    K.box(x, z, y - 1.55, y - 1.35, s1 - s0 + 0.3, 0.5, yaw, 0xe9e6dc);
    K.box(x, z, y - 0.3, y, s1 - s0 + 0.2, 0.42, yaw, 0x98b98a);
    for (const s of [s0 + 0.3, s1 - 0.3]) { const [px, pz] = at(s, 0.25); K.post(px, pz, y, y + 0.35, 0.06, 0x8f8a7f, 5); K.post(px, pz, y + 0.35, y + 0.62, 0.05, 0xf4f2ec, 6, 0.27); K.post(px, pz, y + 0.62, y + 0.9, 0.27, 0xf4f2ec, 6, 0.05); }
  }
  for (const [a, b] of [[50.4, 53.8], [56.8, 60.2]]) {
    const y = 7.7, [x, z] = at((a + b) / 2, 0.25);
    K.box(x, z, y + 0.62, y + 0.72, b - a, 0.2, yaw, 0xf4f2ec);
    for (let s = a + 0.1; s < b; s += 0.24) { const [px, pz] = at(s, 0.25); K.post(px, pz, y, y + 0.62, 0.045, 0xf4f2ec, 4, 0.03); }
  }
  yield;
  // the veranda's roof edge
  { const [x, z] = at(32.2, 0.55), g = Math.max(h(...at(20, 1)), h(...at(45, 1))); K.box(x, z, g + 3.3, g + 3.45, 34.6, 1.1, yaw, 0x9aa2a8); }
  // the spires on the two gables to the street
  for (const [x, z, y] of [[2567.1, 3011.2, 16.0], [2605.8, 3039.0, 13.6]]) { K.post(x, z, y - 0.2, y + 3.6, 0.06, 0xf4f2ec, 5, 0.03); K.post(x, z, y + 0.4, y + 0.75, 0.16, 0xf4f2ec, 6, 0.02); }
  yield;
  const mesh = K.mesh(shadows);
  if (mesh) { mesh.userData.within = 600; group.add(mesh); }
}

// ------------------------------------------------------------------------------------------------ the place
const SITE = { name: 'kuursaal', ppm: 15, at: [2596, 3015], need: [[2560, 2985], [2628, 3040]] };
const FRONTS = [{ name: 'kuursaal', sec: '5_5', base: 212, at: [2594, 3012], r: 52, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: wall }] }];

export function createKuursaal(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - SITE.at[0], car.z - SITE.at[1]) > 420 || !world.ready(...SITE.at) || !SITE.need.every((q) => world.ready(...q))) return;
      built = true;
      const group = still(new THREE.Group());
      scene.add(group);
      skinHouses(world, group, FRONTS, { label: 'prn kuursaal', shadows, ppm: SITE.ppm, far: SITE.ppm });
      jobs.add(function* () { yield* parts(world, group, shadows); }, 'prn kuursaal parts');
    },
  };
}
