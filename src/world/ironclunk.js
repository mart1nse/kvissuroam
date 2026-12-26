// Our own wheels over the iron in the road, heard as a soft clunk (src/audio-cover.js): Helsinki Thunder's lids and grates were the first (src/world/hel/thunderlitter.js), and since
// 26 Dec 2026 every city's own (Martin: "clunking covers actually perhaps universal for city ones?"). Only for the ear: the car feels nothing of it.
//
//   wheelsOver(car, was, near, clunk)     once a frame: what each wheel passed since the last one. was: 8 figures kept between frames (WHEELS_OFF puts them back);
//                                         near: [{ x, z, r, kind }] of what lies round the car, or undefined
//   createStreetClunk({ irons, clunk })   a town's: irons(x, z, r, put) as src/world/steamplaces.js hands them over; .update(car or null, turn)
export const wheelsWas = () => new Float32Array(8).fill(1e9);
export const wheelsOff = (was) => { was[0] = was[2] = was[4] = was[6] = 1e9; };
export function wheelsOver(car, was, near, clunk) {
  const sn = Math.sin(car.yaw), cs = Math.cos(car.yaw), hw = (car.spec.track || 1.5) / 2, v = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
  for (let k = 0; k < 4; k++) {
    const lx = k < 2 ? car.a : -car.b, ly = k % 2 ? hw : -hw, x = car.x + sn * lx + cs * ly, z = car.z - cs * lx + sn * ly, x0 = was[k * 2], z0 = was[k * 2 + 1], mx = x - x0, mz = z - z0, l2 = mx * mx + mz * mz;
    was[k * 2] = x; was[k * 2 + 1] = z;
    if (!near || l2 < 1e-6 || l2 > 16 || v < 1.2) continue;
    for (let j = 0; j < near.length; j++) {
      const n = near[j], px = n.x - x0, pz = n.z - z0, t = (px * mx + pz * mz) / l2;
      // (its middle passed in this very frame, so once a wheel; and the tyre over it, not beside it)
      if (t < 0 || t >= 1 || Math.abs(px * mz - pz * mx) > (n.r + 0.09) * Math.sqrt(l2)) continue;
      clunk(n.kind, Math.min(1, v / 28));
    }
  }
}

const REACH = 26, STEP = 12;                      // m round the car it knows of; how far the car goes before it asks again
export function createStreetClunk({ irons, clunk }) {
  const was = wheelsWas(), near = [], spare = [];
  let lx = 1e9, lz = 1e9, seen = -1;
  const put = (x, y, z, drain) => { const n = spare.pop() || { x: 0, z: 0, r: 0, kind: '' }; n.x = x; n.z = z; n.r = drain ? 0.29 : 0.33; n.kind = drain ? 'grate' : 'lid'; near.push(n); };
  return {
    update(car, turn = 0) {
      if (!car || car.airborne || car.inWater) { wheelsOff(was); return; }
      if (turn !== seen || Math.abs(car.x - lx) > STEP || Math.abs(car.z - lz) > STEP) {
        lx = car.x; lz = car.z; seen = turn;
        while (near.length) spare.push(near.pop());
        irons(lx, lz, REACH, put);
      }
      if (near.length) wheelsOver(car, was, near, clunk); else wheelsOff(was);
    },
    get known() { return near.length; },
  };
}
