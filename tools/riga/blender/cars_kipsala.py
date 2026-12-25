"""The open ground before the exhibition hall on Kipsala (24 Dec 2026). Told of it: the country's motor show is held in that hall every spring, with prizes for the best tuned cars, and
outside it stunt drivers have shown what a car can do: over a jump, on two wheels. Here the doors stand open and the show is out on the gravel. One drives in between two ticket huts
under a gate of truss and neon, past three cars on lit round stages, a lorry of chrome, a wall of printed posters and the prizes' stand, and straight on, if one likes, up a ramp of planks,
through a hoop of flames over three flattened cars and down again: the ramps are floors, a car drives and flies over them. Beside them a saloon stands on its two left wheels, as
the stunt men leave it, propped for the pictures; a stand of coloured seats; burnt circles; tall flags along the south side, where the hall's own row of poles is. The way out is
the lane at the north end. Made up: every word, prize and poster, which cars, the ramp and the hoop.
    <Blender python> tools/riga/blender/cars_kipsala.py"""
from meetkit import *

import lorry

L = Life('cars_kipsala', (-1115.0, -445.0), 'riga'); R = L.r; A = At(L, -1114.5, -445.0, 0.0); TAU = 2 * math.pi        # (u east, v south, from the middle of the gravel)
gy = lambda u, v: M.ground(*A.w(u, v))

# ---- the gate: two huts, a truss from one to the other, the show's name in tube
def hut(u, v, deg, col, word='KASE'):
    """A ticket hut: boarded, a lit window with its shelf, a tented roof in two colours, the word over it."""
    T = A.T(u, v, deg); F = T.small(); lo, y = L.foot(T, -1.0, 1.0, -1.0, 1.0); a, H = 1.0, 2.35; hold(0.55); T.box('boards', -a, a, -a, a, lo - 0.1, y + H, col, 'bt'); T.box('paint', -a - 0.02, a + 0.02, -a - 0.02, a + 0.02, lo, y + 0.5, dim(col, 0.8), 'bt'); hold(0.25)
    T.box('lamp', -0.62, 0.62, a, a + 0.015, y + 1.05, y + 1.95, lambda p, q, e: mixed(0xffb87a, 0xffeccb, (e - y - 1.05) / 0.9), 'bt', True); hold(0.6); F.box('wood', -0.72, 0.72, a, a + 0.28, y + 0.98, y + 1.04, WHITE); [F.box('wood', p - 0.03, p + 0.03, a, a + 0.05, y + 1.04, y + 1.98, WHITE, '') for p in (-0.65, 0.0, 0.65)]; F.box('wood', -0.7, 0.7, a, a + 0.05, y + 1.95, y + 2.02, WHITE)
    C = [(-a - 0.3, -a - 0.3), (a + 0.3, -a - 0.3), (a + 0.3, a + 0.3), (-a - 0.3, a + 0.3)]
    for (p, q), (r, s) in zip(C, C[1:] + C[:1]):
        m = ((p + r) / 2, (q + s) / 2)
        for i in range(4): f = lambda t: (p + (r - p) * t, q + (s - q) * t, y + H); c = col if i % 2 else WHITE; T.face('sheet', [f(i / 4), f((i + 1) / 4), (0, 0, y + H + 1.25)], c, (m[0], m[1], 1.0)); g0, g1 = f(i / 4), f((i + 1) / 4); T.face('sheet', [g0, g1, (g1[0], g1[1], y + H - 0.24), (g0[0], g0[1], y + H - 0.24)], dim(c, 0.93), (m[0], m[1], 0))
    hold(1.0); L.word(F, 0, a + 0.31, y + 2.13, word, 0.17, 0x3b3158); L.solid(T, -a, a, -a, a, y + 3); L.pool(*L.xz(T, 0, 2.0), 1.9, WARM, 0.18)
V0 = 46.0
hut(-16.0, V0, -24, 0xf08fb4); hut(-0.6, V0, 24, 0x7fc8c4, 'BIĻETES')
T = A.T(-8.4, V0 - 2.2); y = L.gy(T); W, H = 5.9, 5.6
for s in (-1, 1): truss(T, (s * W, y), (s * W, y + H), 0xc9cdd6, 0.22); T.box('concrete', s * W - 0.6, s * W + 0.6, -0.6, 0.6, y - 0.1, y + 0.2, 0xb9b4ae, 'b'); L.solid(T, s * W - 0.35, s * W + 0.35, -0.35, 0.35, y + 4)
truss(T, (-W, y + H - 0.2), (W, y + H - 0.2), 0xc9cdd6, 0.22)
for s in (1, -1):
    t = A.T(-8.4, V0 - 2.2, 0 if s > 0 else 180); hold(0.5); t.box('metal', -4.3, 4.3, 0.23, 0.3, y + H - 1.55, y + H + 0.45, 0x35304f, ''); hold(1.0)
    L.neon(t, -2.0, 0.31, y + H - 0.78, 'AUTO', 0.95, CYAN, 'slant'); L.neon(t, 2.0, 0.31, y + H - 0.78, 'ŠOVS', 0.95, PINK, 'slant'); L.word(t.small(), 0, 0.32, y + H - 1.32, 'SKAŅA  DŪMI  HROMS', 0.27, 0xffe2b0, 'lamp', lit=True); L.tube(t, [(-4.22, 0.33, y + H - 1.47), (4.22, 0.33, y + H - 1.47), (4.22, 0.33, y + H + 0.37), (-4.22, 0.33, y + H + 0.37), (-4.22, 0.33, y + H - 1.47)], AMBER, 0.022)
L.pool(*A.w(-8.4, V0 - 2), 5.5, PINK, 0.14, oval=1.4)
barriers(L, [A.w(-13.6, 49.4), A.w(-13.9, 54.4)], solid=True); barriers(L, [A.w(-2.8, 49.4), A.w(-2.4, 54.0)], solid=True)

# ---- flags on the hall's own row of poles
FL = ((0xf08fb4, 0xfff3e4, 0x7f8fd0), (0x6fc3bb, 0xfff3e4, 0xf0b05a), (0x8f7fc0, 0xf5c0d0, 0xfff3e4), (0xf0c63e, 0xfff3e4, 0x4f86c6))
for i in range(12): L.flags(-1113.0 + i * 4.0, -388.6 - i * 0.62, 7.6, FL[i % 4], 0.35 + 0.12 * math.sin(i * 1.3), 0.95, 3.4)

# ---- three stages that turn, along the way in
stage(L, *A.w(5.0, 33.5), 62, 'r32 #5b3a86', 0xb88cff, card='LUNA'); stage(L, *A.w(5.0, 23.5), 84, 'cgt ~c9ccd4', 0x7fe0e4, card='KOMĒTA'); stage(L, *A.w(5.0, 13.5), 104, 'mustang #8f1216', 0xff9ab8, card='LIESMA')

# ---- the prizes: a stand of three steps, cups on it, a wall of light trusses behind
T = A.T(6.6, 45.4, 58); F = T.small(); y = L.gy(T); hold(0.45)
for u, h, c, n in ((0, 0.75, 0xf0c063, '1'), (-1.25, 0.52, 0xcfd3dc, '2'), (1.25, 0.34, 0xd99a72, '3')):
    T.box('paint', u - 0.6, u + 0.6, -0.55, 0.55, y - 0.05, y + h, c, 'b'); L.word(F, u, 0.565, y + h * 0.5 - 0.13, n, 0.26, 0x4a3a5c)
    r = 0.13 + 0.03 * (h > 0.6); g = y + h; hold(0.6); F.lathe('metal', u, 0, [(r * 0.8, g), (r * 0.7, g + 0.05), (r * 0.2, g + 0.1), (r * 0.2, g + 0.2), (r * 0.8, g + 0.3), (r * 1.1, g + 0.52), (r * 1.05, g + 0.53), (r * 0.6, g + 0.36)], mixed(c, 0xfff0c0, 0.3), 12, cap=False); [F.tube('metal', [(u + s * r * 0.95, 0, g + 0.47), (u + s * r * 1.55, 0, g + 0.43), (u + s * r * 0.75, 0, g + 0.28)], 0.013, c, 4) for s in (-1, 1)]; hold(0.45)
hold(1.0); L.solid(T, -1.9, 1.9, -0.6, 0.6, y + LOW); truss(T, (-2.6, y), (-2.6, y + 3.3), v=-1.2); truss(T, (2.6, y), (2.6, y + 3.3), v=-1.2); hold(0.4); T.box('sheet', -2.4, 2.4, -1.22, -1.18, y + 0.5, y + 3.2, lambda u, v, q: mixed(0xf5a0b8, 0x7f6fc0, (q - y - 0.5) / 2.7), 'bt'); hold(1.0); L.word(F, 0, -1.16, y + 2.4, 'TŪNINGA BALVA', 0.36, 0xfff3e4, 'lamp', lit=True); L.word(F, 0, -1.16, y + 2.02, 'KRĀSA · SKAŅA · GAISMA', 0.17, 0xffe2b0, 'lamp', lit=True); L.solid(T, -2.8, 2.8, -1.4, -1.0, y + 3); L.pool(*L.xz(T, 0, 1.6), 3.0, 0xffc890, 0.13)

# ---- a wall of printed posters, boards on posts along the east side
T = A.T(14.2, 21.0, 90); F = T.small(); y = L.gy(T); hold(0.6); T.box('boards', -7.6, 7.6, -0.12, 0, y + 0.35, y + 3.1, 0xe9d9c8, 'b'); T.box('wood', -7.7, 7.7, -0.18, 0.12, y + 3.1, y + 3.2, WHITE, 'b'); [T.box('wood', p - 0.07, p + 0.07, -0.26, -0.12, y - 0.1, y + 3.1, 0xb99a78) for p in (-7.4, -3.7, 0, 3.7, 7.4)]; hold(1.0); L.solid(T, -7.6, 7.6, -0.2, 0.1, y + 3)
PO = [dict(bg=(0xf58fae, 0x4a3a86), sun=(0.5, 0.56, 0.3, 0xff8a7a), road=0x3a3056, rows=[('NAKTS BRAUCIENS', 0.9, 0.15, 0xfff0d8, 'slant')]),
      dict(bg=(0xf6e3c8, 0xf6e3c8), car=('box', 0.5, 0.36, 0.86, 0xc8453e, 38), stripes=[(0.12, 0.03, 0xc8453e), (0.17, 0.015, 0xc8453e)], rows=[('UZ DIVIEM', 0.86, 0.19, 0x3b3158, 'sans'), ('RITEŅIEM', 0.775, 0.19, 0xc8453e, 'sans')]),
      dict(bg=(0x7fd0cc, 0xe8f4ea), car=('coupe', 0.5, 0.46, 0.8, 0x5a3f9c, 16), sun=(0.5, 0.52, 0.33, 0xf5b04a), rows=[('LĒCIENS', 0.86, 0.26, 0x3b3158, 'slant'), ('SVĒTDIEN 15.00', 0.06, 0.13, 0x3b3158, 'slim')]),
      dict(bg=(0x2f2850, 0x2f2850), stripes=[(0.3, 0.02, 0xff7fae), (0.335, 0.02, 0xffb27a), (0.37, 0.02, 0xffe08a), (0.405, 0.02, 0x7fe0d8)], car=('hatch', 0.5, 0.44, 0.8, 0xf4efe6, 0), rows=[('ZEMĀK', 0.86, 0.28, 0x7fe0d8, 'sans'), ('PLATĀK', 0.755, 0.28, 0xff7fae, 'sans')]),
      dict(bg=(0xfdf3e4, 0xf3b7c4), sun=(0.5, 0.47, 0.36, 0xe8506a), car=('van', 0.5, 0.3, 0.72, 0xf4efe6, 0), rows=[('MIKROAUTOBUSU', 0.9, 0.14, 0x7a2f4c, 'slim'), ('VASARA', 0.8, 0.27, 0x7a2f4c, 'diner')]),
      dict(bg=(0xf0b45a, 0xe86a7a), road=0x5a2f4c, car=('box', 0.5, 0.42, 0.5, 0x3a2f4c, 0), rows=[('SKAĻĀKAIS', 0.86, 0.22, 0xfff3e0, 'slant'), ('UZVAR', 0.77, 0.2, 0x5a2f4c, 'slant')]),
      dict(bg=(0x5a86b8, 0xbfe0e8), stripes=[(0.2, 0.13, 0xf4efe6), (0.45, 0.13, 0xf4efe6)], car=('coupe', 0.5, 0.36, 0.84, 0xe8c23c, 0), rows=[('HROMS', 0.86, 0.27, 0x2f3a5c, 'serif'), ('UN BENZĪNS', 0.775, 0.17, 0x2f3a5c, 'serif')]),
      dict(bg=(0x3a2a5a, 0xe87f9e), sun=(0.5, 0.5, 0.34, 0xffc46a), car=('hatch', 0.5, 0.42, 0.7, 0x33284c, -24), rows=[('KASKADIERI', 0.87, 0.2, 0xfff0d8, 'sans')])]
for i, q in enumerate(PO): poster(T, -6.55 + i * 1.87, 0.012, y + 0.55, 1.68, 2.36, tilt=(0.6, -0.8, 0.3, 0, -0.5, 0.9, -0.3, 0.4)[i], **q)
for p in (-5.6, -1.9, 1.9, 5.6): F.bar('metal', (p, 0.1, y + 3.15), (p, 0.62, y + 3.5), 0.03, 0.03, DARK, skip='az'); hold(0.3); F.box('lamp', p - 0.16, p + 0.16, 0.52, 0.72, y + 3.42, y + 3.46, 0xffecc8, 't', True); hold(1.0); L.pool(*L.xz(T, p, 0.9), 1.7, WARM, 0.2, oval=1.2, deg=90)

# ---- the lorry of chrome with a car on its bed, along the east side
t, y = lorry.lorry(L, *A.w(11.4, 2.0), 0, 'ZIEMEĻVĒJŠ', 0x7a5fb8, 0xf5a7bd, PINK); lorry.trailer(L, t, y, -13.4, -2.2, 1.25); t.box('boards', -13.4, -2.2, -1.24, 1.24, y + 1.13, y + 1.25, 0xb99a78, ''); L.solid(t, -13.4, -2.2, -1.26, 1.26, y + 1.3)
for q, c in ((-10.85, 'supra #d4500f'), (-6.1, 'escort2 #e8c23c')): p = L.xz(t, q, 0); L.car(*p, 0, c, lift=round(y + 1.25 - M.ground(*p), 2))
L.aframe(*A.w(8.2, 6.4), 80, [('NEAIZTIKT', 0.12, 0xffc4d4), ('LŪDZU', 0.12, WHITE)])

# ---- the tuned ones side by side over the way, their noses to it, light under some
TUNED = ('e36 #5a2f94', 'e30 #c8453e', 'evo6 ~5a6a8c', '', 'golf2 #b01217', 'rx7 #c9ccd0', 'v940 #e0a83c', '', 'w201 ~2f6f6a', 'audi200 #f0ede4')
for i, c in enumerate(TUNED):
    if c: A.car(-21.4 + R.uniform(-0.2, 0.2), 6.6 + i * 3.1, -90 + R.uniform(-2, 2), c, neon=(PINK, None, CYAN, None, VIOLET, None, AMBER, None, CYAN, None)[i])
for v, d, c in ((16.0, -80, 0x5f9ea8), (16.9, -100, 0xe58f9e), (28.4, -90, 0x8f7fc0), (29.3, -95, 0xe0b45a)): A.do('chair', -21.0, v, d, c)
A.do('cooler', -20.6, 15.1, 20); A.do('boombox', -20.4, 27.5, -90)
lanes = [A.w(-17.6, 5.0), A.w(-17.6, 16.4), A.w(-17.6, 27.8), A.w(-17.6, 38.6)]; L.bunting(lanes, 3.6, step=0.6)

# ---- the pen of the stunt show: the jump, planks on scaffolding, over three flattened cars, a hoop of flames on it
RU, W = -7.6, 1.95; V = (-6.5, -16.0, -21.4, -31.4); g = [gy(RU, v) for v in V]; top = max(g) + 1.5; T = A.T(RU, 0); F = T.small()
for (v0, y0), (v1, y1) in (((V[0], g[0] + 0.02), (V[1], top)), ((V[1], top), (V[2], top)), ((V[3], g[3] + 0.02), (V[2], top))):
    n = max(4, round(abs(v1 - v0) / 0.42)); hold(0.7)
    for i in range(n):                                              # (planks across, some of them painted)
        a, b = i / n, (i + 0.965) / n; va, vb, ya, yb = v0 + (v1 - v0) * a, v0 + (v1 - v0) * b, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b; c = (0xe8506a, 0xfaf0e4)[i % 2] if (y0 == y1 and i in (0, 1, n - 1, n - 2)) or (y0 != y1 and i > n - 4) else dim(0xd2ac7f, 0.88 + 0.2 * noise(i, v0)); T.face('wood', [(-W, va, ya), (W, va, ya), (W, vb, yb), (-W, vb, yb)], c, (0, 0, 1))
    for s in (-1, 1): T.face('wood', [(s * W, v0, y0), (s * W, v1, y1), (s * W, v1, y1 - 0.16), (s * W, v0, y0 - 0.16)], 0xb08a60, (s, 0, 0)); T.face('paint', [(s * (W - 0.02), v0, y0 + 0.012), (s * (W - 0.22), v0, y0 + 0.012), (s * (W - 0.22), v1, y1 + 0.012), (s * (W - 0.02), v1, y1 + 0.012)], 0xfaf0e4, (0, 0, 1))
    P = [A.w(RU - W, v0), A.w(RU + W, v0), A.w(RU + W, v1), A.w(RU - W, v1)]; L.S.slab(P, [(*P[0], y0), (*P[1], y0), (*P[2], y1)])
    hold(0.7); m = max(2, round(abs(v1 - v0) / 1.9))
    for i in range(m + 1):                                          # (what it stands on)
        t = i / m; v, h = v0 + (v1 - v0) * t, y0 + (y1 - y0) * t - 0.14; b = gy(RU, v)
        if h - b > 0.25:
            for s in (-1, 1): F.bar('metal', (s * (W - 0.12), v, b), (s * (W - 0.12), v, h), 0.05, 0.05, 0xf0c63e if y0 == y1 else 0x9aa1a8, skip='az')
            if h - b > 0.7: F.bar('metal', (-W + 0.12, v, b + 0.1), (W - 0.12, v, h - 0.05), 0.03, 0.03, 0x9aa1a8, skip='az')
    hold(1.0)
for i, (v, c) in enumerate(((-17.0, 0x6f8fae), (-18.7, 0xd9a24a), (-20.4, 0xb8657a))): x, z = A.w(RU + 0.1, v); L.wreck(x, z, 3 - 4 * i, c, crush=0.42, solid=False)
for s in (-1, 1): L.solid(A.T(RU, -18.7), s * W - 0.1, s * W + 0.1, -2.6, 2.6, top - 0.35)
q = lambda a, r: (r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))); y = top + 1.15; r = 2.62; N = 22; v = -18.7; hold(0.6); T.tube('metal', [(q(a, r)[0], v, q(a, r)[1]) for a in [-28 + 236 * i / 16 for i in range(17)]], 0.07, 0x4a4b55, 5)
for s in (-1, 1): T.bar('metal', (s * r * math.cos(math.radians(28)), v, y - r * math.sin(math.radians(28))), (s * 2.6, v, gy(RU + s * 2.6, v)), 0.1, 0.1, 0x4a4b55, skip='az'); F.bar('metal', (s * 2.45, v, y - 0.8), (s * 3.3, v, gy(RU + s * 3.3, v)), 0.06, 0.06, 0x4a4b55, skip='az'); L.solid(A.T(RU, v), *sorted((s * 2.5, s * 2.75)), -0.15, 0.15, top + 1.5)
hold(0.12)
for i in range(N):                                                  # (its flames, tongues of light bent back by the wind)
    a = -24 + 228 * i / (N - 1); h = 0.42 + 0.34 * noise(i, 5); p, e = q(a, r), q(a, r + h); d = 0.13; o = (math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90))); up = 0.22 * h
    for k, c, w in ((1.0, 0xff6a3c, d), (0.62, 0xffb84a, d * 0.62), (0.34, 0xfff0b0, d * 0.4)):
        t = (p[0] + (e[0] - p[0]) * k, p[1] + (e[1] - p[1]) * k + up * k)
        for s in (1, -1): F.face('lamp', [(p[0] - o[0] * w, v + s * 0.03 * (2 - k), p[1] - o[1] * w), (p[0] + o[0] * w, v + s * 0.03 * (2 - k), p[1] + o[1] * w), (p[0] + (t[0] - p[0]) * 0.5 + o[0] * w * 0.9, v + s * 0.03 * (2 - k), p[1] + (t[1] - p[1]) * 0.5 + o[1] * w * 0.9), (t[0], v, t[1]), (p[0] + (t[0] - p[0]) * 0.5 - o[0] * w * 0.8, v + s * 0.03 * (2 - k), p[1] + (t[1] - p[1]) * 0.5 - o[1] * w * 0.8)], c, (0, s, 0), True)
hold(1.0); L.halo(A.T(RU, v), 0, 0.12, y, 4.6, 4.4, 0xff8a3c, 0.16, 18); L.halo(A.T(RU, v, 180), 0, 0.12, y, 4.6, 4.4, 0xff8a3c, 0.16, 18)
for s in (-1, 1): L.pool(*A.w(RU + s * 3.6, v), 2.6, 0xff8a3c, 0.16)

# ---- the saloon on two wheels, propped, and the little ramp it went up by
u0, vv = 5.6, -14.0; y = gy(u0, vv); T, n = carshape(L, 'e30', 0xe8c23c, *A.w(u0, vv), 180, y + 0.53, roll=40); F = T.small(); hold(0.6)
F.bar('metal', (1.05, 0.7, y), (0.72, 0.7, y + 1.35), 0.07, 0.07, 0xe8506a, skip='az'); F.bar('metal', (1.05, -0.8, y), (0.72, -0.8, y + 1.35), 0.07, 0.07, 0xe8506a, skip='az'); F.bar('metal', (1.05, -0.9, y + 0.05), (1.05, 0.8, y + 0.05), 0.07, 0.07, 0xe8506a); hold(1.0); L.solid(T, -1.2, 1.3, -2.1, 2.2, y + 2.1)
t = A.T(5.0, -7.4); h = 0.75; hold(0.7); a, b = gy(5.0, -4.6), gy(5.0, -9.6); t.face('wood', [(-0.35, 2.8, a + 0.02), (0.35, 2.8, a + 0.02), (0.35, -2.2, b + h), (-0.35, -2.2, b + h)], 0xe8506a, (0, 0, 1)); [t.face('wood', [(s * 0.35, 2.8, a), (s * 0.35, -2.2, b), (s * 0.35, -2.2, b + h)], 0xb08a60, (s, 0, 0)) for s in (-1, 1)]; t.face('wood', [(-0.35, -2.2, b), (0.35, -2.2, b), (0.35, -2.2, b + h), (-0.35, -2.2, b + h)], 0xb08a60, (0, -1, 0)); hold(1.0); L.solid(t, -0.35, 0.35, -2.2, 0.4, b + h)
easel(L, *A.w(8.8, -10.6), 60, [('UZ DIVIEM', 0.15, WHITE), ('RITEŅIEM', 0.15, 0xffc4d4), ('47 METRI', 0.13, 0xfff0b8)], 1.0, 1.0)

# ---- the ring's floor, its edge, its stand of seats, its voice
for u, v, r, n, s in ((5.0, -34.5, 5.6, 1.8, 0.3), (6.4, -33.4, 3.8, 2.2, 2.0), (3.6, -46.6, 4.6, 1.7, 1.0)): L.donut(*A.w(u, v), r, n, s, dark=0.5)
L.burn(A.w(RU, 6.5), A.w(RU + 0.2, -4.0), 0.3, dark=0.5); L.burn(A.w(RU + 0.4, -33.0), A.w(RU + 3.5, -47), 2.2, dark=0.52); L.burn(A.w(RU, -36), A.w(-12.0, -44), -1.6, dark=0.55)
E_ = 15.6
barriers(L, [A.w(-15.4, 1.0), A.w(-15.4, -36.0)]); barriers(L, [A.w(-15.4, -49.0), A.w(-15.4, -57.0), A.w(E_ - 2, -57.0), A.w(E_, -54.0), A.w(E_, -28.0)]); barriers(L, [A.w(-2.0, 1.0), A.w(8.0, 1.0)])
for i in range(9): u, v = 2.2 + 1.35 * i, -57.8; A.do('tyres', u, v, 3, solid=False) if i % 2 else A.do('tyres', u, v, 2, solid=False)
T = A.T(14.6, -13.0, 90); F = T.small(); y = L.gy(T); SE = (0xf08fb4, 0x7fc8c4, 0xf0c063, 0x8f7fc0)
for i in range(4):
    v0, h = 0.9 - i * 0.8, y + 0.4 + i * 0.4; hold(0.7); T.box('metal', -8.0, 8.0, v0 - 0.8, v0, h - 0.06, h, 0xb9bec8, ''); T.face('metal', [(-8.0, v0, h - 0.4), (8.0, v0, h - 0.4), (8.0, v0, h), (-8.0, v0, h)], 0x7d828d, (0, 1, 0)); F.box('metal', -7.9, 7.9, v0 - 0.48, v0 - 0.4, h + 0.02, h + 0.3, 0x7d828d, 'bt'); hold(0.45)
    for j in range(20): e = -7.6 + j * 0.8; F.box('paint', e - 0.21, e + 0.21, v0 - 0.62, v0 - 0.24, h + 0.3, h + 0.35, SE[(j // 5) % 4], ''); F.face('paint', [(e - 0.21, v0 - 0.62, h + 0.35), (e + 0.21, v0 - 0.62, h + 0.35), (e + 0.21, v0 - 0.7, h + 0.68), (e - 0.21, v0 - 0.7, h + 0.68)], SE[(j // 5) % 4], (0, 1, 0.2))
for p in (-8.0, -2.7, 2.7, 8.0): T.bar('metal', (p, -2.3, y), (p, -2.3, y + 2.6), 0.07, 0.07, 0x7d828d, skip='az')
T.bar('metal', (-8, -2.3, y + 2.55), (8, -2.3, y + 2.55), 0.06, 0.06, 0x7d828d); hold(1.0); L.solid(T, -8.0, 8.0, -2.4, 0.95, y + 2.4); L.bunting([A.w(11.6, -21.6), A.w(11.6, -13.0), A.w(11.6, -4.4)], 3.4, step=0.55)
A.do('speakers', 13.0, -2.4, 70, 3); A.do('speakers', 13.0, -24.0, 110, 3); A.do('flood', 14.6, -26.6, 80, 8.0, 2, COOL, 9.0, 0.16)
L.banner(A.w(-1.6, 1.6), A.w(7.6, 1.6), 1.5, 'KASKADIERU LAUKUMS', 0.5, 0x5a3f8c, 0xffe9c8, posts=True); L.barrel(*A.w(-14.9, -14.0)); L.barrel(*A.w(-14.9, -23.6))
for u, v, d, c in ((9.4, -46.5, 100, 'lada #e8c23c'), (9.6, -50.4, 84, 'saab900 #b5333a')): A.do('flatbed', u, v, d + 90); A.car(u, v, d, c, lift=0.62)
A.car(-11.4, -52.6, 140, 'hiace #f0ede4')

# ---- waffles and coffee by the gate
L.trailer(*A.w(11.8, 37.4), 90, 'VAFELES', 0xf6d79a, 0xfdf3ea, PINK); L.trailer(*A.w(12.4, 43.2), 96, 'KAFIJA', 0xb5a3dc, 0xfdf3ea, AMBER, 3.6); A.do('picnic', 7.4, 38.8, 20); A.do('parasol', 8.0, 40.9, 0xf08fb4); A.do('rubbish', 9.6, 34.9)
L.lights([(*A.w(-2.0, 38.6), 4.0), (*A.w(9.2, 36.4), 4.0), (*A.w(9.4, 48.4), 4.0)], posts=(0, 1, 2), step=0.8, glow=0.045)
L.cones([A.w(u, v) for u, v in ((-12.6, 3.2), (-2.8, 3.2), (-12.6, -2.6), (-2.6, -2.6), (-14.4, -37.6), (-14.4, -47.4))])
L.done()
