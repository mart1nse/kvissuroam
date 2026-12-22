// A car run into an Audru marshal post (src/world/prn/audrumarshal.js createHuts): pictures as it goes through and after.
// node tools/audru-hut-crash.mjs <out dir> [post number, 6] [km/h, 40] [from: back|end] (vite dev server on PORT, 5198).
// The car is put 12 m from the post, aimed at it, and given the speed; the page's own frames drive it (software drawing:
// slow, a check of the look and of what breaks, not of the timing).
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/audru-hut-crash';
const n = +(process.argv[3] || 6), kmh = +(process.argv[4] || 40), from = process.argv[5] || 'back';
(await import('fs')).mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q ? `&${process.env.Q}` : ""}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.audru?.()?.info().done, null, { timeout: 300000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online, #prnpills')) el.style.visibility = 'hidden'; });
const q = await p.evaluate((n) => { const o = __game.audru().posts.find((x) => x.n === n); return { x: o.x, z: o.z, yaw: o.yaw, pole: o.pole }; }, n);
const cs = Math.cos(q.yaw), sn = Math.sin(q.yaw);
// (behind: from the far side of the track; end: along the hut from its end away from the pole)
let dx = -cs, dz = sn;
if (from === 'end') { dx = sn; dz = cs; if ((q.pole[0] - q.x) * dx + (q.pole[1] - q.z) * dz > 0) { dx = -dx; dz = -dz; } }
const sx = q.x + dx * 12, sz = q.z + dz * 12, yaw = Math.atan2(-dx, dz);
await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); }, [sx, sz]);
await p.evaluate(([x, z, yaw]) => { __game.place({ x, z, yaw }); }, [sx, sz, yaw]);
await p.waitForTimeout(5000);
await p.screenshot({ path: `${out}/0-before.png` });
await p.evaluate(([x, z, yaw, v]) => { const c = __game.car; c.x = x; c.z = z; c.yaw = yaw; c.vx = v; c.vy = 0; }, [sx, sz, yaw, kmh / 3.6]);
for (let i = 1; i <= 6; i++) {
  await p.waitForTimeout(350);
  await p.screenshot({ path: `${out}/${i}.png` });
}
await p.waitForTimeout(4000);
await p.screenshot({ path: `${out}/7-after.png` });
console.log(JSON.stringify(await p.evaluate(() => ({ huts: __game.audru().hutsInfo(), speed: Math.hypot(__game.car.vx, __game.car.vy) * 3.6 }))));
await b.close();
