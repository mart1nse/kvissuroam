// Map squares painted in a background worker (Martin, 22 Dec 2026, of the ideas from Strada Passo Sera: "Do 1 2 5 6 7 8"; behind
// ?fin=1 in every city, `?bgsquares=0` without). As a square of the map comes near, its roads are painted into a picture and
// its 1 m grid is gone over a dozen times for the ground's mask: the heaviest thing the page did for a square, in steps
// between the frames. Now the page only notes down what is to be painted and hands it over; the browser's other core paints
// it, and the pictures come back whole (groundworker.js). The very same code and the same picture either way.
//  - While somebody drives; behind a loading bar the page does it itself, at once, as before.
//  - Its pictures are let go by the page once the card has them (a computer kept 5 MB of canvases a square near the car).
//  - A browser whose workers cannot paint, or a worker that fails or is silent for 20 s: the page's own way from then on.
import * as THREE from 'three';
import { SQUARE_WORKER } from '../city.js';

const SILENT = 20000, IDLE = 30000;             // (ms)
const asked = new Map();
let worker = null, rest = 0, id = 0, off = !SQUARE_WORKER || typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined';
export const farSquares = { get on() { return !off; }, done: 0, ms: 0, waited: 0, dropped: 0, get waiting() { return asked.size; } };

function giveUp(why) {
  if (!off) console.warn('ground worker: the page paints its squares itself from now on:', why);
  off = true;
  for (const a of asked.values()) a.got = null;
  asked.clear();
  worker?.terminate(); worker = null;
}
function start() {
  worker = new Worker(new URL('./groundworker.js', import.meta.url), { type: 'module' });
  worker.onerror = (e) => { e.preventDefault?.(); giveUp(e.message || 'error'); };
  worker.onmessage = ({ data }) => {
    const a = asked.get(data.id);
    asked.delete(data.id);
    if (data.err) { giveUp(data.err); if (a) a.got = null; return; }
    farSquares.done++; farSquares.ms += data.ms; if (a) farSquares.waited += performance.now() - a.t; if (a?.dropped) farSquares.dropped++;
    if (a && !a.dropped) a.got = data; else { data.cover.close(); data.tone.close(); }
    // (nothing asked for a while: the worker goes, its canvases and its page's memory with it, and is started again when wanted)
    clearTimeout(rest);
    rest = setTimeout(() => { if (!asked.size) { worker?.terminate(); worker = null; } }, IDLE);
  };
}
// Hands a square over; the answer's `got` is undefined until it comes, then { px, cover, tone } or null (paint it yourself).
export function askSquare(q, transfer) {
  const a = { got: undefined, dropped: false, t: performance.now() };
  if (off) { a.got = null; return a; }
  try {
    if (!worker) start();
    q.id = ++id;
    asked.set(q.id, a);
    worker.postMessage(q, transfer);
  } catch (err) { giveUp(err); a.got = null; }
  return a;
}
// (asked every frame while waiting: only time in which frames ran counts, not a tab in the background or a phone asleep)
export function waitedOut(a) {
  if (a.got !== undefined) return;
  const t = performance.now();
  a.quiet = (a.quiet || 0) + Math.min(200, t - (a.last ?? t)); a.last = t;
  if (a.quiet > SILENT) { giveUp('no answer'); a.got = null; }
}

// a picture from the worker as the ground's program reads it (roadtex.js `texture`); its page copy goes once it is on the card
export function squareTexture(bitmap, mips) {
  const t = new THREE.Texture(bitmap);
  t.flipY = false;
  t.generateMipmaps = mips;
  t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  t.onUpdate = () => { t.onUpdate = null; bitmap.close(); };
  t.addEventListener('dispose', () => bitmap.close());
  return t;
}
