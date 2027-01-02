// Walls that give a little (Martin, 25 Dec 2026, of Ahvenisto's drift layout: "make the rear bumpers of the cars "soft" so there is less of a
// sudden impact when clipping the rear in the outside barrier? or make the surface of the walls just a touch softer too, so you can
// just get away with a few brushes there"). Only where the place says so (`world.softWalls`: there and never on a timed lap,
// src/race/ahvdriftlap.js); every other wall in every city is as hard as it was, to the last figure.
//
// Two things make a brush of the tail end a slide. The wall stops it in one step of the physics, and as the tail is a long lever
// that step turns the car by up to a quarter of a turn a second at once, faster than anybody steers. So the last hand's breadth before
// the wall is a cushion that takes the speed into it over some tenths of a second (`cushion`), and what reaches the wall all
// the same pushes the whole car off more than it turns it, without the bounce and with hardly any rub (`giveOf`, read by the wall's
// own push in physics.js). Both fade with how hard the wall is met: a brush is forgiven, a crash is a crash.
export const PAD = 0.22;                  // m of cushion before the wall
const EASY = 3.5, HARD = 8;               // m/s into the wall: forgiven whole up to the first, not at all from the second
const FIRM = 26, STIFF = 34;              // the cushion: how fast it takes the speed into it (1/s at its full depth), and its push (m/s/s at its full depth)
export const ARM = 0.7, RUB = 0.29;       // of the lever, and of the rub, left out of a brush

// how much a wall gives for a speed into it: 1 a brush, 0 a crash
export const giveOf = (v) => (v <= EASY ? 1 : v >= HARD ? 0 : (HARD - v) / (HARD - EASY));

// The deepest place of the car's outline, widened by PAD, in any of the boxes: { d, nx, nz, ox, oz } in `deep`; find() is
// handed to physics.js's boxContact in place of the wall's push
export const deep = { d: 0, nx: 0, nz: 0, ox: 0, oz: 0 };
export function find(nx, nz, ox, oz, pen) { if (pen > deep.d) { deep.d = pen; deep.nx = nx; deep.nz = nz; deep.ox = ox; deep.oz = oz; } }
// Its push for one step. w: [the car's speed along x, z], changed in place; yaw rate in the car. True if there was one
export function cushion(car, m, dt, w, quiet = false) {
  const { nx, nz } = deep, d = Math.min(1, deep.d / PAD);
  if (!(d > 0)) return false;
  const ox = deep.ox, oz = deep.oz, vn = (w[0] - car.yawRate * oz) * nx + (w[1] + car.yawRate * ox) * nz;
  if (vn >= 0) return false;                                     // (on its way out: let go, never thrown back)
  const give = giveOf(-vn), rn = (ox * nz - oz * nx) * (1 - ARM * give);
  // (never more than what stops the speed into it)
  const j = Math.min(-vn, (-vn * FIRM * d + STIFF * d) * dt) / (1 / m + (rn * rn) / car.iz);
  w[0] += j * nx / m; w[1] += j * nz / m;
  car.yawRate += rn * j / car.iz;
  car.hit = Math.max(car.hit, -vn * 0.4);                        // (heard and felt as a brush)
  if (!quiet) car.gaveAt = car.time;                                   // (a lap that was on is over with it: ahvdriftlap.js)
  return true;
}

// A wall that gives to a sliding tail alone, whatever is on (Martin, 2 Jan 2027, of Ahvenisto's right-hand barrier before the fork to the drift course: "a small
// rear slide into it should not impact"): a box of world.addSolids says `tail: true`. Only while the car goes TAIL or more sideways and for its back half, so
// whoever drives round along that wall with the nose ahead meets it as hard as it is, and no lap ends for a brush (`quiet`). Whether that is so now:
const TAIL = 0.14, TAIL_V = 5;            // (the tangent of 8 degrees; m/s)
export function tailSlides(car, boxes) {
  if (!(Math.abs(car.vy) > TAIL * Math.abs(car.vx)) || !(car.vx * car.vx + car.vy * car.vy > TAIL_V * TAIL_V)) return false;
  for (let k = 0; k < boxes.length; k++) if (boxes[k].tail === true) return true;
  return false;
}
