// A timed lap's drift score as it is driven: the pill beside the lap's box, the slide's counter at the bottom, the pool of light
// under the car, the marks that fly up and the slight sounds. Made for Rapla's kart track (Martin, 14 and 19 Dec 2026) inside
// src/race/race.js; a file of its own since 24 Dec 2026, when Vantaa's kart track got the same ("add drift to Vantaa kart with same
// approach as in rapla"), whose lap is src/race/rxlap.js. The score is counted from the samples the lap's replay keeps as they are
// written down (src/race/driftscore.js: "create small drift score counter somwehre and if a lap is completed, then yu see also
// you r drift score"), and shown as the Audru drift run's pill was (7 Dec; "use the same drift scoring metrics displaay/view that was
// used then? i thik there is room on the right of the time area above"): DRIFT, the score, the combo and the angle, beside the
// lap's box on a computer and under its best on a phone.
import * as THREE from 'three';
import { fader } from './fade.js';
import { fogBlack } from '../fogblack.js';
import { dimsOf } from './raplalimits.js';
import { driftScorer, holdOf, COMBO_MAX, DRIFT_SPIN } from './driftscore.js';

// the pill's row in a lap's panel (style.css .ld), and the line of the board's record and your best under the times (.ldr)
export const DRIFT_ROW = '<div class="ld hidden"><div class="l1"><b class="s">0</b><span class="x">×1.0</span></div><div class="sub"><span class="t">DRIFT</span><span class="a"><svg class="arc" viewBox="0 0 40 22" aria-hidden="true"><path class="bg" d="M4 20A16 16 0 0 1 36 20"/><path class="band" d="M4.93 14.62A16 16 0 0 1 15.49 4.65"/><line class="nd" x1="20" y1="20" x2="20" y2="6"/></svg><em>0°</em></span><span class="cw"><span class="c">+0</span></span></div><div class="m"><i></i></div></div>';
export const DRIFT_BEST = '<div class="ldr hidden"></div>';

// (the drift board says the lap's tyres: the kind on for at least 60 % of it, else both, the more used first; Martin
// 19 Dec 2026: "for drift records list the tire type that was used at least for 60% of the lap")
export const driftTyres = (tyT, now) => {
  const r = tyT.road || 0, g = tyT.gravel || 0, t = r + g;
  if (!(t > 0)) return now === 'gravel' ? 'gravel' : 'road';
  return r >= 0.6 * t ? 'road' : g >= 0.6 * t ? 'gravel' : g > r ? 'gravel+road' : 'road+gravel';
};
export const fmtDrift = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u2009');

// a finished lap's score in the pill that shows its time (#lapsplit, #rxsplit), was: the best before it: a row of its own under
// the time so the pill stays as narrow as the lap box, for 10 s (true: the caller sets that), on a phone in the one line and gone at
// the usual time, as the pill covers the lap box there (Martin 19 Dec 2026)
export function driftSplit(split, pts, was) {
  const dr = `<span class="dr">${pts > was && was ? 'BEST DRIFT' : 'DRIFT'}</span><b class="dr">${fmtDrift(pts)}</b>`;
  if (document.body.classList.contains('touch')) { split.insertAdjacentHTML('beforeend', dr); return false; }
  split.innerHTML = `<div class="r">${split.innerHTML}</div><div class="r">${dr}</div>`;
  split.classList.add('two');
  return true;
}

// the best score in a browser's own laps
export const bestDrift = (laps) => { let m = 0; for (const l of laps) if (l.drift > m) m = l.drift; return m; };

// (Rapla: the drift board's record and your best drift under the times, Martin 19 Dec 2026: "show perhaps my best, record best
// lap drift score too. there seems to be more room in the main timer area"; the board from the room, your best the higher of the
// board's row and this browser's laps). el: the panel's .ldr
export function driftBest(el) {
  let key = '';
  return (laps, top, name = '') => {
    let mine = bestDrift(laps);
    const first = top?.[0] || null, me = name.toLowerCase();
    const row = me && top ? top.find((r) => (r.name || '').toLowerCase() === me) : null;
    if (row && row.pts > mine) mine = row.pts;
    const k = `${first?.pts}|${first?.name}|${mine}`;
    if (k === key) return;
    key = k;
    const esc = (t) => String(t).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    const rec = first ? `<span><em>DRIFT RECORD</em><b>${fmtDrift(first.pts)}</b><small>${esc(first.name)}</small></span>` : '';
    const own = mine ? `<span><em>YOUR BEST DRIFT</em><b>${fmtDrift(mine)}</b></span>` : '';
    el.innerHTML = rec + own;
    el.classList.toggle('hidden', !rec && !own);
  };
}

// lap: the course's { pts, hw } (driftscore.js driftScorer); panel: the lap's box with DRIFT_ROW in it; rec: its replay's recorder
// (replay.js); screenAt(x, y, z): where a place is on the screen; sound(kind, n): src/audio.js drift. score: a scorer of the
// caller's own in driftscore.js's shape, with the combo's top (Ahvenisto's drift runs, src/race/ahvdriftlap.js, count their own),
// what stands beside the counter at the bottom and before the points a mistake took
export function createDriftHud({ scene, panel, rec, lap = null, screenAt = null, sound = null, score = null, comboMax = COMBO_MAX, word = 'SLIDE', gone = 'SPIN' }) {
  const drift = score || driftScorer(lap);
  let driftDims, driftHold;    // (the car's wheels, for the track's limits, and how long its combo holds: set each frame of a lap below)
  if (!score) rec.tap((buf, at) => drift.step(buf[at] / 100, buf[at + 1] / 100, buf[at + 3] / 1000, driftDims, driftHold));
  const elDriftRow = panel.querySelector('.ld'), elDrift = panel.querySelector('.ld .s');
  const elDriftX = panel.querySelector('.ld .x');
  const elDriftM = panel.querySelector('.ld .m i'), elDriftC = panel.querySelector('.ld .c');
  let driftShown = -1, driftLive = false, driftX = '', driftA = '', driftMax = false, driftLost = 0, driftFade = false;
  const elDriftAt = panel.querySelector('.ld .a em'), elArc = panel.querySelector('.ld .arc'), elNeedle = panel.querySelector('.ld .arc .nd');
  let driftM = -1, driftC = -1, driftHeld = 0, driftDrain = false, driftB = '', driftArc = '', driftNd = -1;
  // How a slide that is being scored shows (Martin 19 Dec 2026, of seven ideas: "lets to 1-4 and 6-7 ... 1: put the
  // slide counter where you usually see the trialing players distance under you perhaps? and 7 sound, very slight
  // only"). 1: the slide's own points counting at the bottom's middle (where a race's gap to the car behind stands,
  // #rbehind), flying up into the score as the slide ends; 2: the pill breathing cyan while it scores, quicker with each
  // whole combo, grey glass while nothing scores; 3: the combo's line drains pink over the grace second a slide can be
  // caught in; 4: the angle on an arc with the band of full marks; 6: a neon pool of light on the ground under the car;
  // 7: a soft pip each 500 points of a slide and two soft notes a whole combo (src/audio.js drift). Text written only
  // when it changes; the pill's breath and the flight are the browser's own animations.
  const SLIDE_MIN = 200;
  const slideEl = document.createElement('div');
  let slideShown = -1, slideX = '', slideOn = false, slideGrace = false, slideTick = 0, slideFly = null;
  slideEl.id = 'dslide'; slideEl.className = 'hidden';
  slideEl.innerHTML = '<b>+0</b><span class="x">×1.0</span><i></i>';
  document.querySelector('#hud').appendChild(slideEl);
  slideEl.lastChild.textContent = word;
  const slideB = slideEl.firstChild, slideXe = slideEl.children[1];
  // (a slide that ended in a spin says what it lost and fades on its way, Martin 19 Dec 2026: "throw away"; and it no
  // longer flies up into the score but falls off to the side, tumbling, Martin 20 Dec 2026: "the score counter under
  // the car should not throw the number up, but perhaps throw it down or to the side with some animation short")
  const slideHome = (pts, spin = false, side = 1) => {
    if (slideFly || document.hidden || typeof Element.prototype.animate !== 'function') return;
    const from = slideB.getBoundingClientRect(), to = elDrift.getBoundingClientRect();
    if (!(from.width > 0) || (!spin && !(to.width > 0))) return;
    const el = document.createElement('i');
    el.className = spin ? 'dfly dhome spin' : 'dfly dhome'; el.textContent = spin ? `${gone} −${fmtDrift(spin)}` : '+' + fmtDrift(pts);
    el.style.left = `${from.left + from.width / 2}px`; el.style.top = `${from.top + from.height / 2}px`;
    document.body.appendChild(el);
    if (spin) {
      // (a short throw: a hop, then down and away to the side it spun out to, turning and shrinking as it fades)
      const dx = side * Math.min(170, innerWidth * 0.16), r = side * 34;
      slideFly = el.animate([
        { transform: 'translate(-50%, -50%) rotate(0deg) scale(1.1)', opacity: 1 },
        { transform: `translate(calc(-50% + ${dx * 0.25}px), calc(-50% - 16px)) rotate(${r * 0.2}deg) scale(1)`, opacity: 1, offset: 0.22 },
        { transform: `translate(calc(-50% + ${dx * 0.7}px), calc(-50% + 22px)) rotate(${r * 0.7}deg) scale(.85)`, opacity: 0.7, offset: 0.65 },
        { transform: `translate(calc(-50% + ${dx}px), calc(-50% + 64px)) rotate(${r}deg) scale(.7)`, opacity: 0 },
      ], { duration: 620, easing: 'cubic-bezier(.3, 0, .7, 1)' });
      slideFly.onfinish = slideFly.oncancel = () => { el.remove(); slideFly = null; };
      return;
    }
    const dx = to.left + to.width / 2 - from.left - from.width / 2, dy = to.top + to.height / 2 - from.top - from.height / 2;
    slideFly = el.animate([
      { transform: 'translate(-50%, -50%) scale(1)', opacity: 1 },
      { transform: `translate(calc(-50% + ${dx * 0.5}px), calc(-50% + ${dy * 0.5}px)) scale(.8)`, opacity: 0.9, offset: 0.5 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(.45)`, opacity: 0 },
    ], { duration: 650, easing: 'cubic-bezier(.5, 0, .3, 1)' });
    slideFly.onfinish = slideFly.oncancel = () => {
      el.remove(); slideFly = null;
      elDrift.classList.remove('pop'); void elDrift.offsetWidth; elDrift.classList.add('pop');
    };
  };
  // 6: the pool of light, one flat quad under the car with a small painted fall-off, cyan to hot pink by the combo,
  // faded in and out (the colour and the opacity: no program changes)
  const poolFade = fader(0.35), poolCol = [new THREE.Color(0x158fa8), new THREE.Color(0xa0187f)];
  const pool = (() => {
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128;
    const g = cv.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.setTransform(1, 0, 0, 2, 0, 0); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const mat = fogBlack(new THREE.MeshBasicMaterial({ color: 0x2ff3ff, map: tex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    const geo = new THREE.PlaneGeometry(3.6, 6.6); geo.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(geo, mat); m.visible = false; m.renderOrder = 2; m.name = 'drift pool';
    scene.add(m);
    return m;
  })();
  const poolPut = (car, on, c) => {
    const k = poolFade(on);
    pool.visible = k > 0;
    if (!pool.visible) return;
    pool.material.opacity = 0.45 * k;
    pool.material.color.copy(poolCol[0]).lerp(poolCol[1], Math.max(0, Math.min(1, (c - 1) / (comboMax - 1))));
    pool.position.set(car.x, (car.y || 0) + 0.05, car.z);
    pool.rotation.y = -car.yaw;
  };
  // (what changes in the pill, the counter and the pool each frame of a lap; off: no lap running)
  function driftShow(car, live, c, x, fade, off = false) {
    if (off) {
      if (slideOn) { slideOn = false; slideEl.classList.add('hidden'); }
      slideShown = -1; slideTick = 0;
      if (pool.visible) poolPut(car, false, 1);
      return;
    }
    // (3: the combo's line, drained over the grace second while no slide counts)
    const gr = drift.grace, m = Math.round((c - 1) / (comboMax - 1) * gr * 100) / 100;
    if (m !== driftM) { driftM = m; elDriftM.style.transform = `scaleX(${m})`; }
    const drain = !live && c > 1;
    if (drain !== driftDrain) { driftDrain = drain; elDriftRow.classList.toggle('drain', drain); }
    // (2: the breath's pace by the whole combo)
    const b = live ? String(Math.min(5, Math.floor(c + 1e-9))) : '';
    if (b !== driftB) { driftB = b; if (b) elDriftRow.dataset.b = b; else delete elDriftRow.dataset.b; }
    // (4: the needle over 0 to DRIFT_SPIN (110) degrees: cyan in the band that scores, white over full marks, red past a spin's)
    const raw = Math.abs(drift.angle), nd = Math.round(Math.min(raw, DRIFT_SPIN) * 180 / DRIFT_SPIN) - 90;
    if (nd !== driftNd) { driftNd = nd; elNeedle.style.transform = `rotate(${nd}deg)`; }
    const arc = raw > DRIFT_SPIN ? 'arc over' : raw >= 45 ? 'arc full' : raw >= 12 ? 'arc in' : 'arc';
    if (arc !== driftArc) { driftArc = arc; elArc.setAttribute('class', arc); }
    const ch = drift.chain;
    if (ch > 0) driftHeld = ch; else if (!fade || drift.spun) driftHeld = 0;
    if (driftHeld !== driftC) { driftC = driftHeld; elDriftC.textContent = '+' + fmtDrift(driftHeld); }
    // (1: the slide's counter at the bottom; a slide that ended flies home to the score. 7: a pip each 500 points)
    if (ch !== slideShown) {
      if (ch === 0 && slideShown >= SLIDE_MIN) { const cut = drift.spun; slideHome(slideShown - cut, cut > 0 && cut, drift.angle < 0 ? -1 : 1); }
      slideShown = ch;
      if (ch > 0) slideB.textContent = '+' + fmtDrift(ch);
      const t = Math.floor(ch / 500);
      if (t > slideTick && ch > 0) sound?.('tick', c);
      slideTick = t;
    }
    if (x !== slideX) { slideX = x; slideXe.textContent = x; slideEl.classList.toggle('max', c >= comboMax); }
    // (shown from SLIDE_MIN points of a slide on, Martin 19 Dec 2026: "start the counter from a drift over 200 points")
    const sOn = ch >= SLIDE_MIN;
    if (sOn !== slideOn) { slideOn = sOn; slideEl.classList.toggle('hidden', !sOn); }
    if (drain !== slideGrace) { slideGrace = drain; slideEl.classList.toggle('grace', drain); }
    // (6)
    poolPut(car, live, c);
  }
  // The standout moments of a slide fly up to the pill as a small mark (Martin 14 Dec 2026: "when a successful
  // transition or some nice multiplier was reache,d then let it come from the center of the car to the top where the
  // scoring is ... very subtle and non inrusive that will nto be triggered with shorter regular drifts"): a change of
  // side inside a slide whose combo has passed SWITCH_AT (four seconds of sliding), and each whole multiplier from x2
  // (eight seconds of one slide). One mark at a time, one element moved by the browser's own animation (no work in
  // the frame), gone after FLY_MS; nothing while the pill is not on the screen.
  const SWITCH_AT = 1.48, FLY_MS = 750;
  let flySide = 0, flyStep = 1, flying = null;
  const flyUp = (text, car) => {
    if (flying || !screenAt || document.hidden || typeof Element.prototype.animate !== 'function') return;
    const at = screenAt(car.x, (car.y || 0) + 0.8, car.z), to = elDriftX.getBoundingClientRect();
    if (!at || !(to.width > 0)) return;
    const el = document.createElement('i');
    el.className = 'dfly'; el.textContent = text;
    el.style.left = `${at.x}px`; el.style.top = `${at.y}px`;
    document.body.appendChild(el);
    const dx = to.left + to.width / 2 - at.x, dy = to.top + to.height / 2 - at.y;
    flying = el.animate([
      { transform: 'translate(-50%, -50%) scale(.7)', opacity: 0 },
      { transform: 'translate(-50%, -80%) scale(1)', opacity: 0.9, offset: 0.18 },
      { transform: `translate(calc(-50% + ${dx * 0.7}px), calc(-50% + ${dy * 0.7}px)) scale(.8)`, opacity: 0.9, offset: 0.7 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(.6)`, opacity: 0.2 },
    ], { duration: FLY_MS, easing: 'cubic-bezier(.45, 0, .3, 1)' });
    flying.onfinish = flying.oncancel = () => {
      el.remove(); flying = null;
      elDriftX.classList.remove('pop'); void elDriftX.offsetWidth; elDriftX.classList.add('pop');
    };
  };

  return {
    // the car that is driving: its wheels for the track's limits and how long its combo lives, set before the lap's samples are kept
    car(spec) { driftDims = dimsOf(spec); driftHold = holdOf(spec); },
    reset() { drift.reset(); },
    get points() { return drift.points; },
    // (a mark of the caller's own flying up to the pill, as a change of side's; true if it went)
    fly(text, car) { if (flying) return false; flyUp(text, car); return !!flying; },
    // every frame the lap's panel shows (time: the lap clock; running: a lap is on)
    frame(car, time, running) {
      // (written only when it changes: ten times a second at the most)
      const on = running && rec.on, pts = on ? drift.points : -1, live = on && drift.live;
      if (pts !== driftShown) { driftShown = pts; elDriftRow.classList.toggle('hidden', !on); if (on) elDrift.textContent = fmtDrift(pts); }
      if (live !== driftLive) { driftLive = live; elDriftRow.classList.toggle('on', live); }
      if (on) {
        const c = drift.combo, x = '×' + c.toFixed(1), a = Math.round(Math.min(Math.abs(drift.angle), 99)) + '°', max = c >= comboMax;
        if (x !== driftX) { driftX = x; elDriftX.textContent = x; }
        if (a !== driftA) { driftA = a; elDriftAt.textContent = a; }
        if (max !== driftMax) { driftMax = max; elDriftX.classList.toggle('max', max); }
        // (a combo that went: its ×1.0 pale for a moment, as the Audru pill had it, and the slide's points kept
        // as they ended meanwhile)
        if (drift.lost) driftLost = time + 0.7;
        const fade = time < driftLost;
        if (fade !== driftFade) { driftFade = fade; elDriftRow.classList.toggle('lost', fade); }
        // (Martin 19 Dec 2026, of four drafts: "the layout and details of D" in the pill on the right: the combo
        // as a line filling to ×5 and the slide's own points under the score; a transform, no layout)
        driftShow(car, live, c, x, fade);
        // (the standout moments: a change of side in a long slide, a whole multiplier from x2)
        if (c <= 1) { flySide = 0; flyStep = 1; }
        else if (live) {
          const side = Math.sign(drift.angle), step = Math.floor(c + 1e-9);
          if (step > flyStep && step >= 2) { flyUp(`×${step}`, car); sound?.('step', step); }
          else if (flySide && side && side !== flySide && c >= SWITCH_AT) flyUp(`⇄ ×${c.toFixed(1)}`, car);
          flyStep = step; if (side) flySide = side;
        }
      } else driftShow(car, false, 1, '', false, true);
    },
  };
}
