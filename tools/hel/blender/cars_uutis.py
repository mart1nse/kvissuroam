"""The yard of a parts house and workshop in Vantaa and the two rows of self-service garages beside it. The house moved here in September 2019 and keeps an autumn meet: a Saturday from
ten to two, coffee inside, the bays marked off, the cars set out by model and year. Round the corner, two rows a hundred metres long of pale ribbed metal with roller doors, let by the half
hour all night. Built here (24 Dec 2026): the house's front to its yard (over the map's plain wall) with a lit showroom, two of its six doors up on cars on their lifts and a straight six in
tube above them; cars by their decade along the hedge, coffee and buns, a drifter's tent; in the garages' lane a car under foam, another up on a lift with its new wheels under it.
    <Blender python> tools/hel/blender/cars_uutis.py"""
import math

from tunerlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_uutis', (-4480.0, -3590.0)); R = L.r
deg = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); far = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1])
A, B = (-4503.10, -3580.00), (-4473.05, -3496.80); W = L.T(*A, deg(A, B)); D = deg(A, B); P = lambda u, v: L.xz(W, u, v); at = lambda u, v, rel: (*P(u, v), D + rel); Y = 45.78; TOP = 57.75
GREY, PALE, TRIM = 0x4b515f, 0xbfc5cc, 0x2d3039

# ---- walls with holes in them, sectional doors, rooms that are lit
def skin(T, l, y0, y1, holes, part, col, step=9.0, upright=False):
    """A wall's cladding from u 0 to l; holes [(u0, u1, y0, y1)]; upright: its boards' picture turned, for ribs that run up."""
    U = sorted({0.0, l} | {e for h in holes for e in h[:2]}); E = []
    for a, b in zip(U, U[1:]): n = max(1, round((b - a) / step)); E += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    hold(0.35)
    for a, b in E:
        h = next((h for h in holes if h[0] <= (a + b) / 2 <= h[1]), None)
        for p, q in ((y0, y1),) if h is None else ((y0, h[2]), (h[3], y1)):
            if q - p > 0.02: T.face(part, [(a, 0, p), (b, 0, p), (b, 0, q), (a, 0, q)], lambda u, v, e, c=dim(col, 0.96 + 0.07 * noise(round(a), y0)): dim(c, 0.82) if e < y0 + 0.1 else c, (0, 1, 0), uv=[(p, a), (p, b), (q, b), (q, a)] if upright else [(a, p), (b, p), (b, q), (a, q)])
    hold(1.0)
def door(T, u0, u1, y, dh, col, trim, n=6, panes=0, lit=False):
    F = T.small(); w = u1 - u0; hold(0.7); [T.box('metal', *sorted((e, e + s * 0.1)), 0, 0.05, y - 0.15, y + dh + 0.1, trim, 'bn') for s, e in ((-1, u0), (1, u1))]; T.box('metal', u0, u1, 0, 0.05, y + dh, y + dh + 0.1, trim, 'nwe')
    T.face('metal', [(u0 - 0.08, -0.09, y - 0.15), (u1 + 0.08, -0.09, y - 0.15), (u1 + 0.08, -0.09, y + dh + 0.08), (u0 - 0.08, -0.09, y + dh + 0.08)], dim(col, 0.5), (0, 1, 0))
    for j in range(n): q0, q1 = y + dh * j / n, y + dh * (j + 1) / n; T.box('metal', u0, u1, -0.08, -0.04, q0 + 0.012, q1 - 0.012, dim(col, (0.93 + 0.08 * noise(j, u0)) * (0.9 if j == 0 else 1.0)), 'bnwe')
    hold(0.25 if lit else 0.7)
    for i in range(panes): c = u0 + w * (i + 0.5) / panes; F.box('lamp' if lit else 'glass', c - w * 0.36 / panes, c + w * 0.36 / panes, -0.04, -0.03, y + dh * 3.28 / n, y + dh * 3.74 / n, mixed(0xffdca2, 0xf2b27a, noise(i, u0)) if lit else 0x5a6478, 'nwebt', lit)
    hold(0.7); F.box('metal', u0 + 0.4, u0 + 0.7, -0.04, 0.0, y + 0.3, y + 0.35, STEEL, 'n'); hold(1.0)
def room(T, u0, u1, d, y, h, lo, hi, line, floor=0x9a979c, holes=(), k=0.34, tone=0xf4f1ff):
    """What lies behind holes in a wall: lit back and sides in two colours with a line between, a floor, tubes along the ceiling; holes [(u0, u1, height)]."""
    glow = lambda c, m: (lambda u, v, e: dim(c, m + (1.0 - m) * min(1.0, max(0.0, (e - y) / (h * 0.85))) ** 0.7)); Z = ((0, 1.2, lo, 0.6), (1.2, 1.32, line, 0.7), (1.32, h, hi, 0.68)); n = max(1, round((u1 - u0) / 3))
    for i in range(n): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; [T.face('lamp', [(a, -d, y + p), (b, -d, y + p), (b, -d, y + q), (a, -d, y + q)], glow(c, m), (0, 1, 0), True) for p, q, c, m in Z]
    for e, s in ((u0, 1), (u1, -1)): [T.face('lamp', [(e, a, y + p), (e, b, y + p), (e, b, y + q), (e, a, y + q)], glow(dim(c, 0.92), m), (s, 0, 0), True) for a, b in ((-0.1, -d / 2), (-d / 2, -d)) for p, q, c, m in Z]
    T.face('lamp', [(u0, -0.1, y + h), (u1, -0.1, y + h), (u1, -d, y + h), (u0, -d, y + h)], dim(hi, 0.6), (0, 0, -1), True); T.face('concrete', [(u0, 0, y), (u1, 0, y), (u1, -d, y), (u0, -d, y)], floor, (0, 0, 1))
    for a, b, t in holes: hold(0.6); [T.box('metal', *sorted((e, e + s * 0.03)), -0.3, 0.05, y - 0.15, y + t + 0.1, TRIM, 'bt') for s, e in ((1, a), (-1, b))]; T.box('metal', a - 0.1, b + 0.1, 0, 0.05, y + t, y + t + 0.1, TRIM, 'n'); T.box('metal', a, b, -0.3, -0.02, y + t - 0.2, y + t, TRIM, 't'); hold(0.15); T.box('lamp', (a + b) / 2 - 0.07, (a + b) / 2 + 0.07, -d + 0.8, -0.9, y + h - 0.16, y + h - 0.1, 0xfbfbff, 't', True); hold(1.0); L.pool3(T, (a + b) / 2, -d * 0.4, y + 0.012, (b - a) * 0.8, d * 0.45, tone, k)
def lamp(T, c, y, k=0.26, r=2.2, col=WARM, halo=True):
    F = T.small(); hold(0.5); F.box('metal', c - 0.24, c + 0.24, 0, 0.24, y + 0.06, y + 0.11, TRIM, ''); hold(0.2); F.box('lamp', c - 0.2, c + 0.2, 0.05, 0.2, y, y + 0.06, mixed(col, 0xffffff, 0.4), 't', True); hold(1.0); L.pool(*L.xz(T, c, 1.2), r, col, k, n=9, oval=1.2, deg=math.degrees(T.a))
    if halo: L.halo(T, c, 0.03, y - 0.4, 1.4, 1.0, col, 0.18, n=9)

# ---- the parts house's front: dark below, pale panels over it, a showroom at its near end, six doors, one row of windows high up
SHOW = (2.6, 17.4, Y, Y + 3.35); DH = 3.75; DOORS = [21.5 + 4.9 * i for i in range(6)]; H = [SHOW] + [(c - 1.85, c + 1.85, Y, Y + DH) for c in DOORS]; l = far(A, B); L.S.off(A, B, 57.6)
skin(W, l, 44.2, Y + 4.75, H, 'panels', GREY); skin(W, l, Y + 4.95, TOP, (), 'panels', PALE, 11.0); hold(0.7); W.box('metal', 0, l, 0, 0.05, Y + 4.73, Y + 4.97, 0xc98fa6, 'n'); W.box('metal', -0.1, l + 0.1, -0.3, 0.12, TOP - 0.1, TOP + 0.2, TRIM, ''); W.box('metal', -0.1, 0.16, -0.3, 0.1, 44.2, TOP, TRIM, 'b')
for i in range(9): c = 46.0 + 4.6 * i; W.box('metal', c - 1.75, c + 1.75, 0, 0.05, Y + 6.3, Y + 7.9, TRIM, 'n'); hold(0.25); [W.box('lamp' if (i * 5 + j) % 7 in (1, 2, 4) else 'glass', c - 1.65 + 1.12 * j, c - 1.65 + 1.12 * j + 1.04, 0.05, 0.06, Y + 6.4, Y + 7.8, 0xf6cf98 if (i * 5 + j) % 7 != 2 else 0xe8b7a4, 'nwebt', (i * 5 + j) % 7 in (1, 2, 4)) for j in range(3)]; hold(0.7)
hold(1.0)
for i, c in enumerate(DOORS):
    if i not in (1, 2): door(W, c - 1.85, c + 1.85, Y, DH, 0x8a97a8, TRIM, panes=4, lit=i in (0, 4))
    L.word(W, c - 1.55, 0.012, Y + DH + 0.22, str(i + 1), 0.5, 0xe6eaee, keep=0.4); lamp(W, c, Y + DH + 0.42, 0.08 if i in (1, 2) else 0.22, halo=i not in (1, 2))
    hold(0.7); W.face('concrete', [(c - 2.0, 0.0, Y), (c + 2.0, 0.0, Y), (c + 2.0, 1.1, L.gy(W, c + 2.0, 1.1) + 0.01), (c - 2.0, 1.1, L.gy(W, c - 2.0, 1.1) + 0.01)], 0x9a968f, (0, 0, 1)); [W.face('concrete', [(c + s * 2.0, 0, Y), (c + s * 2.0, 0, Y - 0.4), (c + s * 2.0, 1.1, L.gy(W, c + s * 2.0, 1.1) - 0.1)], 0x8a8680, (s, 0, 0)) for s in (-1, 1)]; hold(1.0)

# ---- a straight six over the doors: head and plugs, bores, pistons each at its own height, rods, the crank
hold(0.6); a, b = 22.6, 40.4; c0 = 31.5; W.box('metal', a, b, 0, 0.16, Y + 5.2, Y + 11.5, 0x23262f, 'n'); hold(1.0); y = Y + 6.75; v = 0.24; F = W.small()
for i in range(6):
    u = c0 + (i - 2.5) * 2.5; t = math.radians(24 + (0, 240, 120, 120, 240, 0)[i]); q, e = math.cos(t), 0.42 * math.sin(t); p = y + 2.02 + 0.5 * q; k = y + 0.35 + 0.42 * q
    [L.tube(W, [(u + s * 0.78, v, y + 1.05), (u + s * 0.78, v, y + 3.45)], 0xcfd2ee, 0.02) for s in (-1, 1)]; L.tube(W, [(u - 0.68, v, p), (u - 0.68, v, p + 0.78), (u + 0.68, v, p + 0.78), (u + 0.68, v, p), (u - 0.68, v, p)], PINK, 0.036, 5); L.tube(W, [(u - 0.66, v, p + 0.56), (u + 0.66, v, p + 0.56)], PINK, 0.016)
    L.tube(W, [(u, v, p + 0.26), (u + e, v, k)], CYAN, 0.036, 5); L.tube(W, [(u + 0.13 * math.cos(g), v, p + 0.26 + 0.13 * math.sin(g)) for g in (math.pi * j / 4 for j in range(9))], CYAN, 0.018); L.tube(W, [(u - 1.25, v, y + 0.35), (u - 0.62, v, y + 0.35), (u - 0.5, v, k), (u + 0.5, v, k), (u + 0.62, v, y + 0.35), (u + 1.25, v, y + 0.35)], 0x8fb8ff, 0.026)
    L.tube(W, [(u, v, y + 4.35), (u, v, y + 3.62)], AMBER, 0.03 if i else 0.045, 5); L.halo(W, u, 0.18, p + 0.35, 1.35, 0.95, PINK, 0.2, n=10)
    if i in (0, 3): [L.tube(W, [(u + 0.12 * math.cos(g), v, y + 3.5 + 0.1 * math.sin(g)), (u + 0.42 * math.cos(g), v, y + 3.42 + 0.34 * math.sin(g))], AMBER, 0.014) for g in (math.pi * (1.12 + 0.19 * j) for j in range(5))]; L.halo(W, u, 0.19, y + 3.4, 0.95, 0.7, AMBER, 0.45, n=10)
L.tube(W, [(c0 - 7.3, v, y + 3.45), (c0 - 7.3, v, y + 3.95), (c0 - 6.9, v, y + 4.2), (c0 + 6.9, v, y + 4.2), (c0 + 7.3, v, y + 3.95), (c0 + 7.3, v, y + 3.45), (c0 - 7.3, v, y + 3.45)], VIOLET, 0.036, 5); L.word(W, c0, 0.2, Y + 5.45, 'SUORA KUUTONEN', 0.82, 0xffc27a, 'lamp', lit=True, keep=0.2); L.halo(W, c0, 0.18, Y + 5.8, 5.4, 0.8, AMBER, 0.12)

# ---- behind doors 2 and 3: two lifts, a car on each, benches along the back
room(W, 23.9, 34.0, 9.0, Y, 4.6, 0x6f7f92, 0xc3bfc6, 0xd9a86a, holes=[(c - 1.85, c + 1.85, DH) for c in DOORS[1:3]]); [L.pool(*P(c, 2.0), 4.2, 0xf6f0ff, 0.17, oval=0.95, deg=D) for c in DOORS[1:3]]
for c, h, what, rel, col in ((DOORS[1], 1.75, 'e30 ~b9bdc1', 0, 0x3f7fc0), (DOORS[2], 0.62, 'e36 #b01217', 180, 0xd08a3a)): L.lift(W, c, -4.4, Y, h, col, tall=3.4); x, z = P(c, -4.3); L.car(x, z, D + rel, what, lift=h + Y - M.ground(x, z))
F = W.small(); hold(0.5); W.box('wood', 27.3, 30.4, -8.9, -8.25, Y + 0.86, Y + 0.92, WOOD, ''); W.box('metal', 27.3, 30.4, -8.98, -8.95, Y + 1.5, Y + 2.7, 0x5f7f8f, 'n'); [F.bar('metal', (27.5 + 0.21 * j, -8.92, Y + 2.55), (27.5 + 0.21 * j, -8.92, Y + 2.3 - 0.09 * (j % 4)), 0.04, 0.02, (0xd6d8dc, 0xd07a3a, 0x33343b)[j % 3]) for j in range(14)]
F.lathe('paint', DOORS[1] + 0.2, -3.6, [(0.2, Y), (0.2, Y + 0.5), (0.05, Y + 0.55), (0.04, Y + 1.15), (0.3, Y + 1.3)], 0x6f8f72, 10, cap=False); hold(1.0); L.cabinet(W, 28.95, -2.0, Y, 0xc8453e); L.shelf(W, 32.6, -8.6, Y, 1.8, 2.2); L.shelf(W, 25.2, -8.6, Y, 1.8, 2.2, what='boxes'); L.tyrer(W, 29.1, -6.6, Y, 0x5f86b0)

# ---- the showroom: panes between dark bars, wheels on the wall, an engine on its plinth, the coffee's own light word
room(W, SHOW[0], SHOW[1], 4.8, Y, 3.6, 0x8a7f92, 0xd8cdc6, 0xc98fa6, floor=0xb5a89c, k=0.0); F = W.small(); hold(0.6)
for i in range(9): u = 2.6 + 14.8 * i / 8; W.box('metal', u - 0.045, u + 0.045, -0.1, 0.04, Y, Y + 3.35, TRIM, 'bt')
W.box('metal', 2.5, 17.5, -0.1, 0.06, Y - 0.12, Y + 0.06, TRIM, ''); W.box('metal', 2.6, 12.0, -0.08, 0.02, Y + 2.5, Y + 2.56, TRIM, ''); W.box('metal', 2.2, 17.8, 0, 1.6, Y + 3.4, Y + 3.66, TRIM, ''); hold(0.15); [W.box('lamp', 2.6 + 3.8 * i, 5.8 + 3.8 * i, 0.9, 1.0, Y + 3.36, Y + 3.4, 0xffe6c0, 't', True) for i in range(4)]; [W.box('lamp', 3.0 + 3.6 * i, 5.6 + 3.6 * i, -2.5, -2.4, Y + 3.5, Y + 3.55, 0xfff3e0, 't', True) for i in range(4)]; hold(1.0)
[L.pool(*P(4.4 + 3.8 * i, 1.6), 2.9, 0xffe2b8, 0.22, oval=1.1, deg=D) for i in range(4)]; L.word(W, 10.0, 1.605, Y + 3.75, 'OSAT JA KORJAAMO', 0.62, 0xffe9c8, 'lamp', lit=True, keep=0.2); L.halo(W, 10.0, 1.58, Y + 4.05, 5.6, 0.8, WARM, 0.18)
L.rimwall(W, 5.3, -4.78, Y + 1.15, 5, 2); L.neon(W, 14.7, -4.78, Y + 2.35, 'KAHVI', 0.5, PINK, halo=0.2); hold(0.4); W.box('wood', 13.0, 16.6, -4.0, -3.4, Y, Y + 1.05, 0x9a7a62, 'b'); W.box('wood', 12.9, 16.7, -4.05, -3.3, Y + 1.05, Y + 1.1, 0xc9ab8a, ''); W.box('paint', 8.6, 11.0, -2.4, -1.2, Y, Y + 0.3, 0xe6e0dc, 'b')
def six(F, u, v, y, k=1.0):
    """An engine of six in a row, its length along u."""
    q = lambda a, b, c: (u + a * k, v + b * k, y + c * k); F.bar('metal', q(-0.42, 0, 0.34), q(0.42, 0, 0.34), 0.3 * k, 0.36 * k, 0x9aa1a8); F.bar('metal', q(-0.45, 0.02, 0.6), q(0.45, 0.02, 0.6), 0.24 * k, 0.18 * k, 0xc9ccd2); F.bar('paint', q(-0.4, 0.02, 0.705), q(0.4, 0.02, 0.705), 0.1 * k, 0.03 * k, 0x3a3f4b); F.bar('metal', q(-0.36, 0, 0.1), q(0.3, 0, 0.1), 0.26 * k, 0.16 * k, 0x7c8088)
    [F.tube('metal', [q(-0.36 + 0.145 * i, 0.12, 0.58), q(-0.36 + 0.145 * i, 0.3, 0.64), q(-0.36 + 0.145 * i, 0.4, 0.5)], 0.03 * k, 0xd9dce0, 5) for i in range(6)]; F.tube('metal', [q(-0.42, 0.42, 0.48), q(0.42, 0.42, 0.48)], 0.07 * k, 0xd9dce0, 7)
    [F.tube('metal', [q(-0.36 + 0.145 * i, -0.12, 0.5), q(-0.34 + 0.13 * i, -0.28, 0.42), q(-0.05, -0.34, 0.1)], 0.022 * k, 0xb48a6a, 4) for i in range(6)]; [F.tube('metal', [q(-0.47, b, c), q(-0.52, b, c)], r * k, 0x4a4c55, 9) for b, c, r in ((0.0, 0.18, 0.11), (0.12, 0.4, 0.07), (-0.1, 0.44, 0.06))]
six(F, 9.8, -1.8, Y + 0.32, 1.35); hold(0.4)
for i in range(2): F.box('sheet', 4.2 + 1.7 * i, 5.6 + 1.7 * i, -1.5, -0.8, Y + 0.05, Y + 0.42, (0x8f6f8a, 0x6f8f9a)[i], 'b'); F.box('sheet', 4.2 + 1.7 * i, 5.6 + 1.7 * i, -1.65, -1.45, Y + 0.05, Y + 0.85, (0x8f6f8a, 0x6f8f9a)[i], 'b')
hold(0.7)
for j in range(3): W.box('concrete', 13.6 - 0.1 * j, 15.7 + 0.1 * j, 0, 0.32 * (j + 1), Y - 0.14 * (j + 1) - 0.4, Y - 0.14 * j, 0x9c9891, 'bn')          # (steps to the door)
hold(1.0)

# ---- the meet along the hedge: bays in pale lines, cars by their decade, noses to the drive, bonnets up where somebody asked
def hood(x, z, dg, what, col, prof, half, up=60):
    """A car with its bonnet open on its prop, a straight six lying in the dark over the shut one; prof: the bonnet's own line [(forward, height)], nose to hinge."""
    L.car(x, z, dg, what); T = L.T(x, z, dg); F = T.small(); G = lambda q: L.gy(T, 0, q); f0, f1 = prof[0][0], prof[-1][0]; hold(0.5)
    def H(q): return next((b + (e - b) * (a - q) / (a - c) for (a, b), (c, e) in zip(prof, prof[1:]) if c <= q <= a), prof[-1][1])
    e = lambda q: G(q) + H(q) + 0.03; S = [f0 + (f1 - f0) * i / 4 for i in range(5)]
    for p, q in zip(S, S[1:]): F.face('metal', [(-half, p, e(p)), (half, p, e(p)), (half, q, e(q)), (-half, q, e(q))], 0x24232a, (0, 0, 1)); [F.face('paint', [(s * half, p, e(p) - 0.05), (s * half, q, e(q) - 0.05), (s * half, q, e(q) + 0.015), (s * half, p, e(p) + 0.015)], dim(col, 0.8), (s, 0, 0)) for s in (-1, 1)]
    p, q = f0 - 0.2, f1 + 0.18; F.box('metal', -half * 0.75, half * 0.75, f0 - 0.15, f0 - 0.05, e(f0 - 0.1), e(f0 - 0.1) + 0.06, 0x3a3a42, 'b'); F.bar('metal', (0.02, p, e(p) + 0.05), (-0.02, q, e(q) + 0.05), 0.22, 0.12, 0xb9bec4); F.bar('paint', (0.02, p - 0.04, e(p) + 0.12), (-0.02, q + 0.04, e(q) + 0.12), 0.11, 0.02, 0x2f323b)
    [F.tube('metal', [(-0.08, p + (q - p) * (i + 0.5) / 6, e(p + (q - p) * i / 6) + 0.08), (-0.27, p + (q - p) * (i + 0.5) / 6, e(p + (q - p) * i / 6) + 0.09), (-0.36, p + (q - p) * (i + 0.5) / 6, e(p + (q - p) * i / 6) + 0.03)], 0.024, 0xc9ccd2, 4) for i in range(6)]; F.tube('metal', [(-0.38, p, e(p) + 0.05), (-0.38, q, e(q) + 0.05)], 0.055, 0xc9ccd2, 7); F.tube('paint', [(-0.38, p, e(p) + 0.05), (-0.3, f0 - 0.14, e(f0) + 0.07), (0.3, f0 - 0.2, e(f0 - 0.2) + 0.06)], 0.045, 0x2b2a31, 6)
    F.box('paint', 0.3, 0.52, f0 - 0.45, f0 - 0.22, e(f0 - 0.3) - 0.02, e(f0 - 0.3) + 0.11, 0x2f3039, 'b'); F.box('paint', half - 0.34, half - 0.1, f1 + 0.1, f1 + 0.28, e(f1 + 0.2) - 0.02, e(f1 + 0.2) + 0.1, 0x33343c, 'b'); F.lathe('paint', -half + 0.13, f1 + 0.3, [(0.06, e(f1 + 0.3)), (0.06, e(f1 + 0.3) + 0.08), (0.03, e(f1 + 0.3) + 0.1)], 0xe9e4d2, 7)
    c, s = math.cos(math.radians(up)), math.sin(math.radians(up)); n = f0 - f1; hy = G(f1) + H(f1) + 0.045; Q = lambda t, o: (f1 + 0.02 + n * t * c - o * s, hy + n * t * s + o * c); bow = lambda t: 0.025 * math.sin(math.pi * t); under = mixed(dim(col, 0.7), 0x9aa1a8, 0.25)
    for o, k in ((0.0, 1), (-0.035, -1)):
        for i in range(3): (a, b), (p, q) = Q(i / 3, o + bow(i / 3)), Q((i + 1) / 3, o + bow((i + 1) / 3)); F.face('paint', [(-half, a, b), (half, a, b), (half, p, q), (-half, p, q)], col if k > 0 else under, (0, -k * s, k * c))
    for g in (-1, 1): (a, b), (p, q), (r, t), (k, l) = Q(0, 0), Q(1, 0), Q(1, -0.035), Q(0, -0.035); F.face('paint', [(g * half, a, b), (g * half, p, q), (g * half, r, t), (g * half, k, l)], dim(col, 0.8), (g, 0, 0))
    (p, q), (r, t) = Q(1, 0), Q(1, -0.035); F.face('paint', [(-half, p, q), (half, p, q), (half, r, t), (-half, r, t)], dim(col, 0.9), (0, c, s)); [F.bar('paint', (a, *Q(0.08, -0.045)), (b, *Q(0.92, -0.045)), 0.05, 0.03, dim(under, 0.75)) for a, b in ((-half * 0.8, -0.1), (half * 0.8, 0.1))]
    F.bar('metal', (half - 0.06, f0 - 0.35, e(f0 - 0.35)), (half - 0.12, *Q(0.62, -0.04)), 0.014, 0.014, 0xd9dcdf); hold(1.0); return T
PROF = dict(e30=([(1.98, 0.70), (1.8, 0.765), (1.4, 0.825), (0.86, 0.875)], 0.7), e36=([(1.95, 0.66), (1.66, 0.73), (1.26, 0.80), (0.88, 0.87)], 0.66), m3=([(2.0, 0.73), (1.77, 0.80), (1.37, 0.89), (0.82, 0.96)], 0.68))
ROW = ['e30 #e9e9e4', 'e30 #1a1b1e+', '', 'e30 ~b9bdc1', '', 'e36 #e3ab12', 'e36 #5a2f94+', '', 'e36 #e9e9e6', '', 'm3 silver', 'm3 bmwred+', '', 'f31 cyan']; U0, ST = 11.6, 2.95
for i, c in enumerate(ROW):
    u = U0 + ST * (i + 0.5); x, z, d = at(u, 18.3 + R.uniform(-0.25, 0.2), 180 + R.uniform(-2.2, 2.2)); id = c.rstrip('+').split(' ')
    if c.endswith('+'): hood(x, z, d, ' '.join(id), {'#1a1b1e': 0x1a1b1e, '#5a2f94': 0x5a2f94, 'bmwred': 0xa60f18}[id[1]], *PROF[id[0]])
    elif c: L.car(x, z, d, c)
for i in range(len(ROW) + 1): L.lane([P(U0 + ST * i, 15.7), P(U0 + ST * i, 20.6)], 0.1, 0xe9e2f0)
def stake(u, v, text, col):
    """A little board on a stake: a decade."""
    T = L.T(*at(u, v, 180)); F = T.small(); y = L.gy(T); hold(0.55); F.box('wood', -0.025, 0.025, -0.02, 0.02, y - 0.1, y + 1.0, WOOD, 'b'); F.box('paint', -0.52, 0.52, 0.02, 0.045, y + 0.72, y + 1.06, 0xf3efe6, ''); F.box('paint', -0.52, 0.52, 0.045, 0.05, y + 0.72, y + 0.765, col, 'n'); L.word(F, 0, 0.055, y + 0.83, text, 0.15, 0x3a3548, keep=0.5); hold(1.0)
for u, w, c in ((U0 + ST * 2.5, '80-LUKU', PINK), (U0 + ST * 7.5, '90-LUKU', AMBER), (U0 + ST * 9.5, '2000', CYAN), (U0 + ST * 12.5, '2010', LIME)): stake(u, 15.5, w, c)
L.bunting([P(10.6, 21.2), P(24.0, 21.4), P(38.0, 21.4), P(53.2, 21.2)], 3.1, (PINK, WHITE, AMBER, 0x9fd8d2)); L.chair(*at(U0 + ST * 2.2, 17.6, 150), 0x5f9ea8); L.chair(*at(U0 + ST * 2.75, 18.2, 215), 0xc97a8a); L.cooler(*at(U0 + ST * 2.5, 19.3, 10)); L.chair(*at(U0 + ST * 7.5, 17.8, 170), 0xd9a24a); L.cones([P(U0 + ST * 4.5 - 0.5, 16.4), P(U0 + ST * 4.5 + 0.6, 16.5), P(U0 + ST * 12.5, 17.0)])
for u, c, r in ((54.6, 'm3 white', 0), (60.6, 'e30 #b01217', 3), (63.6, 'f31 black', -2)): L.car(*at(u, 3.2, r), c)
[L.lane([P(53.2 + 2.95 * i, 0.6), P(53.2 + 2.95 * i, 5.4)], 0.1, 0xe9e2f0) for i in range(8)]

# ---- coffee before the showroom: the big urn, cups, buns on a tray, a bench, bulbs over it
T = L.T(*at(8.4, 4.3, 0)); L.gazebo(*at(8.4, 4.3, 0), 3.4, 0xd9a0ae, side=None); F = T.small(); y = L.gy(T); hold(0.5); T.box('sheet', -1.25, 1.25, -0.4, 0.4, y + 0.05, y + 0.78, 0xf1ebe0, 'b'); T.box('sheet', -1.27, 1.27, -0.42, 0.42, y + 0.78, y + 0.8, 0xc98fa6, 'b'); t = y + 0.8
F.lathe('metal', -0.75, -0.02, [(0.2, t), (0.2, t + 0.05), (0.17, t + 0.07), (0.18, t + 0.52), (0.15, t + 0.58), (0.05, t + 0.61), (0.05, t + 0.65), (0.0, t + 0.66)], 0xd9dce0, 14, cap=False); F.tube('metal', [(-0.75, 0.16, t + 0.14), (-0.75, 0.26, t + 0.14), (-0.75, 0.27, t + 0.09)], 0.018, 0x2b2a31, 5); [F.tube('metal', [(-0.75 + s * 0.18, -0.02, t + 0.36), (-0.75 + s * 0.24, -0.02, t + 0.4), (-0.75 + s * 0.18, -0.02, t + 0.46)], 0.012, 0x2b2a31, 4) for s in (-1, 1)]
for i in range(9): u, w = -0.35 + 0.1 * (i % 5), -0.2 + 0.11 * (i // 5); n = 1 + (i * 7) % 4; F.lathe('paint', u, w, [(0.03, t), (0.04, t + 0.08 + 0.02 * n), (0.032, t + 0.08 + 0.02 * n)], (0xf4efe6, 0xe9b6bf, 0xf4efe6)[i % 3], 7, cap=False)
F.box('metal', 0.3, 0.95, -0.25, 0.2, t, t + 0.02, 0x8f959c, 'b'); [F.lathe('paint', 0.38 + 0.125 * (i % 5), -0.16 + 0.14 * (i // 5), [(0.055, t + 0.02), (0.058, t + 0.045), (0.035, t + 0.07), (0.0, t + 0.072)], (0xc98a4a, 0xb8763a, 0xd49a5a)[i % 3], 7, cap=False) for i in range(13) if i not in (4, 9)]; F.lathe('paint', 1.1, 0.1, [(0.05, t), (0.05, t + 0.18), (0.03, t + 0.24)], 0xf6f3ec, 8); F.lathe('paint', -0.35, 0.22, [(0.05, t), (0.055, t + 0.1), (0.05, t + 0.1)], 0x5f9ea8, 8)
hold(1.0); L.solid(T, -1.27, 1.27, -0.42, 0.42, t); L.picnic(*at(13.4, 4.2, 84)); L.chair(*at(5.7, 4.6, 25), 0x5f9ea8); L.chair(*at(5.2, 3.2, 330), 0xc97a8a); L.reel(*P(11.4, 5.6)); L.rubbish(*P(16.4, 2.3)); L.aframe(*at(4.2, 6.4, -28), [('KAHVI', 0.17, PINK), ('PULLA', 0.13, WHITE), ('KLO 10', 0.13, AMBER)]); L.lights([P(2.6, 6.2), P(10.0, 6.4), P(17.4, 6.2)], h=3.7, sag=0.45); L.pool(*P(8.4, 4.4), 3.6, WARM, 0.24, oval=1.3, deg=D)
q = P(11.4, 5.6); T = L.T(*q); F = T.small(); y = L.gy(T) + 0.72; [F.lathe('paint', a, b, [(0.035, y), (0.042, y + 0.09), (0.034, y + 0.085), (0.03, y + 0.07)], c, 7) for a, b, c in ((0.3, 0.1, 0xe8e4dc), (0.12, 0.36, 0xd97a9c), (-0.3, -0.2, 0x5f9ea8))]
L.rims(*at(18.4, 0.65, 0), 4, 0xe7c25a); L.rims(*at(19.15, 0.6, 0), 3, 0xd9dce0, 8); L.tyres(*P(24.05, 0.7), 5); L.jack(*at(29.0, 1.6, 40)); L.drums(*at(34.0, 0.5, 0), 2); L.engine(*at(43.6, 1.2, 20)); L.pallets(*at(48.9, 0.9, 0), 7); L.pallets(*at(50.3, 0.95, 4), 3)

# ---- the way in under a banner; the drifter's tent at the row's near end
L.banner(P(-1.6, 4.9), P(-1.6, 14.7), 4.75, 'SYYSTREFFIT', 0.72, 0xf4f0e6, 0xb0407f, sag=0.2)
x, z, d = at(5.6, 17.1, 180); L.tent(x, z, d, 4.6, 6.0, col=0x3a3f52, trim=0xe58a5a, name='LUISU'); T = L.T(x, z, d); L.car(*L.xz(T, 0.1, 0.35), d + 1.5, 'e36d #ef5a1e'); L.tyres(*L.xz(T, 2.75, 2.2), 6); L.tyres(*L.xz(T, 2.95, 1.5), 4); L.tyres(*L.xz(T, 2.7, 0.8), 5); L.cans(*L.xz(T, -1.7, 1.6), d + 70, 3); L.jack(*L.xz(T, -2.9, 2.4), d + 40); L.chair(*L.xz(T, -3.1, 1.2), d + 10, 0x8f7ab8)
L.burn(P(-3.0, 9.0), P(17.0, 9.8), 0.9); L.burn(P(34.0, 11.0), P(50.0, 10.0), -0.7, dark=0.5)

# ---- the self-service garages: two rows of pale ribs along a lane, a roller door every five metres and a half, a number by each
RIB, RIB2 = 0xc6cacd, 0xd2cfc8; YG = 41.5; GH = 3.3; no = 0; STAIN = (0xe9b6bf, 0xb9d8d6, 0xe6cfa6, 0xc9bfe2)
def row(a, b, col, n, first, open_=(), pad=0.0):
    """A stretch of a row from a to b (left to right from the lane) with n doors; open_: which of them are up."""
    l = far(a, b); T = L.T(*a, deg(a, b)); w = (l - 2 * pad) / n; C = [pad + w * (i + 0.5) for i in range(n)]; L.S.off(a, b, 50.5); skin(T, l, YG - 0.5, 46.1, [(c - 1.5, c + 1.5, YG, YG + GH) for c in C], 'boards', col, 6.0, True); skin(T, l, 46.1, 50.5, (), 'boards', dim(col, 1.03), 12.0, True); hold(0.7)
    T.box('metal', 0, l, 0, 0.06, 46.02, 46.2, 0x8f9aa6, 'n'); T.box('metal', 0, l, -0.3, 0.08, 50.35, 50.62, 0x6f7a86, ''); T.box('concrete', 0, l, 0, 0.03, YG - 0.5, YG + 0.02, 0x8f8b86, 'nb'); [T.box('metal', e - 0.06, e + 0.06, -0.75, 0.05, YG - 0.5, 50.6, 0x8f9aa6, 'bt') for e in (0, l) if n < 9]; hold(1.0); F = T.small()          # (the short blocks stand half a metre forward: their ends)
    for i, c in enumerate(C):
        k = first + i; k += (k >= 14) + (k >= 17)          # (two numbers nobody wants on a door)
        if i not in open_: door(T, c - 1.5, c + 1.5, YG, GH, (0xa7b0ba, 0xb4b3b8, 0x9da9b6)[(i * 5 + first) % 3], 0x6f7a86, n=5)
        F.box('paint', c + 1.72, c + 2.2, 0, 0.03, YG + 2.0, YG + 2.44, STAIN[(i + first) % 4], 'n'); L.word(F, c + 1.96, 0.035, YG + 2.11, str(k), 0.22, 0x33363f, keep=0.6)
        if i % 3 == 1 or i in open_: lamp(T, c, YG + GH + 0.35, 0.07 if i in open_ else 0.2, 2.4, 0xfff0dc, halo=i not in open_)
    return T, C
N1, CN = row((-4520.25, -3644.90), (-4505.30, -3650.20), RIB, 3, 1, (0, 2)); N2, C2 = row((-4505.50, -3650.75), (-4427.20, -3678.60), RIB, 15, 4); row((-4427.00, -3678.05), (-4412.05, -3683.35), RIB, 3, 19)
row((-4400.80, -3671.35), (-4415.75, -3666.01), RIB2, 3, 22); S2, C4 = row((-4415.55, -3665.45), (-4479.70, -3642.60), RIB2, 12, 25); S1, C5 = row((-4479.90, -3643.14), (-4494.85, -3637.80), RIB2, 3, 37)
hold(0.6); N1.box('metal', 1.2, 14.7, 0.08, 0.2, 46.75, 48.75, 0x23262f, ''); hold(1.0); L.neon(N1, 5.6, 0.2, 47.3, 'AUTOTALLIT', 1.0, CYAN, font='sans', halo=0.14); [L.word(N1, 12.3, 0.205, e, w, h, k, 'lamp', lit=True, keep=0.2) for w, e, h, k in (('24 H', 47.75, 0.62, 0xffe0b0), ('30 MIN', 47.1, 0.36, 0xf0b8cb))]

# ---- number 1: a car under foam that runs out to the drain; its washer, lance, bucket
dN = math.degrees(N1.a); c = CN[0]; room(N1, c - 1.95, c + 1.95, 8.0, YG, 4.0, 0x9fb4c4, 0xe3e4ea, 0x7fb8c4, floor=0xb4bcc4, holes=[(c - 1.5, c + 1.5, GH)], k=0.42, tone=0xeaf4ff); L.pool(*L.xz(N1, c, 2.0), 4.4, 0xeaf4ff, 0.15, oval=0.9, deg=dN)
x, z = L.xz(N1, c, -3.2); L.car(x, z, dN, 'civic #22252a', lift=YG - M.ground(x, z)); T = L.T(x, z, dN); F = T.small(); FOAM = (0xf4f6fa, 0xdfe5f0, 0xeee4ee); froth = lambda f, pts, n, lo, hi: f.face('lamp', pts, lambda u, v, e: mixed(0xa3afc6, FOAM[int(3 * noise(round(u * 7), round(v * 7))) % 3], min(1.0, max(0.0, (e - lo) / (hi - lo)))), n, True)
TOPL = [(1.9, 0.68), (1.5, 0.755), (1.1, 0.83), (0.8, 0.885), (0.5, 1.03), (0.1, 1.24), (-0.4, 1.295), (-0.9, 1.29), (-1.3, 1.235), (-1.7, 0.94)]          # (the car's own back from bonnet to tail, foam a hand thick on it)
hold(0.5)
for i, ((a, p), (b, q)) in enumerate(zip(TOPL, TOPL[1:])):
    w0, w1 = (0.62 if a > 0.6 else 0.5) + 0.1 * noise(i, 1), (0.62 if b > 0.6 else 0.5) + 0.1 * noise(i + 1, 1)
    for s0, s1 in ((-1, -0.33), (-0.33, 0.33), (0.33, 1)):
        if (i * 3 + round(s0 * 3)) % 7 == 1: continue
        h0, h1 = 0.045 + 0.03 * noise(i, s0), 0.045 + 0.03 * noise(i + 1, s1); froth(F, [(s0 * w0, a, YG + p + h0 * (1 - abs(s0) * 0.5)), (s1 * w0, a, YG + p + h0 * (1 - abs(s1) * 0.5)), (s1 * w1, b, YG + q + h1 * (1 - abs(s1) * 0.5)), (s0 * w1, b, YG + q + h1 * (1 - abs(s0) * 0.5))], (0, 0, 1), YG + min(p, q) - 0.12, YG + max(p, q) + 0.07)
    for s in (-1, 1):
        if i % 2 == 0: g = 0.3 + 0.35 * noise(i, s); froth(F, [(s * w0, a, YG + p + 0.03), (s * w1, b, YG + q + 0.03), (s * 0.87, (a + b) / 2, YG + max(0.35, min(p, q) - g))], (s, 0, 0.3), YG + 0.2, YG + p + 0.1)
def suds(pts, seed=3):
    """Foam lying on the ground along points (u, v, half width): a tongue with ragged edges, lumpy, and bubbles that stand out of it."""
    f = N1.small(); K = [(*(a[k] + (b[k] - a[k]) * t / 4 for k in range(3)),) for a, b in zip(pts, pts[1:]) for t in range(4)] + [pts[-1]]; g = lambda u, v: max(YG, L.gy(N1, u, v)) if v < 0 else L.gy(N1, u, v) + (YG - L.gy(N1, u, 0)) * max(0.0, 1 - v / 0.25); X = (-1.0, -0.6, 0.0, 0.55, 1.0); Q = []
    for i, (u, v, w) in enumerate(K): e = [w * (0.72 + 0.5 * noise(i, seed + s)) for s in (0, 1)]; Q.append([(a, v, g(a, v) + (0.012 if abs(x) == 1 or i in (0, len(K) - 1) else 0.05 + 0.1 * noise(i * 3 + round(x * 5), seed))) for x in X for a in (u + x * e[x > 0],)])
    for i, (p, q) in enumerate(zip(Q, Q[1:])): [froth(f, [p[j], p[j + 1], q[j + 1], q[j]], (0, 0, 1), min(e[2] for e in (p[0], p[4], q[0], q[4])) - 0.03, min(p[0][2], q[4][2]) + 0.13) for j in range(4)]
    for i in range(12): a = Q[(i * 5 + 2) % len(Q)][1 + i % 3]; k = 0.05 + 0.06 * noise(i, 9); f.lathe('lamp', a[0], a[1], [(k, a[2] - 0.03), (k * 0.85, a[2] + k * 0.4), (k * 0.4, a[2] + k * 0.75), (0, a[2] + k * 0.8)], dim(FOAM[i % 3], 0.96), 6, cap=False)
suds([(c - 0.2, -1.05, 1.1), (c - 0.1, -0.3, 0.85), (c + 0.05, 0.4, 0.62), (c - 0.1, 1.2, 0.75), (c + 0.15, 1.9, 0.42), (c + 0.25, 2.6, 0.5), (c + 0.2, 3.05, 0.2)]); suds([(c + 1.15, 1.6, 0.1), (c + 0.95, 2.1, 0.24), (c + 0.8, 2.6, 0.1)], 7)
f = N1.small(); [(f.face('metal', [(u, 3.0, L.gy(N1, u, 3.0) + 0.02), (u + 1.0, 3.0, L.gy(N1, u + 1.0, 3.0) + 0.02), (u + 1.0, 3.18, L.gy(N1, u + 1.0, 3.18) + 0.02), (u, 3.18, L.gy(N1, u, 3.18) + 0.02)], 0x5a5d66, (0, 0, 1)), [f.face('metal', [(u + k + 0.05, 3.03, L.gy(N1, u, 3.0) + 0.026), (u + k + 0.27, 3.03, L.gy(N1, u, 3.0) + 0.026), (u + k + 0.27, 3.15, L.gy(N1, u, 3.18) + 0.026), (u + k + 0.05, 3.15, L.gy(N1, u, 3.18) + 0.026)], 0x202228, (0, 0, 1)) for k in (0, 0.33, 0.66)]) for u in [0.9 + i for i in range(14)]]
y = YG; f.box('paint', c + 2.0, c + 2.45, 0.35, 0.8, y - 0.1, y + 0.75, 0xe8b23c, 'b'); f.box('metal', c + 2.05, c + 2.4, 0.4, 0.75, y + 0.75, y + 0.82, DARK, 'b'); f.tube('metal', [(c + 2.02, 0.7, y + 0.8), (c + 2.02, 0.8, y + 1.05), (c + 2.42, 0.8, y + 1.05), (c + 2.42, 0.7, y + 0.8)], 0.02, DARK, 4); f.tube('paint', [(c + 2.2, 0.8, y + 0.3), (c + 2.1, 1.3, y - 0.12), (c + 1.5, 1.7, y - 0.14), (c + 1.0, 1.3, y - 0.12), (c + 1.25, 0.8, y - 0.06), (c + 1.6, 1.1, y - 0.12), (c + 1.35, 1.9, y - 0.14)], 0.02, 0x2b2c33, 5)
f.tube('metal', [(c + 1.35, 1.9, y - 0.13), (c + 1.1, 2.6, y - 0.15)], 0.02, 0xd9dce0, 5); L.solid(N1, c + 2.0, c + 2.45, 0.35, 0.8, y + 0.8); f.lathe('paint', c - 1.95, 0.6, [(0.13, y - 0.12), (0.17, y + 0.2), (0.15, y + 0.2), (0.14, y + 0.12)], 0x5f9ea8, 10); f.tube('paint', [(c - 2.0 + 0.24 * math.cos(math.pi * i / 6), 0.1, y + 1.6 + 0.24 * math.sin(math.pi * i / 6)) for i in range(13)], 0.05, 0xc85a6a, 6)

# ---- number 3: a hatchback up on a two post lift, its new wheels set out under it, a friend's chair, a machine that hums by the wall
c = CN[2]; room(N1, c - 1.95, 15.1, 8.0, YG, 4.4, 0x8a86a2, 0xd6d0d2, 0xe0a86a, holes=[(c - 1.5, c + 1.5, GH)], k=0.4, tone=0xfff4e6); L.pool(*L.xz(N1, c, 2.0), 4.2, 0xfff4e6, 0.15, oval=0.9, deg=dN); L.lift(N1, c, -3.6, YG, 1.55, 0xc8453e, wide=2.95, tall=3.3); x, z = L.xz(N1, c, -3.5); L.car(x, z, dN, 'golf2 #0f4d38', lift=YG - M.ground(x, z) + 1.55)
f = N1.small(); [L.flat(f, u, v, YG, 0.3, 0.2, 0xe7c25a, 8) for u, v in ((c - 0.75, -1.3), (c + 0.1, -1.0), (c + 0.8, -1.4))]; L.wheel(f, c - 1.62, 0.3, YG + 0.2, 0.3, 0.2, 0xe7c25a, 8); L.cabinet(N1, c + 1.3, -7.4, YG, 0x5f86b0); L.shelf(N1, c - 0.8, -7.5, YG, 1.8, 2.0, what='boxes'); L.vending(*L.xz(N1, 15.2, 0.5), dN); L.chair(*L.xz(N1, 10.2, 1.7), dN + 160, 0xc97a8a); L.chair(*L.xz(N1, 9.2, 1.2), dN + 200, 0x5f9ea8); L.boombox(*L.xz(N1, 9.8, 0.35), dN); L.tyres(*L.xz(N1, 8.9, 0.5), 4)

# ---- the lane: who waits, whose turn it is, and the marks of leaving
for T, u, v, r_, what in ((S2, 61.4, 3.1, 0, 'e36 #e3ab12'), (S2, 56.6, 3.2, 2, 'golf2 #b01217'), (N2, 27.6, 3.2, -2, 'civic #eeeeea'), (S2, 23.4, 3.1, 1, 'm3 black')): L.car(*L.xz(T, u, v), math.degrees(T.a) + r_, what)
L.tyres(*L.xz(N2, 5.5, 0.5), 5); L.drums(*L.xz(N2, 11.0, 0.5), dN, 2); L.pallets(*L.xz(S2, 45.4, 0.7), math.degrees(S2.a), 5); L.rims(*L.xz(S2, 59.0, 0.6), 0, 4, 0xe9e9ee); L.rubbish(*L.xz(S1, 5.1, 0.5))
L.burn(L.xz(N2, -6.0, 6.8), L.xz(N2, 26.0, 7.6), 1.2, dark=0.42); L.burn(L.xz(N2, 40.0, 8.4), L.xz(N2, 60.0, 7.2), -1.0, dark=0.5); L.donut(*L.xz(N1, -8.0, 14.0), 4.4, 1.3, 0.6)
L.done()
