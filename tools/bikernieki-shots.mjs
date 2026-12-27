// Pictures of the Biķernieki circuit as the player sees it, with what each frame draws (as tools/ahvenisto-shots.mjs):
//   node tools/bikernieki-shots.mjs <out dir> [port=5198] [q=<extra query>] [phone] [rx] [wait=ms] [views...]        (dev server; software drawing, slow)
// `rx`: by the metres of the rallycross track inside it.
// A view is metres along the lap (`480`: the game's own chase camera there) or a camera of its own, `240:back:up:ahead[:side[:fov]]` in metres.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ALL = ['3620', '20', '110', '230', '330', '470', '560', '640', '880', '1160', '1290', '1520', '1860', '2020', '2340', '2690', '2830', '3000', '3200', '3360', '3500'];
const args = process.argv.slice(2), out = args.shift(), opt = (k, d) => (args.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const rx = args.includes('rx'), { pts: P } = JSON.parse(readFileSync(new URL(`../src/race/${rx ? 'bikrx' : 'bikernieki'}.json`, import.meta.url))), N = P.length, STEP = rx ? 1 : 2;
const phone = args.includes('phone'), views = args.filter((a) => !a.includes('=') && a !== 'phone' && a !== 'rx');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
const q = opt('q', '');
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga${q ? '&' + q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
for (const v of views.length ? views : ALL) {
  const [i, back, up, ahead, side = 0, fov = 60] = v.split(':').map(Number), k = Math.round(i / STEP) % N, a = P[k], c = P[(k + 1) % N];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [...a, Math.atan2(c[0] - a[0], -(c[1] - a[1]))]);
  // (the queue does a few milliseconds a frame, and a frame here takes a second: what the places queued is done in one go)
  await p.evaluate(async () => { const { jobs } = await import('/src/jobs.js'); for (let k = 0; k < 90 && !__game.bik?.()?.done; k++) { jobs.finishPlaces(); await new Promise((r) => setTimeout(r, 250)); } });
  await p.waitForTimeout(+opt('wait', '9000'));
  await p.evaluate(([cam, x, z, fx, fz]) => {
    const l = Math.hypot(fx, fz), h = __game.world.heightAt(x, z), at = (f, r) => [x + (fx * f - fz * r) / l, z + (fz * f + fx * r) / l];
    if (!cam) { window.__cam = null; return; }
    const e = at(-cam[0], cam[3]), t = at(cam[2], 0); window.__cam = [e[0], h + cam[1], e[1], t[0], h + 1, t[1], cam[4]];
  }, [back === undefined ? null : [back, up, ahead, side, fov], ...a, c[0] - a[0], c[1] - a[1]]);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info.render; return { calls: i.calls, k: Math.round(i.triangles / 1000), level: __game.gfx.level, t: JSON.stringify(__game.bik?.()) }; });
  await p.screenshot({ path: `${out}/${v.replace(/:/g, '_')}${phone ? 'p' : ''}.jpg`, type: 'jpeg', quality: 82, timeout: 180000 });
  console.log(v.padEnd(18), `${r.calls} pieces, ${r.k} thousand triangles (level ${r.level}) ${r.t}`);
}
await b.close();
