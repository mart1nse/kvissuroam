// The Audru circuit's way in and the outside of its first hairpin (Martin 8 Dec 2026, with nine Street View shots, a map
// with the way in ringed and an oblique of the hairpin: "add some details on arriving at the gate and driving to the
// track and also the first hairpins end. there is a barrier (planks and tires) in the far outside of the corner, design
// it with the colors and tires (also some colored)"). Read off the map's own air photo (positions) and his shots (looks):
//
//  - the hairpin's far outside: two rows of tyre stacks along the service road's inner edge, a wall of weathered grey
//    planks behind them, and a band of boards on the planks over the tyres: yellow, then white, then red over red tyres
//    round the end of the bend (his oblique and Street View), black tyres elsewhere with a few white, blue and yellow
//    ones among them; then a double steel guardrail down the east side. The stacks give as Pirita's and the
//    rallycross's do (src/cars/tyrewall.js, tyredraw.js): they replace the black belt and tyre lines the photo reading
//    put there (audru.js leaves those out: ownsWall)
//  - at road 102: the tall direction pylon on the far side of the road at the turn into the parking strip, a sandwich
//    board on the far side's bays, the row of concrete bell bollards down the strip's middle with a rail on two
//    stretches of it
//  - at the fork where the way in meets the access road: the second pylon on the island (arrows both ways), three
//    boulders at its tip, the two sliding gates standing open (the access road's on the island, the hall road's beside
//    it) with the access gate's camera post, an information board by the hall road
//  - down the access road: a chain-link fence along its west side, the arch over it before the paddock, the two white
//    tanks behind the fence past it
// No names but the place's own (no Porsche, no sponsors: Martin's rule; the boards carry AUDRU, LINNARING, PÄRNU).
// Nothing on any road. Built in the work queue, a few steps at a time, when the car comes near each end (the hairpin
// and the fork 650 m, the road 102 end 600 m); two small atlases; pastel paint as every Pärnu place's (src/world/pastel.js).
import * as THREE from 'three';
import { farPlace } from '../farplace.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { Parts } from '../../race/landmarks.js';
import { cellKit } from '../handbuilt.js';
import { wallRows, wallBack, givingWall, looseTyres } from '../tln/tyredraw.js';
import { roadSideOf, BLACK, WHITE, RED } from '../tln/tyrewear.js';
import LAP from '../../race/audru.json';
import { keepColour } from '../pastel.js';
import { PRN_PREVIEW } from '../../city.js';
import { askPage, bakedPage, pageMaterial, createLay, reshaped } from './blend.js';

// ---------------------------------------------------------------- where things are (x = E - 526300, z = 6473800 - N)
// the hairpin barrier's front row of tyres, from its north west end round to where the bend straightens on the east
// side (the inner edge of the photo's dark band, less a tyre's half width); then the guardrail on down the east side
const TYRE_LINE = [[-311.0, -120.4], [-307.8, -125.2], [-305.5, -128.6], [-302.9, -131.9], [-300.3, -135.1], [-297.5, -138.2], [-294.7, -141.1], [-291.8, -144.1], [-288.4, -147.4], [-284.9, -150.7], [-281.6, -154.0], [-278.3, -157.1], [-275.0, -160.2], [-271.5, -163.2], [-268.1, -166.0], [-264.4, -168.3], [-260.2, -170.4], [-255.7, -172.1], [-251.2, -173.2], [-247.1, -173.5], [-243.1, -172.5], [-239.0, -170.4], [-235.5, -167.5], [-232.7, -164.1], [-230.6, -160.0], [-229.3, -155.5], [-228.4, -151.1], [-227.6, -147.0], [-227.2, -145.0]];
const RAIL_LINE = [[-227.2, -145.0], [-225.1, -137.0], [-222.8, -129.0], [-220.4, -121.2], [-218.0, -113.3], [-215.8, -105.3], [-213.6, -97.3], [-212.0, -89.2], [-211.2, -81.0], [-210.3, -75.1]];
// the access road: its middle from the fork's gate south (the photo's tarmac, 6.2 m wide), D down it, W to its west side
const C0 = [-223.5, -200.6], D = [0.2553, 0.9668], W = [-0.9668, 0.2553], HALF = 3.1;
const road = (s, o) => [C0[0] + D[0] * s + W[0] * o, C0[1] + D[1] * s + W[1] * o];
const ARCH_S = 163, ARCH_HALF = 5.4;                     // the arch's legs either side of the road (his shot; its shadow on the photo)
const FENCES = [[3, 122], [ARCH_S + 0.6, 190]];          // m along the road: the west fence (open where the paddock road leaves)
const FENCE_OUT = 5.5;
// the fork: the island's pylon, its boulders, the two gates (closed on the photo: here slid open), the board
const PYLON_B = { c: [-207.6, -212.2], f: [0.95, -0.31] };                    // its front to the way in (arrows left)
const ROCKS = [[-218.3, -206.8, 0.85], [-214.6, -209.5, 0.6], [-211.7, -210.6, 0.45]];
const GATES = [
  { post: [-227.3, -198.9], a: [-220.3, -202.2], b: [-213.6, -205.4], cam: true },       // across the access road
  { post: [-235.4, -225.3], a: [-225.9, -228.6], b: [-217.4, -231.4], cam: false },     // across the hall road
];
const INFO = { c: [-224.5, -231.5], f: [-0.95, 0.31] };
const TANKS = { c: [-189.4, -25.9] };
// road 102's end: the pylon across the road from the strip's mouth, the sandwich board, the strip's bollards
const PYLON_A = { c: [70.0, -386.0], f: [-0.6, -0.8] };
const ABOARD = { c: [88.5, -357.5], f: [-0.6, -0.8] };
const BELLS = [[69.4, -363.8], [64.8, -360.0], [60.9, -349.8], [57.8, -345.0], [54.3, -339.4], [51.0, -334.8], [48.1, -329.3], [41.3, -323.8], [37.5, -316.9], [32.8, -311.0], [29.8, -304.8], [25.6, -297.5]];
const RAILED = [[0, 3], [6, 8]];                          // bells joined by a pipe rail (his shot from the strip's mouth)

const HAIR = [-215, -150], HAIR_NEAR = 650, MOUTH = [65, -360], MOUTH_NEAR = 600;
const STEEL = 0xb9bec6, POST = 0x8d929b, CONCRETE = 0xa9a69f, WOOD = 0x6e6259, PYLON_SIDE = 0xf1f0ec;

// ---------------------------------------------------------------- the barrier's tyres
// a line every `step` m along a polyline
function along(pts, step) {
  const out = [];
  let carry = 0;
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    for (let d = carry; d < len; d += step) out.push([a[0] + (b[0] - a[0]) * d / len, a[1] + (b[1] - a[1]) * d / len]);
    carry = ((carry - len) % step + step) % step;
  }
  return out;
}
const FRONT = along(TYRE_LINE, 0.66);
const backOf = (k) => roadSideOf(FRONT, k, 1);          // (the service road's side: away from the track)
// the board bands, as fractions of the wall from its north west end (his oblique: black tyres and bare planks first,
// a long run of yellow boards, white ones, then red boards over red tyres; red tyres on round the bend, bare planks)
const ZONES = [[0.22, 0.5, 'by'], [0.5, 0.63, 'bw'], [0.63, 0.86, 'br']];
const RED_FROM = 0.63;
const BOARD_W = 5.2, BOARD_H = 1.3, BOARD_Y = 0.98;     // (a board's length over two stretches, its height, its foot over the ground)
const BLUE = new THREE.Color(0.32, 0.47, 0.86), YELLOW = new THREE.Color(0.95, 0.8, 0.28);
// the boards keep their own yellow and red, a little muted (Martin: "design it with the colors"; as the Selver red is
// kept, src/world/pastel.js); everything else here goes pastel as usual
const B_YELLOW = '#e4c04c', B_YELLOW_EDGE = '#c4973a', B_RED = '#c94b42', B_RED_TEXT = '#bf4038';
keepColour(B_YELLOW, B_YELLOW_EDGE, B_RED, B_RED_TEXT);

// which of the walls the photo reading found (src/world/prn/audru-dress.json) this barrier stands in for: the black
// belt and the line of tyres along the hairpin's outside (audru.js leaves them out)
const ALL = [...TYRE_LINE, ...RAIL_LINE];
export function ownsWall(w) {
  if (w.k !== 't' && w.k !== 'b') return false;
  let t = 0;
  for (const q of w.pts) {
    let best = Infinity;
    for (let i = 0; i + 1 < ALL.length; i++) {
      const a = ALL[i], b = ALL[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz || 1;
      const u = Math.max(0, Math.min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / l2));
      best = Math.min(best, Math.hypot(q[0] - a[0] - dx * u, q[1] - a[1] - dz * u));
    }
    t += best;
  }
  return t / w.pts.length < 4;
}

// ---------------------------------------------------------------- painted pieces
const ARROW = { r: 0, l: Math.PI, u: -Math.PI / 2 };
function arrow(P, x, y, s, dir, col) {
  const a = ARROW[dir], pt = (u, v) => [x + Math.cos(a) * u - Math.sin(a) * v, y - (Math.sin(a) * u + Math.cos(a) * v)];
  P.poly([pt(s, 0), pt(-s * 0.7, s * 0.85), pt(-s * 0.7, -s * 0.85)], col);
}
// the circuit's own outline, small, as the pylons carry it
function lapIcon(P, x0, y0, x1, y1, col) {
  const pts = LAP.pts;
  let a = Infinity, b = -Infinity, c = Infinity, d = -Infinity;
  for (const [x, z] of pts) { a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, z); d = Math.max(d, z); }
  const k = Math.min((x1 - x0) / (b - a), (y1 - y0) / (d - c)), ox = (x0 + x1) / 2 - (a + b) / 2 * k, oy = (y0 + y1) / 2 + (c + d) / 2 * k;
  for (let i = 0; i < pts.length; i += 24) {
    const p = pts[i], q = pts[(i + 24) % pts.length];
    P.line(ox + p[0] * k, oy - p[1] * k, ox + q[0] * k, oy - q[1] * k, col, 0.045);
  }
}
const PW = 2.2, PT = 0.32, P_FOOT = 0.25, P_RED = 5.4, P_LO = 5.9, P_HI = 6.75, P_CELL = 2.1;    // (the face painted from P_CELL up: plain white under it)
// a pylon's face: the white body, its red slanted top (high to the viewer's left on the front, right on the back), the
// circuit's outline and name, the ways in two languages with their arrows
function pylonFace(back, rows) {
  return [PW, P_HI, '#f3f2ee', (P) => {
    P.poly(back ? [[0, P_RED], [PW, P_RED], [PW, P_HI], [0, P_LO]] : [[0, P_RED], [PW, P_RED], [PW, P_LO], [0, P_HI]], '#d9564e');
    lapIcon(P, 0.62, 4.35, 1.58, 4.95, '#8e9198');
    P.text('Audru Circuit', PW / 2, 3.98, 0.25, '#4b4e56', '500 %px Arial, sans-serif');
    rows.forEach(([et, en, dir], k) => {
      const y = 3.35 - k * 0.5;
      P.text(et, 1.56, y, 0.17, '#53565e', '700 %px Arial, sans-serif', 'right');
      P.text(en, 1.56, y - 0.18, 0.12, '#6a6d74', '600 %px Arial, sans-serif', 'right');
      arrow(P, 1.8, y - 0.08, 0.12, dir, '#cf4b44');
    });
  }, P_CELL];
}
const CELLS = {
  pa: pylonFace(false, [['PEASISSEPÄÄS', 'MAIN GATE', 'r'], ['VÕISTLEJAD', 'COMPETITORS', 'r'], ['VÄRAV 2', 'GATE 2', 'u']]),
  pab: [PW, P_HI, '#f3f2ee', (P) => { P.poly([[0, P_RED], [PW, P_RED], [PW, P_HI], [0, P_LO]], '#d9564e'); lapIcon(P, 0.62, 4.35, 1.58, 4.95, '#8e9198'); P.text('Audru Circuit', PW / 2, 3.98, 0.25, '#4b4e56', '500 %px Arial, sans-serif'); }, P_CELL],
  pb: pylonFace(false, [['PEASISSEPÄÄS', 'MAIN GATE', 'l'], ['VÕISTLEJAD', 'COMPETITORS', 'l']]),
  pbb: pylonFace(true, [['PEASISSEPÄÄS', 'MAIN GATE', 'r'], ['VÕISTLEJAD', 'COMPETITORS', 'r']]),
  // the sandwich board: white, the way in, a red arrow
  ab: [2.0, 0.9, '#f2f1ed', (P) => {
    P.r(0, 0, 2.0, 0.04, '#c9c7c1'); P.r(0, 0.86, 2.0, 0.9, '#c9c7c1');
    P.text('PEASISSEPÄÄS', 0.9, 0.56, 0.2, '#45484f', '700 %px Arial, sans-serif');
    P.text('MAIN GATE', 0.98, 0.3, 0.15, '#45484f', '700 %px Arial, sans-serif');
    arrow(P, 1.78, 0.45, 0.15, 'r', '#cf4b44');
  }],
  abb: [2.0, 0.9, '#d6d5d0', (P) => { P.r(0.05, 0.05, 1.95, 0.85, '#cbcac4'); }],
  // the information board by the hall road: a heading and lines of small print
  info: [1.6, 0.95, '#f2f1ed', (P) => {
    P.r(0, 0.78, 1.6, 0.95, '#d9564e');
    P.text('AUDRU CIRCUIT', 0.8, 0.865, 0.1, '#f7f5f0', '700 %px Arial, sans-serif');
    for (let k = 0; k < 7; k++) P.r(0.12, 0.66 - k * 0.085, k % 3 === 2 ? 0.95 : 1.45, 0.69 - k * 0.085, '#9a9da3');
  }],
  // the arch's beam, both faces, in two halves (each its own cell: sharper in a small atlas)
  al: [ARCH_HALF + 0.2, 1.3, '#f1f0ec', (P) => {
    P.r(0, 0, ARCH_HALF + 0.2, 0.05, '#d4d2cc'); P.r(0, 1.25, ARCH_HALF + 0.2, 1.3, '#d4d2cc');
    P.text('AUDRU', ARCH_HALF - 0.1, 0.63, 0.9, '#30333a', '900 %px "Arial Black", Arial, sans-serif', 'right');
  }],
  ar: [ARCH_HALF + 0.2, 1.3, '#f1f0ec', (P) => {
    P.r(0, 0, ARCH_HALF + 0.2, 0.05, '#d4d2cc'); P.r(0, 1.25, ARCH_HALF + 0.2, 1.3, '#d4d2cc');
    P.text('CIRCUIT', 0.3, 0.63, 0.9, '#30333a', '900 %px "Arial Black", Arial, sans-serif', 'left');
  }],
  // the hairpin's boards: yellow, white, red (no sponsors': the place's own names); each board two stretches of planks
  // long and BOARD_H tall (Martin 9 Dec 13:49: "make them quite a bit bigger so they stand out a bit more"; were 2.6 m by
  // 0.62, the names half as tall), the plain ones (no name) on a stretch left over at a band's end
  by: [BOARD_W, BOARD_H, B_YELLOW, (P) => {
    P.r(0, 0, BOARD_W, 0.08, B_YELLOW_EDGE); P.r(0, BOARD_H - 0.08, BOARD_W, BOARD_H, B_YELLOW_EDGE);
    P.text('AUDRU', BOARD_W / 2, BOARD_H / 2, 0.95, B_RED_TEXT, 'italic 900 %px Arial, sans-serif');
  }],
  bw: [BOARD_W, BOARD_H, '#f2f0ea', (P) => {
    P.arc(0.85, BOARD_H / 2, 0.44, B_RED_TEXT); P.arc(0.85, BOARD_H / 2, 0.27, '#f2f0ea');
    P.text('PÄRNU', BOARD_W / 2 + 0.5, BOARD_H / 2, 0.86, B_RED_TEXT, 'italic 800 %px Arial, sans-serif');
  }],
  br: [BOARD_W, BOARD_H, B_RED, (P) => {
    P.r(0, 0.05, BOARD_W, 0.12, '#f3e9e4'); P.r(0, BOARD_H - 0.12, BOARD_W, BOARD_H - 0.05, '#f3e9e4');
    P.text('LINNARING', BOARD_W / 2, BOARD_H / 2, 0.8, '#f8f2ee', 'italic 900 %px Arial, sans-serif');
  }],
  by1: [BOARD_W / 2, BOARD_H, B_YELLOW, (P) => { P.r(0, 0, BOARD_W / 2, 0.08, B_YELLOW_EDGE); P.r(0, BOARD_H - 0.08, BOARD_W / 2, BOARD_H, B_YELLOW_EDGE); }],
  bw1: [BOARD_W / 2, BOARD_H, '#f2f0ea', () => {}],
  br1: [BOARD_W / 2, BOARD_H, B_RED, (P) => { P.r(0, 0.05, BOARD_W / 2, 0.12, '#f3e9e4'); P.r(0, BOARD_H - 0.12, BOARD_W / 2, BOARD_H - 0.05, '#f3e9e4'); }],
};

// ---------------------------------------------------------------- building
// (o.page: the preview's units, tools/prn/blender/yard.py; `lay` takes them where the plain pieces stand, the painted
// boards and faces and what stops a car stay as they are)
function kitFor(world, group, shadows, o = {}) {
  const lay = o.page ? createLay(o.page, { cell: 48, near: o.phone ? 50 : 100, name: 'audru way in' }) : null;
  const CK = cellKit(group, { shadows, size: 512 }), p = new Parts(), solids = [], geos = [];
  const cell = (key) => { const [w, h, base, draw, y0 = 0] = CELLS[key]; return CK.cell(key, w, y0, h, base, draw, 70); };
  const h = (x, z) => world.heightAt(x, z);
  // a painted face of w m centred at c, looking along f, its foot at y
  // (along: m to the face's right of c, as its viewer sees it; outline in the cell's own metres)
  const face = (key, c, f, y, out = 0, outline = null, along = 0) => {
    const C = cell(key), u = [f[1], -f[0]], cx = c[0] + f[0] * out + u[0] * along, cz = c[1] + f[1] * out + u[1] * along;
    CK.put([cx - u[0] * C.w / 2, cz - u[1] * C.w / 2], [cx + u[0] * C.w / 2, cz + u[1] * C.w / 2], y, key, outline);
  };
  const yawOf = (f) => Math.atan2(f[0], f[1]);           // (a Parts piece's local +z turned to f)
  function pylon(P, front, back) {
    const [x, z] = P.c, f = P.f, y = h(x, z) - 0.05, yaw = yawOf(f), u = [f[1], -f[0]], out = PT / 2 + (lay ? 0.006 : 0);
    if (lay) lay.put('pylon', x, y, z, yaw);
    else {
      // the body: the face's outline, as thick as the pylon (high side to the front's left)
      const sh = new THREE.Shape([new THREE.Vector2(-PW / 2, 0), new THREE.Vector2(PW / 2, 0), new THREE.Vector2(PW / 2, P_LO), new THREE.Vector2(-PW / 2, P_HI)]);
      const g = new THREE.ExtrudeGeometry(sh, { depth: PT, bevelEnabled: false });
      g.translate(0, 0, -PT / 2);
      geos.push(g);
      p.add(g, PYLON_SIDE, x, y + P_FOOT, z, yaw);
      for (const e of [-0.75, 0.75]) p.box(0.14, P_FOOT + 0.1, 0.22, POST, x + u[0] * e, y + P_FOOT / 2, z + u[1] * e, yaw);
      p.box(PW + 0.3, 0.12, 0.6, CONCRETE, x, y + 0.03, z, yaw);
    }
    face(front, P.c, f, y + P_FOOT, out, [[0, P_CELL], [PW, P_CELL], [PW, P_LO], [0, P_HI]]);
    face(back, P.c, [-f[0], -f[1]], y + P_FOOT, out, [[0, P_CELL], [PW, P_CELL], [PW, P_HI], [0, P_LO]]);
    solids.push({ x, z, yaw: Math.atan2(-u[1], u[0]), hx: PW / 2, hz: PT / 2 + 0.05, tall: 7 });
  }
  function rock(x, z, r, seed) {
    if (lay) {                                       // (a unit's boulder is some 1.15 m from its middle: as big as r says)
      const k = seed % 3, name = reshaped(o.page, `rock${k}`, r.toFixed(2), (a, b, c) => [a * r, b * r, c * r]);
      lay.put(name, x, h(x, z) - 0.04, z, seed * 1.7);
      solids.push({ x, z, yaw: 0, hx: r * 0.9, hz: r * 0.9 });
      return;
    }
    const g = new THREE.IcosahedronGeometry(r, 1), a = g.attributes.position;
    let s = seed;
    const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
    for (let i = 0; i < a.count; i++) { const k = 0.82 + rnd() * 0.3; a.setXYZ(i, a.getX(i) * k * 1.15, a.getY(i) * k * 0.72, a.getZ(i) * k); }
    g.computeVertexNormals();
    geos.push(g);
    p.add(g, [0x8e8378, 0x7d7a77, 0x998c80][seed % 3], x, h(x, z) + r * 0.42, z, rnd() * 6.28);
    solids.push({ x, z, yaw: 0, hx: r * 0.9, hz: r * 0.9 });
  }
  // a sliding gate standing open between a and b, its catch post at `post` (frame, two braces, mesh, wheels)
  function gate(G) {
    const { a, b } = G, len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len, yaw = Math.atan2(-uz, ux);
    const y = Math.min(h(a[0], a[1]), h(b[0], b[1])), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], H = 1.9;
    if (lay) {
      lay.put(reshaped(o.page, 'gate', len.toFixed(2), (x, v, w) => [x * len / 7.45, v, w]), a[0], y, a[1], yaw);
      for (const q of [a, b, G.post]) lay.put('gpost', q[0], h(q[0], q[1]), q[1], yaw + (q === b ? Math.PI : 0));
    } else {
      for (const yy of [0.12, H - 0.05]) p.box(len, 0.07, 0.07, STEEL, mid[0], y + yy, mid[1], yaw);
      for (const t of [0, 0.5, 1]) p.box(0.07, H - 0.1, 0.07, STEEL, a[0] + ux * len * t, y + 0.12 + (H - 0.17) / 2, a[1] + uz * len * t, yaw);
      // (the braces: from each half's foot to its top, as his shots show them)
      for (const [t0, t1] of [[0, 0.5], [0.5, 1]]) {
        const x0 = a[0] + ux * len * t0, z0 = a[1] + uz * len * t0, x1 = a[0] + ux * len * t1, z1 = a[1] + uz * len * t1;
        const dl = Math.hypot(len * 0.5, H - 0.2), tilt = Math.atan2(H - 0.2, len * 0.5);
        const bg = new THREE.BoxGeometry(dl, 0.05, 0.05);
        bg.rotateZ(tilt);
        geos.push(bg);
        p.add(bg, STEEL, (x0 + x1) / 2, y + H / 2, (z0 + z1) / 2, yaw);
      }
      for (const t of [0.08, 0.92]) p.box(0.16, 0.16, 0.08, 0x3a3b40, a[0] + ux * len * t, y + 0.05, a[1] + uz * len * t, yaw);
    }
    // the posts it runs between, and the catch post across the road
    for (const q of [a, b, G.post]) { if (!lay) p.box(0.1, H + 0.2, 0.1, POST, q[0], h(q[0], q[1]) + (H + 0.2) / 2 - 0.1, q[1]); solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.06, hz: 0.06 }); }
    // its mesh: one see-through sheet with the fences'
    sheet.push([a, b, y + 0.12, y + H - 0.05]);
    solids.push({ x: mid[0], z: mid[1], yaw, hx: len / 2, hz: 0.06 });
    if (G.cam) {
      // the camera post and the box of the gate's motor by the road end
      const q = [a[0] - ux * 0.4 - uz * 0.5, a[1] - uz * 0.4 + ux * 0.5], gy = h(q[0], q[1]);
      if (lay) { lay.put('gcam', q[0], gy, q[1], yaw); lay.put('gmotor', a[0] + ux * 0.4 + uz * 0.45, h(a[0], a[1]), a[1] + uz * 0.4 - ux * 0.45, yaw); }
      else {
        p.box(0.1, 3.2, 0.1, POST, q[0], gy + 1.5, q[1]);
        p.box(0.32, 0.22, 0.2, 0xeceae6, q[0], gy + 3.1, q[1], yaw);
        p.box(0.4, 0.55, 0.28, 0xd9d8d3, q[0], gy + 1.15, q[1], yaw);
        p.box(0.5, 0.4, 0.4, 0x8f9298, a[0] + ux * 0.4 + uz * 0.45, h(a[0], a[1]) + 0.2, a[1] + uz * 0.4 - ux * 0.45, yaw);
      }
      solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.15, hz: 0.15 });
    }
  }
  // a chain-link fence along the road's west side from s0 to s1: posts every 3 m, a top tube, the mesh
  const sheet = [];
  function fence(s0, s1) {
    const n = Math.max(1, Math.round((s1 - s0) / 3));
    let prev = null;
    for (let i = 0; i <= n; i++) {
      const q = road(s0 + (s1 - s0) * i / n, FENCE_OUT), y = h(q[0], q[1]);
      if (!lay) p.box(0.06, 2.05, 0.06, POST, q[0], y + 0.95, q[1]);
      else if (i === n) lay.put('gpost', q[0], y, q[1], 0);
      if (prev) {
        const yaw = Math.atan2(-(q[1] - prev[1]), q[0] - prev[0]), l = Math.hypot(q[0] - prev[0], q[1] - prev[1]);
        if (lay) { const m = [(q[1] - prev[1]) / -l, (q[0] - prev[0]) / l]; lay.stretch('fbay', prev, q, prev[2], y, m, m, 1, { len: 3 }); }
        else p.box(l, 0.045, 0.045, POST, (q[0] + prev[0]) / 2, (y + prev[2]) / 2 + 1.88, (q[1] + prev[1]) / 2, yaw);
        sheet.push([[prev[0], prev[1]], q, (y + prev[2]) / 2 + 0.04, (y + prev[2]) / 2 + 1.88]);
        solids.push({ x: (q[0] + prev[0]) / 2, z: (q[1] + prev[1]) / 2, yaw, hx: l / 2, hz: 0.05 });
      }
      prev = [q[0], q[1], y];
    }
    // (stays at each end, leaning in from the corner post: his shots)
    for (const [s, d] of [[s0, 1], [s1, -1]]) {
      if (lay) { const q = road(s, FENCE_OUT); lay.put('fstay', q[0], h(q[0], q[1]), q[1], Math.atan2(-D[1] * d, D[0] * d)); continue; }
      const q = road(s, FENCE_OUT), y = h(q[0], q[1]), bg = new THREE.BoxGeometry(0.05, 2.3, 0.05);
      bg.rotateX(-d * 0.72);                              // (its top to the end post, its foot along the fence)
      geos.push(bg);
      p.add(bg, POST, q[0] + D[0] * d * 0.75, y + 0.9, q[1] + D[1] * d * 0.75, Math.atan2(D[0], D[1]));
    }
  }
  function* finish(within) {
    yield 'frame';
    CK.finish();
    for (const m of group.children) if (m.isMesh) { m.userData.within = within; m.matrixAutoUpdate = false; }
    yield 'frame';
    if (lay) for (const m of yield* lay.meshes(pageMaterial(o.page, { shine: o.shine }), { shadows, within })) group.add(m);
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = within; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    if (sheet.length) {
      const pos = [], idx = [];
      for (const [a, b, y0, y1] of sheet) {
        const o = pos.length / 3;
        pos.push(a[0], y0, a[1], b[0], y0, b[1], a[0], y1, a[1], b[0], y1, b[1]);
        idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      const mm = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x9aa0aa, transparent: true, opacity: 0.24, side: THREE.DoubleSide, depthWrite: false }));
      mm.matrixAutoUpdate = false; mm.userData.within = 260;
      group.add(mm);
    }
    for (let i = 0; i < solids.length; i += 30) { world.addSolids(solids.slice(i, i + 30)); yield; }
  }
  return { CK, p, h, lay, face, pylon, rock, gate, fence, finish, solids, geos, cell, yawOf };
}

// the hairpin's barrier: the stacks' mesh, the plank wall, the boards, the guardrail
function* buildBarrier(world, scene, group, shadows, giving, stacks, depth, o) {
  const h = (x, z) => world.heightAt(x, z), n = FRONT.length;
  let s = 41;
  const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
  // the tyres' paint, by where along the wall: black with a few white, blue and yellow; red round the end
  const colourAt = (k) => {
    const f = k / (n - 1), r = rnd();
    if (f >= RED_FROM) return r < 0.1 ? BLACK : r < 0.15 ? WHITE : RED;
    return r < 0.07 ? WHITE : r < 0.11 ? BLUE : r < 0.13 ? YELLOW : BLACK;
  };
  const im = giving.mesh(stacks.map((st) => ({ x: st.x, z: st.z, y: h(st.x, st.z) - 0.02, road: [-st.bx, -st.bz], colour: colourAt(st.k), hit: st.row ? 0.3 : 0.8 })), 23);
  im.castShadow = shadows;
  looseTyres(scene);
  yield;
  // the plank wall on the hard back's face: a post every four stacks, six planks of grey sun-bleached wood
  const K = kitFor(world, group, shadows, o), { p, lay } = K;
  const plank = (k) => { const [bx, bz] = backOf(k), d = depth[k] + 0.06; return [FRONT[k][0] + bx * d, FRONT[k][1] + bz * d]; };
  const ks = [];
  for (let k = 0; k < n; k += 4) ks.push(k);
  if (ks[ks.length - 1] !== n - 1) ks.push(n - 1);
  const PH = 1.62, PLANKS = 6;
  // which band each stretch is in, and so how tall the posts at its ends stand (up to the boards' top)
  const zoneOf = (j) => { const f = (ks[j] + ks[j + 1]) / 2 / (n - 1), z = ZONES.find(([f0, f1]) => f >= f0 && f < f1); return z ? z[2] : null; };
  const zones = ks.slice(0, -1).map((_, j) => zoneOf(j));
  for (let j = 0; j < ks.length; j++) {
    const a = plank(ks[j]), ya = h(a[0], a[1]);
    const tall = zones[j] || zones[j - 1], top = tall ? BOARD_Y + BOARD_H + 0.08 : PH + 0.05;
    const turn = rnd();
    if (lay) lay.put('ppost', a[0], ya, a[1], turn, 0.8 + turn * 0.2, { sy: top });
    else p.box(0.12, top + 0.25, 0.12, WOOD, a[0], ya - 0.25 + (top + 0.25) / 2, a[1], turn);
    if (j + 1 === ks.length) break;
    const b = plank(ks[j + 1]), yb = h(b[0], b[1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, yaw = Math.atan2(-uz, ux), my = (ya + yb) / 2;
    if (lay) {                                       // (the tyres to the planks' front)
      const f = (k) => { const w = backOf(ks[k]); return [-w[0], -w[1]]; }, flip = f(j)[0] * -uz + f(j)[1] * ux < 0, name = `plank${zones[j] ? 'h' : ''}${j % 2}`;
      if (flip) lay.stretch(name, b, a, yb, ya, f(j + 1), f(j), 1, { len: 2.64 }); else lay.stretch(name, a, b, ya, yb, f(j), f(j + 1), 1, { len: 2.64 });
      if (jobs.late()) yield;
      continue;
    }
    for (let q = 0; q < PLANKS; q++) {
      const c = new THREE.Color(0xa59a8e).multiplyScalar(0.82 + rnd() * 0.24).getHex();
      p.box(l + 0.06, PH / PLANKS - 0.035, 0.05, c, (a[0] + b[0]) / 2, my + 0.06 + (q + 0.5) * (PH / PLANKS), (a[1] + b[1]) / 2, yaw);
    }
    // (behind a board's part over the planks: one more plank up to its top, so its back is not open from the road)
    if (zones[j]) { const t = BOARD_Y + BOARD_H - PH - 0.06; p.box(l + 0.06, t, 0.05, 0x9a8f84, (a[0] + b[0]) / 2, my + PH + 0.06 + t / 2, (a[1] + b[1]) / 2, yaw); }
    if (jobs.late()) yield;
  }
  // the boards on the planks' track side, over the tyres: one board over each two stretches of a band, its two halves
  // each flat on its own stretch (so it bends round with the wall), a plain half board on a stretch left at a band's end
  const off = -0.05;                                        // (out of the planks towards the track)
  const front = (j) => { const a = plank(ks[j]), [bx, bz] = backOf(ks[j]); return [a[0] + bx * off, a[1] + bz * off]; };
  const ext = (a, b) => [a[0] + (b[0] - a[0]) * 2, a[1] + (b[1] - a[1]) * 2];
  const W2 = BOARD_W / 2;
  for (let j = 0; j < zones.length;) {
    const z = zones[j];
    if (!z) { j++; continue; }
    const A = front(j), B = front(j + 1), ya = Math.min(h(...plank(ks[j])), h(...plank(ks[j + 1])));
    if (zones[j + 1] === z) {
      const C = front(j + 2), y = Math.min(ya, h(...plank(ks[j + 2]))) + BOARD_Y;
      K.cell(z);
      K.CK.put(A, ext(A, B), y, z, [[0, 0], [W2, 0], [W2, BOARD_H], [0, BOARD_H]]);
      K.CK.put(ext(C, B), C, y, z, [[W2, 0], [BOARD_W, 0], [BOARD_W, BOARD_H], [W2, BOARD_H]]);
      j += 2;
    } else {
      K.cell(z + '1');
      K.CK.put(A, B, ya + BOARD_Y, z + '1');
      j++;
    }
  }
  yield;
  // the double guardrail down the east side: two steel beams on posts every 2 m
  // (the preview's rails are the circuit's own units, a little higher)
  const rails = lay && (yield* bakedPage('audru')), steel = rails && createLay(rails, { cell: 64, near: o.phone ? 50 : 100, name: 'audru hairpin rail' });
  const R = along(RAIL_LINE, 2);
  R.push(RAIL_LINE[RAIL_LINE.length - 1]);
  for (let i = 0; i < R.length; i++) {
    const a = R[i], ya = h(a[0], a[1]);
    if (!steel) p.box(0.1, 1.25, 0.1, POST, a[0], ya + 0.5, a[1]);
    if (i + 1 === R.length) break;
    const b = R[i + 1], yb = h(b[0], b[1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, yaw = Math.atan2(-uz, ux);
    // (on the track's side of the posts: the track is to the line's left as it runs south, (-uz, ux))
    const in_ = 0.09, mx = (a[0] + b[0]) / 2 - uz * in_, mz = (a[1] + b[1]) / 2 + ux * in_, my = (ya + yb) / 2;
    if (steel) steel.stretch(i % 2 ? 'rail1' : 'rail0', a, b, ya, yb, [-uz, ux], [-uz, ux], 0.94, { sy: 1.12 });
    else for (const y0 of [0.42, 0.78]) { p.box(l + 0.02, 0.3, 0.05, STEEL, mx, my + y0 + 0.15, mz, yaw); p.box(l + 0.02, 0.06, 0.09, 0xa9aeb6, mx, my + y0 + 0.15, mz, yaw); }
    K.solids.push({ x: mx, z: mz, yaw, hx: l / 2 + 0.05, hz: 0.14 });
  }
  if (steel) for (const m of yield* steel.meshes(pageMaterial(rails, { shine: o.shine }), { shadows, within: 420 })) group.add(m);
  yield* K.finish(420);
  group.add(im);
}

// the fork, the access road, the arch, the tanks
function* buildWay(world, group, shadows, o) {
  const K = kitFor(world, group, shadows, o), { p, h, lay } = K;
  K.pylon(PYLON_B, 'pb', 'pbb');
  ROCKS.forEach(([x, z, r], k) => K.rock(x, z, r, 7 + k * 13));
  yield;
  for (const G of GATES) K.gate(G);
  {
    const { c, f } = INFO, u = [f[1], -f[0]], y = h(c[0], c[1]);
    if (lay) lay.put('ibody', c[0], y, c[1], K.yawOf(f));
    for (const e of [-0.7, 0.7]) { if (!lay) p.box(0.08, 2.0, 0.08, POST, c[0] + u[0] * e, y + 0.95, c[1] + u[1] * e); K.solids.push({ x: c[0] + u[0] * e, z: c[1] + u[1] * e, yaw: 0, hx: 0.05, hz: 0.05 }); }
    if (!lay) p.box(1.66, 1.0, 0.04, 0xcfcdc7, c[0], y + 1.45, c[1], K.yawOf(f));
    K.face('info', c, f, y + 0.97, 0.03);
  }
  yield;
  for (const [s0, s1] of FENCES) { K.fence(s0, s1); if (jobs.late()) yield; }
  {
    // the arch: two square steel legs either side, the white beam over the road with the place's name both ways
    const L = road(ARCH_S, -ARCH_HALF), R = road(ARCH_S, ARCH_HALF), yl = h(L[0], L[1]), yr = h(R[0], R[1]), y0 = Math.min(yl, yr);
    const TOP = 6.35, BEAM = 1.3;
    for (const [q, yy] of [[L, yl], [R, yr]]) {
      if (lay) { const t = Math.atan2(D[0], D[1]); lay.put('archleg', q[0], yy, q[1], t, 0.88, { sy: y0 + TOP - yy }); lay.put('archfoot', q[0], yy, q[1], t); }
      else {
        p.box(0.4, y0 + TOP - yy + 0.1, 0.4, 0x9a9fa6, q[0], (yy - 0.1 + y0 + TOP) / 2, q[1]);
        p.box(0.9, 0.18, 0.9, CONCRETE, q[0], yy + 0.04, q[1]);
      }
      K.solids.push({ x: q[0], z: q[1], yaw: 0, hx: 0.22, hz: 0.22, tall: 7 });
    }
    const mid = road(ARCH_S, 0);
    if (lay) lay.put('archbeam', mid[0], y0 + TOP - BEAM, mid[1], Math.atan2(D[0], D[1]));
    else p.box(ARCH_HALF * 2 + 0.4, BEAM, 0.3, 0xe9e8e3, mid[0], y0 + TOP - BEAM / 2, mid[1], Math.atan2(-W[1], W[0]));
    // (each face: AUDRU on its viewer's left, CIRCUIT on the right)
    const hw = (ARCH_HALF + 0.2) / 2;
    for (const f of [[-D[0], -D[1]], [D[0], D[1]]]) { K.face('al', mid, f, y0 + TOP - BEAM, 0.15, null, -hw); K.face('ar', mid, f, y0 + TOP - BEAM, 0.15, null, hw); }
  }
  {
    // the two white tanks lying on their saddles behind the fence past the arch, along the road
    const yaw = Math.atan2(D[0], D[1]);
    for (const e of [-0.95, 0.95]) {
      const c = [TANKS.c[0] + W[0] * e, TANKS.c[1] + W[1] * e], y = h(c[0], c[1]);
      K.solids.push({ x: c[0], z: c[1], yaw: Math.atan2(-D[1], D[0]), hx: 1.75, hz: 0.9 });
      if (lay) { lay.put('tank', c[0], y, c[1], Math.atan2(-D[1], D[0]) + (e > 0 ? Math.PI : 0)); continue; }
      const g = new THREE.CylinderGeometry(0.85, 0.85, 3.4, 18);
      g.rotateX(Math.PI / 2);
      K.geos.push(g);
      p.add(g, 0xeeeeea, c[0], y + 1.2, c[1], yaw);
      for (const t of [-1.1, 1.1]) p.box(1.3, 0.55, 0.3, CONCRETE, c[0] + D[0] * t, y + 0.2, c[1] + D[1] * t, yaw);
      p.box(0.12, 0.18, 0.12, 0x8a8d93, c[0], y + 2.1, c[1]);
    }
  }
  yield* K.finish(700);
}

// road 102's end: the pylon, the sandwich board, the bollards and their rails
function* buildMouth(world, group, shadows, o) {
  const K = kitFor(world, group, shadows, o), { p, h, lay } = K;
  K.pylon(PYLON_A, 'pa', 'pab');
  {
    const { c, f } = ABOARD, u = [f[1], -f[0]], y = h(c[0], c[1]), yaw = K.yawOf(f);
    // the board on a timber skid: a beam on the ground, two short legs, the board on them
    if (lay) lay.put('aboard', c[0], y, c[1], yaw);
    else {
      p.box(2.3, 0.22, 0.32, 0x5b5148, c[0], y + 0.08, c[1], yaw);
      for (const e of [-0.85, 0.85]) p.box(0.08, 0.5, 0.08, 0x5b5148, c[0] + u[0] * e, y + 0.4, c[1] + u[1] * e, yaw);
      p.box(2.04, 0.94, 0.05, 0xd6d5d0, c[0], y + 1.07, c[1], yaw);
    }
    K.face('ab', c, f, y + 0.62, 0.03);
    K.face('abb', c, [-f[0], -f[1]], y + 0.62, 0.03);
    K.solids.push({ x: c[0], z: c[1], yaw: Math.atan2(-u[1], u[0]), hx: 1.15, hz: 0.18 });
  }
  yield;
  const bell = new THREE.CylinderGeometry(0.13, 0.3, 0.38, 12);
  K.geos.push(bell);
  const railed = (i) => RAILED.some(([a, b]) => i >= a && i <= b);
  BELLS.forEach(([x, z], i) => {
    const y = h(x, z);
    if (lay) { lay.put('bell', x, y, z, i * 1.9, 0.9 + 0.1 * Math.sin(i * 5)); if (railed(i)) lay.put('bpost', x, y, z, 0); }
    else p.add(bell, 0xb3b0a9, x, y + 0.17, z);
    if (railed(i) && !lay) p.box(0.06, 0.72, 0.06, STEEL, x, y + 0.7, z);
    K.solids.push({ x, z, yaw: 0, hx: 0.24, hz: 0.24 });
  });
  for (const [a, b] of RAILED) for (let i = a; i < b; i++) {
    const [x0, z0] = BELLS[i], [x1, z1] = BELLS[i + 1], l = Math.hypot(x1 - x0, z1 - z0), y = (h(x0, z0) + h(x1, z1)) / 2;
    if (lay) { const m = [-(z1 - z0) / l, (x1 - x0) / l]; lay.stretch('bpipe', [x0, z0], [x1, z1], h(x0, z0), h(x1, z1), m, m, 1, { len: 1 }); }
    else p.box(l, 0.07, 0.07, STEEL, (x0 + x1) / 2, y + 1.03, (z0 + z1) / 2, Math.atan2(-(z1 - z0), x1 - x0));
    K.solids.push({ x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(-(z1 - z0), x1 - x0), hx: l / 2, hz: 0.06 });
  }
  yield* K.finish(700);
}

export function createAudruEntry(scene, world, { shadows = true, shine = false, phone = false } = {}) {
  if (PRN_PREVIEW) { askPage('yard'); askPage('audru'); }
  // the barrier's stacks to the physics at once (as the rallycross's), with the hard back behind the second row
  const { stacks, depth } = wallRows(FRONT, backOf, () => 2);
  world.addSolids(wallBack(FRONT, backOf, depth));
  const giving = givingWall(world, stacks, 'audru hairpin tyres');
  let hair = false, mouth = false;
  const groups = [];
  const start = (name, fn) => {
    const group = farPlace(still(new THREE.Group()));
    group.name = name;
    scene.add(group);
    groups.push(group);
    jobs.add(function* () {
      const page = PRN_PREVIEW ? yield* bakedPage('yard') : null;
      yield* fn(group, { page, shine, phone });
    }, name);
  };
  return {
    info: () => ({ hair, mouth, stacks: stacks.length, groups: groups.map((g) => [g.name, g.children.length]) }),
    update(car) {
      if (!car) return;
      if (!hair && Math.hypot(car.x - HAIR[0], car.z - HAIR[1]) < HAIR_NEAR && world.ready(HAIR[0], HAIR[1]) && world.ready(-260, -170) && world.ready(-207, -212)) {
        hair = true;
        start('audru hairpin barrier', (g, o) => buildBarrier(world, scene, g, shadows, giving, stacks, depth, o));
        start('audru way in', (g, o) => buildWay(world, g, shadows, o));
      }
      if (!mouth && Math.hypot(car.x - MOUTH[0], car.z - MOUTH[1]) < MOUTH_NEAR && world.ready(MOUTH[0], MOUTH[1]) && world.ready(...PYLON_A.c)) {
        mouth = true;
        start('audru road 102 end', (g, o) => buildMouth(world, g, shadows, o));
      }
    },
  };
}
