"""Flat ornament on a front, cut like a carver's board: outlines in (s, y) of a Front (metres along it, the map's height), laid at a depth `o` out from its face.

    G = Polygon(outline); fill(F, 'brick', G.difference(niches), 0.0, BRICK, 1.5); rim(F, 'brick', niche, -0.35, 0.0, BRICK, inward=True)
    plate(F, 'plaster', strip([(1, 2), (2, 3), ...], 0.16), 0.0, 0.12, STONE)
"""
import math

import shapely
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

geoms = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1e-4]


def smooth(pts, m=3, closed=False):
    """A soft line through its points (Catmull-Rom), m steps from one to the next."""
    n = len(pts); out = []; at = lambda i: pts[i % n] if closed else pts[max(0, min(n - 1, i))]
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for j in range(m):
            t = j / m; out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return out if closed else out + [tuple(pts[-1])]


def strip(pts, w, m=3, cap='flat'): return LineString(smooth(pts, m) if m > 1 else pts).buffer(w / 2, cap_style=cap, quad_segs=2)
def disc(s, y, r, n=14): return Polygon([(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
def rect(s0, y0, s1, y1): return sbox(min(s0, s1), min(y0, y1), max(s0, s1), max(y0, y1))
def mirror(g, m): return shapely.transform(g, lambda p: p * [-1, 1] + [2 * m, 0])
def shift(g, ds, dy): return shapely.transform(g, lambda p: p + [ds, dy])
def join(*g): return unary_union([q for q in g])


def lancet(m, w, y0, spring, top, n=6):
    """A pointed arch's opening."""
    h, r = w / 2, top - spring; R = (h * h + r * r) / (2 * h); a = math.asin(min(1, r / R)); L = [(m - h + R - R * math.cos(a * i / n), spring + R * math.sin(a * i / n)) for i in range(n + 1)]
    return Polygon([(m - h, y0), *L, *[(2 * m - s, y) for s, y in L[-2::-1]], (m + h, y0)])


def arched(m, w, y0, spring, top, n=12):
    """A round arch's opening (its rise free)."""
    return Polygon([(m - w / 2, y0), *[(m - w / 2 * math.cos(math.pi * i / n), spring + (top - spring) * math.sin(math.pi * i / n)) for i in range(n + 1)], (m + w / 2, y0)])


def tris(g):
    """A polygon with its holes as triangles, or as it is where it is a plain four-sided one."""
    c = list(g.exterior.coords)[:-1]
    if len(c) <= 4 and not g.interiors and g.convex_hull.area - g.area < 1e-4: return [c]
    return [list(t.exterior.coords)[:-1] for t in shapely.constrained_delaunay_triangles(g).geoms if t.area > 1e-6]


def fill(F, part, G, o, col, cell=0.0, out=None, lift=None, lit=False):
    """The face of an outline at depth o (a figure, or a function of (s, y)), in squares of `cell` metres."""
    N = out or F.dirs()[0]; O = o if callable(o) else (lambda s, y: o); first = len(F.k.f)
    for g in geoms(G):
        if cell:
            x0, y0, x1, y1 = g.bounds; nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); parts = []
            for i in range(nx):
                for j in range(ny): parts += geoms(g.intersection(sbox(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny)))
        else: parts = [g]
        for p in parts:
            for t in tris(p): F.quad(part, [(s, O(s, y), y) for s, y in t], col, N, lit)
    if lift:
        for f in F.k.f[first:]: f.lift = lift


def rim(F, part, G, o0, o1, col, inward=False, keep=None, holes=True):
    """The thickness along an outline's edge from o0 out to o1; inward: a hole's (it looks into the outline); keep(s, y): only where that says so of an edge's middle."""
    g_ = -1 if inward else 1
    for g in geoms(G):
        g = shapely.geometry.polygon.orient(g)
        for r in [g.exterior, *(g.interiors if holes else [])]:
            c = list(r.coords)
            for (a, ya), (b, yb) in zip(c, c[1:]):
                if keep and not keep((a + b) / 2, (ya + yb) / 2): continue
                nx, ny = (yb - ya) * g_, (a - b) * g_; F.quad(part, [(a, o0, ya), (b, o0, yb), (b, o1, yb), (a, o1, ya)], col, (nx * F.d[0], nx * F.d[1], ny))


def plate(F, part, G, o0, o1, col, side=None, cell=0.0, fine=None):
    """A flat piece standing out from o0 to o1; fine: the front (another kit's) that takes its thin edges, seen from near alone."""
    fill(F, part, G, o1, col, cell); rim(fine or F, part, G, o0, o1, col if side is None else side)


def twin(F, k):
    """The same front writing into another kit."""
    import copy
    Q = copy.copy(F); Q.k = k; Q.o, Q.ys, Q.zones = [], [], []; return Q


def line(F, part, pts, r, o, col, n=4, m=3):
    """A thin round bar along points (s, y), or (s, y, o) each, before the front."""
    q = [(p[0], p[1]) for p in pts]; q = smooth(q, m) if m > 1 else q
    F.k.tube(part, [F.P(s, o, y) for s, y in q], r, col, n)


def gone(S, M, poly):
    """The map's own houses that stand inside a polygon [(x, z)...] are not drawn (the model has them); a car goes on meeting them. Found by where they stand, so nothing
    needs changing after a new bake but to run the recipe again. A house is what hangs together of one foot (`B`, centimetres), and it goes only if six tenths of its own
    ground lie inside: a neighbour that shares a wall stays. Before the squares or their houses are there it says so."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    G = Polygon(poly).buffer(1.2); x0, z0, x1, z1 = G.bounds; done = 0
    for sx in range(int((x0 - M.G) // M.S), int((x1 - M.G) // M.S) + 1):
        for sz in range(int((z0 - M.G) // M.S), int((z1 - M.G) // M.S) + 1):
            try: s = M.square(sx, sz)
            except FileNotFoundError: print(f'  square {sx}_{sz} is not there yet: run this again after its bake'); continue
            if not len(s['X']): print(f'  square {sx}_{sz} has no houses yet: run this again after roofs.py'); continue
            m = s['X'].mean(1); near = np.where((m[:, 0] > x0 - 60) & (m[:, 0] < x1 + 60) & (m[:, 2] > z0 - 60) & (m[:, 2] < z1 + 60))[0]
            for b in np.unique(s['B'][near]):
                J = near[s['B'][near] == b]; P = np.round(s['X'][J].reshape(-1, 3)[:, [0, 2]] * 4).astype(int); u, inv = np.unique(P, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
                n, lab = connected_components(coo_matrix((np.ones(2 * len(J)), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (len(u), len(u))), False); L = lab[inv[:, 0]]
                for c in range(n):
                    t = J[L == c]; hull = shapely.MultiPoint(s['X'][t].reshape(-1, 3)[:, [0, 2]]).convex_hull
                    if hull.area < 4 or hull.intersection(G).area < 0.6 * hull.area: continue
                    q = m[t]; w = q.mean(0); r = float(np.hypot(q[:, 0] - w[0], q[:, 2] - w[2]).max()) + 0.6; o = J[L != c]; d = np.hypot(m[o][:, 0] - w[0], m[o][:, 2] - w[2]).min() if len(o) else 999
                    if d < r: print('  ! another house with the foot', int(b), 'stands', round(float(d), 1), 'm from the middle of the one that goes: look whether it is drawn')
                    S.house(int(b), float(w[0]), float(w[2]), hide=True, r=max(20, round(r * 1.5)), reach=int(np.ceil(r))); done += 1; print('  the map\'s house', int(b), 'at', round(float(w[0]), 1), round(float(w[2]), 1), 'hidden')
    return done


def outward(S):
    """Every body a car meets is met from outside, whichever way round its walls were given (`S.wall` stops who comes from the side a wall shows to: a body's ring runs against the clock
    on a map with north up). Rings and open runs of three walls and more; a wall met from both sides is left as it is. Before S.save."""
    W = S.plan['walls']; runs = []
    for q in W:
        if runs and runs[-1][-1][2:4] == q[:2] and not (len(runs[-1]) > 2 and runs[-1][0][:2] == q[:2]): runs[-1].append(q)
        else: runs.append([q])
    out = []; n = 0
    for r in runs:
        P = [q[:2] for q in r] + [r[-1][2:4]]; A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
        if len(r) > 2 and A > 0: r = [[*q[2:4], *q[:2], *q[4:]] for q in r[::-1]]; n += 1
        out += r
    W[:] = out; print(f'  {len(runs)} bodies and walls, {n} turned to face outward')


def letters(F, s, y, text, h, col, o, part='paint'):
    """Small flat gilded letters, only their faces and few corners a letter (Front.sign's have edges and rounder curves: for a name seen near)."""
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = h / 0.72; cu.align_x = 'CENTER'; cu.resolution_u = 1; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); N = F.dirs()[0]
    for p in me.polygons:
        V = [me.vertices[i].co for i in p.vertices]
        for i in range(1, len(V) - 1):
            if abs((V[i].x - V[0].x) * (V[i + 1].y - V[0].y) - (V[i + 1].x - V[0].x) * (V[i].y - V[0].y)) > h * h * 1e-3: F.quad(part, [(s + q.x, o, y + q.y) for q in (V[0], V[i], V[i + 1])], col, N)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)


def lighter(main, fine, step=6):
    """After the shade, what nobody sees is left out of the file: colours in steps of `step` of 255, a place in the stones' picture for what has none (paint, glass, lamps, leaves), and the
    thin iron of the near kit is plain paint (a grain on a bar of 3 cm is lost). A fifth off."""
    for k in (main, fine):
        for f in k.f:
            if k is fine and f.part == 'metal': f.part = 'paint'
            if f.part in ('paint', 'sheet', 'lamp', 'glass', 'net'): f.uv = [(0.0, 0.0)] * len(f.p)
            f.c = [tuple(min(1.0, round(q * 255 / step) * step / 255) for q in c) for c in f.c]
