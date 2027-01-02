// Ahvenisto's quick steering against a slide for whoever comes to drift at Biķernieki (behind ?riga=1; Martin, 2 Jan 2027: "when coming from the general
// spawn and if you have driven past the portas by 20m, the quick steering is enabled. this allows yo to go into a nice slide already before the drift
// scoring area ... crossing start/finish puts your steering back to normal as you start a ne lap ... just in case reset steering every crossing of start
// finish for RX and speedway", and of timed laps, which pass there too: "every hot lap. i think that fine for the last corner, let it be on from that
// point until the start line"). All of Riga has Rapla's gentler one otherwise (WIDE in src/main.js); the locks are the same in both.
//
// It goes by the way the car came, as the walls there do (src/world/riga/bikswitch.js), never by a mode:
// - on: over the line across the circuit's road PAST m behind the gate with the portals (`gate`, its lap metre), the way the circuit is driven. So the
//   rallycross, which has the same road the other way, and the speedway never get it. Back over that line the other way it goes again.
// - off: over the start and finish line of any of the three tracks, either way; AREA m from the circuit's road and the drift course; put anywhere else
//   (`placed`: H, R, the map, the garage, a portal, a race's grid), or moved further in one step than any car drives.
// Driven off it goes over EASE m, so the wheels of a car that is still sliding at the line never lose their quickness in one step; put somewhere, at once.
import LAP from './bikernieki.json';
import DRIFT from '../world/riga/bikernieki-drift.json';
import { BIKRX_RX } from './bikrxrules.js';
import { SPEED_RX } from './speedwayrules.js';

export const PAST = 20, EASE = 30, AREA = 60;
const BESIDE = 12, LINE_OUT = 25, JUMP = 15;            // m: how far beside the road the point reaches, how far to each side of its middle the circuit's line, the longest step that is driven
const P = LAP.pts, N = P.length;

// across the lap at metre m, so far to each side of its middle: its two ends and the way the lap goes there
function across(m, out) {
  const f = m / 2, i = Math.floor(f) % N, k = f - Math.floor(f), a = P[i], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l, x = a[0] + (b[0] - a[0]) * k, z = a[1] + (b[1] - a[1]) * k;
  return [x + tz * out, z - tx * out, x - tz * out, z + tx * out, tx, tz];
}
// a track's own line [x, z, x, z] as one of those (which way it is driven does not matter there)
function own(f) { const l = Math.hypot(f[2] - f[0], f[3] - f[1]); return [f[0], f[1], f[2], f[3], (f[3] - f[1]) / l, -(f[2] - f[0]) / l]; }
export const hwAt = (m) => LAP.hw[Math.floor(m / 2) % N];
export const pointLine = (gate) => across(gate + PAST, hwAt(gate + PAST) + BESIDE);
export const LINES = [across(0, LINE_OUT), own(BIKRX_RX.FINISH), own(SPEED_RX.FINISH)];

// 1 if the way from a to b goes over line L the way it is driven, -1 the other way, 0 if it does not
export function over(L, ax, az, bx, bz) {
  const sa = (ax - L[0]) * L[4] + (az - L[1]) * L[5], sb = (bx - L[0]) * L[4] + (bz - L[1]) * L[5];
  if (sa < 0 === sb < 0) return 0;
  const k = sa / (sa - sb), x = ax + (bx - ax) * k - L[0], z = az + (bz - az) * k - L[1], ux = L[2] - L[0], uz = L[3] - L[1], along = (x * ux + z * uz) / (ux * ux + uz * uz);
  return along < 0 || along > 1 ? 0 : sa < 0 ? 1 : -1;
}

// usual, quick: { rate, from } (radians a second, radians of slide from which on it comes in; physics.js world.oppRate, oppFrom). Between the two it is a
// share of both: from 0.1 radians on is what the physics takes for "at once".
export function createDriftSteer(world, { gate, usual, quick }) {
  const ON = pointLine(gate), from = gate + PAST, near = [];
  for (let m = from; m < 2 * N; m += 10) near.push(P[Math.floor(m / 2)]);
  for (let i = 0; i < DRIFT.mid.length; i += 3) near.push(DRIFT.mid[i]);
  let on = false, k = 0, px = NaN, pz = NaN, far = 0;
  const put = (share) => {
    k = share;
    world.oppRate = usual.rate + (quick.rate - usual.rate) * k;
    world.oppFrom = usual.from + (quick.from - usual.from) * k;
  };
  const there = (x, z) => {
    for (let i = 0; i < near.length; i++) { const dx = near[i][0] - x, dz = near[i][1] - z; if (dx * dx + dz * dz < AREA * AREA) return true; }
    return false;
  };
  put(0);

  return {
    // the car at x, z in this step (world.lockZone: physics.js asks it once a step)
    step(x, z) {
      const dx = x - px, dz = z - pz, d = Math.sqrt(dx * dx + dz * dz), ax = px, az = pz;
      px = x; pz = z;
      if (!(d > 0)) return;                                            // (stands, or its first step since it was put here)
      if (d > JUMP) { on = false; put(0); return; }
      const way = over(ON, ax, az, x, z);
      if (way) { on = way > 0; far = 0; }
      if (on) {
        for (let i = 0; i < LINES.length; i++) if (over(LINES[i], ax, az, x, z)) on = false;
        if ((far += d) > 8) { far = 0; if (!there(x, z)) on = false; }
      }
      if (on ? k < 1 : k > 0) put(on ? 1 : Math.max(0, k - d / EASE));
    },
    // the car is put somewhere: the usual steering, at once
    placed() { on = false; px = pz = NaN; if (k) put(0); },
    // and it is put there to drift (DRIFT): at once the quick one where that start lies past the point already
    begin(x, z) {
      let best = 30 * 30, m = -1;
      for (let i = 0; i < N; i++) { const dx = P[i][0] - x, dz = P[i][1] - z, q = dx * dx + dz * dz; if (q < best) { best = q; m = i * 2; } }
      if (m >= from) { on = true; far = 0; put(1); }
    },
    get on() { return on; },
    get share() { return k; },
  };
}
