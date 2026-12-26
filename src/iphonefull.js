// Full screen on an iPhone, as near as a page can get it.
//
// Martin, 26 Dec 2026, with a friend's iPhone 16 Pro: "Also check full screen thing" ("ei teinud täisekraaniks", in Chrome and Safari). No
// browser on an iPhone lets a page go full screen (an iPad's does), so until then an iPhone had no FULL button and nothing said why. In
// landscape the bar takes a sixth of the height. Two things take it away:
//   1  one swipe up on a page that can scroll: the browser slides its bars out of sight. The game is no page that scrolls, so there was nothing
//      to swipe. This card makes it one while it is up, and what is on the screen stays where it is (the body is fixed). Once the bars are away
//      the page stays as tall as it is (on a page with nothing to scroll the browser would bring them back) and no finger scrolls it any more.
//      A tap at the screen's very top edge brings them back, and FULL with them.
//   2  the game added to the Home Screen: opened from there it has no bars at all.
// Built for iPhones' browsers alone (src/main.js asks for this file only there). /stats says how often the swipe worked (`barsAway`) and how often
// the bars stayed (`barsKept`), as no real iPhone was at hand. node tools/iphone-full-test.mjs
const SPARE = 24;            // px of the screen's height a page may lack without a bar being up
const SWIPED = 40;           // px the page has gone for a finger to have swiped
const WAIT = 1300;           // ms the browser has to slide its bars away after a swipe

const SWIPE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V5M6 11l6-6 6 6"/></svg>';
const SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M8 10H5v11h14V10h-3"/></svg>';
const FULL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>';

// btn: the FULL button; menu: the garage; toast(text, ms); count(key): for /stats
export function createIphoneFull({ btn, menu, toast, count }) {
  const root = document.documentElement;
  const short = Math.min(screen.width, screen.height);
  const wide = () => innerWidth > innerHeight;
  const bars = () => wide() && short - innerHeight > SPARE;
  let open = false, tall = false, late = 0;

  const card = document.createElement('div');
  card.id = 'fullcard';
  card.className = 'hidden';
  card.innerHTML = `<div class="fc">
    <button class="x" type="button" aria-label="Close">✕</button>
    <h3>FULL SCREEN</h3>
    <p class="way"><i class="up">${SWIPE}</i><span><b>SWIPE UP HERE</b><small>The browser's bars slide away. A tap at the very top of the screen brings them back.</small></span></p>
    <p class="way"><i>${SHARE}</i><span><b>OR FOR GOOD: ADD TO HOME SCREEN</b><small>In the browser: Share, then Add to Home Screen. Opened from its icon the game has the whole screen every time. It asks for your name once more there.</small></span></p>
  </div>`;
  document.body.appendChild(card);
  const swipeText = card.querySelector('.way small');
  const SAID = swipeText.textContent;
  const pill = document.createElement('button');
  pill.id = 'fullpill';
  pill.type = 'button';
  pill.dataset.act = 'full';
  pill.title = 'Full screen';
  pill.innerHTML = `${FULL}<span>FULL SCREEN</span>`;
  menu.appendChild(pill);

  const setTall = (v) => {
    if (tall === v) return;
    tall = v;
    root.classList.toggle('tall', v);
    if (!v) scrollTo(0, 0);
  };
  const close = () => { open = false; clearTimeout(late); late = 0; card.classList.add('hidden'); if (bars()) setTall(false); };
  function show() {
    if (open || !bars()) return;
    open = true;
    swipeText.textContent = SAID;
    card.classList.remove('hidden', 'kept');
    setTall(true);
  }
  // (the bars' coming and going is a change of the page's height, in steps while they slide)
  function look() {
    const up = bars();
    btn.classList.toggle('hidden', !up);
    pill.classList.toggle('hidden', !up);
    if (open && wide() && !up) { count('barsAway'); close(); toast('FULL SCREEN', 1400); }
    else if (!open && tall && up) setTall(false);
    else if (open && !wide()) close();
  }
  function scrolled() {
    if (!open || late || scrollY < SWIPED) return;
    late = setTimeout(() => {
      late = 0;
      if (!open || !bars()) return;
      if (!card.classList.contains('kept')) count('barsKept');
      card.classList.add('kept');
      swipeText.textContent = 'This browser keeps its bars up. The Home Screen takes them away.';
      scrollTo(0, 0);
    }, WAIT);
  }
  addEventListener('scroll', scrolled, { passive: true });
  for (const ev of ['resize', 'orientationchange']) addEventListener(ev, () => { look(); setTimeout(look, 400); });
  card.addEventListener('click', (e) => { if (e.target === card || e.target.closest('.x')) close(); });
  look();
  return {
    show,
    get open() { return open; },
    // the page is tall and scrolled on purpose: what puts it back at its top leaves it alone
    get tall() { return tall; },
  };
}
