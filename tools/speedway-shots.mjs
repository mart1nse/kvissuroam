// Pictures of the Biķernieki speedway as the player sees it, with what each frame draws (as tools/bikernieki-shots.mjs):
//   node tools/speedway-shots.mjs <out dir> [port=5198] [q=<extra query>] [phone] [views...]        (dev server; software drawing, slow)
// A view is metres along the lap (`46`: the game's own chase camera there) or a camera of its own from there, `46:back:up:ahead[:side[:fov]]` in metres
// (side to the right, towards the fence).
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const { pts: P } = JSON.parse(readFileSync(new URL('../src/race/speedway.json', import.meta.url))), N = P.length;
const ALL = ['20', '70', '130', '200', '290', '350', '30:14:3.2:12', '46:0:34:60:-40:60'];
const args = process.argv.slice(2), out = args.shift(), opt = (k, d) => (args.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const phone = args.includes('phone'), views = args.filter((a) => !a.includes('=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if ((m.type() === 'error' && !/Failed to load resource/.test(m.text())) || /speedway/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
const q = opt('q', '');
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga${q ? '&' + q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
for (const v of views.length ? views : ALL) {
  const [i, back, up, ahead, side = 0, fov = 60] = v.split(':').map(Number), k = Math.round(i) % N, a = P[k], c = P[(k + 3) % N];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [...a, Math.atan2(c[0] - a[0], -(c[1] - a[1]))]);
  // (the queue does a few milliseconds a frame, and a frame here takes a second: what the places queued is done in one go)
  await p.evaluate(async () => { const { jobs } = await import('/src/jobs.js'); for (let k = 0; k < 90 && !(__game.speedway?.()?.done && __game.bik?.()?.done); k++) { jobs.finishPlaces(); await new Promise((r) => setTimeout(r, 250)); } });
  await p.waitForTimeout(+opt('wait', '7000'));
  await p.evaluate(([cam, x, z, fx, fz]) => {
    const l = Math.hypot(fx, fz), h = __game.world.heightAt(x, z), at = (f, r) => [x + (fx * f - fz * r) / l, z + (fz * f + fx * r) / l];
    if (!cam) { window.__cam = null; return; }
    const e = at(-cam[0], cam[3]), t = at(cam[2], 0); window.__cam = [e[0], h + cam[1], e[1], t[0], h + 1, t[1], cam[4]];
  }, [back === undefined ? null : [back, up, ahead, side, fov], ...a, c[0] - a[0], c[1] - a[1]]);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info.render; return { calls: i.calls, k: Math.round(i.triangles / 1000), level: __game.gfx.level, t: JSON.stringify(__game.speedway?.()) }; });
  await p.screenshot({ path: `${out}/${v.replace(/:/g, '_')}${phone ? 'p' : ''}.jpg`, type: 'jpeg', quality: 82, timeout: 180000 });
  console.log(v.padEnd(18), `${r.calls} pieces, ${r.k} thousand triangles (level ${r.level}) ${r.t}`);
}
await b.close();
