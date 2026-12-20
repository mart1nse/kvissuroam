// The Audru rallycross track (Pärnu, ?audru=1; Martin 7 Dec 2026: "lets build the rallycross track ... pink is asphalt
// and blue is gravel ... make a smoothe transition like around 10m from tarmac to gravel and back later. also make sure
// that the road is gravel between the blue and yellow lines ... tires will need to be bumpable into"). The course is
// src/race/audrurx.json (tools/race/audru-rx.py: his painted borders), its lap src/race/rxlap.js + rxrules.js.
//  - the gravel: the ground's own loose gravel (src/world/terrain.js, the road texture's blue: world.vectors.overPaint)
//    between his blue and yellow lines; over BLEND metres at each end it comes onto the tarmac in patches, fewer and
//    smaller towards the tarmac. Under the car the same (world.gravelAt, eased over the same metres, over tarmac too:
//    world.gravelOverPaved, src/cars/physics.js gravelEdge), so its grip, sound and dust are gravel's. Its edges fade
//    out onto the grass, and on the hairpin the photo's bare light rim between the course's edge and the map's tarmac
//    is gravel too, fading out both ways (Martin 22:59: "gravel sort of fading around the edges").
//  - the tyre walls (Martin 22:34: "Triple stack the tire walls, use a bit bigger, lorry tyres. Add a bit of landmass
//    with a bit of grass ontop to support the tire wall from the other side. Also currently they are like a brick wall
//    and you can ride the wall and it carries you. As it is rubber it should give some resistance and also deform on
//    impact"): where his oblique photos show them, stacks of three lorry tyres that give (src/cars/tyrewall.js, the
//    Pirita lap's walls: shoved back, squeezed against what holds them, their top tyres thrown by a hard hit; no edge
//    to ride on), an earth bank behind each (ground heights for the wheels, drawn by the ground tiles in their own
//    look, world.addBump top; a hard stop inside it), the island's held by the island's barrier. The garage stands
//    them up again. Known to the physics from the start, drawn when the car comes near.
//    A free-standing row of 8 on the grass wedge where the light concrete link meets the circuit (Martin 8 Dec 17:20, "add
//    tyre wall to the light blue area. 3 high and 8 long or so"; `free`: no bank, no stop behind it).
//  - a big tractor tyre lying at the hairpin island's tip (Martin 22:59: "bouncy and will move on very hard impact
//    just a bit"; 9 Dec: 3 m across, sunk 12 cm, a LINNARING feather flag in it).
//  - the finish line: a white line across the course at point RX.finish (his red line after the hairpin, 7 Dec 23:41).
//  - (the black gantry over the start corridor's line, 8 Dec 2026, was taken away again 9 Dec: "for now remove": see build())
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { givingWall, looseTyres, tickWalls, mendWalls } from '../tln/tyredraw.js';
import { lorryStack, tractorTyre, tyreMaterial, BLACK, WHITE, RED, LORRY_R, LORRY_T, TRACTOR_R, TRACTOR_T } from '../tln/tyrewear.js';
import RX from '../../race/audrurx.json';
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, gantryLift } from './audruads.js';
import { FIN_OUT_L, BEND, where } from '../../race/rxrules.js';
import { createRxLine } from './rxline.js';
import { createRxHalo } from './rxhalo.js';
import { createRidges, ridgeSpots } from '../../race/rxridges.js';
import { createNets } from './rxnets.js';
import { createFeatherFlag, flagFontReady } from './rxflag.js';
import { rxTrees } from './rxtrees.js';
import RUTS from '../../race/rxruts.json';
import THROW from '../../race/rxthrow.json';

const P = RX.pts, N = P.length, [G0, G1] = RX.gravel, BLEND = RX.blend;
const CENTRE = [210, 20], NEAR = 650;
// a stack of three lorry tyres, each about 65 kg and filled with earth as such walls are: heavy, so a slow knock only
// shoves it into the bank and squeezes it, and its top tyre flies off only in a hard hit (over 9 m/s given to it, or a
// car still going 12 m/s into it squeezed); pressed against the bank it hardly slides along it
// (rock: a car that only goes a little into a wall has its side thrown up half as much, a hard hit as before: Martin 9 Dec
// 2026 17:25, "make the initial car jump of one side less dramatic if a bit more into the tire wall as the lower tires are
// now more out and should not impact that much")
const LORRY = { r: LORRY_R, h: LORRY_T, tyres: 3, mass: 420, bounce: 0.1, slide: 9, most: 1, fly: 9, pop: 12, side: 0.3, rock: 0.5 };
// the tractor tyre: a car bounces off it, and only a hit over 9 m/s into it shoves it, a tenth of the rest. Sunk 12 cm into
// the grass (Martin 9 Dec 2026: "a bit sunken, like abut by 10cm"), so that much less of it stands up
const TRACTOR_SINK = 0.12;
const TRACTOR = { r: TRACTOR_R, h: TRACTOR_T - TRACTOR_SINK, tyres: 1, mass: 1400, bounce: 0.45, slide: 5, most: 0.8, hold: 9, give: 0.1 };
// the bank's cross-section, from the back of the stacks: its steep earth face, the top, the slope down at the back
const FACE = 0.3, TOP = 0.65, SLOPE = 2.1, CREST = 0.8, BANK_W = FACE + TOP + SLOPE, BANK_END = 1.4;
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// how much gravel at metre s along the course: 1 on his gravel, easing to 0 over BLEND metres centred on each end
export const gravelShare = (s) => smooth((s - (G0 - BLEND / 2)) / BLEND) * smooth(((G1 + BLEND / 2) - s) / BLEND);

// The ground's paint (at load, before the map's road textures are painted): one shape for the whole gravel, and the
// two blends. The ground's shader (src/world/terrain.js) lays gravel by the cover's blue and tarmac by its red, each
// through a smoothstep: across a blend, strips half a metre long turn the one into the other by the same ease as under
// the wheels (gravelShare). At the hairpin the tarmac is the map's own painted road (red), so the strips take its red
// away as they add the gravel; the link road after the gravel is the photo's own tarmac (no red), so they only add
// the blue. Over them patches of gravel, as thrown out onto the tarmac by the cars, more and bigger towards the gravel.
const ease = (y) => 0.5 - Math.sin(Math.asin(1 - 2 * Math.min(1, Math.max(0, y))) / 3);     // (smoothstep's inverse)
// the gravel the wheels throw over each border at a course point (0..1) and the free grass out from it (m): tools/race/rx-throw.py
export const throwAt = (side, i) => (+THROW[side][i] || 0) / 9;
export const roomAt = (side, i) => Math.max(0, (THROW['room' + side].charCodeAt(i) || 97) - 97) / 2;
let pseed = 977;
// the gravel patches out on the grass beside the borders (rxVectors lays them, rxWorld's gravelAt reads them): { x, z, r, g }
export const EDGE_PATCHES = [];
// how much a course point's side is a bend's inside (rxrules.js BEND), eased over 5 points either way: 0..1
// The gravel's edge onto the grass: a ramp of the cover's blue 0.68 to 0.32 in bands, from inside the border out past
// it, which the ground's shader shows as a fade a third the ramp's length (it eases gravel in over the blues 0.44-0.56;
// a short ramp between all gravel and grass is over inside one texel, 0.625 m, and reads as a hard wavy line). Along a
// plain edge EDGE_RAMP, on a bend's inside IN_RAMP; between them by inK (eased over 25 m along). The grip eases out over
// what shows: gravelAt, from all gravel at EDGE_GRIP[0] (IN_GRIP[0] inside) to none at [1] m out.
const EDGE_RAMP = [-0.5, 1.4], IN_RAMP = [-1.2, 1.8], RAMP_BANDS = 12;
const EDGE_GRIP = [0.1, 0.7], IN_GRIP = [-0.2, 0.8];
export const insideAt = (side, i) => { const sd = side === 'L' ? 1 : -1; let n = 0; for (let j = -5; j <= 5; j++) n += BEND[Math.max(0, Math.min(N - 1, i + j))] === sd ? 1 : 0; return n / 11; };
// (a bend's inside for the edge's look and grip: insideAt's step to 1 eased, then over 12 points either way: 0..1)
export const INK = (() => {
  const o = {};
  for (const side of ['L', 'R']) {
    const st = Float32Array.from({ length: N }, (_, i) => smooth((insideAt(side, i) - 0.3) / 0.5)), a = new Float32Array(N);
    for (let i = 0; i < N; i++) { let t = 0; for (let j = -12; j <= 12; j++) t += st[Math.max(0, Math.min(N - 1, i + j))]; a[i] = t / 25; }
    o[side] = a;
  }
  return o;
})();
// (the course point where the link road is wholly on the circuit's tarmac: its middle 5 m inside the circuit's edge)
const LINK_TO = 610;
const prnd = () => ((pseed = (Math.imul(pseed, 1103515245) + 12345) >>> 0) / 4294967296);
export function rxVectors(vectors) {
  pseed = 977;
  EDGE_PATCHES.length = 0;
  const over = (vectors.overPaint ||= []);
  const a = Math.ceil(G0 + BLEND / 2), b = Math.floor(G1 - BLEND / 2);
  const ring = [];
  for (let i = a; i <= b; i++) ring.push(RX.L[i]);
  for (let i = b; i >= a; i--) ring.push(RX.R[i]);
  over.push({ cover: '#00f', outer: ring, rx: 1 });
  const side = (B, s) => { const i = Math.max(0, Math.min(N - 2, Math.floor(s))); return lerp(B[i], B[i + 1], s - i); };
  // damp and dry stretches (Martin 8 Dec 2026: "make the initial current base down more uneven in some places. like slow
  // merges over longer stretches, where it might be a bit more dry, soem places more wet"): the ground's tone (its red, which
  // on gravel says how much of it is bare earth, src/world/terrain.js `dirt`) laid in cells 2 m along by a sixth of the
  // width, from a slow field: tens of metres along, a few across; none near the blends, so the tarmac keeps its tone
  {
    const tone = (vectors.toneOver ||= []);
    const wave = (s, d) => {
      const v = 0.55 * Math.sin(s / 41 + 1.3) + 0.35 * Math.sin(s / 17.3 + d / 5.1 + 4.1) + 0.25 * Math.sin(s / 7.9 - d / 3.3 + 2.2) + 0.2 * Math.sin(s / 113 + 0.4);
      return Math.max(0, Math.min(0.65, (v - 0.1) * 0.55)) * smooth((s - a) / 8) * smooth((b - s) / 8);
    };
    const COLS = 6;
    for (let s0 = a; s0 < b; s0 += 2) {
      const s1 = Math.min(b, s0 + 2), sm = (s0 + s1) / 2;
      const l0 = side(RX.L, s0), l1 = side(RX.L, s1), r0 = side(RX.R, s0), r1 = side(RX.R, s1);
      for (let c = 0; c < COLS; c++) {
        const wet = wave(sm, (c + 0.5) / COLS * 10 - 5);
        if (wet < 0.02) continue;
        const ta = c / COLS, tb = (c + 1) / COLS;
        tone.push({ tone: `rgb(${Math.round(31 - wet * 16)},136,0)`, outer: [lerp(l0, r0, ta), lerp(l1, r1, ta), lerp(l1, r1, tb), lerp(l0, r0, tb)] });
      }
    }
  }
  for (const [s0, dir, road] of [[G0 - BLEND / 2, 1, true], [G1 + BLEND / 2, -1, false]]) {
    for (let u = 0; u < BLEND; u += 0.5) {
      const sa = s0 + dir * u, sb = s0 + dir * (u + 0.5), share = gravelShare((sa + sb) / 2);
      const cover = road ? `rgb(${Math.round(255 * (0.4 + 0.2 * ease(1 - share)))},0,255)` : `rgb(0,0,${Math.round(255 * (0.44 + 0.12 * ease(share)))})`;
      over.push({ cover, outer: [side(RX.L, sa), side(RX.L, sb), side(RX.R, sb), side(RX.R, sa)], rx: 1 });
    }
  }
  let seed = 41;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (const [s0, dir] of [[G0 - BLEND / 2, 1], [G1 + BLEND / 2, -1]]) {
    for (let k = 0; k < 200; k++) {
      const u = rnd() * BLEND, s = s0 + dir * u, share = gravelShare(s);
      if (rnd() > share * 1.15) continue;
      const l = side(RX.L, s), r = side(RX.R, s), w = rnd();
      const [cx, cz] = lerp(r, l, 0.04 + w * 0.92);
      const rad = 0.3 + share * 0.7 + rnd() * 0.35, sides = 7, rot = rnd() * 6.28, blob = [];
      for (let j = 0; j < sides; j++) { const t = rot + (j / sides) * Math.PI * 2, rr = rad * (0.7 + rnd() * 0.5); blob.push([cx + Math.cos(t) * rr, cz + Math.sin(t) * rr]); }
      over.push({ cover: '#00f', outer: blob, rx: 1 });
    }
  }
  // The gravel's edges fade out onto the grass, and on the hairpin the photo's bare light rim inside the course's edges
  // (where the map's tarmac stops short of them, RX.rim) is gravel that fades out onto the tarmac too: bands along each
  // edge, a step less gravel each (the ground's shader eases gravel in from cover blue 0.44 to 0.56), the outer edge
  // wavering. On the blend the tarmac is the strips' red: there the bands fade the red back in instead.
  const out = (B, i, d) => { const e = B[i], p = P[i], l = Math.hypot(e[0] - p[0], e[1] - p[1]) || 1; return [e[0] + ((e[0] - p[0]) / l) * d, e[1] + ((e[1] - p[1]) / l) * d]; };
  const band = (B, i0, i1, da, db, cover) => {
    const ring = [];
    for (let i = i0; i <= i1; i++) ring.push(out(B, i, da(i)));
    for (let i = i1; i >= i0; i--) ring.push(out(B, i, db(i)));
    over.push({ cover, outer: ring, rx: 1 });
  };
  const K = 5, blue = (t) => `rgb(0,0,${Math.round(255 * (0.555 - 0.11 * t))})`;
  const wob = (i, k) => 0.5 + 0.5 * Math.sin(i * 0.31 + k * 2.3) * Math.cos(i * 0.117 + k * 0.7);
  const R0 = RX.rim.i0, rimAt = (side, i) => RX.rim[side][Math.max(0, Math.min(RX.rim[side].length - 1, i - R0))];
  const road = (side, i) => RX.rim.road[side][Math.max(0, Math.min(RX.rim.road[side].length - 1, i - R0))] || 0;
  const e0 = Math.ceil(G0 - BLEND / 2), e1 = Math.floor(G1 + BLEND / 2);
  // (the runs of points from a to b where ok(i))
  const runs = (a, b, ok) => { const r = []; let s0 = -1; for (let i = a; i <= b + 1; i++) { if (i <= b && ok(i)) { if (s0 < 0) s0 = i; } else if (s0 >= 0) { if (i - 1 > s0) r.push([s0, i - 1]); s0 = -1; } } return r; };
  for (const side of ['L', 'R']) {
    const B = RX[side], k = side === 'L' ? 0 : 1;
    // (the hairpin: from where its edges leave the diagonal road, round to the gravel)
    const h0 = side === 'L' ? 55 : 63;
    // outwards onto the grass, from the hairpin to the gravel's far blend (thinning out with the gravel there), never
    // out over a road's tarmac. (Martin 9 Dec 2026: "a smoother edge transition from gravel to grass from visual
    // perspective, somethibg logical. afew stones or gravel thrown out at the outer edges of the ideal line"): a short
    // soft edge, then the stone scattered out over the grass in patches, close together by the border and fewer and
    // smaller further out (a band of half gravel reads as a dark muddy strip, not as stone lying in the grass), more
    // where the racing line runs out to the border and the wheels throw the gravel over it (throwAt,
    // tools/race/rx-throw.py). (And the same morning: "possible to redcue the width of the transition. make the inside
    // corners a bit more clear cut to understand where the grip ends, and model the grip also according to the
    // patches"): 0.9-1.5 m of it, up to 1.6 m more where the line runs wide; on a bend's inside (rxrules.js BEND) hardly
    // any, its edge short; each patch is gravel under the wheels too (EDGE_PATCHES, rxWorld's gravelAt).
    const share = (i) => (i > G1 - BLEND / 2 ? gravelShare(i) : 1);
    const wOut = (i) => Math.max(0, Math.min(roomAt(side, i) - 0.6, 0.9 + 0.6 * wob(i, k) + 1.6 * throwAt(side, i))) * share(i) * (1 - 0.9 * INK[side][i]);
    const outRuns = runs(h0, e1, (i) => !(road(side, i) & 2));
    // (Martin 9 Dec 2026 09:04, on a bend's inside: "you can add a bit back but make thema smooth fade transition, about
    // for 0,5m perhaps?", and 09:30: "perhaps make the smooth transitions wider drom one element to the other"): the
    // edge a long even ramp (EDGE_RAMP, IN_RAMP above), about 0.6 m of fade along a plain edge and 1 m on a bend's
    // inside, the one easing into the other over 25 m; still no patches on an inside
    const inK = (i) => INK[side][i];
    const lo = (i) => (EDGE_RAMP[0] + (IN_RAMP[0] - EDGE_RAMP[0]) * inK(i)) * share(i);
    const hi = (i) => (EDGE_RAMP[1] + 0.3 * (wob(i, k + 4) - 0.5) + (IN_RAMP[1] - EDGE_RAMP[1]) * inK(i)) * share(i);
    for (const [a, b] of outRuns) {
      for (let q = 0; q < RAMP_BANDS; q++) {
        const at = (u) => (i) => lo(i) + (hi(i) - lo(i)) * u;
        band(B, a, b, at(q / RAMP_BANDS), at((q + 1) / RAMP_BANDS), `rgb(0,0,${Math.round(255 * (0.68 - 0.36 * (q + 0.5) / RAMP_BANDS))})`);
      }
    }
    for (const [a, b] of outRuns) {
      for (let i = a; i <= b; i++) {
        const t = throwAt(side, i), w = wOut(i);
        if (w < 0.3 || INK[side][i] > 0.6) continue;
        // (patches along this metre: as many as cover about half the grass by the border, fewer out to w)
        for (let n = Math.round((1.8 + 2.4 * t) * w * (0.75 + 0.5 * prnd())); n > 0; n--) {
          const f = Math.pow(prnd(), 1.8), d = 0.25 + f * w, rad = (0.6 - 0.3 * f) * (0.6 + 0.8 * prnd());
          if (d + rad > roomAt(side, i) - 0.4) continue;
          const [ox, oz] = out(B, i, d), j1 = Math.min(N - 1, i + 1), sl = prnd() - 0.5, cx = ox + (P[j1][0] - P[i][0]) * sl, cz = oz + (P[j1][1] - P[i][1]) * sl, sides = 9, rot = prnd() * 6.28, blob = [];
          for (let j = 0; j < sides; j++) { const u = rot + (j / sides) * Math.PI * 2, rr = rad * (0.75 + prnd() * 0.4); blob.push([cx + Math.cos(u) * rr, cz + Math.sin(u) * rr]); }
          const g = 0.53 + 0.04 * prnd();
          over.push({ cover: `rgb(0,0,${Math.round(255 * g)})`, outer: blob, rx: 1 });
          // (under the wheels: the gravel's share the ground's shader shows there, smoothstep(0.44, 0.56, blue))
          EDGE_PATCHES.push({ x: cx, z: cz, r: rad * 0.95, g: smooth((g - 0.44) / 0.12) });
        }
      }
    }
    // inwards over the rim: all gravel to a little past it, then fading onto the tarmac: the bare ground's (blue
    // easing out), a road's or the blend strips' (their red easing back in)
    const full = (i) => -(rimAt(side, i) + 0.25), wIn = (i) => 0.9 + 0.6 * wob(i, k + 2);
    band(B, h0, e0 + 10, () => 0, full, '#00f');
    const redAt = (i) => (road(side, i) & 1 ? 1 : i >= e0 ? 0.4 + 0.2 * ease(1 - gravelShare(i + 0.5)) : 0);
    for (let q = 0; q < K; q++) {
      const t = (q + 0.5) / K, da = (i) => full(i) - (wIn(i) * q) / K, db = (i) => full(i) - (wIn(i) * (q + 1)) / K;
      for (const [a, b] of runs(h0, e0 - 1, (i) => !redAt(i))) band(B, a, b, da, db, blue(t));
      for (let i = h0; i < e0 + 10; i++) if (redAt(i)) band(B, i, i + 1, da, db, `rgb(${Math.round(255 * redAt(i) * t)},0,255)`);
    }
  }
  // The link road from the gravel back to the circuit is the photo's own light tarmac, grass to the map, so the field's
  // and the wood floor's litter lay over it (Martin, 20 Dec 2026, his picture of the exit: "gravel rallycross exit to
  // track shoudl not get the litter on the racing road"). A red under the road's own (0.3) from the gravel's last blend
  // to past the circuit's edge, half a metre wider than the course, says to the ground's program that it is a course's
  // road: the photo stays, the litter goes. Laid by 'lighten', so the gravel's blue and the circuit's tarmac keep theirs.
  {
    const a = Math.floor(G1 - BLEND / 2), b = Math.min(N - 1, LINK_TO), ring = [];
    for (let i = a; i <= b; i++) ring.push(out(RX.L, i, 0.5));
    for (let i = b; i >= a; i--) ring.push(out(RX.R, i, 0.5));
    over.push({ cover: 'rgb(77,0,0)', op: 'lighten', outer: ring, rx: 1 });
  }
}

// What the car meets, at load: the gravel under its wheels, the tarmac of the course where the map has grass (the link
// road after the gravel, light old asphalt on the photo that the map's own roads leave out) and the tyre stacks
export function rxWorld(world) {
  // the few more trees and shrubs round the pond (./rxtrees.js)
  rxTrees(world);
  // the middle points near each place, by 4 m squares
  const CELL = 4, grid = new Map(), key = (c, r) => c * 100003 + r;
  const WL = new Float32Array(N), WR = new Float32Array(N), NX = new Float32Array(N), NZ = new Float32Array(N);
  let reach = 0;
  for (let i = 0; i < N; i++) {
    const p = P[(i + N - 1) % N], q = P[(i + 1) % N], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
    NX[i] = (q[1] - p[1]) / l; NZ[i] = -(q[0] - p[0]) / l;
    WL[i] = Math.hypot(RX.L[i][0] - P[i][0], RX.L[i][1] - P[i][1]); WR[i] = Math.hypot(RX.R[i][0] - P[i][0], RX.R[i][1] - P[i][1]);
    reach = Math.max(reach, WL[i], WR[i]);
  }
  const R = Math.ceil((reach + 2) / CELL);
  for (let i = 0; i < N; i++) {
    const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
    for (let dc = -R; dc <= R; dc++) for (let dr = -R; dr <= R; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
  }
  // the nearest middle point (its index), how far past the nearer border (m, <= 0 inside) and how far along from it
  const near = { i: -1, out: 0, along: 0, side: 'L' };
  const find = (x, z) => {
    near.i = -1;
    const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
    if (!a) return near;
    let best = Infinity, bi = -1;
    for (const i of a) { const dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
    const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
    near.i = bi; near.out = off >= 0 ? off - WL[bi] : -off - WR[bi]; near.side = off >= 0 ? 'L' : 'R';
    const nb = bi + 1 < N ? bi + 1 : bi;
    near.along = Math.max(-0.5, Math.min(0.5, (x - P[bi][0]) * (P[nb][0] - P[bi][0]) + (z - P[bi][1]) * (P[nb][1] - P[bi][1])));
    return near;
  };
  const lo = G0 - BLEND, hi = G1 + BLEND;
  const EDGE = 0.35;              // m either side of a border over which the gravel eases into what is beside it
  world.gravelOverPaved = true;
  // (the patches thrown out onto the grass: gravel under the wheels as much as they show, full to 60 % of a patch's
  // reach and none past it; by 2 m squares)
  const PC = 2, pgrid = new Map();
  for (const q of EDGE_PATCHES) {
    for (let c = Math.floor((q.x - q.r) / PC); c <= Math.floor((q.x + q.r) / PC); c++) {
      for (let r = Math.floor((q.z - q.r) / PC); r <= Math.floor((q.z + q.r) / PC); r++) { const k = key(c, r); let a = pgrid.get(k); if (!a) pgrid.set(k, (a = [])); a.push(q); }
    }
  }
  const patchAt = (x, z) => {
    const a = pgrid.get(key(Math.floor(x / PC), Math.floor(z / PC)));
    if (!a) return 0;
    let g = 0;
    for (const q of a) { const d = Math.hypot(x - q.x, z - q.z); if (d < q.r) g = Math.max(g, q.g * smooth((q.r - d) / (0.4 * q.r))); }
    return g;
  };
  world.gravelAt = (x, z) => {
    const w = find(x, z);
    if (w.i < lo || w.i > hi) return 0;
    if (w.out > IN_GRIP[1]) return pgrid.size ? patchAt(x, z) : 0;
    // (all gravel to EDGE_GRIP[0] m out, none past [1]; on a bend's inside IN_GRIP, eased between by INK as it looks)
    // (beside a road's tarmac nothing is painted past the border: the gravel's grip stops at it, as before)
    const rd = RX.rim.road[w.side][Math.max(0, Math.min(RX.rim.road[w.side].length - 1, w.i - RX.rim.i0))] & 2;
    if (rd) { const e = w.out > EDGE ? 0 : gravelShare(w.i + w.along) * smooth((EDGE - w.out) / (2 * EDGE)); return w.out > -EDGE && pgrid.size ? Math.max(e, patchAt(x, z)) : e; }
    const n = w.out > -EDGE ? INK[w.side][w.i] : 0, g0 = EDGE_GRIP[0] + (IN_GRIP[0] - EDGE_GRIP[0]) * n, g1 = EDGE_GRIP[1] + (IN_GRIP[1] - EDGE_GRIP[1]) * n;
    const edge = gravelShare(w.i + w.along) * smooth((g1 - w.out) / (g1 - g0));
    return w.out > -EDGE && pgrid.size ? Math.max(edge, patchAt(x, z)) : edge;
  };
  // (grass in the map's surface classes inside the course's borders off the gravel: tarmac)
  const surfaceAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = surfaceAt.call(this, x, z, y);
    if (s !== 0) return s;
    const w = find(x, z);
    return w.i >= 0 && w.out < 0 && (w.i < lo || w.i > hi) ? 1 : s;
  };
  // the tyre walls: their stacks to the physics, the hard stop inside each bank, the banks' ground
  for (const w of RX.walls) {
    // (at the apexes of the black and white walls a car's nose may come over the bottom tyre's edge, under the upper
    // tyres set back there: Martin 9 Dec 2026, "allow more cutting with the bumper and front of the car"; up to 6 cm)
    // (and short of the upper tyres a car only rubs the bottom one, a cushion: `foot`, from where the outline is met in to
    // the nearer of the 2nd and 3rd tyres' fronts as drawn, Martin 9 Dec 2026 21:42: "make it even less impactful when
    // hittin the bottom layer tires")
    const bw = !rwWall(w), j = RX.walls.indexOf(w), up = uppers(w, j);
    const stacks = w.pts.map(([x0, z0], k) => {
      const o = pull(w, k), x = x0 - w.back[k][0] * o, z = z0 - w.back[k][1] * o, ins = bw ? APEX_IN * apexAt(x, z) : 0;
      const back = topGone(w, k) ? up[2 * k] : Math.min(up[2 * k], up[2 * k + 1]);
      return { x, z, bx: w.back[k][0], bz: w.back[k][1], room: roomOf(w, k) + o, ins, foot: Math.max(0, back + o - ins), top: !topGone(w, k) };
    });
    walls.push({ w, j, g: givingWall(world, stacks, `rallycross ${w.name}`, LORRY) });
  }
  walls.push({ tractor: true, g: givingWall(world, [{ x: RX.tractor[0], z: RX.tractor[1], bx: 1, bz: 0, room: 9 }], 'rallycross tractor tyre', TRACTOR) });
  // (the hard stop behind each wall, added once the ground there is in: its top is the ground's height at the stacks + STOP_UP)
  pendingStops = backs();
  readyStops = () => {
    if (!pendingStops.length) return;
    const left = [], add = [];
    for (const b of pendingStops) {
      if (!world.ready(b.x, b.z) || !world.ready(b.gx, b.gz)) { left.push(b); continue; }
      add.push({ ...b, top: world.heightAt(b.gx, b.gz) - world.kerbAt(b.gx, b.gz) + STOP_UP, give: oneWay });
    }
    if (add.length) world.addLedges(add);
    pendingStops = left;
  };
  readyStops();
  for (const w of RX.walls) if (w.bank) bank(world, w);
  for (const r of RUTS.runs) ruts(world, r, find);
}

// (a wall's stacks black and white in turn, Martin 9 Dec 2026: "lets make them black/white, every other column"; the fork
// nose's red and white, Martin 8 Dec 2026 "add a red and white tire wall here")
const OLD_WHITE = new THREE.Color(0.74, 0.72, 0.68);      // (a white gone grey with a season's dust: a clean white glares in the evening light)
// (and the first and the last of the course's walls red and white too, Martin 9 Dec 2026 11:08: "make the first and the
// last rallycross tyre barrier white red instead of white black": the hairpin island's, where the gravel begins, and the
// spur wedge's, where it ends)
const RW_ENDS = new Set(['hairpin island', 'spur wedge']);
const rwWall = (w) => w.paint === 'rw' || RW_ENDS.has(w.name);
const paint = (w, k) => (rwWall(w) ? (k % 2 ? WHITE : RED) : k % 2 ? OLD_WHITE : BLACK);
// (the black and white walls' upper tyres set back further at the apexes, the red and white ones as they were: Martin
// 9 Dec 2026, "one more go of pushing the upper two levels ... more inward in the apexes to allow more cutting with the
// bumper and front of the car". 2nd tyre up to 16 cm more, 3rd up to 24 cm; the physics' stacks let a car's outline 6 cm
// nearer there, over the bottom tyre's edge, LORRY_T 28 cm high: under most bumpers)
const APEX_LEAN = [0.16, 0.24], APEX_IN = 0.06;
// (the black and white walls' stacks not stacked true: Martin 9 Dec 2026 15:45, "in a few of the blackwhite tyre columns,
// they do not need to be stacked perfectly when looking at them squarly. they can move left and right abit. have one top
// tyre from here and there missing". About a third of the stacks have the 2nd and 3rd tyres slid along the wall, 3-7 and
// 4-11 cm, either way; one in 14 or so has no top tyre (never two side by side; the physics' stack is two high there).
// Its own luck from the wall's name and the stack's place, the same for rxWorld's physics and the drawing.)
const hash = (str, k, salt) => { let h = 2166136261 ^ (k * 374761393 + salt * 668265263); for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619); h = Math.imul(h ^ (h >>> 15), 2246822519); return ((h ^ (h >>> 13)) >>> 0) / 4294967296; };
// (15:19, "top rows of cross tyre columns. you can remove a few more here and there. in some cases you can remove two that
// are side by side and replace it with one around in the middle": about one stack in seven has no top tyre now, and here
// and there a pair is one top tyre short, the one left slid along to sit across the two. Never two gone side by side
// otherwise.)
const TOPS = new WeakMap();
function tops(w) {
  let t = TOPS.get(w);
  if (t) return t;
  const n = w.pts.length;
  t = new Int8Array(n);                 // (0 whole, 1 no top tyre, 2 its top tyre across to the next stack's, which has none)
  if (!rwWall(w)) {
    for (let k = 0; k < n; k++) {
      if (k + 1 < n && hash(w.name, k, 7) < 0.065 && t[k - 1] !== 1) { t[k] = 2; t[k + 1] = 1; k += 2; continue; }
      if (hash(w.name, k, 1) < 0.14 && t[k - 1] !== 1) t[k] = 1;
    }
  }
  TOPS.set(w, t);
  return t;
}
const topGone = (w, k) => tops(w)[k] === 1;
// (15:20, "also pull a bit outward a few more of the bottom layer tires (so more into the track)": about one stack in five
// of the black and white walls stands 10-18 cm further out, its upper tyres where they were. Unlike foot()'s few cm this
// one moves the physics' stack out too (rxWorld): a car meets that bottom tyre where it is drawn)
const pull = (w, k) => (rwWall(w) || hash(w.name, k, 8) > 0.22 ? 0 : 0.1 + 0.08 * hash(w.name, k, 9));
function slide(w, k) {
  // (the top tyre across a pair: slid along the wall half way to the next stack, the way the stack's side goes (the side
  // as the shader takes it: across the road's way, (back z, -back x)))
  if (tops(w)[k] === 2) {
    const [x0, z0] = w.pts[k], [x1, z1] = w.pts[k + 1], [bx, bz] = w.back[k];
    return [0, ((x1 - x0) * bz - (z1 - z0) * bx) / 2];
  }
  if (rwWall(w) || hash(w.name, k, 2) > 0.35) return [0, 0];
  const s2 = (hash(w.name, k, 3) < 0.5 ? -1 : 1) * (0.03 + 0.04 * hash(w.name, k, 4));
  const s3 = (hash(w.name, k, 5) < 0.7 ? Math.sign(s2) : -Math.sign(s2)) * (0.04 + 0.07 * hash(w.name, k, 6));
  return [s2, s3];
}
// (how much a place by the course is at a bend's apex, 0..1: the course's turn over 10 m either side of its nearest point,
// from 0.2 rad up to 0.7. Martin 9 Dec 2026: the walls "worn and more so in the apexes")
const apexAt = (x, z) => {
  const i = where(x, z).i, a = P[Math.max(0, i - 10)], b = P[i], c = P[Math.min(N - 1, i + 10)];
  let t = Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1]);
  t = Math.abs(Math.atan2(Math.sin(t), Math.cos(t)));
  return smooth((t - 0.2) / 0.5);
};
const roomOf = (w, k) => (Array.isArray(w.room) ? w.room[k] : w.room);
// how far each stack's 2nd and 3rd tyres stand back from where it stood (m; [2nd, 3rd] per stack): Martin 8 Dec 2026, "move
// the 2nd and 3rd row a bit more inside, so the lowest level ... sticking out ever so slightly more ... sometimes make the
// 3rd tire more inward than the 2nd in one stack and sometimes the opposite"; 11:52 "even a bit more to the inside": 2nd
// 7-17 cm, 3rd 5-26 cm; the black and white walls' more at the apexes (APEX_LEAN). The j-th wall's own luck, the same for
// the physics (rxWorld: where the bottom tyre's cushion ends) and the drawing
const UPPERS = new WeakMap();
function uppers(w, j) {
  let u = UPPERS.get(w);
  if (u) return u;
  let sd = 23 + 17 * j + 5;
  const r = () => ((sd = (Math.imul(sd, 1103515245) + 12345) >>> 0) / 4294967296);
  u = new Float32Array(2 * w.pts.length);
  w.pts.forEach(([x0, z0], k) => {
    const a = 0.07 + r() * 0.1, b = Math.min(0.26, Math.max(0.05, a + (r() - 0.4) * 0.14));
    const o = foot(w, k) + pull(w, k), ia = rwWall(w) ? 0 : apexAt(x0 - w.back[k][0] * o, z0 - w.back[k][1] * o);
    u[2 * k] = a + APEX_LEAN[0] * ia; u[2 * k + 1] = Math.min(0.46, b + APEX_LEAN[1] * ia);
  });
  UPPERS.set(w, u);
  return u;
}
const ARCH_OUT = 0.6, ARCH_CLEAR = 4.6;   // the finish gantry's right tower: its inner face this far outside the border (m); its beam this high (FIN_OUT_L, src/race/rxrules.js: the finish gantry's left tower, behind the hairpin island's tyres and belt barrier, 2.8 m since 9 Dec 2026)
// (the finish gantry's left tower gives a little before it stops a car brushing it, as the velodrome's outer tower: Martin
// 9 Dec 2026, "make the edge sort of soft if you just glance at it")
const FIN_GIVE_L = 0.25;
const walls = [];
// how far a stack's lowest tyre stands out towards the course (+) or back from it (-), m: Martin 8 Dec 2026, "regarding
// the lowest tire in the 3fold bariiers. move some a bit out and some in"). The drawn stack moves and its 2nd and 3rd
// tyres are set back by as much again, so they stay where they were: only the foot goes in or out. Most a little, a few
// up to 8 cm; never back into what holds it (the island's barrier: its room, less 2 cm). The physics' stacks stay where
// they stood (moved with them, a 150 km/h crash into the top left wall got through its bank's face).
function foot(w, k) {
  let h = Math.imul(k + 1, 2654435761);
  for (let i = 0; i < w.name.length; i++) h = Math.imul(h ^ w.name.charCodeAt(i), 16777619);
  h = Math.imul(h ^ (h >>> 15), 2246822507); h ^= h >>> 13;
  const u = (h >>> 0) / 4294967296 * 2 - 1;               // -1..1
  return Math.max(-(roomOf(w, k) - 0.02), Math.sign(u) * Math.pow(Math.abs(u), 0.8) * 0.08);
}
// The hard stop behind a wall: boxes 1.3 m thick, every three stacks, their faces as far behind the stacks as they can be
// shoved (in the bank's earth, or at the island's barrier); as tyredraw.js wallBack. Since 8 Dec 2026 a ledge (world.addLedges),
// not a solid: it stops only what comes at it from the course's side below its top (a car shoving the stacks), and a car
// coming over the bank from behind drives up it and over (Martin 11:53, "make the earth wall behind tire stacks liek an
// actual bump, so i can drive over it")
// (its top over the ground at the stacks, not over the bank: a car's top (its body + 0.4 m) on the flat, even thrown up a
// little in a crash, is under it; one up on the bank's crest is over it and drives along the bank or off it freely)
const STOP_UP = 0.9;
let pendingStops = [], readyStops = () => {};
// (one way: a ledge pushes whatever is inside it out of its face, so a car coming over the bank from behind would be put
// through to the course in one step. It is hard only for a car closing on its face (from the course, shoving the stacks)
// and not already deep in it; a car going the course's way, or in past its middle, passes)
const PASS = { depth: 0, dv: 0, hit: 0 };
const oneWay = (b, speed, pen) => (speed < 0 || pen > b.hz + 0.75 ? PASS : null);
// Only walls without a bank have it (the hairpin island's, against its barrier) since Martin 8 Dec 2026 15:34, "i would
// liek to drive over the earth heaps from every side": a ledge along a bank stopped a car coming round a wall's end
// onto the bank (it put the car back out to the course). Behind the stacks the bank's own steep face holds them and the
// car: cars driven into those walls at up to 150 km/h, square and at 45 degrees, stay on the course's side without it
// (tools/rx-tyre-wall-test.mjs).
function backs() {
  const out = [], R = LORRY.r;
  for (const w of RX.walls) {
    if (w.bank || w.free) continue;              // (the spur wedge's row stands free: the circuit's road behind it)
    const n = w.pts.length;
    for (let k = 0; k + 1 < n; k += 3) {
      const k2 = Math.min(n - 1, k + 3), a = w.pts[k], b = w.pts[k2];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
      let room = 0;
      for (let j = k; j <= k2; j++) room = Math.max(room, roomOf(w, j));
      const sg = Math.sign(-uz * w.back[k][0] + ux * w.back[k][1]) || 1, nx = -uz * sg, nz = ux * sg, d = R + room + 0.65;
      // (its local -z, the face that stops, towards the course: local z is (nx, nz) back into the bank)
      out.push({ x: (a[0] + b[0]) / 2 + nx * d, z: (a[1] + b[1]) / 2 + nz * d, gx: (a[0] + b[0]) / 2, gz: (a[1] + b[1]) / 2, yaw: Math.atan2(nx, nz), hx: len / 2 + 0.35, hz: 0.65 });
    }
  }
  return out;
}

// The earth bank behind a wall: its height over the ground on a 25 cm grid (from the back of the stacks: the steep earth
// face, the top, the slope down behind; rounded off past the end stacks), for the wheels (world.addBump) and drawn by the
// ground tiles in their own look, the photo's grass (its top).
const BC = 0.25;
function profile(e) {
  if (e <= 0.02 || e >= BANK_W) return 0;
  if (e < FACE) return CREST * Math.pow(smooth((e - 0.02) / (FACE - 0.02)), 0.6);
  if (e < FACE + TOP) return CREST * (1 - 0.06 * ((e - FACE) / TOP));
  return CREST * 0.94 * (1 - smooth((e - FACE - TOP) / SLOPE));
}
// A corner's line worn into the gravel (Martin 8 Dec 2026: "check in some corners where the ideal line has gone and make the
// idel line a bit lower form elevation perspective as it has had cars going over and scraping into the ground a bit and
// throwing the gravel aside a bit from the ideal line"): src/race/rxruts.json (tools/race/lap-line-bake.py rx bake) gives,
// a metre at a time through each corner, the line's middle, how deep it is worn (0..1) and how wide. The ground cannot be
// dug where it is drawn, so the corner's loose gravel is laid RUT_BED higher (as the banks are, a bump drawn with the
// ground's own look) and the line sunk into it by up to RUT_DIP; the stone it threw aside lies in a low ridge RUT_RIDGE beside
// it. All of it on the gravel only (world.gravelAt: it eases off at the borders), easing in and out over the run's ends.
const RUT_BED = 0.07, RUT_DIP = 0.06, RUT_RIDGE = 0.035, RC = 0.5;
function ruts(world, run, find) {
  const L = run.pts, n = L.length, reach = 9;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const [x, z] of L) { x0 = Math.min(x0, x - reach); z0 = Math.min(z0, z - reach); x1 = Math.max(x1, x + reach); z1 = Math.max(z1, z + reach); }
  x0 = Math.floor(x0); z0 = Math.floor(z0);
  const nx = Math.ceil((x1 - x0) / RC) + 1, nz = Math.ceil((z1 - z0) / RC) + 1, H = new Float32Array(nx * nz);
  for (let r = 0; r < nz; r++) for (let c = 0; c < nx; c++) {
    const x = x0 + c * RC, z = z0 + r * RC, gv = world.gravelAt(x, z);
    if (gv <= 0) continue;
    // (only the course's own metres of this run: another stretch of gravel inside the same box is left as it is)
    const ci = find(x, z).i - run.s0;
    if (ci < 0 || ci > n - 1) continue;
    // the nearest piece of the line: how far from it (e), and its depth and width there
    let best = Infinity, bk = 0, bw = 1;
    for (let j = 0; j + 1 < n; j++) {
      const a = L[j], b = L[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], ll = dx * dx + dz * dz || 1;
      const u = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / ll)), ex = x - a[0] - dx * u, ez = z - a[1] - dz * u, e2 = ex * ex + ez * ez;
      if (e2 < best) { best = e2; bk = a[2] + (b[2] - a[2]) * u; bw = a[3] + (b[3] - a[3]) * u; }
    }
    const e = Math.sqrt(best), ends = smooth(Math.min(ci, n - 1 - ci) / 6);
    const sg = 0.55 * bw;
    const dip = RUT_DIP * bk * Math.exp(-((e / sg) ** 2)), ridge = RUT_RIDGE * bk * Math.exp(-(((e - 1.9 * sg) / (0.5 * sg)) ** 2));
    H[r * nx + c] = (RUT_BED - dip + ridge) * ends * smooth(gv);
  }
  const at = (x, z) => {
    const fx = (x - x0) / RC, fz = (z - z0) / RC, c = Math.floor(fx), r = Math.floor(fz);
    if (c < 0 || r < 0 || c >= nx - 1 || r >= nz - 1) return 0;
    const u = fx - c, v = fz - r, i = r * nx + c;
    return (H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + nx] * (1 - u) + H[i + nx + 1] * u) * v;
  };
  world.addBump({
    x0, z0, x1: x0 + (nx - 1) * RC, z1: z0 + (nz - 1) * RC, noKerb: true, smooth: true, at,
    // (its top for the ground tiles, as the banks': half-metre quads where the gravel is raised, in this tile)
    top(tx0, tz0, size, o) {
      if (tx0 > x0 + nx * RC || tx0 + size < x0 || tz0 > z0 + nz * RC || tz0 + size < z0) return;
      const Q = 0.5, y = (x, z) => world.heightAt(x, z) + 0.012;
      const q0 = Math.max(tx0, Math.floor(x0 / Q) * Q), q1 = Math.min(tx0 + size, x0 + nx * RC), p0 = Math.max(tz0, Math.floor(z0 / Q) * Q), p1 = Math.min(tz0 + size, z0 + nz * RC);
      for (let z = p0; z < p1 - 1e-6; z += Q) for (let x = q0; x < q1 - 1e-6; x += Q) {
        if (Math.max(at(x, z), at(x + Q, z), at(x, z + Q), at(x + Q, z + Q)) < 0.004) continue;
        const A = [x, y(x, z), z], B = [x + Q, y(x + Q, z), z], C = [x, y(x, z + Q), z + Q], D = [x + Q, y(x + Q, z + Q), z + Q];
        o.push(...A, ...C, ...B, ...B, ...C, ...D);
      }
    },
  });
}

function bank(world, w) {
  const R = LORRY.r, n = w.pts.length;
  const ext = (a, b, d) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; return [a[0] + ((a[0] - b[0]) / l) * d, a[1] + ((a[1] - b[1]) / l) * d]; };
  const line = [ext(w.pts[0], w.pts[1], BANK_END), ...w.pts, ext(w.pts[n - 1], w.pts[n - 2], BANK_END)];
  const back = [w.back[0], ...w.back, w.back[n - 1]];
  const S = [0];
  for (let j = 1; j < line.length; j++) S.push(S[j - 1] + Math.hypot(line[j][0] - line[j - 1][0], line[j][1] - line[j - 1][1]));
  const ST = S[S.length - 1], reach = R + BANK_W + 0.5;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const [x, z] of line) { x0 = Math.min(x0, x - reach); z0 = Math.min(z0, z - reach); x1 = Math.max(x1, x + reach); z1 = Math.max(z1, z + reach); }
  x0 = Math.floor(x0); z0 = Math.floor(z0);
  const nx = Math.ceil((x1 - x0) / BC) + 1, nz = Math.ceil((z1 - z0) / BC) + 1, H = new Float32Array(nx * nz);
  for (let j = 0; j + 1 < line.length; j++) {
    const a = line[j], b = line[j + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
    const sg = Math.sign(-uz * (back[j][0] + back[j + 1][0]) + ux * (back[j][1] + back[j + 1][1])) || 1, vx = -uz * sg, vz = ux * sg;
    const c0 = Math.max(0, Math.floor((Math.min(a[0], b[0]) - reach - x0) / BC)), c1 = Math.min(nx - 1, Math.ceil((Math.max(a[0], b[0]) + reach - x0) / BC));
    const r0 = Math.max(0, Math.floor((Math.min(a[1], b[1]) - reach - z0) / BC)), r1 = Math.min(nz - 1, Math.ceil((Math.max(a[1], b[1]) + reach - z0) / BC));
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
      const px = x0 + c * BC - a[0], pz = z0 + r * BC - a[1], t = px * ux + pz * uz;
      if (t < -0.3 || t > l + 0.3) continue;
      const s = S[j] + Math.max(0, Math.min(l, t)), e = px * vx + pz * vz - R;
      const v = profile(e) * smooth(Math.min(s, ST - s) / BANK_END);
      if (v > H[r * nx + c]) H[r * nx + c] = v;
    }
  }
  const at = (x, z) => {
    const fx = (x - x0) / BC, fz = (z - z0) / BC, c = Math.floor(fx), r = Math.floor(fz);
    if (c < 0 || r < 0 || c >= nx - 1 || r >= nz - 1) return 0;
    const u = fx - c, v = fz - r, i = r * nx + c;
    return (H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + nx] * (1 - u) + H[i + nx + 1] * u) * v;
  };
  world.addBump({
    x0, z0, x1: x0 + (nx - 1) * BC, z1: z0 + (nz - 1) * BC, noKerb: true, smooth: true, at,
    // (its top for the ground tiles: half-metre quads where the bank stands, in this tile)
    top(tx0, tz0, size, o) {
      if (tx0 > x0 + nx * BC || tx0 + size < x0 || tz0 > z0 + nz * BC || tz0 + size < z0) return;
      const Q = 0.5, y = (x, z) => world.heightAt(x, z) + 0.012;
      const q0 = Math.max(tx0, Math.floor(x0 / Q) * Q), q1 = Math.min(tx0 + size, x0 + nx * BC), p0 = Math.max(tz0, Math.floor(z0 / Q) * Q), p1 = Math.min(tz0 + size, z0 + nz * BC);
      for (let z = p0; z < p1 - 1e-6; z += Q) for (let x = q0; x < q1 - 1e-6; x += Q) {
        if (Math.max(at(x, z), at(x + Q, z), at(x, z + Q), at(x + Q, z + Q)) < 0.004) continue;
        const A = [x, y(x, z), z], B = [x + Q, y(x + Q, z), z], C = [x, y(x, z + Q), z + Q], D = [x + Q, y(x + Q, z + Q), z + Q];
        o.push(...A, ...C, ...B, ...B, ...C, ...D);
      }
    },
  });
}

// Stones thrown out of the gravel (Martin 9 Dec 2026: "afew stones or gravel thrown out at the outer edges of the ideal
// line"): small flat-ish stones lying in the grass by the borders, a few all along and many where the racing line runs
// out to a border (throwAt), the most near it and fewer further out (to 1-2.8 m), hardly any on a bend's inside, none on a
// tyre wall's bank or on a road. One small
// shared shape (20 triangles), instanced in pieces of about 40 m of course drawn only from 110 m; a phone gets 40 % of them.
const STONE_PIECE = 40, STONE_WITHIN = 110;
function stones(h, phone) {
  let sd = 5150;
  const r = () => ((sd = (Math.imul(sd, 1103515245) + 12345) >>> 0) / 4294967296);
  const keep = phone ? 0.4 : 1;
  // (the stacks and their banks: nothing within 3.6 m of a stack)
  const walls = RX.walls.flatMap((w) => w.pts);
  const clear = (x, z) => walls.every(([wx, wz]) => (wx - x) * (wx - x) + (wz - z) * (wz - z) > 13);
  const R0 = RX.rim.i0, road = (side, i) => RX.rim.road[side][Math.max(0, Math.min(RX.rim.road[side].length - 1, i - R0))] || 0;
  const pieces = new Map();
  const e1 = Math.floor(G1 + BLEND / 2);
  for (const side of ['L', 'R']) {
    const B = RX[side], h0 = side === 'L' ? 55 : 63;
    for (let i = h0; i <= e1; i++) {
      if (road(side, i) & 2) continue;
      const t = throwAt(side, i), share = i > G1 - BLEND / 2 ? gravelShare(i) : 1, room = roomAt(side, i);
      const n = (0.35 + 7 * t) * share * keep * (1 - 0.9 * INK[side][i]);
      const e = B[i], p = P[i], l = Math.hypot(e[0] - p[0], e[1] - p[1]) || 1, ux = (e[0] - p[0]) / l, uz = (e[1] - p[1]) / l;
      for (let k = Math.floor(n + r()); k > 0; k--) {
        const reach = 1.0 + 1.8 * t, d = -0.4 + (reach + 0.4) * Math.pow(r(), 1.5);
        if (d > room - 0.3) continue;
        const along = r() - 0.5, x = e[0] + ux * d - uz * along, z = e[1] + uz * d + ux * along;
        if (!clear(x, z)) continue;
        const key = Math.floor(i / STONE_PIECE);
        let a = pieces.get(key);
        if (!a) pieces.set(key, (a = []));
        const size = 0.035 + 0.07 * Math.pow(r(), 1.8) + (r() < 0.06 ? 0.05 : 0);
        a.push({ x, z, size, r1: r(), r2: r(), r3: r(), c: r() });
      }
    }
  }
  const geo = new THREE.IcosahedronGeometry(1, 0);
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const cols = [new THREE.Color(0.46, 0.4, 0.31), new THREE.Color(0.38, 0.35, 0.29), new THREE.Color(0.54, 0.48, 0.38), new THREE.Color(0.32, 0.29, 0.23)];
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  const out = [];
  for (const a of pieces.values()) {
    const im = new THREE.InstancedMesh(geo, mat, a.length);
    a.forEach((o, k) => {
      const sy = o.size * (0.45 + 0.25 * o.r2);
      e.set((o.r1 - 0.5) * 0.5, o.r2 * 6.28, (o.r3 - 0.5) * 0.5);
      sc.set(o.size * (0.85 + 0.4 * o.r1), sy, o.size * (0.8 + 0.35 * o.r3));
      m4.compose(v.set(o.x, h(o.x, o.z) + sy * 0.35, o.z), q.setFromEuler(e), sc);
      im.setMatrixAt(k, m4);
      im.setColorAt(k, cols[Math.floor(o.c * cols.length)]);
    });
    im.computeBoundingSphere();
    im.userData.within = STONE_WITHIN;
    im.matrixAutoUpdate = false;
    out.push(im);
  }
  return out;
}

export function createRallycross(scene, world, { shadows = true, phone = false } = {}) {
  const group = still(new THREE.Group());
  group.name = 'rallycross';
  scene.add(group);
  let built = false, done = false;
  function* build() {
    // (the ground without the kerbs' rises in the heights; the banks start behind the stacks)
    const h = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);
    // the tyre walls (each one instanced mesh of the lorry stack, as the Pirita lap's walls are drawn) and the tractor tyre
    let seed = 23;
    for (const { w, j, g, tractor } of walls) {
      let im;
      if (tractor) {
        const [x, z] = RX.tractor;
        // (painted in sectors of white and dark blue, scuffed and granular: Martin 9 Dec 2026; the sectors in the shader,
        // TY_SECTORS in tyrewear.js, over a white stack's colour)
        im = g.mesh([{ x, y: h(x, z) - TRACTOR_SINK, z, road: [1, 0], colour: WHITE, hit: 0.45, hitMin: 0.25, dirt: 0.75 }], 91, tractorTyre(), tyreMaterial('sectors'));
        tractorAt = { x, z, y: h(x, z), wall: g.W };
      } else {
        // (the 2nd and 3rd tyres set back from the road, unevenly: Martin 8 Dec 2026, "move the 2nd and 3rd row a bit more
        // inside, so the lowest level ... sticking out ever so slightly more ... sometimes make the 3rd tire more inward than
        // the 2nd in one stack and sometimes the opposite"; 11:52 "move the middle row and the highest tyre rows even a bit more
        // to the inside": 2nd 7-17 cm, 3rd 5-26 cm)
        // (and the lowest one out or in by foot(): the stack moved, its upper tyres back by as much)
        // (uppers(): the leans, the same luck as the physics' cushion)
        const up = uppers(w, j);
        im = g.mesh(w.pts.map(([x0, z0], k) => {
          const o = foot(w, k) + pull(w, k), x = x0 - w.back[k][0] * o, z = z0 - w.back[k][1] * o;
          // (worn all along, the paint scraped and grimed most where the bend is sharpest)
          const ap = apexAt(x, z), hs = Math.sin(k * 12.9898 + seed * 0.37) * 43758.5453, d = hs - Math.floor(hs);   // (its own luck: the leans stay as they were)
          const la = up[2 * k], lb = up[2 * k + 1];
          return { x, y: h(x, z) - 0.03, z, road: [-w.back[k][0], -w.back[k][1]], colour: paint(w, k), hit: 0.6 + 0.4 * ap, hitMin: 0.3 + 0.7 * ap * (0.6 + 0.4 * d), dirt: 0.6 + 0.2 * d + 0.2 * ap, lean: [la + o, lb + o, ...slide(w, k)], top: !topGone(w, k) };
        }), (seed += 17), lorryStack());
      }
      im.castShadow = shadows;
      group.add(im);
      yield;
    }
    looseTyres(scene);
    // the stones thrown out onto the grass
    for (const im of stones(h, phone)) group.add(im);
    yield;
    // the finish line: white, 40 cm wide, across the course from border to border, laid in pieces on the ground
    {
      const pos = [], idx = [];
      const i = RX.finish || 0, a = RX.L[i], b = RX.R[i], tx = P[i + 1][0] - P[i][0], tz = P[i + 1][1] - P[i][1], tl = Math.hypot(tx, tz), ux = (tx / tl) * 0.2, uz = (tz / tl) * 0.2;
      const n = 12;
      for (let k = 0; k <= n; k++) {
        const [x, z] = lerp(a, b, k / n);
        pos.push(x - ux, h(x - ux, z - uz) + 0.03, z - uz, x + ux, h(x + ux, z + uz) + 0.03, z + uz);
        if (k) { const o = (k - 1) * 2; idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xe9e6df, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m);
    }
    yield;
    // and one over the finish line (Martin 8 Dec 2026: "please add the gantry to the rallycross finish line too"): the
    // right tower 0.6 m outside the border, as at the start; the left one on the hairpin island's grass behind its tyres
    // (their middles 0.9 m past the border there, room to give 0.3 m) and the circuit's belt barrier (2.2 m past)
    {
      const i = RX.finish || 0, a = RX.L[i], b = RX.R[i], wl = Math.hypot(a[0] - b[0], a[1] - b[1]);
      // (across: from the right border to the left; along: the course's way, square to it)
      const nx = (a[0] - b[0]) / wl, nz = (a[1] - b[1]) / wl, tx = nz, tz = -nx;
      const r = -ARCH_OUT, l = wl + FIN_OUT_L, mid = (l + r) / 2;
      // (give: [the tower on the left (towards a, -1), the right])
      // (the circuit gantry's black LINNARING sign on its beam too, as high, the truss raised over it: Martin 9 Dec 2026
      // 17:29 "add the same logo to the same heigh without obstructing scaffoling also to the cross track"; its font first)
      while (!audruAdsReady()) yield 'wait';
      const arch = buildArch({ group, world, x: b[0] + nx * mid, z: b[1] + nz * mid, tx, tz, half: (l - r) / 2, clear: ARCH_CLEAR, neon: true, lines: false, give: [FIN_GIVE_L, 0], lift: gantryLift((l - r) / 2) });
      linnaringGantry(arch, arch.depth);
    }
    yield;
    // (the black gantry over the start corridor's line, #1568, taken away for now: Martin 9 Dec 2026 15:07, "you can for
    // now remove the rallycross wide start asphalt area black gantry. let the rallycross finish line one stay as is"; git
    // history has it: two towers ARCH_OUT outside the corridor's borders at C.pts[C.spawn], beam square across its way)
    yield;
    // the cut markers: low charcoal ridges with LINNARING on them along each bend's +2 s line (src/race/rxridges.js)
    {
      const spots = ridgeSpots(RX);
      yield;
      ridges = createRidges({ group, spots, groundY: (x, z) => world.heightAt(x, z), mid: CENTRE, near: NEAR, phone, shadows });
    }
    yield;
    // the orange barrier net on wooden stakes: round the ditch, along the pond, the top bend's spectators (./rxnets.js)
    nets = createNets({ group, groundY: (x, z) => world.heightAt(x, z), shadows });
    // a feather flag standing in the tractor tyre's hole, LINNARING down it (./rxflag.js; it goes where the tyre is
    // shoved), painted once its font is in (a few seconds at most: asked for when the module loaded)
    if (tractorAt) {
      for (let t = 0; t < 240 && !flagFontReady(); t++) yield;
      flag = createFeatherFlag({ group, ...tractorAt, shadows });
    }
    done = true;
  }
  let clock = 0, tThump = -1, tBounce = -1, ridges = null, nets = null, flag = null, tractorAt = null;
  // the racing line on the gravel, built a stretch at a time as the car comes (src/world/prn/rxline.js)
  const line = createRxLine(group, world);
  // the halo lines along its borders (src/world/prn/rxhalo.js; main.js sets which show)
  const halo = createRxHalo(scene, world);
  return {
    halo,
    info: () => ({ built, done, walls: RX.walls.length, stacks: RX.walls.reduce((t, w) => t + w.pts.length, 0), line: line.info(), ridges: ridges ? ridges.count : 0, knocked: ridges ? ridges.knocked : 0, nets: nets ? nets.count : 0, netsDown: nets ? nets.knocked : 0 }),
    get ridgeList() { return ridges; },
    get netList() { return nets; },
    // every frame: our car (null while watching somebody) and the others drawn near (src/net/multiplayer.js players())
    // (and the barrier nets: run into, pushed over)
    ridges(car, dt, others) {
      const o = others && car && Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) < NEAR ? others() : null;
      if (ridges) ridges.update(car, dt, o);
      if (nets) nets.update(car, dt, o);
    },
    // (put somewhere, or the garage: the ridges and nets stood where they were)
    resetRidges() { ridges?.reset(); nets?.reset(); },
    line,
    // every frame after the car has moved (main.js): the tyre walls giving, their loose tyres, and the sound of it
    // (as the Pirita lap's, src/world/tln/pirita.js tick). own: the car itself
    tick(car, dt, sound, own = car) {
      if (!car) return;
      clock += dt;
      const r = tickWalls(world, car, dt), hit = own.tyreWallHit || 0;
      flag?.follow();
      own.tyreWallHit = 0;
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - tThump > 0.15) { tThump = clock; sound.rubber('thump', Math.min(1.4, 0.25 + hit / 9)); }
      if (r.landed > 2.2 && clock - tBounce > 0.07) { tBounce = clock; sound.rubber('bounce', Math.min(1, r.landed / 9)); }
      if (r.kicked && clock - tBounce > 0.1) { tBounce = clock; sound.rubber('bounce', Math.min(0.8, r.kicked / 25)); }
    },
    // the garage: the walls stood up again, the loose tyres picked up
    mend() { mendWalls(world); ridges?.reset(); nets?.reset(); flag?.follow(); },
    update(car) {
      line.update(car);
      if (car) halo.update(car.x, car.z);
      readyStops();
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'audru rallycross');
    },
  };
}
