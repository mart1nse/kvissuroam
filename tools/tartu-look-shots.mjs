// Pictures of Tartu as the player sees it, with what each frame draws, for the trial of the richer look's light part
// there (?rich=1 on a Tartu page: the finish and a town's haze; Martin, 15 Dec 2026; CLAUDE.md "The richer look"); as
// tools/audru-look-shots.mjs:
//   node tools/tartu-look-shots.mjs <out dir> [q=<extra query>] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each shot: the car set on a spot facing along the road, the game's own chase camera, the HUD hidden. The look is on
// (rich=1); `q=rich=0` gives the pictures without it, for a before and after; `phone` takes them as a phone of 844 by 390.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/track.json', import.meta.url))).pts;
const STAGE = JSON.parse(readFileSync(new URL('../src/race/raadi.json', import.meta.url))).pts;
const along = (P, i) => [P[i][0], P[i][1], Math.atan2(P[i + 4][0] - P[i][0], -(P[i + 4][1] - P[i][1]))];
// name: [x, z, yaw]  (the Riia and Turu junction as the perf check stands there; the Toomemägi lap; the river; the
// Raadi stage across the park towards the town; a long street out of the centre)
const SHOTS = {
  riia: [1930, 3160, Math.atan2(-50, 50)],
  lap: along(LAP, 0),
  toome: along(LAP, 900),
  river: [2300, 3640, Math.atan2(1840 - 2300, -(3080 - 3640))],
  raadi: along(STAGE, 360),
  stage: along(STAGE, 530),
  // a painted house front seen along it (Pepleri's white 1950s block: its windows, for the window mirrors)
  front: [1188, 3318, Math.atan2(30, -54)],
  street: [1500, 2500, Math.atan2(1575 - 1500, -(2260 - 2500))],
  // the lap's first left corner (the green glass building) and Vabank's glass grid on the right-hander, near
  corner: [1546, 2978, Math.atan2(1528 - 1546, -(3001 - 2978))],
  vabank: along(LAP, 62),
  // Orident's glass bays with the roller blinds behind (Baeri and Jakobi)
  orident: [957, 2603, Math.atan2(960 - 957, -(2626 - 2603))],
  vabanknear: [1470, 3030, Math.atan2(1452 - 1470, -(3005 - 3030))],
};
const args = process.argv.slice(2), out = args.shift();
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&city=tartu${/(^|&)rich=/.test(q) ? '' : '&rich=1'}${q ? '&' + q : ''}`);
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
