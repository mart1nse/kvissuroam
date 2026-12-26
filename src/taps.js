// A phone's buttons go by the finger itself, not by the browser's `click`.
//
// Martin, 26 Dec 2026: "some buttons like options etc some times do not react on iPhone", and a friend's iPhone 16 Pro, "nupud ei töötanud
// osaliselt", in Chrome and Safari alike. A browser makes a click only of one finger by itself that hardly moves. So it made none while the other
// thumb was on GAS or a steering button (most of a drive), none where the finger slid a little on the glass, and Safari now and then none where
// something came into the picture under the finger. Here a tap is a finger that comes down on a thing and goes up from it, whatever the other
// fingers do: the click is sent from here at once, and the one the browser may send after it is not wanted any more.
//
// Every place that listens for `click` works as it did, and a new button needs nothing. Left to the browser: links and boxes to type in, the
// pedals (src/input.js has them by the pointer), and the 3D view and the big map, which take taps of their own.
//   SCROLLS     the lists that a finger drags: there a finger that moved has scrolled, and pressed nothing
//   touchTaps() starts it (src/main.js, touch pages alone); node tools/tap-test.mjs
export const SCROLLS = '#cards, #board, #options, #rlist .tb, #roster, #dragask .pick .rows, #gmap .r2p, #gmap .ql, #gmap .ks';
const PRESS = 'button, [role="button"], [data-act]';
const NATIVE = 'a[href], input, select, textarea, label, summary, .pad, [data-ctl]';
const SLOP = 10;       // px a finger may move on something that is no button, or in a list that scrolls
const ROUND = 14;      // px past a button's edge where a finger that came down on it still presses it
const AFTER = 500;     // ms in which the browser's own click for the same tap may still come

export function touchTaps() {
  const down = new Map();      // the fingers on something that can be tapped: Touch.identifier -> { target, press, x, y, off }
  let sent = null;             // the last click sent from here: { x, y, t }
  let rolled = null, rolledAt = 0;      // the list that scrolled last, and when

  // (the list was written anew under the finger, as the standings are every second: the same row or button as it stands there now)
  const standing = (d, x, y) => {
    if (d.target.isConnected) return d.target;
    if (d.press?.isConnected) return d.press;
    const now = document.elementFromPoint(x, y);
    return now && now.tagName === d.target.tagName && now.textContent === d.target.textContent ? now : null;
  };
  const still = (d, x, y) => {
    if (d.off) return false;
    if (Math.hypot(x - d.x, y - d.y) <= SLOP) return true;
    if (!d.press || d.press.closest(SCROLLS)) return false;
    const r = d.press.getBoundingClientRect();
    return x > r.left - ROUND && x < r.right + ROUND && y > r.top - ROUND && y < r.bottom + ROUND;
  };
  const forget = (id, d) => {
    down.delete(id);
    for (const o of down.values()) if (o.target === d.target) return;
    d.target.removeEventListener('touchend', up);
    d.target.removeEventListener('touchcancel', gone);
  };
  function up(e) {
    for (const t of e.changedTouches) {
      const d = down.get(t.identifier);
      if (!d) continue;
      forget(t.identifier, d);
      const x = t.clientX, y = t.clientY;
      if (!e.cancelable || !still(d, x, y)) continue;      // (not cancelable: the browser is scrolling with it)
      const at = standing(d, x, y);
      if (!at) continue;
      e.preventDefault();
      if (d.press?.disabled) continue;
      // (the browser would have taken the keyboard's box away from a name being typed, which is what saves the name)
      const box = document.activeElement;
      if (box?.matches?.('input, textarea, select') && !box.contains(at)) box.blur();
      sent = { x, y, t: performance.now() };
      at.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, composed: true, view: window, detail: 1, clientX: x, clientY: y, screenX: t.screenX, screenY: t.screenY }));
    }
  }
  function gone(e) { for (const t of e.changedTouches) { const d = down.get(t.identifier); if (d) forget(t.identifier, d); } }

  document.addEventListener('touchstart', (e) => {
    for (const t of e.changedTouches) {
      const target = t.target, press = target.closest?.(PRESS);
      if (!target.closest || target.closest(NATIVE) || (target.tagName === 'CANVAS' && !press)) continue;
      // (a finger that stops a list still rolling presses nothing)
      const off = !!rolled && performance.now() - rolledAt < 150 && rolled.contains(target);
      down.set(t.identifier, { target, press, x: t.clientX, y: t.clientY, off });
      // (on the thing itself: once it is taken out of the page, its touch goes nowhere else)
      target.addEventListener('touchend', up, { passive: false });
      target.addEventListener('touchcancel', gone, { passive: true });
    }
  }, { capture: true, passive: true });
  document.addEventListener('scroll', (e) => {
    if (!e.target.closest?.(SCROLLS)) return;
    rolled = e.target; rolledAt = performance.now();
    for (const d of down.values()) if (rolled.contains(d.target)) d.off = true;
  }, { capture: true, passive: true });
  addEventListener('click', (e) => {
    if (!e.isTrusted || !sent || performance.now() - sent.t > AFTER || Math.hypot(e.clientX - sent.x, e.clientY - sent.y) > 30) return;
    sent = null;
    e.preventDefault();
    e.stopImmediatePropagation();
  }, true);
}
