"""The word RAPLA as it is written everywhere on Rapla's map (Martin, 25 Dec 2026, of the cycling brand Rapha's two logos: "the second one is
in uppercase letters. Everywhere you have written rapla in tha actual rapla map ... use the RAPHA font to write RAPLA"): R, A and P drawn
anew after that wordmark, measured on a photograph of it (not in the repo), and an L of the same strokes, which the brand's name lacks.
A narrow upright grotesque of one stroke's width, the ends cut square, the letters set wide. Only these four letters.
And the same name by hand, as that brand signs with its other logo (he, an hour on: "make the flags round the track use handwritten logo
stye. and the barrier every other logo hanbdwritten style"): its R, a and p as a round brush writes them, and an l of the same hand, which
that name lacks. Not letters but the brush's ways (HAND: where its middle goes and how wide it is there), so the whole name is one shape.

    python tools/rpl/lettering.py            # needs fontTools and shapely (Blender's venv has both); a second

-> tools/rpl/blender/rapla.ttf and rapla-hand.ttf (what tracks.py and places.py write with) and src/world/rpl/lettering.js (the same
outlines for a painted canvas). After a change here both Blender files run again (tools/rpl/README.md).
"""
import math
import os

from shapely.geometry import Point
from shapely.ops import unary_union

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


# ---------------------------------------------------------------- the name by hand
# (x, y, how wide): a capital is 1000 high, the letters stand on 0, the l reaches up to 1096 and the p down to -550)
def small_a(x):
    return [[(x + a, b, w) for a, b, w in ((424, 394, 122), (345, 438, 122), (244, 446, 128), (116, 386, 128), (32, 287, 128), (0, 183, 130), (20, 107, 136), (84, 72, 133), (177, 90, 128), (278, 157, 145), (383, 275, 133), (475, 420, 133))],
            [(x + a, b, w) for a, b, w in ((475, 420, 133), (432, 319, 133), (389, 220, 139), (377, 145, 142), (403, 67, 133))]]


HAND = [
    [(104, 629, 145), (154, 719, 130), (255, 829, 119), (406, 910, 113), (609, 942, 116), (771, 870, 139), (841, 719, 162), (791, 562, 142), (667, 441, 110), (449, 359, 96), (377, 339, 58)],  # R: its bowl from the left end round
    [(357, 493, 99), (281, 371, 116), (183, 212, 139), (75, 64, 154)],                                    # its stem
    [(391, 458, 87), (394, 313, 125), (443, 154, 133), (551, 64, 133), (667, 87, 128), (771, 168, 93)],    # its leg, over into the a
    *small_a(814),
    [(1217, 67, 133), (1325, 101, 107), (1426, 197, 104), (1522, 336, 99), (1603, 467, 96)],              # up to the p
    [(1603, 467, 96), (1530, 290, 128), (1449, 101, 136), (1316, -180, 139), (1177, -475, 151)],          # p: down
    [(1493, 139, 87), (1580, 270, 99), (1696, 383, 104), (1814, 464, 133), (1922, 455, 168), (1904, 330, 165), (1788, 186, 157), (1774, 93, 148), (1820, 61, 133), (1913, 104, 122), (2014, 188, 128), (2159, 342, 122), (2261, 472, 110)],  # over, and up to the l
    [(2545, 1026, 139), (2403, 748, 130), (2275, 481, 130), (2174, 284, 136), (2116, 154, 139), (2122, 70, 139)], [(2122, 70, 139), (2246, 90, 116), (2371, 183, 99)],  # l
    *small_a(2397),
    [(2800, 67, 133), (2881, 84, 110), (2919, 107, 96)]]                                                  # its last end


def brush(way, n=12):
    """The ink of one way of the brush: a smooth line through its points (centripetal Catmull-Rom), a disc drawn along it."""
    ends = [tuple(2 * a - b for a, b in zip(p, q)) for p, q in ((way[0], way[1]), (way[-1], way[-2]))]; W = [ends[0], *way, ends[1]]; dots = []
    for q in zip(W, W[1:], W[2:], W[3:]):
        t = [0.0]
        for a, b in zip(q, q[1:]): t.append(t[-1] + max(1e-6, math.hypot(a[0] - b[0], a[1] - b[1])) ** 0.5)
        for i in range(n + (q[2] is way[-1])):
            at = t[1] + (t[2] - t[1]) * i / n; go = lambda a, b, i, j: [(u * (t[j] - at) + v * (at - t[i])) / (t[j] - t[i]) for u, v in zip(a, b)]
            a, b, c = go(q[0], q[1], 0, 1), go(q[1], q[2], 1, 2), go(q[2], q[3], 2, 3); x, y, w = go(go(a, b, 0, 2), go(b, c, 1, 3), 1, 2); dots.append(Point(x, y).buffer(w / 2, quad_segs=10))
    return unary_union([a.union(b).convex_hull for a, b in zip(dots, dots[1:])])


def by_hand():
    """The whole name's rings (the outline, then its holes), straight from point to point: within 3 thousandths of a capital of the brush's edge. A nick where two ways meet is filled as ink fills it."""
    ink = unary_union([brush(w) for w in HAND]).buffer(6).buffer(-12).buffer(6).simplify(3); assert ink.geom_type == 'Polygon', 'the name fell apart'
    return [[(round(x), round(y)) for x, y in list(r.coords)[:-1]] for r in (ink.exterior, *ink.interiors)]


def hand_font(path):
    # (Blender takes a font's size from how high its glyphs reach together, so the name is drawn 0.832 of the height a capital of rapla.ttf has: h in `letters` is the same kind of
    # figure for both, and from the p's foot to the l's head this one is 1.37 h. The R is the whole name, the other letters are empty: 'Rapla' is written as any word is)
    rings = by_hand(); k = EM / (max(y for _, y in rings[0]) - min(y for _, y in rings[0])); pen = TTGlyphPen(None)
    for ring in rings:
        pen.moveTo(tuple(round(v * k) for v in ring[0])); [pen.lineTo(tuple(round(v * k) for v in p)) for p in ring[1:]]; pen.closePath()
    low, high = (round(f(y for _, y in rings[0]) * k) for f in (min, max)); empty = lambda: TTGlyphPen(None).glyph()
    save(path, 'Rapla Hand', {'.notdef': empty(), 'R': pen.glyph(), 'a': empty(), 'p': empty(), 'l': empty()}, {'.notdef': (0, 0), 'R': (round(max(x for x, _ in rings[0]) * k), 0), 'a': (0, 0), 'p': (0, 0), 'l': (0, 0)}, high, low)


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
    save(path, 'Rapla', glyphs, widths, CAP, CAP - EM)


def save(path, name, glyphs, widths, high, low):
    fb = FontBuilder(EM, isTTF=True); fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap({ord(c): c for c in glyphs if len(c) == 1}); fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(widths); fb.setupHorizontalHeader(ascent=high, descent=low)
    fb.setupNameTable(dict(familyName=name, styleName='Regular')); fb.setupOS2(sTypoAscender=high, sTypoDescender=low, usWinAscent=high, usWinDescent=-low, sCapHeight=high)
    fb.setupPost(); fb.updateHead(created=0, modified=0); fb.font.recalcTimestamp = False; fb.save(path)


def outlines():
    """The word's outlines for a canvas, one line of text a ring: its points in turn, a curve's bend and end as four figures. A capital is 1000 high, its foot at 0, y down."""
    rings = []; at, w = places()
    for c, x in at:
        for ring in LETTERS[c][1]: rings.append('[' + ', '.join('[' + ', '.join(f'{round(x + a)}, {-round(b) or 0}' for a, b in (p[1:] if p[0] == 'q' else (p,))) + ']' for p in ring) + ']')
    return rings, round(w)


if __name__ == '__main__':
    font(os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla.ttf')); hand_font(os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla-hand.ttf')); rings, w = outlines(); hand = by_hand(); wide = max(x for x, _ in hand[0])
    flat = [f"[{', '.join(f'{x}, {-y or 0}' for x, y in ring)}]" for ring in hand]
    with open(os.path.join(ROOT, 'src', 'world', 'rpl', 'lettering.js'), 'w') as fh:
        fh.write(f"""// The word RAPLA in the lettering all of Rapla's map has it in (Martin, 25 Dec 2026: "Everywhere you have written rapla in tha
// actual rapla map ... use the RAPHA font to write RAPLA"). Written by tools/rpl/lettering.py, which draws the letters and says
// after what: change them there, not here. RAPLA in another font does not go on that map. The flags and every other name along the
// benches' barrier have it by hand (he, an hour on), as that brand's other logo is written: raplaHand.
const WIDTH = {w};                                     // (a capital is 1000 high)
const RINGS = [
  {(","  + chr(10) + "  ").join(rings)},
];
// (by hand: x, y in turn, the outline and then its two holes; the l reaches up to 1096 and the p down to 550 under the foot)
const HAND_WIDTH = {wide};
const HAND = [
  {(","  + chr(10) + "  ").join(flat)},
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

// The same two for the name by hand: h the R's height, y the foot the small letters stand on.
export const raplaHandWidth = (h) => (h * HAND_WIDTH) / 1000;
export function raplaHand(c, x, y, h, k = 1) {{
  const v = h / 1000, u = v * k;
  c.beginPath();
  for (const ring of HAND) {{
    c.moveTo(x + ring[0] * u, y + ring[1] * v);
    for (let i = 2; i < ring.length; i += 2) c.lineTo(x + ring[i] * u, y + ring[i + 1] * v);
    c.closePath();
  }}
  c.fill();
}}
""")
    print('RAPLA', w / 1000, 'capitals long, by hand', wide / 1000, 'and', sum(map(len, hand)), 'points')
