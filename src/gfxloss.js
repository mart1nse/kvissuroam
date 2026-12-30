// The graphics taken away while the game was in the background, and the game brought back whole.
//
// An Android phone that switches to another app and back can throw away everything the browser held on
// the graphics card: the WebGL context (every texture, model and the car paint's reflections) and the
// pictures of painted canvases (Chrome clears a 2D canvas whose context it lost). three.js sends textures
// and models again by itself, but the painted house fronts, ground and car pictures are gone at their
// source: on phones the game lets the big canvases go once the card has them (world/phonetex.js), and
// Chrome blanks the rest. What came back was a city with black houses, ground and cars (Martin's Android,
// 21 Nov 2026, after the lap times screen and another app).
//
// Painting all of that again would mean every hand-built place keeping its painting recipe, and keeping
// the pictures somewhere safe would cost memory or time on every phone every drive. So nothing is done
// while the game runs: when the graphics are lost the page is loaded again once it is back on screen,
// with the car where it was (the menu says BACK WHERE YOU WERE and DRIVE goes on from there). Nothing is
// added to a frame; one listener per canvas, set when its 2D context is first asked for.
//
// This module is imported first in main.js, so it sees every canvas the game paints.
// ?glreload=0 turns the reload off (the old black picture, for comparison).
import { lostAt } from './lighter.js';
import { loadAgain } from './iphone.js';

const RESUME = 'kvissuroam.resume';
const TRIES = 'kvissuroam.glReloads';
const GONE = 'kvissuroam.glGone', AGAIN = 'kvissuroam.glAgain';
const off = new URLSearchParams(location.search).get('glreload') === '0';

let lost = null;                 // what was lost first: 'webgl' | '2d'
let away = false;                // taken away while the game was in the background (or in the 3 s after it came back)
let onLost = () => {};
let getState = () => null, getClue = () => null;
let reloading = false;

// every 2D canvas: tell us when Chrome throws its picture away (Chrome 99 and later; others never do)
const seen = new WeakSet();
const getContext = HTMLCanvasElement.prototype.getContext;
const lost2d = () => note('2d');
HTMLCanvasElement.prototype.getContext = function (type, opts) {
  const ctx = getContext.call(this, type, opts);
  if (ctx && type === '2d' && !seen.has(this)) { seen.add(this); this.addEventListener('contextlost', lost2d); }
  return ctx;
};

let backAt = -1e9;
function note(kind) {
  if (lost) return;
  lost = kind;
  away = document.visibilityState !== 'visible' || performance.now() - backAt < 3000;
  try { onLost(kind); } catch {}
  if (kind === 'webgl' && !away) lostAt(performance.now() / 1000);
  later();
}
// once the page is on screen again (now, if it is): give the browser a moment to say all it lost
function later() {
  if (off || reloading) return;
  if (document.visibilityState !== 'visible') return;      // (visibilitychange calls again)
  setTimeout(reload, 400);
}
document.addEventListener('visibilitychange', () => { backAt = performance.now(); if (lost) later(); });

function reload() {
  if (reloading || document.visibilityState !== 'visible') return;
  // never round and round: at most three times in three minutes
  let tries = [];
  try { tries = JSON.parse(sessionStorage.getItem(TRIES) || '[]').filter((t) => Date.now() - t < 180e3); } catch {}
  if (tries.length >= 3) {
    console.warn('Graphics lost again: not reloading a fourth time');
    window.__loadFail?.('The phone\'s browser took the 3D graphics away again. Close the browser fully (swipe it away) and open LINNARING again: it starts lighter each time.');
    return;
  }
  reloading = true;
  try {
    tries.push(Date.now());
    sessionStorage.setItem(TRIES, JSON.stringify(tries));
    let clue = null;
    try { clue = getClue(); } catch { /* still starting */ }
    sessionStorage.setItem(GONE, JSON.stringify({ why: lost, away, s: Math.round(performance.now() / 1000), t: Date.now(), clue }));
    const st = getState();
    if (st) sessionStorage.setItem(RESUME, JSON.stringify({ ...st, t: Date.now(), why: lost }));
  } catch {}
  loadAgain();
}

export const gfxLoss = {
  // canvas: the game's WebGL canvas; state(): what to come back to ({ pose, drive }), or null
  // clue(): what was going on, for the statistics (src/main.js deathClue)
  watch(canvas, { lost: cb, state, clue } = {}) {
    if (cb) onLost = cb;
    if (state) getState = state;
    if (clue) getClue = clue;
    canvas.addEventListener('webglcontextlost', () => note('webgl'));
  },
  // where the last page left off when it was reloaded for lost graphics (read once; null if not)
  resume: (() => {
    try {
      const r = JSON.parse(sessionStorage.getItem(RESUME) || 'null');
      sessionStorage.removeItem(RESUME);
      return r && Date.now() - r.t < 10 * 60e3 ? r : null;
    } catch { return null; }
  })(),
  // the last page's graphics were taken away and it was loaded again for that: { why, away, s: seconds since it had opened, clue } (read once).
  // On an iPhone that is how a page that holds too much for the graphics card ends, with no mark of the crash guard's (src/early.js, src/stats.js)
  gone: (() => {
    try {
      const r = JSON.parse(sessionStorage.getItem(GONE) || 'null');
      sessionStorage.removeItem(GONE);
      return r && r.why === 'webgl' && Date.now() - r.t < 10 * 60e3 ? r : null;
    } catch { return null; }
  })(),
  get lost() { return lost; },
  // 3D graphics refused to this page (a phone's browser does that after it had to end its graphics process twice: 25 Dec 2026, Martin's Android phone
  // opening Riga). What the last page was at when it lost them, in small print for a player to send on: '' if it lost none
  lastStop() {
    const g = this.gone, c = g?.clue;
    if (!g) return '';
    try { sessionStorage.setItem(GONE, JSON.stringify(g)); } catch { /* (TRY AGAIN tells it once more) */ }
    return `The last page lost its graphics ${g.away ? 'in the background' : 'on screen'} ${g.s} s after it opened${c ? ` (${[c.at === 'load' || c.at === 'garage' ? `loading ${c.bar || '?'}` : c.at === 'bar' ? 'DRIVE pressed' : `${c.at} s into the drive`,
      c.city, c.p && `${c.p} programs`, c.making && `making ${c.making}`, c.drawing && `drawing ${c.drawing}`, c.warm && `first pictures ${c.warm}`, c.w && `building ${c.w}`, c.level != null && `level ${c.level + 1}`, c.e && `lighter start ${c.e}`, c.less && `less look ${c.less}`, c.slow && `longest ${c.slow}`, c.card].filter(Boolean).join(', ')})` : ''}.`;
  },
  // the page looks every 8 s whether it may have them again, and then opens by itself: five times in half an hour at most (each time a little lighter:
  // src/careful.js, src/early.js, src/lighter.js; Chrome gives them back after some two minutes). The screen stays on meanwhile, where the phone allows it
  whenBack(go = loadAgain, every = 8000) {
    let tries = [];
    try { tries = JSON.parse(sessionStorage.getItem(AGAIN) || '[]').filter((t) => Date.now() - t < 1800e3); } catch { /* none kept */ }
    if (tries.length >= 5) return;
    try { navigator.wakeLock?.request('screen').catch(() => {}); } catch { /* it may go dark */ }
    const id = setInterval(() => {
      if (document.visibilityState !== 'visible') return;
      let gl = null;
      try { gl = getContext.call(document.createElement('canvas'), 'webgl2'); } catch { /* still refused */ }
      if (!gl) return;
      clearInterval(id);
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      try { sessionStorage.setItem(AGAIN, JSON.stringify([...tries, Date.now()])); } catch { return; }
      go();
    }, every);
  },
};
