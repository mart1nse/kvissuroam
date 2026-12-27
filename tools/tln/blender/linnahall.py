"""Linnahall in Blender: the whole limestone hill of a building, from its south stairs over the promenade's roof and the two
walkways across the halls down to the low wings by the sea (Martin, 22 Dec 2026: "start blender revamp also in tallinn ... go
over all the POI points and all what has been created by hand previously").

The shape is the Land Board's laser model of it (LOD2, base 185): read in the building's own frame, 0.0806 rad off north, every
edge of it lies on a line, so it is written down here as areas on a plan (AREAS: from v to v across, from s to s along, the
height at both ends) and everything else follows from that: between two areas of different height stands a wall. What the
model has not (the arches, gates, windows, the copings' broad concrete, the slabs' bands, which felt is worn, where the moss
is) is read off the slanted air photos of May 2024 from four sides, the 10 cm air photo and street photos. None of them are in
the repo.

  <python with bpy> tools/tln/blender/linnahall.py            # public/data/tln/bake/linnahall.bin

Frame: u is v (metres east of the axis' line through O), v is s (metres south along it), heights the map's own. What a car
meets stays the map's block, the ramps of src/world/tln/linnahall.js and linnahalltop.js and the tunnel of rumbi.js.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from fronts import Front
from mapdata import ground as map_ground
from parts import Kit, dim, mixed, write

parts.hold(0.6)
T, O = 0.0806, (-5262.0, 1890.0)
SN, CS = math.sin(T), math.cos(T)
STONE, CONC, CONCD, SLAB, SLAB2, BAND = 0xc3b99f, 0xa9a59a, 0x8f8b81, 0x96938b, 0x8a877f, 0xb0ada3
FELT, FELTW, SHEET, MOSS, MOSSD = 0x4c4d50, 0xa9a9a7, 0x8593a0, 0x7f7d58, 0x6b6248
STEEL, DARK, GREEN, BLUE, CREAM = 0x55585d, 0x2b2d31, 0x5d7f63, 0x4f94c4, 0xd9d2b4
FINE = {'ashlar': 0.72, 'slabs': 1.83, 'boards': 2.0}

_g = {}
def gr(u, v):
    """The map's ground under a place of the plan."""
    k = (round(u * 2), round(v * 2))
    if k not in _g: a, b = k[0] / 2, k[1] / 2; _g[k] = map_ground(O[0] + SN * b + CS * a, O[1] + CS * b - SN * a)
    return _g[k]


# ---- the plan: (v0, v1, s0, s1, height at s0, at s1, kind); a later one lies over an earlier
AREAS = []
def area(v0, v1, s0, s1, y, kind, y1=None): AREAS.append((v0, v1, s0, s1, y, y if y1 is None else y1, kind))

RAMP = (209.0, 225.4)                                         # the south stairs' head and foot
area(-19.1, 36.5, 64, RAMP[0], 10.34, 'prom')
area(-19.1, -18.2, 64, RAMP[0], 11.18, 'cope'); area(35.6, 36.5, 64, RAMP[0], 11.18, 'cope')
# the rings round the halls, at the promenade's level
area(-71.4, -62.2, -62, -28, 10.4, 'ring'); area(-71.4, -13.5, -62, -55.5, 10.25, 'ring')
area(30.6, 87.2, -62, -55.5, 10.25, 'ring'); area(78.8, 87.2, -62, -28, 10.25, 'ring')
area(-70.9, -61.7, 32, 64.8, 10.45, 'ring'); area(78.9, 87.9, 32, 64.8, 10.2, 'ring')
area(30.6, 87.8, 58.3, 64.6, 10.35, 'ring'); area(-70.9, -13.5, 58.8, 64.6, 10.33, 'ring')
area(-61.7, -13.5, 58.8, 59.6, 11.0, 'cope'); area(30.6, 78.9, 58.3, 59.1, 11.0, 'cope')                    # (their edges over the courts)
area(-62.2, -13.5, -56.3, -55.5, 11.0, 'cope'); area(30.6, 78.8, -56.3, -55.5, 11.0, 'cope')
# the halls: their terraces, the roof of the lower floor, the hall's own
for V, k in (((-61, -53, -46.6, 48.9), 'terr'), ((-53, -46.2, 43.7, 48.9), 'terr'), ((70, 77.9, -46.6, 48.8), 'terr'), ((63.2, 70, 43.7, 48.8), 'terr'), ((-53, -46.2, -46.6, -41), 'terr'), ((63.2, 70, -46.6, -40.8), 'terr')): area(*V, 13.68, k)
area(-61.8, -61, -47.4, 49.8, 14.38, 'cope'); area(-61.8, -46.2, 48.9, 49.8, 14.38, 'cope'); area(-61.8, -45.4, -47.4, -46.6, 14.38, 'cope'); area(-46.2, -45.4, -46.6, -41, 14.38, 'cope')
area(77.9, 78.8, -47.4, 49.6, 14.32, 'cope'); area(63.2, 78.8, 48.8, 49.6, 14.32, 'cope'); area(62.4, 78.8, -47.4, -46.6, 14.32, 'cope'); area(62.4, 63.2, -46.6, -40.8, 14.32, 'cope')
area(-53, -13.5, -41, 43.7, 16.0, 'low'); area(-47, -13.5, -35.1, 38, 18.85, 'felt')
area(30.6, 70, -40.8, 43.7, 15.98, 'low'); area(30.6, 64, -35.1, 37.9, 18.85, 'felt')
# between the walkways, north to south
area(-3.5, 20.3, -62, -61.2, 11.1, 'cope'); area(-3.5, 20.3, -61.2, -46.6, 10.3, 'yard'); area(-3.5, 20.3, -46.6, -35.1, 15.5, 'yard')
area(-3.5, 20.3, -46.6, -45.8, 15.95, 'cope'); area(-3.5, 20.3, -35.1, 37.9, 18.85, 'felt'); area(-4.4, 21.3, 7.1, 31.8, 22.76, 'sheet')
area(-3.5, 20.3, 37.9, 49.4, 15.56, 'yard'); area(-3.5, 20.3, 48.6, 49.4, 16.1, 'cope')
area(-3.5, 20.3, 49.4, 64, 10.33, 'prom'); area(4.1, 12.7, 49.4, 70.4, 11.12, 'cope'); area(4.9, 11.9, 49.4, 69.6, None, 'open')
# the wings by the sea
area(-19.4, -4.6, -170, -83.1, 5.52, 'wing'); area(20.8, 35.7, -170, -83.2, 5.42, 'wing')
# the stairwells down through the promenade's roof, and the way down between the south stairs
for v in (-13.3, 21.6):
    area(v, v + 9.9, 162.4, 173, 11.22, 'cope'); area(v + 0.85, v + 9.05, 163.3, 173, 10.34, 'open')
# the two walkways: (walk, its parapets, the wing's width), and their knots along s from the south: a flight, a landing, a flight ...
SPINES = [((-12.6, -4.5), (-13.5, -12.6), (-4.5, -3.5), (-18.7, -4.6)), ((21.3, 29.5), (20.3, 21.3), (29.5, 30.6), (21.3, 35.7))]
KNOTS = [[(72.2, 10.34), (65.3, 13.8), (54.2, 13.8), (50.3, 15.6), (47.7, 15.6), (37.8, 20.58), (-35.0, 20.5), (-44.7, 15.56), (-47.2, 15.56), (-50.7, 13.68), (-62.8, 13.68), (-68.9, 10.4), (-73.9, 10.4), (-83.1, 5.52)],
         [(72.0, 10.34), (65.3, 13.65), (54.2, 13.75), (50.0, 15.5), (47.4, 15.5), (38.0, 20.58), (-35.2, 20.5), (-44.9, 15.46), (-47.0, 15.46), (-50.9, 13.6), (-62.6, 13.6), (-69.0, 10.24), (-74.2, 10.24), (-83.2, 5.42)]]
FLIGHTS = []                                                  # (v0, v1, foot s, foot y, head s, head y)
for (walk, a, b, arm), K in zip(SPINES, KNOTS):
    for i, ((sa, ya), (sb, yb)) in enumerate(zip(K, K[1:])):  # (sa is the southern end)
        W = arm if i >= len(K) - 3 else walk
        area(*W, sb, sa, yb, 'flight' if i % 2 == 0 else 'walk', ya)
        if i % 2 == 0: FLIGHTS.append((*W, *((sa, ya, sb, yb) if ya < yb else (sb, yb, sa, ya))))
        if i < len(K) - 3:
            for p in (a, b): area(*p, sb, sa, yb + 0.86, 'cope', ya + 0.86)
        else:                                                 # (the last landing and flight are as wide as the wing: a low wall each side)
            w = walk[0] < 0
            for p in ((arm[0] - 0.7, arm[0]), (arm[1], arm[1] + 0.9)) if w else ((arm[0] - 1.0, arm[0]), (arm[1], arm[1] + 0.7)): area(*p, sb, sa, yb + 0.72, 'cope', ya + 0.72)
# the south stairs with their flanks (two landings, as the model has them)
FL = [(RAMP[0], 11.18), (212.6, 9.0), (214.6, 8.85), (217.6, 6.95), (219.6, 6.8), (224.6, 3.9)]
for v0, v1 in ((-19.1, 4.9), (11.9, 36.5)):
    for (sa, ya), (sb, yb) in zip(FL, FL[1:]):
        for a in (v0, v1 - 0.85): area(a, a + 0.85, sa, sb, ya, 'cope', yb)
STAIR_V = ((-18.25, 4.05), (12.75, 35.65))

# ---- the plan cut into cells
def cuts(vals):
    out = []
    for x in sorted(vals):
        if not out or x - out[-1] > 0.011: out.append(x)
    return out
VS, SS = cuts({x for a in AREAS for x in a[:2]}), cuts({x for a in AREAS for x in a[2:4]})
near = lambda L, x: min(range(len(L)), key=lambda i: abs(L[i] - x))
CELL = [[-1] * (len(SS) - 1) for _ in range(len(VS) - 1)]
for n, a in enumerate(AREAS):
    for i in range(near(VS, a[0]), near(VS, a[1])):
        for j in range(near(SS, a[2]), near(SS, a[3])): CELL[i][j] = n
def at(i, j): return CELL[i][j] if 0 <= i < len(VS) - 1 and 0 <= j < len(SS) - 1 else -1
def level(n, s):
    a = AREAS[n]
    return a[4] if a[4] is None else a[4] + (a[5] - a[4]) * (s - a[2]) / (a[3] - a[2])
kind = lambda n: AREAS[n][6] if n >= 0 else 'open'
open_ = lambda n: n < 0 or AREAS[n][4] is None

# ---- colours that change from place to place, smoothly
def noise(u, v, k, seed=0):
    """Smooth, 0 to 1, k metres from one swell to the next."""
    u, v = u / k + seed * 17.3, v / k - seed * 9.1; i, j = math.floor(u), math.floor(v); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def slabs(moss=0.3, col=SLAB):
    """Old paving: grey, paler where feet go, moss and earth in stretches."""
    def f(u, v, y):
        m = max(0.0, min(1.0, (noise(u, v, 7, 1) * 0.65 + noise(u, v, 2.6, 2) * 0.35 - (1 - moss)) / 0.22))
        c = dim(col, 0.8 + 0.34 * noise(u, v, 8, 3) + 0.12 * (noise(u, v, 2.2, 4) - 0.5))
        return mixed(c, mixed(MOSS, MOSSD, noise(u, v, 3.3, 5)), 0.72 * m)
    return f


def conc(col=CONC, a=0.09):
    """Cast concrete: rain has run down it, no two sections the same."""
    return lambda u, v, y: dim(col, 1 - a + 2 * a * (0.6 * noise(u + v, y * 2 + v * 0.3, 4.4, 6) + 0.4 * noise(u, v + y, 1.7, 7)))


def felt(worn):
    """Roofing felt; worn (u, v) -> how much of its top has gone white, 0 to 1."""
    def f(u, v, y):
        w = worn(u, v); t = noise(u, v * 0.4, 1.1, 8) * 0.55 + noise(u * 0.5, v, 2.3, 9) * 0.45
        return mixed(dim(FELT, 0.9 + 0.22 * noise(u, v, 6, 10)), FELTW, max(0.0, min(0.85, (t - (1 - w) * 0.85) / 0.22)))
    return f


# ---- the kits: one a stretch of the building, each about its own middle (u, v), and the small things of each
class At(Kit):
    def __init__(self, o): super().__init__(0.0, seed=5, fine=FINE); self.at = o
    def face(self, part, pts, col, out, lit=False, uv=None):
        a, b = self.at
        super().face(part, [(p[0] - a, p[1] - b, p[2]) for p in pts], (lambda u, v, y: col(u + a, v + b, y)) if callable(col) else col, out, lit, uv)
    def _smooth(self, part, pts, nors, cols): a, b = self.at; super()._smooth(part, [(p[0] - a, p[1] - b, p[2]) for p in pts], nors, cols)


AT = {'north': (8, -120), 'hall': (8, 0), 'south': (8, 140)}
K = {n: At(o) for n, o in AT.items()}; F = {n: At(o) for n, o in AT.items()}
of = lambda s, k=K: k['north' if s < -83.15 else 'hall' if s < 64 else 'south']
R = random.Random(11)


def spans(a, b, step, grid=False):
    """a to b in pieces of about step; grid: cut on a grid all areas share."""
    if grid: c = [a, *[x * step for x in range(math.ceil(a / step + 1e-6), math.ceil(b / step - 1e-6))], b]; c = [x for i, x in enumerate(c) if i in (0, len(c) - 1) or (x - a > 0.3 and b - x > 0.3)]; return list(zip(c, c[1:]))
    n = max(1, round((b - a) / step)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]


# ---------------------------------------------------------------- walls
P = {'s': lambda c, t, o, out: (c + out * o, t), 'v': lambda c, t, o, out: (t, c + out * o)}
NRM = {'s': lambda out: (out, 0, 0), 'v': lambda out: (0, out, 0)}
ALONG = {'s': (0, 1, 0), 'v': (1, 0, 0)}
def panel(k, part, ax, c, out, t0, t1, b0, b1, y0, y1, o, col, step=5.0):
    """A stretch of a wall between two lines (heights b0 to b1 below, y0 to y1 above), o metres out."""
    N = NRM[ax](out); L = lambda t, a, b: a + (b - a) * (t - t0) / (t1 - t0)
    for a, b in spans(t0, t1, step):
        q = [(*P[ax](c, a, o, out), L(a, b0, b1)), (*P[ax](c, b, o, out), L(b, b0, b1)), (*P[ax](c, b, o, out), L(b, y0, y1)), (*P[ax](c, a, o, out), L(a, y0, y1))]
        if q[2][2] - q[1][2] < 0.004: q = [q[0], q[1], q[3]] if q[3][2] - q[0][2] > 0.004 else None
        elif q[3][2] - q[0][2] < 0.004: q = q[:3]
        if q: k.face(part, q, col, N)


def coping(k, ax, c, out, t0, t1, y0, y1, h, p, col=None, e0=True, e1=True):
    """The broad concrete edge every wall here has: h high, p proud, cast in sections."""
    N = NRM[ax](out); D = ALONG[ax]; a, b = t0 - (p if e0 else 0), t1 + (p if e1 else 0); sl = (y1 - y0) / max(1e-6, t1 - t0)
    Y = lambda t: y0 + sl * (min(max(t, t0), t1) - t0)
    for i, (q0, q1) in enumerate(spans(a, b, 4.6)):
        f = 0.93 + 0.14 * noise(c * 0.7 + out, q0, 3.1, 12); cc = conc(dim(col or CONC, f)); A, B = Y(q0), Y(q1)
        X = lambda t, o, y: (*P[ax](c, t, o, out), y)
        k.face('concrete', [X(q0, p, A - h), X(q1, p, B - h), X(q1, p, B), X(q0, p, A)], lambda u, v, y, cc=cc: cc(u, v, y) if y > min(A, B) - h * 0.5 else dim(cc(u, v, y), 0.84), N)
        k.face('concrete', [X(q0, 0, A), X(q1, 0, B), X(q1, p, B), X(q0, p, A)], cc, (0, 0, 1))
        k.face('concrete', [X(q0, 0, A - h), X(q1, 0, B - h), X(q1, p, B - h), X(q0, p, A - h)], dim(CONCD, 0.8), (0, 0, -1))
        if i and h > 0.5: x = q0; F_ = of(x if ax == 's' else c, F); F_.face('concrete', [X(x - 0.018, p + 0.006, A - h + 0.02), X(x + 0.018, p + 0.006, A - h + 0.02), X(x + 0.018, p + 0.006, A - 0.01), X(x - 0.018, p + 0.006, A - 0.01)], dim(CONCD, 0.55), N)
    for t, sg, on in ((a, -1, e0), (b, 1, e1)):
        if on: X = lambda o, y: (*P[ax](c, t, o, out), y); k.face('concrete', [X(0, Y(t) - h), X(p, Y(t) - h), X(p, Y(t)), X(0, Y(t))], conc(), tuple(sg * q for q in D))


def stone(foot0, foot1, t0, t1, ax):
    """The limestone's colour: darker at its foot, streaks and pale stretches along it."""
    def f(u, v, y):
        t = v if ax == 's' else u; g = foot0 + (foot1 - foot0) * (t - t0) / max(1e-6, t1 - t0); h = max(0.0, y - g)
        return dim(mixed(STONE, 0xa9a390, 0.55 * noise(t, y, 6.5, 13)), (0.74 + 0.26 * min(1, h / 1.0) ** 0.6) * (0.93 + 0.13 * noise(t, y * 1.6, 3.2, 14)))
    return f


HOLES = []                                                    # (ax, c, out, where along it, w, y0, y1, rise or 0, depth, what fills it)
def hole(ax, c, out, t, w, y0, y1, rise, depth, fill): HOLES.append((ax, c, out, t, w, y0, y1, rise, depth, fill))


PIECES = {}                                                   # (ax, c, out) -> [[t0, t1, its foot at both, its top at both, the high area's kind, the low one's]...]
def wall(ax, c, out, *q): PIECES.setdefault((ax, round(c, 2), out), []).append(q)


def edge_of(H, hk, lk):
    """How high the concrete edge on a wall is, and how far it stands out."""
    if hk == 'low': return (0.7, 0.12) if lk in ('terr', 'yard') else (1.6, 0.55)               # (the lower roof's: a deep one over the courts)
    if hk == 'cope' and lk == 'cope': return 0.3, 0.01
    return (0.3, 0.045) if H < 1.45 else (0.95, 0.1)


def raise_wall(ax, c, out, t0, t1, lo0, lo1, hi0, hi1, hk, lk, edge_only=False):
    """The wall between a high area and a low one (or the ground)."""
    H = max(hi0 - lo0, hi1 - lo1)
    if H < 0.03: return
    k = of((t0 + t1) / 2 if ax == 's' else c)
    if H < 0.5: panel(k, 'concrete', ax, c, out, t0, t1, lo0 - 0.05, lo1 - 0.05, hi0, hi1, 0, conc(CONCD)); return
    if hk in ('felt', 'sheet'):                               # the roof blocks: smooth concrete under a thin edge
        panel(k, 'concrete', ax, c, out, t0, t1, lo0 - 0.05, lo1 - 0.05, hi0 - 0.3, hi1 - 0.3, 0, conc(0xa7a399)); coping(k, ax, c, out, t0, t1, hi0, hi1, 0.34, 0.09, CONCD); return
    h, p = edge_of(H, hk, lk); col = stone(lo0, lo1, t0, t1, ax)
    if edge_only: pass
    elif H < 1.45: panel(k, 'ashlar', ax, c, out, t0, t1, lo0 - 0.05, lo1 - 0.05, hi0 - h, hi1 - h, 0, col)
    else:
        m0, m1 = min(lo0 + 0.9, hi0 - h), min(lo1 + 0.9, hi1 - h)
        panel(k, 'ashlar', ax, c, out, t0, t1, lo0 - 0.3, lo1 - 0.3, m0, m1, 0, col); panel(k, 'ashlar', ax, c, out, t0, t1, m0, m1, hi0 - h, hi1 - h, 0, col)
    coping(k, ax, c, out, t0, t1, hi0, hi1, h, p)


def raise_walls():
    """All of them; those an opening goes through together, as one front with the opening cut out."""
    for (ax, c, out), L in PIECES.items():
        L.sort(); took = set()
        for i, q in enumerate(HOLES):
            if q[0] != ax or abs(q[1] - c) > 0.35 or q[2] != out or i in used: continue
            g = {n for n, z in enumerate(L) if z[1] > q[3] - q[4] / 2 - 0.3 and z[0] < q[3] + q[4] / 2 + 0.3 and max(z[4] - z[2], z[5] - z[3]) > 1.45}
            if not g or L[min(g)][0] > q[3] - q[4] / 2 or L[max(g)][1] < q[3] + q[4] / 2: continue
            mine = [i]                                        # (and every other opening in the same pieces)
            grown = True
            while grown:
                grown = False
                for j, z in enumerate(HOLES):
                    if j in mine or j in used or z[0] != ax or abs(z[1] - c) > 0.35 or z[2] != out: continue
                    r = {n for n, w in enumerate(L) if w[1] > z[3] - z[4] / 2 - 0.3 and w[0] < z[3] + z[4] / 2 + 0.3 and max(w[4] - w[2], w[5] - w[3]) > 1.45}
                    if r & g: g |= r; mine.append(j); grown = True
            G = [L[n] for n in sorted(g)]; took |= g; used.update(mine)
            tops, foot = [], []
            for z in G:
                h, _ = edge_of(max(z[4] - z[2], z[5] - z[3]), z[6], z[7]); tops += [(z[0], z[4] - h), (z[1], z[5] - h)]; foot += [(z[0], z[2]), (z[1], z[3])]
                raise_wall(ax, c, out, *z, edge_only=True)
            f = front(ax, c, out, tops, foot)
            for j in mine: HOLES[j][9](f, HOLES[j])
            f.done(ends='', cap=False)
        for n, z in enumerate(L):
            if n not in took: raise_wall(ax, c, out, *z)
    for i, q in enumerate(HOLES):
        if i not in used: print('no wall for', q[:7], q[9].__name__)


def front(ax, c, out, tops, foot):
    """A Front standing on several pieces of a wall: tops, foot [(along, height)...]."""
    d = (0, -out) if ax == 's' else (out, 0)                  # (a on the left of whoever stands before it)
    fwd = (d[1] if ax == 's' else d[0]) > 0; t0, t1 = tops[0][0], tops[-1][0]
    e = lambda t: (c, t) if ax == 's' else (t, c)
    a, b = (e(t0), e(t1)) if fwd else (e(t1), e(t0))
    where = lambda t: (t - t0) if fwd else (t1 - t)
    put = lambda Q: [(where(t), y) for t, y in (Q if fwd else Q[::-1])]
    G = put(foot)
    def yg(s):
        for (s0, y0), (s1, y1) in zip(G, G[1:]):
            if s <= s1: return y0 + (y1 - y0) * (s - s0) / max(1e-6, s1 - s0)
        return G[-1][1]
    m = (t0 + t1) / 2 if ax == 's' else c
    f = Front(of(m), a, b, put(tops), min(y for _, y in foot) - 0.3, STONE, 'ashlar', proud=0.0, yg=yg, foot=0.74, seed=round(abs(c) * 10 + abs(t0)))
    f.where, f.fine = where, of(m, F)
    return f


def rim(f, o, w=0.42, p=0.07, col=None):
    """The ring of stone set round an arch."""
    f.casing(o, w, col or dim(STONE, 0.93), p, 'concrete')


# what fills the openings
def louvres(f, q):
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], 'round', q[7], q[8], reveal=CONCD); rim(f, o, 0.3)
    f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], q[8], DARK, 'concrete')
    n = 5
    for i in range(n):
        y = o['y0'] + 0.12 + (o['y1'] - o['y0'] - 0.2) * i / n; h = min(1.0, (y + 0.2 - o['sp']) / q[7]); w = o['w'] / 2 * math.sqrt(max(0.0, 1 - max(0.0, h) ** 2)) - 0.02
        if w > 0.3: f.quad('concrete', [(o['s'] - w, -0.12, y), (o['s'] + w, -0.12, y), (o['s'] + w, -0.4, y + 0.3), (o['s'] - w, -0.4, y + 0.3)], CONC, (*f.n, 0.8)); f.quad('concrete', [(o['s'] - w, -0.12, y - 0.06), (o['s'] + w, -0.12, y - 0.06), (o['s'] + w, -0.12, y), (o['s'] - w, -0.12, y)], dim(CONC, 1.05), (*f.n, 0))


def void(f, q):
    """An archway into the dark under the walkway."""
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], 'round', q[7], q[8]); rim(f, o)
    f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], q[8], lambda u, v, y: 0x24262a if y > q[5] + 1 else 0x34353a, 'concrete')


def gate(f, q):
    """A round arch behind green and cream bars."""
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], 'round', q[7], q[8]); rim(f, o)
    f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], q[8], 0x2c2f33, 'concrete'); n = round(o['w'] / 0.34)
    f.bars(o, q[8] - 0.1, q[8] - 0.2, GREEN, [(o['s0'] + o['w'] * i / 4, 0.12) for i in range(1, 4)], [(o['sp'], 0.12), ((o['y0'] + o['sp']) / 2, 0.1)], 0.12)
    for i in range(1, n): s = o['s0'] + o['w'] * i / n; f.fine.face('metal', [f.P(s - 0.03, 0.14 - q[8], o['y0'] + 0.1), f.P(s + 0.03, 0.14 - q[8], o['y0'] + 0.1), f.P(s + 0.03, 0.14 - q[8], f.headat(o, s) - 0.1), f.P(s - 0.03, 0.14 - q[8], f.headat(o, s) - 0.1)], CREAM if i % 2 else GREEN, (*f.n, 0))


def bays(f, q):
    """The long opening beside Rumbi's: square posts, boards shut behind them."""
    s, w = f.where(q[3]), q[4]; o = f.cut(s, w, q[5], q[6], None, 0, q[8], reveal=CONCD); D = q[8]; n = round(w / 4.8)
    f.box('concrete', o['s0'] - 0.1, o['s1'] + 0.1, 0, 0.1, q[6], q[6] + 0.9, conc(), '')
    for i in range(1, n): x = o['s0'] + w * i / n; f.box('concrete', x - 0.28, x + 0.28, -D, -0.05, q[5], q[6], conc(), 'b')
    for i in range(n):
        a, b = o['s0'] + w * i / n, o['s0'] + w * (i + 1) / n; c = (0x3f4246, 0x4a4b49, 0x44413c)[i % 3]
        f.pane(o, a, b, q[5], q[5] + 2.6, D - 0.06, dim(c, 1.25), 'boards'); f.pane(o, a, b, q[5] + 2.6, q[6], D, 0x26282c, 'concrete')
        f.box('metal', a, b, -D + 0.02, -D + 0.1, q[5] + 2.56, q[5] + 2.66, STEEL, 'b')


def door(f, q):
    """A round-headed steel door, a small one."""
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], 'round', q[7], q[8]); rim(f, o, 0.24, 0.05); c = 0x8f9aa6
    f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], q[8], c, 'metal'); f.bars(o, q[8], q[8] - 0.05, dim(c, 0.85), [(o['s'], 0.05)], [(o['sp'], 0.08)], 0.07)


def grille(f, q):
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], None, 0, 0.2, reveal=CONCD); f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.2, DARK, 'metal')
    for i in range(4): y = q[5] + (q[6] - q[5]) * (i + 0.3) / 4; f.quad('metal', [(o['s0'], -0.05, y), (o['s1'], -0.05, y), (o['s1'], -0.17, y + 0.14), (o['s0'], -0.17, y + 0.14)], STEEL, (*f.n, 0.8))


def windows(f, q):
    """The halls' long row of windows in deep concrete frames; what is under them is limestone."""
    n = round(q[4] / 2.15); a = f.where(q[3]) - q[4] / 2; w = q[4] / n
    f.box('concrete', a - 0.3, a + q[4] + 0.3, 0, 0.16, q[5] - 0.5, q[5] - 0.18, conc(), '')
    for i in range(n):
        s = a + w * (i + 0.5); o = f.cut(s, 1.42, q[5], q[6], None, 0, 0.34, reveal=CONCD); f.casing(o, 0.2, conc(), 0.14, 'concrete', True)
        if i % 5 == 3: f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.3, 0x8f897b, 'boards')
        else: f.glaze(o, 0.34, tone=(0x3b444d, 0x2f363d, 0x4b565f)[i % 3], lit=False, curtain=False)
        f.bars(o, 0.34, 0.27, 0x6e6a62, [(s, 0.07)], [(o['y0'] + 1.9, 0.07)], 0.07)


# ---- open since 27 Dec 2026 (Martin: "make them possible to drive into"): what is behind each is linnahallin.py's, and it reads these figures.
WAYS = (-25.2, 43.4)                                          # the ways in under the ring on the town's side (u), 9.6 wide,
NWAY = (((-30.0, -20.4), (-31.7, -23.3)), ((38.6, 48.2), (40.8, 49.2)))       # and on the sea's: the opening in the ring, the arch to the court behind it
ARCHES, ARCH_HEAD = ((46.4, 4.9), (54.1, 7.9)), 8.2           # the archways under the walkways: along where, how wide; doors to this height, glass over them
NDOORS, NHEAD = (-29.4, 46.4), 8.2                            # the doors from the northern courts, under the row of windows (guessed)
ICE_GATE = (152.0, 7.0, 7.6)                                  # the ice hall's gates in the promenade's two long walls: where along, how wide, to what height (guessed)


def opened(f, q):
    """A way in that stands open: nothing in it, a concrete frame round it."""
    o = f.cut(f.where(q[3]), q[4], q[5], q[6], 'round' if q[7] else None, q[7], q[8], reveal=None if q[7] else CONCD, floor=False)
    if q[7]: rim(f, o)
    else:
        f.box('concrete', o['s0'] - 0.45, o['s1'] + 0.45, 0, 0.12, q[6], q[6] + 0.8, conc(), '')
        for a, b in ((o['s0'] - 0.45, o['s0']), (o['s1'], o['s1'] + 0.45)): f.box('concrete', a, b, 0, 0.12, q[5], q[6], conc(), 'b')
    return o


def archdoor(f, q):
    """An archway with its doors folded away: open to ARCH_HEAD, glass in bronze bars in the arch's head."""
    o = opened(f, q); D = q[8] * 0.6; h = ARCH_HEAD
    f.box('concrete', o['s0'], o['s1'], -D - 0.3, -D, h, h + 0.35, CONCD, '')
    f.pane(o, o['s0'], o['s1'], h + 0.35, o['y1'], D + 0.1, lambda u, v, y: 0x8a7a58 if y < h + 1.2 else 0x6d6350, 'glass'); n = round(o['w'] / 1.3)
    f.bars(o, D + 0.1, D, dim(0x6b5836, 0.9), [(o['s0'] + o['w'] * i / n, 0.07) for i in range(1, n)], [(h + 1.5, 0.07)], 0.09)


used = set()
for side, out in ((-13.5, -1), (30.6, 1)):                    # into the courts, under the walkways
    hole('s', side, out, 46.4, 4.9, 4.4, 10.9, 2.45, 0.3, archdoor); hole('s', side, out, 54.1, 7.9, 4.4, 11.6, 3.95, 0.3, archdoor)
    hole('s', side, out, -58.6, 4.8, 10.25, 12.75, 2.4, 0.5, louvres)
for side, out in ((-3.5, 1), (20.3, -1)): hole('s', side, out, -58.0, 4.8, 10.3, 12.8, 2.4, 0.5, louvres)
for v in (-57.4, 73.6): hole('v', 49.8 if v < 0 else 49.6, 1, v, 7.6, 5.4, 9.6, 3.8, 0.7, gate)
for v in (-27.5, 45): hole('v', -55.5, 1, v, 8.4, 4.4, 9.2, 4.2, 0.3, opened)
for v, w in zip(WAYS, (58.8, 58.3)): hole('v', 64.6, 1, v, 9.6, 4.2, 8.9, 0, 0.3, opened); hole('v', w, -1, v, 9.6, 4.2, 8.9, 0, 0.3, opened); hole('v', -62, -1, v, 9.6, 4.2, 8.9, 0, 0.3, opened)
for v in NDOORS: hole('v', -41 if v < 0 else -40.8, -1, v, 7.2, 4.2, NHEAD, 0, 0.3, opened)
for v, w in ((-24.4, 20.6), (41.2, 20.6)): hole('v', 43.7, 1, v, w, 9.3, 11.9, 0, 0, windows)
for v, w in ((-29.4, 30.1), (46.4, 30.1)): hole('v', -41 if v < 0 else -40.8, -1, v, w, 9.3, 11.9, 0, 0, windows)
TUN = (171.62, 181.62)                                        # Rumbi's opening (rumbi.js) along the two long walls
for side, out in ((-19.1, -1), (36.5, 1)):
    hole('s', side, out, 168.8, 3.6, 3.0, 8.6, 1.8, 0.9, void); hole('s', side, out, 189.6, 14.4, 3.0, 8.3, 0, 0.75, bays); hole('s', side, out, 201.2, 3.6, 3.0, 8.6, 1.8, 0.9, void)
    for s in (82, 104, 126, 148): hole('s', side, out, s, 0.55, 8.35, 9.05, 0, 0, grille)
    for s in (117, 119.2): hole('s', side, out, s, 1.7, 3.6, 6.4, 0.85, 0.3, door)
    hole('s', side, out, ICE_GATE[0], ICE_GATE[1], 3.2, ICE_GATE[2], 0, 0.3, opened)
    hole('s', side, out, (TUN[0] + TUN[1]) / 2, TUN[1] - TUN[0], 2.0, 7.97, 0, 0.6, lambda f, q: f.cut(f.where(q[3]), q[4], q[5], q[6], None, 0, q[8], reveal=CONCD, floor=False))
    for s, w, y in ((211.8, 1.5, 5.4), (215.6, 1.2, 5.0)): hole('s', side, out, s, w, 3.0, y, w / 2, 0.3, door)
for o, out in ((TUN[0], 1), (TUN[1], -1)): panel(K['south'], 'ashlar', 'v', o, out, -19.05, 36.5, 1.9, 1.9, 8.0, 8.0, 0, stone(3.27, 3.27, 0, 1, 'v'))

# every edge of the plan where the height changes
def runs():
    """(axis, where, from, to, the area before it, the one after), each as long as both stay the same."""
    for i in range(len(VS)):
        j = 0
        while j < len(SS) - 1:
            a, b, j0 = at(i - 1, j), at(i, j), j
            while j < len(SS) - 1 and at(i - 1, j) == a and at(i, j) == b: j += 1
            if a != b: yield 's', VS[i], SS[j0], SS[j], a, b
    for j in range(len(SS)):
        i = 0
        while i < len(VS) - 1:
            a, b, i0 = at(i, j - 1), at(i, j), i
            while i < len(VS) - 1 and at(i, j - 1) == a and at(i, j) == b: i += 1
            if a != b: yield 'v', SS[j], VS[i0], VS[i], a, b


def heights(ax, c, t0, t1, n, out):
    """An area's height at both ends of an edge; open ground: the map's, a little out from the wall."""
    if not open_(n): return (level(n, t0), level(n, t1)) if ax == 's' else (level(n, c),) * 2
    return tuple(gr(*(P[ax](c, t, 0.9, out))) for t in (t0, t1))


for ax, c, t0, t1, a, b in runs():
    A, B = heights(ax, c, t0, t1, a, -1), heights(ax, c, t0, t1, b, 1)
    d0, d1 = A[0] - B[0], A[1] - B[1]
    if abs(d0) < 0.02 and abs(d1) < 0.02: continue
    if (open_(a) and d0 + d1 > 0) or (open_(b) and d0 + d1 < 0): continue            # (a bank that lies higher than what it lies against)
    # (where the two cross, each has its own wall)
    x = t0 + (t1 - t0) * d0 / (d0 - d1) if d0 * d1 < -1e-6 else None
    mid = lambda H: H[0] + (H[1] - H[0]) * (x - t0) / (t1 - t0)
    for u0, u1, q in ([(t0, t1, d0 + d1)] if x is None else [(t0, x, d0), (x, t1, d1)]):
        if u1 - u0 < 0.02: continue
        h = lambda H, t: H[0] + (H[1] - H[0]) * (t - t0) / (t1 - t0)
        hi, lo, out, hn, ln = (A, B, 1, a, b) if q > 0 else (B, A, -1, b, a)
        if open_(ln) and ax == 's' and u1 - u0 > 14 and abs(lo[0] - lo[1]) > 0.6 or (open_(ln) and u1 - u0 > 24 and not any(z[0] == ax and abs(z[1] - c) < 0.35 for z in HOLES)):
            for e0, e1 in spans(u0, u1, 12):                 # (along a bank: in lengths, each on its own ground)
                g0, g1 = (gr(*(P[ax](c, t, 0.9, out))) for t in (e0, e1)); wall(ax, c, out, e0, e1, g0, g1, h(hi, e0), h(hi, e1), kind(hn), kind(ln))
            continue
        wall(ax, c, out, u0, u1, h(lo, u0), h(lo, u1), h(hi, u0), h(hi, u1), kind(hn), kind(ln))
raise_walls()

# ---------------------------------------------------------------- what lies on top
BANDS = {n: ([], []) for n in range(len(AREAS))}              # (an area's pale strips: across v, along s)
PROM = ([(-14.0, -13.2), (-5.6, -4.8), (19.6, 20.4), (28.4, 29.2)], [(x, x + 0.85) for x in (77.6 + 6.15 * i for i in range(20))])
WALK = ([], [(x, x + 0.5) for x in [-32 + 4.6 * i for i in range(15)]] + [(57.2, 57.7), (61.2, 61.7), (-54.2, -53.7), (-58.4, -57.9)])
TERR = ([], [(x, x + 0.6) for x in [-44 + 5.9 * i for i in range(16)]])


def lie(k, area_, u0, u1, v0, v1):
    n, kd = area_, kind(area_); Y = lambda s: level(n, s); q = lambda a, b, c, d: [(a, c, Y(c)), (b, c, Y(c)), (b, d, Y(d)), (a, d, Y(d))]; UP = (0, 0, 1)
    if kd == 'cope':
        long_v = u1 - u0 > v1 - v0
        for a, b in (spans(u0, u1, 4.6) if long_v else [(u0, u1)]):
            for c, d in ([(v0, v1)] if long_v else spans(v0, v1, 4.6)): k.face('concrete', q(a, b, c, d), conc(dim(CONC, 0.9 + 0.16 * noise(a, c, 2.9, 15))), UP)
    elif kd in ('prom', 'walk', 'terr', 'ring', 'yard', 'wing'):
        bv, bs = PROM if kd == 'prom' and v0 > 63 else WALK if kd == 'walk' and u1 - u0 < 9 else TERR if kd == 'terr' else ((), ())
        tone = slabs({'prom': 0.24, 'walk': 0.2, 'terr': 0.62, 'ring': 0.42, 'yard': 0.6, 'wing': 0.3}[kd], SLAB if kd != 'walk' else 0x9d9a91)
        cu = cuts([u0, u1, *[x for b in bv for x in b if u0 < x < u1], *[x for x, _ in spans(u0, u1, 2.7, True)]]); cv = cuts([v0, v1, *[x for b in bs for x in b if v0 < x < v1], *[x for x, _ in spans(v0, v1, 2.7, True)]])
        for a, b in zip(cu, cu[1:]):
            for c, d in zip(cv, cv[1:]):
                m, w = (a + b) / 2, (c + d) / 2; band = any(x0 < m < x1 for x0, x1 in bv) or any(x0 < w < x1 for x0, x1 in bs)
                k.face('concrete' if band else 'slabs', q(a, b, c, d), (lambda u, v, y: mixed(tone(u, v, y), BAND, 0.75)) if band else tone, UP)
    elif kd in ('felt', 'low', 'sheet'):
        if kd == 'sheet': f = lambda u, v, y: dim(mixed(SHEET, 0x6f7a84, noise(u, v, 5, 16)), 0.9 + 0.2 * noise(u, v, 1.6, 17))
        elif kd == 'low': pale = u0 > 0; f = felt((lambda u, v: 0.82) if pale else (lambda u, v: 0.34 + 0.3 * (v > 39)))
        elif u0 < -20: f = felt(lambda u, v: 0.62 if (-45.5 < u < -40.5 and -13 < v < 24) or (-32 < u < -19 and 14 < v < 32) else 0.12 + 0.12 * (u > -34))
        elif u0 > 28: f = felt(lambda u, v: 0.86 if v < -22 and u < 55.5 else 0.6 if (v < 0 and u < 47) or (u > 47 and -14 < v < 12) else 0.2)
        else: f = (lambda u, v, y: dim(0x9aa0a4, 0.92 + 0.14 * noise(u * 3, v * 0.2, 1.2, 18))) if v1 < 6.9 and False else felt(lambda u, v: 0.9 if v > 33 else 0.08 if v < -21.5 else 0.62)
        for a, b in spans(u0, u1, 1.7):
            for c, d in spans(v0, v1, 1.7): k.face('concrete', q(a, b, c, d), f, UP)


for n in range(len(AREAS)):
    if open_(n) or kind(n) == 'flight': continue
    todo = {(i, j) for i in range(len(VS) - 1) for j in range(len(SS) - 1) if CELL[i][j] == n}
    while todo:                                               # (the largest rectangles its cells make, one after another)
        i, j = min(todo); j1 = j
        while (i, j1 + 1) in todo: j1 += 1
        i1 = i
        while all((i1 + 1, x) in todo for x in range(j, j1 + 1)): i1 += 1
        todo -= {(x, y) for x in range(i, i1 + 1) for y in range(j, j1 + 1)}
        # (cut where the kits meet)
        c = [SS[j], *[x for x in (-83.15, 64) if SS[j] + 0.05 < x < SS[j1 + 1] - 0.05], SS[j1 + 1]]
        for a, b in zip(c, c[1:]): lie(of((a + b) / 2), n, VS[i], VS[i1 + 1], a, b)


# ---------------------------------------------------------------- stairs
def stairs(k, v0, v1, s0, y0, s1, y1, rise=0.155, moss=0.35, wide=3.0, below=0.0):
    """Steps from a foot (s0, y0) to a head (s1, y1): treads and risers, their edges worn."""
    n = max(2, round((y1 - y0) / rise)); d = (s1 - s0) / n; r = (y1 - y0) / n; back = (0, -1 if d > 0 else 1, 0); tone = slabs(moss, 0xa19e95)
    for i in range(n):
        a, b, top = s0 + d * i, s0 + d * (i + 1), y0 + r * (i + 1); t = 0.9 + 0.2 * noise(i, v0, 1.3, 19); e = a + 0.09 * (1 if d > 0 else -1)
        for u0, u1 in spans(v0, v1, wide):
            k.face('concrete', [(u0, a, top), (u1, a, top), (u1, b, top), (u0, b, top)], lambda u, v, y: dim(tone(u, v, y), t if abs(v - a) > 0.05 else t * 1.1), (0, 0, 1), True)
            k.face('concrete', [(u0, a, top - r - below), (u1, a, top - r - below), (u1, a, top), (u0, a, top)], lambda u, v, y: dim(0x89857b, t * (0.66 if y < top - 0.01 else 1.0)), back, True)


for v0, v1, s0, y0, s1, y1 in FLIGHTS: stairs(of((s0 + s1) / 2), v0, v1, s0, y0, s1, y1)
for v0, v1 in STAIR_V:                                        # (the car's ramp goes from the street at the foot straight to the roof: the steps lie along it)
    g = gr((v0 + v1) / 2, RAMP[1] + 0.3); stairs(K['south'], v0 - 0.02, v1 + 0.02, RAMP[1], g, RAMP[0], 10.38, 0.16, 0.26)
# the way down between them: a sunk ramp to a steel gate under the promenade
k = K['south']; k.box('boards', 5.2, 11.6, RAMP[0] + 0.02, RAMP[0] + 0.1, 4.4, 7.6, lambda u, v, y: dim(0x6d7a78, 0.8 if y < 5 else 1), 'nb'); k.box('concrete', 4.95, 11.85, RAMP[0] + 0.0, RAMP[0] + 0.3, 7.6, 8.5, conc(), 'n')
# the stairwells down through the promenade's roof: walls, and steps from the south end down into the dark
for v in (-13.3, 21.6):
    a, b = v + 0.85, v + 9.05
    for x, out in ((a, 1), (b, -1)): panel(k, 'ashlar', 's', x, out, 163.3, 173, 4.6, 4.6, 10.3, 10.3, 0, stone(5.5, 5.5, 0, 1, 's'))
    panel(k, 'concrete', 'v', 163.3, 1, a, b, 4.6, 4.6, 10.3, 10.3, 0, 0x3a3b3e); stairs(k, a, b, 164.4, 4.9, 173, 10.34, 0.16, 0.3)
    for u in (a + 0.1, b - 0.1): K['south'].bar('metal', (u, 172.8, 10.3), (u, 172.8, 11.4), 0.07, 0.07, STEEL)
    for y in (10.75, 11.36): K['south'].bar('metal', (a, 172.8, y), (b, 172.8, y), 0.05, 0.05, STEEL)

# ---------------------------------------------------------------- the entrance on the sea side: a barrel of blue sheet over the doors, a dome before them
k = K['hall']
v0, v1, R0 = -3.45, 20.25, 2.55; ns = 7; nv = 15
arc = [(-62.1 - 3.2 * math.sin(math.pi / 2 * i / ns), 7.9 + R0 * math.cos(math.pi / 2 * i / ns)) for i in range(ns + 1)]
for a, b in spans(v0, v1, (v1 - v0) / nv):
    c = mixed(BLUE, 0xb9c3c8, 0.6 * noise(a, 2, 3.0, 21))
    for (s0, y0), (s1, y1) in zip(arc, arc[1:]):
        k.face('metal', [(a + 0.03, s0, y0), (b - 0.03, s0, y0), (b - 0.03, s1, y1), (a + 0.03, s1, y1)], lambda u, v, y, c=c: mixed(c, 0xc9ced0, max(0, 0.7 - abs(y - 9.6)) * 0.6), (0, -(y0 - y1) - 0.05, 0.25 + (s0 - s1)))
    F['hall'].bar('metal', (a, -65.3, 7.94), (a, -64.0, 9.8), 0.05, 0.05, dim(BLUE, 0.7))
k.box('metal', v0, v1, -65.42, -65.26, 7.55, 7.98, dim(BLUE, 0.85), ''); k.face('concrete', [(v0, -65.4, 7.55), (v1, -65.4, 7.55), (v1, -62, 7.55), (v0, -62, 7.55)], 0x4b4c50, (0, 0, -1))
f = Front(k, (v1, -64.72), (v0, -64.72), 7.6, 3.0, 0xa29d90, 'concrete', proud=0.0, yg=lambda s: 3.5, foot=0.7, seed=4)
for i in range(9):
    s = 1.4 + 2.61 * i
    if i == 4: o = f.cut(s, 2.4, 3.4, 6.2, None, 0, 0.4, reveal=CONCD); f.pane(o, o['s0'], o['s1'], 3.4, 6.2, 0.4, 0x5b3a33, 'boards')
    else: o = f.cut(s, 1.9, 4.6, 6.9, None, 0, 0.24, reveal=CONCD); f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.2, 0x7a3d3a if i % 3 else 0x8d8878, 'boards'); f.bars(o, 0.2, 0.1, 0x4a3330, [(s, 0.08)], [], 0.09)
f.done(ends='', cap=False)
k.lathe('metal', 8.4, -66.3, [(1.75, 6.5), (1.72, 6.9), (1.5, 7.5), (1.1, 8.0), (0.55, 8.32), (0.05, 8.42)], 0xaab6bd, 16, False); k.lathe('metal', 8.4, -66.3, [(1.72, 3.3), (1.72, 6.5)], 0x59646c, 16, False)
for a, b in ((-3.5, -1.9), (18.2, 20.3)): k.box('ashlar', a, b, -76.5, -65, 2.9, 5.7, stone(3.3, 3.3, 0, 1, 's')); k.box('concrete', a - 0.08, b + 0.08, -76.6, -65, 5.7, 6.4, conc())

# ---------------------------------------------------------------- the stairs up the banks beside the ways in, and across to the terraces
BANKS = [(-31.0, -38.6, 64.6, 77.4, 1), (48.6, 55.4, 64.6, 77.2, 1), (-31.0, -38.6, -62, -74.2, -1), (48.6, 55.4, -62, -74.2, -1)]      # (the wall beside the way in, the stair's far side, its head, its foot, which way down)
WALLS, UP = [], []
for u0, u1, s0, s1, dn in BANKS:
    k = of(s0); y0, y1 = 10.34, gr((u0 + u1) / 2, s1 + dn * 0.5) + 0.05; a, b = sorted((u0, u1)); sg = 1 if u1 > u0 else -1; UP.append([a, b, s0, s1, y0, round(y1, 2), 10.42 if dn > 0 else 10.24])
    stairs(k, a, b, s1, y1, s0, y0, 0.16, 0.5, 4.0, 0.1)
    w0, w1 = sorted((u0 - sg * 0.95, u0)); Y = lambda s: y0 + (y1 - y0) * (s - s0) / (s1 - s0) + 0.85
    for p, q in spans(s0, s1, 4.3):
        A, B = Y(p), Y(q)
        for x, o in ((w0, -1), (w1, 1)):
            t0, t1 = sorted((p, q)); h0, h1 = Y(t0), Y(t1); lo0, lo1 = gr(x + o * 0.8, t0), gr(x + o * 0.8, t1)
            if h0 - 0.6 > lo0 or h1 - 0.6 > lo1: panel(k, 'ashlar', 's', x, o, t0, t1, min(lo0, h0 - 0.6) - 0.3, min(lo1, h1 - 0.6) - 0.3, h0 - 0.55, h1 - 0.55, 0, stone(lo0, lo1, t0, t1, 's'))
            coping(k, 's', x, o, t0, t1, h0, h1, 0.6, 0.07)
        k.face('concrete', [(w0, p, A), (w1, p, A), (w1, q, B), (w0, q, B)], conc(), (0, 0, 1))
        WALLS.append((round((w0 + w1) / 2, 2), round((p + q) / 2, 2), round((w1 - w0) / 2, 2), round(abs(q - p) / 2 + 0.05, 2), round((A + B) / 2, 2)))
    k.face('concrete', [(w0, s1, y1 - 0.8), (w1, s1, y1 - 0.8), (w1, s1, y1 + 0.85), (w0, s1, y1 + 0.85)], conc(CONCD), (0, dn, 0))
# the stairs from the southern terraces' corners down into the courts, three flights along the wall, a stone parapet outside
k, YARD = K['hall'], []
for sg, U, a, b in ((1, lambda u: u, 43.72, 48.9), (-1, lambda u: 16.8 - u, 43.72, 48.8)):
    foot = gr(U(-21.6), 46.5) + 0.05; d = (13.68 - foot) / 3
    KN = [(-46.2, 13.68), (-39.5, 13.68 - d), (-36.9, 13.68 - d), (-31.2, 13.68 - 2 * d), (-27.7, 13.68 - 2 * d), (-22.5, foot)]
    for i, ((ua, ya), (ub, yb)) in enumerate(zip(KN, KN[1:])):
        u0, u1 = U(ua), U(ub); t0, t1 = sorted((u0, u1)); y0, y1 = (ya, yb) if u0 < u1 else (yb, ya); Y = lambda u: ya + (yb - ya) * (u - u0) / (u1 - u0)
        n = max(1, round((ya - yb) / 0.165)) if i % 2 == 0 else 1
        for j in range(n):
            p, q = u0 + (u1 - u0) * j / n, u0 + (u1 - u0) * (j + 1) / n; t = ya - (ya - yb) * (j + 1) / n; c = dim(0x9c998f, 0.86 + 0.24 * noise(j + i * 40, u0, 1.4, 22))
            k.face('concrete', [(p, a, t), (q, a, t), (q, b, t), (p, b, t)], c, (0, 0, 1))
            if i % 2 == 0: k.face('concrete', [(p, a, t), (p, b, t), (p, b, t + (ya - yb) / n), (p, a, t + (ya - yb) / n)], dim(c, 0.68), (1 if u1 > u0 else -1, 0, 0))
        for x, o in ((b, -1), (b + 0.9, 1)):
            lo0, lo1 = (gr(t0, b + 1.6), gr(t1, b + 1.6)) if o > 0 else (y0 - 0.1, y1 - 0.1)
            panel(k, 'ashlar', 'v', x, o, t0, t1, lo0 - 0.3, lo1 - 0.3, y0 + 0.25, y1 + 0.25, 0, stone(lo0, lo1, t0, t1, 'v')); coping(k, 'v', x, o, t0, t1, y0 + 0.8, y1 + 0.8, 0.55, 0.06, None, False, False)
        k.face('concrete', [(t0, b, y0 + 0.8), (t1, b, y1 + 0.8), (t1, b + 0.9, y1 + 0.8), (t0, b + 0.9, y0 + 0.8)], conc(), (0, 0, 1))
        YARD.append([round(t0, 2), round(t1, 2), a, b, round(y0, 2), round(y1, 2)]); WALLS.append((round((t0 + t1) / 2, 2), round(b + 0.45, 2), round((t1 - t0) / 2 + 0.05, 2), 0.45, round((y0 + y1) / 2 + 0.8, 2)))
    e = U(-22.5); k.face('concrete', [(e, b, foot - 0.4), (e, b + 0.9, foot - 0.4), (e, b + 0.9, foot + 0.8), (e, b, foot + 0.8)], conc(CONCD), (sg, 0, 0))
k = K['hall']
for u0, u1, s0, s1 in ((-61.8, -76.4, -0.6, 3.4), (78.8, 91.6, 0.2, 4.2)):
    y0, sg = 13.7, 1 if u1 > u0 else -1; y1 = gr(u1 + sg * 0.6, (s0 + s1) / 2) + 0.05; n = round((y0 - y1) / 0.165); Y = lambda u: y0 + (y1 - y0) * (u - u0) / (u1 - u0)
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; t = y0 - (y0 - y1) * (i + 1) / n; c = dim(0x9c998f, 0.9 + 0.2 * noise(i, u0, 1.4, 22))
        k.face('concrete', [(a, s0 + 0.7, t), (b, s0 + 0.7, t), (b, s1 - 0.7, t), (a, s1 - 0.7, t)], c, (0, 0, 1)); k.face('concrete', [(a, s0 + 0.7, t), (a, s1 - 0.7, t), (a, s1 - 0.7, t + 0.17), (a, s0 + 0.7, t + 0.17)], dim(c, 0.75), (sg, 0, 0))
    for p, q in spans(u0, u1, 3.7):
        A, B = Y(p) + 0.8, Y(q) + 0.8
        for a, b in ((s0, s0 + 0.7), (s1 - 0.7, s1)):
            for y, o in ((a, -1), (b, 1)):
                t0, t1 = sorted((p, q)); lo0, lo1 = gr(t0, y + o * 0.8), gr(t1, y + o * 0.8)
                if (o < 0) == (a == s0): panel(k, 'ashlar', 'v', y, o, t0, t1, lo0 - 0.4, lo1 - 0.4, Y(t0) + 0.25, Y(t1) + 0.25, 0, stone(lo0, lo1, t0, t1, 'v'))
                coping(k, 'v', y, o, t0, t1, Y(t0) + 0.8, Y(t1) + 0.8, 0.55, 0.06)
            k.face('concrete', [(p, a, A), (q, a, B), (q, b, B), (p, b, A)], conc(), (0, 0, 1))
        WALLS.append((round((p + q) / 2, 2), round((s0 + s1) / 2, 2), round(abs(q - p) / 2 + 0.05, 2), round((s1 - s0) / 2, 2), round((A + B) / 2, 2)))

# ---------------------------------------------------------------- small things
f_ = F['hall']
for u, S_ in ((-51.6, (-32, -25, -20, -1.6, 4.5, 28.8, 35)), (68.3, (-32, -26, -20, -1.8, 4.5, 28.8, 35.2))):
    for s in S_: f_.lathe('metal', u, s, [(0.24, 16.0), (0.24, 16.36), (0.5, 16.38), (0.46, 16.52), (0.2, 16.66), (0.02, 16.7)], 0xa9adb0, 10)          # (the mushroom vents along the lower roof's edge)
for u in (-44.4, -43.4, -42.7, -41.9, -38, -37.3, -32.6, -28.8, -26.3, -25, -24, -23, 36.2, 37, 37.8, 38.9, 40.3, 46.6, 50.2, 51.6, 52.6, 54.4, 55.2, 56, 56.8, 57.6, 58.5, 59.4): f_.box('metal', u - 0.27, u + 0.27, 31.6, 32.7, 18.85, 19.25, 0x9ba0a3)
BEDS = []
for u0, u1, s0, s1 in ((-69, -65.2, -56, -49), (-69, -65.2, -46, -35.4), (-66.8, -63.2, 38, 46.6), (-66.8, -63.2, 49, 57.4), (80.8, 84.2, 37.6, 47), (80.8, 84.2, 49.6, 57.6)):
    y = 10.45 if u0 < 0 else 10.2; BEDS.append([u0, u1, s0, s1, round(y + 0.26, 2)]); K['hall'].box('concrete', u0, u1, s0, s1, y - 0.05, y + 0.28, conc(CONCD), 'bt'); K['hall'].face('lawn', [(u0, s0, y + 0.26), (u1, s0, y + 0.26), (u1, s1, y + 0.26), (u0, s1, y + 0.26)], 0xc3c690, (0, 0, 1))
# a handrail along each flight, on the inner side of its parapet
for v0, v1, s0, y0, s1, y1 in FLIGHTS:
    for v in (v0 + 0.12, v1 - 0.12):
        g = of((s0 + s1) / 2, F); g.tube('metal', [(v, s0, y0 + 0.95), (v, s1, y1 + 0.95)], 0.028, STEEL, 5)
        for t in (0.04, 0.5, 0.96): s, y = s0 + (s1 - s0) * t, y0 + (y1 - y0) * t; g.bar('metal', (v, s, y), (v, s, y + 0.95), 0.035, 0.035, STEEL)
# drains through the parapets of the walkways: a dark square with a stain under it
for i, (walk, a, b, arm) in enumerate(SPINES):
    for s in range(-30, 36, 7):
        for x, o in ((a[0], -1), (b[1], 1)): g = f_; X = lambda t, y: (x + o * 0.012, t, y); g.face('concrete', [X(s - 0.13, 20.42), X(s + 0.13, 20.42), X(s + 0.13, 20.6), X(s - 0.13, 20.6)], 0x26272a, (o, 0, 0))

# the parapets round the rings' and the terraces' edges stop a car that is up there (the last figures: how high over the floor they stand on, and what a car under
# them stays below: there are ways in and halls under them)
EDGE = []
for v0, v1, s0, s1, y0, y1, kd in AREAS:
    if kd != 'cope' or y0 != y1 or not (abs(y0 - 11.0) < 0.01 or 14.3 < y0 < 14.4): continue
    if v1 - v0 > s1 - s0: EDGE += [(round((a + b) / 2, 2), round((s0 + s1) / 2, 2), round((b - a) / 2 + 0.05, 2), round((s1 - s0) / 2, 2), 0.72, round(y0 - 2, 2)) for a, b in spans(v0, v1, 12)]
    else: EDGE += [(round((v0 + v1) / 2, 2), round((a + b) / 2, 2), round((v1 - v0) / 2, 2), round((b - a) / 2 + 0.05, 2), 0.72, round(y0 - 2, 2)) for a, b in spans(s0, s1, 12)]
# (and the lower roof's own wall over the western terrace, where the map's walls are gone: linnahallblend.js)
EDGE += [(-53.3, round((a + b) / 2, 2), 0.25, round((b - a) / 2 + 0.05, 2), 2.32, 12.5) for a, b in spans(-41, 43.7, 12)] + [(round((a + b) / 2, 2), t, round((b - a) / 2 + 0.05, 2), 0.25, 2.32, 12.5) for a, b, t in ((-53, -46.2, -41.3), (-53, -46.2, 44.0))]

if __name__ == '__main__':
    out = {}
    for k in (*K.values(), *F.values()):
        for f in k.f: f.part = 'concrete' if f.part == 'plaster' else f.part
    for n in K:
        rest = [K[m] for m in K if m != n]
        # (the kits stand in frames of their own: as occluders of each other they would be out of place, so each has its own shade)
        K[n].shade(2.2, 40, 0.75); F[n].shade(0.5, 16, 0.5, others=[K[n]])
        out[n] = K[n]
        if F[n].f: out[n + '_fine'] = F[n]
    write('linnahall', out)
    import json
    with open(os.path.join(parts.ROOT, 'src', 'world', 'tln', 'linnahallplan.json'), 'w') as fh:
        json.dump({'yaw': T, 'o': list(O), 'at': AT, 'walls': WALLS, 'edges': EDGE, 'stairs': UP, 'yard': YARD, 'lids': [[-61, -45.6, -55.4, -47.6], [-45.6, -13.6, -55.4, -41.1], [30.7, 62.8, 43.8, 58.2], [62.8, 78.7, 49.8, 58.2]],
                   'west': [[-61, -53, -46.6, 48.9, 13.68], [-61, -46.2, 43.7, 48.9, 13.68], [-61, -46.2, -46.6, -41, 13.68], [-53, -46.5, -41, 43.7, 16.0], [-47, -44, -35.1, 38, 18.85],
                            [-71.4, -62.2, -62, -28, 10.4], [-71.4, -44, -62, -55.5, 10.25], [-70.9, -61.7, 32, 64.8, 10.45], [-70.9, -50, 58.8, 64.6, 10.33]], 'beds': BEDS,
                   # (where the map's walls go: the terraces' and roofs' own insides in the west, the two courts under a lid, and the
                   # rings, which lie level with the lawns round them, so that a car there is on the ground to the map; their outer metre stays only
                   # over the ways in below, and the parapets of `edges` are the walls between them for a car up there and one in a court)
                   'open': [[-71.8, -31, -62.4, -41.6], [-31, -13.8, -61, -41.6], [-71.8, -62.6, -41.6, -27.6], [-60, -48, -41.6, 47.9], [79.1, 87.6, -62.4, -27.6], [47.8, 79.1, -62.4, -56.6],
                            [30.9, 47.8, -61, -56.6], [-71.3, -62.2, 31.6, 65.2], [-62.2, -31, 59.9, 65.2], [-31, -13.8, 59.9, 63.4],
                            [30.9, 62.8, 44, 63.4], [62.8, 88.2, 49.8, 65.2], [79.3, 88.2, 31.6, 49.8], [48.6, 62.8, 63.4, 65.2]],
                   'bump': [70, 85.5, -62.8, -54.4, 10.25]}, fh, separators=(',', ':'))
