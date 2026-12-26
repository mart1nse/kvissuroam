// The driving screen of an iPhone with the browser's bars showing: nothing lies over anything, every button is there to be pressed.
//   node tools/iphone-bars-test.mjs [outdir] [cases]     (needs the dev server: npx vite --port 5198; under a minute, the sizes side by side)
// An iPhone 16 Pro in Safari, 26 Dec 2026: the rev counter over the map, the race line squeezed to a strip, the online list under GAS. Its bar
// took 64 of the 402 points of height that vh counts, and the safe areas 124 of the 874 of width that vw counts. So style.css goes by --vh and
// --vw alone, which is looked at first.
import { readFileSync } from 'node:fs';
import { launch, iphonePage } from './iphone-page.mjs';
const out = process.argv[2], only = process.argv[3]?.split(',');
const C = {
  'pro-bar': { w: 874, h: 338, big: 402, ins: [0, 62, 20, 62] },
  'pro-app': { w: 874, h: 402, big: 402, ins: [0, 62, 20, 62] },
  'i13-bar': { w: 844, h: 334, big: 390, ins: [0, 47, 21, 47] },
  'i13-chrome': { w: 750, h: 334, ins: [0, 0, 0, 0] },
  's800': { w: 800, h: 304, ins: [0, 0, 0, 0] },
};
let failed = 0;
const ok = (good, what, more = '') => { if (!good) failed++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${good || !more ? '' : `: ${more}`}`); };

const css = readFileSync(new URL('../src/style.css', import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, (c) => c.replace(/[^\n]/g, ' '));
const bare = css.split('\n').map((l, i) => [i + 1, l]).filter(([, l]) => /\d(vh|svh|lvh)\b/.test(l) && !l.includes('--vh:') && !l.startsWith('html.tall'));
ok(!bare.length, 'style.css goes by --vh, not by vh', bare.map(([n, l]) => `line ${n} ${l.trim().slice(0, 60)}`).join('; '));

const b = await launch();
await Promise.all(Object.entries(C).filter(([k]) => !only || only.includes(k)).map(async ([k, c]) => {
  const { p, ctx, wait, drive, draw } = await iphonePage(b, c);
  await drive();
  // the race button and its line under it, as at the start line
  await p.evaluate(() => {
    const put = () => {
      const btn = document.getElementById('rbtn'), sub = document.getElementById('rsub');
      if (btn) { btn.className = ''; btn.innerHTML = '<span>START RACE</span><span class="rtrack">TOOMEMÄGI</span>'; }
      if (sub) { sub.className = 'tap'; sub.innerHTML = '<span class="res">RESULTS ›</span>○○ <b>0 / 2</b> VOTES'; }
    };
    put(); setInterval(put, 100);
  });
  await wait(800);
  if (out) { await draw(3); await p.screenshot({ path: `${out}/bars-${k}.png` }); }
  const bad = await p.evaluate(() => {
    const W = innerWidth, H = innerHeight, bad = [];
    const name = (e) => e.dataset?.ctl || e.dataset?.act || e.id || e.className || e.tagName;
    const all = [...document.querySelectorAll('#hud button, #touch button, #topbar button, #minimap, #dash, #people .who, #people .count, #lap, #rsub, #street')]
      .filter((e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return e.offsetParent !== null && s.visibility !== 'hidden' && +s.opacity > 0.05 && r.width > 2 && r.height > 2; })
      .map((e) => ({ e, n: name(e), r: e.getBoundingClientRect() }));
    for (const { n, r } of all) if (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) bad.push(`${n} off the screen`);
    all.forEach((a, i) => all.slice(i + 1).forEach((c) => {
      if (a.e.contains(c.e) || c.e.contains(a.e)) return;
      const w = Math.min(a.r.right, c.r.right) - Math.max(a.r.left, c.r.left), h = Math.min(a.r.bottom, c.r.bottom) - Math.max(a.r.top, c.r.top);
      if (w > 1 && h > 1) bad.push(`${a.n} and ${c.n} ${w.toFixed(0)} x ${h.toFixed(0)}`);
    }));
    for (const { e, n, r } of all) if (e.tagName === 'BUTTON') { const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (!hit || !e.contains(hit)) bad.push(`${n} lies under ${hit?.id || hit?.className || hit?.tagName}`); }
    const sub = document.getElementById('rsub').getBoundingClientRect();
    if (sub.width < 90) bad.push(`the race line is ${sub.width.toFixed(0)} wide`);
    if (all.length < 14) bad.push(`only ${all.length} things looked at`);
    return bad;
  });
  ok(!bad.length, `${k}: ${c.w} x ${c.h}`, bad.join('; '));
  await ctx.close();
}).map((x) => x.catch((e) => ok(false, 'a page stopped', e.message.split('\n')[0]))));
await b.close();
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
