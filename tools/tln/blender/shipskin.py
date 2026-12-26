"""A big ship's sides as sheets: what is painted on them, her windows and the holes in them cut into one skin (Martin, 25 Dec 2026: "add a tallink and a
silja line ship to tallinn port aswell, blender realism"; ferries.py).

A side is told by her outlines at a few heights, from the middle of the stern round to the middle of the bow; a place on it is (s, y): s metres along her,
which is u where she runs straight, y up. What is painted there is a list of shapes in (s, y), the later over the earlier: they are cut out of one another
(shapely), so no paint lies over another and nothing flickers far off, and neighbours share every corner, so no crack shows. A shape may lie deeper than the
side (a window, a boat's bay) and gets its reveal.
"""
import math

import bpy
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

import parts

INTER = '/usr/share/fonts/opentype/inter/Inter-%s.otf'


def curve(P, step=0.4):
    """A smooth line through the points P (Catmull and Rom's, by the chords' roots: no loops)."""
    P = [np.array(p, float) for p in P]
    if len(P) < 3: return np.array(P)
    Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; out = [P[0]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        t1 = np.linalg.norm(b - a) ** 0.5 + 1e-9; t2 = t1 + np.linalg.norm(c - b) ** 0.5 + 1e-9; t3 = t2 + np.linalg.norm(d - c) ** 0.5 + 1e-9
        n = max(1, round(np.linalg.norm(c - b) / step))
        for i in range(1, n + 1):
            t = t1 + (t2 - t1) * i / n
            a1, a2, a3 = a * (t1 - t) / t1 + b * t / t1, b * (t2 - t) / (t2 - t1) + c * (t - t1) / (t2 - t1), c * (t3 - t) / (t3 - t2) + d * (t - t2) / (t3 - t2)
            b1, b2 = a1 * (t2 - t) / t2 + a2 * t / t2, a2 * (t3 - t) / (t3 - t1) + a3 * (t - t1) / (t3 - t1)
            out.append(b1 * (t2 - t) / (t2 - t1) + b2 * (t - t1) / (t2 - t1))
    return np.array(out)


def spread(L, n):
    """n + 1 points along the line L, evenly."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; t = np.linspace(0, d[-1], n + 1)
    return np.c_[np.interp(t, d, L[:, 0]), np.interp(t, d, L[:, 1])]


def cutat(L, u):
    """The line L in two where it passes u (a line that goes forward there)."""
    i = next(i for i in range(len(L) - 1) if L[i][0] <= u < L[i + 1][0] or (i == len(L) - 2 and abs(L[-1][0] - u) < 1e-6)); t = (u - L[i][0]) / (L[i + 1][0] - L[i][0]); p = L[i] * (1 - t) + L[i + 1] * t
    return np.vstack([L[:i + 1], p]), np.vstack([p, L[i + 1:]])


class Tier:
    """A side between two heights: levels {y: outline [(u, v)...] from aft forward, v to starboard}. marks: the u's the lines are cut at, so each stretch
    between them lies over the same stretch above; n: how many pieces each stretch has. straight: the outlines' own corners, no curve (a deck house)."""
    def __init__(self, levels, marks=(), n=(12,), straight=False, zero=0.0):
        self.ys = sorted(levels); self.straight = straight; rows = []
        for y in self.ys:
            L = np.array(levels[y], float)
            if straight: rows.append(L); continue
            L = curve(L); seg = []
            for m in marks: a, L = cutat(L, m); seg.append(a)
            seg.append(L); R = [spread(q, k) for q, k in zip(seg, n)]
            rows.append(np.vstack([R[0]] + [r[1:] for r in R[1:]]))
        self.P = np.array(rows)                              # [level][point][u, v]
        ref = self.P[len(rows) // 2]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(ref, axis=0).T))]
        self.s = d + (0 if straight else ref[int(np.argmin(np.abs(ref[:, 0] - zero))), 0] - d[int(np.argmin(np.abs(ref[:, 0] - zero)))])
    def at(self, s, y):
        s = min(max(s, self.s[0]), self.s[-1]); y = min(max(y, self.ys[0]), self.ys[-1])
        i = min(len(self.s) - 2, max(0, int(np.searchsorted(self.s, s, 'right')) - 1)); j = min(len(self.ys) - 2, max(0, int(np.searchsorted(self.ys, y, 'right')) - 1))
        a, b = (s - self.s[i]) / (self.s[i + 1] - self.s[i]), (y - self.ys[j]) / (self.ys[j + 1] - self.ys[j]); P = self.P
        return (P[j, i] * (1 - a) + P[j, i + 1] * a) * (1 - b) + (P[j + 1, i] * (1 - a) + P[j + 1, i + 1] * a) * b
    def nor(self, s, y):
        e = 0.6; p, q = self.at(s - e, y), self.at(s + e, y); a = np.array([q[0] - p[0], q[1] - p[1], 0.0])
        e = 0.35; y0, y1 = max(self.ys[0], y - e), min(self.ys[-1], y + e); p, q = self.at(s, y0), self.at(s, y1); b = np.array([q[0] - p[0], q[1] - p[1], y1 - y0])
        n = np.cross(a, b) * -1.0; l = np.linalg.norm(n); n = n / l if l > 1e-9 else np.array([0, 1.0, 0])
        return n if self.straight or n[1] > -0.4 else -n
    def place(self, side, off=0.0):
        """(s, y) -> the point and which way its side looks."""
        def f(s, y, deep=0.0):
            p, n = self.at(s, y), self.nor(s, y); o = off - deep
            return (p[0] + n[0] * o, side * (p[1] + n[1] * o), y + n[2] * o), (n[0], side * n[1], n[2])
        return f
    def lines(self): return list(self.s), list(self.ys)
    def outline(self, y):
        """Her edge at y as one closed line, both sides."""
        L = [tuple(self.at(s, y)) for s in self.s]; return Polygon(L + [(u, -v) for u, v in reversed(L)]).buffer(0)


class Paint:
    """One shape on a sheet: its colour (a hex, or f(s, y) -> hex), what it is of, how deep it lies under the sheet; cheek: its reveal's colour; hole: only the reveal."""
    def __init__(self, shape, col, part='metal', deep=0.0, cheek=None, hole=False, lit=False):
        self.shape, self.col, self.part, self.deep, self.cheek, self.hole, self.lit = shape.buffer(0), col, part, deep, cheek, hole, lit


def sheet(k, place, region, base, paints=(), ss=(), ys=(), part='metal', tint=None, flat=None):
    """A sheet over `region` (a shape in (s, y)), its paints cut into it. ss, ys: where it bends or is to have corners. flat: one way for all of it to look."""
    region = region.buffer(0); x0, y0, x1, y1 = region.bounds; paints = [p for p in paints if p.shape.intersects(region)]
    L = [region.boundary, *[p.shape.intersection(region).boundary for p in paints]]
    L += [LineString([(s, y0 - 1), (s, y1 + 1)]).intersection(region) for s in ss if x0 + 0.02 < s < x1 - 0.02] + [LineString([(x0 - 1, y), (x1 + 1, y)]).intersection(region) for y in ys if y0 + 0.02 < y < y1 - 0.02]
    net = shapely.union_all([q for q in L if not q.is_empty], grid_size=0.01)
    faces = shapely.get_parts(shapely.polygonize([q for q in shapely.get_parts(net) if q.geom_type == 'LineString']))
    tree = [shapely.prepared.prep(p.shape) for p in paints] if paints else []; tint = tint or (lambda s, y, c: c); whole = shapely.prepared.prep(region.buffer(0.02))
    for f in faces:
        if f.area < 1e-4: continue
        m = f.representative_point()
        if not whole.contains(m): continue
        p = next((q for q, t in zip(reversed(paints), reversed(tree)) if t.contains(m)), None); c, d, what = (p.col, p.deep, p.part) if p else (base, 0.0, part)
        col = lambda s, y: tint(s, y, c(s, y) if callable(c) else c)
        if not (p and p.hole):
            ring = list(f.exterior.coords)[:-1]; convex = not f.interiors and len(ring) == 4 and abs(f.convex_hull.area - f.area) < 1e-3
            for T in ([ring] if convex else [list(t.exterior.coords)[:-1] for t in shapely.get_parts(shapely.constrained_delaunay_triangles(f))]):
                Q = [place(s, y, d) for s, y in T]; P = [q[0] for q in Q]
                if p and p.lit: k.face(what, P, col(m.x, m.y), Q[0][1], lit=True)
                elif flat or what == 'glass': k.face(what, P, col(m.x, m.y) if what == 'glass' else (lambda *a, M=dict(zip(P, T)): col(*M[a])), tuple(np.mean([q[1] for q in Q], 0)))
                else: k._smooth(what, P, [q[1] for q in Q], [parts.soft(col(*t)) for t in T])
        if p and (d > 0.04 or p.hole):                        # the reveal: the edges of this piece that are the shape's own
            edge = p.shape.boundary; ring = list(f.exterior.coords)
            for a, b in zip(ring, ring[1:]):
                mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if edge.distance(mid) > 0.012 or region.boundary.distance(mid) < 0.012: continue
                A, B, C, D = place(*a, 0.0), place(*b, 0.0), place(*b, d), place(*a, d); g = place(m.x, m.y, d / 2)[0]; h = [(A[0][i] + C[0][i]) / 2 for i in range(3)]
                n = parts.normal_of([(q[0][0], q[0][2], q[0][1]) for q in (A, B, C, D)]); n = (n[0], n[2], n[1]); s = 1 if sum((g[i] - h[i]) * n[i] for i in range(3)) >= 0 else -1
                c2 = p.cheek if p.cheek is not None else base; k.face(part, [A[0], B[0], C[0], D[0]], parts.dim(c2(*a) if callable(c2) else c2, 0.94), tuple(s * i for i in n))


def deck(k, shape, y, base, paints=(), part='metal', up=True, step=9.0, tint=None):
    """A deck, or a roof: a shape in (u, v) at the height y (a figure, or f(u, v)), with what is painted on it."""
    h = y if callable(y) else (lambda u, v: y); x0, y0, x1, y1 = shape.bounds
    ss = [x0 + (x1 - x0) * i / max(1, round((x1 - x0) / step)) for i in range(1, max(1, round((x1 - x0) / step)))]; vs = [v for v in (y0 + (y1 - y0) * i / max(1, round((y1 - y0) / step)) for i in range(1, max(1, round((y1 - y0) / step))))]
    n = (0, 0, 1 if up else -1); sheet(k, lambda u, v, d=0.0: ((u, v, h(u, v) - d * n[2]), n), shape, base, paints, ss, vs, part, tint, flat=True)


def wall(k, line, y0, y1, col, paints=(), out=None, closed=False, part='metal', step=8.0, lean=0.0, ys=()):
    """A wall along a line of corners [(u, v)...] (its outside to the right of the way when out is None, else away from the point `out`), y0 and y1 figures or
    f(u, v); its paints in (metres along the line, y)."""
    P = [np.array(p, float) for p in line] + ([np.array(line[0], float)] if closed else []); s = 0.0; f0, f1 = (q if callable(q) else (lambda u, v, q=q: q) for q in (y0, y1))
    for a, b in zip(P, P[1:]):
        l = float(np.linalg.norm(b - a))
        if l < 1e-6: continue
        d = (b - a) / l; n = np.array([-d[1], d[0]])
        if out is not None and np.dot(n, (a + b) / 2 - np.array(out)) < 0: n = -n
        def place(t, y, deep=0.0, a=a, d=d, n=n, s=s): q = a + d * (t - s) - n * (deep + lean * max(0, y - f0(*a))); return (q[0], q[1], y), (n[0], n[1], 0.0)
        R = Polygon([(s, f0(*a)), (s + l, f0(*b)), (s + l, f1(*b)), (s, f1(*a))]); m = max(1, round(l / step))
        if R.is_valid and R.area > 1e-4: sheet(k, place, R, col, paints, [s + l * i / m for i in range(1, m)], ys, part, flat=True)
        s += l


def words(body, h, font='BoldItalic', wide=None, slant=0.0):
    """Letters as shapes, their foot at 0, from 0 along: h the capitals' height, wide: how long all of it is to be."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = 1.0; cu.resolution_u = 2; cu.font = bpy.data.fonts.load(font if '/' in font else INTER % font, check_existing=True)
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    G = unary_union([Polygon([(me.vertices[i].co.x, me.vertices[i].co.y) for i in p.vertices]).buffer(1e-4) for p in me.polygons]); ev.to_mesh_clear(); bpy.data.objects.remove(ob)
    x0, y0, x1, y1 = G.bounds; q = h / y1; G = shapely.affinity.affine_transform(G, [q, slant * q, 0, q, -x0 * q, 0])
    if wide: G = shapely.affinity.scale(G, wide / (G.bounds[2] - G.bounds[0]), 1, origin=(0, 0))
    return G.simplify(h * 0.006)


def put(shape, s, y, side=1):
    """Letters set down with their left end at s as one reads them: along her to starboard, back along her to port (s: the end that stands further aft)."""
    if side > 0: return shapely.affinity.translate(shape, s, y)
    w = shape.bounds[2]; return shapely.affinity.translate(shapely.affinity.scale(shape, -1, 1, origin=(0, 0)), s + w, y)


def ribbon(P, w):
    """A stripe along the points P [(s, y, how wide)...] or all w wide, drawn smooth."""
    if len(P[0]) == 2: P = [(*p, w) for p in P]
    L = curve([p[:2] for p in P], 1.2); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; K = [d[int(np.argmin(np.hypot(L[:, 0] - p[0], L[:, 1] - p[1])))] for p in P]
    W = np.interp(d, K, [p[2] for p in P]); T = np.gradient(L, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]] * W[:, None] / 2
    return Polygon(np.vstack([L + N, (L - N)[::-1]])).buffer(0)


def leaf(P): return Polygon(curve(P, 1.2)).buffer(0)


def rows(a0, a1, step, y0, y1, w, skip=()):
    """Windows in a row: [(a, box)...]."""
    n = round((a1 - a0) / step); return [(a, box(a - w / 2, y0, a + w / 2, y1)) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1)) if not any(p < a < q for p, q in skip)]
