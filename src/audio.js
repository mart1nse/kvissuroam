// Synthesised engine / wind sound. Starts on the first user gesture.
// Everything the car itself makes (engine, turbo, tyres, knocks) goes into one bus that runs through the
// space around it (src/audio-space.js: echoes off the buildings nearby, an outdoor reverb, compression);
// the wind is at the ears and stays out of it. The electric cars stay out of it too (Martin 2026-11-19: they
// do not need it): their motor whine and tyres sound as they did before it.
// Combustion engines run through the engine synthesiser worklet (public/engine-worklet.js, tuned per car
// in src/engine-sounds.js); the old two-oscillator buzz stays as the fallback where worklets are missing.
import { sureModule } from './surefetch.js';
import { ENGINE_SOUNDS } from './engine-sounds.js';
import { createSpace, chaseBack, revRoom } from './audio-space.js';
import { rearShift } from './cars/viewdist.js';
import { blowOff, shiftBlowOff } from './audio-turbo.js';
import { createShiftSound, remoteShift, clunk, chirp } from './audio-shift.js';
import { createFan, FAN_UP } from './audio-fan.js';
import { createMotor, motorKind, motorRegen, plainWhine, plainWhineHz, hasFifth, fifthShare, FIFTH } from './audio-motor.js';
import { createSqueal, createGravel, loadTyreWorklet, setSquealKind, squealKind, EV_SQUEAL_TRIM } from './audio-tyres.js';
import { outside } from './hitches.js';
import { jobs } from './jobs.js';
import { createKerbRattle, createSettRumble } from './audio-kerb.js';
import { coverClunk } from './audio-cover.js';
import { createHorn } from './audio-horn.js';
import { rattleAt } from './race/rattle.js';

const ENGINE_LEVEL = 0.4;
// Other players' cars: the nearest few get a voice each (engine, motor whine, turbo, tyres), placed by
// distance and direction from the camera.
const VOICES = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches ? 2 : 3;
// setLite(true), from the graphics auto mode on a machine that can't keep up: no echoes or reverb
// (the plain engine sound) and only the nearest other car is heard
let lite = false;
let ownOn = false;            // (for tests: our own car's engine heard last frame)
const HEAR = 240;          // metres: further off than this a car is silent
// A drag race's action replay (Martin 2 Dec 2026: "blend a bit both cars sounds into the stream as otherwise they seem
// very silent and far"): its two cars (r.mix, src/net/multiplayer.js) are heard however far the camera is, as if no
// further off than MIX_D metres, with no delay (the sound with the picture, also on the 380 m telephoto) and only a
// little to the side, as a broadcast's mix would have them
const MIX_D = 13, MIX_PAN = 0.35;
const REF = 7;             // metres: at this distance another car is as loud as our own
const SOUND = 343;         // m/s: the sound arrives late by distance / SOUND, which is also what bends its pitch
// wheelspin howl: its gain at full spin (tools/engine-space-demo.mjs --tyres renders it in a burnout and donuts)
export const SPIN_LEVEL = 0.55;
// how hard the tyres spin, 0..1: only the spin beyond the creep of a gripping tyre counts (the callers
// leave out loose ground, the air and a dead engine)
export function spinAmount(c) {
  const over = (c.slipV || 0) - 0.2 * Math.max(Math.abs(c.vx), 3) - 1.5;
  return Math.max(0, Math.min(1, over / 9));
}

export function createAudio() {
  let ctx = null, master, engGain, osc1, osc2, filt, windGain, windFilt, windLp, whine, whineGain, fifth, fifthGain, skidGain, skidFilt, spinGain, spinFilt;
  let jetGain, jetLow, jetS = 0, jetR = 0, wasFlight = false;   // a Rocket's nozzles (src/cars/thrust.js)
  let fan = null;   // a fan car's suction fans (spec.fanDown, src/audio-fan.js): made when such a car is first driven
  let motor = null, motorWant = null;   // the Rocket's motors (src/audio-motor.js): made when it is first driven
  let bangs = 0;   // the anti-lag bangs our engine has told of so far (engine-worklet.js)
  let skid = 0, spinS = 0, lastLanded = 0, lastKerb = 0, noiseBuf = null, lastBoost = 0, lastPsh = 0, boostSince = -1, airArmed = false, wasShift = false;
  let muted = false, fifthOn = false, ev = false, turbo = false, background = false;
  let notify = true;   // the chimes (someone joins or leaves, a lap record, a race call): OPTIONS > SOUND > NOTIFICATIONS
  let bus = null, space = null, ears = 0, rush = null;
  let synth = null, synthGain = null, synthCfg = null, carId = null, punch = null, growl = 0, room = 0, roomGear = 0, roomDown = 0;
  let noiseSrc = null, workletReady = false, squeal = null, gravel = null, looseS = 0;
  const voices = [];
  const shiftSound = createShiftSound(), horns = createHorn();

  function start() {
    if (ctx) { if (!background) ctx.resume?.(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = muted || background ? 0 : 0.5;   // (held quiet from the start: a page come from another town's garage, main.js arriveReveal)
    if (background) ctx.suspend?.().catch(() => {});
    master.connect(ctx.destination);
    space = createSpace(ctx, master, {}, (steps) => jobs.add(function* () { yield* steps; }, 'drone view echo'));
    applySpace();
    bus = space.input;

    filt = ctx.createBiquadFilter(); filt.type = 'lowpass'; filt.frequency.value = 500; filt.Q.value = 1.2;
    engGain = ctx.createGain(); engGain.gain.value = 0;
    osc1 = ctx.createOscillator(); osc1.type = 'sawtooth';
    osc2 = ctx.createOscillator(); osc2.type = 'square';
    const g2 = ctx.createGain(); g2.gain.value = 0.45;
    osc1.connect(filt); osc2.connect(g2).connect(filt); filt.connect(engGain).connect(bus);
    osc1.start(); osc2.start();
    loadSynth();

    whine = ctx.createOscillator(); whine.type = 'sine';
    whineGain = ctx.createGain(); whineGain.gain.value = 0;
    whine.connect(whineGain).connect(bus); whine.start();
    // (the second whine of a car with two motors, src/audio-motor.js fifthShare)
    fifth = ctx.createOscillator(); fifth.type = 'sine';
    fifthGain = ctx.createGain(); fifthGain.gain.value = 0;
    fifth.connect(fifthGain).connect(bus); fifth.start();

    const len = ctx.sampleRate * 2;
    const buf = noiseBuf = ctx.createBuffer(1, len, ctx.sampleRate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    const noise = ctx.createBufferSource(); noise.buffer = buf; noise.loop = true;
    windFilt = ctx.createBiquadFilter(); windFilt.type = 'bandpass'; windFilt.frequency.value = 600; windFilt.Q.value = 0.5;
    // (a low-pass takes the sharp top off the noise: a rush of air, not a hiss)
    windLp = ctx.createBiquadFilter(); windLp.type = 'lowpass'; windLp.frequency.value = 1800; windLp.Q.value = -3;
    windGain = ctx.createGain(); windGain.gain.value = 0;
    noise.connect(windFilt).connect(windLp).connect(windGain).connect(master);
    // tyre scrub: the same noise through a narrow band, kept very quiet
    skidFilt = ctx.createBiquadFilter(); skidFilt.type = 'bandpass'; skidFilt.frequency.value = 1300; skidFilt.Q.value = 5;
    skidGain = ctx.createGain(); skidGain.gain.value = 0;
    noise.connect(skidFilt).connect(skidGain).connect(bus);
    // wheelspin: the thin howl of a tyre spinning on paving, kept well under the engine
    spinFilt = ctx.createBiquadFilter(); spinFilt.type = 'bandpass'; spinFilt.frequency.value = 800; spinFilt.Q.value = 6;
    spinGain = ctx.createGain(); spinGain.gain.value = 0;
    noise.connect(spinFilt).connect(spinGain).connect(bus);
    // a Rocket's nozzles: the hiss of cold gas, and under it the rush of the four big ones at the tail
    const jetF = ctx.createBiquadFilter(); jetF.type = 'bandpass'; jetF.frequency.value = 3200; jetF.Q.value = 0.35;
    jetGain = ctx.createGain(); jetGain.gain.value = 0;
    noise.connect(jetF).connect(jetGain).connect(bus);
    // (the rush is what BOOST sounds like for as long as it is held: a wide roar from 150 Hz up to the hiss, loud
    // enough to stay over the wind and the motors' whine at any speed, measured at the loudspeaker, and never
    // quite steady, as a jet of gas tearing at still air is not)
    const jetL = ctx.createBiquadFilter(); jetL.type = 'bandpass'; jetL.frequency.value = 420; jetL.Q.value = 0.35;
    const jetM = ctx.createBiquadFilter(); jetM.type = 'bandpass'; jetM.frequency.value = 1300; jetM.Q.value = 0.5;
    const jetMg = ctx.createGain(); jetMg.gain.value = 0.55;
    jetLow = ctx.createGain(); jetLow.gain.value = 0;
    const jetFl = ctx.createGain(); jetFl.gain.value = 1;
    for (const [hz, depth] of [[6.3, 0.1], [10.9, 0.07], [17.2, 0.05]]) {
      const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = hz; g.gain.value = depth;
      o.connect(g).connect(jetFl.gain); o.start();
    }
    noise.connect(jetL).connect(jetLow); noise.connect(jetM).connect(jetMg).connect(jetLow);
    jetLow.connect(jetFl).connect(bus);
    // and over it the tyres sing: one long squeal that follows the wheel spin (src/audio-tyres.js; V switches
    // between the held note and the modelled squeal of public/tyre-worklet.js)
    loadTyreWorklet(ctx, `${import.meta.env.BASE_URL}tyre-worklet.js`);
    squeal = createSqueal(ctx, noise, bus);
    // and on loose ground, stones in the arches and the tread digging in (src/audio-tyres.js createGravel)
    gravel = createGravel(ctx, bus);
    noise.start();
    noiseSrc = noise;
  }

  function loadSynth() {
    if (!ctx.audioWorklet || typeof AudioWorkletNode !== 'function') return;
    sureModule(ctx, `${import.meta.env.BASE_URL}engine-worklet.js`).then((ok) => {      // (until it is in, and where it never comes: the plain sound of the first builds)
      if (!ok) return;
      workletReady = true;
      synth = new AudioWorkletNode(ctx, 'engine-sound', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1] });
      // (our own engine tells of its anti-lag bangs, cfg.antilag: each big one is seen as a flame, smoke.js)
      synth.port.onmessage = (ev) => { const t0 = performance.now(); bangs = ev.data.bangs ?? bangs; outside.note('sound', t0); };
      synth.port.postMessage({ tell: true });
      synthGain = ctx.createGain(); synthGain.gain.value = ENGINE_LEVEL;
      synth.connect(synthGain).connect(bus);
      // (a gear change's blip and bark also go round the compressor, so they hit: src/audio-shift.js)
      punch = ctx.createGain(); punch.gain.value = 0;
      synthGain.connect(punch).connect(space.burst);
      sendConfig();
    }).catch(() => { synth = null; });
  }
  function sendConfig() {
    synthCfg = ENGINE_SOUNDS[carId] || null;
    if (synth && synthCfg) synth.port.postMessage({ config: synthCfg });
  }

  // dull thud of the suspension taking a landing; strength is the sink rate in m/s
  function thump(strength) {
    const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(95, t);
    o.frequency.exponentialRampToValueAtTime(38, t + 0.16);
    g.gain.setValueAtTime(Math.min(0.9, 0.12 * strength), t);
    g.gain.exponentialRampToValueAtTime(0.001, t + 0.22);
    o.connect(g).connect(bus);
    o.start(t); o.stop(t + 0.25);
  }

  // a wheel rolling up a kerb: a short thud through the suspension and the slap of the tyre on stone
  function knock(strength) {
    const t = ctx.currentTime;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(130, t);
    o.frequency.exponentialRampToValueAtTime(52, t + 0.09);
    g.gain.setValueAtTime(Math.min(0.18, 0.13 * strength), t);
    g.gain.exponentialRampToValueAtTime(0.001, t + 0.14);
    o.connect(g).connect(bus);
    o.start(t); o.stop(t + 0.16);
    if (!noiseBuf) return;
    const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
    src.buffer = noiseBuf; f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = 1.2;
    gn.gain.setValueAtTime(Math.min(0.06, 0.045 * strength), t);
    gn.gain.exponentialRampToValueAtTime(0.001, t + 0.06);
    src.connect(f).connect(gn).connect(bus);
    src.start(t, Math.random()); src.stop(t + 0.08);
  }

  // a car into a river, a lake or a pond (Martin, 17 Dec 2026: "fallin into a river or lake or pond, should result in
  // splash"): the deep slap of the body on the water, the rush of the sheets thrown up, and the patter of the drops
  // coming back down over the next second. Kept quiet, under the engine. level 0..1.5 from how hard it went in.
  function plunge(level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t = ctx.currentTime + 0.005, L = Math.max(0.25, Math.min(1.5, level));
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'sine';
    o.frequency.setValueAtTime(110, t);
    o.frequency.exponentialRampToValueAtTime(42, t + 0.22);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.22 * L, t + 0.01);
    g.gain.exponentialRampToValueAtTime(0.001, t + 0.3);
    o.connect(g).connect(bus);
    o.start(t); o.stop(t + 0.32);
    const wash = (at, dur, type, f0, f1, q, gain) => {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
      src.buffer = noiseBuf; f.type = type; f.Q.value = q;
      f.frequency.setValueAtTime(f0, at); f.frequency.exponentialRampToValueAtTime(f1, at + dur);
      gn.gain.setValueAtTime(0.0001, at);
      gn.gain.exponentialRampToValueAtTime(gain, at + 0.015);
      gn.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(f).connect(gn).connect(bus);
      src.start(at, Math.random()); src.stop(at + dur + 0.02);
    };
    wash(t, 0.55, 'lowpass', 2400, 500, 0.7, 0.3 * L);        // (the sheets of water thrown up)
    wash(t + 0.02, 0.9, 'bandpass', 1300, 700, 0.9, 0.12 * L);  // (the churn round the body)
    // (the drops falling back: short ticks of water on water, thinning out)
    const n = Math.round(8 + 10 * Math.min(1, L));
    for (let k = 0; k < n; k++) {
      const at = t + 0.25 + Math.random() ** 1.4 * 1.1, src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
      src.buffer = noiseBuf; f.type = 'bandpass'; f.frequency.value = 900 + Math.random() * 2200; f.Q.value = 6;
      gn.gain.setValueAtTime(0.0001, at);
      gn.gain.exponentialRampToValueAtTime(0.05 * L * (0.4 + Math.random()), at + 0.004);
      gn.gain.exponentialRampToValueAtTime(0.0001, at + 0.05 + Math.random() * 0.05);
      src.connect(f).connect(gn).connect(bus);
      src.start(at, Math.random()); src.stop(at + 0.12);
    }
  }

  // a car into a bus shelter: the clang of the bent frame, and with `panes` broken the burst of glass and
  // the tinkle of the pieces landing (level 0..1.5 from how hard the hit was)
  function smash(panes, level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t = ctx.currentTime + 0.005, L = Math.max(0.2, Math.min(1.5, level));
    {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'triangle';
      o.frequency.setValueAtTime(170, t);
      o.frequency.exponentialRampToValueAtTime(70, t + 0.25);
      g.gain.setValueAtTime(0.28 * L, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.3);
      o.connect(g).connect(bus);
      o.start(t); o.stop(t + 0.32);
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
      src.buffer = noiseBuf; f.type = 'bandpass'; f.frequency.value = 520; f.Q.value = 5;
      gn.gain.setValueAtTime(0.5 * L, t);
      gn.gain.exponentialRampToValueAtTime(0.001, t + 0.45);
      src.connect(f).connect(gn).connect(bus);
      src.start(t, Math.random()); src.stop(t + 0.5);
    }
    if (!panes) return;
    const G = Math.min(1, 0.6 + 0.2 * panes) * L;
    {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
      src.buffer = noiseBuf; f.type = 'highpass'; f.frequency.value = 2600;
      gn.gain.setValueAtTime(0.0001, t);
      gn.gain.exponentialRampToValueAtTime(0.45 * G, t + 0.008);
      gn.gain.exponentialRampToValueAtTime(0.001, t + 0.35);
      src.connect(f).connect(gn).connect(bus);
      src.start(t, Math.random()); src.stop(t + 0.4);
    }
    const n = 10 + 8 * panes;
    for (let k = 0; k < n; k++) {
      const at = t + 0.03 + Math.random() ** 1.6 * 0.9, o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'sine';
      o.frequency.value = 2800 + Math.random() * 4200;
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(0.05 * G * (0.4 + Math.random()), at + 0.003);
      g.gain.exponentialRampToValueAtTime(0.0001, at + 0.05 + Math.random() * 0.07);
      o.connect(g).connect(bus);
      o.start(at); o.stop(at + 0.14);
    }
  }

  // the Focus WRC's bonnet (src/cars/bonnet.js): 'pop' it slams up against the windscreen, a hollow clang of thin
  // panel on glass; 'tear' it rips off its hinges, a metallic shriek and a rattle; 'land' it comes down on the road
  // behind, a clatter. level 0..1.3.
  function panel(kind, level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t = ctx.currentTime + 0.005, L = Math.max(0.15, Math.min(1.3, level));
    const burst = (at, dur, type, freq, q, gain) => {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; f.type = type; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.002);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(f).connect(g).connect(bus);
      src.start(at, Math.random()); src.stop(at + dur + 0.02);
    };
    const ring = (at, f0, f1, dur, gain, type = 'triangle') => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type;
      o.frequency.setValueAtTime(f0, at);
      o.frequency.exponentialRampToValueAtTime(f1, at + dur);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.003);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      o.connect(g).connect(bus);
      o.start(at); o.stop(at + dur + 0.02);
    };
    if (kind === 'pop') {
      burst(t, 0.12, 'lowpass', 500, 0.8, 0.35 * L);                                   // the thud on the glass
      ring(t, 180, 120, 0.35, 0.12 * L); ring(t, 433, 380, 0.25, 0.05 * L, 'sine'); ring(t, 911, 860, 0.18, 0.03 * L, 'sine');   // the panel ringing
      burst(t + 0.18, 0.06, 'bandpass', 700, 2, 0.08 * L);                              // and its bounce
    } else if (kind === 'tear') {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; f.type = 'bandpass'; f.Q.value = 6;
      f.frequency.setValueAtTime(3200, t); f.frequency.exponentialRampToValueAtTime(1200, t + 0.22);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.25 * L, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.25);
      src.connect(f).connect(g).connect(bus); src.start(t, Math.random()); src.stop(t + 0.3);
      ring(t + 0.02, 240, 140, 0.4, 0.1 * L);
      for (let k = 0; k < 4; k++) burst(t + 0.05 + Math.random() * 0.25, 0.03, 'bandpass', 1500 + Math.random() * 2000, 3, 0.05 * L);
    } else {
      for (let k = 0; k < 3; k++) { const at = t + k * (0.09 + Math.random() * 0.08); burst(at, 0.07, 'bandpass', 900 + Math.random() * 500, 1.5, (0.14 - k * 0.04) * L); ring(at, 300 + Math.random() * 80, 200, 0.12, (0.05 - k * 0.012) * L); }
    }
  }

  // the Pirita lap's tyre walls and the bridge's bollards (src/world/tln/tyredraw.js, bollards.js; Martin 1 Dec 2026):
  // 'thump' a car into the stacks, the dull boom of rubber and the squeak of it rubbing; 'bounce' a loose tyre hitting the
  // road, a hollow bonk; 'post' a bollard snapping off, a hard metal clank and the crack of its foot; 'clank' a bollard
  // landing. level 0..1.4 from how hard.
  function rubber(kind, level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t = ctx.currentTime + 0.005, L = Math.max(0.15, Math.min(1.4, level));
    const burst = (at, dur, type, freq, q, gain) => {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; f.type = type; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(f).connect(g).connect(bus);
      src.start(at, Math.random()); src.stop(at + dur + 0.02);
    };
    const tone = (at, type, f0, f1, dur, gain) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type;
      o.frequency.setValueAtTime(f0, at);
      o.frequency.exponentialRampToValueAtTime(f1, at + dur);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.005);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      o.connect(g).connect(bus);
      o.start(at); o.stop(at + dur + 0.02);
    };
    if (kind === 'thump') {
      tone(t, 'sine', 95 + Math.random() * 20, 48, 0.32, 0.5 * L);                       // the boom
      burst(t, 0.22, 'lowpass', 380, 0.8, 0.35 * L);                                     // the stacks' weight
      tone(t + 0.02, 'triangle', 150, 92, 0.14, 0.12 * L);                               // a hollow tyre
      if (L > 0.5) burst(t + 0.04, 0.16, 'bandpass', 1400 + Math.random() * 400, 4, 0.05 * L);   // rubber on paint
    } else if (kind === 'bounce') {
      tone(t, 'triangle', 170 + Math.random() * 50, 105, 0.12, 0.16 * L);
      burst(t, 0.06, 'lowpass', 600, 1, 0.1 * L);
    } else if (kind === 'pebble') {                                                      // a stone flicked up under the floor: a dry tick
      burst(t, 0.022, 'bandpass', 2300 + Math.random() * 2600, 2.2, 0.05 * L);
      if (Math.random() < 0.6) tone(t, 'triangle', 700 + Math.random() * 500, 520, 0.03, 0.02 * L);
    } else if (kind === 'post') {
      tone(t, 'square', 520 + Math.random() * 60, 380, 0.09, 0.05 * L);                  // the steel
      tone(t, 'triangle', 1380 + Math.random() * 150, 1250, 0.16, 0.05 * L);
      burst(t, 0.05, 'bandpass', 2600, 1.5, 0.16 * L);                                   // the foot giving
      tone(t, 'sine', 120, 70, 0.12, 0.2 * L);                                           // the knock through the car
    } else {
      tone(t, 'triangle', 900 + Math.random() * 200, 700, 0.1, 0.05 * L);
      burst(t, 0.04, 'bandpass', 1800, 2, 0.06 * L);
    }
  }

  // a wooden picket fence knocked down (src/world/breakfence.js; Martin 2026-11-22: a slight breaking sound):
  // 'snap' the dry crack of the panel tearing off its posts, a few splinters and the hollow knock of the
  // boards; 'land' the soft clack of a panel hitting the pavement. level 0..1.3 from the speed.
  function wood(kind, level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t = ctx.currentTime + 0.005, L = Math.max(0.15, Math.min(1.3, level));
    const burst = (at, dur, type, freq, q, gain) => {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; f.type = type; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.002);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      src.connect(f).connect(g).connect(bus);
      src.start(at, Math.random()); src.stop(at + dur + 0.02);
    };
    const knockAt = (at, f0, f1, dur, gain) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'triangle';
      o.frequency.setValueAtTime(f0, at);
      o.frequency.exponentialRampToValueAtTime(f1, at + dur);
      g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(gain, at + 0.003);
      g.gain.exponentialRampToValueAtTime(0.0001, at + dur);
      o.connect(g).connect(bus);
      o.start(at); o.stop(at + dur + 0.02);
    };
    if (kind === 'snap') {
      burst(t, 0.07, 'bandpass', 2100 + Math.random() * 500, 1.3, 0.2 * L);          // the crack
      knockAt(t, 260 + Math.random() * 60, 150, 0.09, 0.09 * L);                      // the boards
      const n = 3 + Math.round(2 * L);
      for (let k = 0; k < n; k++) burst(t + 0.015 + Math.random() ** 1.5 * 0.16, 0.012 + Math.random() * 0.012, 'bandpass', 2800 + Math.random() * 2600, 3, (0.04 + Math.random() * 0.05) * L);
    } else {
      burst(t, 0.04, 'bandpass', 900 + Math.random() * 300, 2, 0.06 * L);
      knockAt(t, 330 + Math.random() * 80, 210, 0.06, 0.04 * L);
    }
  }

  // how hard a Rocket's nozzles blow, as two levels: all of them (1 = the four big ones wide open, or the four
  // under the floor) and the big four alone
  const jetOut = [0, 0];
  const JET_RUSH = 0.5, JET_HISS = 0.03;   // the big four wide open: their roar, and what they add to the hiss
  function jetLevels(noz) {
    let rear = 0, rest = 0;
    if (noz) for (let i = 0; i < noz.length; i++) { if (i < 4) rear += noz[i]; else rest += noz[i]; }
    jetOut[0] = Math.min(1.3, rear / 4 + rest / 4); jetOut[1] = rear / 4;
    return jetOut;
  }
  // Suction fans under the floor (spec.fanDown): they turn all the time, so the car is never silent (src/audio-fan.js:
  // the whir, the hiss, their moods and the peaks when the suction is lost)
  let fanVy = 0;
  function fanSound(car, dead, v, flying, jolt) {
    const want = dead || !car.spec.fanDown || car.fanOff ? 0 : 0.5 + 0.5 * Math.max(car.throttle, Math.min(1, v / 14));
    if (!fan) { if (!want || !noiseBuf) return; fan = createFan(ctx, bus, noiseBuf); }
    // (a knock through the floor: a kerb, a stone, a landing, or the body thrown up or down by a bump)
    const vy = car.vyUp || 0, dv = Math.abs(vy - fanVy); fanVy = vy;
    const knock = Math.max(jolt, Math.min(1, Math.max(0, (dv - 0.5) / 2.5)));
    // (switched off by the driver they run down, heard; a car left or wrecked is cut)
    fan.step(ctx.currentTime, want, want > 0 ? FAN_UP : car.fanOff && !dead ? 0.45 : 0.08, car.surface !== 1, flying, knock, v);
  }
  // the valves snapping open for a kickflip's lift-off: a short hard burst
  function jetPop(out, level) {
    const t = ctx.currentTime, src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    src.buffer = noiseBuf; f.type = 'bandpass'; f.Q.value = 0.5;
    f.frequency.setValueAtTime(900, t);
    f.frequency.exponentialRampToValueAtTime(2800, t + 0.2);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.3 * level, t + 0.015);
    g.gain.setTargetAtTime(0.0001, t + 0.12, 0.08);
    src.connect(f).connect(g).connect(out);
    src.start(t, Math.random()); src.stop(t + 0.6);
  }

  // air brakes: the long, low hiss of the valves venting once a bus has braked to a stop
  function airPsh() {
    const t = ctx.currentTime, src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    src.buffer = noiseBuf; f.type = 'bandpass'; f.Q.value = 0.7;
    f.frequency.setValueAtTime(2600, t);
    f.frequency.exponentialRampToValueAtTime(1500, t + 0.9);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(0.09, t + 0.03);
    g.gain.setTargetAtTime(0.0001, t + 0.25, 0.22);
    src.connect(f).connect(g).connect(bus);
    src.start(t, Math.random()); src.stop(t + 1.3);
  }

  // the rattle of a race track's kerb under our own wheels (src/audio-kerb.js; where the kerbs are: src/race/rattle.js)
  let rattle = null;
  function kerbRattle(car, on, v, t) {
    let n = 0, kind = 0, mask = 0;
    if (on && v > 1.5) {
      const sY = Math.sin(car.yaw), cY = Math.cos(car.yaw), hw = (car.spec.track || 1.5) / 2;
      for (let k = 0; k < 4; k++) {
        const lx = k < 2 ? car.a : -car.b, ly = k % 2 ? hw : -hw;
        const r = rattleAt(car.x + sY * lx + cY * ly, car.z - cY * lx + sY * ly);
        if (r) { n++; kind = r; mask |= 1 << k; }
      }
    }
    if (!rattle) { if (!n || !noiseBuf) return; rattle = createKerbRattle(ctx, noiseBuf, space.burst); }   // (round the compressor: in it a louder kerb only pressed the engine and itself down)
    rattle.step(t, mask, v, kind);
  }

  // the drumming of an old street of stone under us (car.setts 0..1: src/world/settfeel.js)
  let drum = null;
  function settDrum(car, on, v, t) {
    const rough = on ? car.setts || 0 : 0;
    if (!drum) { if (!rough) return; drum = createSettRumble(ctx, bus); }
    drum(t, rough, v);
  }

  // a low car's floor dragged over a kerb's top, a wheel down in the dip behind it (car.scrape 0..1: the Audru circuit's
  // verge, src/race/audruverge.js): a coarse hiss of the undertray on concrete, flickering as it touches and lifts
  let scr = null;
  function scrapeSound(car, on, v, t) {
    const want = on && v > 2 ? (car.scrape || 0) * Math.min(1, v / 15) : 0;
    if (!scr) {
      if (!want || !noiseBuf) return;
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), hp = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; src.loop = true;
      f.type = 'bandpass'; f.frequency.value = 1300; f.Q.value = 0.9;
      hp.type = 'highpass'; hp.frequency.value = 350;
      g.gain.value = 0;
      src.connect(f).connect(hp).connect(g).connect(bus);
      src.start(t, Math.random());
      scr = { f, g };
    }
    const flick = want > 0 ? 0.65 + 0.35 * Math.random() : 0;
    scr.g.gain.setTargetAtTime(0.07 * want * flick, t, 0.03);
    scr.f.frequency.setTargetAtTime(900 + 1400 * Math.min(1, v / 30), t, 0.1);
  }

  function update(car, active) {
    if (!ctx) return;
    const t = ctx.currentTime;
    const landed = car.landed || 0;
    let fanKnock = 0;                                                // (what the suction fans feel of it: audio-fan.js)
    if (active && !car.inWater && landed > 1 && landed > lastLanded + 0.5) { thump(landed); fanKnock = Math.min(1, landed / 5); }
    lastLanded = landed;
    const kerb = car.kerbHit || 0;
    if (active && !car.inWater && kerb > 0.08 && kerb > lastKerb + 0.06) { knock(kerb); fanKnock = Math.max(fanKnock, Math.min(1, kerb * 1.3)); }
    lastKerb = kerb;
    const v = Math.hypot(car.vx, car.vy);
    kerbRattle(car, active && !car.inWater && !car.airborne && !car.crash, v, t);
    settDrum(car, active && !car.inWater && !car.airborne && !car.crash, v, t);
    scrapeSound(car, active && !car.inWater && !car.airborne && !car.crash, v, t);
    const dead = !active || car.inWater || !!car.crash?.onRoof;      // (on its roof after a crash, crash.js: the engine has stopped)
    ownOn = !dead;
    const flying = car.airborne && car.airTime > 0.1;
    if (car.spec.airBrakes) {
      if (car.brake > 0 && v > 2) airArmed = true;
      else if (airArmed && v < 0.3) { airArmed = false; if (!dead) airPsh(); }
      else if (car.throttle > 0) airArmed = false;
    }
    // the driven wheels (and the motor with them) can run ahead of the road
    const vw = v + (car.slipV || 0);
    if (ev) {
      engGain.gain.setTargetAtTime(0, t, 0.05);
      if (synth) synth.port.postMessage({ state: { on: 0 } });
      // (a car with motors of its own sound has those instead of the plain whine)
      if (motorWant && !motor && noiseSrc) { motor = createMotor(ctx, bus, noiseSrc, car.spec, motorWant); if (!motor) motorWant = null; }
      if (motor) motor.step(t, vw, car.throttle, motorRegen(car, v), dead, v);
      const g = dead || motor ? 0 : plainWhine(vw, car.throttle), f = fifthOn ? fifthShare(vw) : 0;
      whine.frequency.setTargetAtTime(plainWhineHz(vw), t, 0.05);
      whineGain.gain.setTargetAtTime(g * Math.sqrt(1 - f * f), t, 0.08);
      fifth.frequency.setTargetAtTime(plainWhineHz(vw) * FIFTH, t, 0.05);
      fifthGain.gain.setTargetAtTime(g * f, t, 0.08);
    } else {
      // turbos whistle as they spool, rising in pitch with boost and revs (inside the engine synthesiser;
      // the oscillator is only for browsers without it), and vent their boost when the throttle shuts
      const b = car.boost || 0;
      if (turbo) {
        const tb = car.spec.engine.turbo;
        whine.frequency.setTargetAtTime(1400 + car.rpm * 0.35 * (0.4 + 0.6 * b), t, 0.08);
        whineGain.gain.setTargetAtTime(dead || (synth && synthCfg) ? 0 : 0.016 * b * b * (tb.whistle ?? 1), t, 0.08);
        // (lastBoost: the boost built while the throttle was open, vented once it closes)
        // (boostSince: when it last came on boost, so an upshift knows how long it pulled)
        if (b > 0.6) { if (boostSince < 0) boostSince = t; } else boostSince = -1;
        if (car.throttle > 0) {
          lastBoost = Math.max(lastBoost * 0.99, b);
          // (an upshift: the driver lifts for the change and the valve vents, in the gap before the gear bites)
          if (car.shiftCut && !wasShift && !dead && shiftBlowOff(ctx, noiseBuf, space.burst, b, tb.bov,
            { held: boostSince < 0 ? 0 : t - boostSince, rev: car.rpm / car.spec.engine.redline })) lastPsh = t;
        } else {
          if (!dead && lastBoost > 0.3 && t - lastPsh > 0.4) { blowOff(ctx, noiseBuf, space.burst, lastBoost, tb.bov); lastPsh = t; }
          lastBoost = 0;
        }
        wasShift = !!car.shiftCut;
      } else whineGain.gain.setTargetAtTime(0, t, 0.05);
      fifthGain.gain.setTargetAtTime(0, t, 0.05);
      const e = car.spec.engine;
      // a downshift blips, crackles and clunks, an upshift barks as it bites; too far down by hand, the
      // engine is dragged over its limit
      const sh = shiftSound.step(car, t);
      // (seen as well as heard: smoke.js lights a flame at the tailpipe of a car with spec.exhaust.flame)
      car.exhaustPop = dead ? 0 : sh.crackle * Math.max(0, Math.min(1, (sh.rpm - 2500) / 3000));
      car.exhaustBangs = bangs;
      // (the room the revs add round the engine near its limiter, but not round a gear change: updateSpace)
      room = dead ? 0 : revRoom(sh.rpm, e.redline); roomGear = sh.gear; roomDown = sh.down;
      if (sh.clunk && !dead) clunk(ctx, noiseBuf, sh.clunk.up ? space.burst : bus, sh.clunk.k, t + 0.005 + sh.clunk.after, sh.clunk.up);
      if (sh.chirp && !dead) chirp(ctx, noiseBuf, bus, sh.chirp, t + 0.005);
      if (punch) punch.gain.setTargetAtTime(dead ? 0 : sh.punch, t, 0.01);
      if (synth && synthCfg) {
        synth.port.postMessage({ state: { gear: car.gear, rpm: sh.rpm, throttle: sh.throttle, boost: b, shaft: car.shaft || 0, on: dead ? 0 : 1, redline: e.redline, idle: e.idle, cut: car.revCut > 0 && !sh.behind ? 1 : 0, free: car.free !== undefined ? 1 : 0, shift: sh.shift ? 1 : 0, blip: sh.blip, crackle: sh.crackle, over: sh.over, bark: sh.bark, yank: sh.yank, yankId: sh.yankId, yankTight: sh.yankTight, hook: sh.hook, growl } });
        engGain.gain.setTargetAtTime(0, t, 0.03);
      } else {
      const cyl = e.pulses ?? (car.spec.id === 'w201' ? 3 : 2);   // firing pulses per rev
      const f = (car.rpm / 60) * cyl;
      osc1.frequency.setTargetAtTime(f, t, 0.03);
      osc2.frequency.setTargetAtTime(f / 2, t, 0.03);
      filt.frequency.setTargetAtTime(350 + car.rpm * 0.28 + car.throttle * 900, t, 0.05);
      engGain.gain.setTargetAtTime(dead ? 0 : 0.05 + car.throttle * 0.11, t, 0.06);
      }
    }
    // The same noise is gravel rumble on loose ground and wind on paving. The wind is kept
    // noticeable as speed builds but not loud.
    const rumble = car.surface !== 1 && !flying;
    windFilt.frequency.setTargetAtTime(rumble ? 320 : 650 + Math.min(v, 50) * 9, t, 0.1);
    const windLevel = rumble ? Math.min(0.22, vw * 0.0081) : Math.min(0.115, v * 0.0025) * (flying ? 0.7 : 1);
    windGain.gain.setTargetAtTime(dead ? 0 : windLevel * (1 - ears), t, flying ? 0.03 : 0.1);
    // (from the drone it is the rush of a car that goes by, not air at one's own ears: it comes from the car, as the engine does)
    if (ears > 0 && !rush) { rush = ctx.createGain(); rush.gain.value = 0; windLp.connect(rush).connect(bus); }
    rush?.gain.setTargetAtTime(dead ? 0 : windLevel * ears, t, 0.1);
    fanSound(car, dead, v, flying, fanKnock);
    // a Rocket's nozzles (told only while they change), the burst of a lift-off and the tyres meeting the road again
    // (and under water too, where BOOST still blows: src/cars/swim.js)
    const jl = jetLevels(dead && !(active && car.inWater) ? null : car.rocket?.noz);
    if (jl[0] !== jetS || jl[1] !== jetR) {
      jetS = jl[0]; jetR = jl[1];
      jetGain.gain.setTargetAtTime(Math.pow(jetS, 0.7) * 0.13 + jetR * JET_HISS, t, 0.03);
      jetLow.gain.setTargetAtTime(jetR * JET_RUSH, t, 0.04);
    }
    const inFlight = !!car.rocket?.flight;
    if (inFlight !== wasFlight) { wasFlight = inFlight; if (!dead && noiseBuf) { if (inFlight) jetPop(bus, 1); else thump(2.2); } }
    // only on paving, and only audible once the slide is well under way
    const k = dead || car.surface !== 1 ? 0 : Math.max(car.skidF || 0, car.skidR || 0);
    skid += (k - skid) * 0.2;
    skidFilt.frequency.setTargetAtTime(1050 + Math.min(v, 35) * 16, t, 0.08);
    skidGain.gain.setTargetAtTime(Math.max(0, skid - 0.15) * 0.07, t, 0.07);
    // (only on paving)
    spinS += ((dead || flying || car.surface !== 1 ? 0 : spinAmount(car)) - spinS) * 0.15;
    spinFilt.frequency.setTargetAtTime(680 + 420 * spinS, t, 0.1);
    spinGain.gain.setTargetAtTime(spinS * SPIN_LEVEL, t, 0.08);
    // the squeal, at the speed the tread slides over the road (wheel speed less ground speed)
    squeal.setTrim(ev ? EV_SQUEAL_TRIM : 1);
    squeal.step(t, spinS, car.slipV || 0, skid, v, car.spec.mass);
    // wheelspin on gravel, dirt and grass: the same spin, on loose ground and with the wheels down
    looseS += ((dead || flying || car.surface === 1 || car.surface === 4 ? 0 : spinAmount(car)) - looseS) * 0.15;
    gravel.step(t, looseS, car.slipV || 0, dead || flying ? 0 : v, car.surface);
  }

  // ---- other players' cars
  // Each voice is the same set of sources as our own car (engine synthesiser, whine, tyre noise) mixed
  // into one chain: a low-pass that dulls it with distance, a delay of the time the sound takes to
  // arrive, a gain that falls with distance and a pan towards where the car is. The delay changing as
  // the car closes or pulls away is the Doppler shift: higher coming at you, dropping as it goes past.
  function makeVoice() {
    const v = { id: null, carId: null, synth: null, cfg: null, motor: null, motorWant: null, skid: 0, spin: 0, lastBoost: 0, lastPsh: 0, d: 0, at: -1 };
    v.mix = ctx.createGain();
    v.lp = ctx.createBiquadFilter(); v.lp.type = 'lowpass'; v.lp.frequency.value = 8000; v.lp.Q.value = 0.5;
    v.delay = ctx.createDelay(1);
    v.out = ctx.createGain(); v.out.gain.value = 0;
    v.mix.connect(v.lp).connect(v.delay).connect(v.out);
    if (ctx.createStereoPanner) { v.pan = ctx.createStereoPanner(); v.out.connect(v.pan).connect(master); } else v.out.connect(master);
    // (and into the reverb, which falls off slower than the car itself: a car far off sounds roomier)
    v.rev = ctx.createGain(); v.rev.gain.value = 0;
    v.out.connect(v.rev).connect(space.remoteIn);
    v.engGain = ctx.createGain(); v.engGain.gain.value = ENGINE_LEVEL; v.engGain.connect(v.mix);
    v.whine = ctx.createOscillator(); v.whine.type = 'sine';
    v.whineGain = ctx.createGain(); v.whineGain.gain.value = 0;
    v.whine.connect(v.whineGain).connect(v.mix); v.whine.start();
    v.fifth = ctx.createOscillator(); v.fifth.type = 'sine';
    v.fifthGain = ctx.createGain(); v.fifthGain.gain.value = 0;
    v.fifth.connect(v.fifthGain).connect(v.mix); v.fifth.start();
    v.tyreFilt = ctx.createBiquadFilter(); v.tyreFilt.type = 'bandpass'; v.tyreFilt.frequency.value = 1300; v.tyreFilt.Q.value = 5;
    v.tyreGain = ctx.createGain(); v.tyreGain.gain.value = 0;
    noiseSrc.connect(v.tyreFilt).connect(v.tyreGain).connect(v.mix);
    v.spinFilt = ctx.createBiquadFilter(); v.spinFilt.type = 'bandpass'; v.spinFilt.frequency.value = 800; v.spinFilt.Q.value = 6;
    v.spinGain = ctx.createGain(); v.spinGain.gain.value = 0;
    noiseSrc.connect(v.spinFilt).connect(v.spinGain).connect(v.mix);
    v.squeal = createSqueal(ctx, noiseSrc, v.mix, { voices: 1 });
    v.gravel = createGravel(ctx, v.mix); v.loose = 0;
    v.jet = 0; v.jetGain = null;                                 // (a Rocket's nozzles: made when one is first heard)
    v.fan = null; v.fy = null; v.fvy = 0; v.ft = 0;               // (a fan car's suction fans, src/audio-fan.js: made when one is first heard)
    voices.push(v);
    return v;
  }
  function release(v) {
    const t = ctx.currentTime;
    v.id = null;
    v.out.gain.setTargetAtTime(0, t, 0.08);
    // (its motors are only hushed: the next car this voice gets is often of the same kind, and making them anew
    // is many words to the sound thread; bind() takes them apart when the next car has others or none)
    if (v.motor) v.motor.step(t, 0, 0, 0, true);
    if (v.fan) v.fan.step(t, 0, 0.08, false, false, 0, 0);
    if (v.synth) v.synth.port.postMessage({ state: { on: 0 } });
  }
  function bind(v, r, d) {
    const t = ctx.currentTime;
    v.id = r.id; v.carId = r.spec.id; v.skid = v.spin = v.lastBoost = 0;
    if (v.jetGain) { v.jetGain.gain.setTargetAtTime(0, t, 0.03); v.jet = 0; }
    v.ev = r.spec.engine.type === 'ev'; v.fifthOn = v.ev && hasFifth(r.spec);
    v.cfg = v.ev ? null : ENGINE_SOUNDS[r.spec.id] || null;
    // (a car with motors of its own sound, src/audio-motor.js: made when it is first heard, taken apart when let go)
    v.motorWant = v.ev ? motorKind(r.spec) : null;
    if (v.motor && v.motor.kind !== v.motorWant) { v.motor.stop(); v.motor = null; }
    if (v.fan && !r.spec.fanDown) { v.fan.stop(); v.fan = null; }
    v.fy = null;
    if (v.cfg && workletReady && !v.synth) {
      try {
        v.synth = new AudioWorkletNode(ctx, 'engine-sound', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [1] });
        v.synth.connect(v.engGain);
      } catch { v.synth = null; }
    }
    if (v.synth) v.synth.port.postMessage(v.cfg ? { config: v.cfg, state: { on: 0 } } : { state: { on: 0 } });
    // (its gear changes: src/audio-shift.js remoteShift)
    if (v.cfg) (v.shift ||= remoteShift()).reset();
    v.boostSince = -1;
    // start silent and already at the right delay, so a car coming into earshot does not sweep in
    v.out.gain.cancelScheduledValues(t); v.out.gain.setValueAtTime(0, t);
    v.delay.delayTime.cancelScheduledValues(t); v.delay.delayTime.setValueAtTime(Math.min(0.95, d / SOUND), t);
    v.d = d;
  }
  function drive(v, r, d, pan, mix = false) {
    const t = ctx.currentTime, s = r.spec, e = s.engine;
    // a jump across the map is not a car passing by: no pitch sweep for it (nor a replay's mixed-in car: no delay)
    if (mix) v.delay.delayTime.setTargetAtTime(0, t, 0.05);
    else if (Math.abs(d - v.d) > 25) { v.delay.delayTime.cancelScheduledValues(t); v.delay.delayTime.setValueAtTime(Math.min(0.95, d / SOUND), t); }
    else v.delay.delayTime.setTargetAtTime(Math.min(0.95, d / SOUND), t, 0.07);
    v.d = d;
    const fade = Math.max(0, Math.min(1, (HEAR - d) / 70));
    v.out.gain.setTargetAtTime(Math.pow(Math.min(1, REF / d), 0.8) * fade, t, 0.06);
    v.rev.gain.setTargetAtTime(v.ev ? 0 : 0.245 * Math.min(3, Math.pow(Math.max(1, d / REF), 0.45)), t, 0.2);
    v.lp.frequency.setTargetAtTime(700 + 11000 * Math.min(1, 14 / d), t, 0.1);
    if (v.pan) v.pan.pan.setTargetAtTime(pan, t, 0.06);
    const speed = Math.hypot(r.vx, r.vy), vw = speed + r.slipV, b = r.boost;
    if (v.ev) {
      if (v.motorWant && !v.motor) { v.motor = createMotor(ctx, v.mix, noiseSrc, s, v.motorWant); if (!v.motor) v.motorWant = null; }
      if (v.motor) v.motor.step(t, vw, r.throttle, motorRegen(r, speed), false, speed);
      const g = v.motor ? 0 : plainWhine(vw, r.throttle), f = v.fifthOn ? fifthShare(vw) : 0;
      v.whine.frequency.setTargetAtTime(plainWhineHz(vw), t, 0.05);
      v.whineGain.gain.setTargetAtTime(g * Math.sqrt(1 - f * f), t, 0.08);
      v.fifth.frequency.setTargetAtTime(plainWhineHz(vw) * FIFTH, t, 0.05);
      v.fifthGain.gain.setTargetAtTime(g * f, t, 0.08);
    } else {
      // its gear changes as our own car's are heard (Martin 9 Dec 2026, src/audio-shift.js remoteShift): the blip,
      // crackle, bark and swing in its synthesiser, the clunks and the chirp here; and its revs winding up in 1st
      const sh = v.shift && v.cfg ? v.shift.step(r, t) : null, thr = sh ? sh.thr : r.throttle;
      if (e.turbo) {
        const wh = e.turbo.whistle ?? 1;
        v.whine.frequency.setTargetAtTime(1400 + r.rpm * 0.35 * (0.4 + 0.6 * b), t, 0.08);
        v.whineGain.gain.setTargetAtTime(v.synth && v.cfg ? 0 : 0.016 * b * b * wh, t, 0.08);
        if (b > 0.6) { if (v.boostSince < 0) v.boostSince = t; } else v.boostSince = -1;
        if (thr > 0.02) {
          v.lastBoost = Math.max(v.lastBoost * 0.99, b);
          // (an upshift: the valve vents in the gap before the gear bites, as on our own car)
          if (sh?.cutOn && shiftBlowOff(ctx, noiseBuf, v.mix, b, e.turbo.bov, { held: v.boostSince < 0 ? 0 : t - v.boostSince, rev: r.rpm / e.redline })) v.lastPsh = t;
        } else {
          if (v.lastBoost > 0.3 && t - v.lastPsh > 0.4) { blowOff(ctx, noiseBuf, v.mix, v.lastBoost, e.turbo.bov); v.lastPsh = t; }
          v.lastBoost = 0;
        }
      } else v.whineGain.gain.setTargetAtTime(0, t, 0.05);
      v.fifthGain.gain.setTargetAtTime(0, t, 0.05);
      if (sh) {
        if (sh.clunk) clunk(ctx, noiseBuf, v.mix, sh.clunk.k, t + 0.005 + sh.clunk.after, sh.clunk.up);
        if (sh.chirp) chirp(ctx, noiseBuf, v.mix, sh.chirp, t + 0.005);
      }
      if (v.synth && v.cfg && sh) {
        v.synth.port.postMessage({ state: { gear: sh.gearIn, rpm: Math.max(sh.rpm, e.idle * 0.8), throttle: sh.throttle, boost: b, on: 1, redline: e.redline, idle: e.idle, cut: r.revCut && !sh.behind ? 1 : 0, shift: sh.shift ? 1 : 0, blip: sh.blip, crackle: sh.crackle, over: 0, bark: sh.bark, yank: sh.yank, yankId: sh.yankId, yankTight: sh.yankTight, hook: sh.hook } });
      }
    }
    // a Rocket's nozzles: the hiss, and the burst when it lifts off
    const jet = r.noz ? jetLevels(r.noz)[0] : 0;
    if (jet !== v.jet) {
      if (!v.jetGain) {
        const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 2200; f.Q.value = 0.3;
        v.jetGain = ctx.createGain(); v.jetGain.gain.value = 0;
        noiseSrc.connect(f).connect(v.jetGain).connect(v.mix);
      }
      if (jet > 0.6 && v.jet < 0.2 && r.noz[4] > 0.5 && noiseBuf) jetPop(v.mix, 1);
      v.jet = jet;
      v.jetGain.gain.setTargetAtTime(Math.pow(jet, 0.7) * 0.22, t, 0.04);
    }
    // its suction fans: as our own (fanSound), the knocks read off how its body is thrown up and down
    if (s.fanDown) {
      if (!v.fan && noiseBuf) v.fan = createFan(ctx, v.mix, noiseBuf);
      let knock = 0;
      if (v.fy !== null && t > v.ft) {
        const vy = (r.y - v.fy) / (t - v.ft);
        knock = Math.min(1, Math.max(0, (Math.abs(vy - v.fvy) - 0.8) / 2.5)); v.fvy = vy;
      }
      v.fy = r.y; v.ft = t;
      const want = r.fanOff ? 0 : 0.5 + 0.5 * Math.max(r.throttle, Math.min(1, speed / 14));
      if (v.fan) v.fan.step(t, want, want > 0 ? FAN_UP : 0.45, !r.paved, false, knock, speed);
    }
    const k = r.paved ? Math.max(r.skidF, r.skidR) : 0;
    v.skid += (k - v.skid) * 0.36;                              // (as 0.2 a frame at 60, now called 30 times a second)
    v.tyreFilt.frequency.setTargetAtTime(1050 + Math.min(speed, 35) * 16, t, 0.08);
    v.tyreGain.gain.setTargetAtTime(Math.max(0, v.skid - 0.15) * 0.07, t, 0.07);
    v.spin += ((r.paved ? spinAmount(r) : 0) - v.spin) * 0.28;
    v.spinFilt.frequency.setTargetAtTime(680 + 420 * v.spin, t, 0.1);
    v.spinGain.gain.setTargetAtTime(v.spin * SPIN_LEVEL, t, 0.08);
    v.squeal.setTrim(v.ev ? EV_SQUEAL_TRIM : 1);
    v.squeal.step(t, v.spin, r.slipV || 0, v.skid, speed, s.mass);
    v.loose += ((r.paved || r.ground == null ? 0 : spinAmount(r)) - v.loose) * 0.28;
    v.gravel.step(t, v.loose, r.slipV || 0, speed, r.ground ?? 1);
  }
  // list: other players' cars (multiplayer.js remotes()); cam: the camera, which is where the ears are
  const near = [];
  function updateRemotes(list, cam, active) {
    if (!ctx || !noiseSrc) return;
    near.length = 0;
    const c = cam.position;
    if (active && ctx.state === 'running') for (const r of list) {
      if (!r.tyres || r.inWater) continue;
      const d = Math.hypot(r.x - c.x, r.y + 0.5 - c.y, r.z - c.z);
      if (d < HEAR || r.mix) near.push({ r, d });
    }
    near.sort((a, b) => (b.r.mix ? 1 : 0) - (a.r.mix ? 1 : 0) || a.d - b.d);
    const most = Math.max(lite ? 1 : VOICES, Math.min(2, VOICES, near.filter((n) => n.r.mix).length));
    if (near.length > most) near.length = most;
    for (const v of voices) if (v.id !== null && !near.some((n) => n.r.id === v.id)) release(v);
    const m = cam.matrixWorld.elements;                            // (its first column is the camera's right)
    for (const { r, d } of near) {
      let v = voices.find((x) => x.id === r.id);
      if (v && v.carId !== r.spec.id) { release(v); v = null; }
      if (!v) {
        v = voices.find((x) => x.id === null) || (voices.length < VOICES ? makeVoice() : null);
        if (!v) continue;
        bind(v, r, d);
        v.at = -1;
      }
      // (thirty times a second is plenty for a car going by, its changes all glide: each change to a sound is a
      // word to the sound thread, some fifteen a car, and with many online they came in bunches that hitched)
      if (ctx.currentTime - v.at < 0.03) continue;
      v.at = ctx.currentTime;
      const dd = Math.max(d, 0.5);
      const side = ((r.x - c.x) * m[0] + (r.y + 0.5 - c.y) * m[1] + (r.z - c.z) * m[2]) / dd;
      if (r.mix) drive(v, r, Math.min(dd, MIX_D), Math.max(-MIX_PAN, Math.min(MIX_PAN, side * MIX_PAN)), true);
      else drive(v, r, dd, Math.max(-0.85, Math.min(0.85, side * 0.85 * Math.min(1, d / 4))));
    }
  }

  // a thumbs up for us (src/kudos.js, Martin 2026-11-24: "a very airy 7 chord synth sound"): Dmaj9 spread
  // wide, D4 A4 C#5 F#5 E6, each a soft sine pair a few cents apart (slow beating, the air), notes coming in
  // one after another, a slow swell and a two-second tail, softened by a low-pass. 10 oscillators, 2.8 s.
  function airy() {
    const t0 = ctx.currentTime + 0.02, out = ctx.createGain(), lp = ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = 2600; lp.Q.value = 0.3;
    out.gain.value = 0.9; lp.connect(out); out.connect(master);
    [293.66, 440, 554.37, 739.99, 1318.51].forEach((f, i) => {
      const t = t0 + i * 0.045, g = ctx.createGain(), level = i === 4 ? 0.026 : 0.045;
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(level, t + 0.28);
      g.gain.exponentialRampToValueAtTime(0.0004, t + 2.7);
      for (const d of [-4, 4]) {
        const o = ctx.createOscillator();
        o.type = 'sine'; o.frequency.value = f; o.detune.value = d;
        o.connect(g); o.start(t); o.stop(t + 2.8);
      }
      g.connect(lp);
    });
  }

  // short two-note chime for someone joining (rising) or leaving (falling, softer and lower)
  function chime(kind) {
    if (!notify || !ctx || ctx.state !== 'running') return;
    if (kind === 'kudos') { airy(); return; }
    const join = kind === 'join' || kind === 'record';
    // join: E5 -> B5, leave: G5 -> C5, record (someone set a lap record): C6 E6 G6 C7
    const notes = kind === 'record' ? [1046.5, 1318.5, 1568, 2093] : join ? [659.25, 987.77] : [783.99, 523.25];
    const t0 = ctx.currentTime + 0.01, level = join ? 0.16 : 0.12;
    notes.forEach((f, i) => {
      const t = t0 + i * (kind === 'record' ? 0.08 : 0.11);
      const o = ctx.createOscillator(), o2 = ctx.createOscillator(), g = ctx.createGain(), g2 = ctx.createGain();
      o.type = join ? 'sine' : 'triangle'; o.frequency.value = f;
      o2.type = 'sine'; o2.frequency.value = f * 2.005;           // a little shimmer an octave up
      g2.gain.value = join ? 0.25 : 0.12;
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(level, t + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0008, t + (i === notes.length - 1 ? 0.42 : 0.2));
      o.connect(g); o2.connect(g2); g2.connect(g); g.connect(master);
      o.start(t); o2.start(t); o.stop(t + 0.45); o2.stop(t + 0.45);
    });
  }

  // the start lights' beeps (Martin 24 Nov: "perhaps beeps would be good" at the Raadi start): a short pip for
  // each counted second and a longer, higher one at green, like a rally start clock. Game sound, so it follows
  // the sound switch (through master), not the notifications one.
  function beep(kind) {
    if (!ctx || ctx.state !== 'running') return;
    const go = kind === 'go', t = ctx.currentTime + 0.005, len = go ? 0.5 : 0.13;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = 'square'; o.frequency.value = go ? 1320 : 880;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(0.07, t + 0.006);
    g.gain.setValueAtTime(0.07, t + len - 0.03);
    g.gain.linearRampToValueAtTime(0, t + len);
    o.connect(g); g.connect(master);
    o.start(t); o.stop(t + len + 0.02);
  }

  // Rapla's drift score, very slight (Martin 19 Dec 2026: "7 sound, very slight only"): a soft high pip for every 500
  // points of a slide, a little higher as the combo climbs (n: the combo), and two soft notes for each whole combo
  // step (n: the step). Game sound (master), well under the engine; a few oscillators made only for it.
  function drift(kind, n = 1) {
    if (!ctx || ctx.state !== 'running') return;
    const t = ctx.currentTime + 0.005, step = kind === 'step';
    const notes = step ? [1318.5 * Math.pow(2, (Math.min(5, n) - 2) / 12 * 2), 1760 * Math.pow(2, (Math.min(5, n) - 2) / 12 * 2)] : [1480 * Math.pow(2, Math.min(4, n - 1) / 12)];
    notes.forEach((f, i) => {
      const t0 = t + i * 0.07, o = ctx.createOscillator(), g = ctx.createGain();
      o.type = 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0, t0);
      g.gain.linearRampToValueAtTime(step ? 0.022 : 0.012, t0 + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0005, t0 + (step ? 0.22 : 0.06));
      o.connect(g); g.connect(master);
      o.start(t0); o.stop(t0 + 0.25);
    });
  }

  // a short, quiet fanfare when our own car wins a race (Martin 3 Dec 2026: "if i win a race then add a small fanfara
  // sound, not too loud though"): three quick soft brass notes rising to a held major chord, about 1.4 s. Synthesised
  // (a few oscillators made only for it, gone when it ends, nothing loaded). Game sound like the start beeps: it
  // follows the sound switch (through master), and stays under the engine.
  function fanfare() {
    if (!ctx || ctx.state !== 'running') return;
    const t0 = ctx.currentTime + 0.02, out = ctx.createGain(), lp = ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = 2200; lp.Q.value = 0.5;
    out.gain.value = 0.055;
    lp.connect(out); out.connect(master);
    const horn = (f, t, dur, level = 1) => {
      const g = ctx.createGain();
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(level, t + 0.025);
      g.gain.setValueAtTime(level * 0.85, t + Math.max(0.04, dur - 0.06));
      g.gain.exponentialRampToValueAtTime(0.0008, t + dur + (dur > 0.4 ? 0.35 : 0.05));
      g.connect(lp);
      for (const [type, mul, det] of [['sawtooth', 0.6, -4], ['sawtooth', 0.6, 4], ['triangle', 0.8, 0]]) {
        const o = ctx.createOscillator(), og = ctx.createGain();
        o.type = type; o.frequency.value = f; o.detune.value = det; og.gain.value = mul;
        o.connect(og); og.connect(g);
        o.start(t); o.stop(t + dur + 0.45);
      }
    };
    // G4 G4 G4 then C5 with E5 and G5 under it: ta-ta-ta-taaa
    [0, 0.13, 0.26].forEach((dt) => horn(392, t0 + dt, 0.1, 0.8));
    for (const [f, l] of [[523.25, 1], [659.25, 0.7], [783.99, 0.6]]) horn(f, t0 + 0.4, 0.9, l);
  }

  // through the portal on a highway out of the city (src/world/portal.js): air drawn in and let go, a tone that bends down under
  // it and a soft high shimmer after, about a second; the faster the car, the quicker and the brighter. v in m/s.
  function portal(v = 20) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t0 = ctx.currentTime + 0.01, k = Math.min(1, Math.max(0, v / 45)), out = ctx.createGain(), peak = 0.10 - 0.04 * k;
    out.gain.value = 0.16 + 0.12 * k; out.connect(master);
    const air = ctx.createBufferSource(), band = ctx.createBiquadFilter(), ag = ctx.createGain();
    air.buffer = noiseBuf; air.loop = true; band.type = 'bandpass'; band.Q.value = 1.1;
    band.frequency.setValueAtTime(380, t0); band.frequency.exponentialRampToValueAtTime(2300 + 1500 * k, t0 + peak); band.frequency.exponentialRampToValueAtTime(260, t0 + 0.95);
    ag.gain.setValueAtTime(0.0008, t0); ag.gain.exponentialRampToValueAtTime(1, t0 + peak); ag.gain.exponentialRampToValueAtTime(0.0008, t0 + 1);
    air.connect(band); band.connect(ag); ag.connect(out); air.start(t0, Math.random()); air.stop(t0 + 1.02);
    const tone = (type, f0, f1, dur, level, at = 0) => {
      const o = ctx.createOscillator(), g = ctx.createGain(), t = t0 + at;
      o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
      g.gain.setValueAtTime(0.0008, t); g.gain.exponentialRampToValueAtTime(level, t + 0.04); g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
      o.connect(g); g.connect(out); o.start(t); o.stop(t + dur + 0.02);
    };
    tone('sine', 210, 48, 0.75, 0.9);
    [880, 1318.5, 1760].forEach((f, i) => tone('sine', f, f * 1.02, 0.9 - i * 0.12, 0.10 - i * 0.02, 0.09 + i * 0.07));
  }

  // disc golf putts on the Sireli lawn: 'chains' (the disc rattles into the chains and drops into the cage),
  // 'clang' (it glances off the cage or the top band), 'thud' (it lands on the grass). level 0..1 by distance.
  function putt(kind, level = 1) {
    if (!ctx || ctx.state !== 'running' || !noiseBuf) return;
    const t0 = ctx.currentTime + 0.01, out = ctx.createGain();
    out.gain.value = Math.min(1, level) * 0.9;
    out.connect(master);
    const burst = (t, dur, type, freq, q, gain) => {
      const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      src.buffer = noiseBuf; src.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0006, t + dur);
      src.connect(f); f.connect(g); g.connect(out);
      src.start(t, Math.random() * 1.5); src.stop(t + dur + 0.02);
    };
    const ring = (t, freq, dur, gain, type = 'sine') => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type; o.frequency.value = freq;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + 0.003); g.gain.exponentialRampToValueAtTime(0.0005, t + dur);
      o.connect(g); g.connect(out);
      o.start(t); o.stop(t + dur + 0.02);
    };
    if (kind === 'chains') {
      // many small links struck one after another: short bright rings over a hiss, then the disc dropping into the cage
      burst(t0, 0.32, 'bandpass', 5200, 0.9, 0.5);
      for (let k = 0; k < 14; k++) ring(t0 + Math.random() * 0.14 + (k > 9 ? 0.12 : 0), 2100 + Math.random() * 5200, 0.12 + Math.random() * 0.34, 0.05 + Math.random() * 0.05);
      burst(t0 + 0.3, 0.09, 'lowpass', 420, 0.7, 0.45);
      for (const f of [640, 1010]) ring(t0 + 0.3, f * (0.97 + Math.random() * 0.06), 0.16, 0.05);
    } else if (kind === 'clang') {
      burst(t0, 0.05, 'bandpass', 2600, 0.8, 0.5);
      for (const [f, d, g] of [[410, 0.55, 0.16], [873, 0.5, 0.13], [1492, 0.4, 0.1], [2377, 0.3, 0.07], [3310, 0.2, 0.05]]) ring(t0, f * (0.96 + Math.random() * 0.08), d, g);
    } else {
      burst(t0, 0.13, 'lowpass', 240, 0.7, 0.7);
      burst(t0 + 0.02, 0.22, 'highpass', 3200, 0.5, 0.06);
    }
  }

  // echoes, reverb and compression on our own car unless it is electric; none at all in the lite sound
  function applySpace() { space?.setOn(!lite && !ev, !lite); }
  // the space round our own car: called every frame after the camera has moved (world: its obstacle field)
  // own: how much the camera is one by itself, the drone's (0 to 1): its ears are where it is, src/audio-ear.js
  function updateSpace(world, car, cam, dt, active, own = 0) {
    ears = own;
    if (!space || ctx.state !== 'running') return;
    // how far off the camera is: the chase camera (6-14 m) hears the car close up, the drone view (C, 35 m
    // and more) from a distance, with much more of the street ringing round it (Martin 2026-11-19); an
    // electric car of ours stays dry either way, other cars' reverb follows the view
    const p = cam.position, dist = Math.hypot(p.x - car.x, p.y - (car.y ?? p.y), p.z - car.z);
    const far = Math.min(1, Math.max(0, (dist - 16) / 16)), back = ev || !active ? 0 : chaseBack(dist - rearShift(car.spec), car.spec?.cam);
    // and as the chase camera drops back with speed, a grittier engine (the synthesiser's growl, sent with
    // the next update) and a little more room round it (Martin 2026-11-20; the drone view has its own)
    growl = back * (1 - far) * (1 - own);
    if (active || !own) space.listen(own, world, car, cam);
    if (!active || lite) return;
    space.setFar(far);
    space.setBack(back);
    // and the engine screaming towards its limiter rings round the street more (Martin 2026-11-20)
    space.setRev(ev ? 0 : room, roomGear, roomDown);
    if (!ev) space.update(world, car, cam, dt);
  }

  return {
    start, update, updateRemotes, updateSpace, chime, beep, drift, fanfare, portal, putt, smash, plunge, wood, rubber, panel,
    // (a wheel over a manhole cover or a grate: src/audio-cover.js)
    cover: (kind, level) => { if (ctx && ctx.state === 'running' && noiseBuf) coverClunk(ctx, noiseBuf, bus, kind, level); },
    // the horn (V, src/audio-horn.js): ours, and another player's where their car stands
    horn: (car) => { if (ctx && ctx.state === 'running') horns.own(ctx, bus, car); },
    hornEnd: () => { if (ctx) horns.ownEnd(ctx); },
    hornFrom: (id, car, where, cam) => !!ctx && ctx.state === 'running' && horns.other(ctx, master, lite ? null : space.remoteIn, id, car, where, cam),
    hornFromEnd: (id) => { if (ctx) horns.otherEnd(ctx, id); },
    setLite(v) { if (v === lite) return; lite = v; applySpace(); },
    get space() { return space; },
    get kerb() { return rattle ? rattle.state : null; },     // (for tests: the kerb rattle's last step)
    setCar(spec) {
      ev = spec.engine.type === 'ev'; fifthOn = ev && hasFifth(spec); turbo = !!spec.engine.turbo; lastBoost = 0; shiftSound.reset();
      applySpace();
      carId = ev ? null : spec.id;
      motorWant = ev ? motorKind(spec) : null;
      if (motor && motor.kind !== motorWant) { motor.stop(); motor = null; }
      if (ctx) sendConfig();
    },
    setMuted(m) { muted = m; if (master) master.gain.setTargetAtTime(m || background ? 0 : 0.5, ctx.currentTime, 0.05); },
    setBackground(b) {
      background = b;
      if (!ctx) return;
      if (b) ctx.suspend?.().catch(() => {});
      else ctx.resume?.().catch(() => {});
      if (master) master.gain.setTargetAtTime(muted || b ? 0 : 0.5, ctx.currentTime, 0.05);
    },
    get muted() { return muted; },
    get running() { return ctx?.state === 'running'; },
    setNotify(on) { notify = !!on; }, get notify() { return notify; },
    // the tyre squeal: 'note' (the held note) or 'real' (modelled, public/tyre-worklet.js)
    setSquealKind, get squealKind() { return squealKind(); },
    // (for tests: which of the motor sounds of src/audio-motor.js our car has, null for none)
    get motorKind() { return motor?.kind || null; },
    // (and whether its suction fans, src/audio-fan.js, have been made)
    get fanOn() { return !!fan; },
    get ownOn() { return ownOn; },
    // (for tests: the engine is the modelled one, not the plain loop it starts with)
    synthOn: () => !!synth,
    // (for tests: which other cars have a voice, how far off they are and how loud)
    get remoteVoices() { return voices.filter((v) => v.id !== null).map((v) => ({ id: v.id, car: v.carId, d: v.d, gain: v.out.gain.value, delay: v.delay.delayTime.value, pan: v.pan?.pan.value, synth: !!v.synth, motor: v.motor?.kind || null, fan: !!v.fan, node: v.out })); },
  };
}
