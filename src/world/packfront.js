// The painted house fronts packed for the graphics card on a computer (Martin, 15 Dec 2026: "more novel ways to make the
// picture less heavy with almost same look, better performance, less loading, make sure no hitches"). A page of fronts
// went to the card as a canvas, four bytes a pixel and a third more for the mipmaps the card made of it, and the page
// kept its own copy as well: a Tartu page at the start of a drive held about 330 MB of such pictures on the card and as
// much again in the browser. Packed as BC1 (src/world/bc1.js, in a worker) a page is an eighth of that on the card, is
// read by the card at an eighth of the cost for each pixel drawn, goes over in a fraction of the time, and the canvas
// is let go. A phone keeps its canvases (its shrinker rests and packs its own, src/world/phonetex.js), and so does a
// card without BC1 in sRGB (WEBGL_compressed_texture_s3tc_srgb: every computer's Chrome, Edge and Firefox has it, a
// phone's has not). `?packfront=0` the canvases.
import * as THREE from 'three';
import { jobs } from '../jobs.js';

let worker = null, nextId = 1;
const waiting = new Map();

export function setFrontPacking(renderer, want) {
  if (!want || worker) return;
  try {
    if (!renderer.extensions.has('WEBGL_compressed_texture_s3tc') || !renderer.extensions.has('WEBGL_compressed_texture_s3tc_srgb')) return;
    worker = new Worker(new URL('./packfront.worker.js', import.meta.url), { type: 'module' });
  } catch (err) { console.warn('house fronts: no packing', err); worker = null; return; }
  worker.onmessage = (e) => { const w = waiting.get(e.data.id); waiting.delete(e.data.id); w?.(e.data); };
  worker.onerror = (e) => {
    console.warn('house fronts: packing failed, canvases from now on', e.message);
    worker = null;
    for (const w of waiting.values()) w({ error: 'worker' });
    waiting.clear();
  };
}

export const frontPacking = () => !!worker;

// A page's height rounded so that its mipmaps can go down (each level a multiple of 4 in both sides; see bc1.js)
export const packHeight = (h, max) => Math.min(max, Math.ceil(h / 64) * 64);

// Reads the page's canvas a strip at a time (a step of the queue each) and sends it to be packed. Returns
// { tex } later: the packed picture, or null where it cannot be (then the canvas stays and is sent as it is).
export function* packPage(cv) {
  const w = cv.width, h = cv.height, got = {};
  if (!worker || w % 4 || h % 4) { got.tex = null; return got; }
  const c = cv.getContext('2d', { willReadFrequently: true }), data = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y += 128) {
    const n = Math.min(128, h - y);
    data.set(c.getImageData(0, y, w, n).data, y * w * 4);
    yield;
  }
  if (!worker) { got.tex = null; return got; }
  const id = nextId++;
  waiting.set(id, (r) => { got.tex = r.error ? null : packed(r.levels, w, h); });
  worker.postMessage({ id, w, h, data: data.buffer }, [data.buffer]);
  return got;
}

// The pages of a hand-built place's own atlas (cellKit in handbuilt.js, facadeKit in arhitekti.js, hariduse10.js, keskus.js, kaubamaja.js), once every
// wall of it is painted. Until 23 Dec 2026 they went over as whole canvases in the drawing's own time: 69 ms for the
// 2048 pixels square of Elva 35b, and 21 MB on the card.
// cutPage: a page { cv, w, h, y, row } cut down to the rows that were painted (every device: a page is rarely full)
export function cutPage(pg) {
  let used = Math.min(pg.h, pg.y + pg.row + 2);
  if (worker) used = packHeight(used, pg.h);
  if (used > pg.h * 0.85) return;
  const cv = document.createElement('canvas');
  cv.width = pg.w; cv.height = used;
  cv.getContext('2d', { willReadFrequently: true }).drawImage(pg.cv, 0, 0);
  pg.cv.width = pg.cv.height = 0;
  pg.cv = cv; pg.c = null; pg.h = used;
}
// canvasPage: a canvas's texture for a queued build (`const tex = yield* canvasPage(cv)`), packed on a computer and its
// canvas let go, and on its way to the card in a frame of its own
export function* canvasPage(cv) {
  let tex = null;
  if (worker) {
    const got = yield* packPage(cv);
    while (got.tex === undefined) yield 'wait';
    if ((tex = got.tex)) cv.width = cv.height = 0;
  }
  if (!tex) { tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; }
  yield 'frame';
  jobs.upload(tex);
  return tex;
}

function packed(levels, w, h) {
  const tex = new THREE.CompressedTexture(levels.map((l) => ({ data: l.data, width: l.width, height: l.height })), w, h, THREE.RGB_S3TC_DXT1_Format);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = levels.length > 1 ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;
  tex.anisotropy = 8;
  tex.needsUpdate = true;
  // (the packed levels are let go once on the card, as the ground's packed photos are)
  tex.onUpdate = () => { tex.onUpdate = null; for (const m of tex.mipmaps) m.data = null; };
  return tex;
}
