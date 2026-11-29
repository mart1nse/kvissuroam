// Kadriorg palace and its flower garden (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air photos of
// May 2024 and the orthophoto (both to measure: nothing of them is pasted) and the LOD2 model.
// The palace and its two pavilions keep their LOD2 shapes in the palace's colours (centre.js LANDMARKS: red walls,
// green copper roofs). Behind the palace, on its axis, the formal flower garden is laid as it is:
//   - the parterre of pinkish gravel, 56 m deep and 124 m wide, painted once on one picture: eight embroidered beds
//     (orange gravel, a lawn circle in a ring, green lawn petals, dark soil scrolls, a border of box), the lawn strips
//     down the middle;
//   - the two round fountains (stone rim, water, the pedestal and its bowl and jet) and the four long pools between
//     the strips, all in stone;
//   - the white retaining wall at its far end with its balustrade, the steps at both ends and the cascade in the
//     middle; above it the upper garden's long pool in its flower border and the clipped yews in two rows.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { drapeSteps } from '../drape.js';
import { markGround, LOOK } from '../groundlook.js';
import { paintScale } from '../paintscale.js';

// the garden's frame: a from the palace's garden front out along its axis, b along the front (to the south)
const O = [-3105.1, 2775.7], A = [0.9505, 0.3107], B = [-0.3107, 0.9505];
const L = (a, b) => [O[0] + a * A[0] + b * B[0], O[1] + a * A[1] + b * B[1]];
const YAW = Math.atan2(-A[1], A[0]);
const P0 = 2.5, P1 = 58.5, PB = 62;                  // the parterre: a from P0 to P1, b within PB
const BEDS = [[20.8, -47.2], [47.0, -47.2], [20.8, -24.5], [47.0, -24.5], [20.8, 24.5], [47.0, 24.5], [20.8, 47.2], [47.0, 47.2]];
const FOUNT = [[33.9, -36.1], [33.9, 36.1]];
const POOLS = [[8, 25, -4.2], [8, 25, 4.2], [30, 46, -4.2], [30, 46, 4.2]];      // a0, a1, b (2 m wide)
const STRIPS = [[8, 25, -11], [8, 25, 11], [30, 46, -11], [30, 46, 11]];        // lawn, 3 m wide
const WALL = 60.0;
const UPPER = { a0: 74, a1: 118, w: 16 };           // the upper garden's long pool and its flower border
const YEWS = [78, 91, 104].flatMap((a) => [[a, -16], [a, 16]]);
const COL = { stone: 0xe9e6de, stone2: 0xd6d1c6, water: 0x5f8fa8, water2: 0x4f7e98, jet: 0xeef4f8, yew: 0x2f5a2e, yew2: 0x3a6a36, border: 0x9b4a5a, upper: 0xd9d4c8 };

const inGarden = (x, z) => {
  const dx = x - O[0], dz = z - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
  return a > P0 - 1 && a < UPPER.a1 + 4 && Math.abs(b) < PB + 1 && !(a > WALL + 2 && Math.abs(b) > UPPER.w / 2 + 12);
};

// the parterre's picture: pinkish gravel, the beds, the lawn strips (in metres of the frame)
function* paintParterre(g, W, H) {
  const sx = W / (P1 - P0), sy = H / (2 * PB);
  const X = (a) => (a - P0) * sx, Y = (b) => (b + PB) * sy;
  g.fillStyle = '#b3a497'; g.fillRect(0, 0, W, H);
  // the gravel's grain, a few thousand specks
  let s = 7;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < 2500; k++) { g.fillStyle = r() < 0.5 ? 'rgba(90,60,50,0.18)' : 'rgba(255,240,225,0.18)'; g.fillRect(r() * W, r() * H, 1 + r() * 2, 1 + r() * 2); }
  // lawn strips
  g.fillStyle = '#5c8a3b';
  for (const [a0, a1, b] of STRIPS) g.fillRect(X(a0), Y(b - 1.5), (a1 - a0) * sx, 3 * sy);
  yield;
  // the beds: 19 m squares with the corners cut in, a lawn circle in a ring of dark soil, lawn petals on the four
  // axes, grey stone scrolls in the corners, a dark box border
  for (const [ba, bb] of BEDS) {
    g.save();
    g.translate(X(ba), Y(bb));
    g.scale(sx, sy);
    const h = 9.5, c = 2.8;
    const outline = () => {
      g.beginPath();
      g.moveTo(-h + c, -h); g.lineTo(h - c, -h); g.arc(h, -h, c, Math.PI, Math.PI / 2, true); g.lineTo(h, h - c);
      g.arc(h, h, c, -Math.PI / 2, Math.PI, true); g.lineTo(-h + c, h); g.arc(-h, h, c, 0, -Math.PI / 2, true);
      g.lineTo(-h, -h + c); g.arc(-h, -h, c, Math.PI / 2, 0, true); g.closePath();
    };
    outline(); g.fillStyle = '#cf9468'; g.fill();
    g.lineWidth = 0.45; g.strokeStyle = '#3f5a2c'; g.stroke();
    // the ring and the lawn circle
    g.beginPath(); g.arc(0, 0, 4.4, 0, Math.PI * 2); g.lineWidth = 0.5; g.strokeStyle = '#5a4234'; g.stroke();
    g.beginPath(); g.arc(0, 0, 2.6, 0, Math.PI * 2); g.fillStyle = '#5f8f3c'; g.fill();
    g.beginPath(); g.arc(0, 0, 2.6, 0, Math.PI * 2); g.lineWidth = 0.3; g.strokeStyle = '#3f5a2c'; g.stroke();
    // petals of lawn on the axes
    for (let k = 0; k < 4; k++) {
      g.save(); g.rotate((k * Math.PI) / 2);
      g.beginPath(); g.moveTo(-1.6, -5.2); g.quadraticCurveTo(0, -4.6, 1.6, -5.2); g.lineTo(1.0, -8.3); g.lineTo(-1.0, -8.3); g.closePath();
      g.fillStyle = '#5f8f3c'; g.fill(); g.lineWidth = 0.22; g.strokeStyle = '#3f5a2c'; g.stroke();
      g.restore();
    }
    // scrolls in the corners: grey stone and dark soil, mirrored
    for (let k = 0; k < 4; k++) {
      g.save(); g.rotate((k * Math.PI) / 2 + Math.PI / 4);
      for (const side of [-1, 1]) {
        g.beginPath(); g.moveTo(0, -5.0);
        g.bezierCurveTo(side * 2.6, -5.6, side * 3.4, -7.8, side * 1.4, -9.6);
        g.bezierCurveTo(side * 0.3, -10.4, side * 1.6, -11.4, side * 2.6, -10.6);
        g.lineWidth = 0.55; g.strokeStyle = '#8f877c'; g.stroke();
        g.lineWidth = 0.22; g.strokeStyle = '#4a3a30'; g.stroke();
      }
      g.beginPath(); g.arc(0, -7.0, 0.7, 0, Math.PI * 2); g.fillStyle = '#5f8f3c'; g.fill();
      g.restore();
    }
    g.restore();
    yield;
  }
  // the fountains' and pools' paved surrounds (lighter)
  g.fillStyle = 'rgba(230,220,205,0.55)';
  for (const [fa, fb] of FOUNT) { g.beginPath(); g.ellipse(X(fa), Y(fb), 6.3 * sx, 6.3 * sy, 0, 0, Math.PI * 2); g.fill(); }
  // the edges: a dark line of box round the parterre's sides
  g.strokeStyle = 'rgba(70,55,45,0.6)'; g.lineWidth = Math.max(1, 0.3 * sx); g.strokeRect(1, 1, W - 2, H - 2);
}

export function createKadriorg(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  world.addClearing({ test: inGarden });
  // the fountains' basins and the yews are solid
  const solids = [];
  for (const [fa, fb] of FOUNT) { const [x, z] = L(fa, fb); for (const k of [0, 1]) solids.push({ x, z, yaw: YAW + k * Math.PI / 4, hx: 4.9, hz: 4.9 }); }
  for (const [ya, yb] of YEWS) { const [x, z] = L(ya, yb); solids.push({ x, z, yaw: YAW, hx: 0.9, hz: 0.9 }); }
  world.addSolids(solids);

  function* build() {
    const s = paintScale();
    const W = Math.round(512 * s), H = Math.round(1024 * s);
    const cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    yield* paintParterre(cv.getContext('2d'), W, H);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    yield;
    // the parterre laid on the ground, its picture in the garden's frame
    const ring = [L(P0, -PB), L(P1, -PB), L(P1, PB), L(P0, PB)];
    const geo = yield* drapeSteps(world, [[ring]], 0.06, 1, 2.0);
    if (geo) {
      const pos = geo.attributes.position.array, uv = geo.attributes.uv.array;
      for (let i = 0, j = 0; i < pos.length; i += 3, j += 2) {
        const dx = pos[i] - O[0], dz = pos[i + 2] - O[1];
        uv[j] = ((dx * A[0] + dz * A[1]) - P0) / (P1 - P0);
        uv[j + 1] = 1 - ((dx * B[0] + dz * B[1]) + PB) / (2 * PB);
      }
      markGround(pos, LOOK.GRAVEL, 0.06);
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: tex, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, side: THREE.DoubleSide }));
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m);
    }
    yield 'frame';
    jobs.upload(tex);
    yield;

    const p = new Parts(), glow = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    const h = (a, b) => world.heightAt(...L(a, b));
    // ---- the fountains: a stone rim, the water, a pedestal with its bowl and the jet
    for (const [fa, fb] of FOUNT) {
      const [x, z] = L(fa, fb), y = h(fa, fb);
      p.add(keep(new THREE.CylinderGeometry(5.0, 5.05, 0.55, 40, 1, true)), COL.stone2, x, y + 0.2, z);
      p.add(keep(new THREE.CylinderGeometry(4.6, 4.6, 0.55, 40, 1, true)), COL.stone2, x, y + 0.2, z);
      p.add(keep(new THREE.RingGeometry(4.6, 5.0, 40).rotateX(-Math.PI / 2)), COL.stone, x, y + 0.48, z);
      p.add(keep(new THREE.CircleGeometry(4.6, 40).rotateX(-Math.PI / 2)), COL.water, x, y + 0.3, z);
      p.add(keep(new THREE.CylinderGeometry(0.45, 0.7, 1.2, 12)), COL.stone, x, y + 0.85, z);
      p.add(keep(new THREE.CylinderGeometry(1.3, 0.35, 0.45, 16)), COL.stone, x, y + 1.6, z);
      p.add(keep(new THREE.CircleGeometry(1.2, 16).rotateX(-Math.PI / 2)), COL.water2, x, y + 1.83, z);
      p.add(keep(new THREE.CylinderGeometry(0.05, 0.2, 2.4, 8)), COL.jet, x, y + 3.0, z);
      if (jobs.late()) yield;
    }
    // ---- the long pools between the lawn strips: stone kerbs and water
    for (const [a0, a1, b] of POOLS) {
      const [x, z] = L((a0 + a1) / 2, b), y = h((a0 + a1) / 2, b), len = a1 - a0;
      p.box(len, 0.35, 0.3, COL.stone, ...[x + B[0] * 1.0, y + 0.12, z + B[1] * 1.0], YAW);
      p.box(len, 0.35, 0.3, COL.stone, ...[x - B[0] * 1.0, y + 0.12, z - B[1] * 1.0], YAW);
      p.box(0.3, 0.35, 2.3, COL.stone, x + A[0] * len / 2, y + 0.12, z + A[1] * len / 2, YAW);
      p.box(0.3, 0.35, 2.3, COL.stone, x - A[0] * len / 2, y + 0.12, z - A[1] * len / 2, YAW);
      p.box(len - 0.3, 0.04, 1.7, COL.water, x, y + 0.2, z, YAW);
    }
    yield;
    // ---- the retaining wall at the far end, the balustrade on it, the steps at the ends, the cascade
    const lowAt = (b) => h(WALL - 1.5, b), upAt = (b) => Math.max(h(WALL + 2.5, b), lowAt(b) + 1.2);
    for (let b = -PB; b < PB - 0.01; b += 4) {
      const bm = b + 2, y0 = lowAt(bm) - 0.4, y1 = upAt(bm) + 0.15, [x, z] = L(WALL, bm);
      if (Math.abs(bm) < 6) continue;                                     // (the cascade's gap)
      p.box(0.7, y1 - y0, 4.02, COL.stone, x, (y0 + y1) / 2, z, YAW);
      p.box(0.85, 0.16, 4.02, COL.stone2, x, y1 + 0.08, z, YAW);
      // the balustrade: a plinth, balusters, a rail
      for (let k = 0; k < 10; k++) { const [bx, bz] = L(WALL, b + 0.2 + k * 0.4); p.add(keep(BALUSTER), COL.stone, bx, y1 + 0.16, bz); }
      p.box(0.35, 0.12, 4.02, COL.stone, x, y1 + 0.98, z, YAW);
      if (jobs.late()) yield;
    }
    // the steps at both ends, up beside the side walls
    for (const sgn of [-1, 1]) {
      const b = sgn * (PB - 3), y0 = lowAt(b), y1 = upAt(b), n = Math.max(3, Math.round((y1 - y0) / 0.17));
      for (let k = 0; k < n; k++) { const [x, z] = L(WALL - 4 + (k * 4.5) / n, b); p.box(4.5 / n + 0.02, (k + 1) * (y1 - y0) / n, 4.2, COL.stone2, x, y0 + (k + 1) * (y1 - y0) / n / 2, z, YAW); }
    }
    // the cascade: a half round of three stepped basins out from the wall, water down them, a niche behind
    {
      const y0 = lowAt(0), y1 = upAt(0), [x, z] = L(WALL, 0);
      for (let k = 0; k < 3; k++) {
        const r = 6.0 - k * 1.6, yy = y0 + ((k + 1) * (y1 - y0)) / 3.2;
        const half = keep(new THREE.CylinderGeometry(r, r, yy - y0 + 0.4, 24, 1, false, Math.PI, Math.PI));
        p.add(half, COL.stone2, x, (y0 - 0.4 + yy) / 2, z, YAW + Math.PI / 2);
        p.add(keep(new THREE.CircleGeometry(r - 0.4, 24, Math.PI, Math.PI).rotateX(-Math.PI / 2)), COL.water, x, yy + 0.02, z, YAW + Math.PI / 2);
      }
      p.box(1.0, y1 - y0 + 2.2, 12.2, COL.stone, x + A[0] * 0.6, (y0 + y1) / 2 + 1.0, z + A[1] * 0.6, YAW);
      p.box(0.2, 2.0, 2.2, COL.water2, x - A[0] * 0.02, y1 - 0.2, z - A[1] * 0.02, YAW);
      p.box(1.3, 0.3, 12.6, COL.stone2, x + A[0] * 0.6, y1 + 2.2, z + A[1] * 0.6, YAW);
    }
    // low side walls along the parterre's north and south edges
    for (const sgn of [-1, 1]) {
      for (let a = P0; a < WALL - 4; a += 4) {
        const [x, z] = L(a + 2, sgn * (PB + 0.3)), y = h(a + 2, sgn * PB);
        p.box(4.02, 0.9, 0.5, COL.stone, x, y + 0.3, z, YAW);
        p.box(4.02, 0.1, 0.62, COL.stone2, x, y + 0.8, z, YAW);
      }
    }
    yield;
    // ---- the upper garden: the long pool in a stone kerb, its flower border, the clipped yews
    {
      const am = (UPPER.a0 + UPPER.a1) / 2, len = UPPER.a1 - UPPER.a0, [x, z] = L(am, 0), y = h(am, 0);
      p.box(len + 3, 0.08, UPPER.w + 3, COL.border, x, y + 0.03, z, YAW);
      p.box(len, 0.1, UPPER.w - 4, 0x5c8a3b, x, y + 0.06, z, YAW);
      p.box(len - 6, 0.3, UPPER.w - 7, COL.stone, x, y + 0.1, z, YAW);
      p.box(len - 6.6, 0.06, UPPER.w - 7.6, COL.upper, x, y + 0.27, z, YAW);
      p.box(len - 7.4, 0.05, UPPER.w - 8.4, COL.water, x, y + 0.29, z, YAW);
      const yew = keep(new THREE.SphereGeometry(1.0, 12, 8));
      for (const [ya, yb] of YEWS) {
        const [yx, yz] = L(ya, yb), yy = h(ya, yb);
        p.add(yew, COL.yew, yx, yy + 1.2, yz);
        p.box(0.3, 0.4, 0.3, 0x5a4434, yx, yy + 0.2, yz);
        p.add(yew, COL.yew2, yx, yy + 2.0, yz);
      }
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); }
    for (const g of geos) if (g !== BALUSTER) g.dispose();
  }

  let built = false;
  const C = L(30, 0);
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - C[0], car.z - C[1]) > 450 || !world.ready(...C) || !world.ready(...L(0, -60)) || !world.ready(...L(0, 60)) || !world.ready(...L(100, 0))) return;
      built = true;
      jobs.add(build, 'kadriorg');
    },
  };
}

// a baluster: a turned post, 0.8 m (shared by all of them)
const BALUSTER = new THREE.LatheGeometry([[0.11, 0], [0.11, 0.08], [0.07, 0.14], [0.13, 0.36], [0.07, 0.6], [0.09, 0.68], [0.11, 0.72], [0.11, 0.8], [0, 0.8]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
