// What stands round the car, as a ring of heights: how high the trees and the houses reach over the horizon, 48 ways round (28 Dec 2026, of ten ideas for slower
// machines: "which would make the rich look realism come into effect in lower levels too", "even better if they take less"). On a level without the look round
// the car (src/reflect.js) the paint mirrored one made-up line of woods, the same on a street as in a field. Now that line is these
// heights: crowns where trees stand, roofs with some lit windows where houses do, and next to nothing in the open. Asked of the map's own lists as the car goes, a few
// ways a frame, and written into the paint's picture every 20 m or so: no drawing of the scene, no picture or program more. ?skyline=0 without.
export const WAYS = 48;
const TREES_R = 60, FAR = [7, 12, 19, 28, 40, 54], STEP = 20, LEAST = 1.2, A_FRAME = 8, EYE = 1, MOST = 0.62;
const ONE = (Math.PI * 2) / WAYS;

export function createSkyline(map) {
  // (two figures a way, the trees' and the houses' height as the sine of the angle: what the picture's program reads)
  const list = new Float32Array(WAYS * 2), next = new Float32Array(WAYS * 2);
  let world = null, px = 1e9, pz = 0, py = 0, k = -1, since = 1e9;
  const sine = (up, dist) => (up <= 0 ? 0 : Math.min(MOST, up / Math.sqrt(up * up + dist * dist)));
  function tree(s, i) {
    const r = s.trees, dx = r[i * 6] - px, dz = r[i * 6 + 2] - pz, d = Math.max(3, Math.sqrt(dx * dx + dz * dz));
    const h = sine(r[i * 6 + 1] + r[i * 6 + 3] * 0.92 - py, d), wide = Math.atan(Math.max(1, r[i * 6 + 4] * 0.5) / d), mid = Math.atan2(dz, dx) + Math.PI;
    for (let a = Math.ceil((mid - wide) / ONE - 0.5), b = Math.floor((mid + wide) / ONE - 0.5 + 1e-6); a <= b; a++) put(a, h);
    put(Math.floor(mid / ONE), h);
  }
  function put(a, h) { const j = (((a % WAYS) + WAYS) % WAYS) * 2; if (h > next[j]) next[j] = h; }
  function roofs(a) {
    const c = -Math.cos((a + 0.5) * ONE), s = -Math.sin((a + 0.5) * ONE);
    for (let i = 0; i < FAR.length; i++) {
      const top = world.roofSoon(px + c * FAR[i], pz + s * FAR[i]);
      if (top > -1e8) { const h = sine(top - py, FAR[i]); if (h > next[a * 2 + 1]) next[a * 2 + 1] = h; }
    }
  }
  return {
    list,
    // once a frame; true when the ring has been taken anew
    look(at, dt) {
      since += dt;
      if (!(world ||= map())) return false;
      if (k < 0) {
        const dx = at.x - px, dz = at.z - pz;
        if (since < LEAST || dx * dx + dz * dz < STEP * STEP) return false;
        px = at.x; pz = at.z; py = at.y + EYE; next.fill(0); k = 0; since = 0;
        world.treesNear(px, pz, TREES_R, tree);
        return false;
      }
      for (let n = 0; n < A_FRAME && k < WAYS; n++, k++) roofs(k);
      if (k < WAYS) return false;
      k = -1; list.set(next);
      return true;
    },
  };
}
