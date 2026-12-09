// The other city's players in the online list (Martin 30 Nov 2026: "it would actually be nice to see online players
// from the other room too ... on map you can show it just as a list of tallinn, you can navigate to tallinn from that
// part"; "do not add anything visible yet to the tartu part"): only with ?tln=1. Read from the other room's
// /api/online, the answer the city button's count already comes from (no new request), listed after everyone here
// under a TALLINN · N line that takes you there (desktop; phones' list has no room); on the big map under this city's names with a GO button.
// Without ?tln=1: nothing asked of the other room, nothing shown.
// Needs the dev server: npx vite --port 5198, then node tools/other-city-list-test.mjs [port=5198] [out=dir]
// No game server: the page's WebSocket is a fake lobby, the other room's /api/online a made-up answer.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), out = arg('out', '');
if (out) fs.mkdirSync(out, { recursive: true });
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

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
  await p.addInitScript(({ players }) => {
    try { localStorage.setItem('kvissuroam.name', 'ElvaJonn'); localStorage.removeItem('kvissuroam.city'); } catch {}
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
  }, { players });
  await p.goto(`http://localhost:${port}/?audru=0&q=low&trees=old&lite=1${query}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { window.__draw = __game.renderer.render; __game.renderer.render = () => {}; });
  await p.waitForTimeout(4000);
  return { p, asked };
}
// (gone to Tallinn: the new page drops ?city= from its address, the city it is in is kept in the browser)
const inTallinn = (p) => p.evaluate(() => localStorage.getItem('kvissuroam.city') === 'tallinn').catch(() => false);
const shot = async (p, name) => {
  if (!out) return;
  await p.evaluate(() => { __game.renderer.render = window.__draw; });
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}.png` });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
};
const hud = (p) => p.evaluate(() => [...document.querySelectorAll('#people .who:not(.st) li')]
  .map((li) => ({ t: li.textContent.trim(), cls: li.className, top: li.getBoundingClientRect().top, id: li.dataset.id || '' })).sort((a, b) => a.top - b.top));

// ---- Tartu with ?tln=0 (Tallinn off; since the launch, 1 Dec, the flag is on unless it says 0): as before
{
  const { p, asked } = await open({ viewport: { width: 1440, height: 900 } }, '&tln=0');
  const rows = await hud(p);
  check('no flag: nothing asked of the other room', !asked.some((u) => u.includes('city=tallinn')), asked.join(' '));
  check('no flag: no other city in the list', !rows.some((r) => /city|oc/.test(r.cls)), rows.map((r) => r.t).join(', '));
  await p.keyboard.press('KeyM');
  await p.waitForTimeout(800);
  const roster = await p.evaluate(() => document.querySelector('#roster')?.innerHTML || '');
  check('no flag: big map lists only this city', !roster.includes('TALLINN') && !roster.includes('data-city'));
  await p.context().close();
}

// ---- Tartu with ?tln=1, desktop and phones
for (const [kind, ctx] of [['desktop 1440x900', { viewport: { width: 1440, height: 900 } }], ['desktop 1280x720', { viewport: { width: 1280, height: 720 } }],
  ['phone 844x390', { ...devices['Pixel 7'], viewport: { width: 844, height: 390 } }], ['phone 800x304', { ...devices['Pixel 7'], viewport: { width: 800, height: 304 } }]]) {
  const phone = kind.startsWith('phone');
  const { p, asked } = await open({ ...ctx, deviceScaleFactor: out ? 2 : ctx.deviceScaleFactor }, '&tln=1');
  check(`${kind}: the other room asked (its /api/online, as for the count)`, asked.some((u) => u.includes('/api/online') && u.includes('city=tallinn')), `${asked.length} asked`);
  const rows = await hud(p);
  const names = rows.map((r) => r.t);
  const ci = rows.findIndex((r) => r.cls === 'city');
  if (!phone) check(`${kind}: a TALLINN · 3 line (the one away not counted)`, ci >= 0 && /^TALLINN · 3/.test(rows[ci].t), names.join(' | '));
  const oc = rows.filter((r) => r.cls.includes('oc')).map((r) => r.t.split(' ')[0]);
  const expect = ['Lasnamae', 'kose', 'PiritaPete'];
  if (!phone) {
    check(`${kind}: its names after the line, the garage first (Martin 30 Nov), then drivers A to Z, none away`, JSON.stringify(oc) === JSON.stringify(expect), oc.join(', '));
    check(`${kind}: the other city at the far end from YOU (on top, over this city's greyed)`, ci === 0 && rows.findIndex((r) => r.t.startsWith('CrystalKoi')) > oc.length, names.join(' | '));
  } else check(`${kind}: phones: the HUD list stays this city's (no room; the city button has the count)`, !rows.some((r) => /city|oc/.test(r.cls)), names.join(' | '));
  check(`${kind}: its rows are not buttons to watch`, rows.filter((r) => /city|oc/.test(r.cls)).every((r) => !r.id));
  // (both cities in the count, this one's and the other's under it, the other's a button: Martin 2 Dec 2026)
  const n = await p.evaluate(() => [document.querySelector('#people .count span').textContent, document.querySelector('#people .count .split').textContent, !!document.querySelector('#people .count .split b[data-city="tallinn"]')]);
  check(`${kind}: the count is both cities', split under it, TLN a button`, n[0] === '8 ONLINE' && n[1] === '5 TARTU3 TLN' && n[2], n.join(' | '));
  if (kind === 'phone 800x304') {
    await shot(p, `${kind.replace(' ', '-')}-hud`);
    // the TLN under the count, tapped
    await p.locator('#people .count .split b').tap();
    await p.waitForURL(/drive=1/, { timeout: 15000 }).catch(() => {});
    check(`${kind}: TLN under the count, tapped, goes to Tallinn`, await inTallinn(p), p.url());
    await p.context().close();
    continue;
  }
  await shot(p, `${kind.replace(' ', '-')}-hud`);
  // big map
  await p.evaluate(() => __game.openMap());
  await p.waitForTimeout(800);
  const r = await p.evaluate(() => ({ h: [...document.querySelectorAll('#roster h4')].map((e) => e.textContent), oc: [...document.querySelectorAll('#roster li.oc')].map((e) => e.textContent), go: !!document.querySelector('#roster h4.oc button[data-city="tallinn"]') }));
  check(`${kind}: big map: TALLINN · 3 ONLINE with GO, its names as a list`, r.h.some((t) => t.startsWith('TALLINN · 3 ONLINE')) && r.go && r.oc.length === 3, JSON.stringify(r));
  await shot(p, `${kind.replace(' ', '-')}-map`);
  if (kind === 'desktop 1440x900') {
    // GO: off to Tallinn, the way the city button goes
    await p.click('#roster h4.oc button');
    await p.waitForURL(/drive=1/, { timeout: 15000 }).catch(() => {});
    check(`${kind}: GO on the big map goes to Tallinn`, await inTallinn(p), p.url());
  }
  if (kind === 'phone 844x390') {
    // GO on the big map, tapped
    await p.locator('#roster h4.oc button').tap();
    await p.waitForURL(/drive=1/, { timeout: 15000 }).catch(() => {});
    check(`${kind}: GO on the big map, tapped, goes to Tallinn`, await inTallinn(p), p.url());
  }
  if (kind === 'desktop 1280x720') {
    // the TALLINN line in the HUD list, clicked
    await p.keyboard.press('KeyM');
    await p.waitForTimeout(500);
    await p.locator('#people li.city b').click();
    await p.waitForURL(/drive=1/, { timeout: 15000 }).catch(() => {});
    check(`${kind}: the TALLINN line in the list goes to Tallinn`, await inTallinn(p), p.url());
  }
  await p.context().close();
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
