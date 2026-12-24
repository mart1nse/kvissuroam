"""The gravel car park of Kaivokatu in Hämeenlinna, an evening of about 1992 (24 Dec 2026): in the eighties and nineties the town's young stood on it between rounds of
the centre's ring, the "rinksa", until a parking house was built there; this is the last plot of gravel left beside it. Built: a loose ring of cars of that time round
somebody's doughnut, boots open on loudspeakers, two with their headlights on; a neon cassette six and a half metres wide on a builder's scaffold, its reels two wheels, fed by
jump leads from an open bonnet; a phone box with its receiver hanging; a hot dog cart; a table of grill wrappers under the one lamp; mopeds, puddles.
    <Blender python> tools/hel/blender/cars_kaivo.py"""
import math

from shapely.geometry import Polygon, box as rect
from tunerlife import AMBER, CYAN, DARK, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, Life, dim, hold, mixed, noise
from parts import soft

L = Life('cars_kaivo', (2057.0, 1031.0), 'hml')
DEG = -20.3; K = L.T(2057.0, 1031.0, DEG); at = lambda u, v: L.xz(K, u, v)          # (the plot's frame: u east along it, v south to the bank under the motorway)
INK, PLUM, NIGHT, CREAM = 0x3a3452, 0x4a3a5c, 0x262338, 0xf8e6c2
L.S.clear(at(-25, -9), at(24, -7), at(26, 13), at(-25, 14))


# ================================================================ tools of this file
def over(T, u, v, h=0.022, r=0.3): return max(L.gy(T, u + a, v + b) for a in (-r, 0, r) for b in (-r, 0, r)) + h


def lin(col, k): return [(((col >> s) & 255) / 255) ** 2.2 * k for s in (16, 8, 0)]


def limp(p, n=5):
    """Points a lead or a tape hangs through, made a soft line."""
    p = [p[0], *p, p[-1]]; return [tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)) for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in (i / n for i in range(n))] + [p[-1]]


def sheet(T, part, a, b, c, d, n, m, col, out, lit=False):
    """A flat piece a b c d cut n by m, so that a light on it can fall off."""
    P = lambda s, t: tuple((a[i] * (1 - s) + b[i] * s) * (1 - t) + (d[i] * (1 - s) + c[i] * s) * t for i in range(3)); loc = lambda p, q, y: col((p - T.o[0]) * T.c + (q - T.o[1]) * T.s, -(p - T.o[0]) * T.s + (q - T.o[1]) * T.c, y)
    for i in range(n):
        for j in range(m): T.face(part, [P(i / n, j / m), P((i + 1) / n, j / m), P((i + 1) / n, (j + 1) / m), P(i / n, (j + 1) / m)], loc, out, lit)


def pool(x, z, r, col, k=0.35, n=14, oval=1.0, deg=0.0):
    """carlife.py's light on the ground, laid over every swell of the gravel instead of from ring to ring."""
    c = lin(col, k * 0.62); a = math.radians(deg); G = L.T(0, 0); R = [(0.0, 1.0), (0.2, 0.72), (0.42, 0.4), (0.68, 0.14), (1.0, 0.0)]
    def P(t, i): q = 2 * math.pi * i / n; e, w = r * t * math.cos(q) * oval, r * t * math.sin(q); X, Z = x + e * math.cos(a) - w * math.sin(a), z + e * math.sin(a) + w * math.cos(a); return (*G.P(X, Z), over(G, X, Z, 0.03, 0.4))
    for (t0, k0), (t1, k1) in zip(R, R[1:]):
        for i in range(n): q = [(P(t0, i), k0), (P(t0, i + 1), k0), (P(t1, i + 1), k1), (P(t1, i), k1)][0 if t0 else 1:]; L.raw('glow', [p for p, _ in q], [tuple(v * w for v in c) for _, w in q])
L.pool = pool


def oil(u, v, r, dark=0.6, n=12):
    """A stain that has soaked in, whole in the middle, gone at its edge."""
    P = lambda t, i: (*K.P(u + r * t * (0.8 + 0.4 * noise(i % n, u)) * math.cos(2 * math.pi * i / n), v + r * t * (0.8 + 0.4 * noise(i % n, u)) * math.sin(2 * math.pi * i / n)), over(K, u + r * t * math.cos(2 * math.pi * i / n), v + r * t * math.sin(2 * math.pi * i / n), 0.024))
    for i in range(n): L.raw('skid', [P(0, 0), P(1, i), P(1, i + 1)], [(dark,) * 3, (0.96,) * 3, (0.96,) * 3], [(0.5, 0.5), (0, 0), (1, 0)])


def water(pts, seed=0):
    """Standing water in a hollow of the gravel through points (u, v), its shore soft and uneven, the gravel round it dark with wet."""
    q = [(a + 0.5 * (noise(i, seed) - 0.5), b + 0.5 * (noise(i, seed + 7) - 0.5)) for i, (a, b) in enumerate(pts)]
    for _ in range(3): q = [e for a, b in zip(q, q[1:] + q[:1]) for e in ((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))]
    p = Polygon(q).buffer(0); a, b, c, d = p.bounds; e = 1.0; m = p.centroid
    for i in range(math.ceil((c - a) / e)):
        for j in range(math.ceil((d - b) / e)):              # (in small pieces, so that it lies on the ground wherever that swells)
            g = p.intersection(rect(a + i * e, b + j * e, a + (i + 1) * e, b + (j + 1) * e))
            for h in getattr(g, 'geoms', [g]):
                if h.geom_type == 'Polygon' and h.area > 1e-3: K.face('glass', [(u, v, over(K, u, v)) for u, v in list(h.exterior.coords)[:-1]], lambda u, v, y: mixed(0x3f3c5c, 0x8d7d9f, min(1, max(0, 0.5 + 0.16 * (u - m.x) - 0.22 * (v - m.y)))), (0, 0, 1))          # (the evening in it, paler to its far side)
    R = []
    for i, (u, v) in enumerate(q[::3]): l = math.hypot(u - m.x, v - m.y); w = 0.45 + 0.6 * noise(i, seed + 3); R.append([(*K.P(u + (u - m.x) / l * o, v + (v - m.y) / l * o), over(K, u + (u - m.x) / l * o, v + (v - m.y) / l * o, 0.018)) for o in (-0.12, w)])
    for i, (a, b) in enumerate(zip(R, R[1:] + R[:1])): L.raw('skid', [a[0], a[1], b[1], b[0]], [(0.5, 0.48, 0.55), (0.98,) * 3, (0.98,) * 3, (0.5, 0.48, 0.55)], [(0.5, 0.4 * i), (0.9, 0.4 * i), (0.9, 0.4 * i + 0.4), (0.5, 0.4 * i + 0.4)])


def beams(T, nose, far=5.2, col=0xffe2a4, k=0.25):
    """Headlights left on: the two lamps, and what they throw along the gravel (T: the car's frame, its nose at v = nose)."""
    y = L.gy(T); [L.halo(T, s * 0.62, nose + 0.05, y + 0.64, 0.42, 0.36, col, 0.9) for s in (-1, 1)]; a = math.degrees(math.atan2(T.s, T.c)) + 90
    c = lin(col, 0.045); W = ((0.05, 0.1, 1.0), (1.6, 0.36, 0.62), (3.8, 0.75, 0.25), (6.4, 1.2, 0.0))          # (the dust in it: a sheet lying and a sheet standing along each lamp's way)
    for s in (-1, 1):
        for (d0, w0, k0), (d1, w1, k1) in zip(W, W[1:]):
            for e in (-1, 1): m = [tuple(q * k0 for q in c), (0, 0, 0), (0, 0, 0), tuple(q * k1 for q in c)]; h0, h1 = y + 0.64 - d0 * 0.05, y + 0.64 - d1 * 0.05; A, Z = T.P(s * 0.62, nose + d0), T.P(s * 0.62, nose + d1); L.raw('glow', [(*A, h0), (*T.P(s * 0.62 + e * w0, nose + d0), h0), (*T.P(s * 0.62 + e * w1, nose + d1), h1), (*Z, h1)], m); L.raw('glow', [(*A, h0), (*A, h0 + e * min(w0, 0.55)), (*Z, h1 + (w1 * 0.7 if e > 0 else -min(w1, 0.3))), (*Z, h1)], m, out=T.D((1, 0, 0)))
    pool(*L.xz(T, 0, nose + far), 2.1, col, k, 18, 2.4, a); [pool(*L.xz(T, s * 0.7, nose + 3.0), 1.05, col, k * 0.5, 12, 2.0, a + s * -4) for s in (-1, 1)]


# a shut bonnet's or boot lid's own heights by metres from the car's middle (on the middle line, 0.55 m to the side), and how wide the opening is to each side
LID = dict(lada=(0.62, [(1.75, .81, .80), (1.4, .85, .84), (1.05, .89, .88), (0.75, .91, .90)]), e30=(0.6, [(2.0, .91, .90), (1.79, .92, .91), (1.59, .92, .91), (1.38, .94, .93)]),
           volvo240=(0.66, [(2.38, .92, .91), (2.19, .94, .93), (1.99, .95, .94), (1.58, .97, .96)]), datsun100a=(0.54, [(1.78, .79, .77), (1.6, .89, .87), (1.38, .95, .93)]))


def opened(x, z, deg, id, col, what, angle=66):
    """An open bonnet ('engine': deg is where the nose points) or boot ('sound', 'crate': deg is where the tail points), drawn over the shut one of the car that stands there."""
    T = L.T(x, z, deg); G = T.small(); y = L.gy(T); w, P = LID[id]; f, h = P[0][0], P[-1][0]; c = (f + h) / 2; hold(0.7)
    H = lambda v: y + next(p + (r - p) * (a - v) / (a - b) for (a, p, _), (b, r, _) in zip(P, P[1:]) if b - 1e-6 <= v <= a + 1e-6)
    for (a, p, q), (b, r, s) in zip(P, P[1:]):
        for e in (-1, 1): G.face('paint', [(0, a, y + p + 0.012), (e * w, a, y + q + 0.012), (e * w, b, y + s + 0.012), (0, b, y + r + 0.012)], 0x17171d, (0, 0.05, 1))
    hold(0.45)
    if what == 'engine':
        G.box('metal', -0.16, 0.16, c - 0.3, c + 0.28, H(c) - 0.02, H(c) + 0.085, 0x9aa1a8, 'b'); G.box('metal', -0.1, 0.1, c - 0.26, c + 0.24, H(c) + 0.085, H(c) + 0.12, 0xb9bcc0, 'b'); G.lathe('paint', -0.36, c, [(0.17, H(c) - 0.02), (0.17, H(c) + 0.07), (0.05, H(c) + 0.09)], 0xc8453e, 12)
        G.box('paint', 0.3, 0.54, h + 0.1, h + 0.28, H(h + 0.1) - 0.02, H(h + 0.1) + 0.1, 0x23252c, 'b'); [G.box('metal', q - 0.025, q + 0.025, h + 0.16, h + 0.21, H(h + 0.1) + 0.1, H(h + 0.1) + 0.13, p, 'b') for q, p in ((0.35, 0xd84a40), (0.49, 0x3a3c44))]
        G.tube('metal', [(-0.16, c, H(c) + 0.03), (-0.4, c + 0.2, H(c + 0.2) + 0.06), (0.2, f - 0.08, H(f - 0.08) + 0.04)], 0.03, 0x3a3c44, 5)
    elif what == 'sound':                                        # (two loudspeakers leaning in it, a lit amplifier between them)
        a, b = H(h) + 0.3, H(f) + 0.05; n = (0, a - b, f - h - 0.24); m = math.hypot(*n); n = (0, n[1] / m, n[2] / m); Z = lambda v: a + (b - a) * (v - h - 0.12) / (f - h - 0.24)
        G.face('paint', [(-w + 0.02, h + 0.12, a), (w - 0.02, h + 0.12, a), (w - 0.02, f - 0.12, b), (-w + 0.02, f - 0.12, b)], 0x2b2833, n); [G.face('paint', [(s * (w - 0.02), h + 0.12, a), (s * (w - 0.02), f - 0.12, b), (s * (w - 0.02), h + 0.12, b)], 0x1f1d26, (s, 0, 0)) for s in (-1, 1)]; G.face('paint', [(-w + 0.02, h + 0.12, a), (w - 0.02, h + 0.12, a), (w - 0.02, h + 0.12, b), (-w + 0.02, h + 0.12, b)], 0x1f1d26, (0, -1, 0))
        g = (f - h - 0.24) / 2 * 0.86
        for s in (-1, 1):
            for r, o, q in ((g, 0.006, 0xb9bcc8), (g * 0.86, 0.01, 0x17171d), (g * 0.4, 0.014, 0x6a6c7a)): G.face('metal', [(s * (w - 0.05 - g) + r * math.cos(t), v + n[1] * o, Z(v) + n[2] * o) for t in (2 * math.pi * i / 12 for i in range(12)) for v in (c + r * math.sin(t) * n[2],)], q, n)
        hold(0.1); [G.face('lamp', [(e - 0.03, v + n[1] * 0.012, Z(v) + n[2] * 0.012) if i in (0, 3) else (e + 0.03, v + n[1] * 0.012, Z(v) + n[2] * 0.012) for i, v in enumerate((c - 0.1, c - 0.1, c + 0.1, c + 0.1))], q, n, True) for e, q in ((-0.05, CYAN), (0.05, PINK))]
        L.pool3(T, 0, c, H(c) + 0.34, 0.8, 0.5, PINK, 0.3)
    else:                                                        # (a crate of bottles, a cool box, a blanket)
        G.box('paint', -w + 0.04, -0.08, h + 0.06, f - 0.08, H(c) - 0.02, H(c) + 0.15, 0xc8564a, 'b'); [G.lathe('glass', -w + 0.12 + i * 0.11, h + 0.13 + j * 0.13, [(0.032, H(c) + 0.1), (0.032, H(c) + 0.22), (0.014, H(c) + 0.27), (0.014, H(c) + 0.31)], 0x6b4a2c, 6) for i in range(3) for j in range(2) if (i, j) != (1, 1)]
        G.box('paint', 0.0, w - 0.03, h + 0.05, f - 0.12, H(c) - 0.02, H(c) + 0.1, 0x7a5a8c, 'b'); G.box('paint', 0.05, w - 0.09, h + 0.05, f - 0.16, H(c) + 0.1, H(c) + 0.16, 0xe0a06a, 'b')
    # the lid: up on its hinge, its bright side away, its lining and ribs to the opening; a boot's own back edge bent over at its tip
    a = math.radians(angle); l = f - h + 0.1; Q = lambda u, s, o=0.0: (u, h - 0.02 + s * math.cos(a) - o * math.sin(a), H(h) + 0.03 + s * math.sin(a) + o * math.cos(a)); up = (0, -math.sin(a), math.cos(a)); hold(0.2)
    R = [(-w - 0.04, 0), (w + 0.04, 0), (w + 0.02, l), (-w - 0.02, l)]; G.face('paint', [Q(u, s, 0.02) for u, s in R], col, up); G.face('paint', [Q(u, s) for u, s in R], dim(col, 0.5), tuple(-e for e in up))
    for p, q in zip(R, R[1:] + R[:1]): G.face('paint', [Q(*p), Q(*q), Q(*q, 0.02), Q(*p, 0.02)], dim(col, 0.8), (0, 0, 1))
    [G.bar('paint', Q(u0, s0, -0.012), Q(u1, s1, -0.012), 0.05, 0.02, dim(col, 0.36), skip='az') for u0, s0, u1, s1 in ((-w + 0.08, 0.06, 0.0, l - 0.08), (w - 0.08, 0.06, 0.0, l - 0.08), (-w + 0.06, l - 0.06, w - 0.06, l - 0.06))]
    if what == 'engine': G.bar('metal', (w - 0.1, f - 0.1, H(f - 0.1)), Q(w - 0.14, l * 0.8), 0.014, 0.014, STEEL)
    else: e = 0.2; G.face('paint', [Q(-w - 0.02, l, 0.02), Q(w + 0.02, l, 0.02), Q(w - 0.02, l + 0.05, -e), Q(-w + 0.02, l + 0.05, -e)], col, (0, math.cos(a), math.sin(a))); G.face('paint', [Q(-w - 0.02, l - 0.01, 0.0), Q(w + 0.02, l - 0.01, 0.0), Q(w - 0.02, l + 0.04, -e), Q(-w + 0.02, l + 0.04, -e)], dim(col, 0.5), (0, -math.cos(a), -math.sin(a))); [G.bar('metal', (s * (w - 0.02), h + 0.16, H(h + 0.16)), Q(s * (w - 0.04), 0.3), 0.016, 0.016, STEEL) for s in (-1, 1)]
    hold(1.0)


# ================================================================ the cars: a loose ring, most with their noses in, some with their boots (b: where the nose points in the plot's frame, 0 to the bank, 90 west)
RING = [(-19.8, 9.7, 191, 'golf2 #1b1c20'), (-16.5, 10.0, 3, 'datsun100a #d8a13a'), (-13.4, 9.9, 172, 'volvo240 #6b1a1c'), (-4.2, 9.8, 192, 'saab900 #1f2f45'), (-1.3, 9.9, -4, 'e30 #b01217'), (1.9, 10.7, 178, 'lada #6f93ad'), (8.0, 10.2, 169, 'sierra #f1f1ec'),
        (11.5, 9.6, 9, 'golf2 #0f4d38'), (14.7, 10.5, 189, 'delta #e8b400'), (4.4, -4.6, -3, 'ae86 #f0f0ec'), (7.8, -4.0, 174, 'volvo240 #14233f'), (11.1, -4.8, 6, 'lada #a8201a'), (14.2, -4.4, -5, 'saab900 #5a0a10'),
        (19.3, -2.4, 68, 'sierra #0e0f12'), (18.6, 8.6, 233, 'lada #d09a34'), (-24.0, -2.0, 180, 'e30 ~b9bdc1'), (-21.5, -2.5, 1, 'golf2 #40359a')]
CAR = {}
for u, v, b, c in RING: L.car(*at(u, v), DEG + b, c); CAR.setdefault(c.split()[0] + str(sum(1 for q in CAR if q.startswith(c.split()[0]))), (*at(u, v), DEG + b))
x, z, d = CAR['datsun100a0']; opened(x, z, d + 180, 'datsun100a', 0xd8a13a, 'crate')
x, z, d = CAR['e300']; opened(x, z, d + 180, 'e30', 0xb01217, 'sound')
x, z, d = CAR['volvo2401']; opened(x, z, d + 180, 'volvo240', 0x14233f, 'sound')
x, z, d = CAR['lada2']; opened(x, z, d, 'lada', 0xd09a34, 'engine', 58); JUMP = L.T(x, z, d)
x, z, d = CAR['sierra0']; beams(L.T(x, z, d), 2.17); x, z, d = CAR['sierra1']; beams(L.T(x, z, d), 2.17, 5.8)

for i in range(4): L.halo(L.T(x, z, d + 180), 0.5 + 0.1 * i, 2.35 + 0.35 * i, L.gy(L.T(x, z, d + 180)) + 0.32 + 0.2 * i, 0.22 + 0.16 * i, 0.16 + 0.12 * i, 0xf0dcea, 0.13 - 0.02 * i, 9)          # (one has its engine running)

# ---- what they did to the gravel: circles in the middle and the stones thrown out of them, ruts from the way in, oil where one always stands, water in the hollows
L.donut(*at(2.6, 3.0), 2.9, 1.7, 0.6, dark=0.5); L.burn(at(-9.5, 0.6), at(-1.0, 6.4), 1.1, dark=0.6)
for i in range(210):
    a, r = i * 2.39996, 4.7 + 1.7 * noise(i, 1) ** 2; u, v = 2.6 + r * math.cos(a), 3.0 + r * math.sin(a); g, e, t = L.gy(K, u, v), 0.014 + 0.03 * noise(i, 2) ** 2, 6.3 * noise(i, 3); p = [(u + e * math.cos(t + q), v + e * math.sin(t + q), g) for q in (0, 2.0, 4.1)]
    [K.small().face('stone', [p[j], p[(j + 1) % 3], (u, v, g + e * 0.9)], dim(0xa89a94, 0.7 + 0.5 * noise(i, 4)), (p[j][0] + p[(j + 1) % 3][0] - 2 * u, p[j][1] + p[(j + 1) % 3][1] - 2 * v, 0.05)) for j in range(3)]
for o, b in ((-0.7, 1.2), (0.75, 1.1)): L.skid([at(-15.5 + o + (t * 9) ** 1.0 * 0.95, -8.4 + b * 0 + 9.6 * math.sin(t * 1.35) + o * -0.4 * t) for t in (i / 14 for i in range(15))], 0.24, 0.72)
oil(-13.4, 5.4, 0.7, 0.55); oil(8.3, 0.2, 0.8, 0.6); oil(-19.5, 5.9, 0.5, 0.62)
water([(-13.2, 1.5), (-11.0, 0.7), (-8.6, 1.3), (-7.6, 2.7), (-9.2, 3.9), (-11.4, 3.5), (-13.6, 3.0)], seed=3); water([(11.4, 2.0), (13.2, 1.4), (15.6, 2.0), (16.4, 3.6), (14.6, 4.8), (12.4, 4.3)], seed=5); water([(-5.4, -5.6), (-3.8, -6.0), (-2.4, -5.3), (-3.2, -4.4), (-4.8, -4.5)], seed=9)

# ================================================================ the cassette: five metres of it, a side to the plot and a side to Kaivokatu
CU, CV, CD = 23.6, 3.0, 80.0; cx, cz = at(CU, CV); C = L.T(cx, cz, CD); B2 = L.T(cx, cz, CD + 180); low = min(L.gy(C, u, v) for u in (-3.4, 0, 3.4) for v in (-0.9, 0.9)); Y0 = max(L.gy(C, u, v) for u in (-3.4, 0, 3.4) for v in (-0.9, 0.9)); B = Y0 + 2.35; Z = 1.3; CW, CH, CT = 2.55 * Z, 3.2 * Z, 0.24
def rounded(w, y0, y1, r, n=4): c = [(w - r, y1 - r, 0), (-w + r, y1 - r, 1), (-w + r, y0 + r, 2), (w - r, y0 + r, 3)]; return [(a + r * math.cos((q + i / n) * math.pi / 2), b + r * math.sin((q + i / n) * math.pi / 2)) for a, b, q in c for i in range(n + 1)]
hold(0.35); BODY = rounded(CW, B, B + CH, 0.26, 3)
for (a, p), (b, q) in zip(BODY, BODY[1:] + BODY[:1]): C.face('metal', [(a, -CT, p), (b, -CT, q), (b, CT, q), (a, CT, p)], 0x5a4a7c, ((a + b) / 2 / CW ** 2, 0, ((p + q) / 2 - B - CH / 2) / (CH / 2) ** 2))
for T, side in ((C, 'A'), (B2, 'B')):
    G = T.small(); n = (0, 1, 0); hold(0.1); mid = lambda u, v, y: mixed(0x7d62b4, 0x352a56, min(1, math.hypot(u / CW, (y - B - CH * 0.53) / CH / 0.6) ** 1.4))
    def flat(o, col, *pts): T.face('lamp', [(u * Z, CT + o, B + y * Z) for u, y in pts], col, n, True)                  # (a flat piece on this side, o before it, its corners in cassette measures: 5.1 by 3.2)
    def bar(o, col, u0, u1, y0, y1): flat(o, col, (u0, y0), (u1, y0), (u1, y1), (u0, y1))
    disc = lambda u, y, r, m=10: [(u + r * math.cos(2 * math.pi * i / m), y + r * math.sin(2 * math.pi * i / m)) for i in range(m)]
    sheet(T, 'lamp', (-CW + 0.06, CT + 0.005, B + 0.26), (CW - 0.06, CT + 0.005, B + 0.26), (CW - 0.06, CT + 0.005, B + CH - 0.26), (-CW + 0.06, CT + 0.005, B + CH - 0.26), 6, 4, mid, n, True); [flat(0.005, 0x3b2f55, (-2.35, a), (2.35, a), (2.49, b), (-2.49, b)) for a, b in ((0.02, 0.2), (3.18, 3.0))]
    # the paper label: cream, brighter to its middle, three stripes of the time along the window, the name by hand
    sheet(T, 'lamp', (-2.2 * Z, CT + 0.03, B + 0.86 * Z), (2.2 * Z, CT + 0.03, B + 0.86 * Z), (2.2 * Z, CT + 0.03, B + 2.96 * Z), (-2.2 * Z, CT + 0.03, B + 2.96 * Z), 6, 3, lambda u, v, y: mixed(0xfff3d6, 0xf0c79a, min(1, math.hypot(u / 2.4 / Z, (y - B - 2.2 * Z) / 1.5 / Z) ** 1.6)), n, True)
    [bar(0.04, q, -2.2, 2.2, 1.0 + i * 0.3, 1.27 + i * 0.3) for i, q in enumerate((0xe0568f, 0xf0805a, 0xf5b552))]; bar(0.04, 0xb98aa8, -1.6, 2.05, 2.27, 2.29); bar(0.05, 0x4a3a78, -2.08, -1.66, 2.36, 2.78)
    L.word(T, -1.87 * Z, CT + 0.056, B + 2.44 * Z, side, 0.26 * Z, 0xfff3d6, 'lamp', 'sans', True, 0.1); L.word(T, 0.2 * Z, CT + 0.045, B + 2.37 * Z, 'Rinksa -92' if side == 'A' else 'Kotimatka', 0.44 * Z, 0x4a2c66, 'lamp', 'slant', True, 0.1); L.word(T, 1.86 * Z, CT + 0.06, B + 1.045 * Z, 'C-90', 0.17 * Z, 0xfff3d6, 'lamp', 'sans', True, 0.1)
    # the window: dark, a full reel of tape and a nearly empty one behind it, and each hub a wheel
    hold(0.1); W = rounded(1.62, 1.02, 1.96, 0.44, 5); flat(0.05, 0x1b1730, *W); s = 1 if side == 'A' else -1
    for u, r in ((-0.98 * s, 0.94), (0.98 * s, 0.6)): flat(0.056, 0x6a3f3a, *list(Polygon(disc(u, 1.49, r, 28)).intersection(Polygon(W).buffer(-0.04)).exterior.coords)[:-1])
    for u in (-0.98, 0.98): L.wheel(G, u * Z, CT + 0.12, B + 1.49 * Z, 0.38 * Z, 0.12, 0xf1eef6, 6, 0.2 if u > 0 else 0.7); L.tube(T, [(p * Z, CT + 0.12, B + q * Z) for p, q in (disc(u, 1.49, 0.455, 22) + disc(u, 1.49, 0.455, 22)[:1])], CYAN, 0.034)
    # its foot, where the tape runs past the head; screws; the tubes along its edge
    hold(0.1); flat(0.08, 0x57468a, (-1.75, 0.03), (1.75, 0.03), (1.5, 0.66), (-1.5, 0.66)); hold(0.4); e = [(u * Z, B + y * Z) for u, y in ((-1.75, 0.03), (-1.5, 0.66), (1.5, 0.66), (1.75, 0.03))]
    for (a, p), (b, q), o in zip(e, e[1:], ((-1, 0, 0.3), (0, 0, 1), (1, 0, 0.3))): T.face('metal', [(a, CT, p), (b, CT, q), (b, CT + 0.08, q), (a, CT + 0.08, p)], 0x7a68a4, o)
    for u, y, r in ((-1.1, 0.3, 0.12), (1.1, 0.3, 0.12), (-0.52, 0.24, 0.08), (0.52, 0.24, 0.08)): hold(0.1); flat(0.085, 0x17142a, *disc(u, y, r, 12))
    hold(0.4); [G.face('metal', [(p * Z, CT + 0.03, B + q * Z) for p, q in disc(u, y, 0.06, 8)], 0xd9d5e6, n) for u, y in ((-2.38, 0.2), (2.38, 0.2), (-2.38, 3.0), (2.38, 3.0))]
    E = [(u, CT + 0.08, y) for u, y in rounded(CW - 0.03, B + 0.03, B + CH - 0.03, 0.3, 4)]; L.tube(T, E + E[:1], PINK, 0.045, 5); L.tube(T, [(a, CT + 0.12, p + 0.02) for a, p in e], VIOLET, 0.03)
    L.halo(T, 0, -0.32, B + CH / 2, 6.4, 4.6, PINK, 0.11, 20)

# ---- the scaffold under it: standards on planks, ledgers, braces, a deck of boards, a ladder left against it, concrete blocks for the wind
k = C.small(); hold(0.6)
for u in (-3.5, 0, 3.5):
    for v in (-0.62, 0.62): g = L.gy(C, u, v); k.tube('metal', [(u, v, g + 0.05), (u, v, B - 0.12 if u == 0 else B + 1.6)], 0.028, 0xc3a24e if (u, v) == (0, 0.62) else 0xb4b9c2, 6); C.box('wood', u - 0.2, u + 0.2, v - 0.14, v + 0.14, g - 0.05, g + 0.05, 0x9a7a58, 'b'); L.post(C, u, v, 0.14, 2.3)
    k.tube('metal', [(u, -0.72, B - 0.2), (u, 0.72, B - 0.2)], 0.026, 0xb4b9c2, 6); k.tube('metal', [(u, -0.62, Y0 + 0.45), (u, 0.62, Y0 + 0.45)], 0.024, 0xb4b9c2, 6)
for v in (-0.62, 0.62): k.tube('metal', [(-3.75, v, B - 0.15), (3.75, v, B - 0.15)], 0.026, 0xb4b9c2, 6); k.tube('metal', [(-3.6, v, Y0 + 0.5), (3.6, v, Y0 + 0.5)], 0.024, 0xb4b9c2, 6)
k.tube('metal', [(-3.5, 0.66, Y0 + 0.2), (0, 0.66, B - 0.25)], 0.022, 0xb4b9c2, 5); k.tube('metal', [(3.5, -0.66, Y0 + 0.2), (0, -0.66, B - 0.25)], 0.022, 0xb4b9c2, 5); [k.tube('metal', [(u, 0.62, B + 1.45), (u * 0.945, 0.0, B + 1.45), (u, -0.62, B + 1.45)], 0.022, 0xb4b9c2, 5) for u in (-3.5, 3.5)]
for i in range(6): v = -0.75 + i * 0.25; C.box('wood', -3.8 + 0.12 * noise(i, 1), 3.75 + 0.15 * noise(i, 2), v, v + 0.235, B - 0.12, B - 0.075, dim(0xb8966c, 0.85 + 0.25 * noise(i, 4)), '')
for u in (-2.2, 0, 2.2): C.box('wood', u - 0.08, u + 0.08, -0.3, 0.3, B - 0.075, B + 0.005, 0x8a6a4c, 'tb')
hold(1.0); [C.box('concrete', u - 0.32, u + 0.32, v - 0.22, v + 0.22, L.gy(C, u, v) - 0.1, L.gy(C, u, v) + 0.42, 0xa9a3a6, 'b') for u, v in ((-2.9, -0.95), (2.95, -0.9))]
hold(0.6); g = L.gy(C, 4.45, 0.3); [k.bar('metal', (4.5, v, g), (3.83, v, B + 0.7), 0.05, 0.03, 0xc9ccd2) for v in (0.1, 0.5)]; [k.bar('metal', (4.5 - 0.67 * t, 0.1, g + (B + 0.7 - g) * t), (4.5 - 0.67 * t, 0.5, g + (B + 0.7 - g) * t), 0.025, 0.025, 0xc9ccd2) for t in (i / 11 for i in range(1, 11))]; hold(1.0)
L.solid(C, -3.6, 3.6, -0.75, 0.75, Y0 + 1.9)

# ---- the sound under it, and where its current comes from: a box on the scaffold's foot, two leads over the gravel to an open bonnet
for u, n, a in ((-2.7, 2, 6), (-1.75, 1, -4), (-0.95, 1, 3), (2.6, 2, -7)): L.speakers(*L.xz(C, u, 0.95), CD + a, n)
g = L.gy(C, 0.35, 0.9); k.box('paint', 0.1, 0.62, 0.72, 1.02, g, g + 0.5, 0xd9a24a, 'b'); k.box('metal', 0.16, 0.56, 1.02, 1.03, g + 0.12, g + 0.4, 0x3b3c44, 'n'); hold(0.1); [k.box('lamp', 0.22 + i * 0.12, 0.27 + i * 0.12, 1.03, 1.04, g + 0.3, g + 0.35, q, 'n', True) for i, q in enumerate((0x8dffb0, 0x8dffb0, 0xff5a5a))]; hold(1.0)
q = [L.xz(JUMP, e, 0.95) for e in (0.35, 0.49)]; I = L.T(0, 0); yb = L.gy(JUMP) + 1.03; jx = lambda u, v: L.xz(JUMP, u, v)
for (a, b), col, o in zip(q, (0xe0483e, 0x2c2c33), (0.0, 0.3)):
    e = L.xz(C, 0.25 + o * 0.5, 1.06); f = jx(0.95 + o * 0.3, 2.5 + o); m = ((f[0] * 0.6 + e[0] * 0.4) + 0.5 - o, (f[1] * 0.6 + e[1] * 0.4) + 0.7 - o * 3); w = ((f[0] * 0.2 + e[0] * 0.8) - 0.3, (f[1] * 0.2 + e[1] * 0.8) - 0.35 + o); hold(0.4); lay = lambda p, h=0.035: (*p, over(I, *p, h, 0.2))
    I.small().tube('paint', limp([(a, b, yb), (*jx(0.66 + o * 0.1, 1.35), yb + 0.06), (*jx(0.93 + o * 0.1, 1.7), yb - 0.35), (*jx(0.98 + o * 0.1, 2.05), over(I, *f, 0.12)), lay(f), lay(m), lay(w), lay(e, 0.06), (*L.xz(C, 0.27 + o * 0.4, 1.03), g + 0.22)]), 0.013, col, 4)
hold(1.0)
# the tape itself, pulled out of it and hung over everything
L.tube(C, limp([(-1.4, 0.4, B + 0.05), (-1.4, 0.95, B - 0.1), (-1.6, 1.05, B - 0.7), (-1.2, 1.12, B - 1.15), (-0.6, 1.05, B - 0.6), (-0.1, 1.0, B - 0.2), (0.4, 1.05, B - 0.9), (1.0, 1.1, B - 1.5), (1.5, 1.05, B - 0.9), (1.7, 0.98, B - 0.12), (1.6, 0.4, B + 0.05)], 4), AMBER, 0.026, 4)
g = L.gy(C, 1.0, 1.7) + 0.05; L.tube(C, limp([(-1.0, 1.1, B - 1.0), (-0.3, 1.2, g + 0.5), (0.3, 1.45, g + 0.02), (1.0, 1.75, g), (1.5, 2.2, g + 0.01), (1.1, 2.65, g + 0.02), (0.5, 2.4, g + 0.03), (0.75, 1.95, g + 0.05), (1.6, 1.85, g + 0.04), (2.4, 2.3, g + 0.02), (3.1, 2.9, g + 0.03)], 4), AMBER, 0.02)
for (u, v), r, q, w in (((-1, 3.2), 5.4, PINK, 0.42), ((0, 1.6), 2.6, AMBER, 0.24)): L.pool(*L.xz(C, u, v), r, q, w, 18)
L.pool(*L.xz(C, 0, -2.6), 3.4, PINK, 0.25, 16)

# ================================================================ the phone box at the edge of the street, its receiver left hanging
X = L.T(*at(-0.8, -8.6), DEG + 8); x = X.small(); y = max(L.gy(X, u, v) for u in (-0.55, 0.55) for v in (-0.55, 0.55)) + 0.08; a = 0.46; hold(0.45); X.box('concrete', -0.6, 0.6, -0.6, 0.6, y - 0.6, y, 0x9a9698, 'b'); ORANGE = 0xe5823c
for u in (-a, a):
    for v in (-a, a): x.box('paint', u - 0.04, u + 0.04, v - 0.04, v + 0.04, y, y + 2.3, ORANGE, 'tb')
for e, h0, h1 in ((0, 0.0, 0.16), (0, 1.0, 1.06), (0, 2.02, 2.1)): [x.box('paint', *q, y + h0, y + h1, ORANGE, 'b') for q in ((-a, a, -a - 0.025, -a + 0.025), (-a - 0.025, -a + 0.025, -a, a), (a - 0.025, a + 0.025, -a, a), *(((-a, a, a - 0.025, a + 0.025),) if h0 > 1.5 else ()))]
hold(0.12); [X.face('lamp', p, q, o, True) for p, q, o in (([(-a, -a + 0.03, y + 0.16), (a, -a + 0.03, y + 0.16), (a, -a + 0.03, y + 2.02), (-a, -a + 0.03, y + 2.02)], 0xbfe6dc, (0, 1, 0)), ([(-a, -a + 0.01, y + 0.16), (a, -a + 0.01, y + 0.16), (a, -a + 0.01, y + 2.02), (-a, -a + 0.01, y + 2.02)], 0x9cc7c0, (0, -1, 0)), ([(-a, -a, y + 0.01), (a, -a, y + 0.01), (a, a, y + 0.01), (-a, a, y + 0.01)], 0x6f8f8c, (0, 0, 1)), ([(-a, -a, y + 2.03), (a, -a, y + 2.03), (a, a, y + 2.03), (-a, a, y + 2.03)], 0xf6fff6, (0, 0, -1)))]
X.box('lamp', -a - 0.06, a + 0.06, -a - 0.06, a + 0.06, y + 2.1, y + 2.36, 0xfff0c8, 'b', True); hold(0.45); X.box('paint', -a - 0.1, a + 0.1, -a - 0.1, a + 0.1, y + 2.36, y + 2.44, ORANGE, '')
for d, (dx, dz) in ((0, (0, 1)), (90, (-1, 0)), (180, (0, -1)), (270, (1, 0))): q = L.T(*L.xz(X, dx * (a + 0.062), dz * (a + 0.062)), DEG + 8 + d); L.word(q, 0, 0.006, y + 2.165, 'PUHELIN', 0.13, 0x3a2c5c, 'lamp', 'sans', True, 0.1)
hold(0.5); x.box('metal', -0.2, 0.2, -a + 0.04, -a + 0.24, y + 1.0, y + 1.62, 0x4d5566, 'n'); x.box('metal', -0.14, 0.14, -a + 0.24, -a + 0.25, y + 1.2, y + 1.42, 0xd9dce0, 'n'); x.box('paint', -0.14, 0.14, -a + 0.24, -a + 0.27, y + 1.5, y + 1.56, 0x23252c, 'n'); x.box('paint', 0.24, 0.42, -a + 0.05, -a + 0.2, y + 0.86, y + 0.92, 0x8f7a5a, ''); x.box('paint', 0.25, 0.41, -a + 0.06, -a + 0.19, y + 0.92, y + 0.98, 0xf0c94f, '')
x.tube('metal', [(-0.18, -a + 0.2, y + 1.15), (-0.3, -a + 0.3, y + 0.75), (-0.24, 0.0, y + 0.52), (-0.16, 0.06, y + 0.62)], 0.012, 0xb9bcc0, 5); x.bar('paint', (-0.16, 0.06, y + 0.6), (-0.1, 0.1, y + 0.4), 0.05, 0.05, 0x23252c)
hold(0.5); x.bar('metal', (a, a, y + 1.1), (a + 0.62, a + 0.62, y + 1.1), 0.03, 0.05, ORANGE); [x.bar('metal', (a + 0.62 * t, a + 0.62 * t, y + 0.12), (a + 0.62 * t, a + 0.62 * t, y + 2.02), 0.045, 0.045, ORANGE) for t in (0.04, 1.0)]; [x.bar('metal', (a, a, y + h), (a + 0.62, a + 0.62, y + h), 0.03, 0.05, ORANGE) for h in (0.14, 2.0)]; hold(1.0)
L.solid(X, -0.55, 0.55, -0.55, 0.55, y + 2.4); L.pool(*L.xz(X, 0, 0.9), 2.6, 0xd2fff0, 0.32); L.halo(X, 0, 0, y + 2.2, 1.1, 0.7, 0xfff0c8, 0.15)
L.moped(*at(-3.0, -7.9), DEG + 58, 0x4f8fb0); L.moped(*at(-4.0, -7.7), DEG + 66, 0xc05a4c); L.bike(*at(1.9, -7.4), DEG + 120, 0x6a4a8c)

# ================================================================ the hot dog cart by the way in, its owner just gone round the back
H = L.T(*at(-7.6, -8.3), DEG - 6); h = H.small(); g = max(L.gy(H, u, v) for u in (-1, 1) for v in (-0.5, 0.5)); RD = 0xd9594c; hold(0.5)
H.box('paint', -0.95, 0.95, -0.42, 0.42, g + 0.34, g + 0.98, RD, ''); [h.box('paint', *q, g + 0.52, g + 0.6, 0xf8e6c2, 'b') for q in ((-0.955, 0.955, 0.42, 0.427), (0.95, 0.957, -0.42, 0.42), (-0.957, -0.95, -0.42, 0.42))]; H.box('metal', -1.02, 1.02, -0.48, 0.5, g + 0.98, g + 1.03, 0xcfd3d8, '')
for u in (-0.62, 0.62): [L.wheel(h, u, s * 0.47, g + 0.27, 0.27, 0.08, 0xf1efe8, 8) for s in (-1, 1)]
[h.bar('metal', (u, v, g + 1.03), (u, v, g + 2.12), 0.035, 0.035, 0xd6d8dc, skip='az') for u in (-0.95, 0.95) for v in (-0.4, 0.42)]; [h.bar('metal', (-0.95, s * 0.3, g + 0.86), (-1.45, s * 0.3, g + 0.94), 0.03, 0.03, 0xd6d8dc) for s in (-1, 1)]; h.bar('paint', (-1.45, -0.34, g + 0.94), (-1.45, 0.34, g + 0.94), 0.045, 0.045, 0x3a3c44)
H.box('paint', -0.95, 0.95, -0.44, -0.39, g + 1.03, g + 2.06, RD, 's'); [H.box('paint', -0.955, 0.955, -0.447, -0.44, g + q, g + q + 0.09, 0xf8e6c2, 's') for q in (1.12, 1.88)]; L.word(H, 0, -0.446, g + 1.36, 'HOTSI', 0.4, 0xf8e6c2, 'paint', 'slant', back=True); hold(0.12); H.box('lamp', -0.88, 0.88, -0.38, -0.36, g + 1.05, g + 2.02, 0xffdf9e, 'n', True); H.box('lamp', -0.8, 0.8, -0.1, 0.1, g + 2.05, g + 2.1, 0xfff6dc, 't', True); hold(0.5)
for i in range(10):                                              # (a striped awning, its front edge cut in tongues)
    a, b = -1.1 + i * 0.22, -0.88 + i * 0.22; q = (0xf6ecda, RD)[i % 2]; H.face('sheet', [(a, -0.5, g + 2.36), (b, -0.5, g + 2.36), (b, 0.85, g + 2.1), (a, 0.85, g + 2.1)], q, (0, 0.2, 1)); H.face('sheet', [(a, -0.5, g + 2.35), (b, -0.5, g + 2.35), (b, 0.85, g + 2.09), (a, 0.85, g + 2.09)], mixed(q, 0xffcf88, 0.4), (0, -0.2, -1))
    [h.face('sheet', [(a, 0.85, g + 2.1), (b, 0.85, g + 2.1), (b, 0.86, g + 1.99), ((a + b) / 2, 0.86, g + 1.93), (a, 0.86, g + 1.99)], q, (0, s, 0)) for s in (-1, 1)]
[H.face('sheet', [(u, -0.5, g + 2.36), (u, 0.85, g + 2.1), (u, -0.5, g + 2.1)], RD, (s, 0, 0)) for u, s in ((-1.1, -1), (1.1, 1))]; hold(0.4)
h.lathe('metal', -0.5, 0.02, [(0.24, g + 1.03), (0.24, g + 1.24), (0.2, g + 1.25)], 0xd6d8dc, 14); [h.tube('paint', [(-0.66 + i * 0.08, -0.12, g + 1.26), (-0.65 + i * 0.08, 0.02, g + 1.29), (-0.66 + i * 0.08, 0.14, g + 1.26)], 0.025, 0xc0603f, 6) for i in range(5)]; h.box('metal', 0.02, 0.5, -0.2, 0.2, g + 1.03, g + 1.09, 0x4a4c57, 'b'); [h.lathe('paint', 0.1 + i * 0.12, 0.0, [(0.045, g + 1.09), (0.05, g + 1.13), (0.03, g + 1.16)], 0xd9a45e, 7) for i in range(4)]
for u, q in ((0.62, 0xe8b400), (0.72, 0xc8362e), (0.82, 0xe8b400)): h.lathe('paint', u, 0.32, [(0.032, g + 1.03), (0.034, g + 1.17), (0.012, g + 1.2), (0.004, g + 1.25)], q, 7)
hold(0.6); H.box('paint', -0.84, 0.84, 0.455, 0.485, g + 2.34, g + 2.92, 0x3a2c4e, ''); L.word(H, 0, 0.52, g + 2.42, 'HOTSI', 0.42, 0xe04f9a, 'lamp', 'slim', True, 0.1); L.neon(H, 0, 0.5, g + 2.42, 'HOTSI', 0.42, 0xffb3dc, 'slim', 0.016, 0.1); [h.bar('metal', (u, 0.46, g + 2.12), (u, 0.5, g + 2.86), 0.02, 0.02, 0x6b6c75) for u in (-0.55, 0.55)]; L.word(H, 0, 0.43, g + 0.7, 'HOTSIPULJU', 0.15, 0xf8e6c2, 'paint', 'slant')
for i in range(4): L.halo(H, -0.5 + 0.1 * math.sin(i * 2.0), 0.02 + i * 0.03, g + 1.5 + i * 0.22, 0.18 + 0.07 * i, 0.26, 0xfff2e0, 0.06, 14)          # (steam)
L.solid(H, -1.0, 1.0, -0.5, 0.5, g + 2.0); pool(*L.xz(H, 0, 1.3), 3.0, 0xffcf88, 0.42); hold(1.0); h.lathe('metal', 1.3, -0.25, [(0.15, g - 0.05), (0.16, g + 0.5), (0.08, g + 0.6), (0.06, g + 0.68)], 0x6f8f9a, 10); h.lathe('paint', -1.35, 0.55, [(0.16, g - 0.05), (0.2, g + 0.42), (0.17, g + 0.42)], 0x4f8f86, 10)

# ================================================================ the table under the one lamp: what is left of three trips to the grill
tx, tz = at(-9.0, 9.4); T = L.T(tx, tz, DEG + 7); t = T.small(); L.picnic(tx, tz, DEG + 7); g = L.gy(T) + 0.762; hold(0.35)
for u, v, a, q in ((-0.55, 0.1, 0.4, 0xf4ecdc), (0.05, -0.14, 1.9, 0xf4ecdc), (-0.1, 0.16, 0.9, 0xf0dfe6)):         # (greaseproof paper, crumpled up at its edges, half a pie and a sausage in it)
    R = [(u + (0.17 + 0.05 * noise(i, a)) * math.cos(a + i * math.pi / 4), v + (0.13 + 0.04 * noise(i, u)) * math.sin(a + i * math.pi / 4), g + 0.012 + 0.05 * noise(i, v)) for i in range(8)]
    for i in range(8): t.face('sheet', [(u, v, g + 0.006), R[i], R[(i + 1) % 8]], dim(q, 0.9 + 0.14 * (i % 2)), (0, 0, 1))
t.box('paint', -0.62, -0.48, 0.05, 0.14, g + 0.008, g + 0.05, 0xc98a4a, 'b'); t.tube('paint', [(-0.02, -0.17, g + 0.03), (0.06, -0.13, g + 0.035), (0.14, -0.14, g + 0.03)], 0.02, 0xb5563c, 6)
for u, v, q in ((0.18, 0.12, 0xe8b400), (0.25, 0.17, 0xc8362e)): t.lathe('paint', u, v, [(0.03, g), (0.032, g + 0.11), (0.012, g + 0.14), (0.004, g + 0.18)], q, 7)
for u, v in ((0.3, -0.27), (0.74, -0.2), (-0.75, -0.2)): t.lathe('glass', u, v, [(0.03, g), (0.03, g + 0.13), (0.013, g + 0.19), (0.013, g + 0.23)], 0x6b4a2c, 6)
for i, (u, v, a) in enumerate(((0.42, -0.08, 0.3), (0.46, -0.14, 0.8), (0.33, -0.16, -0.4))): c, s = math.cos(a) * 0.05, math.sin(a) * 0.05; t.bar('paint', (u - c, v - s, g + 0.01 + 0.015 * (i % 2)), (u + c, v + s, g + 0.01 + 0.015 * (i % 2)), 0.065, 0.015, (0x3d3a48, 0xe9e4ee, 0xd97a9c)[i])
hold(1.0); L.boombox(*L.xz(T, 0.58, 0.18), DEG + 196, g, 0x9a96a8); L.chair(*at(-7.1, 8.1), DEG + 150, 0xc8564a); L.chair(*at(-11.0, 8.0), DEG + 205, 0x5f9ea8); L.rubbish(*at(-6.9, 11.2)); L.cooler(*at(-11.2, 9.9), DEG + 20)
L.lights([(*at(-9.4, 12.2), 5.5), (*at(-9.6, -9.0), 4.7)], 5.0, 0.7, posts=False, step=0.85, glow=0.13); q = L.T(*at(-9.6, -9.0), DEG); q.small().tube('metal', [(0, 0, L.gy(q) - 0.1), (0.0, 0.0, L.gy(q) + 4.75)], 0.035, 0x9aa1a8, 7); L.post(q, 0, 0, 0.1, 4)          # (a string of bulbs over the way in, from the lamp to the cart)
P = L.T(*at(-9.4, 12.4), DEG + 180); p = P.small(); g = L.gy(P); hold(0.7); P.lathe('wood', 0, 0, [(0.13, g - 0.3), (0.11, g + 3.4), (0.09, g + 6.6)], 0x7d6a5c, 8); hold(0.5); p.tube('metal', [(0, 0.05, g + 5.9), (0, 0.5, g + 6.35), (0, 1.3, g + 6.45), (0, 1.75, g + 6.3)], 0.035, 0x6b6c75, 6); p.lathe('metal', 0, 1.8, [(0.32, g + 6.08), (0.26, g + 6.2), (0.08, g + 6.32), (0.05, g + 6.4)], 0x8b9098, 12)
hold(0.1); p.lathe('lamp', 0, 1.8, [(0.1, g + 5.98), (0.17, g + 6.06), (0.14, g + 6.14)], 0xffe2a8, 10); hold(1.0); L.post(P, 0, 0, 0.16, 6); L.halo(P, 0, 1.85, g + 6.05, 1.2, 1.0, WARM, 0.3, 16); L.pool(*L.xz(P, 0, 2.6), 5.4, 0xffcf88, 0.34, 18)
for i in range(9): a, r, e = i * 2.4, 0.3 + 0.5 * noise(i, 2), 5.6 + 0.7 * noise(i, 5); p.face('milk', [(r * math.cos(a), 1.8 + r * math.sin(a), g + e), (r * math.cos(a) + 0.04, 1.8 + r * math.sin(a), g + e + 0.03), (r * math.cos(a), 1.83 + r * math.sin(a), g + e + 0.05)], 0xfff6dc, (0, 1, 0.3))
hold(0.6)
for i, u in enumerate((-20.6, -14.6, 0.2, 6.6, 12.8)):           # (old poles laid along the foot of the bank, for cars that roll back)
    a, b = (u, 13.2 + 0.25 * noise(i, 1)), (u + 5.6, 13.2 + 0.25 * noise(i, 2)); K.small().tube('wood', [(*a, L.gy(K, *a) + 0.1), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(L.gy(K, *a), L.gy(K, *b)) + 0.12), (*b, L.gy(K, *b) + 0.1)], 0.13, dim(0x8a7564, 0.85 + 0.3 * noise(i, 3)), 7)
q = L.T(*at(-20.4, -8.6), DEG + 118); e = q.small(); g = L.gy(q); e.tube('metal', [(0, 0, g - 0.1), (0.1, 0.0, g + 2.6)], 0.03, 0x9aa1a8, 7); hold(0.45); e.box('paint', -0.21, 0.35, 0.035, 0.055, g + 2.0, g + 2.56, 0x3f74b8, ''); L.word(q, 0.07, 0.06, g + 2.09, 'P', 0.38, 0xf4f0f6, 'paint', 'sans'); e.box('paint', -0.24, 0.36, 0.035, 0.05, g + 1.7, g + 1.94, 0xf0ead8, ''); L.word(q, 0.06, 0.055, g + 1.77, 'ILTAISIN', 0.1, 0x3a3452, 'paint', 'sans'); L.post(q, 0, 0, 0.08, 2.5); hold(1.0)          # (a sign that has been leaned on: parking, "in the evenings")
L.tyres(*at(17.6, 12.0), 3); L.pallets(*at(-6.6, 12.6), DEG + 12, 3)
# a box of tapes somebody has gone through, on two crates before the red one's boot
J = L.T(*at(0.6, 6.9), DEG + 172); j = J.small(); g = L.gy(J); hold(0.45); J.box('paint', -0.42, -0.02, -0.16, 0.16, g, g + 0.28, 0x4f7fa8, 'b'); J.box('paint', 0.02, 0.42, -0.15, 0.17, g, g + 0.28, 0xc8564a, 'b'); J.box('wood', -0.3, 0.3, -0.13, 0.13, g + 0.28, g + 0.3, 0x8a6a4c, 'b')
for u, v, a in ((-0.3, 0, 0), (0.29, 0, 0)): j.box('wood', u, u + 0.012, -0.13, 0.13, g + 0.3, g + 0.38, 0x8a6a4c, 'b')
for s in (-1, 1): j.box('wood', -0.3, 0.3, s * 0.125 - 0.006, s * 0.125 + 0.006, g + 0.3, g + 0.36, 0x8a6a4c, 'b')
for i in range(15): j.box('paint', -0.28 + i * 0.037, -0.262 + i * 0.037, -0.11, -0.01 if i % 4 else 0.02, g + 0.3, g + 0.37 + 0.012 * (i % 3), (0xf4ecdc, 0xd97a9c, 0x3d3a48, 0x8fd0cc, 0xf0c94f)[i * 7 % 5], 'b')
for u, v, a, q in ((0.5, 0.36, 0.4, 0xf4ecdc), (0.2, 0.42, 1.3, 0x3d3a48), (-0.45, 0.4, -0.5, 0xd97a9c)): c, s = 0.05 * math.cos(a), 0.05 * math.sin(a); j.bar('paint', (u - c, v - s, g + 0.02), (u + c, v + s, g + 0.02), 0.065, 0.016, q)
hold(1.0)

L.done()
