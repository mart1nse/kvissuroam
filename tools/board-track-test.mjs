// Which track LAP TIMES opens on (src/race/board.js `show`, main.js `boardTrack`; Martin 29 Nov 2026: opened beside a
// driver on the Majoraadi stage it showed Toomemägi's times first). On a desktop with the drag strip (?drag=1) and the
// live site's board (so the tables are full), each case opens the board as the player would (L, or the garage's
// LAP TIMES) and reads the tab that is on:
//  - free roam at the start driveway, on the Toomemägi lap, along the Majoraadi stage (start, middle, finish, its
//    edge), at the drag strip, and out in the country nearer one than the others (the nearest);
//  - after a lap or a stage run, driven on away from it (the track timed on last, for 10 minutes);
//  - watching another car (a Toomemägi record replay) while one's own car waits at Majoraadi: the watched car's
//    track; and one watched on the stage while one's own car is in town: Majoraadi;
//  - in the garage with each track's card picked, and with none picked after driving at Majoraadi;
//  - the other city's track picked in the garage: that city's times on that track (?tln=1);
//  - in Tallinn: its own board, the switch on TALLINN.
// Run with the dev server on 5198: node tools/board-track-test.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, got, want) => { const ok = got === want; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${got}${ok ? '' : ` (wanted ${want})`}`); if (!ok) bad++; };

const board = await (await fetch(`${LIVE}/api/board`)).json();
const CAR = Object.keys(board.rp?.toomemagi || {})[0];
const rpRes = await fetch(`${LIVE}/api/replay?track=toomemagi&car=${CAR}`);
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(q) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route('**/api/board**', (r) => r.fulfill({ json: board }));
  await ctx.route('**/api/top?**', (r) => r.fulfill({ json: {} }));
  await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log('FAIL page error', e.message); bad++; });
  await p.goto(`${base}/?off=100&audru=0&q=low&trees=old&lite=1&hidden=1&${q}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
  await p.waitForFunction(() => __game.mode === 'menu', null, { timeout: 60000 });
  return p;
}
// the tab on (or the one circuit's title, and the city's switch) right after the board opens
const shown = (p) => p.evaluate(() => {
  const b = document.querySelector('#board');
  const t = b.querySelector('.btab.on[data-tab]')?.dataset.tab || b.querySelector('.btab.on[data-otab]')?.dataset.otab || b.querySelector('h2')?.textContent;
  const c = b.querySelector('.btab.on[data-bcity]')?.dataset.bcity;
  return c ? `${c}:${t}` : t;
});
async function laps(p) {          // L while driving, as a player opens it
  await p.keyboard.press('KeyL');
  await p.waitForTimeout(150);
  const t = await shown(p);
  await p.keyboard.press('KeyL');
  await p.waitForTimeout(100);
  return t;
}
const put = (p, x, z, yaw = 0) => p.evaluate(([x, z, yaw]) => { __game.place({ x, z, yaw }); __game.car.vx = 0; }, [x, z, yaw]);

{
  const p = await open('drag=1');
  const home = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z }));
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  const S = await p.evaluate(() => { const d = __game.stage().data; return { s: d.pts[d.start], m: d.pts[Math.round((d.start + d.finish) / 2)], f: d.pts[d.finish], all: d.pts.slice(d.start, d.finish + 1) }; });
  const lap = await p.evaluate(() => { const t = __game.race().track; return t.P[Math.floor(t.N / 3)]; });
  console.log('free roam');
  check('the start driveway', await laps(p), 'toome');
  await p.evaluate(() => __game.goHome());
  check('Toomemägi lap start', await laps(p), 'toome');
  if (lap) { await put(p, lap[0] ?? lap.x, lap[1] ?? lap.z); check('Toomemägi lap, a third of the way round', await laps(p), 'toome'); }
  // (in town 550 m west of the lap, its nearest track; before any stage run, which the start circle starts by itself)
  await put(p, 104, 2856); check('in town, nearest the lap', await laps(p), 'toome');
  await p.evaluate(() => __game.stage().goStart());
  await p.waitForTimeout(800);
  check('Majoraadi stage start', await laps(p), 'raadi');
  for (const [n, pt] of [['middle', S.m], ['finish', S.f]]) { await put(p, pt[0], pt[1]); check(`Majoraadi stage ${n}`, await laps(p), 'raadi'); }
  // (its point furthest from the park's middle)
  const far = S.all.reduce((a, b) => (Math.hypot(b[0] - 2660, b[1] - 470) > Math.hypot(a[0] - 2660, a[1] - 470) ? b : a));
  await put(p, far[0], far[1]); check('Majoraadi stage, its furthest point', await laps(p), 'raadi');
  await p.evaluate(() => __game.goDrag());
  await p.waitForTimeout(1200);
  check('drag strip', await laps(p), 'drag');
  // out of town, nearest the stage (1.4 km east of it)
  await put(p, 2660 + 1700, 470 - 300); check('1.4 km east of Majoraadi', await laps(p), 'raadi');
  console.log('the track timed on last');
  await p.evaluate(() => __game.timedOn('raadi'));
  await put(p, 104, 2856); check('after a stage run, in town 550 m west of the lap', await laps(p), 'raadi');
  await p.evaluate(() => __game.timedOn('raadi'));
  await put(p, home.x, home.z); check('after a stage run, back on the lap at the driveway', await laps(p), 'toome');
  await p.evaluate(() => __game.timedOn('toome'));
  await put(p, 2660 + 1700, 470 - 300); check('after a lap, out east of Majoraadi', await laps(p), 'toome');
  await p.evaluate(() => __game.stage().goStart());
  await p.waitForTimeout(800);
  check('after a lap, at Majoraadi', await laps(p), 'raadi');

  console.log('watching');
  // one's own car waits at Majoraadi, a Toomemägi record is watched
  await p.evaluate(([c]) => __game.watchReplay('toomemagi', c), [CAR]);
  await p.waitForFunction(() => __game.watch().active && __game.watch().focus, null, { timeout: 60000 });
  await p.waitForTimeout(500);
  check('a Toomemägi replay watched from Majoraadi', await laps(p), 'toome');
  // the watched car on the stage (where the camera's car is: watch.focus), one's own in town
  const own = await p.evaluate(([x, z]) => { const g = __game; g.car.x = x; g.car.z = z; const f = g.watch().focus; f.x = 2660; f.z = 600; return g.boardTrack(); }, [home.x, home.z]);
  check('a car watched on the stage, one\'s own in town', own, 'raadi');
  await p.evaluate(() => __game.watch().stop());
  await p.waitForTimeout(300);

  console.log('garage');
  await p.evaluate(() => __game.stage().goStart());
  await p.waitForTimeout(800);
  await p.keyboard.press('KeyG');
  await p.waitForFunction(() => __game.mode === 'menu', null, { timeout: 10000 });
  const garageLaps = async () => { await p.click('#boardbtn'); await p.waitForTimeout(150); const t = await shown(p); await p.click('#board [data-board="close"]'); return t; };
  check('garage, none picked, the car at Majoraadi', await garageLaps(), 'raadi');
  for (const id of ['toome', 'drag', 'raadi']) {
    await p.click(`.tcard[data-track="${id}"]`);
    await p.waitForTimeout(150);
    check(`garage, ${id} picked`, await garageLaps(), id);
  }
  await p.close();
}

{
  console.log('cities (?tln=1)');
  const p = await open('tln=1&city=tartu');
  await p.click('.tcity [data-city="tallinn"]');
  await p.waitForTimeout(300);
  await p.click('.tcard[data-track="toome"]').catch(() => {});
  await p.waitForTimeout(200);
  await p.click('#boardbtn'); await p.waitForTimeout(200);
  const aw = await shown(p);
  check('Tartu garage, Tallinn\'s lap picked', /^tallinn:TALLINN/.test(aw) ? 'tallinn' : aw, 'tallinn');
  await p.close();
  const q = await open('tln=1&city=tallinn');
  await q.evaluate(() => __game.startDriving());
  await q.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  const t = await laps(q);
  check('driving in Tallinn', /^tallinn:/.test(t) && /PIRITA/.test(t) ? 'tallinn' : t, 'tallinn');
  await q.close();
}

await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
