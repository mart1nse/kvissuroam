// Linnahall itself (Martin, 30 Nov 2026: "Find as much pictures online of the linnahall at any angle and detail it. Also
// make sure all the stairs on top, on the back etc. are drivable"). From the Land Board's 10 cm air photo of 2025, its
// slanted photos of May 2024 from the four sides and street photos taken on the hall and under it (2015 to 2025); the
// levels are the map's own (its LOD2 block, base 185 in '-7_4', keeps its shape and stays the far form).
//
// The hall is crossed by two spines: walkways that climb from the promenade roof over the top (20.5 m) and come down on
// the sea side onto the long low wings that run out to the helipad. Each spine has seven flights of stairs, which the
// map draws as smooth slopes and holds as walls. Here:
//   - every flight is ground for the car: a ramp along the noses of its steps, its footprint free of the map's wall
//     (the low walls along the spines stay as they are, so a car stays on the walkway), and the steps drawn;
//   - the two wings and the deck round the helipad are ground at their own height (their roofs are under a metre over
//     the ground inside them, which the map takes for the street), with a ramp down to the pier where the steel stair
//     stands at the north-west corner (wider than the stair: a car has to fit);
//   - the helipad deck as it is: one level, the pad painted on it, the dark felt west of it, the glass roof of the
//     terminal at the north, the arches along the west side;
//   - the three roofs in their dark felt with pale worn patches, the high block's blue-grey sheet, the paving bands
//     across the spines and the promenade roof's grid of them, and the painted walls (graffiti) round the roof blocks.
// In the hall's frame from O: s along the promenade's axis (to the south), v across it (to the east).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { wallQuads } from './culture.js';
import { grainy, metreUV } from '../grain.js';
import { LH_BLEND, LH_YAW } from './linnahallblend.js';

// (with the hall from Blender, linnahallblend.js, the frame is the building's own to a third of a degree, or the low walls along
// the wings stand a metre off them by the pad: the walkways' places in it are the laser model's, and what lies on the deck,
// measured in the old frame, moves DV to the east; that model has the steps, the paving's bands and the roofs too)
const YP = LH_BLEND ? LH_YAW : 0.073, DV = LH_BLEND ? 1.15 : 0;
const AX = [Math.sin(YP), Math.cos(YP)], AC = [Math.cos(YP), -Math.sin(YP)], O = [-5262, 1890];
const xz = (s, v) => [O[0] + AX[0] * s + AC[0] * v, O[1] + AX[1] * s + AC[1] * v];
const sv = (x, z) => [(x - O[0]) * AX[0] + (z - O[1]) * AX[1], (x - O[0]) * AC[0] + (z - O[1]) * AC[1]];
const COL = {
  step: 0x9c9a93, step2: 0x94928b, band: 0xa9a79f, felt: 0x403f3e, felt2: 0x474645, felt3: 0x3a3938, worn: 0x6a6865, worn2: 0x85837e, worn3: 0x565453, sheet: 0x6c747c, sheet2: 0x646c74,
  deck: 0x9a978f, pad: 0x8e8b84, dark: 0x4b4d50, wall: 0xa9a69e, paint: 0xf2f1ea, yellow: 0xd9b43a, glass: 0x26303c, rib: 0xd8d8d4, arch: 0x2e3034, steel: 0x55585c, stone: 0xb3ad9c,
};
const RISE = 0.155;                                                         // a step's height
// the spines: the walkway between its low walls (v), the wing it comes down on (arm), and the knots of its level along
// s, in pairs: a flight runs from each even knot to the next
const SPINES = [
  { v: [-12.9, -5.1], arm: [-18.9, -4.6], k: [[72.2, 10.31], [65.3, 13.8], [54.2, 13.8], [50.3, 15.6], [47.7, 15.6], [37.8, 20.6], [-35.0, 20.5], [-44.7, 15.56], [-47.2, 15.56], [-50.7, 13.68], [-62.8, 13.68], [-68.9, 10.46], [-73.9, 10.46], [-83.1, 5.5]] },
  { v: [21.1, 28.9], arm: [21.1, 35.4], k: [[72.0, 10.31], [65.3, 13.6], [54.2, 13.75], [50.0, 15.5], [47.4, 15.5], [38.0, 20.6], [-35.2, 20.5], [-44.9, 15.46], [-47.0, 15.46], [-50.9, 13.6], [-62.6, 13.6], [-69.0, 10.24], [-74.2, 10.24], [-83.2, 5.4]] },
];
if (LH_BLEND) { Object.assign(SPINES[0], { v: [-12.6, -4.5], arm: [-18.7, -4.8] }); Object.assign(SPINES[1], { v: [21.3, 29.5], arm: [21.2, 35.5] }); }
const DECK_N = -168, DECK_S = -137, DECK_H = 5.45;                          // the deck between the wings, round the helipad
const PIER = { v0: LH_BLEND ? -16.4 : -17, v1: LH_BLEND ? -12.9 : -13.5, s0: DECK_N, s1: -176.5 };                // the ramp down to the pier
const PAD = { s: -153, v: 7.5 + DV };

// the flights: from the foot (s0, h0) to the head (s1, h1), n steps of depth d; the car's ramp runs along the steps'
// noses, so it starts one step before the foot and is up one step before the head
// (Martin, 1 Dec 2026: "make the car tilt its nose down earlier when starting to drive off the stairs, it's somewhat
// like a cliff edge just with an angle": the ramp's edge at the head of each flight is rounded, R metres either side of
// it, so that a car going over starts down before its front wheels reach the top step's nose; R is up to 2.6 m where
// the landing beyond is long, less on the short ones, never into the next flight)
// (the rounding dips below the landing by a quarter of the rise over R at the head's edge: kept to DROP, as a car going up
// meets a landing more than 0.3 m over its wheels as a wall, the invisible walls on the stairs of 1 Dec)
const DROP = 0.14;
const FLIGHTS = [];
for (const sp of SPINES) {
  for (let i = 0; i < sp.k.length; i += 2) {
    const a = sp.k[i], b = sp.k[i + 1], [foot, head] = a[1] < b[1] ? [a, b] : [b, a];
    const n = Math.max(2, Math.round((head[1] - foot[1]) / RISE)), L = Math.abs(head[0] - foot[0]), dir = Math.sign(head[0] - foot[0]);
    const wide = i === sp.k.length - 2;
    const beyond = head === b ? sp.k[i + 2] : sp.k[i - 1];
    const R = beyond ? Math.min(2.6, Math.abs(beyond[0] - head[0]) * 0.4, (4 * DROP * L) / (head[1] - foot[1])) : 0;
    FLIGHTS.push({ s0: foot[0], h0: foot[1], s1: head[0], h1: head[1], n, d: L / n, dir, R, v0: (wide ? sp.arm : sp.v)[0], v1: (wide ? sp.arm : sp.v)[1] });
  }
}
// what the car stands on at (s, v), or -Infinity
function topAt(s, v, pierFoot) {
  if (s < -83) {
    // the wings, the deck and the ramp to the pier
    if (s >= DECK_N) {
      if (v >= SPINES[0].arm[0] && v <= SPINES[0].arm[1]) return SPINES[0].k[13][1] + 0.02;
      if (v >= SPINES[1].arm[0] && v <= SPINES[1].arm[1]) return SPINES[1].k[13][1] + 0.02;
      if (s <= DECK_S && v > SPINES[0].arm[1] && v < SPINES[1].arm[0]) return DECK_H;
    } else if (s >= PIER.s1 && v >= PIER.v0 && v <= PIER.v1) return pierFoot + ((SPINES[0].k[13][1] + 0.02 - pierFoot) * (s - PIER.s1)) / (PIER.s0 - PIER.s1);
    if (s < -83.3) return -Infinity;
  }
  for (let i = 0; i < FLIGHTS.length; i++) {
    const f = FLIGHTS[i];
    if (v < f.v0 || v > f.v1) continue;
    const t = (s - f.s0) * f.dir + f.d;                                     // along the flight from one step before its foot
    const L = (f.s1 - f.s0) * f.dir, R = f.R;
    if (t < 0 || t > L + Math.max(f.d + 0.3, R)) continue;
    if (R > 0 && t > L - R) { const g = (f.h1 - f.h0) / L, e = Math.max(0, L + R - t); return f.h1 - (g * e * e) / (4 * R); }
    return t >= L ? f.h1 : f.h0 + ((f.h1 - f.h0) * t) / L;
  }
  return -Infinity;
}

export function createLinnahallTop(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // ---- ground for the car, at once
  {
    const cs = [[-180, -22], [-180, 38], [76, -22], [76, 38]].map(([s, v]) => xz(s, v));
    const [fx, fz] = xz(PIER.s1 - 1, (PIER.v0 + PIER.v1) / 2);
    world.addSlab({
      x0: Math.min(...cs.map((c) => c[0])), x1: Math.max(...cs.map((c) => c[0])), z0: Math.min(...cs.map((c) => c[1])), z1: Math.max(...cs.map((c) => c[1])),
      at(x, z) { const [s, v] = sv(x, z); return s < -182 || s > 76 || v < -20 || v > 36 ? -Infinity : topAt(s, v, s < DECK_N ? world.heightAt(fx, fz) : 0); },
    });
    const free = (s0, s1, v0, v1) => { const [x, z] = xz((s0 + s1) / 2, (v0 + v1) / 2); return { x, z, yaw: YP, hx: (v1 - v0) / 2, hz: (s1 - s0) / 2 }; };
    const list = FLIGHTS.map((f) => free(Math.min(f.s0, f.s1) - 3, Math.max(f.s0, f.s1) + 3, f.v0, f.v1));
    // the wings and the deck inside their outer metre (which stays the wall a car at the pier meets, and the low wall
    // a car on the deck meets), the ramp's slot through it
    list.push(free(-166.5, -86, SPINES[0].arm[0], SPINES[0].arm[1] - 0.8), free(-166.5, -86, SPINES[1].arm[0] + 0.8, SPINES[1].arm[1] - 0.9),
      free(-166.5, DECK_S - 2, SPINES[0].arm[1] - 1, SPINES[1].arm[0] + 1), free(PIER.s1 - 1.5, -166, PIER.v0 - 0.3, PIER.v1 + 0.3));
    world.addFree(list);
  }
  // the low walls along the edges of the wings and the deck: [s0, s1, v0, v1], drawn below and solid to a car up there
  // (the map's own wall under them is a wall only to a car down at the pier)
  const W0 = SPINES[0].arm, E0 = SPINES[1].arm;
  const EDGES = [[-137, -84, W0[1], W0[1] + 0.4], [-137, -84, E0[0] - 0.4, E0[0]], [DECK_N, -84, W0[0] - 0.9, W0[0] - 0.5], [DECK_N, -84, E0[1] + 0.2, E0[1] + 0.6],
    [DECK_N - 0.4, DECK_N, W0[0] - 0.9, PIER.v0 - 0.2], [DECK_N - 0.4, DECK_N, PIER.v1 + 0.2, -5 + DV], [DECK_N - 0.4, DECK_N, 19.5 + DV, E0[1] + 0.6]];

  function* build() {
    let p = new Parts();
    const geos = [];
    // (Martin, 17 Dec 2026, of the deck, its low walls and the helicopter: "same for linnahall added parts like the ground,
    // some barrier sides, the helicopter etc", after the Kopli spawn's: plain one-colour patches given real-life
    // character, light) Three kinds of surface, each one merged piece with the game's shared grain picture
    // (src/world/grain.js, 128 px painted once for the whole game) laid in metres over its vertex colours: the concrete
    // of the steps, roofs and deck, the limestone of the low walls, the helicopter's painted metal.
    const stone = new Parts(), heli = new Parts();
    // what has been drawn so far into one mesh (twice: the steps and bands, then the roofs and the deck)
    const flush = (parts = p, kind = 'concrete') => {
      const m = parts.mesh(grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), kind));
      if (m) { metreUV(m.geometry, kind); m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
      if (parts === p) p = new Parts();
    };
    const keep = (g) => (geos.push(g), g);
    // a box in the hall's frame: s0..s1 along, v0..v1 across, from y0 up to y1
    const box = (s0, s1, v0, v1, y0, y1, col, to = p) => { const [x, z] = xz((s0 + s1) / 2, (v0 + v1) / 2); to.box(Math.abs(v1 - v0), y1 - y0, Math.abs(s1 - s0), col, x, (y0 + y1) / 2, z, YP); };
    // a shade of a colour (f 1: as it is)
    const shade = (hex, f) => new THREE.Color(hex).multiplyScalar(f).getHex();
    const roofAt = (s, v, fb) => { const [x, z] = xz(s, v), r = world.roofTop(x, z, 60); return Number.isFinite(r) && Math.abs(r - fb) < 1.2 ? r : fb; };
    let seed = 7;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

    // ---- the steps of the fourteen flights
    for (const f of LH_BLEND ? [] : FLIGHTS) {
      const r = (f.h1 - f.h0) / f.n;
      for (let i = 0; i < f.n; i++) {
        const a = f.s0 + f.dir * f.d * i, b = a + f.dir * f.d, top = f.h0 + r * (i + 1);
        box(a, b, f.v0, f.v1, top - r - 0.12, top, i % 2 ? COL.step : COL.step2);
      }
      if (jobs.late()) yield;
    }
    yield;
    // ---- the paving bands across the spines' top and landings (a pale strip every 4.6 m)
    for (const sp of LH_BLEND ? [] : SPINES) {
      for (let s = -32; s < 36; s += 4.6) box(s, s + 0.45, sp.v[0], sp.v[1], 20.4, roofAt(s, (sp.v[0] + sp.v[1]) / 2, 20.55) + 0.03, COL.band);
      for (const s of [57, 61, -54, -58]) box(s, s + 0.45, sp.v[0], sp.v[1], 13.5, roofAt(s, (sp.v[0] + sp.v[1]) / 2, 13.7) + 0.03, COL.band);
    }
    yield;
    // ---- the promenade roof's grid of pale concrete bands between its darker paving: across every 6.15 m (not through
    // the row of planters down the middle), four along
    if (!LH_BLEND) {
      const lay = (s0, s1, v0, v1) => { const y = roofAt((s0 + s1) / 2, (v0 + v1) / 2, 10.36); box(s0, s1, v0, v1, y - 0.1, y + 0.025, COL.band); };
      for (let s = 77.6; s < 205; s += 6.15) { for (const [v0, v1] of [[-17.6, -6.5], [-6.5, 3.9], [13.1, 25], [25, 36.4]]) lay(s, s + 0.85, v0, v1); if (jobs.late()) yield; }
      for (const v of [-13.9, -4.9, 20.1, 29.6]) for (let s = 73; s < 205; s += 12.3) lay(s, Math.min(205.9, s + 12.3), v, v + 0.85);
    }
    yield 'frame';
    flush();
    yield 'frame';

    // ---- the roofs: dark felt in sheets of two close tones, each at the map's own height there, and over them the
    // pale worn patches (most along the edges and in the corners, as on the air photo)
    const sheets = (s0, s1, v0, v1, fb, ns, nv, cols, worn) => {
      const ds = (s1 - s0) / ns, dv = (v1 - v0) / nv;
      for (let i = 0; i < ns; i++) for (let j = 0; j < nv; j++) {
        const a = s0 + ds * i, b = v0 + dv * j, y = roofAt(a + ds / 2, b + dv / 2, fb);
        box(a, a + ds, b, b + dv, y - 0.3, y + 0.04, cols[(i * 7 + j * 3 + (rnd() < 0.35 ? 1 : 0)) % cols.length]);
      }
      for (let n = 0; n < worn; n++) {
        const edge = rnd() < 0.6, l = 2 + rnd() * 7, w = 1.2 + rnd() * 3.5, along = rnd() < 0.5;
        const ls = along ? l : w, lv = along ? w : l;
        let a = s0 + rnd() * (s1 - s0 - ls), b = v0 + rnd() * (v1 - v0 - lv);
        if (edge) { if (rnd() < 0.5) a = rnd() < 0.5 ? s0 : s1 - ls; else b = rnd() < 0.5 ? v0 : v1 - lv; }
        const y = roofAt(a + ls / 2, b + lv / 2, fb);
        box(a, a + ls, b, b + lv, y, y + 0.05 + rnd() * 0.012, [COL.worn, COL.worn2, COL.worn3][Math.floor(rnd() * 3)]);
      }
    };
    if (!LH_BLEND) {
      sheets(-32.6, 35.9, -44.2, -16.2, 18.9, 9, 4, [COL.felt, COL.felt2, COL.felt3], 34);   // the west hall
      yield;
      sheets(-32.9, 35.2, 33.4, 61.6, 18.9, 9, 4, [COL.felt, COL.felt2, COL.felt3], 46);     // the east hall
      yield;
      sheets(-33.5, 6.6, -2.4, 19.4, 18.85, 5, 3, [COL.felt, COL.felt2, COL.felt3], 30);     // the middle, north of the high block
      sheets(8, 31, -2.6, 19.6, 22.8, 3, 2, [COL.sheet, COL.sheet2], 0);                     // the high block's blue-grey sheet
    }
    yield 'frame';

    // ---- the helipad deck between the wings, and what stands at its north end
    const solids = [];
    const W = W0, E = E0, hw = SPINES[0].k[13][1] + 0.02, he = SPINES[1].k[13][1] + 0.02;
    box(DECK_N, DECK_S, W[1] - 0.3, E[0] + 0.3, 1.2, DECK_H, COL.deck);
    // the pad laid in cast slabs of a little different tones (each poured on its own day), dark joints between them
    {
      const S0 = DECK_N + 2, S1 = DECK_S - 3, V0 = -3.6 + DV, V1 = 18.6 + DV, ns = 4, nv = 4, ds = (S1 - S0) / ns, dv = (V1 - V0) / nv;
      for (let i = 0; i < ns; i++) for (let j = 0; j < nv; j++) box(S0 + ds * i, S0 + ds * (i + 1), V0 + dv * j, V0 + dv * (j + 1), DECK_H - 0.2, DECK_H + 0.02, shade(COL.pad, 0.95 + rnd() * 0.08));
      const J = 0x7b7872;
      for (let i = 1; i < ns; i++) box(S0 + ds * i - 0.025, S0 + ds * i + 0.025, V0, V1, DECK_H, DECK_H + 0.026, J);
      for (let j = 1; j < nv; j++) box(S0, S1, V0 + dv * j - 0.025, V0 + dv * j + 0.025, DECK_H, DECK_H + 0.026, J);
      // the deck's own rim round the pad a shade darker where the rain stands, and two drain grates
      for (const [a, b, c, d] of [[DECK_N, S0, -4.9, 21.4], [S1, DECK_S, -4.9, 21.4], [S0, S1, -4.9, V0], [S0, S1, V1, 21.4]]) box(a, b, c, d, DECK_H - 0.02, DECK_H + 0.004, 0x85827b);
      for (const v of [-4.3 + DV / 2, 20.8 - DV / 4]) box(PAD.s - 0.45, PAD.s + 0.45, v - 0.2, v + 0.2, DECK_H, DECK_H + 0.03, 0x3d3e40);
    }
    // the pad's white square, its yellow ring and H, worn: the paint laid in lengths, some gone thin or chipped away
    // where the skids and the cars go, the ring in arcs of paler and stronger yellow
    {
      const y0 = DECK_H, y1 = DECK_H + 0.045, worn = (c) => shade(c, 0.86 + rnd() * 0.14);
      const dashS = (a, b, v, w) => { for (let s = a; s < b - 0.01; s += 1.6) { const e = Math.min(b, s + 1.6 - (rnd() < 0.18 ? 0.5 + rnd() * 0.6 : 0.04)); box(s, e, v, v + w, y0, y1, worn(COL.paint)); } };
      const dashV = (a, b, s, w) => { for (let v = a; v < b - 0.01; v += 1.6) { const e = Math.min(b, v + 1.6 - (rnd() < 0.18 ? 0.5 + rnd() * 0.6 : 0.04)); box(s, s + w, v, e, y0, y1, worn(COL.paint)); } };
      for (const s of [DECK_N + 2.6, DECK_S - 3.9]) dashV(-3 + DV, 18 + DV, s, 0.3);
      for (const v of [-3 + DV, 17.7 + DV]) dashS(DECK_N + 2.6, DECK_S - 3.6, v, 0.3);
      const [px, pz] = xz(PAD.s, PAD.v), arcs = 14;
      for (let i = 0; i < arcs; i++) {
        const a = (i / arcs) * Math.PI * 2, gap = rnd() < 0.2 ? 0.12 : 0.015;
        p.add(keep(new THREE.RingGeometry(4.3, 5, 4, 1, a, (Math.PI * 2) / arcs - gap).rotateX(-Math.PI / 2)), shade(COL.yellow, 0.8 + rnd() * 0.2), px, y1, pz);
      }
      for (const dv of [-1, 1]) box(PAD.s - 1.7, PAD.s + 1.7, PAD.v + dv - 0.25, PAD.v + dv + 0.25, y0, y1 + 0.005, worn(COL.yellow));
      box(PAD.s - 0.25, PAD.s + 0.25, PAD.v - 1, PAD.v + 1, y0, y1 + 0.005, worn(COL.yellow));
    }
    // what the years left on it: dark oil spots under where the helicopters stand, the rubber of cars turning circles
    // on the pad (arcs of short dark lengths), a few pale patched cracks
    {
      const y = DECK_H + 0.048, [px, pz] = xz(PAD.s, PAD.v);
      for (let i = 0; i < 9; i++) {
        const r = 0.25 + rnd() * 0.7, a = rnd() * 6.28, d = rnd() * 2.2;
        p.add(keep(new THREE.CircleGeometry(r, 10).scale(1, 0.6 + rnd() * 0.4, 1).rotateX(-Math.PI / 2)), shade(COL.pad, 0.62 + rnd() * 0.15), px + Math.cos(a) * d, y - 0.001 * i, pz + Math.sin(a) * d);
      }
      for (let k = 0; k < 3; k++) {
        const cs = PAD.s + (rnd() - 0.5) * 8, cv = PAD.v + (rnd() - 0.5) * 9, R = 3.2 + rnd() * 3, a0 = rnd() * 6.28, sweep = 1.6 + rnd() * 2.6, n = Math.round((R * sweep) / 0.7);
        for (const off of [-0.8, 0.8]) for (let i = 0; i < n; i++) {
          const a = a0 + (sweep * i) / n, rr = R + off, cs2 = cs + Math.cos(a) * rr, cv2 = cv + Math.sin(a) * rr;
          if (cs2 < DECK_N + 2.5 || cs2 > DECK_S - 3.5 || cv2 < -3.2 + DV || cv2 > 18.2 + DV) continue;
          const [x, z] = xz(cs2, cv2);
          p.box(0.19, 0.004, 0.9, shade(COL.pad, 0.72 + rnd() * 0.1), x, y + 0.002 + 0.0004 * k, z, YP + a + Math.PI / 2);
        }
      }
      for (let i = 0; i < 5; i++) {
        let s = DECK_N + 4 + rnd() * 22, v = -2 + DV + rnd() * 19, a = rnd() * 6.28;
        for (let j = 0; j < 5; j++) { const l = 0.5 + rnd() * 0.9, [x, z] = xz(s + Math.cos(a) * l / 2, v + Math.sin(a) * l / 2); p.box(0.07, 0.004, l, 0xa9a59c, x, y + 0.004, z, YP + a); s += Math.cos(a) * l; v += Math.sin(a) * l; a += (rnd() - 0.5) * 1.2; }
      }
    }
    // the helicopter on the pad (Martin, 1 Dec 2026: "add a helicopter to the H launchpad"): a light twin-engine one
    // of the kind that lands here, in pastel white with a soft blue band, nose to the sea, rotor still; its cabin and
    // tail stand as solids for a car on the deck
    {
      const [px, pz] = xz(PAD.s, PAD.v), hy = DECK_H + 0.05, hyaw = YP + Math.PI;     // (nose to the north)
      const H = { body: 0xe8e4ee, band: 0x9fb6d4, glass: 0x2f3a48, dark: 0x4c4e55, skid: 0x6e7076 };
      const put = (g, col) => { heli.add(keep(g.scale(1.2, 1.2, 1.2)), col, px, hy, pz, hyaw); };   // (drawn at 1/1.2 below)
      const sph = (sx, sy, sz, x, y, z, col) => put(new THREE.SphereGeometry(1, 14, 10).scale(sx, sy, sz).translate(x, y, z), col);
      const bx = (w, h, d, x, y, z, col, rz = 0, ry = 0) => put(new THREE.BoxGeometry(w, h, d).rotateZ(rz).rotateY(ry).translate(x, y, z), col);
      sph(0.82, 0.78, 1.65, 0, 1.38, 0.15, H.body);                                   // the cabin
      sph(0.84, 0.3, 1.5, 0, 1.18, 0.1, H.band);                                      // its band
      sph(0.7, 0.55, 0.85, 0, 1.55, 1.05, H.glass);                                   // the windscreen
      sph(0.55, 0.32, 1.0, 0, 2.08, -0.35, H.body);                                   // the engine cowl
      put(new THREE.CylinderGeometry(0.1, 0.24, 4.6, 10).rotateX(Math.PI / 2).translate(0, 1.72, -3.4), H.body);   // the tail boom
      bx(0.09, 1.2, 0.75, 0, 2.2, -5.6, H.band, 0, 0);                                // the fin
      bx(1.6, 0.06, 0.4, 0, 1.75, -4.9, H.body);                                      // the stabiliser
      bx(0.05, 1.25, 0.14, 0.12, 2.25, -5.75, H.dark); bx(0.05, 0.14, 1.25, 0.12, 2.25, -5.75, H.dark);   // the tail rotor
      put(new THREE.CylinderGeometry(0.09, 0.12, 0.5, 8).translate(0, 2.55, -0.1), H.dark);              // the mast
      for (const a of [0.35, 0.35 + Math.PI / 2]) bx(10.2, 0.05, 0.3, 0, 2.82, -0.1, H.dark, 0, a);       // the four blades
      put(new THREE.CylinderGeometry(0.22, 0.22, 0.16, 10).translate(0, 2.82, -0.1), H.dark);
      for (const sx of [-1, 1]) {
        put(new THREE.CylinderGeometry(0.05, 0.05, 2.9, 6).rotateX(Math.PI / 2).translate(sx * 0.85, 0.07, 0.15), H.skid);   // the skids
        for (const z of [-0.55, 0.85]) bx(0.07, 0.7, 0.08, sx * 0.72, 0.4, z, H.skid, sx * 0.35);                          // their struts
      }
      // its detail (17 Dec 2026): the panel joints round the cabin and the boom as fine lines a shade darker than the
      // paint, the cabin's side windows and door handles, the boarding steps on the skids, the engine's two exhausts
      // and intakes, the navigation lights and the beacon, the blades' pale tips, an aerial under the belly
      const seam = 0xc3bfcc, win = 0x66758a;
      const ring = (rx, ry, y, z, col = seam, t = 0.012) => put(new THREE.TorusGeometry(1, t, 4, 36).scale(rx, ry, 1).translate(0, y, z), col);
      const onCabin = (y, z) => { const a = (y - 1.38) / 0.78, b = (z - 0.15) / 1.65, k = Math.sqrt(Math.max(0, 1 - a * a - b * b)); return 0.82 * k; };
      for (const z of [-0.95, 0.62]) { const b = (z - 0.15) / 1.65, k = Math.sqrt(1 - b * b); ring(0.825 * k, 0.785 * k, 1.38, z); }
      for (const z of [-2.2, -3.5, -4.6]) { const r = 0.24 - (0.14 * (-1.1 - z)) / 4.6; ring(r + 0.004, r + 0.004, 1.72, z); }
      for (const sx of [-1, 1]) {
        sph(0.03, 0.22, 0.78, sx * (onCabin(1.62, -0.05) - 0.012), 1.62, -0.05, win);    // the side windows in one long band
        bx(0.03, 0.5, 0.06, sx * (onCabin(1.62, -0.3) + 0.006), 1.62, -0.3, seam);        // the door's post across it
        bx(0.03, 0.03, 0.14, sx * (onCabin(1.3, 0.02) + 0.005), 1.3, 0.02, 0x7d7f87);     // the door handles
        bx(0.03, 0.03, 0.14, sx * (onCabin(1.3, -0.75) + 0.005), 1.3, -0.75, 0x7d7f87);
        bx(0.22, 0.035, 0.75, sx * 0.98, 0.38, 0.15, H.skid);                            // a boarding step on the skid's struts
        put(new THREE.CylinderGeometry(0.07, 0.09, 0.35, 8).rotateX(Math.PI / 2 - 0.35).translate(sx * 0.3, 2.1, -1.25), H.dark);   // the exhausts
        sph(0.04, 0.1, 0.2, sx * 0.5, 2.12, 0.12, 0x8d8f98);                             // the intakes
        sph(0.045, 0.045, 0.045, sx * 0.8, 1.75, -4.9, sx < 0 ? 0xd96478 : 0x6fd3a4);    // the navigation lights (red to port)
      }
      sph(0.05, 0.05, 0.05, 0, 1.78, -5.95, 0xf4f2ea);                                  // the tail light
      sph(0.06, 0.045, 0.06, 0, 2.42, -0.75, 0xd96478);                                  // the beacon
      bx(0.02, 0.25, 0.12, 0, 0.55, -0.4, H.dark);                                       // the aerial under the belly
      put(new THREE.CylinderGeometry(0.03, 0.03, 0.6, 6).translate(0, 1.4, -5.75), H.skid);          // the tail's guard
      for (const a of [0.35, 0.35 + Math.PI / 2]) for (const e of [-4.95, 4.95]) put(new THREE.BoxGeometry(0.3, 0.056, 0.31).translate(e, 0, 0).rotateY(a).translate(0, 2.82, -0.1), 0xe8d9a8);
      for (const [a, b, w, top] of [[-1.9, 2.3, 1.1, 2.6], [-7.2, -1.9, 0.35, 3.3]]) {
        const [x, z] = xz(PAD.s - (a + b) / 2, PAD.v);
        solids.push({ x, z, yaw: YP, hx: w, hz: (b - a) / 2, tall: DECK_H + top - world.heightAt(x, z) });
      }
    }
    // the dark felt on the west wing's north end, the paler east wing's; north of the deck the west corner with the
    // steel stair's slot, the terminal under its glass roof, the east block
    // (in felt laid in strips across the wing, each a little another shade, the laps a line darker, and pale worn
    // patches where the feet and the wheels go; not over the Blender paving, which is that roof itself in the very same plane:
    // the two flickered through one another, Martin, 28 Dec 2026)
    if (!LH_BLEND) {
      const a0 = W[0] - 0.6, a1 = W[1], n = 9, d = (-141 - DECK_N) / n;
      for (let i = 0; i < n; i++) box(DECK_N + d * i, DECK_N + d * (i + 1), a0, a1, hw - 0.3, hw, [COL.felt, COL.felt2, COL.felt3, COL.dark][Math.floor(rnd() * 4)]);
      for (let i = 1; i < n; i++) box(DECK_N + d * i - 0.05, DECK_N + d * i + 0.05, a0, a1, hw, hw + 0.012, 0x353434);
      for (let i = 0; i < 7; i++) {
        const l = 1.5 + rnd() * 5, w = 0.8 + rnd() * 2.5, a = DECK_N + rnd() * (-141 - DECK_N - l), b = a0 + rnd() * (a1 - a0 - w);
        box(a, a + l, b, b + w, hw, hw + 0.016 + rnd() * 0.006, [COL.worn, COL.worn2, COL.worn3][Math.floor(rnd() * 3)]);
      }
    }
    const END = DECK_N - 0.2;                                // (inside the low wall that stands across them, not in the plane of its stones)
    const CAP = LH_BLEND ? -170.5 : DECK_N;                  // (the Blender wings reach 2 m further north, at the height of these tops)
    for (const [v0, v1] of [[W[0] - 1.1, PIER.v0 - 0.2], [PIER.v1 + 0.2, -5 + DV]]) { box(PIER.s1, END, v0, v1, 1.2, hw - 0.06, COL.wall); box(PIER.s1 + 0.15, CAP, v0 + 0.15, v1 - 0.15, hw - 0.06, hw, COL.dark); }
    {
      // the stair in the slot: steel steps down to the pier
      const [fx, fz] = xz(PIER.s1 - 1, (PIER.v0 + PIER.v1) / 2), g = world.heightAt(fx, fz), n = 20, d = (PIER.s0 - PIER.s1) / n;
      for (let i = 0; i < n; i++) { const top = g + ((hw - g) * (i + 1)) / n; box(PIER.s1 + d * i, PIER.s1 + d * (i + 1), PIER.v0, PIER.v1, top - 0.3, top - 0.02, i % 2 ? COL.steel : COL.dark); }
    }
    box(-182, -169, -5 + DV, 19.5 + DV, 1.2, 5.6, COL.wall);
    { const n = 7, w = 24.5 / n; for (let i = 0; i < n; i++) box(-181.7, -169.3, -5 + DV + w * i + 0.15, -5 + DV + w * (i + 1) - 0.15, 5.6, 6.3, COL.glass); for (let i = 0; i <= n; i++) box(-181.8, -169.2, -5 + DV + w * i - 0.15, -5 + DV + w * i + 0.15, 5.6, 6.45, COL.rib); }
    box(-177, END, 19.5 + DV, E[1] + (LH_BLEND ? 0.25 : 0.3), 1.2, he - 0.06, COL.wall);
    box(-176.85, CAP, 19.65 + DV, E[1] + 0.15, he - 0.06, he, COL.dark);
    // the row of arches along the west side
    for (let i = 0; i < 14; i++) {
      const s = -164.5 + i * 4.5, v = LH_BLEND ? -19.42 : W[0] - 1.42, g = 2.3;
      box(s - 1.3, s + 1.3, v - 0.06, v + 0.06, g, g + 2.0, COL.arch);
      box(s - 1.0, s + 1.0, v - 0.06, v + 0.06, g + 2.0, g + 2.4, COL.arch);
      box(s - 0.55, s + 0.55, v - 0.06, v + 0.06, g + 2.4, g + 2.65, COL.arch);
    }
    // the low walls along the wings' and the deck's edges
    // (in limestone blocks laid in two courses with their joints showing, each block its own shade, a paler coping
    // over them and a foot darkened by the rain that splashes there)
    const TONES = [COL.stone, 0xaba596, 0xb9b3a3, 0xa8a291, 0xb0ab9b];
    for (const [s0, s1, v0, v1] of EDGES) {
      const long = s1 - s0 >= v1 - v0, L = long ? s1 - s0 : v1 - v0, y0 = DECK_H - 0.4, y1 = DECK_H + 0.83, ym = DECK_H + 0.42;
      box(s0 + 0.02, s1 - 0.02, v0 + 0.02, v1 - 0.02, y0 + 0.02, y1 - 0.02, 0x7e796e, stone);         // the mortar behind the joints
      for (const [ya, yb, off] of [[y0, ym - 0.012, 0], [ym + 0.012, y1, 0.6]]) {
        for (let a = -off; a < L - 0.01;) {
          const b = Math.min(L, a + 1.1 + rnd() * 0.8), c = Math.max(0, a), col = TONES[Math.floor(rnd() * TONES.length)];
          if (long) box(s0 + c, s0 + b - 0.02, v0, v1, ya, yb, col, stone); else box(s0, s1, v0 + c, v0 + b - 0.02, ya, yb, col, stone);
          a = b;
        }
      }
      box(s0 - (long ? 0 : 0.04), s1 + (long ? 0 : 0.04), v0 - (long ? 0.04 : 0), v1 + (long ? 0.04 : 0), y1, DECK_H + 0.95, 0xc6c1b2, stone);   // the coping
      box(s0 - (long ? 0 : 0.008), s1 + (long ? 0 : 0.008), v0 - (long ? 0.008 : 0), v1 + (long ? 0.008 : 0), DECK_H - 0.02, DECK_H + 0.1, 0x8f8a7d, stone);   // the foot
      for (let a = s0; a < s1 - 0.01; a += 28) {
        const b = Math.min(s1, a + 28), [x, z] = xz((a + b) / 2, (v0 + v1) / 2);
        solids.push({ x, z, yaw: YP, hx: (v1 - v0) / 2, hz: (b - a) / 2, tall: DECK_H + 0.95 - world.heightAt(x, z) });
      }
    }
    yield 'frame';

    flush();
    flush(stone, 'stone');
    flush(heli, 'metal');
    for (const g of geos) g.dispose();
    yield 'frame';
    for (let i = 0; i < solids.length; i += 4) { world.addSolids(solids.slice(i, i + 4)); yield; }
    yield 'frame';

    // ---- the painted walls round the roof blocks: one strip of pieces, shown in parts
    const k = paintScale(), PPM = 45, AW = 2048, AH = 128, cv = document.createElement('canvas');
    cv.width = Math.round(AW * k); cv.height = Math.round(AH * k);
    const g = cv.getContext('2d');
    g.scale(k, k);
    yield* paintPieces(g, AW, AH, rnd);
    yield 'frame';
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; tex.wrapS = THREE.RepeatWrapping;
    const Q = wallQuads(AW, AH, PPM), LEN = AW / PPM, R = { x: 0, y: 0, w: LEN, h: AH / PPM };
    // a wall from (s0, v0) to (s1, v1) seen from the side `out` points to, y0..y1, starting m along the strip
    const band = (a, b, mid, y0, y1, m0) => { const A = xz(a[0], a[1]), B = xz(b[0], b[1]), l = Math.hypot(B[0] - A[0], B[1] - A[1]); Q.wall(A, B, xz(mid[0], mid[1]), y0, y1, R, 0.05, m0, m0 + l); };
    if (!LH_BLEND) {
      band([38.5, -47], [38.5, -13.6], [0, -30], 16.15, 18.95, 0);          // the west hall: south, north, west
      band([-35.25, -47], [-35.25, -13.6], [0, -30], 16.05, 18.8, 27);
      band([-35.25, -47], [38.5, -47], [0, -30], 16.05, 18.85, 9);
      band([37.75, 30.8], [37.75, 64.25], [0, 48], 16.15, 18.95, 14);       // the east hall: south, north, east
      band([-35.5, 30.8], [-35.5, 64.25], [0, 48], 15.85, 18.8, 38);
      band([-35.5, 64.25], [37.75, 64.25], [0, 48], 16.05, 18.85, 22);
      band([31.75, -3.4], [31.75, 20.4], [20, 8], 18.85, 21.65, 33);        // the high block: south and north
      band([7.25, -3.4], [7.25, 20.4], [20, 8], 18.95, 21.75, 3);
      band([37.75, -3.4], [37.75, 20.4], [20, 8], 15.65, 18.45, 19);        // the middle roof's south wall
    } else {
      // (the same walls where the laser model has them, and the ones a storey down that the slanted photos show painted too)
      const W0 = [0, -30], E0 = [0, 48], M0 = [20, 8];
      for (const [a, b, mid, y0, y1, m0] of [[[38, -47], [38, -13.6], W0, 16.05, 18.7, 0], [[-35.1, -47], [-35.1, -13.6], W0, 16.05, 18.7, 27], [[-35.1, -47], [38, -47], W0, 16.05, 18.75, 9],
        [[37.9, 30.8], [37.9, 64], E0, 16.05, 18.7, 14], [[-35.1, 30.8], [-35.1, 64], E0, 16.05, 18.7, 38], [[-35.1, 64], [37.9, 64], E0, 16.05, 18.75, 22],
        [[31.8, -4.4], [31.8, 21.3], M0, 18.9, 21.65, 33], [[7.1, -4.4], [7.1, 21.3], M0, 18.95, 21.75, 3], [[37.9, -3.5], [37.9, 20.3], M0, 15.65, 18.45, 19],
        [[-41, -53], [43.7, -53], W0, 13.5, 15.9, 31], [[-27.4, -61.8], [-1.2, -61.8], W0, 10.7, 13.4, 5], [[4.2, -61.8], [48, -61.8], W0, 10.7, 13.4, 40], [[6, 78.8], [30, 78.8], E0, 10.6, 13.3, 17]]) band(a, b, mid, y0, y1, m0);
    }
    const wm = Q.mesh(new THREE.MeshLambertMaterial({ map: tex }));
    wm.updateMatrix(); group.add(wm);
    jobs.upload(tex);
  }

  let built = false;
  const MID = [-5265, 1880];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 500) return;
      if (!world.ready(...MID) || !world.ready(-5250, 2080) || !world.ready(-5270, 1680) || !world.ready(-5265, 1735)) return;
      built = true;
      jobs.add(build, 'linnahall top');
    },
  };
}

// The strip of pieces (W x H px, 45 px to the metre: 45 m of wall, 2.8 m high): a pale concrete wall with its stains, and over it the pieces: fat
// letters in two colours with an outline, drips, tags and plain rolled-over patches. No real names.
function* paintPieces(g, W, H, rnd) {
  g.fillStyle = '#a7a39a'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '70,66,58' : '200,196,186'},${0.04 + rnd() * 0.07})`; g.fillRect(rnd() * W, 0, 6 + rnd() * 40, H); }
  g.fillStyle = 'rgba(40,38,34,0.25)'; g.fillRect(0, 0, W, 5);
  const HUES = ['#2d6fd0', '#e0428a', '#3aa655', '#f0c020', '#e8541e', '#8a3fc0', '#19b5b0', '#d8d8d8', '#c22a2a', '#111111'];
  const pick = () => HUES[Math.floor(rnd() * HUES.length)];
  // made-up words only
  const WORDS = ['ZORK', 'MEKA', 'VURT', 'ONSE', 'KAZE', 'TRUM', 'SOKA', 'NUXE', 'PERK', 'AZUR', 'MOTA', 'RUNE', 'EKSO', 'VANT', 'OKSA', 'TEMPO', 'ZENA', 'KURM', 'UNKS', 'RAVEL', 'OTSE', 'MUNK'];
  const TAGS = ['ZK', 'MRX', 'VX', 'ONE', 'KAZ', 'TRM', 'NX', 'AZ1', 'OK5', 'RNE'];
  let x = 10, next = 420;
  yield 'frame';
  while (x < W - 60) {
    if (x > next) { next += 420; yield 'frame'; }                            // (a fifth of the strip to a frame)
    const kind = rnd();
    if (kind < 0.16) {                                                       // a rolled-over patch
      const w = 50 + rnd() * 110; g.fillStyle = rnd() < 0.5 ? '#b9b5ab' : '#8f8c85'; g.fillRect(x, 18 + rnd() * 20, w, 70 + rnd() * 30); x += w + 8;
      continue;
    }
    if (kind < 0.34) {                                                       // a few quick tags
      const n = 2 + Math.floor(rnd() * 3);
      for (let i = 0; i < n; i++) {
        g.save(); g.translate(x + rnd() * 50, 45 + rnd() * 60); g.rotate((rnd() - 0.5) * 0.5);
        g.font = `italic 700 ${16 + rnd() * 14}px "Comic Sans MS", "Trebuchet MS", sans-serif`; g.fillStyle = rnd() < 0.6 ? '#141414' : pick();
        g.fillText(TAGS[Math.floor(rnd() * TAGS.length)], 0, 0); g.restore();
      }
      x += 70 + rnd() * 30;
      continue;
    }
    // a piece: a cloud behind, fat letters in a fill with a second colour below, an outline, a shine
    const size = 50 + rnd() * 30, a = pick(); let b = pick(), c = pick();
    if (b === a) b = '#f4f4f0';
    if (c === a || c === b) c = '#111111';
    g.font = `900 ${size}px "Arial Black", Impact, "Helvetica Neue", Arial, sans-serif`; g.textBaseline = 'alphabetic';
    const t = WORDS[Math.floor(rnd() * WORDS.length)];
    const w = g.measureText(t).width * 0.8, y = 96 + rnd() * 18;
    g.fillStyle = c; g.globalAlpha = 0.85;
    for (let i = 0; i < 7; i++) { g.beginPath(); g.ellipse(x + (w * (i + 0.5)) / 7, y - size * 0.4 + (rnd() - 0.5) * 16, w / 9 + 8, size * 0.52, 0, 0, 7); g.fill(); }
    g.globalAlpha = 1;
    g.save(); g.translate(x, y); g.transform(0.8, 0, -0.12, 1, 0, 0);
    g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = '#0c0c0c'; g.strokeText(t, 0, 0);
    const gr = g.createLinearGradient(0, -size, 0, 0); gr.addColorStop(0, b); gr.addColorStop(0.55, a); gr.addColorStop(1, a);
    g.fillStyle = gr; g.fillText(t, 0, 0);
    g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.75)'; g.strokeText(t, -2, -3);
    g.restore();
    for (let i = 0; i < 3; i++) { g.fillStyle = a; g.fillRect(x + rnd() * w, y, 2.5, 6 + rnd() * 16); }
    x += w + 14 + rnd() * 24;
  }
  yield 'frame';
  // years of weather over all of it
  g.fillStyle = 'rgba(167,163,154,0.2)'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(60,58,52,${0.05 + rnd() * 0.08})`; g.fillRect(rnd() * W, 0, 2 + rnd() * 5, 20 + rnd() * (H - 20)); }
}
