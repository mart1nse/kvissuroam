// Sikupilli Prisma and the Alexela station by Tartu maantee (Martin, 1 Dec 2026, the "areafahle" folder: batch 2 of that
// area, from the Street View shots of August 2024 and October 2025 and the Land Board's air photo). Tallinn only.
//
// What the shots show and is built here:
//  - Prisma's front to Tartu mnt (the map's own block of Sikupilli keskus, its south west wall of 44 m and the south east
//    one round the corner): olive green perforated panels with big circles on the ground floor, a white perforated band with
//    a zigzag over it, the glazed entrance at the south east end with the my sushi, Hesburger, Mangal Grill and Välgu
//    names over it, and round the corner the glass front and ON OFF;
//  - the PRISMA name on its steel frame on the roof, green letters and the three triangles (purple, orange, amber);
//  - the tall green PRISMA pylon on the verge by the Sossimägi bus stop (its shadow on the air photo);
//  - the Balloonigaas gas bottle cabinet by the Alexela station east of it (the station is the map's own fuel station).
// Measured on the map's LOD2 blocks and the Land Board's 25 cm air photo (never pasted).
// Built through the work queue in steps when the car comes within 420 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { skinHouses } from '../houseskin.js';
import { rowAtlas, rowStrips, canvasTex } from './culture.js';

const S7 = { sec: '-5_7', x0: -4000, z0: 3680 };
const CENTRE = [-3540, 4205];

// Prisma's two walls to the road (the map's block 3591), by their ends: a on the viewer's left
const SW = { a: [-3604.1, 4155.0], b: [-3569.3, 4182.1] };          // to Tartu mnt, 44 m
const SE = { a: [-3569.3, 4182.1], b: [-3547.0, 4153.1] };          // round the corner, to the car park, 36.6 m
const mid = (w) => [(w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2];
const PICK = [-3578, 4166];                                        // the walls painted: of the block, round here
// the name on the roof: along the south west wall, set back from it
const SWF = frame(SW.a, [SW.b[0] - SW.a[0], SW.b[1] - SW.a[1]]);    // s along the front from its north west end, v: + out
const PYLON = [-3524.5, 4242.0];                                   // the PRISMA pylon on the verge
const GASCAGE = [-3522.6, 4245.5];                                 // the Balloonigaas cage by the Alexela station

const COL = { olive: '#76723f', oliveDark: '#5f5b31', white: '#eceeec', dot: '#c9cdcc', green: '#1f7a4c', glassTop: '#8fa6b2', glassLow: '#2b353d' };
function rng(seed) { let s = seed % 2147483647 || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

// ---------------------------------------------------------------- the fronts (houseskin's painter: x from the viewer's left,
// y up from the wall's ground line)
function oliveBand(P, x0, x1, y1, seed) {
  const r = rng(seed);
  P.r(x0, P.y0, x1, y1, COL.olive);
  P.r(x0, P.y0, x1, 0.45, '#3d3f3c');                                // the dark plinth
  // the perforation's big circles, a shade lighter and darker
  for (let k = 0; k < (x1 - x0) * 0.9; k++) {
    const x = x0 + r() * (x1 - x0), y = 0.8 + r() * (y1 - 1.2), rr = 0.25 + r() * 0.55;
    P.arc(x, y, rr, r() < 0.5 ? 'rgba(150,147,92,0.35)' : 'rgba(88,86,46,0.28)');
  }
  for (let x = x0 + 1.5; x < x1; x += 1.5) P.r(x - 0.015, 0.45, x + 0.015, y1, 'rgba(40,40,20,0.35)');
}
function zigzagBand(P, x0, x1, y0, y1) {
  P.r(x0, y0, x1, y1, COL.white);
  // the fine perforation, a grey haze of dots
  const step = 0.32;
  for (let y = y0 + 0.2; y < y1 - 0.1; y += step) for (let x = x0 + ((Math.round(y / step) % 2) * step) / 2; x < x1; x += step) P.r(x, y, x + 0.07, y + 0.07, COL.dot);
  // the zigzag: big chevrons left plain white, a thin dark seam along them
  const h = y1 - y0, w = h * 2.2;
  for (let x = x0 - w; x < x1; x += w) {
    P.poly([[x, y0 + 0.15], [x + w / 2, y1 - 0.25], [x + w, y0 + 0.15], [x + w - 0.45, y0 + 0.15], [x + w / 2, y1 - 0.95], [x + 0.45, y0 + 0.15]], '#f7f8f6');
  }
  P.r(x0, y0 - 0.06, x1, y0 + 0.04, '#9a9e9e');
  P.r(x0, y1 - 0.12, x1, y1, '#d9dcdb');
}
function glazing(P, x0, x1, y1) {
  P.r(x0 - 0.1, -0.05, x1 + 0.1, y1 + 0.1, '#3d4248');
  P.grad(x0, 0.05, x1, y1, COL.glassTop, COL.glassLow);
  for (let x = x0; x <= x1 + 0.01; x += 1.8) P.r(x - 0.04, 0, x + 0.04, y1, '#6e747a');
  P.r(x0, 2.6, x1, 2.66, '#6e747a');
}
// the south west front: x 0 at the north west corner (the stair tower's end), the entrance at the far end
function prismaFront(P, W) {
  const L = W.len, top = Math.min(W.eaves, P.y1), band = Math.max(3.0, Math.min(3.6, top * 0.48));
  const gl = L - 9.5;                                                 // where the entrance's glass begins
  oliveBand(P, 0, gl, band, 31);
  glazing(P, gl, L, band - 0.2);
  P.r(gl - 0.1, band - 0.25, L, band, '#4a4f55');
  zigzagBand(P, 0, L, band, top);
  // the restaurants' names on the white over the entrance and the olive's end
  const y = band + (top - band) * 0.42, s = Math.min(0.75, (top - band) * 0.3);
  P.text('my', L - 17.5, y, s * 0.8, '#3e4346', '600 %px "Helvetica Neue", Arial, sans-serif');
  P.arc(L - 16.4, y, s * 0.5, '#d8412f'); P.arc(L - 16.4, y, s * 0.3, '#3d8f3f');
  P.text('sushi', L - 14.8, y, s * 0.8, '#3e4346', '600 %px "Helvetica Neue", Arial, sans-serif');
  P.text('HESBURGER', L - 10.6, y, s * 0.75, '#d3202e', '800 %px "Arial Black", Arial, sans-serif');
  P.text('MANGAL', L - 6.6, y + s * 0.38, s * 0.62, '#d3202e', '800 %px Arial, sans-serif');
  P.text('GRILL', L - 6.6, y - s * 0.38, s * 0.62, '#d3202e', '800 %px Arial, sans-serif');
  P.text('Välgu', L - 2.8, y, s * 0.7, '#7d8a8f', 'italic 600 %px Georgia, serif');
  // the two orange round signs at the entrance
  for (const x of [gl + 1.2, gl + 3.2]) { P.arc(x, band + 0.5, 0.42, '#f1f1ef'); P.arc(x, band + 0.5, 0.34, '#ee7b2e'); }
}
// round the corner: the glass of the entrance hall, the white band, then ON OFF on grey panels
function cornerFront(P, W) {
  const L = W.len, top = Math.min(W.eaves, P.y1), band = Math.max(3.0, Math.min(3.6, top * 0.48));
  P.r(0, P.y0, L, top, '#b9bcbd');
  glazing(P, 0, Math.min(14, L), band - 0.2);
  zigzagBand(P, 0, Math.min(16, L), band, top);
  for (let x = 16; x < L; x += 1.2) P.r(x - 0.015, P.y0, x + 0.015, top, 'rgba(60,62,64,0.25)');
  if (L > 22) {
    P.r(17.2, band + 0.3, 22.6, band + 1.7, '#f2f2f0');
    P.text('ON', 18.6, band + 1.0, 0.95, '#d22b2b', '900 %px "Arial Black", Arial, sans-serif');
    P.text('OFF', 21.2, band + 1.0, 0.95, '#2b2b2b', '900 %px "Arial Black", Arial, sans-serif');
    glazing(P, 18, Math.min(L - 1, 24), 2.8);
  }
}
// the block's other low walls nearby: grey panels
function plainPanels(P, W) {
  P.r(0, P.y0, W.len, P.y1, '#b4b7b6');
  for (let x = 1.2; x < W.len; x += 1.2) P.r(x - 0.015, P.y0, x + 0.015, P.y1, 'rgba(60,62,64,0.22)');
  P.r(0, P.y0, W.len, 0.4, '#77797a');
}

// ---------------------------------------------------------------- the signs' picture
function paintSigns(R) {
  {
    // the roof name: green letters and the triangles, nothing between (cut out)
    const P = R.PR.P, m = R.PR.m, h = R.PR.h, g = P.g;
    const tri = (cx, cy, s, up, col) => {
      g.fillStyle = col; g.beginPath();
      const hh = s * 0.87;
      if (up) { g.moveTo(P.X(cx), P.Y(cy + hh / 2)); g.lineTo(P.X(cx + s / 2), P.Y(cy - hh / 2)); g.lineTo(P.X(cx - s / 2), P.Y(cy - hh / 2)); }
      g.closePath(); g.fill();
    };
    tri(2.9, h * 0.72, 2.0, true, '#8e4b86');
    tri(1.85, h * 0.27, 2.0, true, '#e86b2e');
    tri(3.95, h * 0.27, 2.0, true, '#f0a531');
    P.text('PRISMA', 4.95 + (m - 4.95) / 2, h * 0.43, h * 0.86, COL.green, '800', 0, '"Arial Rounded MT Bold", "Helvetica Neue", Arial, sans-serif');
  }
  {
    // the pylon: green, the name up it in white (read from the foot), the triangles on top, the red sikupilli panel lower down
    const P = R.PY.P, m = R.PY.m, h = R.PY.h, g = P.g;
    P.r(0, 0, m, h, COL.green);
    P.r(0, 0, m, 0.6, '#2a2f2c');
    P.r(0.12, 3.0, m - 0.12, 7.2, '#d8343a');
    g.save(); g.translate(P.X(m / 2), P.Y(5.1)); g.rotate(-Math.PI / 2);
    g.font = `800 ${0.62 * P.px}px "Helvetica Neue", Arial, sans-serif`; g.fillStyle = '#f4f6f2'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('sikupilli', 0, 0);
    g.translate(P.px * 6.4, 0); g.font = `800 ${1.35 * P.px}px "Arial Black", Arial, sans-serif`; g.fillText('PRISMA', 0, 0);
    g.restore();
    for (const [cx, cy, col] of [[m / 2, h - 0.85, '#8e4b86'], [m / 2 - 0.42, h - 1.65, '#e86b2e'], [m / 2 + 0.42, h - 1.65, '#f0a531']]) {
      g.fillStyle = col; g.beginPath(); g.moveTo(P.X(cx), P.Y(cy + 0.33)); g.lineTo(P.X(cx + 0.4), P.Y(cy - 0.36)); g.lineTo(P.X(cx - 0.4), P.Y(cy - 0.36)); g.closePath(); g.fill();
    }
  }
  {
    // the gas bottle cabinet: light blue panels, a wave along its foot, the Balloonigaas sign
    const P = R.GC.P, m = R.GC.m, h = R.GC.h;
    P.r(0, 0, m, h, '#3d8fd0');
    for (let s = 0.8; s < m; s += 0.8) P.r(s - 0.02, 0, s + 0.02, h, '#2c6ea6');
    P.r(0, 0, m, 0.35, '#2c6ea6');
    P.r(0.15, h - 0.55, m - 0.15, h - 0.12, '#f3f4f4');
    P.text('Balloonigaas', m / 2, h - 0.33, 0.24, '#1f5fb0', '700');
  }
}

// ---------------------------------------------------------------- the place
export function createSikupilli(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  world.addSolids([
    { x: PYLON[0], z: PYLON[1], yaw: 0, hx: 1.1, hz: 1.1 },
    { x: GASCAGE[0], z: GASCAGE[1], yaw: 0, hx: 1.3, hz: 0.6 },
  ]);
  world.addClearing({ test: (x, z) => Math.hypot(x - PYLON[0], z - PYLON[1]) < 2.5 || Math.hypot(x - GASCAGE[0], z - GASCAGE[1]) < 2.5 });

  let built = false, done = false;
  const near = (W, p) => Math.hypot(p[0] - W.mid[0], p[1] - W.mid[1]) < 3;
  const houses = [{
    name: 'Sikupilli Prisma (the corner to Tartu mnt)', ...S7, base: 3591, at: PICK, r: 34,
    pick: (x, z, top) => top < 46,
    spec: { kind: 'smooth', wall: [185, 188, 187], corners: false, eaves: false, floors: [], attic: null },
    walls: [{ near: PICK, within: 1e4, only: (P, W) => (near(W, mid(SW)) ? prismaFront : near(W, mid(SE)) ? cornerFront : plainPanels)(P, W) }],
  }];

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const k = paintScale();
    // ---- the fronts, painted on the map's block (their own queued job, a wall a step)
    const toRoad = (W) => W.nx * -0.668 + W.nz * 0.744;
    skinHouses(world, group, houses, { ppm: 15, far: 6, shadows, label: 'sikupilli prisma', faces: (W) => toRoad(W) > 0.4 || near(W, mid(SE)) });
    yield;

    // ---- the pictures
    const SA = rowAtlas({ PR: [16, 2.6], GC: [2.4, 2.0], PY: [2.2, 16] }, 256, k);
    paintSigns(SA.rows);
    yield;
    const tex = canvasTex(SA.cv, false);
    const ss = rowStrips(SA.rows);
    // a face whose front looks away from `inside` (face() shows its front with a on the viewer's left)
    const out = (a, b, y0, y1, row, inside, m0 = 0) => {
      const dx = b[0] - a[0], dz = b[1] - a[1], cx = (a[0] + b[0]) / 2 - inside[0], cz = (a[1] + b[1]) / 2 - inside[1];
      if (-dz * cx + dx * cz < 0) ss.face(b, a, y0, y1, row, m0); else ss.face(a, b, y0, y1, row, m0);
    };

    // ---- the PRISMA name on the roof: a steel frame, the letters on it, seen from both sides
    {
      const s0 = 12, s1 = 28, v = -2.2;
      const roofs = [s0, (s0 + s1) / 2, s1].map((s) => world.roofTop(...SWF.at(s, v - 1.5))).filter((y) => y > 30);
      const roof = roofs.length ? Math.max(...roofs) : 43.5, y0 = roof + 0.9, y1 = y0 + 2.6;
      out(SWF.at(s0, v), SWF.at(s1, v), y0, y1, 'PR', SWF.at(20, v - 5));
      out(SWF.at(s0, v - 0.03), SWF.at(s1, v - 0.03), y0, y1, 'PR', SWF.at(20, v + 5));
      const gy = roof;
      for (let s = s0 + 1; s <= s1 - 0.5; s += 3) {
        A.box(SWF, s, v - 0.35, 0.1, 0.1, 0, y1 - gy, 0xa7abae, gy);                // the posts behind the letters
        A.box(SWF, s, v - 1.6, 0.08, 2.5, 0, 0.1, 0xa7abae, gy);                    // their feet back on the roof
      }
      A.box(SWF, (s0 + s1) / 2, v - 0.35, s1 - s0, 0.08, y1 - gy - 0.1, y1 - gy, 0xa7abae, gy);
      A.box(SWF, (s0 + s1) / 2, v - 0.35, s1 - s0, 0.08, 0.85, 0.95, 0xa7abae, gy);
    }
    yield;

    // ---- the pylon on the verge
    {
      const PF = frame(PYLON, [0.83, 0.56]), gy = h(...PYLON) - 0.3, w = 2.2, d = 0.7;
      A.box(PF, 0, 0, w, d, 0, 16, 0x1f7a4c, gy);
      out(PF.at(-w / 2, -d / 2 - 0.02), PF.at(w / 2, -d / 2 - 0.02), gy, gy + 16, 'PY', PYLON);
      out(PF.at(w / 2, d / 2 + 0.02), PF.at(-w / 2, d / 2 + 0.02), gy, gy + 16, 'PY', PYLON);
    }
    // ---- the Balloonigaas gas bottle cage by the Alexela station (the station itself is the map's own fuel station)
    {
      const CF = frame(GASCAGE, [0.83, 0.56]), cy = h(...GASCAGE);
      A.box(CF, 0, 0, 2.4, 0.9, 0, 2.0, 0x3d8fd0, cy);
      A.box(CF, 0, 0, 2.5, 1.0, 2.0, 2.1, 0x6d7276, cy);
      out(CF.at(-1.2, -0.47), CF.at(1.2, -0.47), cy, cy + 2.0, 'GC', GASCAGE);
      out(CF.at(1.2, 0.47), CF.at(-1.2, 0.47), cy, cy + 2.0, 'GC', GASCAGE);
    }
    yield;
    {
      const m = ss.mesh(new THREE.MeshLambertMaterial({ map: tex, alphaTest: 0.3, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      group.add(m);
    }
    yield 'frame';
    jobs.upload(tex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (![SW.a, SE.b, PYLON, GASCAGE].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'sikupilli');
    },
  };
}
