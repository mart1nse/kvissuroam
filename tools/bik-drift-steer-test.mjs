// Ahvenisto's quick steering on the way to Biķernieki's drift course (src/race/bikdriftsteer.js; Martin, 2 Jan 2027): every way in and out of it, for a
// gate at two places, and that the wheels turn as they are to with it and without it.
//
//   node tools/bik-drift-steer-test.mjs        (no page, some seconds)
import { readFileSync } from 'node:fs';
import { createServer } from 'vite';
import { createCar, stepCar } from '../src/cars/physics.js';
import { CARS } from '../src/cars/specs.js';

const vite = await createServer({ configFile: false, root: new URL('..', import.meta.url).pathname, server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, logLevel: 'error' });
const M = await vite.ssrLoadModule('/src/race/bikdriftsteer.js'), { BIKRX_RX } = await vite.ssrLoadModule('/src/race/bikrxrules.js'), { SPEED_RX } = await vite.ssrLoadModule('/src/race/speedwayrules.js');
const LAP = (await vite.ssrLoadModule('/src/race/bikernieki.json')).default, DRIFT = (await vite.ssrLoadModule('/src/world/riga/bikernieki-drift.json')).default;
const GATE_NOW = +/export const GATE = (\d+)/.exec(readFileSync(new URL('../src/world/riga/bikgate.js', import.meta.url), 'utf8'))[1];      // (that file wants a page)
const R = Math.PI / 180, usual = { rate: 70 * R, from: 20 * R }, quick = { rate: 90 * R, from: 0.1 };
let bad = 0;
const say = (ok, what, more = '') => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'BAD '} ${what}${more ? ': ' + more : ''}`); };

// a way driven at some 0.7 m a step; what the steering was at each metre of it
const P = LAP.pts, N = P.length, at = (m) => { const f = ((m / 2) % N + N) % N, i = Math.floor(f), k = f - i, a = P[i], b = P[(i + 1) % N]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; };
const lap = (from, to, side = 0) => { const o = [], d = to > from ? 0.7 : -0.7; for (let m = from; d > 0 ? m < to : m > to; m += d) { const a = at(m), b = at(m + 1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; o.push([a[0] - (b[1] - a[1]) / l * side, a[1] + (b[0] - a[0]) / l * side, m]); } return o; };
const thin = (pts, closed = false) => { const o = []; for (let i = 0; i < pts.length - (closed ? 0 : 1); i++) { const a = pts[i], b = pts[(i + 1) % pts.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / 0.7)); for (let k = 0; k < n; k++) o.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } return o; };

for (const gate of [...new Set([GATE_NOW, 2966, 3160])]) {
  console.log(`\nthe gate at metre ${gate}${gate === GATE_NOW ? ' (as it stands)' : ''}`);
  const world = {}, make = () => M.createDriftSteer(world, { gate, usual, quick });
  const drive = (S, way) => way.map(([x, z]) => { S.step(x, z); return S.share; });
  const whole = (S) => S.share === 1 && Math.abs(world.oppRate - quick.rate) < 1e-12 && Math.abs(world.oppFrom - quick.from) < 1e-12, none = (S) => S.share === 0 && world.oppRate === usual.rate && world.oppFrom === usual.from;
  const LEN = 2 * N, point = gate + M.PAST;

  // from the start before the gate, or round the whole lap with the clock running: on at the point, off over the line
  for (const [what, from] of [['from the start before the gate', gate - 14], ['a whole lap, and the next one', 10]]) for (const side of [-7, 0, 7]) {
    const S = make(), way = lap(from, LEN + 200, side), k = drive(S, way), on = way[k.findIndex((q) => q === 1)]?.[2], first = k.findIndex((q, i) => way[i][2] > LEN - 20 && q < 1), gone = k.findIndex((q, i) => i > first && q === 0);
    const step = Math.max(...k.slice(first - 1, gone + 1).map((q, i, a) => i ? a[i - 1] - q : 0));
    say(Math.abs(on - point) < 1.5 && k.every((q, i) => way[i][2] < point - 1 ? q === 0 : way[i][2] > point + 1 && way[i][2] < LEN - 1.5 ? q === 1 : true) && Math.abs(way[first][2] - LEN) < 1.5 && Math.abs(way[gone][2] - LEN - M.EASE) < 2.5 && step < 0.05 && none(S),
      `${what}, ${side} m beside the middle`, `quick from metre ${on?.toFixed(0)} to the line (${(way[first][2] - LEN).toFixed(1)} m), usual again ${(way[gone][2] - LEN).toFixed(0)} m past it`);
  }
  // round the drift course and out on the circuit to the line
  {
    const S = make(), metre = (p) => { let b = 1e9, i = 0; P.forEach((q, j) => { const d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d < b) { b = d; i = j; } }); return 2 * i; };
    const i0 = DRIFT.mid.findIndex((p) => metre(p) >= Math.max(point + 10, 3166)), m0 = metre(DRIFT.mid[i0]), m1 = metre(DRIFT.mid.at(-1));
    drive(S, lap(gate - 14, m0));
    say(drive(S, thin(DRIFT.mid.slice(i0))).every((q) => q === 1), 'the whole drift course');
    say(drive(S, lap(m1, LEN - 1)).every((q) => q === 1), 'and on to the line after it');
    drive(S, lap(LEN - 1, LEN + 40));
    say(none(S), 'the usual one after the line');
  }
  // the other tracks, their own way and the other, and the circuit backwards
  for (const [what, way] of [['the rallycross', thin(BIKRX_RX.P, true)], ['the speedway', thin(SPEED_RX.P, true)], ['the circuit backwards', lap(LEN, 0)]]) { const S = make(); say(drive(S, way).every((q) => q === 0), `never on ${what}`); }
  for (const [what, L] of [['the circuit\'s', M.LINES[0]], ['the rallycross\'s', M.LINES[1]], ['the speedway\'s', M.LINES[2]]]) for (const d of [1, -1]) {
    // (the car is beside that line as if it had come there with the quick steering on, by a way nobody thought of)
    const S = make(); drive(S, lap(gate - 14, point + 30)); const x = (L[0] + L[2]) / 2, z = (L[1] + L[3]) / 2, [cx, cz] = at(point + 30), ahead = [];
    for (let m = 0; m < 1; m += 0.5 / Math.hypot(x - L[4] * 8 * d - cx, z - L[5] * 8 * d - cz)) ahead.push([cx + (x - L[4] * 8 * d - cx) * m, cz + (z - L[5] * 8 * d - cz) * m]);
    drive(S, ahead); const before = S.on; drive(S, thin([[x - L[4] * 8 * d, z - L[5] * 8 * d], [x + L[4] * 45 * d, z + L[5] * 45 * d]])); say(none(S), `${what} line crossed ${d > 0 ? 'its own' : 'the other'} way`, before ? 'switched off there' : 'off already on the way');
  }
  // back over the point, put somewhere, moved without a word, off into the city
  { const S = make(); drive(S, lap(gate - 14, point + 40)); const a = whole(S); drive(S, lap(point + 40, point - 35)); say(a && none(S), 'turned round and back over the point'); drive(S, lap(point - 35, point + 5)); say(whole(S), 'and on again over it'); }
  { const S = make(); drive(S, lap(gate - 14, point + 40)); S.placed(); say(none(S), 'put somewhere: the usual one at once'); drive(S, lap(point + 60, point + 200)); say(none(S), 'and it stays so past the point'); }
  { const S = make(); drive(S, lap(gate - 14, point + 40)); S.step(0, 0); say(none(S), 'moved away without a word'); }
  { const S = make(); drive(S, lap(gate - 14, point + 60)); const [x, z] = at(point + 60), [u, v] = at(point + 61), k = drive(S, thin([[x, z], [x - (v - z) * 140, z + (u - x) * 140]])), h = make(); drive(h, lap(gate - 14, point + 60)); const q = drive(h, thin([[x, z], [x + (v - z) * 140, z - (u - x) * 140]])); say(k.at(-1) === 0 || q.at(-1) === 0, 'driven off into the country', `off after ${(0.7 * k.findIndex((s) => s === 0)).toFixed(0)} and ${(0.7 * q.findIndex((s) => s === 0)).toFixed(0)} m`); }
  // the DRIFT button
  { const S = make(), [x, z] = at(gate - 14); S.placed(); S.begin(x, z); say(none(S), 'DRIFT with its start before the point'); S.step(x, z); drive(S, lap(gate - 14, point + 2)); say(whole(S), 'and quick from the point on'); }
  { const S = make(), [x, z] = at(point + 30); S.placed(); S.begin(x, z); say(whole(S), 'DRIFT with its start past the point: at once'); S.step(x, z); drive(S, lap(point + 30, point + 90)); say(whole(S), 'and it stays'); }
}

// the wheels: a slide held by the physics with a key against it, how fast they turn
const fake = (o) => ({ meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, q) => q, wheelGround: true, oppLock: 60 * R, oppLockRwd: 70 * R, oppLockHot: 85 * R, hotKw: 150, ...o });
const spec = CARS.m3;
const turn = (o) => { const w = fake(o), car = createCar(spec, { x: 0, z: 0, yaw: 0 }); car.vx = 22; car.vy = 0; car.tyres = 'road'; for (let t = 0; t < 0.9; t += 1 / 120) stepCar(car, { right: 1, left: 0, up: 1, down: 0, hand: t > 0.3 ? 1 : 0 }, w, 1 / 120); const a = [], s0 = car.steer; for (let i = 0; i < 24; i++) { stepCar(car, { left: 1, right: 0, up: 1, down: 0 }, w, 1 / 120); a.push(car.steer); } return { a, slip: car.slipR / R, rate: Math.abs(a.at(-1) - s0) / (24 / 120) / R }; };
const was = turn({ oppRate: usual.rate, oppFrom: usual.from }), same = { world: {} };
M.createDriftSteer(same.world, { gate: GATE_NOW, usual, quick });
const now = turn(same.world), hml = turn({ oppRate: 90 * R }), fast = turn({ oppRate: quick.rate, oppFrom: quick.from });
say(was.a.every((q, i) => q === now.a[i]), 'off: the wheels turn as they did, to the last figure');
say(hml.a.every((q, i) => Math.abs(q - fast.a[i]) < 1e-9), 'on: as in Ahvenisto\'s stadium area', `${was.rate.toFixed(0)} degrees a second before, ${fast.rate.toFixed(0)} now, at ${Math.abs(fast.slip).toFixed(0)} degrees of slide`);
await vite.close();
console.log(bad ? `\n${bad} BAD` : '\nall as it is to be');
process.exit(bad ? 1 : 0);
