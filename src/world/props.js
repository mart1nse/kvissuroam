// Street furniture at the places where Mapillary detected it in street photos (CC BY-SA):
// street lights, poles, traffic lights and signs, benches, bins, bike racks, cabinets and zebra crossings.
// Everything in a sector is merged into a handful of meshes. Driving into a prop knocks it loose: it is
// cut out of the merged mesh and flies off as its own rigid body (see knock() below). Knocked props stay
// where they came to rest for the rest of the browser session (sessionStorage) and are back next time.
// Poles and signs lying on the road are driven over with a small thump rather than pushed along, and
// sometimes snap into two or three pieces, on the first impact or when a wheel rolls over them later.
import * as THREE from 'three';
import { feetBy, feetCame } from './feet.js';
import { cardOnlyAttrs, bytes3 } from './cardonly.js';
import { slim } from './slim.js';
import { createHouseCells } from './housecells.js';
import { letLent } from './loosecut.js';
import { stats } from '../stats.js';
import { greyBack } from './signback.js';
import { jobs } from '../jobs.js';
import { DATA, HEL, HML, RICH_LOOK, RICH_TOWN, RIGA } from '../city.js';
import { createStreetForms } from './streetforms.js';
import { fogBlack } from '../fogblack.js';
import { addRay, lampMat, poolsBack, rayCount, rayMesh } from './lightrays.js';

const LIGHT = 0, POLE = 1, SIGNAL = 2, BENCH = 3, BIN = 4, RACK = 5, BOX = 6, ZEBRA = 7, BOLLARD = 8, LANTERN = 9, SIGN0 = 10;
const FACES = 24;
// kinds past the sign faces: the white and blue striped post at raised crossings (Veski by Mandel)
const STRIPED = 40;
// Raadi park lamp (the rally stage, Martin's photo of 24 Nov): a slim galvanised pole of 6 m with a short
// arm and a flat head; PARKBIN is the one with the red dog-waste bin on it, by the pond
const PARK = 41, PARKBIN = 42;
// Narva mnt beside the Raadi rally start (Martin 26 Nov, his Street View shots and Mapillary's of May 2024,
// src/world/raadistart.js): the tall galvanised road lamp of 10 m with its long bent arm, the crossing's lamp with
// two short arms (one at the top, one half way up), the short post with a small head that lights a crossing from
// its island, and the blue and white striped post that carries a round blue sign on a traffic island's nose
// (keep right, pass either side)
const ROADLAMP = 43, CROSSLAMP = 44, ISLELAMP = 45, KEEPPOST = 46, EITHERPOST = 47;
// Küüni's park stretch past the first corner (Martin 27 Nov, "make them hittable", src/world/kuuni.js): the street's
// benches, the yellow kvass trailer by the Poe corner, the umbrella over its table and the stools under it
const KUUNIBENCH = 48, KVASS = 49, PARASOL = 50, STOOL = 51;
// The Pirita-Kose lap as raced in the 2000s (Martin 28 Nov 2026, an onboard lap of the 2005 race, src/world/tln/pirita.js):
// a tall yellow board on the outside before each big corner, a black hooked line on it showing which way the road goes
// (up from the foot and over at the top: CHEVL for a left-hander, CHEVR for a right). Plywood on two stubs: knocked flat.
const CHEVL = 52, CHEVR = 53;
// the same race's crowd barrier (src/world/tln/race2005.js): a 2 m steel panel, red and white, on two flat feet
const CROWD = 54;
// Lossi plats in front of Toompea castle (src/world/tln/castle.js): the black cast iron posts with a ball on top, and the
// same post with its chain sagging to the next one 1.8 m on along its +x (a knocked post takes its chain with it)
const IRONPOST = 55, IRONCHAIN = 56;
// Pirita tee's median (src/world/tln/piritatee.js): the tall road lamp with an arm out over each carriageway
const TWINLAMP = 57;
// the traffic lights at a crossing with lights (src/world/tln/tartupronksi.js, Martin 1 Dec 2026: "actual traffic lights
// where possible"): a grey post, the head toward the cars, the blue crossing sign under it and the walkers' head turned
// over the crossing, to the post's left (TLIGHT_L) or its right (TLIGHT_R)
const TLIGHT_L = 58, TLIGHT_R = 59;
// Hämeenlinna's streets (tools/fin/furniture.py, 22 Dec 2026): the wooden pole with a lamp on it that lights a street of
// houses there, two letter boxes on a post and a row of five on a rail at the roadside, a pair of wheelie bins
const WOODLAMP = 60, LETTERS = 61, LETTERROW = 62, WHEELIE = 63;
// a flagpole, as every other Finnish yard has: white, 9 m, with a ball on top (tools/hel/furniture.py)
const FLAGPOLE = 64;
// the steel mast that holds a tram's wires or a city street's hung lamps (the same tool): pale grey, 9 m, a wider foot
const MAST = 65;
// Riga's (tools/riga/furniture.py, 24 Dec 2026): the trolleybuses' steel pole, the same with a lamp and an arm out over the lane, the lamp that hangs
// on a wire over the middle of a street and the Old Town's iron lantern on a wall (a car meets neither of the two), the round advertising pillar, the
// lit poster, parcel lockers in three liveries, a cafe's table under a square umbrella, a planter
const POLELAMP = 66, HUNG = 68, WALLLAMP = 69, ADPILLAR = 70, POSTER = 71, LOCKER = 72, TERRACE = 73, PLANTER = 74, LOCKER2 = 75, LOCKER3 = 76, FLEXPOST = 77;      // (the last: the red plastic post of a row painted off in a carriageway)
// and what stands before the Old Town's cafes along its lanes (tools/riga/oldtown.py, 26 Dec 2026): two cane chairs at a small table with a candle, a slate
// with the day's lines, half a barrel of geraniums. All of it light: a car sends it flying
const BISTRO = 78, MENUBOARD = 79, TUB = 80;
const GUEST = -2;      // (what another file has set down and hands over to be knocked: `guests` below)
const isSign = (kind) => kind >= SIGN0 && kind < SIGN0 + FACES;

function part(geo, hex) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const c = new THREE.Color(hex);
  return { pos: g.attributes.position.array, nor: g.attributes.normal.array, uv: g.attributes.uv?.array, col: [c.r, c.g, c.b] };
}
const box = (w, h, d, x, y, z, hex) => part(new THREE.BoxGeometry(w, h, d).translate(x, y, z), hex);
const cyl = (r, h, x, y, z, hex, sides = 6) => part(new THREE.CylinderGeometry(r * 0.8, r, h, sides, 1, true).translate(x, y, z), hex);
// a square bar t thick from (y0, z0) to (y1, z1) in the plane the lamp's arm lies in
const beam = (y0, z0, y1, z1, t, hex) => part(new THREE.BoxGeometry(t, t, Math.hypot(y1 - y0, z1 - z0) + t * 0.6).rotateX(-Math.atan2(y1 - y0, z1 - z0)).translate(0, (y0 + y1) / 2, (z0 + z1) / 2), hex);
const GALV = 0xa9adb5, HEAD = 0x7c8089;

// local axes: +z is "forward" (towards the road for lights, the facing of a sign)
const SOLID = {
  [LIGHT]: [cyl(0.09, 8.2, 0, 4.1, 0, 0x55525e), box(0.09, 0.09, 1.9, 0, 8.15, 0.9, 0x55525e), box(0.3, 0.12, 0.7, 0, 8.08, 1.75, 0x3a3842)],
  [POLE]: [cyl(0.12, 8.5, 0, 4.25, 0, 0x5a4636)],
  [SIGNAL]: [cyl(0.07, 3.4, 0, 1.7, 0, 0x4a4852), box(0.32, 0.95, 0.28, 0, 3.0, 0.1, 0x16151a)],
  [BENCH]: [box(1.7, 0.08, 0.45, 0, 0.45, 0, 0x7a5230), box(1.7, 0.4, 0.06, 0, 0.75, -0.22, 0x7a5230), box(0.08, 0.45, 0.4, -0.75, 0.22, 0, 0x33323a), box(0.08, 0.45, 0.4, 0.75, 0.22, 0, 0x33323a)],
  [BIN]: [cyl(0.24, 0.85, 0, 0.43, 0, 0x2d4a3c, 8)],
  [RACK]: [box(1.6, 0.05, 0.05, 0, 0.8, 0, 0x8a8a94), box(0.05, 0.8, 0.05, -0.78, 0.4, 0, 0x8a8a94), box(0.05, 0.8, 0.05, 0.78, 0.4, 0, 0x8a8a94), box(0.05, 0.8, 0.05, 0, 0.4, 0, 0x8a8a94)],
  [BOX]: [box(0.8, 1.15, 0.35, 0, 0.58, 0, 0x7d8a84)],
  // short black street bollard with a reflective band
  [BOLLARD]: [cyl(0.075, 0.82, 0, 0.41, 0, 0x16161b, 8), cyl(0.08, 0.07, 0, 0.7, 0, 0xd8dde6, 8), cyl(0.09, 0.05, 0, 0.84, 0, 0x16161b, 8)],
  // white and blue striped square post with a dark cap, 0.93 m (the raised crossing before Mandel)
  [STRIPED]: [...Array.from({ length: 7 }, (_, k) => box(0.13, 0.13, 0.13, 0, 0.065 + k * 0.13, 0, k % 2 ? 0xfaf8ff : 0x2f5fb8)), box(0.15, 0.04, 0.15, 0, 0.93, 0, 0x26252b)],
  // old town lantern on a slim black post (Vallikraavi): light, falls at a touch
  [LANTERN]: [cyl(0.075, 3.3, 0, 1.65, 0, 0x24232a, 8), cyl(0.13, 0.5, 0, 0.25, 0, 0x24232a, 8),
    part(new THREE.CylinderGeometry(0.13, 0.2, 0.36, 4).rotateY(Math.PI / 4).translate(0, 3.47, 0), 0x24232a),
    part(new THREE.ConeGeometry(0.24, 0.2, 4).rotateY(Math.PI / 4).translate(0, 3.81, 0), 0x24232a)],
  sign: [cyl(0.035, 2.9, 0, 1.45, 0, 0x8a8a94, 5)],
  [PARK]: [cyl(0.065, 6, 0, 3, 0, 0x9c9fa8, 6), box(0.05, 0.05, 0.4, 0, 5.97, 0.18, 0x9c9fa8), box(0.17, 0.08, 0.5, 0, 5.98, 0.6, 0x8e9099)],
  BIN: [cyl(0.17, 0.5, 0, 0.72, 0.2, 0xc8261e, 8), cyl(0.18, 0.07, 0, 1.0, 0.2, 0x1b1a1f, 8)],
};
SOLID[PARKBIN] = [...SOLID[PARK], ...SOLID.BIN];
SOLID[ROADLAMP] = [cyl(0.105, 10, 0, 5, 0, GALV, 8), beam(9.95, 0, 10.5, 0.3, 0.08, GALV), beam(10.5, 0.3, 10.74, 0.95, 0.08, GALV), beam(10.74, 0.95, 10.8, 2.3, 0.07, GALV), box(0.26, 0.09, 0.72, 0, 10.79, 2.6, HEAD)];
SOLID[CROSSLAMP] = [cyl(0.105, 10, 0, 5, 0, GALV, 8), beam(9.9, 0, 10.2, 1.25, 0.07, GALV), box(0.24, 0.09, 0.6, 0, 10.22, 1.5, HEAD), beam(5.6, 0, 5.88, 1.1, 0.07, GALV), box(0.24, 0.09, 0.6, 0, 5.9, 1.35, HEAD)];
SOLID[TWINLAMP] = [...SOLID[ROADLAMP], beam(9.95, 0, 10.5, -0.3, 0.08, GALV), beam(10.5, -0.3, 10.74, -0.95, 0.08, GALV), beam(10.74, -0.95, 10.8, -2.3, 0.07, GALV), box(0.26, 0.09, 0.72, 0, 10.79, -2.6, HEAD)];
{ // (+x is the post's left as it faces +z)
  const post = [cyl(0.065, 3.9, 0, 1.95, 0, 0x9a9ea6, 8), box(0.36, 1.04, 0.24, 0, 3.27, 0.17, 0x17161b), box(0.5, 1.2, 0.03, 0, 3.27, 0.04, 0x17161b), box(0.08, 0.08, 0.14, 0, 3.27, 0.05, 0x55575d)];
  SOLID[TLIGHT_L] = [...post, box(0.24, 0.66, 0.26, 0.3, 2.35, 0, 0x17161b), box(0.18, 0.08, 0.08, 0.12, 2.35, 0, 0x55575d)];
  SOLID[TLIGHT_R] = [...post, box(0.24, 0.66, 0.26, -0.3, 2.35, 0, 0x17161b), box(0.18, 0.08, 0.08, -0.12, 2.35, 0, 0x55575d)];
}
SOLID[ISLELAMP] = [cyl(0.075, 6, 0, 3, 0, GALV, 8), box(0.2, 0.09, 0.62, 0, 6.03, 0.12, HEAD)];
// (seven bands of 0.17 m and a dark cap: 1.25 m, the round plate sits on top of it)
const stripedPost = [...Array.from({ length: 7 }, (_, k) => box(0.11, 0.17, 0.11, 0, 0.085 + k * 0.17, 0, k % 2 ? 0xf6f5f9 : 0x2a5cc0)), box(0.05, 0.3, 0.05, 0, 1.33, 0, 0x8a8a94)];
SOLID[KEEPPOST] = stripedPost; SOLID[EITHERPOST] = stripedPost;
// (the bench faces +z, its length along x; the trailer's and the umbrella's +z points to the Poe corner)
SOLID[KUUNIBENCH] = [box(2.0, 0.06, 0.45, 0, 0.45, 0.05, 0xa8806e), box(2.0, 0.44, 0.06, 0, 0.7, -0.2, 0xa8806e), box(0.08, 0.44, 0.5, -0.85, 0.22, 0, 0x34313f), box(0.08, 0.44, 0.5, 0.85, 0.22, 0, 0x34313f)];
SOLID[KVASS] = [
  part(new THREE.CylinderGeometry(1.0, 1.0, 3.4, 20, 1, true).rotateX(Math.PI / 2).translate(0, 1.55, 0), 0xf6c048),
  ...[-1.7, 1.7].map((z) => part(new THREE.SphereGeometry(1.0, 16, 10).scale(1, 1, 0.35).translate(0, 1.55, z), 0xf6c048)),
  box(1.6, 0.15, 3.6, 0, 0.525, 0, 0x4a4652),                                       // the chassis
  ...[-0.85, 0.85].map((x) => part(new THREE.CylinderGeometry(0.36, 0.36, 0.18, 14).rotateZ(Math.PI / 2).translate(x, 0.36, 0), 0x2a2830)),
  box(0.12, 0.1, 1.6, 0, 0.5, 2.6, 0x4a4652),                                       // the drawbar
  box(0.12, 0.6, 0.6, 0.95, 1.4, -1.2, 0xd9d4e0),                                   // the tap box
];
SOLID[PARASOL] = [part(new THREE.CylinderGeometry(0.035, 0.035, 2.4, 6, 1, true).translate(0, 1.2, 0), 0xe8e4ee), part(new THREE.ConeGeometry(1.5, 0.55, 8).translate(0, 2.45, 0), 0xe84a4a),
  box(0.7, 0.04, 0.7, 0, 0.74, 0, 0xe8e4ee), box(0.36, 0.04, 0.36, 0, 0.02, 0, 0x4c4858)];
// (the line's corner rounded a little and an arrow's tip at its end: Martin 29 Nov 2026, "add an arrow tip to the bend
// signs. also make it turn just a touch smoother than 90 degrees")
const INK = 0x141316;
const stroke = (x0, y0, x1, y1) => part(new THREE.BoxGeometry(Math.hypot(x1 - x0, y1 - y0) + 0.04, 0.085, 0.012).rotateZ(Math.atan2(y1 - y0, x1 - x0)).translate((x0 + x1) / 2, (y0 + y1) / 2, 0.031), INK);
const chevron = (side) => {
  const X = 0.19 * side, TOP = 1.86, R = 0.2, TIP = -0.37 * side, BASE = -0.17 * side;
  const out = [box(0.9, 2.1, 0.05, 0, 1.2, 0, 0xf0b416), box(0.08, 0.16, 0.06, -0.3, 0.08, 0, 0x2a2a2e), box(0.08, 0.16, 0.06, 0.3, 0.08, 0, 0x2a2a2e),
    stroke(X, 0.43, X, TOP - R)];
  // the corner: a quarter round of radius R in four pieces, from going up to going across
  const cx = X - R * side, cy = TOP - R;
  for (let k = 0; k < 4; k++) {
    const a0 = (k / 4) * Math.PI / 2, a1 = ((k + 1) / 4) * Math.PI / 2;
    out.push(stroke(cx + Math.cos(a0) * R * side, cy + Math.sin(a0) * R, cx + Math.cos(a1) * R * side, cy + Math.sin(a1) * R));
  }
  out.push(stroke(cx, TOP, BASE, TOP));
  // the arrow's tip
  const tri = new THREE.ShapeGeometry(new THREE.Shape([new THREE.Vector2(BASE, TOP + 0.13), new THREE.Vector2(TIP, TOP), new THREE.Vector2(BASE, TOP - 0.13)]));
  out.push(part(tri.translate(0, 0, 0.0372), INK));
  return out;
};
SOLID[CHEVL] = chevron(1); SOLID[CHEVR] = chevron(-1);
SOLID[CROWD] = [box(0.05, 1.1, 0.05, -0.98, 0.6, 0, 0x9a9ca2), box(0.05, 1.1, 0.05, 0.98, 0.6, 0, 0x9a9ca2), box(1.96, 0.05, 0.05, 0, 1.12, 0, 0x9a9ca2),
  ...Array.from({ length: 6 }, (_, k) => box(0.32, 0.82, 0.025, -0.81 + k * 0.324, 0.63, 0, k % 2 ? 0xf2f0ec : 0xc8242c)),
  box(0.08, 0.05, 0.7, -0.98, 0.025, 0, 0x55575d), box(0.08, 0.05, 0.7, 0.98, 0.025, 0, 0x55575d)];
SOLID[IRONPOST] = [part(new THREE.CylinderGeometry(0.075, 0.1, 0.8, 8, 1, true).translate(0, 0.4, 0), 0x17161b), part(new THREE.CylinderGeometry(0.125, 0.125, 0.07, 8).translate(0, 0.035, 0), 0x17161b),
  part(new THREE.CylinderGeometry(0.095, 0.095, 0.06, 8).translate(0, 0.78, 0), 0x17161b), part(new THREE.SphereGeometry(0.08, 8, 5).translate(0, 0.88, 0), 0x17161b)];
{ // the chain: four links' worth of bar along a sag of 0.22 m, from this post to the next
  const y = (t) => 0.74 - 0.88 * t * (1 - t), x = (t) => 0.08 + 1.64 * t, links = [];
  for (let k = 0; k < 4; k++) {
    const t0 = k / 4, t1 = (k + 1) / 4, dx = x(t1) - x(t0), dy = y(t1) - y(t0);
    links.push(part(new THREE.BoxGeometry(Math.hypot(dx, dy) + 0.02, 0.035, 0.035).rotateZ(Math.atan2(dy, dx)).translate((x(t0) + x(t1)) / 2, (y(t0) + y(t1)) / 2, 0), 0x1d1c22));
  }
  SOLID[IRONCHAIN] = [...SOLID[IRONPOST], ...links];
}
{
  const WOOD = 0x6b594d, bx = (x, hex, y = 1.02, k = 1) => [box(0.34 * k, 0.4, 0.3, x, y, 0.02, hex), box(0.37 * k, 0.045, 0.35, x, y + 0.215, 0.03, 0x4b4a55), box(0.22 * k, 0.035, 0.012, x, y + 0.1, 0.174, 0x2b2a32)];
  SOLID[WOODLAMP] = [cyl(0.13, 8.9, 0, 4.45, 0, WOOD, 7), beam(7.7, 0.08, 8.2, 1.15, 0.06, 0x8a8c96), box(0.22, 0.09, 0.62, 0, 8.24, 1.42, 0x5d5c68)];
  SOLID[LETTERS] = [box(0.09, 0.95, 0.09, 0, 0.475, 0, WOOD), ...bx(-0.2, 0x56705f), ...bx(0.2, 0x8d8f9c)];
  SOLID[LETTERROW] = [box(0.09, 0.85, 0.09, -0.8, 0.425, 0, WOOD), box(0.09, 0.85, 0.09, 0.8, 0.425, 0, WOOD), box(2.05, 0.07, 0.12, 0, 0.81, 0, WOOD),
    ...bx(-0.8, 0x3f3f4a), ...bx(-0.4, 0x56705f), ...bx(0, 0xa8a6b0), ...bx(0.4, 0x7c5460), ...bx(0.8, 0x4d6a80)];
  const bin = (x, z, lid) => [box(0.54, 0.86, 0.6, x, 0.5, z, 0x55565f), box(0.58, 0.07, 0.72, x, 0.965, z, lid), box(0.46, 0.05, 0.06, x, 0.93, z - 0.38, 0x3a3a43), box(0.52, 0.16, 0.12, x, 0.09, z - 0.26, 0x26262c)];
  SOLID[WHEELIE] = [...bin(-0.34, 0, 0x4f7060), ...bin(0.33, 0.04, 0x7b6a55)];
}
SOLID[FLAGPOLE] = [cyl(0.055, 9, 0, 4.5, 0, 0xf1efee, 7), part(new THREE.SphereGeometry(0.09, 7, 5).translate(0, 9.05, 0), 0xd9b45a), box(0.16, 0.5, 0.12, 0, 0.25, 0, 0x8d8f9c)];
SOLID[MAST] = [cyl(0.11, 9, 0, 4.5, 0, 0xb4b8bb, 9), cyl(0.15, 1.5, 0, 0.75, 0, 0xa6aaae, 9), cyl(0.125, 0.12, 0, 9.05, 0, 0x8d8f9c, 9)];
SOLID[STOOL] = [box(0.42, 0.04, 0.42, 0, 0.46, 0, 0x4c4858), part(new THREE.CylinderGeometry(0.035, 0.035, 0.44, 6, 1, true).translate(0, 0.22, 0), 0x4c4858), box(0.3, 0.03, 0.3, 0, 0.015, 0, 0x4c4858)];
const GLOW = {
  [LIGHT]: box(0.24, 0.05, 0.6, 0, 8.0, 1.75, 0xffe2a8),
  [LANTERN]: box(0.16, 0.16, 0.16, 0, 3.5, 0, 0xffe2a8),
  [PARK]: box(0.13, 0.02, 0.4, 0, 5.93, 0.62, 0xfff0d0),
};
GLOW[PARKBIN] = GLOW[PARK];
GLOW[ROADLAMP] = [box(0.2, 0.03, 0.6, 0, 10.73, 2.6, 0xfff0d0)];
GLOW[WOODLAMP] = [box(0.17, 0.03, 0.5, 0, 8.18, 1.42, 0xffecc6)];
GLOW[TWINLAMP] = [...GLOW[ROADLAMP], box(0.2, 0.03, 0.6, 0, 10.73, -2.6, 0xfff0d0)];
GLOW[CROSSLAMP] = [box(0.18, 0.03, 0.5, 0, 10.16, 1.5, 0xfff0d0), box(0.18, 0.03, 0.5, 0, 5.84, 1.35, 0xfff0d0)];
GLOW[ISLELAMP] = [box(0.15, 0.03, 0.5, 0, 5.97, 0.12, 0xfff0d0)];
const POOL = part(new THREE.PlaneGeometry(13, 13).rotateX(-Math.PI / 2).translate(0, 0.07, 1.75), 0xffffff);
// the pool of light under each kind of lamp that has one (the taller the lamp, the wider)
const POOLS = {
  [LIGHT]: POOL, [WOODLAMP]: POOL,
  [ROADLAMP]: part(new THREE.PlaneGeometry(16, 16).rotateX(-Math.PI / 2).translate(0, 0.07, 2.6), 0xffffff),
  [CROSSLAMP]: part(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2).translate(0, 0.07, 1.5), 0xffffff),
  [TWINLAMP]: part(new THREE.PlaneGeometry(16, 21).rotateX(-Math.PI / 2).translate(0, 0.07, 0), 0xffffff),
};
// (and the same laid over the ground's own shape, in a city whose streets are steep and whose kerbs stand up (`drape`,
// Hämeenlinna): a flat sheet went under the road's slope there in ragged pieces)
const DRAPED = {
  [LIGHT]: part(new THREE.PlaneGeometry(13, 13, 4, 4).rotateX(-Math.PI / 2).translate(0, 0, 1.75), 0xffffff),
  [ROADLAMP]: part(new THREE.PlaneGeometry(16, 16, 4, 4).rotateX(-Math.PI / 2).translate(0, 0, 2.6), 0xffffff),
};
DRAPED[WOODLAMP] = DRAPED[LIGHT];
const PLATE = part(new THREE.PlaneGeometry(0.72, 0.72).translate(0, 2.5, 0.05), 0xffffff);
// kinds that are a post of their own with one sign face on it: [atlas column, how far below the usual 2.5 m]
const FACED = { [KEEPPOST]: [13, 0.92], [EITHERPOST]: [22, 0.92], [TLIGHT_L]: [7, 0.85], [TLIGHT_R]: [7, 0.85] };

// Poles can snap. Each pole-like kind is its shaft (radius at the foot, height, colour, sides) plus the
// parts that sit on top of it and go with the top piece when it breaks.
const SHAFT = {
  [LIGHT]: { r: 0.09, h: 8.2, hex: 0x55525e, sides: 6, top: SOLID[LIGHT].slice(1), glow: [GLOW[LIGHT]] },
  [POLE]: { r: 0.12, h: 8.5, hex: 0x5a4636, sides: 6, top: [] },
  [SIGNAL]: { r: 0.07, h: 3.4, hex: 0x4a4852, sides: 6, top: SOLID[SIGNAL].slice(1) },
  [LANTERN]: { r: 0.075, h: 3.3, hex: 0x24232a, sides: 8, top: SOLID[LANTERN].slice(1), glow: [GLOW[LANTERN]] },
  sign: { r: 0.035, h: 2.9, hex: 0x8a8a94, sides: 5, top: [], plate: true },
  [PARK]: { r: 0.065, h: 6, hex: 0x9c9fa8, sides: 6, top: SOLID[PARK].slice(1), glow: [GLOW[PARK]] },
};
// (low: parts fixed to the foot of the pole, which stay with the bottom piece when it snaps)
SHAFT[PARKBIN] = { ...SHAFT[PARK], low: SOLID.BIN };
for (const [k, r, h] of [[ROADLAMP, 0.105, 10], [CROSSLAMP, 0.105, 10], [ISLELAMP, 0.075, 6], [TWINLAMP, 0.105, 10]]) SHAFT[k] = { r, h, hex: GALV, sides: 8, top: SOLID[k].slice(1), glow: GLOW[k] };
SHAFT[FLAGPOLE] = { r: 0.055, h: 9, hex: 0xf1efee, sides: 7, top: SOLID[FLAGPOLE].slice(1, 2), low: SOLID[FLAGPOLE].slice(2) };
SHAFT[MAST] = { r: 0.11, h: 9, hex: 0xb4b8bb, sides: 9, top: SOLID[MAST].slice(2), low: SOLID[MAST].slice(1, 2) };
SHAFT[WOODLAMP] = { r: 0.13, h: 8.9, hex: 0x6b594d, sides: 7, top: SOLID[WOODLAMP].slice(1), glow: GLOW[WOODLAMP] };
for (const k of [TLIGHT_L, TLIGHT_R]) SHAFT[k] = { r: 0.065, h: 3.9, hex: 0x9a9ea6, sides: 8, top: SOLID[k].slice(1) };
if (RIGA) {      // Riga's: plain shapes for afar, Blender's near the car (public/data/riga/bake/street.bin, tools/riga/blender/street.py)
  const SAGE = 0x8f9a96, IRON = 0x26262d, drum = (r0, r1, h, y, hex, n = 8, open = true) => part(new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, y + h / 2, 0), hex);
  SOLID[POLELAMP] = [cyl(0.085, 2.4, 0, 7.5, 0, SAGE, 7), beam(8.5, 0, 9.15, 1.9, 0.06, SAGE), box(0.26, 0.1, 0.7, 0, 9.18, 2.15, HEAD)];      // (on a pole that the wires hang from: src/world/hel/rails.js)
  SOLID[HUNG] = [drum(0.27, 0.1, 0.2, 7.0, 0x5f636d, 10), drum(0.1, 0.08, 0.16, 7.2, 0x4d5059, 6)];
  SOLID[WALLLAMP] = [box(0.05, 0.62, 0.05, 0, 3.5, 0.03, IRON), beam(3.35, 0.02, 3.42, 0.62, 0.035, IRON), beam(3.75, 0.02, 3.44, 0.5, 0.025, IRON), part(new THREE.CylinderGeometry(0.17, 0.1, 0.4, 6, 1, true).translate(0, 3.68, 0.62), IRON),
    part(new THREE.ConeGeometry(0.21, 0.2, 6).translate(0, 3.98, 0.62), IRON)];
  SOLID[ADPILLAR] = [drum(0.68, 0.68, 0.35, 0, 0x5f6470, 14), drum(0.6, 0.6, 2.35, 0.35, 0xe9dfe2, 14), drum(0.74, 0.74, 0.14, 2.7, 0x5f6470, 14, false), drum(0.62, 0.2, 0.42, 2.84, 0x5f6470, 14), part(new THREE.SphereGeometry(0.17, 8, 6).translate(0, 3.38, 0), 0x5f6470),
    ...[[0, 0xe8a6b4], [1.35, 0x86c4c4], [2.6, 0xf0c98e], [3.9, 0xa9a0d8], [5.1, 0xf3ece9]].map(([a, hex]) => part(new THREE.BoxGeometry(0.62, 1.7, 0.05).translate(0, 1.5, 0.585).rotateY(a), hex))];
  SOLID[POSTER] = [box(1.32, 1.98, 0.14, 0, 1.55, 0, 0x4a4d57), box(0.16, 0.6, 0.12, 0, 0.3, 0, 0x4a4d57), box(0.7, 0.05, 0.4, 0, 0.025, 0, 0x4a4d57)];
  for (const [k, hex, pale] of [[LOCKER, 0xf08a3c, 0xf1ede8], [LOCKER2, 0xc9384a, 0xf1ede8], [LOCKER3, 0xf2c33e, 0xe9e7ec]]) SOLID[k] = [box(2.6, 2.05, 0.6, 0, 1.08, 0, pale), box(0.62, 2.05, 0.63, 0, 1.08, 0, hex), box(2.75, 0.12, 0.95, 0, 2.2, 0.12, hex), box(2.6, 0.06, 0.6, 0, 0.03, 0, 0x5a5c66)];
  const CREAM = 0xf5ead9, chair = (x, z) => [box(0.42, 0.04, 0.42, x, 0.45, z, 0xb58a63), box(0.42, 0.4, 0.04, x, 0.68, z + Math.sign(z) * 0.2, 0xb58a63), box(0.05, 0.43, 0.36, x - 0.17, 0.22, z, 0x4a4650), box(0.05, 0.43, 0.36, x + 0.17, 0.22, z, 0x4a4650)];
  SOLID[TERRACE] = [drum(0.03, 0.03, 2.35, 0, 0xd8c9b4, 6), part(new THREE.ConeGeometry(2.05, 0.6, 4, 1, true).rotateY(Math.PI / 4).translate(0, 2.62, 0), CREAM), box(2.9, 0.16, 0.02, 0, 2.26, 1.45, CREAM), box(2.9, 0.16, 0.02, 0, 2.26, -1.45, CREAM), box(0.02, 0.16, 2.9, 1.45, 2.26, 0, CREAM), box(0.02, 0.16, 2.9, -1.45, 2.26, 0, CREAM),
    box(0.8, 0.04, 0.8, 0, 0.74, 0, 0xc79c74), ...chair(0, 0.75), ...chair(0, -0.75)];
  SOLID[PLANTER] = [part(new THREE.CylinderGeometry(0.5, 0.36, 0.55, 8, 1, true).translate(0, 0.275, 0), 0xa9a4ac), part(new THREE.SphereGeometry(0.46, 7, 4, 0, 7, 0, 1.7).translate(0, 0.52, 0), 0x6f9a62), part(new THREE.SphereGeometry(0.3, 6, 4, 0, 7, 0, 1.5).translate(0.08, 0.72, 0.05), 0xe58fae)];
  SOLID[FLEXPOST] = [drum(0.045, 0.04, 0.78, 0.03, 0xd8443c, 7), drum(0.047, 0.047, 0.1, 0.48, 0xf4f1ee, 7), drum(0.047, 0.047, 0.1, 0.63, 0xf4f1ee, 7), drum(0.13, 0.1, 0.04, 0, 0x2c2a31, 8, false)];
  SOLID[BISTRO] = [drum(0.3, 0.3, 0.035, 0.71, 0xe9e2dc, 8, false), drum(0.025, 0.025, 0.71, 0, 0x35323c, 5), ...[0.58, -0.58].flatMap((z) => [drum(0.2, 0.2, 0.03, 0.44, 0xc08a5a, 7, false), drum(0.16, 0.14, 0.44, 0, 0x8a633f, 4)].map((p) => ({ ...p, pos: p.pos.map((v, i) => (i % 3 === 2 ? v + z : v)) })).concat(box(0.36, 0.38, 0.03, 0, 0.66, z * 1.33, z > 0 ? 0x6d7a52 : 0xc08a5a)))];
  SOLID[MENUBOARD] = [box(0.58, 1.12, 0.03, 0, 0.57, 0.12, 0x2c3038), box(0.58, 1.12, 0.03, 0, 0.57, -0.12, 0x2c3038)];
  SOLID[TUB] = [drum(0.28, 0.33, 0.47, 0, 0x8a6446, 9), part(new THREE.SphereGeometry(0.36, 7, 4, 0, 7, 0, 1.7).translate(0, 0.44, 0), 0x5f8a55), part(new THREE.SphereGeometry(0.24, 6, 4, 0, 7, 0, 1.5).translate(0.05, 0.62, 0.04), 0xc9485a)];
  for (const p of SOLID[LIGHT].slice(0, -1)) p.col = part(new THREE.BoxGeometry(), 0x9aa0a8).col;      // (its lamp posts are galvanised, not dark)
  SHAFT[LIGHT].hex = 0x9aa0a8;
  GLOW[POLELAMP] = [box(0.2, 0.03, 0.6, 0, 9.12, 2.15, 0xffecd0)];
  GLOW[HUNG] = [part(new THREE.CylinderGeometry(0.2, 0.24, 0.07, 10).translate(0, 6.97, 0), 0xffe6b8)];
  GLOW[WALLLAMP] = [part(new THREE.CylinderGeometry(0.135, 0.085, 0.3, 6).translate(0, 3.68, 0.62), 0xffdf9f)];
  GLOW[POSTER] = [[0, 0xf4c7cf], [1, 0xa9d8dc]].flatMap(([k, hex]) => { const s = k ? -1 : 1; return [box(1.12, 1.76, 0.02, 0, 1.55, s * 0.075, hex), box(1.12, 0.5, 0.02, 0, 1.0, s * 0.08, k ? 0xf6d9a8 : 0x9d8fd6), box(0.6, 0.34, 0.02, s * 0.12, 1.95, s * 0.082, 0xfdf6ee)]; });
  POOLS[POLELAMP] = part(new THREE.PlaneGeometry(15, 15).rotateX(-Math.PI / 2).translate(0, 0.07, 2.3), 0xffffff);
  POOLS[HUNG] = part(new THREE.PlaneGeometry(14, 14).rotateX(-Math.PI / 2).translate(0, 0.07, 0), 0xffffff);
  POOLS[WALLLAMP] = part(new THREE.PlaneGeometry(7, 7).rotateX(-Math.PI / 2).translate(0, 0.07, 0.9), 0xffffff);
  DRAPED[POLELAMP] = part(new THREE.PlaneGeometry(15, 15, 4, 4).rotateX(-Math.PI / 2).translate(0, 0, 2.3), 0xffffff);
  DRAPED[HUNG] = part(new THREE.PlaneGeometry(14, 14, 4, 4).rotateX(-Math.PI / 2), 0xffffff);
  DRAPED[WALLLAMP] = part(new THREE.PlaneGeometry(6, 5, 3, 3).rotateX(-Math.PI / 2).translate(0, 0, 2.2), 0xffffff);
}
// how wide (half) and how high each kind stands in a lamp's way
const STANDS = { [LIGHT]: [0.09, 8.2], [POLE]: [0.12, 8.5], [SIGNAL]: [0.13, 3.45], [BIN]: [0.23, 0.85], [BOX]: [0.34, 1.15], [BOLLARD]: [0.08, 0.86], [LANTERN]: [0.09, 3.6], [STRIPED]: [0.08, 0.95], [PARK]: [0.065, 6], [PARKBIN]: [0.07, 6],
  [ROADLAMP]: [0.1, 10], [CROSSLAMP]: [0.1, 10], [TWINLAMP]: [0.1, 10], [ISLELAMP]: [0.075, 6], [KEEPPOST]: [0.1, 1.9], [EITHERPOST]: [0.1, 1.9], [TLIGHT_L]: [0.12, 3.85], [TLIGHT_R]: [0.12, 3.85], [WOODLAMP]: [0.13, 8.9],
  [LETTERS]: [0.3, 1.2], [WHEELIE]: [0.5, 1.1], [FLAGPOLE]: [0.06, 9], [MAST]: [0.12, 9], [PLANTER]: [0.45, 0.8] };
const shaftOf = (kind) => (isSign(kind) ? SHAFT.sign : SHAFT[kind]);
// a pole of the trams' and trolleybuses' wires (src/world/hel/rails.js draws it standing), h m high, its arm reaching so far out over the tracks
const bar3 = (y0, z0, y1, z1, t, hex) => part(new THREE.BoxGeometry(t * 2, t * 2, Math.hypot(y1 - y0, z1 - z0)).rotateX(-Math.atan2(y1 - y0, z1 - z0)).translate(0, (y0 + y1) / 2, (z0 + z1) / 2), hex);
export const poleShaft = (h, reach) => ({
  r: 0.1, h, hex: 0x8d9894, sides: 7, low: [part(new THREE.CylinderGeometry(0.125, 0.135, 1.5, 7).translate(0, 0.75, 0), 0x7a8380)],
  top: [part(new THREE.CylinderGeometry(0.03, 0.09, 0.12, 7).translate(0, h + 0.06, 0), 0x7a8380), ...(reach ? [bar3(h - 0.9, 0.05, h - 0.78, reach + 0.4, 0.032, 0x8d9894), bar3(h - 0.1, 0.05, h - 0.78, reach * 0.72, 0.012, 0x6f7678)] : [])],
});
// the stretch of a shaft between heights y0 and y1 (it tapers to 0.8 of its radius at the top)
function shaftPiece(sh, y0, y1) {
  const r = (y) => sh.r * (1 - 0.2 * y / sh.h);
  return part(new THREE.CylinderGeometry(r(y1), r(y0), y1 - y0, sh.sides, 1, true).translate(0, (y0 + y1) / 2, 0), sh.hex);
}

// sign faces in one strip: speed, prohibit, no entry, mandatory, warning, yield, priority, crossing, info, stop,
// speed 40, parking, speed 30, keep right, 20 km/h zone, no parking zone, steep hill (%), children, no stopping,
// no parking, bus stop (in Hämeenlinna 14 to 16 are 60, 70 and 80 km/h: tools/fin/signs.py)
function signAtlas() {
  const S = 96, cv = document.createElement('canvas');
  cv.width = S * FACES; cv.height = S;
  const c = cv.getContext('2d');
  const at = (i) => { c.setTransform(1, 0, 0, 1, i * S + S / 2, S / 2); };
  const disc = (r, fill) => { c.beginPath(); c.arc(0, 0, r, 0, 7); c.fillStyle = fill; c.fill(); };
  const poly = (pts, fill) => { c.beginPath(); pts.forEach(([x, y], k) => (k ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.fillStyle = fill; c.fill(); };
  const red = '#d6263c', blue = '#1f55b5', white = '#f4f2f0', yellow = '#f5c228';
  // (Finland: prohibitions, limits, yield and warnings on a yellow field, Hämeenlinna's pages)
  const field = HML || HEL ? '#f3c63a' : white;
  at(0); disc(44, red); disc(33, field); c.fillStyle = '#18161c'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('50', 0, 2);
  at(1); disc(44, red); disc(33, field); c.rotate(-0.78); c.fillStyle = red; c.fillRect(-36, -5, 72, 10);
  at(2); disc(44, red); c.fillStyle = white; c.fillRect(-30, -8, 60, 16);
  at(3); disc(44, blue); poly([[0, -28], [20, -2], [8, -2], [8, 28], [-8, 28], [-8, -2], [-20, -2]], white);
  at(4); poly([[0, -44], [46, 38], [-46, 38]], red); poly([[0, -24], [28, 28], [-28, 28]], field); c.fillStyle = '#18161c'; c.fillRect(-3, -6, 6, 20); c.fillRect(-3, 18, 6, 6);
  at(5); poly([[-46, -38], [46, -38], [0, 44]], red); poly([[-28, -27], [28, -27], [0, 24]], field);
  at(6); poly([[0, -46], [46, 0], [0, 46], [-46, 0]], white); poly([[0, -32], [32, 0], [0, 32], [-32, 0]], yellow);
  at(7); c.fillStyle = blue; c.fillRect(-42, -42, 84, 84); poly([[0, -30], [32, 28], [-32, 28]], white); c.fillStyle = '#18161c'; c.fillRect(-4, -8, 8, 22); disc(0, '#000'); c.beginPath(); c.arc(0, -14, 5, 0, 7); c.fill();
  at(8); c.fillStyle = blue; c.fillRect(-42, -42, 84, 84); c.fillStyle = white; c.font = 'bold 54px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('i', 0, 4);
  at(9); poly([[-19, -46], [19, -46], [46, -19], [46, 19], [19, 46], [-19, 46], [-46, 19], [-46, -19]], red); c.fillStyle = white; c.font = 'bold 26px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('STOP', 0, 2);
  at(10); disc(44, red); disc(33, field); c.fillStyle = '#18161c'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('40', 0, 2);
  at(11); c.fillStyle = blue; c.fillRect(-40, -44, 80, 88); c.fillStyle = white; c.font = 'bold 62px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('P', 0, 4);
  at(13); disc(44, blue); c.rotate(Math.PI * 0.75); poly([[0, -30], [20, -4], [8, -4], [8, 28], [-8, 28], [-8, -4], [-20, -4]], white); c.setTransform(1, 0, 0, 1, 0, 0);
  for (const k of [14, 15]) {                    // zone signs: a white board, ALA over the roundel
    at(k); c.fillStyle = '#18161c'; c.fillRect(-38, -47, 76, 94); c.fillStyle = white; c.fillRect(-35, -44, 70, 88);
    c.fillStyle = '#18161c'; c.font = 'bold 17px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('ALA', 0, -33);
    c.setTransform(1, 0, 0, 1, k * S + S / 2, S / 2 + 9);
    if (k === 14) { disc(30, red); disc(22, white); c.fillStyle = '#18161c'; c.font = 'bold 25px sans-serif'; c.fillText('20', 0, 1); }
    else { disc(30, red); disc(23, blue); c.rotate(0.78); c.fillStyle = red; c.fillRect(-4, -26, 8, 52); c.setTransform(1, 0, 0, 1, 0, 0); }
  }
  // steep climb: the wedge of a hill and the per cent sign
  at(16); poly([[0, -44], [46, 38], [-46, 38]], red); poly([[0, -24], [28, 28], [-28, 28]], field); poly([[-20, 24], [16, 24], [16, 4]], '#18161c'); c.fillStyle = '#18161c'; c.font = 'bold 15px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('12%', -3, 5);
  // children: two running figures
  at(17); poly([[0, -44], [46, 38], [-46, 38]], red); poly([[0, -24], [28, 28], [-28, 28]], field);
  for (const [fx, fh] of [[-7, 1], [8, 0.8]]) { c.fillStyle = '#18161c'; c.beginPath(); c.arc(fx, 2 - 9 * fh, 4 * fh, 0, 7); c.fill(); poly([[fx - 3 * fh, 6 - 4 * fh], [fx + 4 * fh, 6 - 4 * fh], [fx + 5 * fh, 16], [fx + 9 * fh, 25], [fx + 5 * fh, 25], [fx, 17], [fx - 6 * fh, 25], [fx - 9 * fh, 24], [fx - 3 * fh, 14]], '#18161c'); }
  // no stopping (cross) and no parking (one bar)
  at(18); disc(44, red); disc(34, blue); c.fillStyle = red; c.rotate(0.785); c.fillRect(-36, -5, 72, 10); c.rotate(-1.57); c.fillRect(-36, -5, 72, 10);
  at(19); disc(44, red); disc(34, blue); c.fillStyle = red; c.rotate(0.785); c.fillRect(-36, -5, 72, 10);
  // bus stop
  at(20); c.fillStyle = blue; c.fillRect(-40, -44, 80, 88); c.fillStyle = white; c.fillRect(-27, -30, 54, 60); c.fillStyle = '#18161c'; c.fillRect(-20, -18, 40, 30); c.fillStyle = white; c.fillRect(-16, -14, 32, 12); c.fillStyle = '#18161c'; c.beginPath(); c.arc(-11, 15, 5, 0, 7); c.arc(11, 15, 5, 0, 7); c.fill();
  at(12); disc(44, red); disc(33, field); c.fillStyle = '#18161c'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('30', 0, 2);
  // shared path for walkers and cyclists: a walker over a bicycle
  at(21); disc(44, blue); c.fillStyle = white;
  c.beginPath(); c.arc(0, -31, 4.5, 0, 7); c.fill(); poly([[-4, -25], [4, -25], [5, -15], [9, -5], [5, -5], [0, -13], [-5, -5], [-9, -5], [-5, -15]], white);
  c.strokeStyle = white; c.lineWidth = 3.5;
  for (const wx of [-13, 13]) { c.beginPath(); c.arc(wx, 22, 9, 0, 7); c.stroke(); }
  c.beginPath(); c.moveTo(-13, 22); c.lineTo(-4, 9); c.lineTo(8, 9); c.lineTo(13, 22); c.moveTo(-4, 9); c.lineTo(2, 22); c.lineTo(8, 9); c.moveTo(-7, 6); c.lineTo(-1, 6); c.moveTo(8, 9); c.lineTo(10, 5); c.lineTo(15, 5); c.stroke();
  // pass on either side: two arrows slanting down and apart
  at(22); disc(44, blue);
  for (const k of [-1, 1]) { c.setTransform(1, 0, 0, 1, 22 * S + S / 2, S / 2); c.translate(k * 15, 2); c.rotate(Math.PI - k * 0.6); poly([[0, -27], [15, -6], [6, -6], [6, 22], [-6, 22], [-6, -6], [-15, -6]], white); }
  // lanes ahead (Narva mnt before the Raadi crossing): a white board, straight on from one lane, the other joins it
  at(23); c.fillStyle = '#18161c'; c.fillRect(-40, -44, 80, 88); c.fillStyle = white; c.fillRect(-37, -41, 74, 82);
  poly([[-16, -32], [-4, -14], [-12, -14], [-12, 32], [-20, 32], [-20, -14], [-28, -14]], '#18161c');
  poly([[20, 32], [12, 32], [12, 4], [-2, -8], [-2, 0], [-10, -18], [10, -20], [4, -14], [20, 0]], '#18161c');
  if (RIGA) {
    // Latvia's: the crossing (536), the living zone (533), 70 and 90 km/h and the one-way street where Estonia's zone, hill and lane boards are
    for (const k of [7, 14, 15, 16, 23]) { c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(k * S, 0, S, S); }
    at(7); c.fillStyle = blue; c.fillRect(-42, -42, 84, 84); poly([[0, -32], [34, 30], [-34, 30]], white);
    c.fillStyle = '#18161c'; c.beginPath(); c.arc(1, -13, 4, 0, 7); c.fill();
    poly([[-3, -8], [4, -8], [6, 3], [11, 14], [7, 15], [2, 6], [-3, 15], [-8, 14], [-3, 3]], '#18161c');
    for (const bx of [-20, -6, 8]) c.fillRect(bx, 20, 10, 5);
    at(14); c.fillStyle = blue; c.fillRect(-46, -36, 92, 72); c.fillStyle = white;      // (a grown-up and a child at play, a house, a car)
    poly([[14, 30], [14, -10], [28, -24], [42, -10], [42, 30]], white); c.fillStyle = blue; c.fillRect(23, -4, 10, 10); c.fillRect(24, 14, 8, 16); c.fillStyle = white;
    c.beginPath(); c.arc(-28, -20, 5, 0, 7); c.arc(-8, -5, 4, 0, 7); c.fill(); poly([[-34, -13], [-22, -13], [-20, 4], [-23, 26], [-28, 26], [-28, 8], [-31, 26], [-36, 26], [-34, 4]], white); poly([[-13, 0], [-3, 0], [2, 9], [-3, 12], [-3, 25], [-7, 25], [-9, 14], [-14, 24], [-17, 21], [-12, 11]], white);
    c.beginPath(); c.arc(-1, 28, 3, 0, 7); c.fill();
    for (const [k, v] of [[15, '70'], [16, '90']]) { at(k); disc(44, red); disc(33, field); c.fillStyle = '#18161c'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(v, 0, 2); }
    at(23); c.fillStyle = blue; c.fillRect(-42, -42, 84, 84); poly([[0, -32], [22, -6], [8, -6], [8, 32], [-8, 32], [-8, -6], [-22, -6]], white);
  }
  // Hämeenlinna has no Estonian zone, hill or lane boards: those three columns are its 60, 70 and 80 km/h
  if (HML || HEL) {
    // the crossing: a walker on the white triangle over three bars of a zebra (Finland's E1)
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(7 * S, 0, S, S);
    at(7); c.fillStyle = blue; c.fillRect(-42, -42, 84, 84); poly([[0, -32], [34, 30], [-34, 30]], white);
    c.fillStyle = '#18161c'; c.beginPath(); c.arc(1, -13, 4, 0, 7); c.fill();
    poly([[-3, -8], [4, -8], [6, 3], [11, 14], [7, 15], [2, 6], [-3, 15], [-8, 14], [-3, 3]], '#18161c');
    for (const bx of [-20, -6, 8]) c.fillRect(bx, 20, 10, 5);
    for (const [k, v] of [[14, '60'], [15, '70'], [16, '80']]) {
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(k * S, 0, S, S);
      at(k); disc(44, red); disc(33, field); c.fillStyle = '#18161c'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(v, 0, 2);
    }
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function poolTexture() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 64;
  const c = cv.getContext('2d'), g = c.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,214,150,0.55)'); g.addColorStop(0.4, 'rgba(255,170,150,0.2)'); g.addColorStop(1, 'rgba(255,120,200,0)');
  c.fillStyle = g; c.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// (the numbers go straight into float arrays that double as they fill: a square of the centre holds over a
// thousand lamps, posts and signs since Tallinn's base map, 1 Dec 2026, and plain arrays of them, eight bytes a
// number and copied as they grew, made enough garbage to double the short hitches on a drive through it)
// (and the arrays of the square before are written over again: a new array of a megabyte is mostly the computer clearing it, 72 of
// a drive's 200 ms of lamps and signs, 23 Dec 2026. Given up when no square has come for ten seconds)
const spare = [];
let spareOut = 0;
function giveBack(a) {
  if (a.length < 4096 || spare.length > 11) return;
  spare.push(a); spare.sort((p, q) => p.length - q.length);
  clearTimeout(spareOut); spareOut = setTimeout(() => { spare.length = 0; }, 10000);
}
class Grow {
  constructor(n) { this.a = null; this.n0 = n; this.length = 0; }
  // a bigger array, k numbers at least: a spare one that holds twice as much, else a new one
  more(k) {
    const need = Math.max(this.a ? this.a.length * 2 : this.n0, this.length + k);
    let i = 0;
    while (i < spare.length && spare[i].length < need) i++;
    const b = i < spare.length ? spare.splice(i, 1)[0] : new Float32Array(need);
    if (this.a) { b.set(this.length === this.a.length ? this.a : this.a.subarray(0, this.length)); giveBack(this.a); }
    this.a = b;
  }
  push3(x, y, z) {
    if (this.a === null || this.length + 3 > this.a.length) this.more(3);
    const a = this.a, n = this.length;
    a[n] = x; a[n + 1] = y; a[n + 2] = z;
    this.length = n + 3;
  }
  push2(x, y) {
    if (this.a === null || this.length + 2 > this.a.length) this.more(2);
    this.a[this.length] = x; this.a[this.length + 1] = y;
    this.length += 2;
  }
  // room for k numbers more, to be written straight into `a` from `length` on
  room(k) {
    if (this.a === null || this.length + k > this.a.length) this.more(k);
    return this.a;
  }
  // the numbers in an array of their own; the one they grew in goes to the next square
  done() { const b = this.a ? this.a.slice(0, this.length) : new Float32Array(0); this.free(); return b; }
  free() { if (this.a) giveBack(this.a); this.a = null; }
}
const CARD_ONLY = ['normal', 'color', 'uv'];
function inBytes(a, n, to, k) {
  for (let i = 0, j = 0, q = 0; i < n; i++, j += 3, q += 4) { to[q] = Math.round(a[j] * k); to[q + 1] = Math.round(a[j + 1] * k); to[q + 2] = Math.round(a[j + 2] * k); }
  return to;
}
// how far a shape reaches from its foot, and its lowest and highest corner
const reachOf = new WeakMap();
function reach(pos) {
  let r = reachOf.get(pos);
  if (!r) {
    let d = 0, y0 = Infinity, y1 = -Infinity;
    for (let i = 0; i < pos.length; i += 3) { d = Math.max(d, pos[i] * pos[i] + pos[i + 2] * pos[i + 2]); y0 = Math.min(y0, pos[i + 1]); y1 = Math.max(y1, pos[i + 1]); }
    reachOf.set(pos, (r = { d: Math.sqrt(d), y0, y1 }));
  }
  return r;
}
class Batch {
  constructor() { this.pos = new Grow(768); this.nor = new Grow(768); this.col = new Grow(768); this.uv = new Grow(256); this.lo = [Infinity, Infinity, Infinity]; this.hi = [-Infinity, -Infinity, -Infinity]; }
  add(p, x, y, z, cs, sn, uOff = 0, uScale = 1, tint = null) {
    const { pos, nor, uv } = p, col = tint || p.col, { lo, hi } = this, r = reach(pos);
    // (the piece's box by its things as they are laid: its hundred thousand corners were gone over at its first drawing, and
    // by the hidden-things check again each time a thing in it moved, 23 Dec 2026)
    if (x - r.d < lo[0]) lo[0] = x - r.d; if (x + r.d > hi[0]) hi[0] = x + r.d;
    if (z - r.d < lo[2]) lo[2] = z - r.d; if (z + r.d > hi[2]) hi[2] = z + r.d;
    if (y + r.y0 < lo[1]) lo[1] = y + r.y0; if (y + r.y1 > hi[1]) hi[1] = y + r.y1;
    const m = pos.length, P = this.pos.room(m), N = this.nor.room(m), C = this.col.room(m), a = this.pos.length, b = this.nor.length, c = this.col.length, c0 = col[0], c1 = col[1], c2 = col[2];
    for (let i = 0; i < m; i += 3) {
      P[a + i] = x + pos[i] * cs + pos[i + 2] * sn; P[a + i + 1] = y + pos[i + 1]; P[a + i + 2] = z - pos[i] * sn + pos[i + 2] * cs;
      N[b + i] = nor[i] * cs + nor[i + 2] * sn; N[b + i + 1] = nor[i + 1]; N[b + i + 2] = -nor[i] * sn + nor[i + 2] * cs;
      C[c + i] = c0; C[c + i + 1] = c1; C[c + i + 2] = c2;
    }
    this.pos.length += m; this.nor.length += m; this.col.length += m;
    if (uv) for (let i = 0; i < uv.length; i += 2) this.uv.push2(uOff + uv[i] * uScale, uv[i + 1]);
  }
  // one corner by itself
  at(x, y, z) {
    const { lo, hi } = this;
    if (x < lo[0]) lo[0] = x; if (x > hi[0]) hi[0] = x;
    if (y < lo[1]) lo[1] = y; if (y > hi[1]) hi[1] = y;
    if (z < lo[2]) lo[2] = z; if (z > hi[2]) hi[2] = z;
    this.pos.push3(x, y, z);
  }
  // (packed: the normals and colours in bytes, 20 bytes a corner for 36; not for what glows brighter than 1. The others' normals
  // in bytes and colours in 16 bits, slim.js)
  mesh(mat, withUv, packed) {
    if (!this.pos.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.pos.done(), 3));
    if (packed) {
      const n = this.pos.length / 3;
      g.setAttribute('normal', bytes3(inBytes(this.nor.a, n, new Int8Array(n * 4), 127))); g.setAttribute('color', bytes3(inBytes(this.col.a, n, new Uint8Array(n * 4), 255)));
      this.nor.free(); this.col.free();
    } else {
      g.setAttribute('normal', new THREE.BufferAttribute(this.nor.done(), 3));
      g.setAttribute('color', new THREE.BufferAttribute(this.col.done(), 3));
    }
    if (withUv) g.setAttribute('uv', new THREE.BufferAttribute(this.uv.done(), 2));
    slim(g);
    g.boundingBox = new THREE.Box3(new THREE.Vector3(...this.lo), new THREE.Vector3(...this.hi));
    g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
    g.userData.boxed = true;
    cardOnlyAttrs(g, CARD_ONLY);      // (phones: what is never written again is let go once on the card, cardonly.js)
    const m = new THREE.Mesh(g, mat);
    m.matrixAutoUpdate = false;
    return m;
  }
}

// The street lamps' light in the haze (Martin, 15 Dec 2026, at Rapla in the near haze of the richer look: "could
// street lights play a bit with the haze as well?", and an hour on "perhaps make the more directional so that light up
// as a gradient to more far away as a ray of light, like sun shafts?"): round each lit head a soft glow that faces the
// camera, and under it rays of light down to the ground, as a lamp shows in mist (`src/world/lightrays.js`). A map
// square's lamps are one piece of quads, shaped on the graphics card; one program, no picture. Pages with the richer
// look only. `?lamphaze=0` without.
const LAMP_HAZE = (RICH_LOOK || RICH_TOWN) && (typeof location === 'undefined' || !/[?&]lamphaze=0/.test(location.search));
const headOf = new WeakMap();
function head(p) {
  let h = headOf.get(p);
  if (!h) {
    const a = p.pos;
    let x = 0, y = 0, z = 0;
    for (let i = 0; i < a.length; i += 3) { x += a[i]; y += a[i + 1]; z += a[i + 2]; }
    const n = a.length / 3;
    h = [x / n, y / n - 0.05, z / n];
    headOf.set(p, h);
  }
  return h;
}
// physical guesses per kind: mass (kg) and how far from its centre line the car touches it (m)
const MASS = { [FLEXPOST]: 3, [BISTRO]: 19, [MENUBOARD]: 8, [TUB]: 46, [ADPILLAR]: 900, [POSTER]: 120, [LOCKER]: 520, [LOCKER2]: 520, [LOCKER3]: 520, [TERRACE]: 38, [PLANTER]: 160, [FLAGPOLE]: 40, [MAST]: 280, [WOODLAMP]: 260, [LETTERS]: 14, [LETTERROW]: 38, [WHEELIE]: 34, [ROADLAMP]: 190, [TWINLAMP]: 205, [CROSSLAMP]: 195, [ISLELAMP]: 70, [KEEPPOST]: 16, [EITHERPOST]: 16, [LIGHT]: 140, [POLE]: 250, [SIGNAL]: 90, [BENCH]: 45, [BIN]: 20, [RACK]: 30, [BOX]: 70, [BOLLARD]: 12, [LANTERN]: 9, [STRIPED]: 14, [PARK]: 60, [PARKBIN]: 65, [KUUNIBENCH]: 45, [KVASS]: 600, [PARASOL]: 20, [STOOL]: 6, [CHEVL]: 22, [CHEVR]: 22, [CROWD]: 18, [IRONPOST]: 30, [IRONCHAIN]: 32, [TLIGHT_L]: 85, [TLIGHT_R]: 85, sign: 10 };
const REACH = { [FLEXPOST]: 0.05, [BISTRO]: 0.42, [MENUBOARD]: 0.28, [TUB]: 0.32, [ADPILLAR]: 0.68, [POSTER]: 0.3, [LOCKER]: 0.4, [LOCKER2]: 0.4, [LOCKER3]: 0.4, [TERRACE]: 0.7, [PLANTER]: 0.45, [FLAGPOLE]: 0.08, [MAST]: 0.15, [WOODLAMP]: 0.16, [LETTERS]: 0.35, [LETTERROW]: 0.3, [WHEELIE]: 0.35, [ROADLAMP]: 0.13, [TWINLAMP]: 0.13, [CROSSLAMP]: 0.13, [ISLELAMP]: 0.1, [KEEPPOST]: 0.1, [EITHERPOST]: 0.1, [LIGHT]: 0.12, [POLE]: 0.15, [SIGNAL]: 0.12, [BENCH]: 0.75, [BIN]: 0.25, [RACK]: 0.75, [BOX]: 0.4, [BOLLARD]: 0.09, [LANTERN]: 0.09, [STRIPED]: 0.1, [PARK]: 0.08, [PARKBIN]: 0.1, [PARASOL]: 0.35, [STOOL]: 0.21, [CHEVL]: 0.12, [CHEVR]: 0.12, [CROWD]: 0.1, [IRONPOST]: 0.11, [IRONCHAIN]: 0.11, [TLIGHT_L]: 0.11, [TLIGHT_R]: 0.11, sign: 0.08 };
// long things the car meets along their length, not only at their middle: points in the prop's own frame
// [x, z, reach] (a 4 m trailer would otherwise be touched as a square)
const SPAN = {
  [LOCKER]: [[-0.95, 0, 0.35], [0, 0, 0.35], [0.95, 0, 0.35]], [LOCKER2]: [[-0.95, 0, 0.35], [0, 0, 0.35], [0.95, 0, 0.35]], [LOCKER3]: [[-0.95, 0, 0.35], [0, 0, 0.35], [0.95, 0, 0.35]], [POSTER]: [[-0.4, 0, 0.18], [0.4, 0, 0.18]],
  [KUUNIBENCH]: [[-0.6, 0, 0.4], [0.6, 0, 0.4]],
  [KVASS]: [[0, -1.3, 1.0], [0, 0, 1.0], [0, 1.3, 1.0], [0, 2.9, 0.2]],
  [LETTERROW]: [[-0.8, 0, 0.2], [0, 0, 0.2], [0.8, 0, 0.2]], [WHEELIE]: [[-0.34, 0, 0.3], [0.33, 0.04, 0.3]],
  [CHEVL]: [[-0.32, 0, 0.12], [0.32, 0, 0.12]], [CHEVR]: [[-0.32, 0, 0.12], [0.32, 0, 0.12]],
  [CROWD]: [[-0.8, 0, 0.15], [0, 0, 0.15], [0.8, 0, 0.15]],
  [IRONCHAIN]: [[0, 0, 0.11], [0.9, 0, 0.06]],
};
// heavy and low on its wheels: a knock low down turns it over less than it would a bench (1 = as a bench)
const TUMBLE = { [KVASS]: 0.35 };
// a point of a span, in the world, for a prop standing at (x, z) turned by (cs, sn)
const spanX = (x, cs, sn, q) => x + q[0] * cs + q[1] * sn, spanZ = (z, cs, sn, q) => z - q[0] * sn + q[1] * cs;
// thin poles that snap on most hits (the Raadi park lamps, Martin 24 Nov: "should then break. Not very thick posts")
const THIN = { [PARK]: 1, [PARKBIN]: 1 };
const KNOCK_KEY = 'streetlap.knocked';
const G = 9.81;

// (each city's own: a prop's id is its map square and its number there, and both cities have a square 3_5. What was
// knocked over in Tartu made the same-numbered things of Tallinn lie at Tartu's places after a change of city in
// the same tab, 29 Nov 2026)
function loadKnocked(key) {
  try { return JSON.parse(sessionStorage.getItem(key)) || {}; } catch { return {}; }
}

// (for tools/streetlab.html: a kind's plain parts and what glows of it)
export const plainOf = (kind) => ({ solid: SOLID[kind] || [], glow: [GLOW[kind] || []].flat() });

// the 160 m cell of a map square something stands in, the square's things in the order of their cells (each keeps its number, which
// is its name), and the corners of each cell in the merged piece as housecells.js wants them: [first, how many, their box]
const CELLS = 4, FEW = 3000;                           // (cells a side; triangles under which a square's piece stays whole)
const cellAt = (x, z, S) => { const a = Math.min(CELLS - 1, Math.max(0, Math.floor(x / S * CELLS))), b = Math.min(CELLS - 1, Math.max(0, Math.floor(z / S * CELLS))); return b * CELLS + a; };
function byCell(a, stride, x0, z0, S) {
  const n = Math.floor(a.length / stride), at = new Int32Array(CELLS * CELLS + 1), out = new Int32Array(n);
  for (let i = 0; i < n; i++) at[cellAt(a[i * stride + 1] - x0, a[i * stride + 2] - z0, S) + 1]++;
  for (let c = 1; c < at.length; c++) at[c] += at[c - 1];
  for (let i = 0; i < n; i++) out[at[cellAt(a[i * stride + 1] - x0, a[i * stride + 2] - z0, S)]++] = i * stride;
  return out;
}
function partsOf(starts, P, n) {
  const out = [];
  for (let k = 0; k < starts.length; k++) {
    const v0 = starts[k], v1 = k + 1 < starts.length ? starts[k + 1] : n;
    if (v1 > v0) out.push([v0, v1 - v0, new THREE.Box3().setFromArray(P.subarray(v0 * 3, v1 * 3))]);
  }
  return out;
}

export function createProps(world, opts = {}) {
  let data = null, cleared = new Set();
  const knockKey = opts.city ? `${KNOCK_KEY}.${opts.city}` : KNOCK_KEY;
  const knocked = loadKnocked(knockKey);              // id -> rest pose [x, y, z, qx, qy, qz, qw] (or 1 while flying)
  const cells = createHouseCells();           // (a square's posts, lamps and signs in pieces near the car: housecells.js)
  const live = new Map();                     // sector key -> { entries, meshes, group }
  // what other files have set down that gives way like a prop does (the wires' poles, a track's lamps, a landmark's posts; Martin, 30 Dec 2026: "make more of
  // the road furniture and posts break and or move"): `attach.guests(key, list)`. The same records as a map square's, but each thing says itself how it
  // is taken out of its own piece (`hide`), what it weighs, and either what it is made of (`sh`, as SHAFT's: it may snap) or its shapes (`make`)
  const guests = new Map();
  const moving = new Set();                   // loose bodies still in motion
  let saveTimer = 0;
  const waiting = [];
  const solidMat = new THREE.MeshLambertMaterial({ vertexColors: true });
  const glowMat = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
  // (the pools of light fade into a near haze towards black: src/fogblack.js; with the fog's colour they lay as pale squares)
  const poolMat = fogBlack(new THREE.MeshBasicMaterial({ map: poolTexture(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
  if (opts.poolLight) poolMat.color.setScalar(opts.poolLight);
  if (opts.lampLight) poolsBack(poolMat);      // (the lamps nearest the eye light the street themselves: src/lamplight.js)
  lampMat(glowMat); lampMat(poolMat);
  const hazeMat = LAMP_HAZE;
  // sign plates face one way: from behind they are grey metal, but for the bus stop sign (atlas column 20),
  // which stands across the pavement with its face on both sides
  const signMat = greyBack(new THREE.MeshLambertMaterial({ map: signAtlas(), alphaTest: 0.5 }), { twoSidedU: [20 / FACES, 21 / FACES] });
  const paintMat = new THREE.MeshLambertMaterial({ color: 0xdedbe6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  // (Toomemägi's remaster, ?fin=1: near the car every one of these in the shape Blender made, src/world/streetforms.js)
  const forms = opts.forms ? createStreetForms(opts.forms, { phone: !opts.shadows, shadows: !!opts.shadows, plain: (kind) => SOLID[kind], live, plainOnly: opts.plainOnly, meta: world.meta.sector, kindOf: (kind) => (isSign(kind) ? 'sign' : kind) }) : null;
  const red = [1, 0.16, 0.2], green = [0.2, 1, 0.55], amber = [1, 0.7, 0.2];
  const lamp = box(0.2, 0.2, 0.06, 0, 0, 0, 0xffffff), lampSide = box(0.03, 0.17, 0.17, 0, 0, 0, 0xffffff);

  // (in steps: a square of the centre has a few hundred posts, lamps and signs, 20 ms of this on a fast
  // processor and 100 on an old one. Null when the square was unloaded meanwhile.)
  function* buildSteps(sector) {
    // (a map square that brought its own props, src/world/data.js sv files: those first, then the hand-placed ones)
    // (and last the street lamps from Tallinn's base map, src/world/data.js bm files, while the square is loaded)
    const own = sector.vec && sector.vec.props, hand = data.sectors[`${sector.sx}_${sector.sz}`], bm = sector.bm && sector.bm.lamps;
    let a = own ? (hand ? own.concat(hand) : own) : hand;
    if (bm) a = a ? a.concat(bm) : bm;
    if (!a) return null;
    const H = sector.H;
    const solid = new Batch(), glow = new Batch(), pool = new Batch(), sign = new Batch(), paint = new Batch();
    const entries = [], rest = [], hz = [], heads = opts.heads ? [] : null;
    const mark = () => [solid.pos.length / 3, glow.pos.length / 3, pool.pos.length / 3, sign.pos.length / 3, rayCount(hz)];
    const S = world.meta.sector.size;
    const hAt = (x, z) => world.topAt(Math.min(Math.max(x, sector.x0 + 0.01), sector.x0 + S - 0.01), Math.min(Math.max(z, sector.z0 + 0.01), sector.z0 + S - 0.01));
    // (a square's things in order of the 160 m cell they stand in, so near the car the solid piece is drawn a cell at a time:
    // `parts` has where each cell's corners begin; Martin, 23 Dec 2026, of ten ideas for Pärnu: "Do 1 2 3 4 5 6 7 8 10")
    const order = byCell(a, data.stride, sector.x0, sector.z0, S), parts = [];
    let cell = -1;
    for (let n = 0; n < order.length; n++) {
      const i = order[n];
      if (n % 16 === 0 && n && jobs.late(4)) { yield; if (sector.state !== 'ready' || sector.H !== H) return null; }
      const cw = cellAt(a[i + 1] - sector.x0, a[i + 2] - sector.z0, S);
      if (cw !== cell) { cell = cw; parts.push(solid.pos.length / 3); }
      const kind = a[i], x = a[i + 1], z = a[i + 2], yaw = a[i + 3] * Math.PI / 180, extra = a[i + 4];
      if (kind < 0) continue;                                              // (stood on a road with no place beside it: tools/bake/roadside.py)
      // local +z points along the compass bearing "yaw" (0 = north = -z in the world)
      const cs = -Math.cos(yaw), sn = Math.sin(yaw);
      const up = kind === POLELAMP && extra === 1, y = up ? world.topAt(x, z, 1) : hAt(x, z);      // (Riga's: on a pole that stands in a bridge's edge)
      const id = `${sector.sx}_${sector.sz}:${i / data.stride}`;
      if (kind !== ZEBRA) {
        if (cleared.has(id)) continue;
        if (own && i < own.length && opts.skipOwn?.(x, z)) continue;       // (a bus shelter stands there: src/world/busstops.js)
        if (knocked[id]) { rest.push({ id, kind, x, y, z, cs, sn, lift: isSign(kind) ? (extra || 0) * 0.1 : 0 }); continue; }
      }
      const m0 = kind === ZEBRA ? null : mark();
      if (kind === ZEBRA) {
        if (cleared.has(id)) continue;            // a hand-made place paints its own crossings (src/race/lai.js)
        const w = extra || 7, fx = Math.sin(yaw), fz = -Math.cos(yaw);       // along the road
        for (let s = -w / 2 + 0.5; s <= w / 2 - 0.5; s += 1.0) {
          const cx = x - fz * s, cz = z + fx * s;
          const q = [[-2, -0.25], [2, -0.25], [-2, 0.25], [2, 0.25]].map(([l, t]) => {
            const px = cx + fx * l - fz * t, pz = cz + fz * l + fx * t;
            return [px, hAt(px, pz) + 0.055, pz];
          });
          for (const k of [0, 2, 1, 1, 2, 3]) { paint.at(q[k][0], q[k][1], q[k][2]); paint.nor.push3(0, 1, 0); paint.col.push3(1, 1, 1); }
        }
        continue;
      }
      if (isSign(kind)) {
        for (const p of SOLID.sign) solid.add(p, x, y, z, cs, sn);
        sign.add(PLATE, x, y + (extra || 0) * 0.1, z, cs, sn, (kind - SIGN0) / FACES, 1 / FACES);      // extra: the plate sits that many dm higher (signs sharing a post)
        entries.push({ id, kind, x, y, z, cs, sn, lift: (extra || 0) * 0.1, r0: m0, r1: mark(), gone: false });
        continue;
      }
      for (const p of SOLID[kind] || []) solid.add(p, x, y, z, cs, sn);
      if (FACED[kind]) sign.add(PLATE, x, y - FACED[kind][1], z, cs, sn, FACED[kind][0] / FACES, 1 / FACES);
      let h0 = heads ? heads.length : 0;
      if (POOLS[kind]) {
        for (const g of [GLOW[kind]].flat()) {
          glow.add(g, x, y, z, cs, sn);
          if (heads) { const [lx, ly, lz] = head(g); heads.push(x + lx * cs + lz * sn, y + ly, z - lx * sn + lz * cs); }
          if (hazeMat) { const [lx, ly, lz] = head(g); addRay(hz, x + lx * cs + lz * sn, y + ly, z - lx * sn + lz * cs, ly * 0.1, { k: 0.6 }); }   // (Martin, 16 Dec 2026: "decrease street light glow ... no large rays from them ... the ray length can be like 10% what it is now": a tenth of the way down, the glow round the head 0.6)
        }
        const lay = opts.drape && DRAPED[kind], p0 = pool.pos.length;
        if (opts.pools !== false) pool.add(lay || POOLS[kind], x, y, z, cs, sn);
        if (lay && up) for (let j = p0, A = pool.pos.a; j < pool.pos.length; j += 3) { const l = Math.min(0, (A[j] - x) * sn + (A[j + 2] - z) * cs); A[j] -= l * sn; A[j + 2] -= l * cs; }      // (its light ends at the bridge's edge)
        if (lay) for (let j = p0, A = pool.pos.a; j < pool.pos.length; j += 3) { const yy = A[j + 1] = (up ? Math.max(world.topAt(A[j], A[j + 2], 1), y - 0.3) : hAt(A[j], A[j + 2])) + 0.12; if (yy < pool.lo[1]) pool.lo[1] = yy; if (yy > pool.hi[1]) pool.hi[1] = yy; }
      } else if (kind === LANTERN || kind === PARK || kind === PARKBIN || kind === ISLELAMP || kind === POSTER) {
        for (const g of [GLOW[kind]].flat()) glow.add(g, x, y, z, cs, sn);
      } else if (kind === TLIGHT_L || kind === TLIGHT_R) {
        // the cars' head (one of its three lit) and the walkers' (the red figure or the green)
        const r = Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1, on = r < 0.5 ? 0 : 2, side = kind === TLIGHT_L ? 1 : -1;
        [red, amber, green].forEach((c, k) => {
          const dim = k === on ? 1.6 : 0.12, ly = 3.59 - k * 0.32, lz = 0.295;
          glow.add(lamp, x + lz * sn, y + ly, z + lz * cs, cs, sn, 0, 1, [c[0] * dim, c[1] * dim, c[2] * dim]);
        });
        [red, green].forEach((c, k) => {
          const dim = (k === 0) === (on === 0) ? 0.12 : 1.4, lx = side * 0.435, ly = 2.52 - k * 0.32;
          glow.add(lampSide, x + lx * cs, y + ly, z - lx * sn, cs, sn, 0, 1, [c[0] * dim, c[1] * dim, c[2] * dim]);
        });
      } else if (kind === SIGNAL) {
        const r = Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1;
        const on = r < 0.45 ? 0 : r < 0.9 ? 2 : 1;
        [red, amber, green].forEach((c, k) => {
          const dim = k === on ? 1.6 : 0.12;
          const lx = 0, ly = 3.3 - k * 0.3, lz = 0.25;
          glow.add(lamp, x + lx * cs + lz * sn, y + ly, z - lx * sn + lz * cs, cs, sn, 0, 1, [c[0] * dim, c[1] * dim, c[2] * dim]);
        });
      }
      entries.push({ id, kind, x, y, z, cs, sn, r0: m0, r1: mark(), gone: false });
      if (heads && heads.length > h0) entries[entries.length - 1].heads = [h0, heads.length];
    }
    if (jobs.late(3)) { yield; if (sector.state !== 'ready' || sector.H !== H) return null; }
    const group = new THREE.Group();
    const meshes = [], cut = solid.pos.length > FEW * 9 ? partsOf(parts, solid.pos.a, solid.pos.length / 3) : null;
    for (const make of [() => solid.mesh(solidMat, false, true), () => glow.mesh(glowMat), () => pool.mesh(poolMat, true, true), () => sign.mesh(signMat, true), () => paint.mesh(paintMat), () => null]) {
      meshes.push(make());
      if (jobs.late(3)) { yield; if (sector.state !== 'ready' || sector.H !== H) return null; }
    }
    if (hz.length) {
      const m = rayMesh(hz, 'street lamps in the haze');
      meshes[5] = m;
    }
    // the batches' plain arrays go now: every closure made in here (mark, hAt, the dispose below) shares one
    // scope, so the dispose kept them for as long as the square stood, 8 bytes a number (28 Nov 2026: 33 MB
    // of a phone's script memory after 2 km through the centre, Martin's iPhone 13 reloading at level 1)
    for (const b of [solid, glow, pool, sign, paint]) b.pos = b.nor = b.col = b.uv = null;
    meshes.forEach((m, k) => {
      if (!m) return;
      if (k === 0) m.castShadow = !!opts.shadows;
      if (k === 0 || k === 2) m.userData.ahead = true;      // (a megabyte or two a square: to the card before it is let in, src/warm.js)
      if (k === 4) m.receiveShadow = true;
      if (k === 2) m.renderOrder = 2;
      if (k === 0 && cut?.length > 1) { m.geometry.userData.cells = cut; cells.kept(m, m, sector); }
      group.add(m);
    });
    const key = `${sector.sx}_${sector.sz}`;
    const rec = { key, entries, meshes, group, loose: [], heads, box: [sector.x0, sector.z0, sector.x1, sector.z1] };
    live.set(key, rec);
    forms?.touched();
    // props knocked earlier this session lie where they came to rest
    for (const e of rest) layDown(e, rec);
    group.userData.dispose = () => {
      meshes[0]?.removeFromParent();                        // (its cells go with it)
      for (const m of meshes) m?.geometry.dispose();
      for (const b of rec.loose) { b.geos.forEach((g) => g.dispose()); moving.delete(b); }
      if (live.get(key) === rec) { live.delete(key); forms?.touched(); }
    };
    return group;
  }

  // ---- knocked props
  const lay = (b, pose) => {
    if (Array.isArray(pose)) { b.obj.position.fromArray(pose, 0); b.obj.quaternion.fromArray(pose, 3); }
    else b.obj.visible = false;
    b.asleep = true;
  };
  function layDown(e, rec) {
    const k = knocked[e.id];
    if (k && k.cuts) {
      const ys = [0, ...k.cuts, shaft(e).h];
      for (let i = 0; i + 1 < ys.length; i++) lay(makeBody(e, rec, { y0: ys[i], y1: ys[i + 1], idx: i }), k.p[i]);
    } else lay(makeBody(e, rec), k);
  }
  const shaft = (e) => e.sh || shaftOf(e.kind), reachOf = (e) => e.reach ?? (isSign(e.kind) ? REACH.sign : REACH[e.kind] || 0.3);
  // (one on a bridge or a paved square falls on that, not through it)
  const groundAt = (e, x, z) => (e.up ? world.floorAt(x, z, e.y + 0.4) : world.heightAt(x, z));
  // a loose copy of one prop (or, with piece = { y0, y1, idx }, of the stretch of a snapped pole between
  // those heights), centred on its centre of mass, in its own group inside the sector's group
  function makeBody(e, rec, piece) {
    const solid = new Batch(), glow = new Batch(), sign = new Batch();
    const { kind, cs, sn } = e;
    const sh = shaft(e);
    const y0 = piece ? piece.y0 : 0, y1 = piece ? piece.y1 : sh?.h;
    if (sh) {
      solid.add(shaftPiece(sh, y0, y1), 0, 0, 0, cs, sn);
      if (y0 === 0) for (const p of sh.low || []) solid.add(p, 0, 0, 0, cs, sn);
      if (y1 >= sh.h) {
        for (const p of sh.top) solid.add(p, 0, 0, 0, cs, sn);
        for (const p of sh.glow || []) glow.add(p, 0, 0, 0, cs, sn);
        if (sh.plate) sign.add(PLATE, 0, e.lift || 0, 0, cs, sn, (kind - SIGN0) / FACES, 1 / FACES);
        const hung = knocked[`${e.id}:l`];                 // (the street lamp that hung on a wires' pole comes down with it)
        if (hung) { for (const p of SOLID[POLELAMP]) solid.add(p, 0, 0, 0, hung[0], hung[1]); for (const p of [GLOW[POLELAMP]].flat()) glow.add(p, 0, 0, 0, hung[0], hung[1]); }
      }
    } else if (!e.make) {
      for (const p of SOLID[kind] || []) solid.add(p, 0, 0, 0, cs, sn);
      if (FACED[kind]) sign.add(PLATE, 0, -FACED[kind][1], 0, cs, sn, FACED[kind][0] / FACES, 1 / FACES);
    }
    const obj = new THREE.Group();
    const geos = [];
    const box = new THREE.Box3();
    for (const [b, mat, uv] of [[solid, solidMat, false], [glow, glowMat, false], [sign, signMat, true]]) {
      const m = b.mesh(mat, uv);
      if (!m) continue;
      m.geometry.computeBoundingBox();      // (its true one: what it weighs and where it touches goes by it)
      box.union(m.geometry.boundingBox);
      geos.push(m.geometry);
      m.matrixAutoUpdate = true;
      m.castShadow = k0(mat);
      obj.add(m);
    }
    if (e.make) for (const m of e.make()) { box.union(m.userData.box); geos.push({ dispose: () => letLent(m.geometry) }); m.castShadow = !!opts.shadows && m.castShadow; obj.add(m); }
    const c = box.getCenter(new THREE.Vector3());
    for (const m of obj.children) m.position.sub(c);
    // (the Blender shape in the plain one's place: what it weighs and where it touches is still the plain one's, above)
    const fine = kind === GUEST || opts.plainOnly?.(e.x, e.z) ? null : forms?.loose(kind, cs, sn, e.lift, sh, piece ? y0 : null, y1);
    if (fine) {
      obj.remove(...obj.children.filter((m) => m.material === solidMat));
      for (const m of fine) { m.position.sub(c); if (m.userData.own) geos.push(m.geometry); obj.add(m); }
    }
    const corners = [];
    for (const X of [box.min.x, box.max.x]) for (const Y of [box.min.y, box.max.y]) for (const Z of [box.min.z, box.max.z]) corners.push(new THREE.Vector3(X - c.x, Y - c.y, Z - c.z));
    // (what says itself where it touches the ground: a box round a thing that stands askew on the map is far wider than it, and a board came to rest on its edge)
    if (e.feel) { corners.length = 0; for (const [u, y, v] of e.feel) corners.push(new THREE.Vector3(spanX(0, cs, sn, [u, v]) - c.x, y - c.y, spanZ(0, cs, sn, [u, v]) - c.z)); }
    // (a pole of another file's has its foot, its head and its arm's tip, not the wide box round them: that stood on its head on its arm)
    if (kind === GUEST && (sh || e.long)) {
      for (const q of corners) { q.x = Math.max(-0.12, Math.min(0.12, q.x + c.x)) - c.x; q.z = Math.max(-0.12, Math.min(0.12, q.z + c.z)) - c.z; }
      const ax = box.min.x + box.max.x, az = box.min.z + box.max.z;
      if (Math.hypot(ax, az) > 0.4) corners.push(new THREE.Vector3(ax - c.x, box.max.y - 0.8 - c.y, az - c.z));
    }
    obj.position.set(e.x + c.x, e.y + c.y, e.z + c.z);
    rec.group.add(obj);
    const size = box.getSize(new THREE.Vector3());
    const whole = e.mass || (isSign(kind) ? MASS.sign : MASS[kind] || 30);
    const mass = sh && piece ? Math.max(2, whole * ((y1 - y0) / sh.h + (y1 >= sh.h && kind === LIGHT ? 0.15 : 0))) : whole;
    const L = Math.max(size.x, size.y, size.z);
    const body = {
      id: e.id, kind, e, rec, c, obj, geos, corners, mass, inertia: mass * (L * L) / 10 + 0.5,
      v: new THREE.Vector3(), w: new THREE.Vector3(), asleep: false, still: 0, reach: reachOf(e) + (e.make ? 0 : Math.min(size.x, size.z) * 0.5),
      // a long thing's span points about its centre, at bumper height (see SPAN)
      span: (SPAN[kind] || (e.lies && e.span)) && !piece ? (SPAN[kind] || e.span).map((q) => [new THREE.Vector3(spanX(0, cs, sn, q) - c.x, 0.5 - c.y, spanZ(0, cs, sn, q) - c.z), q[2]]) : null,
      // the shaft's centre line, for driving over it when it lies on the ground
      seg: sh ? [new THREE.Vector3(0, y0, 0).sub(c), new THREE.Vector3(0, y1, 0).sub(c)] : e.long ? [new THREE.Vector3(0, 0, 0).sub(c), new THREE.Vector3(0, e.long, 0).sub(c)] : null, r: sh ? sh.r : e.long ? 0.08 : 0,
      idx: piece ? piece.idx : -1, under: 0, lastPass: -9,
    };
    rec.loose.push(body);
    return body;
  }
  const k0 = (mat) => mat === solidMat && !!opts.shadows;

  // cut a prop out of its sector's merged meshes
  function hide(rec, e) {
    e.gone = true;
    if (e.hide) { e.hide(); if (e.sh) takeLamp(e); return; }
    if (e.heads) for (let i = e.heads[0]; i < e.heads[1]; i += 3) rec.heads[i + 1] = -999;      // (a lamp knocked over throws no streak)
    forms?.drop(e);
    for (const k of [0, 1, 2, 3, 5]) {
      const m = rec.meshes[k];
      const a = e.r0[k === 5 ? 4 : k], b = e.r1[k === 5 ? 4 : k];
      if (!m || b <= a) continue;
      const pos = m.geometry.attributes.position;
      for (let v = a; v < b; v++) pos.setXYZ(v, e.x, e.y - 50, e.z);
      if (forms) pos.addUpdateRange(a * 3, (b - a) * 3);
      pos.needsUpdate = true;
    }
  }

  // the lamp fixed to a wires' pole (Riga's: tools/riga/furniture.py sets it down at the pole's own place) goes with it
  function takeLamp(p) {
    for (const rec of live.values()) {
      if (p.x < rec.box[0] - 1 || p.x > rec.box[2] + 1 || p.z < rec.box[1] - 1 || p.z > rec.box[3] + 1) continue;
      for (const e of rec.entries) if (e.kind === POLELAMP && !e.gone && Math.abs(e.x - p.x) < 0.16 && Math.abs(e.z - p.z) < 0.16) { hide(rec, e); knocked[e.id] = 1; knocked[`${p.id}:l`] = [Math.round(e.cs * 1e3) / 1e3, Math.round(e.sn * 1e3) / 1e3]; return; }
    }
  }

  const tmpV = new THREE.Vector3(), tmpR = new THREE.Vector3(), tmpN = new THREE.Vector3(), tmpC = new THREE.Vector3(), tmpT = new THREE.Vector3();
  const tmpQ = new THREE.Quaternion();
  // an impulse of size j along unit direction d at offset r from the body's centre
  function impulse(b, d, j, r) {
    b.v.addScaledVector(d, j / b.mass);
    tmpT.crossVectors(r, d);
    b.w.addScaledVector(tmpT, j / b.inertia);
  }
  // the car (world velocity cvx, cvz, mass M) hits body b; returns the impulse taken from the car
  // side: which side of the car's path it is on (-1 / +1), so it glances off that way instead of being
  // carried along ahead of the bumper
  function hit(b, cvx, cvz, M, side = 0) {
    const sp = Math.hypot(cvx - b.v.x, cvz - b.v.z);
    if (sp < 0.3) return 0;
    tmpN.set((cvx - b.v.x) / sp, 0, (cvz - b.v.z) / sp);
    if (side) {
      const turn = side * (0.35 + Math.random() * 0.15);        // 20 to 29 degrees off the car's path
      const c = Math.cos(turn), s = Math.sin(turn);
      tmpN.set(tmpN.x * c - tmpN.z * s, 0, tmpN.x * s + tmpN.z * c);
    }
    // the bumper meets it about half a metre above the ground
    const p = b.obj.position;
    const gy = groundAt(b.e, p.x, p.z);
    tmpR.set(0, Math.min(0.55 + gy - p.y, 0) * (TUMBLE[b.kind] ?? 1), 0);
    tmpT.crossVectors(tmpR, tmpN);
    const k = 1 / b.mass + tmpT.lengthSq() / b.inertia + 1 / M;
    const j = (1.25 * sp) / k;
    impulse(b, tmpN, j, tmpR);
    b.v.y += Math.min(0.06 * sp + 0.3, 2.5);
    b.w.x += (Math.random() - 0.5) * 0.6; b.w.z += (Math.random() - 0.5) * 0.6;
    b.asleep = false; b.still = 0; b.age = 0; b.hitT = now();
    moving.add(b);
    return j;
  }
  let clock = 0;
  const now = () => clock;
  // a length of a fence (`lies`) is not thrown about like a post: it is pressed over the way the car goes, its head first, a little askew, goes along for some metres and lies down flat
  function press(b, cvx, cvz, side) {
    const sp = Math.hypot(cvx, cvz);
    if (sp < 0.3) return 0;
    const nx = cvx / sp, nz = cvz / sp, go = Math.min(9, 0.3 * sp + 0.6) * (0.85 + Math.random() * 0.3), over = Math.min(5, 1.3 + 0.13 * sp);
    b.v.set(nx * go - nz * side * go * 0.12, Math.min(1.8, 0.3 + 0.05 * sp), nz * go + nx * side * go * 0.12);
    b.w.set(nz * over, (Math.random() - 0.5) * Math.min(1.6, 0.06 * sp), -nx * over);
    b.asleep = false; b.still = 0; b.age = 0; b.hitT = now();
    moving.add(b);
    tmpN.set(nx, 0, nz);
    return b.mass * go * 0.7;
  }
  // driven over as it lies there: a rattle, nothing more
  function rattle(b, car, speed) {
    if (clock - b.lastPass > 0.4) { car.hit = Math.max(car.hit, Math.min(0.3, 0.06 + speed * 0.008)); car.vx *= 0.997; }
    b.lastPass = clock;
  }
  // something already knocked loose that the car catches up with: flick it out of the way to the side
  // it is on and let it go, taking only a little speed from the car, so nothing rides along on the bumper
  function shove(b, car, fx, fz, rx, rz, side) {
    const fwd = b.v.x * fx + b.v.z * fz, lat = b.v.x * rx + b.v.z * rz;
    const speed = Math.hypot(car.vx, car.vy);
    const want = side * (2.5 + 0.12 * speed);
    const newLat = side * Math.max(side * lat, side * want);
    const newFwd = Math.max(fwd, Math.min(speed * 0.9, fwd + 3));
    const dLat = newLat - lat, dFwd = newFwd - fwd;
    b.v.x += rx * dLat + fx * dFwd; b.v.z += rz * dLat + fz * dFwd;
    if (b.v.y < 1) b.v.y = 1 + 0.03 * speed;
    b.asleep = false; b.still = 0; b.age = 0;
    moving.add(b);
    return b.mass * Math.hypot(dLat, dFwd) * 0.3;
  }

  function step(b, dt) {
    const o = b.obj;
    b.v.y -= G * dt;
    o.position.addScaledVector(b.v, dt);
    const wl = b.w.length();
    if (wl > 1e-6) { tmpQ.setFromAxisAngle(tmpV.copy(b.w).divideScalar(wl), wl * dt); o.quaternion.premultiply(tmpQ); }
    // ground contact at the deepest corner
    let deepest = 0, ci = -1;
    for (let i = 0; i < b.corners.length; i++) {
      tmpC.copy(b.corners[i]).applyQuaternion(o.quaternion).add(o.position);
      const pen = (b.e.up ? groundAt(b.e, tmpC.x, tmpC.z) : world.heightAt(tmpC.x, tmpC.z)) - tmpC.y;
      if (pen > deepest) { deepest = pen; ci = i; }
    }
    let touching = false;
    if (ci >= 0) {
      touching = true;
      o.position.y += deepest;
      tmpR.copy(b.corners[ci]).applyQuaternion(o.quaternion);
      tmpN.set(0, 1, 0);
      tmpV.crossVectors(b.w, tmpR).add(b.v);                       // velocity of the contact point
      const vn = tmpV.y;
      if (vn < 0) {
        tmpT.crossVectors(tmpR, tmpN);
        const k = 1 / b.mass + tmpT.lengthSq() / b.inertia;
        const j = (-(1 + 0.25) * vn) / k;
        impulse(b, tmpN, j, tmpR);
        // friction against the slide
        tmpV.crossVectors(b.w, tmpR).add(b.v);
        const vt = Math.hypot(tmpV.x, tmpV.z);
        if (vt > 1e-4) {
          const t = tmpN.set(-tmpV.x / vt, 0, -tmpV.z / vt);
          tmpT.crossVectors(tmpR, t);
          const kt = 1 / b.mass + tmpT.lengthSq() / b.inertia;
          impulse(b, t, Math.min(vt / kt, 0.6 * j), tmpR);
        }
      }
      b.w.multiplyScalar(Math.exp(-dt * 1.5));
      b.v.x *= Math.exp(-dt * 0.8); b.v.z *= Math.exp(-dt * 0.8);
    }
    b.age += dt;
    if (touching && b.v.lengthSq() < 0.09 && b.w.lengthSq() < 0.16) b.still += dt; else b.still = 0;
    if (b.still > 0.5 || (touching && b.age > 8) || b.age > 30) {
      b.asleep = true; b.v.set(0, 0, 0); b.w.set(0, 0, 0);
      moving.delete(b);
      if (b.e.kind === GUEST) { const q = b.rec.box, p = o.position; q[0] = Math.min(q[0], p.x); q[1] = Math.min(q[1], p.z); q[2] = Math.max(q[2], p.x); q[3] = Math.max(q[3], p.z); }
      const pose = [...o.position.toArray().map((v) => Math.round(v * 100) / 100), ...o.quaternion.toArray().map((v) => Math.round(v * 1e4) / 1e4)];
      if (b.idx >= 0) { if (knocked[b.id]?.p) knocked[b.id].p[b.idx] = pose; } else knocked[b.id] = pose;
      saveTimer = 0.5;
    }
  }

  // ---- snapping poles
  // break a whole pole body into pieces at the heights in cuts; the pieces carry on with its motion
  function split(b, cuts) {
    const { e, rec, obj } = b;
    const sh = shaft(e);
    const ys = [0, ...cuts, sh.h];
    rec.group.remove(obj);
    b.geos.forEach((g) => g.dispose());
    rec.loose.splice(rec.loose.indexOf(b), 1);
    moving.delete(b);
    knocked[e.id] = { cuts: cuts.map((y) => Math.round(y * 100) / 100), p: ys.slice(1).map(() => 1) };
    const out = [];
    for (let i = 0; i + 1 < ys.length; i++) {
      const pc = makeBody(e, rec, { y0: ys[i], y1: ys[i + 1], idx: i });
      const off = tmpC.copy(pc.c).sub(b.c).applyQuaternion(obj.quaternion);
      pc.obj.quaternion.copy(obj.quaternion);
      pc.obj.position.copy(obj.position).add(off);
      pc.v.crossVectors(b.w, off).add(b.v);
      pc.w.copy(b.w);
      // a little kick apart at the break, and a tumble of its own
      pc.v.addScaledVector(off.normalize(), 0.6 + Math.random() * 0.6);
      pc.w.x += (Math.random() - 0.5) * 2; pc.w.z += (Math.random() - 0.5) * 2;
      pc.age = 0; pc.still = 0; pc.lastPass = b.lastPass; pc.under = 0; pc.hitT = b.hitT;
      moving.add(pc);
      out.push(pc);
    }
    return out;
  }
  const canBreak = (b) => b.seg && b.idx < 0 && !b.e.make;
  // where a pole snaps on the first impact: low down near the bumper, sometimes again higher up
  function impactCuts(b) {
    const h = shaft(b.e).h;
    const lo = Math.min(h * 0.4, 0.45 + Math.random() * 0.6);
    return Math.random() < 0.35 ? [lo, lo + (h - lo) * (0.35 + Math.random() * 0.3)] : [lo];
  }
  // where a lying pole snaps under a wheel: at the wheel (t along the shaft), sometimes also elsewhere
  function wheelCuts(b, t) {
    const h = shaft(b.e).h;
    const at = h * Math.min(0.85, Math.max(0.15, t));
    if (Math.random() < 0.3) {
      const other = h * (at > h / 2 ? 0.15 + Math.random() * 0.2 : 0.65 + Math.random() * 0.2);
      if (Math.abs(other - at) > 0.6) return [Math.min(at, other), Math.max(at, other)];
    }
    return [at];
  }

  // A pole lying on the road is driven over, not pushed: each wheel that rolls onto it gives the car a
  // small knock upwards and rolls the pole a little, and a pass over it may snap it.
  const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3(), tmpS = new THREE.Vector3();
  function lying(b) {
    return b.seg && Math.abs(tmpV.set(0, 1, 0).applyQuaternion(b.obj.quaternion).y) < 0.8;
  }
  function driveOver(b, car, wheels, fx, fz, speed) {
    const o = b.obj;
    tmpA.copy(b.seg[0]).applyQuaternion(o.quaternion).add(o.position);
    tmpB.copy(b.seg[1]).applyQuaternion(o.quaternion).add(o.position);
    const ux = tmpB.x - tmpA.x, uz = tmpB.z - tmpA.z, uu = ux * ux + uz * uz || 1;
    let under = 0, fresh = 0, tHit = 0.5;
    for (let i = 0; i < 4; i++) {
      const [wx, wz] = wheels[i];
      const t = Math.min(1, Math.max(0, ((wx - tmpA.x) * ux + (wz - tmpA.z) * uz) / uu));
      const dx = wx - tmpA.x - ux * t, dz = wz - tmpA.z - uz * t;
      if (dx * dx + dz * dz > (0.14 + b.r) ** 2) continue;
      // the shaft must be down at road level there, not up on a kerb or wall
      if (tmpA.y + (tmpB.y - tmpA.y) * t - groundAt(b.e, wx, wz) > 0.5) continue;
      under |= 1 << i;
      if (!(b.under & (1 << i))) { fresh++; tHit = t; }
    }
    b.under = under;
    if (!fresh) return;
    // the car: a thump through the springs and a whisker of speed
    const k = Math.min(1, speed / 15);
    car.vyUp = Math.max(car.vyUp, 0) + fresh * (0.12 + 0.22 * k) * Math.min(1, b.r / 0.09 + 0.3);
    car.vx *= 1 - 0.004 * fresh;
    car.hit = Math.max(car.hit, 0.15 + 0.25 * k);
    // the pole: rolled a little the way the car goes, never carried along
    const kick = Math.min(0.8, 0.1 + speed * 0.025);
    b.v.x += fx * kick; b.v.z += fz * kick; b.v.y += 0.2 + 0.3 * k;
    tmpT.set(ux, 0, uz).normalize();
    // spin about its own axis, rolling it forwards
    const roll = (fx * tmpT.z - fz * tmpT.x) * kick / Math.max(0.05, b.r) * 0.15;
    b.w.addScaledVector(tmpT, roll);
    b.w.y += (Math.random() - 0.5) * 0.3 * k;
    b.asleep = false; b.still = 0; b.age = 0;
    moving.add(b);
    // a new pass over it (not the second wheel of the same one) may snap it
    const now = car.time ?? performance.now() / 1000;
    if (canBreak(b) && now - b.lastPass > 0.25 && Math.random() < 0.45 + 0.2 * k) {
      // pieces start clear of the wheel so they are not driven over twice in one go
      for (const pc of split(b, wheelCuts(b, tHit))) pc.under = 15;
    }
    b.lastPass = now;
    saveTimer = 0.5;
  }

  // check the car against the props around it, knock what it touches, move what is flying
  function update(car, dt) {
    if (!data) return;
    cells.nearer(car.x, car.z);
    forms?.update(car.x, car.z);
    clock += dt;
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    const speed = Math.hypot(car.vx, car.vy);
    const S = world.meta.sector.size, G0 = world.meta.sector.grid0;
    if (speed > 0.3) {
      const M = car.spec.mass;
      let cvx = car.vx * fx + car.vy * rx, cvz = car.vx * fz + car.vy * rz, took = 0;
      const sx = Math.floor((car.x - G0) / S), sz = Math.floor((car.z - G0) / S);
      const hw = car.halfWid - 0.25;
      const wheels = [[car.a, -hw], [car.a, hw], [-car.b, -hw], [-car.b, hw]].map(([l, t]) => [car.x + fx * l + rx * t, car.z + fz * l + rz * t]);
      // the side of the car's centre line a point is on; dead centre picks one at random
      const sideOf = (px, pz) => { const l = (px - car.x) * rx + (pz - car.z) * rz; return Math.abs(l) > 0.05 ? Math.sign(l) : Math.random() < 0.5 ? -1 : 1; };
      const touches = (px, pz, reach) => {
        const dx = px - car.x, dz = pz - car.z;
        if (dx * dx + dz * dz > 49) return false;
        return Math.abs(dx * fx + dz * fz) < car.halfLen + reach && Math.abs(dx * rx + dz * rz) < car.halfWid + reach;
      };
      // a standing prop: its middle, or any point of its span
      const touchesProp = (e, reach) => {
        const sp = e.span || SPAN[e.kind];
        if (!sp) return touches(e.x, e.z, reach);
        for (let k = 0; k < sp.length; k++) if (touches(spanX(e.x, e.cs, e.sn, sp[k]), spanZ(e.z, e.cs, e.sn, sp[k]), sp[k][2])) return true;
        return false;
      };
      // a loose one, wherever it lies and however it is turned
      const touchesBody = (b) => {
        if (!b.span) return touches(b.obj.position.x, b.obj.position.z, b.reach);
        for (let k = 0; k < b.span.length; k++) {
          tmpS.copy(b.span[k][0]).applyQuaternion(b.obj.quaternion).add(b.obj.position);
          if (touches(tmpS.x, tmpS.z, b.span[k][1])) return true;
        }
        return false;
      };
      const meet = (rec) => {
        for (const e of rec.entries) {
          if (e.gone || e.kind === HUNG || e.kind === WALLLAMP || e.kind === POLELAMP) continue;
          const reach = reachOf(e);
          if (Math.abs(e.y - car.y) > 3 || !touchesProp(e, reach)) continue;
          hide(rec, e);
          const b = makeBody(e, rec);
          knocked[e.id] = 1;
          stats.smash('prop');
          const j = e.lies ? press(b, cvx, cvz, sideOf(e.x, e.z)) : hit(b, cvx, cvz, M, sideOf(e.x, e.z));
          took += j;
          // sometimes it snaps straight away, more often the faster the car; else maybe later, under a wheel
          if (canBreak(b) && Math.random() < (THIN[b.kind] ? Math.min(0.95, Math.max(0.6, (speed - 4) / 20)) : Math.min(0.5, Math.max(0.08, (speed - 6) / 40)))) split(b, impactCuts(b));
          cvx -= tmpN.x * j / M; cvz -= tmpN.z * j / M;
          saveTimer = 0.5;
        }
        for (const b of [...rec.loose]) {
          const p = b.obj.position;
          if (!b.obj.visible || Math.abs(p.y - car.y) > 2.5) continue;
          if (lying(b)) {
            const dx = p.x - car.x, dz = p.z - car.z;
            if (dx * dx + dz * dz < 64 + 25) driveOver(b, car, wheels, fx, fz, speed);
            continue;
          }
          if (!touchesBody(b)) continue;
          if (b.e.lies) {
            if (clock - (b.hitT ?? -9) < 1.2) continue;
            if (tmpV.set(0, 1, 0).applyQuaternion(b.obj.quaternion).y < 0.6) { rattle(b, car, speed); continue; }
            const j = press(b, cvx, cvz, sideOf(p.x, p.z));
            took += j; cvx -= tmpN.x * j / M; cvz -= tmpN.z * j / M;
            continue;
          }
          const side = sideOf(p.x, p.z);
          if (clock - (b.hitT ?? -9) < 1.5) {
            const j = shove(b, car, fx, fz, rx, rz, side);
            const k = Math.min(j / M, 0.3);
            cvx -= fx * k; cvz -= fz * k;
            took += 1e-6;
            continue;
          }
          const j = hit(b, cvx, cvz, M, side);
          if (j) { took += j; cvx -= tmpN.x * j / M; cvz -= tmpN.z * j / M; }
        }
      };
      for (let ax = sx - 1; ax <= sx + 1; ax++) for (let az = sz - 1; az <= sz + 1; az++) {
        const x0 = G0 + ax * S, z0 = G0 + az * S;
        if (car.x < x0 - 8 || car.x > x0 + S + 8 || car.z < z0 - 8 || car.z > z0 + S + 8) continue;
        const rec = live.get(`${ax}_${az}`);
        if (rec) meet(rec);
      }
      for (const rec of guests.values()) if (!rec.off && car.x > rec.box[0] - 8 && car.x < rec.box[2] + 8 && car.z > rec.box[1] - 8 && car.z < rec.box[3] + 8) meet(rec);
      if (took > 0) {
        car.vx = cvx * fx + cvz * fz; car.vy = cvx * rx + cvz * rz;
        car.hit = Math.max(car.hit, Math.min(3, took / M * 6));
      }
    }
    const sub = dt > 1 / 60 ? 2 : 1;
    for (const b of [...moving]) for (let k = 0; k < sub; k++) if (!b.asleep) step(b, dt / sub);
    if (saveTimer > 0 && (saveTimer -= dt) <= 0) {
      try { sessionStorage.setItem(knockKey, JSON.stringify(knocked)); } catch { /* private mode */ }
    }
  }

  fetch(`${DATA}props.json`).then((r) => r.json()).then((d) => {
    data = d;
    if (opts.clear) cleared = opts.clear(d);
    // hand-placed extras ([kind, x, z, bearing in degrees]) go at the end of their sector's list,
    // so the ids of the surveyed props (and what was knocked this session) stay the same
    if (opts.extra) {
      const S = world.meta.sector.size, G0 = world.meta.sector.grid0;
      for (const [kind, x, z, yaw, extra = 0] of opts.extra()) {
        const key = `${Math.floor((x - G0) / S)}_${Math.floor((z - G0) / S)}`;
        (d.sectors[key] ||= []).push(kind, x, z, yaw, extra);
      }
    }
    feetCame(feet);
    for (const f of waiting.splice(0)) f();
  }).catch(() => { /* no props baked: play without them */ });

  // (the ground at the foot of a lamp, a pole, a signal, a sign: src/world/feet.js. Bins, benches and what stands on paving leave none)
  function feet(s, line) {
    if (!data) return;
    for (const a of [s.vec && s.vec.props, data.sectors[`${s.sx}_${s.sz}`], s.bm && s.bm.lamps]) {
      if (a) for (let i = 0; i < a.length; i += data.stride) if ((a[i] >= 0 && a[i] <= SIGNAL) || a[i] === BOLLARD || a[i] === FLEXPOST || a[i] === LANTERN || isSign(a[i])) line(a[i + 1], a[i + 2], a[i + 1], a[i + 2], -0.25);
    }
  }
  feetBy(feet);
  // attach(sector, add) calls add(group) once the sector's props exist (now, or when the data arrives)
  const attach = (sector, add) => {
    const run = () => { if (sector.state === 'ready') jobs.add(function* () { const g = yield* buildSteps(sector); if (g) add(g); }, 'props'); };
    if (data) run(); else waiting.push(run);
  };
  attach.update = update;
  // a file's things that give way (`guests` above): `list` of { id, x, y, z, mass, reach, hide(), stands: [half its width, height], up: on a bridge,
  // span: feet of its own as SPAN's, and sh (with cs, sn: which way its arm points) or make() and, for what is tall and thin, long; feel: the corners it lies on, [along, up, through]; lies: a length of a fence, pressed over and driven over }. The knocked ones among them lie where they came to
  // rest at once. Said again with the same key, or with no list, the ones before go. What it gives back: `off` true, and nobody meets them (they are away just then)
  attach.guests = (key, list) => {
    const old = guests.get(key);
    if (old) { for (const b of old.loose) { b.geos.forEach((g) => g.dispose()); moving.delete(b); } opts.scene?.remove(old.group); guests.delete(key); }
    if (!list?.length) return;
    const box = [Infinity, Infinity, -Infinity, -Infinity], rec = { key, entries: list, loose: [], group: new THREE.Group(), box };
    for (const e of list) {
      e.kind = GUEST; e.gone = false; e.cs ??= 1; e.sn ??= 0;
      box[0] = Math.min(box[0], e.x); box[1] = Math.min(box[1], e.z); box[2] = Math.max(box[2], e.x); box[3] = Math.max(box[3], e.z);
    }
    for (const e of list) if (knocked[e.id]) { e.gone = true; e.hide(); layDown(e, rec); }
    // (what lies further off than its place reaches still wants its car: a pole thrown 20 m)
    for (const b of rec.loose) { const p = b.obj.position; box[0] = Math.min(box[0], p.x); box[1] = Math.min(box[1], p.z); box[2] = Math.max(box[2], p.x); box[3] = Math.max(box[3], p.z); }
    guests.set(key, rec);
    opts.scene?.add(rec.group);
    return rec;
  };
  world.giveWay = attach.guests;               // (a place built before there are props, or on a page without, stays solid: it asks whether this is there)
  attach.guest = (x, z) => { let best = null, bd = Infinity; for (const rec of guests.values()) for (const e of rec.entries) { const d = Math.hypot(e.x - x, e.z - z); if (!e.gone && d < bd) { bd = d; best = e; } } return best; };      // (for tests)
  attach.knockedCount = () => Object.keys(knocked).length;
  attach.given = () => [...guests.values()].flatMap((r) => r.entries);
  attach.moving = () => moving.size;
  attach.forms = forms;
  // nearest standing prop (for tests)
  attach.nearest = (x, z, kindTest = () => true) => {
    let best = null, bd = Infinity;
    for (const rec of live.values()) for (const e of rec.entries) {
      if (e.gone || !kindTest(e.kind)) continue;
      const d = Math.hypot(e.x - x, e.z - z);
      if (d < bd) { bd = d; best = e; }
    }
    return best && { id: best.id, kind: best.kind, x: best.x, y: best.y, z: best.z };
  };
  // the lamp posts within r of (cx, cz) still standing: fn(x, y, z, yaw) (the petunias on Pärnu's, src/world/prn/greens.js)
  attach.lamps = (fn, cx, cz, r) => {
    for (const rec of live.values()) for (let i = 0, l = rec.entries; i < l.length; i++) {
      const e = l[i];
      if ((e.kind === LIGHT || e.kind === PARK) && !e.gone && (e.x - cx) * (e.x - cx) + (e.z - cz) * (e.z - cz) < r * r) fn(e.x, e.y, e.z, Math.atan2(e.sn, e.cs));
    }
  };
  // what stands upright within r of (cx, cz), not knocked over: fn(x, y, z, half its width (under 0: a sign, a plate that wide over a thin post),
  // its height) (the shadows a street lamp throws, src/lamplight.js)
  attach.standing = (cx, cz, r, fn) => {
    for (const rec of live.values()) {
      if (rec.box && (cx < rec.box[0] - r || cx > rec.box[2] + r || cz < rec.box[1] - r || cz > rec.box[3] + r)) continue;
      for (let i = 0, l = rec.entries; i < l.length; i++) {
        const e = l[i], dx = e.x - cx, dz = e.z - cz;
        if (dx > r || dx < -r || dz > r || dz < -r || e.gone) continue;
        const s = STANDS[e.kind];
        if (s) fn(e.x, e.y, e.z, s[0], s[1]);
        else if (isSign(e.kind)) fn(e.x, e.y, e.z, -0.33, 2.86 + (e.lift || 0));
      }
    }
    for (const rec of guests.values()) {
      if (rec.off || cx < rec.box[0] - r || cx > rec.box[2] + r || cz < rec.box[1] - r || cz > rec.box[3] + r) continue;
      for (let i = 0, l = rec.entries; i < l.length; i++) { const e = l[i]; if (!e.gone && e.stands && Math.abs(e.x - cx) < r && Math.abs(e.z - cz) < r) fn(e.x, e.y, e.z, e.stands[0], e.stands[1]); }
    }
  };
  // where the lit heads of the street lamps hang, a list of x, y, z a map square (`heads`; one knocked over far under the ground: src/world/wetstreaks.js)
  const lit = [];
  attach.heads = () => { lit.length = 0; for (const rec of live.values()) if (rec.heads?.length) lit.push(rec.heads); return lit; };
  // every surveyed and hand-placed prop with its id (for tests)
  attach.all = () => (data ? Object.entries(data.sectors).flatMap(([key, a]) => { const r = []; for (let k = 0; k < a.length; k += data.stride) if (a[k] >= 0) r.push({ id: `${key}:${k / data.stride}`, kind: a[k], x: a[k + 1], z: a[k + 2], cleared: cleared.has(`${key}:${k / data.stride}`) }); return r; }) : []);
  attach.loose = (id) => { for (const rec of [...live.values(), ...guests.values()]) for (const b of rec.loose) if (b.id === id) return { p: b.obj.position.toArray(), q: b.obj.quaternion.toArray(), asleep: b.asleep, v: b.v.toArray(), w: b.w.toArray(), still: b.still }; return null; };
  attach._raw = (id) => { const r = []; for (const rec of [...live.values(), ...guests.values()]) for (const b of rec.loose) if (b.id === id) r.push(b); r.wake = (b) => { b.asleep = false; b.age = 0; b.still = 0; moving.add(b); }; return r; };
  attach.bodies = (id) => { const r = []; for (const rec of [...live.values(), ...guests.values()]) for (const b of rec.loose) if (b.id === id) r.push({ idx: b.idx, p: b.obj.position.toArray(), lying: !!lying(b), asleep: b.asleep, ax: b.seg && new THREE.Vector3(0, 1, 0).applyQuaternion(b.obj.quaternion).toArray() }); return r; };
  return attach;
}
