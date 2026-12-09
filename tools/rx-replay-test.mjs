// The Audru rallycross's lap replays (▶ on LAP TIMES, Martin 9 Dec 2026: "replays - go ahead and test"): a bot's
// record lap in the real game sends its drive, Pärnu's room (a Lobby over node:sqlite) checks and keeps it under
// track 'rx', the board marks the record's time as one with a replay, and pressing it plays the lap round the course.
//   vite dev server on :5198 (PORT=...), then node tools/rx-replay-test.mjs [shots dir]
import { register, createRequire } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { chromium } = createRequire(import.meta.url)('playwright');
const port = process.env.PORT || 5198, out = process.argv[2] || '';
if (out) mkdirSync(out, { recursive: true });
const root = new URL('..', import.meta.url).href.replace(/\/$/, '');
const { Lobby } = await import(root + '/worker/index.js');
const { rxCheck } = await import(root + '/worker/rxcheck.js');
const R = await import(root + '/src/race/rxrules.js');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };

// a room per city, as the Worker's LOBBY namespace names them
globalThis.WebSocketRequestResponsePair = class {};
const idOf = (n) => ({ n, equals: (o) => o?.n === n });
const room = (city) => {
  const db = new DatabaseSync(':memory:');
  const cursor = (rows) => ({ toArray: () => rows, one: () => rows[0] });
  const sql = { exec: (q, ...a) => { const st = db.prepare(q); return cursor(/^\s*(SELECT|PRAGMA)/i.test(q) ? st.all(...a).map((r) => ({ ...r })) : (st.run(...a), [])); } };
  const ctx = { id: idOf(city === 'tartu' ? 'lobby' : city), storage: { sql, setAlarm: () => Promise.resolve() }, setWebSocketAutoResponse() {}, getWebSockets: () => [], getWebSocketAutoResponseTimestamp: () => new Date(), waitUntil() {} };
  const env = { LOBBY: { idFromName: idOf, get: () => null }, STATS: { idFromName: () => 1, get: () => ({ addLoad: () => Promise.resolve(true), addRace: () => Promise.resolve() }) } };
  const L = new Lobby(ctx, env);
  return { L, sql, db };
};
const prn = room('parnu');
check(prn.L.city === 'parnu', 'Pärnu\'s room knows its city', prn.L.city);
const now = new Date().toISOString(), day = now.slice(0, 10);
const put = (r, l) => r.sql.exec('INSERT INTO laps (id, track, name, car, ms, at, day, splits, cp, inp, ty, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
  ...[l.id, l.track, l.name, l.car, l.ms, l.at || now, l.day || day, l.splits, l.cp, l.inp || 'kb', l.ty, l.pen, l.hold].map((v) => v ?? null));
// (the server's lap clock is left out: the bot drives 200 s of laps in a few seconds, and the clock is the same for
// every track, tools/lap-clock tests hold it; what is tried here is the rallycross's own way through the replay)
prn.L.lapClock = () => '';
const ask = async (r, path) => { const res = await r.L.fetch(new Request(`https://www.linnaring.com${path}`, { headers: { 'cf-connecting-ip': '10.1.2.3' } })); return res.json(); };
// the page: a bot round the course's middle, as tools/rx-lap-test.mjs drives it
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [], replayAsks = [];
const serve = async (ctx) => {
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), q = u.pathname;
    // (the lap ticket and the laps: Pärnu's room itself, as the Worker hands them on)
    if (q === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
    // (a ticket from ten minutes back, signed by the room: the bot drives 200 s of laps in a few seconds of the clock,
    // which a fresh ticket would hold too young for them)
    if (q === '/api/ticket' && u.searchParams.get('city') === 'parnu') { const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`; return r.fulfill({ json: { key: `${body}.${await prn.L.sign(body)}` } }); }
    if ((q === '/api/board' || q === '/api/top' || q === '/api/ticket' || q === '/api/lap' || q === '/api/replay') && (u.searchParams.get('city') === 'parnu' || q === '/api/replay')) {
      if (q === '/api/replay') replayAsks.push(`${r.request().method()} ${u.search}`);
      const post = r.request().method() === 'POST';
      const res = await prn.L.fetch(new Request(`https://www.linnaring.com${q}${u.search}`, { method: post ? 'POST' : 'GET', body: post ? r.request().postData() : undefined, headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.5' } }));
      // (a replay is packed bytes: passed on as they are, with the room's headers)
      if (q === '/api/replay') return r.fulfill({ status: res.status, headers: Object.fromEntries(res.headers), body: Buffer.from(await res.arrayBuffer()) });
      const body = await res.text();
      if (process.env.DEBUG && q === '/api/lap') console.log('     /api/lap', res.status, body.slice(0, 300));
      return r.fulfill({ status: res.status, contentType: 'application/json', body });
    }
    if (q === '/api/name') return r.fulfill({ json: { name: 'Martin' } });
    return r.fulfill({ json: {} });
  });
};
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
await ctx.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('kvissuroam.name', 'Martin'); sessionStorage.setItem('seeded', '1'); } });
await serve(ctx);
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', (e) => { errs.push(e.message); console.log('PAGEERR', e.message); });
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&audru=1&city=parnu&linelog=0`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
await p.evaluate(async () => { if (__game.car.spec.id !== 'focus') await __game.setCar?.('focus'); }).catch(() => {});
await p.waitForTimeout(3000);
await p.click('[data-act="track-rx"]');
await p.waitForFunction(() => __game.rxPlace()?.info().done, null, { timeout: 120000 }).catch(() => {});
const lap = await p.evaluate(async ({ secs }) => {
  const R = await import('/src/race/rxrules.js');
  const g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = R.P, N = R.N;
  const curv = (i) => { const a = P[(i - 6 + N) % N], b = P[i % N], c = P[(i + 6) % N]; const h1 = Math.atan2(b[1] - a[1], b[0] - a[0]), h2 = Math.atan2(c[1] - b[1], c[0] - b[0]); let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / 12; };
  const start = N - 60;
  g.place({ x: P[start][0], z: P[start][1], yaw: Math.atan2(P[start + 3][0] - P[start][0], -(P[start + 3][1] - P[start][1])) });
  const laps0 = rx.laps.length, traces = [];
  let i = start, seen = null;
  // (gravel tyres since 8 Dec 2026: slower bends, softer steering, as rx-lap-test's bot)
  const bend = car.tyres === 'gravel' ? 1.8 : 2.2, gain = car.tyres === 'gravel' ? 1.6 : 2.4;
  for (let k = 0; k < secs / dt; k++) {
    i = R.where(car.x, car.z, i).i;
    let sp = 24; for (let j = 0; j < 60; j += 2) sp = Math.min(sp, Math.sqrt(bend / Math.max(curv(i + j), 1e-3) + 2 * 3 * j));
    sp = Math.max(5, sp);
    const t = P[(i + 5 + Math.round(Math.abs(car.vx) * 0.3)) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.9 : 0, steer: Math.max(-1, Math.min(1, d * gain)) });
    rx.update(car, car.spec.id, car.spec.short, 'kb');
    const tr = rx._lastTrace;
    if (tr && tr !== seen) {
      seen = tr;
      const F = 21, xs = [], zs = [], ys = [];
      for (let q = 0; q < tr.n; q++) { xs.push(tr.data[q * F] / 100); zs.push(tr.data[q * F + 1] / 100); ys.push(tr.data[q * F + 2] / 100); }
      traces.push({ xs, zs, ys, ms: tr.ms, lap: rx.laps[rx.laps.length - 1] });
    }
  }
  // the car check on the first lap's drive, as the server runs it (src/race/plausible.js)
  const Pl = await import('/src/race/plausible.js');
  const it = Pl.carLimitsSteps(car.spec); let r; do r = it.next(); while (!r.done);
  const t0 = traces[0], j = t0 ? Pl.judgeDrive(t0.xs, t0.zs, t0.ys, r.value, { noGas: true }) : null;
  return { laps: rx.laps.slice(laps0), traces, car: j ? j.why || 'ok' : 'no drive' };
}, { secs: 200 });
check(lap.laps.length >= 1 && lap.traces.length >= 1, 'bot laps timed, a drive kept for each', lap.laps.map((l) => (l.ms / 1000).toFixed(2)).join(', '));
// (the drive goes once the lap is answered and the board shows it as the car's record)
for (let t = 0; t < 120 && !prn.db.prepare("SELECT COUNT(*) n FROM replays WHERE track = 'rx'").get().n; t++) await p.waitForTimeout(250);
const kept = prn.db.prepare("SELECT track, car, ms FROM replays").all();
const refused = prn.db.prepare("SELECT * FROM replay_refused").all();
check(kept.some((r) => r.track === 'rx' && r.car === 'focus'), 'the record lap\'s drive kept by Pärnu\'s room as an rx replay', `${JSON.stringify(kept)} refused ${JSON.stringify(refused).slice(0, 300)} asks ${replayAsks.join(' | ')}`);
const best = prn.db.prepare("SELECT MIN(ms) ms FROM laps WHERE track = 'rx' AND car = 'focus'").get().ms;
check(kept.some((r) => r.track === 'rx' && r.ms === best), 'the replay is the board\'s best lap in the car', `${kept.map((r) => r.ms)} vs ${best}`);
prn.L.cache = null;
const bd = await ask(prn, '/api/board?city=parnu');
check(bd.rp?.rx?.focus === best, 'the board says the rx record has a replay (rp.rx)', JSON.stringify(bd.rp));
{
  const res = await prn.L.fetch(new Request('https://www.linnaring.com/api/replay?city=parnu&track=rx&car=focus', { headers: { 'cf-connecting-ip': '10.1.2.3' } }));
  const n = (await res.arrayBuffer()).byteLength;
  check(res.status === 200 && n > 1000, 'GET /api/replay?track=rx answers it (packed)', `${res.status}, ${n} bytes`);
}

// the board: the rallycross record's time marked as one to watch, and pressing it plays the lap
await p.evaluate(() => __game.board().show());
await p.waitForSelector('#board [data-tab="rx"]', { timeout: 20000 }).catch(() => {});
if (!(await p.$('#board [data-tab="rx"].on'))) await p.click('#board [data-tab="rx"]');
await p.waitForSelector('#board .rp', { timeout: 15000 }).catch(() => {});
const rpEls = await p.$$eval('#board .rp', (e) => e.map((x) => x.innerText.trim()));
check(rpEls.length >= 1, 'RALLYCROSS tab: the record time marked as a replay', rpEls.join(' | '));
if (out) await p.screenshot({ path: `${out}/1-rx-board-replay.png` });
// (headless Chromium draws ~2 frames a second and a replay's clock follows frames: the drawing left out while it plays)
await p.evaluate(() => { __game.renderer.render = () => {}; });
const t0 = Date.now();
const how = await p.$$eval('#board .rp', (e) => e.map((x) => `${x.dataset.rp} vis ${!!x.offsetParent} ${Math.round(x.getBoundingClientRect().top)}`));
console.log('     rp elements:', how.join(' | '));
if (rpEls.length) await p.click('#board .rp:visible').catch((e) => console.log('     click:', e.message.slice(0, 200)));
await p.waitForTimeout(3000);
console.log('     replay asks:', replayAsks.join(' | '), 'watch', await p.evaluate(() => !!__game.watch?.()?.active));
await p.waitForFunction(() => __game.watch?.()?.active, null, { timeout: 30000 }).catch(() => {});
await p.waitForTimeout(4000);
const seen = await p.evaluate(async () => {
  const R = await import('/src/race/rxrules.js');
  const w = __game.watch?.(), cam = __game.camera.position, out = [];
  for (let k = 0; k < 4; k++) {
    const at = { x: cam.x, z: cam.z };
    const wh = R.where(at.x, at.z);
    out.push({ i: wh.i, out: +wh.out.toFixed(1) });
    await new Promise((res) => setTimeout(res, 4000));
  }
  return { active: !!w?.active, bar: document.querySelector('#watch, .watchbar')?.innerText?.replace(/\s+/g, ' ') || '', out };
});
const moved = seen.out.length > 1 && seen.out[seen.out.length - 1].i !== seen.out[0].i;
check(seen.active, 'pressing it starts watching the replay', `${Date.now() - t0} ms, ${seen.bar}`);
check(moved && seen.out.every((s) => Math.abs(s.out) < 30), 'the replay goes round the rallycross course', JSON.stringify(seen.out));
if (out) await p.screenshot({ path: `${out}/2-rx-replay-playing.png` });
check(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
