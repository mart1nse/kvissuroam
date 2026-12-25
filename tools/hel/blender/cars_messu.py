"""The exhibition centre in Pasila, the forecourt at Easter (24 Dec 2026). In the real world the American cars' great show has been held in Helsinki every Easter since 1980 and
fills the centre's halls; in the early nineties people also cruised in its car park in the evenings. Built out on the forecourt, as if the show had spilled over the doorstep:
the south entrance's blue tube canopy (that one stands there), three cars on lit round stages behind chrome posts and ropes, a painted Easter egg with hot rod flames in a cup of
whitewall tyres, a sign with a tail fin, searchlights as at a premiere, a ticket booth, a table of cups; and the evening's own meeting in the east car park. No real show's name.
    <Blender python> tools/hel/blender/cars_messu.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, RED, RUBBER, STEEL, WARM, WHITE, dim, hold, mixed

L = Life('cars_messu', (-352.0, 6296.0)); BLUE, CHROME, TURQ, ROPE = 0x74a9e2, 0xdde0e4, 0x63bdb8, 0xb23a55; gy = lambda x, z: M.ground(x, z)

# ---- the entrance's canopy: a vault of blue tubes on four columns, light in its ribs, the word of the day hung in its mouth
T = L.T(-399.4, 6289.9, -12); F = T.small(); lo, y = L.foot(T, -5.8, 5.8, -6.0, 6.2); W, V0, V1, H, R = 5.7, -5.6, 6.2, 6.6, 2.3; N = 8
arc = lambda v, k=1.0, o=0.0: [(-W * math.cos(math.pi * i / N) * k, v, y + H + o + R * math.sin(math.pi * i / N) * k) for i in range(N + 1)]
hold(0.4)
for v in (V0, -1.65, 2.3, V1): T.tube('paint', arc(v), 0.11 if v == V1 else 0.085, BLUE, 6)
for i in range(1, N): F.bar('metal', arc(V0)[i], arc(V1)[i], 0.07, 0.07, BLUE, skip='az')
for s in (-1, 1):
    T.bar('paint', (s * W, V0, y + H), (s * W, V1, y + H), 0.2, 0.2, BLUE, skip='')
    for v in (V0 + 0.6, V1 - 0.1): T.lathe('paint', s * W, v, [(0.24, y - 0.3), (0.24, y + 0.12), (0.17, y + 0.14), (0.15, y + H)], BLUE, 9); L.post(T, s * W, v, 0.24, 5); F.bar('metal', (s * W, v, y + H - 1.3), (s * (W + 0.02), v + (1.3 if v < 0 else -1.3), y + H), 0.07, 0.07, BLUE, skip='az')
for v0, v1 in ((V0, -1.65), (-1.65, 2.3), (2.3, V1)):                         # (the panes between the ribs, frosted, a little of the hall's light in them)
    A, B = arc(v0 + 0.08, 1.0, 0.1), arc(v1 - 0.08, 1.0, 0.1)
    for i in range(N): m = math.pi * (i + 0.5) / N; hold(0.7); T.face('sheet', [A[i], A[i + 1], B[i + 1], B[i]], 0xc3dcea, (-math.cos(m), 0, math.sin(m))); T.face('sheet', [A[i], A[i + 1], B[i + 1], B[i]], 0xe6e2ee, (math.cos(m), 0, -math.sin(m)))
hold(1.0); L.tube(T, [(a, V1 + 0.14, b) for a, _, b in arc(V1)], PINK, 0.035, 5); L.tube(T, [(a * 0.93, V1 + 0.1, b - 0.12) for a, _, b in arc(V1)], CYAN, 0.03)
for v in (-3.6, 0.3, 4.2): F.box('lamp', -0.9, 0.9, v - 0.06, v + 0.06, y + H + R - 0.42, y + H + R - 0.36, 0xffecc8, 't', True); L.pool(*L.xz(T, 0, v), 4.0, WARM, 0.18, oval=1.3)
F.bar('metal', (-W, V1, y + H - 0.02), (W, V1, y + H - 0.02), 0.07, 0.07, BLUE, skip='az'); L.neon(T, 0, V1 + 0.05, y + H + 0.14, 'TERVETULOA', 0.72, AMBER, 'slim', r=0.026, halo=0.1, solid=0x6a4a3c); L.halo(T, 0, V1 + 0.2, y + H + 0.9, 6.0, 1.9, PINK, 0.08, 14)
hold(0.7); T.face('floor', [(-1.3, V0, y + 0.03), (1.3, V0, y + 0.03), (1.3, 10.6, gy(*L.xz(T, 0, 10.6)) + 0.03), (-1.3, 10.6, gy(*L.xz(T, 0, 10.6)) + 0.03)], 0xe79aae, (0, 0, 1)); hold(1.0)


def ropes(T, P, col=ROPE):
    """Chrome posts at P (u, v) and a heavy rope sagging from one to the next (None: a gap)."""
    F = T.small(); hold(0.6); last = None
    for p in P:
        if p is None: last = None; continue
        g = L.gy(T, *p); F.lathe('metal', *p, [(0.17, g), (0.16, g + 0.03), (0.025, g + 0.06), (0.025, g + 0.88)], CHROME, 6, cap=False); F.lathe('metal', *p, [(0.0, g + 0.86), (0.05, g + 0.91), (0.0, g + 0.97)], CHROME, 6, cap=False)
        if last: a, h = last; hold(0.3); F.tube('paint', [(a[0] + (p[0] - a[0]) * t, a[1] + (p[1] - a[1]) * t, h + (g - h) * t + 0.84 - 1.0 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)], 0.028, col, 4); hold(0.6)
        last = (p, g)
    hold(1.0)


def stage(x, z, deg, car, name, col, r=3.15, gap=0):
    """A round stage with a car on it: a skirt with a tube under its lip, bulbs in the lip, a card on a stand, ropes round it but for the way in."""
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -r, r, -r, r); n = 22; q = lambda e, i, h: (e * math.cos(2 * math.pi * i / n), e * math.sin(2 * math.pi * i / n), h); top = y + 0.36; hold(0.5)
    for i in range(n):
        m = 2 * math.pi * (i + 0.5) / n; o = (math.cos(m), math.sin(m), 0); T.face('paint', [q(r - 0.12, i, lo - 0.2), q(r - 0.12, i + 1, lo - 0.2), q(r - 0.12, i + 1, top - 0.1), q(r - 0.12, i, top - 0.1)], 0x3f3a52, o); T.face('metal', [q(r, i, top - 0.12), q(r, i + 1, top - 0.12), q(r, i + 1, top), q(r, i, top)], CHROME, o)
        T.face('paint', [q(r, i, top), q(r, i + 1, top), q(r - 0.32, i + 1, top), q(r - 0.32, i, top)], WHITE, (0, 0, 1)); T.face('paint', [q(r - 0.32, i, top), q(r - 0.32, i + 1, top), q(0, 0, top)], mixed(col, 0xffffff, 0.12 + 0.16 * (i % 2)), (0, 0, 1))
        a = q(r - 0.16, i, top); hold(0.2); F.lathe('lamp', a[0], a[1], [(0.05, top), (0.03, top + 0.05), (0.0, top + 0.06)], 0xffe6b8, 4, cap=False) if i % 2 == 0 else None; hold(0.5)
    hold(1.0); L.tube(T, [q(r - 0.06, i, top - 0.17) for i in range(n + 1)], col, 0.025); L.pool(x, z, r + 1.6, col, 0.34, 18); L.car(x, z, deg + 90, car, lift=round(top - gy(x, z), 2))
    for d in range(0, 360, 45): L.solid(L.T(x, z, deg + d), -r * 0.4, r * 0.4, r - 0.3, r - 0.08, top + 0.05)
    e = r + 0.85; ropes(T, [(e * math.cos(math.radians(a)), e * math.sin(math.radians(a))) for a in range(118, 118 + 304, 38)])
    b = T.turn((0.0, r + 0.55)); g = L.gy(T, 0, r + 0.55); f = b.small(); hold(0.4); f.bar('metal', (0, 0, g), (0, 0, g + 1.0), 0.04, 0.04, CHROME, skip='az'); f.lathe('metal', 0, 0, [(0.17, g), (0.15, g + 0.03)], CHROME, 6); f.face('paint', [(-0.3, 0.12, g + 0.92), (0.3, 0.12, g + 0.92), (0.3, -0.08, g + 1.24), (-0.3, -0.08, g + 1.24)], 0x35304a, (0, 0.8, 0.5)); f.face('paint', [(-0.3, 0.1, g + 0.91), (0.3, 0.1, g + 0.91), (0.3, -0.1, g + 1.23), (-0.3, -0.1, g + 1.23)], 0x6b6577, (0, -0.8, -0.5)); hold(1.0)
    L.word(b.small(), 0, 0.125, g + 1.02, name, 0.12, 0xfff2d8, 'paint', keep=0.3) if name else None


stage(-405.0, 6303.0, -70, 'belair #2f9c9a', '1957', TURQ); stage(-402.6, 6315.0, -98, 'mustang #8f1216', '1967', 0xff9a8a); stage(-399.6, 6326.8, -74, 'belair #0d0d0f', '1957', 0xb88cff)

# ---- the egg: Easter's, painted as a hot rod is, in a cup of whitewall tyres
def egg(x, z, h=3.0):
    T = L.T(x, z, -40); F = T.small(); y = gy(x, z); w = h * 0.375; n, m = 18, 11; base = y + 0.5
    prof = lambda t: (w * math.sin(math.pi * t) ** 0.92 * (1.0 + 0.16 * math.cos(math.pi * t)), base + h * (1 - math.cos(math.pi * t)) / 2)
    P = lambda a, t, o=0.0: (lambda r, q: ((r + o) * math.cos(a), (r + o) * math.sin(a), q))(*prof(min(max(t, 0.02), 1.0))); hold(0.25); n = 22
    for j in range(m):
        t0, t1 = 0.04 + 0.96 * j / m, 0.04 + 0.96 * (j + 1) / m
        for i in range(n): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; a = (a0 + a1) / 2; q = [P(a0, t0), P(a1, t0), *([P(a1, t1)] if j < m - 1 else []), P(a0, t1)]; T.face('paint', q, (0xffc84e, 0xffb04a)[j] if j < 2 else (0x9fe0da, 0x97dad6)[j % 2], (math.cos(a) * (q[-1][2] - q[0][2]), math.sin(a) * (q[-1][2] - q[0][2]), prof(t0)[0] - prof(t1)[0]), True)
    for k in range(9):                                                         # (the flames: each a lick that leans over, red round orange round yellow)
        a, tall = 2 * math.pi * k / 9, (0.5, 0.34, 0.42)[k % 3]
        for c, fw, fh, o in ((0xee4f6d, 0.4, 1.0, 0.018), (0xff8e45, 0.27, 0.82, 0.03), (0xffd45e, 0.15, 0.6, 0.042)):
            c0 = lambda e: a + 0.34 * fh * math.sin(e * 2.6) * e * (0.9 if k % 2 else 1.25); wi = lambda e: fw * (1 - e) ** 0.75 * (1 + 0.25 * math.sin(e * 5)); K = 7; tt = lambda e: 0.16 + tall * fh * e
            for i in range(K):
                e0, e1 = i / K, (i + 1) / K
                for s0, s1 in ((-1, 0), (0, 1)):
                    q = [P(c0(e0) + s0 * wi(e0), tt(e0), o), P(c0(e0) + s1 * wi(e0), tt(e0), o), P(c0(e1) + s1 * wi(e1), tt(e1), o), P(c0(e1) + s0 * wi(e1), tt(e1), o)]
                    if i == K - 1: q = q[:3] if s0 else [q[0], q[1], q[3]]
                    A = c0((e0 + e1) / 2); T.face('paint', q, c, (math.cos(A), math.sin(A), 0.0), True)
    for k, (r, R) in enumerate(((0.62, 1.02), (0.55, 0.92), (0.62, 1.0))):     # (the cup: three tyres, their white walls out)
        b = y + 0.24 * k; e = 16; p = [(R * 0.86, b), (R, b + 0.05), (R, b + 0.19), (R * 0.86, b + 0.24), (r, b + 0.22)]; hold(0.6)
        for (a0, h0), (a1, h1), c in zip(p, p[1:], (RUBBER, 0xf4f1e8 if k == 1 else RUBBER, RUBBER, 0xf4f1e8)):
            for i in range(e): s, u = 2 * math.pi * i / e, 2 * math.pi * (i + 1) / e; v = (s + u) / 2; T.face('paint', [(a0 * math.cos(s), a0 * math.sin(s), h0), (a0 * math.cos(u), a0 * math.sin(u), h0), (a1 * math.cos(u), a1 * math.sin(u), h1), (a1 * math.cos(s), a1 * math.sin(s), h1)], c, (math.cos(v) * (h1 - h0), math.sin(v) * (h1 - h0), a0 - a1 + 0.001))
    hold(1.0); L.post(T, 0, 0, 1.1, 3.4); L.pool(x, z, 3.4, 0xffb48a, 0.36); ropes(T, [(2.0 * math.cos(math.radians(a)), 2.0 * math.sin(math.radians(a))) for a in range(20, 381, 45)])
egg(-396.2, 6309.2)

# ---- the sign by the way in: a tail fin on two chrome legs, its lamps lit
def fin(x, z, deg):
    T = L.T(x, z, deg); F = T.small(); y = gy(x, z); K = 0.26; hold(0.4)
    for u, h in ((-1.5, 4.5), (1.3, 4.5)): T.lathe('metal', u, 0, [(0.2, y - 0.3), (0.2, y + 0.1), (0.085, y + 0.14), (0.085, y + h)], CHROME, 8); L.post(T, u, 0, 0.16, 4)
    up = [(-3.35, 4.72), (-2.5, 5.0), (-1.2, 5.32), (0.2, 5.62), (1.3, 5.98), (2.2, 6.55), (2.85, 7.3), (3.35, 8.15)]; lo = [(-3.35, 4.5), (-2.5, 4.4), (-1.2, 4.36), (0.2, 4.36), (1.3, 4.38), (2.2, 4.42), (2.75, 4.5), (3.02, 4.75)]
    for s in (-1, 1):
        for (a, b), (c, d) in zip(zip(up, lo), zip(up[1:], lo[1:])):
            e = 0.62; m, n = (a[0] * e + b[0] * (1 - e), a[1] * e + b[1] * (1 - e)), (c[0] * e + d[0] * (1 - e), c[1] * e + d[1] * (1 - e))
            T.face('paint', [(*m[:1], s * K, y + m[1]), (*n[:1], s * K, y + n[1]), (c[0], s * K * 0.55, y + c[1]), (a[0], s * K * 0.55, y + a[1])], TURQ, (0, s, 0.2)); T.face('paint', [(b[0], s * K, y + b[1]), (d[0], s * K, y + d[1]), (n[0], s * K, y + n[1]), (m[0], s * K, y + m[1])], 0x2f7f86, (0, s, 0))
        L.tube(T, [(a[0], s * (K * 0.55 + 0.03), y + a[1]) for a in up], PINK, 0.03)
        L.tube(T, [(a[0] * 0.62 + b[0] * 0.38, s * (K + 0.02), y + a[1] * 0.62 + b[1] * 0.38) for a, b in zip(up[:-1], lo[:-1])], 0xfff0d0, 0.018)
    for P, o in ((up, 1), (lo, -1)):
        for a, b in zip(P, P[1:]): k = K * (0.55 if o > 0 else 1); T.face('metal', [(a[0], -k, y + a[1]), (b[0], -k, y + b[1]), (b[0], k, y + b[1]), (a[0], k, y + a[1])], CHROME, (-(b[1] - a[1]) * o, 0, (b[0] - a[0]) * o))
    a, b = up[-1], lo[-1]; T.face('paint', [(a[0], -K * 0.55, y + a[1]), (a[0], K * 0.55, y + a[1]), (b[0], K, y + b[1]), (b[0], -K, y + b[1])], 0x2f7f86, (1, 0, 0)); a, b = up[0], lo[0]; T.face('metal', [(a[0], -K * 0.55, y + a[1]), (a[0], K * 0.55, y + a[1]), (b[0], K, y + b[1]), (b[0], -K, y + b[1])], CHROME, (-1, 0, 0))
    for h, r in ((5.55, 0.24), (6.35, 0.2)):                                   # (two bullets for lamps)
        u0 = 3.02 + (h - 4.75) / 3.4 * 0.33; pr = [(r * 1.15, -0.12), (r * 1.15, 0.05), (r, 0.07), (r * 0.8, 0.32), (r * 0.35, 0.52), (0.0, 0.58)]; n = 8; q = lambda e, t, i: (u0 + t, e * math.cos(2 * math.pi * i / n), y + h + e * math.sin(2 * math.pi * i / n))
        for k, ((r0, t0), (r1, t1)) in enumerate(zip(pr, pr[1:])):
            for i in range(n): m = 2 * math.pi * (i + 0.5) / n; g = [q(r0, t0, i), q(r0, t0, i + 1), *([q(r1, t1, i + 1)] if r1 else []), q(r1, t1, i)]; T.face('metal' if k < 2 else 'lamp', g, CHROME if k < 2 else (0xff5a6a, 0xff7a6a, 0xffb09a)[k - 2], ((r0 - r1) + 0.01, math.cos(m), math.sin(m)), k >= 2)
        for d in (0, 180): L.halo(T.turn((u0 + 0.35, 0), d), 0, 0.3, y + h, 0.7, 0.6, RED, 0.25)
    # (an atom of a star over the low end)
    c = (-1.9, 6.55); F.bar('metal', (c[0], 0, y + 5.1), (c[0], 0, y + c[1]), 0.05, 0.05, CHROME, skip='az'); hold(0.2)
    for i in range(12):
        t = 2 * math.pi * i / 12 + 0.13; r = (0.95, 0.55, 0.72)[i % 3]; e = (c[0] + r * math.cos(t), 0.0, y + c[1] + r * math.sin(t)); w = (0.05 * math.sin(t), 0.05 * math.cos(t))
        for s in (-1, 1): F.face('lamp', [(c[0] - w[0], s * 0.04, y + c[1] + w[1]), (c[0] + w[0], s * 0.04, y + c[1] - w[1]), e], AMBER, (0, s, 0), True)
        F.lathe('lamp', e[0], 0, [(0.0, e[2] - 0.06), (0.06, e[2]), (0.0, e[2] + 0.06)], (PINK, 0xfff0d0, CYAN)[i % 3], 5, cap=False)
    hold(1.0)
    for d in (0, 180):
        Q = T.turn((0, 0), d); s = 1 if d == 0 else -1; L.halo(Q, -1.9 * s, 0.1, y + 6.55, 1.2, 1.2, AMBER, 0.14); L.neon(Q, 0.35 * s, K + 0.03, y + 4.52, 'KROMI', 0.66, 0xff8ac0, 'slant', r=0.032, halo=0.1, solid=0xf6efe0)
        hold(0.5); L.word(Q, -0.1 * s, 0.112, y + 3.62, 'PÄÄSIÄISNÄYTTELY', 0.27, 0xfff2d8, 'lamp', lit=True, keep=0.2); hold(1.0)
    hold(0.5); T.box('paint', -2.1, 1.9, -0.1, 0.1, y + 3.46, y + 4.06, 0x39304a, ''); hold(1.0); L.tube(T, [(-2.1, 0.115, y + 3.46), (1.9, 0.115, y + 3.46), (1.9, 0.115, y + 4.06), (-2.1, 0.115, y + 4.06), (-2.1, 0.115, y + 3.46)], CYAN); L.pool(x, z, 4.6, PINK, 0.26, oval=1.2)
fin(-393.6, 6335.2, -14)

# ---- two searchlights turned up, as at a premiere
def beam(x, z, dx, dz, col=0xd9e6ff, far=32.0, k=0.15):
    T = L.T(x, z, 0); F = T.small(); y = gy(x, z); l = math.hypot(math.hypot(dx, dz), 1.0); d = (dx / l, dz / l, 1 / l); hold(0.5); F.box('metal', -0.45, 0.45, -0.35, 0.35, y, y + 0.16, 0x4a4b55, 'b'); [F.bar('metal', (s * 0.42, 0, y + 0.1), (s * 0.42, 0, y + 0.85), 0.06, 0.12, 0x5d6f86, skip='az') for s in (-1, 1)]
    o = (0.0, 0.0, y + 0.85); u = (d[2], 0.0, -d[0]); m = math.hypot(u[0], u[2]); u = (u[0] / m, 0.0, u[2] / m); w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); q = lambda r, t, i, n: tuple(o[j] + d[j] * t + r * (u[j] * math.cos(2 * math.pi * i / n) + w[j] * math.sin(2 * math.pi * i / n)) for j in range(3))
    for (r0, t0), (r1, t1) in (((0.2, -0.3), (0.38, -0.22)), ((0.38, -0.22), (0.38, 0.28))): [F.face('metal', [q(r0, t0, i, 10), q(r0, t0, i + 1, 10), q(r1, t1, i + 1, 10), q(r1, t1, i, 10)], 0x7fa9c4, tuple(q(1, 0, i + 0.5, 10)[j] - o[j] for j in range(3))) for i in range(10)]
    hold(0.1); F.face('lamp', [q(0.35, 0.27, i, 10) for i in range(10)], 0xf4f8ff, d, True); hold(1.0); L.post(T, 0, 0, 0.5, 1.2); L.pool(x, z, 1.6, col, 0.3); c = [(((col >> s) & 255) / 255) ** 2.2 * k * 0.6 for s in (16, 8, 0)]; O = T.P(0, 0)
    P = lambda a, e, t: (lambda r, z0: (O[0] + z0[0], O[1] + z0[1], z0[2]))(0, tuple(o[j] + d[j] * t + e * (u[j] * math.cos(a) + w[j] * math.sin(a)) for j in range(3)))
    for a in (0.0, math.pi / 3, 2 * math.pi / 3):                              # (three sheets through the beam's middle, bright along it, gone at its edges and its end)
        for t0, t1, k0, k1 in ((0.3, far * 0.3, 1.0, 0.5), (far * 0.3, far * 0.65, 0.5, 0.18), (far * 0.65, far, 0.18, 0.0)):
            e0, e1 = 0.34 + t0 * 0.06, 0.34 + t1 * 0.06
            for s in (-1, 1): L.raw('glow', [P(a, 0, t0), P(a, s * e0, t0), P(a, s * e1, t1), P(a, 0, t1)], [tuple(v * k0 for v in c), (0, 0, 0), (0, 0, 0), tuple(v * k1 for v in c)], out=(0.3, 0.9, 0.2))
beam(-408.6, 6332.4, 0.34, -0.1); beam(-411.6, 6299.6, 0.12, 0.3)

# ---- the ticket booth, the cups on their table, the wagon with its hot dogs
def booth(x, z, deg):
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -1.1, 1.1, -1.1, 1.1); n = 8; q = lambda r, i, h: (r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n), h); hold(0.4)
    for i in range(n):
        m = 2 * math.pi * (i + 1) / n; o = (math.cos(m), math.sin(m), 0)
        for r0, h0, r1, h1, c, p in ((1.12, lo - 0.2, 1.12, y + 0.14, 0x4a3f55, 'paint'), (1.0, y + 0.14, 1.0, y + 1.0, (0xe9a3b2, CREAM)[i % 2], 'paint'), (1.06, y + 1.0, 1.06, y + 1.07, CHROME, 'metal'), (1.0, y + 2.1, 1.0, y + 2.3, CREAM, 'paint'), (1.35, y + 2.3, 1.35, y + 2.52, 0xd9667e, 'paint')): T.face(p, [q(r0, i, h0), q(r0, i + 1, h0), q(r1, i + 1, h1), q(r1, i, h1)], c, o)
        T.face('metal', [q(1.0, i, y + 1.07), q(1.0, i + 1, y + 1.07), q(1.06, i + 1, y + 1.07), q(1.06, i, y + 1.07)], CHROME, (0, 0, 1)); T.face('paint', [q(1.0, i, y + 2.3), q(1.0, i + 1, y + 2.3), q(1.35, i + 1, y + 2.3), q(1.35, i, y + 2.3)], CREAM, (0, 0, -1))
        for r0, h0, r1, h1 in ((1.35, y + 2.52, 0.95, y + 2.86), (0.95, y + 2.86, 0.4, y + 3.08), (0.4, y + 3.08, 0.0, y + 3.14)): T.face('paint', [q(r0, i, h0), q(r0, i + 1, h0), *([q(r1, i + 1, h1)] if r1 else []), q(r1, i, h1)], (0xe9a3b2, CREAM)[i % 2], (o[0] * 0.5, o[1] * 0.5, 1)); F.bar('metal', q(1.0, i, y + 1.07), q(1.0, i, y + 2.1), 0.05, 0.05, CHROME, skip='az')
        hold(0.2); T.face('lamp', [q(0.55, i, y + 1.0), q(0.55, i + 1, y + 1.0), q(0.55, i + 1, y + 2.3), q(0.55, i, y + 2.3)], (0xffdfae, 0xf6c98e)[i % 2], o, True); a = q(1.38, i, y + 2.41); F.lathe('lamp', a[0], a[1], [(0.0, y + 2.35), (0.055, y + 2.41), (0.0, y + 2.47)], 0xffe6b8, 5, cap=False); hold(0.4)
    hold(1.0); L.tube(T, [q(1.37, i, y + 2.32) for i in range(n + 1)], PINK); L.neon(T, 0, 0.1, y + 3.22, 'LIPUT', 0.5, CYAN, 'slim', r=0.024, halo=0.1, solid=0x2f4a5c); F.bar('metal', (-0.85, 0.08, y + 3.18), (0.85, 0.08, y + 3.18), 0.05, 0.05, DARK, skip='az'); L.solid(T, -0.95, 0.95, -0.95, 0.95, y + 2.6); L.pool(*L.xz(T, 0, 1.6), 2.2, WARM, 0.3, oval=1.3, deg=deg)
    ropes(T, [(-1.6, 3.6), (-1.6, 1.9), None, (1.6, 1.9), (1.6, 3.6)])
booth(-411.4, 6294.2, -58)
T = L.T(-405.6, 6321.4, -84); F = T.small(); y = L.foot(T, -1.0, 1.0, -0.4, 0.4)[1]; hold(0.4); T.box('sheet', -1.0, 1.0, -0.38, 0.38, y + 0.02, y + 0.78, 0xf0e6ea, 'b')
for u, h, c in ((-0.62, 0.5, 0xd9b04a), (-0.12, 0.72, 0xe3bd55), (0.36, 0.42, 0xc9ccd4), (0.74, 0.34, 0xc58a5a)): b = y + 0.78; F.box('wood', u - 0.09, u + 0.09, -0.09, 0.09, b, b + 0.08, 0x5a4038, 'b'); F.lathe('metal', u, 0, [(0.05, b + 0.08), (0.02, b + h * 0.4), (0.03, b + h * 0.5), (0.11, b + h * 0.75), (0.13, b + h)], c, 8); [F.bar('metal', (u + s * 0.12, 0, b + h * 0.92), (u + s * 0.17, 0, b + h * 0.68), 0.02, 0.03, c, skip='az') for s in (-1, 1)]
hold(1.0); L.word(T, 0, 0.385, y + 0.36, 'YLEISÖN SUOSIKKI', 0.13, 0x9a4a6a, 'paint', keep=0.4); L.solid(T, -1.0, 1.0, -0.4, 0.4, y + 1.2)
L.trailer(-418.4, 6298.6, -78, 'HODARIT', 0xf0c3cc, 0xfaf3e6, neon=AMBER); L.picnic(-413.6, 6302.6, 10); L.aframe(-414.4, 6299.8, -60, [('PITKÄ', 0.12, 0xf0c6cf), ('HODARI', 0.12, 0xfff2d2), ('+ LIMU', 0.11, 0xa9e0dc)])
for x, z in ((-408.4, 6308.9), (-406.2, 6318.6), (-404.0, 6331.4), (-381.8, 6341.4)): L.flags(x, z, 7.0, (PINK, WHITE, CYAN), wind=0.5)
L.lights([(-414.9, 6293.0, 4.2), (-415.8, 6303.8, 4.2)], posts=True, glow=0); L.chair(-406.9, 6327.6, -70, 0x63bdb8); L.chair(-407.3, 6329.0, -95, 0xd97a8a); L.cooler(-407.6, 6328.3, 100)

# ---- the car park behind the halls: the evening's own, noses together, the marks of somebody showing off
L.car(-243.8, 6232.6, 258, 'mustang #17402a', neon=PINK); L.car(-243.1, 6235.8, 261, 'belair #a3161c'); L.car(-242.0, 6242.2, 257, 'mustang #0c0c0e'); L.car(-232.4, 6230.8, 79, 'belair #7fa9c4'); L.car(-231.8, 6234.0, 77, 'mustang #16243f'); L.car(-230.7, 6240.4, 80, 'w123 #e8e6dc'); L.car(-255.8, 6231.6, 12, 'hiace #2f5f95')
L.flood(-249.2, 6229.0, -40, 7.5, 2, WARM, 8.0, 0.26); L.chair(-252.6, 6233.8, 300, 0xd9a24a); L.chair(-252.4, 6235.2, 260, 0x63bdb8); L.cooler(-253.2, 6234.5, 20); L.boombox(-251.4, 6232.6, -30); L.donut(-256.5, 6243.6, 4.3, 1.6, 0.8); L.burn((-250.5, 6247.0), (-226.0, 6245.2), 0.5)
L.done()
