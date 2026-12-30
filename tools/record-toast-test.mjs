// Somebody else's car record in this room says which track it is on (Martin 1 Dec 2026: "when somebody sets a lap
// record then it does not show on which track"): "ALPHAWAVE · F40 RECORD ON THE VELODROME 0:16.187" (src/net/multiplayer.js).
// The same record's tag in the online list names the track too (Martin 1 Dec: "show if its velodrome or pirita"):
// "F40 · VELODROME RECORD 0:16.187".
// Needs the dev server: npx vite --port 5198, then node tools/record-toast-test.mjs [port=5198] [out=dir] [only=desktop|phone]
// No game server: the page's WebSocket is a fake lobby that sends one board message with a record.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const row = (car, name, ms) => ({ car, name, ms, at: new Date().toISOString() });
const board = (part) => ({ v: 6, track: 'toomemagi', day: '2026-12-01', laps: 1, allTime: [], today: [], recent: [], inputs: [], refs: [], raadi: { laps: 0, allTime: [], today: [], recent: [], inputs: [] }, velo: { laps: 0, allTime: [], today: [], recent: [], inputs: [] }, drag: { laps: 0, allTime: [], today: [], recent: [], inputs: [] }, ...part });
const CASES = [
  ['tartu', '', { board: board({ allTime: [row('f40', 'AlphaWave', 76500)] }), lap: row('f40', 'AlphaWave', 76500) }, /ALPHAWAVE · F40 RECORD ON TOOMEMÄGI 1:16\.50/, 'F40 · TOOMEMÄGI RECORD 1:16.50'],
  ['tartu', '', { board: board({ raadi: { laps: 1, allTime: [row('f40', 'Rally', 301234)], today: [], recent: [], inputs: [] } }), run: { ...row('f40', 'Rally', 301234), track: 'raadi' } }, /RALLY · F40 RECORD ON MAJORAADI 5:01\.23/, 'F40 · MAJORAADI RECORD 5:01.23'],
  ['tallinn', '&city=tallinn', { board: board({ allTime: [row('f40', 'Kose', 95120)] }), lap: row('f40', 'Kose', 95120) }, /KOSE · F40 RECORD ON PIRITA-KOSE 1:35\.12/, 'F40 · PIRITA-KOSE RECORD 1:35.12'],
  ['tallinn', '&city=tallinn', { board: board({ velo: { laps: 1, allTime: [row('f40', 'AlphaWave', 16187)], today: [], recent: [], inputs: [] } }), run: { ...row('f40', 'AlphaWave', 16187), track: 'velo' } }, /ALPHAWAVE · F40 RECORD ON THE VELODROME 0:16\.187/, 'F40 · VELODROME RECORD 0:16.187'],
];
for (const [kind, ctx] of [['desktop 1280x720', { viewport: { width: 1280, height: 720 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  if (arg('only', '') && !kind.startsWith(arg('only', ''))) continue;
  for (const [city, q, msg, want, tag] of CASES) {
    const p = await (await browser.newContext({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor })).newPage();
    p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
    const who = (msg.lap || msg.run).name;
    await p.addInitScript((who) => {
      try { localStorage.setItem('kvissuroam.name', 'tester'); localStorage.removeItem('kvissuroam.city'); } catch {}
      class FakeWS {
        constructor() { this.readyState = 0; window.__ws = this; setTimeout(() => { this.readyState = 1; this.onopen?.(); this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players: [{ id: 'd1', name: who, car: 'f40', w: 'map' }] }) });
          this.timer = setInterval(() => this.onmessage?.({ data: JSON.stringify({ t: 's', id: 'd1', p: [-200, 100, 40, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0.6, 0, 3000, 0, 0, 0, 0, 0, 0] }) }), 150); }, 300); }
        send() {}
        close() { this.readyState = 3; }
      }
      window.WebSocket = FakeWS;
    }, who);
    await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1${q}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
    await p.evaluate(() => __game.startDriving());
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
    // (once the driving screen is really there: under DRIVE's bar the message has no size, and every check on its place passed)
    await p.waitForFunction(() => document.querySelector('#toast').offsetParent && [...document.querySelectorAll('#lap, #velo, #stage')].some((e) => e.offsetParent), null, { timeout: 60000 }).catch(() => {});
    await p.waitForTimeout(2500);
    await p.evaluate((m) => window.__ws.onmessage({ data: JSON.stringify({ t: 'board', ...m }) }), msg);
    await p.waitForTimeout(300);
    const t = await p.evaluate(() => { const e = document.querySelector('#toast'); const r = e.getBoundingClientRect(); return { t: e.textContent, l: r.left, r: r.right, w: innerWidth, sw: e.scrollWidth, cw: e.clientWidth }; });
    check(`${kind} ${city}: ${want.source.replace(/\\/g, '')}`, want.test(t.t), t.t);
    check(`${kind} ${city}: inside the screen`, t.r > t.l && t.l >= 0 && t.r <= t.w && t.sw <= t.cw + 1, JSON.stringify(t));
    // on a computer it stands clear of the lap clock's panel and the city buttons (30 Dec 2026)
    if (kind.startsWith('desktop')) {
      const hit = await p.evaluate(() => { const b = document.querySelector('#toast').getBoundingClientRect(); return ['#lap', '#trackpills', '#recnote.on'].filter((q) => { const e = document.querySelector(q); if (!e?.offsetParent) return false; const r = e.getBoundingClientRect(); return r.left < b.right && r.right > b.left && r.top < b.bottom && r.bottom > b.top; }); });
      check(`${kind} ${city}: clear of the clock and the buttons`, !hit.length, hit.join(' '));
    }
    // the online list's tag (desktop: car, track and time; phones: the track and time under the name)
    await p.waitForTimeout(1500);
    const lt = await p.evaluate(() => [...document.querySelectorAll('#people small.rec')].map((e) => e.innerText.replace(/\s+/g, ' ').trim()));
    const tg = kind.startsWith('phone') ? tag.split(' · ')[1] : tag;
    check(`${kind} ${city}: the list says ${tg}`, lt.includes(tg), lt.join(' | '));
    if (out) await p.screenshot({ path: `${out}/${kind.replace(' ', '-')}-${city}-${msg.run?.track || 'lap'}.png` });
    await p.context().close();
  }
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
