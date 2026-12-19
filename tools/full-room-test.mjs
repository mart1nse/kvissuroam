// A full room steers players to the other city (Martin 2 Dec 2026: "in the extreme case when one room is full, let
// players be diverted to the other one? or show a warning that server is full on the city card"): SERVER FULL on the
// full city's button in the garage, (FULL) on the city button while driving, and a pill offering the other city when
// this one is full and that one has room (src/fullnote.js), gone when the other is full too, put away by its ✕.
// Needs the dev server: npx vite --port 5198, then node tools/full-room-test.mjs [port=5198]
// No game server: the page's WebSocket is a fake lobby that answers SERVER FULL, the other room's /api/online made up.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198');
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const answer = (total, cap = 100) => ({ now: Date.now(), total, here: total, drv: 0, at: {}, waiting: 0, queue: 0, cap, players: [], more: 0, race: null });

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
// (parnu: Pärnu's room's answer, and the page opened with ?audru=1: three cities, 8 Dec 2026)
async function open({ full = true, other = answer(42), mobile = false, parnu = null } = {}) {
  const ctx = await browser.newContext(mobile ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
  const state = { other, parnu };
  await p.route('**/api/online*', (r) => r.fulfill({ json: { ...(new URL(r.request().url()).searchParams.get('city') === 'parnu' ? state.parnu : state.other), now: Date.now() } }));
  await p.addInitScript(({ full }) => {
    try { localStorage.setItem('kvissuroam.name', 'ElvaJonn'); localStorage.removeItem('kvissuroam.city'); } catch {}
    class FakeWS {
      constructor() {
        this.readyState = 0;
        setTimeout(() => {
          this.readyState = 1; this.onopen?.();
          this.onmessage?.({ data: JSON.stringify(full ? { t: 'full', q: 2, max: 100 } : { t: 'welcome', id: 'me', players: [] }) });
        }, 300);
      }
      send() {}
      close() { this.readyState = 3; }
    }
    window.WebSocket = FakeWS;
  }, { full });
  await p.goto(`http://localhost:${port}/?q=low&trees=old&lite=1${parnu ? '&audru=1&rapla=0' : '&audru=0'}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'menu', null, { timeout: 180000 });
  // (the other room's answer in, and the pill's next look at it: a phone gets there later)
  await p.waitForFunction(() => __game.board()?.online('tallinn') != null, null, { timeout: 60000 });
  await p.waitForTimeout(2500);
  return { p, state };
}
const look = (p) => p.evaluate(() => ({
  btn: [...document.querySelectorAll('#trackpick .tcity button')].map((b) => `${b.dataset.city}:${b.querySelector('small').textContent}${b.classList.contains('full') ? '!' : ''}`).join(' '),
  note: document.querySelector('#fullnote.on')?.textContent || '',
  pill: [...document.querySelectorAll('#trackpills [data-n]')].map((e) => e.textContent).join('|'),
}));

{
  const { p, state } = await open();
  let l = await look(p);
  check('garage: own full city says SERVER FULL', /tartu:SERVER FULL!/.test(l.btn), l.btn);
  check('garage: other city its count', /tallinn:ONLINE: 42(?!!)/.test(l.btn), l.btn);
  check('garage: pill offers Tallinn', /TARTU IS FULL · 2ND IN QUEUE · TALLINN HAS ROOM, 42 ONLINE.*GO TO TALLINN/.test(l.note), l.note);
  await p.screenshot({ path: '/tmp/claude-0/full-garage.png' });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.waitForTimeout(3000);
  l = await look(p);
  check('driving: pill still offers Tallinn', /GO TO TALLINN/.test(l.note), l.note);
  await p.screenshot({ path: '/tmp/claude-0/full-drive.png' });
  await p.click('#fullnote .x');
  await p.waitForTimeout(2500);
  l = await look(p);
  check('✕ puts it away', !l.note, l.note);
  // the other city fills up too: its button says so, no offer
  state.other = answer(100);
  await p.evaluate(() => __game.board()?.askOnline?.(true));
  await p.waitForTimeout(3000);
  l = await look(p);
  check('driving: city button (FULL) when the other is full', /\(FULL\)/.test(l.pill), l.pill);
  await p.context().close();
}
{
  const { p } = await open({ other: answer(100) });
  const l = await look(p);
  check('both full: both buttons SERVER FULL', /tartu:SERVER FULL!.*tallinn:SERVER FULL!/.test(l.btn), l.btn);
  check('both full: no offer', !l.note, l.note);
  await p.context().close();
}
{
  const { p } = await open({ full: false });
  const l = await look(p);
  check('room here: no SERVER FULL, no offer', !/FULL/.test(l.btn) && !l.note, `${l.btn} ${l.note}`);
  await p.context().close();
}
{
  const { p } = await open({ mobile: true });
  const l = await look(p);
  check('phone garage: pill offers Tallinn', /GO TO TALLINN/.test(l.note), l.note);
  const r = await p.evaluate(() => { const b = document.querySelector('#fullnote').getBoundingClientRect(); return [b.left, b.right]; });
  check('phone: pill inside the screen', r[0] >= 0 && r[1] <= 844, r.join(','));
  await p.screenshot({ path: '/tmp/claude-0/full-phone.png' });
  await p.context().close();
}
// three cities (?audru=1): the offer is the first other city with room, and none when both others are full
{
  const { p, state } = await open({ other: answer(100), parnu: answer(7) });
  await p.waitForFunction(() => __game.board()?.online('parnu') != null, null, { timeout: 60000 });
  await p.waitForTimeout(2500);
  let l = await look(p);
  check('three cities, Tallinn full too: the garage\'s buttons say so, Pärnu its count', /tartu:SERVER FULL!.*tallinn:SERVER FULL!.*parnu:ONLINE: 7(?!!)/.test(l.btn), l.btn);
  check('three cities, Tallinn full too: pill offers Pärnu', /TARTU IS FULL · 2ND IN QUEUE · PÄRNU HAS ROOM, 7 ONLINE.*GO TO PÄRNU/.test(l.note), l.note);
  // Tallinn has room again: it is offered first, as before
  state.other = answer(42);
  await p.evaluate(() => __game.board()?.askOnline?.(true));
  await p.waitForTimeout(3500);
  l = await look(p);
  check('three cities, both others with room: pill offers Tallinn', /TALLINN HAS ROOM, 42 ONLINE.*GO TO TALLINN/.test(l.note), l.note);
  // both others full: no offer
  state.other = answer(100); state.parnu = answer(100);
  await p.evaluate(() => __game.board()?.askOnline?.(true));
  await p.waitForTimeout(3500);
  l = await look(p);
  check('three cities, all full: no offer', !l.note, l.note);
  // the offer's button goes to the city it names
  state.parnu = answer(7);
  await p.evaluate(() => __game.board()?.askOnline?.(true));
  await p.waitForTimeout(3500);
  await p.click('#fullnote .go');
  // (the new page takes the city out of its address once the browser remembers it, src/city.js: asked of the page)
  await p.waitForFunction(() => document.body?.classList.contains('prn'), null, { timeout: 180000 }).catch(() => {});
  const to = await p.evaluate(() => ({ prn: document.body.classList.contains('prn'), kept: localStorage.getItem('kvissuroam.city') })).catch(() => null);
  check('three cities: GO TO PÄRNU goes to Pärnu', to?.prn && to.kept === 'parnu' && /audru=1/.test(p.url()), `${JSON.stringify(to)} ${p.url()}`);
  await p.context().close();
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
