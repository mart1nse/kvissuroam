// Engine sound configs for the synthesiser in public/engine-worklet.js, one per combustion car.
//
// order:   firing order (cylinder numbers); the events are spread evenly over the 720 degree cycle.
// banks:   exhaust bank (0 or 1) of cylinders 1..n.
// pipes:   one per bank: len (m, sets the pipe resonance), fb (reflection, negative = open end), damp.
// res:     silencer / body resonances [Hz, Q, gain]; dry is the unfiltered share.
// lp0, lpRpm, lpLoad: tone (low-pass Hz) at idle, per 1000 rpm and at full load.
// base:    pulse strength with the throttle closed (0..1); overrun: pulse strength on a trailing throttle.
// pulseDeg: crank degrees of the exhaust blowdown pulse (shorter = harder, rawer edge).
// noise:   turbulent share of each pulse; rough / bias: cycle-to-cycle and cylinder-to-cylinder variation.
// intake:  induction roar level at intakeF Hz; tick: valvetrain / injector tick level at tickF Hz.
// drive:   saturation; gain: overall level; idleVol: share of the level left at idle.
// fireAt:  crank angle of each firing in `order`, for engines with uneven firing intervals.
// stagger: up to this many degrees of fixed offset per cylinder (unequal manifold runners).
// cylGain: pulse strength of cylinders 1..n (default 1 each): runners of unlike length deliver unlike pulses.
// smoothTop: for loud, open engines: induction roar cut off above its band, ticks fading with revs, lower
//          turbo hiss. Without it their noise turns into a sharp hiss; quieter engines keep a brighter top.
// edge:    0..1, how much sharper the front of each exhaust pulse is than its tail (loud pulses steepen in
//          the pipe); rasp: level of the buzzy upper harmonics this gives (raspF Hz and up, raspDrive).
// whistle: turbo whistle level (turbo cars), whistleF: its pitch scale (small turbos spin faster, higher).
// pops:    overrun pops per firing (much more for a moment after a downshift's blip, src/audio-shift.js);
//          crackle: the pops a car without them gets after a blip (default 0.06, none for the diesels);
//          howl, howlTeeth: level and pitch (teeth per crank turn) of the gear howl when over-revved.
// yank, yankHz: size (x the revs still to come down) and rate of the swing as an upshift's gear wrenches
//          the revs down (defaults 0.55 and 8.2 Hz; Martin 2026-11-19 found 1 too much beside the
//          softer hit); yankFirst: the size of 1st to 2nd's, x (default 1).
// lopeFast: a quicker wander of the idle (rpm); roughIdle: extra firing-to-firing roughness at idle (wild cams);
//          raspIdle: the share of the rasp left at idle (default 0.3); pulseMax: the longest a pulse lasts (s, default
//          0.004: an open race pipe's stays short, a hard bright idle); crack: an anti-lag bang's snap (default 0.9).
// limVary: s, each limiter cut heard up to this much late at its start and end (off the page's grid of frames),
//          and each with its own depth, a soft cut now and then (every other firing let through), pops and bark;
//          limGap (s): no bounce heard quicker; limLong: the share held two to three times that; limEarly (rpm): now
//          and then a cut heard up to this far under the redline. All only in the sound.
//          limLongX: [from, to] x limGap, how long a long one is held (default 1.5 to 2.5). limFall (rpm a second):
//          through a cut held on the revs heard sink at about this rate (each cut its own), at most limSag (rpm,
//          default 1600) under the redline, and climb back at limRise (default twice limFall) before the next cut.
// antilag: a rally car's anti-lag on a lift (from alsRpm, default 3000, fully 1500 above): the chance of a bang
//          per firing, the bangs coming in runs with a crack on each, the firings between them spitting; alsRattle
//          (default 1): the metallic rattle and clicking between the bangs, rattleF its pitch (Hz, default 2500).
//          The bigger bangs light a flame at the pipe (spec.exhaust.flame, smoke.js).
// revUp, blipLag: how fast the engine revs up on a downshift's blip with the clutch out (rpm a second, wide
//          open; default 30000) and how long its manifold takes to fill behind the throttle
//          (s, default 0.03): the milder engines with their heavier flywheels are not as eager to rev
//          (Martin 2026-11-20), the turbo and diesel ones slower to answer (src/audio-shift.js).
// hook, hookSwing: rpm: the tyres finding grip under power (src/audio-shift.js hookTrack): at a launch, now and then with the
//          foot down hard in 1st and as a low gear bites, the revs shudder about 11 times a second by up to hook either way
//          (the worklet), and at a launch swing by up to hookSwing about twice a second, dying out (only the sound)
// ovRough, ovNoise, ovJitter: on the overrun (throttle shut, revs well over idle) extra firing-to-firing variation, extra
//          turbulent share of each pulse and x more timing jitter, so the falling note is not a clean synth whine (default 0)
// knock:   a diesel's clatter: each firing's jolt rings the engine block at knockRes [Hz, Q, gain], after a light tap from
//          the pilot injection (pilot, its share); knockBias: how unlike the cylinders knock. Most at idle and floored
//          before the boost is there, less at full boost and high revs, none with the throttle shut over idle (no fuel)
// real:    a diesel's engine as a recording has it, beside the pipe (class Real in the worklet). By revs (`rpm`): `tone`, how loud
//          each half order of the crank is (dB, 48 of them, -99 none), and `noise`, how loud the rattle is in each of `bands` (Hz).
//          knock: how much of the rattle comes in knocks, one a firing, and what is left runs on evenly; hold, att, dec (s) a knock's
//          shape, pilot and pilotGap the light tap before it, cylLo and cylHi how hard each cylinder knocks under and over band `split`,
//          same: how much of a cylinder's knock is alike from turn to turn at idle. bind: the share of the rattle that comes back with
//          each firing at revs (free noise is heard as a hiss), alike: how much of that all cylinders share, drift: how much of it is new
//          each turn (none: a loop), short: no knock longer than this share of the way to the next. body: the block's own
//          notes [Hz, Q, dB] over all of it. rough, toneRough, wander: how unlike the knocks, the note's strength and its
//          timing (degrees) are from firing to firing. load: dB more at full boost; liftTone, liftNoise: dB less off the throttle
// climb:   firings less alike once the revs are up, the idle as it was: bias a cylinder's own strength, stagger its pulse up to so
//          many degrees late, rough and jitter (degrees) from one to the next. Without it a four's note is one clean tone
// idleUp:  the whole engine this many times as loud at idle, fading out over the 800 rpm above it (default 1): idleVol is the pipe's alone
//          and is heard all the way up
// whistleAir: the share of the turbo whistle's own rush of air, which is plain noise (default 1)
// firstRise: rpm a second: in 1st gear the revs are heard climbing at most this fast, so spinning tyres wind the
//          engine up to its limiter instead of putting it there at once (src/audio-shift.js heardFirst; only the sound)

export const ENGINE_SOUNDS = {
  // Mercedes M103.942: 2.6 litre SOHC 12-valve straight six, firing order 1-5-3-6-2-4, Bosch KE-Jetronic.
  // Two cast 3-into-1 manifolds (cylinders 1-3 and 4-6) that join into one pipe and big silencers:
  // a smooth, hushed and even hum with a silky rise to a turbine-like note near the redline.
  w201: {
    revUp: 22000, blipLag: 0.035,
    seed: 201, order: [1, 5, 3, 6, 2, 4], banks: [0, 0, 0, 1, 1, 1],
    pipes: [{ len: 1.6, fb: -0.42, damp: 0.45 }, { len: 1.66, fb: -0.42, damp: 0.45 }],
    res: [[95, 1.4, 0.7], [205, 2.2, 0.45], [480, 3, 0.18], [1150, 3, 0.06]], dry: 0.35,
    lp0: 260, lpRpm: 130, lpLoad: 680, hp: 26,
    base: 0.4, overrun: 0.8, pulseDeg: 40, noise: 0.08, rough: 0.035, bias: 0.025,
    intake: 0.26, intakeF: 420, intakeQ: 1.4, tick: 0.012, tickF: 3800,
    jitter: 0.8, lope: 6, drive: 1.6, gain: 0.9, idleVol: 0.3,
    // (more growl under load, so it breaks through, Martin 2026-11-20: the edge and rasp up, driven harder,
    // and a little more of the top let out when it pulls)
    edge: 0.36, rasp: 0.22,
  },
  // VW AFN: 1.9 litre 8-valve TDI four, 1-3-4-2, direct injection with a variable-vane turbo. A hard,
  // knocking diesel clatter at idle (the injectors and the combustion itself), a gruff low drone under load
  // and almost nothing above 4000; the turbo whistles and the tired silencer lets plenty through.
  // Its engine is measured off a real one since 31 Dec 2026 (`real`, from Martin's recording; the pipe above it keeps the low
  // end, which such a recording has cut). What he said of the drafts, so it stays: the idle is to be heard, louder than a petrol
  // car's; no white noise as the revs climb (`bind`, `whistleAir`, `hiss`); its note not too even, or it is digital (`climb`,
  // `drift`); and less rattle the higher it revs (the noise rows are 1 to 5.5 dB under the recording from 1500 rpm up).
  passat: {
    revUp: 13000, blipLag: 0.05,
    crackle: 0,               // (a diesel: nothing to light in the exhaust)
    seed: 19, order: [1, 3, 4, 2], banks: [0, 0, 0, 0],
    pipes: [{ len: 1.7, fb: -0.4, damp: 0.5 }],
    res: [[85, 1.4, 0.65], [190, 2, 0.5], [420, 2.5, 0.22], [1300, 3, 0.1]], dry: 0.45,
    lp0: 210, lpRpm: 70, lpLoad: 420, hp: 28,
    base: 0.66, overrun: 0.8, pulseDeg: 22, noise: 0.06, rough: 0.05, bias: 0.05,
    intake: 0.18, intakeF: 520, intakeQ: 1.3, tick: 0,
    jitter: 0.6, lope: 5, drive: 1.9, gain: 0.8, idleVol: 0.54, idleUp: 1.5,
    edge: 0.2, rasp: 0.08,
    turbo: true, turboMuffle: 130, hiss: 0.018, whistle: 0.55, whistleF: 1.15, whistleAir: 0.35,
    climb: { bias: 0.12, stagger: 7, rough: 0.18, jitter: 3 },
    real: {
      seed: 107, q: 1.25, top: 9500, low: 330, split: 4, load: 1, liftTone: 6, liftNoise: 9,
      hold: 0.0065, att: 0.0008, dec: 0.004, pilotGap: 0, pilot: 0, peak: 2.4,
      cylLo: [0.95, 1.25, 1, 0.85], cylHi: [1.15, 0.9, 1.2, 0.8],
      body: [[315, 3, -7], [445, 8, 4], [690, 6, 4], [940, 6, -3], [1300, 3, 2], [2250, 4, -2], [2800, 6, 3], [9000, 3, -4]],
      rpm: [830, 1500, 2100, 2800, 3500, 4200],
      knock: [0.7, 0.27, 0.256, 0.225, 0.196, 0.175], bind: [0, 0.5, 0.82, 0.92, 0.92, 0.92], bindLow: 0.65, alike: 0.55, drift: 0.3, short: 0.4,
      rough: [0.2, 0.35, 0.35, 0.35, 0.35, 0.35], toneRough: [0.14, 0.3, 0.3, 0.3, 0.3, 0.3], wander: [1.5, 3.5, 3.5, 3.5, 3.5, 3.5],
      bands: [200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500],
      same: [0.6, 0.5, 0.4, 0.2, 0.1, 0, 0, 0, 0, 0],
      noise: [
        [-16.5, -18.8, -29.2, -25.2, -37.5, -39.7, -43.6, -58.2, -57.8, -53],
        [-46.9, -25.8, -18.5, -16.6, -29.3, -46.3, -53.2, -63.6, -55.6, -53.8],
        [-30.3, -25.9, -20.9, -19.3, -32.7, -50.7, -57.6, -73.2, -64.8, -60.3],
        [-29.9, -27.4, -21.5, -28.2, -36.1, -46.2, -51.9, -69.4, -65.5, -59.7],
        [-13.7, -24.4, -30.8, -30.3, -33.3, -40.7, -47.2, -63.4, -63.4, -59],
        [-36.5, -27.2, -32.4, -29.5, -34, -41.5, -46.7, -61.9, -62.2, -58.7],
      ],
      tone: [
        [-99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99,
          -70, -65, -45, -55, -55, -61, -99, -47, -53, -59, -99, -99, -69, -99, -55, -51, -71, -99, -57, -46, -59, -52, -50, -52],
        [-99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99,
          -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -58, -61, -99, -59, -60, -99, -99, -99, -58, -99, -44, -99],
        [-99, -99, -99, -99, -99, -99, -99, -99, -47, -49, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -56, -99, -99,
          -99, -99, -99, -99, -99, -99, -99, -99, -51, -55, -99, -58, -55, -57, -55, -99, -99, -51, -99, -99, -99, -99, -99, -99],
        [-99, -99, -99, -99, -60, -99, -38, -99, -48, -43, -99, -99, -99, -99, -99, -99, -99, -51, -99, -99, -99, -99, -99, -44,
          -99, -99, -99, -60, -99, -53, -99, -99, -99, -99, -99, -49, -53, -46, -55, -41, -99, -57, -52, -57, -99, -58, -99, -57],
        [-99, -99, -99, -99, -49, -44, -42, -99, -99, -49, -99, -99, -99, -48, -46, -99, -46, -41, -42, -99, -44, -48, -41, -37,
          -46, -99, -99, -44, -99, -99, -99, -99, -50, -42, -44, -35, -48, -42, -45, -36, -51, -59, -99, -48, -99, -99, -53, -40],
        [-99, -99, -44, -99, -39, -35, -38, -99, -37, -99, -99, -99, -49, -39, -40, -99, -39, -35, -44, -99, -43, -45, -41, -53,
          -40, -52, -43, -99, -49, -44, -46, -35, -52, -43, -43, -37, -45, -99, -36, -45, -52, -47, -52, -47, -43, -53, -54, -43],
      ],
    },
  },
  // BMW M57D30TU (530d, E61): 3.0 litre 24-valve straight-six diesel, 1-5-3-6-2-4, second-generation common rail with a
  // pilot injection that takes the worst out of the knock, one variable-vane turbo behind a single manifold, one big
  // silencer and twin tips. Three firings to a turn: a low drone that hardens into a deep growl under load, a soft
  // clatter from the block over it, a thin whistle as the boost comes, done by 4500.
  // Its engine is measured off a real one since 31 Dec 2026, as the Passat's above (`real`; Martin: "emulate the game engine sounds as
  // closely as possible to the clips"): the light tap of the pilot injection before each knock at idle, the strong order 4.5 as
  // it pulls. The whistle and the turbo's own air are down again, as that air was most of a hiss he heard when the revs climbed.
  e61: {
    revUp: 15000, blipLag: 0.05,
    crackle: 0,               // (a diesel: nothing to light in the exhaust)
    seed: 57, order: [1, 5, 3, 6, 2, 4], banks: [0, 0, 0, 0, 0, 0], stagger: 4,
    pipes: [{ len: 1.85, fb: -0.42, damp: 0.5 }],
    res: [[78, 1.3, 0.75], [165, 2, 0.55], [370, 1.8, 0.36], [980, 3, 0.1]], dry: 0.4,
    lp0: 230, lpRpm: 70, lpLoad: 430, hp: 26,
    base: 0.62, overrun: 0.8, pulseDeg: 25, noise: 0.06, rough: 0.05, bias: 0.07,
    intake: 0.2, intakeF: 460, intakeQ: 1.3, tick: 0,
    jitter: 0.5, lope: 4, drive: 1.9, gain: 0.85, idleVol: 0.5, idleUp: 1.2,
    edge: 0.32, rasp: 0.1,
    turbo: true, turboMuffle: 120, hiss: 0.012, whistle: 0.44, whistleF: 1, whistleAir: 0.3,
    real: {
      seed: 103, q: 1.25, top: 8500, low: 180, split: 5, load: 1, liftTone: 6, liftNoise: 8,
      hold: 0.0045, att: 0.0007, dec: 0.0035, pilotGap: 0.004, pilot: 0.45, peak: 2.2,
      cylLo: [1.25, 0.9, 1.15, 0.7, 1.2, 0.8], cylHi: [1.2, 1.05, 0.85, 0.9, 0.8, 1.2],
      body: [[530, 6, 3], [1000, 2.5, -5], [1500, 9, 6], [2150, 4, 3], [3250, 8, 2]],
      rpm: [680, 1500, 1950, 2550, 3200, 3850],
      knock: [0.6, 0.3, 0.32, 0.3, 0.28, 0.25], bind: [0, 0.45, 0.76, 0.86, 0.88, 0.88], alike: 0.55, short: 0.4,
      rough: 0.2, toneRough: 0.14, wander: 1.5,
      bands: [200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500],
      same: [0.4, 0.3, 0.15, 0.05, 0, 0, 0, 0, 0, 0],
      noise: [
        [-7.4, -24.9, -28.6, -35.1, -36.6, -36.4, -39.3, -40.6, -50.5, -51.2],
        [-7.6, -20.7, -36.4, -30.2, -28.2, -24.3, -43.3, -50.7, -53.7, -49.7],
        [-4.7, -28.2, -44.8, -33.4, -32.8, -31.2, -47.4, -57.3, -59.1, -51],
        [-4.6, -16.1, -40.9, -33.6, -36.4, -37.8, -49.2, -60.8, -62.1, -49.8],
        [0.8, -17.1, -28.3, -21.5, -33.6, -42.9, -48.6, -64.4, -65.7, -55.9],
        [-3.7, -14.1, -26.4, -20.6, -35.2, -42.2, -45.1, -62.1, -63.2, -56.6],
      ],
      tone: [
        [-99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -99, -50, -99, -60, -99, -55, -59, -60, -99,
          -58, -57, -99, -99, -99, -57, -46, -66, -45, -63, -49, -46, -61, -99, -42, -41, -63, -99, -54, -99, -99, -64, -99, -52],
        [-99, -99, -99, -99, -99, -99, -99, -47, -30, -39, -99, -99, -99, -99, -30, -99, -45, -99, -48, -99, -99, -99, -99, -99,
          -99, -99, -99, -99, -99, -99, -99, -62, -99, -99, -99, -99, -60, -63, -99, -99, -67, -99, -99, -99, -99, -99, -99, -99],
        [-99, -99, -99, -99, -99, -99, -99, -45, -26, -42, -47, -99, -50, -38, -24, -58, -67, -99, -63, -99, -99, -99, -99, -99,
          -99, -56, -99, -99, -65, -99, -99, -52, -99, -99, -99, -99, -49, -61, -99, -55, -99, -99, -99, -53, -99, -99, -99, -99],
        [-99, -99, -99, -99, -41, -99, -99, -36, -20, -42, -48, -99, -99, -44, -38, -99, -99, -99, -99, -38, -99, -99, -99, -99,
          -99, -45, -99, -99, -99, -99, -63, -46, -99, -55, -99, -99, -99, -50, -99, -55, -99, -99, -99, -48, -99, -99, -99, -43],
        [-99, -99, -99, -35, -99, -99, -99, -32, -23, -45, -51, -99, -53, -56, -99, -99, -99, -99, -50, -99, -99, -99, -48, -99,
          -99, -53, -99, -99, -99, -99, -99, -44, -99, -99, -99, -99, -99, -99, -57, -41, -99, -99, -99, -99, -99, -99, -99, -49],
        [-99, -99, -31, -32, -49, -99, -99, -31, -25, -99, -99, -99, -45, -99, -32, -99, -55, -99, -53, -38, -99, -99, -99, -99,
          -99, -48, -99, -99, -99, -99, -99, -46, -99, -99, -45, -54, -99, -47, -50, -42, -99, -51, -99, -61, -45, -59, -58, -42],
      ],
    },
  },
  // Honda R20A2: 2.0 SOHC 16-valve i-VTEC four, 1-3-4-2, 4-2-1 manifold (1+4, 2+3), quiet SUV silencing.
  crv: {
    revUp: 20000, blipLag: 0.035,
    seed: 7, order: [1, 3, 4, 2], banks: [0, 1, 1, 0],
    pipes: [{ len: 1.25, fb: -0.38, damp: 0.5 }, { len: 1.25, fb: -0.38, damp: 0.5 }],
    res: [[120, 1.5, 0.55], [260, 2.4, 0.35], [640, 3, 0.16]], dry: 0.4,
    lp0: 300, lpRpm: 140, lpLoad: 650, hp: 32,
    base: 0.4, overrun: 0.8, pulseDeg: 36, noise: 0.12, rough: 0.05, bias: 0.04,
    intake: 0.3, intakeF: 620, intakeQ: 1.3, tick: 0.016, tickF: 4200,
    jitter: 1.2, lope: 8, drive: 1.5, gain: 0.72, idleVol: 0.3,
    edge: 0.3, rasp: 0.15,
  },
  // Toyota M20A-FKS Dynamic Force: 2.0 DOHC four, 1-3-4-2, D-4S port + direct injection (the dry
  // injector tick), long-stroke and quiet, with a flat drone under load.
  rav4: {
    revUp: 20000, blipLag: 0.035,
    seed: 4, order: [1, 3, 4, 2], banks: [0, 1, 1, 0],
    pipes: [{ len: 1.35, fb: -0.36, damp: 0.5 }, { len: 1.35, fb: -0.36, damp: 0.5 }],
    res: [[110, 1.6, 0.6], [240, 2.6, 0.38], [700, 3, 0.12]], dry: 0.38,
    lp0: 290, lpRpm: 120, lpLoad: 560, hp: 32,
    base: 0.4, overrun: 0.8, pulseDeg: 38, noise: 0.11, rough: 0.045, bias: 0.035,
    intake: 0.22, intakeF: 560, intakeQ: 1.5, tick: 0.03, tickF: 5200,
    jitter: 1.0, lope: 7, drive: 1.45, gain: 0.7, idleVol: 0.3,
    edge: 0.25, rasp: 0.12,
  },
  // Mazda PE-VPS Skyactiv-G 2.0: DOHC direct-injection four, 1-3-4-2, 4-2-1 header; a slightly
  // eager, raspy four with a light injector tick.
  mazda6: {
    revUp: 22000, blipLag: 0.035,
    seed: 6, order: [1, 3, 4, 2], banks: [0, 1, 1, 0],
    pipes: [{ len: 1.45, fb: -0.45, damp: 0.42 }, { len: 1.45, fb: -0.45, damp: 0.42 }],
    res: [[125, 1.5, 0.55], [300, 2.2, 0.4], [820, 3, 0.16]], dry: 0.4,
    lp0: 320, lpRpm: 160, lpLoad: 760, hp: 32,
    base: 0.4, overrun: 0.8, pulseDeg: 34, noise: 0.13, rough: 0.05, bias: 0.04,
    intake: 0.3, intakeF: 700, intakeQ: 1.3, tick: 0.024, tickF: 5000,
    jitter: 1.0, lope: 7, drive: 1.6, gain: 0.74, idleVol: 0.3,
    edge: 0.35, rasp: 0.2,
  },
  // Ferrari F120A: 2.9 litre 90 degree V8 with a flat-plane crank, DOHC 32 valves, two IHI turbos.
  // Firing order 1-5-3-7-4-8-2-6 alternates banks, so each bank is an even-firing four: no V8 burble,
  // a hard, raw, metallic rasp. The turbines soften the exhaust note, the engine itself is loud and
  // clattery (no sound deadening at all), and it cracks and pops on the overrun.
  f40: {
    revUp: 40000, blipLag: 0.025,
    seed: 40, order: [1, 5, 3, 7, 4, 8, 2, 6], banks: [0, 0, 0, 0, 1, 1, 1, 1],
    pipes: [{ len: 0.94, fb: -0.55, damp: 0.6 }, { len: 0.99, fb: -0.55, damp: 0.6 }],
    res: [[150, 1.2, 0.5], [340, 1.6, 0.45], [760, 2, 0.32], [1600, 2.5, 0.14]], dry: 0.55,
    lp0: 700, lpRpm: 300, lpLoad: 2200, hp: 30,
    base: 0.4, overrun: 0.8, pulseDeg: 26, noise: 0.2, rough: 0.09, bias: 0.07,
    intake: 0.55, intakeF: 950, intakeQ: 1.1, tick: 0.06, tickF: 3000,
    jitter: 2.0, lope: 14, drive: 2.4, gain: 0.85, idleVol: 0.32,
    edge: 0.5, rasp: 0.4,
    turbo: true, turboMuffle: 350, hiss: 0.03, pops: 0.05, smoothTop: true, whistle: 1.4, whistleF: 0.95,
  },
  // Porsche Carrera GT: 5.7 litre 68 degree V10 born as a Le Mans racing engine, firing order
  // 1-6-5-10-2-7-3-8-4-9. Each crankpin carries one cylinder of each bank, so the firing intervals alternate
  // 68 and 76 degrees; each bank is an even-firing five with its own exhaust. Dry sump, tiny flywheel and
  // almost no silencing: a clean, hard, very high wail with a loud induction howl right behind the seats.
  cgt: {
    revUp: 48000, blipLag: 0.015,
    firstRise: 9000,              // (floored in 1st it was on the limiter in under half a second, Martin 2026-11-29)
    yankHz: 6.6,                  // (a slower struggle than the others', Martin 2026-11-19)
    yankFirst: 0.75,              // (and 1st to 2nd still wobbled: a touch smaller, Martin 2026-11-20)
    seed: 980, order: [1, 6, 5, 10, 2, 7, 3, 8, 4, 9], banks: [0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
    fireAt: [0, 68, 144, 212, 288, 356, 432, 500, 576, 644],
    pipes: [{ len: 0.74, fb: -0.52, damp: 0.66 }, { len: 0.78, fb: -0.52, damp: 0.66 }],
    res: [[210, 1.2, 0.38], [520, 1.6, 0.46], [1150, 2, 0.4], [2300, 2.4, 0.22]], dry: 0.6,
    lp0: 900, lpRpm: 360, lpLoad: 2500, hp: 38,
    base: 0.4, overrun: 0.75, pulseDeg: 22, noise: 0.11, rough: 0.05, bias: 0.04,
    intake: 0.6, intakeF: 1150, intakeQ: 1.2, tick: 0.05, tickF: 3400,
    jitter: 1.0, lope: 12, drive: 2.0, gain: 0.85, idleVol: 0.3,
    edge: 0.6, rasp: 0.55,
    pops: 0.02, smoothTop: true,
  },
  // Lamborghini L535: 6.2 litre 60 degree V12, firing order 1-7-4-10-2-8-6-12-3-9-5-11 (1-6 the right bank, 7-12 the
  // left), a firing every 60 degrees, each bank an even six with its own manifold into a silencer either side of the
  // gearbox and out through the two pipes in the middle. Martin's two clips are SVs on an IPE straight-through system
  // (measured: the firing tone climbs from about 230 Hz to 740, so the pulls run up to about 7400 rpm, the mids carrying
  // most of it, the top 4 to 10 kHz 12 to 15 dB under them on full song, a low growl as it idles off at about 85 Hz):
  // the 2001 car is the same engine family with the factory silencers, so the same smooth, dense wail, a deeper
  // body under it, less rasp and fewer pops than the SV's open pipes.
  murcielago: {
    revUp: 36000, blipLag: 0.025,
    firstRise: 11000,             // (floored in 1st the revs are heard winding up, not slammed onto the limiter)
    // Martin 2026-12-05: "add some of the raw and mechanical sound changes you did for the lfa" (#1430, #1440): each
    // cylinder's pulse a few degrees off the even beat (stagger) and the cylinders and firings more unlike (bias), the
    // banks a tenth apart in strength (cylGain), for the ladder of fainter notes between
    // the firing order's own and each bank's half order under it; the low resonance up, rougher, more rasp between 2
    // and 4 kHz under load with its fizz above 5 kHz held back, the ticks down.
    seed: 535, order: [1, 7, 4, 10, 2, 8, 6, 12, 3, 9, 5, 11], banks: [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1], stagger: 6,
    cylGain: [1.05, 1.05, 1.05, 1.05, 1.05, 1.05, 0.95, 0.95, 0.95, 0.95, 0.95, 0.95],
    pipes: [{ len: 0.98, fb: -0.5, damp: 0.6 }, { len: 1.03, fb: -0.5, damp: 0.6 }],
    res: [[120, 1.2, 0.64], [330, 1.5, 0.5], [740, 1.9, 0.4], [1500, 2.4, 0.18]], dry: 0.55,
    lp0: 620, lpRpm: 320, lpLoad: 2700, hp: 28,
    base: 0.4, overrun: 0.8, pulseDeg: 24, noise: 0.1, rough: 0.1, bias: 0.12,
    intake: 0.58, intakeF: 900, intakeQ: 1.2, tick: 0.02, tickF: 3300,
    jitter: 1.0, lope: 9, drive: 2.1, gain: 0.85, idleVol: 0.32,
    edge: 0.55, rasp: 0.7, raspF: 1900, raspTop: 5200,
    pops: 0.03, smoothTop: true,
  },
  // Lexus LFA, 1LR-GUE: 4.8 litre 72 degree V10 built with Yamaha, whose musical instrument people tuned the
  // intake's surge tank and the exhaust by ear. Even firing every 72 degrees (1-6-5-10-2-7-3-8-4-9), equal-length
  // manifolds into a titanium silencer and three tailpipes: nearly all of the sound sits on the firing order and
  // its octaves, with next to nothing between them, a clean wail more than a growl (the recording Martin sent,
  // two pulls to about 8000 rpm: the half orders 15 to 25 dB under the firing order, its octave about 11 dB
  // under, most of the energy between 200 and 1000 Hz). Idle to 9000 in 0.6 s: it revs and lets go at once.
  lfa: {
    revUp: 62000, blipLag: 0.011,
    // (as the Carrera GT: floored in 1st the revs are heard winding up, not at the limiter at once; 9000 at first, then
    // Martin 2026-12-05: "a bit slower rev up on lfa in first gear when flooring it with wheelspin")
    firstRise: 7200,
    // Martin 2026-12-05, after the first version (a clean wail, nearly all of it on the firing order): "less tinny
    // and sharp in the lower ranges (audible when revs come down to lower revs especially) and ... more robust and
    // raw". The banks a tenth apart in strength (cylGain) and their pipes further apart: each bank's own note, half
    // the firing order, now 9 to 16 dB under it as in his recording (it was 30 under), which is the body under the
    // wail at low revs. More drive: the quiet parts (a lift, part throttle) come up and the overrun's pops stand
    // less sharply over them. A low resonance, wider pulses, a darker closed throttle, the ticks down; rougher,
    // with more rasp between 2 and 4 kHz under load and its fizz above 5 kHz held back.
    // Martin 2026-12-05, later: "try to find a bit of the mechanical engine note from undernesath the high whining".
    // In his recording a ladder of fainter notes stands between the firing order's own, one at every half turn of
    // the crank (each cylinder a little unlike the next), 12 to 21 dB under the firing order; the synth's ten
    // cylinders were alike but for their bank, so it had almost nothing there (30 under): a pure tone, a whine.
    // stagger: each cylinder's pulse a few degrees off the even beat, as ten runners of ten lengths; the cylinders
    // and their firings a little more unlike; the banks a touch further apart and the low resonance up, for the
    // notes under the firing order. The ladder is now 12 to 21 dB under it; the noise setting is untouched (the
    // floor between the notes rose 1 to 3 dB, from the firings being more unlike).
    seed: 4805, order: [1, 6, 5, 10, 2, 7, 3, 8, 4, 9], banks: [0, 0, 0, 0, 0, 1, 1, 1, 1, 1], stagger: 7,
    cylGain: [1.13, 1.13, 1.13, 1.13, 1.13, 0.87, 0.87, 0.87, 0.87, 0.87],
    pipes: [{ len: 0.54, fb: -0.34, damp: 0.72 }, { len: 0.58, fb: -0.34, damp: 0.72 }],
    // (Martin 2026-12-06: "add a bit of meatiness ... bringing a touch up the lower mids and lows": the two low resonances
    // stronger, a third between them and the upper one moved down a little. About 3 dB more from 40 to 500 Hz, 1 to 2 dB
    // more round the firing order at 500 to 1000 Hz and the same above 1000 Hz; the ladder of notes under the firing
    // order as it was, so it is no droning.)
    res: [[135, 1.1, 0.85], [200, 1.0, 0.4], [320, 1.3, 0.75], [600, 1.6, 0.5], [1300, 1.8, 0.45], [2600, 2.4, 0.12]], dry: 0.55,
    lp0: 800, lpRpm: 380, lpLoad: 2300, hp: 32,
    base: 0.44, overrun: 0.8, pulseDeg: 21, noise: 0.1, rough: 0.12, bias: 0.14,
    intake: 0.55, intakeF: 1250, intakeQ: 1.5, tick: 0.015, tickF: 3000,
    jitter: 0.5, lope: 8, drive: 1.7, gain: 0.88, idleVol: 0.3,
    edge: 0.5, rasp: 0.8, raspF: 1900, raspTop: 5200,
    pops: 0.015, smoothTop: true,
    // (on the limiter with the tyres spinning, Martin 2026-12-05: "make the limiter bounces some a bit more longer or
    // lower to the range or birng more variety to the olength etc of the bounces". They were all much alike, a cut of
    // 30 to 80 ms and the revs 400 to 570 under the redline. Now each its own: about a third are held longer, up to
    // 0.19 s, the revs sinking meanwhile as far as 1600 under the redline and climbing back before the next, and now
    // and then one comes a little early. Only the sound: the car's own limiter and its needle are as they were.)
    limVary: 0.012, limGap: 0.08, limLong: 0.35, limLongX: [0.8, 2.4], limEarly: 250, limFall: 6500, limRise: 12000,
  },
  // Porsche 911 GT3 RS (992), MA1.75/9A1 family: 4.0 litre flat six, firing order 1-6-2-4-3-5 (1-3 one bank, 4-6 the
  // other), a firing every 120 degrees; six individual throttle bodies with the intake's howl right behind the cabin,
  // equal-length headers into a light silencer and two big tips in the middle. Revs to 9000: the metallic, rasping
  // shriek of the race-derived sixes, a hard mechanical edge under it (valvetrain, gears), barely any burble.
  gt3rs: {
    revUp: 56000, blipLag: 0.012,
    firstRise: 8000,              // (floored in 1st the revs are heard winding up, not slammed onto the limiter)
    seed: 9922, order: [1, 6, 2, 4, 3, 5], banks: [0, 0, 0, 1, 1, 1], stagger: 5,
    cylGain: [1.06, 1.06, 1.06, 0.94, 0.94, 0.94],
    pipes: [{ len: 0.62, fb: -0.4, damp: 0.66 }, { len: 0.66, fb: -0.4, damp: 0.66 }],
    res: [[150, 1.2, 0.5], [380, 1.5, 0.5], [900, 1.8, 0.48], [1900, 2.2, 0.3], [3400, 2.6, 0.12]], dry: 0.55,
    lp0: 850, lpRpm: 420, lpLoad: 2600, hp: 34,
    base: 0.42, overrun: 0.8, pulseDeg: 20, noise: 0.11, rough: 0.1, bias: 0.1,
    intake: 0.75, intakeF: 1500, intakeQ: 1.3, tick: 0.03, tickF: 3600,
    jitter: 0.6, lope: 9, drive: 1.9, gain: 0.86, idleVol: 0.3,
    edge: 0.6, rasp: 0.85, raspF: 2100, raspTop: 5600,
    pops: 0.02, smoothTop: true,
    limVary: 0.012, limGap: 0.08, limLong: 0.3, limLongX: [0.8, 2.2], limEarly: 250, limFall: 6500, limRise: 12000,
    // (off the throttle, revs falling, it was a clean whine, a stack of pure lines with nothing between them, Martin
    // 2026-12-06: "when revs are dropping the slightly not quite real sounding whine": on the overrun the firings come out
    // unlike each other, airier and less on the beat, a little stronger so the note does not sink as much)
    overrun: 0.92, ovRough: 0.35, ovNoise: 0.35, ovJitter: 4,
  },
  // Audi 3B: 2.2 litre DOHC 20-valve inline five with a KKK K24 turbo, firing order 1-2-4-5-3. Five pulses
  // every two turns through one manifold and one turbine: the off-beat, warbling five-cylinder howl of the
  // quattro rally cars, rounded off by the turbo.
  audi200: {
    revUp: 26000, blipLag: 0.04,
    seed: 44, order: [1, 2, 4, 5, 3], banks: [0, 0, 0, 0, 0], stagger: 8,
    pipes: [{ len: 1.5, fb: -0.44, damp: 0.46 }],
    res: [[105, 1.4, 0.62], [235, 2.2, 0.5], [560, 2.6, 0.32], [1250, 3, 0.1]], dry: 0.4,
    lp0: 300, lpRpm: 165, lpLoad: 1000, hp: 30,
    base: 0.4, overrun: 0.8, pulseDeg: 34, noise: 0.1, rough: 0.05, bias: 0.205,
    intake: 0.34, intakeF: 600, intakeQ: 1.3, tick: 0.02, tickF: 4200,
    jitter: 1.2, lope: 9, drive: 2.0, gain: 0.95, idleVol: 0.3,
    // (the five-cylinder warble more to the fore, Martin 2026-11-20: the cylinders a little more unlike
    // each other and further off the even beat, halfway between the first values (0.16, 7) and the next
    // (0.25, 9, a tad too uneven); more edge and rasp, driven harder and a touch brighter)
    edge: 0.55, rasp: 0.5,
    turbo: true, turboMuffle: 170, hiss: 0.02, whistle: 0.5, whistleF: 1.1,
  },
  // Subaru EJ22G: 2.2 litre DOHC 16-valve flat four with one IHI turbo, firing order 1-3-2-4. Cylinders 1 and 3
  // lie on the right, 2 and 4 on the left, and the cast manifold's runners are of unequal length: the right
  // bank's pulses reach the turbine together and early, the left bank's come the long way round, late and
  // softened. So instead of four even beats a turn you hear them in pairs, strong-strong-weak-weak, once every
  // two turns: the off-beat boxer burble, deep and lumpy at idle, a hard flat drone with a rasp on top as it
  // pulls, the turbo whistling over it.
  impreza: {
    revUp: 30000, blipLag: 0.035,
    seed: 22, order: [1, 3, 2, 4], banks: [0, 1, 0, 1],
    fireAt: [0, 180, 374, 554], cylGain: [1.2, 0.74, 1.2, 0.74], stagger: 3,
    pipes: [{ len: 0.78, fb: -0.5, damp: 0.5 }, { len: 1.34, fb: -0.44, damp: 0.56 }],
    res: [[88, 1.5, 0.7], [176, 2.0, 0.55], [410, 2.4, 0.34], [980, 2.8, 0.14]], dry: 0.45,
    lp0: 330, lpRpm: 190, lpLoad: 1250, hp: 26,
    base: 0.45, overrun: 0.8, pulseDeg: 30, noise: 0.13, rough: 0.07, bias: 0.06,
    intake: 0.36, intakeF: 560, intakeQ: 1.2, tick: 0.022, tickF: 3800,
    jitter: 1.5, lope: 12, drive: 2.1, gain: 0.92, idleVol: 0.36,
    edge: 0.5, rasp: 0.42,
    turbo: true, turboMuffle: 210, hiss: 0.025, whistle: 0.8, whistleF: 1.0, pops: 0.02,
  },
  // Ford Duratec R (Cosworth) in the Focus WRC 03: 2.0 litre DOHC 16-valve straight four, firing order 1-3-4-2, one
  // Garrett TR30R behind the 34 mm restrictor, a short open rally exhaust with hardly a silencer. Even beats, so no
  // burble: a hard, buzzy, rasping drone that the turbine only partly softens, the straight-cut gears whining under it,
  // and anti-lag banging and spitting in the pipe on every lift.
  // (Martin 2026-11-27: "more robust, more free", the off-throttle clicking and rattling more pronounced: revving up
  // quicker, rougher, and the anti-lag of its own below. Then his recording of a Focus WRC 04 at Goodwood, "very loud
  // and rough idle (somewhat higher revs too)", "hardly any muffling", matched by measure: it idles at about 1820 rpm,
  // wandering 1750-1900 (the car's idle, lope, lopeFast), each firing up to 1.5 dB unlike the last (roughIdle), its idle only
  // 3 dB darker from 200 Hz to 1 kHz and 10 dB more to 1-3 kHz (lp0, pulseMax, dry, raspIdle, tick); flat out the 1-3
  // and 3-8 kHz bands sit 3.5 and 9 dB under the 200 Hz-1 kHz one (rasp, raspF, edge); a lift bangs 11-18 times a
  // second, each 16-21 dB over the rattle in the upper band (antilag, crack, pops down to leave them room))
  focus: {
    revUp: 56000, blipLag: 0.014,
    seed: 3, order: [1, 3, 4, 2], banks: [0, 0, 0, 0], stagger: 2,
    pipes: [{ len: 0.62, fb: -0.45, damp: 0.6 }],
    res: [[108, 1.2, 0.4], [250, 1.8, 0.52], [620, 2.2, 0.45], [1400, 2.6, 0.45]], dry: 1.0,
    lp0: 3000, lpRpm: 300, lpLoad: 2600, hp: 34,
    base: 0.6, overrun: 0.8, pulseDeg: 24, noise: 0.18, rough: 0.1, bias: 0.05,
    intake: 0.45, intakeF: 900, intakeQ: 1.1, tick: 0.14, tickF: 3400,
    jitter: 1.8, lope: 40, drive: 2.75, gain: 0.88, idleVol: 0.5,
    lopeFast: 20, roughIdle: 0.12, pulseMax: 0.0006,
    edge: 0.75, rasp: 0.85, raspF: 800, raspIdle: 0.9,
    turbo: true, turboMuffle: 100, hiss: 0.03, whistle: 1.0, whistleF: 1.05,
    pops: 0.04, crackle: 0.3, smoothTop: true,
    antilag: 0.03, crack: 1.4, alsRattle: 1, rattleF: 2500,
    // (each bounce off the limiter its own, none quicker than 0.11 s, now and then a long one or one a little early:
    // 1st on Majoraadi spends long there, Martin 2026-11-27)
    limVary: 0.012, limGap: 0.11, limLong: 0.12, limEarly: 180,
    // (the tyres finding grip at a launch, the foot down in 1st, a low gear biting: the revs shudder and swing, as the
    // Goodwood car's did, Martin 2026-11-30)
    hook: 280, hookSwing: 900,
  },
  // BMW S65B40: 4.0 litre 90 degree V8, cross-plane crank, firing order 1-5-4-8-7-2-6-3, eight individual
  // throttle butterflies, 8400 rpm. A cross-plane burble at low revs that hardens into a metallic, raspy
  // howl, with a sharp induction bark from the airbox.
  m3: {
    revUp: 46000, blipLag: 0.02,
    seed: 92, order: [1, 5, 4, 8, 7, 2, 6, 3], banks: [0, 0, 0, 0, 1, 1, 1, 1],
    pipes: [{ len: 0.86, fb: -0.5, damp: 0.56 }, { len: 0.91, fb: -0.5, damp: 0.56 }],
    res: [[125, 1.3, 0.56], [300, 1.8, 0.46], [700, 2.2, 0.32], [1500, 2.5, 0.15]], dry: 0.5,
    lp0: 520, lpRpm: 260, lpLoad: 1700, hp: 32,
    base: 0.4, overrun: 0.8, pulseDeg: 28, noise: 0.14, rough: 0.06, bias: 0.05,
    intake: 0.6, intakeF: 820, intakeQ: 1.2, tick: 0.03, tickF: 3600,
    jitter: 1.4, lope: 9, drive: 2.0, gain: 0.85, idleVol: 0.3,
    edge: 0.55, rasp: 0.45,
    pops: 0.015, smoothTop: true,
  },
  // Scania OC09 101: 9.3 litre straight five running on compressed natural gas, spark ignition and a
  // three-way catalyst, so none of the diesel's clatter: a deep, soft, even thrum at 600-2200 rpm through a
  // long pipe and a big silencer in the rear engine bay, the turbo whistling over it as it pulls away.
  bus: {
    revUp: 5000, blipLag: 0.07,
    crackle: 0,               // (a diesel: nothing to light in the exhaust)
    seed: 408, order: [1, 2, 4, 5, 3], banks: [0, 0, 0, 0, 0], stagger: 4,
    pipes: [{ len: 3.2, fb: -0.4, damp: 0.5 }],
    res: [[62, 1.2, 0.8], [140, 1.8, 0.55], [330, 2.4, 0.3], [780, 3, 0.08]], dry: 0.3,
    lp0: 190, lpRpm: 160, lpLoad: 420, hp: 20,
    base: 0.45, overrun: 0.7, pulseDeg: 46, noise: 0.08, rough: 0.04, bias: 0.06,
    intake: 0.25, intakeF: 380, intakeQ: 1.2, tick: 0.008, tickF: 3000,
    jitter: 0.8, lope: 5, drive: 1.4, gain: 0.95, idleVol: 0.38,
    edge: 0.15, rasp: 0.05,
    turbo: true, turboMuffle: 180, hiss: 0.015, whistle: 0.35, whistleF: 0.7,
  },
};
