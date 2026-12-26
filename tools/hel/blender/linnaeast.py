"""Linnanmäki's east side: Kingi's castle and its café, Swingi, the chain carousel, the station of the wooden coaster with its long roof and storehouses, the popcorn bar
Strösseli, the water maze, the long hall of games with its clown, the clown's house, the magic circus, the haunted lane, the halls behind them, the old brick reservoir and
the brick office. Sizes from the city's 3D houses and the air photos, looks from open photographs (Mapillary, Wikimedia Commons) and the park's own, which are only looked
at; no other firm's name on anything.
    <Blender python> tools/hel/blender/linnaeast.py          (its panes get their rooms from src/world/landrooms.js)"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from linna import (BLACK, BLUE, BULB, CREAM, FONT, GOLD, GREEN, GREY, IRON, ORANGE, PINK, PLAN, RAINBOW, RED, SCRIPT, SERIF, TAU, TEAL, VIOLET, WARM, WHITE, YELLOW, G, around, barrel, bench,  # noqa: E402
                   blob, bulbring, bulbs, carpet, ceiling, crate, dim, disc, done, dots, flag, flat, front, gabled, gy, hoop, lamppost, mixed, planter, pole, posy, rail, slab, stall, swag, table,
                   tent, treebench, walls, word, zone)

Z = zone('linnaeast', (-150.0, 7840.0)); S, O = Z.S, Z.o; T = Z.at(*O); F = T.small(); R = random.Random(23)
for base, x, q in ((3756, -130.2, 7914.2), (3759, -102.2, 7894.2), (3833, -188.7, 7877.5), (3930, -143.3, 7851.2), (3976, -153.2, 7717.6), (4048, -170.5, 7760.8), (4090, -161.8, 7734.9), (4091, -162.9, 7767.5),
                   (4098, -155.8, 7767.5), (4100, -114.0, 7760.9), (4160, -129.4, 7822.0), (4208, -149.7, 7767.9), (4213, -155.6, 7797.3), (4350, -122.2, 7796.6)): S.house(base, x, q, hide=True)
L = lambda x, q: (x - O[0], q - O[1])
SOFFIT, ROCK, STONE = 0xd8b88a, 0x7f7a74, 0x8d8a86


def fr(a, b, out=0.0):
    """A frame on the wall from a to b (map x, z; a on the left from outside): u along it from its middle, +v towards the street."""
    t = Z.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); return t.turn((0, out), 0.0)


ANG = lambda u, v, r, d, y: (u + r * math.cos(math.radians(d)), v + r * math.sin(math.radians(d)), y)


def arch(t, part, u, v, w, y0, y1, col, d=0.16, th=0.16, n=9, lit=None):
    """A round-headed frame standing on the wall at v (its opening w wide, its crown at y1), what is behind it lit in `lit`."""
    r = w / 2; ys = y1 - r; P = [(u - r, y0), (u - r, ys)] + [(u + r * math.cos(a), ys + r * math.sin(a)) for a in [math.pi - math.pi * i / n for i in range(1, n)]] + [(u + r, ys), (u + r, y0)]
    if lit is not None: t.face('lamp', [(a, v + 0.02, b) for a, b in P], lit, (0, 1, 0), True)
    for (a, b), (c, e) in zip(P, P[1:]): t.bar(part, (a, v + d / 2, b), (c, v + d / 2, e), d, th, col, 'az') if abs(a - c) < 1e-6 else t.bar(part, (a, v + d / 2, b), (c, v + d / 2, e), d, th, col, 'az')


# ---------------------------------------------------------------- Kingi's castle
def kingi():
    """A gate tower of rough stone under a bell of red-brown shingles, two round turrets with pointed roofs, an eight-sided ring of grey shingles round the tower's foot."""
    c = (-150.5, 7892.5); t = Z.at(*c); f = t.small(); g = 38.7; SH, TILE, BROWN = 0x6d7176, 0xa4513c, 0x54382c; V = [180 + 45 * i for i in range(2, 8)] + [180 + 360]                          # (the ring's corners but where the gate stands: 270 the north one, round by the east to 180)
    V = [-90 + 45 * i for i in range(7)]; H1, H2 = g + 3.0, g + 5.1
    for a, b in zip(V, V[1:]):
        m = (a + b) / 2; o = (math.cos(math.radians(m)), math.sin(math.radians(m)))
        for r0, y0, r1, y1, s in ((9.2, H1 - 0.15, 7.3, H2, 1), (5.4, H1 - 0.15, 7.3, H2, -1)): t.face('pantiles', [ANG(0, 0, r0, a, y0), ANG(0, 0, r0, b, y0), ANG(0, 0, r1, b, y1), ANG(0, 0, r1, a, y1)], SH, (o[0] * s, o[1] * s, 0.9)); t.face('paint', [ANG(0, 0, r0, a, y0 - 0.16), ANG(0, 0, r0, b, y0 - 0.16), ANG(0, 0, r0, b, y0), ANG(0, 0, r0, a, y0)], BROWN, (o[0] * s, o[1] * s, 0))
        gg = min(gy(t, *ANG(0, 0, 8.7, x, 0)[:2]) for x in (a, m, b)) - 0.4; p, q = ANG(0, 0, 8.7, a, 0), ANG(0, 0, 8.7, b, 0)
        W = t.front(q[:2], p[:2], H1, gg, 0x9a9489, part='plaster', proud=0.0, yg=lambda s, u=gg: u + 0.4, seed=int(a + 200)); l = math.dist(p[:2], q[:2])
        for i in range(1 if a > 60 else 2): s = l * (i + 0.5) / (1 if a > 60 else 2); W.win(s, 0.9, g + 1.0, g + 2.2, (2, 2), frame=WHITE, case=0.1, cc=BROWN, curtain=False, lit=False, depth=0.1); [W.box('paint', s + k * 0.8 - 0.2, s + k * 0.8 + 0.2, 0.01, 0.06, g + 0.95, g + 2.25, 0xc84a40, 'b') for k in (-1, 1)]
        W.zone(gg, g + 0.6, STONE, 'rubble'); done(W)
        for x in ((a, m) if b < V[-1] else (a, m, b)): p = ANG(0, 0, 5.55, x, 0); t.bar('wood', (*p[:2], g - 0.3), (*p[:2], H1), 0.2, 0.2, BROWN, 'az')
        t.face('lamp', [ANG(0, 0, 5.45, a, H1 - 0.2), ANG(0, 0, 5.45, b, H1 - 0.2), ANG(0, 0, 8.6, b, H1 - 0.2), ANG(0, 0, 8.6, a, H1 - 0.2)], 0x8a5a34, (0, 0, -1), True); t.face('paint', [ANG(0, 0, 7.6, a, g - 0.3), ANG(0, 0, 7.6, b, g - 0.3), ANG(0, 0, 7.6, b, H1), ANG(0, 0, 7.6, a, H1)], 0x6a4a38, (-o[0], -o[1], 0))
    # the seats' round balcony in its yard
    t.lathe('boards', 0, 0, [(3.7, g - 0.2), (3.7, g + 1.15)], 0x7a4e32, 20, False); t.lathe('wood', 0, 0, [(3.78, g + 1.15), (3.78, g + 1.3), (2.6, g + 1.32)], 0xa06a3c, 20, False); t.lathe('wood', 0, 0, [(2.6, g + 0.3), (2.6, g + 1.3)], 0x4a3024, 16, False); bulbring(f, 0, 0, 3.8, g + 1.22, 24, WARM, 0.06)
    # the gate tower: its arch looks along `d`
    d = 205.8; p = (-157.9, 7888.9); e = Z.at(*p, d - 90.0); s = e.small(); r = 2.95; w = 1.75; ys = g + 2.0; ST = 0xa89c8a; ha = math.degrees(math.asin(w / r)); top = g + 4.7; n = 20
    A = [90 + ha + (360 - 2 * ha) * i / n for i in range(n + 1)]
    for a, b in zip(A, A[1:]):
        m = (a + b) / 2; back = abs((m - 270 + 180) % 360 - 180) < 38; o = (math.cos(math.radians(m)), math.sin(math.radians(m)), 0); y = g + 3.2 if back else g - 0.5; u = lambda x: math.radians(x) * r
        t_ = [ANG(0, 0, r, a, y), ANG(0, 0, r, b, y), ANG(0, 0, r, b, top), ANG(0, 0, r, a, top)]; e.face('rubble', t_, ST, o, uv=[(u(a), y), (u(b), y), (u(b), top), (u(a), top)]); e.face('rubble', [ANG(0, 0, r - 0.4, a, y), ANG(0, 0, r - 0.4, b, y), ANG(0, 0, r - 0.4, b, top), ANG(0, 0, r - 0.4, a, top)], dim(ST, 0.8), (-o[0], -o[1], 0))
    m = 10                                                                                      # (over the arch: strips from its curve up to the drum)
    for i in range(m):
        x0, x1 = -w + 2 * w * i / m, -w + 2 * w * (i + 1) / m; Y = lambda x: ys + math.sqrt(max(0.0, w * w - x * x)) * 0.95; V_ = lambda x: math.sqrt(r * r - x * x)
        e.face('rubble', [(x0, V_(x0), Y(x0)), (x1, V_(x1), Y(x1)), (x1, V_(x1), top), (x0, V_(x0), top)], ST, (0, 1, 0)); e.face('rubble', [(x0, V_(x0), Y(x0)), (x1, V_(x1), Y(x1)), (x1, V_(x1) - 0.5, Y(x1)), (x0, V_(x0) - 0.5, Y(x0))], dim(ST, 0.7), (0, 0, -1))
        s.bar('paint', (x0 + 0.17, r - 0.55, Y(x0 + 0.17)), (x0 + 0.17, r - 0.55, ys + 0.55 + 0.25 * abs(math.sin(i * 0.9))), 0.07, 0.07, 0x2c2a2e, 'a')
    for y in (ys + 1.35, ys + 0.95): h = math.sqrt(max(0.1, w * w - (y - ys) ** 2)); s.bar('paint', (-h, r - 0.55, y), (h, r - 0.55, y), 0.06, 0.07, 0x2c2a2e, 'az')
    for k in (-1, 1): e.box('rubble', k * w - 0.32 if k < 0 else w, -w if k < 0 else w + 0.32, 1.9, 2.75, g - 0.4, ys, dim(ST, 1.06), 'bt')
    e.lathe('boards', 0, 0, [(r + 0.12, top), (r + 0.22, top + 1.25)], 0x6a4030, 24, False); e.lathe('paint', 0, 0, [(r + 0.2, top), (2.4, top - 0.02)], 0x3a2620, 24, False)
    for i in range(24): a = 360 * i / 24; s.bar('wood', ANG(0, 0, r + 0.2, a, top), ANG(0, 0, r + 0.3, a, top + 1.25), 0.08, 0.1, 0x4a2c22, 'az'); disc(s, 'paint', ANG(0, 0, r + 0.17, a, top + 0.02), ANG(0, 0, 1, a, 0), 0.36, 0x5e382a, 7)
    prof = [(r + 0.75, top + 1.15), (r + 0.1, top + 1.75), (2.62, top + 2.7), (2.42, top + 3.6), (1.95, top + 4.5), (1.15, top + 5.15), (0.45, top + 5.5), (0.24, top + 6.1)]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(24):
            a, b = 360 * i / 24, 360 * (i + 1) / 24; q = [ANG(0, 0, r0, a, y0), ANG(0, 0, r0, b, y0), ANG(0, 0, r1, b, y1), ANG(0, 0, r1, a, y1)]; k = ANG(0, 0, 1, (a + b) / 2, 0); e.face('pantiles', q, (TILE, 0x7a4a3c, 0xb4543f)[(i * 2 + int(y0 * 3)) % 3], (k[0] * (y1 - y0), k[1] * (y1 - y0), r0 - r1))
    e.lathe('paint', 0, 0, [(r + 0.75, top + 1.14), (r + 0.1, top + 1.12)], 0x4a2c22, 24, False)
    e.lathe('paint', 0, 0, [(0.26, top + 6.1), (0.34, top + 6.35), (0.24, top + 6.5)], GOLD, 8, False); e.lathe('paint', 0, 0, [(0.24, top + 6.5), (0.4, top + 6.95), (0.3, top + 7.15), (0.0, top + 7.3)], 0xd2342e, 8, False)
    # its shield, the crown over it
    q = r + 0.62; sh = [(0, g + 4.0), (0.62, g + 4.5), (1.0, g + 5.3), (0.86, g + 6.1), (0, g + 5.95), (-0.86, g + 6.1), (-1.0, g + 5.3), (-0.62, g + 4.5)]
    for k, col, v in ((1.16, 0xb08a58, q), (1.0, 0x6a6460, q + 0.05)): e.face('paint', [(u * k, v, g + 5.15 + (y - g - 5.15) * k) for u, y in sh], col, (0, 1, 0))
    for a, b in zip(sh, sh[1:] + sh[:1]): e.bar('paint', (a[0] * 1.12, q - 0.1, g + 5.15 + (a[1] - g - 5.15) * 1.12), (b[0] * 1.12, q - 0.1, g + 5.15 + (b[1] - g - 5.15) * 1.12), 0.3, 0.14, 0xb08a58, '')
    word(e, 'Kingi', 0, q + 0.08, g + 4.98, 0.66, 0xff3a2c, font=SCRIPT); e.face('paint', [(-0.42, q + 0.03, g + 6.2), (0.42, q + 0.03, g + 6.2), (0.62, q + 0.06, g + 6.75), (0.28, q + 0.05, g + 6.5), (0, q + 0.06, g + 6.95), (-0.28, q + 0.05, g + 6.5), (-0.62, q + 0.06, g + 6.75)], 0xd8a05a, (0, 1, 0)); disc(e, 'paint', (0, q + 0.08, g + 6.42), (0, 1, 0), 0.2, 0xd8302c, 8); bulbs(e, [(-0.6, q + 0.1, g + 6.8), (0, q + 0.1, g + 7.0), (0.6, q + 0.1, g + 6.8)], WARM, 0.07, (0, 1, 0))
    # the turrets
    for x, z_, k in ((-155.3, 7884.1, 1), (-160.05, 7893.95, -1)):
        h = Z.at(x, z_, d - 90.0); j = h.small(); y = gy(h) - 0.4; h.lathe('plaster', 0, 0, [(0.98, y), (0.92, g + 3.1), (1.0, g + 3.2)], 0x8c8880, 14, False)
        for (r0, y0), (r1, y1) in zip([(1.38, g + 3.05), (0.92, g + 3.8), (0.5, g + 4.9), (0.2, g + 6.0), (0.04, g + 6.9)], [(0.92, g + 3.8), (0.5, g + 4.9), (0.2, g + 6.0), (0.04, g + 6.9)]): hoop(h, 'pantiles', 0, 0, r0, y0, r1, y1, 14, (dim(SH, 1.12), SH))
        h.lathe('paint', 0, 0, [(1.36, g + 3.06), (0.9, g + 3.0)], 0x4a3a34, 14, False); h.lathe('paint', 0, 0, [(0.05, g + 6.85), (0.13, g + 7.0), (0.05, g + 7.12), (0.14, g + 7.35), (0.0, g + 7.32)], GOLD, 7, False)
        h.box('glass', -0.42, 0.42, 0.86, 0.97, g + 0.9, g + 2.3, 0x2c343c, 'nb'); [j.bar('paint', (-0.42 + 0.84 * a, 1.0, g + 0.9), (0.42 - 0.84 * a, 1.0, g + 2.3), 0.05, 0.04, WHITE, '') for a in (0, 1)]; [j.box('paint', a, b, 0.96, 1.02, y0, y1, WHITE, 'bn') for a, b, y0, y1 in ((-0.46, 0.46, g + 0.86, g + 0.94), (-0.46, 0.46, g + 2.26, g + 2.34), (-0.46, -0.4, g + 0.9, g + 2.3), (0.4, 0.46, g + 0.9, g + 2.3))]
        for a in (-1, 1): w_ = h.turn(ANG(0, 0, 0.95, 90 - 42 * a, 0)[:2], -42 * a); [w_.box('paint', -0.19, 0.19, 0.0, 0.07, g + 0.85 + 0.25 * i, g + 1.1 + 0.25 * i, (0xc8403a, 0xf0e8dc)[i % 2], 'bnt') for i in range(6)]
        Z.post(x, z_, 1.1, 7.0)
    # two bronze griffins on stone blocks, the ramp of boards between them, the boulders and what grows in them
    BR, D2 = 0x74483a, 0x4e2f28
    for k in (-1, 1):
        h = e.turn((3.55 * k, 5.0), 90.0 + 90.0 * k - 6.0 * k); y = gy(h); h.box('concrete', -1.35, 1.2, -0.55, 0.55, y - 0.3, y + 0.8, 0x8c8780, 'b'); y += 0.8; X = lambda u, v, w: (u, v, y + w)
        for c_, r_, cl in ((X(-0.8, 0, 0.36), (0.42, 0.33, 0.37), BR), (X(-0.2, 0, 0.42), (0.62, 0.29, 0.33), BR), (X(0.3, 0, 0.62), (0.32, 0.3, 0.52), D2), (X(0.42, 0, 1.0), (0.36, 0.34, 0.44), D2), (X(0.66, 0, 1.16), (0.24, 0.2, 0.23), BR), (X(-0.72, 0.26, 0.28), (0.34, 0.15, 0.29), BR), (X(-0.72, -0.26, 0.28), (0.34, 0.15, 0.29), BR)): blob(h, 'paint', c_, r_, cl, 8, 5)
        h.bar('paint', X(0.76, 0, 1.16), X(0.98, 0, 1.1), 0.2, 0.13, BR); h.bar('paint', X(0.74, 0, 1.0), X(0.92, 0, 0.93), 0.15, 0.07, BR); h.box('paint', 0.95, 1.0, -0.06, 0.06, y + 1.1, y + 1.18, 0x2c1a18, 'w')
        for a in (-1, 1): h.tube('paint', [X(0.32, 0.2 * a, 0.42), X(0.55, 0.23 * a, 0.12), X(1.02, 0.23 * a, 0.09), X(1.12, 0.23 * a, 0.07)], 0.095, BR, 6); h.tube('paint', [X(-0.7, 0.36 * a, 0.09), X(-0.2, 0.36 * a, 0.08)], 0.09, BR, 5); blob(h, 'paint', X(0.52, 0.2 * a, 1.36), (0.07, 0.06, 0.09), BR, 5, 3); h.box('paint', 0.8, 0.84, 0.09 * a - 0.03, 0.09 * a + 0.03, y + 1.2, y + 1.25, 0xe8c070, 'w')
        for i in range(9): q = math.radians(40 * i); h.tube('paint', [X(0.5 + 0.1 * math.cos(q), 0.24 * math.sin(q), 1.1 + 0.26 * math.cos(q)), X(0.36, 0.37 * math.sin(q), 0.95 + 0.42 * math.cos(q)), X(0.16, 0.34 * math.sin(q), 0.72 + 0.4 * math.cos(q))], 0.075, dim(D2, 0.85), 4)
        h.tube('paint', [X(-1.15, 0, 0.3), X(-1.28, 0.2, 0.1), X(-1.0, 0.48, 0.05), X(-0.7, 0.52, 0.05)], 0.05, BR, 4); hoop(h, 'paint', 0.56, 0, 0.13, y + 1.38, 0.2, y + 1.6, 7, GOLD); [blob(h, 'paint', X(0.56 + 0.2 * math.cos(q), 0.2 * math.sin(q), 1.63), (0.04, 0.04, 0.05), 0xd8302c, 4, 2) for q in [TAU * i / 5 for i in range(5)]]
        S.solid(*[p_ + q_ for p_, q_ in zip(h.P(-0.08, 0), O)], math.degrees(h.a), 1.3, 0.55, gy(h) + 1.6)
    m = 17
    for i in range(m):
        v0, v1 = 2.3 + 4.6 * i / m, 2.3 + 4.6 * (i + 1) / m - 0.03; h = lambda v: 1.7 + 0.9 * (v - 2.3) / 3.9
        e.face('wood', [(-h(v0), v0, gy(e, 0, v0) + 0.07), (h(v0), v0, gy(e, 0, v0) + 0.07), (h(v1), v1, gy(e, 0, v1) + 0.07), (-h(v1), v1, gy(e, 0, v1) + 0.07)], (0x8d7f70, 0x7f7264)[i % 2], (0, 0, 1))
    for i in range(26):
        a = d + (1 if i % 2 else -1) * (36 + 5.6 * (i // 2)); rr = 10.6 + 0.5 * math.sin(i * 1.7); x, y_ = c[0] + rr * math.cos(math.radians(a)), c[1] + rr * math.sin(math.radians(a))
        if (a - 0) % 360 < 95 or (a % 360) > 330: continue
        h = Z.at(x, y_, i * 40.0); k = gy(h); blob(h, 'drystone' if 0 else 'concrete', (0, 0, k + 0.05), (R.uniform(0.6, 0.95), R.uniform(0.45, 0.7), R.uniform(0.4, 0.62)), mixed(0x857c74, 0xa08a7c, R.random()), 6, 3, -0.5)
        if i % 3 == 0: S.plant(c[0] + 9.7 * math.cos(math.radians(a + 3)), c[1] + 9.7 * math.sin(math.radians(a + 3)), 1.9 + 0.9 * R.random(), 1.7, 16)
    pts = [(c[0] + 8.8 * math.cos(math.radians(a)), c[1] + 8.8 * math.sin(math.radians(a))) for a in range(-90, 181, 45)]; S.wall(*pts, top=H1, both=True)
    for k in (-1, 1): q = e.P(2.55 * k, 0.8); S.post(q[0] + O[0], q[1] + O[1], 0.7, top)
    lamp(-163.0, 7900.6, 40); lamp(-176.0, 7889.0, 140); lamp(-150.6, 7880.6, 200)


def lamp(x, z_, deg, two=True, h=4.6):
    """The castle's lamp posts: a rust-brown iron post, its arms with dark green bells."""
    t = Z.at(x, z_, deg); y = gy(t); C1, C2 = 0x6e4030, 0x23392f; t.lathe('paint', 0, 0, [(0.17, y - 0.2), (0.17, y + 0.9), (0.11, y + 1.0), (0.085, y + h - 0.5), (0.13, y + h - 0.4), (0.07, y + h - 0.3), (0.06, y + h), (0.15, y + h + 0.1), (0.0, y + h + 0.4)], C1, 7, False)
    for s in ((-1, 1) if two else (1,)):
        t.bar('paint', (0, 0, y + h - 0.1), (s * 1.05, 0, y + h - 0.1), 0.06, 0.08, C2); t.small().tube('paint', [(s * 0.06, 0, y + h - 0.65), (s * 0.4, 0, y + h - 0.5), (s * 0.75, 0, y + h - 0.14)], 0.03, C2, 4)
        t.lathe('paint', s * 0.95, 0, [(0.05, y + h - 0.2), (0.1, y + h - 0.35), (0.3, y + h - 0.55), (0.34, y + h - 0.62)], C2, 8, False); t.lathe('lamp', s * 0.95, 0, [(0.2, y + h - 0.6), (0.18, y + h - 0.82), (0.0, y + h - 0.95)], 0xffd9a0, 7, False)
    Z.post(x, z_, 0.17, h)


def kingicafe():
    """Its café: a long low house of red boards with black timbers, white fans over its windows, a fence of pointed boards along the roof."""
    P = [tuple(p) for p in PLAN['kingicafe']]; RD, BK = 0xa83a34, 0x2a2629; top = 41.6; C = [P[0], P[1], P[4], P[5], P[6], P[7]]; W = []; n = len(C)
    for i in range(n - 1):
        a, b = C[i], C[i + 1]; l = math.dist(a, b); w = front(Z, a, b, top, RD, 'boards', seed=i + 5, foot=38.0); g = 38.65
        m = max(1, round(l / 1.75))
        for j in range(m):
            s = l * (j + 0.5) / m
            if i in (1, 2): w.win(s, l / m - 0.5, g + 0.8, g + 2.05, (2, 1), frame=BK, case=0.08, cc=BK, curtain=False, lit=False, depth=0.1); r = (l / m - 0.55) / 2; [w.box('paint', s + r * 0.0 - 0.02, s + 0.02, 0.05, 0.07, g + 2.15, g + 2.15, WHITE) if 0 else w.quad('paint', [(s, 0.06, g + 2.14), (s + r * math.cos(q - 0.09), 0.06, g + 2.14 + r * 0.8 * math.sin(q - 0.09)), (s + r * math.cos(q + 0.09), 0.06, g + 2.14 + r * 0.8 * math.sin(q + 0.09))], WHITE, w.dirs()[0]) for q in [math.pi * (e + 0.5) / 7 for e in range(7)]]
        for j in range(m + 1): s = l * j / m; w.box('paint', max(0, s - 0.09), min(l, s + 0.09), 0, 0.12, 38.2, top, BK, 'bt')
        w.zone(38.0, g + 0.5, BK, 'boards'); done(w); w.box('paint', -0.3, l + 0.3, -0.2, 1.0, top, top + 0.16, BK, ''); W.append((a, b, l, w))
        for j in range(round(l / 0.34)): s = 0.17 + 0.34 * j; big = j % 6 == 3; h = 0.95 if big else 0.55; w.quad('paint', [(s - 0.13, 0.2, top + 0.16), (s + 0.13, 0.2, top + 0.16), (s + 0.13, 0.2, top + h - 0.12), (s, 0.2, top + h + 0.06), (s - 0.13, 0.2, top + h - 0.12)], 0x4c5a50 if big else RD, w.dirs()[0]); w.quad('paint', [(s - 0.13, 0.18, top + 0.16), (s + 0.13, 0.18, top + 0.16), (s + 0.13, 0.18, top + h - 0.12), (s, 0.18, top + h + 0.06), (s - 0.13, 0.18, top + h - 0.12)], dim(RD, 0.7), tuple(-x for x in w.dirs()[0]))
    flat(T, [L(*p) for p in C], top + 0.1, 0x4e5056, 'concrete', 9.0); a, b, l, w = W[1]; w.sign(l / 2, top + 0.62, 'CAFE BAR KINGI', 0.5, 0xffd070, 0.04, 'lamp', 0.32, True, SERIF)
    t = Z.at(-149.0, 7906.6, 40); hoop(t, 'boards', 0, 0, 1.1, top, 1.1, top + 0.8, 8, RD); hoop(t, 'pantiles', 0, 0, 1.45, top + 0.7, 0.05, top + 2.6, 8, (0x6d7176, 0x7b7f84)); t.tube('paint', [(0, 0, top + 2.5), (0, 0, top + 3.5)], 0.03, BK, 4); t.face('sheet', [(0, 0.0, top + 3.1), (0.6, 0.0, top + 3.0), (0.6, 0.0, top + 3.4), (0, 0.0, top + 3.3)], GOLD, (0, 1, 0))
    S.wall(*C, C[0], top=top + 0.5, both=True)


# ---------------------------------------------------------------- Swingi
def swingi():
    """Swingi: four dark green legs in golden boots, a yellow arm with a wheel of forty seats swung out level, the long roof of its queue with bulbs along its edge."""
    t = Z.at(-173.1, 7858.2, 54.0); f = t.small(); g = G(-173.1, 7858.2); GN, YL = 0x1f4a34, 0xf0b428; ax = g + 18.6; hub = 2.45
    for s in (-1, 1):
        for k in (-1, 1):
            a = (10.2 * k, 6.7 * s, g + 2.4); b = (1.1 * k, hub * s, ax + 0.4); t.tube('paint', [a, tuple(a[j] + (b[j] - a[j]) * 0.5 for j in range(3)), b], 0.42, GN, 9); e = t.turn(a[:2]); y = gy(e)
            e.lathe('paint', 0, 0, [(1.0, y - 0.3), (0.95, y + 0.12), (0.62, y + 0.2), (0.6, y + 2.4), (0.95, y + 3.0), (0.9, y + 3.1), (0.45, y + 2.9)], YL, 12, False)
            for i in range(6): q = TAU * i / 6; e.small().box('paint', 0.61 * math.cos(q) - 0.1, 0.61 * math.cos(q) + 0.1, 0.61 * math.sin(q) - 0.1, 0.61 * math.sin(q) + 0.1, y + 0.6, y + 1.9, 0xb87a1e, 'b')
            q = e.P(0, 0); S.post(q[0] + O[0], q[1] + O[1], 1.0, ax)
            for i in range(9): h = 0.12 + 0.1 * i; p = tuple(a[j] + (b[j] - a[j]) * h for j in range(3)); blob(f, 'paint', (p[0], p[1] + 0.36 * s, p[2]), (0.2, 0.14, 0.34), 0x3f8a4c if i % 2 else YL, 5, 3)
        t.tube('paint', [(0, hub * s * 0.55, ax), (0, hub * s * 1.5, ax)], 1.02, GN, 14); t.tube('paint', [(0, hub * s * 1.5, ax), (0, hub * s * 1.62, ax)], 1.3, WHITE, 16); disc(t, 'lamp', (0, hub * s * 1.625, ax), (0, s, 0), 1.22, 0xf4ead2, 16, True); disc(t, 'paint', (0, hub * s * 1.64, ax), (0, s, 0), 0.62, GN, 10); bulbs(t, [(1.12 * math.cos(TAU * i / 16), hub * s * 1.65, ax + 1.12 * math.sin(TAU * i / 16)) for i in range(16)], WARM, 0.1, (0, s, 0))
        t.bar('paint', (-1.6, hub * s * 1.1, ax - 1.15), (1.6, hub * s * 1.1, ax - 1.15), 1.6, 0.16, 0x3a3d40)
    t.tube('paint', [(0, -hub * 1.5, ax), (0, hub * 1.5, ax)], 0.5, 0x3a3d40, 8)
    # the arm, swung up a little over level towards the south, its wheel square to it
    w = math.radians(108.0); D = (math.sin(w), 0.0, -math.cos(w)); at = lambda l: (D[0] * l, 0.0, ax + D[2] * l); t.bar('paint', at(-1.6), at(14.2), 0.85, 0.75, YL, ''); t.bar('paint', at(-2.6), at(-0.8), 1.5, 1.3, GN, ''); c = at(14.4); X = (0.0, 1.0, 0.0); Y = (-D[2], 0.0, D[0]); ON = lambda r, a, o=0.0: tuple(c[j] + (X[j] * math.cos(a) + Y[j] * math.sin(a)) * r + D[j] * o for j in range(3))
    n = 40; rr = 4.05
    for o, r_, wd, col in ((0.0, rr, 0.2, GN), (0.35, rr - 0.25, 0.1, GN)): t.tube('paint', [ON(r_, TAU * i / n, o) for i in range(n + 1)], wd, col, 5)
    t.tube('paint', [tuple(c[j] - D[j] * 0.7 for j in range(3)), tuple(c[j] + D[j] * 0.7 for j in range(3))], 0.85, BLACK, 12); disc(t, 'paint', tuple(c[j] + D[j] * 0.72 for j in range(3)), D, 0.5, GN, 10); bulbs(t, [ON(rr, TAU * i / n, 0.25) for i in range(n)], WARM, 0.09, D); bulbs(t, [ON(rr, TAU * i / n, -0.25) for i in range(n)], WARM, 0.09, tuple(-q for q in D))
    for i in range(n // 2):                                                                      # (its spokes, drops of yellow)
        a = TAU * i / (n // 2); q = math.pi / (n // 2)
        for s in (-1, 1): P = [ON(0.8, a, 0.1 * s), ON(2.5, a - q * 0.8, 0.12 * s), ON(3.55, a - q * 0.55, 0.08 * s), ON(3.95, a, 0.05 * s), ON(3.55, a + q * 0.55, 0.08 * s), ON(2.5, a + q * 0.8, 0.12 * s)]; M_ = [ON(1.3, a, 0.1 * s), ON(2.5, a - q * 0.5, 0.12 * s), ON(3.45, a - q * 0.3, 0.08 * s), ON(3.75, a, 0.05 * s), ON(3.45, a + q * 0.3, 0.08 * s), ON(2.5, a + q * 0.5, 0.12 * s)]; [t.face('paint', [P[j], P[(j + 1) % 6], M_[(j + 1) % 6], M_[j]], YL, tuple(x * s for x in D)) for j in range(6)]
    for i in range(n):                                                                           # (the seats look outwards, their backs to the rim)
        a = TAU * (i + 0.5) / n; O_ = tuple(X[j] * math.cos(a) + Y[j] * math.sin(a) for j in range(3)); q = tuple(-X[j] * math.sin(a) + Y[j] * math.cos(a) for j in range(3)); crate(t, 'paint', ON(rr + 0.36, a, 0.1), q, D, O_, (0.24, 0.48, 0.1), 0x2a3a34); crate(f, 'paint', ON(rr + 0.62, a, 0.5), q, D, O_, (0.22, 0.07, 0.25), 0x2a3a34); f.tube('paint', [ON(rr + 0.45, a, -0.3), ON(rr + 0.75, a, 0.0), ON(rr + 0.7, a, 0.3)], 0.045, 0xf0b428, 3)
    # the platform's fence, the hut, the long roof
    hut = Z.at(-181.4, 7857.6, 54.0 + 90); y = gy(hut); hut.box('boards', -1.4, 1.4, -1.6, 1.6, y - 0.4, y + 2.7, CREAM, 'b'); hut.box('paint', -1.75, 1.75, -1.95, 1.95, y + 2.7, y + 2.95, 0x33473c, ''); [hut.box('glass', *q, y + 1.1, y + 2.3, 0x2c343c, 'b') for q in ((-1.1, 1.1, 1.58, 1.63), (-1.1, 1.1, -1.63, -1.58), (1.38, 1.43, -1.2, 1.2))]; S.solid(-181.4, 7857.6, 144, 1.4, 1.6, y + 3)
    hut = Z.at(-162.6, 7859.6, 54.0); y = gy(hut); hut.box('boards', -1.8, 1.8, -1.2, 1.2, y - 0.6, y + 2.7, CREAM, 'b'); hut.box('paint', -2.1, 2.1, -1.5, 1.5, y + 2.7, y + 2.95, 0x33473c, ''); S.solid(-162.6, 7859.6, 54, 1.8, 1.2, y + 3)
    for a, b in (((-9.2, 6.0), (9.0, 6.0)), ((9.0, 6.0), (9.0, -5.8)), ((9.0, -5.8), (-6.5, -5.8))): rail(t, [a, b], 1.15, 0x2b6a48, 1.5, 2, pick=0.22, stop=True)
    P = [L(*p) for p in PLAN['swingi']]; y = g + 3.35; q = Z.at(-181.2, 7844.5, -33.0); slab(T, P, y, y + 0.35, 0x5f5a3e, 0x22352b, 0x74905a); s = F
    for a, b in zip(P, P[1:] + P[:1]):
        l = math.dist(a, b); m = max(1, round(l / 0.4)); o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); c0 = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); sg = 1 if (a[0] - c0[0]) * o[0] + (a[1] - c0[1]) * o[1] > 0 else -1; o = (o[0] * sg, o[1] * sg)
        T.bar('paint', (a[0] + o[0] * 0.03, a[1] + o[1] * 0.03, y + 0.06), (b[0] + o[0] * 0.03, b[1] + o[1] * 0.03, y + 0.06), 0.06, 0.1, YL, 'az'); bulbs(F, [(a[0] + (b[0] - a[0]) * (i + 0.5) / m + o[0] * 0.07, a[1] + (b[1] - a[1]) * (i + 0.5) / m + o[1] * 0.07, y + 0.22) for i in range(m)], WARM, 0.055, (*o, 0))
    for u in (-6.0, -2.0, 2.0, 5.6):
        for v in (-2.9, 3.0): p = q.P(u, v); y0 = G(p[0] + O[0], p[1] + O[1]); T.tube('paint', [(*p, y0 - 0.3), (*p, y)], 0.12, 0x22352b, 7); S.post(p[0] + O[0], p[1] + O[1], 0.15, y)
    k = fr(PLAN['swingi'][2], PLAN['swingi'][1], 0.35); k.face('paint', [(-3.2, 0, y - 0.35), (2.9, 0, y - 0.1), (3.2, 0, y + 0.75), (-2.9, 0, y + 0.6)], 0x3c9a78, (0, 1, 0)); word(k, 'SWINGI', 0, 0.04, y - 0.05, 0.72, 0xffcc3c, font=SERIF); k = fr(PLAN['swingi'][1], PLAN['swingi'][0], 0.35); k.face('paint', [(-3.2, 0, y - 0.35), (2.9, 0, y - 0.1), (3.2, 0, y + 0.75), (-2.9, 0, y + 0.6)], 0x3c9a78, (0, 1, 0)); word(k, 'SWINGI', 0, 0.04, y - 0.05, 0.72, 0xffcc3c, font=SERIF)
    # its garden: the peacock among the flowers
    for i in range(30): a = i / 30; x, z_ = -188.6 + 12.4 * a + R.uniform(-0.8, 0.8), 7856.2 + 14.6 * a + R.uniform(-0.7, 0.7); h = Z.at(x, z_).small(); posy(h, (0, 0, gy(h)), R.uniform(0.4, 0.65), ((0xf0c040, 0xf08a2e), (0xf2efe8, 0xe8a0c0), (0xb05ac8, 0xf2efe8), (0xe04a5a, 0xf4d84a))[i % 4], 7)
    h = Z.at(-186.2, 7857.4, 30); y = gy(h); PB = 0x1f5cb8; blob(h, 'paint', (0, 0, y + 1.1), (0.28, 0.42, 0.4), PB, 8, 5); h.tube('paint', [(0, 0.25, y + 1.25), (0, 0.42, y + 1.75), (0, 0.5, y + 2.1)], 0.13, PB, 6); blob(h, 'paint', (0, 0.56, y + 2.15), (0.13, 0.18, 0.14), 0x2a78d0, 6, 4); h.bar('paint', (0, -0.3, y + 1.15), (0, -1.7, y + 0.35), 0.6, 0.12, 0x1f8a6a); h.lathe('concrete', 0, 0, [(0.5, y - 0.2), (0.45, y + 0.6), (0.0, y + 0.65)], 0x8c8a86, 8, False); [h.tube('paint', [(0.1 * a, 0, y + 0.6), (0.1 * a, 0, y + 0.85)], 0.03, YL, 4) for a in (-1, 1)]; Z.post(-186.2, 7857.4, 0.5, 2.0)


# ---------------------------------------------------------------- the chain carousel
def chains():
    """Ketjukaruselli: a painted pillar flaring out to a crown of twelve sides, thirty-six swings on their chains flying out from under it."""
    c = (-164.5, 7835.1); t = Z.at(*c, 8.0); f = t.small(); g = gy(t); n = 12; CR, RD, GN, SK = 0xf2dfae, 0xd2402e, 0x2c8a48, 0x7cc4e0; hoop(t, 'concrete', 0, 0, 4.7, g - 0.6, 4.7, g + 0.25, 24, 0x7a7f80); t.lathe('concrete', 0, 0, [(4.7, g + 0.25), (0.0, g + 0.27)], 0x8f9698, 24, False)
    A = lambda i: TAU * i / n; base = g + 0.3; prof = [(1.05, base), (1.05, base + 0.9), (1.05, base + 3.6), (1.75, base + 4.7), (3.55, base + 6.1), (3.95, base + 7.0), (3.9, base + 7.35)]
    for j, cols in enumerate(((RD, 0xe8a83c), (0xe05a2c, 0x58a8d0), (0xe8703a, RD), (GN, dim(GN, 1.15)), (SK, dim(SK, 1.12)), (CR, CR))):
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]; hoop(t, 'paint', 0, 0, r0, y0, r1, y1, n, cols)
        for i in range(n):
            a, m = A(i), A(i + 0.5); P = lambda r, q, y: (r * math.cos(q), r * math.sin(q), y); f.bar('paint', P(r0 + 0.02, a, y0), P(r1 + 0.02, a, y1), 0.1, 0.09, CR, 'az'); f.bar('paint', P(r1 + 0.02, a, y1), P(r1 + 0.02, A(i + 1), y1), 0.09, 0.09, CR, 'az')
            if j in (2, 3, 4):                                                                  # (each panel's picture: a round of its own colours, scrolls about it)
                k = math.cos(math.pi / n); r_ = (r0 + r1) / 2 * k + 0.03; l = math.hypot(r1 - r0, y1 - y0); N = ((y1 - y0) / l * math.cos(m), (y1 - y0) / l * math.sin(m), (r0 - r1) / l); q = P(r_, m, (y0 + y1) / 2 - 0.02); s_ = (0.3, 0.42, 0.34)[j - 2]
                disc(f, 'paint', q, N, s_ * 1.15, (0xf0c860, 0xe8a03c, 0xf4f0e4)[j - 2], 9); disc(f, 'paint', tuple(q[x] + N[x] * 0.02 for x in range(3)), N, s_, (0x4a90c8, 0x8a5a2c, 0x2f7fc0)[j - 2], 9); disc(f, 'paint', tuple(q[x] + N[x] * 0.035 + (0, 0, s_ * 0.1)[x] for x in range(3)), N, s_ * 0.55, (0xe8d04a, 0xe08838, 0xeaf4fa)[j - 2], 5, False, i, 0.5)
    t.lathe('paint', 0, 0, [(3.9, base + 7.35), (0.4, base + 8.1), (0.0, base + 8.2)], 0xb9c0c6, 12, False); t.lathe('paint', 0, 0, [(0.3, base + 8.1), (0.35, base + 8.6), (0.12, base + 8.8), (0.0, base + 9.3)], GOLD, 8, False)
    for y, r in ((base + 7.2, 3.98), (base + 6.12, 3.62)): bulbring(t, 0, 0, r, y, 48, WARM, 0.07)
    m = 24                                                                                       # (its swings: two rings of chairs, flying)
    for i in range(m):
        a = TAU * (i + 0.5) / m; h, l, tilt = (3.6, 4.3, 0.62) if i % 2 else (3.05, 4.1, 0.56); p = (h * math.cos(a), h * math.sin(a), base + 6.05); r_ = h + l * math.sin(tilt); y = base + 6.05 - l * math.cos(tilt); b = a - 0.1; q = (r_ * math.cos(b), r_ * math.sin(b), y); T_ = (-math.sin(b), math.cos(b)); C_ = (0xb8402e, 0x2f62a8)[i % 2]
        for s in (-1, 1): f.tube('paint', [(p[0] + T_[0] * 0.1 * s, p[1] + T_[1] * 0.1 * s, p[2]), (q[0] + T_[0] * 0.26 * s, q[1] + T_[1] * 0.26 * s, q[2] + 0.55)], 0.018, 0xb9bcc0, 3)
        e = t.turn(q[:2], math.degrees(b) + 90); K = lambda v, w: (0, v, w); tl = tilt; X, Y, N = (1, 0, 0), (0, math.cos(tl), -math.sin(tl)), (0, math.sin(tl), math.cos(tl)); crate(e, 'paint', (0, 0, y), X, Y, N, (0.27, 0.22, 0.03), C_, ''); crate(e, 'paint', tuple(-0.22 * Y[j] + 0.28 * N[j] + (0, 0, y)[j] for j in range(3)), X, Y, N, (0.27, 0.03, 0.27), C_, 'b')
    rail(t, [(5.6 * math.cos(TAU * i / 20), 5.6 * math.sin(TAU * i / 20)) for i in range(18)], 1.1, 0x2f8a80, 1.7, 2, pick=0.2, stop=True)
    for a in range(0, 330, 30): x, z_ = c[0] + 6.6 * math.cos(math.radians(a + 20)), c[1] + 6.6 * math.sin(math.radians(a + 20)); h = Z.at(x, z_).small(); posy(h, (0, 0, gy(h)), 0.62, ((0xe04a5a, 0xf4d84a), (0xf2efe8, 0xe06aa0))[(a // 30) % 2], 8)
    S.post(*c, 1.3, g + 8); e = Z.face_to(c[0] - 4.4, c[1] + 4.4, c[0] - 9, c[1] + 9); y = gy(e); e.box('paint', -1.5, 1.5, -0.1, 0.1, y + 1.4, y + 2.1, 0x2f8a80, ''); word(e, 'KETJUKARUSELLI', 0, 0.12, y + 1.62, 0.26, 0xffe08a); [e.tube('paint', [(1.3 * s, 0, y - 0.2), (1.3 * s, 0, y + 1.4)], 0.05, IRON, 5) for s in (-1, 1)]


# ---------------------------------------------------------------- the wooden coaster's station
def station():
    """The coaster's station: a long green-edged roof on brown posts over its platform, cream boards under it to the path, the storehouses in its middle."""
    a, b = (-176.6, 7776.6), (-149.8, 7818.0); BN, GN, CB = 0x5a4334, 0x2f5a40, 0xe2c4b0; a, b = (-172.6, 7783.0), (-149.6, 7817.2); t = fr(a, b); f = t.small(); hl = math.dist(a, b) / 2; y1 = 46.0; y2 = 49.5; w0, w1 = -3.3, 0.5
    t.face('wood', [(-hl, w0, y1), (hl, w0, y1), (hl, w1, y1), (-hl, w1, y1)], 0x8a7460, (0, 0, 1))
    t.face('metal', [(-hl - 0.8, w1 + 0.9, y2 - 0.15), (hl + 0.8, w1 + 0.9, y2 - 0.15), (hl + 0.8, -1.4, y2 + 0.75), (-hl - 0.8, -1.4, y2 + 0.75)], 0x5a5f62, (0, 0.35, 1)); t.face('metal', [(-hl - 0.8, w0 - 0.9, y2 - 0.15), (hl + 0.8, w0 - 0.9, y2 - 0.15), (hl + 0.8, -1.4, y2 + 0.75), (-hl - 0.8, -1.4, y2 + 0.75)], 0x5a5f62, (0, -0.35, 1))
    for v in (w1 + 0.9, w0 - 0.9): t.bar('boards', (-hl - 0.8, v, y2 - 0.22), (hl + 0.8, v, y2 - 0.22), 0.08, 0.42, GN, '')
    ceiling(t, [(-hl - 0.8, w1 + 0.88, y2 - 0.3), (hl + 0.8, w1 + 0.88, y2 - 0.3), (hl + 0.8, w0 - 0.88, y2 - 0.3), (-hl - 0.8, w0 - 0.88, y2 - 0.3)], (0, -1.4, y2 + 0.1), 0x9a744e); n = 16
    for i in range(n + 1):
        u = -hl + 2 * hl * i / n
        for v, s in ((w1, 1), (w0, -1)): t.bar('wood', (u, v, y1 - 0.3), (u, v, y2 - 0.3), 0.2, 0.2, BN, 'az'); f.bar('wood', (u, v, y2 - 1.1), (u, v + 0.75 * s, y2 - 0.35), 0.1, 0.12, BN); [f.bar('wood', (u, v, y2 - 0.95), (u + 0.7 * k, v, y2 - 0.35), 0.1, 0.12, BN) for k in (-1, 1)]
        if i < n:
            for y, h in ((y1 + 0.95, 0.12), (y1 + 0.5, 0.08)): f.bar('wood', (u, w1, y), (u + 2 * hl / n, w1, y), 0.07, h, GN, 'az')
            for k in range(9): x = u + 2 * hl / n * (k + 0.5) / 9; f.box('wood', x - 0.04, x + 0.04, w1 - 0.02, w1 + 0.02, y1 + 0.05, y1 + 0.95, GN, 'bt')
    # what is under it: cream boards with small doors, a brown upper band; its way in with the name
    c0, c1 = (-167.8, 7800.2), (-155.7, 7817.9); W = front(Z, c0, c1, y1 + 0.1, CB, 'boards', seed=4); l = math.dist(c0, c1); g = 43.4
    for i in range(6): s = 1.9 + 3.5 * i; W.door(s, 1.3, g, g + 2.15, col=0xd8b8a0, leaves=1, light=0.0, case=0.1, cc=WHITE) if i % 2 else W.win(s, 1.9, g + 0.9, g + 1.95, (3, 1), frame=WHITE, case=0.1, cc=WHITE, curtain=False, lit=False, depth=0.1)
    W.box('boards', -0.1, l + 0.1, 0, 0.12, y1 - 0.35, y1 + 0.15, BN, ''); done(W); slab(T, [L(*p) for p in (c0, c1, (-151.8, 7815.3), (-163.9, 7797.5))], y1 - 0.05, y1 + 0.1, 0x7c6a58, BN, None, toppart='boards'); rail(T, [L(*c0), L(*c1)], 1.0, GN, 1.8, 2, pick=0.24, y=y1 + 0.1)
    for p, q in (((-163.9, 7797.5), c0), (c1, (-151.8, 7815.3)), (a, (-163.9, 7797.5)), ((-151.8, 7815.3), b)): w = front(Z, p, q, y1, 0x4d6a50 if p == a else CB, 'boards', seed=9); done(w)
    e = fr(c0, c1, 0.25).turn((3.6, 0)); e.box('boards', -4.6, 4.6, -0.1, 0.06, y1 + 1.25, y1 + 2.5, 0x3a2a24, ''); e.box('boards', -0.95, 0.95, -0.1, 0.06, y1 + 0.42, y1 + 1.25, 0x3a2a24, ''); word(e, 'VUORISTORATA', 0, 0.08, y1 + 1.5, 0.82, 0xff5a48, font=SERIF); word(e, '1951', 0, 0.08, y1 + 0.55, 0.45, WARM, font=SERIF); bulbs(e.small(), [(-4.5 + 0.5 * i, 0.1, y) for i in range(19) for y in (y1 + 1.35, y1 + 2.4)], WARM, 0.06, (0, 1, 0)); [e.tube('paint', [(x, -0.02, y1), (x, -0.02, y1 + 1.4)], 0.06, BN, 5) for x in (-4.0, 0.0, 4.0)]
    S.wall(c0, c1, b, top=y1, both=True); S.wall(a, c0, top=y1, both=True)
    # Maisemajuna's stop: a small red house on a green and black frame under the rail
    h = Z.at(-161.6, 7806.4, 55.7); y = y1 + 0.1; j = h.small(); gabled(h, 3.2, 7.4, -1.6, 1.2, y, y + 2.3, y + 3.4, 0xb23a34, 0x3a3d40); [h.bar('paint', (u, v, y), (u, v, y + 3.0), 0.14, 0.14, 0x1f6a5c, 'az') for u in (-8.0, -4.6, -1.2, 2.4) for v in (-1.3, 1.6)]; h.box('paint', -8.4, 2.8, -1.7, 2.0, y + 3.0, y + 3.14, 0x2c5a56, ''); word(h, 'MAISEMAJUNA', -5.6, 2.05, y + 2.55, 0.42, 0xffe2a0)
    [j.bar('paint', (u, 1.6, y + 3.0 if (i % 2) else y + 2.3), (u + 1.13, 1.6, y + 2.3 if (i % 2) else y + 3.0), 0.06, 0.06, 0x3fa09a) for i, u in enumerate([-8.0 + 1.13 * k for k in range(9)])]
    # the grey storehouses inside the loop
    for P, top, col in (([(-166.5, 7767.1), (-163.3, 7772.8), (-157.0, 7769.2), (-160.6, 7761.9), (-165.5, 7764.4)], 45.9, 0x6a5648), ([(-160.6, 7761.9), (-154.0, 7774.5), (-147.5, 7770.8), (-154.5, 7758.5)], 44.2, 0x735e4e), ([(-175.0, 7760.0), (-171.0, 7765.6), (-166.4, 7761.4), (-170.2, 7756.0)], 44.9, 0x6a5648), ([(-133.0, 7821.0), (-131.0, 7825.0), (-126.0, 7823.0), (-128.0, 7819.0)], 44.2, 0x8a8078)):
        def cut(W, i, l, top=top): [W.win(l * (k + 0.5) / max(1, round(l / 3)), 1.0, top - 2.0, top - 1.1, (2, 1), frame=0xd8d0c0, curtain=False, lit=False, depth=0.08) for k in range(max(1, round(l / 3)))] if l > 3 else None
        walls(Z, [L(*p) for p in P], top, col, 'boards', roof=0x5d6166, lip=0.15, trim=0x3a3a3c, cut=cut)
    # the green board fence round the trestles' foot
    Q = [(-184.0, 7757.0), (-178.6, 7768.0), (-176.4, 7776.8), a]
    for p, q in zip(Q, Q[1:]): W = front(Z, p, q, max(G(*p), G(*q)) + 1.7, 0x3f6a4c, 'boards', seed=3); done(W); T.bar('paint', (*L(*p), max(G(*p), G(*q)) + 1.75), (*L(*q), max(G(*p), G(*q)) + 1.75), 0.16, 0.1, 0x2f4a38, 'az')


# ---------------------------------------------------------------- the popcorn bar, the water maze
def strosseli():
    """Strösseli: a curved bar in pink, orange and yellow stripes under a white-edged roof, its name on a wavy cream arch; two circus bears on painted drums by it."""
    P = [tuple(p) for p in PLAN['strosseli']]; C = list(reversed(P[4:] + [P[0]])); C = [P[i] for i in (0, 12, 11, 10, 9, 8, 7, 6, 5, 4)]; top = 42.0; g = 38.7; ST = (0xf04a68, 0xf08030, 0xf8c22e, 0xf4ead2)
    B = [P[0], P[1], P[2], P[3], P[4]]; bw = lambda p, q, col, seed: done(front(Z, p, q, top, col, 'boards', seed=seed))
    for i, (p, q) in enumerate(zip(C, C[1:])):                                                  # (seen from the path: from its south end round to the north)
        l = math.dist(p, q); W = front(Z, q, p, top, CREAM, 'paint', seed=i + 2, foot=38.0) if 0 else front(Z, p, q, top, CREAM, 'paint', seed=i + 2, foot=38.0); m = max(1, round(l / 0.42)); open_ = i in (2, 3, 5, 6)
        for k in range(m): W.box('paint', l * k / m, l * (k + 1) / m, 0, 0.03, 38.0, g + 0.95 if open_ else top - 0.5, ST[(k + i) % 4], 'btlr')
        if open_: W.quad('lamp', [(0.1, 0.02, g + 1.0), (l - 0.1, 0.02, g + 1.0), (l - 0.1, 0.02, g + 2.5), (0.1, 0.02, g + 2.5)], 0xf0c078, W.dirs()[0], True); W.box('paint', 0, l, 0, 0.42, g + 0.95, g + 1.03, CREAM, ''); [W.box('paint', l * (k + 0.5) / 3 - 0.18, l * (k + 0.5) / 3 + 0.18, 0.05, 0.3, g + 1.03, g + 1.35 + 0.2 * (k % 2), (0xe03a4a, 0xf2efe8, YELLOW)[k], 'b') for k in range(3)]
        W.box('paint', -0.02, 0.14, 0, 0.12, 38.0, top, CREAM, 'bt'); done(W)
    for i, (p, q) in enumerate(((P[1], P[0]), (P[2], P[1]), (P[3], P[2]), (P[4], P[3]))): bw(p, q, 0xc86a7a, i + 20) if 0 else bw(q, p, 0x9a5a62, i + 20) if 0 else None
    walls_ = [(P[i + 1], P[i]) for i in range(4)]
    for i, (p, q) in enumerate(walls_): bw(p, q, 0xa8606c, i + 20)
    slab(T, [L(*p) for p in P], top, top + 0.22, 0x5a5c62, 0xf4efe4)
    c = (sum(p[0] for p in C) / len(C) - 6.0, sum(p[1] for p in C) / len(C) + 5.0)               # (its canopy: a rim of popcorn)
    for i, (p, q) in enumerate(zip(C, C[1:])):
        o = lambda a, r: (lambda d, l: (a[0] + d[0] / l * r, a[1] + d[1] / l * r))((a[0] - c[0], a[1] - c[1]), math.dist(a, c)); p1, q1 = o(p, 1.35), o(q, 1.35); y = top - 0.35; T.face('paint', [(*L(*p), y + 0.2), (*L(*q), y + 0.2), (*L(*q1), y), (*L(*p1), y)], 0xf2e2b4, (0, 0, 1)); T.face('lamp', [(*L(*p), y + 0.1), (*L(*q), y + 0.1), (*L(*q1), y - 0.1), (*L(*p1), y - 0.1)], 0xc89a5a, (0, 0, -1), True)
        m = max(2, round(math.dist(p1, q1) / 0.45)); [blob(F, 'lamp', (*L(p1[0] + (q1[0] - p1[0]) * (k + 0.5) / m, p1[1] + (q1[1] - p1[1]) * (k + 0.5) / m), y), (0.27, 0.27, 0.2), (0xd8c08a, 0xc8a868, 0xe2d2a8)[(k + i) % 3], 6, 3) for k in range(m)]; T.bar('paint', (*L(*p1), y - 0.02), (*L(*q1), y - 0.02), 0.08, 0.24, 0xf4e8c4, 'az')
        if i % 2 == 0: r = L(*p1); T.tube('paint', [(*r, G(*p1) - 0.3), (*r, y)], 0.07, CREAM, 6)
    p, q = C[4], C[6]; e = fr(p, q, 0.55); CB = 0xf4e4bc; pts = [(-2.9, top + 0.1), (2.9, top + 0.1), (3.1, top + 0.6), (2.3, top + 0.95), (1.6, top + 1.35), (0.7, top + 1.5), (0, top + 1.95), (-0.7, top + 1.5), (-1.6, top + 1.35), (-2.3, top + 0.95), (-3.1, top + 0.6)]
    for v, s in ((0.06, 1), (-0.06, -1)): [e.face('paint', [(0, v, top + 0.5), (*[a[0]], v, a[1]), (*[b[0]], v, b[1])], CB, (0, s, 0)) for a, b in zip(pts, pts[1:] + pts[:1])]
    word(e, 'STRÖSSELI', 0, 0.08, top + 0.42, 0.72, (0xff5a8a, 0xff8a3a, 0xffc83a, 0xff5a8a)); e.lathe('paint', 0, 0, [(0.1, top + 1.9), (0.24, top + 2.12), (0.0, top + 2.38)], GOLD, 8, False); bulbs(e.small(), [(a * 0.94, 0.09, b - 0.08) for a, b in pts[2:]], WARM, 0.06, (0, 1, 0)); e = fr(C[2], C[3], 0.5); e.box('paint', -1.35, 1.35, -0.05, 0.05, top + 0.12, top + 0.95, 0xd83a44, ''); word(e, 'POPCORN', 0, 0.07, top + 0.32, 0.48, 0xfff0c0)
    S.wall(*C, *[P[i] for i in (3, 2, 1, 0)], top=top, both=True)
    for x, z_, k in ((-179.6, 7890.6, 0), (-186.6, 7869.6, 1)):                                 # (the bears)
        h = Z.face_to(x, z_, -172.0, 7880.0); y = gy(h); hoop(h, 'concrete', 0, 0, 0.95, y - 0.3, 0.95, y + 0.25, 10, 0x8a8886); h.lathe('concrete', 0, 0, [(0.95, y + 0.25), (0.6, y + 0.26)], 0x8a8886, 10, False); hoop(h, 'paint', 0, 0, 0.85, y + 0.25, 0.68, y + 1.25, 10, (0x2f8a5a, 0xd8784a)); h.lathe('paint', 0, 0, [(0.75, y + 1.25), (0.75, y + 1.35), (0.0, y + 1.36)], CREAM, 10, False); y += 1.36
        if k:
            for r_, cs in ((0.42, (0xf2efe8, 0x9a5ac0)), (0.34, (0xf2efe8, 0xd84a4a))): hoop(h, 'paint', 0, 0, 0.12, y, r_, y + r_ * 0.6, 8, cs); hoop(h, 'paint', 0, 0, r_, y + r_ * 0.6, r_, y + r_ * 1.4, 8, cs); hoop(h, 'paint', 0, 0, r_, y + r_ * 1.4, 0.12, y + 2 * r_, 8, cs); y += 2 * r_
        col = 0xa8703c if k else 0xc84a34; blob(h, 'paint', (0, 0, y + 0.55), (0.42, 0.38, 0.55), col, 8, 5); blob(h, 'paint', (0, 0.05, y + 1.25), (0.33, 0.32, 0.31), col, 8, 5); blob(h, 'paint', (0, 0.34, y + 1.18), (0.15, 0.16, 0.12), 0xe8c89a, 6, 4)
        for s in (-1, 1): blob(h, 'paint', (0.25 * s, 0, y + 1.5), (0.11, 0.07, 0.12), col, 6, 3); h.tube('paint', [(0.36 * s, 0.05, y + 0.85), (0.5 * s, 0.35, y + 0.95), (0.18 * s, 0.6, y + 1.12)] if not k else [(0.36 * s, 0.05, y + 0.85), (0.68 * s, 0.1, y + 1.1), (0.72 * s, 0.1, y + 1.45)], 0.12, col, 5); h.tube('paint', [(0.22 * s, 0.1, y + 0.2), (0.3 * s, 0.45, y + 0.12)], 0.16, col, 5)
        if not k: h.lathe('paint', 0, 0, [(0.0, 0)], GOLD) if 0 else h.tube('paint', [(0, 0.45, y + 1.14), (0, 0.95, y + 1.3)], 0.05, GOLD, 6); disc(h, 'paint', (0, 0.98, y + 1.31), (0, 1, 0.3), 0.2, GOLD, 8)
        Z.post(x, z_, 0.9, 3.4)
    # the clock with four faces
    h = Z.at(-178.4, 7873.4, 20); y = gy(h); GR = 0x1f5a48; h.lathe('paint', 0, 0, [(0.24, y - 0.2), (0.24, y + 0.6), (0.12, y + 0.8), (0.09, y + 3.0), (0.2, y + 3.15)], GR, 8, False); h.box('paint', -0.36, 0.36, -0.36, 0.36, y + 3.15, y + 3.95, GR, ''); h.lathe('paint', 0, 0, [(0.5, y + 3.95), (0.12, y + 4.3), (0.0, y + 4.7)], GR, 4, False)
    for i in range(4): e = h.turn((0, 0), 90 * i); disc(e, 'lamp', (0, 0.375, y + 3.55), (0, 1, 0), 0.29, 0xf6efd8, 12, True); s = e.small(); s.bar('paint', (0, 0.39, y + 3.55), (0.02, 0.39, y + 3.78), 0.03, 0.01, BLACK); s.bar('paint', (0, 0.39, y + 3.55), (0.14, 0.39, y + 3.5), 0.03, 0.01, BLACK)
    Z.post(-178.4, 7873.4, 0.25, 4.5)


def maze():
    """The water maze: a white floor inside a ring of thujas, its jets standing up in rows."""
    c = (-186.4, 7811.7); t = Z.at(*c); f = t.small(); g = gy(t)
    for i in range(16):
        a, b = TAU * i / 16, TAU * (i + 1) / 16; P = lambda r, q: (r * math.cos(q), r * math.sin(q), gy(t, r * math.cos(q), r * math.sin(q)) + 0.06)
        for r0, r1, cl in ((0.0, 2.6, 0xd8dadc), (2.6, 5.0, 0xe6e7e6), (5.0, 5.2, 0x5a8ab8)): t.face('slabs', ([P(0, 0)] if r0 == 0 else [P(r0, a), P(r0, b)]) + ([P(r1, a), P(r1, b)] if r0 == 0 else [P(r1, b), P(r1, a)]), cl, (0, 0, 1))
    for r, n in ((1.3, 9), (2.5, 16), (3.7, 24), (4.8, 30)):
        for i in range(n):
            if (i * 7 + int(r * 3)) % 9 == 0: continue
            a = TAU * i / n; x, y = r * math.cos(a), r * math.sin(a); k = gy(t, x, y); h = 1.05 + 0.25 * math.sin(i * 2.3 + r); f.lathe('milk', x, y, [(0.05, k), (0.035, k + h * 0.7), (0.08, k + h), (0.0, k + h + 0.08)], 0xcfe6f0, 4, False)
    for i in range(26):
        a = 360 * i / 26
        if 78 < a < 104: continue
        S.plant(c[0] + 6.1 * math.cos(math.radians(a)), c[1] + 6.1 * math.sin(math.radians(a)), 1.9 + 0.25 * ((i * 0.618) % 1), 1.25, 16)
    e = Z.at(c[0], c[1] + 6.2, 0); y = gy(e); [e.lathe('paint', 1.35 * s, 0, [(0.12, y - 0.2), (0.1, y + 2.4), (0.2, y + 2.5), (0.0, y + 2.85)], 0x3a78b8, 8, False) for s in (-1, 1)]; e.box('paint', -1.5, 1.5, -0.08, 0.08, y + 2.0, y + 2.5, 0x2f6fb2, ''); word(e, 'VESILABYRINTTI', 0, 0.1, y + 2.14, 0.22, 0xe8f6ff)
    # the round fountain south of it
    c = (-189.6, 7830.8); t = Z.at(*c); g = gy(t); t.lathe('concrete', 0, 0, [(2.7, g - 0.3), (2.7, g + 0.5), (2.35, g + 0.5), (2.35, g + 0.2)], 0xb9b0a2, 20, False); t.lathe('milk', 0, 0, [(2.35, g + 0.32), (0.0, g + 0.33)], 0x86a8b4, 16, False); t.lathe('concrete', 0, 0, [(0.4, g), (0.3, g + 0.9), (0.95, g + 1.15), (0.9, g + 1.2), (0.0, g + 1.15)], 0xa8a094, 12, False); t.lathe('milk', 0, 0, [(0.09, g + 1.15), (0.06, g + 2.0), (0.3, g + 2.15), (0.75, g + 1.25)], 0xc4dce4, 8, False); S.post(*c, 2.7, g + 0.5)


# ---------------------------------------------------------------- the halls of games
def booth(t, w, h, col, name, sc, trim=WHITE, roof=RED, stripe=WHITE, seed=1, back=None, kind=None):
    """One of the games in the long hall: a stall set into its front, with what it is played with."""
    stall(t, w - 0.12, 1.5, h, col, trim, roof, stripe, None, seed=seed, goods=kind not in ('wheel', 'derby')); g = gy(t, 0, 0.75); s = t.small(); y = g + h + 0.28; q = min(0.52, 1.3 * w / len(name)); word(t, name, 0, 0.86, y, q, sc)
    if kind == 'wheel':
        c = (0, -0.42, g + 2.05); disc(t, 'lamp', c, (0, 1, 0), 0.95, 0xe8b84a, 16, True)
        for i in range(14): a, b = TAU * i / 14, TAU * (i + 1) / 14; t.face('lamp', [(0, -0.4, c[2]), (0.84 * math.cos(a), -0.4, c[2] + 0.84 * math.sin(a)), (0.84 * math.cos(b), -0.4, c[2] + 0.84 * math.sin(b))], (0xf4efe2, 0xd8404a, 0xf0a030, 0x4a8ac0)[i % 4], (0, 1, 0), True)
        disc(t, 'lamp', (0, -0.38, c[2]), (0, 1, 0), 0.24, 0xf6b03c, 5, True, 0, 0.45)
        for i in range(12): x = -w / 2 + 0.4 + (w - 0.8) * i / 11; blob(s, 'paint', (x, -0.3, g + 1.2), (0.15, 0.13, 0.17), RAINBOW[i % 7], 6, 4)
    if kind == 'derby':
        for r in range(3):
            s.box('lawn', -w / 2 + 0.2, w / 2 - 0.2, -0.65 + 0.3 * r, -0.35 + 0.3 * r, g + 1.0, g + 1.75 - 0.25 * r, 0x7aa848, 'bn')
            for i in range(2): x = -w / 2 + 0.7 + (w - 1.4) * ((i * 0.5 + r * 0.23) % 1); y = g + 1.75 - 0.25 * r; cl = (0x8a5030, 0xf0ece4, 0x3a2a24)[(i + r) % 3]; e = s.turn((x, -0.5 + 0.3 * r)); blob(e, 'paint', (0, 0, y + 0.24), (0.2, 0.07, 0.08), cl, 6, 3); e.bar('paint', (0.14, 0, y + 0.26), (0.3, 0, y + 0.46), 0.05, 0.08, cl); [e.bar('paint', (k, 0, y + 0.2), (k * 1.6, 0, y), 0.03, 0.04, cl) for k in (-0.14, 0.14)]


def games():
    """The long hall of games: seven stalls under one roof along the path, the dark roof with its many corners behind them, a clown with an umbrella on top."""
    P = [tuple(p) for p in PLAN['gameshall']]; a, b = (-149.1, 7870.9), (-109.4, 7848.3); o = (0.496 * -1.75, 0.868 * -1.75); a2, b2 = (a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1]); top = 43.0; g = 38.9; DK = 0x55585e
    D = P[:24]; D = P[0:24]; hexd = [(-153.1, 7857.8), (-151.8, 7855.5), (-153.0, 7853.3), (-151.7, 7851.0), (-153.0, 7848.8), (-151.6, 7846.4), (-148.9, 7846.3), (-147.6, 7844.1), (-145.0, 7844.0), (-143.8, 7842.0), (-141.2, 7841.9), (-139.9, 7839.6), (-137.6, 7839.5), (-136.3, 7841.8), (-133.3, 7841.7), (-131.3, 7845.2), (-132.6, 7847.3), (-131.3, 7849.4), (-132.7, 7851.9), (-135.6, 7851.9), (-137.0, 7854.4), (-139.8, 7854.5), (-140.8, 7856.4), (-139.5, 7858.8), (-140.8, 7861.1), (-143.3, 7861.1), (-144.7, 7863.5), (-148.0, 7863.5), (-149.4, 7861.1), (-151.9, 7860.0)]
    def cut(W, i, l):
        if l > 1.8: W.win(l / 2, l * 0.62, 43.9, 45.9, (2, 2), frame=0x3a3c42, curtain=False, lit=False, depth=0.1) if i % 2 else None
    walls(Z, [L(*p) for p in hexd], 47.0, 0x7a3f38, 'boards', roof=DK, lip=0.3, trim=0x3a3c42, cut=cut, foot=38.4)
    white = [(-154.4, 7861.5), a2, b2, (-116.2, 7836.5), (-131.3, 7845.2)]; t = T
    from shapely.geometry import Polygon
    roof = Polygon([(-154.4, 7861.5), a, b, (-116.2, 7836.5), (-131.3, 7845.2)]).difference(Polygon(hexd).buffer(0)).buffer(0)
    from linna import pieces
    for c in pieces(roof): T.face('panels', [(*L(*p), top) for p in c], 0xc9cbca, (0, 0, 1))
    for p, q, col in (((-154.4, 7861.5), a, 0x7a3f38), (b, (-116.2, 7836.5), 0xc0b8a8), ((-116.2, 7836.5), (-131.3, 7845.2), 0x6a6f70), ((-153.3, 7860.9), (-154.4, 7861.5), 0x7a3f38)): W = front(Z, p, q, top + 0.25, col, 'panels', seed=6); done(W); W.box('paint', 0, W.L, -0.1, 0.12, top - 0.25, top + 0.3, WHITE, 'b')
    W = front(Z, a2, b2, top, 0x5a4a44, 'boards', seed=2); done(W); l = math.dist(a, b); f = fr(a, b); hl = l / 2                # (the front: the stalls, over them the roof's edge with its bulbs)
    f.box('paint', -hl, hl, -1.75, 0.1, top - 0.9, top + 0.28, 0x8f2f3a, ''); bulbs(f, [(-hl + 0.3 + 0.55 * i, 0.12, y) for i in range(int(l / 0.55)) for y in (top + 0.16,)], WARM, 0.07, (0, 1, 0)); bulbs(f.small(), [(-hl + 0.3 + 0.55 * i, 0.12, top - 0.8) for i in range(int(l / 0.55))], WARM, 0.07, (0, 1, 0))
    K = [(5.6, 'KULMAGRILLI', 0xb03a34, 0xffdf9a, None, RED), (6.2, 'NAMIPYÖRÄ', 0xd23a3a, 0xffe25a, 'wheel', YELLOW), (7.2, 'HERKKU', 0xb85a9a, 0xffd0ea, None, PINK), (6.4, 'RIEMUPYÖRÄ', 0x2a3f78, 0xffc85a, 'wheel', BLUE), (7.4, 'DERBY', 0x2f7a4a, 0xf4ffd0, 'derby', GREEN), (6.4, 'PALLOTUS', 0x4a3f9a, 0x9affc8, None, VIOLET), (6.4, 'PUMPUTIN', 0x2f6fb2, 0xffe0a0, None, ORANGE)]; u = -hl
    for i, (w, name, col, sc, kind, rf) in enumerate(K):
        w = w * l / 45.6; e = f.turn((u + w / 2, -0.85)); y = gy(e, 0, 0.75); booth(e, w, top - 0.9 - y - 0.02 if 0 else 3.0 if y + 3.0 < top - 0.85 else top - 0.9 - y, col, name, sc, CREAM, rf, WHITE, i + 3, kind=kind); f.box('paint', u - 0.14, u + 0.14, -1.7, 0.16, y - 0.4, top - 0.9, CREAM, 'b'); u += w
    f.box('paint', hl - 0.14, hl + 0.14, -1.7, 0.16, gy(f, hl, 0) - 0.4, top - 0.9, CREAM, 'b'); S.wall(a, b, (-116.2, 7836.5), (-131.3, 7845.2), *hexd[11:15], *hexd[:11][::-1], (-154.4, 7861.5), a, top=top, both=True)
    # the clown over the candy wheel
    e = f.turn((-hl + 9.0, -2.2)); s = e.small(); y = top; hoop(e, 'paint', 0, 0, 1.35, y - 0.1, 1.35, y + 0.75, 14, (0xf2efe8, 0x2a2a30)); hoop(e, 'paint', 0, 0, 1.3, y + 0.75, 1.22, y + 1.9, 14, (0x2a62b8, 0x2a62b8, 0x2f9a6a)); hoop(e, 'paint', 0, 0, 1.22, y + 1.9, 0.35, y + 2.75, 14, (0xf2efe8, 0xd03a3a)); blob(e, 'paint', (0, 0.05, y + 3.35), (0.55, 0.55, 0.62), 0xf4d8c0, 10, 6)
    for k in (-1, 1): blob(e, 'paint', (0.42 * k, 0.55, y + 2.72), (0.38, 0.14, 0.24), 0xf2c02e, 6, 4); blob(e, 'paint', (0.5 * k, -0.05, y + 3.35), (0.24, 0.3, 0.42), 0x2f9a5a, 7, 4); blob(s, 'paint', (0.2 * k, 0.52, y + 3.55), (0.13, 0.08, 0.17), WHITE, 6, 4); disc(s, 'paint', (0.2 * k, 0.62, y + 3.53), (0, 1, 0), 0.06, BLACK, 6)
    blob(e, 'paint', (0, 0.62, y + 3.35), (0.14, 0.14, 0.13), 0xe02c2c, 7, 4); s.tube('paint', [(-0.3, 0.52, y + 3.12), (0, 0.6, y + 2.98), (0.3, 0.52, y + 3.12)], 0.07, 0xd82c34, 5); e.tube('paint', [(1.0, 0, y + 2.0), (1.65, 0.15, y + 2.7), (1.25, 0.2, y + 3.9)], 0.26, 0xf2efe8, 7); [s.tube('paint', [(1.0 + 0.65 * q, 0.15 * q, y + 2.0 + 0.7 * q), (1.06 + 0.65 * q, 0.15 * q, y + 2.08 + 0.7 * q)], 0.28, 0xd03a3a, 7) for q in (0.2, 0.5, 0.8)]
    blob(e, 'paint', (1.25, 0.2, y + 4.05), (0.22, 0.22, 0.24), 0xf2b02e, 7, 4); e.tube('paint', [(1.25, 0.2, y + 3.7), (1.1, 0.2, y + 5.9)], 0.045, 0xc84a4a, 5); hoop(e, 'paint', 1.1, 0.2, 1.15, y + 5.35, 0.7, y + 5.85, 10, (0x2f86c8, 0x4a9ad8)); hoop(e, 'paint', 1.1, 0.2, 0.7, y + 5.85, 0.03, y + 6.05, 10, (0x2f86c8, 0x4a9ad8)); hoop(e, 'lamp', 1.1, 0.2, 1.13, y + 5.33, 0.05, y + 5.95, 10, 0x2a4a78, lit=True, inside=True)
    e.tube('paint', [(-1.0, 0, y + 2.0), (-1.4, 0.4, y + 1.4), (-0.8, 0.9, y + 1.3)], 0.26, 0xf2efe8, 7); blob(e, 'paint', (-0.7, 0.98, y + 1.3), (0.22, 0.22, 0.2), 0xf2b02e, 7, 4)


# ---------------------------------------------------------------- the clown's house
def pellen():
    """Pellen talo: a painted front three storeys high with two balconies across it, its name in bulbs on red and yellow stripes, great flowers, a wavy striped eave."""
    a, b = (-107.3, 7865.0), (-120.6, 7873.2); t = fr(a, b); f = t.small(); hl = math.dist(a, b) / 2; g = 38.75; Y1, Y2, YT = g + 2.55, g + 5.35, g + 8.55; WAVE = lambda u: 0.22 * math.sin(u * 2.1); GR = 0xb9bcc4; n = 26
    X = [-hl + 2 * hl * i / n for i in range(n + 1)]; RS = (0xd8302c, 0xf2b52a, 0xe8662a, 0xf2c832)                    # (upper storey: stripes that bend as they rise)
    tp = lambda u: YT + (1.25 * (1 - abs(u) / 4.3) if abs(u) < 4.3 else 0.0) + 0.1 * math.sin(u * 3)
    for i in range(n):
        for q in range(4):
            y0, y1 = Y2 + (YT - Y2) * q / 4, Y2 + (YT - Y2) * (q + 1) / 4; s0, s1 = 0.16 * math.sin(q * 1.4 + 1), 0.16 * math.sin((q + 1) * 1.4 + 1); E = lambda u, s: max(-hl, min(hl, u + s)); t.face('paint', [(E(X[i], s0), 0, y0), (E(X[i + 1], s0), 0, y0), (E(X[i + 1], s1), 0, y1), (E(X[i], s1), 0, y1)], RS[i % 4], (0, 1, 0))
        if abs(X[i]) < 4.4 and abs(X[i + 1]) < 4.4: t.face('paint', [(X[i], 0.0, YT), (X[i + 1], 0.0, YT), (X[i + 1], 0.0, tp(X[i + 1])), (X[i], 0.0, tp(X[i]))], RS[(i + 1) % 4], (0, 1, 0))
        o0, o1 = tp(X[i]), tp(X[i + 1]); t.face('paint', [(X[i], 0.95, o0 - 0.12), (X[i + 1], 0.95, o1 - 0.12), (X[i + 1], -0.6, o1 + 0.62), (X[i], -0.6, o0 + 0.62)], (0x2e3036, 0xe8e6e0)[i % 2], (0, 0.5, 1)); t.face('paint', [(X[i], 0.96, o0 - 0.4), (X[i + 1], 0.96, o1 - 0.4), (X[i + 1], 0.96, o1 - 0.1), (X[i], 0.96, o0 - 0.1)], 0xf6d8e0, (0, 1, 0)); t.face('lamp', [(X[i], 0.94, o0 - 0.4), (X[i + 1], 0.94, o1 - 0.4), (X[i + 1], 0, o1 - 0.25), (X[i], 0, o0 - 0.25)], 0xb8785a, (0, 0, -1), True); disc(f, 'paint', ((X[i] + X[i + 1]) / 2, 0.97, (o0 + o1) / 2 - 0.25), (0, 1, 0), 0.09, (0xe04a8a, 0x3aa0a0)[i % 2], 7)
        t.face('paint', [(X[i], -0.62, Y2 - 0.4), (X[i + 1], -0.62, Y2 - 0.4), (X[i + 1], -0.62, o1 + 0.6), (X[i], -0.62, o0 + 0.6)], 0x7a8a88, (0, -1, 0))
    # the middle storey: white arches over pink and blue fields, the lower one dark behind the entrance
    t.box('paint', -hl, hl, -0.6, 0.02, Y1, Y2, 0xf0d4e2, 'bt'); t.box('paint', -hl, hl, -0.6, -0.02, g - 0.4, Y1, 0x3a3444, 'bt'); m = 7
    for i in range(m):
        u = -hl + 2 * hl * (i + 0.5) / m; w = 2 * hl / m - 0.55; col = (0x3f9ac8, 0x5a4a78, 0xe88ab4, 0x3f9ac8, 0xe88ab4, 0x5a4a78, 0x3f9ac8)[i]
        if i == 3: t.box('paint', u - 0.55, u + 0.55, 0.02, 0.1, Y1 + 0.75, Y1 + 2.1, 0xe04a8a, 'bn'); f.box('lamp', u - 0.42, u + 0.42, 0.1, 0.12, Y1 + 0.88, Y1 + 1.98, 0xf0b878, 'bn', True); [f.box('paint', u + x - 0.03, u + x + 0.03, 0.12, 0.15, Y1 + 0.88, Y1 + 1.98, 0xe04a8a, 'bnt') for x in (-0.14, 0.14)]; f.box('paint', u - 0.42, u + 0.42, 0.12, 0.15, Y1 + 1.4, Y1 + 1.46, 0xe04a8a, 'bn')
        else: arch(t, 'paint', u, 0.02, w, Y1 + 0.05, Y2 - 0.45, 0xf4f0ea, 0.12, 0.18, 8, col if i % 2 else dim(col, 0.75))
        for k in (-1, 1): x = u + k * (w / 2 + 0.27); [f.face('paint', [(x - 0.13, 0.05, y), (x, 0.05, y - 0.26), (x + 0.13, 0.05, y), (x, 0.05, y + 0.26)], (0xe04a8a, 0x3f9ac8, YELLOW)[j], (0, 1, 0)) for j, y in enumerate((Y1 + 0.5, Y1 + 1.15, Y1 + 1.8))] if k > 0 or i == 0 else None
    for u in (-3.3, 3.3):                                                                       # (the flower wheels)
        for i in range(10): q = TAU * i / 10; c = (u + 0.72 * math.cos(q), 0.3, Y1 + 1.35 + 0.72 * math.sin(q)); disc(t, 'paint', c, (0, 1, 0), 0.4, (0xe8443c, 0xf2f0ea, 0x3a8ac8, YELLOW, 0x4aa85a)[i % 5], 8)
        disc(t, 'paint', (u, 0.34, Y1 + 1.35), (0, 1, 0), 0.52, 0x2f3f88, 12); bulbs(t, [(u + r_ * math.cos(TAU * k / nn), 0.37, Y1 + 1.35 + r_ * math.sin(TAU * k / nn)) for r_, nn in ((0.0, 1), (0.2, 6), (0.4, 11)) for k in range(nn)], (0xffe08a, 0xff8a6a, 0x8af0d0), 0.07, (0, 1, 0))
    # the balconies, the posts, the band of triangles
    for y, d in ((Y1, 2.35), (Y2, 1.15)):
        t.box('concrete', -hl, hl, 0.0, d, y - 0.16, y, 0x8f9096, ''); t.box('paint', -hl, hl, d, d + 0.05, y - 0.42 if y == Y1 else y - 0.25, y, 0x2f4a90, 'n'); t.face('lamp', [(-hl, 0, y - 0.17), (hl, 0, y - 0.17), (hl, d, y - 0.17), (-hl, d, y - 0.17)], 0x6a5a70, (0, 0, -1), True)
        rail(t, [(-hl, d - 0.05), (hl, d - 0.05)], 1.05, GR, 1.9, 2, pick=0.17, y=y); [rail(t, [(k * hl, 0.1), (k * hl, d - 0.05)], 1.05, GR, 1.9, 2, pick=0.17, y=y) for k in (-1, 1)]
    [f.face('paint', [(-hl + 0.5 * i, 2.41, Y1 - 0.4), (-hl + 0.5 * i + 0.5, 2.41, Y1 - 0.4), (-hl + 0.5 * i + 0.25, 2.41, Y1 - 0.03)], 0xf0ece6, (0, 1, 0)) for i in range(int(4 * hl))]
    for i in range(6): u = -hl + 0.25 + (2 * hl - 0.5) * i / 5; pole(t, u, 2.2, g - 0.3, Y1 - 0.4, 0.17, (0xf2efe8, 0xd83a3a), 8, 0.3) if i in (0, 4, 5) else t.tube('paint', [(u, 2.2, g - 0.3), (u, 2.2, Y1 - 0.4)], 0.08, 0x4a4a58, 6); [t.tube('paint', [(u, 1.05, Y1), (u, 1.05, Y2 - 0.2)], 0.07, WHITE, 5)]; q = t.P(u, 2.2); S.post(q[0] + O[0], q[1] + O[1], 0.2, Y1)
    t.box('paint', -1.35, 1.35, 1.9, 3.2, g - 0.2, g + 2.0, 0x2f78c0, 'b'); t.box('lamp', -0.95, 0.95, 3.2, 3.22, g, g + 1.75, 0xf0b060, 'bnwet', True); bulbs(t, [(-1.2 + 0.24 * i, 3.23, g + 1.88) for i in range(11)] + [(1.2 * k, 3.23, g + 0.2 + 0.24 * i) for i in range(7) for k in (-1, 1)], (WARM, 0x9ad8ff), 0.07, (0, 1, 0)); word(t, 'SISÄÄN', 0, 3.23, g + 1.42, 0.24, 0x5a2a20)
    for k, lo in ((-1, 0), (1, 1)): e = t.turn((k * (hl - 0.2), 2.9)); [e.box('concrete', (min(0, -k * 4.2 * (1 - i / 9)) if 1 else 0), max(0, -k * 4.2 * (1 - i / 9)), 0, 1.0, g + (Y1 - g) * i / 9 - 0.05, g + (Y1 - g) * (i + 1) / 9 - 0.05, (0x7f8a98, 0x6f7a88)[i % 2], 'b') for i in range(9)] if 0 else [f.box('concrete', *sorted((k * (hl + 0.1 - 0.3 * i), k * (hl - 0.2 - 0.3 * i))), 2.5, 3.6, g + (Y1 - g) * (1 - i / 9) - 0.2, g + (Y1 - g) * (1 - i / 9) - 0.12, 0x8a93a0, '') for i in range(9)]; f.bar('paint', (k * (hl + 0.1), 3.55, Y1 + 0.9), (k * (hl - 2.7), 3.55, g + 1.0), 0.05, 0.05, GR); f.bar('paint', (k * (hl + 0.1), 3.55, Y1 - 0.25), (k * (hl - 2.7), 3.55, g - 0.05), 0.06, 0.24, 0x2f4a90)
    # its name, letter by letter up and down, its flower and half-round windows
    N = 'PELLENTALO'
    for i, ch in enumerate(N):
        u = (i - 4.5) * 0.92; y = YT - 0.95 + 0.75 * (1 - (abs(i - 4.5) / 4.5) ** 1.6) + 0.12 * (i % 2); e = t.turn((u, 0.1)); word(e, ch, 0, 0.02, y, 1.02, 0xf6f2e8, lit=True); word(e, ch, 0.05, 0.0, y - 0.06, 1.06, 0x1f7a78, lit=False); [bulbs(f, [(u + x, 0.17, y + z_)], ((0x6af0d0, 0xffffff, 0x6af0d0)[(i + int(z_ * 9)) % 3],), 0.06, (0, 1, 0)) for x, z_ in ((-0.26, 0.1), (-0.26, 0.5), (-0.26, 0.9), (0.12, 0.92), (0.2, 0.5), (0.2, 0.12))]
    for i in range(8): q = TAU * i / 8; blob(t, 'paint', (0.38 * math.cos(q), 0.98, YT + 1.62 + 0.38 * math.sin(q)), (0.23, 0.1, 0.23), 0xf07a2a, 6, 3)
    disc(t, 'paint', (0, 1.1, YT + 1.62), (0, 1, 0), 0.27, 0xf2d04a, 10); t.tube('paint', [(0, 0.9, YT + 0.9), (0, 0.95, YT + 1.4)], 0.07, 0x3a9a58, 5)
    for u in (-5.7, 5.7): y = tp(u) - 0.2; t.face('paint', [(u + 0.95 * math.cos(q), 0.99, y + 0.95 * math.sin(q)) for q in [math.pi * i / 8 for i in range(9)]], 0xe04a4a if u < 0 else YELLOW, (0, 1, 0)); t.face('lamp', [(u + 0.72 * math.cos(q), 1.0, y + 0.08 + 0.72 * math.sin(q)) for q in [math.pi * i / 8 for i in range(9)]], 0xf4d8a0, (0, 1, 0), True); [f.bar('paint', (u, 1.02, y + 0.08), (u + 0.75 * math.cos(q), 1.02, y + 0.08 + 0.75 * math.sin(q)), 0.06, 0.03, 0xe04a4a if u < 0 else YELLOW) for q in (0.8, 1.57, 2.34)]
    # behind it: green roofs and two red humps, as one sees from the brick tank's side
    for u0, u1, c in ((-7.4, -4.4, 0x2f8a68), (-4.0, 0.2, 0xd8482c), (0.4, 2.0, 0x2f8a68), (2.4, 4.8, 0xd8482c), (5.0, 7.6, 0x2f8a68)): t.box('paint', u0, u1, -2.0, -0.62, g - 0.3, g + 5.6 + (0.6 if c == 0xd8482c else 0), dim(c, 0.95), 'b')
    q = [(p[0], p[1]) for p in PLAN['pellen']]; S.solid(-114.35, 7868.4, math.degrees(t.a), hl, 1.3, g + 8)
    for x, z_ in ((-111.3, 7874.9), (-108.0, 7872.2)):                                          # (two dark hipped roofs over its way out)
        e = Z.at(x, z_, -31.0); y = gy(e); hoop(e, 'pantiles', 0, 0, 2.75, y + 2.7, 0.05, y + 4.1, 4, (0x3c3e44, 0x45474d), math.pi / 4); hoop(e, 'paint', 0, 0, 2.75, y + 2.55, 2.75, y + 2.7, 4, 0x2f3036, math.pi / 4); ceiling(e, [ANG(0, 0, 2.72, 45 + 90 * i, y + 2.58) for i in range(4)], (0, 0, y + 3.3), 0xa8704a)
        for i in range(4): p = ANG(0, 0, 2.45, 45 + 90 * i, 0); e.bar('wood', (*p[:2], y - 0.2), (*p[:2], y + 2.65), 0.14, 0.14, 0x4a3a30, 'az'); q = e.P(*p[:2]); S.post(q[0] + O[0], q[1] + O[1], 0.14, y + 2.6)
    lawn = [(-126.2, 7873.6), (-124.5, 7871.6), (-122.4, 7866.4), (-110.4, 7858.9), (-106.4, 7862.6)]; carpet(Z, [(-127.6, 7871.9), (-111.2, 7861.9), (-109.8, 7862.6), (-106.8, 7861.2), (-110.6, 7855.9), (-131.0, 7868.0)] if 0 else [(-125.9, 7873.2), (-107.0, 7861.6), (-110.6, 7855.9), (-129.4, 7867.4)], (0x5f8f3c,), part='lawn'); rail(T, [L(*p) for p in ((-126.4, 7873.4), (-129.7, 7867.6), (-110.7, 7855.6), (-106.6, 7861.4))], 1.0, 0x2f8a68, 1.7, 2, pick=0.2, stop=True)


# ---------------------------------------------------------------- the magic circus
def taikasirkus():
    """Taikasirkus: a white castle with red battlements, two round corner turrets with striped spires, a clown over the balcony, two curved flights of blue steps."""
    a, b = (-109.8, 7886.1), (-119.2, 7894.4); t = fr(a, b); f = t.small(); hl = math.dist(a, b) / 2; g = 38.7; top = g + 7.1; RD, YL, NV, WH = 0xd63a40, 0xf4c22c, 0x1f3f9a, 0xf4f1ea; MB = 1.9
    W = t.front((-hl, 0), (hl, 0), top, g - 0.5, WH, part='paint', proud=0.0, yg=lambda s: g, seed=2); done(W)
    from shapes import inset  # noqa: F401
    back = [(hl, 0), (hl, -4.6), (-hl, -4.6), (-hl, 0)]
    for p, q in (((hl, 0), (hl, -4.6)), ((-hl, -4.6), (-hl, 0))): W = t.front(p, q, top, g - 0.5, dim(WH, 0.96), part='paint', proud=0.0, yg=lambda s: g, seed=5); done(W); [t.box('paint', p[0] - 0.14, p[0] + 0.14, min(p[1], q[1]) + 0.3 + 0.85 * i, min(p[1], q[1]) + 0.75 + 0.85 * i, top, top + 0.5, RD if i % 2 else WH, 'b') for i in range(5)]
    t.face('concrete', [(-hl, 0, top - 0.5), (hl, 0, top - 0.5), (hl, -4.6, top - 0.5), (-hl, -4.6, top - 0.5)], 0x5a5c60, (0, 0, 1)); n = 15
    t.box('paint', -hl - 0.06, hl + 0.06, -0.3, 0.08, top, top + 0.14, RD, 'b')
    for i in range(n): u = -hl + 2 * hl * (i + 0.5) / n; t.box('paint', u - 0.26, u + 0.26, -0.24, 0.06, top + 0.14, top + 0.58, WH, 'b'); t.box('paint', u - 0.3, u + 0.3, -0.28, 0.1, top + 0.58, top + 0.72, RD, '')
    # the sign, the balcony with its white scrolls, the clown's face
    ys = g + 5.35; t.box('paint', -2.0, 2.0, 0.0, 0.16, ys, ys + 1.15, YL, ''); t.box('paint', -1.87, 1.87, 0.16, 0.19, ys + 0.13, ys + 1.02, NV, 'bn'); word(t, 'TAIKASIRKUS', 0, 0.21, ys + 0.36, 0.44, 0xffe9b0, font=SERIF); bulbs(f, [(-1.93 + 0.3 * i, 0.2, y) for i in range(14) for y in (ys + 0.065, ys + 1.085)], WARM, 0.045, (0, 1, 0))
    y0, y1 = g + 3.0, g + 4.95; O1 = [(-1.95, y0), (1.95, y0), (1.95, y1 - 0.5), (1.2, y1 - 0.05), (0, y1 + 0.05), (-1.2, y1 - 0.05), (-1.95, y1 - 0.5)]; t.face('lamp', [(u, 0.02, y) for u, y in O1], lambda u, v, y: 0x2a2a5a if y > y0 + 0.5 else 0x4a3a6a, (0, 1, 0), True)
    for p, q in zip(O1, O1[1:] + O1[:1]): t.bar('paint', (p[0], 0.08, p[1]), (q[0], 0.08, q[1]), 0.18, 0.2, YL, '')
    for i in range(9): disc(f, 'lamp', (-1.6 + 0.4 * i, 0.03, y1 - 0.45 + 0.14 * (i % 2)), (0, 1, 0), 0.09, (0xffd84a, 0xff6a6a, 0x7ad0ff)[i % 3], 5, True, 0, 0.45)
    t.box('paint', -2.1, 2.1, 0.0, 0.5, y0 - 0.18, y0, YL, ''); [f.bar('paint', (-1.95 + 0.39 * i, 0.42, y0), (-1.95 + 0.39 * i, 0.42, y0 + 0.95), 0.04, 0.04, WHITE, 'az') for i in range(11)]; [t.bar('paint', (-1.95, 0.42, y0 + h), (1.95, 0.42, y0 + h), 0.05, 0.05, WHITE, 'az') for h in (0.08, 0.95)]
    for i in range(10): c = (-1.755 + 0.39 * i, 0.42, y0 + 0.5); f.tube('paint', [(c[0] + r_ * math.cos(q), c[1], c[2] + 1.6 * r_ * math.sin(q)) for q, r_ in [(TAU * k / 9 * 1.3, 0.05 + 0.012 * k) for k in range(11)]], 0.018, WHITE, 3)
    c = (0, 0.6, y0 + 0.85); blob(t, 'paint', c, (0.5, 0.24, 0.6), 0xf6d9c4, 10, 6)
    for k in (-1, 1): blob(t, 'paint', (0.52 * k, 0.5, c[2] + 0.12), (0.26, 0.2, 0.42), YL, 7, 4); blob(f, 'paint', (0.18 * k, 0.8, c[2] + 0.2), (0.13, 0.07, 0.17), WHITE, 6, 4); disc(f, 'paint', (0.18 * k, 0.88, c[2] + 0.18), (0, 1, 0), 0.06, 0x2a4a90, 6); disc(f, 'paint', (0.3 * k, 0.8, c[2] - 0.1), (0.2 * k, 1, 0), 0.1, 0xe88a7a, 6)
    blob(t, 'paint', (0, 0.88, c[2] + 0.02), (0.12, 0.12, 0.12), 0xe02c2c, 7, 4); f.tube('paint', [(-0.28, 0.78, c[2] - 0.2), (0, 0.86, c[2] - 0.38), (0.28, 0.78, c[2] - 0.2)], 0.07, 0xd8303a, 5); hoop(t, 'paint', 0, 0.55, 0.24, c[2] + 0.5, 0.02, c[2] + 1.0, 8, (YL, RD))
    # the turrets on the wall, their clowns, their spires
    for k in (-1, 1):
        u = 2.95 * k; h = t.turn((u, 0.12), 0.0); y = g + 3.7; h.lathe('paint', 0, 0, [(0.1, y - 0.95), (0.6, y - 0.6), (0.95, y - 0.15)], NV, 14, False); h.lathe('paint', 0, 0, [(1.02, y - 0.16), (1.06, y), (0.95, y + 0.1)], YL, 14, False); h.lathe('paint', 0, 0, [(0.95, y + 0.05), (0.95, y + 2.75)], WH, 14, False); h.lathe('paint', 0, 0, [(0.95, y + 2.75), (1.15, y + 3.1)], NV, 14, False); h.lathe('paint', 0, 0, [(1.18, y + 3.05), (1.2, y + 3.4), (1.1, y + 3.5)], YL, 14, False); h.lathe('paint', 0, 0, [(1.1, y + 3.45), (1.12, y + 3.75), (1.22, y + 3.8)], NV, 14, False); y3 = y + 3.8
        for (r0, q0), (r1, q1) in zip([(1.25, y3), (0.72, y3 + 0.55), (0.34, y3 + 1.4), (0.1, y3 + 2.5)], [(0.72, y3 + 0.55), (0.34, y3 + 1.4), (0.1, y3 + 2.5), (0.03, y3 + 3.0)]): hoop(h, 'paint', 0, 0, r0, q0, r1, q1, 14, (0xf6ece8, 0xe0607a))
        blob(h, 'paint', (0, 0, y3 + 3.05), (0.12, 0.12, 0.12), RD, 6, 4); h.tube('paint', [(0, 0, y3 + 3.1), (0, 0, y3 + 4.0)], 0.02, GOLD, 4); blob(h, 'paint', (0, 0, y3 + 4.0), (0.05, 0.05, 0.07), GOLD, 5, 3)
        w = h.turn((0, 0.93)); arch(w, 'paint', 0, 0.0, 0.72, y + 0.85, y + 2.15, YL, 0.1, 0.1, 6, 0x3a3a88); blob(w, 'paint', (0, 0.08, y + 1.55), (0.17, 0.1, 0.2), 0xf6d9c4, 6, 4); blob(f.turn(h.P(0, 1.0)) if 0 else w, 'paint', (0, 0.2, y + 1.55), (0.05, 0.05, 0.05), 0xe02c2c, 5, 3); [blob(w, 'paint', (0.17 * q, 0.06, y + 1.62), (0.09, 0.07, 0.14), (0xf07a2a, 0x3a9ad0)[k > 0], 5, 3) for q in (-1, 1)]; blob(w, 'paint', (0, 0.08, y + 1.15), (0.24, 0.1, 0.24), (0x3aa068, 0xd8445a)[k > 0], 6, 3); w.box('paint', -0.46, -0.36, 0.02, 0.1, y + 0.9, y + 1.8, RD, 'b'); w.box('paint', 0.36, 0.46, 0.02, 0.1, y + 0.9, y + 1.8, RD, 'b')
    # the little stage on top under its crown
    y = top + 0.1; [t.box('paint', a_ - 0.1, a_ + 0.1, b_ - 0.1, b_ + 0.1, y, y + 1.9, YL, 'bt') for a_ in (-1.15, 1.15) for b_ in (-1.4, 0.35)]; t.box('paint', -1.25, 1.25, -1.5, 0.45, y - 0.3, y + 0.35, WH, 'b'); t.box('paint', -1.4, 1.4, -1.65, 0.6, y + 1.9, y + 2.15, WH, ''); t.face('lamp', [(-1.2, -1.38, y + 0.35), (1.2, -1.38, y + 0.35), (1.2, -1.38, y + 1.9), (-1.2, -1.38, y + 1.9)], 0xc85a48, (0, 1, 0), True); [disc(f, 'paint', (-1.2 + 0.4 * i, 0.61, y + 1.9), (0, 1, 0), 0.2, WH, 8) for i in range(7)]
    for i in range(4):
        e = t.turn((0, -0.52), 90.0 * i); r0, d0 = (1.45, 1.15) if i % 2 == 0 else (1.15, 1.45)
        for j in range(7): x0, x1 = -r0 + 2 * r0 * j / 7, -r0 + 2 * r0 * (j + 1) / 7; e.face('paint', [(x0, d0, y + 2.15), (x1, d0, y + 2.15), (x1 * 0.28, 0.32, y + 3.35), (x0 * 0.28, 0.32, y + 3.35)], (0x2f6fc0, 0xe8f0f6)[j % 2], (0, 1, 0.8))
    e = t.turn((0, -0.52)); hoop(e, 'paint', 0, 0, 0.36, y + 3.3, 0.46, y + 3.6, 8, YL); [e.face('paint', [ANG(0, 0, 0.46, 45 * i, y + 3.6), ANG(0, 0, 0.46, 45 * i + 45, y + 3.6), ANG(0, 0, 0.54, 45 * i + 22, y + 4.0)], YL, ANG(0, 0, 1, 45 * i + 22, 0)) for i in range(8)]
    for i, (x, c1) in enumerate(((-0.6, 0x3a9ad0), (0.0, 0xf07a2a), (0.6, 0x5ab868))): blob(t, 'paint', (x, -0.5, y + 0.75), (0.22, 0.2, 0.42), c1, 6, 4); blob(t, 'paint', (x, -0.45, y + 1.32), (0.17, 0.17, 0.19), 0xf6d9c4, 6, 4)
    # the doors, the curved steps, stars on the wall
    arch(t, 'paint', 0, 0.0, 1.9, g, g + 2.5, YL, 0.2, 0.24, 10, 0x4a2a5a); [t.face('sheet', [(k * 0.95, 0.06, g + 2.0), (k * 0.2, 0.06, g + 2.35), (k * 0.55, 0.12, g + 1.2), (k * 0.92, 0.1, g + 0.4)], RD, (0, 1, 0)) for k in (-1, 1)]
    for k in (-1, 1):
        arch(t, 'paint', 4.95 * k, 0.0, 1.35, g + 2.35, g + 4.6, YL, 0.18, 0.18, 8, 0x58306a); m = 12; c = (3.35 * k, 0.45); Q = []
        for i in range(m):
            q0, q1 = 4 + 118 * i / m, 4 + 118 * (i + 1) / m; q0, q1 = (q0, q1) if k > 0 else (180 - q0, 180 - q1); h0 = g + 2.3 * (1 - i / m); P = [ANG(*c, 0.95, q0, h0), ANG(*c, 2.6, q0, h0), ANG(*c, 2.6, q1, h0), ANG(*c, 0.95, q1, h0)]; o = ANG(0, 0, 1, (q0 + q1) / 2, 0); t.face('paint', P, 0x2a56a8, (0, 0, 1))
            for r_, s in ((2.6, 1), (0.95, -1)): t.face('paint', [ANG(*c, r_, q0, g - 0.2), ANG(*c, r_, q1, g - 0.2), ANG(*c, r_, q1, h0), ANG(*c, r_, q0, h0)], WH, (o[0] * s, o[1] * s, 0))
            t.face('paint', [ANG(*c, 0.95, q1, h0 - 2.3 / m), ANG(*c, 2.6, q1, h0 - 2.3 / m), ANG(*c, 2.6, q1, h0), ANG(*c, 0.95, q1, h0)], 0xf0ece4, (-math.sin(math.radians(q1)) * k, math.cos(math.radians(q1)) * k, 0)); Q.append((q0, h0))
            for r_ in (2.55, 1.0): f.bar('paint', ANG(*c, r_, q0, h0), ANG(*c, r_, q0, h0 + 0.92), 0.05, 0.05, WHITE, 'az')
        for r_ in (2.55, 1.0): f.tube('paint', [ANG(*c, r_, q, h + 0.95) for q, h in Q], 0.045, RD, 5); f.tube('paint', [ANG(*c, r_, q, h + 0.5) for q, h in Q], 0.025, WHITE, 4)
        p = t.P(c[0], c[1] + 0.6); S.post(p[0] + O[0], p[1] + O[1], 2.4, g + 2.0)
    for i in range(34): u, y = R.uniform(-hl + 0.3, hl - 0.3), R.uniform(g + 0.5, top - 0.4); ok = not (abs(u) < 2.4 and y > g + 2.7 or abs(u) < 1.4 or 1.8 < abs(u) < 4.1 and y > g + 2.6 or 4.1 < abs(u) < 5.8 and y < g + 4.8); ok and disc(f, 'paint', (u, 0.015, y), (0, 1, 0), R.uniform(0.09, 0.2), (0xf2c02e, 0xe04a6a, 0x3a8ac8, 0x5ab068, 0xf0883a)[i % 5], 5 if i % 2 else 8, False, i, 0.45 if i % 2 else 0.0)
    t.box('paint', -hl, hl, 0.0, 0.05, g - 0.4, g + 0.25, RD, 'bn'); q = t.P(0, -2.2); S.solid(q[0] + O[0], q[1] + O[1], math.degrees(t.a), hl, 2.3, top)


def kammokuja():
    """Kammokuja: a crooked gate in rusty green iron, two spired cages on its posts, its name in gold on a dark curved board, five stumps of chimneys on the wall behind."""
    a, b = (-122.25, 7891.3), (-126.3, 7894.7); t = fr(a, b); f = t.small(); hl = math.dist(a, b) / 2; g = 38.6; IR, RS, ST = 0x48645e, 0x7a5238, 0x3f5a52; DP = 0x2c2436
    for k in (-1, 1):
        e = t.turn((k * hl, 0.0), 8.0 * k); s = e.small(); pr = ((0.62, 0.52, g - 0.4, g + 0.7), (0.42, 0.36, g + 0.7, g + 3.9), (0.52, 0.6, g + 3.9, g + 4.25))
        for r0, r1, y0, y1 in pr: hoop(e, 'rust', 0, 0, r0, y0, r1, y1, 4, (IR, dim(IR, 0.86)), math.pi / 4)
        y = g + 4.25
        if k < 0: hoop(e, 'rust', 0, 0, 0.85, y, 0.6, y + 1.5, 4, (IR, dim(IR, 0.85)), math.pi / 4); [s.bar('paint', ANG(0, 0, 0.6, 45 + 90 * i, y), ANG(0, 0, 0.42, 45 + 90 * i, y + 1.5), 0.08, 0.08, RS) for i in range(4)]; y += 1.5
        else: e.lathe('rust', 0, 0, [(0.45, y), (0.62, y + 0.3), (0.62, y + 0.85), (0.4, y + 1.25), (0.42, y + 1.5)], IR, 9, False); disc(s, 'lamp', (0, 0.63, y + 0.6), (0, 1, 0), 0.14, 0xff9a3a, 6, True); y += 1.5
        for i in range(10): s.tube('rust', [ANG(0, 0, 0.4, 36 * i, y), ANG(0, 0, 0.27, 36 * i, y + 1.1)], 0.028, IR, 3)
        e.lathe('lamp', 0, 0, [(0.12, y + 0.05), (0.16, y + 0.5), (0.0, y + 0.95)], 0xb8f05a, 6, False); e.lathe('rust', 0, 0, [(0.3, y + 1.1), (0.72 if k > 0 else 0.86, y + 1.16), (0.72 if k > 0 else 0.86, y + 1.24), (0.3, y + 1.34)], IR, 12 if k > 0 else 4, False); e.lathe('rust', 0, 0, [(0.3, y + 1.3), (0.16, y + 2.5), (0.0, y + (4.1 if k > 0 else 3.3))], dim(IR, 0.8), 6, False)
        q = e.P(0, 0); S.post(q[0] + O[0], q[1] + O[1], 0.6, g + 7)
        s.tube('paint', [(-k * 0.2, 0.2, g + 3.95), (k * 0.75, 0.3, g + 3.9), (k * 0.85, 0.3, g + 3.35), (k * 0.45, 0.3, g + 3.3), (k * 0.5, 0.3, g + 3.6)], 0.08, IR, 5)
    n = 12; X = lambda i: -hl + 2 * hl * i / n; BW = lambda u: 0.95 * (1 - (u / hl) ** 2); SG = lambda u: 0.22 * (u / hl) ** 2
    for i in range(n):
        u0, u1 = X(i), X(i + 1); P = lambda u, y: (u, BW(u), y + SG(u))
        for y0, y1, c, p in ((g + 3.05, g + 4.25, DP, 'boards'), (g + 4.25, g + 4.45, RS, 'rust'), (g + 2.85, g + 3.05, RS, 'rust')):
            for s, o in ((1, 0.0), (-1, -0.18)): t.face(p, [(u0, BW(u0) + o, y0 + SG(u0)), (u1, BW(u1) + o, y0 + SG(u1)), (u1, BW(u1) + o, y1 + SG(u1)), (u0, BW(u0) + o, y1 + SG(u0))], c, (0, s, 0))
        t.face('rust', [P(u0, g + 4.45), P(u1, g + 4.45), (u1, BW(u1) - 0.18, g + 4.45 + SG(u1)), (u0, BW(u0) - 0.18, g + 4.45 + SG(u0))], RS, (0, 0, 1))
        if 0 < i < n: u = (u0 + u1) / 2; f.tube('rust', [(u0 + 0.05, BW(u0) + 0.05, g + 2.9), (u0 + 0.05, BW(u) + 0.05, g + 2.3), (u, BW(u) + 0.05, g + 2.12), (u1 - 0.05, BW(u) + 0.05, g + 2.3), (u1 - 0.05, BW(u1) + 0.05, g + 2.9)], 0.045, 0x5a6a78, 4); f.lathe('rust', u, BW(u) + 0.05, [(0.0, g + 1.85), (0.09, g + 2.0), (0.04, g + 2.14)], 0x5a6a78, 4, False)
    N = 'Kammokuja'; wd = [{'K': 0.98, 'm': 0.98, 'j': 0.44, 'k': 0.7}.get(ch, 0.68) for ch in N]
    for i, ch in enumerate(N): u = -hl + 0.55 + (2 * hl - 1.1) * (sum(wd[:i]) + wd[i] / 2) / sum(wd); e = t.turn((u, BW(u) + 0.05), math.degrees(math.atan(-1.9 * u / hl / hl))); word(e, ch, 0, 0.03, g + 3.4 + SG(u), 0.72 if i == 0 else 0.6, 0xffc23c, font=SERIF if 0 else SCRIPT)
    # the dungeon's wall behind it, a green light in its mouth
    p, q = (-121.4, 7891.8), (-132.5, 7901.3); p2, q2 = (-121.2, 7893.6), (-132.4, 7903.2); W = front(Z, (-121.3, 7892.0), (-129.1, 7898.6), 42.6, ST, 'drystone', seed=3); W.quad('lamp', [(1.35, 0.06, g - 0.2), (4.95, 0.06, g - 0.2), (4.95, 0.06, g + 2.6), (1.35, 0.06, g + 2.6)], 0x1a3a20, W.dirs()[0], True); W.quad('lamp', [(2.3, 0.08, g + 0.2), (4.0, 0.08, g + 0.2), (3.7, 0.08, g + 2.1), (2.6, 0.08, g + 2.1)], 0x4a8a34, W.dirs()[0], True); W.quad('lamp', [(2.75, 0.1, g + 0.4), (3.55, 0.1, g + 0.4), (3.4, 0.1, g + 1.7), (2.9, 0.1, g + 1.7)], 0x9ae05a, W.dirs()[0], True); W.box('drystone', 0.9, 1.35, 0, 0.5, g - 0.4, g + 2.9, dim(ST, 1.15), 'b'); W.box('drystone', 4.95, 5.4, 0, 0.5, g - 0.4, g + 2.9, dim(ST, 1.15), 'b'); W.box('drystone', 0.9, 5.4, 0, 0.55, g + 2.6, g + 3.1, dim(ST, 1.1), ''); W.sign(8.2, g + 1.8, 'UH!', 0.7, 0xa8e05a, 0, 'lamp', 0.04, True, SCRIPT); done(W)
    e = fr((-121.4, 7892.2), (-129.0, 7898.7)); [hoop(e, 'rust', -3.9 + 0.95 * i, -0.45, 0.34, 42.4, 0.27, 43.9, 4, (IR, dim(IR, 0.86)), math.pi / 4) or hoop(e, 'rust', -3.9 + 0.95 * i, -0.45, 0.36, 43.85, 0.36, 44.05, 4, IR, math.pi / 4) for i in range(5)]


# ---------------------------------------------------------------- the halls behind them, the brick houses
def halls():
    """The white-roofed halls: red boards on slanted timbers at Peliholvi's end, an arcade in violet light, plain panels to the yard."""
    A = [(-140.3, 7900.9), (-136.0, 7897.3), (-132.5, 7901.3), (-129.0, 7898.7), (-123.4, 7893.5), (-121.4, 7892.2), (-116.0, 7898.4), (-108.3, 7908.7), (-105.9, 7909.7), (-130.6, 7931.0), (-135.0, 7925.9), (-140.8, 7930.8), (-147.4, 7923.2), (-145.3, 7921.1), (-153.1, 7911.9), (-143.8, 7904.0)]; RD = 0xa63a34; top = 41.9
    def cut(W, i, l):
        pass
    P = [L(*p) for p in A]; from linna import ccw
    Q = ccw(P); idx = lambda p: min(range(len(Q)), key=lambda k: math.dist(Q[k], L(*p)))
    def cut2(W, i, l):
        m = ((W.P(l / 2, 0, 0)[0]) + O[0], (W.P(l / 2, 0, 0)[1]) + O[1])
        if m[1] > 7915 and m[0] > -140 or m[0] > -118: [W.box('paint', 1.2 + 4.6 * k, 1.35 + 4.6 * k, 0, 0.08, 36.0, top, 0x77736c, 'b') for k in range(int((l - 1) / 4.6))]
    walls(Z, P, top, 0x9d978c, 'panels', roof=0xc6c8c7, roofpart='panels', lip=0.2, trim=0xd8d8d4, skip=[k for k in range(len(Q)) if {k, (k + 1) % len(Q)} <= {idx((-121.4, 7892.2)), idx((-123.4, 7893.5)), idx((-129.0, 7898.7))}], cut=cut2)
    B = [(-119.2, 7894.4), (-116.2, 7898.2), (-107.5, 7907.9), (-88.4, 7891.5), (-97.2, 7881.3), (-105.1, 7888.1)]; B = [(-116.2, 7898.2), (-107.5, 7907.9), (-88.4, 7891.5), (-97.2, 7881.3)]
    walls(Z, [L(*p) for p in B], 42.2, 0xa39c90, 'panels', roof=0xc9cbca, roofpart='panels', lip=0.2, trim=0xd8d8d4, cut=cut2)
    # Hyper: an open arcade in violet
    a, b = (-132.7, 7901.0), (-136.0, 7897.3); W = front(Z, (-129.3, 7898.6), (-132.5, 7901.3), 41.9, 0x4a2a78, 'panels', seed=3, out=0.12); done(W)
    a, b = (-136.0, 7897.3), (-140.3, 7900.9); t = fr(a, b, 0.08); hl = math.dist(a, b) / 2; g = 38.75; t.box('paint', -hl, hl, 0, 0.12, g - 0.4, 41.95, 0x3a2470, 'bn'); t.face('lamp', [(-hl + 0.3, 0.14, g + 0.05), (hl - 0.3, 0.14, g + 0.05), (hl - 0.3, 0.14, g + 2.3), (-hl + 0.3, 0.14, g + 2.3)], lambda u, v, y: 0x7a4ac8 if y < g + 1 else 0xb890f0, (0, 1, 0), True)
    for i in range(5): u = -hl + 0.75 + 1.02 * i; t.small().box('paint', u - 0.34, u + 0.34, 0.14, 0.55, g, g + 1.5, 0x24204a, 'b'); t.small().box('lamp', u - 0.26, u + 0.26, 0.55, 0.57, g + 0.85, g + 1.35, (0x6af0ff, 0xff7ad0, 0xffe06a)[i % 3], 'bnwet', True)
    word(t, 'HYPER', 0, 0.16, g + 2.55, 0.55, 0xf0a0ff); bulbs(t, [(-hl + 0.3 + 0.35 * i, 0.16, g + 3.15) for i in range(int(2 * hl / 0.35))], (0xff8ae0, 0x8ad0ff), 0.07, (0, 1, 0))
    a, b = (-132.5, 7901.3), (-136.0, 7897.3); W = front(Z, (-132.5, 7901.3), (-136.0, 7897.3), 41.9, 0xd87a9c, 'boards', seed=8, out=0.1); W.shop(2.6, 3.6, g, g + 2.3, 3, 0xf4e8ec, 0.12, 0.9, None, 0.9, False); W.sign(2.65, g + 2.6, 'ONNENVETO', 0.42, 0xfff0b8, 0.02, 'lamp', 0.06, True); done(W); a, b = (-129.0, 7898.4), (-132.5, 7901.3)
    # Peliholvi: the red upper storey leaning out over its steps
    a, b = (-153.1, 7911.9), (-145.3, 7921.1); t = fr(a, b); s = t.small(); hl = math.dist(a, b) / 2; g = gy(t, 0, 1.5); Y = g + 2.9; BK, CB = 0x2a2629, 0xd8c890
    t.box('boards', -hl, hl, 0.0, 0.1, g - 0.8, Y, 0x6a2c2a, 'bn'); t.box('boards', -hl, hl, 0.0, 1.5, Y, Y + 2.6, RD, 'bnt'); t.face('lamp', [(-hl, 0, Y - 0.01), (hl, 0, Y - 0.01), (hl, 1.5, Y - 0.01), (-hl, 1.5, Y - 0.01)], 0x7a4632, (0, 0, -1), True); t.face('metal', [(-hl - 0.2, 1.9, Y + 2.5), (hl + 0.2, 1.9, Y + 2.5), (hl + 0.2, -0.6, Y + 3.5), (-hl - 0.2, -0.6, Y + 3.5)], 0x3a3a3f, (0, 0.4, 1)); t.box('paint', -hl - 0.2, hl + 0.2, 1.8, 1.92, Y + 2.35, Y + 2.55, BK, '')
    for i in range(6):
        u = -hl + 0.2 + (2 * hl - 0.4) * i / 5; t.bar('wood', (u, 1.95, g - 0.4), *(((u, 1.6, Y),) if i in (2, 3) else ((u, 1.42, Y + 2.4),)), 0.24, 0.24, BK, 'a'); [s.tube('paint', [(u + 0.12, 1.5 - 0.02 - r_ * 0.0 - 0.32 * j + 0.16 * math.cos(q), Y - 0.25 - 0.3 * j + 0.16 * math.sin(q)) for q in [TAU * k / 8 for k in range(9)]], 0.03, CB, 4) for j in range(3) for r_ in (0,)]; s.bar('paint', (u + 0.12, 1.55, Y - 0.05), (u + 0.12, 0.15, Y - 1.3), 0.06, 0.12, CB)
        blob(s, 'paint', (u, 2.15, Y + 2.55), (0.17, 0.4, 0.2), 0x4a3a34, 6, 4); disc(s, 'paint', (u, 2.5, Y + 2.62), (0, 1, 0.2), 0.1, 0xe8c04a, 6); q = t.P(u, 1.9); S.post(q[0] + O[0], q[1] + O[1], 0.2, Y)
    for i in range(6): t.box('boards', -1.6, 1.6, 0.05, 2.4 - 0.32 * i, g - 0.3 + 0.0, g + 0.17 * (i + 1), (0xc8403c, 0xf0ebe2)[i % 2], 'bn') if i < 5 else None
    t.box('lamp', -1.3, 1.3, 0.11, 0.13, g + 0.85, Y - 0.35, 0xc85a3a, 'bnwet', True); [t.box('lamp', u - 0.95, u + 0.95, 0.11, 0.13, g + 1.0, Y - 0.6, 0xd8884a, 'bnwet', True) for u in (-4.3, 4.3)]
    t.box('paint', -3.4, 3.4, 1.55, 1.62, Y + 0.55, Y + 1.95, 0xd23a34, ''); t.box('paint', -3.25, 3.25, 1.62, 1.66, Y + 0.68, Y + 1.82, 0xf2e6c4, 'bn'); word(t, 'Peliholvi', 0, 1.68, Y + 0.92, 0.72, (0x2f86c8, 0x2f86c8, 0xe04a34, 0xe04a34, 0xe0a020, 0x2f86c8, 0xe04a34, 0xe0a020, 0x2f86c8), font=SCRIPT); bulbs(s, [(-3.33 + 0.37 * i, 1.68, y) for i in range(19) for y in (Y + 0.61, Y + 1.88)], WARM, 0.055, (0, 1, 0))
    S.wall(*[A[i] for i in (13, 14, 15, 0, 1, 2, 4, 5)], top=top, both=True); S.wall(*[A[i] for i in (5, 6, 7, 8, 9, 10, 11, 12, 13)], top=top, both=True); S.wall((-107.5, 7907.9), (-88.4, 7891.5), (-97.2, 7881.3), (-105.1, 7888.1), top=top, both=True)


def bricks():
    """The old reservoir under Vuoristorata's far bend, a long hall of dark brick with piers and small high windows, and the park's brick office."""
    BR = 0x8f4636
    def big(W, i, l):
        m = max(1, round(l / 6.4))
        for k in range(m + 1): s = l * k / m; W.box('brick', max(0, s - 0.45), min(l, s + 0.45), 0, 0.28, 34.0, 49.7, dim(BR, 1.06), 'bt')
        for k in range(m):
            s = l * (k + 0.5) / m; W.win(s, 2.6, 46.6, 48.4, (4, 2), frame=0x4a5058, sill=0xb8b0a4, curtain=False, lit=False, depth=0.18)
            if k % 3 == 1: W.win(s, 1.5, 42.8, 45.0, (2, 4), frame=0x4a5058, sill=0xb8b0a4, curtain=False, lit=False, depth=0.18)
        W.band(0, l, 45.6, 0.25, 0.1, 0xb0a698, 'concrete'); W.cornice(0, l, 49.7, 0xb0a698, 0.5, 0.35, 'concrete')
        if l > 40 and W.P(l / 2, 0, 0)[1] > -90 + 0: g = W.yg(l / 2); W.door(l * 0.5, 3.4, g, g + 3.6, col=0x4a5a50, leaves=2, light=0.0, case=0.2, cc=0xb0a698)
    walls(Z, [L(*p) for p in ((-117.9, 7803.3), (-151.5, 7743.4), (-108.9, 7719.8), (-76.1, 7779.9))], 50.2, BR, 'brick', roof=0x4d5155, lip=0.35, trim=0x9a9a9a, cut=big, rows=(45.6,))
    def off(W, i, l):
        m = max(1, round(l / 2.7)); gm = max(W.yg(0), W.yg(l))
        for y in (39.0, 42.6):
            if y < gm - 0.2 and y + 2 < gm + 1.4: continue
            for k in range(m): W.win(l * (k + 0.5) / m, 1.45, max(y, gm + 0.7), y + 1.9, (3, 2), frame=0xe8e4da, sill=0xb9b3a8, curtain=False, lit=None, depth=0.16)
        W.band(0, l, 45.1, 0.18, 0.06, 0xb0a698, 'concrete')
    walls(Z, [L(*p) for p in ((-160.5, 7729.6), (-167.1, 7718.0), (-143.2, 7704.3), (-138.1, 7713.1), (-144.5, 7716.7), (-142.9, 7719.6))], 46.0, 0xa35a42, 'brick', roof=0x787b7e, lip=0.35, trim=0x5a5d60, cut=off)


def yards():
    """Benches, lamps, flowers and strings of light along the paths between them."""
    for x, z_, d in ((-154.0, 7875.6, -30), (-158.6, 7878.8, 150), (-172.4, 7886.6, 50), (-168.4, 7893.0, 50), (-165.4, 7898.0, 50), (-133.0, 7868.4, 150), (-128.4, 7879.4, 40), (-104.0, 7868.6, 238), (-101.0, 7863.4, 238), (-180.6, 7815.4, 90), (-181.0, 7806.0, 90), (-172.8, 7828.4, 120)): bench(x, z_, d)
    for x, z_ in ((-168.6, 7879.6), (-141.0, 7877.4), (-128.6, 7866.6), (-105.4, 7853.4), (-100.4, 7858.0), (-176.6, 7821.6), (-178.0, 7834.0), (-157.8, 7829.6), (-194.0, 7862.0), (-184.0, 7871.0), (-133.4, 7890.6)): lamppost(Z, x, z_)
    for x, z_ in ((-139.6, 7880.6), (-134.0, 7884.0), (-143.6, 7876.2)): treebench(x, z_); S.plant(x, z_, 8.0, 5.0, 1)
    for x, z_, c in ((-165.0, 7875.0, (0xe04a5a, 0xf4d84a)), (-160.6, 7880.4, (0xf2efe8, 0xe06aa0)), (-127.6, 7893.4, (0xf08a2e, 0xf4d84a)), (-118.6, 7884.4, (0xe06aa0, 0xf2efe8)), (-106.8, 7882.2, (0xe04a5a, 0xf2efe8)), (-152.6, 7831.4, (0xf4d84a, 0xe04a5a))): planter(x, z_, 0.8, c)
    for a, b in (((-168.6, 7879.6), (-141.0, 7877.4)), ((-141.0, 7877.4), (-128.6, 7868.0)), ((-128.6, 7866.6), (-105.4, 7853.4)), ((-141.0, 7877.4), (-133.4, 7890.6)), ((-184.0, 7871.0), (-168.6, 7879.6))): swag(T, (*L(*a), G(*a) + 4.0), (*L(*b), G(*b) + 4.0), 1.0, 0.9)
    for x, z_ in ((-138.2, 7872.6), (-141.4, 7874.8), (-139.6, 7877.6), (-142.6, 7878.4)): table(x, z_, 0xe07a4a, None, 4)
    for i, (x, z_) in enumerate(((-158.4, 7879.0), (-160.4, 7882.0), (-131.6, 7869.6))): h = Z.at(x, z_, 20 * i); y = gy(h); flag(h, 0, 0, y, 5.6, (0xf2c02e, 0xd8443c, 0x3a8ac8, 0x4aa85a)[i], 0.9, 2.6, r=0.05); Z.post(x, z_, 0.1, 5.6)
    carpet(Z, [(-151.6, 7877.6), (-141.6, 7871.6), (-138.6, 7885.0), (-143.4, 7893.6), (-141.0, 7888.8), (-146.0, 7884.6)], (0xb08a78, 0xc8b0a0), 1.5, -38.0, part='pavers')
    # the red kiosk with the ice creams beside the games
    stall(Z.at(-134.9, 7876.0, 25.0), 3.4, 2.4, 2.6, 0xe88ab0, WHITE, PINK, WHITE, 'TÖTTERÖ', 0xffe0f0, seed=9); S.solid(-134.9, 7876.0, 25, 1.7, 1.2, 42.0); e = Z.at(-134.9, 7876.0, 25.0); y = gy(e) + 2.8; hoop(e, 'paint', 0, 0, 0.08, y + 0.6, 0.5, y + 1.9, 9, (0xd89a4a, 0xc88a3c)); [blob(e, 'paint', (0, 0, y + 2.0 + 0.36 * i), (0.56 - 0.15 * i, 0.56 - 0.15 * i, 0.3), 0xf8f0e4, 9, 4) for i in range(3)]


for f_ in (kingi, kingicafe, swingi, chains, station, strosseli, maze, games, pellen, taikasirkus, kammokuja, halls, bricks, yards):
    n0 = len(Z.k.f), len(Z.f.f); f_(); print(f'{f_.__name__:12s} main {len(Z.k.f) - n0[0]:6d} fine {len(Z.f.f) - n0[1]:6d}')
S.clear((-194, 7836), (-160, 7836), (-160, 7872), (-176, 7872), (-194, 7852)); S.clear((-164, 7880), (-138, 7880), (-138, 7898), (-154, 7913), (-166, 7898)); S.clear((-196, 7870), (-179, 7870), (-179, 7890), (-190, 7890)); S.clear((-195, 7803), (-178, 7803), (-178, 7820), (-195, 7820)); S.clear((-172, 7827), (-156, 7827), (-156, 7843), (-172, 7843)); S.clear((-155, 7845), (-134, 7836), (-108, 7836), (-108, 7850), (-149, 7873), (-160, 7864)); S.clear((-131, 7867), (-110, 7854), (-101, 7866), (-120, 7882)); S.clear((-153, 7911), (-120, 7888), (-108, 7884), (-96, 7880), (-88, 7892), (-131, 7932), (-150, 7924)); S.clear((-152, 7743), (-109, 7719), (-75, 7780), (-118, 7804)); S.clear((-168, 7718), (-143, 7703), (-137, 7713), (-160, 7731)); S.clear((-178, 7776), (-160, 7790), (-149, 7818), (-156, 7819), (-169, 7800))
Z.save()
