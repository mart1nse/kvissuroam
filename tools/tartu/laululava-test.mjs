// Tartu's song festival grounds from Blender (src/world/tartu/laululava.js, behind ?city=tartu&fin=1). On a dev server, a minute:
//   node tools/tartu/laululava-test.mjs [port=5198]
// - a car climbs the singers' steps on both sides to the terrace under the arch and round the stand there, and the middle wall stops it;
// - it goes under the ring bridge between its columns and stands on the deck above; the closed part, the parapets and the houses stop it;
// - it climbs the benches and the middle way to the back wall; it comes down on the arch and stands on it;
// - the wheels stand on what is drawn; no tree stands in it; a plain page has the place as it was.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(readFileSync(new URL('../../src/world/tartu/laululavaplan.json', import.meta.url)));
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tartu&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: 226, z: 2008, yaw: 0.9 }); return __game.world.loadAround(226, 2008, 300); });
  if (q) await p.waitForFunction(() => __game.laululava()?.info().there, null, { timeout: 60000 });
  await p.waitForTimeout(1500);
  return p;
};
const drives = (p) => p.evaluate((P) => {
  const g = __game, { o: O, u: U, v: V } = P, W = g.world;
  const at = (u, v) => [O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v], back = (x, z) => [(x - O[0]) * U[0] + (z - O[1]) * U[1], (x - O[0]) * V[0] + (z - O[1]) * V[1]];
  // from (u, v) towards (tu, tv), at most `most` m/s: where the car ends, in the arch's own frame
  const go = (u, v, tu, tv, secs, { most = 7, y } = {}) => {
    const [x, z] = at(u, v), [tx, tz] = at(tu, tv), l = Math.hypot(tx - x, tz - z), c = g.car;
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) });
    if (y !== undefined) { c.airborne = true; c.airTime = 0.5; c.hy = c.y = y; g.sim(2.5, {}); } else g.sim(0.8, {});
    const from = c.y; let high = c.y;
    for (let i = 0; i < secs * 60 && Math.hypot(c.x - x, c.z - z) < l; i++) {
      const e = Math.atan2(Math.sin(Math.atan2(tx - c.x, -(tz - c.z)) - c.yaw), Math.cos(Math.atan2(tx - c.x, -(tz - c.z)) - c.yaw));          // (steered at the end of its way: the ground slopes)
      g.sim(1 / 60, { up: c.vx < most ? 0.8 : 0, left: Math.max(0, Math.min(1, -e * 3)), right: Math.max(0, Math.min(1, e * 3)) }); high = Math.max(high, c.y);
    }
    const [eu, ev] = back(c.x, c.z);
    return { u: +eu.toFixed(1), v: +ev.toFixed(1), from: +from.toFixed(2), y: +c.y.toFixed(2), high: +high.toFixed(2), left: +(l - Math.hypot(c.x - x, c.z - z)).toFixed(1) };
  };
  const arm = (s, t, r) => { const a = (t * Math.PI) / 180; return [P.cc[0] + r * Math.sin(a), s * (P.cc[1] + r * Math.cos(a))]; };
  const ring = (s, t, r0, r1, secs, o) => go(...arm(s, t, r0), ...arm(s, t, r1), secs, o);
  const mid = (s, t) => { const A = P.arms.find((a) => a.s === s), f = ([X, Y]) => { let i = 1; while (X[i] < t && i < X.length - 1) i++; return Y[i - 1] + ((Y[i] - Y[i - 1]) * (t - X[i - 1])) / (X[i] - X[i - 1]); }; return { r: (f(A.inn) + f(A.out)) / 2, y: f(A.y) }; };
  // what a wheel stands on against what is drawn: the steps' rows, the deck, the benches' tops
  const off = [], look = (what, u, v, y, lo, hi) => { const e = W.groundAt(...at(u, v), y + 0.3) - y; n++; if (e < lo || e > hi) off.push([what, +u.toFixed(1), +v.toFixed(1), +e.toFixed(2)]); };
  let n = 0;
  const S = P.steps;
  for (let k = 0; k < S.y.length - 1; k++) for (let a = -34; a <= 34; a += 2) {
    const r = S.r0 + S.run * (k + 0.5), t = (a * Math.PI) / 180, u = S.c + r * Math.cos(t), v = r * Math.sin(t), q = Math.abs(v);
    if (q > 26.8 || (k < 8 && (Math.abs(a) < S.tin + 1.5))) continue;
    look('step', u, v, S.y[k], -0.3, 0.12);
  }
  const [SR, SY, SN] = S.stand;
  for (let k = 0; k < SN; k++) for (let v = -S.half[k] + 1; v < S.half[k]; v += 2.7) { const r = SR + S.run * (k + 0.5); look('stand', S.c + Math.sqrt(r * r - v * v), v, SY + (S.y[1] - S.y[0]) * k, -0.3, 0.12); }
  for (const v of [-15.5, 15.5]) look('behind the stand', 11, v, S.terrace, -0.05, 0.05);
  for (const A of P.arms) for (let t = A.t0 + 4; t < 84; t += 5) { const m = mid(A.s, t); look('deck', ...arm(A.s, t, m.r), m.y, -0.05, 0.05); }
  const B = P.seats;
  B.fans.forEach((F, f) => { for (let i = 1; i < F.y.length; i += 3) for (const [a, b] of F.blocks) {
    if (f && i >= B.short[0] && (a === -31 || b === 31)) continue;
    const t = (((a || 4) + (b || -4)) * Math.PI) / 360, r = F.r + F.run * i + 0.27; look('bench', B.c - r * Math.cos(t), r * Math.sin(t), F.y[i] + B.bench, -0.15, 0.5);
  } });
  const m1 = mid(-1, 30), m2 = mid(1, 49.5), m3 = mid(-1, -20), trees = [];
  W.treesNear?.(...at(-40, 0), 85, (s, i) => { const T = s.trees, [u, v] = back(T[i * 6], T[i * 6 + 2]); if (u * u + v * v < 780) trees.push([+u.toFixed(1), +v.toFixed(1)]); });
  return {
    steps: [go(-38, 24.5, -1.5, 22.6, 12), go(-38, -24.5, -1.5, -22.6, 12)], wall: go(-34, 0, 6, 0, 6),
    under: [ring(-1, 30, 21, 39, 8), ring(1, 49.5, 19, 37, 8)], closed: ring(-1, -20, 20, 40, 6),
    deck: [[-1, 30, m1], [1, 49.5, m2], [-1, -20, m3]].map(([s, t, m]) => { const p = arm(s, t, m.r), r = go(...p, ...p, 0, { y: m.y + 1.5 }); r.deck = m.y; return r; }),
    parapet: ring(1, 49.5, m2.r - 0.6, m2.r + 12, 4, { y: m2.y + 0.6 }),
    round: [1, -1].map((s) => go(0, s * 24, 9.5, s * 19, 8, { y: P.steps.terrace + 1.5 })), way: go(-34, 0, -104, 0, 22), benches: go(-36, 9, -100, 26, 20), arch: go(0, 2, 0, 3, 0, { y: 34 }), house: go(-8, -69, -34, -69, 8),
    n, off, trees,
  };
}, P);
const [p, q] = await Promise.all([open('&fin=1'), open('')]);
say(await q.evaluate(() => !__game.laululava()), 'a plain page has the place as before');
const r = await drives(p), J = JSON.stringify;
for (const o of r.steps) say(Math.abs(o.y - P.steps.terrace) < 0.5 && o.left < 1.5, `up the singers' steps to the terrace ${J(o)}`);
say(r.wall.left > 5 && r.wall.high < 9.5, `stopped by the wall in the middle ${J(r.wall)}`);
for (const o of r.under) say(o.left < 0.5 && o.high < 12.4, `under the bridge between its columns ${J(o)}`);
for (const o of r.deck) say(Math.abs(o.y - o.deck) < 0.4, `on the bridge above ${J(o)}`);
say(r.closed.left > 8, `stopped where the bridge is closed ${J(r.closed)}`);
say(Math.hypot(r.parapet.u - P.cc[0], r.parapet.v - P.cc[1]) < 28.6 && r.parapet.y > 13, `held on the bridge by its parapet ${J(r.parapet)}`);
for (const o of r.round) say(o.left < 1 && Math.abs(o.y - P.steps.terrace) < 0.3, `round the stand's side on the terrace ${J(o)}`);
say(r.way.y > 19.3 && r.way.u < -88 && r.way.u > -97, `up the middle way between the benches to the pavilion's floor ${J(r.way)}`);
say(r.benches.y > 20, `up over the benches ${J(r.benches)}`);
say(r.arch.y > 23 && r.arch.y < 27, `down on the arch ${J(r.arch)}`);
say(r.house.left > 12, `stopped by the control house ${J(r.house)}`);
say(!r.off.length, `the wheels stand on what is drawn (${r.n} places)${r.off.length ? ` off at ${J(r.off.slice(0, 14))}` : ''}`);
say(!r.trees.length, `no tree under the arch ${J(r.trees)}`);
say(!errors.length, `no page errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
