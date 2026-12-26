// A wheel going over iron in the road (Martin, 26 Dec 2026: "do 1, 2, 3, 4", 1 being manhole covers and drain grates "with a soft clunk as a wheel
// crosses them"): the thump of the tyre on the lid, and the lid answering in its frame, well damped by what lies on it. 'lid' heavy and low, 'grate' hollow over its
// gully with a second knock as it settles, 'cap' a small tick. level 0 to 1 by the speed. Nothing runs between two of them.
const VOICE = {
  lid: { thump: [118, 62, 0.11, 0.3], ring: [[418, 0.16, 0.05], [702, 0.11, 0.034], [1190, 0.06, 0.02]], knock: [900, 1.2, 0.035, 0.09], again: 0 },
  grate: { thump: [96, 54, 0.13, 0.26], ring: [[286, 0.2, 0.045], [533, 0.14, 0.04], [1630, 0.05, 0.02]], knock: [420, 3.2, 0.09, 0.2], again: 0.035 },
  cap: { thump: [150, 90, 0.05, 0.09], ring: [[1240, 0.05, 0.02]], knock: [1700, 1.6, 0.02, 0.06], again: 0 },
};
export function coverClunk(ctx, noise, bus, kind, level) {
  const V = VOICE[kind] || VOICE.lid, t = ctx.currentTime + 0.004, L = 0.3 + 0.7 * Math.max(0, Math.min(1, level)), off = 0.94 + 0.12 * Math.random();
  const shaped = (src, at, dur, gain) => {
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain * L), at + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
    src.connect(g).connect(bus);
  };
  const tone = (at, f0, f1, dur, gain) => { const o = ctx.createOscillator(); o.frequency.setValueAtTime(f0 * off, at); o.frequency.exponentialRampToValueAtTime(f1 * off, at + dur); shaped(o, at, dur, gain); o.start(at); o.stop(at + dur + 0.02); };
  const knock = (at, k) => { const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), [freq, q, dur, gain] = V.knock; s.buffer = noise; f.type = 'bandpass'; f.frequency.value = freq * off; f.Q.value = q; s.connect(f); shaped(f, at, dur, gain * k); s.start(at, Math.random()); s.stop(at + dur + 0.02); };
  tone(t, ...V.thump); knock(t, 1);
  for (const [f, dur, gain] of V.ring) tone(t + 0.002, f, f * 0.995, dur, gain);
  if (V.again) knock(t + V.again + 0.02 * Math.random(), 0.45);
}
