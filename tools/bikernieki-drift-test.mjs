// Biķernieki's drift course (Martin, 1 Jan 2027: "check would it be possible to add also drift track here"; src/race/bikdriftrun.js, bikdriftlap.js,
// src/world/riga/bikswitch.js). Two parts, either alone:
//  - rules (no page, a second): a drive with its tail out from the score line to the loop's end is one run with all six zones, one without a slide is none, one that
//    goes on along the circuit is over without a word, the page and a replay judge alike;
//  - page (a dev server; draw-nothing): nothing solid on the course as its walls stand on a run; a robot drives it on its wheels and meets nothing, the loop's wall across
//    the start straight comes up behind its turn in and goes again after; a slide through it is scored and kept; on a timed lap the pit wall is whole and that piece gone.
//   node --import ./tools/draw-nothing.mjs tools/bikernieki-drift-test.mjs [port=5198] [only=rules|page]
import { createRequire, registerHooks } from 'node:module';
import { readFileSync } from 'node:fs';
registerHooks({ load: (url, ctx, next) => (url.endsWith('.json') ? { format: 'module', shortCircuit: true, source: `export default ${readFileSync(new URL(url))}` } : next(url, ctx)) });
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const ONLY = arg('only', '');
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const C = await import('../src/race/bikdriftrun.js'), { default: D } = await import('../src/world/riga/bikernieki-drift.json'), { default: LAP } = await import('../src/race/bikernieki.json');
const M = D.mid, E = D.edge, S = [0];
for (let i = 1; i < M.length; i++) S[i] = S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]);

// places a tenth of a second apart, [x, z, yaw, s, v]: the tail's outer wheel `gap` m from the road's edge at `ang` degrees wherever a slide is asked for; by the kerb in zone 3
function slide({ gap = 0.6, ang = 38, top = 17, from = C.GATE - 12 } = {}) {
  const out = []; let s = from, v = 9, b = 0, off = 0;
  while (s < C.FINISH + 8) {
    const leg = C.LEGS.findIndex(([p, q], k) => s >= (k ? p - 24 : 47) && s <= q + 4), to = leg < 0 ? b : C.LEGS[leg][2] * ang;
    b += Math.max(-7, Math.min(7, to - b)); if (s < 47) b = 0;
    const i = Math.max(0, S.findIndex((q) => q > s) - 1), t = (s - S[i]) / (S[i + 1] - S[i]), dx = M[i + 1][0] - M[i][0], dz = M[i + 1][1] - M[i][1], l = Math.hypot(dx, dz);
    const side = b >= 0 ? 0 : 1, e = Math.min(8.6, ...E.slice(Math.max(0, i - 2), i + 3).map((q) => q[side])), r = Math.abs(b) * Math.PI / 180;
    let want = s < 47 || !ang ? 0 : (e - gap - Math.sin(r) * 1.3 - Math.cos(r) * 0.8) * (side ? 1 : -1);
    if (ang && s > 226 && s < 256) want = -(E[i][0] - 2.5);                                                  // (the inside one)
    off += Math.max(-0.75, Math.min(0.75, want - off));
    out.push([M[i][0] + dx * t, M[i][1] + dz * t, -dz / l, dx / l, off, b, s, v]);
    v = s > 405 ? Math.max(9, v - 0.5) : Math.min(top, v + 0.5); s += v * 0.1;
  }
  // (no car jumps aside: what it does is eased over 1.3 s, or the judge takes it for a crash)
  const soft = (k) => { for (let n = 0; n < 2; n++) { const w = out.map((q) => q[k]); out.forEach((q, i) => { let a = 0, c = 0; for (let m = -3; m <= 3; m++) if (w[i + m] !== undefined) { a += w[i + m]; c++; } q[k] = a / c; }); } };
  for (const k of [0, 1, 2, 3, 4, 5]) soft(k);
  return out.map(([x, z, nx, nz, o, a, at, w]) => [x + nx * o, z + nz * o, Math.atan2(nz, -(-nx)) + a * Math.PI / 180, at, w]);
}
const judged = (l) => { const a = []; for (const [x, z, y] of l) a.push(Math.round(x * 100), Math.round(z * 100), 0, Math.round(y * 1000)); return C.runOf(a, l.length, 4); };

if (!ONLY || ONLY === 'rules') {
  const J = judged(slide());
  check('a slide from the score line to the loop\'s end is a run', J.finished, `${J.points} points, judges ${J.judges}, zones ${[...J.zones].map((v) => v.toFixed(2)).join(' ')}`);
  check('all six zones can be had in one run', J.zones.length === 6 && [...J.zones].every((v) => v > 0.6));
  check('and the judges see three changes of side', J.marks().flow > 6, JSON.stringify(J.marks()));
  // (2 Jan 2027, "not to delete the points if you brush the wall a bit ... also implement in bikernieki drift": pushed 3.6 m/s to the side its nose points to, and let back over 6 s; then from the other side, harder)
  const pushed = (at, v) => { const l = slide(), q = l[at], w = Math.sign(Math.sin(q[2] - Math.atan2(l[at + 1][0] - l[at - 1][0], -(l[at + 1][1] - l[at - 1][1])))), nx = Math.cos(q[2]) * w, nz = Math.sin(q[2]) * w; return judged(l.map(([x, z, y], i) => { const m = i <= at ? 0 : i <= at + 8 ? (i - at) * v / 10 : Math.max(0, at + 68 - i) * v * 8 / 600; return [x + nx * m, z + nz * m, y]; })); };
  const places = [70, 100, 180].map((i) => [pushed(i, 3.6), pushed(i, -5.5)]);
  check('a tail that brushes a wall in the slide keeps its points', places.every(([t]) => t.finished && t.points > J.points * 0.6), places.map(([t]) => t.points).join(', '));
  check('a nose into one does not', places.every(([t, n]) => n.points < t.points), places.map(([, n]) => n.points).join(', '));
  const far = judged(slide({ gap: 2.6, ang: 25 }));
  check('a timid one scores less in every way', far.finished && far.points < J.points * 0.85 && far.judges < J.judges - 10, `${far.points}, judges ${far.judges}`);
  const grip = judged(slide({ ang: 0 }));
  check('driven on its wheels it is none', !grip.finished && !grip.points, `${grip.points}, ${grip.why}`);
  // down to the fork as a run, then on along the circuit
  const cut = slide().filter((q) => q[3] < C.FORK - 12), P = LAP.pts, e = cut.at(-1); let k = 0, bd = 1e9; P.forEach((p, i) => { const d = Math.hypot(p[0] - e[0], p[1] - e[1]); if (d < bd) { bd = d; k = i; } });
  for (let m = 2; m < 130; m++) { const p = P[(k + m) % P.length], n = P[(k + m + 1) % P.length]; cut.push([p[0], p[1], Math.atan2(n[0] - p[0], -(n[1] - p[1]))]); }
  const on = judged(cut);
  check('one that goes on along the circuit is over, not finished', !on.finished && on.over !== false, `${on.why}`);
}

if (!ONLY || ONLY === 'page') {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), errs = [];
  const p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga&q=low&at=bik`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.driftRuns?.(), null, { timeout: 300000 });
  await p.evaluate(async (P) => { for (let i = 0; i < P.length; i += 15) await __game.world.loadAround(P[i][0], P[i][1], 120); __game.place({ x: P[6][0], z: P[6][1], yaw: 3 }); }, M);
  await p.waitForFunction(() => __game.bik?.()?.done, null, { timeout: 180000 });
  const SIDE = S.map((_, i) => E[i].map((e) => (e === 9 ? 5 : e) - 0.6));
  const r = await p.evaluate(({ M, S, SIDE, P, SL, FORK }) => {
    const g = __game, car = g.car, w = g.world, B = g.bikPlace(), runs = g.driftRuns(), race = g.race(), dt = 1 / 60, o = { solid: [], hits: [], sets: {}, slow: 0 };
    const tick = () => { runs.update(car, car.spec.id, car.spec.short, 'kb'); B.tick(car, dt, g.audio, car, { lap: !!race.running, run: !!runs.loop }); };
    const clean = (name) => { for (let i = 8; i < M.length - 12; i++) { const a = M[i], c = M[i + 1], l = Math.hypot(c[0] - a[0], c[1] - a[1]), nx = -(c[1] - a[1]) / l, nz = (c[0] - a[0]) / l; for (let k = 0; k <= 10; k++) { const q = -SIDE[i][0] + (SIDE[i][0] + SIDE[i][1]) * k / 10, x = a[0] + nx * q, z = a[1] + nz * q, d = w.sdfAt(x, z); if (d < 0.3) o.solid.push([name, Math.round(S[i]), +q.toFixed(1), +d.toFixed(2)]); } } };
    const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
    // on its wheels, down the middle (a little to the right by the rallycross's corner)
    const way = M.map((m, i) => { const c = M[Math.min(M.length - 1, i + 1)], a = M[Math.max(0, i - 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]), q = (SIDE[i][1] - SIDE[i][0]) / 2; return [m[0] - (c[1] - a[1]) / l * q, m[1] + (c[0] - a[0]) / l * q]; });
    const go = (Q, at, v0, each) => { const n = Q[at + 2]; g.place({ x: Q[at][0], z: Q[at][1], yaw: Math.atan2(n[0] - Q[at][0], -(n[1] - Q[at][1])) }); runs.off(); g.sim(0.5, {}); car.vx = v0; let i = at, was = v0;
      for (let k = 0; k < 9000 && i < Q.length - 4; k++) {
        let d = 1e9, j = i; for (let m = Math.max(0, i - 2); m <= Math.min(Q.length - 1, i + 6); m++) { const e = Math.hypot(car.x - Q[m][0], car.z - Q[m][1]); if (e < d) { d = e; j = m; } } i = j;
        const t = Q[Math.min(Q.length - 1, i + 2)], e = wrap(Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw);
        g.sim(dt, { up: car.vx < v0 ? 0.6 : 0, down: car.vx > v0 + 2 ? 0.4 : 0, steer: Math.max(-1, Math.min(1, e * 2.2)) });
        race.update(car, car.spec.id, car.spec.short, 'kb'); tick();
        if (was - car.vx > 1) o.hits.push([Math.round(car.x), Math.round(car.z), +was.toFixed(1), +car.vx.toFixed(1)]); was = car.vx; if (car.vx < 2) o.slow++;
        each?.(i);
      } };
    // (7 m/s: from some 8.5 its tail comes round on the loop's bed, as it is meant to, and this robot cannot catch it)
    go(way, 4, 7, (i) => { if (i === 60) o.sets.before = B.info().sets; if (i === 128) { o.sets.loop = B.info().sets; clean('run'); } });
    for (let k = 0; k < 120; k++) { car.x = P[100][0]; car.z = P[100][1]; car.time += dt; tick(); }
    o.sets.after = B.info().sets;
    // a slide laid through it place by place: the run as the page keeps it
    runs.begin(); const n0 = runs.runs.length;
    for (let i = 0; i < SL.length - 1; i++) for (let k = 0; k < 6; k++) { const a = SL[i], c = SL[i + 1], t = k / 6; car.x = a[0] + (c[0] - a[0]) * t; car.z = a[1] + (c[1] - a[1]) * t; car.yaw = a[2] + (c[2] - a[2]) * t; car.y = w.heightAt(car.x, car.z); car.vx = a[4]; car.time += dt; tick(); if (a[3] > 480 && !o.sets.slid) o.sets.slid = B.info().sets; }
    o.run = runs.runs[runs.runs.length - 1]; o.kept = runs.runs.length - n0;
    return o;
  }, { M, S, SIDE, P: LAP.pts, SL: slide(), FORK: C.FORK });
  check('on a run nothing solid stands on the course', !r.solid.length, `${r.solid.length} places, ${JSON.stringify(r.solid.slice(0, 8))}`);
  check('a robot on its wheels meets nothing all the way round', !r.hits.length && !r.slow, `${JSON.stringify(r.hits.slice(0, 5))}, ${r.slow}`);
  check('the loop\'s wall is down before its turn in, up in the loop, down after', r.sets.before.loop === 0 && r.sets.loop.loop === 1 && r.sets.loop.pit === 0 && r.sets.after.loop === 0, JSON.stringify(r.sets));
  check('a slide through it is a run that is kept', r.kept === 1 && r.run.pts > 0, JSON.stringify(r.run).slice(0, 300));
  // a lap's own way: from before the line, on past the loop's mouth, over the line with the clock running
  const l = await p.evaluate(({ P }) => {
    const g = __game, car = g.car, B = g.bikPlace(), runs = g.driftRuns(), race = g.race(), N = P.length, dt = 1 / 60; runs.off(); race.cancel('', false, 'jump', true);
    const o = {}; let i = 1790 - 1700 > 0 ? N - 60 : 0, on = 0;
    for (let k = 0, m = (N - 60) * 2; k < 60 * 14; k++) { m += 30 * dt; i = Math.floor(m / 2); const t = m / 2 - i, a = P[i % N], c = P[(i + 1) % N]; if (k === 0) { g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }); continue; }
      car.x = a[0] + (c[0] - a[0]) * t; car.z = a[1] + (c[1] - a[1]) * t; car.yaw = Math.atan2(c[0] - a[0], -(c[1] - a[1])); car.y = g.world.heightAt(car.x, car.z); car.vx = 30; car.time += dt;
      race.update(car, car.spec.id, car.spec.short, 'kb'); runs.update(car, car.spec.id, car.spec.short, 'kb'); B.tick(car, dt, g.audio, car, { lap: !!race.running, run: !!runs.loop }); if (race.running) on++; if (runs.shown) o.box = true; }
    o.running = race.running; o.on = on; o.sets = B.info().sets; return o;
  }, { P: LAP.pts });
  check('on a timed lap the pit wall is whole and the loop\'s piece is gone', l.running && l.sets.pit === 1 && l.sets.loop === 0 && !l.box, JSON.stringify(l));
  // (the quick steering on the page itself, driven by the physics past the gate; every other way in and out: tools/bik-drift-steer-test.mjs)
  const q = await p.evaluate(({ P, gate }) => {
    const g = __game, car = g.car, i = Math.floor(gate / 2) - 7, a = P[i], b = P[i + 3], start = { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }, o = {}, now = () => [Math.round(g.world.oppRate * 180 / Math.PI), Math.round(g.world.oppFrom * 180 / Math.PI)];
    g.place(start); g.sim(0.3, {}); o.before = now(); car.vx = 20; g.sim(2.2, {}); o.past = now(); g.place(start); o.put = now(); return o;
  }, { P: LAP.pts, gate: +/export const GATE = (\d+)/.exec(readFileSync(new URL('../src/world/riga/bikgate.js', import.meta.url), 'utf8'))[1] });
  check('20 m past the gate the wheels turn as in Ahvenisto\'s stadium area, put back at the start as in all of Riga', `${q.before}|${q.past}|${q.put}` === '70,20|90,6|70,20', JSON.stringify(q));
  check('no page errors', !errs.length, errs.slice(0, 3).join(' | '));
  await b.close();
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
