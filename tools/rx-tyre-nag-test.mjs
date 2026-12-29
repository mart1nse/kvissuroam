// The tyre icon pulses on a rallycross lap while the tyres on are not the ground's (Martin 10 Dec 2026: "if i have an
// active rallycross time going, make the tire icon pulsating (both on phone and desktop) if i am not using tarmac tires
// on tarmac and gravel tires on gravel"; tyreNag in src/main.js, nagTyres in src/hud.js, #tyre.nag in src/style.css).
// A lap is started by giving the rallycross timer a made-up drive over its line (as tools/audru-rx-switch-test.mjs
// does), its own frame calls stopped so it stays on; the car is then put on the course's gravel and tarmac:
//   1. road tyres on gravel: pulses, ring in the gravel colour, after 2 s a note in the tyre change's place for 5 s
//      (Enter or a click / tap on it changes the tyres while it shows); Y: stops
//   2. gravel tyres on tarmac: pulses, ring cyan; Y: stops
//   3. the wrong tyres with no lap on: no pulse; a lap ended mid pulse: stops
//   0. a lap's tyres for the boards (tyresOf in src/race/rxlap.js)
//   4. pictures of the dial pulsing: desktop 960x540, phones at 844x390 and 800x304 (shots=1)
// Needs the dev server (npx vite --port 5198) and Playwright. Usage: node tools/rx-tyre-nag-test.mjs [port=5198] [shots=1]
import { createRequire } from 'module';
import fs from 'fs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const port = arg('port', 5198), shots = arg('shots', '0') === '1';
const RX = JSON.parse(fs.readFileSync(new URL('../src/race/audrurx.json', import.meta.url)));
const R = RX.pts, FIN = RX.finish, [G0, G1] = RX.gravel || [91, 529];
const N = R.length;
const along = (a, b) => { const out = []; for (let i = a; i !== b; i = (i + 1) % N) out.push(R[i]); return out; };
const GRAVEL = Math.round((G0 + G1) / 2), TARMAC = Math.round((G1 + N) / 2) % N;

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fail = 0;
const ok = (c, msg, d = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}${d ? `  (${d})` : ''}`); if (!c) fail++; };

async function open(view, touch) {
  const ctx = await b.newContext({ viewport: view, hasTouch: touch, isMobile: touch, deviceScaleFactor: shots ? 2 : 1 });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  await ctx.route('**/api/**', (r) => (new URL(r.request().url()).pathname === '/api/ticket'
    ? r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } }) : r.fulfill({ json: {} })));
  const page = await ctx.newPage();
  page.errs = []; page.on('pageerror', (e) => page.errs.push(e.message));
  await page.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.tyres', 'road'); });
  await page.goto(`http://127.0.0.1:${port}/?drive&nointro&audru=1&city=parnu&q=low`, { timeout: 240000 });
  await page.waitForFunction(() => window.__game?.rx && __game.car && __game.mode === 'drive', null, { timeout: 240000 });
  // (the driving screen itself: behind DRIVE's bar there is no tyre icon and no key does anything)
  await page.waitForFunction(() => document.querySelector('#hud').getBoundingClientRect().width > 0 && !document.body.classList.contains('drivego'), null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  await page.evaluate(() => { const x = __game.rx; window.__rxUp = x.update; x.update = () => {}; });
  return { ctx, page };
}
const startLap = (page) => page.evaluate((path) => {
  const x = __game.rx; x.teleported();
  let t = (window.__t ||= 1000);
  for (const [px, pz] of path) { t += 0.05; __rxUp.call(x, { x: px, z: pz, y: 0, time: t, vx: 30, yaw: 0 }, 'm3', 'M3', 'kb'); }
  window.__t = t + 100;
  return x.running;
}, along((FIN - 20 + N) % N, (FIN + 20) % N));
// (put the car on a course point, still, facing along it, and give it a second)
async function putAt(page, i) {
  await page.evaluate(({ p, q }) => {
    const c = __game.car;
    c.x = p[0]; c.z = p[1]; c.vx = c.vy = c.yawRate = 0; c.yaw = Math.atan2(q[0] - p[0], -(q[1] - p[1]));
  }, { p: R[i], q: R[(i + 1) % N] });
  await page.waitForTimeout(1200);
}
const state = (page) => page.evaluate(() => {
  const t = document.querySelector('#tyre');
  return { nag: t.classList.contains('nag'), want: t.dataset.want || '', tyres: t.classList.contains('gravel') ? 'gravel' : 'road', surf: __game.car.surface, running: __game.rx.running };
});

{
  const { ctx, page } = await open({ width: 960, height: 540 }, false);
  // the lap's tyres (board marks): the kind on longest, both where the other was on over 5 s
  const ty = await page.evaluate(async () => { const { tyresOf } = await import('/src/race/rxlap.js');
    return [tyresOf({ road: 60 }), tyresOf({ road: 60, gravel: 4.9 }), tyresOf({ road: 30, gravel: 40 }), tyresOf({ road: 5.5, gravel: 50 }), tyresOf({}, 'gravel')].join(' '); });
  ok(ty === 'road road gravel+road gravel+road gravel', 'a lap\'s tyres: both kinds only past 5 s of the other', ty);
  ok(await startLap(page), 'a rallycross lap on');
  // the reminder note (Martin 10 Dec 2026): after 2 s on the wrong tyres, in the tyre change's place, gone after 5 s
  const note = () => page.evaluate(() => { const e = document.querySelector('#tyretoast'); return { on: e.classList.contains('show'), text: e.textContent }; });
  // (timed in the page from the frame the icon starts pulsing: swiftshader's frames are slow and uneven)
  const times = await page.evaluate(async ({ p, q }) => {
    const e = document.querySelector('#tyretoast'), t = document.querySelector('#tyre'), frame = () => new Promise((r) => requestAnimationFrame(r));
    const c = __game.car;
    c.x = p[0]; c.z = p[1]; c.vx = c.vy = c.yawRate = 0; c.yaw = Math.atan2(q[0] - p[0], -(q[1] - p[1]));
    const t0 = performance.now();
    while (!t.classList.contains('nag') && performance.now() - t0 < 3000) await frame();
    const nagAt = performance.now();
    while (!e.classList.contains('show') && performance.now() - nagAt < 4000) await frame();
    const upAt = performance.now(), text = e.textContent;
    while (e.classList.contains('show') && performance.now() - upAt < 8000) await frame();
    return { nag: Math.round(nagAt - t0), up: Math.round(upAt - nagAt), shown: Math.round(performance.now() - upAt), text, still: t.classList.contains('nag') };
  }, { p: R[GRAVEL], q: R[GRAVEL + 1] });
  let s = await state(page);
  ok(times.up >= 1400 && times.up <= 2300 && /On gravel: Y for gravel tyres/.test(times.text), 'about 2 s on the wrong tyres: the reminder, in the tyre note\'s place', JSON.stringify(times));
  ok(times.shown >= 4700 && times.shown <= 6000 && times.still, 'gone 5 s later, the icon still pulsing', JSON.stringify(times));
  let n0;
  ok(s.surf === 2 && s.tyres === 'road' && s.nag && s.want === 'gravel', 'road tyres on the gravel: the icon pulses, ring for gravel', JSON.stringify(s));
  await page.keyboard.press('KeyY'); await page.waitForTimeout(150);
  s = await state(page);
  ok(s.tyres === 'gravel' && !s.nag, 'Y: gravel tyres on, no pulse', JSON.stringify(s));
  await putAt(page, TARMAC);
  s = await state(page);
  ok(s.surf === 1 && s.nag && s.want === 'road', 'gravel tyres on the tarmac: pulses, ring for road', JSON.stringify(s));
  await page.waitForTimeout(1600);
  n0 = await note();
  ok(n0.on && /On tarmac: Y for road tyres/.test(n0.text), 'the other way round: the reminder for road tyres', JSON.stringify(n0));
  ok(!/Enter|click/i.test(n0.text), 'the note does not tell of Enter or a click', n0.text);
  // (Enter while it shows changes the tyres; Martin 10 Dec 2026)
  await page.keyboard.press('Enter'); await page.waitForTimeout(150);
  s = await state(page);
  ok(s.tyres === 'road' && !s.nag, 'Enter on the reminder: road tyres on', JSON.stringify(s));
  await page.keyboard.press('Enter'); await page.waitForTimeout(150);
  ok((await state(page)).tyres === 'road', 'Enter with no reminder up changes nothing');
  await page.keyboard.press('KeyY'); await page.waitForTimeout(2300);
  n0 = await note();
  ok(n0.on && /road tyres/.test(n0.text), 'gravel tyres put on on the tarmac: the reminder after 2 s', JSON.stringify(n0));
  // (a click on it the same)
  // (a real click where the note is: Playwright's own checks of what is on top time out under swiftshader's slow frames)
  const mid = () => page.evaluate(() => { const r = document.querySelector('#tyretoast').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
  await page.mouse.click(...(await mid()));
  await page.waitForTimeout(150);
  s = await state(page);
  ok(s.tyres === 'road' && !s.nag, 'a click on the reminder: road tyres on', JSON.stringify(s));
  await page.keyboard.press('KeyY'); await page.waitForTimeout(150);
  await page.keyboard.press('KeyY'); await page.waitForTimeout(150);
  s = await state(page);
  ok(s.tyres === 'road' && !s.nag, 'Y: road tyres on, no pulse', JSON.stringify(s));
  n0 = await note();
  ok(n0.on && /Tyres changed to: road/.test(n0.text), 'Y: the tyre change\'s own note takes its place', JSON.stringify(n0));
  await putAt(page, GRAVEL);
  ok((await state(page)).nag, 'back on the gravel with road tyres: pulses again');
  await page.evaluate(() => __game.rx.teleported()); await page.waitForTimeout(200);
  s = await state(page);
  ok(!s.running && !s.nag, 'the lap over: the pulse stops', JSON.stringify(s));
  await putAt(page, GRAVEL + 5);
  s = await state(page);
  ok(!s.nag && s.tyres === 'road' && s.surf === 2, 'the wrong tyres with no lap on: no pulse', JSON.stringify(s));
  if (shots) {
    await startLap(page); await putAt(page, GRAVEL);
    fs.mkdirSync('/tmp/tyrenag', { recursive: true });
    for (const k of [0, 1, 2]) { await page.waitForTimeout(300); await page.locator('#tach').screenshot({ path: `/tmp/tyrenag/desktop-${k}.png` }); }
  }
  ok(!page.errs.length, 'no page errors', page.errs.slice(0, 3).join(' | '));
  await ctx.close();
}
for (const view of [{ width: 844, height: 390 }, { width: 800, height: 304 }]) {
  const { ctx, page } = await open(view, true);
  ok(await startLap(page), `phone ${view.width}x${view.height}: a lap on`);
  await putAt(page, GRAVEL);
  const s = await state(page);
  ok(s.nag && s.want === 'gravel', `phone ${view.width}x${view.height}: road tyres on the gravel pulse`, JSON.stringify(s));
  await page.waitForTimeout(1800);
  const n = await page.evaluate(() => { const e = document.querySelector('#tyretoast'), r = e.getBoundingClientRect(); return { on: e.classList.contains('show'), text: e.textContent, l: r.left, r: r.right, b: r.bottom }; });
  ok(n.on && /: tap for gravel tyres/.test(n.text) && n.l >= 0 && n.r <= view.width && n.b <= view.height, `phone ${view.width}x${view.height}: the reminder says tap, on screen`, JSON.stringify(n));
  const over = await page.evaluate(() => { const a = document.querySelector('#tyretoast').getBoundingClientRect();
    return [...document.querySelectorAll('[data-ctl]')].filter((e) => e.offsetParent).map((e) => e.getBoundingClientRect()).filter((r) => r.left < a.right && r.right > a.left && r.top < a.bottom && r.bottom > a.top).length; });
  ok(over === 0, `phone ${view.width}x${view.height}: the reminder clear of the pedals and steering pads`, `${over} overlapping`);
  const [tx, ty] = await page.evaluate(() => { const r = document.querySelector('#tyretoast').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
  await page.touchscreen.tap(tx, ty); await page.waitForTimeout(150);
  const st = await state(page);
  ok(st.tyres === 'gravel' && !st.nag, `phone ${view.width}x${view.height}: a tap on the reminder: gravel tyres on`, JSON.stringify(st));
  const box = await page.evaluate(() => { const r = document.querySelector('#tyre').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, vis: getComputedStyle(document.querySelector('#tyre')).visibility }; });
  ok(box.w > 0 && box.x >= 0 && box.y >= -4 && box.x + box.w <= view.width, `phone ${view.width}x${view.height}: the icon on screen`, JSON.stringify(box));
  if (shots) {
    for (const k of [0, 1]) { await page.waitForTimeout(350); await page.screenshot({ path: `/tmp/tyrenag/phone-${view.width}x${view.height}-${k}.png` }); }
  }
  ok(!page.errs.length, 'no page errors', page.errs.slice(0, 3).join(' | '));
  await ctx.close();
}
await b.close();
console.log(fail ? `${fail} FAILED` : 'all ok');
process.exit(fail ? 1 : 0);
