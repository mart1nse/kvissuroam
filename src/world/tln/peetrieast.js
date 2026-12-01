// The Mõigu junction on Tartu maantee at Peetri (Martin, 1 Dec 2026, the Peetri Selver area, his Street View of October
// 2025 at Tartu mnt 161; batch 3 of the area). Tallinn only.
//   - Pirosmani (the Georgian kitchen, Tartu mnt 155) on the corner: the long beige house with its glazed veranda, the
//     red door and the PIROSMANI · GRUUSIA KÖÖK sign, its dark roof with the band of wood-framed windows along the
//     front slope, the navy-boarded taller end and the navy block behind;
//   - the signal gantry over the lanes into town at the stop line: two legs, ← MÕIGU and ↑ KESKUS, C ✈ on the beam, the
//     signal heads;
//   - Intrac's machines on the gravel strip by the road (two orange diggers with their booms up, a red one, a yellow
//     wheel loader, a roller, a tractor, a skid steer) behind a mesh fence, the tall steel frame with INTRAC on top,
//     the flagpoles in front of the office;
//   - a row of cars in front of Møller Auto's glass (the fronts of Møller and Intrac are peetrirow.js's).
// Measured on the Land Board's 10 cm air photo (never pasted), the map's own house blocks and the oblique air photos of
// April 2023. Built in steps through the work queue when the car comes within 450 m; Pirosmani's map blocks are hidden.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours } from '../streetkit.js';
import { rowAtlas, rowStrips, lid, canvasTex } from './culture.js';

const KEY = '-2_11', X0 = -2080, Z0 = 6240;
const CENTRE = [-1720, 6810];
// Pirosmani: s along the front from its west corner (to the east), v out of the front (south); the house is at v < 0
const P = frame([-1801.8, 6760.7], [22.2, 6.8]);
const WING = 17.0, LEN = 23.2, DEEP = 7.1;
// the gantry: s from the leg on the east footway to the leg on the island, v away from the cars coming (north)
const GR = [-1769.6, 6801.9], GL = [-1781.6, 6809.4];
const GF = frame(GR, [GL[0] - GR[0], GL[1] - GR[1]]);
const SPAN = Math.hypot(GL[0] - GR[0], GL[1] - GR[1]);
// Møller: s along the glass front from its south end, v into the showroom
const M = frame([-1667.2, 6814.2], [-20.0, -44.0]);
// Intrac's strip: the machines [x, z, kind]; they face the road (south south east)
const STRIP_U = [0.888, -0.459], FACE = [0.459, 0.888];
const MACHINES = [
  [-1673.6, 6828.6, 'mini'], [-1670.4, 6826.4, 'dig', 0xd8704f], [-1666.6, 6824.2, 'dig', 0xe3874a], [-1661.9, 6821.8, 'loader'],
  [-1657.4, 6819.6, 'tractor'], [-1652.4, 6817.4, 'roller'], [-1648.0, 6815.0, 'skid'],
];
const FENCE = [[-1677.8, 6832.6], [-1661.6, 6824.4], [-1646.6, 6817.6]];
const SIGNPOST = [-1659.6, 6839.8];
const FLAGS = [[-1656.6, 6846.4], [-1654.6, 6849.6], [-1652.6, 6852.8]];

export function peetriEastWalls(walls) {
  // hidden: built here instead (Pirosmani's house and the block behind it)
  setHouseColours(walls, KEY, X0, Z0, [{ base: 3885, x: -1789.7, z: 6760.7, wall: 0xe6dccb, roof: 0x55585c, reach: 14, hide: true }]);
  setHouseColours(walls, KEY, X0, Z0, [{ base: 3847, x: -1784.4, z: 6751.1, wall: 0x3b4a5e, roof: 0x55585c, reach: 9, hide: true }]);
}

// ---------------------------------------------------------------- the cars in front of Møller (nose to the glass)
function cars() {
  if (!TALLINN) return [];
  const out = [], ids = ['passat', 'enyaq', 'passat', 'bz4x', 'passat', 'enyaq', 'passat', 'enyaq'];
  const paints = ['blue', 'white', 'grey', 'blue', 'silver', 'white', 'black', 'blue', 'grey', 'white'];
  const into = Math.atan2(-M.V[0], M.V[1]);
  let n = 0;
  for (let s = 3.0; s < 46.5; s += 2.75) {
    if (s > 34.5 && s < 39.5) continue;                       // (the way to the door)
    const [x, z] = M.at(s, -5.9);
    out.push([x, z, into + ((n * 7) % 5 - 2) * 0.012, ids[n % ids.length], paints[(n * 3) % paints.length]]);
    n++;
  }
  return out;
}
export const PE_CARS = cars();

// ---------------------------------------------------------------- pictures
function render(P2, w, h) {
  P2.r(0, 0, w, h, '#e9dfcc');
  for (let y = 0.5; y < h; y += 0.5) P2.r(0, y - 0.01, w, y + 0.01, 'rgba(0,0,0,0.035)');
  P2.r(0, 0, w, 0.4, '#b7ad9d'); P2.r(0, h - 0.12, w, h, '#cfc5b3');
}
function win(P2, s0, y0, s1, y1, frameCol = '#f3f1ec') {
  P2.r(s0 - 0.07, y0 - 0.07, s1 + 0.07, y1 + 0.07, frameCol);
  P2.grad(s0, y0, s1, y1, [[0, '#8ea2ae'], [0.5, '#56687a'], [1, '#2c3540']]);
}
function paintRows(R) {
  {
    // the wing's front (m from its west end): the glazed veranda in white frames, two windows, the red door
    const Q = R.PIRF.P, w = R.PIRF.m, h = R.PIRF.h;
    render(Q, w, h);
    Q.r(0.3, 0.4, 7.4, 3.0, '#f4f2ee');
    for (let i = 0; i < 5; i++) { const s0 = 0.5 + i * 1.38; Q.grad(s0, 0.9, s0 + 1.2, 2.85, [[0, '#9db0bb'], [0.5, '#61758a'], [1, '#2f3945']]); Q.r(s0, 1.95, s0 + 1.2, 2.02, '#f4f2ee'); }
    Q.r(0.3, 0.4, 7.4, 0.85, '#dcd6cc');
    win(Q, 8.2, 1.0, 9.4, 2.5); win(Q, 9.8, 1.0, 10.6, 2.5);
    Q.r(11.0, 0.4, 12.2, 2.6, '#a13a2f'); Q.r(11.12, 0.45, 12.08, 2.5, '#b9483a');
    Q.grad(11.25, 1.3, 11.95, 2.35, [[0, '#8ea2ae'], [1, '#3a4652']]);
    win(Q, 15.4, 1.0, 16.4, 2.5);
  }
  {
    const Q = R.PIRS.P, w = R.PIRS.m, h = R.PIRS.h;
    render(Q, w, h);
    win(Q, 2.0, 1.1, 3.0, 2.4); win(Q, 7.0, 1.1, 8.0, 2.4);
  }
  {
    // the band of windows along the front slope: light wood frames
    const Q = R.CLER.P, w = R.CLER.m, h = R.CLER.h;
    Q.r(0, 0, w, h, '#c9a16f');
    for (let i = 0; i < 6; i++) { const s0 = 2.2 + i * 2.0; Q.grad(s0, 0.18, s0 + 1.7, h - 0.16, [[0, '#a9bcc6'], [1, '#4a5a68']]); }
    Q.r(0, 0, w, 0.08, '#a88457'); Q.r(0, h - 0.08, w, h, '#a88457');
  }
  {
    // navy boarding, upright, a dark window
    const Q = R.NAVY.P, w = R.NAVY.m, h = R.NAVY.h;
    Q.r(0, 0, w, h, '#3d4c60');
    for (let s = 0.15; s < w; s += 0.15) Q.r(s - 0.012, 0, s + 0.012, h, 'rgba(0,0,0,0.12)');
    Q.r(0, 0, w, 0.35, '#5b6068');
    win(Q, 2.4, 1.0, 3.6, 2.4, '#2f3b4a'); win(Q, 5.0, 3.8, 6.2, 5.0, '#2f3b4a');
  }
  {
    // the block behind: grey cladding, a plain door
    const Q = R.GREYC.P, w = R.GREYC.m, h = R.GREYC.h;
    Q.r(0, 0, w, h, '#9ba1a8');
    for (let s = 0.6; s < w; s += 0.6) Q.r(s - 0.015, 0, s + 0.015, h, 'rgba(0,0,0,0.08)');
    Q.r(0, 0, w, 0.3, '#6f747a'); Q.r(0, h - 0.15, w, h, '#7d8288');
    Q.r(3.0, 0.3, 4.0, 2.4, '#5f646b');
  }
}
const DW = 512, DH = 512;
const DEC = {
  pir: { x: 0, y: 0, w: 512, h: 120 },
  moigu: { x: 0, y: 130, w: 220, h: 60 },
  keskus: { x: 230, y: 130, w: 282, h: 60 },
  intrac: { x: 0, y: 200, w: 512, h: 120 },
  flag: { x: 0, y: 330, w: 200, h: 120 },
};
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    // PIROSMANI and the house's round mark (a brown figure), GRUUSIA KÖÖK under it
    const [x, y, w, h] = R(DEC.pir);
    g.fillStyle = '#7a5038'; g.beginPath(); g.arc(x + h * 0.45, y + h * 0.5, h * 0.36, 0, 7); g.fill();
    g.fillStyle = '#e9dfcc'; g.beginPath(); g.arc(x + h * 0.45, y + h * 0.5, h * 0.24, 0, 7); g.fill();
    g.fillStyle = '#7a5038'; g.fillRect(x + h * 0.38, y + h * 0.3, h * 0.14, h * 0.4);
    fit('PIROSMANI', x + w * 0.58, y + h * 0.36, w * 0.7, h * 0.46, '900', '#b23a32');
    fit('GRUUSIA KÖÖK', x + w * 0.58, y + h * 0.78, w * 0.48, h * 0.22, '700', '#b23a32');
  }
  const board = (r, t) => {
    const [x, y, w, h] = R(r);
    g.fillStyle = '#1d2024'; g.fillRect(x, y, w, h);
    g.fillStyle = '#f5f5f2'; g.fillRect(x + h * 0.06, y + h * 0.06, w - h * 0.12, h - h * 0.12);
    fit(t, x + w / 2, y + h * 0.54, w * 0.86, h * 0.62, '700', '#16181b');
  };
  board(DEC.moigu, '← MÕIGU');
  board(DEC.keskus, '↑ KESKUS, C ✈');
  {
    const [x, y, w, h] = R(DEC.intrac);
    g.fillStyle = '#1e55a8'; g.fillRect(x, y, w, h);
    g.fillStyle = '#f4f6f8'; g.fillRect(x, y + h * 0.84, w, h * 0.16);
    fit('INTRAC', x + w * 0.46, y + h * 0.44, w * 0.7, h * 0.62, '900', '#f4f6f8');
    g.beginPath(); g.moveTo(x + w * 0.84, y + h * 0.2); g.lineTo(x + w * 0.95, y + h * 0.44); g.lineTo(x + w * 0.84, y + h * 0.68); g.fill();
  }
  {
    const [x, y, w, h] = R(DEC.flag);
    g.fillStyle = '#2a63b5'; g.fillRect(x, y, w, h);
    fit('INTRAC', x + w / 2, y + h * 0.52, w * 0.8, h * 0.34, '900', '#f4f6f8');
  }
}

// a geometry from triangles of [x, y, z] corners (normals worked out), to go into the kit's parts
function tris(list, out = null) {
  if (out) list = list.map(([a, b, c]) => {
    const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
    return n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0 ? [a, c, b] : [a, b, c];
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(list.flat(2), 3));
  g.computeVertexNormals();
  return g;
}
const quad = (a, b, c, d) => [[a, b, c], [a, c, d]];

// ---------------------------------------------------------------- the place
export function createPeetriEast(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const IF = frame(FENCE[0], STRIP_U);                   // the strip: s along it, v towards Intrac
  world.addClearing({ test: (x, z) => {
    if (x < -1806 || x > -1640 || z < 6740 || z > 6860) return false;           // (the whole place's box first: cheap)
    const [s, v] = P.sv(x, z);
    if (s > -1.5 && s < LEN + 1.5 && v > -19 && v < 1.5) return true;
    const [a, b] = GF.sv(x, z);
    if ((Math.hypot(a, b) < 1.5 || Math.hypot(a - SPAN, b) < 1.5)) return true;
    const [c, d] = IF.sv(x, z);
    if (c > -1 && c < 34 && d > -7 && d < 1) return true;
    return Math.hypot(x - SIGNPOST[0], z - SIGNPOST[1]) < 2;
  } });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  const MF = MACHINES.map(([x, z]) => frame([x - FACE[0] * 1.2, z - FACE[1] * 1.2], FACE));
  world.addSolids([
    solid(GF, 0, 0, 0.5, 0.5), solid(GF, SPAN, 0, 0.5, 0.5),
    ...MF.map((F) => solid(F, 0, 0, 3.6, 2.4)),
    { x: SIGNPOST[0], z: SIGNPOST[1], yaw: 0, hx: 0.8, hz: 0.8 },
    ...FLAGS.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.12, hz: 0.12 })),
  ]);
  { const prev = world.signSkip; world.signSkip = (x, z) => { const [s, v] = P.sv(x, z); return (s > -4 && s < LEN + 4 && v > -20 && v < 4) || (prev ? prev(x, z) : false); }; }

  let built = false, done = false;
  const decalPos = [], decalUv = [], decalNor = [], decalIdx = [];
  function decal(a, b, y0, y1, R, out = 0.06) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
    const A2 = [a[0] + nx * out, a[1] + nz * out], B2 = [b[0] + nx * out, b[1] + nz * out], o = decalPos.length / 3;
    decalPos.push(A2[0], y0, A2[1], B2[0], y0, B2[1], B2[0], y1, B2[1], A2[0], y1, A2[1]);
    const u0 = R.x / DW, u1 = (R.x + R.w) / DW, v0 = 1 - (R.y + R.h) / DH, v1 = 1 - R.y / DH;
    decalUv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    for (let q = 0; q < 4; q++) decalNor.push(nx, 0, nz);
    decalIdx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const k = paintScale();
    const RA = rowAtlas({ PIRF: [WING, 3.3], PIRS: [12, 3.3], CLER: [16, 1.1], NAVY: [8, 7.6], GREYC: [8, 6.6] }, 512, k);
    paintRows(RA.rows);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.2, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide });
    const ws = rowStrips(RA.rows);

    // ---- Pirosmani
    {
      const G = h(...P.at(8, -3)), at3 = (s, v, y) => { const [x, z] = P.at(s, v); return [x, G + y, z]; };
      const low = G - 0.35, EAVE = 3.3;
      // the wing's walls: the front, the west end and the back (beige); its east end meets the navy part
      const wing = [P.at(0, 0), P.at(WING, 0), P.at(WING, -DEEP), P.at(0, -DEEP)];
      ws.prism(wing, low, G + EAVE, (i) => (i === 0 ? 'PIRF' : i === 1 ? null : 'PIRS'), 0.02, low - G);
      // its roof: the front slope, the band of windows, the upper slope to the ridge and down the back; the gables
      const T = [], s0 = -0.4, s1 = WING + 0.05;
      T.push(...quad(at3(s0, 0.5, 3.0), at3(s1, 0.5, 3.0), at3(s1, -2.6, 4.9), at3(s0, -2.6, 4.9)));
      T.push(...quad(at3(s0, -2.4, 6.0), at3(s1, -2.4, 6.0), at3(s1, -4.6, 7.2), at3(s0, -4.6, 7.2)));
      T.push(...quad(at3(s0, -4.6, 7.2), at3(s1, -4.6, 7.2), at3(s1, -7.6, 5.0), at3(s0, -7.6, 5.0)));
      const roof = tris(T, [0, 1, 0]); p.add(roof, 0x55585c, 0, 0, 0); roof.dispose();
      // the band's sill and head (thin dark-grey ledges)
      A.box(P, WING / 2, -2.5, WING + 0.4, 0.35, 4.85, 4.95, 0x4a4d51, G); A.box(P, WING / 2, -2.5, WING + 0.4, 0.4, 5.95, 6.05, 0x4a4d51, G);
      const out = (dir, up = 0) => [dir[0], up, dir[1]];
      const gable = (s, dir) => {
        const pts = [[0, EAVE], [-2.6, 4.9], [-2.6, 6.0], [-4.6, 7.2], [-7.1, 5.33], [-7.1, EAVE]].map(([v, y]) => at3(s, v, y));
        const L = []; for (let i = 1; i < pts.length - 1; i++) L.push([pts[0], pts[i], pts[i + 1]]);
        const g = tris(L, out(dir)); p.add(g, 0xe6dccb, 0, 0, 0); g.dispose();
      };
      gable(0, [-P.U[0], -P.U[1]]); gable(WING, P.U);
      ws.face(P.at(0.4, -2.55), P.at(WING - 0.4, -2.55), G + 4.9, G + 6.0, 'CLER');
      // the navy end, set back a little, its roof rising to the east; the link and the navy block behind
      const nv = [P.at(WING, -0.6), P.at(LEN, -0.6), P.at(LEN, -DEEP), P.at(WING, -DEEP)];
      ws.prism(nv, low, G + 6.4, () => 'NAVY', 0.02, low - G);
      { const g = tris(quad(at3(WING - 0.2, -0.2, 6.4), at3(LEN + 0.3, -0.2, 7.9), at3(LEN + 0.3, -7.4, 7.9), at3(WING - 0.2, -7.4, 6.4)), [0, 1, 0]); p.add(g, 0x4a4d51, 0, 0, 0); g.dispose(); }
      {                                    // (the walls go up under the roof rising to the east)
        const g1 = tris(quad(at3(LEN, -0.6, 6.4), at3(LEN, -DEEP, 6.4), at3(LEN, -DEEP, 7.9), at3(LEN, -0.6, 7.9)), out(P.U));
        const g2 = tris([[at3(WING, -0.6, 6.4), at3(LEN, -0.6, 6.4), at3(LEN, -0.6, 7.9)]], out(P.V));
        const g3 = tris([[at3(WING, -DEEP, 6.4), at3(LEN, -DEEP, 6.4), at3(LEN, -DEEP, 7.9)]], out([-P.V[0], -P.V[1]]));
        for (const g of [g1, g2, g3]) { p.add(g, 0x3d4c60, 0, 0, 0); g.dispose(); }
      }
      const back = [P.at(8.3, -10.9), P.at(19.4, -10.9), P.at(19.4, -17.6), P.at(8.3, -17.6)];
      ws.prism(back, low, G + 6.6, () => 'GREYC', 0.02, low - G);
      { const g = lid(back, G + 6.6); p.add(g, 0x55585c, 0, 0, 0); g.dispose(); }
      A.box(P, 13.85, -9.0, 11.1, 4.0, -0.35, 4.0, 0x9ba1a8, G);
      A.box(P, 13.85, -9.0, 11.3, 4.2, 4.0, 4.15, 0x55585c, G);
      p.add(new THREE.CylinderGeometry(0.16, 0.16, 1.6, 8), 0x8c8f93, ...at3(13.2, -5.6, 7.6));          // the vents
      A.box(P, 16.0, -5.0, 0.7, 0.7, 6.6, 7.9, 0x8c8f93, G);
      // the sign over the door's right
      decal(P.at(12.4, 0.02), P.at(16.9, 0.02), G + 1.75, G + 1.75 + (4.5 * DEC.pir.h) / DEC.pir.w, DEC.pir, 0.02);
    }
    yield;

    // ---- the signal gantry: two legs, the beam, the boards and the heads facing the cars coming into town
    {
      const gy = Math.min(h(...GR), h(...GL)), BEAM = 6.3;
      for (const s of [0, SPAN]) A.box(GF, s, 0, 0.32, 0.32, -0.3, BEAM + 0.3, 0x8f9398, h(...GF.at(s, 0)));
      A.box(GF, SPAN / 2, 0, SPAN + 0.3, 0.28, BEAM - 0.12, BEAM + 0.16, 0x8f9398, gy);
      A.box(GF, SPAN / 2, 0, SPAN - 0.3, 0.06, BEAM - 0.7, BEAM - 0.62, 0x8f9398, gy);      // (the lower rail of the truss)
      for (let s = 0.6; s < SPAN; s += 1.2) A.box(GF, s, 0, 0.06, 0.06, BEAM - 0.66, BEAM - 0.1, 0x8f9398, gy);
      // boards hang on the beam's south face (v < 0, towards the cars): ← MÕIGU over the left lanes, ↑ KESKUS in the middle
      const bd = (sA, sB, y0, y1, R) => {
        A.box(GF, (sA + sB) / 2, -0.2, Math.abs(sB - sA) + 0.1, 0.08, y0 - 0.05, y1 + 0.05, 0x2a2d31, gy);
        decal(GF.at(sA, -0.25), GF.at(sB, -0.25), gy + y0, gy + y1, R, 0.0);
      };
      bd(SPAN - 1.7, SPAN - 4.0, BEAM - 0.55, BEAM + 0.1, DEC.moigu);
      bd(SPAN - 6.6, SPAN - 9.6, BEAM - 0.55, BEAM + 0.1, DEC.keskus);
      // the heads: on the beam over the right lane, low on each leg
      const head = (s, y0) => {
        A.box(GF, s, -0.3, 0.36, 0.3, y0, y0 + 1.05, 0x23262b, gy);
        A.box(GF, s, -0.12, 0.6, 0.04, y0 - 0.1, y0 + 1.15, 0x2c2f34, gy);
        [0x5a2622, 0x5c4a22, 0x8fe09a].forEach((c, i) => A.box(GF, s, -0.46, 0.2, 0.04, y0 + 0.82 - i * 0.33, y0 + 1.0 - i * 0.33, c, gy));
      };
      head(SPAN - 10.6, BEAM - 1.25); head(0.05, 2.6); head(SPAN - 0.05, 2.6);
    }
    yield;

    // ---- Intrac: the machines on their strip, the fence, the signpost, the flags
    {
      const orange = 0xdc7a3c, yellow = 0xe6c35a, dark = 0x2e3033, glass = 0x33414d;
      const tilt = (F, s, y, len, t, w, pitch, c, gy) => {
        const g = new THREE.BoxGeometry(len, t, w).translate(len / 2, 0, 0).rotateZ(pitch);
        const [x, z] = F.at(s, 0); p.add(g, c, x, gy + y, z, F.YAW); g.dispose();
      };
      const wheel = (F, s, v, r, w, gy) => { const g = new THREE.CylinderGeometry(r, r, w, 10).rotateX(Math.PI / 2); const [x, z] = F.at(s, v); p.add(g, 0x232427, x, gy + r, z, F.YAW); g.dispose(); };
      MACHINES.forEach(([, , kind, col], i) => {
        const F = MF[i], gy = h(...F.at(0, 0));
        if (kind === 'dig' || kind === 'mini') {
          const big = kind === 'dig', q = big ? 1 : 0.6, c = col || orange;
          for (const v of [-1.0 * q, 1.0 * q]) A.box(F, 0, v, 3.2 * q, 0.55 * q, 0, 0.75 * q, dark, gy);
          A.box(F, -0.2 * q, 0, 2.6 * q, 2.2 * q, 0.8 * q, 1.75 * q, c, gy);
          A.box(F, -1.3 * q, 0, 0.6 * q, 2.2 * q, 0.8 * q, 1.9 * q, c, gy);                  // the counterweight
          A.box(F, 0.5 * q, -0.55 * q, 1.0 * q, 0.95 * q, 1.75 * q, 3.2 * q, c, gy);         // the cab
          A.box(F, 0.55 * q, -0.55 * q, 1.0 * q, 0.97 * q, 2.25 * q, 3.05 * q, glass, gy);
          tilt(F, 0.9 * q, 1.5 * q, 3.8 * q, 0.45 * q, 0.42 * q, 1.15, c, gy);                // the boom up, the stick down
          const tipS = 0.9 * q + 3.8 * q * Math.cos(1.15), tipY = 1.5 * q + 3.8 * q * Math.sin(1.15);
          tilt(F, tipS, tipY, 2.6 * q, 0.35 * q, 0.36 * q, -1.45, c, gy);
          const bS = tipS + 2.6 * q * Math.cos(-1.45), bY = tipY + 2.6 * q * Math.sin(-1.45);
          A.box(F, bS + 0.2 * q, 0, 0.7 * q, 1.0 * q, bY - 0.7 * q, bY, dark, gy);           // the bucket
        } else if (kind === 'loader') {
          for (const [s, v] of [[-1.1, -0.95], [-1.1, 0.95], [1.1, -0.95], [1.1, 0.95]]) wheel(F, s, v, 0.62, 0.45, gy);
          A.box(F, 0, 0, 3.4, 1.6, 0.7, 1.6, yellow, gy);
          A.box(F, -1.1, 0, 1.4, 1.5, 1.6, 2.2, yellow, gy);
          A.box(F, 0.1, 0, 1.1, 1.2, 1.6, 2.9, glass, gy); A.box(F, 0.1, 0, 1.2, 1.3, 2.9, 3.0, yellow, gy);
          tilt(F, 0.9, 1.1, 1.6, 0.25, 1.4, 0.25, yellow, gy);
          A.box(F, 2.6, 0, 0.6, 2.2, 0.15, 0.95, dark, gy);
        } else if (kind === 'roller') {
          { const g = new THREE.CylinderGeometry(0.7, 0.7, 1.7, 14).rotateX(Math.PI / 2); const [x2, z2] = F.at(1.1, 0); p.add(g, 0x8a8d90, x2, gy + 0.7, z2, F.YAW); g.dispose(); }
          A.box(F, 1.1, 0, 1.0, 1.9, 0.9, 1.15, yellow, gy);
          wheel(F, -1.0, -0.75, 0.55, 0.4, gy); wheel(F, -1.0, 0.75, 0.55, 0.4, gy);
          A.box(F, -0.8, 0, 1.6, 1.2, 0.6, 1.5, yellow, gy);
          A.box(F, -0.6, 0, 0.9, 1.0, 1.5, 2.4, glass, gy); A.box(F, -0.6, 0, 1.1, 1.2, 2.4, 2.5, yellow, gy);
        } else if (kind === 'tractor') {
          wheel(F, -0.9, -0.85, 0.75, 0.45, gy); wheel(F, -0.9, 0.85, 0.75, 0.45, gy); wheel(F, 1.1, -0.75, 0.45, 0.35, gy); wheel(F, 1.1, 0.75, 0.45, 0.35, gy);
          A.box(F, 0.6, 0, 1.9, 0.9, 0.6, 1.4, 0x3f6f52, gy);
          A.box(F, -0.8, 0, 1.1, 1.2, 0.9, 2.6, glass, gy); A.box(F, -0.8, 0, 1.3, 1.4, 2.6, 2.75, 0x3f6f52, gy);
        } else {
          wheel(F, -0.5, -0.65, 0.35, 0.3, gy); wheel(F, -0.5, 0.65, 0.35, 0.3, gy); wheel(F, 0.5, -0.65, 0.35, 0.3, gy); wheel(F, 0.5, 0.65, 0.35, 0.3, gy);
          A.box(F, 0, 0, 1.8, 1.1, 0.35, 1.2, yellow, gy);
          A.box(F, -0.1, 0, 0.9, 0.9, 1.2, 2.0, glass, gy);
          A.box(F, 1.2, 0, 0.4, 1.5, 0.1, 0.6, dark, gy);
        }
      });
      A.mesh(FENCE, 1.8);
      // the signpost: two steel legs, ladders of cross bars, INTRAC on both faces at the top
      const SF = frame(SIGNPOST, STRIP_U), sy = h(...SIGNPOST);
      for (const s of [-1.2, 1.2]) A.box(SF, s, 0, 0.22, 0.22, -0.3, 9.2, 0x6b6e73, sy);
      for (const y of [2.5, 4.5, 6.5]) A.box(SF, 0, 0, 2.4, 0.12, y, y + 0.12, 0x6b6e73, sy);
      A.box(SF, 0, 0, 2.9, 0.3, 7.6, 9.25, 0x1e55a8, sy);
      decal(SF.at(-1.45, 0.16), SF.at(1.45, 0.16), sy + 7.65, sy + 9.2, DEC.intrac, 0.0);
      decal(SF.at(1.45, -0.16), SF.at(-1.45, -0.16), sy + 7.65, sy + 9.2, DEC.intrac, 0.0);
      for (const [x, z] of FLAGS) {
        const y = h(x, z);
        p.add(new THREE.CylinderGeometry(0.05, 0.07, 9, 6), 0xe8eaec, x, y + 4.5, z);
        const FF = frame([x, z], STRIP_U);
        decal(FF.at(0.06, 0), FF.at(1.66, 0), y + 7.6, y + 8.56, DEC.flag, 0.0);
      }
    }
    yield;
    {
      const wm = ws.mesh(new THREE.MeshLambertMaterial({ map: wallTex, side: THREE.FrontSide })); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(wallTex);
    yield 'frame';
    jobs.upload(decTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![P.at(0, 0), P.at(LEN, -DEEP), GL, MACHINES[0], SIGNPOST].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'peetri east');
    },
  };
}
