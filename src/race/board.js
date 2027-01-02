// Garage additions: the driver name (changeable, never required) and the lap times board,
// best lap per car of all time and of today, plus this browser's last laps.
import { api, TARTU, TALLINN, PARNU, RAPLA, HML, HEL, RIGA, TAPA, VANAMOISA, TLN_FLAG, CITY, countryOf, CITIES, NAMES, TITLE, OTHERS, apiOf, LAPS_KEY, fetchAhead } from '../city.js';
import { CIRCUIT_NAME } from './circuit.js';
import { tyreIcon } from '../hud.js';
import { fmtTime, escapeHtml } from './race.js';
import { createOutline } from './outline.js';
import { createTrackPicker, TRACK_ICON, DRIFT_ICON, TRACKS, DRAG_CARDS, CITY_TRACKS, TAPA_CARD, SPEED_CARD, VANAMOISA_CARD, AHVRX_MODEL } from './trackpick.js';
import { dragStripOf } from './dragrules.js';
import { cleanPlate, typedPlate, plateIn as inCountry, PLATE_OF, PLATE_WORDS } from '../net/plates.js';
import { OWN_PLATE, BUS_PLATE } from '../cars/plate.js';
import { inpIcon } from './inpicons.js';
import { JUMP_TRACK, JUMP_TOP } from '../world/ermroof.js';
import { DRIFT_TOP } from './driftscore.js';
import { DRIFT_OF, DRIFT_ON, RUNS_OF, RUNS_ON } from './driftboards.js';
import { RUN_TOP, fmtRun } from './driftruns.js';
import { boing, BOING_TIP, BOING_NOTE } from '../world/ermjump.js';

// the ERM jump board's tab (Martin 30 Nov 2026: "show it as a tab also on results 😛 ERM jump, and list the top20
// distinct players"): its card as the tracks' are, and its mark, the roof and the flight off its edge
const JUMP_CARD = { id: JUMP_TRACK, name: 'ERM JUMP' };
// the Audru rallycross's tab (Pärnu: its own LAP TIMES, and Pärnu's seen from the other cities)
const RX_CARD = VANAMOISA ? VANAMOISA_CARD : RIGA ? { id: 'rx', name: 'RALLYCROSS', km: '1.28', surface: 'TARMAC · GRAVEL' } : HML ? { id: 'rx', name: 'RALLYCROSS', km: '0.89', surface: 'TARMAC · GRAVEL' } : CITY === 'helsinki' ? { id: 'rx', name: 'VANTAA KART', km: '1.29', surface: 'TARMAC' } : TAPA ? { id: 'rx', name: 'TAPA', km: '1.42', surface: 'CLAY' } : RAPLA ? { id: 'rx', name: 'SUPERMOTO', km: '0.38', surface: 'GRAVEL' } : { id: 'rx', name: 'RALLYCROSS', km: '1.06', surface: 'GRAVEL · TARMAC' };
// (Rapla's drift board: a car's path sliding wide through a bend)
const JUMP_ICON = '<svg class="trk ej" viewBox="0 0 1000 1000" role="img" aria-label="ERM JUMP"><title>ERM JUMP</title><path d="M60 330H420Q700 330 900 900M60 330V900"/></svg>';

const tyreMark = (k) => `<i class="tymark ${k}" title="${k === 'gravel' ? 'Gravel' : 'Road'} tyres">${tyreIcon(k)}</i>`;
// (the rallycross's laps always say their tyres, both kinds where the other was on for more than 5 s: Martin 10 Dec 2026;
// 'road+gravel' is mostly road, src/race/rxlap.js tyresOf. Laps from before carry none and get no mark)
const rxTyres = (r) => (typeof r?.ty === 'string' ? r.ty.split('+').filter((k) => k === 'road' || k === 'gravel').map(tyreMark).join('') : '');

// a place as the board says it: 1ST, 2ND, 3RD, 4TH ... 11TH, 12TH, 13TH ... 21ST
const ordinal = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'TH' : ['TH', 'ST', 'ND', 'RD'][n % 10] || 'TH'}`;
const TOP_SHOW = 5;              // the lines an opened car shows (worker/tops.js)
// the everyday cars, tucked into one row at the bottom of every car table (Martin 7 Dec 2026)
const EVERYDAY = new Set(['crv', 'enyaq', 'rav4', 'mazda6', 'bz4x']);
const CHEV = '<svg class="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M3 1.5L7 5 3 8.5"/></svg>';

// stage: the Raadi rally stage (on unless ?raadi=0): then a track picker in place of the outline, and both circuits' times
// onWatch(track, car, lap, place): watch a record's replay (on phones too since 2 Dec 2026), or, with lap, the drive of
// that lap, the place-th best driver's in that car
// carNow(): the car picked in the garage, whose row is open when the board opens
// drag: the city's drag strip (src/race/drag.js: Ülenurme's in Tartu, Malmi's in Helsinki, whose best times stand here too since
// Martin's "actually add then to the lap times part the malmi drag too", 26 Dec 2026), else null
// dragHistAway: { city: its last drag races } of the other cities that have a strip (src/race/draghist.js)
// nearTrack(): the track LAP TIMES opens on ('toome', 'raadi', 'drag'; main.js boardTrack), or null for the garage's pick
// velo: the Pirita velodrome's lap (Tallinn, src/race/velolap.js): a VELODROME tab beside PIRITA-KOSE
// rx: the Audru rallycross's lap (Pärnu, src/race/rxlap.js; Martin 8 Dec 2026 "add rallycross to the lap times board under
// pärnu"): a RALLYCROSS tab beside AUDRU, as the velodrome's
// driftRuns(): this browser's own runs of Ahvenisto's drift layout (src/race/ahvdriftlap.js)
export function createBoard({ mp, race, cars, order, stage, onTrack, onWatch = null, carNow = () => mp.car, drag = null, dragHist = null, nearTrack = null, onAway = null, velo = null, rx = null, speed = null, onOtherRec = null, dragHistAway = {}, driftRuns = () => [] }) {
  // (another city's drag strip, seen from this one's LAP TIMES as on its own: ?drag=0 leaves it out)
  const DRAG_AWAY = new URLSearchParams(location.search).get('drag') !== '0';
  const dragAway = (city) => (DRAG_AWAY && city !== CITY && DRAG_CARDS[city]) || null;
  // (the city's other laps, a tab each and a part of the server's board: the velodrome's in Tallinn, the rallycross's in
  // Pärnu, the gravel lap in Rapla; Tallinn has two with Tapa's autocross joined to its map, 'rx' as well)
  const LAPS2 = Object.entries({ velo, rx, speed }).filter(([, l]) => l);
  const lap2 = (id) => LAPS2.find(([k]) => k === id)?.[1] || null;
  const menu = document.querySelector('#menu');
  const drive = document.querySelector('#drive');

  const row = document.createElement('div');
  row.id = 'menurow';
  // the row under the cars: DRIVE in the middle, the driver's name to its left and the lap times to its right
  // (Martin 25 Nov: DRIVER sits over the name, which left room in the same box for the number plate, PLATE over it;
  // the plate only on a computer, phones keep each car's own)
  row.innerHTML = `<div id="driver"><label class="col" title="Your name on the lap times: type to change it"><span class="lbl">DRIVER</span><span class="field"><input id="drivername" maxlength="20" spellcheck="false" autocomplete="off" aria-label="Driver name" /><i class="caret"></i></span></label>
    <label class="col plate desktop-only" title="Your number plate, on your car for everyone: ${PLATE_WORDS[PLATE_OF[countryOf(CITY)]]}. Empty: the car's own"><span class="lbl">PLATE</span><span class="field"><input id="plate" maxlength="7" spellcheck="false" autocomplete="off" autocapitalize="characters" aria-label="Number plate" /></span></label>
    <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 17l1-4L14 3l3 3L7 16z M12 5l3 3"/></svg></div>`;
  drive.replaceWith(row);
  row.appendChild(drive);
  const btn = document.createElement('button');
  btn.id = 'boardbtn';
  btn.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="11.5" r="6.5"/><path d="M10 11.5V8M8 2.5h4M10 2.5V5M15.5 6l1.2-1.2"/></svg><span>LAP TIMES</span>';
  // (on desktop CONTROLS sits beside it: gamepad and wheel setup, src/controls/setup.js)
  const side = document.createElement('div');
  side.id = 'menuside';
  side.appendChild(btn);
  const ctlBtn = document.createElement('button');
  ctlBtn.id = 'ctlbtn';
  ctlBtn.className = 'desktop-only';
  ctlBtn.dataset.act = 'controls';
  ctlBtn.title = 'Set up a gamepad or a steering wheel';
  ctlBtn.innerHTML = '<svg viewBox="0 0 24 20" aria-hidden="true"><path d="M7 5h10c3 0 5 3 5.5 7s-1 6-3 6-3-3-5-3h-5c-2 0-3 3-5 3s-3.5-2-3-6S4 5 7 5z"/><path d="M7 9v4M5 11h4"/><circle cx="16" cy="10" r=".6"/><circle cx="18" cy="12" r=".6"/></svg><span>CONTROLS</span>';
  side.appendChild(ctlBtn);
  row.appendChild(side);

  const input = row.querySelector('#drivername');
  const caret = row.querySelector('.caret');
  const field = row.querySelector('.field');
  // On desktop the name starts selected with a blinking caret after it, so it is plain that it can
  // be typed over. Until the player types, the menu keys (arrows, Enter, Space) still work.
  // Only on the first garage of a visit (Martin 26 Nov): back from a drive nothing is picked, so the
  // garage's keys (L, G, the arrows) do their own work instead of landing in the name; a click picks it.
  const desktop = matchMedia('(hover: hover) and (pointer: fine)').matches;
  let fresh = false;
  const measure = document.createElement('canvas').getContext('2d');
  function placeCaret() {
    const cs = getComputedStyle(input);
    measure.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const w = measure.measureText(input.value).width + input.value.length * (parseFloat(cs.letterSpacing) || 0);
    caret.style.left = `${Math.min(input.clientWidth - 6, parseFloat(cs.paddingLeft) + w + 3)}px`;
  }
  function preselect() {
    if (!desktop || document.querySelector('#menu').classList.contains('hidden')) return;
    input.focus({ preventScroll: true });
    input.select();
    fresh = true;
    placeCaret();
    field.classList.add('fresh');
  }
  const unfresh = () => { fresh = false; field.classList.remove('fresh'); };
  mp.nameReady.then(() => {
    // (the name we drive under: ours, or with a number after it while somebody else online has ours)
    if (document.activeElement !== input || fresh) { input.value = mp.name; if (fresh) preselect(); }
  });
  // (a name the server would refuse, a racist slur, Martin 25 Nov: the box goes back to the old name and
  // blinks pink once, with no message)
  const commit = () => {
    const n = mp.setName(input.value);
    input.value = n || mp.name;
    if (n === null) { label.classList.remove('nope'); void label.offsetWidth; label.classList.add('nope'); }
  };
  const label = row.querySelector('#driver');
  label.addEventListener('animationend', (e) => { if (e.animationName === 'nameblink') label.classList.remove('nope'); });
  // (a name somebody else online drives under, Martin 3 Dec 2026: the server says so a moment later; the box goes
  // back, blinks pink as for a refused one, and DRIVER reads NAME IN USE for a few seconds)
  const lbl = row.querySelector('#driver .lbl');
  let inUse = 0;
  // (also when the server gives us ours with a number after it on connecting, and '' when ours is back)
  mp.onNameTaken = (n) => {
    if (document.activeElement !== input || fresh) { input.value = mp.name; if (fresh) preselect(); }
    if (!n) return;
    label.classList.remove('nope'); void label.offsetWidth; label.classList.add('nope');
    lbl.textContent = 'NAME IN USE';
    clearTimeout(inUse);
    inUse = setTimeout(() => { lbl.textContent = 'DRIVER'; }, 3500);
  };
  input.addEventListener('change', commit);
  input.addEventListener('blur', () => { unfresh(); commit(); });
  input.addEventListener('pointerdown', unfresh);
  input.addEventListener('input', unfresh);
  // typing a name must not drive the menu (arrows switch cars, Enter / Space start)
  input.addEventListener('keydown', (e) => {
    if (fresh && ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Enter', 'Space'].includes(e.code)) {
      e.preventDefault();          // let the menu have it, the name stays picked while cars switch
      if (e.code === 'Enter' || e.code === 'Space') input.blur();
      return;
    }
    // (F full screen and N sound too, while the name is only picked: a name typed over it starts with a capital, so
    // Shift+F and Shift+N still type. Main.js does the key's work)
    if (fresh && (e.code === 'KeyF' || e.code === 'KeyN') && !e.shiftKey && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); return; }
    e.stopPropagation();
    if (e.key === 'Enter') input.blur();
  });
  // The number plate: typed as the city's country writes one, "123 ABC", "ABC-123" or "AB-1234" (src/net/plates.js puts the space or dash in and leaves out what cannot be on a
  // plate). Empty is the car's own plate, shown grey in the box. One not whole, or one the server would refuse,
  // goes back to the old one with the same pink blink as a refused name.
  const plateIn = row.querySelector('#plate'), country = PLATE_OF[countryOf(CITY)];
  const platePh = () => { plateIn.placeholder = (mp.car === 'bus' && BUS_PLATE[CITY]) || inCountry(country, OWN_PLATE[mp.car] || '123 ABC'); };
  plateIn.value = mp.plate;
  platePh();
  plateIn.addEventListener('focus', platePh);
  // (the grey hint follows the car picked: DRIVE names it)
  new MutationObserver(platePh).observe(drive, { childList: true, subtree: true, characterData: true });
  plateIn.addEventListener('input', () => {
    const v = typedPlate(plateIn.value, country);
    if (v !== plateIn.value) plateIn.value = v;
  });
  const plateCommit = () => {
    const v = plateIn.value.trim();
    const p = v ? cleanPlate(v, country) : '';
    const ok = (v === '' || p) && mp.setPlate(p) !== null;
    plateIn.value = mp.plate;
    if (!ok) { label.classList.remove('nope'); void label.offsetWidth; label.classList.add('nope'); }
  };
  plateIn.addEventListener('change', plateCommit);
  plateIn.addEventListener('blur', plateCommit);
  plateIn.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Enter' || e.key === 'Escape') { if (e.key === 'Escape') plateIn.value = mp.plate; plateIn.blur(); } });
  plateIn.addEventListener('keyup', (e) => e.stopPropagation());

  // pick the name when the menu first opens. Once the menu has closed (a drive began) it is not picked again,
  // and a box still holding the keys lets go of them (DRIVE from a gamepad left the name typing while driving)
  let first = true;
  new MutationObserver((recs) => {
    if (menu.classList.contains('hidden')) {
      if (recs.some((r) => !/\bhidden\b/.test(r.oldValue || ''))) first = false;      // (it was open: a drive began)
      if (document.activeElement === input || document.activeElement === plateIn) document.activeElement.blur();
      return;
    }
    requestAnimationFrame(() => { platePh(); if (first) preselect(); });
  }).observe(menu, { attributes: true, attributeFilter: ['class'], attributeOldValue: true });
  requestAnimationFrame(preselect);
  input.addEventListener('keyup', (e) => e.stopPropagation());

  const panel = document.createElement('div');
  panel.id = 'board';
  panel.className = 'screen hidden';
  document.body.appendChild(panel);

  // Your own best in each car, beside the records (Martin, 23 Nov 2026: when others were faster his times
  // were nowhere on the board). From this browser's laps, with the day it was set.
  // (Martin 26 Nov: and the place it has among the car's drivers, one line a driver, as the server counts it for
  // this very time; filled in the top five)
  function own(list, id, ic, track = 'toomemagi') {
    const r = list.reduce((m, l) => (l.car === id && (!m || l.ms < m.ms) ? l : m), null);
    if (!r) return '<small class="none">–</small>';
    const d = r.at ? new Date(r.at).toLocaleDateString([], { day: 'numeric', month: 'short' }) : '';
    const T = topOf(track), pl = T?.place?.[id], n = T?.top?.[id]?.n;
    const pill = pl && pl[1] === r.ms ? `<em class="pl${pl[0] <= TOP_SHOW ? ' top' : ''}" title="${ordinal(pl[0])} of ${Math.max(n || 0, pl[0])} drivers in this car">${ordinal(pl[0])}</em>` : '';
    return `${ic(r)}${time(track, r)}${pill}${d ? `<small class="date">${d}</small>` : ''}`;
  }

  // ---- The five best per car (Martin 26 Nov 2026): a car's row opens to show its five fastest drivers of all time
  // and of today, one line a driver with their best (from the server: worker/tops.js). The car picked in the garage
  // opens when the board does; a click on any row opens or closes it (a click on a time with a replay plays it),
  // each on its own, and they stay as left while the page is open.
  const opened = new Set();
  // The everyday cars (Martin 7 Dec 2026: "group these cars into one collapsable and expandable section. move this
  // row to the bottom in all lap times lists ... the more boring cars which are not that popular and make room for
  // new ones"): one "Regular everyday normal cars" row (white, written as the car names: 7 and 8 Dec) at the bottom of every car table, shut until clicked; inside, each car opens as
  // any other. Open in every table at once and kept as left while the page is open; it opens by itself when the
  // car picked in the garage is one of them.
  let everyOpen = false;
  // (a car list's rows: the rest in their order, then the group's row and its cars)
  const listed = (ids, rowOf) => {
    const rest = ids.filter((id) => !EVERYDAY.has(id)), tuck = ids.filter((id) => EVERYDAY.has(id));
    if (!tuck.length) return rest.map(rowOf).join('');
    const names = tuck.map((id) => escapeHtml(cars[id]?.short || id)).join(' · ');
    return `${rest.map(rowOf).join('')}<tbody class="grp${everyOpen ? ' open' : ''}"><tr class="gmain" title="${names}"><th colspan="5">${CHEV}<span>Regular everyday normal cars</span><small class="gl">${names}</small><small class="gn">${tuck.length} cars</small></th></tr></tbody>${tuck.map(rowOf).join('')}`;
  };
  // (a circuit's lists: this room's, or the other city's as its own room tells them, 'other-lap' / 'other-raadi')
  const OTHER_SRV = { 'other-lap': 'toomemagi', 'other-raadi': 'raadi', 'other-velo': 'velo', 'other-rx': 'rx', 'other-speed': 'speed', 'other-drag': 'drag' };
  const topOf = (track) => (track.startsWith('other-') ? oc[VC()].top?.[OTHER_SRV[track]] : top?.[track]);
  let top = null, topBusy = false, topAgain = false, topAt = -1e9, topTimer = 0;
  // own best per car as the server is asked about it: car.ms,car.ms
  const bests = (list) => {
    const m = new Map();
    for (const l of list) if (Number.isInteger(l.ms) && (!m.has(l.car) || l.ms < m.get(l.car))) m.set(l.car, l.ms);
    return [...m].map(([c, ms]) => `${c}.${ms}`).join(',');
  };
  function loadTop() {
    if (topBusy) { topAgain = true; return; }
    topBusy = true; topAt = performance.now();
    const q = new URLSearchParams({ me: mp.name || '', toomemagi: bests(race.laps) });
    if (stage) q.set('raadi', bests(stage.runs.filter((r) => r.inp)));
    if (drag) q.set('drag', bests(dragOwn()));
    for (const [k, l] of LAPS2) q.set(k, bests(l.laps));
    fetch(api(`/api/top?${q}`), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (j?.toomemagi) { top = j; render(); } }).catch(() => {})
      .finally(() => { topBusy = false; if (topAgain) { topAgain = false; topSoon(); } });
  }
  // (new laps while the board is open: asked again, at most every 3 s)
  function topSoon() {
    if (panel.classList.contains('hidden') || topTimer) return;
    const wait = Math.max(0, 3000 - (performance.now() - topAt));
    topTimer = setTimeout(() => { topTimer = 0; if (!panel.classList.contains('hidden')) loadTop(); }, wait);
  }

  // one car's rows on one circuit: its own line (the best ever, today's best and your best), then up to four more of
  // each list under it, hung between the car's name and YOUR BEST (style.css)
  // ever, today: the car's drivers fastest first (just the best when the server's lists are not here)
  function carRows(id, track, ever, today, mine, cell) {
    const n = Math.min(TOP_SHOW, Math.max(1, ever.length, today.length));
    // (a car only one driver has a time in opens too when that lap can be watched: its ▶ shows in an open row alone.
    // Martin 27 Dec 2026, of the 530d's first lap in Tallinn: "cant check replay for 530d")
    const more = n > 1 || (track !== 'drag' && !!(replayOf(track, ever[0]) || replayOf(track, today[0])));
    const open = more && opened.has(id);
    const ing = EVERYDAY.has(id) ? ` ing${everyOpen ? '' : ' shut'}` : '';
    let h = `<tbody class="car${ing}${open ? ' open' : ''}${more ? '' : ' nomore'}${id === carNow() ? ' cur' : ''}" data-car="${id}"><tr class="main"><th>${CHEV}${escapeHtml(cars[id].short)}</th><td class="rk0"></td><td class="ev">${cell(ever[0], true, track)}</td><td class="td">${cell(today[0], false, track)}</td><td class="you">${mine}</td></tr>`;
    for (let i = 1; i < n; i++) {
      const a = ever[i], t = today[i];
      h += `<tr class="more${i === 1 ? ' first' : ''}${i === n - 1 ? ' last' : ''}"><td class="side"></td><td class="rk">${a || t ? i + 1 : ''}</td><td class="dw">${a ? cell(a, true, track) : '&nbsp;'}</td><td class="dw">${t ? cell(t, false, track) : '&nbsp;'}</td><td class="side"></td></tr>`;
    }
    if (n > 1) h += '<tr class="gap"><td colspan="5"></td></tr>';
    return `${h}</tbody>`;
  }
  // a circuit's lists for a car from the server (with the car in each line, for its replay)
  const topList = (track, id, which, fix = (r) => r) => (topOf(track)?.top?.[id]?.[which] || []).map((r) => fix({ ...r, car: id }));

  // A record lap whose replay the server keeps (src/race/replay.js) can be watched by clicking its time (Martin,
  // 2026-11-24: no underline or button, something people find as they click around): wherever that time shows.
  // track: the server's name for the circuit ('toomemagi' or 'raadi')
  // (another city's times, 'other-lap' and so on, by that city's board: such a replay plays in its own city, so its
  // page is loaded first, main.js watchAway; there only the times of an opened car can be pressed, style.css .away)
  const watchable = (track, r) => !!(onWatch && r && (OTHER_SRV[track] ? oc[VC()].board : mp.board)?.rp?.[OTHER_SRV[track] || track]?.[r.car] === r.ms);
  // The three best drivers' drives in each car are kept (top_drives in worker/index.js) and everyone can watch them
  // (Martin 23 Dec 2026: "start recording (and being able to view by everyone) top3 times on every track fro every
  // car"): such a line of the server's lists says so with its lap's id (rp). The place it is told with: among that
  // car's drivers of all time, on today's list too (0: not known).
  const placeOf = (track, r) => (topOf(track)?.top?.[r.car]?.all || []).findIndex((x) => x.rp === r.rp) + 1;
  // where a time's replay is: `track|car` the car's record, `track|car|lap|place` another of the three (''; none)
  const replayOf = (track, r) => {
    if (!onWatch || !r) return '';
    const pl = r.rp > 0 ? placeOf(track, r) : 0, on = OTHER_SRV[track] || track;
    return pl > 1 || (r.rp > 0 && !watchable(track, r)) ? `${on}|${r.car}|${r.rp}|${pl}` : watchable(track, r) ? `${on}|${r.car}` : '';
  };
  // (a drag strip's time in seconds and thousandths, as on its timeslip)
  const fmtOf = (track, ms) => (track === 'drag' || track === 'other-drag' ? (ms / 1000).toFixed(3) : track === 'velo' || track === 'other-velo' ? fmtTime(ms / 1000, 3) : fmtTime(ms / 1000));
  // (a best drag time's: a ▶ after it as on LAST DRAG RACES, Martin 4 Dec 2026 "add replays to best drag times"; a lap's
  // has the same ▶ only in the rows of a car that is opened, style.css, so the closed table stays plain as he wanted it)
  const time = (track, r) => {
    const rp = replayOf(track, r), away = !!OTHER_SRV[track];
    return rp ? `<b class="rp ${track === 'drag' ? 'dbp' : 'tp'}${away ? ' away' : ''}" data-rp="${escapeHtml(rp)}"${away ? ` title="Watch the replay in ${TITLE[VC()]}"` : track === 'drag' ? ' title="Watch the replay"' : ''}>${fmtOf(track, r.ms)}<i aria-hidden="true">▶</i></b>` : `<b>${fmtOf(track, r.ms)}</b>`;
  };
  const srv = (t) => (t === 'raadi' ? 'raadi' : 'toomemagi');
  const least = (list) => list.reduce((m, r) => (!m || r.ms < m.ms ? r : m), null);
  // a circuit's record over all cars: the time (its replay where there is one), the driver and the car
  const rec = (r, track, ic, label = 'RECORD') => (r ? `<span class="rec"><u>${label}</u>${ic(r)}${time(track, r)}<i>${escapeHtml(r.name)}</i><em>${escapeHtml(cars[r.car]?.short || r.car)}</em></span>` : '');

  // The other city's times (?tln=1; Martin 28 Nov 2026: "ideally laptimes also could be seen from both garages"): its
  // board and how many are online there, asked of its own room when its card or its times are looked at (at most
  // every 20 s), and this browser's own laps there from their own keys. Shown by the TARTU / TALLINN switch at the
  // top of LAP TIMES, a tab a track, one line a car.
  // (three cities since Pärnu, 5 Dec 2026: what is known of each other city is kept apart, and VC is the one whose
  // times are looked at)
  const oc = Object.fromEntries(OTHERS.map((c) => [c, { board: null, online: null, full: false, at: -1e9, top: null, topAt: -1e9, topBusy: false, list: null, key: '', v: 0 }]));
  let cityView = CITY, otab = null;
  const VC = () => (oc[cityView] ? cityView : OTHERS[0]);
  // (and its five best a car, with the place of this browser's own bests there: asked of its room when its times are
  // looked at, at most every 3 s; Martin 1 Dec 2026: "no 5 best shown on laptimes anymore, at least when opening from
  // tallinn", the other city's tables had only ever had the one line a car)
  function loadOtherTop(c = VC()) {
    const o = oc[c];
    if (!TLN_FLAG || !o || o.topBusy || performance.now() - o.topAt < 3000) return;
    o.topBusy = true; o.topAt = performance.now();
    const q = new URLSearchParams({ me: mp.name || '', toomemagi: bests(otherOwn('lap', c)) });
    if (dragAway(c)) q.set('drag', bests(otherOwn('drag', c)));
    if (c === 'tartu') { q.set('raadi', bests(otherOwn('raadi', c))); if (VANAMOISA_CARD) q.set('rx', bests(otherOwn('rx', c))); }
    else if (c === 'tallinn') { q.set('velo', bests(otherOwn('velo', c))); if (TAPA_CARD) q.set('rx', bests(otherOwn('rx', c))); }
    else if (c === 'parnu' || c === 'rapla' || c === 'helsinki' || c === 'hameenlinna' || c === 'riga') q.set('rx', bests(otherOwn('rx', c)));
    if (c === 'riga') q.set('speed', bests(otherOwn('speed', c)));
    fetch(apiOf(c, `/api/top?${q}`), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (j?.toomemagi) { o.top = j; render(); } }).catch(() => {})
      .finally(() => { o.topBusy = false; });
  }
  // (one city's board, or with none named every other city's: the cities' cards show a record each)
  function loadOther(c) {
    if (!TLN_FLAG) return;
    let asked = false;
    for (const k of typeof c === 'string' && oc[c] ? [c] : OTHERS) {
      const o = oc[k];
      if (performance.now() - o.at < 20000) continue;
      o.at = performance.now(); asked = true;
      fetch(apiOf(k, '/api/board'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((b) => { if (b) { o.board = b; picker?.render(); render(); } }).catch(() => {});
    }
    if (asked) askOnline(true);
  }
  // (the count alone, at most every 30 s: the city button while driving shows it, main.js cityCounts)
  let onlineAt = -1e9;
  function askOnline(now = false) {
    if (!TLN_FLAG || (!now && performance.now() - onlineAt < 30000)) return;
    onlineAt = performance.now();
    for (const c of OTHERS) askOnlineOf(c);
  }
  function askOnlineOf(c) {
    const o = oc[c];
    fetch(apiOf(c, '/api/online'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((j) => {
      if (!j || !Number.isFinite(j.total)) return;
      o.online = Number.isFinite(j.here) ? j.here : j.total;
      // (is a race on there, and one on its drag strip, for the garage's cards: src/race/racelive.js)
      o.racing = j.racing || null;
      // (and whether its room is full: every place taken, or pages already waiting in its queue. Martin 2 Dec 2026:
      // "show a warning that server is full on the city card, so people would be going to the other one")
      o.full = (Number.isFinite(j.cap) && j.total >= j.cap) || j.queue > 0;
      // (and who they are, from the same answer: the names the other city's room lists, but not those away in a
      // background tab, as its count; src/net/people.js shows them at the far end of the online list and on the big
      // map. Martin 30 Nov 2026: "it would actually be nice to see online players from the other room too")
      const list = (Array.isArray(j.players) ? j.players : []).filter((p) => p && p.at !== 'away' && typeof p.name === 'string')
        .map((p) => ({ name: p.name.slice(0, 40), car: typeof p.car === 'string' ? p.car : '', drv: !!p.drv, at: p.at, dg: p.dg === 1 }));
      const k = `${o.online}|${list.map((p) => p.name + p.car + p.at + (p.dg ? 'd' : '')).join('|')}`;
      if (k !== o.key) { o.key = k; o.list = { city: c, n: o.online, list, v: ++otherV }; }
      // (and its outright records, one a track, in the same answer: a new one is shown here, src/recnote.js)
      if (j.rec && typeof j.rec === 'object') onOtherRec?.(c, j.rec);
      picker?.render();
    }).catch(() => {});
  }
  let otherV = 0;
  const saved = (key) => { try { const l = JSON.parse(localStorage.getItem(key)); return Array.isArray(l) ? l.filter((r) => r && Number.isFinite(r.ms)) : []; } catch { return []; } };
  // (the Majoraadi stage's own runs, as src/race/raadi.js keeps them: the ones that count carry their controller)
  // (the velodrome's own laps as src/race/velolap.js keeps them)
  // (and the rallycross's as src/race/rxlap.js keeps them)
  // (and the drag strip's: this browser's best in each car, src/race/drag.js; its last clean runs for YOUR LAST RUNS)
  const dragSaved = (c) => { try { return Object.entries(JSON.parse(localStorage.getItem(`kvissuroam.drag${dragStripOf(c).key}`)) || {}).filter(([, v]) => Number.isFinite(v?.et)).map(([car, v]) => ({ car, ms: Math.round(v.et * 1000), at: v.at, inp: v.inp })); } catch { return []; } };
  const otherOwn = (id, c = VC()) => (id === 'drag' ? dragSaved(c) : id === 'raadi' ? saved('kvissuroam.raadi').filter((r) => r.inp && r.at >= '2026-11-26T17:20:00.000Z') : id === 'velo' ? saved('kvissuroam.veloLaps.tallinn') : id === 'speed' ? saved('kvissuroam.speedLaps.riga') : id === 'rx' ? saved(`kvissuroam.rxLaps.${c === 'tartu' || c === 'rapla' || c === 'tallinn' || c === 'helsinki' || c === 'hameenlinna' || c === 'riga' ? c : 'parnu'}`) : saved(LAPS_KEY[c]));
  const otherPart = (id, c = VC()) => { const b = oc[c]?.board; return id === 'drag' ? b?.drag : id === 'raadi' ? b?.raadi : id === 'velo' ? b?.velo : id === 'rx' ? b?.rx : id === 'speed' ? b?.speed : b; };
  // The ERM jump board's table (the longest jump of each name, the top JUMP_TOP: worker/index.js jumpTop), on Tartu's
  // own LAP TIMES and on Tartu's seen from Tallinn (Martin 2 Dec 2026: "show erm jump lap times also on lap times part
  // of tallinn"). watch: the metres play the jump's replay (only in Tartu, whose map it needs)
  function jumpBody(J, ic, day, watch) {
    let own = 0;
    try { own = +localStorage.getItem('kvissuroam.ermJumpBest') || 0; } catch { /* no storage */ }
    const me = (mp.name || '').toLowerCase();
    const m = (r) => (watch ? `<b class="rp" data-rp="${JUMP_TRACK}|${r.id}">${r.m.toFixed(1)} M</b>` : `<b>${r.m.toFixed(1)} M</b>`);
    const bo = (r) => (r.bn ? ` <i class="boing" title="${BOING_TIP}">${boing(r.bn)}</i>` : '');
    const rows = (J || []).map((r, i) => `<tr class="${r.name.toLowerCase() === me ? 'me' : ''}"><td class="rk">${i + 1}</td><th>${escapeHtml(r.name)}</th><td>${ic(r)}${m(r)}${bo(r)}</td><td>${escapeHtml(cars[r.car]?.short || r.car)}</td><td class="when">${day(r.at)}</td></tr>`).join('');
    return `<h3>${JUMP_ICON}ERM JUMP <small>OFF THE MUSEUM'S ROOF</small></h3>
        ${J ? (rows ? `<table class="jumps"><thead><tr><th></th><th>DRIVER</th><th>METRES</th><th>CAR</th><th>WHEN</th></tr></thead><tbody>${rows}</tbody></table>` : '<p class="small">No jumps yet: drive up the plates at the museum\'s east end and off any edge.</p>') : '<p class="small">Loading…</p>'}
        ${(J || []).some((r) => r.bn) ? `<p class="small boing-note">${BOING_NOTE}</p>` : ''}
        ${own ? `<p class="today">YOUR BEST ${own.toFixed(1)} M</p>` : ''}`;
  }
  // Rapla's drift board (Martin 14 Dec 2026: "in lap times, if you choose rapla, also show ther top 20 lap drift scores
  // with replays"; src/race/driftscore.js): each name's best lap of the kart track in each car by its drift score, the top DRIFT_TOP
  // (worker/index.js driftTop), under the lap's own table, on Rapla's LAP TIMES and on Rapla's seen from another city.
  // watch: the points play the lap's replay (only in Rapla, whose map it needs)
  function driftBody(D, ic, day, watch, mine = []) {
    const me = (mp.name || '').toLowerCase(), own = mine.reduce((m, l) => Math.max(m, l.drift || 0), 0);
    const pts = (r) => (watch ? `<b class="rp" data-rp="drift|${r.id}">${r.pts}</b>` : `<b>${r.pts}</b>`);
    const rows = (D || []).map((r, i) => `<tr class="${r.name.toLowerCase() === me ? 'me' : ''}"><td class="rk">${i + 1}</td><th>${escapeHtml(r.name)}</th><td>${ic(r)}${pts(r)}</td><td>${rxTyres(r)}${escapeHtml(cars[r.car]?.short || r.car)}</td><td>${fmtTime(r.ms / 1000)}</td><td class="when">${day(r.at)}</td></tr>`).join('');
    return `<h3>${DRIFT_ICON}DRIFT SCORES <small>A TIMED LAP OF THE KART TRACK, SIDEWAYS</small></h3>
        ${D ? (rows ? `<table class="jumps drifts"><thead><tr><th></th><th>DRIVER</th><th>POINTS</th><th>CAR</th><th>LAP</th><th>WHEN</th></tr></thead><tbody>${rows}</tbody></table>` : '<p class="small">No drift laps yet: a timed lap of the kart track counts every metre driven sideways.</p>') : '<p class="small">Loading…</p>'}
        <p class="small">the ${DRIFT_TOP} best laps, a driver's best in each car · more for a bigger angle and a faster slide, each metre of the lap once</p>
        ${own ? `<p class="today dr">YOUR BEST ${own}</p>` : ''}`;
  }
  // Ahvenisto's drift runs (Martin, 25 Dec 2026: "keep the scoring of points w multipliers etc and keep top score with this approach. And
  // add on the side the judges score as additional info"; src/race/ahvdriftrun.js): each name's best run in each car by its points, the
  // judges' score out of 100 beside them. runs: this browser's own
  function runBody(D, ic, day, watch, runs = []) {
    const me = (mp.name || '').toLowerCase(), own = runs.reduce((m, l) => (!m || l.pts > m.pts ? l : m), null), jud = runs.reduce((m, l) => Math.max(m, l.judges || 0), 0);
    const nf = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u2009');
    const pts = (r) => (watch ? `<b class="rp" data-rp="drift|${r.id}">${nf(r.pts)}</b>` : `<b>${nf(r.pts)}</b>`);
    const rows = (D || []).map((r, i) => `<tr class="${r.name.toLowerCase() === me ? 'me' : ''}"><td class="rk">${i + 1}</td><th>${escapeHtml(r.name)}</th><td>${ic(r)}${pts(r)}</td><td class="jg">${fmtRun(r.judges)}</td><td>${rxTyres(r)}${escapeHtml(cars[r.car]?.short || r.car)}</td><td class="when">${day(r.at)}</td></tr>`).join('');
    return `<h3>${DRIFT_ICON}DRIFT RUNS <small>${RIGA ? 'DOWN THE START STRAIGHT INTO THE LOOP, SIX CLIPPING ZONES' : 'THE DRIFT LAYOUT IN THE STADIUM, NINE CLIPPING ZONES'}</small></h3>
        ${D ? (rows ? `<table class="jumps drifts"><thead><tr><th></th><th>DRIVER</th><th>POINTS</th><th>JUDGES</th><th>CAR</th><th>WHEN</th></tr></thead><tbody>${rows}</tbody></table>` : '<p class="small">No runs yet: DRIFT puts the car in the start box, and the slide begins by the cone.</p>') : '<p class="small">Loading…</p>'}
        <p class="small">the ${RUN_TOP} best runs, a driver's best in each car · points for angle, speed and filled zones, times the combo · JUDGES: line 60, angle 20, style 20, as at a real event</p>
        ${own ? `<p class="today dr">YOUR BEST ${nf(own.pts)} · JUDGES ${fmtRun(jud)}</p>` : ''}`;
  }
  // (another city's seen from this one: asked of its room when its times are looked at, at most every 20 s)
  let otherDrifts = null, otherDriftsAt = -1e9, otherDriftsOf = '';
  function loadOtherDrifts(c) {
    if (c !== otherDriftsOf) { otherDriftsOf = c; otherDrifts = null; otherDriftsAt = -1e9; }
    if (c === CITY || performance.now() - otherDriftsAt < 20000) return;
    otherDriftsAt = performance.now();
    fetch(apiOf(c, RUNS_OF[c] ? '/api/runs' : '/api/drifts'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (Array.isArray(j?.top) && c === otherDriftsOf) { otherDrifts = j.top; render(); } }).catch(() => {});
  }
  // (Tartu's jumps seen from Tallinn: asked of Tartu's room when its ERM JUMP tab is looked at, at most every 20 s)
  let otherJumps = null, otherJumpsAt = -1e9;
  function loadOtherJumps() {
    if (!TLN_FLAG || TARTU || performance.now() - otherJumpsAt < 20000) return;
    otherJumpsAt = performance.now();
    fetch(apiOf('tartu', '/api/jumps'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null))
      .then((j) => { if (Array.isArray(j?.top)) { otherJumps = j.top; render(); } }).catch(() => {});
  }
  function renderOtherJumps(bar) {
    loadOtherJumps();
    const J = otherJumps;
    const day = (at) => new Date(at).toLocaleDateString([], { day: 'numeric', month: 'short' });
    // (the controller marks once the board holds more than one kind, as the other city's laps have them)
    const kinds = new Set((J || []).map((r) => r.inp || 'kb'));
    const ic = (r) => (kinds.size > 1 && r ? inpIcon(r.inp || 'kb') : '');
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${NAMES[VC()]} · LAP TIMES</h2>
      ${bar}
      <p class="small">${J ? `the ${JUMP_TOP} longest jumps off the ERM's roof, one a driver · in Tartu, at the museum` : 'asking for the jumps…'}</p>
      <div class="boards"><div class="bcol">${jumpBody(J, ic, day, false)}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
  }
  function renderOtherDrifts(bar) {
    loadOtherDrifts(VC());
    const day = (at) => new Date(at).toLocaleDateString([], { day: 'numeric', month: 'short' });
    const runs = RUNS_OF[VC()], own1 = runs ? [] : otherOwn(DRIFT_OF[VC()], VC());
    const ic = (r) => (r && new Set([...(otherDrifts || []), ...own1].map((x) => x.inp || 'kb')).size > 1 ? inpIcon(r.inp || 'kb') : '');
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${NAMES[VC()]} · LAP TIMES</h2>
      ${bar}
      <div class="boards"><div class="bcol">${runs ? runBody(otherDrifts, ic, day, false) : driftBody(otherDrifts, ic, day, false, own1)}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
  }
  function renderOther() {
    // (Tallinn's results from Tartu: Pirita-Kose and the velodrome, a tab each; Martin 1 Dec 2026 "add pirita velodrome
    // to the tallinn results page". The velodrome is no card in the garage, so only here)
    const O = VC(), other = oc[O].board, otherTop = oc[O].top;
    // (Pärnu's rallycross has its card in the garage since 8 Dec 2026, and so its tab here)
    // (and Tartu's drag strip first, as on Tartu's own: Martin 10 Dec 2026, "when i look at tartu lap times from pärnu
    // garage the ülenurme is not shown"; it had never been there, from Tallinn either)
    // (Rapla's drift scores a tab of their own between KART and SUPERMOTO, as on Rapla's own)
    // (and Helsinki's after Vantaa's kart track: the tab stands behind the track its laps are of; its drag strip last)
    const strip = dragAway(O);
    const tracks = O === 'tartu' ? [...(strip ? [strip] : []), ...CITY_TRACKS[O], JUMP_CARD]
      : [...CITY_TRACKS[O].flatMap((x) => ((DRIFT_OF[O] || RUNS_OF[O]) && x.id === (DRIFT_OF[O] || 'toome') ? [x, { id: 'drift', name: 'DRIFT' }] : [x])), ...(strip ? [strip] : [])];
    const t = tracks.find((x) => x.id === otab) || tracks.find((x) => x.id === 'toome') || tracks[0];
    const bar = tracks.length > 1 ? `<div class="btabs" role="tablist">${tracks.map((x) => `<button class="btab${x === t ? ' on' : ''}" data-otab="${x.id}" role="tab" aria-selected="${x === t}"><span>${x.name}</span></button>`).join('')}</div>` : '';
    if (t.id === JUMP_TRACK) { renderOtherJumps(bar); return; }
    if (t.id === 'drift') { renderOtherDrifts(bar); return; }
    const dg = t.id === 'drag';
    const part = otherPart(t.id), own1 = otherOwn(t.id), srvName = dg ? 'other-drag' : t.id === 'raadi' ? 'other-raadi' : t.id === 'velo' ? 'other-velo' : t.id === 'rx' ? 'other-rx' : t.id === 'speed' ? 'other-speed' : 'other-lap';
    const day = (at) => new Date(at).toLocaleDateString([], { day: 'numeric', month: 'short' });
    const meName = (mp.name || '').toLowerCase();
    // (what drove each lap, as on this room's own board: Martin 1 Dec 2026, the marks had never come to the other
    // city's times; shown once that track's laps were driven with more than one kind)
    const kinds = new Set([...(part?.inputs || []), ...own1.map((l) => l.inp || 'kb')]);
    const ic = (r) => (kinds.size > 1 && r ? inpIcon(r.inp || 'kb') : '') + (t.id === 'rx' || t.id === 'speed' ? rxTyres(r) : '');
    const cell = (r, dated) => (r ? `${ic(r)}${time(srvName, r)}<small class="nm${r.name && r.name.toLowerCase() === meName ? ' me' : ''}">${escapeHtml(r.name || '')}</small>${dated && r.at ? `<small class="date">${day(r.at)}</small>` : ''}` : '<small class="none">–</small>');
    const pick = (list, id) => list?.find((r) => r.car === id);
    // (the other room's five a car once they are here; till then its board's one)
    const lists = (id) => { if (otherTop?.[OTHER_SRV[srvName]]) return [topList(srvName, id, 'all'), topList(srvName, id, 'today')]; const e = pick(part?.allTime, id), d = pick(part?.today, id); return [e ? [e] : [], d ? [d] : []]; };
    const rows = listed(dg ? order.filter((id) => dragStripOf(O).limits[id]) : order, (id) => { const [e, d] = lists(id); return carRows(id, srvName, e, d, own(own1, id, ic, srvName), cell); });
    const line = (l, who) => `<li>${ic(l)}<b>${fmtOf(t.id, l.ms)}</b> ${who ? `<i>${escapeHtml(l.name || '')}</i> ` : ''}${escapeHtml(cars[l.car]?.short || l.car)} <small>${l.at ? day(l.at) : ''}</small></li>`;
    const mine = (dg ? saved(`kvissuroam.dragruns${dragStripOf(O).key}`) : own1).slice().sort((p, q) => (p.at < q.at ? 1 : -1)).slice(0, 5).map((l) => line(l)).join('');
    const recent = (part?.recent || []).slice(0, 20).map((l) => line(l, true)).join('');
    const r = least(part?.allTime || []), what = t.id === 'raadi' || dg ? 'RUNS' : 'LAPS';
    // (the strip's last races, as its own tab has them: asked of its city's room, desktops only)
    const hist = dg && dragHistAway[O];
    if (hist) hist.load();
    const races = hist ? `<div class="draghist"><span>LAST DRAG RACES · WINNER FIRST</span>${hist.table(30, true)}</div>` : '';
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${NAMES[VC()]} · LAP TIMES</h2>
      ${bar}
      <p class="small">${part ? dg ? t.runs(part.laps) : `${part.laps} ${t.id === 'raadi' ? 'run' : 'lap'}${part.laps === 1 ? '' : 's'} of ${t.name[0]}${t.name.slice(1).toLowerCase()} driven` : other ? 'no times yet' : 'asking for the times…'} · ${t.where ? t.where : t.id === 'velo' ? 'in Tallinn, round the Pirita velodrome' : t.id === 'rx' && O === 'parnu' ? 'in Pärnu, round the Audru rallycross' : 'DRIVE with this track picked in the garage takes you there'}</p>
      <div class="boards"><div class="bcol"><h3>${t.name} <small>${t.km} KM · ${t.surface}${dg ? ` · ${t.dist} ET` : ''}</small>${r ? `<span class="rec"><u>RECORD</u>${ic(r)}<b>${fmtOf(t.id, r.ms)}</b><i>${escapeHtml(r.name || '')}</i><em>${escapeHtml(cars[r.car]?.short || r.car)}</em></span>` : ''}</h3>
      <table><thead><tr><th colspan="2">CAR</th><th>BEST EVER</th><th>BEST TODAY</th><th class="you">YOUR BEST</th></tr></thead>${rows}</table>
      ${mine || recent ? `<div class="lastlaps">${mine ? `<div class="mine"><span>YOUR LAST ${what}</span><ol>${mine}</ol></div>` : ''}${recent ? `<div class="mine recent"><span>LATEST ${what} · EVERYONE</span><ol>${recent}</ol></div>` : ''}</div>` : ''}${races}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
  }
  // (another city's last drag races come in while its strip's tab is up here: drawn again)
  for (const [c, h] of Object.entries(dragHistAway)) h.watch(() => { if (!panel.classList.contains('hidden') && cityView === c && otab === 'drag') render(); });
  // the switch between the cities' times, under the board's title
  function citySwitch() {
    if (!TLN_FLAG) return;
    panel.querySelector('h2')?.insertAdjacentHTML('afterend', `<div class="btabs bcity" role="tablist" aria-label="City">${CITIES.map((c) => `<button class="btab${c === cityView ? ' on' : ''}" data-bcity="${c}" role="tab" aria-selected="${c === cityView}"><span>${NAMES[c]}</span></button>`).join('')}</div>`);
  }
  function render() {
    if (panel.classList.contains('hidden')) return;
    if (cityView !== CITY) renderOther(); else renderOwn();
    citySwitch();
  }
  function renderOwn() {
    const b = mp.board;
    const pick = (list, id) => list?.find((r) => r.car === id);
    const day = (at) => new Date(at).toLocaleDateString([], { day: 'numeric', month: 'short' });
    // which controller drove each lap shows only once laps exist with more than one kind
    const kinds = new Set([...(b?.inputs || []), ...(b?.raadi?.inputs || []), ...LAPS2.flatMap(([k]) => b?.[k]?.inputs || []), ...(drag ? b?.drag?.inputs || [] : []), ...race.laps.map((l) => l.inp || 'kb'), ...(stage?.runs || []).map((l) => l.inp || 'kb')]);
    // the tyres, marked where they are not the circuit's usual ones: gravel on Toomemägi, road at Raadi
    // (Raadi runs from before tyres were kept carry none and get no mark)
    // (the rallycross's tab: every lap's own tyres, rxTyres)
    const ty = (r) => ((rx && tab === 'rx') || tab === 'speed' ? rxTyres(r) : (r?.track === 'raadi' ? r.ty === 'road' : r?.ty === 'gravel') ? tyreMark(r.ty) : '');
    const ic = (r) => (kinds.size > 1 ? inpIcon(r?.inp || 'kb') : '') + ty(r);
    // (the best ever also says the day the record was set)
    // (your own name in the lists in cyan)
    const meName = (mp.name || '').toLowerCase();
    const cell = (r, dated, track = 'toomemagi') => (r ? `${ic(r)}${time(track, r)}<small class="nm${r.name && r.name.toLowerCase() === meName ? ' me' : ''}">${escapeHtml(r.name)}</small>${dated && r.at ? `<small class="date">${day(r.at)}</small>` : ''}` : '<small class="none">–</small>');
    // (the server's five a car once they are here; till then the board's one)
    const both = (track, id, ever1, today1, fix) => (top?.[track] ? [topList(track, id, 'all', fix), topList(track, id, 'today', fix)] : [ever1 ? [ever1] : [], today1 ? [today1] : []]);
    const rows = listed(order, (id) => { const [e, t] = both('toomemagi', id, pick(b?.allTime, id), pick(b?.today, id)); return carRows(id, 'toomemagi', e, t, own(race.laps, id, ic), cell); });
    const todayBest = (b?.today || []).reduce((m, r) => (!m || r.ms < m.ms ? r : m), null);
    const when = (at) => new Date(at).toLocaleString([], { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    const mine = race.laps.slice(-5).reverse()
      .map((l) => `<li>${ic(l)}${time('toomemagi', l)} ${escapeHtml(cars[l.car]?.short || l.car)} <small>${when(l.at)}</small></li>`).join('');
    // latest laps by anyone (20 on desktop, the 5 newest on phones: style.css)
    const recent = (b?.recent || []).slice(0, 20)
      .map((l) => `<li>${ic(l)}${time('toomemagi', l)} <i>${escapeHtml(l.name)}</i> ${escapeHtml(cars[l.car]?.short || l.car)} <small>${day(l.at)}</small></li>`).join('');
    if (stage) { renderTabs({ b, pick, day, ic, cell, when, both }); return; }
    if (lap2(tab)) { renderVelo({ b, pick, day, ic, cell, when, both }); return; }
    if ((DRIFT_ON || RUNS_ON) && tab === 'drift') { renderDrift(ic, day); return; }
    if (drag && tab === 'drag') { renderDrag({ b, pick, day, ic, cell, when, both }); return; }
    // (a close button that stays in the corner while the board scrolls; BACK is at the very bottom)
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${CIRCUIT_NAME} · LAP TIMES</h2>
      <p class="small">${(race.track.length / 1000).toFixed(1)} km ${TALLINN ? 'round Pirita, Kose and Kloostrimetsa · start and finish on Rummu tee' : PARNU ? 'round the Audru circuit at Papsaare · start and finish on the pit straight' : RAPLA ? 'round the EST1 Karting kart track at Ridaküla · start and finish by the grid · all four wheels over a white line +2 S or +5 S' : HML ? 'round the Ahvenisto circuit at Hämeenlinna · start and finish on the main straight' : HEL ? 'round the Helsinki Thunder street circuit of 1997 in Sörnäinen' : RIGA ? 'round the Biķernieki circuit in its forest in Riga' : 'around Toomemägi · start and finish on Küüni'}${b ? ` · ${b.laps} lap${b.laps === 1 ? "" : "s"} driven` : ' · lap times are offline'}</p>
      ${b?.allTime?.length ? `<p class="today lr">${rec(least(b.allTime), 'toomemagi', ic, 'LAP RECORD')}</p>` : ''}
      ${todayBest ? `<p class="today">FASTEST TODAY ${ic(todayBest)}${time('toomemagi', todayBest)} ${escapeHtml(todayBest.name)} · ${escapeHtml(cars[todayBest.car]?.short || todayBest.car)}</p>` : ''}
      <div class="tablelaps"><table><thead><tr><th colspan="2">CAR</th><th>BEST EVER</th><th>BEST TODAY</th><th class="you">YOUR BEST</th></tr></thead>${rows}</table>
      ${mine || recent ? `<div class="lastlaps">${mine ? `<div class="mine"><span>YOUR LAST LAPS</span><ol>${mine}</ol></div>` : ''}${recent ? `<div class="mine recent"><span>LATEST LAPS · EVERYONE</span><ol>${recent}</ol></div>` : ''}</div>` : ''}</div>
      <div class="row"><button class="neon" data-board="close">BACK</button>${b ? '<a class="small dl" href="' + api('/api/laps.csv') + '" target="_blank" rel="noopener">ALL LAPS (CSV)</a>' : ''}</div>`;
    veloTabs();
  }
  // Rapla's drift scores, a tab of their own between KART and SUPERMOTO (Martin 19 Dec 2026: "in rapla results page the
  // tabs should be KART DRIFT SUPERMOTO"; under KART's table before)
  function renderDrift(ic, day) {
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${RUNS_ON ? (RIGA ? 'BIKERNIEKI' : 'AHVENISTO') : DRIFT_ON === 'rx' ? RX_CARD.name : 'KART'} · DRIFT</h2>
      <div class="boards"><div class="bcol">${RUNS_ON ? runBody(mp.drifts, ic, day, !!onWatch, driftRuns()) : driftBody(mp.drifts, ic, day, !!onWatch, DRIFT_ON === 'rx' ? lap2('rx')?.laps || [] : race.laps)}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
    if (!mp.drifts) mp.loadDrifts?.();
    veloTabs();
  }

  // Tallinn's two: the Pirita-Kose lap and the velodrome's (Martin 1 Dec 2026), a tab each as Tartu's tracks have
  const VELO_CARD = { id: 'velo', name: 'VELODROME', km: '0.333', surface: 'CONCRETE' };
  // (Pärnu's two since 8 Dec 2026: the Audru circuit and the rallycross)
  const CARD2 = { velo: VELO_CARD, rx: RX_CARD, speed: SPEED_CARD };
  const DRIFT_TAB = { id: 'drift', name: 'DRIFT' };
  // (Helsinki's: the street circuit and Malmi's drag strip, 26 Dec 2026)
  const DRAG_TAB = drag && DRAG_CARDS[CITY];
  function veloTabs() {
    if (!LAPS2.length && !RUNS_ON && !DRAG_TAB) return;
    const tabs = [{ id: 'toome', name: TRACKS[0]?.name || 'PIRITA-KOSE' }, ...LAPS2.map(([k]) => CARD2[k])].flatMap((x) => (x.id === (RUNS_ON ? 'toome' : DRIFT_ON) ? [x, DRIFT_TAB] : [x])).concat(DRAG_TAB || []);
    const t = lap2(tab) || (DRAG_TAB && tab === 'drag') ? tab : (DRIFT_ON || RUNS_ON) && tab === 'drift' ? 'drift' : 'toome';
    panel.querySelector('h2')?.insertAdjacentHTML('afterend', `<div class="btabs" role="tablist">${tabs.map((x) => `<button class="btab${x.id === t ? ' on' : ''}" data-tab="${x.id}" role="tab" aria-selected="${x.id === t}">${x.id === 'drift' ? DRIFT_ICON : TRACK_ICON[x.id]}<span>${x.name}</span></button>`).join('')}</div>`);
  }
  // the strip's tab where the city has no stage (Tartu's own is one of renderTabs)
  function renderDrag(o) {
    const { body, count } = dragBody(o);
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${DRAG_TAB.name} · LAP TIMES</h2>
      <p class="small">${count}</p>
      <div class="boards"><div class="bcol">${body}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
    veloTabs();
  }
  function renderVelo({ b, pick, day, ic, cell, when, both }) {
    const T2 = tab, V0 = b?.[T2], ownL = lap2(T2).laps;
    const rows = listed(order, (id) => { const [e, t] = both(T2, id, pick(V0?.allTime, id), pick(V0?.today, id)); return carRows(id, T2, e, t, own(ownL, id, ic, T2), cell); });
    const line = (l, who) => `<li>${ic(l)}${time(T2, l)} ${who ? `<i>${escapeHtml(l.name)}</i> ` : ''}${escapeHtml(cars[l.car]?.short || l.car)}${l.pen ? ` <small>+${l.pen} S</small>` : ''} <small>${who ? day(l.at) : when(l.at)}</small></li>`;
    const mine = ownL.slice(-5).reverse().map((l) => line(l)).join('');
    const recent = (V0?.recent || []).slice(0, 20).map((l) => line(l, true)).join('');
    const r = least(V0?.allTime || []);
    const about = T2 === 'velo' ? '333 m round the Pirita velodrome\'s concrete · the line in front of the main building'
      : T2 === 'speed' ? '383 m round the shale of the Biķernieki speedway, to the left · from before the start tapes, the line in front of the stands · all four wheels 20 cm past the white line +2 S'
      : VANAMOISA ? '4.34 km of road east of Tartu, the circuit raced round from 1959 to 1965, rebuilt over today\'s roads and fields · the line on the straight after Linna kurv · the whole car 50 cm past the road\'s edge +2 S, a metre more +5 S'
      : RIGA ? '1.28 km of tarmac and hard packed gravel inside the Biķernieki circuit · over the circuit\'s own line, the other way · two wheels 30 cm past the line +2 S, a metre more +5 S'
      : HML ? '890 m of tarmac and gravel at the Ahvenisto circuit · over the circuit\'s own line, then the first gravel on the left · all four wheels 50 cm past an edge +2 S, a metre more +5 S'
        + ` · course redrawn from a <a href="${AHVRX_MODEL.url}" target="_blank" rel="noopener">3D model by ${AHVRX_MODEL.by}</a>, ${AHVRX_MODEL.licence}`
      : CITY === 'helsinki' ? '1.29 km round the Vantaa kart track beside the airport · from the rolling start\'s lane, the line on the start straight · all four wheels 20 cm past the white line +2 S, a metre more +5 S'
      : TAPA ? '1.42 km of clay round the autocross track at Tapa, the course of the 2023 race · from the start straight, the line after the first bend · corner cuts +2 S or +5 S'
      : RAPLA ? '377 m round the supermoto gravel loop at the Rapla kart track and over its bridge · the line on the gravel after the hairpin · corner cuts +2 S or +5 S'
      : '1.06 km of gravel and tarmac at the Audru circuit · the line on the gravel after the hook\'s hairpin · corner cuts +2 S or +5 S';
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>${CARD2[T2].name} · LAP TIMES</h2>
      <p class="small">${about}${V0 ? ` · ${V0.laps} lap${V0.laps === 1 ? '' : 's'} on the board` : ' · lap times are offline'} · only your bests are sent</p>
      ${r ? `<p class="today lr">${rec(r, T2, ic, 'LAP RECORD')}</p>` : ''}
      <div class="tablelaps"><table><thead><tr><th colspan="2">CAR</th><th>BEST EVER</th><th>BEST TODAY</th><th class="you">YOUR BEST</th></tr></thead>${rows}</table>
      ${mine || recent ? `<div class="lastlaps">${mine ? `<div class="mine"><span>YOUR LAST LAPS</span><ol>${mine}</ol></div>` : ''}${recent ? `<div class="mine recent"><span>LATEST LAPS · EVERYONE</span><ol>${recent}</ol></div>` : ''}</div>` : ''}</div>
      <div class="row"><button class="neon" data-board="close">BACK</button></div>`;
    veloTabs();
  }

  // One tab a track (Martin, 27 Nov 2026: "perhaps worth putting the results page in tabs based on track"; until then
  // Toomemägi and Majoraadi side by side, 23 Nov): the cards' order in the garage, ÜLENURME (the drag strip, with
  // ?drag=1 on a desktop) · TOOMEMÄGI · MAJORAADI, each with its record, its table of cars (the five best a car when
  // a row opens, your best with its place) and its last laps, yours and everyone's. The board opens on the track
  // picked in the garage; a tab picked stays while the page is open. Raadi's and the strip's times come from the
  // server like Toomemägi's (their parts of the board, `raadi` and `drag`); while the server cannot be reached
  // Raadi's table shows this browser's own runs.
  let tab = null;
  // (the pieces of a tab: its heading with the record, the table of cars, and the last laps, yours and everyone's)
  const headOf = (t, sub, r, track, ic) => `<h3>${TRACK_ICON[t.id]}${t.name} <small>${t.km} KM · ${t.surface}${sub ? ` · ${sub}` : ''}</small>${rec(r, track, ic)}</h3>`;
  const table = (rows, you = 'YOUR BEST') => `<table><thead><tr><th colspan="2">CAR</th><th>BEST EVER</th><th>BEST TODAY</th><th class="you">${you}</th></tr></thead>${rows}</table>`;
  const lists = (mine, recent, what) => (mine || recent ? `<div class="lastlaps">${mine ? `<div class="mine"><span>YOUR LAST ${what}</span><ol>${mine}</ol></div>` : ''}${recent ? `<div class="mine recent"><span>LATEST ${what} · EVERYONE</span><ol>${recent}</ol></div>` : ''}</div>` : '');
  const lineOf = (l, track, who, { ic, day, when }) => `<li>${ic(l)}${time(track, l)} ${who ? `<i>${escapeHtml(l.name)}</i> ` : ''}${escapeHtml(cars[l.car]?.short || l.car)} <small>${who ? day(l.at) : when(l.at)}</small></li>`;
  // the drag strip's: the ET over its distance (from the car leaving the line, as a timeslip has it), clean runs only
  function dragBody({ b, pick, day, ic, cell, when, both }) {
    const D0 = b?.drag, card = DRAG_CARDS[CITY], ownD = dragOwn(), at = { ic, day, when };
    const rows = listed(order.filter((id) => dragStripOf(CITY).limits[id]), (id) => { const [e, t] = both('drag', id, pick(D0?.allTime, id), pick(D0?.today, id)); return carRows(id, 'drag', e, t, own(ownD, id, ic, 'drag'), cell); });
    const mine = (drag.runs || []).slice(0, 5).map((l) => lineOf(l, 'drag', false, at)).join('');
    const recent = (D0?.recent || []).slice(0, 20).map((l) => lineOf(l, 'drag', true, at)).join('');
    // (the last races and practices, as the server judged them, under the runs: Martin 2 Dec 2026; asked for when
    // this tab first shows, src/race/draghist.js)
    dragHist?.load();
    const races = dragHist ? `<div class="draghist"><span>LAST DRAG RACES · WINNER FIRST</span>${dragHist.table(30, true)}</div>` : '';
    return { body: `${headOf(card, `${card.dist} ET`, least(D0?.allTime || []), 'drag', ic)}${table(rows)}${lists(mine, recent, 'RUNS')}${races}`,
      count: D0 ? card.runs(D0.laps) : 'drag times are offline' };
  }
  function renderTabs({ b, pick, day, ic, cell, when, both }) {
    const me = mp.name, R0 = b?.raadi;
    const runs = stage.runs.map((r) => ({ ...r, name: me, track: 'raadi' }));
    // (the server keeps the tyres as gravel or nothing: nothing is road tyres there)
    const net = (list) => (list || []).map((r) => ({ ...r, track: 'raadi', ty: r.ty || 'road' }));
    const today = new Date().toDateString();
    const bestOf = (list, id) => list.filter((r) => r.car === id).reduce((m, r) => (!m || r.ms < m.ms ? r : m), null);
    const [T, R] = TRACKS;
    const tabs = [...(DRAG_TAB ? [DRAG_TAB] : []), T, R, JUMP_CARD];
    if (!tabs.some((t) => t.id === tab)) tab = 'toome';
    const line = (l, track, who) => lineOf(l, track, who, { ic, day, when });
    let body = '', count = '';
    if (tab === JUMP_TRACK) {
      // the longest jump of each name, the top JUMP_TOP (worker/index.js jumpTop); the metres play its replay
      const J = mp.jumps;
      if (!J) mp.loadJumps?.();
      body = jumpBody(J, ic, day, !!onWatch);
      count = J ? `the ${JUMP_TOP} longest jumps off the ERM's roof, one a driver` : 'jumps are offline';
    } else if (tab === 'toome') {
      const rows = listed(order, (id) => { const [e, t] = both('toomemagi', id, pick(b?.allTime, id), pick(b?.today, id)); return carRows(id, 'toomemagi', e, t, own(race.laps, id, ic), cell); });
      const mine = race.laps.slice(-5).reverse().map((l) => line(l, 'toomemagi')).join('');
      const recent = (b?.recent || []).slice(0, 20).map((l) => line(l, 'toomemagi', true)).join('');
      body = `${headOf(T, 'LAP', least(b?.allTime || []), 'toomemagi', ic)}${table(rows)}${lists(mine, recent, 'LAPS')}`;
      count = b ? `${b.laps} lap${b.laps === 1 ? '' : 's'} of Toomemägi driven` : 'lap times are offline';
    } else if (tab === 'raadi') {
      const kept = runs.filter((r) => r.inp);                      // (the ones that count: see best() in raadi.js)
      const everR = R0 ? net(R0.allTime) : kept, todayR = R0 ? net(R0.today) : kept.filter((r) => new Date(r.at).toDateString() === today);
      // (the server's lists of the stage only while it can be reached: offline the table is this browser's own runs)
      const rows = listed(order, (id) => {
        const [e, t] = R0 && top?.raadi ? both('raadi', id, null, null, (r) => net([r])[0]) : [[bestOf(everR, id)].filter(Boolean), [bestOf(todayR, id)].filter(Boolean)];
        return carRows(id, 'raadi', e, t, own(kept, id, ic, 'raadi'), cell);
      });
      const mine = [...runs].sort((p, q) => (p.at < q.at ? 1 : -1)).slice(0, 5).map((l) => line(l, 'raadi')).join('');
      const recent = (R0 ? net(R0.recent) : runs).slice().sort((p, q) => (p.at < q.at ? 1 : -1)).slice(0, 20).map((l) => line(l, 'raadi', true)).join('');
      body = `${headOf(R, 'STAGE', R0 ? least(net(R0.allTime)) : null, 'raadi', ic)}${table(rows)}${lists(mine, recent, 'RUNS')}`;
      count = R0 ? `${R0.laps} run${R0.laps === 1 ? '' : 's'} of the Majoraadi stage driven` : 'stage times are offline';
    } else ({ body, count } = dragBody({ b, pick, day, ic, cell, when, both }));
    const bar = tabs.map((t) => `<button class="btab${t.id === tab ? ' on' : ''}" data-tab="${t.id}" role="tab" aria-selected="${t.id === tab}">${t.id === JUMP_TRACK ? JUMP_ICON : TRACK_ICON[t.id]}<span>${t.name}</span></button>`).join('');
    panel.innerHTML = `<button class="bclose" data-board="close" aria-label="Back">✕</button><h2>TARTU · LAP TIMES</h2>
      <div class="btabs" role="tablist">${bar}</div>
      <p class="small">${count}</p>
      <div class="boards"><div class="bcol">${body}</div></div>
      <div class="row"><button class="neon" data-board="close">BACK</button>${b ? '<a class="small dl" href="' + api('/api/laps.csv') + '" target="_blank" rel="noopener">ALL LAPS (CSV)</a>' : ''}</div>`;
  }
  // this browser's best on the strip per car, as the board's laps are
  const dragOwn = () => Object.entries(drag?.best || {}).filter(([, v]) => Number.isFinite(v?.et)).map(([car, v]) => ({ car, ms: Math.round(v.et * 1000), at: v.at, inp: v.inp }));

  function show() {
    opened.add(carNow());
    if (EVERYDAY.has(carNow())) everyOpen = true;
    tab = nearTrack?.() || picker?.picked || 'toome';     // (the track the car is at, else the one picked in the garage)
    // (with the other city's track picked in the garage: on that city's times, on that track)
    const aw = picker?.away;
    cityView = aw ? aw.city : CITY;
    if (aw) otab = aw.track;
    if (TLN_FLAG) { loadOther(cityView !== CITY ? cityView : undefined); if (cityView !== CITY) loadOtherTop(); }
    panel.classList.remove('hidden');
    render();
    mp?.refreshBoard?.();        // the live updates may have missed a lap (a dropped connection)
    loadTop();
  }
  btn.addEventListener('click', show);
  // BACK TO LAP TIMES from a replay started here (Martin 20 Dec 2026: "Put it to the same page as was last used to open
  // the replay"): hide() keeps the tab, the city and the open rows, so the board is drawn again as it was left, and the
  // scroll of it and of its lists is put back
  let place = null;
  const SCROLLS = '.tablelaps, .boards, .bcol, .lastlaps ol, .draghist';
  function keepPlace() { place = { top: panel.scrollTop, inner: [...panel.querySelectorAll(SCROLLS)].map((n) => n.scrollTop) }; }
  function reopen() {
    panel.classList.remove('hidden');
    render();
    mp?.refreshBoard?.();
    const p = place;
    if (!p) return;
    const put = () => { panel.scrollTop = p.top; panel.querySelectorAll(SCROLLS).forEach((n, i) => { if (p.inner[i]) n.scrollTop = p.inner[i]; }); };
    put(); requestAnimationFrame(put);                         // (and once more after the layout, a picture or a font later)
  }
  // (a drag race over while the strip's tab is up: its list again)
  dragHist?.watch(() => { if (!panel.classList.contains('hidden') && cityView === CITY && tab === 'drag') render(); });
  const record = (id) => {
    if (id === 'raadi') {
      // (the server's, or this browser's own best while a run of its is still on the way there)
      const own = stage.best().any, net = least(mp.board?.raadi?.allTime || []);
      const r = net && (!own || net.ms <= own.ms) ? net : own && { ...own, name: mp.name };
      return r ? { ms: r.ms, name: r.name, car: cars[r.car]?.short } : null;
    }
    if (lap2(id)) {
      // (the server's, or this browser's own best while a lap of its is still on the way there)
      const own = least(lap2(id).laps || []), net = least(mp.board?.[id]?.allTime || []);
      const r = net && (!own || net.ms <= own.ms) ? net : own && { ...own, name: mp.name };
      return r ? { ms: r.ms, name: r.name, car: cars[r.car]?.short } : null;
    }
    const r = least((id === 'drag' ? mp.board?.drag?.allTime : mp.board?.allTime) || []);
    return r ? { ms: r.ms, name: r.name, car: cars[r.car]?.short } : null;
  };
  // (the drag strip's best: this browser's quickest clean quarter mile in any car)
  const dragBest = () => { const l = Object.values(drag?.best || {}).filter((b) => Number.isFinite(b?.et)); return l.length ? { ms: Math.min(...l.map((b) => b.et)) * 1000 } : null; };
  const mine = (id) => (id === 'raadi' ? stage.best().any : id === 'drag' ? dragBest() : lap2(id) ? least(lap2(id).laps || []) : least(race.laps));
  // (Tallinn, src/city.js: its one circuit's card, with the way back to the choice of city)
  // the other city's tracks, shown in this garage too: its records from its own room, your best from this browser
  const recordOf = (city, id) => { const r = least(otherPart(id, city)?.allTime || []); return r ? { ms: r.ms, name: r.name, car: cars[r.car]?.short } : null; };
  const mineOf = (city, id) => least(otherOwn(id, city));
  // (a track's five quickest drivers, each once at their best, for the picked card's TOP 5 on a computer)
  const fiveOf = (city, id) => {
    const list = city !== CITY ? otherPart(id, city)?.allTime : id === 'raadi' ? mp.board?.raadi?.allTime : lap2(id) ? mp.board?.[id]?.allTime : id === 'drag' ? mp.board?.drag?.allTime : mp.board?.allTime;
    const seen = new Set(), out = [];
    for (const r of (list || []).slice().sort((a, b) => a.ms - b.ms)) {
      const k = (r.name || '').toLowerCase();
      if (seen.has(k)) continue;
      seen.add(k);
      out.push({ ms: r.ms, name: r.name, car: cars[r.car]?.short });
      if (out.length === 5) break;
    }
    return out;
  };
  // (everyone connected to the room, in the garage too, not away in a background tab, as the other city's count from
  // its /api/online `here`: Martin 29 Nov)
  const online = (city) => (city !== CITY ? oc[city]?.online ?? null : mp.online ? mp.present().length + (mp.stealth ? 0 : 1) : null);
  // (a city's room full: this one's from our own connection refused, the other's from its /api/online answer above)
  const full = (city) => (city !== CITY ? !!oc[city]?.full : !!mp.full);
  // (its cards looked at: its times asked for, its map's first files fetched ahead; the line under DRIVE follows)
  const onView = (city) => { if (city !== CITY) { loadOther(city); fetchAhead(city); } onAway?.(); };
  const picker = stage || !TARTU ? createTrackPicker({ after: menu.querySelector('.tag'), record, mine, onOpenBoard: show, onPick: onTrack, drag: !!drag, dragAway: (city) => !!dragAway(city), recordOf, mineOf, top: fiveOf, online, full, onView, onCities: () => loadOther(), onCount: () => askOnline(), drift: RAPLA ? () => ({ top: mp.drifts?.[0] || null, mine: Math.max(0, ...(mp.drifts || []).filter((r) => r.name.toLowerCase() === (mp.name || '').toLowerCase()).map((r) => r.pts), ...race.laps.map((l) => l.drift || 0)) }) : null }) : null;
  // (the cities' cards say how many are online in each: asked when they are the first thing shown)
  if (TLN_FLAG && picker && !new URLSearchParams(location.search).get('city')) setTimeout(() => loadOther(), 1500);
  if (!picker) createOutline({ after: menu.querySelector('.tag'), onOpen: show });
  panel.addEventListener('click', (e) => {
    if (e.target.closest('[data-board="close"]')) panel.classList.add('hidden');
    const tb = e.target.closest('[data-tab]');
    if (tb) { tab = tb.dataset.tab; render(); return; }
    const bc = e.target.closest('[data-bcity]');
    if (bc) { cityView = bc.dataset.bcity; if (cityView !== CITY) { loadOther(cityView); loadOtherTop(); } else loadTop(); render(); return; }
    const ot = e.target.closest('[data-otab]');
    if (ot) { otab = ot.dataset.otab; render(); return; }
    const rp = e.target.closest('[data-rp]');
    if (rp) { keepPlace(); const [track, car, lap, place] = rp.dataset.rp.split('|'); onWatch(track, car, +lap || 0, +place || 0, cityView); return; }
    if (e.target.closest('[data-dhrp]')) keepPlace();      // (a race of LAST DRAG RACES: its own click plays it)
    // the everyday cars' row opens or closes the group, in every table at once
    if (e.target.closest('tr.gmain')) {
      everyOpen = !everyOpen;
      for (const t of panel.querySelectorAll('tbody.grp')) t.classList.toggle('open', everyOpen);
      for (const t of panel.querySelectorAll('tbody.ing')) t.classList.toggle('shut', !everyOpen);
      return;
    }
    // a car's row opens or closes, in both circuits' tables at once
    const g = e.target.closest('tr.main')?.parentNode;
    if (!g?.dataset.car) return;
    const id = g.dataset.car;
    if (opened.has(id)) opened.delete(id); else opened.add(id);
    for (const t of panel.querySelectorAll(`tbody[data-car="${id}"]`)) t.classList.toggle('open', opened.has(id) && !t.classList.contains('nomore'));
  });
  addEventListener('keydown', (e) => { if (e.code === 'Escape' && !panel.classList.contains('hidden')) { panel.classList.add('hidden'); e.stopImmediatePropagation(); } }, true);

  return { render: () => { render(); picker?.render(); topSoon(); }, get track() { return picker?.picked || 'toome'; }, get away() { return picker?.away || null; }, online: (city) => online(city), full: (city) => full(city), askOnline: (now) => askOnline(!!now), others: () => OTHERS.map((c) => oc[c].list).filter(Boolean), follow: (id) => picker?.follow(id), card: () => picker?.render(), home: () => picker?.home(),
    // (for the garage of three countries, src/garagemap/: a track picked, whether a city has it, its record and this browser's best)
    pick: (city, id) => picker?.pick(city, id), has: (city, id) => !!picker?.has(city, id), racing: (city) => oc[city]?.racing || null, rec: (city, id) => (city === CITY ? record(id) : recordOf(city, id)), best: (city, id) => (city === CITY ? mine(id) : mineOf(city, id)), loadOthers: () => loadOther(), show, reopen, hide: () => panel.classList.add('hidden'), get open() { return !panel.classList.contains('hidden'); } };
}
