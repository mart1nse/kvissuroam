"""What the three recipes of Tamme staadion share (tamme.py the grandstand, tammeplats.py the field and all that stands on it, tammekyljed.py the grounds round it;
tools/tartu/README.md, "Tamme staadion"): one frame for all of it and the small things that come again: railings, bar fences, windows, letters, wire.

The field frame: its middle is the pitch's, u runs along the pitch (north-west to south-east), w across it towards the grandstand and Kungla street. Read off the Land Board's straight
air photo of 2024 (the running track's lanes lie on the standard 400 m oval to within 10 cm), heights off the laser flight. y is the map's height (LAS - 34)."""
import math

import bpy

from tartu import Kit, M, Site, dim, mixed                     # noqa: F401
import parts

parts.GRAIN.update(sport=1.0, bars=1.0, mark=1.0, poly=1.0, netting=1.0)
parts.hold(0.45)                                                  # (its red seats and its track are what everybody knows it by)
MID, DEG = (975.5, 4385.5), 50.28
_c, _s = math.cos(math.radians(DEG)), math.sin(math.radians(DEG))
X = lambda u, w: (MID[0] + u * _c - w * _s, MID[1] + u * _s + w * _c)      # (field frame -> the game's x, z)
G = lambda u, w: float(M.ground(*X(u, w)))                                 # (the map's ground there)
BLACK, STEEL, ZINC, WHITE = 0x2c2d33, 0x55585f, 0xaeb2b6, 0xeeede8
CONC, CONCD = 0xb3aea4, 0x9a958c


def site(name, u, w, y0):
    S = Site(name, X(u, w), y0); k, f = Kit(S.y0), Kit(S.y0)
    return S, k, f, S.turn(k, MID, DEG, f)


def span(a, b, long):
    """The places that cut a to b in equal pieces of about `long`."""
    n = max(1, round(abs(b - a) / long)); return [a + (b - a) * i / n for i in range(n + 1)]


def bay(S, a, b, ya, yb, h, kg, wide=0.15):
    """One length of a fence from a to b (u, w) that a car knocks out whole (Martin, 1 Jan 2027: "let al the fencings be breakable"): a line of plan.json's `bays`, no wall.
    What is drawn of it is found by tools/loose/fences.mjs, so nothing of it may run on into the next length; wide: how far from the line its things reach."""
    p, q = X(*a), X(*b); S.plan.setdefault('bays', []).append([round(v, 2) for v in (*p, *q, ya, yb, h)] + [kg, wide])


def rail(t, pts, h=1.05, every=2.0, col=STEEL, bars=3, r=0.024, post=0.05, foot=0.0, part='metal', loose=None):
    """A pipe railing along pts [(u, w, y)...]: posts, a hand rail and `bars` thinner ones under it."""
    q = t.small()
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a[:2], b[:2]); n = max(1, round(L / every)); at = lambda s: tuple(a[i] + (b[i] - a[i]) * s for i in range(3))
        for i in range(n + 1 if b == pts[-1] else n):
            u, w, y = at(i / n); t.box(part, u - post / 2, u + post / 2, w - post / 2, w + post / 2, y - foot, y + h, col)
        for c, d in zip(*[[at(i / n) for i in range(n + 1)][k:] for k in (0, 1)]) if loose else [(a, b)]:
            t.bar(part, (*c[:2], c[2] + h), (*d[:2], d[2] + h), r * 2.2, r * 2.0, col)
            for i in range(bars):
                y = h * (i + 1) / (bars + 1); q.bar(part, (*c[:2], c[2] + y), (*d[:2], d[2] + y), r * 1.2, r * 1.2, col, 'az')
            if loose: bay(loose, c[:2], d[:2], c[2], d[2], h, round(9 * math.dist(c[:2], d[:2])))


def sheet(t, part, a, b, y0, y1, col, y2=None, y3=None):
    """An upright sheet of wire from a to b (u, w), its uv in metres from a's foot (y0, y1 at a, y2, y3 at b): 'mesh', 'twine', 'bars'."""
    L = math.dist(a, b); y2 = y0 if y2 is None else y2; y3 = y1 if y3 is None else y3; n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L, 0)
    t.face(part, [(*a, y0), (*b, y2), (*b, y3), (*a, y1)], col, n, uv=[(0, 0), (L, 0), (L, y3 - y2), (0, y1 - y0)])


def barfence(t, pts, h=1.9, col=BLACK, gap=2.5, ground=None, loose=None):
    """Black steel bars with spikes between posts, as along Kungla street."""
    q = t.small()
    for a, b in zip(pts, pts[1:]):
        P = [(x, a[1] + (b[1] - a[1]) * (i / max(1, len(span(0, math.dist(a, b), gap)) - 1))) for i, x in enumerate(span_n(a[0], b[0], len(span(0, math.dist(a, b), gap)) - 1))]
        for i, p in enumerate(P):
            y = (ground or G)(*p); t.box('paint', p[0] - 0.04, p[0] + 0.04, p[1] - 0.04, p[1] + 0.04, y - 0.2, y + h + 0.12, col)
            if i + 1 == len(P): break
            r = P[i + 1]; z = (ground or G)(*r); sheet(t, 'bars', p, r, y + 0.1, y + h, col, z + 0.1, z + h)
            for e in (0.24, h - 0.22): t.bar('metal', (*p, y + e), (*r, z + e), 0.03, 0.045, col, 'az')
            if loose: loose(p, r, y, z, h)


def span_n(a, b, n): return [a + (b - a) * i / max(1, n) for i in range(max(1, n) + 1)]


def wire(t, pts, h, col=0x5f7a66, post=0x6c8a74, gap=5.0, part='netting', r=0.04, solid=None, top=True, mid=0):
    """A high fence of wire between round posts (the artificial pitch, the courts)."""
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / gap)); at = lambda s: (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)
        for i in range(n + 1):
            p = at(i / n); y = G(*p)
            if i < n or b == pts[-1]: t.tube('paint', [(*p, y - 0.1), (*p, y + h + 0.05)], r, post, 6)
            if i == n: break
            q = at((i + 1) / n); z = G(*q); sheet(t, part, p, q, y + 0.03, y + h, col, z + 0.03, z + h)
            if top: t.bar('metal', (*p, y + h), (*q, z + h), 0.04, 0.04, post, 'az')
            if mid: t.small().bar('metal', (*p, y + mid), (*q, z + mid), 0.05, 0.05, post)
            if solid: bay(solid, p, q, y, z, h, round((3 + 2.4 * h) * math.dist(p, q)))


def window(t, a, b, y0, y1, n=2, frame=WHITE, deep=0.10, glass=0x8290a0, sill=True, bar=0.07, cross=None):
    """A framed window in a wall that goes from a to b (u, w) with the street to its left (w down): its glass `deep` behind the frame's face, which stands 3 cm proud."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (d[1], -d[0]); p = lambda s, e, y: (a[0] + d[0] * s + o[0] * e, a[1] + d[1] * s + o[1] * e, y); O = (*o, 0)
    t.face('glass', [p(0, 0.012, y0), p(L, 0.012, y0), p(L, 0.012, y1), p(0, 0.012, y1)], glass, O)
    def stick(s0, s1, h0, h1, e=0.06):
        t.face('paint', [p(s0, e, h0), p(s1, e, h0), p(s1, e, h1), p(s0, e, h1)], frame, O)
        t.face('paint', [p(s0, 0, h1), p(s1, 0, h1), p(s1, e, h1), p(s0, e, h1)], frame, (0, 0, 1)); t.face('paint', [p(s0, 0, h0), p(s1, 0, h0), p(s1, e, h0), p(s0, e, h0)], dim(frame, 0.8), (0, 0, -1))
        for s, g in ((s0, -1), (s1, 1)): t.face('paint', [p(s, 0, h0), p(s, e, h0), p(s, e, h1), p(s, 0, h1)], dim(frame, 0.92), (d[0] * g, d[1] * g, 0))
    stick(0, L, y0, y0 + bar); stick(0, L, y1 - bar, y1)
    for i in range(n + 1): s = L * i / n; stick(min(L - bar, max(0, s - bar / 2)), min(L, max(bar, s + bar / 2)), y0 + bar, y1 - bar)
    if cross: stick(bar, L - bar, y0 + (y1 - y0) * cross - 0.03, y0 + (y1 - y0) * cross + 0.03, 0.05)
    if sill:
        t.face('metal', [p(-0.06, 0, y0 + 0.01), p(L + 0.06, 0, y0 + 0.01), p(L + 0.06, 0.16, y0 - 0.02), p(-0.06, 0.16, y0 - 0.02)], ZINC, (0, 0, 1)); t.face('metal', [p(-0.06, 0.16, y0 - 0.06), p(L + 0.06, 0.16, y0 - 0.06), p(L + 0.06, 0.16, y0 - 0.02), p(-0.06, 0.16, y0 - 0.02)], dim(ZINC, 0.8), O)


def letters(t, a, b, y, text, h, col, o=0.05, font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', depth=0.03, space=1.12, part='paint', flat=False, mid=False):
    """Letters on the wall from a towards b (as window), their foot at y; flat: lying on the ground, its top to the left of the way; mid: a is their middle."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0])
    cu = bpy.data.curves.new('t', 'FONT'); cu.body, cu.size, cu.resolution_u, cu.space_character = text, h * 1.37, 2, space; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.extrude = 0 if flat else depth / 2
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    x0 = min(p.co.x for p in me.vertices); x1 = max(p.co.x for p in me.vertices); X_ = lambda x: x - x0 if flat else x1 - x - ((x1 - x0) / 2 if mid else 0)       # (upright: read from the side it faces, so its first letter is the far one)
    for p in me.polygons:
        if p.normal.z < -0.5: continue
        q = [me.vertices[i].co for i in p.vertices]
        if flat: P = [(a[0] + d[0] * X_(c.x) + n[0] * c.y, a[1] + d[1] * X_(c.x) + n[1] * c.y, y) for c in q]; out = (0, 0, 1)
        else: P = [(a[0] + d[0] * X_(c.x) + n[0] * (o + c.z), a[1] + d[1] * X_(c.x) + n[1] * (o + c.z), y + c.y) for c in q]; out = (-d[0] * p.normal.x + n[0] * p.normal.z, -d[1] * p.normal.x + n[1] * p.normal.z, p.normal.y)
        c = col if p.normal.z > 0.5 else dim(col, 0.65)
        for i in range(1, len(P) - 1): t.face(part, [P[0], P[i], P[i + 1]], c, out, lit=True)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)


def tris(poly, cell=8.0):
    """An outline (no holes, any shape; or a shapely one) cut into cells and those into triangles."""
    from shapely.geometry import Polygon, box
    from shapely.ops import triangulate
    from shapely import constrained_delaunay_triangles as cdt
    P = poly if hasattr(poly, 'bounds') else Polygon(poly); x0, y0, x1, y1 = P.bounds; out = []
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            g = P.intersection(box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < 1e-3: continue
                c = list(q.exterior.coords)[:-1]
                if len(c) == 4 and not q.interiors and q.convex_hull.area - q.area < 1e-6: out.append(c)
                else: out += [list(r.exterior.coords)[:-1] for r in cdt(q).geoms if r.area > 1e-4]
    return out


GRASS, TARTAN, TURF, COURT = ((0.05 + 0.1 * n, 0) for n in range(4))   # (what a corner of 'sport' is: src/world/tartu/tammeground.js)


def lay(t, part, poly, col, y=None, up=0.03, cell=2.0, tone=0.0, kind=None):
    """Ground laid over the map's own, `up` over it (its height asked at every corner), or level at y."""
    for c in tris(poly, cell):
        k = 1 + tone * math.sin(c[0][0] * 1.7 + c[0][1] * 2.3); t.face(part, [(*p, (G(*p) + up) if y is None else (y(*p) if callable(y) else y)) for p in c], dim(col, k) if tone else col, (0, 0, 1), lit=True, uv=[kind] * len(c) if kind else None)


def mark(t, pts, wide=0.05, col=0xeae4de, up=0.036, cell=2.5, y=None):
    """A painted line along pts [(u, w)...] on the ground laid there."""
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, math.ceil(L / cell)); ox, oy = -(b[1] - a[1]) / L * wide / 2, (b[0] - a[0]) / L * wide / 2
        for i in range(n):
            p, q = ((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s) for s in (i / n, (i + 1) / n)); c = [(p[0] - ox, p[1] - oy), (q[0] - ox, q[1] - oy), (q[0] + ox, q[1] + oy), (p[0] + ox, p[1] + oy)]
            t.face('mark', [(*e, (y or G)(*e) + up) for e in c], col, (0, 0, 1), lit=True)


def arc(u, w, r, a0, a1, step=8.0): n = max(2, math.ceil(abs(a1 - a0) / step)); return [(u + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), w + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def goal(S, t, u, w, turn, wide=7.32, high=2.44, deep=2.0, top=0.9, col=WHITE, net=0xd8dcd8, solid=True):
    """A goal whose mouth's middle is at (u, w), its net behind it the way `turn` (degrees from +u) says."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); y = G(u, w); p = lambda a, b, h: (u + b * c - a * s, w + b * s + a * c, y + h); H = wide / 2
    for g in (-1, 1):
        t.tube('paint', [p(g * H, 0, -0.1), p(g * H, 0, high)], 0.06, col, 8); t.tube('paint', [p(g * H, 0, high), p(g * H, top, high), p(g * H, deep, 0.05), p(g * H, 0, 0.05)], 0.028, col, 5)
        t.face('twine', [p(g * H, 0, 0.03), p(g * H, deep, 0.03), p(g * H, top, high)], net, (-s * g, c * g, 0), uv=[(0, 0), (deep, 0), (top, high)]); t.face('twine', [p(g * H, 0, 0.03), p(g * H, top, high), p(g * H, 0, high)], net, (-s * g, c * g, 0), uv=[(0, 0), (top, high), (0, high)])
        if solid: S.post(*X(*p(g * H, 0, 0)[:2]), 0.08, y + high)
    t.tube('paint', [p(-H - 0.06, 0, high), p(H + 0.06, 0, high)], 0.06, col, 8); t.tube('paint', [p(-H, deep, 0.05), p(H, deep, 0.05)], 0.03, col, 5)
    n = max(2, round(wide / 1.2))
    for i in range(n):                                             # (the net hangs a little between its hooks)
        a, b = -H + wide * i / n, -H + wide * (i + 1) / n; L = math.hypot(deep - top, high)
        t.face('twine', [p(a, deep, 0.03), p(b, deep, 0.03), p(b, top, high), p(a, top, high)], net, (c, s, 0.4), uv=[(a, 0), (b, 0), (b, L), (a, L)]); t.face('twine', [p(a, 0, high), p(b, 0, high), p(b, top, high), p(a, top, high)], net, (0, 0, 1), uv=[(a, 0), (b, 0), (b, top), (a, top)])
    if solid: S.wall(X(*p(-H, 0, 0)[:2]), X(*p(-H, deep, 0)[:2]), X(*p(H, deep, 0)[:2]), X(*p(H, 0, 0)[:2]), top=y + high * 0.8, both=True)
