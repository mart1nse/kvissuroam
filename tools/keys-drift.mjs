// How well a slide can be held, changed over and ended on a keyboard, for any lock and steering speed against it (Martin, 23 Dec
// 2026, of Ahvenisto's drift layout: "simulate the locks and steering speed with keyboard on off nature"). No page: the game's own
// physics on flat tarmac, driven by somebody whose hands are the real players' (their keys read back from the wheel angle of
// the six best rear-drive drift laps at Rapla: 1.6 to 2.3 changes of key a second in a slide, no key for a third of it, the gas on or
// off 1.3 to 1.9 times a second):
//  - a key is down or not: left, right or neither, the gas, the handbrake; a press lasts 0.08 s at least, and between left and
//    right there are some 40 ms of neither;
//  - what they act on is what the car did 0.16 to 0.24 s ago, read a little wrong;
//  - they know the car and its steering: 90 ways of driving are tried for each setting, the best bent a little three times over,
//    and the best two driven again with a person's scatter.
//   node tools/keys-drift.mjs m3 gravel 85/0 85/90 [n=40]     car, tyres, then lock/speed (degrees, degrees a second; 0: the game's own)
// Some 35 seconds a setting (a process each for several). The two ways of driving it settles on are the best over all eight slides, so one slide's
// figure alone may come out 50 in 100 apart from one search to another (the M3 from 60 km/h at 85/90: 20 here, 73 in the sweep of 23 Dec,
// which tried every car's ways on every setting), a car's mean some 10: compare settings by the means of several cars.
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';

const R = Math.PI / 180, dt = 1 / 60;
const [id, tyres, ...rest] = process.argv.slice(2), sets = rest.filter((x) => x.includes('/')).map((x) => x.split('/').map(Number)), N = +(rest.find((x) => x.startsWith('n='))?.slice(2) || 40);
const spec = CARS[id];
if (!spec || !sets.length) { console.log('node tools/keys-drift.mjs <car> <road|gravel> <lock>/<speed> ...'); process.exit(1); }

const world = (lock, rate) => ({ meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o, wheelGround: true, oppLock: lock * R, oppRate: rate * R });
const betaOf = (c) => -Math.atan2(c.vy, Math.max(c.vx, 0.5)) / R;                    // the slide's angle, degrees, + with the tail out in a right hander
function rng(seed) {
  let s = seed | 0;
  const r = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  r.u = (a, b) => a + (b - a) * r(); r.g = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
  return r;
}
// A way of driving: the angle wanted, how far over it the key goes on against it (band) and how far under it into it (inn), how
// much of the angle's speed is read ahead (kd, s), when the gas comes off, the handbrake's time, and when it is used again
const pick = (r) => ({ want: r.u(20, 46), band: r.u(1, 10), inn: r.u(4, 22), kd: r.u(0.05, 0.6), gas: r.u(-10, 22), hb: r.u(0.12, 0.6), hbGas: r() < 0.5 ? 1 : 0, start: r.u(8, 22), hz: r.u(-4, 16), hw: r.u(0.02, 0.4) });
const bent = (v, r, s = 1) => ({ ...v, want: v.want + r.g() * 2.5 * s, band: Math.max(0.5, v.band * (1 + r.g() * 0.18 * s)), inn: Math.max(2, v.inn * (1 + r.g() * 0.12 * s)), kd: Math.max(0.03, v.kd * (1 + r.g() * 0.15 * s)), gas: v.gas + r.g() * 1.5 * s, hb: Math.max(0.08, v.hb * (1 + r.g() * 0.1 * s)) });
// One key (or a pair of them): what is wanted in, what is down out
function finger(r) {
  let now = 0, goal = 0, at = 0, t = 9;
  const f = (want) => {
    t += dt;
    if (want !== goal) { goal = want; at = Math.max(0, 0.02 + r.g() * 0.015); } else at -= dt;
    if (goal !== now && at <= 0 && t > (now && goal ? 0.04 : 0.08)) { f.n++; if (now && goal) { now = 0; at = 0.03 + r() * 0.03; t = 0.05; } else { now = goal; t = 0; } }
    return now;
  };
  f.n = 0;
  return f;
}
// One slide from kmh: 'hold' it for 5 s; 'swap' sides after 1.8 s and hold the other for the rest of 5.8; 'exit': straight again after 1.6
function drive(kmh, v, w, r, mode) {
  const car = createCar(spec, { x: 0, z: 0, yaw: 0 }), side = r() < 0.5 ? 1 : -1, beta = () => betaOf(car) * side;
  const keys = (k) => ({ left: k < 0 ? 1 : 0, right: k > 0 ? 1 : 0 });
  car.tyres = tyres; car.vx = kmh / 3.6;
  for (let t = 0; t < 0.3; t += dt) stepCar(car, { up: 0.6 }, w, dt);
  for (let t = 0; t < 2 && beta() < v.start; t += dt) stepCar(car, { ...keys(side), handbrake: t < v.hb ? 1 : 0, up: t < v.hb ? v.hbGas : 1 }, w, dt);
  if (beta() < v.start) return { held: 0, back: 0 };
  const wheel = finger(r), pedal = finger(r), brake = finger(r), log = [], T = { hold: 5, swap: 5.8, exit: 4.2 }[mode];
  let see = r.u(0.16, 0.24), off = 0, blur = 0, kw = 0, gw = 1, dir = 1, held = 0, back = 0, straight = 0, over = 0, wait = 0, hT = -1;
  for (let t = 0; t < T; t += dt) {
    if (mode === 'swap' && t > 1.8) dir = -1;
    const exit = mode === 'exit' && t > 1.6;
    if (r() < dt * 4) { see = r.u(0.16, 0.24); off = r.g() * 1.5; blur = 1 + r.g() * 0.16; }
    const b0 = beta(); log.push(b0);
    const k = Math.max(0, log.length - 1 - Math.round(see / dt)), b = (log[k] + off) * dir, rt = k > 4 ? (log[k] - log[k - 4]) * dir / (4 * dt) * blur : 0;
    let hq = 0;
    if (exit) { const e = log[k] + off + v.kd * rt; kw = e > 4 ? -1 : e < -4 ? 1 : 0; gw = Math.abs(e) > 12 ? 0 : 1; }
    else {
      const e = b + v.kd * rt - v.want;
      kw = e > v.band ? -dir : e < -v.inn ? dir : (kw === -dir && e > v.band - 3) || (kw === dir && e < -v.inn + 3) ? kw : 0;
      gw = e > v.gas + (gw ? 2 : -2) ? 0 : 1;
      // (the tail in, or coming through the middle on a change of side: the handbrake for a moment, as at the start)
      if (b < 9 && b > -v.hz) { wait += dt; if (hT < 0 && wait > v.hw) hT = 0; } else { wait = 0; if (b >= 9) hT = -1; }
      if (hT >= 0) { hT += dt; if (hT < v.hb) { hq = 1; kw = dir; } else if (hT > v.hb + 0.6) { hT = -1; wait = 0; } }
    }
    const key = wheel(kw), hb = brake(hq), gas = pedal(hb ? v.hbGas : gw);
    stepCar(car, { ...keys(key * side), up: gas, handbrake: hb }, w, dt);
    if (car.vx < 3 || Math.abs(b0) > 85) return { spun: 1, held, back };
    if (exit) { over = Math.min(over, b0); straight = Math.abs(b0) < 5 ? straight + dt : 0; if (straight > 0.4) return { ok: over > -14, held, back }; }
    else if (b0 * dir > 12) { held += dt; if (dir < 0) back += dt; }
  }
  return { ok: mode === 'hold' ? held > 4.2 : mode === 'swap' && back > 2, held, back, keys: wheel.n / T };
}
const TESTS = [[60, 'hold'], [85, 'hold'], [110, 'hold'], [55, 'swap'], [80, 'swap'], [100, 'swap'], [70, 'exit'], [105, 'exit']];
const worth = (x, m) => m === 'exit' ? (x.ok ? 1 : x.spun ? 0 : 0.3) : (x.ok ? 0.4 : 0) + 0.6 * Math.min(1, m === 'hold' ? x.held / 5 : (x.held + x.back) / 7.2);
const mark = (w, v, s, reps) => { let a = 0; TESTS.forEach(([k, m], i) => { for (let j = 0; j < reps; j++) { const r = rng(s * 1009 + i * 131 + j * 17); a += worth(drive(k + r.u(-5, 5), v, w, r, m), m); } }); return a / reps / TESTS.length; };
const best = (L) => L.sort((a, b) => b[0] - a[0]);
for (const [lock, rate] of sets) {
  const w = world(lock, rate);
  let L = Array.from({ length: 90 }, (_, i) => { const v = pick(rng(7919 + i * 13)); return [mark(w, v, 1, 1), v]; });
  for (let g = 0; g < 3; g++) {
    L = best(L).slice(0, 10).map(([, v]) => [mark(w, v, 50 + g, 2), v]);
    for (const [, v] of best([...L]).slice(0, 6)) for (let k = 0; k < 4; k++) { const x = bent(v, rng(g * 100 + k * 7 + Math.round(v.want * 100)), 1.6); L.push([mark(w, x, 50 + g, 2), x]); }
  }
  const ways = best(best(L).slice(0, 5).map(([, v]) => [mark(w, v, 900, 5), v])).slice(0, 2).map((x) => x[1]);
  const out = TESTS.map(([k, m], i) => Array.from({ length: N }, (_, j) => { const r = rng(7e6 + j * 101 + i * 7); return drive(k + r.u(-6, 6), bent(ways[j % 2], r), w, r, m); }));
  const pc = (i, f) => `${(out[i].filter(f).length / N * 100).toFixed(0).padStart(3)}`, all = out.flat();
  console.log(`${spec.short.padEnd(13)} ${tyres.padEnd(6)} lock ${lock}, ${rate ? `${rate} degrees a second` : 'the game\'s own speed'}:  holds 5 s from 60, 85, 110 km/h ${[0, 1, 2].map((i) => pc(i, (x) => x.ok)).join(' ')} %   changes sides at 55, 80, 100 ${[3, 4, 5].map((i) => pc(i, (x) => x.ok)).join(' ')} %   straight again from 70, 105 ${[6, 7].map((i) => pc(i, (x) => x.ok)).join(' ')} %   spun ${(all.filter((x) => x.spun).length / all.length * 100).toFixed(0)} %`);
}
