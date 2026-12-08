// Pictures of the Audru circuit's way in and the first hairpin's outside barrier (src/world/prn/audruentry.js):
// node tools/audru-entry-shots.mjs <out dir> [names,comma,separated]
// (vite dev server on PORT, 5198 by default; Playwright, software drawing: slow, only a check of the look). Each view is
// [eye x, height over the ground, z, target x, height over the ground, z, fov], from the spots of Martin's Street View
// shots of 8 Dec 2026 and his oblique of the hairpin.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/audru-entry-shots';
const only = process.argv[3] ? process.argv[3].split(',') : null;
(await import('fs')).mkdirSync(out, { recursive: true });
const VIEWS = {
  oblique: [-170, 75, -20, -252, 0, -145, 50],          // as his oblique: from high over the access road, the barrier beyond
  barrier: [-250, 1.5, -138, -262, 0.9, -172, 60],      // from the run-off grass, the top of the bend
  red: [-246, 1.5, -150, -232, 0.9, -168, 60],          // the red end, round to the guardrail
  fromroad: [-195, 2.2, -95, -246, 1.0, -170, 55],      // his Street View from the access road looking back at it
  island: [-233, 2.3, -226, -214, 2.0, -200, 62],       // the island at the fork: the sign, the gate, the rocks
  fork: [-182, 2.3, -226, -222, 2.0, -212, 60],         // coming in along the entrance road to the fork
  arch: [-189, 2.3, -72, -179, 3.0, -25, 62],           // down the access road through the arch
  parking: [2, 2.3, -292, 55, 2.0, -352, 62],           // the parking strip from its far end
  mouth: [80, 2.3, -372, 30, 2.0, -315, 62],            // from road 102 into the parking strip
  above: [-160, 160, -120, -180, 0, -200, 50],          // the whole way in from above
};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu${process.env.Q ? '&' + process.env.Q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online, #prnpills')) el.style.visibility = 'hidden'; });
const cam = (c) => p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 55]; }, [c]);
for (const [name, v] of Object.entries(VIEWS)) {
  if (only && !only.includes(name)) continue;
  // (the car near the view, so what is built as the car comes is built; then out of the picture)
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 350); __game.place({ x, z, yaw: 0 }); }, [v[3], v[5]]);
  await p.waitForTimeout(8000);
  await p.evaluate(([x, z]) => __game.place({ x, z, yaw: 0 }), [v[0] + 40, v[2] + 40]);
  await cam(v);
  await p.waitForTimeout(+(process.env.WAIT || 9000));
  await p.screenshot({ path: `${out}/${name}.png` });
  console.log(name);
}
await b.close();
