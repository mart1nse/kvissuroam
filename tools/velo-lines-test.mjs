// The Pirita velodrome's drives logged (src/race/laplines.js LINE_VELO; Martin 5 Dec 2026: "yes add logging to velodrome"):
// a Tallinn page with ?linelog=1 against a made-up server drives two laps and a part of a third through the velodrome's
// own lap clock (src/race/velolap.js), then is put elsewhere: both laps' drives go to /api/line as track 'velo', the
// third as a lap given up ('reset'), each of the drive's own length; with LINE_VELO false (8 Dec 2026) nothing is sent. The server side: node tools/laplines-test.mjs browser=0.
//   node tools/velo-lines-test.mjs [base=http://localhost:5198]
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const base = arg('base', 'http://localhost:5198');
const { unpack, unb64 } = await import(new URL('../src/race/replay.js', import.meta.url).href);
const { LINE_VELO } = await import(new URL('../src/race/laplines.js', import.meta.url).href);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 900, height: 500 } });
const lines = [];
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', async (r) => {
  const u = new URL(r.request().url()), p = u.pathname;
  if (p === '/api/ticket') return r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } });
  if (p === '/api/line') { lines.push({ ...r.request().postDataJSON(), city: u.searchParams.get('city') }); return r.fulfill({ json: { ok: true } }); }
  return r.fulfill({ json: {} });
});
const pg = await ctx.newPage();
const errs = []; pg.on('pageerror', (e) => errs.push(e.message));
await pg.goto(`${base}/?linelog=1&q=low&trees=old&tln=1&city=tallinn`, { timeout: 180000 });
await pg.waitForFunction(() => window.__game?.velo, null, { timeout: 240000 });
await pg.evaluate(() => { __game.setCar('impreza', true); __game.startDriving(); });
await pg.waitForFunction(() => __game.mode === 'drive', null, { timeout: 120000 });
await new Promise((r) => setTimeout(r, 3000));
const res = await pg.evaluate(async () => {
  const R = await import('/src/race/velorules.js');
  const v = __game.velo, up = v.update; v.update = () => {};
  const at = (t) => { const ri = R.se(t, R.IN), ro = R.se(t, R.OUT), d = ri + (ro - ri) * 0.35; return R.toXZ(d * Math.cos(t), d * Math.sin(t)); };
  // round the oval the way the cars go (t falling), from a quarter before the line, 2.6 laps, 1/60 s steps
  const [fu, fv] = [R.FIN_U, 40], t0 = Math.atan2(fv, fu) + Math.PI / 2;
  let time = 500, t = t0;
  const laps0 = v.laps.length;
  while (t > t0 - Math.PI * 2 * 2.6) {
    const [x, z] = at(t), [x1, z1] = at(t - 0.01), d = Math.hypot(x1 - x, z1 - z);
    time += 1 / 60; t -= 0.01 * (22 / 60) / d;        // (22 m/s)
    up.call(v, { x, z, y: 0, yaw: 0, pitch: 0, roll: 0, vx: 22, vy: 0, steer: 0, time, skidF: 0.2, skidR: 0.4 }, 'impreza', 'IMPREZA');
  }
  const running = v.running;
  v.update = up;
  v.teleported();
  return { laps: v.laps.slice(laps0).map((l) => l.ms), running };
});
console.log('laps', res.laps, 'third running when put elsewhere:', res.running);
await new Promise((r) => setTimeout(r, 5000));
for (const l of lines) l.tr = await unpack(unb64(l.z));
console.log(lines.map((l) => ({ track: l.track, ms: l.ms, part: l.part, n: l.tr.n, trMs: l.tr.ms, city: l.city })));
assert.equal(res.laps.length, 2, 'two laps timed');
assert.ok(res.running, 'a third lap on when put elsewhere');
// (the logging over since 8 Dec 2026, LINE_VELO false: the laps are timed as ever and nothing is sent)
if (!LINE_VELO) { assert.deepEqual(lines, [], 'nothing sent'); assert.deepEqual(errs, []); console.log('OK: the velodrome\'s logging is off, nothing sent'); await b.close(); process.exit(0); }
assert.deepEqual(lines.map((l) => [l.track, l.part || null, l.city]), [['velo', null, 'tallinn'], ['velo', null, 'tallinn'], ['velo', 'reset', 'tallinn']]);
for (const [i, ms] of res.laps.entries()) assert.ok(Math.abs(lines[i].ms - ms) < 2 && Math.abs(lines[i].tr.ms - ms) < 50, 'a lap\'s drive is its length');
assert.ok(lines[2].tr.ms >= 3000 && Math.abs(lines[2].tr.ms - lines[2].ms) < 2, 'the part: its own length');
assert.deepEqual(errs, []);
console.log('OK: the velodrome\'s drives are sent');
await b.close();
