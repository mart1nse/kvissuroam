// Players on a timed lap now get a tag in the online list (Martin 1 Dec 2026: "if somebody is on a velodrome hot lap or
// pirita hotlap add a similar [tag] like the lap record but a bit different ... PIRITA and VELODROME and then some icon
// which would indicate hotlapping"): "PIRITA" / "VELODROME" (Tartu: "TOOMEMÄGI") after a stopwatch (no HOTLAP word: Martin, later),
// from the flag their car already sends (src/net/multiplayer.js hotOf, src/net/people.js hotTag). No new messages.
// Needs the dev server: npx vite --port 5198, then node tools/hotlap-tag-test.mjs [port=5198] [out=dir]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const { toXZ } = await import('../src/race/velorules.js');
const VELO = toXZ(0, 0);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
// [id, name, x, z, hot]
const CASES = [
  ['tallinn', '&city=tallinn', [['d1', 'VeloVic', VELO[0], VELO[1], true], ['d2', 'KoseKai', 300, -200, true], ['d3', 'Cruiser', 320, -180, false]], { VeloVic: 'VELODROME', KoseKai: 'PIRITA', Cruiser: '' }],
  ['tartu', '', [['d1', 'Toomas', -200, 100, true], ['d2', 'Cruiser', -190, 110, false]], { Toomas: 'TOOMEMÄGI', Cruiser: '' }],
];
for (const [kind, ctx] of [['desktop 1280x720', { viewport: { width: 1280, height: 720 } }], ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }]]) {
  for (const [city, q, players, want] of CASES) {
    const p = await (await browser.newContext({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor })).newPage();
    p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
    await p.addInitScript((players) => {
      try { localStorage.setItem('kvissuroam.name', 'tester'); localStorage.removeItem('kvissuroam.city'); } catch {}
      class FakeWS {
        constructor() {
          this.readyState = 0;
          setTimeout(() => {
            this.readyState = 1; this.onopen?.();
            this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players: players.map(([id, name]) => ({ id, name, car: 'f40', w: 'map' })) }) });
            this.timer = setInterval(() => players.forEach(([id, , x, z, hot]) => this.onmessage?.({ data: JSON.stringify({ t: 's', id, p: [x, z, 40, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0.6, 0, 3000, 0, 0, 0, 0, 0, hot ? 8 : 0] }) })), 150);
          }, 300);
        }
        send() {}
        close() { clearInterval(this.timer); this.readyState = 3; }
      }
      window.WebSocket = FakeWS;
    }, players);
    await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1${q}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
    await p.evaluate(() => __game.startDriving());
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
    await p.waitForTimeout(3000);
    // (a car counts once its model is in: give the list a few seconds more)
    const n = Object.values(want).filter(Boolean).length;
    if (!kind.startsWith('phone')) await p.waitForFunction((n) => document.querySelectorAll('#people small.rec.hot').length >= n, n, { timeout: 10000 }).catch(() => {});
    const rows = await p.evaluate(() => [...document.querySelectorAll('#people .who li')].map((li) => ({ t: li.innerText.replace(/\s+/g, ' ').trim(), hot: li.querySelector('small.rec.hot')?.innerText.trim() || '', svg: !!li.querySelector('small.rec.hot svg') })));
    for (const [name, tag] of Object.entries(want)) {
      const r = rows.find((x) => x.t.includes(name));
      if (!r) { check(`${kind} ${city}: ${name} in the list`, kind.startsWith('phone'), 'not shown (phones list two or three)'); continue; }
      check(`${kind} ${city}: ${name} ${tag ? `tagged ${tag}` : 'no tag (free driving)'}`, r.hot === tag && (!tag || r.svg), JSON.stringify(r));
    }
    const fit = await p.evaluate(() => [...document.querySelectorAll('#people small.rec.hot')].every((e) => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && e.scrollWidth <= e.clientWidth + 1; }));
    check(`${kind} ${city}: tags inside the screen`, fit);
    if (out) await p.screenshot({ path: `${out}/${kind.replace(' ', '-')}-${city}.png` });
    await p.context().close();
  }
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
