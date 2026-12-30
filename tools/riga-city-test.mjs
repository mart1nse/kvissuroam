// Riga among the other cities, on the built game's own server (behind ?riga=1; Martin, 27 Dec 2026: "do extensive testing on all latvia"):
//   city    without the key nothing says Riga or can open it; with it Riga is a seventh city with a room, a lap and boards of its own, and the
//           driving screen's row goes there from Tartu and Helsinki and back
//   race    two players there see each other, vote a race and drive it whole, one lap of the rallycross: both finish in the time they drove, the winner first; then one watches
//           the other, and each one's lap of the race is taken by Riga's room
//   npm run build, then node --import ./tools/draw-nothing.mjs tools/riga-city-test.mjs [only=city|race] [port=<a running wrangler dev>]
//   (each part some 4 minutes; the two can run side by side, each with a server of its own)
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d = '') => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const only = arg('only', 'city,race').split(','), given = arg('port'), PORT = given || (only[0] === 'race' ? '8798' : '8797'), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), P = JSON.parse(readFileSync(new URL('../src/race/bikernieki.json', import.meta.url))).pts, N = P.length;
let dev = null, bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
if (!given) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', PORT, '--inspector-port', String(+PORT + 1000), '--persist-to', `/tmp/riga-test-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone already */ } });
}
for (let t0 = Date.now(); ; await sleep(1000)) {
  if (await fetch(`${base}/api/online`).then((r) => r.ok, () => false)) break;
  if (Date.now() - t0 > 120000) throw new Error('wrangler dev did not start');
}
const CLASS = { tartu: '', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', hameenlinna: 'hml', helsinki: 'hel', riga: 'riga' }, ALL = Object.keys(CLASS);
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const open = async (q, name) => {
  const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  p.errs = []; p.asked = []; p.told = [];
  p.on('websocket', (w) => w.on('framereceived', ({ payload: d }) => { if (p.race && typeof d === 'string' && d.startsWith('{')) { const m = JSON.parse(d); if (m.t === 'race' && m.r) p.race(m.r); } }));
  p.on('pageerror', (e) => { if (!/ViewTransition/.test(e.message)) p.errs.push(e.message); });    // (the browser's own word on a fade it left out)
  p.on('request', (r) => { const u = new URL(r.url()); if (u.pathname.startsWith('/api/') || /\/riga\//.test(u.pathname)) p.asked.push(u.pathname + u.search); });
  // (what it told the server of its laps, read on the page: a request that outlives its page hands no body over here)
  await p.exposeFunction('__told', (t) => p.told.push(t));
  await p.addInitScript(() => { const f = window.fetch; window.fetch = async (u, o) => { const r = await f(u, o); if (o?.method === 'POST' && /\/api\/(lap|replay)\b/.test(u)) r.clone().text().then((t) => window.__told(`${u} ${r.status} ${t.slice(0, 160)}`)); return r; }; });
  await p.addInitScript(() => { window.isIt = (c) => (c ? document.body.classList.contains(c) : !['tln', 'prn', 'rpl', 'hml', 'hel', 'riga'].some((k) => document.body.classList.contains(k))); });
  await p.addInitScript((n) => localStorage.getItem('kvissuroam.name') || localStorage.setItem('kvissuroam.name', n), name);
  await p.goto(`${base}/?q=low&trees=old&stats=1&nointro${q}`, { timeout: 120000 });
  return p;
};
const drives = async (p, car) => {
  await p.waitForFunction(() => window.__game?.race?.() && document.querySelector('#loading').classList.contains('hidden'), null, { timeout: 180000 });
  await p.evaluate((c) => { if (c) __game.setCar(c, true); if (__game.mode === 'menu') __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 150000 });
};
const room = async (c) => (await (await fetch(`${base}/api/online?now=${Date.now()}${c === 'tartu' ? '' : `&city=${c}`}`)).json()).players.map((p) => p.name);
// (the carving of Tartu's timber houses is Riga's file: src/world/riga/timber.js)
const ofIt = (u) => /riga/.test(u) && !/\/bake\/(timber|oldtown|courtyard)/.test(u);      // (the carved wood and the old town's signs and gateways are Estonia's houses' too: src/world/lanes.js)
const inRoom = async (c, name) => { for (let t = Date.now(); Date.now() - t < 15000; await sleep(1000)) if ((await room(c)).includes(name)) return true; return false; };

if (only.includes('city')) {
  console.log('without the key');
  let p = await open('&city=riga', 'NoKey'); await drives(p);
  check('?city=riga alone opens Tartu', await p.evaluate(() => isIt('')));
  check('no word of Latvia on the page', !/r[iī]ga\b|latvi|bi[kķ]ernieki/i.test(await p.evaluate(() => document.body.innerText)));
  check('and nothing of it fetched or asked', !p.asked.some(ofIt), p.asked.filter(ofIt).join(' '));
  check('no page errors', !p.errs.length, p.errs.join(' | ').slice(0, 300));
  await p.context().close();

  console.log('its own page');
  p = await open('&riga=1&city=riga', 'In riga'); await drives(p, 'w201');
  const s = await p.evaluate(() => ({ riga: isIt('riga'), n: __game.race().track.P.length, btn: document.querySelector('#trackpills [data-act="track-toome"]')?.innerText.trim() || '' }));
  check('Riga, its lap Biķernieki', s.riga && s.n === N && /BI[KĶ]ERNIEKI/.test(s.btn), JSON.stringify(s));
  check("in Riga's room and in no other", (await inRoom('riga', 'In riga')) && !(await Promise.all(ALL.filter((c) => c !== 'riga').map(room))).some((r) => r.includes('In riga')));
  check("its lap ticket from Riga's room", p.asked.includes('/api/ticket?city=riga'), p.asked.filter((u) => /ticket/.test(u)).join(' '));
  // a lap made up at one pace: timed, sent to Riga, refused there for what it is and not for another track's shape
  const n = await p.evaluate((path) => { const rc = __game.race(), up = rc.update, n0 = rc.laps.length; rc.update = () => {}; let time = 1000; for (const [x, z] of path) { time += 0.1; up.call(rc, { x, z, time, vx: 20 }, 'w201', '190E'); } rc.update = up; return rc.laps.length - n0; },
    Array.from({ length: N + 70 }, (_, k) => P[(N - 30 + k) % N]));
  for (let t = Date.now(); !p.told.length && Date.now() - t < 20000;) await sleep(500);
  check('a lap round it is timed once', n === 1, `${n}`);
  check("and told to Riga's room, which knows the lap", p.told.length && p.told.every((t) => /city=riga/.test(t) && !/route/.test(t)), p.told.join(' | '));
  const kept = await p.evaluate(() => Object.keys(localStorage).filter((k) => /^kvissuroam\.laps/.test(k) && JSON.parse(localStorage[k]).length));
  check("kept in the browser under Riga's own name alone", kept.join() === 'kvissuroam.laps.riga', kept.join());
  check('no page errors', !p.errs.length, p.errs.join(' | ').slice(0, 300));
  await p.context().close();

  console.log('there and back');
  p = await open('&riga=1', 'Tripper'); await drives(p, 'm3');
  const seen = (sel) => p.evaluate((q) => { const t = [...document.querySelectorAll(q)].find((e) => e.offsetParent && !e.closest('#menu')); t?.click(); return !!t; }, sel);
  for (const [land, city] of [['lv', 'riga'], ['fi', 'helsinki'], ['lv', 'riga'], ['ee', 'tartu']]) {
    await p.waitForFunction(() => !document.body.classList.contains('drivego') && document.querySelector('#trackpills .crow')?.offsetParent, null, { timeout: 60000 }).catch(() => {});
    if (!(await seen(`[data-city="${city}"]`))) { await seen(`[data-land="${land}"], [data-country="${land}"]`); await sleep(400); await seen(`[data-city="${city}"]`); }
    // (a second press where the first only asks)
    await sleep(700); if (await p.evaluate((c) => (window.__game ? !isIt(c) : false), CLASS[city]).catch(() => false)) await seen(`[data-city="${city}"]`).catch(() => {});
    const got = await p.waitForFunction((c) => window.__game?.race?.() && isIt(c) && __game.mode === 'drive' && !__game.flying && __game.mp().online, CLASS[city], { timeout: 120000 }).then(() => true, () => false);
    check(`the driving screen goes to ${city}, into its room`, got && (await inRoom(city, 'Tripper')), await p.evaluate(() => location.search).catch(() => ''));
    if (city === 'riga') check('  onto the lap there', await p.evaluate((P) => Math.min(...P.map((q) => Math.hypot(q[0] - __game.car.x, q[1] - __game.car.z))) < 12, P));
  }
  check('no page errors', !p.errs.length, p.errs.join(' | ').slice(0, 300));
  await p.context().close();
}

if (only.includes('race')) {
  console.log('two players');
  // the race's own course, Biķernieki's rallycross, as many laps as a race has (src/race/bikrxrace.js); the best and the last word of each lap are the page's own
  const P = JSON.parse(readFileSync(new URL('../src/race/bikrx.json', import.meta.url))).pts.filter((q, i) => i % 2 === 0), N = P.length, ROUNDS = +/BIKRX_LAPS = (\d+)/.exec(readFileSync(new URL('../src/race/bikrxrace.js', import.meta.url), 'utf8'))[1];
  // a drive of it as a good one goes: by its bends (`g`, m/s2 to the side), its brakes and what the car pulls, a place every tenth
  const lap = (g, side, power) => {
    const line = P.map((q, i) => { const a = P[(i + N - 1) % N], c = P[(i + 1) % N], l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [q[0] - (c[1] - a[1]) / l * side, q[1] + (c[0] - a[0]) / l * side]; });
    const at = (i) => line[((i % N) + N) % N], len = (i) => Math.hypot(at(i + 1)[0] - at(i)[0], at(i + 1)[1] - at(i)[1]), M = (ROUNDS + 1) * N + 60, v = [];
    for (let i = 0; i < M; i++) { const a = at(i - 5), m = at(i), c = at(i + 5), t = Math.abs(Math.atan2((m[0] - a[0]) * (c[1] - m[1]) - (m[1] - a[1]) * (c[0] - m[0]), (m[0] - a[0]) * (c[0] - m[0]) + (m[1] - a[1]) * (c[1] - m[1]))); v.push(Math.min(46, Math.sqrt(g * (Math.hypot(m[0] - a[0], m[1] - a[1]) + Math.hypot(c[0] - m[0], c[1] - m[1])) / 2 / Math.max(t, 1e-4)))); }
    for (let i = M - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] ** 2 + 2 * 5 * len(i)));
    v[0] = 5; for (let i = 1; i < M; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] ** 2 + 2 * Math.max(0.05, Math.min(2.2, power / v[i - 1]) - 0.15 - 0.0004 * v[i - 1] ** 2) * len(i - 1)));
    const out = []; let i = 0, f = 0, end = 0;
    while (i < ROUNDS * N + 25) { if (i < ROUNDS * N) end = out.length; const a = at(i), c = at(i + 1); out.push([+(a[0] + (c[0] - a[0]) * f).toFixed(2), +(a[1] + (c[1] - a[1]) * f).toFixed(2)]); let d = (v[i] + (v[i + 1] - v[i]) * f) * 0.1; while (d > 0) { const l = len(i) * (1 - f); if (d < l) { f += d / len(i); d = 0; } else { d -= l; i++; f = 0; } } }
    return { pts: out, end };
  };
  const pages = await Promise.all([['Ann', 'm3', 5.2, 1.2, 85], ['Bert', 'w201', 4, -1.5, 48]].map(async ([name, car, g, side, power]) => { const p = await open('&riga=1&city=riga', name); await drives(p, car); p.who = name; p.path = lap(g, side, power); return p; }));
  const [A, B] = pages;
  check("both in Riga's room", (await inRoom('riga', 'Ann')) && (await inRoom('riga', 'Bert')));
  check('each has the other on its list', (await Promise.all(pages.map((p, i) => p.waitForFunction((n) => (document.querySelector('#people')?.innerText || '').includes(n), i ? 'Ann' : 'Bert', { timeout: 20000 }).then(() => true, () => false)))).every(Boolean));
  // (the race as Ann's page hears of it: a third driver who only listens would have a place on the grid)
  let race = null, last = null; const words = [];
  A.race = (m) => { race = m; if (m.last?.racers?.length) last = m.last; const w = `${m.on ? 'on' : 'off'} ${m.racers.length} of ${m.vote?.of}, last ${m.last?.racers?.length ?? 0}`; if (w !== words.at(-1)) words.push(w); };
  for (const p of pages) await p.evaluate(() => __game.raceMode().act());
  for (const p of pages) await p.evaluate(({ pts, end }) => {
    // (from its lights on the car goes from its grid place onto the drive)
    const car = __game.car, rm = __game.raceMode(); let pin = false, path = null, t0 = 0, was = 0, t = 0, cur = null, yaw = 0;
    const at = (t) => { const k = Math.min(path.length - 1.001, Math.max(0, t / 0.1)), i = Math.floor(k), f = k - i, a = path[i], q = path[i + 1], dx = q[0] - a[0], dz = q[1] - a[1]; return { x: a[0] + dx * f, z: a[1] + dz * f, yaw: Math.hypot(dx, dz) > 0.01 ? Math.atan2(dx, -dz) : null, v: Math.hypot(dx, dz) / 0.1 }; };
    const tick = () => {
      if (window.__done) return;
      requestAnimationFrame(tick);
      if (!path) {
        if (rm.pin) { pin = true; return; }
        if (!pin) return;
        const L = Math.hypot(pts[0][0] - car.x, pts[0][1] - car.z), g = [car.x, car.z]; path = [];
        for (let t = 0; t * t < L; t += 0.1) path.push([g[0] + (pts[0][0] - g[0]) * t * t / L, g[1] + (pts[0][1] - g[1]) * t * t / L]);
        path.push(...pts); t0 = was = performance.now(); window.__end = path.length - pts.length + end; yaw = car.yaw; cur = at(0);
        const v = { x: () => cur.x, z: () => cur.z, yaw: () => yaw, vx: () => cur.v, vy: () => 0, yawRate: () => 0 };
        for (const k in v) Object.defineProperty(car, k, { get: v[k], set() {}, configurable: true });
      }
      // (a frame that came late moves it no further than the game would: the server holds a car that leaps ahead for too strong)
      const now = performance.now(); t += Math.min(0.05, (now - was) / 1000); was = now; if (!window.__drove && t * 10 >= window.__end) window.__drove = Math.round(now - t0);
      cur = at(t); if (cur.yaw != null) yaw = cur.yaw;
    };
    requestAnimationFrame(tick);
    setInterval(() => { for (const t of ['keyup', 'keydown']) window.dispatchEvent(new KeyboardEvent(t, { code: 'KeyW' })); }, 5000);
  }, p.path);
  let id = null, end = null; const far = [];
  for (let t0 = Date.now(); Date.now() - t0 < 420000 && !end; await sleep(1000)) {
    if (race?.on && race.racers.length) id = race.id;
    if (last?.racers.some((r) => r.name === 'Ann')) end = last;
    // (where Ann's page has Bert's car, against where Bert's page has it)
    if (id && far.length < 60 && (Date.now() - t0) % 5000 < 1000) { const [o, c] = await Promise.all([A.evaluate(() => { const r = [...(__game.mp().bodies?.() || [])][0]; return r ? [r.x ?? r.position?.x, r.z ?? r.position?.z] : null; }), B.evaluate(() => [__game.car.x, __game.car.z])]); if (o && o[0] !== undefined) far.push(Math.hypot(o[0] - c[0], o[1] - c[1])); }
  }
  check('the race was run and ended by itself', !!end, end ? JSON.stringify(end.racers).slice(0, 300) : words.join(' | '));
  for (const p of pages) {
    const r = end?.racers.find((x) => x.name === p.who), line = await p.evaluate(() => window.__drove);
    check(`${p.who} finished in the time driven`, r?.ms != null && Math.abs(r.ms - line) < 2500, `${r?.ms ?? r?.out} ms, drove some ${line}`);
  }
  check('the quicker one won', end?.racers.find((x) => x.name === 'Ann')?.ms < end?.racers.find((x) => x.name === 'Bert')?.ms);
  if (far.length) check("the other's car is where it is", far.sort((x, y) => x - y)[far.length >> 1] < 25, `${far[far.length >> 1].toFixed(1)} m off in the middle of ${far.length} looks`);
  await sleep(6000);
  for (const p of pages) console.log(`     ${p.who}: ${p.told.join(' | ') || 'no lap sent'}`);
  await A.click('#people .who li[data-id]').catch(() => {});
  const w = await A.waitForFunction(() => __game.watch()?.view, null, { timeout: 60000 }).then(() => true, () => false); await sleep(2500);
  const [cam, to] = await Promise.all([A.evaluate(() => [__game.camera.position.x, __game.camera.position.z]), B.evaluate(() => [__game.car.x, __game.car.z])]);
  check('Ann watches Bert: the camera by Bert\'s car', w && Math.hypot(cam[0] - to[0], cam[1] - to[1]) < 60, `${Math.hypot(cam[0] - to[0], cam[1] - to[1]).toFixed(0)} m`);
  for (const p of pages) check(`${p.who}: no page errors`, !p.errs.length, p.errs.join(' | ').slice(0, 300));
}
await b.close();
console.log(bad ? `\n${bad} wrong` : '\nall ok');
process.exit(bad ? 1 : 0);
