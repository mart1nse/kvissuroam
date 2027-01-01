// The garage of three countries (Martin 26 Dec 2026: "yep i think we have a winner. put it behind fin=1 waiting for the live
// switch"; GARAGE_MAP in src/city.js is that switch, &garage=0 the garage of before). TRACKS, FREE ROAM and MAP side by side,
// one city's tracks in a row with the picked one larger, at the right the cities as pictures under their countries, the cars in two rows
// at the foot with DRIVE over SUPPORT beside them (row.css; he, 27 Dec 2026: "you can switch this live already").
// It is only what is seen and pressed: the picks go to the garage that was there (the track picker of src/race/trackpick.js,
// setCar and startDriving in src/main.js), whose own cards are hidden under it (body.gm). Loaded on such a page alone.
import './garagemap.css';
import './row.css';
import { CITY, COUNTRY, HOOK, LANDS, PL, ROUTE, S, T, TOWNS, arrow, esc, flag, ico, inCity, keepTracks, kind, km, live, mainOf, markKind, markName, markOf, onText, raceIn, raceText, outline, pic, placeName, psPic, spotsOf, src, time, trackOf } from './data.js';
import { lowNote } from './lownote.js';
import { $, $$, doze, handRow, swipe } from './kit.js';
import { CAR, POP, KINDS, carFigs, carPage, carPic, carRow, drove, setCars } from './cars.js';
import { lapLight } from './light.js';
import { livingMap } from './livingmap.js';
import { fetchTown, townMap } from './townmap.js';

const LAST = { ee: 'toome', fi: 'thunder', lv: 'bikernieki' }, SPOT = {};      // the track last picked in each country, the place in each city
const fig = (k, v) => `<span class="fig"><small>${k}</small><b>${v}</b></span>`;
const best = (t) => { const r = HOOK.rec(t); return r ? time(t, r.ms) : ''; };
// a new track has no times yet: say so once
const figs = (t) => { const r = HOOK.rec(t), m = HOOK.mine(t); return t.drift ? `<span class="fig nw"><small>DRIFT POINTS</small><b>${t.city === 'riga' ? 'Six' : 'Nine'} zones, one combo</b></span>` : r ? fig('RECORD', time(t, r.ms)) + (m ? fig('YOU', time(t, m.ms)) : '') : '<span class="fig nw"><small>NO TIMES YET</small><b>First lap is yours</b></span>'; };
const who = (t) => { const r = !t.drift && HOOK.rec(t); return r?.name ? `<small class="who">${esc(r.name)}${r.car ? ` · ${esc(r.car)}` : ''}</small>` : ''; };
const LASTT = {};         // the track last picked in each city
const cityPic = (c, on) => `<button class="pp ${on ? 'on' : ''}" data-town="${c}" style="--c:${CITY[c].c}" aria-pressed="${on}">${pic(`pc-${c}`)}<span class="ps"></span><span class="pt"><b>${CITY[c].name}</b><span class="po">${live(c)}<span class="rcr" data-racing="${c}"></span></span></span></button>`;
const cityPanel = (cc, city) => `${LANDS.length > 1 ? `<div class="pf">${LANDS.map((l) => `<button data-l="${l}" class="${l === cc ? 'on' : ''}" style="--c:${COUNTRY[l].c}" aria-pressed="${l === cc}">${flag(l)}<b>${COUNTRY[l].name}</b></button>`).join('')}</div>` : ''}<div class="pg4 n${TOWNS[cc].length}">${TOWNS[cc].map((c) => cityPic(c, c === city)).join('')}</div>`;
// (m-: the same picture at 800 by 450, where the page is short of memory; unpacked 1.4 MB each for 3.5)
const rcard = (id) => { const t = T[id], b = t.drift ? '' : best(t); return `<button class="rc" data-track="${id}" style="--c:${t.c}" aria-label="${t.name}">${pic(HOOK.tight ? `m-${id}` : id)}<span class="rcs"></span>${outline(id)}<span class="rcx">${t.drift ? '' : `<span class="ty rcr" data-race="${id}"></span>`}${kind(id)}<b class="disp">${placeName(t)}</b><small>${km(t)}<i class="ro"> · ${t.about}</i>${b ? `<i class="rn"> · ${b}</i>` : ''}</small><span class="rcf">${figs(t)}</span>${who(t)}</span></button>`; };
// (the city's landmark, last among its tracks: a place of free roam in one press)
const mcard = (c) => { const p = PL[markOf(c)]; return `<button class="rc mk" data-mark="${p.id}" style="--c:${p.c}" aria-label="${esc(p.name)}, free roam">${pic(`pl-${p.id}`)}<span class="rcs"></span><span class="rcx">${markKind}<b class="disp">${markName(c)}</b><small class="ro">${esc(p.sub)}</small></span></button>`; };
const MODES = [['tracks', 'TRACKS', 'Race a lap'], ['free', 'FREE ROAM', 'Just drive around'], ['map', 'MAP', `All ${ROUTE.length} cities`]];
const modes = `<div class="md">${MODES.map(([k, name, sub], i) => `<button class="mb mb-${k}" data-mode="${k}" style="--i:${i}"><span class="mbp"></span><span class="mbs"></span>${k === 'tracks' ? '<span class="mbt"></span>' : ''}<b>${name}</b><small>${sub}</small></button>`).join('')}</div>`;

// menu: #menu. cars, groups, car: the game's cars. has(city, gid): is there such a track here. rec, mine, on: see HOOK. small: a phone,
// tight: one short of memory, calm: one whose browser may hold little of a page's pictures (see the end of row.css).
// onCar(id); onTrack(city, gid, drift); onPlace(place, its city's track; null: free roam left again); fresh(): is something newly picked, or does DRIVE go on where the car stands
export function createGarageMap({ menu, cars, groups, car, city, track, small: phone, tight, calm, has, rec, mine, on, race, ask, onCar, onTrack, onPlace, fresh, low }) {
  Object.assign(HOOK, { rec, mine, on, race, small: phone, tight, calm });
  keepTracks((t) => has(t.city, t.gid)); setCars(cars, groups);
  S.car = car; S.track = trackOf(city, track); S.spot = mainOf(city);
  const ORDER = LANDS.flatMap((cc) => TOWNS[cc].flatMap((c) => [...inCity(c), markOf(c)]));
  const v = document.createElement('div'); v.id = 'gmap'; v.classList.toggle('calm', !!calm);
  v.innerHTML = `<div class="r2 v-cards rw"><div class="r2bg"></div><div class="r2map lm"></div><div class="r2map tw"></div><header class="r2h"><div class="logo"><span>LINNA</span><span>RING</span></div>${modes}<div class="gx"></div></header>
    <main class="r2m"><section class="r2p"></section></main><button class="pill r2out" data-out>${arrow('l')}<span></span></button>
    <p class="r2hint">Drag to move, scroll or pinch to zoom</p><div class="r2z"><button data-z=".6" aria-label="Zoom in">${ico('M10 4V16M4 10H16')}</button><button data-z="1.7" aria-label="Zoom out">${ico('M4 10H16')}</button></div>
    <footer class="r2f"><div class="r2cars"></div><div class="rgo"></div></footer><aside class="rws"><nav class="r2ct"></nav></aside></div><div class="gmcars" hidden></div>`;
  menu.prepend(v); document.body.classList.add('gm'); const light = calm ? lapLight(v.firstChild) : null;
  // (the garage's own things keep working in their new places: the name and plate, TYRES, LAP TIMES, CONTROLS, Ko-fi, DRIVE)
  const drive = $('#drive'), side = $('.gx', v); side.append(...['#menuleft', '#menuside'].map((s) => $(s)).filter(Boolean)); $('.rgo', v).append(...[drive, $('#kofi')].filter(Boolean)); lowNote($('.rgo', v), low);
  const pageEl = $('.r2p', v), bg = $('.r2bg', v), carsEl = $('.r2cars', v), allEl = $('.gmcars', v); let row = null, map = null, town = null, all = null, shown = '', off = 0, began = T[S.track].city, offT = 0, wait = '';
  const isTown = () => S.mode === 'free', isMap = () => S.mode !== 'tracks', mapNow = () => (isTown() ? town : map), cc = () => T[S.track].cc, em = () => parseFloat(getComputedStyle(v.firstChild).fontSize);
  // (how much of the screen lies over the maps: asked in every frame of theirs, so measured when the garage's size changes alone)
  const R = { left: 0, right: 0, top: 0, foot: 0 }, measure = () => { const e = em(); R.left = isTown() ? $('.kp', v).offsetWidth + e * 2 : e * 3; R.right = $('.rws', v).offsetWidth + e * 2; R.top = $('.r2h', v).offsetHeight; R.foot = $('.r2f', v).offsetHeight * .45; };
  const sizes = new ResizeObserver(measure); for (const s of ['.rws', '.r2h', '.r2f']) sizes.observe($(s, v));
  const took = () => { S.took = true; $('.r2hint', v).classList.add('no'); };
  const outName = () => {
    const b = $('.r2out', v), s = $('span', b), a = map ? map.at : 'all', far = a === 'all'; $('.r2hint', v).classList.toggle('no', S.took);
    if (isTown()) { b.classList.toggle('no', !town?.loose); s.textContent = 'Whole city'; return; }
    b.classList.toggle('no', !isMap() || (far && !map?.loose)); if (!far || map?.loose) s.textContent = far ? 'Whole map' : COUNTRY[a] ? 'All countries' : COUNTRY[CITY[a].cc].name;
  };
  const room = { mini: () => false, left: () => R.left, right: () => R.right, top: () => R.top, foot: () => R.foot, moved: outName, took };
  const pick = (id, told = true) => { if (!T[id]) return; S.track = id; S.free = false; if (told) onTrack(T[id].city, T[id].gid, !!T[id].drift); show(); };
  const spot = (id) => { const p = PL[id]; if (!p) return; S.free = true; S.spot = SPOT[p.city] = id; if (T[S.track].city !== p.city) S.track = T[LAST[p.cc]].city === p.city ? LAST[p.cc] : inCity(p.city)[0]; onPlace(p, T[S.track].gid); show(); };
  // (among the tracks its city's own track is picked first, so there is one to come back to)
  const mark = (id) => { const c = PL[id].city; if (T[S.track].city !== c) pick(LASTT[c] || inCity(c)[0]); spot(id); };
  const noTown = () => { clearTimeout(offT); town?.off(); town = null; wait = ''; $('.tw', v).innerHTML = ''; }, noMap = () => { clearTimeout(off); map?.off(); map = null; $('.lm', v).innerHTML = ''; };
  const mode = (m) => {
    const was = S.mode; S.mode = m; if (carsEl.dataset.k) measure(); if (m === 'free' && was !== 'free') began = T[S.track].city; v.firstChild.classList.toggle('m', isMap()); v.firstChild.classList.toggle('fr', m === 'free'); $$('[data-mode]', v).forEach((b) => { b.classList.toggle('on', b.dataset.mode === m); b.setAttribute('aria-pressed', b.dataset.mode === m); });
    clearTimeout(offT); if (m !== 'free' && town) offT = setTimeout(noTown, 450);
    clearTimeout(off); if (m === 'map') { const had = !!map; map ||= livingMap($('.lm', v), { ...room, at: cc(), right: () => R.right * 1.25, town: (c) => { if (T[S.track].city !== c) pick(inCity(c)[0]); map.go(c); } }); if (had) map.go(cc()); } else if (map) off = setTimeout(noMap, 450);
    if (m === 'free') { const c = T[S.track].city; spot(S.free && PL[S.spot].city === c ? S.spot : SPOT[c] || mainOf(c)); } else if (S.free && was === 'free') { S.free = false; if (T[S.track].city === began) onPlace(null); else pick(S.track); show(); } else show();
    outName();
  };
  // the city's map comes with its own file, the first time it is looked at
  const townAt = (p) => { if (town && town.at === p.city) { town.go(p.id); return; } wait = p.id; fetchTown(p.city).then(() => { if (wait !== p.id || !isTown()) return; town ||= townMap($('.tw', v), room); town.go(p.id); }).catch(() => { /* no net: the place's own picture is there */ }); };
  // the car picked, large, and the others in two rows that go sideways under the finger. The rows' order stands while the garage is up
  let sort = '', order = null;
  const picked = (c) => `<b${c.short.length > 13 ? ' class="lg"' : ''}>${esc(c.short)}</b><img src="${carPic(S.car, 1)}" alt="" draggable="false"><span class="kf">${carFigs(S.car).map(([k, n, u, w]) => `<span><small>${k}</small><b>${n}<i>${u}</i></b><u><i style="width:${w}%"></i></u></span>`).join('')}</span>`;
  const drawCars = () => {
    const kinds = KINDS(), ids = (order ||= carRow()).filter((id) => !sort || kinds.find((g) => g.name === sort).ids.includes(id)), key = sort + ids.join(), fresh = carsEl.dataset.k !== key;
    if (fresh) {
      carsEl.dataset.k = key; row?.off();
      carsEl.innerHTML = `<button class="k kp" data-cars></button><div class="rl"><div class="rg">${[['', `ALL ${POP.length}`], ...kinds.map((g) => [g.name, g.name])].map(([g, n]) => `<button data-sort="${esc(g)}" class="${g === sort ? 'on' : ''}">${esc(n)}</button>`).join('')}</div><div class="ks" role="group" aria-label="Cars">${ids.map((id) => `<button class="rk" data-six="${id}" aria-label="${esc(CAR[id].name)}"><img src="${carPic(id)}" alt="" draggable="false"><span><b>${esc(CAR[id].short)}</b><small>${CAR[id].kw} kW · ${CAR[id].z} s</small><em>${carFigs(id).map(([, n, u, w]) => `<span>${n}<i>${u}</i><u><i style="width:${w}%"></i></u></span>`).join('')}</em></span></button>`).join('')}</div></div>`;
      row = handRow($('.ks', carsEl));
    } else if (carsEl.dataset.now === S.car) return;
    carsEl.dataset.now = S.car; const kp = $('.kp', carsEl); kp.innerHTML = picked(CAR[S.car]); kp.setAttribute('aria-label', `${CAR[S.car].name}: all cars`);
    $$('.rk', carsEl).forEach((e) => { const o = e.dataset.six === S.car; e.classList.toggle('on', o); if (o) row.see(e, fresh); });
  };
  // what each of the three buttons looks onto: two pictures lie there and take turns
  const modeView = (k, name) => { const p = $(`.mb-${k} .mbp`, v); if (p.dataset.s === name) return; p.dataset.s = name; if (!p.children.length) p.innerHTML = '<img alt="" draggable="false"><img alt="" draggable="false">'; const [a, b] = p.children, next = a.classList.contains('in') ? b : a; next.src = src(name); next.classList.add('in'); (next === a ? b : a).classList.remove('in'); if (k === 'tracks') $('.mbt', v).innerHTML = outline(name.slice(2)); };
  const setHtml = (e, html) => { if (e._h !== html) { e._h = html; e.innerHTML = html; } };
  function show() {
    const t = T[S.track], p = PL[S.spot], root = v.firstChild, name = S.free ? `ps-${S.spot}` : `t-${t.id}`; LAST[t.cc] = LASTT[t.city] = S.track; root.classList.toggle('isfree', S.free); v.style.setProperty('--c', COUNTRY[t.cc].c); v.style.setProperty('--t', t.c); root.dataset.cc = t.cc;
    if (bg.dataset.t !== name) {
      bg.dataset.t = name; const im = document.createElement('img'); im.className = 'pic'; im.alt = '';
      if (calm) { im.classList.add('in'); im.onload = im.onerror = () => { while (im.isConnected && im.previousSibling) im.previousSibling.remove(); }; } else requestAnimationFrame(() => requestAnimationFrame(() => im.classList.add('in')));
      im.src = src(name); bg.append(im); while (bg.children.length > 3) bg.firstChild.remove();
    }
    const now = t.city, turn = shown && shown !== now; setHtml(pageEl, `<div class="rr">${inCity(now).map(rcard).join('')}${mcard(now)}</div>`); if (turn) { pageEl.classList.remove('turn'); requestAnimationFrame(() => pageEl.classList.add('turn')); } shown = now;
    $$('[data-track]', pageEl).forEach((e) => { const o = !S.free && e.dataset.track === t.id; e.classList.toggle('on', o); e.setAttribute('aria-pressed', o); });
    const mk = $('[data-mark]', pageEl), mo = S.free && S.spot === mk.dataset.mark; mk.classList.toggle('on', mo); mk.setAttribute('aria-pressed', mo);
    setHtml($('.r2ct', v), cityPanel(t.cc, t.city));
    if (isTown()) townAt(p);
    modeView('tracks', `t-${t.id}`); modeView('free', `ps-${SPOT[t.city] || mainOf(t.city)}`); modeView('map', 'md-map');
    drawCars(); map?.mark(); count(); word(); lit();
  }
  // (the light round the picked track, while its card is what is seen)
  const lit = () => light?.(rests || all || isMap() ? null : $('.rc.on .trk', pageEl));
  const word = () => { if (!drive.classList.contains('going')) { const b = $('b', drive), w = fresh() ? 'DRIVE' : 'CONTINUE', d = $('#drivecar', drive), one = (x) => x.replace(/ /g, '\u00a0'), to = `${one(CAR[S.car].short)}${fresh() ? ` · ${one(S.free ? PL[S.spot].name : T[S.track].name)}` : ''}`; if (b.textContent !== w) b.textContent = w; if (d && d.textContent !== to) d.textContent = to; } };
  const toLand = (l) => { if (cc() !== l) { const c = T[LAST[l]].city; if (S.mode === 'free') spot(SPOT[c] || mainOf(c)); else pick(LAST[l]); } if (S.mode === 'map') map.go(l); };
  // a city pressed, on whichever of the three pages
  const toTown = (c) => { if (S.mode === 'free') { spot(SPOT[c] || mainOf(c)); return; } if (T[S.track].city !== c) pick(LASTT[c] || inCity(c)[0]); if (S.mode === 'map') map.go(c); };
  const takeCar = (id) => { if (id === S.car) return; S.car = id; onCar(id); drawCars(); word(); };
  const openCars = () => { allEl.hidden = false; all = carPage(allEl, { pick: takeCar, done() { all.off(); all = null; allEl.hidden = true; drawCars(); lit(); } }); lit(); };
  v.addEventListener('click', (e) => {
    const q = (s) => e.target.closest(s), d = (n) => q(`[data-${n}]`)?.dataset[n]; if (all) return;
    const x = d('track'); if (x) { pick(x); return; }
    if (d('mark')) mark(d('mark')); else
    if (d('spot')) spot(d('spot')); else if (q('.r2ct [data-town]')) toTown(d('town')); else if (q('[data-sort]')) { sort = d('sort'); drawCars(); } else if (d('six')) takeCar(d('six')); else if (q('[data-cars]')) openCars(); else if (d('mode')) mode(d('mode'));
    else if (q('[data-out]')) { if (isTown()) town?.home(); else map?.out(); } else if (d('z')) mapNow()?.zoom(+d('z')); else if (d('city')) pick(inCity(d('city'))[0]); else if (d('l')) toLand(d('l')); else return;
    e.target.closest('button')?.blur();                // (Enter and Space are DRIVE's again)
  });
  const step = (n) => { if (isTown()) { const l = spotsOf(T[S.track].city); spot(l[(l.indexOf(S.spot) + n + l.length) % l.length]); return; } const l = isMap() ? ORDER.filter((id) => T[id]) : ORDER, id = l[(Math.max(0, l.indexOf(S.free && !isMap() ? S.spot : S.track)) + n + l.length) % l.length]; if (T[id]) pick(id); else mark(id); };
  swipe(pageEl, (d) => { const l = LANDS.flatMap((c) => TOWNS[c]), c = l[l.indexOf(T[S.track].city) + (d === 'r' ? 1 : d === 'l' ? -1 : 0)]; if (c) toTown(c); });
  // (who is where, every few seconds while the garage is up)
  const say = (key, word) => { for (const e of $$(`[data-${key}]`, v)) { const w = word(e.dataset[key]); if (e.textContent !== w) e.textContent = w; } };
  const count = () => { say('on', onText); say('race', (id) => raceText(T[id])); say('racing', raceIn); };
  let beat = 0, rests = false; const wake = (yes) => { doze(!yes); clearInterval(beat); beat = 0; if (yes) { ask(); count(); beat = setInterval(() => { ask(); count(); }, 3000); } };
  mode(S.mode); count(); wake(true);
  return {
    // (something of the garage changed by itself: a record came in, the car was changed elsewhere)
    sync(id) { if (id && CAR[id]) S.car = id; if (rests) return; show(); count(); },
    // the garage opens after a drive: on the track the car is at, nothing newly picked
    open(c, gid) { rests = false; lowNote($('.rgo', v), low); for (const e of $$('img[data-src]', v)) { if (!e.hasAttribute('src')) e.src = e.dataset.src; delete e.dataset.src; } S.free = false; if (gid !== '') S.track = trackOf(c, gid || T[S.track].gid); else if (T[S.track].city !== c) S.track = trackOf(c, 'toome'); if (S.mode !== 'tracks') mode('tracks'); wake(true); show(); },
    sleep() { drove(S.car); order = null; wake(false); light?.(null); },
    // (the garage is off the screen for a drive. Its maps go: driven off from FREE ROAM or MAP their canvases, as big as the screen, stood there for all of
    // it. And on a phone short of memory its pictures leave the page until it opens again: a browser keeps every picture a page has shown unpacked for as
    // long as its element has it, hidden or not, 25 MB of an iPhone 13's page all through the drive, 28 Dec 2026)
    rest() {
      rests = true; noTown(); noMap(); lit(); if (!tight) return;
      while (bg.children.length > 1) bg.firstChild.remove(); for (const e of $$('img[src]', v)) { e.dataset.src = e.getAttribute('src'); e.removeAttribute('src'); }
    },
    word, get rolls() { return !!row?.busy; }, get place() { return S.free ? PL[S.spot] : null; }, get trackName() { return T[S.track].name; }, get cityName() { return CITY[T[S.track].city].name; },
    key(e) {
      const k = e.key; if (all) return all.key(k);
      const m = mapNow(); if (isMap() && m) { const w = { w: [0, 1], s: [0, -1], a: [1, 0], d: [-1, 0] }[k.toLowerCase()]; if (w) { m.push(...w); return true; } if (k === '+' || k === '=') { m.zoom(.6); return true; } if (k === '-' || k === '_') { m.zoom(1.7); return true; } }
      if (k === 'ArrowRight') step(1); else if (k === 'ArrowLeft') step(-1);
      else if (k === 'ArrowDown' || k === 'ArrowUp') { const i = LANDS.indexOf(cc()) + (k === 'ArrowDown' ? 1 : -1); if (LANDS[i]) toLand(LANDS[i]); }
      else if (k >= '1' && k <= '6') takeCar(order[k - 1]); else if (k === 'm' || k === 'M') mode(S.mode === 'map' ? 'tracks' : 'map'); else if (k === 'f' || k === 'F') mode(S.mode === 'free' ? 'tracks' : 'free');
      else return false; return true;
    },
    // Esc: a step back inside the garage first (false: there is none, and Esc goes back to the car)
    back() { if (all) return all.key('Escape'); if (S.mode === 'free' && town?.loose) town.home(); else if (S.mode === 'map' && map && (map.at !== 'all' || map.loose)) map.out(); else if (S.mode !== 'tracks') mode('tracks'); else return false; return true; },
    // the maps as pictures, for the copy of the garage the next page puts up while it loads (offTo in main.js)
    freeze() { light?.(null); for (const c of $$('canvas', v)) { if (!c.width) continue; try { const i = new Image(); i.className = c.className; i.src = c.toDataURL('image/webp', .7); c.replaceWith(i); } catch { /* left out of the copy */ } } },
  };
}
