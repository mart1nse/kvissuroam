// The Audru pit garages can be driven into (Martin 9 Dec 2026: "if i try to to drive into any of the pits that has a
// closed garage door, open the door and allow me to drive into it"): on a dev server (npx vite --port 5198),
//   node tools/audru-garage-test.mjs [OUT_DIR]
// drives into shut garages of each row from 11 m out (straight, and at an angle), checks the door opened and the car got
// all the way in, stopped by the back wall and not by the doorway; drives down the pit lane past every door at 50 km/h
// and checks none opened; drives into a back wall without braking and checks it holds; drives out again and checks the door shuts and its solid is back. Pictures if OUT_DIR given.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || null;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q ? `&${process.env.Q}` : ""}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online, #prnpills')) el.style.visibility = 'hidden'; });
await p.evaluate(async () => { await __game.world.loadAround(60, 200, 400); __game.place({ x: 60, z: 215, yaw: 0 }); });
await p.waitForFunction(() => __game.audruPaddock()?.garageDoors()?.shut, null, { timeout: 300000 });
await p.waitForTimeout(5000);
let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
// stop the page's own frames while the test drives (each step: the car, then the doors), give them back for pictures
await p.evaluate(() => { const orig = window.requestAnimationFrame; window.__rafOrig = orig; window.requestAnimationFrame = (f) => { window.__rafCb = f; return 0; }; });
await p.waitForTimeout(500);
const drive = (row, num, angle, back = false) => p.evaluate(([row, num, angle, back]) => {
  const g = __game, G = g.audruPaddock().garageDoors(), s = G.shut.find((o) => o.d.row === row && o.d.num === num), d = s.d;
  // 11 m out (the pit wall to the track stands 14 m out), heading for the door's middle at `angle` degrees off square
  const a = angle * Math.PI / 180, dir = [-d.n[0] * Math.cos(a) + d.u[0] * Math.sin(a), -d.n[1] * Math.cos(a) + d.u[1] * Math.sin(a)];
  const k0 = 11 / Math.cos(a), x = d.c[0] - dir[0] * k0, z = d.c[1] - dir[1] * k0;
  g.place({ x, z, yaw: Math.atan2(dir[0], -dir[1]) });
  const car = g.car, trace = [];
  let minOut = 99, opened = 0, hitOpen = 0;
  for (let i = 0; i < 60 * 9; i++) {
    const rx = car.x - d.c[0], rz = car.z - d.c[1], o = rx * d.n[0] + rz * d.n[1], al = rx * d.u[0] + rz * d.u[1];
    const up = back ? (car.vx < 12 ? 1 : 0) : o > -d.D + 2.6 ? (car.vx < 6 ? 0.7 : 0) : 0, down = !back && o < -d.D + 2.6 && car.vx > 0.2 ? 1 : 0;
    g.sim(1 / 60, { up, down, left: 0, right: 0 });
    g.audruPaddock().garages(car, 1 / 60, null);
    if (s.t > 0 && !opened) opened = i / 60;
    if (o < minOut) minOut = o;
    if (i % 30 === 0) trace.push(`${(i / 60).toFixed(1)}s out ${o.toFixed(2)} al ${al.toFixed(2)} door ${s.t.toFixed(2)} v ${car.vx.toFixed(1)}`);
  }
  return { minOut, opened, t: s.t, D: d.D, iw: d.iw, trace, solidOn: s.solid.on };
}, [row, num, angle, back]);
const leave = (row, num) => p.evaluate(([row, num]) => {
  const g = __game, G = g.audruPaddock().garageDoors(), s = G.shut.find((o) => o.d.row === row && o.d.num === num), d = s.d;
  // put the car 40 m away and let the door come down
  g.place({ x: d.c[0] + d.n[0] * 40, z: d.c[1] + d.n[1] * 40, yaw: 0 });
  for (let i = 0; i < 60 * 6; i++) { g.sim(1 / 60, {}); g.audruPaddock().garages(g.car, 1 / 60, null); }
  return { t: s.t, solidOn: s.solid.on, shown: s.g.visible };
}, [row, num]);
for (const [row, num, angle] of (process.env.ONLY ? JSON.parse(process.env.ONLY) : [['se', 13, 0], ['se', 4, 25], ['nw', 3, 0], ['nw', 6, 10], ['low', 1, 0], ['se', 21, -20]])) {
  const r = await drive(row, num, angle);
  ok(r.opened > 0 && r.minOut < -r.D + 3.2, `${row} ${num} at ${angle}°: door opened after ${r.opened.toFixed(2)} s, car in to ${r.minOut.toFixed(2)} m (garage ${r.D} m deep)`);
  if (r.minOut > -r.D + 3.2) console.log(r.trace.join('\n'));
  if (out && num === 13) {
    await p.evaluate(() => { window.requestAnimationFrame = window.__rafOrig; window.__rafOrig(window.__rafCb); });
    await p.waitForTimeout(6000);
    await p.screenshot({ path: `${out}/in-garage.png` });
    await p.evaluate(() => { window.requestAnimationFrame = (f) => { window.__rafCb = f; return 0; }; });
    await p.waitForTimeout(500);
  }
  const l = await leave(row, num);
  ok(l.t === 0 && l.solidOn === true && !l.shown, `${row} ${num}: shut again when the car left (door ${l.t}, solid ${l.solidOn})`);
}
// into the back wall at 40 km/h, no brakes: the car stays inside the garage (its middle over 1.8 m from the back wall)
for (const [row, num] of (process.env.ONLY ? [] : [['se', 10], ['nw', 4]])) {
  const r = await drive(row, num, 0, true);
  ok(r.minOut > -r.D + 1.8 && r.minOut < -r.D + 3.2, `${row} ${num} into the back wall flat out: car's middle at ${r.minOut.toFixed(2)} m (back wall at ${-r.D})`);
  await leave(row, num);
}
// down the pit lane past all the south east doors at 50 km/h, 6 m out: none may open
const lane = await p.evaluate(() => {
  const g = __game, G = g.audruPaddock().garageDoors(), F = g.audruPaddock && null;
  const se = G.shut.filter((o) => o.d.row === 'se'), d0 = se[0].d, R = d0.u, N = d0.n;
  const start = [d0.c[0] - R[0] * 240 + N[0] * 6, d0.c[1] - R[1] * 240 + N[1] * 6];
  const first = G.shut.map((o) => o.d.c).reduce((a, c) => a);
  // (start beyond the far end and drive along the row)
  const cs = se.map((o) => o.d.c[0] * R[0] + o.d.c[1] * R[1]), lo = Math.min(...cs) - 15;
  const along = lo, base = d0.c[0] * N[0] + d0.c[1] * N[1] + 6;
  g.place({ x: R[0] * along + N[0] * base, z: R[1] * along + N[1] * base, yaw: Math.atan2(R[0], -R[1]) });
  let opened = new Set();
  for (let i = 0; i < 60 * 18; i++) {
    g.sim(1 / 60, { up: g.car.vx < 13.9 ? 0.6 : 0 });
    // keep it on its line
    const off = g.car.x * N[0] + g.car.z * N[1] - base; g.car.x -= N[0] * off; g.car.z -= N[1] * off; g.car.yaw = Math.atan2(R[0], -R[1]); g.car.vy = 0;
    g.audruPaddock().garages(g.car, 1 / 60, null);
    for (const s of G.shut) if (s.t > 0) opened.add(`${s.d.row} ${s.d.num}`);
  }
  return { opened: [...opened], end: g.car.x * R[0] + g.car.z * R[1] - lo };
});
ok(lane.opened.length === 0 && lane.end > 150, `down the pit lane at 50 km/h, ${lane.end.toFixed(0)} m: doors opened ${lane.opened.join(', ') || 'none'}`);
console.log(fails ? `${fails} FAILED` : 'all passed');
await b.close();
process.exit(fails ? 1 : 0);
