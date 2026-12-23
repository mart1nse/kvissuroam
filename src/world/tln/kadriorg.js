// Kadriorg's flower garden, the Ülemine aed (Martin's landmark list, 28 Nov 2026; again 30 Nov in full detail: "the
// ülemine aed with the fountains etc."), from Kaupo Kalda's drone photos of September 2020 (straight down over the
// parterre, along it from both ends, the beds close up) and the Maa-amet orthophoto (to measure; nothing pasted). The
// palace itself and its pavilions: kadripalace.js. Laid out in the garden's frame (kadrimesh.js: a from the palace's
// garden front east along the axis, b south):
//   - the parterre of pinkish gravel, 61 m deep and 129.5 m wide;
//   - eight embroidered beds of 17.5 x 19.8 m, four round each fountain and cut by a circle round it: salmon gravel,
//     the lawn circle and the four lawn panels on the axes, the red begonia wedges between grey-green scrolls in the
//     corners (one bed painted once, mirrored for the others), and in 3D the borders of white, yellow and red bedding
//     in their box edging with a clipped shrub at each gap, the four bedding arcs round the middle and the four tall clipped shrubs;
//   - the two round fountains: the stone rim, the water, the ring of jets round the tall middle one;
//   - the four long stone pools and the four lawn strips down the middle where they are on the air photo;
//   - the white terrace wall at the far end, cream panels framed in white with mascarons, the balustrade with urns on
//     its pedestals, the stairs up it on both sides of the middle, the end stairs outside the side walls, the grotto in
//     the middle: its scalloped basin, the cascade of shell rock and the bronze figure, its curved wing walls;
//   - above it the terrace walk (drivable), the raised side lawns, and the upper garden's long pool in its flower
//     border between lawns with rows of clipped shrubs.
// Built in steps through the work queue when the car comes within 500 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { drapeSteps } from '../drape.js';
import { markGround, LOOK } from '../groundlook.js';
import { paintScale } from '../paintscale.js';
import { groundTextures } from '../arhitekti.js';
import { lawnTex } from '../streetkit.js';
import { O, A, B, L, YAW, lin, atlas, Kit, balustrade } from './kadrimesh.js';
import { TALLINN, TLN_PREVIEW } from '../../city.js';
import { PLANTED, shrub } from '../plantings.js';
import { grainy, metreUV } from '../grain.js';

const P0 = 0.0, WALL = 61.0, PB0 = -65.0, PB1 = 64.5;       // the parterre: a from P0 to the wall, b from PB0 to PB1
const BED = { hu: 8.75, hv: 9.9, cu: 11.1, cv: 12.9, R: 11.9, c: 2.6 };   // half sizes (across b, along a), the cutting circle's centre and radius, corner chamfer
const BEDS = [[21.0, -47.0], [46.8, -47.0], [21.0, -24.8], [46.8, -24.8], [21.0, 24.8], [46.8, 24.8], [21.0, 47.0], [46.8, 47.0]];
const FOUNT = [[33.9, -35.9], [33.9, 35.9]];
const POOLS = [[13.0, 29.8], [38.3, 46.2]];                  // a0, a1 of each pair (pools at b +-4.8, lawns at b +-10.9)
const TERRACE = { mid: 16.15, side: 17.95, edge: 31.5 };      // the walk over the wall, the raised side lawns, where they meet
const UPPER = { a0: 75, a1: 117, hw: 5.2 };                   // the upper garden's long pool
const HEX = {
  stone: 0xeae6dc, stone2: 0xd8d2c5, water: 0x557f92, water2: 0x6b97a8, box: 0x2f4f26, cone: 0x29502a, lawn: 0x5b8f39,
  white: 0xdfe3dc, yellow: 0xe5bd35, red: 0xb3242a, orange: 0xdd7a2c, pink: 0xd76a86, wall: 0xefd8a4, rock: 0xd9ccb0,
  bronze: 0x4a3c2a, walk: 0xc9c4ba, gravel: 0xb39486, floor: 0x5f6b63, damp: 0xa9a596,
};
const COL = Object.fromEntries(Object.entries(HEX).map(([k, v]) => [k, lin(v)]));
const terraceTop = (b) => (Math.abs(b) <= TERRACE.edge ? TERRACE.mid : TERRACE.side);

// is (x, z) on the parterre or the terraces (no map trees there)
const inGarden = (x, z) => {
  const dx = x - O[0], dz = z - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
  return a > P0 - 1 && a < UPPER.a1 + 5 && b > PB0 - 1 && b < PB1 + 1 && !(a > WALL + 8 && Math.abs(b) > 28);
};

// ---------------------------------------------------------------- one bed, in metres (u across it, v along it;
// the corner at +u +v is the one cut by the circle round the fountain)
function bedOutline(inset = 0) {
  const { hu, hv, cu, cv, R, c } = BED, h = hu - inset, k = hv - inset, cc = c - inset * 0.41, r = R + inset;
  const pts = [[-h + cc, -k], [h - cc, -k], [h, -k + cc]];
  // the arc round the fountain, from the right edge to the bottom edge
  const t0 = Math.atan2(-Math.sqrt(Math.max(0, r * r - (cu - h) ** 2)), -(cu - h)), t1 = Math.atan2(-(cv - k), -Math.sqrt(Math.max(0, r * r - (cv - k) ** 2)));
  const n = 14;
  for (let i = 0; i <= n; i++) { const t = t0 + ((t1 - t0) * i) / n; pts.push([cu + Math.cos(t) * r, cv + Math.sin(t) * r]); }
  pts.push([-h + cc, k], [-h, k - cc], [-h, -k + cc]);
  return pts;
}
// where the bedding runs: the outline 0.6 m in, side by side, each trimmed at the corners and cut in the middle when
// long, a clipped ball in each gap
function bedRuns() {
  const ring = bedOutline(0.62), N = ring.length;
  const edges = [[0, 1], [1, 2], [2, 3], [3, N - 4], [N - 4, N - 3], [N - 3, N - 2], [N - 2, N - 1], [N - 1, 0]];
  const runs = [], gaps = [];
  const poly = ([i, j]) => (j > i ? ring.slice(i, j + 1) : [ring[i], ring[j]]);
  const lenOf = (pl) => pl.slice(1).reduce((t, q, k) => t + Math.hypot(q[0] - pl[k][0], q[1] - pl[k][1]), 0);
  const at = (pl, d) => {
    for (let k = 0; k < pl.length - 1; k++) { const l = Math.hypot(pl[k + 1][0] - pl[k][0], pl[k + 1][1] - pl[k][1]); if (d <= l || k === pl.length - 2) { const t = Math.min(1, d / (l || 1)); return [pl[k][0] + (pl[k + 1][0] - pl[k][0]) * t, pl[k][1] + (pl[k + 1][1] - pl[k][1]) * t]; } d -= l; }
    return pl[pl.length - 1];
  };
  const cut = (pl, d0, d1) => {
    const out = [at(pl, d0)];
    let acc = 0;
    for (let k = 0; k < pl.length - 1; k++) { acc += Math.hypot(pl[k + 1][0] - pl[k][0], pl[k + 1][1] - pl[k][1]); if (acc > d0 && acc < d1) out.push(pl[k + 1]); }
    out.push(at(pl, d1));
    return out;
  };
  for (const e of edges) {
    const pl = poly(e), len = lenOf(pl);
    gaps.push(pl[0]);
    if (len < 1.2) continue;
    if (len > 5) { runs.push(cut(pl, 0.45, len / 2 - 0.45), cut(pl, len / 2 + 0.45, len - 0.45)); gaps.push(at(pl, len / 2)); }
    else runs.push(cut(pl, 0.45, len - 0.45));
  }
  return { runs, gaps };
}

function paintBed(g, W, H) {
  const { hu, hv } = BED;
  // canvas: u from -hu..hu across, v from -hv..hv down
  g.save();
  g.scale(W / (2 * hu), H / (2 * hv));
  g.translate(hu, hv);
  const path = (pts) => { g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.closePath(); };
  const out = bedOutline(0);
  path(out); g.clip();
  g.fillStyle = '#df8b66'; g.fillRect(-hu, -hv, 2 * hu, 2 * hv);
  // the gravel's grain
  let s = 3;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < 3500; k++) { g.fillStyle = r() < 0.5 ? 'rgba(140,70,45,0.22)' : 'rgba(255,215,190,0.25)'; g.fillRect(-hu + r() * 2 * hu, -hv + r() * 2 * hv, 0.04 + r() * 0.05, 0.04 + r() * 0.05); }
  const lawn = (draw) => { draw(); g.fillStyle = '#5c9437'; g.fill(); g.lineWidth = 0.14; g.strokeStyle = '#33521f'; g.stroke(); };
  // the lawn circle in the middle
  lawn(() => { g.beginPath(); g.arc(0, 0, 1.9, 0, Math.PI * 2); });
  // four lawn panels on the axes, wider towards the edge
  for (let k = 0; k < 4; k++) {
    g.save(); g.rotate((k * Math.PI) / 2);
    const far = k % 2 ? hu : hv;
    lawn(() => { g.beginPath(); g.moveTo(-1.55, -(far - 4.4)); g.quadraticCurveTo(0, -(far - 4.7), 1.55, -(far - 4.4)); g.lineTo(2.0, -(far - 1.25)); g.quadraticCurveTo(0, -(far - 1.05), -2.0, -(far - 1.25)); g.closePath(); });
    g.restore();
  }
  // the corner motifs: a red begonia wedge pointing in, a grey-green scroll on each side of it
  for (const [su, sv] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    g.save(); g.scale(su, sv);
    g.beginPath(); g.moveTo(3.3, 3.3); g.quadraticCurveTo(4.9, 4.4, 7.1, 4.6); g.quadraticCurveTo(6.2, 6.2, 4.6, 7.1); g.quadraticCurveTo(4.4, 4.9, 3.3, 3.3); g.closePath();
    g.fillStyle = '#a3212a'; g.fill(); g.lineWidth = 0.12; g.strokeStyle = '#3c5a26'; g.stroke();
    for (let k = 0; k < 70; k++) { g.fillStyle = r() < 0.5 ? 'rgba(220,40,50,0.6)' : 'rgba(110,10,20,0.5)'; const t = r(), w = r(); g.fillRect(3.6 + t * 3.2 * (1 - w * 0.5), 3.6 + w * 3.2 * (1 - t * 0.5), 0.14, 0.14); }
    g.lineCap = 'round';
    for (const flip of [0, 1]) {
      g.save(); if (flip) { g.rotate(Math.PI / 2); g.scale(1, -1); }
      g.beginPath(); g.moveTo(2.4, 5.0); g.bezierCurveTo(3.2, 6.8, 5.0, 8.0, 7.0, 7.9); g.bezierCurveTo(7.8, 7.85, 8.0, 7.0, 7.4, 6.7); g.bezierCurveTo(7.0, 6.5, 6.6, 6.9, 6.9, 7.2);
      g.lineWidth = 0.62; g.strokeStyle = '#3c5a26'; g.stroke();
      g.lineWidth = 0.46; g.strokeStyle = '#7f9157'; g.stroke();
      g.restore();
    }
    g.restore();
  }
  // the box edging along the border bedding (the bedding itself is 3D)
  path(bedOutline(0.32)); g.lineWidth = 0.16; g.strokeStyle = '#33521f'; g.stroke();
  path(bedOutline(0.92)); g.lineWidth = 0.16; g.strokeStyle = '#33521f'; g.stroke();
  g.restore();
}

// the terrace wall's panels: cream framed in white, a mascaron with its spout in one; the grotto's shell rock
function paintPanel(mask) {
  return (g, w, h) => {
    g.fillStyle = '#eed6a2'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, 0.5, h); g.fillRect(w - 0.5, 0, 0.5, h); g.fillRect(0, 0, w, 0.25);
    g.fillStyle = 'rgba(90,70,40,0.25)'; g.fillRect(0.5, 0, 0.06, h); g.fillRect(w - 0.56, 0, 0.06, h);
    const fx = 0.95, fy = 0.65, fw = w - 1.9, fh = h - 1.25;
    g.strokeStyle = '#f6f1e6'; g.lineWidth = 0.12;
    g.beginPath(); g.moveTo(fx, fy); g.lineTo(fx + fw, fy); g.lineTo(fx + fw, fy + fh - 0.35); g.quadraticCurveTo(fx + fw, fy + fh, fx + fw - 0.35, fy + fh); g.lineTo(fx + 0.35, fy + fh); g.quadraticCurveTo(fx, fy + fh, fx, fy + fh - 0.35); g.closePath(); g.stroke();
    g.strokeStyle = 'rgba(120,90,50,0.35)'; g.lineWidth = 0.03; g.strokeRect(fx + 0.12, fy + 0.12, fw - 0.24, fh - 0.24);
    if (mask) {
      const cx = w / 2, cy = h * 0.55;
      g.beginPath(); g.ellipse(cx, cy, 0.3, 0.38, 0, 0, Math.PI * 2); g.fillStyle = '#8f8a80'; g.fill();
      g.beginPath(); g.ellipse(cx, cy + 0.45, 0.42, 0.14, 0, 0, Math.PI * 2); g.fillStyle = '#9c968b'; g.fill();
      g.fillStyle = '#5f5b55'; g.fillRect(cx - 0.14, cy + 0.08, 0.08, 0.06); g.fillRect(cx + 0.06, cy + 0.08, 0.08, 0.06);
      g.beginPath(); g.ellipse(cx, cy - 0.17, 0.09, 0.06, 0, 0, Math.PI * 2); g.fillStyle = '#34322f'; g.fill();
      g.strokeStyle = 'rgba(110,150,170,0.55)'; g.lineWidth = 0.05; g.beginPath(); g.moveTo(cx, cy - 0.22); g.lineTo(cx, 0.5); g.stroke();
    }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(60,40,20,0.14)'); gr.addColorStop(0.3, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(40,30,20,0.12)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  };
}
function paintRock(g, w, h) {
  g.fillStyle = '#ddd0b2'; g.fillRect(0, 0, w, h);
  let s = 5;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let k = 0; k < 260; k++) {
    const x = r() * w, y = r() * h, rr = 0.06 + r() * 0.22;
    g.beginPath(); g.ellipse(x, y, rr * 1.3, rr, r() * 3, 0, Math.PI * 2);
    g.fillStyle = r() < 0.5 ? 'rgba(150,130,95,0.45)' : 'rgba(255,248,230,0.5)'; g.fill();
  }
  // shells and water streaks
  for (let k = 0; k < 9; k++) {
    const x = r() * w, y = r() * h;
    for (let i = 0; i < 6; i++) { const t = (Math.PI * i) / 6; g.beginPath(); g.moveTo(x, y); g.arc(x, y, 0.25, t, t + Math.PI / 6); g.closePath(); g.fillStyle = i % 2 ? '#efe4cb' : '#c9b893'; g.fill(); }
  }
  g.strokeStyle = 'rgba(120,160,175,0.45)'; g.lineWidth = 0.05;
  for (let k = 0; k < 14; k++) { const x = r() * w; g.beginPath(); g.moveTo(x, h); g.lineTo(x + (r() - 0.5) * 0.3, 0); g.stroke(); }
}
function paintWalk(g, w, h) {
  g.fillStyle = '#cfcac0'; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(90,85,75,0.45)'; g.lineWidth = 0.03;
  for (let x = 0; x <= w; x += 0.7) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  for (let y = 0; y <= h; y += 0.7) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  let s = 9;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 20; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,255,250' : '120,115,105'},0.12)`; g.fillRect(Math.floor(r() * w / 0.7) * 0.7, Math.floor(r() * h / 0.7) * 0.7, 0.7, 0.7); }
}
const TILES = {
  panel: { w: 4.0, h: 4.0, bg: '#eed6a2', paint: paintPanel(false) },
  mask: { w: 4.0, h: 4.0, bg: '#eed6a2', paint: paintPanel(true) },
  rock: { w: 3.0, h: 3.0, bg: '#ddd0b2', paint: paintRock },
  walk: { w: 2.8, h: 2.8, bg: '#cfcac0', paint: paintWalk },
};

// ---------------------------------------------------------------- the garden
export function createKadriorg(scene, world, { shadows = true, touch = false, water = null } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // (the map's hedges and shrubs round the beds, src/world/tln/centre.js; the garden's own clipped shrubs stay)
  world.addClearing({ test: inGarden, bushes: (x, z) => inGarden(x, z) && !MINE.has(`${x},${z}`) });
  // the map's own water in the garden (the fountains' and pools' outlines) is drawn here as basins with their rims
  for (const w of world.vectors?.water || []) {
    w.polys = w.polys.filter((p) => {
      let x = 0, z = 0;
      for (const [px, pz] of p.outer) { x += px; z += pz; }
      return !inGarden(x / p.outer.length, z / p.outer.length);
    });
  }
  const seg = touch ? 4 : 6;
  RIB = touch ? 1.0 : 0.75;
  // solid: the terrace wall and its stairs, the grotto. The fountains and pools are not (Martin, 1 Dec 2026: "let me drive
  // over stuff in kadriorg"): their rims and kerbs are ground a car climbs over (slabIn, set as the build measures them)
  const solids = [];
  const box = (a, b, w, d, tall) => { const [x, z] = L(a, b); solids.push({ x, z, yaw: YAW, hx: w / 2, hz: d / 2, ...(tall ? { tall } : {}) }); };
  box(WALL + 0.35, -47.0, 0.7, 36.0); box(WALL + 0.35, 47.0, 0.7, 35.0);
  box(WALL + 0.35, -21.7, 0.7, 14.6); box(WALL + 0.35, 21.7, 0.7, 14.6);
  box(55.6, 0, 11.0, 11.4);                                    // the grotto and its basin
  for (const sg of [-1, 1]) box(59.8, sg * 36.5, 2.4, 13.0);  // the stairs up the wall
  for (const sg of [-1, 1]) box(51.0, sg * 65.4, 22.0, 0.6);  // the side walls along the end stairs
  world.addSolids(solids);
  // the terrace walk over the wall and the side lawns' edge: ground for the car (the map's ground slopes up there)
  {
    const pts = [L(WALL, -66), L(WALL, 66), L(WALL + 7.5, -66), L(WALL + 7.5, 66)];
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    world.addSlab({ x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), at: (x, z) => {
      const dx = x - O[0], dz = z - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
      if (a < WALL || b < PB0 || b > PB1) return -Infinity;
      const side = Math.abs(b) > TERRACE.edge;
      if (a > WALL + (side ? 5 : 7.2)) return -Infinity;
      return terraceTop(b);
    } });
  }

  // ground a car drives up onto, over the frame's rectangle a0..a1, b0..b1: top(a, b) the height there, -Infinity off it
  function slabIn(a0, a1, b0, b1, top) {
    const pts = [L(a0, b0), L(a1, b0), L(a0, b1), L(a1, b1)], xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    world.addSlab({ x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), at: (x, z) => {
      const dx = x - O[0], dz = z - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
      return a < a0 || a > a1 || b < b0 || b > b1 ? -Infinity : top(a, b);
    } });
  }

  function* build() {
    const s = paintScale();
    // the pictures: one bed, the wall panels and rock and walk
    const BW = Math.round(512 * s), BH = Math.round(576 * s);
    const bcv = document.createElement('canvas'); bcv.width = BW; bcv.height = BH;
    paintBed(bcv.getContext('2d'), BW, BH);
    const bedTex = new THREE.CanvasTexture(bcv);
    bedTex.colorSpace = THREE.SRGBColorSpace; bedTex.anisotropy = 8;
    yield;
    const at = atlas(TILES, 48, s, 512);
    yield* at.paint();
    const wallTex = new THREE.CanvasTexture(at.canvas);
    wallTex.colorSpace = THREE.SRGBColorSpace; wallTex.anisotropy = 4;
    yield 'frame';
    jobs.upload(bedTex);
    yield;
    jobs.upload(wallTex);
    yield;
    jobs.upload(flowers());
    yield;
    const uv = at.uv;
    const h = (a, b) => world.heightAt(...L(a, b));
    const ring = (a0, a1, b0, b1) => [L(a0, b0), L(a1, b0), L(a1, b1), L(a0, b1)];

    // ---- the parterre's gravel, the lawn strips
    const gt = groundTextures();
    const gravelMat = new THREE.MeshLambertMaterial({ map: gt.gravel.map, color: 0xc4c6c4, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    {
      const geo = yield* drapeSteps(world, [[ring(P0, WALL, PB0, PB1)]], 0.04, gt.gravel.tile, 2.0);
      if (geo) { markGround(geo, LOOK.GRAVEL, 0.04); const m = new THREE.Mesh(geo, gravelMat); m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    }
    yield;
    {
      const rings = [];
      for (const [a0, a1] of POOLS) for (const sg of [-1, 1]) rings.push([ring(a0, a1, sg * 10.9 - 1.4, sg * 10.9 + 1.4)]);
      // the upper garden's lawns either side of the pool
      for (const sg of [-1, 1]) rings.push([ring(UPPER.a0 - 3, UPPER.a1 + 3, sg > 0 ? UPPER.hw + 2.0 : -24, sg > 0 ? 24 : -UPPER.hw - 2.0)]);
      // the lawns before the palace's front, between the paths that meet at the axis (as on the air photo): the two
      // wedges either side of the straight path, the wide lawns outside the diagonals, and those past the cross paths
      for (const sg of [-1, 1]) {
        const P = (pts) => [pts.map(([a, b]) => L(a, sg * b))];
        rings.push(P([[-51.5, 2.2], [-37.2, 2.2], [-37.2, 18.8]]));
        rings.push(P([[-76, 2.2], [-56.5, 2.2], [-41.0, 23.4], [-37.2, 23.4], [-37.2, 34.6], [-76, 34.6]]));
        rings.push(P([[-76, 37.6], [-37.2, 37.6], [-37.2, 66], [-76, 66]]));
        if (TLN_PREVIEW) {                                                                  // (as measured: the bank up to the wall, either side of its steps; the lawn behind the gravel walk)
          const w = sg < 0 ? -21.0 : -21.4, a = sg < 0 ? -14.5 : -15.3, [m0, m1] = sg < 0 ? [34.3, 37.9] : [36.3, 40.0];
          rings.push(P([[-25.1, 19.3], [w, 19.3], [w, m0], [-25.1, m0]])); rings.push(P([[-25.1, m1], [w, m1], [w, 54.6], [-25.1, 54.6]]));
          rings.push(P([[a, 28.6], [-1.6, 28.6], [-1.6, 50.2], [a, 50.2]]));
          continue;
        }
        rings.push(P([[-26.5, 24.5], [-21.2, 24.5], [-21.2, 62], [-26.5, 62]]));      // the strips before the forecourt's walls
        rings.push(P([[-17.0, 28.6], [-1.6, 28.6], [-1.6, 50.2], [-17.0, 50.2]]));      // the lawns between the palace and its pavilions
      }
      const geo = yield* drapeSteps(world, rings, 0.07, 4, 2.0);
      if (geo) {
        const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: lawnTex(), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
        m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      }
    }
    yield;
    // ---- the beds, each the one picture mirrored to face its fountain
    {
      const rings = [], flips = [];
      for (const [ba, bb] of BEDS) {
        const f = FOUNT.reduce((p, q) => (Math.hypot(q[0] - ba, q[1] - bb) < Math.hypot(p[0] - ba, p[1] - bb) ? q : p));
        rings.push([ring(ba - BED.hv, ba + BED.hv, bb - BED.hu, bb + BED.hu)]);
        flips.push([ba, bb, Math.sign(f[1] - bb), Math.sign(f[0] - ba)]);
      }
      const geos = [];
      for (let i = 0; i < rings.length; i++) {
        const geo = yield* drapeSteps(world, [rings[i]], 0.1, 1, 2.0);
        if (!geo) continue;
        const [ba, bb, su, sv] = flips[i], pos = geo.attributes.position.array, t = geo.attributes.uv.array;
        for (let j = 0, k = 0; j < pos.length; j += 3, k += 2) {
          const dx = pos[j] - O[0], dz = pos[j + 2] - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
          const u = ((b - bb) * su) / BED.hu, v = ((a - ba) * sv) / BED.hv;     // -1..1, +1 towards the fountain
          t[k] = (u + 1) / 2; t[k + 1] = 1 - (v + 1) / 2;
        }
        geos.push(geo);
      }
      const merged = mergeGeos(geos);
      if (merged) {
        const m = new THREE.Mesh(merged, new THREE.MeshLambertMaterial({ map: bedTex, alphaTest: 0.5, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
        m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      }
    }
    yield 'frame';

    // ---- 3D: the bedding, cones and balls, fountains, pools, the wall, the grotto (k: vertex colours; w: the atlas)
    const k = new Kit(uv.white), w = new Kit(uv.white), fine = new Kit(uv.white), spray = new Kit(uv.white), bloom = new Kit(uv.white);
    const pools = [];               // the water: [outline in the frame, level]
    const { runs, gaps } = bedRuns();
    const CYCLE = [COL.white, COL.white, COL.yellow, COL.white, COL.white, COL.red, COL.white, COL.yellow];
    for (const [ba, bb] of BEDS) {
      const f = FOUNT.reduce((p, q) => (Math.hypot(q[0] - ba, q[1] - bb) < Math.hypot(p[0] - ba, p[1] - bb) ? q : p));
      const su = Math.sign(f[1] - bb), sv = Math.sign(f[0] - ba);
      const toF = ([u, v]) => [ba + v * sv, bb + u * su];          // bed (u, v) -> frame (a, b)
      let n = 0;
      for (const run of runs) {
        const pts = run.map(toF);
        n = ribbon(bloom, pts, (a, b) => h(a, b), 0.58, 0.36, CYCLE, n);
      }
      // the arcs of bedding round the middle, yellow and red
      for (let q = 0; q < 4; q++) {
        const pts = [];
        for (let i = 0; i <= 8; i++) { const t = (q * Math.PI) / 2 + (-0.52 + (1.04 * i) / 8); pts.push(toF([Math.cos(t) * 4.5, Math.sin(t) * 4.5])); }
        ribbon(bloom, pts, (a, b) => h(a, b), 0.62, 0.3, [COL.yellow, COL.orange, COL.yellow, COL.red], q);
      }
      // (the clipped shrubs in the gaps and the four tall ones round the middle are the map's leafy lumps: see the end)
      if (jobs.late()) yield;
    }
    yield;
    // ---- the fountains: the stone rim, the water, the jets
    for (const [fa, fb] of FOUNT) {
      // (the ground model dips where the basins are: stand them on the gravel round them)
      let y = -1e9;
      for (let i = 0; i < 12; i++) y = Math.max(y, h(fa + Math.cos(i * 0.5236) * 6, fb + Math.sin(i * 0.5236) * 6));
      // (the rim, the basin's floor a wheel's depth under the water, not the ground model's 2 m hollow, the pedestal)
      slabIn(fa - 5.5, fa + 5.5, fb - 5.5, fb + 5.5, (a, b) => { const r = Math.hypot(a - fa, b - fb); return r > 5.45 ? -Infinity : r > 4.8 ? y + 0.55 : r < 0.9 ? y + 0.8 : y + 0.02; });
      k.geo(RIM, fa, y - 0.15, fb, COL.stone);
      k.geo(FLOOR, fa, y + 0.02, fb, COL.floor);
      k.geo(DAMP, fa, y + 0.27, fb, COL.damp);
      pools.push([circle(fa, fb, 4.86, 40), y + 0.32]);
      k.geo(PEDESTAL, fa, y, fb, COL.stone2);
      spray.geo(JET, fa, y + 0.75, fb, COL.white, 0, 1, 1, 1);
      for (let i = 0; i < 10; i++) { const t = (i * Math.PI * 2) / 10; spray.geo(ARCJET, fa + Math.cos(t) * 2.4, y + 0.32, fb + Math.sin(t) * 2.4, COL.white, t + Math.PI); }
    }
    // ---- the long pools: raised stone kerbs and water
    for (const [a0, a1] of POOLS) for (const sg of [-1, 1]) {
      const b = sg * 4.8, y = Math.min(h(a0, b), h(a1, b)) - 0.1;
      slabIn(a0, a1, b - 1.1, b + 1.1, (pa, pb) => (pa > a0 + 0.28 && pa < a1 - 0.28 && Math.abs(pb - b) < 0.82 ? -Infinity : y + 0.5));
      kerbRing(k, a0, a1, b - 1.1, b + 1.1, 0.28, y, y + 0.5, y + 0.36);
      k.box(a0 + 0.28, a1 - 0.28, y + 0.03, y + 0.04, b - 0.82, b + 0.82, COL.floor, 'y0a0a1b0b1');
      pools.push([rect(a0 + 0.28, a1 - 0.28, b - 0.82, b + 0.82), y + 0.36]);
    }
    yield;

    // ---- the terrace wall: panels, coping, balustrade with urns, the walk over it
    const foot = (b) => h(WALL - 1.2, b) - 0.35;
    const masks = [-50, -14, 14, 50];
    for (let b = PB0; b < PB1 - 0.01; b += 4) {
      const b1 = Math.min(PB1, b + 4), bm = (b + b1) / 2;
      if (Math.abs(bm) < 5.6) { continue; }                           // (the grotto)
      const top = terraceTop(bm), y0 = foot(bm);
      const mask = masks.some((m) => Math.abs(m - bm) < 2), t = uv[mask ? 'mask' : 'panel'];
      w.quad([WALL, y0, b], [WALL, y0, b1], [WALL, top, b1], [WALL, top, b], [1, 1, 1], [t[0], t[1], t[0] + ((t[2] - t[0]) * (b1 - b)) / 4, t[3]], [-1, 0, 0]);
      k.box(WALL - 0.08, WALL + 0.7, top - 0.05, top + 0.14, b - 0.02, b1 + 0.02, COL.stone);
      if (mask) k.geo(BASIN, WALL - 0.02, h(WALL - 1, bm), bm, COL.stone2);
    }
    // where the walk meets the raised side lawns, the wall steps up: a pedestal face
    for (const sg of [-1, 1]) k.box(WALL - 0.08, WALL + 0.7, TERRACE.mid, TERRACE.side + 0.14, sg * TERRACE.edge - 0.35, sg * TERRACE.edge + 0.35, COL.stone);
    yield;
    for (const [b0, b1] of [[PB0, -TERRACE.edge], [-TERRACE.edge, -5.6], [5.6, TERRACE.edge], [TERRACE.edge, PB1]]) {
      const y = terraceTop((b0 + b1) / 2) + 0.14;
      balustrade(k, fine, seg, WALL + 0.3, b0, WALL + 0.3, b1, y, COL.stone, 4.0, 0.95);
      const n = Math.max(1, Math.round(Math.abs(b1 - b0) / 4.0));
      for (let i = 0; i <= n; i++) fine.geo(URN, WALL + 0.3, y + 1.07, b0 + ((b1 - b0) * i) / n, COL.stone, 0, 1.1, 1.1, 1.1);
      if (jobs.late()) yield;
    }
    // the walk itself, flagstones, and the raised side lawns' edge
    for (let b = PB0; b < PB1 - 0.01; b += 2.8) {
      const b1 = Math.min(PB1, b + 2.8), bm = (b + b1) / 2, side = Math.abs(bm) > TERRACE.edge, depth = side ? 5 : 7.2, y = terraceTop(bm);
      for (let a = WALL; a < WALL + depth - 0.01; a += 2.8) {
        const a1 = Math.min(WALL + depth, a + 2.8), t = uv.walk;
        w.quad([a, y + 0.02, b], [a1, y + 0.02, b], [a1, y + 0.02, b1], [a, y + 0.02, b1], [1, 1, 1], [t[0], t[1], t[0] + ((t[2] - t[0]) * (a1 - a)) / 2.8, t[1] + ((t[3] - t[1]) * (b1 - b)) / 2.8], [0, 1, 0]);
      }
      k.box(WALL + 0.05, WALL + depth, y - 3.0, y, b, b1, COL.stone2, 'y1');
    }
    // the raised side lawns' retaining walls along the upper garden
    for (const sg of [-1, 1]) {
      const b = sg * (TERRACE.edge + 0.35);
      k.box(WALL + 7.2, UPPER.a1 + 3, TERRACE.mid - 0.5, TERRACE.side + 0.1, b - 0.35, b + 0.35, COL.stone2);
      k.box(WALL + 7.2, UPPER.a1 + 3, TERRACE.side + 0.1, TERRACE.side + 0.22, b - 0.42, b + 0.42, COL.stone);
    }
    yield;
    // ---- the stairs up the wall on both sides of the middle, the end stairs outside the side walls
    for (const sg of [-1, 1]) {
      const n = 14, bLow = sg * 43.0, bHigh = sg * 32.0, yLow = h(58.5, bLow), yHigh = TERRACE.mid;
      for (let i = 0; i < n; i++) {
        const t0 = i / n, t1 = (i + 1) / n, y = yLow + ((yHigh - yLow) * (i + 1)) / n;
        const b0 = bLow + (bHigh - bLow) * t0, b1 = bLow + (bHigh - bLow) * t1;
        k.box(58.6, WALL, yLow - 0.3, y, Math.min(b0, b1), Math.max(b0, b1), COL.stone2);
      }
      k.box(58.6, WALL, yLow - 0.3, yHigh, Math.min(bHigh, sg * 30.0), Math.max(bHigh, sg * 30.0), COL.stone2);
      // its parapet: a sloping balustrade along the open side
      balustrade(k, fine, seg, 58.75, bLow, 58.75, bHigh, (t) => yLow + (yHigh - yLow) * t, COL.stone, 2.8, 0.95);
      // the end stairs: outside the parterre's side wall, up to the side lawns
      const be = sg * 66.6, aLow = 40.5, ne = 22;
      const yE0 = h(aLow, be), yE1 = TERRACE.side;
      for (let i = 0; i < ne; i++) {
        const a0 = aLow + ((WALL - aLow) * i) / ne, a1 = aLow + ((WALL - aLow) * (i + 1)) / ne, y = yE0 + ((yE1 - yE0) * (i + 1)) / ne;
        k.box(a0, a1, yE0 - 0.4, y, be - 1.25, be + 1.25, COL.stone2);
      }
      // the side wall between the parterre and those stairs, its balustrade climbing with them
      const bw = sg * 65.25;
      k.box(aLow - 1, WALL, h(aLow, bw) - 0.3, TERRACE.mid - 0.6, bw - 0.25, bw + 0.25, COL.stone);
      balustrade(k, fine, seg, aLow - 1, bw, WALL, bw, (t) => Math.max(h(aLow, bw) + 0.6, yE0 + (yE1 - yE0) * t + 0.1), COL.stone, 3.0, 0.95);
      if (jobs.late()) yield;
    }
    yield;
    // ---- the grotto: the scalloped basin, the cascade of shell rock, the bronze figure, the curved wing walls
    {
      const y0 = h(50.5, 0) - 0.1, yTop = TERRACE.mid;
      // the basin's outline: narrow at the front, ears, wide, then in to the cascade
      const outline = [[50.4, -2.6], [50.9, -3.6], [51.8, -4.2], [52.6, -5.3], [54.0, -5.5], [55.6, -4.9], [56.4, -3.9], [56.4, 3.9], [55.6, 4.9], [54.0, 5.5], [52.6, 5.3], [51.8, 4.2], [50.9, 3.6], [50.4, 2.6]];
      for (let i = 0; i < outline.length - 1; i++) {
        const [a0, b0] = outline[i], [a1, b1] = outline[i + 1], am = (a0 + a1) / 2, bm = (b0 + b1) / 2, len = Math.hypot(a1 - a0, b1 - b0);
        k.tbox(am, y0 + 0.32, bm, len + 0.3, 0.64, 0.4, COL.stone, Math.atan2(b1 - b0, a1 - a0));
        k.tbox(am, y0 + 0.68, bm, len + 0.36, 0.1, 0.52, COL.stone2, Math.atan2(b1 - b0, a1 - a0));
      }
      k.tbox(50.45, y0 + 0.32, 0, 0.4, 0.64, 5.6, COL.stone);
      // the water inside, in the basin's own outline (its floor under it)
      const inner = outline.map(([a, b]) => [a + (53.4 - a) * 0.06, b * 0.94]);
      for (let i = 0; i < inner.length; i++) { const [a0, b0] = inner[i], [a1, b1] = inner[(i + 1) % inner.length]; k.tri([53.4, y0 + 0.05, 0], [a0, y0 + 0.05, b0], [a1, y0 + 0.05, b1], COL.floor, null, null, null, [0, 1, 0]); }
      pools.push([inner, y0 + 0.5]);
      // the cascade: steps of shell rock rising to the wall, water down the middle
      const n = 6;
      for (let i = 0; i < n; i++) {
        const a0 = 56.4 + (i * (WALL - 56.4)) / n, a1 = WALL + 0.6, y = y0 + 0.5 + ((yTop - 0.4 - y0) * (i + 1)) / n, hw = 3.9 - i * 0.28;
        const t = uv.rock;
        w.quad([a0, y - (yTop - y0) / n, -hw], [a0, y - (yTop - y0) / n, hw], [a0, y, hw], [a0, y, -hw], [1, 1, 1], [t[0], t[1], t[2], t[1] + (t[3] - t[1]) * 0.4], [-1, 0, 0]);
        w.quad([a0, y, -hw], [a1, y, -hw], [a1, y, hw], [a0, y, hw], [1, 1, 1], t, [0, 1, 0]);
        k.box(a0 - 0.02, a0 + 0.35, y - 0.02, y + 0.04, -0.7, 0.7, COL.water2);
        spray.quad([a0 - 0.04, y - (yTop - y0) / n, -0.7], [a0 - 0.04, y - (yTop - y0) / n, 0.7], [a0 - 0.04, y, 0.7], [a0 - 0.04, y, -0.7], COL.white, null, [-1, 0, 0]);
      }
      // the wall behind it, higher, with a cornice
      k.box(WALL - 0.1, WALL + 0.6, y0, yTop + 1.6, -5.6, 5.6, COL.stone);
      k.box(WALL - 0.3, WALL + 0.7, yTop + 1.6, yTop + 1.85, -5.9, 5.9, COL.stone2);
      const tw = uv.panel;
      w.quad([WALL - 0.12, y0, -5.6], [WALL - 0.12, y0, 5.6], [WALL - 0.12, yTop + 1.6, 5.6], [WALL - 0.12, yTop + 1.6, -5.6], [1, 1, 1], tw, [-1, 0, 0]);
      // the bronze figure on its rock at the top of the cascade
      const fy = yTop - 0.1;
      k.geo(ROCK, WALL - 1.4, fy - 0.6, 0, COL.rock);
      k.geo(FIGURE, WALL - 1.4, fy + 0.3, 0, COL.bronze, Math.PI / 2);
      k.geo(HEAD, WALL - 1.4, fy + 2.2, 0, COL.bronze);
      k.tbox(WALL - 1.6, fy + 1.75, 0.45, 0.18, 0.95, 0.18, COL.bronze, 0);
      k.tbox(WALL - 1.25, fy + 1.9, -0.5, 0.18, 0.18, 0.9, COL.bronze, 0.6);
      // the curved wing walls from the basin to the terrace wall
      for (const sg of [-1, 1]) {
        let prev = null;
        for (let i = 0; i <= 10; i++) {
          const t = (i / 10) * (Math.PI / 2), a = 52.6 + Math.sin(t) * (WALL - 52.6), b = sg * (5.5 + (1 - Math.cos(t)) * 9.0);
          if (prev) {
            const am = (a + prev[0]) / 2, bm = (b + prev[1]) / 2, len = Math.hypot(a - prev[0], b - prev[1]), yy = h(am - 0.5, bm) - 0.2, turn = Math.atan2(b - prev[1], a - prev[0]);
            k.tbox(am, (yy + y0 + 1.15) / 2, bm, len + 0.1, y0 + 1.15 - yy, 0.4, COL.stone, turn);
            k.tbox(am, y0 + 1.2, bm, len + 0.15, 0.12, 0.55, COL.stone2, turn);
          }
          prev = [a, b];
        }
      }
    }
    yield;
    // ---- the upper garden: the long pool in its kerb, the flower border in box edging, rows of cones
    {
      const y = h((UPPER.a0 + UPPER.a1) / 2, 0) - 0.05, { a0, a1, hw } = UPPER;
      slabIn(a0, a1, -hw, hw, (pa, pb) => (pa > a0 + 0.35 && pa < a1 - 0.35 && Math.abs(pb) < hw - 0.35 ? -Infinity : y + 0.4));
      kerbRing(k, a0, a1, -hw, hw, 0.35, y - 0.2, y + 0.4, y + 0.22);
      k.box(a0 + 0.35, a1 - 0.35, y - 0.16, y - 0.15, -hw + 0.35, hw - 0.35, COL.floor, 'y0a0a1b0b1');
      pools.push([rect(a0 + 0.35, a1 - 0.35, -hw + 0.35, hw - 0.35), y + 0.22]);
      // the border: flowers in a ring round the pool
      const B2 = hw + 1.0;
      const loop = [[a0 - 1.0, -B2], [a1 + 1.0, -B2], [a1 + 1.0, B2], [a0 - 1.0, B2], [a0 - 1.0, -B2]];
      ribbon(bloom, loop, (a, b) => h(a, b), 1.2, 0.34, [COL.pink, COL.white, COL.red, COL.yellow, COL.white, COL.orange], 0);
    }
    yield 'frame';

    // ---- into the picture
    const plain = new THREE.MeshLambertMaterial({ vertexColors: true });
    const add = (kit, mat, cast, grain) => {
      const m = kit.mesh(mat);
      if (m) { if (grain && m.geometry) metreUV(m.geometry, grain); m.castShadow = cast && shadows; m.receiveShadow = true; group.add(m); }
      return m;
    };
    // the stone (kerbs, rims, the wall, stairs, the grotto) with the shared stone grain, laid in metres: one program
    // with the wall's own (a map and vertex colours)
    add(k, grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'stone'), true, 'stone');
    yield;
    add(w, new THREE.MeshLambertMaterial({ map: wallTex, vertexColors: true }), true);
    yield;
    fineMesh = add(fine, plain, false);
    // the bedding: its flowers and leaves in a small shared picture, each band's colour over it (the same program)
    bloomMesh = add(bloom, new THREE.MeshLambertMaterial({ map: flowers(), vertexColors: true }), false);
    yield;
    // the water: pieces of the city's own water (the ponds' clear mirror where the look runs), each at its level
    if (water) for (const [pts, y] of pools) waters.push(water(pond(pts, y), y));
    else for (const [pts, y] of pools) { const m = new THREE.Mesh(pond(pts, y), new THREE.MeshLambertMaterial({ color: HEX.water })); m.matrixAutoUpdate = false; group.add(m); }
    sprayMesh = add(spray, new THREE.MeshBasicMaterial({ color: 0xeef6fa, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }), false);
  }

  let built = false, fineMesh = null, sprayMesh = null, bloomMesh = null;
  const waters = [];
  const C = L(40, 0);
  return {
    info: () => ({ built }), group,
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - C[0], car.z - C[1]);
      if (fineMesh) fineMesh.visible = d < 380;
      if (sprayMesh) sprayMesh.visible = d < 380;
      if (bloomMesh) bloomMesh.visible = d < 380;
      for (const m of waters) m.visible = d < 600;
      if (built || d > 500 || !world.ready(...C) || !world.ready(...L(0, -66)) || !world.ready(...L(0, 66)) || !world.ready(...L(UPPER.a1, 0))) return;
      built = true;
      jobs.add(build, 'kadriorg');
    },
  };
}

// a band of bedding along a polyline in the frame: box edging on both sides, a mound of flowers between in
// patches of the colours in turn; returns where the colours have got to
let RIB = 0.75;              // (the patches' length: 1 m on phones)
function ribbon(k, pts, gh, width, tall, cols, n0) {
  let n = n0, run = n0 * 0.37;
  const hw = width / 2, T = FLOWER_M;
  for (let i = 0; i < pts.length - 1; i++) {
    const [a0, b0] = pts[i], [a1, b1] = pts[i + 1], len = Math.hypot(a1 - a0, b1 - b0);
    if (len < 0.05) continue;
    const pieces = Math.max(1, Math.round(len / RIB)), da = (a1 - a0) / len, db = (b1 - b0) / len, na = -db, nb = da;
    for (let j = 0; j < pieces; j++) {
      const t0 = (j * len) / pieces, t1 = ((j + 1) * len) / pieces;
      const p0 = [a0 + da * t0, b0 + db * t0], p1 = [a0 + da * t1, b0 + db * t1];
      const y0 = gh(...p0), y1 = gh(...p1);
      const at = (p, s, y) => [p[0] + na * s, y, p[1] + nb * s];
      const col = cols[n++ % cols.length], hump = tall * (0.85 + ((n * 7) % 5) * 0.06);
      // (the picture laid in metres along the band: u along it, v up the side and across the top)
      const u0 = run / T, u1 = (run + t1 - t0) / T;
      run += t1 - t0;
      // the sides: a low band of green edging, the flowers' colour above it
      const e = Math.min(0.12, tall * 0.3);
      for (const s of [-1, 1]) {
        k.quad(at(p0, s * hw, y0), at(p1, s * hw, y1), at(p1, s * hw, y1 + e), at(p0, s * hw, y0 + e), COL.box, [u0, 0.5, u1, 0.5 + e / T], [na * s, 0, nb * s]);
        k.quad(at(p0, s * hw, y0 + e), at(p1, s * hw, y1 + e), at(p1, s * hw, y1 + tall * 0.75), at(p0, s * hw, y0 + tall * 0.75), col, [u0, e / T, u1, (tall * 0.75) / T], [na * s, 0, nb * s]);
      }
      // the flowers: two sloping halves meeting in a ridge
      k.quad(at(p0, -hw, y0 + tall * 0.75), at(p1, -hw, y1 + tall * 0.75), at(p1, 0, y1 + hump), at(p0, 0, y0 + hump), col, [u0, 0.2, u1, 0.2 + hw / T], [-na * 0.5, 1, -nb * 0.5]);
      k.quad(at(p0, 0, y0 + hump), at(p1, 0, y1 + hump), at(p1, hw, y1 + tall * 0.75), at(p0, hw, y0 + tall * 0.75), col, [u0, 0.2 + hw / T, u1, 0.2 + 2 * hw / T], [na * 0.5, 1, nb * 0.5]);
    }
  }
  return n;
}

// a long pool's kerb round a0..a1, b0..b1, t thick, from yBot to yTop: the body, a coping a little proud of it on both
// sides and darker for a hand's width where the water stands against it (yWater)
function kerbRing(k, a0, a1, b0, b1, t, yBot, yTop, yWater) {
  const c = yTop - 0.07, o = 0.035;
  k.box(a0, a1, yBot, c, b0, b0 + t, COL.stone2); k.box(a0, a1, yBot, c, b1 - t, b1, COL.stone2);
  k.box(a0, a0 + t, yBot, c, b0 + t, b1 - t, COL.stone2); k.box(a1 - t, a1, yBot, c, b0 + t, b1 - t, COL.stone2);
  k.box(a0 - o, a1 + o, c, yTop, b0 - o, b0 + t + o, COL.stone); k.box(a0 - o, a1 + o, c, yTop, b1 - t - o, b1 + o, COL.stone);
  k.box(a0 - o, a0 + t + o, c, yTop, b0 + t + o, b1 - t - o, COL.stone, 'b0b1'); k.box(a1 - t - o, a1 + o, c, yTop, b0 + t + o, b1 - t - o, COL.stone, 'b0b1');
  const lo = yWater - 0.03, hi = Math.min(c - 0.005, yWater + 0.07), e = 0.004;
  k.quad([a0 + t, lo, b0 + t + e], [a1 - t, lo, b0 + t + e], [a1 - t, hi, b0 + t + e], [a0 + t, hi, b0 + t + e], COL.damp, null, [0, 0, 1]);
  k.quad([a0 + t, lo, b1 - t - e], [a1 - t, lo, b1 - t - e], [a1 - t, hi, b1 - t - e], [a0 + t, hi, b1 - t - e], COL.damp, null, [0, 0, -1]);
  k.quad([a0 + t + e, lo, b0 + t], [a0 + t + e, lo, b1 - t], [a0 + t + e, hi, b1 - t], [a0 + t + e, hi, b0 + t], COL.damp, null, [1, 0, 0]);
  k.quad([a1 - t - e, lo, b0 + t], [a1 - t - e, lo, b1 - t], [a1 - t - e, hi, b1 - t], [a1 - t - e, hi, b0 + t], COL.damp, null, [-1, 0, 0]);
}

// the water's outlines in the frame, and one as a flat piece in the map: up-facing, its uv in metres (x, z) as the
// city's water has it, a fan from its middle (each outline is seen whole from there)
const rect = (a0, a1, b0, b1) => [[a0, b0], [a1, b0], [a1, b1], [a0, b1]];
const circle = (a, b, r, n) => Array.from({ length: n }, (_, i) => [a + Math.cos((i / n) * Math.PI * 2) * r, b + Math.sin((i / n) * Math.PI * 2) * r]);
function pond(pts, y) {
  const n = pts.length, P = new Float32Array((n + 1) * 3), N = new Float32Array((n + 1) * 3), U = new Float32Array((n + 1) * 2), I = [];
  let ma = 0, mb = 0;
  for (const [a, b] of pts) { ma += a / n; mb += b / n; }
  [[ma, mb], ...pts].forEach(([a, b], i) => { const [x, z] = L(a, b); P.set([x, y, z], i * 3); N[i * 3 + 1] = 1; U.set([x, z], i * 2); });
  for (let i = 0; i < n; i++) {
    const j = 1 + i, q = 1 + ((i + 1) % n);
    // (wound to face up: the cross of the two edges from the middle points up the y axis)
    const ux = P[j * 3] - P[0], uz = P[j * 3 + 2] - P[2], vx = P[q * 3] - P[0], vz = P[q * 3 + 2] - P[2];
    if (uz * vx - ux * vz > 0) I.push(0, j, q); else I.push(0, q, j);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  g.setIndex(I);
  g.computeBoundingSphere();
  return g;
}

// The bedding's picture (Martin, 17 Dec 2026: "the kerbing needs character"; the bands of white, yellow and red bedding
// round the beds read as striped kerbs, each patch one flat colour): blossoms over their leaves, painted once in grey
// and green and multiplied by each patch's colour, so one picture of 128 px serves every colour. FLOWER_M metres a tile.
const FLOWER_M = 0.55;
let flowerTex = null;
function flowers() {
  if (flowerTex) return flowerTex;
  const n = 128, cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const g = cv.getContext('2d');
  let s = 77;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  // (each mark drawn again across the edges it crosses, so the picture tiles)
  const dot = (x, y, rad, fill) => { g.fillStyle = fill; for (const ox of [-n, 0, n]) for (const oy of [-n, 0, n]) { if (x + ox < -rad || x + ox > n + rad || y + oy < -rad || y + oy > n + rad) continue; g.beginPath(); g.arc(x + ox, y + oy, rad, 0, Math.PI * 2); g.fill(); } };
  // the leaves: a dark green floor, lighter leaves over it
  g.fillStyle = 'rgb(70,96,66)'; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 160; i++) { const v = r(); dot(r() * n, r() * n, 3 + r() * 5, `rgb(${85 + v * 40 | 0},${120 + v * 45 | 0},${78 + v * 25 | 0})`); }
  for (let i = 0; i < 90; i++) dot(r() * n, r() * n, 1.5 + r() * 2.5, 'rgba(30,45,28,0.55)');
  // the blossoms: clusters of small round flowers in the patch's own colour (white here), a shade under each, a
  // darker eye in some
  for (let c = 0; c < 46; c++) {
    const cx = r() * n, cy = r() * n, k = 4 + (r() * 6) | 0;
    for (let i = 0; i < k; i++) {
      const x = cx + (r() - 0.5) * 16, y = cy + (r() - 0.5) * 16, rad = 2 + r() * 2.4, v = 215 + r() * 40 | 0;
      dot(x + 0.8, y + 1.0, rad, 'rgba(25,30,20,0.35)');
      dot(x, y, rad, `rgb(${v},${v},${v - 6})`);
      dot(x - rad * 0.3, y - rad * 0.3, rad * 0.45, 'rgba(255,255,255,0.6)');
      if (r() < 0.4) dot(x, y, rad * 0.3, 'rgba(120,100,40,0.7)');
    }
  }
  flowerTex = new THREE.CanvasTexture(cv);
  flowerTex.colorSpace = THREE.SRGBColorSpace; flowerTex.wrapS = flowerTex.wrapT = THREE.RepeatWrapping; flowerTex.anisotropy = 4;
  flowerTex.name = 'kadriorg bedding';
  return flowerTex;
}

function mergeGeos(list) {
  if (!list.length) return null;
  list = list.map((g) => (g.index ? g.toNonIndexed() : g));
  let n = 0;
  for (const g of list) n += g.attributes.position.count;
  const P = new Float32Array(n * 3), U = new Float32Array(n * 2), N = new Float32Array(n * 3);
  let o = 0;
  for (const g of list) {
    const c = g.attributes.position.count;
    P.set(g.attributes.position.array, o * 3); U.set(g.attributes.uv.array, o * 2);
    if (g.attributes.normal?.itemSize === 3) N.set(g.attributes.normal.array, o * 3); else for (let i = 0; i < c; i++) N[(o + i) * 3 + 1] = 1;
    o += c; g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  g.computeBoundingSphere();
  return g;
}

// ---------------------------------------------------------------- shared shapes
const RIM = new THREE.LatheGeometry([[4.85, 0], [4.85, 0.6], [4.95, 0.68], [5.15, 0.7], [5.35, 0.62], [5.4, 0.5], [5.3, 0.4], [5.35, 0]].map(([r, y]) => new THREE.Vector2(r, y)), 40);
const FLOOR = new THREE.CircleGeometry(4.86, 40).rotateX(-Math.PI / 2);
// (the rim's inside darker a hand's width round the water line)
const DAMP = (() => {
  const g = new THREE.CylinderGeometry(4.845, 4.845, 0.1, 40, 1, true).translate(0, 0.05, 0).scale(-1, 1, 1);
  const nm = g.attributes.normal.array;
  for (let i = 0; i < nm.length; i++) nm[i] = -nm[i];        // (turned inside out: seen, and lit, from the water)
  return g;
})();
const PEDESTAL = new THREE.LatheGeometry([[0.9, 0], [0.9, 0.42], [0.6, 0.5], [0.5, 0.78], [0, 0.8]].map(([r, y]) => new THREE.Vector2(r, y)), 16);
const JET = new THREE.LatheGeometry([[0.12, 0], [0.09, 1.2], [0.05, 2.8], [0.16, 3.2], [0.3, 3.0], [0.0, 3.35]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
// a jet arcing in towards the middle: a bent tube, made as a few short pieces
const ARCJET = (() => {
  const pts = [];
  for (let i = 0; i <= 6; i++) { const t = i / 6; pts.push(new THREE.Vector3(t * 1.6, Math.sin(t * Math.PI) * 1.5, 0)); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, 0.05, 4, false);
})();
const URN = new THREE.LatheGeometry([[0.14, 0], [0.22, 0.05], [0.13, 0.12], [0.32, 0.3], [0.36, 0.46], [0.22, 0.58], [0.28, 0.63], [0.06, 0.66]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
const BASIN = new THREE.CylinderGeometry(0.75, 0.55, 0.5, 10, 1, false, Math.PI, Math.PI).translate(0, 0.25, 0);
const ROCK = new THREE.DodecahedronGeometry(1.2, 0).scale(1.2, 0.8, 1.6);
const FIGURE = new THREE.LatheGeometry([[0.0, 0], [0.32, 0.05], [0.28, 0.6], [0.22, 1.0], [0.3, 1.45], [0.26, 1.75], [0.12, 1.85], [0, 1.88]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
const HEAD = new THREE.SphereGeometry(0.17, 8, 6);

// ---------------------------------------------------------------- the garden's clipped shrubs (Martin, 1 Dec 2026: plants
// are never green balls or cones): the map's own leafy lumps, laid with the map squares (src/world/plantings.js), so a car
// drives over them as over any bed of shrubs. MINE: the lumps the garden's clearing keeps.
const MINE = new Set();
if (TALLINN) {
  const mine = [];
  const put = (a, b, w, top) => { const [x, z] = L(a, b); shrub(x, z, w, top, mine); };
  const { gaps } = bedRuns();
  for (const [ba, bb] of BEDS) {
    const f = FOUNT.reduce((p, q) => (Math.hypot(q[0] - ba, q[1] - bb) < Math.hypot(p[0] - ba, p[1] - bb) ? q : p));
    const su = Math.sign(f[1] - bb), sv = Math.sign(f[0] - ba);
    const toF = ([u, v]) => [ba + v * sv, bb + u * su];
    for (const gp of gaps) put(...toF(gp), 0.8, 0.65);
    for (const uv of [[-3.3, -3.3], [3.3, -3.3], [-3.3, 3.3], [3.3, 3.3]]) put(...toF(uv), 1.2, 1.5);
  }
  for (const sg of [-1, 1]) for (let a = UPPER.a0; a <= UPPER.a1 + 0.1; a += 6) put(a, sg * 8.5, 1.2, 1.7);
  for (let i = 0; i < mine.length; i += 3) MINE.add(`${mine[i]},${mine[i + 1]}`);
  PLANTED.push(...mine);
}
