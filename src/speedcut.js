// Less detail at speed (Martin, 30 Nov 2026, on the Pirita-Kose lap: "from 120 km/h onwards it's all a blur anyway and
// the higher the speed gets it seems like some very small micro waits are perhaps happening. Start reducing the quality
// and/or depth from 100 km/h onwards aggressively"). The speed is the camera's own over the ground (so it holds for a
// watched car, a replay and the side views too), smoothed over about half a second; a jump (a place, a respawn) is
// not a speed. Above 100 km/h the cut grows to its full at 140 km/h, in quarter steps with a margin either side, so a
// speed held near a step does not flip between two. What it changes costs nothing to change (no shader, no building):
// - the leafy trees come nearer (scenery.js setTreeSpeed: down to 55% of the distance the graphics level gives, the
//   rest of the wood stays its flat picture), and the close-tree pool is filled every 10 m of the way, not every 6;
// - things small on the screen far off are left out of the drawing (still.js haze.small: a bounding sphere under 0.6%
//   of its distance from the camera, beyond 50 m, at the full cut: some 4 pixels across on a laptop's screen);
// - from half the cut (120 km/h) the far ground (terrain.js setCoarseFast) draws every second line of its grid, as the
//   lower graphics levels always do: 580 of the 1,700 thousand triangles of a frame in the lap's woods were that ground.
// ?speedcut=0 turns it off (for comparing).
export const SPEED_FROM = 100, SPEED_FULL = 140;    // km/h
export const TREE_CUT = 0.45, SMALL_CUT = 0.006, COARSE_CUT = 0.5;

export function createSpeedCut({ on = true } = {}) {
  let lx = NaN, lz = NaN, v = 0, cut = 0, force = null;
  return {
    // (tests: hold the cut at this, or null to follow the speed again)
    set force(c) { force = c; },
    get kmh() { return v * 3.6; },
    get cut() { return cut; },
    // the camera's position this frame and the real time since the last (s); returns the cut, 0 to 1 in quarters
    feed(pos, dt) {
      if (dt > 0 && lx === lx) {
        const d = Math.hypot(pos.x - lx, pos.z - lz) / dt;
        if (d < 120) v += (d - v) * Math.min(1, dt / 0.5);     // (over 430 km/h: a jump, not a speed)
      }
      lx = pos.x; lz = pos.z;
      if (force !== null) return force;
      if (!on) return 0;
      const raw = Math.min(1, Math.max(0, (v * 3.6 - SPEED_FROM) / (SPEED_FULL - SPEED_FROM)));
      const q = Math.round(raw * 4) / 4;
      if (q !== cut && Math.abs(raw - cut) > 0.18) cut = q;
      return cut;
    },
  };
}
