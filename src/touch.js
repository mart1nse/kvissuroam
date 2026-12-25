// Is this page on a touch device to the game: a phone or a tablet, which gets the pedals on the screen and a phone's setup?
//
// Martin, 24 Dec 2026: "A lot of people have regular work laptops ... even up to newer dells and HP's. ... find 20 items that could be
// optimized to increase the smoothness there". Many of those are sold with a screen that can be touched, and until then any browser that knew
// touch events ('ontouchstart' in window) was a phone to the game. A ThinkPad or a Latitude with its keyboard and touchpad was driven with the
// pedals over the picture, without gamepads, the manual gearbox or the lap times' button, and drawn a phone's way: no shadows of the sun, and
// a phone's ladder, whose lowest rungs draw for a phone's small screen, so an old laptop could not go as low as one without the touch screen.
//
// So a computer is told by what it points with first. `pointer: fine` is a mouse or a touchpad; a laptop folded into a tablet, or a Surface
// without its keyboard, says `coarse` and is a tablet as before. Phones, tablets and iPads: as before in every case.
//   touchPage(o)   the rule by itself (tools/touch-test.mjs)
//   TOUCH          this page's answer (a worker has no pointer: false there)
//   TOUCH_SCREEN   a computer whose screen can be touched: its options have PEDALS ON THE SCREEN (`touchChoice`), for whoever plays on it by
//                  hand; the pick is kept in the browser (`kvissuroam.touch`), `?touch=1` and `?touch=0` in the address go before it
// Some laptops that fold say `coarse` with their keyboard open (Windows takes them for tablets): one that is driven with the arrow keys all
// the same starts as a computer the next time.
export const TOUCH_KEY = 'kvissuroam.touch';

// ua: the browser's name of itself; points: navigator.maxTouchPoints; coarse: matchMedia('(pointer: coarse)'); events: 'ontouchstart' in window;
// pick: '1' or '0' where somebody has said
export const phoneOS = (ua = '', points = 0) => /Android|iPhone|iPod|iPad|Mobi/i.test(ua) || (/Macintosh/.test(ua) && points > 1);
export function touchPage({ ua = '', points = 0, coarse = false, events = false, pick = '' } = {}) {
  if (pick === '1') return true;
  if (pick === '0') return false;
  return phoneOS(ua, points) ? coarse || events : coarse;
}

const ON_PAGE = typeof document !== 'undefined' && typeof matchMedia === 'function' && typeof navigator !== 'undefined';
const seen = ON_PAGE ? { ua: navigator.userAgent, points: navigator.maxTouchPoints || 0, coarse: matchMedia('(pointer: coarse)').matches, events: 'ontouchstart' in window } : {};
const asked = () => { try { return new URLSearchParams(location.search).get('touch') || localStorage.getItem(TOUCH_KEY) || ''; } catch { return ''; } };
export const TOUCH = ON_PAGE && touchPage({ ...seen, pick: asked() });
export const TOUCH_SCREEN = ON_PAGE && !phoneOS(seen.ua, seen.points) && (seen.points > 0 || seen.events || seen.coarse);

// The options' PEDALS ON THE SCREEN on such a computer. box: its section, hidden in the page until here; view: the 3D picture;
// driving(): somebody drives; toast(text, ms); go(): the page loads again
export function touchChoice({ box, view, driving, toast, go = () => location.reload() }) {
  if (!TOUCH_SCREEN || !box) return;
  const keep = (v) => { try { localStorage.setItem(TOUCH_KEY, v); } catch { /* a private window */ } };
  box.classList.remove('hidden');
  for (const b of box.querySelectorAll('[data-pedals]')) b.classList.toggle('on', (b.dataset.pedals === '1') === TOUCH);
  box.addEventListener('click', (e) => {
    const b = e.target.closest('[data-pedals]');
    if (!b || (b.dataset.pedals === '1') === TOUCH) return;
    keep(b.dataset.pedals);
    toast('ONE MOMENT · THE GAME LOADS AGAIN', 3000);
    setTimeout(go, 500);
  });
  let n = 0;
  if (TOUCH) {
    const typed = (e) => {
      if (e.repeat || !/^Arrow/.test(e.code) || !driving() || ++n < 25) return;
      removeEventListener('keydown', typed);
      keep('0');
    };
    addEventListener('keydown', typed);
  } else {
    const touched = (e) => {
      if (e.pointerType !== 'touch' || !driving() || ++n < 3) return;
      view.removeEventListener('pointerdown', touched);
      toast('PEDALS ON THE SCREEN? OPTIONS (O) · TOUCH SCREEN', 5000);
    };
    view.addEventListener('pointerdown', touched);
  }
}
