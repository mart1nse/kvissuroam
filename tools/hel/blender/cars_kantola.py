"""Kantola, Hämeenlinna's event park where the sawmill stood, by the lake Vanajavesi (24 Dec 2026): the August weekend that ends the town's cruising summer. On
Friday a drive-in film, on Saturday the burnouts, on Sunday the swap meet; here all three stand on the gravel at once. The screen hangs on scaffolding over two
containers, its back to Puusepänkatu and the sunset behind it; the film is a road at dusk, drawn here.
    <Blender python> tools/hel/blender/cars_kantola.py"""
import math

from shapely import constrained_delaunay_triangles as cut
from shapely.geometry import Point, Polygon, box as rect

from carlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, STEEL, WARM, WHITE, WOOD, dim, hold, mixed

L = Life('cars_kantola', (3840.0, 2142.0), 'hml')
at = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
D, C = -38.7, (3812.0, 2111.0)                                      # the screen: the way it runs, its middle on the ground
F = lambda e, d: (C[0] + e * math.cos(math.radians(D)) - d * math.sin(math.radians(D)), C[1] + e * math.sin(math.radians(D)) + d * math.cos(math.radians(D)))      # e along it, d before it

# ---- the film: a summer night's road, drawn 12 by 5.4 and shown K times that, a layer over a layer
W, H, K, Y0 = 12.0, 5.4, 1.42, 3.2; T = L.T(*C, D); g = L.gy(T); HZ = 2.35; S = lambda u, v, y: (u * K, v, g + Y0 + y * K)


def film(v, shape, col):
    for t in cut(shape).geoms: T.face('lamp', [S(p[0], v, p[1]) for p in list(t.exterior.coords)[:3]], col, (0, 1, 0), True)


def ramp(*stops):
    def c(u, v, y):
        t = (y - g - Y0) / K
        for (a, p), (b, q) in zip(stops, stops[1:]):
            if t <= b: return mixed(p, q, max(0, (t - a) / (b - a)))
        return stops[-1][1]
    return c


hold(0.12); full = rect(-W / 2, 0, W / 2, H); sky = [(HZ, 0xffc27c), (HZ + 0.7, 0xf79a83), (HZ + 1.6, 0xc9719c), (H, 0x54468c)]
for (a, p), (b, q) in zip(sky, sky[1:]): T.face('lamp', [S(-W / 2, 0, a), S(W / 2, 0, a), S(W / 2, 0, b), S(-W / 2, 0, b)], ramp((a, p), (b, q)), (0, 1, 0), True)
T.face('lamp', [S(-W / 2, 0, 0), S(W / 2, 0, 0), S(W / 2, 0, HZ), S(-W / 2, 0, HZ)], ramp((0, 0x2d2750), (HZ, 0x6b4f86)), (0, 1, 0), True)
sun = Point(0.9, HZ + 0.25).buffer(1.25, 5).intersection(rect(-9, HZ, 9, 9))
for i in range(4): sun = sun.difference(rect(-9, HZ + 0.12 + i * 0.27, 9, HZ + 0.22 + i * 0.25))
film(0.03, sun, ramp((HZ, 0xff7f8e), (HZ + 1.5, 0xfff0b4)))
hill = lambda k, n: Polygon([(-W / 2, HZ - 0.02)] + [(-W / 2 + W * i / n, HZ + 0.12 + k * (0.55 + 0.45 * math.sin(i * 1.7 + k * 9)) * (0.35 + abs(i / n - 0.55))) for i in range(n + 1)] + [(W / 2, HZ - 0.02)])
film(0.06, hill(0.95, 14), 0x8d6299); film(0.09, Polygon([(0.82, HZ), (0.98, HZ), (4.4, 0), (-3.4, 0)]), ramp((0, 0x3d3765), (HZ, 0x8f6a94)))
for i in range(7): a, b = 0.03 + 0.93 * (i / 7) ** 1.9, 0.03 + 0.93 * ((i + 0.52) / 7) ** 1.9; q = lambda t, s: (0.9 - 0.4 * t + s * 0.085 * t, HZ * (1 - t)); film(0.12, Polygon([q(a, -1), q(a, 1), q(b, 1), q(b, -1)]), 0xfff0c8)
for s, e in ((-1, -3.4), (1, 4.4)): film(0.12, Polygon([(0.9 + s * 0.09, HZ), (0.9 + s * 0.11, HZ), (e + s * 0.02, 0), (e - s * 0.2, 0)]), 0xf6a8bf)
for u, h, y in ((-5.6, 3.6, 0.5), (-4.75, 2.9, 0.95), (-3.95, 2.2, 1.35), (-3.2, 1.6, 1.62), (-2.5, 1.15, 1.85), (-1.8, 0.8, 2.02), (5.45, 3.3, 0.75), (4.6, 2.5, 1.2), (3.85, 1.75, 1.55), (3.15, 1.25, 1.8), (2.6, 0.85, 2.0)):          # (the spruces, larger the nearer)
    s = Polygon()
    for j in range(4): w = h * 0.2 * (1 - j * 0.21); s = s.union(Polygon([(u - w, y + h * (0.1 + j * 0.2)), (u + w, y + h * (0.1 + j * 0.2)), (u, y + h * (0.46 + j * 0.18))]))
    film(0.12, s.union(rect(u - h * 0.02, y, u + h * 0.02, y + h * 0.2)).intersection(full), 0x2c2650)
x, y = 1.75, 0.95                                                  # (a car far ahead, its tail lamps and their light on the road)
film(0.15, Polygon([(x - 0.62, y), (x - 0.64, y + 0.36), (x - 0.45, y + 0.42), (x - 0.34, y + 0.7), (x + 0.34, y + 0.7), (x + 0.45, y + 0.42), (x + 0.64, y + 0.36), (x + 0.62, y)]), 0x1f1b3a); film(0.18, Polygon([(x - 0.38, y + 0.44), (x - 0.3, y + 0.65), (x + 0.3, y + 0.65), (x + 0.38, y + 0.44)]), 0xd98a96)
for s in (-1, 1): film(0.18, rect(*sorted((x + s * 0.34, x + s * 0.6))[:1], y + 0.2, sorted((x + s * 0.34, x + s * 0.6))[1], y + 0.32), 0xff4a4a)
L.word(T, 0, 0.19, g + Y0 + 0.3, '- AJETAAN VIELÄ YKSI KIERROS.', 0.36, 0xfff6dc, 'lamp', 'slim', True)      # ("let's drive one more lap")

# ---- what the sheet hangs on: a dark border, scaffolding, two containers for its weight, its back with a word for the street
W, H = W * K, H * K; hold(0.6); B = 0.4; a, b, lo, hi = -W / 2, W / 2, g + Y0, g + Y0 + H
for q in ((a - B, b + B, lo - B, lo), (a - B, b + B, hi, hi + B), (a - B, a, lo, hi), (b, b + B, lo, hi)): T.face('sheet', [(q[0], 0, q[2]), (q[1], 0, q[2]), (q[1], 0, q[3]), (q[0], 0, q[3])], 0x37334a, (0, 1, 0))
T.face('sheet', [(a - B, -0.06, lo - B), (b + B, -0.06, lo - B), (b + B, -0.06, hi + B), (a - B, -0.06, hi + B)], lambda u, v, y: 0xe6e0ea if y > lo + 2 else 0xd8cfdd, (0, -1, 0)); top = hi + B + 0.25
R = L.T(*C, D + 180); L.word(R, 0, 0.09, lo + 5.0, 'DRIVE-IN', 2.2, 0xb0407f, font='slant', keep=0.3); L.word(R, 0, 0.09, lo + 3.3, 'ELOKUVA ALKAA KUN AURINKO LASKEE', 0.52, 0x5a4a86, font='slim', keep=0.4)      # ("the film starts when the sun sets")
hold(0.7); n = 8; U = [a - 0.2 + (W + 0.4) * i / n for i in range(n + 1)]; Y = [g + 2.72, g + 5.35, g + 7.95, g + 10.5]
for v in (-0.2, -1.55):
    for u in U: T.bar('metal', (u, v, g + (2.6 if abs(u) < 6 else -0.1)), (u, v, top + (0.55 if v < -1 else 0)), 0.06, 0.06, 0xb4b9c0, skip='az')
    for y in Y: T.bar('metal', (U[0] - 0.2, v, y), (U[-1] + 0.2, v, y), 0.05, 0.05, 0xb4b9c0)
for u in U:
    for y in Y[1:]: T.small().bar('metal', (u, -0.2, y), (u, -1.55, y), 0.045, 0.045, STEEL, skip='az')
for i, (p, q) in enumerate(zip(U, U[1:])):
    for j in range(3): (T if i in (0, n - 1) else T.small()).bar('metal', *(((p, -1.58, Y[j]), (q, -1.58, Y[j + 1])) if (i + j) % 2 else ((q, -1.58, Y[j]), (p, -1.58, Y[j + 1]))), 0.045, 0.045, 0xc98a5a, skip='az')
T.box('wood', a, b, -1.5, -0.35, Y[2] + 0.03, Y[2] + 0.07, WOOD, '')
for s in (-1, 1): u = s * 6.6; T.bar('metal', (u, -1.6, Y[3]), (u, -5.6, g + 0.1), 0.07, 0.07, 0xb4b9c0, skip='az'); T.box('concrete', u - 0.5, u + 0.5, -6.1, -5.1, g - 0.2, g + 0.6, 0xb5b0a7); L.solid(T, u - 0.5, u + 0.5, -6.1, -5.1, g + 0.6); L.post(T, s * W / 2, -0.9, 0.5, 3)
for s, c in ((-1, 0x6d5f94), (1, 0x5f86a8)): L.box(*F(s * 3.08, -0.9), D + 180, c, words='kantola', seed=str(s))
L.tube(T, [(-6.1, 0.42, g + 2.68), (6.1, 0.42, g + 2.68)], PINK, 0.03)
for s in (-1, 1): L.speakers(*F(s * 6.9, 1.3), D, 3)
L.flood(*F(-6.5, -9.5), D, 5.5, 1, col=WARM, throw=5, k=0.2)
for e, c in ((-4.5, 0xc88ad8), (0, 0xff9a9a), (4.5, 0xffb27a)): L.pool(*F(e, 6.0), 6.5, c, 0.09, 16)

# ---- the projector's stand, its reels and its beam
P0 = F(6.4, 32.6); p = L.T(*P0, D + 180); q = p.small(); b = L.gy(p); y = b + 2.25; hold(0.7)
for s in (-1, 1):
    for v in (-0.8, 0.8): p.bar('metal', (s * 0.95, v, b - 0.1), (s * 0.95, v, y + (0.95 if v < 0 else 0)), 0.06, 0.06, 0xb4b9c0, skip='az')
    for v0, v1 in ((-0.8, 0.8), (0.8, -0.8)): q.bar('metal', (s * 0.95, v0, b + 0.2), (s * 0.95, v1, y - 0.1), 0.04, 0.04, 0xc98a5a, skip='az')
    q.bar('metal', (s * 0.95, -0.8, y + 0.9), (s * 0.95, 0.8, y + 0.9), 0.04, 0.04, 0xb4b9c0); q.bar('metal', (s * 0.95, 0.8, y), (s * 0.95, 0.8, y + 0.9), 0.05, 0.05, 0xb4b9c0)
p.box('wood', -1.05, 1.05, -0.9, 0.9, y - 0.05, y, WOOD, ''); q.bar('metal', (-0.95, -0.8, y + 0.9), (0.95, -0.8, y + 0.9), 0.04, 0.04, 0xb4b9c0); p.box('metal', -0.3, 0.3, -0.45, 0.35, y, y + 0.75, 0x55565e, 'b'); p.box('paint', -0.17, 0.17, -0.5, 0.45, y + 0.75, y + 1.15, 0x7d8f86, 'b')
p.tube('metal', [(0, 0.45, y + 0.95), (0, 0.72, y + 0.97)], 0.09, DARK, 8); hold(0.1); q.lathe('lamp', 0, 0.73, [(0.0, y + 0.9), (0.085, y + 0.975), (0.0, y + 1.05)], 0xfff4dc, 8); hold(0.7)
for v, h in ((-0.34, 1.5), (0.36, 1.55)):
    for s in (-1, 1):
        q.face('metal', [(s * 0.045, v + 0.33 * math.cos(math.pi * i / 6), y + h + 0.33 * math.sin(math.pi * i / 6)) for i in range(12)], 0xc7ccd2, (s, 0, 0))
        for t in (0.4 + v, 2.5 + v, 4.6 + v): q.face('paint', [(s * 0.052, v + 0.19 * math.cos(t) + 0.07 * math.cos(math.pi * i / 3), y + h + 0.19 * math.sin(t) + 0.07 * math.sin(math.pi * i / 3)) for i in range(6)], 0x2f3038, (s, 0, 0))
    p.bar('metal', (0, v, y + 1.1), (0, v, y + h), 0.05, 0.05, STEEL)
for i in range(5): q.lathe('metal', 0.68 + 0.02 * (i % 2), -0.45, [(0.2, y + i * 0.05), (0.2, y + 0.045 + i * 0.05)], (0xb9bec6, 0xa8adb6)[i % 2], 12)      # (the cans with the other reels)
lean = lambda u, h: (u, -0.95 - 0.55 * (1 - h / 2.6), b + h)          # (a ladder up its back)
for u in (0.35, 0.75): q.bar('metal', lean(u, 0), lean(u, 2.9), 0.05, 0.03, 0xd9d7d2)
for i in range(8): q.bar('metal', lean(0.35, 0.3 + i * 0.33), lean(0.75, 0.3 + i * 0.33), 0.03, 0.03, 0xd9d7d2, skip='az')
hold(1.0); L.solid(p, -1.0, 1.0, -0.9, 0.9, y)
S0 = (*L.S.uv(L.xz(p, 0, 0.75)), y + 0.97); E = [(*L.S.uv(L.xz(T, e * (W / 2 - 0.1), 0.25)), c) for e, c in ((-1, lo + 0.1), (1, lo + 0.1), (1, hi - 0.1), (-1, hi - 0.1))]
for i in range(4):
    a, b = E[i], E[(i + 1) % 4]; m = [sum(v[j] for v in E) / 4 for j in range(3)]; w = lambda e, t: tuple(S0[j] + (e[j] - S0[j]) * t for j in range(3)); o = [(a[j] + b[j]) / 2 - m[j] for j in range(3)]
    for t0, t1, k0, k1 in ((0.0, 0.05, 0.04, 0.014), (0.05, 0.25, 0.014, 0.004), (0.25, 0.8, 0.004, 0.0)): c = [(k, k * 0.86, k * 0.92) for k in (k0, k0, k1, k1)]; L.raw('glow', [w(a, t0), w(b, t0), w(b, t1), w(a, t1)][0 if t0 else 1:], c[0 if t0 else 1:], out=o)
L.car(*F(10.6, 32.4), D + 100, 'hiace #2f5f95')

# ---- the rows before it: a speaker's post between every other car
rowA = ['belair #2f9c9a', 'amazon #9fb6c4', '', 'mustang #8f1216', 'kupla #e4dfcf', 'saab96 #d9a441', 'belair #0d0d0f']; rowB = ['volvo240 #6b1a1c', '', 'mustang #16243f', 'w123 #d8c59c', 'belair #a3161c', '', 'lada #6f93ad']
L.row(F(11.9, 16.0), F(-12, 16.0), 3.4, D + 180, rowA, 2.5); L.row(F(11.2, 23.2), F(-12, 23.2), 3.4, D + 180, rowB, 2.5)
for d, off in ((16.6, 11.9), (23.8, 11.2)):
    for i in (1, 3, 5):
        a, c = F(off - 3.4 * (i + (0 if i != 3 else 0)), d); t = L.T(a, c, D); f = t.small(); y = L.gy(t); hold(0.6); t.lathe('metal', 0, 0, [(0.12, y), (0.12, y + 0.05), (0.032, y + 0.07), (0.032, y + 1.12)], 0xe3dfe6, 6); L.post(t, 0, 0, 0.09, 1.2)
        for s in (-1, 1): f.box('metal', *sorted((s * 0.05, s * 0.2)), -0.07, 0.07, y + 0.86, y + 1.1, 0x9aa8b8, ''); [f.box('metal', s * 0.2 - 0.004, s * 0.2 + 0.004, -0.05, 0.05, y + 0.9 + j * 0.05, y + 0.92 + j * 0.05, DARK, '') for j in range(4)]
        hold(0.15); t.lathe('lamp', 0, 0, [(0.05, y + 1.14), (0.07, y + 1.2), (0.0, y + 1.27)], (AMBER, PINK, CYAN)[i // 2], 6); hold(1.0)

# ---- two trailers of food by the way in, bulbs over their tables and across the lane beside them, what is on tonight on a sign by the road
L.trailer(3854.2, 2130.2, -22, 'POPCORN', 0xf2b7c0, 0xfff2dc, PINK); L.trailer(3861.0, 2128.6, 8, 'MUIKUT', 0x9fc3cf, 0xfff2dc, CYAN)      # (muikut: small fish fried in butter)
L.picnic(3855.6, 2136.2, -14); L.picnic(3860.2, 2134.8, 20); L.picnic(3864.8, 2136.0, -30); L.barrel(3859.4, 2138.9); L.rubbish(3866.2, 2131.8); L.parasol(3864.6, 2132.6, 0xe58f9e)
L.lights([(3851.0, 2133.4), (3852.6, 2141.0), (3860.6, 2141.6), (3868.4, 2139.4), (3866.6, 2130.4)], h=3.8)
L.lights([(3868.4, 2139.8, 5.4), (3858.9, 2154.6, 5.5)], sag=0.7, posts=False); L.lights([(3852.6, 2141.2, 5.4), (3843.4, 2159.6, 5.4)], h=5.4, sag=0.7, posts=(1,))
for x, z in ((3868.4, 2139.6), (3852.6, 2141.1)): L.k.lathe('metal', *L.S.uv((x, z)), [(0.05, M.ground(x, z) - 0.3), (0.035, M.ground(x, z) + 5.5)], 0x6b6c75, 6)
L.pylon(3861.5, 2098.5, 153, 5.6, 2.6, rows=[('DRIVE-IN', 0.42, PINK, 'neon'), ('TÄNÄÄN', 0.2, 0xbfeef0, True), ('KESÄYÖN TIE', 0.27, 0xfff2dc, True)], edge=CYAN)      # ("tonight: the summer night's road")
for i, (x, z) in enumerate(((3874.5, 2134.6), (3878.4, 2139.2), (3868.0, 2164.2), (3872.2, 2169.0))): L.flags(x, z, 6.2, ((PINK, WHITE, CYAN), (CYAN, WHITE, AMBER))[i % 2], wind=0.5 + 0.2 * i)
# (the ways cars have worn across the gravel: two pale lines each, gone at their ends)
for P in (((3888, 2145), (3866, 2146), (3842, 2151), (3810, 2160)), ((3888, 2147.5), (3858, 2147), (3838, 2146), (3826, 2131)), ((3816, 2150), (3822, 2168), (3826, 2182), (3836, 2190)), ((3884, 2142), (3862, 2146), (3830, 2160), (3818, 2176))):
    p = [tuple(sum(b * c[k] for b, c in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P)) for k in (0, 1)) for t in (i / 16 for i in range(17))]
    for e in (-0.72, 0.72):
        O = [[(*L.S.uv(c), M.ground(*c) + 0.03) for c in ((a[0] - (b[1] - a[1]) / math.dist(a, b) * (e + w), a[1] + (b[0] - a[0]) / math.dist(a, b) * (e + w)) for w in (-0.17, 0.17))] for a, b in zip(p, p[1:])]; f = [1 - 0.2 * min(1, i / 4, (15 - i) / 5) if i < 15 else 1.0 for i in range(16)]
        for i in range(15): L.raw('skid', [O[i][0], O[i][1], O[i + 1][1], O[i + 1][0]], [(f[i],) * 3] * 2 + [(f[i + 1],) * 3] * 2, [(0, i * 4), (1, i * 4), (1, i * 4 + 4), (0, i * 4 + 4)])
L.car(3843.2, 2140.6, 283, 'kupla #86b596'); L.car(3849.6, 2138.6, 68, 'mustang #0c0c0e')

# ---- the third row: a boot lid up in spirit, chairs before it, a blanket of a life
L.car(*F(-6.6, 31.0), D + 2, 'datsun100a #d8a13a'); L.car(*F(1.8, 30.4), D + 177, 'amazon #650f13')
for e, d, a, c in ((-7.6, 27.6, 176, 0xc97a8a), (-6.6, 27.2, 184, 0x5f9ea8), (-5.5, 27.7, 192, 0xd9a24a)): L.chair(*F(e, d), D + a, c)
L.cooler(*F(-8.5, 27.9), D + 10); L.boombox(*F(-4.6, 28.2), D + 20)


# ---- Saturday: the burnout pad, concrete blocks round three sides of it, its mouth to the road
Q, A = (3851.0, 2169.0), -35.0; G = lambda e, d: (Q[0] + e * math.cos(math.radians(A)) - d * math.sin(math.radians(A)), Q[1] + e * math.sin(math.radians(A)) + d * math.cos(math.radians(A)))


def block(x, z, deg, c):
    t = L.T(x, z, deg); y = L.gy(t); hold(0.6); t.box('concrete', -0.9, 0.9, -0.3, 0.3, y - 0.2, y + 0.72, 0xbdb8b0); t.box('paint', -0.912, 0.912, -0.312, 0.312, y + 0.3, y + 0.56, c, 'bt'); hold(1.0); L.solid(t, -0.9, 0.9, -0.3, 0.3, y + 0.72)


tone = (0xf0a3b8, WHITE, 0x9fd3d6, WHITE)
for i in range(11): block(*G(-12.8 + 2.45 * i, 6.6 + 0.12 * math.sin(i * 2.1)), A + 3 * math.sin(i * 1.7), tone[i % 4])
for i in range(5): block(*G(-13.9, -5.4 + 2.5 * i), A + 90 + 3 * math.sin(i * 2.3), tone[(i + 1) % 4])
for i in range(5): block(*G(-12.4 + 2.45 * i, -6.7), A + 3 * math.sin(i * 1.3), tone[(i + 2) % 4])
for e, d, r, n, st in ((-7.5, 0.3, 3.0, 2.6, 0.4), (-6.6, 0.9, 3.4, 2.2, 2.0), (-8.0, -0.4, 2.6, 2.0, 3.3), (1.6, 0.6, 3.6, 1.8, 1.0)): L.donut(*G(e, d), r, n, start=st, dark=0.36)
for i in range(6): L.burn(G(16 - 1.7 * i, -2.8 + 1.1 * i), G(-4 + 1.2 * (i % 3), 2.2 - 0.9 * i), 0.7 * (-1) ** i, dark=0.36 + 0.03 * (i % 3))
L.banner(G(14.4, -7.2), G(14.4, 7.2), 4.7, 'BURNOUT', h=0.8, col=0xf6d7de, ink=0x7a3f8c, sag=0.3)
L.flood(*G(-15.2, 8.4), A - 125, 8.5, 2, throw=11, k=0.07); L.flood(*G(13.6, 9.0), A + 150, 8.5, 2, throw=11, k=0.07)

# the judges' table beside it, their three cards as they were left; speakers, a barrel of worn tyres' ends
J = L.T(*G(-5.8, -9.6), A); y = L.gy(J); j = J.small(); L.gazebo(*G(-5.8, -9.6), A, col=0xb7a3dc, side=0xe9dff0); hold(0.6); J.box('sheet', -1.1, 1.1, 0.35, 1.0, y, y + 0.76, 0xf3e3e0, 'b')
for i, (n, c) in enumerate((('10', 0xd8455f), ('9', 0x3f7f9a), ('10', 0xd8455f))): e = -0.72 + i * 0.72; j.bar('wood', (e, 0.8, y + 0.76), (e, 0.72, y + 1.1), 0.03, 0.03, WOOD); j.box('paint', e - 0.24, e + 0.24, 0.7, 0.73, y + 1.0, y + 1.42, WHITE, ''); L.word(j, e, 0.74, y + 1.09, n, 0.24, c, keep=0.3)
for e in (-0.7, 0.05, 0.8): L.chair(*L.xz(J, e, -0.5), A, 0x7d8f98)
L.speakers(*G(-9.4, -9.0), A - 10, 3); L.speakers(*G(-1.8, -9.0), A + 10, 3); L.cones([G(14.6, -4.6), G(16.2, -5.4), G(14.6, 4.8), G(17.9, -6.0)])

# who goes next, and one whose back tyres are gone
L.car(*G(20.2, 3.2), A + 92, 'mustang #17402a'); L.car(*G(26.0, 4.4), A + 88, 'belair #7fa9c4')
V = G(3.0, 11.2); L.car(*V, A + 8, 'volvo240 ~9aa2aa'); L.jack(*G(1.0, 9.4), A + 60); L.tyres(*G(5.3, 9.4), 2); L.tyres(*G(5.9, 10.2), 4); L.tyres(*G(6.6, 9.5), 1, solid=False); L.cooler(*G(0.4, 11.6), A + 70, 0xc97a8a)
for i, (e, k) in enumerate(((-10.0, 5), (-7.4, 5), (-4.8, 5))): L.pallets(*G(e, 8.9), A + 2 * (-1) ** i, 3, 2.2, 0.8, cushion=(0xc78fb0, 0x8fb6c0, 0xd9b98a)[i]); L.pallets(*G(e, 9.9), A + 2 * (-1) ** i, 6, 2.2, 0.8, cushion=(0x8fb6c0, 0xd9b98a, 0xc78fb0)[i])

# ---- Sunday: the swap meet along the track to the lake, five tables of what somebody's shed gave up
X0, X1 = (3802.0, 2151.0), (3814.3, 2175.6); E0 = math.degrees(math.atan2(X0[1] - X1[1], X0[0] - X1[0])); rnd = L.r


def stall(t, col, back, goods, tent=True):
    x, z = at(X0, X1, t); k = L.T(x, z, E0 + rnd.uniform(-4, 4)); y = L.gy(k); f = k.small(); hold(0.6)
    if tent: L.gazebo(x, z, math.degrees(k.a), col=col, side=back)
    else: L.parasol(*L.xz(k, 0.2, -0.5), col)
    hold(0.6); k.box('wood', -1.25, 1.25, 0.75, 1.5, y + 0.72, y + 0.77, WOOD, ''); k.box('sheet', -1.27, 1.27, 1.49, 1.5, y + 0.3, y + 0.78, back, ''); [f.bar('metal', (a, v, y), (a, v, y + 0.72), 0.04, 0.04, DARK) for a in (-1.1, 1.1) for v in (0.85, 1.4)]; L.solid(k, -1.25, 1.25, 0.75, 1.5, y + 0.8); hold(1.0); goods(k, f, y); return k, f, y


def caps(k, f, y):                                                 # hub caps on a board, a crate of more
    k.box('wood', -1.2, 1.2, 0.95, 1.0, y + 0.77, y + 1.75, 0x6b5a78, 'b')
    for i in range(8): u, h = -0.9 + 0.6 * (i % 4), y + 1.03 + 0.46 * (i // 4); [f.face('metal', [(u + r * math.cos(math.pi * j / 6), 1.012 + q, h + r * math.sin(math.pi * j / 6)) for j in range(12)], c, (0, 1, 0)) for r, q, c in ((0.2, 0, 0xd6dade), (0.13, 0.01, (0x9aa3ad, 0xb0584f, 0x5f86a8)[i % 3]), (0.05, 0.02, 0xeef0f2))]


def lamps(k, f, y):                                                # headlamps, radios, a clock
    for i in range(6): u = -1.05 + i * 0.3; hold(0.5); f.lathe('metal', u, 1.25, [(0.05, y + 0.77), (0.1, y + 0.85), (0.11, y + 0.92)], 0xd0d4d9, 8, cap=False); f.lathe('milk', u, 1.25, [(0.11, y + 0.92), (0.07, y + 0.955), (0.0, y + 0.965)], 0xfff2d2, 8); hold(1.0)
    for i in range(3): u = 0.82 - i * 0.02; f.box('paint', u - 0.14, u + 0.14, 0.95, 1.13, y + 0.77 + i * 0.09, y + 0.85 + i * 0.09, (0x3f4350, 0x8f8bb0, 0x55565e)[i], 'b')


def panels(k, f, y):                                               # a door and two bonnets leaning on the table, each its own colour
    for u, w, h, c in ((-0.85, 0.9, 0.95, 0xb5614f), (0.15, 1.0, 1.0, 0x6f93ad), (1.05, 0.7, 0.9, 0xd9b45a)): f.face('paint', [(u - w / 2, 1.95, y + 0.02), (u + w / 2, 1.95, y + 0.02), (u + w / 2 - 0.06, 1.56, y + h), (u - w / 2 + 0.06, 1.56, y + h)], c, (0, 1, 0.3)); f.face('paint', [(u - w / 2, 1.94, y + 0.02), (u + w / 2, 1.94, y + 0.02), (u + w / 2 - 0.06, 1.55, y + h), (u - w / 2 + 0.06, 1.55, y + h)], dim(c, 0.6), (0, -1, -0.3))
    for i in range(5): f.lathe('metal', -1.0 + i * 0.45, 1.1, [(0.08, y + 0.77), (0.1, y + 0.82), (0.07, y + 0.95), (0.03, y + 1.0)], (0xb9a07a, 0x9aa1a8)[i % 2], 8)


def boxes(k, f, y):                                                # tins and boxes, a radio playing
    u = -1.15
    while u < 0.6: b, h = rnd.uniform(0.16, 0.34), rnd.uniform(0.12, 0.34); hold(0.6); f.box('paint', u, u + b, 0.95, 1.25, y + 0.77, y + 0.77 + h, rnd.choice((0xc05a4c, 0x5a86a8, 0xe3c25a, 0x6f8f72, 0xd9d7d2)), 'b'); hold(1.0); u += b + 0.05
    L.boombox(*L.xz(k, 0.95, 1.15), math.degrees(k.a), y=y + 0.77)


def tarp(t, d, turn, col, what):
    """What did not fit on a table, on a sheet on the ground."""
    x, z = at(X0, X1, t); x, z = L.xz(L.T(x, z, E0), 0, d); k = L.T(x, z, E0 + turn); f = k.small(); g = lambda u, v, h=0.03: (u, v, L.gy(k, u, v) + h); hold(0.6); n = 3
    for i in range(n): a, b = -1.5 + 3 * i / n, -1.5 + 3 * (i + 1) / n; k.face('sheet', [g(a, -0.95), g(b, -0.95), g(b, 0.95), g(a, 0.95)], col, (0, 0, 1))
    for u, v, w in what:
        y = g(u, v)[2]
        if w == 'rim': f.lathe('metal', u, v, [(0.2, y), (0.21, y + 0.05), (0.19, y + 0.17), (0.17, y + 0.18), (0.13, y + 0.08), (0.05, y + 0.1)], rnd.choice((0xc9ccd2, 0xb9a07a, 0xe8e6e0)), 12)
        elif w == 'pipe': f.tube('metal', [(u - 0.7, v, y + 0.05), (u - 0.1, v + 0.05, y + 0.05), (u + 0.1, v + 0.16, y + 0.05), (u + 0.8, v + 0.16, y + 0.05)], 0.035, 0xb89a80, 6); f.tube('metal', [(u - 0.25, v + 0.02, y + 0.09), (u - 0.7, v, y + 0.09)], 0.085, 0x9aa1a8, 7)
        elif w == 'helm': f.tube('paint', [(u + 0.19 * math.cos(math.pi * i / 6), v + 0.19 * math.sin(math.pi * i / 6), y + 0.05) for i in range(13)], 0.016, 0x3b3035, 5); [f.bar('metal', (u, v, y + 0.03), (u + 0.18 * math.cos(c), v + 0.18 * math.sin(c), y + 0.05), 0.03, 0.012, STEEL) for c in (0.3, 2.84, 4.71)]
        else: f.box('paint', u - 0.2, u + 0.2, v - 0.13, v + 0.13, y, y + 0.2, w, 'b')
    hold(1.0)


stall(0.06, 0xe58f9e, 0xf1e6cf, caps); stall(0.28, 0x8fc3c8, 0xe6dcef, lamps, False); stall(0.48, 0xe3bd7a, 0xd8c9ea, panels); stall(0.70, 0x9fc8b4, 0xf4e3cf, boxes); stall(0.95, 0xb9a4d8, 0xf4d9d0, lamps)
tarp(0.17, 3.4, 6, 0x7fa6c8, [(-1.0, 0.3, 'rim'), (-0.45, 0.35, 'rim'), (-0.75, -0.3, 'rim'), (0.2, 0.3, 'helm'), (0.7, 0.4, 0xc05a4c), (0.5, -0.5, 'pipe')]); tarp(0.59, 3.2, -9, 0xd9a0b4, [(-1.1, 0.4, 0x5a86a8), (-0.55, 0.42, 0xe3c25a), (0.1, 0.35, 'helm'), (0.75, 0.3, 'rim'), (1.2, -0.25, 'rim'), (-0.5, -0.45, 'pipe')])
tarp(0.84, 3.6, 4, 0xe6dcc4, [(-0.9, 0.0, 'rim'), (-0.3, 0.3, 'rim'), (0.4, 0.4, 0x6f8f72), (0.6, -0.4, 'pipe')])
E1 = lambda t, d: L.xz(L.T(*at(X0, X1, t), E0), 0, d)
L.engine(*E1(0.18, 0.2), E0 + 20); L.engine(*E1(0.38, 1.4), E0 + 70, 0x8d7f73); L.moped(*E1(0.81, 1.5), E0 + 74, 0xc0574f); L.moped(*E1(0.845, 1.5), E0 + 80, 0x4f8fb0); [L.tyres(*E1(0.60 + 0.026 * (i % 2), 0.1 + 0.75 * i), n) for i, n in enumerate((4, 3, 1))]; L.drums(*E1(1.10, 0.3), E0, 3)
L.banner(E1(0.13, -2.8), E1(0.62, -2.8), 3.6, 'ROMPETORI', h=0.95, col=0xfaf0dc, ink=0xc0574f, sag=0.25)

# one last thing for sale: a shell on a trailer, "an easy project"
x, z = 3800.5, 2143.0; h = L.flatbed(x, z, D + 180); L.wreck(x, z, D + 180, 0x8f7f9a, y=M.ground(x, z) + h + 0.12, kind='saloon', solid=False); L.aframe(3805.4, 2145.4, D + 10, [('MYYDÄÄN', 0.15, 0xf6e6c4), ('HELPPO', 0.12, 0xffb0c4), ('PROJEKTI', 0.12, 0xffb0c4)], h=1.15); L.car(3801.6, 2174.4, E0 + 4, 'hiace #9a6a3c')
L.done()
