"""Tartu's song festival grounds in Blender: the arch on its two lattice towers, open under it, the singers' steps, the
stand and the house behind them, the ring bridge on its columns, the benches, the back wall with its pavilion, the control
house and the fire (Martin, 23 Dec 2026: "If you can find reference pics from laululava on Tartu then revamp it. It is
hollow under the laulukaar etc"). The map had the arch as one closed house, its windows painted on.

Measured in the arch's own frame from the Land Board's low laser flight of 2024 (the roof is a polynomial fitted to its
points, 3 cm off on average; every row of steps and benches, each wall's top and the bridge's edges are read from them) and
from its slanted air photos of October 2021 and May 2024; what is under the arch after two photographs from the benches (2012 and
2014, Wikimedia Commons): dark red-brown boards between a light grid. None of those are in the repo.
The frame: u away from the benches, to the back (azimuth 39.6 degrees), v to the right as seen from the benches, y the map's height;
O, U and V below are the map's places of it. Everything but the bridge's ends and the houses is the same on both sides of v = 0.

  <python with bpy> tools/tartu/blender/laululava.py       # public/data/tartu/bake/laululava.bin, src/world/tartu/laululavaplan.json

The plan holds what the game needs beside the shapes (src/world/tartu/laululava.js): the surfaces a wheel stands on, the walls
and the posts a car stops at."""
import json
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tln', 'blender'))
import parts
from parts import BVHTree, Kit, ROOT, Vector, dim, facade, mixed, opening, write

O, U, V = (240.919, 1990.933), (0.63777, -0.77023), (0.77023, 0.63777)
Y0 = 8.0
WHITE, WHITE2, SOFFIT, STEP, RISE, FLOOR, ROOF, BAND = 0xf1efea, 0xe3e1db, 0xdcdad4, 0xdcd7cc, 0xc2bdb2, 0xdedace, 0xb4c1cc, 0x9aa3a8
BOARDS, BOARDS2, GRID = 0xa06c46, 0x8a5838, 0xdccfbe
WOOD, WOODF, IRON, GLASS, DARK, FELT, METAL, VAULT, STONE = 0xb98a6a, 0x9c7055, 0xe6e6e4, 0x43525f, 0x55585c, 0x5d6167, 0x9fb1be, 0x8fb4d0, 0xc9c3b7
rnd = random.Random(17)
rad, deg = math.radians, math.degrees
K = {}
def kit(name): return K.setdefault(name, Kit(Y0, 41 + len(K)))
def lerp(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def shade_of(col, k=0.05): return dim(col, 1 - k * rnd.random())

# ---------------------------------------------------------------- the roof, as measured
ROOFP = [(0, 0, 24.7108), (1, 0, -0.385142), (2, 0, 0.0130439), (3, 0, -8.49486e-5), (4, 0, 3.60453e-7), (0, 2, -0.00326085), (1, 2, 2.85409e-5), (2, 2, -6.93694e-7), (0, 4, -4.79810e-7)]
EDGE = [22.44, 22.52, 22.85, 23.2, 23.7, 24.55, 25.53, 26.55, 27.43, 28.0, 27.64, 26.5, 24.85, 22.93, 21.2, 19.8, 18.82, 18.2, 18.17]          # (its outline, every ten degrees from the back round to the mouth)
EDGEY = [22.17, 22.12, 21.95, 21.67, 21.33, 21.02, 20.8, 20.87, 21.5, 23.6, 25.1, 28.4, 30.5, 32.8, 34.6, 35.5, 36.15, 36.55, 36.7]          # (and the rim's top there)
def skin(u, v): return sum(c * u ** i * v ** j for i, j, c in ROOFP)
def round10(T, a):
    """A table every ten degrees, 0 at the back, mirrored, as a smooth line."""
    a = abs((a + 180) % 360 - 180) / 10; i = min(int(a), 17); t = a - i
    g = lambda k: T[abs(k)] if k <= 18 else T[36 - k]
    p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
    return p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)))
edge, edgey = (lambda a: round10(EDGE, a)), (lambda a: round10(EDGEY, a))
spread = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
def at(a, r): return r * math.cos(rad(a)), r * math.sin(rad(a))
def polar(u, v): return deg(math.atan2(v, u)), math.hypot(u, v)
RIM, THICK = 1.5, 1.0
def under(u, v):
    """The arch's underside over a point, for what stands under it."""
    a, r = polar(u, v); e = edge(a)
    return skin(u, v) - THICK if r < e - RIM else edgey(a) - 1.5
def gloom(u, v):
    """How much of the sky's light comes in under the arch, less the deeper in."""
    a, r = polar(u, v)
    if r > edge(a): return 1.0
    return 1 - 0.36 * min(1, max(0, (u + 15) / 27)) ** 0.8


def soften(faces, limit=0.8):
    """Smooth light over faces that lie beside one another (corners at one place, their ways within `limit`)."""
    near = {}
    for f in faces:
        for p in f.p: near.setdefault(tuple(round(q, 3) for q in p), []).append(f.n)
    for f in faces:
        s = []
        for p in f.p:
            n = [sum(m[i] for m in near[tuple(round(q, 3) for q in p)] if sum(x * y for x, y in zip(m, f.n)) > limit) for i in range(3)]
            l = math.sqrt(sum(q * q for q in n)) or 1; s.append(tuple(q / l for q in n))
        f.smooth = s


def turned(k, part, p, e, along, deep, y0, y1, col, skip='', lit=False):
    """A box round p, `along` long on the way e, `deep` across it. skip: t b, a z (its two ends)."""
    n = (-e[1], e[0]); C = lambda s, t, y: (p[0] + e[0] * along / 2 * s + n[0] * deep / 2 * t, p[1] + e[1] * along / 2 * s + n[1] * deep / 2 * t, y)
    for s, w in ((-1, 'a'), (1, 'z')):
        if w not in skip: k.face(part, [C(s, -1, y0), C(s, 1, y0), C(s, 1, y1), C(s, -1, y1)], col, (e[0] * s, e[1] * s, 0), lit)
        k.face(part, [C(-1, s, y0), C(1, s, y0), C(1, s, y1), C(-1, s, y1)], col, (n[0] * s, n[1] * s, 0), lit)
    if 't' not in skip: k.face(part, [C(-1, -1, y1), C(1, -1, y1), C(1, 1, y1), C(-1, 1, y1)], col, (0, 0, 1), lit)
    if 'b' not in skip: k.face(part, [C(-1, -1, y0), C(1, -1, y0), C(1, 1, y0), C(-1, 1, y0)], col, (0, 0, -1), lit)


def rail(k, pts, h=1.0, gap=1.7, rows=(0.5, 1.0), col=IRON, r=0.05):
    """A railing along a line of points (u, v, y of its foot): posts, and bars at `rows` of its height."""
    S = [0.0]
    for a, b in zip(pts, pts[1:]): S.append(S[-1] + math.dist(a, b))
    n = max(1, round(S[-1] / gap)); P = []
    for q in range(n + 1):
        s = S[-1] * q / n; i = min(len(pts) - 2, max(0, next((j for j in range(len(S) - 1) if S[j + 1] >= s - 1e-6), 0)))
        P.append(lerp(pts[i], pts[i + 1], (s - S[i]) / ((S[i + 1] - S[i]) or 1)))
    for p in P: k.bar('paint', p, (p[0], p[1], p[2] + h), r, r, col, 'a')
    for f in rows:
        for a, b in zip(P, P[1:]): k.bar('paint', (a[0], a[1], a[2] + h * f), (b[0], b[1], b[2] + h * f), r, r, col, 'az')


# ---------------------------------------------------------------- what the game needs beside the shapes
WALLS, POSTS, ROOFS = [], [], []
def wall(a, b, out, top, low=None):
    """A wall a car stops at, from a to b (u, v), from the side `out` looks to, for a car below `top` (and above `low`)."""
    d = (b[0] - a[0], b[1] - a[1])
    if d[1] * out[0] - d[0] * out[1] < 0: a, b = b, a
    WALLS.append([*(round(q, 2) for q in (*a, *b, top))] + ([round(low, 2)] if low is not None else []))
def post(u, v, hu, hv, top): POSTS.append([round(q, 2) for q in (u, v, hu, hv, top)])


# ---------------------------------------------------------------- the arch
def lean(faces):
    """The underside has the light that comes back up from the stage before it: its corners look out to the benches a little."""
    for f in faces:
        if not f.smooth: f.smooth = [f.n] * len(f.p)
        for i, n in enumerate(f.smooth): q = (n[0] - 1.1, n[1] + 0.75, n[2]); l = math.sqrt(sum(x * x for x in q)); f.smooth[i] = tuple(x / l for x in q)


ANG = [i * 5 - 180 for i in range(72)]
def shell():
    k, f = kit('shell'), kit('shell_fine')
    rin = lambda a: edge(a) - RIM
    RINGS = [lambda a: 0.0, lambda a: rin(a) * 0.36, lambda a: rin(a) * 0.62, lambda a: rin(a) - 4.7, rin]
    def patch(yof, part, colour, up, uv):
        first = len(k.f)
        for i, a in enumerate(ANG):
            b = a + 5
            for j in range(4):
                if j == 0:
                    if i % 2: continue
                    b2 = a + 10; q = [(0.0, 0.0), at(a, RINGS[1](a)), at(b, RINGS[1](b)), at(b2, RINGS[1](b2))]
                else: q = [at(a, RINGS[j](a)), at(b, RINGS[j](b)), at(b, RINGS[j + 1](b)), at(a, RINGS[j + 1](a))]
                m = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
                pts = [(*p, yof(*p)) for p in q]
                k.face(part, pts, colour(j, a + 2.5, m), up, uv=[(p[1], p[0] * 1.15) for p in q] if uv else None)
        soften(k.f[first:], 0.85)
    def roofcol(j, a, m):
        aa = abs((a + 180) % 360 - 180)
        c = BAND if j == 3 and aa < 77 else ROOF
        return dim(c, 0.95 + 0.07 * math.sin(m[0] * 0.9 + m[1] * 0.53) * math.sin(m[1] * 0.37 + 1.1))
    patch(skin, 'concrete', roofcol, (0, 0, 1), False)
    def soffit(j, a, m): return lambda u, v, y: dim(mixed(BOARDS, BOARDS2, 0.5 + 0.5 * math.sin(u * 0.9 + 2 * math.sin(v * 0.31))), gloom(u, v))
    first = len(k.f); patch(lambda u, v: skin(u, v) - THICK, 'boards', soffit, (0, 0, -1), True)
    lean(k.f[first:])
    # the rim: a fat white tube all round, its section carried along (o: metres in from the outline)
    first = len(k.f); n = 12
    def section(a):
        e, y = edge(a), edgey(a); L = [(*at(a, e - RIM), skin(*at(a, e - RIM)))]
        for q in range(n + 1): t = rad(200 - 300 * q / n); L.append((*at(a, e - 0.95 + 0.95 * math.cos(t)), y - 0.75 + 0.75 * math.sin(t)))
        L.append((*at(a, e - RIM), skin(*at(a, e - RIM)) - THICK))
        return L
    S = [section(a) for a in ANG]; tie = []
    for i, a in enumerate(ANG):
        A, B = S[i], S[(i + 1) % 72]; c = (*at(a + 2.5, edge(a + 2.5) - 0.95), edgey(a + 2.5) - 0.75); w = at(a + 2.5, 1)
        for j in range(len(A) - 1):
            q = [A[j], B[j], B[j + 1], A[j + 1]]; m = [sum(p[z] for p in q) / 4 - c[z] for z in range(3)]
            if j in (0, len(A) - 2):                                    # (the two strips that tie it to the roof's skin and to the underside)
                t, l = (A[1], A[0]) if j == 0 else (A[-2], A[-1]); dr, dy = math.hypot(*t[:2]) - math.hypot(*l[:2]), t[2] - l[2]; z = 1 if j else -1; m = (w[0] * dy * z, w[1] * dy * z, -dr * z)
            if j == len(A) - 2: k.face('boards', q, soffit(0, 0, 0), tuple(m), True, uv=[(p[1], p[0] * 1.15) for p in q]); tie.append(k.f[-1]); continue          # (the boards go on to the tube)
            low = min(1, max(0, (0.3 - m[2]) / 0.9))
            k.face('plaster', q, dim(mixed(WHITE, SOFFIT, low), 1 - 0.08 * (i % 9 == 0) * low), tuple(m))
    soften(k.f[first:], 0.7)
    for q in tie: q.smooth = [(0.0, -1.0, 0.0)] * len(q.p)
    lean(tie)
    grid(f)
    # its joints, the hatch, the railing inside the mouth's rim, the nine lamps on arms before it and the masts over its middle
    for a in range(-180, 180, 30):
        ring = section(a + 0.4); c = (*at(a + 0.4, edge(a) - 0.95), edgey(a) - 0.75); T = at(a + 90, 1)
        for p, q in zip(ring[1:-1], ring[2:-1]):
            o = lambda p: tuple(c[z] + (p[z] - c[z]) * 1.045 for z in range(3)); w = lambda p, s: (p[0] + T[0] * s, p[1] + T[1] * s, p[2])
            f.face('paint', [w(o(p), -0.09), w(o(q), -0.09), w(o(q), 0.09), w(o(p), 0.09)], WHITE2, tuple((p[z] + q[z]) / 2 - c[z] for z in range(3)))
    y = skin(18.2, 0); turned(f, 'plaster', (18.2, 0), (0, 1), 1.5, 1.1, y - 0.2, y + 0.55, WHITE2, 'b')
    pts = [(*at(a, edge(a) - 2.25), skin(*at(a, edge(a) - 2.25))) for a in range(97, 264, 4)]
    rail(f, pts, 1.1, 1.9, (0.5, 1.0))
    for i in range(9):
        a = 118 + 124 * i / 8; E, y = edge(a), edgey(a); e = at(a + 90, 1); P = lambda o, h: (*at(a, E + o), y + h)
        f.tube('paint', [P(-0.9, -0.02), P(-0.4, 0.22), P(0.15, 0.12), P(0.42, -0.45), P(0.42, -0.95)], 0.035, IRON, 4)
        turned(f, 'paint', at(a, E + 0.42), e, 0.62, 0.34, y - 1.45, y - 0.95, WHITE2, 'b'); turned(f, 'lamp', at(a, E + 0.42), e, 0.54, 0.28, y - 1.46, y - 1.45, 0xffe9c9, 'taz', True)
    for v in (-2.8, -1.9): f.bar('paint', (-17.0, v, 36.6), (-17.0, v, 38.7), 0.06, 0.06, BAND, 'a')
    for h in (37.6, 38.65): f.bar('paint', (-17.0, -2.8, h), (-17.0, -1.9, h), 0.05, 0.05, BAND, 'az')


def grid(f):
    """On the boards of the underside: the light strips to the back and across, the lamps' white tubes between them."""
    B = [q for q in K['shell'].f if q.part == 'boards']; tree = BVHTree.FromPolygons([p for q in B for p in q.p], [list(range(i, i + len(q.p))) for i, q in zip(np.cumsum([0] + [len(q.p) for q in B]).tolist(), B)])
    def low(u, v, down):
        for d in (0, 0.011, -0.013, 0.03, -0.05):                    # (a ray right between two boards' faces can miss both)
            hit = tree.ray_cast(Vector((u + d, 0, v + d)), Vector((0, 1, 0)))[0]
            if hit: return u, v, hit[1] + Y0 - down
    def strip(at_, T, w, col, part='paint', down=0.1):
        """A flat strip along at_(t) over the values T, w wide, up to the tube where it meets it."""
        past = lambda t, k: math.hypot(*at_(t)) > edge(polar(*at_(t))[0]) - k
        for k in (1.16, RIM + 0.02):                                # (a point of its own where it leaves the boards for the slant by the tube, and where that ends)
            N = [T[0]]
            for a, b in zip(T, T[1:]):
                if past(a, k) != past(b, k):
                    i, o = (b, a) if past(a, k) else (a, b)
                    for _ in range(14): m = (i + o) / 2; i, o = (i, m) if past(m, k) else (m, o)
                    N.append(i)
                N.append(b)
            T = N
        for a, b in zip(T, T[1:]):
            p, q = at_(a), at_(b)
            if past((a + b) / 2, 1.16) or math.dist(p, q) < 0.02: continue
            l = math.dist(p, q); n = (-(q[1] - p[1]) / l * w / 2, (q[0] - p[0]) / l * w / 2)
            c = (lambda u, v, y: dim(col, gloom(u, v))) if part == 'paint' else col
            Q = [low(a[0] + n[0] * z, a[1] + n[1] * z, down) for a, z in ((p, -1), (q, -1), (q, 1), (p, 1))]
            if all(Q): f.face(part, Q, c, (0, 0, -1), part != 'paint')
    first = len(f.f)
    for v in (1.6 * i for i in range(-16, 17)): strip(lambda u: (u, v), spread(-20.4, 21.6, 28), 0.09, GRID)
    for u in [-17.4 + 2.3 * i for i in range(17)]: strip(lambda v: (u, v), spread(-27.0, 27.0, 30), 0.055, GRID)
    lean(f.f[first:])
    for i in (-14, -12, -8, -6, -2, 0, 5, 7, 11, 13): strip(lambda u: (u, 1.6 * i + 0.1), [-9.6, -8.3], 0.16, 0xf6f3ea, 'lamp', 0.2)
    for s in (-1, 1):
        for u, v in ((-15.0, 11.0), (-12.0, 17.3), (-8.6, 21.4), (-6.2, 23.2), (-3.4, 24.5), (-0.6, 24.9), (2.2, 24.4), (5.0, 23.2)): strip(lambda t: (u, s * v + t), [-0.55, 0.55], 0.14, 0xf6f3ea, 'lamp', 0.2)


# ---------------------------------------------------------------- the singers' steps: rows round a middle out on the stage
RC, R0, RUN, RISER, Y1, ROWS, YT = -60.5, 50.0, 0.76, 0.3055, 8.48, 17, 13.8
SIDE = [(-22.5, 33.08), (-20.6, 32.4), (-10.9, 28.9), (-5.5, 27.0), (2.95, 27.05)]          # (the walls at their ends, to the front towers)
def ring(r, th): return RC + r * math.cos(rad(th)), r * math.sin(rad(th))
def meets(r, line, back=0.0):
    """Where the arc of radius r meets a line given as v over u: the way to it, in degrees."""
    th = 25.0
    for _ in range(24): u, _v = ring(r, th); th = deg(math.asin(min(1, (np.interp(u, [p[0] for p in line], [p[1] for p in line]) - back) / r)))
    return th
INNER = [(-14.4, 16.45), (-6.9, 18.3)]
FRONT = R0 + RUN * 8                                                    # (the wall in the middle, before row 8)
TIN = meets(FRONT, INNER)
rowr = lambda k: R0 + RUN * k
rowy = lambda k: Y1 + RISER * k if k < ROWS else YT
STANDR, STANDY, STANDN = 64.2, 14.6, 12                                  # (the stand under the arch, over a way 1.3 m wide)
STANDV = [20.2, 19.85, 19.45, 19.05, 18.6, 18.2] + [12.7] * 7            # (half its width at each row's front edge: from row 6 on a narrower block, a way in on both sides of it)
DOORS = [(-6.6, -5.0), (5.7, 7.8), (15.7, 17.6)]


def arcs(k, part, r0, r1, y0, y1, T0, T1, col, out):
    """Faces between two arcs round the steps' middle, their ways T0 and T1 (lists of the same length)."""
    for i in range(len(T0) - 1):
        q = [(*ring(r0, T0[i]), y0), (*ring(r0, T0[i + 1]), y0), (*ring(r1, T1[i + 1]), y1), (*ring(r1, T1[i]), y1)]
        u, v = (q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2
        k.face(part, q, dim(col, gloom(u, v) * (0.96 + 0.05 * rnd.random())), out)


def steps():
    k, f = kit('steps'), kit('steps_fine')
    for row in range(ROWS):
        r, r2, y = rowr(row), rowr(row + 1), rowy(row); lowy = rowy(row - 1) if row else 8.1
        for s in (-1, 1):
            a = [s * t for t in spread(min(TIN, meets(r, INNER)) if row < 8 else TIN, meets(r, SIDE, 0.1), 6)]
            b = [s * t for t in spread(min(TIN, meets(r2, INNER)) if row < 8 else TIN, meets(r2, SIDE, 0.1), 6)]
            arcs(k, 'concrete', r, r, lowy, y - 0.045, a, a, RISE, (-1, 0, 0)); arcs(k, 'concrete', r, r, y - 0.045, y, a, a, WHITE2, (-1, 0, 0)); arcs(k, 'concrete', r, r2, y, y, a, b, STEP, (0, 0, 1))
            if row < 8:                                              # (the flight's inner end, a step high at a time)
                p, q = ring(r, a[0]), ring(r2, b[0]); k.face('plaster', [(*p, 8.1), (*q, 8.1), (*q, y), (*p, y)], WHITE2, (0, -s, 0))
        if row >= 8:
            a = spread(-TIN, TIN, 12)
            if row > 8: arcs(k, 'concrete', r, r, lowy, y - 0.045, a, a, RISE, (-1, 0, 0))
            if row > 8: arcs(k, 'concrete', r, r, y - 0.045, y, a, a, WHITE2, (-1, 0, 0))
            arcs(k, 'concrete', r, r2, y, y, a, a, STEP, (0, 0, 1))
    r = rowr(ROWS)                                                   # the last riser, up to the way behind the steps
    for s, T in ((-1, spread(TIN, meets(r, SIDE, 0.1), 6)), (1, spread(TIN, meets(r, SIDE, 0.1), 6)), (0, spread(-TIN, TIN, 12))):
        a = [t * (s or 1) for t in T]; arcs(k, 'concrete', r, r, rowy(ROWS - 1), YT, a, a, RISE, (-1, 0, 0))
    # half steps up the middle
    for row in range(9, ROWS + 1):
        r, y = rowr(row), rowy(row - 1); a = spread(deg(-1.2 / r), deg(1.8 / r), 1)
        h = (rowy(row) - y) / 2; arcs(f, 'concrete', r - 0.38, r - 0.38, y, y + h, a, a, RISE, (-1, 0, 0)); arcs(f, 'concrete', r - 0.38, r, y + h, y + h, a, a, WHITE2, (0, 0, 1))
        for t, s in ((a[0], -1), (a[1], 1)): p, q = ring(r - 0.38, t), ring(r, t); f.face('concrete', [(*p, y), (*q, y), (*q, y + h), (*p, y + h)], RISE, (0, s, 0))
    # the wall in the middle, its three doors, the railing on it
    cuts = [tuple(deg(math.asin(v / FRONT)) for v in d) for d in DOORS]; top = rowy(8)
    T = sorted({*spread(-TIN, TIN, 14), *(t for c in cuts for t in c)}); T = [t for i, t in enumerate(T) if i == 0 or t - T[i - 1] > 0.12 or any(t in c for c in cuts)]
    for a, b in zip(T, T[1:]):
        m = (a + b) / 2
        if any(c[0] - 1e-6 < m < c[1] + 1e-6 for c in cuts): continue
        arcs(k, 'concrete', FRONT, FRONT, 8.1, 8.6, [a, b], [a, b], dim(WHITE, 0.86), (-1, 0, 0)); arcs(k, 'concrete', FRONT, FRONT, 8.6, top - 0.12, [a, b], [a, b], WHITE, (-1, 0, 0))
    for a, b in cuts:
        arcs(k, 'concrete', FRONT, FRONT, 10.45, top - 0.12, [a, b], [a, b], WHITE, (-1, 0, 0)); arcs(k, 'paint', FRONT + 0.12, FRONT + 0.12, 8.1, 10.45, [a, b], [a, b], 0xc3cbd2, (-1, 0, 0))
        arcs(k, 'concrete', FRONT, FRONT + 0.12, 10.45, 10.45, [a, b], [a, b], RISE, (0, 0, -1)); m = (a + b) / 2; w = deg(0.015 / FRONT)
        arcs(f, 'paint', FRONT + 0.1, FRONT + 0.1, 8.1, 10.45, [m - w, m + w], [m - w, m + w], 0x8f989f, (-1, 0, 0))
        for t, s in ((a, 1), (b, -1)): p, q = ring(FRONT, t), ring(FRONT + 0.12, t); k.face('concrete', [(*p, 8.1), (*q, 8.1), (*q, 10.45), (*p, 10.45)], WHITE2, (0, s, 0))
    for t in spread(-TIN, TIN, 34)[1:-1]:                            # (the wall's slabs)
        if not any(c[0] - 0.1 < t < c[1] + 0.1 for c in cuts): w = deg(0.014 / FRONT); arcs(f, 'concrete', FRONT - 0.02, FRONT - 0.02, 8.1, top - 0.12, [t - w, t + w], [t - w, t + w], dim(WHITE, 0.8), (-1, 0, 0))
    a = spread(-TIN, TIN, 14); arcs(k, 'concrete', FRONT - 0.05, FRONT - 0.05, top - 0.12, top + 0.03, a, a, WHITE, (-1, 0, 0)); arcs(k, 'concrete', FRONT - 0.05, FRONT + 0.28, top + 0.03, top + 0.03, a, a, WHITE, (0, 0, 1))
    rail(f, [(*ring(FRONT + 0.12, t), top + 0.03) for t in spread(-TIN, TIN, 20)], 1.0, 1.5, (0.33, 0.66, 1.0))
    for s in (-1, 1): rail(f, [(*ring(rowr(q), s * min(TIN, meets(rowr(q), INNER))), rowy(q)) for q in (0, 2, 4, 6, 7.9)], 0.95, 1.5, (0.5, 1.0))
    # the walls at their ends, up to the front towers
    TOPS = [9.75, 10.3, 13.0, 14.5]
    for s in (-1, 1):
        for i in range(3):
            (u0, v0), (u1, v1) = SIDE[i], SIDE[i + 1]; l = math.hypot(u1 - u0, v1 - v0); n = (-(v1 - v0) / l, (u1 - u0) / l)
            for o, d in ((0.0, -1), (0.3, 1)):
                P = lambda u, v, y: (u + n[0] * o, s * (v + n[1] * o), y)
                for q in range(3):
                    a, b = q / 3, (q + 1) / 3; m0, m1 = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * a), (u0 + (u1 - u0) * b, v0 + (v1 - v0) * b); t0, t1 = TOPS[i] + (TOPS[i + 1] - TOPS[i]) * a, TOPS[i] + (TOPS[i + 1] - TOPS[i]) * b
                    k.face('concrete', [P(*m0, 8.1), P(*m1, 8.1), P(*m1, t1), P(*m0, t0)], lambda u, v, y: dim(WHITE, 0.86 if y < 8.3 else 1.0), (n[0] * d, s * n[1] * d, 0))
            k.face('concrete', [(u0, s * v0, TOPS[i]), (u1, s * v1, TOPS[i + 1]), (u1 + n[0] * 0.3, s * (v1 + n[1] * 0.3), TOPS[i + 1]), (u0 + n[0] * 0.3, s * (v0 + n[1] * 0.3), TOPS[i])], WHITE, (0, 0, 1))
        (u0, v0), (u1, v1) = SIDE[0], SIDE[1]; l = math.hypot(u1 - u0, v1 - v0); n = (-(v1 - v0) / l, (u1 - u0) / l)
        k.face('concrete', [(u0, s * v0, 8.1), (u0 + n[0] * 0.3, s * (v0 + n[1] * 0.3), 8.1), (u0 + n[0] * 0.3, s * (v0 + n[1] * 0.3), TOPS[0]), (u0, s * v0, TOPS[0])], WHITE, (-1, 0, 0))
    # what a car stops at: the middle wall, the flights' inner ends, the outer side of the end walls, and those walls over the steps
    a = spread(-TIN, TIN, 10)
    for p, q in zip(a, a[1:]): wall(ring(FRONT, p), ring(FRONT, q), (-1, 0), top - 0.4)
    for p, q in zip(a, a[1:]): wall(ring(FRONT + 0.2, p), ring(FRONT + 0.2, q), (1, 0), top + 1.0, top - 0.6)          # (and the railing on it, from the steps)
    for s in (-1, 1):
        wall((INNER[0][0] + 2.2, s * (INNER[0][1] + 0.55)), ring(FRONT, s * TIN), (0, -s), top - 0.4)
        for q in (2, 4, 6): t0, t1 = (s * min(TIN, meets(rowr(j), INNER)) for j in (q, q + 2)); wall(ring(rowr(q), t0), ring(rowr(q + 2), t1), (0, s), rowy(q + 2) + 0.9, rowy(q) - 0.6)
        for i in range(3):
            (u0, v0), (u1, v1) = SIDE[i], SIDE[i + 1]; l = math.hypot(u1 - u0, v1 - v0); n = (-(v1 - v0) / l, s * (u1 - u0) / l)
            wall((u0 + n[0] * 0.3, s * v0 + n[1] * 0.3), (u1 + n[0] * 0.3, s * v1 + n[1] * 0.3), n, (TOPS[i] + TOPS[i + 1]) / 2 if i < 2 else 12.9)
            wall((u0, s * v0), (u1, s * v1), (-n[0], -n[1]), TOPS[i + 1] + 0.2)


def podium(a): return float(np.interp(abs(a), [0, 25, 32, 67, 84], [21.6, 22.0, 22.5, 25.7, 27.4]))
def toedge(th):
    """How far from the steps' middle the house's wall is that way."""
    r = 82.0
    for _ in range(30): a, d = polar(*ring(r, th)); r += (podium(a) - d) * 0.8
    return r


def stand(k, f):
    """The stand under the arch: six rows as wide as it is, six more in a narrower block, a way in on each side of that with a
    ramp up to it from the terrace, the walls round them. Over the last row's wall the trees behind show under the arch."""
    lim = lambda j: deg(math.asin(STANDV[j] / (STANDR + RUN * j)))
    for j in range(STANDN):
        r, r2, y = STANDR + RUN * j, STANDR + RUN * (j + 1), STANDY + RISER * j; w2 = STANDV[j + 1] if j != 5 else 17.8
        a, b = spread(-lim(j), lim(j), 10), spread(-deg(math.asin(w2 / r2)), deg(math.asin(w2 / r2)), 10)
        arcs(k, 'concrete', r, r, y - RISER if j else YT, y - 0.045, a, a, RISE if j else WHITE2, (-1, 0, 0)); arcs(k, 'concrete', r, r, y - 0.045, y, a, a, WHITE2, (-1, 0, 0)); arcs(k, 'concrete', r, r2, y, y, a, b, STEP, (0, 0, 1))
        if j: a = spread(deg(-1.2 / r), deg(1.2 / r), 1); arcs(f, 'concrete', r - 0.38, r - 0.38, y - RISER, y - RISER / 2, a, a, RISE, (-1, 0, 0)); arcs(f, 'concrete', r - 0.38, r, y - RISER / 2, y - RISER / 2, a, a, WHITE2, (0, 0, 1))
    lit = lambda c: lambda u, v, y: dim(c, gloom(u, v))
    # the wall behind the last row, its top a low arch
    rb = STANDR + RUN * STANDN; yb = STANDY + RISER * (STANDN - 1); B = STANDV[-1] + 0.25; a = spread(-deg(math.asin(B / rb)), deg(math.asin(B / rb)), 12); top = lambda p: 19.96 - (p[1] / B) ** 2
    for p, q in zip(a, a[1:]):
        A, C, A2, C2 = ring(rb, p), ring(rb, q), ring(rb + 0.3, p), ring(rb + 0.3, q)
        k.face('plaster', [(*A, yb), (*C, yb), (*C, top(C)), (*A, top(A))], lit(WHITE2), (-1, 0, 0)); k.face('plaster', [(*A2, YT), (*C2, YT), (*C2, top(C)), (*A2, top(A))], lit(WHITE2), (1, 0, 0))
        k.face('plaster', [(*A, top(A)), (*C, top(C)), (*C2, top(C)), (*A2, top(A))], WHITE, (0, 0, 1))
    for p, q in zip(a[::2], a[2::2]): wall(ring(rb, p), ring(rb, q), (-1, 0), 19.6, 15.5); wall(ring(rb + 0.3, p), ring(rb + 0.3, q), (1, 0), 19.6, 12.5)
    for v in (-5.5, 5.5): turned(f, 'paint', (RC + rb - 0.3, v), (0, 1), 0.7, 0.5, 20.2, 20.95, DARK)             # (two loudspeakers hang in the gap)
    a = spread(-lim(0), lim(0), 8)
    for p, q in zip(a, a[1:]): wall(ring(STANDR, p), ring(STANDR, q), (-1, 0), STANDY + 0.95, 12.5)
    rail(f, [(*ring(STANDR + 0.1, t), STANDY) for t in spread(-lim(0), lim(0), 16)], 1.0, 1.5, (0.5, 1.0))
    r6, yp = STANDR + RUN * 6, STANDY + RISER * 5                    # (where the block begins; the floor of the way in beside it)
    for s in (-1, 1):
        # the block's side, its parapet sloping to the front
        E = [(*ring(r, s * deg(math.asin((B - 0.25) / r))), y) for r, y in ((r6, 17.85), (r6 + 2.3, 18.45), (rb, 18.96))]
        for p, q in zip(E, E[1:]):
            k.face('plaster', [(p[0], p[1], yp), (q[0], q[1], yp), q, p], lit(WHITE), (0, -s, 0)); k.face('plaster', [(p[0], p[1] + s * 0.25, YT), (q[0], q[1] + s * 0.25, YT), (q[0], q[1] + s * 0.25, q[2]), (p[0], p[1] + s * 0.25, p[2])], lit(WHITE2), (0, s, 0))
            k.face('plaster', [p, q, (q[0], q[1] + s * 0.25, q[2]), (p[0], p[1] + s * 0.25, p[2])], WHITE, (0, 0, 1))
        p = E[0]; k.face('plaster', [(p[0], p[1], yp), (p[0], p[1] + s * 0.25, yp), (p[0], p[1] + s * 0.25, p[2]), p], lit(WHITE), (-1, 0, 0))
        wall(E[0][:2], E[-1][:2], (0, -s), 18.0, 14.2); wall((E[0][0], E[0][1] + s * 0.25), (E[-1][0], E[-1][1] + s * 0.25), (0, s), 18.6, 12.5)
        # the wall round the wide rows, from the front in along the way behind them: (row, v, its top)
        W = [(0, 20.2, 16.2), (2, 19.45, 17.1), (4, 18.6, 18.1), (5.05, 18.1, 18.6), (5.65, 17.5, 18.62), (6, 16.5, 18.62), (6, 14.1, 18.62)]
        line = [ring(STANDR + RUN * j, s * deg(math.asin(v / (STANDR + RUN * j)))) for j, v, _ in W]; T = [w[2] for w in W]
        def off(d):
            """The wall's line set out by d."""
            L = []
            for i, p in enumerate(line):
                a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]; l = math.dist(a, b); n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); n = n if n[0] + n[1] * s > 0 else (-n[0], -n[1]); L.append((p[0] + n[0] * d, p[1] + n[1] * d))
            return L
        def run(L, M, foot, foot2, tops, col):
            """A wall between the lines L (the stand's side) and M, its feet and its top given at each point."""
            for i in range(len(L) - 1):
                c = (M[i][0] - L[i][0] + M[i + 1][0] - L[i + 1][0], M[i][1] - L[i][1] + M[i + 1][1] - L[i + 1][1]); m = math.hypot(*c); c = (c[0] / m, c[1] / m)
                k.face('plaster', [(*L[i], foot[i]), (*L[i + 1], foot[i + 1]), (*L[i + 1], tops[i + 1]), (*L[i], tops[i])], lit(col), (-c[0], -c[1], 0)); k.face('plaster', [(*M[i], foot2[i]), (*M[i + 1], foot2[i + 1]), (*M[i + 1], tops[i + 1]), (*M[i], tops[i])], lit(col), (*c, 0))
                k.face('plaster', [(*L[i], tops[i]), (*L[i + 1], tops[i + 1]), (*M[i + 1], tops[i + 1]), (*M[i], tops[i])], WHITE, (0, 0, 1))
            for i, j in ((0, 1), (-1, -2)): k.face('plaster', [(*L[i], min(foot[i], foot2[i])), (*M[i], min(foot[i], foot2[i])), (*M[i], tops[i]), (*L[i], tops[i])], lit(col), (L[i][0] - L[j][0], L[i][1] - L[j][1], 0))
        N = len(line); run(line, off(0.28), [YT] * N, [YT] * N, T, WHITE)
        # the ramp behind it, up from the terrace to the way in, and its low outer wall
        S = [0.0]
        for p, q in zip(line, line[1:]): S.append(S[-1] + math.dist(p, q))
        Y = [YT + 0.02 + (yp - YT - 0.02) * min(1, max(0, (x - 1.2) / (S[-1] - 1.2))) for x in S]; I, M = off(0.28), off(1.75)
        for i in range(N - 1): k.face('concrete', [(*I[i], Y[i]), (*I[i + 1], Y[i + 1]), (*M[i + 1], Y[i + 1]), (*M[i], Y[i])], lit(FLOOR), (0, 0, 1))
        run(M, off(1.97), Y, [YT] * N, [y + 0.95 for y in Y], WHITE2)
        # the way in: its floor beside the block, and the dark wall at its end
        v0, q = B, 14.1; r9 = math.hypot(M[-1][0] - RC, M[-1][1]); F = lambda r, v: ring(r, s * deg(math.asin(v / r)))
        k.face('concrete', [(*F(r6, v0), yp), (*F(r6, q), yp), (*F(r9, q), yp), (*F(r9, v0), yp)], lit(dim(FLOOR, 0.8)), (0, 0, 1))
        for r, o, y0 in ((r9, -1, yp), (r9 + 0.22, 1, YT)): k.face('plaster', [(*F(r, v0), y0), (*F(r, q), y0), (*F(r, q), yp + 0.95), (*F(r, v0), yp + 0.95)], dim(WHITE2, 0.5 if o < 0 else 0.8), (o, 0, 0))
        k.face('plaster', [(*F(r9, v0), yp + 0.95), (*F(r9, q), yp + 0.95), (*F(r9 + 0.22, q), yp + 0.95), (*F(r9 + 0.22, v0), yp + 0.95)], WHITE2, (0, 0, 1))
        # what a car stops at: the wide wall from the rows and from outside, the ramp's outer wall and its open foot
        for i in (0, 2, 4): wall(line[i], line[i + 2], (-0.3, -s), T[i + 2], 14.2)
        M2 = off(1.97)
        for i in (0, 2, 4): wall(M2[i], M2[i + 2], (0.3, s), Y[i + 2] + 0.9, 12.5)
        wall(M2[-1], F(r9 + 0.22, v0), (1, 0), yp + 0.9, 12.5)
        wall(line[0], M2[0], (-1, 0), 16.0, 12.5)


def hall():
    """What is under and behind the arch: the way behind the steps, the stand, the house under them with its windows, its low
    wing at the back, the blades that carry the arch there, the lattice towers at the front."""
    k, f = kit('hall'), kit('hall_fine')
    T = spread(-23.1, 23.1, 16)
    for a, b in zip(T, T[1:]):
        q = [(*ring(rowr(ROWS), a), YT), (*ring(rowr(ROWS), b), YT), (*ring(toedge(b), b), YT), (*ring(toedge(a), a), YT)]
        k.face('concrete', q, lambda u, v, y: dim(FLOOR, gloom(u, v)), (0, 0, 1))
    for s in (-1, 1):                                                # (by the towers, out to the bridge)
        e = (2.95, s * 27.05, YT); p = [(*ring(rowr(ROWS), s * t), YT) for t in spread(23.1, meets(rowr(ROWS), SIDE, 0.1), 3)] + [(-5.5, s * 27.0, YT)]
        for a, b in zip(p, p[1:]): k.face('concrete', [e, a, b], FLOOR, (0, 0, 1))
    stand(k, f)
    # the house under it: its round wall, windows two by two on two floors, a cornice, and the parapet round the terrace
    A = [84, 74, 64, 54, 44, 34, 25]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(A, A[1:])):
            p, q = at(s * a, podium(a)), at(s * b, podium(b)); l = math.dist(p, q); n = at(s * (a + b) / 2, 1)
            m = (-(q[1] - p[1]) / l, (q[0] - p[0]) / l); m = m if m[0] * n[0] + m[1] * n[1] > 0 else (-m[0], -m[1])
            W = [opening(l / 2 + c - 0.47, l / 2 + c + 0.47, y, y + 1.45, 2, 1, frame=0xe8e6e0, sill=0xc9c6c0, glass=GLASS) for c in (-0.85, 0.85) for y in (9.55, 12.05)] if i else []
            facade(k, p, q, m, 8.0, 15.0, W, WHITE2, yg=8.3)
            for y0, y1, o in ((14.28, 14.42, 0.1), (14.86, 15.02, 0.1)):
                P = lambda e, o, y: (e[0] + m[0] * o, e[1] + m[1] * o, y)
                k.face('plaster', [P(p, o, y0), P(q, o, y0), P(q, o, y1), P(p, o, y1)], WHITE, (*m, 0)); k.face('plaster', [P(p, 0, y1), P(q, 0, y1), P(q, o, y1), P(p, o, y1)], WHITE, (0, 0, 1)); k.face('plaster', [P(p, 0, y0), P(q, 0, y0), P(q, o, y0), P(p, o, y0)], SOFFIT, (0, 0, -1))
            P = lambda e, o, y: (e[0] - m[0] * o, e[1] - m[1] * o, y)
            k.face('plaster', [P(p, 0.28, YT), P(q, 0.28, YT), P(q, 0.28, 15.02), P(p, 0.28, 15.02)], WHITE2, (-m[0], -m[1], 0)); k.face('plaster', [P(p, 0, 15.02), P(q, 0, 15.02), P(q, 0.28, 15.02), P(p, 0.28, 15.02)], WHITE, (0, 0, 1))
            wall(p, q, m, 13.0); wall(P(p, 0.28, 0)[:2], P(q, 0.28, 0)[:2], (-m[0], -m[1]), 15.0, 12.5)
    # the low wing at the back, and its higher middle under a round metal roof
    L = [(19.4, -11.0), (23.2, -10.6), (25.0, -6.5), (25.0, 6.5), (23.2, 10.6), (19.4, 11.0)]; mid = (15.0, 0.0)
    for i, (p, q) in enumerate(zip(L, L[1:])):
        l = math.dist(p, q); m = (-(q[1] - p[1]) / l, (q[0] - p[0]) / l); c = ((p[0] + q[0]) / 2 - mid[0], (p[1] + q[1]) / 2 - mid[1]); m = m if m[0] * c[0] + m[1] * c[1] > 0 else (-m[0], -m[1])
        W = [opening(l / 2 - 0.55, l / 2 + 0.55, y, y + 1.45, 2, 1, frame=0xe8e6e0, sill=0xc9c6c0, glass=GLASS) for y in (9.55, 12.05)] if i in (1, 3) else []
        if i != 2: facade(k, p, q, m, 8.0, 17.0, W, WHITE2, yg=8.3)
        P = lambda e, o, y: (e[0] + m[0] * o, e[1] + m[1] * o, y)
        k.face('plaster', [P(p, 0.12, 16.75), P(q, 0.12, 16.75), P(q, 0.12, 17.05), P(p, 0.12, 17.05)], METAL, (*m, 0))
        k.face('metal', [P(p, 0.12, 17.05), P(q, 0.12, 17.05), (18.6, q[1] * 0.62, 17.75), (18.6, p[1] * 0.62, 17.75)], METAL, (0, 0, 1))
        wall(p, q, m, 16.0)
    W = [opening(1.0 + 2.85 * i, 2.9 + 2.85 * i, y, y + 1.7, 3, 1, frame=0xe8e6e0, sill=0xc9c6c0, glass=GLASS) for i in range(4) for y in (12.0, 15.1)] + [opening(5.2, 7.8, 8.25, 10.9, 4, 1, frame=0x6f7a83, glass=GLASS, depth=0.3)]
    facade(k, (27.0, -6.5), (27.0, 6.5), (1, 0), 8.0, 18.6, W, WHITE2, yg=8.3); wall((27.0, -6.5), (27.0, 6.5), (1, 0), 17.6)
    for s in (-1, 1): facade(k, (19.0, s * 6.5), (27.0, s * 6.5), (0, s), 8.0, 18.6, [], WHITE2, yg=8.3); wall((25.0, s * 6.5), (27.0, s * 6.5), (0, s), 17.6)
    first = len(k.f); bow = [(6.9 * math.sin(rad(t)) / math.sin(rad(40)), 18.55 + 1.25 * (math.cos(rad(t)) - math.cos(rad(40))) / (1 - math.cos(rad(40)))) for t in spread(-40, 40, 8)]
    for (v0, y0), (v1, y1) in zip(bow, bow[1:]): k.face('metal', [(18.4, v0, y0), (27.5, v0, y0), (27.5, v1, y1), (18.4, v1, y1)], METAL, (0, 0, 1))
    soften(k.f[first:], 0.9)
    for (v0, y0), (v1, y1) in zip(bow, bow[1:]): k.face('plaster', [(27.02, v0, 18.5), (27.02, v1, 18.5), (27.02, v1, y1), (27.02, v0, y0)], WHITE, (1, 0, 0)); k.face('paint', [(27.5, v0, y0 - 0.16), (27.5, v1, y1 - 0.16), (27.5, v1, y1 + 0.01), (27.5, v0, y0 + 0.01)], METAL, (1, 0, 0))
    ROOFS.append([18.4, 27.4, -6.7, 6.7, 19.3]); ROOFS.append([18.6, 24.4, -10.6, 10.6, 17.3])
    # white slabs that slope from the parapet up under the arch, and two short piers on the low wing's roof
    for s in (-1, 1):
        e, d = at(s * 52, 1), at(s * 52 + 90, 0.5); r0, r1 = podium(52) - 4.2, podium(52) + 0.05; Q = [(r0, 16.1), (r1, 15.05), (r1, 14.85), (r0, 15.9)]
        P = lambda q, z: (e[0] * q[0] + d[0] * z, e[1] * q[0] + d[1] * z, q[1])
        for (a, b), o in (((Q[0], Q[1]), (0, 0, 1)), ((Q[2], Q[3]), (0, 0, -1)), ((Q[1], Q[2]), (*e, 0)), ((Q[3], Q[0]), (-e[0], -e[1], 0))): k.face('plaster', [P(a, -1), P(b, -1), P(b, 1), P(a, 1)], WHITE, o)
        for z in (-1, 1): k.face('plaster', [P(q, z) for q in Q], WHITE2, (d[0] * z, d[1] * z, 0))
        turned(k, 'plaster', at(s * 52, r0 + 0.35), at(s * 52 + 90, 1), 1.0, 0.3, YT, 15.95, WHITE2, 'tb'); post(*at(s * 52, r0 + 0.35), 0.4, 0.45, 16.1)
        wall(P(Q[0], -1)[:2], P(Q[1], -1)[:2], (-d[0], -d[1]), 16.0, 12.5); wall(P(Q[0], 1)[:2], P(Q[1], 1)[:2], (d[0], d[1]), 16.0, 12.5)
        turned(k, 'plaster', at(s * 27, 20.6), at(s * 27, 1), 1.3, 0.5, 17.0, 19.4, WHITE, 'b')
    towers()


def towers():
    """A tower each side at the front: a round column on the steps, a lattice beside it and back along the bridge's end."""
    k, f = kit('hall'), kit('hall_fine')
    for s in (-1, 1):
        k.lathe('plaster', -5.6, s * 26.45, [(0.62, 11.6), (0.62, 12.6), (0.44, 12.75), (0.44, under(-5.6, s * 26.45) + 0.2)], WHITE, 12, False)
        k.lathe('plaster', 3.3, s * 27.75, [(0.34, 8.0), (0.34, under(3.0, s * 26.6) + 0.5)], WHITE, 10, False)
        P = {'a': (-6.5, 27.75), 'b': (-2.3, 27.5), 'c': (3.1, 27.2), 'd': (-2.3, 26.3), 'e': (3.1, 25.9)}
        top = {n: under(p[0], s * p[1] * 0.97) + 0.35 for n, p in P.items()}
        pt = lambda n, y: (P[n][0], s * P[n][1], y)
        for n in P: k.tube('paint', [pt(n, YT if n != 'a' else 13.2), pt(n, top[n])], 0.13, WHITE, 6)
        LV = [17.85, 20.3, 22.6, 24.6]
        beams = [('a', 'b'), ('b', 'c'), ('d', 'e'), ('b', 'd'), ('c', 'e'), ('a', 'd')]
        for m, n in beams:
            ys = [y for y in LV if y < min(top[m], top[n]) + 0.1]
            for y in ys: k.tube('paint', [pt(m, y), pt(n, y)], 0.085, WHITE, 5)
            for i, (y, y2) in enumerate(zip(ys, ys[1:])):
                A, B = (m, n) if i % 2 else (n, m); f.tube('paint', [pt(A, y), pt(B, y2)], 0.06, WHITE, 5)
                f.tube('paint', [lerp(pt(m, y), pt(n, y), 0.5), pt(B, y2)], 0.05, WHITE2, 5)
            if ys and (m, n) in (('a', 'b'), ('a', 'd'), ('b', 'c'), ('d', 'e')):                 # (up under the arch, the higher corner's)
                hi = m if top[m] > top[n] else n; lo = n if hi == m else m; k.tube('paint', [pt(lo, ys[-1]), pt(hi, top[hi] - 0.1)], 0.07, WHITE, 5)
        for y in (15.8,): f.tube('paint', [pt('a', y), pt('b', y)], 0.06, WHITE, 5)
        for q in range(3): y = 14.6 + q * 2.4; f.tube('paint', [(-5.6, s * 26.45, y), pt('a', y + 1.2)], 0.05, WHITE2, 5)
        # the white plate between the column and the lattice, over the way's edge
        A = [(-5.2, 13.8), (-2.4, 13.8), (-2.4, 16.2), (-3.4, 16.2)]
        for o in (27.0, 27.16): k.face('plaster', [(u, s * o, y) for u, y in A], WHITE, (0, s * (1 if o > 27.1 else -1), 0))
        for (u0, y0), (u1, y1) in zip(A[1:], A[2:] + A[:1]): k.face('plaster', [(u0, s * 27.0, y0), (u1, s * 27.0, y1), (u1, s * 27.16, y1), (u0, s * 27.16, y0)], WHITE, (0 if y0 == y1 else (1 if u0 == u1 else -1), 0, 1))
        # the two slanting plates over the terrace's corner
        for v, y in ((25.6, 18.2), (26.9, 18.9)): f.bar('paint', (3.1, s * v, y), (8.8, s * v, y), 0.09, 0.09, WHITE2)
        for a, b in ((4.3, 6.3), (6.7, 8.8)): k.face('sheet', [(a, s * 25.0, 18.0), (b, s * 25.0, 18.0), (b, s * 27.2, 19.1), (a, s * 27.2, 19.1)], WHITE, (0, -s, 1))
        post(-5.6, s * 26.45, 0.55, 0.55, 26.0); post(3.3, s * 27.75, 0.35, 0.35, 26.0); post(-2.3, s * 26.9, 0.2, 0.75, 26.0); post(3.1, s * 26.55, 0.2, 0.75, 26.0)
        wall((-5.2, s * 27.0), (-2.4, s * 27.0), (0, -s), 16.0, 12.5); wall((-5.2, s * 27.16), (-2.4, s * 27.16), (0, s), 16.0, 12.5)


# ---------------------------------------------------------------- the ring bridge: two arms round the lawns, from the arch out to the benches' upper way
CC = (-32.0, 30.0)
W_IN = {-50: 28.3, -45: 28.28, -40: 28.26, -35: 28.2, -30: 28.24, -25: 28.3, -20: 28.14, -15: 27.87, -10: 27.83, -5: 27.75, 0: 27.47, 5: 27.22, 10: 27.11, 15: 26.92, 20: 26.52, 25: 26.29, 30: 26.04, 35: 25.72, 40: 25.43, 45: 25.24, 50: 25.11, 55: 25.1, 60: 25.2, 65: 25.45, 70: 25.8, 75: 26.4, 80: 27.1, 85: 27.6, 86: 27.8}
W_OUT = {-50: 32.8, -45: 32.8, -40: 32.84, -35: 32.9, -30: 33.0, -25: 32.9, -20: 32.75, -15: 32.6, -10: 32.5, -5: 32.0, 0: 31.9, 5: 32.0, 10: 32.26, 15: 31.4, 20: 31.1, 25: 30.97, 30: 30.66, 35: 30.4, 40: 30.0, 45: 29.8, 50: 29.57, 55: 29.6, 60: 29.7, 65: 30.0, 70: 30.5, 75: 31.0, 80: 31.7, 85: 32.5, 90: 33.7, 95: 35.0}
W_Y = {-50: 13.55, -45: 13.8, -30: 13.87, -20: 14.05, -5: 14.2, 5: 14.17, 15: 14.07, 20: 13.97, 35: 14.0, 50: 13.93, 65: 13.92, 80: 13.82, 90: 13.8}
E_IN = {12: 26.45, 15: 26.34, 20: 26.0, 25: 25.8, 30: 25.5, 35: 25.1, 40: 24.9, 45: 24.7, 50: 24.6, 55: 24.5, 60: 24.6, 65: 24.9, 70: 25.3, 75: 25.9, 80: 26.6, 85: 27.2, 86: 27.5}
E_OUT = {12: 30.8, 15: 30.75, 20: 30.45, 25: 30.15, 30: 30.0, 35: 29.55, 40: 29.2, 45: 29.05, 50: 29.0, 55: 29.0, 60: 29.3, 65: 29.55, 70: 30.0, 75: 30.5, 80: 31.35, 85: 32.45, 90: 33.6, 95: 35.0}
E_Y = {12: 13.68, 20: 13.75, 30: 13.78, 90: 13.8}
ARMS = [(-1, W_IN, W_OUT, W_Y, -50, 15, [25, 35, 45.5, 56, 66, 76]), (1, E_IN, E_OUT, E_Y, 12, 34, [44, 55, 66, 77])]             # (side, edges, heights, where it begins, how far it is closed under, its columns)
def tab(T, t): return float(np.interp(t, list(T), list(T.values())))
def arm(s, t, r): return CC[0] + r * math.sin(rad(t)), s * (CC[1] + r * math.cos(rad(t)))
CLOSE, PAR = 86.0, 0.62                                                  # (the wall under it by the arch; its parapet over the deck)


def bridge():
    k, f = kit('bridge'), kit('bridge_fine')
    for s, IN, OUT, YY, t0, shut, cols in ARMS:
        T = spread(t0, CLOSE, round((CLOSE - t0) / 3.4))
        inner, outer = (lambda t, o=0.0: arm(s, t, tab(IN, t) + o)), (lambda t, o=0.0: arm(s, t, tab(OUT, t) - o)); y = lambda t: tab(YY, t)
        parapet = lambda t: PAR * min(1, max(0.0, (t - t0) / 5)) if s < 0 else PAR
        def strip(part, A, B, col, out):
            for i, (a, b) in enumerate(zip(T, T[1:])):
                m = (a + b) / 2; e = (math.sin(rad(m)), s * math.cos(rad(m))); o = {'in': (-e[0], -e[1], 0), 'out': (*e, 0), 'up': (0, 0, 1), 'down': (0, 0, -1)}[out]
                k.face(part, [A(a), A(b), B(b), B(a)], col, o)
        c3 = lambda g, o, h: (lambda t: (*g(t, o), y(t) + h(t) if callable(h) else y(t) + h))
        deck = lambda u, v, yy: dim(FLOOR, 0.97 + 0.03 * math.sin(u * 0.8 + v * 0.6))
        strip('concrete', c3(inner, 0.2, 0), lambda t: (*lerp(inner(t, 0.2), outer(t, 0.2), 0.5), y(t)), deck, 'up'); strip('concrete', lambda t: (*lerp(inner(t, 0.2), outer(t, 0.2), 0.5), y(t)), c3(outer, 0.2, 0), deck, 'up')
        foot = lambda u, v, yy: WHITE if yy > 13.6 else dim(WHITE, 0.95)
        for g, way, back in ((inner, 'in', 'out'), (outer, 'out', 'in')):
            strip('concrete', c3(g, 0, -1.12), c3(g, 0, parapet), foot, way); strip('concrete', c3(g, 0.2, 0), c3(g, 0.2, parapet), WHITE2, back); strip('concrete', c3(g, 0, parapet), c3(g, 0.2, parapet), WHITE, 'up')
            strip('concrete', c3(g, 0.42, -1.12), c3(g, 0.42, -0.5), SOFFIT, back); strip('concrete', c3(g, 0, -1.12), c3(g, 0.42, -1.12), SOFFIT, 'down')
        strip('concrete', c3(inner, 0.42, -0.5), c3(outer, 0.42, -0.5), dim(SOFFIT, 0.86), 'down')
        # its columns, two and two with a beam between them
        for t in cols:
            e = (math.sin(rad(t)), s * math.cos(rad(t))); a, b = inner(t, 0.3), outer(t, 0.3)
            for q in (a, b): turned(k, 'concrete', q, (-e[1], e[0]), 0.56, 0.6, 8.0, y(t) - 1.1, WHITE, 'tb'); post(*q, 0.32, 0.32, 12.9)
            m = lerp(a, b, 0.5); turned(k, 'concrete', m, e, math.dist(a, b) - 0.5, 0.46, y(t) - 1.05, y(t) - 0.45, dim(SOFFIT, 0.92), 'taz')
        # closed under its far end: a white wall with small windows and doors
        E = spread(t0 if s > 0 else -47, shut, round((shut - max(t0, -47)) / 6)); y1 = 12.95
        for i, (a, b) in enumerate(zip(E, E[1:])):
            p, q = inner(a, 0.32), inner(b, 0.32); l = math.dist(p, q); m = (a + b) / 2; e = (math.sin(rad(m)), s * math.cos(rad(m)))
            W = []
            if s < 0 and i in (3, 4, 6, 8): W = [opening(l / 2 - 0.35, l / 2 + 0.35, 11.6, 12.3, 1, 1, frame=0xe8e6e0, glass=GLASS)]
            if s < 0 and i in (5, 9): W = [opening(l / 2 - 0.5, l / 2 + 0.5, 9.3 if i == 9 else 9.75, 11.7, 1, 1, frame=0x6f7a83, glass=GLASS, panel=0.95, door=0x8d979e, depth=0.2)]
            facade(k, p, q, (-e[0], -e[1]), 8.0, y1, W, WHITE2, part='concrete', yg=9.4 if s < 0 else 11.0); wall(p, q, (-e[0], -e[1]), y1 - 0.2)
            p, q = outer(a, 0.32), outer(b, 0.32); facade(k, p, q, e, 7.0 if s < 0 else 8.0, y1, [], WHITE2, part='concrete', yg=10.5 if s < 0 else 12.0); wall(p, q, e, y1 - 0.2)
        for t in (shut,):
            e = (math.cos(rad(t)), -s * math.sin(rad(t))); facade(k, inner(t, 0.32), outer(t, 0.32), e, 8.0, y(t) - 0.5, [], dim(WHITE2, 0.9), part='concrete', yg=8.6); wall(inner(t, 0.32), outer(t, 0.32), e, y1 - 0.2)
        # the lighter railing on the deck, inside the low edge
        rail(f, [(*inner(t, 1.35), y(t)) for t in spread(max(t0 + 4, -22), CLOSE - 1, 40)], 1.0, 1.9, (0.5, 1.0))
        rail(f, [(*outer(t, 0.1), y(t) + PAR) for t in (spread(11, 27, 8) if s < 0 else spread(14, CLOSE, 24))], 0.5, 1.9, (1.0,))
        for a, b in zip(spread(t0 + (3 if s < 0 else 1.5), CLOSE, 24), spread(t0 + (3 if s < 0 else 1.5), CLOSE, 24)[1:]):
            m = (a + b) / 2; e = (math.sin(rad(m)), s * math.cos(rad(m)))
            o = 1.4 if a > max(t0 + 4, -22) else 0.2; wall(inner(a, o), inner(b, o), e, 15.0, 12.7); wall(outer(a, 0.2), outer(b, 0.2), (-e[0], -e[1]), 15.0, 12.7)
        # by the arch: the deck widens to the end wall and the tower, over a closed room
        c, w2, w3, j = inner(CLOSE), (SIDE[2][0], s * SIDE[2][1]), (-5.5, s * 27.0), (2.95, s * 27.05); rim = [outer(CLOSE), outer(90.5), j]
        fan = [w2, w3, j, rim[1], rim[0]]
        for a, b in zip(fan, fan[1:]): k.face('concrete', [(*c, YT), (*a, YT), (*b, YT)], deck, (0, 0, 1))
        l = math.dist(c, w2); n = ((w2[1] - c[1]) / l, -(w2[0] - c[0]) / l); n = n if n[0] < 0 else (-n[0], -n[1])
        W = [opening(l * q - 0.32, l * q + 0.32, 12.2, 12.75, 1, 1, frame=0xe8e6e0, glass=GLASS) for q in (0.3, 0.5, 0.7)] + ([opening(0.35, 1.3, 8.2, 10.4, 1, 1, frame=0x6f7a83, glass=GLASS, panel=0.95, door=0x8d979e, depth=0.2)] if s > 0 else [])
        facade(k, c, w2, n, 8.0, YT + PAR, W, WHITE, part='concrete', yg=8.3); wall(c, w2, n, 13.0)
        i0, i1 = (c[0] - n[0] * 0.2, c[1] - n[1] * 0.2), (w2[0] - n[0] * 0.2, w2[1] - n[1] * 0.2)
        k.face('concrete', [(*i0, YT), (*i1, YT), (*i1, YT + PAR), (*i0, YT + PAR)], WHITE2, (-n[0], -n[1], 0)); k.face('concrete', [(*c, YT + PAR), (*w2, YT + PAR), (*i1, YT + PAR), (*i0, YT + PAR)], WHITE, (0, 0, 1)); wall(i0, i1, (-n[0], -n[1]), 15.0, 12.7)
        e = (-math.cos(rad(CLOSE)), s * math.sin(rad(CLOSE))); facade(k, c, rim[0], e, 8.0, YT - 0.4, [], WHITE2, part='concrete', yg=8.3); wall(c, rim[0], e, 13.0)
        for a, b in zip(rim, rim[1:]):
            l = math.dist(a, b); m = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); m = m if m[1] * s > 0 else (-m[0], -m[1])
            W = [opening(l / 2 - 0.5, l / 2 + 0.5, 8.25, 10.5, 1, 1, frame=0x6f7a83, glass=GLASS, panel=0.95, door=0x8d979e, depth=0.2)] if a is rim[0] else []
            facade(k, a, b, m, 8.0, YT + PAR, W, WHITE2, part='concrete', yg=8.3); wall(a, b, m, 13.0)
            P = lambda e, o, yy: (e[0] - m[0] * o, e[1] - m[1] * o, yy); k.face('concrete', [P(a, 0.2, YT), P(b, 0.2, YT), P(b, 0.2, YT + PAR), P(a, 0.2, YT + PAR)], WHITE2, (-m[0], -m[1], 0)); k.face('concrete', [P(a, 0, YT + PAR), P(b, 0, YT + PAR), P(b, 0.2, YT + PAR), P(a, 0.2, YT + PAR)], WHITE, (0, 0, 1))
            wall(P(a, 0.2, 0)[:2], P(b, 0.2, 0)[:2], (-m[0], -m[1]), 15.0, 12.7)


# ---------------------------------------------------------------- the benches: two fans of rows round a middle under the arch
SC = 15.0
IN_Y = [8.73, 8.88, 9.06, 9.23, 9.40, 9.57, 9.72, 9.88, 10.03, 10.20, 10.33, 10.47, 10.63, 10.76, 10.90, 11.05, 11.22, 11.38, 11.56, 11.70, 11.87, 12.02, 12.19, 12.35, 12.53, 12.69, 12.85, 13.01, 13.18, 13.35]
OUT_Y = [14.71, 14.93, 15.14, 15.33, 15.55, 15.76, 15.97, 16.17, 16.38, 16.59, 16.89, 17.17, 17.48, 17.79, 18.09, 18.43, 18.73, 19.04, 19.33, 19.65, 19.96, 20.24, 20.54, 20.84, 21.13, 21.43, 21.74, 22.05, 22.35, 22.64, 22.92]
FANS = [dict(r=55.0, run=0.98, y=IN_Y, edge=30.6, blocks=[(-30.2, -17.7), (-16.5, 'c'), ('c', 16.5), (17.7, 30.2)]),
        dict(r=90.55, run=1.0, y=OUT_Y, edge=31.3, blocks=[(-31.0, -22.2), (-20.9, -12.0), (-10.9, 'c'), ('c', 10.4), (11.45, 20.5), (21.5, 31.0)])]
SHORT, NARROW = 20, 21.8                                                   # (from this row on the upper fan is only this wide, between its side walls)
SEAT = 0.42
LIFT = lambda F, i: (F['y'][min(i + 1, len(F['y']) - 1)] - F['y'][max(i - 1, 0)]) / (2 if 0 < i < len(F['y']) - 1 else 1) / 2 + 0.05          # (the steps are drawn so far over the map's ground, which goes through their middles)
def seat(r, th): return SC - r * math.cos(rad(th)), r * math.sin(rad(th))
def blocks(F, i):
    """A row's benches: (from, to) in degrees, the middle way 3 m to each side of the axis."""
    r = F['r'] + F['run'] * i; upper = F is FANS[1]
    for a, b in F['blocks']:
        if upper and i >= SHORT and (a == -31.0 or b == 31.0): continue
        gap = (4.7, 3.4) if upper and i >= 24 else (3.7, 2.8) if upper else (3.1, 3.1)
        yield (deg(math.asin(gap[1] / r)) if a == 'c' else a), (-deg(math.asin(gap[0] / r)) if b == 'c' else b)


def benches():
    for F, name in zip(FANS, ('lower', 'upper')):
        k, f = kit('seats_' + name), kit('steps_' + name + '_fine')
        for i, y0 in enumerate(F['y']):
            r = F['r'] + F['run'] * i; y = y0 + LIFT(F, i); w = NARROW - 0.2 if F is FANS[1] and i >= SHORT else F['edge']; last = F['y'][i - 1] + LIFT(F, i - 1) if i else y - 0.35
            T = spread(-w, w, 16 if w > 25 else 12)
            for a, b in zip(T, T[1:]):
                P = lambda rr, t, yy: (*seat(rr, t), yy); c = 0.94 + 0.07 * rnd.random()
                f.face('concrete', [P(r, a, last - 0.02), P(r, b, last - 0.02), P(r, b, y), P(r, a, y)], dim(RISE, c), (1, 0, 0)); f.face('concrete', [P(r, a, y), P(r, b, y), P(r + F['run'], b, y), P(r + F['run'], a, y)], dim(STONE, c), (0, 0, 1))
            for a, b in blocks(F, i):
                T = spread(a, b, max(2, round(rad(b - a) * r / 4.6))); wc = dim(WOOD, 0.88 + 0.16 * rnd.random())
                for a1, b1 in zip(T, T[1:]):
                    c = dim(wc, 0.95 + 0.07 * rnd.random()); t = y + SEAT; P = lambda rr, q, yy: (*seat(rr, q), yy)
                    k.face('wood', [P(r + 0.06, a1, t), P(r + 0.06, b1, t), P(r + 0.48, b1, t), P(r + 0.48, a1, t)], c, (0, 0, 1)); k.face('wood', [P(r + 0.06, a1, t - 0.08), P(r + 0.06, b1, t - 0.08), P(r + 0.06, b1, t), P(r + 0.06, a1, t)], dim(c, 0.86), (1, 0, 0))
                    k.face('concrete', [P(r + 0.16, a1, y - 0.1), P(r + 0.16, b1, y - 0.1), P(r + 0.16, b1, t - 0.08), P(r + 0.16, a1, t - 0.08)], dim(RISE, 0.72), (1, 0, 0)); k.face('concrete', [P(r + 0.42, a1, y - 0.1), P(r + 0.42, b1, y - 0.1), P(r + 0.42, b1, t), P(r + 0.42, a1, t)], dim(RISE, 0.8), (-1, 0, 0))
                for q, s in ((a, -1), (b, 1)): k.face('concrete', [(*seat(r + 0.06, q), y - 0.1), (*seat(r + 0.48, q), y - 0.1), (*seat(r + 0.48, q), y + SEAT), (*seat(r + 0.06, q), y + SEAT)], dim(STONE, 0.9), (0, s, 0))
            # half steps in the ways between the blocks
            B = list(blocks(F, i)); up = (F['y'][i + 1] + LIFT(F, i + 1) if i + 1 < len(F['y']) else y + 0.3) - y
            for (_, a), (b, _) in zip(B, B[1:]):
                P = lambda rr, q, yy: (*seat(rr, q), yy); r1, r2, h = r + F['run'] / 2, r + F['run'], up / 2
                f.face('concrete', [P(r1, a, y), P(r1, b, y), P(r1, b, y + h), P(r1, a, y + h)], RISE, (1, 0, 0)); f.face('concrete', [P(r1, a, y + h), P(r1, b, y + h), P(r2, b, y + h), P(r2, a, y + h)], STEP, (0, 0, 1))


# ---------------------------------------------------------------- the wall behind the benches, the white pavilion in its middle
def rear():
    k = kit('rear'); P = lambda r, t, y: (*seat(r, t), y)
    def curve(r, a, b, y0, y1, n, wide=0.36, ledge=None, out=19.0):
        T = spread(a, b, n)
        for p, q in zip(T, T[1:]):
            m = seat(1, (p + q) / 2); e = (m[0] - SC, m[1])
            k.face('concrete', [P(r, p, y0), P(r, q, y0), P(r, q, y1), P(r, p, y1)], WHITE2, (-e[0], -e[1], 0)); k.face('concrete', [P(r, p, y1), P(r, q, y1), P(r + wide, q, y1), P(r + wide, p, y1)], WHITE, (0, 0, 1))
            for a0, a1, c in ((out - 0.9, out + 0.5, dim(WHITE, 0.84)), (out + 0.5, y1, WHITE)): k.face('concrete', [P(r + wide, p, a0), P(r + wide, q, a0), P(r + wide, q, a1), P(r + wide, p, a1)], c, (*e, 0))
            if ledge: k.face('concrete', [P(ledge[0], p, ledge[1]), P(ledge[0], q, ledge[1]), P(r, q, ledge[1]), P(r, p, ledge[1])], FLOOR, (0, 0, 1)); k.face('concrete', [P(ledge[0], p, ledge[1] - 0.5), P(ledge[0], q, ledge[1] - 0.5), P(ledge[0], q, ledge[1]), P(ledge[0], p, ledge[1])], RISE, (-e[0], -e[1], 0))
            wall(seat(r, p), seat(r, q), (-e[0], -e[1]), y1 + 0.2); wall(seat(r + wide, p), seat(r + wide, q), e, y1 - 0.5)
    for s in (-1, 1):
        a, b = sorted((s * 12.1, s * 21.9)); curve(120.9, a, b, 22.0, 23.3, 6, ledge=(120.0, 22.4))
        a, b = sorted((s * 3.7, s * 12.1)); curve(122.2, a, b, 22.6, 23.9, 5, ledge=(121.2, 22.97))
        p, q = seat(120.9, s * 12.1), seat(122.56, s * 12.1); k.face('concrete', [(*p, 22.0), (*q, 22.0), (*q, 23.9), (*p, 23.9)], WHITE2, (0, s, 0)); k.face('concrete', [(*p, 22.0), (*q, 22.0), (*q, 23.9), (*p, 23.9)], WHITE2, (0, -s, 0))
        # the side walls, rising with the steps
        n = 5
        for i in range(n):
            r0, r1 = 110 + 11.26 * i / n, 110 + 11.26 * (i + 1) / n; y0, y1 = 20.75 + 2.55 * i / n, 20.75 + 2.55 * (i + 1) / n; w = deg(0.34 / 115)
            for t, d in ((21.9, -1), (21.9 + w, 1)): k.face('concrete', [P(r0, s * t, 18.0), P(r1, s * t, 18.0), P(r1, s * t, y1), P(r0, s * t, y0)], WHITE if d > 0 else WHITE2, (0, s * d, 0))
            k.face('concrete', [P(r0, s * 21.9, y0), P(r1, s * 21.9, y1), P(r1, s * (21.9 + w), y1), P(r0, s * (21.9 + w), y0)], WHITE, (0, 0, 1))
        k.face('concrete', [P(110, s * 21.9, 18.0), P(110, s * (21.9 + w), 18.0), P(110, s * (21.9 + w), 20.75), P(110, s * 21.9, 20.75)], WHITE, (1, 0, 0))
        n = at(-s * 21.9 + 90, s); n = (math.sin(rad(21.9)), s * math.cos(rad(21.9))); wall(seat(110, s * 21.9), seat(121.2, s * 21.9), (-n[0], -n[1]), 23.4); wall(seat(110, s * (21.9 + w)), seat(121.2, s * (21.9 + w)), n, 21.5)
    # the middle: a higher wall with three openings on its outer side, the pavilion before it on four corner piers
    U0, U1, V0, V1 = -99.8, -105.8, -4.3, 3.0
    turned(k, 'concrete', (-106.95, -1.0), (0, 1), 14.0, 0.4, 22.4, 25.9, WHITE, 'b')
    k.box('concrete', -107.15, -107.9, -8.0, 6.0, 22.6, 25.9, WHITE, '')
    for a, b in ((-8.0, -6.4), (-3.9, -2.6), (0.4, 1.7), (4.6, 6.0)): k.box('concrete', -107.15, -107.9, a, b, 18.0, 22.6, lambda u, v, y: dim(WHITE, 0.85 if y < 19 else 1), 'tbe')
    k.face('paint', [(-107.2, -8.0, 18.0), (-107.2, 6.0, 18.0), (-107.2, 6.0, 22.6), (-107.2, -8.0, 22.6)], 0x8b929a, (-1, 0, 0))
    for v in (-8.0, 6.0): k.face('concrete', [(-106.75, v, 22.0), (-107.9, v, 22.0), (-107.9, v, 25.9), (-106.75, v, 25.9)], WHITE, (0, v, 0))
    wall((-107.9, -8.0), (-107.9, 6.0), (-1, 0), 25.4); wall((-106.75, -8.0), (-106.75, 6.0), (1, 0), 26.0)
    k.box('concrete', U1 - 0.95, U0 + 1.0, V0, V1, 22.3, 22.97, FLOOR, 'b')
    for u in (U0, U1):
        for v, d in ((V0, 1), (V1, -1)):
            i = 1 if u == U1 else -1; k.box('concrete', u, u + i * 0.95, v, v + d * 0.32, 22.97, 24.5, WHITE, 'tb'); k.box('concrete', u, u + i * 0.32, v + d * 0.32, v + d * 0.95, 22.97, 24.5, WHITE, 'tb'); post(u + i * 0.45, v + d * 0.45, 0.5, 0.5, 24.6)
    k.box('concrete', U1, U0, V0, V1, 24.45, 24.9, WHITE, '')
    for u0, u1, v0, v1 in ((U0, U0 - 0.25, V0, V0 + 2.3), (U0, U0 - 0.25, V1 - 2.3, V1), (U0 - 0.25, U0 - 2.0, V0, V0 + 0.25), (U0 - 0.25, U0 - 2.0, V1 - 0.25, V1), (U1 + 1.8, U1, V0, V0 + 0.25), (U1 + 1.8, U1, V1 - 0.25, V1), (U1 + 0.25, U1, V0 + 0.25, V1 - 0.25)): k.box('concrete', u0, u1, v0, v1, 24.9, 25.9, WHITE, 'b')
    f = kit('rear_fine')
    rail(f, [(U0 - 0.12, V0 + 2.3, 24.9), (U0 - 0.12, V1 - 2.3, 24.9)], 0.95, 0.5, (0.12, 1.0), 0x6d7780)
    for v in (V0 + 0.12, V1 - 0.12): rail(f, [(U0 - 2.0, v, 24.9), (U1 + 1.8, v, 24.9)], 0.95, 0.3, (0.12, 1.0), 0x6d7780, 0.035)
    first = len(k.f)                                                       # (its round floor, out over the middle way)
    for i in range(8):
        a, b = rad(-90 + 180 * i / 8), rad(-90 + 180 * (i + 1) / 8); c = (U0 + 1.0, (V0 + V1) / 2); p, q = (c[0] + 1.6 * math.cos(a), c[1] + 3.3 * math.sin(a)), (c[0] + 1.6 * math.cos(b), c[1] + 3.3 * math.sin(b))
        k.face('concrete', [(*c, 22.6), (*p, 22.6), (*q, 22.6)], FLOOR, (0, 0, 1)); k.face('concrete', [(*p, 19.6), (*q, 19.6), (*q, 22.6), (*p, 22.6)], RISE, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)); wall(p, q, (math.cos((a + b) / 2), math.sin((a + b) / 2)), 22.4)
    ROOFS.append([U1, U0, V0, V1, 24.9]); ROOFS.append([U1 - 0.95, U0 + 1.0, V0, V1, 22.97])


# ---------------------------------------------------------------- the control house on the west arm, the fire on the east
def tower():
    k, f = kit('tower'), kit('tower_fine')
    F = lambda a, b, out, y0, y1, W, col=WHITE, yg=None: (facade(k, a, b, out, y0, y1, W, col, yg=yg if yg is not None else y0 + 0.4), wall(a, b, out, y1 - 0.5))
    u0, u1, v0, v1 = -39.6, -28.5, -68.3, -61.9; big = lambda s, y, h, w=2.05: opening(s - w / 2, s + w / 2, y, y + h, 2, 1, frame=0xf3f1ec, glass=0x5b7387, sill=0xd5d2cc, depth=0.2, fw=0.08)
    F((u0, v1), (u1, v1), (0, 1), 8.4, 21.3, [big(1.7 + 2.55 * i, 18.0, 1.75) for i in range(4)] + [big(1.7 + 2.55 * i, 15.0, 1.4, 1.5 if i == 1 else 1.9) for i in (0, 1, 3)] + [opening(6.2, 7.25, 14.2, 16.4, 1, 1, frame=0x6f7a83, glass=GLASS, panel=0.3, door=0x8d979e, depth=0.2)], yg=14.1)
    F((u1, v0), (u1, v1), (1, 0), 8.4, 21.3, [big(4.9, 18.0, 1.75, 1.6), big(4.9, 15.0, 1.4, 1.6)], yg=14.2); F((u0, v0), (u0, v1), (-1, 0), 8.4, 21.3, [big(5.35, 18.0, 1.75, 1.3), big(5.35, 15.0, 1.4, 1.3)], yg=14.2)
    F((u0, v0), (u1, v0), (0, -1), 8.4, 21.3, [])
    # the grey board on its side to the benches
    k.box('paint', u0 - 0.1, u0, -67.7, -63.6, 15.4, 20.7, 0x66696d, 'e')
    def flat(a, b, c, d, y, top, floor=FELT, wide=0.24):
        """A flat roof inside its parapet: from (a, c) to (b, d)."""
        k.box('concrete', a + wide, b - wide, c + wide, d - wide, y - 0.05, y, floor, 'bwens')
        for q in ((a, b, c, c + wide), (a, b, d - wide, d), (a, a + wide, c + wide, d - wide), (b - wide, b, c + wide, d - wide)): k.box('plaster', *q, y - 0.05, top, WHITE, 'b')
        ROOFS.append([a, b, c, d, y])
    flat(u0, u1, v0, v1, 21.05, 21.32, 0xcfc6b6)
    # the round blue light on the roof
    ARC = [(-2.35, 21.05), (-2.3, 22.6), (-2.0, 23.35), (-1.4, 23.72), (-0.7, 23.98), (0, 24.07), (0.7, 23.98), (1.4, 23.72), (2.0, 23.35), (2.3, 22.6), (2.35, 21.05)]; first = len(k.f)
    for (a, y), (b, z) in zip(ARC, ARC[1:]): k.face('paint', [(-34 + a, -67.6, y), (-34 + b, -67.6, z), (-34 + b, -63.5, z), (-34 + a, -63.5, y)], VAULT, (a + b, 0, 0.6))
    soften(k.f[first:], 0.7)
    for (a, y), (b, z) in zip(ARC, ARC[1:]): k.face('glass', [(-34 + a, -63.55, 21.0), (-34 + b, -63.55, 21.0), (-34 + b, -63.55, z), (-34 + a, -63.55, y)], 0x6b8ba4, (0, 1, 0)); f.bar('paint', (-34 + a, -63.5, y), (-34 + b, -63.5, z), 0.1, 0.12, WHITE)
    for i in range(1, 6): v = -67.6 + 4.1 * i / 6; [f.bar('paint', (-34 + a, v, y + 0.01), (-34 + b, v, z + 0.01), 0.05, 0.05, METAL, 'az') for (a, y), (b, z) in zip(ARC, ARC[1:])]
    # the higher part behind, its top edge bowed towards the front
    a, b, c, d = -37.5, -30.4, -71.5, -68.3
    F((a, c), (b, c), (0, -1), 8.4, 24.9, [opening(3.0, 4.1, y, y + 1.4, 2, 1, frame=0xf3f1ec, glass=GLASS, sill=0xd5d2cc) for y in (12.0, 16.0, 20.0)]); F((a, c), (a, d), (-1, 0), 8.4, 24.9, []); F((b, c), (b, d), (1, 0), 8.4, 24.9, []); F((a, d), (b, d), (0, 1), 21.0, 24.9, [])
    flat(a, b, c, d, 24.2, 25.1, 0x8d8f92)
    first = len(k.f); bow = [(a + (b - a) * i / 8, 25.1 + 0.62 * math.sin(math.pi * i / 8)) for i in range(9)]
    for (p, y), (q, z) in zip(bow, bow[1:]):
        for v, o in ((d, 1), (d - 0.24, -1)): k.face('plaster', [(p, v, 25.0), (q, v, 25.0), (q, v, z), (p, v, y)], WHITE, (0, o, 0))
        k.face('plaster', [(p, d - 0.24, y), (q, d - 0.24, z), (q, d, z), (p, d, y)], WHITE, (0, 0, 1))
    # the low wings, dark felt on them, the sun panels on the one to the benches
    small = lambda s, y=11.2: opening(s - 0.55, s + 0.55, y, y + 1.3, 2, 1, frame=0xe8e6e0, glass=GLASS, sill=0xc9c6c0)
    F((-45.2, -63.8), (-39.6, -63.8), (0, 1), 8.4, 14.6, [small(1.7), small(3.9)]); F((-45.2, -73.6), (-45.2, -63.8), (-1, 0), 8.4, 14.6, [small(2.4), small(5.0), small(7.6)]); F((-45.2, -73.6), (-41.8, -73.6), (0, -1), 8.4, 14.6, []); F((-41.8, -76.4), (-41.8, -73.6), (-1, 0), 8.4, 14.6, [])
    F((-41.8, -76.4), (-25.8, -76.4), (0, -1), 8.4, 14.6, [small(2.0 + 2.4 * i) for i in range(6)]); F((-25.8, -76.4), (-25.8, -73.6), (1, 0), 8.4, 14.6, []); F((-25.8, -73.6), (-22.4, -73.6), (0, -1), 8.4, 14.6, [])
    F((-22.4, -73.6), (-22.4, -63.8), (1, 0), 8.0, 14.6, [small(2.4), small(5.0), small(7.6)]); F((-28.5, -63.8), (-22.4, -63.8), (0, 1), 8.0, 14.6, [small(3.0), small(5.0)])
    flat(-45.2, -39.6, -73.6, -63.8, 14.2, 14.62); flat(-28.5, -22.4, -73.6, -63.8, 14.2, 14.62); flat(-41.8, -25.8, -76.4, -71.5, 14.2, 14.62)
    k.box('concrete', -39.6, -37.5, -71.5, -68.3, 14.15, 14.2, FELT, 'bwens'); k.box('concrete', -30.4, -28.5, -71.5, -68.3, 14.15, 14.2, FELT, 'bwens')
    for i in range(2):
        for j in range(4):
            u, v = -44.0 + 2.1 * i, -72.0 + 1.9 * j; f.face('paint', [(u, v, 14.35), (u + 1.6, v, 14.8), (u + 1.6, v + 1.7, 14.8), (u, v + 1.7, 14.35)], 0x3d4a63, (-0.3, 0, 1)); f.face('paint', [(u + 1.6, v, 14.2), (u + 1.6, v + 1.7, 14.2), (u + 1.6, v + 1.7, 14.8), (u + 1.6, v, 14.8)], 0xc6cacd, (1, 0, 0))
    rail(f, [(u0 + 0.4, v1 - 0.4, 21.3), (u1 - 0.4, v1 - 0.4, 21.3), (u1 - 0.4, v0 + 0.4, 21.3)], 0.85, 1.6, (0.5, 1.0))
    for u, v, h in ((-36.8, -70.8, 3.4), (-31.2, -69.2, 2.6), (-33.4, -71.0, 4.6)): f.tube('paint', [(u, v, 24.2), (u, v, 24.2 + h)], 0.045, 0xb9bfc4, 5)


def fire():
    """The fire's stand on the corner of the upper lawn: a slim pyramid of upright ribs on three white walls."""
    k, f = kit('fire'), kit('fire_fine'); A, B, C, T = (-34.65, 63.3), (-32.0, 67.5), (-37.3, 67.5), (-34.75, 66.95, 20.45)
    c = (-34.65, 66.1)
    for p, q in ((A, B), (B, C), (C, A)):
        l = math.dist(p, q); n = ((q[1] - p[1]) / l, -(q[0] - p[0]) / l); n = n if n[0] * ((p[0] + q[0]) / 2 - c[0]) + n[1] * ((p[1] + q[1]) / 2 - c[1]) > 0 else (-n[0], -n[1])
        for y0, y1, t in ((12.8, 14.8, 0.88), (14.8, 16.5, 1.0)): k.face('concrete', [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], dim(WHITE, t), (*n, 0))
        k.face('paint', [(*p, 16.5), (*q, 16.5), T], 0xd5dadc, (*n, 0.4)); wall(p, q, n, 18.0)
        for i in range(1, 12):
            e = lerp((*p, 16.5), (*q, 16.5), i / 12); e = (e[0] + n[0] * 0.05, e[1] + n[1] * 0.05, e[2]); f.bar('paint', e, (T[0] + n[0] * 0.05, T[1] + n[1] * 0.05, T[2]), 0.07, 0.1, WHITE2, 'z')
        for e in (p, q): f.bar('paint', (*e, 16.5), T, 0.13, 0.13, WHITE, 'z')
    turned(k, 'paint', T[:2], (1, 0), 0.5, 0.5, 20.2, 20.6, DARK, 'b')
    # the walls that hold the upper lawn
    for L in ([(-29.7, 64.0), (-29.7, 73.2)], [(-29.7, 65.0), (-32.4, 66.9)], [(-36.9, 66.9), (-44.0, 68.1)]):
        (a, b) = L; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); turned(k, 'concrete', lerp(a, b, 0.5), d, l, 0.32, 12.6, 16.35, WHITE, 'b')
        n = (-d[1], d[0]); post(*lerp(a, b, 0.5), *(0.16 if abs(d[0]) < 0.5 else l / 2, l / 2 if abs(d[0]) < 0.5 else 0.3), 17.2) if L[1][0] == -29.7 else [wall((a[0] + n[0] * 0.16 * z, a[1] + n[1] * 0.16 * z), (b[0] + n[0] * 0.16 * z, b[1] + n[1] * 0.16 * z), (n[0] * z, n[1] * z), 16.0) for z in (-1, 1)]


for make in (shell, steps, hall, bridge, benches, rear, tower, fire): make()

# the shade where they meet: each with what stands beside it
NEAR = {'shell': ('hall',), 'hall': ('shell', 'steps', 'bridge'), 'steps': ('hall', 'shell'), 'bridge': ('hall', 'steps', 'tower'), 'tower': ('bridge',)}
GROUND = {'shell': None, 'hall': 8.3, 'steps': 8.3, 'bridge': 8.2}
frozen = {}
for name, k in K.items():
    big = name.startswith(('seats', 'steps_lower', 'steps_upper')) or name.endswith('_fine')
    if name.endswith('_fine') and not name.startswith('steps_'): continue
    k.shade(0.9 if big else 2.4, 14 if big else 30, 0.6 if big else 0.72, GROUND.get(name), [K[n] for n in NEAR.get(name, ())])

parts.OUT = os.path.join(ROOT, 'public', 'data', 'tartu', 'bake')
write('laululava', K)
R3 = lambda L, n=3: [round(float(q), n) for q in L]
plan = dict(o=O, u=U, v=V, y0=Y0, roof=[[i, j, c] for i, j, c in ROOFP], edge=EDGE, edgey=EDGEY, rim=RIM,
            steps=dict(c=RC, r0=R0, run=RUN, y=R3([rowy(i) for i in range(ROWS + 1)]), tin=round(TIN, 3), side=SIDE, inner=INNER, terrace=YT, stand=[STANDR, STANDY, STANDN], half=STANDV, podium=[[0, 25, 32, 67, 84], [21.6, 22.0, 22.5, 25.7, 27.4]]),
            arms=[dict(s=s, t0=t0, inn=[list(I), list(I.values())], out=[list(Q), list(Q.values())], y=[list(Y), list(Y.values())]) for s, I, Q, Y, t0, _, _ in ARMS], cc=CC, close=CLOSE,
            seats=dict(c=SC, bench=SEAT, short=[SHORT, NARROW], fans=[dict(r=F['r'], run=F['run'], edge=F['edge'], y=R3([y + LIFT(F, i) for i, y in enumerate(F['y'])]), blocks=[[0 if a == 'c' else a, 0 if b == 'c' else b] for a, b in F['blocks']]) for F in FANS]),
            walls=WALLS, posts=POSTS, roofs=ROOFS)
with open(os.path.join(ROOT, 'src', 'world', 'tartu', 'laululavaplan.json'), 'w') as fh: json.dump(plan, fh, separators=(',', ':')); fh.write('\n')
print(len(WALLS), 'walls', len(POSTS), 'posts')
