// Rapla as the fourth city (Martin 12 Dec 2026: the EST1 Karting kart track at Ridaküla first, the town later), behind
// ?rapla=1 until its launch on 19 Dec 2026, ?rapla=0 the off switch since. What a fourth city must not break and what it
// must have: a page with ?rapla=0 knows nothing of Rapla; every other page offers four cities and a Rapla page has its own
// room, its lap judged against the kart track and kept under Rapla's own name, the other three cities' buttons, and its
// stats counted as Rapla's.
//   npm run build, then node tools/rapla-city-test.mjs [port=N] [verbose=1]
//   (starts wrangler dev on 8796 itself, with an empty store; port=N uses one already up; about 5 minutes)
// Run it from a copy nothing edits (git worktree add): wrangler dev builds again when a source file changes.
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const PORT = +(arg.port || 8796), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let dev = null;
if (!arg.port) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/rapla-city-test-${process.pid}`],
    { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok }); console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${detail && (!ok || arg.verbose) ? `  (${detail})` : ''}`); return !!ok; };
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, q, car = null) {
  const ctx = await b.newContext({ viewport: { width: 1200, height: 700 } });
  const p = await ctx.newPage();
  p.errs = []; p.reqs = []; p.posts = [];
  p.on('pageerror', (e) => p.errs.push(String(e.message).slice(0, 300)));
  p.on('request', (r) => { const u = new URL(r.url()); if (u.pathname.startsWith('/api/')) { p.reqs.push(`${r.method()} ${u.pathname}${u.search}`); if (r.method() === 'POST' && u.pathname === '/api/stats') p.posts.push(r.postData() || ''); } });
  await p.addInitScript((n) => { if (!localStorage.getItem('kvissuroam.name')) localStorage.setItem('kvissuroam.name', n); }, name);
  await p.goto(`${base}/${q.replace('?', '?fin=0&')}`,   // (fin=0: the four cities this test is about, since Finland's launch, 26 Dec 2026)
    { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  if (car) {
    await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
    await sleep(3000);
  }
  return p;
}
const cities = (p) => p.evaluate(() => [...document.querySelectorAll('.tcity [data-city]')].map((x) => x.dataset.city).join());
const pills = (p) => p.evaluate(() => [...document.querySelectorAll('#trackpills button.city')].map((x) => x.dataset.city).join());
const roomOf = async (c) => (await (await fetch(`${base}/api/online?now=${Date.now()}${c === 'tartu' ? '' : `&city=${c}`}`)).json());

// ---- 1. the off switch: a page of three cities as before the launch
console.log('\nTHE FLAG OFF (?rapla=0)');
let p = await open('PlainRapla', '?rapla=0&q=low&trees=old');
check('a plain page: the garage offers Tartu, Tallinn and Pärnu', (await cities(p)) === 'tartu,tallinn,parnu', await cities(p));
check('a plain page: no word of Rapla in the garage', !/RAPLA/i.test(await p.evaluate(() => document.querySelector('#menu').innerText)));
check('a plain page: nothing asked of Rapla\'s room', !p.reqs.some((q) => /rapla/.test(q)), p.reqs.filter((q) => /rapla/.test(q)).join(' '));
check('a plain page: no page errors', !p.errs.length, p.errs.join(' | '));
await p.context().close();
p = await open('PlainRapla2', '?rapla=0&city=rapla&q=low&trees=old');
check('?city=rapla with ?rapla=0 opens Tartu', await p.evaluate(() => !document.body.classList.contains('rpl') && !document.body.classList.contains('tln') && !document.body.classList.contains('prn')));
await p.context().close();

// ---- 2. the flag on, from Tartu: four cities, a RAPLA button while driving
console.log('\nLIVE, IN TARTU');
p = await open('TartuRapla', '?q=low&trees=old', 'w201');
check('a plain page\'s garage offers four cities', (await cities(p)) === 'tartu,tallinn,parnu,rapla', await cities(p));
check('and the driving screen has a RAPLA city button', (await pills(p)).split(',').includes('rapla'), await pills(p));
check('Tartu: no page errors', !p.errs.length, p.errs.join(' | '));
await p.context().close();

// ---- 3. a Rapla page
console.log('\nA RAPLA PAGE');
p = await open('RaplaA', '?city=rapla&q=low&trees=old&stats=1', 'w201');
const s = await p.evaluate(() => ({ rpl: document.body.classList.contains('rpl'), track: __game.race().track.P.length, lapName: document.querySelector('#trackpills [data-act="track-toome"]')?.innerText || '', online: __game.mp().online }));
check('the page is Rapla\'s', s.rpl, JSON.stringify(s));
check('its lap is the kart track (512 points, 1 km)', s.track === 512, `${s.track}`);
// (Martin 14 Dec 2026: "lets kall the mnain circuit just KART and the graverl one SUPERMOTO")
check('its track buttons say KART and SUPERMOTO', /^KART$/.test(s.lapName.trim()) && /SUPERMOTO/.test(await p.evaluate(() => document.querySelector('#trackpills [data-act="track-rx"]')?.textContent || '')), s.lapName);
check('its city buttons are the other three', (await pills(p)) === 'tartu,tallinn,parnu', await pills(p));
check('it gets its lap ticket from Rapla\'s room', p.reqs.some((q) => q === 'GET /api/ticket?city=rapla'), p.reqs.filter((q) => /ticket/.test(q)).join(' '));
let r = await roomOf('rapla');
for (let t0 = Date.now(); r.total !== 1 && Date.now() - t0 < 15000; await sleep(1000)) r = await roomOf('rapla');
check('it is online in Rapla\'s own room', r.total === 1 && r.players.some((x) => x.name === 'RaplaA'), JSON.stringify(r.players));
check('and in no other city\'s', (await roomOf('tartu')).total === 0 && (await roomOf('tallinn')).total === 0 && (await roomOf('parnu')).total === 0);
// a made-up lap: the server refuses its timing, but it must be Rapla's room that answers, judging the kart track
const T = JSON.parse(fs.readFileSync(new URL('../src/race/rapla.json', import.meta.url))).pts, N = T.length;
const lapPath = []; for (let k = N - 30; k < N + N + 40; k++) lapPath.push(T[k % N]);
const n = await p.evaluate(({ path }) => {
  const f0 = window.fetch; window.__lapRes = [];
  window.fetch = async (u, o) => { const res = await f0(u, o); if (String(u).includes('/api/lap')) window.__lapRes.push(`${u} ${res.status} ${(await res.clone().text().catch(() => '')).slice(0, 200)}`); return res; };
  const rc = __game.race(), up = rc.update, n0 = rc.laps.length; rc.update = () => {};
  let time = 1000; for (const [x, z] of path) { time += 0.1; up.call(rc, { x, z, time, vx: 20 }, 'w201', '190E'); }
  rc.update = up; return rc.laps.length - n0;
}, { path: lapPath });
await sleep(8000);
const res = await p.evaluate(() => window.__lapRes);
check('a lap round the kart track is timed', n === 1, `${n}`);
check('and goes to Rapla\'s room', res.some((l) => l.startsWith('/api/lap?city=rapla')), res.join(' | '));
check('which judges it against the kart track (not another city\'s lap)', res.length && !res.some((l) => /route/.test(l)), res.join(' | '));
const kept = await p.evaluate(() => Object.fromEntries(['', '.tallinn', '.parnu', '.rapla'].map((k) => [k || 'tartu', JSON.parse(localStorage.getItem('kvissuroam.laps' + k) || '[]').length])));
check('the lap is kept under Rapla\'s own name in the browser', kept['.rapla'] >= 1 && kept.tartu === 0 && kept['.tallinn'] === 0 && kept['.parnu'] === 0, JSON.stringify(kept));
const boards = {};
for (const c of ['tartu', 'tallinn', 'parnu', 'rapla']) { const j = await (await fetch(`${base}/api/board${c === 'tartu' ? '' : `?city=${c}`}`)).json(); boards[c] = (j.laps || []).length; }
check('no city\'s board took the made-up lap', Object.values(boards).every((v) => v === 0), JSON.stringify(boards));
// the track's dressing built, and its tyres there to be hit
const k = await p.evaluate(() => ({ stacks: (__game.world.tyreStacks || []).reduce((a, t) => a + t.pts.length / 3, 0) + (__game.world.tyreWalls || []).reduce((a, w) => a + w.n, 0) }));
check('the kart track\'s tyres are there for the car to meet', k.stacks > 100, JSON.stringify(k));
// stats counted as Rapla's since its launch (19 Dec 2026)
await p.evaluate(() => { Object.defineProperty(document, 'hidden', { get: () => true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
await sleep(3000);
check('a Rapla page sends its stats as Rapla\'s', p.posts.length > 0 && p.posts.every((x) => /"city":"rapla"/.test(x)), `${p.posts.length} sent`);
check('a Rapla page: no page errors', !p.errs.length, p.errs.join(' | '));
await p.context().close();

// ---- 4. the trips: the city button while driving, the garage's toggle and DRIVE, and back
console.log('\nTRIPS TO RAPLA AND BACK');
const where = () => (document.body.classList.contains('rpl') ? 'rapla' : document.body.classList.contains('prn') ? 'parnu' : document.body.classList.contains('tln') ? 'tallinn' : 'tartu');
const arrived = async (pg, city) => {
  for (let t0 = Date.now(); Date.now() - t0 < 240000; await sleep(300)) {
    try {
      if (await pg.evaluate(`window.__game?.race?.() && __game.mode === 'drive' && !__game.flying && __game.mp().online && (${where})() === '${city}'`)) {
        // (the arrival's fade and GETTING READY over, as a player waits them out: keys do nothing under them)
        await pg.waitForFunction(() => !document.querySelector('#ghost, #cityfade') && !document.querySelector('#getready')?.classList.contains('show') && __game.world.ready(__game.car.x, __game.car.z), null, { timeout: 90000 }).catch(() => {});
        await sleep(3000); return true;
      }
    } catch { /* the page is changing */ }
  }
  return false;
};
const garage = async (pg) => {
  for (let k = 0; k < 5 && (await pg.evaluate(() => __game.mode)) !== 'menu'; k++) { await pg.keyboard.press('KeyG'); await pg.waitForFunction(() => __game.mode === 'menu', null, { timeout: 5000 }).catch(() => {}); }
  await sleep(800);
  return (await pg.evaluate(() => __game.mode)) === 'menu';
};
const onLap = (pg) => pg.evaluate(() => { const c = __game.car; let d = 1e9; for (const q of __game.race().track.P) d = Math.min(d, Math.hypot(q[0] - c.x, q[1] - c.z)); return { url: location.search, d: Math.round(d), kept: localStorage.getItem('kvissuroam.city'), points: __game.race().track.P.length }; });
p = await open('Tripper', '?q=low&trees=old', 'w201');
await p.click('[data-act="city"][data-city="rapla"]');
check('the RAPLA button takes a Tartu driver to Rapla, driving, online', await arrived(p, 'rapla'), await p.evaluate(() => `${location.search} ${window.__game?.mode} ${document.body.className}`).catch(() => 'page gone'));
let t = await onLap(p);
check('the car stands on the kart track, the browser remembers Rapla', t.points === 512 && t.d < 8 && t.kept === 'rapla', JSON.stringify(t));
r = await roomOf('rapla');
for (let t0 = Date.now(); r.total !== 1 && Date.now() - t0 < 15000; await sleep(1000)) r = await roomOf('rapla');
check('and is in Rapla\'s room, gone from Tartu\'s', r.total === 1 && (await roomOf('tartu')).total === 0, `${r.total}`);
// the garage: Rapla's card, then DRIVE with Pärnu picked
check('G opens the garage', await garage(p));
let g = await p.evaluate(() => ({ on: document.querySelector('.tcity .on')?.dataset.city, cards: [...document.querySelectorAll('#trackpick .tcard')].map((x) => `${x.dataset.track}:${x.querySelector('.nm').innerText.replace(/\s+/g, ' ')}`).join() }));
check('Rapla\'s garage shows Rapla picked and its two cards, KART and SUPERMOTO', g.on === 'rapla' && /toome:RAPLA KART,rx:RAPLA SUPERMOTO/.test(g.cards), JSON.stringify(g));
await p.click('.tcity [data-city="parnu"]'); await sleep(1200);
g = await p.evaluate(() => ({ cards: [...document.querySelectorAll('#trackpick .tcard')].map((x) => x.dataset.track).join(), away: __game.board().away?.city || null }));
check('picking Pärnu there shows Pärnu\'s tracks', g.cards === 'toome,rx' && g.away === 'parnu', JSON.stringify(g));
await p.click('#drive');
check('and DRIVE goes to Pärnu', await arrived(p, 'parnu'), await p.evaluate(() => `${location.search} ${document.body.className}`).catch(() => 'page gone'));
check('Pärnu\'s driving screen has the other three cities\' buttons', (await pills(p)) === 'tartu,tallinn,rapla', await pills(p));
await p.click('[data-act="city"][data-city="rapla"]');
check('the RAPLA button takes a Pärnu driver to Rapla', await arrived(p, 'rapla'));
// from Tartu's garage: Rapla picked in the toggle, DRIVE
await p.click('[data-act="city"][data-city="tartu"]');
check('the TARTU button takes a Rapla driver to Tartu', await arrived(p, 'tartu'));
t = await p.evaluate(() => ({ url: location.search, points: __game.race().track.P.length }));
check('Tartu again: its own lap', t.points !== 512, JSON.stringify(t));
check('G opens Tartu\'s garage', await garage(p));
await p.click('.tcity [data-city="rapla"]'); await sleep(1200);
g = await p.evaluate(() => ({ cards: [...document.querySelectorAll('#trackpick .tcard')].map((x) => `${x.dataset.track}:${x.querySelector('.nm').innerText.replace(/\s+/g, ' ')}`).join(), away: __game.board().away?.city || null, bg: getComputedStyle(document.querySelector('#menu')).backgroundImage.slice(-40), body: document.body.className }));
check('Tartu\'s garage with Rapla picked shows Rapla\'s two cards', /toome:RAPLA KART,rx:RAPLA SUPERMOTO/.test(g.cards) && g.away === 'rapla', JSON.stringify(g));
await p.click('#drive');
check('and DRIVE goes to Rapla', await arrived(p, 'rapla'));
t = await onLap(p);
check('onto the kart track', t.points === 512 && t.d < 8, JSON.stringify(t));
// every way into Rapla starts at its one spot before KART's last corner (Martin 19 Dec 2026; src/world/rpl/home.js), a
// spare spot behind it when it is taken
const atHome = () => p.evaluate(() => Math.hypot(__game.car.x - 17.85, __game.car.z - 30.9));
let dh = await atHome();
check('at Rapla\'s one spot before KART\'s last corner', dh < 40, `${dh.toFixed(1)} m from it`);
// the SUPERMOTO card (14 Dec 2026): picked in Rapla's garage, DRIVE puts the car at that spot (on the lap's bridge until
// 17 Dec), on gravel tyres; picked from Tartu's garage, the same after the trip; the KART button to that spot too
check('G opens Rapla\'s garage', await garage(p));
await p.click('#trackpick .tcard[data-track="rx"]'); await sleep(600);
await p.click('#drive');
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 60000 }).catch(() => {});
await sleep(2500);
let sm = await p.evaluate(() => ({ d: Math.hypot(__game.car.x - 17.85, __game.car.z - 30.9), up: __game.car.y - __game.world.heightAt(__game.car.x, __game.car.z), tyres: __game.tyres, panel: document.querySelector('#rxlap .lg')?.textContent, shown: !document.querySelector('#rxlap').classList.contains('hidden') }));
check('DRIVE with SUPERMOTO picked: at Rapla\'s one spot, gravel tyres', sm.d < 40 && sm.tyres === 'gravel', JSON.stringify(sm));
await p.click('[data-act="city"][data-city="tartu"]');
check('to Tartu again', await arrived(p, 'tartu'));
check('G opens Tartu\'s garage', await garage(p));
await p.click('.tcity [data-city="rapla"]'); await sleep(1200);
await p.click('#trackpick .tcard[data-track="rx"]'); await sleep(600);
await p.click('#drive');
check('DRIVE from Tartu with Rapla\'s SUPERMOTO picked goes to Rapla', await arrived(p, 'rapla'));
await sleep(3000);
sm = await p.evaluate(() => ({ d: Math.hypot(__game.car.x - 17.85, __game.car.z - 30.9), tyres: __game.tyres }));
check('and puts the car at Rapla\'s one spot', sm.d < 40 && sm.tyres === 'gravel', JSON.stringify(sm));
await p.click('[data-act="track-toome"]'); await sleep(2000);
t = await onLap(p);
check('the KART button: back on the kart track', t.points === 512 && t.d < 8, JSON.stringify(t));
check('the trips: no page errors', !p.errs.length, p.errs.join(' | '));
await p.context().close();

const failed = results.filter((x) => !x.ok);
console.log(`\n${results.length - failed.length} of ${results.length} passed${failed.length ? `, ${failed.length} FAILED` : ''}`);
await b.close();
if (dev) try { process.kill(-dev.pid); } catch { /* gone */ }
process.exit(failed.length ? 1 : 0);
