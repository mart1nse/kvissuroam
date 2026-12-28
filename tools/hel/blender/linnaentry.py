"""The place before Linnanmäki's gate, where a player comes to stand (Martin, 28 Dec 2026: "just make it a lot nicer ... let the spawn be there"): a sunburst of paving over
the street round the mast with the ring of letters, bulbs strung out from the mast's star over all of it, the arch's rim in a rainbow of bulbs, both pink walls dressed as a
funfair's fronts, two ticket kiosks, a golden horse in a round bed, lamp posts with their light on the ground, a border of flowers along the bank.
The gate itself is linnagate.py's, whose frame this one takes: u along the street (to the right as one stands before the gate), v out to the street.
    <Blender python> tools/hel/blender/linnaentry.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BULB, CREAM, GOLD, GREEN, IRON, PINK, RAINBOW, RED, SCRIPT, TAU, TEAL, VIOLET, WARM, WHITE, YELLOW, G, Turn, blob, bulbring, bulbs, ceiling, dim, disc, done,  # noqa: E402,F401
                   flag, front, gy, hoop, horse, lamppost, mixed, pieces, planter, posy, swag, tent, word, zone)
from parts import Face  # noqa: E402

Z = zone('linnaentry', (-218.0, 7700.0)); S, O = Z.S, Z.o
A = Z.at(-224.5, 7706.8, -135.0); F = A.small(); MAST = (-0.3, 5.0); HOME = (-5.4, 13.6)          # (HOME: where a player's car stands: src/world/hel/world.js)
CORAL, SAND, MINT, NIGHT, CREAMY, LEAF = 0xe4808c, 0xf2e6cc, 0x7fc4b8, 0x3a2350, 0xfff0d0, 0x7fae62
def xz(u, v): a, b = A.P(u, v); return a + O[0], b + O[1]
def ground(u, v): return gy(A, u, v)


def pool(u, v, r, col=WARM, k=0.3, n=14):
    """Light lying on the ground, r metres, gone at its edge."""
    c = [(((col >> s) & 255) / 255) ** 2.2 * k * 0.6 for s in (16, 8, 0)]; L = ((0.0, 1.0), (0.3, 0.6), (0.62, 0.2), (1.0, 0.0))
    P = lambda t, i: (lambda p: (*A.P(*p), ground(*p) + 0.07))((u + r * t * math.cos(TAU * i / n), v + r * t * math.sin(TAU * i / n)))
    for (t0, k0), (t1, k1) in zip(L, L[1:]):
        for i in range(n):
            q = [P(t0, i), P(t0, i + 1), P(t1, i + 1), P(t1, i)]; m = [tuple(e * w for e in c) for w in (k0, k0, k1, k1)]
            if t0 == 0: q, m = q[1:], m[1:]
            p = [(a, y - Z.f.y0, b) for a, b, y in q]; a, b, e = p[:3]
            if (b[2] - a[2]) * (e[0] - a[0]) - (b[0] - a[0]) * (e[2] - a[2]) < 0: p.reverse(); m.reverse()
            Z.f.f.append(Face('glow', p, m, (0, 1, 0), lit=True))


# ---------------------------------------------------------------- the street: a sunburst round the mast
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
def edge(u):
    """How far out the street goes there: to the foot of the bank."""
    y, v = ground(u, 8.0), 9.0
    while v < 14 and ground(u, v) < y + 0.3: v += 0.1
    return v - 0.3


MID, HALF = (-5.4, 9.0), (10.0, 11.0)                                  # (the forecourt cut into the bank: tools/hel/linnacourt.py)
OVAL = lambda more=0.0, n=40: [(MID[0] + (HALF[0] + more) * math.cos(TAU * i / n), MID[1] + (HALF[1] + more) * math.sin(TAU * i / n)) for i in range(n)]
E = {u: edge(u) if abs(u - MID[0]) > HALF[0] + 1 else 10.5 for u in range(-26, 25, 2)}; E = {u: sum(E.get(u + d, E[u]) for d in (-2, 0, 2)) / 3 for u in E}
ROAD = Polygon([(-24, 0.6), (-7.1, 0.6), (-7.1, 5.0), (7.1, 5.0), (7.1, 1.0), (22, 1.0)] + [(u, E[u]) for u in sorted(E, reverse=True) if -24 <= u <= 22]).union(Polygon(OVAL(0.2)).intersection(Polygon([(-40, 5.02), (40, 5.02), (40, 40), (-40, 40)])))
STREET = ROAD.intersection(Point(*MAST).buffer(17.4, 32))
RINGS, WEDGES = (1.2, 4.4, 7.6, 10.8, 14.0, 17.0, 17.5), 24
def laid(P, col):
    """Paving of one colour over a piece of the street, on the ground as it is drawn: each square of 2 m in its two triangles, whose heights are not those a wheel feels."""
    for g in getattr(P, 'geoms', [P]):
        if g.geom_type != 'Polygon' or g.area < 0.03: continue
        q = Polygon([xz(*p) for p in g.exterior.coords]).buffer(0); x0, z0, x1, z1 = q.bounds
        for i in range(math.floor(x0 / 2), math.ceil(x1 / 2)):
            for j in range(math.floor(z0 / 2), math.ceil(z1 / 2)):
                c = {(a, b): G(2 * (i + a), 2 * (j + b)) for a in (0, 1) for b in (0, 1)}
                for up in (0, 1):
                    e = q.intersection(Polygon([(2 * (i + a), 2 * (j + b)) for a, b in ((up, up), (1, 0), (0, 1))]))
                    if e.is_empty or e.area < 0.004: continue
                    h = (lambda u, w: c[1, 1] + (c[0, 1] - c[1, 1]) * (1 - u) + (c[1, 0] - c[1, 1]) * (1 - w)) if up else (lambda u, w: c[0, 0] + (c[1, 0] - c[0, 0]) * u + (c[0, 1] - c[0, 0]) * w)
                    for f in pieces(e): Z.f.face('pavers', [(x - O[0], z - O[1], h(x / 2 - i, z / 2 - j) + 0.06) for x, z in f], dim(col, 0.96 + 0.08 * (((i * 7 + j * 5) % 9) / 9)), (0, 0, 1))


for i, (r0, r1) in enumerate(zip(RINGS, RINGS[1:])):
    if r1 - r0 < 1: laid(STREET.intersection(Point(*MAST).buffer(r1, 24).difference(Point(*MAST).buffer(r0, 24))), 0xc8a24a); continue
    for j in range(WEDGES):
        a, b = TAU * (j + 0.5) / WEDGES, TAU * (j + 1.5) / WEDGES; q = Polygon([(MAST[0] + r * math.cos(w), MAST[1] + r * math.sin(w)) for r, w in ((r0, a), (r1, a), (r1, (a + b) / 2), (r1, b), (r0, b), (r0, (a + b) / 2))])
        laid(STREET.intersection(q), (CORAL, SAND, MINT, SAND)[(j + i) % 4] if (i + j) % 2 == 0 or i % 2 else SAND if j % 2 else CORAL)

# ---------------------------------------------------------------- the mast: a candy stripe, its star, bulbs strung out from it
U, V = MAST; y = ground(U, V); N = 14
RAD = lambda h: 0.6 + (0.52 - 0.6) * (h - y - 1.5) / (39.1 - y) if h < 40.6 else 0.4 + (0.32 - 0.4) * (h - 41.0) / 5.4
for i in range(5 * N):
    h = lambda k: y + 1.75 + (40.45 - y - 1.75) * k / (5 * N); a, b = TAU * i / N, TAU * (i + 1) / N; P = lambda w, q: (U + (RAD(q) + 0.025) * math.cos(w), V + (RAD(q) + 0.025) * math.sin(w), q)
    A.face('paint', [P(a, h(i)), P(b, h(i + 1)), P(b, h(i + 1) + 0.5), P(a, h(i) + 0.5)], RED, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0))
for d in ((0, 1, 0), (0, -1, 0)): disc(A, 'lamp', (U, V + 0.1 * d[1], 47.5), d, 1.15, 0xffd45e, 5, True, star=0.45); disc(A, 'lamp', (U, V + 0.13 * d[1], 47.5), d, 0.7, 0xfff3c4, 5, True, star=0.45)
for h, r in ((41.6, 0.5), (43.2, 0.45), (44.8, 0.42)): bulbring(F, U, V, r, h, 10, BULB, 0.07)
pool(U, V, 7.5, WARM, 0.34, 18)

LAMPS = [(-17.0, 0.4), (-16.9, 11.0), (-12.6, 18.6), (1.8, 18.6), (6.6, 11.4), (15.8, 11.2), (19.6, 0.6)]
for u, v in LAMPS: lamppost(Z, *xz(u, v), 4.8); pool(u, v, 5.0, WARM, 0.42)
for i, (u, v) in enumerate(LAMPS): swag(A, (U, V, 45.6), (u, v, ground(u, v) + 5.0), 1.5, 0.75, RAINBOW if i % 2 else BULB, 0.085)
for u, v, h in ((-17.9, -7.8, 42.6), (-7.9, -8.3, 42.6), (7.2, -1.3, 42.3), (26.8, -1.3, 42.3)): swag(A, (U, V, 45.6), (u, v, h), 1.3, 0.75, BULB if abs(u) > 10 else RAINBOW, 0.085)

# ---------------------------------------------------------------- the arch's rim in a rainbow of bulbs, a sun in its middle
U0, U1 = -7.0, 6.6; RIMY = lambda f: 43.25 + 1.7 * math.sin(math.pi * f)
for q, c in enumerate((RED, 0xf08a2c, 0xf6d23c, 0x58b850, 0x3f94dc, 0x9a68d8)):
    bulbs(F if q in (1, 4) else A, [(U0 + (U1 - U0) * (i + 0.5 * (q % 2)) / 34, 1.52, RIMY((i + 0.5 * (q % 2)) / 34) + 0.12 - 0.16 * q) for i in range(35 - q % 2)], mixed(c, 0xffffff, 0.15), 0.075, (0, 1, 0))
um = (U0 + U1) / 2; ys = 45.35


def sunburst(t, u, v, y, r, cols, n=9, heart=True, half=True):
    """A rising sun of lit rays on a board, bulbs round its rim, its heart a gold disc: read from +v."""
    s = math.pi if half else TAU; a = lambda i: s * i / n; P = lambda w, q, o: (u + q * math.cos(w), v + o, y + q * math.sin(w))
    for i in range(n):
        t.face('lamp', [P(0, 0, 0.0), P(a(i), r, 0.0), P((a(i) + a(i + 1)) / 2, r, 0.0), P(a(i + 1), r, 0.0)], cols[i % len(cols)], (0, 1, 0), True)
        t.face('paint', [P(0, 0, -0.12), P(a(i), r, -0.12), P((a(i) + a(i + 1)) / 2, r, -0.12), P(a(i + 1), r, -0.12)], 0x8a4a5c, (0, -1, 0))
    m = 2 * n; t.tube('paint', [P(s * i / m, r, -0.03) for i in range(m + 1)], 0.09, GOLD, 5); bulbs(t.small(), [P(s * (i + 0.5) / m, r - 0.02, 0.1) for i in range(m)], BULB, 0.085, (0, 1, 0))
    if heart: t.face('lamp', [P(s * i / 10, r * 0.34, 0.03) for i in range(11 if half else 10)], 0xffd66a, (0, 1, 0), True); t.face('lamp', [P(s * i / 10, r * 0.24, 0.05) for i in range(11 if half else 10)], 0xfff0bc, (0, 1, 0), True)


sunburst(A, um, 1.6, ys - 0.45, 1.9, (0xd8504c, 0xf4dca8), 11)

# ---------------------------------------------------------------- the pink walls as a funfair's fronts
def poster(W, s, y0, w, h, k):
    """A lit case with an invented picture: a big wheel, a train over a hill, a balloon, a tent, a swing ride."""
    N = W.dirs()[0]; q = lambda a, b, e, o=0.13: (s + a * w / 2, o, y0 + b * h + e)
    W.box('paint', s - w / 2 - 0.09, s + w / 2 + 0.09, 0, 0.11, y0 - 0.09, y0 + h + 0.09, GOLD, 'b'); sky = (0x2f5f9c, 0x8a3a78, 0x2a8a8c, 0xc8603c, 0x4a3a8c)[k % 5]
    for a, b, f in ((0, 0.34, 0.75), (0.34, 0.67, 1.0), (0.67, 1, 1.25)): W.quad('lamp', [q(-1, a, 0), q(1, a, 0), q(1, b, 0), q(-1, b, 0)], dim(sky, f), N, True)
    R = lambda a, b, r, n, c, o=0.15: W.quad('lamp', [q(a, b, 0, o) if n == 0 else (s + a * w / 2 + r * math.cos(TAU * i / n), o, y0 + b * h + r * math.sin(TAU * i / n)) for i in range(n)], c, N, True)
    P = lambda pts, c, o=0.15: W.quad('lamp', [q(a, b, 0, o) for a, b in pts], c, N, True)
    P([(-1, 0), (1, 0), (1, 0.12), (0, 0.2), (-1, 0.14)], 0x3f8a54, 0.14)
    if k % 5 == 0:
        c = (0, 0.55); r = w * 0.36; R(*c, r, 16, 0xf6d870); R(*c, r * 0.86, 16, dim(sky, 0.9), 0.16)
        for i in range(8): a = TAU * i / 8; R(2 * r * math.cos(a) / w, c[1] + r * math.sin(a) / h, 0.09, 6, RAINBOW[i % 7], 0.18)
        for i in range(4): a = math.pi * i / 4; d = (math.cos(a), math.sin(a)); W.quad('lamp', [(s + d[0] * r * e - d[1] * o, 0.17, y0 + 0.55 * h + d[1] * r * e + d[0] * o) for e, o in ((-1, -0.02), (1, -0.02), (1, 0.02), (-1, 0.02))], 0xf6d870, N, True)
        P([(-0.45, 0.1), (-0.3, 0.1), (0.05, 0.55), (-0.05, 0.55)], CREAMY, 0.17); P([(0.3, 0.1), (0.45, 0.1), (0.05, 0.55), (-0.05, 0.55)], CREAMY, 0.17)
    elif k % 5 == 1:
        H = [(-1 + 2 * i / 12, 0.4 + 0.24 * math.sin(i * 0.9 + 0.6)) for i in range(13)]
        for a, b in zip(H, H[1:]): P([a, b, (b[0], b[1] + 0.03), (a[0], a[1] + 0.03)], 0xf6c84a); P([(a[0] - 0.02, 0.1), (a[0] + 0.02, 0.1), (a[0] + 0.02, a[1]), (a[0] - 0.02, a[1])], CREAMY, 0.145)
        for i in (2, 3, 4): R(H[i][0], H[i][1] + 0.075, 0.11, 6, RED, 0.17)
    elif k % 5 == 2:
        for i, c in enumerate((RED, 0xfff0d0, RED, 0xfff0d0, RED)): a, b = -0.55 + 0.22 * i, -0.33 + 0.22 * i; e = lambda x: 0.21 * math.sqrt(max(0, 1 - (x / 0.56) ** 2)); P([(a, 0.62 - e(a)), (b, 0.62 - e(b)), (b, 0.62 + e(b)), (a, 0.62 + e(a))], c)
        P([(-0.14, 0.27), (0.14, 0.27), (0.18, 0.35), (-0.18, 0.35)], 0xd8a04a)
    elif k % 5 == 3:
        for i in range(6): a, b = -0.75 + 0.25 * i, -0.5 + 0.25 * i; c = RED if i % 2 else 0xfff0d0; P([(a, 0.12), (b, 0.12), (b * 0.95, 0.46), (a * 0.95, 0.46)], c); P([(a * 1.1, 0.46), (b * 1.1, 0.46), (0, 0.78)], c)
        R(0, 0.82, 0.1, 5, 0xffd45e, 0.17)
    else:
        P([(-0.05, 0.1), (0.05, 0.1), (0.05, 0.7), (-0.05, 0.7)], CREAMY); P([(-0.6, 0.7), (0.6, 0.7), (0.3, 0.82), (-0.3, 0.82)], 0xf6c84a)
        for i in range(4): a = -0.6 + 0.4 * i; b = a * 1.35; P([(a - 0.01, 0.7), (a + 0.02, 0.7), (b + 0.02, 0.42), (b - 0.01, 0.42)], CREAMY); R(b, 0.4, 0.09, 6, RAINBOW[i], 0.17)
    for i in range(6):
        for e in (-1, 1): W.quad('lamp', [(s + e * (w / 2 + 0.045) + a, 0.12, y0 + h * (i + 0.5) / 6 + b) for a, b in ((0.04, 0), (0, 0.05), (-0.04, 0), (0, -0.05))], BULB, N, True)


def awning(t, u0, u1, v, y, cols, out=1.0, drop=0.5, w=0.55):
    """Striped cloth with round scallops, bulbs along its edge."""
    n = max(4, round((u1 - u0) / w))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; c = cols[i % len(cols)]; q = v + out; z0 = y - drop
        t.face('sheet', [(a, v, y), (b, v, y), (b, q, z0), (a, q, z0)], c, (0, 1, 2)); t.face('sheet', [(a, q, z0), (b, q, z0), (b, q, z0 - 0.14), (a + (b - a) * 0.75, q, z0 - 0.28), (a + (b - a) * 0.25, q, z0 - 0.28), (a, q, z0 - 0.14)], c, (0, 1, 0))
        t.face('lamp', [(a, v, y - 0.03), (b, v, y - 0.03), (b, q, z0 - 0.03), (a, q, z0 - 0.03)], dim(mixed(c, 0xffb96a, 0.4), 0.62), (0, -1, -2), True)
    bulbs(t.small(), [(u0 + (u1 - u0) * i / (2 * n), v + out + 0.04, y - drop + 0.02) for i in range(2 * n + 1)], BULB, 0.06, (0, 1, 0))


def wallframe(a, b):
    """A frame before a wall from a to b (map), its u from the middle of it, +v out to who looks at it; and half its length."""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = math.dist(a, b); return Z.at(*m, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), L / 2


def bulbrow(t, u0, u1, v, y, step=0.55, col=BULB): n = round((u1 - u0) / step); bulbs(t, [(u0 + (u1 - u0) * i / n, v, y) for i in range(n + 1)], col, 0.075, (0, 1, 0))


# the smaller one, left of the gate: TIVOLI under a rising sun
a, b = (-217.4, 7725.2), (-225.1, 7718.3); t, h = wallframe(a, b); f = t.small(); W = front(Z, a, b, 38.0, CORAL, 'panels', 0.13); g = min(gy(t, u) for u in (-h, 0, h)); v = 0.16
sunburst(t, 0, v + 0.02, 41.95, 2.5, (0xc84a58, 0xf6dca4, 0x3f9a96, 0xf6dca4), 12)
t.box('paint', -4.0, 4.0, v - 0.05, v + 0.14, g + 4.35, g + 6.45, NIGHT, ''); word(t, 'Tivoli', 0, v + 0.18, g + 4.85, 1.3, 0xffd982, True, 0.0, SCRIPT)
for y_ in (g + 4.45, g + 6.35): bulbrow(f, -3.9, 3.9, v + 0.2, y_, 0.5)
for u in (-3.9, 3.9): bulbs(f, [(u, v + 0.2, g + 4.45 + 1.9 * i / 4) for i in range(1, 4)], BULB, 0.075, (0, 1, 0))
for e in (-1, 1): disc(t, 'lamp', (e * 3.1, v + 0.18, g + 5.4), (0, 1, 0), 0.42, 0xff8fb0, 5, True, star=0.45)
awning(t, -h + 0.5, h - 0.5, v, g + 4.2, (0xd23c48, 0xf6ead0)); bulbrow(f, -h + 0.3, h - 0.3, v + 0.05, 41.72)
for i, s in enumerate((2.0, 5.17, 8.34)): poster(W, s, g + 0.75, 1.7, 2.35, i)
u0, v0 = -12.8, -5.8; pool(u0, v0, 6.0, WARM, 0.4)

# the long one, right of it: TERVETULOA (welcome)
a, b = (-230.4, 7703.0), (-245.0, 7688.5); t, h = wallframe(a, b); f = t.small(); W = front(Z, a, b, 28.6, CORAL, 'panels', 0.13, foot=28.4); v = 0.16
t.box('paint', -7.2, 7.2, v - 0.05, v + 0.14, 39.75, 41.3, NIGHT, ''); word(t, 'TERVETULOA', 0, v + 0.18, 40.12, 0.85, tuple(mixed(c, 0xffffff, 0.22) for c in RAINBOW), True, space=1.18)
for y_ in (39.85, 41.2): bulbrow(f, -7.1, 7.1, v + 0.2, y_, 0.55)
bulbrow(f, -h + 0.3, h - 0.3, v + 0.05, 41.42)
for u, r in ((-8.7, 1.5), (0.0, 2.3), (8.7, 1.5)): sunburst(t, u, v + 0.02, 41.55, r, (0xf6dca4, 0x8a5ac0, 0xf6dca4, 0x3f9a96) if r > 2 else (0xf6dca4, 0xc84a58), 12 if r > 2 else 9)
for i, s in enumerate((1.9, 4.5, 7.4, 10.3, 13.2, 16.1, 18.7)):
    y_ = W.yg(s)
    if i % 2: awning(t.turn((s - h, 0), 0.0), -1.45, 1.45, v, y_ + 6.75, (0x2f8f94, 0xf6ead0), 0.7, 0.4, 0.48); poster(W, s, y_ + 1.2, 1.8, 2.5, i // 2 + 2)
    else: disc(t, 'lamp', (s - h, v, y_ + 5.4), (0, 1, 0), 0.62, 0xffd45e, 5, True, star=0.45); [disc(t, 'lamp', (s - h, v, y_ + q), (0, 1, 0), r, c, 5, True, star=0.45) for q, r, c in ((4.0, 0.34, 0xff9ab8), (6.8, 0.34, 0xff9ab8))]
for u in (-6.0, 0.0, 6.0): pool(8.0 + (u + h) * 0.96, 1.4, 4.6, WARM, 0.34)
for i, e in enumerate((0.3, 5.0, 15.4, 20.2)): flag(t, e - h, 0.0, 41.5, 3.2, RAINBOW[(2 * i) % 7], 1.3, 0.8)


# ---------------------------------------------------------------- the kiosks at both sides of the steps
def kiosk(u, v, deg, cols, k):
    """A round ticket kiosk: eight sides of candy stripes, lit panes over a counter, a striped onion of a roof."""
    t = Z.at(*xz(u, v), deg); f = t.small(); g = [gy(t, 1.5 * math.cos(TAU * i / 8), 1.5 * math.sin(TAU * i / 8)) for i in range(8)]; y0, y = min(g) - 0.3, max(g); r = 1.35; a0 = math.pi / 8
    hoop(t, 'stone', 0, 0, r + 0.22, y0, r + 0.22, y + 0.14, 8, 0xb49aa0, a0); hoop(t, 'stone', 0, 0, r + 0.22, y + 0.14, 0.0, y + 0.14, 8, 0xb49aa0, a0)
    hoop(t, 'paint', 0, 0, r, y + 0.14, r, y + 1.05, 24, cols, a0); hoop(t, 'paint', 0, 0, r + 0.16, y + 1.05, r, y + 1.1, 8, GOLD, a0); hoop(t, 'paint', 0, 0, r, y + 1.0, r + 0.16, y + 1.05, 8, GOLD, a0)
    hoop(t, 'lamp', 0, 0, r - 0.06, y + 1.1, r - 0.06, y + 2.25, 8, (0xffd894, 0xf4c47c), a0, True); hoop(t, 'paint', 0, 0, r, y + 2.25, r, y + 2.85, 8, NIGHT, a0)
    for i in range(8): a = a0 + TAU * i / 8; t.tube('paint', [(r * math.cos(a), r * math.sin(a), y + 1.05), (r * math.cos(a), r * math.sin(a), y + 2.9)], 0.06, WHITE, 5)
    n = 16; K = [(r + 0.55, 2.8), (r + 0.35, 3.05), (0.95, 3.35), (0.85, 3.7), (0.95, 4.05), (0.7, 4.5), (0.28, 4.9), (0.07, 5.45)]
    for (r0, h0), (r1, h1) in zip(K, K[1:]): hoop(t, 'paint', 0, 0, r0, y + h0, r1, y + h1, n, cols)
    ceiling(t, [((r + 0.53) * math.cos(TAU * i / n), (r + 0.53) * math.sin(TAU * i / n), y + 2.8) for i in range(n)], (0, 0, y + 2.86), 0xf0c890)
    for i in range(n): a, b = TAU * i / n, TAU * (i + 1) / n; m = (a + b) / 2; q = r + 0.55; t.face('paint', [(q * math.cos(a), q * math.sin(a), y + 2.8), (q * math.cos(b), q * math.sin(b), y + 2.8), (q * math.cos(m), q * math.sin(m), y + 2.5)], cols[i % len(cols)], (math.cos(m), math.sin(m), 0))
    bulbring(f, 0, 0, r + 0.58, y + 2.82, 24, BULB, 0.06); bulbring(f, 0, 0, 0.98, y + 4.05, 14, BULB, 0.055)
    for w in (1, -1): disc(t, 'lamp', (0, 0.02 * w, y + 5.75), (0, w, 0), 0.34, 0xffd45e, 5, True, star=0.45)
    for q in range(-1, 2): e = t.turn((r * 0.94 * math.cos(math.pi / 2 + q * math.pi / 2), r * 0.94 * math.sin(math.pi / 2 + q * math.pi / 2)), q * 90.0); word(e, 'LIPUT', 0, 0.02, y + 2.4, 0.3, 0xffdf94)
    x, z = xz(u, v); S.post(x, z, r + 0.2, y + 3); pool(u, v, 4.4, WARM, 0.42)


kiosk(-10.3, 1.4, -135.0, (0xd23c48, 0xf6ead0), 0); kiosk(9.2, 1.3, -135.0, (0x2f8f94, 0xf6ead0), 1)

# ---------------------------------------------------------------- a round bed with a golden horse over it
t = Z.at(*xz(-14.0, -3.4), -135.0); f = t.small(); y0 = min(gy(t, 2.6 * math.cos(TAU * i / 8), 2.6 * math.sin(TAU * i / 8)) for i in range(8)); y = max(gy(t, 2.6 * math.cos(TAU * i / 8), 2.6 * math.sin(TAU * i / 8)) for i in range(8)) + 0.3
for r, h0, h1, c in ((2.6, y0 - 0.3, y, 0xb08a90), (1.65, y, y + 0.55, 0xb08a90), (0.72, y + 0.5, y + 1.2, 0xc8a2a4)):
    hoop(t, 'stone', 0, 0, r, h0, r, h1, 20, (c, dim(c, 0.94))); hoop(t, 'stone', 0, 0, r, h1, r - 0.3, h1, 20, dim(c, 1.12)); hoop(t, 'paint', 0, 0, r - 0.3, h1 - 0.02, 0.0, h1 - 0.02, 20, 0x3d5c38)
for i in range(13): a = TAU * i / 13; posy(f, (2.0 * math.cos(a), 2.0 * math.sin(a), y), 0.44, ((PINK, 0xf6eee0), (0xf4d84a, 0xf09a3c), (0x9a78d8, 0xf6eee0))[i % 3], 7, LEAF)
for i in range(7): a = TAU * i / 7; posy(f, (1.08 * math.cos(a), 1.08 * math.sin(a), y + 0.55), 0.42, (RED, 0xf07a8c), 7, LEAF)
horse(t, 0, 0, y + 2.45, 0.0, 0xf0c050, RED, 0xfff0d0, 1.55, (y + 1.1, y + 4.3)); t.lathe('lamp', 0, 0, [(0.05, y + 4.25), (0.2, y + 4.45), (0.05, y + 4.65)], 0xffe6a8, 8, False)
bulbring(f, 0, 0, 2.62, y - 0.08, 30, BULB, 0.06); x, z = xz(-14.0, -3.4); S.post(x, z, 2.6, y); pool(-14.0, -3.4, 5.6, 0xffc890, 0.3, 18)

# ---------------------------------------------------------------- flowers along the foot of the bank and of the long wall, tubs by the steps
BEDS = ((PINK, 0xf6eee0), (0xf4d84a, 0xf6eee0), (0xf07a5c, 0xf4d84a), (0x9a78d8, PINK))
c = [p for p in ROAD.buffer(0.35).exterior.coords if p[1] > 10.2 and -23 < p[0] < 21]; k = max(range(len(c)), key=lambda i: math.dist(c[i], c[i - 1])); c = c[k:] + c[:k]          # (its far side, from one end to the other)
def clump(u, v, r, cols, n=7, seed=0):
    """Flowers thick over a low cushion of leaves: big plain heads, seen from across the street."""
    y = ground(u, v); a0 = 2.4 * seed; blob(F, 'paint', (u, v, y), (r, r, r * 0.62), (LEAF, 0x6f9c58)[seed % 2], 7, 2, -0.1)
    for i in range(n): a = a0 + 2.4 * i; h = 0.35 + 0.62 * ((i * 0.618) % 1); q = math.sqrt(1 - h * h * 0.9); disc(F, 'paint', (u + r * 1.02 * q * math.cos(a), v + r * 1.02 * q * math.sin(a), y + r * (0.66 * h + 0.08)), (q * math.cos(a), q * math.sin(a), h + 0.35), r * 0.27, cols[i % 2], 5, False, a)


def border(line, step, r, n=7, stones=False, loose=0.0):
    """Flowers along a line, their colours changing every few metres; stones: a low kerb before them; loose: how far they stand off it, as sown."""
    l = LineString(line); m = round(l.length / step)
    for i in range(m):
        e = ((i * 0.618) % 1 - 0.5) * 2 * loose; o = ((i * 0.382 + 0.2) % 1 - 0.5) * 2 * loose; p = l.interpolate(max(0, (i + 0.5) * step + e)); u, v = p.x + o * 0.6, p.y + o
        if min(math.dist((u, v), q) for q in LAMPS) > 0.7 and math.hypot((u - MID[0]) / HALF[0], (v - MID[1]) / HALF[1]) > 1.02: clump(u, v, r * (0.85 + 0.4 * ((i * 0.733) % 1)), BEDS[(i // 5) % 4], n, i)
    if stones:
        e = l.parallel_offset(0.5, stones, join_style=1).simplify(0.05); m = round(e.length / 1.5); Q = [e.interpolate(e.length * i / m) for i in range(m + 1)]
        for a, b in zip(Q, Q[1:]): F.bar('stone', (a.x, a.y, ground(a.x, a.y) + 0.08), (b.x, b.y, ground(b.x, b.y) + 0.08), 0.18, 0.28, 0xcbb0b0)


side = 'left' if ROAD.contains(LineString(c).parallel_offset(1.0, 'left').interpolate(0.5, normalized=True)) else 'right'
border(c, 0.72, 0.42, stones=side)
for more, e in ((1.7, 0.95), (3.2, 1.05), (5.0, 1.3)): border([p for p in OVAL(more, 60) if p[1] > 12.0 + more], e, 0.42, 6, loose=0.7)                       # (and sown up the bank behind the car)
for i in range(26): u = 7.6 + i * 0.75; clump(u, -0.75, 0.42 + 0.08 * (i % 2), BEDS[(i // 4) % 4], 7, i)
for u, v in ((-11.2, 5.6), (7.3, 5.2), (-17.6, 3.2)): planter(*xz(u, v), 0.62, (PINK, 0xf4d84a, 0xf6eee0), box=0xe6d8c4)
S.clear(*[xz(*p) for p in ((-24, 0), (-19, -7.6), (-7.0, -8.0), (-7.0, -1.2), (28, -1.2), (28, 1.0), (22, 1.2), (22, 12.5), (6.6, 13.0), (4.0, 24.0), (-14.8, 24.0), (-17.4, 13.0), (-24, 12.5))])
S.ground('pavers', *[xz(*p) for p in STREET.exterior.simplify(0.15).coords[:-1]])
Z.save(reach=(1.2, 0.5))
