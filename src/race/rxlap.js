// The Audru rallycross's timed lap (Pärnu, ?audru=1; Martin 7 Dec 2026: "red is then the timing / finish line"). Its
// rules are in src/race/rxrules.js. Made from the Pirita velodrome's (src/race/velolap.js): the lap clock is a
// hotlap's, a lap starts at the line and the next starts as one ends (flying laps), a checkpoint half way, and the
// laps are kept in this browser (no board on the server yet).
import { splitTop } from './splitspot.js';
import { clockDue, setText } from '../settext.js';
import { fmtTime } from './race.js';
import { RX_PART_S } from './laplines.js';
import { dimsOf } from './raplalimits.js';
import { BACK_SAY, BACK_MAX } from './rxwheels.js';
import { createDriftHud, driftBest, bestDrift, driftSplit, driftTyres, fmtDrift, DRIFT_ROW, DRIFT_BEST } from './drifthud.js';

import { RX_TRACK, AUDRU_RX } from './rxrules.js';

const SLOW_FREE = 2;
const BRIEF_MS = 5000;       // a lap that is not kept (`brief`): its result stands this long

// The tyres a lap was driven on (Martin 10 Dec 2026: "in the rallycross lap times. add the icon of the tires used. if both
// were used, let say one was on for more than 5s then both are shown"): the kind on longest, then the other when it was
// on for more than TYRES_BOTH seconds of the lap's clock, 'road+gravel' or 'gravel+road'; else 'road' or 'gravel'.
export const TYRES_BOTH = 5;
export function tyresOf(tyT, now) {
  const r = tyT.road || 0, g = tyT.gravel || 0;
  if (!r && !g) return now === 'gravel' ? 'gravel' : 'road';
  const main = g > r ? 'gravel' : 'road', other = main === 'gravel' ? r : g;
  return other > TYRES_BOTH ? `${main}+${main === 'gravel' ? 'road' : 'gravel'}` : main;
}

// rules: the course's (rxRules of src/race/rxrules.js; Rapla's SUPERMOTO lap is src/race/smrules.js, 14 Dec 2026), with its
// names for the panel, the browser's key its laps are kept under, and own(x, z, y): is a car there on this lap's own ground
// (a course that crosses another track on a bridge: the panel is not for those driving under it)
// drift: { scene, lap, screenAt, sound }: the lap has a drift score of its own (src/race/drifthud.js createDriftHud; Vantaa's kart track)
// onStop(kind): a lap that ran has ended before the line, said or not: 'cut' (a short cut, the wrong way), 'off', 'car' or 'jump' (put somewhere else). Riga's races
// are laps of this kind, and a racer whose lap ends so is out (main.js)
// quiet(): the lap's clock runs, but nothing is said or shown of it and nobody is told: the car is on the way of another track that shares its
// line (Ahvenisto, where every clock starts at the one line and the turn taken settles which it is: src/race/ahvtracks.js)
// track: the room's name of it, where the room has another such lap (Biķernieki's speedway, src/race/speedlap.js, 'speed'). Two of these panels
// may then stand in the page under one id: each hides itself while the car is not on its own ground.
export function createRxLap({ toast, rec = null, onLap, onEvent, onPart = null, onStop = null, onSplit = null, bestFor, refFor = null, canStart = () => true, hidden = () => false, looping = () => false,
  rules = AUDRU_RX, names = { lg: 'RALLYCROSS', sm: 'RX' }, key: LOCAL_KEY = 'kvissuroam.rxLaps.parnu', own: ownGround = null, practice = false, brief = false, drift: driftOf = null, quiet = () => false, track = RX_TRACK }) {
  const { WHEELS, onCourse, where, newLap, judgeStep, crossed, crossedCp, cpSecs, CPS, SPLIT_KEY, lapDone, OFF_LONG, OFF_OUT, LAP_MIN_MS, inBox, inCorridor } = rules;
  let laps = [];
  // (practice: the laps are timed and judged, but they are this visit's alone, neither read from the browser nor kept in it,
  // and the panel says so: Tapa's autocross, src/race/tapapractice.js. And brief: not this visit's either, a finished lap's time and
  // drift score stand for BRIEF_MS and are gone, no best of them on the panel: Vantaa's kart track, src/race/vantaapractice.js)
  if (!practice) try { laps = JSON.parse(localStorage.getItem(LOCAL_KEY)) || []; } catch { laps = []; }
  if (!Array.isArray(laps)) laps = [];
  laps = laps.filter((l) => l && Number.isFinite(l.ms) && typeof l.car === 'string');

  const hud = document.querySelector('#hud');
  const panel = document.createElement('div');
  panel.id = 'rxlap';
  panel.className = `hidden idle${practice ? ' practice' : ''}`;
  panel.innerHTML = `<div class="lt"><span class="lbl"><span class="lg">${names.lg}</span><span class="sm">${names.sm}</span></span><b>0:00.00</b></div>${practice ? '<div class="pr">PRACTICE<span> · TIMES ARE NOT SAVED</span></div>' : ''}
    ${brief ? '' : '<div class="lb"><span class="lbl">BEST <span class="car"></span></span><b class="best"></b></div><ol class="mine"></ol>'}${driftOf ? (brief ? '' : DRIFT_BEST) + DRIFT_ROW : ''}<div class="msg"></div>`;
  hud?.appendChild(panel);
  const elTime = panel.querySelector('.lt b'), elBest = panel.querySelector('.best'), elCar = panel.querySelector('.car'), elMsg = panel.querySelector('.msg'), elMine = panel.querySelector('.mine');
  const drift = driftOf && rec ? createDriftHud({ ...driftOf, panel, rec }) : null;
  const drec = driftOf && !brief ? driftBest(panel.querySelector('.ldr')) : null;
  let driftTop = null, driftMe = '';
  // the checkpoints (rxrules.js crossedCp: his two yellow lines, 7 Dec 2026 23:46), and the finish: the time and, side by side, +/- against this
  // browser's best lap in the car (ME) and the car's record (BEST), as a timed lap's on a circuit (src/race/race.js),
  // under the panel (as the velodrome's, Martin 1 Dec 2026: "on velodrom rename half lap to checkpoint. also when lap finished show all the diffs and
  // times etc as in the end of the toomemäe timed lap")
  const split = document.createElement('div');
  split.id = 'rxsplit';
  split.className = 'hidden';
  hud?.appendChild(split);
  let splitTimer = 0, resultTill = 0;       // (resultTill: a brief lap's result stands until then, whatever ends the lap after it)
  const delta = (t, ref, lbl) => {
    if (ref == null) return '';
    const d = t - ref / 1000;
    return `<i class="${d <= 0 ? 'ahead' : 'behind'}"><em>${lbl}</em>${d <= 0 ? '−' : '+'}${Math.abs(d).toFixed(2)}</i>`;
  };
  // the laps to set it against, picked at the checkpoint (or the finish) and kept for the lap: own, this browser's best
  // in the car (its checkpoint time when it has one); rec, the car's record: its checkpoint time from the fastest lap
  // anyone drove in the car with one (the server's refs), its finish the record itself. When your best is no slower,
  // the record is yours: one figure, ME · BEST.
  function refLaps(carId) {
    const b = best(carId).mine;
    const own = b ? { ms: b.ms, cps: b.cp === SPLIT_KEY && b.splits?.length === CPS.length ? b.splits : null } : null;
    const tp = bestFor?.(carId), r = refFor?.(carId, SPLIT_KEY);
    if (own && (!tp || b.ms <= tp.ms) && (!r || b.ms <= r.ms)) return { own, rec: own };
    const rcp = r && r.splits?.length === CPS.length ? r.splits : null;
    return { own, rec: tp || r ? { ms: Math.min(tp?.ms ?? Infinity, r?.ms ?? Infinity), cps: rcp } : null };
  }
  // k: the checkpoint's number (0, 1), or 'ms' at the finish
  function showSplit(label, t, ref, k, ms = 3200) {
    const at = (l) => (k === 'ms' ? l?.ms : l?.cps?.[k]) ?? null;
    const own = at(ref?.own), recT = at(ref?.rec);
    const ds = ref?.own && ref.own === ref.rec ? delta(t, own, 'ME · BEST') : delta(t, own, 'ME') + delta(t, recT, 'BEST');
    if (quiet()) return;
    onSplit?.(t, recT != null ? recT / 1000 : null, k === 'ms');   // (for those watching this car: main.js mp.lapTell)
    // (and it stays in the panel's line until the next one, as a circuit's and the stage's; Martin, 29 Dec 2026: "let the split times keep up")
    if (!brief || k !== 'ms') st.split = `${label} · ${fmtTime(t)}${ds ? ` ${ds}` : ''}`;
    const r = panel.getBoundingClientRect(), top = splitTop(panel);   // (read before the write)
    split.innerHTML = `<span>${label}</span><b>${fmtTime(t)}</b>${ds}`;
    split.classList.remove('two');
    split.style.left = `${Math.round(r.left + r.width / 2)}px`;
    split.style.top = `${top}px`;
    split.classList.remove('hidden');
    clearTimeout(splitTimer);
    resultTill = brief && k === 'ms' ? performance.now() + ms : 0;
    splitTimer = setTimeout(() => split.classList.add('hidden'), ms);
  }
  function hideSplit() { clearTimeout(splitTimer); split.classList.add('hidden'); }

  const st = { running: false, on: false, near: false, t0: 0, clk: 0, wall: null, carT: null, lag: 0, slow: 0, prev: null, prevT: 0, j: null, cps: [], inpT: {}, tyT: {}, msg: '', msgUntil: 0, split: '', line: '', last: null, wi: -1, wrong: 0 };
  const say = (t, s = 2.2) => { st.msg = t; st.msgUntil = performance.now() / 1000 + s; };

  // onPart(trace, kind, car): a lap given up after RX_PART_S seconds of it, its drive so far (src/race/laplines.js LINE_RX)
  function cancel(why, loud = true) {
    if (!st.running) return;
    st.running = false; st.split = '';
    const part = rec?.cancel(onPart ? RX_PART_S * 10 : Infinity);     // (10 samples a second)
    if (part) onPart(part, /SHORT CUT|CORNER CUT|WRONG WAY/.test(why) ? 'cut' : /OFF/.test(why) ? 'off' : 'reset', st.lapCar);
    onStop?.(/SHORT CUT|CORNER CUT|WRONG WAY/.test(why) ? 'cut' : /OFF/.test(why) ? 'off' : /ANOTHER CAR/.test(why) ? 'car' : 'jump');
    if (!loud || performance.now() > resultTill) hideSplit();
    if (loud && !quiet()) { say(`${why} · LAP CANCELLED`, 2.6); onEvent?.('cancel', why); }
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
    if (brief) return;
    const net = bestFor?.(id), { mine } = best(id);
    const b = net && (!mine || net.ms <= mine.ms) ? net : mine ? { ms: mine.ms, name: practice ? 'THIS VISIT' : 'YOU' } : null;
    const k = `${id}|${b?.ms}|${b?.name}|${mine?.ms}`;
    if (k === bestKey) return;
    bestKey = k;
    elMine.innerHTML = mine && !practice ? `<li><em>YOUR BEST</em> <b>${fmtTime(mine.ms / 1000)}</b></li>` : '';
    elCar.textContent = short || '';
    elBest.innerHTML = b ? `${fmtTime(b.ms / 1000)}<small>${String(b.name || '').replace(/[<>&]/g, '')}</small>` : '–';
  }

  // the course driven the wrong way round with no lap on: metres of it, which going the right way pays back (a course judged by
  // the wheels, rxwheels.js; a lap counts its own)
  const WRONG_SAY = 25, WRONG_MAX = 40;
  function wrongWay(x, z) {
    const w = where(x, z, st.wi), n = rules.N;
    let d = st.wi < 0 ? 0 : w.i - st.wi;
    if (d > n / 2) d -= n; else if (d < -n / 2) d += n;
    st.wi = w.i;
    st.wrong = w.out < 6 ? Math.min(WRONG_MAX, Math.max(0, st.wrong - d)) : 0;
  }

  return {
    get running() { return st.running && !quiet(); },
    get counting() { return st.running; },        // (its clock runs, said or not)
    get clock() { return st.running ? st.clk - st.t0 - st.loopT + st.j.pen : 0; },
    // on the course or just beside it
    get on() { return st.on && !quiet(); },
    get laps() { return laps; },
    get _lastTrace() { return lastTrace; },
    get cps() { return st.cps; },                // (this lap's checkpoint times, ms: tests)
    get last() { return st.last; },              // (the last lap finished, a brief one's too: tests)
    best,
    cancel(why = 'LAP CANCELLED') { cancel(why, false); },
    // a word in the panel's message line (main.js: the circuit's lap given up for this one)
    note(t, s = 2.6) { say(t, s); },
    // the car was put somewhere (a jump, R, the map, the garage): the lap ends without a word
    teleported() { cancel('', false); st.prev = null; st.wi = -1; st.wrong = 0; },
    // put back a few seconds of its own way (R in a race): the lap goes on from there, neither the metres back nor the gates between counted against it
    hopped(x, z) {
      if (!st.running) return;
      st.prev = { x, z };
      st.j.i = where(x, z, -1).i;
    },
    refreshBest() { bestKey = ''; },
    // the drift board's lines and our name on it (main.js onDrifts)
    driftBoard(top, me = '') { driftTop = top || null; driftMe = me || ''; drec?.(laps, driftTop, driftMe); },
    update(car, carId, carShort, inp = 'kb') {
      const x = car.x, z = car.z;
      drift?.car(car.spec);
      st.near = inBox(x, z);
      st.on = st.near && (onCourse(x, z, st.j?.i ?? -1) || inCorridor(x, z)) && car.y > -50 && (!ownGround || ownGround(x, z, car.y));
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
      // (a penalty loop, src/race/penaltyloop.js: the lap's clock and its rules wait while the car goes
      // round, and it comes back down where it went in, st.prev. Such a lap is timed but not sent to the board: its drive
      // has the loop in it, which no lap's check would take)
      if (looping()) {
        if (st.running) { st.loopT += Math.max(0, time - st.prevT); st.looped = true; rec?.skip(Math.max(0, time - st.prevT)); }
        st.prevT = time;
        return;
      }
      if (st.running && st.inpAt != null) {
        const dtk = Math.max(0, Math.min(0.1, time - st.inpAt));
        if (Math.abs(car.vx) > 2) st.inpT[inp] = (st.inpT[inp] || 0) + dtk;
        // (and each kind of tyres' seconds on the lap's clock: the lap's tyres, tyresOf)
        const ty = car.tyres === 'gravel' ? 'gravel' : 'road';
        st.tyT[ty] = (st.tyT[ty] || 0) + dtk;
      }
      st.inpAt = time;
      // (a lap is driven in one car: another car picked during it, in the garage or by any way the page has, voids
      // it; Martin 16 Dec 2026: "car change during hotlapping everywhere should void the lap")
      if (st.running && st.lapCar && carId !== st.lapCar) cancel('ANOTHER CAR');
      if (!st.near) { if (st.running) cancel('OFF THE TRACK'); st.prev = null; panel.classList.add('hidden'); drift?.frame(car, time, false); return; }

      if (st.prev) {
        const moved = Math.hypot(x - st.prev.x, z - st.prev.z);
        if (moved > 40) { cancel('', false); st.prev = null; }
        else {
          if (st.running) {
            // (the next checkpoint, in turn, once the lap has come near it by the sectors: a lap started from a spot
            // just before one does not count it)
            const k = st.cps.length;
            if (k < CPS.length && st.j.secs >= cpSecs(k)) {
              const g = crossedCp(k, st.prev.x, st.prev.z, x, z, st.j.i);
              if (g >= 0) {
                const t = st.prevT + (time - st.prevT) * g - st.t0 - st.loopT + st.j.pen;
                st.cps.push(Math.round(t * 1000));
                st.ref ||= refLaps(carId);
                showSplit(CPS.length > 1 ? `CHECKPOINT ${k + 1}` : 'CHECKPOINT', t, st.ref, k);
              }
            }
            const ev = judgeStep(st.j, x, z, Math.max(0, time - st.prevT), car.yaw, st.dims);
            if (ev?.cancel) cancel(ev.cancel);
            else if (ev?.pen && !quiet()) { say(`${ev.limits ? 'TRACK LIMITS' : ev.cut ? 'PENALTY' : ev.zone === 2 ? 'DEEP OFF' : 'OFF THE LINE'} · +${ev.pen} S`, 2.4); onEvent?.('pen', ev.pen); }
          }
          const f = crossed(st.prev.x, st.prev.z, x, z);
          if (f >= 0) {
            const tc = st.prevT + (time - st.prevT) * f;
            if (st.running && lapDone(st.j)) {
              const lapT = tc - st.t0 - st.loopT, pen = st.j.pen, total = lapT + pen;
              if (lapT * 1000 >= LAP_MIN_MS) {
                const used = Object.entries(st.inpT).sort((p, q) => q[1] - p[1])[0]?.[0] || inp;
                const lap = { ms: Math.round(total * 1000), car: carId, carShort, at: new Date().toISOString(), inp: used, track, ty: tyresOf(st.tyT, car.tyres) };
                if (pen) lap.pen = pen;
                if (st.looped) lap.loop = 1;
                if (st.cps.length === CPS.length && st.cps.every((v, i) => v > (st.cps[i - 1] || 0)) && st.cps[st.cps.length - 1] < lap.ms) { lap.splits = st.cps.slice(); lap.cp = SPLIT_KEY; }
                const trace = rec?.finish(tc, time, car);
                lastTrace = trace;
                // (the lap's drift score, when its drive was kept; the server counts it again from the drive)
                const dpts = drift && trace ? drift.points : null;
                if (dpts != null) { lap.drift = dpts; lap.dty = driftTyres(st.tyT, car.tyres); }
                const net = bestFor?.(carId), { mine, today } = best(carId);
                // (the record: the board's, or your own lap when it is quicker and not on the board yet)
                const top = net && (!mine || net.ms <= mine.ms) ? net : mine ? { ms: mine.ms } : null;
                const record = !top || lap.ms < top.ms;
                const own = !mine || lap.ms < mine.ms, day = !today || lap.ms < today.ms;
                showSplit(practice ? 'PRACTICE LAP' : 'LAP', total, st.ref || refLaps(carId), 'ms', brief ? BRIEF_MS : undefined);
                if (dpts != null && driftSplit(split, dpts, bestDrift(laps)) && !brief) {
                  clearTimeout(splitTimer);
                  splitTimer = setTimeout(() => split.classList.add('hidden'), 10000);
                }
                if (!brief) laps.push(lap);
                if (laps.length > 300) laps.splice(0, laps.length - 300);
                if (!practice) try { localStorage.setItem(LOCAL_KEY, JSON.stringify(laps)); } catch { /* private mode */ }
                st.last = lap; bestKey = '';
                drec?.(laps, driftTop, driftMe);
                const gap = !record && own && top ? ` · +${((lap.ms - top.ms) / 1000).toFixed(2)} TO RECORD` : '';
                // (a brief lap's result is the pill's alone: the line says only the seconds that are in it)
                if (brief) say(pen ? `INCL. +${pen} S` : '', BRIEF_MS / 1000);
                else say(`${practice ? 'PRACTICE LAP' : record ? `${names.lg} RECORD` : own ? 'PERSONAL BEST' : 'LAP'} ${fmtTime(total)}${pen ? ` · INCL. +${pen} S` : ''}${dpts != null ? ` · DRIFT ${fmtDrift(dpts)}` : ''}${gap}`, 4);
                // (prev: the record it beat; mine: your best it beat when it is not the record: the banners, racemode.js)
                onLap?.(lap, { trace, record, send: own || day, prev: top && { ms: top.ms, name: top.name }, mine: !record && own && mine ? { ms: mine.ms } : null });
              }
            }
            // (no lap from the air: a Rocket's kickflip; and none in a race. An Audru circuit hotlap on gives way to it: main.js
            // cancels that one at the 'start', Martin 9 Dec 2026)
            if (car.rocket?.flight) { if (!st.running && !quiet()) say('LAND FIRST · NO LAP FROM THE AIR'); }
            else if (canStart()) {
              if (!quiet()) { if (!st.running) onEvent?.('start'); onEvent?.('lap'); }
              st.running = true; st.t0 = tc; st.loopT = 0; st.looped = false; st.lag = st.slow = 0; st.inpT = {}; st.tyT = {}; st.j = newLap(); st.cps = []; st.ref = null;
              drift?.reset(); rec?.begin(tc); st.lapCar = carId; if (WHEELS) st.dims = dimsOf(car.spec);
            }
          }
        }
      }
      st.prev = { x, z };
      st.prevT = time;
      rec?.frame(time, car);
      drift?.frame(car, time, st.running);

      const show = (st.on || st.running) && !hidden() && !quiet();
      panel.classList.toggle('hidden', !show);
      if (!show) { if (hidden()) { st.wi = -1; st.wrong = 0; } return; }       // (nothing of what is driven while it is hidden is the wrong way)
      panel.classList.toggle('idle', !st.running);
      if (clockDue(elTime, st.running)) setText(elTime, st.running ? fmtTime(time - st.t0 - st.loopT + st.j.pen) : st.last && !brief ? fmtTime(st.last.ms / 1000) : '0:00.00');
      renderBest(carId, carShort);
      if (WHEELS) { if (st.running) { st.wi = -1; st.wrong = 0; } else wrongWay(x, z); }
      let m = '';
      if (WHEELS && st.running && st.j.back >= BACK_SAY) m = `WRONG WAY ${Math.round(st.j.back)} / ${BACK_MAX} M`;       // (before all else: the lap is about to end)
      else if (wall < st.msgUntil) m = st.msg;
      else if (!st.running) m = st.wrong > WRONG_SAY ? 'WRONG WAY · TURN ROUND' : practice ? 'CROSS THE LINE TO START' : 'CROSS THE LINE TO START THE LAP';
      else if (st.j.exc) m = st.j.offIn > 0 ? `OFF THE TRACK ${st.j.offIn.toFixed(1)} / ${OFF_LONG} S` : `OFF THE TRACK ${st.j.off.toFixed(1)} / ${OFF_OUT} S`;
      else if (st.split) m = `${st.split}${st.j.pen ? ` · +${st.j.pen} S` : ''}`;
      else if (st.j.pen) m = `PENALTIES +${st.j.pen} S`;
      if (st.line !== m) { st.line = m; elMsg.innerHTML = m; }
    },
    // where on the course (for tests)
    where,
  };
}
