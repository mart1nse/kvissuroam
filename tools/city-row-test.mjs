// The driving screen's buttons with three cities (?audru=1; Martin 9 Dec 2026, "Cities as separate row?"): the other
// two cities' buttons are a row of their own under the tracks' row, both ending at the right edge, and no button
// lies over the lap clock's lines, the top buttons, the online list's first line or a phone's pedals. With one
// other city (no flag) its button stays first in the tracks' row. In each city, on a phone at 844x390 and 800x304
// and on a computer at 1280x720. With a fourth city (?rapla=1, 12 Dec 2026) the same with three city buttons in
// that row, in each of the four cities.
//   node tools/city-row-test.mjs [port=5198] [only=tallinn: that city's pages alone] [out=dir for pictures]        (vite dev server; Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const port = arg('port', '5198'), out = arg('out', '');
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const b = await chromium.launch();
async function look(city, flag, w, h, touch) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.goto(`http://localhost:${port}/?${flag === 'rapla' ? 'audru=1&rapla=1&fin=0&' : flag ? 'audru=1&rapla=0&' : 'audru=0&'}city=${city}&name=Row&q=low&trees=old`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  await p.evaluate(() => { __game.setCar('w201', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 240000 });
  // DRIVE's own loading bar (17 Dec 2026) keeps the HUD hidden until the road is ready
  await p.waitForFunction(() => !document.body.classList.contains('drivego') && getComputedStyle(document.querySelector('#hud')).display !== 'none', null, { timeout: 240000 });
  await p.waitForTimeout(5000);
  const r = await p.evaluate(() => {
    const vis = (e) => { const s = getComputedStyle(e), q = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.05 && q.width > 2 && q.height > 2; };
    const shown = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) if (!vis(x)) return false; return true; };
    const box = (e, root, t) => { const q = e.getBoundingClientRect(); return { root, t: (t || e.textContent.trim()).slice(0, 24), x: q.left, y: q.top, r: q.right, b: q.bottom }; };
    const pills = [...document.querySelectorAll('#trackpills button')].filter(shown).map((e) => ({ ...box(e, 'pills'), city: e.classList.contains('city') }));
    const others = [];
    // (the clock's own letters, not its panel: each element's own text)
    for (const e of document.querySelectorAll('#lap *, #rxlap *, #people *')) {
      const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ').trim();
      if (own && shown(e)) others.push(box(e, e.closest('#lap, #rxlap, #people').id, own));
    }
    for (const e of document.querySelectorAll('#topbar button, [data-ctl]')) if (shown(e)) others.push(box(e, e.dataset.ctl ? 'pedal' : 'top', e.dataset.ctl || e.dataset.act));
    const hits = [];
    for (const a of pills) for (const c of others) { const ox = Math.min(a.r, c.r) - Math.max(a.x, c.x), oy = Math.min(a.b, c.b) - Math.max(a.y, c.y); if (ox > 1 && oy > 1) hits.push(`${a.t} over ${c.root} "${c.t}"`); }
    // (the online list's lines over a pedal)
    for (const a of others.filter((o) => o.root === 'people')) for (const c of others.filter((o) => o.root === 'pedal')) { const ox = Math.min(a.r, c.r) - Math.max(a.x, c.x), oy = Math.min(a.b, c.b) - Math.max(a.y, c.y); if (ox > 1 && oy > 1) hits.push(`list "${a.t}" over the ${c.t} pedal`); }
    return { pills, hits, w: innerWidth, rows: document.querySelector('#trackpills').classList.contains('rows') };
  });
  if (out) await p.screenshot({ path: `${out}/${city}${flag === 'rapla' ? '-rapla' : flag ? '' : '-noflag'}-${w}x${h}.png` });
  await ctx.close();
  return r;
}
const ONLY = arg('only', '');
for (const city of ['tartu', 'tallinn', 'parnu'].filter((c) => !ONLY || c === ONLY)) {
  for (const [w, h, touch] of [[844, 390, true], [800, 304, true], [1280, 720, false]]) {
    const r = await look(city, true, w, h, touch), nm = `${city} ${w}x${h}`;
    const cities = r.pills.filter((x) => x.city), tracks = r.pills.filter((x) => !x.city);
    check(`${nm}: two city buttons, a row of their own under the tracks'`, r.rows && cities.length === 2 && tracks.length >= 2 && Math.min(...cities.map((x) => x.y)) >= Math.max(...tracks.map((x) => x.b)), r.pills.map((x) => `${x.t}@${Math.round(x.x)},${Math.round(x.y)}`).join(' '));
    check(`${nm}: both rows end at the right edge, inside the screen`, Math.abs(Math.max(...cities.map((x) => x.r)) - Math.max(...tracks.map((x) => x.r))) < 1.5 && r.pills.every((x) => x.x >= 0 && x.r <= r.w));
    check(`${nm}: no button over the lap clock's lines, the top buttons, the online list or a pedal`, !r.hits.length, r.hits.join(' | '));
  }
}
// four cities (?rapla=1): three city buttons in the row under the tracks', in each city (Rapla has one track button)
for (const city of ['tartu', 'tallinn', 'parnu', 'rapla'].filter((c) => !ONLY || c === ONLY)) {
  for (const [w, h, touch] of [[844, 390, true], [800, 304, true], [1280, 720, false]]) {
    const r = await look(city, 'rapla', w, h, touch), nm = `${city} ${w}x${h}, ?rapla=1`;
    const cities = r.pills.filter((x) => x.city), tracks = r.pills.filter((x) => !x.city);
    check(`${nm}: three city buttons, a row of their own under the tracks'`, r.rows && cities.length === 3 && tracks.length >= 1 && new Set(cities.map((x) => Math.round(x.y))).size === 1 && Math.min(...cities.map((x) => x.y)) >= Math.max(...tracks.map((x) => x.b)), r.pills.map((x) => `${x.t}@${Math.round(x.x)},${Math.round(x.y)}`).join(' '));
    check(`${nm}: both rows end at the right edge, inside the screen`, Math.abs(Math.max(...cities.map((x) => x.r)) - Math.max(...tracks.map((x) => x.r))) < 1.5 && r.pills.every((x) => x.x >= 0 && x.r <= r.w));
    check(`${nm}: no button over the lap clock's lines, the top buttons, the online list or a pedal`, !r.hits.length, r.hits.join(' | '));
  }
}
// one other city (the flag off, as everybody has it today): its button first in the tracks' one row, as before
for (const [city, w, h, touch] of [['tartu', 844, 390, true], ['tallinn', 1280, 720, false]].filter(([c]) => !ONLY || c === ONLY)) {
  const r = await look(city, false, w, h, touch), nm = `${city} ${w}x${h}, no flag`;
  const ys = new Set(r.pills.map((x) => Math.round(x.y)));
  check(`${nm}: one row, the city button first`, !r.rows && ys.size === 1 && r.pills[0]?.city && r.pills.filter((x) => x.city).length === 1, r.pills.map((x) => `${x.t}@${Math.round(x.x)},${Math.round(x.y)}`).join(' '));
  check(`${nm}: no button over the lap clock's lines, the top buttons, the online list or a pedal`, !r.hits.length, r.hits.join(' | '));
}
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
