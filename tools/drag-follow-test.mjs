#!/usr/bin/env node
// The other driver's car in a drag race of two as our page draws it (src/race/dragfollow.js), against made-up senders and
// networks: a page at 60 pictures a second, one at 13 to 15 in slow motion (Martin's recording of 28 Dec 2026: "other car in drag can be
// hitchy"), an uneven one, messages in bunches, a gap, a clock put right in the middle, a spin, the feed's end after the finish. Each
// beside what was drawn before. No page, a second.  node tools/drag-follow-test.mjs [log]
import { createFollow } from '../src/race/dragfollow.js';

const LEN = 201.168, log = process.argv.includes('log');
let seed = 7;
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
// a run: speed by the car's own clock (first gear to fourth, a pause at each change), and its way
const speed = (t) => { let v = 0, left = t; for (const [s, a] of [[1.6, 9], [0.12, -1.5], [2.1, 6], [0.12, -1.5], [2.8, 4], [0.12, -1.5], [9, 2.4]]) { const x = Math.min(left, s); v += a * x; left -= x; if (left <= 0) break; } return Math.max(0, v); };

// what their page sends and where their car truly is: frame lengths from `frame()` (ms); a frame moves the car on by 50 ms at most
function drive({ frame, mid = 0, secs = 12, after = 2.5, spin = false, shift = null }) {
  const msgs = [], truth = [];
  let t = 0, own = 0, d = 0, feed = 0, done = 0;
  while (t < secs * 1000) {
    const f = frame(), dt = Math.min(f, 50) / 1000;
    t += f;
    const rolling = t > 1000;
    if (rolling) { const n = 5; for (let i = 0; i < n; i++) { own += dt / n; d += speed(own) * dt / n; } }
    if (d > LEN && !done) done = t;
    truth.push([t, d]);
    feed -= dt;
    if (feed <= 0 && (!done || t - done < after * 1000)) {
      feed = 1 / 30;
      const off = shift && t > shift[0] ? shift[1] : 0;
      msgs.push({ d: +d.toFixed(2), w: 2.4, v: +(rolling ? speed(own) : 0).toFixed(2), at: Math.round(t + mid * rnd() + off), yaw: spin ? +(Math.atan2(Math.sin(own * 4), Math.cos(own * 4))).toFixed(3) : 0, t: t + mid });
    }
  }
  return { msgs, truth, done };
}
const placeAt = (tr, t) => { let i = tr.findIndex((x) => x[0] >= t); if (i < 0) return tr[tr.length - 1][1]; if (i === 0) return tr[0][1]; const [a, x] = tr[i - 1], [b, y] = tr[i]; return x + (y - x) * (t - a) / (b - a); };
// as it was drawn until then
function before() {
  let f = null;
  return {
    hear: (m, now) => { f = { ...m, seen: now }; if (m.pv != null) f.acc = Math.max(-15, Math.min(15, m.pv)); },
    at: (now, at) => { if (!f || now - f.seen > (f.d < LEN && f.v > 5 ? 4000 : 600)) return null; const age = Math.min(f.d < LEN && f.v > 5 ? 4 : 0.35, Math.max(0, (at - f.at) / 1000)), a = Math.min(0.35, age); return f.d + f.v * age + (f.acc || 0) * a * (age - a / 2); },
  };
}
// our page: pictures every `ours` ms, the messages `delay()` ms on the way (in order), the ordinary place a player's car is
// shown at, 210 ms late
function watch(run, { ours = 1000 / 60, delay = () => 45 + 30 * rnd(), lose = null }) {
  let last = 0;
  const box = run.msgs.filter((m) => !lose || m.t < lose[0] || m.t > lose[1]).map((m) => ({ ...m, come: (last = Math.max(last, m.t + delay())) }));
  const fol = createFollow(LEN), old = before();
  const out = { now: [], was: [] };
  let i = 0;
  const end = (run.done || run.truth[run.truth.length - 1][0]) + 4500;
  for (let t = 300; t < Math.min(end, run.truth[run.truth.length - 1][0]); t += ours) {
    for (; i < box.length && box[i].come <= t; i++) { const m = box[i]; fol.hear(m.d, m.w, m.v, m.at, m.yaw, m.come); old.hear(m, m.come); }
    const far = placeAt(run.truth, t - 210), real = placeAt(run.truth, t);
    const a = fol.step(t, t) ? far + (fol.d - far) * fol.share : far, b = old.at(t, t) ?? far;
    out.now.push([t, a, real, fol.yaw]); out.was.push([t, b, real, 0]);
  }
  return out;
}
// how it looks: pictures in which the car went back (m, over 2 cm), the largest jump from one picture's step to the next's (m), the
// mean of those, and how far off the car stood (the mean and the most, m) until the finish
function judge(l, done) {
  let back = 0, jump = 0, sum = 0, n = 0, off = 0, most = 0, k = 0;
  for (let i = 2; i < l.length; i++) {
    const s = l[i][1] - l[i - 1][1], p = l[i - 1][1] - l[i - 2][1];
    if (s < -0.02) back++;
    jump = Math.max(jump, Math.abs(s - p)); sum += Math.abs(s - p); n++;
    if (l[i][0] < (done || Infinity) && l[i][0] > 900) { const e = Math.abs(l[i][1] - l[i][2]); off += e; most = Math.max(most, e); k++; }
  }
  return { back, jump, mean: sum / n, off: off / k, most };
}
const fast = () => 1000 / 60, slow = () => 66 + 14 * rnd(), rough = () => (rnd() < 0.15 ? 40 + 70 * rnd() : 14 + 8 * rnd());
const cases = [
  ['a page at 60 a second', drive({ frame: fast }), {}, { jump: 0.12, mean: 0.012, off: 0.25, most: 0.7 }],
  ['the same, times read in mid-frame (an older page)', drive({ frame: fast, mid: 9 }), {}, { jump: 0.14, mean: 0.02, off: 0.35, most: 0.8 }],
  ['a page at 14 a second, in slow motion (the recording)', drive({ frame: slow, mid: 20, secs: 16 }), {}, { jump: 0.3, mean: 0.045, off: 0.7, most: 1.9 }],
  ['a page that stops now and then', drive({ frame: rough, mid: 6 }), {}, { jump: 0.3, mean: 0.02, off: 0.6, most: 2.5 }],
  ['messages in bunches', drive({ frame: fast }), { delay: () => (rnd() < 0.06 ? 160 + 120 * rnd() : 45 + 20 * rnd()) }, { jump: 0.3, mean: 0.02, off: 0.35, most: 1.2 }],
  ['our own page at 120 a second, theirs slow', drive({ frame: slow, mid: 20, secs: 16 }), { ours: 1000 / 120 }, { jump: 0.2, mean: 0.02, off: 0.7, most: 1.9 }],
  ['their clock put right by 60 ms on the way', drive({ frame: fast, shift: [3500, 60] }), {}, { jump: 0.3, mean: 0.02, off: 2.4, most: 3 }],
  ['nothing heard for 1.5 s half way down', drive({ frame: fast }), { lose: [3000, 4500] }, { jump: 0.6, mean: 0.04, off: 0.7, most: 5 }],
  ['a car that spins down the strip', drive({ frame: fast, spin: true }), {}, { jump: 0.12, mean: 0.012, off: 0.25, most: 0.7 }],
];
let bad = 0;
const f2 = (x) => x.toFixed(3);
for (const [name, run, how, max] of cases) {
  const o = watch(run, how), a = judge(o.now, run.done), b = judge(o.was, run.done);
  const over = [a.back > 0 && 'went back', ...Object.entries(max).filter(([k, v]) => a[k] > v).map(([k]) => k)].filter(Boolean);
  if (over.length) bad++;
  console.log(`  ${over.length ? 'NOT OK' : 'ok'} ${name}${over.length ? ` (${over.join(', ')})` : ''}\n       pictures that went back ${b.back} -> ${a.back} · largest jump ${f2(b.jump)} -> ${f2(a.jump)} m, mean ${f2(b.mean)} -> ${f2(a.mean)} · off by ${f2(b.off)} -> ${f2(a.off)} m, ${f2(b.most)} -> ${f2(a.most)} at most`);
  if (log) o.now.forEach(([t, d, r], i) => { if (i % 6 === 0) console.log(t.toFixed(0), d.toFixed(2), r.toFixed(2), o.was[i][1].toFixed(2)); });
}
// ---- a second race after the first: the car is on its line again, not brought back up the strip; and nothing drawn from a feed long over
{
  const f = createFollow(LEN), run = cases[0][1];
  const tend = run.msgs[run.msgs.length - 1].t;
  for (const m of run.msgs) { f.hear(m.d, m.w, m.v, m.at, m.yaw, m.t); f.step(m.t, m.t); }
  let t = tend;
  for (let k = 0; k < 200; k++) { t += 16.7; f.step(t, t); }
  const gone = f.step(t += 16.7, t) === false && f.share === 0;
  f.hear(0.4, 2.4, 0, t, 0, t);
  f.step(t += 16.7, t);
  const back = Math.abs(f.d - 0.4) < 0.01 && f.share < 0.1;
  // (its yaw over the half turn goes the short way round)
  f.hear(0.4, 2.4, 0, t + 1, 3.1, t); for (let k = 0; k < 60; k++) f.step(t += 16.7, t);
  f.hear(0.4, 2.4, 0, t + 1, -3.1, t); let way = 0, y = f.yaw; for (let k = 0; k < 30; k++) { f.step(t += 16.7, t); way += Math.abs(Math.atan2(Math.sin(f.yaw - y), Math.cos(f.yaw - y))); y = f.yaw; }
  const ok = gone && back && way < 0.1;
  if (!ok) bad++;
  console.log(`  ${ok ? 'ok' : 'NOT OK'} the feed over: the ordinary place; the next race from its line; turned the short way (${way.toFixed(2)})`);
}
if (bad) { console.log(`${bad} NOT OK`); process.exit(1); }
console.log('OK: the other car in a drag race goes evenly, never back, where it is');
