// Pictures of the Ahvenisto circuit as the player sees it, with what each frame draws (as tools/rapla-look-shots.mjs):
//   node tools/ahvenisto-shots.mjs <out dir> [q=<extra query>] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each shot: the car set on a lap point facing along the lap, the game's own chase camera (`wide` and `bridge` a camera of
// their own), the HUD hidden. `q=rich=0` the pictures without the look; `phone` as a phone of 844 by 390.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url)));
const P = LAP.pts, N = P.length;
// name: [lap point, camera of its own or none]  (its own: the eye ahead, up and to the right of the point, as the lap
// goes; what it looks at the same; fov)
const TOWN = [[25, -60], [40, -90]];        // (the gate by Poltinahontie)
const SHOTS = { start: [1390], first: [120], stadium: [320], over: [552], drop: [700], low: [800], under: [962], climb: [1030], last: [1250], wide: [1390, [-40, 9, -30, 60, 0, 40, 55]], bridge: [962, [-30, 4, 8, 10, 0, 0, 55]], close: [966, [-8, 1.7, 0, 20, 2.5, 0, 70]], gate: [-1],
  // the crossing from every side (Martin, 20 Dec 2026: "review all under and oerpasses so that they make sense")
  under2: [986, [30, 4, -3, -10, 0, 0, 55]], underlow: [966, [-16, 1.3, 0, 20, 1.5, 0, 70]], underlow2: [984, [18, 1.3, 0, -20, 1.5, 0, 70]],
  decklow: [558, [-14, 1.5, 0, 20, 1, 0, 70]], decklow2: [574, [14, 1.5, 0, -20, 1, 0, 70]], top: [974, [0.5, 48, 0, 0, 0, 0, 55]], side: [974, [0, 7, -34, 0, 2, 0, 50]],
  // the kerbs, rails and walls (Martin, 21 Dec 2026: "review the placement and sizing of all the track furniture")
  kerb1: [748], kerb2: [778], kerblow: [752, [-6, 1.2, 0, 12, 0.2, -4, 60]], pitwall: [1384, [-12, 1.5, -1, 20, 1, 4, 60]], hairtop: [110, [0.5, 70, 0, 0, 0, 0, 55]], railwood: [1180, [-8, 1.6, 0, 16, 0.6, 3, 65]],
  tyres: [96, [-6, 1.6, -2, 16, 0.4, -9, 65]],
  // the race grid's boxes, the boards before the first hairpin, a marshal post (ChatGPT's places, Martin: "lets try yes")
  grid: [1362, [-2, 7, 0, 34, 0, 0, 60]],
  board: [66, [0, 2, 0, 40, 2, -14, 60]],
  post: [122, [0, 1.6, 0, 20, 1, 9, 55]],
  // the paddock's buildings and the grandstand
  stand: [8, [0, 2, 4, 45, 3, -16, 60]], paddock: [40, [0, 3, -3, 40, 2, 40, 70]], stadium: [60, [-90, 70, 70, 60, 0, -10, 55]], hallview: [70, [0, 2, -4, 30, 4, 50, 60]],
  // from a drone, straight down, part by part round the lap (the white lines are the game's own edges)
  d0: [0, [0.5, 130, 0, 0, 0, 0, 60]], d128: [128, [0.5, 130, 0, 0, 0, 0, 60]], d256: [256, [0.5, 130, 0, 0, 0, 0, 60]], d384: [384, [0.5, 130, 0, 0, 0, 0, 60]], d512: [512, [0.5, 130, 0, 0, 0, 0, 60]], d640: [640, [0.5, 130, 0, 0, 0, 0, 60]], d768: [768, [0.5, 130, 0, 0, 0, 0, 60]], d896: [896, [0.5, 130, 0, 0, 0, 0, 60]], d1024: [1024, [0.5, 130, 0, 0, 0, 0, 60]], d1152: [1152, [0.5, 130, 0, 0, 0, 0, 60]], d1280: [1280, [0.5, 130, 0, 0, 0, 0, 60]], d1408: [1408, [0.5, 130, 0, 0, 0, 0, 60]] };
const args = process.argv.slice(2), out = args.shift();
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&fin=1&city=hameenlinna${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const [i, cam] = SHOTS[name];
    const a = i < 0 ? TOWN[0] : P[i], c = i < 0 ? TOWN[1] : P[(i + 1) % N];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [a[0], a[1], Math.atan2(c[0] - a[0], -(c[1] - a[1]))]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  if (cam) await p.evaluate(([c, x, z, fx, fz]) => { const h = __game.world.heightAt(x, z), at = (f, r) => [x + fx * f - fz * r, z + fz * f + fx * r], e = at(c[0], c[2]), t = at(c[3], c[5]); window.__cam = [e[0], h + c[1], e[1], t[0], h + c[4], t[1], c[6]]; }, [cam, a[0], a[1], (c[0] - a[0]) / Math.hypot(c[0] - a[0], c[1] - a[1]), (c[1] - a[1]) / Math.hypot(c[0] - a[0], c[1] - a[1])]);
  else await p.evaluate(() => { window.__cam = null; });
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(6000);
  const r = await p.evaluate(() => { const g = __game, i = g.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: g.gfx.level, far: Math.round(g.camera.far), fog: [Math.round(g.scene.fog.near), Math.round(g.scene.fog.far)], left: g.haze.left, lens: g.look?.lensRead?.() }; });
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(name.padEnd(8), `${r.calls} pieces, ${r.ktris} thousand triangles, ${r.left} left out by the haze, lens ${r.lens} (level ${r.level}, view ${r.far} m, haze ${r.fog[0]} to ${r.fog[1]} m)`);
}
await b.close();
