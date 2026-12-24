"""The control tower of the Keimola motor circuit (24 Dec 2026). From 1966 to 1978 cars raced in the woods of Vantaa; the circuit went and its tower stayed, a concrete stem with
four round floors, put in order since as a work of sound under a great glass umbrella, on a square laid like a chequered flag. Its real place, a square in Keimolanmäki, is some 800 m
outside the game's map (no ground, no way there), so the whole tower stands here at its true size on the nearest open plot inside it, in Kivistö beside Keimolantie, 1.1 km away.
Round it a small meeting: six old racers of the sixties and seventies on a chalked grid under the start's cloth, a ring of rubber round the tower's foot, the timekeepers' table,
straw bales, a podium with its wreath, the pads that play a note when one steps on them, and the old lap laid in white in the paving, as it is there.
    <Blender python> tools/hel/blender/cars_keimola.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, LIME, Life, M, PINK, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, outline
from shapes import skin

L = Life('cars_keimola', (-4768.0, -6396.0)); TAU = 2 * math.pi; r = L.r
X0, Z0 = -4763.0, -6400.0; E, N = (0.98976, -0.14272), (0.14272, 0.98976); A = math.degrees(math.atan2(E[1], E[0]))          # (the tower's foot; the start straight's way, and to its right)
at = lambda s, o: (X0 + E[0] * s + N[0] * o, Z0 + E[1] * s + N[1] * o)                                             # (s metres on along the straight, o to its right; the straight's middle is o 11.2)
RED, OLD, INK = 0xb3303a, 0xe9e5da, 0x4b4560
face = lambda x, z, tx, tz: math.degrees(math.atan2(-(tx - x), tz - z)) % 360

# ---- the tower: a stem 2.9 m thick, four round floors that taper to their edge, a rail and a low drum on the topmost
T = L.T(X0, Z0, 0); F = T.small(); y = min(M.ground(X0 + a, Z0 + b) for a in (-2, 2) for b in (-2, 2)); g = L.gy(T); ST = 1.45; n = 36
ring = lambda rad, h, m=n, o=0.0: [(rad * math.cos(TAU * (i + o) / m), rad * math.sin(TAU * (i + o) / m), y + h) for i in range(m)]
FL = [(3.0, 5.9), (3.25, 8.6), (3.5, 11.3), (4.0, 14.3)]
def lit(h):                                                         # (how much of the lamps under each floor falls on the stem at a height)
    return max([math.exp(-(b - h) / 0.85) for _, b in FL if b >= h] + [0])
H = [-0.3, 1.5, 3.4, 4.4, 5.0, 5.5, 5.9]; S0 = 6.3
for _, b in FL[1:]: H += [S0, S0 + 0.6, b - 0.95, b - 0.4, b]; S0 = b + 0.42
H += [14.75, 16.05]; hold(0.8)
skin(T, 'concrete', [[(*p[:2], y + h) for h in H] for p in ring(ST, 0)], lambda i, j: mixed(dim(OLD, 0.97 + 0.03 * math.sin(i * 1.7 + j)), 0xffe2b4, 0.55 * lit((H[j] + H[j + 1]) / 2)), lambda i, j: (math.cos(TAU * (i + .5) / n), math.sin(TAU * (i + .5) / n), 0), closed=True)
for R, b in FL:                                                     # (each floor: its sloping underside, its edge, its top)
    for prof, up in (([(ST, b), (R - 0.5, b + 0.13), (R - 0.06, b + 0.24)], -1), ([(R - 0.06, b + 0.24), (R, b + 0.28), (R, b + 0.38), (R - 0.03, b + 0.41)], 0), ([(R - 0.03, b + 0.41), (ST, b + 0.46)], 1)):
        G = [[(e * math.cos(TAU * i / n), e * math.sin(TAU * i / n), y + h) for e, h in prof] for i in range(n)]; f = lambda i, j: (math.cos(TAU * (i + .5) / n) * (up == 0), math.sin(TAU * (i + .5) / n) * (up == 0), up)
        skin(T, 'concrete', G, lambda i, j: mixed(OLD, 0xffdcae, (0.6, 0.25)[j]) if up < 0 else OLD if not up else dim(OLD, 0.93), f, closed=True)
    hold(0.3); L.tube(T, [(*p[:2], y + b - 0.05) for p in ring(ST + 0.05, 0, 24)] + [(ST + 0.05, 0, y + b - 0.05)], WARM, 0.022, 3); hold(0.8)
    for i in range(24):                                             # (the lamps' light along its underside)
        P = lambda e, h, i: (*T.P(e * math.cos(TAU * i / 24), e * math.sin(TAU * i / 24)), y + h); w = [tuple(c * k for c in (0.42, 0.24, 0.1)) for k in (1, 0.18)]
        L.raw('glow', [P(ST, b - 0.01, i), P(ST, b - 0.01, i + 1), P(R - 0.5, b + 0.12, i + 1), P(R - 0.5, b + 0.12, i)], [w[0], w[0], w[1], w[1]], out=(0, 0, -1))
R, b = FL[3]
for h in (0.95, 1.2, 1.42): T.tube('metal', [(*p[:2], y + b + h) for p in ring(R - 0.14, 0, 28)] + [(R - 0.14, 0, y + b + h)], 0.022 if h < 1.4 else 0.032, STEEL, 4)
for p in ring(R - 0.14, 0, 28): F.bar('metal', (*p[:2], y + b + 0.4), (*p[:2], y + b + 1.42), 0.03, 0.03, STEEL, 'az')
T.lathe('concrete', 0, 0, [(2.0, y + 14.72), (2.0, y + 15.45), (1.9, y + 15.55)], OLD, 24)

# ---- the glass umbrella over it: a net of steel in triangles, clear green glass on it that one sees the sky through, so it is only light, strongest over the drum
RG = [(1.25, 15.75, 0.0), (2.9, 16.35, 0.5), (4.9, 16.95, 0.0), (7.0, 17.45, 0.5), (9.0, 17.85, 0.0)]; m = 18; hold(0.9)
V = [ring(R, h, m, o) for R, h, o in RG]; bar = lambda p, q, e: T.bar('metal', p, q, e, e, 0x7d878f, 'az')
mint = lambda k: tuple(c * k for c in (0.055, 0.2, 0.16)); shine = (1.1, 0.75, 0.42, 0.25, 0.36)
for k, (P, o) in enumerate(zip(V, (q[2] for q in RG))):
    for i in range(m): bar(P[i], P[(i + 1) % m], 0.1 if k in (0, 4) else 0.075)
    if k == 4: break
    Q = V[k + 1]; s = 0 if o == 0 else 1                            # (each knot holds two of the next ring's)
    for i in range(m):
        a, b1, b0 = P[i], Q[(i + s) % m], Q[(i - 1 + s) % m]; c = P[(i + 1) % m]; bar(a, b1, 0.075); bar(a, b0, 0.075)
        for t, w in (((a, b0, b1), (k, k + 1, k + 1)), ((a, b1, c), (k, k + 1, k))):
            for u in (1, -1): L.raw('glow', [(*T.P(*q[:2]), q[2] + 0.04) for q in t], [mint(shine[e] * (0.8 + 0.4 * ((i * 5 + k * 3 + len(set(w)) * (w[1] == k)) % 7) / 7)) for e in w], out=(0, 0, u))
for i in range(9): t = TAU * i / 9; T.bar('metal', (1.7 * math.cos(t), 1.7 * math.sin(t), y + 15.5), (V[1][2 * i][0] * 0.98, V[1][2 * i][1] * 0.98, y + 16.33), 0.06, 0.06, 0x8d979e, 'az')
hold(1.0); L.tube(T, [(*p[:2], p[2] + 0.08) for p in V[4]] + [(*V[4][0][:2], V[4][0][2] + 0.08)], 0x9af0dc, 0.03, 4)

# ---- the stem's foot: the brown door and its lamp, worn paint of an old advertisement all the way round (its words are ours), horns that still look out over the lap
hold(0.7); D = L.T(X0, Z0, 25); D.box('metal', -0.5, 0.5, 1.25, 1.44, g, g + 2.12, 0x6b4a3c, 'b'); D.box('metal', -0.42, 0.42, 1.4, 1.47, g + 0.05, g + 2.04, 0x7d5847, 'bn'); D.small().box('metal', 0.28, 0.33, 1.47, 1.53, g + 1.0, g + 1.14, STEEL); D.box('concrete', -0.7, 0.7, 1.3, 2.0, g - 0.1, g + 0.1, 0xcfcbc2)
hold(0.3); D.small().box('lamp', -0.2, 0.2, 1.42, 1.52, g + 2.25, g + 2.36, WARM, '', True); L.pool(*L.xz(D, 0, 2.6), 1.9, WARM, 0.3)
hold(0.7); w = 40; h = [3.45 + 0.2 * i for i in range(10)]; hole = lambda i, j: math.sin(i * 0.9 + j * 1.3) + math.sin(i * 0.37 - j * 0.8 + 2) + 0.9 * (j in (0, 8)) > 1.25
skin(F, 'paint', [[(1.458 * math.cos(TAU * i / w), 1.458 * math.sin(TAU * i / w), y + e) for e in h] for i in range(w)], lambda i, j: None if hole(i, j) else mixed(0xf2efe8, (0xb9c3cc, 0xd8cfc0, 0xe6ddd8)[(i * 7 + j * 3) % 3], 0.35 + 0.3 * math.sin(i * 2.1 + j)), lambda i, j: (math.cos(TAU * (i + .5) / w), math.sin(TAU * (i + .5) / w), 0), closed=True)
def wrap(text, y0, h, col, t0, rad=1.462):                          # (a word bent round the stem, its middle at the angle t0)
    for P, _ in outline(text, h, 'sans')[0]:
        q = [t0 - p[0] / rad for p in P]; m = sum(q) / len(q); F.face('paint', [((rad + 0.022) * math.cos(t), (rad + 0.022) * math.sin(t), y0 + p[1]) for t, p in zip(q, P)], col, (math.cos(m), math.sin(m), 0))
for i in range(2): wrap('MOOTTORIRATA', y + 4.32, 0.42, 0x6f7a8a, math.radians(115 + 180 * i)); wrap('KEIMOLA', y + 3.72, 0.38, 0xa8606a, math.radians(115 + 180 * i))
for a in (70, 100, 205, 235):                                       # (the old horns under the second floor's edge)
    t = math.radians(a); c = lambda e, w, h: (e * math.cos(t) - w * math.sin(t), e * math.sin(t) + w * math.cos(t), y + 9.35 + h); hold(0.7)
    G = [[c(3.0 + e, q * math.cos(TAU * i / 12), q * 0.8 * math.sin(TAU * i / 12)) for e, q in ((-0.32, 0.05), (0.0, 0.08), (0.2, 0.15), (0.32, 0.27))] for i in range(12)]
    for s in (1, -1): skin(F, 'metal', G, 0xd9d5c8 if s > 0 else 0x5a5a60, lambda i, j, s=s: (-math.sin(t) * math.cos(TAU * (i + .5) / 12) * s, math.cos(t) * math.cos(TAU * (i + .5) / 12) * s, math.sin(TAU * (i + .5) / 12) * s), closed=True)
    F.bar('metal', (2.95 * math.cos(t), 2.95 * math.sin(t), y + 9.0), (2.95 * math.cos(t), 2.95 * math.sin(t), y + 9.35), 0.05, 0.05, STEEL)
hold(1.0); L.post(T, 0, 0, 1.5, 17); L.pool(X0, Z0, 11.5, 0x9ce8d6, 0.09, 20)

# ---- the square: pale slabs under the glass, big chequers along the start straight, the grey strip with the old lap laid in it in white
C = 1.6; I0 = (-4767.4, -6412.6); K = 0.5                           # (I0: the lap's middle, K: its size against the one there)
LAP = [(970, 1385), (1000, 1440), (960, 1510), (870, 1540), (810, 1490), (780, 1400), (765, 1260), (740, 1150), (700, 1070), (610, 1005), (578, 945), (540, 850), (490, 730), (440, 600), (395, 505), (290, 488), (238, 530), (246, 630), (300, 700), (350, 780), (345, 850), (290, 885), (170, 868), (122, 800), (105, 700), (50, 600), (12, 510), (24, 425), (120, 370), (168, 335), (165, 250), (122, 180), (132, 104), (200, 90), (243, 135), (300, 262), (430, 480), (610, 780), (790, 1085)]
def curve(P, k=4):                                                  # (a closed line through points, eased)
    o = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for j in range(k): t = j / k; o.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return o
LAP = [((p[0] / 60 - 8.4), (p[1] / 60 - 13.5)) for p in curve(LAP)]; lap = [(I0[0] + K * a, I0[1] + K * b) for a, b in LAP]
def ground(part, pts, col, up=0.02, kit=None, uv=None):                      # (something flat on the ground, a corner on each)
    q = [(*L.S.uv(p), M.ground(*p) + up) for p in pts]; (kit or L.k).face(part, q, col, (0, 0, 1), uv=uv)
hold(0.75)
for i in range(-10, 8):
    for j in range(-13, 10):
        s, o = i * C + 0.8, j * C + 0.8; p = at(s, o); e = math.hypot(s, o); u, v = p[0] - I0[0], p[1] - I0[1]; strip = abs(u + 0.42 * v * 0.2) < 5.3 and abs(v) < 7.4; band = 8 < o < 14.4 and -9.6 < s < 6.4
        if not (e < 9.9 or strip or band) or max(M.ground(p[0] + a, p[1] + b) for a in (-1, 1) for b in (-1, 1)) > 54.72: continue
        dark = band and ((i // 2) + (j - 5) // 2) % 2 == 0; c = 0x77738a if dark else 0xb6b2bb if strip and e > 9.9 else 0xeae7df
        if not band and not strip and (i * 7 + j * 13) % 17 == 0 and e > 5: c = 0xa7a3b0
        q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; ground('pavers', [at(a * C, b * C) for a, b in q], dim(c, 0.97 + 0.05 * ((i * 5 + j * 3) % 7) / 7), 0.008, uv=[(a * 0.6 + 60, b * 0.6 + 60) for a, b in q])      # (slabs of 53 by 27 cm along the straight)
hold(0.9)
for a, b, c in zip(lap, lap[1:] + lap[:1], lap[2:] + lap[:2]):
    nor = lambda p, q: (lambda x, z, l: (-z / l * 0.09, x / l * 0.09))(q[0] - p[0], q[1] - p[1], math.hypot(q[0] - p[0], q[1] - p[1]) or 1); w0, w1 = nor(a, b), nor(b, c); ground('paint', [(a[0] - w0[0], a[1] - w0[1]), (b[0] - w1[0], b[1] - w1[1]), (b[0] + w1[0], b[1] + w1[1]), (a[0] + w0[0], a[1] + w0[1])], 0xfaf6ec, 0.016, L.f)
# the pads: dark and round, some still alight from the last foot on them
for i in range(21):
    a = math.radians(98 + 10.5 * (i % 7) + 4 * (i // 7)); q = 5.4 + 1.9 * (i // 7) + 0.5 * math.sin(i * 2.4); x, z = X0 + q * math.cos(a), Z0 + q * math.sin(a); on = i in (3, 9, 12, 18); c = (PINK, CYAN, AMBER, VIOLET)[i % 4]
    hold(0.6); disc = lambda e: [(x + e * math.cos(TAU * k / 14), z + e * math.sin(TAU * k / 14)) for k in range(14)]; ground('metal', disc(0.27), 0x4c4a58, 0.013, L.f)
    if on: hold(0.2); [L.f.face('lamp', [(*L.S.uv(p), M.ground(*p) + 0.016) for p in (disc(0.27)[k], disc(0.27)[(k + 1) % 14], disc(0.21)[(k + 1) % 14], disc(0.21)[k])], mixed(c, 0xffffff, 0.2), (0, 0, 1), True) for k in range(14)]; L.pool(x, z, 1.0, c, 0.45, 10)

# ---- a kerb of red and white round the foot, where everybody cuts in; the rubber of those who went round and round
hold(0.75)
for i in range(20):
    a0, a1 = (math.radians(20 + 8.5 * (i + e)) for e in (0, 1)); q = lambda e, a, h: (e * math.cos(a), e * math.sin(a), L.gy(T, e * math.cos(a), e * math.sin(a)) + h); c = 0xc4414a if i % 2 else 0xf2eee4
    T.face('paint', [q(4.75, a0, 0.012), q(4.75, a1, 0.012), q(4.25, a1, 0.075), q(4.25, a0, 0.075)], c, (0, 0, 1)); T.face('paint', [q(4.25, a0, 0.075), q(4.25, a1, 0.075), q(4.1, a1, 0.0), q(4.1, a0, 0.0)], dim(c, 0.8), (-math.cos(a0), -math.sin(a0), 0.5))
hold(1.0); L.donut(X0, Z0, 5.9, 1.9, 0.6, dark=0.5, drift=0.35); L.donut(X0 + 0.5, Z0 + 0.4, 7.1, 1.25, 3.6, dark=0.55, drift=0.7)
L.burn(at(-10.2, 14.5), at(-2.5, 11.4), 0.5, 1.4, 0.45); L.burn(at(-9.6, 11.3), at(-1.0, 10.0), -0.3, 1.4, 0.6)

# ---- the grid: six in two files behind the line, a chalked place for each and its number on a stand
GRID = ['escort2 #e0b01c', 'amazon #9fb6c4', 'saab96 #b52d0c', 'datsun100a #d8a13a', 'escort2 #eeeeea', 'lada #6f93ad']
for i, c in enumerate(GRID):
    s, o = -12.4 - 3.0 * i, (14.5, 17.4)[i % 2]; p = at(s, o); L.car(*p, face(0, 0, *E) + (0.6, -0.8, 1.1, 0.4, -1.2, 0.7)[i], c); hold(0.8)
    for a, b, e, f in ((s + 2.35, s + 2.47, o - 1.1, o + 1.1), (s + 1.3, s + 2.35, o - 1.1, o - 0.98), (s + 1.3, s + 2.35, o + 0.98, o + 1.1)): ground('paint', [at(a, e), at(b, e), at(b, f), at(a, f)], 0xf6f1e6, 0.02, L.f)
    q = at(s + 1.9, o + (1.55 if i % 2 else -1.55)); t = L.T(*q, A + 98 - 16 * (i % 2)); f = t.small(); e = L.gy(t); hold(0.7); f.bar('metal', (0, -0.02, e), (0, -0.02, e + 0.62), 0.03, 0.03, STEEL, 'az'); f.lathe('concrete', 0, 0, [(0.15, e), (0.13, e + 0.06), (0.0, e + 0.07)], 0xaaa69e, 8, False)
    for k in (1, -1): f.face('paint', [(-0.17, 0.004 * k, e + 0.42), (0.17, 0.004 * k, e + 0.42), (0.17, 0.004 * k, e + 0.82), (-0.17, 0.004 * k, e + 0.82)], 0xf6f1e6, (0, k, 0)); L.word(f, 0, 0.012 * k, e + 0.49, str(i + 1), 0.27, INK, font='slant', keep=0.6, back=k < 0); hold(0.7)
hold(0.8)
for i in range(24):                                                 # (the line itself: two rows of chequers in chalk and violet)
    for j in (0, 1): ground('paint', [at(-9.9 + 0.5 * j, 8.0 + 0.5 * i), at(-9.4 + 0.5 * j, 8.0 + 0.5 * i), at(-9.4 + 0.5 * j, 8.5 + 0.5 * i), at(-9.9 + 0.5 * j, 8.5 + 0.5 * i)], 0xf6f1e6 if (i + j) % 2 else 0x8a80a6, 0.018, L.f)

# ---- the start's cloth between two striped masts, chequers at both its ends, bulbs along its head
a, b = at(-9.65, 7.2), at(-9.65, 20.0); B = L.T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, A + 90); q = max(M.ground(*a), M.ground(*b)); W = 12.8; hold(0.7)
low = lambda u: q + 4.55 - 0.3 * (1 - (2 * u / W) ** 2); wav = lambda u: 0.07 * math.sin(u * 1.1); sq = 0.3
for i in range(round(W / sq)):
    u0, u1 = -W / 2 + i * sq, -W / 2 + i * sq + sq; far = min(abs(u0), abs(u1)) > W / 2 - 2.35
    for s in (1, -1):
        P = lambda j0, j1: [(u0, wav(u0) + 0.005 * s, low(u0) + j0 * sq), (u1, wav(u1) + 0.005 * s, low(u1) + j0 * sq), (u1, wav(u1) + 0.005 * s, low(u1) + j1 * sq), (u0, wav(u0) + 0.005 * s, low(u0) + j1 * sq)]
        for j in range(4) if far else (0,): B.face('sheet', P(j, j + 1 if far else 4), (0xf6f1e6 if not far or (i + j) % 2 else 0x3d3a4c), (0, s, 0))
G, _ = outline('KEIMOLA 1966', 0.66, 'slant'); hold(0.5)
for s in (1, -1):
    for P, _ in G: B.small().face('paint', [(p[0] * s, wav(p[0] * s) + 0.03 * s, low(p[0] * s) + 0.27 + p[1]) for p in P], 0xb23a52, (0, s, 0))
hold(0.8)
for p in (a, b):
    u, v = L.S.uv(p); e = M.ground(*p); L.k.lathe('metal', u, v, [(0.2, e - 0.1), (0.2, e + 0.16), (0.07, e + 0.18)], 0xaaa69e, 8, False); L.S.post(*p, 0.16, e + 6)
    for i in range(8): L.k.lathe('metal', u, v, [(0.062, e + 0.75 * i), (0.062, e + 0.75 * i + 0.75)], 0xc4414a if i % 2 else 0xf2eee4, 8, i == 7)
hold(1.0); L.lights([a, b], 6.0, 0.3, False, 0.5, (WARM,), 0.2)

# ---- the board by the way in: who stands where on the grid, over it the lap in neon
p = at(-15.6, 5.4); G = L.T(*p, face(*p, *at(-27, 12.5))); F = G.small(); e = L.gy(G); hold(0.7); w = 1.75
for s in (-1, 1): G.box('metal', s * 1.5 - 0.05, s * 1.5 + 0.05, -0.17, -0.07, e - 0.3, e + 4.5, 0x5a5b64); G.box('concrete', s * 1.5 - 0.25, s * 1.5 + 0.25, -0.5, 0.2, e - 0.2, e + 0.14, 0xb5b0a7)
G.box('wood', -w - 0.08, w + 0.08, -0.06, 0.02, e + 0.62, e + 2.86, 0xc9a877, ''); G.box('paint', -w, w, 0.0, 0.035, e + 0.7, e + 2.78, 0x34424a, 'bn'); hold(0.4)
L.word(F, 0, 0.045, e + 2.42, 'LÄHTÖRUUDUKKO', 0.24, 0xf6f1e6, keep=0.4); hold(0.6)
for i, (c, t) in enumerate(((0xe0b01c, '1.21,4'), (0x9fb6c4, '1.22,0'), (0xc4482c, '1.22,3'), (0xd8a13a, '1.23,1'), (0xeeeeea, '1.23,8'), (0x6f93ad, '1.25,2'))):
    u, v = (-0.85, 0.85)[i % 2], e + 1.95 - 0.51 * (i // 2) - 0.14 * (i % 2); L.word(F, u - 0.64, 0.045, v, str(i + 1), 0.26, 0xf3c969, font='slant'); L.word(F, u + 0.4, 0.045, v + 0.02, t, 0.19, 0xe6e4da, font='slim'); hold(0.7)
    S = [(-0.3, 0.05), (-0.29, 0.13), (-0.17, 0.15), (-0.1, 0.24), (0.08, 0.24), (0.16, 0.15), (0.29, 0.12), (0.3, 0.05)]; F.face('paint', [(u - 0.2 + a, 0.045, v + b) for a, b in S], c, (0, 1, 0))
    for s in (-0.18, 0.18): F.face('paint', [(u - 0.2 + s + 0.06 * math.cos(TAU * k / 8), 0.05, v + 0.05 + 0.06 * math.sin(TAU * k / 8)) for k in range(8)], 0x1f2228, (0, 1, 0))
c = 0.118; L.tube(G, [(b * -c, 0.05, e + 3.92 - a * c) for a, b in LAP + LAP[:1]], PINK, 0.032, 5); L.halo(G, 0, 0.0, e + 3.9, 2.2, 1.3, PINK, 0.16)
for h in (3.35, 4.45): G.bar('metal', (-1.5, -0.12, e + h), (1.5, -0.12, e + h), 0.05, 0.05, 0x5a5b64)
hold(1.0); L.solid(G, -w, w, -0.5, 0.2, e + 3); L.pool(*L.xz(G, 0, 1.6), 2.6, PINK, 0.3)

# ---- red lamps with two heads, as they stand round the tower there
def lamp(x, z, deg, k=0.2):
    t = L.T(x, z, deg); e = L.gy(t); hold(0.85); t.lathe('metal', 0, 0, [(0.15, e - 0.2), (0.15, e + 2.7), (0.085, e + 2.8), (0.075, e + 7.9), (0.0, e + 7.93)], 0xc22b34, 10); L.post(t, 0, 0, 0.2, 7)
    for s, h, l in ((1, 7.5, 1.25), (-1, 6.5, 0.95)):
        t.bar('metal', (0, 0, e + h - 0.12), (s * l * 0.6, 0, e + h), 0.05, 0.05, 0xc22b34, 'az'); G = [[(s * l + 0.42 * math.cos(q) * math.cos(TAU * i / 10), 0.25 * math.cos(q) * math.sin(TAU * i / 10), e + h + (0.17 if q > 0 else 0.1) * math.sin(q)) for q in (-0.5, 0.0, 0.5, 1.0, 1.57)] for i in range(10)]
        skin(t, 'metal', G, 0xc22b34, lambda i, j: (math.cos(TAU * (i + .5) / 10), math.sin(TAU * (i + .5) / 10), (-0.3, 0.3, 0.8, 1.5)[j]), closed=True); hold(0.2); t.face('lamp', [(s * l + 0.36 * math.cos(TAU * i / 10), 0.21 * math.sin(TAU * i / 10), e + h - 0.05) for i in range(10)], WARM, (0, 0, -1), True); hold(0.85); L.pool(*L.xz(t, s * l, 0), 3.6, WARM, k)
    hold(1.0)
lamp(-4775.0, -6402.6, 100); lamp(-4754.9, -6410.2, 45); lamp(*at(5.9, 17.2), -10, 0.11)

# ---- straw bales: a row to stop those who come round too wide, seats and a shelter by the straight
def bale(x, z, deg, h=0.0, solid=True, l=1.0):
    t = L.T(x, z, deg); e = min(L.foot(t, -l / 2, l / 2, -0.25, 0.25)) + h; hold(0.75); c = dim(0xdcb868, r.uniform(0.92, 1.08)); S = [(-0.25, 0.05), (-0.25, 0.37), (-0.2, 0.43), (0.2, 0.43), (0.25, 0.37), (0.25, 0.05), (0.2, 0.0), (-0.2, 0.0)]
    for (v0, y0), (v1, y1) in zip(S, S[1:]): t.face('straw', [(-l / 2, v0, e + y0), (l / 2, v0, e + y0), (l / 2, v1, e + y1), (-l / 2, v1, e + y1)], c, (0, y0 - y1, v1 - v0))
    for s in (-1, 1): t.face('straw', [(s * l / 2, v, e + q) for v, q in S], dim(c, 1.06), (s, 0, 0)); t.small().tube('paint', [(s * l * 0.22, v * 1.02, e + 0.215 + (q - 0.215) * 1.03) for v, q in S[:6]], 0.008, 0x8c5a6e, 3)
    hold(1.0)
    if solid: L.solid(t, -l / 2, l / 2, -0.25, 0.25, e + 0.43)
    return e + 0.43
for i in range(8): a = math.radians(-78 + 5.8 * i); x, z = X0 + 10.9 * math.cos(a), Z0 + 10.9 * math.sin(a); bale(x, z, math.degrees(a) + 90 + r.uniform(-4, 4)); i in (1, 2, 3, 5, 6) and bale(X0 + 10.9 * math.cos(a + 0.05), Z0 + 10.9 * math.sin(a + 0.05), math.degrees(a) + 93, 0.43, False)
for i in range(6): bale(*at(-5.6 + 1.06 * i, 15.4 + 0.05 * math.sin(i * 2)), A + r.uniform(-2, 2))
for i in (1, 2, 4): bale(*at(-5.1 + 1.06 * i, 15.42), A + r.uniform(-3, 3), 0.43, False)

t = L.T(*at(-6.35, 15.5), A + 200); f = t.small(); e = L.gy(t); hold(0.75); f.bar('wood', (0, 0, e + 0.2), (0.14, 0, e + 1.75), 0.028, 0.028, WOOD); d = lambda i, j: (0.142 + 0.155 * i, 0.05 * math.sin(i * 1.3 + 0.4 * j), e + 1.72 - 0.15 * j - 0.035 * i - 0.012 * i * i)
for i in range(5):                                                  # (the flag that ended it all, stuck in the straw)
    for j in range(4): f.face('sheet', [d(i, j), d(i + 1, j), d(i + 1, j + 1), d(i, j + 1)], 0xf6f1e6 if (i + j) % 2 else 0x3d3a4c, (0, 1, 0))
hold(1.0)

# ---- the timekeepers' table under its parasol: watches, a flask, a helmet somebody took off, the board they hold out
p = at(-6.8, 18.0); t = L.T(*p, A + 180); F = t.small(); e = L.gy(t); hold(0.7); t.box('wood', -0.95, 0.95, -0.36, 0.36, e + 0.71, e + 0.75, 0xc9a877, ''); t.box('sheet', -0.97, 0.97, 0.36, 0.375, e + 0.2, e + 0.755, 0xf1e6cf, 'n')
for a in (-0.85, 0.85): [t.bar('metal', (a, b, e), (a * 0.9, -b * 0.4, e + 0.71), 0.035, 0.035, STEEL, 'az') for b in (-0.3, 0.3)]
L.word(F, 0, 0.385, e + 0.38, 'AJANOTTO', 0.23, 0xb23a52); L.solid(t, -0.95, 0.95, -0.36, 0.36, e + 0.75); hold(0.8)
for u in (-0.55, -0.3): F.lathe('metal', u, 0.05, [(0.06, e + 0.75), (0.065, e + 0.77), (0.055, e + 0.785)], 0xd9c27a, 12); F.face('milk', [(u + 0.047 * math.cos(TAU * i / 10), 0.05 + 0.047 * math.sin(TAU * i / 10), e + 0.787) for i in range(10)], 0xfbf7ea, (0, 0, 1)); F.bar('paint', (u, 0.05, e + 0.79), (u + 0.03, 0.08, e + 0.79), 0.006, 0.004, 0x8a2030)
F.box('paint', -0.12, 0.12, -0.16, 0.16, e + 0.75, e + 0.762, 0x9a7a58); F.box('paint', -0.1, 0.1, -0.14, 0.13, e + 0.762, e + 0.766, 0xfbf7ea); F.lathe('metal', 0.78, -0.1, [(0.05, e + 0.75), (0.055, e + 0.77), (0.055, e + 0.98), (0.035, e + 1.01), (0.045, e + 1.02), (0.045, e + 1.08), (0.03, e + 1.09)], 0x9c4a4a, 9)
for u, v in ((0.62, 0.16), (0.3, -0.2)): F.lathe('paint', u, v, [(0.03, e + 0.75), (0.04, e + 0.83), (0.035, e + 0.83), (0.03, e + 0.8)], 0xf1e6cf, 8)
def helmet(t, u, v, e, col, band):                                  # (an open helmet of the time, its peak to +v)
    f = t.small(); G = [[(u + q * 0.13 * math.cos(TAU * i / 14), v + q * 0.15 * math.sin(TAU * i / 14), e + h) for q, h in ((0.94, 0.0), (1.0, 0.07), (0.93, 0.15), (0.68, 0.215), (0.35, 0.245), (0.0, 0.25))] for i in range(14)]; hold(0.8)
    skin(f, 'paint', G, lambda i, j: band if i in (3, 10) else 0x26272d if i in (1, 2, 3, 4, 5) and j == 0 else col, lambda i, j: (math.cos(TAU * (i + .5) / 14), math.sin(TAU * (i + .5) / 14), 0.4 + j * 0.5), closed=True); f.face('paint', [(u - 0.1, v + 0.12, e + 0.1), (u + 0.1, v + 0.12, e + 0.1), (u + 0.07, v + 0.21, e + 0.08), (u - 0.07, v + 0.21, e + 0.08)], 0x26272d, (0, 0.2, 1)); hold(1.0)
helmet(t, 0.36, 0.12, e + 0.75, 0xf2eee4, 0xb23a52); L.chair(*at(-7.3, 19.0), A + 176, 0x8a9fc0); L.chair(*at(-6.2, 19.1), A + 190, 0xc98a9a); L.parasol(*at(-6.75, 18.95), 0xb23a52, 0xf2eee4, 1.45, 2.35)
q = L.T(*at(-1.92, 14.86), A + 184); f = q.small(); e = L.gy(q); hold(0.7); P = lambda u, h: (u, -0.12 - 0.3 * h, e + 0.05 + h * 0.95); f.face('paint', [P(-0.34, 0), P(0.34, 0), P(0.34, 1), P(-0.34, 1)], 0x2f3440, (0, 1, 0.3)); f.face('paint', [P(-0.34, 1), P(0.34, 1), P(0.34, 0), P(-0.34, 0)], 0x2f3440, (0, -1, -0.3))
for h, x in ((0.55, 'P1'), (0.1, '+3')):
    for g0, _ in outline(x, 0.33, 'sans')[0]: f.face('paint', [(a, -0.105 - 0.3 * (h + b / 0.95), e + 0.05 + h * 0.95 + b) for a, b in ((c[0], c[1]) for c in g0)], 0xf3c969, (0, 1, 0.3))
hold(1.0)

# ---- the podium, just left: the wreath hangs on its first step, a bottle stands on the second
p = at(4.0, 18.6); t = L.T(*p, face(*p, X0, Z0)); F = t.small(); e = max(L.foot(t, -1.5, 1.5, -0.4, 0.4)); d = min(L.foot(t, -1.5, 1.5, -0.4, 0.4)) - 0.1; hold(0.75)
for u, h, x, c in ((0, 0.72, '1', 0xd9a83e), (-0.98, 0.46, '2', 0x8a93a3), (0.98, 0.3, '3', 0xa8683c)): t.box('wood', u - 0.48, u + 0.48, -0.4, 0.4, d, e + h, 0xf2eee4); t.box('wood', u - 0.5, u + 0.5, -0.42, 0.42, e + h, e + h + 0.05, 0xc9a877, ''); L.word(F, u - 0.2 * (h > 0.7), 0.41, e + 0.1 * (h > 0.4) + 0.06, x, min(0.42, h - 0.12), c, font='slant', keep=0.7)
hold(0.8); y1 = e + 0.55
for i in range(44):                                                 # (laurel leaves round a ring, a ribbon under it)
    a = TAU * i / 44; o = 0.05 if i % 2 else -0.04; f0 = lambda q, s: (0.2 + (0.2 + o * q) * math.cos(a + s), 0.445 + 0.02 * (q > 0.5), y1 + (0.2 + o * q) * math.sin(a + s)); F.face('paint', [f0(0, 0), f0(1.2, 0.08), f0(1.5, 0.36), f0(0.5, 0.27)], (0x4f7a52, 0x6b9560, 0x3f6a4c)[i % 3], (0, 1, 0))
for s in (-1, 1): F.face('sheet', [(0.2, 0.46, y1 - 0.19), (0.2 + s * 0.07, 0.46, y1 - 0.2), (0.2 + s * 0.14, 0.47, y1 - 0.46), (0.2 + s * 0.05, 0.47, y1 - 0.44)], 0xb23a52, (0, 1, 0))
F.lathe('glass', -1.1, 0.1, [(0.045, e + 0.51), (0.045, e + 0.7), (0.016, e + 0.78), (0.016, e + 0.84)], 0x4f7a5a, 8); hold(1.0); L.solid(t, -1.48, 1.48, -0.42, 0.42, e + 0.7)

# ---- where they sat a minute ago: a grill, seats of straw round it, music, a string of bulbs
c = at(-0.6, 18.6); L.grill(*c); L.S.post(*c, 0.35, M.ground(*c) + 0.8)
for a, w in ((200, 1), (60, 1), (120, 1)): x, z = c[0] + 1.75 * math.cos(math.radians(a)), c[1] + 1.75 * math.sin(math.radians(a)); q = bale(x, z, a + 90)
helmet(L.T(x, z, 200), 0.2, 0, q, 0x3f6f9c, 0xf3c969); L.cooler(*at(1.1, 19.4), A + 150, 0x7fb0a8); L.boombox(*at(1.1, 19.4), A + 150, M.ground(*at(1.1, 19.4)) + 0.39, 0xb08fb4)
L.lights([at(-9.65, 20.0), at(-3.2, 20.9), at(2.6, 21.0), at(5.9, 17.2)], 3.5, 0.45, (1, 2), 0.55, (WARM, PINK, CYAN), 0.08)
for s, o, k in ((-10.6, 7.0, 3), (-11.3, 7.2, 2), (-10.6, 20.6, 3), (6.9, 14.6, 3), (6.7, 15.3, 2)): L.tyres(*at(s, o), k)

# ---- those who came to watch, nose to the tower; two mopeds at the path from the playground
for a, c in ((-16, 'mustang #17402a'), (-1, 'kupla #86b596'), (14, 'w201 silver'), (29, 'saab96 #2f4a66')): t = math.radians(a); x, z = X0 + 12.7 * math.cos(t), Z0 + 12.7 * math.sin(t); L.car(x, z, face(x, z, X0, Z0) + r.uniform(-2, 2), c)
L.moped(-4774.2, -6398.9, 60, 0xc4414a); L.moped(-4774.5, -6397.7, 66, 0x7fb0a8); L.aframe(*at(-9.9, 3.4), A + 125, [('ASTU', 0.15, 0xf6f1e6), ('NUOTILLE', 0.12, 0xffb7d5), ('JA KUUNTELE', 0.075, 0xf6f1e6)])
# a child's pedal car, left on the old lap where the straight begins
i = 4 * 36 + 3; p, q = lap[i], lap[i - 3]; t = L.T(*p, face(*p, *q)); f = t.small(); e = L.gy(t); hold(0.85); o = [(-0.5, 0.1, 0.2), (-0.42, 0.17, 0.32), (-0.2, 0.2, 0.36), (0.12, 0.19, 0.33), (0.4, 0.15, 0.27), (0.52, 0.08, 0.2)]
skin(f, 'paint', [[(s * w, v, e + y0) for s, y0 in ((-0.9, 0.09), (-1, 0.17), (-0.75, h), (0.75, h), (1, 0.17), (0.9, 0.09))] for v, w, h in o], lambda i, j: 0x2a2b31 if i == 2 and j == 2 else 0xf2eee4 if j == 2 and i in (3, 4) else 0xc23a3a, lambda i, j: ((-1, -0.8, 0, 0.8, 1)[j], 0, (0, 0.5, 1, 0.5, 0)[j]))
for s in (-1, 1): f.face('paint', [(s * 0.9 * o[-(s > 0)][1] * k, o[-(s > 0)][0], e + h) for k, h in ((-1, 0.09), (1, 0.09), (1, 0.2), (-1, 0.2))], 0xc23a3a, (0, s, 0)); [L.wheel(L.T(*L.xz(t, s * 0.22, v), t.a / math.pi * 180 + 90).small(), 0, 0, e + 0.1, 0.1, 0.06, 0xf2eee4, 0) for v in (-0.3, 0.32)]
f.tube('metal', [(0.07 * math.cos(TAU * i / 8), -0.02 + 0.03 * math.sin(TAU * i / 8), e + 0.42 + 0.06 * math.sin(TAU * i / 8)) for i in range(9)], 0.008, 0x2a2b31, 4); hold(1.0)
L.done()
