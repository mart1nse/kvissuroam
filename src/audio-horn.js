// The cars' horn (V; Martin, 30 Dec 2026): two notes a third apart, as a car's pair of horns has them, low-passed so that nothing of it is shrill.
// As long as the key is held (he, that evening: "make it longer and based on how long you hold the key"), and a new press cuts
// the one before short and begins anew. Made for the one horn and gone with it: nothing runs between two of them.
import { HORN_HEAR, HORN_LONG, HORN_SHORT } from './net/hornrules.js';

const PAIR = { bus: [233, 294], f40: [494, 622], cgt: [466, 587], lfa: [494, 622], murcielago: [466, 587], gt3rs: [466, 587], rocket: [523, 659], w201: [392, 494], e61: [392, 494], audi200: [392, 494] };
const PLAIN = [415, 523];
const OWN = 0.085, THEIRS = 0.65;        // our own horn's level, and another's right beside us as a share of it
const TIRED = 0.8, FORGET = 15, AT_ONCE = 3;   // a player's horn is this much quieter for each second of it lately; forgotten after so many s of quiet; players heard at one time
const REST = 0.05;                       // s of quiet between a horn cut short and the next, or the two run into one

// one horn, begun at t: `end(t)` lets it go, HORN_LONG after its beginning it goes by itself
function sound(ctx, to, car, t, level, bright) {
  const lp = ctx.createBiquadFilter(), g = ctx.createGain(), notes = [];
  lp.type = 'lowpass'; lp.frequency.value = bright; lp.Q.value = 0.6;
  g.gain.setValueAtTime(0, t);
  g.gain.setTargetAtTime(level, t, 0.006);
  lp.connect(g).connect(to);
  for (const f of PAIR[car] || PLAIN) {
    const o = ctx.createOscillator();
    o.type = 'sawtooth'; o.frequency.setValueAtTime(f * 0.97, t); o.frequency.linearRampToValueAtTime(f, t + 0.03);
    o.connect(lp); o.start(t); notes.push(o);
  }
  const it = {
    lp, t0: t, over: Infinity,
    end(at, soft = 0.02) {
      if (at >= it.over) return;
      it.over = at;
      g.gain.setTargetAtTime(0, at, soft);
      for (const o of notes) o.stop(at + soft * 9);
    },
  };
  it.end(t + HORN_LONG);
  return it;
}
// when a horn may begin where `was` sounded before it, cut short now
function anew(was, now) {
  if (!was || was.over + 0.02 < now) return now + 0.005;
  was.end(now, 0.007);
  return now + REST;
}

// how loud another's horn is d metres off, 0 to 1: as the cars' engines fall off (src/audio.js drive), and nothing at HORN_HEAR
export const hornFade = (d) => Math.pow(Math.min(1, 7 / Math.max(d, 0.5)), 0.8) * Math.max(0, Math.min(1, (HORN_HEAR - d) / 50));

export function createHorn() {
  const heard = new Map();               // player -> { s: the horn, spent: seconds of it lately, ... }
  let mine = null, clock = 0;
  // where a player's horn stands to the ears now: it goes by with their car. Some 20 times a second, only while one sounds
  function put(h, first) {
    const { ctx, cam } = h, p = h.where(), now = ctx.currentTime;
    if (!p) { h.s?.end(now); return -1; }
    const c = cam.position, m = cam.matrixWorld.elements, dx = p[0] - c.x, dy = p[2] + 0.6 - c.y, dz = p[1] - c.z;
    const d = Math.sqrt(dx * dx + dy * dy + dz * dz), long = h.spent + (h.s ? Math.max(0, now - h.s.t0) : 0);
    const gain = hornFade(d) * Math.pow(TIRED, long), side = Math.max(-0.85, Math.min(0.85, (dx * m[0] + dy * m[1] + dz * m[2]) / Math.max(d, 0.5) * 0.85 * Math.min(1, d / 4)));
    const bright = 700 + 1500 * Math.min(1, 14 / d);
    if (first) { h.out.gain.value = gain; if (h.pan) h.pan.pan.value = side; h.bright = bright; return d; }
    h.out.gain.setTargetAtTime(gain, now, 0.04);
    h.pan?.pan.setTargetAtTime(side, now, 0.04);
    h.s.lp.frequency.setTargetAtTime(bright, now, 0.04);
    return d;
  }
  function follow() {
    let any = false;
    for (const h of heard.values()) if (h.s && h.s.over > h.ctx.currentTime) { any = true; put(h, false); }
    if (!any) { clearInterval(clock); clock = 0; }
  }
  return {
    own(ctx, bus, car) { mine = sound(ctx, bus, car, anew(mine, ctx.currentTime), OWN, 2400); },
    ownEnd(ctx) { mine?.end(Math.max(ctx.currentTime, mine.t0 + HORN_SHORT)); },
    // true: it sounds. where(): the car's pose now ([x, z, y, ...]), none once it is not to be heard any more; cam: the camera, where
    // the ears are; room: the reverb of what is round it
    other(ctx, master, room, id, car, where, cam) {
      const now = ctx.currentTime, old = heard.get(id);
      let n = 0;
      for (const [k, h] of heard) {
        if (h.s.over > now) { if (k !== id) n++; } else if (now - h.s.over > FORGET) heard.delete(k);
      }
      const h = { ctx, cam, where, spent: old && now - old.s.over < FORGET ? old.spent + Math.max(0, Math.min(now, old.s.over) - old.s.t0) : 0, s: null, out: ctx.createGain(), pan: ctx.createStereoPanner?.() || null, late: 0 };
      const d = put(h, true);
      if (n >= AT_ONCE || d < 0 || d >= HORN_HEAR) return false;
      h.late = d / 343;
      if (h.pan) h.out.connect(h.pan).connect(master); else h.out.connect(master);
      if (room) { const r = ctx.createGain(); r.gain.value = 0.25; h.out.connect(r).connect(room); }
      h.s = sound(ctx, h.out, car, Math.max(anew(old?.s, now), now + h.late), OWN * THEIRS, h.bright);
      heard.set(id, h);
      if (!clock) clock = setInterval(follow, 50);
      return true;
    },
    // they let go of the key
    otherEnd(ctx, id) { const h = heard.get(id); h?.s.end(Math.max(ctx.currentTime + h.late, h.s.t0 + HORN_SHORT)); },
  };
}
