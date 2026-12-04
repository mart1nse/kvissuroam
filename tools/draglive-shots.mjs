// Who drag races at Ülenurme now, on the page (src/race/draglive.js, Martin 3 Dec 2026): the desktop column under the
// track pills, the ÜLENURME pill's count and dot, the big map's rows (desktop only; phones show none), and RACE on a waiting driver
// putting the car on the other line of their pair and telling the server whom it came for.
// Needs the dev server: npx vite --port 5198, then node tools/draglive-shots.mjs [port=5198] [out=dir]
// No game server: the page's WebSocket is a fake lobby that says what the strip's pairs are.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const HERE = [['ChromeLynx', 'f40'], ['CosmicSwan', 'm3'], ['NeonWalrus', 'impreza'], ['PixelHeron', 'cgt'], ['SolarBadger', 'w201'], ['VelvetMoose', 'f40']];
const players = HERE.map(([name, car], k) => ({ id: `d${k}`, name, car, w: 'map', dg: 1 }));
const P = (k, run = 0, w = 0) => ({ id: `d${k}`, name: HERE[k][0], run, ...(w ? { w: 1 } : {}) });
// Lynx and Swan racing, Walrus waiting alone in the right lane, Heron's practice
const LANES = { t: 'drag', op: 'lanes', p: [[P(0, 1), P(1, 1)], [P(2), null], [null, P(3, 1)]] };
// Lynx and Swan raced before (Lynx leads their series 2-1: Martin 4 Dec 2026, two numbers a pair when they rematch)
const GO0 = { t: 'drag', op: 'go', run: 'r0', l: ['d0', 'd1'] };
const HIST0 = { t: 'drag', op: 'hist', e: { id: 8, at: new Date().toISOString(), k: 'd', sc: [2, 1], l: [{ name: 'ChromeLynx', car: 'f40', et: 11.5, rt: 0.2, tot: 11.7, win: 1 }, { name: 'CosmicSwan', car: 'm3', et: 12.1, rt: 0.3, tot: 12.4, win: 0 }] } };
// Badger beat Moose a moment ago (a new strip best), Moose leading their series 3-2 (lanes swapped: Moose's count second)
const HIST = { t: 'drag', op: 'hist', e: { id: 9, at: new Date().toISOString(), k: 'd', sc: [2, 3], l: [{ name: 'SolarBadger', car: 'w201', et: 11.204, rt: 0.21, tot: 11.414, win: 1 }, { name: 'VelvetMoose', car: 'f40', et: 11.87, rt: 0.35, tot: 12.22, win: 0, red: 0 }] } };

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(ctx) {
  const p = await (await browser.newContext(ctx)).newPage();
  p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
  await p.route('**/api/online*', (r) => r.fulfill({ json: { now: Date.now(), total: 0, here: 0, players: [] } }));
  await p.addInitScript(({ players }) => {
    try { localStorage.setItem('kvissuroam.name', 'ElvaJonn'); localStorage.removeItem('kvissuroam.city'); } catch {}
    window.__sent = [];
    class FakeWS {
      constructor() {
        this.readyState = 0;
        window.__ws = this;
        setTimeout(() => {
          this.readyState = 1; this.onopen?.();
          this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players }) });
          let tick = 0;
          this.timer = setInterval(() => {
            tick++;
            players.forEach((pl, k) => {
              const pose = [-200 + k * 12 + tick * 0.2, 100 + (k % 5) * 9, 40, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0.6, 0, 3000, 0, 0, 0, 0, 0, 0];
              this.onmessage?.({ data: JSON.stringify({ t: 's', id: pl.id, p: pose }) });
            });
          }, 150);
        }, 300);
      }
      send(s) { try { const m = JSON.parse(s); if (m.t === 'drag') window.__sent.push(m); } catch {} }
      close() { clearInterval(this.timer); this.readyState = 3; }
    }
    window.WebSocket = FakeWS;
  }, { players });
  await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1&tln=0`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { window.__draw = __game.renderer.render; __game.renderer.render = () => {}; });
  await p.waitForTimeout(3000);
  // (the board's strip best: just over Badger's ET, so his run glows)
  await p.evaluate(() => __ws.onmessage({ data: JSON.stringify({ t: 'board', board: { allTime: [], today: [], drag: { allTime: [{ ms: 11290, name: 'Someone', car: 'f40' }] } } }) }));
  await p.evaluate(({ LANES, HIST, GO0, HIST0 }) => { for (const m of [GO0, HIST0, LANES, HIST]) __ws.onmessage({ data: JSON.stringify(m) }); }, { LANES, HIST, GO0, HIST0 });
  await p.waitForTimeout(1200);
  return p;
}
const shot = async (p, name) => {
  if (!out) return;
  await p.evaluate(() => { __game.renderer.render = window.__draw; });
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}.png` });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
};
// RACE pressed: on the other line of Walrus's pair (he waits in the right lane, 0), and 'in' with to: d2 once ready
async function raced(p, kind) {
  const ok = await (async () => {
    for (let i = 0; i < 120; i++) {
      const s = await p.evaluate(() => ({ ph: __game.drag().phase, lane: __game.drag().lane, sent: __sent.filter((m) => m.op === 'in') }));
      if (s.ph === 'line' && s.lane === 1 && s.sent.some((m) => m.l === 1 && m.to === 'd2')) return s;
      await p.waitForTimeout(500);
    }
    return p.evaluate(() => ({ ph: __game.drag().phase, lane: __game.drag().lane, sent: __sent }));
  })();
  check(`${kind}: RACE puts the car on the left line and asks for Walrus's pair`, ok.ph === 'line' && ok.lane === 1 && ok.sent.some((m) => m.to === 'd2'), JSON.stringify(ok));
}

for (const [kind, ctx] of [['desktop 1440x900', { viewport: { width: 1440, height: 900 } }], ['desktop 1280x720', { viewport: { width: 1280, height: 720 } }],
  ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  const phone = kind.startsWith('phone');
  const p = await open({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor });
  const tag = kind.replace(' ', '-');
  if (!phone) {
  const pill = await p.evaluate(() => { const b = document.querySelector('#trackpills [data-act="track-drag"]'); return b ? [b.textContent, b.classList.contains('dlw')] : null; });
  check(`${kind}: the ÜLENURME pill: 4 hold a lane, a dot for Walrus waiting`, pill && pill[0].includes('ÜLENURME (4)') && pill[1], JSON.stringify(pill));
  }
  if (!phone) {
    const col = await p.evaluate(() => { const c = document.getElementById('draglive'); return c && !c.classList.contains('hidden') ? { t: c.innerText, r: c.getBoundingClientRect().toJSON(), pills: document.getElementById('trackpills').getBoundingClientRect().bottom, race: !!c.querySelector('table.dlt [data-dlr="d2"]') } : null; });
    check(`${kind}: the column: racing, practice, the result (strip best), Walrus waiting with RACE`, col && /RACING/.test(col.t) && /ChromeLynx/.test(col.t) && /PRACTICE/.test(col.t) && /STRIP BEST/.test(col.t) && /11\.204/.test(col.t) && /WAITING FOR OPPONENT/.test(col.t) && col.race, col?.t);
    const sc = await p.evaluate(() => [...document.querySelectorAll('#draglive tbody')].map((b) => [b.className, [...b.querySelectorAll('td.sc')].map((t) => t.textContent).join('-')]).filter((x) => x[1].replace(/-/g, '')));
    check(`${kind}: series scores, two numbers a pair: racing Lynx 2 Swan 1, done Badger 2 Moose 3`, JSON.stringify(sc) === JSON.stringify([['run', '2-1'], ['done best', '2-3']]), JSON.stringify(sc));
    check(`${kind}: under the track pills, on the right`, col && col.r.top >= col.pills && col.r.right > 1200 * (ctx.viewport.width / 1440), JSON.stringify(col?.r));
    await shot(p, `${tag}-column`);
    await p.evaluate(() => __game.openMap());
    await p.waitForTimeout(800);
    const rs = await p.evaluate(() => document.querySelector('#roster .dlr')?.innerText || '');
    check(`${kind}: the big map's list has the same rows`, /ÜLENURME DRAG/.test(rs) && /WAITING FOR OPPONENT/.test(rs), rs);
    await shot(p, `${tag}-map`);
    await p.evaluate(() => document.querySelector('#roster [data-dlr="d2"]').click());
    await p.waitForTimeout(500);
    check(`${kind}: RACE on the big map closes it`, await p.evaluate(() => !__game.bigmap().isOpen));
    await raced(p, kind);
    await shot(p, `${tag}-raced`);
  } else {
    // (Martin 3 Dec 2026: "mobile does not need it")
    check(`${kind}: phones: no drag column, no line`, await p.evaluate(() => { const c = document.getElementById('draglive'); return (!c || getComputedStyle(c).display === 'none') && !document.querySelector('#people .dl'); }));
    await shot(p, `${tag}-none`);
  }
  await p.context().close();
}
await browser.close();
console.log(bad ? `FAILED: ${bad}` : 'OK: the live drag column, pill, big map rows, phone line and RACE');
process.exit(bad ? 1 : 0);
