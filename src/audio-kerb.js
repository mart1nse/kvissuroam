// The rattle of tyres over a race track's kerb (Martin, 5 Dec 2026: "when driving over track kerbs, make the rattling
// sounds as it does in circuit racing kerbs"). Where the kerbs are: src/race/rattle.js.
// Each rib the tyre rolls over is a bump: at speed / pitch bumps a second they run together from a drumming at
// walking pace into the hard "brrrr" of a car on a kerb at racing speed. Two layers, made once and then only steered:
//  - the thrum: the bumps themselves through the suspension and the body, a train of short pulses low-passed;
//  - the slap: the tread hitting each rib, the noise of the game cut into a burst at every bump.
// The rate wanders a little (the ribs are never quite even, the four tyres never quite in step), so it is not a tone.
// Silent until a wheel first meets a kerb; then two oscillators, one noise source and four filters, all native nodes.
// That is now only the fallback where the audio worklet is missing (Martin, 5 Dec 2026: "make the kerb rattle more
// varied and make it a lot louder"): the rattle itself is 'kerb-rattle' in public/tyre-worklet.js (KerbCore), every
// wheel with its own clock and every bump its own (how hard, the body's ring, the band of the tread's slap, now and
// then a hard one with a clatter), about 10 dB louder than the first version.
import { RIB, RIB_SOFT, COBBLE, PITCH } from './race/rattle.js';
import { tyreWorklet } from './audio-tyres.js';

// per kind: thrum and slap levels at full, the slap's band, how far the rate wanders, the thrum's top
const KIND = {
  [RIB]: { thrum: 0.6, slap: 0.4, band: 1100, q: 0.8, wander: 0.05, top: 520 },
  [RIB_SOFT]: { thrum: 0.3, slap: 0.2, band: 1100, q: 0.8, wander: 0.05, top: 520 },
  [COBBLE]: { thrum: 0.15, slap: 0.18, band: 1700, q: 0.6, wander: 0.16, top: 700 },
};
export const KERB_LEVEL = 1;
// the worklet's output gain: with one side's wheels on a kerb at speed well over the engine's own level in the car's bus
// (0.11 while it rattled, 0.135 as the solid vibration of 6 Dec. Martin, 29 Dec 2026: "circuit kerb sound is not very loud, make it louder")
export const KERB_REAL_LEVEL = 0.27;
// how much more of the tread's slap (450-950 Hz) than the street of setts has: the drone under it lies at 90 to 180 Hz, which a laptop's or a
// phone's speakers hardly play
const KERB_SLAP = 6;
const LOUD = { [RIB_SOFT]: 0.5 };        // (a kind's share of that level, 1 where it says none)
const ROUGH = { [RIB]: 0, [COBBLE]: 1 };
const bits = (m) => (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1) + ((m >> 3) & 1);

// the worklet's rattle while it is in, the native one until then (or where there is none)
export function createKerbRattle(ctx, noiseBuf, out) {
  let real = null, plain = null, ready = false;
  tyreWorklet(ctx).then((ok) => {
    if (!ok) return;
    try {
      const node = new AudioWorkletNode(ctx, 'kerb-rattle', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1] });
      node.connect(out);
      node.parameters.get('level').value = KERB_REAL_LEVEL;
      const slap = node.parameters.get('slap'); if (slap) slap.value = KERB_SLAP;   // (an older worklet out of the browser's store has none)
      real = { mask: node.parameters.get('mask'), speed: node.parameters.get('speed'), pitch: node.parameters.get('pitch'), rough: node.parameters.get('rough'), level: node.parameters.get('level') };
      ready = true;
    } catch { real = null; }
  });
  const state = { wheels: 0, hz: 0, level: 0, kind: 0, real: false };
  let live = false;
  return {
    state,
    // mask: which wheels are on a kerb (bit 0 front left, 1 front right, 2 rear left, 3 rear right), v m/s, k the kind
    step(t, mask, v, k) {
      const n = bits(mask);
      if (ready) {
        if (plain) plain.step(t, 0, v, k);
        const on = n > 0 && v > 1.5;
        state.wheels = n; state.real = true; state.kind = k || state.kind;
        state.level = on ? KERB_REAL_LEVEL * (LOUD[state.kind] || 1) * Math.min(1, (v - 1.5) / 6) : 0; state.hz = on ? v / PITCH[state.kind || RIB] : 0;
        if (!on && !live) return;
        live = on;
        real.mask.value = on ? mask : 0;
        real.speed.setTargetAtTime(v, t, 0.02);
        if (k) { real.pitch.value = PITCH[k]; real.rough.value = ROUGH[k] || 0; real.level.value = KERB_REAL_LEVEL * (LOUD[k] || 1); }
        return;
      }
      if (!plain) { if (!n) return; plain = createPlainRattle(ctx, noiseBuf, out); }
      plain.step(t, n, v, k);
      Object.assign(state, plain.state, { real: false });
    },
  };
}

// The drumming of tyres over a street of setts (Martin, 26 Dec 2026: "older streets shake and sound rougher than new ones"): the kerb's own
// worklet, a bump a stone and all four wheels on it, far quieter, by how rough the street is (`car.setts`, src/world/settfeel.js). Nothing
// where there is no worklet, and no node before the first street of stone.
const SETT = 0.21, SETT_LEVEL = 0.034;      // (m from one row to the next; an old street at speed: some 12 dB under a kerb)
export function createSettRumble(ctx, out) {
  let P = null, live = false;
  tyreWorklet(ctx).then((ok) => {
    if (!ok) return;
    try {
      const node = new AudioWorkletNode(ctx, 'kerb-rattle', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1] }), of = (n) => node.parameters.get(n);
      node.connect(out);
      of('pitch').value = SETT; of('rough').value = 1.4; of('level').value = 0;
      P = { mask: of('mask'), speed: of('speed'), level: of('level') };
    } catch { P = null; }
  });
  // (v: m/s; past 18 the bumps would run together into a tone, and the wind is louder than they are)
  return (t, rough, v) => {
    if (!P) return;
    const on = rough > 0.02 && v > 1.5;
    if (!on && !live) return;
    P.mask.value = on ? 15 : 0;
    if (on) { P.speed.setTargetAtTime(v < 18 ? v : 18, t, 0.05); P.level.setTargetAtTime(SETT_LEVEL * rough * Math.sqrt(rough), t, 0.12); }
    live = on;
  };
}

function createPlainRattle(ctx, noiseBuf, out) {
  // a train of narrow bumps: harmonics falling off, every one in phase, so each period is one sharp rise and fall
  const H = 14, re = new Float32Array(H + 1), im = new Float32Array(H + 1);
  for (let k = 1; k <= H; k++) re[k] = Math.exp(-k * 0.16);
  const wave = ctx.createPeriodicWave(re, im);
  // (its lowest point once normalised to a peak of 1, for the slap's gate to sit just above zero between bumps)
  let lo = 0, hi = 0;
  for (let s = 0; s < 256; s++) { let y = 0; for (let k = 1; k <= H; k++) y += re[k] * Math.cos((2 * Math.PI * k * s) / 256); lo = Math.min(lo, y); hi = Math.max(hi, y); }
  const floor = -lo / hi;          // the normalised wave runs from -floor to 1

  const bumps = ctx.createOscillator(); bumps.setPeriodicWave(wave); bumps.frequency.value = 40;
  const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 500; lp.Q.value = 0.8;
  const hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 28; hp.Q.value = 0.7;
  const thrum = ctx.createGain(); thrum.gain.value = 0;
  bumps.connect(lp).connect(hp).connect(thrum).connect(out);

  const src = ctx.createBufferSource(); src.buffer = noiseBuf; src.loop = true;
  const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 1100; bp.Q.value = 0.8;
  const gate = ctx.createGain(); gate.gain.value = floor * 0.9;          // + the bumps' wave: about 0 between bumps, 1 on one
  const depth = ctx.createGain(); depth.gain.value = 0.9;
  bumps.connect(depth).connect(gate.gain);
  const slap = ctx.createGain(); slap.gain.value = 0;
  src.connect(bp).connect(gate).connect(slap).connect(out);
  bumps.start(); src.start(0, Math.random());

  let wob = 0, kind = RIB, quiet = true;
  const state = { wheels: 0, hz: 0, level: 0, kind: 0 };
  return {
    state,
    // wheels: how many of the four are on a kerb (0..4), v: the car's speed in m/s, k: the kind under them
    step(t, wheels, v, k) {
      const on = wheels > 0 && v > 1.5;
      if (!on) {
        if (!quiet) { thrum.gain.setTargetAtTime(0, t, 0.03); slap.gain.setTargetAtTime(0, t, 0.025); quiet = true; }
        state.wheels = wheels; state.level = 0;
        return;
      }
      if (k && k !== kind) kind = k;
      const K = KIND[kind] || KIND[RIB];
      wob += (Math.random() * 2 - 1) * 0.6 - wob * 0.25;                 // (a random walk pulled back to the middle)
      const f = Math.min(260, Math.max(3, (v / PITCH[kind]) * (1 + K.wander * wob)));
      bumps.frequency.setTargetAtTime(f, t, 0.015);
      lp.frequency.setTargetAtTime(Math.min(K.top, 120 + f * 4), t, 0.05);
      bp.frequency.setTargetAtTime(K.band * (0.9 + Math.min(0.4, v / 120)), t, 0.05);
      bp.Q.value = K.q;
      // one side's two wheels on it is the full sound; at a crawl it fades in, at speed the slap grows
      const L = Math.min(1, wheels / 2) * Math.min(1, (v - 1.5) / 8) * KERB_LEVEL;
      thrum.gain.setTargetAtTime(K.thrum * L, t, quiet ? 0.01 : 0.03);
      slap.gain.setTargetAtTime(K.slap * L * (0.6 + Math.min(0.6, v / 50)), t, quiet ? 0.01 : 0.03);
      quiet = false;
      state.wheels = wheels; state.hz = f; state.level = L; state.kind = kind;
    },
  };
}
