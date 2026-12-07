// The Audru drift run in the page (src/race/drift.js; Martin, 7 Dec 2026): the DRIFT RUN button puts the car on the
// run-up, the course's ground is tarmac all the way, the clips' cones stand, and a car slid down the course (moved
// along it by hand, 30 degrees out, its rear by the outer edge in each zone) is counted as the rules say: the pill
// shows, the clips light, the run ends at the finish with its points, and a lap driven straight past the gantry
// shows nothing. With a server behind the page (npm run build; npx wrangler dev --port 8787; port=8787) the run goes
// to the board, counted there again from its replay, and its replay plays.
// Needs the dev server (npx vite --port 5198) and Playwright. Usage: node tools/drift-page-test.mjs [port=5198] [shots=dir]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const port = arg('port', '5198'), shots = arg('shots', '');
const COURSE = JSON.parse(fs.readFileSync(new URL('../src/race/audrudrift.json', import.meta.url)));
let fail = 0;
const ok = (c, msg) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}`); if (!c) fail++; };
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await b.newPage({ viewport: { width: 960, height: 540 } });
const errs = []; page.on('pageerror', (e) => errs.push(e.message));
await page.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.name', 'DriftTest'); });
await page.goto(`http://localhost:${port}/?audru=1&city=parnu&drive&nointro&q=low`, { timeout: 240000 });
await page.waitForFunction(() => window.__game?.drift && __game.car && __game.world?.ready(__game.car.x, __game.car.z) && __game.mode === 'drive', null, { timeout: 240000 });
ok(await page.evaluate(() => !!document.querySelector('[data-act="track-drift"]')), 'the DRIFT RUN button is beside AUDRU CIRCUIT');
await page.click('[data-act="track-drift"]');
await page.waitForFunction(() => __game.audru()?.info().done && __game.world.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
const put = await page.evaluate(() => ({ x: __game.car.x, z: __game.car.z }));
const e0 = COURSE.pts[COURSE.gantry - 55];
ok(Math.hypot(put.x - e0[0], put.z - e0[1]) < 3, `the button puts the car on the run-up, 110 m before the gantry (${put.x.toFixed(0)}, ${put.z.toFixed(0)})`);
const surf = await page.evaluate((C) => { const bad = []; for (let i = C.start; i <= C.finish + 10; i++) if (__game.world.surfaceAt(C.pts[i][0], C.pts[i][1]) !== 1) bad.push(i); return bad; }, COURSE);
ok(surf.length === 0, `the course's middle is tarmac from the gantry to past the finish${surf.length ? `: not at points ${surf.join(' ')}` : ''}`);
if (shots) { await page.waitForTimeout(2500); await page.screenshot({ path: `${shots}/run-up.png` }); }

// a drive down the course in real time: the car put at its place each frame
const slide = (opts) => page.evaluate(async ([C, o]) => {
  const P = C.pts, c = __game.car, seen = { pill: false, max: '', clips: 0 };
  const zone = (i) => C.clips.find(([a, b]) => i >= a - 2 && i <= b + 2);
  const t0 = performance.now();
  for (;;) {
    const s = (o.from * 2) + (performance.now() - t0) / 1000 * o.v, i = Math.floor(s / 2), f = s / 2 - i;
    if (i >= o.to) break;
    const p = P[i], q = P[i + 1], tx = q[0] - p[0], tz = q[1] - p[1], l = Math.hypot(tx, tz), z = o.clips && zone(i);
    const off = z ? z[2] * ((z[2] > 0 ? C.wl[i] : C.wr[i]) - 1.0) : 0;
    const yaw = Math.atan2(tx, -tz) + (o.ang || 0) * Math.PI / 180;
    // (the rear on the line asked for: the middle 1.6 m ahead of it along the car)
    c.x = p[0] + tx * f + (tz / l) * off + (z ? Math.sin(yaw) * 1.6 : 0); c.z = p[1] + tz * f - (tx / l) * off - (z ? Math.cos(yaw) * 1.6 : 0);
    c.yaw = yaw; c.vx = c.vy = c.yawRate = 0; c.y = __game.world.heightAt(c.x, c.z) + 0.35;
    const h = document.querySelector('#drifthud');
    if (h && !h.classList.contains('hidden')) { seen.pill = true; seen.max = h.textContent; }
    if (o.shotAt && i === o.shotAt && !seen.shot) { seen.shot = true; window.__shot = true; }
    await new Promise((r) => requestAnimationFrame(r));
  }
  await new Promise((r) => setTimeout(r, 400));
  const d = __game.drift;
  return { ...seen, ended: d.ended, last: d.last, hud: document.querySelector('#drifthud')?.textContent, hidden: document.querySelector('#drifthud')?.classList.contains('hidden') };
}, [COURSE, opts]);

await page.setViewportSize({ width: 480, height: 270 });      // (a small picture: the software renderer keeps its frames under a quarter second)
const past = await slide({ from: COURSE.gantry - 20, to: COURSE.gantry + 10, v: 30 });
await page.evaluate(() => __game.place({ x: __game.car.x + 300, z: __game.car.z, yaw: 0 }));
ok(!past.pill && !past.last, 'a car driven straight over the gantry\'s line sees no pill');
await page.evaluate(() => __game.goDrift());
await page.waitForTimeout(500);
const run = await slide({ from: COURSE.start - 8, to: COURSE.finish + 4, v: 18, ang: 30, clips: true });
ok(run.pill, `the pill shows during the run (${run.max})`);
ok(run.last && run.last.score > 2000 && run.last.clips === (1 << COURSE.clips.length) - 1, `the run ends at the finish (${run.ended}): ${run.last?.score} points, clips ${run.last?.clips?.toString(2)}, best x${run.last?.combo?.toFixed(2)}`);
ok(run.hidden === false && /DRIFT RUN/.test(run.hud) && /AGAIN/.test(run.hud), `its result stays up with AGAIN (${run.hud})`);
if (shots) { await page.setViewportSize({ width: 960, height: 540 }); await page.waitForTimeout(600); await page.screenshot({ path: `${shots}/result.png` }); await page.setViewportSize({ width: 480, height: 270 }); }
await page.evaluate(() => document.querySelector('#drifthud [data-again]').click());
await page.waitForTimeout(400);
const again = await page.evaluate(() => ({ x: __game.car.x, z: __game.car.z, hidden: document.querySelector('#drifthud').classList.contains('hidden'), box: document.querySelector('#driftbox')?.textContent, boxHidden: document.querySelector('#driftbox')?.classList.contains('hidden') }));
ok(Math.hypot(again.x - e0[0], again.z - e0[1]) < 3 && again.hidden, 'AGAIN puts the car back on the run-up and the pill goes');
ok(again.boxHidden === false, `the board shows by the course (${again.box})`);
if (port !== '5198') {
  // with the server: the made-up slide was refused there for the car (no car turns like that), counted to the same points
  const ref = await (await fetch(`http://localhost:${port}/api/replay?refused=1&city=parnu`)).json().catch(() => []);
  const mine = (Array.isArray(ref) ? ref : ref.list || []).find((r) => r.track === 'drift' && r.name === 'DriftTest');
  ok(mine && /car:/.test(mine.why) && Math.abs(mine.ms - run.last.score) <= 1, `the server counted the made-up slide to the same points and refused it for the car (${mine?.why})`);
  // a run driven on the keys with the game's own physics: slowly, the wheel towards the road ahead, and on the west
  // side's wide straight faster with a pull of the handbrake to put the tail out
  await page.evaluate(() => __game.goDrift());
  await page.waitForTimeout(600);
  const drove = await page.evaluate(async (C) => {
    const P = C.pts, c = __game.car, held = {};
    const key = (code, on) => { if (!!held[code] === on) return; held[code] = on; window.dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', { code, key: code, bubbles: true })); };
    let hint = C.start - 55;
    const t0 = performance.now();
    while (!__game.drift.last && performance.now() - t0 < 150000) {
      let bd = Infinity, bi = hint;
      for (let i = Math.max(0, hint - 5); i < Math.min(P.length, hint + 30); i++) { const d = (P[i][0] - c.x) ** 2 + (P[i][1] - c.z) ** 2; if (d < bd) { bd = d; bi = i; } }
      hint = bi;
      const sp = Math.hypot(c.vx, c.vy), q = P[Math.min(P.length - 1, bi + 5 + Math.round(sp * 0.3))];
      const err = Math.atan2(Math.sin(Math.atan2(q[0] - c.x, -(q[1] - c.z)) - c.yaw), Math.cos(Math.atan2(q[0] - c.x, -(q[1] - c.z)) - c.yaw));
      const fast = bi >= 172 && bi < 196, flick = bi >= 190 && bi < 196;
      key('ArrowLeft', flick || err < -0.05); key('ArrowRight', !flick && err > 0.05);
      key('Space', flick);
      key('ArrowUp', !flick && sp < (fast ? 17 : 9)); key('ArrowDown', !fast && sp > 12);
      await new Promise((r) => requestAnimationFrame(r));
    }
    for (const k of Object.keys(held)) key(k, false);
    return { last: __game.drift.last, ended: __game.drift.ended, i: hint };
  }, COURSE);
  ok(drove.last && drove.last.score > 0, `a run driven on the keys: ${drove.last?.score} points, ${drove.last?.clips?.toString(2).replace(/0/g, '').length} clips, best x${drove.last?.combo?.toFixed(2)}, ${Math.round(drove.last?.angle || 0)} deg (ended '${drove.ended}' at ${drove.i})`);
  await page.waitForFunction(() => __game.mp().drifts?.some((r) => r.name === 'DriftTest'), null, { timeout: 20000 }).catch(() => {});
  const box = await page.evaluate(() => ({ text: document.querySelector('#driftbox')?.textContent, top: __game.mp().drifts }));
  ok(box.top?.some((r) => r.name === 'DriftTest' && Math.abs(r.pts - drove.last?.score) <= 1), `it is on the server's board with the same points: ${JSON.stringify(box.top)}`);
  if (shots) { await page.setViewportSize({ width: 960, height: 540 }); await page.waitForTimeout(800); await page.screenshot({ path: `${shots}/board.png` }); }
  await page.click('#driftbox [data-t]', { timeout: 5000 }).catch(() => {});
  await page.waitForFunction(() => __game.watch()?.active, null, { timeout: 20000 }).catch(() => {});
  ok(await page.evaluate(() => !!__game.watch()?.active), 'a click on its points plays the replay');
}
ok(errs.length === 0, `no page errors${errs.length ? `: ${errs.slice(0, 3).join(' | ')}` : ''}`);
await b.close();
console.log(fail ? `${fail} FAILED` : 'all passed');
process.exit(fail ? 1 : 0);
