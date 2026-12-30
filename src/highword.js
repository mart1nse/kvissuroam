// GRAPHICS HIGH picked by hand on a computer is the player's word (Martin, 30 Dec 2026, in Helsinki on a computer once found slow: "hmm force high does not put the game into
// the rich look (moon and northern lights etc)", then "perhaps open in auto mode if force high was used last time and it did not do good"). So HIGH has the whole look whatever
// this browser noted of an earlier visit (plainWhy in src/city.js), and what a visit on HIGH was like decides how the next one opens: under some 36 pictures a second for a third
// of its driving, its graphics lost or the page dead on screen, and it opens on AUTO, with all that AUTO knows of this computer. HIGH picked again is HIGH again.
// src/city.js imports this before it asks for the level: the choice is put back to AUTO in the browser's store before anybody reads it. Phones have rules of their own (`givesWay`
// in src/quality.js). `node tools/high-word-test.mjs` holds the rules.
import { TOUCH } from './touch.js';

export const GFX = 'kvissuroam.gfx', BAD = 'kvissuroam.highBad', ALIVE = 'kvissuroam.alive2';
const SLOW_MS = 27.5, LEAST = 20;        // (ms a picture; seconds of slow driving it takes at least)

// Why HIGH gives way at this start, '' if it does not. local, tab: the browser's store and this tab's own
export function givesWay(local, tab, now = Date.now()) {
  if (local.getItem(GFX) !== 'high') return '';
  const bad = local.getItem(BAD);
  if (bad) return bad;
  // (this tab's mark, still fresh: the last page went without closing. src/quality.js)
  try { const m = JSON.parse(tab?.getItem(ALIVE) || 'null'); if (m?.t > 0 && now - m.t < 90000) return 'closed'; } catch { /* no mark */ }
  return '';
}

// How a visit on HIGH goes: frame(ms, cap) for each picture while somebody drives; cap: the most pictures a second the player asked for (0: none). True when it goes badly
export function createJudge() {
  let slow = 0, all = 0, ms = 0, n = 0;
  return {
    frame(dt, cap = 0) {
      if (!(dt > 0 && dt < 1000)) return this.bad;
      ms += dt; n++;
      if (ms >= 2000) {
        all += ms;
        if (ms / n > Math.max(SLOW_MS, cap > 0 ? 1250 / cap : 0)) slow += ms;
        ms = n = 0;
      }
      return this.bad;
    },
    get bad() { return slow >= LEAST * 1000 && slow * 3 >= all; },
    reset() { slow = all = ms = n = 0; },
  };
}

const ON = !TOUCH && typeof localStorage !== 'undefined' && typeof location !== 'undefined' && (!navigator.webdriver || /[?&]realplain=1/.test(location.search));
// (what HIGH gave way for as this page opened: 'slow', 'lost', 'closed' or '')
export const GAVE_WAY = (() => {
  if (!ON) return '';
  try {
    let tab = null;
    try { tab = sessionStorage; } catch { /* none */ }
    const why = givesWay(localStorage, tab);
    if (why) localStorage.setItem(GFX, 'auto');
    localStorage.removeItem(BAD);
    return why;
  } catch { return ''; }
})();

// The next page opens on AUTO (why), or not after all (''): written when it changes, and only while HIGH is the choice
let told = '';
export function highBad(why) {
  if (!ON || told === why) return;
  try {
    if (why && localStorage.getItem(GFX) !== 'high') return;
    told = why;
    if (why) localStorage.setItem(BAD, why); else localStorage.removeItem(BAD);
  } catch { /* not kept */ }
}
const judge = createJudge();
export function highFrame(ms, cap) { const bad = judge.frame(ms, cap); if (told !== 'lost') highBad(bad ? 'slow' : ''); }
export function highPicked() { judge.reset(); told = '?'; highBad(''); }
