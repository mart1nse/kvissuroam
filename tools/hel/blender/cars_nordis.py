"""Nordis, the ice hall's car park on Nordenskiöldinkatu (24 Dec 2026). From about the middle of the 1980s the first Friday cruises ended here: five marks to get in, a
burger, the bonnets up, and along the car park's north edge a strip where one burnt one's tyres, until the place was closed to them in the nineties. The car park lies
there as it did, wide and flat between the street's trees and the hall. What is built is one of those Fridays: the strip with its cloth over the start, a jukebox as tall
as a house beside a burger trailer, tables made of records, the hall's old ice machine in the queue for a burger, a hut at the gate, and the middle left open for sliding.
    <Blender python> tools/hel/blender/cars_nordis.py"""
import math
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from carlife import AMBER, COOL, CYAN, DARK, Life, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, outline

L = Life('cars_nordis', (-1125.0, 7560.0)); R = L.r
A = -31.5; N = L.T(-1125.0, 7560.0, A); P = lambda u, v: L.xz(N, u, v)     # the car park's own frame: u along its north edge, v from the street towards the hall's side
def at(u, v, rel=0): return (*P(u, v), A + rel)                            # (rel: 0 looks away from the street, 90 west, 180 at the street, 270 east)


def tris(g): return [list(t.exterior.coords)[:3] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' for t in constrained_delaunay_triangles(p).geoms]
def plate(T, part, g, v, y, col, s=1, lit=False):
    """A flat shape (u, height) standing in the plane v, seen from +v (s 1) or from behind (s -1)."""
    for t in tris(g): T.face(part, [(p[0], v, y + p[1]) for p in t], col, (0, s, 0), lit)
def rim(T, part, g, v0, v1, y, col):
    """The edge of such a shape, from v0 to v1."""
    c = list(g.exterior.coords); k = 1 if sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(c, c[1:])) > 0 else -1
    for q, r in zip(c, c[1:]): T.face(part, [(q[0], v0, y + q[1]), (r[0], v0, y + r[1]), (r[0], v1, y + r[1]), (q[0], v1, y + q[1])], col, (k * (r[1] - q[1]), 0, k * (q[0] - r[0])))
def disc(F, part, c, r, col, n=12, lit=False, s=1): F.face(part, [(c[0] + r * math.cos(2 * math.pi * i / n), c[1], c[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, (0, s, 0), lit)


# ---- the jukebox: walnut, chrome and light, its records in the round window, the tube's word bent over its head
JX, JZ, JD = at(-39.6, -6.4, 270); T = L.T(JX, JZ, JD); F = T.small(); lo, y = L.foot(T, -1.8, 1.8, -0.8, 0.9); W, C = 1.62, 3.05; hold(0.65)
T.box('metal', -W - 0.14, W + 0.14, -0.78, 0.86, lo - 0.3, y + 0.26, 0x4a3b44, 'b'); shell = unary_union([box(-W, 0.26, W, C), Point(0, C).buffer(W, 8).intersection(box(-W, C - 0.01, W, 9))])
plate(T, 'wood', shell, 0.6, y, lambda u, v, q: mixed(0x8a4a3c, 0x5c2c34, abs(u) / W), 1); plate(T, 'wood', shell, -0.66, y, 0x6a3a38, -1); rim(T, 'wood', shell, -0.66, 0.6, y, 0x7a4038)
arch = [(-1.36, 0.42), (-1.36, 1.0), (-1.36, 1.7), (-1.36, 2.4)] + [(-1.36 * math.cos(math.pi * i / 12), C + 1.36 * math.sin(math.pi * i / 12)) for i in range(13)] + [(1.36, 2.4), (1.36, 1.7), (1.36, 1.0), (1.36, 0.42)]
hold(0.12); shades = (PINK, 0xff9a6a, AMBER, 0xf6e06a, 0x8fe08a, CYAN)
for i, (a, b) in enumerate(zip(arch, arch[1:])): j = min(i, len(arch) - 2 - i); F.tube('lamp', [(a[0], 0.62, y + a[1]), (b[0], 0.62, y + b[1])], 0.145, mixed(shades[min(5, j * 6 // 10)], 0xffffff, 0.2), 8)
hold(0.7)
for i in (1, 3, 5, 8, 11, 14, 16, 18): a, b, c = arch[i - 1], arch[i], arch[min(i + 1, len(arch) - 1)]; d = math.hypot(c[0] - a[0], c[1] - a[1]); e = ((c[0] - a[0]) / d * 0.045, (c[1] - a[1]) / d * 0.045); F.tube('metal', [(b[0] - e[0], 0.62, y + b[1] - e[1]), (b[0] + e[0], 0.62, y + b[1] + e[1])], 0.175, 0xe6e8ea, 8)
F.tube('metal', [(-1.1, 0.63, y + 0.4), (-1.1, 0.63, y + C)] + [(-1.1 * math.cos(math.pi * i / 10), 0.63, y + C + 1.1 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(1.1, 0.63, y + C), (1.1, 0.63, y + 0.4)], 0.05, 0xe6e8ea, 6)
# (the round window: a lit stage, records in their rack, one on the plate under its arm)
hold(0.25); glass = unary_union([Point(0, C).buffer(1.02, 8).intersection(box(-2, C - 0.01, 2, 9)), box(-1.02, C - 0.28, 1.02, C)]); plate(F, 'lamp', glass, 0.612, y, lambda u, v, q: mixed(0xffc58a, 0xff7ab0, min(1, max(0, (q - y - C + 0.3) / 1.3))), 1, True); hold(0.5)
for i in range(11): e = -0.88 + i * 0.075; F.bar('paint', (e, 0.63, y + C - 0.25), (e + 0.03, 0.63, y + C + 0.33 + 0.03 * (i % 3)), 0.035, 0.03, (0x24222b, 0x8f2f4c, 0x24222b, 0x2f5f7a)[i % 4])
disc(F, 'paint', (0.42, 0.632, y + C + 0.2), 0.42, 0x1b1a20, 18); disc(F, 'paint', (0.42, 0.638, y + C + 0.2), 0.36, 0x2f2d36, 18); disc(F, 'paint', (0.42, 0.644, y + C + 0.2), 0.3, 0x1b1a20, 16); disc(F, 'paint', (0.42, 0.65, y + C + 0.2), 0.15, 0xf0708a, 12); disc(F, 'paint', (0.42, 0.656, y + C + 0.2), 0.02, 0xf4ecd8, 6)
F.tube('metal', [(0.9, 0.66, y + C + 0.62), (0.72, 0.67, y + C + 0.6), (0.6, 0.67, y + C + 0.34)], 0.018, 0xe6e8ea, 5); F.box('metal', -1.02, 1.02, 0.6, 0.7, y + C - 0.32, y + C - 0.24, 0xe6e8ea, 'n')
# (the titles, twenty to choose from, and the keys under them)
hold(0.35); T.box('metal', -1.05, 1.05, 0.6, 0.72, y + 1.86, y + 2.66, 0x3d3340, 'n'); hold(0.15); F.face('lamp', [(-1.0, 0.725, y + 1.92), (1.0, 0.725, y + 1.92), (1.0, 0.725, y + 2.6), (-1.0, 0.725, y + 2.6)], 0xffd9a0, (0, 1, 0), True); hold(0.35)
for i in range(4):
    for j in range(5): a, q = -0.97 + i * 0.49, y + 1.945 + j * 0.13; F.box('paint', a, a + 0.46, 0.725, 0.735, q, q + 0.105, 0xf6eedb, 'nwe'); F.box('paint', a, a + 0.46, 0.735, 0.739, q + 0.045, q + 0.058, 0xd0485a, 'nwebt'); F.box('paint', a + 0.05, a + 0.2 + 0.2 * ((i * 7 + j * 3) % 5) / 5, 0.735, 0.739, q + 0.07, q + 0.085, 0x3a3440, 'nwebt'); F.box('paint', a + 0.05, a + 0.16 + 0.2 * ((i * 3 + j * 7) % 5) / 5, 0.735, 0.739, q + 0.017, q + 0.032, 0x3a3440, 'nwebt')
F.box('metal', -1.05, 1.05, 0.6, 0.84, y + 1.7, y + 1.78, 0xe6e8ea, 'n')
for i in range(16): F.box('paint', -0.98 + i * 0.124, -0.98 + i * 0.124 + 0.09, 0.72, 0.82, y + 1.78, y + 1.83, (0xf4ecd8, 0xd0485a)[i in (0, 5, 10, 15)], 'b')
# (its cloth, lit from behind, under a fan of chrome)
hold(0.25); F.face('lamp', [(-1.0, 0.61, y + 0.42), (1.0, 0.61, y + 0.42), (1.0, 0.61, y + 1.62), (-1.0, 0.61, y + 1.62)], lambda u, v, q: mixed(0xff8a5a, 0xc04a86, abs(u)), (0, 1, 0), True); hold(0.7)
for i in range(-5, 6): F.bar('metal', (i * 0.05, 0.64, y + 0.42), (i * 0.195, 0.64, y + 1.62), 0.035, 0.03, 0xe6e8ea)
for i in range(1, 4): F.tube('metal', [(0.34 * i * math.cos(math.pi * k / 8), 0.655, y + 0.42 + 0.36 * i * math.sin(math.pi * k / 8)) for k in range(9)], 0.022, 0xe6e8ea, 5)
F.box('metal', -1.05, 1.05, 0.6, 0.68, y + 0.34, y + 0.42, 0xe6e8ea, 'n'); hold(1.0)
# (ROCK'N'ROLL round its head, on a hoop held by five struts)
RM = 2.12; Q, w = outline("ROCK'N'ROLL", 0.7, 'slim', 0.03, fill=False); hold(0.05); bend = lambda x, q: ((RM + q) * math.sin(x / RM), y + C + (RM + q) * math.cos(x / RM))
for p, n in Q:
    a = (sum(q[0] for q in p) / len(p)) / RM; F.face('lamp', [(bend(q[0], q[1])[0], 0.3 + q[2], bend(q[0], q[1])[1]) for q in p], 0xff8cc6, (n[0] * math.cos(a) + n[1] * math.sin(a), n[2], n[1] * math.cos(a) - n[0] * math.sin(a)), True)
hold(0.6); e = w / RM; F.tube('metal', [((RM - 0.1) * math.sin(e * (i / 9 - 1)), 0.24, y + C + (RM - 0.1) * math.cos(e * (i / 9 - 1))) for i in range(19)], 0.03, 0x4a4b54, 5); [F.bar('metal', (W * 0.97 * math.sin(a), 0.2, y + C + W * 0.97 * math.cos(a)), ((RM - 0.1) * math.sin(a), 0.24, y + C + (RM - 0.1) * math.cos(a)), 0.05, 0.05, 0x4a4b54) for a in (-1.0, -0.5, 0, 0.5, 1.0)]; hold(1.0)
L.halo(T, 0, 0.1, y + C + 1.0, 4.0, 3.3, PINK, 0.3, 18); L.halo(T, 0, 0.75, y + 2.0, 2.3, 2.6, AMBER, 0.12); L.solid(T, -W - 0.14, W + 0.14, -0.78, 0.86, y + 5); jx, jz = L.xz(T, 0, 3.2); L.pool(jx, jz, 5.0, 0xff9a90, 0.42, 18, oval=1.25, deg=JD)

# ---- the burger trailer, a burger on its roof that nobody could finish
BX, BZ, BD = at(-39.2, 1.2, 268); L.trailer(BX, BZ, BD, 'BURGERIT', 0xe7a6a0, 0xf4ead2, AMBER, 5.0); T = L.T(BX, BZ, BD); F = T.small(); y = L.foot(T, -2.5, 2.5, -1.05, 1.05)[1] + 2.76; u, v = -1.72, -0.1; hold(0.45)
F.lathe('paint', u, v, [(0.5, y), (0.6, y + 0.05), (0.62, y + 0.17), (0.56, y + 0.21)], 0xd99a52, 14, cap=False); F.lathe('paint', u, v, [(0.6, y + 0.2), (0.66, y + 0.25), (0.66, y + 0.33), (0.58, y + 0.38)], 0x6a3a2c, 14, cap=False)
F.lathe('paint', u, v, [(0.0, y + 0.42), (0.3, y + 0.405), (0.72, y + 0.36)], 0xf2c14e, 4, cap=False); F.lathe('paint', u, v, [(0.72, y + 0.36), (0.0, y + 0.37)], 0xe0ac3e, 4, cap=False)
for i in range(18): a, b = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18; e = lambda t, i: (0.72 + 0.05 * (i % 2), y + 0.4 + 0.07 * (i % 2)); (r0, q0), (r1, q1) = e(a, i), e(b, i + 1); F.face('sheet', [(u, v, y + 0.45), (u + r0 * math.cos(a), v + r0 * math.sin(a), q0), (u + r1 * math.cos(b), v + r1 * math.sin(b), q1)], 0x86b85a, (0, 0, 1))
F.lathe('paint', u, v, [(0.6, y + 0.46), (0.64, y + 0.55), (0.55, y + 0.78), (0.34, y + 0.94), (0.0, y + 1.0)], 0xe0a050, 14, cap=False)
for i in range(22): a, r = i * 2.4, 0.12 + 0.42 * (i / 22) ** 0.7; F.box('paint', u + r * math.cos(a) - 0.025, u + r * math.cos(a) + 0.025, v + r * math.sin(a) - 0.014, v + r * math.sin(a) + 0.014, y + 1.0 - r * r * 0.62 - 0.01, y + 1.025 - r * r * 0.62, 0xf8ecca, 'b')
F.lathe('metal', u, v, [(0.012, y + 0.9), (0.012, y + 1.42)], STEEL, 5); F.lathe('paint', u, v, [(0.0, y + 1.28), (0.08, y + 1.34), (0.08, y + 1.4), (0.0, y + 1.47)], 0x7a9a4a, 8); hold(1.0)
L.aframe(*at(-35.6, 4.6, 285), [('JUUSTO', 0.12, 0xf6d98a), ('TUPLA', 0.12, 0xffb0c8), ('RANSKIS', 0.11, 0xf4f0e6), ('PIRTELÖ', 0.11, 0xbfe8e4)])

# ---- a guitar of light on a mast, to be seen over the trees' foot from the street and from the far gate
T = L.T(*at(-40.4, 6.6, 262)); F = T.small(); y = L.gy(T); hold(0.6); T.box('concrete', -0.6, 0.6, -0.6, 0.6, y - 0.3, y + 0.35, 0xaaa69e, 'b'); [T.bar('metal', (s * 0.34, 0, y + 0.3), (s * 0.2, 0, y + 7.3), 0.12, 0.12, 0x4a4b54) for s in (-1, 1)]; [F.bar('metal', (-0.34 + 0.02 * i, 0, y + 0.6 + i), (0.33 - 0.02 * i, 0, y + 1.3 + i), 0.05, 0.05, 0x4a4b54) for i in range(4)]; L.post(T, 0, 0, 0.6, 5); hold(1.0)
q = math.radians(-20); body = [(0.0, 0.0), (0.5, 0.05), (0.82, 0.32), (0.84, 0.72), (0.62, 1.06), (0.6, 1.32), (0.78, 1.62), (0.74, 1.96), (0.5, 2.02), (0.3, 1.72), (-0.22, 1.7), (-0.42, 2.1), (-0.74, 2.2), (-0.86, 1.86), (-0.66, 1.42), (-0.68, 1.06), (-0.88, 0.7), (-0.84, 0.3), (-0.5, 0.04), (0.0, 0.0)]
neck = [(-0.1, 1.66), (-0.1, 3.95), (-0.2, 4.05), (-0.28, 4.62), (0.06, 4.8), (0.12, 4.05), (0.1, 3.95), (0.1, 1.66)]; G = 1.4; hung = lambda g: [(G * (a * math.cos(q) - (b - 1.2) * math.sin(q)), y + 6.7 + G * (a * math.sin(q) + (b - 1.2) * math.cos(q))) for a, b in g]
hold(0.35)
for s in (1, -1): [F.face('paint', [(e[0], s * 0.07, e[1]) for e in t], 0x3a2f5c, (0, s, 0)) for g in (body[:-1], neck) for t in tris(Polygon(hung(g)).buffer(0))]
hold(1.0)
for s in (1, -1):
    z = lambda g: [(a, s * 0.13, b) for a, b in hung(g)]; L.tube(T, z(body), CYAN, 0.045, 5); L.tube(T, z(neck), PINK, 0.036, 5); L.tube(T, z([(-0.34, 0.4), (0.34, 0.4)]), AMBER, 0.04, 5); [L.tube(T, z([(-0.3, b), (0.3, b)]), AMBER, 0.05, 5) for b in (0.78, 1.2)]
    [L.tube(T, z([(e, 0.42), (e * 0.8, 4.2)]), WHITE, 0.012, 3) for e in (-0.05, 0.05)]; [L.tube(T, z([(-0.1, b), (0.1, b)]), PINK, 0.014, 3) for b in (2.2, 2.6, 2.95, 3.25, 3.5, 3.72)]; [L.tube(T, z([(-0.26 - 0.01 * i, 4.16 + 0.16 * i), (-0.4 - 0.01 * i, 4.2 + 0.16 * i)]), AMBER, 0.03, 4) for i in range(3)]
L.halo(T, 0.5, 0.0, y + 7.7, 5.2, 7.0, 0x7fa8ff, 0.2, 18); L.pool(*L.xz(T, 0, 2.2), 3.6, 0x9fd8ff, 0.26, oval=1.2)

# ---- tables made of records, a stool of red leather round each
def record(u, v, label, stools=(30, 150, 270), lp=0.62):
    x, z = P(u, v); t = L.T(x, z, 0); f = t.small(); g = L.gy(t); hold(0.4); t.lathe('metal', 0, 0, [(0.3, g), (0.3, g + 0.03), (0.045, g + 0.06), (0.045, g + 0.74)], 0xd2d6da, 12, cap=False); t.lathe('paint', 0, 0, [(lp, g + 0.74), (lp, g + 0.775)], 0x201f26, 20)
    for r, h, c in ((lp * 0.92, 0.777, 0x34323c), (lp * 0.8, 0.779, 0x201f26), (lp * 0.66, 0.781, 0x34323c), (lp * 0.56, 0.783, 0x201f26), (lp * 0.34, 0.785, label), (0.03, 0.787, 0xf4ecd8)): f.lathe('paint', 0, 0, [(r, g + h), (0.0, g + h + 0.0005)], c, 16, cap=False)
    for a in stools: a = math.radians(a); p, q = 0.98 * math.cos(a), 0.98 * math.sin(a); f.lathe('metal', p, q, [(0.18, g), (0.18, g + 0.025), (0.03, g + 0.05), (0.03, g + 0.45), (0.17, g + 0.47), (0.17, g + 0.5)], 0xd2d6da, 10, cap=False); f.lathe('paint', p, q, [(0.18, g + 0.5), (0.19, g + 0.55), (0.14, g + 0.59), (0.0, g + 0.6)], 0xc8465a, 10, cap=False)
    e = g + 0.788; f.lathe('paint', 0.12, -0.3, [(0.03, e), (0.032, e + 0.12), (0.01, e + 0.17), (0.0, e + 0.19)], 0xd0412f, 7, cap=False); f.lathe('paint', 0.2, -0.27, [(0.03, e), (0.032, e + 0.12), (0.01, e + 0.17), (0.0, e + 0.19)], 0xe8b93a, 7, cap=False)
    for i, a in enumerate(stools[:2]):                                   # (a tray with what is left on it, a cup with its straw)
        a = math.radians(a + 8); p, q = 0.4 * math.cos(a), 0.4 * math.sin(a); f.box('paint', p - 0.15, p + 0.15, q - 0.1, q + 0.1, e, e + 0.012, (0xe08a4a, 0x7fb8b0)[i], 'b'); f.lathe('paint', p + 0.09, q, [(0.03, e + 0.012), (0.042, e + 0.14)], 0xf4ecd8, 8); f.bar('paint', (p + 0.09, q, e + 0.1), (p + 0.12, q + 0.02, e + 0.24), 0.008, 0.008, 0xd0485a)
        if i == 0: f.box('paint', p - 0.12, p - 0.02, q - 0.06, q + 0.05, e + 0.012, e + 0.05, 0xf1e2c4, 'b'); [f.bar('paint', (p - 0.1 + 0.02 * k, q - 0.03, e + 0.04), (p - 0.11 + 0.024 * k, q + 0.05, e + 0.075), 0.011, 0.011, 0xeec04e) for k in range(4)]
    hold(1.0); L.post(t, 0, 0, 0.5, 0.8)
for u, v, c, s in ((-34.6, -6.6, 0xf0708a, (20, 140, 255)), (-32.4, -2.6, 0x7fd0cc, (60, 190, 300)), (-34.9, 0.9, 0xf2c14e, (0, 110))): record(u, v, c, s)
L.lights([P(-38.2, -10.6), P(-30.0, -7.6), P(-30.2, 3.6), P(-38.0, 6.0)], h=4.1, sag=0.6); L.speakers(*at(-38.9, -9.6, 262), 3)
L.rubbish(*P(-36.9, 4.1), 0xd9605a); L.rubbish(*P(-31.0, -9.4), 0x6f8f9f)
for i in range(16):                                                      # (what missed the bins: cups, papers, a tray)
    a = R.uniform(0, 6.3); r = R.uniform(0.45, 1.6); u, v = ((-36.9, 4.1), (-31.0, -9.4))[i % 2]; x, z = P(u + r * math.cos(a), v + r * math.sin(a)); f = L.T(x, z, R.uniform(0, 360)).small(); g = M.ground(x, z); hold(0.4)
    f.box('paint', -0.06, 0.06, -0.045, 0.045, g + 0.004, g + 0.03, (0xf4ecd8, 0xe8c56a, 0xd9605a)[i % 3], 'b') if i % 3 else f.tube('paint', [(-0.05, 0, g + 0.045), (0.07, 0, g + 0.045)], 0.04, 0xf4ecd8, 7); hold(1.0)

# ---- the hall's ice machine: its driver had seen the light from the gate
x, z, d = at(-35.4, 9.6, 118); T = L.T(x, z, d); F = T.small(); y = L.gy(T); ice, red = 0xd9e8ee, 0xcf4f55; hold(0.55)
T.box('metal', -0.78, 0.78, -1.9, 1.75, y + 0.34, y + 0.62, 0x4a4b54, ''); T.box('paint', -0.95, 0.95, -0.55, 1.9, y + 0.62, y + 1.12, ice, ''); T.box('paint', -0.95, 0.95, -1.75, -0.55, y + 0.62, y + 1.0, ice, ''); T.box('paint', -0.957, 0.957, -1.757, 1.907, y + 0.78, y + 0.9, red, 'bt')
S = [(0.15, 1.12), (1.98, 1.12), (2.12, 1.4), (1.95, 2.02), (0.35, 2.02), (0.15, 1.8)]                  # (the snow tank before him)
for s in (-1, 1): F.face('paint', [(s * 0.93, a, y + b) for a, b in S], ice, (s, 0, 0))
for (a, b), (c, e) in zip(S, S[1:] + S[:1]): F.face('paint', [(-0.93, a, y + b), (0.93, a, y + b), (0.93, c, y + e), (-0.93, c, y + e)], ice, (0, e - b, a - c))
F.box('metal', -0.86, 0.86, 0.42, 1.88, y + 2.02, y + 2.05, 0x9fb4bd, 'b'); F.box('paint', -0.4, 0.4, -1.6, -1.1, y + 1.0, y + 1.3, 0x3a3f4c, 'b'); F.box('paint', -0.27, 0.27, -1.5, -1.05, y + 1.3, y + 1.42, red, 'b'); F.box('paint', -0.27, 0.27, -1.62, -1.5, y + 1.38, y + 1.85, red, 'b')
F.bar('metal', (0, -0.1, y + 1.1), (0, -0.5, y + 1.72), 0.05, 0.05, DARK); F.tube('metal', [(0.2 * math.cos(2 * math.pi * i / 10), -0.5 - 0.07 * math.sin(2 * math.pi * i / 10), y + 1.74 + 0.18 * math.sin(2 * math.pi * i / 10)) for i in range(11)], 0.018, 0x24222b, 5)
for s in (-1, 1):
    for q in (-1.2, 1.15):                                               # (a wheel: its tread, its face, its hub)
        W = [(q + 0.42 * math.cos(2 * math.pi * i / 14), y + 0.42 + 0.42 * math.sin(2 * math.pi * i / 14)) for i in range(15)]; F.face('paint', [(s * 0.99, a, b) for a, b in W[:14]], RUBBER, (s, 0, 0)); F.face('metal', [(s * 1.0, q + 0.52 * (a - q), y + 0.42 + 0.52 * (b - y - 0.42)) for a, b in W[:14]], 0xe6e8ea, (s, 0, 0))
        [F.face('paint', [(s * 0.7, *a), (s * 0.99, *a), (s * 0.99, *b), (s * 0.7, *b)], RUBBER, (0, a[0] + b[0] - 2 * q, a[1] + b[1] - 2 * y - 0.84)) for a, b in zip(W, W[1:])]
T.box('paint', -1.08, 1.08, -2.75, -2.0, y + 0.06, y + 0.52, dim(ice, 0.94), ''); F.box('metal', -1.1, 1.1, -2.78, -2.7, y + 0.02, y + 0.12, STEEL, ''); [F.bar('metal', (s * 0.6, -1.8, y + 0.66), (s * 0.6, -2.2, y + 0.5), 0.09, 0.09, 0x4a4b54) for s in (-1, 1)]; F.face('sheet', [(-1.02, -2.78, y + 0.12), (1.02, -2.78, y + 0.12), (1.02, -2.98, y + 0.01), (-1.02, -2.98, y + 0.01)], 0x3f6f9a, (0, -1, 0.4))
hold(0.15); F.lathe('lamp', 0.7, -1.65, [(0.07, y + 1.0), (0.07, y + 1.14), (0.0, y + 1.2)], 0xffa23a, 8); [F.box('lamp', *sorted((s * 0.55, s * 0.8)), 1.9, 1.915, y + 0.95, y + 1.07, 0xffe9bd, 'n') for s in (-1, 1)]; hold(1.0); L.halo(T, 0.7, -1.65, y + 1.12, 0.9, 0.9, AMBER, 0.35)
for s in (90, -90): t = L.T(*L.xz(T, 0.94 if s < 0 else -0.94, 1.08), d + s); L.word(t.small(), 0, 0.012, y + 1.34, 'JÄÄ', 0.42, 0x3f7fa8)
F.box('paint', 0.3, 0.62, 0.7, 0.92, y + 2.05, y + 2.065, 0xe08a4a, 'b'); F.lathe('paint', 0.5, 0.8, [(0.035, y + 2.065), (0.048, y + 2.22)], 0xf4ecd8, 8); L.solid(T, -1.05, 1.05, -2.75, 2.05, y + 2)

# ---- the strip: two lanes along the trees, a cloth over their start, tyres and cones, rubber laid thick, light from two masts
V0, V1, V2 = -26.6, -22.0, -17.0; L.banner(P(-15.0, V0 - 0.6), P(-15.0, V2 + 0.3), 4.3, 'BURNIKUJA', 0.95, 0xf4ecd8, 0xc0405a, 0.35)
L.bunting([(*P(-15.0, V0 - 0.6), 4.2), (*P(-7.0, V2 + 0.4), 1.25)], posts=False, sag=0.3); L.bunting([P(-7.0 + 9.4 * i, V2 + 0.4) for i in range(5)], h=1.2, sag=0.22, cols=(RED, WHITE))
for i in range(5): L.tyres(*P(-7.0 + 9.4 * i, V2 + 0.9), 3 + (i * 2) % 3)
for u in (-11, 2, 16, 33): L.tyres(*P(u, V0 - 1.3), 4 if u % 2 else 3)
L.cones([P(-13.0 + 6.2 * i, V1 + 0.1 * (-1) ** i) for i in range(9)]); L.flood(*at(-17.4, V2 + 1.6, 205), 8.5, 2, COOL, 9.0, 0.3); L.flood(*at(35.0, V2 + 1.2, 158), 8.5, 2, 0xffd9b0, 9.0, 0.3)
for v, q in ((-24.3, 3), (-19.5, 4)):
    for i in range(q): a = R.uniform(-15, -9) + i * R.uniform(2.5, 5); b = min(41, a + R.uniform(14, 34)); L.burn(P(a, v + R.uniform(-0.7, 0.7)), P(b, v + R.uniform(-0.9, 0.9)), R.uniform(-0.9, 0.9), dark=R.uniform(0.3, 0.45))
for i in range(26):                                                      # (crumbs of rubber, a torn tread)
    x, z = P(R.uniform(-10, 30), R.uniform(V0, V2)); f = L.T(x, z, R.uniform(0, 360)).small(); g = M.ground(x, z); q = R.uniform(0.02, 0.05); f.box('paint', -q * 1.6, q * 1.6, -q, q, g, g + q, 0x2b2930, 'b')
x, z = P(24.5, V2 - 0.6); f = L.T(x, z, 40).small(); g = M.ground(x, z); [f.face('sheet', [(a, -0.09, h), (b, -0.09, k), (b, 0.09, k), (a, 0.09, h)], 0x2f2d35, (0, 0, 1)) for (a, h), (b, k) in zip(*(lambda s: (s, s[1:]))([(-0.6, g + 0.02), (-0.35, g + 0.1), (-0.1, g + 0.05), (0.2, g + 0.16), (0.5, g + 0.03)]))]
for x, z, r in ((*P(9, 4), 4.6), (*P(-14, 12), 4.0), (*P(22, 15), 3.8)): L.donut(x, z, r, R.uniform(1.3, 2.2), R.uniform(0, 6), dark=0.4)
L.burn(P(-4, 26), P(30, -6), 5.0, dark=0.46); L.burn(P(28, 22), P(-20, 1), -4.0, dark=0.5)

# ---- the gate: a hut, a pole that is up, five marks
HX, HZ, HD = at(8.6, 35.6, 270); T = L.T(HX, HZ, HD); F = T.small(); lo, y = L.foot(T, -1.1, 1.1, -0.95, 0.95); a, b, top = 1.05, 0.9, y + 2.35; col = 0xf0dcb0; hold(0.65)
T.box('concrete', -a - 0.1, a + 0.1, -b - 0.1, b + 0.1, lo - 0.2, y + 0.1, 0xaaa69e, 'b'); T.box('boards', -a, a, -b, b, y + 0.1, top, col, 'bs'); T.box('boards', -a, a, b - 0.05, b, y + 0.1, y + 1.05, col, 'b'); T.box('boards', -a, a, b - 0.05, b, y + 1.95, top, col, ''); [T.box('boards', *sorted((s * a, s * 0.7)), b - 0.05, b, y + 1.05, y + 1.95, col, 'bt') for s in (-1, 1)]
T.box('paint', -a - 0.012, a + 0.012, -b - 0.012, b + 0.012, y + 0.1, y + 0.45, 0xc05a62, 'b'); T.box('metal', -a - 0.25, a + 0.25, -b - 0.2, b + 0.4, top, top + 0.1, 0xc05a62, ''); hold(0.25); T.face('lamp', [(-0.7, b - 0.7, y + 0.95), (0.7, b - 0.7, y + 0.95), (0.7, b - 0.7, y + 1.95), (-0.7, b - 0.7, y + 1.95)], lambda u, v, q: mixed(0xe0a266, 0xffe6bd, min(1, max(0, (q - y - 1.0) / 0.8))), (0, 1, 0), True); hold(0.6)
for e, o in ((-0.7, 1), (0.7, -1)): T.face('boards', [(e, b - 0.7, y + 0.95), (e, b, y + 0.95), (e, b, y + 1.95), (e, b - 0.7, y + 1.95)], 0xd8b080, (o, 0, 0))
T.box('wood', -0.78, 0.78, b - 0.7, b + 0.25, y + 1.0, y + 1.05, WOOD, ''); F.box('paint', -0.5, -0.12, b - 0.35, b - 0.05, y + 1.05, y + 1.2, 0x5a7a68, 'b'); F.box('metal', -0.36, -0.26, b - 0.05, b - 0.04, y + 1.1, y + 1.14, 0xe3c46a, 'n'); [F.lathe('metal', 0.1 + 0.07 * i, b + 0.08, [(0.03, y + 1.05), (0.03, y + 1.06 + 0.015 * (i % 3))], 0xd8c07a, 8) for i in range(4)]; F.lathe('paint', 0.5, b - 0.3, [(0.05, y + 1.05), (0.05, y + 1.17)], 0xe9e4d6, 8)
for s, words in ((0, (('SISÄÄN', 0.34), ('5 MK', 0.46))), (180, (('HYVÄÄ', 0.34), ('YÖTÄ', 0.4)))):                 # (a board on its roof, lit, read by who comes and by who goes)
    t = L.T(*L.xz(T, 0, 0), A + s); hold(0.5); q = top + 0.18; t.box('metal', -1.0, 1.0, 0.0, 0.12, q, q + 1.12, 0x3f3550, 'n'); hold(1.0); L.word(t.small(), 0, 0.132, q + 0.66, words[0][0], words[0][1], 0xfff0d0, 'lamp', lit=True); L.word(t.small(), 0, 0.132, q + 0.1, words[1][0], words[1][1], (0xff9ac0, 0x9fe6e0)[s > 0], 'lamp', lit=True); L.tube(t, [(-0.95, 0.14, q + 0.05), (0.95, 0.14, q + 0.05), (0.95, 0.14, q + 1.07), (-0.95, 0.14, q + 1.07), (-0.95, 0.14, q + 0.05)], (PINK, CYAN)[s > 0])
[F.bar('metal', (u, v, top + 0.05), (u, v, top + 0.3), 0.06, 0.06, DARK) for u in (-0.05, 0.05) for v in (-0.7, 0.7)]; t = L.T(*L.xz(T, -a - 0.013, 0), A).small(); hold(0.4); t.box('wood', -0.55, 0.55, -0.02, 0.02, y + 0.85, y + 1.95, 0x5a4034, 'n'); t.box('paint', -0.5, 0.5, 0.02, 0.03, y + 0.9, y + 1.9, 0xf0c65a, 'n'); hold(1.0)
[L.word(t, 0, 0.036, y + e, word, h, c) for word, e, h, c in (('CRUISING', 1.62, 0.17, 0xa8325a), ('KUUN EKA', 1.36, 0.12, 0x3a3048), ('PERJANTAI', 1.17, 0.13, 0x3a3048), ('KLO 20', 0.96, 0.12, 0xa8325a))]
L.solid(T, -a, a, -b, b, top); L.pool(*L.xz(T, 0, b + 1.5), 2.7, WARM, 0.4, oval=1.2, deg=HD)
t = L.T(*P(10.3, 33.6), HD); f = t.small(); g = L.gy(t); hold(0.6); t.box('metal', -0.14, 0.14, -0.14, 0.14, g - 0.1, g + 1.05, 0x5a5f6a, 'b'); L.post(t, 0, 0, 0.25, 1.1); q0 = (0.0, 0.0, g + 0.95); d = (0.0, 0.26, 0.966)
for i in range(9): f.bar('paint', tuple(p + e * (i * 0.55 - 0.5) for p, e in zip(q0, d)), tuple(p + e * (i * 0.55 + 0.05) for p, e in zip(q0, d)), 0.07, 0.07, (0xf4f0e6, 0xd0485a)[i % 2])
hold(1.0); f.box('concrete', -0.17, 0.17, -0.32, 0.02, g + 0.25, g + 0.5, 0x8f8a84); L.cones([P(17.6, 31.0 + 2.6 * i) for i in range(4)] + [P(11.2, 39.6), P(11.0, 42.2)]); L.chair(*at(6.6, 37.6, 300), 0x7f9a6a); L.barrel(*P(6.0, 33.0))

# ---- a goal somebody carried over from the hall, sticks and a ball
T = L.T(*at(-24.2, 21.5, 250)); F = T.small(); y = L.gy(T); w, h, dp = 0.92, 1.22, 0.75; hold(0.4)
F.tube('paint', [(-w, 0, y), (-w, 0, y + h), (w, 0, y + h), (w, 0, y)], 0.032, 0xd0403c, 7); F.tube('paint', [(-w, 0, y + 0.02), (-w * 0.9, -dp, y + 0.02), (w * 0.9, -dp, y + 0.02), (w, 0, y + 0.02)], 0.022, 0xd0403c, 5); F.tube('paint', [(-w * 0.9, -dp, y + 0.02), (-w * 0.8, -0.35, y + h), (w * 0.8, -0.35, y + h), (w * 0.9, -dp, y + 0.02)], 0.018, 0xd0403c, 5)
for i in range(9): e = (i / 8 * 2 - 1); F.bar('sheet', (e * w * 0.9, -dp, y + 0.03), (e * w * 0.8, -0.35, y + h), 0.008, 0.008, 0xf4f0e6, skip='az'); F.bar('sheet', (e * w * 0.8, -0.35, y + h), (e * w, 0, y + h), 0.008, 0.008, 0xf4f0e6, skip='az')
for i in range(1, 7): e = i / 7; q = (-dp + (dp - 0.35) * e, y + h * e); k = w * (0.9 - 0.1 * e); F.bar('sheet', (-k, q[0], q[1]), (k, q[0], q[1]), 0.008, 0.008, 0xf4f0e6, skip='az'); [F.bar('sheet', (s * k, q[0], q[1]), (s * w, 0, q[1]), 0.008, 0.008, 0xf4f0e6, skip='az') for s in (-1, 1)]
def stick(p, q, col): F.bar('wood', p, q, 0.022, 0.032, col); dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy) or 1; e = (p[0] - dx / l * 0.05 + dy / l * 0.28, p[1] - dy / l * 0.05 - dx / l * 0.28, y + 0.05); F.bar('paint', (p[0], p[1], y + 0.05), e, 0.02, 0.07, 0x2b2930)
stick((-1.05, 0.35, y + 0.05), (-0.92, 0.0, y + 1.42), 0xd9a86a); stick((0.6, 1.1, y + 0.03), (1.6, 1.9, y + 0.04), 0xc8453e); stick((-0.2, 2.1, y + 0.03), (-1.2, 2.7, y + 0.04), 0x3f6f9a); F.lathe('paint', 0.35, -0.3, [(0.0, y), (0.033, y + 0.03), (0.0, y + 0.066)], 0xf08a3a, 7, cap=False); F.lathe('paint', 0.1, 1.7, [(0.038, y), (0.038, y + 0.026)], 0x1f1e25, 9); hold(1.0)
L.S.wall(L.xz(T, -w, 0.0), L.xz(T, w, 0.0), top=y + h, both=True)

# ---- the cars
def car(u, v, rel, what, crook=2.0): x, z, d = at(u, v, rel + R.uniform(-crook, crook)); L.car(x, z, d, what); return x, z, d
def hood(u, v, rel, what, col, prof, half, rear, kind, up=58, stripe=None):
    """A car with its bonnet up: the lid on its hinge and prop, the engine's place dark over the shut one, what lies in it; prof: the bonnet's own line [(forward, height)] from nose to hinge."""
    x, z, d = car(u, v, rel, what, 0); T = L.T(x, z, d); F = T.small(); G = lambda q: L.gy(T, 0, q); hold(0.5); f0, f1 = prof[0][0], prof[-1][0]
    def H(q):
        for (a, b), (c, e) in zip(prof, prof[1:]):
            if c <= q <= a: return b + (e - b) * (a - q) / (a - c)
        return prof[-1][1]
    S = [f0 + (f1 - f0) * i / 4 for i in range(5)]
    for p, q in zip(S, S[1:]): F.face('metal', [(-half, p, G(p) + H(p) + 0.03), (half, p, G(p) + H(p) + 0.03), (half, q, G(q) + H(q) + 0.03), (-half, q, G(q) + H(q) + 0.03)], 0x24232a, (0, 0, 1)); [F.face('paint', [(s * half, p, G(p) + H(p) - 0.03), (s * half, q, G(q) + H(q) - 0.03), (s * half, q, G(q) + H(q) + 0.045), (s * half, p, G(p) + H(p) + 0.045)], dim(col, 0.8), (s, 0, 0)) for s in (-1, 1)]
    e = lambda q: G(q) + H(q) + 0.03; m = (f0 + f1) / 2; F.box('metal', -half * 0.7, half * 0.7, f0 - 0.14, f0 - 0.06, e(f0 - 0.1), e(f0 - 0.1) + 0.06, 0x3a3a42, 'b')
    if kind == 'v8':
        F.box('metal', -0.17, 0.17, m - 0.32, m + 0.3, e(m) - 0.03, e(m) + 0.05, 0x8f959c, 'b'); [F.bar('metal', (s * 0.27, m - 0.33, e(m - 0.33) + 0.045), (s * 0.27, m + 0.31, e(m + 0.31) + 0.045), 0.15, 0.09, 0xe2e4e6) for s in (-1, 1)]
        F.lathe('metal', 0, m, [(0.2, e(m) + 0.05), (0.21, e(m) + 0.06), (0.21, e(m) + 0.1), (0.2, e(m) + 0.12), (0.03, e(m) + 0.125), (0.0, e(m) + 0.15)], 0xf0f1f2, 16, cap=False)
        for s in (-1, 1): [F.tube('metal', [(s * 0.35, m - 0.24 + 0.16 * i, e(m) + 0.06), (s * 0.46, m - 0.24 + 0.16 * i, e(m) + 0.03), (s * 0.5, m - 0.24 + 0.16 * i, e(m) - 0.02)], 0.022, 0xd9b48a, 5) for i in range(4)]; [F.tube('paint', [(s * 0.22, m - 0.24 + 0.16 * i, e(m) + 0.1), (s * 0.12, m - 0.2 + 0.12 * i, e(m) + 0.09), (0.0, m - 0.36, e(m) + 0.08)], 0.008, 0xe0b24a, 3) for i in range(4)]
    else:
        F.bar('metal', (0.08, m - 0.36, e(m - 0.36) + 0.04), (0.08, m + 0.3, e(m + 0.3) + 0.04), 0.2, 0.1, 0xb9bec4); F.box('paint', 0.03, 0.13, m - 0.2, m + 0.16, e(m) + 0.09, e(m) + 0.105, 0xc8453e, 'b'); F.lathe('paint', 0.46, m + 0.12, [(0.13, e(m) - 0.02), (0.13, e(m) + 0.1), (0.05, e(m) + 0.12)], 0x2f2f37, 12); F.tube('paint', [(0.4, m, e(m) + 0.05), (0.3, m - 0.2, e(m) + 0.09), (0.16, m - 0.26, e(m) + 0.07)], 0.04, 0x33323b, 6)
        [F.tube('metal', [(-0.04, m - 0.28 + 0.17 * i, e(m) + 0.05), (-0.2, m - 0.26 + 0.17 * i, e(m) + 0.06), (-0.3, m - 0.05, e(m) + 0.02)], 0.024, 0xa89a8c, 5) for i in range(4)]
    F.box('paint', -half + 0.1, -half + 0.34, f1 + 0.2, f1 + 0.4, e(f1 + 0.3) - 0.03, e(f1 + 0.3) + 0.09, 0x33343c, 'b'); [F.lathe('metal', -half + 0.17 + 0.1 * i, f1 + 0.24, [(0.012, e(f1 + 0.3) + 0.09), (0.012, e(f1 + 0.3) + 0.11)], (0xd0485a, 0xb9bcc2)[i], 6) for i in range(2)]; [F.lathe('metal', s * (half - 0.14), m + 0.1, [(0.1, e(m) - 0.02), (0.08, e(m) + 0.04), (0.03, e(m) + 0.05)], 0x5a5c66, 10) for s in (-1, 1)]
    F.lathe('paint', half - 0.2, f0 - 0.3, [(0.07, e(f0 - 0.3)), (0.07, e(f0 - 0.3) + 0.08), (0.03, e(f0 - 0.3) + 0.1)], 0xf0ece0, 8); F.tube('paint', [(-0.3, f0 - 0.1, e(f0 - 0.1) + 0.05), (-0.2, f0 - 0.3, e(f0 - 0.3) + 0.09), (-0.05, m + 0.3, e(m + 0.3) + 0.05)], 0.026, 0x2b2a31, 6)
    c, s = math.cos(math.radians(up)), math.sin(math.radians(up)); n = f0 - f1; hy = G(f1) + H(f1) + 0.045; Q = lambda t, o: (f1 + 0.02 + n * t * c - o * s, hy + n * t * s + o * c)              # (the lid: t along it from the hinge, o out of its painted face)
    for o, k, part in ((0.0, 1, 'paint'), (-0.035, -1, 'paint')):
        for i in range(3): (a, b), (p, q) = Q(i / 3, o + 0.02 * math.sin(math.pi * i / 3)), Q((i + 1) / 3, o + 0.02 * math.sin(math.pi * (i + 1) / 3)); F.face(part, [(-half, a, b), (half, a, b), (half, p, q), (-half, p, q)], col if k > 0 else dim(col, 0.55), (0, -k * s, k * c))
        if stripe and k > 0: [F.face('paint', [(u0, a, b), (u1, a, b), (u1, p, q), (u0, p, q)], stripe, (0, -s, c)) for u0, u1 in ((-0.33, -0.05), (0.05, 0.33)) for i in range(3) for (a, b), (p, q) in [(Q(i / 3, o + 0.006 + 0.02 * math.sin(math.pi * i / 3)), Q((i + 1) / 3, o + 0.006 + 0.02 * math.sin(math.pi * (i + 1) / 3)))]]
    for g in (-1, 1): (a, b), (p, q), (r, t), (k, l) = Q(0, 0), Q(1, 0), Q(1, -0.035), Q(0, -0.035); F.face('paint', [(g * half, a, b), (g * half, p, q), (g * half, r, t), (g * half, k, l)], dim(col, 0.8), (g, 0, 0))
    (p, q), (r, t) = Q(1, 0), Q(1, -0.035); F.face('paint', [(-half, p, q), (half, p, q), (half, r, t), (-half, r, t)], dim(col, 0.9), (0, c, s)); [F.bar('paint', (u0, *Q(0.08, -0.045)), (u1, *Q(0.92, -0.045)), 0.05, 0.03, dim(col, 0.42)) for u0, u1 in ((-half * 0.8, -0.1), (half * 0.8, 0.1), (-half * 0.85, -half * 0.85), (half * 0.85, half * 0.85))]
    F.bar('metal', (half - 0.06, f0 - 0.35, e(f0 - 0.35)), (half - 0.12, *Q(0.62, -0.04)), 0.014, 0.014, 0xd9dcdf); hold(1.0); L.solid(T, -0.94, 0.94, -rear, f0 + 0.17, G(0) + 1.3); return T


T = hood(-26.6, -11.0, 232, 'mustang #17402a', 0x17402a, [(2.17, 0.885), (1.85, 0.93), (1.2, 0.975), (0.66, 0.995)], 0.74, 2.42, 'v8', 60, 0xe6e4dc)
F = T.small(); y = L.gy(T, 1.7, 2.0); hold(0.45); F.box('paint', 1.4, 1.85, 1.75, 2.0, y, y + 0.22, 0xc8453e, 'b'); F.box('metal', 1.42, 1.83, 1.77, 1.98, y + 0.22, y + 0.25, 0x8a8f98, 'b'); F.bar('metal', (1.45, 1.87, y + 0.38), (1.8, 1.87, y + 0.38), 0.025, 0.025, DARK); [F.bar('metal', (u, 1.87, y + 0.24), (u, 1.87, y + 0.38), 0.02, 0.02, DARK) for u in (1.46, 1.79)]
[F.bar('metal', (1.25 + 0.09 * i, 2.2, y + 0.012), (1.28 + 0.09 * i, 2.42 + 0.03 * i, y + 0.012), 0.022, 0.012, 0xc9ccd2) for i in range(4)]; F.face('sheet', [(1.6, 2.2, y + 0.01), (1.95, 2.25, y + 0.015), (1.9, 2.55, y + 0.01), (1.58, 2.48, y + 0.02)], 0xb8574a, (0, 0, 1)); hold(1.0)
T = hood(-27.4, 13.6, 300, 'volvo240 #6b1a1c', 0x6b1a1c, [(2.06, 0.865), (1.5, 0.915), (0.88, 0.96)], 0.7, 2.55, 'four', 66); L.chair(*L.xz(T, -1.75, 2.3), A + 300 + 215, 0x5f9ea8); L.cooler(*L.xz(T, -2.2, 1.5), 20); L.drums(*L.xz(T, 2.3, 1.2), 0, 1, (0x5a86a8,))
car(-20.6, -24.4, 270, 'volvo240 #14233f'); car(-20.9, -19.5, 270, 'mustang #8f1216')
for u, c in ((-10.6, 'w123 #d8c59c'), (-7.5, 'saab900 #5a0a10'), (-1.4, 'belair #a3161c'), (2.0, 'amazon #9fb6c4'), (5.0, 'lada #d09a34'), (14.2, 'volvo240 ~9aa2aa'), (17.2, 'kupla #7fa6c2'), (20.4, 'w123 #23392c'), (28.8, 'belair #0d0d0f')): car(u, -11.6 + R.uniform(-0.35, 0.35), 180, c, 3.0)
for u, c in ((-19.6, 'belair #7fa9c4'), (-16.2, 'kupla #e4dfcf'), (-13.0, 'saab900 #0b0c0e'), (-9.8, 'datsun100a #d8a13a'), (-3.4, 'w123 #e8e6dc'), (-0.3, 'lada #a8201a'), (2.9, 'volvo240 #e6e4dc')): car(u, 30.6 + R.uniform(-0.3, 0.3), 180, c, 2.5)
for u, v, r, c in ((33.2, 4.6, 78, 'belair #2f9c9a'), (32.2, 9.6, 118, 'hiace #9a6a3c'), (28.6, 13.0, 160, 'saab900 ~4a4d50')): car(u, v, r, c)
for u, v, r, c in ((-9.2, -15.6, 170, 0xc97a8a), (-4.6, -15.2, 188, 0x5f9ea8), (-3.6, -15.5, 172, 0xd9a24a), (9.4, -15.3, 186, 0x8f7ab8), (10.6, -15.6, 170, 0x5f9ea8), (24.4, -15.2, 182, 0xc97a8a)): L.chair(*at(u, v, r), c)
L.cooler(*P(-2.6, -15.1), 40); L.boombox(*P(10.0, -14.4), A + 190); L.reel(*P(27.4, 7.6)); L.boombox(*P(27.4, 7.6), 60, M.ground(*P(27.4, 7.6)) + 0.72); L.chair(*at(26.2, 6.4, 320), 0xd9a24a); L.chair(*at(26.0, 9.0, 235), 0x5f9ea8); L.bike(*at(25.2, 28.6, 200)); L.bike(*at(26.4, 28.8, 194), 0x3f4350, long=0.25)
L.done()
