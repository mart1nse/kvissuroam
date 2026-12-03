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
// Desktop: a column under the MAJORAADI pill's runners on the right (src/style.css #draglive), the ÜLENURME pill with
// how many hold a lane in brackets. Phones: one row over the online list ("2 RACING · 1 WAITING", a tap: RACE the
// waiter, or onto the strip). The big map's list: the same rows as the desktop's, under the players.
// (nothing imported: the rows are worked out in node too, tools/draglive-test.mjs; the strip's mark comes from main.js)
const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const DONE_MS = 60000;          // a judged run stays in IN PROGRESS this long ...
const NEAR_M = 1000;            // ... while one of its drivers is within this of the finish line
const RUNS_KEPT = 40;
const LOOK_MS = 500;            // worked out again at most this often (and at once after a message)
const ROWS_MAX = 8;             // rows of each part on desktop and the big map (the rest: "+N MORE")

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
    if (h.some((x) => x.run)) { prog.push({ k: h.length === 2 ? 'run' : 'solo', l: h }); h.forEach((x) => busy.add(x.id)); }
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

export function createDragLive({ mp, finish, mark = '', cars = {}, onRace = null, onWatch = null, onStrip = null, record = () => null, mine = () => null }) {
  const runs = [];                // { run, ids, names, at, e, doneAt, best }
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
  const nameOf = (x) => escapeHtml(x.name || '?');
  function progRow(r) {
    if (r.k === 'done') {
      const l = r.e.l.map((s, k) => s && { ...s, k }).filter(Boolean);
      const solo = r.e.k === 'p' || l.length < 2;
      l.sort((a, b) => (b.win || 0) - (a.win || 0));
      const one = (s) => `<span class="${s.win ? 'w' : ''}">${escapeHtml(s.name)} <b>${s.nc ? 'NOT COUNTED' : why(s) || f3(s.et)}</b></span>`;
      const tag = solo ? 'PRACTICE' : l[0].win ? 'WON' : 'NO WINNER';
      const id = r.ids.find((x) => x && x !== mp.id) || '';
      return `<li class="done${r.best ? ' best' : ''}"${id ? ` data-dlw="${escapeHtml(id)}" title="Watch ${escapeHtml(l[0].name)}"` : ''}><em>${r.best ? 'STRIP BEST' : tag}</em> ${one(l[0])}${l[1] ? ` <i>·</i> ${one(l[1])}` : ''}</li>`;
    }
    const tag = r.k === 'run' ? 'RACING' : r.k === 'solo' ? 'PRACTICE' : r.k === 'line' ? 'LINED UP' : 'REMATCH';
    const w = r.l.find((x) => x.id !== mp.id && !x.w) || r.l.find((x) => x.id !== mp.id);
    const names = r.l.map(nameOf).join(' <i>vs</i> ');
    return `<li class="${r.k}"${w ? ` data-dlw="${escapeHtml(w.id)}" title="Watch ${escapeHtml(w.name)}"` : ''}><em>${tag}</em> ${names}</li>`;
  }
  function waitRow(w) {
    const car = short(w.me ? mp.car : mp.carIdOf(w.id));
    return `<li class="wt${w.me ? ' me' : ''}">${nameOf(w)}${w.me ? ' <small>(YOU)</small>' : ''}${car ? ` <small>${escapeHtml(car)}</small>` : ''}${w.me ? '' : ` <button data-dlr="${escapeHtml(w.id)}" title="Race ${escapeHtml(w.name)} on the drag strip">RACE</button>`}</li>`;
  }
  const more = (n) => (n > 0 ? `<li class="more">+${n} MORE</li>` : '');
  function html(big = false) {
    const { prog, wait } = rows;
    if (!prog.length && !wait.length) return '';
    const p = prog.slice(0, ROWS_MAX).map(progRow).join('') + more(prog.length - ROWS_MAX);
    const w = wait.slice(0, ROWS_MAX).map(waitRow).join('') + more(wait.length - ROWS_MAX);
    const head = big ? `<h4 class="dl">${mark} ÜLENURME DRAG</h4>` : `<h5>${mark} ÜLENURME DRAG</h5>`;
    return `${head}${prog.length ? `<div class="sec">IN PROGRESS</div><ul>${p}</ul>` : ''}${wait.length ? `<div class="sec">WAITING FOR OPPONENT</div><ul>${w}</ul>` : ''}`;
  }
  // phones: one line, or ''
  function line() {
    const run = rows.prog.filter((r) => r.k !== 'done').reduce((n, r) => n + r.l.length, 0);
    const wt = rows.wait.filter((w) => !w.me).length;
    if (!run && !wt) return '';
    const bits = [run ? `${run} RACING` : '', wt ? `<b>${wt} WAITING</b>` : ''].filter(Boolean).join(' · ');
    return `<button data-dlgo="1" title="${wt ? 'Race the driver waiting at Ülenurme' : 'To the drag strip at Ülenurme'}">${mark}<span>${bits}</span></button>`;
  }

  // the clicks, wherever the rows are (the desktop column, the phone's line, the big map)
  document.addEventListener('click', (ev) => {
    const t = ev.target.closest?.('[data-dlr],[data-dlw],[data-dlgo]');
    if (!t) return;
    ev.stopPropagation();
    t.blur?.();
    if (t.dataset.dlr) onRace?.(t.dataset.dlr);
    else if (t.dataset.dlw) onWatch?.(t.dataset.dlw);
    else {
      const w = rows.wait.find((x) => !x.me);
      if (w) onRace?.(w.id); else onStrip?.();
    }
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
    line,
    // the ÜLENURME pill's count: those holding a lane (ourselves too)
    get count() { return rows.n; },
    // each frame: on (the column may show: desktop, driving) or not
    update(on, touch) {
      const now = performance.now();
      if (!dirty && now < lookAt) return;
      dirty = false; lookAt = now + LOOK_MS;
      look(now);
      if (touch) return;
      const h = on ? html() : '';
      if (!col) { if (!h) return; col = document.createElement('div'); col.id = 'draglive'; document.querySelector('#hud').appendChild(col); }
      if (h !== drawn) { drawn = h; col.innerHTML = h; }
      if (!!h !== shown) { shown = !!h; col.classList.toggle('hidden', !shown); }
      place();
    },
  };
}
