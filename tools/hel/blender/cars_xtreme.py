"""The ice hall's forecourt in October, the last weekend of the season (24 Dec 2026). In the years about 2007 to 2009 the tuning and custom show that closed the year
filled the hall's three floors, its corridors and this slab-paved yard: clubs built stands of their own with carpets, one of them poured coffee, and the finals of a
Nordic tuner award drew some forty cars from round the Baltic. What is built is one such evening out in the yard: a portal of girders with a whole rear wing on its head,
a street of three club stands (revs, sofas, sparks), a boot that is a wall of loudspeakers, the drift team's tent, and at the street's end the winner on a lit disc.
The clubs, the words and the numbers are made up; the way in from the car park, the street, the cross way and the lanes round the stands are open to drive.
    <Blender python> tools/hel/blender/cars_xtreme.py"""
import math

from tunerlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RED, STEEL, VIOLET, WARM, WHITE, dim, hold, mixed, noise

C, A = (-1156.0, 7648.0), 43.0
L = Life('cars_xtreme', C); R = L.r; N = L.T(*C, A); GOLD, BLACK = 0xe7b84a, 0x26272f
LF, RF = 2.6, -6.6                                                             # (the street between the stands: their front edges)
P = lambda u, v: L.xz(N, u, v)                                             # (the yard's own frame: u along the hall's wall to the south-east, v towards the hall)
def at(u, v, rel=0): return (*P(u, v), A + rel)                            # (rel: 0 looks at the hall, 180 at the car park, 90 north-west, 270 south-east)
g = lambda T, u, v: L.gy(T, u, v)


# ================================================================ what the stands are built of
def carpet(T, u0, u1, v0, v1, col, h=0.02, step=2.2, part='floor'):
    """Cloth on the slabs, laid over their little falls."""
    n, m = max(1, round((u1 - u0) / step)), max(1, round((v1 - v0) / step)); U, V = lambda i: u0 + (u1 - u0) * i / n, lambda j: v0 + (v1 - v0) * j / m
    for i in range(n):
        for j in range(m): T.face(part, [(U(a), V(b), g(T, U(a), V(b)) + h) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], col(i, j) if callable(col) else col, (0, 0, 1))

def drape(T, u0, u1, v, y0, y1, col, n=6, wave=0.05):
    """A cloth hung in folds: col a colour or a function of the fold's number."""
    for i in range(n):
        a, b = (u0 + (u1 - u0) * (i + e) / n for e in (0, 1)); c = col(i) if callable(col) else col; T.face('sheet', [(a, v + wave * (i % 2), y0), (b, v + wave * ((i + 1) % 2), y0), (b, v + wave * ((i + 1) % 2), y1), (a, v + wave * (i % 2), y1)], dim(c, 1.04 if i % 2 else 0.9), (0, 1, 0))

def frame(T, us, v, h, w=0.26, col=0xc3c7cd, arms=0.0):
    """A stand's back: girders on plates at each u of us, one across their heads, arms that reach out over the cars at both ends."""
    y = max(g(T, u, v) for u in us); hold(0.6)
    for u in us: L.truss(T, (u, v, g(T, u, v)), (u, v, y + h), w, col, 1.0); T.box('metal', u - 0.35, u + 0.35, v - 0.3, v + 0.3, g(T, u, v) - 0.05, g(T, u, v) + 0.03, STEEL, 'b'); L.post(T, u, v, 0.24, h)
    L.truss(T, (us[0] - w / 2, v, y + h + w / 2), (us[-1] + w / 2, v, y + h + w / 2), w, col, 1.0)
    if arms: [L.truss(T, (u, v, y + h + w / 2), (u, v + arms, y + h + w / 2), w * 0.8, col, 1.1) for u in (us[0], us[-1])]
    hold(1.0); return y

def spot(T, u, v, y, to, col=WARM, k=0.3, r=1.9):
    """A stage lamp under a girder, its light on the floor at `to`."""
    F = T.small(); hold(0.4); l = math.hypot(to[0] - u, to[1] - v) or 1; e = ((to[0] - u) / l * 0.2, (to[1] - v) / l * 0.2); F.bar('metal', (u, v, y), (u + e[0], v + e[1], y - 0.26), 0.2, 0.2, BLACK, 'z'); hold(0.15)
    q = (u + e[0], v + e[1], y - 0.262); F.box('lamp', q[0] - 0.085, q[0] + 0.085, q[1] - 0.085, q[1] + 0.085, q[2] - 0.03, q[2], col, 't', True); hold(1.0); L.pool(*L.xz(T, *to), r, col, k)

def disc(u, v, r=2.65, neon=CYAN, col=0x34353f):
    """A turning stage a hand high, a ring of light round its foot: the car on it stands 0.22 up."""
    x, z = P(u, v); T = L.T(x, z, A); y = g(T, 0, 0); hold(0.6); T.lathe('metal', 0, 0, [(r, y - 0.12), (r, y + 0.17), (r - 0.05, y + 0.21)], col, 26); F = T.small()
    for i in range(13): a = 2 * math.pi * i / 13; F.bar('metal', (0.5 * math.cos(a), 0.5 * math.sin(a), y + 0.208), ((r - 0.12) * math.cos(a), (r - 0.12) * math.sin(a), y + 0.208), 0.03, 0.01, 0x8f94a0, 'az')
    L.tube(T, [((r + 0.03) * math.cos(2 * math.pi * i / 26), (r + 0.03) * math.sin(2 * math.pi * i / 26), y + 0.09) for i in range(27)], neon, 0.025); hold(1.0); L.pool(x, z, r * 1.5, neon, 0.34, 20)

def mirrors(x, z, deg, r=1.12):
    """Mirrors laid at a car's sills, a little tipped, so that one sees what is polished down there."""
    T = L.T(x, z, deg); F = T.small(); hold(0.4)
    for s in (-1, 1):
        for v in (-0.62, 0.62):
            q = g(T, s * r, v) + 0.035; a, b, c, d = s * r, s * (r + 0.5), v - 0.5, v + 0.5; F.face('metal', [(a, c, q + 0.075), (a, d, q + 0.075), (b, d, q), (b, c, q)], 0xd9dce2, (s * 0.16, 0, 1)); m = 0.04
            F.face('paint', [(a + s * m, c + m, q + 0.079), (a + s * m, d - m, q + 0.079), (b - s * m, d - m, q + 0.01), (b - s * m, c + m, q + 0.01)], lambda u, v, e: mixed(0x39364a, 0xf0dfea, max(0, min(1, (e - q) * 9 + 0.1))), (s * 0.16, 0, 1))
            F.face('metal', [(a, c, q - 0.03), (a, c, q + 0.075), (b, c, q), (b, c, q - 0.03)], 0x8f94a0, (0, -1, 0)); F.face('metal', [(a, d, q - 0.03), (a, d, q + 0.075), (b, d, q), (b, d, q - 0.03)], 0x8f94a0, (0, 1, 0))
    hold(1.0)

def rope(pts, col=0xa8324f):
    """Chrome posts with a velvet rope from one to the next."""
    hold(0.5)
    for a in pts: T = L.T(*P(*a), A).small(); y = g(T, 0, 0); T.lathe('metal', 0, 0, [(0.16, y), (0.15, y + 0.03), (0.022, y + 0.05), (0.022, y + 0.9), (0.045, y + 0.93), (0.02, y + 0.99)], 0xe3e5ea, 6)
    for a, b in zip(pts, pts[1:]): L.f.tube('paint', [(*L.S.uv(P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)), M.ground(*P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) + 0.9 - 0.9 * t * (1 - t)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)], 0.02, col, 4)
    hold(1.0)

def ring(T, u, v, y, r, n=22, a0=0.0, a1=2 * math.pi): return [(u + r * math.cos(a0 + (a1 - a0) * i / n), v, y + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def plate(T, part, pts, v, col, lit=False): T.face(part, [(u, v, y) for u, y in pts], col, (0, 1, 0), lit)
def round_(T, part, u, v, y, r, col, n=22, lit=False): plate(T, part, [p[::2] for p in ring(T, u, v, y, r, n)[:-1]], v, col, lit)
def card(u, v, rel, no, word='FINAALI', col=0x2f3340):
    """A finalist's number on a stand before its nose."""
    T = L.T(*at(u, v, rel)); F = T.small(); y = g(T, 0, 0); hold(0.5); F.bar('metal', (0, -0.1, y), (0, -0.02, y + 0.66), 0.03, 0.03, STEEL, 'az'); F.box('metal', -0.16, 0.16, -0.22, 0.05, y, y + 0.02, STEEL, 'b'); F.box('paint', -0.26, 0.26, -0.02, 0.0, y + 0.62, y + 1.02, col, ''); L.word(F, 0, 0.004, y + 0.74, no, 0.22, WHITE, keep=0.4); L.word(F, 0, 0.004, y + 0.655, word, 0.055, 0xf3c0d6, keep=0.4); hold(1.0)


# ================================================================ the way in: a portal of girders that wears a rear wing eleven metres wide
T = L.T(*at(-2.0, -20.4, 180)); y = max(g(T, s, 0) for s in (-5.6, 5.6)); F = T.small(); HB = 5.5; hold(0.55)
for s in (-1, 1):
    q = g(T, s * HB, 0); L.truss(T, (s * HB, 0, q), (s * HB, 0, y + 6.2), 0.5, 0xd3d6dc, 0.9); T.box('metal', s * HB - 0.7, s * HB + 0.7, -0.7, 0.7, q - 0.25, q + 0.05, 0x8f94a0, 'b'); L.post(T, s * HB, 0, 0.5, 6)
    for e in (-1, 1): T.box('concrete', s * HB - 0.45, s * HB + 0.45, e * 0.85 - 0.2, e * 0.85 + 0.2, q - 0.2, q + 0.42, 0xaaa69e); F.bar('metal', (s * HB, e * 0.85, q + 0.4), (s * HB, e * 0.2, y + 2.4), 0.05, 0.05, 0xb9bdc3, 'az')
L.truss(T, (-HB, 0, y + 6.0), (HB, 0, y + 6.0), 0.5, 0xd3d6dc, 0.9)
T.box('metal', -4.9, 4.9, -0.16, 0.16, y + 4.25, y + 5.75, 0x2b2540, ''); hold(1.0)                                                         # (the board under the beam, its word to both sides)
for s in (0, 180):
    B = L.T(*at(-2.0, -20.4, 180 + s)); L.neon(B, 0, 0.17, y + 4.5, 'TALLIFINAALI', 1.02, PINK, r=0.032, solid=0xf4e3ee); L.tube(B, [(-4.75, 0.2, y + 4.34), (4.75, 0.2, y + 4.34)], CYAN, 0.022); L.tube(B, [(-4.75, 0.2, y + 5.66), (4.75, 0.2, y + 5.66)], CYAN, 0.022)
hold(0.6); n = 8; mid = L.S.uv(P(-2.0, -20.4)); far = lambda u, v: min(1, math.hypot(u - mid[0], v - mid[1]) / 6.4)       # (the wing: pearl in its middle, pink and violet to its ends)
up = [(-0.95, 0.0), (-0.8, 0.12), (-0.4, 0.16), (0.1, 0.2), (0.6, 0.36), (0.95, 0.62)]; lo = [(-0.95, 0.0), (-0.7, -0.1), (-0.2, -0.09), (0.3, 0.02), (0.7, 0.26), (0.95, 0.62)]
for i in range(n):
    a, b = -6.3 + 12.6 * i / n, -6.3 + 12.6 * (i + 1) / n
    for S_, o in ((up, 1), (lo, -1)):
        for (p, q), (r, s) in zip(S_, S_[1:]): T.face('paint', [(a, -p, y + 7.45 + q), (b, -p, y + 7.45 + q), (b, -r, y + 7.45 + s), (a, -r, y + 7.45 + s)], (lambda u, v, e: mixed(0xf6eef4, 0xf2a3c4, far(u, v) ** 1.6)) if o > 0 else (lambda u, v, e: mixed(0xf6dcec, 0xb584dc, far(u, v))), (0, 0.3 * o, o))
for s in (-1, 1):                                                                       # (its end plates, and two swan necks that hold it from above)
    E = [(-1.15, -0.45), (1.15, -0.3), (1.25, 0.85), (0.7, 0.95), (-1.05, 0.35)]
    for e in (0, 0.07): T.face('paint', [(s * (6.3 + e), -p, y + 7.45 + q) for p, q in E], 0x6a3f9a, (s if e else -s, 0, 0))
    for (p, q), (r, t) in zip(E, E[1:] + E[:1]): F.face('paint', [(s * 6.3, -p, y + 7.45 + q), (s * 6.37, -p, y + 7.45 + q), (s * 6.37, -r, y + 7.45 + t), (s * 6.3, -r, y + 7.45 + t)], 0xf4e3ee, (0, -(p + r), q + t - 0.4))
    neck = [(0.25, -1.3), (1.2, -0.7), (1.35, 0.3), (0.95, 0.82), (0.3, 0.72), (0.1, 0.24)]; [T.bar('metal', (s * 2.3, p, y + 7.45 + q), (s * 2.3, r, y + 7.45 + t), 0.1, 0.24, 0x3a3c48, 'az') for (p, q), (r, t) in zip(neck, neck[1:])]; F.box('metal', s * 2.3 - 0.2, s * 2.3 + 0.2, -0.2, 0.4, y + 6.22, y + 6.3, STEEL, '')
L.tube(T, [(-6.3, 1.0, y + 7.42), (6.3, 1.0, y + 7.42)], CYAN, 0.035); L.tube(T, [(-6.3, -0.98, y + 8.1), (6.3, -0.98, y + 8.1)], PINK, 0.03); hold(1.0)
L.pool(*P(-2, -20.6), 3.9, PINK, 0.4, 24, 1.7, A); L.pool(*P(-2, -17.6), 3.6, CYAN, 0.26, 20, 1.7, A)
for u, c in ((-14.0, (PINK, WHITE, VIOLET)), (-10.4, (CYAN, WHITE, PINK)), (10.6, (PINK, WHITE, VIOLET)), (14.0, (CYAN, WHITE, PINK)), (17.4, (AMBER, WHITE, CYAN))): L.flags(*P(u, -21.2), 6.6, c, wind=0.75, w=0.85, long=2.7)

# ---- the ticket hut and its queue beside the portal
T = L.T(*at(6.9, -18.9, 180)); y = max(g(T, a, b) for a in (-0.9, 0.9) for b in (-0.7, 0.7)); F = T.small(); hold(0.6); T.box('concrete', -0.95, 0.95, -0.75, 0.75, y - 0.3, y + 0.08, 0xa8a39c, 'b'); T.box('paint', -0.9, 0.9, -0.7, 0.7, y + 0.08, y + 2.35, 0x9fd3cc, 'bs'); T.box('paint', -0.9, 0.9, 0.68, 0.7, y + 0.08, y + 1.05, 0x9fd3cc, 'bn'); T.box('paint', -0.9, 0.9, 0.68, 0.7, y + 1.95, y + 2.35, 0x9fd3cc, 'n')
for s in (-1, 1): T.box('paint', s * 0.9, s * 0.68, 0.68, 0.7, y + 1.05, y + 1.95, 0x9fd3cc, 'bn')
T.box('metal', -0.8, 0.8, 0.5, 0.98, y + 1.0, y + 1.05, STEEL, ''); T.box('paint', -1.05, 1.05, -0.85, 1.0, y + 2.35, y + 2.47, 0xf1e6cf, ''); hold(0.2); T.face('lamp', [(-0.89, 0.1, y + 0.7), (0.89, 0.1, y + 0.7), (0.89, 0.1, y + 2.3), (-0.89, 0.1, y + 2.3)], 0xffd9a0, (0, 1, 0), True); hold(1.0)
L.word(T, 0, 0.9, y + 2.55, 'LIPUT', 0.42, 0xfff0cf, 'lamp', lit=True, keep=0.15); F.bar('metal', (-0.8, 0.87, y + 2.52), (0.8, 0.87, y + 2.52), 0.05, 0.05, DARK); F.box('paint', -0.5, -0.2, 0.55, 0.8, y + 1.05, y + 1.17, 0x5a5d68, 'b'); F.lathe('paint', 0.4, 0.8, [(0.05, y + 1.05), (0.045, y + 1.16)], 0xd97a9c, 7)
L.solid(T, -0.95, 0.95, -0.75, 0.9, y + 2.4); L.pool(*L.xz(T, 0, 1.8), 2.2, WARM, 0.3); rope([(5.35, -19.9), (5.35, -21.6), (7.0, -22.4), (8.7, -22.0)]); L.aframe(*at(9.3, -20.0, 165), [('TÄNÄÄN', 0.15, 0xffd2a0), ('KAUDEN', 0.13, 0xf4f0e6), ('VIIMEINEN', 0.105, 0xf4f0e6)])
T = L.T(*at(4.85, -18.6, 180)); F = T.small(); y = g(T, 0, 0); hold(0.5); T.box('metal', -0.62, -0.38, -0.45, 0.35, y, y + 1.0, 0xb9bdc3, 'b'); F.box('lamp', -0.56, -0.44, 0.352, 0.36, y + 0.8, y + 0.88, LIME, '', True); L.solid(T, -0.62, -0.38, -0.45, 0.35, y + 1)      # (the turnstile: three arms on a slanted hub)
for i in range(3): t = 2 * math.pi * i / 3 + 0.5; F.bar('metal', (-0.38, -0.05, y + 0.86), (0.02 + 0.2 * math.cos(t), -0.05 + 0.4 * math.sin(t), y + 0.86 - 0.12 + 0.3 * math.cos(t)), 0.035, 0.035, 0xe3e5ea, 'az')
hold(1.0)

# ================================================================ KIERROSLUKU: red carpet, a chequered hem, and a rev counter as tall as a man
T = L.T(*at(LF, -10.9, 90)); F = T.small(); a, d = 4.2, 7.9; y = frame(T, (-a, -1.5, 1.5, a), -d, 3.3, arms=2.6)
carpet(T, -a - 0.1, a + 0.1, -d + 0.3, -0.55, 0xa8323c); carpet(T, -a - 0.1, a + 0.1, -0.55, 0.0, lambda i, j: (0x2d2e37, 0xf1efe8)[(i + j) % 2], step=0.28); carpet(T, -0.42, 0.42, -d + 0.3, -0.55, 0xf1efe8, 0.03); carpet(T, 0.62, 0.8, -d + 0.3, -0.55, 0xf1efe8, 0.03); hold(0.7)
drape(T, -a, -1.55, -d + 0.05, y + 0.1, y + 3.2, lambda i: 0x33343f if i != 2 else 0xb8323c, 6); drape(T, 1.55, a, -d + 0.05, y + 0.1, y + 3.2, lambda i: 0x33343f if i != 3 else 0xb8323c, 6); T.box('paint', -1.5, 1.5, -d - 0.06, -d + 0.06, y + 0.5, y + 3.25, 0x23242c, '')
q, v0 = y + 1.95, -d + 0.08; hold(0.3); round_(T, 'metal', 0, v0, q, 1.24, 0xd9dce2, 28); round_(T, 'paint', 0, v0 + 0.01, q, 1.16, 0x15161d, 28); hold(0.15)
for i in range(10):                                                                     # (0 at its lower left, 9 at its lower right, red from 7)
    t = math.radians(222 - 264 * i / 9); c, s = math.cos(t), math.sin(t); k = (RED if i > 6 else 0xfff3dd); F.face('lamp', [(1.1 * c + 0.03 * s, v0 + 0.02, q + 1.1 * s - 0.03 * c), (1.1 * c - 0.03 * s, v0 + 0.02, q + 1.1 * s + 0.03 * c), (0.93 * c - 0.03 * s, v0 + 0.02, q + 0.93 * s + 0.03 * c), (0.93 * c + 0.03 * s, v0 + 0.02, q + 0.93 * s - 0.03 * c)], k, (0, 1, 0), True)
    L.word(F, 0.74 * c, v0 + 0.02, q + 0.74 * s - 0.09, str(i), 0.18, k, 'lamp', font='slim', lit=True, keep=0.15)
F.tube('lamp', [(p[0], v0 + 0.03, p[2]) for p in ring(T, 0, 0, q, 1.13, 8, math.radians(222 - 264 * 6.7 / 9), math.radians(-42))], 0.03, RED, 4)
t = math.radians(222 - 264 * 8.1 / 9); c, s = math.cos(t), math.sin(t); F.face('lamp', [(-0.16 * c + 0.035 * s, v0 + 0.035, q - 0.16 * s - 0.035 * c), (-0.16 * c - 0.035 * s, v0 + 0.035, q - 0.16 * s + 0.035 * c), (1.02 * c, v0 + 0.035, q + 1.02 * s)], 0xff5a3c, (0, 1, 0), True); round_(F, 'metal', 0, v0 + 0.045, q, 0.11, 0x3a3c48, 10); L.word(F, 0, v0 + 0.02, q - 0.62, 'x1000', 0.13, 0xfff3dd, 'lamp', lit=True, keep=0.15); hold(1.0)
hold(0.5); T.box('paint', -3.5, 3.5, -d - 0.08, -d + 0.16, y + 3.42, y + 4.42, 0x8c1f2c, ''); T.box('paint', -3.42, 3.42, -d + 0.16, -d + 0.17, y + 3.5, y + 4.34, 0x23242c, ''); hold(1.0); L.word(T, 0, -d + 0.18, y + 3.63, 'KIERROSLUKU', 0.6, 0xfff3ea, 'lamp', 'slant', True, 0.15); L.tube(T, [(-3.42, -d + 0.2, y + 3.44), (3.42, -d + 0.2, y + 3.44)], RED, 0.03); L.pool(*L.xz(T, 0, -d + 1.3), 2.6, RED, 0.22, oval=1.6, deg=A + 90)
L.S.wall(L.xz(T, -a, -d), L.xz(T, a, -d), top=y + 3.2, both=True)
disc(LF + 3.7, -12.9, 2.6, RED); L.car(*at(LF + 3.7, -12.9, 62), 'e36 #e3ab12', 0.22); spot(T, -a, -d + 2.5, y + 3.3, (-2.0, -3.6), WARM, 0.3, 2.2); spot(T, a, -d + 2.5, y + 3.3, (2.3, -3.6), WARM, 0.3, 2.2)
x, z, e = at(LF + 3.6, -8.4, 112); L.car(x, z, e, 'civic #c21a20', neon=RED); mirrors(x, z, e)
# a bucket seat before a television: whoever dared had three laps
B = L.T(*L.xz(T, 0.15, -6.0), A + 90 + 178); F = B.small(); y1 = g(B, 0, 0) + 0.03; hold(0.5); F.box('metal', -0.32, 0.32, -0.5, 1.25, y1 + 0.02, y1 + 0.07, 0x3a3c48, 'b'); F.box('paint', -0.25, 0.25, -0.3, 0.25, y1 + 0.2, y1 + 0.32, 0xb8323c, 'b'); F.face('paint', [(-0.26, -0.28, y1 + 0.3), (0.26, -0.28, y1 + 0.3), (0.21, -0.52, y1 + 1.12), (-0.21, -0.52, y1 + 1.12)], 0xb8323c, (0, 1, 0.3)); F.face('paint', [(-0.26, -0.3, y1 + 0.2), (0.26, -0.3, y1 + 0.2), (0.21, -0.56, y1 + 1.13), (-0.21, -0.56, y1 + 1.13)], BLACK, (0, -1, 0))
[F.bar('paint', (s * 0.27, -0.3, y1 + 0.34), (s * 0.27, 0.24, y1 + 0.36), 0.06, 0.16, BLACK) for s in (-1, 1)]; F.bar('metal', (0, 0.72, y1 + 0.05), (0, 0.62, y1 + 0.68), 0.06, 0.06, 0x3a3c48, 'az'); F.tube('paint', [(0.16 * math.cos(2 * math.pi * i / 10), 0.56 + 0.05 * math.sin(2 * math.pi * i / 10), y1 + 0.72 + 0.16 * math.sin(2 * math.pi * i / 10)) for i in range(11)], 0.018, BLACK, 4)

# ================================================================ SOHVAKERHO: violet, a white sofa, lava lamps, a ball of lightning, and coffee for whoever sits down
T = L.T(*at(LF, -0.9, 90)); F = T.small(); a, d = 4.2, 7.9; y = frame(T, (-a, a), -d, 3.1, col=0xd9cbe6)
carpet(T, -a - 0.1, a + 0.1, -d + 0.2, 0.0, 0x7a58ab); carpet(T, -a - 0.1, a + 0.1, -0.3, 0.0, 0xd9a6cc, 0.03); hold(0.7); drape(T, -a, a, -d + 0.05, y + 0.05, y + 3.05, lambda i: (0x35265a, 0x46316f, 0x5a3c80)[(i * 5) % 3], 14, 0.12)
L.neon(T, 0, -d + 0.22, y + 2.15, 'Sohvakerho', 0.86, 0xffa9d6, 'diner', 0.03, 0.1); L.S.wall(L.xz(T, -a, -d), L.xz(T, a, -d), top=y + 3, both=True)
x, z, e = at(LF + 3.9, 1.0, 116); L.car(x, z, e, 's14 ~5a3f86', neon=VIOLET); mirrors(x, z, e)
B = L.T(*L.xz(T, -1.9, -5.9), A + 90 + 8); y1 = g(B, 0, 0) + 0.03; F = B.small(); hold(0.5); IV = 0xf4efe9
F.face('paint', [(1.75 * math.cos(2 * math.pi * i / 20) * 1.15, 0.9 + 1.25 * math.sin(2 * math.pi * i / 20), y1 + 0.012) for i in range(20)], 0xf0d9e8, (0, 0, 1))       # (a shaggy rug)
B.box('paint', -1.05, 1.05, -0.45, 0.42, y1 + 0.1, y1 + 0.3, IV, 'b'); B.box('paint', -1.05, 1.05, -0.5, -0.24, y1 + 0.1, y1 + 0.86, IV, 'b')
for s in (-1, 1): B.box('paint', s * 1.05, s * 1.27, -0.5, 0.42, y1 + 0.08, y1 + 0.6, dim(IV, 0.97), 'b')
for i in range(3): e0 = -1.03 + i * 0.69; F.box('paint', e0 + 0.015, e0 + 0.665, -0.24, 0.45, y1 + 0.3, y1 + 0.44, dim(IV, 1.02 - 0.02 * i), 'b'); F.face('paint', [(e0 + 0.02, -0.12, y1 + 0.44), (e0 + 0.66, -0.12, y1 + 0.44), (e0 + 0.66, -0.23, y1 + 0.9), (e0 + 0.02, -0.23, y1 + 0.9)], IV, (0, 1, 0.2))
F.box('paint', 0.5, 0.92, -0.12, 0.02, y1 + 0.46, y1 + 0.82, 0xe58fae, ''); F.box('paint', -0.94, -0.56, -0.1, 0.04, y1 + 0.46, y1 + 0.78, 0x8fd3cf, ''); L.solid(B, -1.27, 1.27, -0.5, 0.45, y1 + 0.8)
B.box('glass', -0.55, 0.55, 1.0, 1.55, y1 + 0.36, y1 + 0.39, 0x55506e, ''); [F.lathe('metal', u, v, [(0.025, y1), (0.025, y1 + 0.36)], 0xd6d8dc, 5) for u in (-0.45, 0.45) for v in (1.08, 1.47)]; [F.lathe('paint', u, v, [(0.035, y1 + 0.39), (0.042, y1 + 0.47)], c, 6) for u, v, c in ((-0.3, 1.2, 0xf4f0e6), (0.12, 1.4, 0xf4f0e6), (0.3, 1.15, 0xd97a9c))]
def lava(T, u, v, y, c, c2, h=0.62):
    """A lava lamp: a chrome foot and cap, warm wax rising in coloured oil."""
    F = T.small(); hold(0.3); F.lathe('metal', u, v, [(0.13, y), (0.075, y + h * 0.24), (0.115, y + h * 0.36)], 0xd9dce2, 9, False); hold(0.12); p = [(0.115, 0.36), (0.135, 0.48), (0.12, 0.62), (0.09, 0.78), (0.06, 0.9)]
    for i, ((r, e), (s, f)) in enumerate(zip(p, p[1:])): F.lathe('lamp', u, v, [(r, y + h * e), (s, y + h * f)], mixed(c, c2, i / 3), 9, False)
    for i, (t, e, r) in enumerate(((0.6, 0.5, 0.055), (2.7, 0.64, 0.045), (4.6, 0.74, 0.035), (1.4, 0.8, 0.028))): F.lathe('lamp', u + 0.09 * math.cos(t), v + 0.09 * math.sin(t), [(0.0, y + h * e - r), (r, y + h * e), (0.0, y + h * e + r)], mixed(c2, 0xffffff, 0.3), 6, False)
    hold(0.3); F.lathe('metal', u, v, [(0.062, y + h * 0.9), (0.035, y + h * 1.05)], 0xd9dce2, 9); hold(1.0); L.pool(*L.xz(T, u, v), 1.3, c, 0.3)
for u, c, c2 in ((-1.62, 0xff5f8f, 0xffb24d), (1.62, 0x57d98c, 0xc8f060)): F.lathe('paint', u, -0.05, [(0.2, y1), (0.2, y1 + 0.42)], 0x3b3350, 10); lava(B, u, -0.05, y1 + 0.42, c, c2)
lava(B, 0.02, 1.22, y1 + 0.39, 0x9a6cff, 0xff8fd0, 0.44)
B = L.T(*L.xz(T, 3.55, -6.3), A + 90); y1 = g(B, 0, 0); F = B.small(); hold(0.5); F.lathe('paint', 0, 0, [(0.26, y1), (0.2, y1 + 0.08), (0.17, y1 + 0.95), (0.21, y1 + 1.02)], BLACK, 10); hold(0.1); c = y1 + 1.3      # (the ball of lightning on its pillar)
B.lathe('lamp', 0, 0, [(0.3 * math.cos(t), c + 0.3 * math.sin(t)) for t in (-1.2, -0.7, -0.2, 0.3, 0.8, 1.2, 1.571)], 0x5a2f9a, 14, False); F.lathe('lamp', 0, 0, [(0.0, c - 0.02), (0.07, c + 0.03), (0.0, c + 0.1)], 0xffffff, 6, False)
for i in range(11):
    t, w = i * 2.4, -0.5 + i * 0.17; D = (math.cos(t) * math.cos(w), math.sin(t) * math.cos(w), math.sin(w)); s = (-math.sin(t), math.cos(t)); F.tube('lamp', [((0.3 + 0.012) * (D[0] + s[0] * j * 0.055 * (-1) ** (j + i)), (0.3 + 0.012) * (D[1] + s[1] * j * 0.055 * (-1) ** (j + i)), c + 0.31 * D[2] + 0.055 * (j - 1.5)) for j in range(4)], 0.009, 0xf3c9ff, 4)
hold(1.0); L.post(B, 0, 0, 0.28, 1.5); L.pool(*L.xz(B, 0, 0), 2.6, 0x9a4dff, 0.6)
B = L.T(*L.xz(T, 3.1, -1.05), A + 90); y1 = g(B, 0, 0); F = B.small(); hold(0.6); B.box('paint', -0.85, 0.85, -0.3, 0.3, y1, y1 + 1.0, 0xf0d2a8, 'b'); B.box('wood', -0.92, 0.92, -0.36, 0.38, y1 + 1.0, y1 + 1.05, 0x8d6a4a, ''); L.word(F, 0, 0.306, y1 + 0.42, 'KAHVI', 0.3, 0x7a3d54, font='slant', keep=0.5); L.solid(B, -0.9, 0.9, -0.35, 0.35, y1 + 1.05)
for u, c in ((-0.62, 0xd6d8dc), (-0.36, 0xc05a4c)): F.lathe('metal', u, 0.0, [(0.1, y1 + 1.05), (0.1, y1 + 1.36), (0.05, y1 + 1.4), (0.05, y1 + 1.44)], c, 9); F.bar('paint', (u, 0.05, y1 + 1.4), (u, 0.19, y1 + 1.38), 0.03, 0.03, DARK)
for i in range(3): F.lathe('paint', -0.08 + i * 0.1, -0.1, [(0.036, y1 + 1.05), (0.045, y1 + 1.05 + 0.16 + 0.05 * i)], WHITE, 7)
F.box('metal', 0.26, 0.8, -0.18, 0.18, y1 + 1.05, y1 + 1.065, 0xd6d8dc, 'b'); [F.lathe('paint', 0.35 + (i % 3) * 0.17, -0.08 + (i // 3) * 0.17, [(0.075, y1 + 1.066), (0.07, y1 + 1.1), (0.02, y1 + 1.13)], (0xb9793f, 0xc78a4c)[i % 2], 7) for i in range(5)]; hold(1.0); L.pool(*L.xz(B, 0, 0.9), 1.6, WARM, 0.3)

# ================================================================ RÄLLÄKKÄ: a floor of tear plate, a cutting disc as big as a table that never stops throwing sparks
T = L.T(*at(RF, -10.9, 270)); F = T.small(); a, d = 4.2, 7.9; y = frame(T, (-a, 0.7, a), -d, 3.3, col=0xe08a3c, arms=2.2); hold(0.6)
carpet(T, -a - 0.1, a + 0.1, -d + 0.3, 0.0, lambda i, j: (0x8f949c, 0x9ba0a8, 0x868b94)[(i * 2 + j * 5) % 3], step=1.4, part='metal'); w = 0.03
for i in range(12):                                                                     # (the plate's raised strokes, one way and the other)
    for j in range(11): u, v = -a + 0.2 + i * 0.73, -d + 0.65 + j * 0.7; s = 1 if (i + j) % 2 else -1; h = g(T, u, v) + 0.028; F.face('metal', [(u - 0.13, v - 0.13 * s, h), (u + w, v - w * s, h), (u + 0.13, v + 0.13 * s, h), (u - w, v + w * s, h)], 0xc9cdd4, (0, 0, 1))
n = 17
for i in range(n): u0, u1 = -a - 0.1 + (2 * a + 0.2) * i / n, -a - 0.1 + (2 * a + 0.2) * (i + 1) / n; F.face('paint', [(u0, 0.0, g(T, u0, 0) + 0.035), (u1, 0.0, g(T, u1, 0) + 0.035), (u1 + 0.16, -0.26, g(T, u1, 0) + 0.035), (u0 + 0.16, -0.26, g(T, u0, 0) + 0.035)], (0xf0c23e, 0x2b2c34)[i % 2], (0, 0, 1))
drape(T, 0.85, a - 0.1, -d + 0.05, y + 0.1, y + 3.2, lambda i: 0x3a3c46 if i % 3 else 0xd9823c, 7); T.box('wood', -a + 0.15, 0.55, -d - 0.04, -d + 0.05, y + 0.35, y + 2.75, 0x4d5663, ''); L.S.wall(L.xz(T, -a, -d), L.xz(T, a, -d), top=y + 3.2, both=True)
L.rimwall(T, -1.8, -d + 0.05, y + 0.78, 5, 2); q, c0 = y + 2.45, 2.45                                    # (deep wheels on the wall; the disc over its own corner)
hold(0.4); round_(T, 'metal', c0, -d + 0.36, q, 1.02, 0x6b6d76, 24); round_(T, 'metal', c0, -d + 0.37, q, 0.96, 0x3f414a, 24); round_(T, 'paint', c0, -d + 0.38, q, 0.44, 0xe0622e, 18); round_(T, 'paint', c0, -d + 0.39, q, 0.3, 0xf4ead6, 16); round_(T, 'metal', c0, -d + 0.41, q, 0.13, 0xb9bdc3, 6)
for i in range(16): t = 2 * math.pi * i / 16; F.bar('metal', (c0 + 0.5 * math.cos(t), -d + 0.385, q + 0.5 * math.sin(t)), (c0 + 0.93 * math.cos(t + 0.25), -d + 0.385, q + 0.93 * math.sin(t + 0.25)), 0.02, 0.012, 0x5d5f69, 'az')
F.bar('metal', (c0, -d + 0.14, q), (c0, -d + 0.36, q), 0.14, 0.14, DARK, 'az'); hold(0.1)
for i in range(20):                                                                     # (its sparks: thin bright strokes that leave the rim at a tangent and fall)
    t = -0.35 - 0.05 * i + 0.3 * noise(i, 3); l = 0.6 + 1.7 * noise(i, 7); e = 0.5 * (noise(i, 11) - 0.2); D = (math.sin(t), -math.cos(t)); S0 = (c0 + 1.02 * math.cos(t), q + 1.02 * math.sin(t))
    F.tube('lamp', [(S0[0] + D[0] * l * k, -d + 0.42 + e * k, S0[1] + D[1] * l * k - 0.28 * l * k * k) for k in (0, 0.5, 1)], 0.011, (0xffd98a, 0xffb24d, 0xff8438, 0xfff3d0)[i % 4], 3)
hold(1.0); hold(0.4); T.box('metal', -a, 0.9, -d - 0.1, -d + 0.14, y + 3.4, y + 4.5, 0x2b2c34, ''); hold(0.12); T.face('lamp', [(-a + 0.08, -d + 0.15, y + 3.48), (0.82, -d + 0.15, y + 3.48), (0.82, -d + 0.15, y + 4.42), (-a + 0.08, -d + 0.15, y + 4.42)], 0xf7bd3e, (0, 1, 0), True); hold(1.0); L.word(T, (0.9 - a) / 2, -d + 0.16, y + 3.66, 'RÄLLÄKKÄ', 0.6, 0x23242c, 'paint', 'sans', False, 0.2); L.pool(*L.xz(T, 1.6, -d + 1.2), 2.4, AMBER, 0.36)
x, z, e = at(RF - 4.0, -13.0, 296); L.car(x, z, e, 'sierra #f1f1ec', neon=AMBER); mirrors(x, z, e); x, z, e = at(RF - 3.7, -8.7, 252); L.car(x, z, e, 'rx7 #f2b41c'); spot(T, -a, -d + 2.1, y + 3.3, (-1.9, -3.9), 0xffd0a0, 0.3, 2.2); spot(T, a, -d + 2.1, y + 3.3, (2.4, -3.9), 0xffd0a0, 0.3, 2.2)
L.engine(*L.xz(T, 0.2, -1.2), A + 250, 0xc9ccd2); B = L.T(*L.xz(T, 0.2, -6.7), A + 270); L.cabinet(B, 0.1, 0, g(B, 0, 0) + 0.02, 0xe0622e); L.turbo(B.small(), -0.05, 0.0, g(B, 0, 0) + 1.0); L.solid(B, -0.3, 0.5, -0.25, 0.25, g(B, 0, 0) + 1.0)
B = L.T(*L.xz(T, 3.75, -6.6), A + 270); hold(0.5); [(B.lathe('paint', u, 0, [(0.12, g(B, u, 0)), (0.12, g(B, u, 0) + 1.15), (0.05, g(B, u, 0) + 1.3), (0.05, g(B, u, 0) + 1.4)], c, 9), L.post(B, u, 0, 0.14, 1.4)) for u, c in ((-0.15, 0x6f8f72), (0.14, 0x8f94a0))]; hold(1.0)

# ================================================================ the loudest boot of the year: a hatchback whose back is a wall of loudspeakers, and the board that measured it
x, z, e = at(RF - 3.4, -1.1, 86); L.car(x, z, e, 'civic #f2b90f', neon=0x4d7dff); T = L.T(x, z, e + 180); F = T.small(); y = M.ground(x, z); YEL = 0xf2b90f      # (this frame looks out of the boot; the car's own back is at v 1.6 to 1.9)
hold(0.35); T.box('paint', -0.66, 0.66, 1.0, 1.95, y + 0.6, y + 1.2, 0x23242e, 'b')
for u, h, r in ((-0.44, 0.78, 0.155), (0.44, 0.78, 0.155), (0.0, 0.83, 0.215), (-0.45, 1.06, 0.085), (0.45, 1.06, 0.085), (-0.25, 1.09, 0.06), (0.25, 1.09, 0.06)):
    round_(F, 'metal', u, 1.955, y + h, r, 0xb9c4dc, 14); round_(F, 'paint', u, 1.96, y + h, r * 0.86, 0x2c2e3a, 14); round_(F, 'metal', u, 1.965, y + h, r * 0.42, 0xd9dce6, 10); hold(0.1)
    if r > 0.1: F.tube('lamp', ring(F, u, 1.97, y + h, r * 1.06, 14), 0.009, 0x7da6ff, 3)
    hold(0.35)
hold(0.1); F.box('lamp', -0.64, 0.64, 1.94, 1.96, y + 1.17, y + 1.19, 0x7da6ff, '', True); F.box('lamp', -0.64, 0.64, 1.94, 1.96, y + 0.605, y + 0.625, 0x7da6ff, '', True); hold(0.5)
hatch = lambda s, t, e=0.0: (s, 1.22 + 0.86 * t - e * 0.35, y + 1.27 + 0.34 * t + e * 0.93)                 # (its tailgate up, glass and all, on two struts)
T.face('paint', [hatch(-0.6, 0), hatch(0.6, 0), hatch(0.66, 1), hatch(-0.66, 1)], YEL, (0, -0.35, -1)); T.face('paint', [hatch(-0.6, 0, 0.05), hatch(0.6, 0, 0.05), hatch(0.66, 1, 0.05), hatch(-0.66, 1, 0.05)], YEL, (0, -0.3, 1)); F.face('glass', [hatch(-0.5, 0.06, 0.06), hatch(0.5, 0.06, 0.06), hatch(0.54, 0.62, 0.06), hatch(-0.54, 0.62, 0.06)], 0x2d3444, (0, -0.3, 1)); F.face('glass', [hatch(-0.5, 0.06, -0.01), hatch(0.5, 0.06, -0.01), hatch(0.54, 0.62, -0.01), hatch(-0.54, 0.62, -0.01)], 0x2d3444, (0, 0.3, -1))
T.box('paint', -0.66, 0.66, 2.07, 2.11, y + 1.5, y + 1.66, YEL, ''); [F.bar('metal', (s * 0.62, 1.75, y + 1.1), (s * 0.6, 1.8, y + 1.5), 0.02, 0.02, 0x8f94a0, 'az') for s in (-1, 1)]; hold(1.0); L.pool(*L.xz(T, 0, 3.0), 2.4, 0x4d7dff, 0.7)
for u in (-1.75, 1.75): L.speakers(*L.xz(T, u, 0.9), e + 180, 2, 0x34364a)
hold(0.5); q = g(T, 0, -2.75)
for s in (-1, 1): T.bar('metal', (s * 1.75, -2.75, q - 0.1), (s * 1.75, -2.75, q + 4.1), 0.12, 0.12, 0x8f94a0, 'bz'); T.box('concrete', s * 1.75 - 0.35, s * 1.75 + 0.35, -3.1, -2.4, q - 0.15, q + 0.3, 0xaaa69e, 'b'); L.post(T, s * 1.75, -2.75, 0.3, 4)
T.box('metal', -1.95, 1.95, -2.85, -2.66, q + 2.45, q + 4.15, 0x1f2130, ''); hold(1.0); L.word(T, -0.1, -2.65, q + 2.78, '151,3', 0.86, 0xa9d2ff, 'lamp', 'slim', True, 0.15); L.word(T, 1.42, -2.65, q + 2.8, 'dB', 0.34, 0xa9d2ff, 'lamp', 'slim', True, 0.15); L.word(T, 0, -2.65, q + 3.79, 'KOVIN KONTTI', 0.23, 0xffb27a, 'lamp', 'sans', True, 0.15); hold(0.12)
for i in range(16): F.box('lamp', -1.72 + i * 0.216, -1.56 + i * 0.216, -2.66, -2.65, q + 2.55, q + 2.55 + 0.05 + 0.008 * i, mixed(LIME, RED, max(0, (i - 5) / 9)) if i < 15 else 0x4a3040, '', True)
hold(1.0); F = L.T(*L.xz(T, 0.55, 3.1), e).small(); q = g(F, 0, 0); F.lathe('metal', 0, 0, [(0.17, q), (0.16, q + 0.03), (0.015, q + 0.05), (0.015, q + 1.0)], 0x3a3c48, 7); F.bar('metal', (0, 0, q + 1.0), (0, 0.22, q + 0.98), 0.03, 0.03, STEEL)      # (the measuring microphone)
rope([(RF + 0.1, -3.7), (RF + 0.7, -1.4), (RF + 0.3, 1.0)], 0x3f63b8)

# ================================================================ the street's end: the winner on its disc, the steps, the cups, a car drawn in light as long as a bus is high
T = L.T(*at(0.3, 21.6, 180)); F = T.small(); y = frame(T, (-8.6, -2.9, 2.9, 8.6), 0, 4.3, 0.34); hold(0.7); drape(T, -8.4, 8.4, 0.22, y + 0.15, y + 4.2, lambda i: mixed(0x3d2f63, 0x9a4f86, abs(i - 11.5) / 12), 24, 0.08); L.S.wall(L.xz(T, -8.6, 0), L.xz(T, 8.6, 0), top=y + 4, both=True); hold(1.0)
l = 7.2; c, q = 3.2, y + 0.75; e = l * 0.36; L.neoncar(T, c, 0.42, q, l, CYAN, 'hatch', PINK); K = lambda s, t: (c + (s - 0.5) * l, 0.42, q + t * e); L.tube(T, [K(0.86, 0.9), K(0.89, 1.16)], PINK); L.tube(T, [K(0.93, 0.78), K(0.96, 1.16)], PINK); L.tube(T, [K(0.8, 1.13), K(1.06, 1.2)], PINK, 0.03); L.tube(T, [K(0.42, 0.62), K(0.45, 0.8), K(0.62, 0.81), K(0.62, 0.6), K(0.42, 0.62)], CYAN, 0.013); L.tube(T, [K(0.65, 0.6), K(0.65, 0.81), K(0.84, 0.81), K(0.9, 0.62), K(0.65, 0.6)], CYAN, 0.013); L.halo(T, c, 0.36, q + e * 0.5, 4.6, 2.0, CYAN, 0.16)
L.word(T, -4.7, 0.34, y + 3.05, 'KAUDEN', 0.62, 0xffdf9a, 'lamp', 'slant', True, 0.15); L.word(T, -4.7, 0.34, y + 2.2, 'PARAS', 0.62, 0xffdf9a, 'lamp', 'slant', True, 0.15); L.halo(T, -4.7, 0.3, y + 2.95, 2.8, 1.3, AMBER, 0.2)
disc(-4.4, 16.3, 2.75, PINK); L.car(*at(-4.4, 16.3, 236), 'supra #d4500f', 0.22); [spot(T, s, 0.3, y + 4.3, (4.7 + 0.6 * s, 5.3), WARM, 0.22, 2.0) for s in (3.4, 6.2)]; [spot(T, s, 0.3, y + 4.3, (-4.4, 2.6), AMBER, 0.24, 2.2) for s in (-6.0, -3.2)]
B = L.T(*at(4.6, 18.7, 180)); F = B.small(); y1 = max(g(B, u, v) for u in (-2, 2) for v in (-0.6, 0.6))
def cup(u, h, s, c):
    """A cup on its black foot, two ears."""
    hold(0.25); F.box('paint', u - 0.11 * s, u + 0.11 * s, -0.11 * s, 0.11 * s, h, h + 0.1 * s, BLACK, 'b'); F.lathe('metal', u, 0, [(0.08 * s, h + 0.1 * s), (0.025 * s, h + 0.17 * s), (0.025 * s, h + 0.26 * s), (0.1 * s, h + 0.34 * s), (0.16 * s, h + 0.52 * s), (0.17 * s, h + 0.7 * s)], c, 11); [F.tube('metal', [(u + e * 0.15 * s, 0, h + 0.64 * s), (u + e * 0.26 * s, 0, h + 0.62 * s), (u + e * 0.24 * s, 0, h + 0.46 * s), (u + e * 0.13 * s, 0, h + 0.42 * s)], 0.016 * s, c, 5) for e in (-1, 1)]; hold(1.0)
for u, h, no, c, s, k in ((0.0, 0.8, '1', GOLD, 1.25, 0xe58fae), (-1.35, 0.55, '2', 0xd9dce2, 1.0, 0x9fd3cc), (1.35, 0.36, '3', 0xc58a5a, 0.9, 0xc3b0e0)):
    hold(0.55); B.box('paint', u - 0.67, u + 0.67, -0.6, 0.6, y1 - 0.25, y1 + h - 0.04, k, 'bt'); B.box('paint', u - 0.67, u + 0.67, -0.62, 0.62, y1 + h - 0.04, y1 + h, 0xf6f1ea, 'b'); hold(1.0); L.word(F, u, 0.606, y1 + h / 2 - 0.15 * min(1, h / 0.5), no, 0.3 * min(1, h / 0.5), 0x3b2f55, keep=0.6); L.solid(B, u - 0.67, u + 0.67, -0.6, 0.6, y1 + h); cup(u, y1 + h, s, c)
carpet(L.T(*at(4.6, 21.0, 180)), -4.2, 4.2, 1.2, 6.3, 0xb05a92); hold(0.4)
for i in range(110):                                                                    # (what the paper cannon left)
    a, r = R.uniform(0, 6.283), 5.2 * math.sqrt(R.random()); u, v = 2.2 + r * 1.25 * math.cos(a), 14.6 + r * 0.72 * math.sin(a); t = R.uniform(0, 3.1); c, s = 0.045 * math.cos(t), 0.045 * math.sin(t)
    if math.hypot(u + 4.4, v - 16.3) < 2.9: continue
    x, z = P(u, v); U = L.S.uv((x, z)); h = M.ground(x, z) + 0.04; L.f.face('paint', [(U[0] + c, U[1] + s, h), (U[0] - s * 0.6, U[1] + c * 0.6, h + 0.012), (U[0] - c, U[1] - s, h), (U[0] + s * 0.6, U[1] - c * 0.6, h)], (PINK, CYAN, GOLD, WHITE, VIOLET)[i % 5], (0, 0, 1))
hold(1.0); rope([(8.3, 16.4), (6.6, 14.6), (3.4, 14.1), (0.4, 14.6)])

# ---- the judges: how low is low, measured against a yellow rule on a level white plate
T = L.T(*at(11.6, 17.9, 170)); F = T.small(); y = g(T, 0, 0); hold(0.55); T.box('sheet', -1.35, 1.35, -0.38, 0.38, y + 0.05, y + 0.75, 0xc9578c, 'b'); L.word(F, 0, 0.386, y + 0.27, 'TUOMARIT', 0.27, WHITE, font='slant', keep=0.5); L.solid(T, -1.35, 1.35, -0.38, 0.38, y + 0.75); t = y + 0.75
for i in range(3): u = -0.85 + i * 0.85; F.face('paint', [(u - 0.16, -0.12, t + 0.004), (u + 0.12, -0.16, t + 0.004), (u + 0.16, 0.2, t + 0.004), (u - 0.12, 0.24, t + 0.004)], WHITE, (0, 0, 1)); F.bar('paint', (u + 0.2, 0.05, t + 0.012), (u + 0.24, 0.19, t + 0.012), 0.014, 0.014, (0x3f6f9a, RED, 0x3f6f9a)[i]); L.chair(*L.xz(T, u, -0.75), A + 170 + 12 * (i - 1), (0x5f9ea8, 0xc97a8a, 0xd9a24a)[i])
F.lathe('metal', 1.12, 0.0, [(0.08, t), (0.08, t + 0.27), (0.04, t + 0.3)], 0xc05a4c, 8); [F.lathe('paint', u, v, [(0.033, t), (0.04, t + 0.09)], WHITE, 6) for u, v in ((-0.5, -0.2), (0.36, 0.1), (0.95, 0.2))]; hold(1.0)
B = L.T(*at(16.4, 17.6, 180)); y = max(g(B, u, v) for u in (-1.1, 1.1) for v in (-2.4, 2.4)); hold(0.6); B.box('paint', -1.25, 1.25, -2.6, 2.6, y - 0.25, y + 0.07, 0xf1efe8, 'b'); F = B.small()
for i in range(1, 10): F.box('paint', -1.25, 1.25, -2.6 + 0.52 * i - 0.008, -2.6 + 0.52 * i + 0.008, y + 0.07, y + 0.074, 0x9aa1b4, 'bnswe')
x, z = L.xz(B, 0, 0); L.car(x, z, A + 180, 'r32 ~3a3e44', round(y + 0.07 - M.ground(x, z), 2)); u, v = 1.42, 1.32; q = g(B, u, v); F.box('metal', u - 0.12, u + 0.16, v - 0.12, v + 0.12, q, q + 0.04, STEEL, 'b'); B.box('paint', u - 0.02, u + 0.02, v - 0.045, v + 0.045, q + 0.04, q + 1.15, 0xf0c23e, 'b')
for i in range(10): F.box('paint', u - 0.024, u + 0.024, v - 0.05, v + (0.05 if i % 5 == 0 else 0.0), q + 0.1 + i * 0.1, q + 0.115 + i * 0.1, 0x2b2c34, 'bt')
F.bar('metal', (u, v, q + 0.62), (u - 0.55, v, q + 0.62), 0.02, 0.03, RED); hold(1.0); L.pool(x, z, 3.0, COOL, 0.3, oval=1.4, deg=A + 90); card(18.2, 14.4, 190, '7')
x, z, e = at(21.2, 17.0, 160); L.car(x, z, e, 'rx7 #5c0815', neon=PINK); mirrors(x, z, e); card(20.6, 13.9, 170, '21'); rope([(13.6, 14.4), (15.2, 13.7), (17.4, 13.5)])

# ================================================================ the drift team's corner on the outer lane: they came with their own tyres and leave without them
x, z, e = at(21.8, -12.6, 90); L.tent(x, z, e, 4.7, 6.2, 0x2f3a58, 0xf2a03c, name='SIVU', floor=0x3f4560); L.car(*at(22.1, -12.6, 90), 's14d white'); L.car(*at(21.9, -6.6, 116), 'rx7d #7fd6c6')
for u, v, n in ((24.7, -8.9, 5), (24.8, -8.2, 4), (24.1, -8.5, 3)): L.tyres(*P(u, v), n)
L.cans(*at(19.4, -9.2, 60), 3); L.jack(*at(19.4, -4.6, 200)); L.rims(*P(25.4, -3.6), A, 4, 0xe7c25a); L.chair(*at(24.6, -3.0, 120), 0x5f9ea8); L.chair(*at(24.9, -1.9, 95), 0xd9a24a); L.cooler(*at(25.6, -2.5, 80), 0xf2a03c); L.flags(*P(18.6, -16.2), 5.6, (0xf2a03c, 0x2f3a58, 0xf2a03c), wind=0.75); L.flood(*at(25.9, 2.6, 96), 9.0, 2, COOL, throw=9, k=0.05)

# ---- the row that found no room indoors, along the yard's far side
for u, v, r, c, n in ((-28.0, -12.6, 268, 'golf2 #b01217', None), (-28.3, -9.4, 273, 'e36 #5a2f94', VIOLET), (-28.2, 0.4, 272, 'supra #efeeea', None), (-27.6, 3.9, 262, 'r32 #8e1014', None)): L.car(*at(u, v, r), c, neon=n)
L.chair(*at(-26.9, -2.6, 300), 0xc97a8a); L.chair(*at(-27.6, -3.6, 280), 0x5f9ea8); L.cooler(*at(-28.4, -2.9, 10), 0xd97a9c); L.boombox(*at(-28.4, -2.9, 285), M.ground(*P(-28.4, -2.9)) + 0.39); L.flood(*at(-32.6, -2.6, 285), 9.0, 2, 0xffe3c0, throw=8, k=0.05); L.rubbish(*P(LF + 0.5, 4.6)); L.rubbish(*P(RF - 0.7, -6.3), 0x8f94a0)

# ---- over the street, from the portal to the last wall: two strings of bulbs that cross each other
hold(0.6); PL = [P(LF + 0.35, -5.9), P(RF - 0.35, -5.9), P(LF + 0.35, 4.0), P(RF - 0.35, 4.0)]; hold(1.0)
for q in ([(*P(-7.5, -20.4), 5.9), (*PL[0], 5.0), (*PL[3], 5.0), (*P(8.9, 21.4), 4.5)], [(*P(3.5, -20.4), 5.9), (*PL[1], 5.0), (*PL[2], 5.0), (*P(-8.3, 21.4), 4.5)]): L.lights(q, 5.0, 0.6, (1, 2), 1.05, (WARM, 0xffb9c9, WARM, 0xbfe6ff), 0.02)

# ---- behind the stands and beside the winner: the boxes it all came in, and the camera that waits for its turn
def case(u, v, rel, w=1.1, d=0.6, h=0.75, col=0x33343f, y0=0.0):
    """A flight case on castors, its edges in bright metal."""
    T = L.T(*at(u, v, rel)); F = T.small(); y = g(T, 0, 0) + 0.1 + y0; hold(0.55); T.box('paint', -w / 2, w / 2, -d / 2, d / 2, y, y + h, col, 'b')
    for q in (y, y + h * 0.66, y + h - 0.03): F.box('metal', -w / 2 - 0.012, w / 2 + 0.012, -d / 2 - 0.012, d / 2 + 0.012, q, q + 0.04, 0xc6cad1, 'b')
    for s in (-1, 1): F.box('metal', s * w / 2 - 0.03, s * w / 2 + 0.03, d / 2, d / 2 + 0.014, y, y + h, 0xc6cad1, 'b'); y0 or [F.box('metal', s * (w / 2 - 0.12) - 0.03, s * (w / 2 - 0.12) + 0.03, e * (d / 2 - 0.1) - 0.05, e * (d / 2 - 0.1) + 0.05, y - 0.1, y, DARK, 't') for e in (-1, 1)]
    hold(1.0); y0 or L.solid(T, -w / 2, w / 2, -d / 2, d / 2, y + h)
for q in ((11.3, -13.4, 268), (11.4, -11.9, 274, 1.3, 0.7, 0.9), (11.4, -11.95, 262, 0.9, 0.5, 0.5, 0x6a3f9a, 0.9), (11.5, -2.6, 266, 1.0, 0.6, 0.7, 0x4a3a6b), (11.3, 1.2, 277), (-15.4, -9.6, 91, 1.4, 0.7, 0.9), (-15.5, -12.3, 86)): case(*q)
T = L.T(*at(-8.2, 12.2, 325)); F = T.small(); y = g(T, 0, 0); hold(0.5); [F.bar('metal', (0.42 * math.cos(t), 0.42 * math.sin(t), y), (0, 0, y + 1.15), 0.03, 0.03, 0x3a3c48, 'az') for t in (0.5, 2.6, 4.7)]; F.bar('metal', (0, 0, y + 1.1), (0, 0, y + 1.42), 0.04, 0.04, 0x3a3c48, 'az'); F.box('paint', -0.09, 0.09, -0.07, 0.05, y + 1.42, y + 1.55, BLACK, ''); F.bar('paint', (0, 0.05, y + 1.48), (0, 0.2, y + 1.48), 0.085, 0.085, 0x3a3c48)
T = L.T(*at(-9.9, 13.6, 300)); F = T.small(); y = g(T, 0, 0); [F.bar('metal', (0.5 * math.cos(t), 0.5 * math.sin(t), y), (0, 0, y + 0.6), 0.025, 0.025, DARK, 'az') for t in (0.2, 2.3, 4.4)]; F.bar('metal', (0, -0.05, y + 0.55), (0, -0.05, y + 2.14), 0.035, 0.035, DARK, 'az'); hold(0.15); T.face('lamp', [(-0.55, 0.12, y + 1.85), (0.55, 0.12, y + 1.85), (0.55, -0.12, y + 2.6), (-0.55, -0.12, y + 2.6)], 0xfff2dc, (0, 1, 0.3), True); hold(0.5); T.face('paint', [(-0.57, 0.1, y + 1.83), (0.57, 0.1, y + 1.83), (0.2, -0.32, y + 2.12), (-0.2, -0.32, y + 2.12)], BLACK, (0, -0.4, -1)); T.face('paint', [(-0.57, -0.14, y + 2.62), (0.57, -0.14, y + 2.62), (0.2, -0.32, y + 2.36), (-0.2, -0.32, y + 2.36)], BLACK, (0, -0.4, 1)); [T.face('paint', [(s * 0.57, 0.1, y + 1.83), (s * 0.57, -0.14, y + 2.62), (s * 0.2, -0.32, y + 2.36), (s * 0.2, -0.32, y + 2.12)], BLACK, (s, -0.4, 0)) for s in (-1, 1)]; T.face('paint', [(-0.2, -0.32, y + 2.12), (0.2, -0.32, y + 2.12), (0.2, -0.32, y + 2.36), (-0.2, -0.32, y + 2.36)], BLACK, (0, -1, 0)); hold(1.0); L.pool(*P(-6.6, 14.8), 2.4, WARM, 0.2)

# ---- limbo: whoever's roof goes under the bar has the evening's lowest car; plastic palms and all
T = L.T(*at(-15.0, 13.0, 90)); F = T.small(); y = g(T, 0, 0); L.car(*at(-14.6, 13.0, 90), 's14 ~2b4f8a', neon=CYAN); hold(0.5)
for s in (-1, 1):
    T.box('concrete', s * 1.6 - 0.28, s * 1.6 + 0.28, -0.28, 0.28, y - 0.05, y + 0.14, 0xaaa69e, 'b'); L.post(T, s * 1.6, 0, 0.26, 2.7)
    for i in range(9): F.box('paint', s * 1.6 - 0.045, s * 1.6 + 0.045, -0.045, 0.045, y + 0.14 + i * 0.28, y + 0.42 + i * 0.28, (0xf3f0ea, 0xe5709c)[i % 2], 'bt')
    F.box('metal', s * 1.6 - 0.08, s * 1.6 + 0.08, 0.045, 0.12, y + 1.25, y + 1.33, STEEL, '')
T.box('paint', -1.6, 1.6, -0.05, 0.05, y + 2.1, y + 2.66, 0x2b2540, ''); [L.neon(L.T(*L.xz(T, 0, 0), A + 90 + k), 0, 0.05, y + 2.2, 'LIMBO', 0.36, 0xffd06a, r=0.02, halo=0.1) for k in (0, 180)]
for i in range(8): L.tube(T, [(-1.6 + i * 0.4, 0.09, y + 1.32), (-1.2 + i * 0.4, 0.09, y + 1.32)], (PINK, 0xfff3ea)[i % 2], 0.024)
def palm(T, u, v, lean, h=2.9):
    """A palm bent of glowing tube, as they stood in every beach bar."""
    y = g(T, u, v); hold(0.5); T.lathe('metal', u, v, [(0.3, y), (0.28, y + 0.05), (0.06, y + 0.07)], 0x3a3c48, 9); hold(1.0); L.post(T, u, v, 0.25, 2); q = (u + lean, v, y + h); L.tube(T, [(u + lean * t * t, v, y + 0.05 + (h - 0.05) * t) for t in (0, 0.3, 0.6, 0.85, 1)], 0xff9a5c, 0.03)
    for i in range(7): a = 2 * math.pi * i / 7 + u; c, s, l = math.cos(a), math.sin(a), 0.85 + 0.2 * (i % 2); L.tube(T, [q, (q[0] + 0.45 * l * c, q[1] + 0.45 * l * s, q[2] + 0.24), (q[0] + 0.85 * l * c, q[1] + 0.85 * l * s, q[2] + 0.08), (q[0] + 1.05 * l * c, q[1] + 1.05 * l * s, q[2] - 0.32)], (0x5fe08a, 0x8ff0a0)[i % 2], 0.024)
palm(T, -2.7, -0.2, 0.3); palm(T, 2.75, 0.3, -0.35, 2.5); L.pool(*L.xz(T, 0, 1.6), 2.6, 0x8fe0a8, 0.16); L.pool(*L.xz(T, 0, 0), 2.4, PINK, 0.2)

# ---- how some of them left: two dark strokes that bend out of the cross way, and one ring where somebody could not wait
for o in (-0.74, 0.74): L.skid([(lambda t: P(-9.5 - 13.5 * t, 8.4 + o - 9.5 * t ** 2.2))(i / 20) for i in range(21)], dark=0.46)
L.done()
