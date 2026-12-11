// The watched car's lap clock and splits (Martin 11 Dec 2026: "when I am watching someone on a hot lap or watching a
// replay of a record, show also that players lap timer and splits in some simpe way"; src/spectate.js lapUi,
// multiplayer.js lapTell / lapView, worker/index.js lapTold). Checks, with the game and its server on :8787
// (npm run build && npx wrangler dev --port 8787) and Playwright:
//  - A starts a Toomemägi lap, then W starts watching (mid-lap): W's clock comes up and runs with A's lap clock;
//  - a split A's page tells shows under W's clock with its gap to the record, only to those watching (R does not get it);
//  - A's lap given up (a jump): W shows LAP CANCELLED, then the clock goes;
//  - a record replay (a real one from the live site's board): its clock runs with the replay, its split shows once
//    the replay is past it, and at its end the lap's own time;
//  - pictures (with a folder given): desktop 1280x720, phones 844x390 and 800x304.
// Usage: node tools/watch-lap-test.mjs [picture dir]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(fs.readFileSync(new URL('../src/race/track.json', import.meta.url))).pts;
const dir = process.argv[2] || '';
const base = 'http://localhost:8787';
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
let bad = 0;
const ok = (cond, what, d = '') => { console.log(cond ? 'ok  ' : 'FAIL', what, d ? `  (${d})` : ''); if (!cond) bad++; };
const browser = await chromium.launch({ args });
const open = async (name, { touch = false, w = 1280, h = 720, url = '', routes = null } = {}) => {
  const ctx = await browser.newContext(touch ? { viewport: { width: w, height: h }, hasTouch: true, isMobile: true, deviceScaleFactor: dir ? 2 : 1 } : { viewport: { width: w, height: h }, deviceScaleFactor: dir ? 2 : 1 });
  if (routes) await routes(ctx);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => ok(false, `no page error (${name}): ${e.message}`));
  await p.addInitScript((n) => { localStorage.setItem('kvissuroam.name', n); }, name);
  await p.goto(`${base}/?q=low&trees=old&lite=1${url}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
  return p;
};
const N = P.length;
const at = (i, side = 0, back = 0) => {
  const a = P[(i + N) % N], b = P[(i + 1 + N) % N];
  const tx = b[0] - a[0], tz = b[1] - a[1], l = Math.hypot(tx, tz), ux = tx / l, uz = tz / l;
  return { x: a[0] - uz * side - ux * back, z: a[1] + ux * side - uz * back, yaw: Math.atan2(ux, -uz) };
};
const key = (p, type, code) => p.evaluate(([t, c]) => window.dispatchEvent(new KeyboardEvent(t, { code: c })), [type, code]);
const wlap = (p) => p.evaluate(() => { const e = document.querySelector('#wlap'); return { on: !!e && !e.classList.contains('hidden'), t: e?.querySelector('.lt b')?.textContent || '', lbl: e?.querySelector('.lbl')?.textContent || '', sp: e?.querySelector('.sp')?.textContent || '' }; });
const secs = (t) => { const m = /^(\d+):(\d\d)\.(\d+)$/.exec(t); return m ? +m[1] * 60 + +m[2] + +`0.${m[3]}` : NaN; };
const shot = async (p, name) => {
  if (!dir) return;
  await p.evaluate(() => { const g = __game; g.renderer.realRender(g.scene, g.camera); });
  await p.screenshot({ path: `${dir}/${name}.png` });
};

const A = await open('Driver'), W = await open('Watcher'), R = await open('Roamer');
const idOf = (p, n) => p.evaluate((name) => __game.mp().roster().find((r) => r.name === name)?.id, n);
await W.waitForFunction(() => __game.mp().roster().some((r) => r.name === 'Driver'), null, { timeout: 60000 });
// R counts every lap message it hears (it watches nobody: it should get none)
await R.evaluate(() => { window.__lt = 0; const ws = WebSocket.prototype; const add = ws.addEventListener; ws.addEventListener = function (k, f, o) { if (k === 'message') { const g = f; f = function (e) { try { if (String(e.data).includes('"t":"lt"')) window.__lt++; } catch { /* binary */ } return g.call(this, e); }; } return add.call(this, k, f, o); }; });

// A: a lap started over the line, then the car held still on the track
await A.evaluate((q) => { __game.place(q); }, at(N - 12));
await A.waitForTimeout(800);
await key(A, 'keydown', 'ArrowUp');
await A.waitForFunction(() => __game.race().running, null, { timeout: 30000 });
await key(A, 'keyup', 'ArrowUp'); await key(A, 'keydown', 'Space');
const lapAt = Date.now();
await A.waitForTimeout(3000);

// W watches A mid-lap
const aid = await idOf(W, 'Driver');
await W.evaluate((i) => __game.watch().start(i), aid);
await W.waitForFunction(() => __game.watch().view, null, { timeout: 120000 });
await W.waitForFunction(() => !document.querySelector('#wlap')?.classList.contains('hidden'), null, { timeout: 10000 }).catch(() => {});
const s1 = await wlap(W), e1 = (Date.now() - lapAt) / 1000;
await W.waitForTimeout(1500);
const s2 = await wlap(W), e2 = (Date.now() - lapAt) / 1000;
ok(s1.on && s1.lbl === 'LAP', 'watching mid-lap: the clock shows', JSON.stringify(s1));
ok(Math.abs(secs(s1.t) - e1) < 1.2, 'the clock is where the lap is', `${s1.t} vs ${e1.toFixed(2)} s since the start`);
ok(secs(s2.t) - secs(s1.t) > 1 && secs(s2.t) - secs(s1.t) < 2.2, 'the clock runs', `${s1.t} → ${s2.t}`);

// a split from A's page, with the record's split there
await A.evaluate(() => __game.mp().lapTell('c', 21450, 21000));
await W.waitForTimeout(800);
const s3 = await wlap(W);
ok(/SPLIT 1/.test(s3.sp) && /0:21\.45/.test(s3.sp) && /REC\+0\.45/.test(s3.sp), 'a split shows with its gap to the record', JSON.stringify(s3));
ok(Math.abs(secs(s3.t) - 21.45 - 0.8) < 0.6, 'the clock takes the split\'s time from there', s3.t);
await shot(W, 'watch-lap-desktop');
await W.waitForTimeout(4500);
ok(!(await wlap(W)).sp, 'the split goes after a few seconds');
const heard = await R.evaluate(() => window.__lt);
ok(heard === 0, 'a player watching nobody hears none of it', `${heard} messages`);

// the same on phones, W2 watching A
const W2 = await open('Phone', { touch: true, w: 844, h: 390 });
await W2.waitForFunction(() => __game.mp().roster().some((r) => r.name === 'Driver'), null, { timeout: 60000 });
await W2.evaluate((i) => __game.watch().start(i), await idOf(W2, 'Driver'));
await W2.waitForFunction(() => __game.watch().view, null, { timeout: 120000 });
await W2.waitForTimeout(1500);
await A.evaluate(() => __game.mp().lapTell('c', 43210, 43600));
await W2.waitForTimeout(800);
const p1 = await wlap(W2);
ok(p1.on && /SPLIT 2/.test(p1.sp) && /REC−0\.39/.test(p1.sp), 'phone: clock and split show', JSON.stringify(p1));
const box = async (p) => p.evaluate(() => {
  const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return b.width ? b : null; };
  const w = r('#wlap'), others = ['#topbar', '#people', '#watch', '#minimap', '#dial', '#racebox'].map((s) => [s, r(s)]).filter(([, b]) => b);
  const hit = others.filter(([, b]) => w && !(b.right <= w.left || b.left >= w.right || b.bottom <= w.top || b.top >= w.bottom)).map(([s]) => s);
  return { w: w && { l: Math.round(w.left), t: Math.round(w.top), r: Math.round(w.right), b: Math.round(w.bottom) }, inside: !!w && w.left >= 0 && w.right <= innerWidth && w.top >= 0, hit };
});
const b1 = await box(W2);
ok(b1.inside && !b1.hit.length, 'phone 844x390: on the screen, over nothing', JSON.stringify(b1));
await shot(W2, 'watch-lap-844x390');
// (a phone's page cannot be resized: a short phone of its own)
await W2.context().close();
const W3 = await open('Short', { touch: true, w: 800, h: 304 });
await W3.waitForFunction(() => __game.mp().roster().some((r) => r.name === 'Driver'), null, { timeout: 60000 });
await W3.evaluate((i) => __game.watch().start(i), await idOf(W3, 'Driver'));
await W3.waitForFunction(() => __game.watch().view, null, { timeout: 120000 });
await W3.waitForTimeout(1500);
await A.evaluate(() => __game.mp().lapTell('c', 61000, 60000));
await W3.waitForTimeout(800);
const p2 = await wlap(W3);
ok(p2.on && /SPLIT 3/.test(p2.sp), 'phone 800x304: clock and split show', JSON.stringify(p2));
const b2 = await box(W3);
ok(b2.inside && !b2.hit.length, 'phone 800x304: on the screen, over nothing', JSON.stringify(b2));
await shot(W3, 'watch-lap-800x304');
await W3.context().close();
const bd = await box(W);
ok(bd.inside && !bd.hit.length, 'desktop: on the screen, over nothing', JSON.stringify(bd));

// A's lap given up by a jump
await A.evaluate(() => __game.race().teleported());
await W.waitForTimeout(700);
const s4 = await wlap(W);
ok(/LAP CANCELLED/.test(s4.sp) && !s4.t, 'a lap given up: LAP CANCELLED, no clock', JSON.stringify(s4));
await W.waitForTimeout(3000);
ok(!(await wlap(W)).on, 'then nothing');
await W.evaluate(() => __game.watch().stop());

// a record replay from the live site's board
const LIVE = 'https://www.linnaring.com';
const board = await (await fetch(`${LIVE}/api/board`)).json();
const TRACK = 'toomemagi';
const cars = Object.keys(board.rp?.[TRACK] || {});
const CAR = cars.find((c) => board.refs?.some((r) => r.car === c && r.ms === board.rp[TRACK][c] && r.splits)) || cars[0];
const rpRes = await fetch(`${LIVE}/api/replay?track=${TRACK}&car=${CAR}`);
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };
const splits = board.refs?.find((r) => r.car === CAR && r.ms === +rpHead['x-ms'])?.splits || null;
console.log(`     replay: ${CAR} ${rpHead['x-ms']} ms, splits ${JSON.stringify(splits)}`);
const V = await open('Viewer', { url: '&off=100', routes: async (ctx) => {
  await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
  await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
} });
await V.waitForFunction(() => __game.mp().board?.rp, null, { timeout: 60000 });
// (the local server's own board, come with its welcome, has none of the live site's laps: the live one's in it)
await V.waitForTimeout(3000);
await V.evaluate((b) => Object.assign(__game.mp().board, b), board);
await V.evaluate(([t, c]) => __game.watchReplay(t, c), [TRACK, CAR]);
// (it plays once its car is built and the ground is in)
await V.waitForFunction(() => __game.mp().replay?.rp.t > 1.5, null, { timeout: 180000 });
const r1 = await wlap(V), t1 = await V.evaluate(() => __game.mp().replay.rp.t);
ok(r1.on && Math.abs(secs(r1.t) - t1) < 0.3, 'replay: its clock runs with it', `${r1.t} at ${t1.toFixed(2)} s`);
if (splits) {
  await V.evaluate((ms) => { __game.mp().replay.rp.t = ms / 1000 + 0.6; }, splits[0]);
  await V.waitForTimeout(400);
  const r2 = await wlap(V);
  ok(/SPLIT 1/.test(r2.sp), 'replay: past the first split it shows', JSON.stringify(r2));
  await shot(V, 'watch-lap-replay');
} else ok(true, 'replay: (this record has no split times on the board)');
await V.evaluate(() => { const r = __game.mp().replay.rp; r.t = r.ms / 1000 - 0.3; });
await V.waitForFunction(() => __game.mp().replay?.rp.ended, null, { timeout: 30000 });
await V.waitForTimeout(400);
const r3 = await wlap(V);
const lapMs = +rpHead['x-ms'];
ok(/FINISH/.test(r3.sp) && Math.abs(secs(r3.t) * 1000 - lapMs) < 2, 'replay: at its end the lap\'s time', `${JSON.stringify(r3)} vs ${lapMs}`);

await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
