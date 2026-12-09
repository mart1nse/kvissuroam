// A halo that comes and goes with what the player does on a track fades in and out over FADE_S seconds instead of
// popping (Martin 9 Dec 2026: "if the halos come in and out based on what you are doing on the track. make them fade
// in and out, 1s long perhaps. makes it more smooth"). Only a material's opacity moves (a uniform: no new shader, no
// rebuilt material), and what is faded all the way out is not drawn.
//
// fader(secs): a function (on) => how far in (0..1, eased), called once a frame; it keeps its own wall clock, so a
// stop (the garage, another tab) does not jump it more than a tenth of a second.
export const FADE_S = 1;

export function fader(secs = FADE_S) {
  let v = 0, t = null;
  return (on) => {
    const now = performance.now(), dt = t == null ? 0 : Math.min(0.1, Math.max(0, now - t) / 1000);
    t = now;
    v = on ? Math.min(1, v + dt / secs) : Math.max(0, v - dt / secs);
    return v * v * (3 - 2 * v);
  };
}
