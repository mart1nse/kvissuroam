// Drag racing at Ülenurme (Martin 24 Nov 2026; behind ?drag=1 while it is tried out). The strip itself, its tree
// and its lamps: src/race/dragstrip.js. The server's side (the two lanes, pairing two drivers, passing on the
// other car's place 30 times a second): worker/drag.js.
//
// Two glowing boxes behind the start line, one per lane. Drive into one and the car is put on the line in that
// lane (a quick fade, as at Majoraadi's start), held there in neutral: the gearbox is a manual for as long as the
// car is on the strip, A up and Z down (E and Q when WASD drives), R - N - 1 - 2 ... (src/cars/physics.js
// stickShift). On the line the engine revs freely with the throttle. Then:
//  - PRACTICE (P): the tree runs for this lane alone;
//  - or somebody drives into the other box: the server starts the tree for both at the same moment.
// The tree is the sportsman's: pre-stage and stage lit, three ambers half a second apart, then green. A puts the
// car into first, which drops the clutch at the revs the engine has then (too few bog, too many spin the tyres):
// the car out of the stage beam before green is a red light, a false start, and in a race of two that loses. From
// there the gears are the driver's: a shift light on the panel says when.
// The run is timed as a drag strip times it (NHRA): reaction time from green to the car leaving the stage beam,
// elapsed time from there to the quarter mile, the 60 ft, 330 ft, 1/8 mile (with its speed), 1000 ft, and the trap
// speed over the last 66 ft; R/T + ET, green to the finish, under them. A timeslip shows after the finish, with this car's best (kept in this browser), and
// BACK TO THE LINE (R) puts the car back in its lane at once. In a race of two the first over the line wins (each
// car's own reaction and run, not whose message reached the server first); a red light or leaving one's lane loses.
//
// A challenge (Martin 2 Dec 2026: "add the challenge some player to a drag option"): the small drag mark beside a
// driver's name in the online list (desktop, src/net/people.js) asks them, wherever they are on the map; they get the
// question big in the middle (ACCEPT / NO, 30 s; a page that is busy, in a race, on a stage run or a drag run, says no
// by itself), and on a yes the server keeps both lanes for the two and both are put on their lines from wherever they
// are (worker/drag.js). The race of two then starts as any does, once both places are ready.
//
// Several races at once (Martin 2 Dec 2026, "shared lanes, faded pairs"): the two lanes are shared, every race a pair of
// its own on the server. A box always takes a car; DRAG STRIP and H pick the lane opposite somebody waiting alone, if
// anyone is. While on a line, a tree or a run, the other pairs' cars are drawn see-through (faded, src/net/multiplayer.js;
// every car near is driven through then anyway), one's own opponent solid, and the strip's tree and panel show one's own
// race only. On the line and in the tree's wait the other pairs' cars are not drawn at all; they fade in once our car is
// 5 m down the strip (Martin 3 Dec 2026), and the tree never shows another pair's lights while we are in a lane.
//
// Phones watch only (no A and Z there): the strip, the tree and the others' runs are there, the boxes do not take them.
import * as THREE from 'three';
import { COURSE, STRIP, D, LANES, FINISH, MARKS, SPLITS, TRAP, STRIP_YAW, MID } from './dragcourse.js';
import { stickShift, stickAt, dragWindow } from '../cars/physics.js';
import { ringTex, beamTex } from './decor.js';
import { escapeHtml } from './race.js';
import { CARS } from '../cars/specs.js';
import { DRAG_NO_CARS, dragOut, SERIES_GAP } from './dragrules.js';
import { jobs } from '../jobs.js';
import { createDragTape } from './dragreplay.js';
import { createFollow } from './dragfollow.js';
import { THUMB } from '../net/people.js';
import { NAMES, CITIES } from '../city.js';
import { LAPS_STAY } from './driftboards.js';

const KEY = `kvissuroam.drag${STRIP.key}`;              // this browser's best run in each car (each strip its own)
// the boxes: where a car is taken onto the line, round its spot there (d along the strip, w across)
const BOX_D0 = -12, BOX_D1 = 1, BOX_HW = 2.7, BOX_H = 1.6, BEAM_H = 180;
const FADE_S = 0.2;
// a box takes a car driven in under this (m/s): 100 km/h (Martin 3 Dec 2026: "if I drive into the start halo under
// 100kmh, fade me to the start line"; it was 22 m/s, 79 km/h, and a car in a bit quicker drove through the halo)
const BOX_V = 100 / 3.6;
const ROLL = 0.2;                           // m the car's nose moves before it has left the line (the stage beam)
const AMBER_S = 0.5;
// the garage from a race of two's start procedure: until this long before green (the server's own cut is closer to it,
// worker/drag.js HOLD_LATE, so the message gets there in time)
const GARAGE_LATE_S = 0.5;                        // the sportsman's tree: each amber half a second, then green
const PRACTICE_WAIT = [1.4, 2.4];           // s from PRACTICE to the first amber (a random wait, as the tree's own)
const NO_START_S = 20;                      // past green with no clutch drop: the run is off (8 until Martin 2 Dec 2026: "give more time")
const FADED = 0.25;                         // the other pairs' cars on the strip: this far towards solid (multiplayer.js k: 0.1 + 0.9 k opaque)
const FEED_LOST = 4;                        // s the other driver's car is carried on at its last speed when its feed stops on the way down the strip
const HIDE_D = 5;                           // m down the strip our car goes before the other pairs' cars fade in (not drawn till then)
const ROLLOUT_MS = 10000;
const SLOW_FREE = 2;                         // s a run may fall behind real time before its clock follows real time
// 'at the strip' within this of its middle: H puts the car back on the line from anywhere in it (Martin 27 Nov: "put to
// the drag strip if i am in a 2km circle around it"; at 250 m past the ends a car rolled out after a quick run was out
// of it, and H took it to Toomemägi). The garage's card and LAP TIMES's tab follow the same circle.
const NEAR_M = COURSE.near;
const STUCK_S = 4;                          // the clutch dropped and the car not off the line in this long (its own clock): the run is off
const RE_WAIT = 30000;                       // ms a rematch question stands (asked, or to answer)
const CH_WAIT = 30000;                       // ms a challenge stands (asked, or to answer)
const HERE = COURSE.city;                    // (the strip's city)
const NEXT_WAIT = 165000;                    // ms a race that comes after somebody's run is waited for (worker/drag.js DUE_KEEP, and a little)
const AWAY_WAIT = 150000;                    // ms a yes from the other city has to get here (a new page, the map to load)
// m away from the strip after a run: its figures on the panel and the race's outcome go (Martin 28 Nov: "let the drag
// results stay for a longer time", it was 260 m, a few seconds' roll-out past the finish), and half a minute at least
const DONE_GONE = COURSE.done, DONE_MS = 30000;
// A race of two's start (Martin 28 Nov: "do not go to the drag line view right away. stall the start for a bit and show
// the same perspective as when waiting, of the two cars. you can rev your engine. and there is some graphic saying that
// you should be prepared for the start procedure, move to the car rear view, allow for one more second of wait and then
// start with the start lights"): the server gives green 7 to 8 s ahead (worker/drag.js LEAD_MS); until this long before
// it the view stays up over both cars with GET READY, A does not go into gear, then the view goes down behind the car
// (about half a second), a second more, and the ambers.
const HOLD_S = 3.2;
const FEED_HZ = 30;                         // our place to the other driver, in a race of two
// Launch revs (tools/drag-launch-test.mjs band): the revs whose quarter mile is within 0.05 s of the car's best
// launch, shown green on the panel's rev bar
const LAUNCH = { w201: [2250, 3650], crv: [3650, 5950], rav4: [3550, 6350], passat: [2050, 4650], mazda6: [2400, 4600], e61: [1700, 2300], f40: [3300, 3400], cgt: [1900, 3200], lfa: [2300, 3600], gt3rs: [3000, 4600], audi200: [2600, 4800], m3: [2100, 3400], impreza: [2950, 6050], focus: [3000, 6900], murcielago: [4300, 6900], bus: [1200, 1600] };

const fmt = (s, n = 3) => (s == null || !Number.isFinite(s) ? '–' : s.toFixed(n));
const kmh = (v) => (v == null ? '–' : `${Math.round(v)}`);

// (the strip opened to everyone on 3 Dec 2026 with a clean slate, Martin: "Delete drag race lap data": a browser that
// tried it out behind ?drag=1 forgets its own bests and runs of then, once, as the server forgot its times)
try { if (!STRIP.key && !localStorage.getItem('kvissuroam.dragclean')) { localStorage.removeItem(KEY); localStorage.removeItem('kvissuroam.dragruns'); localStorage.setItem('kvissuroam.dragclean', '1'); } } catch { /* private window */ }
function loadBest() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } }
function saveBest(b) { try { localStorage.setItem(KEY, JSON.stringify(b)); } catch { /* private window */ } }
// this browser's last clean runs, newest first, for the strip's tab on LAP TIMES: { car, ms (ET), at, inp }
const RUNS_KEY = `kvissuroam.dragruns${STRIP.key}`, RUNS_KEPT = 10;
function loadRuns() { try { const l = JSON.parse(localStorage.getItem(RUNS_KEY)); return Array.isArray(l) ? l : []; } catch { return []; } }
function saveRuns(l) { try { localStorage.setItem(RUNS_KEY, JSON.stringify(l)); } catch { /* private window */ } }

// where on the strip a car is: d of its nose down the strip, w of its middle across
// (d: the car's corner furthest down the strip, so whatever part of it reaches a line first crosses it: sideways, rear
// first or spinning, the finish counts as long as the car stays in its lane, Martin 2 Dec 2026: "allow me to finish
// either side first, rear first, spinning like crazy but still crossing the line in some way". Straight on, the nose)
function stripPos(car) {
  const off = car.a - car.spec.wheelbase / 2, fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
  const hl = car.halfLen, hw = car.halfWid ?? 0.9, cx = car.x + fx * off, cz = car.z + fz * off;
  let d = -Infinity;
  for (const [a, b] of [[hl, hw], [hl, -hw], [-hl, hw], [-hl, -hw]]) d = Math.max(d, D.sv(cx + fx * a - fz * b, cz + fz * a + fx * b)[0]);
  const [, w] = D.sv(car.x, car.z);
  return [d, w];
}
// the car's spot on the line of a lane: its nose 5 cm short of the line
// (each time a little to one side or the other, up to LINE_JIT, so the launches' rubber covers a broader patch, Martin 2 Dec)
const LINE_JIT = 0.3;
const LINE_YAW = 2 * Math.PI / 180;
// The photo finish (Martin 2 Dec 2026, from the first plan): in a race of two, the moment the first nose reaches the
// finish line, one picture across the line from a camera on the south side at a car's height (the fence and its
// banners behind), drawn into a corner of the game's own picture just before that frame is drawn (the same shaders as
// every frame: a picture of its own would compile them all again) and copied out; shown on the timeslip
// (from above since 2 Dec, Martin's sketch: a strip along the lanes, the finish line near its left edge, the cars
// heading left towards it, the right lane on top; PH_SPAN m across the lanes, the line PH_LINE of the way in)
// (2 Dec, Martin: "drag race screenshots are different": each page shot its own view, the other car where its laggy
// feed had it. Now the picture waits for both runs' figures and puts both cars where those say they were the moment
// the first nose reached the line, the same on both pages: see photoPoses)
// (2 Dec, Martin: "use something similar that was in the final frame [of the replay]. just center the camera": now from
// PH_PAST m past the line and PH_UP m up, looking back down the strip at the two cars, centred on them, as wide as
// PH_SPAN m across them at their distance: the race at the line, both fronts coming)
const PH_W = 480, PH_H = 160, PH_PAST = 16, PH_UP = 6.5, PH_SPAN = 20;
// m from a car's place (car.x, z: its weight's) forward to its nose, as stripPos measures it
const noseOff = (s) => { const L = s.wheelbase; return L * s.cgFront - L / 2 + (s.halfLen ?? L / 2 + 0.85); };
// where a run's nose was t s after green, from its figures (the splits: from the car leaving the line), null if
// it never finished. Between the splits straight lines, but for the last stretch: halfway between that line and the
// trap speed back from the finish, the car still gaining speed there.
function noseAt(r, t) {
  if (!r || r.dnf || r.rt == null || r.et == null) return null;
  const u = t - r.rt;
  if (u <= 0) return 0;
  const k = [[0, ROLL], ...SPLITS.map(([n, at]) => [r[n], at]), [r.et, FINISH]].filter((p) => Number.isFinite(p[0]));
  for (let i = 1; i < k.length; i++) {
    const [t0, d0] = k[i - 1], [t1, d1] = k[i];
    if (u > t1 && i < k.length - 1) continue;
    const line = d0 + (d1 - d0) * (u - t0) / Math.max(1e-3, t1 - t0);
    if (i < k.length - 1 || !(r.vq > 0) || u > t1) return line;
    return Math.max(d0, (line + FINISH - (t1 - u) * r.vq / 3.6) / 2);
  }
  return FINISH;
}
// a heading's turn off the strip's, -π..π
const offYaw = (y) => (((y - STRIP_YAW + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
// A car of spec sp, turned yq off the strip and its own place wq across it, whose foremost point (its nose, or the
// corner of a car crossing sideways: as stripPos measures it) is n m down the strip: { x, z, yaw } of its own place
// (Martin 4 Dec 2026: "if i drift over the line sideways, then show the timeslip finish line still also accordingly")
export function crossPose(n, wq, yq, sp) {
  const L = sp.wheelbase, yaw = STRIP_YAW + yq, [x0, z0] = D.at(0, wq);
  const lead = stripPos({ x: x0, z: z0, yaw, a: L * sp.cgFront, spec: sp, halfLen: sp.halfLen ?? L / 2 + 0.85, halfWid: sp.halfWid ?? (sp.track ?? 1.6) / 2 + 0.13 })[0];
  const [x, z] = D.at(n - lead, wq);
  return { x, z, yaw };
}
function linePose(car, lane) {
  const off = car.a - car.spec.wheelbase / 2;
  const [x, z] = D.at(-(off + car.halfLen) - 0.05, LANES[lane] + (Math.random() * 2 - 1) * LINE_JIT);
  // (and turned up to LINE_YAW either way, Martin 2 Dec: "a random tilt angle whether to the left or right within 2 degrees")
  return { x, z, yaw: STRIP_YAW + (Math.random() * 2 - 1) * LINE_YAW };
}

// inp(): what drives the car now ('kb', 'pad', 'wheel'), kept with a time on the board
// beep(kind): the start lights' sound ('pip', 'go': src/audio.js, as at Majoraadi's start)
// rec: a replay recorder (src/race/replay.js) for the run's drive; sendLine(trace, car, lane, res): it to the server
// goAway(city, k): over to that city's strip, a challenge from there taken (its key k: src/race/dragcall.js does the same where a city has no strip)
// onReplay(): REPLAY pressed on the result banner or the timeslip (main.js plays it: src/race/dragreplay.js)
export function createDrag({ makeStrip, makeWear = null, world, scene, place, toast, rec = null, sendLine = null, mp = null, canDrive = true, free = () => true, ready = () => true, wasd = () => false, carName = (id) => id, shadows = true, inp = () => null, beep = () => {}, inGarage = () => false, goStrip = null, goAway = null, onReplay = null, leaveReplay = null, replaying = () => false, others = () => null, touch = false, knock = null, phone = touch }) {
  const strip = makeStrip({ world, scene, shadows, sound: knock, phone });
  // the lanes worn where the runs went, and their tyre marks (src/race/dragline.js), all built before a run
  const lineGroup = makeWear ? new THREE.Group() : null;
  if (lineGroup) scene.add(lineGroup);
  const wear = makeWear?.(lineGroup, world) || null;
  const best = loadBest(), runs = loadRuns();
  const st = {
    phase: 'off',           // off, line (on the line, waiting), tree (the lights are running), run, done
    lane: 0, pin: null, go: 0, run: '', duel: null, cool: false, jump: false,
    choose: false,          // on the line and asked what for (COURSE.choose): nothing is said to the server yet
    solo: false,            // PRACTICE RUN picked there: a lane of our own, nobody paired with it
    said: false,            // the server told that we hold the lane (once the place around the line is ready)
    next: null,             // a challenge taken while one of the two is on a run: whom we race after it, by itself { id, name, on (it is theirs), at }
    callUntil: 0,           // come over from the other city after a yes to its challenge: our lane not said until its answer
    tA: 0, carA: 0, red: false, leave: null, prev: null, t: {}, v: {}, foul: false, dnf: false, res: null, lanes: [null, null], pairs: [],
    feedT: 0, lastD: 0, lastV: 0, stagedD: 0,
    series: null,           // the running score with the one we last raced: { opp (name, lower case), name, me, them, at }
  };
  // (a race of two: { id, lane, name, res } of the other driver; feed: their place as last heard and as drawn, dragfollow.js)
  const feed = new Map();
  // the others' runs seen on the tree (anyone's: practice or a race), by lane: { go, red, done, win }
  const shown = [null, null];
  const paired = new Set();          // (the others in a lane on the strip, any pair)
  // both cars as drawn from just before green to past the line, for the action replay (src/race/dragreplay.js)
  const tape = createDragTape(), tapeMine = new Float64Array(21);

  // ---- the HUD: the panel (top middle), the tree beside it, the question on the line, the timeslip
  const hudEl = document.querySelector('#hud');
  const panel = document.createElement('div');
  panel.id = 'drag';
  panel.className = 'hidden';
  panel.innerHTML = `<div class="lt"><span class="lbl">DRAG · <span class="ln"></span></span><b>0.000</b><span class="rt"></span></div>
    <div class="shift"><i></i><i></i><i></i><i></i><i></i></div>
    <div class="bars"><div class="me"><i></i></div><div class="op hidden"><i></i><span></span></div></div>
    <div class="lb"><span class="lbl">BEST <span class="car"></span></span><b class="best"></b></div><div class="lr hidden"></div><div class="msg"></div>`;
  hudEl.appendChild(panel);
  // (the panel's foot for the toasts to stay under it: A ON GREEN TO GO, 0–100 KM/H were drawn over its PRACTICE line,
  // Martin 2 Dec; style.css #toast with --dragb)
  if (typeof ResizeObserver === 'function') new ResizeObserver(() => { const r = panel.getBoundingClientRect(); document.body.style.setProperty('--dragb', `${Math.round(r.bottom)}px`); }).observe(panel);
  // (the reaction time beside the clock once the car is out of the stage beam, Martin 27 Nov: "show the reaction time
  // you got already during the run too")
  const elRt = panel.querySelector('.lt .rt');
  const showRt = (rt) => { elRt.textContent = rt == null ? '' : `R/T ${rt < 0 ? '−' : ''}${Math.abs(rt).toFixed(3)}`; elRt.classList.toggle('red', rt != null && rt < 0); };
  const elTime = panel.querySelector('.lt b'), elLane = panel.querySelector('.ln'), elBest = panel.querySelector('.best'), elCar = panel.querySelector('.car'), elMsg = panel.querySelector('.msg');
  // under this car's best, the strip's record in the same car and who holds it (Martin 4 Dec 2026: "show perhaps also the
  // record here in addition to my own best"); written only when it changes
  const elRec = panel.querySelector('.lr');
  let recShown = null;
  function showCarRec(id) {
    const r = (mp?.board?.drag?.allTime || []).find((x) => x?.car === id && Number.isFinite(x.ms));
    const h = r ? `<span class="lbl">RECORD</span><b>${(r.ms / 1000).toFixed(3)}</b><small>${escapeHtml(String(r.name || ''))}</small>` : '';
    if (h === recShown) return;
    recShown = h;
    elRec.innerHTML = h;
    elRec.classList.toggle('hidden', !h);
  }
  const leds = [...panel.querySelectorAll('.shift i')], barMe = panel.querySelector('.bars .me i'), barOp = panel.querySelector('.bars .op'), barOpI = barOp.querySelector('i'), barOpN = barOp.querySelector('span');
  // the gap back to the other car while ours leads a race of two (Martin 3 Dec 2026: "When i am leading in a drag race,
  // show me how far back the opponent is. like an arrow to 45 degrees back and to the other lane and meters"): beside
  // our car on their lane's side, the arrow down and over to it; its text written only when the shown figure changes
  const gapEl = document.createElement('div');
  gapEl.id = 'draggap';
  gapEl.className = 'hidden';
  gapEl.innerHTML = '<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M20 35V7M9 18 20 7l11 11"/></svg><span><b>0</b><small>M</small></span>';
  hudEl.appendChild(gapEl);
  const gapN = gapEl.querySelector('b');
  let gapShown = '', gapSide = '';
  function showGap(m, side) {
    if (m == null) { if (gapShown) { gapShown = ''; gapEl.classList.add('hidden'); } return; }
    const t = m < 10 ? m.toFixed(1) : String(Math.round(m));
    if (side !== gapSide) { gapSide = side; gapEl.className = side; }
    else if (!gapShown) gapEl.classList.remove('hidden');
    if (t !== gapShown) { gapShown = t; gapN.textContent = t; }
  }
  const treeEl = document.createElement('div');
  treeEl.id = 'dragtree';
  treeEl.className = 'hidden';
  // (two columns, the right lane's on the right as on the real tree; ours marked)
  const col = (l) => `<div class="col l${l}"><b class="pre"></b><b class="stg"></b><i class="a"></i><i class="a"></i><i class="a"></i><i class="g"></i><i class="r"></i></div>`;
  treeEl.innerHTML = `<div class="tree">${col(1)}${col(0)}</div><div class="rev"><div class="band"></div><div class="needle"></div><span>LAUNCH REVS</span></div><div class="gear">N</div>`;
  hudEl.appendChild(treeEl);
  const treeCols = [0, 1].map((l) => treeEl.querySelector(`.col.l${l}`));
  const revEl = treeEl.querySelector('.rev'), bandEl = treeEl.querySelector('.band'), needleEl = treeEl.querySelector('.needle'), gearEl = treeEl.querySelector('.gear');
  // phones: UP and DOWN under START RACE, by the left thumb, while the car has the strip's gearbox (Martin 2 Dec 2026:
  // "Let's give a shot of adding drag to mobile too. See the two button placements under start race for upshift and
  // downshift"); the place of the Roadster Rocket's BOOST, which never drag races
  const shiftPad = touch ? document.createElement('div') : null;
  if (shiftPad) {
    shiftPad.className = 'pad dragshift hidden';
    shiftPad.innerHTML = '<button data-ds="1" class="up">▲<small>SHIFT UP</small></button><button data-ds="-1" class="down">▼<small>SHIFT DOWN</small></button>';
    (document.querySelector('#touch') || hudEl).appendChild(shiftPad);
    shiftPad.addEventListener('pointerdown', (e) => {
      const b = e.target.closest('[data-ds]');
      if (!b) return;
      e.preventDefault();
      b.classList.add('held'); setTimeout(() => b.classList.remove('held'), 140);
      shift(Number(b.dataset.ds));
    });
  }
  const ask = document.createElement('div');
  ask.id = 'dragask';
  ask.className = 'hidden';
  // (leaving is the round ✕ in the corner, Backspace on a keyboard: Martin 3 Dec 2026, a LEAVE button wrapped onto a row
  // of its own on phones)
  ask.innerHTML = `<button class="x" data-drag="leave" title="Leave the line (Backspace)" aria-label="Leave the line">✕</button><h3>WAITING FOR AN OPPONENT</h3>${COURSE.choose ? '<div class="three hidden"><button data-drag="wait"></button><button data-drag="pick"></button><button data-drag="solo"></button></div>' : ''}<div class="btns"><button data-drag="practice">PRACTICE <kbd>P</kbd></button><button data-drag="pick" class="hidden">CHALLENGE</button></div>
    <div class="pick hidden"></div><p class="go"></p><p class="other"></p><p class="how"></p>`;
  hudEl.appendChild(ask);
  const elTitle = ask.querySelector('h3');
  const elOther = ask.querySelector('.other'), elHow = ask.querySelector('.how'), elGo = ask.querySelector('.go');
  // CHALLENGE while alone on the line (Martin 2 Dec 2026: "on the popup, add a button: CHALLENGE, which will popup the
  // tartu drivers (and perhaps actually also show tallinn ones ...) and you can choose from the list whom to challenge,
  // show which car they have and sort according to the same car first"): who can be asked, here and in the other city
  const pickBtn = ask.querySelector('.btns [data-drag="pick"]'), pickEl = ask.querySelector('.pick'), three = ask.querySelector('.three');
  const awayLists = () => { const o = mp?.online ? others() : null; return Array.isArray(o) ? o : o ? [o] : []; };
  const cityWord = (c) => NAMES[c] || String(c || '').toUpperCase();
  function pickList() {
    const mine = st.car?.spec?.id || '';
    const here = (mp?.drivers?.() || []).filter((p) => p.dg && p.id !== mp.id && !DRAG_NO_CARS.has(p.car) && !st.pairs.some((q) => q.some((l) => l?.id === p.id && l.run)))
      .map((p) => ({ k: `h:${p.id}`, name: p.name || '', car: p.car || '', city: HERE, home: 1 }));
    // (only pages that can take a drag race: the server says no to the rest, 'cannot')
    // (every other city heard from: two since Pärnu, 8 Dec 2026, each driver with the city to ask in)
    const away = awayLists().flatMap((o) => (o.list || []).filter((p) => p.name && p.dg && !DRAG_NO_CARS.has(p.car) && p.at !== 'garage')
      .map((p) => ({ k: `x:${o.city}:${p.name}`, name: p.name, car: p.car || '', city: cityWord(o.city), ct: o.city })));
    const by = (a, b) => (b.car === mine) - (a.car === mine) || (!!b.home - !!a.home) || a.name.localeCompare(b.name);
    return [...here, ...away].sort(by).slice(0, 40);
  }
  // (the list follows the drivers while it is open, 3 Dec 2026 test flow F36: a driver gone to an EV or onto a run
  // stayed on it; checked once a second, drawn again only when it changed)
  let pickSig = '', pickAt = 0;
  function pickTick(now) {
    if (now - pickAt < 1000 || pickEl.classList.contains('hidden')) return;
    pickAt = now;
    if (pickList().map((p) => p.k + p.car).join() !== pickSig) showPick(true);
  }
  function showPick(on) {
    pickEl.classList.toggle('hidden', !on);
    pickBtn.classList.toggle('on', on);
    ask.classList.toggle('picking', on);
    if (!on) return;
    const l = pickList(), mine = st.car?.spec?.id || '';
    pickSig = l.map((p) => p.k + p.car).join();
    pickEl.innerHTML = l.length ? `<p class="t">WHOM TO CHALLENGE · THE SAME CAR FIRST</p><div class="rows">${l.map((p) => `<button data-pk="${escapeHtml(p.k)}" data-nm="${escapeHtml(p.name)}"${p.ct ? ` data-ct="${escapeHtml(p.ct)}"` : ''}${p.car === mine ? ' class="same"' : ''}><b>${escapeHtml(p.name)}</b><span>${escapeHtml(CARS[p.car]?.short?.toUpperCase() || '')}${p.city ? ` · <i>${escapeHtml(p.city)}</i>` : ''}</span></button>`).join('')}</div>`
      : '<p class="t">NOBODY ELSE ONLINE TO CHALLENGE NOW</p>';
  }
  pickEl.addEventListener('click', (e) => {
    const b = e.target.closest('[data-pk]');
    if (!b) return;
    b.blur();
    const k = b.dataset.pk, nm = b.dataset.nm || '';
    showPick(false);
    if (k.startsWith('h:')) challenge(k.slice(2), nm); else challengeAway(nm, b.dataset.ct || '');
  });
  // after a run, while the car is at the strip and the slip is folded: one button back onto the start line (Martin 27
  // Nov: "if you have finished a run on the drag strip, then leave a nice clean button on the page to go back to
  // startline"); R does the same just after the run, H from anywhere within 2 km
  const backBtn = document.createElement('button');
  backBtn.id = 'dragback';
  backBtn.className = 'hidden';
  hudEl.appendChild(backBtn);
  let backKey = '', ranHere = false;
  backBtn.addEventListener('click', () => { backBtn.blur(); if (!again()) goLine(); });
  const slip = document.createElement('div');
  slip.id = 'dragslip';
  slip.className = 'hidden';
  hudEl.appendChild(slip);
  // The timeslip stays up until it is closed (Martin 27 Nov: "let the results stay up until someone closes them, clicks
  // somewhere else for instance, also always allow to reopen the slip, sort of fold it down when near drag"): a click
  // anywhere else folds it into a tab on the screen's right edge (not shown during a tree or a run), which opens it again.
  // Since Martin's word later that day ("keep the timeslip up. if i click anywhere else it minimizes it to the side, add
  // an x button on the side minimized view. i can only get rid of the drag slip by clicking the x. it needs to survive
  // moving between worlds"): only a ✕, on the slip or on its tab, puts it away; the tab goes wherever the car goes (H,
  // the track buttons, another circuit); and the start of a Majoraadi stage run, of a timed Toomemägi lap or of a race
  // puts it away too (closeSlip, from main.js).
  const slipTab = document.createElement('div');
  slipTab.id = 'dragsliptab';
  slipTab.className = 'hidden';
  slipTab.innerHTML = '<button class="x" data-tab="close" aria-label="Close the timeslip" title="Close the timeslip">✕</button><button class="open" data-tab="open" title="The last timeslip"><span>TIMESLIP</span></button>';
  hudEl.appendChild(slipTab);
  // The race of two's outcome, big in the middle of the screen once both runs are in, and a REMATCH button (Martin 28
  // Nov: "when finished a drag race, show in big if you won or lost and by how much and then have a button to restart
  // with the same opponent"). REMATCH puts us back on our line and asks the other driver (worker/drag.js passes it on
  // to them only, and only from their last opponent); they get the question here in its place, ACCEPT puts them on
  // their line and the race of two starts as any does, NO tells the asker.
  const won = document.createElement('div');
  won.id = 'dragwin';
  won.className = 'hidden';
  hudEl.appendChild(won);
  let wonKey = '';
  won.addEventListener('click', (e) => {
    const b = e.target.closest('[data-re]');
    if (!b) return;
    b.blur();
    // (pressed while the race's replay plays: one that puts us on a line ends the replay first; NO leaves it playing)
    if (['ask', 'new', 'yes', 'chyes'].includes(b.dataset.re)) leaveReplay?.();
    if (b.dataset.re === 'ask') rematch();
    else if (b.dataset.re === 'new') newOpponent();
    else if (b.dataset.re === 'replay') onReplay?.();
    else if (b.dataset.re === 'slip') { st.wonOff = st.run; showWon(performance.now()); openSlip(); }
    else if (b.dataset.re === 'yes') acceptRematch();
    else if (b.dataset.re === 'no') declineRematch();
    else if (b.dataset.re === 'chyes') answerChallenge(true);
    else if (b.dataset.re === 'chno') answerChallenge(false);
    else if (b.dataset.re === 'chx') takeBack();
    else if (b.dataset.re === 'nx') leaveNext();
    else if (b.dataset.re === 'ku') {
      const id = st.duel?.id;
      if (!id || !mp?.kudos(id)) return;
      b.classList.add('wait');
      b.classList.remove('sent'); void b.offsetWidth; b.classList.add('sent');
    }
  });
  let lastSlip = '';
  slipTab.addEventListener('click', (e) => {
    const b = e.target.closest('[data-tab]');
    if (!b) return;
    b.blur();
    if (b.dataset.tab === 'open') openSlip(); else closeSlip();
  });
  // (the race's result banner: a click anywhere else puts it away for that race and the drive goes on; the slip as it was,
  // Martin 2 Dec 2026. Not the phone's own driving pads, though: a tap on BRAKE or GAS after the finish took REMATCH,
  // REPLAY, SLIP and NEW away with it, Martin 3 Dec 2026, "clicked on brake and the options to rematch etc disappeared")
  const touchPads = document.getElementById('touch');
  addEventListener('pointerdown', (e) => { if (wonKey[0] === 'w' && !won.contains(e.target) && !touchPads?.contains(e.target) && !document.body.classList.contains('dragrp')) { st.wonOff = st.run; showWon(performance.now()); } }, true);
  addEventListener('pointerdown', (e) => { if (!slip.classList.contains('hidden') && !slip.contains(e.target) && !slipTab.contains(e.target) && !shiftPad?.contains(e.target)) foldSlip(); }, true);
  // (a click or tap anywhere outside the list and its button folds it: Martin 2 Dec 2026, "clicking somewhere outside the
  // challenge area should also minimize the players list")
  addEventListener('pointerdown', (e) => { if (!pickEl.classList.contains('hidden') && !pickEl.contains(e.target) && !e.target.closest?.('[data-drag="pick"]')) showPick(false); }, true);
  for (const el of [ask, slip]) el.addEventListener('click', (e) => {
    const b = e.target.closest('[data-drag]');
    if (!b) return;
    b.blur();
    if (b.parentElement === three && performance.now() - threeMoved < MOVED_MS) return;
    if (b.dataset.drag === 'pick') showPick(pickEl.classList.contains('hidden'));
    else if (b.dataset.drag === 'practice') practice();
    else if (b.dataset.drag === 'wait') waitHere();
    else if (b.dataset.drag === 'solo') practiceHere();
    else if (b.dataset.drag === 'leave') leave();
    else if (b.dataset.drag === 'again') again();
    else if (b.dataset.drag === 'replay') onReplay?.();
    else if (b.dataset.drag === 'fold') foldSlip();          // (the open slip's ✕ folds it, Martin 28 Nov: only the tab's ✕ puts it away)
  });
  const fader = document.createElement('div');
  fader.style.cssText = `position:fixed;inset:0;background:#0b0420;opacity:0;pointer-events:none;z-index:9000;transition:opacity ${FADE_S}s ease`;
  document.body.appendChild(fader);

  // ---- the boxes: a glowing frame round each lane's spot behind the line, and a column of light over it seen from afar
  const boxes = [];
  let boxQueued = false;
  function makeBoxes() {
    boxQueued = true;
    jobs.add(function* () {
      for (let l = 0; l < 2; l++) {
        const dm = (BOX_D0 + BOX_D1) / 2, len = BOX_D1 - BOX_D0, [x, z] = D.at(dm, LANES[l]), y = world.heightAt(x, z);
        // (a four-sided open tube, turned square to the strip)
        const tube = (hgt, map, op) => {
          const g = new THREE.CylinderGeometry(Math.SQRT1_2, Math.SQRT1_2, hgt, 4, 1, true).rotateY(Math.PI / 4).scale(len, 1, BOX_HW * 2);
          const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide, fog: false }));
          m.position.set(x, y + hgt / 2 - 0.05, z);
          m.rotation.y = D.YAW;
          m.renderOrder = 5;
          return m;
        };
        const ring = tube(BOX_H, ringTex(), 0.9), beam = tube(BEAM_H, beamTex(), 0.5);
        scene.add(ring, beam);
        boxes[l] = { ring, beam };
        yield;
      }
    }, 'drag boxes');
  }
  const ease = (m, to, dt) => {
    const d = to - m.material.opacity;
    if (d) m.material.opacity += Math.sign(d) * Math.min(Math.abs(d), Math.min(dt || 0.016, 0.05) * 3);
    m.visible = m.material.opacity > 0.004;
  };

  // a strip with halos of its own on the ground (malmistrip.js): both lit while a start place takes a car, ours alone while we stand
  // in it, and the free one beats where somebody waits on the other lane
  let haloAt = 0, waits = null;
  function showHalos(now) {
    if (now - haloAt > 400) {
      haloAt = now;
      const o = waiter();
      waits = o ? { name: o.name || 'SOMEBODY', lane: st.pairs.some((p) => p[0] === o) ? 0 : 1 } : null;
      strip.waits?.(waits);
    }
    const open = st.phase === 'off' || st.phase === 'done';
    for (let l = 0; l < 2; l++) strip.halo(l, open || (st.phase === 'line' && st.lane === l), !!waits && waits.lane !== l);
  }

  // ---- the lamps, on the strip's tree and on the panel's
  function lampsFor(lane, now) {
    const o = { pre: false, stage: false, amber: [false, false, false], green: false, red: false };
    const mine = lane === st.lane && st.phase !== 'off';
    // (in a lane ourselves: the other lane's lights only for our own opponent, never another pair's, Martin 3 Dec 2026:
    // "do not show the other pairings lights")
    const opp = st.phase !== 'off' && !mine ? st.duel?.id || st.lanes[lane]?.id : null;
    const sh = st.phase === 'off' || mine || (opp && shown[lane]?.id === opp) ? shown[lane] : null;
    const go = mine && (st.phase === 'tree' || st.phase === 'run' || st.phase === 'done') ? st.go : sh?.go;
    const held = mine ? st.phase === 'line' || st.phase === 'tree' : st.phase !== 'off' ? !!st.lanes[lane] : st.pairs.some((p) => p[lane]);
    o.pre = o.stage = held || (!!go && now < go + 1500);
    if (go) {
      const t = (now - go) / 1000;
      for (let k = 0; k < 3; k++) o.amber[k] = t >= -AMBER_S * (3 - k) && t < -AMBER_S * (2 - k);
      const red = mine ? st.red : !!sh?.red;
      o.red = red && t < 6;
      o.green = !red && t >= 0 && t < 6;
    }
    o.win = mine ? !!st.win && st.phase === 'done' : !!sh?.win;
    return o;
  }
  const lastTree = ['', ''];
  function showLamps(now) {
    for (let l = 0; l < 2; l++) {
      const o = lampsFor(l, now);
      strip.tree(l, o);
      const key = `${+o.pre}${+o.stage}${o.amber.map(Number).join('')}${+o.green}${+o.red}`;
      if (key === lastTree[l]) continue;
      lastTree[l] = key;
      const c = treeCols[l];
      c.querySelector('.pre').classList.toggle('on', o.pre);
      c.querySelector('.stg').classList.toggle('on', o.stage);
      c.querySelectorAll('.a').forEach((e, k) => e.classList.toggle('on', o.amber[k]));
      c.querySelector('.g').classList.toggle('on', o.green);
      c.querySelector('.r').classList.toggle('on', o.red);
    }
  }

  // ---- onto the line, off it
  // an electric car: not on the strip (dragrules.js DRAG_NO_CARS); says so once, true when refused
  function noCar(c = st.car) {
    if (!c || !DRAG_NO_CARS.has(c.spec.id)) return false;
    toast('DRAG STRIP · CARS WITH A GEARBOX ONLY, NO ELECTRIC CARS', 2600);
    return true;
  }
  function jumpTo(lane) {
    if (noCar()) { st.cool = true; return; }
    st.jump = true;
    fader.style.opacity = '1';
    setTimeout(() => {
      st.jump = false;
      requestAnimationFrame(() => { fader.style.opacity = '0'; });
      const c = st.car;
      if (!c || !free() || (st.phase !== 'off' && st.phase !== 'done')) return;
      st.phase = 'off';
      toLine(lane, keptLane() === lane);
    }, FADE_S * 1000 + 20);
  }
  // sure: what for is known already (a challenge taken, a rematch, RACE on somebody waiting): nothing is asked
  function toLine(lane, sure = false) {
    const c = st.car, pose = linePose(c, lane);
    st.placing = true;
    place(pose);
    st.placing = false;
    strip.standCones();
    st.phase = 'line'; st.lane = lane; st.pin = pose; st.cool = false;
    st.go = 0; st.run = ''; st.duel = null; st.red = false; st.leave = null; st.prev = null; st.t = {}; st.tc = {}; st.v = {}; st.foul = false; st.dnf = false; st.res = null; st.win = false; st.tA = 0; st.endMsg = null; st.wq = null; st.yq = null; st.sv = null;
    c.stick = true; c.neutral = true; c.stickRev = false; c.free = c.rpm;
    st.stagedD = stripPos(c)[0];
    foldSlip();
    st.choose = !!COURSE.choose && !sure; st.solo = false;
    showAsk();
    elMsg.textContent = '';
    showRt(null);
    // (the lane is taken on the server in update(), once the strip and the ground round it are ready: after a jump
    // from across the map the place loads first, so a race of two does not start while one of us cannot see it)
    st.said = false;
  }
  // off the strip's gearbox: the automatic again, in whatever gear the car is in (in neutral: first)
  function unstick() {
    const c = st.car;
    if (!c) return;
    if (c.neutral) c.gear = 1;
    c.stick = false; c.neutral = false; c.stickRev = false; c.reversing = false; c.dropRpm = undefined;
  }
  // A start place on a strip that asks first (COURSE.choose; Martin 26 Dec 2026, of Malmi: "you are given an option to wait
  // for others, challenge someone or practice run"): the car stands on the line, and the three are on the panel. Until one is
  // picked the server knows nothing of us, so nobody is paired with a driver who is still reading.
  // Somebody waiting on their own already: they are who the first button races.
  const waiter = () => { for (const p of st.pairs) { const l = p[0] || p[1]; if (l && !(p[0] && p[1]) && !l.run && !l.w && !l.s && l.id !== mp?.id) return l; } return null; };
  function waitHere() {
    if (st.phase !== 'line' || !st.choose) return;
    if (!mp?.online) { toast('NOT ONLINE NOW · A PRACTICE RUN WORKS', 2200); return; }
    const o = waiter();
    if (o) { raceWith(o.id); return; }
    st.choose = false;
    showAsk();
  }
  function practiceHere() {
    if (st.phase !== 'line' || !st.choose) return;
    st.choose = false; st.solo = true; st.autoP = performance.now();
    hideAsk();
    elMsg.textContent = 'PRACTICE';
  }
  // back to the three (a practice that was never started)
  function askAgain() {
    st.phase = 'line'; st.choose = true; st.solo = false; st.said = false; st.go = 0; st.run = '';
    showAsk();
  }
  // (while somebody waits there is only that race or a run alone, no choosing of others; Martin the same evening: "if race somebody
  // option is available then the choosing of someone else is not". The buttons left are wider, so for a moment after they
  // moved a click is not taken: it was meant for what stood there before)
  const MOVED_MS = 400;
  let threeSig = '', threeAt = 0, threeMoved = 0;
  function showThree(now = performance.now()) {
    if (!three) return;
    threeAt = now;
    const o = waiter(), n = mp?.online ? pickList().length : 0, on = !!mp?.online, sig = `${o?.id || ''}|${n}|${on}`;
    if (sig === threeSig) return;
    threeSig = sig;
    const car = o && CARS[mp?.carIdOf?.(o.id)]?.short?.toUpperCase();
    if (three.classList.contains('two') !== !!o) {
      three.classList.toggle('two', !!o);
      threeMoved = now;
      if (o) showPick(false);
    }
    const b = three.children, put = (e, t, sub) => { e.innerHTML = `<b>${t}</b><small>${sub}</small>`; };
    if (o) put(b[0], `RACE ${escapeHtml((o.name || 'THEM').toUpperCase())}`, `WAITING HERE NOW${car ? ` · ${escapeHtml(car)}` : ''}`);
    else put(b[0], 'WAIT FOR OTHERS', on ? 'WHOEVER COMES NEXT RACES YOU' : 'NOT ONLINE NOW');
    put(b[1], 'CHALLENGE SOMEONE', on ? n ? `${n} ONLINE NOW` : 'NOBODY ELSE ONLINE' : 'NOT ONLINE NOW');
    put(b[2], 'PRACTICE RUN', `ON YOUR OWN${touch ? '' : ' · P'}`);
    b[0].classList.toggle('race', !!o);
    b[0].classList.toggle('off', !on); b[1].classList.toggle('off', !n);
  }
  function leave() {
    if (st.phase !== 'line' && st.phase !== 'tree') return;
    if (st.phase === 'tree' && st.duel) { finishRun(true, 'LEFT THE LINE'); return; }
    st.phase = 'off'; st.pin = null; st.cool = true;
    unstick();
    hideAsk();
    mp?.dragSend({ t: 'drag', op: 'out' });
  }
  // our 'in' for the server: the lane, and after NEW OPPONENT the one not to be paired with
  // (and RACE on a driver waiting, from the live drag list (src/race/draglive.js): their pair, not the one waiting longest)
  function inMsg() { return { t: 'drag', op: 'in', l: st.lane, ...(st.solo ? { s: 1 } : {}), ...(st.avoid ? { x: st.avoid } : {}), ...(st.to ? { to: st.to } : {}) }; }
  // NEW OPPONENT under REMATCH (Martin 2 Dec 2026): back on the line for whoever waits or comes next, not the last one
  function newOpponent() {
    const o = st.duel;
    if (!o || (st.phase !== 'done' && st.phase !== 'off') || !free()) return;
    const id = o.id;
    if (!(st.phase === 'done' ? again(!st.duel, true) : goLine(st.car, false, false, -1, true))) return;
    if (st.phase !== 'line') return;
    st.avoid = id; st.reAsked = null; st.reFrom = null;
    toast('BACK ON THE LINE · FOR A NEW OPPONENT', 1800);
  }
  function practice() {
    if (st.phase === 'off' || st.phase === 'done') return 'off';     // (main.js puts the car on the line, then soon())
    if (st.phase !== 'line') return;
    if (st.choose) { practiceHere(); return; }
    if (!st.said) { toast('GETTING READY', 1500); return; }
    // (the other lane kept for a driver on their way, a challenge's or a rematch's: the race of two comes first)
    const o = st.lanes[1 - st.lane];
    if (o?.w) { toast(`${(o.name || 'THE OTHER DRIVER').toUpperCase()} ${o.g ? 'IS CHANGING CAR' : 'IS ON THE WAY'}`, 2000); return; }
    // (somebody in the other lane already: the race of two is about to start, not a practice, 2 Dec 2026)
    if (o && o.id !== mp?.id) { toast(`${(o.name || 'SOMEBODY').toUpperCase()} IS IN THE OTHER LANE · THE RACE STARTS`, 2000); return; }
    const wait = PRACTICE_WAIT[0] + Math.random() * (PRACTICE_WAIT[1] - PRACTICE_WAIT[0]);
    startTree(performance.now() + (wait + 3 * AMBER_S) * 1000, null, `p${Date.now() % 1e8}`);
    // (the others see the tree run for this lane)
    if (mp) mp.dragSend({ t: 'drag', op: 'solo', go: Math.round(mp.serverNow() + (st.go - performance.now())) });
  }
  function startTree(go, duel, run) {
    if (duel) { st.avoid = ''; st.lastOpp = duel.id; }
    st.phase = 'tree'; st.go = go; st.duel = duel; st.run = run; st.hinted = false;
    st.photoDue = false; st.photoTaken = false; st.photoMs = null;
    if (st.photoUrl) { URL.revokeObjectURL(st.photoUrl); st.photoUrl = ''; }
    if (duel) duel.car = mp?.carIdOf?.(duel.id) || '';
    tape.begin(run || `p${go}`);
    st.beepK = -1; showRt(null);
    foldSlip();                // (the tree where the slip was)
    st.limT = 0; st.limGear = 0; st.red = false; st.tA = 0; st.rt = null; st.leave = null; st.prev = null; st.t = {}; st.tc = {}; st.v = {}; st.foul = false; st.dnf = false; st.res = null; st.win = false; st.wq = null; st.yq = null; st.sv = null;
    hideAsk();
    elMsg.textContent = duel ? `VS ${duel.name || 'THE OTHER LANE'}` : 'PRACTICE';
    st.toldGo = false;
  }
  // A on the line: into first, the clutch dropped (before green, the hold too: a red light once it rolls out). Returns true when it was taken.
  function shift(dir) {
    const c = st.car;
    if (!c?.stick) return false;
    if (st.phase === 'line') {
      // (nothing runs yet: the car stays in neutral, revving)
      toast(st.choose ? waiter() ? 'RACE OR PRACTICE FIRST' : 'WAIT, CHALLENGE OR PRACTICE FIRST' : st.solo ? 'THE LIGHTS ARE COMING' : 'P FOR PRACTICE · OR WAIT FOR A CAR IN THE OTHER LANE', 2200);
      return true;
    }
    if (st.phase === 'tree') {
      if (dir < 0 || !c.neutral) return true;
      // (in the start procedure's hold too, Martin 3 Dec 2026: the car goes into gear and moves off at once, idle revs or
      // whatever it was revved to, and rolling out of the stage beam before green is a red light)
      const now = performance.now();
      stickShift(c, 1);
      // (the red light, if any, comes as the car leaves the stage beam: see the run in update())
      st.tA = now; st.carA = c.time; st.slow = 0; st.ct = c.time;
      st.phase = 'run'; st.pin = null;
      // (the drive written down from here, for the launches' tyre marks: Martin 2 Dec, "start logging drag tire marks")
      rec?.begin(c.time);
      return true;
    }
    stickShift(c, dir);
    return true;
  }

  // ---- the run's end, the timeslip
  function finishRun(dnf = false, why = '') {
    if (st.phase === 'done') return;
    st.dnf = dnf || !st.t.q;
    st.dnfWhy = st.dnf ? why || 'NO FINISH' : '';
    st.phase = 'done'; st.pin = null; st.doneAt = performance.now(); st.tapeDone = st.tapeT;
    st.cool = true;          // (a run over in its box, a no-start: out of the box and back in to go again, the timeslip stays)
    ranHere = true;
    unstick();
    const t = st.t, v = st.v;
    const rt = st.leave ? st.rt : null;
    const res = { rt, t60: t.f60, t330: t.f330, t8: t.e8, v8: v.e8, t1000: t.f1000, et: t.q, vq: v.q, red: st.red, foul: st.foul, dnf: st.dnf,
      // (for the race: from green to the finish line, the reaction and the run, R/T + ET)
      tot: !st.dnf && st.leave ? rt + t.q : null, wq: st.dnf ? null : st.wq, yq: st.dnf ? null : st.yq };
    st.res = res;
    // the drive to the server: to the finish line, or as far as the run went
    if (rec?.on) {
      const tr = res.dnf ? rec.cancel(5) : rec.finish(st.carA + (st.leave ? st.leave.t - st.carA + t.q : 0), st.ct ?? st.car.time, st.car);
      if (tr) sendLine?.(tr, st.car.spec.id, st.lane, pack(res));
    }
    // this car's best: a clean run (no red light, in its lane)
    const id = st.car.spec.id;
    // (what this run is set against on its slip, before it changes them: this car's best here and the strip's record,
    // Martin 3 Dec 2026: "show also the diff to the best my time with this car and diff to the best in general time")
    const rec0 = (mp?.board?.drag?.allTime || []).reduce((m, x) => (Number.isFinite(x?.ms) && (!m || x.ms < m.ms) ? x : m), null);
    st.gaps = { own: best[id]?.et ?? null, rec: rec0 ? { et: rec0.ms / 1000, name: String(rec0.name || ''), car: rec0.car } : null };
    let pb = false;
    if (!res.dnf && !res.red && !res.foul && (!best[id] || res.et < best[id].et)) {
      best[id] = { et: +res.et.toFixed(3), vq: Math.round(res.vq), rt: +rt.toFixed(3), at: new Date().toISOString() };
      saveBest(best);
      pb = true;
    }
    st.pb = pb;
    if (!res.dnf && !res.red && !res.foul) { runs.unshift({ car: id, ms: Math.round(res.et * 1000), at: new Date().toISOString(), inp: inp() }); runs.length = Math.min(runs.length, RUNS_KEPT); saveRuns(runs); }
    // (every run's figures to the server: a race of two's to the other page, a clean one onto the board, worker/drag.js)
    // (kept: said again with the run if the room restarts before it has judged the race, see 'welcome')
    st.endMsg = st.run ? { t: 'drag', op: 'end', run: st.run, r: pack(res), inp: inp(), ...(LAPS_STAY ? { nb: 1 } : {}) } : null;      // (nb: on no board, driftboards.js)
    if (st.endMsg) mp?.dragSend(st.endMsg);
    mp?.dragSend({ t: 'drag', op: 'out' });
    judge();
    st.slipFold = smallScreen();
    showSlip();
    if (st.slipFold) toast(`${st.verdict}${res.dnf ? '' : ` · ${fmt(res.et)}`} · TIMESLIP ON THE RIGHT`, 2600, { small: true });
  }
  // our run as the race takes it: the server's copy once back (in a race of two), our own till then
  const mineRes = () => (st.duel && st.sv ? st.sv : st.res);
  const pack = (r) => {
    const o = { red: r.red ? 1 : 0, foul: r.foul ? 1 : 0, dnf: r.dnf ? 1 : 0 };
    for (const k of ['rt', 'et', 't60', 't330', 't8', 't1000', 'tot']) o[k] = r[k] == null ? null : +r[k].toFixed(3);
    for (const k of ['v8', 'vq']) o[k] = r[k] == null ? null : Math.round(r[k]);
    o.wq = r.wq == null ? null : +r.wq.toFixed(2);
    o.yq = r.yq == null ? null : +r.yq.toFixed(3);
    return o;
  };
  // the race of two, once both runs are in: a red light loses (both red: the earlier one), then leaving the lane,
  // then not finishing; else the first over the line
  function judge() {
    const me = mineRes(), op = st.duel?.res;
    st.why = ''; st.wait = false; st.none = false;
    if (!st.duel) { st.win = !me.dnf && !me.red; st.verdict = me.dnf ? 'NO TIME' : me.red ? 'RED LIGHT' : st.pb ? 'NEW BEST' : 'PRACTICE'; return; }
    // (the other run still on: our own outcome now, the race's once theirs comes, Martin 2 Dec: a slip that said only
    // WAITING FOR THE OTHER LANE, its column empty, read as the race not having started)
    if (!op) { st.verdict = me.red ? 'RED LIGHT' : me.dnf ? 'NO TIME' : 'FINISHED'; st.wait = true; st.win = false; return; }
    const bad = (r) => (r.red ? 3 : 0) + (r.foul ? 2 : 0) + (r.dnf ? 1 : 0);
    let win;
    if (me.red && op.red) win = me.rt > op.rt;
    else if (bad(me) !== bad(op)) win = bad(me) < bad(op);
    // (to the thousandth the same: the same one wins on both pages, by id)
    else if (me.tot != null && op.tot != null) win = me.tot < op.tot || (me.tot === op.tot && String(mp?.id || '') < String(st.duel.id || ''));
    else win = false;
    st.win = win;
    st.verdict = win ? 'WIN' : me.red ? 'RED LIGHT' : 'LOSS';
    // (decided by a red light, a car out of its lane or one not finishing, rather than by the clock)
    const lost = win ? op : me;
    // (theirs said as a sentence, Martin 2 Dec: "THEIR OUT OF LANE")
    st.why = bad(me) === bad(op) ? '' : win ? (lost.red ? 'THEY JUMPED THE START' : lost.foul ? 'THEY LEFT THEIR LANE' : 'THEY DID NOT FINISH')
      : lost.red ? 'RED LIGHT' : lost.foul ? 'OUT OF LANE' : 'NO FINISH';
    // (neither finished: nobody won)
    st.none = !win && me.dnf && op.dnf && !me.red && !op.red;
    if (st.none) { st.verdict = 'NO WINNER'; st.why = 'NEITHER CAR FINISHED'; }
    st.margin = me.tot != null && op.tot != null ? Math.abs(me.tot - op.tot) : null;
    // (their figures never came and the server never echoed ours either: the connection was gone, not they; both pages
    // said YOU WON when both lost theirs in the same race, 3 Dec 2026 test flow F100, and the server counted neither)
    if (op.lost && !st.sv && mp) { st.win = false; st.none = true; st.verdict = 'NO RESULT'; st.why = 'THE CONNECTION WAS LOST'; st.margin = null; }
  }
  // The slip's columns are the lanes, the left lane's on the left (Martin 28 Nov: "always show left columns as LEFT LANE
  // and right column as RIGHT LANE (and highlight which is you)"); a run alone has its own lane's column only.
  // (lane 1 is the left lane, as the panel says)
  // this run's time against this car's best before it and the strip's record (green quicker, pink slower)
  function gapLine(r) {
    const g = st.gaps;
    if (!g || r.dnf || !Number.isFinite(r.et)) return '';
    const d = (x) => { const v = r.et - x, c = v < 0 ? 'up' : v > 0 ? 'dn' : ''; return `<b class="${c}">${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(3)}</b>`; };
    const own = g.own != null ? `<span>YOUR ${escapeHtml(st.car.spec.short.toUpperCase())} BEST <i>${g.own.toFixed(3)}</i> ${d(g.own)}</span>` : '';
    const rec = g.rec ? `<span>RECORD <i>${g.rec.et.toFixed(3)}</i><small> ${escapeHtml(g.rec.name)}${CARS[g.rec.car] ? ` · ${escapeHtml(CARS[g.rec.car].short)}` : ''}</small> ${d(g.rec.et)}</span>` : '';
    return own || rec ? `<p class="gap">${own}${rec}</p>` : '';
  }
  function slipRow(lbl, a, b, cls = '') {
    const me = `<td class="me">${a}</td>`, other = st.duel ? `<td>${b}</td>` : '';
    return `<tr${cls ? ` class="${cls}"` : ''}><th>${lbl}</th>${st.lane === 1 ? me + other : other + me}</tr>`;
  }
  // a small screen (Martin 2 Dec 2026: "in smaller screens collapse the time slip in the finish as it is taking a lot of
  // room. also find a way to format it for smaller screens a bit compactly"): the slip comes folded into its tab after a
  // run, and opened it is the compact one (the in-between splits left out, src/style.css #dragslip.small)
  const smallScreen = () => touch || innerHeight < 560;
  // the action replay of the run just over: written down (from just before green) and not yet given up
  const canReplay = () => !!onReplay && canDrive && tape.n >= 10 && !!st.res && tape.run === (st.run || `p${st.go}`);
  // its two cars' replays (dragreplay.js build): ours, and the other lane's in a race of two
  function replayData() {
    if (!canReplay()) return null;
    tape.end();
    const r = tape.build({ res: mineRes(), spec: st.car.spec }, st.duel ? { res: st.duel.res, spec: CARS[st.duel.car] } : null);
    if (!r) return null;
    return { ...r, me: { car: st.car.spec.id, name: mp?.name || 'YOU', res: mineRes() }, them: st.duel ? { car: st.duel.car, name: st.duel.name || 'THE OTHER LANE', res: st.duel.res } : null, lane: st.lane };
  }
  function showSlip() {
    const r = mineRes(), o = st.duel?.res || {}, id = st.car.spec.id, b = best[id];
    // under each name the car it drove (Martin 2 Dec)
    const carOf = (cid) => (CARS[cid] ? `<small class="car">${escapeHtml(CARS[cid].short)}</small>` : '');
    const name = st.duel ? escapeHtml(st.duel.name || 'OTHER') : '';
    // the other run not in yet: theirs still to come
    // (the photo finish, once taken: the finish line down its middle, the gap in time under it)
    const photo = st.duel && st.photoUrl ? `<figure class="photo"><img src="${st.photoUrl}" alt="Photo finish: the two cars at the finish line"><figcaption>PHOTO FINISH${!st.wait && st.margin != null ? ` · ${st.margin.toFixed(3)} S` : ''}</figcaption></figure>` : '';
    const waitFor = st.duel && st.wait ? `<p class="wait">WAITING FOR ${escapeHtml((st.duel.name || 'THE OTHER LANE').toUpperCase())}…</p>` : '';
    const q = (x) => `<b class="q">${x.dnf ? 'DNF' : fmt(x.et)}</b>`;
    const rt = (x) => (x.rt == null ? '–' : `${x.rt < 0 ? '−' : ''}${Math.abs(x.rt).toFixed(3)}`);
    // (the 1/4 mile's ET runs from the car leaving the line, as on a real slip; with the reaction: green to the finish,
    // what decides a race of two)
    const sum = (x) => (x.tot == null || x.dnf ? '–' : x.tot.toFixed(3));
    // (the race's winner by the clock, in a pill: first from green to the line)
    const both = st.duel?.res && !st.wait && r.tot != null && o.tot != null && !r.dnf && !o.dnf;
    const sumOf = (x, mine) => (both && !st.why && (mine ? st.win : !st.win) ? `<b class="q">${sum(x)}</b>` : sum(x));
    // (the quicker 1/4 mile lost: the start decided it, Martin 2 Dec, an M3's 16.511 beaten by a 22.299 that left 5.8 s
    // sooner. Said in so many words under the heading)
    let why = '';
    if (both && !st.why && r.et != null && o.et != null) {
      const [w, l, lName] = st.win ? [r, o, name.toUpperCase()] : [o, r, 'YOU'];
      if (l.et < w.et && l.rt != null && w.rt != null) why = `<p class="why">${lName} RAN THE QUICKER ${COURSE.dist} BUT LEFT ${(l.rt - w.rt).toFixed(3)} S LATER<br>FIRST FROM GREEN TO THE LINE WINS · R/T + ET</p>`;
    }
    slip.innerHTML = lastSlip = `<button class="x" data-drag="fold" aria-label="Fold the timeslip to the side" title="Fold to the right edge (its ✕ there puts it away)">✕</button><h3 class="${st.win ? 'win' : st.verdict === 'RED LIGHT' ? 'red' : ''}">${st.verdict}${!st.wait && st.margin != null ? ` <small>by ${st.margin.toFixed(3)} s</small>` : ''}</h3>${waitFor}${why}${photo}
      <table><thead>${slipRow('', `${laneName(st.lane)}<small>YOU</small>${carOf(id)}`, `${laneName(1 - st.lane)}<small>${name}</small>${carOf(st.duel?.car)}`).replace(/<(\/?)td/g, '<$1th')}</thead><tbody>
      ${slipRow('R/T', rt(r), rt(o))}
      ${slipRow('60 FT', fmt(r.t60), fmt(o.t60))}
      ${slipRow('330 FT', fmt(r.t330), fmt(o.t330), 'mn')}
      ${COURSE.short ? '' : slipRow('1/8 MILE', fmt(r.t8), fmt(o.t8)) + slipRow('KM/H', kmh(r.v8), kmh(o.v8), 'mn') + slipRow('1000 FT', fmt(r.t1000), fmt(o.t1000), 'mn')}
      ${slipRow(COURSE.dist, q(r), st.duel?.res ? q(o) : '–')}
      ${slipRow('TRAP KM/H', `<b>${kmh(r.vq)}</b>`, `<b>${kmh(o.vq)}</b>`)}
      </tbody><tbody class="sum">${slipRow('R/T + ET', sumOf(r, true), sumOf(o, false))}</tbody></table>
      ${gapLine(r)}<p class="pb">${st.car.spec.short.toUpperCase()} BEST · ${b ? `${b.et.toFixed(3)} @ ${b.vq} KM/H` : 'NO CLEAN RUN YET'}${r.foul ? ' · OUT OF LANE' : ''}${r.dnf && st.dnfWhy ? ` · ${st.dnfWhy}` : ''}</p>
      <div class="bt">${canReplay() ? '<button class="rp" data-drag="replay">▶ REPLAY</button>' : ''}<button data-drag="again">↺ BACK TO THE LINE <kbd>R</kbd></button></div>`;
    slip.classList.toggle('small', smallScreen());
    slip.classList.toggle('hidden', !!st.slipFold);
  }
  function foldSlip() { st.slipFold = true; slip.classList.add('hidden'); }
  const laneName = (l) => (l === 1 ? 'LEFT LANE' : 'RIGHT LANE');
  // the key that puts the car into first on the strip
  // (a controller's: its gear-up button)
  const gearKey = () => { const k = inp(); return touch ? 'SHIFT UP' : k === 'pad' || k === 'wheel' ? 'GEAR UP' : wasd() ? 'E' : 'A'; };
  // the one line that starts a run (Martin 2 Dec: "a quick line on the drag waiting area: A to upshift and start on green")
  const goLineText = () => { const k = gearKey(); return touch ? `<b>${k}</b> ON GREEN TO GO` : `<b>${k}</b> ON GREEN TO GO · <b>${k}</b> TO SHIFT UP`; };
  // a race of two about to start, still in its hold (see HOLD_S)
  // On a strip that asks first (COURSE.choose), whoever is still choosing stands on the line in no pair, so several may
  // stand in one place: such a car is not drawn for us where it stands in our own (it would be inside our car), nor in
  // the other one once a race of ours is made, and while we choose ourselves the one who waits is the one to see there.
  // 0 not drawn, null as ever (multiplayer.js)
  function crowded(id) {
    if ((st.phase !== 'line' && st.phase !== 'tree' && st.phase !== 'run') || st.duel?.id === id || st.lanes[1 - st.lane]?.id === id) return null;
    const p = mp?.remote(id)?.pose;
    if (!p) return null;
    const [d, s] = D.sv(p[0], p[1]);
    if (d < -14 || Math.abs(s) > 2 * STRIP.half) return null;
    if (d > HIDE_D) return paired.has(id) ? FADED : null;
    if (Math.abs(s - LANES[st.lane]) < STRIP.half || st.phase !== 'line') return 0;
    const w = st.choose ? waiter() : null;
    return w && w.id !== id ? 0 : null;
  }
  const holding = () => st.phase === 'tree' && !!st.duel && performance.now() < st.go - HOLD_S * 1000;
  // put away for good: no tab either, until the next run's slip
  function closeSlip() { if (!lastSlip) return; lastSlip = ''; slip.classList.add('hidden'); slipTab.classList.add('hidden'); }
  // the last slip again (its BACK TO THE LINE only while that run is the one just over)
  function openSlip() {
    if (!lastSlip) return;
    slip.innerHTML = lastSlip;
    st.slipFold = false;
    slip.classList.toggle('small', smallScreen());
    if (st.phase !== 'done') slip.querySelector('[data-drag="again"]')?.remove();
    slip.classList.remove('hidden');
  }
  // ---- the rematch
  // REMATCH: back on our line, and the question to the one we just raced
  function rematch() {
    const o = st.duel;
    if (!o || (st.phase !== 'done' && st.phase !== 'off') || !free()) return;
    const was = { id: o.id, name: o.name };
    // (they are not on a line: off driving somewhere, even far away, Martin 2 Dec 2026: "clicked rematch like 2 min after
    // the race and the other player drove somewhere away already, so it put me to the start ... if rematch is clicked,
    // then it is asked from the old driver still"): asked as a challenge, wherever they are, both put on the lines on
    // their yes, and we told of a no, no answer or their being gone
    // (still round the strip: the rematch question as before, us on the line at once and their lane kept)
    const pose = mp?.poseOf?.(was.id);
    const round = pose && Math.hypot(pose[0] - MID[0], pose[1] - MID[1]) < FINISH / 2 + 400;
    if (mp?.online && !round && !st.pairs.some((p) => p.some((l) => l?.id === was.id))) {
      if (challenge(was.id, was.name)) { st.chOut.re = true; st.wonOff = st.run; }
      return;
    }
    // (the sides swap at every rematch, Martin 2 Dec: "change sides every time a rematch happens with the same player";
    // the other driver's ACCEPT swaps theirs too)
    if (!(st.phase === 'done' ? again(true, true) : goLine(st.car, false, true))) return;
    if (st.phase !== 'line') return;
    st.reAsked = { ...was, at: performance.now() };
    st.reFrom = null;
    // (our lane, so the server keeps the other for them while they answer)
    mp?.dragSend({ t: 'drag', op: 're', id: was.id, l: st.lane });
    otherText();
  }
  // their question answered: ACCEPT onto our line (the same lane as before when it is free), NO back to them
  function acceptRematch() {
    const r = st.reFrom;
    st.reFrom = null;
    if (!r || !free()) return;
    if (!again(true, true)) goLine(st.car, false, true);
  }
  function declineRematch() {
    const r = st.reFrom;
    st.reFrom = null;
    if (r) mp?.dragSend({ t: 'drag', op: 'reno', id: r.id });
  }
  // ---- a challenge to a race of two, from the online list
  // ours to them (id, name): false when it could not go
  function challenge(id, name = '') {
    if (!canDrive || !mp?.online || !id || id === mp.id) return false;
    if (!free() || st.phase === 'tree' || st.phase === 'run') { toast('FINISH WHAT YOU ARE DOING FIRST', 2000); return false; }
    if (noCar()) return false;
    if (st.chOut?.id === id && performance.now() - st.chOut.at < 3000) return false;
    st.chOut = { id, name: name || mp.nameOf(id) || '', at: performance.now() };
    mp.dragSend({ t: 'drag', op: 'ch', id });
    return true;
  }
  // ours to a driver in another city, by name: on their yes they come over to this city's strip (worker/drag.js cht)
  // (ct: which city, as the list had them; none: the first city heard from, as before there were two others)
  function challengeAway(name, ct = '') {
    if (!canDrive || !mp?.online || !name) return false;
    if (!free() || st.phase === 'tree' || st.phase === 'run') { toast('FINISH WHAT YOU ARE DOING FIRST', 2000); return false; }
    if (noCar()) return false;
    const k = (Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2)).replace(/[^a-z0-9]/g, '').slice(0, 12).padEnd(8, '0');
    const to = ct || awayLists()[0]?.city || '', city = cityWord(to);
    st.chOut = { id: `x:${k}`, name, at: performance.now(), city };
    mp.dragSend({ t: 'drag', op: 'cht', name, k, ...(to ? { city: to } : {}) });
    return true;
  }
  function takeBack() {
    const c = st.chOut;
    st.chOut = null;
    if (c) mp?.dragSend({ t: 'drag', op: 'chx', id: c.id });
  }
  // the race that was to come after a run (st.next) called off by us
  function leaveNext() {
    const n = st.next;
    st.next = null;
    if (n) mp?.dragSend({ t: 'drag', op: 'chx', id: n.id });
  }
  // theirs answered: yes waits for the server, which puts both on their lines ('chgo')
  function answerChallenge(yes) {
    const c = st.chIn;
    st.chIn = null;
    if (!c) return;
    if (yes && noCar()) { mp?.dragSend({ t: 'drag', op: 'chno', id: c.id, why: 'busy' }); return; }
    if (yes && !free()) { toast('FINISH WHAT YOU ARE DOING FIRST', 2000); mp?.dragSend({ t: 'drag', op: 'chno', id: c.id, why: 'busy' }); return; }
    mp?.dragSend({ t: 'drag', op: yes ? 'chok' : 'chno', id: c.id });
    if (yes) toast(`TO THE DRAG STRIP${c.city ? ` IN ${NAMES[c.city]}` : ''}`, c.city ? 2000 : 1600);
    // (one from another city's strip, Tartu's and Helsinki's since that city's launch: over there, a moment after the yes has left)
    if (yes && c.city) setTimeout(() => goAway(c.city, c.id.slice(2)), 150);
  }
  // a question or notice ("CHALLENGE SENT · WAITING FOR", a challenge to us, a rematch asked) under whatever lap timer is up:
  // its best lines and CROSS THE LINE reach lower than the card's own place on a phone (Martin 3 Dec 2026: "bring lower").
  // Looked at again a few times a second while it shows, as the timer's lines come and go. The strip's own panel (clock,
  // BEST, RECORD) counts too: CHALLENGE SENT · WAITING FOR sat over its BEST and RECORD lines (Martin 4 Dec 2026: "bring
  // the drag challenge sent lower in case there are other elements up").
  let fitAt = 0;
  function fitAsk(now) {
    fitAt = now;
    let low = 0;
    for (const id of ['lap', 'lapsplit', 'velo', 'velosplit', 'drag']) {
      const el = document.getElementById(id);
      if (!el || el.classList.contains('hidden') || !el.offsetParent) continue;
      const r = el.getBoundingClientRect();
      if (r.height > 0 && r.bottom > low) low = r.bottom;
    }
    won.style.top = '';
    if (!low || document.body.classList.contains('dragrp')) return;
    const r = won.getBoundingClientRect();
    if (r.top < low + 14) won.style.top = `${Math.round(Math.max(8, Math.min(low + 14, innerHeight - r.height - 8)))}px`;
  }
  // The running score of back-to-back races with the same driver (Martin 4 Dec 2026: "show the score too. like 1-0 then
  // 2-0 then 3-1"), as the room kept it in the race's history entry (src/race/dragrules.js dragSeries, 'hist'): ours
  // first. Any race of two we are in sets it (a new opponent starts at 1-0 or 0-1); one our opponent drives with somebody
  // else ends it, as the room's own count does.
  function heardHist(e) {
    if (e?.k !== 'd' || !e.l?.[0] || !e.l?.[1]) return;
    const n = (x) => String(x?.name || '').toLowerCase(), me = n({ name: mp?.name });
    const k = n(e.l[0]) === me ? 0 : n(e.l[1]) === me ? 1 : -1;
    if (k < 0) {
      if (st.series && (n(e.l[0]) === st.series.opp || n(e.l[1]) === st.series.opp)) st.series = null;
      return;
    }
    if (!Array.isArray(e.sc) || !me) return;
    const o = e.l[1 - k];
    st.series = { opp: n(o), name: o.name, me: e.sc[k] | 0, them: e.sc[1 - k] | 0, at: performance.now() };
    if (st.phase === 'line') otherText();
  }
  // the score with this driver (by name), while the series goes on; '' when there is none
  function seriesWith(name) {
    const s = st.series;
    if (!s || !name || String(name).toLowerCase() !== s.opp || performance.now() - s.at > SERIES_GAP) return '';
    return s.me + s.them ? `${s.me}–${s.them}` : '';      // (0-0 after a race nobody won: nothing to say yet)
  }
  const seriesTag = (name) => { const sc = seriesWith(name); return sc ? ` · SERIES <b class="sc">${sc}</b>` : ''; };
  // the score on the race's outcome card (Martin 4 Dec 2026: "make the series number bigger with that white text with
  // neon shading ... remove the text series and show me and my score and then the name of my opponent and their score":
  // ME over ours on the left, their name (and the thumbs up) over theirs on the right, a dash between the two numbers)
  function scoreBlock(name) {
    if (!seriesWith(name)) return '';
    const s = st.series;
    return `<div class="vs score"><span class="nm me">ME</span><span class="nm op"><b>${escapeHtml(name)}</b>${kuBtn()}</span>
      <b class="n me">${s.me}</b><i class="n">–</i><b class="n op">${s.them}</b></div>`;
  }
  // a thumbs up for the one we just raced, after their name on the outcome (Martin 4 Dec 2026: "allow me to give thumbs
  // up after drag finish to opponent"): the same as the online list's and the race results' (src/kudos.js, the sign in
  // their back window), for a driver still online and never in stealth; faint for 30 s after one, and for the rest of
  // the day once KUDOS_PAIR went to them (src/net/kudosrules.js, the server holds to the same). '' none, 'w' faint, 'k'
  function kuState() {
    const id = st.duel?.id;
    if (!id || !mp?.online || mp.stealth || mp.nameOf(id) == null) return '';
    return mp.kudosWait(id) > 0 ? 'w' : 'k';
  }
  function kuBtn() {
    const k = kuState();
    return k ? `<button class="ku${k === 'w' ? ' wait' : ''}" data-re="ku" aria-label="Thumbs up" title="Thumbs up">${THUMB}</button>` : '';
  }
  // the banner: the race just over (YOU WON / YOU LOST, by how much, REMATCH), or the other driver's question
  function showWon(now) {
    if (st.reFrom && now - st.reFrom.at > RE_WAIT) st.reFrom = null;
    if (st.reAsked && now - st.reAsked.at > RE_WAIT) st.reAsked = null;
    if (st.chIn && now - st.chIn.at > CH_WAIT) st.chIn = null;
    if (st.chOut && now - st.chOut.at > (st.chOut.way ? AWAY_WAIT : CH_WAIT)) { toast(`NO ANSWER FROM ${(st.chOut.name || 'THEM').toUpperCase()}`, 2200); st.chOut = null; }
    const at = st.car && Math.hypot(st.car.x - MID[0], st.car.z - MID[1]) < NEAR_M;
    const runs = st.phase === 'tree' || st.phase === 'run' || st.jump;
    const chal = !!st.chIn && canDrive && !runs;
    const res = st.phase === 'done' && !!st.duel?.res && !st.jump && st.wonOff !== st.run;
    // (our challenge taken, its driver on the way for a minute or two: the result of the race just driven first)
    const sent = !chal && !!st.chOut && canDrive && !runs && !(st.chOut.way && res);
    const asked = !chal && !sent && st.reFrom && canDrive && at && (st.phase === 'done' || st.phase === 'off' || st.choose) && !st.jump;
    const over = !chal && !sent && !asked && res;
    // (a race that comes by itself after somebody's run: said until it does; on the result card too, below)
    if (st.next && now - st.next.at > NEXT_WAIT) st.next = null;
    const next = !chal && !sent && !asked && !over && !!st.next && canDrive && !runs;
    const ready = holding();
    let key = '';
    if (ready) key = `r${st.run}`;
    else if (chal) key = `c${st.chIn.id}`;
    else if (sent) key = `s${st.chOut.id}${st.chOut.way ? 'w' : ''}`;
    else if (asked) key = `q${st.reFrom.id}`;
    else if (over) key = `w${st.run}${st.win}${st.verdict}${st.why}${canReplay()}${!!lastSlip}${kuState()}${seriesWith(st.duel.name)}|${st.next?.id || ''}`;     // (judged again when the other's figures come late)
    else if (next) key = `n${st.next.id}${st.next.on ? 'o' : ''}`;
    if (key === wonKey) { if (key && 'csqn'.includes(key[0]) && now - fitAt > 400) fitAsk(now); return; }
    wonKey = key;
    won.classList.toggle('hidden', !key);
    won.style.top = '';
    // (the outcome up: BACK TO THE LINE away under it, and on phones the folded slip's tab, which sat over the card: the
    // card has a TIMESLIP button there instead. Martin 3 Dec 2026: the buttons were on top of one another on a phone)
    document.body.classList.toggle('dragres', key[0] === 'w');
    if (!key) return;
    if (ready) {
      won.className = 'ready';
      won.innerHTML = `<h2>GET READY</h2><p class="by">START PROCEDURE</p>
        <p class="vs">VS <b>${escapeHtml(st.duel.name || 'THE OTHER LANE')}</b>${seriesTag(st.duel.name)} · REV IT UP IN NEUTRAL</p><p class="go">${goLineText()}</p>`;
      return;
    }
    if (chal) {
      won.className = 'ask';
      const cn = CARS[st.chIn.car]?.short?.toUpperCase() || '';
      const re = st.lastOpp === st.chIn.id;      // (the one we last raced: their REMATCH from wherever we are)
      won.innerHTML = `<p class="vs"><b>${escapeHtml(st.chIn.name || 'SOMEBODY')}</b> ${re ? `WANTS A REMATCH${seriesTag(st.chIn.name)}` : `CHALLENGES YOU TO A DRAG RACE${st.chIn.city ? ` IN ${NAMES[st.chIn.city]}` : ''}`}${cn && !re ? ` · ${escapeHtml(cn)}` : ''}</p>
        <div class="btns"><button data-re="chyes">ACCEPT</button><button data-re="chno" class="no">NO</button></div>`;
      fitAsk(now);
      return;
    }
    if (sent) {
      won.className = 'ask sent';
      const c = st.chOut;
      won.innerHTML = `<p class="vs">${c.way ? `<b>${escapeHtml(c.name || 'THEY')}</b> SAID YES · ON THE WAY FROM ${escapeHtml(c.city || 'THE OTHER CITY')}` : `${c.re ? 'REMATCH ASKED' : 'DRAG RACE CHALLENGE SENT'} · WAITING FOR <b>${escapeHtml(c.name || 'THEM')}</b>${c.city ? ` · ${escapeHtml(c.city)}` : ''}`}</p>
        <div class="btns"><button data-re="chx" class="no">TAKE IT BACK</button></div>`;
      fitAsk(now);
      return;
    }
    if (asked) {
      won.className = 'ask';
      won.innerHTML = `<p class="vs"><b>${escapeHtml(st.reFrom.name || 'THE OTHER DRIVER')}</b> WANTS A REMATCH${seriesTag(st.reFrom.name)}</p>
        <div class="btns"><button data-re="yes">ACCEPT</button><button data-re="no" class="no">NO</button></div>`;
      fitAsk(now);
      return;
    }
    if (next) {
      won.className = 'ask sent';
      won.innerHTML = `<p class="vs"><b>${escapeHtml(st.next.name || 'THE OTHER DRIVER')}</b> ${st.next.on ? 'IS ON A RUN' : 'IS HERE'} · YOU RACE NEXT</p>
        <div class="btns"><button data-re="nx" class="no">CALL IT OFF</button></div>`;
      fitAsk(now);
      return;
    }
    won.className = st.win ? 'win' : 'loss';
    const by = st.why || (st.margin != null ? `BY ${st.margin.toFixed(3)} S` : '');
    won.innerHTML = `<h2>${st.win ? 'YOU WON' : st.verdict === 'NO RESULT' ? 'NO RESULT' : st.none ? 'NO WINNER' : 'YOU LOST'}</h2>${by ? `<p class="by">${by}</p>` : ''}
      ${scoreBlock(st.duel.name) || `<p class="vs">VS <b>${escapeHtml(st.duel.name || 'THE OTHER LANE')}</b>${kuBtn()}</p>`}
${st.next ? `<p class="by nx"><b>${escapeHtml(st.next.name || 'THE OTHER DRIVER')}</b> IS HERE · YOU RACE NEXT</p>` : ''}
      <div class="btns col">${st.next ? '' : '<button data-re="ask">↺ REMATCH</button>'}${canReplay() ? '<button class="rp" data-re="replay" aria-label="Replay">▶<i> REPLAY</i></button>' : ''}${touch && lastSlip ? '<button class="no sl" data-re="slip">SLIP</button>' : ''}${st.next ? '<button class="no" data-re="nx">CALL IT OFF</button>' : '<button class="no" data-re="new" aria-label="New opponent">NEW<i> OPPONENT</i></button>'}</div>`;
  }
  function showAsk() {
    ask.classList.remove('hidden');
    if (three) {
      three.classList.toggle('hidden', !st.choose);
      ask.classList.toggle('choose', st.choose);
      showPick(false);
      if (st.choose) { threeSig = ''; showThree(); }
    }
    const up = wasd() ? 'E' : 'A';
    elGo.innerHTML = goLineText();
    if (touch) elHow.innerHTML = 'REV IT IN NEUTRAL WITH GAS · <b>SHIFT UP</b> PUTS IT IN GEAR: ON GREEN, NOT BEFORE · THEN <b>SHIFT UP</b> AND <b>SHIFT DOWN</b>';
    else elHow.innerHTML = `REV IT IN NEUTRAL WITH THE THROTTLE · <b>${up}</b> PUTS IT IN GEAR: ON GREEN, NOT BEFORE · THEN <b>${up}</b> UP, <b>${wasd() ? 'Q' : 'Z'}</b> DOWN`;
    otherText();
  }
  function hideAsk() { ask.classList.add('hidden'); }
  function otherText() {
    if (st.choose) {
      const t = `${COURSE.name} · ${COURSE.dist}`;
      if (elTitle.textContent !== t) elTitle.textContent = t;
      elOther.textContent = '';
      return;
    }
    const o = st.lanes[1 - st.lane], r = st.reAsked;
    const alone = !o && !r && canDrive && !!mp?.online;
    if (alone === pickBtn.classList.contains('hidden')) pickBtn.classList.toggle('hidden', !alone);
    if (!alone && !pickEl.classList.contains('hidden')) showPick(false);
    // (the title says what the line is waiting for, Martin 3 Dec 2026: "change ready for a drag race to waiting for opponent";
    // with somebody in or on the way to the other lane, or a rematch asked, it is a race about to be)
    const title = !o && !r ? 'WAITING FOR AN OPPONENT' : 'READY FOR A DRAG RACE?';
    if (elTitle.textContent !== title) elTitle.textContent = title;
    if ((!o || o.w) && r && (!o || o.id === r.id)) { elOther.innerHTML = `REMATCH ASKED · WAITING FOR <b>${escapeHtml(r.name || 'THE OTHER DRIVER')}</b>${seriesTag(r.name)}`; return; }
    // (alone on the line: no line under the hint, Martin 3 Dec 2026, "remove the two bottom rows of text in the waiting
    // for opponent pill"; the title says it already)
    elOther.innerHTML = o ? `<b>${escapeHtml(o.name || 'SOMEBODY')}</b> ${o.g ? 'IS CHANGING CAR' : o.w ? 'IS ON THE WAY TO THE OTHER LANE' : 'IS IN THE OTHER LANE'}${seriesTag(o.name)}` : '';
  }
  // the DRAG STRIP button, H, DRIVE with ÜLENURME picked, BACK TO THE LINE away from the line: onto the line of a free lane
  // sure: the caller has seen to the rest of free() itself (out of a race, off a stage run, not watching: main.js goDrag)
  // swap: the other lane than the last one (a rematch); with both lanes free and no lane of ours, either at random
  // (Martin 2 Dec: "when nobody is on the start line waiting, put the player randomly to either left or right")
  // want: that lane (a challenge's, kept for us on the server)
  // set: what for is known (toLine); a rematch and a lane kept for us always are
  function goLine(car = st.car, sure = false, swap = false, want = -1, set = swap || want === 0 || want === 1) {
    if (car) st.car = car;          // (DRIVE with ÜLENURME picked: before the first frame of driving)
    st.held = false;
    if (!canDrive || !st.car || !(sure || free())) return false;
    if (noCar()) {
      // (out of the garage in an electric car with a lane kept for us: given up, so the other does not wait on for it)
      if (keptLane() >= 0) mp?.dragSend({ t: 'drag', op: 'out' });
      return true;
    }
    st.avoid = '';                  // (NEW OPPONENT sets it again after)
    st.to = '';                     // (and RACE on a waiting driver: raceWith)
    // (a lane kept for us, a challenge's or a rematch's: that one, whichever way we come, 2 Dec 2026)
    const kept = keptLane();
    if (want !== 0 && want !== 1) want = kept;
    set ||= kept >= 0;
    if ((want === 0 || want === 1) && st.phase === 'line' && st.lane === want) {   // (there already)
      if (st.choose && set) { st.choose = false; showAsk(); }
      return true;
    }
    // (H during or after a practice run: the other lane, as R after one, Martin 2 Dec: "clicking H after or during drag
    // always puts me right")
    if (!swap && !st.duel && (st.phase === 'tree' || st.phase === 'run' || st.phase === 'done')) swap = true;
    // (the lanes are shared, every race its own pair: a lane opposite somebody waiting alone races them)
    const lane = want === 0 || want === 1 ? want : st.phase !== 'off' && !swap ? st.lane : swap ? 1 - st.lane
      : waiting(0) ? 0 : waiting(1) ? 1 : st.phase === 'off' ? (Math.random() < 0.5 ? 0 : 1) : 0;
    if (st.phase === 'run' || st.phase === 'tree') cancel();
    st.phase = 'off';
    toLine(lane, set);
    return true;
  }
  // RACE on a driver waiting alone on a line (the live drag list, src/race/draglive.js, Martin 3 Dec 2026): onto the other
  // line of their pair from wherever we are, and the server told whom we came for
  function raceWith(id) {
    if (!canDrive || id === mp?.id) return false;
    const p = st.pairs.find((x) => (x[0]?.id === id && !x[1]) || (x[1]?.id === id && !x[0]));
    const w = p && (p[0] || p[1]);
    if (!w || w.run || w.w) { toast('NOBODY WAITING THERE NOW', 1800); return false; }
    const k = p[0] ? 0 : 1;
    const ok = goStrip ? goStrip(1 - k) : goLine(st.car, false, false, 1 - k);
    if (!ok) return false;
    st.to = id;
    // (on that line already, our lane held: said again, now with whom we came for)
    if (st.phase === 'line' && st.lane === 1 - k && st.said) mp?.dragSend(inMsg());
    return true;
  }
  // the lane kept for us on the server (a challenge taken, a rematch asked of us), or -1
  function keptLane() { return st.phase === 'line' && !st.choose ? -1 : st.lanes.findIndex((l) => l?.id === mp?.id && l.w); }
  // a pair with a driver alone on the other line, not on a run nor kept for anyone: pulling in at lane l races them
  function waiting(l) { return st.pairs.some((p) => !p[l] && p[1 - l] && !p[1 - l].run && !p[1 - l].w && !p[1 - l].s && p[1 - l].id !== mp?.id); }
  // R on the strip but off its line (the garage, another car, a jump put us out of the lane where we stood, Martin
  // 2 Dec 2026: "started a drag, went to garage chose a different car and then pressed R which put me to some gravel
  // road", the car's way back being empty after the change): back onto the line, the same lane
  function lineAgain() {
    if (st.phase !== 'off' || !canDrive || !st.car || !free() || st.jump) return false;
    const [d, w] = stripPos(st.car);
    if (d < -COURSE.behind || d > FINISH + 400 || Math.abs(w) > 30 || Math.abs(st.car.vx) > 8) return false;
    return goLine(st.car, false, false, st.lane === 0 || st.lane === 1 ? st.lane : -1, false);
  }
  // R after a run: straight back onto the line in the same lane, or the other
  // (after a practice run the other lane each time, Martin 2 Dec: "doing practice runs puts me in the same lane all the
  // time, perhaps do one at a time there as well")
  function again(swap = !st.duel, set = false) {
    // (R in a run or its tree, 3 Dec 2026 test flow F74: the run ends as no finish and back on the line, not to the
    // last spot on the road, which put the car off the strip with its run cancelled)
    if ((st.phase === 'run' || (st.phase === 'tree' && st.go && performance.now() > st.go - 200)) && free()) finishRun(true, 'BACK TO THE LINE');
    if (st.phase !== 'done' || !free()) return false;
    if (noCar()) return true;
    st.avoid = '';
    // (a lane kept for us, a rematch asked of us: that one)
    const k = keptLane(), lane = k >= 0 ? k : swap ? 1 - st.lane : st.lane;
    st.phase = 'off';
    toLine(lane, set || k >= 0);
    return true;
  }
  // The garage while on the line (Martin 2 Dec 2026: "when accepting a challenge and going to the garage waiting for
  // lights, i am automatically pulled out of the race"): our lane kept on the server for a while (worker/drag.js 'hold',
  // no race starts meanwhile), and DRIVE out of the garage puts the car back on that line (src/main.js startDriving)
  // (and in a race of two's start procedure until just before green, Martin 4 Dec 2026: "if i agree rematch then allow me
  // to change car until lights out": the race is called off on the server, both lanes kept, the other waits on their line
  // with "<name> IS CHANGING CAR", and the race starts again, its series going on, once we are back in whatever car)
  function garage() {
    if (!mp?.online || st.lanes[st.lane]?.id !== mp.id) return false;
    const line = st.phase === 'line' && (st.said || !!st.lanes[st.lane]?.w);
    const tree = st.phase === 'tree' && !!st.duel && !!st.run && !st.tA && performance.now() < st.go - GARAGE_LATE_S * 1000;
    if (!line && !tree) return false;
    mp.dragSend({ t: 'drag', op: 'hold', ...(tree ? { run: st.run } : {}) });
    unstick();
    if (tree) {
      for (let k = 0; k < 2; k++) if (shown[k]?.run === st.run) shown[k] = null;
      tape.end();
      st.lastOpp = st.duel.id;
      st.go = 0; st.run = ''; st.duel = null; st.pin = null;
      elTime.textContent = '0.000'; elMsg.textContent = ''; showRt(null);
    }
    // (off the line now: the car no longer held on it. An electric car picked meanwhile does not go back onto the line, and
    // the pin left over held it there through TOOMEMÄGI, H and every jump, Martin 4 Dec 2026)
    st.phase = 'off'; st.held = true; st.autoP = 0; st.pin = null;
    hideAsk();
    return true;
  }
  function cancel(why) {
    st.held = false;
    if (st.phase === 'off') return;
    const was = st.phase;
    if (was === 'line' && st.choose) why = '';      // (nothing was on yet)
    st.choose = false;
    // (a run left by a jump elsewhere, the garage or another car: its slip is folded into its tab, not opened over
    // wherever the car was put, the Majoraadi line's lights say, 29 Nov 2026)
    if (was === 'run' || (was === 'tree' && st.duel)) { finishRun(true, 'RUN LEFT'); foldSlip(); return; }
    st.pin = null;
    if (was !== 'done') { unstick(); mp?.dragSend({ t: 'drag', op: 'out' }); }
    st.phase = 'off';
    hideAsk();                 // (the timeslip stays as it is: it goes with the car)
    if (why && was !== 'done') toast(why, 2200);
  }

  // ---- the server's word (worker/drag.js)
  function message(m) {
    const now = performance.now();
    const local = (t) => now + (t - (mp ? mp.serverNow() : Date.now()));
    if (m.op === 'welcome') {
      // (online again, or the server restarted: it hears the lanes from the pages again; who holds one comes next)
      st.lanes = [null, null]; st.pairs = []; paired.clear();
      st.next = null;         // (said again where it still stands: worker/drag.js back)
      if (st.phase === 'line' && st.said) mp?.dragSend(inMsg());
      // (and whom we last raced: a restart forgets it, and a REMATCH asked after went nowhere, 3 Dec 2026)
      if (st.lastOpp) mp?.dragSend({ t: 'drag', op: 'last', id: st.lastOpp });
      // (and our run, when the room restarted in the middle of it (a deploy): it forgot the pair, the run and its history
      // entry, and the other driver's feed and figures stopped coming; Martin 3 Dec 2026, TurboHedgehog's car vanished just
      // before the finish and the slip waited for him: worker/drag.js resume puts it back. After the line too while the
      // race is not judged yet: our figures, sent while there was no connection, again)
      const open = st.phase === 'tree' || st.phase === 'run' || (st.phase === 'done' && st.duel && st.endMsg && (!st.duel.res || !st.sv) && now - st.doneAt < 60000);
      if (open && st.run && mp) {
        mp.dragSend({ t: 'drag', op: 'back', run: st.run, l: st.lane, go: Math.round(mp.serverNow() + (st.go - now)), opp: st.duel?.id || '', on: st.duel?.name || '' });
        if (st.phase === 'done') { mp.dragSend(st.endMsg); mp.dragSend({ t: 'drag', op: 'out' }); }
      }
    } else if (m.op === 'lanes' && Array.isArray(m.p)) {
      // the races on the strip, a pair of lanes each; ours is st.lanes (none: both empty)
      const one = (x) => (x && typeof x.id === 'string' ? { id: x.id, name: String(x.name || ''), run: x.run || '', w: !!x.w, g: !!x.g, s: !!x.s, u: !!x.u } : null);
      st.pairs = m.p.slice(0, 100).filter(Array.isArray).map((p) => [one(p[0]), one(p[1])]);
      st.lanes = st.pairs.find((p) => p[0]?.id === mp?.id || p[1]?.id === mp?.id) || [null, null];
      paired.clear();
      for (const p of st.pairs) for (const l of p) if (l && l.id !== mp?.id) paired.add(l.id);
      if (st.phase === 'line') otherText();
    } else if (m.op === 'off' && typeof m.run === 'string') {
      // (the strip's tree: that race's lights gone)
      for (let k = 0; k < 2; k++) if (shown[k]?.run === m.run) shown[k] = null;
      // (our race of two called off: the other driver was off on a practice run already) back to the line, or, run
      // already, theirs counts as no finish
      if (st.duel && st.run === m.run) {
        const nm = (st.duel.name || 'THE OTHER DRIVER').toUpperCase();
        if (st.phase === 'tree' && !st.tA) {
          st.phase = 'line'; st.duel = null; st.go = 0; st.run = '';
          elTime.textContent = '0.000'; elMsg.textContent = ''; showRt(null); showAsk();
          toast(m.why === 'garage' ? `START HELD · ${nm} IS CHANGING CAR` : `RACE OFF · ${nm} WAS ON A PRACTICE RUN`, 2600);
        } else if (!st.duel.res) { st.duel.res = { dnf: 1, red: 0, foul: 0, rt: null, tot: null }; if (st.phase === 'done') { judge(); showSlip(); } }
      }
    } else if (m.op === 'swap' && (m.l === 0 || m.l === 1)) {
      // (our last opponent waits in the lane we took, or a lane is kept for us in the other: over to it, Martin 2 Dec
      // 2026: one pressed BACK TO THE LINE, the other REMATCH, and both stood in the left lane)
      if (st.phase === 'line' && st.lane !== m.l && free()) {
        goLine(st.car, true, false, m.l);
        const nm = String(m.name || mp?.nameOf(m.id) || '').toUpperCase();
        toast(nm ? `TO THE OTHER LANE · ${nm} IS WAITING` : 'TO THE OTHER LANE', 2200);
      }
    } else if (m.op === 'no') {
      // (an electric car, or the strip full: PAIRS_MAX races on at once)
      if (st.phase === 'line' && m.l === st.lane) { cancel(); toast(m.why === 'full' ? 'THE DRAG STRIP IS FULL · TRY AGAIN SOON' : 'THAT LANE IS TAKEN', 2000); }
    } else if (m.op === 'go' && Array.isArray(m.l) && Number.isFinite(m.go)) {
      const go = local(m.go);
      const mine = m.l.indexOf(mp?.id);
      // (the strip's tree shows our own race while we are on a line, else whichever started last)
      // (after our own race too: its lights, never the next pair's ambers, Martin 3 Dec 2026)
      const ours = st.phase === 'off' || mine >= 0;
      if (ours) for (let k = 0; k < 2; k++) if (m.l[k] && m.l[k] !== mp?.id) shown[k] = { go, id: m.l[k], run: m.run, red: false, win: false };
      // (our practice as the server started it: its name for the run, which our figures go back under)
      if (mine >= 0 && !m.l[1 - mine] && (st.phase === 'tree' || st.phase === 'run') && !st.duel && mine === st.lane) { if (tape.run === (st.run || `p${st.go}`)) tape.rename(m.run); st.run = m.run; }
      // a race of two that we are in, but we are off on a practice run already (both pressed at the same moment: the
      // other page joined the race, ours ran on, and its slip waited for us, Martin 2 Dec 2026): the race called off
      if (mine >= 0 && m.l[1 - mine] && st.run !== m.run && !(st.phase === 'line' || (st.phase === 'tree' && !st.duel && !st.tA))) mp?.dragSend({ t: 'drag', op: 'off', run: m.run });
      // a race of two that we are in: the tree runs for both of us
      else if (mine >= 0 && m.l[1 - mine] && (st.phase === 'line' || (st.phase === 'tree' && !st.duel && !st.tA)) && mine === st.lane) {
        const id = m.l[1 - mine];
        st.reAsked = null; st.reFrom = null;
        startTree(go, { id, lane: 1 - mine, name: mp?.nameOf(id) || st.lanes[1 - mine]?.name || '', res: null }, m.run);
        toast(`DRAG RACE · ${(st.duel.name || 'THE OTHER LANE').toUpperCase()}`, 2200);
      }
    } else if (m.op === 're' && typeof m.id === 'string') {
      // (the one we last raced asks for a rematch; already on the line: nothing to answer, the race starts by itself)
      if ((st.phase === 'line' && !st.choose) || st.phase === 'tree' || st.phase === 'run') return;
      st.reFrom = { id: m.id, name: String(m.name || mp?.nameOf(m.id) || ''), at: now };
    } else if (m.op === 'ch' && typeof m.id === 'string') {
      // a challenge to us: asked big in the middle, or no at once when we cannot (on a run, in a race, watching, the garage)
      if (!canDrive) return;
      // (watching our own race's replay is no reason: the question shows over it, Martin 2 Dec)
      const busy = (!free() && !replaying()) || st.phase === 'tree' || st.phase === 'run' || (st.chIn && st.chIn.id !== m.id && now - st.chIn.at < CH_WAIT);
      if (busy) { mp?.dragSend({ t: 'drag', op: 'chno', id: m.id, why: 'busy' }); return; }
      // (from another city's strip: no at once where this page does not know that city)
      const far = m.id.startsWith('x:');
      if (far && !(goAway && CITIES.includes(m.city))) { mp?.dragSend({ t: 'drag', op: 'chno', id: m.id, why: 'no' }); return; }
      st.chIn = { id: m.id, name: String(m.name || mp?.nameOf(m.id) || ''), car: typeof m.car === 'string' ? m.car : '', at: now, city: far ? m.city : '' };
    } else if (m.op === 'chway' && typeof m.id === 'string') {
      // our challenge to the other city taken: they are on their way here
      if (st.chOut?.id === m.id) { st.chOut.way = true; st.chOut.at = now; toast(`${String(m.name || st.chOut.name || 'THEY').toUpperCase()} SAID YES · ON THE WAY`, 2400); }
    } else if (m.op === 'chx' && typeof m.id === 'string') {
      if (st.chIn?.id === m.id) { toast(`${(st.chIn.name || 'THEY').toUpperCase()} TOOK THE CHALLENGE BACK`, 2200); st.chIn = null; }
    } else if (m.op === 'chno' && typeof m.id === 'string') {
      // (one we said yes to: come over for it, waited for as the next race, or its lanes kept for both of us already. Whatever became
      // of it is said: until 28 Dec 2026 the one who had come from another city found BUSY and stood there with no word)
      const ours = st.chOut?.id !== m.id && (now < st.callUntil || m.id.startsWith('x:') || st.next?.id === m.id || st.lanes.some((l) => l?.id === m.id));
      if (st.next?.id === m.id) st.next = null;
      if (ours || st.chOut?.id === m.id) st.callUntil = 0;           // (the challenge we came over for is gone: on the line as for a practice)
      const nm = String(m.name || mp?.nameOf(m.id) || (ours ? 'THE ONE WHO ASKED' : st.chOut?.name || 'THEY')).toUpperCase();
      const why = m.why === 'strip' ? 'THE DRAG STRIP IS FULL · TRY AGAIN SOON' : m.why === 'busy' ? `${nm} IS BUSY · TRY AGAIN SOON` : m.why === 'cannot' ? `${nm} CANNOT DRAG RACE HERE` : m.why === 'car' ? `${nm} IS IN AN ELECTRIC CAR · NO DRAG RACE` : m.why === 'gone' ? `${nm} IS GONE` : m.why === 'back' ? `${nm} TOOK THE CHALLENGE BACK` : m.why === 'left' ? `${nm} LEFT THE LINE` : `${nm} SAID NO${st.chOut?.re ? ' TO A REMATCH' : ''}`;
      if (st.chOut?.id === m.id) { st.chOut = null; toast(why, 2600); }
      else if (ours || m.why === 'strip' || m.why === 'gone') toast(why, 4500);         // (our yes, too late or with the strip in use)
    } else if (m.op === 'chnext' && typeof m.id === 'string') {
      // a challenge taken, and one of the two on a run: the race of the two comes after it, by itself ('chgo'; Martin 28 Dec 2026)
      st.callUntil = 0;
      st.chIn = null; st.chOut = null; st.reFrom = null;
      if (st.reAsked) { st.reAsked = null; if (st.phase === 'line') otherText(); }
      st.next = { id: m.id, name: String(m.name || mp?.nameOf(m.id) || ''), on: !!m.on, at: now };
    } else if (m.op === 'chgo' && typeof m.id === 'string' && (m.l === 0 || m.l === 1)) {
      // a challenge taken: the server keeps lane l for us, onto its line from wherever we are
      st.callUntil = 0;
      st.chIn = null; st.chOut = null; st.reAsked = null; st.reFrom = null; st.next = null; st.solo = false; st.autoP = 0;
      const lanes = [null, null];
      lanes[m.l] = { id: mp?.id, name: '', run: '', w: true };
      lanes[1 - m.l] = { id: m.id, name: String(m.name || ''), run: '', w: true };
      st.lanes = lanes;
      // (in the garage: the lane kept, the other told we change car, and DRIVE goes onto that line, as garage() has it)
      if (inGarage()) { mp?.dragSend({ t: 'drag', op: 'hold' }); st.phase = 'off'; st.held = true; st.pin = null; return; }
      // (our own run's replay still up: over, as ACCEPT does it)
      if (replaying()) leaveReplay?.();
      // (busy since our challenge or our yes, a race or a stage run, watching: not pulled out of it)
      if (!free()) { mp?.dragSend({ t: 'drag', op: 'out', why: 'busy' }); toast('DRAG CHALLENGE OFF · YOU ARE BUSY', 2400); return; }
      const ok = goStrip ? goStrip(m.l) : goLine(st.car, false, false, m.l);
      if (!ok || st.phase !== 'line' || st.lane !== m.l) mp?.dragSend({ t: 'drag', op: 'out' });
    } else if (m.op === 'reno' && typeof m.id === 'string' && m.why === 'lost') {
      // (the room could not pass our REMATCH on, as after a restart it did not know we raced: asked as a challenge, which
      // reaches them wherever they are, Martin 3 Dec 2026)
      if (st.reAsked?.id === m.id) {
        const r = st.reAsked;
        st.reAsked = null;
        if (challenge(r.id, r.name)) st.chOut.re = true;
        if (st.phase === 'line') otherText();
      }
    } else if (m.op === 'reno' && typeof m.id === 'string') {
      if (st.reAsked?.id === m.id) { st.reAsked = null; toast(`${String(m.name || 'THE OTHER DRIVER').toUpperCase()} ${m.why === 'next' ? 'RACES SOMEBODY ELSE NEXT' : 'SAID NO TO A REMATCH'}`, 2400); if (st.phase === 'line') otherText(); }
    } else if (m.op === 'res' && m.r && typeof m.r === 'object') {
      const k = shown.findIndex((s) => s && s.id === m.id && s.run === m.run);
      if (k >= 0) { shown[k].red = !!m.r.red; shown[k].res = m.r; }
      // (our own figures back from the server, its checks on them (red light, out of lane, no finish by the car's places
      // as the server saw them): what the race is judged and pictured by, the same on both pages, Martin 2 Dec: "what is
      // the source of truth, the server results?")
      if (st.duel && mp && m.id === mp.id && m.run === st.run) { st.sv = m.r; if (st.phase === 'done' && st.res) { judge(); showSlip(); } }
      if (st.duel && m.id === st.duel.id && m.run === st.run) {
        st.duel.res = m.r;
        if (!st.duel.car) st.duel.car = mp?.carIdOf?.(m.id) || '';
        if (st.phase === 'done') { judge(); showSlip(); }
      }
      // (a race of two seen from outside: the winner's light, once both are in)
      const pair = shown.filter((s) => s && s.run === m.run && s.res);
      if (pair.length === 2) {
        const [a, b] = pair, bad = (r) => (r.red ? 3 : 0) + (r.foul ? 2 : 0) + (r.dnf ? 1 : 0);
        const aw = bad(a.res) !== bad(b.res) ? bad(a.res) < bad(b.res) : (a.res.tot ?? 1e9) <= (b.res.tot ?? 1e9);
        a.win = aw; b.win = !aw;
      }
    }
  }
  // their place 30 times a second, in a race of two (or anyone's we hear): [d, w, speed, acceleration, server ms, red light, yaw off the strip's]
  function heard(id, a) {
    if (!Array.isArray(a) || a.length < 5 || !a.every(Number.isFinite)) return;
    let f = feed.get(id);
    if (!f) feed.set(id, f = createFollow(FINISH, FEED_LOST));
    f.hear(a[0], a[1], a[2], a[4], Number.isFinite(a[6]) && Math.abs(a[6]) <= 3.2 ? a[6] : 0, performance.now());
    if (a[5]) for (const s of shown) if (s && s.id === id) s.red = true;
    if (st.duel?.id === id && a[5] && !st.duel.red) st.duel.red = true;
  }
  // the other driver's car, `f`, moved on to this frame (src/race/dragfollow.js); false: nothing of theirs to go by
  const followed = (f) => !!mp && f.step(mp.frameMs(), mp.frameNow());
  // their car drawn where it is now on the strip, from their feed (multiplayer.js: p its ordinary place, written over)
  // (the feed's d is the nose, the pose the car's own place: drawn at the nose it was a car's length ahead of the
  // true gap, 2 Dec; spec: theirs)
  // (their feed gone quiet halfway down the strip (a deploy or a blip, theirs or ours): carried on at its last speed
  // for up to FEED_LOST s, not stood still and left behind until it comes again, Martin 3 Dec 2026)
  function dragPose(id, p, spec = null) {
    const f = feed.get(id);
    if (!f || !followed(f)) return false;
    // (turned as theirs is: on the line up to LINE_YAW either way, Martin 2 Dec "cars do not appear to be in the same line";
    // sideways in a drift too, its foremost corner where the feed says, 4 Dec)
    const q = spec?.wheelbase ? crossPose(f.d, f.w, f.yaw, spec) : (([x, z]) => ({ x, z, yaw: STRIP_YAW + f.yaw }))(D.at(f.d, f.w));
    const k = f.share, dy = q.yaw - p[3];
    p[0] += (q.x - p[0]) * k; p[1] += (q.z - p[1]) * k; p[3] += (dy - 2 * Math.PI * Math.round(dy / (2 * Math.PI))) * k;
    return true;
  }
  // The photo finish's two cars, from both runs' figures as both pages have them (ours as sent: the same numbers on
  // both pages, so the same picture): the moment the first of the two (R/T + ET) reaches the line, each nose where its
  // splits put it then, across the strip where it crossed the line (wq). { me, them }: { x, z, yaw } of the car's own
  // place, or null (no time: not in the picture); null when neither finished.
  function photoPoses(spec) {
    const mine = st.sv || pack(st.res), theirs = st.duel?.res, ts = [mine.tot, theirs?.tot].filter((t) => Number.isFinite(t) && t > 0);
    if (!ts.length) return null;
    const t = Math.min(...ts);
    const at = (r, lane, sp) => {
      const n = r?.tot != null ? noseAt(r, t) : null;
      if (n == null || !sp?.wheelbase) return null;
      const w = Number.isFinite(r.wq) && Math.abs(r.wq - LANES[lane]) < 8 ? r.wq : LANES[lane];
      // (turned as it crossed the line, sideways in a drift, Martin 4 Dec 2026; a run from before yq: straight)
      return crossPose(n, w, Number.isFinite(r.yq) && Math.abs(r.yq) <= Math.PI ? r.yq : 0, sp);
    };
    return { me: at(mine, st.lane, spec), them: at(theirs, st.duel.lane, CARS[st.duel.car]) };
  }
  function oppD() {
    const f = st.duel && feed.get(st.duel.id);
    if (!f || !mp) return null;
    followed(f);
    return f.d;
  }

  // into the bottom left corner of the picture, copied out at once (before the frame is drawn over it), then a small
  // JPEG for the slip (made off the frame, toBlob)
  let phCam = null, phCanvas = null;
  const phV = new THREE.Vector3();
  // (around(poses, draw): draw() with the two cars put where photoPoses has them and every other car hidden, main.js)
  // (look: the picture's finish, src/look.js: where it runs the canvas has no depths and the scene is drawn through its frame)
  function takePhoto(renderer, scene, around = null, look = null) {
    st.photoDue = false;
    try {
      if (!phCam) {
        phCam = new THREE.PerspectiveCamera(40, PH_W / PH_H, 0.5, 900);
        phCanvas = document.createElement('canvas');
      }
      // (the cars in the picture: where photoPoses has them, else ours; their middle is what the camera looks at)
      const ps = [st.photoPoses?.me, st.photoPoses?.them].filter(Boolean);
      if (!ps.length && st.car) ps.push({ x: st.car.x, z: st.car.z });
      if (!ps.length) return;
      const [ox, oz] = D.at(0, 0), [fx, fz] = D.at(1, 0), [ux, uz] = D.at(0, 1);
      const along = (q) => (q.x - ox) * (fx - ox) + (q.z - oz) * (fz - oz), across = (q) => (q.x - ox) * (ux - ox) + (q.z - oz) * (uz - oz);
      const mw = ps.reduce((a, q) => a + across(q), 0) / ps.length, md = ps.reduce((a, q) => a + along(q), 0) / ps.length;
      const [lx, lz] = D.at(md, mw), [cx, cz] = D.at(Math.max(FINISH, md) + PH_PAST, mw);
      const ly = world.heightAt(lx, lz) + 0.75, cy = world.heightAt(cx, cz) + PH_UP;
      const dist = Math.hypot(cx - lx, cy - ly, cz - lz), span = ps.length > 1 ? PH_SPAN : PH_SPAN * 0.6;
      phCam.fov = 2 * Math.atan((span / 2) / dist / phCam.aspect) * 180 / Math.PI;
      phCam.updateProjectionMatrix();
      phCam.up.set(0, 1, 0);
      phCam.position.set(cx, cy, cz); phCam.lookAt(lx, ly, lz); phCam.updateMatrixWorld();
      // (a car far behind the other: wider until both are inside the picture's top and bottom, roofs and wheels)
      for (let k = 0; k < 8; k++) {
        let out = 0;
        for (const q of ps) for (const y of [0, 1.6]) { phV.set(q.x, world.heightAt(q.x, q.z) + y, q.z).project(phCam); out = Math.max(out, Math.abs(phV.y)); }
        if (out <= 0.85 || phCam.fov > 70) break;
        phCam.fov = Math.min(72, phCam.fov * out / 0.8);
        phCam.updateProjectionMatrix();
      }
      const pr = renderer.getPixelRatio(), cw = Math.round(PH_W * pr), ch = Math.round(PH_H * pr);
      const buf = renderer.getDrawingBufferSize(new THREE.Vector2());
      if (buf.x < cw || buf.y < ch) return;
      const vp = renderer.getViewport(new THREE.Vector4()), sc = renderer.getScissor(new THREE.Vector4()), scT = renderer.getScissorTest();
      const auto = renderer.shadowMap.autoUpdate;
      renderer.shadowMap.autoUpdate = false;       // (the sun's shadows as this frame has them)
      renderer.setViewport(0, 0, PH_W, PH_H); renderer.setScissor(0, 0, PH_W, PH_H); renderer.setScissorTest(true);
      const draw = () => { if (look) look.corner(scene, phCam, cw, ch); else renderer.render(scene, phCam); };
      try { if (around) around(st.photoPoses, draw); else draw(); } finally {
        renderer.setViewport(vp); renderer.setScissor(sc); renderer.setScissorTest(scT); renderer.shadowMap.autoUpdate = auto;
      }
      phCanvas.width = cw; phCanvas.height = ch;
      phCanvas.getContext('2d').drawImage(renderer.domElement, 0, buf.y - ch, cw, ch, 0, 0, cw, ch);
      st.photoMs = performance.now();
      const run = st.run;
      phCanvas.toBlob((b) => {
        if (!b || st.run !== run) return;
        if (st.photoUrl) URL.revokeObjectURL(st.photoUrl);
        st.photoUrl = URL.createObjectURL(b);
        if (st.phase === 'done' && st.res) { const folded = slip.classList.contains('hidden'); showSlip(); if (folded) foldSlip(); }
      }, 'image/jpeg', 0.82);
    } catch { /* no photo this time */ }
  }

  let lastShift = -1;
  const wv = { x: 0, z: 0, ox: 0, oz: 0, yaw: 0 };
  return {
    strip,
    heardHist,
    // Enter on the race's outcome card is REMATCH, and on the other driver's rematch question ACCEPT (Martin 8 Dec 2026:
    // "let enter be rematch"); the card's own button is pressed, so it does just what a click does. True when it acted.
    enter() {
      if (won.classList.contains('hidden')) return false;
      const k = wonKey[0];
      const re = k === 'w' ? 'ask' : k === 'q' ? 'yes' : k === 'c' && st.lastOpp === st.chIn?.id ? 'chyes' : '';
      const b = re && won.querySelector(`[data-re="${re}"]`);
      if (!b) return false;
      b.click();
      return true;
    },
    get series() { return st.series; },
    get phase() { return st.phase; },
    garage,
    // (out of the garage: our lane still kept for us, see garage())
    get held() { return !!st.held && st.phase === 'off' && keptLane() >= 0; },
    get go() { return st.go; },
    get duel() { return st.duel; },
    // (only while on the line or its tree: never a leftover holding the car somewhere after)
    get pin() { return st.phase === 'line' || st.phase === 'tree' ? st.pin : null; },
    // the strip's gearbox is in: A and Z go to shift(), not the automatic's hand shifts
    get stick() { return !!st.car?.stick && st.phase !== 'off'; },
    // on the line or on a run: the others' cars pass through ours (and ours through theirs)
    // (and after the run while the car is still rolling out down the strip: the other lane's car may stop beside it)
    get busy() { return st.phase === 'line' || st.phase === 'tree' || st.phase === 'run' || (st.phase === 'done' && performance.now() - st.doneAt < ROLLOUT_MS); },
    // at the strip: on it in any way, or within 2 km of it (H puts the car back on the line from here, as at Majoraadi's start)
    get here() { const c = st.car; return !!c && (st.phase !== 'off' || Math.hypot(c.x - MID[0], c.z - MID[1]) < NEAR_M); },
    get lanes() { return st.lanes; },
    get pairs() { return st.pairs; },
    // the other pairs' cars drawn see-through while we are on a line, the tree or a run (they share our lanes;
    // multiplayer.js; everyone near is driven through meanwhile anyway): all in a lane but our own opponent. A fade
    // level (0 to 1), or null
    // Not drawn at all (0) while we stand on the line or wait for the tree, and on a run until our car (or theirs) is
    // HIDE_D down the strip, then faded in (Martin 3 Dec 2026: "try to not show the other pairing on the line at the
    // same time, fade them in from 5m after the start").
    faded(id) {
      if (COURSE.choose && (st.choose || !paired.has(id))) return crowded(id);
      if (!paired.has(id) || (st.phase !== 'line' && st.phase !== 'tree' && st.phase !== 'run' && !(st.phase === 'done' && performance.now() - st.doneAt < ROLLOUT_MS))) return null;
      if (st.duel?.id === id || (st.phase === 'line' && st.lanes[1 - st.lane]?.id === id)) return null;
      // (or once THEIR car is HIDE_D down the strip, while ours still stands on the line: Martin 3 Dec 2026, "also when I
      // am still at the line and they have moved 5m after their start, fade them in"; d of their nose, as stripPos)
      if (st.phase !== 'line' && st.phase !== 'tree' && st.dNow >= HIDE_D) return FADED;
      const o = mp?.remote(id), p = o?.pose;
      return p && D.sv(p[0], p[1])[0] + (o.halfLen ?? 2.2) >= HIDE_D ? FADED : 0;
    },
    get lane() { return st.lane; },
    // our opponent in our pair, from the pair's making to the run's end: drawn as its own car, never the block
    // (multiplayer.js foe, Martin 3 Dec 2026)
    get foe() { return st.phase === 'off' ? '' : st.duel?.id || st.lanes[1 - st.lane]?.id || ''; },
    // waiting on the line, before a tree (the camera rises and looks round meanwhile, src/main.js): our car's spot and
    // the other lane's [ox, oz], beside it across the strip, and the way the strip runs; null otherwise
    get waitView() {
      if (!(st.phase === 'line' || (st.phase === 'tree' && holding())) || !st.pin) return null;
      const [ax, az] = D.at(0, LANES[st.lane]), [bx, bz] = D.at(0, LANES[1 - st.lane]);
      wv.x = st.pin.x; wv.z = st.pin.z; wv.ox = st.pin.x + bx - ax; wv.oz = st.pin.z + bz - az; wv.yaw = STRIP_YAW;
      return wv;
    },
    get result() { return st.res; },
    // the photo finish wanted this frame: takePhoto(renderer, scene, ...) just before the frame is drawn (main.js)
    get photoDue() { return st.photoDue; },
    get duelId() { return st.duel?.id || ''; },
    get photoUrl() { return st.photoUrl || ''; },
    get photoCars() { return st.photoPoses || null; },
    takePhoto,
    get best() { return best; },
    get runs() { return runs; },
    // P off the line (Martin 2 Dec 2026: "if i am not in the start line and clicking P i can go straight to doing a
    // practice start without the additional P confirm"): put on the line, the practice starts once the lane is ours
    soon() { if (st.phase !== 'line') return; if (st.choose) practiceHere(); else st.autoP = performance.now(); },
    get choosing() { return st.phase === 'line' && st.choose; },
    shift, practice, leave, again, rematch, cancel, message, heard, dragPose, closeSlip, challenge, raceWith,
    // the action replay (src/race/dragreplay.js): can be played now / its data
    get canReplay() { return canReplay(); },
    replayData,
    // the run `run`'s replay for the strip's history (main.js dragReplaySend): 'yes' ready, 'wait' still being written
    // down, 'no' none here (another run since, or too little of it)
    replayFor(run) { return !run || tape.run !== run ? 'no' : tape.on ? 'wait' : canReplay() ? 'yes' : 'no'; },
    // can challenge now / a challenge is out (the online list's marks)
    wear,                   // (for the tests and the pictures)
    get canChallenge() { return canDrive && !!mp?.online; },
    // come over from the other city after a yes to its challenge (main.js, ?dch): the line's lane is not said to the server
    // for ms, or until the challenge's answer (chgo: its lane; chno: gone), so the page is put on the right line under the
    // city change's blur and pairs with nobody else meanwhile (Martin 4 Dec 2026)
    expectCall(ms) { st.callUntil = ms > 0 ? performance.now() + ms : 0; },
    get calling() { return performance.now() < st.callUntil; },
    // the DRAG STRIP button: straight onto the line of a free lane
    goLine,
    lineAgain,
    // the car was put somewhere (place() in main.js): unless it was onto our line, the run is off
    placed() { if (!st.placing && st.phase !== 'off') cancel(st.phase === 'done' ? '' : 'DRAG RUN CANCELLED'); },
    update(car, dt, look = null) {
      st.car = car;
      if (shiftPad) { const on = !look && !!car?.stick && st.phase !== 'off'; if (on === shiftPad.classList.contains('hidden')) { shiftPad.classList.toggle('hidden', !on); document.body.classList.toggle('dragpad', on); } }
      const now = performance.now();
      pickTick(now);
      if (st.choose && st.phase === 'line') {
        if (now - threeAt > 500) showThree(now);
        // (a question or our own challenge up in the middle of the screen: the panel waits under it; and nothing to choose while the
        // challenge we came over for has no answer yet, or its race comes after a run of theirs)
        const up = !!st.chOut || !!st.chIn || !!st.reFrom || !!st.next || now < st.callUntil;
        if (up !== ask.classList.contains('hidden')) ask.classList.toggle('hidden', up);
      }
      strip.update(car, look);
      // (the cones: our car, and any other drawn near the strip, a duel's other lane or a replay's car)
      strip.cones(look ? null : car, dt, mp ? () => mp.players() : null);
      wear?.update(look || car);
      const c = look || car;
      const dm = Math.hypot(c.x - MID[0], c.z - MID[1]);
      // the boxes (desktop only: phones watch)
      if (canDrive && strip.halo) showHalos(now);
      else if (canDrive) {
        if (!boxQueued && dm < 2500) makeBoxes();
        for (let l = 0; l < 2; l++) {
          const b = boxes[l];
          if (!b) continue;
          const taken = false;           // (shared lanes: a box always takes a car, Martin 2 Dec 2026)
          const mine = st.phase !== 'off' && st.lane === l;
          // (after a run too: driving back into a box is one way to go again, Martin 27 Nov, R the other)
          const open = st.phase === 'off' || st.phase === 'done';
          ease(b.beam, dm < 2500 && open && !taken ? 0.5 : 0, dt);
          ease(b.ring, dm < 700 && !taken && (open || (mine && st.phase === 'line')) ? 0.9 : 0, dt);
        }
      }
      // ---- into a box
      const [d, w] = stripPos(car);
      st.dNow = d;
      if ((st.phase === 'off' || st.phase === 'done') && canDrive && !st.jump && strip.built && free()) {
        // (the car's front past the line by up to 3 m, or its middle up to 5 m: Martin 3 Dec 2026, after a practice he
        // stopped on the line inside the box's tall walls, his car just over the white line, and was not put on it; the
        // walls seen from behind look as if they run on past the line)
        const dc = D.sv(car.x, car.z)[0];
        const inBox = (l) => d > BOX_D0 && (d < BOX_D1 + 3 || dc < BOX_D1 + 5) && Math.abs(w - LANES[l]) < BOX_HW + 0.5;
        const along = Math.cos(car.yaw - STRIP_YAW) > 0.5, slow = Math.abs(car.vx) < BOX_V;
        let l = inBox(0) ? 0 : inBox(1) ? 1 : -1;
        if (st.cool && l < 0) st.cool = false;
        if (l >= 0 && !st.cool && along && slow) {
          const k = keptLane();
          jumpTo(k >= 0 ? k : l);
        }
      }
      // ---- on the line: the lane ours on the server once all round is ready
      // (not while the challenge we came over for is still being asked for: saying 'in' first could pair us with a stranger
      // waiting on the other line, expectCall below)
      if (st.phase === 'line' && !st.said && !st.choose && now >= st.callUntil && strip.built && ready() && world.ready(car.x, car.z)) {
        st.said = true;
        mp?.dragSend(inMsg());
      }
      // ---- P pressed off the line: its practice, once the server has our lane (somebody waiting opposite: the race)
      if (st.autoP) {
        if (st.phase !== 'line' || now - st.autoP > 30000) st.autoP = 0;
        else if (st.said && (!mp?.online || st.lanes[st.lane]?.id === mp.id) && now - st.autoP > 400) { st.autoP = 0; practice(); }
      }
      // ---- the tree's beeps (Martin 27 Nov: "start light beeps too"): a pip as each amber lights and the long high one
      // of Majoraadi's start at green (none at green after a red light); once each, the latest only after a slow frame
      if ((st.phase === 'tree' || st.phase === 'run') && st.go) {
        const t = (now - st.go) / 1000, k = t >= 0 ? 3 : t >= -AMBER_S ? 2 : t >= -2 * AMBER_S ? 1 : t >= -3 * AMBER_S ? 0 : -1;
        if (k > st.beepK) { st.beepK = k; if (t < 0.5 && !(k === 3 && st.red)) beep(k === 3 ? 'go' : 'pip'); }
      }
      // ---- the tree
      if (st.phase === 'tree') {
        const t = (now - st.go) / 1000;
        elTime.textContent = t < 0 ? '0.000' : fmt(t);
        // (the lights about to run, after a race's hold: the line again, small, Martin 2 Dec)
        if (!st.toldGo && !holding()) { st.toldGo = true; toast(`${gearKey()} ON GREEN TO GO`, 2600, { small: true }); }
        // (green a second ago and still in neutral: what starts the run, once; Martin 2 Dec drove off at the throttle alone)
        if (t > 1 && !st.hinted && st.car?.neutral) { st.hinted = true; toast(`${gearKey()} INTO FIRST · THE RUN STARTS WITH IT`, 2400, { small: true }); }
        if (t > NO_START_S) {
          if (st.duel) finishRun(true, `NO START · ${gearKey()} PUTS IT IN GEAR`);
          else if (COURSE.choose) { toast('NO START', 2000); mp?.dragSend({ t: 'drag', op: 'out' }); elTime.textContent = '0.000'; elMsg.textContent = ''; askAgain(); }
          else { toast('NO START · P FOR ANOTHER GO', 2400); st.phase = 'line'; st.go = 0; elTime.textContent = '0.000'; elMsg.textContent = ''; showAsk(); mp?.dragSend(inMsg()); }
        }
      }
      // ---- the run, timed on the car's own clock; once the game has fallen SLOW_FREE s behind real time on this run
      // (slow frames, a page made to run slowly, a debugger's pause) the clock keeps real time, as a lap's does
      // (src/race/race.js; Martin 3 Dec 2026: "clock follows real time, as on laps"). The server holds the run's
      // figures against its own clock (worker/drag.js CLOCK_OVER).
      if (st.phase === 'run') {
        const over = (now - st.tA) / 1000 - (car.time - st.carA) - SLOW_FREE;
        if (over > st.slow) st.slow = over;
        const ct = st.ct = car.time + st.slow;
        // (2 s on the rev limiter: a small SHIFT UP! once for that gear, Martin 3 Dec 2026: "perhaps if i have been on the
        // limiter for 2 sec in drag show a small remind shift up!")
        if ((car.cutAgo ?? 9) < 0.6 && !car.neutral && car.gear < (car.spec.gears?.length || 9)) st.limT = (st.limT || 0) + dt; else st.limT = 0;
        if (st.limT > 2 && st.limGear !== car.gear) { st.limGear = car.gear; toast(touch ? 'SHIFT UP!' : `SHIFT UP! · ${gearKey()}`, 1600, { small: true }); }
        if (rec?.on) rec.frame(ct, car);
        if (st.prev && !st.leave && d - st.stagedD >= ROLL) {
          const f = (st.stagedD + ROLL - st.prev.d) / Math.max(1e-6, d - st.prev.d);
          st.leave = { t: st.prev.t + (ct - st.prev.t) * Math.max(0, Math.min(1, f)) };
          // the reaction time as on a real timeslip (Martin 27 Nov: "research first how it is usually done"): from green
          // to the car leaving the stage beam, its roll-out from the clutch drop in it, so R/T + ET is green to the finish.
          // Out of the beam before green: a red light (A a moment before green is no foul if the car is not out yet).
          st.rt = (st.tA - st.go) / 1000 + (st.leave.t - st.carA);
          if (st.rt < 0) { st.red = true; toast('RED LIGHT · FALSE START', 2600); }
          showRt(st.rt);
        }
        if (st.leave && st.prev) {
          // a line's moment: the time between this frame and the last at which the nose crossed it
          const cross = (at) => { if (d >= at && st.prev.d < at) { const f = (at - st.prev.d) / Math.max(1e-6, d - st.prev.d); return st.prev.t + (ct - st.prev.t) * f - st.leave.t; } return null; };
          for (const [k, at] of MARKS) if (st.t[k] == null) { const x = cross(at); if (x != null) { st.t[k] = x; st.tc[k] = st.prev.c + (car.time - st.prev.c) * (at - st.prev.d) / Math.max(1e-6, d - st.prev.d); } }
          // (where across the strip the nose crossed the finish line, for the photo finish)
          if (st.t.q != null && st.wq == null) { const f = (FINISH - st.prev.d) / Math.max(1e-6, d - st.prev.d); const k = Math.max(0, Math.min(1, f)); st.wq = st.prev.w + (w - st.prev.w) * k; const y0 = st.prev.y ?? offYaw(car.yaw); st.yq = offYaw(STRIP_YAW + y0 + offYaw(STRIP_YAW + offYaw(car.yaw) - y0) * k); }
          if (st.t.e8 != null && st.v.e8 == null && st.t.e8a != null) st.v.e8 = (TRAP / Math.max(1e-3, st.tc.e8 - st.tc.e8a)) * 3.6;
          if (st.t.q != null && st.v.q == null && st.t.qa != null) st.v.q = (TRAP / Math.max(1e-3, st.tc.q - st.tc.qa)) * 3.6;
          elTime.textContent = fmt(st.t.q ?? (ct - st.leave.t));
        } else elTime.textContent = '0.000';
        if (dragOut(w, st.lane, st.car.halfWid ?? 0.9, STRIP) && d > 0 && !st.foul) { st.foul = true; toast('OUT OF YOUR LANE', 2000); }
        st.prev = { d, w, t: ct, c: car.time, y: offYaw(car.yaw) };
        if (st.t.q != null) finishRun(false);
        // (stopped, turned back or gone off the strip before the line: no time)
        else if (st.leave && Math.hypot(car.vx, car.vy || 0) < 0.5 && ct - st.leave.t > 4) finishRun(true, 'STOPPED');   // (sliding sideways is still going)
        else if (Math.abs(w) > 40) finishRun(true, 'OFF THE STRIP');
        else if (d < -30) finishRun(true, 'TURNED BACK');
        else if (!st.leave && ct - st.carA > STUCK_S) finishRun(true, 'DID NOT LEAVE THE LINE');
      }
      // ---- after the run
      if (st.phase === 'done') {
        elTime.textContent = st.res?.dnf ? 'DNF' : fmt(st.res?.et);
        // (the other driver's figures never came: they left, or their page lost its connection)
        // (not while the server still has them on their run, their lane held: on a slow page a run takes long, and their
        // figures came after this had called it NO FINISH, 2 Dec; the server frees a lane on a run after 128 s)
        if (st.duel && !st.duel.res && now - st.doneAt > 20000 && !st.pairs.some((p) => p.some((l) => l?.id === st.duel.id && l.run))) { st.duel.res = { dnf: 1, red: 0, foul: 0, rt: null, tot: null, lost: 1 }; judge(); showSlip(); }
        // (and not before half a minute: a car let roll after the finish is far down the runway in a few seconds)
        const far = Math.hypot(car.x - MID[0], car.z - MID[1]);
        if ((far > FINISH / 2 + DONE_GONE && now - st.doneAt > DONE_MS) || far > NEAR_M) st.phase = 'off';      // (the slip stays up till closed)
      }
      // the folded slip's tab: wherever the car is, but not in a lane (the tree has that edge of the screen then)
      const tabOn = !!lastSlip && canDrive && slip.classList.contains('hidden') && st.phase !== 'line' && st.phase !== 'tree' && st.phase !== 'run';
      if (tabOn === slipTab.classList.contains('hidden')) slipTab.classList.toggle('hidden', !tabOn);
      // the BACK TO THE LINE button: after a run here, not in a lane, the slip folded (it has its own then)
      const near = Math.hypot(car.x - MID[0], car.z - MID[1]) < NEAR_M;
      if (!near) ranHere = false;
      const backOn = ranHere && canDrive && near && (st.phase === 'done' || st.phase === 'off') && slip.classList.contains('hidden') && !st.jump && !look;
      if (backOn === backBtn.classList.contains('hidden')) backBtn.classList.toggle('hidden', !backOn);
      const key = st.phase === 'done' ? 'R' : 'H';
      if (backOn && key !== backKey) { backKey = key; backBtn.innerHTML = `↺ BACK TO THE LINE <kbd>${key}</kbd>`; }
      showWon(now);
      // ---- the photo finish: once both runs' figures are in, both cars put where those say (photoPoses)
      // (both from the server: ours back from it too, or 5 s past the end without it)
      if (st.duel && !st.photoTaken && canDrive && st.phase === 'done' && st.res && st.duel.res && (st.sv || now - st.doneAt > 5000)) {
        st.photoTaken = true;
        st.photoPoses = photoPoses(car.spec);
        if (st.photoPoses && strip.built && dm < 1200) st.photoDue = true;
      }
      // ---- both cars written down for the action replay, from just before green till a little past the last over the line
      // (on the car's own clock, as the timeslip's figures are: a slow page drives in slow motion, 18 s of ET in 87 s)
      if (tape.on && st.go && mp?.pose) {
        // (the wall's clock till the clutch drop, the car's from there: as R/T is reckoned)
        st.tapeT = st.tA && st.phase !== 'tree' ? (st.tA - st.go) / 1000 + (car.time - st.carA) : (now - st.go) / 1000;
        const t = st.tapeT;
        if (st.phase === 'tree' || st.phase === 'run' || st.phase === 'done') {
          const o = st.duel ? mp.remote?.(st.duel.id) : null;
          tape.frame(t, mp.pose(car, tapeMine), o?.pose || null);
          if (st.phase === 'done') {
            const ends = [mineRes()?.tot, st.duel?.res?.tot].filter(Number.isFinite);
            const lastIn = !st.duel || !!st.duel.res;
            if (lastIn && t > (ends.length ? Math.max(...ends) : st.tapeDone ?? t) + 3.2) tape.end();
            if (now - st.doneAt > 30000) tape.end();
          }
        } else tape.end();
      }
      // ---- our place to the other driver, 30 times a second
      if (st.duel && (st.phase === 'tree' || st.phase === 'run' || (st.phase === 'done' && now - st.doneAt < 2500)) && mp) {
        st.feedT -= dt;
        if (st.feedT <= 0) {
          st.feedT = 1 / FEED_HZ;
          const v = car.vx, acc = dt > 0 ? (v - st.lastV) / dt : 0;
          mp.dragFeed([+d.toFixed(2), +w.toFixed(2), +v.toFixed(2), +Math.max(-15, Math.min(15, acc)).toFixed(1), Math.round(mp.frameNow()), st.red ? 1 : 0, +(((car.yaw - STRIP_YAW + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI).toFixed(3)]);
        }
      }
      st.lastV = car.vx;
      // ---- the lamps and the panel
      const on = st.phase !== 'off';
      if (strip.built && dm < 1200) showLamps(now);
      panel.classList.toggle('hidden', !on);
      if (!on) showGap(null);
      treeEl.classList.toggle('hidden', !(st.phase === 'line' || st.phase === 'tree' || (st.phase === 'run' && now - st.go < 2500)));
      // (on a phone, waiting on the line: the tree and LAUNCH REVS above BRAKE, out of the middle, Martin 3 Dec 2026; the
      // tree's own place again from the start procedure on)
      if (touch && treeEl.classList.contains('wait') !== (st.phase === 'line')) treeEl.classList.toggle('wait', st.phase === 'line');
      if (on) {
        elLane.textContent = st.lane === 0 ? 'RIGHT LANE' : 'LEFT LANE';
        const id = car.spec.id, b = best[id];
        elCar.textContent = car.spec.short.toUpperCase();
        elBest.innerHTML = b ? `${b.et.toFixed(3)} <small>@ ${b.vq} KM/H</small>` : '<small>NO TIME YET</small>';
        showCarRec(id);
        // the shift light: five lamps filling up to the car's shift window, all flashing in it (dragWindow in physics.js:
        // an upshift from under the window takes longer, Martin 2026-12-03)
        const e = car.spec.engine, ev = e.type === 'ev';
        const r = ev || !car.stick || car.neutral || car.stickRev ? 0 : car.rpm / dragWindow(car.spec)[0];
        const n = r < 0.78 ? 0 : Math.min(5, Math.floor((r - 0.78) / 0.044) + 1);
        const flash = r >= 1 && (now / 90 | 0) % 2 === 0;
        const key = r >= 1 ? (flash ? 6 : 7) : n;
        if (key !== lastShift) { lastShift = key; leds.forEach((l, k) => { l.className = r >= 1 ? (flash ? 'on max' : '') : k < n ? `on k${k}` : ''; }); }
        barMe.style.width = `${Math.max(0, Math.min(100, (d / FINISH) * 100)).toFixed(1)}%`;
        const od = oppD();
        barOp.classList.toggle('hidden', !st.duel);
        // (leading: from leaving the line to our finish, the other car still coming and heard of lately; both d noses)
        const fo = st.duel && feed.get(st.duel.id);
        const lead = !look && st.phase === 'run' && st.leave && od != null && fo && now - fo.seen < 600 && od < FINISH ? d - od : 0;
        // (our lane 0 is the right one: theirs to the left, the arrow down and to the left)
        showGap(lead >= 1 ? lead : null, st.lane === 0 ? 'l' : 'r');
        if (st.duel) { barOpI.style.width = `${Math.max(0, Math.min(100, ((od ?? 0) / FINISH) * 100)).toFixed(1)}%`; barOpN.textContent = st.duel.name || ''; }
        // the rev bar on the line: where the revs are and the launch's good band
        if (!treeEl.classList.contains('hidden')) {
          const L = LAUNCH[id], red = e.redline || 1;
          revEl.classList.toggle('hidden', ev || !car.neutral);
          if (L) { bandEl.style.left = `${(L[0] / red) * 100}%`; bandEl.style.width = `${((L[1] - L[0]) / red) * 100}%`; }
          needleEl.style.left = `${Math.min(100, (car.rpm / red) * 100).toFixed(1)}%`;
          gearEl.textContent = stickAt(car);
        }
      }
    },
  };
}
