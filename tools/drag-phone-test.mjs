// Drag racing on a phone (Martin 2 Dec 2026: "Let's give a shot of adding drag to mobile too. See the two button
// placements under start race for upshift and downshift"): a touch phone at 844x390 and at 800x304 on the game's own
// server, onto the line with the ÜLENURME pill, PRACTICE tapped, UP and DOWN shown by the left thumb while the strip's
// gearbox is in, UP on green puts it in first, UP again second, DOWN back; pictures of each step.
//   npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-phone-test.mjs [url] [shots=dir]
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const shots = process.argv.find((v) => v.startsWith('shots='))?.slice(6) || '';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const [w, h] of [[844, 390], [800, 304]]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  await ctx.addInitScript(() => { try { localStorage.setItem('kvissuroam.name', 'Pia'); localStorage.setItem('kvissuroam.dragclean', '1'); localStorage.setItem('kvissuroam.drag', JSON.stringify({ m3: { et: 15, vq: 150, rt: 0.5 } })); } catch {} });   // (a best of 15.000 in the M3: the slip's gap to it, 3 Dec)
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  p.on('console', (m) => { if (/own car not drawn/.test(m.text())) console.log('WARN', m.text()); });
  const shot = async (n) => { if (shots) await p.screenshot({ path: `${shots}/phone-${w}x${h}-${n}.png` }); };
  await p.goto(`${base}?drag=1&q=low&trees=old`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 500 });
  await p.tap('#trackpills [data-act="track-drag"]');
  await p.waitForFunction(() => __game.drag().phase === 'line' && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 240000, polling: 500 });
  await p.waitForTimeout(1500);
  const vis = (sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return getComputedStyle(e).display !== 'none' && r.width > 0 ? { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } : null; }, sel);
  const pad = await vis('.pad.dragshift'), ask = await vis('#dragask'), gas = await vis('#touch .pad.right'), steer = await vis('#touch .pad.left');
  console.log(`${w}x${h} on the line: shift pad`, JSON.stringify(pad), 'panel', JSON.stringify(ask), 'pedals', JSON.stringify(gas), 'steering', JSON.stringify(steer));
  await shot('line');
  assert.ok(pad, 'UP and DOWN shown on the line');
  const clear = (a, b) => !a || !b || a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y;
  assert.ok(clear(ask, gas) && clear(ask, steer) && clear(pad, steer) && clear(ask, pad), 'nothing over the pedals or each other');
  // (Martin 3 Dec 2026: UP/DOWN over the left steering button, the rev counter over the right one)
  const tach = await vis('#tach'), btnL = await vis('#touch .pad.left button'), mid = (r) => r.x + r.w / 2;
  console.log(`${w}x${h} rev counter`, JSON.stringify(tach));
  assert.ok(tach && clear(tach, pad) && clear(tach, ask), 'rev counter clear of UP/DOWN and the panel');
  const mm = await vis('#minimap');   // (round: UP's top edge outside its circle)
  console.log(`${w}x${h} round map`, JSON.stringify(mm));
  const inMap = (x, y) => mm && Math.hypot(x - mm.x - mm.w / 2, y - mm.y - mm.h / 2) < mm.w / 2;
  assert.ok(![pad.x, pad.x + pad.w / 2, pad.x + pad.w].some((x) => inMap(x, pad.y)), 'UP clear of the round map');
  assert.ok(mid(pad) < mid(tach) && Math.abs(mid(pad) - mid(btnL)) < 4, 'UP/DOWN on the left, the rev counter right of them');
  await p.tap('#dragask [data-drag="practice"]');
  await p.waitForFunction(() => __game.drag().phase === 'tree', null, { timeout: 20000 });
  await shot('tree');
  await p.waitForFunction(() => __game.drag().phase === 'tree' && performance.now() > __game.drag().go + 200, null, { timeout: 30000, polling: 50 });
  await p.tap('.pad.dragshift [data-ds="1"]');
  await p.waitForTimeout(300);
  let g = await p.evaluate(() => ({ n: __game.car.neutral, g: __game.car.gear, ph: __game.drag().phase }));
  console.log('   UP on green:', JSON.stringify(g));
  assert.ok(!g.n && g.g === 1, 'in first');
  await p.tap('.pad.dragshift [data-ds="1"]'); await p.waitForTimeout(400);
  const g2 = await p.evaluate(() => __game.car.gear);
  await p.tap('.pad.dragshift [data-ds="-1"]'); await p.waitForTimeout(400);
  const g3 = await p.evaluate(() => __game.car.gear);
  console.log('   UP again, then DOWN:', g2, g3);
  assert.equal(g2, 2); assert.equal(g3, 1);
  await shot('run');
  // (on the limiter in first a while: a small SHIFT UP!, Martin 3 Dec 2026)
  await p.keyboard.down('ArrowUp');
  const lim = await p.waitForFunction(() => /SHIFT UP!/.test(document.querySelector('#toast')?.textContent || ''), null, { timeout: 16000, polling: 100 }).then(() => true, () => false);
  console.log('   on the limiter:', lim ? 'SHIFT UP! shown' : 'nothing shown', lim ? '' : JSON.stringify(await p.evaluate(async () => { const o = []; for (let k = 0; k < 20; k++) { const c = __game.car; o.push([Math.round(c.rpm), +c.cutAgo.toFixed(2), c.gear, Math.round(c.vx * 3.6)]); await new Promise((r) => setTimeout(r, 100)); } return o; })));
  assert.ok(lim, 'SHIFT UP! after 2 s on the limiter');
  // (the rest of the run on the gas, UP now and then, to the slip; then a tap away folds it)
  await p.keyboard.down('ArrowUp');
  for (let i = 0; i < 40 && (await p.evaluate(() => __game.drag().phase)) === 'run'; i++) { await p.waitForTimeout(1200); if ((await p.evaluate(() => __game.drag().phase)) === 'run') await p.tap('.pad.dragshift [data-ds="1"]').catch(() => {}); }
  await p.keyboard.up('ArrowUp');
  await p.waitForFunction(() => __game.drag().phase === 'done', null, { timeout: 60000 });
  await p.waitForTimeout(1500);
  const slip = await vis('#dragslip'), pedals = await vis('#touch .pad.right');
  console.log('   the slip:', JSON.stringify(slip), 'pedals', JSON.stringify(pedals));
  await shot('slip');
  // (small screens: the slip folded into its tab after the run, Martin 2 Dec 2026; its tab opens the compact one)
  assert.equal(slip, null, 'the slip folded on a phone');
  await p.tap('#dragsliptab .open');
  await p.waitForTimeout(400);
  const open = await vis('#dragslip');
  console.log('   the slip opened:', JSON.stringify(open), await p.evaluate(() => document.querySelector('#dragslip').className));
  console.log('   its gaps:', await p.evaluate(() => document.querySelector('#dragslip p.gap')?.textContent || 'none'));
  await shot('slip-open');
  assert.ok(open && open.y >= 0 && open.y + open.h <= h, 'the opened slip on the screen');
  await ctx.close();
}
console.log('OK: drag racing on a phone, UP and DOWN by the left thumb');
await browser.close();
