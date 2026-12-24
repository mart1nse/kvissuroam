"""Kruunuvuorensilta, the longest of the Crown Bridges (opened 2026): 1.19 km of deck for trams, cycles and walkers, its tower 135 m over it, 68 cables.

    <bpy's python> tools/hel/blender/kruunu.py         (after tools/hel/crown.py, vectors.py's decks and rails.py: a lamp's arm stands on each of the tram's poles)

Where it goes and how high is crown.py's (kruunu.json, and the deck a car drives on in vectors.json): the tops here lie on that deck. s runs from its eastern
end along the northern track, o is metres to the north of it. Looked at on street photographs and air photos: a concrete slab for the tracks, a kerb and a
fence of flat slats, a red cycle lane, a dark footway, a railing whose slats lean out at the top; round the tower the walk goes out in a bow, with paving
stones, benches and lamps. Under it two dark girders on pillars that stand as a V.
An area every 150 m (a model's corners reach 163 m), each with its shapes and, `fine`, the slats of its fences.
"""
import json
import math
import os

import numpy as np

import hel
from hel import Kit, Site, dim

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', 'kruunu.json')))
FROM, STEP = D['s']
S_ = FROM + STEP * np.arange(len(D['track']))
TO, TOWER, NORTH = float(S_[-1]), D['tower'], D['north']
TRACK = np.array(D['track'])
WAY = np.gradient(TRACK, axis=0) / np.hypot(*np.gradient(TRACK, axis=0).T)[:, None]
AXIS = lambda s, way=0: np.array([np.interp(s, S_, (WAY if way else TRACK)[:, i]) for i in (0, 1)])
SOUTH = lambda s: float(np.interp(s, S_, D['south']))
smooth = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))


def T(s, o=0.0):
    p, t = AXIS(s), AXIS(s, 1)
    l = math.hypot(*t)
    return p[0] - t[1] / l * o, p[1] + t[0] / l * o


# the deck as the wheels have it: its own points, straight between them
DECK = next(d for d in json.load(open(os.path.join(hel.ROOT, 'public', 'data', 'hel', 'vectors.json')))['decks'] if d['n'] == 'Kruunuvuorensilta')
_at = np.array([T(s, (NORTH + SOUTH(s)) / 2) for s in S_])
KS = np.array([S_[int(np.argmin(np.hypot(_at[:, 0] - p[0], _at[:, 1] - p[1])))] for p in DECK['pts']])
KY = np.array([p[2] for p in DECK['pts']])
Y = lambda s: float(np.interp(s, KS, KY))
STATIONS = sorted({round(float(s), 1) for s in KS} | {round(FROM + 6 * i, 1) for i in range(int((TO - FROM) / 6) + 1)})
STATIONS = [s for i, s in enumerate(STATIONS) if i == 0 or s - STATIONS[i - 1] > 0.9 or s in (FROM, TO)]

CONCRETE, SLAB, TOWERCOL, STEEL, ALU, RED, TAR, PALE, PAVER, STONE = 0xc9c5ba, 0xc2b8a2, 0xc4c1b8, 0x3a4148, 0xc3c8cc, 0x7c3f37, 0x55565a, 0xe2ddcf, 0x9f9d95, 0x55555a
FENCE, INNER = -6.85, -6.7                                 # the fence between the tracks and the lane, on its kerb
# how far the lane goes out round the tower: between the lamps on its one side and the benches on its other
OUT = [(-135, 0), (-118, 0.2), (-103, 0.6), (-90, 1.25), (-76, 1.95), (-55, 2.8), (-41, 3.3), (-20, 4.25), (-8, 4.65), (0, 4.7), (8, 4.65), (20, 4.25), (41, 3.35), (57, 1.85), (75, 0.9), (88, 0.35), (100, 0.08), (110, 0)]
shift = lambda s: float(np.interp(s - TOWER, *zip(*OUT)))
lane = lambda s: (-7.0 - shift(s), -10.4 - shift(s))
wide = lambda s: abs(s - TOWER) < 150                       # paving stones where the walk is out in its bow
tall = lambda s: abs(s - TOWER) < 35                        # the fence as high as a man beside the tower
edge = lambda s: SOUTH(s) + 0.1                             # the outer railing's line
PIERS = [404 - 57.7 * k for k in range(7)] + [924 + 61.5 * k for k in range(4)]
LAMPS = [(3160.8, 9516.5), (3165.7, 9519.7), (3170.6, 9523.3), (3174.5, 9526.2), (3179.0, 9529.4), (3130.1, 9494.2), (3125.6, 9491.0), (3121.6, 9488.1), (3116.8, 9484.6), (3111.9, 9481.4)]
BENCHES = [(3255.8, 9592.7), (3248.7, 9586.8), (3229.5, 9572.1), (3225.5, 9569.0), (3208.7, 9557.0), (3203.8, 9553.6), (3187.0, 9541.9), (3097.6, 9475.3), (3084.0, 9464.7), (3081.3, 9462.5),
           (3063.0, 9448.7), (3058.0, 9445.3), (3035.2, 9430.0), (3029.6, 9426.3)]


def place(p):
    """(s, o) of a point of the map."""
    q = np.array([T(s) for s in S_])
    i = int(np.argmin(np.hypot(q[:, 0] - p[0], q[:, 1] - p[1])))
    t = AXIS(S_[i], 1)
    l = math.hypot(*t)
    d = (p[0] - q[i, 0], p[1] - q[i, 1])
    return float(S_[i] + (d[0] * t[0] + d[1] * t[1]) / l), (-d[0] * t[1] + d[1] * t[0]) / l


class Piece:
    """A stretch of the bridge: P(s, o, up) a corner in its kit's own frame."""

    def __init__(self, S, k): self.S, self.k = S, k
    def P(self, s, o, up=0.0, y=None): return (*self.S.uv(T(s, o)), (Y(s) if y is None else y) + up)

    def way(self, s, a, o=0.0, y=0.0):
        """A direction: a along the bridge, o to its north, y up."""
        t = AXIS(s, 1)
        t = t / math.hypot(*t)
        return (t[0] * a - t[1] * o, t[1] * a + t[0] * o, y)

    def top(self, part, a, b, o0, o1, up, col, lay=None):
        """A strip of floor from station a to b, between two offsets (figures, or what gives one a station)."""
        f = lambda o, s: o(s) if callable(o) else o
        q = [(a, f(o0, a)), (b, f(o0, b)), (b, f(o1, b)), (a, f(o1, a))]
        self.k.face(part, [self.P(s, o, up) for s, o in q], col, (0, 0, 1), uv=[(s, o) for s, o in q] if lay else None)

    def side(self, part, a, b, o, y0, y1, col, north):
        """An upright strip along the bridge."""
        f = lambda s: o(s) if callable(o) else o
        self.k.face(part, [self.P(a, f(a), y0), self.P(b, f(b), y0), self.P(b, f(b), y1), self.P(a, f(a), y1)], col, self.way((a + b) / 2, 0, 1 if north else -1), uv=[(a, y0), (b, y0), (b, y1), (a, y1)])

    def rib(self, part, a, b, o0, o1, y0, y1, col, faces='tbns'):
        """A bar along it: from offset o0 (north) to o1, y0 to y1 over the deck."""
        g = lambda o, d: (lambda s: (o(s) if callable(o) else o) + d)
        if 't' in faces: self.top(part, a, b, o0, o1, y1, col)
        if 'n' in faces: self.side(part, a, b, o0, y0, y1, col, True)
        if 's' in faces: self.side(part, a, b, o1, y0, y1, dim(col, 0.94), False)
        if 'b' in faces:
            q = [(a, g(o0, 0)(a)), (b, g(o0, 0)(b)), (b, g(o1, 0)(b)), (a, g(o1, 0)(a))]
            self.k.face(part, [self.P(s, o, y0) for s, o in q], dim(col, 0.8), (0, 0, -1))

    def post(self, part, s, o, y0, y1, ds, do, col, y=None):
        """An upright box, ds along the bridge and do across it."""
        c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        q = [(s + a * ds / 2, o + b * do / 2) for a, b in c]
        for i in range(4):
            (s0, p0), (s1, p1) = q[i], q[(i + 1) % 4]
            self.k.face(part, [self.P(s0, p0, y0, y), self.P(s1, p1, y0, y), self.P(s1, p1, y1, y), self.P(s0, p0, y1, y)], col, self.way(s, *[(0, -1), (1, 0), (0, 1), (-1, 0)][i]))
        self.k.face(part, [self.P(a, b, y1, y) for a, b in q], col, (0, 0, 1))


def deck(B, F, a, b):
    """The slab between two stations with all that lies on it."""
    outer = lambda s: SOUTH(s)
    B.top('concrete', a, b, 3.0, INNER, 0, SLAB, True)
    B.rib('concrete', a, b, NORTH, 3.0, -0.35, 0.28, CONCRETE, 'tns')
    B.rib('concrete', a, b, INNER, -7.0, 0, 0.3, CONCRETE, 'tns')
    m = (a + b) / 2
    if shift(m) > 0.02: B.top('slabs', a, b, -7.0, lambda s: lane(s)[0], 0, PAVER, True)
    B.top('concrete', a, b, lambda s: lane(s)[0], lambda s: lane(s)[1], 0, RED, True)
    B.top('slabs' if wide(m) else 'concrete', a, b, lambda s: lane(s)[1], lambda s: outer(s) + 0.35, 0, PAVER if wide(m) else TAR, True)
    B.rib('concrete', a, b, lambda s: outer(s) + 0.35, outer, -0.35, 0.12, CONCRETE, 'tns')
    # its underside, two girders with their flanges
    q = [(a, NORTH), (b, NORTH), (b, outer(b)), (a, outer(a))]
    B.k.face('concrete', [B.P(s, o, -0.35) for s, o in q], dim(CONCRETE, 0.72), (0, 0, -1))
    for o in (lambda s: 1.6, lambda s: outer(s) + 1.9):
        B.rib('paint', a, b, lambda s: o(s) + 0.05, lambda s: o(s) - 0.05, -3.1, -0.35, STEEL, 'ns')
        B.rib('paint', a, b, lambda s: o(s) + 0.45, lambda s: o(s) - 0.45, -3.18, -3.1, STEEL)
    # the lines of paint
    for x in np.arange(math.ceil((a - 0.01) / 4) * 4, b - 0.01, 4):
        w = lambda s: sum(lane(s)) / 2
        F.top('line', x, min(x + 1.1, TO), lambda s: w(s) + 0.06, lambda s: w(s) - 0.06, 0.012, 0xf4f0e6)
    F.top('line', a, b, lambda s: lane(s)[1] + 0.09, lambda s: lane(s)[1] - 0.09, 0.012, PALE)
    # what the railings hang on, seen from far too: beams, hand rails
    for y0, y1 in ((0.5, 0.64), (0.86, 1.02)): B.rib('paint', a, b, 3.2, 3.08, y0, y1, ALU)
    r = lambda o, up: [B.P(s, o(s) if callable(o) else o, up) for s in (a, b)]
    B.k.tube('paint', r(FENCE, 2.25 if tall(m) else 1.34), 0.045, 0xd8dde0, 6)
    B.k.tube('paint', r(lambda s: edge(s) + 0.1, 1.08), 0.035, 0xd8dde0, 6)
    B.rib('paint', a, b, FENCE + 0.02, FENCE - 0.02, 0.36, 0.42, ALU, 'tns')
    B.rib('paint', a, b, lambda s: edge(s) + 0.02, lambda s: edge(s) - 0.02, 0.16, 0.22, ALU, 'tns')
    B.rib('paint', a, b, lambda s: edge(s) + 0.02, lambda s: edge(s) - 0.02, 1.0, 1.05, ALU, 'tns')


def posts(B, a, b):
    for s in np.arange(math.ceil(a / 2) * 2, b - 0.01, 2.0):
        B.post('paint', s, 3.14, 0.28, 0.9, 0.09, 0.07, dim(ALU, 0.92))
        B.post('paint', s, FENCE, 0.3, 2.2 if tall(s) else 1.3, 0.07, 0.05, dim(ALU, 0.92))
        B.post('paint', s, edge(s), 0.12, 1.02, 0.07, 0.05, dim(ALU, 0.92))
        e = edge(s)
        B.k.bar('paint', B.P(s, e, 1.0), B.P(s, e - 0.27, 1.42), 0.06, 0.03, dim(ALU, 0.92))
    for s in np.arange(math.ceil(a / 8.6) * 8.6, b - 0.01, 8.6):              # (the girders' cross beams)
        for y0, y1 in ((-2.2, -0.36),):
            o0, o1 = 1.5, SOUTH(s) + 2.0
            for e in (-1, 1): B.k.face('paint', [B.P(s + e * 0.12, o0, y0), B.P(s + e * 0.12, o1, y0), B.P(s + e * 0.12, o1, y1), B.P(s + e * 0.12, o0, y1)], STEEL, B.way(s, e))
            B.k.face('paint', [B.P(s - 0.12, o0, y0), B.P(s + 0.12, o0, y0), B.P(s + 0.12, o1, y0), B.P(s - 0.12, o1, y0)], dim(STEEL, 0.8), (0, 0, -1))


def slats(F, a, b):
    """The flat slats, 6 cm wide and 11 cm from one to the next: sheets seen from both sides."""
    n = 0.11
    for i in range(int(math.ceil(a / n)), int(math.ceil(b / n))):
        s = i * n
        c = dim(ALU, 0.95 + 0.07 * ((i * 7) % 5) / 4)
        for o, foot, head, lean in ((FENCE, 0.34, 2.22 if tall(s) else 1.3, 0), (edge(s), 0.14, 1.02, 0.27)):
            u, v = s - 0.03, s + 0.03
            out = F.way(s, 0, 1)
            F.k.face('sheet', [F.P(u, o, foot), F.P(v, o, foot), F.P(v, o, head), F.P(u, o, head)], c, out)
            if lean: F.k.face('sheet', [F.P(u, o, head), F.P(v, o, head), F.P(v, o - lean, 1.44), F.P(u, o - lean, 1.44)], dim(c, 1.03), F.way(s, 0, 0.84, 0.54))


def pier(B, s, water=0.2):
    """Two pillars in a V, from a foot in the water to the girders."""
    y, o1 = Y(s) - 3.2, SOUTH(s) + 1.9
    m = (1.6 + o1) / 2
    B.post('granite', s, m, -3.0, water + 1.1, 4.4, 8.6, hel.GRANITE, 0.0)
    spread = min(1.0, (y - water) / 9)
    for e, o in ((1, 1.6), (-1, o1)):
        f = m + e * (abs(o - m) - (abs(o - m) - 2.4) * spread)
        n = 5
        ring = lambda t: [(s + p * (1.05 - 0.15 * t), f + (o - f) * t + q * (1.15 - 0.3 * t)) for p, q in ((-1, -0.55), (-0.55, -1), (0.55, -1), (1, -0.55), (1, 0.55), (0.55, 1), (-0.55, 1), (-1, 0.55))]
        for i in range(n):
            R0, R1 = ring(i / n), ring((i + 1) / n)
            y0, y1 = (water + 1.1 + (y - water - 1.1) * j / n for j in (i, i + 1))
            for q in range(8):
                g, h = R0[q], R0[(q + 1) % 8]
                d = ((g[0] + h[0]) / 2 - s, (g[1] + h[1]) / 2 - (f + (o - f) * i / n))
                B.k.face('concrete', [B.P(*g, 0, y0), B.P(*h, 0, y0), B.P(*R1[(q + 1) % 8], 0, y1), B.P(*R1[q], 0, y1)], dim(CONCRETE, 0.82 + 0.18 * min(1, (y1 - water) / 4)), B.way(s, d[0], d[1], 0))
        B.S.post(*T(s, f + (o - f) * 0.15), 1.2, y - 0.6)


# ------------------------------------------------------------------------------------------------ the tower
AT = (3146.1, 9505.2)
LEG = [(-22, 1.95, 1.95, 3.3), (-13, 1.95, 1.95, 3.05), (0, 5.2, 1.9, 2.7), (55, 1.78, 1.78, 2.35)]      # over the deck: how far a leg's middle is along from the tower's, its half along, its half across
MAST = [(55, 3.56, 2.35), (74, 3.05, 2.2), (99, 2.4, 2.0), (135, 1.7, 1.7)]


def tower(B, F):
    st, ot = place(AT)
    y0 = Y(st)
    col = lambda y: dim(TOWERCOL, (0.985 + 0.03 * ((int((y + 40) // 4.5) * 5) % 4) / 3) * (0.8 + 0.2 * smooth((y + y0) / 6)))

    def ring(c, a, w):                                       # (its corners cut: along by a third, across by a third)
        return [(c + p, q) for p, q in ((-a, -w * 0.62), (-a * 0.62, -w), (a * 0.62, -w), (a, -w * 0.62), (a, w * 0.62), (a * 0.62, w), (-a * 0.62, w), (-a, w * 0.62))]

    def body(R, ys, skip=()):
        for (ya, A), (yb, C) in zip(zip(ys, R), zip(ys[1:], R[1:])):
            c = (sum(p[0] for p in A) / 8, 0)
            for q in range(8):
                if q in skip: continue
                g, h, h1, g1 = A[q], A[(q + 1) % 8], C[(q + 1) % 8], C[q]
                d = ((g[0] + h[0]) / 2 - c[0], (g[1] + h[1]) / 2)
                P = lambda e, y: B.P(st + e[0], ot + e[1], 0, y0 + y)
                B.k.face('concrete', [P(g, ya), P(h, ya), P(h1, yb), P(g1, yb)], col(ya + 0.1), B.way(st, *d))
            for q in range(8):                               # (the joint between two pours)
                if q in skip or yb >= ys[-1]: continue
                g, h = C[q], C[(q + 1) % 8]
                d = ((g[0] + h[0]) / 2 - c[0], (g[1] + h[1]) / 2); l = math.hypot(*d); d = (d[0] / l * 0.012, d[1] / l * 0.012)
                P = lambda e, y: F.P(st + e[0] + d[0], ot + e[1] + d[1], 0, y0 + y)
                F.k.face('concrete', [P(g, yb - 0.03), P(h, yb - 0.03), P(h, yb + 0.03), P(g, yb + 0.03)], dim(TOWERCOL, 0.62), B.way(st, *d))
    look = lambda table, y, i: float(np.interp(y, [r[0] for r in table], [r[i] for r in table]))
    for e in (-1, 1):
        ys = sorted({-22.0, *np.arange(-18, 55, 4.5), 0.0, 55.0})
        ys = [v for i, v in enumerate(ys) if i == 0 or v - ys[i - 1] > 0.6 or v == 55]
        body([ring(e * look(LEG, v, 1), look(LEG, v, 2), look(LEG, v, 3)) for v in ys], ys)
        # its foot of dark stone, and the leg a car meets
        R = ring(e * 5.2, 1.95, 2.75)
        for q in range(8):
            g, h = R[q], R[(q + 1) % 8]
            d = ((g[0] + h[0]) / 2 - e * 5.2, (g[1] + h[1]) / 2)
            B.k.face('granite', [B.P(st + p[0] * 1.01, ot + p[1] * 1.012, u) for p, u in ((g, 0), (h, 0), (h, 0.45), (g, 0.45))], STONE, B.way(st, *d))
        C = [T(st + e * 5.2 + p, ot + q) for p, q in ((-1.95, -2.7), (1.95, -2.7), (1.95, 2.7), (-1.95, 2.7))]
        B.S.wall(*C, C[0], top=y0 + 40, low=y0 - 3, both=True)
    ys = [55, 59.5, 64, 68.5, 73, 77.5, 82, 86.5, 91, 95.5, 100, 104.5, 109, 113.5, 118, 122.5, 127, 131.5, 135]
    body([ring(0, look(MAST, v, 1), look(MAST, v, 2)) for v in ys], ys)
    B.k.face('concrete', [B.P(st + p, ot + q, 0, y0 + 135) for p, q in ring(0, 1.7, 1.7)], TOWERCOL, (0, 0, 1))
    B.k.tube('paint', [B.P(st, ot, 0, y0 + 135), B.P(st, ot, 0, y0 + 138.5)], 0.05, STEEL, 5)
    B.k.box('lamp', *[f(B.P(st, ot)[i]) for i in (0, 1) for f in (lambda v: v - 0.2, lambda v: v + 0.2)], y0 + 135, y0 + 135.4, 0xff8a78, 'b')
    for e in (-1, 1):                                        # the slot its cables go in by
        for ya, yb in ((73, 82), (82, 91), (91, 100.5)):
            a0, a1 = look(MAST, ya, 1), look(MAST, yb, 1)
            B.k.face('paint', [B.P(st + e * (a0 + 0.03), ot + q, 0, y0 + ya) for q in (-0.75, 0.75)] + [B.P(st + e * (a1 + 0.03), ot + q, 0, y0 + yb) for q in (0.75, -0.75)], 0x3d3d42, B.way(st, e))
    # the gangway between its legs
    for q in (-0.7, 0.7):
        for h in (0.55, 1.1): F.k.tube('metal', [F.P(st - 3.1, ot + q, 0, y0 + 4.2 + h), F.P(st + 3.1, ot + q, 0, y0 + 4.2 + h)], 0.025, STEEL, 5)
        for s in np.linspace(-2.9, 2.9, 5): F.post('metal', st + s, ot + q, 4.2, 5.3, 0.05, 0.05, STEEL, y0)
    c = [(-3.2, -0.75), (3.2, -0.75), (3.2, 0.75), (-3.2, 0.75)]
    for h, n in ((4.05, -1), (4.2, 1)): B.k.face('paint', [B.P(st + a, ot + b, 0, y0 + h) for a, b in c], STEEL, (0, 0, n))
    for q in (-1, 1): B.k.face('paint', [B.P(st + a, ot + q * 0.75, 0, y0 + h) for a, h in ((-3.2, 4.05), (3.2, 4.05), (3.2, 4.2), (-3.2, 4.2))], STEEL, B.way(st, 0, q))


def cables():
    """[(low end, high end, sleeve's length)...] as (x, z, y)."""
    st, ot = place(AT)
    y0 = Y(st); out = []
    for e in (-1, 1):
        for i in range(17):
            s, h = st + e * (22 + 13.9 * i), 74.5 + 24.5 * i / 16
            a = float(np.interp(h, [r[0] for r in MAST], [r[1] for r in MAST]))
            for o, q in ((NORTH - 0.12, 0.35), (SOUTH(s) + 0.12, -0.35)):
                out.append(((*T(s, o), Y(s) + 0.1), (*T(st + e * (a - 0.1), ot + q), y0 + h), 3.4))
    return out


def lamp(B, F, p):
    s, o = place(p)
    x, z, y = B.P(s, o)
    B.k.lathe('paint', x, z, [(0.11, y), (0.1, y + 0.5), (0.06, y + 5.4)], STEEL, 6)
    for e in (-1, 1):
        B.post('paint', s + e * 0.28, o, 5.4, 5.62, 0.42, 0.34, STEEL)
        F.k.face('lamp', [F.P(s + e * 0.28 + a, o + b, 5.39) for a, b in ((-0.18, -0.14), (0.18, -0.14), (0.18, 0.14), (-0.18, 0.14))], 0xfff0d0, (0, 0, -1))
    B.S.post(*T(s, o), 0.12, Y(s) + 5)


def bench(B, p):
    """A long wedge of dark stone, one end higher."""
    s, o = place(p)
    L, w = 1.9, 0.42
    q = [(-L, 0.42), (L, 0.62)]
    f = lambda a, b, h: B.P(s + a, o + b, h)
    for e in (-1, 1): B.k.face('granite', [f(-L + 0.15, e * (w - 0.1), 0), f(L - 0.4, e * (w - 0.1), 0), f(L, e * w, q[1][1]), f(-L, e * w, q[0][1])], STONE, B.way(s, 0, e))
    B.k.face('granite', [f(a, b, h) for (a, h), b in ((q[0], -w), (q[1], -w), (q[1], w), (q[0], w))], dim(STONE, 1.25), (0, 0, 1))
    for (a, h), a0, e in ((q[0], -L + 0.15, -1), (q[1], L - 0.4, 1)): B.k.face('granite', [f(a0, -w + 0.1, 0), f(a0, w - 0.1, 0), f(a, w, h), f(a, -w, h)], STONE, B.way(s, e))
    P = [T(s + a, o + b) for a, b in ((-L, -w), (L, -w), (L, w), (-L, w))]
    B.S.wall(*P, P[0], top=Y(s) + 0.6, low=Y(s) - 2)


def arms():
    """The tram's poles on this bridge (rails.py): (s, o, top)."""
    out = []
    for x, z, top, *_ in json.load(open(os.path.join(hel.ROOT, 'public', 'data', 'hel', 'rails.json')))['p']:
        x, z = x / 10, z / 10
        if not (2650 < x < 3680 and 9200 < z < 10050): continue
        s, o = place((x, z))
        if FROM < s < TO and -5 < o < 3.2 and not any(abs(s - q[0]) < 3 for q in out): out.append((s, o, top / 100))
    return out


def main():
    n = 8
    cut = [FROM + (TO - FROM) * i / n for i in range(n + 1)]
    ropes, masts = cables(), arms()
    areas = []
    for i in range(n):
        m = (cut[i] + cut[i + 1]) / 2
        areas.append(Site(f'kruunu{i + 1}', T(m, -5.0), round(Y(m), 1)))
    home = np.array([T((cut[i] + cut[i + 1]) / 2, -5.0) for i in range(n)])
    near = lambda p: int(np.argmin(np.hypot(home[:, 0] - p[0], home[:, 1] - p[1])))
    for i, S in enumerate(areas):
        a, b = cut[i], cut[i + 1]
        k, fa, fb = Kit(S.y0), Kit(S.y0), Kit(S.y0)
        B, half = Piece(S, k), (a + b) / 2
        st = [a, *[s for s in STATIONS if a + 0.9 < s < b - 0.9], b]
        for p, q in zip(st, st[1:]): deck(B, Piece(S, fa if (p + q) / 2 < half else fb), p, q)
        posts(B, a, b)
        for f, u, v in ((fa, a, half), (fb, half, b)): slats(Piece(S, f), u, v)
        for s in PIERS:
            if a <= s < b: pier(B, s)
        if a <= TOWER < b: tower(B, Piece(S, fa if TOWER < half else fb))
        for p in LAMPS:
            if a <= place(p)[0] < b: lamp(B, Piece(S, fa), p)
        for p in BENCHES:
            if a <= place(p)[0] < b: bench(B, p)
        for s, o, y in masts:                                   # (the lamps' long arms on the tram's poles)
            if a <= s < b:
                k.lathe('paint', *B.P(s, o)[:2], [(0.15, Y(s)), (0.15, Y(s) + 1.5), (0.125, Y(s) + 1.52), (0.095, y + 0.02), (0.1, y + 0.14)], STEEL, 7)       # (dark, where the city's are zinc)
                for e in (-1, 1):
                    k.bar('paint', B.P(s, o, 0, y - 0.1), B.P(s, o + e * 3.0, 0, y + 0.32), 0.2, 0.1, STEEL)
                    Piece(S, fa).k.bar('lamp', B.P(s, o + e * 1.9, 0, y + 0.1), B.P(s, o + e * 2.9, 0, y + 0.245), 0.12, 0.02, 0xfff0d0)
        for lo, hi, sleeve in ropes:                         # (each piece of a cable with the area it hangs nearest to)
            lo, hi = np.array(lo), np.array(hi)
            L = np.linalg.norm(hi - lo)
            t = np.linspace(0, 1, 60)
            w = [near(lo + (hi - lo) * v) for v in t]
            if i not in w: continue
            j = [v for v, e in zip(t, w) if e == i]
            t0, t1 = max(0, j[0] - (0.5 / 59 if j[0] > 0 else 0)), min(1, j[-1] + (0.5 / 59 if j[-1] < 1 else 0))
            g = lambda v: (*S.uv(tuple((lo + (hi - lo) * v)[:2])), float((lo + (hi - lo) * v)[2]))
            k.tube('paint', [g(t0), g(t1)], 0.1, 0xeef0f0, 5)
            if t0 == 0: k.tube('paint', [g(0), g(sleeve / L)], 0.15, 0x3f4a50, 6)
        # the fence between the tracks and the lane, met from both sides
        w = [s for s in np.linspace(a, b, 16)]
        for p, q in zip(w, w[1:]):
            p, q = max(p, FROM + 5), min(q, TO - 5)
            S.wall(T(p, FENCE), T(q, FENCE), top=max(Y(p), Y(q)) + 1.1, low=min(Y(p), Y(q)) - 1.0, both=True)
        k.shade(reach=2.2, rays=20, strength=0.7)
        S.save({'bridge': k, 'a fine': fa, 'b fine': fb})


if __name__ == '__main__':
    main()
