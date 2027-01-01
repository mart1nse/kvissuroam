// The online race (Martin, 2026-11-21): vote, TO RACE START (the countdown), the grid behind the line on Küüni, five
// red lights, one lap, results. The rules and the clock live on the server (worker/race.js); this is
// what a player sees and does, and the live order of the racers worked out from their positions.
//
// Light on purpose: a few DOM boxes whose text is only rewritten when it changes (four times a
// second at most), positions looked up ten times a second with a hint, no canvas, no 3D.
import { fmtTime, escapeHtml } from './race.js';
import { CIRCUIT_NAME, TRACK } from './circuit.js';
import { TALLINN, PARNU, RAPLA, HML, HEL, RIGA } from '../city.js';
import { KUDOS_PAIR } from '../net/kudosrules.js';
import { gridLayout, gridOf, GRID_LINE, VELO_GRID } from './grid.js';
import { VELO_RACE, at as veloAt, nearest as veloNearest, LEN as VELO_LEN } from './veloline.js';
import { newRaceJudge, raceStep, hopBack } from './veloracerules.js';
import { where as veloWhere, STRAIGHT_U } from './velorules.js';

const STEP = 100;                 // metres between the timing points the gaps are measured at
const LIST_MS = 10000;            // results shown this long, then tucked into the LAST RACE chip
const MAX_MS = 7 * 60000;
const LATE_MS = 150000;           // a late joiner may come in up to this long after the lights (worker/race.js)
const MAX_RACERS = 30;
const RACE_TRACK = TALLINN ? 'PIRITA' : PARNU ? 'AUDRU' : RAPLA ? 'RAPLA' : HML ? 'AHVENISTO' : HEL ? 'THUNDER' : RIGA ? 'BIKERNIEKI RX' : 'TOOMEMÄGI';   // the small name in the race button (the circuit's full name on the board)
const NO_LOOPS = new Map();
const STALE_MS = 3000;            // a racer not followed this long (a hidden tab, no word from their car): found afresh

const clock = (ms) => { const s = Math.max(0, Math.floor(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const OUT_TEXT = { velo: 'off the velodrome', off: 'off track', cut: 'short cut', jump: 'reset', car: 'car change', start: 'START', map: 'map drop', left: 'left', time: 'out of time', quit: 'retired', ref: 'not counted', still: 'stood still', idle: 'idle' };

// course, laps: the races' own course where that is not the city's circuit, and how many times round it; lapBox: the panel its lap clock is in
export function createRaceMode({ mp, track, cars, isTouch, toast, chime, fanfare = null, place, isDriving, halo, busy = () => false, unbusy, noRace = () => false, swapTo = () => 'w201', swapCar = null, staged = () => false, onWatch = null, watching = () => null, elsewhere = () => false, vrace = false, veloCity = false, loop = null, course = null, laps: LAPS = 1, lapBox = 'velo' }) {
  const { P, N, s: S, length: LEN } = track;
  // Tallinn's races on the Pirita velodrome (Martin 3 Dec 2026, for everyone since that afternoon; the server's race says
  // trk 'velo'; a start vote from a page with ?vrace=1 starts one alone, for trying things out): five laps, the grid on the course behind the finish line
  // (src/race/veloline.js), the order the last velodrome race's turned round, penalties served in a loop
  // (src/race/penaltyloop.js), closed after three minutes. Every page follows such a race, flag or not.
  const isVelo = () => r?.trk === 'velo';
  const RULES = { maxMs: MAX_MS, lateMs: LATE_MS, laps: LAPS }, rules = () => (isVelo() ? VELO_RACE : RULES);
  // a race of several laps of the city's own track (Riga's rallycross had three, one since 30 Dec 2026: src/race/bikrxrace.js): our laps through the line
  const manyLaps = () => isVelo() || LAPS > 1;
  let ownLaps = 0, ownPen = 0, ownFor = 0;
  const lapsDone = () => (isVelo() ? (vj && vjFor === r?.id ? vj.laps : 0) : ownFor === r?.id ? ownLaps : 0);
  const lapNow = () => Math.min(rules().laps, lapsDone() + 1);
  const RACE_NAME = course ? `${course.name.toUpperCase()} · ${LAPS} LAP${LAPS > 1 ? 'S' : ''}` : `${CIRCUIT_NAME} · 1 LAP`;
  const maxClock = () => clock(rules().maxMs);
  const trackTag = () => (isVelo() || (veloCity && !r?.on) ? 'VELODROME' : RACE_TRACK);
  // the grid: on Toomemägi Küüni carries on straight behind the corner into the start straight, so the line is on
  // that line, ~95 m before the start/finish (Martin's green line, 21 Nov), cars facing up it; on Pirita-Kose where the
  // hotlap starts (Martin 30 Nov 2026). The places: src/race/grid.js, the same for the server's look at the grid. On
  // Küüni the grid stands over towards Kaubamaja, off the row of kiosks by the park: kuuniSide)
  const G = gridOf(course || TRACK), a = G.A, ux = G.ux, uz = G.uz, nx = -uz, nz = ux;
  const gridYaw = Math.atan2(ux, -uz), side = G.side;
  const halfLen = (id) => { const s = cars[id]; return s ? s.halfLen ?? (s.wheelbase ?? 2.7) / 2 + 0.85 : null; };
  let lay = null, layFor = null;
  const layout = () => (layFor === r.racers ? lay : (layFor = r.racers, lay = isVelo() || !G.layout ? gridLayout(r.racers, r.seed, halfLen, isVelo() ? VELO_GRID : G.shape) : G.layout(r.racers, r.seed, halfLen)));
  function gridPose(x) {
    const g = layout().get(x.id);
    if (!g) return null;
    // (the velodrome's: along the course's middle line back from the finish line, round into the bend behind it)
    if (isVelo()) { const q = veloAt(VELO_LEN + g.t - GRID_LINE, g.lat); return { x: q.x, z: q.z, yaw: q.yaw }; }
    // (Rapla's: in the start straight's painted boxes and on back along the lap, src/race/grid.js raplaGrid)
    if (G.at) return G.at(g.t, g.lat);
    const t = g.t, lat = g.lat + side(g.t);
    return { x: a[0] + ux * t + nx * lat, z: a[1] + uz * t + nz * lat, yaw: gridYaw };
  }

  // how far before the start line a racer may still be on the way from the grid: 250 m, more where the grid stands
  // further back (Pirita-Kose's, at the hotlap's start 610 m before the line). Worked out when first needed.
  let gridBehind = null;
  const behind = () => {
    if (gridBehind == null && G.at) gridBehind = Math.max(250, G.depth + 120);
    if (gridBehind == null) { const n = track.nearest(a[0] + ux * GRID_LINE, a[1] + uz * GRID_LINE, -1, 80); gridBehind = Math.max(250, n.i < 0 ? 0 : LEN - S[n.i] + 120); }
    return gridBehind;
  };

  // ---- the page parts
  const hud = document.querySelector('#hud');
  const box = document.createElement('div');
  box.id = 'racebox';
  box.innerHTML = '<button id="rbtn" class="hidden"></button><div id="rsub"></div><button id="rchip" class="hidden"></button>';
  hud.appendChild(box);
  const btn = box.querySelector('#rbtn'), sub = box.querySelector('#rsub'), chip = box.querySelector('#rchip');
  const list = document.createElement('div');
  list.id = 'rlist'; list.className = 'hidden';
  hud.appendChild(list);
  const count = document.createElement('div');
  count.id = 'rcount'; count.className = 'hidden';
  count.innerHTML = `<div class="big"><span class="t1">TO RACE START</span><span class="t2"></span></div><div class="rlaps hidden"></div><div class="rcard"><div class="btns"><button data-r="join"></button><button data-r="no">✕ NOT INTERESTED${isTouch ? '' : ' <small>ESC</small>'}</button></div><div class="names"></div></div>`;
  hud.appendChild(count);
  const lights = document.createElement('div');
  lights.id = 'rlights'; lights.className = 'hidden';
  lights.innerHTML = `<div class="lamps">${'<i></i>'.repeat(5)}</div><div class="cap"></div>`;
  hud.appendChild(lights);
  // the finish splash: big, in the middle, for a few seconds after crossing the line
  const splash = document.createElement('div');
  splash.id = 'rsplash'; splash.className = 'hidden';
  hud.appendChild(splash);
  // the velodrome race's lap counter: always up from the grid to the line, top right (Martin 3 Dec 2026: "always show
  // the lap counter, make it the white with neon shadows, like the lap record etc and put it to the right corner")
  const lapc = document.createElement('div');
  lapc.id = 'vlapc'; lapc.className = 'hidden';
  hud.appendChild(lapc);
  let lapcWas = '', lapcAt = 0;
  // the gap to the car behind (Martin 3 Dec 2026: "show a small arrow with the time gap to the nearest follower on
  // desktop on the bottom middle"): how long ago we were where the next car is now, from our own trail
  const behindEl = document.createElement('div');
  behindEl.id = 'rbehind'; behindEl.className = 'hidden';
  behindEl.innerHTML = '<i></i><b></b><span></span>';
  hud.appendChild(behindEl);
  let behindWas = '';
  function setBehind(txt, name) {
    const k = txt ? `${txt}|${name}` : '';
    if (k === behindWas) return;
    behindWas = k;
    if (txt) { behindEl.children[1].textContent = txt; behindEl.children[2].textContent = name; }
    show(behindEl, !!txt);
  }
  let splashTimer = 0;
  function showSplash(html, ms, kind, sound = kind === 'rec' ? 'lapRecord' : kind === 'pb' ? '' : 'join') {
    splash.innerHTML = html;
    splash.className = kind || '';
    splash.style.animationDuration = `${ms}ms`;
    void splash.offsetWidth; splash.classList.add('go');
    document.body.classList.add('racesplash');
    clearTimeout(splashTimer); splashTimer = setTimeout(() => { splash.classList.add('hidden'); document.body.classList.remove('racesplash'); }, ms);
    // (a lap record has a chime of its own, a personal best none: Martin 1 Jan 2027, "personal best chinme is not needed"; a race's end its two notes)
    if (sound) chime?.(sound);
  }
  // the record line: the car, and by how much the old best fell (and whose it was)
  function recLine(lap, prev) {
    const car = (cars[lap.car]?.short || lap.car || '').toUpperCase();
    let gain = 'FIRST LAP IN THIS CAR';
    if (prev?.ms > lap.ms) gain = `−${((prev.ms - lap.ms) / 1000).toFixed(lap.track === 'velo' ? 3 : 2)}${prev.name && prev.name !== mp.name ? ` · BEAT ${escapeHtml(prev.name).toUpperCase()}` : ''}`;
    return { car: escapeHtml(car), gain };
  }
  // a personal best's gap to the car's record it did not beat (Martin 1 Dec 2026: "if I get a personal best then also
  // show the diff to record"): '+0.412 TO RECORD', or '' when there is no record to measure against
  function recGap(lap, rec) {
    if (!(rec?.ms > 0) || lap.ms < rec.ms) return '';
    const d = ((lap.ms - rec.ms) / 1000).toFixed(lap.track === 'velo' ? 3 : 2);
    return `+${d} TO RECORD${rec.name && rec.name !== mp.name ? ` · ${escapeHtml(rec.name).toUpperCase()}` : ''}`;
  }
  const lamps = [...lights.querySelectorAll('.lamps i')], lCap = lights.querySelector('.cap');

  let r = null;                   // the server's latest word on the race (between messages the phase follows mp.serverNow)
  let placedFor = 0, pin = null, freeFor = 0, leftAt = 0, dismissed = 0, finishedMs = null, outSent = 0, sentRf = null, sentRd = null, askQuit = 0, quitFor = 0, hidFor = 0, hidGrid = 0;
  let listUntil = 0, listOpen = false, showLast = false;
  let finAt = 0;                  // when we crossed the line (phones: the full results open 5 s later)
  const track_ = new Map();       // racer id -> { hint, prog, crossed, marks[], t }
  // each racer's place, for the tag over their car (Martin 2026-11-24: P3 instead of HOTLAP, for those racing with
  // us; 2026-11-26: for everyone else too, so a player who comes across a racer sees where they are in the race).
  // Worked out on each page from the positions it already gets, with the live order ten times a second: nothing
  // more is sent. Read by the name tags (changed only when a place changes).
  const places = new Map();
  let tick = 0, sample = 0;

  const now = () => mp.serverNow();
  const phaseOf = (t = now()) => (!r?.on ? 'idle' : t < r.tGrid ? 'count' : t < r.tGreen ? 'grid' : 'race');
  // A late joiner (Martin 2026-11-22: missed the countdown, or came along during the race) gets a start of
  // their own: g on the grid, go lights out, their race time counted from there. Others race the race's clock.
  const gridT = (x) => x?.g ?? r.tGrid, greenT = (x) => x?.go ?? r.tGreen;
  const phaseFor = (x, t = now()) => (!x ? phaseOf(t) : !r?.on ? 'idle' : t < gridT(x) ? 'count' : t < greenT(x) ? 'grid' : 'race');
  // the race can still be joined: on the grid, or up to LATE_MS after the lights (time left for a lap)
  const lateOk = (t = now()) => !!r?.on && t >= r.tGrid && t < r.tGreen + rules().lateMs && r.racers.length < MAX_RACERS;
  const me = () => r?.racers?.find((x) => x.id === mp.id) || null;
  const active = (x) => x && !x.out && x.ms == null;
  // a racer's place on the grid, from 0: those in before the countdown ran out in a random order (the race's seed),
  // a late joiner behind them by the order of joining
  // (cars first, buses behind them: src/race/grid.js)
  function gridSlot(x) {
    return layout().get(x.id)?.k ?? r.racers.length;
  }
  // (on our own grid, before our lights)
  const onGridNow = (t = now()) => { const m = me(); return !!m && active(m) && phaseFor(m, t) === 'grid'; };
  // the list on the grid (Martin 2026-11-29: the racers already in the live race list while they wait for the
  // lights), in the order they stand there, no gaps yet
  function gridRows() {
    return r.racers.filter((x) => !x.out).map((x) => ({ ...x, k: gridSlot(x), gap: '', where: 'GRID' })).sort((p, q) => p.k - q.k);
  }

  const lp = { hd: null, tb: null, ft: null, body: null, head: '', rows: [], key: '', ro: null, ask: false, top: undefined, at: 0 };   // the list's three parts (see render) and its table's rows (putRows)
  function setText(el, html) { if (el._h !== html) { el._h = html; el.innerHTML = html; } }
  function show(el, on) { el.classList.toggle('hidden', !on); }
  // (off the grid by one's own press: free at once, though the list has us until the server answers; hold)
  const leaving = () => { pin = null; leftAt = performance.now(); };
  // (in a car that does not race, noRace: a vote or a join says which car it races in instead, swapTo, the last one
  // driven before it; the server puts that car on the list and the page swaps into it on the grid. Martin 27 Nov,
  // the Tesla: "vote, then swap car")
  const send = (m) => {
    if (noRace() && m.on && (m.t === 'rv' || m.t === 'rj')) m = { ...m, sw: swapTo() };
    // (?vrace=1: a start vote that starts the race alone)
    if (vrace && m.on && m.t === 'rv') m = { ...m, trk: 'velo' };
    mp.raceSend(m);
  };
  const swapNote = () => { if (noRace()) toast(`YOU RACE IN THE ${(cars[swapTo()]?.short || '').toUpperCase()} · THIS CAR DOES NOT RACE`, 3000); };

  // ---- the one action (the button, key 1)
  function act() {
    if (!r || !mp.online || mp.stealth) return;
    const mine = me(), ph = phaseFor(mine);
    if (!mine) swapNote();
    const voteOpen = r.vote.kind !== 'none';
    // on a Raadi stage run (Martin, 2026-11-23): left out of the vote, the button only joins a race that is starting
    if (busy()) {
      if (!mine && joinable(ph)) { unbusy?.(); send({ t: 'rj', on: 1 }); dismissed = 0; }
      return;
    }
    if (ph === 'count') { send({ t: 'rj', on: mine ? 0 : 1 }); if (mine) leaving(); else leftAt = 0; dismissed = 0; return; }
    if (ph === 'grid') { if (mine) { send({ t: 'rj', on: 0 }); leaving(); } else if (lateOk()) send({ t: 'rj', on: 1 }); else openCur(!(listOpen && !showLast)); return; }
    if (ph === 'race' && !mine && lateOk() && r.vote.kind !== 'start') { send({ t: 'rj', on: 1 }); return; }
    // the last one still in, with others about: the button ends the race (no restart into a race of one)
    if (ph === 'race' && loneRacer()) { send({ t: 'rj', on: 0 }); quitFor = r.id; toast('RACE ENDED', 2000); return; }
    // (the lights just went out and the server's word on the restart vote is still on its way: it judges by the clock)
    if (ph === 'race' && !voteOpen && mine && active(mine)) { send({ t: 'rv', on: 1 }); return; }
    // not in the race that is on (RACE ON / RACE FINISHED, Martin 2026-11-24): the button shows its live standings
    if (ph === 'race' && !mine && r.vote.kind !== 'start') { openCur(!(listOpen && !showLast)); return; }
    if (voteOpen && r.vote.kind === 'restart' && !(mine && !mine.out)) return;
    if (voteOpen) {
      if (!isDriving()) return;
      // (voted, and drivers left so the votes in are enough now: pressing again starts it, START NOW)
      const voted = r.vote.ids.includes(mp.id), enough = r.vote.ids.length >= r.vote.need;
      send({ t: 'rv', on: voted && !enough ? 0 : 1 });
    }
  }
  const joinable = (ph) => ph === 'count' || (ph === 'grid' && lateOk()) || (ph === 'race' && lateOk() && r.vote.kind !== 'start');
  btn.addEventListener('click', act);
  // (finished or out of a race still running: the chip opens this race's list, not the one before, Martin 2026-11-24)
  const doneIn = (t = now()) => { const m = me(); return !!m && !active(m) && phaseFor(m, t) === 'race'; };
  // (not in it: the race that is on, live, Martin 2026-11-24, from the grid on, 2026-11-29; the last race only when none is on)
  const curOn = (t = now()) => !me() && (phaseOf(t) === 'race' || phaseOf(t) === 'grid');
  function openCur(on) {
    listOpen = on; showLast = !on; listUntil = Infinity; hidFor = 0; render();
  }
  chip.addEventListener('click', () => { if (curOn()) { openCur(true); return; } showLast = !doneIn(); listOpen = true; listUntil = Infinity; hidFor = 0; render(); });
  // phones (Martin 2026-11-24): no chip (the online list has its place), the race line's top line opens what the chip
  // did (only that line takes taps, see style.css)
  sub.addEventListener('click', () => { if (isTouch && sub.classList.contains('tap')) chip.click(); });
  // the ✕ on the live list leaves the race (alone: ends it), after a second tap to confirm;
  // otherwise it tucks the list away
  // racing and the only one still in the race (finished ones count as in), while others drive about
  const loneRacer = () => { const m = me(); return phaseFor(m) === 'race' && !!m && active(m) && finishedMs == null && r.racers.filter((x) => !x.out).length === 1 && mp.drivers().length > 0; };
  const racingNow = () => { const m = me(); return phaseFor(m) === 'race' && !!m && active(m) && finishedMs == null; };
  list.addEventListener('click', (e) => {
    // a thumbs up after a name (its own hit target, ahead of the name's click that follows the car)
    const ku = e.target.closest('[data-ku]');
    if (ku) {
      e.stopPropagation(); e.preventDefault();
      const id = ku.dataset.ku;
      if (!mp.kudos(id)) return;
      render();
      for (const b of list.querySelectorAll('[data-ku]')) if (b.dataset.ku === id) b.classList.add('sent');
      return;
    }
    // (desktop, Martin 2026-11-24: a name in the race list follows that car, as in the online list)
    const nm = e.target.closest('td.n[data-id]');
    if (nm && onWatch) { e.stopPropagation(); onWatch(nm.dataset.id); render(); return; }
    if (!e.target.closest('[data-r="x"]')) return;
    if (racingNow()) {
      if (now() < askQuit) {
        const solo = r.racers.filter(active).length <= 1;
        askQuit = 0; quitFor = r.id;
        mp.raceSend({ t: 'rj', on: 0 });
        toast(solo ? 'RACE CANCELLED' : 'LEFT THE RACE', 2000);
        listOpen = false; showLast = false; hidFor = r.id;
      } else askQuit = now() + 4000;
      render(); return;
    }
    // (tucked away on the grid: back at the lights, as the race starts)
    listOpen = false; showLast = false;
    if (onGridNow()) hidGrid = r.id; else hidFor = r?.id || 0;
    render();
  });
  // Esc while TO RACE START is up = NOT INTERESTED (Martin 2026-11-22: finish the hotlap you are on);
  // ahead of the game's own Esc (the garage)
  addEventListener('keydown', (e) => {
    if (e.code !== 'Escape' || count.classList.contains('hidden') || !r) return;
    e.preventDefault(); e.stopImmediatePropagation();
    if (me()) mp.raceSend({ t: 'rj', on: 0 });
    dismissed = r.id; render();
  }, true);
  count.addEventListener('click', (e) => {
    const k = e.target.closest('[data-r]')?.dataset.r;
    if (k === 'join') { if (!me()) { swapNote(); send({ t: 'rj', on: 1 }); } }
    else if (k === 'no') { if (me()) mp.raceSend({ t: 'rj', on: 0 }); dismissed = r?.id || 0; }
  });

  // ---- live order: each racer's distance along the lap, and when they passed each timing point
  // t: the server's clock (the marks are in it, so a gap is the real gap on the road, Martin 2026-11-23: a late
  // joiner a minute behind is a minute behind); rt: this racer's own time from their lights
  function progress(id, x, z, t, rt) {
    if (isVelo()) return progressVelo(id, x, z, t, rt);
    if (course) return progressLaps(id, x, z, t, rt);
    let p = track_.get(id);
    if (!p) track_.set(id, (p = { hint: -1, prog: null, crossed: false, first: true, marks: [], t: 0 }));
    // (not followed for a while: the tab was hidden, or no position came. Where they are now is far from where
    // they were, which would read as a jump at every look from now on: found afresh, as at a first sighting)
    else if (p.prog != null && t - p.t > STALE_MS) { p.hint = -1; p.prog = null; p.first = true; }
    const n = track.nearest(x, z, p.hint, 80);
    if (n.i < 0 || n.d > 80) return p;
    p.hint = n.d < 30 ? n.i : -1;
    const j = (n.i + 1) % N, seg = j ? S[j] - S[n.i] : LEN - S[n.i];
    const s = S[n.i] + seg * n.t;
    // (first seen well after their lights, e.g. by a late joiner: over the line long ago, unless still about the
    // grid behind it, or near the end of a lap only after two minutes)
    if (p.first) { p.first = false; p.crossed = rt > 15000 && (s < LEN - behind() || rt > 120000); }
    let prog;
    if (!p.crossed) {
      if (s < LEN / 2 && p.prog != null && p.prog > -250 && rt > 0) { p.crossed = true; prog = s; } else prog = s > LEN / 2 ? s - LEN : (p.prog ?? -100);
    } else prog = s;
    if (p.prog != null && p.crossed && (prog - p.prog > 400 || prog < p.prog - 400)) return p;     // a jump (the lap crosses itself at Jakobi)
    if (p.crossed && p.prog != null && prog > p.prog) {
      for (let k = Math.floor(Math.max(0, p.prog) / STEP) + 1; k <= Math.floor(prog / STEP); k++) {
        if (p.marks[k] == null) p.marks[k] = p.t + ((k * STEP - p.prog) / (prog - p.prog)) * (t - p.t);
      }
    }
    p.prog = prog; p.t = t;
    if (id === mp.id) trailAdd(p, prog, t);
    return p;
  }
  // The same on the velodrome: the distance along its course, laps and all (prog: m since the line at the start, < 0
  // behind it on the grid). Followed from step to step, the short way round; first seen late, as far on as the time
  // since the lights says at the pace of a lap of 16 s.
  function progressVelo(id, x, z, t, rt) {
    let p = track_.get(id);
    if (!p) track_.set(id, (p = { prog: null, s: 0, crossed: false, first: true, marks: [], t: 0 }));
    else if (p.prog != null && t - p.t > STALE_MS) { p.prog = null; p.first = true; }
    const n = veloNearest(x, z);
    if (Math.abs(n.lat) > 40) return p;
    let prog;
    if (p.prog == null) {
      const back = n.s > VELO_LEN / 2 ? n.s - VELO_LEN : n.s;
      prog = p.first && rt > 15000 ? Math.max(0, Math.floor(((rt / 16000) * VELO_LEN - n.s) / VELO_LEN + 0.5)) * VELO_LEN + n.s : back;
      p.first = false;
    } else {
      let d = n.s - p.s;
      if (d > VELO_LEN / 2) d -= VELO_LEN; else if (d < -VELO_LEN / 2) d += VELO_LEN;
      if (Math.abs(d) > 60) return p;                     // (a jump: R or a page that stood still a moment)
      prog = p.prog + d;
    }
    p.s = n.s;
    if (p.prog != null && prog > 0 && prog > p.prog) {
      for (let k = Math.floor(Math.max(0, p.prog) / STEP) + 1; k <= Math.floor(prog / STEP); k++) {
        if (p.marks[k] == null) p.marks[k] = p.t + ((k * STEP - p.prog) / (prog - p.prog)) * (t - p.t);
      }
    }
    p.crossed = prog > 0;
    p.prog = prog; p.t = t;
    if (id === mp.id) trailAdd(p, prog, t);
    return p;
  }
  // And on a course of the races' own, one lap or several (Riga's rallycross): the same, found on its line by the place before, as the lap doubles back beside
  // itself. First seen late, or not followed for a while (a hidden tab): on the lap that a quick racer's pace (LAP_PACE) says.
  const LAP_PACE = 24;                                    // m/s
  function progressLaps(id, x, z, t, rt) {
    let p = track_.get(id);
    if (!p) track_.set(id, (p = { hint: -1, prog: null, s: 0, crossed: false, marks: [], t: 0 }));
    const lost = p.prog != null && t - p.t > STALE_MS;
    if (lost) p.hint = -1;
    const n = track.nearest(x, z, p.hint, 60);
    if (n.i < 0 || n.d > 60) return p;
    const j = (n.i + 1) % N, s = S[n.i] + (j ? S[j] - S[n.i] : LEN - S[n.i]) * n.t, round = (m) => Math.max(0, Math.round((m - s) / LEN)) * LEN + s;
    let prog;
    if (p.prog == null) prog = rt > 15000 ? round(((rt - 5000) / 1000) * LAP_PACE) : s > LEN / 2 ? s - LEN : s;
    else if (lost) prog = round(p.prog + ((t - p.t) / 1000) * LAP_PACE);
    else {
      let d = s - p.s;
      if (d > LEN / 2) d -= LEN; else if (d < -LEN / 2) d += LEN;
      if (Math.abs(d) > 200) return p;                    // (a jump: R goes back over it at the next look within STALE_MS)
      prog = p.prog + d;
    }
    p.hint = n.d < 20 ? n.i : -1;
    if (p.prog != null && prog > 0 && prog > p.prog) {
      for (let k = Math.floor(Math.max(0, p.prog) / STEP) + 1; k <= Math.floor(prog / STEP); k++) {
        if (p.marks[k] == null) p.marks[k] = p.t + ((k * STEP - p.prog) / (prog - p.prog)) * (t - p.t);
      }
    }
    p.s = s; p.crossed = prog > 0; p.prog = prog; p.t = t;
    if (id === mp.id) trailAdd(p, prog, t);
    return p;
  }
  // our own way along the course, ten points a second for the last three minutes: when we were at a distance
  function trailAdd(p, prog, t) {
    const tr = (p.trail ||= []);
    if (tr.length && prog <= tr[tr.length - 1][0]) return;   // (only forward: a step back is not where we were first)
    tr.push([prog, t]);
    if (tr.length > 1800) tr.splice(0, tr.length - 1800);
  }
  function trailAt(tr, prog) {
    if (!tr || tr.length < 2 || prog < tr[0][0] || prog > tr[tr.length - 1][0]) return null;
    let lo = 0, hi = tr.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (tr[m][0] <= prog) lo = m; else hi = m; }
    const [p0, t0] = tr[lo], [p1, t1] = tr[hi];
    return t0 + ((prog - p0) / (p1 - p0 || 1)) * (t1 - t0);
  }
  // when the leader passed timing point k (server clock): their own mark, or, for a point they passed before
  // we saw them (we joined late), from their average pace since their lights
  function leadAt(lead, k) {
    const p = lead.p;
    if (!p || k <= 0) return null;
    if (p.marks[k] != null) return p.marks[k];
    if (p.prog == null || p.prog < k * STEP) return null;
    const run = p.t - greenT(lead);
    return run > 0 ? greenT(lead) + (run * k * STEP) / p.prog : null;
  }
  const gapText = (ms) => (ms < 60000 ? `+${(ms / 1000).toFixed(2)}` : `+${Math.floor(ms / 60000)}:${String(Math.floor((ms % 60000) / 1000)).padStart(2, '0')}`);
  // the racers in order: finished by time, then on the road by distance, then those out
  function standings(rs, live) {
    const rows = rs.map((x) => ({ ...x, p: live ? track_.get(x.id) : null }));
    const score = (x) => (x.ms != null ? 3e9 - x.ms : x.out ? -3e9 : (x.p?.prog ?? -1000));
    rows.sort((p, q) => score(q) - score(p));
    const lead = rows[0];
    for (const x of rows) {
      if (x.out) { x.gap = 'OUT'; x.where = OUT_TEXT[x.out] || 'out'; continue; }
      // (in a race that still runs, a checkered flag by the place of each racer through the line, Martin 2026-11-26:
      // the list tells at a glance who has finished and who is still on the lap; none in the results after the race)
      if (x.ms != null) { x.gap = x === lead ? fmtTime(x.ms / 1000) : `+${((x.ms - lead.ms) / 1000).toFixed(2)}`; x.where = x.pa ? `FINISHED · +${x.pa} S` : 'FINISHED'; x.fin = !!live; continue; }
      x.where = x.p?.prog != null ? (x.p.prog < 0 ? 'START' : manyLaps() ? `LAP ${Math.min(rules().laps, Math.floor(x.p.prog / (isVelo() ? VELO_LEN : LEN)) + 1)}/${rules().laps}` : `${(x.p.prog / 1000).toFixed(1)} KM`) : '';
      if (x === lead) { x.gap = isTouch ? '' : 'LEADER'; continue; }
      const k = x.p?.marks?.length - 1, at = leadAt(lead, k);
      // (never below zero: one who led at that mark and has just been passed is level, not -0.86 behind)
      x.gap = k > 0 && at != null && x.p.marks[k] != null ? gapText(Math.max(0, x.p.marks[k] - at)) : '';
    }
    return rows;
  }

  // a thumbs up right after a driver's name in the results (Martin 2026-11-26), the same as the one in the online
  // list (src/kudos.js): for a driver still online, never on your own row; faint for 30 s after one, and for the
  // rest of the day once KUDOS_PAIR went to them (src/net/kudosrules.js, the server holds to the same). The thumb
  // is a picture in style.css, not markup: a row is written anew whenever its gap changes.
  const kuBtn = (x) => {
    if (mp.stealth || !x.id || x.id === mp.id || mp.nameOf(x.id) == null) return '';
    const w = mp.kudosWait(x.id);
    return `<b class="ku${w > 0 ? ' wait' : ''}" data-ku="${escapeHtml(x.id)}" title="${w === Infinity ? `Thumbs up: ${KUDOS_PAIR} given today` : 'Thumbs up'}"></b>`;
  };
  // compact (the live list in a race, Martin 2026-11-21): position, name, car and gap only (no thumbs up while racing)
  // (one string a row: putRows writes again only the rows that changed)
  function rowsHtml(rows, compact) {
    let pos = 0, prevMs = null;
    return rows.map((x, i) => {
      if (!x.out && (x.ms == null || x.ms !== prevMs)) pos = i + 1;
      prevMs = x.ms;
      const carShort = cars[x.car]?.short || x.car;
      const name = `${escapeHtml(x.name)}${x.id === mp.id && !compact ? ' (you)' : ''}`;
      return `<tr class="${x.id === mp.id ? 'me' : ''}${x.out ? ' out' : ''}${x.fin ? ' fin' : ''}"><td class="p">${x.out ? '–' : pos}</td><td class="f">${x.fin ? '<i></i>' : ''}</td><td class="n"${onWatch && x.id && x.id !== mp.id ? ` data-id="${escapeHtml(x.id)}"${watching() === x.id ? ' data-on="1"' : ''}` : ''}>${compact ? name : `<span class="nm">${name}</span>${kuBtn(x)}`}</td><td class="c">${escapeHtml(carShort)}</td><td class="g">${x.gap}</td>${compact ? '' : `<td class="w">${x.where}</td>`}</tr>`;
    });
  }

  // the list scrolls inside its box (the phones' live standings over the gas pedal, Martin 2026-11-22; the results
  // everywhere) and is drawn anew whenever a gap changes, so it otherwise follows your own row. Scrolled by hand (the
  // wheel, a finger, the scroll bar dragged) it stays where it was left until 30 s after the last of it, then goes
  // back to your row (Martin 2026-11-26: it kept snapping back to him while he read the results).
  const HAND_MS = 30000;
  let handAt = -1e9, handBack = false, ownTop = -1;
  const byHand = () => {
    handAt = performance.now(); handBack = true;
    // (results shown for a while after a race: not tucked away while somebody reads them)
    if (listOpen && listUntil !== Infinity) listUntil = Math.max(listUntil, now() + HAND_MS);
  };
  const inTb = (e) => !!lp.tb && lp.tb.contains(e.target);
  for (const ev of ['touchstart', 'wheel']) list.addEventListener(ev, (e) => { if (inTb(e)) byHand(); }, { passive: true });
  // (any scroll the list did not make itself: the scroll bar dragged, a flick still running after the finger is off)
  list.addEventListener('scroll', (e) => { if (e.target !== lp.tb || lp.ask) return; lp.at = lp.tb.scrollTop; if (Math.abs(lp.at - ownTop) > 1) byHand(); }, { capture: true, passive: true });
  const handHeld = () => performance.now() - handAt < HAND_MS;
  function keepScroll(top = lp.tb.scrollTop) {
    const tb = lp.tb;
    if (tb.scrollHeight > tb.clientHeight + 1) {
      if (handHeld()) tb.scrollTop = top;
      else {
        // (your row in the middle of the box: measured against the box itself, as offsetTop counts from the panel's
        // top on desktop and put the row near the bottom)
        const meRow = tb.querySelector('tr.me');
        if (meRow) {
          const a = meRow.getBoundingClientRect(), b = tb.getBoundingClientRect();
          tb.scrollTop += a.top - b.top - tb.clientTop - (tb.clientHeight - a.height) / 2;
        } else tb.scrollTop = top;
        handBack = false;
      }
    }
    ownTop = lp.at = tb.scrollTop;
  }
  // The table: its rows are kept, only those that changed are written again, and your row is looked for again only
  // when it moved or rows came or went (27 Nov, a race of 30: the whole table was written whenever a gap changed and
  // read back at once for its scroll, which made the page lay it out there and then, 4 to 6 ms each time on a slow
  // computer. A gap changing leaves every row's height and place as it was, so the scroll needs nothing then.)
  // (And looked for only once the browser has laid the page out, before it paints: a ResizeObserver told to look again
  // answers just then, so nothing is measured in the middle of a frame; and rows that change side by side are written in one
  // go. 23 Dec 2026, thirty cars onto Rapla's grid in tools/crowd-hitch.cjs: the list's first drawing held the page for
  // 21 ms, 7 of them that measuring, and each new order of all thirty for 7.)
  const seeOwn = (top) => {
    if (!lp.ro) { keepScroll(top); return; }
    lp.ask = true; if (top !== undefined) lp.top = top;
    lp.ro.unobserve(lp.tb); lp.ro.observe(lp.tb);
  };
  const laidOut = () => {
    const ask = lp.ask, top = lp.top;
    lp.ask = false; lp.top = undefined;
    if (ask || !handHeld()) keepScroll(top);
  };
  const HEAD_ROW = '<tr class="th"><td></td><td class="f"></td><td>DRIVER</td><td>CAR</td><td>GAP</td><td class="w">WHERE</td></tr>';
  function putRows(rows, compact) {
    const tb = lp.tb, html = rowsHtml(rows, compact), head = compact ? '' : HEAD_ROW;
    let top;
    if (!lp.body || lp.body.parentNode?.parentNode !== tb || lp.head !== head) {
      top = lp.at;                                      // (kept at each scroll: asked for here, the page is laid out first)
      tb.innerHTML = `<table><tbody>${head}</tbody></table>`;
      lp.body = tb.querySelector('tbody'); lp.head = head; lp.rows = []; lp.key = '';
    }
    const body = lp.body, had = lp.rows, off = head ? 1 : 0;
    for (let i = 0, j; i < html.length; i = j) {
      j = i + 1;
      if (had[i] === html[i]) continue;
      while (j < html.length && had[j] !== html[j]) j++;
      const some = html.slice(i, j).join(''), at = body.rows[i + off];
      if (at) at.insertAdjacentHTML('beforebegin', some); else body.insertAdjacentHTML('beforeend', some);
      for (let k = Math.min(j, had.length) - i; k > 0; k--) body.rows[j + off].remove();       // (the old ones, after the new)
    }
    for (let i = had.length; i > html.length; i--) body.lastElementChild.remove();
    lp.rows = html;
    const key = `${html.length}:${rows.findIndex((x) => x.id === mp.id)}`;
    if (key !== lp.key) { lp.key = key; seeOwn(top); }
    else if (handBack && !handHeld()) seeOwn();   // (30 s after a scroll by hand, back to your row)
  }

  // ---- drawn four times a second (and at once after a click or a message)
  function render() {
    const t = now(), mine = me(), ph = phaseOf(t), mph = phaseFor(mine, t);
    show(btn, !!r && mp.shown);
    // the finish glows for everyone once the racers are away from the start (not at their first pass)
    halo?.(!!r && mp.shown && r.on && !isVelo() && ph === 'race' && t - r.tGreen > 25000);
    // (offline: the marks the lights and the list put on the page go with them. A connection lost on the grid left
    // the lap's panel hidden until the next word from the server, 29 Nov 2026)
    if (!r || !mp.shown) { show(list, false); show(count, false); show(lights, false); show(chip, false); setText(sub, ''); sub.classList.remove('tap'); document.body.classList.remove('racegrid', 'racelist', 'velorace'); show(lapc, false); lapcWas = ''; setBehind('', ''); return; }
    const v = r.vote, voted = v.ids.includes(mp.id), n = v.ids.length;
    const pips = (k, of) => `<span class="pips">${Array.from({ length: Math.min(of, 8) }, (_, i) => `<i class="${i < k ? 'on' : ''}"></i>`).join('')}</span>`;
    const key = isTouch ? 'TAP' : 'PRESS 1';
    let label, cls = '', line;
    const late = !mine && lateOk(t) && v.kind !== 'start';
    if (mph === 'count') {
      if (mine) { label = "YOU'RE IN"; cls = 'voted'; line = isTouch ? 'TAP TO LEAVE' : 'PRESS 1 TO LEAVE'; }
      else { label = 'JOIN RACE'; cls = 'lit'; line = `${r.racers.length} IN · ${key} TO JOIN`; }
    } else if (mph === 'grid') {
      if (mine) { label = isTouch ? 'ON GRID' : 'ON THE GRID'; cls = 'voted'; line = isTouch ? 'TAP TO LEAVE' : 'PRESS 1 TO LEAVE'; }
      else if (late) { label = 'JOIN RACE'; cls = 'lit'; line = `${r.racers.length} ON THE GRID · ${key} TO JOIN`; }
      else { label = 'RACE ON'; cls = 'dim'; line = `${r.racers.length} ON THE GRID`; }
    } else if (late) {
      // (the race is on: join with a start of your own from the grid, your time from your lights)
      label = 'JOIN RACE'; cls = 'lit';
      line = `${r.racers.filter(active).length} RACING · ${clock(t - r.tGreen)} / ${maxClock()} · ${key} TO JOIN`;
    } else if (mph === 'race' && loneRacer()) {
      label = 'END RACE'; cls = '';
      line = `LAST ONE IN THE RACE · ${key} TO END`;
    } else if (v.kind === 'restart' && mine && !mine.out) {
      label = 'RESTART'; cls = voted ? 'pink on' : 'pink';
      line = `${pips(n, v.need)}<b>${n} / ${v.need}</b> ${isTouch ? 'RACERS' : `RACER VOTES TO RESTART${voted ? ' · YOU VOTED' : ''}`}`;
      if (voted && n >= v.need) { label = 'RESTART NOW'; cls = 'pink'; line = `${pips(n, v.need)}<b>${n} / ${v.need}</b> ${key} TO RESTART`; }
    } else if (v.kind === 'start') {
      // (enough votes only because drivers left: nothing starts by itself, the voters confirm it)
      if (voted && n >= v.need) { label = 'START NOW'; cls = 'lit'; line = `${pips(n, v.need)}<b>${n} / ${v.need}</b> VOTES · ${key} TO START`; }
      else if (voted) { label = 'VOTED'; cls = 'voted'; line = `${pips(n, v.need)}<b>${n} / ${v.need}</b> VOTES${isTouch ? '' : ' · PRESS 1 TO TAKE BACK'}`; }
      else if (n) { label = 'VOTE START'; cls = 'lit'; line = `${pips(n, v.need)}<b>${n} / ${v.need}</b> VOTES${isTouch ? '' : ' · PRESS 1 TO RACE'}`; }
      else { label = 'START RACE'; line = `${pips(0, v.need)}<b>0 / ${v.need}</b> VOTES${isTouch ? '' : ' TO START · PRESS 1'}`; }
      if (ph === 'race' && !isTouch) line += ' · RACE STILL ON';
      // drivers on the map the server does not count: a page from before race mode (it cannot vote
      // until it is reloaded)
      // (nor one on a stage run: the server leaves them out of the vote, and every such player read as an old page)
      const old = mp.drivers().filter((d) => !staged(d.id)).length + (mp.counted ? 1 : 0) - v.of;
      if (old > 0) line += isTouch ? ` · ${old} OLD PAGE${old > 1 ? 'S' : ''}` : ` · ${old} ON AN OLD PAGE`;
    } else {
      label = 'RACE ON'; cls = 'dim';
      const on = r.racers.filter(active).length;
      line = `${on} RACING · ${clock(t - r.tGreen)} / ${maxClock()}`;
      // the winner is over the line (Martin 2026-11-24): finished, the rest still on their lap until 7:00
      const win = r.racers.filter((x) => x.ms != null).sort((p, q) => p.ms - q.ms)[0];
      if (win) {
        label = 'RACE FINISHED'; cls = 'dim long';
        line = `${isTouch ? '' : `${escapeHtml(win.name).toUpperCase()} WON · `}${on ? `${on} STILL ON THE LAP · ${clock(t - r.tGreen)} / ${maxClock()}` : 'ALL THROUGH'}`;
      }
    }
    // ?off=100 (Martin 2026-11-22): never in the vote pool or a race; the button only tells what the others do
    // on a Raadi stage run: nothing but a small JOIN while a race starts or can still be joined
    const away = busy() && !mine;
    if (away) { label = ph === 'count' ? 'RACE STARTING' : 'RACE ON'; cls = ph === 'count' && !isTouch ? 'lit long' : 'lit'; line = `${r.racers.length} IN · JOIN?`; }
    if (mp.stealth) {
      label = 'HIDDEN'; cls = 'dim';
      line = ph === 'count' || ph === 'grid' ? `${r.racers.length} ON THE GRID` : ph === 'race' ? `${r.racers.filter(active).length} RACING · ${clock(t - r.tGreen)} / ${maxClock()}`
        : `<b>${n} / ${v.need}</b> VOTES`;
      line += isTouch ? '' : ' · NOT IN THE VOTE';
    }
    // a car that does not race (one with thrusters, Martin 26 Nov): the button works, and says which car it races in
    if (noRace() && !mine && !mp.stealth && !isTouch) line += ` · IN THE ${(cars[swapTo()]?.short || '').toUpperCase()}`;
    const lab = isTouch ? label.replace(' ', '<br>') : label;
    // the track the race is on, small under the words (Martin 30 Nov: players switch between Tartu and Tallinn)
    if (btn._h !== lab + cls + trackTag()) { btn._h = lab + cls + trackTag(); btn.innerHTML = `<span>${lab}</span><small class="rtrack">${trackTag()}</small>`; btn.className = cls; }
    btn.classList.toggle('away', away);
    show(btn, !away || joinable(ph));
    const subLine = away && !joinable(ph) ? '' : line;

    // TO RACE START (the countdown)
    const cnt = ph === 'count' && dismissed !== r.id && !mp.stealth && !(busy() && !mine);
    show(count, cnt);
    if (cnt) {
      setText(count.querySelector('.t2'), String(Math.max(1, Math.ceil((r.tGrid - t) / 1000))));
      // (how long a race it is, already before it starts: Martin 3 Dec 2026, "already show somewhere that its 5 laps")
      const rl = count.querySelector('.rlaps');
      setText(rl, isVelo() ? `PIRITA VELODROME · ${VELO_RACE.laps} LAPS` : LAPS > 1 ? RACE_NAME : '');
      show(rl, manyLaps());
      setText(count.querySelector('.names'), r.racers.map((x) => `<span class="${x.id === mp.id ? 'me' : ''}">${escapeHtml(x.name)}${x.id === mp.id ? ' (you)' : ''}</span>`).join('') + (mine ? '' : '<span class="wait">+ you?</span>'));
      const j = count.querySelector('[data-r="join"]');
      setText(j, mine ? "<span>✓ YOU'RE IN</span>" : '<span>JOIN RACE</span>');
      j.className = mine ? 'in' : 'go';
    }

    // the lights, for racers on the grid
    const lit = mine && (mph === 'grid' || (mph === 'race' && t - greenT(mine) < 1500));
    show(lights, !!lit);
    document.body.classList.toggle('racegrid', !!lit);
    if (lit) {
      // (one light a second from five seconds on the grid; all five stay lit through the random hold, then out)
      // (a late joiner into a race that is on, Martin 2026-11-24: one red lamp from landing on the grid, then go)
      const one = !!mine.go;
      const e = t - gridT(mine), n5 = mph === 'race' ? 0 : one ? 1 : Math.max(0, Math.min(5, Math.floor((e - 5000) / 1000) + 1));
      lights.classList.toggle('one', one);
      lamps.forEach((l, i) => l.classList.toggle('on', i < n5));
      // (a late joiner, Martin 2026-11-23: told it is the race that is on, not a new one starting)
      const wait = mine.go ? (isTouch ? 'JOINING · WAIT FOR LIGHTS OUT' : 'JOINING THE RACE · WAIT FOR LIGHTS OUT') : 'WAIT FOR LIGHTS OUT';
      const laps = manyLaps() && mph !== 'race' ? `${rules().laps} LAPS · ` : '';
      setText(lCap, mph === 'race' ? 'GO!' : laps + (n5 ? wait : `LIGHTS IN ${Math.max(1, Math.ceil((5000 - e) / 1000))}`));
      lights.classList.toggle('go', mph === 'race');
    }

    // the list: live during the race for racers, results after; on the grid already, in the grid's order
    const onGrid = !!mine && active(mine) && mph === 'grid';
    const live = (mph === 'race' || onGrid) && mine;
    // still racing: the live order, never an older race's results (Martin 2026-11-22: a LAST RACE list opened
    // before the vote stayed up through his race)
    if (live && active(mine) && finishedMs == null) showLast = false;
    if (live && !listOpen && finishedMs == null && !showLast && hidFor !== r.id && !(onGrid && hidGrid === r.id)) { listOpen = true; listUntil = Infinity; }
    if (listOpen && t > listUntil) { listOpen = false; showLast = false; }
    let rows = null, head = '', foot = '', compact = false, chipTag = '';
    if (listOpen && live && !showLast) {
      // (a late joiner waits for their lights in a race that is on: its live order, themselves at the back)
      rows = onGrid && ph === 'grid' ? gridRows() : standings(r.racers, true);
      const myRow = rows.findIndex((x) => x.id === mp.id);
      const done = r.racers.filter((x) => x.ms != null).length;
      // (phones, Martin 2026-11-24: the small live list until 5 s after crossing the line, then the full results)
      compact = (finishedMs == null && active(mine)) || (isTouch && finishedMs != null && t < finAt + 5000);
      // (the velodrome: the lap we are on, and penalty seconds still owed)
      const vl = manyLaps() && compact && !(onGrid && ph === 'grid') ? ` <small class="vlap">L${lapNow()}/${rules().laps}${loop?.owed ? ` · +${loop.owed}S` : ''}</small>` : '';
      head = compact ? `<span class="pos"><b class="dot">●</b> P${myRow + 1}<small> / ${rows.length}</small>${vl}</span><em class="rt">${onGrid && ph === 'grid' ? 'ON GRID' : fmtTime((finishedMs ?? Math.max(0, t - r.tGreen)) / 1000)}</em>` : '<h3><i class="flag"></i> RACE RESULTS</h3>';
      foot = compact ? '' : `${done} OF ${r.racers.length} FINISHED · RACE CLOCK ${clock(t - r.tGreen)} / ${maxClock()}`;
    } else if (listOpen && !showLast && !mine && (ph === 'race' || ph === 'grid')) {
      // (a race you are not in: its live standings; on the grid, the grid)
      rows = ph === 'grid' ? gridRows() : standings(r.racers, true);
      const done = r.racers.filter((x) => x.ms != null).length;
      head = '<h3><i class="flag"></i> LIVE RACE</h3>';
      foot = ph === 'grid' ? `${r.racers.length} ON THE GRID · WAITING FOR THE LIGHTS` : `${done} OF ${r.racers.length} FINISHED · RACE CLOCK ${clock(t - r.tGreen)} / ${maxClock()}`;
    } else if (listOpen && r.last) {
      rows = standings(r.last.racers, false);
      head = '<h3><i class="flag"></i> RACE RESULTS</h3>';
      foot = `${r.last.trk === 'velo' ? `PIRITA VELODROME · ${VELO_RACE.laps} LAPS` : RACE_NAME} · ${new Date(r.last.at).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false })}`;
    }
    // (gone to a stage run or the drag strip, out of the race or never in it: the list waits in its chip. It stayed
    // open over the Majoraadi line for a racer who left by the MAJORAADI button, 29 Nov 2026)
    if (rows && elsewhere() && !(live && active(mine) && finishedMs == null)) rows = null;
    // (the lap counter: in a velodrome race of ours, on the grid and racing, until through the line)
    const lc = manyLaps() && !!mine && active(mine) && (mph === 'grid' || mph === 'race') && finishedMs == null
      ? `<span class="ln"><span class="w">LAP</span><b>${lapNow()}</b><span class="of">/${rules().laps}</span></span>${loop?.owed ? `<span class="pen">+${loop.owed} S</span>` : ''}`
      : '';
    if (lc !== lapcWas) { lapcWas = lc; if (lc) lapc.innerHTML = lc; show(lapc, !!lc); document.body.classList.toggle('velorace', !!lc); }
    // (desktop, Martin 3 Dec 2026: "move the lap counter on desktop to the left side, just right of the race progress
    // card": beside the race list, measured twice a second, not every frame)
    // (phones: the place and race time go under the lap panel, whatever its height: it covered the panel's BEST and
    // RECORD lines, 3 Dec 2026)
    if (lc && isTouch && t > lapcAt) {
      lapcAt = t + 500;
      const vb = document.getElementById(lapBox)?.getBoundingClientRect();
      const y = vb && vb.height ? `${Math.round(vb.bottom + 4)}px` : '';
      if (document.body.style.getPropertyValue('--vbot') !== y) { if (y) document.body.style.setProperty('--vbot', y); else document.body.style.removeProperty('--vbot'); }
    }
    if (lc && !isTouch && t > lapcAt) {
      lapcAt = t + 500;
      const b = rows ? list.getBoundingClientRect() : null;
      let x = '', y = '', k = 1;
      if (b && b.width) {
        // (always beside the card, Martin 3 Dec 2026: "not below but to the right of the race progress card". Where
        // the lap timer in the middle leaves less room, it shrinks to the room there is)
        const tm = document.getElementById(lapBox)?.getBoundingClientRect(), w = lapc.offsetWidth;
        x = `${Math.round(b.right + 14)}px`; y = `${Math.round(b.top)}px`;
        const room = tm && tm.width && tm.left > b.right ? tm.left - 10 - (b.right + 14) : Infinity;
        k = w > room ? Math.max(0.45, room / w) : 1;
      }
      if (lapc.style.left !== x) lapc.style.left = x;
      if (lapc.style.top !== y) lapc.style.top = y;
      const sc = k < 1 ? `scale(${k.toFixed(3)})` : '';
      if (lapc.style.transform !== sc) lapc.style.transform = sc;
    }
    show(list, !!rows);
    document.body.classList.toggle('racelist', !!rows);
    list.classList.toggle('live', compact);
    const asking = compact && t < askQuit;
    const xBtn = asking ? `<button data-r="x" class="ask">${r.racers.filter(active).length <= 1 ? 'END RACE?' : 'LEAVE RACE?'}</button>` : '<button data-r="x">✕</button>';
    if (rows) {
      // (in three parts, each written only when it changed: the race clock in the head changes at every drawing, the
      // table only when somebody passes a timing point. Martin 2026-11-24, a race of almost 30: the whole list was
      // written four times a second and read back for its scroll, 4 to 5 ms each time.)
      if (!lp.hd || lp.hd.parentNode !== list) {
        list.innerHTML = '<div class="hd"></div><div class="tb"></div><div class="ft"></div>';
        lp.hd = list.querySelector('.hd'); lp.tb = list.querySelector('.tb'); lp.ft = list.querySelector('.ft');
        // (the box's height is set from the online list's room after it shows, and changes with it: your row put
        // back in the middle then, unless it was scrolled by hand)
        lp.ro?.disconnect(); lp.ro = null; lp.at = 0;
        if (typeof ResizeObserver === 'function') { lp.ro = new ResizeObserver(laidOut); lp.ro.observe(lp.tb); }
      }
      setText(lp.hd, `${head}${xBtn}`);
      putRows(rows, compact);
      setText(lp.ft, foot);
      lp.ft.style.display = foot ? '' : 'none';
    }
    // the LAST RACE chip, when the list is tucked away; finished or out of the race that still runs (Martin
    // 2026-11-24): this race's chip instead, with your place and the race clock up to 7:00
    if (live && !active(mine)) {
      const done = r.racers.filter((x) => x.ms != null).sort((p, q) => p.ms - q.ms), at = done.findIndex((x) => x.id === mp.id);
      const still = r.racers.filter(active).length;
      show(chip, !rows);
      setText(chip, `<i class="flag"></i> ${at >= 0 ? `<em>P${at + 1}</em>` : 'OUT'}${isTouch ? '' : ` · ${still} STILL RACING`} · ${clock(t - r.tGreen)} / ${maxClock()} ›`);
      chipTag = at >= 0 ? `<em>P${at + 1}</em>` : 'OUT';
    } else if (!mine && (ph === 'race' || ph === 'grid')) {
      show(chip, !rows);
      setText(chip, ph === 'grid' ? `<i class="flag"></i> LIVE RACE · ${r.racers.length} ON THE GRID ›` : `<i class="flag"></i> LIVE RACE · ${r.racers.filter(active).length} RACING · ${clock(t - r.tGreen)} / ${maxClock()} ›`);
      chipTag = 'LIVE RACE';
    } else {
      const lastRows = r.last ? standings(r.last.racers, false) : null;
      const myPos = lastRows ? lastRows.findIndex((x) => x.id === mp.id) : -1;
      show(chip, !!r.last && !rows && ph !== 'count' && ph !== 'grid');
      if (r.last) setText(chip, `<i class="flag"></i> LAST RACE · ${myPos >= 0 && !lastRows[myPos].out ? `<em>P${myPos + 1}</em>` : `${escapeHtml(lastRows[0]?.name || '')} WON`} ›`);
      chipTag = myPos >= 0 && !lastRows[myPos].out ? `<em>P${myPos + 1}</em> RESULTS` : 'RESULTS';
    }
    // phones: the race line between the minimap and the lap timer, and what the chip opens on a line of its own
    // above it (Martin 2026-11-25: at the line's end it sat right on the race button, too close for a thumb; now the
    // white line lies between the two, and only the top line opens the list)
    const tap = isTouch && !!subLine && !chip.classList.contains('hidden');
    if (tap !== sub.classList.contains('tap')) sub.classList.toggle('tap', tap);
    setText(sub, tap ? `<span class="res"><i class="flag"></i> ${chipTag} ›</span>${subLine}` : subLine);
  }

  // ---- a velodrome race on this page (src/race/veloracerules.js): the laps, the penalties owed and their loops
  let vj = null, vjFor = 0, vPrev = null, vLoopWas = false;
  const VJ_HOP = 12, VJ_JUMP = 150;     // m in a frame: R (not judged across; 3 s back at 25 m/s is 75 m), a jump (out)
  function veloStep(car, m, t, dt) {
    if (vjFor !== r.id) { vjFor = r.id; vj = newRaceJudge(0); vPrev = null; loop?.reset(); }
    // (in the loop: not judged; out of it the car is where it went in)
    if (loop?.active) { vLoopWas = true; return; }
    if (vLoopWas) { vLoopWas = false; vPrev = { x: car.x, z: car.z }; }
    const prev = vPrev;
    vPrev = { x: car.x, z: car.z };
    if (!prev) return;
    const d = Math.hypot(car.x - prev.x, car.z - prev.z);
    if (d > VJ_JUMP) { api.out('jump'); return; }
    if (d > VJ_HOP) { hopBack(vj, car.x, car.z); return; }
    const ev = raceStep(vj, prev.x, prev.z, car.x, car.z, dt);
    if (ev?.cancel) { api.out(ev.cancel === 'OFF THE VELODROME' ? 'velo' : 'cut', ev.cancel); return; }
    if (ev?.pen) {
      loop?.owe(ev.pen, car);
      // (on the last lap, from 6 m short of the home straight's middle on, no loop is left before the line: the seconds
      // go on the time at the finish)
      const w = veloWhere(car.x, car.z), late = vj.laps >= VELO_RACE.laps - 1 && w.v > 0 && Math.abs(w.u) < STRAIGHT_U && w.u > -6;
      toast(`${ev.zone === 2 ? 'DEEP OFF' : 'OFF THE LINE'} · +${ev.pen} S · ${late ? 'ADDED AT THE FINISH' : 'PENALTY LOOP MID-STRAIGHT'}`, 3000);
      chime?.('join');
    }
    if (ev?.finish) { finishVelo(m, t); return; }
    if (ev?.lap) toast(vj.laps === VELO_RACE.laps - 1 ? 'LAST LAP' : `LAP ${vj.laps + 1} / ${VELO_RACE.laps}`, 1600);
    // (the loop ahead follows our line; at a straight's middle with something owed: into it, and the server told where
    // and how long)
    if (loop && !loop.active && vj.started && loop.ready(car)) {
      const l = loop.start(car);
      mp.raceSend({ t: 'rl', ...l });
      toast(`PENALTY LOOP · ${(l.T / 1000).toFixed(0)} S`, Math.max(1500, l.T));
    }
  }
  function finishVelo(m, t) {
    const own = Math.round(t - greenT(m)), owe = loop ? loop.owed : 0;
    sentRf = { t: 'rf', ms: own, id: r.id };
    resentAt = performance.now();
    mp.raceSend(sentRf);
    loop?.reset();
    finishedMs = own + Math.max(0, greenT(m) - r.tGreen) + Math.round(owe * 1000);
    finAt = now();
    toast('', 1);                    // (a notice still up, a penalty's, would sit across the finish splash)
    listOpen = true; showLast = false; listUntil = Infinity; hidFor = 0;
    const ahead = r.racers.filter((x) => x.id !== mp.id && x.ms != null && x.ms < finishedMs).length;
    const pos = ahead + 1, n = r.racers.length;
    const word = pos === 1 ? (n > 1 ? 'WINNER!' : 'RACE COMPLETE') : `${pos}${['ST', 'ND', 'RD'][pos - 1] || 'TH'} OF ${n}`;
    if (pos === 1 && n > 1) fanfare?.();   // (a won race: a short quiet fanfare, Martin 3 Dec 2026)
    showSplash(`<div class="k">RACE OVER · YOU FINISHED</div><div class="p">P${pos}</div><div class="t">RACE ${fmtTime(finishedMs / 1000)} <em>${word}</em></div>${owe ? `<div class="k lt">INCL. +${owe} S PENALTY NOT SERVED</div>` : ''}`, 4800, '');
  }

  // On the grid a racer is held until their own lights go out, by the list and the clock each frame, whatever became of the hold meanwhile
  // (Martin 29 Dec 2026: "i was put to th start line but i was able to drive away wiht th eligths still on"). It was given once, as the car was put
  // there, and any one frame that did not read as the grid took it for good: the server's clock as this page knows it is set again now and then,
  // and set back over the end of the countdown just after the car was placed it left the racer free under the red lights.
  // Not whoever pressed themselves off the grid (leaving) and waits for the server's word, nor a car the lights have let go (a second for the clock).
  function hold(car, m, mph, t) {
    if (!m) { pin = null; placedFor = freeFor = leftAt = 0; return; }       // (left on the grid, then back in late: placed again)
    const left = greenT(m) - t;
    if (mph === 'idle' || left <= 0) { pin = null; freeFor = r.id; return; }
    if (leftAt) {
      // (the word that we left did not get through: said again)
      if (performance.now() - leftAt > RESEND_MS) { leftAt = performance.now(); mp.raceSend({ t: 'rj', on: 0 }); }
      return;
    }
    if (mph !== 'grid' || (freeFor === r.id && left < 1000)) return;         // (counting down: a car that is on its spot already stays held)
    if (placedFor !== r.id) {
      // onto the grid when the countdown runs out (in a random order; a late joiner at the back, by the order of joining)
      placedFor = r.id;
      // (on the list in another car than this one, the one it said it races in: into it, behind GETTING READY)
      if (noRace() && m.car !== car.spec.id && cars[m.car] && swapCar) { car = swapCar(m.car) || car; toast(`RACING IN THE ${(cars[m.car].short || '').toUpperCase()}`, 2500); }
      pin = gridPose(m);
      if (pin) place(pin);
    } else if (!pin) {
      pin = gridPose(m);
      if (pin && Math.hypot(car.x - pin.x, car.z - pin.z) > 1) place(pin);
    } else if (left > 1000) {
      // the places behind move when a racer leaves, or changes into or out of a bus (the server's list says which
      // car each races in): every page works them out from the same list, so we move with them, held as before.
      // (not in the last second: the server takes where it last saw the car stand as its start)
      const want = gridPose(m);
      if (want && Math.hypot(want.x - pin.x, want.z - pin.z) > 0.3) pin = want;
    }
  }

  const RESEND_MS = 2500;
  let resentAt = -1e9;
  const api = {
    // a word from the server
    message(m) {
      const prevId = r?.id, prevLast = r?.last?.id, prevN = r?.vote?.ids?.length || 0, wasIn = active(me());
      r = m;
      // (put out by the server for standing still a minute: worker/race.js STILL_MS)
      // (or for not getting on with the lap a minute after the winner: IDLE_MS)
      const outNow = wasIn && r.id === prevId ? me()?.out : null;
      if (outNow === 'still' || outNow === 'idle') toast(`OUT OF THE RACE · ${outNow === 'still' ? 'STOOD STILL' : 'IDLE'}`, 3000);
      if (r.id !== prevId) { track_.clear(); finishedMs = null; outSent = 0; sentRf = sentRd = null; dismissed = 0; handAt = -1e9; pin = null; leftAt = 0; if (r.on && prevId !== undefined) { showLast = false; listOpen = false; } }
      // our finish or our drop-out never got through (the connection was down as it was sent, Martin 2026-11-24:
      // a race that everyone was through kept running): the server still has us racing, so say it once more
      const mm = r.on && me();
      // (once in RESEND_MS at most: said again on every race message, a finish waiting at the server was a message storm
      // between the pages and the server, Martin 19 Dec 2026, worker/race.js 'rf')
      if (active(mm) && (sentRf || sentRd)?.id === r.id && performance.now() - resentAt > RESEND_MS) { resentAt = performance.now(); mp.raceSend(sentRf || sentRd); }
      // someone started a vote: tell the others
      // (a restart is the racers' own business: only those still in it can vote, so only they hear of it, Martin 2026-11-30)
      const v = r.vote, n = v?.ids?.length || 0, mineIn = me(), canVote = v?.kind !== 'restart' || (mineIn && !mineIn.out);
      if (v && v.kind !== 'none' && canVote && n > prevN && !v.ids.includes(mp.id) && phaseOf() !== 'count' && !mp.stealth && !busy()) {
        const who = mp.nameOf(v.ids[v.ids.length - 1]);
        if (who && prevN === 0) { toast(`${who.toUpperCase()} WANTS TO ${v.kind === 'restart' ? 'RESTART' : 'RACE'} · ${isTouch ? 'TAP' : 'PRESS 1'}`, 4000); chime?.('join'); }
      }
      // a race just ended: show its results to those in it
      if (r.last && r.last.id !== prevLast && prevLast !== undefined && r.last.id !== quitFor && r.last.racers.some((x) => x.id === mp.id)) {
        showLast = true; listOpen = true; listUntil = now() + LIST_MS;
      }
      render();
    },
    act,
    // (the race as the server last told it, and how far round the lap a racer is as this page follows them: the tests read them)
    view: () => r,
    prog: (id) => track_.get(id)?.prog ?? null,
    // racing: other cars pass through ours (and ours through theirs)
    get ghost() { const m = me(), ph = phaseFor(m); return !!m && active(m) && (ph === 'grid' || ph === 'race'); },
    // another player who is in the race, from the grid until they finish or drop out: nobody bumps them
    // (Martin, 2026-11-22: from lights out, not only from the start line)
    racing(id) { const ph = phaseOf(); if (ph !== 'grid' && ph !== 'race') return false; const x = r.racers.find((q) => q.id === id); return active(x); },
    // a racer's place in the race that is on (1 = leading), whether we race in it or not; 0: not racing
    place(id) { return places.get(id) || 0; },
    // the player who won (Martin 2026-11-24: WINNER instead of HOTLAP over their name): the first over the line in
    // the race that is on, else the winner of the last race, so it lasts until the next race has its winner
    winner(id) {
      if (!r || !id) return false;
      const best = (rs) => rs?.filter((x) => x.ms != null && !x.out).sort((p, q) => p.ms - q.ms)[0];
      const w = (r.on && best(r.racers)) || best(r.last?.racers);
      return !!w && w.id === id;
    },
    // on the grid list before the lights: counted as driving even from the garage (a car change is allowed until then)
    get holding() { const m = me(), ph = phaseFor(m); return !!m && active(m) && (ph === 'count' || ph === 'grid'); },
    // where the car is held on the grid, or null
    get pin() { return pin; },
    // the player lists' vote marks (Martin, 2026-11-23): while a vote has at least one vote in, who has
    // voted and who may still vote; null otherwise. can(id): a start vote is everyone's, a restart only
    // for racers still in.
    voteMarks() {
      const v = r?.vote;
      if (!v || v.kind === 'none' || !v.ids?.length) return null;
      const ids = new Set(v.ids);
      const can = v.kind === 'restart' ? (id) => !!r.racers.find((x) => x.id === id && !x.out) : () => true;
      return { kind: v.kind, key: `${v.kind}:${v.ids.join(',')}`, has: (id) => ids.has(id), can: (id) => can(id) && !(id === mp.id && mp.stealth) };
    },
    // our lap timer finished a lap
    // a lap was completed (race.js); info.rec: it is a lap record for the car, info.prev: the best it beat
    lap(lap, info) {
      const rec = info?.rec ? recLine(lap, info.prev) : null;
      const ft = (ms) => fmtTime(ms / 1000, lap.track === 'velo' ? 3 : 2);     // (the velodrome's to the thousandth)
      // a personal best that is not the car's record (info.own: your best it beat), banner like the record's
      const pb = !rec && info?.own ? recLine(lap, { ms: info.own.ms }) : null;
      // (info.prev: the record it did not beat, race.js's bestFor / the velodrome's top)
      const gap = pb ? recGap(lap, info.prev) : '';
      const m = me();
      if (!r || !m || !active(m) || phaseFor(m) !== 'race' || finishedMs != null || isVelo()) {
        // (in a velodrome race of ours, from the lights to a few seconds after the line: no banner across the race; the
        // lap panel shows the time, the board takes it. Mid-race they ran across the race and online lists on phones)
        if (isVelo() && m && active(m) && (finishedMs == null ? phaseFor(m) === 'race' : now() - finAt < 6000)) return;
        if (rec) showSplash(`<div class="k">NEW LAP RECORD</div><div class="p tm">${ft(lap.ms)}</div><div class="t">${rec.car} <em>${rec.gain}</em></div>`, 3600, 'rec');
        else if (pb) showSplash(`<div class="k">NEW PERSONAL BEST</div><div class="p tm">${ft(lap.ms)}</div><div class="t">${pb.car} <em>${pb.gain}</em></div>${gap ? `<div class="t gap">${gap}</div>` : ''}`, 3600, 'pb');
        return;
      }
      // (one of several laps through: the race goes on, its seconds over the limits kept for the finish)
      if (LAPS > 1) {
        if (ownFor !== r.id) { ownFor = r.id; ownLaps = 0; ownPen = 0; }
        ownLaps++;
        ownPen += lap.pen || 0;
        if (ownLaps < LAPS) { toast(`${ownLaps === LAPS - 1 ? 'LAST LAP' : `LAP ${ownLaps + 1} / ${LAPS}`} · ${ft(lap.ms)}`, 2200); render(); return; }
      }
      // (sent from our own lights; the server adds how late those went out, so the results, the splash and the
      // place are all by the race's clock: a late joiner places where they crossed the line)
      const own = Math.round(now() - greenT(m));
      sentRf = { t: 'rf', ms: own, id: r.id };
      resentAt = performance.now();
      mp.raceSend(sentRf);
      // (an Audru race: the lap's corner cuts' seconds are in the race's time too, Martin 9 Dec 2026; the server counts them
      // again from the lap it followed, worker/follow.js cutPen, and its results have its own count)
      // (and a Rapla race its track limits' seconds, Martin 19 Dec 2026: "put the track limits seconds during a race on top
      // of the finish time")
      // (a course of the races' own, Riga's rallycross: its lap clock says its seconds as `pen`)
      const cut = LAPS > 1 ? ownPen : course ? lap.pen || 0 : PARNU || RAPLA || HML || HEL || RIGA ? lap.cut || 0 : 0;
      finishedMs = own + Math.max(0, greenT(m) - r.tGreen) + cut * 1000;
      finAt = now();
      // (the standings stay up until everyone is through, a new race starts or 7:00: Martin 2026-11-24)
      listOpen = true; showLast = false; listUntil = Infinity; hidFor = 0;
      // place: those already through with a better time, plus one (nobody still out there can beat it)
      const ahead = r.racers.filter((x) => x.id !== mp.id && x.ms != null && x.ms < finishedMs).length;
      const pos = ahead + 1, n = r.racers.length;
      const word = pos === 1 ? (n > 1 ? 'WINNER!' : 'RACE COMPLETE') : `${pos}${['ST', 'ND', 'RD'][pos - 1] || 'TH'} OF ${n}`;
      if (pos === 1 && n > 1) fanfare?.(!!rec);   // (a won race: a short quiet fanfare, Martin 3 Dec 2026; with a lap record that one's chime in its place)
      // (the race is timed from lights out on the grid, a standing start; the lap timer from the line at speed, so the
      // two differ by a few seconds. Martin 30 Nov 2026, a player's race time looked stuck while their lap was quicker:
      // "show both times in the finish". A record or best below shows the lap time big already.)
      const lapLine = rec || pb ? '' : `<div class="k lt">${LAPS > 1 ? 'LAST LAP' : 'LAP FROM THE LINE'} ${fmtTime(lap.ms / 1000)}</div>`;
      showSplash(`<div class="k">RACE OVER · YOU FINISHED</div><div class="p">P${pos}</div><div class="t">RACE ${fmtTime(finishedMs / 1000)} <em>${word}</em></div>${cut ? `<div class="k lt">INCL. +${cut} S ${RAPLA || HML || HEL || RIGA ? 'TRACK LIMITS' : 'CORNER CUTS'}</div>` : ''}${lapLine}${
        rec ? `<div class="k rk">NEW LAP RECORD</div><div class="p tm rtm">${fmtTime(lap.ms / 1000)}</div>`
          : pb ? `<div class="k rk pk">NEW PERSONAL BEST</div><div class="p tm rtm">${fmtTime(lap.ms / 1000)}</div>${gap ? `<div class="t gap">${gap}</div>` : ''}` : ''}`, rec || pb ? 5600 : 4800, rec ? 'rec' : pb ? 'pb' : '', rec ? 'lapRecord' : 'join');
    },
    // out of the race: kind 'off' (off the track), 'cut' (a short cut), 'jump' (a reset), 'car', 'start', 'map';
    // why: the words for it, when they say more (the velodrome's: SHORT CUT, WRONG WAY ...)
    out(kind, why = '') {
      const m = me(), ph = phaseFor(m);
      if (!m) return;
      if (ph === 'count' || ph === 'grid') {
        if (kind === 'start' || kind === 'map') { mp.raceSend({ t: 'rj', on: 0 }); leaving(); toast('LEFT THE RACE', 2000); }
        return;
      }
      if (ph !== 'race' || !active(m) || finishedMs != null || outSent === r.id) return;
      outSent = r.id;
      sentRd = { t: 'rd', why: kind, id: r.id };
      resentAt = performance.now();
      mp.raceSend(sentRd);
      loop?.reset(this.car || null);
      toast(`OUT OF THE RACE · ${(why || OUT_TEXT[kind] || kind).toUpperCase()}`, 3000);
    },
    // a velodrome race: its penalty loop drives the car this frame instead of its physics (src/main.js). true: it did
    loopDrive(car, dt) { return !!loop?.active && loop.drive(car, dt); },
    get veloRace() { const m = me(); return isVelo() && !!m && active(m) && phaseFor(m) !== 'count'; },
    // what is owed in penalty seconds, and the lap we are on (the HUD; tests)
    get velo() { return isVelo() ? { laps: vj && vjFor === r?.id ? vj.laps : 0, owed: loop?.owed ?? 0, looping: !!loop?.active, started: !!(vj && vjFor === r?.id && vj.started), done: finishedMs != null } : null; },
    update(car, dt) {
      if (!r) return;
      const t = now(), ph = phaseOf(t), m = me(), mph = phaseFor(m, t);
      this.car = car;
      // the velodrome race on this page: our laps and penalties, while we race (not once through or out)
      if (isVelo() && m && active(m) && mph === 'race' && finishedMs == null) veloStep(car, m, t, dt);
      else if (loop?.active && !(isVelo() && m && active(m))) loop.reset(car);
      hold(car, m, mph, t);
      // the race closed by the clock without a word from the server yet
      if (ph === 'race' && t > r.tGreen + rules().maxMs + 3000) r.on = false;
      // live order: positions ten times a second, on every page (racing or not: the places over the racers' cars)
      sample -= dt;
      if (ph === 'race' && sample <= 0) {
        sample = 0.1;
        for (const x of r.racers) {
          if (!active(x)) continue;
          const rt = t - greenT(x);                           // (each from their own lights, for the start line)
          if (x.id === mp.id) { progress(x.id, car.x, car.z, t, rt); continue; }
          const p = mp.poseOf(x.id);
          if (p) progress(x.id, p[0], p[1], t, rt);
        }
        // (the same order as the live list: finished by time, then by distance; those out have no place)
        places.clear();
        const score = (x) => (x.ms != null ? 3e9 - x.ms : (track_.get(x.id)?.prog ?? -1000));
        const on = r.racers.filter((x) => !x.out).sort((p, q) => score(q) - score(p));
        for (let i = 0; i < on.length; i++) places.set(on[i].id, i + 1);
        // (the next car behind ours, still on the course: the time since we were where it is now)
        let gapTxt = '', gapName = '';
        const me_ = on.findIndex((x) => x.id === mp.id), meR = on[me_];
        if (!isTouch && meR && meR.ms == null && finishedMs == null && active(meR)) {
          const nx = on.slice(me_ + 1).find((x) => x.ms == null && active(x));
          const fp = nx && track_.get(nx.id), at = fp?.prog != null ? trailAt(track_.get(mp.id)?.trail, fp.prog) : null;
          if (at != null) {
            const ms = Math.max(0, fp.t - at);
            gapTxt = ms < 60000 ? `+${(ms / 1000).toFixed(1)}` : gapText(ms);
            gapName = String(nx.name || '').toUpperCase().slice(0, 16);
          }
        }
        setBehind(gapTxt, gapName);
        // (the others' penalty loops: a ring where each goes round, from the race's state)
        if (loop && isVelo()) { const ls = new Map(); for (const x of r.racers) if (x.lp && x.id !== mp.id) ls.set(x.id, x.lp); loop.show(ls, t); }
      } else if (places.size && ph !== 'race') places.clear();
      if (ph !== 'race' && behindWas) setBehind('', '');
      // (no race on the velodrome running: no ring of anyone's loop left standing)
      if (loop && !(isVelo() && ph === 'race')) loop.show(NO_LOOPS, t);
      tick -= dt;
      if (tick <= 0) { tick = 0.25; render(); }
    },
  };
  return api;
}
