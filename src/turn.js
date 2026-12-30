// A phone held upright: the screen that asks for it to be turned (#rotate in index.html), and what helps where turning it does nothing.
//
// Martin, 28 Dec 2026, with a player's picture out of Facebook: a dark page, one line, "Turn your phone sideways to drive", and that was all of the
// game they saw. With auto-rotate off, or in an app's own browser that keeps its page upright, turning the phone changes nothing. So now:
//   TURN IT FOR ME   the browser is asked for the whole screen and to turn it (Chrome on Android does that with auto-rotate off too). Where it will not,
//                    the game goes on in a frame that lies on its side (public/turned.html), on any phone and in any browser
//   held sideways    for two seconds with the screen still upright: that same frame by itself. By the phone's own sense of what is down, which an
//                    iPhone tells no page without a question, so there it takes the button. Never where the screen has turned once: there it works
//   an app's browser (Facebook, Instagram ...) is named, with a button to the phone's own
// The game is loaded behind this screen all the while, as before, but on an iPhone (`onItsSide`). It is the page's first script (src/start.js), so the frame comes before most of the load.
// /stats counts the visits played turned (`turned`). node tools/turn-test.mjs
import { leave } from './iphone.js';

const MARK = 'kvissuroam.turned';
const HELD = 2000;           // ms on its side with the screen upright before the picture is turned by itself
const FLAT = 6.5, UP = 5;    // m/s2: on its side when gravity lies so much along the short edge, and less than this along the long one

// the app whose own browser this is, by the browser's name of itself; '' in a browser proper
export function appOf(ua = '') {
  if (/Instagram/.test(ua)) return 'Instagram';
  if (/\bMessenger|MessengerForiOS|FB_IAB\/(Orca|MESSENGER)/i.test(ua)) return 'Messenger';
  if (/FBAN|FBAV|FB_IAB/.test(ua)) return 'Facebook';
  if (/musical_ly|BytedanceWebview|TikTok/i.test(ua)) return 'TikTok';
  if (/LinkedInApp/.test(ua)) return 'LinkedIn';
  if (/Snapchat/.test(ua)) return 'Snapchat';
  if (/Android.*; wv\)/.test(ua)) return 'an app';
  return '';
}
// which way to turn the picture for a phone that lies on its side: 90 (its top to the left), -90, 0 not on its side.
// Safari has the opposite signs of everybody else.
export const sideOf = (x, y, ios = false) => (Math.abs(x) > FLAT && Math.abs(y) < UP ? ((ios ? -x : x) > 0 ? 90 : -90) : 0);

// the turned page round this one, where the game runs in its frame
const outer = (() => { try { return window.parent !== window ? window.parent.__turned || null : null; } catch { return null; } })();
export const TURNED = !!outer;

const upright = matchMedia('(orientation: portrait) and (pointer: coarse)');
const ua = navigator.userAgent;
const IOS = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));

// An iPhone held upright: the game's own start waits until the phone lies on its side (Martin, 30 Dec 2026, an iPhone 13 in Chrome: "Weird look on
// opening": the phone on its side, Chrome's bars drawn out wide, and under them nothing but the top of the screen above, still laid out 390 px wide and
// blown up to 844). That browser turns its picture together with the page and waits for the page's new layout, and in its first half minute the game
// holds the page for up to two seconds at a time. So nothing is unpacked, built or drawn behind the screen that asks for the turn; the files come
// meanwhile (tools/vite-preload.mjs), and the start goes on once the turn is done. Not in the frame, not on other phones, not for a turn later on.
// (`window.orientation` goes by the phone, not by the page's layout: should the page keep its upright one all the same, the start does not wait for ever)
const SETTLE = 450;          // ms from the turn to the start: iOS takes some 300 for it
export async function onItsSide() {
  if (outer || !/iPhone|iPod/.test(ua) || !upright.matches) return;
  window.__upright = true;      // (index.html: the load is not late, it has not begun)
  for (let since = 0; since < SETTLE;) {
    await wait(50);
    since = !upright.matches ? since + 50 : Math.abs(window.orientation) === 90 ? since + 10 : 0;
  }
  window.__upright = false;
}

let going = false;
function lie(side = 0) {
  if (outer) { outer.turn(); return; }
  if (going) return;
  going = true;
  window.__turning = true;      // (src/stats.js: this visit is counted by the page in the frame)
  let ref = window.__arrivedRef || '';
  try { ref ||= new URL(document.referrer).hostname; } catch { /* none */ }
  try { sessionStorage.setItem(MARK, JSON.stringify({ side, ref })); } catch { /* storage blocked: the frame all the same */ }
  if (IOS) leave();
  location.replace((IOS && !window.__page?.second ? '/turned2' : '/turned.html') + location.search);      // (an iPhone's second address: a process of its own, goPage in src/iphone.js)
}

// the browser's own way: true once the screen lies sideways
async function native() {
  if (!document.fullscreenEnabled || !screen.orientation?.lock) return false;
  const ask = (async () => {
    try {
      await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
      await screen.orientation.lock('landscape');
    } catch (err) {
      if (err?.name !== 'AbortError') return false;      // (AbortError: src/main.js asked too, for the same tap)
    }
    for (let i = 0; i < 12 && upright.matches; i++) await wait(80);
    return !upright.matches;
  })();
  return Promise.race([ask, wait(2500).then(() => !upright.matches)]);
}

function openOutside(note) {
  const here = `${location.host}${location.pathname}${location.search}`;
  if (/Android/.test(ua)) location.href = `intent://${here}#Intent;scheme=https;end`;
  else if (/Instagram/.test(ua)) location.href = `instagram://extbrowser/?url=${encodeURIComponent(`https://${here}`)}`;
  else window.open(`x-safari-https://${here}`);
  setTimeout(() => { if (!document.hidden) note.textContent = 'Nothing opened? Use the menu at the top or bottom of this window: Open in browser.'; }, 1600);
}

const box = document.getElementById('rotate');
if (box) {
  const btn = document.getElementById('turnbtn'), app = appOf(ua);
  btn.addEventListener('click', async () => {
    if (btn.disabled) return;
    btn.disabled = true;
    if (outer || !(await native())) lie();
    btn.disabled = false;
  });
  if (app) {
    const row = document.getElementById('inapp'), note = row.querySelector('p');
    note.textContent = app === 'an app' ? 'You are in an app\'s own browser. The game runs best in your phone\'s.' : `You are in ${app}'s own browser. The game runs best in your phone's.`;
    row.classList.remove('hidden');
    row.querySelector('button').addEventListener('click', () => openOutside(note));
  }
}

if (outer) {
  // (where this visit came from, for src/stats.js: the page round this one is no site that linked here)
  if (outer.ref) window.__arrivedRef ||= outer.ref;
  for (const ev of ['pointerup', 'touchend']) addEventListener(ev, () => { if (!upright.matches) outer.tap(); }, { passive: true, capture: true });
} else {
  let was = null;
  try { was = JSON.parse(sessionStorage.getItem(MARK)); } catch { /* none */ }
  if (was && upright.matches && !window.__page?.leaving) lie(was.side);      // (the page loaded again)
  let turns = !upright.matches, from = 0, side = 0, n = 0;
  upright.addEventListener('change', () => { if (!upright.matches) turns = true; });
  const felt = (e) => {
    if (turns || going) { removeEventListener('devicemotion', felt); return; }
    const g = e.accelerationIncludingGravity, s = g && g.x != null && !document.hidden ? sideOf(g.x, g.y, IOS) : 0;
    if (!s || s !== side || !from) { side = s; from = s ? e.timeStamp : 0; n = 0; return; }
    if (++n >= 5 && e.timeStamp - from > HELD && upright.matches) lie(s);
  };
  if (upright.matches) addEventListener('devicemotion', felt);
}
