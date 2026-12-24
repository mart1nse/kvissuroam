"""What the houses of Riga's skyline share (akademija.py, stacija.py, latvija.py, saulesakmens.py, ztowers.py, katedrale.py, gertrude.py, jana.py): a wall that is a rhythm of
piers with a window's strip between them, its outline kept as one line so that strings and cornices follow the piers round, and small things.

A wall's outline is a list of corners [(u, v)...] in a Turn's frame, each wall from its left to its right as seen from outside (so the street's front first, then the side to its
right). `piers`: where they stand along each wall, metres from its left end; `kinds`: what each bay between two of them holds.
"""
import math

from riga import dim

GLASS = (0x5d7488, 0x53697e, 0x667f94, 0x4c6176)


def bundle(w=0.85, p=0.62):
    """A pier's own line, half its width w and how far it stands out p: two steps and a rounded nose."""
    return [(-w, 0.0), (-w, 0.4 * p), (-0.6 * w, 0.4 * p), (-0.6 * w, 0.74 * p), (-0.27 * w, p), (0.27 * w, p), (0.6 * w, 0.74 * p), (0.6 * w, 0.4 * p), (w, 0.4 * p), (w, 0.0)]


class Outline:
    """The line of a wall with its piers. corners: [(u, v, kind)...], kind 'c' a pier on the corner, 'n' none; piers: one list a wall."""

    def __init__(self, t, corners, piers, w=0.85, p=0.62, closed=True):
        self.t, self.w, self.p, n = t, w, p, len(corners); self.sides, self.path, self.segs = [], [], []; B = bundle(w, p); half = B[5:]
        for i in range(n if closed else n - 1):
            a, b = corners[i], corners[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0])
            q = lambda s, e, a=a, d=d, o=o: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e); self.sides.append((q, L, d, o)); s0 = 0.0
            if a[2] == 'c':
                self.path += [(q(-0.3 * p / 0.62, p), i, None)] + [(q(s, e), i, None) for s, e in half]; s0 = w
            else: self.path.append((q(0, 0), i, None))
            bays = []
            for s in piers[i]:
                bays.append((s0, s - w)); self.path[-1] = (self.path[-1][0], i, len(bays) - 1); self.path += [(q(s + x, e), i, None) for x, e in B]; s0 = s + w
            e0 = L - w if b[2] == 'c' else L
            bays.append((s0, e0)); self.path[-1] = (self.path[-1][0], i, len(bays) - 1)
            if b[2] == 'c': self.path += [(q(L - x, e), i, None) for x, e in reversed(half)] + [(q(L + 0.3 * p / 0.62, p), i, None)]
            elif not closed and i == n - 2: self.path.append((q(L, 0), i, None))
            self.sides[-1] += (bays,)
        self.closed = closed

    def points(self): return [x[0] for x in self.path]

    def piers(self, part, Y, col, skip=()):
        """All of the line but the bays, drawn up through the levels Y."""
        P = self.path; n = len(P)
        for i in range(n if self.closed else n - 1):
            (a, side, bay), (b, _, _) = P[i], P[(i + 1) % n]
            if bay is not None or side in skip or math.dist(a, b) < 1e-3: continue
            o = (-(b[1] - a[1]), b[0] - a[0], 0)
            for y0, y1 in zip(Y, Y[1:]): self.t.face(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col(y0) if callable(col) else col, o)

    def mould(self, prof, col, part='stone'):
        """A string or a cornice that goes with the wall's line, round each pier in one easy bend."""
        P = []; w, e = self.w, self.p
        for i, (q, L, _, _, bays) in enumerate(self.sides):
            C = [x for x in [((b[1] + c[0]) / 2) for b, c in zip(bays, bays[1:])]]; Q = []
            if bays[0][0] > 0: Q += [(-0.1, e), (0.6 * w, 0.72 * e), (w, 0)]
            else: Q.append((0, 0))
            for x in C: Q += [(x - w, 0), (x - 0.62 * w, 0.72 * e), (x, e), (x + 0.62 * w, 0.72 * e), (x + w, 0)]
            if bays[-1][1] < L - 0.01: Q += [(L - w, 0), (L - 0.6 * w, 0.72 * e), (L + 0.1, e)]
            elif not self.closed and i == len(self.sides) - 1: Q.append((L, 0))
            P += [q(*x) for x in Q]
        P = [x for i, x in enumerate(P) if i == 0 or math.dist(P[i - 1], x) > 0.02]
        if self.closed and math.dist(P[0], P[-1]) < 0.02: P.pop()
        self.t.mould(P, prof, col, self.closed, part, 9.0)

    def bay(self, side, bay): q, L, d, o, bays = self.sides[side]; return Bay(self.t, q, d, o, *bays[bay])


class Bay:
    """The wall between two piers: s0 to s1 along its side."""

    def __init__(self, t, q, d, o, s0, s1): self.t, self.q, self.d, self.o, self.s0, self.s1 = t, q, d, o, s0, s1

    def quad(self, part, a, b, e, y0, y1, col, t=None, lit=False): (t or self.t).face(part, [(*self.q(a, e), y0), (*self.q(b, e), y0), (*self.q(b, e), y1), (*self.q(a, e), y1)], col, (*self.o, 0), lit)

    def side(self, part, s, e0, e1, y0, y1, col, g): self.t.face(part, [(*self.q(s, e0), y0), (*self.q(s, e1), y0), (*self.q(s, e1), y1), (*self.q(s, e0), y1)], col, (self.d[0] * g, self.d[1] * g, 0))

    def level(self, part, a, b, e0, e1, y, col, up): self.t.face(part, [(*self.q(a, e0), y), (*self.q(b, e0), y), (*self.q(b, e1), y), (*self.q(a, e1), y)], col, (0, 0, up))

    def box(self, part, a, b, e0, e1, y0, y1, col, t=None, skip=''):
        T = t or self.t; q = self.q; F = {'w': ([(a, e1, y0), (b, e1, y0), (b, e1, y1), (a, e1, y1)], (*self.o, 0)), 'l': ([(a, e0, y0), (a, e1, y0), (a, e1, y1), (a, e0, y1)], (-self.d[0], -self.d[1], 0)),
             'r': ([(b, e0, y0), (b, e1, y0), (b, e1, y1), (b, e0, y1)], (self.d[0], self.d[1], 0)), 't': ([(a, e0, y1), (b, e0, y1), (b, e1, y1), (a, e1, y1)], (0, 0, 1)), 'b': ([(a, e0, y0), (b, e0, y0), (b, e1, y0), (a, e1, y0)], (0, 0, -1))}
        for k, (p, o) in F.items():
            if k not in skip: T.face(part, [(*q(s, e), y) for s, e, y in p], col, o)

    def plain(self, part, y0, y1, col): self.quad(part, self.s0, self.s1, 0, y0, y1, col)

    def strip(self, m, w, floors, y0, y1, col, part='stone', deep=0.34, span=None, sback=0.14, frame=0x4a3a33, rnd=None, lit=0.1, cross=True, relief=None, spart=None, glass=GLASS):
        """A strip of windows one over the other, w wide round m (from the bay's middle), cut out of the wall from the first one's foot to the last one's head; between them panels
        `sback` behind the wall's face in the colour `span`. floors: [(foot, head)...]. The wall over and under it, and beside it, is the caller's (`fill`)."""
        c = (self.s0 + self.s1) / 2 + m; a, b = c - w / 2, c + w / 2; Y0, Y1 = floors[0][0], floors[-1][1]; f = self.t.small(); rv = dim(col, 0.95)
        cuts = [Y0, *[u[0] for u in floors[3:-1:3]], Y1]
        for g, s in ((1, a), (-1, b)):
            for u, v in zip(cuts, cuts[1:]): self.side(part, s, -deep, 0, u, v, rv, g)
        self.level(part, a, b, -deep, 0, Y0, dim(col, 1.03), 1); self.level(part, a, b, -deep, 0, Y1, dim(col, 0.9), -1)
        for i, (p, q) in enumerate(floors):
            on = rnd is not None and rnd.random() < lit; g = rnd.choice(glass) if rnd is not None else glass[0]; p_, q_ = p, q; p, q = p - (0.2 if i else 0), q + (0.25 if i + 1 < len(floors) else 0)          # (it goes on behind the panels: their undersides are drawn from near only)
            if on: h = rnd.choice((0xffd29a, 0xffc786, 0xffdcae)); self.quad('lamp', a, b, -deep, p, q, lambda u, v, y, h=h, q=q: dim(h, 0.84 if y < q - 0.01 else 0.66), None, True)
            else: self.quad('glass', a, b, -deep, p, q, lambda u, v, y, g=g, q=q: dim(g, 0.82) if y < q - 0.01 else dim(g, 1.12))
            p, q = p_, q_
            if i + 1 < len(floors):
                r = floors[i + 1][0]; s = span or col; self.quad(spart or part, a, b, -sback, q, r, s)
                for y, g, h in ((q, -1, 0.85), (r, 1, 1.05)): f.face(spart or part, [(*self.q(a, -deep), y), (*self.q(b, -deep), y), (*self.q(b, -sback), y), (*self.q(a, -sback), y)], dim(s, h), (0, 0, g))
                if relief: relief(self, f, a, b, q, r, s)
            # its frame, from near only: a border, an upright, a rail
            e, fw, B = -deep + 0.07, 0.07, lambda x0, x1, z0, z1, sk: self.box('metal', x0, x1, -deep, -deep + 0.07, z0, z1, frame, f, sk)
            B(a, a + fw, p, q, 'ltb'); B(b - fw, b, p, q, 'rtb'); B(a + fw, b - fw, p, p + fw, 'lrb'); B(a + fw, b - fw, q - fw, q, 'lrt')
            if cross and w > 0.8: B(c - 0.05, c + 0.05, p + fw, q - fw, 'tb'); z = q - (q - p) * 0.3; B(a + fw, b - fw, z - 0.05, z + 0.05, 'lrb')
        return a, b, Y0, Y1

    def fill(self, part, holes, y0, y1, col, rows=()):
        """The wall itself round such strips: [(a, b, Y0, Y1)...] left to right, all of one height; cut at `rows` for its shade."""
        s = self.s0; Y = lambda p, q: [p, *[r for r in rows if p + 0.3 < r < q - 0.3], q]
        def up(a, b, p, q):
            if b - a < 1e-3 or q - p < 1e-3: return
            for g, h in zip(Y(p, q), Y(p, q)[1:]): self.quad(part, a, b, 0, g, h, col)
        for a, b, p, q in holes: up(s, a, y0, y1); up(a, b, y0, p); up(a, b, q, y1); s = b
        up(s, self.s1, y0, y1)


def arcs(h, rise, d=0.0, n=5):
    """A pointed arch's line, d outside one of half-width h: [(along, up)...] from the left spring to the right one."""
    R = (h * h + rise * rise) / (2 * h); c = R - h; r = R + d; top = math.acos(min(1, c / r)); L = [(-(r * math.cos(top * i / n) - c), r * math.sin(top * i / n)) for i in range(n + 1)]
    return L + [(-x, y) for x, y in reversed(L[:-1])]


def roof(t, P, y, col, part='concrete'):
    """A flat roof over a convex outline."""
    for i in range(1, len(P) - 1): t.face(part, [(*P[0], y), (*P[i], y), (*P[i + 1], y)], col, (0, 0, 1))


def lampstand(t, u, v, y, h=4.2, iron=0x3a3a40, globes=5, r=0.24):
    """A cast lamp post with a cluster of round glasses."""
    f = t.small(); f.lathe('paint', u, v, [(0.24, y), (0.2, y + 0.3), (0.1, y + 0.5), (0.13, y + 0.7), (0.07, y + 0.95), (0.055, y + h - 0.7)], iron, 7, cap=False)
    n = globes - 1
    for i in range(n):
        a = 2 * math.pi * i / n; c, s = math.cos(a) * 0.55, math.sin(a) * 0.55; f.tube('paint', [(u, v, y + h - 1.15), (u + c * 0.6, v + s * 0.6, y + h - 1.25), (u + c, v + s, y + h - 0.95)], 0.035, iron, 4)
        ball(t, u + c, v + s, y + h - 0.68, r)
    ball(t, u, v, y + h - 0.2, r * 1.1); f.lathe('paint', u, v, [(0.055, y + h - 0.7), (0.09, y + h - 0.42)], iron, 6)


def ball(t, u, v, y, r, col=0xfff0d6, part='lamp', n=8):
    first = len(t.k.f); t.lathe(part, u, v, [(r * math.sin(math.pi * i / 5), y - r * math.cos(math.pi * i / 5)) for i in range(6)], col, n, cap=False)
    if part == 'lamp':
        for g in t.k.f[first:]: g.lit = True


def shine(t, kind, a, b, y0, y1, size, col=0xaab4c0, c=None, d=None, uv0=(0, 0)):
    """A wall of coated glass from a to b (its left end first, as seen from outside), y0 to y1: two triangles, the bars and their depth are the game's own program (src/world/curtain.js).
    size: a pane's width and a floor's height; c, d: where the wall's top stands if it leans (over b and over a)."""
    L = math.dist(a, b); n, m = L / size[0], (y1 - y0) / size[1]; c, d = c or b, d or a; o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0); u, w = uv0
    t.face('curtain ' + kind, [(*a, y0), (*b, y0), (*c, y1), (*d, y1)], col, o, False, [(u, w), (u + n, w), (u + n, w + m), (u, w + m)])
