// Rapla's drift scores from the car to the board (Martin 14 Dec 2026: "in case of any timed lap in KART track, start
// logging also drift score ... create small drift score counter ... if a lap is completed, then yu see also you r drift
// score. and in lap times, if you choose rapla, also show ther top 20 lap drift scores with replays"), on the built game
// with a test server:
//  1. a lap of the kart track with the car held sideways through parts of it (its place and heading set frame by frame
//     along the lap's own line, at speeds the car can do): the counter under the lap's clock counts up, the lap's end
//     shows the score, the page sends the drive, the server counts the same number and puts it on the drift board;
//  2. a second lap with less of a slide: counted and shown, not sent (the first is this driver's best);
//  3. LAP TIMES lists it and its points play the replay;
//  4. what the server refuses: the second lap's drive with every heading turned 25 degrees more (the car was not seen
//     turned so while the lap was driven), a drive for a lap that never was or under another lap's time, a drift board
//     asked of another city's room. No request carries a score: there is none to send.
//   npm run build, then node tools/drift-board-test.mjs [port=N] [verbose=1]
//   city=helsinki: the same of Vantaa's kart track, Helsinki's room's track 'rx' (behind ?fin=1; Martin, 24 Dec 2026: "add drift to Vantaa
//   kart with same approach as in rapla"), once that is a timed track again: a practice track since 26 Dec 2026, src/race/vantaapractice.js
//   (starts wrangler dev on 8797 itself, with an empty store; port=N uses one already up; about 4 minutes)
// Run it from a copy nothing edits (git worktree add): wrangler dev builds again when a source file changes.
import { createRequire } from 'module';
import fs from 'fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const HEL = arg.city === 'helsinki', CITY = HEL ? 'helsinki' : 'rapla';
if (HEL && /VANTAA_PRACTICE = true/.test(fs.readFileSync(new URL('../src/race/vantaapractice.js', import.meta.url), 'utf8'))) { console.log('Vantaa\'s kart track is a practice track (src/race/vantaapractice.js): it has no drift board. tools/vantaa-test.mjs holds that.'); process.exit(0); }
const PORT = +(arg.port || 8797), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let dev = null;
if (!arg.port) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/drift-board-test-${process.pid}`],
    { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok }); console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${detail && (!ok || arg.verbose) ? `  (${detail})` : ''}`); return !!ok; };

// ---- the drive: the lap's line from 40 m before its start, two laps and 30 m more, at a speed its bends allow
const LAP = JSON.parse(fs.readFileSync(new URL(`../src/race/${HEL ? 'vantaa' : 'rapla'}.json`, import.meta.url))), P = LAP.pts, N = P.length;
const pts = [];
for (let k = N - 20; k < 3 * N + 15; k++) pts.push(P[k % N]);
const M = pts.length, S = [0];
for (let i = 1; i < M; i++) S.push(S[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
const V = pts.map((p, i) => {
  const a = pts[Math.max(0, i - 3)], c = pts[Math.min(M - 1, i + 3)];
  const ab = Math.hypot(p[0] - a[0], p[1] - a[1]), bc = Math.hypot(c[0] - p[0], c[1] - p[1]), ca = Math.hypot(a[0] - c[0], a[1] - c[1]);
  const area = Math.abs((p[0] - a[0]) * (c[1] - a[1]) - (p[1] - a[1]) * (c[0] - a[0])) / 2;
  const R = area > 1e-6 ? (ab * bc * ca) / (4 * area) : 1e9;
  return Math.max(8, Math.min(19, Math.sqrt(0.5 * 9.81 * R)));
});
for (let i = 1; i < M; i++) V[i] = Math.min(V[i], Math.sqrt(V[i - 1] ** 2 + 2 * 1.5 * (S[i] - S[i - 1])));
for (let i = M - 2; i >= 0; i--) V[i] = Math.min(V[i], Math.sqrt(V[i + 1] ** 2 + 2 * 3 * (S[i + 1] - S[i])));
// the angle the car is held at (deg), by the metres from the first crossing of the line: the first lap sideways through
// three stretches, the second through one short one; eased in and out over 25 m
const L = LAP.length || S[20 + N] - S[20], s0 = S[20];
const ramp = (s, a, b) => Math.max(0, Math.min(1, (s - a) / 25, (b - s) / 25));
const beta = (s) => { const u = s - s0; return 38 * Math.max(ramp(u, 80, 330), ramp(u, 430, 650), ramp(u, 760, 960)) + 30 * ramp(u, L + 200, L + 330); };
// every 0.05 s of the drive: x, z, heading, speed, angle
const path = [];
for (let t = 0, i = 0, s = 0; ; t += 0.05) {
  while (i < M - 2 && S[i + 1] < s) i++;
  if (s >= S[M - 1]) break;
  const f = (s - S[i]) / (S[i + 1] - S[i]), v = V[i] + (V[i + 1] - V[i]) * f;
  const a = pts[Math.max(0, i - 1)], c = pts[Math.min(M - 1, i + 2)];
  path.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, Math.atan2(c[0] - a[0], -(c[1] - a[1])), v, beta(s) * Math.PI / 180]);
  s += v * 0.05;
}
console.log(`the drive: ${(path.length * 0.05).toFixed(0)} s, two laps of ${L} m`);

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1200, height: 700 } });
const p = await ctx.newPage();
p.errs = []; p.posts = [];
p.on('pageerror', (e) => p.errs.push(String(e.message).slice(0, 300)));
p.on('request', (r) => { const u = new URL(r.url()); if (r.method() === 'POST' && u.pathname === '/api/drift') p.posts.push(r.postData() || ''); });
await p.addInitScript((hel) => { window.__timed = () => (hel ? __game.rx : __game.race()); }, HEL);
await p.addInitScript(() => { if (!localStorage.getItem('kvissuroam.name')) localStorage.setItem('kvissuroam.name', 'DriftTest'); });
await p.goto(`${base}/?${HEL ? 'fin=1' : 'rapla=1'}&city=${CITY}&q=low&trees=old&rich=0`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
if (HEL) await p.click('[data-act="track-rx"]');
await sleep(3000);

console.log('\n1. A LAP SIDEWAYS');
// (nothing drawn while the car is driven: a headless page draws a few frames a second, and the lap's clock is the game's)
await p.evaluate(({ path, id }) => {
  __game.place({ x: path[0][0], z: path[0][1], yaw: path[0][2] });
  window.__draw = __game.renderer.render;
  __game.renderer.render = () => {};
  // (each lap's drive as the page keeps it, for the drives made up below)
  window.__traces = [];
  const mp = __game.mp(), sub = mp.submitLap;
  mp.submitLap = (lap, trace) => { if (trace) window.__traces.push({ ms: lap.ms, tms: trace.ms, n: trace.n, data: Array.from(trace.data) }); return sub(lap, trace); };
  const rc = window.__timed(), up = rc.update;
  window.__up = up;
  window.__dr = { T: 0, last: null, seen: [], max: 0, lit: 0, done: false, splits: [] };
  rc.update = function (car, ...a) {
    const D = window.__dr;
    if (D.last != null) D.T += Math.max(0, Math.min(0.05, car.time - D.last));
    D.last = car.time;
    const k = D.T / 0.05, i = Math.min(path.length - 2, Math.floor(k)), f = Math.min(1, k - i), A = path[i], B = path[i + 1];
    if (i >= path.length - 2) D.done = true;
    let dh = B[2] - A[2]; dh = Math.atan2(Math.sin(dh), Math.cos(dh));
    const be = A[4] + (B[4] - A[4]) * f, v = A[3] + (B[3] - A[3]) * f;
    car.x = A[0] + (B[0] - A[0]) * f; car.z = A[1] + (B[1] - A[1]) * f; car.yaw = A[2] + dh * f + be;
    car.vx = v * Math.cos(be); car.vy = -v * Math.sin(be); car.yawRate = 0;
    const r = up.call(this, car, ...a);
    const el = document.querySelector(`#${id === 'rx' ? 'rxlap' : id} .ld .s`), row = document.querySelector(`#${id === 'rx' ? 'rxlap' : id} .ld`);
    if (row && !row.classList.contains('hidden')) { const n = +el.textContent.replace(/\D/g, ''); if (n > D.max) D.max = n; if (row.classList.contains('on')) D.lit++; const x = +row.querySelector('.x').textContent.slice(1), g = parseInt(row.querySelector('.a').textContent); if (x > (D.x || 0)) D.x = x; if (g > (D.a || 0)) D.a = g; }
    const sp = document.querySelector(`#${id}split`);
    if (sp && !sp.classList.contains('hidden') && /DRIFT/.test(sp.textContent) && D.splits.at(-1) !== sp.textContent) D.splits.push(sp.textContent);
    return r;
  };
}, { path, id: HEL ? 'rx' : 'lap' });
await p.waitForFunction(() => window.__timed().laps.length >= 1, null, { timeout: 240000 });
const one = await p.evaluate(() => ({ lap: window.__timed().laps.at(-1), max: window.__dr.max, lit: window.__dr.lit, x: window.__dr.x, a: window.__dr.a, split: window.__dr.splits.at(-1) || '' }));
check('the lap is timed and has a drift score', one.lap?.drift > 500, JSON.stringify(one.lap));
check('the counter under the lap\'s clock counted up to it, lit while the car slid', one.max > 0 && one.max <= one.lap.drift && one.max > one.lap.drift * 0.9 && one.lit > 20, `${one.max}, lit ${one.lit} frames`);
check('beside it the combo as it grew through the slides and the angle of the slide', one.x > 2 && one.x <= 5 && one.a >= 30 && one.a <= 60, `x${one.x}, ${one.a} deg`);
check('the lap\'s end shows the score beside its time', /DRIFT/.test(one.split) && one.split.replace(/\D/g, '').includes(String(one.lap.drift)), one.split);
// the server has it
let top = [];
for (let t0 = Date.now(); Date.now() - t0 < 60000 && !top.length; await sleep(1000)) top = (await (await fetch(`${base}/api/drifts?city=${CITY}`)).json()).top || [];
const refused = async () => (await (await fetch(`${base}/api/replay?refused=1&city=${CITY}`)).json()).map((r) => `${r.track} ${r.why}`).join(' | ');
check('the server put it on the drift board', top.length === 1 && top[0].name === 'DriftTest' && top[0].car === 'm3', `${JSON.stringify(top)} refused: ${await refused()}`);
check('with the lap\'s tyres, the kind on for 60 % of it', top[0]?.ty === 'road', `${top[0]?.ty}`);
check('with the number the page counted, counted by itself from the drive', top[0]?.pts === one.lap.drift, `${top[0]?.pts} and ${one.lap.drift}`);
check('the page sent the drive and no score', p.posts.length === 1 && !/"pts"|"drift"|"score"/.test(p.posts[0].slice(0, 200)) && Object.keys(JSON.parse(p.posts[0])).sort().join() === 'car,k,ms,ty,z', Object.keys(JSON.parse(p.posts[0] || '{}')).join());
const rp = top[0] ? await fetch(`${base}/api/drift?id=${top[0].id}&city=${CITY}`) : null;
check('its replay is kept', rp?.ok && rp.headers.get('x-pts') === String(top[0].pts) && (await rp.arrayBuffer()).byteLength > 1000);

console.log('\n2. A SECOND LAP WITH LESS OF A SLIDE');
await p.waitForFunction(() => window.__timed().laps.length >= 2, null, { timeout: 240000 });
await p.waitForFunction(() => window.__dr.done, null, { timeout: 60000 });
const two = await p.evaluate(() => { const rc = window.__timed(); return { lap: rc.laps.at(-1) }; });
check('it is counted and shown', two.lap?.drift > 100 && two.lap.drift < one.lap.drift, `${two.lap?.drift}`);
await sleep(6000);
const top2 = (await (await fetch(`${base}/api/drifts?city=${CITY}`)).json()).top || [];
check('and not sent: the first is this driver\'s best, and the board keeps one line a driver in a car', p.posts.length === 1 && top2.length === 1 && top2[0].pts === one.lap.drift, `${p.posts.length} sent, ${JSON.stringify(top2.map((r) => r.pts))}`);

console.log('\n3. THE BOARD');
await p.evaluate(() => { window.__timed().update = window.__up; __game.renderer.render = window.__draw; });
await p.keyboard.press('KeyG');
await p.waitForFunction(() => __game.mode === 'menu', null, { timeout: 10000 });
await p.evaluate(() => __game.board().show());
await sleep(800);
// (the drift scores have a tab of their own between KART and SUPERMOTO since 19 Dec 2026)
await p.click('#board [data-tab="drift"]');
await sleep(800);
const brd = await p.evaluate(() => { const t = document.querySelector('#board table.drifts'); return { rows: t ? [...t.querySelectorAll('tbody tr')].map((r) => r.innerText.replace(/\s+/g, ' ')) : null, rp: t?.querySelector('[data-rp]')?.dataset.rp || '', ty: t ? [...t.querySelectorAll('tbody tr .tymark')].map((m) => m.className).join() : '', best: [...document.querySelectorAll('#board p.today')].map((x) => x.innerText).join(' | ') }; });
check('LAP TIMES in Rapla lists the drift scores on its DRIFT tab', brd.rows?.length === 1 && brd.rows[0].includes('DriftTest') && brd.rows[0].includes(String(one.lap.drift)), JSON.stringify(brd));
check('the row has the lap\'s tyre mark', brd.ty === 'tymark road', brd.ty);
check('with this browser\'s best', brd.best.includes(`YOUR BEST ${one.lap.drift}`), brd.best);
await p.click('#board table.drifts [data-rp]');
const watching = await p.waitForFunction(() => document.body.classList.contains('watching'), null, { timeout: 90000 }).then(() => true, () => false);
const st = await p.evaluate(() => ({ tag: __game.mp().replay?.rp?.tag || __game.mp().replay?.tag || '', mode: __game.mode, toast: document.querySelector('#toast')?.innerText || '', keys: Object.keys(__game.mp().replay || {}).join() }));
check('and its points play the lap\'s replay', watching && st.tag.includes(`DRIFT ${one.lap.drift}`), JSON.stringify(st));
await p.keyboard.press('Escape');

console.log('\n4. WHAT THE SERVER REFUSES');
const sent = JSON.parse(p.posts[0]);
const post = async (body, q = `?city=${CITY}`) => { const r = await fetch(`${base}/api/drift${q}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }); return `${r.status} ${(await r.text()).slice(0, 120)}`; };
const lap2 = two.lap, k = sent.k;
check('a drive for a lap that never was', /^400 .*no such lap/.test(await post({ ...sent, ms: sent.ms + 7 })), await post({ ...sent, ms: sent.ms + 7 }));
check('the first lap\'s drive under the second lap\'s time', /^400 .*drift refused: (time|seen)/.test(await post({ k, car: 'm3', ms: lap2.ms, z: sent.z })), await post({ k, car: 'm3', ms: lap2.ms, z: sent.z }));
// the second lap's own drive, packed as the page packs one (src/race/replay.js textOf), with every heading turned by
// `turn` thousandths of a radian
const tr2 = (await p.evaluate(() => window.__traces)).find((t) => t.ms === lap2.ms);
const pack = (tr, turn = 0) => {
  const rows = [`1,21,${tr.tms},${tr.n}`];
  for (let i = 0; i < tr.n; i++) { const row = []; for (let q = 0; q < 21; q++) row.push((i ? tr.data[i * 21 + q] - tr.data[(i - 1) * 21 + q] : tr.data[q]) + (!i && q === 3 ? turn : 0)); rows.push(row.join(',')); }
  return gzipSync(Buffer.from(rows.join(','))).toString('base64');
};
const turned = await post({ k, car: 'm3', ms: lap2.ms, z: pack(tr2, 436) });
check('the second lap\'s drive with every heading turned 25 degrees more: the car was not seen turned so', /^400 .*drift refused: seen/.test(turned), turned);
const honest = await post({ k, car: 'm3', ms: lap2.ms, z: pack(tr2) });
check('the same drive as it was driven is counted by the server, the same number, and is not this driver\'s best', new RegExp(`^200 .*"kept":false.*"pts":${lap2.drift}\\b`).test(honest), honest);
const again = await post(sent);
check('the first lap sent again is not counted twice', /^200 .*"kept":true/.test(again), again);
const top3 = (await (await fetch(`${base}/api/drifts?city=${CITY}`)).json()).top || [];
check('and the board stands as it was', top3.length === 1 && top3[0].pts === one.lap.drift, JSON.stringify(top3.map((r) => r.pts)));
check('a drift board asked of another city\'s room: none there', /^404/.test(await post(sent, '')) && ((await (await fetch(`${base}/api/drifts`)).json()).top || []).length === 0);
check('no page errors', !p.errs.length, p.errs.join(' | '));

await b.close();
const bad = results.filter((r) => !r.ok);
console.log(`\n${results.length - bad.length} of ${results.length} hold${bad.length ? `: ${bad.map((r) => r.name).join('; ')}` : ''}`);
process.exit(bad.length ? 1 : 0);
