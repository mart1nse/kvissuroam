// The Estonian Open Air Museum at Rocca al Mare (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (four sides, close crops of the mills, the chapel and Kolu tavern), the stamp-free air photo and the
// OSM footprints (123 buildings in the museum's outline). The LOD2 model has the farm buildings as plain blocks with
// generated windows and town colours:
//   - every museum building that stands in the LOD2 (81, by the base value under its footprint; the service yard in the
//     west, the metal-roofed halls and the flats by the entrance are left as they are) gets weathered log walls with no
//     generated windows and its roof's own colour measured on the air photo (thatch, shingle, moss);
//   - the thatched roofs (over 3 m to the ridge) get their ridge poles, crossed pairs every 1.6 m along the ridge (the footprint's long axis at
//     the LOD2 top, shortened for the hips);
//   - the windmills by hand: the three Saaremaa post mills in a row west of the pond (Leedri on its white conical base,
//     Sutlepa on a low stone ring, Kotlandi on rubble), Ulendi and Natsi on wooden trestles (their LOD2 blocks hidden),
//     each with its board body, shingle gable roof, four lattice sails and the tail pole with its ladder; Kalma, the
//     octagonal smock mill, its tapering tower, cap, sails and tail struts (LOD2 hidden);
//   - the belfry on the west end of Sutlepa chapel's ridge.
// Facings are read from the tail poles on the air photo; Natsi's trestle height is guessed from its LOD2 top.
// Built in steps through the work queue when the car comes within 650 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const LOG = 0x6e6356;
const COL = { rider: 0x4e4a43, board: 0x6d6a64, shingle: 0x5c5a56, sail: 0x9a978f, white: 0xd9d6cc, stone: 0x8d8a83, rubble: 0x908c84, smock: 0x9c9a92, cap: 0x8a8882, belfry: 0x75716a };
// [sector, LOD2 base, x, z, reach, roof colour, LOD2 top, ridge ux, uz, length, width, ridge poles]
const B = [
  ['-18_5', 489, -11954.9, 2931.7, 6.5, 0x78746d, 10.61, -0.936, -0.353, 6.0, 5.8, 1],
  ['-18_5', 1265, -12126.2, 2938.0, 9.0, 0x9c9175, 15.43, -0.658, 0.753, 12.6, 6.3, 0],
  ['-17_6', 1177, -11623.4, 3503.0, 17.0, 0x79756b, 19.11, 0.857, 0.515, 23.8, 10.0, 1],
  ['-17_6', 1158, -11656.7, 3496.4, 10.4, 0x615f59, 18.22, 0.567, -0.823, 12.2, 8.8, 1],
  ['-18_6', 1186, -11749.7, 3527.0, 20.5, 0x615f59, 20.95, -0.963, -0.271, 29.6, 12.0, 1],
  ['-17_6', 1182, -11620.7, 3532.0, 6.6, 0x5e5e5d, 17.0, -0.184, -0.983, 7.1, 5.4, 1],
  ['-17_6', 1171, -11633.2, 3531.5, 6.4, 0x737268, 17.59, -0.994, -0.108, 6.4, 5.0, 1],
  ['-18_6', 1153, -11782.9, 3547.2, 15.5, 0xaea99b, 18.34, 0.04, -0.999, 21.8, 8.9, 1],
  ['-17_6', 1139, -11434.1, 3397.0, 17.9, 0x847d65, 19.23, -0.872, -0.489, 26.7, 12.7, 1],
  ['-17_6', 1038, -11542.4, 3394.0, 11.0, 0x6f6d64, 16.14, 0.844, 0.537, 14.1, 7.0, 1],
  ['-17_6', 1135, -11651.6, 3404.3, 24.0, 0x605f5a, 19.33, 0.582, -0.813, 33.3, 24.4, 1],   // Kolu kõrts
  ['-17_6', 1127, -11461.2, 3380.0, 5.9, 0x9d9681, 16.85, -0.529, -0.849, 6.3, 3.7, 1],   // kahekorruseline ait
  ['-17_6', 1016, -11551.6, 3373.6, 10.6, 0x7e7666, 16.86, 0.335, -0.942, 16.2, 7.8, 1],
  ['-17_6', 1138, -11470.8, 3437.0, 7.2, 0x585a59, 15.68, -0.936, 0.351, 8.1, 5.0, 1],
  ['-17_6', 1146, -11426.3, 3433.5, 10.2, 0x706d63, 17.19, -0.317, -0.949, 12.3, 7.8, 1],
  ['-17_6', 1139, -11441.2, 3433.7, 6.0, 0xaba793, 15.24, 0.157, -0.988, 5.9, 4.7, 1],
  ['-17_6', 1105, -11463.8, 3399.5, 9.0, 0x827f72, 16.63, 0.675, -0.738, 10.7, 6.4, 1],
  ['-18_6', 1106, -11874.4, 3471.4, 9.6, 0x6f6e65, 16.21, 0.288, 0.958, 12.8, 7.3, 1],   // Sepa
  ['-17_6', 1130, -11474.7, 3457.4, 7.5, 0x5a5a53, 15.25, 0.09, 0.996, 7.9, 6.2, 1],
  ['-18_6', 1126, -11899.7, 3453.8, 7.8, 0x8e8c7b, 16.02, 0.794, -0.608, 9.1, 5.2, 1],
  ['-17_6', 1139, -11578.4, 3478.2, 12.4, 0x7f796b, 25.6, -0.855, -0.519, 17.1, 6.2, 1],
  ['-18_5', 643, -11944.3, 3005.3, 15.9, 0x5f605f, 12.65, -0.427, -0.904, 22.9, 7.7, 1],
  ['-18_5', 623, -11855.2, 3021.7, 12.2, 0x69665e, 12.61, -0.908, 0.419, 15.9, 8.3, 1],
  ['-18_5', 621, -11906.9, 3022.3, 10.0, 0x676560, 11.52, 0.193, 0.981, 10.8, 6.8, 1],
  ['-18_5', 1230, -12163.0, 3024.6, 9.4, 0x767368, 18.56, -0.287, -0.958, 10.3, 8.6, 1],
  ['-18_5', 658, -11930.9, 3026.6, 11.4, 0x6b6956, 10.98, -0.434, -0.901, 16.6, 8.3, 1],
  ['-18_5', 697, -11951.5, 3022.7, 5.3, 0x585651, 12.98, -0.795, -0.606, 4.8, 4.0, 0],
  ['-18_5', 462, -11939.3, 2937.6, 6.3, 0x676765, 9.85, -0.931, -0.365, 5.9, 5.5, 1],   // Võrgumajad
  ['-18_5', 1518, -12273.9, 2941.0, 9.6, 0x918b72, 16.86, 0.974, 0.226, 11.8, 7.0, 1],
  ['-18_5', 495, -11931.3, 2947.6, 9.1, 0xa39e92, 10.07, 0.448, -0.894, 11.3, 5.8, 1],
  ['-18_5', 1502, -12273.8, 2954.1, 11.1, 0x8a8577, 16.17, 0.401, -0.916, 12.1, 10.4, 1],
  ['-18_5', 1226, -12171.4, 2974.6, 11.0, 0xa5a48f, 17.06, -0.923, 0.385, 14.8, 5.9, 1],
  ['-18_5', 1241, -12185.1, 2992.8, 12.0, 0x707069, 18.93, 0.072, 0.997, 15.5, 8.2, 1],
  ['-18_5', 612, -11882.7, 2999.3, 16.9, 0x7d796f, 13.28, 0.981, -0.194, 22.5, 11.8, 1],
  ['-18_6', 648, -11886.5, 3074.4, 7.4, 0x6a675f, 10.73, 0.987, 0.159, 8.1, 5.5, 1],
  ['-18_6', 639, -11837.9, 3079.1, 7.7, 0x68675f, 10.93, -0.104, 0.995, 9.1, 4.9, 1],
  ['-17_6', 615, -11671.0, 3075.0, 4.5, 0x62615c, 9.4, 0.24, 0.971, 3.9, 3.2, 0],
  ['-18_6', 649, -11855.6, 3085.9, 8.7, 0x717066, 11.79, 0.266, 0.964, 10.2, 6.5, 1],
  ['-18_6', 649, -11883.2, 3088.5, 25.8, 0x6b6b5f, 8.99, -0.835, 0.55, 39.4, 25.7, 0],
  ['-18_6', 1247, -12190.9, 3090.8, 11.3, 0x666154, 19.19, -0.431, 0.903, 13.1, 9.7, 1],
  ['-18_6', 584, -11709.9, 3045.5, 6.9, 0x6e6c60, 10.3, 0.381, 0.925, 7.5, 4.8, 1],
  ['-18_5', 606, -11878.0, 3033.4, 7.1, 0x575352, 10.0, 0.995, 0.098, 8.3, 4.3, 1],
  ['-18_6', 711, -11945.6, 3050.4, 9.4, 0x767369, 12.15, -0.848, 0.531, 11.7, 6.3, 1],
  ['-18_6', 634, -11861.0, 3059.9, 17.2, 0x797462, 12.73, 0.999, -0.044, 29.5, 10.1, 1],
  ['-17_6', 596, -11665.7, 3073.4, 4.9, 0x6a6465, 9.34, 0.314, 0.949, 4.4, 3.5, 0],
  ['-18_6', 634, -11819.6, 3059.5, 6.0, 0x817c6b, 10.88, -0.539, -0.842, 5.6, 4.9, 1],
  ['-17_6', 1005, -11483.7, 3220.3, 10.6, 0xb4b2a4, 14.37, 0.062, 0.998, 14.1, 5.5, 1],
  ['-17_6', 1041, -11467.7, 3227.3, 7.7, 0x696865, 15.62, -0.526, 0.851, 8.6, 5.8, 1],
  ['-18_6', 685, -11905.9, 3130.0, 9.8, 0x8a8577, 8.72, 0.309, 0.951, 12.8, 5.3, 0],
  ['-18_6', 1136, -12129.0, 3183.6, 11.8, 0xb8b7a8, 18.8, -1.0, 0.006, 15.0, 8.6, 1],   // Kerase
  ['-18_6', 692, -11928.1, 3128.1, 13.7, 0x958c7d, 12.75, -0.33, -0.944, 19.2, 6.8, 1],
  ['-18_6', 789, -11777.5, 3201.7, 11.2, 0x605d51, 15.63, -0.995, -0.102, 13.2, 7.7, 1],
  ['-18_6', 744, -11919.4, 3204.4, 10.2, 0x8c836c, 15.18, 0.779, 0.627, 11.7, 8.1, 1],   // Kahala vesiveski
  ['-18_6', 577, -11764.8, 3189.8, 12.1, 0xc5c6b9, 15.25, 0.128, -0.992, 14.6, 12.8, 1],
  ['-18_6', 665, -11713.0, 3193.1, 11.5, 0x736a63, 11.84, -0.95, -0.311, 15.7, 5.8, 1],
  ['-18_6', 1174, -11893.0, 3358.8, 15.2, 0xbcb298, 18.74, 0.751, 0.661, 20.5, 14.7, 0],   // Kuie koolimaja
  ['-17_6', 1099, -11480.0, 3340.7, 6.9, 0x9a947f, 15.95, 0.982, -0.19, 7.7, 4.6, 1],
  ['-17_6', 1025, -11530.1, 3359.3, 10.9, 0x898977, 17.67, -0.823, -0.568, 10.8, 9.4, 1],
  ['-18_6', 1040, -11815.3, 3286.8, 8.6, 0x908c7b, 21.64, 0.655, -0.756, 9.8, 6.5, 0],   // Pritsikuur
  ['-18_6', 959, -11679.3, 3263.2, 11.4, 0x6c685f, 18.15, 1.0, 0.029, 16.0, 9.8, 0],   // Sutlepa kabel
  ['-18_6', 1078, -11782.5, 3314.4, 10.7, 0xa09d8d, 17.1, 0.729, 0.684, 12.6, 8.7, 1],
  ['-18_5', 685, -11979.4, 3006.5, 20.9, 0x96917e, 14.02, -0.041, -0.999, 30.7, 10.1, 1],
  ['-17_6', 654, -11510.9, 3191.8, 6.6, 0xbdbca6, 10.68, -0.577, 0.817, 7.3, 4.3, 1],   // Võrgumajad
  ['-17_6', 677, -11508.0, 3196.2, 7.7, 0x8a8577, 10.77, 0.645, -0.764, 9.3, 5.1, 1],
  ['-18_5', 1298, -12147.9, 2987.9, 16.2, 0x626059, 21.26, 0.305, 0.952, 20.6, 12.0, 1],
  ['-18_5', 584, -11924.4, 3004.6, 12.3, 0x8e8977, 12.59, -0.73, 0.683, 15.6, 9.1, 1],
  ['-18_5', 581, -12004.1, 2913.5, 11.2, 0x6f6b64, 12.0, -0.839, -0.544, 13.9, 8.1, 1],   // Rändpüügi maja
  ['-17_6', 1119, -11500.7, 3385.9, 11.9, 0x65635e, 19.11, 0.994, 0.11, 14.6, 12.0, 1],
  ['-18_6', 595, -11685.4, 3058.6, 17.9, 0x696862, 13.26, 0.574, 0.819, 25.2, 11.1, 1],
  ['-17_6', 600, -11661.2, 3082.6, 6.1, 0x726e63, 9.65, -0.612, -0.791, 6.6, 4.2, 1],
  ['-17_6', 1088, -11549.8, 3297.8, 5.2, 0xb0a187, 22.03, -0.841, -0.541, 4.6, 4.1, 0],   // Nätsi tuulik
  ['-18_5', 569, -11849.4, 3000.7, 6.1, 0x6f6b62, 10.69, -0.238, 0.971, 6.2, 4.7, 1],
  ['-18_5', 669, -11767.9, 3004.5, 4.0, 0x8a8577, 13.84, -0.887, -0.461, 3.1, 2.9, 0],   // Ülendi tuulik
  ['-18_5', 1238, -12159.4, 2880.8, 12.5, 0x807c6c, 19.37, 0.011, 1.0, 15.9, 9.1, 1],
  ['-18_5', 1274, -12207.7, 2922.1, 17.8, 0x6a6866, 19.68, -0.755, -0.655, 22.6, 10.5, 1],
  ['-18_5', 1268, -12200.0, 2911.3, 14.4, 0xa09e91, 19.97, 0.76, 0.65, 20.5, 6.6, 1],
  ['-18_5', 1263, -12188.0, 2902.9, 19.1, 0x636260, 20.1, -0.752, -0.66, 28.6, 6.8, 1],
  ['-18_6', 1221, -12186.9, 3221.2, 9.9, 0xbbb8a9, 17.77, 0.972, -0.234, 12.8, 5.9, 1],
  ['-18_6', 690, -11924.8, 3113.2, 5.7, 0x7c7769, 11.07, 0.421, 0.907, 5.7, 4.0, 1],
  ['-18_6', 1410, -12245.2, 3184.3, 7.4, 0x88857a, 29.61, -0.013, -1.0, 9.8, 9.7, 0],   // Kalma tuulik
  ['-18_6', 685, -11913.2, 3131.0, 9.6, 0x767368, 11.5, 0.265, 0.964, 12.4, 5.6, 1],
];
// post mills: [x, z, facing x, z, base kind, base height, sail turn, LOD2 sector and base to hide or null]
const POST = [
  [-12059.4, 3021.3, 0.61, -0.79, 'white', 1.8, 0.5, null],          // Leedri
  [-12053.8, 3045.0, 0.99, -0.11, 'stone', 0.9, 0.15, null],          // Sutlepa
  [-12058.1, 3073.8, 0.67, -0.74, 'rubble', 1.6, 0.75, null],         // Kotlandi
  [-11766.1, 3002.1, 0.64, -0.77, 'trestle', 2.2, 0.3, ['-18_5', 669]],    // Ulendi
  [-11549.0, 3297.4, 0.68, 0.73, 'trestle', 4.2, 0.6, ['-17_6', 1088]],    // Natsi
];
const KALMA = { x: -12246.25, z: 3183.4, fx: -0.79, fz: -0.61, base: ['-18_6', 1410] };
const BELFRY = { x: -11685.5, z: 3263.2, y: 18.2 };
const secXZ = (k) => { const [a, b] = k.split('_').map(Number); return [-800 + 640 * a, -800 + 640 * b]; };

export function roccaWalls(walls) {
  if (!walls || !walls.sectors) return;
  const look = (e) => ({ roof: e[5], reach: e[4], plain: true });
  const hidden = [...POST.filter((m) => m[7]).map((m) => [m[7][0], m[7][1], m[0], m[1]]), [KALMA.base[0], KALMA.base[1], KALMA.x, KALMA.z]];
  // the colour survey's own points on these bases (whichever is nearest takes a triangle): the same look as ours
  for (const [k, a] of Object.entries(walls.sectors)) {
    if (!B.some((e) => e[0] === k)) continue;
    const [X0, Z0] = secXZ(k), extra = ((walls.extra ||= {})[k] ||= {});
    for (let i = 0; i < a.length; i += 4) {
      const x = a[i + 1] / 10 + X0, z = a[i + 2] / 10 + Z0;
      let best = null, bd = 30;
      for (const e of B) if (e[0] === k && e[1] === a[i]) { const d = Math.hypot(e[2] - x, e[3] - z); if (d < bd) { bd = d; best = e; } }
      if (best) { a[i + 3] = (a[i + 3] & 0x1000000) | LOG; extra[i / 4] = { ...extra[i / 4], ...look(best) }; }
      for (const h of hidden) if (h[0] === k && h[1] === a[i] && Math.hypot(h[2] - x, h[3] - z) < 20) extra[i / 4] = { ...extra[i / 4], hide: true, reach: 8 };
    }
  }
  const by = {};
  for (const e of B) (by[e[0]] ||= []).push({ base: e[1], x: e[2], z: e[3], wall: LOG, ...look(e) });
  for (const h of hidden) (by[h[0]] ||= []).push({ base: h[1], x: h[2], z: h[3], wall: LOG, roof: COL.shingle, reach: 8, hide: true });
  for (const [k, list] of Object.entries(by)) { const [X0, Z0] = secXZ(k); addHouseColours(walls, k, X0, Z0, list); }
}

// a gable prism, ridge along z, `w` wide, `h` high, `len` long, standing on y = 0
function prism(w, h, len) {
  const a = [-w / 2, 0], b = [w / 2, 0], c = [0, h], z0 = -len / 2, z1 = len / 2, p = [];
  const tri = (u, v, s) => p.push(...u, ...v, ...s);
  const P = (q, z) => [q[0], q[1], z];
  tri(P(a, z1), P(b, z1), P(c, z1)); tri(P(b, z0), P(a, z0), P(c, z0));
  tri(P(b, z0), P(c, z0), P(c, z1)); tri(P(b, z0), P(c, z1), P(b, z1));
  tri(P(c, z0), P(a, z0), P(a, z1)); tri(P(c, z0), P(a, z1), P(c, z1));
  tri(P(a, z0), P(b, z0), P(b, z1)); tri(P(a, z0), P(b, z1), P(a, z1));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.computeVertexNormals();
  return g;
}

// four lattice sails round a hub in the x-y plane (local frame: x across, y up), `R` long, turned by `turn`
function sails(R, turn, w = 1.5) {
  const sp = new Parts(), tmp = [];
  const add = (g, x, y) => { tmp.push(g); sp.add(g, 0, x, y, 0); };
  for (let k = 0; k < 4; k++) {
    const f = turn + (k * Math.PI) / 2, d = [Math.cos(f), Math.sin(f)], n = [-d[1], d[0]];
    add(new THREE.BoxGeometry(R + 0.4, 0.22, 0.22).rotateZ(f), d[0] * (R / 2 - 0.2), d[1] * (R / 2 - 0.2));
    for (const e of [0.12, w]) add(new THREE.BoxGeometry(R - 1.3, 0.07, 0.07).rotateZ(f), d[0] * (R + 1.3) / 2 + n[0] * e, d[1] * (R + 1.3) / 2 + n[1] * e);
    for (let r = 1.4; r <= R; r += 0.55) add(new THREE.BoxGeometry(0.06, w, 0.06).rotateZ(f), d[0] * r + n[0] * w / 2, d[1] * r + n[1] * w / 2);
  }
  sp.add(new THREE.CylinderGeometry(0.35, 0.35, 0.5, 10).rotateX(Math.PI / 2), 0, 0, 0, 0);
  for (const g of tmp) g.dispose();
  return sp;
}

export function createRocca(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the mills stand in open fields: no map trees through their sails
  const OPEN = [...POST.map((m) => [m[0], m[1], 9]), [KALMA.x, KALMA.z, 12.5]];
  world.addClearing({ test: (x, z) => OPEN.some(([cx, cz, r]) => (x - cx) ** 2 + (z - cz) ** 2 < r * r) });

  function* build() {
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    const g0 = (x, z) => world.heightAt(x, z);

    // ---- the ridge poles on the thatch: crossed pairs along each ridge
    const X = new THREE.BoxGeometry(0.08, 1.3, 0.08), left = keep(X.clone().rotateZ(0.62)), right = keep(X.clone().rotateZ(-0.62));
    X.dispose();
    let n = 0;
    for (const e of B) {
      if (!e[11]) continue;
      const [, , x, z, , , top, ux, uz, L, W] = e, len = Math.max(0.5, L - 0.8 * W), yaw = Math.atan2(ux, uz), m = Math.floor(len / 1.6) + 1;
      for (let i = 0; i < m; i++) {
        const s = m === 1 ? 0 : -len / 2 + (len * i) / (m - 1), px = x + ux * s, pz = z + uz * s;
        p.add(left, COL.rider, px, top + 0.12, pz, yaw); p.add(right, COL.rider, px, top + 0.12, pz, yaw);
      }
      if (++n % 12 === 0 && jobs.late()) yield;
    }
    yield;

    // ---- the post mills
    for (const [x, z, fx, fz, kind, bh, turn] of POST) {
      const g = g0(x, z), yaw = Math.atan2(fx, fz), b0 = g + bh, BW = 3.4, BD = 4.0, BH = 4.6;
      if (kind === 'white') p.add(keep(new THREE.CylinderGeometry(1.6, 2.1, bh + 0.3, 16)), COL.white, x, g + (bh - 0.3) / 2, z);
      else if (kind === 'stone' || kind === 'rubble') p.add(keep(new THREE.CylinderGeometry(kind === 'stone' ? 1.9 : 1.7, kind === 'stone' ? 2.0 : 2.2, bh + 0.3, 14)), kind === 'stone' ? COL.stone : COL.rubble, x, g + (bh - 0.3) / 2, z);
      else {
        p.box(0.45, bh + 0.3, 0.45, COL.board, x, g + (bh - 0.3) / 2, z, yaw);
        for (const s of [0, Math.PI / 2]) for (const t of [-1, 1]) {
          const a = yaw + s, L = Math.hypot(bh, 1.8), st = new THREE.BoxGeometry(0.2, L, 0.2).rotateZ(t * Math.atan2(1.8, bh));
          p.add(keep(st), COL.board, x + Math.cos(a) * t * 0.9, g + bh / 2, z - Math.sin(a) * t * 0.9, a);
        }
      }
      p.box(BW, BH, BD, COL.board, x, b0 + BH / 2, z, yaw);
      p.add(keep(prism(BW + 0.5, 1.8, BD + 0.6)), COL.shingle, x, b0 + BH, z, yaw);
      p.box(0.9, 1.9, 0.08, 0x3b3833, x - fx * (BD / 2 + 0.03), b0 + 1.1, z - fz * (BD / 2 + 0.03), yaw);
      // the tail pole and the ladder from the back door down to the grass
      const back = 7.5, pitch = Math.atan2(b0 + 0.3 - g, back), lp = Math.hypot(b0 + 0.3 - g, back);
      p.add(keep(new THREE.BoxGeometry(0.22, 0.22, lp + 1.5).rotateX(-pitch)), COL.board, x - fx * (BD / 2 + back / 2 - 0.5), (b0 + 0.3 + g) / 2, z - fz * (BD / 2 + back / 2 - 0.5), yaw);
      const lb = b0 - g, ll = Math.hypot(lb, 3.2), lpitch = Math.atan2(lb, 3.2);
      p.add(keep(new THREE.BoxGeometry(0.9, 0.08, ll).rotateX(-lpitch)), COL.board, x - fx * (BD / 2 + 1.6), g + lb / 2, z - fz * (BD / 2 + 1.6), yaw);
      // the sails on the front
      const sp = sails(6.6, turn), hy = b0 + 3.4;
      p.put(sp.P, sp.N, null, sp.count, 1, 1, 1, COL.sail, x + fx * (BD / 2 + 0.6), hy, z + fz * (BD / 2 + 0.6), yaw);
      solids.push({ x, z, yaw, hx: 1.8, hz: 2.1, tall: b0 + BH + 1.8 - g });
      yield;
    }

    // ---- Kalma, the smock mill: the octagonal tower, its cap, the sails and the tail struts
    {
      const { x, z, fx, fz } = KALMA, g = g0(x, z), yaw = Math.atan2(fx, fz), H = 13;
      p.add(keep(new THREE.CylinderGeometry(3.0, 5.0, H + 0.5, 8)), COL.smock, x, g + (H - 0.5) / 2, z, yaw + Math.PI / 8);
      p.add(keep(new THREE.CylinderGeometry(2.1, 3.4, 2.6, 8)), COL.cap, x, g + H + 1.3, z, yaw + Math.PI / 8);
      p.add(keep(new THREE.CylinderGeometry(0, 2.1, 1.3, 8)), COL.cap, x, g + H + 3.25, z, yaw + Math.PI / 8);
      p.box(1.0, 2.0, 0.1, 0x3b3833, x - fx * 4.95, g + 1.0, z - fz * 4.95, yaw);
      const sp = sails(9.5, 0.35, 2.0);
      p.put(sp.P, sp.N, null, sp.count, 1, 1, 1, COL.sail, x + fx * 3.6, g + H + 1.3, z + fz * 3.6, yaw);
      for (const t of [-1, 1]) {
        const ox = fz * t * 1.6, oz = -fx * t * 1.6, back = 8.5, dy = H + 1.2, L = Math.hypot(back, dy);
        p.add(keep(new THREE.BoxGeometry(0.2, 0.2, L).rotateX(-Math.atan2(dy, back))), COL.board, x - fx * (back / 2 + 1.5) + ox, g + dy / 2, z - fz * (back / 2 + 1.5) + oz, yaw);
      }
      solids.push({ x, z, yaw, hx: 4.6, hz: 4.6, tall: H + 4 }, { x, z, yaw: yaw + Math.PI / 4, hx: 4.6, hz: 4.6, tall: H + 4 });
    }
    // ---- the belfry on Sutlepa chapel's ridge
    {
      const { x, z, y } = BELFRY;
      p.box(1.7, 2.3, 1.7, COL.belfry, x, y + 0.55, z, 0);
      p.add(keep(new THREE.CylinderGeometry(0, 1.3, 2.6, 4)), COL.shingle, x, y + 3.0, z, Math.PI / 4);
      p.box(0.08, 1.0, 0.08, 0x3a3833, x, y + 4.7, z, 0);
    }
    yield 'frame';

    const mesh = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (mesh) { mesh.castShadow = shadows; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; group.add(mesh); }
    for (const g of geos) g.dispose();
    yield;
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  const MID = [-11900, 3180];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 650) return;
      if (!world.ready(-12246, 3183) || !world.ready(-11549, 3297) || !world.ready(-11766, 3002) || !world.ready(-12056, 3047) || !world.ready(-11652, 3407)) return;
      built = true;
      jobs.add(build, 'rocca');
    },
  };
}
