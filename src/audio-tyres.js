// The tyre squeal on paving, over the steady hiss of the howl in audio.js.
//
// The squeal (kummivilin; Martin 2026-11-23: "something more longer and consistent, maybe not so much
//    squeaks anymore but actual kummivilin ... pitch and volume depend on wheel spin speed based on gear and
//    ground speed"). One long note for as long as the tyres slip. Its pitch is the speed the tread slides
//    over the road at: the wheel's own speed (engine revs through the gear) less the ground speed. So it
//    climbs as the revs build in a burnout, sits higher in second gear than in first, and sinks as the car
//    gathers speed and the tyres catch up. Louder with more slip, and it only starts once the tyre is well
//    past the creep of a gripping tyre. The lightly loaded tyre breaks away first and sings alone; the other
//    joins a little off pitch when the spin is harder, so the two beat slowly. A slow noise keeps the note
//    from standing dead still. Heavier cars sing lower. A sideways slide squeals too, quieter, by its speed.
// The little squeaks that came before it (#517) were taken out at Martin's ask (2026-11-23: "remove the
// little squeaks as a whole").
//
// No nodes are made while driving: each voice is one oscillator that stays, and the sound is only
// automation laid on it (a few numbers a frame on the page, nothing when the tyres grip).

import { sureModule } from './surefetch.js';
export const SQUEAL_LEVEL = 0.035;
// the modelled squeal's output gain (public/tyre-worklet.js, V in the game), set so it is as loud to the ear as
// the held note (A-weighted, in a 190E burnout and donut: tools/engine-space-demo.mjs --tyres --real)
export const TYRE_REAL_LEVEL = 0.096;
// the squeal of an electric car (Enyaq, bZ4X), as a share of the others' (Martin 2026-11-23: "Reduce the volume
// of kummivilin for EVs"): 6 dB down. With no engine under it the squeal stood out far more on them. The howl
// and the rolling and skid noise stay as they are.
export const EV_SQUEAL_TRIM = 0.5;

// the squeal's pitch in Hz for a tread sliding at s m/s (tools: engine-space-demo.mjs prints it)
export function squealPitch(s, mass = 1400) {
  return 340 * Math.pow(1 + s / 10, 0.7) * Math.max(0.6, Math.min(1.15, Math.pow(1400 / mass, 0.25)));
}

// noise: a looping white noise source that is already running; out: where the car's sounds go.
// voices: 2 for our own car (the two driven tyres), 1 for another player's.
export function createSquealer(ctx, noise, out, { voices = 2 } = {}) {
  // the note with its partials let out up to about 6 kHz, so it is open rather than a dull whistle
  // (Martin 2026-11-23: "bring the filter out"), falling as k^-1.5 (k^-1.05 in #521 was "too much" top:
  // "reduce the boost you added to the highs")
  const n = 11, re = new Float32Array(n), im = new Float32Array(n);
  for (let k = 1; k < n; k++) im[k] = Math.pow(k, -1.5) * (k === 2 ? 1.2 : 1);
  const wave = ctx.createPeriodicWave(re, im);
  const V = [];
  for (let i = 0; i < voices; i++) {
    const osc = ctx.createOscillator(); osc.setPeriodicWave(wave); osc.frequency.value = 500;
    // the note wavers a little all the time, each tyre in its own way
    const jl = ctx.createBiquadFilter(); jl.type = 'lowpass'; jl.frequency.value = 9 + 6 * i; jl.Q.value = 0.5;
    const jg = ctx.createGain(); jg.gain.value = 2200;
    if (osc.detune) noise.connect(jl).connect(jg).connect(osc.detune);
    // and its loudness shivers with a faster noise: rubber on a rough road, not a flute
    const al = ctx.createBiquadFilter(); al.type = 'lowpass'; al.frequency.value = 32 + 9 * i; al.Q.value = 0.5;
    const ag = ctx.createGain(); ag.gain.value = 13;
    const am = ctx.createGain(); am.gain.value = 1;
    noise.connect(al).connect(ag).connect(am.gain);
    // and a slight cut to the lows and lower mids (Martin 2026-11-23): a gentle high-pass under the note
    // and a dip round the bottom of its range, so the body of it thins and the singing top carries it
    const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 320; hp.Q.value = 0.6;
    const dip = ctx.createBiquadFilter(); dip.type = 'peaking'; dip.frequency.value = 480; dip.Q.value = 0.9; dip.gain.value = -4;
    const g = ctx.createGain(); g.gain.value = 0;
    osc.connect(am).connect(hp).connect(dip).connect(g).connect(out); osc.start();
    V.push({ osc, g, on: false });
  }
  let sm = 0, lv = 0, hz = 0;
  // every frame. t: the audio clock; spin 0..1 (how far past gripping, smoothed); slip: the tread's speed over
  // the road in m/s; slide 0..1 (sideways scrub); speed in m/s; all 0 off paving
  function step(t, spin, slip, slide, speed, mass = 1400) {
    const side = Math.max(0, slide - 0.3) / 0.7;
    const a = Math.max(spin, side * 0.55);
    // (a sideways slide: the tread crosses the road at a share of the car's speed)
    const s = Math.max(spin > 0.02 ? slip : 0, side * Math.min(speed, 30) * 0.45);
    sm += (s - sm) * 0.12;
    const level = a < 0.04 ? 0 : SQUEAL_LEVEL * Math.pow(a, 0.7) * (0.7 + 0.3 * Math.min(1, sm / 25));
    lv = level;
    const f = hz = squealPitch(sm, mass);
    for (let i = 0; i < V.length; i++) {
      const v = V[i];
      // the second tyre breaks away later and sits a touch higher
      const l = i === 0 ? level : level * 0.7 * Math.max(0, Math.min(1, (a - 0.3) / 0.3));
      if (l <= 0 && !v.on) continue;
      v.on = l > 0;
      v.osc.frequency.setTargetAtTime(i === 0 ? f : f * 1.043, t, 0.09);
      v.g.gain.setTargetAtTime(l, t, l > 0 ? 0.12 : 0.07);
    }
  }
  return { step, pitch: () => hz, level: () => lv };
}

// ---- the two squeals behind one switch (V in the game, Martin 2026-11-23: to A/B them)
// 'note' is the held note above; 'real' (the default) is the modelled squeal of public/tyre-worklet.js
// (stick-slip of the tread, the tyre's resonances, the tear of rubber). The worklet is loaded once per audio
// context; its node is made when the worklet is in (or the first time the real squeal is wanted), and it
// does no work while the tyres grip.
const loaded = new WeakMap();
export function loadTyreWorklet(ctx, url) {
  if (!ctx.audioWorklet || typeof AudioWorkletNode !== 'function') return Promise.resolve(false);
  if (!loaded.has(ctx)) loaded.set(ctx, sureModule(ctx, url));
  return loaded.get(ctx);
}
// (the same promise for other sounds in the worklet: the kerb rattle, src/audio-kerb.js)
export const tyreWorklet = (ctx) => loaded.get(ctx) || Promise.resolve(false);
let kind = 'real';          // (B is the default since 2026-11-23; A plays until the worklet has loaded)
export function setSquealKind(k) { kind = k === 'real' ? 'real' : 'note'; }
export function squealKind() { return kind; }

export function createSqueal(ctx, noise, dest, { voices = 2 } = {}) {
  // (one gain after both squeals, so a car's own share of them, EV_SQUEAL_TRIM, is one number)
  const out = ctx.createGain(); out.connect(dest);
  let trim = 1;
  const note = createSquealer(ctx, noise, out, { voices });
  let node = null, P = null, ready = false, live = false;
  // (made as soon as the worklet is in, while B is the choice, so the first squeal of a drive costs nothing)
  loaded.get(ctx)?.then((ok) => { ready = ok; if (ok && kind === 'real' && !node) make(); });
  function make() {
    try {
      node = new AudioWorkletNode(ctx, 'tyre-squeal', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1], processorOptions: { tyres: voices } });
      node.connect(out);
      P = { slip: node.parameters.get('slip'), amount: node.parameters.get('amount'), side: node.parameters.get('side'), speed: node.parameters.get('speed'), mass: node.parameters.get('mass') };
      node.parameters.get('level').value = TYRE_REAL_LEVEL;
    } catch { node = null; ready = false; }
  }
  // every frame: the same inputs as createSquealer's step
  function step(t, spin, slip, slide, speed, mass = 1400) {
    const real = kind === 'real' && ready;
    if (real && !node) make();
    const useReal = real && node;
    note.step(t, useReal ? 0 : spin, slip, useReal ? 0 : slide, speed, mass);
    if (!node) return;
    // (the worklet sleeps while its amount and side stay 0: nothing to send then)
    const a = useReal ? spin : 0, s = useReal ? slide : 0;
    if (!live && a <= 0.02 && s <= 0.3) return;
    live = a > 0.02 || s > 0.3;
    P.amount.setTargetAtTime(a, t, 0.02); P.side.setTargetAtTime(s, t, 0.02);
    P.slip.setTargetAtTime(slip, t, 0.02); P.speed.setTargetAtTime(speed, t, 0.02);
    P.mass.value = mass;
  }
  // k: this car's share of the squeal (1, or EV_SQUEAL_TRIM for an electric car)
  function setTrim(k) { if (k === trim) return; trim = k; out.gain.setTargetAtTime(k, ctx.currentTime, 0.05); }
  return { step, note, setTrim };
}

// ---- wheelspin on loose ground: stones in the arches, the tread digging, the spray, the grit shower
// (public/tyre-worklet.js 'gravel-spin'; Martin 2026-11-23). ground: the physics surface class (0 grass,
// 2 gravel, 3 dirt; anything else is silent). The node is made when the worklet is in and does no work
// while nothing spins on loose ground. GRAVEL_LEVEL 0.08 at first was lost under the engine in play (Martin
// 2026-11-23, an M3 in a park); now the M3's gravel burnout is 7-9 dB under the mix A-weighted, the 190E's 1-5.
export const GRAVEL_LEVEL = 0.2;
export function createGravel(ctx, out) {
  let node = null, P = null, live = false;
  function make() {
    try {
      node = new AudioWorkletNode(ctx, 'gravel-spin', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1] });
      node.connect(out);
      P = { amount: node.parameters.get('amount'), slip: node.parameters.get('slip'), speed: node.parameters.get('speed'), ground: node.parameters.get('ground') };
      node.parameters.get('level').value = GRAVEL_LEVEL;
    } catch { node = null; }
  }
  loaded.get(ctx)?.then((ok) => { if (ok && !node) make(); });
  // every frame. spin 0..1 (smoothed, 0 in the air), slip and speed in m/s, ground the surface class
  function step(t, spin, slip, speed, ground) {
    if (!node) return;
    const loose = ground === 0 || ground === 2 || ground === 3;
    const a = loose ? spin : 0, v = loose ? speed : 0;
    const on = a > 0.01 || (ground === 2 && v > 3);
    if (!on && !live) return;
    live = on;
    P.amount.setTargetAtTime(a, t, 0.03); P.slip.setTargetAtTime(slip, t, 0.03); P.speed.setTargetAtTime(v, t, 0.05);
    if (loose) P.ground.value = ground;
  }
  return { step };
}
