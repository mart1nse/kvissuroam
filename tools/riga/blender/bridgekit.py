"""What Riga's bridges over the Daugava are made with (vansu.py, akmens.py, dzelzcels.py, salu.py, dienvidu.py): a line from bank to bank, the decks a car drives
on taken from public/data/riga/vectors.json each time a recipe runs (tools/riga/ends.py and slabs may move them), and the shapes all of them share: slab,
girders, footways behind their kerbs, guard rails, railings, piers, lamps.

    B = Bridge('vansu', (150, -72), (-485, 153), [(-168, 34), (-163, 47)])      # its line, and a point on each deck of the map it takes over
    for S, k, kf, a, b in B.pieces(150): ...                                   # an area every 150 m (a model's corners reach 163 m)
    B.save()

s runs along the line from its first point, o is metres to the RIGHT of that way (z runs south), up is metres over the deck there. The tops are the map's own
(its `bare` list, src/world/riga/marks.js): everything here stands beside, on or under them.
"""
import json
import math
import os

import numpy as np

from riga import Kit, M, ROOT, Site, dim, mixed                              # noqa: F401

VEC = json.load(open(os.path.join(ROOT, 'public', 'data', 'riga', 'vectors.json')))


def off_line(P, x, z):
    """How far a point lies from a line of points."""
    P = np.asarray(P, float); a, b = P[:-1], P[1:]; d = b - a; l = (d ** 2).sum(1); l[l == 0] = 1
    t = np.clip(((x - a[:, 0]) * d[:, 0] + (z - a[:, 1]) * d[:, 1]) / l, 0, 1)
    return float(np.hypot(x - a[:, 0] - d[:, 0] * t, z - a[:, 1] - d[:, 1] * t).min())


class Bridge:
    def __init__(self, name, a, b, decks, first=1):
        self.name, self.first, self.a = name, first, np.array(a, float); d = np.array(b, float) - self.a; self.len = float(np.hypot(*d)); self.d = d / self.len
        self.decks = []; self.rails = {}
        for x, z in decks:
            gap = lambda q: off_line([p[:2] for p in q['pts']], x, z) - min(6.0, q.get('hw') or 6.0)
            near = min((q for q in VEC['decks'] if len(q['pts']) > 1 and (q.get('w') or q.get('land'))), key=gap); assert gap(near) < 5, (name, x, z)
            if any(D['raw'] is near for D in self.decks): continue          # (one slab where there were two)
            P = near['pts']; n = len(P); rows = []
            for i in range(n):
                p, q = P[max(0, i - 1)], P[min(n - 1, i + 1)]; e = np.array([q[0] - p[0], q[1] - p[1]], float); e /= np.hypot(*e); hw = near['ws'][i] if near.get('ws') else near['hw']
                l, r = self.so(P[i][0] - e[1] * hw, P[i][1] + e[0] * hw), self.so(P[i][0] + e[1] * hw, P[i][1] - e[0] * hw)      # (decks.js: its left is -dz, dx)
                rows.append((*l, P[i][2], *r, P[i][-1]))
            R = np.array(rows); R = R if R[0, 0] < R[-1, 0] else R[::-1]
            way = np.array([abs(np.dot(np.subtract(P[min(n - 1, i + 1)][:2], P[max(0, i - 1)][:2]), self.d)) / max(1e-6, math.dist(P[min(n - 1, i + 1)][:2], P[max(0, i - 1)][:2])) for i in range(n)]); way = way if (P[-1][0] - P[0][0]) * self.d[0] + (P[-1][1] - P[0][1]) * self.d[1] > 0 else way[::-1]
            if (way > 0.86).sum() > 1: R = R[way > 0.86]                       # (a deck whose last metres turn off to a side street: this bridge ends before that)
            if R[len(R) // 2, 1] > R[len(R) // 2, 4]: R = R[:, [3, 4, 5, 0, 1, 2]]
            m = P[n // 2]; self.decks.append(dict(R=R, at=(round(m[0], 2), round(m[1], 2)), n=near.get('n'), raw=near))
        self.s0 = min(d['R'][0, [0, 3]].min() for d in self.decks); self.s1 = max(d['R'][-1, [0, 3]].max() for d in self.decks)
        self.sites = []; self.carriageways()

    def carriageways(self):
        """How far to each side the painted streets reach along it (nothing of a recipe may stand there), and between which stations each side has its whole width: at an end
        a deck may begin some metres after its neighbour, and a railing along the first one would cross the street."""
        n = int((self.s1 - self.s0) / 3) + 2; self.at = np.linspace(self.s0, self.s1, n); lo, hi = np.full(n, np.inf), np.full(n, -np.inf)
        for r in VEC['roads']:
            if r['w'] < 4.5: continue
            q = [self.so(*p[:2]) for p in r['pts']]
            for (a0, o0), (a1, o1) in zip(q, q[1:]):
                if abs(a1 - a0) < 3 * abs(o1 - o0) or max(a0, a1) < self.s0 or min(a0, a1) > self.s1 or min(abs(o0), abs(o1)) > 30: continue
                for i in np.flatnonzero((self.at >= min(a0, a1) - 2) & (self.at <= max(a0, a1) + 2)):
                    o = o0 + (o1 - o0) * np.clip((self.at[i] - a0) / (a1 - a0), 0, 1)
                    if self.left(self.at[i]) - 1 < o < self.right(self.at[i]) + 1: lo[i] = min(lo[i], o - r['w'] / 2); hi[i] = max(hi[i], o + r['w'] / 2)
        self.lo, self.hi = lo, hi; self.whole = []
        for f, e in ((self.left, 1), (self.right, -1)):
            L = min(70.0, (self.s1 - self.s0) / 4); a, b = self.s0, self.s1
            for s in np.arange(self.s0, self.s0 + L, 0.5):
                if e * (f(s) - f(self.s0 + L)) > 2.0: a = s + 0.5
            for s in np.arange(self.s1, self.s1 - L, -0.5):
                if e * (f(s) - f(self.s1 - L)) > 2.0: b = s - 0.5
            self.whole.append((float(a), float(b)))

    def rail(self, side, d):
        """o(s) of a rail d metres in from the deck's edge (side 0 left, 1 right), nearer to it where the painted street reaches further."""
        f, e, w = (self.left, 1, self.lo) if side == 0 else (self.right, -1, self.hi)
        g = np.array([f(s) + e * max(0.35, min(d, e * (w[i] - f(s)) - 0.3 if np.isfinite(w[i]) else d)) for i, s in enumerate(self.at)]); m = 4
        pad = np.pad(g, m, 'edge'); g = np.array([(pad[i:i + 2 * m + 1].min if side == 0 else pad[i:i + 2 * m + 1].max)() for i in range(len(g))])      # (even along some metres, never into the street)
        return lambda s: (max if side == 0 else min)(float(np.interp(s, self.at, g)), f(s) + e * 0.35)                                            # (nor past the edge)

    def side(self, m, i, a, b, by):
        """The stations of a side's railings inside a piece from a to b: none where that side has not its whole width."""
        p, q = max(a, self.whole[i][0]), min(b, self.whole[i][1]); return m.steps(p, q, by) if q - p > 1 else []

    def so(self, x, z): p = (x - self.a[0], z - self.a[1]); return float(p[0] * self.d[0] + p[1] * self.d[1]), float(-p[0] * self.d[1] + p[1] * self.d[0])
    def xz(self, s, o=0.0): return float(self.a[0] + self.d[0] * s - self.d[1] * o), float(self.a[1] + self.d[1] * s + self.d[0] * o)

    def edge(self, D, s, side):
        """(offset, height) of one deck's edge at station s: side 0 its left (the smaller o), 1 its right."""
        R = D['R']; c = 3 * side; return float(np.interp(s, R[:, c], R[:, c + 1])), float(np.interp(s, R[:, c], R[:, c + 2]))

    def left(self, s): return min(self.edge(D, s, 0)[0] for D in self.over(s))
    def right(self, s): return max(self.edge(D, s, 1)[0] for D in self.over(s))
    def over(self, s): q = [D for D in self.decks if D['R'][0, [0, 3]].min() - 5 <= s <= D['R'][-1, [0, 3]].max() + 5]; return q or self.decks

    def Y(self, s, o=0.0):
        """The deck's height at a point of it."""
        best = None
        for D in self.over(s):
            (l, a), (r, b) = self.edge(D, s, 0), self.edge(D, s, 1); d = max(l - o, o - r, 0); t = min(1, max(0, (o - l) / (r - l)))
            if best is None or d < best[0] - 0.01: best = (d, a + (b - a) * t)
        return best[1]

    def pieces(self, long, at=None):
        n = max(1, math.ceil((self.s1 - self.s0) / long)); L = (self.s1 - self.s0) / n
        for i in range(n):
            a, b = self.s0 + i * L, self.s0 + (i + 1) * L; yield (*self.area((a + b) / 2, at or 0.0), a, b)

    def area(self, s, o=0.0, y0=None):
        """An area of its own beside those of `pieces`: a pylon with its cables."""
        m = self.xz(s, o); S = Site(f'{self.name}{len(self.sites) + self.first}', (round(m[0], 1), round(m[1], 1)), round(self.Y(s, o) if y0 is None else y0, 2)); k, kf = Kit(S.y0), Kit(S.y0); self.sites.append((S, k, kf)); return S, Run(self, S, k), Run(self, S, kf)

    def ground(self, s, o): return M.ground(*self.xz(s, o))

    def save(self, shade=None):
        for S, k, kf in self.sites:
            if shade: k.shade(*shade)
            S.save(dict(main=k, fine=kf) if kf.f else dict(main=k))

    def take(self, S, rails=None):
        """This area says which of the map's decks are drawn by the recipes (one of the bridge's areas is enough)."""
        S.plan['decks'] = [[*D['at'], *([rails[i]] if rails and rails[i] is not None else [])] for i, D in enumerate(self.decks)]


class Run:
    """A kit's own hand on the bridge: P(s, o, up) a corner in its area's frame; y: a height of the map instead of the deck's."""

    def __init__(self, B, S, k): self.B, self.S, self.k = B, S, k
    def P(self, s, o, up=0.0, y=None): return (*self.S.uv(self.B.xz(s, o)), (self.B.Y(s, o) if y is None else y) + up)
    def way(self, a, o=0.0, y=0.0): d = self.B.d; return (d[0] * a - d[1] * o, d[1] * a + d[0] * o, y)
    def steps(self, a, b, by):
        """Stations from a to b, `by` metres or so apart, and one more wherever the deck's own edge or height turns between two of them."""
        B = self.B; n = max(1, round((b - a) / by)); T = [a + (b - a) * i / n for i in range(n + 1)]; kinks = sorted({round(float(s), 2) for D in B.decks for s in (*D['R'][:, 0], *D['R'][:, 3]) if a + 0.4 < s < b - 0.4})
        F = (B.left, B.right, lambda s: B.Y(s, B.left(s) + 1), lambda s: B.Y(s, B.right(s) - 1))
        while True:
            worst = max(((max(abs(f(s) - np.interp(s, T, [f(q) for q in (T)])) for f in F), s) for s in kinks), default=(0, 0)) if len(kinks) < 60 else (0, 0)
            if worst[0] < 0.08: return T
            T = sorted([*T, worst[1]]); kinks.remove(worst[1])


    def strip(self, part, S, f, g, col, out, uv=None):
        """A face along the bridge between two lines: f(s), g(s) -> a corner."""
        for a, b in zip(S, S[1:]): self.k.face(part, [f(a), f(b), g(b), g(a)], col, out, uv=[uv(a, 0), uv(b, 0), uv(b, 1), uv(a, 1)] if uv else None)

    def top(self, part, S, o0, o1, up, col, y=None): self.strip(part, S, lambda s: self.P(s, o0(s), up), lambda s: self.P(s, o1(s), up), col, (0, 0, 1))

    def rib(self, part, S, o, w, y0, y1, col, faces='tblr', under=None):
        """A bar along it, its middle at o (a figure or o(s)), w wide, from y0 to y1 over the deck there."""
        f = o if callable(o) else lambda s: o; h = w / 2; H = lambda s: self.B.Y(s, f(s))
        q = lambda s, e, u: (*self.S.uv(self.B.xz(s, f(s) + e)), H(s) + u)
        if 't' in faces: self.strip(part, S, lambda s: q(s, -h, y1), lambda s: q(s, h, y1), col, (0, 0, 1))
        if 'b' in faces: self.strip(part, S, lambda s: q(s, -h, y0), lambda s: q(s, h, y0), under or dim(col, 0.8), (0, 0, -1))
        if 'l' in faces: self.strip(part, S, lambda s: q(s, -h, y0), lambda s: q(s, -h, y1), col, self.way(0, -1))
        if 'r' in faces: self.strip(part, S, lambda s: q(s, h, y0), lambda s: q(s, h, y1), col, self.way(0, 1))

    def post(self, part, s, o, y0, y1, ds, do, col, y=None, top=True, turn=0.0):
        """An upright box, ds along the bridge and do across it."""
        c, n = math.cos(turn), math.sin(turn); q = [(s + (a * ds * c - b * do * n) / 2, o + (a * ds * n + b * do * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Y = self.B.Y(s, o) if y is None else y
        for i, w in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            p, r = q[i], q[(i + 1) % 4]
            self.k.face(part, [self.P(*p, y0, Y), self.P(*r, y0, Y), self.P(*r, y1, Y), self.P(*p, y1, Y)], col, self.way(w[0] * c - w[1] * n, w[0] * n + w[1] * c))
        if top: self.k.face(part, [self.P(*p, y1, Y) for p in q], col, (0, 0, 1))

    def box(self, part, s0, s1, o0, o1, y0, y1, col, skip='b'):
        """A box in the map's own heights."""
        p = lambda s, o, y: self.P(s, o, 0, y)
        F = {'l': ([(s0, o0, y0), (s1, o0, y0), (s1, o0, y1), (s0, o0, y1)], self.way(0, -1)), 'r': ([(s0, o1, y0), (s1, o1, y0), (s1, o1, y1), (s0, o1, y1)], self.way(0, 1)),
             'w': ([(s0, o0, y0), (s0, o1, y0), (s0, o1, y1), (s0, o0, y1)], self.way(-1)), 'e': ([(s1, o0, y0), (s1, o1, y0), (s1, o1, y1), (s1, o0, y1)], self.way(1)),
             't': ([(s0, o0, y1), (s1, o0, y1), (s1, o1, y1), (s0, o1, y1)], (0, 0, 1)), 'b': ([(s0, o0, y0), (s1, o0, y0), (s1, o1, y0), (s0, o1, y0)], (0, 0, -1))}
        for n, (q, w) in F.items():
            if n not in skip: self.k.face(part, [p(*c) for c in q], col if n != 'b' else dim(col, 0.8), w)

    def bar(self, part, a, b, w, h, col, skip=''): self.k.bar(part, self.P(a[0], a[1], 0, a[2]), self.P(b[0], b[1], 0, b[2]), w, h, col, skip)
    def tube(self, part, path, r, col, n=6): self.k.tube(part, [self.P(s, o, 0, y) for s, o, y in path], r, col, n)

    def prism(self, part, outline, y0, y1, col, grow=0.0, top=True, cap=None, mid=None, bottom=False):
        """A pier's block: an outline [(s, o)...] from y0 up to y1, its foot `grow` metres wider."""
        n = len(outline); ms, mo = (sum(q[i] for q in outline) / n for i in (0, 1)) if mid is None else mid; ws = max(abs(q[0] - ms) for q in outline) or 1; wo = max(abs(q[1] - mo) for q in outline) or 1
        foot = [(ms + (s - ms) * (1 + grow / ws), mo + (o - mo) * (1 + grow / wo)) for s, o in outline]
        for i in range(n):
            j = (i + 1) % n; a, b = outline[i], outline[j]; e = (b[0] - a[0], b[1] - a[1]); w = (e[1], -e[0]); m = ((a[0] + b[0]) / 2 - ms, (a[1] + b[1]) / 2 - mo)
            if w[0] * m[0] + w[1] * m[1] < 0: w = (-w[0], -w[1])
            self.k.face(part, [self.P(*foot[i], 0, y0), self.P(*foot[j], 0, y0), self.P(*b, 0, y1), self.P(*a, 0, y1)], col, self.way(*w))
        if top: self.k.face(part, [self.P(*q, 0, y1) for q in outline], cap or col, (0, 0, 1))
        if bottom: self.k.face(part, [self.P(*q, 0, y0) for q in foot], dim(col, 0.8), (0, 0, -1))

    def wall(self, S, o, top=1.0, low=-1.2, half=0.15, both=True):
        """A guard rail as a car meets it, a stretch at a time (heights over the deck there)."""
        f = o if callable(o) else lambda s: o
        for a, b in zip(S, S[1:]):
            y = [self.B.Y(s, f(s)) for s in (a, b)]; self.S.wall(self.B.xz(a, f(a)), self.B.xz(b, f(b)), top=max(y) + top, low=min(y) + low, half=half, both=both)


# ---- what several bridges have alike
WHEAT, STEEL, GALV = 0xd2cbbb, 0x9b9a92, 0xc2c6c8


def guard(m, f, S, o, face, h=0.75, col=GALV, step=4.0, rails=1):
    """A guard rail of pressed steel (its two waves as three faces) on short posts; `face` the side the cars are on (-1 the smaller o)."""
    if len(S) < 2: return
    o_ = o if callable(o) else lambda s: o
    for r in range(rails):
        t = h - 0.42 * r
        for y0, d0, y1, d1, c in ((t - 0.31, 0.02, t - 0.23, 0.08, 0.9), (t - 0.23, 0.08, t - 0.155, 0.03, 1.04), (t - 0.155, 0.03, t - 0.08, 0.08, 0.94), (t - 0.08, 0.08, t, 0.02, 1.06)):
            m.strip('paint', S, lambda s: m.P(s, o_(s) + face * d0, y0), lambda s: m.P(s, o_(s) + face * d1, y1), dim(col, c) if c < 1 else mixed(col, 0xffffff, c - 1), m.way(0, face, 0.2 if d1 < d0 else -0.05))
        m.strip('paint', S, lambda s: m.P(s, o_(s), t - 0.31), lambda s: m.P(s, o_(s), t), dim(col, 0.8), m.way(0, -face))
    s = math.ceil(S[0] / step) * step
    while s < S[-1] - 0.01: f.post('paint', s, o_(s) - face * 0.07, 0, h - 0.06, 0.1, 0.12, dim(col, 0.85), top=False); s += step


def footway(m, S, o, e, wide, col=0xbdb8ae, kerb=WHEAT, up=0.12):
    """A footway along an edge o(s), its kerb `wide` metres in towards e (1 or -1), or on a line of its own, wide(s)."""
    q = lambda d: d if callable(d) else (lambda s: o(s) + e * d)
    m.top('concrete', S, q(0), q(wide), up, col); m.strip('concrete', S, lambda s: m.P(s, q(wide)(s), 0), lambda s: m.P(s, q(wide)(s), up), kerb, m.way(0, e)); m.strip('concrete', S, lambda s: m.P(s, o(s), 0), lambda s: m.P(s, o(s), up), kerb, m.way(0, -e))


def piers(B): return sorted({round(B.so(*p[:2])[0], 1) for D in B.decks for p in D['raw'].get('pr', [])})


def bed(B, s, os, deep=-1.5):
    """Where a pier's foot goes down to: into the river, or 60 cm into the ground."""
    g = min(B.ground(s, o) for o in os); return deep if g < 0.8 else g - 0.6


def masonry(m, s, o0, o1, w, nose, y0, y1, col, rows, cap=0.45, batter=0.35, part='ashlar'):
    """A pier of dressed stone, row on row, drawn out to a cutwater at both ends, a cap of paler stone on it."""
    out = lambda y, g=0.0: (lambda f: [(s - w / 2 - f, o0), (s - w * 0.31, o0 - nose * 0.62 - f), (s, o0 - nose - f), (s + w * 0.31, o0 - nose * 0.62 - f), (s + w / 2 + f, o0), (s + w / 2 + f, o1), (s + w * 0.31, o1 + nose * 0.62 + f), (s, o1 + nose + f), (s - w * 0.31, o1 + nose * 0.62 + f), (s - w / 2 - f, o1)])(g + batter * (y1 - y) / (y1 - y0))
    ys = [y0 + (y1 - cap - y0) * i / rows for i in range(rows + 1)]
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        A, Z = out(a), out(b)
        for i in range(len(A)):
            k = (i + 1) % len(A); e = (A[k][0] - A[i][0], A[k][1] - A[i][1]); n = m.way(-e[1], e[0]); mid = ((A[i][0] + A[k][0]) / 2 - s, (A[i][1] + A[k][1]) / 2 - (o0 + o1) / 2)
            if -e[1] * mid[0] + e[0] * mid[1] < 0: n = m.way(e[1], -e[0])
            m.k.face(part, [m.P(*A[i], 0, a), m.P(*A[k], 0, a), m.P(*Z[k], 0, b), m.P(*Z[i], 0, b)], dim(col, (0.8 if a < 0.4 else 1.0) * (0.97 + 0.04 * ((i + j) % 2))), n)
    m.prism('stone', out(y1, 0.18), y1 - cap, y1, mixed(col, 0xffffff, 0.18))


def balusters(f, S, o, y0, y1, gap, w, col, d=None):
    """The uprights of a railing, each a flat bar of two faces: seen from near only."""
    o_ = o if callable(o) else lambda s: o; s = math.ceil(S[0] / gap) * gap; d = d or w
    while s < S[-1] - 0.01:
        for e in (-1, 1): f.k.face('paint', [f.P(s - w / 2, o_(s) + e * d / 2, y0), f.P(s + w / 2, o_(s) + e * d / 2, y0), f.P(s + w / 2, o_(s) + e * d / 2, y1), f.P(s - w / 2, o_(s) + e * d / 2, y1)], col, f.way(0, e))
        s += gap


def shell(m, S, l, r, prof, col, lip=None, part='concrete', under=0.7):
    """A slab seen from its sides and from below: prof [(in from the edge, down)...] from the edge's top to the underside's middle, the same on both sides."""
    for side, e in ((l, 1), (r, -1)):
        for i, ((i0, d0), (i1, d1)) in enumerate(zip(prof, prof[1:])):
            c = (lip or col) if i == 0 else dim(col, 1.0 if abs(i1 - i0) < abs(d1 - d0) else under)
            m.strip(part, S, lambda s: m.P(s, side(s) + e * i0, -d0, m.B.Y(s, side(s))), lambda s: m.P(s, side(s) + e * i1, -d1, m.B.Y(s, side(s))), c, m.way(0, -e * (d1 - d0), -(i1 - i0)))
    i, d = prof[-1]; m.strip(part, S, lambda s: m.P(s, l(s) + i, -d, m.B.Y(s, l(s))), lambda s: m.P(s, r(s) - i, -d, m.B.Y(s, r(s))), dim(col, under), (0, 0, -1))


def end(m, s, e, l, r, y0, col, part='concrete', inn=0.0):
    """The wall across under each deck's end, along that end's own line, down to y0: e -1 at the first station, 1 at the last. Its top is under whatever deck goes on there."""
    B = m.B
    for D in B.decks:
        q = D['R'][0 if e < 0 else -1]
        if abs(q[0] - s) > 14: continue
        a, b = (q[0], q[1] + inn), (q[3], q[4] - inn); low = 0.03
        for t in (0.05, 0.3, 0.5, 0.7, 0.95):
            x, z = B.xz(a[0] + (b[0] - a[0]) * t + e * 0.4, a[1] + (b[1] - a[1]) * t); y = q[2] + (q[5] - q[2]) * t
            for v in VEC['decks']:
                if min(math.hypot(p[0] - x, p[1] - z) for p in v['pts']) > 60: continue
                for i, (p, g) in enumerate(zip(v['pts'], v['pts'][1:])):
                    dx, dz = g[0] - p[0], g[1] - p[1]; n = dx * dx + dz * dz or 1; u = max(0, min(1, ((x - p[0]) * dx + (z - p[1]) * dz) / n))
                    if math.hypot(x - p[0] - dx * u, z - p[1] - dz * u) < (v['ws'][i] if v.get('ws') else v['hw']): h = p[2] + (g[2] - p[2]) * u; low = max(low, y - h + 0.06) if y - h < 1 else low
        m.k.face(part, [m.P(*a, 0, y0), m.P(*b, 0, y0), m.P(*b, -low), m.P(*a, -low)], col, m.way(e))


def hexagon(s, o0, o1, w, nose):
    """A river pier's outline: w along the bridge, its two ends drawn out to a point `nose` further."""
    return [(s - w / 2, o0), (s, o0 - nose), (s + w / 2, o0), (s + w / 2, o1), (s, o1 + nose), (s - w / 2, o1)]
