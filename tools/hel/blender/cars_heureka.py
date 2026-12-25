"""The science centre's car park in Tikkurila on the third Friday of a month (24 Dec 2026), when Vantaa's cruisers fill it: American iron, Volvos, Saabs and small BMWs nose to
nose under strings of bulbs, and beside the lot the short straight of Kuninkaalantie that was famous for its burnt rubber. The grass bank over the road was the grandstand:
a sitting room with its sofa and standard lamp, three judges with their figures, a sign that forbids what lies on the tarmac under it. On the island of the turning place an
atom of neon tube with a wheel for its nucleus, and what it is called: IKILIIKKUJA, the perpetual motion machine, as everybody drives round it.
    <Blender python> tools/hel/blender/cars_heureka.py"""
import math

from carbikes import bike
from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed

L = Life('cars_heureka', (5828.0, -3040.0))
at = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
TAU = 2 * math.pi

# ---- the atom on the turning place's island: a mast, a big wheel, three rings of tube round it with a lamp or two on each, its name on both sides
x, z = 5841.2, -3082.6; T = L.T(x, z, 322); F = T.small(); y = L.gy(T); c = y + 8.6; hold(0.6)
T.lathe('concrete', 0, 0, [(0.75, y - 0.4), (0.75, y + 0.18), (0.6, y + 0.26)], 0xb5b0a7, 14); T.lathe('metal', 0, 0, [(0.26, y + 0.2), (0.22, y + 0.5), (0.13, c - 1.0), (0.13, c)], 0x7d8794, 10); L.post(T, 0, 0, 0.3, 8.0); hold(1.0)
L.wheel(T, 0, 0.0, c, 1.2, 0.62, 0xe4e7ea, 5, 0.31)
for s in (-1, 1): L.tube(T, [(0.93 * math.cos(TAU * i / 24), s * 0.33, c + 0.93 * math.sin(TAU * i / 24)) for i in range(25)], 0xfff1d6, 0.075, 5)      # (its white wall, of tube too)
for i, col in enumerate((CYAN, PINK, AMBER)):
    a = math.radians(150 + 120 * i); n = (math.cos(a) * 0.78, math.sin(a) * 0.78, 0.626); e = (-math.sin(a), math.cos(a), 0.0); f = (n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0])
    P = lambda t, r=3.0: tuple(q + r * (math.cos(t) * e[j] + math.sin(t) * f[j]) for j, q in enumerate((0.0, 0.0, c))); L.tube(T, [P(TAU * j / 40) for j in range(41)], col, 0.055, 5)
    for t in (0.0, math.pi / 2, math.pi, 1.5 * math.pi): F.bar('metal', P(t, 0.5), P(t, 2.98), 0.03, 0.03, 0x6b7482, skip='az') if t in (0.0, math.pi) else None
    for t in (0.9 + i * 0.7, 3.9 + i * 0.5): q = P(t); hold(0.2); F.lathe('lamp', q[0], q[1], [(0.0, q[2] - 0.2), (0.14, q[2] - 0.14), (0.2, q[2]), (0.14, q[2] + 0.14), (0.0, q[2] + 0.2)], mixed(col, 0xffffff, 0.6), 8, cap=False); hold(1.0)
b = y + 3.9
for s in (0, 120, 240):                                             # (three boards in a triangle, so it is read on all the round)
    t = L.T(x, z, 322 + s); t.box('metal', -2.45, 2.45, 1.38, 1.46, b - 0.14, b + 0.8, 0x2f3148, ''); L.neon(t, 0, 1.47, b + 0.05, 'IKILIIKKUJA', 0.62, CYAN, halo=0.16); L.tube(t, [(-2.4, 1.49, b - 0.08), (2.4, 1.49, b - 0.08), (2.4, 1.49, b + 0.74), (-2.4, 1.49, b + 0.74), (-2.4, 1.49, b - 0.08)], PINK)
    t.small().bar('metal', (0, 0, b + 0.3), (0, 1.38, b + 0.3), 0.07, 0.07, 0x6b7482)
L.pool(x, z, 7.5, CYAN, 0.2, 20); L.pool(x, z, 4.6, PINK, 0.16, 16)
for i in range(14):                                                 # (half tyres in the ground round its foot, painted, as in every yard)
    a = TAU * i / 14; X, Z = x + 2.7 * math.cos(a), z + 2.7 * math.sin(a); t = L.T(X, Z, math.degrees(a) - 90); g = L.gy(t); hold(0.5); col = (0xf0b7c6, 0xf3e7c4, 0xa9d3cf, 0xc9b8e6)[i % 4]; q = [math.pi * j / 7 for j in range(8)]
    for r0, r1, v0, v1 in ((0.2, 0.33, 0.1, 0.1), (0.33, 0.33, -0.1, 0.1), (0.2, 0.33, -0.1, -0.1), (0.2, 0.2, -0.1, 0.1)):
        for p, r in zip(q, q[1:]): m = (p + r) / 2; t.face('paint', [(r0 * math.cos(p), v0, g + r0 * math.sin(p)), (r0 * math.cos(r), v0, g + r0 * math.sin(r)), (r1 * math.cos(r), v1, g + r1 * math.sin(r)), (r1 * math.cos(p), v1, g + r1 * math.sin(p))], col, (0, v0, 0) if v0 == v1 else (math.cos(m) * (r0 - 0.25), 0, math.sin(m) * (r0 - 0.25)))
    hold(1.0)

# ---- the straight: lines that begin at its north end and weave down it, circles where somebody did not get that far
ROAD = [(5884.5, -3050.0), (5879.0, -3041.0), (5876.0, -3033.0), (5873.8, -3024.0), (5871.4, -3016.0), (5870.0, -3007.0), (5868.2, -2999.0), (5866.7, -2990.0), (5865.0, -2981.0), (5863.2, -2973.0), (5861.2, -2964.0)]
def road(s, o=0.0):                                                 # (s metres down the straight, o to its right hand, the way south)
    for a, b in zip(ROAD, ROAD[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= l or b is ROAD[-1]: d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); return (a[0] + d[0] * s - d[1] * o, a[1] + d[1] * s + d[0] * o)
        s -= l
def mark(q, s0, s1, w, dark):                                       # (one tyre's mark: laid from both its ends to the middle, so it comes in and goes out softly)
    m = s0 + (s1 - s0) * 0.6; [L.skid([road(e + (m - e) * i / n, q(e + (m - e) * i / n)) for i in range(n + 1)], w, dark) for e, n in ((s0, max(3, round((m - s0) / 0.8))), (s1, max(3, round((s1 - m) / 0.8))))]
def run(s0, s1, o, slew, dark=0.4, wave=26.0, ph=0.0):              # (the wheels spin on the spot, then go, the tail stepping out later and wider)
    for e in (-0.72, 0.72): mark(lambda s: e + o + slew * math.sin((s - s0) * TAU / wave + ph) * min(1.0, max(0.0, s - s0) / 16) ** 1.5 + 0.05 * math.sin(s * 1.9), s0, s1, 0.23, dark + 0.05 * (e > 0)); [mark(lambda s: o + e + h, s0 - 1.2 + 1.5 * abs(h), s0 + 4.6 + 6 * h, 0.17, 0.5) for h in (-0.21, 0.21)]
run(15, 74, 1.7, 0.55, 0.38); run(19, 52, -1.8, 0.7, 0.44, 30, 0.6); run(27, 86, 1.2, 1.1, 0.5, 34, 2.0); run(17.5, 40, 0.1, 0.3, 0.46); run(58, 90, -1.6, 0.5, 0.42, 24); run(31, 60, -1.3, 0.9, 0.55, 22, 3.0)
for s, o, r, n in ((49, -0.2, 2.1, 1.7), (68, 0.3, 1.9, 2.1)): p = road(s, o); L.donut(p[0], p[1], r, n, start=s, drift=0.35, dark=0.42)
L.donut(5868.4, -3061.4, 4.0, 1.7, 0.5); L.donut(5838.6, -2999.5, 4.3, 1.8, 2.0); L.burn((5851.0, -3012.0), (5843.0, -2988.0), 0.8)

# ---- the banner over it, on a wire between two masts, bulbs along its head; the board that forbids it all, a broom and a pail for the crumbs
a, b = (5861.0, -2997.2), (5876.4, -3000.4); g = max(M.ground(*a), M.ground(*b)); L.banner(at(a, b, 0.2), at(a, b, 0.8), 5.55 + g - max(M.ground(*at(a, b, 0.2)), M.ground(*at(a, b, 0.8))), 'KUMIPERJANTAI', 0.68, 0xf6efe2, 0xc2477f, sag=0.1, posts=False, drop=1.15)
hold(0.6)
for p in (a, b): u, v = L.S.uv(p); q = M.ground(*p); L.k.lathe('metal', u, v, [(0.16, q - 0.3), (0.15, q + 0.3), (0.085, q + 0.4), (0.06, g + 7.3)], 0x8c929a, 8); L.S.post(p[0], p[1], 0.2, q + 7)
for i in (0, 1):
    p, q = (a, 0.2) if i == 0 else (b, 0.8); (u, v), (e, f) = L.S.uv(p), L.S.uv(at(a, b, q))
    for h, j in ((6.95, 6.7), (5.75, 5.6)): L.f.bar('metal', (u, v, g + h), (e, f, g + j), 0.022, 0.022, 0x3a3a42, skip='az')
hold(1.0); L.lights([(*a, g - M.ground(*a) + 7.2), (*b, g - M.ground(*b) + 7.2)], sag=0.4, posts=False, step=0.5, glow=0); L.pool(*road(52, 0), 6.0, WARM, 0.15, 18)
T = L.T(5886.2, -3038.6, 214); F = T.small(); y = L.gy(T); hold(0.5); F.lathe('metal', 0, -0.05, [(0.04, y - 0.3), (0.04, y + 2.75)], 0xb9bcc0, 7); T.box('paint', -0.62, 0.62, -0.03, 0.0, y + 1.75, y + 2.7, 0xf4f0e6, ''); L.word(F, 0, 0.012, y + 1.98, 'KUMIN POLTTO', 0.105, 0x2b2d36); L.word(F, 0, 0.012, y + 1.82, 'KIELLETTY', 0.105, 0xb8323c); hold(0.4)
F.face('paint', [(0.22 * math.cos(TAU * i / 18), 0.008, y + 2.41 + 0.22 * math.sin(TAU * i / 18)) for i in range(18)], 0xd23b42, (0, 1, 0)); F.face('paint', [(0.17 * math.cos(TAU * i / 18), 0.014, y + 2.41 + 0.17 * math.sin(TAU * i / 18)) for i in range(18)], 0xf6d977, (0, 1, 0)); L.S.post(5886.2, -3038.6, 0.12, y + 2.6)
F.face('paint', [(0.115 * math.cos(TAU * i / 14), 0.018, y + 2.41 + 0.115 * math.sin(TAU * i / 14)) for i in range(14)], 0x26262c, (0, 1, 0)); F.face('paint', [(0.055 * math.cos(TAU * i / 10), 0.022, y + 2.41 + 0.055 * math.sin(TAU * i / 10)) for i in range(10)], 0xe9e6dc, (0, 1, 0)); F.bar('paint', (-0.13, 0.026, y + 2.54), (0.13, 0.026, y + 2.28), 0.04, 0.006, 0xd23b42); hold(1.0)
F.bar('wood', (0.32, 0.22, y), (0.06, -0.02, y + 1.42), 0.026, 0.026, WOOD); F.box('straw', 0.14, 0.52, 0.18, 0.28, y, y + 0.16, 0xc79a4c, ''); F.lathe('metal', -0.5, 0.25, [(0.12, y), (0.16, y + 0.28), (0.145, y + 0.28), (0.12, y + 0.2)], 0x9fb6c4, 10); F.lathe('paint', -0.5, 0.25, [(0.14, y + 0.2), (0.0, y + 0.27)], 0x26262c, 8, cap=False)

# ---- the grandstand: a sitting room carried out on to the grass, the judges' table, chairs in two rows up the bank
def sofa(x, z, deg, col, w=1.9):
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -w / 2, w / 2, -0.45, 0.45); hold(0.5); T.box('sheet', -w / 2, w / 2, -0.45, 0.42, lo - 0.02, y + 0.3, dim(col, 0.85), 'b'); T.face('sheet', [(-w / 2, -0.28, y + 0.3), (w / 2, -0.28, y + 0.3), (w / 2, -0.46, y + 0.86), (-w / 2, -0.46, y + 0.86)], col, (0, 1, 0.3)); T.box('sheet', -w / 2, w / 2, -0.56, -0.45, lo, y + 0.88, dim(col, 0.9), 'b')
    for s in (-1, 1): T.box('sheet', *sorted((s * w / 2, s * (w / 2 + 0.17))), -0.56, 0.44, lo, y + 0.6, dim(col, 0.94), 'b')
    n = 3 if w > 1.5 else 1
    for i in range(n): q = -w / 2 + w * i / n; F.box('sheet', q + 0.015, q + w / n - 0.015, -0.3, 0.45, y + 0.3, y + 0.45 - 0.02 * (i == 1), dim(col, 1.06 - 0.04 * i), 'b'); F.box('sheet', q + 0.03, q + w / n - 0.03, -0.42, -0.27, y + 0.46, y + 0.84, dim(col, 1.03), 'b')
    hold(1.0); L.solid(T, -w / 2 - 0.17, w / 2 + 0.17, -0.56, 0.44, y + 0.86); return T, y
def rug(x, z, deg, w, d, cols):
    T = L.T(x, z, deg); hold(0.5); n = 14
    for i in range(n):
        for j in range(3): q = [(-w / 2 + w * (i + a) / n, -d / 2 + d * (j + b) / 3) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; T.small().face('sheet', [(*p, L.gy(T, *p) + 0.035) for p in q], cols[i % len(cols)], (0, 0, 1))
    hold(1.0)
rug(5881.0, -3018.4, 105, 3.8, 2.4, (0xb5566b, 0xe7c98f, 0xb5566b, 0x3f6f78, 0xe9e0cf, 0x3f6f78)); T, y = sofa(5882.3, -3018.6, 101, 0xb8747f); sofa(5880.7, -3021.1, 58, 0x8a9a6a, 0.8)
t = L.T(5882.9, -3020.9); F = t.small(); y = L.gy(t); F.lathe('metal', 0, 0, [(0.16, y), (0.16, y + 0.03), (0.015, y + 0.05), (0.015, y + 1.5)], 0xb99a58, 8); hold(0.25); F.lathe('lamp', 0, 0, [(0.25, y + 1.38), (0.14, y + 1.72)], 0xffd9a0, 12, cap=False); hold(1.0); L.pool(5882.4, -3019.8, 3.0, WARM, 0.42)
T = L.T(5880.5, -3018.3, 105); y = L.gy(T); F = T.small(); T.box('wood', -0.5, 0.5, -0.28, 0.28, y + 0.38, y + 0.42, 0x9a6b4a, ''); [F.box('wood', a - 0.025, a + 0.025, b - 0.025, b + 0.025, y - 0.03, y + 0.38, 0x7a5238, 'tb') for a in (-0.45, 0.45) for b in (-0.23, 0.23)]; L.boombox(5880.35, -3018.0, 100, y + 0.42)
for i, c in enumerate((0xc8453e, 0xe9d9a8, 0x5a86a8)): F.lathe('paint', 0.3 - 0.11 * i, 0.1 - 0.08 * (i % 2), [(0.033, y + 0.42), (0.033, y + 0.54)], c, 7)

T = L.T(5880.6, -3009.8, 98); F = T.small(); lo, y = L.foot(T, -1.3, 1.3, -0.35, 0.35); T.box('wood', -1.35, 1.35, -0.36, 0.36, y + 0.72, y + 0.76, 0xb08d68, ''); hold(0.5)      # (the judges)
for i in range(6): T.face('sheet', [(-1.35 + 0.45 * i, 0.37, y + 0.755), (-0.9 + 0.45 * i, 0.37, y + 0.755), (-0.9 + 0.45 * i, 0.4, y + 0.14), (-1.35 + 0.45 * i, 0.4, y + 0.14)], dim(0x3d4a72, 1.0 + 0.1 * (i % 2)), (0, 1, 0))
for s in (-1, 1): F.box('metal', s * 1.25 - 0.02, s * 1.25 + 0.02, -0.3, 0.3, lo - 0.05, y + 0.72, 0x6b6c75, 't')
L.word(F, 0, 0.415, y + 0.36, 'TUOMARIT', 0.2, 0xf3e3b8); hold(1.0); L.solid(T, -1.35, 1.35, -0.4, 0.4, y + 0.76)
for i, (e, w) in enumerate((('10', 0xf4f0e6), ('10', 0xf4f0e6), ('3', 0xf6dfa0))):
    u = 0.86 * (1 - i); F.box('wood', u - 0.02, u + 0.02, 0.2, 0.225, y + 0.76, y + 1.02, WOOD, ''); hold(0.5); F.box('paint', u - 0.27, u + 0.27, 0.225, 0.24, y + 0.96, y + 1.44, w, ''); L.word(F, u, 0.246, y + 1.05, e, 0.3, (0xb8323c, 0x2f5f95, 0x2b2d36)[i]); hold(1.0); X, Z = L.xz(T, u, -0.95); L.chair(X, Z, 98 + 8 * (i - 1), (0x5f9ea8, 0xc97a8a, 0xd9a24a)[i])
for i, (x, z, c) in enumerate(((5879.6, -3026.6, 0x5f9ea8), (5880.6, -3025.6, 0xc97a8a), (5882.7, -3027.5, 0x7d8f58), (5883.9, -3026.1, 0xd9a24a), (5878.9, -3014.2, 0x8f8bb0), (5879.3, -3013.1, 0x5f9ea8), (5883.4, -3013.7, 0xc97a8a), (5883.8, -3012.5, 0x4f8fb0), (5880.2, -3004.6, 0xd9a24a), (5880.0, -3003.3, 0x8f8bb0))): L.chair(x, z, 88 + 13 * (i % 4), c)
L.cooler(5880.3, -3024.6, 95); L.cooler(5884.2, -3014.7, 80, 0xc8655a); L.cooler(5879.2, -3012.1, 110, 0xe2b75a); L.grill(5884.6, -3030.0); L.tyres(5885.9, -3029.4, 3); L.rubbish(5886.8, -3024.4); L.parasol(5883.6, -3010.9, 0xe58f9e)
L.bunting([(5888.4, -3034.6), (5887.4, -3022.0), (5887.0, -3009.0), (5884.6, -2998.4)], 3.0); L.flood(5889.4, -3036.2, 62, 9.0, 2, throw=13, k=0.15)
for x, z, d, c in ((5887.0, -3044.6, 100, 0x4f8fb0), (5887.9, -3043.6, 96, 0xe0b25a), (5888.6, -3042.4, 104, 0xc0574f)): L.moped(x, z, d + 90, c)

# ---- the sign at the way in, an American on its head
T = L.T(5872.9, -3050.9, 215); L.pylon(5872.9, -3050.9, 215, 5.2, 3.1, rows=[('CRUISING', 0.5, PINK, 'neon'), ('KUUN KOLMAS PERJANTAI', 0.17, 0xfff2dc, True), ('KELLO 18', 0.3, AMBER, 'neon')], edge=CYAN); y = L.gy(T)
for s in (0, 180): L.neoncar(L.T(5872.9, -3050.9, 215 + s), 0, 0.02, y + 5.12, 2.9, AMBER, 'fin', PINK)

# ---- the lot beside the road: two rows with their noses to the way between them, a trailer in two of the bays, bulbs from strip to strip
W0, W1, E0, E1 = (5854.4, -3058.4), (5842.6, -3015.4), (5866.8, -3056.0), (5856.0, -3013.0)
L.row(W0, W1, 2.7, 285.5, ['volvo240 #6b1a1c', 'e36 #e3ab12', '', 'belair #2f9c9a', '', '', '', '', 'saab900 #0b0c0e', 'r32 ~3a3e44', '', 'mustang #16243f', 'e30 #1a1b1e'], 3)
L.row(E0, E1, 2.7, 104, ['', 'mustang #8f1216', 'volvo240 ~9aa2aa', '', '', 'ae86 #f0f0ec', 'e36 #5a2f94', '', 'v940 #5a1418', '', 'e30 #b01217', 'volvo240 #14233f', ''], 3)
L.under(5846.6 + 0.3, -3033.1, 105, VIOLET); L.under(5862.3, -3041.2, 105, CYAN)
L.trailer(5849.4, -3042.6, 285, 'MAKKARA', 0xe9b9a4, 0xf6ecd8, PINK); L.picnic(5850.2, -3037.6, 200); L.rubbish(5852.6, -3046.4); L.aframe(5852.2, -3039.2, 300, [('KAHVI', 0.17, 0xf6e6c4), ('PULLA', 0.17, 0xf0b7c6), ('MAKKARA', 0.13, 0xbfe3dc)])
for i, k in enumerate((('cruiser', 0x7d2f3a), ('cruiser', 0x26303f), ('naked', 0xd08a3a))): bike(L, 5863.8 - 0.35 * i, -3047.6 + 1.25 * i, 196 + 4 * i, k[1], k[0], lamp=i == 0)
L.lights([(5849.6, -3053.0), (5867.0, -3045.4), (5845.4, -3037.4), (5862.8, -3029.6), (5841.0, -3021.4), (5858.0, -3012.6)], 5.6, 0.8, step=0.85, glow=0.12)

# ---- the lane by the railway: the quiet end, old ones nose to nose
L.row((5786.6, -3078.0), (5775.0, -3034.0), 2.7, 285, [''] * 7 + ['s14 ~a01c2a', 'belair #7fa9c4', '', 'saab900 #5a0a10', 'v940 #f1f1ec', '', 'volvo240 #e6e4dc'], 3)
L.row((5798.6, -3074.6), (5786.6, -3031.6), 2.7, 105, [''] * 5 + ['s14 ~2b4f8a', 'mustang #17402a', '', 'ae86 #b3191b', 'saab900 ~4a4d50', 'e30 ~b9bdc1'], 3)
L.lights([(5797.6, -3063.4), (5776.2, -3056.4), (5795.4, -3049.0), (5773.0, -3040.8)], 5.2, 0.7, step=0.8)
L.barrel(5787.4, -3036.6); L.pallets(5789.7, -3037.6, 104, 4, cushion=0xb86f86); L.chair(5788.6, -3034.8, 142, 0x5f9ea8); L.chair(5786.9, -3034.4, 176, 0xd9a24a); L.cooler(5790.0, -3036.1, 104)
L.done()
