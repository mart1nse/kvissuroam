// The painted house fronts packed for the graphics card on a computer (Martin, 15 Dec 2026: "more novel ways to make the
// picture less heavy with almost same look, better performance, less loading, make sure no hitches"). A page of fronts
// went to the card as a canvas, four bytes a pixel and a third more for the mipmaps the card made of it, and the page
// kept its own copy as well: a Tartu page at the start of a drive held about 330 MB of such pictures on the card and as
// much again in the browser. Packed as BC1 (src/world/bc1.js, in a worker) a page is an eighth of that on the card, is
// read by the card at an eighth of the cost for each pixel drawn, goes over in a fraction of the time, and the canvas
// is let go. A phone's card reads no BC1 (WEBGL_compressed_texture_s3tc_srgb: every computer's Chrome, Edge and Firefox
// has it), so its pages are packed as ETC2 (src/world/etc2.js) since 23 Dec 2026: the same eighth. Until then they stood
// on its card as canvases, 58 of the 135 MB of pictures in Pärnu's old town, and a place left behind had to rest (its
// pages freed and unpacked again on the way back, src/world/phonetex.js); a packed page just stays. A card with neither
// keeps the canvases, as does `?packfront=0`.
//
// Since 23 Dec 2026 the worker paints the pages too: a page is a `Paper` (src/world/paper.js), which only notes down what the
// painters ask of it. `?paper=0` the page paints.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { Paper, tileData } from './paper.js';

let worker = null, pack = false, paint = false, nextId = 1, kind = 'bc1';       // (the kind of blocks this card reads: 'bc1' a computer's, 'etc2' a phone's)
const waiting = new Map();
let given = 0;                                     // how many of the patterns' tiles the worker has
export const papers = { done: 0, real: 0, failed: 0 };          // (for the tools)

// want: { pack, paint, kind }: pages packed for the card, pages painted by the worker; the blocks asked for by name, 'bc1' or
// 'etc2' (`?packkind=`, for a test on a machine that reads both)
export function setFrontPacking(renderer, want) {
  if (worker) return;
  const has = (name) => renderer.extensions.has('WEBGL_compressed_texture_' + name);
  if (want.kind !== 'etc2' && has('s3tc') && has('s3tc_srgb')) kind = 'bc1'; else if (want.kind !== 'bc1' && has('etc')) kind = 'etc2'; else kind = '';
  pack = want.pack && kind !== '';
  paint = want.paint && typeof OffscreenCanvas !== 'undefined' && typeof DOMMatrix !== 'undefined';
  if (pack) start();                               // (else when a page is first painted there)
}
function start() {
  try { worker = new Worker(new URL('./packfront.worker.js', import.meta.url), { type: 'module' }); } catch (err) { console.warn('house fronts: no worker', err); worker = null; pack = paint = false; return; }
  worker.onmessage = (e) => { const w = waiting.get(e.data.id); waiting.delete(e.data.id); w?.(e.data); };
  worker.onerror = (e) => {
    console.warn('house fronts: packing failed, canvases from now on', e.message);
    worker = null; pack = paint = false;
    for (const w of waiting.values()) w({ error: 'worker' });
    waiting.clear();
  };
}

export const frontPacking = () => pack;

// A page to be painted: a Paper where the worker paints it, else a canvas. `queued`: the page is given to packPage or canvasPage
// in the end, from a job of the queue. (a page that is not packed is painted here behind a loading screen: a wait there costs more than it saves)
export function paperPage(w, h, queued = true) {
  if (paint && queued && (pack || jobs.live)) {
    if (!worker) start();
    if (paint) return new Paper(w, h);
  }
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  return cv;
}

// A page's height rounded so that its mipmaps can go down (each level a multiple of 4 in both sides; see bc1.js)
export const packHeight = (h, max) => Math.min(max, Math.ceil(h / 64) * 64);

// Reads the page's canvas a strip at a time (a step of the queue each) and sends it to be packed. Returns { cv, tex } with
// tex undefined until it is known: the packed picture, or null where it cannot be (then `cv` is the canvas to be sent as it is).
// A Paper goes to the worker as it was noted, and comes back packed or painted.
export function* packPage(cv) {
  const w = cv.width, h = cv.height, got = { cv, tex: undefined }, packed4 = pack && w % 4 === 0 && h % 4 === 0;
  if (cv instanceof Paper) {
    if (cv.live) { papers.real++; cv = got.cv = cut(cv.cv, h); } else if (!worker) { got.cv = cv.real(); got.tex = null; return got; } else {
      const id = nextId++, sheet = cv, list = cv.list(), tiles = [], most = Math.max(-1, ...list.patterns.map((p) => p.tile));
      for (; given <= most; given++) tiles.push({ k: given, ...tileData(given) });
      waiting.set(id, (r) => {
        if (r.error) { papers.failed++; console.warn('house fronts: a page painted here instead', r.error); got.cv = sheet.real(); got.tex = null; return; }
        papers.done++;
        if (r.picture) { got.cv = canvasOf(r.picture, w, h); got.tex = null; } else got.tex = packed(r.levels, w, h);
      });
      worker.postMessage({ id, w, h, kind, list, tiles, pack: packed4 }, [list.ops.buffer]);
      return got;
    }
  }
  if (!worker || !packed4) { got.tex = null; return got; }
  const c = cv.getContext('2d', { willReadFrequently: true }), data = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y += 128) {
    const n = Math.min(128, h - y);
    data.set(c.getImageData(0, y, w, n).data, y * w * 4);
    yield;
  }
  if (!worker) { got.tex = null; return got; }
  const id = nextId++;
  waiting.set(id, (r) => { got.tex = r.error ? null : packed(r.levels, w, h); });
  worker.postMessage({ id, w, h, kind, pack: true, data: data.buffer }, [data.buffer]);
  return got;
}

// The pages of a hand-built place's own atlas (cellKit in handbuilt.js, facadeKit in arhitekti.js, hariduse10.js, keskus.js, kaubamaja.js), once every
// wall of it is painted. Until 23 Dec 2026 they went over as whole canvases in the drawing's own time: 69 ms for the
// 2048 pixels square of Elva 35b, and 21 MB on the card.
// cutPage: a page { cv, w, h, y, row } cut down to the rows that were painted (every device: a page is rarely full)
export function cutPage(pg) {
  let used = Math.min(pg.h, pg.y + pg.row + 2);
  if (pack) used = packHeight(used, pg.h);
  if (used > pg.h * 0.85) return;
  if (pg.cv instanceof Paper) pg.cv.height = used; else pg.cv = cut(pg.cv, used);
  pg.c = null; pg.h = used;
}
function cut(of, h) {
  if (of.height === h) return of;
  const cv = canvasOf(of, of.width, h);
  of.width = of.height = 0;
  return cv;
}
function canvasOf(picture, w, h) {
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  cv.getContext('2d', { willReadFrequently: true }).drawImage(picture, 0, 0);
  picture.close?.();
  return cv;
}
// A page's own canvas at once, for a build that is not queued
export const realCanvas = (cv) => (cv instanceof Paper ? cut(cv.real(), cv.height) : cv);
// canvasPage: a canvas's texture for a queued build (`const tex = yield* canvasPage(cv)`), packed on a computer and its
// canvas let go, and on its way to the card in a frame of its own
export function* canvasPage(cv) {
  let tex = null;
  if (pack || cv instanceof Paper) {
    const got = yield* packPage(cv);
    while (got.tex === undefined) yield 'wait';
    if ((tex = got.tex)) got.cv.width = got.cv.height = 0; else cv = got.cv;
  }
  if (!tex) { tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; }
  yield 'frame';
  jobs.upload(tex);
  return tex;
}

// packedPhoto: an opaque picture file's texture packed the same way for a phone's card (`map = yield* packedPhoto(map)`; its unpacked one goes), on its way there in a
// frame of its own. As it was where nothing is packed, on a computer, or where the picture has a side that is no multiple of 4 (Martin, 30 Dec 2026: "iphone 13 restarts in riga")
export function* packedPhoto(map) {
  const im = map?.image, w = im?.width, h = im?.height;
  if (!pack || kind !== 'etc2' || !(w > 0) || w % 4 || h % 4) return map;
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const c = cv.getContext('2d', { willReadFrequently: true });
  if (!map.flipY) { c.translate(0, h); c.scale(1, -1); }           // (the worker stores the rows bottom first)
  c.drawImage(im, 0, 0);
  yield;
  const got = yield* packPage(cv);
  while (got.tex === undefined) yield 'wait';
  cv.width = cv.height = 0;
  const tex = got.tex;
  if (!tex) return map;
  tex.name = map.name; tex.wrapS = map.wrapS; tex.wrapT = map.wrapT; tex.anisotropy = map.anisotropy; tex.colorSpace = map.colorSpace;
  map.dispose(); map.image = null;
  return tex;
}

function packed(levels, w, h) {
  const tex = new THREE.CompressedTexture(levels.map((l) => ({ data: l.data, width: l.width, height: l.height })), w, h, kind === 'etc2' ? THREE.RGB_ETC2_Format : THREE.RGB_S3TC_DXT1_Format);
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
