// Pictures of the Audru circuit's marshal posts and their LED flag panels (src/world/prn/audrumarshal.js):
// node tools/audru-marshal-shots.mjs <out dir> [post numbers,comma,separated] (vite dev server on PORT, 5198 by default;
// Playwright, software drawing: slow, only a check of the look). Per post: as a driver comes to it (from the lap 50 m
// back, 1.2 m up) and close by from behind the barrier; then post 8 again with its panel lit yellow (the rest stay green)
// (a stopped car put on the lap after it), and the whole lap from above with the posts' numbers.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/audru-marshal-shots';
const only = process.argv[3] ? process.argv[3].split(',').map(Number) : null;
(await import('fs')).mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q ? '&' + process.env.Q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.audru?.(), null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online, #prnpills')) el.style.visibility = 'hidden'; });
await p.waitForFunction(() => __game.audru().info().done, null, { timeout: 240000 });
const posts = await p.evaluate(() => __game.audru().posts.map((q) => ({ n: q.n, x: q.x, z: q.z, li: q.li, pole: q.pole, face: q.face })));
const lap = await p.evaluate(async () => (await import('/src/race/audru.json')).default.pts);
const N = lap.length;
const cam = (c) => p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 55]; }, [c]);
async function shot(name, v, near) {
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, near);
  await p.waitForTimeout(6000);
  await p.evaluate(([x, z]) => __game.place({ x, z, yaw: 0 }), [near[0] + 30, near[1] + 30]);
  await cam(v);
  await p.waitForTimeout(+(process.env.WAIT || 7000));
  await p.screenshot({ path: `${out}/${name}.png` });
  console.log(name);
}
for (const q of posts) {
  if (only && !only.includes(q.n)) continue;
  const a = lap[(q.li - 14 + N) % N];
  await shot(`post${q.n}-coming`, [a[0], 1.2, a[1], q.pole[0], 2.2, q.pole[1], 34], [q.x, q.z]);
  // (from the track side, a little towards the cars coming: the window, the panel's face)
  const fx = Math.sin(q.face), fz = Math.cos(q.face), dx = lap[q.li][0] - q.x, dz = lap[q.li][1] - q.z, l = Math.hypot(dx, dz);
  await shot(`post${q.n}-near`, [q.x + (dx / l) * 6 + fx * 4, 1.8, q.z + (dz / l) * 6 + fz * 4, q.x, 1.8, q.z, 55], [q.x, q.z]);
}
if (!only || only.includes(8)) {
  // a car stopped on the lap after post 8: the panels as they show it (the page's own update, fed a still car)
  const q = posts.find((o) => o.n === 8), s = lap[(q.li + 30) % N];
  await p.evaluate(([x, z]) => { __game.audru().panels().test = [{ id: 'still', x, z }]; }, s);
  const a = lap[(q.li - 14 + N) % N];
  await cam([a[0], 1.2, a[1], q.pole[0], 2.2, q.pole[1], 34]);
  await p.waitForFunction(() => __game.audru().panels().shown().includes(1), null, { timeout: 60000 });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: `${out}/post8-yellow.png` });
  await p.waitForTimeout(450);
  await p.screenshot({ path: `${out}/post8-yellow-b.png` });      // (it flashes: one of the two catches it lit)
  const g = posts.find((o) => o.n === 9), c = lap[(g.li - 14 + N) % N];
  await shot('post9-green', [c[0], 1.2, c[1], g.pole[0], 2.2, g.pole[1], 34], [g.x, g.z]);
  console.log('post8-yellow', await p.evaluate(() => __game.audru().panels().shown()));
}
await b.close();
