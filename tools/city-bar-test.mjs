// The driving screen's online line and a phone's city row for many cities in several countries (src/citybar.js; Martin, 26 Dec 2026: "ONLINE TOTAL 50
// TARTU 10 and then max 3 cities more", on phones that line without the three and "the countries and cities to the upper line together").
// First the rules without a page: which three cities, in which order, the words of the line, a country's flag and cities. Then on pages with a
// made-up lobby: the line says what it should, a press on a city shows its names and the way there, a press on ONLINE TOTAL brings everybody back,
// a phone has your name and those that fit under the line and more of them by a press on it, a press on a flag opens that country, nothing lies over the lap clock, the buttons or a pedal; and a page
// with ?fin=0, or with ?citybar=0, has the line and the row it had.
//   node tools/city-bar-test.mjs [port=5198] [only=rules,pc,p844,p800,p919,plain] [out=dir for pictures]        (vite dev server, a minute; Playwright)
import { createRequire, register } from 'module';
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const port = arg('port', '5198'), out = arg('out', ''), only = arg('only', ''), wants = (k) => !only || only.split(',').includes(k);
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note !== '' && !ok ? `  (${note})` : ''}`); if (!ok) bad++; };

if (wants('rules')) {
  // (src/city.js asks Vite whether this is the dev server and where the page lies)
  register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) { const r = await n(u, c); return u.endsWith('/src/city.js') ? { ...r, source: r.source.toString().replaceAll('import.meta.env', '({ DEV: false, BASE_URL: "/" })') } : r; }`));
  globalThis.location = { search: '?fin=1&riga=1&city=tartu', hostname: 'localhost', href: 'http://localhost/' };
  const { busiest, onlineLine, landLine, firstLand, LANDS } = await import('../src/citybar.js');
  const { CITIES, CITY_BAR, countryOf } = await import('../src/city.js');
  const cs = (l) => l.map((o) => o.city).join(' '), words = (html) => html.replace(/<[^>]+>/g, '|').replace(/\|+/g, '|');
  check('the switch is on', CITY_BAR === true);
  const o = [['tallinn', 3], ['parnu', 0], ['rapla', 2], ['hameenlinna', 1], ['helsinki', 4], ['riga', 2]].map(([city, n]) => ({ city, n }));
  check('the three busiest others, the busiest first', cs(busiest(o)) === 'helsinki tallinn rapla', cs(busiest(o)));
  check('one that is being read stays, whoever has overtaken it', cs(busiest(o, 'hameenlinna')) === 'helsinki tallinn hameenlinna', cs(busiest(o, 'hameenlinna')));
  check('but not once nobody is there', cs(busiest(o, 'parnu')) === 'helsinki tallinn rapla');
  check('empty cities are left out', cs(busiest([{ city: 'tallinn', n: 0 }, { city: 'riga', n: 1 }])) === 'riga' && !busiest([]).length);
  check('the line: everybody, your city, the three', words(onlineLine({ here: 6, all: 18, top: busiest(o) })) === '|ONLINE |TOTAL |18|TARTU |6|HELSINKI |4|TALLINN |3|RAPLA |2|', words(onlineLine({ here: 6, all: 18, top: busiest(o) })));
  check('the one being read is marked', /class="on" data-sel="tallinn"/.test(onlineLine({ here: 6, all: 18, top: busiest(o), sel: 'tallinn' })));
  const btn = (c) => `<button data-city="${c}">${c}</button>`, flags = (h) => [...h.matchAll(/data-land="(\w+)"/g)].map((m) => m[1]).join(' '), shown = (h) => [...h.matchAll(/data-city="(\w+)"/g)].map((m) => m[1]).join(' ');
  check('every country has its flag, always in the same order', LANDS.every((l) => flags(landLine(l, btn)) === LANDS.join(' ')));
  check('the open country shows its cities, yours left out', LANDS.every((l) => shown(landLine(l, btn)) === CITIES.filter((c) => c !== 'tartu' && countryOf(c) === l).join(' ')));
  check('the other countries say how many are there', LANDS.every((l) => [...landLine(l, btn).matchAll(/data-ln="(\w+)"/g)].map((m) => m[1]).join(' ') === LANDS.filter((k) => k !== l).join(' ')));
  check('it opens with your own country', firstLand() === 'ee');
}

const LOBBY = {
  busy: [33, { tartu: 8, tallinn: 12, parnu: 5, rapla: 9, hameenlinna: 6, helsinki: 11, riga: 7 }],
  few: [5, { tartu: 1, tallinn: 3, rapla: 2, hameenlinna: 1, helsinki: 4, riga: 2 }],
  alone: [0, {}],
};
const NAMES = ['CrystalKoi', 'NeonHeron', 'VelvetFox', 'SilverPike', 'AmberLynx', 'CosmicElk', 'QuietMoose', 'PixelOwl', 'TurboTiit', 'LunarWolf', 'MintCondor', 'RallyRein', 'SoftThunder', 'DustyComet', 'PaperTiger', 'FrostyKoi', 'ZeroGravel', 'MagentaFox'];
const CARS = ['impreza', 'f40', 'm3', 'cgt', 'gt3rs', 'w201', 'focus', 'lfa'];
const SIZE = { pc: [1280, 720, false], p844: [844, 390, true], p800: [800, 304, true], p919: [919, 423, true] };
let browser = null;
async function open(kind, city, { lobby, car = 'w201', q = 'fin=1&riga=1' }) {
  const { chromium } = createRequire(import.meta.url)('playwright');
  browser ||= await chromium.launch();
  const [width, height, touch] = SIZE[kind], [here, away] = LOBBY[lobby];
  const p = await (await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 })).newPage();
  p.setDefaultTimeout(240000);
  p.errors = []; p.on('pageerror', (e) => p.errors.push(e.message));
  await p.route('**/api/online*', (r) => {
    const c = new URL(r.request().url()).searchParams.get('city') || 'tartu', n = away[c] || 0;
    r.fulfill({ json: { now: Date.now(), total: n, here: n, drv: n, at: {}, waiting: 0, queue: 0, cap: 100, more: 0, race: null, players: Array.from({ length: n }, (_, k) => ({ name: `${NAMES[(k * 5) % NAMES.length]}${c[0]}`, car: CARS[k % CARS.length], drv: true, at: 'drv' })) } });
  });
  // (the room: a socket that lets us in with the others in their garages)
  await p.addInitScript((players) => {
    try { localStorage.setItem('kvissuroam.name', 'Jaanipaev'); } catch { /* no storage */ }
    window.WebSocket = class {
      constructor() { this.readyState = 0; setTimeout(() => { this.readyState = 1; this.onopen?.(); this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players }) }); }, 300); }
      send() {} close() { this.readyState = 3; }
    };
  }, Array.from({ length: here }, (_, k) => ({ id: `d${k}`, name: `${NAMES[k % NAMES.length]}${k}`, car: CARS[k % CARS.length], w: 'garage' })));
  await p.goto(`http://localhost:${port}/?city=${city}&${q}&q=low&trees=old&lite=1`, { waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'menu' && !document.querySelector('#loading:not(.hidden)'));
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && !document.body.classList.contains('drivego') && document.querySelector('#people .count b, #people .count span')?.textContent);
  await p.evaluate(() => { if (!location.search.includes('draw=1')) __game.renderer.render = () => {}; });
  await p.waitForTimeout(2500);
  p.press = async (sel) => { const l = p.locator(sel).first(); if (touch) await l.tap(); else await l.click(); await p.waitForTimeout(1300); };
  p.pic = (n) => out && p.screenshot({ path: `${out}/${kind}-${city}-${n}.png` });
  return p;
}
// what the screen says, and what lies over what
const look = (p) => p.evaluate(() => {
  const vis = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden') return false; } const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  const box = (e, t) => { const r = e.getBoundingClientRect(); return { t: t || e.textContent.trim().slice(0, 22), x: r.left, y: r.top, r: r.right, b: r.bottom }; };
  const some = (sel, t) => [...document.querySelectorAll(sel)].filter(vis).map((e) => box(e, t && (e.dataset.ctl || t)));
  const text = (e) => (e ? e.textContent.replace(/\s+/g, ' ').trim() : '');
  const line = some('#people .count > b, #people .count .others > b, #people .count:not(.oline) > *'), names = some('#people .who:not(.st):not(.hidden)', 'names'), row = some('#trackpills button'), still = [...some('#topbar button', 'top'), ...some('[data-ctl]', 'pedal')];
  // (the clock's words, not its panel)
  const clock = [...document.querySelectorAll('#lap *')].filter((e) => vis(e) && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())).map((e) => box(e));
  const over = [], lies = (as, bs) => { for (const a of as) for (const b of bs) if (Math.min(a.r, b.r) - Math.max(a.x, b.x) > 1.5 && Math.min(a.b, b.b) - Math.max(a.y, b.y) > 1.5) over.push(`${a.t} over ${b.t}`); };
  lies(line, still); lies(line, row); lies(line, clock); lies(names, still); lies(names, line); lies(names, clock); lies(row, clock);
  for (const a of [...line, ...names, ...row]) if (a.x < 0 || a.r > innerWidth + .5 || a.y < 0 || a.b > innerHeight) over.push(`${a.t} off the screen`);
  return { line: [...document.querySelectorAll('#people .count > b, #people .count .others > b, #people .count:not(.oline) > *')].filter(vis).map(text).join(' / '), high: Math.min(...line.map((q) => q.b - q.y)), over, row: [...document.querySelectorAll('#trackpills .crow button')].filter(vis).map((e) => text(e)).join(' / '),
    names: [...document.querySelectorAll('#people .who:not(.st):not(.hidden) li')].filter(vis).map(text), me: vis(document.querySelector('#people .me')) ? text(document.querySelector('#people .me')) : '' };
});
const fits = (nm, s) => check(`${nm}: nothing over the clock, the buttons or a pedal, all on the screen`, !s.over.length && s.high > 11, `${s.over.join(', ')}; the line ${s.high} px high`);

async function computer() {
  const p = await open('pc', 'helsinki', { lobby: 'busy' });
  let s = await look(p); await p.pic(0);
  check('computer: ONLINE TOTAL, your city, the three busiest', s.line === 'ONLINE TOTAL 81HELSINKI 34 / TALLINN 12 / RAPLA 9 / TARTU 8', s.line);
  const rows = await p.evaluate(() => { const r = (q) => document.querySelector(q).getBoundingClientRect(), a = r('#people .count .all'), o = r('#people .count .others'), m = r('#minimap'), y = r('#people .me'); return { under: o.top >= a.bottom, clear: o.bottom <= m.top && y.bottom <= a.top + 1, wide: Math.max(a.right, o.right) - a.left, tops: new Set([...document.querySelectorAll('#people .count .others b')].map((e) => Math.round(e.getBoundingClientRect().top))).size }; });
  check('computer: the three in one row under it, over the small map, your name over both', rows.under && rows.clear && rows.tops === 1 && rows.wide < 340, JSON.stringify(rows));
  check('computer: the names of this city stand over the line, yours with them', s.names.length >= 5 && /^YOU: /.test(s.me) && !s.names.some((n) => n.startsWith('GO TO')), JSON.stringify([s.names.length, s.me]));
  fits('computer', s);
  await p.press('#people [data-sel="tallinn"]'); s = await look(p); await p.pic(1);
  check('computer: a press on TALLINN shows its names and the way there', s.names.includes('GO TO TALLINN ›') && s.names.filter((n) => /\dt|[a-z]t/.test(n)).length === 12 && !s.me, JSON.stringify(s.names));
  fits('computer, Tallinn pressed', s);
  await p.press('#people [data-sel=""]'); s = await look(p);
  check('computer: a press on ONLINE TOTAL brings everybody back', !s.names.some((n) => n.startsWith('GO TO')) && /^YOU: /.test(s.me), JSON.stringify(s.names));
  await p.press('#trackpills [data-land="ee"]'); s = await look(p); await p.pic(2);
  check('computer: Estonia\'s flag shows its four cities', /^TARTU \(8\) \/ TALLINN \(12\) \/ PÄRNU \(5\) \/ RAPLA \(9\)/.test(s.row), s.row);
  fits('computer, four cities and two flags', s);
  check('computer: no page error', !p.errors.length, p.errors.join(' | '));
}
async function phone(kind, city, lobby, car, line, rest, first, land, then) {
  const p = await open(kind, city, { lobby, car }), nm = `${kind} ${city}`;
  let s = await look(p); await p.pic(0);
  check(`${nm}: the line is everybody and your city`, s.line === line, s.line);
  const few = (q) => q.names.length === rest && /^YOU: Jaanipaev/.test(q.names[0]) && !q.me && !q.names.some((n) => /MORE/.test(n));
  check(`${nm}: under it your name, and ${rest - 1} more`, few(s), `${JSON.stringify(s.names)} ${s.me}`);
  check(`${nm}: your country's flag is open, the others say how many`, s.row === first, s.row);
  fits(nm, s);
  await p.press('#people [data-sel=""]'); s = await look(p); await p.pic(1);
  check(`${nm}: a press on the line shows more names, yours first`, s.names.length > 3 && /^YOU: /.test(s.names[0]), JSON.stringify(s.names));
  fits(`${nm}, names shown`, s);
  await p.press('#people [data-sel=""]'); s = await look(p);
  check(`${nm}: another press and it is as it was`, few(s), JSON.stringify(s.names));
  await p.press(`#trackpills [data-land="${land}"]`); s = await look(p); await p.pic(2);
  check(`${nm}: a press on a flag opens that country`, s.row === then, s.row);
  fits(`${nm}, the other country`, s);
  await p.evaluate(() => Object.defineProperty(__game.mp(), 'shown', { get: () => false, configurable: true })); await p.waitForTimeout(1300); s = await look(p);
  check(`${nm}: with the connection gone your name once, and OFFLINE`, !s.names.length && /^YOU: Jaanipaev.*OFFLINE$/.test(s.me), `${JSON.stringify(s.names)} ${s.me}`);
  check(`${nm}: no page error`, !p.errors.length, p.errors.join(' | '));
}
async function plain(q, nm) {
  const p = await open('p844', 'tartu', { lobby: 'few', q }), s = await look(p);
  check(`${nm}: the line and the row it had`, /^\d+ ONLINE \/ /.test(s.line) && /^TALLINN \(3\) \/ PÄRNU \(0\) \/ RAPLA \(2\)/.test(s.row) && /^YOU: /.test(s.me), `${s.line} ${s.row} ${s.me}`);
}
const jobs = [
  wants('pc') && (() => computer()),
  wants('p844') && (() => phone('p844', 'tartu', 'busy', 'rocket', 'ONLINE TOTAL 84TARTU 34', 2, ' / TALLINN (12) / PÄRNU (5) / RAPLA (9) / 17 / 7', 'fi', '60 /  / HÄMEENLINNA (6) / HELSINKI (11) / 7')),
  wants('p800') && (() => phone('p800', 'hameenlinna', 'few', 'w201', 'ONLINE TOTAL 18HÄMEENLINNA 6', 2, '6 /  / HELSINKI (4) / 2', 'ee', ' / TARTU (1) / TALLINN (3) / PÄRNU (0) / RAPLA (2) / 10 / 2')),
  // (Martin's own phone, the lobby of his picture: room for three; the lowest screen has them beside GAS)
  wants('p919') && (() => phone('p919', 'hameenlinna', 'few', 'focus', 'ONLINE TOTAL 18HÄMEENLINNA 6', 3, '6 /  / HELSINKI (4) / 2', 'ee', ' / TARTU (1) / TALLINN (3) / PÄRNU (0) / RAPLA (2) / 10 / 2')),
  wants('plain') && (() => plain('fin=0', 'a page with ?fin=0')),
  wants('plain') && (() => plain('fin=1&citybar=0', '?citybar=0')),
].filter(Boolean);
// (three pages at a time: each is a whole city)
await Promise.all([0, 1, 2].map(async () => { for (let j; (j = jobs.shift());) try { await j(); } catch (e) { check('the page', false, e.message.split('\n')[0]); } }));
await browser?.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
