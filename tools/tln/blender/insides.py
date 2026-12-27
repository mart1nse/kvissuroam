"""What the insides of Tallinn's landmarks share (linnahallin.py, lennusadamin.py ...), over the kit of Tartu's halls (tools/tartu/blender/halls.py):
walls with openings, short ways through a thick wall, decks and ramps one drives up inside, domes and vaults seen from under, balls, simple
furniture that stops a car on one level only. A recipe does `from insides import *` and has the whole kit too."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
from halls import *                                                       # noqa: F401,F403,E402
import halls as _h                                                        # noqa: E402

R = lambda u0, v0, u1, v1: box(u0, v0, u1, v1)
sys.setrecursionlimit(4000)


def run(a, b, out_, y0, y1, part, col, gaps=(), k=None, two=0.0, size=2.2, top=None, foot=True, solid=True, rows=(1.4, 2.8), skirt=None):
    """A wall inside from a to b, seen from `out_`, open at gaps [(from, to, head)] along it. two: how thick, seen from both sides. y1: a height or f(u, v)."""
    l = Line(a, b, out_); k = k or kit('in'); hi = y1 if not callable(y1) else max(y1(*l.p(l.L * i / 12)) for i in range(13)); top = hi - 0.02 if top is None else top; x = 0.0
    faces = [l] if not two else [l.shifted(two / 2), Line(l.p(0, -two / 2), l.p(l.L, -two / 2), l.I[:2])]
    for s0, s1, h in [*sorted(gaps), (l.L, l.L, None)]:
        for f in faces:
            inner(k, f, x, s0, y0, y1, part, col, size, rows)
            if foot and s0 - x > 0.05: f.block(k, 'lit render', x, s0, 0, 0.03, y0, y0 + 0.16, STEEL if skirt is None else skirt, 'azbi')
            if h is not None and hi - h > 0.05: inner(k, f, s0, s1, h, y1, part, col, size, rows)
        if solid and s0 - x > 0.05: both(l.p(x), l.p(s0), l.n, top)
        if h is None: break
        if solid and top - h > 0.2: both(l.p(s0), l.p(s1), l.n, top, h + 0.1)
        D = two / 2
        if two:
            for s, w in ((s0, l.E), (s1, l.W)): k.face(part, [l.P(s, -D, y0), l.P(s, D, y0), l.P(s, D, h), l.P(s, -D, h)], col, w)
            k.face(part, [l.P(s0, -D, h), l.P(s1, -D, h), l.P(s1, D, h), l.P(s0, D, h)], col, (0, 0, -1))
        x = s1
    return l


def passage(poly, y0, y1, along, ceil, face, col=0xb9b2a4, floor=0x938a85, part='lit concrete', top=9.4, fpart='lit slabs'):
    """A short way through a wall or under a ring: its sides and its ceiling, from one face of the wall to the other (`face`: from, to along
    `along`, 0 u, 1 v); its floor reaches out past them. y0, y1: the floor at the two ends."""
    a = poly.bounds; lo, hi = (a[0], a[2]) if along == 0 else (a[1], a[3]); plane = lambda u, v: y0 + (y1 - y0) * ((u if along == 0 else v) - lo) / (hi - lo)
    hall(poly, None, ceil=None, plane=plane); k = kit('in')
    if not face: tiles(k, fpart, poly, plane, 1.4, floor, 1); return      # (a wall no thicker than its opening's own reveal)
    q = poly.intersection(R(face[0], -999, face[1], 999) if along == 0 else R(-999, face[0], 999, face[1]))
    hall(q, fpart, floor, col, 1.4, plane=plane, csize=1.9, cpart=part, cy=ceil); tiles(k, fpart, poly.difference(q), plane, 1.4, floor, 1)
    for s in sides(list(q.exterior.coords[:-1])):
        if abs(s.d[along]) < 0.75: continue
        l = Line(s.a, s.b, s.I[:2]); inner(k, l, 0, l.L, min(y0, y1) - 0.1, ceil, part, col, 1.8); both(s.a, s.b, s.n, top)


# ---------------------------------------------------------------- levels inside: a gallery, a footbridge, a ramp
def block_at(u, v, hu, hv, top, low, way=(1, 0)):
    """A thing that stops a car on one level only: between the heights low and top."""
    d, n = way, (-way[1], way[0]); c = [(u + d[0] * a * hu + n[0] * b * hv, v + d[1] * a * hu + n[1] * b * hv) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for l in sides(c): wall(l.a, l.b, l.n, top, low)


def deck(poly, y, thick=0.4, part='lit boards', col=0xb08a63, under=0xd8d3c8, edge=0x3a3e46, size=1.6, rail=(), way=None, k=None):
    """A level up in the hall that a car drives on: its boards, its under side, its edge. y: a height or a plane f(u, v).
    rail: the outline's sides (their numbers, as list(poly) goes) that have a railing."""
    k = k or kit('in'); P = [tuple(p) for p in poly]; f = flat(y); g = Polygon(P); H.decks.append(dict(p=P, y=y))
    tiles(k, part, g, y, size, col, 1, way); tiles(k, 'lit render', g, lambda u, v: f(u, v) - thick, size * 1.6, under, -1, way)
    for i, l in enumerate(sides(P)):
        n = max(1, round(l.L / 2.0)); Y = lambda s, d=0.0: (*l.p(s), f(*l.p(s)) + d)
        for j in range(n): a, b = l.L * j / n, l.L * (j + 1) / n; k.face('lit render', [Y(a, -thick), Y(b, -thick), Y(b, 0.05), Y(a, 0.05)], edge, l.N)
        if i in rail: railing(l, f, k)


def railing(l, f, k=None, h=1.05, glass=True, col=0x2b2e35, solid=True, inset_=0.06, tall=1.1):
    """A railing along a line on a deck whose height is f(u, v): glass between slim posts; it stops a car on the deck, not one under it."""
    k = k or kit('in'); f = flat(f); n = max(1, round(l.L / 1.9)); Q = lambda s, d: (*l.p(s, -inset_), f(*l.p(s)) + d)
    for j in range(n):
        a, b = l.L * j / n, l.L * (j + 1) / n
        if glass: kit('near').face('clear', [Q(a, 0.08), Q(b, 0.08), Q(b, h - 0.06), Q(a, h - 0.06)], 0x5a6f74, l.N)
        else:
            for t in (0.3, 0.55, 0.8): k.bar('lit metal', Q(a, t * h), Q(b, t * h), 0.03, 0.03, col, 'az')
        k.bar('lit metal', Q(a, h), Q(b, h), 0.06, 0.06, col, 'az'); k.bar('lit metal', Q(a, 0), Q(a, h), 0.05, 0.05, col, 'az')
        if solid: y0, y1 = sorted((f(*l.p(a)), f(*l.p(b)))); both(l.p(a), l.p(b), l.n, y1 + tall, y0 - 0.5)


# ---------------------------------------------------------------- round things
def dome(k, part, c, S, rs, n, col, a0=0.0, a1=2 * math.pi, inside=True, lit=False):
    """A shell of turning round c whose height is S(r): rings at rs, n spokes; from inside or outside."""
    q = lambda i, r: (lambda a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), S(r)))(a0 + (a1 - a0) * i / n)
    for i in range(n):
        for j, (r0, r1) in enumerate(zip(rs, rs[1:])):
            P = [q(i, r0), q(i, r1), q(i + 1, r1), q(i + 1, r0)] if r0 > 1e-6 else [q(i, r0), q(i, r1), q(i + 1, r1)]
            a = a0 + (a1 - a0) * (i + 0.5) / n; dy = S(r1) - S(r0); m = (-dy * math.cos(a), -dy * math.sin(a), r1 - r0)
            m = m if m[2] > 0 or (m[2] == 0 and dy < 0) else tuple(-e for e in m)
            k.face(part, P, col(i, j) if callable(col) else col, tuple(-e for e in m) if inside else m, lit)


def ball(k, u, v, y, r, col, n=12, m=7, part='lit render', lit=False):
    q = lambda i, j: (lambda a, t: (u + r * math.sin(t) * math.cos(a), v + r * math.sin(t) * math.sin(a), y - r * math.cos(t)))(2 * math.pi * i / n, math.pi * j / m)
    for i in range(n):
        for j in range(m):
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; P = P[1:] if j == 0 else P[:3] if j == m - 1 else P; M = [sum(p[e] for p in P) / len(P) for e in range(3)]
            k.face(part, P, col(i / n, (j + 0.5) / m) if callable(col) else col, (M[0] - u, M[1] - v, M[2] - y), lit)


def loft(k, part, S, col, caps=True, lit=False):
    """A body through sections S: [[(u, v, y) ...] ...], each a closed ring of as many points."""
    n = len(S[0]); C = [tuple(sum(p[e] for p in s) / n for e in range(3)) for s in S]
    for j, (a, b) in enumerate(zip(S, S[1:])):
        c = tuple((x + y) / 2 for x, y in zip(C[j], C[j + 1]))
        for i in range(n):
            P = [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]; m = tuple(sum(p[e] for p in P) / 4 - c[e] for e in range(3))
            k.face(part, P, col(i, j) if callable(col) else col, m, lit)
    if caps:
        for s, o in ((S[0], C[1]), (S[-1], C[-2])):
            c = tuple(sum(p[e] for p in s) / n for e in range(3))
            for i in range(n): k.face(part, [s[i], s[(i + 1) % n], c], col(i, 0) if callable(col) else col, tuple(c[e] - o[e] for e in range(3)), lit)


def lamp_at(u, v, y, power): H.lamps.append((u, v, y, power))
def pendant(k, u, v, y, up, r=0.42, col=0xfff0d6, power=30.0, shade=0x2b2e35):
    """A lamp under a round shade on its wire."""
    k.lathe('lit metal', u, v, [(r, y), (r * 0.8, y + 0.16), (0.09, y + 0.42), (0.06, y + 0.5)], shade, 12, cap=False); k.face('lamp', [(u + r * 0.9 * math.cos(t), v + r * 0.9 * math.sin(t), y + 0.02) for t in (0.4, 1.97, 3.54, 5.11)], col, (0, 0, -1), lit=True)
    k.bar('lit render', (u, v, y + 0.45), (u, v, up), 0.03, 0.03, STEEL, 'az'); H.lamps.append((u, v, y - 0.15, power))


def leaf_open(k, line, s, w, y0, y1, col=0x6b4a34, part='lit wood', turn=1, th=0.1, panels_=3):
    """A door's leaf standing open: hinged at s on the line, turned a right angle in (turn -1: out)."""
    a, b = line.p(s), line.p(s, -w * turn); l = Line(a, b, line.d); l.block(k, part, 0, w, -th / 2, th / 2, y0, y1, col, 'b'); h = (y1 - y0 - 0.3) / panels_
    for i in range(panels_):
        for o in (th / 2 + 0.012, -th / 2 - 0.012): Line(l.p(0, o), l.p(w, o), l.n if o > 0 else l.I[:2]).sheet(k, part, 0.16, w - 0.16, y0 + 0.2 + i * h, y0 + 0.08 + (i + 1) * h, dim(col, 0.82))
    both(a, b, l.n, y1 - 0.1)


def pews(k, u0, u1, v0, v1, step=1.15, col=0x7a5a40, face=-1, y=None):
    """Rows of pews from u0 to u1, one behind another from v0 to v1, looking to -v (face 1: to +v). A car stops at their block's sides."""
    y = H.floor if y is None else y
    for v in np.arange(v0 + 0.5, v1 - 0.3, step):
        k.box('lit wood', u0, u1, v - 0.2, v + 0.2, y + 0.42, y + 0.48, col, ''); b = v - face * 0.24; k.box('lit wood', u0, u1, b - 0.03, b + 0.03, y + 0.2, y + 0.95, col, 'b')
        for u in (u0, u1): k.box('lit wood', u - 0.04, u + 0.04, v - 0.3, v + 0.3, y, y + 0.98, dim(col, 0.88), 'b')
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, y + 1.0)


def chandelier(k, u, v, y, r, up, tiers=2, col=0xc9a04e, power=60.0, n=12):
    """A crown of candles on a chain."""
    for t in range(tiers):
        q, z = r * (1 - 0.42 * t), y + 0.75 * t; m = max(6, n - 4 * t)
        for i in range(m):
            a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m; p = (u + q * math.cos(a), v + q * math.sin(a)); s = (u + q * math.cos(b), v + q * math.sin(b))
            k.bar('lit metal', (*p, z), (*s, z), 0.07, 0.09, col, 'az'); k.box('lamp', p[0] - 0.045, p[0] + 0.045, p[1] - 0.045, p[1] + 0.045, z + 0.06, z + 0.34, 0xffe9c0, 'b')
            if i % 2 == 0: k.bar('lit metal', (*p, z), (u, v, z + 0.6), 0.04, 0.04, col, 'az')
    k.lathe('lit metal', u, v, [(0.05, y - 0.3), (0.2, y - 0.1), (0.08, y + 0.2), (0.08, y + 0.75 * tiers + 0.2)], col, 8); k.bar('lit render', (u, v, y + 0.75 * tiers), (u, v, up), 0.04, 0.04, 0x4a4038, 'az'); H.lamps.append((u, v, y - 1.4, power * 0.6)); H.lamps.append((u, v, y + 0.75 * tiers + 1.2, power * 0.4))


def picture(k, line, s, y, w, h, cols, frame=0xb08d4a, o=0.03):
    """A painting on a wall: soft bands of its colours in a gilded frame."""
    line.block(k, 'lit wood', s - w / 2 - 0.09, s + w / 2 + 0.09, 0, o + 0.05, y - 0.09, y + h + 0.09, frame, 'i'); m = len(cols)
    for i in range(m): line.sheet(k, 'lit render', s - w / 2, s + w / 2, y + h * i / m, y + h * (i + 1) / m, lambda u, v, z, i=i: mixed(cols[i], cols[min(m - 1, i + 1)], (z - y - h * i / m) / (h / m)), o + 0.06)


class Turn:
    """A kit in a frame of its own (a boat, an aeroplane, a gun): u along it, v across, turned by a round (u, v)."""
    def __init__(self, k, o=(0, 0), a=0.0): self.k, self.o, self.c, self.s = k, o, math.cos(a), math.sin(a)
    def P(self, u, v): return (self.o[0] + u * self.c - v * self.s, self.o[1] + u * self.s + v * self.c)
    def D(self, d): return (d[0] * self.c - d[1] * self.s, d[0] * self.s + d[1] * self.c, d[2])
    def face(self, part, pts, col, out, lit=False, uv=None): self.k.face(part, [(*self.P(p[0], p[1]), p[2]) for p in pts], col, self.D(out), lit, uv)
    def bar(self, part, a, b, w, h, col, skip=''): self.k.bar(part, (*self.P(a[0], a[1]), a[2]), (*self.P(b[0], b[1]), b[2]), w, h, col, skip)
    def tube(self, part, path, r, col, n=6): self.k.tube(part, [(*self.P(p[0], p[1]), p[2]) for p in path], r, col, n)
    def box(self, part, u0, u1, v0, v1, y0, y1, col, skip='b', lit=False):
        for q, out, pts in (('w', (-1, 0, 0), [(u0, v0, y0), (u0, v1, y0), (u0, v1, y1), (u0, v0, y1)]), ('e', (1, 0, 0), [(u1, v0, y0), (u1, v1, y0), (u1, v1, y1), (u1, v0, y1)]), ('n', (0, -1, 0), [(u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1)]),
                            ('s', (0, 1, 0), [(u0, v1, y0), (u1, v1, y0), (u1, v1, y1), (u0, v1, y1)]), ('b', (0, 0, -1), [(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)]), ('t', (0, 0, 1), [(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)])):
            if q not in skip: self.face(part, pts, col, out, lit)


# ---------------------------------------------------------------- arches and vaults
def arched(l, y0, y1, gaps, part, col, th=0.0, k=None, size=2.2, rows=(1.4, 2.8), solid=True, top=None, n=10, soffit=None, foot=None):
    """A wall inside along a line, seen from l.n, with round-headed openings: gaps [(from, to, the springing's height, the head's rise)]. th: how deep
    the openings go back from its face (their reveals drawn). y1: a height or f(u, v)."""
    k = k or kit('in'); top_ = lambda s: y1(*l.p(s)) if callable(y1) else y1; hi = max(top_(l.L * i / 12) for i in range(13)); top = hi if top is None else top; x = 0.0; c2 = col if soffit is None else soffit
    for s0, s1, sp, rise in [*sorted(gaps), (l.L, l.L, 0, 0)]:
        if s0 - x > 0.02:
            inner(k, l, x, s0, y0, y1, part, col, size, rows)
            if foot: l.block(k, 'lit render', x, s0, 0, 0.04, y0, y0 + foot[0], foot[1], 'azbi')
            if solid: both(l.p(x), l.p(s0), l.n, top)
        if s1 <= s0: break
        m, h = (s0 + s1) / 2, (s1 - s0) / 2; A = [(m - h * math.cos(math.pi * i / n), sp + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (a, ya), (b, yb) in zip(A, A[1:]):
            k.face(part, [l.P(a, 0, ya), l.P(b, 0, yb), l.P(b, 0, top_(b)), l.P(a, 0, top_(a))], col, l.N)
            if th: k.face(part, [l.P(a, 0, ya), l.P(b, 0, yb), l.P(b, -th, yb), l.P(a, -th, ya)], c2, tuple(-q for q in ((a + b) / 2 - m) * np.array(l.E) + np.array((0, 0, max(0.3, (ya + yb) / 2 - sp)))))
        if th:
            for s, w in ((s0, l.E), (s1, l.W)): k.face(part, [l.P(s, -th, y0), l.P(s, 0, y0), l.P(s, 0, sp), l.P(s, -th, sp)], c2, w)
        if solid: both(l.p(s0), l.p(s1), l.n, top, sp + rise * 0.6)
        x = s1
    return l


def barrel(k, a, b, r, y, part, col, n=12, step=2.0, rise=None):
    """A round vault over the way from a to b (its axis), r half its width, springing at y; col: a colour or f(along, round it)."""
    l = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); m = max(1, round(l.L / step)); h = rise or r; q = lambda s, i: l.P(s, -r * math.cos(math.pi * i / n), y + h * math.sin(math.pi * i / n))
    for j in range(m):
        s0, s1 = l.L * j / m, l.L * (j + 1) / m
        for i in range(n):
            t = math.pi * (i + 0.5) / n; k.face(part, [q(s0, i), q(s1, i), q(s1, i + 1), q(s0, i + 1)], col(j, i) if callable(col) else col, (l.n[0] * math.cos(t), l.n[1] * math.cos(t), -math.sin(t)))


def lunette(k, l, s, r, y, part, col, o=0.0, n=12, rise=None, base=None):
    """The half round end of a vault on a wall: springing at y round s, r half its width; base: it reaches down to that height."""
    h = rise or r; A = [(s - r * math.cos(math.pi * i / n), y + h * math.sin(math.pi * i / n)) for i in range(n + 1)]; b = y if base is None else base
    for (a, ya), (c, yc) in zip(A, A[1:]): k.face(part, [p for p in (l.P(a, o, b), l.P(c, o, b), l.P(c, o, yc), l.P(a, o, ya)) if True], col, l.N)


def stained(k, l, s, w, y0, y1, cols, o=0.04, bar=0x4a3f46, n=3, rows=None, power=0.0, head=True):
    """A round-headed window of coloured glass seen from inside, with the evening behind it: panes in their leads (lit), a white reveal round it."""
    r = w / 2; sp = y1 - r if head else y1; m = rows or max(2, round((sp - y0) / 0.7)); rnd = np.random.default_rng(int(abs(s * 97 + y0 * 13 + l.a[0] * 7 + l.a[1] * 31)) % 9999); X = lambda i: s - r + w * i / n
    for j in range(m):
        for i in range(n): l.sheet(k, 'lamp', X(i), X(i + 1), y0 + (sp - y0) * j / m, y0 + (sp - y0) * (j + 1) / m, dim(cols[int(rnd.integers(len(cols)))], 0.8 + 0.2 * rnd.random()), o, True)
    if head:
        A = [math.pi * i / 8 for i in range(9)]
        for i, (a, b) in enumerate(zip(A, A[1:])): k.face('lamp', [l.P(s, o, sp), l.P(s - r * math.cos(a), o, sp + r * math.sin(a)), l.P(s - r * math.cos(b), o, sp + r * math.sin(b))], dim(cols[i % len(cols)], 0.92), l.N, True)
        for a in A[2:-1:2]: k.bar('lit metal', l.P(s, o + 0.02, sp), l.P(s - r * math.cos(a), o + 0.02, sp + r * math.sin(a)), 0.04, 0.04, bar, 'az')
    for i in range(n + 1): l.block(k, 'lit metal', X(i) - 0.025, X(i) + 0.025, o, o + 0.05, y0, sp, bar, 'tbi')
    for j in range(m + 1): l.block(k, 'lit metal', s - r, s + r, o, o + 0.045, y0 + (sp - y0) * j / m - 0.02, y0 + (sp - y0) * j / m + 0.02, bar, 'azi')
    if power: H.lamps.append((*l.p(s, 0.8), (y0 + y1) / 2, power))


# ---------------------------------------------------------------- where people wait for something to leave: a terminal, a station
def glassy(k, a, b, in_, sill, head, top, gaps=(), step=3.0, col=WHITE, solid=False):
    """An outer wall seen from inside: a sill, glass one looks out of, a band over it. in_: into the room; gaps [(from, to)] left open."""
    l = Line(a, b, in_); x = 0.0
    for s0, s1 in [*sorted(gaps), (l.L, l.L)]:
        if s0 - x > 0.1:
            inner(k, l, x, s0, H.floor, sill, 'lit render', col, 2.6, ()); inner(k, l, x, s0, head, top, 'lit render', col, 2.6, ()) if top - head > 0.05 else None
            l.block(k, 'lit render', x, s0, 0, 0.14, sill - 0.05, sill, 0xb9b2a6, 'azbi'); n = max(1, round((s0 - x) / step))
            for i in range(n + 1): s = x + (s0 - x) * i / n; l.block(k, 'lit render', max(x, s - 0.05), min(s0, s + 0.05), -0.12, 0.05, sill, head, STEEL, 'tb')
            kit('near').face('clear', [l.P(x, -0.05, sill), l.P(s0, -0.05, sill), l.P(s0, -0.05, head), l.P(x, -0.05, head)], 0x5a6f74, l.N)
            if solid: both(l.p(x), l.p(s0), l.n, top)
        x = s1
    return l


def seats(k, u, v, way, n=6, col=0x4a5262, twin=True):
    """A row of seats, back to back with another."""
    l = Line((u - way[0] * n * 0.29, v - way[1] * n * 0.29), (u + way[0] * n * 0.29, v + way[1] * n * 0.29), (-way[1], way[0]))
    for g in (1, -1) if twin else (1,):
        for i in range(n): a = i * 0.58 + 0.03; l.block(k, 'lit render', a, a + 0.52, *sorted((g * 0.1, g * 0.62)), H.floor + 0.38, H.floor + 0.45, col, 'b'); l.block(k, 'lit render', a, a + 0.52, *sorted((g * 0.04, g * 0.11)), H.floor + 0.45, H.floor + 0.86, dim(col, 0.9), 'b')
    l.block(k, 'lit render', 0.1, l.L - 0.1, -0.05, 0.05, H.floor + 0.28, H.floor + 0.36, STEEL); [l.block(k, 'lit render', s, s + 0.07, -0.4 if twin else 0, 0.4, H.floor, H.floor + 0.3, STEEL, 'tb') for s in (0.5, l.L - 0.57)]; post(u, v, l.L / 2, 0.64 if twin else 0.4, H.floor + 1.0, way)


def sign(k, u, v, y, text, h, col, ink=0xffffff, way=(0, 1), up=None):
    """A lit board hung across a way, read from both sides."""
    w = width(text, h, BOLD) + 0.7
    for g in (1, -1): l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (way[1] * g, -way[0] * g)); l.block(k, 'lit render', 0, w, 0, 0.07, y, y + h * 1.8, col, 'i'); letters(k, l, w / 2, y + h * 0.4, text, h, ink, 0.09, 'lamp', 0, BOLD, True)
    for a in (-0.42, 0.42): p = (u + way[0] * w * a, v + way[1] * w * a); k.bar('lit render', (*p, y + h * 1.8), (*p, up or H.ceil), 0.03, 0.03, STEEL, 'az')


CASES = (0x35404f, 0x8d3f3a, 0x2c2e36, 0x55708f, 0xb8653f, 0x6e8c6c, 0xc9b28f, 0x7b5f86)
def case(k, u, v, y, t):
    c, s = math.cos(t), math.sin(t); w, d, h = rnd.choice(((0.62, 0.3, 0.42), (0.72, 0.42, 0.32), (0.5, 0.26, 0.36))); l = Line((u - c * w / 2, v - s * w / 2), (u + c * w / 2, v + s * w / 2), (-s, c)); l.block(k, 'lit render', 0, w, -d / 2, d / 2, y, y + h, rnd.choice(CASES), 'b')


# ---------------------------------------------------------------- a place's own painted picture (artkit.py): pieces of it laid on walls, vaults and floors
def art(name): H.art = name; PART[0] = f'lit art {name}'; parts.GRAIN[PART[0]] = 1.0                   # (its corners' places are in the picture, 0 to 1)
PART = ['']
def bit(r, x, y, w, h): return (r[0] + x, r[1] + y, w, h)                  # (a piece of a piece)
def lay(P, r, w, h, k=None, step=1.7, lit=False, tint=0xffffff, out=None, a=(0.0, 1.0), b=(0.0, 1.0)):
    """A piece r of the picture over a surface P(a, b): a from its left (0) to its right (1), b from its foot (0) to its top (1); w, h: about how many metres. a, b: only so much of it."""
    k = k or kit('in'); n, m = max(1, round(w * (a[1] - a[0]) / step)), max(1, round(h * (b[1] - b[0]) / step)); uv = lambda s, t: ((r[0] + r[2] * s) / 1024, (r[1] + r[3] * (1 - t)) / 1024); col = parts.PAINT if tint == 0xffffff else tint
    for i in range(n):
        for j in range(m):
            q = [(a[0] + (a[1] - a[0]) * x / n, b[0] + (b[1] - b[0]) * y / m) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; p = [P(*c) for c in q]
            o = out(*[sum(c[z] for c in q) / 4 for z in (0, 1)]) if callable(out) else out
            k.face(PART[0], p, col, o, lit, uv=[uv(*c) for c in q])
def paint(l, s0, s1, y0, y1, r, o=0.03, wm=None, hm=None, k=None, step=1.7, lit=False, tint=0xffffff, up=False):
    """A piece of the picture on a line's wall. wm, hm: how wide and high it is by itself, repeated from the left and from the foot (up: from the top)."""
    W, L = s1 - s0, y1 - y0; wm, hm = wm or W, hm or L; S = lambda x: s0 + x if l.r else s1 - x
    for i in range(math.ceil(W / wm - 0.01)):
        for j in range(math.ceil(L / hm - 0.01)):
            x0, z0 = i * wm, (y1 - (j + 1) * hm if up else y0 + j * hm); a = (0.0, min(1.0, (W - x0) / wm)); b = (max(0.0, (y0 - z0) / hm), 1.0) if up else (0.0, min(1.0, (y1 - z0) / hm))
            lay(lambda p, q, x0=x0, z0=z0: l.P(S(x0 + p * wm), o, z0 + q * hm), r, wm, hm, k, step, lit, tint, l.N, a, b)
def paint_shape(l, s, y, w, h, r, pts, o=0.03, k=None, lit=False, back=None):
    """Only a part of a piece, inside corners given in shares of it [(a, b) ...] round a middle one: what is not a rectangle (a gable, a cross). s its middle, y its foot. back: a colour for its rim, that far back (m)."""
    k = k or kit('in'); f = lambda a, b: l.P(s + (a - 0.5) * w * (1 if l.r else -1), o, y + b * h); uv = lambda a, b: ((r[0] + r[2] * a) / 1024, (r[1] + r[3] * (1 - b)) / 1024); c = pts[0]
    for a, b in zip(pts[1:], pts[2:]): k.face(PART[0], [f(*c), f(*a), f(*b)], parts.PAINT, l.N, lit, uv=[uv(*c), uv(*a), uv(*b)])
    if back:
        d = np.array(l.N) * back[1]
        for a, b in zip(pts[1:], pts[2:]):
            p, q = f(*a), f(*b); e = np.array(q) - np.array(p); m = (np.array(p) + np.array(q)) / 2 - np.array(f(*c)); n = np.cross(e, np.array(l.N)); n = n if n @ m > 0 else -n
            if np.linalg.norm(e) > 0.02: k.face('lit wood', [p, q, tuple(np.array(q) - d), tuple(np.array(p) - d)], back[0], tuple(n))
