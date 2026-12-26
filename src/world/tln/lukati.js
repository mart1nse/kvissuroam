// The Lükati bridge (Lükati sild) over the Pirita river: the Pirita-Kose lap's first river crossing, on Lükati tee
// (Martin, 29 Nov 2026: "model the first river crossing according to the street view in high detail. grey barrier,
// then bricked barriers, then yellow bridge sides with the grey barrier continuing, and coming off it the same vice
// versa"; his Street View shots of June 2024, sv-bridge-approach and sv-bridge-side).
//
// As the shots show it, coming either way:
//  - a galvanised W-beam guard rail on posts along both sides of the approach, running into
//  - an end wall at each of the bridge's four corners: about 5.5 m of pale grey split concrete blocks, 1.1 m high,
//    some faint old graffiti on the side towards the road;
//  - between the end walls, over the river: a light concrete edge strip with a yellow-orange steel railing along its
//    outer edge (a top rail, a bottom rail, thin bars every 22 cm, a stouter post every 2.4 m), and in front of the
//    railing, on the strip, the grey guard rail again on posts with orange feet and spacers;
//  - no lamps on the span: a tall galvanised lamp on the left (as the lap runs) at each end (pirita.js props).
// The deck itself (its slab, the photo of its top, where it is) comes from the map (tools/bake/lidar_decks.py); here
// its width is set to one figure (its scan widened it to 6.5 m a side over the western half, a strip of the ground's
// photo beside the road: the light patch on the left at the start of the bridge, Martin 29 Nov), its own railings and
// lamps are left out (decks.js, `os`), and the cars are held at the guard rail's face (data.js railPush, `ri`).
// Sizes are read off the photos (the road is 8.6 m wide between the edges); the block courses and graffiti are drawn,
// not copied, and the street name Google lays over its pictures is never painted.
import * as THREE from 'three';
import { paintScale } from '../paintscale.js';
import { LAP_BLEND } from '../../city.js';

export const LUKATI = 'Lükati sild';
const HW = 5.55;              // the deck's half width: to the outside of the edge beam
const FACE = 4.7;             // the guard rail's face towards the road: where a car's side stops
const CURB = 4.4, CURB_H = 0.1;   // the concrete edge strip, from here out to the edge, this high
const RAIL = 5.32;            // the yellow railing's line
const WALL_IN = FACE, WALL_OUT = 5.5, WALL_H = 1.1, WALL_LEN = 5.5;   // the end walls
const FIRST_LEFT_IN = 0.2;     // the lap's first left end wall stands this much past the rail's face, into the road
const BEAM = [0.5, 0.8];      // the W-beam's height over the road
const C = { yellow: 0xe39a34, galv: 0xb4b9be, galvDark: 0x9aa0a6, post: 0x8d9298, concrete: 0xb9b6ae, cornice: 0xa9a69f, orange: 0xd98a2c };

// The map's deck, before any of the map is built (main.js): one width, own sides, cars held at the guard rail.
// Its ends lie a few centimetres under the banks: the map's 2 m height grid falls 3 m within one cell at the abutments,
// the ground's light there is tilted by that slope, and the ground and the deck's top, a hair apart, took turns to show
// from a driver's low view: a light band across the road at each end and a light patch on the left (Martin, 29 Nov).
// The last stations are raised a few centimetres clear of the ground, easing up over 6 m, and the deck runs on 3 m over
// the bank, just above it, so its flat top covers that strip. [x, z of the end station (to know the map still has the
// same deck), heights of the end station and the three before it, height 3 m further on] (the ground read on 29 Nov:
// 6.96 at the east end, 7.07 at the west, 6.92 and 7.01 3 m out)
const ENDS = [[520.04, 279.78, [7.02, 7.01, 6.97, 6.93], 6.95], [476.58, 264.73, [7.13, 7.11, 7.05, 7.02], 7.03]];
export const EXT = 3;
export function lukatiDeck(decks) {
  const d = decks.find((q) => q.name === LUKATI);
  if (!d) return null;
  const P = d.pts, n = P.length, set = (q, y) => { for (let k = 2; k < q.length; k++) q[k] = Math.max(q[k], y); };
  const fits = (q, e) => Math.hypot(q[0] - e[0], q[1] - e[1]) < 0.5;
  d.ext = [0, 0];
  if (n > 8 && fits(P[0], ENDS[0]) && fits(P[n - 1], ENDS[1])) {
    const out = (a, b, y) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, q = [a[0] + ((a[0] - b[0]) / l) * EXT, a[1] + ((a[1] - b[1]) / l) * EXT, ...a.slice(2).map(() => y)]; return q; };
    d.pts = P.map((q) => q.slice());
    ENDS[0][2].forEach((y, k) => set(d.pts[k], y));
    ENDS[1][2].forEach((y, k) => set(d.pts[n - 1 - k], y));
    const q0 = out(d.pts[0], d.pts[1], ENDS[0][3]), q1 = out(d.pts[n - 1], d.pts[n - 2], ENDS[1][3]);
    d.pts.unshift(q0); d.pts.push(q1);
    if (d.rs) d.rs = [0, ...d.rs, 0];
    if (d.ws) d.ws = [HW, ...d.ws, HW];
    d.ext = [EXT, EXT];
  }
  if (d.ws) d.ws = d.ws.map(() => HW);
  d.hw = HW;
  d.ri = HW - FACE;
  d.os = 1;
  return d;
}

// The block wall's picture: courses of pale split blocks 0.4 x 0.2 m with darker joints, a few faint sprayed marks.
// 4.8 m by 1.2 m of wall, repeated along each wall.
let wallTex = null;
function blockTexture() {
  if (wallTex) return wallTex;
  const k = paintScale(), W = Math.round(512 * k), H = Math.round(128 * k), px = W / 4.8;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d');
  g.fillStyle = '#8f8d88'; g.fillRect(0, 0, W, H);                  // the joints
  let seed = 7;
  const R = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const bw = 0.4 * px, bh = 0.2 * px, j = Math.max(1, 0.012 * px);
  for (let r = 0; r < 6; r++) {
    const off = r % 2 ? bw / 2 : 0;
    for (let x = -off; x < W; x += bw) {
      const v = 196 + Math.floor(R() * 22) - 8, w = 2 + Math.floor(R() * 4);
      g.fillStyle = `rgb(${v},${v - 1},${v - w})`;
      g.fillRect(x + j, r * bh + j, bw - 2 * j, bh - 2 * j);
      if (R() < 0.35) { g.fillStyle = `rgba(120,118,112,${0.08 + R() * 0.1})`; g.fillRect(x + j, r * bh + bh * 0.55, bw - 2 * j, bh * 0.4); }
    }
  }
  // weather: darker towards the foot, a lighter cap course
  const grad = g.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, 'rgba(255,255,255,0.08)'); grad.addColorStop(0.75, 'rgba(0,0,0,0)'); grad.addColorStop(1, 'rgba(60,58,50,0.22)');
  g.fillStyle = grad; g.fillRect(0, 0, W, H);
  // old graffiti, faded: a few loose strokes in blue and pink (no letters)
  g.lineCap = 'round';
  for (const [col, x0, y0, n] of [['rgba(86,112,196,0.30)', 0.9, 0.35, 5], ['rgba(204,112,170,0.26)', 2.6, 0.55, 4], ['rgba(110,96,180,0.22)', 3.7, 0.3, 3]]) {
    g.strokeStyle = col; g.lineWidth = Math.max(2, 0.05 * px);
    g.beginPath();
    let x = x0 * px, y = y0 * H;
    g.moveTo(x, y);
    for (let s = 0; s < n; s++) {
      const nx = x + (0.15 + R() * 0.25) * px, ny = H * (0.25 + R() * 0.5);
      g.quadraticCurveTo(x + (R() - 0.3) * 0.3 * px, (y + ny) / 2 + (R() - 0.5) * 0.5 * H, nx, ny);
      x = nx; y = ny;
    }
    g.stroke();
  }
  wallTex = new THREE.CanvasTexture(c);
  wallTex.colorSpace = THREE.SRGBColorSpace;
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping;
  wallTex.anisotropy = 4;
  return wallTex;
}

// Along the deck: the point t metres from its first station and lat metres to its right (as the lap's at()): [x, z, dx, dz]
function sampler(d) {
  const P = d.pts, cum = [0];
  for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const len = cum[cum.length - 1];
  const fn = (t, lat) => {
    let i = 0;
    while (i < P.length - 2 && cum[i + 1] < t) i++;
    const a = P[i], b = P[i + 1], l = cum[i + 1] - cum[i] || 1, u = Math.max(0, Math.min(1, (t - cum[i]) / l));
    const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
    return [a[0] + (b[0] - a[0]) * u - dz * lat, a[1] + (b[1] - a[1]) * u + dx * lat, dx, dz];
  };
  fn.len = len;
  return fn;
}

// The bridge's sides, built near the car through pirita.js's parts (the work queue). A: areaKit, sub: its group.
export function buildLukatiSpan(A, sub, world, d) {
  // (t from the deck's own first station: the 3 m it runs on over each bank left out)
  const S0 = sampler(d), e0 = d.ext ? d.ext[0] : 0, len = S0.len - e0 - (d.ext ? d.ext[1] : 0), p = A.p;
  const S = (t, lat) => S0(t + e0, lat);
  const top = (t, lat) => { const q = S(t, Math.max(-HW + 0.02, Math.min(HW - 0.02, lat))); return world.topAt(q[0], q[1], 1); };
  const yaw = (q) => Math.atan2(-q[3], q[2]);
  // a box from t0 to t1 along the deck, lat0..lat1 across it, y0..y1 over the deck's top there
  const piece = (t0, t1, lat0, lat1, y0, y1, hex) => {
    const tm = (t0 + t1) / 2, lm = (lat0 + lat1) / 2, q = S(tm, lm), g = top(tm, lm);
    p.box(t1 - t0, y1 - y0, Math.abs(lat1 - lat0), hex, q[0], g + (y0 + y1) / 2, q[1], yaw(q));
  };
  const STEP = 2;
  for (const sg of [1, -1]) {
    // the edge strip and the cornice along the whole deck
    for (let t = 0; t < len - 1e-3; t += STEP) {
      const t1 = Math.min(len, t + STEP + 0.02);
      piece(t, t1, sg * CURB, sg * HW, -0.05, CURB_H, C.concrete);
      piece(t, t1, sg * (HW - 0.02), sg * (HW + 0.06), -0.62, CURB_H + 0.04, C.cornice);
    }
    // over the river, between the end walls
    const a = WALL_LEN, b = len - WALL_LEN;
    // the yellow railing: rails, bars, posts
    for (let t = a; t < b - 1e-3; t += STEP) {
      const t1 = Math.min(b, t + STEP);
      piece(t, t1, sg * (RAIL - 0.04), sg * (RAIL + 0.04), CURB_H + 1.0, CURB_H + 1.1, C.yellow);       // top rail
      piece(t, t1, sg * (RAIL - 0.03), sg * (RAIL + 0.03), CURB_H + 0.1, CURB_H + 0.17, C.yellow);      // bottom rail
    }
    for (let t = a + 0.11; t < b; t += 0.22) piece(t - 0.013, t + 0.013, sg * (RAIL - 0.013), sg * (RAIL + 0.013), CURB_H + 0.17, CURB_H + 1.0, C.yellow);
    const nPost = Math.max(1, Math.round((b - a) / 2.4));
    for (let k = 0; k <= nPost; k++) {
      const t = a + ((b - a) * k) / nPost;
      piece(t - 0.05, t + 0.05, sg * (RAIL - 0.05), sg * (RAIL + 0.05), CURB_H, CURB_H + 1.12, C.yellow);
      piece(t - 0.12, t + 0.12, sg * (RAIL - 0.12), sg * (RAIL + 0.12), CURB_H, CURB_H + 0.03, C.yellow);     // its foot plate
    }
    // the grey guard rail in front of it: the W-beam (two faces), posts on the strip with orange feet and spacers,
    // from one end wall to the other (the approach rails end against the walls' other ends, flush with their faces)
    const rows = [];
    for (let k = 0, n = Math.ceil(b - a); k <= n; k++) {
      const t = a + ((b - a) * k) / n, q = S(t, sg * FACE);
      rows.push([q[0], top(t, sg * FACE), q[1], -q[3] * sg, q[2] * sg]);
    }
    sub.add(beamMesh(rows));
    for (let t = a; t <= b + 1e-3; t += STEP) {
      piece(t - 0.06, t + 0.06, sg * (FACE + 0.22), sg * (FACE + 0.32), CURB_H, BEAM[1] - 0.02, C.post);
      piece(t - 0.05, t + 0.05, sg * (FACE + 0.07), sg * (FACE + 0.22), BEAM[0] + 0.04, BEAM[1] - 0.04, C.orange);
      piece(t - 0.12, t + 0.12, sg * (FACE + 0.15), sg * (FACE + 0.39), CURB_H, CURB_H + 0.04, C.orange);
    }
  }
  // the four end walls: one mesh of block faces in metres of the wall's picture
  const pos = [], uv = [], idx = [];
  // a face of four corners (two along the bottom, two along the top) and their picture places, turned to face `want`
  const face = (v, u, want) => {
    const e1 = [v[1][0] - v[0][0], v[1][1] - v[0][1], v[1][2] - v[0][2]], e2 = [v[2][0] - v[0][0], v[2][1] - v[0][1], v[2][2] - v[0][2]];
    const nx = e1[1] * e2[2] - e1[2] * e2[1], ny = e1[2] * e2[0] - e1[0] * e2[2], nz = e1[0] * e2[1] - e1[1] * e2[0];
    if (nx * want[0] + ny * want[1] + nz * want[2] < 0) { v = [v[1], v[0], v[3], v[2]]; u = [u[1], u[0], u[3], u[2]]; }
    const n = pos.length / 3;
    for (let k = 0; k < 4; k++) { pos.push(...v[k]); uv.push(...u[k]); }
    idx.push(n, n + 1, n + 2, n + 2, n + 1, n + 3);
  };
  const UW = 4.8, UH = 1.2;
  const solids = [];
  for (const [t0, t1] of [[0, WALL_LEN], [len - WALL_LEN, len]]) {
    for (const sg of [1, -1]) {
      // the deck runs against the lap (its first station is the east end), so the lap's first left wall is the deck's
      // last on its right: that one stands 20 cm into the road past the guard rail's face, with a solid of its own, so
      // a car riding the rail into the bridge hits it with its left front (Martin, 29 Nov: no gain from riding the rail)
      const wIn = t0 > 0 && sg > 0 ? WALL_IN - FIRST_LEFT_IN : WALL_IN;
      const y0 = Math.min(top(t0, sg * wIn), top(t1, sg * wIn)) - 0.5;
      const yt = (t) => top(t, sg * wIn) + WALL_H;
      const V = (t, lat, y) => { const q = S(t, lat); return [q[0], y, q[1]]; };
      const li = sg * wIn, lo = sg * WALL_OUT, n = 6, q0 = S((t0 + t1) / 2, 0);
      if (wIn !== WALL_IN) {
        const c = S((t0 + t1) / 2, sg * (wIn + 0.5));
        solids.push({ x: c[0], z: c[1], yaw: Math.atan2(-c[3], c[2]), hx: (t1 - t0) / 2, hz: 0.5 });
      }
      const out = [-q0[3] * sg, 0, q0[2] * sg], along = [q0[2], 0, q0[3]];          // away from the road, along the deck
      for (let k = 0; k < n; k++) {
        const ta = t0 + ((t1 - t0) * k) / n, tb = t0 + ((t1 - t0) * (k + 1)) / n, ua = ta / UW, ub = tb / UW;
        const ya = yt(ta), yb = yt(tb), wv = (WALL_OUT - wIn) / UH;
        // the road side, the far side (another part of the picture), the cap
        face([V(ta, li, y0), V(tb, li, y0), V(ta, li, ya), V(tb, li, yb)], [[ua, y0 / UH], [ub, y0 / UH], [ua, ya / UH], [ub, yb / UH]], [-out[0], 0, -out[2]]);
        face([V(ta, lo, y0), V(tb, lo, y0), V(ta, lo, ya), V(tb, lo, yb)], [[ua + 0.37, y0 / UH], [ub + 0.37, y0 / UH], [ua + 0.37, ya / UH], [ub + 0.37, yb / UH]], out);
        face([V(ta, li, ya + 0.02), V(tb, li, yb + 0.02), V(ta, lo, ya + 0.02), V(tb, lo, yb + 0.02)], [[ua, 0.02], [ub, 0.02], [ua, 0.02 + wv], [ub, 0.02 + wv]], [0, 1, 0]);
      }
      // the two ends
      for (const t of [t0, t1]) {
        const y = yt(t), w = (WALL_OUT - wIn) / UW, sgn = t === t0 ? -1 : 1;
        face([V(t, li, y0), V(t, lo, y0), V(t, li, y), V(t, lo, y)], [[0, y0 / UH], [w, y0 / UH], [0, y / UH], [w, y / UH]], [along[0] * sgn, 0, along[2] * sgn]);
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  const walls = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: blockTexture() }));
  walls.castShadow = true; walls.receiveShadow = true;
  walls.matrixAutoUpdate = false;
  sub.add(walls);
  world.addSolids(solids);
}

// The approach rails: galvanised W-beam on posts, from the end walls out along the road. pts: [x, z] along the rail's
// face line in the way the lap runs, side: which side of the road it is on (+1 the lap's right). Their faces stop the cars:
// boxes a metre deep behind the face (a thinner solid lets a car through, rummu-corner lessons).
// give: how far (m) the rail may be pressed back at most (0: a solid rail). Such a rail stops the cars as a row of
// ledges (world.addLedges) whose faces go back under a car (softRail below), and its beam is bent there to show it;
// it returns the rail's update, to be called each frame (the spring back), where a solid rail returns null.
export function approachRail(A, world, pts, side, sub, give = 0) {
  const p = A.p, h = (x, z) => world.topAt(x, z, 1), solids = [], rows = [];
  // the beam follows the ground smoothly (Martin, 29 Nov: "make barriers smooth regarding elevation change"): one
  // ribbon over the ground's heights along it, eased over 4 m either way, the posts down from it into the ground
  const raw = pts.map(([x, z]) => h(x, z));
  const base = raw.map((_, i) => { let a = 0, n = 0; for (let k = Math.max(0, i - 2); k <= Math.min(raw.length - 1, i + 2); k++) { a += raw[k]; n++; } return a / n; });
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l, ox = -dz * side, oz = dx * side;
    // (out from the road: the lap's right is (-dz, dx))
    rows.push([pts[i][0], base[i], pts[i][1], ox, oz]);
    const x = pts[i][0] + ox * 0.27, z = pts[i][1] + oz * 0.27, gy = h(x, z), top = base[i] + BEAM[1] - 0.02, yaw = Math.atan2(-dz, dx);
    p.box(0.12, top - gy + 0.3, 0.1, C.post, x, (top + gy - 0.3) / 2, z, yaw);
    p.box(0.1, 0.24, 0.16, C.galvDark, pts[i][0] + ox * 0.14, base[i] + (BEAM[0] + BEAM[1]) / 2, pts[i][1] + oz * 0.14, yaw);
    if (i) {
      const [ax, az] = pts[i - 1], [bx, bz] = pts[i], sl = Math.hypot(bx - ax, bz - az);
      if (sl > 1e-3) solids.push({ x: (ax + bx) / 2 + ox * 0.5, z: (az + bz) / 2 + oz * 0.5, yaw: Math.atan2(-(bz - az), bx - ax) + (side < 0 ? Math.PI : 0), hx: sl / 2 + 0.05, hz: 0.5, at: i - 1, top: base[i] + 3 });
    }
  }
  if (!give) { sub.add(beamMesh(rows)); world.addSolids(solids); return null; }
  // (a rail that gives has a row more in the middle of each length, where it bends: the posts hold it, their spacers
  // stay behind the beam)
  const mid = (a, b) => a.map((v, k) => (v + b[k]) / 2);
  const beam = beamMesh(rows.flatMap((r, i) => (i ? [mid(rows[i - 1], r), r] : [r])));
  sub.add(beam);
  const segs = [];
  for (const b of solids) { segs[b.at] = b; b.keep = 0; b.flex = 0; b.snug = SNUG; }
  const rail = softRail(segs, give, () => {
    const off = [];
    for (let i = 0; i < rows.length; i++) {
      const l = segs[i - 1] ? segs[i - 1].dent : 0, r = segs[i] ? segs[i].dent : 0;
      if (i) off.push(l);
      off.push(POST_BEND * Math.max(l, r));
    }
    beam.userData.bend(off);
  });
  world.addLedges(solids);
  return rail;
}

// How a rail that gives takes a car (Martin, 30 Nov, the Lükati rail before the bridge: "usually i am just brushing
// against it, make it a lot more tender and bend a bit already by brushing"). Each length of it (a ledge, segs[at])
// is a spring first: pressed back as far as the car pushes in, it takes FLEX_W² m/s² for each metre it is bent
// and FLEX_C for each m/s of the car's speed into it off that speed, and springs back on its own after (FLEX_T) when
// the car has gone. Bent past FLEX_MAX by a car still coming at it faster than YIELD_V the steel gives way: then it
// takes YIELD_A m/s² off, and the bend stays (a car only leant on it is held by the spring). A
// part of any bend stays too (KEEP: a brushed rail keeps a small dent), and the lengths either side take half as much.
// Pressed back the whole `give` it is a wall again: the car's speed into it is taken off at once, with no bounce.
// So a brush at 2 km/h into it (0.5 m/s) bends it 6 or 7 cm, 4 km/h some 13 cm, and only a hit at 40 km/h meets
// the end of its give. Returns its update, called each frame: the spring back, drawn.
export function softRail(segs, give, draw, now = () => performance.now() / 1000) {
  const res = { depth: 0, dv: 0, hit: 0 };
  let moved = false, last = now();
  const set = (q, flex, keep) => {
    q.keep = Math.min(give, Math.max(q.keep, keep, KEEP * (keep + flex)));
    q.flex = Math.max(0, Math.min(give - q.keep, flex));
    q.dent = q.keep + q.flex;
    moved = true;
  };
  const give1 = (q, v, pen, dt) => {
    // (the car presses the face back by its overlap, as far as the rail has left to give)
    const room = give - q.dent, take = Math.max(0, Math.min(room, pen));
    let flex = q.flex + take, keep = q.keep, yieldAt = false;
    // (only a knock bends the steel for good: a car leant on it, riding it, is held by the spring)
    if (flex > FLEX_MAX) { if (v > YIELD_V) { keep += flex - FLEX_MAX; yieldAt = true; } flex = FLEX_MAX; }
    const was = q.dent;
    set(q, flex, keep);
    for (const n of [segs[q.at - 1], segs[q.at + 1]]) if (n) set(n, Math.max(n.flex, q.flex * 0.5), Math.max(n.keep, q.keep * 0.5));
    res.depth = Math.max(0, pen - (q.dent - was));
    const vin = Math.max(0, v);
    res.dv = res.depth > 1e-4 ? vin : (FLEX_W * FLEX_W * q.flex + FLEX_C * vin + (yieldAt ? YIELD_A : 0)) * dt;
    res.hit = res.depth > 1e-4 ? vin : vin * 0.3;
    return res;
  };
  for (const q of segs) if (q) q.give = give1;
  const update = () => {
    const t = now(), dt = Math.min(0.1, t - last);
    last = t;
    const k = Math.exp(-dt / FLEX_T);
    for (const q of segs) {
      if (!q || q.flex < 1e-4) continue;
      q.flex = q.flex * k < 0.002 ? 0 : q.flex * k;
      q.dent = q.keep + q.flex;
      moved = true;
    }
    if (moved) { moved = false; draw(); }
  };
  update.segs = segs;           // (for the tests)
  return update;
}
const FLEX_W = 5.5, FLEX_C = 4.4, FLEX_MAX = 0.2, FLEX_T = 0.22;   // the spring: 1/s, 1/s, m, s
const YIELD_A = 12, YIELD_V = 0.5, KEEP = 0.3;   // giving way past the spring: m/s², from m/s into it; the share of a bend that stays
const POST_BEND = 0.6;                    // at the posts the beam goes back this share of the lengths beside
const SNUG = 0.2;                         // a car's side comes 5 cm from its face, not the usual 25

// A W-beam along rows of [x, base y, z, out x, out z] (its face towards the road at the point, out from the road):
// three bands on the face (the middle one set back and darker), its back and its top, one smooth ribbon.
let beamMat = null;
const ROLLED = [[0.05, 0, 0.35, -0.94, 0.7], [0.012, 0.03, -0.75, -0.66, 0.9], [0, 0.07, -1, 0, 1], [0.014, 0.108, -0.7, 0.71, 0.95], [0.058, 0.15, -1, 0, 0.66], [0.014, 0.192, -0.7, -0.71, 0.9], [0, 0.23, -1, 0, 1], [0.012, 0.27, -0.75, 0.66, 1.05], [0.05, 0.3, 0.35, 0.94, 1]];
export function beamMesh(rows) {
  const nor = [], col = [];
  const cA = new THREE.Color(C.galv), cB = new THREE.Color(C.galvDark);
  const [y0, y1] = BEAM, ym = [y0, y0 + 0.1, y1 - 0.1, y1];
  // the corners: [row (0 this one, 1 the next), out from the face (m), height]; six to a quad
  const corners = [];
  const quad = (p0, p1, p2, p3, n0, n1, c) => {          // p0 p1 along the bottom, p2 p3 above them; normals at the two ends
    for (const [q, n] of [[p0, n0], [p1, n1], [p2, n0], [p2, n0], [p1, n1], [p3, n1]]) { corners.push(q); nor.push(...n); col.push(c.r, c.g, c.b); }
  };
  // (the rolled steel's own shape: two round ridges towards the road with a hollow between, one thin sheet seen from both sides; [out, height,
  // the way it looks there: out, up]. Its face stands where the flat bands stood, and it bends as they did)
  if (LAP_BLEND) for (let i = 0; i < rows.length - 1; i++) {
    const a = rows[i], b = rows[i + 1], way = (r, q) => [r[3] * q[2], q[3], r[4] * q[2]];
    for (let k = 0; k + 1 < ROLLED.length; k++) {
      const p = ROLLED[k], q = ROLLED[k + 1], P = [i, p[0], y0 + p[1]], P1 = [i + 1, p[0], y0 + p[1]], Q = [i, q[0], y0 + q[1]], Q1 = [i + 1, q[0], y0 + q[1]];
      for (const [c, w, g] of [[P, way(a, p), p[4]], [P1, way(b, p), p[4]], [Q, way(a, q), q[4]], [Q, way(a, q), q[4]], [P1, way(b, p), p[4]], [Q1, way(b, q), q[4]]]) { corners.push(c); nor.push(...w); col.push(cA.r * g, cA.g * g, cA.b * g); }
    }
  }
  else for (let i = 0; i < rows.length - 1; i++) {
    const a = rows[i], b = rows[i + 1], A0 = (o, y) => [i, o, y], B0 = (o, y) => [i + 1, o, y];
    const na = [-a[3], 0, -a[4]], nb = [-b[3], 0, -b[4]];
    for (let k = 0; k < 3; k++) {
      const o = k === 1 ? 0.035 : 0;
      quad(A0(o, ym[k]), B0(o, ym[k]), A0(o, ym[k + 1]), B0(o, ym[k + 1]), na, nb, k === 1 ? cB : cA);
    }
    quad(B0(0.07, y0), A0(0.07, y0), B0(0.07, y1), A0(0.07, y1), [b[3], 0, b[4]], [a[3], 0, a[4]], cB);
    quad(A0(0, y1), B0(0, y1), A0(0.07, y1), B0(0.07, y1), [0, 1, 0], [0, 1, 0], cA);
  }
  const pos = new Float32Array(corners.length * 3);
  // (off: how far each row is pressed back, m; a dent is deepest at the beam's middle height)
  const fill = (off) => {
    for (let k = 0; k < corners.length; k++) {
      const [i, o, y] = corners[k], r = rows[i], d = off ? off[i] * (1 - 0.35 * Math.abs(y - (y0 + y1) / 2) / ((y1 - y0) / 2)) : 0;
      pos[k * 3] = r[0] + r[3] * (o + d); pos[k * 3 + 1] = r[1] + y; pos[k * 3 + 2] = r[2] + r[4] * (o + d);
    }
  };
  fill(null);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeBoundingSphere();
  const m = new THREE.Mesh(geo, (beamMat ||= new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })));
  m.castShadow = true; m.receiveShadow = true;
  m.matrixAutoUpdate = false;
  // pressed back where it was hit (a few hundred corners: a small upload)
  m.userData.bend = (off) => { fill(off); geo.attributes.position.needsUpdate = true; };
  return m;
}

export const LUKATI_FACE = FACE;
