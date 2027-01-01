// Our own car heard from a camera that is somewhere by itself: the drone one flies (src/drone.js; Martin, 30 Dec 2026: "could
// the drone camera also simulate the engine sound reverberation and stuff in the drone view? i like a nice long low shot and the
// car coming toward or going awa, i think this should perhaps change accordingly"). The car's own views hear it from right behind
// it, always as loud; here the ears are the camera's, by the road:
// - as loud as it is near, and what the walls and woods send back dies away slower than the car itself: far off it is mostly its
//   ringing in the street, close by it is mostly engine;
// - it comes as late as sound takes to get there, so its note stands higher while it comes and falls as it goes by;
// - the air takes the top off with the distance, it is duller from ahead than from behind, where the exhaust is;
// - from the side it is on; and with a house between, only its muffled low end and the street's ringing.
// All of it is put in between when such a camera is first used and taken out again after, so the car's own views sound to the last
// figure as they did. Nothing of an engine's own sound is here.
const C = 343, NEAR = 8, TOP = 1.6;            // m at which it is as loud as in the car's own views, and how much louder at most nearer
const SHORT = 30;                              // m: past this it grows quieter more slowly than in life (1 Jan 2027, Martin, of the long shots on 0: "turn abit the volume up when the car gets
                                               // more far away"): some 4 dB louder at 100 m, 6 at 200, 8 at 400; nearer as it was
const GONE = 900, LAST = 350;                  // m: no more heard, and the way over which it goes there
const JUMP = 25;                               // m in one frame: a cut, not a flight; no note is bent for it
const HOUSE = 9;                               // m over the ground under which a house stands before the car

export function createEar(ctx, ways) {
  const parts = [];                            // for each way (the engine's, and the loud bursts beside it): late -> gate -> air -> level -> side
  let on = false, wasD = 0, wasK = 0, quiet = 0, hold = 0, hid = 0, look = 0;
  const E = { echo: 1, tail: 1, step, state: { on: false, d: 0, level: 1, air: 0, hidden: 0, delay: 0 } };
  const plain = (w) => { w.from.disconnect(); for (const n of w.dry) w.from.connect(n); for (const n of w.wet) w.from.connect(n); };
  for (const w of ways) plain(w);

  function put(yes, t) {
    on = E.state.on = yes; quiet = 0;
    if (!yes) { E.echo = E.tail = 1; for (const w of ways) plain(w); return; }
    if (!parts.length) for (const w of ways) {
      const late = ctx.createDelay(3), gate = ctx.createGain(), air = ctx.createBiquadFilter(), level = ctx.createGain(), side = ctx.createStereoPanner?.() || null;
      air.type = 'lowpass'; air.Q.value = -3;
      // (one point far off, so one channel; a panner gives each ear 3 dB less of that than it had)
      level.channelCount = 1; level.channelCountMode = 'explicit';
      late.connect(gate); for (const n of w.wet) gate.connect(n);
      gate.connect(air).connect(level); if (side) level.connect(side);
      for (const n of w.dry) (side || level).connect(n);
      parts.push({ late, gate, air, level, side, k: side ? Math.SQRT2 : 1 });
    }
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      p.late.delayTime.cancelScheduledValues(t); p.late.delayTime.setValueAtTime(0, t);
      p.gate.gain.cancelScheduledValues(t); p.gate.gain.setValueAtTime(1, t);
      p.air.frequency.cancelScheduledValues(t); p.air.frequency.setValueAtTime(ctx.sampleRate / 2, t);
      p.level.gain.cancelScheduledValues(t); p.level.gain.setValueAtTime(p.k, t);
      ways[i].from.disconnect(); ways[i].from.connect(p.late);
    }
  }

  // metres of house on the way from the camera to the car, as a share: 0 seen, 1 well behind one
  function behind(world, car, cx, cy, cz, d) {
    if (!world?.sdfAt || !world.heightAt || d < 8) return 0;
    const ux = (car.x - cx) / d, uy = ((car.y ?? 0) + 0.6 - cy) / d, uz = (car.z - cz) / d;
    let m = 0;
    for (let s = 2, n = 0; s < d - 3 && n < 90; n++) {
      const x = cx + ux * s, z = cz + uz * s, f = world.sdfAt(x, z), go = Math.max(1.5, Math.abs(f) * 0.9);
      if (f < -0.3 && cy + uy * s < world.heightAt(x, z) + HOUSE) m += go;
      if (m > 9) return 1;
      s += go;
    }
    return Math.max(0, (m - 2) / 7);           // (a wall, a stem or a parked car hides nothing)
  }

  // k: 0 none of it, 1 all; true while there is any
  function step(k, world, car, cam) {
    if (k <= 0 && !on) return false;
    const t = ctx.currentTime, p = cam.position, m = cam.matrixWorld.elements;
    if (!on) { put(true, t); wasK = 0; wasD = 0; hid = 0; look = 0; }
    const dx = car.x - p.x, dy = (car.y ?? p.y) + 0.4 - p.y, dz = car.z - p.z, d = Math.max(1, Math.sqrt(dx * dx + dy * dy + dz * dz));
    if (k > 0) quiet = 0;
    else if (!quiet) quiet = t + 0.6;
    else if (t > quiet) { put(false, t); return true; }
    // (which house stands between changes slowly: ten times a second is enough)
    if (k > 0 && (t > look || t < look - 1)) { look = t + 0.1; hid = behind(world, car, p.x, p.y, p.z, d); }
    const h = hid * k, ahead = -(dx * Math.sin(car.yaw) - dz * Math.cos(car.yaw)) / d;       // 1: the camera stands before its nose
    const near = Math.min(TOP, Math.pow(NEAR / Math.min(d, SHORT), 0.8) * Math.pow(SHORT / Math.max(d, SHORT), 0.45)) * Math.max(0, Math.min(1, (GONE - d) / LAST));
    const level = (1 + (near * (1 - 0.18 * ahead) - 1) * k) * (1 - 0.72 * h);
    const top = ctx.sampleRate / 2, clear = (900 + 17000 * Math.min(1, 24 / d)) * (1 - 0.2 * ahead);
    const air = Math.min(top, top * Math.pow(clear / top, k) * Math.pow(0.16, h));
    const late = Math.min(2.9, k * d / C), side = Math.max(-0.85, Math.min(0.85, (dx * m[0] + dy * m[1] + dz * m[2]) / d * 0.85 * Math.min(1, d / 4))) * k;
    const round = 1 - 0.25 * h;                 // (what rings in the street comes round the house, less of it)
    E.echo = (1 + (Math.pow(near, 0.85) - 1) * k) * round; E.tail = (1 + (Math.pow(near, 0.6) - 1) * k) * round;
    const cut = Math.abs(k * d - wasK * wasD) > JUMP;
    wasD = d; wasK = k;
    for (let i = 0; i < parts.length; i++) {
      const q = parts[i];
      if (cut) {
        q.gate.gain.cancelScheduledValues(t); q.gate.gain.setTargetAtTime(0, t, 0.012); q.gate.gain.setTargetAtTime(1, t + 0.075, 0.03);
        q.late.delayTime.cancelScheduledValues(t); q.late.delayTime.setValueAtTime(late, t + 0.07);
      } else if (t >= hold) q.late.delayTime.setTargetAtTime(late, t, 0.06);
      q.level.gain.setTargetAtTime(level * q.k, t, 0.05);
      q.air.frequency.setTargetAtTime(air, t, 0.06);
      q.side?.pan.setTargetAtTime(side, t, 0.05);
    }
    if (cut) hold = t + 0.08;
    const s = E.state; s.d = d; s.level = level; s.air = air; s.hidden = h; s.delay = late;
    return true;
  }
  return E;
}
