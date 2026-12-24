// The song festival grounds from Blender (src/world/tln/laulublend.js, against ?blender=0, the city of before). On a dev server, a minute:
//   node tools/tln-laulu-test.mjs [port=5198]
// - a car climbs the singers' stand from the arena to the wall behind the last row, standing on what is drawn, and is stopped there;
// - the ways in through the stand, the wings, the towers and the glass behind stop it, the ways through under both wings let it by;
// - it comes down on the shell from above and stands on it; a plain page has the place as it was.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(readFileSync(new URL('../src/world/tln/lauluplan.json', import.meta.url)));
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: -2190, z: 2100, yaw: 0 }); return __game.world.loadAround(-2220, 2085, 250); });
  await p.waitForFunction((from) => { const i = __game.lauluvaljak?.()?.info(); return i && i.built && (!from || i.there); }, !q.includes('blender=0'), { timeout: 240000 });
  await p.waitForTimeout(2500);
  return p;
};
const drives = (p) => p.evaluate((P) => {
  const g = __game, { o: O, d: D, w: W } = P;
  const at = (d, w) => [O[0] + D[0] * d + W[0] * w, O[1] + D[1] * d + W[1] * w], back = (x, z) => [(x - O[0]) * D[0] + (z - O[1]) * D[1], (x - O[0]) * W[0] + (z - O[1]) * W[1]];
  // from (d, w) towards (td, tw), at most `v` m/s: where the car ends, in the arch's own frame
  const go = (d, w, td, tw, secs, { v = 7, y, keep } = {}) => {
    const [x, z] = at(d, w), [tx, tz] = at(td, tw), l = Math.hypot(tx - x, tz - z), c = g.car;
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) });
    if (y !== undefined) { c.airborne = true; c.airTime = 0.5; c.hy = c.y = y; g.sim(2.5, {}); } else g.sim(0.8, {});
    let most = 0, high = c.y; const path = [];
    if (secs) for (let i = 0; i < secs * 60; i++) { g.sim(1 / 60, { up: c.vx < v ? 0.8 : 0 }); most = Math.max(most, Math.abs(c.roll || 0)); high = Math.max(high, c.y); if (i % 6 === 0) path.push([...back(c.x, c.z), c.y]); if (Math.hypot(c.x - x, c.z - z) > l) break; }
    const [ed, ew] = back(c.x, c.z);
    return { d: +ed.toFixed(1), w: +ew.toFixed(1), y: +c.y.toFixed(2), high: +high.toFixed(2), roll: +most.toFixed(2), left: +(l - Math.hypot(c.x - x, c.z - z)).toFixed(1), ...(keep && { path }) };
  };
  const [n, s] = P.wings, mid = (L, m) => { const l = Math.hypot(L[1][0] - L[0][0], L[1][1] - L[0][1]), t = m / l; return [L[0][0] + (L[1][0] - L[0][0]) * t, L[0][1] + (L[1][1] - L[0][1]) * t]; };
  const across = (L, m, sg) => { const l = Math.hypot(L[1][0] - L[0][0], L[1][1] - L[0][1]), e = [(L[1][0] - L[0][0]) / l, (L[1][1] - L[0][1]) / l], c = mid(L, m); return [c[0] - e[1] * 9 * sg, c[1] + e[0] * 9 * sg, c[0] + e[1] * 9 * sg, c[1] - e[0] * 9 * sg]; };
  const a = P.ways[2][0], wayIn = (r) => [r * Math.sin(a), P.rc + r * Math.cos(a)];
  return {
    stand: [13, -20, 33].map((d) => go(d, -34, d, 30, 14, { keep: true })),   // (between the ways in, clear of the booth in the middle)
    way: go(...wayIn(90), ...wayIn(112), 6),
    through: [go(...across(n, 33.6, 1), 6), go(...across(s, 33.8, 1), 6)],
    wing: [go(...across(n, 15, 1), 5), go(...across(s, 15, -1), 5)],
    glass: go(5, 45, 5, 0, 8), foot: go(44, 14, 44, -10, 5),
    shell: go(0, 5, 0, 6, 0, { y: 42 }), ctrl: go(70, -45, 54, -43, 5), fire: go(-57, -20, -57, -50, 7),
  };
}, P);
const drawn = (p) => p.evaluate((P) => {
  const g = __game, W = g.world, V = P.rowy, off = [];
  let n = 0;
  // the rows as drawn against what a wheel stands on: at most a step apart
  for (let k = 2; k < V.length - 1; k += 3) for (let th = P.ends[k][0] + 0.02; th < P.ends[k][1] - 0.02; th += 0.06) {
    const r = P.r0 + P.step * (k + 0.5);
    if (P.ways.some(([t, rn]) => Math.abs(th - t) * r < 1.6 && r < rn + 0.3)) continue;
    const d = r * Math.sin(th), w = P.rc + r * Math.cos(th), x = P.o[0] + P.d[0] * d + P.w[0] * w, z = P.o[1] + P.d[1] * d + P.w[1] * w, e = W.groundAt(x, z, V[k] + 0.2) - V[k];
    n++;
    if (e > 0.3 || e < -0.12) off.push([k, +d.toFixed(1), +w.toFixed(1), +e.toFixed(2)]);
  }
  return { n, off };
}, P);
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
say(await q.evaluate(() => __game.lauluvaljak().info().there === undefined), 'a plain page has the place as before');
const r = await drives(p), e = await drawn(p);
// how far (d, w) stands from the wall behind the last row, and how high the row under it is
const wall = P.boxes.filter((q) => q[6] && Math.cos(q[4]) > 0), toWall = (o) => Math.min(...wall.map(([d, w, hx, , a]) => { const c = Math.cos(a), s = Math.sin(a), u = Math.max(-hx, Math.min(hx, (o.d - d) * c + (o.w - w) * s)); return Math.hypot(o.d - d - u * c, o.w - w - u * s); }));
const rowAt = (o) => P.rowy[Math.min(P.rowy.length - 1, Math.floor((Math.hypot(o.d, o.w - P.rc) - P.r0) / P.step))];
for (const o of r.stand) {
  // where it came nearest the wall (it bounces back off it, or slides along)
  let near = 1e9, up = null;
  for (const [d, w, y] of o.path) { const e = toWall({ d, w }); if (e < near) { near = e; up = { d, w, y }; } }
  delete o.path;
  say(near < 3.5 && Math.abs(up.y - rowAt(up)) < 0.6 && up.w < 12, `up the stand to the wall behind it, ${near.toFixed(1)} m from it at ${up.y.toFixed(2)} on the row at ${rowAt(up)} ${JSON.stringify(o)}`);
}
say(r.way.left > 6, `stopped in the way through the stand ${JSON.stringify(r.way)}`);
for (const o of r.through) say(o.left < 0.5 && o.y < 13.5, `through under the wing ${JSON.stringify(o)}`);
for (const o of r.wing) say(o.left > 7, `stopped by the wing ${JSON.stringify(o)}`);
say(r.glass.left > 18, `stopped by the hall behind ${JSON.stringify(r.glass)}`);
say(r.foot.left > 8, `stopped by the arch's foot ${JSON.stringify(r.foot)}`);
say(r.shell.y > 31 && r.shell.y < 36, `down on the shell ${JSON.stringify(r.shell)}`);
say(r.ctrl.left > 3 && r.fire.left > 5, `stopped by both towers ${JSON.stringify([r.ctrl, r.fire])}`);
say(!e.off.length, `the wheels stand on the rows as drawn (${e.n} places)${e.off.length ? ` off at ${JSON.stringify(e.off.slice(0, 12))}` : ''}`);
say(!errors.length, `no page errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
