// A phone whose browser takes the 3D graphics away as a city opens, again and again, opens it with less of the look (25 Dec 2026, Martin's Android
// phone at Riga: three times in an hour, "It goes black for a sec and comes back w the error"). src/early.js takes what a start holds, src/careful.js
// finds the one thing the graphics card stops at; this is for when neither is enough, so that the game opens in any case:
//   the third early loss in a day      without the newest parts: the sky and trees of src/sky/ and src/trees/, the picture built up over several frames
//   the fourth and on                  the plain page: also without the Blender city and the richer look (`blender=0`, `rich=0`)
// They are the switches every page has, written into the page's own address before anything reads it (so this is the first thing src/city.js
// imports), with `lighter=` naming what was put there: the next page takes them out again and asks anew. A day after the losses it is over. In the garage a
// line in small print says so, and a tap on it opens the whole look (`wholeLook`).
// iPhones have their own rules (memory: src/early.js). Not on a test's page (`?realearly=1` lets it). `node tools/early-test.mjs` holds the rule.
import { TOUCH } from './touch.js';
import { IOS } from './iphone.js';

const KEY = 'kvissuroam.glLosses', DAY = 864e5;
const LESS = [{}, { newlook: '0', taa: '0' }, { newlook: '0', taa: '0', blender: '0', rich: '0' }];

// losses: when the graphics went on screen within a page's first 75 s
export const stepOf = (losses, now = Date.now()) => { const n = losses.filter((t) => now - t < DAY && t <= now).length; return n >= 4 ? 2 : n >= 3 ? 1 : 0; };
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

const ON = typeof location !== 'undefined' && typeof history !== 'undefined' && typeof localStorage !== 'undefined' && TOUCH && !IOS && (!navigator.webdriver || /[?&]realearly=1/.test(location.search));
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
export const lostAt = (s) => { if (ON && s <= 75) keep([...losses(), Date.now()]); };
export const LIGHTER = ON ? stepOf(losses()) : 0;
export function wholeLook() {
  keep([]);
  location.search = lighterSearch(location.search, 0);
}
if (ON) {
  const s = lighterSearch(location.search, LIGHTER);
  if (s !== location.search) try { history.replaceState(history.state, '', location.pathname + s + location.hash); } catch { /* as it is */ }
  if (LIGHTER) console.warn(`The graphics were taken away ${losses().length} times as a page opened: this one has less of the look (step ${LIGHTER} of 2)`);
}
