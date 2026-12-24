"""The round kiosk on the shore road below Kaivopuisto (24 Dec 2026): a little house like a cog, fluted copper gone green over a flat white brim, that everybody calls
the Nut, Mutteri. Riders have met here of an evening for decades. Here is the kiosk as it stands, the map's plain one gone from under it, with a real nut in tube on its
head; its green tables and big parasols on the setts by the boats, helmets on the tables, the motorcycles in a row and mopeds beside them, four old cars at the kerb.
    <Blender python> tools/hel/blender/cars_mutteri.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, WARM, dim, hold, mixed

L = Life('cars_mutteri', (293.0, 11542.0)); C = (292.8, 11545.35)
VERDIGRIS, LEAF, SOOT = 0xb4dcc8, 0x6d9c86, 0x5a5f63


# ---- shapes of its own
def cog(T, r0, r1, n, y0, y1, part, col, lit=False):
    """A fluted drum: n ribs at r1 between hollows at r0; col: (rib, hollow, foot's darker share)."""
    P = lambda a, r, y: (r * math.cos(a), r * math.sin(a), y); w = 2 * math.pi / n
    for i in range(n):
        a = w * i; S = [(a + w * 0.06, r1), (a + w * 0.44, r1), (a + w * 0.56, r0), (a + w * 0.94, r0), (a + w * 1.06, r1)]
        for k, ((p, r), (q, s)) in enumerate(zip(S, S[1:])):
            m = (p + q) / 2; o = (math.cos(m), math.sin(m), 0); c = col[0] if k == 0 else col[1] if k == 2 else mixed(col[0], col[1], 0.6); T.face(part, [P(p, r, y0), P(q, s, y0), P(q, s, y1), P(p, r, y1)], lambda u, v, y, c=c: dim(c, col[2]) if y < y0 + 0.1 else c, o, lit)


def nut(x, z, y, deg, R=0.98, hole=0.52, t=0.34):
    """A nut standing on one of its flats, as tall as a man, its thread inside, a line of light along its edge and one round its hole, on both sides."""
    T = L.T(x, z, deg); n = 24; hexa = lambda a: R * math.cos(math.pi / 6) / math.cos((a % (math.pi / 3)) - math.pi / 6); c = y + R * math.cos(math.pi / 6); hold(0.5)
    A = [2 * math.pi * i / n for i in range(n + 1)]; q = lambda a, r, v: (r * math.sin(a + math.pi / 6), v, c + r * math.cos(a + math.pi / 6))
    for a, b in zip(A, A[1:]):
        m = (a + b) / 2 + math.pi / 6; d = (math.sin(m), 0, math.cos(m))
        for s in (-1, 1): T.face('metal', [q(a, hole, s * t), q(b, hole, s * t), q(b, hexa(b - 1e-6) * 0.93, s * t), q(a, hexa(a + 1e-6) * 0.93, s * t)], 0xb9c4c6, (0, s, 0)); T.face('metal', [q(a, hexa(a + 1e-6) * 0.93, s * t), q(b, hexa(b - 1e-6) * 0.93, s * t), q(b, hexa(b - 1e-6), s * (t - 0.07)), q(a, hexa(a + 1e-6), s * (t - 0.07))], 0xd3dbdb, (d[0], s, d[2]))
        T.face('metal', [q(a, hexa(a + 1e-6), -t + 0.07), q(b, hexa(b - 1e-6), -t + 0.07), q(b, hexa(b - 1e-6), t - 0.07), q(a, hexa(a + 1e-6), t - 0.07)], 0x9fb0b3, d)
        for i in range(4): v0, v1 = -t + 2 * t * i / 4, -t + 2 * t * (i + 1) / 4; T.face('metal', [q(a, hole, v0), q(b, hole, v0), q(b, hole - 0.04, (v0 + v1) / 2), q(a, hole - 0.04, (v0 + v1) / 2)], 0x7f8f94, (-d[0], 0, -d[2])); T.face('metal', [q(a, hole - 0.04, (v0 + v1) / 2), q(b, hole - 0.04, (v0 + v1) / 2), q(b, hole, v1), q(a, hole, v1)], 0x97a5a9, (-d[0], 0, -d[2]))
    hold(1.0)
    for s in (-1, 1): L.tube(T, [q(math.pi / 3 * i, R * 0.88, s * (t + 0.035)) for i in range(7)], CYAN, 0.024); L.tube(T, [q(a, hole + 0.07, s * (t + 0.03)) for a in A[::2]], PINK, 0.018)
    for s in (0, 180): L.halo(L.T(x, z, deg + s), 0, t + 0.01, c, R * 3.0, R * 2.8, CYAN, 0.05)


def table(x, z, deg, seats=2, on=None):
    """A small green table and its folding chairs of slats; on: what lies on it."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); hold(0.6); F.lathe('paint', 0, 0, [(0.4, y + 0.7), (0.41, y + 0.72), (0.4, y + 0.74)], LEAF, 12); [F.bar('metal', (s * 0.26, e * 0.2, y), (-s * 0.22, e * 0.2, y + 0.7), 0.025, 0.025, dim(LEAF, 0.7), 'az') for s in (-1, 1) for e in (-1, 1)]
    for i in range(seats):
        t = T.turn((0, 0), 360 * i / seats + L.r.uniform(-14, 14)); f = t.small(); g = 0.62 + 0.25 * L.r.random()
        for k in range(4): f.box('paint', -0.19, 0.19, g + 0.09 * k, g + 0.07 + 0.09 * k, y + 0.43, y + 0.45, LEAF, '')
        for k in range(2): f.box('paint', -0.19, 0.19, g + 0.39 + 0.02 * k, g + 0.41 + 0.02 * k, y + 0.62 + 0.14 * k, y + 0.72 + 0.14 * k, LEAF, '')
        for s in (-1, 1): f.bar('metal', (s * 0.2, g - 0.02, y), (s * 0.2, g + 0.44, y + 0.88), 0.022, 0.022, dim(LEAF, 0.75), 'az'); f.bar('metal', (s * 0.18, g + 0.42, y), (s * 0.18, g, y + 0.44), 0.022, 0.022, dim(LEAF, 0.75), 'az')
        if i == 0 and on and on != 'cups':                          # (its rider's leather jacket over the back)
            for v, o in ((g + 0.36, -1), (g + 0.52, 1)): f.face('sheet', [(-0.2, v, y + 0.56), (0.2, v, y + 0.56), (0.22, g + 0.44, y + 0.88), (0.09, g + 0.44, y + 0.93), (-0.09, g + 0.44, y + 0.93), (-0.22, g + 0.44, y + 0.88)], 0x9a6a50 if o > 0 else 0x86593f, (0, o, 0.2))
            for s in (-1, 1): f.bar('sheet', (s * 0.22, g + 0.44, y + 0.87), (s * 0.26, g + 0.46, y + 0.48), 0.07, 0.08, 0x8f6048); f.face('sheet', [(s * 0.2, g + 0.36, y + 0.56), (s * 0.2, g + 0.52, y + 0.56), (s * 0.22, g + 0.44, y + 0.88)], 0x86593f, (s, 0, 0))
    hold(1.0)
    if on == 'cups': [F.lathe('paint', u, v, [(0.03, y + 0.74), (0.04, y + 0.83)], 0xf4f0e6, 8) for u, v in ((-0.12, 0.1), (0.14, -0.08))]; F.lathe('paint', 0.02, 0.18, [(0.09, y + 0.74), (0.1, y + 0.755)], 0xf4f0e6, 9); F.tube('paint', [(0.02 + 0.045 * math.cos(q * 0.9), 0.18 + 0.045 * math.sin(q * 0.9), y + 0.78) for q in range(6)], 0.024, 0xb9804a, 5)
    elif on: helmet(*L.xz(T, 0.08, -0.06), y + 0.74, deg + 40, on); F.lathe('paint', -0.2, 0.12, [(0.03, y + 0.74), (0.04, y + 0.83)], 0xf4f0e6, 8)


def helmet(x, z, y, deg, col):
    """An open-faced helmet left on something, its peak to +v."""
    F = L.T(x, z, deg).small(); hold(0.35); R = [(0.115, 0.0), (0.135, 0.06), (0.135, 0.13), (0.105, 0.2), (0.05, 0.24), (0.0, 0.25)]; F.lathe('paint', 0, 0, [(r, y + h) for r, h in R], col, 12); F.lathe('paint', 0, 0, [(0.139, y + 0.085), (0.139, y + 0.105)], CREAM, 12, cap=False); hold(1.0)
    F.face('paint', [(0.11 * math.cos(a), 0.125 + 0.02 * math.sin(a), y + 0.055 + 0.045 * math.sin(a)) for a in [math.pi * i / 4 for i in range(8)]], 0x26262c, (0, 1, 0)); F.bar('paint', (-0.09, 0.15, y + 0.15), (0.09, 0.15, y + 0.15), 0.09, 0.012, dim(col, 0.8))


def shade(x, z, deg, w=3.9, col=CREAM):
    """A big square parasol: its cloth in four slopes with a short fall, ribs under it, a heavy foot."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); a = w / 2; h = 2.35; T.lathe('metal', 0, 0, [(0.42, y - 0.1), (0.42, y + 0.09), (0.04, y + 0.12), (0.035, y + h + 0.75)], 0x8d959a, 10); hold(0.55); Q = [(-a, -a), (a, -a), (a, a), (-a, a)]
    for (p, q), (r, s) in zip(Q, Q[1:] + Q[:1]):
        m = ((p + r) / 2, (q + s) / 2); T.face('sheet', [(p, q, y + h), (r, s, y + h), (0, 0, y + h + 0.75)], col, (m[0], m[1], 4)); T.face('lamp', [(p, q, y + h - 0.02), (r, s, y + h - 0.02), (0, 0, y + h + 0.73)], lambda u, v, e: mixed(0xf3d9b4, 0xb98f74, (y + h + 0.75 - e) / 0.75), (-m[0], -m[1], -4), True); n = 7
        for i in range(n): u0, v0, u1, v1 = p + (r - p) * i / n, q + (s - q) * i / n, p + (r - p) * (i + 1) / n, q + (s - q) * (i + 1) / n; T.face('sheet', [(u0, v0, y + h), (u1, v1, y + h), (u1, v1, y + h - 0.2), ((u0 + u1) / 2, (v0 + v1) / 2, y + h - 0.27), (u0, v0, y + h - 0.2)], dim(col, 0.95), (m[0], m[1], 0))
        F.bar('wood', (0, 0, y + h + 0.68), (p, q, y + h - 0.04), 0.03, 0.03, 0xb08a62, 'az')
    hold(1.0); L.S.post(x, z, 0.4, y + h); L.pool(x, z, 2.4, WARM, 0.28)


def buoy(x, z, deg):
    """The quay's life ring on its post, a short ladder beside it."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); T.bar('metal', (0, 0, y - 0.2), (0, 0, y + 1.9), 0.07, 0.07, 0xc9ccd0, 'az'); F.box('paint', -0.24, 0.24, 0.02, 0.05, y + 0.95, y + 1.6, 0xe7e3da, ''); n = 12
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; F.tube('paint', [(0.3 * math.cos(q), 0.1, y + 1.28 + 0.3 * math.sin(q)) for q in (a, (a + b) / 2, b)], 0.055, 0xf4f0e6 if i % 3 == 2 else 0xe0644a, 6)
    L.S.post(x, z, 0.12, y + 1.9)


# ---- the Nut: its plinth, the lit ring of ribs, the brim, the copper crown
L.S.house(206, C[0], C[1], hide=True, r=12, reach=6); T = L.T(*C, 0); F = T.small(); y = 2.12; n = 19; w = 2 * math.pi / n; hold(0.7)
T.lathe('concrete', 0, 0, [(1.8, y - 0.5), (1.8, y + 0.1), (1.74, y + 0.14), (1.5, y + 0.14)], 0xb3aea6, 24, cap=False); cog(T, 1.56, 1.7, n, y + 0.12, y + 0.95, 'paint', (dim(VERDIGRIS, 0.96), dim(VERDIGRIS, 0.74), 0.8)); T.lathe('metal', 0, 0, [(1.76, y + 0.95), (1.76, y + 1.0), (1.5, y + 1.0)], 0xd6d8d6, 24, cap=False); hold(0.25)
way = math.radians(150)                                                                                                                  # (the hatch looks to the tables and the forecourt)
for i in range(n):
    a = w * i + w * 0.5; away = abs((a - way + math.pi) % (2 * math.pi) - math.pi); r = 1.56; P = lambda q, r, h: (r * math.cos(q), r * math.sin(q), h); o = (math.cos(a), math.sin(a), 0); lit = mixed(0xffe2b4, 0xffd0a0, L.r.random())
    T.face('lamp', [P(a - w / 2, r, y + 1.0), P(a + w / 2, r, y + 1.0), P(a + w / 2, r, y + 2.5), P(a - w / 2, r, y + 2.5)], lambda u, v, q, lit=lit: lit if q < y + 1.5 else mixed(lit, 0xd99a72, 0.6), o, True); e = P(a + w / 2, r + 0.04, 0)
    if away > w * 1.8: hold(0.6); T.bar('metal', (*e[:2], y + 1.0), (*e[:2], y + 2.5), 0.09, 0.09, 0xe9e6dc, 'az'); F.bar('metal', P(a - w / 2, r + 0.03, y + 1.95), P(a + w / 2, r + 0.03, y + 1.95), 0.05, 0.05, 0xe9e6dc, 'az'); hold(0.25)
H = L.T(*C, math.degrees(way) - 90); f = H.small(); hold(0.7); H.box('metal', -0.95, 0.95, 1.3, 1.98, y + 1.0, y + 1.05, 0xc9ccd0, ''); f.box('metal', -0.75, -0.2, 1.36, 1.62, y + 1.05, y + 1.42, 0xb9bcc0, 'b'); f.box('paint', -0.72, -0.23, 1.62, 1.625, y + 1.3, y + 1.38, 0xa8323f, 'n')                             # (its counter, the coffee machine, cups, buns under glass)
for i in range(6): f.lathe('paint', -0.05 + 0.09 * (i % 3), 1.5 + 0.1 * (i // 3), [(0.03, y + 1.05), (0.04, y + 1.05 + (0.3, 0.2, 0.36, 0.14, 0.26, 0.18)[i])], 0xf4f0e6, 7)
f.box('milk', 0.38, 0.85, 1.5, 1.8, y + 1.05, y + 1.3, 0xf6ecd8, 'b'); [f.lathe('paint', 0.47 + 0.14 * i, 1.72, [(0.055, y + 1.3), (0.06, y + 1.34), (0.03, y + 1.37)], 0xb9804a, 8) for i in range(3)]; hold(0.3)
for i, (t, c) in enumerate((('KAHVI', 0xfff0d0), ('PULLA', 0xffd2dc), ('TEE', 0xd2f4f2))): u = (i - 1) * 0.62; f.box('lamp', u - 0.28, u + 0.28, 1.6, 1.63, y + 2.06, y + 2.34, c, 'n', True); L.word(f, u, 1.64, y + 2.14, t, 0.12, 0x6b2f3a, keep=0.4)
hold(0.6); m = 38; R = [(1.5, y + 2.88), (1.9, y + 2.84), (2.45, y + 2.74), (3.05, y + 2.55)]; q = lambda i, r, h: (r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m), h)
for i in range(m):
    o = (math.cos(2 * math.pi * (i + 0.5) / m), math.sin(2 * math.pi * (i + 0.5) / m)); c = 0xf2efe6 if i % 2 else 0xe6e2d8
    for (r0, h0), (r1, h1) in zip(R, R[1:]): T.face('sheet', [q(i, r0, h0), q(i + 1, r0, h0), q(i + 1, r1, h1), q(i, r1, h1)], c, (o[0] * 0.2, o[1] * 0.2, 1))
    T.face('sheet', [q(i, 3.05, y + 2.55), q(i + 1, 3.05, y + 2.55), q(i + 1, 3.05, y + 2.43), q(i, 3.05, y + 2.43)], 0xf2efe6, (*o, 0)); T.face('lamp', [q(i, 1.5, y + 2.5), q(i + 1, 1.5, y + 2.5), q(i + 1, 3.05, y + 2.43), q(i, 3.05, y + 2.43)], lambda u, v, h: mixed(0xffeccc, 0xd8ab8c, min(1, max(0, (math.hypot(u + 0.2, v - 3.35) - 1.5) / 1.5))), (0, 0, -1), True)
cog(T, 1.62, 1.84, n, y + 2.82, y + 4.18, 'paint', (VERDIGRIS, dim(VERDIGRIS, 0.78), 0.84)); T.lathe('metal', 0, 0, [(1.86, y + 4.16), (1.86, y + 4.24), (1.5, y + 4.27), (0.0, y + 4.32)], dim(VERDIGRIS, 0.85), 24); [T.face('paint', [(r * math.cos(w * (i + e)), r * math.sin(w * (i + e)), y + 4.165) for r, e in ((1.5, 0), (1.86, 0), (1.86, 1), (1.5, 1))], dim(VERDIGRIS, 0.6), (0, 0, -1)) for i in range(n)]; T.box('metal', -1.05, -0.45, 0.5, 1.1, y + 4.2, y + 4.75, dim(VERDIGRIS, 0.9)); hold(1.0)
for i in range(26): a = 2 * math.pi * i / 26; hold(0.2); F.lathe('lamp', 2.98 * math.cos(a), 2.98 * math.sin(a), [(0.0, y + 2.32), (0.04, y + 2.37), (0.025, y + 2.43)], mixed(WARM, 0xffffff, 0.2), 5, cap=False); hold(1.0)
nut(C[0] + 0.25, C[1] - 0.3, y + 4.42, 126); T.box('metal', -0.35, 0.85, -0.7, 0.1, y + 4.25, y + 4.44, SOOT, 'b')
for d in (126, 306): t = L.T(*C, d); L.neon(t, 0, 2.2, y + 2.86, 'KAHVI', 0.52, AMBER, font='sans', r=0.022, halo=0.08, solid=mixed(AMBER, 0x4a2440, 0.3)); [t.small().bar('metal', (e, 2.2, y + 2.7), (e, 2.2, y + 3.3), 0.035, 0.035, DARK) for e in (-0.62, 0.62)]
L.pool(*C, 5.2, WARM, 0.34)

# ---- the setts round it: green tables, two big parasols, one folded, bulbs from the brim out to the quay
shade(286.0, 11542.6, 34); shade(298.2, 11550.2, 34)
for x, z, d, k, on in ((284.6, 11544.1, 20, 3, 'cups'), (287.6, 11541.2, 80, 2, 0xc9545a), (296.6, 11551.8, 50, 3, 0xe7e3da), (300.0, 11548.8, 110, 2, 'cups'), (288.6, 11547.4, 15, 2, 0x3f7f86), (291.4, 11550.4, 70, 2, 'cups'), (294.8, 11549.8, 130, 2, None), (287.4, 11545.0, 60, 2, None), (302.0, 11552.2, 30, 2, None)): table(x, z, d, k, on)
G = L.T(290.4, 11548.2, 0).small(); q = L.gy(L.T(290.4, 11548.2, 0)); G.lathe('metal', 0, 0, [(0.3, q), (0.3, q + 0.08), (0.03, q + 0.1), (0.03, q + 2.6)], 0xd9d7d2, 8); hold(0.6); G.lathe('sheet', 0, 0, [(0.06, q + 0.95), (0.13, q + 1.05), (0.09, q + 1.2), (0.17, q + 1.55), (0.12, q + 2.4), (0.03, q + 2.7)], 0xeae4d6, 8); hold(1.0); L.S.post(290.4, 11548.2, 0.3, q + 2)
at = lambda a, r=2.95: (C[0] + r * math.cos(math.radians(a)), C[1] + r * math.sin(math.radians(a)))
for a, p in ((150, (283.0, 11547.4)), (100, (290.9, 11553.2)), (10, (302.8, 11548.6))): b = at(a); L.lights([(*b, y + 2.62 - M.ground(*b)), p], h=3.4, posts=(1,), step=0.55, sag=0.4)
buoy(286.3, 11549.9, 34); L.rubbish(289.4, 11541.4, 0x3f6f5e); L.rubbish(296.3, 11546.6, 0x3f6f5e); L.aframe(288.9, 11538.4, 140, [('KAHVI', 0.14, 0xffe2a8), ('PULLA', 0.14, 0xffb9c9), ('3 €', 0.14, 0xf4f0e6)], 0x3f5a50)

# ---- who rode here: the row on the forecourt with one long fork among them, helmets on saddles, two mopeds by themselves
for i, (c, l, h) in enumerate(((0x8f3f46, 0.0, None), (0x3f5f7a, 0.0, 0xd9a24a), (0xc98a3f, 0.45, None), (0x3b3c44, 0.0, None), (0x6f8f72, 0.0, 0xeceae4), (0x7a5a8a, 0.25, None))):
    x, z = 275.2 + 1.55 * i, 11534.7 + 0.42 * i; L.bike(x, z, 74 + L.r.uniform(-5, 5), c, long=l); L.solid(L.T(x, z, 74), -1.0, 1.05 + l, -0.15, 0.3, M.ground(x, z) + 0.95)
    if h: p = L.xz(L.T(x, z, 74), -0.4, 0.11); helmet(*p, M.ground(x, z) + 0.8, 200, h)
L.moped(285.6, 11537.9, 60, 0x4f8fb0); L.moped(286.5, 11538.4, 66, 0xd98a4a); L.pool(279.4, 11536.0, 3.6, WARM, 0.2, oval=1.6, deg=15)
for x, z, d, c in ((276.4, 11538.0, 200, 0x7f8fb8), (277.8, 11538.6, 175, 0xc97a8a)): L.chair(x, z, d, c)
L.boombox(279.2, 11538.6, 170); L.lights([(273.6, 11532.0), (283.6, 11539.9)], h=3.6, step=0.6)

# ---- the kerb on the sea's side, four of its bays taken
for x, z, c in ((276.2, 11520.7, 'belair #7fa9c4'), (281.6, 11524.4, 'mustang #8f1216'), (296.6, 11535.4, 'kupla #e4dfcf'), (306.6, 11542.5, 'amazon #9fb6c4')): L.car(x, z, 305.8 + L.r.uniform(-1, 1), c)
L.done()
