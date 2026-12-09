// Pictures of the Audru paddock and the pit garages' fronts (src/world/prn/audrupaddock.js, src/world/prn/audrupits.js):
// node tools/audru-paddock-shots.mjs <out dir> [view names,comma,separated] (vite dev server on PORT, 5198 by default;
// Playwright, software drawing: slow, only a check of the look).
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/audru-paddock-shots';
const only = process.argv[3] ? process.argv[3].split(',') : null;
(await import('fs')).mkdirSync(out, { recursive: true });
// [name, eye x, eye height over the ground, eye z, look x, look height, look z, fov]
// the pit rows' frame (src/world/prn/audrupits.js): r along the rows to the south east, p across them to the paddock
const F = (r, p) => [0.8161 * r + 0.5775 * p, 0.5775 * r - 0.8161 * p];
const V = (name, er, eh, ep, lr, lh, lp, fov) => { const e = F(er, ep), l = F(lr, lp); return [name, e[0], eh, e[1], l[0], lh, l[1], fov]; };
const VIEWS = [
  V('service-above', 200, 45, -150, 242, 0, -110, 50),
  V('service-yard', 222, 3, -80, 248, 1.5, -125, 60),
  V('service-from-lot', 205, 3, -128, 250, 2, -115, 60),
  V('service-from-track', 268, 4, -95, 240, 1.5, -125, 60),
  V('paddock-above', 40, 70, -200, 140, 0, -120, 55),
  V('paddock-low', 50, 3, -150, 120, 1.5, -120, 60),
  V('paddock-tents', 150, 3, -112, 90, 1.5, -128, 60),
  V('paddock-back', 120, 2.5, -160, 30, 1.5, -168, 60),
  V('pitlane-se', 205, 2.2, -187, 150, 1.6, -180, 55),
  V('pitlane-mid', 130, 2.2, -187.5, 85, 1.6, -180, 55),
  V('pitlane-lift', 104, 2.0, -186.5, 120, 1.0, -180, 62),
  V('pitlane-open', 152, 2.0, -186.5, 166, 1.4, -179.5, 62),
  V('pitlane-front', 72, 2.0, -188, 72, 1.6, -179.5, 70),
  V('pitlane-nw', 10, 2.2, -187, -40, 1.6, -178, 55),
  V('garage-close', 79, 1.7, -188, 87, 1.2, -176, 60),
  V('garage-straight', 85.9, 1.6, -190, 85.9, 1.2, -175, 60),
  V('tents-gt3', 62, 2.2, -127, 74, 1.0, -136, 60),
  V('tents-team', 101, 2.0, -131, 108, 1.0, -122, 62),
  V('tents-above', 60, 22, -110, 90, 0, -130, 55),
  V('garage-gt3', 133.8, 1.6, -190, 133.8, 1.2, -175, 60),
  V('garage-gt3b', 47.6, 1.6, -190, 47.6, 1.2, -175, 60),
  V('garage-half', 117, 1.6, -188, 124.3, 1.0, -176, 60),
];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q ? '&' + process.env.Q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online, #prnpills')) el.style.visibility = 'hidden'; });
await p.evaluate(async () => { await __game.world.loadAround(60, 200, 400); __game.place({ x: 60, z: 215, yaw: 0 }); });
await p.waitForTimeout(+(process.env.BUILD || 30000));
for (const [name, ex, ey, ez, lx, ly, lz, fov] of VIEWS) {
  if (only && !only.includes(name)) continue;
  await p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6]]; }, [[ex, ey, ez, lx, ly, lz, fov]]);
  await p.waitForTimeout(+(process.env.WAIT || 5000));
  await p.screenshot({ path: `${out}/${name}.png` });
  console.log(name);
}
await b.close();
