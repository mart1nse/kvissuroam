"""The gravel yard before Häme Castle (24 Dec 2026), where the drift cars drive to in a parade on the evening before the races at Ahvenisto and stand for the town to look at.
A gate built of old tyres in the likeness of the castle behind it, the cars in a line with their tails to the moat, a team's lorry with its side up, wristbands and autographs,
music from the roof of a container, a table-sized drift track for small cars, one bay whose car broke down on the way: it stands on a trailer by the avenue. The middle is free.
    <Blender python> tools/hel/blender/cars_linna.py"""
import math
import random

from carlife import AMBER, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed
from lorry import lorry, trailer

L = Life('cars_linna', (2340.0, 243.0), 'hml'); D = -13.0; R = random.Random(11); c0, s0 = math.cos(math.radians(D)), math.sin(math.radians(D))
P = lambda u, v: (2340 + u * c0 - v * s0, 240 + u * s0 + v * c0)      # the yard's own axes: u along the moat to the east, v away from the castle
E, N, W, S = D - 90, D + 180, D + 90, D


def tower(x, z, n, cols=(RUBBER,), r=0.31, h=0.2, sides=10, top=True):
    """Tyres one on another in one skin, each in the colour somebody gave it."""
    T = L.T(x, z, R.uniform(0, 40)); y = L.gy(T); hold(0.5)
    for i in range(n): e = y + i * h; T.lathe('paint', 0, 0, [(r * 0.88, e), (r, e + h * 0.3), (r, e + h * 0.7), (r * 0.88, e + h)], dim(cols[i % len(cols)], R.uniform(0.92, 1.12)), sides, cap=False)
    if top: e = y + n * h; T.lathe('paint', 0, 0, [(r * 0.88, e), (r * 0.6, e - 0.02), (r * 0.56, e - h * 0.6)], 0x3a3b42, sides, cap=False); T.lathe('paint', 0, 0, [(r * 0.58, e - h * 0.6), (0, e - h * 0.6)], 0x1d1e24, sides, cap=False)
    hold(1.0); L.S.post(x, z, r, y + n * h); return y + n * h


# ---- the gate: two towers of lorry tyres painted brick and cream, on each a round of painted boards with lit loopholes and a dark roof, as the castle's own have
GA, GB = (2321.8, 228.4), (2320.6, 240.6); BRICK, ROOF = 0xc86a62, 0x4a4468; brick = (BRICK, BRICK, BRICK, 0xf0e0cc)
for (x, z), s in ((GA, 0.3), (GB, 1.1)):
    for i in range(4): a = s + math.pi / 2 * i; top = tower(x + 0.74 * math.cos(a), z + 0.74 * math.sin(a), 11, brick, 0.5, 0.27, 11, top=False)
    T = L.T(x, z, math.degrees(s)); t = T.small(); y = max(L.gy(T), top - 2.97) + 2.9; n = 10; r = 1.36; q = lambda i, e: (e * math.cos(2 * math.pi * i / n), e * math.sin(2 * math.pi * i / n)); hold(0.5); T.lathe('wood', 0, 0, [(0.2, y), (r + 0.06, y), (r + 0.06, y + 0.1), (r, y + 0.1)], dim(WOOD, 0.8), n, cap=False)
    for i in range(n):
        a, b, o = q(i, r), q(i + 1, r), 2 * math.pi * (i + 0.5) / n; o = (math.cos(o), math.sin(o), 0); T.face('boards', [(*a, y + 0.1), (*b, y + 0.1), (*b, y + 1.05), (*a, y + 1.05)], dim(BRICK, 0.94 + 0.1 * (i % 2)), o); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); e = (b[0] - a[0], b[1] - a[1]); f = lambda k, h, d: (m[0] + e[0] * k + o[0] * d, m[1] + e[1] * k + o[1] * d, y + h)
        if i % 2 == 0: t.face('paint', [f(-0.24, 0.26, 0.012), f(0.24, 0.26, 0.012), f(0.24, 0.72, 0.012), f(0, 0.93, 0.012), f(-0.24, 0.72, 0.012)], 0xf0e0cc, o); hold(0.2); t.face('lamp', [f(-0.13, 0.32, 0.02), f(0.13, 0.32, 0.02), f(0.13, 0.68, 0.02), f(0, 0.82, 0.02), f(-0.13, 0.68, 0.02)], 0xffcf86, o, True); hold(0.5)
        a, b, c, d = q(i, r + 0.22), q(i + 1, r + 0.22), q(i + 1, 0.05), q(i, 0.05); T.face('sheet', [(*a, y + 1.0), (*b, y + 1.0), (*c, y + 2.35), (*d, y + 2.35)], dim(ROOF, 0.9 + 0.2 * (i % 2)), (o[0], o[1], 0.9)); T.face('paint', [(*a, y + 1.0), (*b, y + 1.0), (*q(i + 1, r), y + 1.02), (*q(i, r), y + 1.02)], dim(ROOF, 0.7), (0, 0, -1))
    hold(1.0); L.flags(x, z, 9.4, (0x8f86b8, BRICK, 0xf0c39a), 0.4, 0.95, 2.4); L.pool(x, z, 3.0, AMBER, 0.1)
L.banner(GA, GB, 5.35, 'SIVUTTAIN LINNAAN', 0.8, 0xf4e6d2, 0xa03f5e, 0.25, posts=False, drop=1.4)      # ("sideways to the castle")
L.lights([(*GA, 5.2), (*GB, 5.2)], sag=0.35, posts=False, step=0.7, cols=(AMBER, PINK), glow=0)

# ---- the line: seven of them with their tails to the castle, two under cloth, between them what a team sets down first
A, B0 = (2326.6, 228.2), (2354.8, 225.4); g = math.degrees(math.atan2(B0[1] - A[1], B0[0] - A[0])); st = math.hypot(B0[0] - A[0], B0[1] - A[1]) / 8; X = L.T(*A, g); bay = lambda i, v, e=0.0: L.xz(X, (i + 0.5) * st + e, v)
for i, c in enumerate(('s14d #f3f1ec', 'rx7d #7fd6c6', 'e36d #ef5a1e', '', 'v940d #1d3a6e', 'evo6 #e8b400', 'e36d #18a06a', 's14d #f3f1ec')):
    if c: L.car(*bay(i, R.uniform(-0.3, 0.4)), g + R.uniform(-3, 3), c, neon={1: VIOLET, 4: PINK}.get(i))
for i, c in ((1, 0xb9a6dc), (5, 0x8fc8c4)): L.gazebo(*bay(i, 0.1), g, 3.3, c)
for i, n in ((0, 5), (3, 4), (6, 6)): tower(*bay(i, -1.0 + 0.2 * i, st / 2), n, (RUBBER, 0x3c3d46))
for i in range(4): T = X.turn(((3.5) * st + (0.75 if i % 2 else -0.75), 1.25 if i < 2 else -1.25)); y = L.gy(T); t = T.small(); [t.bar('metal', (0.16 * math.cos(a), 0.16 * math.sin(a), y), (0, 0, y + 0.3), 0.03, 0.03, 0xd8a23c, skip='az') for a in (0.5, 2.6, 4.7)]; t.lathe('metal', 0, 0, [(0.03, y + 0.24), (0.05, y + 0.4)], STEEL, 6)
Y = L.T(*bay(3, 1.9), g + 6); y = L.gy(Y); t = Y.small(); hold(0.5)          # (the empty bay's board: "gave up on the way")
for s in (-1, 1): t.bar('wood', (s * 0.62, 0, y), (s * 0.62, -0.05, y + 1.25), 0.05, 0.05, dim(WOOD, 0.85), skip='az')
Y.box('wood', -0.85, 0.85, -0.06, -0.02, y + 0.5, y + 1.28, 0xcfae84, ''); L.word(t, 0, -0.012, y + 0.94, 'HYYTYI', 0.24, 0x7a3a4a, keep=0.5); L.word(t, 0, -0.012, y + 0.62, 'MATKALLE', 0.2, 0x7a3a4a, keep=0.5)
for i, n in ((0, '7'), (2, '34'), (4, '86'), (6, '12'), (7, '240')):         # (a start number on a stick before each)
    T = L.T(*bay(i, 2.75, 1.0), g + R.uniform(-14, 14)); y = L.gy(T); t = T.small(); t.lathe('concrete', 0, 0, [(0.13, y), (0.11, y + 0.09)], 0xb5b0a7, 8); t.bar('metal', (0, 0, y), (0, 0, y + 0.8), 0.025, 0.025, STEEL, skip='az'); hold(0.45); t.box('paint', -0.23, 0.23, 0.01, 0.03, y + 0.72, y + 1.08, 0xf4ecdc, ''); L.word(t, 0, 0.034, y + 0.79, n, 0.22, 0x5a4a8c, font='slant')
def can(x, z, c=0xd2494a): T = L.T(x, z, R.uniform(0, 180)); y = L.gy(T); t = T.small(); hold(0.5); t.box('paint', -0.17, 0.17, -0.08, 0.08, y, y + 0.36, c, 'b'); t.bar('paint', (-0.1, 0, y + 0.41), (0.08, 0, y + 0.41), 0.03, 0.03, c); [t.bar('paint', (e, 0, y + 0.35), (e, 0, y + 0.42), 0.03, 0.03, c) for e in (-0.1, 0.08)]; hold(1.0)
for i, v, e in ((1, -1.3, 1.45), (1, -1.0, 1.5), (4, -1.7, -1.5), (6, 1.0, -1.65)): can(*bay(i, v, e), 0xd2494a if v < -1.2 else 0xe9b44a)
for i, v, e, c in ((2, -0.9, 1.7, 0xb84a64), (5, -1.0, 1.55, 0x4f86a8)): x, z = bay(i, v, e); T = L.T(x, z, g + 8); L.cabinet(T, 0, 0, L.gy(T), c); L.S.post(x, z, 0.35, L.gy(T) + 0.95)
L.jack(*bay(3, -0.2, 0.2), g + 60); L.cooler(*bay(5, -2.2, 0.8), g); L.chair(*bay(6, 1.9, -1.6), g + 20, 0x8f86b8); L.chair(*bay(2, 1.7, 1.75), g - 30, 0x5f9ea8)
def globe(x, z, h=4.2):                                             # the park's own lamps: a pale post, a white globe
    T = L.T(x, z); y = L.gy(T); T.lathe('metal', 0, 0, [(0.08, y - 0.1), (0.07, y + 0.4), (0.045, y + 0.45), (0.04, y + h)], 0xdcdcd8, 7); hold(0.25); T.lathe('lamp', 0, 0, [(0.07, y + h), (0.2, y + h + 0.1), (0.25, y + h + 0.25), (0.2, y + h + 0.4), (0.0, y + h + 0.5)], 0xfff0d2, 10); hold(1.0); L.S.post(x, z, 0.12, y + 3); L.pool(x, z, 3.8, WARM, 0.13)
lamps = [bay(0, -3.1, st / 2), bay(3, -3.1, st / 2), bay(6, -3.1, st / 2)]; [globe(*q) for q in lamps]

# ---- the team's lorry along the ditch: its side up, tyres and tools in the light, a neon car on its cheek, cloth out before it
A2, y = lorry(L, *P(19.6, -3.6), N, 'KESÄYÖ', 0xc56a8c, 0xf2cfa4, PINK); trailer(L, A2, y, -13.6, -1.1, 1.15); G = A2.turn((-7.35, -1.25), 180); X2 = 6.25; b1, t1, u0, u1 = y + 1.05, y + 3.95, -5.6, 1.2; body = lambda u, v, q: mixed(0xf6e6da, 0xc56a8c, min(1, max(0, (u + 3.5) / 9)) * 0.8); hold(0.45)
A2.box('paint', -13.6, -1.1, 1.2, 1.25, b1, t1, 0xe6b6bc, ''); A2.box('paint', -13.6, -1.1, -1.25, 1.25, t1 - 0.05, t1, 0xf2dfd6, ''); [A2.box('paint', *q, -1.25, 1.25, b1, t1, 0xdd9fae, '') for q in ((-13.6, -13.55), (-1.15, -1.1))]; A2.box('boards', -13.6, -1.1, -1.25, 1.25, b1, b1 + 0.1, 0x8f7f78, ''); L.solid(A2, -13.6, -1.1, -1.3, 1.25, t1)
for a, c, h0, h1 in ((-X2, u0, b1, t1), (u1, X2, b1, t1), (u0, u1, y + 3.4, t1), (u0, u1, b1, b1 + 0.14)): G.face('paint', [(a, 0.01, h0), (c, 0.01, h0), (c, 0.01, h1), (a, 0.01, h1)], body, (0, 1, 0)); G.box('paint', a, c, -0.05, 0.005, h0, h1, 0xd9a8a8, 's')
hold(0.25); f0, c1 = b1 + 0.1, y + 3.4; G.face('lamp', [(u0, -2.38, f0), (u1, -2.38, f0), (u1, -2.38, c1), (u0, -2.38, c1)], lambda u, v, q: mixed(0xd98f7a, 0xffe9c6, min(1, max(0, (q - f0) / 1.9))), (0, 1, 0), True); G.face('lamp', [(u0, -2.38, c1), (u1, -2.38, c1), (u1, 0, c1), (u0, 0, c1)], 0xfff3dc, (0, 0, -1), True); hold(0.6)
for q, o in ((u0, 1), (u1, -1)): G.face('panels', [(q, -2.38, f0), (q, 0, f0), (q, 0, c1), (q, -2.38, c1)], 0xe6c0a4, (o, 0, 0))
L.shelf(G, -4.4, -2.1, f0, 2.1, 1.85); L.shelf(G, -0.1, -2.1, f0, 2.2, 1.85, 'boxes'); L.cabinet(G, -2.75, -2.0, f0, 0x4f6fa8, 0.9); L.cabinet(G, -1.75, -2.0, f0, 0x4f6fa8, 0.9); L.word(G.small(), -2.25, -2.36, f0 + 1.42, 'SIVULUISU', 0.3, 0xa03f5e, font='slant', keep=0.4)      # ("side slide")
L.word(G, -2.2, 0.02, y + 3.5, 'SIVULUISU', 0.34, 0x8a3458, font='slant', keep=0.3); L.neoncar(G, 3.7, 0.06, b1 + 0.75, 3.6, CYAN, 'box', PINK)
for i, (cx, r) in enumerate(((1.75, 0.3), (1.95, 0.5), (1.6, 0.42))): L.tube(G, [(cx - 0.12 + r * (0.5 + 0.5 * j / 9) * math.cos(j * 0.72 + i * 2), 0.07, b1 + 0.75 + 0.35 * i + r * (0.5 + 0.5 * j / 9) * math.sin(j * 0.72 + i * 2)) for j in range(9)], 0xf4d9f0, 0.014)
for i in range(3): G.small().box('metal', 0.1, 0.9, 0.05 + i * 0.27, 0.32 + i * 0.27, y + 0.85 - i * 0.3, y + 0.9 - i * 0.3, 0x8d939b, '')
hold(0.5); n = 10; w0, w1, o = u0 - 0.2, u1 + 0.2, 3.3
for i in range(n): a, c = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n; col = 0xf6ead8 if i % 2 else 0xd98fa4; G.face('sheet', [(a, 0.02, y + 3.45), (c, 0.02, y + 3.45), (c, o, y + 2.95), (a, o, y + 2.95)], col, (0, 0.2, 1)); G.face('sheet', [(a, o, y + 2.95), (c, o, y + 2.95), (c, o, y + 2.72), (a, o, y + 2.72)], dim(col, 0.92), (0, 1, 0))
for u in (w0 + 0.1, w1 - 0.1): G.bar('metal', (u, o - 0.05, L.gy(G, u, o) - 0.05), (u, o - 0.05, y + 2.95), 0.05, 0.05, 0xd9d7d2, skip='az'); L.post(G, u, o - 0.05, 0.1, 2.8)
f = lambda u, v: (u, v, L.gy(G, u, v) + 0.025); [G.face('paint', [f(w0 + i * 1.44, 0.3 + j * 1.45), f(w0 + (i + 1) * 1.44, 0.3 + j * 1.45), f(w0 + (i + 1) * 1.44, 0.3 + (j + 1) * 1.45), f(w0 + i * 1.44, 0.3 + (j + 1) * 1.45)], 0x8d86a8 if (i + j) % 2 else 0xb9b0c8, (0, 0, 1)) for i in range(5) for j in range(2)]; hold(1.0)
L.engine(*L.xz(G, -4.6, 1.6), W + 20); L.chair(*L.xz(G, -1.4, 2.1), W - 30, 0xd98aa0); L.chair(*L.xz(G, -0.4, 1.7), W + 25, 0x8f86b8); L.jack(*L.xz(G, -2.8, 2.5), W + 70); can(*L.xz(G, -3.4, 1.0)); tower(*L.xz(G, 1.9, 0.75), 6); tower(*L.xz(G, 2.7, 0.7), 4, (RUBBER, 0x3c3d46)); L.pool(*L.xz(G, -2.2, 2.4), 3.2, WARM, 0.16, oval=1.4, deg=W)
L.car(*L.xz(G, -2.3, 7.0), W + 24, 'v940 #16382c'); L.car(*P(7.0, 16.6), N + 4, 'volvo240 #6b1a1c'); L.car(*P(-12.9, 15.2), N - 3, 'ae86 #b3191b')

# ---- wristbands by the gate: a small booth with its hatch up, the queue's posts and rope still out
Q = L.T(2326.2, 244.6, N + 14); t = Q.small(); lo, y = L.foot(Q, -1.3, 1.3, -0.9, 0.9); hold(0.6); Q.box('boards', -1.3, 1.3, -0.9, 0.9, lo - 0.1, y + 1.05, 0x8fb8c4, 't'); Q.box('boards', -1.3, 1.3, -0.9, -0.84, y + 1.05, y + 2.4, 0x8fb8c4, ''); [Q.box('boards', *sorted((s * 1.3, s * 1.1)), -0.9, 0.9, y + 1.05, y + 2.4, 0x8fb8c4, '') for s in (-1, 1)]; Q.box('boards', -1.1, 1.1, 0.84, 0.9, y + 2.05, y + 2.4, 0x8fb8c4, '')
Q.box('metal', -1.5, 1.5, -1.05, 1.35, y + 2.4, y + 2.5, 0xf1e6cf, ''); Q.box('wood', -1.15, 1.15, 0.6, 1.15, y + 1.0, y + 1.05, 0xcfae84, ''); hold(0.25); Q.face('lamp', [(-1.1, -0.83, y + 1.05), (1.1, -0.83, y + 1.05), (1.1, -0.83, y + 2.4), (-1.1, -0.83, y + 2.4)], lambda u, v, q: 0xffe6bd if q > y + 1.6 else 0xe6a27a, (0, 1, 0), True); hold(1.0); L.solid(Q, -1.3, 1.3, -0.9, 1.15, y + 2.4)
hold(0.5); Q.box('paint', -1.35, 1.35, 1.3, 1.36, y + 2.5, y + 3.0, 0xa03f5e, ''); L.word(t, 0, 1.37, y + 2.61, 'RANNEKKEET', 0.27, 0xffe9c8, 'lamp', 'slim', True); L.tube(Q, [(-1.35, 1.4, y + 2.46), (1.35, 1.4, y + 2.46)], AMBER, 0.02)
for i, c in enumerate((PINK, AMBER, CYAN, 0xb9a6dc)): hold(0.35); t.lathe('paint', -0.85 + i * 0.24, 0.92, [(0.085, y + 1.05), (0.085, y + 1.11)], c, 9); t.box('paint', 0.2, 0.75, 0.75, 1.05, y + 1.05, y + 1.09, 0xf4f0e6, 'b')      # (rolls of bands in four colours, the list)
hold(1.0); ropes = [L.xz(Q, u, v) for u, v in ((-0.9, 1.9), (-0.9, 3.4), (0.9, 3.7), (0.9, 2.1))]
for q in ropes: T = L.T(*q); y = L.gy(T); T.small().lathe('metal', 0, 0, [(0.16, y), (0.15, y + 0.03), (0.025, y + 0.05), (0.025, y + 0.92), (0.045, y + 0.95), (0.0, y + 1.0)], 0xe3c15c, 8)
hold(0.4); [L.f.tube('paint', [(*L.S.uv((p[0] + (q[0] - p[0]) * j / 5, p[1] + (q[1] - p[1]) * j / 5)), M.ground(*p) + 0.9 - 0.25 * (1 - (2 * j / 5 - 1) ** 2)) for j in range(6)], 0.022, 0xb8405f, 5) for p, q in zip(ropes, ropes[1:])]; hold(1.0)

# ---- autographs: a long table under two posts and a name, cards, pens, caps, four chairs pushed back
Q = L.T(*P(12.6, 12.6), N + 24); t = Q.small(); y = L.gy(Q); hold(0.5); Q.box('sheet', -2.6, 2.6, -0.38, 0.38, y + 0.06, y + 0.78, 0xe3a3b6, 'b'); Q.box('paint', -2.62, 2.62, -0.4, 0.4, y + 0.76, y + 0.79, 0xf4e6e0, 'b'); L.solid(Q, -2.6, 2.6, -0.4, 0.4, y + 0.8); hold(0.5)
for i in range(4):
    u = -1.95 + i * 1.3; [t.box('paint', u - 0.2 + 0.03 * j, u + 0.0 + 0.03 * j, 0.02 + 0.02 * j, 0.3 + 0.02 * j, y + 0.79 + j * 0.02, y + 0.81 + j * 0.02, (0x8fc4c8, 0xf0c39a, 0xc9b2e4, 0xf4a9bc)[(i + j) % 4], 'b') for j in range(2 + i % 3)]; t.tube('paint', [(u + 0.16, 0.12, y + 0.8), (u + 0.27, 0.2, y + 0.8)], 0.011, 0x2c2a3a, 5); L.chair(*L.xz(Q, u + R.uniform(-0.15, 0.15), -1.0 - 0.3 * R.random()), N + 24 + R.uniform(-25, 25), (0x8f86b8, 0x5f9ea8, 0xe0a860, 0xd98aa0)[i])
def cap(u, v, h, c, a): k = Q.turn((u, v), a).small(); hold(0.45); k.lathe('paint', 0, 0, [(0.1, h), (0.1, h + 0.05), (0.06, h + 0.1), (0, h + 0.115)], c, 9, cap=False); k.face('sheet', [(-0.075, 0.07, h + 0.012), (0.075, 0.07, h + 0.012), (0.06, 0.19, h + 0.004), (-0.06, 0.19, h + 0.004)], dim(c, 0.85), (0, 0, 1))
[cap(u, 0.12, y + 0.79, c, a) for u, c, a in ((-0.1, 0xb8405f, 15), (0.85, 0x4f86a8, -30), (2.3, 0xe9b44a, 20))]; hold(0.45); t.lathe('paint', -2.35, 0.0, [(0.12, y + 0.79), (0.145, y + 0.88), (0.14, y + 0.98), (0.08, y + 1.06), (0, y + 1.08)], 0xf0ece2, 12, cap=False); t.box('glass', -2.46, -2.24, 0.09, 0.14, y + 0.9, y + 0.98, 0x2c3142, '')      # (caps, a helmet)
for s in (-1, 1): Q.bar('metal', (s * 2.75, -0.5, L.gy(Q, s * 2.75, -0.5) - 0.1), (s * 2.75, -0.5, y + 3.0), 0.06, 0.06, 0xd9d7d2, skip='az'); L.post(Q, s * 2.75, -0.5, 0.1, 2.8)
Q.box('paint', -2.75, 2.75, -0.53, -0.47, y + 2.15, y + 2.95, 0x4d4470, ''); L.word(Q, 0, -0.46, y + 2.34, 'NIMMARIT', 0.42, 0xffd9b0, 'lamp', 'slant', True); L.tube(Q, [(-2.7, -0.44, y + 2.2), (2.7, -0.44, y + 2.2)], PINK, 0.02); hold(1.0); L.pool(*L.xz(Q, 0, 1.4), 2.4, 0xffb0cc, 0.12, oval=1.5, deg=N + 24)

# ---- music: a painted container, on its roof two decks between loudspeakers, a parasol, the evening's name in lamps
cx, cz = P(1.0, 16.2); L.box(cx, cz, N, 0x6d5f94, words='linna', seed='101', neon=CYAN); C = L.T(cx, cz, N); t = C.small(); y = L.foot(C, -3.03, 3.03, -1.22, 1.22)[1] + 2.6; hold(0.5)
for u in (-2.45, 2.45):
    for i in range(2): e = y + i * 0.95; C.box('paint', u - 0.42, u + 0.42, -0.1, 0.6, e, e + 0.93, 0x2f3038, 'b'); [t.face(pt, [(u + r * math.cos(math.pi * j / 6), 0.605 + d, e + q + r * math.sin(math.pi * j / 6)) for j in range(12)], c, (0, 1, 0)) for pt, q, r, d, c in (('metal', 0.32, 0.27, 0, 0x6a6b74), ('paint', 0.32, 0.12, 0.006, 0x1f2026), ('metal', 0.74, 0.12, 0, 0x6a6b74))]
C.box('paint', -1.1, 1.1, -0.1, 0.5, y, y + 0.95, 0xe3a3b6, 'b'); [t.box('metal', u - 0.24, u + 0.24, 0.0, 0.42, y + 0.95, y + 1.02, 0x3a3b44, 'b') or t.lathe('paint', u - 0.04, 0.21, [(0.16, y + 1.02), (0.16, y + 1.035)], 0x1f2026, 14) or t.lathe('paint', u - 0.04, 0.21, [(0.05, y + 1.036), (0.05, y + 1.04)], c, 8) for u, c in ((-0.65, PINK), (0.65, CYAN))]; t.box('metal', -0.28, 0.28, 0.02, 0.4, y + 0.95, y + 1.05, 0x8d8fa0, 'b'); [t.box('lamp', -0.22 + i * 0.09, -0.18 + i * 0.09, 0.1, 0.3, y + 1.05, y + 1.055, (CYAN, PINK, AMBER)[i % 3], 'b', True) for i in range(5)]
t.lathe('metal', 0.1, -0.7, [(0.03, y), (0.03, y + 2.3)], 0xd9d7d2, 6); hold(0.5)
for i in range(8): q = lambda j, e: (0.1 + e * 1.5 * math.cos(math.pi * j / 4), -0.7 + e * 1.5 * math.sin(math.pi * j / 4), y + 2.5 - 0.5 * e * e); m = math.pi * (i + 0.5) / 4; C.face('sheet', [q(i, 0), q(i, 1), q(i + 1, 1)], 0xf0c39a if i % 2 else WHITE, (math.cos(m) * 0.4, math.sin(m) * 0.4, 1))
for u0_, u1_, v0_, v1_ in ((-2.95, 2.95, 1.12, 1.12), (-2.95, -2.95, -1.12, 1.12), (2.95, 2.95, -1.12, 1.12)): [t.bar('metal', (u0_, v0_, y + h), (u1_, v1_, y + h), 0.035, 0.035, 0xd9d7d2, skip='az') for h in (0.5, 1.0)]
[t.bar('metal', (u, v, y), (u, v, y + 1.0), 0.035, 0.035, 0xd9d7d2, skip='az') for u, v in ((-2.95, 1.12), (0, 1.12), (2.95, 1.12), (-2.95, -1.12), (2.95, -1.12))]; [t.bar('metal', (3.1 + s, -0.6, y - 2.55 - 0.1), (3.1 + s, -0.6, y + 0.9), 0.04, 0.04, 0xd8a23c, skip='az') for s in (0, 0.42)]; [t.bar('metal', (3.1, -0.6, y - 2.3 + i * 0.34), (3.52, -0.6, y - 2.3 + i * 0.34), 0.03, 0.03, 0xd8a23c, skip='az') for i in range(8)]
hold(0.5); C.box('paint', -2.6, 2.6, 1.16, 1.2, y + 0.14, y + 0.92, 0x4d3f70, ''); L.word(C, 0, 1.21, y + 0.3, 'ILTA ENNEN KISOJA', 0.44, 0xffd0a0, 'lamp', 'slant', True); hold(1.0); L.halo(C, 0, 1.23, y + 0.52, 3.6, 0.8, AMBER, 0.06); [L.pool(*L.xz(C, u, 3.4), 2.8, c, 0.1, oval=1.2, deg=N) for u, c in ((-2, PINK), (2, CYAN))]      # ("the evening before the races")

# ---- the small drift track before it: boards on the gravel, kerbs of tape, matchbox cones, three cars a hand long and one left on its roof
T = L.T(*P(0.6, 10.6), N - 8); t = T.small(); f = lambda u, v, e=0.05: (u, v, L.gy(T, u, v) + e); hold(0.6)
for i in range(4):
    for j in range(3): u, v = -2.44 + i * 1.22, -1.83 + j * 1.22; T.face('boards', [f(u, v), f(u + 1.21, v), f(u + 1.21, v + 1.21), f(u, v + 1.21)], dim(0xcdb9a6, 0.9 + 0.14 * R.random()), (0, 0, 1))
for a, c, o in (((-2.44, -1.83), (2.44, -1.83), (0, -1, 0)), ((-2.44, 1.83), (2.44, 1.83), (0, 1, 0)), ((-2.44, -1.83), (-2.44, 1.83), (-1, 0, 0)), ((2.44, -1.83), (2.44, 1.83), (1, 0, 0))): T.face('wood', [f(*a, -0.08), f(*c, -0.08), f(*c), f(*a)], 0xa98d70, o)
loop = [(1.75 * math.cos(q) * (1 + 0.12 * math.sin(2 * q)), 1.2 * math.sin(q) + 0.28 * math.sin(2 * q + 0.5)) for q in (2 * math.pi * i / 28 for i in range(28))]; hold(0.4)
for k0, cc in ((1.0, (0xf0899c, 0xf6efe4)), (0.52, (0x7fc4c8, 0xf6efe4))):
    for i, (a, b) in enumerate(zip(loop, loop[1:] + loop[:1])): q = lambda p, e: f(p[0] * (k0 + e), p[1] * (k0 + e), 0.06); T.small().face('paint', [q(a, 0), q(b, 0), q(b, 0.045), q(a, 0.045)], cc[i % 2], (0, 0, 1))
for u, v, a, c, roof in ((1.44, 0.62, 140, 0xf0f0ec, 0), (0.75, 0.98, 175, 0xc0486a, 0), (-1.25, -0.55, -30, 0x4f86a8, 0), (-0.2, -1.35, 60, 0xe9b44a, 1)):
    k = T.turn((u, v), a).small(); h = f(u, v)[2] + 0.015; z = (lambda e: h + 0.115 - e) if roof else (lambda e: h + e); k.box('paint', -0.2, 0.2, -0.085, 0.085, *sorted((z(0.015), z(0.065))), c, ''); k.box('paint', -0.11, 0.08, -0.07, 0.07, *sorted((z(0.065), z(0.11))), 0x2c3142, ''); k.box('paint', -0.2, -0.17, -0.09, 0.09, *sorted((z(0.09), z(0.1))), 0x2c2a3a, ''); [k.box('paint', e - 0.03, e + 0.03, *sorted((o * 0.07, o * 0.095)), *sorted((z(-0.01), z(0.05))), 0x1f2026, '') for e in (-0.13, 0.13) for o in (-1, 1)]
for i in range(0, 28, 7): u, v = loop[i][0] * 1.16, loop[i][1] * 1.16; t.lathe('paint', u, v, [(0.045, f(u, v)[2]), (0.0, f(u, v)[2] + 0.1)], 0xf08a4c, 6, cap=False)
L.pallets(*L.xz(T, 0.2, -2.9), N - 8, 3, cushion=0x8f86b8); q = L.T(*L.xz(T, 0.2, -2.9), N + 10).small(); h = M.ground(*L.xz(T, 0.2, -2.9)) + 0.55; q.box('paint', -0.09, 0.09, -0.05, 0.05, h, h + 0.05, 0x2c2a3a, ''); [q.bar('metal', (e, 0, h + 0.05), (e, 0, h + 0.09), 0.015, 0.015, STEEL, skip='az') for e in (-0.05, 0.05)]; q.bar('metal', (0.07, -0.03, h + 0.05), (0.13, -0.2, h + 0.3), 0.006, 0.006, STEEL, skip='az'); hold(1.0)      # (whoever drove has laid down the handset)

# ---- pancakes, tables, a fire; the row of blue cabins every event here has
L.trailer(*P(-8.6, 15.0), N + 10, 'LETUT', 0xf3cdb8, 0xf6efe4, PINK); L.picnic(*P(-11.6, 10.6), D + 20); L.picnic(*P(-7.0, 10.2), D - 8); L.barrel(*P(-4.6, 13.2)); L.rubbish(*P(-5.6, 15.2)); L.chair(*P(-3.6, 12.0), D + 200, 0xe0a860); L.chair(*P(-5.6, 11.9), D + 150, 0x5f9ea8)
for i in range(4):
    T = L.T(*P(20.6 + 0.1 * i, 13.6 + 1.22 * i), W + R.uniform(-3, 3)); t = T.small(); lo, y = L.foot(T, -0.55, 0.55, -0.55, 0.55); hold(0.55); T.box('paint', -0.54, 0.54, -0.54, 0.54, lo - 0.05, y + 2.0, 0x4f7fc0, ''); T.box('paint', -0.57, 0.57, -0.57, 0.57, y + 2.0, y + 2.12, 0xe8ecee, ''); t.box('paint', -0.4, 0.4, 0.54, 0.56, y + 0.14, y + 1.92, 0x6a95cc, 'n'); t.box('metal', 0.26, 0.34, 0.56, 0.6, y + 0.98, y + 1.06, (0xd8453f if i == 1 else 0x6fae7c), 'n'); t.box('paint', -0.3, 0.3, 0.56, 0.565, y + 1.66, y + 1.8, 0x33343b, 'n'); t.lathe('paint', -0.35, -0.42, [(0.05, y + 2.12), (0.05, y + 2.45)], 0x33343b, 6); hold(1.0); L.solid(T, -0.55, 0.55, -0.55, 0.55, y + 2.1)

# ---- the one that broke down, on its trailer behind the van that fetched it, by the avenue
a = -105.0; x, z = 2328.0, 256.5; h = L.flatbed(x, z, a); d = (math.cos(math.radians(a)), math.sin(math.radians(a))); L.car(x + 0.1 * d[0], z + 0.1 * d[1], 165, 'escort2 #c4c8ca', lift=h); L.car(x + 6.6 * d[0], z + 6.6 * d[1], 165, 'hiace #8a1f1c')

# ---- log torches down the avenue the parade came by and at the castle's own path: a birch log on its end, sawn crosswise, burning from within
def log(x, z):
    T = L.T(x, z, R.uniform(0, 90)); y = L.gy(T); t = T.small(); r, h = 0.17, R.uniform(0.62, 0.78); n = 9; q = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]; hold(0.4)
    for i, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
        o = (a[0] + b[0], a[1] + b[1], 0); T.face('paint', [(*a, y - 0.05), (*b, y - 0.05), (*b, y + h), (*a, y + h)], lambda u, v, e: 0xe9e2d4 if e < y + 0.3 else 0x9a7a62, o); e = y + 0.1 + 0.4 * R.random(); k = lambda p: (p[0] * 1.02, p[1] * 1.02)
        if i % 2: t.face('paint', [(*k(a), e), (*k(b), e), (*k(b), e + 0.035), (*k(a), e + 0.03)], 0x4a4048, o)
    T.lathe('wood', 0, 0, [(r, y + h), (0.0, y + h - 0.01)], 0x5a4038, n, cap=False); hold(0.15); [t.lathe('lamp', 0.05 * math.cos(i * 2.2) * (i > 0), 0.05 * math.sin(i * 2.2) * (i > 0), [(0.075 - 0.01 * i, y + h - 0.02), (0.06 - 0.01 * i, y + h + 0.12), (0.0, y + h + 0.42 - 0.08 * i)], (0xffb24d, 0xff8a3c, 0xffe09a)[i], 5, cap=False) for i in range(3)]
    [t.bar('lamp', (0.158 * math.cos(a), 0.158 * math.sin(a), y + h * 0.5), (0.158 * math.cos(a), 0.158 * math.sin(a), y + h), 0.024, 0.024, 0xff9a48, skip='az') for a in (0.35, 1.92, 3.49, 5.06)]; hold(1.0); L.S.post(x, z, 0.2, y + h); L.pool(x, z, 1.7, 0xff9a4a, 0.2, 12)
way = lambda t, o: (2318.3 + 0.326 * t - 0.945 * o, 248.4 + 0.945 * t + 0.326 * o)      # (t metres down the avenue from the yard, o to its west side)
for t, o in ((30, -4.2), (30, 4.2), (39, -4.2), (39, 4.2), (48, -4.2), (48, 4.2), (57, -4.2), (57, 4.2)): log(*way(t, o))
log(2302.6, 221.8); log(2308.9, 226.6)

# ---- light from post to post, marks where someone could not leave it, flags down the avenue
C1, C2 = L.xz(C, -3.0, 1.0), L.xz(C, 3.0, 1.0); up = lambda q, h: (*q, h)
for a, b, s in ((up(lamps[0], 4.4), up(C2, 4.6), 1.3), (up(lamps[1], 4.4), up(C1, 4.6), 1.3), (up(lamps[2], 4.4), up(L.xz(G, w0 + 0.1, 3.25), 3.0), 0.5)): L.lights([a, b], sag=s, posts=False, step=0.8, glow=0)
def scour(c, r, w, k, n=26):                                        # (the pale ring a sliding car scrapes in gravel, gone at both its edges)
    for i in range(n):
        for e0, e1, k0, k1 in ((-1, 0, 0, 1), (0, 1, 1, 0)):
            q = lambda j, e, m: (lambda a: ((x := c[0] + (r + e * w * (1 + 0.25 * math.sin(3 * a + r))) * math.cos(a)), (z := c[1] + (r + e * w * (1 + 0.25 * math.sin(3 * a + r))) * math.sin(a)), tuple(v * k * m * (0.75 + 0.25 * math.sin(2 * a + 1)) for v in (1.0, 0.9, 0.82))))(2 * math.pi * j / n); Q = [q(i, e0, k0), q(i + 1, e0, k0), q(i + 1, e1, k1), q(i, e1, k1)]
            L.raw('glow', [(*L.S.uv(p[:2]), M.ground(*p[:2]) + 0.022) for p in Q], [p[2] for p in Q])
scour(P(-2.0, 0.6), 5.0, 1.5, 0.032); scour(P(8.4, 2.2), 4.0, 1.2, 0.025)
L.donut(*P(-2.0, 0.6), 4.3, 2.1, 0.4, dark=0.66, drift=0.7); L.donut(*P(8.4, 2.2), 3.4, 1.3, 2.0, dark=0.72); L.burn((2318.0, 233.6), P(-7.2, -2.2), 1.2, dark=0.66); L.burn(P(10, -1.8), P(1.5, -3.6), -0.9, dark=0.7)
for x, z, c, w in ((2329.6, 266.4, (PINK, WHITE, CYAN), 0.5), (2334.2, 279.4, (AMBER, WHITE, VIOLET), 0.5), (2314.2, 249.4, (CYAN, WHITE, PINK), 0.4)): L.flags(x, z, 6.5, c, w)
L.cones([P(-2.0, 0.4), P(8.3, 2.0), (2323.2, 240.9), (2324.2, 229.0)])
L.done()
