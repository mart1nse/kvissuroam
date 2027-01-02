// The walls and tyre banks that give beside Biķernieki's rallycross track (src/world/riga/bikbays.js; Martin, 29 Dec 2026: "soft so they compress a
// little", "a bit like the ahvenisto soft walls but perhaps not that much") and the strapped walls of tyres beside its drift course (bikpacks.js; 2 Jan 2027: "soften the tire
// stacks"). No page, some seconds; the walls and what stands firm behind them are
// the game's own, at their places, beside the firm walls of before (`hard`: the same boxes brought forward to the cloth).
//  - every wall, square on at 25 and 90 km/h and at an angle: it gives, never further than its room, no car comes out behind it;
//  - what stays: hardly anything of a bank's push, about half of a wall's; at rest soon; the garage puts it all back;
//  - a car that only touches one in passing goes on, its ends too;
//  - leaning on the wall round a bend on full throttle is no quicker than the road, as it was along firm ones;
//  - the strapped ones from behind and at both ends as well, and nobody gets through one at 200 km/h.
//   node tools/bik-gives-test.mjs [log]
import { createServer } from 'vite';

globalThis.location = { search: '?riga=1&city=riga', href: 'http://localhost/?riga=1&city=riga', hostname: 'localhost' };
const vite = await createServer({ configFile: false, root: new URL('..', import.meta.url).pathname, server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] } });
const load = (f) => vite.ssrLoadModule(f);
const { bikGives } = await load('/src/world/riga/bikbays.js'), { default: PLAN, SETS } = await load('/src/world/riga/bikplan.js');
const { createCar, stepCar } = await load('/src/cars/physics.js'), { tickTyreWalls, mendTyreWalls } = await load('/src/cars/tyrewall.js'), { CARS } = await load('/src/cars/specs.js');
const DT = 1 / 60, LOG = process.argv.includes('log');
let fails = 0;
const ok = (c, what) => { if (!c) { fails++; console.log('  FAIL', what); } };

// flat ground with the plan's boxes, those in front of a car's own height; the giving walls or, `hard`, boxes at their faces; `set`: what comes and goes is up (bikswitch.js)
function worldOf(hard, set) {
  const boxes = [...PLAN.solids, ...(set ? SETS[set] : [])].map(([x, z, yaw, hx, hz, tall]) => ({ x, z, yaw, hx, hz, base: 0, top: 1.2, tall }));
  const W = { meta: { riverLevel: -10 }, wheelGround: true, waterLevelAt: () => -100, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt: () => 0, floorAt: () => 0, kerbAt: () => 0, surfaceAt: () => 1, addBump() {}, addSolids(l) { for (const b of l) boxes.push({ base: 0, top: 1.2, ...b }); },
    solidsNear(x, z, reach, out) { out.length = 0; for (const b of boxes) if (Math.abs(b.x - x) <= reach + b.hx + b.hz && Math.abs(b.z - z) <= reach + b.hx + b.hz) out.push(b); return out; } };
  bikGives(hard ? { addBump() {}, set bikGives(v) { W.runs = v; } } : W);
  if (!hard) W.runs = W.bikGives;
  else for (const r of W.runs) if (!r.set || r.set === set) for (const b of r.foot || r.bays) boxes.push(r.foot ? { ...b, base: 0, top: 1.2 } : { x: b.x + Math.sin(b.yaw) * 0.3, z: b.z + Math.cos(b.yaw) * 0.3, yaw: b.yaw, hx: b.half, hz: 0.3, base: 0, top: 1.2 });
  for (const r of W.runs) { r.W.off = !!r.set && r.set !== set; if (r.set === set && set) W.addSolids(r.ramps); }
  W.soft = !hard;
  return W;
}
const worlds = {}, pair = (set) => (worlds[set || ''] ||= [worldOf(false, set), worldOf(true, set)]), { runs } = pair()[0];
const dent = (T) => { let m = 0; for (let i = 0; i < T.n; i++) m = Math.max(m, Math.hypot(T.dx[i], T.dz[i])); return m; };

// (a strapped wall's other sides as bays of their own: its back, and its end at the bay's right or left)
const backOf = (b, K) => ({ ...b, x: b.x + Math.sin(b.yaw) * K.deep, z: b.z + Math.cos(b.yaw) * K.deep, yaw: b.yaw + Math.PI, of: b });
const endOf = (b, K, way) => ({ ...b, x: b.x + way * b.half * Math.cos(b.yaw) + (Math.sin(b.yaw) * K.deep) / 2, z: b.z - way * b.half * Math.sin(b.yaw) + (Math.cos(b.yaw) * K.deep) / 2, yaw: b.yaw - (way * Math.PI) / 2, half: K.deep / 2, of: b });

// a car into bay b of run r, `angle` off its line, its corner 0.3 m from it; gas: on the throttle all the way
function hit(world, r, b, id, kmh, angle, gas, secs, along = false, bare = false) {
  if (bare) world.runs[r].W.off = true;
  const bx = Math.sin(b.yaw), bz = Math.cos(b.yaw), run = world.runs[r], bays = b.of ? [b] : run.bays;
  // (along the wall the way its longer part lies; a set's run is another world's than the list's, so its bay is known by its place)
  const way = bays.findIndex((q) => q === b || (q.x === b.x && q.z === b.z)) < bays.length / 2 ? (b.back ? -1 : 1) : (b.back ? 1 : -1), tx = bz * way, tz = -bx * way, a = angle * Math.PI / 180, dx = bx * Math.sin(a) + tx * Math.cos(a), dz = bz * Math.sin(a) + tz * Math.cos(a);
  const car = createCar(CARS[id], { x: 0, z: 0, yaw: Math.atan2(dx, -dz), y: 0 }), far = 0.3 + Math.sin(a) * car.halfLen + Math.cos(a) * car.halfWid;
  car.crashDice = 0.3; car.x = b.x - bx * far; car.z = b.z - bz * far; car.vx = kmh / 3.6;
  let most = 0, deep = -9, jolt = 0, v = car.vx;
  for (let t = 0; t < secs; t += DT) {
    stepCar(car, { up: gas ? 1 : 0, down: 0 }, world, DT); tickTyreWalls(world, car, DT);
    if (run.W.n && world.soft) most = Math.max(most, dent(run.W));
    const w = Math.hypot(car.vx, car.vy); jolt = Math.max(jolt, (v - w) / DT / 9.81); v = w;
    for (const q of bays) { const u = (car.x - q.x) * Math.cos(q.yaw) - (car.z - q.z) * Math.sin(q.yaw); if (Math.abs(u) < q.half - 0.5) deep = Math.max(deep, (car.x - q.x) * Math.sin(q.yaw) + (car.z - q.z) * Math.cos(q.yaw)); }
    // (`along`: until it is past the wall's end, whatever it meets out there)
    if (along && !bays.some((q) => Math.abs((car.x - q.x) * Math.cos(q.yaw) - (car.z - q.z) * Math.sin(q.yaw)) < q.half + 0.5)) break;
    if (!Number.isFinite(car.x + car.yaw + v)) { ok(false, 'not a number'); break; }
  }
  if (bare) world.runs[r].W.off = false;
  const end = v * 3.6; let rest = 0;
  car.x += 900;
  if (world.soft) for (; run.W.wake.length && rest < 8; rest += DT) tickTyreWalls(world, car, DT);
  const left = world.soft ? dent(run.W) : 0;
  mendTyreWalls(world);
  if (world.soft) ok(dent(run.W) === 0, 'the garage puts it back');
  return { most, left, end, deep, jolt, rest };
}

// a car along a wall from its first bay to its last, km/h on average (0: it never got there)
function ride(world, line, id, v0) {
  const b = line[0], o = line[1], e = line[line.length - 1], l = Math.hypot(o.x - b.x, o.z - b.z), car = createCar(CARS[id], { x: 0, z: 0, yaw: Math.atan2((o.x - b.x) / l, -(o.z - b.z) / l), y: 0 });
  car.crashDice = 0.3; car.x = b.x - Math.sin(b.yaw) * (car.halfWid + 0.15); car.z = b.z - Math.cos(b.yaw) * (car.halfWid + 0.15); car.vx = v0;
  let t = 0, there = false;
  for (; t < 12 && !there; t += DT) { stepCar(car, { up: 1, down: 0 }, world, DT); tickTyreWalls(world, car, DT); there = (car.x - e.x) ** 2 + (car.z - e.z) ** 2 < 9; }
  mendTyreWalls(world);
  return there ? (line.slice(1).reduce((s, q, i) => s + q.half + line[i].half, 0) / t) * 3.6 : 0;
}

console.log(`${runs.length} runs, ${runs.reduce((s, r) => s + r.bays.length, 0)} bays`);
const sums = {};
runs.forEach((run, r) => {
  const [soft, hard] = pair(run.set), long = run.bays.reduce((s, b) => s + 2 * b.half, 0);
  const key = run.kind.startsWith('rx') && run.kind !== 'rxbank' ? 'cloth' : run.kind, S = (sums[key] ||= { n: 0, most: 0, left: 0, slow: 0, jolt: 0, was: 0 });
  for (const b of [run.bays[0], run.bays[run.bays.length >> 1], run.bays[run.bays.length - 1]]) {
    const at = `${run.kind} (${b.x.toFixed(0)}, ${b.z.toFixed(0)})`, one = hit(soft, r, b, 'm3', 90, 90, false, 2), slow = hit(soft, r, b, 'w201', 25, 90, false, 2), was = hit(hard, r, b, 'w201', 25, 90, false, 2), side = hit(soft, r, b, 'focus' in CARS ? 'focus' : 'm3', 70, 30, true, 2);
    if (LOG) console.log(at, JSON.stringify({ one, slow, side }, (k, v) => (typeof v === 'number' ? +v.toFixed(2) : v)));
    // (something firm of its own stands before that bay: the rallycross's bundle by the last corner)
    if (one.most === 0 && hit(soft, r, b, 'm3', 90, 90, false, 0.3, false, true).jolt > 5) { console.log(`${at}: something else stands before it, left out`); continue; }
    // (behind a wall's last metres a board may stand, where it meets something firm: `rampAt`)
    ok(one.most > run.K.room * (run.ramps.some((q) => (q.x - b.x) ** 2 + (q.z - b.z) ** 2 < 4) ? 0.2 : 0.8) && one.most < run.K.room * (run.K.ring ? 1.3 : 1) + 0.06, `${at}: pushed ${one.most.toFixed(2)} m at 90 km/h`);
    ok(slow.most > 0.08, `${at}: hardly gives at 25 km/h (${slow.most.toFixed(2)})`);
    ok(Math.max(one.deep, side.deep) < 0, `${at}: a car came out behind it`);
    ok(one.left < (run.K.keep + 0.12) * one.most, `${at}: ${one.left.toFixed(2)} of ${one.most.toFixed(2)} stays`);
    ok(one.rest < 7, `${at}: does not come to rest`);
    // (but where a tight bend leaves no room for a car before it, which then begins inside the wall's other bays)
    if (slow.jolt > was.jolt * 0.7) { ok(hit(soft, r, b, 'w201', 25, 90, false, 0.03).jolt > 5, `${at}: ${slow.jolt.toFixed(1)} g, the firm one ${was.jolt.toFixed(1)}`); slow.jolt = 0; }
    S.n++; S.most = Math.max(S.most, one.most); S.left = Math.max(S.left, one.left); S.slow = Math.max(S.slow, slow.most); S.jolt = Math.max(S.jolt, slow.jolt); S.was = Math.max(S.was, was.jolt);
  }
  // a strapped one from behind, at its ends, and far too fast: it gives there as well, and nobody comes out on the other side
  if (run.pack) {
    const last = run.bays.length - 1, mid = run.bays[run.bays.length >> 1], room = run.K.behind * (run.K.ring ? 1 : run.K.room / run.K.behind), at = `${run.kind} (${mid.x.toFixed(0)}, ${mid.z.toFixed(0)})`;
    const open = (q) => hit(soft, r, q, 'w201', 40, 90, false, 0.06, false, true).jolt < 5;          // (nothing else stands there)
    const back = hit(soft, r, backOf(mid, run.K), 'm3', 90, 90, false, 2), through = [hit(soft, r, mid, 'lfa', 200, 90, true, 1.5), hit(soft, r, backOf(mid, run.K), 'lfa', 200, 90, true, 1.5), hit(soft, r, mid, 'lfa', 200, 45, true, 1)];
    const ends = [endOf(run.bays[0], run.K, run.bays[0].back ? 1 : -1), endOf(run.bays[last], run.K, run.bays[last].back ? -1 : 1)].filter(open).map((e) => hit(soft, r, e, 'w201', 40, 90, false, 1.5));
    if (LOG) console.log(at, 'back', JSON.stringify(back, (k, v) => (typeof v === 'number' ? +v.toFixed(2) : v)), 'ends', ends.map((e) => `${e.most.toFixed(2)} m ${e.jolt.toFixed(0)} g`).join(', '), 'at 200', through.map((e) => `${e.deep.toFixed(2)}`).join(', '));
    if (open(backOf(mid, run.K))) ok(back.most > room * 0.8 && back.most < run.K.room * 1.3 + 0.06, `${at}: pushed ${back.most.toFixed(2)} m from behind`);
    ok(Math.max(back.deep, ...through.map((e) => e.deep)) < 0, `${at}: a car got through it (${[back, ...through].map((e) => e.deep.toFixed(2)).join(', ')})`);
    for (const e of ends) ok(e.most > 0.1, `${at}: an end hardly gives (${e.most.toFixed(2)} m, ${e.jolt.toFixed(0)} g)`);
  }
  // touched in passing it slows a car and lets it go on (30 Dec 2026, Martin: "some very sticky prts"): never under some half of its speed 1.2 s later, unless a firm wall there stops it as well
  if (run.bays.length > 2) for (const b of [run.bays[0], run.bays[run.bays.length >> 1]]) for (const [kmh, angle] of [[80, 10], [80, 20], [60, 30]]) {
    const v = hit(soft, r, b, 'm3', kmh, angle, true, 1.2, true).end;
    if (v < kmh * 0.45) { const w = hit(hard, r, b, 'm3', kmh, angle, true, 1.2, true).end; ok(w < kmh * 0.45, `${run.kind} (${b.x.toFixed(0)}, ${b.z.toFixed(0)}): ${kmh} km/h at ${angle} degrees and it is held, ${v.toFixed(0)} left (a firm one ${w.toFixed(0)})`); }
  }
  // round the outside of a bend on full throttle, held by the wall alone, both ways: no quicker than the road takes it (1.1 g)
  const B = run.bays, way = B.length > 1 && B[1].back ? [...B].reverse() : B, turn = way.reduce((t, b, i) => t + (i ? Math.atan2(Math.sin(b.yaw - way[i - 1].yaw), Math.cos(b.yaw - way[i - 1].yaw)) : 0), 0), R = long / Math.abs(turn);
  if (turn < 0.6 || B.length < 5) return;
  const road = Math.sqrt(9.81 * 1.1 * R) * 3.6;
  for (const id of ['m3', 'gt3rs']) for (const line of [way, [...way].reverse()]) {
    const said = [soft, hard].map((world) => ride(world, line, id, (road / 3.6) * 1.1));
    ok(said[0] <= road * 1.02, `${run.kind}: ${id} goes round along the wall at ${said[0].toFixed(0)} km/h, the road ${road.toFixed(0)}`);
    console.log(`${run.kind}, ${long.toFixed(0)} m of a bend of ${R.toFixed(0)} m, ${id} leaning on it all the way: ${said[0] ? `${said[0].toFixed(0)} km/h` : 'does not get round'}; the firm one ${said[1].toFixed(0)}, the road ${road.toFixed(0)}`);
  }
});
for (const [k, S] of Object.entries(sums)) console.log(`${k.padEnd(10)} ${S.n} places: 25 km/h ${(S.slow * 100).toFixed(0)} cm, ${S.jolt.toFixed(1)} g (firm ${S.was.toFixed(1)}); 90 km/h ${(S.most * 100).toFixed(0)} cm, ${(S.left * 100).toFixed(0)} stay`);
console.log(fails ? `${fails} FAILED` : 'all right');
await vite.close();
process.exit(fails ? 1 : 0);
