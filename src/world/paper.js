// A painted page that is painted somewhere else (23 Dec 2026, Martin: "a thorough performance, hitch, smoothness, memory etc
// optimization in each city"). The house fronts, a hand-built place's walls and the shop signs paint on canvases, and on the
// drive through Tallinn's Old Town that was the longest work the page did between frames: 1.6 s of steps over 12 ms, 28 to
// 47 ms the longest. The painters only say what is to be painted; the browser does the painting in the same step, and reading
// it back for the card's packing takes as long again. So a `Paper` stands in for the canvas: its context notes every call down
// as numbers, and the worker that packs the page for the card (packfront.worker.js) paints it first, by the same calls in the
// same order: the same picture. The painters know nothing of it, and need no canvas of their own on the page at all.
//  - What it cannot note (a picture drawn in, pixels read back, a Path2D) makes it a real canvas there and then, with all
//    that was noted painted on it, and it is one from then on (`live`): slower, never wrong.
//  - The worker has the computer's own fonts, not the page's web fonts: a text in one of those makes it real too.
//  - Tallinn's pastel (pastel.js softens a colour as it is given to a canvas) is taken here, as the colour is noted.
import { pastel, softStyle } from './pastel.js';

// The calls with numbers alone: name, how many
const CALLS = [['beginPath', 0], ['closePath', 0], ['save', 0], ['restore', 0], ['resetTransform', 0], ['moveTo', 2], ['lineTo', 2], ['translate', 2],
  ['scale', 2], ['rotate', 1], ['rect', 4], ['fillRect', 4], ['strokeRect', 4], ['clearRect', 4], ['quadraticCurveTo', 4], ['arcTo', 5], ['roundRect', 5],
  ['bezierCurveTo', 6], ['transform', 6], ['setTransform', 6], ['arc', 6], ['ellipse', 8]];
const NUMS = ['lineWidth', 'miterLimit', 'lineDashOffset', 'globalAlpha', 'shadowBlur', 'shadowOffsetX', 'shadowOffsetY'];
const WORDS = ['lineCap', 'lineJoin', 'font', 'textAlign', 'textBaseline', 'globalCompositeOperation', 'letterSpacing'];
const PAINTS = ['fillStyle', 'strokeStyle', 'shadowColor'];
const FIRST = { lineWidth: 1, miterLimit: 10, lineDashOffset: 0, globalAlpha: 1, shadowBlur: 0, shadowOffsetX: 0, shadowOffsetY: 0, lineCap: 'butt', lineJoin: 'miter', font: '10px sans-serif',
  textAlign: 'start', textBaseline: 'alphabetic', globalCompositeOperation: 'source-over', letterSpacing: '0px', fillStyle: '#000000', strokeStyle: '#000000', shadowColor: 'rgba(0, 0, 0, 0)' };
let op = CALLS.length;
const NUM = op++, WORD = op++, PAINT = op++, GRAD = op++, LINEAR = op++, RADIAL = op++, STOP = op++, PATTERN = op++, FILL = op++, CLIP = op++, STROKE = op++, FILLTEXT = op++, STROKETEXT = op++, DASH = op++;

// The tiles a pattern is laid from (a brick wall's: houseskin.js): kept by both sides, sent once
const tiles = [];                                  // number -> { w, h, data }
const tileOf = new WeakMap();                      // canvas -> number
class PaperPattern {
  constructor(tile, rep) { this.tile = tile; this.rep = rep; this.m = null; }
  setTransform(m) { this.m = m ? [m.a, m.b, m.c, m.d, m.e, m.f] : null; }
  on(ctx, canvasOf) {
    const p = ctx.createPattern(canvasOf(this.tile), this.rep);
    if (this.m) p.setTransform(new DOMMatrix(this.m));
    return p;
  }
}
class PaperGradient {
  constructor(ink) { this.ink = ink; this.k = ink.grads.push(this) - 1; this.real = null; }
  addColorStop(t, c) {
    const s = pastel.on ? softStyle(c) : c;
    if (this.ink.live) this.real.addColorStop(t, c); else this.ink.put(STOP, 3, this.k, t, this.ink.word(s));
  }
}
// (a canvas of one of the tiles, for whoever paints: the page here, the worker its own)
const pageTiles = [];
const pageTile = (k) => pageTiles[k];

let ruler = null;                                  // one small real context, for the widths of texts
const ownFont = new Map();                         // a font's name -> is it one of the page's web fonts?
function webFont(font) {
  let v = ownFont.get(font);
  if (v === undefined) {
    v = false;
    try { for (const f of document.fonts) if (font.includes(f.family.replace(/["']/g, ''))) { v = true; break; } } catch { /* (no list: the computer's own) */ }
    if (ownFont.size > 500) ownFont.clear();
    ownFont.set(font, v);
  }
  return v;
}

class Ink {
  constructor(paper) {
    this.canvas = paper; this.live = null;
    this.a = new Float32Array(8192); this.n = 0; this.words = []; this.at = new Map(); this.grads = []; this.patterns = [];
    this.s = { ...FIRST }; this.kept = [];
  }
  put(op, n, a, b, c, d, e, f, g, h) {
    if (this.n + n + 1 > this.a.length) { const l = new Float32Array(this.a.length * 2); l.set(this.a); this.a = l; }
    const l = this.a; let k = this.n;
    l[k++] = op;
    if (n > 0) l[k++] = a;
    if (n > 1) l[k++] = b;
    if (n > 2) l[k++] = c;
    if (n > 3) l[k++] = d;
    if (n > 4) { l[k++] = e; if (n > 5) l[k++] = f; if (n > 6) l[k++] = g; if (n > 7) l[k++] = h; }
    this.n = k;
  }
  word(s) { let k = this.at.get(s); if (k === undefined) { this.at.set(s, (k = this.words.length)); this.words.push(String(s)); } return k; }
  // a real canvas from here on, with all that was noted on it
  real() {
    if (this.live) return this.live;
    const cv = document.createElement('canvas');
    cv.width = this.canvas.width; cv.height = this.canvas.height;
    const ctx = cv.getContext('2d', { willReadFrequently: true }), was = pastel.on;
    pastel.on = false;                             // (the colours were softened as they were noted)
    try { const made = replay(ctx, this.list(), pageTile); this.grads.forEach((g, k) => { g.real = made[k]; }); } finally { pastel.on = was; }
    this.canvas.cv = cv; this.live = ctx; this.a = this.words = this.at = null;
    return ctx;
  }
  list() { return { ops: this.a.slice(0, this.n), words: this.words, patterns: this.patterns.map((p) => ({ tile: p.tile, rep: p.rep, m: p.m })) }; }

  save() { if (this.live) return this.live.save(); this.kept.push({ ...this.s }); this.put(2, 0); }
  restore() { if (this.live) return this.live.restore(); if (this.kept.length) this.s = this.kept.pop(); this.put(3, 0); }
  setTransform(a, b, c, d, e, f) {
    if (this.live) return this.live.setTransform(a, b, c, d, e, f);
    if (typeof a === 'object') this.put(SET_TRANSFORM, 6, a.a, a.b, a.c, a.d, a.e, a.f); else this.put(SET_TRANSFORM, 6, a, b, c, d, e, f);
  }
  arc(x, y, r, a0, a1, back) { if (this.live) return this.live.arc(x, y, r, a0, a1, !!back); this.put(ARC, 6, x, y, r, a0, a1, back ? 1 : 0); }
  ellipse(x, y, rx, ry, t, a0, a1, back) { if (this.live) return this.live.ellipse(x, y, rx, ry, t, a0, a1, !!back); this.put(ELLIPSE, 8, x, y, rx, ry, t, a0, a1, back ? 1 : 0); }
  roundRect(x, y, w, h, r = 0) { if (this.live || typeof r !== 'number') return this.real().roundRect(x, y, w, h, r); this.put(ROUND, 5, x, y, w, h, r); }
  fill(rule) { if (this.live || (rule && typeof rule !== 'string')) return this.real().fill(rule || 'nonzero'); this.put(FILL, 1, rule === 'evenodd' ? 1 : 0); }
  clip(rule) { if (this.live || (rule && typeof rule !== 'string')) return this.real().clip(rule || 'nonzero'); this.put(CLIP, 1, rule === 'evenodd' ? 1 : 0); }
  stroke(path) { if (this.live || path) return path ? this.real().stroke(path) : this.live.stroke(); this.put(STROKE, 0); }
  setLineDash(l) { if (this.live) return this.live.setLineDash(l); this.put(DASH, 1, l.length); for (const v of l) this.put(v, 0); }
  fillText(str, x, y, w) { if (this.live || webFont(this.s.font)) return w === undefined ? this.real().fillText(str, x, y) : this.real().fillText(str, x, y, w); this.put(FILLTEXT, 4, this.word(str), x, y, w === undefined ? -1 : w); }
  strokeText(str, x, y, w) { if (this.live || webFont(this.s.font)) return w === undefined ? this.real().strokeText(str, x, y) : this.real().strokeText(str, x, y, w); this.put(STROKETEXT, 4, this.word(str), x, y, w === undefined ? -1 : w); }
  measureText(str) {
    if (this.live) return this.live.measureText(str);
    ruler ??= document.createElement('canvas').getContext('2d');
    if (ruler.font !== this.s.font) ruler.font = this.s.font;
    ruler.textAlign = this.s.textAlign; ruler.textBaseline = this.s.textBaseline;
    if ('letterSpacing' in ruler) ruler.letterSpacing = this.s.letterSpacing;
    return ruler.measureText(str);
  }
  createLinearGradient(a, b, c, d) { if (this.live) return this.live.createLinearGradient(a, b, c, d); this.put(LINEAR, 4, a, b, c, d); return new PaperGradient(this); }
  createRadialGradient(a, b, c, d, e, f) { if (this.live) return this.live.createRadialGradient(a, b, c, d, e, f); this.put(RADIAL, 6, a, b, c, d, e, f); return new PaperGradient(this); }
  // (a canvas that is not to change again says so, `keptTile`: its pixels are read once and go to the worker once)
  createPattern(cv, rep) {
    if (this.live || !cv.keptTile) return this.real().createPattern(cv, rep);
    let k = tileOf.get(cv);
    if (k === undefined) {
      tileOf.set(cv, (k = tiles.length));
      tiles.push({ w: cv.width, h: cv.height, data: cv.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, cv.width, cv.height).data.buffer });
      pageTiles.push(cv);
    }
    return new PaperPattern(k, rep || 'repeat');
  }
  // (reading one pixel is the painters' way of making the browser paint what it has: nothing to do. Any other read is real)
  getImageData(x, y, w, h) { return !this.live && w === 1 && h === 1 ? null : this.real().getImageData(x, y, w, h); }
  putImageData(...a) { this.real().putImageData(...a); }
  createImageData(...a) { return this.real().createImageData(...a); }
  drawImage(...a) { this.real().drawImage(...a); }
  getTransform() { return this.real().getTransform(); }
  getLineDash() { return this.real().getLineDash(); }
  isPointInPath(...a) { return this.real().isPointInPath(...a); }
  get filter() { return this.live ? this.live.filter : 'none'; }
  set filter(v) { if (v !== 'none') this.real().filter = v; }
  get imageSmoothingEnabled() { return this.live ? this.live.imageSmoothingEnabled : true; }
  set imageSmoothingEnabled(v) { this.real().imageSmoothingEnabled = v; }
}
const at = (name) => CALLS.findIndex((c) => c[0] === name), SET_TRANSFORM = at('setTransform'), ARC = at('arc'), ELLIPSE = at('ellipse'), ROUND = at('roundRect');
CALLS.forEach(([name, n], k) => {
  if (Object.hasOwn(Ink.prototype, name)) return;
  Ink.prototype[name] = function (a, b, c, d, e, f) { if (this.live) return n === 0 ? this.live[name]() : n === 1 ? this.live[name](a) : n === 2 ? this.live[name](a, b) : n === 4 ? this.live[name](a, b, c, d) : n === 5 ? this.live[name](a, b, c, d, e) : this.live[name](a, b, c, d, e, f); this.put(k, n, a, b, c, d, e, f); };
});
const prop = (key, set) => Object.defineProperty(Ink.prototype, key, { get() { return this.live ? this.live[key] : this.s[key]; }, set });
NUMS.forEach((key, k) => prop(key, function (v) { if (this.live) { this.live[key] = v; return; } if (this.s[key] === v) return; this.s[key] = v; this.put(NUM, 2, k, v); }));
WORDS.forEach((key, k) => prop(key, function (v) { if (this.live) { this.live[key] = v; return; } if (this.s[key] === v) return; this.s[key] = v; this.put(WORD, 2, k, this.word(v)); }));
PAINTS.forEach((key, k) => prop(key, function (v) {
  if (this.live) { this.live[key] = v instanceof PaperPattern ? v.on(this.live, pageTile) : v instanceof PaperGradient ? v.real : v; return; }
  if (typeof v !== 'string') {
    if (v instanceof PaperGradient && v.ink === this) { this.s[key] = v; this.put(GRAD, 2, k, v.k); return; }
    if (v instanceof PaperPattern) { this.s[key] = v; this.put(PATTERN, 2, k, this.patterns.length); this.patterns.push({ tile: v.tile, rep: v.rep, m: v.m }); return; }
    this.real()[key] = v;
    return;
  }
  if (pastel.on) v = softStyle(v);
  if (this.s[key] === v) return;
  this.s[key] = v; this.put(PAINT, 2, k, this.word(v));
}));

export class Paper {
  constructor(w, h) { this.width = w; this.height = h; this.cv = null; this.ink = null; }
  getContext() { return (this.ink ??= new Ink(this)); }
  get live() { return !!this.cv; }
  real() { this.getContext().real(); return this.cv; }
  list() { return this.getContext().list(); }
}
export const tileData = (k) => tiles[k];

// Paints what was noted. canvasOf(number): the canvas of a pattern's tile
export function replay(ctx, { ops: a, words, patterns }, canvasOf) {
  const grads = [], n = a.length;
  for (let i = 0; i < n;) {
    const op = a[i++];
    if (op < CALLS.length) {
      const [name, k] = CALLS[op];
      if (op === ARC) ctx.arc(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5] === 1);
      else if (op === ELLIPSE) ctx.ellipse(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5], a[i + 6], a[i + 7] === 1);
      else if (k === 0) ctx[name]();
      else if (k === 1) ctx[name](a[i]);
      else if (k === 2) ctx[name](a[i], a[i + 1]);
      else if (k === 4) ctx[name](a[i], a[i + 1], a[i + 2], a[i + 3]);
      else if (k === 5) ctx[name](a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4]);
      else ctx[name](a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5]);
      i += k;
      continue;
    }
    switch (op) {
      case NUM: ctx[NUMS[a[i]]] = a[i + 1]; i += 2; break;
      case WORD: ctx[WORDS[a[i]]] = words[a[i + 1]]; i += 2; break;
      case PAINT: ctx[PAINTS[a[i]]] = words[a[i + 1]]; i += 2; break;
      case GRAD: ctx[PAINTS[a[i]]] = grads[a[i + 1]]; i += 2; break;
      case PATTERN: { const p = patterns[a[i + 1]], q = new PaperPattern(p.tile, p.rep); q.m = p.m; ctx[PAINTS[a[i]]] = q.on(ctx, canvasOf); i += 2; break; }
      case LINEAR: grads.push(ctx.createLinearGradient(a[i], a[i + 1], a[i + 2], a[i + 3])); i += 4; break;
      case RADIAL: grads.push(ctx.createRadialGradient(a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5])); i += 6; break;
      case STOP: grads[a[i]].addColorStop(Math.min(1, Math.max(0, a[i + 1])), words[a[i + 2]]); i += 3; break;
      case FILL: ctx.fill(a[i++] ? 'evenodd' : 'nonzero'); break;
      case CLIP: ctx.clip(a[i++] ? 'evenodd' : 'nonzero'); break;
      case STROKE: ctx.stroke(); break;
      case FILLTEXT: if (a[i + 3] < 0) ctx.fillText(words[a[i]], a[i + 1], a[i + 2]); else ctx.fillText(words[a[i]], a[i + 1], a[i + 2], a[i + 3]); i += 4; break;
      case STROKETEXT: if (a[i + 3] < 0) ctx.strokeText(words[a[i]], a[i + 1], a[i + 2]); else ctx.strokeText(words[a[i]], a[i + 1], a[i + 2], a[i + 3]); i += 4; break;
      case DASH: { const k = a[i]; ctx.setLineDash(Array.from(a.subarray(i + 1, i + 1 + k))); i += 1 + k; break; }
      default: throw new Error(`paper: ${op} at ${i - 1}`);
    }
  }
  return grads;
}
