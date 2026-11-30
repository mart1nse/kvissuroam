// The wheels on their springs, as drawn (Martin 29 Nov 2026: "the tires themselves should not tilt under the ground but
// remain more or less on the same place but the car on top of it tilts. so in a left fast corner with lots of load on
// the right side, the car goes deep with the wheel wells close to the tires while the other side is increasing the
// wheel to fender gap").
//
// Drawing only: the physics, the body's pose and everything worked out from it stay as they were. The body leans over
// its wheels by (lean): the difference between the body's pitch and roll and the ground's under it. Each wheel's node
// (its steer, a child of the body's group) is moved up or down in the body by that lean at its corner and turned back
// by it, so the tyre stays upright on the ground while the arch over it closes (the loaded side) or opens. How far a
// wheel goes up into its arch (BUMP) and down out of it (DROOP) is held, so a hard lean never puts a tyre through the
// wing: beyond that the wheels lean with the body a little, as before.
//
// Four nodes a car a frame, set as the steer was set before: no new objects, nothing to build or send to the card.
// The node's offset is kept as a difference (userData.susY), so code that moves a wheel's node (glbbody.js wheelOut)
// still finds it where it put it.

const BUMP = 0.045, DROOP = 0.075;   // m, how far a wheel rises into its arch and drops out of it, at most
const TURN = 0.14;                   // rad, the most lean a wheel is turned back by
// (and the wheels' negative camber, their tops in towards the car, never out: a little standing, and more the further a
// wheel is pushed up into its arch or let down out of it as the body leans; a touch at the front, more at the rear.
// Martin 30 Nov 2026: the inside wheels stood upright under a leaning body and read as positive camber. rad standing,
// and added at CAMBER_AT m of travel, no more past it)
const CAMBER0_F = 0.012, CAMBER0_R = 0.02, CAMBER_F = 0.025, CAMBER_R = 0.045, CAMBER_AT = 0.06;

const NAMES = ['fl', 'fr', 'rl', 'rr'];

// dp: the ground's pitch less the body's (positive: the body dives at the nose over its wheels); dr: the body's roll
// less the ground's (positive: the left side stands high). steer: the front wheels' angle, as car.steer.
export function settleWheels(wheels, dp, dr, steer) {
  if (!wheels) return;
  if (dp > TURN) dp = TURN; else if (dp < -TURN) dp = -TURN;
  if (dr > TURN) dr = TURN; else if (dr < -TURN) dr = -TURN;
  for (let i = 0; i < 4; i++) {
    const w = wheels[NAMES[i]];
    if (!w) continue;
    const st = w.steer, u = st.userData, p = st.position;
    // (in the body: x to the right, z to the tail; a wheel rises into its arch by its corner's share of the lean)
    const push = p.x * dr - p.z * dp;
    let dy = push;
    if (dy > BUMP) dy = BUMP; else if (dy < -DROOP) dy = -DROOP;
    const cam = i < 2 ? CAMBER0_F + CAMBER_F * Math.min(1, Math.abs(push) / CAMBER_AT) : CAMBER0_R + CAMBER_R * Math.min(1, Math.abs(push) / CAMBER_AT);
    p.y += dy - (u.susY || 0);
    u.susY = dy;
    // (turned back by the lean about the body's own axes first, then steered about its upright; the camber about the
    // body's length too: a right wheel's top turns to the left by a positive angle)
    if (st.rotation.order !== 'XZY') st.rotation.order = 'XZY';
    st.rotation.set(dp, i < 2 ? -steer : 0, dr + (p.x > 0 ? cam : -cam));
  }
}

// How much of the lean the wheels take: 1 on the ground, eased to 0 while the car is not simply on its wheels (in the
// air, coming down, tipping over an edge, thrown over, in water), where the wheels hang in the body as before.
export function settleShare(k, onWheels, dt) {
  const to = onWheels ? 1 : 0;
  return k + (to - k) * Math.min(1, dt * 10);
}
