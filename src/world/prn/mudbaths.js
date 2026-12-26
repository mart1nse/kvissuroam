// The Pärnu Mud Baths (Mudaravila, 1927) and its garden, and Suve Steffani across the car park (Martin, 6 Dec 2026:
// "rework the mudaravila. add a bunch of photorealism. detail the road infront of it aswell with the sidewalks + kerbs
// + flowers and greeney ... also detail the suve steffani next to the mudaravlia", from his Street View shots of Sept
// 2023). The map's own blocks keep their shape (LOD2 base -862 and Steffani's 190 + its roof 383) and get:
//   - the old house: pale peach walls with cream pilasters and white six-pane windows on every side, the two end
//     pavilions with four columns, a niche, round medallions and a pediment, the centre with six Ionic columns on
//     steps under an entablature and a pediment with its lunette and fan, the cream drum with its small windows and
//     the grey dome; roofs light grey metal;
//   - the garden in the loop of Supeluse in front: granite kerbs, borders of pink begonias and silver dusty miller
//     along every kerb, lawns, the round bed with the bust in the middle, white globe lamps with hanging flower
//     baskets; outside the loop a kerbed pavement, a flower strip and lawns up to the house, the paved forecourt;
//   - Suve Steffani: the pavilion's dark green roofs, its veranda all round with red posts, the white and green
//     lattice fence with the Italian ovals, glass above, the green scalloped awning, lanterns and the sun sign.
// Pastel takes of the real colours (the project's rule): the peach, pinks, reds and greens are softened.
// Each part builds itself in steps through the work queue when the car comes within 450 m (the garden's ground is
// cut into cells in steps of its own, `jobs.late()`).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours, grassTex, paverTex } from '../streetkit.js';
import { kit, BAYS } from './beach.js';
import { PRN_PREVIEW } from '../../city.js';
import { askPage, bakedPage, pageMaterial } from './blend.js';
import { layMud, layGarden, mudCut, mudGround, mudSolids } from './mudfine.js';
import { standUp } from '../stone3d.js';

const SQ = '5_6', SQX = 2400, SQZ = 3040;
const PEACH = 0xefcfb9, CREAM = 0xf5ecdd, WHITE = 0xf7f4ee, ROOF = 0xc7ced5, DOME = 0xbfc8d0, STONE = 0xe9e3d8;
const G = 1.9;                                                    // the old house's floor (the map's ground there)
const U = [0.85, 0.52], N = [0.52, -0.85], B = [-0.52, 0.85], W = [-0.85, -0.52], E = [0.85, 0.52];
const YAW = Math.atan2(-U[1], U[0]);
const at = (p, s, t) => [p[0] + U[0] * s + N[0] * t, p[1] + U[1] * s + N[1] * t];

// ---- walls and roofs in their colours (the survey's and beach.js's old entries are overruled within reach)
export function mudWalls(walls) {
  const old = { wall: PEACH, roof: ROOF, reach: 26, plain: true, ...(PRN_PREVIEW && { cut: mudCut }) };
  addHouseColours(walls, SQ, SQX, SQZ, [
    ...[[2700, 3088], [2722, 3090], [2737, 3092], [2752, 3112], [2740, 3127], [2725, 3118], [2710, 3115], [2690, 3110], [2681, 3120], [2755, 3108], [2710, 3080]]
      .map(([x, z]) => ({ base: -862, x, z, ...old })),
    { base: 190, x: 2792, z: 3150, wall: 0xb98a78, roof: 0x5b7a6d, reach: 14, plain: true },
    { base: 383, x: 2798, z: 3144, wall: 0x5b7a6d, roof: 0x5b7a6d, reach: 14, plain: true },
  ]);
}

// ---- painted bays: [width, height, base colour, draw, pixels a metre]
const P2 = '#efcfb9', CR = '#f5ecdd', WH = '#fbf9f4', GL = '#5b6c80', SH = '#d9b9a3';
Object.assign(BAYS, {
  // a bay of the wings: cream pilasters, a white six-pane window with a cream surround, plinth and cornice
  mw: [3.4, 4.6, P2, (P) => {
    P.weather(0, 0, 3.4, 4.6, 0.25, 7);
    P.r(0, 0, 3.4, 0.62, '#e6d7c4'); P.r(0, 0.6, 3.4, 0.66, '#d8c6b2');
    P.r(0, 0, 0.32, 4.6, CR); P.r(3.08, 0, 3.4, 4.6, CR);
    P.win(1.02, 1.25, 2.38, 3.35, { frame: WH, glass: GL, bars: 1, rails: 2, fw: 0.07, surround: 0.1, sc: CR, sill: 0.08 });
    P.r(0, 4.05, 3.4, 4.6, CR); P.r(0, 4.0, 3.4, 4.06, '#e2d2bf');
  }, 34],
  // an end pavilion's front: a white niche with an urn between round medallions
  mp: [8.5, 4.6, P2, (P) => {
    P.weather(0, 0, 8.5, 4.6, 0.2, 3);
    P.r(0, 0, 8.5, 0.62, '#e6d7c4');
    P.r(3.45, 0.62, 5.05, 2.9, CR); P.arc(4.25, 2.9, 0.8, CR, Math.PI, Math.PI * 2);
    P.grad(3.62, 0.62, 4.88, 2.9, '#d9cbb8', '#efe4d3'); P.arc(4.25, 2.9, 0.63, '#ddd0be', Math.PI, Math.PI * 2);
    P.r(3.95, 0.62, 4.55, 0.95, '#f3efe8'); P.arc(4.25, 1.2, 0.33, '#f3efe8');       // the urn
    for (const s of [1.9, 6.6]) { P.arc(s, 3.25, 0.48, CR); P.arc(s, 3.25, 0.36, '#f7f1e6'); }
    P.r(0, 4.05, 8.5, 4.6, CR);
  }, 34],
  // a pavilion's pediment: cream with a white relief of figures in an oval
  mpp: [8.9, 2.3, '#f3e9da', (P) => {
    P.poly([[0, 0], [8.9, 0], [4.45, 2.3]], '#f7f2e9'); P.poly([[0.45, 0.18], [8.45, 0.18], [4.45, 2.08]], '#f1e6d5');
    P.c.save(); P.c.fillStyle = '#fbf8f2'; P.c.beginPath(); P.c.ellipse(4.45 * P.ppm, (2.3 - 0.85) * P.ppm, 0.85 * P.ppm, 0.55 * P.ppm, 0, 0, 7); P.c.fill(); P.c.restore();
    P.arc(4.2, 0.95, 0.12, '#e6dccd'); P.r(4.05, 0.5, 4.35, 0.85, '#e6dccd'); P.arc(4.75, 0.9, 0.11, '#e6dccd'); P.r(4.62, 0.5, 4.9, 0.8, '#e6dccd');
  }, 34],
  // the centre behind the columns: the two tall arches at the ends, three arched windows and the door between
  mc: [17.1, 7.6, P2, (P) => {
    P.weather(0, 0, 17.1, 7.6, 0.2, 11);
    P.r(0, 0, 17.1, 0.6, '#e6d7c4');
    for (const s of [1.85, 15.25]) {
      P.r(s - 1.3, 0, s + 1.3, 5.2, CR); P.arc(s, 5.2, 1.3, CR, Math.PI, Math.PI * 2);
      P.grad(s - 1.08, 0, s + 1.08, 5.2, '#cdb8a6', '#e8d9c8'); P.arc(s, 5.2, 1.08, '#cdb8a6', Math.PI, Math.PI * 2);
    }
    for (const s of [5.35, 8.55, 11.75]) {
      const door = s === 8.55, y0 = door ? 0.6 : 0.95;
      P.r(s - 0.95, y0 - 0.1, s + 0.95, 4.6, CR); P.arc(s, 4.6, 0.95, CR, Math.PI, Math.PI * 2);
      P.grad(s - 0.78, y0, s + 0.78, 4.6, '#4f6176', '#6d8196'); P.arc(s, 4.6, 0.78, '#56687c', Math.PI, Math.PI * 2);
      P.r(s - 0.04, y0, s + 0.04, 5.3, WH); for (const y of [y0 + 1.2, y0 + 2.4, 4.6]) P.r(s - 0.78, y - 0.03, s + 0.78, y + 0.03, WH);
      P.line(s, 4.6, s - 0.55, 5.15, WH, 0.05); P.line(s, 4.6, s + 0.55, 5.15, WH, 0.05);
    }
    for (const s of [3.6, 13.5]) { P.arc(s, 6.4, 0.42, CR); P.arc(s, 6.4, 0.3, '#f7f1e6'); }
    P.r(0, 7.0, 17.1, 7.6, CR);
  }, 30],
  // the centre's pediment: a white border, the lunette window with its fan of white rays
  mcp: [15.8, 2.7, '#f3e6d1', (P) => {
    P.poly([[0, 0], [15.8, 0], [7.9, 2.7]], '#f8f3ea'); P.poly([[0.6, 0.2], [15.2, 0.2], [7.9, 2.47]], '#f3e4cc');
    for (let k = 0; k <= 12; k++) { const a = Math.PI * (k / 12); P.c.save(); P.c.translate(7.9 * P.ppm, (2.7 - 0.25) * P.ppm); P.c.rotate(-a); P.c.fillStyle = '#fbf8f2'; P.c.fillRect(0.95 * P.ppm, -0.09 * P.ppm, 0.95 * P.ppm, 0.18 * P.ppm); P.c.restore(); }
    P.arc(7.9, 0.25, 0.98, '#fbf8f2', Math.PI, Math.PI * 2); P.arc(7.9, 0.25, 0.85, '#5b6c80', Math.PI, Math.PI * 2);
    for (let k = 1; k < 4; k++) P.line(7.9, 0.25, 7.9 - Math.cos(k * Math.PI / 4) * 0.85, 0.25 + Math.sin(k * Math.PI / 4) * 0.85, WH, 0.05);
    P.r(7.0, 0.2, 8.8, 0.25, WH);
  }, 30],
  // the drum under the dome: small windows between round blanks
  md: [6.2, 4.2, '#f3e6d1', (P) => {
    P.r(0, 0, 6.2, 0.35, '#e3d4bf'); P.r(0, 3.75, 6.2, 4.2, '#f8f3ea');
    for (const s of [2.05, 2.75, 3.45, 4.15]) P.win(s - 0.24, 1.6, s + 0.24, 2.35, { frame: WH, glass: GL, bars: 1, fw: 0.05, sill: 0.04, sc: '#f8f3ea' });
    for (const s of [0.9, 5.3]) { P.arc(s, 2.0, 0.42, '#f8f3ea'); P.arc(s, 2.0, 0.32, '#ece1cf'); }
  }, 30],
  // Steffani's veranda: the lattice fence below (white posts, green diagonal laths, an Italian oval), glass above
  // between red posts, the green scalloped awning at the top
  vs: [2.4, 2.95, '#3f4a48', (P) => {
    P.r(0, 0, 2.4, 0.08, '#5d4a40');
    P.r(0, 0.08, 2.4, 0.95, '#dfe8de');
    P.c.save(); P.c.beginPath(); P.c.rect(0, (2.95 - 0.95) * P.ppm, 2.4 * P.ppm, 0.87 * P.ppm); P.c.clip();
    for (let s = -1; s < 3.4; s += 0.22) { P.line(s, 0.08, s + 0.87, 0.95, '#6f957e', 0.045); P.line(s + 0.87, 0.08, s, 0.95, '#6f957e', 0.045); }
    P.c.restore();
    P.r(0, 0.9, 2.4, 1.02, '#f1f3ee'); P.r(0, 0.08, 0.12, 1.0, '#f1f3ee'); P.r(2.28, 0.08, 2.4, 1.0, '#f1f3ee');
    P.c.save(); P.c.fillStyle = '#f4f4f0'; P.c.beginPath(); P.c.ellipse(1.2 * P.ppm, (2.95 - 0.52) * P.ppm, 0.3 * P.ppm, 0.2 * P.ppm, 0, 0, 7); P.c.fill();
    P.c.fillStyle = '#7fae86'; P.c.fillRect((1.2 - 0.27) * P.ppm, (2.95 - 0.7) * P.ppm, 0.18 * P.ppm, 0.36 * P.ppm);
    P.c.fillStyle = '#d67a72'; P.c.fillRect((1.2 + 0.09) * P.ppm, (2.95 - 0.7) * P.ppm, 0.18 * P.ppm, 0.36 * P.ppm); P.c.restore();
    P.grad(0.1, 1.02, 2.3, 2.45, '#4a5a5c', '#7d7563');
    P.r(0.55, 1.4, 0.75, 1.6, '#f6cf8c'); P.r(1.65, 1.4, 1.85, 1.6, '#f6cf8c');           // lamps inside
    P.r(0, 1.0, 0.15, 2.6, '#bf6a62'); P.r(2.25, 1.0, 2.4, 2.6, '#bf6a62'); P.r(0, 1.7, 2.4, 1.76, '#bf6a62');
    P.r(0, 2.45, 2.4, 2.95, '#5f8a72'); P.r(0, 2.88, 2.4, 2.95, '#527a64');
    for (let k = 0; k < 6; k++) { P.arc(0.2 + k * 0.4, 2.45, 0.2, '#5f8a72', 0, Math.PI); P.arc(0.2 + k * 0.4, 2.47, 0.08, '#e9e3cf'); }
  }, 40],
  // the sign on the roof: STEFFANI under a yellow sun
  sg: [5.2, 1.9, '#f7f4ee', (P) => {
    P.arc(0.95, 1.25, 0.6, '#f2c15c'); for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; P.line(0.95 + Math.cos(a) * 0.55, 1.25 + Math.sin(a) * 0.55, 0.95 + Math.cos(a) * 0.85, 1.25 + Math.sin(a) * 0.85, '#efa94f', 0.09); }
    P.text('Suve', 0.95, 1.25, 0.32, '#c4574e', 'italic 700 %px Georgia, serif');
    P.r(0.25, 0.08, 5.05, 0.92, '#5f8a72'); P.r(0.33, 0.14, 4.97, 0.86, '#f4f1ea');
    P.text('STEFFANI', 2.65, 0.5, 0.62, '#c4574e', '900 %px Arial Black, Arial, sans-serif');
  }, 60],
});

// ------------------------------------------------------------------------------------------------ the old house
// a triangular gable piece standing on the wall line a..b moved `out` to n, `depth` deep back to the wall
function gable(K, a, b, n, out, y0, y1, depth, roofHex) {
  const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], pos = [];
  const P = (q, o, y) => [q[0] + n[0] * o, y, q[1] + n[1] * o];
  const fa = P(a, out, y0), fb = P(b, out, y0), fm = P(mid, out, y1), ba = P(a, out - depth, y0), bb = P(b, out - depth, y0), bm = P(mid, out - depth, y1);
  const tri = (p, q, r) => pos.push(...p, ...q, ...r);
  tri(fa, fb, fm); tri(fa, fm, bm); tri(fa, bm, ba); tri(fb, bb, bm); tri(fb, bm, fm); tri(fa, ba, bb); tri(fa, bb, fb);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  K.p.add(K.keep(g), roofHex, 0, 0, 0);
}

function* oldHouse(world, group, shadows) {
  // (the preview's house: the units of tools/prn/blender/mud.py, laid by mudfine.js)
  const page = PRN_PREVIEW ? yield* bakedPage('mud') : null;
  if (page) { yield* layMud(page, group, pageMaterial(page, { shine: shadows }), { shadows, phone: !shadows }); yield* world.addSolidsSteps(mudSolids()); return; }
  const K = kit(world, group, shadows), { p, face, bar } = K;
  // every wall of the old house: bays of windows under the cornice
  const WALLS = [
    [[2712.6, 3083.7], [2724.8, 3091.2], N], [[2739.4, 3100.2], [2751.6, 3107.6], N],
    [[2724.8, 3091.2], [2730.2, 3082.4], W], [[2739.4, 3100.2], [2744.8, 3091.4], E],
    [[2695.3, 3095.6], [2707.0, 3076.6], W], [[2686.8, 3098.6], [2690.4, 3092.6], W], [[2690.4, 3092.6], [2695.3, 3095.6], N],
    [[2678.9, 3111.4], [2682.4, 3105.7], W], [[2678.2, 3122.6], [2683.4, 3114.2], W],
    [[2751.2, 3125.0], [2760.6, 3109.6], E], [[2750.3, 3131.8], [2753.6, 3126.5], E], [[2746.8, 3139.9], [2751.4, 3132.4], E], [[2743.0, 3144.2], [2746.0, 3139.4], E],
    [[2733.0, 3138.0], [2746.2, 3116.4], W], [[2734.8, 3109.5], [2746.2, 3116.4], B], [[2717.2, 3136.4], [2733.1, 3110.6], E],
    [[2707.2, 3092.2], [2718.7, 3099.4], B], [[2702.6, 3127.4], [2718.5, 3101.7], W], [[2692.7, 3120.1], [2704.4, 3101.2], E],
    [[2733.9, 3140.0], [2740.8, 3144.2], B],
  ];
  for (const [a, b, n] of WALLS) { face(a, b, n, G, 'mw'); if (jobs.late()) yield; }
  yield;
  const col = (r0, r1, h) => K.keep(new THREE.CylinderGeometry(r0, r1, h, 12));
  // ionic column: base, shaft, capital with its volutes and the abacus
  function column(x, z, y, h, r, shaft) {
    p.box(r * 2.5, 0.28, r * 2.5, STONE, x, y + 0.14, z, YAW);
    p.add(shaft, WHITE, x, y + 0.28 + (h - 0.68) / 2, z);
    p.box(r * 2.6, 0.18, r * 1.9, WHITE, x, y + h - 0.31, z, YAW);
    for (const s of [-1, 1]) p.add(K.volute, WHITE, x + U[0] * s * r * 1.25, y + h - 0.32, z + U[1] * s * r * 1.25, YAW);
    p.box(r * 2.8, 0.13, r * 2.8, WHITE, x, y + h - 0.07, z, YAW);
    K.solids.push({ x, z, yaw: YAW, hx: r + 0.05, hz: r + 0.05, tall: h });
  }
  K.volute = K.keep(new THREE.CylinderGeometry(0.17, 0.17, 0.62, 10).rotateX(Math.PI / 2));
  // the two end pavilions: their fronts, four columns, the entablature and a pediment
  for (const [a, b] of [[[2707.0, 3076.6], [2714.3, 3081.0]], [[2753.2, 3105.0], [2760.6, 3109.6]]]) {
    face(a, b, N, G, 'mp');
    const c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], shaft = col(0.21, 0.24, 3.75), out = 1.35;
    for (const s of [-3.0, -1.75, 1.75, 3.0]) { const [x, z] = at(c, s, out); column(x, z, G, 4.4, 0.23, shaft); }
    bar(at(c, -4.45, 0), at(c, 4.45, 0), N, out / 2 + 0.15, G + 4.4, G + 4.85, out + 0.65, CREAM);
    bar(at(c, -4.45, 0), at(c, 4.45, 0), N, out + 0.45, G + 4.85, G + 4.97, 0.16, WHITE);
    gable(K, at(c, -4.45, 0), at(c, 4.45, 0), N, out + 0.5, G + 4.95, G + 7.25, out + 0.6, ROOF);
    face(at(c, -4.45, out + 0.5), at(c, 4.45, out + 0.5), N, G + 4.95, 'mpp', [[0, 0], [8.9, 0], [4.45, 2.3]]);
    bar(at(c, -4.6, 0), at(c, 4.6, 0), N, out / 2 + 0.2, G - 0.25, G + 0.12, out + 1.4, STONE);       // its step
    yield;
  }
  // the centre: its front, the steps, six Ionic columns, the entablature with dentils, the pediment and its roof
  {
    const a = [2730.2, 3082.4], b = [2744.8, 3091.4], c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], out = 2.7, H = 7.2;
    face(a, b, N, G, 'mc');
    for (let k = 0; k < 3; k++) bar(at(c, -8.4 + k * 0.35, 0), at(c, 8.4 - k * 0.35, 0), N, (out + 1.6 - k * 0.45) / 2, G - 0.4, G + 0.16 + k * 0.16, out + 1.6 - k * 0.45, STONE);
    const shaft = col(0.36, 0.42, H - 0.68);
    for (let k = 0; k < 6; k++) { const [x, z] = at(c, -6.5 + k * 2.6, out); column(x, z, G + 0.48, H, 0.4, shaft); }
    yield;
    const y0 = G + 0.48 + H;
    bar(at(c, -7.9, 0), at(c, 7.9, 0), N, (out + 0.6) / 2, y0, y0 + 0.55, out + 0.6, CREAM);
    bar(at(c, -7.9, 0), at(c, 7.9, 0), N, out + 0.35, y0 + 0.55, y0 + 0.75, 0.6, WHITE);
    for (let k = 0; k < 40; k++) { const [x, z] = at(c, -7.7 + k * 0.395, out + 0.62); p.box(0.16, 0.14, 0.12, WHITE, x, y0 + 0.47, z, YAW); }       // the dentils
    bar(at(c, -7.9, 0), at(c, 7.9, 0), N, (out + 0.6) / 2, y0 + 0.75, y0 + 0.95, out + 0.9, WHITE);
    gable(K, at(c, -7.9, 0), at(c, 7.9, 0), N, out + 0.6, y0 + 0.95, y0 + 3.65, out + 1.2, ROOF);
    face(at(c, -7.9, out + 0.6), at(c, 7.9, out + 0.6), N, y0 + 0.95, 'mcp', [[0, 0], [15.8, 0], [7.9, 2.7]]);
    // the drum and the dome over it, a little lantern on top
    const D = at(c, 0, -7.6), r = 3.1, y1 = 12.4, y2 = 16.6;
    for (const [s0, s1, t0, t1, n] of [[-r, r, r, r, N], [r, r, r, -r, E], [r, -r, -r, -r, B], [-r, -r, -r, r, W]]) face(at(D, s0, t0), at(D, s1, t1), n, y1, 'md');
    p.box(2 * r + 0.5, 0.35, 2 * r + 0.5, WHITE, D[0], y2 - 0.1, D[1], YAW);
    p.add(K.keep(new THREE.SphereGeometry(3.45, 20, 7, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.82, 1)), DOME, D[0], y2 + 0.05, D[1]);
    p.add(K.keep(new THREE.CylinderGeometry(0.42, 0.5, 0.9, 10)), WHITE, D[0], y2 + 3.2, D[1]);
    p.add(K.keep(new THREE.SphereGeometry(0.5, 10, 4, 0, Math.PI * 2, 0, Math.PI / 2)), DOME, D[0], y2 + 3.62, D[1]);
    p.box(0.08, 0.9, 0.08, 0xd5d7da, D[0], y2 + 4.5, D[1]);
  }
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ the garden
// Supeluse's loop round the garden (its centre line, from the map) and its half width
const LOOP = [[2723, 3062], [2724, 3057], [2725, 3052], [2732, 3043], [2742, 3031], [2746, 3029], [2752, 3028], [2762, 3029], [2771, 3031],
  [2775, 3034], [2779, 3038], [2782, 3043], [2784, 3048], [2785, 3056], [2784, 3064], [2781, 3072], [2777, 3081], [2774, 3086], [2769, 3089],
  [2767, 3090], [2762, 3091], [2759, 3090], [2741, 3080], [2730, 3073], [2726, 3070], [2724, 3066]];
const LOOP_HW = (x) => (x > 2771 ? 5.3 : 4.3);
// the garden's paths: four spokes and the ring round the middle (map paths 4.6 m wide)
const SPOKES = [[[2771, 3031], [2760, 3051]], [[2748, 3053], [2732, 3043]], [[2751, 3065], [2741, 3080]], [[2762, 3062], [2781, 3072]]];
const RING = [[2748, 3053], [2752, 3050], [2754, 3049], [2757, 3050], [2760, 3051], [2762, 3053], [2763, 3055], [2763, 3060], [2762, 3062],
  [2760, 3064], [2757, 3066], [2751, 3065], [2749, 3062], [2748, 3060], [2747.5, 3057], [2748, 3053]];
const PATH_HW = 2.3, MID = [2755.5, 3057.5];

// a closed or open line resampled every `step` metres, with the left normals (x, z, nx, nz)
function resample(pts, step, closed) {
  const L = closed ? [...pts, pts[0]] : pts, out = [];
  for (let i = 0; i + 1 < L.length; i++) {
    const [ax, az] = L[i], [bx, bz] = L[i + 1], l = Math.hypot(bx - ax, bz - az), k = Math.max(1, Math.round(l / step));
    for (let j = 0; j < k; j++) out.push([ax + (bx - ax) * j / k, az + (bz - az) * j / k]);
  }
  if (!closed) out.push(L[L.length - 1]);
  // smooth the corners a little (two passes) so offset lines do not cross
  for (let pass = 0; pass < 2; pass++) {
    const c = out.map((q) => q.slice());
    for (let i = 0; i < out.length; i++) {
      if (!closed && (i === 0 || i === out.length - 1)) continue;
      const a = c[(i - 1 + c.length) % c.length], b = c[(i + 1) % c.length];
      out[i] = [(a[0] + 2 * c[i][0] + b[0]) / 4, (a[1] + 2 * c[i][1] + b[1]) / 4];
    }
  }
  return out.map((q, i) => {
    const a = out[closed ? (i - 1 + out.length) % out.length : Math.max(0, i - 1)], b = out[closed ? (i + 1) % out.length : Math.min(out.length - 1, i + 1)];
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    return [q[0], q[1], -dz / l, dx / l];
  });
}
const segDist = (x, z, a, b) => {
  const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz, t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l2));
  return Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t);
};
const lineDist = (x, z, L, closed = false) => {
  let d = 1e9;
  for (let i = 0; i + 1 < L.length; i++) d = Math.min(d, segDist(x, z, L[i], L[i + 1]));
  if (closed) d = Math.min(d, segDist(x, z, L[L.length - 1], L[0]));
  return d;
};
const inside = (x, z, ring) => {
  let o = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, zi] = ring[i], [xj, zj] = ring[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) o = !o;
  }
  return o;
};

let flowerTexes = null;
function flowers() {
  if (flowerTexes) return flowerTexes;
  const make = (draw) => {
    const c = document.createElement('canvas'); c.width = 256; c.height = 128;
    const g = c.getContext('2d'); draw(g);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
    return t;
  };
  let seed = 41;
  const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  // begonias: dark leaves under a mass of pink, rose and a few white flowers
  const pink = make((g) => {
    g.fillStyle = '#3f5c3c'; g.fillRect(0, 0, 256, 128);
    for (let k = 0; k < 900; k++) { g.fillStyle = ['#567a4e', '#456a3e', '#63875a'][k % 3]; g.beginPath(); g.ellipse(r() * 256, r() * 128, 3 + r() * 4, 2 + r() * 3, r() * 3, 0, 7); g.fill(); }
    for (let k = 0; k < 520; k++) {
      const x = r() * 256, y = r() * 128, col = ['#ec7f9e', '#de6688', '#f39cb4', '#e8728f', '#f6e4ea'][Math.floor(r() * 5)], rr = 2.4 + r() * 2.6;
      g.fillStyle = col; for (let q = 0; q < 5; q++) { g.beginPath(); g.arc(x + Math.cos(q * 1.26) * rr * 0.55, y + Math.sin(q * 1.26) * rr * 0.55, rr * 0.55, 0, 7); g.fill(); }
      g.fillStyle = '#f7d97a'; g.beginPath(); g.arc(x, y, rr * 0.22, 0, 7); g.fill();
    }
  });
  // dusty miller: silver felt leaves
  const silver = make((g) => {
    g.fillStyle = '#8f9a92'; g.fillRect(0, 0, 256, 128);
    for (let k = 0; k < 1600; k++) { g.fillStyle = ['#c8d0cb', '#b3bdb7', '#dde2de', '#9aa69f'][k % 4]; g.beginPath(); g.ellipse(r() * 256, r() * 128, 2 + r() * 3, 1.2 + r() * 2, r() * 3, 0, 7); g.fill(); }
  });
  return (flowerTexes = { pink, silver });
}

function* garden(world, group, shadows) {
  // (the preview's garden, traced from the air photo: mudfine.js)
  const page = PRN_PREVIEW ? yield* bakedPage('street') : null;
  if (page) { yield* layGarden(page, group, world, pageMaterial(page, { shine: shadows }), { shadows, phone: !shadows }); return; }
  const h = (x, z) => world.heightAt(x, z);
  const geo = { kerb: [], pink: [], silver: [], lawn: [], pave: [] };
  const push = (k, ...v) => geo[k].push(...v);           // x y z u v per corner
  const quad = (k, a, b, c, d) => { push(k, ...a, ...b, ...c); push(k, ...c, ...b, ...d); };
  // a strip along line Q (resampled) from o0 to o1 across it (+ = left), its top `lift` over the ground, with a
  // standing face at its o0 edge (and o1 if both) from just under the ground; `ok(i)` leaves pieces out
  function strip(k, Q, o0, o1, lift, { sides = 1, closed = false, ok = () => true, vScale = 1 } = {}) {
    const n = Q.length, last = closed ? n : n - 1;
    let s = 0;
    for (let i = 0; i < last; i++) {
      const A = Q[i], Bq = Q[(i + 1) % n], ds = Math.hypot(Bq[0] - A[0], Bq[1] - A[1]);
      if (!ok(i, A) || !ok(i + 1, Bq)) { s += ds; continue; }
      const P = (q, o, y) => [q[0] + q[2] * o, h(q[0] + q[2] * o, q[1] + q[3] * o) + y, q[1] + q[3] * o];
      const a0 = P(A, o0, lift), a1 = P(A, o1, lift), b0 = P(Bq, o0, lift), b1 = P(Bq, o1, lift), w = Math.abs(o1 - o0) * vScale;
      quad(k, [...a0, s / 2, 0], [...b0, (s + ds) / 2, 0], [...a1, s / 2, w], [...b1, (s + ds) / 2, w]);
      for (const [o, on] of [[o0, true], [o1, sides > 1]]) {
        if (!on) continue;
        const ta = P(A, o, lift), tb = P(Bq, o, lift), ga = P(A, o, -0.08), gb = P(Bq, o, -0.08);
        quad(k, [...ga, s / 2, 0], [...gb, (s + ds) / 2, 0], [...ta, s / 2, lift + 0.08], [...tb, (s + ds) / 2, lift + 0.08]);
      }
      s += ds;
    }
  }
  // the loop: on the inside a kerb, the begonia border and a silver band; outside a kerb and a pavement
  const L = resample(LOOP, 1.0, true);
  // (its inside is to the left when it runs as listed: checked against the middle)
  const sgn = inside(L[0][0] + L[0][2] * 8, L[0][1] + L[0][3] * 8, LOOP) ? 1 : -1;
  const Lin = L.map(([x, z, nx, nz]) => [x + nx * sgn * LOOP_HW(x), z + nz * sgn * LOOP_HW(x), nx * sgn, nz * sgn]);
  const Lout = L.map(([x, z, nx, nz]) => [x - nx * sgn * LOOP_HW(x), z - nz * sgn * LOOP_HW(x), -nx * sgn, -nz * sgn]);
  // where the garden's spokes meet the loop, the kerb and borders stop
  const gap = (q, w = PATH_HW + 0.2) => SPOKES.some(([a, b]) => segDist(q[0], q[1], a, b) < w);
  strip('kerb', Lin, 0, 0.24, 0.13, { closed: true, ok: (i, q) => !gap(q, PATH_HW) });
  strip('pink', Lin, 0.24, 1.15, 0.2, { closed: true, ok: (i, q) => !gap(q, PATH_HW + 0.3) });
  strip('silver', Lin, 1.15, 1.6, 0.17, { closed: true, sides: 2, ok: (i, q) => !gap(q, PATH_HW + 0.75) });
  yield;
  // outside: not across the roads that leave the loop (Mere pst, Ranna pst, Supeluse on north, the paths)
  const others = [];
  for (const r of world.vectors?.roads || []) {
    if (r.s === 4) continue;
    const P = r.pts;
    if (!P.some(([x, z]) => Math.abs(x - 2754) < 90 && Math.abs(z - 3060) < 90)) continue;
    const onLoop = P.every(([x, z]) => LOOP.some(([lx, lz]) => Math.hypot(x - lx, z - lz) < 0.6));
    if (onLoop) continue;
    for (let i = 0; i + 1 < P.length; i++) others.push([P[i], P[i + 1], r.w / 2]);
  }
  const free = (q, pad) => others.every(([a, b, hw]) => segDist(q[0], q[1], a, b) > hw + pad) && world.sdfAt(q[0], q[1]) > 0.4;
  const outer = (i, q) => free([q[0] + q[2] * 1.2, q[1] + q[3] * 1.2], 0.4);
  strip('kerb', Lout, 0, 0.24, 0.13, { closed: true, ok: outer });
  strip('pave', Lout, 0.24, 2.6, 0.11, { closed: true, ok: outer, vScale: 0.5 });
  // in front of the house: a begonia strip beyond the pavement
  const front = (i, q) => outer(i, q) && segDist(q[0], q[1], [2712, 3070], [2766, 3101]) < 12;
  strip('pink', Lout, 2.6, 3.4, 0.2, { closed: true, sides: 2, ok: (i, q) => front(i, q) && segDist(q[0], q[1], [2737.5, 3086.9], [2737.5 - 0.52 * 30, 3086.9 + 0.85 * 30]) > 9 });
  yield;
  // the paths: kerbs, then silver and pink along both sides of each spoke and round the ring
  const ringC = resample(RING.slice(0, -1), 0.8, true);
  const nearLoop = (q) => lineDist(q[0], q[1], LOOP, true) < LOOP_HW(q[0]) + 1.7;
  for (const [a, b] of SPOKES) {
    const S = resample([a, b], 0.8, false);
    for (const sd of [1, -1]) {
      const Q = S.map(([x, z, nx, nz]) => [x + nx * sd * PATH_HW, z + nz * sd * PATH_HW, nx * sd, nz * sd]);
      const ok = (i, q) => !nearLoop(q) && lineDist(q[0], q[1], RING) > PATH_HW + 0.3;
      strip('kerb', Q, 0, 0.2, 0.12, { ok });
      strip('silver', Q, 0.2, 0.75, 0.15, { ok });
      strip('pink', Q, 0.75, 1.3, 0.19, { ok, sides: 2 });
    }
    if (jobs.late()) yield;
  }
  {
    const sIn = inside(ringC[0][0] + ringC[0][2], ringC[0][1] + ringC[0][3], RING) ? 1 : -1;
    for (const sd of [-1, 1]) {
      const Q = ringC.map(([x, z, nx, nz]) => [x + nx * sd * sIn * PATH_HW, z + nz * sd * sIn * PATH_HW, nx * sd * sIn, nz * sd * sIn]);
      const ok = (i, q) => !gap(q, PATH_HW + 0.2);
      strip('kerb', Q, 0, 0.2, 0.12, { closed: true, ok });
      if (sd < 0) strip('silver', Q, 0.2, 0.8, 0.15, { closed: true, ok, sides: 2 });
      else { strip('silver', Q, 0.2, 0.75, 0.15, { closed: true, ok }); strip('pink', Q, 0.75, 1.3, 0.19, { closed: true, ok, sides: 2 }); }
    }
  }
  yield;
  // the round bed in the middle with its kerb
  {
    const n = 32, R = 2.6, y = h(...MID);
    for (let k = 0; k < n; k++) {
      const t0 = (k / n) * Math.PI * 2, t1 = ((k + 1) / n) * Math.PI * 2;
      const q = (t, r, dy) => [MID[0] + Math.cos(t) * r, y + dy, MID[1] + Math.sin(t) * r];
      quad('pink', [...q(t0, R, 0.42), Math.cos(t0) * R, Math.sin(t0) * R], [...q(t1, R, 0.42), Math.cos(t1) * R, Math.sin(t1) * R], [...q(t0, 0, 0.55), 0, 0], [...q(t1, 0, 0.55), 0, 0]);
      quad('kerb', [...q(t0, R + 0.25, -0.05), 0, 0], [...q(t1, R + 0.25, -0.05), 1, 0], [...q(t0, R + 0.25, 0.42), 0, 1], [...q(t1, R + 0.25, 0.42), 1, 1]);
      quad('kerb', [...q(t0, R + 0.25, 0.42), 0, 0], [...q(t1, R + 0.25, 0.42), 1, 0], [...q(t0, R, 0.42), 0, 1], [...q(t1, R, 0.42), 1, 1]);
    }
  }
  yield;
  // the lawns: half-metre cells over the garden and in front of the house, away from roads, paths and beds
  const box = [2690, 3020, 2790, 3115], cs = 1.0;
  const forecourt = (x, z) => {
    const dx = x - 2737.5, dz = z - 3086.9, s = dx * U[0] + dz * U[1], t = dx * N[0] + dz * N[1];
    return Math.abs(s) < 9.4 && t > 0 && t < 30;
  };
  for (let x = box[0]; x < box[2]; x += cs) {
    for (let z = box[1]; z < box[3]; z += cs) {
      const cx = x + cs / 2, cz = z + cs / 2, dl = lineDist(cx, cz, LOOP, true) - LOOP_HW(cx), inLoop = inside(cx, cz, LOOP);
      if (dl < 1.15) continue;
      let lawn = false, pave = false;
      if (inLoop) {
        lawn = !inside(cx, cz, RING) && lineDist(cx, cz, RING) > PATH_HW + 0.9 && SPOKES.every(([a, b]) => segDist(cx, cz, a, b) > PATH_HW + 0.9);
      } else if (dl > 2.9 && dl < 22 && segDist(cx, cz, [2712, 3070], [2766, 3101]) < 14 && free([cx, cz], 1.0) && world.sdfAt(cx, cz) > 1.1) {
        if (forecourt(cx, cz)) pave = world.sdfAt(cx, cz) > 0.2; else lawn = dl > 3.3;
      }
      if (!lawn && !pave) continue;
      const k = lawn ? 'lawn' : 'pave', lift = lawn ? 0.07 : 0.1, c = (px, pz) => [px, h(px, pz) + lift, pz, px / (lawn ? 4 : 2), pz / (lawn ? 4 : 2)];
      quad(k, c(x, z), c(x, z + cs), c(x + cs, z), c(x + cs, z + cs));
    }
    if (jobs.late()) yield;
  }
  // into meshes: one a kind
  const T = flowers(), mats = {
    kerb: new THREE.MeshLambertMaterial({ color: 0xd3d1d6 }),
    pink: new THREE.MeshLambertMaterial({ map: T.pink }), silver: new THREE.MeshLambertMaterial({ map: T.silver }),
    lawn: new THREE.MeshLambertMaterial({ map: grassTex(4), color: 0xb4d6a2, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }),
    pave: standUp(new THREE.MeshLambertMaterial({ map: paverTex([214, 208, 212], 7), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })),
  };
  for (const [k, a] of Object.entries(geo)) {
    if (!a.length) continue;
    const pos = [], uv = [];
    for (let i = 0; i < a.length; i += 5) { pos.push(a[i], a[i + 1], a[i + 2]); uv.push(a[i + 3], a[i + 4]); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.computeVertexNormals();
    mats[k].side = THREE.DoubleSide;
    const m = new THREE.Mesh(g, mats[k]);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    group.add(m);
    yield;
  }
  // globe lamps with hanging baskets, the bust on its plinth in the middle bed, benches are the map's own
  const K = kit(world, group, shadows), { p } = K;
  const pole = K.keep(new THREE.CylinderGeometry(0.06, 0.1, 3.6, 8)), globe = K.keep(new THREE.SphereGeometry(0.24, 12, 8)), basket = K.keep(new THREE.IcosahedronGeometry(0.36, 1).scale(1, 0.8, 1));
  const lamp = (x, z) => {
    const y = h(x, z);
    p.add(pole, WHITE, x, y + 1.8, z); p.box(0.36, 0.5, 0.36, WHITE, x, y + 0.25, z);
    p.add(globe, 0xfff6e2, x, y + 3.95, z);
    p.add(basket, 0xe58aa6, x, y + 2.45, z); p.add(K.keep(new THREE.IcosahedronGeometry(0.26, 1)), 0x5d7c55, x, y + 2.22, z);
    p.add(K.keep(new THREE.CylinderGeometry(0.03, 0.05, 0.2, 6)), WHITE, x, y + 3.66, z);
    K.solids.push({ x, z, yaw: 0, hx: 0.18, hz: 0.18, tall: 4 });
  };
  for (const [a, b] of SPOKES) {
    const d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(...d), nx = -d[1] / l, nz = d[0] / l;
    for (const t of [0.35, 0.75]) lamp(a[0] + d[0] * t + nx * (PATH_HW + 0.45), a[1] + d[1] * t + nz * (PATH_HW + 0.45));
  }
  for (const t of [0.12, 0.4, 0.62]) { const q = [2712 + 54 * t, 3070 + 31 * t]; const qq = Lout.reduce((m, o) => (Math.hypot(o[0] - q[0], o[1] - q[1]) < Math.hypot(m[0] - q[0], m[1] - q[1]) ? o : m)); lamp(qq[0] + qq[2] * 2.3, qq[1] + qq[3] * 2.3); }
  {
    const y = h(...MID) + 0.55;
    p.box(1.0, 1.5, 1.0, 0xcfc9c2, MID[0], y + 0.75, MID[1], 0.6); p.box(1.2, 0.15, 1.2, 0xd8d3cc, MID[0], y + 1.55, MID[1], 0.6);
    p.box(0.75, 0.6, 0.42, 0x6e5f52, MID[0], y + 1.95, MID[1], 0.6); p.add(K.keep(new THREE.SphereGeometry(0.24, 10, 8)), 0x6e5f52, MID[0], y + 2.45, MID[1]);
    K.solids.push({ x: MID[0], z: MID[1], yaw: 0, hx: 2.8, hz: 2.8, tall: 0.6, low: true });
  }
  yield* K.finish();
}

// ------------------------------------------------------------------------------------------------ Suve Steffani
function* steffani(world, group, shadows) {
  const K = kit(world, group, shadows), { p, face } = K;
  const SU = [0.896, 0.445], SN = [0.445, -0.896], SE = [0.896, 0.445], SW = [-0.896, -0.445], SS = [-0.445, 0.896];
  const P0 = [2790.3, 3137.2], P1 = [2805.8, 3144.9], P2 = [2800.2, 3156.2], P3 = [2784.7, 3148.5];
  const gy = world.heightAt(2797, 3143);
  // the veranda's sides: inset 0.35 m from the roof's edge; the north and east sides, the west side to the house
  const inset = (a, b, n) => [[a[0] - n[0] * 0.35, a[1] - n[1] * 0.35], [b[0] - n[0] * 0.35, b[1] - n[1] * 0.35]];
  const sides = [[...inset(P0, P1, SN), SN], [...inset(P1, P2, SE), SE], [...inset(P3, P0, SW), SW]];
  for (const [a, b, n] of sides) {
    face(a, b, n, gy, 'vs');
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(len / 2.4));
    for (let i = 0; i <= k; i++) {
      const x = a[0] + (b[0] - a[0]) * i / k + n[0] * 0.1, z = a[1] + (b[1] - a[1]) * i / k + n[1] * 0.1;
      p.box(0.16, 2.6, 0.16, 0xbf6a62, x, gy + 1.3, z, Math.atan2(-SU[1], SU[0]));
      p.box(0.14, 0.24, 0.14, 0xf3d18e, x + n[0] * 0.14, gy + 2.15, z + n[1] * 0.14);            // a lantern on each post
    }
    // the awning's sloping cloth from the scallops up to the roof's edge
    K.bar(a, b, n, 0.25, gy + 2.95, gy + 3.05, 0.6, 0x5f8a72);
  }
  // the sign up on the roof facing the road, on two posts
  {
    const c = [(P0[0] + P1[0]) / 2 - SN[0] * 4.2, (P0[1] + P1[1]) / 2 - SN[1] * 4.2], y = gy + 4.6;
    face([c[0] - SU[0] * 2.6, c[1] - SU[1] * 2.6], [c[0] + SU[0] * 2.6, c[1] + SU[1] * 2.6], SN, y, 'sg',
      [[0, 0], [5.2, 0], [5.2, 0.95], [1.9, 0.95], [1.72, 1.45], [1.35, 1.82], [0.95, 1.9], [0.55, 1.82], [0.18, 1.45], [0.05, 0.95], [0, 0.95]]);
    for (const s of [-1.6, 1.6]) p.box(0.1, 1.2, 0.1, 0x4a4f57, c[0] + SU[0] * s - SN[0] * 0.15, y - 0.5, c[1] + SU[1] * s - SN[1] * 0.15);
  }
  K.solids.push({ x: (P0[0] + P2[0]) / 2, z: (P0[1] + P2[1]) / 2, yaw: Math.atan2(-SU[1], SU[0]), hx: 8.3, hz: 6.0, tall: 3 });
  void SS;
  yield* K.finish();
}

const SITES = [
  { name: 'mud baths', at: [2725, 3105], build: oldHouse },
  { name: 'mud garden', at: [2754, 3060], build: garden },
  { name: 'steffani', at: [2795, 3147], build: steffani },
];

export function createMudBaths(scene, world, { shadows = true } = {}) {
  // (the shared grass picture is painted here, while the city loads: in Pärnu nothing else asks for it, and painting
  // it in the garden's build stood a frame still for 80 ms as a car drove up)
  grassTex(4); if (!PRN_PREVIEW) flowers(); else mudGround(world);
  const sites = SITES.map((s) => ({ ...s, built: false, group: null }));
  return {
    info: () => sites.map((s) => [s.name, s.built]),
    update(car) {
      if (!car) return;
      if (PRN_PREVIEW && Math.hypot(car.x - 2740, car.z - 3080) < 700) { askPage('mud'); askPage('street'); }
      for (const s of sites) {
        if (s.built || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 450 || !world.ready(...s.at)) continue;
        s.built = true;
        s.group = still(new THREE.Group());
        scene.add(s.group);
        jobs.add(function* () { yield* s.build(world, s.group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
