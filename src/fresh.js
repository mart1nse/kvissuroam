// A page left open across a deploy loads the new one in the garage (Martin, 2 Dec 2026: his iPhone 13's Chrome showed
// the garage with no TARTU / TALLINN choice. It was a tab opened before Tallinn's launch on 1 Dec and never loaded
// again: Chrome on a phone keeps a tab's page for days and only shows it again when it comes back, and that build
// had no choice of city. A Tartu page built with ?tln=0 looks the same.)
//
// When the tab comes back after a while, or the garage has stood open a long time, the page asks for index.html
// again (a static file: no Worker run) and compares the game's script named in it with the one it runs. A newer one
// loads only once the garage has stood up with nobody touching anything for QUIET (Martin, 3 Dec 2026: reloaded
// while looking through the garage, "do it only in case of a longer inactivity in the garage, like 5 min, otherwise
// let players play"). A page that is driving, or where somebody is there, is left alone and plays on the old build.
import { loadAgain } from './iphone.js';

const AWAY = 3 * 60e3;          // hidden this long before the check (a glance at another app is not worth a request)
const SITTING = 15 * 60e3;      // and every so often while the garage stays up in view
const QUIET = 5 * 60e3;         // a newer build loads after this long in the garage with no key, touch, mouse or pad
const BACK = 3e3;               // or at once when the tab comes back after QUIET and more out of sight, before anybody has begun anything (Martin, 29 Dec 2026: a tab from the evening before)
const LOOK = 30e3;              // how often a page that knows of a newer build looks whether that time has come

// idle(): the garage is up with nothing going on there; since(): when somebody was last there (Date.now(), any input)
export function watchFresh({ idle, since, onStale, quiet = QUIET }) {
  if (import.meta.env.DEV) return;
  const mine = document.querySelector('script[type="module"][src*="/assets/"]')?.getAttribute('src');
  if (!mine) return;
  let hiddenAt = document.hidden ? Date.now() : 0, backAt = 0, asking = false, stale = false;
  async function check() {
    if (asking || stale || !navigator.onLine) return;
    asking = true;
    try {
      const r = await fetch(location.pathname, { cache: 'no-store', credentials: 'same-origin' });
      if (!r.ok) return;
      const m = /<script[^>]*type="module"[^>]*src="(\/assets\/[^"]+\.js)"/.exec(await r.text());
      if (m && m[1] !== mine) { stale = true; setInterval(go, LOOK); go(); }
    } catch { /* offline or blocked: the page goes on as it is */ } finally { asking = false; }
  }
  function go() {
    if (!stale || document.hidden || !idle() || (Date.now() - since() < quiet && !(Date.now() - backAt < BACK))) return;
    onStale?.();
    loadAgain();
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { hiddenAt = Date.now(); return; }
    const away = hiddenAt ? Date.now() - hiddenAt : 0;
    if (away > quiet) backAt = Date.now();
    if (stale) go();
    else if (away > AWAY) check();
  });
  // (a page brought back from the browser's back-forward cache)
  addEventListener('pageshow', (e) => { if (e.persisted) check(); });
  setInterval(() => { if (!stale && !document.hidden && idle()) check(); }, SITTING);
  return { go };
}
