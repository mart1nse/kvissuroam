// The car lift up the TV tower and the terrace it leads to (Martin, 29 Nov 2026): where they stand. How the lift, the terrace's rail and its lap work is
// src/world/towerlift.js, shared with the Olympic Stadium's in Helsinki (src/world/hel/stadiontower.js); the sums in between src/world/towersite.js.
// The platform stands on the south-west side of the podium, the far side from the entrance (Martin, 29 Nov evening: "move it to the other side of the building").
import { towerSite } from '../towersite.js';
import { createTowerLift } from '../towerlift.js';

export const TOWER = [2307.2, -940.2], TERRACE = 172.7;       // the shaft's middle; the terrace's floor over its foot
// the terrace: a ring from the storey's glass to the rail (r 13.4 the storey, 21.4 the rail, both teletorn.js)
export const TER_IN = 13, TER_OUT = 21.4;
const HW = 3, ANG = Math.PI * 0.75, yawOf = (ex, ez) => Math.atan2(-ez, ex);
const U = [Math.cos(ANG), Math.sin(ANG)];

// The map's baked outline of the tower (the podium's, r 25, with the head's roofs up to 199 m over parts of it, 0.5 to
// 1.3 m out from the storey's glass) held cars off the glass (Martin 30 Nov: "allow to drive more inside to the wall").
// Freed only round the glass, it left a pocket in the outline that drew a car in through the storey's wall and held
// it there (Martin 1 Dec: "got stuck when driving too close to the inner side"). So the whole outline inside the
// podium's wall is freed (r 23.4: a square in the middle and 16 boxes round it, their corners inside the
// podium's wall), and the bridge's strip out past the podium to the lift,
// so nothing up here is in the outline: the storey's wall, the rail and the lift's walls hold the car, and the
// podium's own wall (teletorn.js) the cars below. Freed at the start, before the tower's squares are in, so a
// square pays for it as it loads, in steps (freed inside the build it was a 185 ms stand-still on the Pirita lap).
const FREE = [
  { x: TOWER[0], z: TOWER[1], yaw: 0, hx: 16.5, hz: 16.5 },
  ...Array.from({ length: 16 }, (_, k) => {
    const t = ((k + 0.5) / 16) * Math.PI * 2, cx = Math.cos(t), cz = Math.sin(t);
    return { x: TOWER[0] + cx * 19.2, z: TOWER[1] + cz * 19.2, yaw: yawOf(-cz, cx), hx: 4.75, hz: 4.2 };   // r 15..23.4
  }),
  { x: TOWER[0] + U[0] * 24.25, z: TOWER[1] + U[1] * 24.25, yaw: yawOf(U[0], U[1]), hx: 5.25, hz: HW + 1 },
];

export const SITE = towerSite({
  at: TOWER, floor: TERRACE, inner: TER_IN, out: TER_OUT, storey: 5.2,
  ang: ANG, r: 32, hw: HW,                   // from the tower's middle to the lift: south-west, the far side from the gallery
  // the jump's board goes out through a gap of its own in the rail, east, straight at the private houses on Põdrakanepi tee 120 m away (Martin 1 Dec 2026:
  // "directed toward the eramajad"; south before), three eighths of the way round from the lift's bridge; the target on that street among them
  jumpAng: 0, jumpHw: 2.6, boardEnd: 30.5, target: [TOWER[0] + 168, TOWER[1] + 6],
  free: FREE,
  // (the board's field is freed with the lift's, the outline inside the podium, out past the podium's edge: a car on it is then never half in the map's outline)
  boardFree: [26, 6.5],
  words: { lift: 'TV TOWER LIFT', top: 'THE TERRACE · 172 M · DRIVE ROUND IT' },
  lapKey: 'kvissuroam.towerLap.tallinn', bestKey: 'kvissuroam.towerJumpEast.tallinn',   // (a new key since the target moved east)
});
export const LIFT_AT = SITE.lift, railPieces = SITE.railPieces;
export const createTeletornLift = (scene, world, opts) => createTowerLift(SITE, scene, world, opts);
