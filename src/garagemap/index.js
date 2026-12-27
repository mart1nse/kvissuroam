// The garage of three countries (Martin 26 Dec 2026: "yep i think we have a winner. put it behind fin=1 waiting for the live
// switch"; GARAGE_MAP in src/city.js is that switch, &garage=0 the garage of before). TRACKS, FREE ROAM and MAP side by side,
// the picked one large, a country's tracks as a page of cards with the countries as tabs on its edge, every car in a row at the foot.
// It is only what is seen and pressed: the picks go to the garage that was there (the track picker of src/race/trackpick.js,
// setCar and startDriving in src/main.js), whose own cards are hidden under it (body.gm). Loaded on such a page alone.
import './garagemap.css';
import { ALL, CITY, COMPASS, COUNTRY, HOOK, KIND_OF, LANDS, PL, ROUTE, ROWS, S, T, TOWNS, arrow, esc, flag, ico, inCity, inLand, keepTracks, kind, km, live, mainOf, onText, outline, pic, placeName, psPic, spotsOf, src, time, trackOf } from './data.js';
import { $, $$, doze, handRow, swipe } from './kit.js';
import { CAR, POP, KINDS, carFigs, carPage, carPic, carRow, drove, setCars } from './cars.js';
import { livingMap } from './livingmap.js';
import { fetchTown, townMap } from './townmap.js';

const LAST = { ee: 'toome', fi: 'thunder', lv: 'bikernieki' }, SPOT = {};      // the track last picked in each country, the place in each city
const MAPS = { tracks: 'TRACKS', free: 'FREE ROAM', map: 'MAP' };
const fig = (k, v) => `<span class="fig"><small>${k}</small><b>${v}</b></span>`;
const best = (t) => { const r = HOOK.rec(t); return r ? time(t, r.ms) : ''; };
// a new track has no times yet: say so once
const figs = (t) => { const r = HOOK.rec(t), m = HOOK.mine(t); return t.drift ? '<span class="fig nw"><small>DRIFT POINTS</small><b>Nine zones, one combo</b></span>' : r ? fig('RECORD', time(t, r.ms)) + (m ? fig('YOU', time(t, m.ms)) : '') : '<span class="fig nw"><small>NO TIMES YET</small><b>First lap is yours</b></span>'; };
const small = (id) => pic(`${HOOK.small ? 't' : 'm'}-${id}`);
// (a track alone in its row has a card as wide as the page: the large picture, which the big card shows too)
const tcard = (id, wide) => { const t = T[id], b = t.drift ? '' : best(t); return `<button class="tc" data-track="${id}" style="--c:${t.c}" aria-label="${t.name}">${wide ? pic(id) : small(id)}<span class="tcs"></span>${outline(id)}<span class="tcx">${kind(id)}<b class="disp">${placeName(t)}</b><small>${km(t)}${b ? `<i> · ${b}</i>` : ''}</small><span class="tcf">${figs(t)}</span></span></button>`; };
const who = (t) => { const r = !t.drift && HOOK.rec(t); return r?.name ? `<small class="who">${esc(r.name)}${r.car ? ` · ${esc(r.car)}` : ''}</small>` : ''; };
const bigCard = (id) => { const t = T[id]; return `<div class="bc" style="--c:${t.c}">${pic(id)}<span class="tcs"></span><span class="bct">${flag(t.cc)} ${CITY[t.city].name}</span><span class="tco">${live(t.city)}</span>${outline(id)}<span class="tcx">${kind(id)}<b class="disp">${placeName(t)}</b><small>${t.about} · ${km(t)}</small><span class="tcf">${figs(t)}</span>${who(t)}</span></div>`; };
const bigPlace = (p) => `<div class="bc fb" style="--c:${p.c}">${pic(`pl-${p.id}`, `pic pl-${p.id}`)}<span class="tcs"></span><span class="bct">${flag(p.cc)} ${CITY[p.city].name}</span><span class="tco">${live(p.city)}</span><span class="tcx"><span class="ty">${ico(COMPASS)}<span>Free roam</span></span><b class="disp">${p.name}</b><small>${p.sub}</small><small class="nolap">No lap, no clock</small></span></div>`;
const land = (cc) => `<button class="lt" data-l="${cc}" style="--c:${COUNTRY[cc].c}">${flag(cc)}<b>${COUNTRY[cc].name}</b></button>`;
const group = (c, wide) => { const n = inCity(c); return `<div class="g" style="--n:${n.length};--c:${CITY[c].c}"><h4>${CITY[c].name}${live(c)}</h4><div class="gc">${n.map((id) => tcard(id, wide)).join('')}</div></div>`; };
const page = (cc) => { const rows = ROWS[cc].map((r) => r.filter((c) => CITY[c])), alone = (r) => r.length === 1 && inCity(r[0]).length === 1; return `<div class="pg n${inLand(cc).length}">${rows.map((r) => `<div class="gr">${r.map((c) => group(c, alone(r))).join('')}</div>`).join('')}</div>`; };
// The row view, a draft beside this one (&garage=2; Martin 27 Dec 2026: "a combo of the current and the previous layout"): one city's
// tracks in a row with the picked one larger, the cities beside the countries, the old garage's car part with two rows of cars, DRIVE at its right
const ROW = new URLSearchParams(location.search).get('garage') === '2', LASTT = {};
let PK = ROW ? Math.min(5, Math.max(1, +new URLSearchParams(location.search).get('pick') || 1)) : 1, PICK = null;      // which way of picking a country and a city (picks.js)
const rcard = (id) => { const t = T[id], b = t.drift ? '' : best(t); return `<button class="rc" data-track="${id}" style="--c:${t.c}" aria-label="${t.name}">${pic(id)}<span class="rcs"></span>${outline(id)}<span class="rcx">${kind(id)}<b class="disp">${placeName(t)}</b><small>${km(t)}<i class="ro"> · ${t.about}</i>${b ? `<i class="rn"> · ${b}</i>` : ''}</small><span class="rcf">${figs(t)}</span>${who(t)}</span></button>`; };
const MODES = [['tracks', 'TRACKS', 'Race a lap'], ['free', 'FREE ROAM', 'Just drive around'], ['map', 'MAP', `All ${ROUTE.length} cities`]];
const modes = `<div class="md">${MODES.map(([k, name, sub], i) => `<button class="mb mb-${k}" data-mode="${k}" style="--i:${i}"><span class="mbp"></span><span class="mbs"></span>${k === 'tracks' ? '<span class="mbt"></span>' : ''}<b>${name}</b><small>${sub}</small></button>`).join('')}</div>`;

// menu: #menu. cars, groups, car: the game's cars. has(city, gid): is there such a track here. rec, mine, on: see HOOK. small: a phone.
// onCar(id); onTrack(city, gid, drift); onPlace(place, its city's track; null: free roam left again); fresh(): is something newly picked, or does DRIVE go on where the car stands
export function createGarageMap({ menu, cars, groups, car, city, track, small: phone, has, rec, mine, on, ask, onCar, onTrack, onPlace, fresh }) {
  Object.assign(HOOK, { rec, mine, on, small: phone });
  keepTracks((t) => has(t.city, t.gid)); setCars(cars, groups);
  S.car = car; S.track = trackOf(city, track); S.spot = mainOf(city);
  const ORDER = LANDS.flatMap((cc) => TOWNS[cc].flatMap(inCity));
  const v = document.createElement('div'); v.id = 'gmap';
  v.innerHTML = `<div class="r2 v-cards${ROW ? ' rw' : ''}"><div class="r2bg"></div><div class="r2map lm"></div><div class="r2map tw"></div><header class="r2h"><div class="logo"><span>LINNA</span><span>RING</span></div>${modes}<nav class="r2ct"></nav><div class="gx"></div></header>
    <main class="r2m"><aside class="r2big"></aside><section class="r2p"></section></main><nav class="r2lt">${LANDS.map(land).join('')}</nav><button class="pill r2out" data-out>${arrow('l')}<span></span></button>
    <p class="r2hint">Drag to move, scroll or pinch to zoom</p><div class="r2z"><button data-z=".6" aria-label="Zoom in">${ico('M10 4V16M4 10H16')}</button><button data-z="1.7" aria-label="Zoom out">${ico('M4 10H16')}</button></div>
    <footer class="r2f"><div class="r2cars"></div></footer></div><div class="gmcars" hidden></div>`;
  menu.prepend(v); document.body.classList.add('gm');
  // (the garage's own things keep working in their new places: the name and plate, TYRES, LAP TIMES, CONTROLS, Ko-fi, DRIVE)
  const drive = $('#drive'), side = $('.gx', v); side.append(...['#menuleft', '#menuside'].map((s) => $(s)).filter(Boolean)); $('.r2f', v).append(drive);
  if (!phone && $('#driver', v)) $('.logo', v).after($('#driver', v));      // (room beside the logo on a computer)
  const pageEl = $('.r2p', v), bg = $('.r2bg', v), carsEl = $('.r2cars', v), allEl = $('.gmcars', v); let row = null, map = null, town = null, all = null, shown = '', off = 0, began = T[S.track].city, offT = 0, wait = '';
  if (ROW) { import('./row.css'); const side = document.createElement('aside'); side.className = 'rws'; side.append($('.r2ct', v), $('.r2lt', v)); v.firstChild.append(side); v.firstChild.dataset.pk = PK; import('./picks.js').then((m) => { PICK = m; const b = document.createElement('button'); b.className = 'pkb'; b.dataset.pick = ''; $('.gx', v).prepend(b); show(); }); }
  const isTown = () => S.mode === 'free', isMap = () => S.mode !== 'tracks', mapNow = () => (isTown() ? town : map), cc = () => T[S.track].cc, em = () => parseFloat(getComputedStyle(v.firstChild).fontSize);
  // (how much of the screen lies over the maps: asked in every frame of theirs, so measured when the garage's size changes alone)
  const R = { left: 0, right: 0, top: 0, foot: 0, pills: 0 }, measure = () => { const e = em(); const ct = $('.r2ct', v), side = getComputedStyle(ct).flexDirection === 'column'; R.left = $('.r2big', v).offsetWidth + e * 1.6; R.right = $('.r2lt', v).offsetWidth + e * 1.8 + (side && isTown() ? ct.offsetWidth + e * .5 : 0); R.top = $('.r2h', v).offsetHeight; R.pills = side ? 0 : e * 2.8; R.foot = $('.r2f', v).offsetHeight; if (ROW) { R.left = e * 3; R.right = $('.rws', v).offsetWidth + e * 2; R.foot *= .45; } };
  const sizes = new ResizeObserver(measure); for (const s of ['.r2big', '.r2lt', '.r2h', '.r2f', '.r2ct']) sizes.observe($(s, v));
  const took = () => { S.took = true; $('.r2hint', v).classList.add('no'); };
  const outName = () => {
    const b = $('.r2out', v), s = $('span', b), a = map ? map.at : 'all', far = a === 'all'; $('.r2hint', v).classList.toggle('no', S.took);
    if (isTown()) { b.classList.toggle('no', !town?.loose); s.textContent = 'Whole city'; return; }
    b.classList.toggle('no', !isMap() || (far && !map?.loose)); if (!far || map?.loose) s.textContent = far ? 'Whole map' : COUNTRY[a] ? 'All countries' : COUNTRY[CITY[a].cc].name;
  };
  const room = { mini: () => false, left: () => R.left, right: () => R.right, top: () => R.top + (isTown() && TOWNS[cc()].length > 1 ? R.pills : 0), foot: () => R.foot, moved: outName, took };
  const pick = (id, told = true) => { if (!T[id]) return; S.track = id; S.free = false; if (told) onTrack(T[id].city, T[id].gid, !!T[id].drift); show(); };
  const spot = (id) => { const p = PL[id]; if (!p) return; S.free = true; S.spot = SPOT[p.city] = id; if (T[S.track].city !== p.city) S.track = T[LAST[p.cc]].city === p.city ? LAST[p.cc] : inCity(p.city)[0]; onPlace(p, T[S.track].gid); show(); };
  const mode = (m) => {
    const was = S.mode; S.mode = m; if (m === 'free' && was !== 'free') began = T[S.track].city; v.firstChild.classList.toggle('m', isMap()); v.firstChild.classList.toggle('fr', m === 'free'); $$('[data-mode]', v).forEach((b) => { b.classList.toggle('on', b.dataset.mode === m); b.setAttribute('aria-pressed', b.dataset.mode === m); });
    clearTimeout(offT); if (m !== 'free' && town) offT = setTimeout(() => { town?.off(); town = null; wait = ''; $('.tw', v).innerHTML = ''; }, 450);
    clearTimeout(off); if (m === 'map') { const had = !!map; map ||= livingMap($('.lm', v), { ...room, at: cc(), right: () => (ROW ? R.right * 1.25 : 0), town: (c) => { if (T[S.track].city !== c) pick(inCity(c)[0]); map.go(c); } }); if (had) map.go(cc()); } else if (map) off = setTimeout(() => { map?.off(); map = null; $('.lm', v).innerHTML = ''; }, 450);
    if (m === 'free') { const c = T[S.track].city; spot(S.free && PL[S.spot].city === c ? S.spot : SPOT[c] || mainOf(c)); } else if (S.free && was === 'free') { S.free = false; if (T[S.track].city === began) onPlace(null); else pick(S.track); show(); } else show();
    outName();
  };
  // the city's map comes with its own file, the first time it is looked at
  const townAt = (p) => { if (town && town.at === p.city) { town.go(p.id); return; } wait = p.id; fetchTown(p.city).then(() => { if (wait !== p.id || !isTown()) return; town ||= townMap($('.tw', v), room); town.go(p.id); }).catch(() => { /* no net: the place's own picture is there */ }); };
  // (the row view: the old garage's car part, its two rows go sideways under the finger)
  let sort = '';
  const picked = (c) => `<b${c.short.length > 13 ? ' class="lg"' : ''}>${esc(c.short)}</b><img src="${carPic(S.car, 1)}" alt="" draggable="false"><span class="kf">${carFigs(S.car).map(([k, n, u, w]) => `<span><small>${k}</small><b>${n}<i>${u}</i></b><u><i style="width:${w}%"></i></u></span>`).join('')}</span>`;
  const rowCars = () => {
    const kinds = KINDS(), ids = (order ||= carRow()).filter((id) => !sort || kinds.find((g) => g.name === sort).ids.includes(id)), key = sort + ids.join(), fresh = carsEl.dataset.k !== key;
    if (fresh) {
      carsEl.dataset.k = key; row?.off();
      carsEl.innerHTML = `<button class="k kp" data-cars></button><div class="rl"><div class="rg">${[['', `ALL ${POP.length}`], ...kinds.map((g) => [g.name, g.name])].map(([g, n]) => `<button data-sort="${esc(g)}" class="${g === sort ? 'on' : ''}">${esc(n)}</button>`).join('')}</div><div class="ks" role="group" aria-label="Cars">${ids.map((id) => `<button class="rk" data-six="${id}" aria-label="${esc(CAR[id].name)}"><img src="${carPic(id)}" alt="" draggable="false"><span><b>${esc(CAR[id].short)}</b><small>${CAR[id].kw} kW · ${CAR[id].z} s</small><em>${carFigs(id).map(([, n, u, w]) => `<span>${n}<i>${u}</i><u><i style="width:${w}%"></i></u></span>`).join('')}</em></span></button>`).join('')}</div></div>`;
      row = handRow($('.ks', carsEl));
    } else if (carsEl.dataset.now === S.car) return;
    carsEl.dataset.now = S.car; const kp = $('.kp', carsEl); kp.innerHTML = picked(CAR[S.car]); kp.setAttribute('aria-label', `${CAR[S.car].name}: all cars`);
    $$('.rk', carsEl).forEach((e) => { const o = e.dataset.six === S.car; e.classList.toggle('on', o); if (o) row.see(e, fresh); });
  };
  // (the row's order stands while the garage is up: a car pressed does not send the row back to its beginning)
  let order = null;
  const drawCars = () => {
    if (ROW) { rowCars(); return; } const l = order ||= carRow(), k = l.join(), was = carsEl.dataset.now, img = (id) => `<img src="${carPic(id)}" alt="" draggable="false">`;
    if (carsEl.dataset.k !== k) {
      carsEl.dataset.k = k; row?.off();
      carsEl.innerHTML = `<button class="k kp" data-cars></button><div class="ks" role="group" aria-label="Cars">${l.map((id) => `<button class="k" data-six="${id}" aria-label="${esc(CAR[id].name)}">${img(id)}<b>${esc(CAR[id].short)}</b><small>${CAR[id].kw} kW · ${CAR[id].z} s</small></button>`).join('')}</div><button class="k all" data-cars><span class="ki">${POP.slice(6, 10).map(img).join('')}</span><b>All ${POP.length} cars</b><small>${arrow('r')}</small></button>`;
      row = handRow($('.ks', carsEl));
    } else if (was === S.car) return;
    // the car picked, large at the row's left and out of the row (whatever stood beside it there stays under the finger): the card of the garage of before,
    // see-through (Martin 26 Dec 2026: "bring back the previous layout and look. So a bit see through background with these texts")
    const c = CAR[S.car], ks = $('.ks', carsEl), mark = $(`.k[data-six="${S.car}"]`, ks), by = mark?.nextElementSibling || mark?.previousElementSibling, x = by?.offsetLeft, kp = $('.kp', carsEl);
    kp.innerHTML = `<b${c.short.length > 13 ? ' class="lg"' : ''}>${esc(c.short)}</b><img src="${carPic(S.car, 1)}" alt="" draggable="false"><span class="kf">${carFigs(S.car).map(([k, n, u, w]) => `<span><small>${k}</small><b>${n}<i>${u}</i></b><u><i style="width:${w}%"></i></u></span>`).join('')}</span>`; kp.setAttribute('aria-label', `${c.name}: all cars`);
    carsEl.dataset.now = S.car; $$('.k[data-six]', carsEl).forEach((e) => { e.classList.toggle('on', e.dataset.six === S.car); });
    if (x !== undefined && was !== undefined && was !== S.car) ks.scrollLeft += by.offsetLeft - x;
  };
  // what each of the three buttons looks onto: two pictures lie there and take turns
  const modeView = (k, name) => { const p = $(`.mb-${k} .mbp`, v); if (p.dataset.s === name) return; p.dataset.s = name; if (!p.children.length) p.innerHTML = '<img alt="" draggable="false"><img alt="" draggable="false">'; const [a, b] = p.children, next = a.classList.contains('in') ? b : a; next.src = src(name); next.classList.add('in'); (next === a ? b : a).classList.remove('in'); if (k === 'tracks') $('.mbt', v).innerHTML = outline(name.slice(2)); };
  const setHtml = (e, html) => { if (e._h !== html) { e._h = html; e.innerHTML = html; } };
  function show() {
    const t = T[S.track], p = PL[S.spot], root = v.firstChild, name = S.free ? `ps-${S.spot}` : `t-${t.id}`; LAST[t.cc] = LASTT[t.city] = S.track; root.classList.toggle('isfree', S.free); v.style.setProperty('--c', COUNTRY[t.cc].c); v.style.setProperty('--t', t.c); root.dataset.cc = t.cc;
    if (bg.dataset.t !== name) { bg.dataset.t = name; const im = document.createElement('img'); im.className = 'pic'; im.src = src(name); im.alt = ''; bg.append(im); requestAnimationFrame(() => requestAnimationFrame(() => im.classList.add('in'))); while (bg.children.length > 3) bg.firstChild.remove(); }
    if (!ROW) setHtml($('.r2big', v), S.free ? bigPlace(p) : bigCard(t.id));
    const now = ROW ? t.city : t.cc, turn = shown && shown !== now; setHtml(pageEl, ROW ? `<div class="rr">${inCity(t.city).map(rcard).join('')}</div>` : page(t.cc)); if (turn) { pageEl.classList.remove('turn'); requestAnimationFrame(() => pageEl.classList.add('turn')); } shown = now;
    $$('[data-track]', pageEl).forEach((e) => { const o = !S.free && e.dataset.track === t.id; e.classList.toggle('on', o); e.setAttribute('aria-pressed', o); }); $$('.lt[data-l]', v).forEach((b) => b.classList.toggle('on', b.dataset.l === t.cc));
    const l = TOWNS[t.cc]; setHtml($('.r2ct', v), PICK && PK > 1 ? PICK.pickPanel(PK, t.cc, t.city) : ROW || (S.mode === 'free' && l.length > 1) ? l.map((c) => `<button class="pill ${c === t.city ? 'on' : ''}" data-town="${c}" style="--c:${CITY[c].c}">${ROW ? `<b>${CITY[c].name}</b>${live(c)}` : CITY[c].name}</button>`).join('') : '');
    if (PICK) { const b = $('.pkb', v); b.textContent = `${PK}/${PICK.PICKS.length}`; b.title = `Cities and countries: ${PICK.PICKS[PK - 1]}`; b.setAttribute('aria-label', b.title); }
    if (isTown()) townAt(p);
    modeView('tracks', `t-${t.id}`); modeView('free', `ps-${SPOT[t.city] || mainOf(t.city)}`); modeView('map', 'md-map');
    drawCars(); map?.mark(); count(); word();
  }
  const word = () => { if (!drive.classList.contains('going')) { const b = $('b', drive), w = fresh() ? 'DRIVE' : 'CONTINUE', d = $('#drivecar', drive), one = (x) => x.replace(/ /g, '\u00a0'), to = `${one(CAR[S.car].short)}${fresh() ? ` · ${one(S.free ? PL[S.spot].name : T[S.track].name)}` : ''}`; if (b.textContent !== w) b.textContent = w; if (d && d.textContent !== to) d.textContent = to; } };
  const toLand = (l) => { if (cc() !== l) { const c = T[LAST[l]].city; if (S.mode === 'free') spot(SPOT[c] || mainOf(c)); else pick(LAST[l]); } if (S.mode === 'map') map.go(l); };
  // (the row view: a city pressed, on whichever of the three pages)
  const toTown = (c) => { if (S.mode === 'free') { spot(SPOT[c] || mainOf(c)); return; } if (T[S.track].city !== c) pick(LASTT[c] || inCity(c)[0]); if (S.mode === 'map') map.go(c); };
  const nextPick = () => { PK = PK % PICK.PICKS.length + 1; v.firstChild.dataset.pk = PK; const u = new URL(location.href); u.searchParams.set('pick', PK); history.replaceState(history.state, '', u); show(); };
  const takeCar = (id) => { if (id === S.car) return; S.car = id; onCar(id); drawCars(); word(); };
  const openCars = () => { allEl.hidden = false; all = carPage(allEl, { pick: takeCar, done() { all.off(); all = null; allEl.hidden = true; drawCars(); } }); };
  v.addEventListener('click', (e) => {
    const q = (s) => e.target.closest(s), d = (n) => q(`[data-${n}]`)?.dataset[n]; if (all) return;
    const x = d('track'); if (x) { pick(x); return; }
    if (q('[data-pick]')) nextPick(); else if (d('spot')) spot(d('spot')); else if (q('.r2ct [data-town]')) toTown(d('town')); else if (q('[data-sort]')) { sort = d('sort'); rowCars(); } else if (d('six')) takeCar(d('six')); else if (q('[data-cars]')) openCars(); else if (d('mode')) mode(d('mode'));
    else if (q('[data-out]')) { if (isTown()) town?.home(); else map?.out(); } else if (d('z')) mapNow()?.zoom(+d('z')); else if (d('city')) pick(inCity(d('city'))[0]); else if (d('l')) toLand(d('l')); else return;
    e.target.closest('button')?.blur();                // (Enter and Space are DRIVE's again)
  });
  const step = (n) => { if (S.free) { const l = spotsOf(T[S.track].city); spot(l[(l.indexOf(S.spot) + n + l.length) % l.length]); } else pick(ORDER[(ORDER.indexOf(S.track) + n + ORDER.length) % ORDER.length]); };
  swipe(pageEl, (d) => { if (ROW) { const l = LANDS.flatMap((c) => TOWNS[c]), c = l[l.indexOf(T[S.track].city) + (d === 'r' ? 1 : d === 'l' ? -1 : 0)]; if (c) toTown(c); return; } if (d === 'l' || d === 'r') { const i = LANDS.indexOf(cc()) + (d === 'r' ? 1 : -1); if (LANDS[i]) toLand(LANDS[i]); } });
  // (who is where, every few seconds while the garage is up)
  const count = () => { for (const e of $$('[data-on]', v)) { const w = onText(e.dataset.on); if (e.textContent !== w) e.textContent = w; } };
  let beat = 0; const wake = (yes) => { doze(!yes); clearInterval(beat); beat = 0; if (yes) { ask(); count(); beat = setInterval(() => { ask(); count(); }, 3000); } };
  mode(S.mode); count(); wake(true);
  return {
    // (something of the garage changed by itself: a record came in, the car was changed elsewhere)
    sync(id) { if (id && CAR[id]) S.car = id; show(); count(); },
    // the garage opens after a drive: on the track the car is at, nothing newly picked
    open(c, gid) { S.free = false; if (gid !== '') S.track = trackOf(c, gid || T[S.track].gid); else if (T[S.track].city !== c) S.track = trackOf(c, 'toome'); if (S.mode !== 'tracks') mode('tracks'); wake(true); show(); },
    sleep() { drove(S.car); order = null; wake(false); },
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
    freeze() { for (const c of $$('canvas', v)) { if (!c.width) continue; try { const i = new Image(); i.className = c.className; i.src = c.toDataURL('image/webp', .7); c.replaceWith(i); } catch { /* left out of the copy */ } } },
  };
}
