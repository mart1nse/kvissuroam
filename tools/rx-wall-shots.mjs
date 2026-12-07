// Pictures of the Audru rallycross's tyre walls (src/world/prn/rallycross.js): node tools/rx-wall-shots.mjs <out dir>
// (vite dev server on PORT, 5198 by default; Playwright, software drawing: slow, only a check of the look).
//  hairpin: from over the hairpin's mouth, as Martin's own screenshot of 7 Dec 22:57 (the island's wall, the tractor
//  tyre, the gravel fading at the edges); wall: a wall and its bank seen from the course, at eye height; bank: the same
//  from behind the bank; crash: the same wall after a car went into it at 80 km/h.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/rx-wall-shots';
(await import('fs')).mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online')) el.style.visibility = 'hidden'; });
const WALL = process.env.WALL || 'pond corner';
// the camera: [eye x, y over the ground, z, target x, y over the ground, z, fov]
const cam = (c) => p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 55]; }, [c]);
const near = (x, z) => p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [x, z]);
const wallView = (wall, side) => p.evaluate(async ([wall, side]) => {
  const RX = (await import('/src/race/audrurx.json')).default, W = RX.walls.find((q) => q.name === wall), k = W.pts.length >> 1;
  const m = W.pts[k], [bx, bz] = W.back[k], a = W.pts[Math.max(0, k - 3)], c = W.pts[Math.min(W.pts.length - 1, k + 3)];
  const l = Math.hypot(c[0] - a[0], c[1] - a[1]), ux = (c[0] - a[0]) / l, uz = (c[1] - a[1]) / l;
  // from the course (side -1): 7 m in front, 5 m along; from behind the bank (side 1): 9 m behind, 4 m along
  const d = side < 0 ? -7 : 9, s = side < 0 ? -5 : 4;
  return [m[0] + bx * d + ux * s, side < 0 ? 1.4 : 2.6, m[1] + bz * d + uz * s, m[0] + bx * 0.8, 0.5, m[1] + bz * 0.8, 50];
}, [wall, side]);
const shoot = async (name) => { await p.waitForTimeout(+(process.env.WAIT || 9000)); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name); };

await near(297, 165);
await p.waitForTimeout(12000);
// (the car out of the pictures)
await p.evaluate(() => __game.place({ x: 330, z: 120, yaw: 0 }));
await cam([296, 16, 190, 299, 0, 160]); await shoot('hairpin');
const wv = await wallView(WALL, -1);
await cam(wv); await shoot('wall');
await cam(await wallView(WALL, 1)); await shoot('bank');
// into it at 80 km/h, then the same view
await p.evaluate(async (wall) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car;
  const W = RX.walls.find((q) => q.name === wall), k = W.pts.length >> 1, m = W.pts[k], [bx, bz] = W.back[k];
  g.place({ x: m[0] - bx * 10, z: m[1] - bz * 10, yaw: Math.atan2(bx, -bz) });
  for (let t = 0; t < 20; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  car.vx = 80 / 3.6; car.vy = 0;
  for (let t = 0; t < 150; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
}, WALL);
await cam(wv); await shoot('crash');
await b.close();
