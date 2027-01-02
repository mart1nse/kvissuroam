// On an iPhone each page of the game gets a process of its own, the page before it gone with all it held: the game stands at two addresses, / and /play, and every change of page goes to the
// other one (goPage in src/iphone.js, the first script of index.html, public/turned.html, tools/vite-second.mjs).
//   node --import ./tools/draw-nothing.mjs tools/second-page-test.mjs [only=city|again|died|old|turned|other] [port=5198]
//     (dev server: npx vite --port 5198; or the built game, whose garage stands over the change of city as well: npm run build, npx wrangler dev --port 8787, port=8787. A minute a part, side by side)
// Chromium knows that header too and starts such a page anew, its name gone. That is looked at here, and all that could go wrong on the way: round and round, the page before taken for one that
// died or for ANOTHER TAB, a wrong address. How much Safari's engine lets go of is weighed apart (/mnt/project-files/perf/webkit-iphone, README).
import { launch, SAFARI, ANDROID } from './iphone-page.mjs';
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const only = arg('only', ''), PORT = +arg('port', 5198), WS = `http://localhost:${PORT}`, part = (k) => !only || only === k;
let failed = 0;
const ok = (good, what, more = '') => { if (!good) failed++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${good || !more ? '' : ` (${typeof more === 'string' ? more : JSON.stringify(more)})`}`); };
const b = await launch();

// a page, and what each page of the game in it found as it began: where, its tab's name, the last one's marks
async function open({ ua = SAFARI, w = 844, h = 390, touch = true, q = '' } = {}) {
  const ctx = await b.newContext({ userAgent: ua || undefined, viewport: { width: w, height: h }, screen: { width: Math.min(w, h), height: Math.max(w, h) }, isMobile: touch, hasTouch: touch, deviceScaleFactor: 1 });
  const p = await ctx.newPage(), told = [];
  p.on('pageerror', (e) => ok(false, `no error on the page: ${e.message}`));
  await p.routeWebSocket((u) => !u.port || +u.port !== PORT || /\/api\//.test(u.pathname), () => {});      // (nobody online; the dev server's own stays)
  await ctx.exposeBinding('__tell', (_, x) => { told.push(x); });
  await ctx.addInitScript(() => {
    Object.defineProperty(Navigator.prototype, 'webdriver', { get: () => false });      // (the crash guard keeps no marks on a test's page)
    if (window === top) __tell({ path: location.pathname, city: new URLSearchParams(location.search).get('city') || '', name: window.name, mark: sessionStorage.getItem('kvissuroam.alive2') });
  });
  await p.goto(`${WS}/${q}`, { waitUntil: 'commit', timeout: 120000 });
  return { ctx, p, told };
}
const garage = (f) => f.waitForFunction(() => window.__game?.mode === 'menu' && document.getElementById('loading')?.classList.contains('hidden') && !document.documentElement.classList.contains('ghosted'), null, { timeout: 180000 });
// (a page of Tartu's has none of the other cities' names on its body)
const road = (f, city) => f.waitForFunction((c) => window.__game?.mode === 'drive' && (c === 'rapla' ? document.body.classList.contains('rpl') : !/\b(rpl|prn|tln|hml|hel|riga)\b/.test(document.body.className)) && !document.documentElement.classList.contains('ghosted') && document.getElementById('loading').classList.contains('hidden'), city, { timeout: 180000 });
// to another city by the garage's own buttons
async function drive(f, city) {
  await f.evaluate(() => document.querySelector('#gmap [data-l=ee]').click());
  await f.waitForFunction((c) => document.querySelector(`#gmap [data-town=${c}]`), city, { timeout: 20000 });
  await f.evaluate((c) => document.querySelector(`#gmap [data-town=${c}]`).click(), city);
  await f.waitForTimeout(600);
  await f.evaluate(() => document.querySelector('#drive').click()).catch(() => {});      // (the page goes under it)
}
// how the page stands: its address, whether it thinks another tab plays, and what it has kept of the pages before
const now = (f) => f.evaluate(() => ({ at: location.pathname + location.hash, second: !!window.__page?.second, used: !!window.__page?.used, back: history.length, aside: !document.getElementById('othertab').classList.contains('hidden'),
  died: ['kvissuroam.early', 'kvissuroam.glLosses', 'kvissuroam.gfxCap2'].filter((k) => localStorage.getItem(k)), went: sessionStorage.getItem('kvissuroam.went'), pages: +sessionStorage.getItem('kvissuroam.pages'), lost: JSON.parse(localStorage.getItem('kvissuroam.glLosses') || '[]').length }));
const fresh = (t) => t.name === '' && !t.mark;
const paths = (told) => told.map((t) => t.path).join(' ');

if (part('city')) {
  const { ctx, p, told } = await open();
  await garage(p);
  let s = await now(p);
  const back = s.back;
  ok(told.length === 1 && s.at === '/' && !s.second && !s.used, 'a first page stays where it is', [told, s]);
  await p.waitForTimeout(11000);      // (the crash guard writes its mark every 10 s)
  ok(await p.evaluate(() => !!sessionStorage.getItem('kvissuroam.alive2')), 'and has the mark of a page that is on the screen');
  await drive(p, 'rapla'); await road(p, 'rapla'); s = await now(p);
  ok(paths(told) === '/ /play' && fresh(told[1]), 'another city comes from the second address, in a process of its own, the last page\'s mark gone', told);
  ok(s.at === '/' && s.second && !s.used && s.back === back, 'its address is the game\'s own, and it has the first one\'s place in the tab', s);
  ok(!s.aside && !s.died.length, 'the page before is no other tab, nor one that died', s);
  await p.waitForTimeout(11000);
  await p.evaluate(() => document.querySelector('[data-act=garage]')?.click()); await garage(p);
  await drive(p, 'tartu'); await road(p, 'tartu'); s = await now(p);
  ok(paths(told) === '/ /play /' && fresh(told[2]) && s.at === '/' && !s.second && !s.used && s.back === back, 'and the next from the first address again, in one of its own as well', [told, s]);
  ok(!s.aside && !s.died.length, 'with nothing kept of the two before', s);
  await ctx.close();
}

// a page loaded anew: by somebody, and by the game itself after its graphics went
if (part('again')) {
  const { ctx, p, told } = await open({ q: '#a' });
  await garage(p);
  await p.reload({ waitUntil: 'commit' }); await garage(p);
  let s = await now(p);
  ok(paths(told) === '/ / /play' && told[1].name === 'linnaring' && fresh(told[2]), 'a page loaded again goes on once to the other address, into a new process', told);
  ok(s.at === '/#a' && s.second && !s.used && !s.aside && !s.died.length, 'and stands there as any page', s);
  await p.waitForTimeout(3000);
  ok(told.length === 3, 'for good', told);
  await p.reload({ waitUntil: 'commit' }); await garage(p); s = await now(p);
  ok(paths(told) === '/ / /play /' && fresh(told[3]) && !s.second && !s.used, 'loaded again there it is in a new one at once, its address being the first', [told, s]);
  await p.evaluate(() => { __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !document.querySelector('#drive.going'), null, { timeout: 90000 });
  await p.waitForTimeout(1500);
  await p.evaluate(() => { __game.renderer.getContext().getExtension('WEBGL_lose_context').loseContext(); });
  for (let i = 0; i < 100 && told.length < 5; i++) await p.waitForTimeout(100);
  await p.waitForFunction(() => window.__game && document.getElementById('loading')?.classList.contains('hidden'), null, { timeout: 180000 }); s = await now(p);
  ok(paths(told) === '/ / /play / /play' && fresh(told[4]) && !s.aside, 'graphics taken away: the game loads itself again at the other address', [told, s]);
  await ctx.close();
}

// The last page's marks still there as the next one begins. It died, or somebody loaded it again by hand, or left it for an address typed in, and it is only being put away yet (2 Jan 2027: fifteen
// "deaths" in three days that were none). Whether it lives says the lock with its name. Chromium puts a page away before the next one begins, Safari's engine does not, so here the page before is played:
// its marks put back from a page that is none of the game's, and its lock held in another tab while it is to live. The real order is looked at in that engine (the README named above)
if (part('died')) {
  const { ctx, p, told } = await open(), other = await ctx.newPage();
  await other.goto(`${WS}/robots.txt`);
  await garage(p);
  await p.waitForFunction(() => sessionStorage.getItem('kvissuroam.alive2'), null, { timeout: 30000 });      // (the crash guard writes it every 10 s)
  const marks = await p.evaluate(() => Object.fromEntries(['kvissuroam.alive2', 'kvissuroam.alive', 'kvissuroam.open'].map((k) => [k, sessionStorage.getItem(k)])));
  for (let n = 0; n < 4; n++) {
    await p.goto(`${WS}/robots.txt`);
    const was = await p.evaluate((m) => {
      for (const k in m) if (m[k]) sessionStorage.setItem(k, k.endsWith('2') ? JSON.stringify({ ...JSON.parse(m[k]), t: Date.now() }) : m[k]);
      window.name = '';      // (its process gone with it)
      return { page: sessionStorage.getItem('kvissuroam.page'), pages: +sessionStorage.getItem('kvissuroam.pages') };
    }, marks);
    if (!n) await other.evaluate((name) => new Promise((ok) => { navigator.locks.request(`linnaring-page-${name}`, () => { ok(); return new Promise(() => {}); }); }), was.page);
    const from = told.length;
    await p.goto(`${WS}/`, { waitUntil: 'commit' });
    if (n === 3) await p.waitForFunction(() => window.__page?.second, null, { timeout: 30000 }).catch(() => {});
    await garage(p);
    const s = await now(p), q = await p.evaluate(() => location.search);
    if (!n) ok(!!told.at(-1).mark && !s.died.length && !s.aside && s.pages === was.pages + 1, 'a page that is alive yet, its marks there, is none that died', [told.slice(from), s]);
    else ok(s.died.includes('kvissuroam.early') && s.died.includes('kvissuroam.glLosses') && s.lost === n && s.pages === 1 && !s.aside, `one that is gone is counted (${n})`, s);
    if (n < 3) ok(told.length === from + 1 && !q, 'the next is there at once, with the whole look', [told.slice(from), q]);
    // (the switches are read as a page begins)
    else ok(paths(told.slice(from)) === '/ /play' && q === '?newlook=0&taa=0&lighter=newlook.taa', 'the third in a day: the next goes on once to the other address, without the newest look', [told.slice(from), q]);
    if (!n) await other.close();
  }
  await ctx.close();
}

// an iPhone that does not know the header (before iOS 15.2): on twice at the most, then one page after another as it always was
if (part('old')) {
  const { ctx, p, told } = await open();
  await p.route((u) => u.pathname === '/play', async (r) => { const res = await r.fetch(), head = { ...res.headers() }; delete head['cross-origin-opener-policy']; await r.fulfill({ response: res, headers: head }); });
  await garage(p);
  await p.reload({ waitUntil: 'commit' }); await garage(p);
  await p.waitForTimeout(3000);
  let s = await now(p);
  ok(paths(told) === '/ / /play /' && s.at === '/' && s.used && !s.aside, 'where the header is not known a page loaded again tries the second address once and stands', [told, s]);
  await p.reload({ waitUntil: 'commit' }); await garage(p); await p.waitForTimeout(3000);
  ok(paths(told) === '/ / /play / /', 'and the next time it does not even try', told);
  await drive(p, 'rapla'); await road(p, 'rapla'); await p.waitForTimeout(2000); s = await now(p);
  ok(told.length === 6 && s.at === '/' && !s.aside && !s.died.length, 'another city comes all the same', [told, s]);
  await ctx.close();
}

// the game lying on its side in a frame: the page round it goes to the other address
if (part('turned')) {
  const { ctx, p, told } = await open({ w: 390, h: 780 });
  const game = async (n) => { for (let i = 0; i < 600; i++) { const f = p.frames().find((x) => x.parentFrame() === p.mainFrame() && x.url() && new URL(x.url()).pathname === '/'); if (f && told.length >= n) return f; await p.waitForTimeout(100); } throw new Error(`no game in a frame (${JSON.stringify(told)})`); };      // (a frame with no address yet is empty: what is asked of it is lost as the game comes in)
  await p.waitForFunction(() => document.getElementById('turnbtn') && getComputedStyle(document.getElementById('rotate')).display !== 'none', null, { timeout: 60000 });
  await p.waitForLoadState('load');
  await p.tap('#turnbtn');
  let f = await game(2); await garage(f);
  ok(paths(told) === '/ /turned2' && fresh(told[1]) && await p.evaluate(() => location.pathname === '/' && window.__turned.second), 'turned on its side from the second address of that page, in a process of its own', told);
  await drive(f, 'rapla');
  f = await game(3); await road(f, 'rapla');
  let s = await now(f);
  ok(/^\/ \/turned2 \/turned(\.html)?$/.test(paths(told)) && told[2].city === 'rapla' && fresh(told[2]) && !s.aside && !s.died.length, 'another city from in there: the page round it goes to its first address', [told, s]);
  await p.reload({ waitUntil: 'commit' });      // (that page's address still says where it came to, so it is on the road there again)
  f = await game(5); await road(f, 'rapla'); s = await now(f);
  ok(paths(told.slice(3)) === '/ /turned2' && fresh(told[4]) && !s.aside, 'loaded again: by way of the game\'s own address onto its side again', told);
  await ctx.close();
}

// everybody else: one address, and the way back to the page before
if (part('other')) for (const [who, o] of [['an Android phone', { ua: ANDROID }], ['a computer', { ua: '', w: 1280, h: 720, touch: false }]]) {
  const { ctx, p, told } = await open(o);
  await garage(p);
  const back = await p.evaluate(() => history.length);
  await drive(p, 'rapla'); await road(p, 'rapla');
  await p.reload({ waitUntil: 'commit' }); await garage(p);
  const s = await p.evaluate(() => history.length);
  ok(paths(told) === '/ / /' && told.every((t) => t.name === '') && s === back + 1, `${who} knows nothing of all this`, told);
  await ctx.close();
}
await b.close();
console.log(failed ? `${failed} wrong` : 'all as it should be');
process.exit(failed ? 1 : 0);
