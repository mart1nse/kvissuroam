"""The straight at Kyläsaari (24 Dec 2026). When the police closed in on the street races of Ruoholahti, around 1985, the crowd found an empty straight road beside
the city's waste incinerator at Kyläsaari, away from everybody's eyes. Which street it was is not told; Kyläsaarenkatu runs straight past that brick house for some 430 m, and the incinerator burns nothing
any more and its chimney is gone. Here is the ghost of one of those nights: two marks across the road and the burnt lines away from them, lanterns along both kerbs as on a
runway, those who are next waiting at the kerb, a sofa and a floor lamp on the corner, the breakers' yards with their wrecks behind a painted wall, and over the roofs
the chimney again, drawn in thin tube where it stood.
    <Blender python> tools/hel/blender/cars_kylasaari.py"""
import contextlib
import math

from carlife import AMBER, COOL, CYAN, DARK, GLOW, LIME, Life, M, PINK, RED, STEEL, VIOLET, WARM, WHITE, WOOD
from hel import dim, mixed
from parts import hold
from street import noise

L = Life('cars_kylasaari', (1642.0, 6900.0)); R = L.r
# the street's own frame: t metres down the road from the start (north-west), n metres to the right of its middle; the kerbs lie at n = 6.64 to either side
X0, Z0, DX, DZ = 1652.15, 6916.0, -0.6345, -0.7729
P = lambda t, n=0.0: (X0 + DX * t - DZ * n, Z0 + DZ * t + DX * n)
DOWN, BACK, IN_R, IN_L = 140.6, 320.6, 50.6, 230.6                             # (what looks down the road, back at the start, in from the right kerb, in from the left one)
KERB = 6.64


@contextlib.contextmanager
def walk(h=0.12):
    """What stands on a pavement: a kerb's height over the map's ground."""
    g = M.ground; M.ground = lambda x, z: g(x, z) + h
    try: yield
    finally: M.ground = g


def shine(a, b, w0, w1, k, col, n=7, fade=1.6):
    """Light lying along the road from a to b (t, n), w0 wide at its beginning and w1 at its end, going out."""
    c = [(((col >> s) & 255) / 255) ** 2.2 * k * GLOW for s in (16, 8, 0)]; m = 4
    def Q(i, j): e = (i / n) ** 1.25; w = (w0 + (w1 - w0) * e) * (j / m - 0.5); p = P(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + w); return (*L.S.uv(p), M.ground(*p) + 0.032)
    f = lambda i, j: tuple(q * min(1, i / n * 5) * (1 - i / n) ** fade * math.sin(math.pi * j / m) for q in c)
    for i in range(n):
        for j in range(m): q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)); L.raw('glow', [Q(*e) for e in q], [f(*e) for e in q])


small = L.pool
def pool(x, z, r, col, k=0.35, n=14, oval=1.0, deg=0.0):
    """Light on uneven ground: as the box's own, but laid in squares of a metre, so the slope does not come through it."""
    if r < 2.4: return small(x, z, r, col, k, n, oval, deg)
    c = [(((col >> s) & 255) / 255) ** 2.2 * k * GLOW for s in (16, 8, 0)]; a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); R1 = math.ceil(r * max(1, oval)); X0, Z0 = round(x), round(z)
    def K(X, Z): e, w = (X - x) * ca + (Z - z) * sa, -(X - x) * sa + (Z - z) * ca; q = 1 - math.hypot(e / oval, w) / r; return max(0.0, q) ** 2 * (0.6 + 0.4 * max(0, q)); 
    P = lambda X, Z: (*L.S.uv((X, Z)), M.ground(X, Z) + 0.035)
    for i in range(-R1, R1 + 1):
        for j in range(-R1, R1 + 1):
            q = [(X0 + i, Z0 + j), (X0 + i + 1, Z0 + j), (X0 + i + 1, Z0 + j + 1), (X0 + i, Z0 + j + 1)]; k1 = [K(*p) for p in q]
            if max(k1) > 0.004: L.raw('glow', [P(*p) for p in q], [tuple(v * w for v in c) for w in k1])
L.pool = pool


# ---- the start: a strip of pale tape across each lane and a thinner one behind it, worn through by those who have stood on them
hold(0.5)
for n0 in (-2.35, 2.35):
    for t0, w, half, seed in ((0.0, 0.13, 1.55, 1), (-0.95, 0.06, 1.3, 2)):
        u = -half
        while u < half:
            e = u + 0.12 + 0.55 * noise(int(u * 9), seed, int(n0)); e = min(e, half); q = [P(t0 + s * w / 2 + 0.02 * noise(int(u * 7), s, 3), n0 + a) for s, a in ((-1, u), (-1, e), (1, e), (1, u))]
            if abs(abs((u + e) / 2) - 0.72) > 0.2 or noise(int(u * 5), seed, 4) > 0.6: L.k.face('floor', [(*L.S.uv(p), M.ground(*p) + 0.02) for p in q], dim(0xfff8ee, 0.9 + 0.1 * noise(int(u * 5), seed)), (0, 0, 1))
            u = e + (0.03 if noise(int(u * 11), seed, 5) > 0.5 else 0.0)
    shine((-0.25, n0), (0.3, n0), 3.6, 3.6, 0.3, 0xffe6f0, 3, 0.5); shine((-1.05, n0), (-0.8, n0), 3.0, 3.0, 0.2, 0xffe6f0, 3, 0.5)
hold(1.0)

# ---- burnt rubber: the last pair's lines, those of an hour ago under them, the patches where they warmed their tyres, and one that did not get away straight
for n0, a, b, e in ((-2.35, -1.4, 41.0, 0.18), (2.4, -1.6, 47.0, -0.12)): L.burn(P(a, n0), P(b, n0), e, dark=0.34)
for n0, a, b, e in ((-2.7, 0.2, 29.0, 0.35), (2.05, -0.6, 33.0, 0.3), (-2.0, 4.0, 52.0, -0.3), (2.85, 7.0, 60.0, -0.4)): L.burn(P(a, n0), P(b, n0), e, dark=0.62)
for n0 in (-2.35, 2.4):
    for i in range(3): L.burn(P(-9.5 + i * 1.3, n0 + 0.16 * (i - 1)), P(-1.7 - 0.6 * i, n0 + 0.1 * (1 - i)), 0.1 * (i - 1), dark=0.5)
for e in (0.0, 1.45): L.skid([P(20 + 1.0 * i, 2.4 + e - 0.72 + 1.5 * math.sin(i * 0.3) * min(1, i / 9) - 0.05 * i) for i in range(30)], 0.2, 0.55)
L.donut(*P(-37, 0.3), 3.6, 1.7, 0.6, dark=0.5)

# ---- a starting light somebody built of a timber post and a lorry's lamps: both are on their marks, the last amber is lit
with walk():
    T = L.T(*P(5.2, 7.7), BACK - 14); F = T.small(); y = L.gy(T); T.box('wood', -0.45, 0.45, -0.4, 0.4, y, y + 0.1, 0x9a7d5e, 'b'); T.box('wood', -0.06, 0.06, -0.07, 0.05, y + 0.1, y + 3.0, 0xa88a68, 'b'); [F.bar('wood', (s * 0.4, -0.02, y + 0.1), (s * 0.05, -0.02, y + 0.95), 0.06, 0.05, 0x9a7d5e) for s in (-1, 1)]
    hold(0.6); T.box('paint', -0.36, 0.36, 0.05, 0.13, y + 1.35, y + 3.05, 0x26262d, ''); hold(1.0)
    for s in (-1, 1):
        for i, (c, lit) in enumerate(((WHITE, 1), (AMBER, 0), (AMBER, 0), (AMBER, 1), (LIME, 0), (RED, 0))):
            u, v, e = s * 0.17, 0.13, y + 2.86 - i * 0.27; r = 0.055 if i == 0 else 0.095; hold(0.2 if lit else 0.7); F.face('lamp' if lit else 'paint', [(u + r * math.cos(math.pi * k / 5), v + 0.02, e + r * math.sin(math.pi * k / 5)) for k in range(10)], mixed(c, 0xffffff, 0.45) if lit else dim(c, 0.38), (0, 1, 0), bool(lit)); hold(1.0)
            for k in range(5): a, b = math.pi * (k + 0.0) / 5, math.pi * (k + 1) / 5; q = r + 0.015; F.face('rust', [(u + q * math.cos(a), v, e + q * math.sin(a)), (u + q * math.cos(b), v, e + q * math.sin(b)), (u + q * math.cos(b), v + 0.13 * math.sin(b) + 0.02, e + q * math.sin(b)), (u + q * math.cos(a), v + 0.13 * math.sin(a) + 0.02, e + q * math.sin(a))], 0x33333b, (math.cos(a), 0, math.sin(a)))
            if lit: L.halo(T, u, v + 0.03, e, 0.5 if i else 0.25, 0.5 if i else 0.25, c, 0.5)
    F.box('paint', 0.62, 0.95, -0.12, 0.12, y, y + 0.24, 0x2b2b33, 'b'); F.tube('paint', [(0.7, 0.0, y + 0.26), (0.55, 0.1, y + 0.3), (0.3, 0.05, y + 0.12), (0.08, 0.0, y + 0.4), (0.07, 0.03, y + 1.3)], 0.015, 0xc0483c, 4); L.S.solid(*P(5.2, 7.7), BACK - 14, 0.5, 0.42, y + 3)
    L.pool(*P(4.2, 6.9), 2.6, AMBER, 0.16)

# ---- lanterns along both kerbs, one every dozen metres, red ones where it ends, and there a fire on each side
def lantern(t, n, c):
    x, z = P(t, n); T = L.T(x, z, BACK + R.uniform(-9, 9)); F = T.small(); y = L.gy(T); h = 0.86 + R.uniform(-0.06, 0.06); T.box('wood', -0.16, 0.16, -0.16, 0.16, y, y + 0.06, 0x8f755a, 'b')
    for i in range(4): F.box('paint', -0.035, 0.035, -0.025, 0.025, y + 0.06 + (h - 0.06) * i / 4, y + 0.06 + (h - 0.06) * (i + 1) / 4, 0xd8453f if i % 2 else WHITE, 'tb')
    T.box('metal', -0.1, 0.1, -0.1, 0.1, y + h, y + h + 0.05, 0x3a3a44, 'b'); T.box('metal', -0.1, 0.1, -0.1, 0.1, y + h + 0.29, y + h + 0.34, 0x3a3a44, 'b'); hold(0.2); u, v = L.S.uv((x, z)); L.k.lathe('lamp', u, v, [(0.075, y + h + 0.05), (0.1, y + h + 0.17), (0.075, y + h + 0.29)], mixed(c, 0xffffff, 0.25), 6, cap=False); hold(1.0)
    F.tube('metal', [(-0.08, 0, y + h + 0.34), (-0.05, 0, y + h + 0.45), (0.05, 0, y + h + 0.45), (0.08, 0, y + h + 0.34)], 0.008, 0x55565e, 3); L.halo(T, 0, 0.12, y + h + 0.17, 0.75, 0.75, c, 0.42, n=8); L.pool(x, z, 1.6, c, 0.3, n=8)
with walk():                                                          # (none in the side road's mouth, on the right after the start)
    for i in range(10):
        for s in (-1, 1)[:1 if i == 0 else 2]: lantern(14 + 11.5 * i + R.uniform(-0.3, 0.3), s * (KERB + 0.42), AMBER if i < 8 else RED)
    for s in (-1, 1): L.barrel(*P(120, s * 7.9), 0x6f6058)

# ---- the first pair at the kerb with their lamps on, and those who come after them; one still on its trailer behind the van
q = lambda t, n, d, c, **k: L.car(*P(t, n), d, c, **k)
q(-3.4, 5.55, DOWN + 0.6, 'belair #2f9c9a'); q(-3.2, -5.6, DOWN - 0.8, 'mustang #8f1216'); q(-16.4, 5.65, DOWN - 1.2, 'volvo240 ~9aa2aa'); q(-22.4, 5.6, DOWN + 1.5, 'saab900 #0b0c0e'); q(-9.3, -5.65, DOWN + 1.0, 'lada #d09a34'); q(-17.2, -5.3, DOWN, 'hiace #2f5f95')
x, z = P(-23.8, -5.25); L.flatbed(x, z, IN_L, 5.2); q(-23.6, -5.25, DOWN, 'datsun100a #d8a13a', lift=0.62)
for n in (5.55, -5.6): shine((-0.3, n - math.copysign(0.2, n)), (17, n - math.copysign(1.4, n)), 1.4, 4.6, 0.13, 0xfff0c8, 9); L.pool(*P(-6.4, n), 1.5, RED, 0.16, n=10)

# ---- those who only watch: noses to the side road, their backs to the breaker's fence
S0 = (1666.9, 6896.9); E = (0.756, -0.655); side = lambda a, b=0.0: (S0[0] + E[0] * a - 0.655 * b, S0[1] + E[1] * a - 0.756 * b)
for a, b, d, c in ((0.0, 0.0, 3, 'amazon #9fb6c4'), (3.1, 0.4, -2, 'w123 #5a2a22'), (9.2, 0.1, 4, 'escort2 #eeeeea'), (12.4, 0.5, -5, 'lada #e6e0cc'), (18.6, 0.0, 14, 'amazon #650f13')): L.car(*side(a, b), 139 + d, c)

# ---- the corner where everybody sat: a sofa out of somebody's parlour with its floor lamp, the cup on a cable drum, chairs, a drum with a fire
def sofa(x, z, deg, col):
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); rib = lambda u, v, e: dim(col, 0.9 + 0.16 * (int((u + 9) / 0.045) % 2)); hold(0.8)
    T.box('wood', -1.05, 1.05, -0.4, 0.42, y + 0.02, y + 0.16, 0x6a4c3a, 'b'); T.box('paint', -1.0, 1.0, -0.42, 0.4, y + 0.16, y + 0.32, dim(col, 0.8), 'b')
    for i in range(3): a = -0.86 + 0.58 * i; F.box('paint', a, a + 0.56, -0.24, 0.45, y + 0.32, y + 0.47 - 0.03 * (i == 1), dim(col, (1.0, 0.92, 1.05)[i]), 'b')
    for i in range(3):
        a = -0.87 + 0.585 * i
        for j in range(12): e0, e1 = a + 0.565 * j / 12, a + 0.565 * (j + 1) / 12; F.face('paint', [(e0, -0.2, y + 0.44), (e1, -0.2, y + 0.44), (e1, -0.34, y + 0.96), (e0, -0.34, y + 0.96)], dim(col, 1.04 if j % 2 else 0.86), (0, 1, 0.2))
        F.face('paint', [(a, -0.34, y + 0.96), (a + 0.565, -0.34, y + 0.96), (a + 0.565, -0.46, y + 0.9), (a, -0.46, y + 0.9)], dim(col, 1.05), (0, 0, 1))
    T.face('paint', [(-1.0, -0.46, y + 0.1), (1.0, -0.46, y + 0.1), (1.0, -0.46, y + 0.9), (-1.0, -0.46, y + 0.9)], dim(col, 0.75), (0, -1, 0))
    for s in (-1, 1): T.box('paint', *sorted((s * 0.88, s * 1.1)), -0.46, 0.44, y + 0.1, y + 0.62, col, 'b'); F.box('wood', *sorted((s * 0.87, s * 1.11)), -0.4, 0.46, y + 0.62, y + 0.66, 0x7a5a44, '')
    hold(0.6); F.face('sheet', [(0.3, -0.21, y + 0.5), (0.78, -0.19, y + 0.49), (0.8, -0.3, y + 0.9), (0.34, -0.32, y + 0.93)], 0xe7c36a, (0, 1, 0.3)); F.face('sheet', [(-0.95, 0.47, y + 0.2), (-0.35, 0.47, y + 0.24), (-0.33, -0.1, y + 0.485), (-0.93, -0.12, y + 0.485)], 0x6f9fb0, (0, 0.4, 1)); hold(1.0); L.solid(T, -1.1, 1.1, -0.46, 0.45, y + 0.9); return T, F, y
with walk():
    T, F, y = sofa(*P(-7.2, 9.5), IN_R + 6, 0x9a5b3c)
    u, v = 1.45, -0.1; F.lathe('metal', u, v, [(0.17, y), (0.16, y + 0.035), (0.02, y + 0.05), (0.014, y + 1.45)], 0xb99a5a, 9); hold(0.25); F.lathe('lamp', u, v, [(0.25, y + 1.38), (0.14, y + 1.72)], 0xffcf8c, 12, cap=False); F.lathe('lamp', u, v, [(0.245, y + 1.39), (0.05, y + 1.41)], 0xfff0d0, 12, cap=False); hold(1.0); L.halo(T, u, v + 0.02, y + 1.5, 0.95, 0.95, WARM, 0.16); L.pool(*L.xz(T, u - 0.3, 0.3), 3.6, WARM, 0.34); L.S.post(*L.xz(T, u, v), 0.1, y + 1.7)
    F.box('metal', 2.0, 2.6, -1.8, -1.4, y + 0.05, y + 0.45, 0xb8453c, 'b'); F.box('metal', 2.06, 2.54, -1.76, -1.44, y + 0.45, y + 0.52, 0x2f2f38, 'b'); F.tube('paint', [(u, v, y + 0.03), (1.6, -0.7, y + 0.02), (1.85, -1.2, y + 0.02), (2.0, -1.55, y + 0.2)], 0.012, 0x2c2c33, 4); L.S.post(*L.xz(T, 2.3, -1.6), 0.3, y + 0.5)         # (the generator it hangs on)
    x, z = L.xz(T, 0.1, 1.35); L.reel(x, z, 0.48, 0.5); G = L.T(x, z, IN_R).small(); e = M.ground(x, z) + 0.5; G.lathe('metal', 0.05, 0.05, [(0.07, e), (0.075, e + 0.03), (0.02, e + 0.06), (0.02, e + 0.12), (0.075, e + 0.18), (0.09, e + 0.3), (0.082, e + 0.3), (0.05, e + 0.19)], 0xe0b955, 10, cap=False); [G.tube('metal', [(0.05 + s * 0.08, 0.05, e + 0.27), (0.05 + s * 0.14, 0.05, e + 0.25), (0.05 + s * 0.12, 0.05, e + 0.18), (0.05 + s * 0.06, 0.05, e + 0.17)], 0.01, 0xe0b955, 4) for s in (-1, 1)]
    for a, b, c in ((-0.25, 0.1, 0x7a4a34), (-0.17, -0.18, 0x5f7f5a), (0.27, -0.2, 0x7a4a34)): G.lathe('paint', a, b, [(0.03, e), (0.03, e + 0.13), (0.012, e + 0.17), (0.012, e + 0.21)], c, 7)
    L.boombox(*L.xz(T, -0.99, 0.0), IN_R + 6, y=y + 0.66, col=0xb9b3c6)
    L.barrel(*P(-10.6, 8.7), 0x7d6a60); L.chair(*P(-9.6, 10.0), IN_R - 30, 0x5f9ea8); L.chair(*P(-12.0, 9.7), IN_R + 28, 0xb7a25c); L.cooler(*P(-4.6, 9.9), IN_R + 15, 0x4f8f8a); L.tyres(*P(-14.4, 9.6), 5); L.tyres(*P(-15.2, 9.0), 3); L.tyres(*P(2.2, 9.8), 4)

with walk():
    L.moped(*P(-6.6, -7.9), IN_L - 70, 0xb8574e); L.moped(*P(-7.6, -7.8), IN_L - 78, 0x4f8fb0); L.bike(*P(-12.9, -7.9), DOWN + 100, 0x3a3f5c); L.rubbish(*P(0.9, -8.2), 0x6f7f8c)

# ---- one lamp on a mast for the whole of it
L.flood(*P(0.6, 11.0), IN_R + 8, 8.4, 1, COOL, 9.2, 0.13)

# ---- the breaker's fence with its gap, a sheet kicked in, the wrecks behind; the times in chalk
FC = 0x474a56; L.fence([P(-0.6, 11.7), P(-10.6, 11.8)], 2.1, FC); L.fence([P(-14.2, 11.8), P(-26.6, 11.9)], 2.1, FC)
T = L.T(*P(-13.4, 12.3), IN_R - 24); F = T.small(); y = L.gy(T); hold(0.6)
for j in range(9): a, b = -1.2 + 2.4 * j / 9, -1.2 + 2.4 * (j + 1) / 9; [T.face('rust', [(a, 0.0, y + 0.02), (b, 0.0, y + 0.02), (b, -0.9, y + 1.75), (a, -0.9, y + 1.75)], dim(FC, 1.1 if j % 2 else 0.86), (0, 1, 0.4))]
hold(1.0); L.stack(*P(-11.8, 18.2), IN_R + 12, 3, 4); L.wreck(*P(-6.4, 17.0), IN_R - 40, 0xb8a37a, kind='hatch'); L.stack(*P(-21.5, 15.6), DOWN + 4, 3, 9)
T = L.T(*P(-3.6, 11.62), IN_R); F = T.small(); y = L.gy(T); hold(0.6); T.box('wood', -0.85, 0.85, 0.0, 0.04, y + 0.75, y + 1.95, 0x2f3a38, ''); [F.box('wood', *a, 0.03, 0.06, *b, 0xa88a68, 'n') for a, b in (((-0.89, 0.89), (y + 1.93, y + 1.99)), ((-0.89, 0.89), (y + 0.71, y + 0.77)), ((-0.89, -0.84), (y + 0.75, y + 1.95)), ((0.84, 0.89), (y + 0.75, y + 1.95)))]; hold(1.0)
for i, (a, b) in enumerate((('VASEN', 'OIKEA'), ('13,1', '12,9'), ('14,4', '13,8'), ('12,7', '13,0'), ('15,2', ''))):
    for s, w in ((-0.42, a), (0.42, b)):
        if w: L.word(F, s, 0.046, y + 1.7 - 0.21 * i, w, 0.11 if i else 0.09, 0xe9e6dc if i else 0xe8a9b8, font='slim', keep=0.6)
F.box('paint', -0.012, 0.012, 0.03, 0.045, y + 0.8, y + 1.88, 0xc9c9c0, 'n')

# ---- the painted wall along the other yard, a piece of it down, and more wrecks looking over it
L.wall([P(18.5, 11.3), P(27.5, 11.3), P(36.0, 11.3)], 2.3, 'kyla'); L.wall([P(39.2, 11.3), P(47.0, 11.35)], 2.3, 'saari7')
for t, n, d, w, h in ((37.2, 11.9, 20, 1.1, 0.5), (38.3, 11.1, -35, 0.8, 0.42), (37.8, 12.9, 60, 0.9, 0.6)): T = L.T(*P(t, n), IN_R + d); y = L.gy(T); T.box('concrete', -w, w, -0.35, 0.35, y - 0.1, y + h, 0xaaa59c, 'b')
L.S.solid(*P(37.7, 12.0), IN_R, 1.2, 0.8, M.ground(*P(37.7, 12.0)) + 0.6); L.stack(*P(24.0, 14.6), DOWN + 8, 3, 2); L.stack(*P(31.5, 15.2), DOWN - 6, 3, 6); L.stack(*P(42.5, 14.8), IN_R + 80, 2, 5)
for t, c in ((22.6, PINK), (32.0, CYAN), (43.0, VIOLET)): L.pool(*P(t, 9.4), 3.0, c, 0.1, n=10, oval=1.6, deg=DOWN + 90)

# ---- the chimney that is gone, in tube over the incinerator's roof, its lamps burning and a curl of smoke
CX, CZ, B0, B1 = 1632.0, 6827.0, 29.0, 61.0; u, v = L.S.uv((CX, CZ)); rad = lambda y: 2.7 - 1.0 * (y - B0) / (B1 - B0); N = 14; hold(0.15)
for i, y in enumerate((31.5, 36.0, 41.0, 46.0, 51.0, 56.0, 59.6, 61.0)):
    r = rad(y) + (0.22 if y > 59 else 0); c = CYAN if i % 2 else 0xd9f3ff; L.k.tube('lamp', [(u + r * math.cos(2 * math.pi * k / N), v + r * math.sin(2 * math.pi * k / N), y) for k in range(N + 1)], 0.15 if i < 6 else 0.19, mixed(c if i < 6 else PINK, 0xffffff, 0.2), 4)
for k in range(8): a = 2 * math.pi * k / 8 + 0.2; L.k.tube('lamp', [(u + rad(y) * math.cos(a), v + rad(y) * math.sin(a), y) for y in (B0, B1)], 0.11, mixed(CYAN, 0xffffff, 0.3), 4)
for y in (46.0, 61.3):
    for k in range(4): a = 2 * math.pi * k / 4 + 0.6; r = rad(min(y, B1)) + 0.35; L.k.lathe('lamp', u + r * math.cos(a), v + r * math.sin(a), [(0.2, y - 0.3), (0.34, y), (0.15, y + 0.4)], 0xff5a50, 6)
smoke = lambda f, w, h, s: [(u + w * (0.15 + 0.85 * i / 16) * math.sin(f + i * 0.62) + s * (i / 16) ** 1.5, v + s * 0.8 * (i / 16) ** 1.5, B1 + 0.6 + h * i / 16) for i in range(17)]
L.k.tube('lamp', smoke(0.0, 1.3, 9.5, 5.0), 0.13, mixed(PINK, 0xffffff, 0.25), 4); L.k.tube('lamp', smoke(2.4, 1.1, 7.0, 3.6), 0.1, mixed(VIOLET, 0xffffff, 0.3), 4); hold(1.0)
c = [(((CYAN >> s) & 255) / 255) ** 2.2 * 0.03 for s in (16, 8, 0)]
for k in range(N):                                                    # (the air inside it, only just lit)
    a, b = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N; W = lambda t, y: (u + rad(y) * 0.98 * math.cos(t), v + rad(y) * 0.98 * math.sin(t), y); L.raw('glow', [W(a, B0), W(b, B0), W(b, B1), W(a, B1)], [tuple(q * 0.3 for q in c)] * 2 + [c] * 2)
L.halo(L.T(CX, CZ, BACK), 0, 0, B1 + 0.4, 5.5, 5.0, PINK, 0.09)
L.done()
