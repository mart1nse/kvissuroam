// Finland's two cities among the others (live since 26 Dec 2026): on the built game's own server, each of the six cities' pages plays in its
// own room and tells /stats its own name, the driving screen's row goes from one country's city to another's and back, nothing says Riga
// without its key, and ?fin=0 is the page of four cities.
//   npm run build, then node --import ./tools/draw-nothing.mjs tools/finland-city-test.mjs [port=<a running wrangler dev>]     (some 3 minutes)
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const given = (process.argv.find((a) => a.startsWith('port=')) || '').slice(5), PORT = given || '8796', base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let dev = null, bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
if (!given) dev = spawn('npx', ['wrangler', 'dev', '--port', PORT, '--inspector-port', '9796', '--persist-to', `/tmp/finland-test-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
for (let t0 = Date.now(); ; await sleep(1000)) {
  if (await fetch(`${base}/api/online`).then((r) => r.ok, () => false)) break;
  if (Date.now() - t0 > 120000) throw new Error('wrangler dev did not start');
}
// (each city's mark on body; Tartu has none)
const CLASS = { tartu: '', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', hameenlinna: 'hml', helsinki: 'hel' }, ALL = Object.keys(CLASS);
const b = await chromium.launch();
const open = async (q, name) => {
  const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  p.errs = []; p.posts = [];
  p.on('pageerror', (e) => p.errs.push(e.message));
  p.on('request', (r) => { if (r.method() === 'POST' && r.url().includes('/api/stats')) p.posts.push(r.postData() || ''); });
  await p.addInitScript(() => { window.isIt = (c) => (c ? document.body.classList.contains(c) : !['tln', 'prn', 'rpl', 'hml', 'hel', 'riga'].some((k) => document.body.classList.contains(k))); });
  await p.addInitScript((n) => localStorage.getItem('kvissuroam.name') || localStorage.setItem('kvissuroam.name', n), name);
  await p.goto(`${base}/?q=low&trees=old&stats=1${q}`, { timeout: 120000 });
  return p;
};
const drives = async (p, city) => {
  await p.waitForFunction(() => window.__game?.race?.() && document.querySelector('#loading').classList.contains('hidden'), null, { timeout: 150000 });
  if (await p.evaluate(() => __game.mode === 'menu')) await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 120000 });
  return p.evaluate(() => document.body.className);
};
const room = async (c) => (await (await fetch(`${base}/api/online${c === 'tartu' ? '' : `?city=${c}`}`)).json()).players.map((p) => p.name);
const one = async (city) => {
  const name = `In ${city}`, p = await open(city === 'tartu' ? '' : `&city=${city}`, name), cls = await drives(p, city);
  let who = [];
  for (let t = Date.now(); !who.includes(name) && Date.now() - t < 15000; await sleep(1000)) who = await room(city);
  check(`${city}: its page, its room`, who.includes(name) && (city === 'tartu' || cls.split(' ').includes(CLASS[city])), `${who} · ${cls}`);
  for (const c of ALL) if (c !== city && (await room(c)).includes(name)) check(`${city}: nobody of it in ${c}`, false);
  const said = await p.evaluate(() => document.body.innerText);
  check(`${city}: no word of Riga`, !/r[iī]ga\b|latvia|bikernieki/i.test(said));
  check(`${city}: no page errors`, !p.errs.length, p.errs.join(' | ').slice(0, 300));
  return p;
};
// (only=row: the way between the cities alone)
const row = process.argv.includes('only=row'), lead = {};
if (row) { lead.tartu = await open('', 'In tartu'); await drives(lead.tartu, 'tartu'); }
else for (const pair of [['tartu', 'helsinki'], ['tallinn', 'hameenlinna'], ['parnu', 'rapla']]) {
  await Promise.all(pair.map(async (c) => { lead[c] = await one(c); if (c !== 'tartu') await lead[c].context().close(); }));
}
// from Tartu over the flag to Helsinki, and back
const p = lead.tartu;
const pick = (city) => p.evaluate((c) => { const all = [...document.querySelectorAll('[data-city]')].filter((e) => e.offsetParent && !e.closest('#menu')); const t = all.find((e) => e.dataset.city === c); t?.click(); return t ? 'pressed' : all.map((e) => e.dataset.city).join(); }, city);
const flag = (land) => p.evaluate((l) => { const t = [...document.querySelectorAll('[data-land], [data-country]')].find((e) => e.offsetParent && !e.closest('#menu') && (e.dataset.land || e.dataset.country) === l); t?.click(); return !!t; }, land);
for (const [land, city] of [['fi', 'helsinki'], ['fi', 'hameenlinna'], ['ee', 'tartu']]) {
  // (the driving screen comes when DRIVE's own bar is done)
  await p.waitForFunction(() => !document.body.classList.contains('drivego') && document.querySelector('#trackpills .crow')?.offsetParent, null, { timeout: 60000 }).catch(() => {});
  let r = await pick(city);
  if (r !== 'pressed') { await flag(land); await sleep(400); r = await pick(city); }
  // (a second press where the first only asks)
  await sleep(700); if (await p.evaluate((c) => (window.__game ? !isIt(c) : false), CLASS[city]).catch(() => false)) await pick(city).catch(() => {});
  const got = await p.waitForFunction((c) => window.__game?.race?.() && isIt(c) && __game.mode === 'drive' && __game.mp().online, CLASS[city], { timeout: 90000 }).then(() => true, () => false);
  check(`the driving screen goes to ${city}`, got, `${r} ${await p.evaluate(() => `${location.search} ${document.body.className}`)}`);
}
await p.context().close();
{
  const q = await open('&fin=0&city=helsinki', 'Off'); await drives(q, 'tartu');
  check('?fin=0: Tartu, and no Finland', await q.evaluate(() => !document.body.classList.contains('hel') && !/helsinki|hämeenlinna/i.test(document.body.innerText)));
  await q.context().close();
}
await b.close();
if (dev) try { process.kill(-dev.pid); } catch { /* gone already */ }
console.log(bad ? `\n${bad} wrong` : '\nall ok');
process.exit(bad ? 1 : 0);
