// What counts as a touch device to the game (src/touch.js; Martin, 24 Dec 2026, of work laptops): a laptop whose screen can be touched is a computer,
// phones, tablets and iPads are not, and whoever picks PEDALS ON THE SCREEN gets them.
//
//   node tools/touch-test.mjs                 the rule by itself, a second
//   node tools/touch-test.mjs page            and on the page (dev server on 5198, or port=...), half a minute: such a laptop's controls, its picture's
//                                             setup and the options' row, both ways
import { readFileSync } from 'node:fs';
const src = readFileSync(new URL('../src/touch.js', import.meta.url), 'utf8');
const { touchPage, phoneOS } = await import(`data:text/javascript,${encodeURIComponent(src)}`);
let bad = 0;
const ok = (is, what) => { if (!is) bad++; console.log(`${is ? 'ok  ' : 'FAIL'} ${what}`); };
const W = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36';
const cases = [
  ['a ThinkPad without a touch screen', { ua: W }, false],
  ['a Latitude with a touch screen, its touchpad first', { ua: W, points: 10, events: true }, false],
  ['the same in Firefox', { ua: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0', points: 10, events: true }, false],
  ['a Surface without its keyboard', { ua: W, points: 10, events: true, coarse: true }, true],
  ['a Chromebook with a touch screen', { ua: 'Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36', points: 10, events: true }, false],
  ['a Chromebook folded into a tablet', { ua: 'Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36', points: 10, events: true, coarse: true }, true],
  ['a Mac', { ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Safari/605.1.15' }, false],
  ['an iPhone', { ua: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1', points: 5, events: true, coarse: true }, true],
  ['an iPad (it calls itself a Mac)', { ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Safari/605.1.15', points: 5, events: true, coarse: true }, true],
  ['an iPad on a touchpad keyboard', { ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Safari/605.1.15', points: 5, events: true }, true],
  ['an Android phone', { ua: 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36', points: 5, events: true, coarse: true }, true],
  ['an Android tablet with a mouse', { ua: 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36', points: 5, events: true }, true],
  ['a phone that asks for the computer\'s page', { ua: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36', points: 5, events: true, coarse: true }, true],
  ['a laptop whose owner picked the pedals', { ua: W, points: 10, events: true, pick: '1' }, true],
  ['a folding laptop taken for a tablet, driven with its keys last time', { ua: W, points: 10, events: true, coarse: true, pick: '0' }, false],
];
for (const [name, o, want] of cases) ok(touchPage(o) === want, `${name}: ${want ? 'a touch device' : 'a computer'}`);
ok(!phoneOS(W, 10) && phoneOS('Mozilla/5.0 (Linux; Android 10; K)', 5), 'a laptop is no phone, whatever its screen');

if (process.argv.includes('page')) {
  const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
  const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
  const b = await chromium.launch({ args: ['--mute-audio'] });
  // a Windows laptop with a touch screen: touch events there, the touchpad first (the browser's own emulation would call it a tablet)
  const open = async (kept) => {
    const c = await b.newContext({ viewport: { width: 1200, height: 640 }, userAgent: W });
    await c.addInitScript((v) => {
      Object.defineProperty(navigator, 'maxTouchPoints', { get: () => 10 });
      window.ontouchstart = null;
      if (v && !sessionStorage.getItem('t')) { localStorage.setItem('kvissuroam.touch', v); sessionStorage.setItem('t', '1'); }
    }, kept);
    const p = await c.newPage(), errs = [];
    p.on('pageerror', (e) => errs.push(String(e).slice(0, 200)));
    p.setDefaultTimeout(90000);
    await p.goto(`http://localhost:${port}/?city=rapla&noserver=1`, { waitUntil: 'domcontentloaded' });
    await p.waitForFunction(() => window.__game?.gfx && document.querySelector('#opt-touch'));
    return { c, p, errs };
  };
  for (const kept of ['', '1']) {
    const { c, p, errs } = await open(kept);
    const s = await p.evaluate(() => ({ body: document.body.classList.contains('touch'), row: !document.querySelector('#opt-touch').classList.contains('hidden'),
      on: document.querySelector('#opt-touch .on')?.textContent, soft: window.__game.gfx.levels.some((l) => l.dpr === 0.85) }));
    const want = kept === '1';
    ok(s.body === want, `${want ? 'pedals picked: a tablet\'s controls' : 'a touch laptop: a computer\'s controls'}`);
    ok(s.row && s.on === (want ? 'ON' : 'OFF'), `the options show PEDALS ON THE SCREEN, ${want ? 'ON' : 'OFF'}`);
    ok(s.soft === !want, `${want ? 'a phone\'s levels' : 'a computer\'s levels'}`);
    if (want) {
      await Promise.all([p.waitForNavigation({ waitUntil: 'domcontentloaded' }), p.evaluate(() => document.querySelector('#opt-touch [data-pedals="0"]').click())]);
      await p.waitForFunction(() => window.__game?.gfx);
      ok(await p.evaluate(() => !document.body.classList.contains('touch') && localStorage.getItem('kvissuroam.touch') === '0'), 'OFF picked there: the page came again as a computer\'s');
    }
    ok(!errs.length, `no errors${errs.length ? `: ${errs[0]}` : ''}`);
    await c.close();
  }
  await b.close();
}
console.log(bad ? `${bad} FAILED` : 'ALL OK');
process.exit(bad ? 1 : 0);
