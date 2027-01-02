// Biķernieki's drift course (Martin, 1 Jan 2027: "check would it be possible to add also drift track here"; src/race/bikdriftrun.js, bikdriftlap.js,
// src/world/riga/bikswitch.js). Three parts, each alone:
//  - rules (no page, a second): a drive with its tail out from the score line to the loop's end is one run with all six zones, one without a slide is none, one that
//    goes on along the circuit is over without a word, the page and a replay judge alike;
//  - page (a dev server; draw-nothing): nothing solid on the course as its walls stand on a run; a robot drives it on its wheels and meets nothing, the loop's wall across
//    the start straight comes up behind its turn in and goes again after; a slide through it is scored and kept; on a timed lap the pit wall is whole and that piece gone.
//  - ways (the same page on its own frames): in the loop the run's box stays on the screen, never the rallycross's with its wrong way; whoever goes on along the circuit has
//    no run and no lights of it a few metres past the fork; and no walls that came and went leave an unseen one on the straight (Martin, 2 Jan 2027).
//   node --import ./tools/draw-nothing.mjs tools/bikernieki-drift-test.mjs [port=5198] [only=rules|page|ways]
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
// The page's own frames on a clock of the test's own, the car laid along a line: what the screen says and which walls stand, through the corner three tracks share
if (!ONLY || ONLY === 'ways') {
  const { chromium } = createRequire(import.meta.url)('playwright'), { default: RX } = await import('../src/race/bikrx.json');
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), errs = [];
  const p = await (await b.newContext({ viewport: { width: 640, height: 360 } })).newPage();
  p.on('pageerror', (e) => errs.push(e.message));
  await p.addInitScript(() => {
    const real = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window), C = window.__clock = { on: false, now: 0, calls: [] };
    performance.now = () => (C.on ? C.now : real());
    window.requestAnimationFrame = (f) => (C.on ? C.calls.push(f) : raf(() => (C.on ? C.calls.push(f) : f(real()))));
    C.start = () => { C.now = real(); C.on = true; };
    C.frame = async (n) => { if (n % 60 === 0) await new Promise((r) => { setTimeout(r, 0); }); while (!C.calls.length) await new Promise((r) => { setTimeout(r, 1); }); C.now += 1000 / 60; for (const f of C.calls.splice(0)) f(C.now); };
  });
  await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga&q=low&at=bik`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.driftRuns?.(), null, { timeout: 300000 });
  await p.evaluate(async (P) => { for (let i = 0; i < P.length; i += 15) await __game.world.loadAround(P[i][0], P[i][1], 120); __game.place({ x: P[6][0], z: P[6][1], yaw: 3 }); }, M);
  await p.waitForFunction(() => __game.bik?.()?.done && !__game.jobs.pending && !document.body.classList.contains('drivego'), null, { timeout: 240000 });
  await p.evaluate(({ P, X }) => {
    const g = __game, car = g.car, w = g.world, $ = (q) => document.querySelector(q), runs = g.driftRuns(), C = window.__clock;
    C.start();
    const seen = (q) => { const e = $(q); return !!e && !e.classList.contains('hidden') && getComputedStyle(e).display !== 'none'; };
    window.W = {
      // places as they come, [x, z, yaw, v], `of` of them a second; each(k): looked at after that place's frame
      async lay(Q, of, each) {
        const n = Math.floor((Q.length - 1) * 60 / of);
        for (let k = 0; k < n; k++) {
          const m = k * of / 60, i = Math.floor(m), t = m - i, a = Q[i], c = Q[i + 1];
          car.x = a[0] + (c[0] - a[0]) * t; car.z = a[1] + (c[1] - a[1]) * t; car.yaw = a[2] + Math.atan2(Math.sin(c[2] - a[2]), Math.cos(c[2] - a[2])) * t; car.y = w.heightAt(car.x, car.z); car.vx = a[3]; car.vy = 0;
          await C.frame(k); each(i, k);
        }
      },
      // along a track's points from one to another, q m to the right of its middle, at v m/s: places a tenth of a second apart
      along(L, from, to, q, v, back = false) {
        const n = L.length, at = (i) => { const c = L[((i % n) + n) % n], e = L[(((i + 1) % n) + n) % n], l = Math.hypot(e[0] - c[0], e[1] - c[1]) || 1; return [c[0] - (e[1] - c[1]) / l * q, c[1] + (e[0] - c[0]) / l * q]; };
        const pts = []; for (let i = from; i <= to; i++) pts.push(at(i)); if (back) pts.reverse();
        const out = []; let i = 0, left = 0; while (i < pts.length - 2) { const a = pts[i], c = pts[i + 1], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; if (left > l) { left -= l; i++; continue; } out.push([a[0] + (c[0] - a[0]) * left / l, a[1] + (c[1] - a[1]) * left / l, Math.atan2(c[0] - a[0], -(c[1] - a[1])), v]); left += v / 10; }
        return out;
      },
      now: () => ({ on: runs.on, box: runs.shown, drifting: runs.drifting, onrx: document.body.classList.contains('onrx'), rx: seen('#rxlap'), lap: seen('#lap'), wrong: seen('#rxlap') && /WRONG/.test($('#rxlap .msg').textContent), sets: { ...g.bikPlace().info().sets }, lights: g.bikDriftHalo().info().mode }),
      put(Q) { g.race().cancel('', false, 'jump', true); runs.off(); g.place({ x: Q[0][0], z: Q[0][1], yaw: Q[0][2] }); },
      // unseen walls: a place inside a set's own box where the map's field has one, with that set down
      left() { const o = []; for (const [k, S] of Object.entries(w.bikSets)) if (!S.up) for (const q of S.boxes) if (w.sdfAt(q.x, q.z) < 0.05) o.push([k, +q.x.toFixed(1), +q.z.toFixed(1)]); return o; },
    };
    window.W.P = P; window.W.X = X;
  }, { P: LAP.pts, X: RX.pts });
  const before = await p.evaluate(() => W.left());
  // a run with its tail out, all the way round the loop and on along the circuit past the line
  const r = await p.evaluate(async ({ SL, FORK, FINISH }) => {
    const Q = SL.map(([x, z, yaw, , v]) => [x, z, yaw, v]), runs = __game.driftRuns(), n0 = runs.runs.length, o = { rx: 0, wrong: 0, gone: 0, looked: 0, sets: null, late: null, points: 0 }; let was = false;
    const P = W.P, e = SL[SL.length - 1]; let i = 0, d = 1e9; P.forEach((q, k) => { const u = (q[0] - e[0]) ** 2 + (q[1] - e[1]) ** 2; if (u < d) { d = u; i = k; } });
    W.put(Q);
    await W.lay(Q, 10, (k) => { const s = SL[k][3], on = runs.on; if (was && !on && s < FINISH - 3) o.gone = Math.round(s); was = on; if (s > FORK - 30 && s < FINISH + 2) { const t = W.now(); o.looked++; o.rx += t.onrx || t.rx ? 1 : 0; o.wrong += t.wrong ? 1 : 0; if (s > FORK + 60 && !o.sets) o.sets = t; } });
    o.kept = runs.runs.length - n0; o.pts = runs.runs[runs.runs.length - 1]?.pts;
    const far = W.along(P, i + 3, P.length + 6, 0, 16); await W.lay(far, 10, (k) => { if (k === Math.min(far.length - 3, 50)) o.late = W.now(); });
    return o;
  }, { SL: slide({ top: 12 }), FORK: C.FORK, FINISH: C.FINISH });
  check('round the loop the run goes on, its own box on the screen and not the rallycross\'s', r.looked > 200 && !r.gone && !r.rx && !r.wrong && r.sets?.box && r.sets.lap, JSON.stringify({ ...r, late: undefined }));
  check('the run is kept, and what it came to still stands while the car goes on towards the line', r.kept === 1 && r.pts > 0 && r.late?.box && r.late.lap && !r.late.onrx, `${r.pts}, ${JSON.stringify(r.late)}`);
  check('the loop\'s own wall is up in the loop and gone on the straight', r.sets?.sets.loop === 1 && r.late?.sets.loop === 0);
  // on past the loop: a hot lap's way, straight on, a slide before the fork or none, left and right of the middle
  const on = await p.evaluate(async ({ SL, FORK, MID }) => {
    const P = W.P, out = [], runs = __game.driftRuns(), N = P.length; let fork = 0, d = 1e9;
    P.forEach((q, k) => { const u = (q[0] - MID[0]) ** 2 + (q[1] - MID[1]) ** 2; if (u < d) { d = u; fork = k; } });
    for (const [q, v, slid] of [[0, 30, 0], [-4, 45, 0], [4, 24, 0], [0, 16, 1], [4, 16, 1]]) {
      const o = { q, v, slid, off: null, lights: null, hits: 0 }; let was = null, x = 0;
      const head = slid ? SL.filter((a) => a[3] < FORK - 45).map(([x1, z1, yaw, , v1]) => [x1, z1, yaw, v1]) : W.along(P, fork - 150, fork - 20, q, v);
      W.put(head); if (!slid) runs.begin();
      await W.lay(head, 10, () => {});
      o.at = W.now(); if (slid) { const e = head[head.length - 1]; let b = 0, u0 = 1e9; for (let i = fork - 60; i < fork; i++) { const u = (P[i][0] - e[0]) ** 2 + (P[i][1] - e[1]) ** 2; if (u < u0) { u0 = u; b = i; } } x = b + 1; } else x = fork - 20;
      const tail = W.along(P, x, N + 4, q, v); let met = 0;
      await W.lay(tail, 10, () => { const c = __game.car; let b = 0, u0 = 1e9; for (let i = x; i < N; i++) { const u = (P[i][0] - c.x) ** 2 + (P[i][1] - c.z) ** 2; if (u < u0) { u0 = u; b = i; } } met = (b - fork) * 2; const t = runs.on || runs.armed || runs.shown; if (was && !t && o.off === null) o.off = met; was = t; if (o.off !== null && o.lights === null && !runs.drifting) { const m = __game.bikDriftHalo().info().mode; if (!m || m === 'off') o.lights = met; } });
      o.end = W.now(); out.push(o);
    }
    return out;
  }, { SL: slide({ top: 12 }), FORK: C.FORK, MID: M[S.findIndex((q) => q >= C.FORK - 1)] });
  for (const o of on) check(`${o.slid ? 'after a slide' : 'with the box up'} straight on past the loop, ${o.q} m off the middle at ${o.v} m/s: the run is over just past the fork and its lights are out`, o.at.drifting && o.off !== null && o.off >= 6 && o.off <= 16 && o.lights !== null && o.lights <= 18 && !o.end.drifting, JSON.stringify(o));
  // wide into the loop, its middle up to `w` m over the left border by the fork: still a run
  const wide = await p.evaluate(async ({ SL, FORK }) => {
    const runs = __game.driftRuns(), out = [];
    for (const w of [1, 2.5, 4]) { const Q = SL.filter((a) => a[3] < FORK + 70).map(([x, z, yaw, s, v], i, A) => { const b = A[Math.min(A.length - 1, i + 1)], a = A[Math.max(0, i - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, k = w * Math.max(0, 1 - Math.abs(s - FORK - 4) / 34) ** 0.5; return [x + (b[1] - a[1]) / l * k, z - (b[0] - a[0]) / l * k, yaw, v]; });
      W.put(Q); let was = false, gone = null; await W.lay(Q, 10, (k) => { if (was && !runs.on && gone === null) gone = Math.round(SL[k][3]); was = runs.on; }); out.push([w, gone, runs.on]); }
    return out;
  }, { SL: slide({ top: 12 }), FORK: C.FORK });
  check('a slide that goes wide by the fork is not taken for one gone on', wide.every((q) => q[1] === null && q[2]), JSON.stringify(wide));
  // H after a drift: to the drift's start, the box up, never to the rallycross's spawn on whose road the loop ends. After a finished run and one
  // broken off in the loop; at once and when the box has long gone; standing as it came and turned round; and after the rallycross to that one's own
  const H = await p.evaluate(async ({ SL, FORK }) => {
    const g = __game, c = g.car, runs = g.driftRuns(), X = W.X, out = []; let was; const all = SL.map(([x, z, yaw, , v]) => [x, z, yaw, v]), cut = SL.filter((a) => a[3] < FORK + 50).map(([x, z, yaw, , v]) => [x, z, yaw, v]);
    const stand = async (s) => { for (let i = 0; i < s * 60; i++) { c.vx = c.vy = 0; await C0.frame(i); } }, C0 = window.__clock;
    const h = async (code = 'KeyH', key = 'h') => { was = `${g.race().running ? 'a lap, ' : ''}${runs.armed ? 'armed, ' : ''}${runs.shown ? 'box up' : 'box gone'}`; window.dispatchEvent(new KeyboardEvent('keydown', { code, key, bubbles: true })); await C0.frame(1); window.dispatchEvent(new KeyboardEvent('keyup', { code, key, bubbles: true })); await C0.frame(1); await C0.frame(2); };
    const where = () => [Math.round(c.x), Math.round(c.z), was];
    // (on towards the line, and back a way as the rallycross goes)
    const P = W.P, e = all[all.length - 1]; let i = 0, d = 1e9; P.forEach((q, k) => { const u = (q[0] - e[0]) ** 2 + (q[1] - e[1]) ** 2; if (u < d) { d = u; i = k; } });
    const on = W.along(P, i + 3, i + 28, 0, 14), back = W.along(P, i + 3, i + 28, 0, 12, true).concat(all.filter((a, k) => SL[k][3] > FORK + 60).reverse().map(([x, z, yaw]) => [x, z, yaw + Math.PI, 8]).filter((a, k) => k % 2));
    for (const [n, Q, more, turn, s] of [['finished, at once', all, [], 0, 0.5], ['finished, turned round, 20 s on', all, [], Math.PI, 20], ['finished, on towards the line, 20 s on', all, [on], 0, 20], ['finished, back into the loop the other way', all, [on, back], 0, 20], ['finished, put back with R', all, [], 'R', 1],
      ['broken off in the loop', cut, [], 0, 0.5], ['broken off, turned round, 20 s on', cut, [], Math.PI, 20], ['broken off, put back with R', cut, [], 'R', 20]]) {
      W.put(Q); for (const l of [Q, ...more]) await W.lay(l, 10, () => {}); if (turn === 'R') await h('KeyR', 'r'); else c.yaw += turn; await stand(s); await h(); out.push([n, 'drift', ...where()]);
    }
    for (const [n, a, b] of [['rallycross, in the loop', 0, 160], ['rallycross, away from it', 0, 420]]) { const Q = W.along(X, a, b, 0, 14); W.put(Q); await W.lay(Q, 10, () => {}); await h(); out.push([n, 'rx', ...where()]); }
    // a drift, then on over the rallycross: that is what he is on then
    W.put(cut); await W.lay(cut, 10, () => {}); const Q = W.along(X, 160, 420, 0, 14); await W.lay(Q, 10, () => {}); await h(); out.push(['a drift, then the rallycross', 'rx', ...where()]);
    return out;
  }, { SL: slide({ top: 12 }), FORK: C.FORK });
  for (const [n, want, x1, z1, was] of H) { const d = Math.hypot(x1 - 7783.4, z1 + 2090.5); check(`H, ${n}: to the ${want === 'rx' ? 'rallycross' : 'drift'}'s start`, want === 'rx' ? d > 100 : d < 5, `${x1}, ${z1}, ${Math.round(d)} m from the drift's; before H ${was}`); }
  // the rallycross through the same loop, its own way: its panel, no drift; then a hot lap by the same walls
  const x = await p.evaluate(async () => {
    const X = W.X, Q = W.along(X, 0, 150, 0, 14), o = { on: 0, drift: 0, n: 0 }; W.put(Q);
    await W.lay(Q, 10, (k) => { if (k > 40) { const t = W.now(); o.n++; o.on += t.onrx ? 1 : 0; o.drift += t.drifting || t.on ? 1 : 0; o.sets = t.sets; } });
    return o;
  });
  check('on the rallycross\'s way its own panel is there and no drift', x.n > 50 && x.on === x.n && !x.drift, JSON.stringify(x));
  const end = await p.evaluate(async () => { const P = W.P, N = P.length, Q = W.along(P, N - 160, N + 30, 0, 30); W.put(Q); await W.lay(Q, 10, () => {}); return { left: W.left(), low: Object.values(__game.world.bikSets).every((S) => S.boxes.every((q) => q.low !== undefined)), sets: W.now().sets }; });
  check('no set of walls that is down leaves an unseen one behind', end.low && end.left.length <= before.length, JSON.stringify({ before, ...end }).slice(0, 400));
  check('no page errors', !errs.length, errs.slice(0, 3).join(' | '));
  await b.close();
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
