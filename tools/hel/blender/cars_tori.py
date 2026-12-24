"""Hämeenlinna's market square (24 Dec 2026), where the town's cruising nights turn round, on the Friday evening of a truck weekend: show lorries with every lamp lit, one
of them the band's stage with the church behind it, one with the lynx of Häme painted along its side, old cars in two horns of a crescent round a dance floor, and on the
square's own places its café, its grill, its lamp posts with their two baskets of flowers. The band is on its break. A lane from street to street stays open.
    <Blender python> tools/hel/blender/cars_tori.py"""
import math
import random

from shapely import constrained_delaunay_triangles as cut
from shapely.geometry import Point, Polygon, box as rect

from carlife import AMBER, CYAN, DARK, Life, PINK, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed
from lorry import disc, lorry, trailer

L = Life('cars_tori', (2530.0, 886.0), 'hml'); D = -20.0; R = random.Random(7); c0, s0 = math.cos(math.radians(D)), math.sin(math.radians(D))
P = lambda u, v: (2538 + u * c0 - v * s0, 888 + u * s0 + v * c0)      # the square's own axes: u along Hallituskatu to the east, v down towards the town hall; the lane is u -10..-3.5
E, N, W, S = D - 90, D + 180, D + 90, D                             # (which way a thing looks: to the park, the governor's, the west side, the town hall)


def flat(T, v, shape, col, part='paint', keep=0.35, lit=False):
    hold(keep); [T.face(part, [(p[0], v, p[1]) for p in list(t.exterior.coords)[:3]], col, (0, 1, 0), lit) for t in cut(shape.buffer(0)).geoms]; hold(1.0)


# ---- the stage: a lorry with its nose to the governor's house, its bed open to the square, an apron on trestles before it
A, y = lorry(L, *P(25, -6), N, 'YÖVUORO', 0x6a5aa8, 0xe58fb4, PINK); trailer(L, A, y, -12.6, -1.1, 1.25); B = L.T(*P(25, 0.85), W); b = B.small(); q = y + 1.25; hold(0.7)
B.box('boards', -5.75, 5.75, -1.25, 2.6, q - 0.12, q, 0x8f7f78, ''); L.solid(B, -5.75, 5.75, -1.25, 2.6, q + 3)
for u in (-5.4, -2.7, 0, 2.7, 5.4): b.box('metal', u - 0.04, u + 0.04, 2.4, 2.48, L.gy(B, u, 2.4) - 0.1, q - 0.12, STEEL, 't'); hold(0.5)
for i in range(12): e0, e1 = -5.75 + i * 11.5 / 12, -5.75 + (i + 1) * 11.5 / 12; B.face('sheet', [(e0, 2.62 + 0.04 * (i % 2), L.gy(B, e0, 2.6) + 0.04), (e1, 2.62 + 0.04 * ((i + 1) % 2), L.gy(B, e1, 2.6) + 0.04), (e1, 2.6, q), (e0, 2.6, q)], 0x4d4470 if i % 2 else 0x574d7d, (0, 1, 0))
for i in range(4): b.box('metal', 5.8 + i * 0.28, 6.08 + i * 0.28, 0.9, 1.9, y + 0.93 - i * 0.29, y + 0.98 - i * 0.29, 0x8d939b, '')

hold(0.7); H = q + 4.1                                             # the truss: four towers, beams between, a cloth roof, a cloth behind
def beam(a, c, w=0.28, n=8):
    d = [c[i] - a[i] for i in range(3)]; up = abs(d[2]) > 1; o = [(e, f) for e in (0, w) for f in (0, w)]; at = lambda t, e, f: (a[0] + d[0] * t + (e if up or abs(d[1]) > 1 else 0), a[1] + d[1] * t + (f if up else (e if abs(d[0]) > 1 else 0)), a[2] + d[2] * t + (0 if up else f))
    for e, f in o: B.bar('metal', at(0, e, f), at(1, e, f), 0.045, 0.045, 0xc3c8ce, skip='az')
    for i in range(n): e, f = i % 2 * w, (i // 2) % 2 * w; b.bar('metal', at(i / n, e, 0), at((i + 1) / n, w - e, 0), 0.025, 0.025, 0xaab0b8, skip='az'); b.bar('metal', at(i / n, 0, e), at((i + 1) / n, 0, w - e), 0.025, 0.025, 0xaab0b8, skip='az')
for u in (-5.75, 5.47):
    for v in (-1.25, 2.25): beam((u, v, q), (u, v, H))
    beam((u, -1.0, H - 0.3), (u, 2.3, H - 0.3), n=5)
beam((-5.5, 2.25, H - 0.3), (5.5, 2.25, H - 0.3), n=16); hold(0.5); n = 8; f = lambda i: (-6.1 + 12.2 * i / n, H + 0.1 + 0.75 * math.sin(math.pi * i / n))
for i in range(n): (u0, h0), (u1, h1) = f(i), f(i + 1); B.face('sheet', [(u0, -1.5, h0), (u1, -1.5, h1), (u1, 3.1, h1), (u0, 3.1, h0)], mixed(0xe9a5c4, 0x9f92d6, abs(i - 3.5) / 3.5), (0, 0, 1)); B.face('sheet', [(u0, 3.1, h0 - 0.35), (u1, 3.1, h1 - 0.35), (u1, 3.1, h1), (u0, 3.1, h0)], 0xf3dce6 if i % 2 else 0xd98fb2, (0, 1, 0)); B.face('sheet', [(u0, -1.22, q), (u1, -1.22, q), (u1, -1.22, h1), (u0, -1.22, h0)], lambda u, v, e: mixed(0x8f5a9c, 0x3c3566, min(1, (e - q) / 3)), (0, 1, 0))
L.word(B, 0, -1.16, q + 2.75, 'KESÄYÖN', 0.62, 0xffd9b8, font='slant', keep=0.3); L.word(B, 0, -1.16, q + 1.95, 'RATTAAT', 0.62, 0xffb3cf, font='slant', keep=0.3)      # ("the wheels of a summer night")
o = Point(0, q + 2.62); flat(B, -1.19, o.buffer(2.35, 8).difference(o.buffer(2.1, 8)), 0xe58fb4); [flat(B, -1.19, Polygon([(e * math.sin(t + f), q + 2.62 + e * math.cos(t + f)) for e, f in ((2.12, -0.05), (2.12, 0.05), (1.72, 0.03), (1.72, -0.03))]), 0xe58fb4) for t in (math.pi * i / 6 for i in range(12))]
for i in range(7):                                                  # seven lamps on the front beam, their light on the boards
    u, c = -4.8 + 1.6 * i, (PINK, AMBER, VIOLET, WARM, CYAN, AMBER, PINK)[i]; hold(0.6); b.bar('metal', (u, 2.38, H - 0.3), (u, 2.38, H - 0.5), 0.04, 0.04, DARK); b.tube('metal', [(u, 2.5, H - 0.48), (u, 2.16, H - 0.78)], 0.13, DARK, 8); hold(0.12); b.face('lamp', [(u + 0.12 * math.cos(math.pi * j / 4), 2.15 + 0.08 * math.sin(math.pi * j / 4), H - 0.79 + 0.09 * math.sin(math.pi * j / 4)) for j in range(8)], c, (0, -0.7, -0.7), True); hold(1.0)
    k = [((c >> z) & 255) / 255 for z in (16, 8, 0)]; k = [e ** 2.2 for e in k]; g = lambda *t: (*B.P(t[0], t[1]), t[2]); e = u * 0.55
    L.raw('glow', [g(u - 0.12, 2.15, H - 0.8), g(u + 0.12, 2.15, H - 0.8), g(e + 0.75, -0.3, q + 0.06), g(e - 0.75, -0.3, q + 0.06)], [tuple(w * 0.1 for w in k)] * 2 + [tuple(w * 0.012 for w in k)] * 2, out=B.D((0, 1, 0.4)))
    L.raw('glow', [g(e + 0.85 * math.cos(math.pi * j / 5), -0.1 + 0.6 * math.sin(math.pi * j / 5), q + 0.015) for j in range(10)], [tuple(w * 0.07 for w in k)] * 10)
for s in (-1, 1): L.speakers(*L.xz(B, s * 6.7, 3.0), W, 3)

# ---- what the band left: drums, amplifiers, guitars, an electric piano, microphones, a card that says when they are back
def drum(T, u, v, h, r, l, col, skin=WHITE, n=14):
    Q = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for (a, c), (d, e) in zip(Q, Q[1:] + Q[:1]): T.face('paint', [(u + a, v - l / 2, h + c), (u + d, v - l / 2, h + e), (u + d, v + l / 2, h + e), (u + a, v + l / 2, h + c)], col, (a + d, 0, c + e))
    disc(T, 'paint', u, v + l / 2, h, r, (0, 1), 0xd6d8dc, n); disc(T, 'paint', u, v + l / 2 + 0.01, h, r * 0.9, (0, 1), skin, n)
def stand(T, u, v, h, w=0.22): [T.bar('metal', (u + w * math.cos(t), v + w * math.sin(t), q), (u, v, q + 0.35), 0.018, 0.018, 0xc3c8ce, skip='az') for t in (0.4, 2.5, 4.6)]; T.bar('metal', (u, v, q + 0.3), (u, v, h), 0.02, 0.02, 0xc3c8ce, skip='az')
hold(0.45); B.box('paint', -1.5, 1.5, -1.05, 0.55, q, q + 0.22, 0x3b3656); d = q + 0.22; red = 0xc0486a; drum(b, 0, 0.0, d + 0.3, 0.29, 0.42, red, 0xf6ead8); L.word(b, 0, 0.225, d + 0.22, 'Y', 0.2, red, font='diner')
for u, v, h, r, l in ((-0.22, -0.05, 0.66, 0.16, 0.2), (0.22, -0.05, 0.66, 0.17, 0.2), (0.62, -0.35, 0.18, 0.21, 0.42), (-0.6, -0.4, 0.48, 0.18, 0.14)): b.lathe('paint', u, v, [(r, d + h), (r, d + h + l)], red, 12, cap=False); b.lathe('paint', u, v, [(r + 0.01, d + h + l - 0.02), (r + 0.01, d + h + l + 0.01), (0, d + h + l + 0.005)], 0xf2efe6, 12, cap=False)
for u, v, h, r in ((-0.85, -0.05, 1.12, 0.24), (0.8, 0.0, 1.2, 0.26), (-0.95, -0.55, 0.82, 0.18)): stand(b, u, v, d + h, 0.2); b.lathe('metal', u, v, [(r, d + h), (0.05, d + h + 0.03), (0.0, d + h + 0.04)], 0xe3c15c, 12, cap=False)
b.lathe('paint', 0, -0.72, [(0.17, d + 0.45), (0.18, d + 0.5), (0.16, d + 0.53)], DARK, 10); b.bar('metal', (0, -0.72, d), (0, -0.72, d + 0.46), 0.04, 0.04, STEEL)
for u, w, c, g in ((-3.3, 0.72, 0xe9dcc0, 0x7d6a58), (3.1, 0.62, 0x35323c, 0x8f8f98), (2.35, 0.5, 0x9c4b45, 0xd9c9a8)): B.box('paint', u - w / 2, u + w / 2, -0.98, -0.66, q, q + 0.62, c); b.box('paint', u - w / 2 + 0.05, u + w / 2 - 0.05, -0.66, -0.65, q + 0.06, q + 0.46, g, 'n'); b.box('metal', u - w / 2 + 0.05, u + w / 2 - 0.05, -0.66, -0.65, q + 0.49, q + 0.58, 0xd6d8dc, 'n'); hold(0.2); b.box('lamp', u + w / 2 - 0.12, u + w / 2 - 0.09, -0.65, -0.645, q + 0.52, q + 0.55, 0xff5a4f, 'n', True); hold(0.45)
def guitar(u, v, h, col, long=0.62, tilt=0.12):
    body = Point(0, 0.2).buffer(0.2, 4).union(Point(0, 0.47).buffer(0.15, 4)).difference(Point(0.21, 0.56).buffer(0.1, 3)); Z = lambda e, o: v - tilt * e + o
    for t in cut(body).geoms: b.face('paint', [(u + p[0], Z(p[1], 0.05), h + p[1]) for p in list(t.exterior.coords)[:3]], col, (0, 1, 0.1))
    Q = list(body.exterior.coords); [b.face('paint', [(u + a, Z(c, 0), h + c), (u + d, Z(e, 0), h + e), (u + d, Z(e, 0.05), h + e), (u + a, Z(c, 0.05), h + c)], dim(col, 0.7), (a + d, 0, c + e - 0.6)) for (a, c), (d, e) in zip(Q, Q[1:])]
    b.bar('wood', (u, Z(0.35, 0.065), h + 0.35), (u, Z(0.55 + long, 0.065), h + 0.55 + long), 0.045, 0.03, 0x5a3f35); b.box('wood', u - 0.04, u + 0.04, Z(0.6 + long, 0.04), Z(0.6 + long, 0.07), h + 0.52 + long, h + 0.68 + long, 0xd9b27a, ''); b.box('metal', u - 0.045, u + 0.045, Z(0.2, 0.05), Z(0.2, 0.062), h + 0.12, h + 0.32, 0xd6d8dc, 'n')
guitar(-3.55, -0.5, q + 0.05, 0x5fb3b8); guitar(-2.6, -0.62, q + 0.05, 0xd99a4a); guitar(3.65, -0.5, q + 0.05, 0xb8485f, 0.8)
for s in (-1, 1): b.bar('metal', (4.1 - s * 0.3, 0.9, q), (4.1 + s * 0.3, 0.9, q + 0.76), 0.03, 0.03, DARK, skip='az')
B.box('paint', 3.45, 4.75, 0.7, 1.08, q + 0.76, q + 0.88, 0xc0486a, ''); b.box('paint', 3.55, 4.65, 0.92, 1.09, q + 0.88, q + 0.895, 0xf4f0e6, 'b'); [b.box('paint', 3.6 + i * 0.075, 3.635 + i * 0.075, 0.9, 1.01, q + 0.895, q + 0.91, 0x26262c) for i in range(14) if i % 7 not in (2, 6)]
for u, v in ((-2.2, 1.75), (0.1, 1.95), (2.4, 1.75)):               # (the microphones, a wedge before each)
    stand(b, u, v, q + 1.45); b.bar('metal', (u, v, q + 1.45), (u + 0.02, v - 0.28, q + 1.52), 0.018, 0.018, 0xc3c8ce, skip='az'); b.tube('metal', [(u + 0.02, v - 0.26, q + 1.515), (u + 0.02, v - 0.4, q + 1.55)], 0.028, 0x3a3a42, 6); b.face('paint', [(u - 0.28, 2.5, q), (u + 0.28, 2.5, q), (u + 0.28, 2.2, q + 0.3), (u - 0.28, 2.2, q + 0.3)], DARK, (0, 0.7, 0.7)); b.face('paint', [(u - 0.28, 2.02, q), (u + 0.28, 2.02, q), (u + 0.28, 2.2, q + 0.3), (u - 0.28, 2.2, q + 0.3)], 0x55565e, (0, -0.8, 0.4))
    for s in (-1, 1): b.face('paint', [(u + s * 0.28, 2.02, q), (u + s * 0.28, 2.5, q), (u + s * 0.28, 2.2, q + 0.3)], DARK, (s, 0, 0))
b.box('paint', -4.5, -2.9, 2.68, 2.7, y + 0.3, y + 1.12, 0xf1e6cf, ''); L.word(b, -3.7, 2.71, y + 0.72, 'TAUKO', 0.27, 0x8a3f5c); L.word(b, -3.7, 2.71, y + 0.4, '15 MIN', 0.22, 0x8a3f5c)      # ("a break, 15 minutes")

# ---- the dance floor before it, boards painted long ago, a pair of red shoes somebody danced out of
T = L.T(*P(17.2, 0.9), W); t = T.small()
f = lambda u, v, e=0.05: (u, v, L.gy(T, u, v) + e); hold(0.6)
for i in range(6):
    for j in range(5): u, v = -3.6 + i * 1.2, -3 + j * 1.2; T.face('boards', [f(u, v), f(u + 1.19, v), f(u + 1.19, v + 1.19), f(u, v + 1.19)], dim(0xf0d9dc if (i + j) % 2 else 0xa9a2cf, 0.9 + 0.14 * R.random()), (0, 0, 1))
for a, c, o in (((-3.6, -3), (3.6, -3), (0, -1, 0)), ((-3.6, 3), (3.6, 3), (0, 1, 0)), ((-3.6, -3), (-3.6, 3), (-1, 0, 0)), ((3.6, -3), (3.6, 3), (1, 0, 0))): T.face('wood', [f(*a, -0.1), f(*c, -0.1), f(*c), f(*a)], 0x8f7f78, o)
hold(0.4); h = L.gy(T, 1.6, 0.4) + 0.05
for u, v, a in ((1.5, 0.3, 0.3), (1.78, 0.05, -0.5)): k = T.turn((u, v), math.degrees(a)).small(); k.box('paint', -0.04, 0.04, -0.12, 0.12, h, h + 0.025, 0xc22f45); k.box('paint', -0.035, 0.035, -0.12, -0.06, h + 0.025, h + 0.08, 0xc22f45); k.box('paint', -0.012, 0.012, -0.12, -0.1, h, h + 0.05, 0x3a2a30)
hold(1.0); L.pool(*P(17.2, 0.9), 5.0, 0xff9ac0, 0.09, 16)

# ---- the lorry with the painting: the lynx of Häme, its castle over the lake by night
A2, y = lorry(L, *P(2.6, -24), W, 'HÄMEEN YÖ', 0x3f6f9f, 0xf0c39a, CYAN); trailer(L, A2, y, -14.6, -1.1, 1.15); hold(0.5); A2.box('metal', -14.6, -1.1, -1.25, 1.25, y + 1.05, y + 3.95, 0x4a4580, ''); L.solid(A2, -14.6, -1.1, -1.25, 1.25, y + 3.95); G = A2.turn((-7.85, -1.265), 180); X, Y = 6.6, 2.62; y1 = y + 1.2
pic = lambda k, shape, col, keep=0.25: flat(G, 0.006 * k, shape, col, keep=keep)
up = lambda pts, dx=0, k=1.0, dy=0.0: Polygon([(dx + a * k, y1 + dy + c * k) for a, c in pts]); frame = rect(-X, y1, X, y1 + Y); hz = y1 + 0.92
hold(0.2); stops = [(hz, 0xf4a98c), (hz + 0.45, 0xd77ba0), (hz + 1.05, 0x7a5aa8), (y1 + Y, 0x3a3872)]
for (a, m), (c, o) in zip(stops, stops[1:]): G.face('paint', [(-X, 0.006, a), (X, 0.006, a), (X, 0.006, c), (-X, 0.006, c)], (lambda a, c, m, o: lambda u, v, e: m if e < (a + c) / 2 else o)(a, c, m, o), (0, 1, 0))
G.face('paint', [(-X, 0.006, y1), (X, 0.006, y1), (X, 0.006, hz), (-X, 0.006, hz)], lambda u, v, e: 0x3f4a86 if e < y1 + 0.4 else 0xc98aa6, (0, 1, 0))
pic(2, Point(4.4, hz + 1.05).buffer(0.46, 6), 0xfff0c4); pic(3, Point(4.28, hz + 1.12).buffer(0.1, 3), 0xf0d9a8); pic(3, Point(4.55, hz + 0.92).buffer(0.07, 3), 0xf0d9a8)
for i in range(6): w = 0.55 - 0.05 * i + 0.1 * (i % 2); pic(3, rect(4.4 - w, hz - 0.1 - i * 0.13, 4.4 + w, hz - 0.06 - i * 0.13), 0xffe6b8)
for i in range(22): a, c = R.uniform(-6.3, 6.3), R.uniform(hz + 1.0, y1 + Y - 0.08); r = R.uniform(0.012, 0.03); pic(2, Polygon([(a - r, c), (a, c - r), (a + r, c), (a, c + r)]), 0xfff4e0)
hills = Polygon([(-X, hz - 0.01)] + [(-X + 13.2 * i / 14, hz + 0.22 + 0.12 * math.sin(i * 1.3) + 0.08 * math.sin(i * 2.9)) for i in range(15)] + [(X, hz - 0.01)]); pic(2, hills, 0x5d4a8c)
def spruce(x, h, col, k=4): pic(k, Polygon([(x - h * 0.03, hz - 0.12), (x - h * 0.03, hz), *((x - h * 0.22 * (1 - j / 4) * (1 if e == 0 else 0.55), hz + h * (0.05 + j * 0.22 + e * 0.2)) for j in range(4) for e in (0, 1)), (x, hz + h), *((x + h * 0.22 * (1 - j / 4) * (1 if e == 0 else 0.55), hz + h * (0.05 + j * 0.22 + e * 0.2)) for j in (3, 2, 1, 0) for e in (1, 0)), (x + h * 0.03, hz), (x + h * 0.03, hz - 0.12)]), col)
for x, h in ((6.3, 1.25), (5.75, 0.85), (-1.45, 0.9), (-1.9, 1.3), (3.35, 0.6), (3.0, 0.42)): spruce(x, h, 0x2f2f5e)
brick, lit = 0xb8566a, 0xd9808a; x = 0.95                           # (the castle: a broad brick house, a round tower at its corner, small lit windows, itself again in the water)
for k, a0, a1, c1, col in ((3, x - 1.5, x + 1.5, 0.5, brick), (4, x - 1.75, x - 0.95, 0.78, lit), (4, x + 0.55, x + 1.35, 0.68, lit), (3, x - 0.6, x + 0.3, 0.72, 0xa84c64)): pic(k, rect(a0, hz - 0.02, a1, hz + c1), col); pic(3, rect(a0, hz - 0.03 - c1 * 0.6, a1, hz - 0.03), mixed(col, 0x4d4f86, 0.55))
for a0, a1, c1, t in ((x - 1.82, x - 0.88, 0.78, 0.42), (x + 0.48, x + 1.42, 0.68, 0.38), (x - 0.68, x + 0.38, 0.72, 0.3), (x - 0.95, x + 0.55, 0.5, 0.18)): m = (a0 + a1) / 2; pic(4, Polygon([(a0, hz + c1), (a1, hz + c1), (m + (a1 - a0) * 0.12, hz + c1 + t), (m - (a1 - a0) * 0.12, hz + c1 + t)]), 0x4b3a6b)
for i in range(9): a, c = x - 1.55 + i * 0.36, hz + 0.24 + 0.17 * (i % 2); pic(5, rect(a, c, a + 0.07, c + 0.12), 0xffe2a0)
pic(4, rect(x - 2.6, hz - 0.05, x + 2.3, hz), 0x3b3a70); K, hx, hy = 1.12, -4.15, 1.28; both = lambda k, pts, col: [pic(k, up([(s * a, c) for a, c in pts], hx, K, hy).intersection(frame.buffer(0.18)), col) for s in (-1, 1)]
half = [(0, 0.56), (0.2, 0.6), (0.36, 0.72), (0.5, 1.0), (0.53, 1.22), (0.6, 0.98), (0.68, 0.6), (0.74, 0.2), (0.98, -0.22), (0.84, -0.28), (0.96, -0.6), (0.7, -0.56), (0.66, -0.9), (0.42, -0.76), (0.2, -0.98), (0, -0.9)]
pic(6, up(half + [(-a, c) for a, c in half[-2:0:-1]], hx, K, hy).intersection(rect(-X, y1, X, y1 + Y + 0.16)), 0xd3a07a); both(7, [(0, 0.5), (0.13, 0.5), (0.1, 0.02), (0, -0.02)], 0xe6bd97); both(7, [(0.4, 0.68), (0.5, 0.96), (0.58, 0.62)], 0x5b4058); both(8, [(0.5, 0.96), (0.53, 1.22), (0.585, 0.95)], 0x332a40)
both(7, [(0.02, -0.12), (0.2, -0.16), (0.38, -0.4), (0.3, -0.66), (0.14, -0.78), (0, -0.74), (0, -0.12)], 0xfaf0e4); both(7, [(0.56, 0.1), (0.74, 0.12), (0.93, -0.2), (0.66, -0.12)], 0xfaf0e4); both(8, [(0.44, -0.2), (0.86, -0.5), (0.74, -0.5), (0.42, -0.3)], 0x4a3448); both(8, [(0.42, -0.44), (0.64, -0.84), (0.55, -0.8), (0.36, -0.54)], 0x4a3448)
both(8, [(0.1, 0.06), (0.24, 0.26), (0.42, 0.28), (0.52, 0.16), (0.36, 0.06), (0.2, 0.02)], 0x3a2a3c); both(9, [(0.16, 0.08), (0.26, 0.21), (0.4, 0.22), (0.46, 0.16), (0.34, 0.09)], 0xffd14a); both(10, [(0.27, 0.1), (0.31, 0.21), (0.35, 0.1)], 0x241a2c); both(8, [(0.12, 0.32), (0.2, 0.54), (0.25, 0.54), (0.18, 0.32)], 0x6a4650); both(8, [(0.28, 0.36), (0.36, 0.6), (0.41, 0.58), (0.34, 0.34)], 0x6a4650)
both(8, [(0, -0.13), (0.13, -0.11), (0.1, -0.24), (0, -0.33)], 0xd97a86); both(8, [(0, -0.33), (0.015, -0.33), (0.02, -0.46), (0.2, -0.54), (0.18, -0.58), (0, -0.5)], 0x4a3448)
hold(0.4); [G.small().bar('paint', (hx + s * 0.2 * K, 0.07, y1 + hy - 0.36 * K - i * 0.07), (hx + s * (0.95 + 0.1 * i) * K, 0.07, y1 + hy - (0.3 + 0.14 * i) * K), 0.012, 0.012, 0xfff6ea, skip='az') for s in (-1, 1) for i in range(3)]
L.word(G, 0.75, 0.05, y1 + Y - 0.62, 'HÄMEEN YÖ', 0.42, 0xffe9c8, font='diner', keep=0.25); G.box('metal', -6.72, 6.72, 0, 0.05, y1 - 0.12, y1 - 0.02, 0xd6d8dc, 'n'); G.box('metal', -6.72, 6.72, 0, 0.05, y1 + Y + 0.02, y1 + Y + 0.1, 0xd6d8dc, 'n'); L.tube(G, [(-6.6, 0.08, y1 - 0.2), (6.6, 0.08, y1 - 0.2)], CYAN, 0.025)
for i in range(4): u = -4.8 + 3.2 * i; G.small().bar('metal', (u, 0.02, y1 + Y + 0.1), (u, 0.5, y1 + Y + 0.3), 0.03, 0.03, DARK, skip='az'); hold(0.2); G.small().box('lamp', u - 0.25, u + 0.25, 0.44, 0.56, y1 + Y + 0.24, y1 + Y + 0.28, WARM, '', True); hold(1.0)
G2 = A2.turn((-7.85, 1.255), 0); stripe = lambda c0, c1, col: G2.face('paint', [(-6.6, 0.01, y1 + c0), (6.6, 0.01, y1 + c0 + 0.5), (6.6, 0.01, y1 + c1 + 0.5), (-6.6, 0.01, y1 + c1)], col, (0, 1, 0)); hold(0.35)      # (its other side, to the street: bands of a sunset, the name again)
for c0_, c1_, col in ((0.12, 0.34, 0xf4c08c), (0.38, 0.56, 0xee8f98), (0.6, 0.72, 0xc873ac)): stripe(c0_, c1_, col)
L.word(G2, 0.2, 0.02, y1 + 1.42, 'HÄMEEN YÖ', 0.72, 0xffe9c8, font='diner', keep=0.25); L.word(G2, -0.4, 0.02, y1 + 1.02, 'TAVARA PERILLE ENNEN AAMUA', 0.2, 0xf4c9d8, font='slim', keep=0.3); L.tube(G2, [(-6.6, 0.04, y1 - 0.12), (6.6, 0.04, y1 - 0.12)], CYAN, 0.025)      # ("the goods there before morning")
for e in (-3, 3): L.pool(*P(9.6 + e, -21.6), 2.6, CYAN, 0.07, oval=1.7, deg=D)

# ---- two more, just their tractors, side by side by the lane's north end, their light on the stones
lorry(L, *P(-16.6, -31.0), E - 6, 'SUVITUULI', 0x8a3f5c, 0xf0b48a, AMBER); lorry(L, *P(-16.2, -26.6), E + 3, 'RUSKA', 0x3f7f7a, 0xe9dcc0, CYAN); L.flags(*P(-12.4, -35.0), 7, (PINK, WHITE, CYAN), 0.3); L.flags(*P(-1.6, -31.0), 7, (AMBER, WHITE, VIOLET), 0.3)

# ---- the old cars: two horns of a crescent, noses to the dance floor, one bay kept for whoever comes late, and a row along the street
def horn(cars, a0, step, r=14.2, c=(9.4, 0.9)):
    for i, what in enumerate(cars):
        if what: t = math.radians(a0 + i * step); j = R.uniform(-0.35, 0.35); d = (math.cos(t), math.sin(t)); L.car(*P(c[0] + (r + j) * d[0], c[1] + (r + j) * d[1]), D + math.degrees(math.atan2(d[0], -d[1])) + R.uniform(-4, 4), what)
horn(('saab96 #d9a441', 'belair #7fa9c4', 'escort2 #e0b01c', '', 'mustang #17402a', 'w123 #d8c59c'), -72, -14); L.row(P(8, -38.5), P(28, -38.5), 3.1, N, ['volvo240 #e6e4dc', 'lada #a8201a', '', 'amazon #9fb6c4', 'kupla #8a1c1c'], 4)
horn(('lada #6f93ad', 'amazon #650f13', 'kupla #e4dfcf', 'belair #a3161c', 'saab900 #0b0c0e'), 76, 14)

# ---- the square's own lamp posts with their flowers, bulbs from one to the next and in to the stage
def flowers(T, u, v, h, r=0.27):
    T.lathe('wood', u, v, [(0.05, h - 0.26), (r * 0.8, h - 0.18), (r, h)], 0x6a5648, 8, cap=False); hold(0.4); k = T.small(); k.lathe('paint', u, v, [(r * 1.15, h - 0.1), (r * 1.2, h + 0.03), (r * 0.85, h + 0.17), (0.0, h + 0.23)], 0x8a2f4a, 8, cap=False)
    for i in range(40):                                             # (petals close over it, some hanging over the edge, a leaf here and there)
        a, e = 2.4 * i, (i + 0.5) / 40; t = 1.75 * e ** 0.6; o = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)); m = (u + 1.3 * r * o[0], v + 1.3 * r * o[1], h + 0.02 + 0.24 * o[2]); s = R.uniform(0.06, 0.1); x = (-math.sin(a), math.cos(a), 0); z = (-math.cos(t) * math.cos(a), -math.cos(t) * math.sin(a), math.sin(t)); g = R.uniform(0, 1.5)
        k.face('sheet', [tuple(m[j] + s * (math.cos(g + q) * x[j] + math.sin(g + q) * z[j]) for j in range(3)) for q in (0, 1.57, 3.14, 4.71)], (0xd8415a, 0xe86a80, 0xc93650, 0xf08aa0, 0xd8415a, 0x7da277)[i % 6], o)
    hold(1.0)
def lamp(u, v, basket=True):
    T = L.T(*P(u, v), D + 45); y = L.gy(T); hold(0.6); T.lathe('metal', 0, 0, [(0.17, y - 0.1), (0.17, y + 0.12), (0.1, y + 0.2), (0.075, y + 0.9), (0.055, y + 5.0)], 0x3f434f, 8); T.lathe('metal', 0, 0, [(0.05, y + 4.72), (0.52, y + 4.74), (0.46, y + 4.84), (0.14, y + 5.0), (0.05, y + 5.16)], 0x3f434f, 14, cap=False); hold(0.2); T.lathe('lamp', 0, 0, [(0.4, y + 4.735), (0.0, y + 4.72)], 0xffe2b0, 12, cap=False); hold(0.6); L.post(T, 0, 0, 0.17, 5)
    if basket: T.small().tube('metal', [(-0.5, 0, y + 3.2), (0.5, 0, y + 3.2)], 0.022, 0x3f434f, 5); [flowers(T, s * 0.5, 0, y + 2.95) or T.small().bar('metal', (s * 0.5, 0, y + 2.95), (s * 0.5, 0, y + 3.2), 0.015, 0.015, 0x3f434f, skip='az') for s in (-1, 1)]
    hold(1.0); L.pool(*P(u, v), 3.4, WARM, 0.13)
posts = [(-12, -19), (-12, -1.5), (-12, 15.5), (-1.6, -16.5), (-1.6, 17.5), (13.5, 21.5), (-12, 33)]
for q0 in posts: lamp(*q0)
top = lambda u, v: (*P(u, v), 4.6); hook = lambda s: (*L.xz(B, s * 5.6, 2.6), 5.2)
for a, c in ((0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (4, 5)): L.lights([top(*posts[a]), top(*posts[c])], sag=0.65, posts=False, step=0.85, glow=0)
L.lights([top(*posts[3]), hook(-1)], sag=1.0, posts=False, step=0.85, glow=0.05); L.lights([top(*posts[4]), hook(1)], sag=1.0, posts=False, step=0.85, glow=0.05)

# ---- the café that stands on the square, dark boards and warm windows, its tables out before it
C = L.T(*P(-22.8, 17.0), E); k = C.small(); a, e = 4.4, 6.0; lo, y = L.foot(C, -a, a, -e, e); top3 = y + 3.3; hold(0.7); BO = 0x5b5464
C.box('concrete', -a - 0.05, a + 0.05, -e - 0.05, e + 0.05, lo - 0.3, y + 0.15, 0xa8a39c)
def side(T, w, v, holes, deg):
    F = T.turn((0, 0), deg); g = rect(-w, y + 0.15, w, top3)
    for h in holes: g = g.difference(rect(*h))
    for t in cut(g).geoms: F.face('boards', [(p[0], v, p[1]) for p in list(t.exterior.coords)[:3]], BO, (0, 1, 0), uv=[(p[0], p[1]) for p in list(t.exterior.coords)[:3]])
    f = F.small()
    for u0, h0, u1, h1 in holes:
        hold(0.25); F.face('lamp', [(u0, v - 0.7, h0), (u1, v - 0.7, h0), (u1, v - 0.7, h1), (u0, v - 0.7, h1)], lambda u, q, z: mixed(0xe79a5e, 0xffe6b8, min(1, max(0, (z - y - 0.5) / 1.8))), (0, 1, 0), True); hold(0.7)
        for p, o in ((u0, 1), (u1, -1)): F.face('plaster', [(p, v - 0.7, h0), (p, v, h0), (p, v, h1), (p, v - 0.7, h1)], 0xcf9f78, (o, 0, 0))
        F.face('plaster', [(u0, v - 0.7, h1), (u1, v - 0.7, h1), (u1, v, h1), (u0, v, h1)], 0xb98c6c, (0, 0, -1)); F.face('wood', [(u0, v - 0.7, h0), (u1, v - 0.7, h0), (u1, v, h0), (u0, v, h0)], 0xb08d68, (0, 0, 1))
        for p in (u0, u1, *((u0 + (u1 - u0) * i / 2 for i in (1,)) if u1 - u0 > 1.5 else ())): f.box('wood', p - 0.05, p + 0.05, v - 0.06, v + 0.04, h0, h1, 0xf0e8da, '')
        for p in (h0, h1): f.box('wood', u0 - 0.05, u1 + 0.05, v - 0.06, v + 0.05, p - 0.05, p + 0.05, 0xf0e8da, '')
        m = (u0 + u1) / 2; f.bar('metal', (m, v - 0.4, h1), (m, v - 0.4, h1 - 0.5), 0.012, 0.012, DARK, skip='az'); f.lathe('paint', m, v - 0.4, [(0.17, h1 - 0.68), (0.05, h1 - 0.5)], 0x8a3f5c, 8)
        if u1 - u0 > 1.5: f.box('wood', u0 + 0.15, u1 - 0.15, v - 0.66, v - 0.4, h0, h0 + 0.42, 0x7a5545); [f.lathe('paint', u0 + 0.35 + i * 0.27, v - 0.5, [(0.05, h0 + 0.42), (0.06, h0 + 0.5), (0.0, h0 + 0.56)], (0xf1e6cf, 0xe8b473, 0xd98aa0)[i % 3], 7) for i in range(int((u1 - u0 - 0.5) / 0.27))]
side(C, a, e, [(-3.9, y + 0.75, -1.5, y + 2.55), (-0.5, y + 0.2, 0.55, y + 2.55), (1.5, y + 0.75, 3.9, y + 2.55)], 0); side(C, e, a, [(-1.2, y + 0.85, 1.0, y + 2.5), (3.0, y + 0.85, 5.2, y + 2.5)], -90); side(C, e, a, [(-4.6, y + 0.85, -2.4, y + 2.5)], 90); side(C, a, e, [], 180)
hold(0.6); C.box('panels', -a - 0.55, a + 0.55, -e - 0.4, e + 0.75, top3, top3 + 0.34, 0xd9cfd6, ''); C.box('concrete', -a - 0.3, a + 0.3, -e - 0.2, e + 0.5, top3 + 0.34, top3 + 0.38, 0x6b6874); L.solid(C, -a, a, -e, e, top3 + 0.3); hold(1.0)
L.word(k, 0.35, e + 0.45, top3 + 0.5, 'TORIKAHVILA', 0.6, 0xffd28a, 'lamp', 'diner', True); L.word(k, 0.37, e + 0.42, top3 + 0.48, 'TORIKAHVILA', 0.6, 0x5a3a40, 'metal', 'diner', back=False); L.halo(C, 0.35, e + 0.4, top3 + 0.8, 3.4, 0.9, AMBER, 0.12); k.bar('metal', (-2.9, e + 0.45, top3 + 0.48), (3.0, e + 0.45, top3 + 0.48), 0.04, 0.04, DARK)
L.tube(C, [(-3.5, e + 0.5, top3 + 0.62), (-3.62, e + 0.5, top3 + 1.0), (-2.98, e + 0.5, top3 + 1.0), (-3.1, e + 0.5, top3 + 0.62), (-3.5, e + 0.5, top3 + 0.62)], PINK, 0.022); L.tube(C, [(-3.0, e + 0.5, top3 + 0.92), (-2.8, e + 0.5, top3 + 0.88), (-2.86, e + 0.5, top3 + 0.74), (-3.06, e + 0.5, top3 + 0.74)], PINK, 0.022); [L.tube(C, [(-3.45 + i * 0.2, e + 0.5, top3 + 1.08), (-3.4 + i * 0.2, e + 0.5, top3 + 1.2), (-3.48 + i * 0.2, e + 0.5, top3 + 1.32), (-3.42 + i * 0.2, e + 0.5, top3 + 1.44)], CYAN, 0.014) for i in range(2)]
def cafe(u, v, n, deg=0.0, cup=True):
    T = L.T(*P(u, v), D + deg); y = L.gy(T); t = T.small(); hold(0.55); t.lathe('metal', 0, 0, [(0.24, y), (0.22, y + 0.03), (0.03, y + 0.05), (0.03, y + 0.7), (0.38, y + 0.71), (0.38, y + 0.74)], 0x55565e, 12); L.S.post(*P(u, v), 0.38, y + 0.75)
    if cup: [t.lathe('paint', x, z, [(0.03, y + 0.74), (0.042, y + 0.82)], (WHITE, 0x7fa6c2)[i], 7, cap=False) or t.lathe('paint', x, z, [(0.075, y + 0.742), (0.08, y + 0.75)], WHITE, 8) for i, (x, z) in enumerate(((0.14, 0.12), (-0.17, -0.08)))]
    for i in range(n):
        q = T.turn((0.72 * math.cos(i * 6.28 / n + 0.5), 0.72 * math.sin(i * 6.28 / n + 0.5)), math.degrees(i * 6.28 / n + 0.5) + 90 + R.uniform(-25, 25)).small(); c = 0xe9c0a0 if i % 2 else 0x9f92c6; q.box('wood', -0.21, 0.21, -0.2, 0.2, y + 0.43, y + 0.46, c, ''); [q.bar('metal', (s * 0.18, o, y), (s * 0.18, o * 1.02, y + (0.44 if o > 0 else 0.86)), 0.022, 0.022, 0x55565e, skip='az') for s in (-1, 1) for o in (-0.19, 0.18)]; q.box('wood', -0.2, 0.2, -0.21, -0.18, y + 0.66, y + 0.86, c, '')
    hold(1.0)
for i, (u, v) in enumerate(((-14.4, 13.4), (-13.9, 19.4), (-14.5, 22.3))): cafe(u, v, 3, i * 40)
L.parasol(*P(-14.6, 16.4), 0xe58f9e); L.aframe(*P(-12.6, 11.4), E, [('KAHVI', 0.17, 0xffe0b0), ('PULLA', 0.17, 0xffb3cf), ('AUKI!', 0.15, 0xc8f0ec)]); L.pool(*L.xz(C, 0, 8.2), 3.6, WARM, 0.12, oval=1.6, deg=D + 90)

# ---- the grill beside it, where the evening is spent, the young ones' two cars nose to nose, their mopeds
L.kiosk(*P(-27.0, 4.6), E, 'TORIGRILLI', 0xf3cdb8, 0x6f8fc0, neon=CYAN, menu=('MAKKARA', 'HÄTTÄRI', 'KAAKAO')); L.picnic(*P(-21.6, 1.2), D + 8); L.picnic(*P(-21.2, 7.0), D - 12); L.rubbish(*P(-23.7, 9.2))
L.car(*P(-16.9, -3.6), D - 62, 'volvo240 #14233f', neon=VIOLET); L.car(*P(-16.1, 5.2), D + 192, 'escort2 #c4c8ca'); L.moped(*P(-23.6, -2.2), D + 70, 0xd99a4a); L.moped(*P(-24.6, -2.6), D + 64, 0x5f9ea8, 0.15); L.boombox(*P(-19.2, -0.3), D + 200); L.chair(*P(-20.2, -4.4), D - 70, 0xd98aa0); L.cooler(*P(-19.4, -5.3), D)

# ---- the coffee tent of the evening's own people: red and white stripes, two urns, buns, a jar for the driver of the year
Q = L.T(*P(-19.5, -13.2), E); t = Q.small(); y = L.gy(Q); w, d, h = 3.0, 1.5, 2.2; hold(0.5)
for u in (-w, 0, w):
    for v in (-d, d): t.box('metal', u - 0.025, u + 0.025, v - 0.025, v + 0.025, L.gy(Q, u, v) - 0.05, y + h, 0xd9d7d2); L.post(Q, u, v, 0.08, h)
for i in range(12):
    u0, u1 = -w + 0.5 * i, -w + 0.5 * (i + 1); c = 0xd8485a if i % 2 else 0xfaf3ea
    for s in (-1, 1): Q.face('sheet', [(u0, s * (d + 0.15), y + h), (u1, s * (d + 0.15), y + h), (u1, 0, y + h + 0.9), (u0, 0, y + h + 0.9)], c, (0, s, 1.4)); Q.face('sheet', [(u0, s * (d + 0.15), y + h), (u1, s * (d + 0.15), y + h), (u1 - 0.06, s * (d + 0.17), y + h - 0.24), ((u0 + u1) / 2, s * (d + 0.17), y + h - 0.3), (u0 + 0.06, s * (d + 0.17), y + h - 0.24)], dim(c, 0.93), (0, s, 0))
    Q.face('sheet', [(u0, -d, y + 0.05), (u1, -d, y + 0.05), (u1, -d, y + h), (u0, -d, y + h)], dim(c, 0.88), (0, 1, 0))
for s in (-1, 1): Q.face('sheet', [(s * w, -d - 0.15, y + h), (s * w, d + 0.15, y + h), (s * w, 0, y + h + 0.9)], 0xfaf3ea, (s, 0, 0))
Q.box('sheet', -2.6, 2.6, 0.45, 1.15, y + 0.1, y + 0.86, 0xf4dfe2, 'b'); L.solid(Q, -2.6, 2.6, 0.45, 1.15, y + 0.9); L.word(t, 0, 1.165, y + 0.36, 'PANNUKAHVIA', 0.3, 0xa8485a, font='slant')
for u in (-2.1, -1.6): t.lathe('metal', u, 0.8, [(0.15, y + 0.9), (0.16, y + 1.3), (0.12, y + 1.36), (0.03, y + 1.42)], 0xd6d8dc, 12); t.lathe('metal', u, 0.8, [(0.12, y + 0.86), (0.12, y + 0.9)], DARK, 8); t.bar('metal', (u, 0.94, y + 0.98), (u, 1.04, y + 0.98), 0.03, 0.03, DARK)
for i in range(5): t.lathe('paint', -1.2 + 0.1 * (i % 3), 0.7 + 0.14 * (i // 3), [(0.036, y + 0.86), (0.045, y + 1.1 + 0.04 * (i % 2))], WHITE, 7)
t.box('metal', -0.6, 0.5, 0.6, 1.02, y + 0.86, y + 0.885, 0xc7ccd2); [t.lathe('paint', -0.48 + 0.2 * i, 0.71 + 0.2 * j, [(0.085, y + 0.885), (0.09, y + 0.92), (0.05, y + 0.965)], 0xd99a5a, 8) for i in range(5) for j in range(2) if (i, j) not in ((4, 0), (3, 1))]
t.lathe('glass', 1.2, 0.8, [(0.12, y + 0.86), (0.13, y + 1.12), (0.1, y + 1.16)], 0xbfe0e4, 10); t.box('paint', 1.5, 2.2, 0.75, 0.77, y + 0.86, y + 1.2, 0xf1e6cf, ''); L.word(t, 1.85, 0.776, y + 1.05, 'VUODEN', 0.09, 0x8a3f5c); L.word(t, 1.85, 0.776, y + 0.92, 'KUSKI', 0.1, 0x8a3f5c)      # ("driver of the year")
hold(0.2); [t.lathe('lamp', u, 0, [(0.0, y + h - 0.1), (0.07, y + h), (0.04, y + h + 0.1)], WARM, 7) for u in (-1.5, 1.5)]; hold(1.0); L.pool(*L.xz(Q, 0, 2.0), 2.6, WARM, 0.2, oval=1.6, deg=E); cafe(-14.0, -10.6, 2, 30); cafe(-13.8, -17.4, 3, 80)

# ---- by the south end a berry stall gone home but for its last boxes, somebody's circles on the stones; by the north end the evening's sign
Q = L.T(*P(3.4, 25.5), W); t = Q.small(); y = L.gy(Q); hold(0.6); Q.box('wood', -1.3, 1.3, -0.45, 0.45, y + 0.72, y + 0.78, WOOD, ''); [t.box('wood', u - 0.04, u + 0.04, v - 0.04, v + 0.04, L.gy(Q, u, v), y + 0.72, dim(WOOD, 0.8)) for u in (-1.15, 1.15) for v in (-0.35, 0.35)]; L.solid(Q, -1.3, 1.3, -0.45, 0.45, y + 0.9)
for i, u in enumerate((-1.0, -0.62, -0.24, 0.5, 0.88)):
    for j, v in enumerate((-0.2, 0.17)):
        if (i + j) % 4 != 3: t.box('wood', u - 0.17, u + 0.17, v - 0.16, v + 0.16, y + 0.78, y + 0.88, 0xe6d3b0, 'b'); hold(0.3); [t.lathe('paint', u - 0.1 + 0.1 * (q_ % 3), v - 0.08 + 0.08 * (q_ // 3), [(0.05, y + 0.88), (0.045, y + 0.915), (0.0, y + 0.94)], (0xd62f3f, 0xc2263a, 0xe04a50)[q_ % 3], 5, cap=False) for q_ in range(9)]; hold(0.6)
for i in range(4): t.box('wood', 1.7, 2.2, -0.4 + 0.02 * i, 0.0 + 0.02 * i, y - 0.05 + i * 0.2, y + 0.13 + i * 0.2, dim(0xcfae84, 0.88 + 0.06 * i), '')
hold(1.0); L.parasol(*P(4.2, 25.6), 0x9cc4a0, r=1.6, h=2.4); L.aframe(*P(1.4, 23.3), W, [('MANSIKAT', 0.13, 0xffb3b8), ('LOPPU!', 0.17, 0xfff0d0)]); L.donut(*P(6.5, 35.5), 4.0, 1.7, 0.6, dark=0.62); L.burn(P(-3.6, 41.5), P(-5.4, 27.5), 0.7, dark=0.6)
L.pylon(*P(-13.4, -40.0), N, 5.2, 3.3, 0x3f3a5e, [('REKKAPERJANTAI', 0.3, 0xffd9a0, True), ('BÄNDI   KAHVI   MAKKARA', 0.17, 0xffb3cf, True), ('TERVETULOA', 0.24, 0xc8f0ec, True)], edge=PINK)      # ("lorry Friday; band, coffee, sausage; welcome")

# ---- benches, a few tables of spools by the dance floor, light green slats as the square's own
def bench(u, v, deg):
    T = L.T(*P(u, v), deg); y = L.gy(T); t = T.small(); hold(0.6)
    for i in range(4): t.box('wood', -0.95, 0.95, -0.2 + i * 0.12, -0.1 + i * 0.12, y + 0.44, y + 0.475, 0x9cc4a0, '')
    for i in range(3): t.box('wood', -0.95, 0.95, -0.27 - i * 0.03, -0.24 - i * 0.03, y + 0.55 + i * 0.13, y + 0.65 + i * 0.13, 0x9cc4a0, '')
    for s in (-1, 1): t.bar('metal', (s * 0.75, 0.22, y), (s * 0.75, 0.2, y + 0.44), 0.05, 0.04, 0x3f434f); t.bar('metal', (s * 0.75, -0.2, y), (s * 0.75, -0.34, y + 0.92), 0.05, 0.04, 0x3f434f); t.bar('metal', (s * 0.75, -0.2, y + 0.42), (s * 0.75, 0.22, y + 0.42), 0.05, 0.04, 0x3f434f)
    hold(1.0); L.solid(T, -0.95, 0.95, -0.3, 0.25, y + 0.6)
for u, v, g in ((-13.6, 1.4, E), (-13.6, -5.0, E), (21.0, -10.6, D + 20), (20.0, 13.6, N - 20), (-13.4, 30.0, E)): bench(u, v, g)
for u, v in ((11.4, -4.6), (10.8, 6.6)): L.reel(*P(u, v)); x, z = P(u, v); T = L.T(x, z).small(); y = L.gy(T) + 0.72; [T.lathe('paint', 0.25 * math.cos(i * 2.1), 0.25 * math.sin(i * 2.1), [(0.03, y), (0.042, y + 0.11)], (0xf4f0e6, 0xe58f9e, 0x8fc4c8)[i], 7, cap=False) for i in range(3)]
for u, v, g, c in ((10.2, -5.6, 330, 0xd98aa0), (12.6, -5.4, 20, 0x8f86b8), (9.6, 7.2, 200, 0x5f9ea8), (11.6, 7.8, 150, 0xe0a860)): L.chair(*P(u, v), g + D, c)
L.done()
