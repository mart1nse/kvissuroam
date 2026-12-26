// What the start at Malmi offers (Martin 26 Dec 2026: "given an option to wait for others, challenge someone or practice run", and of the
// picture of it: "if race somebody option is available then the choosing of someone else is not"), two players, a computer and a phone:
//  1) nobody waits: WAIT FOR OTHERS, CHALLENGE SOMEONE (its list has the other driver) and PRACTICE RUN;
//  2) the other begins to wait: RACE <NAME> and PRACTICE RUN alone, the open list folded, a click in the moment the buttons move not taken;
//  3) the other leaves: the three again;
//  4) the phone sees the same with the computer waiting, its buttons inside the screen, and RACE <NAME> starts the race of the two.
// Needs the game served with its server: npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node --import ./tools/draw-nothing.mjs tools/drag-choose-test.mjs [url]     (a minute)
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.argv.slice(2).find((v) => v.startsWith('http')) || 'http://localhost:8787/';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ok = (s) => console.log(`  ok ${s}`), t0 = Date.now();

async function page(name, car, phone) {
  const ctx = await browser.newContext(phone ? { viewport: { width: 800, height: 304 }, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log(name, 'PAGEERR', e.message); process.exitCode = 1; });
  await p.goto(`${base}?fin=1&city=helsinki&q=low`);
  await p.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 120000, polling: 250 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden') && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 120000, polling: 250 });
  return p;
}
const choosing = async (p) => {
  await p.evaluate(() => __game.drag().goLine(__game.car, true));
  await p.waitForFunction(() => __game.drag().choosing && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 60000, polling: 250 });
};
const click = (p, what) => p.evaluate((w) => document.querySelector(`#dragask .three [data-drag="${w}"], #dragask > [data-drag="${w}"]`).click(), what);
// the buttons as they are seen: what each says, and whether all of it is inside the panel and the screen
const seen = (p) => p.evaluate(() => {
  const box = document.querySelector('#dragask').getBoundingClientRect();
  return [...document.querySelectorAll('#dragask .three button')].filter((b) => b.offsetWidth).map((b) => {
    const r = b.getBoundingClientRect(), on = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    return { t: b.querySelector('b').textContent, w: Math.round(r.width), fits: r.left >= box.left && r.right <= box.right && r.top >= 0 && r.bottom <= innerHeight && b.scrollWidth <= b.clientWidth && b.contains(on) };
  });
});
const says = (p, list) => p.waitForFunction((l) => [...document.querySelectorAll('#dragask .three button')].filter((b) => b.offsetWidth).map((b) => b.querySelector('b').textContent).join('|') === l, list.join('|'), { timeout: 20000, polling: 100 });
const THREE = ['WAIT FOR OTHERS', 'CHALLENGE SOMEONE', 'PRACTICE RUN'];

const [pia, kom] = await Promise.all([page('Pia', 'm3', false), page('Kompott', 'impreza', true)]);
console.log(`  both driving, ${((Date.now() - t0) / 1000).toFixed(0)} s`);

// 1) nobody waits
await choosing(pia);
await says(pia, THREE);
await click(pia, 'pick');
await pia.waitForFunction(() => /Kompott/.test(document.querySelector('#dragask .pick:not(.hidden)')?.textContent || ''), null, { timeout: 20000, polling: 100 });
ok('nobody waits: wait, challenge or practice, and the list of whom to challenge');

// 2) the other begins to wait, the list still open
await pia.evaluate(() => {
  const three = document.querySelector('#dragask .three');
  new MutationObserver((_, o) => { if (!three.classList.contains('two')) return; o.disconnect(); three.querySelector('[data-drag="solo"]').click(); window.__early = __game.drag().choosing; }).observe(three, { attributes: true });
});
await choosing(kom);
await says(kom, THREE);
await click(kom, 'wait');
await says(pia, ['RACE KOMPOTT', 'PRACTICE RUN']);
assert.ok(await pia.evaluate(() => document.querySelector('#dragask .pick').classList.contains('hidden')), 'the open list is folded');
assert.equal(await pia.evaluate(() => window.__early), true, 'a click as the buttons move is not taken');
assert.ok((await seen(pia)).every((b) => b.fits), `the two fit: ${JSON.stringify(await seen(pia))}`);
ok('somebody waits: that race or a practice run alone, the list folded, a click as the buttons move not taken');

// 3) and leaves again
await click(kom, 'leave');
await says(pia, THREE);
ok('they leave: the three again');

// 4) the phone, the computer waiting
await pia.waitForTimeout(500);
await click(pia, 'wait');
await choosing(kom);
await says(kom, ['RACE PIA', 'PRACTICE RUN']);
const two = await seen(kom);
assert.ok(two.every((b) => b.fits), `the two fit on a phone: ${JSON.stringify(two)}`);
await kom.waitForTimeout(500);
await kom.tap('#dragask .three [data-drag="wait"]');
await Promise.all([[pia, 'Kompott'], [kom, 'Pia']].map(([p, n]) => p.waitForFunction((o) => __game.drag().phase === 'tree' && document.querySelector('#hud').textContent.includes(`VS ${o}`), n, { timeout: 60000, polling: 100 })));
ok(`on a phone the same, and RACE starts the race of the two · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
await browser.close();
