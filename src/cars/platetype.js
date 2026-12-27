// The letters and figures of Finland's and Latvia's number plates (Martin, 27 Dec 2026: "the fonts of the numbers and letters is different").
// No font file: each sign is the way a pen of one width goes, so a plate drawn in the car worker, on a phone or on a computer has the same letters, and
// nobody's typeface is in the game. Finland's sizes are the ones of its own rules for plates (72 mm high, the stroke 11, a letter up to 49 wide, the dash
// 13.5 by 12.5 mm); Latvia's are after the pictures he sent, a lighter and rounder hand with an open 4.
//
// A sign's box is 0 to 1 across and 0 to 1 down, along the middle of the stroke. M, L: go, draw. A x y X Y: round the corner x y towards X Y.
// C: a curve. Z: closed. What runs past the top or the foot is cut off there, level.
const GLYPHS = {
  0: 'M.5 0 A1 0 1 .5 A1 1 .5 1 A0 1 0 .5 A0 0 .5 0 Z',
  1: 'M0 .34 L.78 -.1 M.72 -.1 L.72 1.1',
  2: 'M0 .3 L0 .27 A0 0 .5 0 A1 0 1 .5 L1 .3 C1 .5 .8 .58 .03 1 L1.12 1',
  3: 'M0 .27 L0 .24 A0 0 .5 0 A.96 0 .96 .24 A.96 .47 .5 .47 L.36 .47 M.5 .47 A1 .47 1 .74 A1 1 .5 1 A0 1 0 .75 L0 .72',
  4: 'M.74 1.1 L.74 0 L0 .72 L1.1 .72',
  5: 'M.98 0 L.1 0 L.05 .5 C.2 .38 .3 .37 .5 .37 A1 .37 1 .68 A1 1 .5 1 A0 1 0 .75 L0 .72',
  6: 'M.97 .24 A.97 0 .5 0 A0 0 0 .5 L0 .7 A0 1 .5 1 A1 1 1 .7 A1 .4 .5 .4 A0 .4 0 .7',
  7: 'M-.1 0 L1 0 L.3 1.1',
  8: 'M.5 0 A.95 0 .95 .23 A.95 .46 .5 .46 A.05 .46 .05 .23 A.05 0 .5 0 Z M.5 .46 A1 .46 1 .73 A1 1 .5 1 A0 1 0 .73 A0 .46 .5 .46 Z',
  9: 'M.03 .76 A.03 1 .5 1 A1 1 1 .5 L1 .3 A1 0 .5 0 A0 0 0 .3 A0 .6 .5 .6 A1 .6 1 .3',
  A: 'M-.05 1.1 L.5 -.06 L1.05 1.1 M.16 .7 L.84 .7',
  B: 'M.5 .47 L0 .47 M0 .5 L0 0 L.5 0 A.94 0 .94 .23 A.94 .47 .5 .47 A1 .47 1 .74 A1 1 .5 1 L0 1 L0 .4',
  C: 'M1 .3 L1 .27 A1 0 .5 0 A0 0 0 .5 A0 1 .5 1 A1 1 1 .73 L1 .7',
  D: 'M0 .5 L0 0 L.4 0 A1 0 1 .5 A1 1 .4 1 L0 1 Z',
  E: 'M1.08 0 L0 0 L0 1 L1.08 1 M0 .48 L.95 .48',
  F: 'M1.08 0 L0 0 L0 1.1 M0 .5 L.92 .5',
  G: 'M1 .29 L1 .27 A1 0 .5 0 A0 0 0 .5 A0 1 .5 1 A1 1 1 .7 L1 .53 L.52 .53',
  H: 'M0 -.1 L0 1.1 M1 -.1 L1 1.1 M0 .48 L1 .48',
  I: 'M.5 -.1 L.5 1.1',
  J: 'M.95 -.1 L.95 .7 A.95 1 .48 1 A0 1 0 .75 L0 .7',
  K: 'M0 -.1 L0 1.1 M1.06 -.1 L0 .66 M.36 .42 L1.08 1.1',
  L: 'M0 -.1 L0 1 L1.08 1',
  M: 'M0 1.1 L0 0 L.5 .62 L1 0 L1 1.1',
  N: 'M0 1.1 L0 0 L1 1 L1 -.1',
  O: 'M.5 0 A1 0 1 .5 A1 1 .5 1 A0 1 0 .5 A0 0 .5 0 Z',
  P: 'M0 1.1 L0 0 L.5 0 A1 0 1 .27 A1 .55 .5 .55 L0 .55',
  Q: 'M.5 0 A1 0 1 .5 A1 1 .5 1 A0 1 0 .5 A0 0 .5 0 Z M.6 .72 L1.1 1.08',
  R: 'M0 1.1 L0 0 L.5 0 A1 0 1 .27 A1 .53 .5 .53 L0 .53 M.5 .53 L1.04 1.1',
  S: 'M.97 .25 L.97 .23 A.97 0 .5 0 A.02 0 .02 .24 A.02 .47 .5 .47 A1 .47 1 .74 A1 1 .5 1 A0 1 0 .76 L0 .73',
  T: 'M-.1 0 L1.1 0 M.5 0 L.5 1.1',
  U: 'M0 -.1 L0 .6 A0 1 .5 1 A1 1 1 .6 L1 -.1',
  V: 'M-.05 -.1 L.5 1.06 L1.05 -.1',
  W: 'M-.02 -.1 L.25 1.04 L.5 .2 L.75 1.04 L1.02 -.1',
  X: 'M-.06 -.1 L1.06 1.1 M1.06 -.1 L-.06 1.1',
  Y: 'M-.06 -.1 L.5 .55 L1.06 -.1 M.5 .5 L.5 1.1',
  Z: 'M-.06 0 L1 0 L0 1 L1.08 1',
};
// Latvia's own forms of some
const LV_GLYPHS = {
  3: 'M0 .27 L0 .24 A0 0 .5 0 A.96 0 .96 .24 A.96 .46 .5 .46 L.4 .46 M.5 .46 A1 .46 1 .74 A1 1 .5 1 A0 1 0 .75 L0 .72',
  4: 'M.46 -.06 L.02 .76 L1.1 .76 M.72 .48 L.72 1.1',
  6: 'M.78 -.06 C.3 .24 0 .5 0 .68 A0 1 .5 1 A1 1 1 .7 A1 .4 .5 .4 A0 .4 0 .7',
  9: 'M.22 1.06 C.7 .76 1 .5 1 .32 A1 0 .5 0 A0 0 0 .3 A0 .6 .5 .6 A1 .6 1 .3',
};
// a letter with something over it is that letter, lower, and the mark
const MARKED = { Ä: 'A:', Ö: 'O:', Ü: 'U:', Õ: 'O~', Å: 'Ao', Š: 'Sv', Ž: 'Zv' };
// how wide against a common letter
const WIDE = { 1: 0.62, I: 0.42, J: 0.86, L: 0.88, E: 0.9, F: 0.88, M: 1.1, W: 1.24, A: 1.08, V: 1.06 };

// millimetres: h how high, t the stroke, w a common letter's width, n a figure's, r how round (1: half the width), gap between two, dash its length and thickness
export const FACES = {
  FIN: { glyphs: GLYPHS, h: 72, t: 11, w: 45, n: 43, r: 0.92, gap: 11, dash: [13.5, 12.5] },
  LV: { glyphs: { ...GLYPHS, ...LV_GLYPHS }, h: 75, t: 10, w: 44, n: 43, r: 1, gap: 12, dash: [21, 9.5] },
};

function pen(g, d, X, Y, R) {
  let px = 0, py = 0;
  g.beginPath();
  for (const [, c, args] of d.matchAll(/([MLACZ])([^MLACZ]*)/g)) {
    const a = args.trim().split(/\s+/).map(Number);
    if (c === 'Z') { g.closePath(); continue; }
    if (c === 'M' || c === 'L') { px = X(a[0]); py = Y(a[1]); if (c === 'M') g.moveTo(px, py); else g.lineTo(px, py); }
    else if (c === 'C') { g.bezierCurveTo(X(a[0]), Y(a[1]), X(a[2]), Y(a[3]), px = X(a[4]), py = Y(a[5])); }
    else {
      // (no rounder than there is way to the corner and on from it)
      const cx = X(a[0]), cy = Y(a[1]), ex = X(a[2]), ey = Y(a[3]), on = Math.hypot(ex - cx, ey - cy), r = Math.min(R, on, Math.hypot(cx - px, cy - py));
      g.arcTo(cx, cy, ex, ey, r);
      px = cx + (ex - cx) * r / on; py = cy + (ey - cy) * r / on;
    }
  }
  g.stroke();
}

function sign(g, F, ch, x, y, w) {
  const mark = MARKED[ch], top = mark ? F.h * 0.2 : 0, h = F.h - top, t = F.t, d = F.glyphs[mark ? mark[0] : ch];
  if (!d) return;
  g.save(); g.beginPath(); g.rect(x - 4, y + top, w + 8, h); g.clip();
  pen(g, d, (u) => x + t / 2 + u * (w - t), (v) => y + top + t / 2 + v * (h - t), F.r * (w - t) / 2);
  g.restore();
  if (!mark) return;
  const m = mark[1], c = x + w / 2, s = F.h * 0.12;
  g.save(); g.lineWidth = t * 0.6;
  if (m === ':') { g.fillRect(c - s * 1.3, y, s, s); g.fillRect(c + s * 0.3, y, s, s); }
  else { g.beginPath(); if (m === 'v') { g.moveTo(c - s, y); g.lineTo(c, y + s); g.lineTo(c + s, y); } else if (m === '~') { g.moveTo(c - s * 1.3, y + s * 0.6); g.lineTo(c + s * 1.3, y + s * 0.6); } else g.arc(c, y + s * 0.6, s * 0.55, 0, 7); g.stroke(); }
  g.restore();
}

const widthOf = (F, ch) => (ch === '-' ? F.dash[0] : ch === ' ' ? F.n * 0.5 : (ch >= '0' && ch <= '9' ? F.n : F.w) * (WIDE[ch] || 1));

// The text with its middle at x and its top at y, in millimetres of the plate, no wider than `max`. `cols`: Latvia's figures stand in four fixed places
// from the right, so a short number leaves room after the dash, as on the plates themselves.
export function plateText(g, F, text, x, y, max, cols = 0) {
  const at = text.lastIndexOf('-'), blank = cols && at > 0 ? Math.max(0, cols - (text.length - 1 - at)) : 0;
  let wide = blank * (F.n + F.gap) - F.gap;
  for (const ch of text) wide += widthOf(F, ch) + F.gap;
  const k = Math.min(1, max / wide);
  g.save(); g.translate(x, 0); g.scale(k, 1); g.lineWidth = F.t; g.lineCap = 'butt'; g.lineJoin = 'round';
  let p = -wide / 2;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i], w = widthOf(F, ch);
    if (ch === '-') g.fillRect(p, y + F.h / 2 - F.dash[1] / 2, w, F.dash[1]);
    else sign(g, F, ch, p, y, w);
    p += w + F.gap;
    if (i === at) p += blank * (F.n + F.gap);
  }
  g.restore();
}
