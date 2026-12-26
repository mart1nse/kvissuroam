// An iPhone page that died in its first minute opens lighter the next time, until it holds (24 Dec 2026, Martin: "review the start as
// well, the chrome crashe issues on iPhone 13").
//
// Every browser on an iPhone throws a page away that holds too much, at a limit nobody is told, and loads it again. The crash guard
// (src/quality.js) keeps the graphics a level lower after that, but the lowest level has nothing left to give up: of the 41 pages of an
// iPhone 13's size that died in Chrome in the week to 24 Dec 27 went in their first minute, most of them on one of the two lowest
// levels, one start after another. What a start holds is not on the levels at all: whole cars, painted house fronts, sharp ground, map.
//
// So a page that finds its last one dead within FIRST seconds on screen (the guard's own mark, read here before the guard takes it
// away), or its graphics taken from it that early (src/gfxloss.js), goes down a step, and src/main.js leaves out by `EARLY`:
//   1  parked cars keep their plain forms near the car too, other players' cars are drawn whole one kind at a time and only close by,
//      house fronts are painted at 0.3 for 0.45, the sharp ground reaches 200 m for 300
//   2  and the map comes in 250 m round the car, and no other player's car is drawn whole
// Once a page has been driven for `need` minutes the next one starts a step higher again; when that turns out too early the wait doubles.
// Any other phone the same way since 25 Dec 2026, by its lost graphics alone (Martin's Android phone, Riga: "The browser has turned 3D graphics off
// for this page"): its browser says when it takes them away, and a page that is gone without a word is as a rule one the player closed.
// Where that is not enough either, src/lighter.js takes parts of the look off the page, the third time in a day.
// ?early=0, 1 or 2 sets the step of this page alone. `node tools/early-test.mjs` holds the rules.
import { IOS, NEW_IPHONE } from './iphone.js';
import { gfxLoss } from './gfxloss.js';
import { TOUCH } from './touch.js';

const KEY = 'kvissuroam.early', ALIVE = 'kvissuroam.alive2';
const FIRST = 75, NEED = 5, MOST = 40;       // seconds on screen; minutes driven

// own: this tab's mark of a page that died on screen; shared: the browser's, which a page of another tab may be writing (it counts once
// nobody has written it for 25 s, as for the guard, and on the older iPhones alone: a page closed from the app switcher leaves it too);
// gone: the graphics card taken away (away: while the game was in the background, which is no sign of a heavy page); kept: { n, need, back }
export function judge({ own = null, shared = null, gone = null, kept = null, older = true, now = Date.now() }) {
  const rec = { n: Math.max(0, Math.min(2, kept?.n | 0)), need: Math.max(NEED, Math.min(MOST, kept?.need || NEED)), back: !!kept?.back };
  const mark = own || (older && shared?.t > 0 && now - shared.t > 25000 ? shared : null);
  const died = mark && mark.s != null && mark.s <= FIRST ? mark.s : gone && !gone.away && gone.s <= FIRST ? gone.s : null;
  if (died === null) return { rec, died };
  return { rec: { n: Math.min(2, rec.n + 1), need: rec.back ? Math.min(MOST, rec.need * 2) : rec.need, back: false }, died };
}
// after `need` minutes of driving: a step higher from the next page on
export const lifted = (rec) => ({ n: Math.max(0, rec.n - 1), need: rec.need, back: true });

const get = (store, k) => { try { return JSON.parse(store()?.getItem(k) || 'null'); } catch { return null; } };
const put = (rec) => { try { rec.n || rec.back ? localStorage.setItem(KEY, JSON.stringify({ ...rec, t: Date.now() })) : localStorage.removeItem(KEY); } catch { /* storage blocked */ } };

let rec = { n: 0, need: NEED, back: false }, forced = null;
if (typeof location !== 'undefined') {
  const q = new URLSearchParams(location.search).get('early');
  if (q !== null && /^[012]$/.test(q)) forced = +q;
  if ((IOS || TOUCH) && (!navigator.webdriver || /[?&]realearly=1/.test(location.search))) {
    const kept = get(() => localStorage, KEY);
    const r = judge(IOS ? { own: get(() => sessionStorage, ALIVE), shared: get(() => localStorage, ALIVE), gone: gfxLoss.gone, kept, older: !NEW_IPHONE } : { gone: gfxLoss.gone, kept });
    rec = r.rec;
    if (r.died !== null) { put(rec); console.warn(`The last page died ${Math.round(r.died)} s after it opened: this one starts lighter (step ${rec.n} of 2)`); }
  }
}
export const EARLY = forced ?? rec.n;

// the page holds: driving() says whether somebody drives on it now
export function watchEarly(driving) {
  if (forced !== null || !rec.n) return;
  let s = 0;
  const id = setInterval(() => {
    if (document.hidden || !driving() || (s += 10) < rec.need * 60) return;
    clearInterval(id);
    put(lifted(rec));
  }, 10000);
}
