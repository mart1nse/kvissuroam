// The cars' horn (V; Martin, 30 Dec 2026): two notes a third apart, as a car's pair of horns has them, low-passed so that nothing of it is shrill.
// Made for the one beep and gone with it: nothing runs between two of them.
import { HORN_HEAR } from './net/hornrules.js';

const PAIR = { bus: [233, 294], f40: [494, 622], cgt: [466, 587], lfa: [494, 622], murcielago: [466, 587], gt3rs: [466, 587], rocket: [523, 659], w201: [392, 494], e61: [392, 494], audi200: [392, 494] };
const PLAIN = [415, 523], LONG = 0.3;
const OWN = 0.085, THEIRS = 0.65;        // our own beep's level, and another's right beside us as a share of it
const TIRED = 0.7, FORGET = 15, AT_ONCE = 3;   // the same player's next beep is this much quieter, for so many seconds; horns heard at one time

function beep(ctx, to, car, t, level, bright) {
  const lp = ctx.createBiquadFilter(), g = ctx.createGain();
  lp.type = 'lowpass'; lp.frequency.value = bright; lp.Q.value = 0.6;
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(level, t + 0.018);
  g.gain.setValueAtTime(level, t + LONG - 0.07);
  g.gain.linearRampToValueAtTime(0, t + LONG);
  lp.connect(g).connect(to);
  for (const f of PAIR[car] || PLAIN) {
    const o = ctx.createOscillator();
    o.type = 'sawtooth'; o.frequency.setValueAtTime(f * 0.97, t); o.frequency.linearRampToValueAtTime(f, t + 0.03);
    o.connect(lp); o.start(t); o.stop(t + LONG + 0.02);
  }
}

// how loud another's horn is d metres off, 0 to 1: as the cars' engines fall off (src/audio.js drive), and nothing at HORN_HEAR
export const hornFade = (d) => Math.pow(Math.min(1, 7 / Math.max(d, 0.5)), 0.8) * Math.max(0, Math.min(1, (HORN_HEAR - d) / 50));

export function createHorn() {
  const heard = new Map();               // player -> [when last, how many lately]
  const until = [];                      // when the horns sounding now are over
  return {
    own(ctx, bus, car) { beep(ctx, bus, car, ctx.currentTime + 0.005, OWN, 2400); },
    // true: it was sounded. cam: the camera, where the ears are; room: the reverb of what is round it
    other(ctx, master, room, id, car, x, y, z, cam) {
      const c = cam.position, m = cam.matrixWorld.elements, dx = x - c.x, dy = y - c.y, dz = z - c.z;
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz), now = ctx.currentTime;
      const fade = hornFade(d);
      if (fade <= 0) return false;
      while (until.length && until[0] <= now) until.shift();
      if (until.length >= AT_ONCE) return false;
      const h = heard.get(id), n = h && now - h[0] < FORGET ? h[1] + 1 : 0;
      if (heard.size > 200) heard.clear();
      heard.set(id, [now, n]);
      const t = now + 0.005 + d / 343;
      until.push(t + LONG);
      until.sort((a, b) => a - b);
      const out = ctx.createGain();
      if (ctx.createStereoPanner) {
        const pan = ctx.createStereoPanner();
        pan.pan.value = Math.max(-0.85, Math.min(0.85, (dx * m[0] + dy * m[1] + dz * m[2]) / Math.max(d, 0.5) * 0.85 * Math.min(1, d / 4)));
        out.connect(pan).connect(master);
      } else out.connect(master);
      if (room) { const r = ctx.createGain(); r.gain.value = 0.25; out.connect(r).connect(room); }
      beep(ctx, out, car, t, OWN * THEIRS * fade * Math.pow(TIRED, n), 700 + 1500 * Math.min(1, 14 / d));
      return true;
    },
  };
}
