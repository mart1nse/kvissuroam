// The Pirita velodrome's timed lap (Martin, 1 Dec 2026: "lap will start when crossing the line and timing data is
// shown and leaderboard is kept"). Its rules are in src/race/velorules.js, shared with the server.
//
// The lap clock is a hotlap's (src/race/race.js): the car's own time, a gap in the driving at the wall clock's pace,
// and no more than SLOW_FREE seconds of slow motion forgiven. A lap starts at the line and the next starts as one
// ends (flying laps). On the velodrome a car is a hotlapper to the others whether its clock runs or not (main.js
// `hotlap`: they pass through it, and it fades near them), so anyone may always lap.
// Laps go to the server only when they beat this browser's best in that car of all time or of the day: a lap is
// 11 to 20 s, and the board wants the bests (the server keeps a record's replay and judges it: worker/velocheck.js).
import { fmtTime } from './race.js';
import { VELO_TRACK, onOval, where, newLap, judgeStep, crossed, lapDone, OFF_LONG, LAP_MIN_MS } from './velorules.js';

const LOCAL_KEY = 'kvissuroam.veloLaps.tallinn';
const SLOW_FREE = 2;
const NEAR = 140;              // m from the oval's middle: the panel shows (on it, or round it in the stands)

export function createVeloLap({ toast, rec = null, onLap, onEvent, bestFor, canStart = () => true }) {
  let laps = [];
  try { laps = JSON.parse(localStorage.getItem(LOCAL_KEY)) || []; } catch { laps = []; }
  if (!Array.isArray(laps)) laps = [];
  laps = laps.filter((l) => l && Number.isFinite(l.ms) && typeof l.car === 'string');

  const hud = document.querySelector('#hud');
  const panel = document.createElement('div');
  panel.id = 'velo';
  panel.className = 'hidden idle';
  panel.innerHTML = `<div class="lt"><span class="lbl">VELODROME</span><b>0:00.00</b></div>
    <div class="lb"><span class="lbl">BEST <span class="car"></span></span><b class="best"></b></div><div class="msg"></div>`;
  hud?.appendChild(panel);
  const elTime = panel.querySelector('.lt b'), elBest = panel.querySelector('.best'), elCar = panel.querySelector('.car'), elMsg = panel.querySelector('.msg');

  const st = { running: false, on: false, near: false, t0: 0, clk: 0, wall: null, carT: null, lag: 0, slow: 0, prev: null, prevT: 0, j: null, inpT: {}, msg: '', msgUntil: 0, last: null };
  const say = (t, s = 2.2) => { st.msg = t; st.msgUntil = performance.now() / 1000 + s; };

  function cancel(why, loud = true) {
    if (!st.running) return;
    st.running = false;
    rec?.cancel();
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
    const k = `${id}|${b?.ms}|${b?.name}`;
    if (k === bestKey) return;
    bestKey = k;
    elCar.textContent = short || '';
    elBest.innerHTML = b ? `${fmtTime(b.ms / 1000)}<small>${String(b.name || '').replace(/[<>&]/g, '')}</small>` : '–';
  }

  return {
    get running() { return st.running; },
    // on the velodrome (the track, the turf, the top of the banking): the others pass through this car
    get on() { return st.on; },
    get laps() { return laps; },
    get _lastTrace() { return lastTrace; },      // (the last lap's samples: tools/velo-lap-test.mjs)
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
      if (st.running && st.inpAt != null && Math.abs(car.vx) > 2) st.inpT[inp] = (st.inpT[inp] || 0) + Math.max(0, Math.min(0.1, time - st.inpAt));
      st.inpAt = time;
      if (!st.near) { if (st.running) cancel('OFF THE VELODROME'); st.prev = null; panel.classList.add('hidden'); return; }

      if (st.prev) {
        const moved = Math.hypot(x - st.prev.x, z - st.prev.z);
        if (moved > 40) { cancel('', false); st.prev = null; }
        else {
          if (st.running) {
            const ev = judgeStep(st.j, x, z, Math.max(0, time - st.prevT));
            if (ev?.cancel) cancel(ev.cancel);
            else if (ev?.pen) { say(`${ev.zone === 2 ? 'DEEP OFF' : 'OFF THE LINE'} · +${ev.pen} S`, 2.4); onEvent?.('pen', ev.pen); }
          }
          const f = crossed(st.prev.x, st.prev.z, x, z);
          if (f >= 0) {
            const tc = st.prevT + (time - st.prevT) * f;
            if (st.running && lapDone(st.j)) {
              const lapT = tc - st.t0, pen = st.j.pen, total = lapT + pen;
              if (lapT * 1000 >= LAP_MIN_MS) {
                const used = Object.entries(st.inpT).sort((p, q) => q[1] - p[1])[0]?.[0] || inp;
                const lap = { ms: Math.round(total * 1000), car: carId, carShort, at: new Date().toISOString(), inp: used, track: VELO_TRACK };
                if (pen) lap.pen = pen;
                const trace = rec?.finish(tc, time, car);
                lastTrace = trace;
                const net = bestFor?.(carId), { mine, today } = best(carId);
                const record = !net || lap.ms < net.ms;
                const own = !mine || lap.ms < mine.ms, day = !today || lap.ms < today.ms;
                laps.push(lap);
                if (laps.length > 300) laps.splice(0, laps.length - 300);
                try { localStorage.setItem(LOCAL_KEY, JSON.stringify(laps)); } catch { /* private mode */ }
                st.last = lap; bestKey = '';
                say(`${record ? 'VELODROME RECORD' : own ? 'PERSONAL BEST' : 'LAP'} ${fmtTime(total)}${pen ? ` · INCL. +${pen} S` : ''}`, 4);
                onLap?.(lap, { trace, record, send: own || day });
              }
            }
            // (no lap from the air: a Rocket's kickflip; and none while another lap or a race is on)
            if (car.rocket?.flight) { if (!st.running) say('LAND FIRST · NO LAP FROM THE AIR'); }
            else if (canStart()) {
              if (!st.running) onEvent?.('start');
              onEvent?.('lap');
              st.running = true; st.t0 = tc; st.lag = st.slow = 0; st.inpT = {}; st.j = newLap();
              rec?.begin(tc);
            }
          }
        }
      }
      st.prev = { x, z };
      st.prevT = time;
      rec?.frame(time, car);

      const show = st.on || st.running;
      panel.classList.toggle('hidden', !show);
      if (!show) return;
      panel.classList.toggle('idle', !st.running);
      elTime.textContent = st.running ? fmtTime(time - st.t0 + st.j.pen) : st.last ? fmtTime(st.last.ms / 1000) : '0:00.00';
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
