// Pictures of Vantaa's kart track (Helsinki's page, ?fin=1) as the player sees it, with what each frame draws:
//   node tools/vantaa-shots.mjs <out dir> [q=<extra query>] [phone] [names or lap metres ...]   (dev server on :5198; software drawing)
// Each shot: the car set on a lap point facing along the lap, the game's own chase camera, or a camera of its own: the eye so many
// metres ahead, up and to the right of the point, what it looks at the same, its angle. A bare number is that metre of the lap seen
// by a kart's driver (as in the video of September 2026); `c<number>` the chase camera there, `t<number>` straight down from 30 m.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(readFileSync(new URL('../src/race/vantaa.json', import.meta.url))).pts, N = P.length;
const SHOTS = {
  start: [1230], line: [1270, [-6, 1.5, 0, 24, 0.5, 0, 62]], grid: [1240, [0, 16, 0, 26, 0, 0.1, 55]], paddock: [1240, [0, 2.2, 0, 14, 1.5, 22, 65]], paddocktop: [1200, [-10, 26, -6, 16, 0, 26, 60]],
  kerb: [215, [-6, 0.9, 0, 6, 0, -3.5, 60]], kerb2: [1012, [-7, 0.9, 1, 6, 0, -3.5, 60]], tyres: [560, [-8, 1.2, 0, 8, 0.4, -9, 60]], pavers: [388, [-6, 1.6, 0, 8, 0, -9, 60]], rock: [300, [-10, 1.6, -2, 14, 3, 14, 65]], rock2: [230, [0, 2, 0, 10, 4, 20, 65]],
  hut: [660, [-10, 1.6, 0, 10, 1, 8, 60]], top: [640, [0.5, 300, 0, 0, 0, 0, 62]], low: [287, [-20, 1.4, 0, 20, 0.6, 0, 62]], boards: [180, [-6, 1.6, 0, 20, 1, 0, 62]],
};
const args = process.argv.slice(2), out = args.shift(), q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')));
p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load|WebSocket/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 500)); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&fin=1&city=helsinki&track=rx${q ? '&' + q : ''}`);
await p.waitForFunction(() => (window.__game?.world && window.__game.car) || /Could not load/.test(document.body.innerText), null, { timeout: 100000 });
if (await p.evaluate(() => !window.__game?.car)) { console.log(await p.evaluate(() => document.body.innerText.match(/Could not load[^\n]*/)[0])); process.exit(1); }
const put = (m) => p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw }); }, [P[m][0], P[m][1], Math.atan2(P[(m + 3) % N][0] - P[m][0], -(P[(m + 3) % N][1] - P[m][1]))]);
await put(1230);
await p.waitForFunction(() => __game.vantaa()?.info().done, null, { timeout: 90000 }).catch(() => console.log('NOT BUILT', 'waited 90 s'));
console.log(JSON.stringify(await p.evaluate(() => __game.vantaa()?.info())));
await p.waitForTimeout(+process.env.WAIT || 9000);
await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const n = /^[ct]?\d+$/.test(name) ? +name.replace(/\D/g, '') % N : 0;
  const [m, cam] = SHOTS[name] || (name[0] === 'c' ? [n] : [n, name[0] === 't' ? [0.5, 30, 0, 0, 0, 0, 60] : [0, 1.05, 0, 12, 0.6, 0, 74]]);
  await put(/^\d+$/.test(name) ? (m + N - 12) % N : m);           // (a driver's view: the car waits 12 m behind)
  if (cam) await p.evaluate(([c, x, z, fx, fz]) => { const h = __game.world.heightAt(x, z), at = (f, r) => [x + fx * f - fz * r, z + fz * f + fx * r], e = at(c[0], c[2]), t = at(c[3], c[5]); window.__cam = [e[0], h + c[1], e[1], t[0], h + c[4], t[1], c[6]]; }, [cam, P[m][0], P[m][1], ...((a, d) => { const l = Math.hypot(d[0] - a[0], d[1] - a[1]); return [(d[0] - a[0]) / l, (d[1] - a[1]) / l]; })(P[m], P[(m + 3) % N])]);
  else await p.evaluate(() => { window.__cam = null; });
  await p.waitForTimeout(+process.env.SHOT || 5000);
  const r = await p.evaluate(() => { const g = __game, i = g.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: g.gfx.level, fog: [Math.round(g.scene.fog.near), Math.round(g.scene.fog.far)], programs: i.programs.length }; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  console.log(name.padEnd(8), `${r.calls} pieces, ${r.ktris} thousand triangles, ${r.programs} programs (level ${r.level}, haze ${r.fog[0]} to ${r.fog[1]} m)`);
}
await b.close();
