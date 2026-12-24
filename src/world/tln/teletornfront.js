// In front of the Tallinn TV tower, and the tower's own near detail (Martin, 30 Nov 2026, 14 Street View and air photos:
// "add detail to the tv tower itself and model the upper roundabout based on the features. Also put some effort to the
// front of the tv tower ... on one side it has a glass wall which transitions over to a roof which is then a lawn and goes
// slightly at an angle to the other side of the long entrance gateway ... add high detail glass ... make sure that pirita
// race track racing is not painting and loading these things when hotlapping").
//
// Measured on the Maa-amet 10 cm orthophoto (the tower leans north-west on it, so the pod's picture lies over the
// gateway; the street photos of 2018-2021 fill in what it hides):
//  - the gateway: a paved walk 22 m wide at the car park narrowing to 5 m at the podium, rising gently from the plaza
//    (24.7 m) to the podium's balcony (4.6 m up), a white edge along its west side with a glazed hall under it where it
//    is high enough; along its east side (x 2292.4) the glass wall, its top bending over into a glass roof to x 2299,
//    and from there the lawn roof of the exhibition hall falling east to the ground at x 2311; the hall's concrete north
//    wall with a roof slab cantilevered over the plaza, the Soviet ambulance, the milk tanker and the kiosk before it;
//  - the playground west of it: the satellite dish on its tripod, the climbing dome, the rubber path, the round
//    carousel, the blue strip of trampolines and swings by the walk; the white dome tent of the café, its tables and
//    the three flags by the podium; grass laid over the tower's picture on the ground where the walk does not cover it;
//  - the car park north-east: its bays (rows slanted 15 degrees, as the photo has them) and the blue bay;
//  - up the tower: the terrace's rail (grey posts, wooden handrail, steel net), the storey's leaning glass with its
//    frames and lights inside, the net roof cantilevered over the walk round it, the rail on the storey's roof, the red
//    antenna rings on the lattice and the antenna platforms up the mast.
//
// Kept off the race: built through the work queue only with the car within 450 m (the tower's detail: 900 m) and
// nobody racing, hotlapping or on the Raadi-style stage (`busy`), drawn only within 700 m (1050 m). The Pirita-Kose lap
// comes no nearer than 1134 m. A plain stand-in of the gateway is part of the tower's own mesh (farGate, teletorn.js)
// for the views from afar, hidden while the near one is drawn.
// The walk and the lawn roof are drivable (world.addSlab); the glass wall, the glazed west side and the hall's north
// wall stop cars below their tops. Their glass breaks (1 Dec, see `Panes` and createTeletornFront): the glass wall
// lets a car through into the hall under the glass roof, the west side's glass breaks and holds; the storey's glass
// up on the terrace breaks against its wall. tools/tower-glass-test.mjs
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { grassTex, GRASS } from '../streetkit.js';
import { flatPaint } from './culture.js';
import { glassShards } from '../shards.js';
import { stats } from '../../stats.js';
import { TERRACE, TER_OUT, railPieces } from './teletornlift.js';
import { NOTHING, TT_BLEND, gardenSteps, grassOver } from './teletornblend.js';

const T = [2307.2, -940.2];
const ZN = -1050, ZS = -958;                 // the gateway's north end (the plaza) and where it meets the podium
const YN = 24.72, YS = 28.9;                 // the walk's top there
const XE = 2292.4, XR = 2299, XL = 2311;     // the glass wall, the glass roof's east edge, the lawn roof's foot
const GH = 3.3;                              // the glass wall's top over the walk
const POD = 24.9, ROOF_END = 26.6;           // the walk ends at the balcony; the hall and its roofs at the podium's eaves
const xw = (z) => 2270.5 + ((z - ZN) * 17) / (ZS - ZN);    // the walk's west edge
const clamp01 = (t) => (t < 0 ? 0 : t > 1 ? 1 : t);
const deck = (z) => YN + (YS - YN) * clamp01((z - ZN) / (ZS - ZN));
const podD = (x, z) => Math.hypot(x - T[0], z - T[1]);
// the end of a column at x where it meets a circle round the tower
const endAt = (x, r) => T[1] - Math.sqrt(Math.max(0, r * r - (x - T[0]) ** 2));
// the glass roof (falling 15 cm to its east edge) and the lawn roof from there to the ground
function roofY(x, z, ground) {
  const top = deck(z) + GH;
  if (x <= XR) return top - (0.15 * (x - XE)) / (XR - XE);
  return top - 0.15 + ((ground - (top - 0.15)) * clamp01((x - XR) / (XL - XR)));
}
const COL = {
  paver: 0xbebcb6, paver2: 0xb9b7b1, joint: 0x9d9b96, white: 0xeeeeea, concrete: 0xb2b0a9, concrete2: 0x9f9e98,
  mullion: 0xd5dade, fin: 0xe4eaee, floor: 0x6f7276, hallWall: 0x9c968b, under: 0x9ea2a6, glassFar: 0x6c8798,
  steel: 0x6e757d, wood: 0x86786a, light: 0xf3e3bd, red: 0xb33a2c, antenna: 0xd9dadb, beam: 0x7b838b,
};
const yawOf = (ex, ez) => Math.atan2(-ez, ex);   // a box's yaw for its local x along (ex, ez)
// the glass wall's rows (from the plaza to the hall's end at the podium), and how hard a car must hit glass to break it
const NR = 26, BREAK_V = 2.5;                // (2.5 m/s: 9 km/h straight into it)
const glassRows = () => { const ze = endAt(XE, ROOF_END); return Array.from({ length: NR + 1 }, (_, k) => ZN + ((ze - ZN) * k) / NR); };
const CORNERS = [[1, 1], [1, -1], [-1, 1], [-1, -1]];

// ---- flat quads into a Parts (one colour each), and quads with texture coordinates for the grass and the net
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _n = new THREE.Vector3();
function quad(p, a, b, c, d, hex, both = false) {
  _a.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); _b.set(c[0] - a[0], c[1] - a[1], c[2] - a[2]);
  _n.crossVectors(_a, _b).normalize();
  const pos = [...a, ...b, ...c, ...a, ...c, ...d], nor = [];
  for (let i = 0; i < 6; i++) nor.push(_n.x, _n.y, _n.z);
  p.put(pos, nor, null, 6, 1, 1, 1, hex, 0, 0, 0, 0);
  if (both) quad(p, d, c, b, a, hex);
}
class Sheet {
  constructor() { this.pos = []; this.uv = []; this.col = []; }
  quad(a, b, c, d, ua, ub, uc, ud, hex = 0xffffff) {
    const C = new THREE.Color(hex);
    for (const [q, u] of [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]) { this.pos.push(...q); this.uv.push(...u); this.col.push(C.r, C.g, C.b); }
  }
  mesh(mat) {
    if (!this.pos.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat);
    m.matrixAutoUpdate = false;
    return m;
  }
}
// glass that breaks (Martin, 1 Dec 2026): panes in one geometry of their own; a broken pane is drawn to a point (as
// orident.js), and put back as the car goes away. info: where the pane stands, for the shards ({ a, b: [x, z], y0, y1 })
class Panes {
  constructor() { this.pos = []; this.list = []; this.geo = null; this.orig = null; this.broken = 0; this.rows = []; this.west = []; }
  add(a, b, c, d, info) {
    this.list.push({ i0: this.pos.length / 3, ...info, out: false });
    this.pos.push(...a, ...b, ...c, ...a, ...c, ...d);
    return this.list.length - 1;
  }
  mesh(mat) {
    if (!this.pos.length) return null;
    const g = (this.geo = new THREE.BufferGeometry());
    this.orig = new Float32Array(this.pos);
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(this.pos.length).fill(1), 3));
    g.computeVertexNormals();
    this.pos = null;
    const m = new THREE.Mesh(g, mat);
    m.matrixAutoUpdate = false;
    return m;
  }
  // true if it was whole
  break(i) {
    const q = this.list[i];
    if (!q || q.out || !this.geo) return false;
    q.out = true; this.broken++;
    const a = this.geo.attributes.position, v = a.array, o = q.i0 * 3;
    for (let k = 1; k < 6; k++) { v[o + k * 3] = v[o]; v[o + k * 3 + 1] = v[o + 1]; v[o + k * 3 + 2] = v[o + 2]; }
    a.needsUpdate = true;
    return true;
  }
  reset() {
    if (!this.broken) return;
    this.geo.attributes.position.array.set(this.orig);
    this.geo.attributes.position.needsUpdate = true;
    for (const q of this.list) q.out = false;
    this.broken = 0;
  }
}
// steel net: a diamond mesh, see-through between its wires
let netTexture = null;
function netTex() {
  if (netTexture) return netTexture;
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  g.strokeStyle = '#d0d4d8'; g.lineWidth = 3;
  g.beginPath(); g.moveTo(0, 32); g.lineTo(32, 0); g.lineTo(64, 32); g.lineTo(32, 64); g.closePath(); g.stroke();
  netTexture = new THREE.CanvasTexture(c);
  netTexture.wrapS = netTexture.wrapT = THREE.RepeatWrapping;
  netTexture.colorSpace = THREE.SRGBColorSpace;
  return netTexture;
}

// ---- the gateway's shape, fine or coarse: the walk, its west edge, the glass wall and roof, the lawn roof, the north
// wall. `far`: few pieces in plain colours (the tower's own mesh, seen from afar)
function gateway(p, gl, lawn, h, far, panes = null) {
  const N = far ? 6 : 23, U = far ? 1 : 4;
  // the walk: columns across it (u from the west edge to the glass), each ending at the balcony's circle
  const col = [];
  for (let i = 0; i <= U; i++) {
    const u = i / U, xs = xw(ZS) + u * (XE - xw(ZS)), ze = endAt(xs, POD), c = [];
    for (let k = 0; k <= N; k++) { const z = ZN + ((ze - ZN) * k) / N; c.push([xw(z) + u * (XE - xw(z)), z]); }
    col.push(c);
  }
  const top = ([x, z]) => [x, Math.max(deck(z), h(x, z) + 0.03), z];
  for (let i = 0; i < U; i++) for (let k = 0; k < N; k++) {
    const a = col[i][k], b = col[i + 1][k], c = col[i + 1][k + 1], d = col[i][k + 1];
    quad(p, top(a), top(d), top(c), top(b), far ? COL.paver : (k + i) % 2 ? COL.paver : COL.paver2);
  }
  if (!far) {
    // the slabs' joints: across every second row, along every column
    for (let k = 2; k < N; k += 2) {
      const a = col[0][k], b = col[U][k], ty = deck(a[1]) + 0.012, e = 0.05;
      quad(p, [a[0], ty, a[1] - e], [a[0], ty, a[1] + e], [b[0], ty, b[1] + e], [b[0], ty, b[1] - e], COL.joint);
    }
    for (let i = 1; i < U; i++) for (let k = 0; k < N; k++) {
      const a = col[i][k], b = col[i][k + 1], e = 0.05;
      quad(p, [a[0] - e, deck(a[1]) + 0.012, a[1]], [b[0] - e, deck(b[1]) + 0.012, b[1]], [b[0] + e, deck(b[1]) + 0.012, b[1]], [a[0] + e, deck(a[1]) + 0.012, a[1]], COL.joint);
    }
  }
  // the west edge: a white upstand and fascia; under it, where the walk is high enough, the glazed hall
  const W = col[0];
  for (let k = 0; k < N; k++) {
    const [x0, z0] = W[k], [x1, z1] = W[k + 1], y0 = deck(z0), y1 = deck(z1);
    const g0 = h(x0 - 0.2, z0), g1 = h(x1 - 0.2, z1);
    const f0 = Math.max(g0, y0 - 0.8), f1 = Math.max(g1, y1 - 0.8);
    quad(p, [x0, y0 + 0.12, z0], [x0, f0 - 0.05, z0], [x1, f1 - 0.05, z1], [x1, y1 + 0.12, z1], COL.white);   // facing west
    quad(p, [x0, y0 + 0.12, z0], [x1, y1 + 0.12, z1], [x1 + 0.3, y1 + 0.12, z1], [x0 + 0.3, y0 + 0.12, z0], COL.white);
    if (far) {
      if (f0 > g0 + 0.3 || f1 > g1 + 0.3) quad(p, [x0 + 0.2, f0, z0], [x0 + 0.2, g0 - 0.05, z0], [x1 + 0.2, g1 - 0.05, z1], [x1 + 0.2, f1, z1], COL.glassFar);
      continue;
    }
    // the hall under it: glass between white frames every 1.5 m or so, a lit back wall 5 m in, its floor and ceiling
    const H0 = f0 - g0, H1 = f1 - g1;
    if (Math.max(H0, H1) < 0.5) continue;
    const ex = x1 - x0, ez = z1 - z0, L = Math.hypot(ex, ez), nx = ez / L, nz = -ex / L;   // (n: into the hall, east)
    const bays = Math.max(1, Math.round(L / 1.5));
    if (panes) panes.west[k] = [];
    for (let j = 0; j < bays; j++) {
      const t0 = j / bays, t1 = (j + 1) / bays, xa = x0 + ex * t0 + nx * 0.15, za = z0 + ez * t0 + nz * 0.15, xb = x0 + ex * t1 + nx * 0.15, zb = z0 + ez * t1 + nz * 0.15;
      const fa = f0 + (f1 - f0) * t0, fb = f0 + (f1 - f0) * t1, ga = g0 + (g1 - g0) * t0, gb = g0 + (g1 - g0) * t1;
      if (panes) panes.west[k].push(panes.add([xa, fa, za], [xa, ga, za], [xb, gb, zb], [xb, fb, zb], { a: [xa, za], b: [xb, zb], y0: ga, y1: fa, nx, nz }));
      else quad(gl, [xa, fa, za], [xa, ga, za], [xb, gb, zb], [xb, fb, zb], 0xffffff);
      p.box(0.09, fa - ga, 0.14, COL.mullion, xa, (fa + ga) / 2, za, yawOf(ex / L, ez / L));
      // inside: the floor, the back wall with its lights, the walk's underside
      const ia = [xa + nx * 5, za + nz * 5], ib = [xb + nx * 5, zb + nz * 5];
      quad(p, [xa, ga + 0.02, za], [xb, gb + 0.02, zb], [ib[0], gb + 0.02, ib[1]], [ia[0], ga + 0.02, ia[1]], COL.floor);
      quad(p, [ia[0], fa, ia[1]], [ia[0], ga, ia[1]], [ib[0], gb, ib[1]], [ib[0], fb, ib[1]], j % 3 === 1 ? 0xd8c9a8 : COL.hallWall);
      quad(p, [xa, fa, za], [ia[0], fa, ia[1]], [ib[0], fb, ib[1]], [xb, fb, zb], COL.under);
    }
    p.box(L, 0.08, 0.16, COL.mullion, (x0 + x1) / 2 + nx * 0.15, (Math.min(f0, f1) + 0.04), (z0 + z1) / 2 + nz * 0.15, yawOf(ex / L, ez / L));
  }
  // the walk's east face under the glass (the hall's west wall) and the hall: its floor, its lit back wall at XR
  const NR = far ? 6 : 26;                 // (26: as glassRows, the glass wall's rows that break)
  const zEndR = endAt(XE, ROOF_END), zEndB = endAt(XR, ROOF_END);
  const rows = (ze) => Array.from({ length: NR + 1 }, (_, k) => ZN + ((ze - ZN) * k) / NR);
  const zr = rows(zEndR), zb = rows(zEndB);
  for (let k = 0; k < NR; k++) {
    const z0 = zr[k], z1 = zr[k + 1], b0 = zb[k], b1 = zb[k + 1];
    const g0 = h(XE + 1, z0), g1 = h(XE + 1, z1), d0 = deck(z0), d1 = deck(z1);
    const r0 = roofY(XE, z0, 0), r1 = roofY(XE, z1, 0);
    if (far) {
      quad(p, [XE, d0 + 0.02, z0], [XE + 0.6, r0, z0], [XE + 0.6, r1, z1], [XE, d1 + 0.02, z1], COL.glassFar, true);
      quad(p, [XE + 0.6, r0, z0], [XR, roofY(XR, b0, 0), b0], [XR, roofY(XR, b1, 0), b1], [XE + 0.6, r1, z1], COL.glassFar, true);
      continue;
    }
    quad(p, [XE - 0.02, d0, z0], [XE - 0.02, d1, z1], [XE - 0.02, g1, z1], [XE - 0.02, g0, z0], COL.concrete2);   // facing east
    quad(p, [XE, g0 + 0.02, z0], [XE, g1 + 0.02, z1], [XR, h(XR, b1) + 0.02, b1], [XR, h(XR, b0) + 0.02, b0], COL.floor);
    const rb0 = roofY(XR, b0, 0), rb1 = roofY(XR, b1, 0), hb0 = h(XR, b0), hb1 = h(XR, b1);
    quad(p, [XR, rb0, b0], [XR, hb0, b0], [XR, hb1, b1], [XR, rb1, b1], COL.hallWall);                           // facing west
    // the exhibition's panels on the back wall, every other bay: teal, sand, blue, brick (the hall's "Time travel to
    // Soviet daily life")
    if (k % 2 === 0) {
      const pc = [0x4f9a94, 0xd8b98a, 0x4e78a8, 0xa8443a][(k / 2) % 4], zm = (b0 + b1) / 2, hy = (hb0 + hb1) / 2;
      p.box(0.06, 1.8, Math.abs(b1 - b0) * 0.7, pc, XR - 0.05, hy + 1.6, zm);
    }
    // glass: the wall up from the walk, its knee bending east, the roof to XR; glass fins at each joint
    if (panes) {
      const info = { a: [XE, z0], b: [XE, z1], y0: Math.min(d0, d1), y1: Math.min(r0, r1) - 0.6 };
      panes.rows[k] = [panes.add([XE, r0 - 0.6, z0], [XE, d0, z0], [XE, d1, z1], [XE, r1 - 0.6, z1], info),
        panes.add([XE + 0.6, r0, z0], [XE, r0 - 0.6, z0], [XE, r1 - 0.6, z1], [XE + 0.6, r1, z1], info)];
    } else {
      quad(gl, [XE, r0 - 0.6, z0], [XE, d0, z0], [XE, d1, z1], [XE, r1 - 0.6, z1], 0xffffff);
      quad(gl, [XE + 0.6, r0, z0], [XE, r0 - 0.6, z0], [XE, r1 - 0.6, z1], [XE + 0.6, r1, z1], 0xffffff);
    }
    quad(gl, [XR, roofY(XR, b0, 0), b0], [XE + 0.6, r0, z0], [XE + 0.6, r1, z1], [XR, roofY(XR, b1, 0), b1], 0xffffff);
    p.box(0.35, r0 - 0.6 - d0, 0.05, COL.fin, XE + 0.12, (r0 - 0.6 + d0) / 2, z0);
    p.add(KNEE, COL.fin, XE + 0.3, r0 - 0.3, z0);
    p.box(XR - XE - 0.6, 0.22, 0.07, COL.fin, (XE + 0.6 + XR) / 2, r0 - 0.05, (z0 + b0) / 2, Math.atan2(b0 - z0, XR - XE - 0.6) * -1);
  }
  // the glass's frame: along its foot on the walk, its knee and its top edge at XR
  if (!far) {
    for (let k = 0; k < NR; k++) {
      const z0 = zr[k], z1 = zr[k + 1], b0 = zb[k], b1 = zb[k + 1];
      quad(p, [XE - 0.05, deck(z0) + 0.15, z0], [XE - 0.05, deck(z1) + 0.15, z1], [XE + 0.1, deck(z1) + 0.15, z1], [XE + 0.1, deck(z0) + 0.15, z0], COL.mullion);
      quad(p, [XE - 0.06, deck(z0) + 0.15, z0], [XE - 0.06, deck(z0), z0], [XE - 0.06, deck(z1), z1], [XE - 0.06, deck(z1) + 0.15, z1], COL.mullion);
      quad(p, [XR, roofY(XR, b0, 0) + 0.12, b0], [XR + 0.25, roofY(XR, b0, 0) + 0.12, b0], [XR + 0.25, roofY(XR, b1, 0) + 0.12, b1], [XR, roofY(XR, b1, 0) + 0.12, b1], COL.white, true);
    }
  }
  // the lawn roof: a strip of sedum along the glass, then the grass falling to the ground; the end wall at the podium
  const LX = far ? [XR, XL] : [XR, XR + 3.2, XR + 6, XR + 9, XL];
  const lc = LX.map((x) => { const ze = endAt(x, ROOF_END); return Array.from({ length: NR + 1 }, (_, k) => ZN + ((ze - ZN) * k) / NR); });
  const ly = (x, z) => roofY(x, z, h(x, z)) + 0.02;
  for (let i = 0; i < LX.length - 1; i++) for (let k = 0; k < NR; k++) {
    const xa = LX[i], xb = LX[i + 1], za0 = lc[i][k], za1 = lc[i][k + 1], zb0 = lc[i + 1][k], zb1 = lc[i + 1][k + 1];
    const A = [xa, ly(xa, za0), za0], B = [xb, ly(xb, zb0), zb0], Cc = [xb, ly(xb, zb1), zb1], D = [xa, ly(xa, za1), za1];
    if (far) { quad(p, A, D, Cc, B, GRASS.hex); continue; }
    const sedum = i === 0 ? 0xc8ad7a : 0xffffff;
    lawn.quad(A, D, Cc, B, [xa, za0], [xa, za1], [xb, zb1], [xb, zb0], sedum);
  }
  // the hall's end at the podium (concrete, under the glass and the lawn), and its north wall on the plaza
  for (let i = -1; i < LX.length - 1; i++) {
    const xa = i < 0 ? XE : LX[i], xb = LX[i + 1], za = endAt(xa, ROOF_END), zb2 = endAt(xb, ROOF_END);
    const ya = i < 0 ? roofY(XE, za, 0) : ly(xa, za), yb = ly(xb, zb2);
    quad(p, [xa, ya, za], [xb, yb, zb2], [xb, h(xb, zb2) - 0.1, zb2], [xa, (i < 0 ? deck(za) : h(xa, za)) - 0.1, za], COL.concrete, true);
  }
  const NX = far ? 3 : 10;
  for (let j = 0; j < NX; j++) {
    const xa = XE + ((XL - XE) * j) / NX, xb = XE + ((XL - XE) * (j + 1)) / NX;
    const ya = roofY(xa, ZN, h(xa, ZN)) + 0.12, yb = roofY(xb, ZN, h(xb, ZN)) + 0.12;
    quad(p, [xa, ya, ZN - 0.3], [xb, yb, ZN - 0.3], [xb, h(xb, ZN - 0.3) - 0.1, ZN - 0.3], [xa, h(xa, ZN - 0.3) - 0.1, ZN - 0.3], COL.concrete);   // facing north
    quad(p, [xa, ya, ZN - 0.3], [xa, ya, ZN + 0.05], [xb, yb, ZN + 0.05], [xb, yb, ZN - 0.3], COL.concrete);
  }
}
const KNEE = new THREE.BoxGeometry(0.3, 0.85, 0.05).rotateZ(-Math.PI / 4);

export function createTeletornFront(scene, world, { shadows = true, busy = () => false } = {}) {
  const h = (x, z) => world.heightAt(x, z);
  const near = still(new THREE.Group()), top = still(new THREE.Group());
  near.visible = top.visible = false;
  scene.add(near, top);
  let far = null;

  // ---- breaking glass (Martin, 1 Dec 2026: "if i crash into the side of the lower part, the glass windows will break,
  // but i cannot drive into it as it is just too narrow between the posts. however on the upper part ... allow me to
  // brake the glass and drive into it"; "perhaps let the terrace inside glass also shatter"): the hall's glass under
  // the walk's west edge breaks and holds the car; a row of the glass wall breaks and lets it into the hall under the
  // glass roof (6.6 m wide, its floor down to 3.4 m under the walk at the podium's end), a way out where the walk is
  // low; the storey's glass up on the terrace breaks against its wall. All of it whole again once the car is away.
  let fp = null, tp = null, shardsF = null, shardsT = null, lastCar = null, smashN = 0, smashV = 0, topF = 0;
  let pvx = 0, pvz = 0;
  const rowWalls = Array.from({ length: NR }, () => []), rowOut = new Array(NR).fill(false);
  const face = (x0, z0, x1, z1, top, more) => {     // a face along the line, its outside on the right going x0 -> x1 (north up)
    const ex = x1 - x0, ez = z1 - z0, l = Math.hypot(ex, ez), hz = 0.3;
    return { x: (x0 + x1) / 2 + (ez / l) * hz, z: (z0 + z1) / 2 - (ex / l) * hz, yaw: yawOf(ex / l, ez / l) + Math.PI, hx: l / 2 + 0.05, hz, top, low: -Infinity, ...more };
  };
  const smashed = (n, v) => { smashN += n; smashV = Math.max(smashV, v); };
  function breakRow(k, v, dir) {
    if (rowOut[k] || !fp) return;
    rowOut[k] = true;
    for (const b of rowWalls[k]) { b.top0 = b.top; b.top = -1e9; }
    let n = 0;
    for (const i of fp.rows[k] || []) if (fp.break(i)) n++;
    const q = fp.list[fp.rows[k]?.[0]];
    if (q) shardsF.burst(q.a, q.b, q.y0 + 0.2, q.y1, dir, 0, Math.max(v, 2), 70);
    smashed(n, v);
  }
  // (a wall of the glass wall's row: hit at a run it breaks, takes a quarter of the speed into it and lets the car on)
  // (from inside, where the walk is low, the hall is too narrow to get up speed across it: a push does)
  function rowGive(b, v) {
    if (!fp || v < (b.dir < 0 ? 1 : BREAK_V)) return null;
    breakRow(b.row, v, b.dir);
    return { depth: 0, dv: v * 0.25, hit: v * 0.35 };
  }
  // (the west side's glass: the panes the car hits break, the frames between them stay a wall)
  function westGive(b, v) {
    if (!fp || v < BREAK_V || !lastCar) return null;
    let n = 0;
    for (const i of fp.west[b.seg] || []) {
      const q = fp.list[i];
      if (q.out || Math.hypot((q.a[0] + q.b[0]) / 2 - lastCar.x, (q.a[1] + q.b[1]) / 2 - lastCar.z) > 2.6) continue;
      fp.break(i); n++;
      shardsF.burst(q.a, q.b, q.y0, q.y1, q.nx, q.nz, v, 26);
    }
    if (n) smashed(n, v);
    return null;
  }
  // the storey's glass on the terrace: a corner of the car into it at a run breaks the panes there (its wall holds)
  function storey(car) {
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    const wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz;
    if (Math.abs(car.y - topF) < 1.5 && !car.crash) {
      const hl = car.halfLen ?? 2.2, hw = car.halfWid ?? 0.9;
      for (const [l, w] of CORNERS) {
        const dx = car.x + fx * hl * l + rx * hw * w - T[0], dz = car.z + fz * hl * l + rz * hw * w - T[1], r = Math.hypot(dx, dz);
        if (r > 13.4) continue;
        // (into the glass now, or the frame before: by now the wall has stopped it)
        const vin = Math.max(-(wvx * dx + wvz * dz) / r, -(pvx * dx + pvz * dz) / r);
        if (vin < BREAK_V) continue;
        const a = Math.atan2(dz, dx);
        let n = 0;
        for (let i = 0; i < tp.list.length; i++) {
          const q = tp.list[i];
          let d = q.am - a; d = Math.abs(Math.atan2(Math.sin(d), Math.cos(d)));
          if (d > 1.4 / 13 || !tp.break(i)) continue;
          n++;
          shardsT.burst(q.a, q.b, q.y0, q.y1, -Math.cos(q.am), -Math.sin(q.am), vin, 30);
        }
        if (n) smashed(n, vin);
      }
    }
    pvx = wvx; pvz = wvz;
  }

  // ---- what the cars feel, from the start (only numbers: nothing is drawn until the car comes near)
  world.addClearing({ test: (x, z) => (z > ZN - 8 && z < ZS && x > 2266 && x < XL + 1) || (x > 2286 && x < 2309 && z > ZN - 8 && z < ZN) });
  world.addSlab({ x0: 2269, x1: XE, z0: ZN, z1: ZS, at: (x, z) => (x < xw(z) || podD(x, z) < POD - 0.3 ? -Infinity : Math.max(deck(z), h(x, z) + 0.03)) });
  world.addSlab({ x0: XE + 0.25, x1: XL, z0: ZN, z1: ZS, at: (x, z) => (podD(x, z) < ROOF_END ? -Infinity : Math.max(roofY(x, z, h(x, z)), h(x, z))) });
  {
    // walls that stop only the cars below their tops (world.addLedges: a box's face at its local -z, pushing out that
    // way): a car on the walk drives off its west edge, one on the lawn roof drives over the glass's top
    const L = [], G = 24.45;
    // the glazed west side, where the walk is 0.6 m over the lawn or more (its outside: west, going south), in the
    // stretches its glass is drawn in (gateway's W): hit hard, the panes there break, and the frames hold the car
    const ze = endAt(xw(ZS), POD);
    for (let k = 0; k < 23; k++) {
      const z = ZN + ((ze - ZN) * k) / 23, z1 = Math.min(ZS, ZN + ((ze - ZN) * (k + 1)) / 23);
      if (deck(z) - G < 0.6) continue;
      L.push(face(xw(z), z, xw(z1), z1, deck(z) - 0.35, { give: westGive, seg: k }));
    }
    // the glass wall, up to its top (its outside: the walk, west; going south), a wall to each of the glass's rows: hit
    // hard, that row breaks and lets the car through into the hall (Martin: "allow me to brake the glass and drive
    // into it")
    const zr = glassRows();
    for (let k = 0; k < NR; k++) {
      const b = face(XE, zr[k], XE, zr[k + 1], deck(zr[k]) + GH - 1.0, { give: rowGive, row: k, dir: 1 });
      L.push(b); rowWalls[k].push(b);
    }
    L.push(face(XE, zr[NR], XE, ZS, deck(ZS) + GH - 1.0));
    // the hall's north wall on the plaza (outside: north, going west), and its end at the podium (outside: south, going east)
    for (let x = XE; x < XL - 0.5; x += 2) L.push(face(x + 2, ZN - 0.3, x, ZN - 0.3, roofY(x + 2, ZN, G) - 0.3));
    for (let i = 0; i < 6; i++) {
      const xa = XE + ((XL - XE) * i) / 6, xb = XE + ((XL - XE) * (i + 1)) / 6;
      L.push(face(xa, endAt(xa, ROOF_END), xb, endAt(xb, ROOF_END), roofY(xb, endAt(xb, ROOF_END), G) - 0.3));
    }
    world.addLedges(L);
    const S = [];
    // the kiosk, the exhibits, the tent, the dome, the dish, the flags
    S.push({ x: 2291, z: -1053.6, yaw: 0, hx: 1.5, hz: 1.0 }, { x: 2297.2, z: -1054.2, yaw: 0, hx: 1.9, hz: 0.9 }, { x: 2303.6, z: -1054.4, yaw: 0, hx: 2.5, hz: 1.0 });
    for (const [x, z, r] of [[2279, -962, 4.2], [2251, -997, 2.6], [2257, -1017, 1.2]]) S.push({ x, z, yaw: 0, hx: r * 0.75, hz: r * 0.75 }, { x, z, yaw: Math.PI / 4, hx: r * 0.75, hz: r * 0.75 });
    for (const [x, z] of FLAGS) S.push({ x, z, yaw: 0, hx: 0.12, hz: 0.12 });
    world.addSolids(S);
  }

  // ---- the hall under the glass, from inside (with the gateway, when the ground's heights are known): the walk's side
  // where it stands 0.7 m or more over the hall's floor, else the glass seen from inside (it breaks with its row: the
  // way back out onto the walk); the back wall under the lawn roof; the ends at the plaza and at the podium
  function hallWalls() {
    const L = [], zr = glassRows(), zb = Array.from({ length: NR + 1 }, (_, k) => ZN + ((endAt(XR, ROOF_END) - ZN) * k) / NR);
    for (let k = 0; k < NR; k++) {
      const z0 = zr[k], z1 = zr[k + 1], zm = (z0 + z1) / 2;
      if (deck(zm) - h(XE + 1, zm) >= 0.7) L.push(face(XE + 0.65, z1, XE + 0.65, z0, Math.min(deck(z0), deck(z1)) - 0.35));
      else { const b = face(XE + 0.65, z1, XE + 0.65, z0, deck(z1) + GH - 1.0, { give: rowGive, row: k, dir: -1 }); L.push(b); rowWalls[k].push(b); }
      L.push(face(XR - 0.05, zb[k], XR - 0.05, zb[k + 1], roofY(XR, zb[k + 1], 0) - 0.3));
    }
    L.push(face(XE + 1.5, ZN + 0.1, XR - 0.9, ZN + 0.1, roofY(XE, ZN, 0) - 0.3));
    const zs = (x) => endAt(x, ROOF_END) - 0.65;
    L.push(face(XR - 0.9, zs(XR - 0.9), XE + 1.5, zs(XE + 1.5), roofY(XR, zs(XR), 0) - 0.3));
    world.addLedges(L);
  }

  // ---- the gateway, the playground, the café, the exhibits, the car park
  function* buildFront() {
    // (Blender's walk and garden, TLN_PREVIEW: then only the glass, the grass and the car park's lines are made here)
    const blend = TT_BLEND && (yield* gardenSteps(near, h(T[0], T[1]), T, { shadows }));
    const p = blend ? NOTHING : new Parts(), gl = new Parts(), lawn = new Sheet(), panes = new Panes();
    gateway(p, gl, lawn, h, false, panes);
    yield;
    // the plaza's end of the hall: the roof slab cantilevered north-west over it, the mural under it, the sign
    {
      const y = roofY(XE, ZN, 0) + 0.1;
      p.box(XR - XE + 3.5, 0.4, 4.2, COL.concrete, (XE + XR) / 2 - 0.75, y, ZN - 2.4);
      p.box(XR - XE + 3.5, 0.06, 4.2, COL.under, (XE + XR) / 2 - 0.75, y - 0.22, ZN - 2.4);
      const g0 = h(2296, ZN - 0.4);
      [0x5fa7a0, 0xd9bf93, 0x6c9ac4, 0xd9bf93].forEach((c, i) => p.box(2.4, 2.4, 0.05, c, XE + 1.4 + i * 2.4, g0 + 1.25, ZN - 0.36));
      p.box(6.2, 1.5, 0.08, 0xf1efe9, XE + 3.4, g0 + 3.0, ZN - 0.38);                 // the white sign over it
      for (const [w, dy] of [[5.2, 0.35], [4.6, -0.05], [3.4, -0.4]]) p.box(w, 0.16, 0.04, 0x2e3b4d, XE + 3.4, g0 + 3.0 + dy, ZN - 0.43);
    }
    // round seats on the walk's north end: concrete tubs with a wooden top
    const tub = new THREE.CylinderGeometry(0.36, 0.33, 0.42, 12), seat = new THREE.CylinderGeometry(0.37, 0.37, 0.05, 12);
    for (let i = 0; i < 7; i++) {
      const x = 2276.5 + i * 2.2, z = ZN + 2.6 + (i % 2) * 0.8, y = deck(z);
      p.add(tub, 0xd9d8d3, x, y + 0.21, z); p.add(seat, 0x9a7650, x, y + 0.445, z);
    }
    tub.dispose(); seat.dispose();
    yield;
    // the kiosk: pale blue-grey, posters behind glass, a red and white band under its roof
    {
      const x = 2291, z = -1053.6, y = h(x, z);
      p.box(3.0, 2.3, 2.0, 0xa9b7bf, x, y + 1.15, z);
      p.box(3.2, 0.12, 2.2, 0x8e999f, x, y + 2.36, z);
      for (let i = 0; i < 6; i++) p.box(0.5, 0.25, 0.06, i % 2 ? 0xc23a2e : 0xf1efe9, x - 1.25 + i * 0.5, y + 2.15, z - 1.04);
      [0xe0c14a, 0x2f2f33, 0xd34b3a, 0x3f6db0].forEach((c, i) => p.box(0.55, 0.75, 0.04, c, x - 1.0 + i * 0.66, y + 1.45, z - 1.02));
      p.box(2.8, 0.06, 0.4, 0x8e999f, x, y + 1.0, z - 1.15);
    }
    // the milk tanker on its two wheels and the RAF ambulance (white, red stripe, 03)
    {
      const x = 2297.2, z = -1054.2, y = h(x, z);
      p.add(TANK, 0xe2b72e, x, y + 1.25, z);
      p.box(3.0, 0.14, 0.9, 0x2c2e31, x, y + 0.55, z);
      p.box(1.4, 0.08, 0.08, 0x2c2e31, x - 2.1, y + 0.55, z);
      for (const s of [-1, 1]) p.add(WHEEL, 0x1d1e20, x + 0.3, y + 0.42, z + s * 0.75);
      p.box(0.5, 0.22, 0.5, 0xc23a2e, x + 0.2, y + 2.05, z);
    }
    {
      const x = 2303.6, z = -1054.4, y = h(x, z);
      p.box(4.9, 1.65, 1.95, 0xf0f0ec, x, y + 1.3, z);
      p.box(4.92, 0.3, 1.97, 0xc0392f, x, y + 1.0, z);
      p.box(4.0, 0.55, 1.98, 0x2d3540, x + 0.25, y + 1.75, z);                              // side windows
      p.box(0.08, 0.62, 1.7, 0x2d3540, x - 2.46, y + 1.72, z);                              // the windscreen
      p.box(0.35, 0.12, 0.35, 0x3a6fd0, x - 1.6, y + 2.18, z);                              // the blue lamp
      for (const sx of [-1.5, 1.5]) for (const sz of [-0.82, 0.82]) p.add(WHEEL, 0x1d1e20, x + sx, y + 0.38, z + sz);
      p.box(0.5, 0.25, 0.02, 0xc0392f, x - 2.0, y + 0.82, z - 0.99);
    }
    yield;
    // ---- the playground: grass over the tower's picture on the ground first, then the pads and the things on them
    if (blend) near.add(grassOver(h, [{ z0: -1018, z1: -970, west: (z) => 2266 + Math.max(0, z + 990) * 0.25, east: (z) => xw(z) - 0.05, soft: [4, 0] }, { z0: -1018, z1: -970, west: () => XL - 0.3, east: () => XL + 6, soft: [0, 4] }]));
    else {
      const grass = new Sheet(), z0 = -1013, z1 = -974, n = 10;
      for (let k = 0; k < n; k++) {
        const za = z0 + ((z1 - z0) * k) / n, zb = z0 + ((z1 - z0) * (k + 1)) / n;
        const wa = 2268.5 + Math.max(0, za + 990) * 0.25, wb = 2268.5 + Math.max(0, zb + 990) * 0.25, ea = xw(za) - 0.05, eb = xw(zb) - 0.05;
        grass.quad([wa, h(wa, za) + 0.04, za], [wb, h(wb, zb) + 0.04, zb], [eb, h(eb, zb) + 0.04, zb], [ea, h(ea, za) + 0.04, za], [wa, za], [wb, zb], [eb, zb], [ea, za]);
      }
      // and east of the lawn roof's foot, where the pod's picture lies on the ground too
      for (let k = 0; k < n; k++) {
        const za = z0 + ((z1 - z0) * k) / n, zb = z0 + ((z1 - z0) * (k + 1)) / n, wa = XL - 0.3, ea = XL + 4;
        grass.quad([wa, h(wa, za) + 0.04, za], [wa, h(wa, zb) + 0.04, zb], [ea, h(ea, zb) + 0.04, zb], [ea, h(ea, za) + 0.04, za], [wa, za], [wa, zb], [ea, zb], [ea, za]);
      }
      // (the lawn roof's grass and this share one drawing)
      for (let i = 0; i < grass.pos.length; i++) lawn.pos.push(grass.pos[i]);
      lawn.uv.push(...grass.uv); lawn.col.push(...grass.col);
    }
    const pad = (x, z, r, c, lift = 0.06, n = 28) => p.add(padGeo(r, n), c, x, h(x, z) + lift, z);
    pad(2257, -1017, 3.0, 0x8e9aa6);
    pad(2251, -997, 4.3, 0x6f87a3);
    pad(2239, -993, 4.3, 0xc9a27c); pad(2239, -993, 3.4, 0x3d4248, 0.08);
    pad(2273, -985, 2.4, 0x2d3238); pad(2273, -985, 1.6, 0x86b4d6, 0.08);
    pad(2270, -967, 5.8, 0x9d9b95, 0.05, 36);                                              // the café's round plaza
    if (!blend) {
      const F = flatPaint(h, 0.05);
      // the dark rubber path between the dish and the carousel, the blue strip by the walk
      // (flatPaint's quad: the strip between the line a-b and the line d-c, cut n times along them)
      const strip = (a, b, w, c) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), nx = (-dz / L) * w / 2, nz = (dx / L) * w / 2; F.quad([a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], [b[0] - nx, b[1] - nz], [a[0] - nx, a[1] - nz], c, Math.ceil(L / 3)); };
      strip([2255.5, -1014], [2242, -996.5], 1.8, 0x3a3f45);
      strip([2274.5, -1016], [2275.5, -989], 4.2, 0x4f73a8);
      const m = F.mesh();
      m.castShadow = false;
      near.add(m);
    }
    for (const z of [-1012, -1006.5, -995]) { pad(2275, z, 1.15, 0x2b3036, 0.09, 18); pad(2275, z, 1.3, 0xd8d9d6, 0.085, 18); }
    // the satellite dish on its tripod
    {
      const [x, z] = [2257, -1017], y = h(x, z), leg = new THREE.CylinderGeometry(0.06, 0.07, 3.55, 6).rotateZ(Math.atan2(1.4, 3.3));
      for (let k = 0; k < 3; k++) { const a = (k / 3) * Math.PI * 2; p.add(leg, 0x8a9098, x + Math.cos(a) * 0.7, y + 1.65, z + Math.sin(a) * 0.7, -a); }
      p.add(DISH, 0xbfe0a8, x, y + 3.5, z, 0.6);
      leg.dispose();
    }
    // the climbing dome: wooden arches and two rope rings
    {
      const [x, z] = [2251, -997], y = h(x, z);
      for (let k = 0; k < 4; k++) p.add(ARCH, 0xb59b73, x, y, z, (k * Math.PI) / 4);
      for (const [r, hy] of [[2.44, 0.9], [1.88, 1.8]]) p.add(ringGeo(r, 0.05), 0x5b4a3a, x, y + hy, z);
    }
    // the carousel, the swing arch over the blue strip, the springing balls
    {
      const [x, z] = [2239, -993], y = h(x, z);
      p.add(padGeo(1.3, 16, 0.12), 0xb0473c, x, y + 0.42, z); p.box(0.1, 1.0, 0.1, 0x8a9098, x, y + 0.75, z);
      const ya = h(2275, -1001);
      for (const a of [0.35, -0.35]) p.add(ARCH2, 0x9ea6ae, 2275, ya, -1001, Math.PI / 2 + a);
      for (const [bx, bz, c = 0xe8c25a] of [[2273.4, -1010], [2276.6, -1004], [2273.2, -998, 0x2b2e33], [2276.8, -992.5], [2273.6, -990.5, 0x2b2e33]]) p.add(BALL, c, bx, h(bx, bz) + 0.45, bz);
      p.add(padGeo(0.5, 10, 0.2), 0x3d74b8, 2273, h(2273, -985) + 0.2, -985);
    }
    yield;
    // ---- the café: the white dome tent, its see-through lower panels, the porch; tables by the podium; three flags
    if (!blend) {
      const [x, z] = [2279, -962], y = h(x, z), ico = new THREE.IcosahedronGeometry(4.3, 2).toNonIndexed(), P = ico.attributes.position.array;
      for (let i = 0; i < P.length; i += 9) {
        const cy = (P[i + 1] + P[i + 4] + P[i + 7]) / 3;
        if (cy < 0.05) continue;
        const a = [P[i] + x, P[i + 1] + y, P[i + 2] + z], b = [P[i + 3] + x, P[i + 4] + y, P[i + 5] + z], c = [P[i + 6] + x, P[i + 7] + y, P[i + 8] + z];
        if (cy > 1.7) quad(p, a, b, c, c, 0xf3f3f0); else quad(gl, a, b, c, c, 0xffffff);
      }
      ico.dispose();
      // (the see-through band: its frame drawn as thin white struts round it)
      for (let k = 0; k < 20; k++) { const a = (k / 20) * Math.PI * 2; p.box(0.05, 1.7, 0.05, 0xf3f3f0, x + Math.cos(a) * 4.05, y + 0.85, z + Math.sin(a) * 4.05); }
      p.add(PORCH, 0xf0f0ec, x - 4.6, y, z + 0.8);
      for (let k = 0; k < 4; k++) { const tx = x - 1.5 + (k % 2) * 2.4, tz = z - 1 + Math.floor(k / 2) * 2.2; p.box(0.8, 0.05, 0.8, 0x2a2c30, tx, y + 0.75, tz); p.box(0.08, 0.72, 0.08, 0x2a2c30, tx, y + 0.37, tz); }
    }
    for (let k = 0; k < 5; k++) {
      const a = Math.PI * (1.0 + k * 0.045), x = T[0] + Math.cos(a) * 29.5, z = T[1] + Math.sin(a) * 29.5, y = h(x, z);
      p.box(0.8, 0.05, 0.8, 0x26282c, x, y + 0.75, z); p.box(0.08, 0.72, 0.08, 0x26282c, x, y + 0.37, z);
      for (const s of [-1, 1]) { p.box(0.45, 0.06, 0.45, 0x3a3d42, x + s * 0.7, y + 0.46, z); p.box(0.45, 0.5, 0.05, 0x3a3d42, x + s * 0.92, y + 0.72, z, Math.PI / 2); }
    }
    FLAGS.forEach(([x, z], i) => {
      const y = h(x, z);
      p.add(POLE, 0xdcdfe2, x, y + 4.5, z);
      const bands = [[0x0072ce, 0x111111, 0xf4f4f4], [0xf4f4f4, 0x2a62b0, 0xf4f4f4], [0x2f8f4f, 0xf4f4f4, 0x2f8f4f]][i];
      // (the cloth out from the pole away from the podium, a little turned as if by a breeze)
      const yaw = 0.5, ox = -Math.cos(yaw) * 0.85, oz = Math.sin(yaw) * 0.85;
      bands.forEach((c, j) => p.box(1.6, 0.36, 0.03, c, x + ox, y + 8.25 - j * 0.36, z + oz, yaw));
    });
    yield;
    // ---- the car park: bay lines across each row and the blue bay by the walk
    {
      const F = flatPaint(h, 0.04), W = 0.11;
      for (const [ax, az, bx, bz, n] of PARK_ROWS) {
        const dx = (bx - ax) / n, dz = (bz - az) / n, L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L, cx = uz * 2.5, cz = -ux * 2.5;
        for (let i = 0; i <= n; i++) {
          const x = ax + dx * i, z = az + dz * i;
          F.quad([x - cx - ux * W / 2, z - cz - uz * W / 2], [x + cx - ux * W / 2, z + cz - uz * W / 2], [x + cx + ux * W / 2, z + cz + uz * W / 2], [x - cx + ux * W / 2, z - cz + uz * W / 2], 0xe8e8e2, 2);
        }
      }
      F.quad([2297.4, -1077.2], [2302.2, -1077.2], [2302.2, -1072.2], [2297.4, -1072.2], 0x2f63b5);
      const m = F.mesh();
      m.castShadow = false;
      near.add(m);
    }
    yield 'frame';
    const solid = blend ? null : p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (solid) { solid.castShadow = shadows; solid.receiveShadow = true; near.add(solid); }
    const glass = gl.mesh(glassMat());
    if (glass) near.add(glass);
    const pm = panes.mesh(glassMat());
    if (pm) near.add(pm);
    hallWalls();
    shardsF = glassShards(world, near, 1400);
    fp = panes;
    // (a little light of its own: the lawn roof faces away from the low sun and read nearly black)
    const grassMat = new THREE.MeshLambertMaterial({ map: grassTex(1), vertexColors: true, emissive: 0x2a2f1c, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const lm = lawn.mesh(grassMat);
    if (lm) { lm.receiveShadow = true; near.add(lm); }
    frontDone = true;
  }

  // ---- up the tower: the terrace's rail, the storey's glass, the net roof over the walk, the antennas
  function* buildTop() {
    const g = h(T[0], T[1]), [cx, cz] = T, p = new Parts(), gl = new Parts(), net = new Sheet(), F = g + TERRACE;
    const at = (a, r, y) => [cx + Math.cos(a) * r, y, cz + Math.sin(a) * r];
    // the rail: posts, the bar along their feet, the wooden handrail, the net between; as the physics has it
    // (railPieces, teletornlift.js): round between the gaps, flaring out at each gap's sides, with the terrace's floor
    // out to the flares
    const RR = TER_OUT + 0.02;
    for (const P of railPieces(RR)) {
      let s0 = 0;
      for (let k = 0; k < P.length - 1; k++) {
        const [x0, z0] = P[k], [x1, z1] = P[k + 1], L = Math.hypot(x1 - x0, z1 - z0), yaw = yawOf((x1 - x0) / L, (z1 - z0) / L), s1 = s0 + L / 0.32;
        if (L > 1.4 || k === 0) p.box(0.09, 1.12, 0.17, COL.steel, cx + x0, F + 0.56, cz + z0, yaw);
        p.box(L + 0.05, 0.07, 0.2, COL.wood, cx + (x0 + x1) / 2, F + 1.13, cz + (z0 + z1) / 2, yaw);
        p.box(L, 0.05, 0.05, COL.steel, cx + (x0 + x1) / 2, F + 0.1, cz + (z0 + z1) / 2, yaw);
        net.quad([cx + x0, F + 1.08, cz + z0], [cx + x0, F + 0.1, cz + z0], [cx + x1, F + 0.1, cz + z1], [cx + x1, F + 1.08, cz + z1], [s0, 3.1], [s0, 0], [s1, 0], [s1, 3.1]);
        s0 = s1;
        if (jobs.late()) yield;
      }
      const [xe, ze] = P.at(-1);
      p.box(0.09, 1.12, 0.17, COL.steel, cx + xe, F + 0.56, cz + ze, 0);
      // (the floor out to the flares: from the terrace's edge to the rail, where it stands out past the edge)
      for (let k = 0; k < P.length - 1; k++) {
        const [x0, z0] = P[k], [x1, z1] = P[k + 1], r0 = Math.hypot(x0, z0), r1 = Math.hypot(x1, z1);
        if (Math.max(r0, r1) < TER_OUT + 0.3) continue;
        const e0 = 21.5 / r0, e1 = 21.5 / r1;
        quad(p, [cx + x0 * e0, F + 0.004, cz + z0 * e0], [cx + x0, F + 0.004, cz + z0], [cx + x1, F + 0.004, cz + z1], [cx + x1 * e1, F + 0.004, cz + z1 * e1], 0xc8c2b5, true);
        quad(p, [cx + x0, F + 0.004, cz + z0], [cx + x0, F - 0.7, cz + z0], [cx + x1, F - 0.7, cz + z1], [cx + x1, F + 0.004, cz + z1], COL.white, true);
      }
    }
    yield;
    // the storey's glass leaning out, its frames, the sill and transom, the lights inside
    const panes = new Panes();
    const NS = 48, lean = Math.atan2(0.7, 3.15), mul = new THREE.BoxGeometry(0.1, Math.hypot(0.7, 3.15), 0.12).rotateX(lean);
    for (let k = 0; k < NS; k++) {
      const a0 = (k / NS) * Math.PI * 2, a1 = ((k + 1) / NS) * Math.PI * 2, dx = Math.cos(a0), dz = Math.sin(a0);
      const am = (a0 + a1) / 2;
      panes.add(at(a0, 13.45, F + 3.2), at(a0, 12.75, F + 0.05), at(a1, 12.75, F + 0.05), at(a1, 13.45, F + 3.2),
        { am, a: [cx + dx * 12.9, cz + dz * 12.9], b: [cx + Math.cos(a1) * 12.9, cz + Math.sin(a1) * 12.9], y0: F + 0.2, y1: F + 2.6 });
      p.add(mul, COL.white, cx + dx * 13.1, F + 1.62, cz + dz * 13.1, Math.atan2(dx, dz));
      p.box(0.5, 0.12, 0.3, COL.light, cx + Math.cos(am) * 12.3, F + 2.9, cz + Math.sin(am) * 12.3, -am);
    }
    mul.dispose();
    p.add(ringGeo(12.8, 0.13, 72), COL.white, cx, F + 0.18, cz);
    p.add(ringGeo(13.07, 0.05, 72), COL.white, cx, F + 1.5, cz);
    yield;
    // the net roof over the walk round the storey: beams out from its top, the ring at their ends, the net
    const NB = 36, R0 = 13.55, R1 = 16.6, Y0 = F + 3.3, Y1 = F + 3.6, beam = new THREE.BoxGeometry(0.12, 0.2, Math.hypot(R1 - R0, Y1 - Y0)).rotateX(-Math.atan2(Y1 - Y0, R1 - R0));
    for (let k = 0; k < NB; k++) {
      const a0 = (k / NB) * Math.PI * 2, a1 = ((k + 1) / NB) * Math.PI * 2, dx = Math.cos(a0), dz = Math.sin(a0), am = (a0 + a1) / 2;
      p.add(beam, COL.beam, cx + dx * (R0 + R1) / 2, (Y0 + Y1) / 2, cz + dz * (R0 + R1) / 2, Math.atan2(dx, dz));
      const L = 2 * R1 * Math.sin(Math.PI / NB);
      p.box(0.14, 0.18, L + 0.05, COL.beam, cx + Math.cos(am) * R1, Y1, cz + Math.sin(am) * R1, Math.PI - am);
      const s0 = (k * L) / 0.32, s1 = ((k + 1) * L) / 0.32;
      net.quad(at(a0, R0, Y0), at(a0, R1, Y1), at(a1, R1, Y1), at(a1, R0, Y0), [s0, 0], [s0, (R1 - R0) / 0.32], [s1, (R1 - R0) / 0.32], [s1, 0]);
    }
    beam.dispose();
    // the rail on the storey's roof
    for (let k = 0; k < 28; k++) {
      const a = (k / 28) * Math.PI * 2, am = ((k + 0.5) / 28) * Math.PI * 2, L = 2 * 13.4 * Math.sin(Math.PI / 28);
      p.box(0.07, 1.05, 0.07, COL.steel, cx + Math.cos(a) * 13.4, g + 178.7, cz + Math.sin(a) * 13.4);
      p.box(0.06, 0.06, L, COL.steel, cx + Math.cos(am) * 13.4, g + 179.2, cz + Math.sin(am) * 13.4, Math.PI - am);
    }
    yield;
    // the red antenna rings round the lattice's top, white panels on them
    for (let k = 0; k < 6; k++) {
      const a = (k / 6) * Math.PI * 2 + 0.26, x = cx + Math.cos(a) * 7.0, z = cz + Math.sin(a) * 7.0, y = g + 190.5;
      p.add(ringGeo(1.6, 0.09, 20), COL.red, x, y, z);
      p.box(3.2, 0.08, 0.08, COL.red, x, y, z, a); p.box(3.2, 0.08, 0.08, COL.red, x, y, z, a + Math.PI / 2);
      for (let j = 0; j < 3; j++) { const b = a + (j - 1) * 1.1; p.box(0.3, 1.3, 0.12, COL.antenna, x + Math.cos(b) * 1.55, y + 0.65, z + Math.sin(b) * 1.55, -b); }
    }
    // platforms with antenna panels up the mast, two small dishes
    const mastR = (hh) => (hh < 232 ? 2.4 - (0.3 * (hh - 190.2)) / 41.8 : hh < 276 ? 1.6 - (0.3 * (hh - 232)) / 44 : 0.75 - (0.3 * (hh - 276)) / 37);
    for (const hh of [204, 222, 244, 262, 284, 300]) {
      const r = mastR(hh) + 0.8, y = g + hh;
      p.add(ringGeo(r, 0.07, 18), COL.steel, cx, y, cz);
      const n = hh < 270 ? 8 : 6;
      for (let j = 0; j < n; j++) { const b = (j / n) * Math.PI * 2; p.box(0.26, 1.6, 0.1, COL.antenna, cx + Math.cos(b) * (r - 0.15), y + 0.85, cz + Math.sin(b) * (r - 0.15), -b); }
    }
    for (const [hh, a] of [[214, 0.9], [256, 3.6]]) p.add(DISH, COL.antenna, cx + Math.cos(a) * (mastR(hh) + 0.5), g + hh, cz + Math.sin(a) * (mastR(hh) + 0.5), Math.atan2(Math.cos(a), Math.sin(a)) + Math.PI / 2);
    yield 'frame';
    const solid = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (solid) { solid.castShadow = shadows; solid.receiveShadow = true; top.add(solid); }
    const glass = gl.mesh(glassMat());
    if (glass) top.add(glass);
    const pm = panes.mesh(glassMat());
    if (pm) top.add(pm);
    topF = F;
    shardsT = glassShards(world, top, 900, { floor: (x, z) => (Math.hypot(x - cx, z - cz) < 22 ? F : h(x, z)) });
    tp = panes;
    // (blended, not cut out: from afar its wires thin out to a faint veil rather than vanish)
    const nm = net.mesh(new THREE.MeshLambertMaterial({ map: netTex(), color: 0x9aa1a8, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
    if (nm) top.add(nm);
    topDone = true;
  }

  let frontBuilt = false, frontDone = false, topBuilt = false, topDone = false;
  return {
    info: () => ({ front: frontDone, top: topDone, near: near.visible, topShown: top.visible }),
    // the tower's own mesh: the gateway's plain stand-in, and the mesh it went into
    farGate: (p) => gateway(p, p, null, h, true),
    setFar(m) { far = m; m.visible = !near.visible; },
    update(car) {
      if (!car) return;
      const d = podD(car.x, car.z);
      if (!busy()) {
        if (!topBuilt && d < 900 && world.ready(T[0], T[1])) { topBuilt = true; jobs.add(buildTop, 'teletorn top'); }
        if (!frontBuilt && d < 450 && world.ready(2285, ZN) && world.ready(2250, -1000) && world.ready(2320, -1090)) { frontBuilt = true; jobs.add(buildFront, 'teletorn front'); }
      }
      near.visible = frontDone && d < 700;
      top.visible = topDone && d < 1050;
      if (far) far.visible = !near.visible;
      // (the car away: the glass whole again, the pieces swept)
      if (!near.visible && fp?.broken) {
        fp.reset(); shardsF.clear();
        for (let k = 0; k < NR; k++) if (rowOut[k]) { rowOut[k] = false; for (const b of rowWalls[k]) b.top = b.top0; }
      }
      if (!top.visible && tp?.broken) { tp.reset(); shardsT.clear(); }
    },
    // every frame, with the car that hits things: the storey's glass, the flying pieces, the sound (src/main.js)
    tick(car, dt, sound) {
      if (!car) return;
      lastCar = car;
      if (tp && top.visible) storey(car);
      if (shardsF) shardsF.update(dt);
      if (shardsT) shardsT.update(dt);
      if (smashN) {
        sound?.smash?.(smashN, Math.max(0.35, Math.min(1.5, smashV / 8)));
        stats.smash('glass', smashN);
        smashN = 0; smashV = 0;
      }
    },
    // (tests) how many panes are out, front and top
    glass: () => ({ front: fp?.broken ?? 0, top: tp?.broken ?? 0, rows: rowOut.filter(Boolean).length }),
  };
}

const FLAGS = [[2283.3, -955.7], [2281.4, -952.2], [2280.0, -948.5]];
// the car park's rows of bays (as src/world/tln/parkedtln.js has them): [ax, az, bx, bz, bays], the line through their middles
export const PARK_ROWS = [
  [2304.4, -1103, 2312.8, -1072, 12], [2309.2, -1103, 2317.6, -1072, 12],
  [2320.2, -1103, 2328.1, -1074, 11], [2334.6, -1108, 2340.6, -1074, 13],
];
const TANK = new THREE.CylinderGeometry(0.75, 0.75, 2.7, 16).rotateZ(Math.PI / 2);
const WHEEL = new THREE.CylinderGeometry(0.38, 0.38, 0.22, 12).rotateX(Math.PI / 2);
const DISH = new THREE.CylinderGeometry(1.1, 0.85, 0.14, 18).rotateX(0.55);
const ARCH = new THREE.TorusGeometry(2.6, 0.08, 5, 16, Math.PI);
const ARCH2 = new THREE.TorusGeometry(2.4, 0.06, 5, 16, Math.PI);
const BALL = new THREE.SphereGeometry(0.32, 10, 6);
const POLE = new THREE.CylinderGeometry(0.05, 0.08, 9, 8);
const PORCH = new THREE.CylinderGeometry(1.25, 1.25, 1.8, 12, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateY(Math.PI / 2);
const padGeo = (r, n = 28, t = 0.06) => new THREE.CylinderGeometry(r, r, t, n);
const ringGeo = (r, t, n = 24) => new THREE.TorusGeometry(r, t, 4, n).rotateX(Math.PI / 2);
let glassMaterial = null;
// the glass: clear with a cool tint, the sun's glint on it, drawn after the solid things and both sides in one go
function glassMat() {
  glassMaterial ??= new THREE.MeshPhongMaterial({ color: 0x9cbfd3, vertexColors: true, specular: 0xe8f4ff, shininess: 110, transparent: true, opacity: 0.42, side: THREE.DoubleSide, depthWrite: false });
  return glassMaterial;
}
