"""The service station in Tammisto, Vantaa (24 Dec 2026), where a club of one Japanese make has met on the first Thursday of the month at 19 since January
2017, and where a club for turbo coupes opened its season in April 2007: coffee, a look at each other's cars, pictures for the forum. Built here: the quiet
one, on the bays behind the station: one neat row, noses out, four of them with the engine that turns instead of pumping, and that engine's own drawing in
neon on a stand, a rotor in its housing; a table with a thermos and a cake, cups on roofs, a board of old photographs, a camera left on its three legs.
    <Blender python> tools/hel/blender/cars_tammisto.py"""
import math

from tunerlife import AMBER, CYAN, DARK, Life, PINK, STEEL, WARM, WHITE, dim, hold

L = Life('cars_tammisto', (1850.0, -2468.0))
CREAM, PLUM, ROSE, SKY, MINT = 0xf7ecd9, 0x5a3f6e, 0xf0b4c8, 0x9fc4e0, 0xa9d8c8
E, N, OUT = (0.9464, -0.3230), (0.3230, 0.9464), -18.84                # (the bays' edge by the grass, its way east; the way the noses look)
P = lambda s, q: (1825.5 + E[0] * s + N[0] * q, -2465.5 + E[1] * s + N[1] * q)   # (s metres along that edge, q metres out from it)
ring = lambda r, n, a=0.0: [(r * math.cos(a + 2 * math.pi * i / n), r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


# ================================================================ the engine's own curves: true ones, a rotor that touches its housing with all three corners
def rotor(R, n=7, turn=0.0):
    """The three-cornered curve, R to a corner, round its own middle."""
    c = [(R * math.cos(turn + 2 * math.pi * k / 3), R * math.sin(turn + 2 * math.pi * k / 3)) for k in range(3)]; out = []; g = R * (1 - 2 / 7) - R / 2; h = R * math.sqrt(3) / 2; r = (h * h + g * g) / (2 * g)
    for k in range(3):
        a, b = c[k], c[(k + 1) % 3]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = math.hypot(*m); o = (m[0] / l, m[1] / l); z = (m[0] - o[0] * (r - g), m[1] - o[1] * (r - g)); t = math.asin(h / r); w = math.atan2(o[1], o[0])
        out += [(z[0] + r * math.cos(w - t + 2 * t * i / n), z[1] + r * math.sin(w - t + 2 * t * i / n)) for i in range(n)]
    return out


housing = lambda R, n=36: [(R / 7 * math.cos(3 * a) + R * math.cos(a), R / 7 * math.sin(3 * a) + R * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]


# ================================================================ the row
def cup(x, z, deg, u, w, h, col=WHITE):
    """A paper cup on a car's roof, u across it, w along it from its middle back, h over the ground."""
    T = L.T(x, z, deg); F = T.small(); g = {(a, b): L.gy(T, a, b) for a in (-0.72, 0.72) for b in (-1.25, 1.25)}; gu = (g[0.72, 1.25] + g[0.72, -1.25] - g[-0.72, 1.25] - g[-0.72, -1.25]) / 2.88; gv = (g[0.72, 1.25] + g[-0.72, 1.25] - g[0.72, -1.25] - g[-0.72, -1.25]) / 5.0
    y = sum(g.values()) / 4 + h + gu * u - gv * w; paper(F, u, -w, y, col)


def paper(F, u, v, y, col=WHITE, sleeve=0xc99a72):
    hold(0.5); F.lathe('paint', u, v, [(0.029, y), (0.0335, y + 0.04)], col, 9, cap=False); F.lathe('paint', u, v, [(0.0345, y + 0.035), (0.038, y + 0.08)], sleeve, 9, cap=False); F.lathe('paint', u, v, [(0.0375, y + 0.075), (0.041, y + 0.11), (0.043, y + 0.112), (0.041, y + 0.125), (0.034, y + 0.126)], 0xf4f0ea, 9); hold(1.0)


ROW = [(18.95, 'rx7 #5c0815'), (21.7, 'rx7 #f2b41c'), (24.45, 'rx7 #c9ccd0'), (27.2, 'rx7 #1b2a55'), (29.95, 's14 #eeeeea'), (40.45, 'supra #d4500f'), (45.85, 's14 ~2b4f8a')]
for i, (s, c) in enumerate(ROW): x, z = P(s, 2.95 + 0.07 * math.sin(i * 2.3)); L.car(x, z, OUT + 1.1 * math.sin(i * 1.9), c)
x, z = P(13.6, 3.3); L.car(x, z, OUT + 7, 'w201 black')                # (somebody who only came by)
for s, u, w, h, c in ((21.7, 0.32, 0.45, 1.165, WHITE), (24.45, -0.38, 0.35, 1.14, ROSE), (29.95, 0.36, 0.5, 1.235, WHITE), (40.45, -0.3, 0.55, 1.215, MINT)): x, z = P(s, 2.95); cup(x, z, OUT, u, w, h, c)

# ================================================================ the sign on the grass behind the row
SX, SZ = P(36.7, -0.6); T = L.T(SX, SZ, OUT + 38); K = T.small(); y = L.gy(T); R = 0.88; e = R / 7; c = y + 2.95; hold(0.7)
for s in (-1, 1): T.box('metal', s * 0.62 - 0.045, s * 0.62 + 0.045, -0.13, -0.04, y - 0.4, c + 0.3, 0x5a5566, 'b'); T.box('concrete', s * 0.62 - 0.24, s * 0.62 + 0.24, -0.36, 0.2, y - 0.25, y + 0.14, 0xaaa69e); K.bar('metal', (s * 0.62, -0.08, y + 1.9), (s * 0.62, -0.95, y), 0.05, 0.05, 0x5a5566); L.post(T, s * 0.62, 0, 0.2, 2.6)
for q in (c - 0.45, c + 0.25): K.box('metal', -0.75, 0.75, -0.1, -0.05, q - 0.03, q + 0.03, 0x5a5566, '')
H = [(a * 1.0, b) for a, b in housing(R * 1.1)]; T.face('metal', [(a, -0.045, c + b) for a, b in H], 0x2c2c52, (0, 1, 0)); T.face('metal', [(a, -0.055, c + b) for a, b in H], 0x2c2c52, (0, -1, 0))
W_ = lambda r, n: [(a, b - e) for a, b in rotor(r, n, math.pi / 2)]; Q = W_(R * 0.95, 8)      # (a corner up, its middle an eighth of the way down: so it stands when that corner passes the housing's waist)
for q in (Q[:9], Q[8:17], Q[16:] + Q[:1], [Q[0], Q[8], Q[16]]): K.face('paint', [(a, 0.005, c + b) for a, b in q], 0xe58fae, (0, 1, 0))
K.face('metal', [(a, 0.012, c - e + b) for a, b in ring(R * 0.44, 20)], 0x2c2c52, (0, 1, 0)); hold(1.0)
loop = lambda q: q + q[:1]
L.tube(T, [(a, 0.03, c + b) for a, b in loop(housing(R * 1.03))], CYAN, 0.03); L.tube(T, [(a, 0.06, c + b) for a, b in loop(W_(R * 0.965, 7))], PINK, 0.03)
L.tube(T, [(a, 0.05, c - e + b) for a, b in loop(ring(R * 3 / 7, 20))], 0xffb0a0, 0.02); L.tube(T, [(a, 0.05, c + b) for a, b in loop(ring(R * 2 / 7, 14))], AMBER, 0.022)
L.halo(T, 0, -0.03, c, 2.3, 1.9, PINK, 0.2); L.pool(SX + N[0] * 0.8, SZ + N[1] * 0.8, 3.4, PINK, 0.26, oval=1.3, deg=OUT)
hold(0.6); K.box('wood', -0.78, 0.78, -0.04, -0.005, y + 1.36, y + 1.92, CREAM, ''); hold(1.0); L.word(K, 0, 0.0, y + 1.69, 'KUUN 1. TORSTAI', 0.14, PLUM); L.word(K, 0, 0.0, y + 1.44, 'KLO 19', 0.17, 0xc2476e)

# ---- a line of bulbs behind the row, the club's pennant on its first post
B = [P(16.9, -0.7), P(25.6, -0.9), P(33.6, -1.4), P(39.6, -1.4), P(47.6, -0.7)]; L.lights(B, h=3.5, sag=0.4, step=0.75, glow=0.0)
for a, b in zip(B, B[1:]): L.pool((a[0] + b[0]) / 2 + N[0] * 1.4, (a[1] + b[1]) / 2 + N[1] * 1.4, 3.0, WARM, 0.15, oval=1.6, deg=OUT)
T = L.T(*P(16.9, -0.7), OUT); K = T.small(); y = L.gy(T); hold(0.55); T.tube('metal', [(0, 0, y + 3.4), (0, 0, y + 5.7)], 0.026, 0xe9e6df, 6); K.lathe('metal', 0, 0, [(0.0, y + 5.68), (0.045, y + 5.72), (0.0, y + 5.78)], 0xe7c25a, 7, cap=False)
fly = lambda t, s: (0.03 + 1.75 * t, 0.12 * math.sin(t * 4.2) * t, y + 5.05 - 0.2 * t * t + s * 0.58 * (1 - t))
for i in range(8):
    a, b = i / 8, (i + 1) / 8
    for s0, s1, k in ((-1, -0.74, 0xc2476e), (-0.74, 0.74, CREAM), (0.74, 1, 0xc2476e)): T.face('sheet', [fly(a, s0), fly(b, s0), fly(b, s1), fly(a, s1)], k, (0, 1, 0))
for s in (-1, 1):
    X = lambda a, b: (lambda p: (p[0], p[1] + s * 0.012, y + 5.04 + b))(fly((0.47 + a) / 1.75, 0)); q = [X(a, b) for a, b in rotor(0.27, 4, math.pi)]; K.face('paint', q[:5], PLUM, (0, s, 0)); K.face('paint', q[4:9], PLUM, (0, s, 0)); K.face('paint', q[8:] + q[:1], PLUM, (0, s, 0)); K.face('paint', [q[0], q[4], q[8]], PLUM, (0, s, 0)); K.face('paint', [(p[0], p[1] + s * 0.006, p[2]) for p in (X(a, b) for a, b in ring(0.105, 10))], CREAM, (0, s, 0))
hold(1.0)

# ---- the other club's cloth between the last two posts, behind the two that came with it
L.banner(B[3], B[4], 1.72, 'KAUDEN  AVAUS', 0.42, MINT, PLUM, sag=0.1, posts=False)

# ================================================================ two bays kept for the table
def table(s, q, deg):
    """A folding table under a cloth: a thermos, a cake baked in the rotor's shape, plates, a real rotor for a paperweight."""
    T = L.T(*P(s, q), OUT + deg); F = T.small(); y = L.gy(T); t = y + 0.74; hold(0.6); T.box('metal', -0.9, 0.9, -0.38, 0.38, t - 0.03, t, 0xe9e6df, ''); [F.bar('metal', (a * 0.8, b * 0.32, L.gy(T, a * 0.8, b * 0.32)), (a * 0.55, b * 0.32, t - 0.03), 0.026, 0.026, STEEL) for a in (-1, 1) for b in (-1, 1)]
    F.box('sheet', -0.92, 0.92, -0.4, 0.4, t + 0.001, t + 0.004, CREAM, 'b'); n = 14
    for v in (-0.4, 0.4):
        for i in range(n): a, b = -0.92 + 1.84 * i / n, -0.92 + 1.84 * (i + 1) / n; g = lambda u: 0.02 * math.sin(u * 17); F.face('sheet', [(a, v, t + 0.004), (b, v, t + 0.004), (b, v + math.copysign(0.03 + g(b), v), t - 0.24), (a, v + math.copysign(0.03 + g(a), v), t - 0.24)], CREAM if i % 2 else 0xf3d3dc, (0, v, 0))
    F.lathe('metal', -0.62, -0.12, [(0.062, t), (0.065, t + 0.02), (0.065, t + 0.25), (0.05, t + 0.28)], 0x4f8f9a, 11); F.lathe('metal', -0.62, -0.12, [(0.045, t + 0.28), (0.045, t + 0.35), (0.04, t + 0.36)], 0xd9d5cc, 11); F.tube('metal', [(-0.557, -0.12, t + 0.21), (-0.5, -0.12, t + 0.2), (-0.5, -0.12, t + 0.09), (-0.557, -0.12, t + 0.07)], 0.011, DARK, 4)   # (the thermos)
    F.lathe('paint', 0.02, 0.02, [(0.24, t + 0.004), (0.25, t + 0.014)], 0xf4f0ea, 18); C = rotor(0.215, 5); m = len(C)
    for a, b, k, y0, y1 in ((1.0, 1.0, 0x8a5a44, 0.014, 0.05), (1.0, 1.0, 0xf7ead2, 0.05, 0.062), (1.0, 1.0, 0x8a5a44, 0.062, 0.092), (1.02, 0.98, ROSE, 0.092, 0.112)):
        for i in range(m): p, q_ = C[i], C[(i + 1) % m]; F.face('paint', [(0.02 + p[0] * a, 0.02 + p[1] * a, t + y0), (0.02 + q_[0] * a, 0.02 + q_[1] * a, t + y0), (0.02 + q_[0] * b, 0.02 + q_[1] * b, t + y1), (0.02 + p[0] * b, 0.02 + p[1] * b, t + y1)], k, (p[0] + q_[0], p[1] + q_[1], 0))
    for i in range(m): p, q_ = C[i], C[(i + 1) % m]; F.face('paint', [(0.02, 0.02, t + 0.112), (0.02 + p[0] * 0.98, 0.02 + p[1] * 0.98, t + 0.112), (0.02 + q_[0] * 0.98, 0.02 + q_[1] * 0.98, t + 0.112)], ROSE, (0, 0, 1))
    F.face('paint', [(0.02 + a, 0.02 + b, t + 0.1135) for a, b in ring(0.075, 12)], 0xfff6ee, (0, 0, 1)); [F.lathe('paint', 0.02 + a * 0.8, 0.02 + b * 0.8, [(0.006, t + 0.112), (0.006, t + 0.165)], (SKY, AMBER, WHITE)[i % 3], 5) for i, (a, b) in enumerate(C[::5])]
    for i in range(4): F.lathe('paint', 0.42, 0.2, [(0.085, t + 0.004 + i * 0.006), (0.09, t + 0.009 + i * 0.006)], 0xf4f0ea, 10, cap=i == 3)
    for u, v, k in ((-0.36, 0.2, WHITE), (-0.24, -0.22, ROSE), (0.3, -0.24, WHITE), (0.36, -0.12, MINT)): paper(F, u, v, t + 0.004, k)
    G = rotor(0.115, 4, 0.5); o = (0.66, -0.08)                       # (the paperweight: a used rotor, its three flanks dark with soot)
    for i in range(len(G)): p, q_ = G[i], G[(i + 1) % len(G)]; F.face('metal', [(o[0] + p[0], o[1] + p[1], t + 0.004), (o[0] + q_[0], o[1] + q_[1], t + 0.004), (o[0] + q_[0], o[1] + q_[1], t + 0.074), (o[0] + p[0], o[1] + p[1], t + 0.074)], 0x6a5f58, (p[0] + q_[0], p[1] + q_[1], 0)); k = lambda a, r: (o[0] + a[0] * r, o[1] + a[1] * r, t + 0.074); F.face('metal', [k(p, 1), k(q_, 1), k(q_, 0.55), k(p, 0.55)], 0xb9bdc3, (0, 0, 1)); F.face('metal', [k(p, 0.55), k(q_, 0.55), (o[0], o[1], t + 0.03)], 0x4a4752, (0, 0, 1))
    hold(1.0); L.solid(T, -0.92, 0.92, -0.42, 0.42, t)


def photos(s, q, deg):
    """A board of three leaves that folds out, old photographs pinned to it: cars by a lake, a row in spring sun, an engine on a bench."""
    T = L.T(*P(s, q), OUT + deg); r = __import__('random').Random(7); hold(0.55)
    for k, (u, a) in enumerate(((-0.42, -28), (0.0, 0), (0.42, 28))):
        D = T.turn((u + (-0.36 if k == 0 else 0.36 if k == 2 else 0) * math.cos(math.radians(a)), (0.36 * math.sin(math.radians(abs(a))) if k != 1 else 0)), a if k == 0 else a); F = D.small(); y = L.gy(T); w = 0.38 if k == 1 else 0.35
        D.box('wood', -w, w, -0.02, 0.0, y + 0.62, y + 1.75, 0xb9a184, ''); F.face('paint', [(-w + 0.03, 0.008, y + 0.65), (w - 0.03, 0.008, y + 0.65), (w - 0.03, 0.008, y + 1.72), (-w + 0.03, 0.008, y + 1.72)], 0x6f8a86, (0, 1, 0)); [D.bar('wood', (e * (w - 0.04), -0.01, y + 0.64), (e * (w - 0.04), -0.01 + (0.18 if k != 1 else -0.25), L.gy(D, e * (w - 0.04), 0)), 0.035, 0.025, 0x9c8468) for e in (-1, 1)]
        for j in range(5 if k != 1 else 3):
            for i in range(2):
                pw, ph = 0.24, 0.17; cu, cy = (-0.155 if i == 0 else 0.155) + r.uniform(-0.012, 0.012), y + 0.76 + j * 0.205 + r.uniform(-0.01, 0.01); g = lambda a, b, o: (cu + a * pw / 2, o, cy + b * ph / 2); sky, land, col = r.choice(((0xbcd6ea, 0x9fb08a), (0xf2d2b8, 0xa8a4a0), (0xd8dfe6, 0xb8b4ac), (0xe8c4cc, 0x8f9a84))), None, r.choice((0xb3202c, 0xf0c23e, 0x2f4f8a, 0xf1efe8, 0x3a7a6a, 0xd97a3a)); sky, land = sky
                F.face('paint', [g(-1.12, -1.16, 0.015), g(1.12, -1.16, 0.015), g(1.12, 1.16, 0.015), g(-1.12, 1.16, 0.015)], 0xf6f2ea, (0, 1, 0)); F.face('paint', [g(-1, -0.2, 0.021), g(1, -0.2, 0.021), g(1, 1, 0.021), g(-1, 1, 0.021)], sky, (0, 1, 0)); F.face('paint', [g(-1, -1, 0.021), g(1, -1, 0.021), g(1, -0.2, 0.021), g(-1, -0.2, 0.021)], land, (0, 1, 0))
                m = r.choice((-1, 1)); F.face('paint', [g(m * a, b, 0.027) for a, b in ((-0.78, -0.5), (0.78, -0.5), (0.8, -0.2), (0.4, -0.08), (0.1, 0.24), (-0.36, 0.26), (-0.62, -0.04), (-0.8, -0.08))], col, (0, 1, 0)); F.face('paint', [g(m * a, b, 0.032) for a, b in ((0.3, -0.06), (0.08, 0.17), (-0.32, 0.19), (-0.5, -0.04))], 0x3a4658, (0, 1, 0)); [F.face('paint', [(cu + m * c_ * pw / 2 + a, 0.035, cy - 0.5 * ph / 2 + b) for a, b in ring(0.018, 7)], 0x26262c, (0, 1, 0)) for c_ in (-0.48, 0.48)]
        if k == 1: L.word(F, 0, 0.016, y + 1.55, 'KERHO', 0.095, CREAM, font='slant'); L.word(F, 0, 0.016, y + 1.42, 'VUODESTA 2007', 0.058, 0xffd9e4); hold(0.55)
    hold(1.0); L.solid(T, -0.75, 0.75, -0.1, 0.25, L.gy(T) + 1.7)


def heater(s, q, deg):
    """A small gas heater on castors, three plates aglow, its bottle at its back."""
    T = L.T(*P(s, q), OUT + deg); F = T.small(); y = L.gy(T); hold(0.5); T.box('metal', -0.22, 0.22, -0.12, 0.13, y + 0.06, y + 0.74, 0xe9dfd2, ''); [F.lathe('metal', a * 0.18, b, [(0.025, y), (0.025, y + 0.06)], DARK, 6) for a in (-1, 1) for b in (-0.36, 0.1)]; F.box('metal', -0.22, 0.22, -0.42, -0.12, y + 0.055, y + 0.075, STEEL, '')
    F.lathe('paint', 0, -0.28, [(0.13, y + 0.075), (0.14, y + 0.12), (0.14, y + 0.44), (0.08, y + 0.53), (0.04, y + 0.55)], 0xd9a24a, 10); hold(0.15)
    for i in range(3): F.face('lamp', [(-0.18 + 0.125 * i, 0.134, y + 0.34), (-0.07 + 0.125 * i, 0.134, y + 0.34), (-0.07 + 0.125 * i, 0.134, y + 0.62), (-0.18 + 0.125 * i, 0.134, y + 0.62)], (0xff8a3c, 0xffa04a, 0xff7a34)[i], (0, 1, 0), True)
    hold(0.5); [F.tube('metal', [(-0.2, 0.16, y + 0.36 + j * 0.06), (0.2, 0.16, y + 0.36 + j * 0.06)], 0.005, STEEL, 4) for j in range(5)]; hold(1.0); L.pool(*L.xz(T, 0, 0.9), 1.7, 0xff8a3c, 0.32, oval=1.1, deg=OUT + deg); L.solid(T, -0.24, 0.24, -0.42, 0.15, y + 0.74)


def show(s, q, deg):
    """The engine itself on a trolley, its front plate off: the rotor in its housing, the plates and the second housing behind it, the shaft through both."""
    T = L.T(*P(s, q), OUT + deg); F = T.small(); y = L.gy(T); hold(0.6); [F.tube('metal', [(a * 0.24, b * 0.2, y + 0.08), (a * 0.24, b * 0.2, y + 0.72)], 0.016, 0x4f8f9a, 5) for a in (-1, 1) for b in (-1, 1)]; [F.box('metal', -0.28, 0.28, -0.24, 0.24, y + h, y + h + 0.025, 0x5f9fa8, '') for h in (0.2, 0.7)]; [F.lathe('paint', a * 0.24, b * 0.2, [(0.035, y), (0.035, y + 0.08)], DARK, 8) for a in (-1, 1) for b in (-1, 1)]
    k = 1.25; r = 0.105 * k; o = r / 7; c = y + 0.725 + r * 1.62; up = lambda q_: [(-b, a) for a, b in q_]; out = up(housing(r * 1.42, 28)); inn = up(housing(r, 28)); n = 28
    for v0, v1, col, hollow in ((-0.2, -0.16, 0x8a8f98, 0), (-0.16, -0.06, 0xc9ccd2, 0), (-0.06, -0.01, 0x8a8f98, 0), (-0.01, 0.09, 0xd9dce0, 1)):
        for i in range(n):
            a, b = out[i], out[(i + 1) % n]; F.face('metal', [(a[0], v0, c + a[1]), (b[0], v0, c + b[1]), (b[0], v1, c + b[1]), (a[0], v1, c + a[1])], dim(col, 0.94 + 0.06 * (i % 2)), (a[0] + b[0], 0, a[1] + b[1]))
            if hollow: g, h = inn[i], inn[(i + 1) % n]; F.face('metal', [(a[0], v1, c + a[1]), (b[0], v1, c + b[1]), (h[0], v1, c + h[1]), (g[0], v1, c + g[1])], 0xe9ebee, (0, 1, 0)); F.face('metal', [(g[0], v0, c + g[1]), (h[0], v0, c + h[1]), (h[0], v1, c + h[1]), (g[0], v1, c + g[1])], 0xb48a5a, (-g[0] - h[0], 0, -g[1] - h[1]))
    F.face('metal', [(a, -0.008, c + b) for a, b in inn], 0x5c5f68, (0, 1, 0)); G = [(-b - o * 0.0, a + o) for a, b in rotor(r * 0.97, 5)]; m = len(G); mid = (0.0, o)
    for i in range(m):
        a, b = G[i], G[(i + 1) % m]; f = lambda p, t: (mid[0] + (p[0] - mid[0]) * t, mid[1] + (p[1] - mid[1]) * t); F.face('metal', [(a[0], 0.0, c + a[1]), (b[0], 0.0, c + b[1]), (b[0], 0.075, c + b[1]), (a[0], 0.075, c + a[1])], 0x7a6a5c, (a[0] + b[0], 0, a[1] + b[1] - 2 * o)); p, q_ = f(a, 0.52), f(b, 0.52); F.face('metal', [(a[0], 0.075, c + a[1]), (b[0], 0.075, c + b[1]), (q_[0], 0.075, c + q_[1]), (p[0], 0.075, c + p[1])], 0xd97a6a, (0, 1, 0)); F.face('metal', [(p[0], 0.075, c + p[1]), (q_[0], 0.075, c + q_[1]), (*[mid[0]], 0.045, c + mid[1])], 0x3a3c44, (0, 1, 0))
    F.tube('metal', [(0, -0.26, c), (0, 0.19, c)], 0.026, STEEL, 9); F.tube('metal', [(0, 0.05, c + o), (0, 0.085, c + o)], 0.045, 0xc9ccd2, 10); [F.tube('metal', [(a, 0.085, c + b), (a, 0.1, c + b)], 0.011, 0x5a5566, 6) for a, b in up(housing(r * 1.23, 9))]
    F.box('paint', -0.22, 0.22, 0.2, 0.225, y + 0.6, y + 0.74, CREAM, ''); L.word(F, 0, 0.227, y + 0.633, 'KOLMIO', 0.075, PLUM); F.box('wood', -0.1, 0.1, -0.16, 0.12, y + 0.725, c - r * 1.6, 0x9c8468, ''); hold(1.0); L.solid(T, -0.3, 0.3, -0.26, 0.26, c + 0.2)


table(37.0, 2.75, 4); photos(33.75, 1.35, 16); show(35.25, 1.25, 8); heater(38.75, 1.0, 26)
for s, q, d, c in ((37.75, 4.05, 165, ROSE), (36.1, 4.1, 205, 0x7fb8c4), (38.7, 2.6, 100, 0xf0d08a), (35.35, 3.2, 250, 0x9fd0c2)): L.chair(*P(s, q), OUT + d, c)
T = L.T(*P(36.1, 4.1), OUT + 205); y = L.gy(T); hold(0.6); F = T.small()                     # (a jumper over its back, the sleeves hanging)
for i in range(6):
    u0, u1 = -0.235 + 0.47 * i / 6, -0.235 + 0.47 * (i + 1) / 6; w = lambda u, t: 0.022 * math.sin(u * 26 + 1) * t; h = lambda u, a: a + 0.02 * math.sin(u * 13)
    for (v0, a0, t0), (v1, a1, t1), o in (((-0.305, 0.965, 0), (-0.375, 0.56, 1), -1), ((-0.215, 0.955, 0), (-0.305, 0.965, 0), 0), ((-0.215, 0.955, 0), (-0.17, 0.68, 1), 1)): F.face('sheet', [(u0, v0 + w(u0, t0), y + h(u0, a0)), (u1, v0 + w(u1, t0), y + h(u1, a0)), (u1, v1 + w(u1, t1), y + h(u1, a1)), (u0, v1 + w(u0, t1), y + h(u0, a1))], dim(0xb79ad8 if i not in (2, 3) or o != -1 else 0xf0d08a, 0.92 + 0.08 * (i % 2)), (0, o, 0.4 if o else 1))
for u in (-1, 1): F.tube('sheet', [(u * 0.2, -0.32, y + 0.94), (u * 0.235, -0.36, y + 0.78), (u * 0.2, -0.4, y + 0.55), (u * 0.17, -0.39, y + 0.42)], 0.045, 0xa98bcf, 6)
hold(1.0)
L.cooler(*P(38.35, 1.75), OUT + 10, 0xe99fb4); L.boombox(*P(38.2, 1.72), OUT + 4, L.gy(L.T(*P(38.35, 1.75))) + 0.36, 0x8fb8c8)
L.moped(*P(15.75, 0.35), OUT + 64, 0x7fb8c4); L.bike(*P(16.95, -0.25), OUT + 86, 0xd97a6a)                 # (two who are not old enough yet)
for s, q, r in ((43.2, 3.9, 0.24), (43.05, 3.55, 0.13), (42.9, 0.9, 0.1), (32.4, 3.7, 0.16), (32.6, 4.05, 0.09)): x, z = P(s, q); L.skid([(x - r * 1.1, z), (x - r * 0.4, z + 0.03), (x + r * 0.4, z), (x + r * 1.1, z - 0.03)], r * 1.7, 0.5)      # (drips in the bays that stand empty)
# what was in hand by the silver one: a bottle, a cloth on the ground
T = L.T(*P(25.85, 4.2), OUT); F = T.small(); y = L.gy(T); hold(0.5); F.lathe('paint', 0, 0, [(0.04, y), (0.042, y + 0.15), (0.018, y + 0.19), (0.018, y + 0.22)], 0x7fd0d8, 8); F.box('paint', -0.02, 0.07, -0.015, 0.015, y + 0.22, y + 0.25, 0xf4f0ea, ''); F.box('sheet', 0.1, 0.36, -0.06, 0.16, y, y + 0.025, 0xf0c95a, 'b'); hold(1.0)

# ================================================================ one drawn aside for its picture: the camera on its legs, a lamp with a white cloth before it
CX, CZ, CD = 1873.0, -2461.8, 78; L.car(CX, CZ, CD, 'ae86 #f0f0ec')
W = [(1868.6, -2472.6), (1869.9, -2469.4), (1872.4, -2466.9), (1875.3, -2465.3), (1877.0, -2463.4), (1876.5, -2461.8), (1874.9, -2461.45)]; way = []     # (and how it came there out of its bay, the tail round in the last of it)
for a, b, c, d in zip([W[0]] + W, W, W[1:], W[2:] + [W[-1]]): way += [tuple(0.5 * (2 * q + (r - p_) * t + (2 * p_ - 5 * q + 4 * r - w) * t * t + (3 * q - p_ - 3 * r + w) * t ** 3) for p_, q, r, w in zip(a, b, c, d)) for t in (0, 0.2, 0.4, 0.6, 0.8)]
for e in (-0.72, 0.72): L.skid([(p_[0] - (r[1] - p_[1]) / math.dist(p_, r) * e, p_[1] + (r[0] - p_[0]) / math.dist(p_, r) * e) for p_, r in zip(way, way[1:])], 0.19, 0.62)


def legs(T, F, r, h):
    y = L.gy(T); hold(0.6)
    for a, b in ring(r, 3, math.pi / 2): F.bar('metal', (a, b, L.gy(T, a, b)), (a * 0.45, b * 0.45, y + h * 0.5), 0.024, 0.024, 0x3a3c44); F.bar('metal', (a * 0.45, b * 0.45, y + h * 0.5), (a * 0.08, b * 0.08, y + h), 0.034, 0.034, 0x4a4c55); F.lathe('paint', a, b, [(0.022, L.gy(T, a, b)), (0.022, L.gy(T, a, b) + 0.03)], DARK, 6)
    return y


face = lambda x, z: math.degrees(math.atan2(-(CX - x), CZ - z))
x, z = 1866.9, -2464.6; T = L.T(x, z, face(x, z)); F = T.small(); y = legs(T, F, 0.44, 1.22)
F.lathe('metal', 0, 0, [(0.05, y + 1.2), (0.045, y + 1.26), (0.022, y + 1.27), (0.022, y + 1.38), (0.045, y + 1.385), (0.045, y + 1.4)], 0x3a3c44, 9); F.bar('metal', (0.02, -0.03, y + 1.33), (0.1, -0.34, y + 1.24), 0.016, 0.016, DARK)
F.box('paint', -0.075, 0.075, -0.035, 0.035, y + 1.4, y + 1.5, 0x2b2c33, ''); F.box('paint', -0.03, 0.03, -0.03, 0.03, y + 1.5, y + 1.53, 0x2b2c33, 'b'); F.tube('paint', [(0, 0.035, y + 1.448), (0, 0.17, y + 1.448)], 0.04, 0x33343b, 11); F.face('glass', [(a, 0.171, y + 1.448 + b) for a, b in ring(0.034, 11)], 0x5a4a8a, (0, 1, 0)); hold(0.15); F.face('lamp', [(-0.05, -0.036, y + 1.42), (0.03, -0.036, y + 1.42), (0.03, -0.036, y + 1.48), (-0.05, -0.036, y + 1.48)], 0xbfd8f0, (0, -1, 0), True); hold(0.6)
F.tube('sheet', [(-0.075, 0, y + 1.48), (-0.13, -0.05, y + 1.3), (-0.05, -0.09, y + 1.17), (0.09, -0.05, y + 1.28), (0.075, 0, y + 1.48)], 0.008, 0xc2476e, 4); hold(1.0); L.S.post(x, z, 0.3, y + 1.4)
T = L.T(1866.1, -2465.2, 150); F = T.small(); y = L.gy(T); hold(0.6); F.box('sheet', -0.2, 0.2, -0.11, 0.11, y, y + 0.24, 0x5f6b58, 'b'); F.face('sheet', [(-0.2, 0.11, y + 0.24), (0.2, 0.11, y + 0.24), (0.2, 0.27, y + 0.36), (-0.2, 0.27, y + 0.36)], 0x6f7b66, (0, 0.6, 1)); F.tube('sheet', [(-0.2, 0, y + 0.22), (-0.28, 0.05, y + 0.1), (-0.3, 0.2, y + 0.015), (-0.1, 0.34, y + 0.015)], 0.014, 0x4a5446, 4); hold(1.0)
x, z = 1868.3, -2458.2; T = L.T(x, z, face(x, z)); F = T.small(); y = legs(T, F, 0.5, 1.5); F.tube('metal', [(0, 0, y + 1.45), (0, 0, y + 2.05)], 0.014, 0x9aa1a8, 5); b = [(-0.42, 0.24, 1.72), (0.42, 0.24, 1.76), (0.42, 0.1, 2.52), (-0.42, 0.1, 2.48)]; k = [(-0.09, -0.16, 2.0), (0.09, -0.16, 2.0), (0.09, -0.19, 2.16), (-0.09, -0.19, 2.16)]
for i in range(4): m = (i + 1) % 4; T.face('sheet', [(q[0], q[1], y + q[2]) for q in (b[i], b[m], k[m], k[i])], 0x33343b, ((b[i][0] + b[m][0]) / 2, -0.2, (b[i][2] + b[m][2]) / 2 - 2.1))
hold(0.15); T.face('lamp', [(q[0], q[1] + 0.004, y + q[2]) for q in b], 0xfff3e0, (0, 1, 0.2), True); hold(0.6); F.box('metal', -0.08, 0.08, -0.36, -0.16, y + 2.0, y + 2.16, 0x2b2c33, ''); hold(1.0); L.S.post(x, z, 0.3, y + 2.2)
L.pool(CX - 1.6, CZ + 0.4, 3.6, 0xfff0dc, 0.34, oval=1.25, deg=10)
L.done()
