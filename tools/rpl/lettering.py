"""The word RAPLA as it is written everywhere on Rapla's map (Martin, 25 Dec 2026, of the cycling brand Rapha's two logos: "the second one is
in uppercase letters. Everywhere you have written rapla in tha actual rapla map ... use the RAPHA font to write RAPLA"): R, A and P drawn
anew after that wordmark, measured on a photograph of it (not in the repo), and an L of the same strokes, which the brand's name lacks.
A narrow upright grotesque of one stroke's width, the ends cut square, the letters set wide. Only these four letters.

    python tools/rpl/lettering.py            # needs fontTools; under a second

-> tools/rpl/blender/rapla.ttf (what tracks.py and places.py write with) and src/world/rpl/lettering.js (the same outlines for a
painted canvas). After a change here both Blender files run again (tools/rpl/README.md).
"""
import math
import os

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CAP, EM = 1000, 1370                                               # (a capital is 0.73 of the em: what `letters` and `sign` of tools/tln/blender take it for)
STEM, TOP, BAR, SIDE = 155, 123, 115, 158                          # the upright, a bowl's top and lower stroke, its side


def arc(x, y, r, a, b):
    """Round the middle (x, y) from the angle a to b (degrees): the outline's next points, a curve for each 30 (a TrueType outline has no circles)."""
    n = max(1, round(abs(b - a) / 30)); t = math.radians(b - a) / n; at = lambda q, l=r: (x + l * math.cos(q), y + l * math.sin(q)); a = math.radians(a)
    return [at(a)] + [('q', at(a + t * (i + 0.5), r / math.cos(t / 2)), at(a + t * (i + 1))) for i in range(n)]


R, Q = 215, 84                                                     # a bowl's corners, outside and in
def bowl(w, foot, leg=-90):
    """A bowl w wide hung on a stem, its lower stroke's underside at `foot`: (the outside from the stem's top round to that underside, or to the angle where a leg leaves it; the counter)."""
    x1, y0, y1 = w - SIDE, foot + BAR, CAP - TOP
    return ([(0, CAP), *arc(w - R, CAP - R, R, 90, 0), *arc(w - R, foot + R, R, 0, leg)],
            [(STEM, y0), *arc(x1 - Q, y0 + Q, Q, -90, 0), *arc(x1 - Q, y1 - Q, Q, 0, 90), (STEM, y1)])


def letter_r():
    w, foot = 540, 393; out, hole = bowl(w, foot, -65)             # (the leg leaves the bowl's lower corner in a notch)
    return w + 6, [[(0, 0)] + out + [(w + 6, 0), (w - 164, 0), (263, foot), (STEM, foot), (STEM, 0)], hole]


def letter_a():
    w, a, foot = 620, 165, 151; m = w / 2; lean = (m - a / 2) / CAP; inn = lambda y: foot + (m - foot) * y / 770  # (the counter's side, to its apex at 0.77)
    c0, c1 = 223, 330
    return w, [[(0, 0), (m - a / 2, CAP), (m + a / 2, CAP), (w, 0), (w - foot, 0), (w - inn(c0), c0), (inn(c0), c0), (foot, 0)],
               [(inn(c1), c1), (w - inn(c1), c1), (m, 770)]]


def letter_p():
    w = 525; out, hole = bowl(w, 394); return w, [[(0, 0)] + out + [(STEM, 394), (STEM, 0)], hole]


def letter_l(): return 450, [[(0, 0), (0, CAP), (STEM, CAP), (STEM, TOP), (450, TOP), (450, 0)]]


LETTERS = dict(R=letter_r(), A=letter_a(), P=letter_p(), L=letter_l())
GAP = dict(R=145, A=147, P=185, L=112)                             # the air after each, up to the next letter of the word
WORD = 'RAPLA'


def places():
    x, at = 0, []
    for c in WORD: at.append((c, x)); x += LETTERS[c][0] + GAP[c]
    return at, x - GAP[WORD[-1]]


def font(path):
    # (the box of a missing letter reaches down as deep as the em: Blender takes a font's size from how high its glyphs reach together)
    box = TTGlyphPen(None); box.moveTo((0, CAP - EM)); box.lineTo((0, CAP)); box.lineTo((STEM, CAP)); box.lineTo((STEM, CAP - EM)); box.closePath()
    glyphs, widths = {'.notdef': box.glyph()}, {'.notdef': (400, 0)}
    for c, (w, rings) in LETTERS.items():
        pen = TTGlyphPen(None)
        for ring in rings:
            for i, p in enumerate(ring):
                p = tuple((round(a), round(b)) for a, b in p[1:]) if p[0] == 'q' else (round(p[0]), round(p[1]))
                if i == 0: pen.moveTo(p)
                elif len(p) == 2 and isinstance(p[0], tuple): pen.qCurveTo(*p)
                else: pen.lineTo(p)
            pen.closePath()
        glyphs[c] = pen.glyph(); widths[c] = (w + GAP[c], 0)
    fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap({ord(c): c for c in LETTERS}); fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(widths); fb.setupHorizontalHeader(ascent=CAP, descent=CAP - EM)
    fb.setupNameTable(dict(familyName='Rapla', styleName='Regular')); fb.setupOS2(sTypoAscender=CAP, sTypoDescender=CAP - EM, usWinAscent=CAP, usWinDescent=EM - CAP, sCapHeight=CAP)
    fb.setupPost(); fb.updateHead(created=0, modified=0); fb.font.recalcTimestamp = False; fb.save(path)


def outlines():
    """The word's outlines for a canvas, one line of text a ring: its points in turn, a curve's bend and end as four figures. A capital is 1000 high, its foot at 0, y down."""
    rings = []; at, w = places()
    for c, x in at:
        for ring in LETTERS[c][1]: rings.append('[' + ', '.join('[' + ', '.join(f'{round(x + a)}, {-round(b) or 0}' for a, b in (p[1:] if p[0] == 'q' else (p,))) + ']' for p in ring) + ']')
    return rings, round(w)


if __name__ == '__main__':
    font(os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla.ttf')); rings, w = outlines()
    with open(os.path.join(ROOT, 'src', 'world', 'rpl', 'lettering.js'), 'w') as fh:
        fh.write(f"""// The word RAPLA in the lettering all of Rapla's map has it in (Martin, 25 Dec 2026: "Everywhere you have written rapla in tha
// actual rapla map ... use the RAPHA font to write RAPLA"). Written by tools/rpl/lettering.py, which draws the letters and says
// after what: change them there, not here. RAPLA in another font does not go on that map.
const WIDTH = {w};                                     // (a capital is 1000 high)
const RINGS = [
  {(","  + chr(10) + "  ").join(rings)},
];

// how long the word is where a capital is h high
export const raplaWidth = (h) => (h * WIDTH) / 1000;
// The word on a canvas, in its fillStyle: x its left end, y the letters' foot, h a capital's height; k: how much of its length it has where the
// picture is drawn out along it (a flag's cloth). Plain moves, lines and curves, so a sheet painted elsewhere takes them too (paper.js).
export function raplaWord(c, x, y, h, k = 1) {{
  const v = h / 1000, u = v * k;
  c.beginPath();
  for (const ring of RINGS) {{
    ring.forEach((p, i) => {{
      if (p.length > 2) c.quadraticCurveTo(x + p[0] * u, y + p[1] * v, x + p[2] * u, y + p[3] * v);
      else if (i) c.lineTo(x + p[0] * u, y + p[1] * v);
      else c.moveTo(x + p[0] * u, y + p[1] * v);
    }});
    c.closePath();
  }}
  c.fill();
}}
""")
    print('RAPLA', w / 1000, 'capitals long')
