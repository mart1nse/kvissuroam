// Tallinn airport, the Lennart Meri terminal (Martin, 30 Nov 2026: "Airport tallinn needs a lot of work. the views from
// the big road and the onramp is broken that takes you to the taxi station in front of the station ... add two
// concordes with its distinct nose behind the airport ... a british airways concorde and an air france one. Add some
// parking lines etc to the airstrip near the airport as in the overhead pic"), from his Street View shots of 2018,
// 2019, 2024 and 2025 from Tartu mnt and the ramp, the Land Board's oblique air photos and the overhead picture; the
// map's LOD2 model and the ortho read for the measures (never pasted).
//   - The departures deck: the forecourt in front of the terminal and the parking house's top are one level, 44.85 m,
//     some 6 m over the ground the map has there (the model's block 3858 had it as the roof of one big house, its lanes
//     a slot 8 m deep under the canopy, so a car on the deck fell into it, and the road up from the roundabout ran into
//     the block's wall). Now: the ramp up from the roundabout (two lanes and the walk on its east side, parapets,
//     the railing), the way down at the north end to the exit road, the deck drivable all over (world.addSlab) with a
//     parapet round its edge; the lanes, the walk along the glass, the crossings and the bays painted on it.
//   - The parking house (base 3858 hidden): its five rounded wings towards Tartu mnt in the rust-brown twisted slats on
//     their dark floors, the white stair towers on top, the covered walk down the middle of the forecourt (base 4832
//     hidden: its roof with the orange edge on posts), the barriers at the way in, black and white bollards.
//   - The terminal (base 3996) without the generated flat windows: the blue roof, and its front to the deck painted as
//     photographed: the glass, the orange band with TALLINNA LENNUJAAM, the arrivals and departures signs, the dark
//     blue edge over it.
//   - The roundabout's island (the cobbled ring, the round bed of shrubs, the red and white posts), the three flags
//     by the yard, the TALLINNA LENNUJAAM letters on the grass by Tartu mnt.
//   - Two Concordes on the stands south of the pier, the long nose drooped, both in the colours of Estonian Air, the
//     national airline that flew from here until 2015 (white, ESTONIAN AIR in blue, a white swallow on a blue fin;
//     Martin, 1 Dec): both turned round, nose out to the taxi line (30 Nov, 1 Dec).
//   - The apron's markings round the pier: the yellow lead-in lines with their stop bars and stand numbers, the red
//     stand edges, the taxi lanes' centre lines, the white service road edges.
// No street name is painted on any road. Built in steps through the work queue when the car comes within 700 m;
// the deck, the ramps and their walls are known to the physics from the start.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { setHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { grainy, metreUV, grainOver } from '../grain.js';
import { thinFade } from '../thinfade.js';
import { TALLINN, TLN_PREVIEW } from '../../city.js';
import * as plant from '../plantings.js';
import { DECK, OUT, BX0, BX1, BZ0, BZ1, FACE, FZ0, FZ1, FTOP, WALK, LANE0, ISLE, COVER, LANE1, COV_Z0, COV_Z1, GAPS, RAMPS, RB, SIGN, FLAGS, PLANES, STANDS_N, STANDS_S, SEC, SX0, SZ0, DEBUG,
  deg, inPoly, AREA, along, onRamp, rampY, edgeKind, airportDeck, NEED } from './airportdeck.js';
import { askAirport, layAirport } from './airportblend.js';
export { airportClear } from './airportdeck.js';

const COL = {
  conc: 0xb9b6ae, concD: 0x8f8c86, white: 0xe9e8e3, tower: 0xd9d8d2, asphalt: TLN_PREVIEW ? 0x7f7e84 : 0x4c4e53, pavers: 0xa79a8e, kerb: 0xc8c6c0, rail: 0xa7adb3,
  orange: 0xc4542e, under: 0x3a3d44, roofG: 0x6e7279, post: 0x2c2f35, red: 0xc9252c, black: 0x1e1f22, green: 0x3e6a2f, green2: 0x557f39, cobble: 0xb3afa8,
  plane: 0xf2f2f0, planeU: 0xdfe0e0, nacelle: 0xe4e5e4, intake: 0x34363a, leg: 0xb9bdc3, tyre: 0x1d1d1f, yellow: 0xf1c21b, redL: 0xc23a2c, whiteL: 0xeeeeea,
};
// the roundabout's round bed of shrubs: leafy lumps like the map's own, laid with the map squares (src/world/plantings.js)
if (TALLINN) plant.round(RB.x, RB.z, 4.2, 1.2, 0.9);

export function airportWalls(walls) {
  if (!walls || !walls.sectors) return;
  // the colour survey has the parking house and the terminal as many entries each (a triangle goes to the nearest):
  // every one of them hidden or set, reaching over the whole house
  const a = walls.sectors[SEC] || [], extra = ((walls.extra ||= {})[SEC] ||= {});
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] === 3858) extra[i / 4] = { ...extra[i / 4], reach: 140, hide: true };                 // the parking house and the deck: built here
    if (a[i] === 3996) { a[i + 3] = (a[i + 3] & ~0xffffff) | 0x56636f; extra[i / 4] = { ...extra[i / 4], roof: 0x4a7fc0, reach: 200, plain: true, ...(TLN_PREVIEW && { hide: true }) }; }   // the terminal and the pier
  }
  setHouseColours(walls, SEC, SX0, SZ0, [
    { base: 4832, x: -2662, z: 5223, wall: 0x3a3d44, roof: 0x6e7279, reach: 90, hide: true },      // the covered walk's roof: built here
    // (the walk beside the last gate and the covered stair off the pier: Blender's with the pier)
    ...(TLN_PREVIEW ? [[4497, -2393, 5204], [4506, -2562, 5267]].map(([base, x, z]) => ({ base, x, z, wall: 0x8b9198, roof: 0x5e636b, reach: 20, hide: true })) : []),
    { base: 4109, x: -2623, z: 5080, wall: 0x8b9198, roof: 0x5e636b, reach: 50, plain: true },
    { base: 4795, x: -2622, z: 5030, wall: 0x6f757d, roof: 0x8a9097, reach: 40, plain: true },
  ]);
}

// ---------------------------------------------------------------- pictures
function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = Math.max(16, Math.round(w)); c.height = Math.max(16, Math.round(h));
  return c;
}
function texOf(c, { repeat = false, flip = true } = {}) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = flip;
  if (repeat) { t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; }
  return t;
}
let seed = 11;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

// the terminal's front to the deck: metres along it (z, from FZ0) and up (from the deck)
function paintFront(k) {
  const L = FZ1 - FZ0, H = FTOP - DECK, c = canvas(2048 * k, 128 * k), g = c.getContext('2d');
  const sx = c.width / L, sy = c.height / H;
  const R = (z0, y0, z1, y1, col) => { g.fillStyle = col; g.fillRect(z0 * sx, (H - y1) * sy, (z1 - z0) * sx, (y1 - y0) * sy); };
  const GL = 3.35, OR = 4.95;                                     // the glass's top, the orange band's top
  // the glass: the sky in its upper panes, the hall darker below; mullions every 1.5 m, a transom
  const gr = g.createLinearGradient(0, (H - GL) * sy, 0, H * sy);
  gr.addColorStop(0, '#9fb3c0'); gr.addColorStop(0.35, '#6c8090'); gr.addColorStop(1, '#2b3540');
  g.fillStyle = gr; g.fillRect(0, (H - GL) * sy, c.width, GL * sy);
  for (let z = 4; z < L; z += 11) R(z, 0.3, z + 3.5, GL - 0.3, 'rgba(255,240,200,0.10)');        // lit hall inside
  for (let z = 0; z < L; z += 1.5) R(z - 0.05, 0, z + 0.05, GL, '#3a3f45');
  R(0, 2.45, L, 2.55, '#3a3f45'); R(0, GL - 0.12, L, GL, '#30343a'); R(0, 0, L, 0.12, '#30343a');
  // the doors: dark frames, revolving and sliding
  for (const z of [26, 48, 70, 108, 132, 156, 180]) { R(z, 0, z + 3.2, 2.45, '#20262c'); R(z + 0.15, 0.1, z + 1.55, 2.3, '#55687a'); R(z + 1.65, 0.1, z + 3.05, 2.3, '#55687a'); }
  // the orange band: panels 3 m wide in two tones, thin seams
  for (let z = 0, i = 0; z < L; z += 3, i++) R(z, GL, z + 3, OR, i % 3 === 1 ? '#c75a28' : i % 3 === 2 ? '#d0632e' : '#cb5e2a');
  for (let z = 0; z < L; z += 3) R(z - 0.03, GL, z + 0.03, OR, 'rgba(60,20,10,0.35)');
  R(0, GL, L, GL + 0.08, '#7a3518');
  // the dark blue edge over it
  R(0, OR, L, H, '#22304a'); R(0, OR, L, OR + 0.06, '#151d2c');
  // the name on the band (arrivals at the north end, departures to the south)
  g.fillStyle = '#f4f2ee'; g.textBaseline = 'middle'; g.textAlign = 'left';
  const word = (t, z, y, h, w) => { g.save(); g.font = `700 ${h * sy}px "Helvetica Neue", Arial, sans-serif`; const m = g.measureText(t).width; g.translate(z * sx, (H - y) * sy); g.scale((w * sx) / m, 1); g.fillText(t, 0, 0); g.restore(); };
  word('TALLINNA LENNUJAAM', 44, (GL + OR) / 2, 1.05, 30);
  // arrivals and departures, white on the band with their signs
  word('Saabumised  Arrivals', 18, (GL + OR) / 2 + 0.25, 0.45, 9); word('←', 14.5, (GL + OR) / 2 + 0.25, 0.6, 2);
  word('Väljumised  Departures', 112, (GL + OR) / 2 + 0.25, 0.45, 10.5);
  R(124, GL + 0.45, 125.6, OR - 0.35, '#f1c21b');
  g.fillStyle = '#1b1b1b'; g.font = `700 ${0.9 * sy}px Arial`; g.textAlign = 'center'; g.fillText('✈', 124.8 * sx, (H - (GL + OR) / 2) * sy);
  return c;
}

// the deck's top, seen from above: x across (BX0..BX1), z down (BZ0..BZ1)
// (lines: a list the painted lines go into instead, for shapes with sharp edges: TLN_PREVIEW)
function paintDeck(k, lines = null) {
  const c = canvas(512 * k, 1024 * k), g = c.getContext('2d');
  const sx = c.width / (BX1 - BX0), sz = c.height / (BZ1 - BZ0);
  const X = (x) => (x - BX0) * sx, Z = (z) => (z - BZ0) * sz;
  let rect = (x0, z0, x1, z1, col) => { g.fillStyle = col; g.fillRect(X(x0), Z(z0), X(x1) - X(x0), Z(z1) - Z(z0)); };
  let line = (pts, w, col, dash = null) => {
    g.strokeStyle = col; g.lineWidth = Math.max(1, w * sx); g.setLineDash(dash ? dash.map((d) => d * sz) : []);
    g.beginPath(); pts.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.stroke(); g.setLineDash([]);
  };
  g.fillStyle = lines ? '#b3b0aa' : '#9e9d99'; g.fillRect(0, 0, c.width, c.height);                       // the parking deck's concrete
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '255,255,255' : '40,40,40'},0.05)`; g.fillRect(rnd() * c.width, rnd() * c.height, 2 + rnd() * 6, 2 + rnd() * 6); }
  for (let z = BZ0; z < BZ1; z += 8) line([[BX0, z], [LANE1, z]], 0.08, 'rgba(70,70,70,0.25)');     // joints
  // the forecourt
  rect(LANE1, BZ0, WALK, BZ1, lines ? '#85848a' : '#4f5156');
  for (let i = 0; i < 1400; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '255,255,255' : '0,0,0'},0.05)`; g.fillRect(X(LANE1) + rnd() * (X(WALK) - X(LANE1)), rnd() * c.height, 2, 2); }
  rect(WALK, BZ0, -2641, BZ1, '#a5978b');                                                // the walk along the glass
  for (let z = BZ0; z < BZ1; z += 1.2) line([[WALK, z], [-2641, z]], 0.04, 'rgba(80,60,50,0.3)');
  rect(ISLE, COV_Z0, COVER, COV_Z1, '#a9a39b'); rect(LANE0, COV_Z0 - 2, ISLE, COV_Z1 + 2, '#c3c0b9');   // the covered walk, the island
  const wear = deckWear(g, X, Z, sx, sz, c.width, c.height, lines ? 0.4 : 1);
  if (lines) { line = (pts, w, col, dash) => lines.push([pts, w, col, dash]); rect = (x0, z0, x1, z1, col) => lines.push([[[(x0 + x1) / 2, z0], [(x0 + x1) / 2, z1]], x1 - x0, col, null]); }
  line([[WALK + 0.15, BZ0], [WALK + 0.15, BZ1]], 0.15, '#d8d6d0'); line([[LANE1 + 0.25, BZ0], [LANE1 + 0.25, BZ1]], 0.15, '#e8e6e0');
  line([[(WALK + LANE0) / 2, BZ0 + 4], [(WALK + LANE0) / 2, BZ1 - 4]], 0.14, '#e8e6e0', [3, 6]);     // the front lanes' middle line
  line([[LANE0 + 0.3, BZ0 + 2], [LANE0 + 0.3, BZ1 - 2]], 0.14, '#e8e6e0'); line([[COVER - 0.3, BZ0 + 2], [COVER - 0.3, BZ1 - 2]], 0.14, '#e8e6e0');
  for (const z0 of GAPS) for (let x = WALK - 0.6; x > LANE0; x -= 1.0) rect(x - 0.5, z0 - 2, x, z0 + 2, '#e9e7e1');     // the crossings
  // taxi bays along the front lane at the south end, the parking lane's arrows
  for (let z = 5288; z < 5318; z += 6) line([[WALK - 2.6, z], [WALK - 0.2, z]], 0.12, '#e8e6e0');
  for (let z = 5150; z < 5310; z += 40) { line([[(COVER + LANE1) / 2, z + 4], [(COVER + LANE1) / 2, z - 2]], 0.3, '#e8e6e0'); line([[(COVER + LANE1) / 2 - 1, z - 0.6], [(COVER + LANE1) / 2, z - 2.6], [(COVER + LANE1) / 2 + 1, z - 0.6]], 0.3, '#e8e6e0'); }
  // the bays along the deck's edge: separators every 2.6 m, 5 m in from each long straight edge of the wings
  const sgn = AREA > 0 ? 1 : -1;
  for (let i = 0; i < OUT.length; i++) {
    const a = OUT[i], b = OUT[(i + 1) % OUT.length], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (len < 18 || (a[0] > LANE1 - 2 && b[0] > LANE1 - 2)) continue;
    const ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len, ix = -uz * sgn, iz = ux * sgn;      // inward
    for (let s = 3; s < len - 3; s += 2.6) {
      const p = [a[0] + ux * s + ix * 0.6, a[1] + uz * s + iz * 0.6];
      line([p, [p[0] + ix * 5, p[1] + iz * 5]], 0.12, '#f0efe9');
    }
    line([[a[0] + ux * 3 + ix * 5.6, a[1] + uz * 3 + iz * 5.6], [b[0] - ux * 3 + ix * 5.6, b[1] - uz * 3 + iz * 5.6]], 0.12, '#f0efe9');
  }
  // the bays along the parking lane, noses to it
  for (let z = 5122; z < 5318; z += 2.6) line([[LANE1 - 0.5, z], [LANE1 - 5.3, z]], 0.12, '#f0efe9');
  wear();
  return c;
}

// those lines as flat strips on the deck, the thin ones fading out far off as every thin line on the ground does
function deckLines(lines) {
  const pos = [], col = [], c = new THREE.Color(), y = DECK + 0.034;
  const strip = (ax, az, bx, bz, w) => {
    const l = Math.hypot(bx - ax, bz - az), nx = (-(bz - az) / l) * (w / 2), nz = ((bx - ax) / l) * (w / 2);
    pos.push(ax - nx, y, az - nz, ax + nx, y, az + nz, bx + nx, y, bz + nz, ax - nx, y, az - nz, bx + nx, y, bz + nz, bx - nx, y, bz - nz);
    for (let i = 0; i < 6; i++) col.push(c.r, c.g, c.b);
  };
  for (const [pts, w, hex, dash] of lines) {
    c.set(hex);
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1], l = Math.hypot(bx - ax, bz - az), on = dash ? dash[0] : l, step = dash ? dash[0] + dash[1] : l;
      const on2 = (s) => inPoly(OUT, ax + ((bx - ax) * s) / l, az + ((bz - az) * s) / l);
      for (let s = 0; s < l - 0.01; s += step) {
        let a = s, e = Math.min(l, s + on);                            // (cut off where the deck ends)
        while (a < e && !on2(a)) a += 0.5;
        while (e > a && !on2(e)) e -= 0.5;
        if (e - a > 0.2) strip(ax + ((bx - ax) * a) / l, az + ((bz - az) * a) / l, ax + ((bx - ax) * e) / l, az + ((bz - az) * e) / l, w);
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, thinFade(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
  m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'airport deck lines';
  return m;
}

// The deck's wear and weather (Martin, 17 Dec 2026: "airport barriers, asphalt and other elemnts need more character"),
// in the deck's own picture at a few pixels a metre (the grain over it is the fine part, `grainOver`): on the forecourt's
// asphalt older and newer stretches, mended patches with their sealed seams, sealed cracks, the dusty edges by the kerbs;
// on the parking deck's concrete damp stains round its joints and pale lime along them; after the lines are painted, the
// wheel paths worn darker through them, the oily middle of each lane, drips in the bays and where cars wait.
// Its own little random (the other pictures keep theirs).
function deckWear(g, X, Z, sx, sz, W, H, much = 1) {
  let s = 90217;
  const r = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  const blot = (x, z, rad, col, a) => {          // a soft round stain, rad in metres
    const px = X(x), pz = Z(z), R = Math.max(1.5, rad * sx), gr = g.createRadialGradient(px, pz, 0, px, pz, R);
    gr.addColorStop(0, `rgba(${col},${a})`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(px - R, pz - R, 2 * R, 2 * R);
  };
  const band = (x0, x1, col, a, z0 = BZ0, z1 = BZ1) => {   // a soft band along z, x0..x1, densest in its middle
    const gr = g.createLinearGradient(X(x0), 0, X(x1), 0);
    gr.addColorStop(0, `rgba(${col},0)`); gr.addColorStop(0.5, `rgba(${col},${a})`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(X(x0), Z(z0), X(x1) - X(x0), Z(z1) - Z(z0));
  };
  const crack = (x, z, len, col, w) => {           // a wandering line, mostly along z
    g.strokeStyle = col; g.lineWidth = Math.max(1, w * sx); g.beginPath(); g.moveTo(X(x), Z(z));
    let a = (r() - 0.5) * 0.9 + (r() < 0.5 ? 0 : Math.PI / 2);
    for (let i = 0, n = Math.ceil(len / 0.8); i < n; i++) { a += (r() - 0.5) * 0.7; x += Math.sin(a) * 0.8; z += Math.cos(a) * 0.8; g.lineTo(X(x), Z(z)); }
    g.stroke();
  };
  // ---- the parking deck's concrete (west of the parking lane)
  for (let z = BZ0 + 4; z < BZ1; z += 8) for (let i = 0; i < 5; i++) blot(BX0 + r() * (LANE1 - BX0), z + (r() - 0.5) * 1.2, 1.2 + r() * 2.6, '55,52,48', 0.12 + r() * 0.1);   // damp at the joints
  for (let i = 0; i < 26; i++) blot(BX0 + r() * (LANE1 - BX0), BZ0 + r() * (BZ1 - BZ0), 4 + r() * 9, r() < 0.6 ? '70,68,62' : '235,232,222', 0.06 + r() * 0.06);   // broad tone
  for (let z = BZ0; z < BZ1; z += 8) { g.fillStyle = 'rgba(240,238,228,0.10)'; g.fillRect(0, Z(z) - 1, X(LANE1), 2.5); }    // lime along the joints
  for (let i = 0; i < 40; i++) crack(BX0 + r() * (LANE1 - BX0), BZ0 + r() * (BZ1 - BZ0), 2 + r() * 6, 'rgba(60,58,54,0.35)', 0.05);
  // ---- the forecourt's asphalt (the parking lane to the walk)
  for (let i = 0; i < 14; i++) {                    // older and newer stretches
    const z0 = BZ0 + r() * (BZ1 - BZ0), L = 10 + r() * 30;
    g.fillStyle = r() < 0.5 ? 'rgba(20,22,26,0.10)' : 'rgba(150,150,150,0.07)';
    g.fillRect(X(LANE1), Z(z0), X(WALK) - X(LANE1), L * sz);
  }
  for (let i = 0; i < 11; i++) {                    // mended patches: a darker oblong across a lane, its seams sealed
    const lanes = [[LANE0, WALK], [LANE1, COVER]], [a, b] = lanes[i % 2], w = 2 + r() * (b - a - 2.5), x0 = a + 0.3 + r() * (b - a - w - 0.6), z0 = BZ0 + 6 + r() * (BZ1 - BZ0 - 18), L = 1.5 + r() * 6;
    g.fillStyle = 'rgba(28,30,34,0.32)'; g.fillRect(X(x0), Z(z0), w * sx, L * sz);
    g.strokeStyle = 'rgba(20,20,22,0.55)'; g.lineWidth = 1; g.strokeRect(X(x0), Z(z0), w * sx, L * sz);
  }
  for (let i = 0; i < 30; i++) {                    // sealed cracks
    const lanes = [[LANE0, WALK], [LANE1, COVER]], [a, b] = lanes[i % 2];
    crack(a + r() * (b - a), BZ0 + r() * (BZ1 - BZ0), 3 + r() * 9, 'rgba(18,18,20,0.45)', 0.06);
  }
  band(WALK - 0.9, WALK + 0.2, '200,196,186', 0.22); band(LANE1 - 0.2, LANE1 + 0.9, '200,196,186', 0.18);   // dust by the kerbs
  band(COVER - 0.9, COVER + 0.2, '200,196,186', 0.16); band(LANE0 - 0.2, LANE0 + 0.9, '200,196,186', 0.16);
  // after the lines: the wheel paths (darker, the paint worn through), the oily middle of each lane, the drips
  return () => {
    for (const c of [(LANE0 + WALK) / 2 - 2.1, (LANE0 + WALK) / 2 + 2.1, (COVER + LANE1) / 2]) {
      for (const d of [-0.85, 0.85]) band(c + d - 0.55, c + d + 0.55, '62,63,68', 0.5 * much);
      band(c - 0.45, c + 0.45, '22,22,26', 0.16);
    }
    for (let z = 5288; z < 5318; z += 6) for (let i = 0; i < 3; i++) blot(WALK - 1.6 + (r() - 0.5), z + 3 + (r() - 0.5) * 2, 0.4 + r() * 0.6, '15,15,18', 0.25 + r() * 0.2);   // the taxis' bays
    for (let z = 5122; z < 5318; z += 2.6) if (r() < 0.7) blot(LANE1 - 1.7 + (r() - 0.5) * 0.6, z + 1.3 + (r() - 0.5) * 0.8, 0.35 + r() * 0.5, '25,24,24', 0.2 + r() * 0.25);   // the parked cars' drips
    for (const [x, z] of [[LANE0 + 2.4, 5319], [WALK - 2.4, 5312], [LANE1 + 2.6, 5321], [LANE1 + 2.6, 5127]]) for (let i = 0; i < 4; i++) blot(x + (r() - 0.5) * 1.6, z + (r() - 0.5) * 3, 0.4 + r() * 0.7, '20,20,24', 0.22);   // where cars wait at the barriers
  };
}

// one bay of the parking house's side: 4 m along, from 38 to 46 m up: the dark floors, the slab edges, the rust slats
const SL_Y0 = 38, SL_H = 8;
function paintSlats(k) {
  const c = canvas(256 * k, 512 * k), g = c.getContext('2d'), W = c.width, H = c.height;
  const sx = W / 4, sy = H / SL_H, Y = (y) => H - (y - SL_Y0) * sy;
  g.fillStyle = '#26231f'; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(255,240,210,0.08)'; g.fillRect(0, Y(41.6), W, (41.6 - 39.4) * sy);    // a lit ceiling inside
  g.fillStyle = '#b5b2aa';
  for (const [y0, y1] of [[38, 38.7], [41.85, 42.25], [44.5, 45.0]]) g.fillRect(0, Y(y1), W, (y1 - y0) * sy);
  const slats = new Path2D();
  // the slats: 10 to a bay, each twisting, so that it shows wide and narrow in turn up the wall (the zigzag of the photos)
  for (let i = 0; i < 10; i++) {
    const x = (i + 0.5) * 0.4, ph = (i / 10) * 2;
    const tone = ['#8e4a2b', '#9a5430', '#874527', '#a0592f'][i % 4];
    g.fillStyle = tone;
    const one = new Path2D();
    const n = 24, ys = [];
    for (let j = 0; j <= n; j++) ys.push(38.7 + ((46 - 38.7) * j) / n);
    const w = (y) => { const t = ((y - 38.7) / 3.65 + ph) % 2; return 0.05 + 0.15 * (t < 1 ? t : 2 - t); };
    ys.forEach((y, j) => (j ? one.lineTo((x - w(y)) * sx, Y(y)) : one.moveTo((x - w(y)) * sx, Y(y))));
    for (let j = n; j >= 0; j--) one.lineTo((x + w(ys[j])) * sx, Y(ys[j]));
    one.closePath(); g.fill(one); slats.addPath(one);
    g.fillStyle = 'rgba(0,0,0,0.25)';
    g.fillRect((x + 0.01) * sx, Y(46), 0.02 * sx, (46 - 38.7) * sy);
  }
  // weathering (17 Dec 2026): each slat's rust deeper towards its foot and paler where the rain washes its top, bloom in
  // patches; the slab edges' pale top and dark underside, grime run down from each edge and the parapet
  let s = 5501;
  const r = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  const vgrad = (y0, y1, a0, a1, col) => { const gr = g.createLinearGradient(0, Y(y1), 0, Y(y0)); gr.addColorStop(0, `rgba(${col},${a1})`); gr.addColorStop(1, `rgba(${col},${a0})`); return gr; };
  g.save(); g.clip(slats);
  g.fillStyle = vgrad(38.7, 46, 0.28, 0, '40,16,8'); g.fillRect(0, Y(46), W, (46 - 38.7) * sy);
  g.fillStyle = vgrad(44.6, 46, 0, 0.16, '230,190,150'); g.fillRect(0, Y(46), W, (46 - 44.6) * sy);
  for (let i = 0; i < 26; i++) {
    const x = r() * 4, y = 38.7 + r() * 7.3, R = (0.2 + r() * 0.6) * sx, gr = g.createRadialGradient(x * sx, Y(y), 0, x * sx, Y(y), R);
    const col = r() < 0.5 ? '70,28,12' : '196,120,70';
    gr.addColorStop(0, `rgba(${col},0.3)`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(x * sx - R, Y(y) - R, 2 * R, 2 * R);
  }
  g.restore();
  for (const [y0, y1] of [[38, 38.7], [41.85, 42.25], [44.5, 45.0]]) {
    g.fillStyle = 'rgba(245,242,232,0.35)'; g.fillRect(0, Y(y1), W, Math.max(1, 0.05 * sy));
    g.fillStyle = 'rgba(30,28,26,0.45)'; g.fillRect(0, Y(y0) - Math.max(1, 0.05 * sy), W, Math.max(1, 0.05 * sy));
    for (let i = 0; i < 9; i++) {            // streaks down the slab's face from its top
      const x = r() * W, w = (0.04 + r() * 0.12) * sx, h = (y1 - y0) * (0.4 + r() * 0.6);
      g.fillStyle = vgrad(y1 - h, y1, 0, 0.22, '60,56,50'); g.fillRect(x, Y(y1), w, h * sy);
    }
  }
  return c;
}

// the letters by the road and the three flags (Estonia, the EU, Ukraine), on one small picture
function paintSign(k) {
  const c = canvas(512 * k, 128 * k), g = c.getContext('2d'), W = c.width, H = c.height;
  g.clearRect(0, 0, W, H);
  g.fillStyle = '#eef0f2'; g.textBaseline = 'middle'; g.textAlign = 'left';
  g.font = `400 ${H * 0.42}px "Helvetica Neue", Arial, sans-serif`;
  const t = 'Tallinna Lennujaam', m = g.measureText(t).width;
  g.save(); g.translate(W * 0.02, H * 0.26); g.scale((W * 0.8) / m, 1); g.fillText(t, 0, 0); g.restore();
  // the swallow over the end
  g.fillStyle = '#ffffff'; g.beginPath();
  g.moveTo(W * 0.84, H * 0.30); g.quadraticCurveTo(W * 0.9, H * 0.02, W * 0.99, H * 0.05); g.quadraticCurveTo(W * 0.92, H * 0.14, W * 0.9, H * 0.3);
  g.quadraticCurveTo(W * 0.95, H * 0.42, W * 0.98, H * 0.5); g.quadraticCurveTo(W * 0.9, H * 0.42, W * 0.84, H * 0.30); g.fill();
  // the flags, each 96 x 64 px of 512 x 128, in the lower half
  const fy = H * 0.5, fh = H * 0.5, fw = W * 0.1875;
  const band = (x, cols) => cols.forEach((col, i) => { g.fillStyle = col; g.fillRect(x, fy + (i * fh) / cols.length, fw, fh / cols.length + 1); });
  band(0, ['#0072ce', '#000000', '#ffffff']);
  g.fillStyle = '#003399'; g.fillRect(fw, fy, fw, fh);
  g.fillStyle = '#ffcc00';
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; g.beginPath(); g.arc(fw * 1.5 + Math.cos(a) * fh * 0.3, fy + fh / 2 + Math.sin(a) * fh * 0.3, Math.max(1, fh * 0.04), 0, 7); g.fill(); }
  band(fw * 2, ['#0057b7', '#ffd700']);
  return c;
}

// ---------------------------------------------------------------- the Concordes
// The body in the aircraft's own frame: x from the nose back (61.66 m), y up from the ground, z to its right.
// the nose (Martin, 1 Dec: "more prominent and tilt down"): a long fine needle from x 0 to 13, hinged at 9.6 and drooped
// 15 degrees, a little past the real one's 12.5, so it reads from the road
const CL = 61.66, NOSE = 13, HINGE = 9.6, DROOP = 15 * deg;
const rOf = (x) => {
  if (x < NOSE) { const t = x / NOSE; return 0.05 + 1.39 * Math.pow(1 - Math.pow(1 - t, 1.7), 1.05); }
  if (x < 45) return 1.44;
  const t = (x - 45) / (CL - 45); return 1.44 - (1.44 - 0.32) * Math.pow(t, 1.3);
};
const cyOf = (x) => 4.25 + (30 - x) * 0.012;                     // the body's middle, the nose a little up
// drooped nose: a point ahead of the hinge (at the body's underside) turned down about it
function droop(x, y) {
  if (x >= HINGE) return [x, y];
  const hx = HINGE, hy = cyOf(HINGE) - rOf(HINGE) * 1.12, dx = x - hx, dy = y - hy, c = Math.cos(DROOP), s = Math.sin(DROOP);
  return [hx + dx * c - dy * s, hy + dx * s + dy * c];
}
// the picture: rows 0..176 the first one's body (round from the top, the left side first), 176..352 the second's,
// 352..512 the fins (the first's left half, the second's right half); flipY off, so v runs down the picture.
// Both in Estonian Air's colours (Martin, 1 Dec 2026: "change both of the liveries to the now defunct ESTONIAN AIR"):
// a white body with ESTONIAN AIR in bold blue capitals, the blue fin with the swallow, the national bird, in white,
// the flag by the registration. Painted from the airline's blue and white and its swallow (no photo to hand).
const RB0 = { ee1: 0, ee2: 176 / 512 }, RBH = 176 / 512, FIN_V0 = 352 / 512;
const EE_BLUE = '#0b5fb4', EE_INK = '#0d3f86';
function paintPlanes(k) {
  const c = canvas(1024 * k, 512 * k), g = c.getContext('2d'), W = c.width, H = c.height, ux = W / CL;
  const rowH = (176 / 512) * H;
  for (const air of ['ee1', 'ee2']) {
    const y0 = RB0[air] * H, V = (th) => y0 + (th / (2 * Math.PI)) * rowH;      // th 0 at the top, pi/2 the right side
    g.fillStyle = '#f5f5f3'; g.fillRect(0, y0, W, rowH);
    g.fillStyle = 'rgba(0,0,0,0.05)'; g.fillRect(0, V(Math.PI * 0.8), W, V(Math.PI * 1.2) - V(Math.PI * 0.8));     // the belly in shade
    g.fillStyle = '#3a3c40'; g.fillRect(0, y0, 0.7 * ux, rowH);                                                  // the probe at the nose's tip
    for (const side of [1, -1]) {
      const mid = side > 0 ? Math.PI / 2 : Math.PI * 1.5, up = (a) => mid - side * a;      // up the side from its middle
      const span = (x0, x1, a0, a1, col) => { g.fillStyle = col; g.fillRect(x0 * ux, Math.min(V(up(a0)), V(up(a1))), (x1 - x0) * ux, Math.abs(V(up(a0)) - V(up(a1)))); };
      // a thin blue line under the windows, nose to tail
      span(12.2, 57, -0.02, -0.09, EE_BLUE);
      // the windows
      g.fillStyle = '#1f2833';
      for (let x = 13; x < 47; x += 0.52) g.fillRect(x * ux, Math.min(V(up(0.34)), V(up(0.22))), 0.24 * ux, Math.abs(V(up(0.34)) - V(up(0.22))));
      // the doors
      g.strokeStyle = '#9a9c9f'; g.lineWidth = Math.max(1, ux * 0.06);
      for (const x of [12.0, 27.5, 46.5]) g.strokeRect(x * ux, Math.min(V(up(0.55)), V(up(-0.35))), 0.75 * ux, Math.abs(V(up(0.55)) - V(up(-0.35))));
      // the cockpit's windscreen just behind the nose's hinge
      g.fillStyle = '#1b2026'; g.fillRect((HINGE + 0.1) * ux, Math.min(V(up(1.05)), V(up(0.55))), 1.6 * ux, Math.abs(V(up(1.05)) - V(up(0.55))));
      const words = (t, x0, x1, a0, a1, col, font = '700') => {
        const yA = V(up(a0)), yB = V(up(a1)), h = Math.abs(yB - yA), yc = (yA + yB) / 2;
        g.save(); g.fillStyle = col; g.font = `${font} ${h}px Arial, sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'left';
        const m = g.measureText(t).width;
        g.translate(side > 0 ? x0 * ux : x1 * ux, yc);
        if (side < 0) g.rotate(Math.PI);                       // the other side: turned round, so it reads the right way there too
        g.scale(((x1 - x0) * ux) / m, 1); g.fillText(t, 0, 0); g.restore();
      };
      words('ESTONIAN AIR', 15, 31, 1.0, 0.5, EE_INK, '900');
      words(air === 'ee1' ? 'ES-SST' : 'ES-SSC', 51.5, 55.0, 0.62, 0.42, '#30343a', '600');
      // the flag ahead of the registration: blue, black, white
      span(48.4, 50.6, 0.66, 0.59, '#0072ce'); span(48.4, 50.6, 0.59, 0.52, '#000000'); span(48.4, 50.6, 0.52, 0.45, '#ffffff');
      g.strokeStyle = '#b8babd'; g.lineWidth = 1; g.strokeRect(48.4 * ux, Math.min(V(up(0.66)), V(up(0.45))), 2.2 * ux, Math.abs(V(up(0.66)) - V(up(0.45))));
    }
  }
  // the fins: u along the fin's 13 m (x 47.5..60.5), v down from its top 7 m over the body. Blue, a white swallow in
  // flight seen from the side, flying forward and up (the other face shows it mirrored, flying the other way)
  const fy0 = FIN_V0 * H, fh = H - fy0, fw = W / 2;
  for (const u of [0, fw]) {
    g.fillStyle = EE_BLUE; g.fillRect(u, fy0, fw, fh);
    g.fillStyle = 'rgba(255,255,255,0.08)'; g.fillRect(u, H - fh * 0.12, fw, fh * 0.12);
    const cx = u + fw * 0.64, cy = fy0 + fh * 0.5, s = fh * 0.3, P = (x, y) => [cx + x * s, cy + y * s];
    g.fillStyle = '#ffffff'; g.beginPath();
    g.moveTo(...P(-1.0, -0.5));                                                             // the beak
    g.quadraticCurveTo(...P(-0.8, -0.62), ...P(-0.45, -0.38));                             // the crown to the shoulder
    g.quadraticCurveTo(...P(0.1, -0.85), ...P(0.75, -1.15));                               // the near wing's leading edge, up and back
    g.quadraticCurveTo(...P(0.35, -0.55), ...P(0.1, -0.12));                               // its trailing edge
    g.quadraticCurveTo(...P(0.45, 0.05), ...P(0.7, 0.12));                                 // the back
    g.lineTo(...P(1.45, -0.02));                                                           // the tail's upper streamer
    g.lineTo(...P(0.88, 0.3));                                                             // the fork
    g.lineTo(...P(1.35, 0.6));                                                             // the lower streamer
    g.quadraticCurveTo(...P(0.7, 0.42), ...P(0.25, 0.3));                                  // under the tail
    g.quadraticCurveTo(...P(0.35, 0.6), ...P(0.4, 0.85));                                  // the far wing, down and back
    g.quadraticCurveTo(...P(0.05, 0.45), ...P(-0.2, 0.18));
    g.quadraticCurveTo(...P(-0.6, 0.12), ...P(-0.82, -0.18));                              // the belly and the throat
    g.closePath(); g.fill();
    g.fillStyle = EE_BLUE; g.beginPath(); g.arc(...P(-0.72, -0.42), s * 0.045, 0, Math.PI * 2); g.fill();     // the eye
  }
  return c;
}

// one Concorde's body and fin: textured triangles in the world, into pos/uv arrays
function planeBody(place, air, pos, uv) {
  const N = 18, xs = [];
  for (let x = 0; x <= CL + 1e-6; x += x < NOSE + 1 ? 0.6 : x > 46 ? 1.2 : 2.5) xs.push(Math.min(x, CL));
  if (xs[xs.length - 1] < CL) xs.push(CL);
  const v0 = RB0[air];
  const ring = (x) => {
    const r = rOf(x), cy = cyOf(x), out = [];
    for (let j = 0; j <= N; j++) {
      const th = (j / N) * Math.PI * 2, [px, py] = droop(x, cy + Math.cos(th) * r * 1.12);
      out.push([px, py, Math.sin(th) * r, x / CL, v0 + (j / N) * RBH]);
    }
    return out;
  };
  let prev = ring(xs[0]);
  for (let i = 1; i < xs.length; i++) {
    const cur = ring(xs[i]);
    for (let j = 0; j < N; j++) {
      const a = prev[j], b = prev[j + 1], c = cur[j], d = cur[j + 1];
      for (const q of [a, c, b, b, c, d]) { pos.push(...place(q[0], q[1], q[2])); uv.push(q[3], q[4]); }
    }
    prev = cur;
  }
  // the end of the tail cone
  const end = prev, cx = place(CL, cyOf(CL), 0);
  for (let j = 0; j < N; j++) { for (const q of [end[j], end[j + 1]]) { pos.push(...place(q[0], q[1], q[2])); uv.push(0.99, v0 + 0.02); } pos.push(...cx); uv.push(0.99, v0 + 0.02); }
  // the fin, both faces: from the body's top up 6.6 m
  const u0 = air === 'ee1' ? 0 : 0.5, FX0 = 47.5, FX1 = 60.5, FH = 7.0;
  const top = (x) => cyOf(x) + rOf(x) * 1.12 - 0.15;
  const fin = [[47.5, 0], [56.8, 6.6], [59.4, 6.6], [60.6, 0.9], [60.4, 0]];
  const fp = fin.map(([x, h]) => { const y = top(Math.min(x, CL - 0.5)) + h; return [x, y, x, h]; });
  const tri = [[0, 1, 2], [0, 2, 3], [0, 3, 4]];
  for (const side of [0.12, -0.12]) for (const t of (side > 0 ? tri : tri.map((q) => [q[0], q[2], q[1]]))) for (const i of t) {
    const [x, y, fx, fh] = fp[i];
    pos.push(...place(x, y, side)); uv.push(u0 + ((fx - FX0) / (FX1 - FX0)) * 0.5, FIN_V0 + (1 - fh / FH) * (1 - FIN_V0));
  }
}

// wing, nacelles and the gear in plain colours, into the parts
function planeParts(p, place, yaw, geos, solids, wx, wz) {
  const keep = (g) => (geos.push(g), g);
  const W = [[17, 1.3], [22, 1.8], [27, 2.6], [32, 3.9], [37, 5.7], [41, 7.9], [45, 10.3], [48.5, 12.2], [50.8, 12.8], [53.6, 12.8], [55.0, 8.0], [56.0, 1.3]];
  const sh = new THREE.Shape();
  W.forEach(([x, s], i) => (i ? sh.lineTo(x, s) : sh.moveTo(x, s)));
  for (let i = W.length - 1; i >= 0; i--) sh.lineTo(W[i][0], -W[i][1]);
  const wy = cyOf(36) - 1.15;
  const wing = keep(new THREE.ExtrudeGeometry(sh, { depth: 0.34, bevelEnabled: false, curveSegments: 1 }).rotateX(Math.PI / 2));   // (shape y to z; it lies at y -0.34..0)
  const at = place(0, 0, 0);
  p.add(wing, COL.plane, at[0], at[1] + wy, at[2], yaw);
  const box = (lx, ly, lz, w, h, d, hex) => { const q = place(lx, ly, lz); p.box(w, h, d, hex, q[0], q[1], q[2], yaw); };
  // the nacelles: two engines side by side in each box under the wing (Martin, 1 Dec: "detail the engine a bit more"):
  // the raked intakes split down the middle with their lower lip ahead, the dark ramps inside, the round nozzles at the
  // back with the eyelid reversers over and under each, the fairing between them
  const nozzle = keep(new THREE.CylinderGeometry(0.6, 0.66, 1.5, 14).rotateZ(Math.PI / 2));
  const hole = keep(new THREE.CylinderGeometry(0.47, 0.47, 0.08, 14).rotateZ(Math.PI / 2));
  for (const s of [-4.9, 4.9]) {
    const ny = wy - 0.34 - 0.78;
    box(48.8, ny, s, 12.4, 1.5, 3.0, COL.nacelle);                        // the body, x 42.6..55
    box(48.8, ny - 0.77, s, 11.8, 0.05, 2.9, COL.planeU);                  // the heat shield underneath
    // the intakes: the box of each mouth from x 40.8 (lower lip) to 42.6
    box(41.7, ny - 0.69, s, 1.8, 0.12, 3.0, COL.nacelle);                  // the lower lip, ahead of the top
    for (const dz of [-1.44, 0, 1.44]) box(42.05, ny + 0.02, s + dz, 1.1, 1.42, dz ? 0.12 : 0.1, COL.nacelle);   // the side walls and the splitter
    box(41.5, ny - 0.62, s, 0.22, 0.06, 2.95, COL.leg);                    // the lip's edge
    for (const dz of [-0.73, 0.73]) {
      box(42.5, ny + 0.02, s + dz, 0.12, 1.3, 1.3, COL.intake);            // the mouth, dark
      box(42.2, ny + 0.5, s + dz, 0.7, 0.3, 1.3, 0x4a4c50);                // the ramp sloping down inside it
    }
    // the back: two nozzles, the eyelids over and under each, the fairing between
    for (const dz of [-0.75, 0.75]) {
      const q = place(55.7, ny - 0.05, s + dz); p.add(nozzle, 0x8d9096, q[0], q[1], q[2], yaw);
      const h = place(56.46, ny - 0.05, s + dz); p.add(hole, 0x232427, h[0], h[1], h[2], yaw);
      for (const dy of [0.62, -0.68]) box(56.7, ny - 0.05 + dy, s + dz, 0.8, 0.1, 1.25, 0x6c6f74);
    }
    box(55.6, ny - 0.05, s, 1.2, 1.2, 0.2, COL.nacelle);
    const q = place(48.5, 0, s);
    solids.push({ x: q[0], z: q[2], yaw, hx: 7.3, hz: 1.5, tall: ny + 0.75 });
  }
  // the gear: the long legs under the wing, four wheels each, the nose leg; the little tail wheel
  const wheel = keep(new THREE.CylinderGeometry(0.6, 0.6, 0.36, 12).rotateX(Math.PI / 2));
  const small = keep(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 10).rotateX(Math.PI / 2));
  for (const s of [-3.85, 3.85]) {
    box(35.8, (wy - 0.3) / 2 + 0.55, s, 0.32, wy - 0.3 - 0.6, 0.32, COL.leg);
    box(35.8, 0.62, s, 1.8, 0.16, 0.3, COL.leg);
    for (const dx of [-0.8, 0.8]) for (const dz of [-0.36, 0.36]) { const q = place(35.8 + dx, 0.6, s + dz); p.add(wheel, COL.tyre, q[0], q[1], q[2], yaw); }
    const q = place(35.8, 0, s); solids.push({ x: q[0], z: q[2], yaw, hx: 1.5, hz: 0.6, tall: 2.5 });
  }
  const belly = cyOf(13) - rOf(13) * 1.12;
  box(13, belly / 2 + 0.3, 0, 0.26, belly - 0.4, 0.26, COL.leg);
  for (const dz of [-0.3, 0.3]) { const q = place(13, 0.42, dz); p.add(small, COL.tyre, q[0], q[1], q[2], yaw); }
  { const q = place(13, 0, 0); solids.push({ x: q[0], z: q[2], yaw, hx: 0.5, hz: 0.5, tall: 2.5 }); }
}

// ---------------------------------------------------------------- the apron's markings
// 7-segment digits of quads: segments a..g of a 1 x 2 cell
const SEG = { a: [0, 0, 1, 0.16], b: [0.84, 0, 1, 1], c: [0.84, 1, 1, 2], d: [0, 1.84, 1, 2], e: [0, 1, 0.16, 2], f: [0, 0, 0.16, 1], g: [0, 0.92, 1, 1.08] };
const DIG = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abfgcd'];

// the ramps' asphalt across a strip d0..d1 (metres from the ramp's line): where its quads are cut, so that the wheel paths
// of its lanes (3.5 m or so each) and its dusty edges have corners of their own, and how light each place is along s
function rampPaths(d0, d1) {
  const n = Math.max(1, Math.round((d1 - d0) / 3.5)), lw = (d1 - d0) / n, out = [];
  for (let i = 0; i < n; i++) { const c = d0 + lw * (i + 0.5); out.push(c - 0.85, c + 0.85); }
  return out;
}
function rampCut(d0, d1) {
  const cut = [d0, d0 + 0.45, d1 - 0.45, d1];
  const ps = rampPaths(d0, d1);
  for (const q of ps) cut.push(q - 0.6, q, q + 0.6);
  for (let i = 0; i < ps.length; i += 2) cut.push((ps[i] + ps[i + 1]) / 2);
  return [...new Set(cut.filter((d) => d >= d0 && d <= d1).map((d) => Math.round(d * 100) / 100))].sort((a, b) => a - b);
}
function rampTone(d0, d1, d, s, id) {
  let f = 1;
  const ps = rampPaths(d0, d1);
  for (let i = 0; i < ps.length; i += 2) if (Math.abs(d - (ps[i] + ps[i + 1]) / 2) < 0.3) f = 0.9;   // a lane's oily middle
  for (const q of ps) if (Math.abs(d - q) < 0.3) f = 0.78;                           // the wheel paths, darker and smoother
  if (d - d0 < 0.3 || d1 - d < 0.3) f = 1.2;                                        // dust by the walls
  const along = Math.sin(s * 0.11 + id) * 0.06 + Math.sin(s * 0.037 + id * 2.3) * 0.07;   // older and newer stretches
  return f * (1 + along);
}

export function createAirport(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  const deck = airportDeck(world), footAt = deck.footAt;

  // ---------------------------------------------------------------- the drawing
  function* build() {
    const k = paintScale();
    const p = new Parts(), pm = new Parts(), geos = [], solids = [];     // p: concrete and stone, pm: painted steel, glass, the planes' parts
    const keep = (gm) => (geos.push(gm), gm);
    const gy = (x, z) => world.heightAt(x, z);
    // plain triangles with a colour each (ramps, kerbs, the island, markings)
    const flat = { pos: [], col: [] }, marks = { pos: [], col: [] }, road = { pos: [], col: [] };
    const c3 = new THREE.Color();
    const tri = (o, pts, hex) => { c3.setHex(hex); for (const q of pts) { o.pos.push(q[0], q[1], q[2]); o.col.push(c3.r, c3.g, c3.b); } };
    const quad = (o, a, b, c, d, hex) => tri(o, [a, b, c, a, c, d], hex);
    // a quad with a colour at each corner ([r, g, b] in the colour's own space, as Color.setHex gives them)
    const quadC = (o, a, b, c, d, ca, cb, cc, cd) => { for (const [q, k] of [[a, ca], [b, cb], [c, cc], [a, ca], [c, cc], [d, cd]]) { o.pos.push(q[0], q[1], q[2]); o.col.push(k[0], k[1], k[2]); } };
    const rgb = (hex, f = 1) => { c3.setHex(hex); return [c3.r * f, c3.g * f, c3.b * f]; };
    const hash = (a) => { const v = Math.sin(a * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };

    // ---- what Blender made of the place (TLN_PREVIEW): then none of its own front, slats, towers and covered walk
    const fine = TLN_PREVIEW && (yield* layAirport(group, { shadows, touch: !shadows, solids }));

    // ---- the terminal's front
    const frontT = fine ? null : texOf(paintFront(k));
    if (frontT) {
      const geo = new THREE.BufferGeometry();
      const P = [[FACE, DECK, FZ0], [FACE, DECK, FZ1], [FACE, FTOP, FZ1], [FACE, FTOP, FZ0]];
      geo.setAttribute('position', new THREE.Float32BufferAttribute([...P[0], ...P[1], ...P[2], ...P[0], ...P[2], ...P[3]], 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: frontT, side: THREE.DoubleSide }));
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    if (frontT) jobs.upload(frontT);
    yield;

    // ---- the deck's top
    const lines = fine ? [] : null, deckC = paintDeck(k, lines), deckT = texOf(deckC);
    yield;
    if (lines) group.add(deckLines(lines));
    {
      const ring = AREA > 0 ? OUT.slice() : OUT.slice().reverse();
      const v2 = ring.map(([x, z]) => new THREE.Vector2(x, z));
      const faces = THREE.ShapeUtils.triangulateShape(v2, []);
      const pos = [], uv = [];
      for (const f of faces) for (const i of [f[0], f[2], f[1]]) {
        const [x, z] = ring[i];
        pos.push(x, DECK + 0.02, z); uv.push((x - BX0) / (BX1 - BX0), 1 - (z - BZ0) / (BZ1 - BZ0));
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, grainOver(new THREE.MeshLambertMaterial({ map: deckT, side: THREE.DoubleSide }), 'stone', (BX1 - BX0) / 1.2, (BZ1 - BZ0) / 1.2));
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    jobs.upload(deckT);
    yield;

    // ---- the parking house's sides: the slats on their dark floors, from the ground to the parapet's top
    const slatT = fine ? null : texOf(paintSlats(k), { repeat: true });
    if (slatT) {
      const pos = [], uv = [], sgn = AREA > 0 ? 1 : -1;
      for (let i = 0; i < OUT.length; i++) {
        const a = OUT[i], b = OUT[(i + 1) % OUT.length], len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(len / 4));
        const ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len, ox = uz * sgn * 0.04, oz = -ux * sgn * 0.04;    // a hair outside
        for (let j = 0; j < n; j++) {
          const s0 = (len * j) / n, s1 = (len * (j + 1)) / n;
          const p0 = [a[0] + ux * s0 + ox, a[1] + uz * s0 + oz], p1 = [a[0] + ux * s1 + ox, a[1] + uz * s1 + oz];
          if (edgeKind((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2) !== 'wall') continue;
          const g0 = gy(...p0) - 0.4, g1 = gy(...p1) - 0.4, top = DECK + 1.15, u0 = (i * 7.3 + s0) / 4, u1 = (i * 7.3 + s1) / 4;
          const v = (y) => (y - SL_Y0) / SL_H;
          pos.push(p0[0], g0, p0[1], p1[0], g1, p1[1], p1[0], top, p1[1], p0[0], g0, p0[1], p1[0], top, p1[1], p0[0], top, p0[1]);
          uv.push(u0, v(g0), u1, v(g1), u1, v(top), u0, v(g0), u1, v(top), u0, v(top));
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: slatT, side: THREE.DoubleSide }));
      m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      // the parapet's concrete cap
      for (let i = 0; i < OUT.length; i++) {
        const a = OUT[i], b = OUT[(i + 1) % OUT.length], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (len < 0.3 || edgeKind(mx, mz) !== 'wall') continue;
        p.box(len + 0.2, 0.12, 0.3, COL.conc, mx, DECK + 1.2, mz, Math.atan2(-(b[1] - a[1]), b[0] - a[0]));
      }
    }
    yield 'frame';
    if (slatT) jobs.upload(slatT);
    yield;

    // ---- on the deck: the stair towers at the wings' ends, the covered walk, the barriers, the bollards
    if (!fine) for (const [x, z] of [[-2764, 5178], [-2744, 5211], [-2724, 5242], [-2704, 5274], [-2690, 5303]]) {
      p.box(5.2, 4.2, 4.4, COL.tower, x, DECK + 2.1, z, -30 * deg);
      p.box(5.5, 0.25, 4.7, COL.concD, x, DECK + 4.3, z, -30 * deg);
      const ox = Math.cos(-30 * deg) * 2.62, oz = -Math.sin(-30 * deg) * 2.62;
      p.box(0.1, 2.2, 1.2, 0x3b4a58, x + ox, DECK + 1.1, z + oz, -30 * deg);
      solids.push({ x, z, yaw: -30 * deg, hx: 2.6, hz: 2.2, tall: 4.4 });
    }
    if (!fine) {
      const cx = (ISLE + COVER) / 2, w = ISLE - COVER + 0.8, L = COV_Z1 - COV_Z0, cz = (COV_Z0 + COV_Z1) / 2;
      pm.box(w, 0.35, L, COL.under, cx, DECK + 3.25, cz);                       // the roof, its dark underside
      pm.box(w - 0.4, 0.3, L - 0.4, COL.roofG, cx, DECK + 3.55, cz);
      for (const x of [COVER - 0.42, ISLE + 0.42]) pm.box(0.14, 1.0, L + 0.3, COL.orange, x, DECK + 3.45, cz);       // its orange edges
      for (const z of [COV_Z0 - 0.42, COV_Z1 + 0.42]) pm.box(w + 0.3, 1.0, 0.14, COL.orange, cx, DECK + 3.45, z);
      for (let z = COV_Z0 + 2; z < COV_Z1; z += 8.4) for (const x of [COVER + 0.6, ISLE - 0.6]) {
        pm.box(0.28, 3.1, 0.28, COL.post, x, DECK + 1.55, z);
        solids.push({ x, z, yaw: 0, hx: 0.2, hz: 0.2, tall: 3 });
      }
      // glass screens along its west side, open at the crossings
      for (let z = COV_Z0 + 1; z < COV_Z1 - 1; z += 8.4) if (!GAPS.some((q) => Math.abs(q - (z + 4.2)) < 5)) pm.box(0.08, 2.4, 8.0, 0x51606b, COVER + 0.6, DECK + 1.3, z + 4.2);
    }
    // the barriers at the way in from the south ramp, and at the parking lane
    const barrier = (x, z, armLen, dir) => {
      pm.box(0.5, 1.25, 0.6, 0x5f646b, x, DECK + 0.62, z); pm.box(0.52, 0.12, 0.62, 0xd9b51c, x, DECK + 1.3, z);
      pm.box(0.54, 0.14, 0.64, 0x3f4247, x, DECK + 0.07, z);                                   // its foot, dark with the road's grime
      pm.box(0.04, 0.32, 0.22, 0x2a2d31, x + dir * 0.27, DECK + 1.0, z);                       // the reader's hood on the lane's side
      pm.box(0.02, 0.6, 0.4, 0x6d737b, x - dir * 0.26, DECK + 0.6, z);                         // the service door's panel
      for (let i = 0; i < 8; i++) pm.box(armLen / 8, 0.1, 0.08, i % 2 ? COL.red : COL.white, x + dir * (0.3 + (armLen / 8) * (i + 0.5)), DECK + 1.05, z);
      pm.box(0.12, 0.06, 0.1, 0x2c2f35, x + dir * (0.3 + armLen), DECK + 1.05, z);                // the arm's end cap
      pm.box(0.06, 0.9, 0.06, 0x8a9097, x + dir * (0.3 + armLen - 0.1), DECK + 0.5, z);          // the rest post it lies on
      solids.push({ x, z, yaw: 0, hx: 0.3, hz: 0.35, tall: 1.4 });
    };
    barrier(LANE0 + 0.4, 5316, 3.8, 1); barrier(WALK - 0.6, 5309, 3.6, -1);
    barrier(LANE1 + 0.5, 5318, 4.2, 1); barrier(LANE1 + 0.5, 5124, 4.2, 1);
    // the bollards: black with a white band, a scuffed foot ring and cap, each turned a touch its own way
    for (let z = 5300; z < 5322; z += 2.2) for (const x of [LANE0 - 0.2, ISLE + 0.1]) {
      const t = (hash(x * 0.7 + z) - 0.5) * 0.14;
      pm.box(0.16, 0.9, 0.16, COL.black, x, DECK + 0.45, z, t); pm.box(0.17, 0.12, 0.17, COL.white, x, DECK + 0.75, z, t);
      pm.box(0.19, 0.05, 0.19, 0x55585d, x, DECK + 0.03, z, t); pm.box(0.165, 0.03, 0.165, 0x6a6d72, x, DECK + 0.91, z, t);
    }
    if (jobs.late()) yield;

    // ---- the ramps: the top (lanes and the walk), the walls down to the ground, the railing, the guard rail
    for (const r of RAMPS) {
      const f0 = footAt(r, 0) ?? gy(r.pts[0][0], r.pts[0][1]);
      const step = 2, n = Math.ceil(r.len / step);
      for (let i = 0; i < n; i++) {
        const sa = (r.len * i) / n, sb = (r.len * (i + 1)) / n, A = along(r, sa), B = along(r, sb);
        const yA = (d) => (r.id === 'north' ? rampY(r, sa, footAt(r, d) ?? f0) : rampY(r, sa, f0)), yB = (d) => (r.id === 'north' ? rampY(r, sb, footAt(r, d) ?? f0) : rampY(r, sb, f0));
        const P = (S, s, d, y) => [S.x + S.nx * d, y + 0.03, S.z + S.nz * d];
        const strips = r.walk ? [[-r.wl, r.wr - r.walk, COL.asphalt, 0], [r.wr - r.walk, r.wr, COL.pavers, 0.15]] : [[-r.wl, -4.3, COL.asphalt, 0], [-4.3, 4.3, COL.asphalt, 0], [4.3, r.wr, COL.asphalt, 0]];
        for (const [d0, d1, hex, up] of strips) {
          if (hex !== COL.asphalt) { const ka = rgb(hex, 0.96 + 0.08 * hash(sa * 0.31 + r.len)), kb = rgb(hex, 0.96 + 0.08 * hash(sb * 0.31 + r.len)); quadC(road, P(A, sa, d0, yA(d0) + up), P(A, sa, d1, yA(d1) + up), P(B, sb, d1, yB(d1) + up), P(B, sb, d0, yB(d0) + up), ka, ka, kb, kb); continue; }
          // the asphalt across the strip: its lanes' wheel paths darker, the dusty edges paler, older and newer stretches along
          const ds = rampCut(d0, d1);
          for (let j = 0; j + 1 < ds.length; j++) {
            const e0 = ds[j], e1 = ds[j + 1];
            quadC(road, P(A, sa, e0, yA(e0)), P(A, sa, e1, yA(e1)), P(B, sb, e1, yB(e1)), P(B, sb, e0, yB(e0)),
              rgb(hex, rampTone(d0, d1, e0, sa, r.len)), rgb(hex, rampTone(d0, d1, e1, sa, r.len)), rgb(hex, rampTone(d0, d1, e1, sb, r.len)), rgb(hex, rampTone(d0, d1, e0, sb, r.len)));
          }
        }
        // the edge lines and the walk's kerb
        for (const d of r.walk ? [-r.wl + 0.35] : [-r.wl + 0.35, r.wr - 0.35]) quad(flat, P(A, sa, d - 0.08, yA(d) + 0.015), P(A, sa, d + 0.08, yA(d) + 0.015), P(B, sb, d + 0.08, yB(d) + 0.015), P(B, sb, d - 0.08, yB(d) + 0.015), COL.white);
        if (r.walk) { const d = r.wr - r.walk; quad(flat, P(A, sa, d, yA(d)), P(A, sa, d, yA(d) + 0.15), P(B, sb, d, yB(d) + 0.15), P(B, sb, d, yB(d)), COL.kerb); }
        if (r.id === 'south' && i % 3 === 1) { const d = (r.wr - r.walk - r.wl) / 2; quad(flat, P(A, sa, d - 0.07, yA(d) + 0.015), P(A, sa, d + 0.07, yA(d) + 0.015), P(B, sb, d + 0.07, yB(d) + 0.015), P(B, sb, d - 0.07, yB(d) + 0.015), COL.white); }
        // the sides: concrete down to the ground, a parapet on the west side where it is up, the railing on the east
        for (const [side, w] of [[-1, r.wl], [1, r.wr]]) {
          const d = side * w, a = P(A, sa, d, yA(d)), b = P(B, sb, d, yB(d)), ga = gy(a[0], a[2]) - 0.3, gb = gy(b[0], b[2]) - 0.3;
          if (Math.max(a[1], b[1]) - Math.max(ga, gb) < 0.35) continue;
          const lip = side < 0 || r.id === 'north' ? 0.9 : 0.2;
          // the walls darker at their foot, where the road's spray and the ground's damp reach, paler under the lip
          const foot = rgb(COL.conc, 0.7), head = rgb(COL.conc, 1.04);
          quadC(flat, [a[0], ga, a[2]], [b[0], gb, b[2]], [b[0], b[1] + lip, b[2]], [a[0], a[1] + lip, a[2]], foot, foot, head, head);
          const ia = P(A, sa, d - side * 0.25, yA(d)), ib = P(B, sb, d - side * 0.25, yB(d));
          const ifoot = rgb(COL.concD, 0.78), ihead = rgb(COL.concD, 1.08);
          quadC(flat, [ia[0], ia[1], ia[2]], [ib[0], ib[1], ib[2]], [ib[0], ib[1] + lip, ib[2]], [ia[0], ia[1] + lip, ia[2]], ifoot, ifoot, ihead, ihead);
          quad(flat, [a[0], a[1] + lip, a[2]], [b[0], b[1] + lip, b[2]], [ib[0], ib[1] + lip, ib[2]], [ia[0], ia[1] + lip, ia[2]], COL.conc);
          if (side > 0 && r.id === 'south') {        // the galvanised railing along the walk: the top rail, posts every 2 m
            const yaw = Math.atan2(-(B.z - A.z), B.x - A.x);
            pm.box(sb - sa + 0.05, 0.07, 0.07, COL.rail, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1.15, (a[2] + b[2]) / 2, yaw);
            pm.box(sb - sa + 0.05, 0.04, 0.04, COL.rail, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.6, (a[2] + b[2]) / 2, yaw);
            pm.box(0.07, 1.0, 0.07, COL.rail, a[0], a[1] + 0.7, a[2]);
          }
        }
      }
      yield;
    }
    // ---- the roundabout's island: the cobbled ring, the round bed of shrubs, the red and white posts
    {
      const g0 = gy(RB.x, RB.z), N = 28;
      for (let i = 0; i < N; i++) {
        const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2, P = (r, a, h) => [RB.x + Math.cos(a) * r, g0 + h, RB.z + Math.sin(a) * r];
        quad(flat, P(7.4, a0, 0.12), P(7.4, a1, 0.12), P(4.6, a1, 0.18), P(4.6, a0, 0.18), COL.cobble);
        quad(flat, P(7.55, a0, -0.2), P(7.55, a1, -0.2), P(7.4, a1, 0.12), P(7.4, a0, 0.12), COL.kerb);
      }
      p.add(keep(new THREE.CylinderGeometry(4.7, 4.7, 0.1, 28)), 0x5a5044, RB.x, g0 + 0.15, RB.z);      // the bed's soil (its shrubs: plantings.js)
      for (let i = 0; i < 9; i++) {
        const a = (i / 9) * Math.PI * 2, x = RB.x + Math.cos(a) * 6.4, z = RB.z + Math.sin(a) * 6.4;
        for (let j = 0; j < 4; j++) p.box(0.12, 0.25, 0.12, j % 2 ? COL.white : COL.red, x, g0 + 0.3 + j * 0.25, z);
        p.box(0.4, 0.12, 0.4, COL.black, x, g0 + 0.2, z);
      }
    }
    yield;

    // ---- the letters by the road, the flags
    const signC = paintSign(k), signT = texOf(signC);
    {
      const U = [-0.54, -0.84], yaw = Math.atan2(-U[1], U[0]), g0 = gy(SIGN.x, SIGN.z), half = 9;
      p.box(18.6, 1.3, 0.9, 0x2b2d31, SIGN.x, g0 + 0.3, SIGN.z, yaw);
      solids.push({ x: SIGN.x, z: SIGN.z, yaw, hx: 9.3, hz: 0.5, tall: 2.6 });
      const pos = [], uv = [];
      const corner = (s, h) => [SIGN.x + U[0] * s, g0 + h, SIGN.z + U[1] * s];
      const q = (a, b, c, d, uvs) => { for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(...[a, b, c, d][i]); uv.push(...uvs[i]); } };
      // the letters face the road (west): left to right as one looks at them is along -U... keep the text the right way
      q(corner(half, 0.95), corner(-half, 0.95), corner(-half, 2.95), corner(half, 2.95), [[0, 0.5], [1, 0.5], [1, 1], [0, 1]]);
      // the flags on their poles
      FLAGS.forEach(([fx, fz], i) => {
        const fg = gy(fx, fz);
        p.box(0.14, 12, 0.14, 0xdedfe2, fx, fg + 6, fz);
        solids.push({ x: fx, z: fz, yaw: 0, hx: 0.15, hz: 0.15, tall: 12 });
        const u0 = i * 0.1875, a = [fx, fg + 11.8, fz + 0.08], b = [fx - 2.7, fg + 11.8, fz + 0.08], c = [fx - 2.7, fg + 10.0, fz + 0.08], d = [fx, fg + 10.0, fz + 0.08];
        q(a, b, c, d, [[u0, 0.5], [u0 + 0.1875, 0.5], [u0 + 0.1875, 0], [u0, 0]]);
      });
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: signT, side: THREE.DoubleSide, alphaTest: 0.5, transparent: false }));
      m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    jobs.upload(signT);
    yield;

    // ---- the Concordes
    const planeC = paintPlanes(k), planeT = texOf(planeC, { flip: false });
    yield;
    {
      const pos = [], uv = [];
      for (const pl of PLANES) {
        const [nx, nz] = pl.nose, [dx, dz] = pl.dir, g0 = gy(nx + dx * 36, nz + dz * 36);
        // the aircraft's x is back from the nose (-dir), its z to its left (so that the frame is not a mirror)
        const rx = dz, rz = -dx;
        const place = (x, y, z) => [nx - dx * x + rx * z, g0 + y, nz - dz * x + rz * z];
        planeBody(place, pl.air, pos, uv);
        const yaw = Math.atan2(dz, -dx);                       // (the parts' local x along -dir: from the nose back)
        planeParts(pm, (x, y, z) => place(x, y, z), yaw, geos, solids);
        yield;
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: planeT, side: THREE.DoubleSide }));
      m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    jobs.upload(planeT);
    yield;

    // ---- the apron's markings round the pier
    {
      const W = 0.2, lift = 0.05;
      const seg = (x0, z0, x1, z1, w, hex) => {          // a painted line, laid on the ground every 8 m
        const len = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(len / 8)), ux = (x1 - x0) / len, uz = (z1 - z0) / len, ox = -uz * w / 2, oz = ux * w / 2;
        for (let i = 0; i < n; i++) {
          const a = [x0 + ((x1 - x0) * i) / n, z0 + ((z1 - z0) * i) / n], b = [x0 + ((x1 - x0) * (i + 1)) / n, z0 + ((z1 - z0) * (i + 1)) / n];
          const ya = gy(...a) + lift, yb = gy(...b) + lift;
          quad(marks, [a[0] + ox, ya, a[1] + oz], [a[0] - ox, ya, a[1] - oz], [b[0] - ox, yb, b[1] - oz], [b[0] + ox, yb, b[1] + oz], hex);
        }
      };
      const dash = (x0, z0, x1, z1, w, hex, on = 3, off = 3) => {
        const len = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / len, uz = (z1 - z0) / len;
        for (let s = 0; s < len; s += on + off) seg(x0 + ux * s, z0 + uz * s, x0 + ux * Math.min(len, s + on), z0 + uz * Math.min(len, s + on), w, hex);
      };
      const rect = (x0, z0, x1, z1, hex) => { const y = gy((x0 + x1) / 2, (z0 + z1) / 2) + lift + 0.01; quad(marks, [x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0], hex); };
      // a stand number: a yellow box with black digits, read from the taxi lane (flip: turned for the south side)
      const number = (cx, cz, n, flip) => {
        const s = String(n), w = 1.0 + s.length * 1.25;
        rect(cx - w / 2, cz - 1.5, cx + w / 2, cz + 1.5, COL.yellow);
        const y = gy(cx, cz) + lift + 0.02;
        [...s].forEach((ch, i) => {
          const ox = cx - (s.length * 1.25) / 2 + i * 1.25 + 0.15;
          for (const sg of DIG[+ch]) {
            const [a, b, c, d] = SEG[sg];
            let [x0, z0, x1, z1] = [ox + a * 0.9, cz - 1.0 + b * 1.0, ox + c * 0.9, cz - 1.0 + d * 1.0];
            if (flip) { [x0, x1] = [2 * cx - x1, 2 * cx - x0]; [z0, z1] = [2 * cz - z1, 2 * cz - z0]; }
            quad(marks, [x0, y, z0], [x0, y, z1], [x1, y, z1], [x1, y, z0], 0x151515);
          }
        });
      };
      // the taxi lanes north and south of the pier
      seg(-2580, 5101, -2335, 5101, 0.22, COL.yellow); seg(-2580, 5346, -2335, 5346, 0.22, COL.yellow);
      // the lead-in lines, the stop bars, the numbers; the red edges of the stands, the white service road edges
      for (const [x, n] of STANDS_N) {
        seg(x, 5101, x, 5188, W, COL.yellow); seg(x - 2.2, 5188, x + 2.2, 5188, 0.45, COL.yellow); seg(x - 1.2, 5183, x + 1.2, 5183, 0.3, COL.yellow);
        number(x, 5106, n, false);
      }
      for (const [x, n] of STANDS_S) {
        seg(x, 5346, x, 5262, W, COL.yellow); seg(x - 2.2, 5262, x + 2.2, 5262, 0.45, COL.yellow); seg(x - 1.2, 5267, x + 1.2, 5267, 0.3, COL.yellow);
        number(x, 5341, n, true);
      }
      seg(-2553, 5157, -2355, 5157, 0.25, COL.redL); seg(-2560, 5304, -2402, 5304, 0.25, COL.redL);
      for (const x of [-2566, -2525.5, -2484.5, -2443.5, -2402.5, -2362]) seg(x, 5157, x, 5196, 0.25, COL.redL);
      for (const x of [-2557, -2517, -2476.5, -2436, -2396]) seg(x, 5304, x, 5258, 0.25, COL.redL);
      // the no-parking boxes under the jet bridges' turn, hatched red
      for (const x of [-2525.5, -2484.5, -2443.5]) for (let i = 0; i < 5; i++) seg(x - 3 + i * 1.5, 5196, x - 1.5 + i * 1.5, 5191, 0.18, COL.redL);
      dash(-2595, 5204, -2380, 5204, 0.18, COL.whiteL); dash(-2595, 5254, -2380, 5254, 0.18, COL.whiteL);
      seg(-2595, 5207.5, -2380, 5207.5, 0.15, COL.whiteL); seg(-2595, 5250.5, -2380, 5250.5, 0.15, COL.whiteL);
      // the lead-in lines to the stands north of the terminal
      for (const x of [-2556, -2522]) { seg(x, 5101, x, 5062, W, COL.yellow); seg(x - 2, 5062, x + 2, 5062, 0.45, COL.yellow); }
      seg(-2566, 5038, -2502, 5038, 0.25, COL.redL);
    }
    yield;

    // ---- into the scene
    const mk = (o, mat, kind, metres) => {
      if (!o.pos.length) return null;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(o.pos, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(o.col, 3));
      geo.computeVertexNormals();
      metreUV(geo, kind, metres);
      const m = new THREE.Mesh(geo, mat); m.matrixAutoUpdate = false; group.add(m); return m;
    };
    // every plain colour with a grain in metres (src/world/grain.js): concrete for the walls, kerbs and towers, stone for
    // the ramps' asphalt and paving and the painted lines on the apron, metal for the steel, the glass and the planes'
    // parts. All of them one program (a plain material with its colours, a picture and both sides).
    const fm = mk(flat, grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'concrete'), 'concrete');
    if (fm) { fm.receiveShadow = true; fm.castShadow = shadows; }
    const rm = mk(road, grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'stone'), 'stone', 1.3);
    if (rm) rm.receiveShadow = true;
    mk(marks, grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 'stone'), 'stone', 1.3);
    yield;
    for (const [parts, kind] of [[p, 'concrete'], [pm, 'metal']]) {
      const m = parts.mesh(grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), kind));
      if (!m) continue;
      metreUV(m.geometry, kind);
      m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      yield;
    }
    for (const gm of geos) gm.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 40) { world.addSolids(solids.slice(i, i + 40)); yield; }
    if (DEBUG) console.log('airport built', { solids: solids.length });
  }

  let built = false;
  const MID = [-2600, 5230];
  return {
    info: () => ({ built, ledged: deck.ledged }),
    update(car) {
      if (!car) return;
      deck.update(car);
      if (built) return;
      const far = Math.hypot(car.x - MID[0], car.z - MID[1]);
      askAirport(far);
      if (far > 700 || !NEED.every((q) => world.ready(...q))) return;
      built = true;
      jobs.add(build, 'airport');
    },
  };
}
