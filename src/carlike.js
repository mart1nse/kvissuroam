// A thumbs up by pointing at a player's car (Martin, 2026-11-29: "when i hover my mouse over a player then the
// option should pop up to give like to the player. a thumbs up half opaque icon appears onto the car during hover
// and i can give the like clicking on it. on phone perhaps i would need to tap the players car and it gives the
// like. tapping again removes it if accidental").
//
// Desktop: with the mouse over another player's car (moved in the last few seconds, so a car driving under a
// pointer left resting on the screen does not light up) a half see-through neon thumb stands over its roof; a
// click gives a thumbs up (the same as the online list's button, src/kudos.js); clicking it again within a minute
// takes it back. Phones: a tap on the car gives one, and the thumb shows over the car with TAP AGAIN TO TAKE BACK;
// a second tap within that minute takes it back. Only the screen outside the pedals and buttons is the car's: a
// finger on a pedal is the pedal's (src/input.js).
//
// Light by design: no ray against the car's triangles. Each car near is a box of its length, width and height,
// whose eight corners are projected to the screen (a few hundred small sums for a crowd, on desktop only while the
// mouse is in use, on phones only at a tap), and the pointer is tested against the box's outline on the screen.
// The thumb is one small element over the picture, moved only when its place changes by a pixel.
import * as THREE from 'three';
import { THUMB } from './net/people.js';
import { KUDOS_PAIR } from './net/kudosrules.js';

const ACTIVE_MS = 6000;     // the mouse counts as in use this long after it last moved
const RANGE = 120;          // cars further off than this (m) are not pointed at
const SHOW_GIVEN = 1.3, SHOW_GIVEN_TOUCH = 2.8, SHOW_BACK = 1.4, SHOW_WAIT = 1.1;   // seconds the thumb stays after a click or tap

export function createCarLike({ mp, camera, canvas, root, touch, can }) {
  const el = document.createElement('div');
  el.id = 'carlike';
  el.innerHTML = `<i>${THUMB}</i><span></span>`;
  root.appendChild(el);
  const say = el.querySelector('span');
  const cars = [], V = new THREE.Vector3();
  let px = 0, py = 0, inside = false, moved = -1e9;
  let flash = null;               // { id, kind, until } after a click or tap: the thumb stays over that car
  let shownTf = '', shownCls = '', shownSay = '', shownSize = 0, on = false, cursor = '';

  // the car whose outline on the screen holds (x, y) px (the nearest of those that do), with the place over its
  // roof for the thumb and its height on the screen: { id, x, y, h } or null
  const hitOut = { id: '', x: 0, y: 0, h: 0 };
  function hit(x, y, pad, only = null) {
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return null;
    mp().pointCars(cars, RANGE);
    let best = null, bd = Infinity;
    for (const c of cars) {
      if (only && c.id !== only) continue;
      const cx = camera.position.x - c.x, cz = camera.position.z - c.z, d = cx * cx + cz * cz + (camera.position.y - c.y) ** 2;
      if (d >= bd) continue;
      // (far from the pointer by more than the car could reach on the screen: one point projected, not eight)
      if (!only) {
        V.set(c.x, c.y + c.h / 2, c.z).project(camera);
        if (V.z > 1 || V.z < -1) continue;
        const r = (c.hl + c.hw + c.h) * H / (2 * Math.tan(camera.fov * Math.PI / 360) * Math.sqrt(d)) + pad;
        if (Math.abs((V.x + 1) / 2 * W - x) > r || Math.abs((1 - V.y) / 2 * H - y) > r) continue;
      }
      const fx = Math.sin(c.yaw), fz = -Math.cos(c.yaw), rx = -fz, rz = fx;
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, behind = false;
      for (let k = 0; k < 8 && !behind; k++) {
        const l = k & 1 ? c.hl : -c.hl, w = k & 2 ? c.hw : -c.hw, h = k & 4 ? c.h : 0.1;
        V.set(c.x + fx * l + rx * w, c.y + h, c.z + fz * l + rz * w).project(camera);
        if (V.z > 1 || V.z < -1) behind = true;
        const sx = (V.x + 1) / 2 * W, sy = (1 - V.y) / 2 * H;
        if (sx < x0) x0 = sx; if (sx > x1) x1 = sx; if (sy < y0) y0 = sy; if (sy > y1) y1 = sy;
      }
      if (behind) continue;
      // (only: the car the thumb is shown over, wherever the pointer is)
      if (!only && (x < x0 - pad || x > x1 + pad || y < y0 - pad || y > y1 + pad)) continue;
      V.set(c.x, c.y + c.h + 0.2, c.z).project(camera);
      bd = d; best = hitOut;
      best.id = c.id; best.x = (V.x + 1) / 2 * W; best.y = Math.min(y0, (1 - V.y) / 2 * H); best.h = y1 - y0;
    }
    return best;
  }

  // what a click or tap on this car does now: 'back' (takes ours back), 'can' (gives one), 'wait' (not now)
  const stateOf = (id) => (mp().canUndo(id) ? 'back' : mp().kudosWait(id) > 0 ? 'wait' : 'can');

  // a click (desktop) or tap (phones) at (x, y) px on the picture: true when it was on a car
  function tap(x, y) {
    const m = mp();
    if (!m?.online || m.stealth || !can()) return false;
    const h = hit(x, y, touch ? 16 : 3);
    if (!h) return false;
    const t = performance.now() / 1000, s = stateOf(h.id);
    if (s === 'back') { m.unkudos(h.id); flash = { id: h.id, kind: 'gone', until: t + SHOW_BACK }; }
    else if (s === 'can' && m.kudos(h.id)) flash = { id: h.id, kind: 'given', until: t + (touch ? SHOW_GIVEN_TOUCH : SHOW_GIVEN), pop: true };
    else flash = { id: h.id, kind: 'wait', until: t + SHOW_WAIT };
    return true;
  }

  function hide() {
    if (!on) return;
    on = false; el.classList.remove('on');
    if (cursor) { cursor = ''; canvas.style.cursor = ''; }
  }

  // each frame, after the picture is drawn (this frame's camera): the thumb over the car pointed at, or none
  function frame(active) {
    const m = mp();
    if (!active || !m?.online || m.stealth || !can()) { flash = null; hide(); return; }
    const t = performance.now() / 1000;
    if (flash && t > flash.until) flash = null;
    let h = null, kind = '';
    if (flash) { h = hit(0, 0, 0, flash.id); kind = flash.kind; if (!h) flash = null; }
    if (!h && !touch && inside && performance.now() - moved < ACTIVE_MS) { h = hit(px, py, 3); if (h) kind = 'hover'; }
    if (!h) { hide(); return; }
    // (after a click: given, then the thumb as hovering shows it; a car we gave one to a moment ago: solid)
    const s = stateOf(h.id);
    if (kind === 'hover') kind = s === 'back' ? 'given' : s;
    const words = kind === 'given' ? (touch ? 'TAP AGAIN TO TAKE BACK' : flash ? '' : 'CLICK TO TAKE BACK')
      : kind === 'gone' ? 'TAKEN BACK'
      : kind === 'wait' && m.kudosWait(h.id) === Infinity ? `${KUDOS_PAIR} GIVEN TODAY` : '';
    const size = Math.round(Math.max(touch ? 38 : 36, Math.min(touch ? 60 : 56, h.h * 0.6)));
    const tf = `translate(${Math.round(h.x)}px, ${Math.round(h.y)}px)`;
    const cls = `on ${kind}${flash?.pop ? ' pop' : ''}`;
    if (flash) flash.pop = false;
    if (!on) on = true;
    if (tf !== shownTf) { shownTf = tf; el.style.transform = tf; }
    if (size !== shownSize) { shownSize = size; el.style.setProperty('--s', `${size}px`); }
    if (cls !== shownCls || !el.classList.contains('on')) {
      // (the pop plays again: off for a moment)
      if (cls.includes('pop')) { el.className = ''; void el.offsetWidth; }
      shownCls = cls; el.className = cls;
    }
    if (words !== shownSay) { shownSay = words; say.textContent = words; }
    const cur = !touch && kind !== 'wait' ? 'pointer' : '';
    if (cur !== cursor) { cursor = cur; canvas.style.cursor = cur; }
  }

  if (!touch) {
    canvas.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      const rc = canvas.getBoundingClientRect();
      px = e.clientX - rc.left; py = e.clientY - rc.top; inside = true; moved = performance.now();
    }, { passive: true });
    canvas.addEventListener('pointerleave', () => { inside = false; }, { passive: true });
  }

  return { tap, frame };
}
