// The gap back to the other car while ours leads a race of two (Martin 3 Dec 2026: "When i am leading in a drag race,
// show me how far back the opponent is. like an arrow to 45 degrees back and to the other lane and meters"):
//  1) a desktop page on the line, a bot on a socket in the other lane that launches slowly (its place sent 30 times a
//     second as a page does): once ours leads by a metre the arrow shows on their side with the metres, growing; gone
//     after our finish.
//  2) phones (844x390, 800x304): the arrow as it would show beside the car, clear of the pedals, the steering, UP/DOWN,
//     the rev counter and the drag panel.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-gap-test.mjs [url] [shots=dir] [phones]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6) || '';
const ws0 = base.replace(/^http/, 'ws').replace(/\/[^/]*$/, '');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const vis = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return getComputedStyle(e).display !== 'none' && r.width > 0 ? { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } : null; }, sel);
const clear = (a, b) => !a || !b || a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y;

// ---- 1) desktop, against a slow bot (`phones` on the command line: only part 2)
if (!process.argv.includes('phones')) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript(() => { try { localStorage.setItem('kvissuroam.name', 'Ann'); localStorage.setItem('kvissuroam.dragclean', '1'); } catch {} });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`${base}?drag=1&q=low&trees=old`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 500 });
  await p.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
  await p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 240000, polling: 500 });
  await p.waitForFunction(() => __game.drag().lanes.some((l) => l?.id === __game.mp().id), null, { timeout: 20000, polling: 250 });
  const lane = await p.evaluate(() => __game.drag().lane);
  console.log('page on the line, lane', lane);
  // the bot: into the other lane, then its place from green on, 2.5 m/s² (a slow launch)
  const ws = new WebSocket(`${ws0}/api/ws?w=bot${Date.now() % 1e6}&i=1&r=1`);
  let go = 0, id = '';
  ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'welcome') id = m.id; if (m.t === 'drag' && m.op === 'go' && m.l.includes(id)) go = m.go; };
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.send(JSON.stringify({ t: 'hello', b: 1, name: 'Bob', car: 'm3', dg: 1 }));
  for (let i = 0; i < 100 && !id; i++) await sleep(50);
  ws.send(JSON.stringify({ t: 'at', w: 'map' }));
  ws.send(JSON.stringify({ t: 'drag', op: 'in', l: 1 - lane }));
  for (let i = 0; i < 200 && !go; i++) await sleep(50);
  assert.ok(go, 'the race of two started');
  // (three quarters of the way the page's own car has come: a slow test machine drives the page in slow motion, so a
  // bot on the wall's clock would be the quicker one)
  const w = lane === 0 ? -5.5 : 5.5;
  let ownD = 0;
  const feed = setInterval(() => ws.send(JSON.stringify({ t: 'dp', a: [+(Math.max(0, ownD) * 0.75 - 0.05).toFixed(2), w, 0, 0, Date.now(), 0, 0] })), 33);
  // the page's run: throttle held, A on green, A at the shift light; the arrow read meanwhile
  await p.keyboard.down('ArrowUp');
  await p.waitForFunction(() => performance.now() >= __game.drag().go - 50, null, { timeout: 30000, polling: 'raf' });
  await p.keyboard.press('a');
  const seen = [];
  let shotDone = false;
  const t0 = Date.now();
  while (Date.now() - t0 < 300000) {
    const s = await p.evaluate(() => { const c = __game.car, g = document.querySelector('#draggap'); return { d: __game.drag().strip.frame.sv(c.x, c.z)[0], phase: __game.drag().phase, gear: c.gear, up: !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0, gap: g.classList.contains('hidden') ? null : g.querySelector('b').textContent, side: g.className }; });
    ownD = s.d;
    if (s.gap != null) seen.push([s.gap, s.side]);
    if (s.gap != null && !shotDone && Number(s.gap) > 15 && shots) { shotDone = true; await p.screenshot({ path: `${shots}/desktop-1280x720-leading.png` }); }
    if (s.phase === 'done') break;
    if (s.up) { await p.keyboard.press('a'); await sleep(150); }
    await sleep(40);
  }
  await p.keyboard.up('ArrowUp');
  clearInterval(feed);
  const after = await vis(p, '#draggap');
  console.log('gaps seen', seen.length, 'first', JSON.stringify(seen[0]), 'last', JSON.stringify(seen.at(-1)));
  assert.ok(seen.length >= 3, 'the gap shown while leading');
  const want = lane === 0 ? 'l' : 'r';
  assert.ok(seen.every((g) => g[1] === want), `on their side (${want})`);
  assert.ok(Number(seen.at(-1)[0]) > Number(seen[0][0]), 'the gap grows as the slow car falls back');
  assert.equal(after, null, 'gone after the finish');
  console.log('  ok desktop: arrow on their side, metres growing, gone after the finish');
  ws.close();
  await ctx.close();
}

// ---- 2) phones: the arrow beside the car, clear of the rest
for (const [W, H] of [[844, 390], [800, 304]]) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { try { localStorage.setItem('kvissuroam.name', 'Pia'); localStorage.setItem('kvissuroam.dragclean', '1'); } catch {} });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`${base}?drag=1&q=low&trees=old`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 500 });
  await p.tap('#trackpills [data-act="track-drag"]');
  await p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 240000, polling: 500 });
  await p.waitForTimeout(1500);
  // (as in a run: the panel up, the question gone; the arrow both ways)
  for (const side of ['l', 'r']) {
    await p.evaluate((sd) => { document.querySelector('#dragask').classList.add('hidden'); const g = document.querySelector('#draggap'); g.className = sd; g.querySelector('b').textContent = '23'; }, side);
    await p.waitForTimeout(300);
    const gap = await vis(p, '#draggap');
    const others = { pad: await vis(p, '.pad.dragshift'), gas: await vis(p, '#touch .pad.right'), steer: await vis(p, '#touch .pad.left'), tach: await vis(p, '#tach'), panel: await vis(p, '#drag'), tree: await vis(p, '#dragtree') };
    console.log(`${W}x${H} ${side}`, JSON.stringify(gap));
    assert.ok(gap && gap.x >= 0 && gap.x + gap.w <= W && gap.y + gap.h <= H, 'on the screen');
    for (const [k, r] of Object.entries(others)) assert.ok(clear(gap, r), `clear of ${k} (${JSON.stringify(r)})`);
    if (shots) await p.screenshot({ path: `${shots}/phone-${W}x${H}-${side}.png` });
  }
  console.log(`  ok ${W}x${H}: clear of the pedals, steering, UP/DOWN, rev counter, panel`);
  await ctx.close();
}
await browser.close();
console.log('drag gap: all ok');
