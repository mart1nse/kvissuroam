// AUTO's frame rate on the real page, on made-up computers (dev server on 5198; a minute).
//   node tools/rates-page-test.mjs [port=5198] [q=city=tartu]
//
// tools/rates-test.mjs drives the rules by themselves; this one holds how `ratesFrame` in src/main.js hands them the frames.
// Nothing is drawn: the drawing calls do nothing, and the screen's refreshes, the clock, the card's work and its timer are made
// up (as in the other test), so that the page's own frame() runs at the pace of such a computer. The first is Martin's Mac of
// 24 Dec 2026, half a Toomemägi lap on AUTO: a card with time to spare whose timer reads 1.4 times too long. The page of
// that morning said what his did, "steady 31 a second (AUTO: frames kept missing 61)", "87 frames dropped"; FULL ran at 60.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => process.argv.find((a) => a.startsWith(`${k}=`))?.slice(k.length + 1) ?? d;
const URL_ = `http://127.0.0.1:${arg('port', '5198')}/?nointro&aatest&gfx=auto&${arg('q', 'city=tartu')}`;
let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };

// in the page, before its own scripts. js: the game's code a picture (ms); geo, px: the card's work at its full clock that does
// not and that does go by the pixels; timer: what the card's timer reads of each true millisecond
function madeUp({ js, geo, px, timer }) {
  const R = 1000 / 60, GL = WebGL2RenderingContext.prototype, real = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window);
  const M = window.__madeUp = { on: false, now: 0, calls: [], drawn: [] };
  performance.now = () => (M.on ? M.now : real());
  window.requestAnimationFrame = (f) => (M.on ? M.calls.push(f) : raf(() => (M.on ? M.calls.push(f) : f(real()))));
  for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements', 'blitFramebuffer']) GL[k] = () => {};
  const TIMER = { TIME_ELAPSED_EXT: 0x88bf, GPU_DISJOINT_EXT: 0x8fbb }, times = new Map(), was = {};
  let open = null, asked = null;
  const over = (name, f) => { was[name] = GL[name]; GL[name] = function (...a) { const v = f.call(this, ...a); return v === undefined ? was[name].apply(this, a) : v; }; };
  over('getExtension', (n) => (n === 'EXT_disjoint_timer_query_webgl2' ? TIMER : undefined));
  over('beginQuery', (t, q) => (t === 0x88bf ? ((open = q), null) : undefined));
  over('endQuery', (t) => (t === 0x88bf ? (times.set(open, null), (asked = open), null) : undefined));
  over('getParameter', (p) => (p === 0x8fbb ? false : undefined));
  over('getQueryParameter', function (q, p) { const r = times.get(q); return !times.has(q) ? undefined : p === this.QUERY_RESULT_AVAILABLE ? !M.on || (!!r && r[0] <= M.now) : (r ? r[1] : 5) * 1e6; });
  let tick = 0, begun = 0, free = 0, clock = 1, busy = 0, busyAt = 0;
  const flight = [];
  M.start = () => { M.now = tick = begun = free = busyAt = real(); M.on = true; };
  // so many seconds of the screen's refreshes, 20 real seconds at most; answers with the seconds left
  M.run = async (secs) => {
    const end = tick + secs * 1000, until = real() + 20000;
    for (let n = 1; tick < end && real() < until; n++) {
      if (n % 40 === 0 || !M.calls.length) await new Promise((r) => { setTimeout(r, 0); });         // (what the page waits for: files, workers)
      if (!M.calls.length) continue;
      tick += R;
      while (flight.length && flight[0] <= tick) flight.shift();
      if (tick < begun || flight.length >= 2) continue;
      M.now = tick;
      asked = null;
      for (const f of M.calls.splice(0)) f(tick);
      if (asked) {
        const sharp = __game.look?.scale ?? 1, work = (geo + px * sharp * sharp) / clock;
        begun = tick + js; free = Math.max(begun, free) + work; busy += work;
        flight.push(free); times.set(asked, [free + R, work * timer]); M.drawn.push(tick);
      }
      if (tick - busyAt > 100) { const want = Math.min(1, Math.max(0.45, clock * busy / (tick - busyAt) / 0.8)); clock += (want - clock) * (want > clock ? 0.5 : 0.15); busyAt = tick; busy = 0; }
    }
    return Math.max(0, (end - tick) / 1000);
  };
  // pictures a second over the last so many seconds
  M.rate = (secs) => { const d = M.drawn.filter((t) => t > tick - secs * 1000); return (1000 * (d.length - 1)) / (d[d.length - 1] - d[0]); };
}

async function drive(b, computer, secs) {
  const p = await b.newPage({ viewport: { width: 1000, height: 560 } }), said = [];
  p.on('pageerror', (e) => ok(false, `page error: ${e.message}`));
  p.on('console', (m) => { if (/^frame rate:/.test(m.text())) said.push(m.text().slice(12)); });
  await p.addInitScript(madeUp, computer);
  await p.goto(URL_, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 120000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForTimeout(5000);
  await p.waitForFunction(() => !document.body.classList.contains('drivego'), null, { timeout: 60000 });         // (DRIVE's bar goes when all is in: no key is heard under it)
  await p.evaluate(() => __madeUp.start());
  for (let left = secs; left > 0;) left = await p.evaluate((s) => __madeUp.run(s), left);
  await p.evaluate(() => window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyO', key: 'o', bubbles: true })));
  await p.evaluate(() => __madeUp.run(1.2));
  const r = await p.evaluate(() => ({ fps: __madeUp.rate(5), sharp: __game.look.scale, wrong: !!__game.cardTrust?.wrong, extra: __game.pace.extra, drops: __game.hitches.recent.drops, text: document.querySelector('#opt-gfxnow').textContent }));
  await p.close();
  return { ...r, said };
}

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
await Promise.all([
  drive(b, { js: 4.5, geo: 5, px: 9, timer: 1.4 }, 36).then((r) => {
    ok(r.fps > 59.5 && r.sharp === 1 && r.extra === 0 && !r.said.length, `a card with time to spare, its timer 1.4 times too long: ${r.fps.toFixed(1)} a second, ${Math.round(r.sharp * 100)} % sharp ${r.said.join('; ')}`);
    ok(r.wrong && /nothing goes by that timer/.test(r.text) && r.drops === 0, `its timer left out of account, ${r.drops} frames dropped`);
    ok(/out of sight: the mirror's work in fewer frames, the mirror at half its rate, the water's true mirror/.test(r.text), 'and only what nobody sees stays given up');
    { const m = /graphics card about ([\d.]+) \(its timer says ([\d.]+), ([\d.]+) times/.exec(r.text); ok(!!m && m[3] > 1.1 && m[3] <= 1.45 && Math.abs(m[2] / m[3] - m[1]) < 0.2, `the options window says the time put right and the timer's own: ${m?.[0]}`); }
  }),
  // (28 s: the last five lie in the steady stretch, before AUTO's first try at the full rate 20 s after it began)
  drive(b, { js: 6, geo: 10, px: 20, timer: 1 }, 28).then((r) => {
    ok(r.fps > 29.5 && r.fps < 31 && r.extra === 1 && !r.wrong, `a card with nearly twice as much as it can do: an even ${r.fps.toFixed(1)} a second (${r.said.join('; ')})`);
    ok(/tried again in \d+ (s|min)\)/.test(r.text), 'and the options window says when it is tried again');
  }),
]);
await b.close();
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
