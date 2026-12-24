// Pärnu as the third city (?audru=1; Martin 8 Dec 2026: "as pärnu is another new city, please run various flows that
// might be impacted and / or need to work with a new town"). What tools/switch-test.mjs does for two cities, here for
// three, and what a third city adds: the off switch ?audru=0 (no page knows of Pärnu; on for all since 9 Dec 2026), the garage's toggle of three, every trip
// between the three cities by the city buttons and by the garage with what a page leaves in the browser for the next
// one, each place to be in at Audru (free, a circuit lap, a rallycross lap, the garage, watching) by each way out, a
// race in Pärnu's room left at each of its parts, LAP TIMES with three cities, a lap sent to Pärnu's own room, and
// Pärnu counted apart on /stats (kept out of it until its launch, 9 Dec 2026).
//   npm run build, then node tools/parnu-city-test.mjs [only=flag,garage,trips,places,race,board,lap,stats] [verbose=1]
//   (starts wrangler dev on 8795 itself; port=N uses one already up; about 25 minutes for all of it)
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const ONLY = arg.only ? arg.only.split(',') : ['flag', 'garage', 'trips', 'places', 'race', 'board', 'lap', 'stats'];
const PORT = +(arg.port || 8795), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let dev = null;
if (!arg.port) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/parnu-city-test-${process.pid}`],
    { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok }); if (!ok) console.log(`   FAIL  ${name}${detail ? `  (${detail})` : ''}`); else if (arg.verbose) console.log(`   ok    ${name}${detail && arg.verbose > 1 ? `  (${detail})` : ''}`); return !!ok; };

// (sockets a page has open, counted from before its first script)
const probe = () => {
  const ws = new Set();
  const WS = window.WebSocket;
  window.WebSocket = function (...a) { const s = new WS(...a); ws.add(s); s.addEventListener('close', () => ws.delete(s)); return s; };
  window.WebSocket.prototype = WS.prototype;
  for (const k of ['CONNECTING', 'OPEN', 'CLOSING', 'CLOSED']) window.WebSocket[k] = WS[k];
  window.__sockets = () => [...ws].filter((s) => s.readyState <= 1).length;
  // (the loading screen's words as the page first had them: index.html's ?go=1 script)
  // (read as the page's own text ends, before the game's scripts run and write their own)
  document.addEventListener('readystatechange', () => { if (document.readyState === 'interactive') { window.__firstTag = document.querySelector('#loading .tag')?.textContent || ''; window.__firstMsg = document.querySelector('#loadmsg')?.textContent || ''; } });
};
const snap = () => {
  const g = window.__game, vis = (el) => { if (!el) return false; const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const shown = [];
  for (const el of document.querySelectorAll('#hud > *, body > *')) { if (el.id && el.id !== 'hud' && vis(el)) shown.push(el.id); }
  const rm = g.raceMode?.(), st = g.stage?.(), dr = g.drag?.(), rc = g.race?.(), w = g.watch?.(), c = g.camera.position, b = document.body.classList;
  return {
    city: b.contains('prn') ? 'parnu' : b.contains('tln') ? 'tallinn' : 'tartu',
    mode: g.mode, car: g.car.spec.id, x: Math.round(g.car.x), z: Math.round(g.car.z), tyres: g.car.tyres, body: document.body.className.split(/\s+/).filter(Boolean).sort(), shown: shown.sort(),
    lap: !!rc?.running, rx: !!g.rx?.running, velo: !!g.velo?.running, stage: st?.phase ?? 'idle', drag: dr?.phase ?? 'off',
    race: { ghost: !!rm?.ghost, holding: !!rm?.holding, pin: !!rm?.pin }, watch: !!w?.active, gridHold: !!g.car.gridHold, away: g.board?.()?.away?.city || null,
    cam: Math.round(Math.hypot(c.x - g.car.x, c.z - g.car.z)),
  };
};
const tell = (s) => `${s.city} ${s.mode} ${s.car} ${s.tyres} @${s.x},${s.z}${s.lap ? ' lap' : ''}${s.rx ? ' rxlap' : ''} stage:${s.stage} drag:${s.drag}${s.watch ? ' watching' : ''} race:${Object.entries(s.race).filter(([, v]) => v).map(([k]) => k).join('+') || '-'} | ${s.shown.join(' ')} | ${s.body.join(' ')}`;

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const Q = '?audru=1&rapla=0&drag=1&q=low&trees=old&hidden=1';     // (rapla=0: the three cities this test is about, since Rapla's launch, 19 Dec 2026)
const until = async (p, fn, ms = 60000, a) => { for (let t0 = Date.now(); Date.now() - t0 < ms; await sleep(150)) { try { if (await p.evaluate(fn, a)) return true; } catch { /* the page is changing */ } } return false; };
const settle = async (p, ms = 1500) => { await sleep(300); await until(p, () => { const g = document.querySelector('#getready'); return (!g || !g.classList.contains('show')) && __game.world.ready(__game.car.x, __game.car.z); }, 90000); await sleep(ms); };
const CITIES = ['tartu', 'tallinn', 'parnu'];
async function page(name, { viewport = { width: 1200, height: 700 }, store = {} } = {}) {
  const ctx = await b.newContext({ viewport });
  ctx.setDefaultTimeout(120000);      // (two pages with the city's look drawn in software: a click waits for the page's next frames, and for the page after it)
  const p = await ctx.newPage();
  p.errs = []; p.reqs = [];
  p.on('pageerror', (e) => p.errs.push(String(e.message).slice(0, 300)));
  p.on('request', (r) => { const u = new URL(r.url()); if (u.pathname.startsWith('/api/')) p.reqs.push(`${r.method()} ${u.pathname}${u.search}`); });
  await p.addInitScript(([n, s]) => { if (!localStorage.getItem('kvissuroam.name')) { localStorage.setItem('kvissuroam.name', n); for (const k of Object.keys(s)) localStorage.setItem(k, s[k]); } }, [name, store]);
  await p.addInitScript(probe);
  return p;
}
async function open(name, car, q = Q, opts) {
  const p = await page(name, opts);
  await p.goto(`${base}/${q}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  if (car) {
    await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
  }
  return p;
}
const cityOf = (p) => p.evaluate(() => (document.body.classList.contains('prn') ? 'parnu' : document.body.classList.contains('tln') ? 'tallinn' : 'tartu'));
// (asked past the few seconds' cache the online list is kept in, worker/index.js: any other word in the address)
const roomOf = async (c) => (await (await fetch(`${base}/api/online?now=${Date.now()}${c === 'tartu' ? '' : `&city=${c}`}`)).json());
const rooms = async () => Object.fromEntries(await Promise.all(CITIES.map(async (c) => [c, (await roomOf(c)).total])));
const who = async () => Object.fromEntries(await Promise.all(CITIES.map(async (c) => [c, (await roomOf(c)).players.map((p) => p.name)])));

// ---------------------------------------------------------------- 1. the switch: Pärnu for every page since its launch
// (9 Dec 2026); ?audru=0 the off switch, a page as before the launch that knows nothing of Pärnu
if (ONLY.includes('flag')) {
  console.log('\nTHE SWITCH (?audru=0 OFF)');
  // a plain page (as every player's since the launch): four cities since Rapla's launch (19 Dec 2026), Pärnu the third
  let p = await open('PlainZero', null, '?q=low&trees=old');
  let s = await p.evaluate(() => ({ cities: [...document.querySelectorAll('.tcity [data-city]')].map((x) => x.dataset.city) }));
  check('a plain page: the garage offers Tartu, Tallinn, Pärnu and Rapla', s.cities.join() === 'tartu,tallinn,parnu,rapla', `${s.cities}`);
  check('a plain page: no page errors', !p.errs.length, p.errs.join(' | '));
  await p.context().close();
  // ?audru=0: two cities, nothing asked of Pärnu's room
  p = await open('PlainOne', null, '?audru=0&q=low&trees=old');
  s = await p.evaluate(() => ({ cities: [...document.querySelectorAll('.tcity [data-city]')].map((x) => x.dataset.city), text: document.querySelector('#menu').innerText }));
  check('?audru=0: the garage offers Tartu and Tallinn only', s.cities.join() === 'tartu,tallinn' && !/PÄRNU|AUDRU/i.test(s.text), `${s.cities}`);
  await p.click('#boardbtn'); await sleep(1500);
  s = await p.evaluate(() => ({ tabs: [...document.querySelectorAll('.bcity [data-bcity]')].map((x) => x.dataset.bcity), text: document.querySelector('#board')?.innerText || '' }));
  check('?audru=0: LAP TIMES has the two cities', s.tabs.join() === 'tartu,tallinn' && !/PÄRNU|AUDRU/i.test(s.text), `${s.tabs}`);
  await p.keyboard.press('Escape'); await sleep(400);
  await p.evaluate(() => { __game.setCar('w201', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
  await sleep(4000);
  s = await p.evaluate(() => ({ pills: [...document.querySelectorAll('#trackpills button')].map((x) => x.dataset.city || x.dataset.act), hud: document.querySelector('#hud').innerText }));
  check('?audru=0: the driving screen has one city button, and no word of Pärnu', s.pills.filter((x) => ['tartu', 'tallinn', 'parnu'].includes(x)).join() === 'tallinn' && !/PÄRNU|AUDRU|RALLYCROSS/i.test(s.hud), `${s.pills}`);
  check('?audru=0: nothing is asked of Pärnu\'s room', !p.reqs.some((q) => /parnu/.test(q)), p.reqs.filter((q) => /parnu/.test(q)).join(' '));
  check('?audru=0: no page errors', !p.errs.length, p.errs.join(' | '));
  await p.context().close();
  // a link to Pärnu with ?audru=0, and a browser that remembers Pärnu opened with ?audru=0: Tartu, quietly
  p = await open('PlainTwo', null, '?audru=0&city=parnu&q=low&trees=old');
  s = await p.evaluate(() => ({ prn: document.body.classList.contains('prn'), tln: document.body.classList.contains('tln'), kept: localStorage.getItem('kvissuroam.city'), url: location.search, on: document.querySelector('.tcity .on')?.dataset.city }));
  check('?city=parnu with ?audru=0 opens Tartu', !s.prn && !s.tln && s.on === 'tartu' && s.kept === 'tartu', JSON.stringify(s));
  check('?city=parnu with ?audru=0: Tartu\'s room gave the lap ticket', p.reqs.includes('GET /api/ticket') && !p.reqs.some((q) => /parnu/.test(q)), p.reqs.filter((q) => /ticket|parnu/.test(q)).join(' '));
  await p.context().close();
  p = await open('PlainThree', null, '?audru=0&q=low&trees=old', { store: { 'kvissuroam.city': 'parnu' } });
  s = await p.evaluate(() => ({ prn: document.body.classList.contains('prn'), tln: document.body.classList.contains('tln'), on: document.querySelector('.tcity .on')?.dataset.city, cities: [...document.querySelectorAll('.tcity [data-city]')].map((x) => x.dataset.city) }));
  check('a browser that remembers Pärnu, opened with ?audru=0, is in Tartu', !s.prn && !s.tln && s.on === 'tartu' && s.cities.join() === 'tartu,tallinn', JSON.stringify(s));
  check('and asks nothing of Pärnu\'s room', !p.reqs.some((q) => /parnu/.test(q)), p.reqs.filter((q) => /parnu/.test(q)).join(' '));
  // (the same browser on a plain page again: Pärnu, as remembered)
  await p.goto(`${base}/?rapla=0&q=low&trees=old`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  check('the same browser on a plain page again is in Pärnu', await cityOf(p) === 'parnu');
  await p.context().close();
  // ?tln=0 (Tartu alone) beats everything
  p = await open('PlainFour', null, '?tln=0&city=parnu&q=low&trees=old');
  s = await p.evaluate(() => ({ prn: document.body.classList.contains('prn'), toggle: !!document.querySelector('.tcity') }));
  check('?tln=0: Tartu alone, no choice of city', !s.prn && !s.toggle, JSON.stringify(s));
  await p.context().close();
}

// ---------------------------------------------------------------- the two players of all that follows
const need = ['garage', 'trips', 'places', 'race', 'board', 'lap'].some((k) => ONLY.includes(k));
let A = null, B = null, idA = null, idB = null;
if (need) {
  A = await open('SubjectA', null);                       // (Tartu's garage, the flag on)
  B = await open('HelperB', 'w201', `${Q}&city=parnu`);   // (in Pärnu, driving)
  idB = await B.evaluate(() => __game.mp().id);
}
const drive = async (p = A) => { if (await p.evaluate(() => __game.mode === 'menu')) { await p.click('#drive'); await until(p, () => __game.mode === 'drive', 8000); } };
// (not while DRIVE's own loading bar is up: G does nothing then)
const garage = async (p = A) => { await until(p, () => !document.body.classList.contains('drivego'), 25000); if (await p.evaluate(() => __game.mode === 'drive')) await p.keyboard.press('KeyG'); await until(p, () => __game.mode === 'menu', 5000); await sleep(500); };
// (does the car move when driven: with nothing drawn meanwhile, as a headless page draws Pärnu at two frames a second
// and the car's clock goes by the frames, a third of a metre in these seconds)
const moves = async () => {
  const p0 = await A.evaluate(() => { const r = __game.renderer; window.__draw = r.render; r.render = () => {}; return [__game.car.x, __game.car.z]; });
  await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp');
  const p1 = await A.evaluate(() => { if (!window.__fast) __game.renderer.render = window.__draw; return [__game.car.x, __game.car.z]; });
  return Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
};
const arrived = async (city, p = A) => {
  const ok = await until(p, (c) => window.__game?.race?.() && __game.mode === 'drive' && (document.body.classList.contains('prn') ? 'parnu' : document.body.classList.contains('tln') ? 'tallinn' : 'tartu') === c && __game.mp().online, 240000, city);
  await sleep(3000);
  if (ok && p === A) idA = await A.evaluate(() => __game.mp().id);
  return ok;
};
// A has come to a city: in its room alone (B stays in Pärnu), one socket, nothing of the page left, the address plain
// but for the flag, the lap ticket from that city's own room
const cityCheck = async (name, city, e0, r0, more = () => []) => {
  const ok = await arrived(city);
  if (!ok) { check(`${name}: arrived in ${city}`, false, await A.evaluate(() => `${location.search} ${window.__game?.mode} ${document.body.className}`).catch(() => 'page gone')); return null; }
  const want = { tartu: city === 'tartu' ? 1 : 0, tallinn: city === 'tallinn' ? 1 : 0, parnu: city === 'parnu' ? 2 : 1 };
  let r = await rooms();
  for (let t0 = Date.now(); CITIES.some((c) => r[c] !== want[c]) && Date.now() - t0 < 12000; await sleep(1000)) r = await rooms();
  await A.waitForFunction(() => !document.querySelector('#ghost, #cityfade') && !sessionStorage.getItem('kvissuroam.ghost'), null, { timeout: 30000 }).catch(() => {});
  const a = await A.evaluate(snap), x = await A.evaluate(() => ({ sockets: __sockets(), aside: window.__aside, ghost: !!sessionStorage.getItem('kvissuroam.ghost'), ghostEl: !!document.querySelector('#ghost, #cityfade'), ghosted: document.documentElement.classList.contains('ghosted'), url: location.search, on: !!__game.raceMode()?.view()?.on, knocked: __game.props().knockedCount(), kept: localStorage.getItem('kvissuroam.city'), tag: window.__firstTag, msg: window.__firstMsg,
    pills: [...document.querySelectorAll('#trackpills button.city')].map((el) => el.dataset.city) }));
  const bad = [];
  if (CITIES.some((c) => r[c] !== want[c])) bad.push(`rooms ${JSON.stringify(r)}, wanted ${JSON.stringify(want)}: ${JSON.stringify(await who())}`);
  if (x.sockets !== 1) bad.push(`${x.sockets} sockets open`);
  if (x.aside) bad.push('the other-tab question was shown');
  if (x.ghost || x.ghostEl || x.ghosted) bad.push('the copy of the old page (or its blur) is still there');
  if (/[?&](go|drive|track|city)=/.test(x.url)) bad.push(`address ${x.url}`);
  if (!/[?&]audru=1/.test(x.url)) bad.push(`the flag was lost on the way: ${x.url}`);
  if (x.kept !== city) bad.push(`the browser remembers ${x.kept}`);
  if (x.pills.join() !== CITIES.filter((c) => c !== city).join()) bad.push(`city buttons ${x.pills}`);
  if (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid') || a.body.includes('racelist')) bad.push('race marks came along');
  if (a.watch || a.lap || a.rx || a.velo) bad.push('a lap or a watch came along');
  const tq = `GET /api/ticket${city === 'tartu' ? '' : `?city=${city}`}`, tickets = A.reqs.slice(r0).filter((q) => q.startsWith('GET /api/ticket'));
  if (!tickets.length || tickets.some((q) => q !== tq)) bad.push(`lap ticket asked as: ${tickets.join(', ') || 'not at all'}`);
  const word = { tartu: /TARTU/i, tallinn: /TALLINN/i, parnu: /PÄRNU/i }[city];
  if (!word.test(x.tag || '') || !word.test(x.msg || '')) bad.push(`the loading screen on the way said "${x.tag}" / "${x.msg}"`);
  bad.push(...more(a, x));
  if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
  check(name, !bad.length, `${bad.join('; ')} :: ${tell(a)}`);
  return a;
};
// (nothing drawn while the car is driven over a line: see moves)
const quick = (on) => A.evaluate((on) => { const r = __game.renderer; if (on) { if (!window.__draw2) { window.__draw2 = r.render; r.render = () => {}; } } else if (window.__draw2 && !window.__fast) { r.render = window.__draw2; window.__draw2 = null; } }, on);
// (the places and the races are judged by what the game says, not by its picture: nothing is drawn on either page
// from there on, so each case takes seconds and not a minute; draw=1 draws all the same)
const fast = async () => { if (arg.draw === '1') return; for (const p of [A, B]) await p.evaluate(() => { if (!window.__fast) { window.__fast = true; __game.renderer.render = () => {}; } }); };
const HOME = [231, 129];              // Audru's spawn (src/world/prn/audruhome.js)
const near = (a, [x, z], r) => Math.hypot(a.x - x, a.z - z) < r;

// ---------------------------------------------------------------- 2. the garage with three cities
if (ONLY.includes('garage')) {
  console.log('\nTHE GARAGE WITH THREE CITIES');
  let s = await A.evaluate(() => ({ cities: [...document.querySelectorAll('.tcity [data-city]')].map((x) => `${x.dataset.city}${x.classList.contains('on') ? '*' : ''}`), n: Object.fromEntries([...document.querySelectorAll('.tcity [data-n]')].map((x) => [x.dataset.n, x.textContent])) }));
  check('Tartu\'s garage: the toggle has the three cities, Tartu lit', s.cities.join() === 'tartu*,tallinn,parnu', `${s.cities}`);
  await until(A, () => /ONLINE: 1/.test(document.querySelector('.tcity [data-n="parnu"]')?.textContent || ''), 45000);
  s = await A.evaluate(() => Object.fromEntries([...document.querySelectorAll('.tcity [data-n]')].map((x) => [x.dataset.n, x.textContent])));
  check('each city\'s count under its name (the helper is in Pärnu)', s.parnu === 'ONLINE: 1' && s.tallinn === 'ONLINE: 0' && /ONLINE: [01]/.test(s.tartu), JSON.stringify(s));
  // Pärnu's cards from Tartu's garage, its still picture behind
  await A.click('.tcity [data-city="parnu"]'); await sleep(1200);
  s = await A.evaluate(() => ({ cards: [...document.querySelectorAll('#trackpick .tcard')].map((x) => `${x.dataset.track}:${x.querySelector('.nm').innerText.replace(/\s+/g, ' ')}`), away: __game.board().away, body: document.body.className, bg: getComputedStyle(document.querySelector('#menu')).backgroundImage }));
  check('PÄRNU picked in Tartu\'s garage: the Audru circuit\'s card and the rallycross\'s', /^toome:AUDRU CIRCUIT,rx:(AUDRU )?RALLYCROSS$/.test(s.cards.join()) && s.away?.city === 'parnu', JSON.stringify(s.cards) + JSON.stringify(s.away));
  check('and Pärnu\'s still picture behind the garage', /menu-still-parnu/.test(s.bg) && /away-parnu/.test(s.body), `${s.body} ${s.bg.slice(-90)}`);
  // straight on to Tallinn's, and back to Tartu's: the track picked follows what the city has
  await A.click('.tcity [data-city="tallinn"]'); await sleep(800); await A.click('#trackpick [data-track="velo"]'); await sleep(500);
  await A.click('.tcity [data-city="parnu"]'); await sleep(800);
  s = await A.evaluate(() => ({ away: __game.board().away, on: document.querySelector('#trackpick .tcard.on')?.dataset.track }));
  check('Tallinn\'s velodrome picked, then PÄRNU: its circuit is the pick (it has no velodrome)', s.away?.city === 'parnu' && s.away.track === 'toome' && s.on === 'toome', JSON.stringify(s));
  // LAP TIMES from here opens on Pärnu's board
  await A.keyboard.press('KeyL'); await sleep(2000);
  s = await A.evaluate(() => ({ tabs: [...document.querySelectorAll('.bcity [data-bcity]')].map((x) => `${x.dataset.bcity}${x.classList.contains('on') ? '*' : ''}`), text: (document.querySelector('#board')?.innerText || '').slice(0, 400).replace(/\s+/g, ' ') }));
  check('LAP TIMES with PÄRNU picked: three city tabs, Pärnu\'s lit, the Audru circuit\'s board', s.tabs.join() === 'tartu,tallinn,parnu*' && /AUDRU/i.test(s.text), `${s.tabs} :: ${s.text}`);
  await A.keyboard.press('Escape'); await sleep(500);
  // Esc with another city's tracks up: back to this city's, nothing loads
  await A.keyboard.press('Escape'); await sleep(2500);
  s = await A.evaluate(() => ({ city: document.body.classList.contains('prn') ? 'parnu' : 'tartu', away: __game.board().away?.city || null, mode: __game.mode })).catch(() => null);
  check('Esc in Tartu\'s garage with Pärnu\'s tracks up stays in Tartu', s && s.city === 'tartu', JSON.stringify(s));
  check('the garage in three cities: no page errors', !A.errs.length, A.errs.join(' | '));
}

// ---------------------------------------------------------------- 3. every trip between the three cities
const toPhase = async (want, fromRx = false) => {
  await drive();
  await A.evaluate(() => { if (__game.watch()?.active) __game.watch().stop(); });
  await A.click('[data-act="track-toome"]'); await B.click('[data-act="track-toome"]');
  await settle(A, 800);
  await until(B, () => __game.raceMode().view()?.vote?.kind === 'start', 20000);
  // (called to the race while at the rallycross, on its gravel tyres)
  if (fromRx) { await A.click('[data-act="track-rx"]'); await settle(A, 1500); }
  await A.keyboard.press('Digit1'); await sleep(400); await B.keyboard.press('Digit1');
  if (!(await until(A, () => __game.raceMode().view()?.on, 15000))) return false;
  if (want === 'count') { await sleep(800); return true; }
  if (want === 'grid') { const ok = await until(A, () => !!__game.raceMode().pin, 20000); await sleep(1500); return ok; }
  await until(A, () => __game.mp().serverNow() > __game.raceMode().view().tGreen + 600, 40000);
  await quick(true); await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp'); await quick(false);
  return true;
};
const phase = (p) => p.evaluate(() => { const r = __game.raceMode().view(), t = __game.mp().serverNow(); return !r?.on ? 'idle' : t < r.tGrid ? 'count' : t < r.tGreen ? 'grid' : 'race'; });
const raceOf = (p, id) => p.evaluate((id) => { const r = __game.raceMode().view(); const x = r?.racers?.find((q) => q.id === id); return x ? (x.out ? `out:${x.out}` : x.ms != null ? 'finished' : 'in') : 'not in'; }, id);
async function endRace() {
  for (let k = 0; k < 60; k++) {
    if (await phase(B) === 'idle') return true;
    for (const p of [A, B]) await p.evaluate(() => { const r = __game.raceMode().view(), id = __game.mp().id; if (r?.on && r.racers.some((x) => x.id === id && !x.out && x.ms == null)) __game.mp().raceSend({ t: 'rj', on: 0 }); }).catch(() => {});
    await sleep(700);
  }
  return false;
}
if (ONLY.includes('trips')) {
  console.log('\nEVERY TRIP BETWEEN THE THREE CITIES');
  // from Tartu's garage with the Audru circuit picked: DRIVE
  let e0 = A.errs.length, r0 = A.reqs.length;
  await A.evaluate(() => __game.setCar('impreza', true));
  await garage(); await A.click('.tcity [data-city="parnu"]'); await sleep(800); await A.click('#drive');
  await cityCheck('Tartu garage > AUDRU CIRCUIT picked > DRIVE > Pärnu', 'parnu', e0, r0, (a) => (near(a, HOME, 30) && a.car === 'impreza' && a.tyres === 'road' ? [] : [`not at Audru's start in the car picked: ${a.car} on ${a.tyres} tyres`]));
  // from Pärnu's garage to Tartu's Majoraadi (gravel tyres there), and to the drag strip's card
  e0 = A.errs.length; r0 = A.reqs.length;
  await garage(); await A.click('.tcity [data-city="tartu"]'); await sleep(800);
  const cards = await A.evaluate(() => [...document.querySelectorAll('#trackpick .tcard')].map((x) => x.dataset.track));
  check('Pärnu\'s garage shows Tartu\'s cards with the drag strip\'s first', cards.join() === 'drag,toome,raadi', `${cards}`);
  await A.click('#trackpick [data-track="raadi"]'); await sleep(500); await A.click('#drive');
  await cityCheck('Pärnu garage > Majoraadi picked > DRIVE > Tartu', 'tartu', e0, r0, (a) => (a.stage === 'count' && a.tyres === 'gravel' ? [] : ['not on the Majoraadi line on gravel tyres']));
  // from a Majoraadi run, on its gravel tyres, with things knocked over in Tartu and a Tartu lap waiting to be sent
  await until(A, () => __game.stage().phase === 'count' && __game.stage().bales.built, 30000);
  await A.evaluate(() => { __game.stage().countLeft = 0.4; }); await until(A, () => __game.stage().phase === 'run', 30000);
  const fake = (track) => JSON.stringify([{ car: 'impreza', ms: 123456, at: new Date().toISOString(), name: 'SubjectA', track }]);
  const tartuLap = fake('toomemagi');
  await A.evaluate((lap) => { sessionStorage.setItem('streetlap.knocked', JSON.stringify({ '3_5:0': [0, 0, 0, 0, 0, 0, 1], '3_5:1': [0, 0, 0, 0, 0, 0, 1] })); localStorage.setItem('kvissuroam.pendingLaps', lap); }, tartuLap);
  e0 = A.errs.length; r0 = A.reqs.length;
  await A.click('[data-act="city"][data-city="parnu"]');
  await cityCheck('Majoraadi run > PÄRNU button > Pärnu', 'parnu', e0, r0, (a, x) => {
    const bad = [];
    if (a.tyres !== 'road') bad.push('Majoraadi\'s gravel tyres came along');
    if (a.car !== 'impreza') bad.push(`car ${a.car}`);
    if (x.knocked) bad.push(`${x.knocked} of Tartu's knocked-over things lie in Pärnu`);
    if (a.stage !== 'idle' || a.drag !== 'off') bad.push('a stage or the strip in Pärnu');
    if (!near(a, HOME, 30)) bad.push('not at Audru\'s start');
    return bad;
  });
  await sleep(4000);
  check('a lap waiting in Tartu is not sent to Pärnu\'s room', !A.reqs.slice(r0).some((q) => q.startsWith('POST /api/lap')) && (await A.evaluate(() => localStorage.getItem('kvissuroam.pendingLaps'))) === tartuLap, A.reqs.slice(r0).filter((q) => /lap/.test(q)).join(' '));
  // things knocked over and a lap waiting here, in Pärnu; then to Tallinn and back
  const prnLap = fake('toomemagi');
  await A.evaluate((lap) => { sessionStorage.setItem('streetlap.knocked.parnu', JSON.stringify({ '0_1:0': [0, 0, 0, 0, 0, 0, 1] })); localStorage.setItem('kvissuroam.pendingLaps.parnu', lap); localStorage.setItem('kvissuroam.rxLaps.parnu', JSON.stringify([{ car: 'impreza', ms: 71234, at: new Date().toISOString() }])); }, prnLap);
  e0 = A.errs.length; r0 = A.reqs.length;
  await A.click('[data-act="city"][data-city="tallinn"]');
  await cityCheck('Pärnu > TALLINN button > Tallinn', 'tallinn', e0, r0, (a, x) => (x.knocked ? [`${x.knocked} of Pärnu's knocked-over things lie in Tallinn`] : []));
  await sleep(4000);
  check('laps waiting in Tartu and in Pärnu are not sent to Tallinn\'s room', !A.reqs.slice(r0).some((q) => q.startsWith('POST /api/lap')) && (await A.evaluate(() => [localStorage.getItem('kvissuroam.pendingLaps'), localStorage.getItem('kvissuroam.pendingLaps.parnu')])).join() === [tartuLap, prnLap].join(), A.reqs.slice(r0).filter((q) => /lap/.test(q)).join(' '));
  // Tallinn's garage: the Audru circuit picked, DRIVE
  e0 = A.errs.length; r0 = A.reqs.length;
  await garage(); await A.click('.tcity [data-city="parnu"]'); await sleep(800); await A.click('#drive');
  await cityCheck('Tallinn garage > AUDRU CIRCUIT picked > DRIVE > Pärnu', 'parnu', e0, r0, (a) => (near(a, HOME, 30) ? [] : ['not at Audru\'s start']));
  check('back in Pärnu its waiting lap goes to Pärnu\'s room', await until(A, () => !localStorage.getItem('kvissuroam.pendingLaps.parnu') || localStorage.getItem('kvissuroam.pendingLaps.parnu') === '[]', 15000) && A.reqs.slice(r0).some((q) => q === 'POST /api/lap?city=parnu'), A.reqs.slice(r0).filter((q) => /lap/.test(q)).join(' '));
  check('and Tartu\'s still waits, the rallycross laps kept', (await A.evaluate(() => localStorage.getItem('kvissuroam.pendingLaps'))) === tartuLap && (await A.evaluate(() => __game.rx.laps.length)) === 1);
  // Pärnu's garage with Tallinn's velodrome picked: onto its back straight
  e0 = A.errs.length; r0 = A.reqs.length;
  await garage(); await A.click('.tcity [data-city="tallinn"]'); await sleep(800); await A.click('#trackpick [data-track="velo"]'); await sleep(500); await A.click('#drive');
  await cityCheck('Pärnu garage > VELODROME picked > DRIVE > Tallinn', 'tallinn', e0, r0, (a) => (a.shown.includes('velo') || a.velo ? [] : ['not at the velodrome']));
  // the garage with another city's tracks up: Esc and G go back to the car, here (each of the two others)
  e0 = A.errs.length; r0 = A.reqs.length;
  await A.click('[data-act="city"][data-city="parnu"]');
  await cityCheck('Tallinn > PÄRNU button > Pärnu', 'parnu', e0, r0, (a) => (near(a, HOME, 30) ? [] : ['not at Audru\'s start']));
  for (const [key, other] of [['Escape', 'tartu'], ['KeyG', 'tallinn']]) {
    await garage(); await A.click(`.tcity [data-city="${other}"]`); await sleep(800);
    await A.keyboard.press(key); await sleep(3500);
    const s = await A.evaluate(() => ({ prn: document.body.classList.contains('prn'), mode: window.__game?.mode, away: __game.board().away?.city || null })).catch(() => null);
    check(`${key} in Pärnu's garage with ${other}'s tracks up goes back to the car`, s && s.prn && s.mode === 'drive' && !s.away, JSON.stringify(s));
    if (!s) await arrived(await cityOf(A));
  }
  // another city's garage with Pärnu's RALLYCROSS card picked: onto its gravel, on gravel tyres, its clock up
  await A.click('[data-act="city"][data-city="tallinn"]'); await arrived('tallinn');
  e0 = A.errs.length; r0 = A.reqs.length;
  await garage(); await A.click('.tcity [data-city="parnu"]'); await sleep(800); await A.click('#trackpick [data-track="rx"]'); await sleep(500); await A.click('#drive');
  await cityCheck('Tallinn garage > RALLYCROSS picked > DRIVE > Pärnu', 'parnu', e0, r0, (a) => (a.shown.includes('rxlap') && a.tyres === 'gravel' && !near(a, HOME, 30) ? [] : [`not on the rallycross on gravel tyres: ${a.tyres} tyres`]));
  // from the grid of a race in Pärnu: the room lets the racer go, the race does not come along
  if (await toPhase('grid')) {
    e0 = A.errs.length; r0 = A.reqs.length;
    const t0 = Date.now();
    // (two taps within 3 s, the second leaves the race: given straight to the button, as a click through a page
    // drawing two frames a second can take longer than that to land)
    await A.evaluate(() => document.querySelector('[data-act="city"][data-city="tartu"]').click()); await sleep(600);
    await A.evaluate(() => document.querySelector('[data-act="city"][data-city="tartu"]')?.click()).catch(() => {});
    const gone = await until(B, (id) => { const x = __game.raceMode().view()?.racers?.find((q) => q.id === id); return !x || !!x.out; }, 45000, idA);   // (45 s: a page drawn in software takes 18 to 24 to be gone, 23 Dec 2026)
    check('a racer who leaves Pärnu for Tartu from the grid is out of Pärnu\'s race within seconds', gone, `${Date.now() - t0} ms`);
    await cityCheck('Pärnu race grid > TARTU button > Tartu', 'tartu', e0, r0, (a, x) => (x.on ? ['Pärnu\'s race is on in Tartu'] : []));
    await endRace();
  } else check('trips: a race began in Pärnu for the leaving test', false, await phase(A));
  check('back in Tartu its waiting lap goes to Tartu\'s room', await until(A, () => !localStorage.getItem('kvissuroam.pendingLaps') || localStorage.getItem('kvissuroam.pendingLaps') === '[]', 15000));
  // round the triangle both ways by the city buttons
  for (const to of ['tallinn', 'parnu', 'tartu', 'parnu', 'tallinn', 'tartu']) {
    e0 = A.errs.length; r0 = A.reqs.length;
    const from = await cityOf(A);
    await A.click(`[data-act="city"][data-city="${to}"]`);
    await cityCheck(`city button, ${from} > ${to}`, to, e0, r0, (a) => (a.car === 'impreza' && a.tyres === 'road' ? [] : [`car ${a.car} on ${a.tyres} tyres`]));
  }
  // a reload in Pärnu stays in Pärnu, in its garage
  await A.click('[data-act="city"][data-city="parnu"]'); await arrived('parnu');
  r0 = A.reqs.length;
  await A.reload({ timeout: 240000 });
  await A.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  const rl = await A.evaluate(() => ({ prn: document.body.classList.contains('prn'), on: document.querySelector('.tcity .on')?.dataset.city, url: location.search }));
  check('a reload in Pärnu opens Pärnu\'s garage', rl.prn && rl.on === 'parnu' && A.reqs.slice(r0).some((q) => q === 'GET /api/ticket?city=parnu'), `${JSON.stringify(rl)} ${A.reqs.slice(r0).filter((q) => /ticket/.test(q))}`);
  await A.click('#drive'); await arrived('parnu');
  // watching the helper through their moves in Pärnu, until they leave for another city
  await until(A, (id) => !!__game.mp().poseOf(id), 20000, idB); await sleep(1500);
  await A.evaluate((id) => __game.watch().start(id), idB);
  if (await until(A, () => __game.watch().active, 25000)) {
    const follows = async () => { await sleep(5000); return A.evaluate((id) => { const g = __game, q = g.mp().poseOf(id), c = g.camera.position; return !!g.watch().active && !!q && Math.hypot(c.x - q[0], c.z - q[1]) < 40; }, idB); };
    await B.click('[data-act="track-rx"]'); check('watching in Pärnu: the watched player is followed to the rallycross', await follows());
    await B.click('[data-act="track-toome"]'); check('watching in Pärnu: and to the circuit', await follows());
    await B.evaluate(() => __game.dropAt(2726, 3051)); await settle(B); check('watching in Pärnu: and across the map to the Mud Baths', await follows());
    const own = await A.evaluate(() => [__game.car.x, __game.car.z]);
    await B.click('[data-act="city"][data-city="tallinn"]');
    const ended = await until(A, () => !__game.watch().active, 20000);
    await sleep(1500);
    const a = await A.evaluate(snap);
    check('watching in Pärnu: ends when the watched player leaves for Tallinn, back in one\'s own car', ended && !a.watch && !a.body.includes('watching') && a.cam < 60 && Math.hypot(a.x - own[0], a.z - own[1]) < 5 && (await moves()) > 3, tell(a));
    await arrived('tallinn', B);
    await B.click('[data-act="city"][data-city="parnu"]');
    await arrived('parnu', B);
    idB = await B.evaluate(() => __game.mp().id);
    await B.click('[data-act="track-toome"]'); await sleep(3000);
  } else check('watching in Pärnu: began', false);
}

// ---------------------------------------------------------------- 4. every place at Audru by every way out
// (A in Pärnu from here on)
const inParnu = async () => {
  if (await cityOf(A) !== 'parnu') {
    if (await A.evaluate(() => __game.mode === 'menu')) { await A.click('.tcity [data-city="parnu"]'); await sleep(800); await A.click('#drive'); } else await A.click('[data-act="city"][data-city="parnu"]');
    await arrived('parnu');
  } else { await drive(); idA = await A.evaluate(() => __game.mp().id); }
  await until(A, (id) => !!__game.mp().poseOf(id), 20000, idB);
};
// (onto a lap's line some metres before it, facing along the lap)
const before = (p) => p.evaluate(() => {
  const T = __game.race().track, i = T.N - 12, a = T.P[i], c = T.P[(i + 3) % T.N];
  __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
});
const seenByB = () => B.evaluate((id) => { const mp = __game.mp(), p = mp.poseOf(id); return p ? { x: Math.round(p[0]), z: Math.round(p[1]), racing: !!__game.raceMode().racing(id) } : null; }, idA);
const RX = JSON.parse(fs.readFileSync(new URL('../src/race/audrurx.json', import.meta.url)));
const RXLINE = (() => { const P = RX.pts, n = P.length, i = ((RX.finish || 0) - 14 + n) % n, a = P[i], c = P[(i + 3) % n]; return { x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }; })();
const MUD = [2726, 3051];             // the Mud Baths' star (src/world/prn/spots.js)
let CIRCUIT = null, RXSPAWN = null;
const ways = {
  async pillCircuit() { await drive(); await A.click('[data-act="track-toome"]'); },
  async pillRx() { await drive(); await A.click('[data-act="track-rx"]'); },
  async keyH() { await drive(); await A.keyboard.press('KeyH'); },
  async keyR() { await drive(); await A.keyboard.press('KeyR'); },
  async mapFar() { await drive(); await A.evaluate(([x, z]) => __game.dropAt(x, z), MUD); },
  // (the Audru circuit's star on the big map, as a tap on it does: src/bigmap.js onSpot)
  async mapStar() { await drive(); await A.evaluate(() => { const S = typeof __game.spots === 'function' ? __game.spots() : __game.spots, s = S.find((t) => t.id === 'audru'); return __game.dropAt(s.x, s.z, s); }); },
  async garageDrive() { await garage(); await A.click('#drive'); },
  async carChange() { await garage(); await A.evaluate(() => __game.setCar(__game.car.spec.id === 'impreza' ? 'm3' : 'impreza')); await sleep(900); await A.click('#drive'); },
  async watchB() { await drive(); await A.evaluate((id) => __game.watch().start(id), idB); },
  async jumpB() {
    await ways.watchB();
    await until(A, () => __game.watch().view && !document.querySelector('#watch .jump').classList.contains('off'), 30000);
    await A.keyboard.press('KeyJ');
  },
};
if (ONLY.includes('places') || ONLY.includes('race')) {
  await inParnu();
  await fast();
  await A.click('[data-act="track-toome"]'); await settle(A);
  CIRCUIT = await A.evaluate(() => [__game.car.x, __game.car.z]);
  await A.click('[data-act="track-rx"]'); await settle(A);
  RXSPAWN = await A.evaluate(() => [__game.car.x, __game.car.z]);
  await B.click('[data-act="track-toome"]'); await settle(B);
}
if (ONLY.includes('places')) {
  console.log('\nEVERY PLACE AT AUDRU BY EVERY WAY OUT');
  const setup = {
    async free() { await drive(); await A.evaluate(() => __game.watch()?.stop()); await A.click('[data-act="track-toome"]'); await settle(A); },
    // a lap of the circuit running: over its line at speed
    async lap() { await setup.free(); await before(A); await settle(A, 500); await quick(true); await A.keyboard.down('ArrowUp'); const ok = await until(A, () => __game.race().running, 60000); await sleep(1500); await A.keyboard.up('ArrowUp'); await quick(false); return ok; },
    // a lap of the rallycross running: put some metres before its red line, facing along the course, and over it
    async rxLap() {
      await setup.free(); await A.click('[data-act="track-rx"]'); await settle(A, 800);
      await A.evaluate((pose) => __game.place(pose), RXLINE);
      await settle(A, 400);
      await quick(true);
      await A.keyboard.down('ArrowUp'); const run = await until(A, () => __game.rx.running, 25000); await sleep(1200); await A.keyboard.up('ArrowUp');
      await quick(false);
      return run;
    },
    async garage() { await setup.free(); await garage(); return true; },
    async watch() { await setup.free(); await A.evaluate((id) => __game.watch().start(id), idB); const ok = await until(A, () => __game.watch().active, 8000); await sleep(1500); return ok; },
  };
  for (const s of Object.keys(setup)) {
    for (const w of Object.keys(ways)) {
      if ((arg.from && !arg.from.split(',').includes(s)) || (arg.by && !arg.by.split(',').includes(w))) continue;
      const e0 = A.errs.length, name = `${s} > ${w}`;
      if ((await setup[s]()) === false) { check(`${name}: the place was reached`, false, tell(await A.evaluate(snap))); continue; }
      const car0 = await A.evaluate(() => __game.car.spec.id);
      await ways[w]();
      await settle(A, 1800);
      const a = await A.evaluate(snap);
      let seen = null;
      for (let t0 = Date.now(); Date.now() - t0 < 8000; await sleep(400)) { seen = await seenByB(); if (seen && (a.watch || Math.hypot(seen.x - a.x, seen.z - a.z) <= 40) && !seen.racing) break; }
      const bad = [];
      if (a.city !== 'parnu') bad.push(`in ${a.city}`);
      if (a.mode !== 'drive') bad.push('not driving');
      if (a.lap && a.rx) bad.push('a circuit lap and a rallycross lap at once');
      if (a.watch && w !== 'watchB') bad.push('still watching');
      if (a.stage !== 'idle' || a.drag !== 'off' || a.velo) bad.push('a stage, a strip or a velodrome in Pärnu');
      // (the rallycross button puts gravel tyres on, the circuit's road tyres: Martin 8 Dec 2026)
      if (w === 'pillRx' ? a.tyres !== 'gravel' : w === 'pillCircuit' && a.tyres !== 'road') bad.push(`${a.tyres} tyres`);
      if (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid')) bad.push('race marks with no race');
      if (!a.watch && a.cam > 60) bad.push(`camera ${a.cam} m from the car`);
      // (a lap goes when the car is put elsewhere; the garage's DRIVE at the same place and a look at somebody leave it)
      // (R is a short hop back: the circuit's lap keeps running by design, race.hopped; the rallycross lap ends)
      const put = ['pillCircuit', 'pillRx', 'mapFar', 'mapStar', 'jumpB', 'keyH'].includes(w);
      if ((put && (a.lap || a.rx)) || (w === 'keyR' && a.rx)) bad.push('a lap still running after the car was put elsewhere');
      if ((w === 'pillCircuit' || w === 'mapStar') && !near(a, CIRCUIT, 40)) bad.push('not at the circuit\'s spot');
      if (w === 'pillRx' && !near(a, RXSPAWN, 6)) bad.push('not on the rallycross line');
      if (w === 'pillRx' && !a.shown.includes('rxlap')) bad.push('the rallycross clock is not up');
      if (w === 'mapFar' && !near(a, MUD, 60)) bad.push('not where the map put it');
      if (w === 'keyH' && !(near(a, HOME, 30) || near(a, RXSPAWN, 6) || near(a, CIRCUIT, 40))) bad.push('H: not at a start');
      if (w === 'carChange' && a.car === car0) bad.push('same car');
      if (w === 'watchB' && !a.watch) bad.push('not watching');
      if (!seen) bad.push('the other player does not see us');
      else {
        if (seen.racing) bad.push('the other player has us racing');
        if (!a.watch && Math.hypot(seen.x - a.x, seen.z - a.z) > 40) bad.push(`the other player has us elsewhere (${seen.x},${seen.z})`);
      }
      if (a.mode === 'drive' && !a.watch) { const m = await moves(); if (m < 3) bad.push(`the car does not move (${m.toFixed(1)} m)`); }
      if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
      check(name, !bad.length, `${bad.join('; ')} :: ${tell(a)}`);
    }
  }
  await setup.free();
}

// ---------------------------------------------------------------- 5. out of a race in Pärnu at each of its parts
if (ONLY.includes('race')) {
  console.log('\nOUT OF A RACE IN PÄRNU');
  const leaves = ['pillCircuit', 'pillRx', 'keyH', 'mapFar', 'mapStar'];
  for (const ph of ['count', 'grid', 'race']) {
    for (const w of ['pillCircuit', 'pillRx', 'keyH', 'keyR', 'mapFar', 'garageDrive', 'carChange', 'watchB', 'jumpB']) {
      if ((arg.from && !arg.from.split(',').includes(ph)) || (arg.by && !arg.by.split(',').includes(w))) continue;
      const e0 = A.errs.length, name = `race ${ph} > ${w}`;
      await endRace();
      if (!(await toPhase(ph))) { check(`${name}: the race began`, false, await phase(A)); continue; }
      const st0 = await A.evaluate(snap);
      await ways[w]();
      await settle(A, 2500);
      const a = await A.evaluate(snap), mine = await raceOf(A, idA), theirs = await raceOf(B, idA);
      const out = mine !== 'in', bad = [];
      if (mine !== theirs) bad.push(`we say ${mine}, the other player says ${theirs}`);
      if (leaves.includes(w) && !out) bad.push('still in the race');
      if (out && (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid'))) bad.push('out of the race with its marks on');
      if (out && a.gridHold) bad.push('held on the grid');
      if (w === 'pillRx' && !near(a, RXSPAWN, 6)) bad.push(`not on the rallycross line (${st0.race.ghost ? 'racing' : 'held'} before)`);
      // (the list of the race left stays open on a computer, at the left, as at Tallinn's velodrome: only a stage run or the strip tucks it away)
      if (a.watch) bad.push('watching');
      if (out && a.mode === 'drive') { const m = await moves(); if (m < 3) bad.push(`the car does not move (${m.toFixed(1)} m)`); }
      if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
      check(name, !bad.length, `${bad.join('; ')} :: ${mine} :: ${tell(a)}`);
    }
  }
  await endRace();
  // a race driven to the green by both: the list, the places, the start on the circuit's grid
  if (await toPhase('race')) {
    const s = await A.evaluate(() => { const r = __game.raceMode().view(); return { racers: r.racers.length, laps: r.laps, track: r.trk || null, list: !!document.querySelector('#rlist')?.offsetParent, x: __game.car.x, z: __game.car.z }; });
    check('a race in Pärnu: both on the list, on the Audru circuit', s.racers === 2 && !s.track, JSON.stringify(s));
  } else check('a race in Pärnu ran to its green', false);
  await endRace();
  // a racer who stood at the rallycross on its gravel tyres: the circuit's road tyres on the grid (as from Majoraadi to Toomemägi)
  if (await toPhase('grid', true)) {
    await until(A, () => __game.car.tyres === 'road', 6000);
    const a = await A.evaluate(snap);
    check('a racer called from the rallycross is on the grid on road tyres', a.tyres === 'road' && !!a.race.pin, tell(a));
  } else { const a = await A.evaluate(snap); check('a race with one racer at the rallycross reached its grid', false, tell(a)); }
  await endRace();
}

// ---------------------------------------------------------------- 6. LAP TIMES and the online list with three cities
if (ONLY.includes('board')) {
  console.log('\nLAP TIMES AND THE ONLINE LIST');
  await inParnu();
  const e0 = A.errs.length;
  await A.keyboard.press('KeyL'); await sleep(2000);
  let s = await A.evaluate(() => ({ tabs: [...document.querySelectorAll('.bcity [data-bcity]')].map((x) => `${x.dataset.bcity}${x.classList.contains('on') ? '*' : ''}`), text: (document.querySelector('#board')?.innerText || '').replace(/\s+/g, ' ').slice(0, 300) }));
  check('LAP TIMES in Pärnu: three tabs, Pärnu\'s lit, the Audru circuit', s.tabs.join() === 'tartu,tallinn,parnu*' && /AUDRU/i.test(s.text), `${s.tabs} :: ${s.text}`);
  for (const c of ['tartu', 'tallinn', 'parnu']) {
    await A.click(`.bcity [data-bcity="${c}"]`); await sleep(2500);
    s = await A.evaluate(() => ({ on: document.querySelector('.bcity .on')?.dataset.bcity, text: (document.querySelector('#board')?.innerText || '').replace(/\s+/g, ' ').slice(0, 500), tracks: [...document.querySelectorAll('#board .btabs:not(.bcity) .btab')].map((x) => x.textContent.trim()) }));
    const word = { tartu: /TOOMEMÄGI/i, tallinn: /PIRITA/i, parnu: /AUDRU/i }[c];
    check(`LAP TIMES in Pärnu, ${c}'s tab: its own tracks`, s.on === c && word.test(s.text) && (c === 'parnu' || !/AUDRU/i.test(s.tracks.join(' '))), `${s.tracks.join(' | ')} :: ${s.text.slice(0, 160)}`);
  }
  await A.keyboard.press('Escape'); await sleep(500);
  // the online list's line of the three cities, and the city buttons' counts
  await until(A, () => /\(\d+\)/.test(document.querySelector('#trackpills [data-city="tartu"]')?.textContent || ''), 45000);
  s = await A.evaluate(() => ({ pills: [...document.querySelectorAll('#trackpills button.city')].map((x) => x.innerText.replace(/\s+/g, ' ')), list: document.querySelector('#hud').innerText.replace(/\s+/g, ' ') }));
  check('the city buttons in Pärnu carry the other two cities\' counts', s.pills.length === 2 && /TARTU \(0\)/.test(s.pills[0]) && /TALLINN \(0\)/.test(s.pills[1]), JSON.stringify(s.pills));
  check('the online list counts Pärnu\'s two, and names the other cities', /2 ONLINE/i.test(s.list) && /2 PÄRNU/i.test(s.list) && /0 TARTU/i.test(s.list) && /0 TLN/i.test(s.list), s.list.slice(0, 300));
  // the same name twice in Pärnu's room: the second drives numbered
  const C = await open('HelperB', 'w201', `${Q}&city=parnu`);
  await sleep(3000);
  const names = (await roomOf('parnu')).players.map((p) => p.name).sort();
  check('the same name twice in Pärnu: the second is numbered', names.includes('HelperB') && names.includes('HelperB2'), names.join());
  await C.context().close();
  check('LAP TIMES and the online list: no page errors', A.errs.length === e0, A.errs.slice(e0).join(' | '));
}

// ---------------------------------------------------------------- 7. a lap sent to Pärnu's own room
if (ONLY.includes('lap')) {
  console.log('\nA LAP TO PÄRNU\'S ROOM');
  await inParnu();
  await A.click('[data-act="track-toome"]'); await settle(A);
  const T = JSON.parse(fs.readFileSync(new URL('../src/race/audru.json', import.meta.url))).pts, N = T.length;
  const lapPath = []; for (let k = N - 30; k < N + N + 40; k++) lapPath.push(T[k % N]);
  // (made up: the server refuses its timing, but it must be Pärnu's room that answers, judging the Audru circuit)
  const n = await A.evaluate(({ path }) => {
    const f0 = window.fetch; window.__lapRes = [];
    window.fetch = async (u, o) => { const r = await f0(u, o); if (String(u).includes('/api/lap')) window.__lapRes.push(`${u} ${r.status} ${(await r.clone().text().catch(() => '')).slice(0, 200)}`); return r; };
    const rc = __game.race(), up = rc.update, n0 = rc.laps.length; rc.update = () => {};
    let time = 1000; for (const [x, z] of path) { time += 0.1; up.call(rc, { x, z, time, vx: 30 }, 'impreza', 'IMPREZA'); }
    rc.update = up; return rc.laps.length - n0;
  }, { path: lapPath });
  await sleep(8000);
  const res = await A.evaluate(() => window.__lapRes);
  check('a lap round the Audru circuit is timed', n === 1, `${n}`);
  check('and goes to Pärnu\'s room', res.some((l) => l.startsWith('/api/lap?city=parnu')), res.join(' | '));
  check('which judges it against the Audru circuit (not another city\'s lap)', res.length && !res.some((l) => /route/.test(l)), res.join(' | '));
  const kept = await A.evaluate(() => ({ prn: JSON.parse(localStorage.getItem('kvissuroam.laps.parnu') || '[]').length, tartu: JSON.parse(localStorage.getItem('kvissuroam.laps') || '[]').length, tln: JSON.parse(localStorage.getItem('kvissuroam.laps.tallinn') || '[]').length }));
  check('the lap is kept under Pärnu\'s own name in the browser', kept.prn >= 1 && kept.tartu === 0 && kept.tln === 0, JSON.stringify(kept));
  const boards = {};
  for (const c of CITIES) { const j = await (await fetch(`${base}/api/board${c === 'tartu' ? '' : `?city=${c}`}`)).json(); boards[c] = (j.laps || []).length; }
  check('no city\'s board took the made-up lap', CITIES.every((c) => boards[c] === 0), JSON.stringify(boards));
}

// ---------------------------------------------------------------- 8. Pärnu kept out of /stats
if (ONLY.includes('stats')) {
  console.log('\nPÄRNU ON /stats');
  // (since Pärnu's launch, 9 Dec 2026: a Pärnu page's bundle is counted as Pärnu's, under ?city=parnu, and never in
  // Tartu's or Tallinn's figures)
  // (the server keeps an answer for a minute, worker/stats.js: each look waits that out, or it would read the one before)
  const look = async (c) => { const j = await (await fetch(`${base}/api/stats?days=1${c ? `&city=${c}` : ''}`)).json(); return { drive: j.total?.drive || 0, sessions: j.total?.sessions || 0 }; };
  const all = async () => Object.fromEntries(await Promise.all([['parnu', 'parnu'], ['tartu', 'tartu'], ['tallinn', 'tallinn']].map(async ([k, c]) => [k, await look(c)])));
  // (?stats=1: off the live site a page keeps its stats to itself, src/stats.js)
  const p = await open('StatsGuest', 'w201', `${Q}&city=parnu&stats=1`);
  const bodies = [];
  p.on('request', (r) => { if (r.method() === 'POST' && new URL(r.url()).pathname === '/api/stats') bodies.push(r.postData() || ''); });
  await p.keyboard.down('ArrowUp'); await sleep(6000); await p.keyboard.up('ArrowUp');
  const s0 = await all();
  await p.evaluate(() => { Object.defineProperty(document, 'hidden', { get: () => true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
  await sleep(62000);
  const s1 = await all();
  const sent = bodies.map((t) => { try { return JSON.parse(t); } catch { return null; } }).filter(Boolean);
  check('a Pärnu page\'s stats bundle names Pärnu', sent.length > 0 && sent.every((x) => x.city === 'parnu'), `${sent.length} sent: ${sent.map((x) => x.city)}`);
  check('Pärnu\'s driving is counted as Pärnu\'s', s1.parnu.drive > s0.parnu.drive, `${JSON.stringify(s0.parnu)} -> ${JSON.stringify(s1.parnu)}`);
  check('and not in Tartu\'s or Tallinn\'s', s1.tartu.drive === s0.tartu.drive && s1.tallinn.drive === s0.tallinn.drive, `${JSON.stringify(s0)} -> ${JSON.stringify(s1)}`);
  await p.context().close();
}

const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length} of ${results.length} passed${failed.length ? `, ${failed.length} FAILED` : ''}`);
await b.close();
if (dev) try { process.kill(-dev.pid); } catch { /* gone */ }
process.exit(failed.length ? 1 : 0);
