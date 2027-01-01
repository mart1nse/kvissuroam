// The game's short chimes, a few oscillators each, made only for it and gone when it ends (nothing loaded). Files of their own so that
// tools/record-chime-test.mjs can play them into a file. `at`: when, in seconds of ctx; `out`: the node they go into (audio.js's master).

// someone joining (E5 B5, rising) or leaving (G5 C5, falling, softer and lower); 'record', C6 E6 G6 C7, is somebody
// else's lap record (your own personal best too until 1 Jan 2027, Martin: "personal best chinme is not needed")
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
// know form the sound whats the record", "maybe somethigb ethereal 7th or 9th chord like"; 1 Jan 2027: "play the lap record chime fright away
// ... make the lap record one. abit longer and elaborate"): three wide ninth chords rolled upwards like glass, F major 9, A minor 9 and C major
// 9, each higher than the last over a soft pad that goes along with them, and from the top of the third a small run of its own that rings
// out in echoes. Some 4 s, the first note at once. (The thumbs up has a ninth chord too, src/audio.js airy: a single swell without a stroke.)
const ROLLS = [
  { at: 0, step: 0.05, len: 0.95, notes: [349.23, 440, 523.25, 659.25, 783.99] },
  { at: 0.5, step: 0.055, len: 1.05, notes: [440, 523.25, 659.25, 783.99, 987.77] },
  { at: 1.02, step: 0.07, len: 2.3, notes: [392, 493.88, 587.33, 659.25, 987.77, 1174.66] },
];
const PADS = [
  { at: 0, rise: 0.25, len: 1.1, notes: [174.61, 261.63, 440] },
  { at: 0.5, rise: 0.25, len: 1.2, notes: [220, 329.63, 493.88] },
  { at: 1, rise: 0.4, len: 3.4, notes: [130.81, 261.63, 392, 493.88, 587.33] },
];
const RUN = [[1.56, 1318.51], [1.7, 1567.98], [1.84, 1975.53], [2.12, 1567.98], [2.3, 2349.32]];   // (s, Hz: E G B, G, D over C major 9)
export function recordChime(ctx, out, at) {
  const sum = ctx.createGain(), lp = ctx.createBiquadFilter();
  lp.type = 'lowpass'; lp.frequency.value = 5200; lp.Q.value = 0.3;
  sum.gain.value = 0.076; sum.connect(lp); lp.connect(out);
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
  for (const r of ROLLS) r.notes.forEach((f, i) => glass(f, at + r.at + i * r.step, 0.72 - i * 0.05, r.len));
  for (const [s, f] of RUN) {
    glass(f, at + s, 0.42, 1.5);
    for (const [dt, k] of [[0.34, 0.4], [0.68, 0.18]]) tone(f, at + s + dt, 0.42 * k, 0.02, 1.3);
  }
  for (const p of PADS) for (const f of p.notes) for (const cents of [-5, 5]) tone(f, at + p.at, 0.24, p.rise, p.len, cents);
}
