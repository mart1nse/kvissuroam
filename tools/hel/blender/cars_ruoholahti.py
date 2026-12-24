"""Ruoholahdentori, where Finland's organised cruising began (24 Dec 2026). On 2 July 1982 some fifty cars met at a fuel station on Porkkalankatu with a lorry park
beside it, and the first Friday of the month stayed the night for it. The station and the lorries are gone and offices stand round a paved square now; what is built
is the memory of them on that square: a forecourt as they were, its roof spread like wings over an island of three pumps with lit crowns, a little station lit from inside,
a sign that says 1982, an old lorry with its side let down where people sat, and the American cars and the Finnish ones that queued till nobody could buy petrol.
    <Blender python> tools/hel/blender/cars_ruoholahti.py"""
import math
from contextlib import contextmanager
from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, WARM, WHITE, dim, hold, mixed

L = Life('cars_ruoholahti', (-1727.0, 10515.0))
CORAL, TEAL, IVORY = 0xdc6f60, 0x4f9c98, 0xf3ecdc


@contextmanager
def on(y, glow=True):
    """What is set down meanwhile stands at height y (an island, a lorry's bed), not on the ground; glow: with the light it throws."""
    g, p = M.ground, L.pool; M.ground = lambda x, z: y
    if not glow: L.pool = lambda *a, **k: None
    try: yield
    finally: M.ground, L.pool = g, p


def disc(F, part, c, r, col, out, n=10, lit=False):
    """A round plate at c (u, v, y) that looks along out: (0, 1) towards +v, (1, 0) towards +u."""
    a, b = out; F.face(part, [(c[0] + b * r * math.cos(2 * math.pi * i / n), c[1] + a * r * math.cos(2 * math.pi * i / n), c[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, (a, b, 0), lit)


def stain(x, z, r, dark=0.62, n=9):
    """Oil that dripped for years: the ground darker, softly to its edge."""
    P = lambda t, i: (*L.S.uv((x + r * t * math.cos(2 * math.pi * i / n) * (1 + 0.25 * math.sin(i * 2.4 + x)), z + r * t * math.sin(2 * math.pi * i / n) * (1 + 0.2 * math.cos(i * 1.7 + z)))), M.ground(x, z) + 0.03); c = lambda k: (k, k, k * 1.04)
    for i in range(n): L.raw('skid', [P(0, i), P(0.5, i), P(0.5, i + 1)], [c(dark), c(dark + 0.1), c(dark + 0.1)], [(0.5, 0.1), (0.5, 0.3), (0.5, 0.3)]); L.raw('skid', [P(0.5, i), P(1, i), P(1, i + 1), P(0.5, i + 1)], [c(dark + 0.1), c(1.0), c(1.0), c(dark + 0.1)], [(0.5, 0.3), (0.5, 0.6), (0.5, 0.6), (0.5, 0.3)])


def cans(F, u, v, y, n, cols, r=0.055, h=0.17, step=0.13):
    for i in range(n): hold(0.45); F.lathe('paint', u + i * step, v, [(r, y), (r, y + h)], cols[i % len(cols)], 7); hold(1.0)


# ---- the forecourt: an island along the square, a roof like two wings on slim poles, neon round its edge
CX, CZ, CD = -1732.8, 10524.6, 86.0; T = L.T(CX, CZ, CD); F = T.small(); y = L.gy(T); HL, HW = 6.6, 3.8
low = lambda v: y + 4.05 + 0.8 * abs(v) / HW; high = lambda v: y + 4.5 + 0.67 * abs(v) / HW
for s in (-1, 1):
    hold(0.35); lit = lambda u, v, q: mixed(0x8d6f66, 0xf6cfa0, sum(math.exp(-((u - e) ** 2 + (abs(v) - 2.35) ** 2) / 1.7) for e in (-4.7, -1.6, 1.6, 4.7)) * 0.8 + 0.12)
    for i in range(16):                                              # (its underside takes the lamps' light)
        for j in range(4): u0, u1, v0, v1 = -HL + HL * i / 8, -HL + HL * (i + 1) / 8, s * HW * j / 4, s * HW * (j + 1) / 4; T.face('lamp', [(u0, v0, low(v0)), (u1, v0, low(v0)), (u1, v1, low(v1)), (u0, v1, low(v1))], lit, (0, 0, -1), True)
    hold(0.6); T.face('concrete', [(-HL, 0, high(0)), (HL, 0, high(0)), (HL, s * HW, high(HW)), (-HL, s * HW, high(HW))], 0xb9b6b0, (0, 0, 1))
    a, b = low(HW), high(HW); m0, m1 = a + (b - a) * 0.3, a + (b - a) * 0.52
    for q0, q1, c in ((a, m0, TEAL), (m0, m1, IVORY), (m1, b, CORAL)): T.face('paint', [(-HL, s * HW, q0), (HL, s * HW, q0), (HL, s * HW, q1), (-HL, s * HW, q1)], c, (0, s, 0))
    for e in (-HL, HL): T.face('paint', [(e, 0, low(0)), (e, s * HW, a), (e, s * HW, b), (e, 0, high(0))], CORAL, (e, 0, 0)); L.tube(T, [(e + 0.06 * (1 if e > 0 else -1), 0, low(0) + 0.1), (e + 0.06 * (1 if e > 0 else -1), s * (HW + 0.05), a + 0.1)], CYAN)
    hold(1.0); L.tube(T, [(-HL - 0.06, s * (HW + 0.06), a - 0.03), (HL + 0.06, s * (HW + 0.06), a - 0.03)], PINK, 0.024)
    for e in (-4.35, 4.35):
        T.tube('metal', [(e, s * 0.12, y + 0.1), (e, s * 1.75, low(1.75) + 0.02)], 0.055, 0xf4f1ea, 7); T.lathe('metal', e, s * 0.12, [(0.13, y + 0.15), (0.13, y + 0.19)], STEEL, 8)
    for e in (-4.7, -1.6, 1.6, 4.7): hold(0.2); T.lathe('metal', e, s * 2.35, [(0.3, low(2.35) - 0.1), (0.3, low(2.35) + 0.04)], WHITE, 10, cap=False); T.face('lamp', [(e + 0.28 * math.cos(math.pi * i / 5), s * 2.35 + 0.28 * math.sin(math.pi * i / 5), low(2.35) - 0.09) for i in range(10)], 0xffefcf, (0, 0, -1), True); hold(1.0)
    for e in (-3.2, 3.2): L.pool(*L.xz(T, e, s * 2.6), 4.4, WARM, 0.34, oval=1.15, deg=CD)
for e in (-4.35, 4.35): L.post(T, e, 0, 0.3, 4)
P = [(5.0 + 0.55 * math.cos(t), 0.55 * math.sin(t)) for t in (math.pi * (i / 6 - 0.5) for i in range(7))]; P += [(-p, -q) for p, q in P]; hold(0.7)          # (the island: a kerb of painted stones, its ends round)
T.face('concrete', [(p, q, y + 0.15) for p, q in P], 0xb7b1a6, (0, 0, 1))
edge = [q for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])) for q in ([(a, b)] if math.hypot(a[0] - b[0], a[1] - b[1]) < 1 else [((a[0] + (b[0] - a[0]) * j / 14, a[1]), (a[0] + (b[0] - a[0]) * (j + 1) / 14, a[1])) for j in range(14)])]
for i, (a, b) in enumerate(edge): T.face('concrete', [(*a, y - 0.2), (*b, y - 0.2), (*b, y + 0.15), (*a, y + 0.15)], CORAL if i % 2 else IVORY, ((a[0] + b[0]) / 2 * (abs(a[1] - b[1]) > 0.01), (a[1] + b[1]) / 2, 0))
hold(1.0)
for i, (e, c) in enumerate(((-2.9, 0xd9584f), (0.0, 0xf1e6cf), (2.9, 0x4f9c98))):
    with on(y + 0.06, False): L.pump(*L.xz(T, e, 0), CD + (0, 180, 0)[i], c, (0xffd9c0, 0xfff2d2, 0xd8f6ee)[i])
# (between the pumps: a rack of oil cans, a watering can and a bucket for the windscreen)
for e in (-1.45, 1.45):
    for s in (-0.42, 0.42): F.bar('metal', (e + s, -0.2, y + 0.15), (e + s, 0.05, y + 1.35), 0.03, 0.03, 0x4a5a70, skip='az')
    for j, q in enumerate((0.35, 0.7, 1.05)): F.box('metal', e - 0.42, e + 0.42, -0.2 + j * 0.07, 0.16 + j * 0.03, y + q, y + q + 0.02, 0x5d6f86, ''); cans(F, e - 0.34, 0.02 + j * 0.03, y + q + 0.02, 6, ((0xe0b24a, 0xc8453e), (0x4f7fb0, 0xf1e6cf), (0x5c8f6a, 0xe0b24a))[j])
    L.post(T, e, 0, 0.4, 1.4)
F.lathe('paint', 4.95, 0.1, [(0.14, y + 0.15), (0.17, y + 0.45)], 0xc8453e, 9); F.lathe('metal', -4.9, -0.05, [(0.12, y + 0.15), (0.13, y + 0.42), (0.06, y + 0.5)], 0x9fb0b4, 9); F.tube('metal', [(-4.9, 0.05, y + 0.25), (-4.9, 0.36, y + 0.55)], 0.02, 0x9fb0b4, 5)
for p, q, r in ((-3.0, 2.3, 0.7), (0.6, 2.0, 0.5), (3.1, -2.2, 0.75), (-0.5, -2.1, 0.5)): stain(*L.xz(T, p, q), r)

# ---- the station: a white box with a big window, its shelves and counter lit, the oil sold outside, a telephone beside it
w, d, h = 7.4, 3.9, 3.0; SX, SZ, SD = -1746.45, 10522.19, 297.8; T = L.T(SX, SZ, SD); F = T.small(); lo, g = L.foot(T, -w / 2, w / 2, -d / 2, d / 2); y = g + 0.06; a, b, top = w / 2, d / 2, y + h; hold(0.7)
W0, W1, D0, D1, H0, H1 = -3.2, 0.35, 0.75, 1.7, y + 0.8, y + 2.45
T.box('concrete', -a - 0.05, a + 0.05, -b, b + 0.5, lo - 0.4, y, 0xa39e96, 'b'); T.box('plaster', -a, a, -b, b, y, top, IVORY, 'bst')
for u0, u1, q0, q1 in ((-a, W0, y, top), (W1, D0, y, top), (D1, a, y, top), (W0, W1, y, H0), (W0, W1, H1, top), (D0, D1, y + 2.25, top)): T.box('plaster', u0, u1, b - 0.12, b, q0, q1, IVORY, 'bn')
for u0, u1 in ((-a - 0.01, D0), (D1, a + 0.01)): T.box('paint', u0, u1, b, b + 0.012, y, y + 0.5, TEAL, 'bn')
T.box('paint', -a - 0.012, -a, -b, b, y, y + 0.5, TEAL, 'be'); T.box('paint', a, a + 0.012, -b, b, y, y + 0.5, TEAL, 'bw')
T.box('plaster', -a - 0.45, a + 0.45, -b - 0.1, b + 0.95, top, top + 0.1, 0xefe6d6, 't'); T.box('paint', -a - 0.45, a + 0.45, -b - 0.1, b + 0.95, top + 0.1, top + 0.34, CORAL, 'bt'); T.box('concrete', -a - 0.45, a + 0.45, -b - 0.1, b + 0.95, top + 0.33, top + 0.34, 0x8b8a90, 'bnwes')
hold(0.25); room = lambda u, v, q: mixed(0xffe7bf, 0xdf9c62, min(1, 0.15 + 0.35 * abs(u + 1.4) / 2 + (0.4 if q < y + 0.9 else 0)))
T.face('lamp', [(-a + 0.2, b - 1.7, y), (D1 + 0.1, b - 1.7, y), (D1 + 0.1, b - 1.7, top), (-a + 0.2, b - 1.7, top)], room, (0, 1, 0), True); T.face('lamp', [(-a + 0.2, b - 1.7, H1 + 0.02), (D1 + 0.1, b - 1.7, H1 + 0.02), (D1 + 0.1, b - 0.12, H1 + 0.02), (-a + 0.2, b - 0.12, H1 + 0.02)], 0xfff0d2, (0, 0, -1), True)
hold(0.7); T.face('plaster', [(-a + 0.2, b - 1.7, y), (-a + 0.2, b - 0.1, y), (-a + 0.2, b - 0.1, top), (-a + 0.2, b - 1.7, top)], 0xe9c49a, (1, 0, 0)); T.face('plaster', [(D1 + 0.1, b - 1.7, y), (D1 + 0.1, b - 0.1, y), (D1 + 0.1, b - 0.1, top), (D1 + 0.1, b - 1.7, top)], 0xe9c49a, (-1, 0, 0)); T.face('stone', [(-a + 0.2, b - 1.7, y + 0.02), (D1 + 0.1, b - 1.7, y + 0.02), (D1 + 0.1, b, y + 0.02), (-a + 0.2, b, y + 0.02)], 0xb98f78, (0, 0, 1))
for j, q in enumerate((y + 1.0, y + 1.4, y + 1.8)): F.box('wood', W0 + 0.2, -0.6, b - 1.68, b - 1.42, q, q + 0.03, 0xb99a78, ''); cans(F, W0 + 0.32, b - 1.54, q + 0.03, 15, ((0xc8453e, 0xf1e6cf, 0xe0b24a), (0x4f7fb0, 0x4f7fb0, 0xf1e6cf), (0x5c8f6a, 0xe0b24a, 0xc8453e, 0xc8453e))[j], step=0.16)
T.box('paint', -1.9, 0.2, b - 0.95, b - 0.5, y, y + 0.98, 0xc77a5f, 'b'); T.box('metal', -1.95, 0.25, b - 1.0, b - 0.45, y + 0.98, y + 1.02, 0xd9dcdf, 'b'); F.box('metal', -1.75, -1.35, b - 0.88, b - 0.58, y + 1.02, y + 1.42, 0x9aa1a8, 'b'); F.lathe('paint', -0.9, b - 0.72, [(0.1, y + 1.02), (0.12, y + 1.2), (0.0, y + 1.28)], 0xd8a24a, 8)
hold(0.4)
for q in (W0, W1, (W0 + W1) / 2): T.box('metal', q - 0.035, q + 0.035, b - 0.05, b + 0.03, H0, H1, 0xf4f1ea, 'bt')
for q in (H0, H1): T.box('metal', W0 - 0.035, W1 + 0.035, b - 0.05, b + 0.04, q - 0.035, q + 0.035, 0xf4f1ea, '')
for q in (D0, D1): T.box('metal', q - 0.04, q + 0.04, b - 0.05, b + 0.03, y, y + 2.25, 0xf4f1ea, 'b')
T.box('wood', D0 + 0.04, D1 - 0.04, b - 0.07, b - 0.03, y, y + 0.75, CORAL, 'b'); T.box('wood', D0 + 0.04, D1 - 0.04, b - 0.07, b - 0.03, y + 1.95, y + 2.25, CORAL, ''); F.bar('metal', (D0 + 0.12, b + 0.03, y + 1.1), (D0 + 0.12, b + 0.03, y + 1.5), 0.03, 0.03, STEEL)
hold(1.0); disc(F, 'milk', (2.75, b + 0.03, y + 2.1), 0.3, 0xf6f1e2, (0, 1), 14); disc(F, 'metal', (2.75, b + 0.02, y + 2.1), 0.34, 0x3b3c44, (0, 1), 14); F.bar('metal', (2.75, b + 0.04, y + 2.1), (2.75, b + 0.04, y + 2.31), 0.025, 0.01, DARK); F.bar('metal', (2.75, b + 0.04, y + 2.1), (2.61, b + 0.04, y + 2.02), 0.03, 0.01, DARK)          # (twenty to twelve... the clock of a summer's night)
L.word(F, 2.72, b + 0.015, y + 1.42, 'AVOINNA', 0.15, 0x8a3f4c); L.word(F, 2.72, b + 0.015, y + 1.16, '24 h', 0.17, 0x8a3f4c)
L.neon(T, -0.3, b + 0.62, top + 0.42, 'KAHVIO', 0.62, AMBER, 'slant', solid=0x5a3a34); F.bar('metal', (-1.9, b + 0.6, top + 0.4), (1.3, b + 0.6, top + 0.4), 0.05, 0.05, DARK); L.tube(T, [(-a - 0.4, b + 1.0, top + 0.08), (a + 0.4, b + 1.0, top + 0.08)], PINK)
for e in (-2.2, 0.4, 2.8): L.halo(T, e, b + 0.03, y + 2.5, 1.8, 1.6, WARM, 0.3)
L.solid(T, -a, a, -b, b, top); L.pool(*L.xz(T, -1.2, b + 1.9), 3.4, WARM, 0.36, oval=1.3, deg=SD); L.pool(*L.xz(T, 0, b + 1.6), 4.0, AMBER, 0.12, oval=1.3, deg=SD)
with on(y, False): L.shelf(T, 2.72, b + 0.28, g, 1.5, 1.05, 'boxes')
for i, c in enumerate((0xc8453e, 0xe0b24a, 0xc8453e, 0x5c8f6a)): q = g + 0.06 + 0.27 * (i % 2 if i < 2 else i - 2); F.box('paint', -a + 0.15 + 0.5 * (i // 2), -a + 0.58 + 0.5 * (i // 2), b + 0.1, b + 0.42, q, q + 0.25, c, 'b'); [F.lathe('glass', -a + 0.22 + 0.5 * (i // 2) + 0.1 * k, b + 0.26, [(0.03, q + 0.2), (0.03, q + 0.29), (0.012, q + 0.34)], 0x5a4a34, 5) for k in range(4) if i % 2]          # (crates of empty bottles)
# (the telephone)
T2 = L.T(*L.xz(T, a + 1.0, b - 0.5), SD); F2 = T2.small(); q = L.gy(T2); hold(0.4); T2.box('metal', -0.48, 0.48, -0.48, 0.48, q - 0.1, q + 0.1, 0x55565e, 'b'); T2.box('metal', -0.5, 0.5, -0.5, 0.5, q + 2.15, q + 2.42, 0xe3b23f, '')
for s in (-1, 1):
    for r in (-1, 1): T2.box('metal', s * 0.46 - 0.04, s * 0.46 + 0.04, r * 0.46 - 0.04, r * 0.46 + 0.04, q + 0.1, q + 2.15, 0xe3b23f, 'bt')
    for e in (1.25, 1.7): F2.box('metal', s * 0.46 - 0.012, s * 0.46 + 0.012, -0.42, 0.42, q + e, q + e + 0.03, 0xe3b23f, '')
    T2.box('metal', s * 0.46 - 0.015, s * 0.46 + 0.015, -0.42, 0.42, q + 0.1, q + 0.78, 0xe3b23f, 'b')
hold(0.3); T2.face('lamp', [(-0.42, -0.45, q + 0.1), (0.42, -0.45, q + 0.1), (0.42, -0.45, q + 2.15), (-0.42, -0.45, q + 2.15)], lambda u, v, e: mixed(0xc99a5c, 0xffe9c0, min(1, (e - q) / 2.2)), (0, 1, 0), True); T2.face('metal', [(-0.42, -0.46, q + 0.1), (0.42, -0.46, q + 0.1), (0.42, -0.46, q + 2.15), (-0.42, -0.46, q + 2.15)], 0xe3b23f, (0, -1, 0)); hold(0.4); F2.box('metal', -0.16, 0.16, -0.44, -0.3, q + 1.05, q + 1.6, 0x4a4b54, ''); F2.bar('paint', (-0.22, -0.3, q + 1.2), (-0.22, -0.3, q + 1.44), 0.05, 0.05, 0x1f2026); hold(0.2); T2.face('lamp', [(-0.4, -0.4, q + 2.14), (0.4, -0.4, q + 2.14), (0.4, 0.4, q + 2.14), (-0.4, 0.4, q + 2.14)], 0xfff0d0, (0, 0, -1), True); hold(1.0)
L.word(F2, 0, 0.505, q + 2.21, 'PUHELIN', 0.13, 0x3b3035); L.solid(T2, -0.5, 0.5, -0.5, 0.5, q + 2.4); L.pool(*L.xz(T2, 0, 0.5), 1.3, WARM, 0.3)

# ---- the sign, seen from Itämerenkatu and from the ramp: 1982, the prices of that summer, an arrow of bulbs over it
PX, PZ, PD = -1728.4, 10541.0, 12.0; L.pylon(PX, PZ, PD, 7.6, 3.4, 0x3b3552, [('1982', 1.1, PINK, 'neon'), ('BENSIINI', 0.42, 0xfff2dc, True), ('99 OKT 3,98', 0.38, 0xffd48a, True), ('KAHVIO', 0.36, 0xd6f4f0, True)], edge=CYAN)
T = L.T(PX, PZ, PD); F = T.small(); y = L.gy(T); A = [(2.05, y + 4.9), (2.5, y + 6.2), (2.15, y + 7.8), (0.8, y + 8.6), (-0.9, y + 8.65), (-2.25, y + 8.1)]
C = [tuple(sum(m * p[k] for m, p in zip((0.5 * (-t ** 3 + 2 * t ** 2 - t), 0.5 * (3 * t ** 3 - 5 * t ** 2 + 2), 0.5 * (-3 * t ** 3 + 4 * t ** 2 + t), 0.5 * (t ** 3 - t ** 2)), (A[max(0, i - 1)], A[i], A[i + 1], A[min(5, i + 2)]))) for k in (0, 1)) for i in range(5) for t in (0, 0.33, 0.67)] + [A[-1]]
n = len(C) - 1; hold(0.5)
E = [(p[0] - (q[1] - o[1]) / math.hypot(q[0] - o[0], q[1] - o[1]) * 0.22, p[1] + (q[0] - o[0]) / math.hypot(q[0] - o[0], q[1] - o[1]) * 0.22, p[0] + (q[1] - o[1]) / math.hypot(q[0] - o[0], q[1] - o[1]) * 0.22, p[1] - (q[0] - o[0]) / math.hypot(q[0] - o[0], q[1] - o[1]) * 0.22) for p, o, q in ((C[i], C[max(0, i - 1)], C[min(n, i + 1)]) for i in range(n + 1))]
for i in range(n):
    e, f = E[i], E[i + 1]
    for s in (1, -1): T.face('paint', [(e[0], s * 0.1, e[1]), (f[0], s * 0.1, f[1]), (f[2], s * 0.1, f[3]), (e[2], s * 0.1, e[3])], AMBER, (0, s, 0))
    for p, q in ((0, 1), (2, 3)): T.face('paint', [(e[p], -0.1, e[q]), (f[p], -0.1, f[q]), (f[p], 0.1, f[q]), (e[p], 0.1, e[q])], CORAL, (e[p] - C[i][0], 0, e[q] - C[i][1]))
o, p = C[-2], C[-1]; l = math.hypot(p[0] - o[0], p[1] - o[1]); dx, dy = (p[0] - o[0]) / l, (p[1] - o[1]) / l; H = [(p[0] - dy * 0.62, p[1] + dx * 0.62), (p[0] + dy * 0.62, p[1] - dx * 0.62), (p[0] + dx * 1.0, p[1] + dy * 1.0)]
for s in (1, -1): T.face('paint', [(q[0], s * 0.1, q[1]) for q in H], AMBER, (0, s, 0))
for q, r in zip(H, H[1:] + H[:1]): T.face('paint', [(q[0], -0.1, q[1]), (r[0], -0.1, r[1]), (r[0], 0.1, r[1]), (q[0], 0.1, q[1])], CORAL, (q[0] + r[0] - 2 * p[0] - dx * 0.6, 0, q[1] + r[1] - 2 * p[1] - dy * 0.6))
hold(0.2)
for q in C[1::1] + [((H[2][0] + p[0]) / 2, (H[2][1] + p[1]) / 2)]:
    for s in (1, -1): F.face('lamp', [(q[0] + 0.065 * math.cos(math.pi * i / 3), s * 0.13, q[1] + 0.065 * math.sin(math.pi * i / 3)) for i in range(6)], 0xfff3cf, (0, s, 0), True)
hold(1.0); T.bar('metal', (1.58, 0, y + 5.2), (2.12, 0, y + 5.2), 0.08, 0.08, 0x5a5b64); T.bar('metal', (0.6, 0, y + 7.55), (0.6, 0, y + 8.55), 0.08, 0.08, 0x5a5b64)

# ---- the lorry from the park next door, its side let down: chairs and music on its boards
KX, KZ, KD = -1754.0, 10535.4, 297.8; T = L.T(KX, KZ, KD); F = T.small(); y = L.gy(T); GREEN, ROOF, BOARD = 0x5f9a86, 0xf1e6cf, 0x9c8a70
R = [(-4.02, 0.58, 1.14), (-4.12, 1.0, 1.16), (-4.1, 1.52, 1.16), (-3.86, 2.42, 1.06), (-3.7, 2.68, 1.0), (-2.45, 2.74, 1.0), (-2.28, 2.5, 1.06), (-2.24, 1.52, 1.16), (-2.24, 0.58, 1.14)]; hold(0.55)
for i, (p, q) in enumerate(zip(R, R[1:])):
    c = GREEN if i in (0, 1, 7) else ROOF; o = (q[1] - p[1], 0, p[0] - q[0]); T.face('paint', [(p[0], -p[2], y + p[1]), (q[0], -q[2], y + q[1]), (q[0], q[2], y + q[1]), (p[0], p[2], y + p[1])], c, (-o[0], 0, -o[2]) if i < 0 else ((-1, 0, 0.2) if i < 4 else (0, 0, 1) if i == 4 else (1, 0, 0.1)))
for s in (-1, 1):
    T.face('paint', [(-4.02, s * 1.14, y + 0.58), (-2.24, s * 1.14, y + 0.58), (-2.24, s * 1.16, y + 1.52), (-4.1, s * 1.16, y + 1.52)], GREEN, (0, s, 0)); T.face('paint', [(-4.1, s * 1.16, y + 1.52), (-2.24, s * 1.16, y + 1.52), (-2.28, s * 1.06, y + 2.5), (-3.86, s * 1.06, y + 2.42)], ROOF, (0, s, 0.1)); T.face('paint', [(-3.86, s * 1.06, y + 2.42), (-2.28, s * 1.06, y + 2.5), (-2.45, s * 1.0, y + 2.74), (-3.7, s * 1.0, y + 2.68)], ROOF, (0, s, 0.4))
    F.face('glass', [(-3.92, s * 1.158, y + 1.62), (-2.75, s * 1.158, y + 1.62), (-2.75, s * 1.085, y + 2.34), (-3.72, s * 1.085, y + 2.34)], 0x3b4a5c, (0, s, 0.1)); F.bar('metal', (-2.62, s * 1.165, y + 0.7), (-2.62, s * 1.172, y + 1.5), 0.02, 0.02, dim(GREEN, 0.7)); F.bar('metal', (-2.9, s * 1.19, y + 1.38), (-2.72, s * 1.19, y + 1.38), 0.03, 0.03, 0xd6d8dc)
    F.bar('metal', (-3.95, s * 1.1, y + 1.7), (-4.15, s * 1.42, y + 1.75), 0.03, 0.03, DARK); F.box('metal', -4.2, -4.16, s * 1.42 - 0.1, s * 1.42 + 0.1, y + 1.62, y + 2.0, DARK, '')
    T.box('paint', -3.72, -2.55, *sorted((s * 1.0, s * 1.2)), y + 1.08, y + 1.14, dim(GREEN, 0.8), ''); T.box('metal', -4.18, -3.75, *sorted((s * 0.7, s * 1.17)), y + 0.42, y + 0.6, 0xd9dcdf, '')
    T.box('metal', -2.2, 4.05, *sorted((s * 0.42, s * 0.52)), y + 0.72, y + 0.95, 0x55565e, ''); F.face('milk', [(-4.128, s * 0.82 + 0.15 * math.cos(2 * math.pi * i / 10), y + 0.98 + 0.15 * math.sin(2 * math.pi * i / 10)) for i in range(10)], 0xfff6dc, (-1, 0, 0))
    L.wheel(F, -3.12, s * 0.98, y + 0.5, 0.5, 0.28, 0xd9d2c0, spokes=0); L.wheel(F, 2.2, s * 0.9, y + 0.5, 0.5, 0.46, 0xd9d2c0, spokes=0); T.box('metal', 1.55, 2.85, *sorted((s * 0.62, s * 1.18)), y + 1.03, y + 1.06, 0x55565e, '')
    T.box('metal', 4.0, 4.1, *sorted((s * 0.65, s * 1.1)), y + 0.72, y + 0.86, 0xc8453e, '')
T.box('metal', -4.2, -4.02, -1.17, 1.17, y + 0.4, y + 0.6, 0xd9dcdf, '')
F.face('glass', [(-4.105, -1.05, y + 1.62), (-4.105, 1.05, y + 1.62), (-3.905, 0.98, y + 2.36), (-3.905, -0.98, y + 2.36)], 0x3b4a5c, (-1, 0, 0.2)); F.bar('metal', (-4.11, 0, y + 1.62), (-3.91, 0, y + 2.36), 0.05, 0.03, ROOF)
F.box('metal', -4.135, -4.1, -0.58, 0.58, y + 0.72, y + 1.3, 0x3b3c44, 'e'); [F.box('metal', -4.15, -4.13, -0.58, 0.58, y + 0.8 + j * 0.12, y + 0.84 + j * 0.12, 0xd9dcdf, 'e') for j in range(5)]
hold(0.2); [F.box('lamp', -3.82, -3.7, q - 0.06, q + 0.06, y + 2.7, y + 2.76, 0xffc36a, 'b', True) for q in (-0.75, 0, 0.75)]; hold(0.7)
T.box('metal', 0.2, 1.1, 0.55, 1.05, y + 0.5, y + 0.95, 0x8d929a, '')                      # (its tank; the bed over it: planks, a headboard, two sides up, one down)
for j in range(8): T.box('wood', -2.1, 4.1, -1.2 + j * 0.3, -1.2 + j * 0.3 + 0.29, y + 1.1, y + 1.2, dim(BOARD, 0.9 + 0.16 * ((j * 5) % 3)), 'b' if 0 < j < 7 else '')
for j in range(3): c = dim(GREEN, 0.92 + 0.08 * (j % 2)); T.box('wood', -2.1, 4.1, -1.23, -1.19, y + 1.21 + j * 0.17, y + 1.36 + j * 0.17, c, ''); T.box('wood', 4.07, 4.11, -1.2, 1.2, y + 1.21 + j * 0.17, y + 1.36 + j * 0.17, c, ''); T.box('wood', -2.1, 4.1, 1.215, 1.255, y + 0.6 + j * 0.17, y + 0.75 + j * 0.17, c, '')
for j in range(6): T.box('wood', -2.14, -2.1, -1.2, 1.2, y + 1.21 + j * 0.19, y + 1.37 + j * 0.19, dim(GREEN, 0.92 + 0.08 * (j % 2)), '')
hold(1.0); L.solid(T, -4.2, 4.12, -1.25, 1.28, y + 1.9)
with on(y + 1.2, False):
    for p, q, r, c in ((-1.0, -0.35, 12, 0xc97a8a), (0.05, -0.5, -8, 0x5f9ea8), (2.9, -0.2, 30, 0xd9a24a)): L.chair(*L.xz(T, p, q), KD + r, c)
    F.box('paint', 1.05, 1.5, -0.75, -0.4, y + 1.2, y + 1.48, 0xc8453e, 'b'); L.boombox(*L.xz(T, 1.27, -0.56), KD, y + 1.48); L.cooler(*L.xz(T, 2.05, -0.6), KD + 8, 0x5f9fc0); F.box('paint', 1.7, 2.1, 0.2, 0.55, y + 1.2, y + 1.45, 0xe0b24a, 'b')
    L.moped(*L.xz(T, 3.6, 0.35), KD + 96, 0xd9a24a)
for e in (-2.0, 4.0): T.tube('metal', [(e, -1.12, y + 1.2), (e, -1.12, y + 4.0)], 0.03, 0xb9bcc0, 6)
G = M.ground; q = L.xz(T, 4.0, -1.12); r = L.xz(T, -2.0, -1.12); up = y + 2.55
M.ground = lambda x, z: up
L.banner(r, q, 0.0, 'KUUN EKA PERJANTAI', 0.36, 0xf4ecd8, 0xa8475f, 0.1, posts=False); M.ground = G
L.pool(*L.xz(T, 1.0, 3.0), 4.0, WARM, 0.3, oval=1.3, deg=KD)

# ---- light from the forecourt to the lorry, a table under it, what rolled there on eight wheels and on four
L.lights([(*L.xz(L.T(CX, CZ, CD), 6.5, 3.6), 4.7), (*L.xz(T, 4.0, -1.12), y + 4.0 - M.ground(*L.xz(T, 4.0, -1.12))), (*L.xz(T, -2.0, -1.12), y + 4.0 - M.ground(*L.xz(T, -2.0, -1.12)))], sag=0.6, posts=False)
T = L.T(CX, CZ, CD); L.bunting([(*L.xz(T, 6.55, -3.7), 4.95), (PX + 1.35, PZ + 0.3, 7.2)], posts=False, sag=0.7)
L.bunting([(*L.xz(T, -6.55, 3.7), 4.95), (*L.xz(L.T(SX, SZ, SD), 3.9, 2.7), 3.35)], posts=False, sag=0.45)
L.reel(-1746.6, 10531.6); L.chair(-1747.7, 10530.6, 320, 0xd98a7a); L.chair(-1745.5, 10532.7, 140, 0x5f9ea8)
L.chair(-1709.6, 10519.0, 75, 0xd9a24a); L.chair(-1709.4, 10520.1, 112, 0xc97a8a); L.cooler(-1710.6, 10520.9, 30, 0xc8453e); L.boombox(-1710.7, 10518.2, 80, col=0xb9bcc6); L.chair(-1710.5, 10529.4, 60, 0x5f9ea8); L.chair(-1710.9, 10530.6, 118, 0x8fae7a); L.grill(-1712.2, 10530.0)
L.rubbish(-1741.4, 10526.6, 0xc87a5a); L.tyres(*L.xz(L.T(SX, SZ, SD), -4.35, 1.2), 5); L.tyres(*L.xz(L.T(SX, SZ, SD), -4.4, 0.45), 4); L.aframe(-1737.6, 10512.6, 200, [('CRUISING', 0.12, 0xffb0c8), ('TÄNÄÄN', 0.13, 0xf4f0e6), ('JONO TÄSTÄ', 0.085, 0xbfe8e4)])
for i in range(13):                                                  # (nobody had thought of rubbish bins for fifty cars: paper cups and wrappers round the one there was)
    a, e = i * 2.4, 0.42 + 0.09 * i; x, z = -1741.4 + e * math.cos(a), 10526.6 + e * math.sin(a); t = L.T(x, z, i * 47).small(); q = M.ground(x, z); hold(0.4)
    t.lathe('paint', 0, 0, [(0.03, q), (0.042, q + 0.11)], (0xf4f0e6, 0xd97a5a, 0xf1d9a0)[i % 3], 6) if i % 3 else t.box('paint', -0.09, 0.08, -0.06, 0.07, q, q + 0.045, 0xe6d3b0, 'b'); hold(1.0)
def board(x, z, deg, y, col, l=0.72):
    """A skateboard of those years: a narrow deck, four soft wheels."""
    t = L.T(x, z, deg).small(); hold(0.3); t.box('paint', -l / 2 + 0.08, l / 2 - 0.08, -0.095, 0.095, y + 0.09, y + 0.105, col, ''); [t.face('paint', [(s * (l / 2 - 0.08), -0.095, y + 0.105), (s * (l / 2 - 0.08), 0.095, y + 0.105), (s * l / 2, 0.05, y + 0.14), (s * l / 2, -0.05, y + 0.14)], col, (0, 0, 1)) for s in (-1, 1)]
    for a in (-0.2, 0.2):
        for b in (-1, 1): t.box('paint', a - 0.03, a + 0.03, b * 0.1 - 0.025, b * 0.1 + 0.025, y, y + 0.06, 0xe8b04a, '')
    hold(1.0)
def skate(x, z, deg, y, col=0xf1e6cf):
    """A roller skate: a white boot on two axles."""
    t = L.T(x, z, deg).small(); hold(0.3); t.box('paint', -0.14, 0.15, -0.045, 0.045, y + 0.09, y + 0.17, col, ''); t.box('paint', -0.14, -0.02, -0.042, 0.042, y + 0.17, y + 0.33, col, 'b'); t.box('paint', 0.15, 0.18, -0.03, 0.03, y + 0.03, y + 0.1, 0xc8453e, '')
    for a in (-0.09, 0.1):
        for b in (-1, 1): t.box('paint', a - 0.032, a + 0.032, b * 0.05 - 0.02, b * 0.05 + 0.02, y, y + 0.064, 0xe88a9a, '')
    hold(1.0)
board(-1744.4, 10530.4, 35, M.ground(-1744.4, 10530.4), 0xd97a5a); skate(-1746.4, 10531.5, 20, M.ground(-1746.6, 10531.6) + 0.72); skate(-1746.7, 10531.8, 70, M.ground(-1746.6, 10531.6) + 0.72)

# ---- marks: two starts out to Itämerenkatu, one turn between the rows
L.burn((-1724.5, 10530.5), (-1719.5, 10553.0), 0.6); L.burn((-1723.6, 10533.0), (-1718.0, 10549.0), 0.9, dark=0.5); L.burn((-1726.6, 10512.0), (-1722.5, 10528.0), -0.9, dark=0.55); L.donut(-1717.5, 10532.0, 3.6, 0.8, 2.2, dark=0.5)

# ---- the cars: two at the pumps, the queue behind them, the row along the glass front, a few by the lorry
L.car(*L.xz(L.T(CX, CZ, CD), -1.0, -2.05), CD + 90 + 180 + 1, 'belair #2f9c9a'); L.car(*L.xz(L.T(CX, CZ, CD), 1.6, 2.1), CD + 90 + 180 - 2, 'mustang #8f1216')
for x, z, q, c in ((-1736.6, 10506.0, 6, 'kupla #e4dfcf'), (-1737.8, 10498.6, 2, 'belair #7fa9c4'), (-1737.4, 10491.0, -2, 'datsun100a #d8a13a'), (-1737.8, 10483.8, 1, 'lada #a8201a')): L.car(x, z, q, c)
for z, q, off, c in ((10512.6, 4, 0.0, 'mustang #17402a'), (10515.9, -3, 0.4, 'belair #a3161c'), (10522.4, 24, 1.4, 'w123 #d8c59c'), (10526.4, -20, 1.2, 'amazon #9fb6c4'), (10533.0, 2, 0.1, 'volvo240 #14233f'), (10536.2, -4, 0.5, 'mustang #16243f'), (10539.6, 5, -0.1, 'belair #0d0d0f')):
    L.car(-1707.2 + 0.055 * (z - 10511) - off, z, 92 + q, c)
L.car(-1741.5, 10540.8, 250, 'saab96 #d9a441'); L.car(-1737.6, 10538.0, 62, 'amazon #650f13'); L.car(-1741.0, 10513.2, 296, 'hiace #c2ab7e')
L.done()
