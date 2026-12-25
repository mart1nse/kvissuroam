"""What Riga's places of the car people share (24 Dec 2026, Martin: "Oh and car underground culture hotspots too"): Helsinki's toolbox (tools/hel/blender/carlife.py: kiosks,
neon, tents, tyre marks, workshops, cars) pointed at Riga's map, with Latvian words for the walls, and the few things more that these places want.

    from carkit import *
    L = Life('cars_mols', (x, z), 'riga'); G = grid(L, x, z, deg)      # G(u, v) -> (x, z) in a frame turned as the place is; G.deg its turn
    L.done()

No people, no real firm's, club's or person's name, no badge, no real plate; every word painted anywhere is an ordinary one."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'hel', 'blender'))
os.environ['MARKS'] = 'riga'
import streetart                                                   # noqa: E402
from carbikes import bike                                          # noqa: E402,F401
from carlife import AMBER, COOL, CREAM, CYAN, DARK, GLOW, LIME, Life, M, PINK, RED, RUBBER, RUST, STEEL, TAR, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise, outline  # noqa: E402,F401

# (night, smoke, rubber, bridge, river, motor, neon, gull, fox, wind, tyre, grip, spark, angle, full moon ...)
streetart.WORDS = ('NAKTS', 'DŪMI', 'GUMIJA', 'TILTS', 'UPE', 'MOTORS', 'NEONS', 'KAIJA', 'LAPSA', 'VĒJŠ', 'RIEPA', 'TURBO', 'LENĶIS', 'DZIRKSTS', 'ZVAIGZNE', 'SLĪDE', 'LOKS', 'BENZĪNS', 'KRASTS', 'ĒNA')
# (a round thing lower than 1.5 m, a stack of tyres, a drum, a motorcycle, is told to the game a little higher than it is: it asks a post about a car's roof, not its bumper)
SITE = __import__('hel').Site; _post = SITE.post
SITE.post = lambda self, x, z, r, top: _post(self, x, z, r, max(top, M.ground(x, z) + 1.7))
at = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
TAU = 2 * math.pi


class grid:
    """A place's own frame: u along deg, v to its right, metres; G(u, v) is the game's (x, z); a thing that is to look along +v of it takes G.deg, along +u G.deg - 90."""
    def __init__(self, L, x, z, deg): self.deg, self.x, self.z, self.c, self.s = deg, x, z, math.cos(math.radians(deg)), math.sin(math.radians(deg))
    def __call__(self, u, v): return (self.x + u * self.c - v * self.s, self.z + u * self.s + v * self.c)


def barriers(L, a, b, cols=(0xe8606a, 0xf6f1ea), l=1.5, h=0.82, w=0.46, solid=True):
    """Hollow plastic barriers foot to foot along a line, in turn of two colours; their foot broad, their top narrow."""
    D = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(D / l)); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); hold(0.4)
    for i in range(n):
        T = L.T(*at(a, b, (i + 0.5) / n), deg); y = L.gy(T); q = D / n / 2 - 0.02; c = cols[i % len(cols)]; P = [(w / 2, y), (w / 2, y + 0.2), (w * 0.2, y + 0.42), (w * 0.17, y + h)]
        for s in (-1, 1):
            for (p, e), (r, g) in zip(P, P[1:]): T.face('paint', [(-q, s * p, e), (q, s * p, e), (q, s * r, g), (-q, s * r, g)], c, (0, s, 0.3))
        T.face('paint', [(-q, -P[3][0], y + h), (q, -P[3][0], y + h), (q, P[3][0], y + h), (-q, P[3][0], y + h)], dim(c, 1.04), (0, 0, 1))
        for s in (-1, 1) if i in (0, n - 1) else (): T.face('paint', [(s * q, -w / 2, y), (s * q, w / 2, y), (s * q, P[3][0], y + h), (s * q, -P[3][0], y + h)], dim(c, 0.9), (s, 0, 0))
    hold(1.0)
    if solid: L.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + h, both=True)


def pen(L, pts, **o):
    for a, b in zip(pts, pts[1:]): barriers(L, a, b, **o)


def arch(L, x, z, deg, w=8.4, h=4.7, r=0.5, col=PINK, col2=WHITE, words='', ink=0x5a3f8c, r2=None):
    """A blown-up arch of cloth over a way w metres wide, read from both sides (+v first), its feet weighed down."""
    T = L.T(x, z, deg); a = w / 2 + r; y = L.gy(T); F = T.small(); k = 1.3; hold(0.45)
    path = [(-a, 0.0), (-a, h - k), (-a + k * 0.3, h - k * 0.3 + r), (-a + k, h + r), (a - k, h + r), (a - k * 0.3, h - k * 0.3 + r), (a, h - k), (a, 0.0)]
    fine = []                                                      # (cut into bands of two metres, each a little fuller in its middle)
    for (p, q), (s, t) in zip(path, path[1:]): n = max(1, round(math.hypot(s - p, t - q) / 1.1)); fine += [(p + (s - p) * i / n, q + (t - q) * i / n) for i in range(n)]
    fine.append(path[-1])
    for i, (p, s) in enumerate(zip(fine, fine[1:])): T.tube('sheet', [(p[0], 0, y + p[1]), (s[0], 0, y + s[1])], r * (1.0 if i % 2 else 0.97), col if (i // 2) % 2 else col2, 10)
    if words:
        hold(0.3); T.box('sheet', -a + k + 0.2, a - k - 0.2, -r * 1.04, r * 1.04, y + h + r - 0.42, y + h + r + 0.42, col2, 'we')
        for s in (0, 180): t = L.T(x, z, deg + s); L.word(t, 0, r * 1.04 + 0.02, y + h + r - 0.27, words, 0.54, ink, keep=0.6)
    hold(1.0)
    for s in (-1, 1):
        F.box('concrete', s * a - 0.55, s * a + 0.55, -0.8, 0.8, y - 0.05, y + 0.22, 0xb5b0a7, 'b'); L.post(T, s * a, 0, r + 0.1, 3.0)
        for e in (-1, 1): F.bar('metal', (s * a, e * r, y + 2.4), (s * (a + 0.9), e * 1.5, y + 0.02), 0.012, 0.012, 0xd9d7d2, skip='az')


def paper(L, T, u, v, y, w, h, rows, col=WHITE, deg=0.0):
    """A board with words on it, its plane at v, its middle at u, its foot at y: rows [(text, height, colour)] from its head down."""
    hold(0.5); T.box('paint', u - w / 2, u + w / 2, v - 0.03, v, y, y + h, col, ''); q = y + h - 0.12
    for t, e, c in rows: q -= e * 1.3; L.word(T.small(), u, v + 0.012, q, t, e, c, keep=0.4); q -= e * 0.25
    hold(1.0)


def table(L, x, z, deg, l=2.0, w=0.75, cloth=0xf4f0e6, h=0.75):
    T = L.T(x, z, deg); y = L.gy(T); hold(0.5); T.box('sheet', -l / 2, l / 2, -w / 2, w / 2, y - 0.02, y + h, dim(cloth, 0.95), 'bt'); T.box('paint', -l / 2, l / 2, -w / 2, w / 2, y + h, y + h + 0.03, cloth, 'b'); hold(1.0); L.solid(T, -l / 2, l / 2, -w / 2, w / 2, y + h); return T, y + h + 0.03


def toycar(L, x, z, deg, col, y=None, l=0.9):
    """A model car of a fifth of the true size: its shell, glass and four wheels; its nose to +u."""
    F = L.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; s = l / 4.4; hold(0.4); B = lambda u0, u1, w, y0, y1, c, p='paint', sk='': F.box(p, u0 * s, u1 * s, -w * s, w * s, y + y0 * s, y + y1 * s, c, sk)
    B(-2.2, 2.2, 0.9, 0.25, 0.75, col, sk='b'); B(-1.5, 0.7, 0.72, 0.75, 1.25, 0x2b2c34, sk='b'); B(-1.3, 0.4, 0.68, 1.25, 1.3, col, sk='b'); B(-2.3, -1.95, 0.85, 0.95, 1.03, dim(col, 0.8))
    for u in (-1.35, 1.35):
        for e in (-1, 1): B2 = (e * 0.92, ); F.lathe('paint', u * s, B2[0] * s, [(0.33 * s, y), (0.33 * s, y + 0.62 * s)], RUBBER, 6)
    hold(1.0)


def bigword(L, x, z, deg, text, h, col, keep=0.5):
    """A word painted flat on the ground, read by whoever looks along -v (its foot towards +v)."""
    G, _ = outline(text, h, 'sans'); T = L.T(x, z, deg); hold(keep)
    for P, _ in G: q = [T.P(p[0], -p[1]) for p in P]; L.f.face('line', [(a, b, M.ground(a + L.o[0], b + L.o[1]) + 0.022) for a, b in q], col, (0, 0, 1))
    hold(1.0)


def stripe(L, a, b, w=0.12, col=0xeceaf2, step=3.0):
    """A painted line on the tarmac from a to b, in pieces short enough to lie on the ground."""
    l = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / step)); ex, ez = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2; p = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]; hold(0.0)
    for (x0, z0), (x1, z1) in zip(p, p[1:]): L.f.face('line', [(x - L.o[0], z - L.o[1], M.ground(x, z) + 0.022) for x, z in ((x0 - ex, z0 - ez), (x1 - ex, z1 - ez), (x1 + ex, z1 + ez), (x0 + ex, z0 + ez))], col, (0, 0, 1))
    hold(1.0)


def heap(L, x, z, n=4, r=0.31, h=0.21, col=RUBBER, top=None, solid=True, sides=10):
    """A stack of tyres of a third of the box's own triangles, for where they stand by the dozen; top: the uppermost one painted."""
    T = L.T(x, z); y = L.gy(T); hold(0.6)
    for i in range(n): e = y + i * h; u, v = (0.035 * math.sin(i * 2.4 + x), 0.035 * math.cos(i * 1.7 + z)) if i else (0, 0); c = top if top is not None and i == n - 1 else dim(col, 0.92 + 0.3 * noise(i, x, z)); T.lathe('paint', u, v, [(r * 0.9, e), (r, e + h * 0.3), (r, e + h * 0.72), (r * 0.9, e + h)] + ([(r * 0.6, e + h), (r * 0.56, e + h * 0.4)] if i == n - 1 else []), c, sides, cap=False)
    T.lathe('paint', 0, 0, [(r * 0.58, y + n * h - h * 0.6), (0.0, y + n * h - h * 0.6)], 0x1b1a20, sides, cap=False); hold(1.0)
    if solid: L.S.post(x, z, r, y + n * h)


def trees(x, z, r):
    """The map's trees round a point: [(x, z, height)...]"""
    import gzip
    import struct

    import numpy as np
    out = []
    for i in range(int((x - r + 800) // 640), int((x + r + 800) // 640) + 1):
        for j in range(int((z - r + 800) // 640), int((z + r + 800) // 640) + 1):
            f = f'{M.SEC}/{i}_{j}.kvs'
            if not os.path.exists(f): continue
            b = open(f, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; nv, nt = struct.unpack('<8I', b[:32])[4:6]; t = np.frombuffer(b, np.float32, nt * 6, 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 + nv * 15).reshape(-1, 6); out += [(float(q[0]), float(q[2]), float(q[3])) for q in t if math.hypot(q[0] - x, q[2] - z) < r]
    return out


def fell(L, G, *boxes, r=110):
    """The map's trees inside boxes (u0, v0, u1, v1) of the place's frame are left out one by one (a clearing as big as the box would tell the city's own tools that the ground in it is
    this place's: no yard is laid there)."""
    n = 0
    for x, z, h in trees(*L.o, r):
        u, v = (x - G.x) * G.c + (z - G.z) * G.s, -(x - G.x) * G.s + (z - G.z) * G.c
        if any(a < u < c and b < v < d for a, b, c, d in boxes): L.S.clear((x - 0.7, z - 0.7), (x + 0.7, z - 0.7), (x + 0.7, z + 0.7), (x - 0.7, z + 0.7)); n += 1
    print(n, 'trees felled')


def weed(L, r=80, gap=1.3):
    """The map's trees that something of this place stands in are left out, those alone (called last, before L.done())."""
    near = lambda x, z, hx, hz, deg, p: math.hypot(max(0, abs((p[0] - x) * math.cos(math.radians(deg)) + (p[1] - z) * math.sin(math.radians(deg))) - hx), max(0, abs(-(p[0] - x) * math.sin(math.radians(deg)) + (p[1] - z) * math.cos(math.radians(deg))) - hz)); n = 0
    for x, z, h in trees(*L.o, r):
        d = [near(c[0], c[1], 0.95, 2.3, math.degrees(c[2]), (x, z)) for c in L.S.cars] + [near(*b[:2], b[3], b[4], b[2], (x, z)) for b in L.S.plan['boxes']] + [math.hypot(q[0] - x, q[1] - z) - q[2] for q in L.S.plan['posts']] + [_seg(w, x, z) for w in L.S.plan['walls']]
        if d and min(d) < gap: L.S.clear((x - 0.7, z - 0.7), (x + 0.7, z - 0.7), (x + 0.7, z + 0.7), (x - 0.7, z + 0.7)); n += 1
    print(n, 'trees of the map left out')


def _seg(w, x, z):
    dx, dz = w[2] - w[0], w[3] - w[1]; t = max(0, min(1, ((x - w[0]) * dx + (z - w[1]) * dz) / (dx * dx + dz * dz or 1))); return math.hypot(x - w[0] - dx * t, z - w[1] - dz * t)


def _node(x, z, y):
    """One corner of the ground's grid set to y in this recipe's own idea of it (the game does the same by the plan's `level`, on the squares' own corners)."""
    for sx in {int((x + 800 - d) // 640) for d in (0, 0.5)}:
        for sz in {int((z + 800 - d) // 640) for d in (0, 0.5)}:
            s = M.square(sx, sz)
            if not s['H'].flags.writeable: s['H'] = s['H'].copy()
            s['H'][int(round((z + 800 - 640 * sz) / 2)), int(round((x + 800 - 640 * sx) / 2))] = y


def level(L, ring, y):
    """The ground inside an outline [(x, z)...] laid level at y (a yard whose measured ground goes up and down by a hand's breadth under a row of garages)."""
    import numpy as np
    import shapely
    P = shapely.Polygon(ring); x0, z0, x1, z1 = P.bounds; L.S.plan.setdefault('level', []).append([round(y, 2), *[round(float(c), 1) for p in ring for c in p]]); was = []
    for x in np.arange(2 * math.floor(x0 / 2), x1 + 2, 2.0):
        for z in np.arange(2 * math.floor(z0 / 2), z1 + 2, 2.0):
            if shapely.contains_xy(P, x, z): was.append(M.ground(x, z)); _node(x, z, y)
    print('laid level at', y, 'what was', round(float(min(was)), 2), '..', round(float(max(was)), 2))


def flatten(L, *areas, step=0.1):
    """Heaps of earth and rubble that lay about when the laser flew over are taken off the ground: areas: outlines [(x, z)...], each filled in evenly from the ground
    round its outline. Written as the plan's `level` (src/world/riga/marks.js), and this recipe's own idea of the ground goes by it too."""
    import numpy as np
    import shapely
    out = L.S.plan.setdefault('level', [])
    for ring in areas:
        P = shapely.Polygon(ring); shapely.prepare(P); x0, z0, x1, z1 = P.bounds; X, Z = np.arange(2 * math.floor(x0 / 2) - 4, x1 + 6, 2.0), np.arange(2 * math.floor(z0 / 2) - 4, z1 + 6, 2.0)
        A = np.array([[M.ground(x, z) for x in X] for z in Z]); gx, gz = np.meshgrid(X, Z); on = shapely.contains_xy(P, gx, gz); B = A.copy(); B[on] = A[~on & shapely.contains_xy(P.buffer(3), gx, gz)].mean()
        for _ in range(1500): m = (np.roll(B, 1, 0) + np.roll(B, -1, 0) + np.roll(B, 1, 1) + np.roll(B, -1, 1)) / 4; B[on] = m[on]
        q = np.round(B / step) * step; lo, hi = q[on].min(), q[on].max(); n = 0
        for k in range(round((hi - lo) / step) + 1):
            h = lo + k * step; w = on & (q > h - step / 2); U = shapely.union_all([shapely.box(a - 1, b - 1, a + 1, b + 1) for a, b in zip(gx[w], gz[w])]); n += 1
            for g in getattr(U, 'geoms', [U]): out.append([round(float(h), 2), *[round(float(c), 1) for p in list(shapely.Polygon(g.exterior).simplify(0.01).exterior.coords)[:-1] for c in p]])
        for j, i in zip(*np.nonzero(on)): _node(X[i], Z[j], q[j, i])          # (the game's own rule, on the squares' own nodes)
        print('flattened', round(float(A[on].max()), 1), 'to', round(float(lo), 2), '..', round(float(hi), 2), f'in {n} steps')


def loud(L, x, z, deg, n=2, w=1.3, h=0.8, col=0x26262e, ring=PINK, y=None, F=None):
    """A box of loudspeakers behind an open boot, its cones to +v, a ring of light round each."""
    T = L.T(x, z, deg); y = L.gy(T) + 0.32 if y is None else y; F = T.small(); hold(0.5); T.box('paint', -w / 2, w / 2, -0.32, 0.3, y, y + h, col, ''); r = min(h * 0.42, w / n * 0.42)
    for i in range(n):
        u = (i - (n - 1) / 2) * w / n; c = y + h / 2; q = lambda e, o, k=14: [(u + e * math.cos(TAU * j / k), 0.3 + o, c + e * math.sin(TAU * j / k)) for j in range(k)]
        F.face('metal', q(r, 0.012), 0x55565e, (0, 1, 0)); F.face('paint', q(r * 0.82, 0.018), 0x15151a, (0, 1, 0)); F.face('metal', q(r * 0.3, 0.026, 8), 0xa9adb4, (0, 1, 0)); L.tube(T, [p[:1] + (0.33,) + p[2:] for p in q(r * 1.04, 0)] + [(u + r * 1.04, 0.33, c)], ring, 0.013, 3)
    hold(1.0); return T, y


def soundvan(L, x, z, deg, col=0x6f5aa8, name='BASS', ring=(CYAN, PINK)):
    """A delivery van whose back doors stand open on a wall of loudspeakers; its back to +v. Nothing of a maker's on it."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); a, h0, h1 = 0.98, y + 0.32, y + 2.25; hold(0.7); b0, b1 = -2.6, 2.45
    side = [(b1, h0), (b1, h1), (-1.3, h1 + 0.02), (-1.95, y + 1.35), (b0, y + 1.1), (b0 - 0.05, h0)]
    for s in (-1, 1): T.face('metal', [(s * a, v, e) for v, e in side], lambda u, v, e: col if e > y + 0.95 else mixed(col, 0xf6f1ea, 0.75), (s, 0, 0))
    for (p, q), (r, s) in zip(side[1:], side[2:]): T.face('metal', [(-a, p, q), (a, p, q), (a, r, s), (-a, r, s)], 0x2b2c34 if q > y + 2 and s < y + 1.5 else col, (0, -0.6, 1))
    hold(0.35); T.face('lamp', [(-a, b1 - 0.75, h0 + 0.1), (a, b1 - 0.75, h0 + 0.1), (a, b1 - 0.75, h1 - 0.05), (-a, b1 - 0.75, h1 - 0.05)], mixed(ring[0], 0x2a2440, 0.72), (0, 1, 0), True); hold(0.6)
    for s in (-1, 1): D = T.turn((s * a, b1), s * 12); D.box('metal', -0.03, 0.03, 0.0, 0.92, h0 + 0.05, h1 - 0.05, col, ''); T.face('metal', [(s * (a - 0.01), b1 - 0.75, h0), (s * (a - 0.01), b1, h0), (s * (a - 0.01), b1, h1), (s * (a - 0.01), b1 - 0.75, h1)], 0x35363d, (-s, 0, 0)); F.face('glass', [(s * (a + 0.006), v, e) for v, e in ((-1.25, y + 1.95), (-0.35, y + 1.95), (-0.35, y + 1.35), (-1.75, y + 1.35))], 0x2f3a4a, (s, 0, 0))
    T.box('metal', -a, a, b1 - 0.75, b1 + 0.02, h0 - 0.05, h0 + 0.05, 0x35363d, ''); T.box('paint', -a, a, b0 - 0.12, b0, h0, y + 0.62, 0x35363d, ''); hold(1.0)
    for v in (-1.75, 1.5):
        for s in (-1, 1): W = T.turn((s * (a - 0.05), v), 90); L.wheel(W.small(), 0, 0, y + 0.33, 0.33, 0.22, spokes=5, turn=0.3)
    X, Z = L.xz(T, 0, b1 - 0.42)
    for j, (n, w, h) in enumerate(((2, 1.85, 0.86), (3, 1.85, 0.6), (4, 1.85, 0.42))): loud(L, X, Z, deg, n, w, h, ring=ring[j % 2], y=h0 + 0.06 + (0, 0.88, 1.5)[j] * 0.98)
    for s in (-1, 1): N = L.T(*L.xz(T, s * (a + 0.01), 0.75), deg - s * 90); L.word(N.small(), 0, 0.012, y + 1.25, name, 0.62, 0xfff3dc, keep=0.5)
    L.solid(T, -a, a, b0, b1, h1); L.pool(*L.xz(T, 0, b1 + 1.4), 2.4, ring[0], 0.24, oval=1.2, deg=deg)


def truss(L, x, z, deg, w=11.0, h=5.0, col=0xc3c8cf, s=0.36):
    """A portal of silver lattice over a way, standing on two feet; returns its frame and the height of its beam's middle."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); a = w / 2; q = s / 2; hold(0.45)
    def run(P, n):                                                    # (P(t, i): the place of the lattice's chord i at t)
        for i in range(4): T.bar('metal', P(0, i), P(1, i), 0.05, 0.05, col, skip='az')
        for j in range(n):
            for i in range(4): F.bar('metal', P(j / n, i), P((j + 1) / n, (i + 1) % 4), 0.024, 0.024, dim(col, 0.9), skip='az')
    c = ((-q, -q), (q, -q), (q, q), (-q, q)); run(lambda t, i: (-a - q + (2 * a + s) * t, c[i][0], y + h + c[i][1]), round(w / 0.55))
    for e in (-1, 1): run(lambda t, i, e=e: (e * a + c[i][0], c[i][1], y + 0.1 + (h - q - 0.1) * t), round(h / 0.55)); T.box('concrete', e * a - 0.6, e * a + 0.6, -0.6, 0.6, y - 0.1, y + 0.14, 0x55565e); L.post(T, e * a, 0, 0.35, h)
    hold(1.0); return T, y + h


def cup(F, u, v, y, h=0.3, col=0xe9bd55): hold(0.4); F.lathe('metal', u, v, [(0.24 * h, y), (0.24 * h, y + 0.18 * h), (0.07 * h, y + 0.24 * h), (0.07 * h, y + 0.45 * h), (0.3 * h, y + 0.66 * h), (0.36 * h, y + h)], col, 9); hold(1.0)


def crowd(L, a, b, l=2.2, col=0xc9ced4, solid=True):
    """Crowd barriers hooked to one another along a line: a bent tube, thin bars, two flat feet each."""
    D = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(D / l)); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); h = 1.08
    for i in range(n):
        T = L.T(*at(a, b, (i + 0.5) / n), deg + 2.2 * (noise(i, a[0], b[1]) - 0.5)); F = T.small(); y = L.gy(T); q = D / n / 2 - 0.05; hold(0.5)
        T.tube('metal', [(-q, 0, y + 0.08), (-q, 0, y + h - 0.12), (-q + 0.12, 0, y + h), (q - 0.12, 0, y + h), (q, 0, y + h - 0.12), (q, 0, y + 0.08)], 0.021, col, 5); T.bar('metal', (-q, 0, y + 0.2), (q, 0, y + 0.2), 0.028, 0.028, col, skip='az')
        for j in range(1, 12): F.bar('metal', (-q + 2 * q * j / 12, 0, y + 0.2), (-q + 2 * q * j / 12, 0, y + h), 0.014, 0.014, dim(col, 0.94), skip='az')
        for e in (-q + 0.22, q - 0.22): F.box('metal', e - 0.03, e + 0.03, -0.32, 0.32, y + 0.0, y + 0.045, dim(col, 0.85), 'b'); F.bar('metal', (e, 0, y + 0.04), (e, 0, y + 0.2), 0.03, 0.03, col, skip='az')
        hold(1.0)
    if solid: L.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + h, both=True)


def generator(L, x, z, deg, col=0xd9a24a):
    """A light generator in its tube frame, a can beside it."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); hold(0.5); T.box('paint', -0.36, 0.36, -0.24, 0.24, y + 0.1, y + 0.4, 0x35363d, ''); T.box('paint', -0.33, 0.33, -0.22, 0.22, y + 0.4, y + 0.62, col, 'b'); F.lathe('metal', 0.39, 0.0, [(0.09, y + 0.2), (0.09, y + 0.24)], STEEL, 8)
    for s in (-1, 1): F.tube('metal', [(-0.44, s * 0.29, y + 0.03), (0.44, s * 0.29, y + 0.03), (0.44, s * 0.29, y + 0.66), (-0.44, s * 0.29, y + 0.66), (-0.44, s * 0.29, y + 0.03)], 0.018, 0xc8453e, 5)
    F.box('paint', 0.72, 0.9, -0.17, 0.17, y, y + 0.44, 0x5f8f6a, ''); F.box('paint', 0.77, 0.85, -0.06, 0.1, y + 0.44, y + 0.5, 0x4a7455, 'b'); hold(1.0); L.solid(T, -0.45, 0.45, -0.3, 0.3, y + 0.66)


def loose(L, x, z, n=9, r=0.31, spread=1.1, seed=0, cols=(RUBBER,)):
    """Worn tyres thrown on a heap: the lower ones lie, the upper ones lean on them."""
    T = L.T(x, z, 360 * noise(x, z, seed)); y = L.gy(T); hold(0.6); w = 0.21
    for i in range(n):
        t, k = i / max(1, n - 1), 2.399963 * i; d = spread * math.sqrt(t) * (1 - 0.0 * t); low = i >= n * 0.38; u, v = d * math.cos(k) * (1 if low else 0.45), d * math.sin(k) * (1 if low else 0.45); c = dim(cols[i % len(cols)], 0.9 + 0.32 * noise(i, x, 3)); lean = (0.05 if low else 0.25 + 0.5 * noise(i, z, 5)); a = 6.283 * noise(i, x, z); e = (0 if low else 0.3 + 0.12 * (i % 2)) + w / 2 + r * math.sin(lean) * 0.7
        ax = (math.sin(lean) * math.cos(a), math.sin(lean) * math.sin(a), math.cos(lean)); p1 = (-math.sin(a), math.cos(a), 0.0); p2 = (ax[1] * p1[2] - ax[2] * p1[1], ax[2] * p1[0] - ax[0] * p1[2], ax[0] * p1[1] - ax[1] * p1[0]); P = lambda q, R, o: (u + R * (math.cos(q) * p1[0] + math.sin(q) * p2[0]) + o * ax[0], v + R * (math.cos(q) * p1[1] + math.sin(q) * p2[1]) + o * ax[1], max(y + 0.005, y + e + R * (math.cos(q) * p1[2] + math.sin(q) * p2[2]) + o * ax[2]))
        ring = [(r * 0.6, w / 2 - 0.02), (r * 0.92, w / 2), (r, w * 0.28), (r, -w * 0.28), (r * 0.92, -w / 2), (r * 0.6, -w / 2 + 0.02)]; m = 9
        for (R, o), (Q, s) in zip(ring, ring[1:]):
            for j in range(m):
                g, h = TAU * j / m, TAU * (j + 1) / m; q = (g + h) / 2; nu, nv, ne = (ax[k2] * (1 if o + s > 0.05 else -1 if o + s < -0.05 else 0) + (math.cos(q) * p1[k2] + math.sin(q) * p2[k2]) * (1 if abs(o + s) < 0.12 else 0.2) for k2 in range(3)); T.face('paint', [P(g, R, o), P(h, R, o), P(h, Q, s), P(g, Q, s)], c, (nu, nv, ne))
        for s in (1, -1): T.face('paint', [P(TAU * j / m, r * 0.6, s * (w / 2 - 0.06)) for j in range(m)], 0x17161b, tuple(s * q for q in ax))
    hold(1.0); L.S.post(x, z, spread * 0.8, y + 0.7)


def block(L, x, z, deg, text=None, col=0xc2bdb4, ink=PINK, l=2.4, w=0.6, h=0.8):
    """A cast concrete block as they are set across a way, a word sprayed on it."""
    T = L.T(x, z, deg); lo, y = L.foot(T, -l / 2, l / 2, -w / 2, w / 2); hold(0.5); T.box('concrete', -l / 2, l / 2, -w / 2, w / 2, lo - 0.1, y + h, col, 'b')
    for e in (-0.6, 0.6): T.small().tube('metal', [(e - 0.08, 0, y + h), (e - 0.06, 0, y + h + 0.09), (e + 0.06, 0, y + h + 0.09), (e + 0.08, 0, y + h)], 0.014, 0x7a5f52, 4)
    if text:
        for s in (0, 180): t = L.T(x, z, deg + s); L.word(t.small(), 0, w / 2 + 0.012, y + h * 0.22, text, h * 0.52, ink, keep=0.4)
    hold(1.0); L.solid(T, -l / 2, l / 2, -w / 2, w / 2, y + h)


# ---- a garage's own things, and what stands before it on a summer evening
def sofa(L, x, z, deg, col=0x8f5a6a, w=1.9, cat=None):
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); a = w / 2; hold(0.5); T.box('paint', -a, a, -0.4, 0.38, y + 0.1, y + 0.36, dim(col, 0.86)); T.box('paint', -a, a, -0.44, -0.2, y + 0.36, y + 0.86, col)
    for s in (-1, 1): T.box('paint', *sorted((s * a, s * (a - 0.2))), -0.4, 0.38, y + 0.36, y + 0.6, dim(col, 0.94))
    n = max(1, round((w - 0.4) / 0.72)); q = (w - 0.4) / n
    for i in range(n): F.box('paint', -a + 0.21 + q * i, -a + 0.19 + q * (i + 1), -0.2, 0.4, y + 0.36, y + 0.5, dim(col, 1.08), 'b')
    if w > 1.2: F.bar('paint', (-a + 0.32, -0.13, y + 0.5), (-a + 0.42, -0.2, y + 0.86), 0.4, 0.12, 0xe3c25a)
    hold(1.0); L.solid(T, -a, a, -0.44, 0.38, y + 0.86); return T, y


def rug(L, x, z, deg, w=3.0, d=2.0, col=0x9a3b45, col2=0xe9d3a4, col3=0x3f5f7a, T=None, up=0.03):
    """A woven carpet: its border, a field, three stars; flat on the ground, or on a wall by a frame T whose (u, v) lie in the wall."""
    T = T or L.T(x, z, deg).small(); y = L.gy(T); hold(0.5)
    def quad(u0, u1, v0, v1, c, e): T.face('paint', [(u0, v0, L.gy(T, u0, v0) + up + e), (u1, v0, L.gy(T, u1, v0) + up + e), (u1, v1, L.gy(T, u1, v1) + up + e), (u0, v1, L.gy(T, u0, v1) + up + e)], c, (0, 0, 1))
    quad(-w / 2, w / 2, -d / 2, d / 2, col, 0); quad(-w / 2 + 0.12, w / 2 - 0.12, -d / 2 + 0.12, d / 2 - 0.12, col2, 0.004); quad(-w / 2 + 0.2, w / 2 - 0.2, -d / 2 + 0.2, d / 2 - 0.2, col, 0.008)
    for i in (-1, 0, 1):
        for r, c, e in ((0.36, col3, 0.012), (0.22, col2, 0.016)): T.face('paint', [(i * w * 0.27 + r * math.cos(TAU * j / 8) * (1 if j % 2 else 0.62), r * math.sin(TAU * j / 8) * (1 if j % 2 else 0.62), y + up + e) for j in range(8)], c, (0, 0, 1))
    hold(1.0)


def cat(L, x, z, deg, col=0xd98a4a, y=None, white=WHITE):
    """A cat that sits, its tail round its feet; it looks along +u."""
    F = L.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; hold(0.5); F.lathe('paint', -0.02, 0, [(0.085, y), (0.1, y + 0.05), (0.085, y + 0.15), (0.05, y + 0.25), (0.0, y + 0.27)], col, 8, cap=False); F.lathe('paint', 0.045, 0, [(0.0, y + 0.225), (0.05, y + 0.245), (0.058, y + 0.29), (0.04, y + 0.335), (0.0, y + 0.345)], col, 8, cap=False)
    for s in (-1, 1): F.face('paint', [(0.03, s * 0.05, y + 0.32), (0.05, s * 0.018, y + 0.335), (0.035, s * 0.043, y + 0.385)], dim(col, 0.9), (1, 0, 0.2)); F.face('paint', [(0.03, s * 0.05, y + 0.32), (0.05, s * 0.018, y + 0.335), (0.035, s * 0.043, y + 0.385)], dim(col, 0.9), (-1, 0, 0.2)); F.box('paint', 0.05, 0.1, s * 0.035 - 0.02, s * 0.035 + 0.02, y, y + 0.03, white, 'b')
    F.face('paint', [(0.092, -0.032, y + 0.03), (0.092, 0.032, y + 0.03), (0.078, 0.028, y + 0.19), (0.078, -0.028, y + 0.19)], white, (1, 0, 0)); F.tube('paint', [(-0.1, 0.0, y + 0.025), (-0.08, 0.1, y + 0.025), (0.03, 0.12, y + 0.022), (0.1, 0.08, y + 0.02)], 0.022, dim(col, 0.88), 5); hold(1.0)


def novuss(L, x, z, deg):
    """The small billiards of these parts, played with discs over a square board with a net at each corner."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); a = 0.52; h = y + 0.84; hold(0.5); T.box('wood', -a, a, -a, a, h - 0.08, h, 0xd9b98a, 'b')
    for s in (-1, 1): T.box('wood', -a - 0.05, a + 0.05, *sorted((s * a, s * (a + 0.06))), h - 0.1, h + 0.05, 0x7a5238, ''); T.box('wood', *sorted((s * a, s * (a + 0.06))), -a, a, h - 0.1, h + 0.05, 0x7a5238, '')
    for u in (-0.42, 0.42):
        for v in (-0.42, 0.42): F.bar('wood', (u, v, y), (u * 0.95, v * 0.95, h - 0.08), 0.05, 0.05, 0x7a5238, skip='az'); F.lathe('paint', u * 1.06, v * 1.06, [(0.055, h + 0.004), (0.0, h + 0.005)], 0x2b2c34, 8, cap=False)
    for i in range(14): r = 0.16 + 0.24 * noise(i, x); F.lathe('paint', r * math.cos(i * 2.4), r * math.sin(i * 2.4), [(0.024, h), (0.024, h + 0.014)], (0xc8453e, 0x2f3f5a)[i % 2], 7)
    F.tube('wood', [(-0.7, 0.25, h + 0.12), (0.15, 0.08, h + 0.03)], 0.01, 0xb08d68, 5); F.tube('wood', [(0.6, -0.65, y + 0.02), (0.56, -0.58, y + 1.0)], 0.01, 0xb08d68, 5); hold(1.0); L.solid(T, -a, a, -a, a, h)


def planter(L, x, z, col=0xf2efe6, blossom=(PINK, 0xf2c53d, WHITE), r=0.36):
    """An old tyre painted and planted: leaves, blossoms over them."""
    T = L.T(x, z, 40 * x); F = T.small(); y = L.gy(T); hold(0.5); T.lathe('paint', 0, 0, [(r * 0.94, y), (r, y + 0.06), (r, y + 0.16), (r * 0.9, y + 0.22), (r * 0.66, y + 0.21), (r * 0.62, y + 0.12)], col, 12, cap=False); T.lathe('concrete', 0, 0, [(r * 0.68, y + 0.15), (0.0, y + 0.19)], 0x6b5a4a, 9, cap=False)
    # (leaves that arch out from the middle, never the lawn's picture: painting that takes the page a tenth of a second)
    for i in range(34):
        a, q, e = 2.4 * i, r * (0.35 + 0.75 * noise(i, z)), y + 0.24 + 0.24 * noise(i, x + z); c, s = math.cos(a), math.sin(a); w = 0.035 + 0.02 * noise(i, 3.1)
        F.face('sheet', [(0.05 * c, 0.05 * s, y + 0.17), (0.6 * q * c - w * s, 0.6 * q * s + w * c, e), (q * c, q * s, e - 0.03), (0.6 * q * c + w * s, 0.6 * q * s - w * c, e)], (0x93c274, 0xa9d083, 0x7bab68)[i % 3], (0, 0, 1))
    for i in range(12): a, q = 2.4 * i, r * (0.2 + 0.5 * noise(i, x)); e = y + 0.47 - q * 0.3; F.lathe('paint', q * math.cos(a), q * math.sin(a), [(0.0, e + 0.05), (0.045, e + 0.03), (0.02, e)], blossom[i % len(blossom)], 5, cap=False)
    hold(1.0); L.S.post(x, z, r, y + 0.35)
