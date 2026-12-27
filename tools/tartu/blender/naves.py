"""What the insides of churches, stations, castles and old halls are made of (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every city ... and
make them possible to drive into"): vaults, domes, walls with arched openings and windows, pillars, pews, altars, organs, chandeliers. On top of halls.py, whose
frame, light, walls and files these are; a recipe says `from naves import *` and has both.

    begin('uspenski', (x, z), (x, z), OUT, floor, ceil, head, top, city='hel')
    k = kit('in'); W = Line((0, 0), (0, 20), (1, 0))                       # (a wall that looks along +u)
    face(k, 'lit render', W, sheet(0, 20, 1, 12).difference(arch(10, 4, 1, 8)), 2.2, 0xf0e8d8)
    window(k, W, arch(10, 4, 5, 8), 0.8)
    barrel(k, (0, 10), (30, 10), 10, 12, 6, 0xf4efe4)
    end()"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import halls
from halls import *                                                       # noqa: F401,F403
from halls import H, Line, bench, convexes, dim, kit, mixed, post, rnd, sides, wall, both  # noqa: F401

DUSK, DUSK2 = 0x6f86ad, 0x9aa6c4                                            # (what stands in a window seen from inside: the evening)
BRASS, WAX, INK = 0xc9a24e, 0xfff0d0, 0x2f2d2f


# ---------------------------------------------------------------- shapes on a wall: s along it, y up it
def sheet(s0, s1, y0, y1): return box(s0, y0, s1, y1)
def arch(s, w, y0, spring, rise=None, n=12, pointed=False):
    """An opening w wide round s, its sides up to `spring`, a round (or pointed) head `rise` high over them."""
    r = w / 2 if rise is None else rise; P = [(s - w / 2, y0), (s - w / 2, spring)]
    if pointed:
        for side in (-1, 1):
            Q = [(s + side * w / 2 * math.cos(t) ** 1.0, spring + r * math.sin(t) ** 0.8) for t in (np.arange(1, n // 2) / (n // 2) * math.pi / 2)]; P += Q if side < 0 else [(s, spring + r), *Q[::-1]]
    else: P += [(s - w / 2 * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(1, n)]
    return Polygon([*P, (s + w / 2, spring), (s + w / 2, y0)])
def disc(s, y, r, n=16): return Polygon([(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


def face(k, part, line, shape, size, col, o=0.0, lit=False, back=False, up=False):
    """A stretch of wall of any outline, in squares small enough for its light (back: seen from behind; up: its boards stand)."""
    N = line.I if back else line.N; size *= 3 if part.startswith('lit') else 1      # (its light is a picture's: lightmap.py)
    for g in getattr(shape, 'geoms', [shape]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.01: continue
        a0, b0, a1, b1 = g.bounds; nu, nv = max(1, math.ceil((a1 - a0) / size)), max(1, math.ceil((b1 - b0) / size))
        for i in range(nu):
            for j in range(nv):
                c = g.intersection(box(a0 + (a1 - a0) * i / nu, b0 + (b1 - b0) * j / nv, a0 + (a1 - a0) * (i + 1) / nu, b0 + (b1 - b0) * (j + 1) / nv))
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.002: continue
                    for m in convexes(r.simplify(0.002)):
                        p = [line.P(s, o, y) for s, y in m]
                        T = [(y, s) for s, y in m]
                        for n in range(1, len(p) - 1, 2): J = [0, n, n + 1] + ([n + 2] if n + 2 < len(p) else []); k.face(part, [p[j] for j in J], col, N, lit, [T[j] for j in J] if up else None)


def painted(k, name, r, line, shape, o, step=2.4, lit=False, size=1024):
    """The piece r (x, y, wide, high, in dots) of a hall's painted sheet `<name>art.webp`, laid over a field of any outline, the right way round for who looks at it."""
    part = f'lit art {name}'; parts.GRAIN[part] = 1.0; a0, b0, a1, b1 = shape.bounds; w, h = a1 - a0, b1 - b0; a, b = line.P(a0, o, b0), line.P(a1, o, b0); turn = (b[0] - a[0]) * line.n[1] - (b[1] - a[1]) * line.n[0] < 0
    uv = lambda s, y: ((r[0] + r[2] * (1 - (s - a0) / w if turn else (s - a0) / w)) / size, (r[1] + r[3] * (1 - (y - b0) / h)) / size); nu, nv = max(1, round(w / step)), max(1, round(h / step))
    for i in range(nu):
        for j in range(nv):
            c = shape.intersection(box(a0 + w * i / nu, b0 + h * j / nv, a0 + w * (i + 1) / nu, b0 + h * (j + 1) / nv))
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type != 'Polygon' or g.area < 0.0005: continue
                for m in convexes(g.simplify(0.002)):
                    for n in range(1, len(m) - 1, 2): J = [0, n, n + 1] + ([n + 2] if n + 2 < len(m) else []); k.face(part, [line.P(m[q][0], o, m[q][1]) for q in J], parts.PAINT, line.N, lit, uv=[uv(*m[q]) for q in J])


def reveal(k, line, shape, o, deep, col, part='lit render', foot=True):
    """The sides of an opening, `deep` into the wall behind its face at o."""
    P = list(shape.exterior.coords)[:-1]; c = shape.centroid; y0 = shape.bounds[1]
    for a, b in zip(P, P[1:] + P[:1]):
        if not foot and abs(a[1] - y0) < 1e-3 and abs(b[1] - y0) < 1e-3: continue
        ds, dy = b[0] - a[0], b[1] - a[1]; n = (dy, -ds); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if n[0] * (c.x - m[0]) + n[1] * (c.y - m[1]) < 0: n = (-n[0], -n[1])
        k.face(part, [line.P(a[0], o, a[1]), line.P(b[0], o, b[1]), line.P(b[0], o - deep, b[1]), line.P(a[0], o - deep, a[1])], col, (line.d[0] * n[0], line.d[1] * n[0], n[1]))
def band(k, line, shape, w, col, o=0.0, thick=0.08, part='lit render', open_foot=True):
    """A moulding w wide round an opening's sides and head."""
    y0 = shape.bounds[1]; big = shape.buffer(w, join_style=2, mitre_limit=3); r = big.difference(shape)
    if open_foot: r = r.intersection(box(-999, y0, 9999, 999))
    face(k, part, line, r, 3.0, col, o + thick); reveal_out(k, line, big if not open_foot else big.intersection(box(-999, y0, 9999, 999)), o, thick, col, part)
def reveal_out(k, line, shape, o, thick, col, part='lit render'):
    P = list(shape.exterior.coords)[:-1]; c = shape.centroid
    for a, b in zip(P, P[1:] + P[:1]):
        ds, dy = b[0] - a[0], b[1] - a[1]; n = (dy, -ds); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if n[0] * (c.x - m[0]) + n[1] * (c.y - m[1]) > 0: n = (-n[0], -n[1])
        k.face(part, [line.P(a[0], o, a[1]), line.P(b[0], o, b[1]), line.P(b[0], o + thick, b[1]), line.P(a[0], o + thick, a[1])], col, (line.d[0] * n[0], line.d[1] * n[0], n[1]))


def window(k, line, shape, deep=0.5, col=WHITE, o=0.0, bars=(3, 4), bar=0xe9e4da, tone=(DUSK, DUSK2), thick=0.07, glow=0.0, part='lit render'):
    """A window in a wall seen from inside: its reveal, the evening in it, its bars. bars: panes across and up; glow: what light it gives."""
    reveal(k, line, shape, o, deep, col, part); a0, b0, a1, b1 = shape.bounds
    face(k, 'lamp', line, shape, max(1.2, (b1 - b0) / 3), lambda u, v, y: mixed(tone[1], tone[0], min(1, max(0, (y - b0) / (b1 - b0)))), o - deep, True)
    for i in range(1, bars[0]):
        s = a0 + (a1 - a0) * i / bars[0]; g = shape.intersection(LineString([(s, b0 - 1), (s, b1 + 1)]))
        if g.length > 0.2: line.block(k, 'lit render', s - thick / 2, s + thick / 2, o - deep, o - deep + 0.08, g.bounds[1], g.bounds[3], bar, 'itb')
    for j in range(1, bars[1]):
        y = b0 + (b1 - b0) * j / bars[1]; g = shape.intersection(LineString([(a0 - 1, y), (a1 + 1, y)]))
        if g.length > 0.2: line.block(k, 'lit render', g.bounds[0], g.bounds[2], o - deep, o - deep + 0.07, y - thick / 2, y + thick / 2, bar, 'iaz')
    if glow: H.lamps.append((*line.p((a0 + a1) / 2, o + 0.3), (b0 + b1) / 2, glow))


def splay(k, line, big, small, deep, col, part='lit render', o=0.0, bars=(2, 3), bar=0x6a5a4a, tone=(0x7f9ac0, 0xdfe9ea), glow=1.6, thick=0.05):
    """A window at the back of a thick wall: a niche that narrows from the opening `big` to the window `small`, both an arch() with as many points."""
    A, B = [list(g.exterior.coords)[:-1] for g in (big, small)]; c = big.centroid
    if Polygon(A).exterior.is_ccw != Polygon(B).exterior.is_ccw: B = B[::-1]
    for i in range(len(A)):
        a, b, e, f = A[i], A[(i + 1) % len(A)], B[(i + 1) % len(A)], B[i]; ds, dy = b[0] - a[0], b[1] - a[1]; n = (dy, -ds); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = n if n[0] * (c.x - m[0]) + n[1] * (c.y - m[1]) > 0 else (-n[0], -n[1])
        P = [line.P(a[0], o, a[1]), line.P(b[0], o, b[1]), line.P(e[0], o - deep, e[1]), line.P(f[0], o - deep, f[1])]; k.face(part, P, col, (line.d[0] * n[0] + line.n[0] * 0.3, line.d[1] * n[0] + line.n[1] * 0.3, n[1]))
    window(k, line, small, 0.12, col, o - deep, bars, bar, tone, thick, 0.0, part); q = big.bounds; H.lamps.append((*line.p((q[0] + q[2]) / 2, o - 0.2), (q[1] + q[3]) / 2, glow))


# ---------------------------------------------------------------- vaults and domes, seen from below
def barrel(k, a, b, half, y, rise, col, n=14, step=2.2, part='lit render', ribs=0.0, ribcol=None, pointed=False, holes=()):
    """A vault along the line from a to b, `half` wide to each side, springing at y. ribs: an arch under it every so many metres; holes: stretches (s0, s1) left open.
    A part that is laid in stones (limestone, brick) has them in even rows round it."""
    l = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); m = max(1, round(l.L / step))
    q = lambda t: (-half * math.cos(math.pi * t), y + rise * (math.sin(math.pi * t) if not pointed else (1 - abs(2 * t - 1) ** 1.6)))
    way = [0.0]; [way.append(way[-1] + math.dist(q(j / n), q((j + 1) / n))) for j in range(n)]
    for i in range(m):
        s0, s1 = l.L * i / m, l.L * (i + 1) / m
        if any(h0 < (s0 + s1) / 2 < h1 for h0, h1 in holes): continue
        for j in range(n):
            (o0, y0), (o1, y1) = q(j / n), q((j + 1) / n); w0, w1 = way[j], way[j + 1]
            k.face(part, [l.P(s0, o0, y0), l.P(s1, o0, y0), l.P(s1, o1, y1), l.P(s0, o1, y1)], col, (-l.n[0] * (o0 + o1) * 0.1, -l.n[1] * (o0 + o1) * 0.1, -1), uv=[(s0, w0), (s1, w0), (s1, w1), (s0, w1)])
    if ribs:
        for i in range(round(l.L / ribs) + 1):
            s = min(l.L - 0.25, max(0.25, l.L * i / round(l.L / ribs))); rib(k, l, s, 0.5, half, y, rise, ribcol or col, n, 0.25, part, q)
def lunettes(k, a, b, half, y, rise, col, shapes=((), ()), n=7, step=2.2, part='lit render', cheek=None):
    """Such a vault with windows up in it: `shapes` (s along it, y) for its two sides are cut out of it, and each opening's own small vault goes back level to the wall."""
    l = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); m = max(1, round(l.L / step)); up = lambda y_: math.asin(min(1.0, max(0.0, (y_ - y) / rise)))
    for e, S in zip((-1, 1), shapes):
        cut = unary_union([Polygon([(s, up(h)) for s, h in g.segmentize(0.6).exterior.coords]).buffer(0) for g in S]) if S else Polygon()
        for i in range(m):
            for j in range(n):
                c = box(l.L * i / m, math.pi / 2 * j / n, l.L * (i + 1) / m, math.pi / 2 * (j + 1) / n).difference(cut)
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.002: continue
                    for q in convexes(r.simplify(0.002)):
                        p = [l.P(s, e * half * math.cos(t), y + rise * math.sin(t)) for s, t in q]
                        for z in range(1, len(p) - 1, 2): k.face(part, [p[0], p[z], p[z + 1]] + ([p[z + 2]] if z + 2 < len(p) else []), col, (-e * l.n[0], -e * l.n[1], -1.2))
        for g in S:
            P = [p for p in g.segmentize(0.8).exterior.coords[:-1]]; c0 = g.centroid
            for p, q in zip(P, P[1:] + P[:1]):
                if max(p[1], q[1]) <= y + 0.01: continue
                d = (c0.x - (p[0] + q[0]) / 2, c0.y - (p[1] + q[1]) / 2); w = lambda z: half * math.cos(up(z[1]))
                k.face(part, [l.P(p[0], e * half, p[1]), l.P(q[0], e * half, q[1]), l.P(q[0], e * w(q), q[1]), l.P(p[0], e * w(p), p[1])], cheek or col, (l.d[0] * d[0], l.d[1] * d[0], d[1]))
def rib(k, l, s, w, half, y, rise, col, n=14, deep=0.25, part='lit render', q=None):
    q = q or (lambda t: (-half * math.cos(math.pi * t), y + rise * math.sin(math.pi * t))); f = 1 - deep / half; g = lambda t: (q(t)[0] * f, y + (q(t)[1] - y) * (1 - deep / max(rise, 0.1)))
    for j in range(n):
        a, b, c, d = q(j / n), q((j + 1) / n), g(j / n), g((j + 1) / n); s0, s1 = s - w / 2, s + w / 2
        k.face(part, [l.P(s0, c[0], c[1]), l.P(s1, c[0], c[1]), l.P(s1, d[0], d[1]), l.P(s0, d[0], d[1])], col, (-l.n[0] * c[0] * 0.1, -l.n[1] * c[0] * 0.1, -1))
        for z, e in ((s0, -1), (s1, 1)): k.face(part, [l.P(z, *a), l.P(z, *b), l.P(z, *d), l.P(z, *c)], dim(col, 0.96), (l.d[0] * e, l.d[1] * e, 0))
def lune(s0, s1, y, rise, n=14):
    """What closes a vault's end over y."""
    m, h = (s0 + s1) / 2, (s1 - s0) / 2; return Polygon([(m - h * math.cos(math.pi * i / n), y + rise * math.sin(math.pi * i / n)) for i in range(n + 1)])
def dome(k, u, v, r, y, rise, col, n=24, m=6, part='lit render', eye=0.0, up=1.0):
    """A dome from below: its foot r wide at y, `rise` high; eye: the radius of an opening at its top."""
    t0 = math.acos(min(1.0, eye / r)) if eye else math.pi / 2; q = lambda j: (r * math.cos(t0 * j / m), y + rise * math.sin(t0 * j / m))
    for j in range(m):
        (r0, y0), (r1, y1) = q(j), q(j + 1)
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c = (a + b) / 2; C = col(i, j) if callable(col) else col
            P = [(u + r0 * math.cos(a), v + r0 * math.sin(a), y0), (u + r0 * math.cos(b), v + r0 * math.sin(b), y0), (u + r1 * math.cos(b), v + r1 * math.sin(b), y1), (u + r1 * math.cos(a), v + r1 * math.sin(a), y1)]
            k.face(part, P if r1 > 0.02 else P[:3], C, (-math.cos(c), -math.sin(c), -0.6))
def drum(k, u, v, r, y0, y1, col, n=24, part='lit render', opens=(), deep=0.6, size=2.2, bars=(2, 5), tone=(DUSK, DUSK2), glow=0.0, inward=True):
    """A round wall seen from inside, `opens` windows (how many, how wide, from, to) round it."""
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p, q = (u + r * math.cos(a), v + r * math.sin(a)), (u + r * math.cos(b), v + r * math.sin(b)); c = (a + b) / 2; l = Line(p, q, (-math.cos(c), -math.sin(c)))
        s = sheet(0, l.L, y0, y1); w = opens and i % (n // opens[0]) == 0 and arch(l.L / 2, min(opens[1], l.L - 0.2), opens[2], opens[3] - min(opens[1], l.L - 0.2) / 2)
        face(k, part, l, s.difference(w) if w else s, size, col)
        if w: window(k, l, w, deep, dim(col, 0.96), bars=bars, tone=tone, glow=glow)
def bow(u, v, r, a0, a1, n):
    """The straight pieces of a round wall, each looking in, from the angle a0 to a1 (degrees, 0 along +u, 90 along +v)."""
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; p = [(u + r * math.cos(a), v + r * math.sin(a)) for a in A]
    return [Line(a, b, (u - (a[0] + b[0]) / 2, v - (a[1] + b[1]) / 2)) for a, b in zip(p, p[1:])]
def conch(k, u, v, r, y, rise, col, a0, a1, n=12, m=6, part='lit render'):
    """The half dome over such a wall."""
    for j in range(m):
        t0, t1 = (math.pi / 2 * q / m for q in (j, j + 1)); r0, y0, r1, y1 = r * math.cos(t0), y + rise * math.sin(t0), r * math.cos(t1), y + rise * math.sin(t1)
        for i in range(n):
            a, b = (math.radians(a0 + (a1 - a0) * q / n) for q in (i, i + 1)); c = (a + b) / 2; C = col(i, j) if callable(col) else col
            P = [(u + r0 * math.cos(a), v + r0 * math.sin(a), y0), (u + r0 * math.cos(b), v + r0 * math.sin(b), y0), (u + r1 * math.cos(b), v + r1 * math.sin(b), y1), (u + r1 * math.cos(a), v + r1 * math.sin(a), y1)]
            k.face(part, P if r1 > 0.02 else P[:3], C, (-math.cos(c), -math.sin(c), -0.7))
def pendentives(k, u, v, h, r, y0, y1, col, n=14, m=5, part='lit render'):
    """Between four round arches (h: half their square, springing at y0) and the round foot of a dome (r) at y1: the four corners of the ball that goes through all of them (n: into how many
    pieces the arches are cut, so the edges meet)."""
    f = (y1 - y0) / math.sqrt(2 * h * h - r * r); A = [math.atan(math.cos(math.pi * i / n)) for i in range(n // 2, -1, -1)]; A += [math.pi / 2 - a for a in A[-2::-1]]
    for e in range(4):
        def P(t, j): c, s = math.cos(t), math.sin(t); d = h / max(abs(c), abs(s)); d += (min(r, d) - d) * j / m; return (u + d * c, v + d * s, y0 + f * math.sqrt(max(0.0, 2 * h * h - d * d)))
        for a, b in zip(A, A[1:]):
            a, b = a + math.pi / 2 * e, b + math.pi / 2 * e
            for j in range(m):
                Q = [P(a, j), P(b, j), P(b, j + 1), P(a, j + 1)]
                if math.dist(Q[1], Q[2]) < 0.02: Q = [Q[0], Q[1], Q[3]]
                elif math.dist(Q[0], Q[3]) < 0.02: Q = Q[:3]
                if math.dist(Q[0], Q[2]) > 0.02: k.face(part, Q, col, (-math.cos((a + b) / 2), -math.sin((a + b) / 2), -0.8))


# ---------------------------------------------------------------- what stands in it
def pillar(k, u, v, r, y0, y1, col, part='lit render', cap=None, n=14, foot=0.35, high=None, stop=True):
    """A round pillar with its foot and its capital (cap: its colour)."""
    c, h = cap or col, high or r * 1.6; k.lathe(part, u, v, [(r * 1.35, y0), (r * 1.35, y0 + foot * 0.6), (r * 1.1, y0 + foot)], c, n, cap=False); m = max(2, round((y1 - h - y0 - foot) / 2.4))
    k.lathe(part, u, v, [(r * (1.04 - 0.14 * i / m), y0 + foot + (y1 - h - y0 - foot) * i / m) for i in range(m + 1)], col, n, cap=False)
    k.lathe(part, u, v, [(r * 0.9, y1 - h), (r * 1.05, y1 - h * 0.8), (r * 1.4, y1 - h * 0.25)], c, n, cap=False); k.box(part, u - r * 1.45, u + r * 1.45, v - r * 1.45, v + r * 1.45, y1 - h * 0.25, y1, c, 't')
    if stop: post(u, v, r * 1.15, r * 1.15, y1 - 0.1)
def pier(k, u, v, hu, hv, y0, y1, col, part='lit render', cap=None, foot=0.5, crown=0.5, stop=True, size=2.2, way=(1, 0)):
    """A square one, or a stretch of wall between two arches."""
    c = cap or col; l = Line((u - way[0] * hu, v - way[1] * hu), (u + way[0] * hu, v + way[1] * hu), (-way[1], way[0])); m = Line(l.p(hu, -hv), l.p(hu, hv), way)
    for a, L, o in ((l, 2 * hu, hv), (Line(l.b, l.a, l.I[:2]), 2 * hu, hv), (m, 2 * hv, hu), (Line(m.b, m.a, m.I[:2]), 2 * hv, hu)):
        face(k, part, a, sheet(0, L, y0 + foot, y1 - crown), size, col, o)
        for z0, z1, e in ((y0, y0 + foot, 0.08), (y1 - crown, y1, 0.1)): a.block(k, part, -e, L + e, o - 0.02, o + e, z0, z1, c, 'iaz' + ('b' if z0 == y0 else 't'))
    if stop: post(u, v, hu + 0.05, hv + 0.05, y1 - 0.1, way)


def pews(k, u0, u1, v0, v1, look=(0, -1), gap=0.95, col=0xa9835c, part='lit wood', high=0.95, stop=True, ends=None):
    """A block of benches from corner to corner, whoever sits in them looking `look`; a car stops at the block."""
    f = H.floor; along = (0, 1) if look[0] else (1, 0); a0, a1, b0, b1 = (v0, v1, u0, u1) if look[0] else (u0, u1, v0, v1); g = look[0] or look[1]; n = max(1, int((b1 - b0) / gap)); e = ends or dim(col, 0.8)
    for i in range(n):
        b = (b1 if g < 0 else b0) + g * -0.0 + (-(i + 0.5) if g < 0 else (i + 0.5)) * (b1 - b0) / n; p = (b, a0) if look[0] else (a0, b); q = (b, a1) if look[0] else (a1, b); l = Line(p, q, look)
        l.block(k, part, 0, l.L, -0.12, 0.28, f + 0.4, f + 0.46, col, 'bi'); l.block(k, part, 0, l.L, -0.2, -0.13, f + 0.1, f + high, col, 'b')
        for s in (0, l.L - 0.07): l.block(k, part, s, s + 0.07, -0.24, 0.3, f, f + high * 0.72, e, 'b')
    if stop: post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, f + high)
def chandelier(k, u, v, y, r, top, n=10, col=BRASS, power=1.0, tiers=1, step=0.75):
    """A ring of candles on its chain; more rings, each smaller, `step` over the last (under it: less than 0)."""
    for t in range(tiers):
        R, z = r * max(0.2, 1 - 0.42 * t), y + step * t; m = max(6, round(n * (1 - 0.35 * t)))
        for i in range(m):
            a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m; p, q = (u + R * math.cos(a), v + R * math.sin(a)), (u + R * math.cos(b), v + R * math.sin(b)); k.bar('lit metal', (*p, z), (*q, z), 0.06, 0.12, col, 'az')
            k.box('lamp', p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, z + 0.08, z + 0.34, WAX, '', True)
            if i % 2 == 0: k.bar('lit metal', (*p, z), (u, v, z + 0.6), 0.03, 0.03, col, 'az')
        H.lamps.append((u, v, z - 0.35, 5.0 * power)); H.lamps.append((u, v, z + 0.7, 2.2 * power))
    k.bar('lit metal', (u, v, y + 0.5), (u, v, top), 0.035, 0.035, INK, 'az')
def globes(k, u, v, y, top, r=0.32, n=1, spread=0.0, col=0xffe9c4, power=1.4, stem=INK):
    """One white globe, or a bunch, hanging."""
    for i in range(n):
        a = 2 * math.pi * i / n; p = (u + spread * math.cos(a), v + spread * math.sin(a)); k.lathe('lamp', *p, [(0.0, y - r), (r * 0.75, y - r * 0.66), (r, y), (r * 0.75, y + r * 0.66), (0.12, y + r)], col, 9, cap=False); k.bar('lit metal', (*p, y + r), (u, v, top) if spread else (*p, top), 0.03, 0.03, stem, 'az')
        for f in k.f[-36:]: f.lit = True
    H.lamps.append((u, v, y - r - 0.15, power * n)); H.lamps.append((u, v, y + r + 0.3, power * n * 0.35))
def coffers(k, l, s, w, half, y, rise, col, n=15, deep=0.14, part='lit render', ends=True):
    """The under side of a wide arch in sunk squares with a rosette in each: from s - w / 2 to s + w / 2 along the vault's line l, `n` squares round it."""
    f = 1 - deep / half; g = 1 - deep / rise; q = lambda t: (-half * math.cos(math.pi * t), rise * math.sin(math.pi * t)); s0, s1 = s - w / 2, s + w / 2; e = w * 0.2; dark = dim(col, 0.9)
    at = lambda z, t, i: l.P(z, q(t)[0] * (f if i else 1), y + q(t)[1] * (g if i else 1))                       # (i: on the arch's own face, or down in a square)
    for j in range(n):
        a, d = j / n, (j + 1) / n; b, c = a + 0.17 / n, d - 0.17 / n; m = q((a + d) / 2); N = (-l.n[0] * m[0], -l.n[1] * m[0], -m[1]); T = (l.n[0] * m[1], l.n[1] * m[1], -m[0])
        for z0, z1, t0, t1 in ((s0, s1, a, b), (s0, s1, c, d), (s0, s0 + e, b, c), (s1 - e, s1, b, c)): k.face(part, [at(z0, t0, 1), at(z1, t0, 1), at(z1, t1, 1), at(z0, t1, 1)], col, N)
        k.face(part, [at(s0 + e, b, 0), at(s1 - e, b, 0), at(s1 - e, c, 0), at(s0 + e, c, 0)], dark, N)
        for t, h in ((b, 1), (c, -1)): k.face(part, [at(s0 + e, t, 0), at(s1 - e, t, 0), at(s1 - e, t, 1), at(s0 + e, t, 1)], dark, tuple(h * x for x in T))
        for z, h in ((s0 + e, 1), (s1 - e, -1)): k.face(part, [at(z, b, 0), at(z, c, 0), at(z, c, 1), at(z, b, 1)], dark, (l.d[0] * h, l.d[1] * h, 0))
        h = w * 0.13; t = (a + d) / 2; r = h / (math.pi * half); p0, p1 = [at(x, z, 0) for x, z in ((s - h, t - r), (s + h, t - r), (s + h, t + r), (s - h, t + r))], at(s, t, 0.8)
        p1 = l.P(s, q(t)[0] * (1 - 0.7 * deep / half), y + q(t)[1] * (1 - 0.7 * deep / rise))
        for i in range(4): k.face(part, [p0[i], p0[(i + 1) % 4], p1], col, N)
        if ends:
            for z, h in ((s0, -1), (s1, 1)): k.face(part, [at(z, a, 0), at(z, d, 0), at(z, d, 1), at(z, a, 1)], dim(col, 0.97), (l.d[0] * h, l.d[1] * h, 0))
def lustre(k, u, v, y, r, top, n=12, col=0xd2a24a, power=1.0, tiers=2, step=0.6, high=1.5, candle=0.26):
    """A gilt chandelier as they hang in churches: a turned stem, arms that swing down and up again to a cup with its candle, `tiers` rings of them, each smaller, one over the other."""
    k.lathe('lit metal', u, v, [(0.02, y - 0.62), (r * 0.12, y - 0.5), (r * 0.16, y - 0.3), (r * 0.07, y - 0.14), (r * 0.1, y + 0.05), (r * 0.05, y + high * 0.45), (r * 0.11, y + high * 0.6), (r * 0.04, y + high * 0.8), (r * 0.08, y + high), (0.02, y + high + 0.12)], col, 9)
    for t in range(tiers):
        R, z = r * (1 - 0.36 * t), y + step * t; m = max(5, round(n * (1 - 0.3 * t)))
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (t % 2)) / m; c, s = math.cos(a), math.sin(a); w = 0.022 + r * 0.012; P = [(u + c * R * x, v + s * R * x, z + h * r) for x, h in ((0.06, 0.02), (0.38, -0.17), (0.74, -0.15), (1.0, 0.06))]
            for p, q in zip(P, P[1:]): k.bar('lit metal', p, q, w, w * 1.6, col, 'az')
            p = P[-1]; k.lathe('lit metal', p[0], p[1], [(0.02, p[2] - 0.05), (0.075, p[2] + 0.02), (0.045, p[2] + 0.07)], col, 5); k.box('lamp', p[0] - 0.022, p[0] + 0.022, p[1] - 0.022, p[1] + 0.022, p[2] + 0.07, p[2] + 0.07 + candle, 0xfff0d2, 'b', True)
        H.lamps.append((u, v, z - 0.5, 5.0 * power)); H.lamps.append((u, v, z + 0.8, 2.6 * power))
    k.bar('lit metal', (u, v, y + high), (u, v, top), 0.03, 0.03, 0x6d5a34, 'az')
def panelled(k, l, s0, s1, h, col, step=0.8, o=0.0, thick=0.07, y=None, both_=True, part='lit wood', cap=None):
    """A partition of framed panels as closed pews have along an aisle, a moulded rail on it."""
    y = H.floor if y is None else y; n = max(1, round((s1 - s0) / step)); w = (s1 - s0) / n; l.block(k, part, s0, s1, o - thick / 2, o + thick / 2, y, y + h - 0.06, dim(col, 0.9), 'b' if both_ else 'ib'); l.block(k, part, s0 - 0.03, s1 + 0.03, o - thick, o + thick, y + h - 0.06, y + h, cap or dim(col, 1.12))
    for e in ((1, -1) if both_ else (1,)):
        a, b = (o + thick / 2, o + thick / 2 + 0.03) if e > 0 else (o - thick / 2 - 0.03, o - thick / 2)
        for i in range(n): x = s0 + w * i; l.block(k, part, x + w * 0.16, x + w * 0.84, a, b, y + h * 0.2, y + h * 0.78, col, 'i' if e > 0 else 'o')
        l.block(k, part, s0, s1, a, b, y, y + 0.12, dim(col, 0.8), 'bi' if e > 0 else 'bo')
def boxpews(k, u0, u1, v0, v1, look=(0, -1), gap=0.95, col=0xa9713c, high=0.95, sides_=(1, 1)):
    """Closed pews: the benches, a panelled partition along both their ends (sides_: which of them) and before and behind."""
    pews(k, u0 + 0.06, u1 - 0.06, v0 + 0.1, v1 - 0.1, look, gap, col, high=high - 0.06, stop=False, ends=dim(col, 0.8)); f = H.floor
    L = [Line((u0, v0), (u0, v1), (-1, 0)), Line((u1, v0), (u1, v1), (1, 0)), Line((u0, v0), (u1, v0), (0, -1)), Line((u0, v1), (u1, v1), (0, 1))]; ends_ = L[2:] if look[0] else L[:2]; rows_ = L[:2] if look[0] else L[2:]
    for l, on in zip(ends_, sides_):
        if on: panelled(k, l, 0, l.L, high + 0.12, col, 0.62)
    for l in rows_: panelled(k, l, 0, l.L, high + 0.05, col, 0.9)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.05, (v1 - v0) / 2 + 0.05, f + high)
def saint(k, u, v, y, h, way, col=0xeae5da, part='lit render', book=True, wings=False):
    """A draped figure of plaster or gilt, nobody's portrait: a robe, a mantle over a shoulder, a head bowed a little."""
    n = 12; x, z = -way[1], way[0]; P = lambda a, r, y_, lean=0.0: (u + (x * math.cos(a) * 1.18 + way[0] * math.sin(a) * 0.82) * r + way[0] * lean, v + (z * math.cos(a) * 1.18 + way[1] * math.sin(a) * 0.82) * r + way[1] * lean, y + y_ * h)
    prof = [(0.17, 0.0), (0.155, 0.1), (0.135, 0.3), (0.125, 0.45), (0.12, 0.55), (0.135, 0.68), (0.14, 0.76), (0.11, 0.82), (0.045, 0.85), (0.045, 0.875)]; lean = [0, 0, 0.004, 0.01, 0.014, 0.014, 0.012, 0.012, 0.02, 0.026]
    fold = lambda i, j: 1 + (0.09 * math.sin(i * 2.6 + j * 0.35) * (1 if j < 6 else 0.3))
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; (r0, y0), (r1, y1) = prof[j], prof[j + 1]
            k.face(part, [P(a, r0 * h * fold(i, j), y0, lean[j] * h), P(b, r0 * h * fold(i + 1 if i < n - 1 else 0, j), y0, lean[j] * h), P(b, r1 * h * fold(i + 1 if i < n - 1 else 0, j + 1), y1, lean[j + 1] * h), P(a, r1 * h * fold(i, j + 1), y1, lean[j + 1] * h)], dim(col, 0.94 + 0.06 * (i % 2)), (x * math.cos((a + b) / 2) + way[0] * math.sin((a + b) / 2), z * math.cos((a + b) / 2) + way[1] * math.sin((a + b) / 2), 0.05))
    c = (u + way[0] * 0.034 * h, v + way[1] * 0.034 * h); k.lathe(part, *c, [(0.02 * h, y + 0.87 * h), (0.05 * h, y + 0.9 * h), (0.058 * h, y + 0.94 * h), (0.045 * h, y + 0.985 * h), (0.0, y + h)], col, 9, cap=False)
    A = lambda e, r, f, y_: (u + x * e * r * h + way[0] * f * h, v + z * e * r * h + way[1] * f * h, y + y_ * h)
    for e, hand in ((1, (0.05, 0.17, 0.58)), (-1, (0.07, 0.16, 0.5))): k.bar(part, A(e, 0.15, 0.0, 0.76), A(e, 0.17, 0.05, 0.6), 0.075 * h, 0.075 * h, dim(col, 0.97)); k.bar(part, A(e, 0.17, 0.05, 0.6), A(e, *hand), 0.055 * h, 0.055 * h, col)
    if book: k.bar(part, A(-1, 0.02, 0.18, 0.5), A(-1, 0.12, 0.17, 0.53), 0.035 * h, 0.15 * h, dim(col, 1.03))
    if wings:
        for e in (1, -1): k.face(part, [A(e, 0.05, -0.12, 0.78), A(e, 0.3, -0.2, 1.02), A(e, 0.34, -0.2, 0.62), A(e, 0.16, -0.14, 0.38)], col, (way[0], way[1], 0.2)); k.face(part, [A(e, 0.05, -0.13, 0.78), A(e, 0.3, -0.21, 1.02), A(e, 0.34, -0.21, 0.62), A(e, 0.16, -0.15, 0.38)], dim(col, 0.9), (-way[0], -way[1], 0.2))
def sconce(k, l, s, y, o=0.0, power=0.8, col=BRASS, shade=0xffdfae):
    """A small lamp on a wall."""
    l.block(k, 'lit metal', s - 0.05, s + 0.05, o, o + 0.05, y - 0.16, y + 0.05, col, 'i'); u, v = l.p(s, o + 0.13); k.lathe('lamp', u, v, [(0.05, y - 0.02), (0.085, y + 0.07), (0.06, y + 0.17), (0.0, y + 0.2)], shade, 7, cap=False)
    for f in k.f[-21:]: f.lit = True
    H.lamps.append((*l.p(s, o + 0.4), y + 0.1, power))
def organ(k, line, s, w, y0, h, o=0.0, deep=1.4, col=0x9a7048, pipe=0xd6d2c6, towers=3):
    """An organ's front: its case, towers of pipes with lower fields between them."""
    line.block(k, 'lit wood', s - w / 2, s + w / 2, o, o + deep, y0, y0 + h * 0.28, col, 'ib'); t = w / (towers * 1.0 + (towers - 1) * 1.4); x = s - w / 2
    for i in range(towers * 2 - 1):
        big = i % 2 == 0; b = t if big else t * 1.4; H1 = h * (1.0 if big and i == towers - 1 else 0.88 if big else 0.7); n = max(3, round(b / 0.24)); f = o + deep + (0.25 if big else 0.0)
        line.block(k, 'lit wood', x, x + b, o, o + deep * 0.8, y0 + h * 0.28, y0 + H1 - 0.3, dim(col, 0.7), 'ib'); line.block(k, 'lit wood', x - 0.04, x + b + 0.04, o, f + 0.08, y0 + H1 - 0.3, y0 + H1, col, 'i'); line.block(k, 'lit wood', x, x + b, o, f, y0 + h * 0.2, y0 + h * 0.3, col, 'i')
        for j in range(n): a = x + b * (j + 0.5) / n; g = abs(2 * (j + 0.5) / n - 1); y1 = y0 + H1 - 0.35 - (1 - g if not big else g) * h * 0.12; line.block(k, 'lit metal', a - b / n * 0.4, a + b / n * 0.4, f - 0.28, f - 0.1, y0 + h * 0.3, y1, pipe, 'ibt')
        x += b
def altar(k, line, s, w=2.6, y=None, o=1.4, cloth=0xf4f0e8, front=0xd9d2c4):
    y = H.floor if y is None else y; line.block(k, 'lit render', s - w / 2, s + w / 2, o - 0.45, o + 0.45, y, y + 0.95, front, 'b'); line.block(k, 'lit render', s - w / 2 - 0.12, s + w / 2 + 0.12, o - 0.52, o + 0.52, y + 0.95, y + 1.03, cloth)
    for d in (-0.38, 0.38): line.block(k, 'lit metal', s + d * w - 0.04, s + d * w + 0.04, o - 0.04, o + 0.04, y + 1.03, y + 1.45, BRASS, 'b'); line.block(k, 'lamp', s + d * w - 0.03, s + d * w + 0.03, o - 0.03, o + 0.03, y + 1.45, y + 1.66, WAX, 'b', True)
def picture(k, line, shape, o, cols, frame=0.22, col=BRASS):
    """A painted panel in a gilt frame: cols from its foot to its head (soft fields of colour, no figures)."""
    a0, b0, a1, b1 = shape.bounds
    def c(u, v, y): t = min(0.999, max(0, (y - b0) / (b1 - b0))) * (len(cols) - 1); return mixed(cols[int(t)], cols[int(t) + 1], t - int(t))
    face(k, 'lit render', line, shape, max(0.6, (b1 - b0) / (len(cols) * 1.5)), c, o + 0.05); band(k, line, shape, frame, col, o, 0.14, 'lit metal', False)
def icon(k, line, shape, o, ground=0xc99a48, robe=0x7a2f2a, under=0x33507c, frame=0.1, two=False):
    """A painted panel with somebody in a robe on it, a round of gold behind the head, nobody's face; two: a mother's cloak over a child."""
    a0, b0, a1, b1 = shape.bounds; w, h, c = a1 - a0, b1 - b0, (a0 + a1) / 2; y = b0 + h * 0.76; r = min(w * 0.2, h * 0.1); P = lambda *q: Polygon([(c + x * w, b0 + z * h) for x, z in q])
    face(k, 'lit render', line, shape, max(w, h), lambda u, v, y: mixed(dim(ground, 0.62), ground, min(1, max(0, (y - b0) / h * 1.5))), o + 0.03)
    for q, col, z in ((P((-0.3, 0.02), (0.3, 0.02), (0.29, 0.42), (0.3, 0.56), (0.17, 0.68), (-0.17, 0.68), (-0.3, 0.56), (-0.29, 0.42)), robe, 0.034), (P((-0.13, 0.02), (0.1, 0.02), (0.02, 0.45), (0.08, 0.66), (-0.08, 0.66), (-0.12, 0.45)), under, 0.038), (disc(c, y, r * 1.75, 12), 0xecc860, 0.036), (disc(c, y - r * 0.1, r * 0.85, 9), 0x7a5138, 0.042), (P((-0.2, 0.42), (0.06, 0.36), (0.1, 0.44), (-0.18, 0.5)), dim(robe, 1.3), 0.042)):
        if not (two and z == 0.038): face(k, 'lit render', line, q.intersection(shape), 9.0, col, o + z)
    if two: face(k, 'lit render', line, disc(c + 0.12 * w, b0 + h * 0.56, r * 1.1, 10), 9.0, 0xecc860, o + 0.044); face(k, 'lit render', line, disc(c + 0.12 * w, b0 + h * 0.55, r * 0.6, 8), 9.0, 0x7a5138, o + 0.048); face(k, 'lit render', line, P((0.0, 0.3), (0.2, 0.3), (0.2, 0.5), (0.03, 0.5)), 9.0, 0xd8b070, o + 0.044)
    band(k, line, shape, frame, BRASS, o, 0.1, 'lit metal', False)
def dial(k, line, s, y, r, o=0.1, at=(10, 9), col=0xfff4de, rim=INK, lit=True):
    """A clock."""
    n = 18; line_ = line; P = [(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(1, n - 1): k.face('lamp' if lit else 'lit render', [line.P(p[0], o, p[1]) for p in (P[0], P[i], P[i + 1])], col, line.N, lit)
    for a, b in zip(P, P[1:] + P[:1]): k.bar('lit metal', line.P(a[0], o, a[1]), line.P(b[0], o, b[1]), 0.1, 0.1, rim, 'az')
    w = 1 if line_.r else -1
    for t, l in ((at[0] / 12 + at[1] / 144, 0.5), (at[1] / 12, 0.8)): a = 2 * math.pi * t; k.bar('lit metal', line.P(s, o + 0.04, y), line.P(s + w * r * l * math.sin(a), o + 0.04, y + r * l * math.cos(a)), 0.05, 0.05, INK)
def rail(k, a, b, h=0.95, col=0x8d7a60, step=0.45, y=None, part='lit wood', stop=True, w=0.09):
    """A low rail on turned posts."""
    l = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); y = H.floor if y is None else y; l.block(k, part, 0, l.L, -w, w, y + h - 0.09, y + h, col); n = max(1, round(l.L / step))
    for i in range(n + 1): s = l.L * i / n; l.block(k, part, max(0, s - 0.035), min(l.L, s + 0.035), -0.035, 0.035, y, y + h - 0.09, dim(col, 0.94), 'tb')
    if stop: post(*l.p(l.L / 2), l.L / 2, 0.12, y + h + 0.2, l.d)
def dais(k, poly, y0, y1, col, part='lit slabs', stairs=2, tread=0.35, stop=True, size=1.4):
    """A floor raised by a few steps that a car stops at."""
    P = poly if hasattr(poly, 'area') else Polygon(poly); n = stairs
    for i in range(n):
        q = P.buffer(-tread * i, join_style=2); y = y0 + (y1 - y0) * (i + 1) / n
        if q.is_empty: break
        for l in sides(list(q.exterior.coords[:-1])): inner(k, l, 0, l.L, y - (y1 - y0) / n, y, part, dim(col, 0.93), 2.2, ())
        tiles(k, part, q if i == n - 1 else q.difference(P.buffer(-tread * (i + 1), join_style=2)), y, size, col, 1)
    if stop:
        q = P.exterior.coords[:-1]
        for l in sides([tuple(p) for p in q]): both(l.a, l.b, l.n, y1 + 1.2)


# ---------------------------------------------------------------- its doors, and the end of such a recipe
def gate(d, shape=None, leaf=0x7a5238, thick=0.9, col=None, frame=None, leaves=True, part='lit wood', glow=(0x4a3a2c, 0x9c7a50, 0x86684a), side='lit render'):
    """A doorway cut through an old wall (d: a `door`): the wall's own depth, two leaves folded back into the hall (leaves='flat': right round against its wall, where
    a car has to turn at once), and the lit sheet that stands for the inside from afar."""
    l, a, b, y, h = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['floor'], d['head']; shape = shape or sheet(a, b, y, h); k = kit('in'); b0, b1 = shape.bounds[1], shape.bounds[3]
    face(kit('far'), 'lit render', l, shape, 9.0, lambda u, v, w: mixed(glow[0], glow[1], (w - b0) / (b1 - b0) * 2) if w < (b0 + b1) / 2 else mixed(glow[1], glow[2], (w - b0) / (b1 - b0) * 2 - 1), -thick)
    if col is not None: reveal(k, l, shape, 0.0, thick, col, side, foot=False)
    if leaves:
        for s, e in ((a, -1), (b, 1)):
            flat = leaves == 'flat'; m = Line(l.p(s + e * 0.06, -thick - 0.1), l.p(s + e * (0.06 + d['w'] / 2 * 0.96), -thick - 0.1), l.I[:2]) if flat else Line(l.p(s + e * 0.06, -thick), l.p(s + e * 0.06, -thick - d['w'] / 2 * 0.96), (-e * l.d[0], -e * l.d[1])); t = min(b1, h) - 0.05
            for o0, o1 in ((-0.09, 0.0),): m.block(k, part, 0, m.L, o0, o1, y + 0.03, t, leaf, 'b')
            for i in (0, 1):
                for j in range(3): g = (t - y - 0.4) / 3; m.block(k, part, m.L * (0.08 + 0.46 * i), m.L * (0.46 + 0.46 * i), 0.0, 0.035, y + 0.2 + g * j, y + 0.08 + g * (j + 1), dim(leaf, 1.14), 'i')
            if not flat: post(*m.p(m.L / 2, -0.05), 0.08, m.L / 2, t, l.d)
    sill(d)
def sill(d, col=0x9b968e, part='concrete'):
    """The ramp from the threshold down to the ground before it."""
    l, a, b, y, g, f = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['floor'], d['g'] - 0.04, d['far']; k = kit('shell')
    if y - g < 0.09 and y - g > -0.02: return
    k.face(part, [l.P(a, 0, y + 0.01), l.P(b, 0, y + 0.01), l.P(b, f, g), l.P(a, f, g)], col, (0, 0, 1))
    for s, w in ((a, l.W), (b, l.E)): k.face(part, [l.P(s, 0, y), l.P(s, f, g), l.P(s, f, g - 0.3), l.P(s, 0, g - 0.3)], dim(col, 0.85), w)


def end(power=1.3, sky=(0.34, 0.38, 0.52), sun=0.0, clear=0.45, **o):
    """Lights it, writes it. The map's ground is taken down wherever it stands less than `clear` under a floor; sky: what comes in at an opening; sun: how much of
    the low sun's warm light (a city under the northern lights has none)."""
    halls.SKY = sky; halls.GLOW = tuple(q * sun for q in (1.0, 0.72, 0.45))
    q, by = H.poly.buffer(-1.2, join_style=2), {}
    for h in H.halls:                                       # (each floor's own depth: a hall under the others, a slope down to a lower door)
        y = min(h['plane'](*p) for p in h['poly'].exterior.coords) if h['plane'] else h['floor']
        by.setdefault(round(min(y, H.floor), 2), []).append(h['poly'])
    deep = {y: unary_union(P).intersection(q) for y, P in by.items() if y < H.floor - 0.05}
    for y, g in [(H.floor, q.difference(unary_union(list(deep.values())))) if deep else (H.floor, q), *deep.items()]:
        for g in getattr(g, 'geoms', [g]):
            a0, b0, a1, b1 = g.bounds
            if g.area > 2 and any(halls.land(u, v) > y - clear for u in np.arange(a0, a1, 2.0) for v in np.arange(b0, b1, 2.0) if g.contains(Point(u, v))): H.dig.append((g, y - clear))
    halls.finish(power=power, **o)
