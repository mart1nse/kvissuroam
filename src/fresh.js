// A page left open across a deploy loads the new one in the garage (Martin, 2 Dec 2026: his iPhone 13's Chrome showed
// the garage with no TARTU / TALLINN choice. It was a tab opened before Tallinn's launch on 1 Dec and never loaded
// again: Chrome on a phone keeps a tab's page for days and only shows it again when it comes back, and that build
// had no choice of city. A Tartu page built with ?tln=0 looks the same.)
//
// When the tab comes back after a while, or the garage has stood open a long time, the page asks for index.html
// again (a static file: no Worker run) and compares the game's script named in it with the one it runs. A newer one
// loads at once if the garage is up and nothing is going on there; a page that is driving is left alone, and the
// check runs again when it next comes back.
const AWAY = 3 * 60e3;          // hidden this long before the check (a glance at another app is not worth a request)
const SITTING = 15 * 60e3;      // and every so often while the garage stays up in view

export function watchFresh({ idle, onStale }) {
  if (import.meta.env.DEV) return;
  const mine = document.querySelector('script[type="module"][src*="/assets/"]')?.getAttribute('src');
  if (!mine) return;
  let hiddenAt = document.hidden ? Date.now() : 0, asking = false, stale = false;
  async function check() {
    if (asking || stale || !navigator.onLine) return;
    asking = true;
    try {
      const r = await fetch(location.pathname, { cache: 'no-store', credentials: 'same-origin' });
      if (!r.ok) return;
      const m = /<script[^>]*type="module"[^>]*src="(\/assets\/[^"]+\.js)"/.exec(await r.text());
      if (m && m[1] !== mine) { stale = true; go(); }
    } catch { /* offline or blocked: the page goes on as it is */ } finally { asking = false; }
  }
  function go() {
    if (!stale || document.hidden || !idle()) return;
    onStale?.();
    location.reload();
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { hiddenAt = Date.now(); return; }
    if (stale) go();
    else if (hiddenAt && Date.now() - hiddenAt > AWAY) check();
  });
  // (a page brought back from the browser's back-forward cache)
  addEventListener('pageshow', (e) => { if (e.persisted) check(); });
  setInterval(() => { if (!document.hidden && idle()) { if (stale) go(); else check(); } }, SITTING);
  return { go };
}
