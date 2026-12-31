// Pictures of the Helsinki map from places of one's own choice, as the game draws them (vite dev server on PORT, 5198 by default;
// Playwright, software drawing: a check of the look only). The page is small while it builds and full size for the picture alone.
//   node tools/hel/shots.mjs <out dir> [q=<extra query>] [phone] <view>...
// (CITY=tallinn | tartu | ... another city's page) a view: a name of VIEWS, or name:ex,up,ez,tx,ty,tz[,fov], the eye and what it looks at, heights over the ground
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
export const VIEWS = {
  senate: [405, 1.8, 10016, 392, 9, 9930, 62], esplanadi: [330, 1.8, 10148, 200, 4, 10128, 55], station: [-60, 1.8, 9890, -178, 8, 9800, 60],
  kallio: [470, 1.8, 8330, 560, 6, 8230, 60], kauppatori: [560, 1.8, 10150, 470, 5, 10085, 60],
};
const args = process.argv.slice(2), out = args.shift(), q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
mkdirSync(out, { recursive: true });
const FULL = phone ? { width: 844, height: 390 } : { width: 1280, height: 720 }, SMALL = phone ? { width: 422, height: 195 } : { width: 400, height: 225 };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(phone ? { viewport: SMALL, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: SMALL, deviceScaleFactor: +process.env.DPR || 1 });          // (DPR=2: a picture to show)
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && !/WebSocket|ERR_/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 300)); });
p.on('response', (r) => { if (r.status() >= 400) console.log(r.status(), r.url().replace(/^https?:..[^/]*/, '')); });
const view = (word) => { const [name, own] = word.split(':'); return [name, own ? own.split(',').map(Number) : VIEWS[name]]; };
const list = (names.length ? names : Object.keys(VIEWS)).map(view).filter(([n, c]) => c || console.log('no view', n));
// (the page starts at the first view, not at the track)
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&city=${process.env.CITY || 'helsinki'}&${process.env.CITY === 'riga' ? 'riga' : 'fin'}=1&here=${list[0][1][0]},${list[0][1][2]},0${q ? '&' + q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(+process.env.BUILD || 20000);
await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e !== __game.renderer.domElement : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
let last = null;
for (const [name, c] of list) {
  // (the car stands behind the eye, out of the picture)
  const dx = c[3] - c[0], dz = c[5] - c[2], l = Math.hypot(dx, dz), far = !last || Math.hypot(last[0] - c[0], last[1] - c[2]) > 60;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [c[0] - dx / l * 9, c[2] - dz / l * 9]);
  await p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 60]; }, [c]);
  await p.waitForTimeout(far ? 3000 : 600);
  await p.waitForFunction(() => __game.jobs.pending < 1, null, { timeout: +process.env.JOBS || 45000, polling: 300 }).catch(async () => console.log('still building', await p.evaluate(() => __game.jobs.pending)));
  await p.waitForTimeout(far ? +process.env.WAIT || 3000 : 1000);
  await p.setViewportSize(FULL);
  await p.waitForTimeout(phone ? 1500 : 3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info.render; return `${i.calls} pieces, ${Math.round(i.triangles / 1000)} k triangles`; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 90, timeout: 180000 });
  console.log(name.padEnd(9), r);
  await p.setViewportSize(SMALL);
  last = [c[0], c[2]];
}
await b.close();
