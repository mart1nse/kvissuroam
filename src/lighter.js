// A phone whose browser takes the 3D graphics away as a city opens, again and again, opens it with less of the look (25 Dec 2026, Martin's Android
// phone at Riga: three times in an hour, "It goes black for a sec and comes back w the error"). src/early.js takes what a start holds, src/careful.js
// finds the one thing the graphics card stops at; this is for when neither is enough, so that the game opens in any case:
//   the third early loss in a day      without the newest parts: the sky and trees of src/sky/ and src/trees/, the picture built up over several frames
//   the fourth and on                  the plain page: also without the Blender city and the richer look (`blender=0`, `rich=0`)
// They are the switches every page has, written into the page's own address before anything reads it (so this is the first thing src/city.js
// imports), with `lighter=` naming what was put there: the next page takes them out again and asks anew. A day after the losses it is over. In the garage a
// line in small print says so, and a tap on it opens the whole look (`wholeLook`).
// An iPhone or iPad since 26 Dec 2026 (Martin, of an iPhone 13: "landing on the erm jump made a refresh unfortunately"), by every page its browser threw out on screen: for what the page
// holds, at a limit nobody is told, and loaded again without a word. What tells is the crash guard's mark (src/quality.js), read here before the guard takes it (`thrownOut`). It goes
// down the first step alone since 28 Dec 2026 (he: "lets not perhaps drop back to plain look? moreover if the plain look is crashing too": five pages had died in the garage of the plain
// one the day before). What weighs there is to be made lighter for all such phones instead (`smallPhone` in src/main.js).
// Not on a test's page (`?realearly=1` lets it). `node tools/early-test.mjs` holds the rules.
import { TOUCH } from './touch.js';
import { goPage, IOS, NEW_IPHONE } from './iphone.js';

const KEY = 'kvissuroam.glLosses', ALIVE = 'kvissuroam.alive2', DAY = 864e5;
const LESS = [{}, { newlook: '0', taa: '0' }, { newlook: '0', taa: '0', blender: '0', rich: '0' }];
const MOST = IOS ? 1 : 2;

// losses: when the graphics went on screen within a page's first 75 s; on an iPhone when a page or its graphics went on screen, however long it had been open
export const stepOf = (losses, now = Date.now(), most = 2) => { const n = losses.filter((t) => now - t < DAY && t <= now).length; return Math.min(most, n >= 4 ? 2 : n >= 3 ? 1 : 0); };
// When an iPhone's last page was thrown out on screen, 0 if it was not. own: this tab's mark, sure while it is fresh (the browser loads such a page again by itself or at a tap,
// and a page that is closed or goes to the background takes its mark away); shared: the browser's, for a tab opened afterwards, which counts as in src/early.js: of that page's
// first 75 s, nobody having written it for 25 s, on an older iPhone
export function thrownOut({ own = null, shared = null, older = true, now = Date.now() }) {
  if (own?.t > 0) return now - own.t < 90000 ? own.t : 0;
  return older && shared?.t > 0 && now - shared.t > 25000 && shared.s != null && shared.s <= 75 ? shared.t : 0;
}
// one more in the list, once: a mark can still be there on the page after the next, and a page's graphics and its mark tell of the same moment
export const oneMore = (list, t) => (!t || list.some((x) => Math.abs(x - t) < 2000) ? list : [...list, t]);
// the address with less of the look, or with what an earlier page put there taken out
export function lighterSearch(search, step) {
  const q = new URLSearchParams(search);
  for (const k of (q.get('lighter') || '').split('.')) if (k in LESS[2]) q.delete(k);
  const had = q.has('lighter');
  q.delete('lighter');
  const put = Object.entries(LESS[step] || {}).filter(([k]) => !q.has(k));
  if (!put.length && !had) return search;
  for (const [k, v] of put) q.set(k, v);
  if (put.length) q.set('lighter', put.map(([k]) => k).join('.'));
  const s = q.toString();
  return s ? `?${s}` : '';
}

const ON = typeof location !== 'undefined' && typeof history !== 'undefined' && typeof localStorage !== 'undefined' && TOUCH && (!navigator.webdriver || /[?&]realearly=1/.test(location.search));
function losses() {
  try {
    const kept = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (Array.isArray(kept)) return kept.filter((t) => t > 0);
    // (a browser that lost them before this was kept: as many as src/early.js counted)
    const e = JSON.parse(localStorage.getItem('kvissuroam.early') || 'null');
    return e?.n > 0 && e.t > 0 ? Array(Math.min(2, e.n)).fill(e.t) : [];
  } catch { return []; }
}
const keep = (list) => { try { localStorage.setItem(KEY, JSON.stringify(list.slice(-6))); } catch { /* not kept */ } };

// the graphics went, on screen (src/gfxloss.js)
export const lostAt = (s) => { if (ON && (IOS || s <= 75)) keep(oneMore(losses(), Date.now())); };
const mark = (store) => { try { return JSON.parse(store().getItem(ALIVE) || 'null'); } catch { return null; } };
const own = IOS ? mark(() => sessionStorage) : null;
if (ON && IOS) {
  const t = thrownOut({ own, shared: mark(() => localStorage), older: !NEW_IPHONE });
  if (t) keep(oneMore(losses(), t));
}
// How many pages of the game an iPhone's tab has held in one go, this one with them (a page that was thrown out takes its process with it, so the count begins anew): said with a
// page that died (src/stats.js `dth`), to tell a page after a change of city from one that was alone from the start (goPage in src/iphone.js)
export const PAGES = (() => {
  if (!IOS) return 1;
  try {
    const n = own ? 1 : 1 + (Number(sessionStorage.getItem('kvissuroam.pages')) || 0);
    sessionStorage.setItem('kvissuroam.pages', n);
    return n;
  } catch { return 1; }
})();
export const LIGHTER = ON ? stepOf(losses(), Date.now(), MOST) : 0;
export function wholeLook() {
  keep([]);
  goPage(location.pathname + lighterSearch(location.search, 0));
}
if (ON) {
  const s = lighterSearch(location.search, LIGHTER);
  if (s !== location.search) try { history.replaceState(history.state, '', location.pathname + s + location.hash); } catch { /* as it is */ }
  if (LIGHTER) console.warn(`${IOS ? 'The game was thrown out' : 'The graphics were taken away'} ${losses().length} times${IOS ? '' : ' as a page opened'}: this one has less of the look (step ${LIGHTER} of ${MOST})`);
}
