// The drag strip's last races (Martin 2 Dec 2026: "for drag it would be cool to see history of last drag races in some
// expandable form in the game view, like race results for instance. And under drag lap times in lap times screen").
//
// The server judges each race of two once both runs are in, and keeps practices that got to their figures (worker/drag.js
// close, worker/index.js dragHist): the newest 30, asked for (GET /api/draghist) only when the list is first opened here
// or on LAP TIMES' ÜLENURME tab, then kept up by the 'hist' word every page gets after a race (a page that never
// opened it keeps only the newest, for its chip).
//
// In the game view, at the strip (within its 2 km) and not on its line or on a run: a chip under the race button,
// DRAG RACES · ANN WON ›, as the online race's LAST RACE chip; a click opens the list where the race results show, its
// ✕ or the chip folds it again. Each race two lines, the winner first: what drove it (inpIcon), the name, the car,
// R/T, ET and the trap speed, the loser's line with how far behind (R/T + ET) or why it lost (RED LIGHT, OUT OF LANE,
// NO FINISH). A practice is one line, marked SOLO.
import { api, apiOf } from '../city.js';
import { escapeHtml } from './race.js';
import { inpIcon } from './inpicons.js';
import { DRAG_MARK } from './trackpick.js';
import { COURSE } from './dragcourse.js';

const ASK_GAP = 20000;          // ms between asks for the list (it is kept up by 'hist' after the first)
const KEPT = 30;
const SHOW_CHIP = COURSE.short ? KEPT : 10;           // races in the game view's list (all 30 on LAP TIMES, and here on a strip that is not there)

const f3 = (v) => (Number.isFinite(v) ? v.toFixed(3) : '–');
// why a run lost, or was no run: the slip's words
const why = (s) => (s.red ? 'RED LIGHT' : s.foul ? 'OUT OF LANE' : s.nc ? 'NOT COUNTED' : s.dnf ? 'NO FINISH' : '');

// city: another city's page showing Tartu's strip on LAP TIMES (Martin 10 Dec 2026: "when i look at tartu lap times from
// pärnu garage the ülenurme is not shown"): the list asked of that city's room, again once it is a minute old (no 'hist'
// words come from a room the page is not in), and no ▶ (a replay plays only at the strip)
export function createDragHist({ cars = {}, me = () => '', onChange = null, onWatch = null, city = null }) {
  let list = null, asked = -1e9, latest = null, busy = false;
  const url = city ? apiOf(city, '/api/draghist') : api('/api/draghist');
  const name = (id) => (cars[id]?.short || id || '').toUpperCase();

  async function load(force = false) {
    if (busy || (!force && ((list && !city) || performance.now() - asked < (city ? 60000 : ASK_GAP)))) return list;
    asked = performance.now(); busy = true;
    try {
      const r = await fetch(url, { cache: 'no-store' });
      const j = r.ok ? await r.json() : null;
      if (Array.isArray(j?.list)) { list = j.list.filter(ok).slice(0, KEPT); latest = list[0] || latest; changed(); }
    } catch { /* offline */ } finally { busy = false; }
    return list;
  }
  const ok = (e) => e && typeof e === 'object' && Array.isArray(e.l) && e.l.length === 2 && e.l.some((s) => s && typeof s.name === 'string');
  // a race just judged by the server ('hist')
  function add(e) {
    if (!ok(e)) return;
    latest = e;
    if (list && !list.some((x) => x.id === e.id)) { list.unshift(e); list.length = Math.min(list.length, KEPT); }
    changed();
  }
  // its replay kept on the server ('histrp', worker/index.js dragReplayTake): the race gets its ▶
  function hasReplay(id) {
    const e = list?.find((x) => x.id === id) || (latest?.id === id ? latest : null);
    if (!e || e.rp) return;
    e.rp = 1;
    changed();
  }
  // (▶ on a race, here or on LAP TIMES: main.js watchDragHist plays it)
  if (onWatch) document.addEventListener('click', (ev) => {
    const b = ev.target.closest?.('[data-dhrp]');
    if (!b) return;
    const e = list?.find((x) => String(x.id) === b.dataset.dhrp);
    if (e?.rp) { b.blur(); onWatch(e); }
  });
  const subs = new Set(onChange ? [onChange] : []);
  function changed() { for (const f of subs) f(); }

  // ---- the rows: a table, the same for the game view and LAP TIMES (cls: the table's class; n: how many races)
  function when(at, long) {
    const d = new Date(at);
    if (!Number.isFinite(d.getTime())) return '';
    const hm = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false });
    return long || d.toDateString() !== new Date().toDateString() ? `${d.toLocaleDateString([], { day: 'numeric', month: 'short' })} ${hm}` : hm;
  }
  function table(n, long = false) {
    if (!list) return '<p class="dhnone">Loading…</p>';
    if (!list.length) return `<p class="dhnone">${city ? 'No drag races yet: pull into a lane at Ülenurme, and race whoever takes the other one.' : COURSE.none}</p>`;
    const mine = (me() || '').toLowerCase();
    let rows = '';
    for (const e of list.slice(0, n)) {
      // the winner first; a race with no winner (both out the same way) in its lanes' order, left lane first
      const l = e.l.map((s, k) => s && { ...s, lane: k }).filter(Boolean).sort((a, b) => (b.win || 0) - (a.win || 0) || b.lane - a.lane);
      const solo = e.k === 'p' || l.length < 2;
      const gap = !solo && l[0].win && Number.isFinite(l[0].tot) && Number.isFinite(l[1].tot) ? l[1].tot - l[0].tot : null;
      l.forEach((s, i) => {
        const tag = solo ? '<span class="solo">SOLO</span>' : s.win ? '<span class="won">WIN</span>' : '';
        const out = why(s);
        // (why a run lost or had no time, on any line: a race with no winner, a winner over a red light with no time
        // of its own; else the loser's gap)
        const tail = out ? `<span class="why">${out}</span>` : i === 1 && gap != null ? `+${gap.toFixed(3)}` : '';
        const cls = [i === 0 ? 'top' : '', i === 0 && !solo ? 'pr' : '', s.name.toLowerCase() === mine ? 'me' : '', s.win ? 'w' : ''].filter(Boolean).join(' ');
        // (its replay, where one was kept, Martin 3 Dec 2026: at the end of the row on LAP TIMES, first in the game view's
        // narrower list, whose right end may be cut off)
        const rp = i === 0 ? `<td class="rp" rowspan="${l.length}">${e.rp && onWatch ? `<button data-dhrp="${e.id}" title="Watch the replay" aria-label="Watch the replay">▶</button>` : ''}</td>` : '';
        rows += `<tr class="${cls}">${long ? '' : rp}${i === 0 ? `<td class="at" rowspan="${l.length}">${when(e.at, long)}</td>` : ''}<td class="tg">${tag}</td>`
          + `<td class="nm">${inpIcon(s.inp || 'kb')}${escapeHtml(s.name)}</td><td class="car">${escapeHtml(name(s.car))}</td>`
          + `<td class="rt${s.red ? ' red' : ''}">${s.rt == null ? '–' : `${s.rt < 0 ? '−' : ''}${Math.abs(s.rt).toFixed(3)}`}</td><td class="et">${f3(s.et)}</td>`
          + `<td class="vq">${Number.isFinite(s.vq) ? Math.round(s.vq) : '–'}</td><td class="gp">${tail}</td>${long ? rp : ''}</tr>`;
      });
    }
    return `<table class="dhtab"><thead><tr>${long ? '' : '<th></th>'}<th></th><th></th><th>DRIVER</th><th>CAR</th><th>R/T</th><th>ET</th><th>KM/H</th><th></th>${long ? '<th></th>' : ''}</tr></thead><tbody>${rows}</tbody></table>`;
  }

  // ---- the game view: the chip and its list
  let chip = null, box = null, open = false, shown = false, drawn = '';
  function make() {
    chip = document.createElement('button');
    chip.id = 'dhchip'; chip.className = 'hidden';
    chip.title = `The last drag races at ${COURSE.short ? 'Malmi' : 'Ülenurme'}`;
    chip.addEventListener('click', () => { chip.blur(); setOpen(!open); });
    // (top left, on one row with the race's LAST RACE chip, to its left: Martin 2 Dec 2026, it was under it; the row
    // wraps when the two do not fit side by side)
    const rchip = document.querySelector('#racebox #rchip');
    if (rchip) {
      const row = document.createElement('div');
      row.id = 'chiprow';
      rchip.before(row);
      row.append(chip, rchip);
    } else (document.querySelector('#racebox') || document.querySelector('#hud')).appendChild(chip);
    box = document.createElement('div');
    box.id = 'dhlist'; box.className = 'hidden';
    box.addEventListener('click', (e) => { if (e.target.closest('[data-dh="x"]')) setOpen(false); });
    document.querySelector('#hud').appendChild(box);
    subs.add(() => { if (shown) draw(); });
  }
  function setOpen(v) {
    open = v;
    if (open) load();
    draw();
  }
  function chipText() {
    const e = latest;
    if (!e) return `${DRAG_MARK}<span>DRAG RACES</span> ›`;
    const l = e.l.filter(Boolean), mine = (me() || '').toLowerCase(), w = l.find((s) => s.win);
    if (e.k === 'p' || l.length < 2) return `${DRAG_MARK}<span>LAST DRAG · ${escapeHtml(l[0].name.toUpperCase())} ${l[0].win ? `<em>${f3(l[0].et)}</em>` : why(l[0])}</span> ›`;
    const meIn = l.find((s) => s.name.toLowerCase() === mine);
    const what = meIn ? (meIn.win ? '<em>YOU WON</em>' : 'YOU LOST') : w ? `<em>${escapeHtml(w.name.toUpperCase())}</em> WON` : 'NO WINNER';
    return `${DRAG_MARK}<span>LAST DRAG · ${what}</span> ›`;
  }
  function draw() {
    if (!chip) return;
    const html = shown ? `${chipText()}|${open ? table(SHOW_CHIP) : ''}` : '';
    if (html === drawn) return;
    drawn = html;
    chip.classList.toggle('hidden', !shown || open);
    box.classList.toggle('hidden', !shown || !open);
    if (!shown) return;
    chip.innerHTML = chipText();
    if (open) box.innerHTML = `<div class="hd"><h3>${DRAG_MARK} LAST DRAG RACES</h3><button data-dh="x" aria-label="Fold the drag races">✕</button></div><div class="tb">${table(SHOW_CHIP)}</div><div class="ft">${COURSE.name} · ${COURSE.dist} · R/T + ET DECIDES · ${list ? `${Math.min(list.length, SHOW_CHIP)} OF THE LAST ${list.length}` : ''}</div>`;
  }

  return {
    load, add, table, hasReplay,
    get list() { return list; },
    get latest() { return latest; },
    // after the board has its own: re-drawn when the list changes
    watch(f) { subs.add(f); },
    // each frame: on (at the strip, free to look) or not; folded again whenever it goes
    update(on) {
      if (!chip) { if (!on) return; make(); }
      if (on === shown) return;
      shown = on;
      if (!on) open = false;
      draw();
    },
  };
}
