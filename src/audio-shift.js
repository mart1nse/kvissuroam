// What a gear change sounds like (combustion cars only; the electric cars have one gear):
//
// - a blip on a downshift: the throttle snaps wide open for a moment while the clutch is out, the engine
//   roars with a heavy growl and the revs climb, as fast as that engine can rev, past the lower gear's,
//   round over and sink until the clutch catches them ("BWAAAP", Martin 2026-11-19: a roar, a growl;
//   2026-11-20: built like an engine revving rather than a jump to a flat top); a quick downshift by hand
//   (Z) blips harder than the automatic, and each one straight after another harder still
// - crackle: after the blip the throttle shuts on high revs, and the fuel left in the hot exhaust goes off
//   in pops and crackles for a moment (much more on the cars that already pop, the F40, Carrera GT, M3)
// - a clunk: the driveline taking up its slack as the clutch bites, harder the bigger the jump in revs
// - an upshift under power: while the clutch is out the revs only sink at the rate the flywheel lets them
//   (engine.revDrop), so when the new gear goes in they are still well above its speed and the gear has
//   to wrench them down: they are yanked down past it and swing back a couple of times as the driveline
//   winds up and springs back (Martin 2026-11-19: "a short rev struggle"), the engine barks through it
//   (the first firings after the ignition cut, harder and raspier), a deep thunk goes through the
//   driveline, the tyres chirp on a hard one, and the body kicks back and shudders (car.bite in physics.js)
// - over-rev: shifted down by hand too far (src/cars/physics.js lets Z drop up to two gears past the
//   redline), the engine is dragged over its limit by the wheels: it screams a little past the redline,
//   rough and misfiring (valve float), with the straight-cut gears howling under it
//
// The blip, crackle, bark, yank and over-rev are played by the engine synthesiser (public/engine-worklet.js:
// its blip, crackle, bark, yank and over inputs); the clunks and the chirp are short sounds of their own.

import { ENGINE_SOUNDS } from './engine-sounds.js';

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const CUT_HEARD = 0.1;     // s: how long an upshift's ignition cut is heard
const BITE_HEARD = 0.12;   // s: when an upshift's gear is heard going in, however long the change takes
const KICK = 0.7;          // how hard an upshift hits: its bark, thunk and chirp (Martin 2026-11-19: a bit
                           // less, in balance with the rev struggle)
// 1st to 2nd has the biggest jump in revs by far (about a third of the redline, twice 2nd to 3rd's), and
// its long, wide swing sounded wobbly (Martin 2026-11-19): it hits harder, and the swing is smaller,
// faster and over sooner (yankTight in public/engine-worklet.js), so the gear snaps in (Martin 2026-11-20:
// the swing 30 % smaller again, 0.6 -> 0.42)
const FIRST_KICK = 1.35, FIRST_YANK = 0.42;
const STAB = 0.03;         // s: the shortest a downshift's blip holds the throttle open
const ROAR_RING = 0.15;    // s: how long the blip's roar rings on as the throttle shuts
const KICK_AGAIN = 1;      // s: an automatic upshift into the gear just kicked into is not kicked again this
                           // soon (Martin 2026-11-20: 1>2 sometimes sounded like two upshifts)

// The revs heard climbing in 1st gear (engine sounds' firstRise, rpm a second; Martin 29 Nov, of the Carrera GT:
// rolling in first and floored, "flooring it instantly puts it to the limiter. just a tad slower only audio wise and
// only in 1st gear"). Its tyres spin up and the revs reach the limiter in under half a second; the sound takes them at
// most `rise` rpm a second faster, rounding off over the last of it (FIRST_ROUND s), so they are heard on the limiter
// about twice as late. Falling they follow at once, and in any other gear they are as the engine has them. How the car
// drives (and the needle) is not touched. (src/audio-motor.js heardSpin does the same for the Rocket's wheelspin.)
// Once heard on the limiter they follow its bounces as they are (`free`) until they sink FIRST_FREE rpm under it.
const FIRST_ROUND = 0.08;
const FIRST_CAUGHT = 250;  // rpm: heard this close to the engine's revs, the limiter's cuts are heard again
const FIRST_FREE = 1500;
export function heardFirst() {
  let heard = 0, last = -1, free = false;
  // (t: the sound's clock, s; rpm: the engine's revs; rise: rpm a second, 0 or undefined: as they are; redline: rpm)
  return (t, rpm, rise, redline) => {
    const dt = last < 0 ? 0 : Math.min(0.1, Math.max(0, t - last));
    if (rpm < redline - FIRST_FREE || !rise) free = false;
    if (last < 0 || !rise || free || rpm <= heard) heard = rpm;
    else heard += Math.min(rise * dt, (rpm - heard) * (1 - Math.exp(-dt / FIRST_ROUND)));
    if (rise && rpm - heard < 50 && rpm > redline - 800) free = true;
    last = t;
    return heard;
  };
}

// The tyres finding grip under power (engine sounds' hook and hookSwing, rpm; Martin 2026-11-30, from a Focus RS WRC 04 at
// Goodwood: "the car is finding traction in an interesting way which pulsates the revs a bit"). Measured there: as the
// clutch drops at a launch the revs flare about 1400 rpm in 0.1 s, bog 2600 under that by 0.33 s, flare again by 0.55 s
// and sag as the tyres take hold (a swing of about 2.3 a second, dying out in a second), and through it, and for a moment
// whenever the foot goes down hard in 1st or a low gear bites under power, they shudder 11 times a second (the worklet's
// hook). It comes now and then, not every time. Only the sound: how the car drives is not touched.
const HOOK_HZ = 2.3, HOOK_DIE = 0.45;   // the launch swing: how fast, and how soon it dies (s)
const SLAM_SPIN = 0.4;
const HOOK_UP = [0.62, 0.52, 0.42, 0.33, 0.25];   // the chance of a shudder as 2nd, 3rd, 4th, 5th, 6th bites
function hookTrack() {
  let at = -9, dur = 0, k = 0, sw = 0, held = false, lastThr = 0, lowAt = -9, gear = 0, seen = -9, slam = false;
  // (t: s; cfg: the engine sounds; upGear: the gear an upshift just bit into (0: none this frame);
  // returns { rpm: added to the revs heard, hook: the shudder's size, rpm })
  return (car, t, cfg, upGear) => {
    if (!cfg.hook) return { rpm: 0, hook: 0 };
    const v = Math.hypot(car.vx, car.vy), thr = car.throttle || 0, R = Math.random;
    const start = (d, kk, s) => { at = t; dur = d; k = kk; sw = s; gear = car.gear; };
    // a launch: let go off the line (the grid, the stage's start) on the throttle, or the clutch dropped from a standstill
    const hold = !!car.gridHold || car.free !== undefined;
    if (held && !hold && thr > 0.5 && !car.reversing) start(0.9 + 0.4 * R(), 1, cfg.hookSwing || 0);
    held = hold;
    if (thr < 0.35) lowAt = t;
    // the foot slammed down in 1st (not straight after a launch's) from rest, or rolling once the tyres break loose and
    // the revs hang there struggling (within SLAM_SPIN s of the slam: car.spin over 0.5); a pull that only winds the revs up
    // steadily (rolling at 30 on paving) has none (Martin 2026-11-30: "best on these hard slams where it wants to stay at
    // the rev range for a bit and struggle out of it"). Now and then.
    if (thr > 0.85 && lastThr <= 0.85 && t - lowAt < 0.4 && car.gear === 1 && !car.reversing && !hold && v < 20 && t - at > dur && t - seen > 1.5) { seen = t; slam = true; }
    if (slam && (thr < 0.85 || car.gear !== 1 || t - seen > SLAM_SPIN)) slam = false;
    if (slam && (v < 3 || (car.spin || 0) > 0.5)) {
      slam = false;
      if (R() < 0.7) start(0.35 + 0.55 * R(), 0.75 + 0.25 * R(), (cfg.hookSwing || 0) * (v < 3 ? 0.6 : 0.25) * R());
    }
    lastThr = thr;
    // a gear biting under power: 2nd most often, each gear above a little less often, shorter and smaller (Martin
    // 2026-11-30: "increase the frequency ... from 1st to 2nd gear shift onwards and add also higher gears with higher
    // ones tapering off a bit"; then "shorten the sound effect from 2nd onwards": about half as long as at first)
    if (upGear >= 2 && thr > 0.8 && t - at > dur) {
      const u = Math.min(upGear - 2, 4);
      if (R() < HOOK_UP[u]) { start((0.14 - 0.015 * u) + (0.14 - 0.02 * u) * R(), 0.7 - 0.08 * u, 0); at += 0.1; }
    }
    // (gone the moment the foot comes off or another gear goes in)
    if (thr < 0.4 || (car.gear !== gear && t > at) || car.reversing) dur = Math.min(dur, Math.max(0, t - at));
    const x = t - at;
    if (x < 0 || x > dur + 0.15) return { rpm: 0, hook: 0 };
    const env = Math.min(1, x / 0.04) * Math.min(1, Math.max(0, (dur + 0.15 - x) / Math.max(0.15, 0.4 * dur)));
    const swing = sw ? sw * Math.exp(-x / HOOK_DIE) * Math.sin(6.2832 * HOOK_HZ * x) * Math.min(1, (dur + 0.15 - x) / 0.3) : 0;
    return { rpm: swing, hook: cfg.hook * k * env * (car.gear >= 3 ? 0.75 : 1) };
  };
}

export function createShiftSound() {
  let lastGear = 0, at = -9, k = 0, run = 0, lastBite = 0, bAt = -9, bk = 0, flare = 0.16;
  let lastT = 0, lastRpm = 0, wasCut = false, hold = 0, yankId = 0, yank = 0, tight = 0, cutAt = -9;
  // the revs as heard through a downshift (the engine on its own with the clutch out): w, with the throttle
  // th, the manifold filling behind it m, the blip's own throttle opening open, when it shut and whether
  // the clutch has caught them yet
  let upGear = 0;          // the gear the last upshift kicked into (at bAt)
  let bOn = false, w = 0, th = 0, m = 0, roar = 0, open = 0, shutAt = -9, topped = false, caught = false, dAt = -9, lastOut = 0, dClunk = 0;
  let pressed = -9;   // (when the throttle was last pressed)
  const firstHeard = heardFirst(), hooks = hookTrack();
  let hookUp = 0;
  // car: the car (physics.js); t: the time (s); returns what to send to the synthesiser, `clunk` (strength
  // 0..1, how long after now it comes, and `up` for an upshift's) on the frame it starts, and `chirp`
  // (strength) when the tyres chirp on an upshift
  function step(car, t) {
    const s = car.spec, e = s.engine, v = Math.hypot(car.vx, car.vy), dt = Math.min(0.1, Math.max(0, t - lastT));
    let clunk = null, chirp = 0;
    lastT = t;
    // an upshift under power: the revs hang, sinking at the flywheel's rate, while the clutch is out
    const cut = !!car.shiftCut, drop = e.revDrop ?? 3200;
    // (car.shiftFrom: another car's upshift read off its revs only once they had fallen, remoteShift below)
    if (cut && !wasCut) { hold = Math.max(car.rpm, lastRpm, car.shiftFrom || 0); cutAt = t; }
    if (cut && bAt < cutAt) hold = Math.max(car.rpm, hold - drop * dt);
    wasCut = cut;
    lastRpm = car.rpm;
    // A downshift: the revs are heard climbing from wherever they were (on with the blip already under way)
    const down = lastGear && car.gear < lastGear && !car.reversing && v > 3;
    if (down) {
      if (!bOn) { w = Math.min(lastOut || car.rpm, car.rpm); th = m = Math.min(1, car.throttle); }
      // (shifted down again before the clutch had caught the last one: it bites in passing)
      if (dClunk && bOn && !caught) clunk = { k: dClunk * 0.7, after: 0 };
      dClunk = 0; bOn = true; dAt = t; caught = topped = false; shutAt = -9; open = 0;
    }
    if (lastGear && car.gear < lastGear && !car.reversing && v > 3 && car.throttle < 0.5) {
      const byHand = car.manual < 0 || !!car.hand;   // (car.hand: the options' MANUAL gearbox, every change by hand)
      run = t - at < 0.6 ? run + 1 : 0;           // another one straight after the last: Z Z Z
      k = Math.min(1, (byHand ? 1 : 0.75) + 0.1 * run);
      at = t;
      flare = 0.16 * (0.85 + 0.3 * Math.random());   // (no two blips quite alike)
      open = k;
      // the jump in revs the clutch has to take up
      const was = (Math.abs(car.vx) / s.wheelRadius) * s.gears[lastGear - 1] * s.finalDrive * (60 / (2 * Math.PI));
      const jump = (was * (s.gears[car.gear - 1] / s.gears[lastGear - 1] - 1)) / e.redline;
      dClunk = k * clamp(jump * 3.5, 0.2, 1);   // (heard as the clutch catches the revs, below)
    }
    // an upshift biting (by hand a touch harder). It is heard BITE_HEARD into the change, however long the
    // change takes (a quarter of a second on most cars, which sounded like a pause between the gears,
    // Martin 2026-11-19), so the drive itself comes back (car.bite) a moment after the sound of it.
    const bite = car.bite || 0;
    const soon = cut && bAt < cutAt && t - cutAt >= BITE_HEARD && car.throttle > 0.3;
    const again = car.gear === upGear && t - bAt < KICK_AGAIN && !(car.manual > 0 || car.hand);
    if (!clunk && !again && t - bAt > 0.2 && (soon || bite > lastBite + 0.05)) {
      const first = car.gear === 2;
      bAt = t; upGear = car.gear; hookUp = car.gear; bk = KICK * (first ? FIRST_KICK : 1) * Math.min(1, (soon ? car.throttle : bite) * (car.manual > 0 || car.hand ? 1 : 0.85) * (0.6 + 0.4 * Math.min(1, car.rpm / e.shiftRpm)));
      clunk = { k: bk, after: 0, up: true };
      // how far above the new gear's speed the revs still are when it bites (as far as they would have
      // sunk by the end of the change, so the swing is as big as it is with the bite heard at the end):
      // the gear wrenches them down
      const left = soon ? Math.max(0, (car.shiftLen || 0) - (t - cutAt)) : 0;
      yank = Math.max(0, Math.max(car.rpm, hold - drop * left) - car.rpm); yankId++;
      // (a hard one, in a low gear on paving, chirps the driven tyres)
      if (car.gear <= 3 && car.surface === 1) chirp = bk * clamp(yank / e.redline * 6, 0, 1) * (car.gear === 2 ? 1 : 0.6);
      if (first) yank *= FIRST_YANK;
      tight = first ? 1 : 0;
    }
    // (the change as heard: from the lift until the gear is heard going in)
    const changing = cut && bAt < cutAt;
    hold = cut ? hold : 0;
    lastBite = bite;
    lastGear = car.reversing ? 1 : car.gear;
    // The blip as the engine makes it. The throttle snaps open (the roar comes at once), the manifold fills
    // behind it and the engine, free of the wheels, revs up as fast as it can (revUp, src/engine-sounds.js:
    // the sports cars in a flash, the milder engines with their heavier flywheels more slowly), from where
    // the revs were, so a bigger drop takes longer; the throttle shuts as they will carry on to about 16 %
    // past the lower gear's, they top out, round over and sink at the flywheel's rate (revDrop) on a shut
    // throttle (the crackle), and the clutch catches them, dragging them onto the gear's revs, once they
    // are down or the foot comes off it, 0.12 s after the blip. Under power (no blip) the clutch slips and
    // the revs climb up to it.
    const cfg = ENGINE_SOUNDS[s.id] || {}, A = cfg.revUp ?? 30000, lag = cfg.blipLag ?? 0.03, D = e.revDrop ?? 3200;
    const tgt = car.rpm, peak = Math.max(tgt, Math.min(tgt * (1 + flare * k), e.redline * 0.985));
    // (how fast the free engine's revs change with the manifold at m: pulling, or dragged by its friction)
    const pull = (w, m) => A * m - D * (1 - m) * (0.35 + 0.65 * w / e.redline);
    // (where the revs would top out if the throttle shut now, the throttle closing and the manifold emptying)
    const top = (w, th, m) => {
      for (let i = 0; i < 60; i++) {
        th *= 0.85; m += (th - m) * (1 - Math.exp(-0.004 / lag));
        const d = pull(w, m) * 0.004; if (d <= 0) break; w += d;
      }
      return w;
    };
    if (bOn) {
      const n = 4, h = dt / n;
      for (let i = 0; i < n; i++) {
        const want = open && shutAt < 0 ? Math.max(open, car.throttle) : car.throttle;
        th += (want - th) * (1 - Math.exp(-h / (want > th ? 0.012 : 0.025)));
        m += (th - m) * (1 - Math.exp(-h / lag));
        // the roar: as hard as the engine is pulling, ringing on in the exhaust as the revs round over
        roar = Math.max(m, roar * Math.exp(-h / ROAR_RING));
        // (no foot is quicker than STAB)
        if (open && shutAt < 0 && t - dAt >= STAB && top(w, th, m) >= peak) shutAt = t;
        if (!caught) {
          const dw = pull(w, m) * h;
          w = Math.max(w + dw, e.idle);
          if (shutAt >= 0 && dw < 0) topped = true;
          if ((open ? topped && (w <= tgt * 1.01 || t - shutAt > 0.12) : w >= tgt) || t - dAt > 0.45) {
            caught = true;
            if (dClunk && !clunk) { clunk = { k: dClunk, after: 0 }; dClunk = 0; }
          }
        } else w += (tgt - w) * (1 - Math.exp(-h / 0.04));
      }
      w = Math.min(w, e.redline * 1.02);
      if (caught && Math.abs(w - tgt) < tgt * 0.004) bOn = false;
    } else roar *= Math.exp(-dt / ROAR_RING);
    const since = t - at, sinceShut = shutAt >= 0 ? t - shutAt : -1;
    const blip = open && roar > 0.004 ? Math.min(k, roar * 1.3) : 0;
    const crackle = since < 1.8 && sinceShut >= 0 ? k * clamp((sinceShut - 0.02) / 0.1, 0, 1) * Math.exp(-since / 0.55) : 0;
    const sb = t - bAt, bark = sb < 0.8 ? bk * Math.exp(-sb / 0.16) : 0;
    const over = clamp((car.overRev || 0) * 6, 0, 1);
    let rpm = bOn ? w : car.rpm;
    if (over > 0) rpm = Math.max(rpm, e.redline * (1 + 0.035 * over));
    if (changing) rpm = Math.max(rpm, hold);
    // (in 1st gear on the throttle a car with firstRise is heard winding up to the limiter: heardFirst above; its
    // limiter's cuts wait until the sound has caught the revs, `behind`)
    const inFirst = car.gear === 1 && !car.reversing && !bOn && !changing;
    const heard = firstHeard(t, rpm, inFirst ? cfg.firstRise : 0, e.redline), behind = rpm - heard > FIRST_CAUGHT;
    // (the tyres finding grip: hookTrack above)
    const hk = changing || bOn ? { rpm: 0, hook: 0 } : hooks(car, t, cfg, hookUp);
    hookUp = 0;
    rpm = Math.min(heard + (hk.rpm > 0 ? Math.min(hk.rpm, Math.max(0, e.redline - heard)) : hk.rpm), e.redline * 1.04);
    lastOut = rpm;
    // punch: how much of the engine to send round the compressor as well, so the blip and the bark hit
    // instead of being pressed down with the rest
    // The ignition is only heard cut for the first 0.1 s of an upshift, however long the change takes: the
    // F40 and the Carrera GT take a quarter of a second and their sound died for too long (Martin
    // 2026-11-19). Then the engine runs on part throttle, revs hanging, until the gear is heard biting.
    const cutSound = changing && t - cutAt < CUT_HEARD;
    const throttle = changing && !cutSound ? car.throttle * 0.4 : car.throttle;
    // (a gear change being heard: an upshift from its lift until 0.35 s after it bites, a downshift for
    // 0.55 s, its blip and the clutch catching; the room the revs add, src/audio-space.js, leaves these be)
    const gear = changing || t - bAt < 0.35 || t - dAt < 0.55 ? 1 : 0;
    // (and shifted down, not back on the throttle since: the smaller room)
    if (car.throttle > 0.3) pressed = t;
    const softRoom = dAt > pressed ? 1 : 0;
    return { rpm, behind, gear, down: softRoom, throttle, shift: cutSound, blip, crackle, bark, over, clunk, chirp, yank, yankId, yankTight: tight, hook: hk.hook, punch: Math.max(1.2 * bark, 0.65 * blip) };
  }
  return {
    step,
    reset() { lastGear = 0; at = -9; k = 0; run = 0; lastBite = 0; bAt = -9; bk = 0; wasCut = false; hold = 0; bOn = false; dAt = -9; pressed = -9; lastOut = 0; open = 0; dClunk = 0; },
  };
}

// the clunk: a low shunt through the driveline and the clack of the gear going in (up: an upshift
// biting under power, a deeper, longer thunk as the whole driveline winds up)
export function clunk(ctx, noise, dest, k, t = ctx.currentTime + 0.005, up = false) {
  if (k <= 0.01) return;
  const o = ctx.createOscillator(), g = ctx.createGain(), len = up ? 0.22 : 0.15;
  o.type = 'sine';
  o.frequency.setValueAtTime(up ? 72 : 88, t);
  o.frequency.exponentialRampToValueAtTime(up ? 30 : 40, t + len * 0.75);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime((up ? 0.24 : 0.16) * k, t + 0.006);
  g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  o.connect(g).connect(dest);
  o.start(t); o.stop(t + len + 0.02);
  if (up) {
    // (and a body to it that small speakers can play)
    const o2 = ctx.createOscillator(), g2 = ctx.createGain();
    o2.type = 'triangle';
    o2.frequency.setValueAtTime(170, t);
    o2.frequency.exponentialRampToValueAtTime(85, t + 0.1);
    g2.gain.setValueAtTime(0.0001, t);
    g2.gain.exponentialRampToValueAtTime(0.1 * k, t + 0.004);
    g2.gain.exponentialRampToValueAtTime(0.0001, t + 0.13);
    o2.connect(g2).connect(dest);
    o2.start(t); o2.stop(t + 0.15);
  }
  if (!noise) return;
  const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), gn = ctx.createGain();
  src.buffer = noise; f.type = 'bandpass'; f.frequency.value = 2300; f.Q.value = 2.5;
  gn.gain.setValueAtTime(0.0001, t);
  gn.gain.exponentialRampToValueAtTime(0.05 * k, t + 0.002);
  gn.gain.exponentialRampToValueAtTime(0.0001, t + 0.035);
  src.connect(f).connect(gn).connect(dest);
  src.start(t, Math.random() * Math.max(0.01, noise.duration - 0.1)); src.stop(t + 0.05);
}

// the driven tyres chirping as an upshift bites hard: a short squeal, falling a little in pitch
export function chirp(ctx, noise, dest, k, t = ctx.currentTime + 0.005) {
  if (k <= 0.03 || !noise) return;
  const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  src.buffer = noise; f.type = 'bandpass'; f.Q.value = 4;
  f.frequency.setValueAtTime(1750, t);
  f.frequency.exponentialRampToValueAtTime(1250, t + 0.14);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(0.09 * k, t + 0.012);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 0.16);
  src.connect(f).connect(g).connect(dest);
  src.start(t, Math.random() * Math.max(0.01, noise.duration - 0.3)); src.stop(t + 0.2);
}

// Another player's gear changes (Martin 9 Dec 2026: "replays and watching are missing the gear change sounds"): the
// same blips, crackle, barks, swings, clunks and chirps as our own car's, made here from what that car sends. Until
// then the others' cars, the car being watched and every replay changed gear without a sound: their gear was not
// sent. It is now (src/net/multiplayer.js gearOfPose: r.gear, 0 from a page or a replay from before, -1 neutral).
// Where it is not, the gear is read off the revs against the wheels' speed (a lap record's replay from before this).
// The pedal comes as lifted through a change and for 0.3 s after it (for the soot, multiplayer.js poseNow), so it is
// taken from just before the change until the sender's own comes back. Returns step()'s answer with `cutOn` on the
// frame an upshift's cut starts (for the turbo's valve) and `thr`, the pedal as heard.
const READ_ERR = 0.06;     // the revs within this (log) of a gear's to be read as in it
const READ_HOLD = 0.08;    // s: and for this long before a change is believed
const PAST_S = 0.45;       // s: how far back the revs and the pedal are kept
const BEFORE = 0.12;       // s: the pedal this long before the change was the driver's (a position is sent 10 a second)
const LIFT = 0.45;         // s: after the change's own length, the longest the sent pedal is taken as lifted for it
export function remoteShift() {
  const sh = createShiftSound();
  const car = { spec: null, gear: 1, rpm: 0, throttle: 0, vx: 0, vy: 0, reversing: false, shiftCut: false, shiftLen: 0, bite: 0, manual: 0, hand: false, overRev: 0, surface: 1, spin: 0, shiftFrom: 0 };
  let gear = 0, cutAt = -9, liftTo = -9, thrBefore = 0, seen0 = false, lastT = -1, cand = 0, candAt = 0, wasCut = false;
  const past = [];   // t, rpm, pedal: the last PAST_S s
  // the gear a car is in by its revs against its wheels' speed (0: cannot tell)
  function read(r, s) {
    const vw = Math.abs(r.vx) + Math.max(0, r.slipV || 0);
    if (vw < 4 || r.reversing || !s.gears || s.gears.length < 2) return 0;
    const q = r.rpm / ((vw / s.wheelRadius) * s.finalDrive * (60 / (2 * Math.PI)));
    let best = 0, err = READ_ERR;
    for (let g = 1; g <= s.gears.length; g++) { const d = Math.abs(Math.log(q / s.gears[g - 1])); if (d < err) { err = d; best = g; } }
    return best;
  }
  function step(r, t) {
    const s = r.spec, dt = lastT < 0 ? 0 : Math.min(0.1, Math.max(0, t - lastT));
    if (lastT >= 0 && t - lastT > 1) { gear = 0; past.length = 0; }     // (not heard for a while: no change from then)
    lastT = t;
    let g = r.gear | 0, late = false;
    if (g === 0) {
      // (not sent: read off the revs, believed once it has held READ_HOLD)
      const k = read(r, s);
      if (k && k !== gear) {
        if (k !== cand) { cand = k; candAt = t; }
        else if (t - candAt >= READ_HOLD || !gear) { g = k; late = !!gear; }
      } else cand = 0;
      if (!g) g = gear || 1;
    } else if (g < 0) g = gear || 1;                                  // (neutral: no change heard)
    const shiftLen = Math.min(s.shiftTime ?? 0.25, 0.25);
    past.push(t, r.rpm, r.throttle);
    while (past.length > 3 && past[0] < t - PAST_S) past.splice(0, 3);
    if (gear && g !== gear && !r.reversing) {
      // a change: the pedal as it was just before it (sent as lifted from now), the clutch out for the change's length
      thrBefore = past[2];
      for (let i = 0; i < past.length; i += 3) if (past[i] <= t - (late ? BEFORE + READ_HOLD + 0.1 : BEFORE)) thrBefore = past[i + 2];
      liftTo = t + shiftLen + LIFT; seen0 = false;
      if (g > gear) {
        cutAt = t;
        // (the revs have already begun to fall, played in between two positions, or a long way when read late: the
        // change is heard from the highest they were)
        let top = 0;
        for (let i = 0; i < past.length; i += 3) if (late || past[i] >= t - BEFORE - 0.05) top = Math.max(top, past[i + 1]);
        car.shiftFrom = top;
      }
    } else if (t < liftTo) {
      // (the sender's own pedal back after its lift: heard from one position later, it comes in from nought)
      if (r.throttle <= 0.01) seen0 = true;
      else if (seen0 && liftTo > t + 0.1) liftTo = t + 0.1;
    }
    gear = g;
    const thr = t < liftTo ? Math.max(thrBefore, r.throttle) : r.throttle;
    car.spec = s; car.gear = g; car.rpm = r.rpm; car.throttle = thr; car.vx = r.vx; car.vy = r.vy; car.reversing = !!r.reversing;
    car.surface = r.paved ? 1 : 2; car.shiftLen = shiftLen;
    car.shiftCut = t - cutAt < shiftLen && thr > 0;
    // (the gear biting under power, as physics.js has it: car.bite)
    if (wasCut && !car.shiftCut && thr > 0.3) car.bite = thr;
    else if (car.bite) car.bite = car.bite > 0.01 ? car.bite * Math.exp(-dt * 7) : 0;
    const cutOn = car.shiftCut && !wasCut;
    wasCut = car.shiftCut;
    const out = sh.step(car, t);
    if (!car.shiftCut) car.shiftFrom = 0;
    out.cutOn = cutOn;
    out.thr = thr;
    out.gearIn = g;
    return out;
  }
  return {
    step,
    reset() { sh.reset(); gear = 0; cutAt = liftTo = -9; thrBefore = 0; lastT = -1; cand = 0; wasCut = false; past.length = 0; car.bite = 0; car.shiftFrom = 0; },
  };
}
