// SKY · <its name>: a pill beside the little map on a page with the new sky and colours of its own (src/city.js NEW_SKY without SKY_KEPT:
// Finland's cities and Riga, behind their keys; Estonia's keep their one sky),
// shown while driving with `tune=1` in the address, that goes from one of its styles (styles.js) to the next in place, so skies can be compared on one view
// (Martin, 24 Dec 2026: "you can think of some totally new artsy styles aswell"). The address keeps the pick (`sky=copper`), so a
// page loaded again or a link sent on opens with it; `skyold=0.3` is how much of the old sky's colours the evening has.
import { STYLES } from './styles.js';

// Whether this page may have another sky than its city's own: only one with the sliders (`tune=1`), and the test server's. Every player had the pill for
// an evening (Martin, 27 Dec 2026: "Remove the sky button in live pages"), so an address it left a sky in is not listened to without them:
// whoever has such a page saved could not change it back.
export const skyTry = (params) => params.get('tune') === '1' || !!import.meta.env.DEV;

// what a page opens with: its city's own sky (`first`, a style's name: SKY_FIRST in src/cities/<city>.js; the evening where it has
// none), unless the address asks for another
const at = (name) => Math.max(0, STYLES.findIndex((x) => x.name === name));
export function skyPick(params, first) {
  const o = { sky: at(first) }, s = (params.get('sky') || '').toUpperCase(), i = STYLES.findIndex((x) => x.name === s), k = parseFloat(params.get('skyold'));
  if (i >= 0) o.sky = i; else if (/^\d+$/.test(s) && +s < STYLES.length) o.sky = +s;
  if (Number.isFinite(k)) o.skyold = Math.min(1, Math.max(0, k));
  return o;
}

// the numbers of the styles a city goes through: its own few (`SKY_THEMES` in its src/cities/ file), else all that are no city's own
export const skyList = (names) => (names ? names.map(at) : STYLES.map((_, i) => i).filter((i) => !STYLES[i].own));
// the pick in the address, so that the page loaded again or a link sent on opens with it; none for what it opens with anyway
export function skyKeep(i, first) {
  const u = new URL(location.href);
  if (i !== at(first)) u.searchParams.set('sky', STYLES[i].name.toLowerCase()); else u.searchParams.delete('sky');
  history.replaceState(history.state, '', u);
}

export function createSkyPill(sky, { touch = false, shown, first, themes }) {
  const list = skyList(themes);
  const b = document.createElement('button');
  b.id = 'skypill';
  b.title = 'The next sky (with Shift the one before)';
  // (beside the little map. On a phone in the gap right of it, under the race button and its line of votes: at the map's top it lay over
  // that line and against the lap timer. A race's standings stand in that gap, so it is away for a race's lights and its list. On a
  // computer at the map's foot, where the screen's left is the names online: at the left's middle it lay over them in a small window.
  // Over the driving screen and a phone's buttons, under whatever opens over those: at 60 it lay on LAP TIMES' city tabs)
  const where = touch ? 'left:var(--gapl);top:calc(max(10px, env(safe-area-inset-top, 0px)) + 42px + var(--rbh));'
    : 'left:calc(max(14px, env(safe-area-inset-left, 0px)) + clamp(170px, 24vw, 280px) + 10px);bottom:max(18px, env(safe-area-inset-bottom, 0px));';
  b.style.cssText = `position:fixed;${where}z-index:7;border:0;border-radius:999px;`
    + 'padding:7px 12px;font:600 11px/1 system-ui,sans-serif;letter-spacing:.06em;cursor:pointer;background:rgba(27,15,46,.75);color:#ffd9ef;display:none;';
  const say = () => { const t = `SKY · ${sky.names[sky.get('sky')]}`; if (b.textContent !== t) b.textContent = t; };
  for (const ev of ['pointerdown', 'mousedown', 'touchstart', 'dblclick']) b.addEventListener(ev, (e) => e.stopPropagation());
  b.addEventListener('click', (e) => {
    e.stopPropagation();
    const n = list.length, was = list.indexOf(sky.get('sky')), i = list[was < 0 ? 0 : (was + (e.shiftKey ? n - 1 : 1)) % n];
    sky.put('sky', i); say(); b.blur(); skyKeep(i, first);
  });
  document.body.append(b);
  const race = document.body.classList, away = () => touch && (race.contains('racegrid') || race.contains('racelist'));
  setInterval(() => { let v = 'none'; try { v = shown() && !away() ? '' : 'none'; } catch { /* (before the page has its mode) */ } if (b.style.display !== v) b.style.display = v; if (!v) say(); }, 300);
  return b;
}
