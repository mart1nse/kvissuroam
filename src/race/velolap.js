// The Pirita velodrome's timed lap (Martin, 1 Dec 2026: "lap will start when crossing the line and timing data is
// shown and leaderboard is kept"). Its rules are in src/race/velorules.js, shared with the server.
//
// The lap clock is a hotlap's (src/race/race.js): the car's own time, a gap in the driving at the wall clock's pace,
// and no more than SLOW_FREE seconds of slow motion forgiven. A lap starts at the line and the next starts as one
// ends (flying laps). On the velodrome a car is a hotlapper to the others whether its clock runs or not (main.js
// `hotlap`: they pass through it, and it fades near them), so anyone may always lap.
// Laps go to the server only when they beat this browser's best in that car of all time or of the day: a lap is
// 11 to 20 s, and the board wants the bests (the server keeps a record's replay and judges it: worker/velocheck.js).
import { splitTop } from './splitspot.js';
import { clockDue, setText } from '../settext.js';
import { fmtVelo as fmtTime } from './race.js';             // (to the thousandth: race.js fmtVelo)
import { VELO_PART_S } from './laplines.js';
import { VELO_TRACK, onOval, where, newLap, judgeStep, crossed, crossedSplit, SPLIT_KEY, lapDone, OFF_LONG, LAP_MIN_MS, SECTORS } from './velorules.js';

const LOCAL_KEY = 'kvissuroam.veloLaps.tallinn';
const SLOW_FREE = 2;
const NEAR = 140;              // m from the oval's middle: the panel shows (on it, or round it in the stands)

export function createVeloLap({ toast, rec = null, onLap, onEvent, onPart = null, onSplit = null, bestFor, refFor = null, canStart = () => true, hidden = () => false, looping = () => false }) {
  let laps = [];
  try { laps = JSON.parse(localStorage.getItem(LOCAL_KEY)) || []; } catch { laps = []; }
  if (!Array.isArray(laps)) laps = [];
  laps = laps.filter((l) => l && Number.isFinite(l.ms) && typeof l.car === 'string');

  const hud = document.querySelector('#hud');
  const panel = document.createElement('div');
  panel.id = 'velo';
  panel.className = 'hidden idle';
  panel.innerHTML = `<div class="lt"><span class="lbl">VELODROME</span><b>0:00.000</b></div>
    <div class="lb"><span class="lbl">BEST <span class="car"></span></span><b class="best"></b></div><ol class="mine"></ol><div class="msg"></div>`;
  hud?.appendChild(panel);
  const elTime = panel.querySelector('.lt b'), elBest = panel.querySelector('.best'), elCar = panel.querySelector('.car'), elMsg = panel.querySelector('.msg'), elMine = panel.querySelector('.mine');
  // the checkpoint at half the lap (velorules.js SPLIT_U), and the finish: the time and, side by side, +/- against this
  // browser's best lap in the car (ME) and the car's record (BEST), as a Pirita-Kose lap's (src/race/race.js), under the
  // panel (Martin 1 Dec 2026: "on velodrom rename half lap to checkpoint. also when lap finished show all the diffs and
  // times etc as in the end of the toomemäe timed lap")
  const split = document.createElement('div');
  split.id = 'velosplit';
  split.className = 'hidden';
  hud?.appendChild(split);
  let splitTimer = 0;
  const delta = (t, ref, lbl) => {
    if (ref == null) return '';
    const d = t - ref / 1000;
    return `<i class="${d <= 0 ? 'ahead' : 'behind'}"><em>${lbl}</em>${d <= 0 ? '−' : '+'}${Math.abs(d).toFixed(3)}</i>`;
  };
  // the laps to set it against, picked at the checkpoint (or the finish) and kept for the lap: own, this browser's best
  // in the car (its checkpoint time when it has one); rec, the car's record: its checkpoint time from the fastest lap
  // anyone drove in the car with one (the server's refs), its finish the record itself. When your best is no slower,
  // the record is yours: one figure, ME · BEST.
  function refLaps(carId) {
    const b = best(carId).mine;
    const own = b ? { ms: b.ms, cp: b.cp === SPLIT_KEY && b.splits?.length === 1 ? b.splits[0] : null } : null;
    const tp = bestFor?.(carId), r = refFor?.(carId, SPLIT_KEY);
    if (own && (!tp || b.ms <= tp.ms) && (!r || b.ms <= r.ms)) return { own, rec: own };
    const rcp = r && r.splits?.length === 1 ? r.splits[0] : null;
    return { own, rec: tp || r ? { ms: Math.min(tp?.ms ?? Infinity, r?.ms ?? Infinity), cp: rcp } : null };
  }
  // k: 'cp' at the checkpoint, 'ms' at the finish
  function showSplit(label, t, ref, k) {
    const own = ref?.own?.[k] ?? null, recT = ref?.rec?.[k] ?? null;
    const ds = ref?.own && ref.own === ref.rec ? delta(t, own, 'ME · BEST') : delta(t, own, 'ME') + delta(t, recT, 'BEST');
    onSplit?.(t, recT != null ? recT / 1000 : null, k === 'ms');   // (for those watching this car: main.js mp.lapTell)
    const r = panel.getBoundingClientRect(), top = splitTop(panel);   // (read before the write)
    split.innerHTML = `<span>${label}</span><b>${fmtTime(t)}</b>${ds}`;
    split.style.left = `${Math.round(r.left + r.width / 2)}px`;
    split.style.top = `${top}px`;
    split.classList.remove('hidden');
    clearTimeout(splitTimer);
    splitTimer = setTimeout(() => split.classList.add('hidden'), 3200);
  }
  function hideSplit() { clearTimeout(splitTimer); split.classList.add('hidden'); }

  const st = { running: false, on: false, near: false, t0: 0, clk: 0, wall: null, carT: null, lag: 0, slow: 0, prev: null, prevT: 0, j: null, inpT: {}, msg: '', msgUntil: 0, last: null };
  const say = (t, s = 2.2) => { st.msg = t; st.msgUntil = performance.now() / 1000 + s; };

  // onPart(trace, kind, car): a lap given up after VELO_PART_S seconds of it, its drive so far (src/race/laplines.js)
  function cancel(why, loud = true) {
    if (!st.running) return;
    st.running = false;
    const part = rec?.cancel(onPart ? VELO_PART_S * 10 : Infinity);     // (10 samples a second)
    if (part) onPart(part, /SHORT CUT|WRONG WAY/.test(why) ? 'cut' : /OFF/.test(why) ? 'off' : 'reset', st.lapCar);
    hideSplit();
    if (loud) { say(`${why} · LAP CANCELLED`, 2.6); onEvent?.('cancel', why); }
  }
  function best(id) {
    let mine = null, today = null;
    const day = new Date().toDateString();
    for (const l of laps) {
      if (l.car !== id) continue;
      if (!mine || l.ms < mine.ms) mine = l;
      if (new Date(l.at).toDateString() === day && (!today || l.ms < today.ms)) today = l;
    }
    return { mine, today };
  }
  let bestKey = '', lastTrace = null;
  function renderBest(id, short) {
    const net = bestFor?.(id), { mine } = best(id);
    const b = net && (!mine || net.ms <= mine.ms) ? net : mine ? { ms: mine.ms, name: 'YOU' } : null;
    const k = `${id}|${b?.ms}|${b?.name}|${mine?.ms}`;
    if (k === bestKey) return;
    bestKey = k;
    elMine.innerHTML = mine ? `<li><em>YOUR BEST</em> <b>${fmtTime(mine.ms / 1000)}</b></li>` : '';
    elCar.textContent = short || '';
    elBest.innerHTML = b ? `${fmtTime(b.ms / 1000)}<small>${String(b.name || '').replace(/[<>&]/g, '')}</small>` : '–';
  }

  return {
    get running() { return st.running; },
    // on the velodrome (the track, the turf, the top of the banking): the others pass through this car
    get on() { return st.on; },
    get laps() { return laps; },
    get _lastTrace() { return lastTrace; },
    get half() { return st.half; },              // (this lap's split, ms: tests)      // (the last lap's samples: tools/velo-lap-test.mjs)
    best,
    cancel(why = 'LAP CANCELLED') { cancel(why, false); },
    // the car was put somewhere (a jump, R, the map, the garage): the lap ends without a word
    teleported() { cancel('', false); st.prev = null; },
    refreshBest() { bestKey = ''; },
    update(car, carId, carShort, inp = 'kb') {
      const x = car.x, z = car.z;
      const [du, dv] = [x + 849.67, z + 9.96];
      st.near = Math.hypot(du, dv) < NEAR;
      st.on = st.near && onOval(x, z) && car.y > -50;
      // the lap clock (race.js)
      const wall = performance.now() / 1000;
      if (st.wall != null) {
        const ds = car.time - (st.carT ?? car.time), dw = wall - st.wall;
        const add = dw > 1 ? Math.max(dw, ds) : Math.max(0, ds);
        st.clk += add;
        if (st.running) {
          st.lag += dw - add;
          const over = st.lag - SLOW_FREE;
          if (over > st.slow) { st.clk += over - st.slow; st.slow = over; }
        }
      }
      st.wall = wall; st.carT = car.time;
      const time = st.clk;
      // (a velodrome race's penalty loop, src/race/penaltyloop.js: the lap's clock and its rules wait while the car goes
      // round, and it comes back down where it went in, st.prev. Such a lap is timed but not sent to the board: its drive
      // has the loop in it, which no lap's check would take)
      if (looping()) {
        if (st.running) { st.loopT += Math.max(0, time - st.prevT); st.looped = true; rec?.skip(Math.max(0, time - st.prevT)); }
        st.prevT = time;
        return;
      }
      if (st.running && st.inpAt != null && Math.abs(car.vx) > 2) st.inpT[inp] = (st.inpT[inp] || 0) + Math.max(0, Math.min(0.1, time - st.inpAt));
      st.inpAt = time;
      // (a lap is driven in one car: another car picked during it, in the garage or by any way the page has, voids
      // it; Martin 16 Dec 2026: "car change during hotlapping everywhere should void the lap")
      if (st.running && st.lapCar && carId !== st.lapCar) cancel('ANOTHER CAR');
      if (!st.near) { if (st.running) cancel('OFF THE VELODROME'); st.prev = null; panel.classList.add('hidden'); return; }

      if (st.prev) {
        const moved = Math.hypot(x - st.prev.x, z - st.prev.z);
        if (moved > 40) { cancel('', false); st.prev = null; }
        else {
          if (st.running) {
            // (the half way line, once a lap, after a quarter of it: a car on the back straight as the lap starts
            // from a spot there does not count it)
            if (st.half == null && st.j.secs >= SECTORS / 4) {
              const g = crossedSplit(st.prev.x, st.prev.z, x, z);
              if (g >= 0) {
                const t = st.prevT + (time - st.prevT) * g - st.t0 - st.loopT + st.j.pen;
                st.half = Math.round(t * 1000);
                st.ref ||= refLaps(carId);
                showSplit('CHECKPOINT', t, st.ref, 'cp');
              }
            }
            const ev = judgeStep(st.j, x, z, Math.max(0, time - st.prevT));
            if (ev?.cancel) cancel(ev.cancel);
            else if (ev?.pen) { say(`${ev.zone === 2 ? 'DEEP OFF' : 'OFF THE LINE'} · +${ev.pen} S`, 2.4); onEvent?.('pen', ev.pen); }
          }
          const f = crossed(st.prev.x, st.prev.z, x, z);
          if (f >= 0) {
            const tc = st.prevT + (time - st.prevT) * f;
            if (st.running && lapDone(st.j)) {
              const lapT = tc - st.t0 - st.loopT, pen = st.j.pen, total = lapT + pen;
              if (lapT * 1000 >= LAP_MIN_MS) {
                const used = Object.entries(st.inpT).sort((p, q) => q[1] - p[1])[0]?.[0] || inp;
                const lap = { ms: Math.round(total * 1000), car: carId, carShort, at: new Date().toISOString(), inp: used, track: VELO_TRACK };
                if (pen) lap.pen = pen;
                if (st.looped) lap.loop = 1;
                if (st.half > 0 && st.half < lap.ms) { lap.splits = [st.half]; lap.cp = SPLIT_KEY; }
                const trace = rec?.finish(tc, time, car);
                lastTrace = trace;
                const net = bestFor?.(carId), { mine, today } = best(carId);
                // (the record: the board's, or your own lap when it is quicker and not on the board yet)
                const top = net && (!mine || net.ms <= mine.ms) ? net : mine ? { ms: mine.ms } : null;
                const record = !top || lap.ms < top.ms;
                const own = !mine || lap.ms < mine.ms, day = !today || lap.ms < today.ms;
                showSplit('LAP', total, st.ref || refLaps(carId), 'ms');
                laps.push(lap);
                if (laps.length > 300) laps.splice(0, laps.length - 300);
                try { localStorage.setItem(LOCAL_KEY, JSON.stringify(laps)); } catch { /* private mode */ }
                st.last = lap; bestKey = '';
                const gap = !record && own && top ? ` · +${((lap.ms - top.ms) / 1000).toFixed(3)} TO RECORD` : '';
                say(`${record ? 'VELODROME RECORD' : own ? 'PERSONAL BEST' : 'LAP'} ${fmtTime(total)}${pen ? ` · INCL. +${pen} S` : ''}${gap}`, 4);
                // (prev: the record it beat; mine: your best it beat when it is not the record: the banners, racemode.js)
                onLap?.(lap, { trace, record, send: own || day, prev: top && { ms: top.ms, name: top.name }, mine: !record && own && mine ? { ms: mine.ms } : null });
              }
            }
            // (no lap from the air: a Rocket's kickflip; and none while another lap or a race is on)
            if (car.rocket?.flight) { if (!st.running) say('LAND FIRST · NO LAP FROM THE AIR'); }
            else if (canStart()) {
              if (!st.running) onEvent?.('start');
              onEvent?.('lap');
              st.running = true; st.t0 = tc; st.loopT = 0; st.looped = false; st.lag = st.slow = 0; st.inpT = {}; st.j = newLap(); st.half = null; st.ref = null;
              rec?.begin(tc); st.lapCar = carId;
            }
          }
        }
      }
      st.prev = { x, z };
      st.prevT = time;
      rec?.frame(time, car);

      const show = (st.on || st.running) && !hidden();
      panel.classList.toggle('hidden', !show);
      if (!show) return;
      panel.classList.toggle('idle', !st.running);
      if (clockDue(elTime, st.running)) setText(elTime, st.running ? fmtTime(time - st.t0 - st.loopT + st.j.pen) : st.last ? fmtTime(st.last.ms / 1000) : '0:00.000');
      renderBest(carId, carShort);
      let m = '';
      if (wall < st.msgUntil) m = st.msg;
      else if (!st.running) m = 'CROSS THE LINE TO START THE LAP';
      else if (st.j.exc) m = `OFF THE TRACK ${st.j.off.toFixed(1)} / ${OFF_LONG} S`;
      else if (st.j.pen) m = `PENALTIES +${st.j.pen} S`;
      if (elMsg.textContent !== m) elMsg.textContent = m;
    },
    // where on the oval (for tests)
    where,
  };
}
