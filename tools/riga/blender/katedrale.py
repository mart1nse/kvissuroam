"""The Nativity of Christ Cathedral in the Esplanade park (Kristus Piedzimsanas pareizticigo katedrale, 1876 to 1884): cream stone in courses with thin lines of red brick, round
arches in rows, a gilded ribbed dome on its drum, four dark ones on round towers set askew at the corners, a bell tower of its own before the west arm and porches on white columns.
Plan and heights are the city's 3D model and its laser scan (ground 7.4, walls 24.7, the drum 41, the dome 50, its cross 54.2); the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/katedrale.py
"""
import math
import random

from riga import M, Kit, Site, dim, steps
import parts
from shapes import vault

parts.hold(0.6)
C = (1024.8, -267.45); S = Site('katedrale', C, 7.4); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, C, 40.3, f); q = t.small()       # u from the apse to the bell tower, v to the south-west
_c, _s = math.cos(math.radians(40.3)), math.sin(math.radians(40.3)); W = lambda u, v: (C[0] + u * _c - v * _s, C[1] + u * _s + v * _c); rnd = random.Random(3)
STONE, BRICK, CREAM, FOOT, GOLD, SLATE, GLASS, WHITE, BLUE, OAK = 0xf2e2c4, 0xa87c6e, 0xfaf0d6, 0xd3c3b6, 0xf0c04a, 0x5c6372, 0x46536a, 0xf6f4f0, 0x86b4cf, 0x5a3b30
BASE, MID, TOP = 9.95, 19.1, 23.6
pi = math.pi


def arcpts(m, w, y0, y1, n=8):
    """An arched opening's line, w wide, y0 to y1 at its crown."""
    r = w / 2; return [(m - r, y0), *[(m - r * math.cos(pi * i / n), y1 - r + r * math.sin(pi * i / n)) for i in range(n + 1)], (m + r, y0)]


def disc(T, u, v, y, r, col, part='glass', n=6):
    P = [(u + r * math.cos(2 * pi * (i + 0.5) / n), v, y + r * math.sin(2 * pi * (i + 0.5) / n)) for i in range(n)]
    for i in range(1, n - 1, 2): T.face(part, [P[0], P[i], P[i + 1], P[i + 2]] if i + 2 < n else [P[0], P[i], P[i + 1]], col, (0, 1, 0))


def holes(T, m, v, w, y0, y1, r=0.15):
    """The pierced stone in a window: a pale panel full of round holes, from near only."""
    G = T.small(); P = arcpts(m, w, y0, y1, 6); c = (m, y1 - w / 2)
    G.face('plaster', [(m - w / 2, v, y0), (m + w / 2, v, y0), (m + w / 2, v, y1 - w / 2), (m - w / 2, v, y1 - w / 2)], CREAM, (0, 1, 0))
    for a, b in zip(P[1:-1], P[2:-1]): G.face('plaster', [(c[0], v, c[1]), (a[0], v, a[1]), (b[0], v, b[1])], CREAM, (0, 1, 0))
    n = 3 if w > 1.15 else 2; g = w / n; row, y = 0, y0 + g * 0.6
    while y < y1 - g * 0.5:
        off = 0 if row % 2 else 0.5; e = [m - w / 2 + g * (i + 0.5) for i in range(n)] if row % 2 else [m - w / 2 + g * i for i in range(1, n)]
        for u in e:
            if y < y1 - w / 2 or math.hypot(u - c[0], y - c[1]) < w / 2 - r * 0.9: disc(G, u, v + 0.015, y, g * 0.36, GLASS)
        y += g * 0.78; row += 1


def ringed(T, m, v, w, y0, y1, case, p, col=CREAM, n=8, part='plaster', legs=True):
    """The band of an arch round an opening, `case` wide and p proud."""
    A, B = arcpts(m, w, y0, y1, n), arcpts(m, w + 2 * case, y0, y1 + case, n)
    for i, (a, b, d, e) in enumerate(zip(A, A[1:], B, B[1:])):
        if not legs and i in (0, len(A) - 2): continue
        T.face(part, [(a[0], v + p, a[1]), (b[0], v + p, b[1]), (e[0], v + p, e[1]), (d[0], v + p, d[1])], col, (0, 1, 0)); x, y = (d[0] + e[0]) / 2 - m, (d[1] + e[1]) / 2 - (y1 - w / 2) if 0 < i < len(A) - 2 else 0
        T.face(part, [(d[0], v, d[1]), (e[0], v, e[1]), (e[0], v + p, e[1]), (d[0], v + p, d[1])], col, (x, 0, max(0.02, y)))


def aperture(T, m, v, w, y0, y1, case=0.16, p=0.12, col=GLASS, lattice=True, n=6, part='glass'):
    """An arched window on a round wall: its dark pane, a thick band round it that stands out."""
    P = arcpts(m, w, y0, y1, n); c = (m, y1 - w / 2); T.face(part, [(m - w / 2, v + 0.02, y0), (m + w / 2, v + 0.02, y0), (m + w / 2, v + 0.02, c[1]), (m - w / 2, v + 0.02, c[1])], col, (0, 1, 0))
    for a, b in zip(P[1:-1], P[2:-1]): T.face(part, [(c[0], v + 0.02, c[1]), (a[0], v + 0.02, a[1]), (b[0], v + 0.02, b[1])], col, (0, 1, 0))
    if case: ringed(T, m, v, w, y0, y1, case, p, CREAM, n)
    if lattice: holes(T, m, v + 0.05, w, y0, y1)


def rays(T, m, v, yc, r0, r1, n, a0=0.0, a1=pi, col=BRICK, w=0.07):
    """The thin lines of brick between an arch's stones."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n; c, s = math.cos(a), math.sin(a); T.face('plaster', [(m + c * r0 + s * w, v, yc + s * r0 - c * w), (m + c * r0 - s * w, v, yc + s * r0 + c * w), (m + c * r1 - s * w, v, yc + s * r1 + c * w), (m + c * r1 + s * w, v, yc + s * r1 - c * w)], col, (0, 1, 0))


class Wall:
    """A wall of the church from a to b (left to right from outside), in courses."""

    def __init__(self, a, b, top=TOP + 1.0, foot=BASE, low=6.6, courses=True):
        self.F = t.front(a, b, top, foot, STONE, proud=0.0, foot=1.0, seed=int(abs(a[0] * 7 + a[1] * 3))); self.L = self.F.L; self.T = t.turn(a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); self.a, self.b, self.low, self.courses, self.H, self.y0, self.top = a, b, low, courses, [], foot, top if not isinstance(top, list) else min(y for _, y in top)

    def win(self, s, w, y0, y1, case=0.16, lattice=True, depth=0.24, sill=True, col=None, burst=7):
        o = self.F.cut(s, w, y0, y1, 'round', w / 2, depth, CREAM); c = GLASS if col is None else col; self.F.pane(o, s - w / 2, s + w / 2, y0, y1, depth, c, 'glass' if col is None else 'plaster')
        if case: ringed(self.T, s, 0, w, y0, y1, case, 0.05)
        if lattice: holes(self.T, s, -depth + 0.04, w, y0, y1)
        if sill: self.T.box('plaster', s - w / 2 - 0.2, s + w / 2 + 0.2, 0, 0.12, y0 - 0.16, y0, CREAM, '')
        if burst: rays(self.T.small(), s, 0.03, y1 - w / 2, w / 2 + case + 0.03, w / 2 + case + 0.36, burst)
        self.H.append((s - w / 2 - case, s + w / 2 + case, y0 - 0.1, y1 - w / 2, w / 2 + case + (0.36 if burst else 0.0), s)); return o

    def big(self, m, w, y0, y1, d=0.55):
        """A deep arch over a group of windows: the wall drawn back in it."""
        o = self.F.cut(m, w, y0, y1, 'round', w / 2, d, CREAM); ringed(self.T, m, 0, w, y0, y1, 0.3, 0.12, n=12); self.H.append((m - w / 2 - 0.3, m + w / 2 + 0.3, y0, y1 - w / 2, w / 2 + 0.3, m)); return o

    def done(self, y1=None):
        self.F.done(ends='', cap=False); T, L = self.T, self.L; hi = y1 or self.top; y = self.y0 + 0.44
        T.box('plaster', 0, L, -0.3, 0.1, self.low, self.y0 - 0.22, FOOT, 'lrbt'); T.face('plaster', [(0, 0.1, self.y0 - 0.22), (L, 0.1, self.y0 - 0.22), (L, 0, self.y0), (0, 0, self.y0)], CREAM, (0, 1, 1))
        while self.courses and y < hi - 0.2:
            if not (MID - 0.2 < y < MID + 1.05 and self.top > MID + 2):
                cut = [(a, b) if y < sp else (m - math.sqrt(r * r - (y - sp) ** 2), m + math.sqrt(r * r - (y - sp) ** 2)) for a, b, lo, sp, r, m in self.H if lo < y < sp + r - 0.02]; s = 0.0
                for a, b in sorted(cut) + [(L, L)]:
                    if a - s > 0.08: T.face('plaster', [(s, 0.025, y - 0.035), (a, 0.025, y - 0.035), (a, 0.025, y + 0.035), (s, 0.025, y + 0.035)], BRICK, (0, 1, 0))
                    s = max(s, b)
            y += 0.48


def shaft(T, u, v, y0, y1, r=0.27, col=WHITE, n=8):
    """A white column of the porches: base, shaft, a leafy capital under its block."""
    if r < 0.21: T.lathe('plaster', u, v, [(r * 1.4, y0), (r, y0 + 0.24), (r * 0.9, y1 - 0.42), (r * 1.6, y1)], col, 6, cap=False); return
    T.box('plaster', u - r * 1.35, u + r * 1.35, v - r * 1.35, v + r * 1.35, y0, y0 + 0.16, col); T.lathe('plaster', u, v, [(r * 1.3, y0 + 0.16), (r * 1.25, y0 + 0.3), (r, y0 + 0.38), (r * 0.9, y1 - 0.62), (r * 1.05, y1 - 0.56), (r * 0.92, y1 - 0.5), (r * 1.4, y1 - 0.14)], col, n, cap=False); T.box('plaster', u - r * 1.5, u + r * 1.5, v - r * 1.5, v + r * 1.5, y1 - 0.14, y1, CREAM, '')


# ---------------------------------------------------------------- the church's walls: one half of its line, and the other mirrored
HALF = [(-17.35, 6.65), (-15.75, 6.65), (-13.6, 8.95), (-15.85, 11.1), (-11.3, 15.65), (-9.05, 13.4), (-6.8, 15.65), (-6.8, 17.2), (6.6, 17.2), (6.6, 15.65), (8.95, 13.4), (11.25, 15.7), (15.8, 11.2), (13.7, 9.0), (15.8, 6.85), (25.85, 6.85)]
OTHER = [(u, -v) for u, v in reversed(HALF)]
def sidewall(P, flip):
    for i, (a, b) in enumerate(zip(P, P[1:])):
        j = len(P) - 2 - i if flip else i; X = Wall(a, b); L = X.L; m = L / 2
        if j in (3, 11):                                                             # (a corner tower's outer side, on the slant)
            X.win(m, 1.1, 11.9, 15.6); [X.win(m + g * 1.02, 0.72, 20.5, 22.9 if g else 23.2, 0.1, burst=0) for g in (-1, 0, 1)]; [shaft(X.T, m + g * 0.51, 0.08, 20.4, 22.2, 0.1, CREAM, 6) for g in (-3, -1, 1, 3)]
            crest(X.T, m, 2.2, 24.5, 1.55); [shaft(X.T, x, 0.12, 20.2, 23.5, 0.15, CREAM, 6) for x in (0.35, L - 0.35)]
        elif j in (2, 4, 10, 12): X.win(m, 0.8, 12.2, 15.2, burst=5) if j in (4, 10) else None; [X.win(m + g * 0.5, 0.6, 20.6, 22.8, 0.09, burst=0) for g in (-1, 1)]
        elif j in (1, 5, 9, 13): X.win(m, 0.95, 11.9, 15.4, burst=5); [X.win(m + g * 0.52, 0.62, 20.6, 22.8, 0.09, burst=0) for g in (-1, 1)]
        elif j == 7: arm(X, m); gate(X, m, 9.85)
        elif j == 14:
            m = L * 0.56 if not flip else L * 0.44
            for g in (-1, 0, 1): X.win(m + g * 1.55, 1.05, 11.6, 14.9, col=None if g else 0xbfd3df, lattice=bool(g), burst=5); X.win(m + g * 1.3, 0.86, 20.6, 23.0, 0.12, burst=0)
            crest(X.T, m, 2.6, 24.55, 1.5)
        X.done()


def crest(T, m, w, y, h, p=0.34, back=1.6, field=STONE, d=0.0):
    """A low curved gable that a cornice makes over a wall's middle: its field, its cornice bent over it."""
    n = 10; R = (w * w + h * h) / (2 * h); a1 = math.asin(w / R); A = [(m + R * math.sin(-a1 + 2 * a1 * i / n), y + h - R + R * math.cos(-a1 + 2 * a1 * i / n)) for i in range(n + 1)]
    for a, b in zip(A, A[1:]):
        if max(a[1], b[1]) > y + 0.02: T.face('plaster', [(a[0], d, y - 0.1), (b[0], d, y - 0.1), (b[0], d, b[1]), (a[0], d, a[1])], field, (0, 1, 0))
        o = ((a[0] + b[0]) / 2 - m, 0, R - h); u0 = lambda x, e: (x[0] + (x[0] - m) / R * e, x[1] + (x[1] - (y + h - R)) / R * e)
        for e0, p0, e1, p1 in ((-0.34, 0.0, -0.3, 0.16), (-0.3, 0.16, -0.06, 0.2), (-0.06, 0.2, 0.0, p), (0.0, p, 0.2, p)):
            T.face('plaster', [(u0(a, e0)[0], d + p0, u0(a, e0)[1]), (u0(b, e0)[0], d + p0, u0(b, e0)[1]), (u0(b, e1)[0], d + p1, u0(b, e1)[1]), (u0(a, e1)[0], d + p1, u0(a, e1)[1])], CREAM, (0, 1, 0) if e1 - e0 > p1 - p0 else (-o[0], 0, -o[2]))
        T.face('concrete', [(u0(a, 0.2)[0], d + p, u0(a, 0.2)[1]), (u0(b, 0.2)[0], d + p, u0(b, 0.2)[1]), (u0(b, 0.2)[0], d - back, u0(b, 0.2)[1]), (u0(a, 0.2)[0], d - back, u0(a, 0.2)[1])], SLATE, o)
    return R


DOOR, UP = 2.6, 3.9                                                              # (a door a car drives in by, wider than the real one: katedralein.py has the inside)


def gate(X, m, y0):
    """The wall opened for such a door."""
    X.F.cut(m, DOOR, max(y0, X.y0), y0 + UP, 'round', DOOR / 2, 0.3, CREAM, floor=False); X.H.append((m - DOOR / 2 - 0.3, m + DOOR / 2 + 0.3, y0 - 0.1, y0 + UP - DOOR / 2, DOOR / 2 + 0.3, m))


def arm(X, m):
    """The front of an arm: one great arch over three windows, a sunburst of stones round it, the gable's own arch."""
    T = X.T; o = X.big(m, 6.9, 16.9, 23.5); X.H.append((m - 5.3, m + 5.3, 20.05, 20.05, 5.3, m)); D = -0.55; T.face('plaster', [(m - 3.45, D, 16.9), (m + 3.45, D, 16.9), (m + 3.45, D, 20.05), (m - 3.45, D, 20.05)], CREAM, (0, 1, 0)); P = arcpts(m, 6.9, 16.9, 23.5, 10)
    for a, b in zip(P[1:-1], P[2:-1]): T.face('plaster', [(m, D, 20.05), (a[0], D, a[1]), (b[0], D, b[1])], 0xeccf9a, (0, 1, 0))
    for g, w, y0, y1 in ((-1, 1.05, 17.5, 20.7), (0, 1.35, 17.5, 21.9), (1, 1.05, 17.5, 20.7)): aperture(T, m + g * 1.95, D + 0.02, w, y0, y1, 0.3, 0.14)
    for g in (-1, 1): shaft(T, m + g * 1.05, D + 0.2, 17.4, 19.6, 0.13, CREAM, 6); shaft(T, m + g * 2.95, D + 0.2, 17.4, 19.6, 0.13, CREAM, 6)
    yc = 20.05; rays(T, m, 0.03, yc, 3.86, 5.2, 34, 0.18, pi - 0.18, w=0.05); ringed(T, m, 0, 10.5, yc, yc + 5.25, 0.2, 0.05, n=14, legs=False)
    for g in (-1, 1): shaft(T, m + g * 6.15, 0.14, 20.2, 23.5, 0.17, CREAM, 6)
    crest(T, m, 5.3, 24.5, 3.45, 0.42, 2.0); n = 26; R = (5.3 ** 2 + 3.45 ** 2) / 6.9; a1 = math.asin(5.0 / R); cy = 24.5 + 3.45 - R; G = T.small()
    for i in range(n): a = -a1 + 2 * a1 * (i + 0.5) / n; G.box('plaster', m + math.sin(a) * (R - 0.52) - 0.1, m + math.sin(a) * (R - 0.52) + 0.1, 0, 0.16, cy + math.cos(a) * (R - 0.52) - 0.12, cy + math.cos(a) * (R - 0.52) + 0.12, CREAM, '')


def west():
    X = Wall((25.85, 6.85), (25.85, -6.85), 24.6); m = X.L / 2; [X.win(m + g * 4.6, 0.95, 12, 15.2, burst=5) for g in (-1, 1)]; [X.win(m + g * 1.5, 1.0, 20.6, 23.1 if g else 23.5, burst=0) for g in (-1, 0, 1)]; crest(X.T, m, 5.3, 24.5, 3.45, 0.42, 2.0)
    X.F.cut(m, 5.3, BASE, 15.7, 'round', 2.65, 0.1, CREAM, floor=False); X.H.append((m - 2.65, m + 2.65, BASE, 13.05, 2.65, m)); X.done()   # (where the passage from the bell tower comes in)
    X = Wall((-17.35, -6.65), (-17.35, 6.65), 24.6); crest(X.T, X.L / 2, 5.3, 24.5, 3.45, 0.42, 2.0); X.done()


def runs(P, gaps):
    """A closed line without the stretches in `gaps` ({edge: (from, to) in metres along it}): what is left of it, as open lines."""
    n = len(P); out, now = [], []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; now.append(a)
        if i in gaps: L = math.dist(a, b); g = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L); s0, s1 = gaps[i]; now.append(g(s0)); out.append(now); now = [g(s1)]
    if not gaps: return [P]
    out[0] = now + out[0]; return out


def bands():
    P = HALF + OTHER; n = len(HALF); band = lambda y: [(0, y), (0.07, y + 0.05), (0.07, y + 0.42), (0.24, y + 0.6), (0.34, y + 0.72), (0.34, y + 0.92), (0, y + 1.0)]
    mid = lambda i, w, s=0.5: (lambda L: (L * s - w, L * s + w))(math.dist(P[i], P[(i + 1) % len(P)])); two = lambda j: (j, 2 * n - 2 - j)
    low = {i: mid(i, 3.75) for i in two(7)}; high = {**{i: mid(i, 5.35) for i in two(7)}, **{i: mid(i, 2.2) for j in (3, 11) for i in two(j)}, 14: mid(14, 2.6, 0.56), n: mid(n, 2.6, 0.44), n - 1: mid(n - 1, 5.35), 2 * n - 1: mid(2 * n - 1, 5.35)}
    for Q in runs(P, low): t.mould(Q, band(MID), CREAM, False, 'plaster', 12); t.blocks(Q, MID + 0.44, 0.17, 0.2, 0.34, 0.24, CREAM, False, 'plaster')
    for Q in runs(P, high): t.mould(Q, [(0, 23.5), (0.08, 23.55), (0.08, 24.0), (0.3, 24.2), (0.44, 24.4), (0.44, 24.65), (-0.4, 24.78)], CREAM, False, 'plaster', 12); t.blocks(Q, 24.02, 0.17, 0.2, 0.34, 0.24, CREAM, False, 'plaster')
    t.mould([(-17.35, 6.65), (25.85, 6.65), (25.85, -6.65), (-17.35, -6.65)], [(0.35, 24.7), (0.0, 25.0)], SLATE, True, 'concrete')
    dome_ = lambda hw, h: [(hw * math.cos(pi - pi * i / 10), 24.75 + h * math.sin(pi * i / 10)) for i in range(11)]
    vault(t, 'concrete', (-17.2, 0), (25.7, 0), dome_(6.1, 3.35), SLATE); vault(t, 'concrete', (0, -17.0), (0, 17.0), dome_(6.1, 3.35), SLATE)
    for u, v in ((-11.4, 11.1), (11.3, 11.1), (-11.4, -11.1), (11.3, -11.1)): T = t.turn((u, v), 45); T.box('concrete', -3.45, 3.45, -3.45, 3.45, 24.6, 24.82, SLATE)


# ---------------------------------------------------------------- the round towers, the drum, the domes
def ringwall(T, r, y0, y1, n, col=STONE, rows=(), part='plaster', cap=False):
    T.lathe(part, 0, 0, [(r, y0), *[(r, y) for y in rows if y0 + 0.2 < y < y1 - 0.2], (r, y1)], col, n, cap=cap)


def lines(T, r, y0, y1, n, skip=()):
    y = y0
    while y < y1: T.lathe('plaster', 0, 0, [(r + 0.025, y - 0.035), (r + 0.025, y + 0.035)], BRICK, n, cap=False); y += 0.48


def around(T, r, n, N=None, off=0.5):
    """A frame on each of n places round a wall of N flat faces, v out of it: on a face's middle (off 0.5), or on an edge."""
    N = N or n
    for i in range(n): a = 360 * (i * N // n + off) / N; yield T.turn((0, 0), a), r * (math.cos(pi / N) if off else 1.0)


def ribbed(T, y0, r, prof, col, rib, n=16, m=16, rr=0.07, near=False):
    T.lathe('paint', 0, 0, [(r * a, y0 + r * b) for a, b in prof], col, n, cap=False)
    for i in range(m):
        a = 2 * pi * i / m; (T.small() if near else T).tube('paint', [((r * p + 0.02) * math.cos(a), (r * p + 0.02) * math.sin(a), y0 + r * h) for p, h in prof if p > 0.12], rr, rib, 3)


def corner(u, v):
    T = t.turn((u, v), 11.25); r = 3.2; n = 16; ringwall(T, r, 24.7, 32.1, n, rows=(27,)); lines(T, r, 25.2, 26.6, n); T.lathe('plaster', 0, 0, [(r, 26.55), (r + 0.16, 26.7), (r + 0.16, 26.9), (r, 27.0)], CREAM, n, cap=False)
    for A, e in around(T, r, 8, 16): aperture(A, 0, e, 0.78, 27.4, 30.3, 0.2, 0.16); rays(A, 0, e + 0.02, 29.91, 0.62, 0.98, 7); ringed(A, 0, e - 0.24, 2.05, 29.9, 30.93, 0.14, 0.36, legs=False)
    for A, e in around(T, r, 8, 16, 0): A = A.turn((0, 0), 33.75); shaft(A, 0, e + 0.05, 27.0, 29.95, 0.15, CREAM, 6)
    T.lathe('plaster', 0, 0, [(r, 31.5), (r + 0.1, 31.6), (r + 0.22, 31.95), (r + 0.22, 32.15), (r - 0.1, 32.3), (r - 0.1, 35.0), (r + 0.12, 35.15), (r + 0.26, 35.5), (r + 0.26, 35.85), (r - 0.2, 36.0)], CREAM, n, cap=False)
    for A, e in around(T, r - 0.1, 16): aperture(A, 0, e, 0.52, 32.75, 34.55, 0.1, 0.1, lattice=False, n=4)
    ribbed(T, 35.95, 3.05, [(1.0, 0.0), (0.985, 0.25), (0.9, 0.6), (0.72, 0.94), (0.45, 1.2), (0.16, 1.33), (0.1, 1.38)], SLATE, 0xc9a95c, 16, 16, 0.045, True)
    T.lathe('paint', 0, 0, [(0.3, 40.1), (0.16, 40.4), (0.1, 40.7), (0.26, 40.95), (0.26, 41.1), (0.06, 41.35)], GOLD, 7, cap=False); cross(t.turn((u, v), 0), 41.3, 1.9)


def cross(T, y, h, w=None):
    """The church's cross: a short bar over the long one, a slanted one low down."""
    w = w or h * 0.05; T.box('paint', -w, w, -w, w, y, y + h, GOLD, ''); T.box('paint', -w, w, -h * 0.29, h * 0.29, y + h * 0.6, y + h * 0.6 + 2 * w, GOLD, ''); T.box('paint', -w, w, -h * 0.15, h * 0.15, y + h * 0.79, y + h * 0.79 + 2 * w, GOLD, ''); T.bar('paint', (0, -h * 0.15, y + h * 0.36), (0, h * 0.15, y + h * 0.26), 2 * w, 2 * w, GOLD)


def drum():
    T = t.turn((0, 0), 7.5); r = 7.05; n = 24; ringwall(T, r, 26.0, 36.6, n, rows=(30, 33)); lines(T, r, 28.4, 29.4, n)
    T.lathe('plaster', 0, 0, [(r, 29.6), (r + 0.2, 29.8), (r + 0.2, 30.05), (r, 30.2)], CREAM, n, cap=False)
    for A, e in around(T, r, 12, 24): aperture(A, 0, e, 1.25, 30.7, 34.0, 0.26, 0.2); rays(A, 0, e + 0.02, 33.37, 0.93, 1.45, 9); ringed(A, 0, e - 0.26, 3.05, 33.35, 34.88, 0.2, 0.44, legs=False)
    for A, e in around(T, r, 12, 24, 0): A = A.turn((0, 0), 22.5); shaft(A, 0, e + 0.08, 30.2, 33.4, 0.2, CREAM, 6)
    T.lathe('plaster', 0, 0, [(r, 36.0), (r + 0.15, 36.2), (r + 0.32, 36.7), (r + 0.32, 37.0), (r - 0.35, 37.3), (r - 0.35, 40.6), (r - 0.1, 40.8), (r + 0.1, 41.25), (r + 0.1, 41.7), (r - 0.5, 41.9)], CREAM, n, cap=False)
    for A, e in around(T, r - 0.35, 24): aperture(A, 0, e, 0.8, 37.9, 40.1, 0.14, 0.12, lattice=False, n=4)
    ribbed(T, 41.8, 6.75, [(1.0, 0.0), (1.005, 0.12), (0.985, 0.3), (0.91, 0.55), (0.78, 0.79), (0.58, 1.0), (0.32, 1.15), (0.1, 1.2)], GOLD, 0xf7d684, 24, 24, 0.09)
    T.lathe('paint', 0, 0, [(0.7, 49.85), (0.45, 50.1), (0.28, 50.5), (0.5, 50.8), (0.5, 51.1), (0.12, 51.5)], GOLD, 9, cap=False); cross(t, 51.3, 3.0)


def apse():
    T = t.turn((-17.35, 0), 180); n = 12; H = lambda r, i: (r * math.sin(pi * i / n - pi / 2) * 1, 0)
    for r, y0, y1, w, a0, a1, foot in ((6.6, BASE, 15.9, 0.85, 11.4, 14.0, True), (4.6, 16.6, 21.2, 0.8, 17.8, 20.2, False)):
        P = [(-17.35 - r * math.sin(pi * i / 6), -r * math.cos(pi * i / 6)) for i in range(7)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            X = Wall(a, b, y1, y0, 6.6 if foot else y0 - 0.3, courses=foot); L = X.L
            if foot: [X.win(L / 2 + g * 0.62, w, a0, a1, 0.12, burst=0) for g in (-1, 1)]
            else: X.win(L / 2, w, a0, a1, 0.2, burst=5)
            X.done(); shaft(X.T, 0.0, 0.05, a0 - 0.2, y1 - 0.5, 0.16, CREAM, 6)
        t.mould(P, [(0, y1 - 0.6), (0.1, y1 - 0.5), (0.3, y1 - 0.1), (0.3, y1 + 0.15), (0, y1 + 0.2)], CREAM, False, 'plaster')
        if foot: t.mould(P, [(0.34, y1 + 0.15), (-2.1, 17.0)], SLATE, False, 'concrete')
    from shapes import skin
    g = [[(-17.3 - 4.75 * math.cos(b) * math.sin(pi * i / n), -4.75 * math.cos(b) * math.cos(pi * i / n), 21.35 + 3.4 * math.sin(b)) for b in (0, 0.35, 0.7, 1.05, 1.35, pi / 2)] for i in range(n + 1)]; skin(t, 'concrete', g, SLATE, (-0.6, 0, 1))
    for i in range(1, n): q.tube('concrete', [(x[0] - 0.02, x[1], x[2] + 0.03) for x in g[i][:-1]], 0.05, dim(SLATE, 1.2), 3)
    t.lathe('paint', -17.9, 0, [(0.2, 24.7), (0.28, 25.0), (0.05, 25.3)], GOLD, 6)


# ---------------------------------------------------------------- a porch: white columns in pairs, an arch between them, a gable bent like a keel, a barrel roof
def porch(T, hw, d, y0, y1, r, top, door=True, st=True, blue=True, sides=True, name=None, way=False):
    """T: its middle on the wall, v out; hw half its width, d its depth, y0 its floor, y1 its columns' tops, r its arch, top the gable's point. way: its door stands open."""
    for g in (-1, 1):
        T.box('stone', g * hw, g * (r + 0.05), 0, d, 6.6, y0 + 0.5, 0xa79a94, 'b'); u0, u1 = sorted((g * hw, g * (r + 0.05))); m = (u0 + u1) / 2; e = (u1 - u0) / 4 if u1 - u0 > 1.1 else 0.0
        for v in (d - 0.42, 0.42):
            for u in ((m - e, m + e) if e else (m,)): shaft(T, u, v, y0 + 0.5, y1, 0.25)
        T.box('plaster', u0 - 0.05, u1 + 0.05, d - 0.85, d + 0.06, y1, y1 + 0.35, CREAM, ''); T.box('plaster', u0 - 0.05, u1 + 0.05, 0, 0.8, y1, y1 + 0.35, CREAM, '')
    n = 10; Y = y1 + 0.35; A = [(-r * math.cos(pi * i / n), Y + r * math.sin(pi * i / n)) for i in range(n + 1)]; eave = Y + r * 0.72; E = lambda x: eave + (top - eave) * (0.9 * ((1 + math.cos(pi * abs(x) / hw)) / 2) ** 0.8 + 0.1 * (1 - abs(x) / hw) ** 5)
    X = sorted({-hw, hw, *[a[0] for a in A], *[hw * (i / 5 - 1) * 1.0 for i in range(11)]}); under = lambda x: Y + math.sqrt(max(0, r * r - x * x)) if abs(x) < r else Y
    for a, b in zip(X, X[1:]): T.face('plaster', [(a, d, under(a)), (b, d, under(b)), (b, d, E(b)), (a, d, E(a))], STONE, (0, 1, 0))
    for a, b in zip(A, A[1:]): T.face('paint' if blue else 'plaster', [(a[0], d, a[1]), (b[0], d, b[1]), (b[0], 0.0, b[1]), (a[0], 0.0, a[1])], BLUE if blue else CREAM, (-(a[0] + b[0]), 0, -1))
    ringed(T, 0, d, 2 * r, Y, Y + r, 0.2, 0.08, legs=False, n=10); rays(T.small(), 0, d + 0.03, Y, r + 0.24, r + 0.75, 15, 0.12, pi - 0.12)
    Z = [-hw - 0.2 + (2 * hw + 0.4) * i / 14 for i in range(15)]; e = lambda x: E(max(-hw, min(hw, x)))
    for a, b in zip(Z, Z[1:]):
        c = (-(e(b) - e(a)), 0, b - a); T.face('plaster', [(a, d, e(a) - 0.2), (b, d, e(b) - 0.2), (b, d + 0.24, e(b) + 0.06), (a, d + 0.24, e(a) + 0.06)], CREAM, (0, 1, -0.4)); T.face('plaster', [(a, d + 0.24, e(a) + 0.06), (b, d + 0.24, e(b) + 0.06), (b, d + 0.24, e(b) + 0.24), (a, d + 0.24, e(a) + 0.24)], CREAM, (0, 1, 0))
        T.face('concrete', [(a, d + 0.24, e(a) + 0.24), (b, d + 0.24, e(b) + 0.24), (b, 0, e(b) + 0.24), (a, 0, e(a) + 0.24)], SLATE, c)
    for g in (-1, 1): T.face('plaster', [(g * hw, 0, Y), (g * hw, d, Y), (g * hw, d, eave), (g * hw, 0, eave)], STONE, (g, 0, 0)); T.face('plaster', [(g * hw, 0, Y), (g * hw, d, Y), (g * (r + 0.0), d, Y), (g * (r + 0.0), 0, Y)], CREAM, (0, 0, -1))
    disc(T, 0, d + 0.05, (Y + r + top) / 2 + 0.05, 0.42, 0xd9a08c, 'plaster', 8); G = T.small(); G.box('plaster', -0.05, 0.05, d + 0.05, d + 0.09, (Y + r + top) / 2 - 0.25, (Y + r + top) / 2 + 0.35, CREAM, ''); G.box('plaster', -0.28, 0.28, d + 0.05, d + 0.09, (Y + r + top) / 2, (Y + r + top) / 2 + 0.1, CREAM, '')
    T.lathe('paint', 0, d - 0.3, [(0.16, top + 0.2), (0.24, top + 0.4), (0.1, top + 0.65)], GOLD, 6); C_ = T.turn((0, d - 0.3), 90); cross(C_, top + 0.6, 1.0)
    T.face('slabs', [(-r - 0.05, 0, y0), (r + 0.05, 0, y0), (r + 0.05, d, y0), (-r - 0.05, d, y0)], 0xc4b8ae, (0, 0, 1))
    if way: ringed(T, 0, 0.02, DOOR, y0, y0 + UP, 0.24, 0.12)
    elif door:
        w = min(r - 0.15, 1.15); T.face('wood', [(-w, 0.05, y0), (w, 0.05, y0), (w, 0.05, Y), (-w, 0.05, Y)], OAK, (0, 1, 0)); P = arcpts(0, 2 * w, y0, Y + w, 8)
        for a, b in zip(P[1:-1], P[2:-1]): T.face('wood', [(0, 0.05, Y), (a[0], 0.05, a[1]), (b[0], 0.05, b[1])], dim(OAK, 0.9), (0, 1, 0))
        ringed(T, 0, 0.02, 2 * w, y0, Y + w, 0.28, 0.12)
        for g in (-1, 1): [G.box('wood', g * w * 0.5 - 0.36, g * w * 0.5 + 0.36, 0.05, 0.1, a, b, dim(OAK, 1.3), 'b') for a, b in ((y0 + 0.2, y0 + 1.0), (y0 + 1.15, y0 + 2.3), (y0 + 2.45, Y))]; G.box('metal', g * 0.12 - 0.03, g * 0.12 + 0.03, 0.08, 0.18, y0 + 1.0, y0 + 1.5, 0xd9b45a, '')


def walk(T, hw, d, y0, run, r=0, wide=0):
    """The way up to a porch, and what a car meets of it. T's v goes out of the wall. wide: half the width of the block the map's field has there, which is
    cleared, so a car comes up between the columns (r half their gap) and in by the open door."""
    o = S.o; w = lambda u, v: (lambda p: (p[0] + o[0], p[1] + o[1]))(T.P(u, v)); g = M.ground(*w(0, d + run + 0.5)); steps(S, k, w(-hw - 0.5, d), w(hw + 0.5, d), run, g - 0.05, y0, 0xb9aea6); S.slab([w(-hw, -0.2), w(hw, -0.2), w(hw, d - 1.3), w(-hw, d - 1.3)], y0)
    for u, m in ((-hw - 0.9, -1), (hw + 0.9, 1)): T.box('stone', u - 0.4, u + 0.4, d - 0.4, d + 0.5, 6.6, y0 + 0.2, 0xa79a94)
    if not wide: return
    deg = math.degrees(math.atan2(*(lambda p, q: (q[1] - p[1], q[0] - p[0]))(w(0, 0), w(1, 0)))); e = d + run + 0.8; S.free(*w(0, (0.35 + e) / 2), deg, wide, (e - 0.35) / 2)
    for h in (-1, 1): S.solid(*w(h * (wide + DOOR / 2) / 2, -0.35), deg, (wide - DOOR / 2) / 2, 0.45, 16.0)   # (the wall beside the open door)
    for h in (-1, 1): S.solid(*w(h * (hw + r + 0.05) / 2, d / 2), deg, (hw - r - 0.05) / 2, d / 2, 16.0); S.solid(*w(h * (hw + 0.72), d - 0.2 + 0.35 * run), deg, 0.2, 0.35 * run + 0.2, y0 + 0.1)


# ---------------------------------------------------------------- the passage to the bell tower, and the tower
def passage():
    for g in (1, -1):
        a, b = ((25.85, 3.35), (32.7, 3.35)) if g > 0 else ((32.7, -3.35), (25.85, -3.35)); X = Wall(a, b, 15.9); X.done(); T = t.turn((29.3, 3.35 * g), 0 if g > 0 else 180); porch(T, 2.3, 1.7, 9.7, 12.7, 1.35, 17.0); walk(T, 2.3, 1.7, 9.7, 3.0)
        t.mould([a, b], [(0, 15.4), (0.1, 15.45), (0.3, 15.8), (0.3, 16.0), (0, 16.1)], CREAM, False, 'plaster')
    t.box('concrete', 25.85, 32.7, -3.5, 3.5, 15.9, 16.1, SLATE, 'b'); T = t.turn((29.3, 0)); T.lathe('concrete', 0, 0, [(2.9, 16.0), (2.8, 16.8), (2.2, 17.8), (1.2, 18.4), (0.0, 18.6)], SLATE, 12)


def belfry():
    u0, u1, vv = 32.65, 40.75, 4.15; m = (u0 + u1) / 2; e = 4.05; B2 = 15.3
    P = [(u0, vv), (33.95, vv), (33.95, 5.45), (35.55, 7.05), (37.85, 7.05), (39.45, 5.45), (39.45, vv), (u1, vv)]; R = P + [(u, -v) for u, v in reversed(P)]
    for i, (a, b) in enumerate(zip(R, R[1:] + R[:1])):
        if math.dist(a, b) < 0.05: continue
        X = Wall(a, b, 16.2); L = X.L
        if i in (2, 3, 4, 10, 11, 12): X.win(L / 2, 1.0 if L > 2.2 else 0.9, 11.3, 14.2, burst=5)
        if i == 7: [X.win(L / 2 + g * 3.1, 0.8, 11.5, 14.0, burst=5) for g in (-1, 1)]; gate(X, L / 2, 9.75)
        if a[0] == b[0] == u0: X.F.cut(L / 2, 5.3, BASE, 15.7, 'round', 2.65, 0.1, CREAM, floor=False); X.H.append((L / 2 - 2.65, L / 2 + 2.65, BASE, 13.05, 2.65, L / 2))
        X.done(15.2)
    t.mould(R, [(0, B2), (0.08, B2 + 0.05), (0.08, B2 + 0.4), (0.3, B2 + 0.65), (0.34, B2 + 0.95), (0, B2 + 1.05)], CREAM, True, 'plaster'); t.blocks(R, B2 + 0.42, 0.16, 0.2, 0.32, 0.22, CREAM, True, 'plaster')
    # the body over it, each side with its great arch; on two of them a bay with columns under half a dome
    for g, (a, b) in enumerate((((u0, vv), (u1, vv)), ((u1, vv), (u1, -vv)), ((u1, -vv), (u0, -vv)), ((u0, -vv), (u0, vv)))):
        X = Wall(a, b, 22.9, 16.2, 16.0, courses=True); L = X.L; c = L / 2
        if g in (1, 3):
            X.big(c, 3.5, 17.0, 22.0, 0.4); T = X.T; T.face('plaster', [(c - 1.75, -0.4, 17.0), (c + 1.75, -0.4, 17.0), (c + 1.75, -0.4, 22.0), (c - 1.75, -0.4, 22.0)], CREAM, (0, 1, 0))
            for h in (-1, 1): aperture(T, c + h * 0.78, -0.38, 0.98, 17.3, 20.1, 0.18, 0.12, 0xcfa894, lattice=False, part='plaster'); shaft(T, c + h * 1.62, -0.15, 17.0, 19.7, 0.15, CREAM, 6)
            shaft(T, c, -0.15, 17.0, 19.7, 0.17, CREAM, 6); disc(T, c, -0.36, 20.85, 0.36, GLASS, 'glass', 8)
        X.H.append((c - 3.15, c + 3.15, 20.25, 20.25, 3.15, c)); rays(X.T, c, 0.03, 20.25, 2.15 if g in (1, 3) else 2.3, 3.1, 22, 0.1, pi - 0.1, w=0.05); crest(X.T, c, 3.45, 22.75, 2.1, 0.36, 1.6); X.done(); [shaft(X.T, x, 0.1, 19.9, 22.2, 0.13, CREAM, 6) for x in (0.4, L - 0.4)]
    sq = [(u0, vv), (u1, vv), (u1, -vv), (u0, -vv)]; [t.mould(Q, [(0, 22.1), (0.1, 22.2), (0.36, 22.55), (0.36, 22.85), (-0.5, 23.0)], CREAM, False, 'plaster') for Q in runs(sq, {i: ((lambda L: (L / 2 - 3.45, L / 2 + 3.45))(8.1 if i % 2 == 0 else 8.3)) for i in range(4)})]; t.box('concrete', u0 + 0.3, u1 - 0.3, -vv + 0.3, vv - 0.3, 22.8, 23.4, SLATE, 'b')
    for g in (1, -1):
        Q = [(33.95, vv), (33.95, 5.45), (35.55, 7.05), (37.85, 7.05), (39.45, 5.45), (39.45, vv)]; Q = Q if g > 0 else [(u, -v) for u, v in reversed(Q)]
        for i, (a, b) in enumerate(zip(Q, Q[1:])):
            X = Wall(a, b, 20.2, 16.2, 16.0, courses=False)
            if i in (1, 2, 3): X.win(X.L / 2, 1.05, 16.9, 19.5, 0.14, col=0xcfa894, lattice=False, burst=5)
            X.done(); [shaft(X.T, x, 0.12, 16.9, 19.0, 0.13, CREAM, 6) for x in ((0.28, X.L - 0.28) if i in (1, 2, 3) else ())]
        t.mould(Q, [(0, 19.8), (0.1, 19.85), (0.34, 20.2), (0.34, 20.45), (0, 20.5)], CREAM, False, 'plaster'); n = 8; from shapes import skin
        G = [[(m - 0.0 + 2.95 * math.cos(b) * math.cos(pi - pi * i / n), g * (vv + 3.05 * math.cos(b) * math.sin(pi * i / n)), 20.45 + 2.0 * math.sin(b)) for b in (0, 0.4, 0.8, 1.2, pi / 2)] for i in range(n + 1)]; skin(t, 'concrete', G, SLATE, (0, 0.6 * g, 1))
    T = t.turn((m, 0), 22.5); n = 8; r = 4.05
    T.lathe('plaster', 0, 0, [(r, 23.2), (r, 26.7), (r + 0.25, 26.85), (r + 0.25, 27.1), (r - 0.3, 27.25)], STONE, n, cap=True); y = 24.0
    while y < 26.6: T.lathe('plaster', 0, 0, [(r + 0.025, y - 0.035), (r + 0.025, y + 0.035)], BRICK, n, cap=False); y += 0.48
    T.lathe('plaster', 0, 0, [(2.7, 27.1), (2.7, 31.0)], dim(STONE, 0.9), 8, cap=False)
    for A, x in around(T, 3.7, 8):                                               # (the open arcade of the bells: arches between clusters of columns)
        hw = 3.7 * math.sin(pi / 8); Y = 29.4; rr = 0.88; H = [(-hw, Y), *[(-rr * math.cos(pi * i / 6), Y + rr * math.sin(pi * i / 6)) for i in range(7)], (hw, Y)]
        for a, b in zip(H, H[1:]): A.face('plaster', [(a[0], x, a[1]), (b[0], x, b[1]), (b[0], x, 31.0), (a[0], x, 31.0)], STONE, (0, 1, 0)); A.face('plaster', [(a[0], x, a[1]), (b[0], x, b[1]), (b[0], x - 0.6, b[1]), (a[0], x - 0.6, a[1])], CREAM, (-(a[0] + b[0]), 0, -1))
        ringed(A, 0, x, 2 * rr, Y, Y + rr, 0.16, 0.08, legs=False); rays(A.small(), 0, x + 0.03, Y, rr + 0.2, rr + 0.5, 9); [shaft(A, h * (hw - 0.22), x - 0.1, 27.2, Y, 0.16, CREAM, 6) for h in (-1, 1)]; aperture(A, 0, 2.7 * math.cos(pi / 8) - 0.0, 1.3, 27.4, 30.2, 0, 0, 0xcfa894, False, part='plaster')
    T.lathe('plaster', 0, 0, [(3.7, 30.8), (3.85, 30.95), (4.1, 31.4), (4.1, 31.75), (3.7, 31.9)], CREAM, 8, cap=False); D = t.turn((m, 0), 11.25); ribbed(D, 31.8, 3.62, [(1.03, 0.0), (1.0, 0.18), (0.93, 0.45), (0.78, 0.72), (0.55, 0.94), (0.25, 1.07), (0.08, 1.1)], GOLD, 0xf7d684, 16, 16, 0.06)
    D.lathe('paint', 0, 0, [(0.4, 35.6), (0.2, 35.9), (0.42, 36.2), (0.42, 36.4), (0.08, 36.8)], GOLD, 8, cap=False); cross(t.turn((m, 0)), 36.7, 2.3)
    T = t.turn((u1, 0), -90); porch(T, 2.95, 2.5, 9.75, 13.2, 1.55, 17.9, way=True); walk(T, 2.95, 2.5, 9.75, 4.9, 1.55, 4.1)


sidewall(HALF, False); sidewall(OTHER, True); west(); bands(); drum(); apse(); passage(); belfry()
for u in (-11.4, 11.3): corner(u, 11.05); corner(u, -11.05)
for g in (1, -1): T = t.turn((-0.1, 17.2 * g), 0 if g > 0 else 180); porch(T, 2.85, 5.2, 9.85, 13.2, 1.45, 17.6, way=True); walk(T, 2.85, 5.2, 9.85, 4.2, 1.45, 6.5)
S.house(689, 1025, -267, hide=True, r=60)
k.shade(1.6, 26, 0.6, ground=7.5); f.shade(0.5, 10, 0.4, others=[k])
S.save(dict(main=k, fine=f))
