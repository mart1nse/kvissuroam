// From one Audru lap to the other (Pärnu; Martin 9 Dec 2026: "if i am on a hot lap in audru circuit and before the end decide to
// drive over to the rallycross track, then cancel my circuit lap and start my cross lap when going over the start line of the
// cross track"). Drives made-up paths through both lap timers (race.js, rxlap.js) as tools/audru-cuts-test.mjs does: the
// game's own calls are stopped and each step is given to the two timers in the frame loop's order (the circuit's first).
//   1. a circuit hotlap from its line, along the circuit to the shared stretch, off it down the rallycross's diagonal and over
//      the rallycross's line: the circuit's lap ends without a toast, the rallycross's starts there and says why in its panel,
//      the server is told the new lap's start, and no circuit lap is kept
//   2. the same drive turned off before the rallycross's line: the circuit's lap is still on (nothing given up early)
//   3. the other way round: a rallycross lap on, off its course along the circuit and over the circuit's line: the
//      rallycross's lap has ended by itself before (the circuit's line lies outside the rallycross's box), the circuit's starts
//   4. a plain rallycross lap from its line round to its line again, no circuit lap anywhere: timed as ever
// Needs the dev server (npx vite --port 5198) and Playwright. Usage: node tools/audru-rx-switch-test.mjs [port=5198]
import { createRequire } from 'module';
import fs from 'fs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const port = (process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const C = JSON.parse(fs.readFileSync(new URL('../src/race/audru.json', import.meta.url))).pts;
const RX = JSON.parse(fs.readFileSync(new URL('../src/race/audrurx.json', import.meta.url)));
const R = RX.pts, FIN = RX.finish;

// points along a line of points, a to b (wrapping), in steps of about 1.5 m
function along(P, a, b) {
  const out = [], N = P.length;
  for (let i = a; i !== b; i = (i + 1) % N) {
    const p = P[i], q = P[(i + 1) % N], n = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 1.5));
    for (let k = 0; k < n; k++) out.push([p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n]);
  }
  return out;
}
const CN = C.length, RN = R.length;
// (the circuit lap from 15 points before its line to point 1316, where the rallycross's diagonal is about to leave it, rx 1000)
const circuitToShared = along(C, CN - 15, 1316);
const rxDiagonal = (to) => along(R, 1000, to);
const paths = {
  over: [...circuitToShared, ...rxDiagonal(FIN + 20)],
  short: [...circuitToShared, ...rxDiagonal(FIN - 15)],
  // (a rallycross lap from before its line to the shared stretch, off it along the circuit to past the circuit's line)
  back: [...along(R, FIN - 20, 1000), ...along(C, 1316, 20)],
  rxLap: [...along(R, FIN - 20, FIN - 21), ...along(R, FIN - 21, FIN + 20)],
};

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fail = 0;
const ok = (c, msg, d = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}${d ? `  (${d})` : ''}`); if (!c) fail++; };
const ctx = await b.newContext({ viewport: { width: 960, height: 540 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const marks = [];
await ctx.route('**/api/**', async (r) => {
  const q = new URL(r.request().url()).pathname;
  if (q === '/api/ticket') return r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } });
  if (q === '/api/mark') { marks.push(r.request().postDataJSON()); return r.fulfill({ json: { ok: true } }); }
  return r.fulfill({ json: {} });
});
const page = await ctx.newPage();
const errs = []; page.on('pageerror', (e) => errs.push(e.message));
await page.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); });
await page.goto(`http://127.0.0.1:${port}/?drive&nointro&audru=1&city=parnu&q=low`, { timeout: 240000 });
await page.waitForFunction(() => window.__game?.race?.() && __game.rx && __game.car && __game.mode === 'drive', null, { timeout: 240000 });
await page.waitForTimeout(2000);
// (the frame loop's own calls stopped: only the drives below move the timers)
await page.evaluate(() => {
  const r = __game.race(), x = __game.rx;
  window.__up = { race: r.update, rx: x.update };
  r.update = () => {}; x.update = () => {};
  const mp = __game.mp(), lm = mp.lapMark;
  window.__marks = [];
  mp.lapMark = (e, ...a) => { window.__marks.push(e); return lm.call(mp, e, ...a); };
});

async function drive(path, { dt = 0.06, startRx = false } = {}) {
  return page.evaluate(({ path, dt, startRx }) => {
    const r = __game.race(), x = __game.rx;
    r.cancel('', false, 'reset', true); x.teleported();
    window.__marks.length = 0;
    const n0 = r.laps.length, nx0 = x.laps.length;
    let time = (window.__t ||= 1000), circAt = -1, rxAt = -1, wasRx = false, wasRxPrev = false, rxAtCirc = null;
    const toastEl = document.querySelector('#toast');
    const seen = new Set();
    const obs = new MutationObserver(() => { const t = toastEl?.textContent?.trim(); if (t) seen.add(t); });
    if (toastEl) obs.observe(toastEl, { childList: true, characterData: true, subtree: true });
    path.forEach(([px, pz], k) => {
      time += dt;
      const car = { x: px, z: pz, y: 0, time, vx: 1.5 / dt, yaw: 0 };
      __up.race.call(r, car, 'm3', 'M3', 'kb');
      __up.rx.call(x, car, 'm3', 'M3', 'kb');
      if (r.running && circAt < 0) { circAt = k; rxAtCirc = wasRxPrev; }
      wasRxPrev = x.running;
      if (x.running && rxAt < 0) rxAt = k;
      if (x.running) wasRx = true;
      const m = document.querySelector('#rxlap .msg')?.textContent; if (m) seen.add(`rx: ${m}`);
    });
    window.__t = time + 100;
    obs.disconnect();
    return {
      race: r.running, rx: x.running, circAt, rxAt, wasRx, rxAtCirc,
      laps: r.laps.length - n0, rxLaps: x.laps.length - nx0,
      rxMsg: document.querySelector('#rxlap .msg')?.textContent || '',
      rxPanel: !document.querySelector('#rxlap').classList.contains('hidden'),
      lapMsg: document.querySelector('#lapmsg')?.textContent || '',
      marks: window.__marks.slice(), seen: [...seen],
    };
  }, { path, dt, startRx });
}

// 1. circuit lap, over to the rallycross, over its line
{
  const r = await drive(paths.over);
  ok(r.circAt >= 0 && r.circAt < 30, 'a circuit hotlap started at its line', `step ${r.circAt}`);
  ok(!r.race && r.rx, 'over the rallycross\'s line: circuit lap given up, rallycross lap on', `circuit ${r.race}, rx ${r.rx}`);
  ok(r.laps === 0, 'no circuit lap kept');
  ok(/CIRCUIT LAP CANCELLED/.test(r.rxMsg) && r.rxPanel, 'the rallycross panel shows it and says why', r.rxMsg);
  ok(!r.seen.some((t) => /^CIRCUIT LAP CANCELLED/.test(t)), 'no toast over the road', r.seen.join(' | '));
  ok(r.marks.join('') === 'ss', 'the server told both laps\' starts, the rallycross\'s last', r.marks.join(','));
  const st = await page.evaluate(() => ({ onrx: document.body.classList.contains('onrx') }));
  console.log('     ', JSON.stringify({ rxAt: r.rxAt, seen: r.seen.slice(0, 6), ...st }));
}
// 2. turned off before the rallycross's line: the circuit's lap is not given up for it
{
  const r = await drive(paths.short);
  ok(r.race && !r.rx, 'short of the rallycross\'s line: the circuit lap still on', `circuit ${r.race}, rx ${r.rx} · ${r.lapMsg}`);
}
// 3. a rallycross lap on, over to the circuit and over its line (a quicker drive: the rallycross's own off-track clock,
// 12 s beside its course, would else end it first)
{
  const r = await drive(paths.back, { dt: 0.03 });
  ok(r.rxAt >= 0 && r.rxAt < 30, 'a rallycross lap started at its line', `step ${r.rxAt}`);
  ok(r.rxAtCirc === false, 'the rallycross lap over before the circuit\'s line (no two laps at once)', String(r.rxAtCirc));
  ok(r.race && !r.rx, 'over the circuit\'s line: the rallycross lap ended, the circuit\'s on', `circuit ${r.race}, rx ${r.rx} · ${r.seen.join(' | ')}`);
  ok(r.marks[r.marks.length - 1] === 's', 'the server told the circuit lap\'s start', r.marks.join(','));
}
// 4. a plain rallycross lap
{
  const r = await drive(paths.rxLap, { dt: 0.05 });
  ok(r.rxLaps === 1 && r.rx, 'a rallycross lap from its line round to it: timed, the next on', `${r.rxLaps} laps · ${r.seen.join(' | ')}`);
}

await page.evaluate(() => { const r = __game.race(), x = __game.rx; r.update = __up.race; x.update = __up.rx; r.cancel('', false, 'reset', true); x.teleported(); });
ok(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fail ? `${fail} FAILED` : 'all ok');
process.exit(fail ? 1 : 0);
