// The start lane's rules (src/race/startlane.js) on the real lap and start spots, without a browser: which spots
// count, a car pulling out of a bay, a slip over a kerb and back, out for long, over the line, and the car put on
// the lane's road some other way (R, the map, the grid); and the ways from Rapla's and Pärnu's spawns to their second
// laps' lines (SUPERMOTO, the rallycross). Usage: node tools/start-lane-unit.mjs
import fs from 'fs';
import { createRequire } from 'module';
import { createStartLane } from '../src/race/startlane.js';
import { slots, BAYS } from '../src/race/startslots.js';

// a lap's track, as createTrack's in src/race/race.js (without a browser)
function trackOf(file) {
  const T = JSON.parse(fs.readFileSync(new URL(`../src/race/${file}.json`, import.meta.url)));
  const P = T.pts, N = P.length, HW = T.hw, spawnI = T.spawn;
  const s = new Float64Array(N), tan = [];
  for (let i = 0; i < N; i++) {
    if (i) s[i] = s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
    const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    tan.push([(b[0] - a[0]) / l, (b[1] - a[1]) / l]);
  }
  // (as createTrack's nearest in src/race/race.js: with a hint, only near it; here every segment otherwise)
  function nearest(x, z, hint = -1) {
    const out = { d: Infinity, d2: Infinity, i: -1, t: 0 };
    const seg = (i) => {
      const a = P[i], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1];
      const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
      const ex = x - a[0] - dx * t, ez = z - a[1] - dz * t, d2 = ex * ex + ez * ez;
      if (d2 < out.d2) { out.d2 = d2; out.i = i; out.t = t; }
    };
    if (hint >= 0) {
      for (let k = -50; k <= 50; k++) seg((hint + k + N) % N);
      if (out.d2 < 900) { out.d = Math.sqrt(out.d2); return out; }
      out.d2 = Infinity;
    }
    for (let i = 0; i < N; i++) seg(i);
    out.d = Math.sqrt(out.d2);
    return out;
  }
  return { T, track: { P, HW, N, s, tan, spawnI, nearest, spawn: { x: P[spawnI][0], z: P[spawnI][1], yaw: Math.atan2(tan[spawnI][0], -tan[spawnI][1]) } } };
}
const { T, track } = trackOf('track'), { P, HW, N, s, tan, spawnI } = track;
// a point on the lap: metres along from track point i (minus: back), metres to the right
function at(i, along = 0, right = 0) {
  let k = (i + N) % N, left = Math.abs(along);
  const dir = along < 0 ? -1 : 1;
  while (left > 0) { const j = (k + dir + N) % N, l = Math.hypot(P[j][0] - P[k][0], P[j][1] - P[k][1]); if (l > left) break; left -= l; k = j; }
  const [tx, tz] = tan[k];
  return { x: P[k][0] + tx * left * dir - tz * right, z: P[k][1] + tz * left * dir + tx * right };
}

let fails = 0;
const check = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) fails++; };
const lane = createStartLane(track, () => null, BAYS);
let now = 0;
const car = { x: 0, z: 0 };
const put = (q) => { car.x = q.x; car.z = q.z; };
// drive the car along a list of points, a frame each 1/60 s and 0.25 m apart; true if it passed through all the way
function drive(pts, { untilOff = false } = {}) {
  let all = true, n = 0;
  for (let k = 1; k < pts.length; k++) {
    const a = pts[k - 1], b = pts[k], steps = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.25));
    for (let q = 1; q <= steps; q++) {
      put({ x: a.x + (b.x - a.x) * q / steps, z: a.z + (b.z - a.z) * q / steps });
      now += 1000 / 60; n++;
      if (!lane.update(car, now)) { all = false; if (untilOff) return { all, n }; }
    }
  }
  return { all, n };
}
const start = { x: track.spawn.x - tan[spawnI][1] * 1.5, z: track.spawn.z + tan[spawnI][0] * 1.5, yaw: track.spawn.yaw };
const spots = slots(track, start);

// 1: every start spot is in the lane or in the bays
const kinds = spots.map((q) => lane.where(q.x, q.z));
check(kinds.filter((k) => k === 'lane').length === 21 && kinds.filter((k) => k === 'bay').length === 5, `start spots: ${kinds.filter((k) => k === 'lane').length} on the lane's road, ${kinds.filter((k) => k === 'bay').length} in the bays`);

// 2: from each bay, pulling out gently (along the bays first, onto the road 25 m on) and on to the line
for (let b = BAYS.from; b <= BAYS.to; b += 7) {
  const from = at(spawnI, b, BAYS.right);
  put(from); lane.begin(from.x, from.z); now += 5000;
  const path = [from];
  for (let a = 2; a <= 25; a += 2) path.push(at(spawnI, b + a, BAYS.right - (BAYS.right - 1.5) * Math.min(1, Math.max(0, (a - 5) / 20)) ** 1.5));
  const end = (T.length - s[spawnI]) - (b + 25) - 2;
  for (let a = 4; a <= end; a += 4) path.push(at(spawnI, b + 25 + a, 1.5));
  const r = drive(path);
  check(r.all && lane.on, `bay ${b} m: pulled out gently along ${25} m of bays and on to the line, passing through all the way`);
}

// 3: from the spot of old straight up the road, over the line: on all the way, over a little past it; back over
// the line the wrong way: still over
{
  put(start); lane.begin(start.x, start.z);
  const path = [start];
  const end = T.length - s[spawnI];
  for (let a = 4; a < end - 1; a += 4) path.push(at(spawnI, a, 1.5));
  const r = drive(path);
  check(r.all, 'spot of old to the line: passing through all the way');
  drive([at(0, -1, 1.5), at(0, 12, 1.5)]);
  check(!lane.on, '12 m past the line: over');
  drive([at(0, 12, 1.5), at(0, -10, 1.5)]);
  check(!lane.on, 'back over the line the wrong way: still over');
}

// 4: a slip over the kerb in the last corner and back: hittable over it, through again once back
{
  const c = 2350;
  put(at(c, -30, 0)); lane.begin(car.x, car.z); lane.update(car, now += 16);
  drive([at(c, -30, 0), at(c, -5, 0)]);
  check(lane.on, 'before the last corner: through');
  drive([at(c, -5, 0), at(c, 0, HW[c] + 1.2)]);
  check(!lane.on, `${(HW[c] + 1.2).toFixed(1)} m right in the corner, over the kerb: hittable`);
  now += 1500; lane.update(car, now);
  check(!lane.on, '1.5 s over the kerb: still hittable');
  drive([at(c, 0, HW[c] + 1.2), at(c, 8, 0)]);
  check(lane.on, 'back on the road within 5 s: through again');
  drive([at(c, 8, 0), at(c, 10, -(HW[c + 5] + 1.5))]);
  now += 6000; lane.update(car, now);
  drive([at(c, 10, -(HW[c + 5] + 1.5)), at(c, 14, 0), at(c, 30, 0)]);
  check(!lane.on, 'over the kerb for 6 s, then back on the road: over until put on the start again');
}

// 5: out of the back of the lane and back
{
  put(at(lane.i0, 10, 1)); lane.begin(car.x, car.z); lane.update(car, now += 16);
  check(lane.on, `back up the street, 10 m from the back of the lane: through`);
  drive([at(lane.i0, 10, 1), at(lane.i0, -6, 1)]);
  check(!lane.on, 'out of the back of the lane: hittable');
  drive([at(lane.i0, -6, 1), at(lane.i0, 6, 1)]);
  check(lane.on, 'in again within 5 s: through');
}

// 6: on the road from a bay, then back into the bays: the bays no longer count
{
  const from = at(spawnI, 0, BAYS.right);
  put(from); lane.begin(from.x, from.z); lane.update(car, now += 16);
  check(lane.on, 'on a bay spot: through');
  now += 60000; lane.update(car, now);
  check(lane.on, 'a minute on the bay spot: still through');
  drive([from, at(spawnI, 12, 1.5)]);
  check(lane.on, 'pulled out onto the road: through');
  drive([at(spawnI, 12, 1.5), at(spawnI, 16, BAYS.right)]);
  check(!lane.on, 'back over the kerb into the bays: hittable');
  now += 6000; lane.update(car, now);
  drive([at(spawnI, 16, BAYS.right), at(spawnI, 24, 1.5)]);
  check(!lane.on, '6 s in the bays, then on the road: over');
}

// 7: put on the lane's road some other way (R, the map, the grid), or somewhere else
{
  lane.end();
  lane.placed(at(spawnI, 40, -1).x, at(spawnI, 40, -1).z);
  check(lane.on, 'put on the lane\'s road 40 m past the start (R): through');
  lane.placed(at(0, -15, 3).x, at(0, -15, 3).z);
  check(lane.on, 'put on the grid just before the line: through');
  lane.placed(at(1000, 0, 0).x, at(1000, 0, 0).z);
  check(!lane.on, 'put further round the lap: over');
  lane.placed(at(spawnI, 7, BAYS.right).x, at(spawnI, 7, BAYS.right).z);
  check(!lane.on, 'put in the bays by R, not from the start: not through');
  const bay = at(spawnI, 7, BAYS.right);
  put(bay); lane.begin(bay.x, bay.z); lane.placed(bay.x, bay.z); lane.update(car, now += 16);
  check(lane.on, 'put on a bay spot by the start (place, then begin): through');
  lane.placed(start.x + 3000, start.z);
  check(!lane.on, 'put far away: over');
}

// 8: Rapla and Pärnu: from every spawn spot, passing through all the way to the kart track's or circuit's line and to the
// second lap's own (Martin 22 Dec 2026, a bus parked before the SUPERMOTO gantry)
{
  const { build } = createRequire(import.meta.url)('esbuild');
  const src = (f) => JSON.stringify(new URL(`../src/${f}`, import.meta.url).pathname);
  const out = await build({ stdin: { contents: `export { courseWay } from ${src('race/startlane.js')}; export { SM_RULES } from ${src('race/smrules.js')}; export { AUDRU_RX } from ${src('race/rxrules.js')};`, resolveDir: '.' }, bundle: true, format: 'esm', write: false, logLevel: 'silent' });
  const { courseWay, SM_RULES, AUDRU_RX } = await import(`data:text/javascript;base64,${Buffer.from(out.outputFiles[0].text).toString('base64')}`);
  const read = (f) => fs.readFileSync(new URL(`../src/${f}`, import.meta.url), 'utf8');
  const main = read('main.js'), from = (re) => +main.match(re)[1];
  // put on a lane's first point and driven along the rest: { put: on there, off: metres not passed through, on: at the end }
  const run = (lane, pts) => {
    let off = 0, clock = 0, c = { ...pts[0] };
    lane.placed(c.x, c.z);
    const put = lane.on;
    for (let k = 1; k < pts.length; k++) {
      const a = pts[k - 1], b = pts[k], n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.25));
      for (let q = 1; q <= n; q++) { c = { x: a.x + (b.x - a.x) * q / n, z: a.z + (b.z - a.z) * q / n }; if (!lane.update(c, clock += 50)) off += 0.25; }
    }
    return { put, off, on: lane.on };
  };
  const xz = ([x, z]) => ({ x, z });
  const course = (R, a, b, side = 0) => { const o = []; for (let i = a; i <= b; i++) { const k = i % R.N, w = side > 0 ? R.WL[k] : side < 0 ? -R.WR[k] : 0; o.push({ x: R.P[k][0] + R.NX[k] * w, z: R.P[k][1] + R.NZ[k] * w }); } return o; };
  {
    const { track } = trackOf('rapla'), home = eval(`(${read('world/rpl/home.js').match(/HOME = (\{[^}]*\})/)[1]})`);
    const t = { ...track, spawnI: track.nearest(home.x, home.z).i };
    const way = courseWay(SM_RULES, from(/RAPLA \? courseWay\(RX_RULES, (\d+)\)/));
    const lane = createStartLane(t, () => null, null, null, way);
    const spots = slots(t, home, false), kart = (q, to) => track.P.slice(track.nearest(q.x, q.z).i + 3, to).map(xz);
    let r = spots.map((q) => run(lane, [q, ...kart(q)]));
    check(r.every((x) => x.put && x.off === 0 && x.on), `Rapla: ${spots.length} spawn spots to KART's line: ${Math.max(...r.map((x) => x.off))} m not passed through`);
    // (off the kart track at its point 454, the gravel's 8; along the course's middle and both borders, to its line)
    for (const [side, what] of [[0, 'the middle'], [1, 'the left border'], [-1, 'the right border']]) {
      r = spots.map((q) => run(lane, [q, ...kart(q, 452), ...course(SM_RULES, 10, SM_RULES.FINISH_I, side)]));
      check(r.every((x) => x.put && x.off === 0 && x.on), `Rapla: from the spawn to SUPERMOTO's line along ${what}: ${Math.max(...r.map((x) => x.off))} m not passed through`);
    }
    r = run(lane, course(SM_RULES, 300, SM_RULES.N + SM_RULES.FINISH_I));
    check(r.put && r.off === 0, `Rapla: put on the bridge, over it to SUPERMOTO's line: ${r.off} m not passed through`);
    lane.placed(...SM_RULES.P[150]);
    check(!lane.on, 'Rapla: put half way round the gravel: not through');
    run(lane, course(SM_RULES, 10, SM_RULES.FINISH_I + 40));
    check(!lane.on, 'Rapla: 40 m past SUPERMOTO\'s line: over');
  }
  {
    const { track } = trackOf('audru'), src2 = read('world/prn/audruhome.js').replace(/^import.*$/m, '').replace(/export function createAudruHome[\s\S]*$/, '').replace(/export const/g, 'const');
    const { HOME, HOME_SLOTS, homeApron } = new Function(`${src2}; return { HOME, HOME_SLOTS, homeApron };`)();
    const t = { ...track, spawnI: track.nearest(HOME.x, HOME.z).i };
    const lane = createStartLane(t, () => null, null, homeApron, courseWay(AUDRU_RX, from(/PARNU \? courseWay\(RX_RULES, (\d+)\)/)));
    {
      const r = [HOME, ...HOME_SLOTS].map((q) => { lane.begin(); return run(lane, [q, ...track.P.slice(track.nearest(q.x, q.z).i + 3).map(xz)]); });
      check(r.every((x) => x.put && x.off === 0 && x.on), `Audru: from the spawn to the circuit's line: ${Math.max(...r.map((x) => x.off))} m not passed through`);
    }
    for (const [side, what] of [[0, 'the middle'], [1, 'the left border'], [-1, 'the right border']]) {
      const r = [HOME, ...HOME_SLOTS].map((q) => { lane.begin(); return run(lane, [q, ...course(AUDRU_RX, 1048, AUDRU_RX.N + AUDRU_RX.FINISH_I, side)]); });
      check(r.every((x) => x.off === 0 && x.on), `Audru: from the spawn to the rallycross's line along ${what}: ${Math.max(...r.map((x) => x.off))} m not passed through`);
    }
    const r = run(lane, course(AUDRU_RX, AUDRU_RX.SPAWN_I, AUDRU_RX.FINISH_I));
    check(r.put && r.off === 0, `Audru: from the RALLYCROSS spot to its line: ${r.off} m not passed through`);
    const c = run(lane, track.P.slice(track.spawnI).map(xz));
    check(c.put && c.off === 0, `Audru: from the AUDRU CIRCUIT spot to its line: ${c.off} m not passed through`);
  }
}

console.log(fails ? `${fails} failed` : 'all ok');
process.exit(fails ? 1 : 0);
