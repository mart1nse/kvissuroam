// A phone's buttons (src/taps.js): a finger that comes down on one and goes up from it presses it once, whatever the other fingers do.
//   node tools/tap-test.mjs     (needs the dev server: npx vite --port 5198; under a minute, the road and the garage side by side)
// Martin, 26 Dec 2026: "some buttons like options etc some times do not react on iPhone". With GAS held, or with a finger that slid a little,
// the browser makes no click at all. Chromium's fingers behave as an iPhone's in the first; the second it forgives up to 15 px.
import { launch, iphonePage, ANDROID } from './iphone-page.mjs';
let failed = 0;
const ok = (good, what, more = '') => { if (!good) failed++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${good || more === '' ? '' : ` (${more})`}`); };
const shown = (p, q) => p.evaluate((s) => { const e = document.querySelector(s); return !!e && !e.classList.contains('hidden'); }, q);
// (every click a thing gets, from here or from the browser)
const count = (p, q) => p.evaluate((s) => { window.__clicks = 0; document.querySelector(s).addEventListener('click', () => window.__clicks++); }, q);
const clicks = (p) => p.evaluate(() => { const n = window.__clicks; window.__clicks = 0; return n; });

async function road(b) {
  const { p, touch, tap, wait, mid, drive } = await iphonePage(b, { w: 874, h: 338, big: 402, ins: [0, 62, 20, 62] });
  await drive();
  const OPT = '#topbar [data-act="options"]', open = () => shown(p, '#options');
  await count(p, OPT);
  await tap(OPT); await wait(500);
  ok(await open() && await clicks(p) === 1, 'a tap opens OPTIONS, one click');
  await tap(OPT); await wait(500);
  ok(!await open() && await clicks(p) === 1, 'and shuts it');
  const gas = await mid('.pad button.gas');
  await touch.down(7, ...gas); await wait(300);
  await tap(OPT);
  ok(await open(), 'OPTIONS with the other thumb on GAS');
  await tap(OPT);
  ok(!await open(), 'and shut again with it');
  ok(await p.evaluate(() => __game.car && !!document.querySelector('.pad button.gas.held')), 'GAS is held all the while');
  const cam = () => p.evaluate(() => document.querySelector('#topbar [data-act="cam"] small').textContent), was0 = await cam();
  await tap('#topbar [data-act="cam"]', { slide: [9, 6] }); await wait(500);
  ok(await cam() !== was0, 'the camera button too, by a finger that slides a little', await cam());
  await touch.up(7);
  await wait(300);
  ok(await p.evaluate(() => !document.querySelector('.pad button.gas.held')), 'and let go when the thumb goes');
  await tap(OPT, { slide: [18, -6] });
  ok(await open(), 'a finger that slides on the button still presses it');
  // the panel: a drag scrolls and folds nothing, a tap folds one section once, a tap beside it shuts it and does nothing else
  const secs = () => p.evaluate(() => [...document.querySelectorAll('#options .optsec.open')].map((s) => s.dataset.sec).join());
  const was = await secs();
  await tap('#options [data-sec="gfx"] .opthead', { slide: [0, -40], hold: 90 });
  ok(await secs() === was, 'a drag in the panel folds nothing', await secs());
  await tap('#options [data-sec="gfx"] .opthead');
  ok(await secs() !== was, 'a tap folds a section open or shut', await secs());
  await wait(500);
  await p.evaluate(() => { document.querySelector('#topbar [data-act="reset"]').addEventListener('click', () => { window.__reset = 1; }); });
  await tap('#topbar [data-act="reset"]');
  ok(!await open() && !await p.evaluate(() => window.__reset), 'a tap beside the panel shuts it and presses nothing');
  await wait(800);
  await tap(OPT, { slide: [-90, 60] });
  ok(!await open(), 'a finger that leaves the button presses nothing');
  // the thing under the finger written anew before it goes up, as the race line is every second
  await p.evaluate(() => {
    const s = document.createElement('div'); s.id = 'trial'; s.style.cssText = 'position:fixed;left:400px;top:150px;z-index:99;pointer-events:auto';
    const put = () => { s.innerHTML = '<button><b style="display:block;width:80px;height:40px">GO</b></button>'; };
    put(); setInterval(put, 40); document.body.appendChild(s);
    window.__trial = 0; s.addEventListener('click', (e) => { if (e.target.closest('button')) window.__trial++; });
  });
  await tap([440, 170], { hold: 160 });
  ok(await p.evaluate(() => window.__trial) === 1, 'a button written anew under the finger is pressed', await p.evaluate(() => window.__trial));
  await p.evaluate(() => { const s = document.getElementById('trial'), o = s.cloneNode(false); o.id = 'off'; o.innerHTML = '<button disabled style="width:80px;height:40px">NO</button>'; o.style.top = '210px'; window.__off = 0; o.addEventListener('click', () => window.__off++); document.body.appendChild(o); });
  await tap('#off button');
  ok(await p.evaluate(() => window.__off) === 0, 'one that is switched off is not');
  // every button of the top bar and the pills takes the tap at its middle
  const blocked = await p.evaluate(() => [...document.querySelectorAll('#topbar button, #trackpills button, .pad button')].filter((e) => e.offsetParent && getComputedStyle(e).visibility !== 'hidden').filter((e) => {
    const r = e.getBoundingClientRect(), hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !(hit && e.contains(hit));
  }).map((e) => e.textContent.trim().slice(0, 14)));
  ok(!blocked.length, 'nothing lies over a button', blocked.join(', '));
}

async function garage(b) {
  const { p, tap, wait, drive } = await iphonePage(b, { w: 844, h: 390, ua: ANDROID, full: true, q: '&garage=0' });
  const car = () => p.evaluate(() => document.querySelector('#cards .gcell.on, #cards .gcell.sel, #cards [aria-pressed="true"]')?.textContent || document.querySelector('.gpick h3')?.textContent);
  const cells = await p.evaluate(() => { const box = document.querySelector('.ggrid').getBoundingClientRect(); return [...document.querySelectorAll('#cards .gcell')].map((c) => { const r = c.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }).filter(([, y]) => y > box.top + 12 && y < box.bottom - 12); });
  const one = await car();
  await tap(cells[1]); const two = await car();
  await tap(cells[2]); const three = await car();
  ok(new Set([one, two, three]).size >= 2 && two !== three, 'a tap picks a car in the garage', [one, two, three].join(' / '));
  await tap(cells[cells.length - 1], { slide: [0, -46], hold: 120 });
  ok(await car() === three, 'a drag through the cars picks none', await car());
  await wait(600);
  await tap('#drivername'); await wait(200);
  await p.keyboard.press('ControlOrMeta+A'); await p.keyboard.type('Taptest');
  await tap('#tyrebtn');
  ok(await p.evaluate(() => document.activeElement?.id !== 'drivername'), 'a tap on a button takes the keyboard away from the name');
  ok((await p.evaluate(() => JSON.stringify(localStorage))).includes('Taptest'), 'and the name is kept');
  await drive();
  const on = () => p.evaluate(() => !!document.fullscreenElement);
  await wait(400);
  const first = await on();
  await tap('#fullbtn'); await wait(600); const second = await on();
  await tap('#fullbtn'); await wait(600); const third = await on();
  ok(second !== first && third !== second, 'FULL switches full screen on and off on an Android phone', [first, second, third].join());
}

const b = await launch();
await Promise.all([road(b), garage(b)].map((x) => x.catch((e) => { failed++; console.log('FAIL', e.message.split('\n')[0]); })));
await b.close();
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
