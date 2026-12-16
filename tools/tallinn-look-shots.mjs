// Pictures of Tallinn as the player sees it, with what each frame draws, for Tartu's look carried to Tallinn (?rich=1 on a
// Tallinn page; Martin, 15 Dec 2026; CLAUDE.md "The richer look"); as tools/tartu-look-shots.mjs:
//   node tools/tallinn-look-shots.mjs <out dir> [q=<extra query>] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each shot: the car set on a spot facing along the road, the game's own chase camera, the HUD hidden. The look is on
// (rich=1); `q=rich=0` gives the pictures without it, for a before and after; `phone` takes them as a phone of 844 by 390.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/pirita.json', import.meta.url))).pts;
const VELO = JSON.parse(readFileSync(new URL('../src/race/velopath.json', import.meta.url))).pts;
const along = (P, i) => [P[i][0], P[i][1], Math.atan2(P[i + 4][0] - P[i][0], -(P[i + 4][1] - P[i][1]))];
// name: [x, z, yaw]  (the Pirita-Kose lap: its start, the Kose bend, Kloostrimetsa's woods, Merivälja by the sea; the
// velodrome's straight and its banking)
const SHOTS = {
  start: along(LAP, 2637 % (LAP.length - 5)),
  kose: along(LAP, 400),
  woods: along(LAP, 1200),
  seaside: along(LAP, 2000),
  velo: along(VELO, 20),
  bank: along(VELO, 170),
  straight: along(VELO, 330),
};
const args = process.argv.slice(2), out = args.shift();
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&city=tallinn${/(^|&)rich=/.test(q) ? '' : '&rich=1'}${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const [x, z, yaw] = SHOTS[name];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(6000);
  const r = await p.evaluate(() => { const g = __game, i = g.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: g.gfx.level, far: Math.round(g.camera.far), fog: [Math.round(g.scene.fog.near), Math.round(g.scene.fog.far)], left: g.haze.left, squares: g.world.loaded?.() ?? null, gl: Math.round((g.renderer.info.memory.geometries)), tex: g.renderer.info.memory.textures }; });
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(name.padEnd(8), `${r.calls} pieces, ${r.ktris} thousand triangles, ${r.left} left out by the haze (level ${r.level}, view ${r.far} m, haze ${r.fog[0]} to ${r.fog[1]} m; ${r.gl} geometries, ${r.tex} textures)`);
}
await b.close();
