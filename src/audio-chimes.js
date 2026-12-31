// The game's short chimes, a few oscillators each, made only for it and gone when it ends (nothing loaded). Files of their own so that
// tools/record-chime-test.mjs can play them into a file. `at`: when, in seconds of ctx; `out`: the node they go into (audio.js's master).

// someone joining (E5 B5, rising) or leaving (G5 C5, falling, softer and lower); 'record', C6 E6 G6 C7, is your own personal best,
// or somebody else's lap record
export function noteChime(ctx, out, at, kind) {
  const record = kind === 'record', join = kind === 'join' || record;
  const notes = record ? [1046.5, 1318.5, 1568, 2093] : join ? [659.25, 987.77] : [783.99, 523.25];
  const level = join ? 0.16 : 0.12;
  notes.forEach((f, i) => {
    const t = at + i * (record ? 0.08 : 0.11);
    const o = ctx.createOscillator(), o2 = ctx.createOscillator(), g = ctx.createGain(), g2 = ctx.createGain();
    o.type = join ? 'sine' : 'triangle'; o.frequency.value = f;
    o2.type = 'sine'; o2.frequency.value = f * 2.005;           // a little shimmer an octave up
    g2.gain.value = join ? 0.25 : 0.12;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(level, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0008, t + (i === notes.length - 1 ? 0.42 : 0.2));
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(out);
    o.start(t); o2.start(t); o.stop(t + 0.45); o2.stop(t + 0.45);
  });
}

// A lap record of your own (Martin 31 Dec 2026: "perhaps use another chime if is a geenral lap record which makes it more special and you
// know form the sound whats the record", then "maybe somethigb ethereal 7th or 9th chord like"): where the personal best is one quick run
// of single notes, this is two wide ninth chords rolled upwards like glass, F major 9 opening into C major 9, over a soft pad that swells
// under the second, its last notes coming back twice as an echo. Some 3 s, hardly louder than the other. (The thumbs up has a ninth
// chord too, src/audio.js airy: that one is a single swell without a stroke.)
const F9 = [349.23, 440, 523.25, 659.25, 783.99], C9 = [392, 493.88, 587.33, 659.25, 987.77, 1174.66, 1567.98];
const PAD = [261.63, 392, 493.88, 587.33];
export function recordChime(ctx, out, at) {
  const sum = ctx.createGain(), lp = ctx.createBiquadFilter();
  lp.type = 'lowpass'; lp.frequency.value = 5200; lp.Q.value = 0.3;
  sum.gain.value = 0.068; sum.connect(lp); lp.connect(out);
  const tone = (f, t, level, rise, len, cents = 0) => {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'sine'; o.frequency.value = f; o.detune.value = cents;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(level, t + rise);
    g.gain.exponentialRampToValueAtTime(0.0008, t + len);
    o.connect(g); g.connect(sum);
    o.start(t); o.stop(t + len + 0.02);
  };
  // (a glass struck softly: the note and, a moment only, its octave)
  const glass = (f, t, level, len) => { tone(f, t, level, 0.01, len); tone(f * 2, t, level * 0.3, 0.006, len * 0.4); };
  F9.forEach((f, i) => glass(f, at + i * 0.055, 0.7, 0.75));
  C9.forEach((f, i) => {
    const t = at + 0.48 + i * 0.075, level = 0.75 - i * 0.05;
    glass(f, t, level, 1.9);
    if (i > 3) for (const [dt, k] of [[0.3, 0.35], [0.6, 0.14]]) tone(f, t + dt, level * k, 0.02, 1.1);
  });
  for (const f of PAD) for (const cents of [-5, 5]) tone(f, at + 0.4, 0.26, 0.45, 2.7, cents);
}
