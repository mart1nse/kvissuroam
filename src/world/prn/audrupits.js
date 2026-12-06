// The Audru circuit's pit buildings seen from the paddock (Martin 6 Dec 2026, with two photos from the paddock: "back
// side of the pits, make it look real, the bulding facades etc"). Measured on the map's own 3D blocks and the Land
// Board's 2024 oblique photos (four sides), never pasted:
//   - the race control tower on the paddock side of the row: white and charcoal squares three by three on every face,
//     windows in the dark squares, a glass door at the foot, its plant on the roof; and the low block before it on the
//     pit lane, glazed to the lane (both by hand: the map's block for them is hidden);
//   - the garage rows on either side, white with a dark grey roof: wide grey sectional doors to the pit lane; to the
//     paddock a door, a window and an air conditioner a garage, each with its red number tag (22 and 23 beside the
//     tower as the photo has them, 1 at the far south east end, 31 at the north west end); the two storey block's
//     upper windows;
//   - the roof terrace from the north west block over the tower's low block to the two storey block: red railings round
//     it, the red band under its pit lane edge, the red stairs up to it along the tower's north west face;
//   - lamp posts along the paddock, a row of plain white flags, thujas in pots at the tower's foot.
// No name, crest or lettering of anybody's on any of it (Martin's rule: no Porsche, and no other sponsors).
// The red goes through the pastel paint like every place's (src/world/pastel.js). Built through the work queue in a few steps when the car comes within 700 m (it starts
// 270 m away, under GETTING READY), one small atlas and one mesh of plain colours.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours, leafyPlants } from '../streetkit.js';
import { kit } from './beach.js';

const WHITE = 0xeeeee9, ROOF = 0x6c7075, ROOF_SE = 0x7b7f85, TERRACE = 0x5d6065, RED = 0xc23b35, STEP = 0x8f9196;
const DARK = 0x33363c, POLE = 0x9aa0a8, HVAC = 0xc5c8cc, POT = 0x3d4046, FLAG = 0xf2f0ea;
const AT = [-60, 170], NEAR = 700;

// the row's own frame: r along it to the south east, p across it to the paddock (north east)
const R = [0.8161, 0.5775], PN = [0.5775, -0.8161];
const W = (r, p) => [R[0] * r + PN[0] * p, R[1] * r + PN[1] * p];
const YAW = Math.atan2(-R[1], R[0]);
// the lines of the map's blocks (its 3D houses' walls)
const PIT = -179.5, PAD = -171.6;                    // the south east row's and the low blocks' pit lane and paddock faces
const SE0 = 14.1, SE1 = 215.2, TWO0 = 35, TWO1 = 71.6;   // the south east row, and its two storey block
const B419 = [-17.9, 2.2], LOW = [2.2, 14.2];         // the north west low block and the tower's low block before it
const TOWER = { r0: 2.4, r1: 14.3, p0: -171.5, p1: -157.5, tall: 13.9 };
// the north west row: its paddock and pit lane faces as the map has them (it follows the bend)
const NW_PAD = [[-168.2, 73.6], [-163.4, 80.6], [-158.3, 87.8], [-152.3, 95.4], [-146.8, 101.9], [-135.4, 113.4], [-121.7, 124.5]];
const NW_PIT = [[-174.6, 77.6], [-171.4, 82.8], [-167.5, 88.2], [-164.6, 92.3], [-159.3, 99.5], [-152.3, 107.4], [-143, 116.8], [-134.3, 124.7], [-126.2, 130.6]];
const ROOF_419 = { pad: 8.63, pit: 8.84 }, ROOF_LOW = 8.75;

// the map's blocks there: white with dark grey roofs, no made-up windows; the tower's block hidden (built by hand)
export function audruPitsWalls(walls) {
  const row = { wall: WHITE, roof: ROOF, plain: true };
  addHouseColours(walls, '1_1', -160, -160, [
    { base: 416, x: -140, z: 105, reach: 45, ...row },
    { base: 416, x: -58, z: 174, reach: 45, ...row, roof: ROOF_SE },
    { base: 416, x: 15, z: 225, reach: 95, ...row, roof: ROOF_SE },
    { base: 419, x: -108, z: 139, reach: 22, ...row, roof: TERRACE },
    { base: 404, x: -90, z: 142, reach: 24, hide: true },
    { base: 366, x: 119, z: 235, reach: 22, wall: 0xe9e8e3, roof: 0x55585e },
  ]);
  addHouseColours(walls, '0_1', -800, -160, [{ base: 429, x: -166, z: 83, reach: 22, ...row }]);
}

// ---- painted pieces (each its own small cell, laid over the white wall only where it is)
const CELLS = {
  // a pit garage's sectional door to the lane: grey blue panels, a door let into it
  gd: [4.8, 3.9, '#c9ccd1', (P) => {
    P.r(0.1, 0, 4.7, 3.8, '#58616e');
    for (let y = 0.48; y < 3.8; y += 0.48) P.r(0.1, y - 0.02, 4.7, y + 0.02, '#4a525e');
    P.r(3.2, 0, 4.15, 2.1, '#4f5865'); P.line(3.2, 0, 3.2, 2.1, '#3e4550', 0.03); P.line(4.15, 0, 4.15, 2.1, '#3e4550', 0.03);
    P.r(3.3, 1.0, 3.4, 1.06, '#c8ccd2');
    P.r(0, 3.8, 4.8, 3.9, '#b9bdc3');
  }],
  // the same, narrower with a window, as garage 23 in the photo
  gw: [4.0, 3.5, '#c9ccd1', (P) => {
    P.r(0.08, 0, 3.92, 3.42, '#5d6571');
    for (let y = 0.46; y < 3.4; y += 0.46) P.r(0.08, y - 0.02, 3.92, y + 0.02, '#4f5763');
    P.r(1.55, 0, 2.45, 2.05, '#565f6b'); P.win(1.68, 1.25, 2.32, 1.9, { frame: '#e8eaec', glass: '#6f8196', bars: 0, fw: 0.05, sill: 0 });
  }],
  // a garage standing open (22 in the photo): its dark inside, a shelf and a car's nose in the gloom
  go: [3.0, 3.3, '#c9ccd1', (P) => {
    P.grad(0.08, 0, 2.92, 3.22, '#2b2a2b', '#3d3a36');
    P.r(0.25, 1.5, 1.1, 1.56, '#5a554e'); P.r(0.25, 2.2, 1.1, 2.26, '#5a554e');
    P.r(1.4, 0.15, 2.7, 0.75, '#4a4c52'); P.r(1.5, 0.75, 2.6, 0.95, '#3a3c41');
    P.r(0.08, 3.12, 2.92, 3.22, '#8b8f95');
  }],
  // a person's door from the paddock
  pd: [1.2, 2.35, '#d8dadd', (P) => { P.r(0.08, 0, 1.12, 2.27, '#3a3f46'); P.r(0.9, 1.0, 1.0, 1.05, '#b7bcc2'); P.win(0.3, 1.45, 0.9, 2.05, { frame: '#3a3f46', glass: '#5b6b7e', bars: 0, fw: 0.04, sill: 0 }); }],
  // a window: white frame, one upright
  pw: [1.6, 1.3, '#f4f4f1', (P) => P.win(0.06, 0.06, 1.54, 1.24, { frame: '#f6f6f3', glass: '#5d6f86', bars: 1, fw: 0.06, sill: 0.05, sc: '#dcdcd8' })],
  // the two storey block's upper windows
  uw: [1.4, 1.25, '#f4f4f1', (P) => P.win(0.05, 0.05, 1.35, 1.2, { frame: '#f6f6f3', glass: '#55677e', bars: 1, fw: 0.06, sill: 0.04, sc: '#dcdcd8' })],
  // the tower's low block to the pit lane: glass from the knee up between slim frames
  gl: [9.0, 3.0, '#e9e9e5', (P) => { P.r(0, 0, 9, 0.5, '#d4d5d2'); P.win(0.1, 0.5, 8.9, 2.9, { frame: '#3c4047', glass: '#41505f', bars: 5, fw: 0.08, sill: 0 }); }],
  // the tower's squares: white (its panels' joints), charcoal with a window, charcoal with the glass door
  tW: [4.3, 4.3, '#efefea', (P) => { P.line(0, 2.15, 4.3, 2.15, '#dedfdb', 0.03); P.line(2.15, 0, 2.15, 4.3, '#dedfdb', 0.03); P.r(0, 0, 4.3, 0.05, '#d9dad6'); }],
  tB: [4.3, 4.3, '#34373d', (P) => P.win(0.45, 0.75, 3.85, 3.55, { frame: '#2a2c31', glass: '#4e6075', bars: 2, fw: 0.08, sill: 0 })],
  tD: [4.3, 4.3, '#34373d', (P) => { P.win(0.4, 0, 2.6, 3.0, { frame: '#2a2c31', glass: '#55687d', bars: 1, fw: 0.09, sill: 0 }); P.win(2.9, 1.0, 3.9, 3.4, { frame: '#2a2c31', glass: '#4e6075', bars: 0, fw: 0.08, sill: 0 }); }],
  tT: [4.3, 1.0, '#575a60', (P) => P.r(0, 0.85, 4.3, 1.0, '#6b6e74')],
};
// the garages' number tags: red, a white number (31 small cells)
const tag = (n) => [0.44, 0.44, '#c23b35', (P) => P.text(String(n), 0.22, 0.21, 0.3, '#ffffff', '700 %px Arial, sans-serif')];

function* build(world, group, shadows) {
  const K = kit(world, group, shadows), { CK, p, bar } = K;
  const cell = (key) => { const [w, h, base, draw, ppm = 26] = key[0] === 'n' ? [...tag(+key.slice(1)), 70] : CELLS[key]; return CK.cell(key, w, 0, h, base, draw, ppm); };
  const gAt = (q, n, out = 1.5) => world.heightAt(q[0] + n[0] * out, q[1] + n[1] * out);
  // a cell laid flat on the wall: centred at c along u, its foot y over gy, on n's side
  // (`w`: as wide as that, the cell stretched to it)
  function put(key, c, u, n, gy, y = 0, w = 0) {
    const C = cell(key), o = 0.07, hw = (w || C.w) / 2;
    let a = [c[0] - u[0] * hw + n[0] * o, c[1] - u[1] * hw + n[1] * o], b = [c[0] + u[0] * hw + n[0] * o, c[1] + u[1] * hw + n[1] * o];
    if (-(b[1] - a[1]) * n[0] + (b[0] - a[0]) * n[1] < 0) [a, b] = [b, a];
    CK.put(a, b, gy + y, key);
  }
  // a railing of three broad red boards on posts from a to b (ground plan), its foot at y (as the photos have it: bold
  // bands, not thin bars)
  const BOARDS = [[0.12, 0.34], [0.48, 0.7], [0.84, 1.08]];
  function rail(a, b, y) {
    const n = [0, 0];
    for (const [y0, y1] of BOARDS) bar(a, b, n, 0, y + y0, y + y1, 0.05, RED);
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(len / 2.0));
    for (let i = 0; i <= k; i++) p.box(0.07, 1.1, 0.07, RED, a[0] + (b[0] - a[0]) * i / k, y + 0.55, a[1] + (b[1] - a[1]) * i / k);
  }
  const out = (q, s) => [q[0] + PN[0] * s, q[1] + PN[1] * s];         // (a step across the row)
  const mR = [-R[0], -R[1]], mPN = [-PN[0], -PN[1]];

  // ---- the tower and its low block before it on the pit lane (the map's block hidden)
  {
    const c = W((TOWER.r0 + TOWER.r1) / 2, (TOWER.p0 + TOWER.p1) / 2), g0 = world.heightAt(c[0], c[1]), TOP = g0 + TOWER.tall;
    const lw = TOWER.r1 - TOWER.r0, ld = TOWER.p1 - TOWER.p0;
    p.box(lw, TOP - 0.2 - (g0 - 0.3), ld, WHITE, c[0], (TOP - 0.2 + g0 - 0.3) / 2, c[1], YAW);
    p.box(lw + 0.1, 0.2, ld + 0.1, 0x8a8d92, c[0], TOP - 0.1, c[1], YAW);
    // its plant on the roof: boxes of fans and ducts, the stair's housing
    for (const [r, q, w, h, d, col] of [[5.0, -166.5, 3.2, 1.5, 4.5, HVAC], [9.5, -163, 4.2, 1.1, 2.6, HVAC], [11.6, -168.5, 2.0, 2.2, 2.4, 0xb4b8bd], [7.4, -160.5, 5.5, 0.6, 1.2, 0xa9adb2], [4.0, -160.2, 1.4, 0.9, 1.4, HVAC]]) {
      const q2 = W(r, q); p.box(w, h, d, col, q2[0], TOP + h / 2, q2[1], YAW);
    }
    const l = W((LOW[0] + LOW[1]) / 2, (PIT + TOWER.p0) / 2), gl = world.heightAt(l[0], l[1]);
    p.box(LOW[1] - LOW[0], ROOF_LOW - (gl - 0.3), TOWER.p0 - PIT, WHITE, l[0], (ROOF_LOW + gl - 0.3) / 2, l[1], YAW);
    p.box(LOW[1] - LOW[0] + 0.06, 0.08, TOWER.p0 - PIT + 0.06, TERRACE, l[0], ROOF_LOW + 0.04, l[1], YAW);
    // the squares: three by three on every face, one colour after the other round the tower
    const faces = [
      [W(TOWER.r0, TOWER.p1), W(TOWER.r1, TOWER.p1), PN],         // to the paddock
      [W(TOWER.r1, TOWER.p1), W(TOWER.r1, TOWER.p0), R],          // to the south east
      [W(TOWER.r1, TOWER.p0), W(TOWER.r0, TOWER.p0), mPN],        // to the pit lane (over the low block's roof)
      [W(TOWER.r0, TOWER.p0), W(TOWER.r0, TOWER.p1), mR],         // to the north west (the stairs before it)
    ];
    let col = 0;
    faces.forEach(([a, b, n], f) => {
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len], gy = g0 - 0.05;
      for (let k = 0; k < 3; k++, col++) {
        const c2 = [a[0] + u[0] * len * (k + 0.5) / 3, a[1] + u[1] * len * (k + 0.5) / 3];
        for (let row = 0; row < 3; row++) {
          const dark = (col + row) % 2 === 0;
          put(dark ? (f === 0 && row === 0 && k === 2 ? 'tD' : 'tB') : 'tW', c2, u, n, gy, row * 4.3, len / 3);
        }
        put('tT', c2, u, n, gy, 12.9, len / 3);
      }
      // (each square is its cell stretched to a third of the face: 4.0 to 4.7 m, edge to edge)
    });
    // the low block's glass to the pit lane, and its red band
    const lc = W((LOW[0] + LOW[1]) / 2, PIT);
    put('gl', lc, R, mPN, world.heightAt(...out(lc, -1.5)) - 0.05, 0.2);
    // thujas in pots at the tower's foot, to the paddock
    const leafy = leafyPlants(group, shadows);
    for (let k = 0; k < 5; k++) {
      const q = W(TOWER.r0 + 1.3 + k * 2.3, TOWER.p1 + 0.65), gy = world.heightAt(q[0], q[1]);
      p.box(0.55, 0.5, 0.55, POT, q[0], gy + 0.25, q[1], YAW);
      if (leafy.ok) leafy.thuja(q[0], gy + 0.48, q[1], 1.5, 0.32, k);
      K.solids.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.3, hz: 0.3, tall: 1 });
    }
    leafy.finish();
  }
  yield;

  // ---- the red stairs up to the roof terrace, along the tower's north west face, rising toward the pit lane
  {
    const rIn = TOWER.r0 - 0.12, rOut = rIn - 1.5, pa = TOWER.p1 - 2.0, pb = TOWER.p0 - 0.1;
    const foot = W((rIn + rOut) / 2, pa), g = world.heightAt(foot[0], foot[1]), top = ROOF_419.pad, rise = top - g, run = pa - pb;
    const n = Math.max(8, Math.round(rise / 0.18));
    for (let i = 0; i < n; i++) {
      const q = W((rIn + rOut) / 2, pa - (i + 0.5) * run / n);
      p.box(1.5, 0.06, run / n + 0.02, STEP, q[0], g + (i + 1) * rise / n - 0.03, q[1], YAW);
    }
    // its sides: a red stringer under each edge, the three red boards over the outer one, a hand rail along the wall
    const slope = (r, y0, t, w) => {
      const a = W(r, pa), b = W(r, pb), A = new THREE.Vector3(a[0], g + y0, a[1]), B = new THREE.Vector3(b[0], top + y0, b[1]);
      const len = A.distanceTo(B), geo = K.keep(new THREE.BoxGeometry(w, t, len));
      const m = new THREE.Matrix4().lookAt(A, B, new THREE.Vector3(0, 1, 0));
      geo.applyMatrix4(m);
      p.add(geo, RED, (A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2);
    };
    slope(rOut - 0.05, -0.2, 0.42, 0.1); slope(rIn + 0.05, -0.2, 0.42, 0.1);
    for (const [y0, y1] of BOARDS) slope(rOut - 0.05, (y0 + y1) / 2, y1 - y0, 0.06);
    slope(rIn + 0.03, 0.95, 0.06, 0.06);
    for (let i = 0; i <= 7; i++) {
      const f = i / 7, q = W(rOut - 0.04, pa - f * run), y = g + f * rise;
      p.box(0.07, 1.15, 0.07, RED, q[0], y + 0.5, q[1], YAW);
    }
    // the landing's posts down to the ground at its top end
    for (const r of [rIn, rOut]) { const q = W(r, pb + 0.3); p.box(0.12, top - g, 0.12, RED, q[0], (top + g) / 2, q[1], YAW); }
    const mid = W((rIn + rOut) / 2, (pa + pb) / 2);
    K.solids.push({ x: mid[0], z: mid[1], yaw: YAW, hx: 0.8, hz: run / 2, tall: top - g });
  }
  yield;

  // ---- the roof terrace's red rails and the red band under its pit lane edge
  {
    const y419 = (pp) => (pp > (PIT + PAD) / 2 ? ROOF_419.pad : ROOF_419.pit);
    // north west block: its paddock edge (open where the stairs come up), its north west end, its pit lane edge
    rail(W(B419[0] + 0.1, PAD - 0.1), W(TOWER.r0 - 1.75, PAD - 0.1), ROOF_419.pad);
    rail(W(B419[0] + 0.1, PIT + 0.1), W(B419[0] + 0.1, PAD - 0.1), (ROOF_419.pad + ROOF_419.pit) / 2);
    rail(W(B419[0] + 0.1, PIT + 0.1), W(LOW[0], PIT + 0.1), y419(PIT));
    // the tower's low block and the south east row up to the two storey block, both edges
    rail(W(LOW[0], PIT + 0.1), W(TWO0 - 0.1, PIT + 0.1), ROOF_LOW + 0.05);
    rail(W(SE0, PAD - 0.1), W(TWO0 - 0.1, PAD - 0.1), ROOF_LOW - 0.12);
    // the red band
    const a = W(B419[0], PIT - 0.06), b = W(TWO0, PIT - 0.06);
    bar(a, b, [0, 0], 0, ROOF_LOW - 0.55, ROOF_LOW - 0.02, 0.08, RED);
  }
  yield;

  // ---- the south east row: its 21 garages, numbered from its far end; the two storey block's upper windows
  {
    const bay = (SE1 - SE0) / 21;
    for (let k = 0; k < 21; k++) {
      const r = SE0 + bay * (k + 0.5), num = 21 - k;
      // to the paddock: the door, the window beside it, the air conditioner over that, the number by the door
      const cp = W(r - 1.2, PAD), gp = gAt(cp, PN) - 0.03;
      put('pd', cp, R, PN, gp);
      put('pw', W(r + 0.6, PAD), R, PN, gp, 1.0);
      put('n' + num, W(r - 0.25, PAD), R, PN, gp, 2.45);
      const ac = W(r + 1.4, PAD + 0.2);
      p.box(0.85, 0.6, 0.32, 0xd8dadc, ac[0], gp + 2.95, ac[1], YAW);
      // to the pit lane: the wide sectional door
      const cl = W(r, PIT);
      put('gd', cl, R, mPN, gAt(cl, mPN) - 0.03);
      if ((k & 3) === 3 && jobs.late()) yield;
    }
    for (let r = TWO0 + 1.5; r < TWO1 - 1; r += 2.6) {
      for (const [pp, n] of [[PAD, PN], [PIT, mPN]]) { const c = W(r, pp); put('uw', c, R, n, gAt(c, n) - 0.03, 5.6); }
    }
  }
  yield;

  // ---- the north west low block: garages 22 (standing open) and 23 to the paddock, two doors to the lane
  {
    const c22 = W(-3.4, PAD), g22 = gAt(c22, PN) - 0.03;
    put('go', c22, R, PN, g22); put('n22', W(-1.4, PAD), R, PN, g22, 3.35);
    const c23 = W(-11.6, PAD), g23 = gAt(c23, PN) - 0.03;
    put('gw', c23, R, PN, g23); put('n23', W(-9.1, PAD), R, PN, g23, 3.35);
    const ac = W(-6.6, PAD + 0.2);
    p.box(0.9, 0.62, 0.34, 0xd8dadc, ac[0], g22 + 1.7, ac[1], YAW);
    for (const r of [-13.0, -3.4]) { const c = W(r, PIT); put('gd', c, R, mPN, gAt(c, mPN) - 0.03); }
  }
  // ---- the north west row along the bend: a garage on each stretch of its paddock face (two on the long ones),
  // numbered on from 24 by the tower's side; a sectional door on each stretch to the pit lane
  {
    const stretches = (pts, side) => {
      const list = [];
      for (let i = 0; i + 1 < pts.length; i++) {
        const a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
        let n = [-u[1], u[0]];
        if (n[0] * side[0] + n[1] * side[1] < 0) n = [-n[0], -n[1]];
        list.push({ a, len, u, n });
      }
      return list;
    };
    let num = 24;
    for (const s of stretches(NW_PAD, PN).reverse()) {
      const k = s.len > 13 ? 2 : 1;
      for (let j = k - 1; j >= 0; j--) {
        const f = (j + 0.5) / k, c = [s.a[0] + s.u[0] * s.len * f, s.a[1] + s.u[1] * s.len * f], gy = gAt(c, s.n) - 0.03;
        const at = (d) => [c[0] + s.u[0] * d, c[1] + s.u[1] * d];
        put('pd', at(1.0), s.u, s.n, gy); put('pw', at(-0.8), s.u, s.n, gy, 1.0); put('n' + num++, at(0.15), s.u, s.n, gy, 2.45);
        const q = at(-1.9);
        p.box(0.85, 0.6, 0.32, 0xd8dadc, q[0] + s.n[0] * 0.2, gy + 2.95, q[1] + s.n[1] * 0.2, Math.atan2(-s.u[1], s.u[0]));
      }
    }
    for (const s of stretches(NW_PIT, mPN)) {
      if (s.len < 4.5) continue;
      const c = [s.a[0] + s.u[0] * s.len / 2, s.a[1] + s.u[1] * s.len / 2];
      put(s.len < 5.8 ? 'gw' : 'gd', c, s.u, s.n, gAt(c, s.n) - 0.03);
    }
  }
  yield;

  // ---- along the paddock: lamp posts by the south east row, a row of plain white flags by the north west block
  {
    for (let k = 2; k <= 20; k += 2) {
      const r = SE0 + (SE1 - SE0) / 21 * k, q = W(r, PAD + 2.2), g = world.heightAt(q[0], q[1]), arm = out(q, -0.6);
      p.box(0.16, 9.0, 0.16, POLE, q[0], g + 4.5, q[1], YAW);
      p.box(0.12, 0.1, 1.3, POLE, (q[0] + arm[0]) / 2, g + 8.9, (q[1] + arm[1]) / 2, YAW);
      p.box(0.36, 0.14, 0.6, 0x5a5e66, arm[0], g + 8.8, arm[1], YAW);
      K.solids.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.12, hz: 0.12, tall: 9 });
    }
    for (let k = 0; k < 6; k++) {
      const q = W(-17.0 + k * 1.5, PAD + 3.2), g = world.heightAt(q[0], q[1]), fl = [q[0] + R[0] * 0.38, q[1] + R[1] * 0.38];
      p.box(0.05, 6.2, 0.05, POLE, q[0], g + 3.1, q[1], YAW);
      p.box(0.7, 3.4, 0.02, FLAG, fl[0], g + 4.2, fl[1], YAW);
      K.solids.push({ x: q[0], z: q[1], yaw: YAW, hx: 0.06, hz: 0.06, tall: 6 });
    }
  }
  yield* K.finish();
}

export function createAudruPits(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - AT[0], car.z - AT[1]) > NEAR || !world.ready(...AT)) return;
      built = true;
      const group = still(new THREE.Group());
      group.name = 'audru pits';
      scene.add(group);
      jobs.add(function* () { yield* build(world, group, shadows); }, 'audru pits');
    },
  };
}
