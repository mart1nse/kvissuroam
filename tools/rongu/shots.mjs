// Pictures of Rõngu as a player sees it (the dev server on :5198; tools/prn/blend-shots.mjs's way: the page drawn small while a spot
// builds, whole for the picture):
//   node tools/rongu/shots.mjs <out dir> [phone] [q=<extra query>] [names or name:ex,up,ez,tx,up,tz[,fov] ...]
// A view: the eye on the map, its height over the ground, what it looks at, the same. The page has ?city=tartu&fin=1.
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const VIEWS = {
  portal: [-7120, 1.7, 13073, -7172, 5, 13096, 60], entry: [-7600, 1.7, 13299, -7700, 1.5, 13346, 60],
  church: [-8578, 2.2, 14090, -8537, 15, 14103, 70], churchup: [-8620, 14, 14060, -8530, 14, 14104, 55], churchback: [-8470, 3, 14120, -8515, 9, 14098, 65],
  ruin: [-9622, 1.8, 12950, -9648, 5, 12966, 65], ruinback: [-9672, 1.8, 12985, -9648, 5, 12966, 65], lava: [-8543, 1.8, 13402, -8552, 3, 13364, 60], lavastage: [-8556, 1.7, 13378, -8552, 2.4, 13360, 65],
  centre: [-8385, 1.7, 14175, -8385, 2.5, 14240, 65], coop: [-8306, 1.8, 14078, -8334, 2.5, 14054, 65], works: [-8560, 1.8, 14135, -8605, 1, 14155, 65], school: [-8470, 1.8, 13500, -8435, 2, 13465, 65], fuel: [-9530, 1.8, 13640, -9496, 2.5, 13628, 65],
  kevili: [-9560, 1.8, 13735, -9345, 12, 13600, 65], kevilinear: [-9500, 1.8, 13560, -9360, 12, 13605, 70], silos: [-9345, 1.8, 13650, -9315, 8, 13600, 75], silosback: [-9240, 1.8, 13560, -9310, 11, 13620, 70],
  over: [-8385, 90, 14480, -8420, 0, 14150, 55],
};
const args = process.argv.slice(2), out = args.shift(), q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
mkdirSync(out, { recursive: true });
const FULL = phone ? { width: 844, height: 390 } : { width: 1280, height: 720 }, SMALL = phone ? { width: 422, height: 195 } : { width: 400, height: 225 };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(phone ? { viewport: SMALL, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: SMALL });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && !/WebSocket|404|ERR_/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 300)); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&city=tartu&fin=1${q ? '&' + q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(+process.env.BUILD || 5000);
await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e !== __game.renderer.domElement : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
let last = null;
for (const word of names.length ? names : Object.keys(VIEWS)) {
  const [name, own] = word.split(':'), c = own ? own.split(',').map(Number) : VIEWS[name];
  if (!c) { console.log('no view', name); continue; }
  const dx = c[3] - c[0], dz = c[5] - c[2], l = Math.hypot(dx, dz), far = !last || Math.hypot(last[0] - c[0], last[1] - c[2]) > 60;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [c[0] - dx / l * 9, c[2] - dz / l * 9]);      // (the car stands behind the eye)
  await p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 60]; }, [c]);
  await p.waitForTimeout(far ? 2500 : 600);
  await p.waitForFunction(() => __game.jobs.pending < 1, null, { timeout: 40000, polling: 300 }).catch(() => console.log('still building'));
  await p.waitForTimeout(far ? +process.env.WAIT || 3000 : 1000);
  await p.setViewportSize(FULL);
  await p.waitForTimeout(phone ? 1500 : 3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info.render; return `${i.calls} pieces, ${Math.round(i.triangles / 1000)} k triangles`; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  console.log(name.padEnd(9), r);
  await p.setViewportSize(SMALL);
  last = [c[0], c[2]];
}
await b.close();
