"""The Market Square on a first Friday (24 Dec 2026): Helsinki's cruising nights have ended here, by the sea under the Empire fronts, since the evening came back
into the centre; American cars most of all, and on some nights a rockabilly band by the Kolera-allas basin. The square, its tents and its boats are tori.py's. Here are
the band's things on their trailer stage at the basin's edge, the players gone for coffee, a floor of chequered boards before it, a caravan of fried vendace that the
gulls keep an eye on, the big cars on the quay and the mixed crowd in the car park's own bays.
    <Blender python> tools/hel/blender/cars_kauppatori.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, STEEL, WARM, dim, hold, mixed

L = Life('cars_kauppatori', (525.0, 10182.0))
TWEED, PLUM, SUNBURST, ROSE = 0xcaa878, 0x5b3f63, 0xa5622f, 0xc98a9a


# ---- shapes of its own
def rings(F, part, R, col, n=6):
    """A rounded body along u: R [(u, v, y, half width, half height)...]."""
    for a, b in zip(R, R[1:]):
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda r, t: (r[0], r[1] + r[3] * math.cos(t), r[2] + r[4] * math.sin(t)); m = (t0 + t1) / 2
            F.face(part, [q(a, t0), q(a, t1), q(b, t1), q(b, t0)], col(m) if callable(col) else col, ((a[4] - b[4]) * (b[0] - a[0]) * 4, math.cos(m), math.sin(m)))


def gull(x, z, deg, y=None, peck=False):
    """A herring gull standing, its beak to +u; peck: its head down at something on the ground."""
    F = L.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; h = -0.2 if peck else 0.0; hold(0.4); back = lambda t: 0xa9b3bd if math.sin(t) > 0.3 else 0xf6f4ef
    rings(F, 'paint', [(-0.27, 0, y + 0.23, 0.02, 0.012), (-0.1, 0, y + 0.22, 0.07, 0.06), (0.05, 0, y + 0.23, 0.085, 0.08), (0.14, 0, y + 0.27 + h * 0.2, 0.06, 0.065)], back); rings(F, 'paint', [(0.14, 0, y + 0.27 + h * 0.2, 0.06, 0.065), (0.2, 0, y + 0.36 + h * 0.8, 0.04, 0.045), (0.25, 0, y + 0.38 + h, 0.038, 0.04), (0.285, 0, y + 0.37 + h, 0.015, 0.015)], 0xf6f4ef)
    F.bar('paint', (0.28, 0, y + 0.37 + h), (0.35, 0, y + 0.355 + h), 0.018, 0.022, 0xe9b640, 'a'); F.bar('paint', (-0.25, 0, y + 0.235), (-0.35, 0, y + 0.225), 0.05, 0.02, 0x2f3035, 'a')
    for s in (-1, 1): F.bar('paint', (0.0, s * 0.035, y), (0.0, s * 0.035, y + 0.17), 0.013, 0.013, 0xe0a47a, 'az')
    hold(1.0)


def slab(F, part, rows, v0, v1, lean, col, edge, at=(0, 0, 0)):
    """A flat thing standing up (a bass, a guitar) by its outline: rows [(height, half width)...], v0..v1 thick, leaning back by `lean` a metre."""
    P = lambda s, r, v: (at[0] + s * r[1], at[1] + v - lean * r[0], at[2] + r[0])
    for a, b in zip(rows, rows[1:]):
        for v, o in ((v1, 1), (v0, -1)): q = [P(-1, a, v), P(1, a, v), P(1, b, v), P(-1, b, v)]; F.face(part, q, graded(F, q, col) if callable(col) else col, (0, o, 0))
        for s in (-1, 1): F.face(part, [P(s, a, v0), P(s, a, v1), P(s, b, v1), P(s, b, v0)], edge, (s, 0, (a[1] - b[1]) * 2))


def graded(T, pts, f):
    """A face's shades by its own corners (a colour function is asked in the place's own frame, not in the turned one's)."""
    W = [(*T.P(p[0], p[1]), p[2]) for p in pts]; C = [f(*p) for p in pts]; return lambda *q: C[min(range(len(W)), key=lambda i: math.dist(W[i], q))]


def bass(T, u, v, y, col=SUNBURST):
    """A double bass leaning in its stand."""
    F = T.small(); hold(0.6); l = 0.22; B = [(0.12, 0.02), (0.15, 0.2), (0.25, 0.31), (0.42, 0.335), (0.58, 0.29), (0.7, 0.215), (0.8, 0.205), (0.92, 0.25), (1.04, 0.255), (1.16, 0.2), (1.24, 0.09), (1.28, 0.03)]
    slab(F, 'wood', B, -0.1, 0.1, l, lambda a, b, q: mixed(0xd9954a, 0x6e3520, min(1, abs(a - u) * 2.9)), 0x6a3a22, (u, v, y)); slab(F, 'wood', [(1.2, 0.028), (1.78, 0.02), (1.84, 0.045), (1.96, 0.03)], 0.02, 0.09, l, 0x2b2226, 0x2b2226, (u, v, y)); hold(1.0)
    at = lambda q, o, e=0.0: (u + e, v + o - l * q, y + q); F.bar('wood', at(0.66, 0.13), at(1.75, 0.105), 0.05, 0.02, 0x2b2226); F.bar('wood', at(0.6, 0.15, -0.07), at(0.6, 0.15, 0.07), 0.02, 0.14, 0xe0c090); F.bar('wood', at(0.3, 0.13), at(0.56, 0.17), 0.08, 0.02, 0x2b2226)
    for s in (-1, 1): F.bar('metal', at(0.62, 0.108, s * 0.13), at(0.86, 0.108, s * 0.11), 0.02, 0.006, 0x2b2226); F.bar('metal', (u, v - 0.45, y), (u + s * 0.3, v + 0.12, y + 0.14), 0.03, 0.03, DARK)
    F.bar('metal', (u, v - 0.45, y), (u, v - 0.3, y + 0.85), 0.03, 0.03, DARK); F.tube('metal', [at(0.0, 0), at(0.13, 0)], 0.012, STEEL, 5)


def guitar(T, u, v, y, col=0xe58a4a):
    F = T.small(); hold(0.45); slab(F, 'paint', [(0.22, 0.05), (0.26, 0.17), (0.36, 0.205), (0.48, 0.17), (0.56, 0.135), (0.66, 0.155), (0.72, 0.1), (0.68, 0.03)], -0.035, 0.035, 0.25, col, dim(col, 0.6), (u, v, y)); slab(F, 'wood', [(0.66, 0.025), (1.16, 0.02), (1.2, 0.045), (1.34, 0.03)], 0.02, 0.045, 0.25, 0x5a3a2c, 0x4a2f25, (u, v, y)); hold(1.0)
    F.bar('metal', (u, v - 0.32, y), (u, v - 0.12, y + 0.7), 0.025, 0.025, DARK); [F.bar('metal', (u, v - 0.2, y + 0.25), (u + s * 0.16, v + 0.1, y), 0.025, 0.025, DARK) for s in (-1, 1)]


def amp(T, u, v, y, w=0.62, h=0.56, col=TWEED, lit=PINK):
    """A tweed amplifier: its cloth, its cone behind it, a red pilot lamp."""
    F = T.small(); F.box('paint', u - w / 2, u + w / 2, v - 0.13, v + 0.13, y, y + h, col, 'b'); F.box('paint', u - w / 2 + 0.05, u + w / 2 - 0.05, v + 0.13, v + 0.135, y + 0.06, y + h - 0.12, 0x6d5548, 'n'); F.box('metal', u - w / 2 + 0.05, u + w / 2 - 0.05, v + 0.08, v + 0.14, y + h - 0.1, y + h - 0.03, 0xd6cfc0, 'b')
    hold(0.2); F.box('lamp', u + w / 2 - 0.13, u + w / 2 - 0.09, v + 0.14, v + 0.155, y + h - 0.085, y + h - 0.045, lit, 'n', True); hold(1.0); F.tube('paint', [(u - 0.1, v, y + h), (u - 0.09, v, y + h + 0.03), (u + 0.09, v, y + h + 0.03), (u + 0.1, v, y + h)], 0.012, 0x4a3a30, 4)


def drums(T, u, v, y, col=0x7fb0b4):
    """A small kit of the fifties: bass drum, snare, a tom on the floor, two cymbals, the stool."""
    F = T.small(); hold(0.6); n = 14; F.tube('paint', [(u, v - 0.2, y + 0.29), (u, v + 0.2, y + 0.29)], 0.28, col, n)
    for o in (0.205, -0.205): F.face('paint', [(u + 0.27 * math.cos(2 * math.pi * i / n), v + o, y + 0.29 + 0.27 * math.sin(2 * math.pi * i / n)) for i in range(n)], 0xf2eadb, (0, o, 0))
    F.tube('metal', [(u + 0.285 * math.cos(2 * math.pi * i / n), v + 0.2, y + 0.29 + 0.285 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], 0.014, 0xd6d8dc, 4); F.face('paint', [(u + 0.12 * math.cos(math.pi / 2 + 2 * math.pi * i / 10) * (1 if i % 2 == 0 else 0.42), v + 0.212, y + 0.29 + 0.12 * math.sin(math.pi / 2 + 2 * math.pi * i / 10) * (1 if i % 2 == 0 else 0.42)) for i in (0, 1, 9)], 0xc75b5b, (0, 1, 0)); star(F, u, v + 0.212, y + 0.29, 0.16, 0xc75b5b)
    for a, b, r, h0, h1 in ((-0.52, -0.22, 0.17, 0.5, 0.64), (0.55, -0.2, 0.2, 0.22, 0.6)): F.lathe('paint', u + a, v + b, [(r, y + h0), (r, y + h1)], col, 10, cap=False); F.lathe('paint', u + a, v + b, [(r + 0.008, y + h1 - 0.03), (r + 0.008, y + h1)], 0xe8e2d2, 10); [F.bar('metal', (u + a + r * 0.9 * math.cos(q), v + b + r * 0.9 * math.sin(q), y), (u + a + r * 0.9 * math.cos(q), v + b + r * 0.9 * math.sin(q), y + h0 + 0.05), 0.015, 0.015, STEEL, 'az') for q in (0.4, 2.5, 4.6)]
    for a, b, h in ((-0.62, 0.12, 1.02), (0.48, 0.16, 1.16)): F.lathe('metal', u + a, v + b, [(0.2, y + h), (0.05, y + h + 0.03), (0.0, y + h + 0.05)], 0xe0bd6a, 12, cap=False); F.bar('metal', (u + a, v + b, y), (u + a, v + b, y + h + 0.06), 0.016, 0.016, STEEL, 'az')
    F.lathe('paint', u, v - 0.72, [(0.15, y + 0.46), (0.16, y + 0.52), (0.13, y + 0.55)], 0x3b3035, 9); F.bar('metal', (u, v - 0.72, y), (u, v - 0.72, y + 0.46), 0.04, 0.04, STEEL, 'az'); hold(1.0)


def star(F, u, v, y, r, col, lit=False, part='paint', out=1):
    P = [(u + r * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 5), v, y + r * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(10)]
    for i in range(1, 10, 2): F.face(part, [P[i], P[(i + 1) % 10], P[(i + 2) % 10]], col, (0, out, 0), lit)
    F.face(part, [P[i] for i in (1, 3, 5, 7, 9)], col, (0, out, 0), lit)


def mic(T, u, v, y, hat=None):
    """A ribbed microphone of the fifties on its round foot; hat: somebody's straw hat hung on it."""
    F = T.small(); F.lathe('metal', u, v, [(0.15, y), (0.15, y + 0.02), (0.03, y + 0.05), (0.014, y + 0.07), (0.012, y + 1.42)], 0xd6d8dc, 9); F.box('metal', u - 0.04, u + 0.04, v - 0.035, v + 0.035, y + 1.42, y + 1.55, 0xd6d8dc, ''); [F.box('metal', u - 0.044, u + 0.044, v - 0.039, v + 0.039, y + 1.44 + 0.025 * i, y + 1.452 + 0.025 * i, 0x55565e, 'bt') for i in range(4)]
    if hat: hold(0.6); F.lathe('sheet', u, v, [(0.2, y + 1.56), (0.19, y + 1.545), (0.1, y + 1.55), (0.092, y + 1.65), (0.05, y + 1.675)], hat, 12); F.lathe('paint', u, v, [(0.104, y + 1.552), (0.101, y + 1.59)], 0x7a3f45, 12, cap=False); hold(1.0)


def stage(x, z, deg, name, w=6.2, d=3.2):
    """The band's trailer: a plank deck with its skirt, four posts and a scalloped cloth over them, a plum curtain with stars behind, the name in tube on the front."""
    T = L.T(x, z, deg); F = T.small(); a, b = w / 2, d / 2; lo, hi = L.foot(T, -a, a, -b, b); q = hi + 0.72; top = q + 2.55
    n = 10
    for i in range(n): T.box('wood', -a, a, -b + d * i / n, -b + d * (i + 1) / n - 0.012, q - 0.05, q, dim(0xb58f68, 0.9 + 0.2 * L.r.random()), 'bns' if 0 < i < n - 1 else 'b')
    T.box('metal', -a, a, -b, b, q - 0.2, q - 0.05, DARK, 't'); hold(0.55); m = 18
    for i in range(m): e0, e1 = -a + w * i / m, -a + w * (i + 1) / m; T.face('sheet', [(e0, b - 0.02 + 0.03 * (i % 2), lo + 0.06), (e1, b - 0.02 + 0.03 * ((i + 1) % 2), lo + 0.06), (e1, b + 0.02, q - 0.05), (e0, b + 0.02, q - 0.05)], dim(ROSE if i // 2 % 2 else CREAM, 1.0 if i % 2 else 0.93), (0, 1, 0))
    m = 16
    for i in range(m):                                              # (the curtain, in folds, and its stars)
        e0, e1 = -a + w * i / m, -a + w * (i + 1) / m; v0, v1 = -b + 0.1 + 0.07 * (i % 2), -b + 0.1 + 0.07 * ((i + 1) % 2); P = [(e0, v0, q), (e1, v1, q), (e1, v1, top - 0.05), (e0, v0, top - 0.05)]; T.face('sheet', P, dim(PLUM, 1.08 if i % 2 else 0.88), (0, 1, 0)); T.face('sheet', [(p[0], p[1] - 0.02, p[2]) for p in P], dim(PLUM, 0.7), (0, -1, 0))
    for i, (e, h, r) in enumerate(((-2.4, 1.9, 0.16), (-1.5, 2.2, 0.1), (-0.4, 1.95, 0.13), (0.7, 2.25, 0.16), (1.6, 1.85, 0.1), (2.5, 2.15, 0.14), (-2.75, 1.2, 0.09), (2.7, 1.3, 0.1))): star(F, e, -b + 0.2, q + h, r, 0xf0cf8a)
    for s in (-1, 1):
        for v in (-b + 0.06, b - 0.06): T.lathe('metal', s * (a - 0.06), v, [(0.045, lo), (0.04, top)], 0xe7e3da, 7)
    n = 12; f = lambda v: top + 0.35 * (1 - ((v + 0.1) / (b + 0.4)) ** 2); V = [-b - 0.1, -b * 0.4, b * 0.35, b + 0.45]
    for i in range(n):                                              # (the cloth, striped, and its scallops)
        e0, e1 = -a - 0.15 + (w + 0.3) * i / n, -a - 0.15 + (w + 0.3) * (i + 1) / n; c = ROSE if i % 2 else CREAM
        for v0, v1 in zip(V, V[1:]): T.face('sheet', [(e0, v0, f(v0)), (e1, v0, f(v0)), (e1, v1, f(v1)), (e0, v1, f(v1))], c, (0, 0, 1)); T.face('sheet', [(e0, v0, f(v0) - 0.02), (e1, v0, f(v0) - 0.02), (e1, v1, f(v1) - 0.02), (e0, v1, f(v1) - 0.02)], mixed(c, WARM, 0.4), (0, 0, -1))
        for v, o in ((V[-1], 1), (V[0], -1)): y = f(v); T.face('sheet', [(e0, v, y), (e1, v, y), (e1, v, y - 0.22), *[(e0 + (e1 - e0) * t, v, y - 0.22 - 0.1 * math.sin(math.pi * t)) for t in (0.75, 0.5, 0.25)], (e0, v, y - 0.22)], dim(c, 0.97), (0, o, 0))
    hold(1.0); v = V[-1]
    for i in range(13): c = -a + w * i / 12; hold(0.2); F.lathe('lamp', c, v + 0.05, [(0.0, f(v) - 0.05), (0.045, f(v)), (0.03, f(v) + 0.06)], mixed(WARM, 0xffffff, 0.2), 5, cap=False); hold(1.0)
    T.bar('metal', (-a + 0.3, v - 0.25, f(v) + 0.12), (a - 0.3, v - 0.25, f(v) + 0.12), 0.06, 0.06, DARK); [T.bar('metal', (e, v - 0.3, f(v) + 0.1), (e, v - 0.3, f(v) + 0.55), 0.05, 0.05, DARK) for e in (-1.72, 0.62, 1.8)]
    L.neon(T, 0, v - 0.22, f(v) + 0.3, name, 0.62, PINK, font='diner', r=0.028, halo=0.16, solid=mixed(PINK, 0x4a2440, 0.42)); L.tube(T, [(-a + 0.55, v - 0.15, f(v) + 0.2), (a - 0.55, v - 0.15, f(v) + 0.2)], AMBER)
    for s in (-1, 1): L.tube(T, [(s * 2.75 + 0.24 * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 5), v - 0.16, f(v) + 0.52 + 0.24 * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(11)], AMBER)
    for i in range(3): h = lo + (q - lo) * (i + 1) / 4; T.box('wood', a - 1.3, a - 0.4, b + 0.02 + 0.28 * (2 - i), b + 0.3 + 0.28 * (2 - i), h - 0.05, h, 0xa07c58, '')          # (its steps)
    for u in (a - 1.24, a - 0.46):
        F.bar('wood', (u, b + 0.8, lo + 0.1), (u, b + 0.02, q - 0.22), 0.05, 0.18, 0x7a5a42); F.bar('metal', (u, b + 0.78, lo), (u, b + 0.78, lo + 0.95), 0.035, 0.035, STEEL, 'az') if u > a - 1 else None
    F.bar('metal', (a - 0.46, b + 0.78, lo + 0.95), (a - 0.46, b - 0.02, q + 0.9), 0.035, 0.035, STEEL)
    for s in (-1, 1):
        for u in (-0.42, 0.42): L.wheel(F, u, s * (b + 0.02) if s < 0 else b - 0.35, lo + 0.34, 0.33, 0.2, spokes=0)
    L.solid(T, -a, a, -b, b + 0.05, top); p = L.xz(T, 0, b + 1.6); L.pool(*p, 3.4, WARM, 0.2, oval=1.4, deg=deg); L.pool3(T, 0, 0.1, q + 0.01, 2.8, 1.4, WARM, 0.35); L.pool(*L.xz(T, 0, b + 3), 5.5, PINK, 0.08, oval=1.2, deg=deg)
    return T, q


def jukebox(x, z, deg):
    """A jukebox: an arch of coloured tubes round its records and its cloth."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T) + 0.04; hold(0.6); A = [(0.42 * math.cos(math.pi * i / 10), 1.02 + 0.42 * math.sin(math.pi * i / 10)) for i in range(11)]; R = [(0.42, 0.06), *A, (-0.42, 0.06)]
    for (p, q), (r, s) in zip(R, R[1:]): T.face('wood', [(p, -0.3, y + q), (r, -0.3, y + s), (r, 0.24, y + s), (p, 0.24, y + q)], 0x7a4a30, ((p + r) / 2, 0, (q + s) / 2 - 0.9))
    T.face('wood', [(p, -0.3, y + q) for p, q in R], 0x5a3a2c, (0, -1, 0)); T.face('wood', [(p, 0.24, y + q) for p, q in R], 0x8a5636, (0, 1, 0)); hold(0.25)
    e = [(p * 0.72, 0.25, y + max(0.98, 1.02 + (q - 1.02) * 0.72)) for p, q in A]; F.face('lamp', e, graded(F, e, lambda u, v, q: mixed(0xfff0d0, 0xf0a878, min(1, abs(u) * 2.2))), (0, 1, 0), True); F.box('lamp', -0.3, 0.3, 0.25, 0.3, y + 0.86, y + 0.96, 0xffe6bc, 'nb', True)
    for i in range(9): F.box('paint', -0.27 + i * 0.06, -0.225 + i * 0.06, 0.252, 0.256, y + 1.06, y + 1.2, (0x9a4a5a, 0x3f7f86, 0xd8a24a)[i % 3], 'nwebt')
    hold(0.6); F.box('paint', -0.27, 0.27, 0.24, 0.255, y + 0.12, y + 0.8, 0xc08a5a, 'n'); [F.bar('metal', (e, 0.262, y + 0.14), (e * 0.4, 0.262, y + 0.78), 0.014, 0.014, 0xe8dcc0, 'az') for e in (-0.24, -0.12, 0.0, 0.12, 0.24)]; hold(1.0)
    for r, c in ((0.38, AMBER), (0.335, PINK)): L.tube(T, [(r, 0.27, y + 0.12), *[(r * math.cos(math.pi * i / 10), 0.27, y + 1.02 + r * math.sin(math.pi * i / 10)) for i in range(11)], (-r, 0.27, y + 0.12)], c, 0.02)
    L.solid(T, -0.42, 0.42, -0.3, 0.26, y + 1.4); L.pool(*L.xz(T, 0, 0.9), 1.5, 0xffa070, 0.3)


# ---- by the basin: the stage and what the players left on it, the jukebox for the breaks, the boards to dance on
T, y = stage(477.6, 10196.0, 270, 'ROCKABILLY')
bass(T, -1.55, -0.25, y); drums(T, 0.35, -0.55, y); amp(T, -2.45, -0.7, y); amp(T, 1.75, -0.85, y, 0.7, 0.62, 0xd9c08c, AMBER); guitar(T, 2.3, -0.1, y); mic(T, 0.0, 0.95, y, hat=0xe3cf9e); mic(T, -0.95, 0.7, y)
F = T.small(); F.tube('paint', [(1.75, -0.6, y + 0.02), (1.5, 0.2, y + 0.015), (2.0, 0.5, y + 0.015), (2.25, 0.05, y + 0.02)], 0.012, DARK, 4); F.lathe('paint', 0.62, 0.75, [(0.035, y), (0.04, y + 0.1)], 0xf4f0e6, 8)
for s in (-1, 1): L.speakers(480.3, 10196.0 + s * 3.85, 270 - s * 12, 2, 0x5f4d58); t = L.T(480.3, 10196.0 + s * 3.85, 270 - s * 12); t.box('wood', -0.5, 0.5, -0.42, 0.42, L.gy(t) - 0.25, L.gy(t) + 0.015, 0x8a7560)
jukebox(481.6, 10201.6, 250)
D = L.T(485.2, 10196.0, 270); n, e = 8, 0.62; hold(0.55)
for i in range(n):
    for j in range(n): P = [((i + a - n / 2) * e, (j + b - n / 2) * e) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; D.face('paint', [(*p, L.gy(D, *p) + 0.045) for p in P], 0xece2d8 if (i + j) % 2 else 0xc3a0ab, (0, 0, 1))
hold(1.0)
L.lights([(479.6, 10192.9, 3.6), (489.8, 10190.4), (490.6, 10201.9), (479.6, 10199.1, 3.6)], h=3.9, posts=(1, 2), step=0.8)
L.car(472.9, 10195.4, 182, 'hiace #8a1f1c')

# ---- the vendace caravan, a fish over it in tube, the drums one eats at, and the gulls
L.trailer(509.0, 10193.4, 90, 'MUIKUT', 0xa9c4cf, CREAM, AMBER); T = L.T(509.0, 10193.4, 90); y = L.gy(T) + 2.78
fish = [(0.95, 0.0), (0.7, 0.17), (0.3, 0.26), (-0.15, 0.23), (-0.6, 0.07), (-0.95, 0.26), (-0.86, 0.0), (-0.95, -0.24), (-0.6, -0.06), (-0.15, -0.2), (0.3, -0.22), (0.7, -0.14), (0.95, 0.0)]
L.tube(T, [(-0.2 + p * 0.85, 0.72, y + 0.95 + q * 0.85) for p, q in fish], CYAN, 0.022); L.tube(T, [(0.32 + 0.05 * math.cos(math.pi * i / 3), 0.74, y + 1.0 + 0.05 * math.sin(math.pi * i / 3)) for i in range(7)], PINK, 0.014); [L.tube(T, [(-0.2 + e, 0.73, y + 1.05), (-0.29 + e, 0.73, y + 0.95), (-0.2 + e, 0.73, y + 0.86)], CYAN, 0.013) for e in (0.18, 0.0, -0.18)]
for u in (-1.12, 0.7): T.bar('metal', (u, 0.66, y - 0.05), (u, 0.66, y + 0.95), 0.04, 0.04, DARK)
T.small().bar('metal', (-1.12, 0.66, y + 0.93), (0.7, 0.66, y + 0.93), 0.035, 0.035, DARK)
gull(*L.xz(T, -1.5, -0.2), 40, y - 0.03); gull(*L.xz(T, -0.9, -0.55), 200, y - 0.03); P = (500.4, 10197.0)                                                # (somebody's tray left on the stones)
for r, a, peck in ((0.44, 205, True), (0.95, 280, False), (1.5, 120, False)): gull(P[0] - r * math.cos(math.radians(a)), P[1] - r * math.sin(math.radians(a)), a, peck=peck)
S_ = L.T(*P, 20).small(); q = M.ground(*P) + 0.015; S_.box('paint', -0.11, 0.11, -0.075, 0.075, q, q + 0.03, 0xf4f0e6, 'b'); [S_.bar('paint', (-0.08 + 0.05 * i, -0.05, q + 0.045), (-0.05 + 0.05 * i, 0.06, q + 0.045), 0.022, 0.02, 0xc99a5c) for i in range(4)]
L.reel(503.0, 10191.8); L.reel(503.4, 10195.2); L.aframe(505.0, 10198.0, 60, [('MUIKUT', 0.13, 0xffe2a8), ('KAHVI', 0.13, 0xf4f0e6), ('MUNKKI', 0.13, 0xffb9c9)]); L.rubbish(507.6, 10197.9, 0x4f7f86)
F = L.T(503.4, 10195.2).small(); y = M.ground(503.4, 10195.2) + 0.72; [F.lathe('paint', a, b, [(0.03, y), (0.038, y + 0.1)], 0xf4f0e6, 8) for a, b in ((0.2, 0.1), (-0.12, 0.25), (-0.2, -0.2))]

# ---- the quay: the American cars in a loose row with their noses to the music, two of them turned to each other, chairs where their owners sat
for x, z, deg, what in ((496.2, 10209.4, 152, 'belair #2f9c9a'), (499.9, 10209.0, 148, 'mustang #2c6b4a'), (503.6, 10209.6, 153, 'belair #e8dcc0'), (511.0, 10209.2, 150, 'amazon #9fb6c4'), (514.5, 10209.4, 146, 'belair #a3161c'), (524.8, 10209.0, 118, 'mustang #8f1216'), (530.6, 10209.8, 232, 'v940 #14233f'), (536.6, 10208.8, 176, 'supra #efeeea')): L.car(x, z, deg, what)
L.chair(506.5, 10211.0, 160); L.chair(507.6, 10211.3, 175, 0xc97a8a); L.cooler(507.1, 10210.2, 10); L.boombox(508.6, 10210.6, 190)
L.chair(527.0, 10212.4, 170, 0xd9a24a); L.chair(528.2, 10212.5, 185); L.cooler(526.2, 10211.8, 60, 0xc97a8a)

for i, (x, z) in enumerate(((501.2, 10216.8), (506.3, 10216.8), (511.4, 10216.7), (516.4, 10216.6), (521.4, 10216.5), (529.4, 10216.9), (533.2, 10216.7))):      # (the square's red benches, to the sea)
    T = L.T(x, z, 0); F = T.small(); y = L.gy(T); hold(0.6); [T.box('wood', -0.95, 0.95, -0.2 + 0.14 * j, -0.08 + 0.14 * j, y + 0.42, y + 0.46, 0xa8504a, '') for j in range(3)]; [T.box('wood', -0.95, 0.95, -0.3 - 0.03 * j, -0.26 - 0.03 * j, y + 0.56 + 0.16 * j, y + 0.68 + 0.16 * j, 0xa8504a, '') for j in range(2)]; hold(1.0)
    for s in (-0.7, 0.7): F.bar('metal', (s, -0.32, y + 0.84), (s, -0.2, y), 0.05, 0.05, DARK, 'az'); F.bar('metal', (s, 0.16, y + 0.42), (s, 0.18, y), 0.05, 0.05, DARK, 'az'); F.bar('metal', (s, -0.24, y + 0.4), (s, 0.2, y + 0.4), 0.05, 0.04, DARK)
    L.solid(T, -0.95, 0.95, -0.35, 0.22, y + 0.8)
gull(511.9, 10216.5, 100, M.ground(511.4, 10216.7) + 0.46); gull(518.8, 10218.4, 70)

# ---- the car park's bays: both its rows as they fill of an evening, chairs in an empty one
for i, c in enumerate(('belair #7fa9c4', '', 'mustang #16243f', 'evo6 #f2f2ee', '', 'kupla #86b596', 'amazon #650f13', '', 'saab900 black', '', 'r32 #7d8f9c', 'w123 #d8c59c', '', 'mustang #0c0c0e')):
    if c: L.car(547.3 + 2.49 * i, 10144.9 + L.r.uniform(-0.15, 0.15), L.r.uniform(-1.8, 1.8), c)
for i, c in enumerate(('', 'w123 #23392c', '', '', 'r32 #e9ebec', 'saab900 #5a0a10', '', 'belair #a3161c', '', '', 'kupla #e4dfcf', '', 'evo6 #c80d14')):
    if c: L.car(548.7 + 2.55 * i, 10157.0 + L.r.uniform(-0.1, 0.1), 180 + L.r.uniform(-1.8, 1.8), c)
L.chair(549.5, 10143.6, 12); L.chair(550.3, 10143.4, -8, 0xc97a8a); L.cooler(549.9, 10144.8, 0, 0xd9a24a); L.boombox(549.9, 10144.8, 0, y=M.ground(549.9, 10144.8) + 0.39)
L.aframe(542.6, 10148.4, 80, [('PERJANTAI', 0.11, 0xffb9c9), ('KLO 18-23', 0.11, 0xf4f0e6)]); L.burn((541.0, 10152.6), (529.5, 10151.2), 0.5, dark=0.6)
L.done()
