// Pictures of the Audru rallycross's gravel: its racing line (src/world/prn/rxline.js), the damp and dry stretches and the
// corners' ruts (src/world/prn/rallycross.js): node tools/rx-line-shots.mjs <out dir> [course points, comma separated]
// (dev server on PORT, default 5198; ?pline=0 pictures with Q='&pline=0'; each view from 14 m behind and 7 m up the course)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/rx-line-shots';
const AT = (process.argv[3] || '160,250,330,400,470').split(',').map(Number);
(await import('fs')).mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q || ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online')) el.style.visibility = 'hidden'; });
const RX = JSON.parse((await import('fs')).readFileSync(new URL('../src/race/audrurx.json', import.meta.url)));
const BACK = +(process.env.BACK || 14), UP = +(process.env.UP || 7);
for (const i of AT) {
  const a = RX.pts[(i - BACK + RX.pts.length) % RX.pts.length], c = RX.pts[i];
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x: x + 30, z: z + 30, yaw: 0 }); }, c);
  await p.waitForTimeout(6000);
  await p.evaluate(([a, c, up]) => { const g = __game; window.__cam = [a[0], up + g.world.heightAt(a[0], a[1]), a[1], c[0], g.world.heightAt(c[0], c[1]), c[1], 55]; }, [a, c, UP]);
  await p.waitForTimeout(+(process.env.WAIT || 9000));
  await p.screenshot({ path: `${out}/p${i}.png` });
  console.log(`p${i}`, JSON.stringify(await p.evaluate(() => __game.rxPlace()?.info().line)));
}
await b.close();
