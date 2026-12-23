// The Audru circuit's paddock and pit lane, lived in (Martin 9 Dec 2026, with the Land Board's oblique photos of the
// paddock: "the inside of the last corner has some housing and containers on the edge of the car park ... a few parked
// cars ... some tents to the parking lot ... on the track facing side of the garages, make some doors half open or open
// and add a car inside ... in front have like spare tyres, maybe a rack for raising the car from the floor and some
// other things here and there"). Measured on the 2024 obliques and the map's own photo, never pasted:
//   - the service yard inside the last corner, beyond the service building: a green and a light blue container side by
//     side across its south west end, two red ones along the yard's track side, a grey one and a glass roofed shed after
//     them, two dark blue ones before those with a water tank, pallets, tyre heaps, a flat trailer and a small blue
//     tractor on the bare ground, and at the yard's far end by the fence the blue hut with its grey roof and a camper;
//   - the paddock car park: pop-up tents in soft colours, a table under some, a GT3 RS under the others (TENTS), and one
//     big white marquee (no names on any of them); its parked cars are src/world/parked.js's (AUDRU_ROWS, AUDRU_CARS);
//   - the pit lane: the garages standing open (PIT_OPEN in audrupits.js) with a workshop inside and a car in it, whole
//     (Martin 9 Dec: "if the car nose is out, the rest of the car is cut off, it should be shown"): a hole is cut in
//     the map's wall by drawing order, see the end of build(); the half open ones the same under their half raised door;
//     beside the doors sets of spare tyres, tyre trolleys, tool chests, trolley jacks, fuel cans, an extinguisher, a
//     scissor lift with a car up on it between two garages, and a pit board on its stand;
//   - every garage can be driven into (Martin 9 Dec: "if i try to drive into any of the pits that has a closed garage
//     door, open the door and allow me to drive into it"): a shut door gathers up as a car heads for it and its inside is
//     made then (garages()); test tools/audru-garage-test.mjs.
// Built through the work queue in a few steps when the car comes within 700 m (like the pits), one mesh of plain colours
// and the garages' insides. Colours go through the pastel paint like every place's.
import * as THREE from 'three';
import { farPlace } from '../farplace.js';
import { jobs } from '../../jobs.js';
import { still, stir } from '../../still.js';
import { Parts } from '../../race/landmarks.js';
import { PITS_FRAME, pitDoors } from './audrupits.js';
import { PRN_PREVIEW } from '../../city.js';
import { askPage, bakedPage, pageMaterial, createLay, reshaped, tint } from './blend.js';

const { W, YAW, R, PN } = PITS_FRAME;
const AT = [45, 180], NEAR = 700;
const TYRE = 0x232427, RIM = 0x8d9298, STEEL = 0x8b9096, DARK = 0x2e3136, WOOD = 0xb8a27e, WHITE = 0xeeeeea;

// ---- the cars (src/world/parked.js takes them for Pärnu): rows of bays on the paddock car park and along the garages'
// back wall, a few on the service yard's bare ground (rows as the map's: a and b the ends, n bays, perp: the cars across
// the row), and single cars: one in each open or half open garage's door, nose out, its back half inside the garage;
// one up on the scissor lift; two by the garages on the apron.
const row = (r0, r1, p, n, seed) => ({ a: W(r0, p), b: W(r1, p), n, perp: true, seed });
export const AUDRU_ROWS = [
  row(118, 160, -136, 16, 1401),      // the first row of bays from the garages
  row(150, 186, -122, 14, 1402),      // the double row's far side
  row(190, 214, -103, 9, 1403),       // the row by the service building
  row(28, 54, -168.6, 10, 1404),      // against the north west garages' back wall
  row(150, 168, -168.6, 7, 1405),     // and the south east ones'
  row(222, 234, -90, 5, 1406),        // on the bare ground before the service yard
];
// yaw for a car whose nose looks along d (parked.js: forward = (sin yaw, -cos yaw))
const yawTo = (d) => Math.atan2(d[0], -d[1]);
const LIFT_UP = 1.05;                                // (the scissor lift's platforms over the ground)
const GAP = PITS_FRAME.SEBAY / 2, LIFT_ALONG = GAP;  // (the middle of the wall between two south east doors)
// (two kinds of car only: each kind is a model built once more for the page, and a phone's memory is near its limit)
// The GT3 RS as a sneak peek of things to come (Martin 9 Dec 2026: "replace some of the parking imprezas with the
// porsche 911 gt3 rs ... in the paddock, instead of the benches under the tents, ad a few different color porsche gt3
// rs models under the tents"): parked only, its modelled body (parked.js OPTS) so each takes its own colour; null is
// its own Arctic Grey.
const GARAGE_CARS = ['m3', 'gt3rs', 'm3', 'impreza', 'gt3rs', 'm3', 'impreza', 'm3', 'gt3rs'];
const GARAGE_PAINT = { m3: ['white', 'cyan', 'silver', 'black', 'bmwred'], impreza: [null], gt3rs: [null, 'white', 'silver'] };
// the paddock's pop-up tents: r, p, w (along the garages), d (across), colour, back wall side, and the cars under it
// (paints, side by side, nose out of the open side); no car: a table and stools
export const TENTS = [
  [66, -136, 3.5, 5.6, 0xc7b3e6, 1, ['shark']],           // lilac, a pair
  [70, -136, 3.5, 5.6, 0xc7b3e6, 1, ['white']],
  [76, -136, 3.5, 5.6, 0xa7dcc6, 0, ['python']],          // mint
  [84, -122, 4.5, 3, 0xf2c0a5, -1],                        // peach
  [95, -136, 3, 3, 0x9fc4e6, 0],                           // sky blue
  [166, -122, 3, 3, 0xf3e3a6, 0],                          // pale yellow
  [108, -122, 7, 5.6, 0x464a57, -1, ['black', 'guards']],  // a dark grey team one, two cars
  [196, -136, 3, 3, 0xe8a9c0, 0],                          // pink
  [205, -122, 4.5, 3, 0xf6f4ef, 1],                        // white
];
export const AUDRU_CARS = (() => {
  const out = [];
  let k = 0;
  const kinds = {};   // (each kind's colours in turn)
  for (const d of pitDoors()) {
    if (!d.open) continue;
    const id = GARAGE_CARS[k % GARAGE_CARS.length], pl = GARAGE_PAINT[id], j = (kinds[id] = (kinds[id] ?? -1) + 1), paint = pl[j % pl.length];
    // (whole, inside: its nose half a metre in from the door; drawn before the hole in the wall, order -3)
    out.push([d.c[0] - d.n[0] * 2.75, d.c[1] - d.n[1] * 2.75, yawTo(d.n), id, paint, 0.02, -3]);
    k++;
  }
  // the car on the scissor lift before garage 12, and two waiting on the apron (before garages 5 and 16)
  // (between the doors, every garage free to drive into: along the wall from the door's middle)
  for (const [num, along, id, paint, lift] of [[12, LIFT_ALONG, 'm3', 'white', LIFT_UP + 0.02], [5, -GAP, 'm3', 'silver', 0.02], [16, -GAP, 'gt3rs', 'guards', 0.02]]) {
    const d = pitDoors().find((o) => o.row === 'se' && o.num === num), c = [d.c[0] + d.n[0] * 2.25 + d.u[0] * along, d.c[1] + d.n[1] * 2.25 + d.u[1] * along];
    out.push([c[0], c[1], yawTo(num === 5 ? [-d.u[0], -d.u[1]] : d.u), id, paint, lift]);
  }
  // the GT3 RSs under the tents, across the tent, nose out of its open side
  for (const [r, pp, w, , , side, cars] of TENTS) {
    if (!cars) continue;
    const nose = side > 0 ? [PN[0], PN[1]] : [-PN[0], -PN[1]];   // (popup()'s back wall: side x d/2 along its z, which is -PN)
    cars.forEach((paint, i) => {
      const c = W(r + (i - (cars.length - 1) / 2) * (w / cars.length), pp);
      out.push([c[0], c[1], yawTo(nose), 'gt3rs', paint, 0.02]);
    });
  }
  return out;
})();

// ---- the garages' insides (the open ones when the paddock builds, a shut one when its door first opens)
const floorAt = (world, d) => world.heightAt(d.c[0] + d.n[0] * 1.5, d.c[1] + d.n[1] * 1.5) - 0.03;
// a box in a door's frame for a Parts: along the wall a0..a1, out from it o0..o1 (inside is negative), y over the floor
const doorBox = (d, gy) => {
  const yaw = Math.atan2(-d.u[1], d.u[0]);
  return (P, a0, a1, o0, o1, y0, y1, hex) => {
    const am = (a0 + a1) / 2, om = (o0 + o1) / 2, x = d.c[0] + d.u[0] * am + d.n[0] * om, z = d.c[1] + d.u[1] * am + d.n[1] * om;
    P.box(a1 - a0, y1 - y0, o1 - o0, hex, x, gy + (y0 + y1) / 2, z, yaw);
  };
};
// the same as a box for world.addSolids / addFree (its local x along the wall)
const sbox = (d, a0, a1, o0, o1, more = {}) => {
  const am = (a0 + a1) / 2, om = (o0 + o1) / 2;
  return { x: d.c[0] + d.u[0] * am + d.n[0] * om, z: d.c[1] + d.u[1] * am + d.n[1] * om, yaw: Math.atan2(-d.u[1], d.u[0]), hx: (a1 - a0) / 2, hz: (o1 - o0) / 2, ...more };
};
let RACK_TYRE = null;
// the hole: where the wall is to show the inside (in front of the map's wall, which sits within a few cm of the line;
// ho 0.06, or well before a shut door's picture on the wall, 7 cm out (audrupits.js put; 1.5 cm before it the two
// fought), when that door is up, its reveal brought out to it);
// the workshop inside, its light painted into its colours: floor, walls, ceiling, strip lights, a bench, chests,
// tyres on racks (as deep as the garage: 6.9 m in the south east row, 5 m in the bend's and the low block's). Its walls
// stay inside the map's wall; only the door's reveal comes out to the hole.
function garageRoom(d, gy, inside, holes, ho = 0.06) {
  const box = doorBox(d, gy), yaw = Math.atan2(-d.u[1], d.u[0]);
  const rackTyre = RACK_TYRE ||= new THREE.CylinderGeometry(0.33, 0.33, 0.27, 14).rotateX(Math.PI / 2).rotateY(Math.PI / 2);
  const { w, h, D, iw } = d, H = h + 0.3, T = -0.3, F = Math.max(0.065, ho);
  box(holes, -w / 2, w / 2, ho, ho + 0.005, 0, h, 0);
  box(inside, -iw, iw, -D, T, -0.06, 0.0, 0x77787c);                           // floor (sealed grey)
  box(inside, -w / 2, w / 2, T, F, -0.06, 0.0, 0x7d7e82);
  for (let k = 1; k < 4; k++) box(inside, -iw, iw, -D * k / 4 - 0.02, -D * k / 4 + 0.02, 0.0, 0.004, 0x6a6b6f);
  box(inside, -iw, iw, -D - 0.1, -D, 0, H, 0xb3b6bb);                          // back wall
  box(inside, -iw - 0.1, -iw, -D, T, 0, H, 0xa6a9ae);                           // side walls
  box(inside, iw, iw + 0.1, -D, T, 0, H, 0x9fa2a8);
  box(inside, -iw - 0.1, iw + 0.1, -D - 0.1, T, H, H + 0.1, 0x7f8288);            // ceiling
  box(inside, -w / 2 - 0.02, -w / 2, T, F, 0, h, 0x9a9da3);                     // the door's reveal
  box(inside, w / 2, w / 2 + 0.02, T, F, 0, h, 0x95989e);
  box(inside, -w / 2, w / 2, T, F, h, h + 0.02, 0x8a8d93);
  box(inside, -w / 2, w / 2, T, -0.25, h - 0.02, H, 0x8a8d93);                   // (the wall over the door, inside)
  box(inside, -iw, iw, -D, -D + 0.02, 0, 1.0, 0x9c9fa4);                        // a darker band low on the walls
  box(inside, -iw, -iw + 0.02, -D, T, 0, 1.0, 0x96999e); box(inside, iw - 0.02, iw, -D, T, 0, 1.0, 0x92959a);
  for (const o of [-D * 0.3, -D * 0.72]) for (const a of [-w * 0.22, w * 0.22]) box(inside, a - 0.6, a + 0.6, o - 0.08, o + 0.08, H - 0.08, H - 0.02, 0xfdfbf0);
  box(inside, -1.4, 1.4, -D + 0.02, -D + 0.75, 0.0, 0.92, 0x8f939a);             // bench at the back
  box(inside, -1.45, 1.45, -D + 0.02, -D + 0.8, 0.92, 0.97, 0x5d6066);
  box(inside, -1.3, 1.3, -D + 0.02, -D + 0.04, 1.3, 2.1, 0x7d8189);             // tool board over it
  for (let k = 0; k < 9; k++) box(inside, -1.15 + k * 0.28, -1.05 + k * 0.28, -D + 0.04, -D + 0.07, 1.45 + (k % 3) * 0.18, 1.75 + (k % 3) * 0.18, 0xc5cad1);
  const ch = [0xcdb9ec, 0xa9d8c3, 0xf2c0cf, 0xb9d3ee][(d.num + (d.row === 'nw' ? 2 : d.row === 'low' ? 1 : 0)) % 4];
  box(inside, -iw + 0.05, -iw + 0.6, -D + 1.2, -D + 2.3, 0, 1.0, ch);            // tool chests by the side walls
  box(inside, iw - 0.6, iw - 0.05, -D + 0.9, -D + 1.7, 0, 1.2, ch);
  for (let k = 0; k < 4; k++) for (const y of [0.35, 1.1]) {                       // tyres on a rack by the wall
    const a = iw - 0.35, o = -1.3 - k * 0.32;
    inside.add(rackTyre, TYRE, d.c[0] + d.u[0] * a + d.n[0] * o, gy + y, d.c[1] + d.u[1] * a + d.n[1] * o, yaw);
  }
  box(inside, iw - 0.62, iw - 0.06, -2.6, -0.1, 0.0, 0.04, 0x6d7177); box(inside, iw - 0.62, iw - 0.06, -2.6, -0.1, 0.72, 0.76, 0x6d7177);
}
// a shut door's own sectional door, as the wall paints it (audrupits.js 'gd'), to gather up when it opens: just behind the hole
function doorPanel(d, gy) {
  const P = new Parts(), box = doorBox(d, gy), { w, h } = d;
  box(P, -w / 2, w / 2, -0.12, -0.08, 0, h, 0x58616e);
  for (let y = 0.48; y < h - 0.05; y += 0.48) box(P, -w / 2, w / 2, -0.08, -0.07, y - 0.02, y + 0.02, 0x4a525e);
  box(P, -w / 2, w / 2, -0.08, -0.06, 0, 0.06, 0x3d434c);
  return P;
}

// The preview's garages (the units of tools/prn/blender/pits.py): the room as wide, high and deep as the door's garage, its
// lamps' light baked in; the door's leaf, whole behind the hole (it gathers up there) or its upper half before the wall
const HOLE = 0.2;                                    // (the preview's walls stand 15 cm out, a door's frame 19)
const across = (d) => (d.u[1] * d.n[0] - d.u[0] * d.n[1] > 0 ? [-d.u[0], -d.u[1]] : d.u);   // (along the wall, to the right of one who stands before it)
function layRoom(lay, page, d, gy) {
  const { w, h, iw, D } = d, u = across(d);
  const name = reshaped(page, 'room', [w, h, iw, D].map((v) => v.toFixed(2)).join(), (x, y, z) => [
    Math.abs(x) <= 2.401 ? x * w / 4.8 : Math.sign(x) * (w / 2 + (Math.abs(x) - 2.4) * (iw - w / 2) / 0.7), y > 3.8 ? y + h - 3.9 : y, z > -0.31 ? z : -0.3 + (z + 0.3) * (D - 0.3) / 6.6]);
  lay.stretch(name, d.c, [d.c[0] + u[0], d.c[1] + u[1]], gy, gy, d.n, d.n, 1, { len: 1 });
}
const layLeaf = (lay, unit, d, gy, out) => { const u = across(d), a = [d.c[0] + d.n[0] * out, d.c[1] + d.n[1] * out]; lay.stretch(unit, a, [a[0] + u[0] * d.w / 2, a[1] + u[1] * d.w / 2], gy, gy, d.n, d.n, 1, { len: 2.4, sy: d.h / 3.9 }); };
// (the preview's tents: a 3 by 3 m pop-up drawn out to w by d, its legs and weights as thick as they are)
const drawn = (w, d, foot) => (x, y, z) => {
  const to = (v, len) => (!foot ? v * len / 3 : Math.abs(v) > 1.3 ? Math.sign(v) * (len / 2 - 1.5 + Math.abs(v)) : v * (len / 2 - 0.2) / 1.3);
  return [to(x, w), y, to(z, d)];
};
const all = (steps) => { let s; do s = steps.next(); while (!s.done); return s.value; };

function* build(world, group, shadows, G, shine, phone) {
  const pits = PRN_PREVIEW ? yield* bakedPage('pits') : null, rooms = pits && createLay(pits, { cell: 1000, name: 'garages' }), leaves = pits && createLay(pits, { cell: 1000, name: 'garage doors' });
  // (what stands in the yard, under the tents and along the pit lane: the units of tools/prn/blender/yard.py in the preview)
  const yard = PRN_PREVIEW ? yield* bakedPage('yard') : null, lay = yard && createLay(yard, { cell: 48, near: phone ? 40 : 85, name: 'audru paddock' });
  const p = new Parts(), geos = [], solids = [], frees = [], shut = [], open = [];
  const keep = (g) => (geos.push(g), g);
  // the open garages' insides: their own mesh, drawn before the hole cut in the wall for them (below)
  const inside = new Parts(), holes = new Parts();
  const gh = (q) => world.heightAt(q[0], q[1]);
  // a box in the paddock's frame: r0..r1 along the garages, p0..p1 across, y0..y1 over the ground at its middle
  const fbox = (r0, r1, p0, p1, y0, y1, hex, g = null) => {
    const c = W((r0 + r1) / 2, (p0 + p1) / 2), gy = g ?? gh(c);
    p.box(r1 - r0, y1 - y0, p1 - p0, hex, c[0], gy + (y0 + y1) / 2, c[1], YAW);
    return gy;
  };
  const solid = (r0, r1, p0, p1, tall) => { const c = W((r0 + r1) / 2, (p0 + p1) / 2); solids.push({ x: c[0], z: c[1], yaw: YAW, hx: (r1 - r0) / 2, hz: (p1 - p0) / 2, tall }); };
  // a unit of the yard's page in the frame, its front towards the pit lane unless turned
  const unit = (name, r, pp, gy, { yaw = YAW, t = 1, sy = 1 } = {}) => { const q = W(r, pp); lay.put(name, q[0], gy ?? gh(q), q[1], yaw, t, { sy }); };
  const cyl = new Map();
  const cylinder = (r, h, seg = 12) => { const k = `${r}/${h}/${seg}`; if (!cyl.has(k)) cyl.set(k, keep(new THREE.CylinderGeometry(r, r, h, seg))); return cyl.get(k); };
  // a race tyre lying down: its tread band, and the sidewalls a little in from it (a stack reads tyre by tyre)
  const tyreFlat = keep(new THREE.CylinderGeometry(0.33, 0.33, 0.19, 14)), tyreSide = keep(new THREE.CylinderGeometry(0.305, 0.305, 0.255, 14));
  const tyreUp = keep(new THREE.CylinderGeometry(0.33, 0.33, 0.27, 14).rotateX(Math.PI / 2));  // standing (its axle along local z)
  const rackTyre = keep(new THREE.CylinderGeometry(0.33, 0.33, 0.27, 14).rotateX(Math.PI / 2).rotateY(Math.PI / 2));
  const rimUp = keep(new THREE.CylinderGeometry(0.2, 0.2, 0.28, 10).rotateX(Math.PI / 2));
  // a stack of n tyres lying down at q, the top one's rim showing
  const stack = (q, n, gy = gh(q), rim = true) => {
    if (lay) for (let i = 0; i < n; i++) lay.put('tyrelow', q[0] + 0.012 * Math.sin(i * 7 + q[0]), gy + i * 0.272, q[1] + 0.012 * Math.cos(i * 5 + q[1]), i * 2.1 + q[0], 0.86 + 0.14 * Math.abs(Math.sin(i * 3 + q[1])));
    else for (let i = 0; i < n; i++) { p.add(tyreFlat, TYRE, q[0], gy + 0.135 + i * 0.275, q[1]); p.add(tyreSide, 0x2d2e32, q[0], gy + 0.135 + i * 0.275, q[1]); }
    if (rim && !lay) p.add(cylinder(0.2, 0.02, 10), RIM, q[0], gy + n * 0.275 + 0.005, q[1]);
    solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.33, hz: 0.33, tall: n * 0.275 });
  };
  // a container: along r or across (alongP), ribbed sides, darker corner posts and its doors' bars at one end
  function container(r0, p0, len, alongP, hex, rib, { h = 2.59, gy = null, doors = 1 } = {}) {
    const W_ = 2.44, r1 = alongP ? r0 + W_ : r0 + len, p1 = alongP ? p0 + len : p0 + W_;
    if (lay) {                                       // (its doors at the unit's own +x)
      const yaw = (alongP ? Math.atan2(-PN[1], PN[0]) : YAW) + (doors < 0 ? Math.PI : 0), g = gy ?? gh(W((r0 + r1) / 2, (p0 + p1) / 2));
      unit(len > 9 ? 'cont40' : 'cont20', (r0 + r1) / 2, (p0 + p1) / 2, g, { yaw, t: tint(hex) });
      solid(r0, r1, p0, p1, h);
      return g;
    }
    const g = fbox(r0, r1, p0, p1, 0, h, hex, gy);
    solid(r0, r1, p0, p1, h);
    const ribs = Math.round(len / 0.55);
    for (let i = 1; i < ribs; i++) {
      const t = i / ribs;
      if (alongP) { const pp = p0 + len * t; for (const rr of [r0 - 0.03, r1 + 0.03]) fbox(rr - 0.03, rr + 0.03, pp - 0.07, pp + 0.07, 0.15, h - 0.15, rib, g); }
      else { const rr = r0 + len * t; for (const pp of [p0 - 0.03, p1 + 0.03]) fbox(rr - 0.07, rr + 0.07, pp - 0.03, pp + 0.03, 0.15, h - 0.15, rib, g); }
    }
    // corner posts and the rails top and bottom
    for (const [rr, pp] of [[r0, p0], [r0, p1], [r1, p0], [r1, p1]]) fbox(rr - 0.06, rr + 0.06, pp - 0.06, pp + 0.06, 0, h + 0.02, rib, g);
    // the doors' locking bars at its end
    if (doors) {
      const e = alongP ? (doors > 0 ? p1 + 0.05 : p0 - 0.05) : (doors > 0 ? r1 + 0.05 : r0 - 0.05);
      for (let i = 0; i < 4; i++) {
        const o = 0.35 + i * 0.58;
        if (alongP) fbox(r0 + o - 0.025, r0 + o + 0.025, e - 0.025, e + 0.025, 0.2, h - 0.2, STEEL, g);
        else fbox(e - 0.025, e + 0.025, p0 + o - 0.025, p0 + o + 0.025, 0.2, h - 0.2, STEEL, g);
      }
    }
    return g;
  }
  const pallet = (r, pp, gy, load = 0) => {
    if (lay) {
      unit('pallet', r, pp, gy); if (load) unit('load', r, pp, gy + 0.144 * (1 - load), { sy: load, t: load > 0.5 ? 1 : 0.8 });
      return;
    }
    fbox(r - 0.6, r + 0.6, pp - 0.4, pp + 0.4, 0, 0.14, WOOD, gy);
    if (load) fbox(r - 0.5, r + 0.5, pp - 0.35, pp + 0.35, 0.14, 0.14 + load, load > 0.5 ? 0x8a8478 : 0x6f7a86, gy);
  };

  // ---- the service yard inside the last corner
  {
    // the green and the light blue forty-footers across its south west end, side by side
    const gy0 = gh(W(243.7, -136.6)) - 0.02;
    container(237.6, -136.6, 12.19, false, 0x3f8a5c, 0x357a4f, { gy: gy0 });
    container(237.6, -139.05, 12.19, false, 0x8fbcd9, 0x7eaccb, { gy: gy0 });
    // the two red ones along the track side, then the grey one and the glass roofed shed, the dark blue pair before them
    const gy1 = gh(W(252, -127)) - 0.02;
    container(250.4, -133.4, 12.19, true, 0xa3524a, 0x8f463f, { gy: gy1 });
    container(252.85, -133.0, 12.19, true, 0x9a4b44, 0x86403a, { gy: gy1 });
    container(251.2, -120.6, 6.06, true, 0xb9bdc2, 0xa6abb1, { gy: gy1 });
    const gy2 = gh(W(246.7, -113)) - 0.02;
    container(244.3, -117.2, 6.06, true, 0x2f4f86, 0x284476, { gy: gy2, doors: 1 });
    container(246.75, -117.2, 6.06, true, 0x34568f, 0x2c4a7e, { gy: gy2, doors: 1 });
    // the shed: white frame, glass walls and roof
    {
      const r0 = 251.0, r1 = 254.0, p0 = -114.3, p1 = -110.2, gy = gh(W(252.5, -112.2)) - 0.02;
      if (lay) unit('shed', (r0 + r1) / 2, (p0 + p1) / 2, gy);
      else {
        fbox(r0, r1, p0, p1, 0, 0.12, 0xd8dadc, gy);
        for (const rr of [r0, r1]) for (const pp of [p0, (p0 + p1) / 2, p1]) fbox(rr - 0.05, rr + 0.05, pp - 0.05, pp + 0.05, 0, 2.5, 0xeef0f2, gy);
        fbox(r0 + 0.02, r1 - 0.02, p0 + 0.02, p1 - 0.02, 0.12, 2.45, 0x6f8598, gy);
        fbox(r0 - 0.1, r1 + 0.1, p0 - 0.1, p1 + 0.1, 2.45, 2.55, 0xeef0f2, gy);
        fbox(r0 + 0.2, r1 - 0.2, p0 + 0.2, p1 - 0.2, 2.55, 2.6, 0x9db1c2, gy);
      }
      solid(r0, r1, p0, p1, 2.6);
    }
    // the water tank in its cage, pallets, the tyre heaps, a flat trailer
    {
      const q = W(243.2, -110.8), gy = gh(q);
      if (lay) unit('ibc', 243.2, -110.8, gy);
      else {
        p.add(cylinder(0.55, 1.25, 12), 0xa9aeb2, q[0], gy + 0.62, q[1]);
        fbox(242.6, 243.8, -111.4, -110.2, 0, 0.12, 0x7f858c, gy);
      }
      solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.6, hz: 0.6, tall: 1.3 });
    }
    yield;
    let gy = gh(W(244, -127));
    pallet(241.0, -129.0, gy, 0.4); pallet(242.4, -129.0, gy, 0.9); pallet(244.6, -126.2, gy); pallet(244.6, -125.3, gy + 0.14, 0.3);
    pallet(247.4, -121.5, gy, 0.6); pallet(239.6, -125.0, gy, 0);
    for (const [r, pp, n] of [[246.0, -128.6, 4], [246.7, -129.3, 3], [247.4, -128.6, 5], [246.4, -127.9, 2], [241.6, -121.2, 3], [242.3, -121.6, 4]]) stack(W(r, pp), n, gh(W(r, pp)));
    // a heap of old tyres tipped against the containers
    for (let i = 0; i < 7; i++) {
      const q = W(249.4 - (i % 3) * 0.5, -124.8 + Math.floor(i / 3) * 0.6), g2 = gh(q);
      if (lay) lay.put('tyreup', q[0], g2 + (i > 4 ? 0.25 : 0), q[1], YAW + 0.4 * (i % 2), 0.85);
      else p.add(tyreUp, TYRE, q[0], g2 + 0.33 + (i > 4 ? 0.25 : 0), q[1], YAW + 0.4 * (i % 2));
    }
    // the flat trailer on the bare ground
    {
      gy = gh(W(232, -100));
      if (lay) unit('trailer', 232, -100, gy);
      else {
        fbox(229.6, 234.4, -101.0, -99.0, 0.5, 0.62, 0x7d8288, gy);
        fbox(234.4, 235.6, -100.08, -99.92, 0.42, 0.5, 0x6a6f75, gy);
        for (const pp of [-101.1, -98.9]) { const q = W(232, pp); p.add(tyreUp, TYRE, q[0], gy + 0.3, q[1], YAW); }
      }
      solid(229.6, 235.6, -101.0, -99.0, 0.7);
    }
    yield;
    // the small blue tractor
    {
      const r = 239.5, pp = -94.5, gy3 = gh(W(r, pp)), BL = 0x2e5aa8;
      if (lay) unit('tractor', r, pp, gy3);
      else {
        fbox(r - 1.4, r + 0.9, pp - 0.45, pp + 0.45, 0.6, 1.35, BL, gy3);               // bonnet and body
        fbox(r - 1.5, r - 1.3, pp - 0.4, pp + 0.4, 0.65, 1.25, 0x1d2430, gy3);         // grille
        fbox(r + 0.1, r + 1.2, pp - 0.6, pp + 0.6, 1.35, 1.45, 0x30343a, gy3);          // floor of the cab
        for (const [dr, dp] of [[0.15, -0.55], [0.15, 0.55], [1.15, -0.55], [1.15, 0.55]]) fbox(r + dr - 0.04, r + dr + 0.04, pp + dp - 0.04, pp + dp + 0.04, 1.45, 2.65, DARK, gy3);
        fbox(r + 0.0, r + 1.3, pp - 0.68, pp + 0.68, 2.65, 2.75, BL, gy3);               // roof
        fbox(r + 0.2, r + 1.1, pp - 0.5, pp + 0.5, 1.45, 2.6, 0x6d8496, gy3);             // glass
        const big = keep(new THREE.CylinderGeometry(0.72, 0.72, 0.42, 14).rotateX(Math.PI / 2)), small = keep(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 12).rotateX(Math.PI / 2));
        for (const s of [-1, 1]) {
          const q = W(r + 0.7, pp + s * 0.82), q2 = W(r - 0.9, pp + s * 0.68);
          p.add(big, TYRE, q[0], gy3 + 0.72, q[1], YAW); p.add(small, TYRE, q2[0], gy3 + 0.42, q2[1], YAW);
          p.add(keep(new THREE.CylinderGeometry(0.4, 0.4, 0.44, 10).rotateX(Math.PI / 2)), 0xd6c24e, q[0], gy3 + 0.72, q[1], YAW);
        }
      }
      solid(r - 1.5, r + 1.4, pp - 1.0, pp + 1.0, 2.75);
    }
    // the blue hut with its grey roof at the yard's far end by the fence, a window and a door to the yard; the camper
    {
      const r0 = 242.2, r1 = 248.2, p0 = -73.6, p1 = -70.6, g4 = gh(W(245.2, -72.1)) - 0.03;
      if (lay) unit('hut6', 245.2, -72.1, g4);
      else {
        fbox(r0, r1, p0, p1, 0, 2.55, 0x3d5c9a, g4);
        fbox(r0 - 0.2, r1 + 0.2, p0 - 0.25, p1 + 0.25, 2.55, 2.75, 0x6d7177, g4);
        fbox(r0 + 0.8, r0 + 1.75, p0 - 0.04, p0, 0, 2.05, 0x2f3540, g4);                // door
        fbox(r0 + 2.6, r0 + 4.2, p0 - 0.04, p0, 1.0, 1.95, 0x5d7186, g4);               // window
        fbox(r0 + 2.55, r0 + 4.25, p0 - 0.06, p0 - 0.03, 0.95, 1.0, WHITE, g4);
      }
      solid(r0, r1, p0, p1, 2.75);
      const c0 = 234.0, g5 = gh(W(c0, -72.2)), camperWheel = keep(new THREE.CylinderGeometry(0.36, 0.36, 0.24, 12).rotateX(Math.PI / 2));
      if (lay) unit('camper', c0, -72.2, g5);
      else {
        fbox(c0 - 3.1, c0 + 3.1, -73.35, -71.05, 0.4, 2.95, 0xf1f0ec, g5);               // the camper's box
        fbox(c0 + 1.9, c0 + 3.1, -73.37, -71.03, 1.45, 2.1, 0x3b4450, g5);               // its cab's windows
        fbox(c0 - 2.6, c0 + 1.4, -73.37, -71.03, 1.65, 1.95, 0xc7a8d8, g5);               // a soft lilac stripe
        fbox(c0 - 2.0, c0 - 0.6, -73.38, -73.33, 1.4, 1.9, 0x46515e, g5);
        for (const rr of [c0 - 1.9, c0 + 2.0]) for (const pp of [-73.4, -71.0]) { const q = W(rr, pp); p.add(camperWheel, TYRE, q[0], g5 + 0.36, q[1], YAW); }
      }
      solid(c0 - 3.1, c0 + 3.1, -73.35, -71.05, 2.95);
    }
  }
  yield;

  // ---- tents on the paddock car park: pop-ups (w x d, in soft colours), a table or a car under each; one big white marquee
  {
    const pyr = keep(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4, 1).rotateY(Math.PI / 4));
    const pa = pyr.attributes.position.array, pn = pyr.attributes.normal.array, pi = pyr.index ? pyr.index.array : null, pcount = pyr.index ? pyr.index.count : pyr.attributes.position.count;
    function popup(r, pp, w, d, hex, { side = 0, turn = 0, car = false } = {}) {
      const c = W(r, pp), gy = gh(c), H = 2.15, yaw = YAW + turn;
      const ax = [Math.cos(yaw), -Math.sin(yaw)], az = [Math.sin(yaw), Math.cos(yaw)];
      const at = (x, z) => [c[0] + ax[0] * x + az[0] * z, c[1] + ax[1] * x + az[1] * z];
      const posts = () => { for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const q = at(sx * (w / 2 - 0.04), sz * (d / 2 - 0.04)); solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.05, hz: 0.05, tall: H }); } };
      if (lay) {
        const k = `${w},${d}`, t = tint(hex);
        lay.put(reshaped(yard, 'tenttop', k, drawn(w, d, false)), c[0], gy, c[1], yaw, t);
        lay.put(reshaped(yard, 'tentlegs', k, drawn(w, d, true)), c[0], gy, c[1], yaw);
        if (side) { const q = at(0, side * (d / 2 - 0.02)); lay.put(reshaped(yard, 'tentwall', `${w}`, drawn(w, 3, false)), q[0], gy, q[1], yaw, t); }
        if (!car) { const q = at(0, side ? -side * 0.2 : 0); lay.put('table', q[0], gy, q[1], yaw + Math.PI); }
        posts();
        return;
      }
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const q = at(sx * (w / 2 - 0.04), sz * (d / 2 - 0.04)); p.box(0.045, H, 0.045, 0xc9ccd0, q[0], gy + H / 2, q[1], yaw); }
      // the valance round its top, the roof (a low pyramid) over it
      for (const sz of [-1, 1]) { const q = at(0, sz * d / 2); p.box(w, 0.26, 0.02, hex, q[0], gy + H - 0.13, q[1], yaw); }
      for (const sx of [-1, 1]) { const q = at(sx * w / 2, 0); p.box(0.02, 0.26, d, hex, q[0], gy + H - 0.13, q[1], yaw); }
      p.put(pa, pn, pi, pcount, w, 0.75, d, hex, c[0], gy + H + 0.375, c[1], yaw);
      // a back wall when it has one
      if (side) { const q = at(0, side * (d / 2 - 0.02)); p.box(w - 0.06, H - 0.26, 0.02, hex, q[0], gy + (H - 0.26) / 2, q[1], yaw); }
      // a folding table and a stool or two (none where a car stands under it: the car is parked.js's)
      if (!car) {
        const t = at(0, side ? -side * 0.2 : 0);
        p.box(Math.min(1.8, w - 0.6), 0.04, 0.7, 0xf0efe9, t[0], gy + 0.74, t[1], yaw);
        for (const sx of [-1, 1]) { const q = at(sx * Math.min(0.8, w / 2 - 0.4), side ? -side * 0.2 : 0); p.box(0.04, 0.72, 0.6, 0x9aa0a6, q[0], gy + 0.36, q[1], yaw); }
        for (const sx of [-0.5, 0.6]) { const q = at(sx, (side ? -side * 0.2 : 0) - 0.75); p.box(0.4, 0.45, 0.4, 0x4a4e55, q[0], gy + 0.225, q[1], yaw); }
      }
      posts();
    }
    // (on the rows of bays the parked cars leave free, clear of the lanes between them)
    for (const [r, pp, w, d, hex, side, cars] of TENTS) popup(r, pp, w, d, hex, { side, car: !!cars });
    yield;
    // the big white marquee: walls with a band of clear windows, a ridge roof
    {
      const r0 = 124, r1 = 139, p0 = -108.5, p1 = -98.5, c = W((r0 + r1) / 2, (p0 + p1) / 2), gy = gh(c) - 0.02, Hw = 2.6, Hr = 1.6;
      if (lay) unit('marquee', (r0 + r1) / 2, (p0 + p1) / 2, gy);
      else {
        fbox(r0, r1, p0, p1, 0, Hw, 0xf4f3ef, gy);
        for (const pp of [p0 - 0.02, p1 + 0.02]) for (let i = 0; i < 5; i++) fbox(r0 + 0.8 + i * 2.9, r0 + 2.6 + i * 2.9, pp - 0.01, pp + 0.01, 1.2, 2.1, 0xb9c6d1, gy);
        fbox((r0 + r1) / 2 - 1.2, (r0 + r1) / 2 + 1.2, p0 - 0.03, p0 - 0.01, 0, 2.3, 0xe2e1dc, gy);     // the door flap rolled
        // its frame's uprights showing through the cloth every three metres, and the grey sheet weights at the foot
        for (let r = r0; r <= r1 + 0.01; r += 3) for (const pp of [p0 - 0.025, p1 + 0.025]) fbox(r - 0.05, r + 0.05, pp - 0.01, pp + 0.01, 0, Hw, 0xd3d6da, gy);
        for (const pp of [p0 - 0.05, p1 + 0.05]) fbox(r0, r1, pp - 0.03, pp + 0.03, 0, 0.18, 0x9ea3a9, gy);
        const prism = keep(new THREE.CylinderGeometry(1, 1, 1, 3, 1).rotateZ(Math.PI / 2).rotateX(-Math.PI / 2));
        // (a triangular prism along local x: its ridge up, sides down to the eaves)
        const pr = prism.attributes.position.array, pnr = prism.attributes.normal.array;
        p.put(pr, pnr, prism.index.array, prism.index.count, r1 - r0 + 0.3, Hr / 1.5, (p1 - p0 + 0.3) / 1.732, 0xf8f7f3, c[0], gy + Hw + Hr / 3, c[1], YAW);
      }
      solid(r0, r1, p0, p1, Hw + Hr);
    }
  }
  yield;

  // ---- the pit lane: the garages' doors, the open ones' insides, and what stands before the garages
  {
    const doors = pitDoors();
    for (const d of doors) {
      const w = d.w, h = d.h, gy = floorAt(world, d), box = doorBox(d, gy);
      if (pits) {                                    // (the preview's walls have each door and its frame)
        if (!d.open) { shut.push({ d, gy, t: 0, solid: null, g: null, panel: null }); continue; }
        layRoom(rooms, pits, d, gy);
        box(holes, -w / 2, w / 2, HOLE, HOLE + 0.005, 0, d.open === 'open' ? h : h / 2, 0);
        if (d.open !== 'open') layLeaf(leaves, 'leafhalf', d, gy, 0);
        open.push({ d });
        continue;
      }
      // a steel frame round every door on the wall
      box(p, -w / 2 - 0.08, -w / 2, -0.2, 0.065, 0, h + 0.08, 0x9aa0a8);
      box(p, w / 2, w / 2 + 0.08, -0.2, 0.065, 0, h + 0.08, 0x9aa0a8);
      box(p, -w / 2 - 0.08, w / 2 + 0.08, -0.2, 0.065, h, h + 0.08, 0x9aa0a8);
      if (!d.open) { shut.push({ d, gy, t: 0, solid: null, g: null, panel: null }); continue; }
      garageRoom(d, gy, inside, holes);
      // the door: rolled up under the lintel, or down to half way
      if (d.open === 'open') box(p, -w / 2, w / 2, 0.08, 0.38, h - 0.36, h - 0.04, 0x58616e);
      else {
        box(p, -w / 2, w / 2, 0.11, 0.16, h * 0.5, h, 0x58616e);
        for (let y = h * 0.5 + 0.48; y < h; y += 0.48) box(p, -w / 2, w / 2, 0.16, 0.175, y - 0.02, y + 0.02, 0x4a525e);
        box(p, -w / 2, w / 2, 0.11, 0.18, h * 0.5, h * 0.5 + 0.08, 0x3d434c);
      }
      open.push({ d });
    }
    // every garage can be driven into (Martin 9 Dec 2026: "if i try to to drive into any of the pits that has a closed
    // garage door, open the door and allow me to drive into it"): the map's block is let go of inside each garage and in
    // its doorway, the wall's ends beside the door stay solid, and a shut door is a solid of its own that goes while
    // the door is up (see garages() below)
    for (const d of doors) {
      const { w, h, iw, D } = d;
      frees.push(sbox(d, -iw, iw, -D, -0.3), sbox(d, -w / 2, w / 2, -0.6, 0.5));   // (the map's face stands up to 30 cm out of the line here and there)
      solids.push(sbox(d, -iw - 0.2, -w / 2, -0.6, 0.0, { tall: h + 0.6 }), sbox(d, w / 2, iw + 0.2, -0.6, 0.0, { tall: h + 0.6 }));
    }
    for (const s of shut) { s.solid = sbox(s.d, -s.d.w / 2 - 0.05, s.d.w / 2 + 0.05, -0.45, 0.3, { tall: s.d.h + 0.6, removable: true }); solids.push(s.solid); }
    yield;
    // before the closed ones: what a race weekend leaves on the apron. Things stand within 2.6 m of the wall.
    const at = (d, along, out) => [d.c[0] + d.u[0] * along + d.n[0] * out, d.c[1] + d.u[1] * along + d.n[1] * out];
    const se = (num) => doors.find((o) => o.row === 'se' && o.num === num);
    const yawOf = (d) => Math.atan2(-d.u[1], d.u[0]);
    // (a unit of the yard's page before a garage, its front out from the wall)
    const stand = (name, d, along, out, t = 1) => { const q = at(d, along, out); lay.put(name, q[0], gh(q), q[1], Math.atan2(d.n[0], d.n[1]), t); };
    // a tyre trolley: two upright racks of tyres on a low frame with wheels
    const trolley = (d, along, out) => {
      const q = at(d, along, out), gy = gh(q), yaw = yawOf(d);
      solids.push({ x: q[0], z: q[1], yaw, hx: 0.75, hz: 0.4, tall: 1.6 });
      if (lay) { stand('trolley', d, along, out); return; }
      p.box(1.4, 0.06, 0.7, 0x5c6168, q[0], gy + 0.22, q[1], yaw);
      for (const s of [-0.5, 0.5]) { const h2 = at(d, along + s * 1.3, out); p.box(0.04, 1.6, 0.04, 0x5c6168, h2[0], gy + 1.0, h2[1], yaw); }
      for (let i = 0; i < 4; i++) { const t = at(d, along - 0.48 + i * 0.32, out); p.add(tyreUp, TYRE, t[0], gy + 0.58, t[1], yaw + Math.PI / 2); p.add(rimUp, i % 2 ? 0xd9dbe0 : 0x9aa1a9, t[0], gy + 0.58, t[1], yaw + Math.PI / 2); }
      for (let i = 0; i < 4; i++) { const t = at(d, along - 0.48 + i * 0.32, out); p.add(tyreUp, TYRE, t[0], gy + 1.27, t[1], yaw + Math.PI / 2); }
    };
    // a tool chest on castors (soft colours), its drawers' lines
    const chest = (d, along, out, hex, line) => {
      const q = at(d, along, out), gy = gh(q), yaw = yawOf(d);
      solids.push({ x: q[0], z: q[1], yaw, hx: 0.55, hz: 0.28, tall: 1.05 });
      if (lay) { stand('chest', d, along, out, tint(line)); return; }
      p.box(1.05, 0.9, 0.5, hex, q[0], gy + 0.55, q[1], yaw);
      for (let i = 0; i < 4; i++) { const f = at(d, along, out + 0.255); p.box(0.95, 0.03, 0.01, line, f[0], gy + 0.3 + i * 0.2, f[1], yaw); }
      p.box(1.07, 0.04, 0.52, 0x3a3d43, q[0], gy + 1.02, q[1], yaw);
    };
    // a trolley jack: low frame, long handle
    const jack = (d, along, out) => {
      if (lay) { stand('jack', d, along, out); return; }
      const q = at(d, along, out), gy = gh(q), yaw = yawOf(d);
      p.box(0.32, 0.14, 0.9, 0xd66d5f, q[0], gy + 0.1, q[1], yaw);
      const hd = keep(new THREE.BoxGeometry(0.04, 1.1, 0.04).rotateX(-0.9));
      const h2 = at(d, along, out + 0.75); p.add(hd, 0xb4b8bd, h2[0], gy + 0.45, h2[1], yaw);
    };
    const can = (d, along, out, hex) => { if (lay) { stand('can', d, along, out, tint(hex)); return; } const q = at(d, along, out), gy = gh(q); p.box(0.36, 0.45, 0.18, hex, q[0], gy + 0.225, q[1], yawOf(d)); };
    const extinguisher = (d, along, out) => { if (lay) { stand('ext', d, along, out); return; } const q = at(d, along, out), gy = gh(q); p.add(cylinder(0.09, 0.55, 8), 0xd25a50, q[0], gy + 0.275, q[1]); p.add(cylinder(0.025, 0.12, 6), DARK, q[0], gy + 0.6, q[1]); };
    // tyres in sets of four, stacked by the wall
    const sets = (d, along, out, n = 4) => stack(at(d, along, out), n, undefined, true);
    // the scissor lift before garage 12 (the car on it is parked.js's, LIFT_UP up), its arms crossed under the platforms
    {
      const d = se(12), yaw = yawOf(d), q = at(d, LIFT_ALONG, 2.25), gy = gh(q);
      if (lay) { stand('lift', d, LIFT_ALONG, 2.25); stand('power', d, LIFT_ALONG + 1.2, 0.4); }
      else for (const s of [-1, 1]) {
        const c = at(d, LIFT_ALONG, 2.25 + s * 0.62);
        p.box(1.9, 0.08, 0.5, 0x5f6a7c, c[0], gy + 0.04, c[1], yaw);                        // base
        p.box(1.9, 0.1, 0.55, 0x6f7f96, c[0], gy + LIFT_UP - 0.05, c[1], yaw);              // platform
        const len = Math.hypot(1.7, LIFT_UP - 0.1), ang = Math.atan2(LIFT_UP - 0.1, 1.7);
        for (const t of [ang, -ang]) {
          const arm = keep(new THREE.BoxGeometry(len, 0.07, 0.08).rotateZ(t));
          p.add(arm, 0x7d8a9c, c[0], gy + (LIFT_UP + 0.0) / 2, c[1], yaw);
        }
      }
      // the power unit beside it
      const u = at(d, LIFT_ALONG + 1.2, 0.4); if (!lay) p.box(0.4, 1.0, 0.4, 0x6f7f96, u[0], gy + 0.5, u[1], yaw);
      solids.push({ x: q[0], z: q[1], yaw, hx: 1.0, hz: 0.95, tall: LIFT_UP });
    }
    yield;
    // what stands where, garage by garage: beside the doors, each doorway clear to drive into (an inch past the door's
    // edge at 2.4 m from its middle; the next door's edge is 7.2 m on)
    trolley(se(1), -3.55, 0.8); sets(se(1), 2.95, 0.5); sets(se(1), 3.7, 0.5, 3); chest(se(2), -3.3, 0.45, 0xcdb9ec, 0xa894d1);
    sets(se(2), 2.95, 0.5); sets(se(2), 3.7, 0.5); can(se(2), 4.25, 0.35, 0xd8a54f); can(se(2), 4.5, 0.35, 0xd8a54f);
    chest(se(3), -3.4, 0.45, 0xa9d8c3, 0x86b9a4); extinguisher(se(3), 2.9, 0.3);
    trolley(se(4), -3.55, 0.9); jack(se(4), 3.0, 0.6); sets(se(4), 3.8, 0.5);
    extinguisher(se(6), 2.9, 0.3); sets(se(6), -3.1, 0.5, 3);
    sets(se(7), 2.95, 0.5); sets(se(7), 3.7, 0.5); sets(se(7), 4.45, 0.5); chest(se(7), -3.3, 0.45, 0xf2c0cf, 0xd79fb2);
    trolley(se(8), 3.55, 0.9); can(se(8), -2.9, 0.35, 0xd8a54f); jack(se(8), -3.4, 0.6);
    chest(se(10), -3.3, 0.45, 0xb9d3ee, 0x93b3d6); trolley(se(10), 3.55, 0.9);
    sets(se(12), -3.0, 0.5); extinguisher(se(12), -3.6, 0.3);
    sets(se(13), -3.0, 0.5); sets(se(13), -3.75, 0.5); chest(se(13), 3.3, 0.45, 0xf3e3a6, 0xd6c27f);
    jack(se(15), 3.0, 0.6); trolley(se(15), -3.55, 0.9); sets(se(15), 3.8, 0.5, 5);
    sets(se(17), -3.0, 0.5); sets(se(17), -3.75, 0.5); can(se(17), -4.4, 0.35, 0x6fa36f);
    chest(se(19), -3.3, 0.45, 0xcdb9ec, 0xa894d1); trolley(se(19), 3.55, 0.9); extinguisher(se(19), -4.2, 0.3);
    chest(se(21), 3.3, 0.45, 0xa9d8c3, 0x86b9a4); sets(se(21), -3.0, 0.5);
    // the pit board on its stand before garage 7's chest, chairs by 13 and 17
    {
      const d = se(7), q = at(d, -3.0, 1.4), gy = gh(q), yaw = yawOf(d);
      if (lay) stand('pitboard', d, -3.0, 1.4);
      else {
        p.box(0.05, 1.4, 0.05, DARK, q[0], gy + 0.7, q[1], yaw);
        p.box(0.9, 0.62, 0.04, 0x30333a, q[0], gy + 1.55, q[1], yaw);
        const f = at(d, -3.0, 1.42); p.box(0.75, 0.12, 0.01, 0xf2efe6, f[0], gy + 1.7, f[1], yaw); p.box(0.5, 0.12, 0.01, 0xf3d36f, f[0], gy + 1.5, f[1], yaw);
      }
    }
    for (const [num, along] of [[13, -4.5], [17, 2.9], [17, 3.55]]) {
      const d = se(num), q = at(d, along, 0.6), gy = gh(q), yaw = yawOf(d);
      if (lay) { stand('chair', d, along, 0.6); continue; }
      p.box(0.5, 0.06, 0.5, 0x3d4250, q[0], gy + 0.45, q[1], yaw);
      const bk = at(d, along, 0.38); p.box(0.5, 0.5, 0.04, 0x3d4250, bk[0], gy + 0.72, bk[1], yaw);
      for (const s of [-0.22, 0.22]) { const l = at(d, along + s, 0.6); p.box(0.03, 0.45, 0.45, 0x9aa0a6, l[0], gy + 0.22, l[1], yaw); }
    }
    // the north west row: a trolley and a chest by its doors
    const nw = doors.filter((o) => o.row === 'nw');
    if (nw[0]) { trolley(nw[0], -3.6, 0.9); chest(nw[0], 3.3, 0.45, 0xf2c0cf, 0xd79fb2); }
    if (nw[2]) { sets(nw[2], -3.0, 0.5); sets(nw[2], -3.75, 0.5); extinguisher(nw[2], 2.9, 0.3); }
    if (nw[3]) { jack(nw[3], 3.0, 0.6); can(nw[3], -3.0, 0.35, 0xd8a54f); }
  }
  yield 'frame';
  // The garages' insides are drawn first, then the holes write only their depth (no colour) a few cm before the wall,
  // so the map's wall and anything else behind it, drawn later, is not drawn there: the inside shows through, and the
  // cars in the garages (drawn first too: src/world/parked.js `order`) stand in it whole.
  const imat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }), hmat = new THREE.MeshBasicMaterial({ colorWrite: false });
  let rmat = null, lmat = null;
  if (pits) {
    rmat = new THREE.MeshBasicMaterial({ map: pits.map, vertexColors: true }); lmat = pageMaterial(pits, { shine });
    for (const m of yield* rooms.meshes(rmat)) { m.renderOrder = -2; group.add(m); }
    for (const m of yield* leaves.meshes(lmat, { shadows })) group.add(m);
  }
  if (lay) for (const m of yield* lay.meshes(pageMaterial(yard, { shine }), { shadows })) group.add(m);
  const im = inside.mesh(imat);
  if (im) { im.renderOrder = -2; im.matrixAutoUpdate = false; group.add(im); }
  const hm = holes.mesh(hmat);
  if (hm) { hm.renderOrder = -1; hm.matrixAutoUpdate = false; group.add(hm); }
  yield 'frame';
  const lam = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  const m = p.mesh(lam);
  if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
  for (const g of geos) g.dispose();
  for (const g of cyl.values()) g.dispose();
  yield;
  // (a door at a time: the solids round what is freed are written in again after it, and round the whole row at once
  // that was 35 ms in one step on a slow page)
  for (let i = 0; i < frees.length; i += 2) { yield* world.addFreeSteps(frees.slice(i, i + 2)); yield; }
  for (let i = 0; i < solids.length; i += 30) { world.addSolids(solids.slice(i, i + 30)); yield; }
  Object.assign(G, { group, shut, open, imat, hmat, lam, pits, rmat, lmat });
}

// ---- a shut garage's door rolls up as a car comes at it (heading for the doorway within OPEN_AT m) and down again
// once the car is CLOSE_AT m away and out; up a little over a second, down in two and a half. While a car is near a
// garage whose wall shows its inside, the car is drawn before the hole (as the cars in the garages are) or the hole
// would hide it inside.
const OPEN_AT = 26, CLOSE_AT = 28, UP_S = 1.1, DOWN_S = 2.5, CLEAR = 0.42;
function doorState(G, s, world) {
  if (s.g) return;
  const { d, gy } = s, inside = new Parts(), holes = new Parts();
  const g = s.g = new THREE.Group();
  g.name = `garage ${d.row} ${d.num}`;
  let im, pm;
  if (G.pits) {
    const room = createLay(G.pits, { name: 'garage' }), leaf = createLay(G.pits, { name: 'garage door' });
    layRoom(room, G.pits, d, gy); layLeaf(leaf, 'leaf', d, gy, -0.1);
    doorBox(d, gy)(holes, -d.w / 2, d.w / 2, HOLE, HOLE + 0.005, 0, d.h, 0);
    [im] = all(room.meshes(G.rmat)); [pm] = all(leaf.meshes(G.lmat));
    pm.matrixAutoUpdate = true;
  } else {
    garageRoom(d, gy, inside, holes, 0.2);
    im = inside.mesh(G.imat); pm = doorPanel(d, gy).mesh(G.lam);
  }
  const hm = holes.mesh(G.hmat);
  im.renderOrder = -2; hm.renderOrder = -1; pm.renderOrder = -2; pm.receiveShadow = true;
  g.add(im, hm, pm);
  s.panel = pm;
  G.group.add(g);
}
function garagesStep(G, world, car, dt, carGroup) {
  let near = false;
  const by = car && Math.hypot(car.x - AT[0], car.z - AT[1]) < 420;
  const sy = car ? Math.sin(car.yaw) : 0, cy = car ? Math.cos(car.yaw) : 0;
  const vx = by ? car.vx * sy + car.vy * cy : 0, vz = by ? -car.vx * cy + car.vy * sy : 0, sp = Math.hypot(vx, vz);
  const look = (s, d) => {
    let want = false, far = Infinity;
    if (by) {
      const rx = car.x - d.c[0], rz = car.z - d.c[1], out = rx * d.n[0] + rz * d.n[1], al = rx * d.u[0] + rz * d.u[1];
      far = Math.hypot(rx, rz);
      if (out < 9 && out > -d.D - 2 && Math.abs(al) < d.iw + 4) near = true;
      if (!s) return;
      // in it, or in its doorway, or heading for the doorway
      want = (out < 1.5 && out > -d.D - 1 && Math.abs(al) < d.iw + 0.6) || (s.t > 0 && out > -0.5 && out < 7 && Math.abs(al) < d.w / 2 + 0.3);
      if (!want && sp > 0.8 && out > 0 && out < OPEN_AT) {
        const vn = (vx * d.n[0] + vz * d.n[1]) / sp;
        if (vn < -0.35) { const k = out / -vn, hit = al + (vx * d.u[0] + vz * d.u[1]) / sp * k; want = k < OPEN_AT && Math.abs(hit) < d.w / 2 + 0.6; }
      }
    }
    if (!s) return;
    s.hold = want ? 0 : (s.hold || 0) + dt;
    if (want) {
      if (s.t < 1) { doorState(G, s, world); s.g.visible = true; s.t = Math.min(1, s.t + dt / UP_S); }
    } else if (s.t > 0 && ((far > CLOSE_AT && s.hold > 1.5) || (s.t < 1 && far > 12 && s.hold > 0.3))) s.t = Math.max(0, s.t - dt / DOWN_S);
  };
  for (const s of G.shut) look(s, s.d);
  if (by) for (const o of G.open) look(null, o.d);
  // the doors: where they are, whether their solid is there, shown or not
  for (const s of G.shut) {
    if (!s.g) continue;
    const e = s.t * s.t * (3 - 2 * s.t);
    // (gathered up under the lintel: drawn squeezed toward its top; slid up whole it showed over the roof)
    if (s.at !== e) { s.at = e; s.panel.scale.y = Math.max(0.02, 1 - e); s.panel.position.y = (s.gy + s.d.h) * (1 - s.panel.scale.y); s.panel.visible = e < 0.97; stir(s.panel); }
    if (s.t > CLEAR && s.solid.on !== false) { world.removeSolids([s.solid]); s.solid.on = false; }
    else if (s.t <= CLEAR && s.solid.on === false) { world.addSolids([s.solid]); s.solid.on = true; }
    if (s.t === 0 && s.g.visible) s.g.visible = false;
    if (s.t > 0) near ||= car && Math.hypot(car.x - s.d.c[0], car.z - s.d.c[1]) < s.d.iw + 12;
  }
  // the car drawn before the holes while near them (its own parts' order kept, moved down together)
  const want = near && carGroup ? carGroup : null;
  if (want !== G.early) {
    if (G.early) for (const [o, r] of G.orders) o.renderOrder = r;
    G.orders = new Map();
    if (want) want.traverse((o) => { if (o.isMesh) { G.orders.set(o, o.renderOrder); o.renderOrder -= 5; } });
    G.early = want;
  }
}

export function createAudruPaddock(scene, world, { shadows = true, shine = false, phone = false } = {}) {
  let built = false;
  if (PRN_PREVIEW) { askPage('pits'); askPage('yard'); }
  const G = {};
  return {
    info: () => ({ built, garages: G.shut ? G.shut.filter((s) => s.t > 0).map((s) => `${s.d.row} ${s.d.num} ${s.t.toFixed(2)}`) : null }),
    // every frame: the shut garages' doors before the car (src/main.js; null while watching), and the car's model
    garages(car, dt, carGroup) { if (G.shut) garagesStep(G, world, car, dt, carGroup); },
    garageDoors: () => G,   // (tools/audru-garage-test.mjs)
    update(car) {
      if (built || !car || Math.hypot(car.x - AT[0], car.z - AT[1]) > NEAR || !world.ready(...AT)) return;
      built = true;
      const group = farPlace(still(new THREE.Group()));
      group.name = 'audru paddock';
      scene.add(group);
      jobs.add(function* () { yield* build(world, group, shadows, G, shine, phone); }, 'audru paddock');
    },
  };
}
