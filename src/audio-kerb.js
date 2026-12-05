// The rattle of tyres over a race track's kerb (Martin, 5 Dec 2026: "when driving over track kerbs, make the rattling
// sounds as it does in circuit racing kerbs"). Where the kerbs are: src/race/rattle.js.
// Each rib the tyre rolls over is a bump: at speed / pitch bumps a second they run together from a drumming at
// walking pace into the hard "brrrr" of a car on a kerb at racing speed. Two layers, made once and then only steered:
//  - the thrum: the bumps themselves through the suspension and the body, a train of short pulses low-passed;
//  - the slap: the tread hitting each rib, the noise of the game cut into a burst at every bump.
// The rate wanders a little (the ribs are never quite even, the four tyres never quite in step), so it is not a tone.
// Silent until a wheel first meets a kerb; then two oscillators, one noise source and four filters, all native nodes.
import { RIB, COBBLE, PITCH } from './race/rattle.js';

// per kind: thrum and slap levels at full, the slap's band, how far the rate wanders, the thrum's top
const KIND = {
  [RIB]: { thrum: 0.11, slap: 0.05, band: 1100, q: 0.8, wander: 0.05, top: 520 },
  [COBBLE]: { thrum: 0.05, slap: 0.06, band: 1700, q: 0.6, wander: 0.16, top: 700 },
};
export const KERB_LEVEL = 1;

export function createKerbRattle(ctx, noiseBuf, out) {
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
