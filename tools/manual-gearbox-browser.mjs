// The options' MANUAL gearbox in the page (Martin 5 Dec 2026): CONTROLS, GEARBOX: AUTOMATIC | MANUAL, remembered over a
// reload (kvissuroam.gearbox); A / Z (E / Q with WASD) move the lever R - N - 1 - 2 ..., the dial shows it, the gearbox
// never changes by itself; AUTOMATIC again as before. Phones (844x390, 800x304) have no GEARBOX and stay automatic.
// Needs the vite dev server: node tools/manual-gearbox-browser.mjs [base] [shotdir]   (a few minutes)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv[2] || 'http://127.0.0.1:5198';
const shots = process.argv[3];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let ok = true;
const fail = (m) => { ok = false; console.log('  FAIL', m); };
const pass = (m) => console.log('  ok', m);

async function load(p, q = '') {
  await p.goto(`${base}/?drive&nointro${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
  await p.waitForTimeout(2500);
}
const gear = (p) => p.evaluate(() => document.getElementById('gear').textContent);
const car = (p) => p.evaluate(() => { const c = window.__game.car; return { hand: !!c.hand, gear: c.gear, neutral: !!c.neutral, rev: !!c.stickRev, vx: c.vx, rpm: c.rpm }; });
// (software drawing runs slowly: wait in the game's own time, not the wall clock's)
const hold = async (p, key, s) => {
  const t0 = await p.evaluate(() => window.__game.car.time);
  await p.keyboard.down(key);
  await p.waitForFunction(([t, s]) => window.__game.car.time - t >= s, [t0, s], { timeout: 180000 });
  await p.keyboard.up(key);
};
const tap = async (p, key) => { await p.keyboard.press(key); await p.waitForTimeout(400); };
async function openControls(p) {
  await p.evaluate(() => document.querySelector('[data-act="options"]').click());
  await p.waitForTimeout(300);
  const open = await p.evaluate(() => document.querySelector('#options [data-sec="controls"]').classList.contains('open'));
  if (!open) await p.evaluate(() => document.querySelector('#options [data-sec="controls"] .opthead').click());
  await p.waitForTimeout(300);
}
const closeOptions = (p) => p.evaluate(() => document.querySelector('[data-act="options-close"]').click());

// ---- desktop
{
  console.log('desktop');
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => fail('page error ' + e.message));
  await load(p);
  let c = await car(p);
  if (!c.hand && /^[DM]\d$/.test(await gear(p))) pass(`automatic at first (${await gear(p)})`); else fail(`first ${JSON.stringify(c)} ${await gear(p)}`);
  await openControls(p);
  const btn = p.locator('#opt-box [data-box="manual"]');
  if (!(await btn.isVisible())) fail('no MANUAL button');
  if (shots) await p.screenshot({ path: `${shots}/options-controls.png` });
  await btn.click();
  await p.waitForTimeout(300);
  if (shots) await p.screenshot({ path: `${shots}/options-manual.png` });
  await p.evaluate(() => document.querySelector('#options [data-sec="keys"]').classList.contains('open') || document.querySelector('#options [data-sec="keys"] .opthead').click());
  await p.waitForTimeout(300);
  const keys = await p.evaluate(() => document.getElementById('opt-keylist').innerText);
  if (/R, N, 1, 2/.test(keys)) pass('KEYBOARD lists the lever on A Z'); else fail('key list: ' + keys.slice(0, 300));
  await closeOptions(p);
  await p.waitForTimeout(300);
  c = await car(p);
  if (c.hand && (await gear(p)) === '1') pass('MANUAL: the dial shows 1'); else fail(`after MANUAL ${JSON.stringify(c)} ${await gear(p)}`);
  await hold(p, 'ArrowUp', 4);
  c = await car(p);
  if (c.gear === 1) pass(`floored 4 s: still in 1 (${(c.vx * 3.6).toFixed(0)} km/h, ${c.rpm.toFixed(0)} rpm)`); else fail(`changed by itself to ${c.gear}`);
  await tap(p, 'KeyA');
  if ((await gear(p)) === '2') pass('A: 2'); else fail('A: ' + (await gear(p)));
  if (shots) await p.screenshot({ path: `${shots}/drive-gear-2.png` });
  await hold(p, 'ArrowDown', 6);
  c = await car(p);
  if (c.gear === 2) pass('braked to a stop: still in 2'); else fail(`braking changed to ${c.gear}`);
  await tap(p, 'KeyZ'); await tap(p, 'KeyZ');
  if ((await gear(p)) === 'N') pass('Z Z: N'); else fail('Z Z: ' + (await gear(p)));
  // (the start's driveway leans a little: in N nothing holds the car, so it may roll a touch, as a real one does)
  const n0 = await car(p);
  await hold(p, 'ArrowUp', 1);
  c = await car(p);
  if (c.rpm > n0.rpm + 1500 && Math.abs(c.vx) < 1.5) pass(`in N the gas revs (${n0.rpm.toFixed(0)} -> ${c.rpm.toFixed(0)} rpm) and does not drive (${n0.vx.toFixed(2)} -> ${c.vx.toFixed(2)} m/s)`);
  else fail(`N: ${n0.rpm.toFixed(0)} -> ${c.rpm.toFixed(0)} rpm, ${n0.vx.toFixed(2)} -> ${c.vx.toFixed(2)} m/s`);
  if (shots) await p.screenshot({ path: `${shots}/drive-neutral.png` });
  await p.waitForTimeout(1500);
  await tap(p, 'KeyZ');
  if ((await gear(p)) === 'R') pass('Z: R'); else fail('Z: ' + (await gear(p)));
  await hold(p, 'ArrowUp', 1.5);
  c = await car(p);
  if (c.vx < -0.5) pass(`gas in R backs up (${c.vx.toFixed(1)} m/s)`); else fail(`R: ${c.vx.toFixed(1)}`);
  await hold(p, 'ArrowDown', 2);
  await tap(p, 'KeyA'); await tap(p, 'KeyA');
  if ((await gear(p)) === '1') pass('A A: 1'); else fail('A A: ' + (await gear(p)));
  // remembered over a reload
  await load(p);
  c = await car(p);
  if (c.hand && (await gear(p)) === '1') pass('remembered over a reload'); else fail(`reload ${JSON.stringify(c)}`);
  // WASD: E / Q
  await openControls(p);
  await p.locator('#opt-keys [data-keys="wasd"]').click();
  await closeOptions(p);
  await p.waitForTimeout(300);
  await tap(p, 'KeyE');
  const e1 = await gear(p);
  await tap(p, 'KeyQ'); await tap(p, 'KeyQ');
  const q2 = await gear(p);
  if (e1 === '2' && q2 === 'N') pass('WASD: E up, Q down'); else fail(`WASD: E ${e1}, Q Q ${q2}`);
  await openControls(p);
  await p.locator('#opt-keys [data-keys="az"]').click();
  // AUTOMATIC again
  await p.locator('#opt-box [data-box="auto"]').click();
  await closeOptions(p);
  await p.waitForTimeout(300);
  c = await car(p);
  if (!c.hand && !c.neutral && /^[DM]\d$/.test(await gear(p))) pass(`AUTOMATIC again (${await gear(p)})`); else fail(`auto again ${JSON.stringify(c)} ${await gear(p)}`);
  await hold(p, 'ArrowUp', 6);
  c = await car(p);
  if (c.gear >= 2) pass(`automatic changes up by itself (gear ${c.gear})`); else fail(`automatic stayed in ${c.gear}`);
  // K flips the gearbox from the road (Martin 6 Dec 2026), the options' buttons and the saved key with it
  const boxNow = () => p.evaluate(() => ({ hand: !!window.__game.car.hand, saved: localStorage.getItem('kvissuroam.gearbox'),
    btn: document.querySelector('#opt-box .on')?.dataset.box, toast: document.querySelector('#hud')?.innerText || '' }));
  await tap(p, 'KeyK');
  let k = await boxNow();
  if (k.hand && k.saved === 'manual' && k.btn === 'manual' && /MANUAL GEARBOX/.test(k.toast)) pass('K: MANUAL (button, saved, toast)'); else fail(`K to manual ${JSON.stringify({ ...k, toast: k.toast.slice(0, 120) })}`);
  await tap(p, 'KeyA');
  if (/^[2-9]$/.test(await gear(p))) pass(`K then A: the lever moves (${await gear(p)})`); else fail('K then A: ' + (await gear(p)));
  await tap(p, 'KeyK');
  k = await boxNow();
  if (!k.hand && k.saved === 'auto' && k.btn === 'auto' && /AUTOMATIC GEARBOX/.test(k.toast)) pass('K again: AUTOMATIC'); else fail(`K to auto ${JSON.stringify({ ...k, toast: k.toast.slice(0, 120) })}`);
  await ctx.close();
}

// ---- phones: no GEARBOX, automatic even with the key saved
for (const [w, h] of [[844, 390], [800, 304]]) {
  console.log(`phone ${w}x${h}`);
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => { try { localStorage.setItem('kvissuroam.gearbox', 'manual'); } catch {} });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => fail('page error ' + e.message));
  await load(p);
  const c = await car(p);
  if (!c.hand) pass(`automatic (${await gear(p)})`); else fail('manual on a phone');
  await p.evaluate(() => document.querySelector('[data-act="options"]').click());
  await p.waitForTimeout(300);
  if (!(await p.locator('#opt-box').isVisible())) pass('no GEARBOX in the options'); else fail('GEARBOX shown on a phone');
  if (shots) await p.screenshot({ path: `${shots}/phone-${w}x${h}-options.png` });
  await ctx.close();
}
await b.close();
console.log(ok ? 'ok' : 'FAILED');
process.exit(ok ? 0 : 1);
