"""How a tram's or a train's section is made for src/world/lines.js: its body as one smooth skin whose pieces lie in one picture, and the things many of them have
(lamps, bellows, bogies, cases on the roof, wipers). The skin and the picture's charts are Riga's (tools/riga/blender/trams.py says how); Helsinki's (railcars.py)
and Tallinn's (tools/tln/blender/railcars.py) are made with this. What is painted on them: carpaint.py.

u along the way with the nose along + u, v to its right, y up from the rails' tops. Three forms each: `fine` 2 near by, 1, and 0 from afar.
A door has a piece of the picture of its own, from its step to its head, so its panes are lit all the way down; the picture is laid out by the machine
(place_charts); and what is not clear in a glass chart can have two colours of the livery (blue channel: 1 the first, a half the second, none grey), told by the
vehicle (the `looks` a city hands to src/world/lines.js).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'riga', 'blender'))
import trams as T  # noqa: E402  (Riga's kit)
from trams import Chart, FRONT, ROOF, SIDE, SLOPE, block, lay, on_nose, turned  # noqa: E402
from parts import Kit, dim  # noqa: E402

INK, DARK, RUBBER, RUST = 0x1d1d22, 0x3a393e, 0x26262a, 0x6e5f55


# ---------------------------------------------------------------- the bodies
class Body:
    """A section: its skin, the heights where paint gives way to glass and glass to the look at the roof (at the side: belt, edge; in front: screen, brow), its
    doors ({side: [middle]}, half as wide as `door`, from step to head) and what of the picture each shows. one: both its sides show the same piece of it."""

    def __init__(self, name, skin, belt, edge, rows, ppm, doors=None, door=None, screen=None, brow=None, one=False, turn=46.0, fppm=165, dppm=145, kinds=None):
        self.name, self.skin, self.belt, self.edge, self.rows, self.doors, self.door = name, skin, belt, edge, rows, doors or {}, door
        self.screen, self.brow, self.turn, self.one = screen, brow, turn, one
        self.kinds = kinds or {}                          # ({(side, middle): another kind of door})
        a, b, y0, y1, w = skin.a, skin.b, skin.y0, skin.y1, float(skin.W(1.2)) + 0.03
        self.want = {}
        for o in (1,) if one else (1, -1):
            self.want[f'P{o}'] = (a, b, y0 - 0.02, belt + 0.03, ppm, SIDE, 'side', False)
            self.want[f'G{o}'] = (a, b, belt - 0.03, edge + 0.03, ppm, SIDE, 'side', True)
        self.want['R'] = (a, b, (edge - 0.04 - float(skin.W(edge)) - 0.01) * SLOPE, (y1 + 0.01) * SLOPE, ppm, ROOF, 'roof', False)
        if skin.nose:
            self.want['F'] = (-w, w, y0 - 0.02, screen + 0.03, fppm, FRONT, 'front', False)
            self.want['S'] = (-w, w, screen - 0.03, brow + 0.03, fppm, FRONT, 'front', True)
        for q in {self.kind(o, d): 0 for o, l in self.doors.items() for d in l}:
            h, d0, d1 = q
            self.want[f'D{h}'] = (-h - 0.03, h + 0.03, d0 - 0.03, max(d1, edge) + 0.03, dppm, SIDE, 'side', True)
        self.c = {}

    def kind(self, o, d):
        return self.kinds.get((o, d), self.door)

    def chart(self, key, o=1):
        return self.c.get(f'{key}{o}') or self.c[f'{key}1'] if key in 'PG' else self.c[key]

    def at_door(self, o, u0, u1):
        for d in self.doors.get(o, ()):
            h = self.kind(o, d)[0]
            if d - h - 1e-5 <= u0 and u1 <= d + h + 1e-5:
                return d
        return None

    def lay(self, k, fine, openings=()):
        """Its skin. openings [(from, to, top)...]: where its lower edge stands higher, over the wheels."""
        s = self.skin
        rows = {y for q, y in self.rows if q <= fine} | {self.belt, self.edge} | {y for o, l in self.doors.items() for d in l for y in self.kind(o, d)[1:]}
        rows = sorted(rows | {self.screen, self.brow} if s.nose else rows)
        if not fine:
            openings = ()

        def low(u):
            for a, b, top in openings:
                if a < u < b:
                    t = min(u - a, b - u) / 0.22
                    return top if t >= 1 else s.y0 + (top - s.y0) * math.sqrt(max(0.0, 1 - (1 - t) ** 2))
            return s.y0
        seen = {}

        def pick(c, d, y, z, o):
            front = c[0] == 'n' and c[1] >= self.turn - 0.01
            if front:
                return ('paint', self.c['F']) if z <= self.screen + 1e-6 else ('screen', self.c['S']) if z <= self.brow + 1e-6 else ('paint', self.c['R'])
            if c[0] == 'u' and d[0] == 'u':
                e = self.at_door(o, c[1], d[1])
                if e is not None:
                    h, d0, d1 = self.kind(o, e)
                    if y >= d0 - 1e-6 and z <= d1 + 1e-6:
                        if (e, h) not in seen:
                            g = self.c[f'D{h}']
                            seen[e, h] = Chart(g.x, g.y, g.a0, g.a1, g.b0, g.b1, g.ppm, lambda p, e=e: (p[0] - e, p[2]), 'side', True)
                        return 'glass', seen[e, h]
            return ('paint', self.c['R']) if y >= self.edge - 1e-6 else ('glass', self.chart('G', o)) if y >= self.belt - 1e-6 else ('paint', self.chart('P', o))
        nose = s.round((15, 7, 4)[2 - fine] if fine else 3) if s.nose else []
        if nose:                                          # (a column where the look from the side gives way to the one from the front)
            i = min(range(len(nose)), key=lambda i: abs(nose[i][1] - self.turn)); nose[i] = ('n', self.turn)
        for o in (-1, 1):
            us = {s.ua, s.ub}
            for d in self.doors.get(o, ()):
                h = self.kind(o, d)[0]; us |= {d - h, d + h}
            if s.lean and s.nose:
                us.add(s.lean[0])
                if fine > 1: us.add((s.lean[0] + s.lean[1]) / 2)
            under = set(us)
            for a, b, top in openings:
                m = 5 if fine > 1 else 2
                under |= {a + 1e-4, b - 1e-4} | {a + 0.22 * (1 - math.cos(math.pi / 2 * i / m)) for i in range(m + 1)} | {b - 0.22 * (1 - math.cos(math.pi / 2 * i / m)) for i in range(m + 1)}
            ok = lambda us: [('u', u) for i, u in enumerate(sorted(us)) if s.ua - 1e-6 <= u <= s.ub + 1e-6]
            cut = max([t for *_, t in openings], default=0.0)
            cut = min((y for y in rows if y >= cut - 1e-6)) if openings else None
            clean = lambda l: [c for i, c in enumerate(l) if i == 0 or c[1] - l[i - 1][1] > 5e-5]
            if openings:
                lay(k, s, [*clean(ok(under)), *nose[1:]], [y for y in rows if y <= cut + 1e-6], pick, (o,), low)
                lay(k, s, [*clean(ok(us)), *nose[1:]], [y for y in rows if y >= cut - 1e-6], pick, (o,))
            else:
                lay(k, s, [*clean(ok(us)), *nose[1:]], rows, pick, (o,))


def rows(near, some, far):
    """A body's heights, each with the least form that has it."""
    return [(0, y) for y in far] + [(1, y) for y in some] + [(2, y) for y in near]


def place_charts(bodies, WIDE, TALL):
    """Every body's pieces laid out in the picture: the widest first, then the highest, each in the first free place from the top, five dots and more between two. How far down the
    picture is taken."""
    Chart.wide, Chart.tall = WIDE, TALL
    Q, gap = 4, 5                                         # (looked for in steps of so many dots)
    free = np.ones((TALL // Q, WIDE // Q), np.int32)
    free[-52 // Q:, -100 // Q:] = 0                       # (the white spots' corner)
    want = [(math.ceil((q[1] - q[0]) * q[4]), math.ceil((q[3] - q[2]) * q[4]), b, key) for b in bodies for key, q in b.want.items()]
    down = 0
    for w, h, b, key in sorted(want, key=lambda q: (-q[0] if q[0] > 500 else -q[1] * 1e-3, -q[0], q[2].name, q[3])):
        m, n = math.ceil((h + gap) / Q), math.ceil((w + gap) / Q)
        t = np.pad(free, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        at = np.argwhere(t[m:, n:] - t[:-m, n:] - t[m:, :-n] + t[:-m, :-n] == m * n)
        assert len(at), (b.name, key, w, h)
        y, x = at[0]
        free[y:y + m, x:x + n] = 0
        a0, a1, b0, b1, ppm, see, look, glass = b.want[key]
        b.c[key] = Chart(int(x) * Q + 2, int(y) * Q + 2, a0, a1, b0, b1, ppm, see, look, glass)
        down = max(down, int(y + m) * Q)
    return down


# ---------------------------------------------------------------- what several of them have
def lit(k, part, f):
    """What f() makes gives its own light: no shade on it."""
    n = len(k.f); f()
    for q in k.f[n:]:
        q.lit = True


def lamp(k, skin, v, y, r, part='lamp', rim=0xd6d8dc, n=14, out=-0.004, deep=0.018):
    p, w = on_nose(skin, v, y, out)
    turned(k, 'matt' if part == 'red' else 'paint', p, w, [(r + 0.018, 0.0), (r + 0.015, deep * 0.8), (r + 0.001, deep * 0.6)], rim, n)
    lit(k, part, lambda: turned(k, part, p, w, [(r + 0.001, deep * 0.3), (r * 0.7, deep * 0.9), (0.0, deep * 1.15)], 0xf6f1e2 if part == 'lamp' else 0x8e2f33, n))


def strip(k, part, skin, v0, v1, y0, y1, col, out=0.012, n=1, m=1):
    """A thin plate lying on the nose from v0 to v1 and y0 to y1, bent with it; its own light on it."""
    for i in range(n):
        for j in range(m):
            q = [on_nose(skin, v0 + (v1 - v0) * e / n, y0 + (y1 - y0) * f / m, out)[0] for e, f in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            k.face(part, q, col, (1, 0, 0.3), lit=True)


def wiper(k, skin, foot, tip, blade, r=0.012):
    """A wiper: from its foot (v, y) to the middle of its blade, the blade's ends."""
    P = lambda q, out: on_nose(skin, q[0], q[1], out)[0]
    k.tube('matt', [P(foot, 0.03), P(((foot[0] + tip[0]) / 2, (foot[1] + tip[1]) / 2), 0.05), P(tip, 0.04)], r, INK, 5)
    a, b = blade
    k.tube('matt', [P((a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4), 0.02) for i in range(5)], r * 0.9, INK, 5)
    turned(k, 'matt', P(foot, -0.01), on_nose(skin, *foot)[1], [(0.035, 0), (0.03, 0.035), (0, 0.04)], INK, 8)


def ring_of(prof, d=0.0, y0=0.4):
    """A gangway's outline across the car, `d` in from a body's profile, from under one side over the roof to under the other."""
    half = [(y, w) for y, w in prof if y >= y0]
    half = [(y0, float(np.interp(y0, *zip(*prof)))), *half]
    pts = [(-w, y) for y, w in half] + [(w, y) for y, w in reversed(half[:-1])]
    out = []
    for i, (v, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        t = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*t)
        out.append((v + t[1] / l * d, y - t[0] / l * d))
    return out


def bellows(k, c, half, prof, fine, d0, d1, ridge, deep, n=8, part='folds'):
    """The folds between two sections over the joint at u c, `half` to each side: d0 and d1 how far in from the bodies their ridges and their grooves lie."""
    A, B = ring_of(prof, d0), ring_of(prof, d1)
    if fine < 2:
        A = ring_of(prof, (d0 + d1) / 2); A = A if fine else [A[i] for i in (0, len(A) // 3, len(A) // 2, 2 * len(A) // 3, len(A) - 1)]
        for j in range(len(A) - 1):
            p = [(c - half, *A[j]), (c - half, *A[j + 1]), (c + half, *A[j + 1]), (c + half, *A[j])]
            m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
            k.face(part, p, dim(ridge, 0.72), (0, m[0], m[1] - 1.7 if m[1] > prof[-1][0] - 0.5 else 0.0))
        return
    for i in range(2 * n):
        a, b = c - half + half * i / n, c - half + half * (i + 1) / n
        P, Q = (B, A) if i % 2 == 0 else (A, B)
        for j in range(len(A) - 1):
            p = [(a, *P[j]), (a, *P[j + 1]), (b, *Q[j + 1]), (b, *Q[j])]
            m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
            col = lambda u, v, y, a=a, i=i: (deep if i % 2 == 0 else ridge) if abs(u - a) < 1e-6 else (ridge if i % 2 == 0 else deep)
            k.face(part, p, col, ((-0.6 if i % 2 == 0 else 0.6), m[0], m[1] - 1.7 if m[1] > prof[-1][0] - 0.5 else 0.0))


def rim(k, u, way, prof, inset, fine):
    """A body's open end at u, looking along `way`: its rubber edge and the dark behind it."""
    A, B = ring_of(prof, 0.0), ring_of(prof, inset)
    for j in range(len(A) - 1):
        k.face('matt', [(u, *A[j]), (u, *A[j + 1]), (u, *B[j + 1]), (u, *B[j])], RUBBER, (way, 0, 0))


def shut(k, u, way, prof, col=INK, y0=0.4):
    """A closed end wall at u."""
    A = ring_of(prof, 0.0, y0)
    for j in range(1, len(A) - 1):
        k.face('matt', [(u, *A[0]), (u, *A[j]), (u, *A[j + 1])], col, (way, 0, 0))


def under(k, skin, u0, u1, v, y=None):
    y = skin.y0 + 0.02 if y is None else y
    k.face('matt', [(u0, -v, y), (u1, -v, y), (u1, v, y), (u0, v, y)], INK, (0, 0, -1))


def dark(k, a, b, v, y0, y1):
    """The dark behind an opening over the wheels."""
    for o in (-1, 1):
        k.face('matt', [(a, o * v, y0), (b, o * v, y0), (b, o * v, y1), (a, o * v, y1)], 0x141418, (0, o, 0), lit=True)


def bogie(k, c, half, r, v, fine, frame=None, out=0.0, share=0):
    """Wheels on two axles `half` to each side of u c, their treads at v; frame (v, y, col): the beam outside them with its springs. share:
    the half of one under a joint that goes with this car, the half towards u (1) or away from it (-1)."""
    lo, hi, us = 0 if share > 0 else 1, 0 if share < 0 else 1, (c + half * share,) if share else (c - half, c + half)       # (how much of it there is to each side)
    if not fine:
        k.box('matt', c - (half + r) * lo, c + (half + r) * hi, -v, v, 0.03, r + 0.12, DARK, 'b')
        return
    for u in us:
        for o in (-1, 1):
            turned(k, 'matt', (u, o * v, r), (0, o, 0), [(r + 0.028, -0.07), (r + 0.026, -0.04), (r, -0.03), (r - 0.005, 0.07), (r - 0.05, 0.075), (r - 0.07, 0.04), (0.14, 0.03), (0.13, 0.09), (0.0, 0.095)] if fine > 1 else [(r + 0.02, -0.06), (r, 0.07), (0.0, 0.06)], RUST, 18 if fine > 1 else 9)
        k.tube('matt', [(u, -v, r), (u, v, r)], 0.07, DARK, 6 if fine > 1 else 4)
    k.box('matt', c - (half + 0.1) * lo, c + (half + 0.1) * hi, -v + 0.08, v - 0.08, r * 0.8, r * 1.7, INK, 'b')
    if frame and fine > 1:
        fv, fy, col = frame
        for o in (-1, 1):
            s = lambda a, b: sorted((o * a, o * b))
            block(k, 'matt', c - (half + 0.32) * lo, c + (half + 0.32) * hi, *s(fv - 0.05, fv + 0.06), fy, fy + 0.15, col, 0.03, 2, skip_under=False)
            for u in us:                                  # (the axle's box with its spring)
                block(k, 'matt', u - 0.15, u + 0.15, *s(fv - 0.08, fv + 0.08), r - 0.13, r + 0.13, dim(col, 0.8), 0.03, 2, skip_under=False)
                turned(k, 'matt', (u, o * (fv + 0.08), r), (0, o, 0), [(0.10, 0.0), (0.09, 0.03), (0.05, 0.035), (0.0, 0.035)], 0x7d7a78, 10)
            for u in ((c + 0.24 * share,) if share else (c - 0.24, c + 0.24)):
                turned(k, 'matt', (u, o * fv, fy + 0.13), (0, 0, 1), [(0.10, 0.0), (0.12, 0.035), (0.10, 0.06), (0.12, 0.095), (0.10, 0.12), (0.12, 0.155), (0.10, 0.19)], 0x8b8178, 10, up=(1, 0, 0))
            block(k, 'matt', c - half * 0.55 * lo, c + half * 0.55 * hi, *s(v - 0.05, v + 0.05), 0.05, 0.2, 0x6c5d50, 0.02, 1, skip_under=False)       # (its magnet brake)
    elif frame:
        fv, fy, col = frame
        for o in (-1, 1):
            k.box('matt', c - (half + 0.32) * lo, c + (half + 0.32) * hi, *sorted((o * (fv - 0.05), o * (fv + 0.06))), fy - 0.05, fy + 0.18, col, 'b')


def cases(k, list_, y0, fine, ribs=0.42):
    """What lies on a roof: low cases with rounded edges, slats over their coolers."""
    for a, b, w, y, col in list_:
        if fine > 1:
            block(k, 'matt', a, b, -w, w, y0, y, col, 0.04, 2, (0.07, 0.06))
            n = max(2, round((b - a) / ribs))
            for i in range(n):
                u = a + 0.16 + (b - a - 0.32) * (i + 0.5) / n
                k.box('matt', u - ribs * 0.33, u + ribs * 0.33, -w + 0.16, w - 0.16, y - 0.005, y + 0.02, dim(col, 0.72), 'b')
        else:
            k.box('matt', a, b, -w, w, y0, y, col, 'b')


def frames(k, s, d, h, col, y0=0.27, y1=2.40, w=0.055, out=0.012, mid=True):
    """A door's leaves edged in colour: thin bars standing out round each."""
    W = lambda y: float(s.W(y))
    ys = [y0, 0.5, 0.8, 1.27, 2.0, y1]
    for u in ([d - h + w / 2, d + h - w / 2] + ([d - w * 0.62, d + w * 0.62] if mid and h > 0.6 else [])):
        for y, z in zip(ys, ys[1:]):
            P = lambda u, y, e: (u, W(y) + e, y)
            k.face('paint', [P(u - w / 2, y, out), P(u + w / 2, y, out), P(u + w / 2, z, out), P(u - w / 2, z, out)], col, (0, 1, 0))
            for g in (-1, 1):
                k.face('paint', [P(u + g * w / 2, y, out), P(u + g * w / 2, z, out), P(u + g * w / 2, z, 0), P(u + g * w / 2, y, 0)], col, (g, 0, 0))


_beside = {}


def beside(prof):
    """What stands next to a section and shades it: the bellows and the next body."""
    key = id(prof)
    if key not in _beside:
        q = Kit(0.0, 5); w = max(b for _, b in prof)
        q.box('matt', -1.4, 0.3, -w + 0.1, w - 0.1, 0.4, prof[-1][0] - 0.2, INK, '')
        _beside[key] = q
    return _beside[key]


def gangway(k, u, way, fine, prof, y0, reach, col=INK):
    """Half of the covered way between two cars, at a body's end."""
    shut(k, u, way, prof, 0x2a2b30, y0)
    inner = [(y, max(0.0, w - 0.24)) for y, w in prof if y0 + 0.1 <= y <= prof[-1][0] - 0.22]
    inner.append((prof[-1][0] - 0.2, 0.0))
    n = 4 if fine > 1 else 1
    A = ring_of(inner, 0.0, y0 + 0.1)
    for i in range(n):
        a, b = u + way * reach * i / n, u + way * reach * (i + 1) / n
        for j in range(len(A) - 1):
            p = [(a, *A[j]), (a, *A[j + 1]), (b, *A[j + 1]), (b, *A[j])]
            m = [sum(q[e] for q in p) / 4 for e in (1, 2)]
            k.face('matt', p, (0x33343a if i % 2 else 0x222327) if fine > 1 else 0x2a2b30, (0, m[0], m[1] - 1.9 if m[1] > prof[-1][0] - 0.7 else 0.0))


def keel(k, list_, fine):
    """The cases that hang under a metro car between its bogies."""
    for a, b, v, y, col in list_:
        for o in (-1, 1):
            if fine > 1:
                block(k, 'matt', a, b, *sorted((o * (v - 0.55), o * v)), y, 0.88, col, 0.03, 1, skip_under=False)
                m = max(2, round((b - a) / 0.35))
                for i in range(m):
                    u = a + (b - a) * (i + 0.5) / m
                    k.box('matt', u - 0.13, u + 0.13, *sorted((o * v, o * (v + 0.012))), y + 0.08, 0.80, dim(col, 0.82), '')
            else:
                k.box('matt', a, b, *sorted((o * (v - 0.55), o * v)), y, 0.88, col, 't')
