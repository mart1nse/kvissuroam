"""What several of Riga's car places share (cars_*.py, 24 Dec 2026: Martin, "Oh and car underground culture hotspots too"), on Helsinki's toolbox carlife.py:
paper lanterns on a line, blossom trees in tubs, tables with things for sale, little model cars, a board on an easel, a round stage that turns, a crowd's barriers.

    from meetkit import At, Life, ...            # (never carlife first: riga.py says whose map it is)
    L = Life('cars_arena', (1421, -1918), 'riga'); A = At(L, 1420.7, -1918.4, 25.9)
    A.w(3, 5)                                    # the game's (x, z) of a point of the place's own frame: u to the right hand of whoever looks at it, v towards them
No people, no real firm's, club's or person's name, no badge, no real plate; Latvian words checked."""
import math

from riga import M, dim, mixed                                     # noqa: E402,F401
from parts import soft                                             # noqa: E402
from squarekit import clump, leafy, tree                           # noqa: E402,F401
from carlife import (AMBER, COOL, CREAM, CYAN, DARK, LIME, PINK, RED, RUBBER, RUST, STEEL, TAR, VIOLET, WARM, WHITE, WOOD, Life, hold, noise, outline)      # noqa: E402,F401

CHERRY, BLUSH, CHROME, NIGHT = 0xe8506a, 0xffb3c4, 0xdde0e4, 0x37334a
LOW = 1.9                                                          # (m: a post under 1.5 m is not met at all, src/world/data.js takes the car for over it)


class At:
    """A place's own frame: the way deg looks, as everything of carlife's."""
    def __init__(self, L, x, z, deg): self.L, self.x, self.z, self.deg = L, x, z, deg; a = math.radians(deg); self.c, self.s = math.cos(a), math.sin(a)
    def w(self, u, v): return self.x + u * self.c - v * self.s, self.z + u * self.s + v * self.c
    def T(self, u, v, deg=0.0): return self.L.T(*self.w(u, v), self.deg + deg)
    def car(self, u, v, deg, what, **o): self.L.car(*self.w(u, v), self.deg + deg, what, **o)
    def row(self, a, b, step, deg, cars, crook=2.0): self.L.row(self.w(*a), self.w(*b), step, self.deg + deg, cars, crook)
    def do(self, what, u, v, *a, **o): return getattr(self.L, what)(*self.w(u, v), *a, **o)          # A.do('chair', u, v, deg of the map, ...)
    def dd(self, what, u, v, deg, *a, **o): return getattr(self.L, what)(*self.w(u, v), self.deg + deg, *a, **o)      # (deg in the place's own frame)


def lanterns(L, pts, h=4.4, sag=0.55, step=1.5, cols=(0xff7f96, 0xfff0dc, 0xe8506a, 0xffb0c0), posts=True, r=0.2, glow=0.1):
    """Paper lanterns on a line from post to post, a little light in each."""
    def hang(p, i, d):
        hold(0.25); c = cols[i % len(cols)]; e = r * (0.9 + 0.25 * noise(i, pts[0][0])); y = p[2] - 0.12 - e * 1.25; P = [(e * 0.42, y - e * 1.2), (e * 0.95, y - e * 0.55), (e * 0.95, y + e * 0.55), (e * 0.42, y + e * 1.2)]
        for (a, q), (b, s), k in zip(P, P[1:], (0.86, 1.0, 0.92)): L.f.lathe('lamp', p[0], p[1], [(a, q), (b, s)], dim(c, k), 6, cap=False)
        hold(0.7); L.f.lathe('paint', p[0], p[1], [(e * 0.45, y - e * 1.32), (e * 0.45, y - e * 1.18)], 0x5a3038, 4, cap=False); L.f.lathe('paint', p[0], p[1], [(e * 0.45, y + e * 1.18), (e * 0.4, y + e * 1.32)], 0x5a3038, 4, cap=False); hold(1.0)
    L._line(pts, h, sag, posts, step, hang)
    for a, b in zip(pts, pts[1:]):
        if glow: l = math.hypot(b[0] - a[0], b[1] - a[1]); L.pool((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.4, 0xffa8a0, glow, oval=max(1, l / 4.5), deg=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))


def sprigs(k, c, r, n, cols, size=0.2, seed=1, part='sheet', hollow=0.5, wide=0.42):
    """squarekit's leafy with each spray two pointed leaves (or petals) that part from one stalk, not one that is bent along its rib: near the car that is a twig, the other a sheet of paper."""
    import random
    R = random.Random(seed); C = [soft(q) for q in cols]
    for _ in range(n):
        a, b = R.random() * 6.283, math.asin(2 * R.random() - 1); d = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); q = (hollow + (1 - hollow) * R.random()) ** 0.6; p = [c[j] + d[j] * r[j] * q for j in range(3)]
        t = (-math.sin(a), math.cos(a), 0.0); up = (-math.cos(a) * math.sin(b), -math.sin(a) * math.sin(b), math.cos(b)); f = R.random() * 6.283; N = (d[0] * 0.8, d[1] * 0.8, d[2] * 0.8 + 0.45); l = math.sqrt(sum(x * x for x in N)); N = tuple(x / l for x in N); sh = 0.68 + 0.3 * q * (0.6 + 0.4 * max(-0.2, d[2]))
        for s in (-1, 1):
            g = f + s * (0.45 + 0.3 * R.random()); z = size * (0.75 + 0.5 * R.random()); e = [t[j] * math.cos(g) + up[j] * math.sin(g) for j in range(3)]; o = [t[j] * -math.sin(g) + up[j] * math.cos(g) for j in range(3)]; lift = 0.1 + 0.5 * R.random()
            Q = [tuple(p[j] + e[j] * z * x + o[j] * z * y + d[j] * z * x * lift for j in range(3)) for x, y in ((0.0, 0.0), (0.45, wide * 0.5), (1.0, 0.0), (0.45, -wide * 0.5))]; cc = tuple(min(1.0, x * (sh + 0.12 * R.random())) for x in R.choice(C)); k._smooth(part, Q, [N] * 4, [cc] * 4); k.f[-1].uv = [(0.0, 0.0)] * 4


def crown(L, x, z, y, h, r, seed=1, cols=(0xf8bccd, 0xfcd8e1, 0xf4a6bc, 0xfeeaee), leaves=260, size=0.22, bark=0x7c5a58, soft=0.3, wide=0.7):
    """A small tree from the ground height y: a forked stem and a wide crown of nine boughs, each a small soft body (all that shows from afar) lost in sprays of blossom or leaves."""
    import random
    R = random.Random(seed); u, v = L.S.uv((x, z)); hold(0.7); f = (u + 0.05, v + 0.03, y + h * 0.42); L.k.tube('wood', [(u, v, y), (u + 0.03, v, y + h * 0.22), f], 0.06 * (h / 3.6), bark, 5); a0 = R.random() * 6.283; hold(soft)
    B = [(0.72 * r * math.cos(a0 + 1.2566 * i), 0.72 * r * math.sin(a0 + 1.2566 * i), h * (0.62 + 0.07 * (i % 3)), r * (0.38 + 0.08 * R.random())) for i in range(5)] + [(0.36 * r * math.cos(a0 + 0.6 + 2.094 * i), 0.36 * r * math.sin(a0 + 0.6 + 2.094 * i), h * (0.79 + 0.05 * i), r * 0.44) for i in range(3)] + [(0.05, 0, h * 0.97, r * 0.34)]
    for i, (a, b, q, e) in enumerate(B):
        c = (u + a, v + b, y + q); L.f.tube('wood', [f, (f[0] + (c[0] - f[0]) * 0.5, f[1] + (c[1] - f[1]) * 0.5, f[2] + (c[2] - f[2]) * 0.62), c], 0.022, bark, 3); clump(L.k, c, (e * 0.62, e * 0.62, e * 0.5), [dim(o, 0.92) for o in cols], seed + i, 6, 3, rough=0.3); sprigs(L.f, c, (e * 1.02, e * 1.02, e * 0.88), leaves // 9, cols, size, seed + 11 * i, hollow=0.3, wide=wide)
    hold(1.0)


def blossom(L, x, z, h=4.3, r=1.5, seed=1, cols=(0xf8bccd, 0xfcd8e1, 0xf4a6bc, 0xfeeaee), tub=0xe9e2da, leaves=260, size=0.22, wide=0.7):
    """A cherry tree in flower in a square tub, its petals on the ground round it."""
    T = L.T(x, z, (seed * 37) % 90); y = L.gy(T); F = T.small(); w = 0.52; hold(0.7); T.box('wood', -w, w, -w, w, y - 0.05, y + 0.62, tub, 'b'); F.box('wood', -w - 0.04, w + 0.04, -w - 0.04, w + 0.04, y + 0.56, y + 0.66, dim(tub, 0.93), 'b'); F.box('paint', -w + 0.05, w - 0.05, -w + 0.05, w - 0.05, y + 0.6, y + 0.665, 0x6f5a50, 'b'); hold(1.0)
    crown(L, x, z, y + 0.6, h - 0.6, r, seed, cols, leaves, size, wide=wide); R = __import__('random').Random(seed); hold(0.3)
    for i in range(18):
        a, q = R.random() * 6.283, 0.7 + 1.7 * R.random() ** 0.7; px, pz = x + q * math.cos(a), z + q * math.sin(a); u, v = L.S.uv((px, pz)); g = M.ground(px, pz) + 0.02; b = R.random() * 3; c, s = 0.045 * math.cos(b), 0.045 * math.sin(b); L.f.face('sheet', [(u + c, v + s, g), (u - s, v + c, g), (u - c, v - s, g), (u + s, v - c, g)], cols[i % 4], (0, 0, 1))
    hold(1.0); L.S.post(x, z, 0.62, y + LOW)


def minicar(F, u, v, y, l, col, turn=0.0, kind=0):
    """A model car l metres long, its nose to +u of a frame turned by `turn`."""
    t = F.turn((u, v), turn); w, h = l * 0.2, l * 0.27; hold(0.35)
    t.box('paint', -l / 2, l / 2, -w, w, y + h * 0.16, y + h * 0.56, col, 'b'); a, b, c, d = ((-0.34, -0.2, 0.08, 0.24), (-0.5, -0.42, 0.1, 0.26), (-0.4, -0.26, 0.0, 0.16))[kind % 3]; q = [(a * l, y + h * 0.56), (b * l, y + h), (c * l, y + h), (d * l, y + h * 0.56)]
    for (p, e), (r, f), n in zip(q, q[1:], ((-1, 0, 0.6), (0, 0, 1), (1, 0, 0.6))): t.face('paint', [(p, -w * 0.88, e), (r, -w * 0.8, f), (r, w * 0.8, f), (p, w * 0.88, e)], col if n[0] == 0 else 0x2c3142, n)
    for s in (-1, 1): t.face('paint', [(p, s * w * (0.88 if e < y + h * 0.8 else 0.8), e) for p, e in q], 0x2c3142, (0, s, 0.1)); [t.face('paint', [(o * l - 0.09 * l, s * (w + 0.002), y + h * 0.4), (o * l + 0.09 * l, s * (w + 0.002), y + h * 0.4), (o * l + 0.06 * l, s * (w + 0.002), y), (o * l - 0.06 * l, s * (w + 0.002), y)], 0x26262c, (0, s, 0)) for o in (-0.3, 0.3)]
    hold(1.0)


def table(L, T, u, v, y, w=1.8, d=0.7, h=0.76, cloth=0xf0e6ea, legs=False):
    """A table, or one under a cloth down to the ground."""
    hold(0.55)
    if legs: T.box('wood', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y + h - 0.04, y + h, cloth, ''); [T.small().box('metal', u + a * (w / 2 - 0.06) - 0.02, u + a * (w / 2 - 0.06) + 0.02, v + b * (d / 2 - 0.06) - 0.02, v + b * (d / 2 - 0.06) + 0.02, y, y + h - 0.04, 0x6b6c75, 'bt') for a in (-1, 1) for b in (-1, 1)]
    else: T.box('sheet', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y + 0.02, y + h, lambda a, b, q: cloth if q > y + 0.3 else dim(cloth, 0.93), 'b')
    hold(1.0)


def easel(L, x, z, deg, rows, w=0.8, h=1.15, col=0x3a3550, frame=0xcfc6da, solid=False):
    """A board on a wooden easel: rows [(text, height, colour)] from its top; its back has the braces. (Low and in pale wood: tall and tan it read as somebody standing there, seen from its side.)"""
    T = L.T(x, z, deg); y = L.gy(T); F = T.small(); lean = lambda e: 0.12 - 0.16 * e; Y = lambda e: y + 0.38 + e * h; hold(0.5)
    for s in (-1, 1): F.bar('wood', (s * w * 0.55, 0.2, y), (s * w * 0.12, -0.16, y + 0.55 + h), 0.045, 0.03, frame, skip='az')
    F.bar('wood', (0, -0.5, y), (0, -0.15, y + 0.42 + h), 0.045, 0.03, frame, skip='az'); F.bar('wood', (-w / 2, 0.17, Y(-0.02)), (w / 2, 0.17, Y(-0.02)), 0.09, 0.03, frame)
    q = lambda a, e, o=0.0: (a, lean(e) + o, Y(e)); T.face('paint', [q(-w / 2, 0), q(w / 2, 0), q(w / 2, 1), q(-w / 2, 1)], frame, (0, 1, 0.15)); T.face('paint', [q(-w / 2, 0, -0.02), q(w / 2, 0, -0.02), q(w / 2, 1, -0.02), q(-w / 2, 1, -0.02)], dim(frame, 0.8), (0, -1, -0.15)); m = 0.045
    T.face('paint', [q(-w / 2 + m, m / h, 0.008), q(w / 2 - m, m / h, 0.008), q(w / 2 - m, 1 - m / h, 0.008), q(-w / 2 + m, 1 - m / h, 0.008)], col, (0, 1, 0.15)); a = 0.95
    for text, e, c in rows:
        G, l = outline(text, e, 'slim'); k = min(1, (w - 2 * m - 0.05) / max(2 * l, 0.01)); a -= e / h * 1.4; G = outline(text, e * k, 'slim')[0] if k < 1 else G; hold(0.35)
        for P, _ in G: F.face('paint', [(p[0], lean(a + p[1] / h) + 0.018, Y(a + p[1] / h)) for p in P], c, (0, 1, 0.15))
        a -= e / h * 0.15; hold(0.5)
    hold(1.0)


def barriers(L, pts, col=0xc9ced6, gap=0.12, solid=True):
    """Crowd barriers of bent tube in a line along points (x, z), 2.2 m each."""
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b); n = max(1, round(l / 2.3)); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); hold(0.7)
        for i in range(n):
            t = (i + 0.5) / n; T = L.T(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, deg); F = T.small(); y = L.gy(T); w = l / n / 2 - gap
            T.tube('metal', [(-w, 0, y + 0.05), (-w, 0, y + 0.98), (-w + 0.1, 0, y + 1.08), (w - 0.1, 0, y + 1.08), (w, 0, y + 0.98), (w, 0, y + 0.05)], 0.022, col, 4); F.bar('metal', (-w, 0, y + 0.24), (w, 0, y + 0.24), 0.03, 0.03, col, skip='az')
            for j in range(1, 9): F.bar('metal', (-w + 2 * w * j / 9, 0, y + 0.24), (-w + 2 * w * j / 9, 0, y + 1.08), 0.014, 0.014, col, skip='az')
            for s in (-1, 1): F.bar('metal', (s * w * 0.8, -0.28, y + 0.02), (s * w * 0.8, 0.28, y + 0.02), 0.05, 0.03, dim(col, 0.85))
        hold(1.0)
        if solid: L.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + 1.1, both=True)


def ropes(L, T, P, col=0xb23a55):
    """Chrome posts at P (u, v) and a heavy rope sagging from one to the next (None: a gap)."""
    F = T.small(); hold(0.6); last = None
    for p in P:
        if p is None: last = None; continue
        g = L.gy(T, *p); F.lathe('metal', *p, [(0.17, g), (0.16, g + 0.03), (0.025, g + 0.06), (0.025, g + 0.92)], CHROME, 6, cap=False); F.lathe('metal', *p, [(0.045, g + 0.9), (0.045, g + 0.96)], CHROME, 6)
        if last: a, h = last; hold(0.3); F.tube('paint', [(a[0] + (p[0] - a[0]) * t, a[1] + (p[1] - a[1]) * t, h + (g - h) * t + 0.84 - 1.0 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)], 0.028, col, 4); hold(0.6)
        last = (p, g)
    hold(1.0)


def stage(L, x, z, deg, car, col, r=2.95, top=0.34, card=None, rope=True, rays=True):
    """A round stage that turns, a car on it (its nose the way deg looks), a tube of light under its lip, a card on a stand before it."""
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -r, r, -r, r); n = 22; q = lambda e, i, h: (e * math.cos(2 * math.pi * i / n), e * math.sin(2 * math.pi * i / n), h); h = y + top; hold(0.45)
    for i in range(n):
        m = 2 * math.pi * (i + 0.5) / n; o = (math.cos(m), math.sin(m), 0); T.face('paint', [q(r - 0.12, i, lo - 0.2), q(r - 0.12, i + 1, lo - 0.2), q(r - 0.12, i + 1, h - 0.1), q(r - 0.12, i, h - 0.1)], 0x3f3a52, o); T.face('metal', [q(r, i, h - 0.12), q(r, i + 1, h - 0.12), q(r, i + 1, h), q(r, i, h)], CHROME, o)
        T.face('paint', [q(r, i, h), q(r, i + 1, h), q(r - 0.3, i + 1, h), q(r - 0.3, i, h)], WHITE, (0, 0, 1)); T.face('paint', [q(r - 0.3, i, h), q(r - 0.3, i + 1, h), q(0, 0, h)], mixed(col, 0xffffff, 0.2 + (0.18 * (i % 2) if rays else 0)), (0, 0, 1))
    hold(1.0); L.tube(T, [q(r - 0.06, i, h - 0.17) for i in range(n + 1)], col, 0.025, 3); L.pool(x, z, r + 1.4, col, 0.26, 16); L.car(x, z, deg, car, lift=round(h - M.ground(x, z), 2))
    for d in range(0, 360, 45): L.solid(L.T(x, z, deg + d), -r * 0.4, r * 0.4, r - 0.3, r - 0.08, h + 0.05)
    e = r + 0.8
    if rope: ropes(L, T, [(e * math.cos(math.radians(a)), e * math.sin(math.radians(a))) for a in range(118, 118 + 304, 38)])
    if card: b = L.T(*L.xz(T, 0, r + 0.6), deg); sign(L, b, card)


def sign(L, b, text, col=0x35304a, ink=0xfff2d8, h=0.12):
    """A tilted card on a chrome stand, looking along b's +v."""
    f = b.small(); g = L.gy(b); hold(0.4); f.bar('metal', (0, 0, g), (0, 0, g + 1.0), 0.04, 0.04, CHROME, skip='az'); f.lathe('metal', 0, 0, [(0.17, g), (0.15, g + 0.03)], CHROME, 6)
    f.face('paint', [(-0.32, 0.12, g + 0.92), (0.32, 0.12, g + 0.92), (0.32, -0.08, g + 1.24), (-0.32, -0.08, g + 1.24)], col, (0, 0.8, 0.5)); f.face('paint', [(-0.32, 0.1, g + 0.91), (0.32, 0.1, g + 0.91), (0.32, -0.1, g + 1.23), (-0.32, -0.1, g + 1.23)], mixed(col, 0xffffff, 0.3), (0, -0.8, -0.5)); hold(1.0)
    G, _ = outline(text, h, 'slim'); hold(0.3)
    for P, _ in G: f.face('paint', [(p[0], 0.12 - 0.625 * (0.1 + p[1]) + 0.012, g + 0.92 + 1.0 * (0.1 + p[1])) for p in P], ink, (0, 0.8, 0.5))
    hold(1.0)


def disc(T, u, v, y, r, col, lit=True, n=28, cuts=(), part='lamp', half=False, back=False):
    """An evening sun on a wall: a disc (half: its upper half) coloured by col(share of its height), cut by dark stripes of nothing: cuts [(from, to)...] in shares of its height."""
    from shapely import constrained_delaunay_triangles as tri
    from shapely.geometry import Point, box as rect
    g = Point(0, 0).buffer(r, n // 4); lo = 0.0 if half else -r; g = g.intersection(rect(-r, lo, r, r)); H = r - lo
    for a, b in cuts: g = g.difference(rect(-r, lo + a * H, r, lo + b * H))
    m = 7
    for i in range(m):                                             # (in bands, so its colour can run)
        s = g.intersection(rect(-r, lo + H * i / m, r, lo + H * (i + 1) / m))
        for P in getattr(s, 'geoms', [s]):
            if P.geom_type != 'Polygon' or P.area < 1e-4: continue
            for t in tri(P).geoms: T.face(part, [(u + p[0], v, y + p[1] - lo) for p in list(t.exterior.coords)[:3]], lambda a, b, q: col((q - y) / H), (0, -1 if back else 1, 0), lit)


def truss(T, p, q, c=0xd5d8de, w=0.2, step=0.62, v=0.0):
    """Four thin bars and the zigzag between them, from p to q (u, y) in T's plane v."""
    F = T.small(); l = math.dist(p, q); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); n = (-d[1], d[0]); at = lambda t, a, b: (p[0] + d[0] * l * t + n[0] * a * w, v + b * w, p[1] + d[1] * l * t + n[1] * a * w); m = max(2, round(l / step)); hold(0.7)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): T.bar('metal', at(0, a, b), at(1, a, b), 0.05, 0.05, c, skip='az')
    for i in range(m):
        s = 1 if i % 2 else -1
        for b in (-1, 1): F.bar('metal', at(i / m, s, b), at((i + 1) / m, -s, b), 0.022, 0.022, c, skip='az')
        F.bar('metal', at(i / m, s, -s), at((i + 1) / m, s, s), 0.022, 0.022, c, skip='az')
    hold(1.0)


SIDES = dict(box=[(0, 0.2), (0.02, 0.52), (0.22, 0.56), (0.35, 0.86), (0.7, 0.86), (0.82, 0.58), (1, 0.54), (1, 0.2)], hatch=[(0, 0.2), (0.02, 0.5), (0.26, 0.58), (0.4, 0.88), (0.88, 0.9), (0.99, 0.6), (1, 0.2)], coupe=[(0, 0.22), (0.02, 0.46), (0.28, 0.55), (0.46, 0.8), (0.62, 0.8), (0.86, 0.6), (0.99, 0.58), (1, 0.22)], van=[(0, 0.22), (0.02, 0.62), (0.1, 0.7), (0.2, 1.02), (0.95, 1.04), (1, 0.9), (1, 0.22)])
SIDES['bus'] = [(0, 0.2), (0.0, 0.62), (0.07, 1.0), (0.14, 1.1), (0.94, 1.1), (1, 0.98), (1, 0.2)]


def poster(T, u, v, y, w, h, bg, rows, sun=None, road=None, car=None, stripes=None, frame=0xf4efe6, tilt=0.0):
    """A printed sheet on the plane v, its foot at y: bg (its foot's colour, its head's); sun (x, y, r, colour; shares of w and h, cut by stripes below); road: a colour, a road into
    the picture; car (kind of SIDES, x, y, length, colour, tilt in degrees); stripes: [(y, height, colour)]; rows [(word, y, height in m, colour, font)]."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); P = lambda a, b, d=0.0: (u + (a - 0.5) * w * c - (b - 0.5) * h * s, v + d, y + h / 2 + (a - 0.5) * w * s + (b - 0.5) * h * c); F = T.small(); O = (0, 1, 0); hold(0.35)
    T.face('paint', [P(0, 0), P(1, 0), P(1, 1), P(0, 1)], lambda a, b, q: mixed(bg[0], bg[1], min(1, max(0, (q - y) / h))), O); m = 0.03
    for q in ([(0, 0), (1, 0), (1, m * w / h), (0, m * w / h)], [(0, 1 - m * w / h), (1, 1 - m * w / h), (1, 1), (0, 1)], [(0, 0), (m, 0), (m, 1), (0, 1)], [(1 - m, 0), (1, 0), (1, 1), (1 - m, 1)]): F.face('paint', [P(a, b, 0.004) for a, b in q], frame, O)
    if sun:
        x0, y0, r, col = sun; n = 20; k = w / h
        for i in range(n):                                          # (lying strips, thinner gaps higher up)
            b0, b1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; b1 -= max(0, 0.055 * (0.35 - b0)) if b0 < 0.3 else 0; e = lambda b: math.sqrt(max(0, 1 - b * b)); F.face('paint', [P(x0 - r * e(b0), y0 + r * b0 * k, 0.006), P(x0 + r * e(b0), y0 + r * b0 * k, 0.006), P(x0 + r * e(b1), y0 + r * b1 * k, 0.006), P(x0 - r * e(b1), y0 + r * b1 * k, 0.006)], mixed(col, 0xffe9a8, (b0 + 1) * 0.35), O)
    if road is not None: F.face('paint', [P(0.12, m, 0.007), P(0.88, m, 0.007), P(0.53, 0.42, 0.007), P(0.47, 0.42, 0.007)], road, O); [F.face('paint', [P(0.5 - g * 0.05, 0.05 + 0.37 * a, 0.009), P(0.5 + g * 0.05, 0.05 + 0.37 * a, 0.009), P(0.5 + g * 0.035, 0.05 + 0.37 * b, 0.009), P(0.5 - g * 0.035, 0.05 + 0.37 * b, 0.009)], 0xfff0c8, O) for a, b, g in ((0, 0.2, 0.7), (0.32, 0.46, 0.45), (0.56, 0.66, 0.28), (0.74, 0.8, 0.16))]
    for q, e, col in stripes or (): F.face('paint', [P(m, q, 0.0065), P(1 - m, q, 0.0065), P(1 - m, q + e, 0.0065), P(m, q + e, 0.0065)], col, O)
    if car:
        kind, x0, y0, l, col, a = car; a = math.radians(a); k = w / h; R = lambda p, d: P(x0 + ((p[0] - 0.5) * math.cos(a) - p[1] * 0.36 * math.sin(a)) * l, y0 + ((p[0] - 0.5) * math.sin(a) + p[1] * 0.36 * math.cos(a)) * l * k, d)
        S = SIDES[kind]; top = max(p[1] for p in S); lo = [p for p in S if p[1] < 0.63]; F.face('paint', [R((0, 0.2), 0.011), R((1, 0.2), 0.011), R((0.99, 0.55), 0.011), R((0.01, 0.5), 0.011)], col, O); hi = [p for p in S if p[1] >= 0.55]
        F.face('paint', [R(p, 0.012) for p in reversed([(hi[0][0], 0.5), *hi, (hi[-1][0], 0.5)])], col, O); F.face('paint', [R((0.5 + (p[0] - 0.5) * 0.84, 0.56 + (p[1] - 0.56) * 0.82), 0.013) for p in reversed(hi)], mixed(col, 0x20242f, 0.8), O)
        for e in (0.2, 0.8): F.face('paint', [R((e + 0.085 * math.cos(t), 0.19 + 0.235 * math.sin(t)), 0.014) for t in (math.pi * i / 5 for i in range(10))], 0x2a2a34, O); F.face('paint', [R((e + 0.045 * math.cos(t), 0.19 + 0.125 * math.sin(t)), 0.016) for t in (math.pi * i / 4 for i in range(8))], 0xe8e2d6, O)
    for text, b, e, col, font in rows:
        G, _ = outline(text, e, font); hold(0.3)
        for q, _ in G: F.face('paint', [P(0.5 + p[0] / w, b + p[1] / h, 0.017) for p in q], col, O)
    hold(1.0)


_far = {}


def carshape(L, kind, paint, x, z, deg, y, roll=0.0, pitch=0.0, wheels=True, low=False, keep=0.55, part='paint', drop=None):
    """A kind of car as a shape of the bake (from its far file, public/data/parked): for one that stands as no parked car may, on two wheels, on a stand without its wheels, as a bare
    body. deg as L.car's; y: the height of its wheels' foot before it is rolled (about its long axis) and pitched, degrees; wheels: False takes them off; drop(x, y, z): faces to leave out."""
    import json, os, struct
    import numpy as np
    from riga import ROOT
    if kind not in _far:
        raw = open(os.path.join(ROOT, 'public/data/parked', kind + '.bin'), 'rb').read(); n0 = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n0]); n, o = H['n'], 4 + n0; p = np.frombuffer(raw, '<u2', n * 3, o).reshape(-1, 3) / 65535; o += n * 6
        rest = np.frombuffer(raw, 'u1', n * 7, o).reshape(-1, 7); N = np.frombuffer(raw, 'i1', n * 7, o).reshape(-1, 7)[:, :3] / 127; o += (n * 7 + 1) & ~1; t = np.frombuffer(raw, '<u2', H['tri'], o); o += H['tri'] * 2; t2 = np.frombuffer(raw, '<u2', H['low'], o); b = np.array(H['box']); _far[kind] = (H, b[:3] + p * (b[3:] - b[:3]), N, rest[:, 3:6], np.array(H['finish'])[rest[:, 6], 0], t.reshape(-1, 3), t2.reshape(-1, 3))
    H, P, N, C, mine, t, t2 = _far[kind]; T = L.T(x, z, deg); a, b = math.radians(roll), math.radians(pitch); r0 = 0.36
    def turned(p, move=True):                                       # (its own frame: nose to -z, x to its right; here the nose looks along +v)
        X, Y, Z = -p[0], p[1], -p[2]; X, Y = X * math.cos(a) - Y * math.sin(a), X * math.sin(a) + Y * math.cos(a); Z, Y = Z * math.cos(b) - Y * math.sin(b), Z * math.sin(b) + Y * math.cos(b); return (X, Z, Y + (y if move else 0))
    tri = t2 if low and len(t2) else t; hold(keep); body = paint if isinstance(paint, int) else 0x888888; wb, tr = H['wheelbase'] / 2, H['track'] / 2; n = 0; k = L.k
    for q in tri:
        V = P[q]
        if not wheels and all(abs(abs(p[2]) - wb) < 0.37 and p[1] < 0.72 and abs(p[0]) > tr - 0.22 and math.hypot(abs(p[2]) - wb, p[1] - 0.31) < 0.36 for p in V): continue
        if drop and drop(*V.mean(0)): continue
        cols = []
        for i in q: c = C[i]; h = int(c[0]) << 16 | int(c[1]) << 8 | int(c[2]); cols.append(soft(mixed(0, body, min(1.0, max(c) / 255.0)) if mine[i] else h))
        W = [turned(p) for p in V]; M_ = [turned(p, False) for p in N[q]]; k._smooth(part, [(*T.P(p[0], p[1]), p[2]) for p in W], [T.D((m[0], m[1], m[2])) for m in M_], cols); n += 1
    hold(1.0); return T, n


def flowers(L, x, z, deg=0.0, tub=0xd9c3a5, cols=(0xf08fb4, 0xf7c9d6, 0xf0d070), w=0.7, d=0.34, h=0.42, seed=1):
    """A wooden trough of flowers."""
    T = L.T(x, z, deg); y = L.gy(T); hold(0.6); T.box('wood', -w / 2, w / 2, -d / 2, d / 2, y - 0.03, y + h, tub, 'b'); c = T.P(0, 0); hold(0.35); G = (0x8fb07a, 0x7a9f6c, 0xa3bd84)
    for i in range(max(1, round(w / 0.5))): e = T.P((i + 0.5) * 0.5 - w / 2 if w > 0.6 else 0, 0); clump(L.k, (e[0], e[1], y + h + 0.08), (0.3, 0.22, 0.2), G, seed + i, 6, 3); leafy(L.f, (e[0], e[1], y + h + 0.12), (0.3, 0.24, 0.24), 26, G, 0.12, seed + i); leafy(L.f, (e[0], e[1], y + h + 0.2), (0.3, 0.24, 0.2), 30, cols, 0.085, seed + 31 * i, hollow=0.85)
    hold(1.0)


def bistro(L, x, z, deg=0.0, top=0xf4efe6, chairs=(40, 160, 280), col=0x7fb3a6):
    """A small round table on one foot and bent chairs round it (deg each)."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); hold(0.5); T.lathe('paint', 0, 0, [(0.34, y + 0.71), (0.36, y + 0.725), (0.34, y + 0.74)], top, 12); F.lathe('metal', 0, 0, [(0.2, y), (0.18, y + 0.03), (0.03, y + 0.06), (0.03, y + 0.71)], 0x3f424c, 8, cap=False); L.S.post(x, z, 0.36, y + LOW)
    for i, a in enumerate(chairs):
        t = T.turn((0.72 * math.cos(math.radians(a)), 0.72 * math.sin(math.radians(a))), a + 90).small(); g = y; t.lathe('paint', 0, 0, [(0.19, g + 0.44), (0.19, g + 0.47)], col, 8)          # (its front looks at the table)
        for s in (-1, 1): t.tube('metal', [(s * 0.17, 0.15, g), (s * 0.15, 0.13, g + 0.45)], 0.012, 0x3f424c, 3); t.tube('metal', [(s * 0.17, -0.18, g), (s * 0.16, -0.17, g + 0.5), (s * 0.13, -0.21, g + 0.82), (0, -0.23, g + 0.9)], 0.013, col, 3)
        t.tube('metal', [(-0.09, -0.19, g + 0.47), (0, -0.21, g + 0.74), (0.09, -0.19, g + 0.47)], 0.01, col, 3)
    for e in (0.12, -0.13): F.lathe('paint', e, 0.06 * (1 if e > 0 else -2), [(0.028, y + 0.74), (0.04, y + 0.82)], WHITE, 7); 
    hold(1.0)


def enamel(T, u, v, y, w, h, col, rows, rim=0xfaf4e8, round_=0.1):
    """A plate of enamel on the plane v (y its middle): a rim, a field with cut corners, words [(text, height, y from the middle, colour, font)]."""
    F = T.small(); hold(0.4)
    def plate(a, b, c, d, r): F.face('paint', [(u + p, v + d, y + q) for p, q in ((-a + r, -b), (a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r))], c, (0, 1, 0))
    plate(w / 2, h / 2, rim, 0.02, round_); plate(w / 2 - 0.045, h / 2 - 0.045, col, 0.026, round_ * 0.8); hold(1.0)
    for text, e, q, c, font in rows:
        G, _ = outline(text, e, font); hold(0.35); [F.face('paint', [(u + p[0], v + 0.032, y + q + p[1]) for p in P], c, (0, 1, 0)) for P, _ in G]
    hold(1.0)
