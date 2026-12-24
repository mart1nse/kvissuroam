// Rapla's opposite lock, and faster steering against a slide, in the stadium area of Ahvenisto (Martin, 23 Dec 2026, with a pink line round it on a map: "when the
// players is driving in the stadium area (with some buffer outward just in case), then oppostie lock setting change to the
// setting in rapla,once player is back on the other parts of the track then regular lock applies. It is fine if the lock is
// enable for regular circuit laps when being on the stadium area"). STADIUM is that line in the map's metres.
//
// It goes by where the car stands and by nothing else, worked out again at every step (physics.js world.lockZone): whatever
// puts the car somewhere (H, R, the map, the garage, a race's grid) needs to know nothing of it, and there is nothing to put
// back afterwards. Past the line Rapla's lock goes on for FULL metres and fades into the town's own over the next FADE, so
// the wheels of a car that slides out of the area never lose a third of their lock in one step.
import { ringIndex } from '../world/ringindex.js';

export const STADIUM = [[69, 357], [57, 357], [41, 351], [-12, 322], [-24, 314], [-36, 302], [-58, 277], [-66, 266], [-87, 213],
  [-103, 187], [-107, 169], [-108, 127], [-114, 85], [-113, 64], [-110, 45], [-106, 32], [-106, 24], [-112, 5], [-131, -28],
  [-134, -44], [-133, -53], [-130, -62], [-115, -73], [-92, -77], [-54, -78], [-33, -83], [-11, -83], [2, -79], [16, -72],
  [44, -61], [61, -53], [74, -43], [95, -18], [129, 36], [185, 86], [192, 97], [199, 130], [212, 176], [223, 208], [228, 265],
  [226, 289], [220, 304], [214, 314], [199, 319], [189, 329], [184, 332], [158, 339], [134, 339], [118, 346]];
export const FULL = 10, FADE = 30;

// How much of the area's lock there is at a spot: 1 inside a closed outline and `full` metres round it, 0 from full + fade metres out.
export function zoneShare(RING, full, fade) {
  const inside = ringIndex(RING), N = RING.length, REACH = full + fade;
  const E = new Float64Array(N * 4), BOX = [Infinity, Infinity, -Infinity, -Infinity];
  for (let i = 0; i < N; i++) {
    const [x, z] = RING[i], [x1, z1] = RING[(i + 1) % N];
    E[i * 4] = x; E[i * 4 + 1] = z; E[i * 4 + 2] = x1 - x; E[i * 4 + 3] = z1 - z;
    BOX[0] = Math.min(BOX[0], x); BOX[1] = Math.min(BOX[1], z); BOX[2] = Math.max(BOX[2], x); BOX[3] = Math.max(BOX[3], z);
  }

  return (x, z) => {
    if (!(x > BOX[0] - REACH && z > BOX[1] - REACH && x < BOX[2] + REACH && z < BOX[3] + REACH)) return 0;
    if (inside(x, z)) return 1;
    let d2 = Infinity;
    for (let o = 0; o < N * 4; o += 4) {
      const ex = E[o + 2], ez = E[o + 3], px = x - E[o], pz = z - E[o + 1];
      const t = Math.max(0, Math.min(1, (px * ex + pz * ez) / (ex * ex + ez * ez))), dx = px - ex * t, dz = pz - ez * t;
      const q = dx * dx + dz * dz;
      if (q < d2) d2 = q;
    }
    return Math.max(0, Math.min(1, (REACH - Math.sqrt(d2)) / fade));
  };
}
export const stadiumShare = zoneShare(STADIUM, FULL, FADE);

// The town's lock (degrees, every car alike) and the area's (Rapla's: every car, a rear-drive one, a powerful rear-drive one)
// put into the world for the car at x, z, and how fast the wheels turn against a slide there on keys, buttons and a pad (rate,
// degrees a second: QUICK in src/main.js; physics.js world.oppRate; null: whatever the world has stays). A key is all or
// nothing, and the game winds the wheels on at 35 degrees a second at 45 km/h, 26 at 60 and 22 from 80 on, while the tail of a
// powerful car goes out at 65: at the speeds of this layout the angle got away before the wheels were there, whatever the lock.
// Martin, 23 Dec 2026: "simulate the locks and steering speed with keyboard on off nature": the figures in tools/fin/README.md.
// Out of the area all three locks are the town's and the speed is the game's own, so the physics work out what they do without any of it.
// (share: another area's, Vantaa's kart track: src/race/vantaalap.js kartShare)
export function stadiumLock(world, town, area, rate, share = stadiumShare) {
  return (x, z) => {
    const k = share(x, z);
    if (rate !== null) world.oppRate = rate * k * Math.PI / 180;
    world.oppLock = (town + (area.all - town) * k) * Math.PI / 180;
    world.oppLockRwd = (town + (area.rwd - town) * k) * Math.PI / 180;
    world.oppLockHot = (town + (area.hot - town) * k) * Math.PI / 180;
  };
}
