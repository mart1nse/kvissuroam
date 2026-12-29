// A new outright record in the other city, shown here (Martin 1 Dec 2026: "TALLINN · Velodrome record 0:15.462 by
// ElvaJonn", no GO button): src/recnote.js, from the other room's /api/online `rec` (worker/index.js outright), the
// answer the city button's count already comes from (no new request). Quiet while the player is on a clock of their
// own; a record older than 15 minutes or already seen here is not shown. Not with ?tln=0 (Tallinn open to all since #1267).
// Needs the dev server: npx vite --port 5198, then node tools/record-note-test.mjs [port=5198] [out=dir]
// No game server: the page's WebSocket is a fake lobby, the other room's /api/online a made-up answer.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const ago = (min) => new Date(Date.now() - min * 60000).toISOString();
let rec = {};
// (recOf: with three cities, ?audru=1, each other room its own records; a city it does not name answers `rec`)
let recOf = null;
const answer = (city = '') => ({ now: Date.now(), total: 1, here: 1, drv: 1, at: { drv: 1 }, waiting: 0, queue: 0, cap: 100, players: [{ name: 'kose', car: 'm3', drv: true, at: 'drv' }], more: 0, race: null, rec: recOf?.[city] || rec });

const only = arg('only', '');           // (only=race: that part alone)
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(ctx, query) {
  const p = await (await browser.newContext(ctx)).newPage();
  p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
  const asked = [];
  await p.route('**/api/online*', (r) => { asked.push(r.request().url()); return r.fulfill({ json: answer(new URL(r.request().url()).searchParams.get('city') || 'tartu') }); });
  await p.addInitScript(() => {
    try { localStorage.setItem('kvissuroam.name', 'tester'); localStorage.removeItem('kvissuroam.city'); } catch {}
    class FakeWS {
      constructor() { this.readyState = 0; setTimeout(() => { this.readyState = 1; this.onopen?.(); this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players: [] }) }); }, 300); }
      send() {}
      close() { this.readyState = 3; }
    }
    window.WebSocket = FakeWS;
  });
  await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1&fin=0${query}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.waitForTimeout(3000);
  return { p, asked };
}
// the other room asked now (as the city button's count is, every 30 s), then two of the page's 2 s looks
const ask = async (p) => { await p.evaluate(() => __game.board().askOnline(true)); await p.waitForTimeout(4600); };
const pill = (p) => p.evaluate(() => { const e = document.querySelector('#recnote'); if (!e) return { on: false, t: '' }; const r = e.getBoundingClientRect(); return { on: e.classList.contains('on'), t: e.textContent, l: r.left, r: r.right, top: r.top, b: r.bottom, w: innerWidth, sw: e.scrollWidth, cw: e.clientWidth }; });
const shot = async (p, name) => { if (out) await p.screenshot({ path: `${out}/${name}.png` }); };

// ---- ?tln=0: nothing asked, nothing shown
if (only !== 'race') {
  rec = { lap: { ms: 61234, name: 'Fresh', car: 'f40', at: ago(1) } };
  const { p, asked } = await open({ viewport: { width: 1280, height: 720 } }, '&tln=0');
  await p.waitForTimeout(4000);
  check('no flag: the other room not asked', !asked.some((u) => u.includes('city=tallinn')), asked.join(' '));
  check('no flag: no pill', !(await pill(p)).on);
  await p.context().close();
}

if (only !== 'race') for (const [kind, ctx] of [['desktop 1280x720', { viewport: { width: 1280, height: 720 } }], ['desktop 1920x1080', { viewport: { width: 1920, height: 1080 } }],
  ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  // what the room had when the page opened: an old record (seen, not news)
  rec = { lap: { ms: 95000, name: 'Old', car: 'm3', at: ago(300) }, velo: { ms: 16100, name: 'Slowpoke', car: 'f40', at: ago(120) } };
  const { p } = await open({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor }, '&tln=1&audru=0');
  await ask(p);
  check(`${kind}: records already there when the page opened: no pill`, !(await pill(p)).on);
  // a new velodrome record, set just now
  rec = { ...rec, velo: { ms: 15462, name: 'ElvaJonn', car: 'f40', at: ago(0.2) } };
  await ask(p);
  // (a slow first minute on a big screen: up to a few seconds more)
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
  await p.waitForTimeout(400);                    // (its fade in over)
  let s = await pill(p);
  const hits = await p.evaluate(() => { const r = document.querySelector('#recnote').getBoundingClientRect(); return [...document.querySelectorAll('#hud *, #touch *, #trackpills *, #racebox, #racebox *')].filter((e) => !e.closest('#recnote') && e.offsetParent && getComputedStyle(e).visibility !== 'hidden' && +getComputedStyle(e).opacity > 0.05).map((e) => [e, e.getBoundingClientRect()]).filter(([e, b]) => b.width > 2 && b.height > 2 && b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top && e.children.length === 0 && (e.textContent || '').trim()).map(([e]) => `${e.tagName}#${e.id}.${e.className} "${e.textContent.trim().slice(0, 20)}"`); });
  await shot(p, `${kind.replace(' ', '-')}-velo`);
  check(`${kind}: a new velodrome record shows, three decimals`, s.on && /TALLINN/.test(s.t) && /VELODROME RECORD/.test(s.t) && s.t.includes('0:15.462') && /ELVAJONN/.test(s.t), s.t);
  check(`${kind}: no button in it`, await p.evaluate(() => !document.querySelector('#recnote button, #recnote a')));
  check(`${kind}: inside the screen, not cut`, s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, JSON.stringify(s));
  // (high up, just under the lap clock's lines: Martin 1 Dec 2026, "move ... higher away from sight a bit and without border")
  // (its place without the fade's slide: offsetTop)
  const [lapB, top] = await p.evaluate(() => [document.querySelector('#lap')?.getBoundingClientRect().bottom ?? -1, document.querySelector('#recnote').offsetTop]);
  check(`${kind}: right under the lap clock's lines`, lapB > 0 && top >= lapB && top - lapB < 8, `lap ${lapB}, pill ${top}`);
  check(`${kind}: no border`, await p.evaluate(() => { const c = getComputedStyle(document.querySelector('#recnote')); return c.boxShadow === 'none' && parseFloat(c.borderTopWidth) === 0; }));
  // what it covers on the screen
  check(`${kind}: covers no text of the HUD`, !hits.length, hits.join(', '));
  await p.waitForTimeout(6500);
  check(`${kind}: gone after a few seconds`, !(await pill(p)).on);
  // the same record again: not shown twice
  await ask(p);
  check(`${kind}: the same record not shown again`, !(await pill(p)).on);
  if (kind === 'desktop 1280x720') {
    // on a clock of one's own: waits, then shows once free
    await p.evaluate(() => { window.__busy = true; Object.defineProperty(__game.race(), 'running', { get: () => window.__busy, configurable: true }); });
    rec = { ...rec, lap: { ms: 88123, name: 'Speedy', car: 'm3', at: ago(0.1) } };
    await ask(p);
    check(`${kind}: quiet while on a lap of one's own`, !(await pill(p)).on && (await p.evaluate(() => __game.recNote.waiting)) === 1);
    await p.evaluate(() => { window.__busy = false; });
    await p.waitForTimeout(4600);
    s = await pill(p);
    check(`${kind}: shown once the lap is over (PIRITA-KOSE, two decimals)`, s.on && s.t.includes('PIRITA-KOSE RECORD') && s.t.includes('1:28.12') && /SPEEDY/.test(s.t), s.t);
    // a lap starting while it shows: it goes
    await p.evaluate(() => { window.__busy = true; });
    await p.waitForTimeout(2600);
    check(`${kind}: goes when a lap starts`, !(await pill(p)).on);
    await p.evaluate(() => { window.__busy = false; });
    // an improved record, but set long ago (a page opened late): not news
    rec = { ...rec, tower: { ms: 30120, name: 'Late', car: 'm3', at: ago(40) } };
    await ask(p);
    check(`${kind}: a record set 40 min ago is not shown`, !(await pill(p)).on);
    rec = { ...rec, tower: { ms: 29870, name: 'TowerKing', car: 'm3', at: ago(0.1) } };
    await ask(p);
    s = await pill(p);
    check(`${kind}: terrace record in seconds`, s.on && s.t.includes('TV TOWER TERRACE RECORD') && s.t.includes('29.87 S'), s.t);
    await shot(p, `${kind.replace(' ', '-')}-tower`);
  }
  await p.context().close();
}

// ---- Tallinn with ?tln=1: Tartu's records, the ERM jump in metres
if (only !== 'race') {
  rec = { lap: { ms: 70000, name: 'A', car: 'm3', at: ago(500) }, raadi: { ms: 300000, name: 'B', car: 'impreza', at: ago(500) }, jump: { m: 40.2, name: 'C', car: 'm3', at: ago(500) } };
  const { p, asked } = await open({ viewport: { width: 1280, height: 720 } }, '&tln=1&city=tallinn&audru=0');
  await ask(p);
  check('tallinn: Tartu\'s room asked', asked.some((u) => u.includes('/api/online') && !u.includes('city=tallinn')), asked.join(' '));
  check('tallinn: old ones not shown', !(await pill(p)).on);
  rec = { ...rec, jump: { m: 44.73, name: 'Flyer', car: 'm3', at: ago(0.5) } };
  await ask(p);
  const s = await pill(p);
  check('tallinn: a longer ERM jump shows in metres', s.on && s.t.includes('TARTU') && s.t.includes('ERM JUMP RECORD') && s.t.includes('44.7 M'), s.t);
  await shot(p, 'tallinn-desktop-jump');
  await p.context().close();
}
// ---- three cities (?audru=1, 8 Dec 2026): Pärnu's record shown in Tartu, and Tartu's and Tallinn's shown in Pärnu
if (only !== 'race') {
  const old = { lap: { ms: 95000, name: 'Old', car: 'm3', at: ago(300) } };
  recOf = { tallinn: old, parnu: old };
  const { p, asked } = await open({ viewport: { width: 1280, height: 720 } }, '&audru=1&rapla=0');
  await ask(p);
  check('three cities, Tartu: Pärnu\'s room asked beside Tallinn\'s', asked.some((u) => u.includes('city=parnu')) && asked.some((u) => u.includes('city=tallinn')), asked.slice(-4).join(' '));
  check('three cities, Tartu: old ones not shown', !(await pill(p)).on);
  recOf = { tallinn: old, parnu: { lap: { ms: 92276, name: 'ElvaJonn', car: 'f40', at: ago(0.2) } } };
  await ask(p);
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
  let s = await pill(p);
  check('three cities, Tartu: a new Audru circuit record shows, the city spelled PÄRNU', s.on && s.t.includes('PÄRNU') && s.t.includes('AUDRU CIRCUIT RECORD') && s.t.includes('1:32.2') && /ELVAJONN/.test(s.t), s.t);
  check('three cities, Tartu: inside the screen, not cut', s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, JSON.stringify(s));
  await shot(p, 'tartu-desktop-parnu-record');
  // (the rallycross's record too, the room's `rx`: Martin 9 Dec 2026, "will it be broadcasted to tallinn and tartu?")
  await p.waitForTimeout(7000);
  recOf = { tallinn: old, parnu: { ...recOf.parnu, rx: { ms: 77420, name: 'Gravelboy', car: 'focus', at: ago(0.2) } } };
  await ask(p);
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
  s = await pill(p);
  check('three cities, Tartu: a new Audru rallycross record shows', s.on && s.t.includes('PÄRNU') && s.t.includes('AUDRU RALLYCROSS RECORD') && s.t.includes('1:17.4') && /GRAVELBOY/.test(s.t), s.t);
  check('three cities, Tartu: rallycross pill inside the screen, not cut', s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, JSON.stringify(s));
  await p.context().close();
}
if (only !== 'race') {
  // (a phone in Tallinn: the longest pill there is, PÄRNU · AUDRU RALLYCROSS RECORD, not cut)
  recOf = { tartu: {}, parnu: { rx: { ms: 76100, name: 'ElvaJonn', car: 'focus', at: ago(0.2) } } };
  const { p } = await open({ ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }, '&city=tallinn');
  // (read while it shows: on a phone the answer and the pill can come and go inside ask's wait)
  await p.evaluate(() => __game.board().askOnline(true));
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 12000 }).catch(() => {});
  const s = await pill(p);
  check('three cities, Tallinn phone: Audru rallycross record shows, not cut', s.on && s.t.includes('AUDRU RALLYCROSS RECORD') && s.t.includes('1:16.1') && s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, `${s.t} ${JSON.stringify(s)}`);
  await shot(p, 'tallinn-phone-parnu-rx-record');
  await p.context().close();
}
if (only !== 'race') {
  // (with ?audru=0, the off switch since Pärnu's launch, a Tartu page never asks Pärnu's room: nothing of it can show)
  recOf = { parnu: { lap: { ms: 90000, name: 'Hidden', car: 'f40', at: ago(0.2) } } };
  rec = {};
  const { p, asked } = await open({ viewport: { width: 1280, height: 720 } }, '&audru=0');
  await ask(p);
  check('?audru=0: Pärnu\'s room not asked, no pill', !asked.some((u) => u.includes('city=parnu')) && !(await pill(p)).on, asked.slice(-3).join(' '));
  await p.context().close();
}
if (only !== 'race') for (const [kind, ctx] of [['desktop 1280x720', { viewport: { width: 1280, height: 720 } }], ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }]]) {
  const t0 = { lap: { ms: 70000, name: 'A', car: 'm3', at: ago(500) }, raadi: { ms: 300000, name: 'B', car: 'impreza', at: ago(500) } };
  const l0 = { lap: { ms: 95000, name: 'Old', car: 'm3', at: ago(300) }, velo: { ms: 16100, name: 'Slowpoke', car: 'f40', at: ago(120) } };
  recOf = { tartu: t0, tallinn: l0 };
  const { p, asked } = await open(ctx, '&audru=1&rapla=0&city=parnu');
  await ask(p);
  check(`three cities, Pärnu ${kind}: Tartu's and Tallinn's rooms asked`, asked.some((u) => u.includes('/api/online') && !u.includes('city=')) && asked.some((u) => u.includes('city=tallinn')), asked.slice(-4).join(' '));
  check(`three cities, Pärnu ${kind}: old ones not shown`, !(await pill(p)).on);
  recOf = { tartu: { ...t0, raadi: { ms: 289120, name: 'Gravel', car: 'focus', at: ago(0.2) } }, tallinn: l0 };
  await ask(p);
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
  let s = await pill(p);
  const hits = await p.evaluate(() => { const r = document.querySelector('#recnote').getBoundingClientRect(); return [...document.querySelectorAll('#hud *, #touch *, #trackpills *, #racebox, #racebox *')].filter((e) => !e.closest('#recnote') && e.offsetParent && getComputedStyle(e).visibility !== 'hidden' && +getComputedStyle(e).opacity > 0.05).map((e) => [e, e.getBoundingClientRect()]).filter(([e, b]) => b.width > 2 && b.height > 2 && b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top && e.children.length === 0 && (e.textContent || '').trim()).map(([e]) => `${e.tagName}#${e.id}.${e.className} "${e.textContent.trim().slice(0, 20)}"`); });
  check(`three cities, Pärnu ${kind}: Tartu's new Majoraadi record shows`, s.on && s.t.includes('TARTU') && s.t.includes('MAJORAADI RECORD') && s.t.includes('4:49.12') && /GRAVEL/.test(s.t), s.t);
  check(`three cities, Pärnu ${kind}: inside the screen, covers no text of the HUD`, s.l >= 0 && s.r <= s.w && !hits.length, `${JSON.stringify(s)} ${hits.join(', ')}`);
  await shot(p, `parnu-${kind.replace(' ', '-')}-tartu-record`);
  await p.waitForTimeout(7000);
  recOf = { tartu: recOf.tartu, tallinn: { ...l0, velo: { ms: 15462, name: 'ElvaJonn', car: 'f40', at: ago(0.2) } } };
  await ask(p);
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
  s = await pill(p);
  check(`three cities, Pärnu ${kind}: then Tallinn's new velodrome record`, s.on && s.t.includes('TALLINN') && s.t.includes('VELODROME RECORD') && s.t.includes('0:15.462'), s.t);
  await p.context().close();
}
// ---- four cities (Rapla live since 19 Dec 2026): Rapla's KART, SUPERMOTO and KART drift records shown in Tartu, and
// the longest of them not cut on a phone in Tallinn (Martin 19 Dec 2026: "does rapla lap and drift record broadcast
// work to other citys")
if (only !== 'race') {
  const r0 = { lap: { ms: 62000, name: 'Old', car: 'm3', at: ago(300) }, rx: { ms: 36000, name: 'Old', car: 'm3', at: ago(300) }, drift: { pts: 2000, name: 'Old', car: 'm3', at: ago(300) } };
  recOf = { tallinn: {}, parnu: {}, rapla: r0 };
  const { p, asked } = await open({ viewport: { width: 1280, height: 720 } }, '');
  await ask(p);
  check('four cities, Tartu: Rapla\'s room asked', asked.some((u) => u.includes('city=rapla')), asked.slice(-5).join(' '));
  check('four cities, Tartu: old ones not shown', !(await pill(p)).on);
  const steps = [
    ['lap', { ms: 61302, name: 'ElvaJonn', car: 'w201', at: ago(0.2) }, 'RAPLA KART RECORD', '1:01.30'],
    ['rx', { ms: 35120, name: 'Gravelboy', car: 'focus', at: ago(0.2) }, 'RAPLA SUPERMOTO RECORD', '0:35.12'],
    ['drift', { pts: 3576, name: 'Slider', car: 'impreza', at: ago(0.2) }, 'RAPLA KART DRIFT RECORD', '3,576 PTS'],
  ];
  for (const [k, r, words, fig] of steps) {
    await p.waitForTimeout(7000);
    recOf = { tallinn: {}, parnu: {}, rapla: { ...recOf.rapla, [k]: r } };
    await ask(p);
    await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 8000 }).catch(() => {});
    const s = await pill(p);
    check(`four cities, Tartu: a new ${words} shows`, s.on && s.t.includes('RAPLA') && s.t.includes(words) && s.t.includes(fig) && s.t.includes(r.name.toUpperCase()) && s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, `${s.t} ${JSON.stringify(s)}`);
    await shot(p, `tartu-desktop-rapla-${k}-record`);
  }
  // (a lower drift score than the record seen is no news)
  await p.waitForTimeout(7000);
  recOf = { tallinn: {}, parnu: {}, rapla: { ...recOf.rapla, drift: { pts: 3000, name: 'Less', car: 'm3', at: ago(0.2) } } };
  await ask(p);
  await p.waitForTimeout(2500);
  check('four cities, Tartu: a lower drift score is not shown', !(await pill(p)).on);
  await p.context().close();
}
if (only !== 'race') {
  recOf = { tartu: {}, parnu: {}, rapla: { drift: { pts: 12345, name: 'ElvaJonn', car: 'murcielago', at: ago(0.2) } } };
  const { p } = await open({ ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }, '&city=tallinn');
  await p.evaluate(() => __game.board().askOnline(true));
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 12000 }).catch(() => {});
  const s = await pill(p);
  check('four cities, Tallinn phone: Rapla drift record shows, not cut', s.on && s.t.includes('RAPLA KART DRIFT RECORD') && s.t.includes('12,345 PTS') && s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, `${s.t} ${JSON.stringify(s)}`);
  await shot(p, 'tallinn-phone-rapla-drift-record');
  await p.context().close();
}
// ---- who won an online race in another city (Martin 29 Dec 2026): told once, while fresh, races of two and more
for (const [kind, ctx] of [['desktop 1280x720', { viewport: { width: 1280, height: 720 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  const race = (city, r) => { recOf = { tallinn: {}, parnu: {}, rapla: {}, [city]: { race: r } }; };
  race('tallinn', { name: 'Old', car: 'm3', at: ago(8), n: 4 });
  const { p } = await open(ctx, '');
  await ask(p);
  check(`race won, ${kind}: one from 8 minutes ago is not shown`, !(await pill(p)).on);
  race('tallinn', { name: 'Alone', car: 'm3', at: ago(0.1), n: 1 });
  await ask(p);
  check(`race won, ${kind}: a race of one is not shown`, !(await pill(p)).on);
  race('tallinn', { name: 'ElvaJonn', car: 'f40', at: ago(0.2), n: 6 });
  await p.evaluate(() => __game.board().askOnline(true));
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 12000 }).catch(() => {});
  let s = await pill(p);
  check(`race won, ${kind}: shown, inside the screen, not cut`, s.on && s.t.includes('TALLINN') && s.t.includes('VELODROME RACE OF 6 WON BY ELVAJONN') && s.l >= 0 && s.r <= s.w && s.sw <= s.cw + 1, `${s.t} ${JSON.stringify(s)}`);
  await p.waitForTimeout(400);
  await shot(p, `race-won-${kind.replace(' ', '-')}`);
  await p.waitForTimeout(6500);
  await ask(p);
  check(`race won, ${kind}: not shown twice`, !(await pill(p)).on);
  // (a record after it still has its figure and its BY)
  recOf = { tallinn: {}, parnu: {}, rapla: { lap: { ms: 61302, name: 'Karter', car: 'w201', at: ago(0.2) } } };
  await p.evaluate(() => __game.board().askOnline(true));
  await p.waitForFunction(() => document.querySelector('#recnote.on'), null, { timeout: 12000 }).catch(() => {});
  s = await pill(p);
  check(`race won, ${kind}: a record after it reads as before`, s.on && s.t.includes('RAPLA KART RECORD1:01.30BY KARTER'), s.t);
  // (the player on a lap: it waits, and is dropped once it is old)
  await p.waitForTimeout(6500);
  await p.evaluate(() => { window.__busy = true; Object.defineProperty(__game.race(), 'running', { get: () => window.__busy, configurable: true }); });
  race('tallinn', { name: 'Late', car: 'm3', at: ago(4.8), n: 3 });
  await ask(p);
  const waited = await p.evaluate(() => __game.recNote.waiting);
  await p.waitForTimeout(9000);
  await p.evaluate(() => { window.__busy = false; });
  await p.waitForTimeout(4600);
  check(`race won, ${kind}: waits during a lap, gone once 5 minutes old`, waited === 1 && !(await pill(p)).on && (await p.evaluate(() => __game.recNote.waiting)) === 0);
  await p.context().close();
}
recOf = null;
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
