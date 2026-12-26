// What is painted on a canvas, noted down as numbers and painted by somebody else (the ground's worker: groundworker.js).
// A `Strokes` stands in for a canvas' 2D context in the code that paints a map square's roads (roadtex.js): the same calls in the
// same order, so the picture is the page's own whatever a city's roads need, and the code is there once. `replay(ctx, list)`
// paints it. Only what roadtex.js uses; anything else throws there and then (light, and nothing is left out in silence).
const [BEGIN, MOVE, LINE, QUAD, CLOSE, RECT, STROKE, FILL, FILL_EO, CLIP, CLIP_EO, SAVE, RESTORE, FILLRECT, FSTYLE, SSTYLE, WIDTH, COMP, CAP, ROAD, RING, GRADE] = Array(22).keys();

// A road's line on a canvas, `P` its points as x, z, x, z ... from `o` on, `n` of them: the kinks of the digitised centre line are
// rounded off, up to 6 m either side of a vertex.
export function roadLine(ctx, P, o, n) {
  ctx.beginPath();
  ctx.moveTo(P[o], P[o + 1]);
  const last = o + (n - 1) * 2;
  for (let i = o + 2; i < last; i += 2) {
    const bx = P[i], bz = P[i + 1], ax = P[i - 2] - bx, az = P[i - 1] - bz, cx = P[i + 2] - bx, cz = P[i + 3] - bz;
    const la = Math.sqrt(ax * ax + az * az), lc = Math.sqrt(cx * cx + cz * cz), d = Math.min(la, lc, 12) / 2;
    if (d < 0.2) { ctx.lineTo(bx, bz); continue; }
    ctx.lineTo(bx + (ax / la) * d, bz + (az / la) * d);
    ctx.quadraticCurveTo(bx, bz, bx + (cx / lc) * d, bz + (cz / lc) * d);
  }
  ctx.lineTo(P[last], P[last + 1]);
}
// A closed outline, `P` its points as above, each times `k` and off by (x0, z0).
export function outline(ctx, P, o, n, k, x0, z0) {
  ctx.moveTo(x0 + P[o] * k, z0 + P[o + 1] * k);
  for (let i = o + 2; i < o + n * 2; i += 2) ctx.lineTo(x0 + P[i] * k, z0 + P[i + 1] * k);
  ctx.closePath();
}

export class Strokes {
  constructor() { this.a = new Float32Array(16384); this.n = 0; this.words = []; this.at = new Map(); }
  room(k) { if (this.n + k > this.a.length) { const b = new Float32Array(Math.max(this.a.length * 2, this.n + k)); b.set(this.a); this.a = b; } }
  // (whole lines and outlines go over as they are: their curves are worked out by who paints them)
  road(pts) {
    const n = pts.length; this.room(n * 2 + 2);
    const a = this.a; let k = this.n;
    a[k++] = ROAD; a[k++] = n;
    for (let i = 0; i < n; i++) { const p = pts[i]; a[k++] = p[0]; a[k++] = p[1]; }
    this.n = k;
  }
  outline(P, s, x0, z0) {
    const n = P.length; this.room(n + 5);
    const a = this.a, k = this.n;
    a[k] = RING; a[k + 1] = n / 2; a[k + 2] = s; a[k + 3] = x0; a[k + 4] = z0; a.set(P, k + 5);
    this.n = k + 5 + n;
  }
  put(op, w, x, y, u, v) {
    this.room(5);
    const a = this.a; let n = this.n;
    a[n++] = op;
    if (w > 0) a[n++] = x;
    if (w > 1) a[n++] = y;
    if (w > 2) { a[n++] = u; a[n++] = v; }
    this.n = n;
  }
  index(s) { let k = this.at.get(s); if (k === undefined) { this.at.set(s, (k = this.words.length)); this.words.push(s); } return k; }
  word(op, s) { this.put(op, 1, this.index(s), 0, 0, 0); }
  // (from one colour to another, for a stroke's: its two ends and nothing between)
  createLinearGradient(x0, y0, x1, y1) { const c = []; return { p: [x0, y0, x1, y1], c, addColorStop(at, s) { if (at !== c.length || c.length > 1) throw new Error('strokes: a gradient of two ends'); c.push(s); } }; }
  grade({ p, c }) {
    this.room(7);
    const a = this.a, k = this.n;
    a[k] = GRADE; a.set(p, k + 1); a[k + 5] = this.index(c[0]); a[k + 6] = this.index(c[1]);
    this.n = k + 7;
  }
  beginPath() { this.put(BEGIN, 0, 0, 0, 0, 0); }
  moveTo(x, y) { this.put(MOVE, 2, x, y, 0, 0); }
  lineTo(x, y) { this.put(LINE, 2, x, y, 0, 0); }
  quadraticCurveTo(u, v, x, y) { this.put(QUAD, 4, u, v, x, y); }
  closePath() { this.put(CLOSE, 0, 0, 0, 0, 0); }
  rect(x, y, w, h) { this.put(RECT, 4, x, y, w, h); }
  stroke() { this.put(STROKE, 0, 0, 0, 0, 0); }
  fill(rule) { this.put(rule === 'evenodd' ? FILL_EO : FILL, 0, 0, 0, 0, 0); }
  clip(rule) { this.put(rule === 'evenodd' ? CLIP_EO : CLIP, 0, 0, 0, 0, 0); }
  save() { this.put(SAVE, 0, 0, 0, 0, 0); }
  restore() { this.put(RESTORE, 0, 0, 0, 0, 0); }
  fillRect(x, y, w, h) { this.put(FILLRECT, 4, x, y, w, h); }
  set fillStyle(s) { this.word(FSTYLE, s); }
  set strokeStyle(s) { if (s.p) this.grade(s); else this.word(SSTYLE, s); }
  set lineWidth(w) { this.put(WIDTH, 1, w, 0, 0, 0); }
  set globalCompositeOperation(s) { this.word(COMP, s); }
  set lineCap(s) { this.word(CAP, s); }
  getImageData() { return null; }                      // (the page's way of making the browser paint what it has: nothing to do)
  // { ops: Float32Array (its own, to be handed over), words: [string] }
  list() { return { ops: this.a.slice(0, this.n), words: this.words }; }
}

export function replay(ctx, { ops: a, words }) {
  for (let i = 0; i < a.length;) {
    switch (a[i++]) {
      case BEGIN: ctx.beginPath(); break;
      case MOVE: ctx.moveTo(a[i], a[i + 1]); i += 2; break;
      case LINE: ctx.lineTo(a[i], a[i + 1]); i += 2; break;
      case QUAD: ctx.quadraticCurveTo(a[i], a[i + 1], a[i + 2], a[i + 3]); i += 4; break;
      case CLOSE: ctx.closePath(); break;
      case RECT: ctx.rect(a[i], a[i + 1], a[i + 2], a[i + 3]); i += 4; break;
      case STROKE: ctx.stroke(); break;
      case FILL: ctx.fill(); break;
      case FILL_EO: ctx.fill('evenodd'); break;
      case CLIP: ctx.clip(); break;
      case CLIP_EO: ctx.clip('evenodd'); break;
      case SAVE: ctx.save(); break;
      case RESTORE: ctx.restore(); break;
      case FILLRECT: ctx.fillRect(a[i], a[i + 1], a[i + 2], a[i + 3]); i += 4; break;
      case FSTYLE: ctx.fillStyle = words[a[i++]]; break;
      case SSTYLE: ctx.strokeStyle = words[a[i++]]; break;
      case GRADE: { const g = ctx.createLinearGradient(a[i], a[i + 1], a[i + 2], a[i + 3]); g.addColorStop(0, words[a[i + 4]]); g.addColorStop(1, words[a[i + 5]]); ctx.strokeStyle = g; i += 6; break; }
      case WIDTH: ctx.lineWidth = a[i++]; break;
      case COMP: ctx.globalCompositeOperation = words[a[i++]]; break;
      case CAP: ctx.lineCap = words[a[i++]]; break;
      case ROAD: { const n = a[i]; roadLine(ctx, a, i + 1, n); i += 1 + n * 2; break; }
      case RING: { const n = a[i]; outline(ctx, a, i + 4, n, a[i + 1], a[i + 2], a[i + 3]); i += 4 + n * 2; break; }
      default: throw new Error(`strokes: ${a[i - 1]} at ${i - 1}`);
    }
  }
}
