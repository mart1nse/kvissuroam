// A phone whose browser takes the 3D graphics away as a city opens, again and again, opens it with less of the look (25 Dec 2026, Martin's Android
// phone at Riga: three times in an hour, "It goes black for a sec and comes back w the error"). src/early.js takes what a start holds, src/careful.js
// finds the one thing the graphics card stops at; this is for when neither is enough, so that the game opens in any case:
//   the third early loss in a day      without the newest parts: the sky and trees of src/sky/ and src/trees/, the picture built up over several frames
//   the fourth and on                  the plain page: also without the Blender city and the richer look (`blender=0`, `rich=0`)
// They are the switches every page has, written into the page's own address before anything reads it (so this is the first thing src/city.js
// imports), with `lighter=` naming what was put there: the next page takes them out again and asks anew. A day after the losses it is over. In the garage a
// line in small print says so, and a tap on it opens the whole look (`wholeLook`).
// An iPhone or iPad since 26 Dec 2026 (Martin, of an iPhone 13: "landing on the erm jump made a refresh unfortunately"), by every page its browser threw out on screen: for what the page
// holds, at a limit nobody is told, and loaded again without a word. What tells is the crash guard's mark (src/quality.js), read here before the guard takes it (`thrownOut`, `lastPage`). It goes
// down the first step alone since 28 Dec 2026 (he: "lets not perhaps drop back to plain look? moreover if the plain look is crashing too": five pages had died in the garage of the plain
// one the day before). What weighs there is to be made lighter for all such phones instead (`smallPhone` in src/main.js).
// Not on a test's page (`?realearly=1` lets it). `node tools/early-test.mjs` holds the rules.
import { TOUCH } from './touch.js';
import { goPage, lastLives, loadAgain, IOS } from './iphone.js';

const KEY = 'kvissuroam.glLosses', ALIVE = 'kvissuroam.alive2', DAY = 864e5;
const LESS = [{}, { newlook: '0', taa: '0' }, { newlook: '0', taa: '0', blender: '0', rich: '0' }];
const MOST = IOS ? 1 : 2;

// losses: when the graphics went on screen within a page's first 75 s; on an iPhone when a page or its graphics went on screen, however long it had been open
export const stepOf = (losses, now = Date.now(), most = 2) => { const n = losses.filter((t) => now - t < DAY && t <= now).length; return Math.min(most, n >= 4 ? 2 : n >= 3 ? 1 : 0); };
// When an iPhone's last page was thrown out on screen, 0 if it was not: by this tab's own mark, sure while it is fresh (the browser loads such a page again by itself or at a tap,
// and a page that is closed or goes to the background takes its mark away). A mark found in another tab is a browser closed from the app switcher (src/quality.js)
export const thrownOut = (own, now = Date.now()) => (own?.t > 0 && now - own.t < 90000 ? own.t : 0);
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
// How many pages of the game an iPhone's tab has held in one go, this one with them (a page that was thrown out takes its process with it, so the count begins anew): said with a
// page that died (src/stats.js `dth`), to tell a page after a change of city from one that was alone from the start (goPage in src/iphone.js)
export let PAGES = 1;
export const LIGHTER = ON ? stepOf(losses(), Date.now(), MOST) : 0;
// What became of the tab's last page there, asked before the game is loaded (src/start.js). Its marks say "a page of the game is open here", so it died on screen, or it is still being put
// away (`lastLives` in src/iphone.js): then they are taken away here, and nobody who looks for them after this (src/early.js, src/quality.js, src/stats.js) takes it for a dead one.
// False: with this death it is the lighter page from now on, and that one's address is read as a page begins, so this one goes on to it
const MARKS = [ALIVE, 'kvissuroam.alive', 'kvissuroam.open'];
export async function lastPage() {
  if (!IOS) return true;
  try {
    const S = sessionStorage;
    if (MARKS.some((k) => S.getItem(k))) {
      if (await lastLives()) for (const k of MARKS) S.removeItem(k);
      else await new Promise((ok) => setTimeout(ok, 150));      // (what it took away as it went may still be on its way here from its own process)
    }
    const own = JSON.parse(S.getItem(ALIVE) || 'null'), t = ON ? thrownOut(own) : 0;
    PAGES = own ? 1 : 1 + (Number(S.getItem('kvissuroam.pages')) || 0);
    S.setItem('kvissuroam.pages', PAGES);
    if (t) keep(oneMore(losses(), t));
    if (t && stepOf(losses(), Date.now(), MOST) > LIGHTER) { loadAgain(); return false; }
  } catch { /* storage blocked: nothing is known of it */ }
  return true;
}
export function wholeLook() {
  keep([]);
  goPage(location.pathname + lighterSearch(location.search, 0));
}
if (ON) {
  const s = lighterSearch(location.search, LIGHTER);
  if (s !== location.search) try { history.replaceState(history.state, '', location.pathname + s + location.hash); } catch { /* as it is */ }
  if (LIGHTER) console.warn(`${IOS ? 'The game was thrown out' : 'The graphics were taken away'} ${losses().length} times${IOS ? '' : ' as a page opened'}: this one has less of the look (step ${LIGHTER} of ${MOST})`);
}
