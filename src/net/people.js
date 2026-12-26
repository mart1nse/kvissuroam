// Who is online, next to the minimap: "3 ONLINE" plus small notes as people join and leave.
// Everyone connected to this city's room counts, in the garage or watching too (Martin, 2026-11-29: "they still hold
// a place in the server": the same count as the city buttons and the other city's count; from 17 Nov until then only
// cars on the map counted), but not one with the game in a background tab or a minimised window (Martin, the same
// evening: "more fair"), mp.present(). Those not on the map are listed greyed, "(garage)" or "(watching)". On desktop (Martin, 2026-11-24) the list grows up from
// the minimap: the count, your line over it, then the names over that as far as there is room under the race
// button (its vote line and chip). While the race list or results show there, the race panel comes first (down
// to your line at most) and the names fill what is left under it (Martin, 24 Nov).
// The names go from A to Z whatever their letters' case, read from the top down on every list (Martin, 26 Nov:
// "helps to find people to watch"). Those in the garage or watching (greyed) go at the far end from your line, the
// end that is cut off when not all fit (Martin, 27 Nov: "so if it is cut they are in the cut part"): on desktop at
// the top, over the drivers, the list resting at its bottom end next to your line, the wheel scrolling up to the
// rest and "+N MORE" over the names saying how many are above the view; on phones at the bottom, before "+N MORE".
// On phones (Martin, 2026-11-24) the list sits on the right, beside the race button and down to the gas pedal:
// the count, your line, then as many names as fit there (a name with a lap record takes its line and a bit),
// then "+N MORE". No joined/left notes on phones (no room there for them). Since 26 Dec 2026 two or three names there, more by a press (src/citybar.js).
// On the big map a list of everyone online; tapping a name centres the map on that car. On desktop (Martin,
// 2026-11-25) a second click on the same name closes the map and watches that car (src/spectate.js), and a
// second click on your own line, while watching, takes you back to your car; the picked row says so. The car
// icons on the map itself do not start watching (Martin: only the list).
// While a race vote has votes in (Martin, 2026-11-23), each name that may vote gets a small mark in
// front: a lit tick when voted, a faint ring when not. Gone again when the vote is over.
// On desktop (Martin, 2026-11-23) a name in the list is a button: it follows that player's car as a spectator
// (src/spectate.js); your own line takes you back to your car. On phones too since 2 Dec 2026 (Martin): there a name
// takes two taps (TAP AGAIN TO WATCH), as it stands beside the gas pedal; the big map's list works as on desktop. Spectators are listed like those in the garage,
// as "(watching)", never whom (Martin, 2026-11-23: anonymous); a player being watched has "WATCHED · N" after
// their name in everyone's list (their own line too), without names, and a spectator sees "WATCHING" on theirs.
// In front of each colour dot of a player on the map (Martin, 2026-11-23) a small thumb: a thumbs up for them,
// shown as a neon sign in their back window (src/kudos.js); faint for 30 s after sending, and for the rest of the
// day once three went to the same player (src/net/kudosrules.js).
// Those we gave a thumbs up today (Martin, 29 Nov: "sticky that player's name ... right above my name") are listed
// together next to your line, A to Z, with a thin line between them and the rest: on desktop at the bottom of the
// names, just over your line; on phones, where the names go down from your line, at the top just under it. Only
// those on the map (one in the garage or watching stays greyed at the far end). Their arrows pulse on the minimap.
// On desktop (Martin, 2026-11-26) those on a timed Majoraadi run are listed under the MAJORAADI pill instead, the
// same rows (click to watch, the thumb, the car, the record): only their place changes.
import { escapeHtml } from '../race/race.js';
import { CARS } from '../cars/specs.js';
import { KUDOS_PAIR } from './kudosrules.js';
import { CITY, CITY_BAR, NAMES, SHORT, TITLE } from '../city.js';
import { busiest, onlineLine } from '../citybar.js';

const NOTE_MS = 6000;
const ARM_MS = 4000;              // phones: a name tapped once in the list waits this long for the second tap that watches
const LIST_MAX = 60;              // rows of room on desktop at most (the list scrolls past them)
const SEP_PX = 7;                 // desktop: the line between the liked players and the rest, its row's height
const SEP_EM = 0.55;              // phones: the same, in the list's em (a name's row is 1.45em: src/style.css)
const SEP = { id: ' sep', sep: true };    // that line's place in the list
const LIST_ALL = 120;             // names listed on desktop at most (the server lets 100 in)
// names from A to Z, capitals or not, the same order on every screen whatever its language (a player's id for two
// of the same name, so they do not swap places)
const ABC = new Intl.Collator('en', { sensitivity: 'base', numeric: true });
const byName = (a, b) => ABC.compare(a.name || '', b.name || '') || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
export const ME_COLOUR = '#ffd45e';
// the thumbs up button (src/kudos.js), the same neon thumb as the sign in the back window
// a drag strip's start tree, small: the challenge mark (dchBtn)
export const THUMB = '<svg viewBox="8 8 86 86" aria-hidden="true"><path d="M30 46L42 22Q46 11 53 15Q59 20 56 31L53 42L80 42Q88 42 87 49Q87 54 82 55Q87 57 86 62Q85 67 80 67Q85 69 84 73Q83 78 78 78Q82 80 81 84Q80 88 74 88L30 88ZM15 46L25 46L25 90L15 90Z"/></svg>';    // your own arrow on the maps         // rows on a phone, "+N MORE" included

export function createPeople({ mp, onFocus, votes, onWatch, watching = () => null, onKudos, staged = null, others = () => null, onCity = null, onDrag = null, dragRoster = null, dragVer = () => 0 }) {
  // The other city's players (?tln=1 only, Martin 30 Nov 2026: "it would actually be nice to see online players from
  // the other room too ... on map you can show it just as a list of tallinn, you can navigate to tallinn from that
  // part"): {city, n, list, v} from the answer its room already gives the city button's count every half minute
  // (src/race/board.js askOnline), so the server is asked nothing more. Listed after everyone here, at the end that is
  // cut off, under a line with the city's name that takes you there (desktop); on the big map under this city's names
  // with a GO button (phones too). Names
  // only: their cars are on another map, so no dot, no thumb, no watching.
  // (three cities since Pärnu, 5 Dec 2026: others() gives a list, one of each other city heard from)
  const allOthers = () => { const o = mp.shown ? others() : null; return Array.isArray(o) ? o : o ? [o] : []; };
  const otherCity = () => allOthers().filter((o) => o.n > 0);
  const ocV = (l) => l.map((o) => o.v).join('.');
  const ocSort = (l) => [...l].sort((a, b) => ((a.drv || a.at === 'stage') - (b.drv || b.at === 'stage')) || ABC.compare(a.name, b.name));
  // a thumbs up button for a player on the map: lit, or faint while the last one to them is under 30 s old or
  // they had their share from us today
  const kuBtn = (p) => {
    if (!onKudos || mp.stealth) return '';
    const w = mp.kudosWait(p.id);
    return `<b class="ku${w > 0 ? ' wait' : ''}" data-ku="${escapeHtml(p.id)}" title="${w === Infinity ? `Thumbs up: ${KUDOS_PAIR} given today` : 'Thumbs up'}">${THUMB}</b>`;
  };
  // a drag race challenge for a driver on the map whose page can drive the drag strip (?drag=1, desktops; Martin 2 Dec
  // 2026: "add the challenge some player to a drag option"): a small start tree after the thumb, src/race/drag.js
  const dchBtn = (p) => (onDrag && p.dg && mp.online && !mp.stealth ? `<b class="dch" data-dch="${escapeHtml(p.id)}" title="Challenge ${escapeHtml(p.name)} to a drag race">DRAG</b>` : '');
  const dchClick = (e) => {
    const b = e.target.closest('[data-dch]');
    if (!b) return false;
    e.stopImmediatePropagation(); e.preventDefault();
    const p = mp.drivers().find((x) => x.id === b.dataset.dch);
    if (onDrag(b.dataset.dch, p?.name || '')) b.classList.add('sent');
    return true;
  };
  const kuClick = (e) => {
    const b = e.target.closest('[data-ku]');
    if (!b) return false;
    e.stopImmediatePropagation(); e.preventDefault();
    if (mp.kudos(b.dataset.ku)) { onKudos(b.dataset.ku); b.classList.add('wait', 'sent'); last = ''; }
    return true;
  };
  // a vote mark for one player id ('' when no vote is open or they may not vote)
  // the car a player drives, short (Martin, 2026-11-23: STI, M3, F40, ...)
  const carTag = (id) => { const t = id && CARS[id]?.tag; return t ? ` <small class="car">${escapeHtml(t)}</small>` : ''; };
  const mark = (vm, id) => (vm && id && vm.can(id) ? (vm.has(id) ? '<u class="vt on"></u>' : '<u class="vt"></u>') : '');
  const box = document.createElement('div');
  box.id = 'people';
  // (Martin, 2026-11-23: the count on top, then you, then the others; no light before the count)
  box.innerHTML = '<div class="count hidden"><span></span><small class="split hidden"></small></div><div class="me"></div><ul class="who hidden"></ul><div class="up hidden"></div><ul class="feed"></ul><ul class="who st hidden"></ul>';
  document.querySelector('#hud').appendChild(box);
  // (src/citybar.js: ONLINE TOTAL, this city and on a computer the three busiest others in place of the count and all the cities under it.
  // `sel` a computer's city whose names the list shows. A phone has your name under that line and others below it down to GAS (Martin, the same night:
  // "add my username back and in cases there is room, others too"), and a press on the line shows more of them, `open`. Your own line is one of
  // those there, and stands by itself only while it has something to say: offline, the queue, watching somebody)
  let sel = null, open = false, lineLast = '';
  if (CITY_BAR) box.querySelector('.count').classList.add('oline');
  const elCount = box.querySelector('.count'), elNum = elCount.querySelector('span'), elSplit = elCount.querySelector('.split'), feed = box.querySelector('.feed');
  const elWho = box.querySelector('.who'), elUp = box.querySelector('.up');   // (desktop: "+N MORE" over the names)
  const elSt = box.querySelector('.who.st');
  const elDl = box.querySelector('.dl');          // (phones: who drag races at Ülenurme now, one line: src/race/draglive.js)      // (desktop: those on a Majoraadi run, under its pill: src/style.css)

  const list = document.createElement('div');
  list.id = 'roster';
  list.className = 'hidden';
  // (Martin, 1 Dec 2026: the list covers the map; its head folds it to that one line, kept in this browser)
  const FOLD_KEY = 'kvissuroam.rosterFold';
  try { if (localStorage.getItem(FOLD_KEY) === '1') list.classList.add('fold'); } catch {}
  document.querySelector('#bigmap').appendChild(list);
  list.addEventListener('click', (e) => {
    if (kuClick(e)) { api.showRoster(); return; }
    if (onDrag && dchClick(e)) return;
    const go = e.target.closest('[data-city]');
    if (go) { onCity?.(go.dataset.city); return; }
    if (e.target.closest('h4.hd')) {
      const f = list.classList.toggle('fold');
      if (f) list.scrollTop = 0;
      try { localStorage.setItem(FOLD_KEY, f ? '1' : '0'); } catch {}
      return;
    }
    const li = e.target.closest('[data-i]');
    if (!li) return;
    const p = shown[+li.dataset.i];
    if (!p || p.x === undefined) return;
    const key = p.me ? 'me' : p.id;
    if (picked === key && canWatch(p)) { picked = null; onWatch(p.me ? null : p.id); return; }
    onFocus(p.x, p.z);
    if (picked !== key) { picked = key; api.showRoster(); }
  });
  let shown = [], myCar = null, rosterKey = '';
  let picked = null;                // big map, desktop: the row clicked once ('me' or a player id); a second click watches
  // (a second click watches a player on the map, or on your own line takes you back while watching)
  const canWatch = (p) => !!onWatch && (p.me ? !!watching() : p.x !== undefined && !idle(p));
  const touch = document.body.classList.contains('touch');
  // phones: the room for the names, from under your line down to the gas pedal, and a row's height (read from the
  // page once a second at most, at the start of a frame before anything is written; the pedal and the list stand still)
  let phoneAt = 0, phoneRoom = 0, phoneRh = 13, phonePush = 0, phoneSide = 0;
  const gas = touch ? document.querySelector('[data-ctl="up"]') : null, brake = touch ? document.querySelector('[data-ctl="down"]') : null;
  function fitPhone() {
    const t = performance.now();
    if (t < phoneAt) return;
    phoneAt = t + 1000;
    const g = gas?.getBoundingClientRect();
    if (!g || !g.height) return;
    phoneRh = (parseFloat(getComputedStyle(elWho).fontSize) || 10) * 1.45;
    // (the names start under the count and your line; on a short phone those two share a row)
    let under = Math.max(elCount.getBoundingClientRect().bottom, elMe.getBoundingClientRect().bottom);
    // (Martin 2026-11-25: the race button stands a little into the list's width on a taller phone; the names go
    // under it, only the count and your line beside it)
    const b = document.getElementById('rbtn')?.getBoundingClientRect(), bx = box.getBoundingClientRect();
    const push = !CITY_BAR && b && b.height && b.right > bx.left ? Math.max(0, Math.ceil(b.bottom + 4 - under)) : 0;
    if (push !== phonePush) { phonePush = push; elWho.style.marginTop = push ? `${push + 3}px` : ''; }
    under += push;
    let room = Math.max(0, Math.floor(g.top - 6 - (under + 4)));
    // (many cities: two or three names stand between the online line and GAS, one on a low screen. Where not even yours goes there, they stand to
    // the left of that pedal, or of a Rocket's FLIP, over BRAKE. And the names a press on the line shows are a sheet of two columns there, down to
    // BRAKE; on a short phone, with hardly a row over BRAKE, to the left of that one too)
    if (CITY_BAR) {
      const br = brake?.getBoundingClientRect(), flip = document.querySelector('#rocketpad .flip')?.getBoundingClientRect(), down = br?.top || g.top;
      let x = (flip?.width ? Math.min(flip.left, g.left) : g.left) - 8;
      if (open) {
        phoneSide = Math.floor((down - under - 14) / phoneRh);
        if (phoneSide < 4 && br) { phoneSide = 5; x = Math.min(x, br.left - 8); }
      } else {
        phoneSide = Math.floor((g.top - under - 7) / phoneRh);
        if (phoneSide < 1) phoneSide = Math.max(1, Math.min(3, Math.floor((down - under - 7) / phoneRh))); else x = bx.right;
      }
      room = Math.ceil(phoneSide * phoneRh) + (open ? 8 : 0);
      elWho.style.top = `${Math.ceil(under - bx.top + (open ? 4 : 3))}px`;
      elWho.style.right = `${Math.ceil(bx.right - x)}px`;
      elWho.style.setProperty('--rows', phoneSide);
      elWho.classList.toggle('side', open); elWho.classList.toggle('near', !open);
    }
    if (room !== phoneRoom) { phoneRoom = room; elWho.style.maxHeight = `${room}px`; }
  }
  // phones: how many rows go in that room ("+N MORE" counted in when not all do); a lap record goes on a line under
  // its name, so that row is 1.8 rows high (src/style.css gives the rows these heights)
  const rowH = (p) => (p.sep ? phoneRh * SEP_EM / 1.45 : phoneRh * (!p.oc && (mp.recordOf(p.name) || mp.hotOf?.(p.id)) ? 1.8 : 1));
  function phoneCap(sorted) {
    if (CITY_BAR) return open ? phoneSide * 2 : phoneSide;
    let h = 0, k = 0;
    for (; k < sorted.length; k++) { const a = rowH(sorted[k]); if (h + a > phoneRoom + 0.5) break; h += a; }
    if (k === sorted.length) return k;
    while (k > 0 && h + phoneRh > phoneRoom + 0.5) h -= rowH(sorted[--k]);
    return k + 1;
  }
  // desktop: how many rows fit between your line and the race button, and whether the race list is up
  // (read from the page at most three times a second, never every frame)
  let fitAt = 0, fitRows = LIST_MAX, raceList = false, nNames = 0;
  function fit() {
    const t = performance.now();
    if (t < fitAt) return;
    fitAt = t + 330;
    const rl = document.getElementById('rlist'), rb = document.getElementById('racebox');
    raceList = !!rl && !rl.classList.contains('hidden');
    const bottom = box.getBoundingClientRect().bottom;
    if (!bottom) return;
    const fs = parseFloat(getComputedStyle(box).fontSize) || 12;
    const rowH = elWho.firstElementChild?.getBoundingClientRect().height || fs * 1.35;
    rowPx = rowH + 1;                      // (the gap between rows: 1px)
    const under = elCount.offsetHeight + elMe.offsetHeight + feed.offsetHeight + 6;   // count, you, notes
    // the race panel ends above the count and your line at the lowest, and with others online takes at most
    // about 60% of the room (it scrolls to your row); the names fill what is left under it
    if (raceList) {
      const room = bottom - under - rl.getBoundingClientRect().top - 10;
      rl.style.maxHeight = `${Math.max(fs * 10, mp.shown && mp.count > 0 ? room * 0.6 : room)}px`;
    }
    const top = raceList ? rl.getBoundingClientRect().bottom + 10 : rb ? rb.getBoundingClientRect().bottom + 12 : 12;
    // (whole rows with the 1px gaps between them, so no row stands half cut at rest and "+N MORE" counts them all:
    // on 27 Nov a 1280x720 window said +16 MORE with 18 out of view)
    fitRows = Math.max(0, Math.min(LIST_MAX, Math.floor((bottom - under - top + 1 - sepPx) / rowPx)));
    // (Martin, 2026-11-24: all names listed, the mouse wheel scrolls those that do not fit; no scrollbar)
    // (Martin, 24 Nov: "+N MORE" kept when they do not all fit, on the side where the names out of view are,
    // over them; it takes one row)
    viewPx = Math.ceil((nNames > fitRows ? fitRows - 1 : fitRows) * rowPx - 1 + sepPx);
    const mh = `${viewPx}px`;
    if (elWho.style.maxHeight !== mh) { elWho.style.maxHeight = mh; edges(); }
  }
  // a soft fade at the end that has more names past it (desktop: the list rests at its bottom end, next to your
  // line, scrollTop 0 there and below 0 as the wheel goes up to the top)
  // (Martin 2026-11-24, 55 online: reading the list's height straight after changing it made the browser lay the
  // page out there and then, 5 to 15 ms each time somebody came, went or voted. The fade and the "+N MORE" go by
  // the rows' count and height and by where the wheel left the list, which the scroll event gives when it is laid out.)
  let scrolled = 0, rowPx = 0, viewPx = 0, upN = -1, sepPx = 0;    // (sepPx: the liked players' line and its gap, when shown)
  function edges() {
    // (how far the names reach past the view: the rows with their gaps less the view's height)
    const step = rowPx || 16;
    const over = elWho.classList.contains('hidden') || !viewPx ? 0 : rowCount * step - 1 + sepPx - viewPx;
    const up = Math.max(0, -scrolled);
    const a = over > 2 && up < over - 2, b = over > 2 && up > 2;
    if (a !== elWho.classList.contains('more-up')) elWho.classList.toggle('more-up', a);
    if (b !== elWho.classList.contains('more-down')) elWho.classList.toggle('more-down', b);
    // the names out of view above (all rows are the same height)
    const n = over > 2 ? Math.ceil((over - up - 2) / step) : 0;
    if (n !== upN) { upN = n; elUp.textContent = `+${n} MORE`; elUp.classList.toggle('hidden', n <= 0); }
  }
  if (!touch) elWho.addEventListener('scroll', () => { scrolled = elWho.scrollTop; edges(); }, { passive: true });
  // (the thumbs up button, before the click to watch: on a phone too)
  box.addEventListener('click', kuClick);
  if (onDrag) box.addEventListener('click', dchClick);
  if (CITY_BAR) box.addEventListener('click', (e) => {
    const b = e.target.closest('[data-sel]');
    if (!b) return;
    e.stopImmediatePropagation(); e.preventDefault();
    if (touch) { open = !open; phoneAt = 0; } else { sel = b.dataset.sel && b.dataset.sel !== sel ? b.dataset.sel : null; fitAt = 0; elWho.scrollTop = 0; }
    dirty = true;
  });
  // (the other city's line: off to that city, as its button at the top does)
  box.addEventListener('click', (e) => {
    const c = e.target.closest('[data-city]');
    if (!c || !onCity) return;
    e.stopImmediatePropagation(); e.preventDefault();
    onCity(c.dataset.city);
  });
  // (click a name to watch that car, your own line to come back)
  // (phones, Martin 2 Dec 2026: there too, but the names stand beside the gas pedal, so a name takes two taps: the
  // first lights it and says TAP AGAIN TO WATCH for ARM_MS, the second goes. A thumb slipping off the pedal watches nobody.)
  if (onWatch) box.addEventListener('click', (e) => {
    const li = e.target.closest('[data-id], .me');
    if (!li || (touch && li.classList.contains('gar'))) return;
    e.stopPropagation();
    if (li.classList.contains('me')) { onWatch(null); return; }
    const id = li.dataset.id;
    if (touch && !(armed === id && performance.now() < armedTill)) { armed = id; armedTill = performance.now() + ARM_MS; dirty = true; return; }
    armed = null;
    onWatch(id);
  });
  let armed = null, armedTill = 0;
  // not on the map: in the garage, or watching somebody else's car
  const idle = (p) => p.w === 'garage' || p.w === 'watch';

  // "22B STI LAP RECORD 1:23.45" in the list, the time in its own colour; phones' rows are narrow, so
  // there it goes on a line of its own under the name, "LAP RECORD 1:23.45" (the row shows the car
  // already), and the time is not cut off (Martin, 2026-11-23)
  const recTag = (r, tm) => {
    const words = tm && r.endsWith(` ${tm}`) ? r.slice(0, -tm.length - 1) : r;
    // ("22B STI · VELODROME RECORD": the car before the dot, left out on phones where the row shows it)
    const i = words.indexOf(' · ');
    const car = i > 0 ? words.slice(0, i + 3) : '';
    return `<small class="rec">${car ? `<span class="rc">${escapeHtml(car)}</span>` : ''}${escapeHtml(words.slice(car.length))}${tm ? ` <b>${tm}</b>` : ''}</small>`;
  };
  // on a timed lap now: the track and a stopwatch, like the record's tag but in cyan (Martin 1 Dec 2026: "if somebody
  // is on a velodrome hot lap or pirita hotlap add a similar [tag] like the lap record but a bit different ... PIRITA
  // and VELODROME and then some icon which would indicate hotlapping"; then: no HOTLAP word, the stopwatch says it, in a
  // colour of its own and a touch bigger)
  const hotTag = (track) => `<small class="rec hot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="9.2" r="5.6"/><path d="M8 9.2V6M6.2 1.8h3.6M12.4 4.4l1.1-1.1"/></svg>${escapeHtml(track)}</small>`;
  const elMe = box.querySelector('.me');
  let last = '', meLast = '', dirty = false, lookAt = 0;
  function refresh() {
    if (!touch) fit(); else fitPhone();
    const listMax = touch ? (phoneRoom >= phoneRh ? 1 : 0) : fitRows;
    // (stealth, ?off=100: a reminder that nobody else can see us)
    const recs = !(CITY_BAR && touch), myRec = recs && mp.name ? mp.recordOf(mp.name) : '';     // (a phone's few names are a row each, without their records)
    const nm = mp.name ? `YOU: ${mp.name}` : '';
    const wn = mp.shown ? mp.watchers() : 0, sp = watching();
    const nmMore = `${mp.stealth ? ' · HIDDEN' : ''}${mp.shown ? '' : mp.full ? (mp.queuePos ? ` · SERVER FULL · QUEUE ${mp.queuePos}` : ' · SERVER FULL') : ' · OFFLINE'}${wn ? ` · WATCHED · ${wn}` : ''}${sp ? ' · WATCHING' : ''}`;
    const vm = mp.shown ? votes?.() : null;
    // (phones, Martin 2026-11-24: the list is lined up on the right, so the colour dot goes at the right end of the
    // name; the thumb stays in front of it. The name in its own box, cut short there, so the dot is never cut off.)
    const row = (lead, dot, words, rec) => (touch ? `${lead}<span class="nm">${words}</span>${dot}${rec}` : `${lead}${dot}${words}${rec}`);
    const meHtml = nm ? row(mark(vm, mp.id), `<i style="--c:${ME_COLOUR}"></i>`, `${escapeHtml(nm)}${carTag(mp.car)}${escapeHtml(nmMore)}`, myRec ? ` ${recTag(myRec, mp.recordTime(mp.name))}` : '') : '';
    if (meHtml !== meLast) { meLast = meHtml; elMe.innerHTML = meHtml; }
    elMe.classList.toggle('back', !!sp);
    const drivers = mp.shown ? mp.drivers() : [];
    // (everyone connected counts, Martin 29 Nov; those not on the map are listed greyed at the far end)
    const everyone = mp.shown ? mp.present() : [];
    const n = mp.shown ? everyone.length + 1 : 0;
    const drive = drivers.filter((p) => !idle(p)).sort(byName);
    const onMap = new Set(drive.map((p) => p.id));
    const grey = everyone.filter((p) => !onMap.has(p.id)).sort(byName);
    const kuKey = onKudos ? drivers.filter((p) => mp.kudosWait(p.id) > 0).map((p) => p.id).join(',') : '';
    const liked = (p) => onMap.has(p.id) && mp.liked(p.id);
    const lkKey = drivers.filter(liked).map((p) => p.id).join(',');
    const onRun = !touch && staged ? staged() : null;
    const run = (p) => !!onRun?.size && !idle(p) && onRun.has(p.id);
    const oc = otherCity();
    // (both cities' rooms in the count, Martin 2 Dec 2026: "24 ONLINE / 13 TARTU 11 TLN, the other city name being
    // clickable"; the other's from the answer its room already gives every half minute, none while offline here)
    const o2 = allOthers();
    const top = CITY_BAR && !touch ? busiest(o2, sel) : [];
    if (sel && !top.some((o) => o.city === sel)) sel = null;
    if (CITY_BAR) elMe.classList.toggle('hidden', touch ? mp.shown && !sp : !!sel);
    if (armed && performance.now() > armedTill) armed = null;
    const key = `${armed || ''}|${sel || ''}|${open}|${CITY_BAR && meHtml}|${listMax}|${phoneRoom}|${n}|${o2.map((o) => o.city + o.n).join(',')}|${ocV(oc)}|${mp.name}|${kuKey}|${lkKey}|${vm?.key || ''}|${sp}|${onRun?.size ? [...onRun].join(',') : ''}|${drivers.map((p) => p.name + p.colour + p.car + p.w + p.wn + (p.dg ? 'd' : '') + mp.recordOf(p.name) + (mp.hotOf?.(p.id) || '')).join('|')}|${grey.map((p) => p.id + p.w + p.name + p.car).join(',')}`;
    if (key === last) return;
    last = key;
    // the city map's list follows the connection (lost, back) and the vote while the map is open
    if (myCar && rosterKey && rosterKey !== `${mp.shown}|${mp.shown ? mp.present().length : 0}|${vm?.key || ''}|${ocV(oc)}|${dragVer()}` && !list.classList.contains('hidden')) api.showRoster();
    elCount.classList.toggle('hidden', n === 0);
    const all = n + o2.reduce((a, o) => a + o.n, 0);
    if (CITY_BAR) {
      const line = onlineLine({ here: n, all, top, sel, touch });     // (written only when it changed: a press lasts longer than a look at the list)
      if (line !== lineLast) { lineLast = line; elCount.innerHTML = line; }
    } else {
      elNum.textContent = `${all} ONLINE`;
      elSplit.innerHTML = o2.length ? `<span>${n} ${SHORT[CITY]}</span>${o2.map((o) => `<b data-city="${o.city}" title="Drive in ${TITLE[o.city]}">${o.n} ${SHORT[o.city]}</b>`).join('')}` : '';
      elSplit.classList.toggle('hidden', !o2.length);
      elCount.classList.toggle('solo', all === 1);
    }
    // each name's dot has the colour of that player's arrow on the maps (Martin, 2026-11-21)
    const rowOf = (p) => {
      if (p.sep) return { id: SEP.id, cls: 'sep', html: '', nod: true };
      if (p.self) return { id: p.id, cls: 'self', nod: true, html: meHtml };
      if (p.go) return { id: p.id, cls: 'city go', nod: true, html: `<b data-city="${p.city}" title="Drive in ${TITLE[p.city]}">GO TO ${NAMES[p.city]} ›</b>` };
      if (p.head) return { id: p.id, cls: 'city', nod: true, html: `<b data-city="${p.city}" title="Drive in ${TITLE[p.city]}">${NAMES[p.city]} · ${p.n} ⇄</b>` };
      if (p.oc) return { id: p.id, cls: 'gar oc', nod: true, html: row('', '', `${escapeHtml(p.name)}${carTag(p.car)}${p.drv || p.at === 'stage' ? '' : ` <small class="at">${p.at === 'watch' ? '(watching)' : '(garage)'}</small>`}`, '') };
      const r = recs && mp.recordOf(p.name), hot = recs && !r && mp.hotOf?.(p.id), g = !onMap.has(p.id), arm = armed === p.id && !g, cls = `${g ? 'gar' : ''}${p.id === sp ? ' on' : ''}${liked(p) ? ' lk' : ''}${arm ? ' arm' : ''}`.trim();
      const at = p.w === 'watch' ? '(watching)' : '(garage)';
      return { id: p.id, cls, html: row(`${mark(vm, p.id)}${g ? '' : kuBtn(p) + (touch ? '' : dchBtn(p))}`, `<i style="--c:${p.colour}"></i>`, `${escapeHtml(p.name)}${arm ? ' <small class="go">TAP AGAIN TO WATCH</small>' : carTag(p.car)}${g ? ` <small class="at">${at}</small>` : ''}${p.wn && !g && !arm ? ` <small class="wn">WATCHED · ${p.wn}</small>` : ''}`, r && !g ? ` ${recTag(r, mp.recordTime(p.name))}` : hot && !g ? ` ${hotTag(hot)}` : '') };
    };
    // (desktop: those on a Majoraadi run under its pill, A to Z down, out of the list here)
    const st = onRun?.size ? drive.filter(run) : [];
    place(st.map(rowOf), elSt, stRows);
    elSt.classList.toggle('hidden', !st.length);
    // the list, in order from your line outward: the drivers, then those in the garage or watching at the far end,
    // the end that is cut off (Martin, 27 Nov). Phones: down from your line, each A to Z. Desktop: up from your line
    // (src/style.css lays the rows from the bottom up), each Z to A, so it reads A to Z down there too, greyed on top.
    // Those we gave a thumbs up go first, next to your line, the thin line after them when anybody else follows.
    const left = st.length ? drive.filter((p) => !run(p)) : drive;
    const lk = left.filter(liked), rest = lk.length ? left.filter((p) => !liked(p)) : left;
    const sep = lk.length && rest.length + grey.length && !sel && !(CITY_BAR && touch) ? [SEP] : [];
    // (desktop: then the other city, its line and its names A to Z, those in the garage or watching first, under its line
    // (Martin 30 Nov: "sort garage people higher up"), then the drivers; ids of their own, as a name may be in
    // both. Not on phones: their list has room for two or three names, and the city button up top has the count; the
    // big map lists them there)
    const ocRows = touch ? [] : oc.flatMap((o) => [{ id: ` city${o.city}`, head: true, city: o.city, n: o.n }, ...ocSort(o.list.map((p, i) => ({ ...p, oc: true, id: ` oc${o.city}${i}` })))]);
    // (a computer's city picked on the online line: its names alone, and the way to go next to the line)
    const so = sel && oc.find((o) => o.city === sel);
    const sorted = so ? [{ id: ' go', head: true, go: true, city: sel }, ...ocSort(so.list.map((p, i) => ({ ...p, oc: true, id: ` oc${sel}${i}` }))).reverse()] : touch ? [...(CITY_BAR && mp.shown && !sp && nm ? [{ id: ' self', self: true }] : []), ...lk, ...sep, ...rest, ...grey, ...ocRows] : [...lk].reverse().concat(sep, [...rest].reverse(), [...grey].reverse(), [...ocRows].reverse());
    // the list of drivers, shown once somebody else is driving
    if (!sorted.length || !listMax) { elWho.classList.add('hidden'); clearRows(); scrolled = 0; if (!touch) edges(); return; }
    // (desktop: every name, scrolled with the wheel; phones: as many as fit, then "+N MORE")
    // (the line is no name: not counted in "+N MORE", and left out when nothing shows under it)
    const cap = touch ? phoneCap(sorted) : LIST_ALL;
    // (where a phone has three rows at most the last is a name too: the online line says how many there are)
    const head = sorted.slice(0, sorted.length > cap && !(CITY_BAR && touch && !open && cap < 4) ? cap - 1 : cap);
    if (head.length && head[head.length - 1] === SEP) head.pop();
    // (the other city's line is no name either)
    const nameRow = (p) => p !== SEP && !p.head;
    const more = head.length < sorted.length ? sorted.filter(nameRow).length - head.filter(nameRow).length : 0;
    const names = sorted.length - sep.length, sp2 = head.includes(SEP) ? SEP_PX + 1 : 0;
    if (!touch && (names !== nNames || sp2 !== sepPx)) { nNames = names; sepPx = sp2; fitAt = 0; }
    const want = head.map(rowOf);
    if (more && head.length < cap) want.push({ id: '', cls: 'more', html: `+${more} MORE` });
    place(want);
    elWho.classList.remove('hidden');
    if (!touch) edges();
  }
  // The rows, each kept from one change to the next (Martin 2026-11-24, 55 online: the whole list was made anew,
  // sixty rows with a thumb picture each, whenever anybody came, went, changed car or voted, and the picture
  // hitched). Only a row whose words changed is rewritten, and rows are moved only when the order changed.
  const rowsById = new Map();          // id ('' the "+N MORE" line) -> { li, cls, html }
  const stRows = new Map();            // (the same for the rows under the MAJORAADI pill)
  let rowCount = 0;
  function place(want, ul = elWho, rows = rowsById) {
    const keep = new Set();
    let at = ul.firstChild;
    for (const w of want) {
      keep.add(w.id);
      let r = rows.get(w.id);
      if (!r) {
        const li = document.createElement('li');
        if (w.id && !w.nod) li.dataset.id = w.id;
        r = { li, cls: null, html: null };
        rows.set(w.id, r);
      }
      if (r.cls !== w.cls) { r.cls = w.cls; r.li.className = w.cls; }
      if (r.html !== w.html) { r.html = w.html; r.li.innerHTML = w.html; }
      if (r.li !== at) ul.insertBefore(r.li, at);
      else at = at.nextSibling;
    }
    for (const [id, r] of rows) if (!keep.has(id)) { r.li.remove(); rows.delete(id); }
    if (ul === elWho) rowCount = want.length - (rows.has(SEP.id) ? 1 : 0);
  }
  function clearRows() { if (rowsById.size) { for (const r of rowsById.values()) r.li.remove(); rowsById.clear(); } rowCount = 0; }

  function note(text, kind) {
    if (touch) return;
    const li = document.createElement('li');
    li.className = kind;
    li.textContent = text;
    feed.appendChild(li);
    while (feed.children.length > 4) feed.firstChild.remove();
    setTimeout(() => { li.classList.add('out'); setTimeout(() => li.remove(), 600); }, NOTE_MS);
  }

  const api = {
    // multiplayer events
    event(kind, name, old) {
      // the same name as ours: the game open in another tab or on another device (not us leaving)
      const twin = name === mp.name ? ' (other tab)' : '';
      if (kind === 'join') note(`${name}${twin} joined`, 'join');
      else if (kind === 'leave') note(`${name}${twin} left`, 'leave');
      else if (kind === 'rename') note(`${old} is now ${name}`, 'rename');
      else if (kind === 'kudos') { note(`${name} gave you a thumbs up`, 'kudos'); return; }
      // the player list changes right after this event: looked at in the next frame, once for all the events
      // that came in the meantime (with many online several come in one frame)
      dirty = true;
    },
    // (Martin 2026-11-25, 90 online: the list was looked over every frame, everybody's name, car and place put
    // together to see whether anything had changed. Now at once after an event, else five times a second.)
    update() {
      const t = performance.now();
      if (dirty) {
        dirty = false; last = '';
        if (myCar && !list.classList.contains('hidden')) api.showRoster();
      } else if (t < lookAt) return;
      lookAt = t + 200;
      refresh();
    },
    // big map opened: list everyone driving, then those connected but not on the map (menu,
    // background tab), greyed out and counted (Martin 29 Nov), but not those away in a background tab; each from A to Z
    showRoster(car = myCar) {
      myCar = car;
      // always listed, alone too (Martin, 2026-11-23: alone on the map the list was hidden, so it looked
      // as if he had dropped out); with the connection down it says so instead of a count
      const others = mp.shown ? mp.present() : [];
      const vm = mp.shown ? votes?.() : null;
      const onMap = (p) => p.x !== undefined && !idle(p);
      const driving = others.filter(onMap), away = others.filter((p) => !onMap(p));
      shown = [{ id: mp.id, name: `${mp.name || 'YOU'} (you)`, me: true, car: mp.car, x: car?.x, z: car?.z }, ...driving.sort(byName), ...away.sort(byName)];
      const sel = (p) => picked === (p.me ? 'me' : p.id) && canWatch(p);
      const tail = (p) => (sel(p) ? ` <small class="go">${touch ? 'TAP' : 'CLICK'} AGAIN TO ${p.me ? 'DRIVE' : 'WATCH'}</small>` : '');
      const row = (p, i) => `<li data-i="${i}" class="${p.me ? 'me' : p.x === undefined || idle(p) ? 'idle' : ''}${sel(p) ? ' sel' : ''}"${sel(p) ? ` title="${p.me ? 'Click again to drive your car' : 'Click again to watch'}"` : ''}>${mark(vm, p.id)}${p.me ? '<b>▲</b>' : `${onMap(p) ? kuBtn(p) + (touch ? '' : dchBtn(p)) : ''}<b style="color:${p.colour}">●</b>`} ${escapeHtml(p.name)}${carTag(p.car)}${p.wn && !p.me && onMap(p) ? ` <small class="wn">WATCHED · ${p.wn}</small>` : ''}${p.w === 'garage' && !p.me ? ' <small>GARAGE</small>' : p.w === 'watch' && !p.me ? ' <small>WATCHING</small>' : p.x === undefined && !p.me ? ' <small>AWAY</small>' : ''}${p.me && mp.stealth ? ' <small>HIDDEN</small>' : ''}${tail(p)}</li>`;
      const head = mp.shown ? `${others.length + 1} ONLINE` : mp.full ? `SERVER FULL · ${mp.queuePos ? `QUEUE ${mp.queuePos} · ` : ''}DRIVING OFFLINE` : 'OFFLINE · RECONNECTING';
      // (the other city: its name and count, a button there, and its names, greyed: they are on another map)
      const oc = otherCity();
      const ocHtml = oc.map((oc) => `<h4 class="oc">${NAMES[oc.city]} · ${oc.n} ONLINE <button data-city="${oc.city}" title="Drive in ${TITLE[oc.city]}">GO ⇄</button></h4><ul>${ocSort(oc.list).map((p) => `<li class="idle oc">${escapeHtml(p.name)}${carTag(p.car)}${p.drv || p.at === 'stage' ? '' : p.at === 'watch' ? ' <small>WATCHING</small>' : ' <small>GARAGE</small>'}</li>`).join('')}${oc.n > oc.list.length ? `<li class="idle oc">+${oc.n - oc.list.length} MORE</li>` : ''}</ul>`).join('');
      // (who drag races at Ülenurme now, under the players: src/race/draglive.js)
      const dl = mp.shown ? dragRoster?.() || '' : '';
      list.innerHTML = `<h4 class="hd${mp.shown ? '' : ' off'}" title="Fold or open the list">${head}<i></i></h4><ul>${shown.map(row).join('')}</ul>${dl ? `<div class="dlr">${dl}</div>` : ''}${ocHtml}`;
      list.classList.remove('hidden');
      rosterKey = `${mp.shown}|${others.length}|${vm?.key || ''}|${ocV(oc)}|${dragVer()}`;
    },
    hideRoster() { list.classList.add('hidden'); picked = null; },
  };
  return api;
}
