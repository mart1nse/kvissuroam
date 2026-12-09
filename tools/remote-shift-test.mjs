// Another car's gear changes heard as our own (Martin 9 Dec 2026: "replays and watching are missing the gear change
// sounds"). Run: node tools/remote-shift-test.mjs [car ids]
// Each car is floored for 15 s on a flat road, then braked flat out to 30 km/h. Our own car's gear change sounds
// (src/audio-shift.js createShiftSound, stepped as the page does) are counted: upshift bites, downshift blips, clunks.
// The same drive is sent as positions are (10 a second, the pedal lifted through each change as multiplayer.js poseNow
// sends it, the gear in the flags), played back 0.1 s late in between the positions as another car is, and heard by
// remoteShift 30 times a second: once with the gear sent, once without it (a replay from before 9 Dec, read off the
// revs). With the gear sent each change heard on ours must be heard, within 0.15 s, and nothing heard but a real change
// (a second downshift in the tail of the first's blip may be heard on its own); read off the revs, at most one change
// missed or made up on the way up and two on the way down.
import { CARS, CAR_ORDER } from '../src/cars/specs.js';
import { createCar, stepCar, speedKmh } from '../src/cars/physics.js';
import { createShiftSound, remoteShift } from '../src/audio-shift.js';

const w = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o };
const dt = 1 / 120;
const ids = process.argv[2] ? process.argv[2].split(',') : CAR_ORDER.filter((id) => CARS[id].engine.type !== 'ev' && CARS[id].gears.length > 1);
let ok = true;
// the sounds' events: [t, kind] (up: an upshift's bite, down: a downshift's blip)
function events(list, sh, t, ev) {
  if (sh.clunk?.up) ev.push([t, 'up']);
  if (sh.blip > 0.3 && !(list.blip > 0.3)) ev.push([t, 'down']);   // (a blip's throttle snapping open, on another's tail too)
  list.blip = sh.blip;
}
const fmt = (ev) => ev.map(([t, k]) => `${k}@${t.toFixed(2)}`).join(' ');
for (const id of ids) {
  const spec = CARS[id], car = createCar(spec, { x: 0, z: 0, yaw: 0 });
  const own = createShiftSound(), sent = remoteShift(), read = remoteShift();
  const evOwn = [], evSent = [], evRead = [], st = [{}, {}, {}];
  const poses = [], real = [];
  let gear = car.gear;
  let t = 0, nextSend = 0, nextOwn = 0, nextRemote = 0.1, shiftHold = 0, braking = false, slowAt = 0;
  while (t < 40) {
    if (!braking && (t > 15 || speedKmh(car) > 250)) braking = true;
    if (braking && !slowAt && speedKmh(car) < 30) slowAt = t;
    if (slowAt && t > slowAt + 0.5) break;
    // (the last half second rolling, so the last change sent is heard too; ours none after the slow point)
    stepCar(car, slowAt ? {} : braking ? { down: 1 } : { up: 1 }, w, dt); t += dt;
    shiftHold = car.shiftTimer > 0 ? 0.3 : shiftHold - dt;
    if (car.gear !== gear) { if (!slowAt) real.push([t, car.gear > gear ? 'up' : 'down']); gear = car.gear; }
    if (t >= nextOwn) { nextOwn += 1 / 60; const sh = own.step(car, t); if (!slowAt) events(st[0], sh, t, evOwn); }
    if (t >= nextSend) {
      nextSend += 0.1;
      poses.push({ t, vx: car.vx, vy: car.vy, rpm: car.rpm, throttle: shiftHold > 0 ? 0 : car.throttle || 0, slipV: car.slipV || 0, revCut: car.revCut > 0 ? 1 : 0, gear: car.gear });
    }
    // (played back 0.1 s late, in between the two positions round that moment; the flags from the nearer one)
    if (t >= nextRemote && poses.length > 1) {
      nextRemote += 1 / 30;
      const tp = t - 0.1;
      let i = poses.length - 2;
      while (i > 0 && poses[i].t > tp) i--;
      const a = poses[i], b = poses[i + 1], f = Math.max(0, Math.min(1, (tp - a.t) / (b.t - a.t)));
      const r = { spec, paved: true, reversing: false };
      for (const k of ['vx', 'vy', 'rpm', 'throttle', 'slipV']) r[k] = a[k] + (b[k] - a[k]) * f;
      const n = f < 0.5 ? a : b;
      r.revCut = n.revCut;
      const sh1 = sent.step({ ...r, gear: n.gear }, t), sh2 = read.step({ ...r, gear: 0 }, t);
      if (!slowAt || tp < slowAt) { events(st[1], sh1, tp, evSent); events(st[2], sh2, tp, evRead); }
    }
  }
  const count = (ev, k) => ev.filter((e) => e[1] === k).length;
  // each of ours heard with the gear sent, within 0.15 s
  let matched = 0;
  for (const [t0, k] of evOwn) if (evSent.some(([t1, k1]) => k1 === k && Math.abs(t1 - t0) < 0.15)) matched++;
  const made = evSent.filter(([t1, k1]) => !real.some(([t0, k]) => k === k1 && t1 - t0 > -0.1 && t1 - t0 < 0.3)).length;   // (an upshift's bite is heard 0.12 s into it)
  const sentOk = matched === evOwn.length && !made;
  const readOk = Math.abs(count(evRead, 'up') - count(evOwn, 'up')) <= 1 && Math.abs(count(evRead, 'down') - count(evOwn, 'down')) <= 2;
  if (!sentOk || !readOk) ok = false;
  console.log(`${id.padEnd(10)} ours ${count(evOwn, 'up')} up ${count(evOwn, 'down')} down | sent ${matched}/${evOwn.length} matched${made ? ` (${made} made up)` : ''} ${sentOk ? 'ok' : 'WRONG'} | read ${count(evRead, 'up')} up ${count(evRead, 'down')} down ${readOk ? 'ok' : 'WRONG'}`);
  if (!sentOk || !readOk || process.env.V) console.log(`   ours ${fmt(evOwn)}\n   sent ${fmt(evSent)}\n   read ${fmt(evRead)}`);
}
console.log(ok ? 'ok' : 'FAILED');
