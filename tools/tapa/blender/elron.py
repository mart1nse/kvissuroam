"""The orange electric train at Tapa's platform (Martin, 24 Dec 2026, with three photographs of the real ones: "perhaps some more detail on the elron
tapa train"): its end car with the cab and its middle one, u along the track, v across it, nought on the rails' tops, measured off those pictures
(the wheels' 2.7 m apart say how many pixels a metre is).

Nothing of the paint lies on the body as a sheet of its own, and there is no picture: the body is one surface (`Skin`: a ring round the car, drawn in to
the nose level by level), the livery's lines and curves, the windows with their frames and the panels' seams are drawn on it flat, cut one another
into fields (`carve`), and each field is a piece of the surface in its own colour. So every edge is sharp at any distance and nothing blinks.
The far forms are the same drawing with its small things left out.

    /path/to/python-with-bpy tools/tapa/blender/elron.py          (-> public/data/tln/bake/tapa-train.bin; src/world/tapa/rails.js sets it down)
"""
import math

import numpy as np
import shapely
from shapely.geometry import LineString, MultiLineString, Polygon, box
from shapely.ops import polygonize, unary_union

import houses  # noqa: F401  (its first lines find Tallinn's tools)
from parts import Kit, dim, hold, soft, write
from station import disc, drum

ORANGE, SLATE, WHITE, RED, FRAME, GLASS, INK = 0xf06c2a, 0x46545d, 0xf0efeb, 0xb03a30, 0x6a6e70, 0x272d36, 0x202228
BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
STEEL, IRON, DARK, RUBBER = 0x9a9c9f, 0x55565b, 0x3b3c42, 0x26262b
HOLD = 0.22                                                              # (how much of the pastel pass the train takes: its orange is what it is known by)
L_END, L_MID, GAP = 20.2, 17.2, 0.15                                     # (a car's length, and from its end to the middle of the joint)
NOSE = 3.3                                                               # (from the tip back to where the body is straight)

# the ring round the car from the skirt's foot over the roof to its middle (half width, height), and level by level how far behind the tip the
# nose's middle stands, how deep its corner is rounded, and how square that corner is
RING = [(1.60, 0.50), (1.66, 0.80), (1.70, 1.20), (1.72, 1.60), (1.72, 3.00), (1.70, 3.40), (1.655, 3.78), (1.57, 4.04), (1.44, 4.20), (1.25, 4.34), (1.0, 4.44), (0.7, 4.51), (0.35, 4.55), (0.0, 4.56)]
TIP = [(0.5, 0.17), (0.72, 0.12), (1.1, 0.04), (1.5, 0.0), (1.7, 0.02), (2.09, 0.12), (2.6, 0.29), (3.2, 0.60), (3.68, 0.97), (4.05, 1.40), (4.2, 1.64), (4.34, 1.95), (4.44, 2.26), (4.51, 2.55), (4.56, 2.95)]
DEEP = [(0.5, 1.9), (1.6, 1.9), (2.6, 1.6), (3.4, 1.35), (4.2, 1.1), (4.44, 0.8), (4.56, 0.34)]
SQUARE = [(0.5, 2.6), (1.6, 2.6), (2.6, 3.0), (3.4, 3.6), (4.2, 3.2), (4.5, 2.5), (4.56, 2.2)]


def smooth(P, n=10):
    """A curve through the points (Catmull-Rom), its ends kept."""
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return [*out, tuple(P[-1])]


class Skin:
    """Half the body (v over 0) as a sheet: t along it, nought where the nose begins and forward from there round the corner to its middle (T m), g up
    round the ring in metres. `car`: its u where the nose begins; `at` a sheet's point as (u, v, y), `out` the way it looks."""
    T = 4.3

    def __init__(self, u0, nose):
        self.u0, self.nose = u0, nose
        r = np.array(smooth(RING, 24)); self.g = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); self.w, self.y = r[:, 0], r[:, 1]; self.G = float(self.g[-1])
        f = lambda tab: np.interp(self.y, *np.array(tab).T)
        tip, deep, sq = np.interp(self.y, *np.array(smooth(TIP, 12)).T), f(DEEP), f(SQUARE); q = np.linspace(0, math.pi / 2, 90); F = np.linspace(0, 1, 181); self.F = F; self.S, self.V = [], []
        for w, n, d, p in zip(self.w, tip, deep, sq):
            s = np.concatenate([[NOSE], n + d * (1 - np.maximum(np.sin(q), 1e-9) ** (2 / p))]); v = np.concatenate([[w], w * np.maximum(np.cos(q), 0) ** (2 / p)]); v[-1] = 0.0
            a = np.concatenate([[0], np.cumsum(np.hypot(np.diff(s), np.diff(v)))]); a /= a[-1]; self.S.append(np.interp(F, a, s)); self.V.append(np.interp(F, a, v))
        self.S, self.V = np.array(self.S), np.array(self.V)

    def up(self, y): return float(np.interp(y, self.y, self.g))

    def side(self, s, y):
        """The sheet's point that stands s behind the nose's tip, y high."""
        g = self.up(y)
        if s >= NOSE or not self.nose: return (NOSE - s, g)
        i = np.searchsorted(self.g, g); row = self.S[min(i, len(self.S) - 1)]; return (float(np.interp(-s, -row, self.F)) * self.T, g)

    def front(self, v, y):
        """The one v from the middle, seen from ahead."""
        g = self.up(y); i = min(np.searchsorted(self.g, g), len(self.V) - 1); return (float(np.interp(-v, -self.V[i], self.F)) * self.T, g)

    def at(self, t, g):
        g = min(max(g, 0.0), self.G)
        if t <= 0 or not self.nose: return (self.u0 + t, float(np.interp(g, self.g, self.w)), float(np.interp(g, self.g, self.y)))
        i = min(max(np.searchsorted(self.g, g) - 1, 0), len(self.g) - 2); k = (g - self.g[i]) / (self.g[i + 1] - self.g[i]); f = min(t / self.T, 1.0)
        s, v = ((1 - k) * np.interp(f, self.F, M[i]) + k * np.interp(f, self.F, M[i + 1]) for M in (self.S, self.V))
        return (self.u0 + NOSE - float(s), float(v), float(self.y[i] + (self.y[i + 1] - self.y[i]) * k))

    def out(self, t, g):
        e = 0.03; a, b = (np.array(self.at(t + d, g)) for d in (-e, e)); c, d = (np.array(self.at(t, g + q)) for q in (-e, e)); n = np.cross(d - c, b - a)
        if self.nose and t > self.T - 0.05: n[1] = 0.0                    # (its middle: the other half begins)
        if g > self.G - 0.02: n = np.array([0.0, 0.0, 1.0])
        return tuple(n / (np.linalg.norm(n) or 1.0))


def carve(dom, fields, cuts, tol=0.004):
    """The sheet `dom` cut by the fields' edges (each (area, kind), a later one over an earlier) and by plain lines: [(triangles, kinds from under to over)].
    The pieces share their corners, so there is no gap and nothing lies on anything."""
    F = [(p if p.is_valid else p.buffer(0), k) for p, k in ((p.simplify(tol), k) for p, k in fields)]
    net = unary_union(shapely.unary_union([dom.boundary, *[p.boundary.intersection(dom) for p, _ in F], *[LineString(c).intersection(dom) for c in cuts]], grid_size=0.002)); out = []
    for f in polygonize(net):
        if f.area < 2e-5: continue
        q = f.representative_point()
        if not dom.contains(q): continue
        out.append(([list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(f).geoms], [k for p, k in F if p.contains(q)]))
    return out


def tinted(kinds):
    """What a piece is: its colour, the seams over it taken as shade; or the word of a thing that is made otherwise."""
    c, q, part = ORANGE, 1.0, 'paint'
    for k in kinds:
        if k == 'seam': q = 0.62
        elif isinstance(k, str): c, q, part = k, 1.0, k
        elif isinstance(k, tuple): c, q, part = k[1], 1.0, k[0]
        else: c, q, part = k, 1.0, 'paint'
    return c, q, part


def dress(k, skin, pieces, lift=0.0, foot=True):
    """The pieces onto the car, both sides of it."""
    for tris, kinds in pieces:
        c, q, part = tinted(kinds)
        if isinstance(c, str): continue                                   # ('hole')
        base = soft(c)
        for tri in tris:
            P = [skin.at(*p) for p in tri]; N = [skin.out(*p) for p in tri]; P = [tuple(a + b * lift for a, b in zip(p, n)) for p, n in zip(P, N)]
            C = [tuple(x * q * (1 - 0.3 * max(0.0, 1 - (p[2] - 0.5) / 0.7) ** 1.5 if foot else 1.0) for x in base) for p in P]       # (the road's dirt towards its foot)
            for o in (1, -1):
                n = len(k.f); k._smooth(part, [(p[0], p[1] * o, p[2]) for p in P], [(m[0], m[1] * o, m[2]) for m in N], C)
                for f in k.f[n:]: f.lit = True


def rounded(s0, s1, y0, y1, r): return box(s0 + r, y0 + r, s1 - r, y1 - r).buffer(r, quad_segs=3)


def ribbon(P, W, n=8):
    """A band along the points P whose width goes through W."""
    c = np.array(smooth(P, n)); w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(W)), W) / 2; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1) * w[:, None]
    return Polygon([*(c + m), *(c - m)[::-1]]).buffer(0)


_font = {}


def letters(word):
    """The word's letters as triangles, a capital 1 high, its middle at nought."""
    if word not in _font:
        import bpy
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = word; cu.size = 1 / 0.72; cu.align_x = 'CENTER'; cu.resolution_u = 2; cu.font = bpy.data.fonts.load(BOLD, check_existing=True)
        ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = [(q.co.x, q.co.y) for q in me.vertices]
        _font[word] = [[V[p.vertices[0]], V[p.vertices[i]], V[p.vertices[i + 1]]] for p in me.polygons for i in range(1, len(p.vertices) - 1)]; bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return _font[word]


def write_on(k, skin, word, s, y, h, col, part='paint', front=False, wide=0.86, off=0.01):
    """A word on both the car's sides (its middle s behind the tip), or across its nose; read from left to right from outside."""
    c = soft(col)
    for o in ((1,) if front else (1, -1)):
        for tri in letters(word):
            P, N = [], []
            for a, b in tri:
                a, b = a * h * wide, y + b * h
                if front: p = skin.front(abs(a), b); w = 1 if a < 0 else -1                     # (seen from ahead, v to the left)
                else: p = skin.side(s - a * o, b); w = o                                        # (seen from v over 0 the car's front is on the right)
                q, n = skin.at(*p), skin.out(*p); P.append((q[0] + n[0] * off, (q[1] + n[1] * off) * w, q[2] + n[2] * off)); N.append((n[0], n[1] * w, n[2]))
            m = len(k.f); k._smooth(part, P, N, [c] * 3)
            for f in k.f[m:]: f.lit = True


def livery(skin, L, nose, door, panes, fine):
    """The drawing on one side: [(area on the sheet, kind)], a later one over an earlier."""
    Y = skin.up; S = lambda s, y: skin.side(s, y); flat = lambda p: shapely.transform(shapely.segmentize(p, 0.25) if nose and p.bounds[0] < NOSE else p, lambda q: np.array([S(*c) for c in q])); F = []; end = L + 0.5
    def add(p, kind): F.append((p, kind))
    def lane(a, b, y0, y1, kind): add(Polygon([S(a, y0), S(a, y1), S(b, y1), S(b, y0)]), kind)
    if nose:
        # the dark roof that comes down round the windscreen to the lamps; the band over the windows that widens to the cab; the windows' band with its round end
        arc = smooth([skin.front(1.17, 2.31), skin.front(1.29, 2.62), skin.front(1.385, 2.95), S(1.15, 3.47), S(1.6, 3.8), S(2.1, 4.03), S(2.7, 4.14), S(3.4, 4.16)])
        add(Polygon([*arc, S(end, 4.16), S(end, 4.56), (skin.T + 1, skin.G + 0.1), (skin.T + 1, Y(1.8)), skin.front(0.8, 1.8), skin.front(0.87, 2.3)]), SLATE)
        add(Polygon([S(end, 3.53), S(end, 3.78), S(6.0, 3.77), S(4.5, 3.71), S(2.65, 3.60), *smooth([S(2.65, 2.25), S(3.05, 2.58), S(3.54, 2.88), S(4.2, 3.17), S(4.95, 3.37), S(5.9, 3.48), S(7.0, 3.53)])]), SLATE)
        add(Polygon([S(2.66, 2.22), S(2.66, 3.60), *smooth([S(2.6, 3.595), S(1.95, 3.48), S(1.5, 3.29), S(1.12, 2.98), S(0.8, 2.6), S(0.52, 2.22)])]), SLATE)
        add(Polygon([S(end, 1.51), S(end, 3.07), S(6.4, 3.07), *smooth([S(6.2, 3.065), S(5.55, 2.94), S(4.95, 2.62), S(4.63, 2.17), S(4.72, 1.84), S(5.05, 1.56), S(5.2, 1.5)]), S(6.6, 1.5), S(6.6, 1.51)]), SLATE)
        # the white band round the nose, drawn out into the hook over the bogie
        top = smooth([skin.front(0, 1.6), skin.front(0.84, 1.6), skin.front(1.4, 1.62), S(1.6, 1.655), S(2.65, 1.68), S(3.7, 1.69), S(4.8, 1.665), S(5.8, 1.60), S(6.7, 1.50), S(7.28, 1.40)])
        low = smooth([S(7.28, 1.40), S(7.1, 1.31), S(6.5, 1.17), S(5.6, 1.075), S(4.2, 1.0)]); inner = smooth([S(4.2, 1.02), S(4.9, 1.12), S(5.5, 1.23), S(5.86, 1.345), S(5.5, 1.435), S(4.6, 1.50), S(3.6, 1.535), S(2.65, 1.53), S(1.6, 1.49), skin.front(1.4, 1.44), skin.front(0.84, 1.42), skin.front(0, 1.42)])
        add(Polygon([*top, *low[1:], *inner]).buffer(0), WHITE)
        add(Polygon([skin.front(0, 1.6), skin.front(0.84, 1.6), skin.front(0.8, 1.8), skin.front(0, 1.8)]), RED)
    else: lane(-0.5, end, 3.53, 3.78, SLATE); lane(-0.5, end, 1.51, 3.07, SLATE)
    # the white lines that spring from the door: two over it, two down to the skirt
    D = lambda P: [(door + a, b) for a, b in P]
    for p in (ribbon(D([(0.7, 2.6), (0.98, 2.84), (1.27, 3.08), (1.36, 3.32), (1.16, 3.56), (0.6, 3.77), (-0.4, 3.92), (-1.7, 4.03), (-3.6, 4.14)]), [0.2, 0.2, 0.2, 0.17, 0.15, 0.12, 0.1, 0.08, 0.03]),
              ribbon(D([(0.7, 2.36), (1.25, 2.68), (1.9, 2.94), (2.7, 3.11), (3.6, 3.19), (4.5, 3.17), (5.1, 3.12)]), [0.24, 0.21, 0.19, 0.16, 0.13, 0.1, 0.05]),
              Polygon(D([(-0.8, 2.12), (-2.95, 1.44), (-6.4, 0.5), (-4.6, 0.5), (-2.33, 1.31), (-0.8, 1.91)])), Polygon(D([(-0.8, 1.75), (-3.65, 0.5), (-2.25, 0.5), (-0.8, 1.45)]))): add(flat(p.simplify(0.003)), WHITE)
    # the windows
    for a, b, y0, y1 in panes:
        r = rounded(a, b, y0, y1, 0.07 if fine else 0.0001)
        if fine: add(flat(r.buffer(0.045)), FRAME); add(flat(r.buffer(0.012)), INK)
        add(flat(r), ('glass', GLASS) if fine else GLASS)
    if nose:
        tri = Polygon([(1.66, 2.31), *smooth([(1.66, 3.27), (1.38, 3.12), (1.1, 2.87), (0.84, 2.58), (0.62, 2.31)])])
        if fine: tri = tri.buffer(-0.05).buffer(0.05, quad_segs=3); add(flat(tri.buffer(0.03)), INK)
        add(flat(tri), ('glass', GLASS) if fine else GLASS)
        fr = lambda P: Polygon([skin.front(*p) for p in P])
        def screen(P, r, kind):                                           # (seen from ahead, its middle where the other half begins)
            q = Polygon([*P, *[(-a, b) for a, b in P[::-1]]])
            if fine: q = q.buffer(-r).buffer(r, quad_segs=3); e = q.buffer(0.045); add(fr([(max(a, 0.0), b) for a, b in e.exterior.coords]).buffer(0), INK)
            add(fr([(max(a, 0.0), b) for a, b in q.exterior.coords]).buffer(0), kind)
        screen([(1.04, 2.64), (1.17, 3.05), (1.27, 3.4), (1.35, 3.74)], 0.07, ('glass', 0x222831) if fine else GLASS)
        screen([(1.24, 3.86), (1.10, 4.12)], 0.05, ('glass', 0x1d2027) if fine else GLASS)
        if fine: screen([(0.5, 4.205), (0.3, 4.35)], 0.02, ('glass', 0x2a3038))
        add(Polygon([skin.front(*p) for p in [(0.87, 1.87), (0.87, 2.30), (1.17, 2.31), (1.38, 2.25), (1.61, 2.10), (1.40, 1.97), (1.12, 1.885)]]), 0x33393f)
        add(fr([(0, 0.3), (0.84, 0.3), (0.84, 1.42), (0, 1.42)]), 'hole')
        add(flat(Polygon([(2.8, 0.3), (2.8, 0.52), *smooth([(2.95, 0.58), (3.35, 0.9), (3.65, 1.0)], 4), *smooth([(6.05, 1.0), (6.4, 0.92), (6.75, 0.6)], 4), (6.86, 0.52), (6.86, 0.3)])), 'hole')
    joints = [L] if nose else [0.0, L]
    for e in joints: q = 1 if e else -1; add(flat(Polygon([(e + 0.5 * q, 0.3), (e - 1.75 * q, 0.3), (e - 1.75 * q, 0.5), (e - 1.45 * q, 0.93), (e + 0.5 * q, 0.93)])), 'hole')
    add(flat(rounded(door - 0.8, door + 0.8, 0.48, 3.0, 0.05)), 'hole' if fine else WHITE)
    if not fine:
        for a in (-0.37, 0.37): add(flat(box(door + a - 0.2, 1.42, door + a + 0.2, 2.75)), GLASS)
        return F
    # the panels' seams, the hatches, the small signs over the door and the operator's plate
    y = lambda a, b, h: add(flat(box(a, h - 0.007, b, h + 0.007)), 'seam'); x = lambda s, a, b: add(flat(box(s - 0.007, a, s + 0.007, b)), 'seam')
    if nose: x(2.66, 0.5, 4.54)
    y(2.66 if nose else 0.1, L, 3.95)
    for s in np.arange(4.6 if nose else 1.9, L - 0.6, 1.95): x(s, 3.95, 4.2)
    if nose:
        for s in (4.0, 5.35, 6.7, 8.05, 9.4, 10.75): x(s, 4.2, 4.56)
        add(flat(box(5.75, 4.24, 6.35, 4.42)), 0x2f363c); add(flat(box(4.05, 1.72, 4.5, 2.0).buffer(0.01).difference(box(4.05, 1.72, 4.5, 2.0))), 'seam'); add(flat(box(4.12, 1.86, 4.22, 1.96)), INK); add(flat(box(4.27, 1.86, 4.37, 1.96)), INK)
        add(flat(shapely.Point(2.95, 1.6).buffer(0.1, quad_segs=4).difference(shapely.Point(2.95, 1.6).buffer(0.088, quad_segs=4))), 'seam')
        c = lambda a, b, col: add(flat(box(door - 1.95 + a, 3.13 + b, door - 1.95 + a + 0.3, 3.13 + b + 0.3)), col); c(0, 0, 0x3a4fa3)
        for i, col in enumerate((0xf0efeb, 0x26262b, 0x4b8fd0)): add(flat(Polygon([(door - 2.36 - 0.04 * i, 3.16 + 0.08 * i), (door - 2.6 - 0.04 * i, 3.16 + 0.08 * i), (door - 2.64 - 0.04 * i, 3.24 + 0.08 * i), (door - 2.4 - 0.04 * i, 3.24 + 0.08 * i)])), col)
    for a in (-0.38, 0.28): add(flat(box(door + a, 3.16, door + a + 0.14, 3.27)), 0x2b3138)
    add(flat(rounded(door + 3.1, door + 4.4, 0.8, 1.2, 0.17)), WHITE); add(flat(box(door + 1.35, 0.82, door + 1.47, 0.94)), RED)
    add(flat(Polygon([(door + 2.0, 3.9), (door + 2.38, 3.9), (door + 2.2, 4.3), (door + 1.82, 4.3)])), 0x343b42)
    return F


def shell(k, L, nose, door, panes, fine):
    h = L / 2; skin = Skin(h - NOSE, nose); T0, T1 = NOSE - L + 0.1, skin.T if nose else NOSE - 0.1; ROOF = skin.up(4.2); F = livery(skin, L, nose, door, panes, fine)
    F.append((box(NOSE - 11.3 if nose else T0 - 1, ROOF, NOSE - L - 1, 9) if nose else box(T0 - 1, ROOF, T1 + 1, 9), 'hole'))                                     # (behind the dark roof and on a middle car: open to what stands on it)
    levels = (0.8, 1.2, 1.6, 3.0, 3.4, 3.6, 3.78, 3.9, 4.04, 4.13, 4.2, 4.28, 4.34, 4.4, 4.46, 4.51) if fine else (1.2, 3.2, 3.8, 4.2, 4.46)
    cuts = [[(T0 - 1, skin.up(y)), (T1 + 1, skin.up(y))] for y in levels] + [[(t, -1), (t, 9)] for t in (np.arange(T0 + 2.9, 0, 2.9) if fine else [])]
    if nose: cuts += [[(skin.T * f, -1), (skin.T * f, 9)] for f in ((0.0, 0.12, 0.2, 0.27, 0.33, 0.38, 0.43, 0.48, 0.53, 0.58, 0.64, 0.71, 0.79, 0.89) if fine else (0.0, 0.25, 0.42, 0.55, 0.75))]
    dress(k, skin, carve(box(T0, 0.0, T1, skin.G), F, cuts, 0.004 if fine else 0.025))
    return skin


def way_in(k, u):
    """A door: two leaves let into the side, each with its tall pane, the rubber where they meet, the buttons, the step under it."""
    side = lambda y: 1.72 - 0.10 * max(0.0, (1.2 - y) / 0.7) ** 1.3; V = lambda y, d: side(y) - d; ys = [0.48, 0.8, 1.2, 3.0]
    hole = rounded(-0.8, 0.8, 0.48, 3.0, 0.05); F = [(box(-0.735, 0.55, -0.012, 2.96), WHITE), (box(0.012, 0.55, 0.735, 2.96), WHITE)]
    for a in (-0.375, 0.375): F += [(rounded(a - 0.215, a + 0.215, 1.38, 2.8, 0.1), INK), (rounded(a - 0.19, a + 0.19, 1.405, 2.775, 0.085), ('glass', GLASS))]
    F += [(box(-0.1, 1.72, -0.03, 1.86), 0x33393f), (box(-0.085, 1.77, -0.045, 1.81), 0x6fae7c), (box(0.62, 0.95, 0.66, 1.05), 0x33393f)]
    for tris, kinds in carve(hole, F, [[(-2, y), (2, y)] for y in ys[1:3]]):
        c, q, part = tinted(kinds) if kinds else (RUBBER, 1.0, 'paint')
        for tri in tris:
            for o in (1, -1): k.face(part, [(u + a, o * V(b, 0.04), b) for a, b in tri], c, (0, o, 0))
    e = list(hole.exterior.coords)
    for a, b in zip(e, e[1:]):
        for o in (1, -1): k.face('paint', [(u + a[0], o * V(a[1], 0), a[1]), (u + b[0], o * V(b[1], 0), b[1]), (u + b[0], o * V(b[1], 0.04), b[1]), (u + a[0], o * V(a[1], 0.04), a[1])], RUBBER, (-(a[0] + b[0]), 0, 3.48 - a[1] - b[1]))
    for o in (1, -1): k.box('metal', u - 0.78, u + 0.78, *sorted((o * 1.5, o * 1.66)), 0.4, 0.47, STEEL, '')


def wheel(k, c, o, fine):
    v = 0.76 * o; f = v + 0.07 * o; R = 0.435
    n = 20 if fine else 8
    for i in range(n):
        p, q = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; N = [(math.cos(p), 0.0, math.sin(p)), (math.cos(q), 0.0, math.sin(q))]
        k._smooth('metal', [(c + R * N[0][0], v - 0.06 * o, R + R * N[0][2]), (c + R * N[0][0], f, R + R * N[0][2]), (c + R * N[1][0], f, R + R * N[1][2]), (c + R * N[1][0], v - 0.06 * o, R + R * N[1][2])], [N[0], N[0], N[1], N[1]], [soft(0x8d8d90)] * 4)
    disc(k, 'metal', c, f, R, R, 0x837e79, o, n, 0.375); disc(k, 'metal', c, f - 0.012 * o, R, 0.38, 0x57524f, o, n, 0.2)
    if fine: disc(k, 'metal', c, f + 0.012 * o, R, 0.3, 0x77736f, o, n, 0.16)                                                   # (the brake's disc on the wheel)
    disc(k, 'metal', c, f + 0.03 * o, R, 0.17, 0x4d4a4a, o, n if fine else 6)


def bogie(k, c, half=0, front=0):
    """Wheels 2.7 m apart in their frame: the side beam that dips between them, axle boxes with their springs, the air bag under the car, the long damper,
    a brake over each wheel. half: 1 or -1, only the half towards that way (a joint's bogie is shared by two cars)."""
    axles = [a for a in (-1.35, 1.35) if not half or a * half > 0]; lo, hi = (0.0 if half > 0 else -1.95), (0.0 if half < 0 else 1.95)
    for a in axles:
        for o in (1, -1): wheel(k, c + a, o, True)
        k.tube('metal', [(c + a, -0.72, 0.435), (c + a, 0.72, 0.435)], 0.085, IRON, 8)
    k.box('metal', max(c - 0.35, c + lo), min(c + 0.35, c + hi), -0.95, 0.95, 0.45, 0.72, DARK, '')
    for o in (1, -1):
        A = lambda v: sorted((o * (v - 0.085), o * (v + 0.085)))
        top = [(-1.95, 0.72), (-0.95, 0.72), (-0.6, 0.6), (0.6, 0.6), (0.95, 0.72), (1.95, 0.72)]; low = [(-1.95, 0.6), (-1.0, 0.52), (-0.62, 0.38), (0.62, 0.38), (1.0, 0.52), (1.95, 0.6)]
        for (x0, y0), (x1, y1), (_, z0), (_, z1) in zip(top, top[1:], low, low[1:]):
            m0, m1 = max(x0, lo), min(x1, hi)
            if m1 - m0 < 0.01: continue
            q = lambda x, a, b: a + (b - a) * (x - x0) / (x1 - x0); T0, T1, B0, B1 = q(m0, y0, y1), q(m1, y0, y1), q(m0, z0, z1), q(m1, z0, z1)
            for v, n in ((o * 1.17, (0, o, 0)), (o * 1.0, (0, -o, 0))): k.face('metal', [(c + m0, v, B0), (c + m1, v, B1), (c + m1, v, T1), (c + m0, v, T0)], IRON, n)
            k.face('metal', [(c + m0, o * 1.0, T0), (c + m1, o * 1.0, T1), (c + m1, o * 1.17, T1), (c + m0, o * 1.17, T0)], IRON, (0, 0, 1)); k.face('metal', [(c + m0, o * 1.0, B0), (c + m1, o * 1.0, B1), (c + m1, o * 1.17, B1), (c + m0, o * 1.17, B0)], IRON, (0, 0, -1))
        for a in axles:
            drum(k, 'metal', c + a - 0.13, c + a + 0.13, o * 1.1, 0.435, 0.13, 0x6b6a6c, 10, caps='az'); k.box('metal', c + a - 0.16, c + a + 0.16, *A(1.12), 0.36, 0.52, 0x615f62, ''); disc(k, 'metal', c + a, o * 1.225, 0.435, 0.085, STEEL, o, 10)
            for d in (-0.27, 0.27):
                for i in range(3): k.lathe('metal', c + a + d, o * 1.09, [(0.055, 0.50 + 0.072 * i), (0.078, 0.53 + 0.072 * i), (0.055, 0.572 + 0.072 * i)], 0x7a7672, 6, cap=False)
            s = 1 if a > 0 else -1; k.tube('metal', [(c + a - s * 0.5, o * 1.06, 0.62), (c + a - s * 0.42, o * 0.93, 0.86), (c + a - s * 0.1, o * 0.92, 0.93)], 0.035, DARK, 6); k.box('metal', *sorted((c + a - s * 0.55, c + a - s * 0.42)), *A(0.9), 0.3, 0.6, DARK, '')
        if not half: k.lathe('metal', c, o * 1.0, [(0.2, 0.6), (0.27, 0.66), (0.27, 0.8), (0.22, 0.87), (0.24, 1.0)], RUBBER, 14, cap=False)
        else: k.lathe('metal', c + half * 0.45, o * 0.98, [(0.16, 0.6), (0.21, 0.65), (0.21, 0.78), (0.17, 0.85), (0.18, 0.95)], RUBBER, 12, cap=False)
        if not half:
            k.tube('metal', [(c - 0.95, o * 1.3, 0.66), (c - 0.2, o * 1.3, 0.7)], 0.05, 0x77777b, 8); k.tube('metal', [(c - 0.2, o * 1.3, 0.7), (c + 0.62, o * 1.3, 0.74)], 0.032, STEEL, 8); k.box('metal', c - 1.02, c - 0.92, *A(1.24), 0.56, 0.76, IRON, ''); k.box('metal', c + 0.6, c + 0.72, *A(1.28), 0.64, 1.0, IRON, '')
            k.tube('metal', [(c + 0.8, o * 1.32, 0.98), (c + 0.84, o * 1.33, 0.72), (c + 0.7, o * 1.2, 0.5)], 0.02, 0xb9a13f, 5)
        else: k.box('metal', *sorted((c + half * 0.02, c + half * 0.72)), *A(1.33), 0.56, 0.9, DARK, ''); k.tube('metal', [(c + half * 0.72, o * 1.3, 0.72), (c + half * 1.75, o * 1.3, 0.78)], 0.04, 0x77777b, 7)
    if front:
        for o in (1, -1): k.box('metal', c + 1.98, c + 2.04, *sorted((o * 0.66, o * 0.86)), 0.09, 0.7, DARK, '')                        # (the irons before its first wheels)


def underneath(k, L, nose, door):
    """The wheels' houses, the floor, the sill along the car's foot and the boxes that hang there."""
    h = L / 2; ends = [-h + 1.75, h - 6.86 if nose else h - 1.75]; floor = 0.93
    for o in (1, -1):
        a, b = sorted((o * 1.5, o * 1.615)); k.box('metal', ends[0] + 0.02, ends[1] - 0.02, a, b, 0.33, 0.51, 0x3d4045, '')
        if nose: k.box('metal', h - 2.78, h - 2.0, *sorted((o * 1.42, o * 1.52)), 0.36, 0.52, 0x3d4045, '')
    for a, b in [(ends[0], ends[1])] + ([(h - 2.8, h - 1.3)] if nose else []): k.face('metal', [(a, -1.5, 0.4), (b, -1.5, 0.4), (b, 1.5, 0.4), (a, 1.5, 0.4)], DARK, (0, 0, -1)); [k.face('metal', [(e, -w, 0.4), (e, w, 0.4), (e, w, 1.02), (e, -w, 1.02)], DARK, (n, 0, 0)) for e, n, w in ((a, -1, 1.6), (b, 1, 1.6 if b < h - 2 else 1.2))]
    for a, b in [(-h + 0.1, ends[0])] + ([(ends[1], h - 2.8)] if nose else [(ends[1], h - 0.1)]): k.face('metal', [(a, -1.66, 1.01), (b, -1.66, 1.01), (b, 1.66, 1.01), (a, 1.66, 1.01)], RUBBER, (0, 0, -1)); k.box('metal', a, b, -0.52, 0.52, 0.55, 1.0, RUBBER, '')


def joint(k, e, q):
    """The bellows at a car's end, up to the joint's middle: q the way it looks along u."""
    for i in range(3):
        a, b = (e + q * (0.09 * j - 0.1) for j in (i, i + 1)); m = (a + b) / 2
        for u0, u1, w0, w1 in ((a, m, 1.5, 1.6), (m, b, 1.6, 1.5)):
            for o in (1, -1): k.face('metal', [(u0, o * w0, 0.95), (u1, o * w1, 0.95), (u1, o * w1, 3.9), (u0, o * w0, 3.9)], 0x4a4d52, ((w0 - w1) * (1 if u1 > u0 else -1) * 5, o, 0))
            k.face('metal', [(u0, -w0, 3.9 + w0 - 1.5), (u0, w0, 3.9 + w0 - 1.5), (u1, w1, 3.9 + w1 - 1.5), (u1, -w1, 3.9 + w1 - 1.5)], 0x4a4d52, (0, 0, 1))
    r = [(1.69, 0.93), *[(v and v + 0.012, y + 0.006) for v, y in smooth(RING, 2) if y > 0.93]]                  # (the car's own end, closed to its edge, or daylight shows beside the bellows)
    k.face('metal', [(e - q * 0.1, o * v, y) for o, l in ((1, r), (-1, r[-2::-1])) for v, y in l], DARK, (q, 0, 0))


def hood(k, u0, u1, w, y, col=0x3f464d, slope=(0.5, 0.5), vents=0, base=4.08):
    """A long dark box on the roof, its edges taken off, its ends sloped; vents: so many louvred openings along it."""
    c = 0.14; a, b = u0 + slope[0], u1 - slope[1]
    for o in (1, -1):
        k.face('paint', [(u0, o * w, base), (u1, o * w, base), (b, o * w, y - c), (a, o * w, y - c)], col, (0, o, 0)); k.face('paint', [(a, o * w, y - c), (b, o * w, y - c), (b, o * (w - c), y), (a, o * (w - c), y)], col, (0, o, 1))
        for i in range(vents):
            m = a + (b - a) * (i + 0.5) / vents; r = (b - a) / vents * 0.36
            k.face('paint', [(m - r, o * (w + 0.006), base + 0.1), (m + r, o * (w + 0.006), base + 0.1), (m + r, o * (w + 0.006), y - c - 0.05), (m - r, o * (w + 0.006), y - c - 0.05)], INK, (0, o, 0))
            for j in range(4): z = base + 0.12 + (y - c - base - 0.2) * j / 3.2; k.box('paint', m - r, m + r, *sorted((o * (w + 0.004), o * (w + 0.03))), z, z + 0.025, 0x5d656c, '')
    k.face('paint', [(a, -w + c, y), (b, -w + c, y), (b, w - c, y), (a, w - c, y)], col, (0, 0, 1))
    for e, f, n in ((u0, a, -1), (u1, b, 1)): k.face('paint', [(e, -w, base), (e, w, base), (f, w, y - c), (f, w - c, y), (f, -w + c, y), (f, -w, y - c)], col, (n, 0, 0.6))


def pantograph(k, u, way=1):
    """The bow that takes the current off the wire, up: its frame on four insulators, the two arms, the head with two strips and their horns."""
    Z = 4.42; top = 5.43
    for a in (-0.65, 0.65):
        for v in (-0.6, 0.6): k.lathe('paint', u + a, v, [(0.05, 4.12), (0.085, 4.17), (0.05, 4.2), (0.085, 4.25), (0.05, 4.28), (0.085, 4.33), (0.05, 4.37), (0.05, Z)], 0x8a5a4a, 8)
        k.box('metal', u + a - 0.035, u + a + 0.035, -0.68, 0.68, Z, Z + 0.06, IRON, '')
    for v in (-0.6, 0.6): k.box('metal', u - 0.75, u + 0.75, v - 0.03, v + 0.03, Z, Z + 0.06, IRON, '')
    A, B, C = (u - 0.55 * way, Z + 0.1), (u + 0.78 * way, 4.86), (u - 0.3 * way, top - 0.13)
    k.tube('metal', [(A[0], -0.3, A[1]), (A[0], 0.3, A[1])], 0.05, IRON, 8); k.tube('metal', [(A[0], 0, A[1]), (B[0], 0, B[1])], 0.05, 0x7d7f83, 8); k.tube('metal', [(A[0] + 0.25 * way, 0.12, A[1] - 0.02), (B[0] + 0.05 * way, 0.09, B[1] - 0.1)], 0.018, STEEL, 5)
    k.tube('metal', [(B[0], -0.12, B[1]), (B[0], 0.12, B[1])], 0.05, IRON, 8)
    for o in (1, -1): k.tube('metal', [(B[0], o * 0.1, B[1]), (C[0], o * 0.42, C[1])], 0.024, 0x7d7f83, 6)
    k.tube('metal', [(C[0], -0.46, C[1]), (C[0], 0.46, C[1])], 0.02, 0x7d7f83, 6)
    for a in (-0.16, 0.16):
        P = [(C[0] + a, v, y) for v, y in ((-0.98, top - 0.3), (-0.86, top - 0.12), (-0.68, top - 0.02), (0.68, top - 0.02), (0.86, top - 0.12), (0.98, top - 0.3))]
        k.tube('metal', P, 0.017, 0x6a6c70, 5); k.box('metal', C[0] + a - 0.03, C[0] + a + 0.03, -0.66, 0.66, top - 0.03, top, RUBBER, '')
        for o in (1, -1): k.tube('metal', [(C[0], o * 0.42, C[1]), (C[0] + a, o * 0.42, top - 0.03)], 0.012, STEEL, 4)


def on_roof(k, L, nose, door, fine):
    """Behind the dark roof and on a middle car: the floor between the orange edges, the boxes of its gear, cables, a middle car's bow."""
    h = L / 2; a, b = -h + 0.1, h - 11.3 if nose else h - 0.1
    k.face('paint', [(a, -1.44, 4.12), (b, -1.44, 4.12), (b, 1.44, 4.12), (a, 1.44, 4.12)], 0x4c5259, (0, 0, 1))
    for o in (1, -1): k.face('paint', [(a, o * 1.44, 4.12), (b, o * 1.44, 4.12), (b, o * 1.44, 4.2), (a, o * 1.44, 4.2)], 0x8a4a30, (0, -o, 0))
    if nose:
        ring = [p for p in smooth(RING, 3 if fine else 1) if p[1] >= 4.195]; ring = [*ring, *[(-w, y) for w, y in ring[-2::-1]]]
        for (w0, y0), (w1, y1) in zip(ring, ring[1:]): k.face('paint', [(b, w0, y0), (b, w1, y1), (b - 0.02 - 1.5 * (y1 - 4.2) / 0.36, w1, 4.12 + (y1 - 4.2) * 0.1), (b - 0.02 - 1.5 * (y0 - 4.2) / 0.36, w0, 4.12 + (y0 - 4.2) * 0.1)], dim(SLATE, 0.95), (-0.4, 0.2 * (w0 + w1), 1))
        hood(k, -h + 4.6, h - 13.1, 1.12, 4.66, vents=3 if fine else 0); hood(k, -h + 0.7, -h + 4.2, 0.95, 4.5, 0x4a5158, (0.2, 0.2), vents=2 if fine else 0)
    else:
        hood(k, -h + 0.7, -h + 5.6, 1.12, 4.62, vents=3 if fine else 0); hood(k, -h + 6.1, h - 7.4, 1.0, 4.5, 0x4a5158, (0.3, 0.3), vents=2 if fine else 0); hood(k, h - 7.0, h - 4.4, 1.12, 4.66, vents=1 if fine else 0)
    if not fine: return
    for v in (-0.35, 0.3, 0.42): k.tube('metal', [(a + 0.05, v, 4.3), (a + 0.35, v, 4.22), (a + 0.62, v, 4.2)], 0.028, RUBBER, 5)
    for o in (1, -1): k.tube('metal', [(a + 0.2, o * 1.27, 4.17), (b - 1.6 * nose - 0.2, o * 1.27, 4.17)], 0.03, 0x6d7074, 5)
    if not nose:
        pantograph(k, h - 2.6)
        for v in (-1.0, 1.0): k.box('metal', h - 1.2, h - 0.7, v - 0.14, v + 0.14, 4.12, 4.34, 0x7d7f83, '')


def face_of(k, skin, h):
    """What stands out of the nose: the lamps, the wiper, the mirrors on their arms, the ribbed buffers, the coupler in its opening, the plough."""
    def round_(v, y, r, col, part='paint', off=0.012, n=14, r0=0.0):
        t, g = skin.front(abs(v), y); p, m = skin.at(t, g), skin.out(t, g); w = 1 if v >= 0 else -1; P = np.array([p[0] + m[0] * off, (p[1] + m[1] * off) * w, p[2] + m[2] * off]); N = np.array([m[0], m[1] * w, m[2]]); a = np.cross(N, (0, 0, 1.0)); a /= np.linalg.norm(a); b = np.cross(a, N)
        q = [tuple(P + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r) for i in range(n)]
        for i in range(1, n - 1): k.face(part, [q[0], q[i], q[i + 1]], col, tuple(N), lit=True)
    for o in (1, -1):
        round_(o * 1.02, 2.09, 0.105, 0x5b6067); round_(o * 1.02, 2.09, 0.085, 0xf5f1e4, 'lamp', 0.02); round_(o * 1.27, 2.1, 0.075, 0x5b6067); round_(o * 1.27, 2.1, 0.058, 0x5a2f33, off=0.02)
        round_(o * 0.93, 3.985, 0.105, 0x70767c, off=0.015); round_(o * 0.93, 3.985, 0.085, 0xdfe2e2, off=0.022); round_(o * 0.09, 4.275, 0.05, 0xe4e6e4, off=0.015, n=10)
        # (the crash buffer: a dark box with five ribs, wedges with their edges out)
        a, b = sorted((o * 0.98, o * 1.5)); t0, t1 = h - 0.6, h - 0.06; Y0, Y1 = 0.76, 1.34
        k.box('paint', t0, t1, a, b, Y0, Y1, 0x4a5057, ''); k.box('paint', t0, t1 - 0.2, a - 0.025, b + 0.02, Y0 - 0.025, Y1 + 0.025, 0x2a2d32, '')
        for i in range(5):
            y0 = Y0 + 0.02 + (Y1 - Y0 - 0.04) * i / 5; y1 = y0 + (Y1 - Y0 - 0.04) / 5; m = y0 + (y1 - y0) * 0.35; e = t1 + 0.1
            k.face('paint', [(t1, a, y0), (t1, b, y0), (e, b, m), (e, a, m)], 0x3a3f45, (0.3, 0, -1)); k.face('paint', [(e, a, m), (e, b, m), (t1, b, y1 - 0.02), (t1, a, y1 - 0.02)], 0x50565d, (0.3, 0, 1))
            for v, n in ((a, -1), (b, 1)): k.face('paint', [(t1, v, y0), (e, v, m), (t1, v, y1 - 0.02)], 0x3f444a, (0, n, 0))
        # (the mirror: an orange foot on the body, the bent arm, the dark glass)
        q = skin.side(1.35, 3.36); p, m = skin.at(*q), skin.out(*q); u, v, y = p[0], p[1], p[2]
        P = lambda a, b, c: (u + a, o * (v + b), y + c)
        for s0, s1, r0, r1 in ((-0.17, -0.05, 0.03, 0.085), (-0.05, 0.1, 0.085, 0.09), (0.1, 0.2, 0.09, 0.04)):
            n = 8
            for i in range(n):
                e0, e1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; k.face('paint', [P(s0, 0.05 + r0 * math.cos(e0), r0 * math.sin(e0) * 0.9), P(s0, 0.05 + r0 * math.cos(e1), r0 * math.sin(e1) * 0.9), P(s1, 0.05 + r1 * math.cos(e1), r1 * math.sin(e1) * 0.9), P(s1, 0.05 + r1 * math.cos(e0), r1 * math.sin(e0) * 0.9)], ORANGE, (0, o * math.cos((e0 + e1) / 2), math.sin((e0 + e1) / 2)))
        k.tube('metal', [P(0.1, 0.1, -0.02), P(0.12, 0.2, -0.14), P(0.08, 0.26, -0.24), P(-0.08, 0.29, -0.28), P(-0.14, 0.3, -0.36)], 0.02, 0xc3c5c6, 6); a, b = sorted((o * (v + 0.2), o * (v + 0.4))); k.box('paint', u - 0.21, u - 0.09, a, b, y - 0.78, y - 0.36, INK, '')
    # (the wiper, one arm over the glass from its foot under it)
    F = lambda v, y, off: (lambda q: (lambda p, m: (p[0] + m[0] * off, (p[1] + m[1] * off) * (1 if v >= 0 else -1), p[2] + m[2] * off))(skin.at(*q), skin.out(*q)))(skin.front(abs(v), y))
    k.tube('paint', [F(0.12, 2.5, 0.03), F(0.02, 2.75, 0.06), F(-0.28, 3.08, 0.05)], 0.018, INK, 5); k.tube('paint', [F(0.2, 2.5, 0.03), F(0.08, 2.76, 0.05), F(-0.27, 3.06, 0.05)], 0.012, INK, 4); k.tube('paint', [F(-0.06, 2.78, 0.025), F(-0.28, 3.08, 0.025), F(-0.42, 3.52, 0.025)], 0.016, INK, 4); k.lathe('paint', F(0.15, 2.5, 0.02)[0], F(0.15, 2.5, 0.02)[1], [(0.05, 2.45), (0.05, 2.53)], INK, 8)
    # (the opening: black, the coupler's head on its bar, its electric box over it, hoses, the hook's handle)
    c = h - 0.05
    for o in (1, -1): k.face('paint', [(h - 1.3, o * 0.84, 0.3), (h - 0.14, o * 0.84, 0.3), (h - 0.14, o * 0.84, 1.43), (h - 1.3, o * 0.84, 1.43)], INK, (0, -o, 0)); k.tube('metal', [(c - 0.1, o * 0.3, 1.12), (c - 0.2, o * 0.45, 0.85), (c - 0.5, o * 0.5, 0.66), (c - 0.9, o * 0.42, 0.8)], 0.028, RUBBER, 6); k.tube('metal', [(c - 0.16, o * 0.26, 0.9), (c - 0.35, o * 0.36, 0.62), (c - 0.8, o * 0.3, 0.7)], 0.02, RUBBER, 5)
    k.face('paint', [(h - 1.3, -0.84, 0.3), (h - 1.3, 0.84, 0.3), (h - 1.3, 0.84, 1.43), (h - 1.3, -0.84, 1.43)], INK, (1, 0, 0)); k.face('paint', [(h - 1.3, -0.84, 1.42), (h - 0.05, -0.84, 1.42), (h - 0.05, 0.84, 1.42), (h - 1.3, 0.84, 1.42)], INK, (0, 0, -1))
    k.tube('metal', [(h - 1.25, 0, 0.93), (c + 0.05, 0, 0.93)], 0.11, IRON, 10); k.box('metal', c - 0.02, c + 0.2, -0.27, 0.27, 0.72, 1.14, 0xa7a9ab, ''); k.box('metal', c - 0.16, c + 0.12, -0.31, 0.31, 1.17, 1.36, DARK, ''); k.box('paint', c + 0.12, c + 0.135, -0.09, 0.09, 1.2, 1.33, 0xd9b645, '')
    for v in (-0.24, 0.24): k.box('paint', c + 0.12, c + 0.13, v - 0.03, v + 0.03, 1.24, 1.3, 0xd9b645, '')
    disc(k, 'metal', c + 0.206, 0.13, 0.93, 0.125, RUBBER, (1, 0), 14); disc(k, 'metal', c + 0.21, 0.13, 0.93, 0.15, 0x8b8d8f, (1, 0), 14, 0.122)
    for i, (r0, r1) in enumerate(((0.125, 0.105), (0.105, 0.05))): drum(k, 'metal', c + 0.2 + 0.09 * i, c + 0.29 + 0.09 * i, -0.13, 0.93, r0, 0xb7b9ba, 12, r1, caps='z')
    k.tube('metal', [(c + 0.1, -0.05, 0.74), (c + 0.2, 0.0, 0.62), (c + 0.24, 0.16, 0.5)], 0.02, 0xa7a9ab, 5); k.tube('paint', [(c + 0.24, 0.16, 0.5), (c + 0.25, 0.22, 0.46)], 0.024, 0xd9b645, 5); k.tube('paint', [(c - 0.02, 0.29, 1.1), (c + 0.04, 0.36, 0.95), (c - 0.02, 0.3, 0.8)], 0.014, 0xc2473d, 5)
    for a, b in (((h - 0.75, -1.28), (h - 0.32, 0.0)), ((h - 0.32, 0.0), (h - 0.75, 1.28))):                                                  # (the plough under it all)
        o = -1 if a[1] < 0 else 1; k.face('metal', [(*a, 0.14), (*b, 0.14), (b[0] - 0.12, b[1], 0.5), (a[0] - 0.12, a[1], 0.5)], 0x43464b, (1, 0.3 * o, 0.2)); k.face('metal', [(a[0] - 0.02, a[1], 0.14), (b[0] - 0.02, b[1], 0.14), (b[0] - 0.14, b[1], 0.5), (a[0] - 0.14, a[1], 0.5)], DARK, (-1, -0.3 * o, -0.2))


LOW, TALL, HIGH = (1.47, 2.42), (1.46, 2.92), (2.12, 2.96)
END = dict(door=13.1, panes=[(1.98, 2.42, 2.33, 3.24), (6.1, 7.4, *HIGH), (8.25, 9.5, *LOW), (10.35, 11.65, *LOW), (14.4, 15.65, *LOW), (16.15, 17.4, *TALL), (18.0, 19.2, *HIGH)])
MID = dict(door=10.55, panes=[(0.9, 2.1, *HIGH), (2.75, 3.95, *LOW), (4.4, 5.6, *LOW), (6.05, 7.25, *LOW), (7.7, 8.9, *LOW), (12.0, 13.2, *TALL), (14.0, 15.2, *HIGH)])


def car(L, nose, door, panes, seed):
    hold(HOLD); k = Kit(0.0, seed); h = L / 2; skin = shell(k, L, nose, door, panes, True); way_in(k, h - door); underneath(k, L, nose, door); on_roof(k, L, nose, door, True)
    joint(k, -h, -1); bogie(k, -h - GAP, half=1)
    if nose: bogie(k, h - 5.0, front=1); face_of(k, skin, h); write_on(k, skin, 'TALLINN', 0, 3.925, 0.12, 0xffa94d, 'lamp', front=True, wide=1.0, off=0.015); [write_on(k, skin, '*', door - 1.8 + 0.055 * math.cos(q), 3.2 + 0.12 + 0.07 * math.sin(q) - 0.07, 0.05, 0xf2d15a) for q in np.arange(8) * math.pi / 4]
    else: joint(k, h, 1); bogie(k, h + GAP, half=-1)
    write_on(k, skin, 'ELRON', door + 3.62, 0.93, 0.15, 0x3a4148)
    disc_at = lambda s, y, r, r0, col: dress(k, skin, [([[skin.side(s + q[0] * math.cos(a) * 1.0, y + q[0] * math.sin(a)) for q, a in tri]], [col]) for tri in [[((r0,), a0), ((r,), a0), ((r,), a1)] for a0, a1 in zip(np.arange(9) * 0.6, np.arange(1, 10) * 0.6)] + [[((r0,), a0), ((r,), a1), ((r0,), a1)] for a0, a1 in zip(np.arange(9) * 0.6, np.arange(1, 10) * 0.6)]], 0.01, False)
    disc_at(door + 4.18, 1.0, 0.085, 0.05, 0xe08a3c)
    for a in (-0.62, 0.62): write_on(k, skin, '2', door + a, 3.15, 0.13, WHITE)
    k.shade(1.0, 24, 0.75); return k


def far(L, nose, door, panes, seed):
    """The car from afar: the same drawing without its seams, frames and signs, dark blocks for what is under it, its roof's boxes."""
    hold(HOLD); k = Kit(0.0, seed); h = L / 2; shell(k, L, nose, door, panes, False); on_roof(k, L, nose, door, False)
    for o in (1, -1):
        for a, b in ((-h + 0.1, -h + 1.75), (h - 6.86, h - 2.8) if nose else (h - 1.75, h - 0.1)): k.face('paint', [(a, o * 1.4, 0.3), (b, o * 1.4, 0.3), (b, o * 1.4, 1.02), (a, o * 1.4, 1.02)], RUBBER, (0, o, 0), lit=True)
        for c in ([-h - GAP + 1.35, h - 6.35, h - 3.65] if nose else [-h - GAP + 1.35, h + GAP - 1.35]): disc(k, 'paint', c, o * 1.42, 0.435, 0.42, 0x77726f, o, 8)
        k.box('paint', -h + 1.8, h - (6.9 if nose else 1.8), *sorted((o * 1.45, o * 1.6)), 0.33, 0.51, 0x3d4045, 'b')
    for e, q in ((-h, -1), (h, 1))[:1 if nose else 2]: k.box('paint', *sorted((e - q * 0.1, e + q * GAP)), -1.55, 1.55, 0.95, 4.0, 0x43464b, '')
    if nose: k.face('paint', [(h - 0.35, -0.86, 0.5), (h - 0.35, 0.86, 0.5), (h - 0.1, 0.86, 1.43), (h - 0.1, -0.86, 1.43)], INK, (1, 0, 0), lit=True); k.box('paint', h - 0.3, h + 0.15, -0.3, 0.3, 0.72, 1.34, 0x7d7f83, ''); [k.box('paint', h - 0.4, h + 0.13, *sorted((o * 0.98, o * 1.5)), 0.76, 1.34, 0x3f444a, '') for o in (1, -1)]
    else: k.tube('paint', [(h - 3.15, 0, 4.5), (h - 1.82, 0, 4.86), (h - 2.9, 0, 5.3)], 0.04, IRON, 3); k.box('paint', h - 3.05, h - 2.75, -0.75, 0.75, 5.36, 5.43, IRON, '')
    k.shade(1.0, 12, 0.6); return k


def number(n, seed):
    """A train's own number on its nose and at the cab's back edge: a unit of its own, so two trains are not one."""
    hold(HOLD); k = Kit(0.0, seed); skin = Skin(L_END / 2 - NOSE, True); write_on(k, skin, n, 0, 1.875, 0.17, WHITE, front=True); write_on(k, skin, n, 2.98, 3.32, 0.15, WHITE); return k


def bare(k):
    """Paint and glass have no picture: every corner at one place of none, so that the fields share theirs (half the file)."""
    for f in k.f:
        if f.part != 'metal': f.uv = [(0.0, 0.0)] * len(f.p)
    return k


if __name__ == '__main__':
    write('tapa-train', {n: bare(k) for n, k in dict(endcar=car(L_END, True, END['door'], END['panes'], 301), middlecar=car(L_MID, False, MID['door'], MID['panes'], 302), endcarfar=far(L_END, True, END['door'], END['panes'], 303), middlecarfar=far(L_MID, False, MID['door'], MID['panes'], 304),
                             n1401=number('1401', 305), n1404=number('1404', 306)).items()})
