// The Audru drift run on the page (Martin, 7 Dec 2026; the course and the scoring: src/race/driftrules.js, the line
// itself: src/race/audrudrift.json from tools/race/audru-drift.py). Near the course the car is written down ten times a
// second, the values a lap replay keeps (src/race/replay.js), and the run's count is fed with each sample as it is
// rounded for the replay: what shows on the screen is what the server will count from the replay sent. A run starts by
// itself at the gantry's line and nothing shows until the car has slid or turned in to the link, so a lap driven past
// is left alone. At the finish the run goes to the board with its replay when it beats this name's line there.
// A few sums a frame near the course and none elsewhere; the panel and the pill are written only when they change.
import { POSE_DEC, FIELDS } from './replay.js';
import { driftCourse, driftCount, STEP, RUN_SAMPLES, COMBO_MAX } from './driftrules.js';
import { escapeHtml } from './race.js';
import { inpIcon } from './inpicons.js';
import COURSE from './audrudrift.json';

const SC = POSE_DEC.map((d) => 10 ** d);
const NEAR = 60;                 // m outside the course's box: the car is written down, and the board shows
const SHOW_AT = 0;               // course points past the start line: a run shows from there (the line is in the link's mouth: crossing it is the run)
const MIN_KEY = 'kvissuroam.driftBoardMin';
const fmt = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, ' ');
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

export const DRIFT_COURSE = COURSE;
// where a run-up starts: on the pit straight, 110 m before the gantry (150 m before the start line in the first corner),
// facing along the course
export function driftEntry(back = 150) {
  const P = COURSE.pts, i = Math.max(1, COURSE.start - Math.round(back / COURSE.step)), a = P[i - 1], b = P[i + 1];
  return { x: P[i][0], z: P[i][1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };
}

// pose(car, out): the car's values as a replay keeps them (multiplayer.js poseNow); send(run, trace, spec): to the
// board, run { score, clips }, trace { n, ms, data } as a lap replay's; toast(text, ms); mp: the board's lines
// (net(): the multiplayer object once it is there, its .drifts and their asking); onWatch(track, id): a run's replay; onAgain(): the car back to the run-up
export function createDrift({ pose = null, send = null, toast = null, net = null, cars = {}, touch = false, onWatch = null, onAgain = null }) {
  const C = driftCourse(COURSE), count = driftCount(C);
  const mp = { get drifts() { return net?.()?.drifts; }, get name() { return net?.()?.name; }, loadDrifts: () => net?.()?.loadDrifts?.(), get there() { return !!net?.(); } };
  const LINE = COURSE.pts[COURSE.start];
  let armed = false, minD = Infinity;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of COURSE.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const inBox = (x, z, m) => x > x0 - m && x < x1 + m && z > z0 - m && z < z1 + m;

  // ---- the samples: each at its exact moment, k tenths of a second (the place between the frame before and this one)
  let t = 0, next = 0, prevT = -1, px = NaN, pz = NaN, lastAt = -1, startRow = -1, spec = null, lastRun = null, shownRun = false, ended = '';
  const rows = [], spare = [], cur = new Float64Array(FIELDS), prev = new Float64Array(FIELDS);
  const drop = (k) => { for (let i = 0; i < k; i++) spare.push(rows[i]); rows.splice(0, k); if (startRow >= 0) startRow -= k; };
  function clear() { drop(rows.length); prevT = -1; lastAt = -1; startRow = -1; count.reset(); }
  function sample(car) {
    pose(car, cur);
    const pt = prevT;
    prevT = t;
    if (t < next) { prev.set(cur); return false; }
    const at = pt >= 0 && t - pt < 0.25 && next > pt ? next : t;
    const f = at === t ? 1 : (at - pt) / (t - pt);
    next = Math.max(next + STEP, t - STEP);
    const r = spare.pop() || new Int32Array(FIELDS);
    for (let k = 0; k < FIELDS; k++) {
      const v = k <= 2 || k === 6 || k === 7 ? prev[k] + (cur[k] - prev[k]) * f : k === 3 ? prev[3] + wrap(cur[3] - prev[3]) * f : cur[k];
      r[k] = Math.round(v * SC[k]);
    }
    prev.set(cur);
    // (a gap in the samples, a frame over a quarter of a second late: the run under way is no run)
    if (lastAt >= 0 && at - lastAt > 0.25) { if (count.on) ended = 'gap'; clear(); }
    lastAt = at;
    rows.push(r);
    return true;
  }
  function finish() {
    const n = rows.length - startRow;
    if (startRow < 0 || n < 20 || n > RUN_SAMPLES) return;
    const data = new Int32Array(n * FIELDS);
    for (let i = 0; i < n; i++) data.set(rows[startRow + i], i * FIELDS);
    lastRun = { score: count.score, clips: count.clips, combo: count.bestCombo, angle: count.best, t: count.t, at: performance.now() };
    if (send && count.score > 0) send({ score: count.score, clips: count.clips }, { n, ms: Math.round((n - 1) * STEP * 1000), data }, spec);
  }

  // ---- the run's pill (bottom middle: the top is the lap timer's, which the same gantry starts)
  const hud = document.createElement('div');
  hud.id = 'drifthud';
  hud.className = 'hidden';
  hud.setAttribute('aria-live', 'off');
  hud.innerHTML = '<span class="t">DRIFT</span><b class="s">0</b><span class="x">×1.0</span><span class="a">0°</span><span class="k"></span><button class="again hidden" data-again title="Back to the run-up on the pit straight">↺ AGAIN</button>';
  document.body.appendChild(hud);
  const hS = hud.querySelector('.s'), hX = hud.querySelector('.x'), hA = hud.querySelector('.a'), hK = hud.querySelector('.k'), hT = hud.querySelector('.t'), hB = hud.querySelector('.again');
  let hudOn = false, hudKey = '', flashAt = 0;
  hud.addEventListener('click', (e) => { if (e.target.closest('[data-again]')) onAgain?.(); });
  const dots = (bits) => { let s = ''; for (let k = 0; k < COURSE.clips.length; k++) s += `<i class="${bits & (1 << k) ? 'on' : ''}"></i>`; return s; };
  function drawHud(now) {
    const live = count.on && (count.score > 0 || count.i >= COURSE.start + SHOW_AT);
    const done = !live && lastRun && shownRun && now - lastRun.at < 25000;
    const on = !!(live || done);
    if (on !== hudOn) { hudOn = on; hud.classList.toggle('hidden', !on); hudKey = ''; }
    if (!on) return;
    if (live) shownRun = true;
    const s = live ? count : lastRun;
    const key = live ? `l${s.score}|${s.combo.toFixed(1)}|${Math.round(s.angle / 2)}|${s.clips}|${s.sliding ? 1 : 0}|${now < flashAt ? 1 : 0}` : `d${s.score}`;
    if (key === hudKey) return;
    hudKey = key;
    hud.classList.toggle('done', !live);
    hud.classList.toggle('slide', !!(live && s.sliding));
    hud.classList.toggle('lost', live && now < flashAt);
    hT.textContent = live ? 'DRIFT' : 'DRIFT RUN';
    hS.textContent = fmt(s.score);
    hX.textContent = live ? `×${s.combo.toFixed(1)}` : `BEST ×${s.combo.toFixed(1)}`;
    hX.classList.toggle('max', s.combo >= COMBO_MAX);
    hA.textContent = live ? `${Math.round(Math.min(s.angle, 99))}°` : `${Math.round(s.angle)}°`;
    hK.innerHTML = dots(s.clips);
    hB.classList.toggle('hidden', live || !onAgain);
  }

  // ---- the board: each name's best run, beside the course (as the TV tower terrace's, src/world/tln/towerboard.js)
  const el = document.createElement('div');
  el.id = 'driftbox';
  el.className = 'sidebox hidden';
  el.setAttribute('aria-live', 'off');
  document.body.appendChild(el);
  let shown = false, top = null, asked = false, name = '', min = false;
  try { min = localStorage.getItem(MIN_KEY) === '1'; } catch { /* private mode */ }
  const ROWS = touch ? 5 : 10;
  function render() {
    top = mp?.drifts || null;
    name = (mp?.name || '').toLowerCase();
    const list = top || [];
    const mine = list.findIndex((r) => r.name.toLowerCase() === name);
    const row = (r, i) => `<li class="${i === mine ? 'me' : ''}"><span class="p">${i + 1}</span><span class="n">${escapeHtml(r.name)}</span><span class="c">${escapeHtml(cars[r.car]?.short || r.car)}</span>${r.inp ? inpIcon(r.inp) : ''}<b class="m${onWatch ? ' rp' : ''}" data-t="${r.id}">${fmt(r.pts)}</b></li>`;
    let list10 = list.slice(0, ROWS).map(row).join('');
    if (mine >= ROWS) list10 += row(list[mine], mine);
    const hd = `<button class="hd" data-fold aria-expanded="${!min}" title="${min ? 'Open the board' : 'Fold the board'}">DRIFT RUN <small>BEST</small><i>${min ? '+' : '–'}</i>${min && mine >= 0 ? `<em>${mine + 1}. ${fmt(list[mine].pts)}</em>` : ''}</button>`;
    el.classList.toggle('min', min);
    el.innerHTML = min ? hd : `${hd}${top ? (list10 ? `<ol>${list10}</ol>` : '<p>No runs yet: slide in between the black flags!</p>') : '<p>…</p>'}`;
  }
  el.addEventListener('click', (e) => {
    if (e.target.closest('[data-fold]')) {
      min = !min;
      try { localStorage.setItem(MIN_KEY, min ? '1' : '0'); } catch { /* private mode */ }
      render();
      return;
    }
    const b = e.target.closest('[data-t]');
    if (b && onWatch) onWatch('drift', b.dataset.t);
  });
  function board(on) {
    if (on === shown) { if (on && (top !== (mp?.drifts || null) || name !== (mp?.name || '').toLowerCase())) render(); return; }
    shown = on;
    if (on) { if (!asked) { asked = true; mp?.loadDrifts?.(); } render(); }
    el.classList.toggle('hidden', !on);
  }

  return {
    course: COURSE,
    get state() { return count; },
    get last() { return lastRun; },
    get ended() { return ended; },           // how the last run ended: 'done', or why it was no run (the count's word, or 'gap': a frame over a quarter second)
    get running() { return count.on && hudOn; },
    near(car) { return inBox(car.x, car.z, NEAR); },
    // put somewhere, a race begun: no run, and the last one's pill goes
    reset() { clear(); px = pz = NaN; shownRun = false; lastRun = null; armed = false; },
    // the car was put on the run-up (DRIFT RUN, AGAIN): the key steering's help is on from there, until the run ends or the
    // car drives on past the first corner (a lap begun from the run-up gets none of it past there)
    arm() { armed = true; minD = Infinity; },
    // the drift run's steering help for keys and touch (src/cars/physics.js DRIFT_AID): during a run, and on the run-up
    get aid() { return count.on || armed; },
    // every frame after the car's physics step. free: no race, stage run or replay is on (a run counts only then)
    update(car, dt, free = true) {
      t += dt;
      const moved = Math.abs(car.x - px) + Math.abs(car.z - pz);
      px = car.x; pz = car.z;
      const near = free && pose && inBox(car.x, car.z, NEAR);
      if (!near || moved > 20) {
        if (rows.length || count.on) clear();
        if (!near) { if (hudOn) drawHud(performance.now()); board(false); return; }
      }
      board(mp.there);
      if (armed && !count.on) {
        const d = Math.hypot(car.x - LINE[0], car.z - LINE[1]);
        if (d < minD) minD = d; else if (d > minD + 25) armed = false;
      }
      if (sample(car)) {
        const r = rows[rows.length - 1], was = count.on;
        count.push(r[0] / 100, r[1] / 100, r[3] / 1000);
        if (count.on && !was) { startRow = rows.length - 2; spec = car.spec; shownRun = false; lastRun = null; }
        if (count.lost) flashAt = performance.now() + 700;
        if (count.got && toast && hudOn) toast(`CLIP ${count.got}`, 900);
        if (count.done) { ended = 'done'; armed = false; finish(); clear(); }
        else if (count.dead) { ended = count.dead; armed = false; clear(); }
        else if (!count.on) { if (rows.length > 2) drop(rows.length - 2); }
        else if (rows.length - startRow > RUN_SAMPLES) clear();
      }
      drawHud(performance.now());
    },
    renderBoard() { if (shown) render(); },
  };
}
