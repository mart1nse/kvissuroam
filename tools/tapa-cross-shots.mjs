// Pictures of Tapa's autocross track as the player sees it (as tools/ahvenisto-shots.mjs):
//   node tools/tapa-cross-shots.mjs <out dir> [q=<extra query>] [phone] [x2] [names...]   (dev server on :5198; software drawing, slow)
// Each shot: the car set on a point of the course facing along it, the game's own chase camera, or a camera of its own: the eye
// ahead, up and to the right of the point as the lap goes, what it looks at the same, fov. The HUD hidden. A name `p<point>` is
// the chase camera there, `v<point>` the driver's height, `d<point>` straight down from 130 m. x2: twice as sharp, to show somebody.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/tapacross.json', import.meta.url)));
const P = LAP.pts, N = P.length;
const SHOTS = {
  start: [150, [-60, 5, 6, 30, 1, 0, 60]], hairpin: [1385, [-10, 2, 0, 30, 0, 8, 65]], crest: [130, [-10, 1.6, 0, 40, 1, 0, 62]],
  jump: [845, [-12, 1.8, 0, 30, 2.5, 0, 62]], jumpside: [868, [-8, 3, 30, 4, 0, 0, 55]], south: [470, [-14, 1.8, 0, 25, 0, 12, 65]],
  finish: [172, [-14, 2.6, -9.5, 34, 0.6, 3, 56]], rows: [625, [-6, 2, 2, 40, 0.3, 3, 62]], west: [700, [-8, 3, 2, 60, 0, 6, 65]], north: [1035, [-6, 2.2, -2, 40, 0, 2, 62]],
  paddock: [225, 'at', [13588, 2.4, 3452, 13622, 1.5, 3488, 62]],                    // (its camera by the map: x, up, z of the eye and of what it looks at)
  back: [1010, [-10, 1.7, 0, 40, 0.5, 0, 62]], over: [1100, [-60, 60, 80, 60, 0, 60, 55]], high: [200, [-120, 90, 150, 40, 0, 110, 60]],
};
const args = process.argv.slice(2), out = args.shift();
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone' && a !== 'x2');
const shotOf = (n) => SHOTS[n] || (/^p\d+$/.test(n) ? [+n.slice(1)] : /^v\d+$/.test(n) ? [+n.slice(1), [-7, 1.5, 0, 30, 0.8, 0, 62]] : /^d\d+$/.test(n) ? [+n.slice(1), [0.5, 130, 0, 0, 0, 0, 60]] : null);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : args.includes('x2') ? { viewport: { width: 960, height: 540 }, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 600)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&fin=1&city=tallinn${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(4000);
let first = true;
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const [i, cam, map] = shotOf(name);
  const a = P[i], c = P[(i + 2) % N];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [a[0], a[1], Math.atan2(c[0] - a[0], -(c[1] - a[1]))]);
  if (!first) await p.waitForTimeout(+process.env.NEXT || 5000);
  if (first) {
    // (the place builds a step a frame, and a frame is seconds in software: not drawn until it stands)
    await p.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
    await p.waitForFunction(() => __game.tapaCross()?.info().done, null, { timeout: 120000 }).catch(() => {});
    await p.evaluate(() => { const r = __game.renderer; r.render = r.realRender; });
    await p.waitForTimeout(12000);
  }
  first = false;
  await p.evaluate(([a, c, cam, m]) => {
    if (!cam) { window.__cam = null; return; }
    const g = __game.world;
    if (m) { window.__cam = [m[0], g.heightAt(m[0], m[2]) + m[1], m[2], m[3], g.heightAt(m[3], m[5]) + m[4], m[5], m[6]]; return; }
    const l = Math.hypot(c[0] - a[0], c[1] - a[1]), fx = (c[0] - a[0]) / l, fz = (c[1] - a[1]) / l;
    const at = (f, r) => [a[0] + fx * f - fz * r, a[1] + fz * f + fx * r];
    const e = at(cam[0], cam[2]), t = at(cam[3], cam[5]);
    window.__cam = [e[0], g.heightAt(e[0], e[1]) + cam[1], e[1], t[0], g.heightAt(t[0], t[1]) + cam[4], t[1], cam[6]];
  }, [a, c, cam || null, map]);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(+process.env.NEXT || 5000);
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  console.log(name, await p.evaluate(() => JSON.stringify({ car: [__game.car.x, __game.car.z].map((v) => +v.toFixed(1)), tris: __game.renderer?.info?.render?.triangles })));
}
await b.close();
