// The Audru rallycross on Pärnu's LAP TIMES (Martin 8 Dec 2026: "add rallycross to the lap times board under pärnu"):
// a bot's laps in the real game go to the server as track 'rx' with their split times under '398,797', the drive of
// the lap passes the server's own checks (worker/rxcheck.js: from the line, round the course, its corner cuts' seconds;
// the car check of src/race/plausible.js; the lap's gates), a drive cut through a bend without its seconds or given up
// halfway does not, Pärnu's room (a Lobby over node:sqlite) keeps an 'rx' part on its board that Tartu's and Tallinn's
// rooms refuse, the board shows a RALLYCROSS tab beside AUDRU CIRCUIT in Pärnu and from Tartu's garage, and the garage
// has a RALLYCROSS card whose DRIVE puts the car on its spawn on the gravel.
//   vite dev server on :5198 (PORT=...), then node tools/rx-board-test.mjs [shots dir]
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
put(prn, { id: 1, track: 'toomemagi', name: 'Kompott', car: 'f40', ms: 66000 });
put(prn, { id: 2, track: 'rx', name: 'Kompott', car: 'impreza', ms: 71230, splits: '[9100,38500]', cp: '398,797' });
put(prn, { id: 3, track: 'rx', name: 'Lumi', car: 'focus', ms: 69870, pen: 2, splits: '[8900,37900]', cp: '398,797', ty: 'gravel+road' });
put(prn, { id: 4, track: 'rx', name: 'Lumi', car: 'impreza', ms: 74000 });
prn.L.cache = null;
const ask = async (r, path) => { const res = await r.L.fetch(new Request(`https://www.linnaring.com${path}`, { headers: { 'cf-connecting-ip': '10.1.2.3' } })); return res.json(); };
{
  const bd = await ask(prn, '/api/board?city=parnu');
  check(bd.rx && bd.rx.laps === 3 && bd.rx.allTime?.length === 2, 'Pärnu\'s board: an rx part with its laps, a best per car', JSON.stringify({ laps: bd.rx?.laps, cars: bd.rx?.allTime?.map((l) => `${l.car} ${l.ms}`) }));
  check(bd.laps === 1, 'the circuit\'s laps apart from it', `${bd.laps}`);
  const top = await ask(prn, '/api/top?city=parnu&me=Lumi&toomemagi=&rx=focus.69870');
  check(!!top.rx, '/api/top answers the rx part too', Object.keys(top).join(' '));
}
// the page: a bot round the course's middle, as tools/rx-lap-test.mjs drives it
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const posted = [];
const serve = async (ctx) => {
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', async (r) => {
    const u = new URL(r.request().url()), q = u.pathname;
    // (the lap ticket and the laps: Pärnu's room itself, as the Worker hands them on)
    if (q === '/api/lap') posted.push(...(r.request().postDataJSON()?.laps || []));
    // (a ticket from ten minutes back, signed by the room: the bot drives 200 s of laps in a few seconds of the clock,
    // which a fresh ticket would hold too young for them)
    if (q === '/api/ticket' && u.searchParams.get('city') === 'parnu') { const body = `${(Date.now() - 600000).toString(36)}.0123456789abcdef`; return r.fulfill({ json: { key: `${body}.${await prn.L.sign(body)}` } }); }
    if ((q === '/api/board' || q === '/api/top' || q === '/api/ticket' || q === '/api/lap') && u.searchParams.get('city') === 'parnu') {
      const post = r.request().method() === 'POST';
      const res = await prn.L.fetch(new Request(`https://www.linnaring.com${q}${u.search}`, { method: post ? 'POST' : 'GET', body: post ? r.request().postData() : undefined, headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.5' } }));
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
check(lap.laps.length >= 2 && lap.traces.length >= 2, 'bot laps timed, a drive kept for each', lap.laps.map((l) => (l.ms / 1000).toFixed(2)).join(', '));
await p.waitForTimeout(3000);
const rxPosted = posted.filter((l) => l.track === 'rx');
check(rxPosted.length >= 1, 'laps sent to the server as track rx', rxPosted.map((l) => `${l.car} ${l.ms} cp ${l.cp} splits ${l.splits}`).join(' | '));
check(rxPosted.every((l) => l.cp === R.CPS.join(',') && l.splits?.length === R.CPS.length && /^[0-9,]{1,80}$/.test(l.cp)), 'their split times under the server\'s way of naming checkpoints', rxPosted[0]?.cp);
check(rxPosted.every((l) => l.k), 'each with its ticket');
// (each with its tyres, Martin 10 Dec 2026: the kind on longest, both where the other was on over 5 s)
check(rxPosted.every((l) => /^(road|gravel)(\+(road|gravel))?$/.test(l.ty || '')), 'each with the tyres it was driven on', rxPosted.map((l) => l.ty).join(' '));
{
  // (the last lap's post can still be on its way: wait up to 10 s for the room to have them all)
  const keptNow = () => prn.db.prepare("SELECT name, car, ms, splits, cp, ty FROM laps WHERE track = 'rx' AND id > 4").all();
  for (let t = 0; t < 40 && keptNow().length < rxPosted.length; t++) await new Promise((r) => setTimeout(r, 250));
  const kept = keptNow();
  check(kept.length === rxPosted.length && kept.every((l) => l.cp === R.CPS.join(',') && JSON.parse(l.splits).length === 2), 'Pärnu\'s room keeps them, split times and all', kept.map((l) => `${l.name} ${l.car} ${l.ms} ${l.splits} ${l.cp}`).join(' | '));
  check(kept.length && kept.every((l) => l.ty && l.ty === rxPosted.find((q) => q.ms === l.ms)?.ty), 'and the tyres each was driven on', kept.map((l) => `${l.ms} ${l.ty}`).join(' | '));
  // (the same laps to Tallinn's room: answered, none kept as saved there; only Pärnu has the course)
  const tln = room('tallinn');
  const res = await tln.L.fetch(new Request('https://www.linnaring.com/api/lap?city=tallinn', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.1.2.4' }, body: JSON.stringify({ laps: rxPosted }) }));
  const j = await res.json().catch(() => ({}));
  const n = tln.db.prepare("SELECT COUNT(*) n FROM laps WHERE track = 'rx'").get().n;
  check(tln.L.city === 'tallinn' && n === 0 && !(j.ok || []).length, 'Tallinn\'s room takes no rx lap', `status ${res.status}, ok ${JSON.stringify(j.ok)}, ${n} kept`);
}
check(lap.car === 'ok', 'the car check passes the first lap\'s drive', lap.car);

// the server's checks on each lap's drive (its time without penalty seconds as the server gets it)
for (const [k, t] of lap.traces.entries()) {
  const v = rxCheck(t.xs, t.zs, t.lap?.pen || 0);
  check(v === '', `lap ${k + 1}: rxCheck passes it`, v || `${t.xs.length} places, ${(t.ms / 1000).toFixed(2)} s`);
  check(Math.abs(t.ms - (t.lap.ms - (t.lap.pen || 0) * 1000)) <= 2, `lap ${k + 1}: the drive's time is the lap's without its seconds`, `${t.ms} vs ${t.lap.ms}`);
  check(Math.abs(t.xs.length - (Math.ceil(t.ms / 100) + 1)) <= 1, `lap ${k + 1}: ten places a second`, `${t.xs.length}`);
  // the gates as worker/index.js GATES has them: within 16 m of the line first, past 25 m of each checkpoint, the line at the end
  const near = (q, i, r) => Math.hypot(t.xs[q] - R.P[i][0], t.zs[q] - R.P[i][1]) < r;
  const passCp = R.CPS.every((ci) => t.xs.some((_, q) => near(q, ci, 25)));
  check(near(0, R.FINISH_I, 16) && passCp && near(t.xs.length - 1, R.FINISH_I, 16), `lap ${k + 1}: through the server's gates`);
}
// cheats: a drive cut through every bend's inside without the seconds; one given up halfway; one from elsewhere
{
  const t = lap.traces[0], n = t.xs.length;
  const cx = t.xs.slice(), cz = t.zs.slice();
  // (one bend's inside, 2.2 m past the free margin for its apex's places: a light cut, +2 s, the lap carrying none)
  let moved = 0, bend = -1;
  for (let q = 0; q < n; q++) {
    const w = R.where(cx[q], cz[q]), s = R.BEND[w.i];
    if (!s) continue;
    if (bend < 0) bend = R.BEND_K[w.i];
    if (R.BEND_K[w.i] !== bend || moved >= 8) continue;
    const a = R.P[w.i], b = R.P[(w.i + 1) % R.N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    // (toward the bend's inside)
    let nx = -(b[1] - a[1]) / l * s, nz = (b[0] - a[0]) / l * s;
    if (Math.sign(R.where(a[0] + nx, a[1] + nz, w.i).off) !== s) { nx = -nx; nz = -nz; }
    const side = (w.off >= 0 ? 1 : -1) === s ? 1 : -1;
    // (to 2.1 m past the margin, the server's 0.4 m ease in it: a few steps, the border is not straight)
    const want = R.SHIFT[w.i] + R.CUT_FREE + 0.6 + 0.4;
    let d = want - side * w.out;
    for (let it = 0; it < 4; it++) {
      const w2 = R.where(cx[q] + nx * d, cz[q] + nz * d, w.i), o2 = (w2.off >= 0 ? 1 : -1) === s ? w2.out : -99;
      d += want - o2 > 5 ? 3 : want - o2;
    }
    cx[q] += nx * d; cz[q] += nz * d; moved++;
  }
  const v = rxCheck(cx, cz, 0);
  check(/^penalties/.test(v), 'a drive through a bend\'s inside without its seconds: refused for its penalties', `${moved} places in bend ${bend} moved: ${v}`);
  check(rxCheck(cx, cz, 2) === '', '... and passed with them in its time');
  const h = rxCheck(t.xs.slice(0, n >> 1), t.zs.slice(0, n >> 1), 0);
  check(h !== '', 'half a lap: refused', h);
  const s = rxCheck(t.xs.slice(40), t.zs.slice(40), 0);
  check(s !== '', 'a drive that starts 4 s after the line: refused', s);
}

// the board in Pärnu: AUDRU CIRCUIT and RALLYCROSS tabs, the rallycross's table with the server's laps
{
  await p.evaluate(() => __game.board().show());
  await p.waitForSelector('#board [data-tab="rx"]', { timeout: 20000 }).catch(() => {});
  const tabs = await p.$$eval('#board .btabs [data-tab]', (e) => e.map((x) => `${x.dataset.tab}:${x.textContent.trim()}${x.classList.contains('on') ? '*' : ''}`));
  check(tabs.length === 2 && tabs.some((t) => t.startsWith('rx:RALLYCROSS')), 'Pärnu\'s LAP TIMES: two tabs, RALLYCROSS beside the circuit', tabs.join(' '));
  if (!tabs.some((t) => t.startsWith('rx') && t.endsWith('*'))) await p.click('#board [data-tab="rx"]');
  await p.waitForFunction(() => /Lumi/.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  const txt = await p.$eval('#board', (e) => e.innerText.replace(/\s+/g, ' '));
  check(/RALLYCROSS · LAP TIMES/.test(txt), 'the tab shows RALLYCROSS · LAP TIMES', txt.slice(0, 120));
  check(/LAP RECORD/.test(txt) && /1:09\.87/.test(txt) && /Lumi/.test(txt), 'the record from the server\'s rx part', (txt.match(/LAP RECORD.{0,60}/) || [''])[0]);
  check(/\+2 S/.test(txt) || /corner cuts/.test(txt), 'the penalty and corner-cut line shown');
  const marks = await p.$eval('#board .lr', (e) => [...e.querySelectorAll('.tymark')].map((m) => m.classList[1]).join('+'));
  check(marks === 'gravel+road', 'the record says both tyres, the kind on longest first', marks);
  const noTy = await p.$$eval('#board .tymark', (e) => e.length);
  check(noTy >= 2, 'tyre marks in the table', `${noTy}`);
  if (out) await p.screenshot({ path: `${out}/1-parnu-rallycross-tab.png` });
  await p.click('#board [data-tab="toome"]');
  await p.waitForTimeout(500);
  const t2 = await p.$eval('#board', (e) => e.innerText.replace(/\s+/g, ' '));
  check(/AUDRU/.test(t2) && !/RALLYCROSS · LAP TIMES/.test(t2), 'back on the circuit\'s tab', t2.slice(0, 100));
  if (out) await p.screenshot({ path: `${out}/2-parnu-circuit-tab.png` });
}
check(!errs.length, 'no page errors', errs.slice(0, 3).join(' | '));
await ctx.close();

// the garage in Pärnu (Martin 8 Dec 2026: "add rallycross to the pärnu garage section as an additional card"): a
// RALLYCROSS card beside AUDRU CIRCUIT with the board's record, and DRIVE with it picked onto its spawn on the gravel
{
  const c3 = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await serve(c3);
  const g = await c3.newPage();
  const e3 = [];
  g.on('pageerror', (e) => e3.push(e.message));
  await g.goto(`http://127.0.0.1:${port}/?fixedintro&shot=0.3&audru=1&city=parnu`, { timeout: 240000 });
  await g.waitForFunction(() => window.__game?.board?.() && document.querySelector('#trackpick [data-track]'), null, { timeout: 240000 });
  const cards = await g.$$eval('#trackpick [data-track]', (e) => e.map((x) => `${x.dataset.track}:${x.querySelector('.nm')?.innerText.replace(/\s+/g, ' ')}`));
  check(cards.length === 2 && cards[1].startsWith('rx:AUDRU RALLYCROSS'), 'Pärnu\'s garage: AUDRU CIRCUIT and RALLYCROSS cards', cards.join(' | '));
  await g.click('#trackpick [data-track="rx"]');
  await g.waitForFunction(() => /1:09\.87/.test(document.querySelector('#trackpick [data-track="rx"]')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
  const card = await g.$eval('#trackpick [data-track="rx"]', (e) => e.innerText.replace(/\s+/g, ' '));
  check(/1\.06 KM/.test(card) && /1:09\.87/.test(card) && /Lumi/.test(card), 'the card: its length and the board\'s record', card);
  const under = await g.$eval('#drive', (e) => e.innerText.replace(/\s+/g, ' '));
  check(/RALLYCROSS/.test(under), 'DRIVE says where it goes', under);
  if (out) await g.screenshot({ path: `${out}/4-parnu-garage-rx-card.png` });
  await g.evaluate(() => __game.startDriving ? __game.startDriving(true) : document.querySelector('#drive').click());
  await g.waitForFunction(() => __game.mode === 'drive', null, { timeout: 120000 }).catch(() => {});
  await g.waitForTimeout(1500);
  const at = await g.evaluate(async () => { const R = await import('/src/race/rxrules.js'); const s = R.spawnPose(), c = __game.car; return { d: Math.hypot(c.x - s.x, c.z - s.z), yaw: Math.abs(c.yaw - s.yaw), mode: __game.mode, ty: c.tyres }; });
  check(at.mode === 'drive' && at.d < 1 && at.yaw < 0.1 && at.ty === 'gravel', 'DRIVE puts the car on the rallycross spawn, gravel tyres on', JSON.stringify(at));
  check(!e3.length, 'no page errors in the garage', e3.slice(0, 3).join(' | '));
  await c3.close();
}

// from Tartu's garage: Pärnu's times with a RALLYCROSS tab
{
  const c2 = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await serve(c2);
  const q = await c2.newPage();
  const e2 = [];
  q.on('pageerror', (e) => e2.push(e.message));
  await q.goto(`http://127.0.0.1:${port}/?q=low&trees=old&fixedintro&shot=0.3&tln=1&audru=1`, { timeout: 240000 });
  await q.waitForFunction(() => window.__game?.board?.(), null, { timeout: 240000 });
  await q.evaluate(() => __game.board().show());
  const has = await q.waitForSelector('#board [data-bcity="parnu"]', { timeout: 20000 }).then(() => true).catch(() => false);
  check(has, 'Tartu\'s LAP TIMES: a Pärnu button');
  if (has) {
    await q.click('#board [data-bcity="parnu"]');
    await q.waitForSelector('#board [data-otab="rx"]', { timeout: 20000 }).catch(() => {});
    const ot = await q.$$eval('#board [data-otab]', (e) => e.map((x) => x.dataset.otab));
    check(ot.includes('rx'), 'Pärnu seen from Tartu: a RALLYCROSS tab', ot.join(' '));
    if (ot.includes('rx')) {
      await q.click('#board [data-otab="rx"]');
      await q.waitForFunction(() => /Lumi/.test(document.querySelector('#board')?.innerText || ''), null, { timeout: 15000 }).catch(() => {});
      const txt = await q.$eval('#board', (e) => e.innerText.replace(/\s+/g, ' '));
      check(/Audru rallycross/.test(txt) && /1:09\.87/.test(txt), 'its laps and record from Pärnu\'s room', txt.slice(0, 160));
      if (out) await q.screenshot({ path: `${out}/3-tartu-sees-parnu-rx.png` });
    }
  }
  // (and Tartu's garage with Pärnu's tracks: the rallycross card there too)
  await q.evaluate(() => __game.board().hide());
  const city = await q.$('#trackpick [data-city="parnu"]');
  if (city) {
    await city.click();
    await q.waitForSelector('#trackpick [data-track="rx"]', { timeout: 10000 }).catch(() => {});
    const cards = await q.$$eval('#trackpick [data-track]', (e) => e.map((x) => x.dataset.track));
    check(cards.join() === 'toome,rx', 'Tartu\'s garage, Pärnu\'s tracks: both cards', cards.join());
    if (out) await q.screenshot({ path: `${out}/5-tartu-garage-parnu-cards.png` });
  } else check(false, 'Tartu\'s garage: a Pärnu pill');
  check(!e2.length, 'no page errors in Tartu', e2.slice(0, 3).join(' | '));
  await c2.close();
}
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
