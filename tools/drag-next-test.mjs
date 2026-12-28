// A challenge taken in another city whose asker is not simply waiting when the other one arrives (Martin 28 Dec 2026: "i was in
// tartu, someone challenged me to mailmi drag, went there and was not placed with the person. when i clicked wait for others, i
// was put together with the inital requestor": the asker had been paired with somebody who pulled in meanwhile). Hel asks from
// Malmi, Tar says yes in Tartu and comes over:
//  kept     somebody else pulls in while Tar is on the way: not put with Hel, who races Tar;
//  run      Hel is on a practice run as Tar arrives: both read who races next, and it starts by itself after the run;
//  race     Hel is in a race with somebody else then (begun before the yes): the result card says who is next, no REMATCH, and the race starts;
//  back     Hel takes it back meanwhile: Tar reads so on arrival and may choose what to do;
//  off      Tar calls it off while waiting for Hel's run: Hel reads so;
//  garage   Hel is in the garage as Tar arrives: the lane is kept, Tar reads it, DRIVE brings Hel onto the line and the race starts.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node --import ./tools/draw-nothing.mjs tools/drag-next-test.mjs [url] [only=kept,run]     (under a minute a part; parts side by side
//   each want a server of their own)
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const only = process.argv.find((v) => v.startsWith('only='))?.slice(5).split(',');
const ws0 = base.replace(/^http/, 'ws').replace(/\/[^/]*$/, '');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const t0 = Date.now(), ok = (s) => console.log(`  ok ${s} · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
let n = 0;
async function open(name, city) {
  const ctx = await browser.newContext({ viewport: { width: 1000, height: 560 } });
  await ctx.addInitScript((nm) => {
    try { localStorage.setItem('kvissuroam.name', nm); } catch { /* private */ }
    // (every notice of the page, and every text of the big card, in order)
    window.__said = [];
    const look = () => { for (const q of ['#toast', '#dragwin']) { const e = document.querySelector(q), t = e && !e.classList.contains('hidden') ? e.innerText.replace(/\s+/g, ' ').trim() : ''; if (t && window.__said.at(-1) !== t && !window.__said.slice(-3).includes(t)) window.__said.push(t); } };
    setInterval(look, 60);
  }, name);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log(name, 'PAGEERR', e.message); process.exitCode = 1; });
  await p.goto(`${base}?q=low&city=${city}`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 120000, polling: 250 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 120000, polling: 250 });
  return p;
}
const on = (p, re, ms = 60000) => p.waitForFunction((s) => new RegExp(s).test(document.querySelector('#dragwin:not(.hidden)')?.innerText.replace(/\s+/g, ' ') || ''), re, { timeout: ms, polling: 60 });
const said = async (p, re, ms = 60000) => { await p.waitForFunction((s) => window.__said?.some((t) => new RegExp(s).test(t)), re, { timeout: ms, polling: 60 }).catch(async () => { throw new Error(`never said ${re}: ${JSON.stringify(await p.evaluate(() => window.__said))}`); }); };
// (the three to choose from on the start panel)
const three = async (p) => { await p.waitForFunction(() => !!document.querySelector('#dragask:not(.hidden) .three:not(.hidden)')?.offsetWidth, null, { timeout: 15000, polling: 60 }).catch(async () => { throw new Error(`nothing to choose: ${JSON.stringify(await p.evaluate(() => { const d = __game.drag(); return { phase: d.phase, choosing: d.choosing, calling: d.calling, lane: d.lane, lanes: d.lanes, panel: document.querySelector('#dragask').className, text: document.querySelector('#dragask').innerText, said: window.__said }; }))}`); }); };
const race = (p, foe) => p.waitForFunction((x) => { const d = window.__game?.drag?.(); return d?.phase === 'tree' && d.duel?.name === x; }, foe, { timeout: 90000, polling: 100 });
// a driver on a socket of their own in Helsinki's room
async function bot(name) {
  const ws = new WebSocket(`${ws0}/api/ws?city=helsinki&w=bot${Date.now() % 1e6}${n++}&i=1&r=1`), b = { ws, id: '', goes: [], say: (m) => ws.send(JSON.stringify(m)) };
  ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'welcome') b.id = m.id; if (m.t === 'drag' && m.op === 'go' && m.l.includes(b.id)) b.goes.push(m); };
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  b.say({ t: 'hello', b: 1, name, car: 'm3', dg: 1 });
  for (let i = 0; i < 100 && !b.id; i++) await sleep(50);
  b.say({ t: 'at', w: 'map' });
  return b;
}
// Hel on Malmi's line asks Tar in Tartu, who is about to say yes
async function asked(wait = false) {
  const [hel, tar] = await Promise.all([open('Hel', 'helsinki'), open('Tar', 'tartu')]);
  await hel.evaluate(() => __game.drag().goLine(__game.car, true));
  await hel.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 90000, polling: 250 });
  if (wait) { await hel.waitForTimeout(600); await hel.evaluate(() => document.querySelector('#dragask .three [data-drag="wait"]').click()); }
  // (the other cities' names come with their counts, every 30 s)
  for (let i = 0; ; i++) {
    const r = await hel.evaluate(() => { const l = document.querySelector('#dragask .pick'); if (l.classList.contains('hidden')) [...document.querySelectorAll('#dragask [data-drag="pick"]')].find((b) => b.offsetWidth)?.click(); const b = l.querySelector('[data-nm="Tar"]'); b?.click(); return !!b; });
    if (r) break;
    assert.ok(i < 60, 'Tar in the list');
    await hel.waitForTimeout(1000);
  }
  await on(tar, 'CHALLENGES YOU TO A DRAG RACE IN HELSINKI', 20000);
  return [hel, tar];
}
const yes = async (hel, tar) => {
  await tar.evaluate(() => document.querySelector('#dragwin [data-re="chyes"]').click());
  await tar.waitForURL(/city=helsinki/, { timeout: 30000 });
};
const here = (tar) => tar.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 90000, polling: 60 });
const lane = (p) => p.evaluate(() => __game.drag().lane);
// (nobody drives in these: a run ends by itself 20 s after green)
const parts = {
  async kept() {
    const [hel, tar] = await asked(true), cid = await bot('Cid');
    await yes(hel, tar);
    await on(hel, 'TAR SAID YES|Tar SAID YES', 20000);
    cid.say({ t: 'drag', op: 'in', l: 1 - await lane(hel) });
    await Promise.all([race(hel, 'Tar'), race(tar, 'Hel')]);
    assert.equal(cid.goes.length, 0, 'the one who pulled in is in no race');
    cid.ws.close();
    ok('kept: somebody pulls in while Tar is on the way: Hel is kept for Tar, and they race');
    return [hel, tar];
  },
  async run() {
    const [hel, tar] = await asked();
    await yes(hel, tar);
    await here(tar);
    await hel.evaluate(() => __game.drag().practice());
    await on(tar, 'Hel IS ON A RUN · YOU RACE NEXT CALL IT OFF');
    assert.equal(await tar.evaluate(() => !!document.querySelector('#dragask:not(.hidden) .three:not(.hidden)')?.offsetWidth), false, 'nothing to choose meanwhile');
    assert.ok(['tree', 'run'].includes(await hel.evaluate(() => __game.drag().phase)), 'Hel is on the run');
    await on(hel, 'Tar IS HERE · YOU RACE NEXT CALL IT OFF');
    await Promise.all([race(hel, 'Tar'), race(tar, 'Hel')]);
    ok('run: Tar arrives during a practice run: both told, the race starts by itself after it');
    return [hel, tar];
  },
  async race() {
    const [hel, tar] = await asked(true), cid = await bot('Cid');
    await hel.waitForFunction(() => __game.drag().lanes.some((l) => l?.id === __game.mp().id), null, { timeout: 30000, polling: 100 });
    cid.say({ t: 'drag', op: 'in', l: 1 - await lane(hel) });
    await race(hel, 'Cid');
    // (into gear on green and rolling at idle, so the run lasts until Tar is there, then stopped)
    hel.waitForFunction(() => performance.now() > __game.drag().go + 200, null, { timeout: 60000, polling: 50 }).then(() => hel.keyboard.press('KeyA')).catch(() => {});
    await yes(hel, tar);
    await on(tar, 'Hel IS ON A RUN · YOU RACE NEXT CALL IT OFF');
    assert.ok(!(await hel.evaluate(() => window.__said)).some((t) => /YOU RACE NEXT/.test(t)), 'nothing said to Hel in the race');
    cid.say({ t: 'drag', op: 'end', run: cid.goes[0].run, r: { rt: null, et: null, red: 0, foul: 0, dnf: 1 }, inp: 'kb' });
    await hel.keyboard.down('ArrowDown');
    await on(hel, 'Tar IS HERE · YOU RACE NEXT', 90000);
    await hel.waitForFunction(() => /win|loss/.test(document.querySelector('#dragwin').className), null, { timeout: 6000, polling: 60 }).catch(async () => { throw new Error(`no result on Hel's page: ${JSON.stringify(await hel.evaluate(() => window.__said))}`); });
    await hel.keyboard.up('ArrowDown');
    const card = await hel.evaluate(() => [document.querySelector('#dragwin').className, ...[...document.querySelectorAll('#dragwin [data-re]')].map((b) => b.dataset.re)]);
    assert.ok(/win|loss/.test(card[0]) && !card.includes('ask') && !card.includes('new') && card.includes('nx'), `the result, no REMATCH, CALL IT OFF: ${card}`);
    await Promise.all([race(hel, 'Tar'), race(tar, 'Hel')]);
    cid.ws.close();
    ok('race: Tar arrives during a race with somebody else: the result says who is next, then the two race');
    return [hel, tar];
  },
  async back() {
    const [hel, tar] = await asked();
    await yes(hel, tar);
    await on(hel, 'SAID YES · ON THE WAY', 20000);
    await hel.evaluate(() => document.querySelector('#dragwin [data-re="chx"]').click());
    await said(tar, 'HEL TOOK THE CHALLENGE BACK');
    await three(tar);
    ok('back: taken back on the way: Tar reads so, and the three to choose from are there');
    return [hel, tar];
  },
  async off() {
    const [hel, tar] = await asked();
    await yes(hel, tar);
    await here(tar);
    await hel.evaluate(() => __game.drag().practice());
    await on(tar, 'Hel IS ON A RUN · YOU RACE NEXT CALL IT OFF');
    await tar.evaluate(() => document.querySelector('#dragwin [data-re="nx"]').click());
    await said(hel, 'TAR TOOK THE CHALLENGE BACK');
    await three(tar);
    ok('off: Tar calls it off while waiting: Hel reads so');
    return [hel, tar];
  },
  async garage() {
    const [hel, tar] = await asked();
    await yes(hel, tar);
    await hel.keyboard.press('KeyG');
    await hel.waitForFunction(() => __game.mode === 'menu', null, { timeout: 10000 });
    await tar.waitForFunction(() => /IS CHANGING CAR/.test(document.querySelector('#dragask:not(.hidden)')?.innerText || ''), null, { timeout: 60000, polling: 60 });
    await hel.waitForTimeout(500);
    await hel.click('#drive');
    await Promise.all([race(hel, 'Tar'), race(tar, 'Hel')]);
    ok('garage: Hel in the garage as Tar arrives: the lane kept, and the race starts after DRIVE');
    return [hel, tar];
  },
};
for (const [k, f] of Object.entries(parts)) {
  if (only && !only.includes(k)) continue;
  for (const p of await f()) await p.context().close();
  await sleep(500);
}
await browser.close();
console.log('OK: a challenge taken from another city always ends in its race, or in a word why not');
