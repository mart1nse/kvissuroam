"""What a sight's outside is put together from when it is a house over an outline of its own, not one of Engel's (27 Dec 2026; hamelinna.py, hmlkirkko.py and the other sights of
Hämeenlinna that one drives into): walls round any outline, roofs as slopes between an eave and a ridge or up to a point, chimneys, boulders. Everything in the frame of a `Turn`
(hel.py: u to the right, v towards whoever reads the plan, z up); an outline may go either way round.

    for a, b in edges(P): Q = wall(T, a, b, 9.5, G, BRICK, 'brick'); Q.done()
    slope(T, eave0, eave1, ridge0, ridge1, 9.5, 14.5, SLATE)"""
import math
import random

import numpy as np

from hel import dim


def turned(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0
def edges(P):
    """An outline's sides, each with its left end first as seen from outside: what a front wants."""
    P = P if turned(P) else P[::-1]; return list(zip(P, P[1:] + P[:1]))
def round_(P):
    """The same outline the way Site.wall wants it: its outside on the left."""
    P = P[::-1] if turned(P) else P; return [*P, P[0]]
def out_of(a, b): L = math.dist(a, b); return (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)          # (a side's own way out)
def mix(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
def grown(P, d):
    """An outline `d` further out on all sides (its eaves)."""
    from shapely.geometry import Polygon
    return [tuple(p) for p in Polygon(P).buffer(d, join_style=2, mitre_limit=2.5).exterior.coords[:-1]]


def wall(T, a, b, top, G, col, part='brick', seed=1, y0=None, foot=0.9, lit=0.12, deep=0.8, proud=0.0):
    """One side of a house from a (left from outside) to b, down into the ground as the map has it (G: its height at a place of the frame) or to y0."""
    n = out_of(a, b); g = [G(*(p + o * 0.8 for p, o in zip(mix(a, b, i / 6), n))) for i in range(7)]; L = math.dist(a, b)
    yg = (lambda s: float(np.interp(s / L, [i / 6 for i in range(7)], g))) if y0 is None else (lambda s: y0)
    return T.front(a, b, top, min(g) - deep if y0 is None else y0, col, part=part, proud=proud, yg=yg, foot=foot, seed=seed, lit=lit)


def up(P):
    """The way a face of a roof looks: out of its own corners, upwards."""
    p = [np.array(q, float) for q in P]; n = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); n = n if n[2] >= 0 else -n
    return tuple(n / max(1e-9, np.linalg.norm(n)))
def panel(T, part, Q, col, uv=None):
    Q = [q for i, q in enumerate(Q) if math.dist(q, Q[i - 1]) > 0.02]
    if len(Q) > 2: T.face(part, Q, col, up(Q), uv=uv and [uv(q) for q in Q])
def slope(T, a, b, r0, r1, y0, y1, col, part='plaster', long=5.0, rows=2, seams=0.0, laid=0.0):
    """One side of a roof: from the eave a to b at y0 up to the ridge r0 to r1 at y1. seams: standing seams of sheet every so many metres (T's fine kit); laid: the part's
    own picture runs along the eave and is so many times as small as it is (ashlar at 2.6: shingles)."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); H = math.hypot(math.dist(mix(a, b, 0.5), mix(r0, r1, 0.5)), y1 - y0)
    uv = lambda q: (((q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1]) * laid, (q[2] - y0) / (y1 - y0) * H * laid + 0.2); n = max(1, round(max(L, math.dist(r0, r1)) / long))
    at = lambda s, w: (*mix(mix(a, b, s), mix(r0, r1, s), w), y0 + (y1 - y0) * w)
    for i in range(n):
        for j in range(rows): panel(T, part, [at(i / n, j / rows), at((i + 1) / n, j / rows), at((i + 1) / n, (j + 1) / rows), at(i / n, (j + 1) / rows)], dim(col, 0.95 + 0.08 * ((i * 3 + j * 5) % 4) / 3), uv if laid else None)
    if seams:
        F = T.small(); m = max(1, round(L / seams))
        for i in range(1, m):
            p, q = at(i / m, 0.0), at(i / m, 1.0)
            if math.dist(p, q) > 0.4: F.bar('plaster', (p[0], p[1], p[2] + 0.02), (q[0], q[1], q[2] + 0.02), 0.05, 0.07, dim(col, 0.86), 'b')
def tent(T, P, tip, y0, y1, col, part='plaster', rows=2, curve=0.0):
    """A roof from an outline up to one point (curve: how much it hangs in on the way)."""
    P = P if turned(P) else P[::-1]
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        for j in range(rows):
            w0, w1 = j / rows, (j + 1) / rows; h = lambda w: y0 + (y1 - y0) * (w - curve * w * (1 - w)); panel(T, part, [(*mix(a, tip, w0), h(w0)), (*mix(b, tip, w0), h(w0)), (*mix(b, tip, w1), h(w1)), (*mix(a, tip, w1), h(w1))], dim(col, 0.95 + 0.07 * ((i * 3 + j) % 4) / 3))
def eave(T, P, y, col, h=0.24, w=0.16, part='plaster', closed=True, lift=0.02):
    """The board along an eave."""
    for a, b in zip(P, P[1:] + (P[:1] if closed else [])):
        if math.dist(a, b) > 0.05: T.bar(part, (*a, y - h / 2 + lift), (*b, y - h / 2 + lift), w, h, col)
def soffit(T, P, Q, y, col, part='plaster'):
    """What one sees of an eave from below: between the wall's outline P and the eave's Q (as many corners each)."""
    for a, b, c, d in zip(P, P[1:] + P[:1], Q[1:] + Q[:1], Q): T.face(part, [(*a, y), (*b, y), (*c, y), (*d, y)], col, (0, 0, -1))
def chimney(T, u, v, y0, y1, w=0.7, col=0x9a5a44, cap=0x3f3d42, d=None, part='brick'):
    d = d or w; T.box(part, u - w / 2, u + w / 2, v - d / 2, v + d / 2, y0, y1, col); T.box('plaster', u - w / 2 - 0.08, u + w / 2 + 0.08, v - d / 2 - 0.08, v + d / 2 + 0.08, y1, y1 + 0.12, cap, ''); T.box('plaster', u - w / 2 + 0.1, u + w / 2 - 0.1, v - d / 2 + 0.1, v + d / 2 - 0.1, y1 + 0.12, y1 + 0.4, cap)
def boulders(T, a, b, G, n, r=(0.35, 0.9), spread=1.2, cols=(0xa49a92, 0x8f8780, 0xb1a196, 0x9c8a80, 0x87837f), seed=1):
    """Loose rocks along a line, half in the ground, the great ones first."""
    R = random.Random(seed)
    for i in range(n):
        q = r[0] + (r[1] - r[0]) * R.random() ** 1.8; u, v = mix(a, b, (i + R.random()) / n); u += R.uniform(-1, 1) * spread; v += R.uniform(-1, 1) * spread; y = G(u, v); k = R.uniform(0.75, 1.2)
        T.lathe('stone', u, v, [(q * 0.95, y - 0.35), (q, y + q * 0.2 * k), (q * 0.78, y + q * 0.62 * k), (q * 0.3, y + q * 0.86 * k)], dim(R.choice(cols), R.uniform(0.92, 1.06)), R.choice((5, 6, 7)))


def flat(T, part, shape, v, col, out=1, size=2.2, lit=False):
    """An upright face of any outline (shapely, u along and height up it, openings and all) at v, looking to +v or, out=-1, to -v; in squares, so its shade can vary."""
    from shapely import constrained_delaunay_triangles
    from shapely.geometry import box
    for g in getattr(shape, 'geoms', [shape]):
        if g.is_empty or g.geom_type != 'Polygon': continue
        a0, b0, a1, b1 = g.bounds; n, m = max(1, math.ceil((a1 - a0) / size)), max(1, math.ceil((b1 - b0) / size))
        for i in range(n):
            for j in range(m):
                c = g.intersection(box(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / m, a0 + (a1 - a0) * (i + 1) / n, b0 + (b1 - b0) * (j + 1) / m)); q = dim(col, 0.97 + 0.05 * ((i * 3 + j * 5) % 4) / 3)
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.002: continue
                    r = r.simplify(0.002); whole = not r.interiors and abs(r.convex_hull.area - r.area) < 1e-4
                    for P in [list(r.exterior.coords)[:-1]] if whole and len(r.exterior.coords) < 6 else [list(t.exterior.coords)[:-1] for t in constrained_delaunay_triangles(r).geoms]: T.face(part, [(x, v, y) for x, y in P], q, (0, out, 0), lit)


def fieldstones(T, shape, v, cols, out=1, r=(0.24, 0.62), joint=0.05, proud=0.045, seed=1, part='stone'):
    """An old church's wall: great and small stones as they were found, no two alike, close together in white mortar, all of `shape` (as flat's) full of them. Each a face of
    its own before the mortar; r: from the smallest one's half width to the greatest's."""
    from scipy.spatial import Voronoi, cKDTree
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely.prepared import prep
    R = random.Random(seed); a0, b0, a1, b1 = shape.bounds; P, Q = [], []; near, fits = prep(shape), prep(shape.buffer(0.3))
    for q in sorted((r[0] + (r[1] - r[0]) * R.random() ** 1.7 for _ in range(int((a1 - a0) * (b1 - b0) * 14))), reverse=True):          # (the great ones first, the small ones into what is left)
        p = (R.uniform(a0 - 0.6, a1 + 0.6), R.uniform(b0 - 0.6, b1 + 0.6))
        if all((p[0] - o[0]) ** 2 + ((p[1] - o[1]) * 1.25) ** 2 > (q + w) ** 2 * 0.86 for o, w in zip(P, Q)): P.append(p); Q.append(q)
    V = Voronoi(np.array(P)); n = 0
    for i, reg in enumerate(V.point_region):
        c = V.regions[reg]
        if not c or -1 in c: continue
        g = Polygon(V.vertices[c])
        if not fits.intersects(g): continue
        g = (g if near.contains(g) else g.intersection(shape)).buffer(-joint * R.uniform(0.7, 1.5), join_style=2)
        for h in getattr(g, 'geoms', [g]):
            if h.is_empty or h.geom_type != 'Polygon' or h.area < 0.02: continue
            h = h.simplify(0.05); K = list(h.exterior.coords)[:-1]; col = dim(R.choice(cols), R.uniform(0.9, 1.08)); n += 1
            if len(K) < 3 or h.interiors or h.convex_hull.area > h.area * 1.04: continue
            for j in range(1, len(K) - 1, 2): T.face(part, [(K[q][0], v + out * proud, K[q][1]) for q in ((0, j, j + 1, j + 2) if j + 2 < len(K) else (0, j, j + 1))], col, (0, out, 0))
    return n


def opening(T, shape, v, deep, col, out=1, part='plaster', pane=None, lit=False, bars=None, lead=0x3a3634, thick=0.04, foot=True):
    """What is behind an opening of flat's: its sides, and with a pane (its colour) the glass and its bars (across, up) at the back."""
    from shapely.geometry import LineString
    K = list(shape.exterior.coords)[:-1]; c = shape.centroid; y0 = shape.bounds[1]
    for a, b in zip(K, K[1:] + K[:1]):
        if not foot and max(a[1], b[1]) - y0 < 1e-3: continue
        n = (b[1] - a[1], a[0] - b[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if n[0] * (c.x - m[0]) + n[1] * (c.y - m[1]) < 0: n = (-n[0], -n[1])
        T.face(part, [(a[0], v, a[1]), (b[0], v, b[1]), (b[0], v - out * deep, b[1]), (a[0], v - out * deep, a[1])], col, (n[0], 0, n[1]))
    if pane is None: return
    flat(T, 'glass', shape, v - out * deep, pane, out, 3.0, lit); F = T.small(); a0, b0, a1, b1 = shape.bounds; w = v - out * (deep - 0.03)
    for i in range(1, bars[0]):
        s = a0 + (a1 - a0) * i / bars[0]; g = shape.intersection(LineString([(s, b0 - 1), (s, b1 + 1)]))
        if g.length > 0.15: F.bar('metal', (s, w, g.bounds[1]), (s, w, g.bounds[3]), thick, thick, lead)
    for j in range(1, bars[1]):
        y = b0 + (b1 - b0) * j / bars[1]; g = shape.intersection(LineString([(a0 - 1, y), (a1 + 1, y)]))
        if g.length > 0.15: F.bar('metal', (g.bounds[0], w, y), (g.bounds[2], w, y), thick, thick, lead)


def head(s, w, y0, spring, rise=None, n=12, pointed=False):
    """An opening w wide round s, its sides up to `spring`, a round or pointed head `rise` high over them (as naves.py's arch)."""
    from shapely.geometry import Polygon
    r = w / 2 if rise is None else rise; q = lambda i: math.pi * i / n; m = lambda i: math.pi / 3 * min(i, n - i) / (n / 2)
    top = [(-math.cos(q(i)), math.sin(q(i))) for i in range(n + 1)] if not pointed else [((1 if i > n / 2 else -1) * (2 * math.cos(m(i)) - 1), math.sin(m(i)) / math.sin(math.pi / 3)) for i in range(n + 1)]
    return Polygon([(s - w / 2, y0), *[(s + w / 2 * x, spring + r * y) for x, y in top], (s + w / 2, y0)])


def eye(s, y, r, n=20):
    from shapely.geometry import Polygon
    return Polygon([(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
