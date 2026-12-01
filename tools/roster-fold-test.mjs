// The online list on the big map folds to its head line (Martin 1 Dec 2026: "add possibility to collapse online
// players list when map open"). A tap on the head folds or opens it; the choice is kept in this browser
// (kvissuroam.rosterFold, the player's own, no city). Folded: only the count line (and the other city's line with
// GO under ?tln=1); open: as before.
// Needs the dev server: npx vite --port 5198, then node tools/roster-fold-test.mjs [port=5198] [out=dir]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const SAVED = {};

const HERE = [['aivar', 'map'], ['Frank', 'map'], ['tarmo', 'map'], ['CrystalKoi', 'garage']];
const players = HERE.map(([name, w], k) => ({ id: `d${k}`, name, car: ['impreza', 'f40', 'm3', 'cgt'][k], w }));
const THERE = [
  { name: 'PiritaPete', car: 'f40', drv: true, at: 'drv' }, { name: 'kose', car: 'm3', drv: true, at: 'drv' },
  { name: 'Lasnamae', car: 'impreza', drv: false, at: 'garage' }, { name: 'Sleepy', car: 'm3', drv: false, at: 'away' },
];
const otherAnswer = { now: Date.now(), total: 4, here: 3, drv: 2, at: { drv: 2, garage: 1, away: 1 }, waiting: 0, queue: 0, cap: 100, players: THERE, more: 0, race: null };

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(ctx, query) {
  const p = await (await browser.newContext(ctx)).newPage();
  p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
  const asked = [];
  await p.route('**/api/online*', (r) => { asked.push(r.request().url()); return r.fulfill({ json: otherAnswer }); });
  await p.addInitScript(({ players, saved }) => {
    try { localStorage.setItem('kvissuroam.name', 'ElvaJonn'); localStorage.removeItem('kvissuroam.city'); if (saved != null) localStorage.setItem('kvissuroam.rosterFold', saved); } catch {}
    class FakeWS {
      constructor() {
        this.readyState = 0;
        setTimeout(() => {
          this.readyState = 1; this.onopen?.();
          this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players }) });
          let tick = 0;
          this.timer = setInterval(() => {
            tick++;
            players.forEach((pl, k) => {
              if (pl.w !== 'map') return;
              const pose = [-200 + k * 12 + tick * 0.2, 100 + (k % 5) * 9, 40, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0.6, 0, 3000, 0, 0, 0, 0, 0, 0];
              this.onmessage?.({ data: JSON.stringify({ t: 's', id: pl.id, p: pose }) });
            });
          }, 150);
        }, 300);
      }
      send() {}
      close() { clearInterval(this.timer); this.readyState = 3; }
    }
    window.WebSocket = FakeWS;
  }, { players, saved: SAVED.v ?? null });
  await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1${query}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { window.__draw = __game.renderer.render; __game.renderer.render = () => {}; });
  await p.waitForTimeout(4000);
  return { p, asked };
}
const shot = async (p, name) => {
  if (!out) return;
  await p.evaluate(() => { __game.renderer.render = window.__draw; });
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}.png` });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
};

const box = (p) => p.evaluate(() => { const r = document.querySelector('#roster'); const b = r.getBoundingClientRect();
  return { fold: r.classList.contains('fold'), h: Math.round(b.height), w: Math.round(b.width), rows: [...r.querySelectorAll('li')].filter((l) => l.offsetParent).length,
    go: !!document.querySelector('#roster h4.oc button')?.offsetParent, saved: localStorage.getItem('kvissuroam.rosterFold'), map: !document.querySelector('#bigmap').classList.contains('hidden') }; });
for (const [kind, ctx] of [['desktop 1440x900', { viewport: { width: 1440, height: 900 } }],
  ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  const phone = kind.startsWith('phone');
  SAVED.v = null;
  const { p } = await open({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor }, '&tln=1');
  await p.evaluate(() => __game.openMap()); await p.waitForTimeout(800);
  const a = await box(p);
  check(`${kind}: opens unfolded the first time`, !a.fold && a.rows >= 5, JSON.stringify(a));
  await shot(p, `${kind.replace(' ', '-')}-open`);
  if (phone) await p.tap('#roster h4.hd'); else await p.click('#roster h4.hd');
  await p.waitForTimeout(400);
  const b = await box(p);
  check(`${kind}: a tap on the head folds it to its head lines`, b.fold && b.rows === 0 && b.h < 80 && b.h < a.h, JSON.stringify(b));
  check(`${kind}: the other city's GO still there folded`, b.go, JSON.stringify(b));
  check(`${kind}: the map stays open (the tap does not reach the map)`, b.map, JSON.stringify(b));
  check(`${kind}: kept in this browser`, b.saved === '1', JSON.stringify(b));
  await shot(p, `${kind.replace(' ', '-')}-folded`);
  // shut the map and open it again
  await p.keyboard.press('KeyM'); await p.waitForTimeout(400);
  await p.evaluate(() => __game.openMap()); await p.waitForTimeout(800);
  const c = await box(p);
  check(`${kind}: map shut and opened again: still folded`, c.fold && c.rows === 0, JSON.stringify(c));
  SAVED.v = c.saved;
  await p.context().close();
  const { p: q } = await open({ ...ctx }, '&tln=1');
  await q.evaluate(() => __game.openMap()); await q.waitForTimeout(800);
  const d = await box(q);
  check(`${kind}: a new page: still folded`, d.fold && d.rows === 0, JSON.stringify(d));
  if (phone) await q.tap('#roster h4.hd'); else await q.click('#roster h4.hd');
  await q.waitForTimeout(400);
  const e = await box(q);
  check(`${kind}: a second tap opens it again`, !e.fold && e.rows >= 5 && e.saved === '0', JSON.stringify(e));
  await q.context().close();
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
