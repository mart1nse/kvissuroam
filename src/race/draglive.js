// Who is drag racing at Ülenurme now, seen from anywhere in Tartu (Martin 3 Dec 2026: "show the amount of players
// dragging at the moment ... on desktop on the right below track selection (and below the players in Majoraadi) have a
// column of ülenurme drag racing: in progress: who are currently playing or have actively clicked on rematch or who
// have finished less than 1 min ago and have not left 1 km from the finish; waiting for opponent: show if somebody is
// waiting and be able to click there"; he picked the column with each race's result in it for a minute).
//
// Nothing new is asked of the server: every page already hears the strip's pairs ('lanes': who holds which lane, on a
// run or not, kept for somebody on their way), each run's start ('go', with its drivers) and each run judged ('hist',
// the names, figures and winner), and where every car is. Worked out twice a second at most, drawn only when it
// changed: a few rows of text.
//
// IN PROGRESS: a pair on a run (RACING, or PRACTICE alone), both lanes held before the start (LINED UP), a lane kept for
// a driver on their way (REMATCH: one pressed REMATCH or took a challenge), and a run judged in the last minute while one
// of its drivers is still within 1 km of the finish line, with its result (winner first, in pink; a new strip best
// glows). A click on the row watches its first driver.
// WAITING FOR OPPONENT: a driver alone on a line, not on a run nor kept for anyone, with RACE: onto the other line of
// their pair (worker/drag.js 'in' with `to`, so the server pairs us with them and not with whoever waited longest).
//
// Desktop only (Martin 3 Dec 2026: "mobile does not need it"): a table under the MAJORAADI pill's runners on the right
// (src/style.css #draglive), the ÜLENURME pill with how many hold a lane in brackets, and the same table on the big
// map's list under the players.
// (nothing imported: the rows are worked out in node too, tools/draglive-test.mjs; the strip's mark comes from main.js)
const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const DONE_MS = 60000;          // a judged run stays in IN PROGRESS this long ...
const NEAR_M = 1000;            // ... while one of its drivers is within this of the finish line
const RUNS_KEPT = 40;
const LOOK_MS = 500;            // worked out again at most this often (and at once after a message)
const ROWS_MAX = 8;             // rows of each part on desktop and the big map (the rest: "+N MORE")
const SERIES_GAP = 30 * 60000;  // a pair's series score is told this long after their last race (src/race/dragrules.js)

const f3 = (v) => (Number.isFinite(v) ? v.toFixed(3) : '–');
const why = (s) => (s.red ? 'RED LIGHT' : s.foul ? 'OUT OF LANE' : s.dnf ? 'NO FINISH' : '');

// The rows from what the page knows (no page in it: tools/draglive-test.mjs runs it in node).
// pairs: [[{id,name,run,w}|null, ...], ...] (src/race/drag.js st.pairs); runs: the judged and running runs kept here;
// me: our id; near(id): within NEAR_M of the finish (null: cannot tell)
export function dragRows(pairs, runs, now, me, near) {
  const prog = [], wait = [];
  const busy = new Set();
  for (const p of pairs || []) {
    const h = p.filter(Boolean);
    if (!h.length) continue;
    // (s: alone for a practice run, about to begin; u: for the one they challenged, who is on the way)
    if (h.some((x) => x.run || x.s)) { prog.push({ k: h.length === 2 ? 'run' : h[0].u && !h[0].run ? 'next' : 'solo', l: h }); h.forEach((x) => busy.add(x.id)); }
    else if (h.length === 2) { prog.push({ k: h.some((x) => x.w) ? 're' : 'line', l: h }); h.forEach((x) => busy.add(x.id)); }
    else if (h[0].w) { prog.push({ k: 're', l: h }); busy.add(h[0].id); }
    else wait.push({ id: h[0].id, name: h[0].name, me: h[0].id === me, lane: p[0] ? 0 : 1 });
  }
  // runs judged in the last minute, their drivers not on the strip's next run yet, one of them still near the finish
  const done = [];
  for (const r of runs) {
    if (!r.e || now - r.doneAt > DONE_MS) continue;
    if (r.ids.some((id) => id && busy.has(id))) continue;
    const known = r.ids.filter(Boolean);
    if (known.length && !known.some((id) => near(id) !== false)) continue;
    done.push({ k: 'done', e: r.e, best: r.best, ids: r.ids, at: r.doneAt });
  }
  done.sort((a, b) => b.at - a.at);
  return { prog: [...prog, ...done], wait, n: new Set(pairs.flatMap((p) => p.filter(Boolean).map((x) => x.id))).size };
}

// place: the strip's name
export function createDragLive({ mp, finish, place: where = 'ÜLENURME', mark = '', cars = {}, onRace = null, onWatch = null, record = () => null, mine = () => null }) {
  const runs = [];                // { run, ids, names, at, e, doneAt, best }
  // The series of back-to-back races between two names (Martin 4 Dec 2026: "show the series standing as just two numbers
  // in the summary pill on the right side that everyone can see, in case there are rematches"): the room's own count,
  // `sc` in each race's 'hist' entry (dragSeries), kept by the pair's names; a race either drives with somebody else
  // ends it, as the room's count does. Lowercase names -> { [name]: wins, at }.
  const series = new Map();
  const low = (v) => String(v || '').toLowerCase();
  const pairKey = (a, b) => (a < b ? `${a}\n${b}` : `${b}\n${a}`);
  function heardSeries(e, now) {
    if (e.k !== 'd' || !e.l[0]?.name || !e.l[1]?.name) return;
    const a = low(e.l[0].name), b = low(e.l[1].name);
    for (const k of [...series.keys()]) { const [x, y] = k.split('\n'); if (x === a || x === b || y === a || y === b) series.delete(k); }
    if (Array.isArray(e.sc)) series.set(pairKey(a, b), { [a]: e.sc[0] | 0, [b]: e.sc[1] | 0, at: now });
  }
  // the two names' wins, in their order; null with no series (nothing won yet, or over)
  function scoreOf(na, nb, now) {
    const a = low(na), b = low(nb), s = a && b && series.get(pairKey(a, b));
    if (!s || now - s.at > SERIES_GAP || !(s[a] + s[b])) return null;
    return [s[a], s[b]];
  }
  let pairsOf = () => [];
  let lookAt = 0, dirty = true, rows = { prog: [], wait: [], n: 0 }, ver = 0, key = '';
  const short = (id) => (cars[id]?.short || '').toUpperCase();

  // where a driver is: within 1 km of the finish, or not (null: not on the map, cannot tell)
  function near(id) {
    if (id === mp.id) { const c = mine(); return c ? Math.hypot(c.x - finish[0], c.z - finish[1]) < NEAR_M : null; }
    const p = mp.poseOf(id);
    return p ? Math.hypot(p[0] - finish[0], p[1] - finish[1]) < NEAR_M : null;
  }

  // the server's drag words (main.js onDrag passes them on here as well)
  function message(m) {
    if (m.op === 'welcome') { runs.length = 0; dirty = true; return; }
    if (m.op === 'lanes') { dirty = true; return; }
    if (m.op === 'go' && typeof m.run === 'string' && Array.isArray(m.l)) {
      if (runs.some((r) => r.run === m.run)) return;
      const ids = m.l.slice(0, 2).map((x) => (typeof x === 'string' ? x : null));
      const names = ids.map((id) => (id ? (id === mp.id ? mp.name : mp.nameOf(id)) || '' : ''));
      runs.unshift({ run: m.run, ids, names, at: performance.now(), e: null, doneAt: 0, best: false });
      runs.length = Math.min(runs.length, RUNS_KEPT);
      return;
    }
    if (m.op === 'hist' && m.e && Array.isArray(m.e.l)) {
      const e = m.e, now = performance.now();
      const nm = e.l.map((s) => (s && typeof s.name === 'string' ? s.name : ''));
      // (the run it judged: the newest still open with these drivers in these lanes; none heard: a run of its own,
      // shown for its minute however far its drivers are)
      let r = runs.find((x) => !x.e && x.names[0] === nm[0] && x.names[1] === nm[1]);
      if (!r) { r = { run: '', ids: [null, null], names: nm, at: now, e: null, doneAt: 0, best: false }; runs.unshift(r); runs.length = Math.min(runs.length, RUNS_KEPT); }
      r.e = e; r.doneAt = now;
      heardSeries(e, now);
      // (a new strip best: the quickest clean ET of it under, or at, the board's best before it)
      const rec = record();
      const ets = e.l.filter((s) => s && s.win && !s.nc && Number.isFinite(s.et)).map((s) => s.et * 1000);
      r.best = ets.length > 0 && Number.isFinite(rec) && Math.min(...ets) <= rec + 0.5;
      dirty = true;
    }
  }

  function look(now) {
    rows = dragRows(pairsOf(), runs, now, mp.id, near);
    const k = JSON.stringify([rows.prog.map((r) => [r.k, r.e ? r.at : r.l.map((x) => x.id + x.name)]), rows.wait.map((w) => w.id + w.name + w.lane), rows.n]);
    if (k !== key) { key = k; ver++; }
  }

  // ---- the rows' HTML (desktop column, big map)
  // (Martin 3 Dec 2026: "format this more like a table": one driver a row, in columns: what it is (once for a pair),
  // the driver, the car, the time, and the gap or RACE; each race or practice its own group, a click on it watches)
  const carOf = (id) => short(id === mp.id ? mp.car : mp.carIdOf(id));
  const cell = (v, c = '') => `<td${c ? ` class="${c}"` : ''}>${v}</td>`;
  function group(cls, tag, watch, lines) {
    const w = watch ? ` data-dlw="${escapeHtml(watch.id)}" title="Watch ${escapeHtml(watch.name)}"` : '';
    return `<tbody class="${cls}"${w}>${lines.map((l, i) => `<tr${l.w ? ' class="w"' : ''}>${i === 0 ? `<td class="tg" rowspan="${lines.length}"><em>${tag}</em></td>` : ''}${cell(l.name, 'nm')}${cell(l.car, 'car')}${cell(l.sc ?? '', 'sc')}${cell(l.t, 'et')}${cell(l.x, 'x')}</tr>`).join('')}</tbody>`;
  }
  function progRow(r) {
    if (r.k === 'done') {
      const l = r.e.l.filter(Boolean).slice().sort((a, b) => (b.win || 0) - (a.win || 0));
      const solo = r.e.k === 'p' || l.length < 2;
      const tag = r.best ? 'STRIP BEST' : solo ? 'PRACTICE' : l[0].win ? 'FINISHED' : 'NO WINNER';
      const id = r.ids.find((x) => x && x !== mp.id) || '';
      const gap = !solo && l[0].win && Number.isFinite(l[0].tot) && Number.isFinite(l[1]?.tot) ? `+${(l[1].tot - l[0].tot).toFixed(3)}` : '';
      // (the series after this race, once it is a rematch: two races or more counted)
      const sc = !solo && Array.isArray(r.e.sc) && (r.e.sc[0] | 0) + (r.e.sc[1] | 0) >= 2 ? r.e.sc : null;
      return group(`done${r.best ? ' best' : ''}`, tag, id ? { id, name: l[0].name } : null, l.map((x, i) => ({
        name: escapeHtml(x.name), car: escapeHtml(short(x.car)), w: !!x.win, sc: sc ? String(sc[r.e.l.indexOf(x)] | 0) : '',
        t: x.nc ? '' : why(x) ? '' : f3(x.et),
        x: x.nc ? '<i>NOT COUNTED</i>' : why(x) ? `<i>${why(x)}</i>` : i === 1 ? gap : '' })));
    }
    const tag = r.k === 'run' ? 'RACING' : r.k === 'solo' ? 'PRACTICE' : r.k === 'next' ? 'CHALLENGE' : r.k === 'line' ? 'LINED UP' : 'REMATCH';
    const w = r.l.find((x) => x.id !== mp.id && !x.w) || r.l.find((x) => x.id !== mp.id);
    // (two drivers again after a race of theirs: the series so far)
    const sc = r.l.length === 2 ? scoreOf(r.l[0].name, r.l[1].name, performance.now()) : null;
    return group(r.k, tag, w, r.l.map((x, i) => ({ sc: sc ? String(sc[i]) : '', name: escapeHtml(x.name || '?') + (x.id === mp.id ? ' <small>(YOU)</small>' : ''), car: escapeHtml(carOf(x.id)), t: '', x: x.w ? '<i>ON THE WAY</i>' : '' })));
  }
  function waitRow(w) {
    return group(`wt${w.me ? ' me' : ''}`, w.me ? 'YOU' : 'WAITING', null, [{ name: escapeHtml(w.name || '?'), car: escapeHtml(carOf(w.id)), t: '',
      x: w.me ? '' : `<button data-dlr="${escapeHtml(w.id)}" title="Race ${escapeHtml(w.name)} on the drag strip">RACE</button>` }]);
  }
  const more = (n) => (n > 0 ? `<tbody class="more"><tr><td colspan="6">+${n} MORE</td></tr></tbody>` : '');
  const sec = (t) => `<tbody class="sec"><tr><th colspan="6">${t}</th></tr></tbody>`;
  function html(big = false) {
    const { prog, wait } = rows;
    if (!prog.length && !wait.length) return '';
    const p = prog.slice(0, ROWS_MAX).map(progRow).join('') + more(prog.length - ROWS_MAX);
    const w = wait.slice(0, ROWS_MAX).map(waitRow).join('') + more(wait.length - ROWS_MAX);
    const head = big ? `<h4 class="dl">${mark} ${where} DRAG</h4>` : `<h5>${mark} ${where} DRAG</h5>`;
    return `${head}<table class="dlt">${prog.length ? sec('IN PROGRESS') + p : ''}${wait.length ? sec('WAITING FOR OPPONENT') + w : ''}</table>`;
  }
  // the clicks, wherever the rows are (the column on the right, the big map)
  document.addEventListener('click', (ev) => {
    const t = ev.target.closest?.('[data-dlr],[data-dlw]');
    if (!t) return;
    ev.stopPropagation();
    t.blur?.();
    if (t.dataset.dlr) onRace?.(t.dataset.dlr);
    else onWatch?.(t.dataset.dlw);
  }, true);

  // ---- the desktop column, under the Majoraadi runners
  let col = null, drawn = '', shown = false;
  function place() {
    // (under the MAJORAADI pill's runners when there are any, else under the pills; read twice a second at most)
    const st = document.querySelector('#people .who.st:not(.hidden)');
    const pills = document.getElementById('trackpills');
    const r = st?.getBoundingClientRect(), pr = pills?.getBoundingClientRect();
    const top = Math.round(r && r.height ? r.bottom + 10 : pr && pr.height ? pr.bottom + 8 : 110);
    col.style.setProperty('--dlt', `${top}px`);
    document.body.style.setProperty('--dlh', shown ? `${Math.round(col.offsetHeight) + 10}px` : '0px');
  }

  return {
    message,
    set pairs(f) { pairsOf = f; },
    get rows() { return rows; },
    get ver() { return ver; },
    html,
    // the ÜLENURME pill's count: those holding a lane (ourselves too)
    get count() { return rows.n; },
    // each frame: on (the column may show: desktop, driving) or not
    update(on) {
      const now = performance.now();
      if (!dirty && now < lookAt) return;
      dirty = false; lookAt = now + LOOK_MS;
      look(now);
      const h = on ? html() : '';
      if (!col) { if (!h) return; col = document.createElement('div'); col.id = 'draglive'; document.querySelector('#hud').appendChild(col); }
      if (h !== drawn) { drawn = h; col.innerHTML = h; }
      if (!!h !== shown) { shown = !!h; col.classList.toggle('hidden', !shown); }
      place();
    },
  };
}
