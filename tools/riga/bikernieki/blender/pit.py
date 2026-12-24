"""What stands by the start of Biķernieki's long lap: the lattice beam over the track with its cloths, lamps and floodlights, the block of
start lights and the clock that hang on it, the control tower with its leaning window band, the pit building joined to it, the red and white
mast, the glazed cabin, slatted screen, container and cabinets by the wall, the long roof over the pit wall, the podium, flagpoles, lamps.

    /tmp/bv/bin/python tools/riga/bikernieki/blender/pit.py [names]        (bik.py says what a bare run and a run with names do)

-> public/data/riga/bake/bikpit.bin; where each stands: tools/riga/bikernieki/things/pit.json.

Sizes and places of the beam, mast, long roof, white box, lamps and floodlight masts are the state's laser flight of 2016, the buildings' the open
map's; what they look like, and the heights of the rest, are read off street photographs (free ones of 2022 to 2024).
u runs along the front, and whoever looks at the front has +u at the LEFT hand: a line of letters runs from +u to -u.
`gantry` stands across the track: its front looks at a coming driver (yaw 180), +u is the track's left. The start lights and the clock have
their own foot (y 0) and hang on it at a height of their own (y in pit.json). Firms' cloths are plain or gold here, nobody's name.
"""
from bik import *

CREAM, CREAM2, GRAPH, FRAMEC, GLASSC = 0xc9c5ba, 0xbab6aa, 0x69707a, 0x565d67, 0x5f7686
LAT, LATC, JOINT = 0x9299a0, 0xaab0b5, 0xc6c1b2
CLARET, CLOTH, GOLD, INK, FIRTREE = 0x7c3047, 0xe9e6e0, 0xd3a64a, 0x2f3138, 0x3f6655
BLACK, LAMPBOX = 0x2b2c32, 0xc9c2ac
MASTRED, MASTWHITE = 0x9a4d4a, 0xe2ddd2
IVY = (0x6d1f29, 0x7d2a2e, 0x561a24, 0x8c3a30, 0x5f2229)


def done(k, reach=1.0, strength=0.6, rays=22, ground=0.0):
    """Shaded; the dark frames of parts.py's windows as paint (their `metal` goes near black under the trees)."""
    for f in k.f:
        if f.part == 'metal': f.part = 'paint'
    return shaded(k, reach=reach, strength=strength, rays=rays, ground=ground)


def rod(k, a, b, r, col, n=3): k.tube('paint', [a, b], r, col, n)


def quad(k, pts, col, out, part='paint', lit=False): k.face(part, pts, col, out, lit)


def lattice(k, a, b, e1, e2, half, step, r, rw, chord, web, n=5, cuts=1, wn=3):
    """A square lattice beam from a to b: four chords at +-half along e1 and e2, a zigzag of rods on each side."""
    A, B, E1, E2 = Vector(a), Vector(b), Vector(e1) * half, Vector(e2) * half
    Q = [E1 + E2, E1 - E2, -E1 - E2, -E1 + E2]; d = B - A; m = max(2, round(d.length / step))
    for q in Q: k.tube('paint', [tuple(A + q + d * i / cuts) for i in range(cuts + 1)], r, chord, n)
    for j in range(4):
        p, q = Q[j], Q[(j + 1) % 4]
        for i in range(m): rod(k, tuple(A + (p if i % 2 else q) + d * i / m), tuple(A + (q if i % 2 else p) + d * (i + 1) / m), rw, web, wn)


# ---------------------------------------------------------------- letters, cut square as the circuit's own are
_R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
GLYPH = {
    'B': (.72, [_R(0, 0, .2, 1), _R(.2, .81, .6, 1), _R(.2, .41, .62, .6), _R(.2, 0, .62, .19), _R(.5, .54, .69, .9), _R(.52, .1, .72, .47)]),
    'I': (.2, [_R(0, 0, .2, 1)]),
    'K': (.76, [_R(0, 0, .2, 1), [(.2, .4), (.2, .64), (.5, 1), (.75, 1)], [(.3, .55), (.44, .7), (.77, 0), (.52, 0)]]),
    'E': (.66, [_R(0, 0, .2, 1), _R(.2, .81, .66, 1), _R(.2, .41, .6, .6), _R(.2, 0, .66, .19)]),
    'R': (.74, [_R(0, 0, .2, 1), _R(.2, .81, .6, 1), _R(.51, .45, .71, .92), _R(.2, .35, .6, .54), [(.3, .38), (.52, .38), (.75, 0), (.51, 0)]]),
    'N': (.76, [_R(0, 0, .2, 1), _R(.56, 0, .76, 1), [(.2, 1), (.2, .68), (.56, 0), (.56, .32)]]),
    'U': (.72, [_R(0, .1, .2, 1), _R(.52, .1, .72, 1), _R(.08, 0, .64, .2)]),
    'T': (.7, [_R(0, .81, .7, 1), _R(.25, 0, .45, .81)]),
    'A': (.74, [_R(0, 0, .2, .9), _R(.54, 0, .74, .9), _R(.08, .81, .66, 1), _R(.2, .28, .54, .46)]),
    'S': (.7, [_R(.08, .81, .7, 1), _R(0, .5, .2, .9), _R(.06, .41, .64, .6), _R(.5, .1, .7, .5), _R(0, 0, .62, .19)]),
}
GLYPH['Ķ'] = (.76, GLYPH['K'][1] + [[(.32, -.1), (.5, -.1), (.42, -.3), (.28, -.3)]])


def wide(text, gap=.16): return sum(.42 if c == ' ' else GLYPH[c][0] + gap for c in text) - gap


def letters(k, text, P, h, col, out, gap=.16):
    """text as flat strokes: P(x, y) -> (u, v, y), x metres on from its beginning to the right as it is read, y metres up from its foot."""
    x = 0.0
    for c in text:
        if c == ' ': x += .42; continue
        w, qs = GLYPH[c]
        for q in qs: quad(k, [P((x + a) * h, b * h) for a, b in q], col, out)
        x += w + gap


# ---------------------------------------------------------------- the beam over the start
HALF, DEEP, UNDER = 18.15, 0.6, 5.35                               # (its half length, its depth and width, the height under it: the laser flight's)
YTOP = UNDER + DEEP; BY0, BY1 = UNDER + .125, UNDER + .54           # (the cloths' foot and head)
DGREEN, PATCH = 0x3f5a50, 0x2f3138


def checks(x0, x1, w=.22, first=0):
    """The black cells of a chequer of two rows: [(row, x0, x1, colour)], row 0 the lower one."""
    n = round((x1 - x0) / w); w = (x1 - x0) / n; return [((i + first) % 2, x0 + w * i, x0 + w * (i + 1), BLACK) for i in range(n)]


def both(x0, x1, col): return [(0, x0, x1, col), (1, x0, x1, col)]


# the cloths: (from, to, their ground colour, what lies on it), metres from the driver's left end; behind, metres from the lap's right end
FRONTCLOTH = [(10.14, 13.1, CLOTH, [(1, 10.14, 10.45, CLARET), (0, 10.14, 10.26, CLARET), (1, 10.93, 11.87, CLARET), (0, 10.74, 11.67, CLARET), (2, 12.08, 12.95, GOLD)]),
              (13.52, 20.6, CLOTH, [(1, 13.63, 14.6, CLARET), (0, 13.52, 14.42, CLARET)] + checks(14.62, 15.95)),
              (22.5, 24.8, CLOTH, []),
              (26.6, 31.7, CLOTH, checks(26.68, 27.9) + [(1, 28.1, 29.05, CLARET), (0, 27.97, 28.93, CLARET), (1, 29.6, 30.55, CLARET), (0, 29.45, 30.45, CLARET), (2, 30.75, 31.5, GOLD)])]
BACKCLOTH = [(1.8, 6.0, CLARET, both(3.3, 4.2, CLOTH)), (6.35, 9.0, CLOTH, checks(6.35, 9.0, .24)), (9.0, 10.4, DGREEN, []), (10.4, 22.15, CLOTH, []),
             (22.65, 24.2, DGREEN, []), (24.2, 26.9, CLOTH, checks(24.2, 26.9, .24, 1)), (26.9, 31.6, CLARET, both(28.9, 29.85, CLOTH))]


def cloth(k, X, x0, x1, base, marks, v, out, seed, far=False):
    """A stretch of printed cloth laced to the beam, cut where its pattern changes, drawn in a little between its lacings, its folds in the shade of
    it. X: metres along the beam -> u; a mark of row 2 is a board of gold with dark stripes in the middle of the cloth's height."""
    s = out[1]; cut = sorted({x0, x1, *(q for r, a, b, _ in marks for q in (a, b))}); cut = [cut[0]] + [b for a, b in zip(cut, cut[1:]) if b - a > .012]; g = []
    for a, b in zip(cut, cut[1:]): n = 1 if far else max(1, round((b - a) / .42)); g += [a + (b - a) * i / n for i in range(n)]
    g.append(cut[-1]); ys = [BY0, (BY0 + BY1) / 2, BY1] if far and marks else [BY0, BY1] if far else [BY0 + (BY1 - BY0) * i / 4 for i in range(5)]; m = len(ys) // 2
    pull = lambda x, y: 0 if far else .010 + .016 * math.sin(x * 5.1 + seed) * math.sin((y - BY0) / (BY1 - BY0) * math.pi)
    for a, b in zip(g, g[1:]):
        for j in range(len(ys) - 1):
            col = base; row = 0 if j < m else 1
            for r, p, q, c in marks:
                if r == row and p - .01 < (a + b) / 2 < q + .01: col = c
            pt = lambda x, y: (X(x), v + s * pull(x, y), y); y0, y1 = ys[j], ys[j + 1]
            quad(k, [pt(a, y0), pt(b, y0), pt(b, y1), pt(a, y1)], lambda u, vv, y, c=col: dim(c, .93 + .07 * (y - BY0) / (BY1 - BY0) - .11 * (.5 + .5 * math.sin(u * 7.3 + 5 * (y - BY0) + seed) * math.sin(u * 2.9 - seed))), out)
    for r, a, b, c in marks:
        if r != 2: continue
        w = v + s * .034; y0, y1 = BY0 + .05, BY1 - .05; quad(k, [(X(a), w, y0), (X(b), w, y0), (X(b), w, y1), (X(a), w, y1)], mixed(c, INK, .3) if far else c, out); x = b if far else a + .06
        while x + .12 + (y1 - y0) * .6 < b: h = (y1 - y0) * .6; quad(k, [(X(x), w + s * .006, y0), (X(x + .12), w + s * .006, y0), (X(x + .12 + h), w + s * .006, y1), (X(x + h), w + s * .006, y1)], INK, out); x += .3


def cloths(k, far=False):
    for x0, x1, base, marks in FRONTCLOTH: cloth(k, lambda x: HALF - x, x0, x1, base, marks, -.05, FRONT, int(x0 * 7), far)
    for x0, x1, base, marks in BACKCLOTH: cloth(k, lambda x: x - HALF, x0, x1, base, marks, DEEP + .05, BACK, int(x0 * 5), far)


def flood(k, u, v, y, turn=0.0, nod=.35, w=.46):
    """A cream box of a floodlight on its bracket: its glass looks to -v, turned about the upright and nodded down."""
    c, s = math.cos(turn), math.sin(turn); cn, sn = math.cos(nod), math.sin(nod)
    def P(a, b, h):
        b, h = b * cn - h * sn, h * cn + b * sn
        return (u + a * c - b * s, v + a * s + b * c, y + h)
    X = [(-w / 2, -.1, -.15), (w / 2, -.1, -.15), (w / 2, -.1, .15), (-w / 2, -.1, .15)]; Y = [(a * .72, .12, h * .72) for a, _, h in X]; O = Vector(P(0, 0, 0))
    for i in range(4):
        j = (i + 1) % 4; pts = [P(*X[i]), P(*X[j]), P(*Y[j]), P(*Y[i])]; quad(k, pts, LAMPBOX, tuple(sum((Vector(p) for p in pts), Vector()) / 4 - O))
    back, front = [P(*q) for q in Y], [P(*q) for q in X]; quad(k, back, dim(LAMPBOX, .9), tuple(Vector(back[0]) + Vector(back[2]) - 2 * O)); n = tuple(Vector(front[0]) + Vector(front[2]) - 2 * O)
    quad(k, front, dim(LAMPBOX, .8), n); quad(k, [P(a * .84, b - .012, h * .78) for a, b, h in X], 0x9fb0b8, n, 'glass')
    k.bar('paint', P(-w / 2 - .02, .02, 0), P(-w / 2 - .02, .02, -.21), .025, .04, STEEL); k.bar('paint', P(w / 2 + .02, .02, 0), P(w / 2 + .02, .02, -.21), .025, .04, STEEL); k.bar('paint', P(-w / 2 - .02, .02, -.21), P(w / 2 + .02, .02, -.21), .04, .025, STEEL)


def creeper(k, spots, n, size=.17, seed=3):
    """Leaves of a wild vine gone red: spots [(u, v, y, ru, rv, ry, out)...]."""
    rnd = random.Random(seed)
    for i in range(n):
        u, v, y, ru, rv, ry, out = spots[i % len(spots)]; o = Vector(out) if len(out) == 3 else Vector((*out, 0))
        g = lambda: max(-1.1, min(1.1, rnd.gauss(0, .5))); c = Vector((u + g() * ru, v + g() * rv, y + g() * ry)) + o * rnd.uniform(.01, .09)
        nn = (o + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(-.1, .7)))).normalized(); a = nn.orthogonal().normalized(); a.rotate(__import__('mathutils').Quaternion(nn, rnd.uniform(0, 6.3))); b = nn.cross(a); z = size * rnd.uniform(.7, 1.3)
        quad(k, [tuple(c - a * z * .5), tuple(c + b * z * .42), tuple(c + a * z * .6), tuple(c - b * z * .42)], rnd.choice(IVY), tuple(nn))


def gantry():
    k = Kit(); mid = (0, DEEP / 2, UNDER + DEEP / 2)
    lattice(k, (-HALF, *mid[1:]), (HALF, *mid[1:]), (0, 1, 0), (0, 0, 1), DEEP / 2, .30, .032, .012, LATC, LAT, n=4, cuts=6)
    for i in range(1, 6):                                           # the bolted joints of its lengths, a frame across each
        u = -HALF + 2 * HALF * i / 6
        for v in (0, DEEP):
            for y in (UNDER, YTOP): k.box('paint', u - .1, u + .1, v - .05, v + .05, y - .05, y + .05, JOINT, skip='')
        rod(k, (u, 0, UNDER), (u, DEEP, YTOP), .014, JOINT); rod(k, (u, DEEP, UNDER), (u, 0, YTOP), .014, JOINT)
    for s in (-1, 1):                                               # the legs: a lattice tower each on a block of concrete, a plate for its head
        u = s * (HALF - .42); lattice(k, (u, DEEP / 2, .25), (u, DEEP / 2, UNDER - .09), (1, 0, 0), (0, 1, 0), .34, .42, .036, .012, LATC, LAT, n=5, cuts=3)
        k.box('paint', u - .46, u + .46, DEEP / 2 - .46, DEEP / 2 + .46, UNDER - .1, UNDER - .035, GALV, skip=''); k.box('concrete', u - .5, u + .5, DEEP / 2 - .5, DEEP / 2 + .5, -.35, .25, CONC2)
        for a in (-.34, .34):
            for b in (-.34, .34): k.box('paint', u + a - .08, u + a + .08, DEEP / 2 + b - .08, DEEP / 2 + b + .08, .25, .28, GALV)
        k.box('paint', s * HALF - .03, s * HALF + .03, -.05, DEEP + .05, UNDER - .05, YTOP + .05, JOINT, skip='nsbt')
    cloths(k); T, h = 'BIĶERNIEKU TRASE', .29; y = BY0 + .085
    letters(k, T, lambda x, z: (HALF - 16.33 - x, -.078, y + z), h, INK, FRONT); letters(k, T, lambda x, z: (-HALF + 13.6 + x, DEEP + .078, y + z), h, INK, BACK)
    k.tube('paint', [(-HALF + .4, .05, UNDER + .07)] + [(-HALF + 5 * i, .05 + .03 * (i % 2), UNDER + .05) for i in range(1, 7)] + [(HALF - .4, .05, UNDER + .07)], .02, 0x5a5d64, 3)        # (cables along it)
    for f in (.367, .617):                                          # the two grey boxes on its face, a cable box and its brackets
        u = HALF - 2 * HALF * f if f < .5 else -HALF + 2 * HALF * f; v = -.12 if f < .5 else DEEP + .12
        k.box('paint', u - .2, u + .2, v - .1, v + .1, UNDER + .12, YTOP + .28, 0xa7adad, skip=''); k.box('paint', u - .15, u + .15, v - .16, v + .16, UNDER - .12, UNDER + .12, dim(0xa7adad, .85), skip='')
        k.box('paint', u - .16, u + .16, v + (-.104 if f < .5 else .104) - .004, v + (-.104 if f < .5 else .104) + .004, UNDER + .3, YTOP + .22, dim(0xa7adad, .82), skip='')
    for u, c in ((11.2, 0xcfcabb), (5.1, 0xcfcabb), (-9.4, 0xcfcabb)):         # cameras under it, a red lamp beside two of them
        k.box('paint', u - .06, u + .06, -.2, .06, UNDER - .1, UNDER + .02, c, skip=''); k.box('paint', u - .03, u + .03, -.01, .03, UNDER - .02, UNDER + .06, STEEL)
        k.lathe('paint', u - .3, .02, [(.05, UNDER - .1), (.055, UNDER - .02), (.03, UNDER + .01)], RED, 6)
    for u, v, y, t in ((HALF - .1, .1, YTOP + .26, .5), (HALF - 1.25, .2, YTOP + .2, -.25), (HALF - .15, .45, UNDER + .22, 2.6), (HALF - .55, -.32, UNDER - .62, .2),
                       (-HALF + 1.15, .3, YTOP + .22, .3), (-HALF + .25, .15, YTOP + .24, -.5), (-HALF + .1, .5, YTOP + .22, 2.8), (HALF - 2 * HALF * .658, .1, YTOP + .24, .15), (-HALF + 2 * HALF * .171, DEEP + .18, UNDER + .3, 3.1)): flood(k, u, v, y, t)
    k.tube('paint', [(-HALF + .3, .3, UNDER + .2), (-HALF + .3, .3, YTOP + 2.4)], .045, GALV, 6); k.tube('paint', [(-HALF + .3, .3, YTOP + 2.4), (-HALF + .3, .3, YTOP + 5.2)], .026, GALV, 5)
    k.lathe('paint', -HALF + .3, .3, [(.05, YTOP + 5.2), (.12, YTOP + 5.27), (.12, YTOP + 5.4), (.04, YTOP + 5.52)], WHITE, 8)
    r, m = -HALF + .42, DEEP / 2; creeper(k, [q for y in (.7, 1.5, 2.3, 3.1, 3.9, 4.7) for q in ((r - .34, m, y, .06, .3, .5, (-1, 0)), (r, m - .34, y, .3, .06, .5, (0, -1)), (r + .34, m, y, .06, .3, .5, (1, 0)), (r, m + .34, y, .3, .06, .5, (0, 1)))]
            + [(r + .2, m - .3, UNDER - .05, .5, .1, .2, (0, -1, -.3)), (r + 1.1, .0, UNDER + .06, .9, .06, .14, (0, -1, -.4)), (r + .7, m, UNDER - .02, .9, .3, .05, (0, 0, -1)), (r - .1, m, YTOP + .05, .5, .3, .1, (0, 0, 1))], 900, .2)
    return done(k, reach=.7, strength=.5, rays=16)


def gantryfar():
    k = Kit(); mid = (0, DEEP / 2, UNDER + DEEP / 2)
    for v in (0, DEEP):
        for y in (UNDER, YTOP): k.bar('paint', (-HALF, v, y), (HALF, v, y), .055, .055, LATC, skip='az')
    n = 16
    for i in range(n):
        a, b = -HALF + 2 * HALF * i / n, -HALF + 2 * HALF * (i + 1) / n; y = (UNDER, YTOP) if i % 2 else (YTOP, UNDER)
        for v, out in ((0, FRONT), (DEEP, BACK)): quad(k, [(a, v, y[0] - .03), (a, v, y[0] + .03), (b, v, y[1] + .03), (b, v, y[1] - .03)], LAT, out)
    for s in (-1, 1):
        u = s * (HALF - .42)
        for a in (-.34, .34):
            for b in (-.34, .34): k.bar('paint', (u + a, DEEP / 2 + b, 0), (u + a, DEEP / 2 + b, UNDER), .07, .07, LATC, skip='az')
        for i in range(5):
            y0, y1 = i * 1.04, (i + 1) * 1.04; q = .34 * (1 if i % 2 else -1)
            for v, out in ((-.04, FRONT), (DEEP + .04, BACK)): quad(k, [(u - q, v, y0), (u - q, v, y0 + .07), (u + q, v, y1), (u + q, v, y1 - .07)], LAT, out)
        k.box('paint', u - .45, u + .45, -.15, .75, UNDER - .1, UNDER, GALV, skip='')
        k.box('paint', s * HALF - .35 - (.3 if s > 0 else 0), s * HALF + .3, -.05, .4, YTOP + .08, YTOP + .4, LAMPBOX, skip='')
    cloths(k, True)
    T, h = 'BIĶERNIEKU TRASE', .29; y = BY0 + .085
    for u0, sg, v, out in ((HALF - 16.33, -1, -.08, FRONT), (-HALF + 13.6, 1, DEEP + .08, BACK)):          # (a letter is a grey patch there)
        x = 0
        for c in T:
            g = .42 if c == ' ' else GLYPH[c][0] + .16
            if c != ' ': quad(k, [(u0 + sg * x * h, v, y), (u0 + sg * (x + g - .16) * h, v, y), (u0 + sg * (x + g - .16) * h, v, y + h), (u0 + sg * x * h, v, y + h)], 0x5b5c62, out)
            x += g
    k.bar('paint', (-HALF + .3, .3, YTOP), (-HALF + .3, .3, YTOP + 5.4), .06, .06, GALV, skip='az'); r = -HALF + .42
    for s, out in ((-1, FRONT), (1, BACK)): quad(k, [(r - .5, .3 + s * .5, .1), (r + .5, .3 + s * .5, .3), (r + .4, .3 + s * .5, 5), (r - .3, .3 + s * .5, 5.2)], mixed(IVY[1], LAT, .35), out)
    return done(k, reach=.7, strength=.35, rays=10)


# ---------------------------------------------------------------- the start lights and the clock
PU, PY, LENS = .37, .37, .105                                       # (a lamp's pitch across and up, its glass's radius)
ROWS = ((3, 0x6d4527), (2, 0x246e66), (1, 0x742a31), (0, 0x742a31))       # (from the top: amber, green, red, red; none of them lit)


def lamp5(k, u, y, v, col, s=-1, n=9, long=.27):
    """One lamp: its glass a little hollow, a deep black hood round three quarters of it; s: the way it looks along v."""
    R = LENS; out = (0, s, 0); ring = [(math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)) for i in range(10)]
    for i in range(10):
        a, b = ring[i], ring[(i + 1) % 10]; quad(k, [(u, v, y), (u + R * a[0], v + s * .02, y + R * a[1]), (u + R * b[0], v + s * .02, y + R * b[1])], lambda uu, vv, yy, c=col: dim(c, .72 if yy > y + .03 else 1.12), out)
    r0 = R + .025; A = [math.radians(-35 + 250 * i / n) for i in range(n + 1)]; reach = lambda t: long * (.35 + .65 * max(0, math.sin(t)))
    for i in range(n):
        p, q = A[i], A[i + 1]; P = lambda t, d, r: (u + r * math.cos(t), v + s * d, y + r * math.sin(t)); m = (p + q) / 2; o = (math.cos(m), 0, math.sin(m))
        quad(k, [P(p, 0, r0), P(q, 0, r0), P(q, reach(q), r0), P(p, reach(p), r0)], 0x2f3036, o); quad(k, [P(p, 0, r0 - .006), P(q, 0, r0 - .006), P(q, reach(q), r0 - .006), P(p, reach(p), r0 - .006)], 0x17181b, tuple(-x for x in o))


def lights():
    """Five columns of four lamps in one black block on the beam's face; behind it five small green lamps for those who look back."""
    k = Kit(); W = 5 * PU
    for i in range(5):
        u = (i - 2) * PU; k.box('paint', u - PU / 2 + .012, u + PU / 2 - .012, 0, .16, .06, .06 + 4 * PY, BLACK, skip='')
        for j, col in ROWS: lamp5(k, u, .06 + (j + .5) * PY, -.002, col)
        for j in range(1, 4): k.box('paint', u - PU / 2 + .02, u + PU / 2 - .02, -.006, 0, .06 + j * PY - .006, .06 + j * PY + .006, 0x111215, skip='bts')
        for y0, y1 in ((-.06, .06), (.06 + 4 * PY, .16 + 4 * PY)): k.box('paint', u - .05, u + .05, .05, .11, y0, y1, 0xb9bdc0, skip='')
    for y in (-.045, .145 + 4 * PY): k.box('paint', -W / 2 - .02, W / 2 + .02, .03, .13, y - .025, y + .025, 0xb9bdc0, skip='')
    for u in (-W / 2 + .1, W / 2 - .1): k.bar('paint', (u, .19, -.045), (u, .19, .145 + 4 * PY), .05, .06, 0xb9bdc0); k.box('paint', u - .03, u + .03, .19, .47, .62, .68, STEEL, skip='ns'); k.box('paint', u - .03, u + .03, .19, .47, 1.16, 1.22, STEEL, skip='ns')
    k.box('paint', W / 2 - .08, W / 2 + .3, .02, .32, -.17, .16, 0x3b3d44, skip=''); quad(k, [(W / 2 + .3, .02, .14), (W / 2 + .52, -.08, .05), (W / 2 + .52, .3, .05), (W / 2 + .3, .32, .14)], 0x4a4c54, (.4, 0, 1)); quad(k, [(W / 2 + .3, .02, .13), (W / 2 + .52, -.08, .04), (W / 2 + .52, .3, .04), (W / 2 + .3, .32, .13)], 0x2a2b30, (-.4, 0, -1))
    for i in range(5):
        u = (i - 2) * .3; k.box('paint', u - .14, u + .14, 1.12, 1.26, .12, .42, BLACK, skip=''); lamp5(k, u, .27, 1.262, 0x246e66, s=1, n=6, long=.18)
    k.bar('paint', (-.8, 1.09, .45), (.8, 1.09, .45), .05, .05, STEEL); [k.box('paint', u - .025, u + .025, 1.06, 1.12, .43, .7, STEEL, skip='') for u in (-.6, .6)]
    return done(k, reach=.35, strength=.6, rays=20, ground=None)


def lightsfar():
    k = Kit(); W = 5 * PU / 2
    k.box('paint', -W, W, -.12, .16, .06, .06 + 4 * PY, BLACK, skip=''); k.box('paint', -W, W, .03, .13, -.07, -.02, 0xb9bdc0, skip='ns'); k.box('paint', -.74, .74, 1.12, 1.3, .12, .42, BLACK, skip='')
    for j, col in ROWS:
        for i in range(5):
            u, y = (i - 2) * PU, .06 + (j + .42) * PY; quad(k, [(u - .085, -.135, y - .085), (u + .085, -.135, y - .085), (u + .085, -.135, y + .045), (u - .085, -.135, y + .045)], dim(col, .85), FRONT)
    return done(k, reach=.4, strength=.4, rays=8, ground=None)


SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def startclock(far=False):
    """The board of figures beside the lights, 1.6 m by 0.55: a grey-green face behind its glass, four amber figures of small lamps."""
    k = Kit(); W, H = .8, .55; k.box('paint', -W, W, 0, .13, 0, H, 0x8d9290, skip=''); FACE, OFF, ON = 0x3d4847, 0x46514f, 0xd08a3c
    quad(k, [(-W + .03, -.006, .03), (W - .03, -.006, .03), (W - .03, -.006, H - .03), (-W + .03, -.006, H - .03)], mixed(FACE, ON, .12) if far else FACE, FRONT)
    if far: return done(k, reach=.3, strength=.3, rays=8, ground=None)
    for s in (-1, 1): k.box('paint', s * W - .02, s * W + .02, -.03, .02, 0, H, 0xa9adaa, skip='')
    for y in (.01, H - .01): k.box('paint', -W, W, -.03, .02, y - .02, y + .02, 0xa9adaa, skip='')
    w, h, t = .17, .34, .036
    for i, c in enumerate('1250'):
        x0 = -.6 + i * .29 + (.07 if i > 1 else 0); y0 = .105; m = h / 2
        S = {'a': (0, h - t, w, h), 'g': (0, m - t / 2, w, m + t / 2), 'd': (0, 0, w, t), 'f': (0, m, t, h), 'b': (w - t, m, w, h), 'e': (0, 0, t, m), 'c': (w - t, 0, w, m)}
        for s, (a, b, p, q) in S.items(): on = s in SEG[c]; v = -.014 if on else -.010; quad(k, [(-(x0 + a), v, y0 + b), (-(x0 + p), v, y0 + b), (-(x0 + p), v, y0 + q), (-(x0 + a), v, y0 + q)], ON if on else OFF, FRONT)
    for y in (.19, .32): quad(k, [(.0, -.013, y), (.04, -.013, y), (.04, -.013, y + .04), (.0, -.013, y + .04)], ON, FRONT)
    for u in (-.55, .55): k.box('paint', u - .03, u + .03, .13, .2, .05, H - .05, STEEL, skip='n')
    return done(k, reach=.3, strength=.5, rays=16, ground=None)


# ---------------------------------------------------------------- the control tower and the pit building joined to it
def joints(k, a, b, out, y0, y1, ss=(), ys=(), col=dim(CREAM, .72), skip=()):
    """The thin dark lines between a wall's boards. skip: [(s0, s1, y0, y1)] openings an upright does not cross."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); du, dv = (b[0] - a[0]) / L, (b[1] - a[1]) / L; P = lambda s, y: (a[0] + du * s + out[0] * .005, a[1] + dv * s + out[1] * .005, y); N = (*out, 0)
    for s in ss:
        runs = [(y0, y1)]
        for q in skip:
            if q[0] < s < q[1]: runs = [r for p in runs for r in ((p[0], min(p[1], q[2])), (max(p[0], q[3]), p[1])) if r[1] - r[0] > .02]
        for p, q in runs: quad(k, [P(s - .009, p), P(s + .009, p), P(s + .009, q), P(s - .009, q)], col, N)
    for y in ys: quad(k, [P(0, y - .009), P(L, y - .009), P(L, y + .009), P(0, y + .009)], col, N)


def roof(k, ring, y, h=.27, col=GRAPH, top=0x7d8087, fall=(0, 0), under=dim(CREAM, .8)):
    """A flat roof of sheet with a deep dark edge: ring its outline (u, v) in order; fall: how much it sinks a metre of u and of v."""
    c = [sum(p[i] for p in ring) / len(ring) for i in (0, 1)]; Y = lambda p, d: y + d - fall[0] * p[0] - fall[1] * p[1]; n = len(ring)
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]; o = (q[1] - p[1], -(q[0] - p[0])); o = o if o[0] * ((p[0] + q[0]) / 2 - c[0]) + o[1] * ((p[1] + q[1]) / 2 - c[1]) > 0 else (-o[0], -o[1])
        quad(k, [(*p, Y(p, 0)), (*q, Y(q, 0)), (*q, Y(q, h)), (*p, Y(p, h))], lambda u, v, yy, p=p: dim(col, 1.08), (*o, 0)); l = math.hypot(*o); o = (o[0] / l, o[1] / l)
        quad(k, [(p[0] + o[0] * .03, p[1] + o[1] * .03, Y(p, h)), (q[0] + o[0] * .03, q[1] + o[1] * .03, Y(q, h)), (q[0], q[1], Y(q, h + .02)), (p[0], p[1], Y(p, h + .02))], 0x8b9098, (o[0], o[1], 2)); quad(k, [(p[0] + o[0] * .03, p[1] + o[1] * .03, Y(p, h)), (q[0] + o[0] * .03, q[1] + o[1] * .03, Y(q, h)), (q[0] + o[0] * .004, q[1] + o[1] * .004, Y(q, h - .05)), (p[0] + o[0] * .004, p[1] + o[1] * .004, Y(p, h - .05))], dim(col, .8), (o[0], o[1], -.5))
    for i in range(1, n - 1):
        quad(k, [(*q, Y(q, h + .02)) for q in (ring[0], ring[i], ring[i + 1])], top, UP); quad(k, [(*q, Y(q, 0)) for q in (ring[0], ring[i], ring[i + 1])], under, DOWN)


def ringwall(k, r0, r1, col, part='plaster', near=True):
    """A course of a hipped shape: two rings of four corners (u, v, y), one over the other, each side a face or a few."""
    for i in range(4):
        a, b, c, d = (Vector(q) for q in (r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i])); o = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]; n = max(1, round((b - a).length / 1.6)) if near else 1
        for j in range(n): quad(k, [tuple(a.lerp(b, j / n)), tuple(a.lerp(b, (j + 1) / n)), tuple(d.lerp(c, (j + 1) / n)), tuple(d.lerp(c, j / n))], col, o, part)


TW = (-1.0, 1.75, 0.0, 4.5)                                          # (the upper room's foot: u, v)
LEAN = lambda y: .6 * (y - 2.95) / 3.05                              # (how far it leans out over its foot, to every side)
def around(y, more=0.0): o = LEAN(y) + more; return [(TW[0] - o, TW[2] - o, y), (TW[1] + o, TW[2] - o, y), (TW[1] + o, TW[3] + o, y), (TW[0] - o, TW[3] + o, y)]


def tower(near=True):
    k = Kit(); G = (-1.45, 1.75); D1, D2 = 4.5, 7.06; W0, W1 = 1.42, 2.42; F = dict(frame=FRAMEC, fw=.075, glass=GLASSC, depth=.13)
    # the ground floor: its front to the track, its side to the start, a lower room behind
    front = [opening(.12, 2.95, W0, W1, 2, 1, **F)]; side = [opening(.22, 1.75, W0, W1, 1, 1, **F), opening(2.35, 3.75, W0 + .02, W1, 1, 1, **{**F, 'glass': 0xc4c8c6}), opening(4.95, 6.75, 1.35, 2.35, 2, 1, **F)]
    facade(k, (G[1], 0), (G[0], 0), (0, -1), -.3, 2.95, front if near else [], CREAM, yg=0); facade(k, (G[1], 0), (G[1], D1), (1, 0), -.3, 2.95, side[:2] if near else [], CREAM, yg=0)
    facade(k, (G[1] - .02, D1), (G[1] - .02, D2), (1, 0), -.3, 2.95, [{**side[2], 's0': side[2]['s0'] - D1, 's1': side[2]['s1'] - D1}] if near else [], CREAM, yg=0); facade(k, (G[0], D2), (G[1], D2), (0, 1), -.3, 2.95, [], CREAM2, yg=0)
    if near:
        joints(k, (G[1], 0), (G[0], 0), (0, -1), .02, 2.93, (1.55, 3.05), (1.28,), skip=((.12, 2.95, W0, W1),)); joints(k, (G[1], 0), (G[1], D1), (1, 0), .02, 2.93, (1.05, 2.05, 3.05, 4.0), (1.28,), skip=((.22, 1.75, W0, W1), (2.35, 3.75, W0, W1)))
        roof(k, [(G[0] - .1, D1 - .2), (G[1] + .4, D1 - .2), (G[1] + .4, D2 + .4), (G[0] - .1, D2 + .4)], 2.9, .24, fall=(0, 0))
    else:
        for (a, b, o), op in ((((G[1], 0), (G[0], 0), (0, -1)), front), (((G[1], 0), (G[1], D2), (1, 0)), side)):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            for q in op: A, B = [(a[0] + (b[0] - a[0]) * s / L + o[0] * .02, a[1] + (b[1] - a[1]) * s / L + o[1] * .02) for s in (q['s0'], q['s1'])]; quad(k, [(*A, q['y0']), (*B, q['y0']), (*B, q['y1']), (*A, q['y1'])], mixed(FRAMEC, q['glass'], .55), (*o, 0))
        k.box('paint', G[0], G[1] + .4, D1, D2 + .4, 2.9, 3.14, GRAPH)
    # the upper room, leaning out over it: boards, the band of glass between two dark ledges, boards, the roof's deep edge
    Y = (2.95, 4.12, 4.2, 5.3, 5.38, 6.0); A = [around(y) for y in Y]; tint = lambda u, v, y: dim(CREAM, 1.0 - .1 * max(0, (y - 5.6) / .4))
    ringwall(k, A[0], A[1], CREAM, near=near); ringwall(k, A[4], A[5], tint, near=near); quad(k, A[0], dim(CREAM, .75), DOWN)
    if near:
        for y0, y1, m in ((Y[1], Y[2], .06), (Y[3], Y[4], .05)):
            p, q = around(y0, m), around(y1, m); ringwall(k, p, q, FRAMEC, 'paint', False); inn = around(y1, -.14), around(y0, -.14)
            for i in range(4): j = (i + 1) % 4; quad(k, [q[i], q[j], (*inn[0][j][:2], y1), (*inn[0][i][:2], y1)], dim(FRAMEC, 1.1), UP); quad(k, [p[i], p[j], (*inn[1][j][:2], y0), (*inn[1][i][:2], y0)], dim(FRAMEC, .8), DOWN)
        for i in range(4):                                          # board joints on the leaning faces
            j = (i + 1) % 4; o = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]
            for lo, hi in ((0, 1), (4, 5)):
                for f in (.33, .67):
                    a, b = Vector(A[lo][i]).lerp(Vector(A[lo][j]), f) + Vector(o) * .006, Vector(A[hi][i]).lerp(Vector(A[hi][j]), f) + Vector(o) * .006; d = (Vector(A[lo][j]) - Vector(A[lo][i])).normalized() * .009; quad(k, [tuple(a - d), tuple(a + d), tuple(b + d), tuple(b - d)], dim(CREAM, .7), o)
    BANDS = {0: ((0, .47, 1), (.47, 1.0, 1)), 1: ((0, .335, 1), (.335, .43, 1), (.43, .83, 1), (.83, 1, 1)), 2: ((0, 1, 0),), 3: ((0, .5, 0), (.5, .66, 1), (.66, 1, 1))}       # (side: from, to, glass?)
    lo, hi = around(Y[2]), around(Y[3])
    for i, band in BANDS.items():
        j = (i + 1) % 4; o = Vector([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][i]); at = lambda f, h, inn=0: tuple(Vector(lo[i]).lerp(Vector(lo[j]), f).lerp(Vector(hi[i]).lerp(Vector(hi[j]), f), h) - o * inn)
        for a, b, glass in band:
            if not glass: quad(k, [at(a, 0), at(b, 0), at(b, 1), at(a, 1)], CREAM, tuple(o), 'plaster'); continue
            quad(k, [at(a, 0, .06), at(b, 0, .06), at(b, 1, .06), at(a, 1, .06)], mixed(GLASSC, 0x7f98a8, .3 * (i == 3)), tuple(o), 'glass')
            if near:
                for f in (a, b):
                    w = .1 if f in (0, 1) else .075; k.bar('paint', at(f, 0, .02), at(f, 1, .02), w, w, FRAMEC, skip='az')
                k.bar('paint', at(a, .035, .02), at(b, .035, .02), .07, .07, FRAMEC, skip='az'); k.bar('paint', at(a, .965, .02), at(b, .965, .02), .07, .07, FRAMEC, skip='az')
            elif b < 1: k.bar('paint', at(b, 0, 0), at(b, 1, 0), .09, .09, FRAMEC, skip='az')
    if not near:
        for y0, y1 in ((Y[1], Y[2]), (Y[3], Y[4])): ringwall(k, around(y0, .06), around(y1, .06), FRAMEC, 'paint', False)
    e = around(6.0, .3); R = [(p[0], p[1]) for p in e]
    if near: roof(k, R, 5.98, .28, fall=(0, .035))
    else: k.box('paint', R[0][0], R[1][0], R[0][1], R[2][1], 5.94, 6.24, GRAPH, skip='')
    if near:
        # by its wall, on the low roof of the pit building's link: a post with two small dishes, a whip aerial with its boxes; under its edge a floodlight and a small red and cream siren
        u, v = -2.05, 3.1; k.tube('paint', [(u, v, 3.3), (u, v, 7.05)], .03, GALV, 6)
        for y, t in ((6.85, -.5), (6.45, .6)): dish(k, u, v, y, t, .17)
        w = 4.35; k.tube('paint', [(u, w, 3.3), (u, w, 7.4)], .028, GALV, 6); k.tube('paint', [(u, w, 7.4), (u, w, 8.7)], .014, 0x6a6d74, 4); k.box('paint', u - .1, u + .1, w - .09, w + .09, 5.95, 6.2, 0x8d8f93, skip=''); k.box('paint', u - .05, u + .05, w - .05, w + .05, 7.45, 7.55, RED, skip=''); k.bar('paint', (u, w, 7.35), (u + .1, w - .3, 7.32), .03, .03, GALV); k.box('paint', u - .05, u + .05, w - .1, w + .1, 5.55, 5.65, GALV, skip='')
        for q in (v, w): k.bar('paint', (u, q, 5.35), (-1.45, q, 5.35), .035, .035, GALV, skip='az')
        k.box('paint', -1.78, -1.62, .5, .9, 5.62, 5.86, 0x5c6067, skip=''); k.lathe('paint', -1.72, 1.9, [(.055, 5.55), (.06, 5.7)], 0xd8d2c2, 8); k.lathe('paint', -1.72, 1.9, [(.06, 5.7), (.05, 5.84)], RED, 8); k.box('paint', 1.95, 2.2, .35, .6, 5.62, 5.86, 0x5c6067, skip='')
        k.tube('paint', [(G[1] + .06, D1 - .12, 0), (G[1] + .06, D1 - .12, 2.9)], .045, 0x6a6f78, 6)
        creeper(k, [(1.76, 4.3, .5, .02, .35, .6, (1, 0)), (1.76, 4.2, 1.3, .02, .3, .7, (1, 0)), (1.76, 4.3, 2.2, .02, .35, .8, (1, 0)), (1.86, 4.2, 3.3, .05, .5, .5, (1, 0)), (1.95, 4.1, 3.85, .05, .8, .22, (1, 0)), (1.76, 3.3, .8, .02, .8, .35, (1, 0)), (1.76, 2.1, .95, .02, .8, .3, (1, 0)),
                    (1.76, 2.05, 1.9, .02, .16, .6, (1, 0)), (1.82, 2.4, 2.85, .04, 1.2, .1, (1, 0)), (1.84, .5, 2.8, .05, .7, .16, (1, 0)), (1.22, -.03, 2.75, .3, .03, .13, (0, -1)), (1.15, -.02, 1.12, .3, .02, .3, (0, -1)), (.4, -.02, 1.0, .16, .02, .35, (0, -1))], 1150, .13, seed=11)
    else:
        k.bar('paint', (-2.05, 3.1, 3.3), (-2.05, 3.1, 7.05), .06, .06, GALV, skip='az'); k.bar('paint', (-2.05, 4.35, 3.3), (-2.05, 4.35, 8.6), .05, .05, GALV, skip='az')
        for q, o in (([(1.8, 3.7, .2), (1.8, 4.5, .1), (2.05, 4.5, 3.9), (1.85, 3.4, 3.4)], (1, 0, 0)), ([(1.79, .3, .5), (1.79, 3.7, .6), (1.79, 3.7, 1.3), (1.79, .5, 1.25)], (1, 0, 0))): quad(k, q, IVY[0], o)
    return done(k, reach=1.3, strength=.6, rays=20) if near else done(k, reach=1.2, strength=.45, rays=10)


def dish(k, u, v, y, turn, r):
    c, s = math.cos(turn), math.sin(turn); n = 10; P = lambda a, d, q: (u + a * c - d * s, v - (d * c + a * s), y + q); ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]; o = (-s, -c, 0)
    for i in range(n): a, b = ring[i], ring[(i + 1) % n]; quad(k, [P(0, .1, 0), P(a[0], .17, a[1]), P(b[0], .17, b[1])], 0xdedcd6, o); quad(k, [P(0, .095, 0), P(a[0], .165, a[1]), P(b[0], .165, b[1])], 0xb9b9b6, tuple(-x for x in o))
    k.bar('paint', (u, v, y), P(0, .1, 0), .04, .04, GALV)


# the lap's own line, a square of 1 (for the small drawing of it on the pit building)
COURSE = [(.148, .02), (.197, .123), (.247, .226), (.297, .33), (.292, .44), (.265, .49), (.226, .477), (.2, .427), (.119, .347), (.051, .258), (.03, .146), (.018, .035), (-.064, -.045), (-.155, -.113), (-.257, -.165), (-.303, -.196),
          (-.294, -.249), (-.245, -.353), (-.195, -.456), (-.159, -.497), (-.104, -.491), (-.015, -.42), (.021, -.376), (.03, -.32), (.054, -.271), (.147, -.207), (.203, -.107), (.19, -.054)]
PB = dict(tower=6.7, link=.1, pit=-1.6, corner=-6.7, a=(-9.33, 2.8), b=(-9.38, 7.14))      # (its plan along the front, u; the cut corner at the coming drivers' end)


def pitbuilding(near=True):
    k = Kit(); F = dict(frame=FRAMEC, fw=.08, glass=GLASSC, depth=.13); L = PB['tower'] - PB['link']; W0, W1 = 1.42, 2.42
    # the low link beside the tower: a row of windows, a long white board over them with a chequer, the track's name and its line
    ops = [opening(.12, L - .22, W0, W1, 5, 1, **{**F, 'fw': .11})]
    A, B = (PB['tower'], 0), (PB['link'], 0); facade(k, A, B, (0, -1), -.3, 3.55, ops if near else [], CREAM, yg=0)
    if not near: quad(k, [(A[0] - .12, -.02, W0), (B[0] + .23, -.02, W0), (B[0] + .23, -.02, W1), (A[0] - .12, -.02, W1)], mixed(FRAMEC, GLASSC, .6), FRONT, 'glass'); [k.box('paint', A[0] - .12 - (L - .34) * i / 5 - .05, A[0] - .12 - (L - .34) * i / 5 + .05, -.05, -.02, W0, W1, FRAMEC, skip='bts') for i in range(1, 5)]
    if near: joints(k, A, B, (0, -1), .02, 2.6, [L * i / 5 for i in range(1, 5)], (1.28,), skip=[(0, L, W0, W1)])
    bu0, bu1, by0, by1 = PB['tower'] - .1, PB['link'] + .05, 2.68, 3.42; v = -.05; k.box('paint', bu1, bu0, v, 0, by0, by1, 0xe8e6e1, skip='s')
    n, h = 12, (by1 - by0) / 3
    for i in range(n):                                              # (the chequer, paler and paler away from the tower)
        for j in range(3):
            if (i + j) % 2 == 0 or not near and i > 7: continue
            u = bu0 - .02 - i * h * 1.05; quad(k, [(u, v - .006, by0 + j * h), (u - h * 1.05, v - .006, by0 + j * h), (u - h * 1.05, v - .006, by0 + (j + 1) * h), (u, v - .006, by0 + (j + 1) * h)], mixed(0x8d9196, 0xe8e6e1, min(1, i / n * 1.05)), FRONT)
    if near:
        T, th = 'BIKERNIEKU TRASE', .24; letters(k, T, lambda x, y: (4.5 - x, v - .008, 2.94 + y), th, INK, FRONT); P = [(.75 - a * 1.02, 3.06 - b * 1.02) for b, a in COURSE]; m = len(P)
        for i in range(m):
            a, b = Vector(P[i]), Vector(P[(i + 1) % m]); d = (b - a).normalized(); s = Vector((-d[1], d[0])) * .019; quad(k, [(*(a - s - d * .01)[:1], v - .008, (a - s)[1]), ((b - s + d * .01)[0], v - .008, (b - s)[1]), ((b + s + d * .01)[0], v - .008, (b + s)[1]), ((a + s - d * .01)[0], v - .008, (a + s)[1])], RED if i < 11 else INK, FRONT)
    else: quad(k, [(4.5, v - .008, 2.94), (1.44, v - .008, 2.94), (1.44, v - .008, 3.18), (4.5, v - .008, 3.18)], 0x8a8a8c, FRONT)
    # its end to the passage: a dark window and a door
    E = (PB['link'], 0), (PB['link'], 7.06); eo = [opening(.35, 1.75, W0, W1, 1, 1, **F), opening(2.25, 3.2, 0, 2.15, 1, 1, **{**F, 'panel': .45, 'door': 0x6a6f78})]
    facade(k, *E, (-1, 0), -.3, 3.55, eo if near else [], CREAM, yg=0); quad(k, [(PB['tower'], 7.06, -.3), (PB['link'], 7.06, -.3), (PB['link'], 7.06, 3.55), (PB['tower'], 7.06, 3.55)], CREAM2, BACK, 'plaster')
    ring = [(PB['tower'] + .25, -.5), (PB['link'] - .35, -.5), (PB['link'] - .35, 7.4), (PB['tower'] + .25, 7.4)]
    if near: roof(k, ring, 3.5, .27, fall=(0, .02))
    else: k.box('paint', ring[1][0], ring[0][0], -.5, 7.4, 3.46, 3.76, GRAPH, skip='')
    # the high room at the coming drivers' end: boards to 3.2 m, a band of glass round three of its faces, the roof far over the passage
    face = [((PB['pit'], 0), (PB['corner'], 0)), ((PB['corner'], 0), PB['a']), (PB['a'], PB['b'])]; H0, H1, HT = 3.28, 4.3, 5.24
    for i, (a, b) in enumerate(face):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); o = o if o[0] * ((a[0] + b[0]) / 2 + 4.5) + o[1] * ((a[1] + b[1]) / 2 - 3.5) > 0 else (-o[0], -o[1]); m = (3, 2, 2)[i]
        s0, s1 = (.22 if i == 0 else .1), (l - .1 if i < 2 else l - .55); band = opening(s0, s1, H0, H1, m, 1, **F); doors = [opening(.55, 1.45, 0, 2.05, 1, 1, **{**F, 'frame': 0xdad8d2, 'panel': .999, 'door': 0xe1dfd9}), opening(1.75, 2.65, 0, 2.05, 1, 1, **{**F, 'frame': 0xdad8d2, 'panel': .999, 'door': 0xe1dfd9})] if i == 1 else []
        facade(k, a, b, o, -.3, HT, [band, *doors] if near else [], CREAM, yg=0)
        if near: joints(k, a, b, o, .02, HT, [l * j / (m + 1) for j in range(1, m + 1)], (2.2,), skip=[(s0, s1, H0, H1), *[(d['s0'], d['s1'], 0, 2.05) for d in doors]])
        else:
            P = lambda s, e: (a[0] + (b[0] - a[0]) * s / l + o[0] * e, a[1] + (b[1] - a[1]) * s / l + o[1] * e); quad(k, [(*P(s0, .02), H0), (*P(s1, .02), H0), (*P(s1, .02), H1), (*P(s0, .02), H1)], mixed(FRAMEC, GLASSC, .65), (*o, 0), 'glass')
            for d in ((.55, 1.45), (1.75, 2.65)) if i == 1 else (): quad(k, [(*P(d[0], .02), 0), (*P(d[1], .02), 0), (*P(d[1], .02), 2.05), (*P(d[0], .02), 2.05)], 0xe1dfd9, (*o, 0))
            for j in range(1, m): s = s0 + (s1 - s0) * j / m; k.bar('paint', (*P(s, .03), H0), (*P(s, .03), H1), .09, .09, FRAMEC, skip='az')
    quad(k, [(*PB['b'], -.3), (PB['pit'], 7.12, -.3), (PB['pit'], 7.12, HT), (*PB['b'], HT)], CREAM2, BACK, 'plaster')
    pw = [opening(.5, 1.9, H0, H1, 1, 1, **F), opening(2.3, 3.2, 0, 2.1, 1, 1, **{**F, 'panel': .999, 'door': 0x6a6f78})]; facade(k, (PB['pit'], 0), (PB['pit'], 7.1), (1, 0), -.3, HT, pw if near else [], CREAM, yg=0)
    if not near: quad(k, [(PB['pit'], .25, 0), (PB['link'], .25, 0), (PB['link'], .25, 3.3), (PB['pit'], .25, 3.3)], 0x4c4f58, FRONT); [k.bar('paint', (u, .12, 0), (u, .12, HT), .14, .14, FRAMEC, skip='az') for u in (PB['pit'] + .16, PB['link'] - .16)]
    if near:                                                        # the passage: its floor, dark posts that carry the roof, a wall far in, a sign by it
        for u in (PB['pit'] + .16, PB['link'] - .16):
            for v0 in (.12, 2.6): k.box('paint', u - .07, u + .07, v0 - .07, v0 + .07, 0, HT, FRAMEC, skip='bt')
        k.box('paint', PB['pit'], PB['link'], .06, .2, 3.05, 3.2, FRAMEC, skip='we'); k.box('concrete', PB['pit'], PB['link'], -.1, 7.0, -.2, .05, CONC2, skip='bwe'); facade(k, (PB['link'], 4.6), (PB['pit'], 4.6), (0, -1), 0, 3.4, [opening(.4, 1.3, 0.05, 2.1, 1, 1, **{**F, 'panel': .3, 'door': FRAMEC})], CREAM2, yg=0)
        k.box('paint', -2.6, -2.05, -.03, 0, 1.5, 1.66, 0xdfe0de, skip='s'); k.box('paint', -4.3, -4.18, -.14, 0, 2.62, 2.72, 0x53575f, skip=''); k.lathe('paint', -8.7, 1.1, [(.27, 0), (.31, .95), (.32, 1.0)], 0x4e78a8, 10); k.tube('paint', [(PB['corner'] + .15, -.07, 0), (PB['corner'] + .15, -.07, HT)], .045, 0x6a6f78, 6)
    ring = [(PB['link'] + .55, -.5), (PB['corner'] - .3, -.5), (-9.93, 2.62), (-9.98, 7.5), (PB['link'] + .55, 7.5)]
    roof(k, ring, HT - .02, .28, fall=(0, .045))
    return done(k, reach=1.3, strength=.6, rays=20) if near else done(k, reach=1.2, strength=.45, rays=10)


# ---------------------------------------------------------------- the red and white mast
MASTY = (0.35, 7.5, 12.5, 17.5, 22.5, 27.5, 30.0); MASTC = (MASTRED, MASTWHITE, MASTRED, MASTWHITE, MASTRED, MASTRED); TOP = 30.0
MC, MH = 1.45, 1.17                                                 # (its middle behind the front's foot, half its width between the legs' middles: the same from foot to head)


def mast(near=True):
    """The laser flight's: 2.5 m square from foot to head, a plate every 5 m from 7.5 m on, the platform 30 m up, its aerials to 36 m."""
    k = Kit(); C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); at = lambda c, y, e=0: (c[0] * (MH + e), MC + c[1] * (MH + e), y)
    for n in range(6):
        y0, y1, col = MASTY[n], MASTY[n + 1], MASTC[n]; ym = (y0 + y1) / 2
        for i in range(4):
            a, b = C[i], C[(i + 1) % 4]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
            if near:                                                # legs, and on each side a rhomb of thick tubes: plate's middle, both legs half way, the next plate's middle
                k.tube('paint', [at(a, y0), at(a, y1)], .088, col, 6); mid = lambda y: tuple((p + q) / 2 for p, q in zip(at(a, y), at(b, y)))
                for e in (a, b): k.bar('paint', mid(y0 + .06), at(e, ym), .085, .085, dim(col, .97), skip='az'); k.bar('paint', at(e, ym), mid(y1 - .06), .085, .085, dim(col, .97), skip='az')
            else:
                p, q = at(a, y0), at(a, y1); s = Vector((-a[1], a[0], 0)).normalized() * .125; quad(k, [tuple(Vector(p) - s), tuple(Vector(p) + s), tuple(Vector(q) + s), tuple(Vector(q) - s)], col, (a[0], a[1], 0)); mid = tuple((c + d) / 2 for c, d in zip(at(a, y0), at(b, y0))); top = (mid[0], mid[1], y1); d = Vector((0, 0, .19))
                for A, B, g in ((Vector(mid), Vector(at(a, ym)), 1), (Vector(mid), Vector(at(b, ym)), 1), (Vector(top), Vector(at(a, ym)), -1), (Vector(top), Vector(at(b, ym)), -1)): quad(k, [tuple(A - d * g * .4), tuple(A + d * g), tuple(B)], col, o) if n < 5 else None
        if n:
            h = MH + .14; c2 = (0x955350, 0xd9d3c4, 0x955350, 0xd9d3c4, 0x955350)[n - 1]
            if near: k.box('paint', -h, h, MC - h, MC + h, y0 - .04, y0 + .04, c2, skip='b'); quad(k, [(-h, MC - h, y0 - .04), (h, MC - h, y0 - .04), (h, MC + h, y0 - .04), (-h, MC + h, y0 - .04)], 0xf0e6d6 if n % 2 == 0 else 0xa95f58, DOWN)
            else: quad(k, [(-h, MC - h, y0), (h, MC - h, y0), (h, MC + h, y0), (-h, MC + h, y0)], 0xf0e6d6 if n % 2 == 0 else 0xa95f58, DOWN); quad(k, [(-h, MC - h - .01, y0 - .06), (h, MC - h - .01, y0 - .06), (h, MC - h - .01, y0 + .06), (-h, MC - h - .01, y0 + .06)], c2, FRONT)
    # the platform: a plate of 3.6 m, under it red sheets that lean out from the legs to its edge, a pole out over each corner
    HU, HV, m = 1.8, 1.8, MC; E = lambda c, y, e=0: (c[0] * (HU + e), m + c[1] * (HV + e), y)
    k.box('paint', -HU, HU, m - HV, m + HV, TOP - .06, TOP + .06, MASTRED, skip='b')
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]; o = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -1.3)); quad(k, [at(a, TOP - .95, .1), at(b, TOP - .95, .1), E(b, TOP - .06), E(a, TOP - .06)], 0xa95f58, tuple(o))
    if not near:
        for u in (-.3, .3): k.box('paint', u - .15, u + .15, m - .18, m + .18, 33.6, 36.2, 0xd8d8d4, skip='tb')
        k.box('paint', -.35, .35, m - .3, m + .3, 30.8, 33.0, 0x8b8f94, skip='tb'); k.box('paint', -HU, HU, m - HV, m - HV + .05, 31.0, 31.1, MASTRED, skip='bsw'); quad(k, [(MH + .1, .1, .4), (MH + .4, .1, .4), (MH + .4, .1, 29.6), (MH + .1, .1, 29.6)], 0x4a4d56, FRONT)
        return done(k, reach=1.5, strength=.3, rays=8)
    for c in C: x, z, _ = at(c, 0); k.box('concrete', x - .4, x + .4, z - .4, z + .4, -.4, .35, CONC2); k.box('paint', x - .18, x + .18, z - .18, z + .18, .35, .39, MASTRED)
    for i in range(4):                                              # its rail, a pole that reaches out over each corner
        a, b = C[i], C[(i + 1) % 4]
        for y in (TOP + .55, TOP + 1.1): rod(k, E(a, y), E(b, y), .02, MASTRED, 4)
        for f in (0, .33, .67): q = tuple(p + (r - p) * f for p, r in zip(E(a, 0), E(b, 0))); rod(k, (*q[:2], TOP), (*q[:2], TOP + 1.1), .02, MASTRED, 4)
        k.tube('paint', [E(a, TOP + .1, -.4), E(a, TOP + .4, .7)], .035, dim(MASTRED, .9), 5)
    # the aerials: a pole with four tall white panels, below them boxes and drums in a dark cage of brackets; more hang under the platform
    k.tube('paint', [(0, m, TOP), (0, m, 35.6)], .08, 0xbfc1c2, 7)
    for i in range(4):
        t = math.pi / 2 * i + .35; c, s = math.cos(t), math.sin(t); x, z = c * .46, m + s * .46; k.bar('paint', (x, z, 33.5 + .1 * i), (x, z, 35.9 + .1 * i), .28, .15, 0xe3e3df); [k.bar('paint', (0, m, y), (x, z, y), .045, .045, GALV) for y in (34.0, 35.3)]
        for y, r, g in ((31.3, .55, .45), (32.2, .5, .5)): x, z = math.cos(t + .7) * r, m + math.sin(t + .7) * r; k.box('paint', x - .17, x + .17, z - .13, z + .13, y, y + g, 0xb4b6b5 if (i + int(y)) % 2 else 0x5c6068, skip=''); k.bar('paint', (0, m, y + .2), (x, z, y + .2), .045, .045, GALV)
        k.tube('paint', [(x * .5, m + (z - m) * .5, 33.4), (x * 1.1, m + (z - m) * 1.1, 32.9), (x * .6, m + (z - m) * .6, 32.4)], .025, 0x44474e, 4)
    L = MH + .28
    for x, z, y0, y1, w, col in ((-L, m - L, 27.8, 30.2, .32, 0xe3e3df), (-L + .3, m - L - .1, 24.6, 26.9, .26, 0xc9cac8), (-L, m + .9, 28.4, 29.3, .4, 0x5c6068), (-L, m + 1.35, 27.6, 28.5, .4, 0x8b8f94), (L, m + .8, 27.6, 29.6, .28, 0xdedfdb), (L, m - 1.2, 28.0, 28.4, .34, 0xd3d4d1),
                                 (.2, m - L, 23.2, 24.0, .36, 0xd3d4d1), (-L - .1, m + L, 13.9, 14.6, .28, 0xe0e0dc)):
        k.box('paint', x - w / 2, x + w / 2, z - .09, z + .09, y0, y1, col, skip=''); k.bar('paint', (x, z, (y0 + y1) / 2), (x * .8, m + (z - m) * .8, (y0 + y1) / 2), .045, .045, GALV)
    dish(k, .55, m - 1.0, 28.75, 0, .3); dish(k, 1.5, m + .2, 26.2, -1.2, .28)
    # beside the leg nearest the track a black ladder thick with cables from the ground to the platform, a grey ladder up the inside
    x, z = MH + .27, m - MH - .12
    for d in (-.15, .15): k.bar('paint', (x + d, z, .1), (x + d, z, 29.7), .045, .06, 0x3b3d45, skip='az')
    for i in range(37): k.bar('paint', (x - .15, z, .5 + i * .8), (x + .15, z, .5 + i * .8), .03, .03, 0x3b3d45, skip='az')
    for d in (-.09, -.03, .03, .09): k.tube('paint', [(x + d, z - .04, .2), (x + d * .8, z - .04, 15), (x + d, z - .04, 29.6)], .026, 0x2f3138, 4)
    for y in MASTY[1:6]: k.bar('paint', (x, z, y), (MH, m - MH, y), .05, .05, STEEL)
    for d in (-.2, .2): k.bar('paint', (d - .3, m + .55, .3), (d - .3, m + .55, TOP), .045, .03, 0xa9aaa8, skip='az')
    for i in range(62): rod(k, (-.5, m + .55, .6 + i * .47), (-.1, m + .55, .6 + i * .47), .013, 0xa9aaa8)
    return done(k, reach=1.2, strength=.5, rays=14)


# ---------------------------------------------------------------- by the wall under the mast
def kiosk(near=True):
    """The dark cabin with its white glazed front, the pale edge of its roof running on over a blank board of coloured rows."""
    k = Kit(); D, H, U0, U1 = 3.1, 2.8, -2.2, 3.2; BODY = 0x5f6775; W = dict(frame=0xe6e5e0, fw=.075, glass=GLASSC, depth=.09)
    ops = [opening(.3, 4.2, .12, 2.18, 1, 1, **{**W, 'fw': .0, 'frame': 0xe6e5e0})]
    def clad(a, b, o, op=()):
        facade(k, a, b, o, -.2, H, list(op) if near else [], BODY, yg=0)
        if near: joints(k, a, b, o, 0, H, (), [y for y in (.22, .44, .66, .88, 1.1, 1.32, 1.54, 1.76, 1.98, 2.2, 2.42, 2.64) if not op or y > 2.2], col=dim(BODY, .74))
    clad((U1, 0), (U0, 0), (0, -1), ops); clad((U0, D), (U0, 0), (-1, 0)); clad((U1, 0), (U1, D), (1, 0)); quad(k, [(U0, D, 0), (U1, D, 0), (U1, D, H), (U0, D, H)], dim(BODY, .9), BACK, 'plaster')
    a0, a1 = U1 - .3, U1 - 4.2
    if near:                                                        # four leaves of glass in white frames, blinds half down behind them, a rail across
        for i in range(4):
            p, q = a0 + (a1 - a0) * i / 4, a0 + (a1 - a0) * (i + 1) / 4; f = 0xe6e5e0
            k.box('paint', p - .08, p, .02, .1, .12, 2.18, f, skip='b'); k.box('paint', q, q + .08, .02, .1, .12, 2.18, f, skip='b'); k.box('paint', q + .08, p - .08, .02, .1, 2.08, 2.18, f, skip='we'); k.box('paint', q + .08, p - .08, .02, .1, .12, .3, f, skip='we'); quad(k, [(p - .08, .084, 2.08), (q + .08, .084, 2.08), (q + .08, .084, 2.08 - (.5, .2, .9, .35)[i]), (p - .08, .084, 2.08 - (.5, .2, .9, .35)[i])], 0xc9c6bb, FRONT)
            k.box('paint', q + .1, q + .13, -.03, .02, .95, 1.25, 0x8b9097, skip='')
    else:
        for i in range(4): p, q = a0 + (a1 - a0) * i / 4, a0 + (a1 - a0) * (i + 1) / 4; quad(k, [(p, -.01, .12), (q, -.01, .12), (q, -.01, 2.18), (p, -.01, 2.18)], 0xe6e5e0, FRONT); quad(k, [(p - .1, -.02, .3), (q + .1, -.02, .3), (q + .1, -.02, 2.08), (p - .1, -.02, 2.08)], GLASSC, FRONT, 'glass')
    b0, b1 = U0 + 1.24, U0 - .04; k.box('paint', b1, b0, -.1, -.05, .6, 2.7, WHITEW, skip='')              # the white board of rows, its firms' names left out
    if near:
        for i, c in enumerate((0xb0484a, 0xd9d8d3, 0xd9d8d3, 0xb0484a, 0xd9d8d3, 0xcfd3d6, 0xd9d8d3)): y = 2.64 - i * .285; quad(k, [(b0 - .1, -.105, y), (b1 + .1, -.105, y), (b1 + .1, -.105, y - .24), (b0 - .1, -.105, y - .24)], mixed(c, WHITEW, .25 if c == 0xb0484a else 0), FRONT); quad(k, [(b0 - .34, -.108, y - .08), (b1 + .34, -.108, y - .08), (b1 + .34, -.108, y - .16), (b0 - .34, -.108, y - .16)], WHITEW if c == 0xb0484a else 0xa9adb3, FRONT)
        for u in (b1 + .1, b0 - .1): k.box('paint', u - .03, u + .03, -.05, .01, 0, 2.7, GALV, skip='bt')
    if not near: [quad(k, [(b0 - .1, -.11, y), (b1 + .1, -.11, y), (b1 + .1, -.11, y - h), (b0 - .1, -.11, y - h)], c, FRONT) for y, h, c in ((2.64, .24, 0xb96a6a), (2.32, .4, 0xcfcfcd), (1.785, .24, 0xb96a6a), (1.47, .75, 0xcfcfcd))]
    k.box('paint', U0 - .05, U1 + .2, -.22, D + .2, H, H + .06, 0x8b8f96, skip=''); k.box('paint', U0 - .05, U1 + .24, -.26, -.21, H - .02, H + .1, 0xe0ddd2, skip='')
    if near: k.box('paint', -.3, .5, 1.0, 1.6, H + .06, H + .5, 0xc3c4c1, skip='')
    return done(k, reach=.9, strength=.6, rays=20) if near else done(k, reach=.9, strength=.45, rays=8)


def slats(near=True):
    """The slatted box that carries the cabin's front on toward the coming drivers: 2.6 m of thin grey boards on end, its short end boarded too, a pale thin roof edge over it."""
    k = Kit(); L, D, H = 2.6, .72, 2.66; rnd = random.Random(5); C = 0xb9b4aa; h = L / 2
    for a, b, o, n in (((h, 0), (-h, 0), (0, -1, 0), 36 if near else 5), ((-h, 0), (-h, D), (-1, 0, 0), 10 if near else 1)):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); w = l / n; at = lambda x, e: (a[0] + (b[0] - a[0]) * x / l + o[0] * e, a[1] + (b[1] - a[1]) * x / l + o[1] * e); g = w * .24 if near else 0
        for i in range(n):
            c = dim(C, rnd.uniform(.84, 1.12) if near else 1); y0, y1 = .1 + rnd.uniform(-.02, .02), H - .05; p, q = at(i * w + g / 2, 0), at((i + 1) * w - g / 2, 0); quad(k, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], lambda u, v, y: dim(c, (.8 if near else .6) + .2 * min(1, y / .8)), o, 'wood' if near else 'paint')
            if near: r = at((i + 1) * w - g / 2, -.02); t = at(i * w + g / 2, -.02); quad(k, [(*q, y0), (*r, y0), (*r, y1), (*q, y1)], dim(c, .7), (b[0] - a[0], b[1] - a[1], 0), 'wood'); quad(k, [(*p, y0), (*t, y0), (*t, y1), (*p, y1)], dim(c, .7), (a[0] - b[0], a[1] - b[1], 0), 'wood')
        if near:                                                    # what is behind the boards is dark, rails across the gaps
            p, q = at(0, -.1), at(l, -.1); quad(k, [(*p, .05), (*q, .05), (*q, H), (*p, H)], 0x7d7a73, o)
            for y in (.45, 1.3, 2.15): p, q = at(0, -.05), at(l, -.05); k.bar('wood', (*p, y), (*q, y), .07, .05, dim(C, .75), skip='az')
    quad(k, [(-h, D, .05), (h, D, .05), (h, D, H), (-h, D, H)], dim(C, .7), BACK, 'wood')
    k.box('paint', -h - .08, h, -.16, D + .06, H, H + .05, 0x8b8f96, skip='e'); k.box('paint', -h - .1, h, -.2, -.15, H - .02, H + .08, 0xe0ddd2, skip='e' if near else 'es'); k.box('paint', -h - .12, -h - .08, -.2, D + .06, H - .02, H + .08, 0xe0ddd2, skip='e')
    return done(k, reach=.6, strength=.6, rays=18) if near else done(k, reach=.8, strength=.4, rays=8)


def shed(near=True):
    """A brown-grey cabin with one white window, the laser flight's 6.2 by 3.05 m; its boards and openings are made up."""
    k = Kit(); C = 0x958a7d; W, D, H = 3.0, 2.95, 2.5; w = [opening(2.3, 3.7, 1.0, 1.95, 2, 1, frame=0xe6e5e0, fw=.07, glass=GLASSC, depth=.08, sill=0xd9d8d3)]
    for a, b, o, op in (((W, 0), (-W, 0), (0, -1), w), ((-W, D), (-W, 0), (-1, 0), []), ((W, 0), (W, D), (1, 0), [opening(.5, 1.4, 0, 2.05, 1, 1, frame=0xd4d2cb, fw=.06, panel=.999, door=0xc8c5bc, depth=.06)]), ((-W, D), (W, D), (0, 1), [])):
        facade(k, a, b, o, -.2, H, op if near else [], C, yg=0); L = math.hypot(b[0] - a[0], b[1] - a[1])
        if near: joints(k, a, b, o, 0, H, [L * i / round(L / .28) for i in range(1, round(L / .28))], (), col=dim(C, .76), skip=[(q['s0'], q['s1'], q['y0'], q['y1']) for q in op])
    if not near: quad(k, [(.7, -.02, 1.0), (-.7, -.02, 1.0), (-.7, -.02, 1.95), (.7, -.02, 1.95)], 0xe6e5e0, FRONT); quad(k, [(.6, -.03, 1.1), (-.6, -.03, 1.1), (-.6, -.03, 1.85), (.6, -.03, 1.85)], GLASSC, FRONT, 'glass')
    if near: roof(k, [(-W - .15, -.2), (W + .15, -.2), (W + .15, D + .15), (-W - .15, D + .15)], H - .02, .14, col=0x7d8087, fall=(0, .04))
    else: k.box('paint', -W - .15, W + .15, -.2, D + .15, H - .05, H + .1, 0x7d8087, skip='')
    return done(k, reach=.9, strength=.6, rays=18) if near else done(k, reach=.9, strength=.4, rays=8)


def container(near=True):
    """The white box of sheets at the mast's foot, the laser flight's 5.3 by 2.55 m and 3.3 m high, two louvres high up in the end that looks at a coming driver."""
    k = Kit(); W, D, H = 2.65, 2.55, 3.2; C = 0xdcdbd5; k.box('concrete', -W - .1, W + .1, -.1, D + .1, -.3, .22, CONC2); rnd = random.Random(2)
    k.box('paint', -W, W, 0, D, .22, H, lambda u, v, y: dim(C, .84 + .16 * min(1, y / 1.1)), skip='b'); k.box('paint', -W - .05, W + .05, -.05, D + .05, H, H + .1, 0xe6e5e0, skip='')
    X = lambda v, e, y: (-W - e, v, y); G = ((.45, 1.35), (1.6, 1.85))  # (the louvres: from, to along that end; a point so far out of it)
    if not near: [quad(k, [X(a, .01, 2.6), X(b, .01, 2.6), X(b, .01, 2.84), X(a, .01, 2.84)], 0x8d9397, (-1, 0, 0)) for a, b in G]; return done(k, reach=.8, strength=.4, rays=8)
    for i in range(1, 14): u = -W + 2 * W * i / 14; [k.box('paint', u - .009, u + .009, *z, .24, H - .02, dim(C, .8), skip='sbt') for z in ((-.006, 0), (D, D + .006))]
    for i in range(1, 7): v = D * i / 7; [k.box('paint', a, a + .006, v - .009, v + .009, .24, H - .02, dim(C, .8), skip='bt') for a in (-W - .006, W)]
    for u in (-W - .02, W - .05):
        for v in (-.025, D - .05): k.box('paint', u, u + .07, v, v + .075, .22, H, dim(C, .93), skip='bt')
    for a, b in G:
        k.box('paint', -W - .03, -W, a - .04, b + .04, 2.54, 2.9, 0xb6bab9, skip='e')
        for i in range(4): y = 2.58 + i * .07; quad(k, [X(a, .035, y), X(b, .035, y), X(b, .07, y + .01), X(a, .07, y + .01)], 0x7f868b, UP); quad(k, [X(a, .07, y + .01), X(b, .07, y + .01), X(b, .034, y + .06), X(a, .034, y + .06)], 0x8d9397, (-1, 0, 0))
    k.box('paint', W, W + .03, .8, 1.75, .3, 2.35, 0xcfcfc9, skip='w'); k.box('paint', W + .03, W + .07, 1.6, 1.65, 1.2, 1.4, STEEL, skip='w'); k.box('paint', 1.5, 2.1, -.28, 0, .7, 1.35, 0xc9c9c3, skip='s')
    for i in range(12): x = rnd.uniform(-2.5, 2.4); y = rnd.uniform(.6, 3.0); l = rnd.uniform(.2, .6); quad(k, [(x, -.008, y), (x + .02, -.008, y), (x + .03, -.008, y - l), (x, -.008, y - l * .9)], mixed(C, 0x9a8a78, .4), FRONT)
    for i in range(6): v = rnd.uniform(.1, 2.4); y = rnd.uniform(.8, 2.5); l = rnd.uniform(.2, .6); quad(k, [X(v, .008, y), X(v + .02, .008, y), X(v + .03, .008, y - l), X(v, .008, y - l * .9)], mixed(C, 0x9a8a78, .4), (-1, 0, 0))
    return done(k, reach=.7, strength=.55, rays=18)


def mastcabs(near=True):
    """The electric cabinets by the mast: a tall grey one, a smaller one, a slim white one, a pipe frame over them that carries their cables across to it."""
    k = Kit(); k.box('concrete', -1.35, 1.35, -.1, 1.0, -.2, .15, CONC2)
    for u, w, d, h, c in ((.85, .42, .85, 2.35, 0xc3c7c8), (-.25, .36, .6, 2.05, 0xcfd1cf), (-1.0, .18, .4, 1.95, 0xe2e1dc)):
        k.box('paint', u - w, u + w, 0, d, .15, h, lambda uu, v, y: dim(c, .85 + .15 * min(1, y / .6)), skip='b'); k.box('paint', u - w - .03, u + w + .03, -.04, d + .03, h, h + .05, dim(c, 1.04), skip='' if near else 'bs')
        if near: k.box('paint', u + w * .6, u + w * .6 + .035, -.025, 0, 1.1, 1.28, 0x6f747a, skip='s'); k.box('paint', u - .006, u + .006, -.004, 0, .2, h - .06, 0x8f9498, skip='sb') if w > .4 else None; [quad(k, [(u - w + .08, -.005, .35 + i * .045), (u + w - .14, -.005, .35 + i * .045), (u + w - .14, -.005, .365 + i * .045), (u - w + .08, -.005, .365 + i * .045)], 0x8d9296, FRONT) for i in range(6)] if w > .3 else None
    for u in (.3, -.72): k.bar('paint', (u, -.12, 0), (u, -.12, 2.55), .05, .05, GALV, skip='' if near else 'az')
    k.bar('paint', (.95, -.12, 2.55), (-1.3, -.12, 2.55), .06, .08, 0xd9d9d3)
    if near:
        for v in (.2, .42): k.bar('paint', (-1.2, v, 2.5), (-1.2, v + 1.6, 2.5), .03, .05, GALV, skip='az')
        for i in range(7): k.bar('paint', (-1.2, .2, 2.5 - 2.4 * i / 7), (-1.2, .42, 2.5 - 2.4 * i / 7), .02, .02, GALV, skip='az')
        for v in (.2, .42): k.bar('paint', (-1.2, v, .1), (-1.2, v, 2.5), .03, .03, GALV, skip='az')
        for d in (0, .05): k.tube('paint', [(-.25 + d, .3, 2.1), (-.3 + d, .1, 2.45), (-.9, .25 + d, 2.52), (-1.2, .5 + d, 2.54), (-1.2, 1.7 + d, 2.54)], .018, 0x3b3d45, 4)
    return done(k, reach=.6, strength=.55, rays=16) if near else done(k, reach=.5, strength=.4, rays=8)


def cabinets(near=True):
    """Two white electric cabinets side by side."""
    k = Kit(); k.box('concrete', -.85, .85, -.05, .55, -.15, .1, CONC2)
    for u, w, h in ((-.4, .38, 1.35), (.42, .36, 1.2)):
        k.box('paint', u - w, u + w, 0, .45, .1, h, lambda uu, v, y: dim(0xd9d9d3, .85 + .15 * min(1, y / .5)), skip='b'); k.box('paint', u - w - .03, u + w + .03, -.04, .48, h, h + .06, 0xe6e6e1, skip='' if near else 'bs')
        if near: k.box('paint', u - .008, u + .008, -.004, 0, .16, h - .05, 0x8f9498, skip='sb'); k.box('paint', u + .05, u + .09, -.025, 0, .7, .85, 0x6f747a, skip='s'); [quad(k, [(u - w + .08, -.005, .25 + i * .04), (u - .06, -.005, .25 + i * .04), (u - .06, -.005, .265 + i * .04), (u - w + .08, -.005, .265 + i * .04)], 0x9ca0a2, FRONT) for i in range(5)]; quad(k, [(u - .28, -.006, h - .32), (u - .12, -.006, h - .32), (u - .2, -.006, h - .18)], YELLOW, FRONT)
    return done(k, reach=.5, strength=.55, rays=16) if near else done(k, reach=.5, strength=.4, rays=8)


# ---------------------------------------------------------------- the long roof over the pit wall
def canopy(near=True):
    """The long roof over the pit wall, the laser flight's 26.4 by 6.15 m and 2.7 m high, falling from both edges to a gutter: a pale blue edge, a cream underside of
    boards with strip lamps, slim posts, dark cloth hung behind half of it, a brown hut."""
    k = Kit(); L, D, G = 26.4, 6.15, 3.7; h = L / 2; EDGE = 0xa4c3d6; n = 10 if near else 1; us = [-h + 1.2 + i * (L - 2.4) / 5 for i in range(6)]; T = .2
    Y = lambda v: 2.66 - .19 * v / G if v < G else 2.47 + .12 * (v - G) / (D - G); VS = (1.25, 4.95); up = lambda v: Y(v) + T
    for i in range(n):
        a, b = -h + L * i / n, -h + L * (i + 1) / n
        quad(k, [(a, 0, Y(0)), (b, 0, Y(0)), (b, 0, up(0)), (a, 0, up(0))], EDGE, FRONT); quad(k, [(a, D, Y(D)), (b, D, Y(D)), (b, D, up(D)), (a, D, up(D))], dim(EDGE, .9), BACK)
        for p, q in ((0, G), (G, D)): quad(k, [(a, p, up(p)), (b, p, up(p)), (b, q, up(q)), (a, q, up(q))], lambda u, v, y: dim(0x9b9c98, .84 + .16 * min(1, abs(v - G) / 1.2)), UP); quad(k, [(a, p, Y(p)), (b, p, Y(p)), (b, q, Y(q)), (a, q, Y(q))], dim(0xf2e8d2, 1 - .05 * (i % 2)), DOWN)
    for s in (-1, 1): [quad(k, [(s * h, p, Y(p)), (s * h, q, Y(q)), (s * h, q, up(q)), (s * h, p, up(p))], EDGE, (s, 0, 0)) for p, q in ((0, G), (G, D))]
    if near:
        k.box('paint', -h, h, -.03, 0, up(0) - .04, up(0) + .02, 0xd3dfe6, skip='s'); k.box('paint', -h, h, 0, .1, Y(0) - .04, Y(0), dim(EDGE, .8), skip='tsw')
        for v in VS: k.box('paint', -h + .1, h - .1, v - .07, v + .07, Y(v) - .2, Y(v) + .02, 0xcfc6b2, skip='t')
        for i in range(1, 22): u = -h + L * i / 22; [quad(k, [(u - .008, p, Y(p) - .004), (u + .008, p, Y(p) - .004), (u + .008, q, Y(q) - .004), (u - .008, q, Y(q) - .004)], 0xb5ab96, DOWN) for p, q in ((.12, G), (G, D))]
        for i in range(8): u = -h + 2.0 + i * 3.2; k.box('paint', u - .65, u + .65, 2.72, 2.86, Y(2.8) - .1, Y(2.8) - .01, 0xdad8cd, skip='t')
        for u in us:
            for v in VS: y = Y(v) - .2; k.box('concrete', u - .1, u + .1, v - .1, v + .1, -.2, y, 0xb9bbba, skip='bt'); k.box('concrete', u - .16, u + .16, v - .16, v + .16, -.2, .08, CONC2); k.box('paint', u - .13, u + .13, v - .13, v + .13, y - .06, y, 0x7f8385, skip='t')
            k.bar('paint', (u, 1.35, Y(1.3) - .5), (u, 2.1, Y(2.1) - .01), .06, .06, 0x7f8385, skip='az')
        k.box('concrete', -h, h, .3, D, -.25, .04, CONC2, skip='b'); k.tube('paint', [(h - .6, G, .1), (h - .6, G, Y(G))], .045, GALV, 6)
        for i in (3, 4):                                            # the dark cloth between the posts at the back, slack at its foot
            a, b = us[i - 1] + (1.5 if i == 3 else .1), us[i] - .1; m = 8; bag = lambda u, y: VS[1] - .06 + .07 * math.sin(u * 2.1) * (1 - y / 2.6) + .03 * math.sin(u * 5.3)
            for j in range(m):
                p, q = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
                for y0, y1 in ((.2, 1.2), (1.2, 2.36)): pts = [(p, bag(p, y0), y0), (q, bag(q, y0), y0), (q, bag(q, y1), y1), (p, bag(p, y1), y1)]; quad(k, pts, dim(0x46525a, 1 + .06 * math.sin(p * 4)), FRONT); quad(k, [(x, v + .01, y) for x, v, y in pts], 0x3c474e, BACK)
    else:
        for u in us: [k.bar('paint', (u, v, 0), (u, v, Y(v)), .2, .2, 0x9a9c9c, skip='az') for v in VS]
        a, b = us[2] + 1.5, us[4] - .1; quad(k, [(a, 4.89, .2), (b, 4.89, .2), (b, 4.89, 2.36), (a, 4.89, 2.36)], 0x46525a, FRONT); quad(k, [(a, 4.91, .2), (b, 4.91, .2), (b, 4.91, 2.36), (a, 4.91, 2.36)], 0x3c474e, BACK)
    a, b = -h + 1.0, -h + 5.0; WB = 0x5d4e45                         # the brown box at the end that comes first, a raw board leaning on it
    k.box('wood', a, b, 1.6, 3.0, .04, 1.9, WB, skip='b')
    if near: k.box('wood', a - .08, b + .05, 1.52, 3.08, 1.9, 1.95, dim(WB, .85), skip='b'); [k.box('wood', a, b, 1.588, 1.6, y - .006, y + .006, dim(WB, .6), skip='sbt') for y in (.45, .85, 1.25, 1.65)]; k.box('paint', a + 1.8, a + 2.7, 1.57, 1.6, 1.68, 1.8, 0xcfcdc4, skip='s'); quad(k, [(b + .04, 1.65, .05), (b + .75, 1.7, .05), (b + .08, 1.7, 1.8), (b + .02, 1.65, 1.8)], 0xc6a37a, (.2, -1, 0), 'wood'); quad(k, [(b + .04, 1.67, .05), (b + .75, 1.72, .05), (b + .08, 1.72, 1.8), (b + .02, 1.67, 1.8)], 0xa98a66, (.2, 1, 0), 'wood')
    return done(k, reach=1.4, strength=.62, rays=22) if near else done(k, reach=1.4, strength=.45, rays=8)


def scaffold():
    """The light scaffold that stands behind the long roof."""
    k = Kit(); C = 0xb9bfc3; W, D = 1.25, .7
    for u in (-W, 0, W):
        for v in (0, 2 * D): rod(k, (u, v, 0), (u, v, 4.4), .026, C, 5); k.box('paint', u - .08, u + .08, v - .08, v + .08, 0, .02, STEEL)
    for y in (.35, 2.2, 2.7, 3.2, 3.7, 4.2):
        for v in (0, 2 * D): rod(k, (-W, v, y), (W, v, y), .022, C, 4)
        for u in (-W, W): rod(k, (u, 0, y), (u, 2 * D, y), .022, C, 4)
    for v in (0, 2 * D): rod(k, (-W, v, .35), (0, v, 2.2), .02, C, 4); rod(k, (W, v, .35), (0, v, 2.2), .02, C, 4)
    k.box('wood', -W, W, .05, 2 * D - .05, 2.22, 2.27, WOOD, skip='')
    return done(k, reach=.6, strength=.5, rays=14)


def podium(near=True):
    """The grey steel stand by the flagpoles: a deck with rails on a braced frame, steps at one end."""
    k = Kit(); W, D, H = 2.1, 2.4, 2.1; C = 0xa3a9ad; n = 5 if near else 3
    k.box('paint', -W, W, 0, D, H - .12, H, 0x9a9fa2, skip='')
    for i in range(n):
        u = -W + .05 + (2 * W - .1) * i / (n - 1)
        for v in (.05, D - .05): k.bar('paint', (u, v, 0), (u, v, H + 1.1), .06, .06, C, skip='a' if near else 'az')
        if near and i < n - 1:
            q = -W + .05 + (2 * W - .1) * (i + 1) / (n - 1)
            for v in (.05, D - .05): rod(k, (u, v, .1), (q, v, H - .15), .02, C, 4); rod(k, (q, v, .1), (u, v, H - .15), .02, C, 4)
    for y in (H + .55, H + 1.1) if near else (H + 1.1,):
        for v in (.05, D - .05): k.bar('paint', (-W, v, y), (W, v, y), .045, .045, C, skip='az')
        k.bar('paint', (W - .05, 0, y), (W - .05, D, y), .045, .045, C, skip='az')
    for i in range(8) if near else (1, 4, 7): y = H - .26 * (i + .5); x = -W - .28 * (i + .5); k.box('paint', x - .15, x + .15, .5, 1.9, y - .04, y, 0x9a9fa2, skip='')
    for v in (.48, 1.92): k.bar('paint', (-W, v, H - .05), (-W - 2.3, v, .02), .04, .16, C); k.bar('paint', (-W, v, H + 1.05), (-W - 2.2, v, 1.1), .045, .045, C, skip='az'); k.bar('paint', (-W - 2.2, v, 0), (-W - 2.2, v, 1.1), .045, .045, C, skip='az')
    return done(k, reach=.8, strength=.55, rays=16) if near else done(k, reach=.8, strength=.4, rays=8)


# ---------------------------------------------------------------- poles
def lamp(near=True):
    """A tapering galvanised lamp post of 8 m (the laser flight's heads hang 7.8 to 8.3 m up), its thin arm bent over away from the track, a flat head at the end of it."""
    k = Kit(); H = 7.4
    if not near: k.tube('paint', [(0, 0, 0), (0, 0, H + .3)], .07, GALV, 3); k.tube('paint', [(0, 0, H + .3), (0, 1.6, H + .75)], .04, GALV, 3); k.box('paint', -.15, .15, 1.5, 2.2, H + .74, H + .84, 0xc9ccce, skip=''); return done(k, reach=.4, strength=.3, rays=6)
    k.box('concrete', -.25, .25, -.25, .25, -.2, .05, CONC2); k.lathe('paint', 0, 0, [(.105, .03), (.105, .06), (.1, .06), (.095, 1.5), (.082, 1.6), (.064, 4.8), (.05, H - .1)], GALV, 9, cap=False)
    arc = [(0, .55 - .55 * math.cos(t), H - .1 + .55 * math.sin(t)) for t in (0, .35, .7, 1.05, 1.35)]; k.tube('paint', [*arc, (0, 1.65, H + .78)], .042, GALV, 7)
    k.box('paint', -.055, .055, -.112, -.09, .55, 1.05, dim(GALV, .85), skip='s')
    A = [(-.09, 1.5), (.09, 1.5), (.15, 1.75), (.15, 2.2), (-.15, 2.2), (-.15, 1.75)]; y = lambda v: H + .74 + (v - 1.5) * .22
    for i in range(6): p, q = A[i], A[(i + 1) % 6]; quad(k, [(*p, y(p[1])), (*q, y(q[1])), (*q, y(q[1]) + .075), (*p, y(p[1]) + .075)], 0xc9ccce, (q[1] - p[1], -(q[0] - p[0]), 0))
    quad(k, [(*p, y(p[1]) + .075) for p in (A[0], A[1], A[2], A[5])], 0xd3d5d6, UP); quad(k, [(*p, y(p[1]) + .075) for p in (A[2], A[3], A[4], A[5])], 0xd3d5d6, UP); quad(k, [(*p, y(p[1])) for p in (A[0], A[1], A[2], A[5])], 0x9ea3a6, DOWN); quad(k, [(*p, y(p[1])) for p in (A[2], A[3], A[4], A[5])], 0xe9e6d8, DOWN)
    return done(k, reach=.4, strength=.45, rays=14)


def flag(k, u0, v, y1, w, h, stripes, furl=0.0, seed=1):
    """A flag at the head of its pole: stripes [(share, colour)...] from its top, hanging in folds; furl 1: fallen in about the pole."""
    n = 9; H = [0]; [H.append(H[-1] + s) for s, _ in stripes]
    def P(a, b):
        x = a * w * (1 - .8 * furl); drop = a * a * h * (.32 + .5 * furl); wave = (.05 + .1 * a) * math.sin(a * 9 + b * 1.6 + seed) * (1 + furl)
        return (u0 + x, v + wave, y1 - b * h - drop - .04 * math.sin(a * 7 + seed))
    for (s, c), b0, b1 in zip(stripes, H, H[1:]):
        for i in range(n):
            a0, a1 = i / n, (i + 1) / n; f = 1 + .1 * math.cos(a0 * 9 + seed); quad(k, [P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)], dim(c, f), FRONT, 'sheet')


def flagpole(near=True):
    """The tall white pole between the tower and the beam, Latvia's flag at its head."""
    k = Kit(); H = 12.5; W = 0xe4e3de
    if near:
        k.box('concrete', -.35, .35, -.35, .35, -.2, .1, CONC2); k.lathe('paint', 0, 0, [(.11, .1), (.11, .16), (.085, .16), (.075, 5), (.05, H)], W, 9); k.lathe('paint', 0, 0, [(.03, H), (.08, H + .08), (.07, H + .16), (0.0, H + .2)], 0xc9b26a, 8); k.tube('paint', [(.1, -.02, 1.2), (.1, -.02, 6), (.075, -.02, H - .1)], .007, 0xb9b9b4, 3)
    else: k.tube('paint', [(0, 0, 0), (0, 0, H + .15)], .07, W, 3)
    C = 0x6c1c28; F = [(.4, C), (.2, 0xeeebe4), (.4, C)]; flag(k, .07, 0, H - .15, 2.1, 1.05, F) if near else [quad(k, [(.05, 0, H - .15 - a * 1.05), (1.9, 0, H - .5 - a * 1.05), (1.9, 0, H - .5 - b * 1.05), (.05, 0, H - .15 - b * 1.05)], c, FRONT, 'sheet') for a, b, c in ((0, .4, C), (.4, .6, 0xeeebe4), (.6, 1, C))]
    return done(k, reach=.4, strength=.35, rays=12)


def flagpole6(near=True, cloth=True):
    """One of the shorter white poles by the beam's leg, its white flag fallen in about it (barepole: the third one, which has none)."""
    k = Kit(); H = 6.0; W = 0xe4e3de
    if near: k.box('concrete', -.25, .25, -.25, .25, -.2, .06, CONC2); k.lathe('paint', 0, 0, [(.075, .06), (.065, 3), (.045, H)], W, 8); k.lathe('paint', 0, 0, [(.05, H), (.06, H + .05), (.0, H + .1)], W, 8); k.tube('paint', [(.07, -.02, 1.1), (.055, -.02, H - .1)], .006, 0xb9b9b4, 3); not cloth or flag(k, .05, 0, H - .1, 1.1, 1.9, [(.18, 0xdfe3df), (.5, 0xeceae4), (.32, 0xe2e1dc)], furl=.62, seed=2.2)
    else: k.tube('paint', [(0, 0, 0), (0, 0, H + .1)], .055, W, 3); not cloth or quad(k, [(.04, 0, H - .1), (.45, 0, H - .8), (.4, 0, H - 2.9), (.04, 0, H - 2.1)], 0xeceae4, FRONT, 'sheet')
    return done(k, reach=.4, strength=.35, rays=12)


def twinflood(near=True):
    """A grey post of 3.6 m with two flat floodlights side by side."""
    k = Kit(); H = 3.45; k.tube('paint', [(0, 0, 0), (0, 0, H)], .045 if near else .07, GALV, 7 if near else 3); k.bar('paint', (-.5, 0, H), (.5, 0, H), .05, .05, STEEL, skip='' if near else 'az')
    if near: k.box('concrete', -.25, .25, -.25, .25, -.2, .05, CONC2); k.box('paint', -.07, .07, -.12, -.05, 1.0, 1.5, dim(GALV, .9), skip='s')
    for u in (-.28, .28):
        a = [(u - .24, -.26, H - .08), (u + .24, -.26, H - .08), (u + .24, .13, H + .13), (u - .24, .13, H + .13)]; up = lambda p: (p[0], p[1] + .04, p[2] + .09); quad(k, a, 0xb9c2c6, (0, -.5, -1)); quad(k, [up(p) for p in a], 0x4a4d54, (0, .4, 1)); [quad(k, [a[i], a[(i + 1) % 4], up(a[(i + 1) % 4]), up(a[i])], 0x44474e, (Vector(a[i]) + Vector(a[(i + 1) % 4]) - 2 * Vector((u, -.08, H + .03)))[:]) for i in range(4)]
    return done(k, reach=.4, strength=.4, rays=12 if near else 6)


def floodmast(near=True):
    """The lattice mast of the start straight's floodlights, over the trees behind the stands: 23 m, a rusty red rack of three rows on it (the laser flight's)."""
    k = Kit(); C, RACK = 0xa9a49c, 0xa8604c; H = 20.0; lattice(k, (0, .75, 0), (0, .75, H), (1, 0, 0), (0, 1, 0), .5, 1.0 if near else 4.0, .045, .018 if near else .035, C, C, n=5 if near else 3, cuts=2 if near else 1)
    rows = (H + .35, H + 1.5, H + 2.65)
    for y in rows: k.bar('paint', (-2.4, .1, y - .3), (2.4, .1, y - .3), .09, .09, RACK, skip='' if near else 'az')
    for u in (-2.4, -.8, .8, 2.4) if near else (-2.4, 2.4): k.bar('paint', (u, .16, H - .1), (u, .16, H + 3.0), .07, .07, RACK, skip='' if near else 'az')
    for j, y in enumerate(rows):
        if not near: k.box('paint', -2.2, 2.2, -.12, .16, y - .17, y + .17, 0x74777d, skip='bs'); continue
        for i in range(6):
            u = -2.0 + i * .8; k.box('paint', u - .24, u + .24, -.14, .16, y - .2, y + .2, 0x5f636b, skip=''); quad(k, [(u - .2, -.145, y - .16), (u + .2, -.145, y - .16), (u + .2, -.145, y + .16), (u - .2, -.145, y + .16)], 0xa9b4ba, FRONT)
    if near:
        k.box('paint', -2.3, 2.3, .2, 1.25, H - .1, H - .04, RACK, skip=''); k.box('concrete', -.9, .9, -.15, 1.65, -.3, .15, CONC2)
        for s in (-1, 1): k.bar('paint', (s * .5, .75, H), (s * .5, .2, H + 2.6), .07, .07, RACK); k.bar('paint', (s * 2.3, 1.25, H + .9), (s * 2.3, .2, H + .9), .04, .04, RACK)
        for y in (H + .5, H + 1.0): k.bar('paint', (-2.3, 1.25, y), (2.3, 1.25, y), .04, .04, RACK, skip='az')
        for u in (-2.3, 0, 2.3): k.bar('paint', (u, 1.25, H - .05), (u, 1.25, H + 1.0), .04, .04, RACK, skip='az')
        for d in (-.16, .16): k.bar('paint', (d, 1.32, .4), (d, 1.32, H), .035, .03, C, skip='az')
        for i in range(43): rod(k, (-.16, 1.32, .6 + i * .45), (.16, 1.32, .6 + i * .45), .012, C)
    return done(k, reach=.6, strength=.4, rays=10)


def woodpole(near=True):
    """A tarred wooden pole of 8 m with a cable's hook and a small box; the cable itself is not here."""
    k = Kit(); C = 0x7f6f60; H = 8.0
    if not near: k.tube('wood', [(0, 0, 0), (.05, 0, H)], .12, C, 4); return done(k, reach=.4, strength=.3, rays=6)
    k.lathe('wood', 0, 0, [(.15, -.2), (.145, .5), (.12, 4), (.095, H - .05), (.0, H + .06)], C, 9, cap=False)
    k.box('paint', -.16, .16, -.17, -.13, H - .5, H - .44, STEEL, skip=''); k.tube('paint', [(-.14, -.15, H - .47), (-.2, -.15, H - .4), (-.2, -.15, H - .28)], .012, STEEL, 4); k.lathe('paint', -.2, -.15, [(.04, H - .28), (.05, H - .2), (.02, H - .15)], 0xd8d6cd, 7); k.box('paint', -.12, .12, -.26, -.13, 2.4, 2.8, 0xb7bab8, skip=''); k.tube('paint', [(0, -.16, 2.8), (0, -.14, H - .5)], .012, 0x44474e, 3)
    return done(k, reach=.4, strength=.45, rays=14)


def pole(near=True):
    """A plain pale grey pole of 9 m, as stand here and there behind the fences; what it once carried is gone."""
    k = Kit()
    if not near: k.tube('paint', [(0, 0, 0), (0, 0, 9)], .07, GALV, 3); return done(k, reach=.4, strength=.3, rays=6)
    k.box('concrete', -.22, .22, -.22, .22, -.2, .06, CONC2); k.lathe('paint', 0, 0, [(.1, .04), (.1, .08), (.085, .1), (.08, 3), (.055, 9), (.0, 9.04)], GALV, 9, cap=False); k.box('paint', -.05, .05, -.105, -.08, .6, 1.0, dim(GALV, .85), skip='s'); k.box('paint', -.07, .07, -.09, .09, 8.3, 8.36, STEEL, skip='')
    return done(k, reach=.4, strength=.45, rays=14)


def speakerpole(near=True):
    """A galvanised pole of 6 m with a cross arm, two grey horns on it and a white box under them."""
    k = Kit(); H = 6.0; k.tube('paint', [(0, 0, -.1), (0, 0, H)], .05 if near else .065, GALV, 7 if near else 3); k.bar('paint', (-.62, 0, H - .1), (.62, 0, H - .1), .05, .05, GALV, skip='' if near else 'az')
    k.box('paint', -.17, .17, -.2, -.04, H - 1.25, H - .75, 0xe2e1dc, skip='s' if near else 'bs')
    for s in (-1, 1):
        u = s * .5; n = 9 if near else 4; y = H + .12; R = [(math.cos(2 * math.pi * i / n + .4), math.sin(2 * math.pi * i / n + .4)) for i in range(n)]; prof = [(.05, .22), (.07, .05), (.13, -.12), (.23, -.24)] if near else [(.07, .1), (.23, -.24)]
        for (r0, v0), (r1, v1) in zip(prof, prof[1:]):
            for i in range(n): a, b = R[i], R[(i + 1) % n]; quad(k, [(u + r0 * a[0], v0, y + r0 * a[1]), (u + r0 * b[0], v0, y + r0 * b[1]), (u + r1 * b[0], v1, y + r1 * b[1]), (u + r1 * a[0], v1, y + r1 * a[1])], 0xc2c4c2, (a[0] + b[0], 0, a[1] + b[1]))
        for i in range(n): a, b = R[i], R[(i + 1) % n]; quad(k, [(u, .0 if near else -.2, y), (u + .225 * a[0], -.235, y + .225 * a[1]), (u + .225 * b[0], -.235, y + .225 * b[1])], lambda uu, v, yy: 0x4b4e54 if v > -.1 else 0xb4b6b4, FRONT)
        k.box('paint', u - .02, u + .02, -.02, .04, H - .08, H + .06, STEEL, skip='')
    if near: k.box('concrete', -.22, .22, -.22, .22, -.2, .05, CONC2); k.tube('paint', [(.02, -.06, H - .8), (.12, -.05, H - .4), (.4, -.03, H - .12)], .01, 0x44474e, 3)
    return done(k, reach=.4, strength=.45, rays=14 if near else 6)


far = lambda f: (lambda: f(False))
bake('pit', {
    'gantry': gantry, 'gantryfar': gantryfar, 'lights': lights, 'lightsfar': lightsfar, 'startclock': startclock, 'startclockfar': far(lambda n: startclock(True)),
    'tower': tower, 'towerfar': far(tower), 'pitbuilding': pitbuilding, 'pitbuildingfar': far(pitbuilding), 'mast': mast, 'mastfar': far(mast),
    'kiosk': kiosk, 'kioskfar': far(kiosk), 'slats': slats, 'slatsfar': far(slats), 'shed': shed, 'shedfar': far(shed), 'container': container, 'containerfar': far(container),
    'cabinets': cabinets, 'cabinetsfar': far(cabinets), 'mastcabs': mastcabs, 'mastcabsfar': far(mastcabs), 'canopy': canopy, 'canopyfar': far(canopy), 'scaffold': scaffold, 'podium': podium, 'podiumfar': far(podium),
    'lamp': lamp, 'lampfar': far(lamp), 'flagpole': flagpole, 'flagpolefar': far(flagpole), 'flagpole6': flagpole6, 'flagpole6far': far(flagpole6), 'barepole': lambda: flagpole6(True, False), 'barepolefar': lambda: flagpole6(False, False),
    'twinflood': twinflood, 'twinfloodfar': far(twinflood), 'floodmast': floodmast, 'floodmastfar': far(floodmast), 'woodpole': woodpole, 'woodpolefar': far(woodpole),
    'speakerpole': speakerpole, 'speakerpolefar': far(speakerpole), 'pole': pole, 'polefar': far(pole),
})
