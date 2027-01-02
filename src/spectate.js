// Spectator mode (Martin, 2026-11-23; on phones since 2 Dec 2026, with tap buttons for the keys): click a player in
// the online list or their arrow on the minimap and the camera follows their car, with the HUD (speed, rev
// counter, street, minimap) showing theirs. A pill at the bottom takes you back to your own car (or Esc); the
// arrow keys go through the others (in a replay they skip 5 s back and on). Your own car waits where it stood, parked,
// and the others do not see it meanwhile (no positions are sent, so nobody runs into an empty car); their lists say
// whom you watch.
//
// Nothing is built for it: the watched car is the copy multiplayer.js already draws, the world streams in
// around the camera's car instead of yours (main.js asks `focus`), and the HUD is the usual one, fed `view`.
import { CARS } from './cars/specs.js';
import { evKw } from './cars/physics.js';
import { THUMB } from './net/people.js';
import { inpIcon } from './race/inpicons.js';
import { setText } from './settext.js';
import { inpOfPose, gearOfPose } from './net/multiplayer.js';

const LOST_S = 30;                 // a watched player in the garage this long: on to the next player (or back to your car)
const QUIET_S = 6;                 // and gone quiet any other way (another tab, app or lost signal; Martin 2026-11-24:
                                   // a bus stopped being drawn and the HUD stood at 52 km/h): their car waits parked
                                   // where it was last heard of (multiplayer.js `hold`), at 0 km/h, this long
const END_S = 10;                  // a replay's car waits this long past its end before the camera comes back (Martin, 2 Dec: "roughly 10s")
const JUMP = 60;                   // m between two frames: they were put somewhere else (map, R, H), the camera cuts
const SCRUB_REST = 0.4;            // s the pointer rests on one spot of a replay's slider before the map comes in there
const SKIP_S = 5;                  // a replay's left and right arrow keys: this far back or on (Martin, 13 Dec 2026)
const WIND_MS = 100;               // and such a key held down: a skip this often, whatever the keyboard's own pace
// (the line under the buttons on a desktop: what the arrow keys do, a player's and a replay's)
const HINT = '<span><kbd>←</kbd><kbd>→</kbd> OTHER PLAYERS</span>';
const HINT_RP = `<span><kbd>←</kbd><kbd>→</kbd> ${SKIP_S} S BACK / FORWARD</span><span><kbd>SPACE</kbd> PAUSE</span>`;
// (the replay's pause button's two faces)
const PAUSE = '<svg viewBox="0 0 12 12" aria-hidden="true"><rect x="2" y="1.5" width="3" height="9" rx=".8"/><rect x="7" y="1.5" width="3" height="9" rx=".8"/></svg>';
const PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.6v8.8a.6.6 0 0 0 .9.5l7-4.4a.6.6 0 0 0 0-1L3.9 1.1a.6.6 0 0 0-.9.5z"/></svg>';

export function createSpectate({ touch = false, mp, world, toast, canStart, busy, onStart, onStop, onJump = null, racing = () => false, driftTrail = null }) {
  let id = null, shown = false, away = false, lostAt = 0, uiTimer = 0, uiKey = '', snap = false;
  // a lap record replay's slider while it is held: { id: the pointer, x0, w: the bar on the page, x: where the pointer
  // is, still: since when it has stood there (ms) }; heldT the moment the camera was last cut to; held: the map stays
  // streamed in where it was meanwhile (see frame)
  let scrub = null, heldT = -1, held = false, barF = -1, barTxt = '';
  let paused = false;               // a replay paused with its button (Martin 2 Dec 2026): a still frame, silent
  // the watched car as the camera and the HUD want a car: the fields of our own after its physics step
  const view = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, vx: 0, vy: 0, yawRate: 0, hit: 0, rpm: 0, gear: '', manual: false,
    reversing: false, airborne: false, inWater: false, waterTime: 0, spec: null, halfLen: 2.2, halfWid: 0.9, mark: '#2ff3ff' };
  const focus = { x: 0, z: 0, yaw: 0 };

  const el = document.createElement('div');
  el.id = 'watch';
  el.className = 'hidden';
  el.innerHTML = '<div class="who"><span class="eye"></span><i></i><b></b><small class="car"></small><small class="dev"></small><small class="st"></small>'
    // a thumbs up for the watched player (Martin, 2026-11-24), as the one in front of their name in the list
    + `<button class="ku" data-act="watch-ku" title="Thumbs up">${THUMB}</button></div>`
    // a lap record replay's slider (Martin, 2026-11-26): see scrubbing below
    + `<div class="scrub hidden"><button class="pp" data-act="watch-pause" title="Pause">${PAUSE}</button><span class="now"></span><div class="rail" title="Hold and slide to any moment of the lap"><i class="fill"></i><span class="run"><i class="knob"></i></span></div><span class="end"></span></div>`
    // (phones, Martin 2 Dec 2026: no keys there, so the other players are two arrow buttons either side of these)
    + `<div class="acts">${touch ? '<button class="nextp" data-step="-1" title="The player before">◀</button>' : ''}<button class="back" data-act="watch-back" title="Back to your own car (Esc)">BACK TO MY CAR${touch ? '' : ' <kbd>ESC</kbd>'}</button>`
    // (a replay opened from LAP TIMES: back to that board as it was left, Esc too; Martin 20 Dec 2026)
    + `<button class="lapsb hidden" data-act="watch-laps" title="Back to the lap times (Esc)">BACK TO LAP TIMES${touch ? '' : ' <kbd>ESC</kbd>'}</button>`
    // (Martin 29 Nov: your own car, stopped, just behind where the watched car is, facing their way; watching ends)
    + `<button class="jump" data-act="watch-jump" title="Your car to a standstill just behind theirs (J)">JUMP TO PLAYER${touch ? '' : ' <kbd>J</kbd>'}</button>${touch ? '<button class="nextp" data-step="1" title="The next player">▶</button>' : ''}</div>`
    + `<div class="hint">${HINT}</div>`;
  document.querySelector('#hud').appendChild(el);
  // the watched car's lap clock and its last split (Martin 11 Dec 2026: "when I am watching someone on a hot lap or
  // watching a replay of a record, show also that players lap timer and splits in some simple way"): where our own lap
  // timer is, smaller. A player's from what their page tells those watching (multiplayer.js lapTell / lapView), a
  // replay's from its own clock and the record's split times on the board.
  const lapEl = document.createElement('div');
  lapEl.id = 'wlap';
  lapEl.className = 'hidden';
  // (a drift lap's replay: its score counted up as it plays, beside the clock; Martin 19 Dec 2026, "When I watch a drift
  // replay, show also the drift score to some extent. Like something neat near the replay small timer"; and the slide's
  // own points building up as the live pill's +n, banked into the score with a nod, 20 Dec: "show drift points
  // accumulation during replays to")
  lapEl.innerHTML = '<div class="lt"><span class="lbl">LAP</span><b></b></div><div class="wd hidden"><span>DRIFT</span><b></b><i></i><em></em></div><div class="sp"></div>';
  document.querySelector('#hud').appendChild(lapEl);
  const lapLbl = lapEl.querySelector('.lbl'), lapTime = lapEl.querySelector('.lt b'), lapSp = lapEl.querySelector('.sp');
  const wdEl = lapEl.querySelector('.wd'), wdPts = wdEl.querySelector('b'), wdX = wdEl.querySelector('i'), wdC = wdEl.querySelector('em');
  let trail = null, wdOf = null, wdP = -1, wdXn = -1, wdCn = -1, wdK = 0, wdBank = -1;
  let lapKey = '', lapTxt = '', lapOn = false, rpSplits = null, rpOf = null;
  const elDot = el.querySelector('.who i'), elName = el.querySelector('.who b'), elCar = el.querySelector('.who .car'), elDev = el.querySelector('.who .dev'), elSt = el.querySelector('.who .st');
  const elHint = el.querySelector('.hint');
  let hintIs = HINT;
  const elBack = el.querySelector('.back'), elLaps = el.querySelector('.lapsb');
  elBack.addEventListener('click', (e) => { e.stopPropagation(); stop(); });
  // (a replay opened from LAP TIMES, Martin 20 Dec 2026: "Add a button next to back to my car: back to lap times. Put it to
  // the same page as was last used to open the replay. Perhaps make esc go there as well?"): main.js hands the way back
  // with backTo after the replay starts; it goes with the watching, whichever way that ends
  let backFn = null;
  function setBack(fn) {
    backFn = fn || null;
    elLaps.classList.toggle('hidden', !backFn);
    el.classList.toggle('tolaps', !!backFn);       // (the Esc key's mark moves from BACK TO MY CAR to it)
  }
  function toLaps() { const fn = backFn; stop(); fn?.(); }
  elLaps.addEventListener('click', (e) => { e.stopPropagation(); elLaps.blur(); toLaps(); });
  const elJump = el.querySelector('.jump');
  elJump.addEventListener('click', (e) => { e.stopPropagation(); elJump.blur(); jump(); });
  for (const b of el.querySelectorAll('.nextp')) b.addEventListener('click', (e) => { e.stopPropagation(); if (id && !busy()) step(+b.dataset.step); });
  const elKu = el.querySelector('.ku');
  elKu.addEventListener('click', (e) => {
    e.stopPropagation();
    if (!id || !mp.kudos(id)) return;
    elKu.classList.remove('sent'); void elKu.offsetWidth; elKu.classList.add('sent');
    uiKey = ''; uiTimer = 0;
  });

  // ---- A lap record replay's slider (Martin, 2026-11-26: "some slider which you keep mouse pressed and slide from
  // left to right and back and it shows the specific still frame of that place, letting go keep playing from the place
  // where it is let go"). Held, the replay stands still at the moment under the pointer, silent, and the camera cuts
  // to the car there each time it moves; let go, the lap plays on from there. A mouse, a finger or a pen alike.
  // Nothing is built for it and nothing is loaded while it slides: the car's pose is read from the recorded lap
  // (multiplayer.js replayPose), and the map stays streamed in where it was until the pointer rests on one spot for
  // SCRUB_REST or lets go. Only then does the world come in round the car, through the work queue as when driving.
  const elScrub = el.querySelector('.scrub'), elBar = elScrub.querySelector('.rail'), elFill = elScrub.querySelector('.fill');
  const elRun = elScrub.querySelector('.run'), elNow = elScrub.querySelector('.now'), elEnd = elScrub.querySelector('.end');
  const replayCar = () => { const o = id && mp.remote(id); return o?.rp ? o : null; };
  const built = (o) => !!(o.model && o.modelCar === o.car && o.model.warmed !== false);
  function seek(x) {
    const o = replayCar();
    if (!o || !scrub) return;
    o.rp.t = Math.max(0, Math.min(1, (x - scrub.x0) / scrub.w)) * o.rp.ms / 1000;
    o.rp.ended = 0;
  }
  elBar.addEventListener('pointerdown', (e) => {
    const o = replayCar();
    if (!o || !shown || !built(o) || e.button > 0 || scrub) return;
    e.preventDefault(); e.stopPropagation();
    try { elBar.setPointerCapture(e.pointerId); } catch { /* (a pointer already gone) */ }
    const r = elBar.getBoundingClientRect();             // (once a drag: the page is not measured while it slides)
    scrub = { id: e.pointerId, x0: r.left, w: Math.max(1, r.width), x: e.clientX, still: performance.now() };
    o.rp.hold = true;
    seek(e.clientX);
    el.classList.add('scrubbing');
  });
  elBar.addEventListener('pointermove', (e) => {
    if (!scrub || e.pointerId !== scrub.id) return;
    if (Math.abs(e.clientX - scrub.x) < 0.5) return;
    scrub.x = e.clientX; scrub.still = performance.now();
    seek(e.clientX);
  });
  function letGo(e) {
    if (!scrub || (e && e.pointerId !== scrub.id)) return;
    scrub = null;
    const o = replayCar();
    if (o) o.rp.hold = paused;
    el.classList.remove('scrubbing');
  }
  // ---- A replay's pause button (Martin 2 Dec 2026: "add small pause button to replays"), on the slider's left: paused,
  // the replay holds its moment as the slider does while held (a still frame, silent, the drag replay's camera too);
  // played, it goes on from there, or from the start once it has ended. The slider still slides while it is paused.
  const elPP = elScrub.querySelector('.pp');
  function setPaused(on) {
    if (paused === on) return;
    paused = on;
    elPP.innerHTML = on ? PLAY : PAUSE;
    elPP.title = on ? 'Play' : 'Pause';
    el.classList.toggle('paused', on);
  }
  elPP.addEventListener('pointerdown', (e) => e.stopPropagation());
  // (the button, or Space on a desktop: Martin 11 Dec 2026, "make spacebar act as pause and if replay has ended let it
  // act as hitting play from the start again")
  function playPause() {
    const o = replayCar();
    if (!o || !shown || !built(o) || scrub) return;
    if (o.rp.ended) { setPaused(false); o.rp.t = 0; o.rp.ended = 0; o.rp.hold = false; return; }
    setPaused(!paused);
    o.rp.hold = paused;
    heldT = o.rp.t;                                   // (paused where it is: the camera stays as it was, no cut)
  }
  elPP.addEventListener('click', (e) => { e.stopPropagation(); elPP.blur(); playPause(); });
  // ---- A replay's arrow keys (Martin 13 Dec 2026: "when watching a replay, clicking left right keyboard buttons skips
  // 5s back and forward"): the replay's moment goes SKIP_S back or on, as the slider let go there. Playing, it plays
  // on from there (past its end it has ended, back from its end it plays again); paused, it is the still frame of
  // that moment. The camera cuts to the car. Nothing is built for it: the pose is read from the recorded lap.
  // A key held down winds through the lap, and so do quick taps: skips that come within SCRUB_REST of the one before
  // leave the map streamed in where it was (windAt, see `held` in frame), as the slider does while it slides, so the
  // spots on the way load nothing; the world comes in round the car where the skipping rests.
  let skipAt = -Infinity, windAt = -Infinity;
  function skip(dir, again = false) {
    const o = replayCar(), now = performance.now();
    if (!o || !shown || !built(o) || scrub || (again && now - skipAt < WIND_MS)) return;
    const rp = o.rp;
    if (dir > 0 && rp.ended) return;                  // (at its end already: its wait there goes on)
    rp.t = Math.max(0, Math.min(rp.ms / 1000, rp.t + dir * SKIP_S));
    rp.ended = 0;
    snap = true;
    if (now - skipAt < SCRUB_REST * 1000) windAt = now;
    skipAt = now;
  }
  for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) elBar.addEventListener(k, letGo);
  // the slider's fill, knob and clock: moved, not laid out again (only when they change)
  function showBar(o) {
    const dur = o.rp.ms / 1000, f = Math.max(0, Math.min(1, o.rp.t / dur));
    if (Math.abs(f - barF) > 1e-4) {
      barF = f;
      elFill.style.transform = `scaleX(${f.toFixed(4)})`;
      elRun.style.transform = `translateX(${(f * 100).toFixed(2)}%)`;
    }
    const txt = clock(o.rp.t);
    if (txt !== barTxt) { barTxt = txt; elNow.textContent = txt; }
  }

  // the players that can be watched, in the online list's order (by name), with your own car first
  const order = () => mp.players().filter((p) => p.id).sort((a, b) => a.name.localeCompare(b.name));
  // (one that can be watched now: on the map and sending)
  const live = (pid) => { const o = mp.remote(pid); return !!(o?.pose && !o.held); };

  function start(to) {
    if (!to || to === id) return;
    const o = mp.remote(to);
    if (!o) return;
    if (!o.pose || o.held) { toast(`${o.name.toUpperCase()} IS ${o.w === 'garage' ? 'IN THE GARAGE' : o.w === 'watch' ? 'WATCHING TOO' : 'NOT ON THE MAP'}`, 2000); return; }
    if (!id && !canStart()) return;
    const was = id;
    if (was) { const w = mp.remote(was); w?.el.classList.remove('watched'); if (w?.rp) mp.stopReplay(); }
    setBack(null);
    letGo(); setPaused(false); held = false; heldT = -1; barF = -1; barTxt = ''; skipAt = windAt = -Infinity;
    id = to; lostAt = 0; uiKey = ''; uiTimer = 0; rpOf = null;
    mp.hold?.(to);
    o.el.classList.add('watched');                // (their name is in the pill)
    shown = false;                                // the camera stays on the last car until the ground there is in
    focus.x = o.pose[0]; focus.z = o.pose[1]; focus.yaw = o.pose[3];
    el.classList.remove('hidden');
    document.body.classList.add('watching');
    onStart(o, !was);
  }

  function stop(why) {
    if (!id) return;
    const o = mp.remote(id);
    o?.el.classList.remove('watched');
    if (o?.rp) mp.stopReplay();                  // (a lap record's replay: gone with the watching)
    letGo(); setPaused(false); held = false; skipAt = windAt = -Infinity;
    id = null; shown = away = false;
    setBack(null);
    mp.hold?.(null);
    el.classList.add('hidden');
    lapUi(null);
    document.body.classList.remove('watching');
    if (why) toast(why, 2400);
    onStop();
  }

  // your own car to where the watched car is, a little behind it (main.js finds the spot and puts it there, which
  // ends the watching): only a player driving on the map now, once the camera is on them, never a record's replay
  const canJump = () => { const o = id && mp.remote(id); return !!(onJump && o && !o.rp && shown && live(id)); };
  function jump() {
    if (!id) return;
    const o = mp.remote(id);
    if (!canJump()) { if (o && !o.rp && shown) toast(`${o.name.toUpperCase()} IS NOT ON THE MAP NOW`, 1800); return; }
    onJump({ x: view.x, y: view.y, z: view.z, yaw: view.yaw, halfLen: view.halfLen }, o);
  }

  // the next or previous player (your own car is one of the stops on the way round)
  function step(dir) {
    const list = order();
    const ids = [null, ...list.map((p) => p.id)];
    let i = ids.indexOf(id);
    if (i < 0) i = 0;
    // (past anyone gone quiet: they could not be watched, and the keys would stick on them)
    for (let k = 1; k < ids.length; k++) {
      const n = ids[(i + dir * k + ids.length * k) % ids.length];
      if (!n) return stop();
      if (live(n)) return start(n);
    }
    stop();
  }

  // keys while watching: Esc back, left and right through the players, or through a replay SKIP_S at a time (before
  // the game's own keys)
  addEventListener('keydown', (e) => {
    if (!id || busy() || e.target?.closest?.('input, textarea, select, [contenteditable]')) return;
    if (e.code === 'Escape') { if (backFn) toLaps(); else stop(); }
    else if (e.code === 'KeyJ') { if (!e.repeat) jump(); }
    else if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
      const dir = e.code === 'ArrowRight' ? 1 : -1;
      if (replayCar()) skip(dir, e.repeat); else if (!e.repeat) step(dir);
    }
    // (a replay: Space pauses and plays it, and plays an ended one from the start; never the handbrake meanwhile)
    else if (e.code === 'Space' && replayCar()) { if (!e.repeat) playPause(); }
    else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);

  // (by the clock, not the game's frame time, which is held back on a slow frame)
  function lost(o) {
    const now = performance.now() / 1000;
    lostAt ||= now;
    const lostFor = now - lostAt;
    // (whom they watch, if they start watching too, is not told: spectating is anonymous)
    if (lostFor <= (o.w === 'garage' ? LOST_S : QUIET_S)) return;
    const why = `${o.name.toUpperCase()} ${o.w === 'garage' ? 'STAYED IN THE GARAGE' : 'LEFT THE MAP'}`;
    const next = order().find((q) => q.id !== id && live(q.id));
    if (next) { start(next.id); toast(why, 2400); } else stop(why);
  }

  function frame(dt) {
    if (!id) return;
    const o = mp.remote(id);
    // a lap record's replay (src/race/replay.js) needs no connection; after the finish line the car waits there a
    // moment before the camera comes back to yours (not while the slider is held there)
    if (o?.rp) {
      if (o.rp.ended && !o.rp.hold && performance.now() / 1000 - o.rp.ended > (o.rp.endS ?? END_S)) return stop('REPLAY FINISHED');
    } else if (!mp.online) return stop('CONNECTION LOST');
    if (!o) {
      // gone offline: on to the next one, if there is anyone left to watch
      const name = elName.textContent;
      const next = order().find((q) => live(q.id));
      if (next) { start(next.id); toast(`${name} LEFT`, 2000); } else stop(`${name} LEFT`);
      return;
    }
    const p = o.pose;
    if (!p || o.held) lost(o);
    else lostAt = 0;
    if (!id || id !== o.id) return;               // (moved on)
    if (p) {
      const rp = o.rp, hold = !!rp?.hold;
      // (a replay's slider held and moving, or its arrow keys winding through it: the map stays streamed in where it
      // was, see scrubbing and skip above)
      const now = performance.now();
      held = (hold && !!scrub && now - scrub.still < SCRUB_REST * 1000) || (!!rp && now - windAt < SCRUB_REST * 1000);
      if (!held) { focus.x = p[0]; focus.z = p[1]; focus.yaw = p[3]; }
      const ready = world.ready(p[0], p[1]);
      // a replay runs once the camera is on it and the ground where the car is has come in (let go of the slider
      // somewhere not loaded yet, it waits there a moment)
      if (rp) rp.run = shown && ready;
      // (the ground where they are must be in before the camera goes there: until then it stays put. A replay
      // once shown keeps the camera on its car: it waits, or it is a still frame of the slider)
      if (ready || (rp && shown)) {
        const fx = Math.sin(p[3]), fz = -Math.cos(p[3]), rx = Math.cos(p[3]), rz = Math.sin(p[3]);
        // (the slider moved the car: the camera cuts to it there, straight behind, as a still picture)
        if (!shown || Math.hypot(p[0] - view.x, p[1] - view.z) > JUMP || (hold && rp.t !== heldT)) snap = true;
        heldT = hold ? rp.t : -1;
        const s = o.spec || CARS[o.car] || CARS.w201;
        view.x = p[0]; view.z = p[1]; view.y = p[2]; view.yaw = p[3]; view.pitch = p[4]; view.roll = p[5];
        view.vx = p[6] * fx + p[7] * fz; view.vy = p[6] * rx + p[7] * rz;
        view.rpm = p[14] ?? 0; view.reversing = !!p[10]; view.inWater = !!((p[20] || 0) & 2);
        // (the gear they are in, sent since 9 Dec 2026: the dial's D3; none from before)
        { const g = gearOfPose(p); view.gear = g > 0 ? g : g < 0 ? view.gear : ''; }
        // (an electric car's power dial, from what it sends: pedal, brake light, motor revs and speed)
        view.kw = s.engine.type === 'ev' ? evKw(s, p[12] || 0, p[9] || 0, (view.rpm * Math.PI / 30 / s.gears[0]) * s.wheelRadius, Math.abs(view.vx), view.reversing) : 0;
        view.spec = s; view.halfLen = o.halfLen; view.halfWid = o.halfWid; view.mark = o.colour;
        shown = away = true;
      }
    } else { view.vx = view.vy = view.rpm = view.kw = 0; }    // (nothing heard of them at all: the dial is not left at their speed)
    if (o.rp) {
      showBar(o);
      const can = shown && built(o);
      if (can !== elScrub.classList.contains('ready')) elScrub.classList.toggle('ready', can);
    }
    lapUi(o);
    if ((uiTimer -= dt) > 0) return;
    uiTimer = 0.25;
    const hot = p && o.live && (p[20] & 8), race = racing(id);
    const lap = mp.lastLap(o.name);
    // (a replay's moment and length are on its slider)
    const wait = o.rp && (!shown || !built(o) || (o.rp.mate && !built(o.rp.mate)) || (!o.rp.run && !o.rp.hold && !o.rp.ended));
    const st = o.rp ? (wait ? 'LOADING…' : o.rp.label || `${o.rp.track === 'raadi' ? 'STAGE' : 'LAP'} RECORD REPLAY`) : !p || o.held ? (o.w === 'garage' ? 'IN THE GARAGE' : o.w === 'away' ? 'AWAY' : o.w === 'watch' ? 'WATCHING TOO' : 'NO SIGNAL') : !shown ? 'LOADING…' : race ? 'IN THE RACE' : hot ? (Math.hypot(p[0] - 2660, p[1] - 470) < 600 ? 'ON THE STAGE' : 'ON A HOTLAP')
      : lap ? `LAST LAP ${fmt(lap.ms)}` : '';
    const kuWait = mp.kudosWait(id) > 0;
    // what drives the car: a record's lap by the board (multiplayer.js loadReplay), a player by their car's flags
    // (nothing from a page from before that was sent, or while nothing is heard of them)
    const dev = o.rp ? o.rp.inp : p && o.live ? inpOfPose(p) : null;
    const jumpable = canJump();
    const key = `${o.name}|${o.colour}|${o.car}|${st}|${order().length}|${kuWait}|${mp.stealth}|${!!o.rp}|${dev || ''}|${jumpable}`;
    if (key === uiKey) return;
    uiKey = key;
    elScrub.classList.toggle('hidden', !o.rp);
    if (o.rp) elEnd.textContent = fmt(o.rp.ms);
    elDot.style.setProperty('--c', o.colour);
    elName.textContent = o.name.toUpperCase();
    elCar.textContent = CARS[o.car]?.short || '';
    // (a small mark of what it is or was driven with, after the car: Martin 27 Nov)
    elDev.innerHTML = dev ? inpIcon(dev, (n) => `${o.rp ? 'DRIVEN' : 'DRIVING'} WITH A ${n}`) : '';
    elSt.textContent = st;
    elSt.classList.toggle('hot', !!(hot || race || o.rp));
    { const h = o.rp ? HINT_RP : HINT; if (h !== hintIs) elHint.innerHTML = hintIs = h; }
    elHint.classList.toggle('hidden', touch || (!o.rp && order().length < 2));
    if (touch) el.classList.toggle('solo', order().length < 2 || !!o.rp);
    elKu.classList.toggle('wait', kuWait);
    elKu.classList.toggle('hidden', !!mp.stealth || !!o.rp);
    elJump.classList.toggle('hidden', !onJump || !!o.rp);
    elJump.classList.toggle('off', !jumpable);
  }
  // ---- the lap clock (see lapEl above), every frame while the camera is on the watched car; the page is touched only
  // where something changed
  const SPLIT_S = 4;                // s a split or a finish stays under the clock
  function lapUi(o) {
    let ms = null, run = false, g = false, sp = null;
    if (o && shown) {
      const rp = o.rp;
      if (rp) {
        // (a record lap's replay or a terrace lap's: not an ERM jump's or a drag run's)
        if (rp.lapMs > 0 && !rp.drag && rp.track !== 'ermjump' && built(o)) {
          if (rpOf !== rp) { rpOf = rp; rpSplits = mp.replaySplits?.(rp) || null; trail = rp.drift && driftTrail ? driftTrail(rp) : null; }
          driftUi(trail, rp);
          g = rp.track === 'raadi';
          const t = rp.t * 1000;
          ms = rp.ended ? rp.lapMs : Math.min(t, rp.lapMs); run = !rp.ended;
          if (rp.ended) sp = { fin: true, ms: rp.lapMs, age: 0 };
          else if (rpSplits) {
            for (let i = rpSplits.length - 1; i >= 0; i--) if (rpSplits[i] > 0 && rpSplits[i] <= t) { sp = { i, ms: rpSplits[i], age: (t - rpSplits[i]) / 1000 }; break; }
          }
        }
      } else {
        driftUi(null, null);
        const v = mp.lapView?.(o.id);
        if (v) { ms = v.ms; run = v.run; g = v.g; sp = v.sp; }
      }
    }
    if (sp && sp.age > (sp.x ? 2.5 : SPLIT_S)) sp = null;
    const on = ms != null || !!sp;
    if (on !== lapOn) { lapOn = on; lapEl.classList.toggle('hidden', !on); }
    if (!on) return;
    const txt = ms == null ? '' : run ? fmt2(ms) : fmt(ms);
    if (txt !== lapTxt) { lapTxt = txt; lapTime.textContent = txt; }
    // (the split line: SPLIT n, FINISH or LAP CANCELLED, with the gap to the car's record where the driver had one)
    const key = `${g}|${run}|${ms == null}|${sp ? `${sp.i}|${sp.ms}|${sp.r}|${sp.fin}|${sp.x}` : ''}`;
    if (key === lapKey) return;
    lapKey = key;
    lapLbl.textContent = g ? 'STAGE' : 'LAP';
    lapEl.classList.toggle('fin', !run && ms != null);
    lapEl.classList.toggle('bare', ms == null);
    if (!sp) { lapSp.innerHTML = ''; return; }
    if (sp.x) { lapSp.innerHTML = `<span class="x">${g ? 'RUN' : 'LAP'} CANCELLED</span>`; return; }
    const d = sp.r > 0 ? (sp.ms - sp.r) / 1000 : null;
    lapSp.innerHTML = `<span>${sp.fin ? 'FINISH' : `SPLIT ${(sp.i || 0) + 1}`}</span><b>${sp.fin ? fmt(sp.ms) : fmt2(sp.ms)}</b>`
      + (d == null ? '' : `<i class="${d <= 0 ? 'ahead' : 'behind'}"><em>REC</em>${d <= 0 ? '−' : '+'}${Math.abs(d).toFixed(2)}</i>`);
  }
  // (the drift line: the score at this moment of the replay, its combo while a slide counts, and the slide's own points
  // as they build up (+n), held a moment once it ends: banked, the score nods; a spin, SPIN −n (a drift run's own word for it: `gone`). All read off the trail at
  // this moment, so the slider and the arrow keys show it right either way; written only when it changes)
  const fmtPts = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u2009');
  const HOLD_N = 7;                 // samples (0.7 s) a slide's points stay after it ends, as the live pill's fade
  function driftUi(tr, rp) {
    if (tr !== wdOf) { wdOf = tr; wdEl.classList.toggle('hidden', !tr); wdP = wdXn = wdCn = wdBank = -1; wdK = 0; }
    if (!tr) return;
    const i = Math.max(0, Math.min(tr.n - 1, rp.ended ? tr.n - 1 : Math.floor(rp.t / tr.step)));
    const p = tr.pts[i], xn = tr.live[i] && tr.combo[i] > 10 ? tr.combo[i] : 0;
    // (the slide going on, or the last that ended within HOLD_N samples)
    let c = tr.chain[i], spin = false, end = -1;
    if (c === 0) {
      for (let j = i; j > 0 && j > i - HOLD_N; j--) {
        if (tr.chain[j] === 0 && tr.chain[j - 1] > 0) { end = j; spin = tr.spun[j] > 0; c = spin ? tr.spun[j] : tr.chain[j - 1]; break; }
      }
    }
    if (p !== wdP) { wdP = p; setText(wdPts, fmtPts(p)); }
    // (a slide banked as the replay plays on: the score's nod, as the live pill's when its +n lands)
    if (end >= 0 && end !== wdBank) {
      if (!spin && i - end <= 1) { wdPts.classList.remove('pop'); void wdPts.offsetWidth; wdPts.classList.add('pop'); }
      wdBank = end;
    }
    if (xn !== wdXn) { wdXn = xn; setText(wdX, xn ? `×${(xn / 10).toFixed(1)}` : ''); wdEl.classList.toggle('on', !!xn); }
    const k = c > 0 ? (spin ? 3 : end >= 0 ? 2 : 1) : 0;     // (none, going, banked, spun)
    if (c !== wdCn || k !== wdK) {
      if (k !== wdK) wdC.className = k === 3 ? 'spin' : k === 2 ? 'done' : k === 1 ? 'go' : '';
      wdCn = c; wdK = k;
      setText(wdC, k === 0 ? '' : k === 3 ? `${tr.gone || 'SPIN'} −${fmtPts(c)}` : `+${fmtPts(c)}`);
    }
  }
  // (a lap clock to the hundredth: 1:07.42)
  const fmt2 = (ms) => { const c = Math.floor(ms / 10); return `${Math.floor(c / 6000)}:${String(Math.floor((c % 6000) / 100)).padStart(2, '0')}.${String(c % 100).padStart(2, '0')}`; };
  // (a moment of a replay, to the tenth: 1:07.4)
  const clock = (t) => { const d = Math.floor(t * 10); return `${Math.floor(d / 600)}:${String(Math.floor((d % 600) / 10)).padStart(2, '0')}.${d % 10}`; };
  const fmt = (ms) => `${Math.floor(ms / 60000)}:${((ms % 60000) / 1000).toFixed(3).padStart(6, '0')}`;

  return {
    start, stop, step, frame, jump,
    // the way back to where the replay was opened (LAP TIMES): a button beside BACK TO MY CAR, and Esc
    backTo(fn) { if (id) setBack(fn); },
    get id() { return id; },
    get active() { return !!id; },
    // the camera and the HUD follow this car once the ground under it is in (else our own)
    get view() { return id && shown ? view : null; },
    // where the world should be streamed in: the watched car, even before the camera is there
    get focus() { return id ? focus : null; },
    // the camera should cut to the car instead of easing (a new car, or a jump across the map)
    takeSnap() { const s = snap; snap = false; return s; },
    // a replay's slider is being slid (or its arrow keys wind through it): what streams in round the camera (ground
    // pictures, parked cars) stays where `focus` is meanwhile
    get scrubbing() { return !!id && held; },
    // the camera has left our own car for a watched one (and stays away as it goes from one watched car to the next)
    get away() { return !!id && away; },
  };
}
