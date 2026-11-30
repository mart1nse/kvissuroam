// How far a car flew off the ERM's roof (Martin, 30 Nov 2026: "When you launch from the roof of ERM then after
// falling, show how many meters you travelled").
// The last spot where the car's wheels were on the roof is the take-off; the first touch of anything well below
// it (the ground, a car park, a parked car's top) is the landing. The distance is along the ground, take-off to
// landing, the way a long jump is measured. A hop over a skylight that comes down on the roof again is no jump,
// nor a roll down the plates at the east end to the runway (it has to come down over 4 m below where it left).
// A few sums a frame, nothing drawn but the message.
const NEAR = 1.0;         // the car's wheels within this of the roof's top: on the roof
const KEEP = 1.0;         // s: tipping over the edge, the car can lie on it a moment before it is in the air
const DROP = 4;           // m: it came down at least this far below its take-off
const AIR = 0.4;          // s: in the air at least this long
const MOVED = 40;         // m in one step: put somewhere else (R, the map, the garage): no jump
const BEST = 'kvissuroam.ermJumpBest';

export function createErmJump(roofAt, show) {
  let on = null, fly = null, px = NaN, pz = NaN, t = 0;
  let best = 0;
  try { best = +localStorage.getItem(BEST) || 0; } catch { /* no storage */ }
  return {
    reset() { on = fly = null; px = pz = NaN; },
    update(car, dt) {
      t += dt;
      if (Math.abs(car.x - px) + Math.abs(car.z - pz) > MOVED) on = fly = null;
      px = car.x; pz = car.z;
      const top = roofAt(car.x, car.z);
      const onIt = top > -Infinity && Math.abs(car.y - top) < NEAR;
      if (car.airborne) {
        if (!fly && on && t - on.t < KEEP) fly = { x: on.x, z: on.z, y: on.y, t };
        if (fly && t - fly.t > 30) fly = null;           // (a Rocket on its thrusters: long gone)
        return;
      }
      if (onIt) { on = { x: car.x, z: car.z, y: car.y, t }; fly = null; return; }
      if (fly) {
        const air = t - fly.t, drop = fly.y - car.y;
        if (air > AIR && drop > DROP) {
          const m = Math.round(Math.hypot(car.x - fly.x, car.z - fly.z) * 10) / 10;
          const was = best;
          if (m > best) { best = m; try { localStorage.setItem(BEST, String(m)); } catch { /* no storage */ } }
          show({ m, air, drop, best, newBest: m > was && was > 0 });
        }
        fly = null; on = null;
      } else if (on && t - on.t > KEEP) on = null;
    },
  };
}

// the message: "ERM JUMP 54.3 M", and the player's best off this roof
export const jumpText = ({ m, best, newBest }) => `ERM JUMP ${m.toFixed(1)} M${newBest ? ' · NEW BEST' : best > m ? ` · BEST ${best.toFixed(1)} M` : ''}`;
