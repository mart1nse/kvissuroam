// Which iPhone a page is on, as near as a page can tell (Martin, 19 Dec 2026, after his son's iPhone 13 reloaded on an ERM
// jump: "perhaps based on iphone screen size indeed sth can be done?"). Safari gives no model and no memory size (the
// graphics card is "Apple GPU" on every one), but the screen's size in points tells the families apart: the iPhone 13 and
// 14 and the 16e (844 x 390), the minis and X/XS (812 x 375), the 11/XR and Plus/Pro Max of before (896 x 414, 926 x 428)
// and the SE (667 x 375) have 4 to 6 GB; the 14 Pro and every iPhone from the 15 on (852 x 393, 932 x 430, 874 x 402,
// 956 x 440, the Air's 912 x 420) 6 to 12 GB. A size not in that list counts as an older one. `screen` is the phone's
// own size in points whichever way it is held. Chrome on an iPhone is the same engine as Safari (says CriOS).
const ua = typeof navigator === 'undefined' ? '' : navigator.userAgent;
export const IPHONE = /iPhone|iPod/.test(ua);
const long = typeof screen === 'undefined' ? 0 : Math.max(screen.width, screen.height);
const short = typeof screen === 'undefined' ? 0 : Math.min(screen.width, screen.height);
// the screen's size in points, long side first ('852x393')
export const SCREEN = `${Math.round(long)}x${Math.round(short)}`;
const NEWER = new Set(['852x393', '932x430', '874x402', '956x440', '912x420']);
// an iPhone of 2022's Pro or later: more room before iOS reloads the page
export const NEW_IPHONE = IPHONE && NEWER.has(SCREEN);
// an iPhone or an iPad (one that shows desktop pages calls itself a Macintosh): Safari's engine, whichever browser it is
export const IOS = /iPhone|iPod|iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
// the browser on an iPhone or iPad: Safari, Chrome or another (each another app round the same engine)
export const IOS_BROWSER = /CriOS/.test(ua) ? 'chrome' : /FxiOS|EdgiOS|OPiOS|GSA\//.test(ua) ? 'other' : 'safari';
// To another page of the game: another city, or this one with the whole look again. Safari's engine keeps a page that is left, whole, for a way back to it (the swipe from the screen's
// edge), the game's open connection or not. So after a change of city two cities lay in one process: 1,480 MB at rest and 1,970 at most while the new one loaded, against 1,130 and 1,440
// where the new page takes the old one's place in the tab's history (28 Dec 2026, what was left of an iPhone 13's crashes; measured in that engine here, Tartu to Tallinn). There the
// way back leaves the game; every other browser keeps its own.
// And each page gets a process of its own there (30 Dec 2026, that phone at Riga's speedway). Taking its place was not enough: the old page's memory lies in the tab's process as garbage until the
// engine clears it, which it does when its heap has about doubled, however long one waits, and the new city is unpacked on top. Four cities in one tab held 1,107, 1,302, 1,650 and 1,503 MB
// at most, and iOS ends such a page at some 2,000. What starts a new process is an answer whose Cross-Origin-Opener-Policy is another than the last page's. So the game's page
// stands at a second address with that header, /play (tools/vite-second.mjs, public/_headers), and each change of page goes from one address to the other: 1,105 to 1,140 each, with no page
// between and no wait. The page puts its address back to / at once and finds out by itself where a process was used before (index.html, its first script). Lying on its side in a frame it is
// the page round it that changes (public/turned.html), as the frame has the process of that one. Older than iOS 15.2: as before. node tools/second-page-test.mjs
//
// The next page then begins while this one is still being put away: its first scripts run before this one's `pagehide`. So the marks that say "a page of the game is open here" (the crash
// guard's, src/quality.js, the statistics', src/stats.js) are taken away before we go, or the next page could take them for those of a page that died: `onLeave(f)`.
const before = [];
export const onLeave = (f) => { before.push(f); };
export function leave() {
  for (const f of before) try { f(); } catch { /* the others all the same */ }
  try { sessionStorage.setItem('kvissuroam.went', (Number(sessionStorage.getItem('kvissuroam.went')) || 0) + 1); } catch { /* storage blocked */ }
}
// And a page that is left without `goPage`, loaded again by hand or gone for an address typed in, has taken nothing away as the next one begins (2 Jan 2027: in the first three days of this 15
// pages of the biggest iPhones "died" on the road, most the second, fourth or sixth of their tab, so from the second address; shown in that engine here: the next page found the last one's
// marks for its first 0.2 s and counted them, and the third in a day costs the newest look). So each page has a name here, kept for the tab, and holds a lock of that name as long
// as it lives: the browser gives it back once the page is put away or its process is gone. Before iOS 15.4 there are no such locks: nobody can tell, and it counts as it did.
const PAGE = 'kvissuroam.page', lockOf = (name) => `linnaring-page-${name}`;
// whether the page this tab showed last is alive still
export async function lastLives() {
  try {
    const name = sessionStorage.getItem(PAGE);
    if (!name || !navigator.locks?.query) return false;
    const all = await Promise.race([navigator.locks.query(), new Promise((ok) => setTimeout(ok, 1000))]);
    return !!all?.held?.some((l) => l.name === lockOf(name));
  } catch { return false; }
}
// this page is the tab's last one from now on: said as it goes on into the game (src/start.js), never by one that is only on its way to another address
export function liveHere() {
  if (!IOS || window.__turning) return;
  const name = Math.random().toString(36).slice(2), keep = () => { try { sessionStorage.setItem(PAGE, name); } catch { /* storage blocked */ } };
  try { navigator.locks?.request(lockOf(name), () => new Promise(() => {})).catch(() => {}); } catch { /* none to be had */ }
  keep();
  addEventListener('pageshow', (e) => { if (e.persisted) keep(); });
}
const round = (() => { try { return window.parent !== window ? window.parent.__turned || null : null; } catch { return null; } })();
export function goPage(url) {
  if (!IOS) { location.href = url; return; }
  const u = new URL(url, location.href);
  leave();
  if (round) { window.parent.location.replace((round.second ? '/turned.html' : '/turned2') + u.search); return; }
  if (u.origin === location.origin && u.pathname === '/') { if (window.__page?.second) u.hash = ''; else u.pathname = '/play'; }      // (to its own address with a # in it no page is loaded)
  location.replace(u.href);
}
// this page once more
export const loadAgain = () => { if (IOS) goPage(location.href); else location.reload(); };
// whether this page has a process of its own there
export const OWN_PROCESS = (() => { try { return IOS && !(round || window.__page).used; } catch { return false; } })();
