"""The car park and the paved square before the big arena on Skanstes iela, a Sunday in May (24 Dec 2026). Told of it: on 22 May 2022 the Japanese cars' owners opened their season
there, over 150 cars. Here a sixth of that stands along one aisle of the car park, by kind, noses together, under strings of cherry-coloured paper lanterns: one drives in from
Skanstes iela through a gate of light trusses with blossom on it, up the aisle and out at its far end. On the paving a car on a round stage before an evening sun, a stall of little
model cars and a wall of wheels, a man-made spring of cherry trees in tubs, a tyre stand with a car on its jacks, rollers that measure power, two driving seats before
screens, noodles and tea. Made up: every word, the flags' colours (no club has them), which cars, and that all of it is there at once.
    <Blender python> tools/riga/blender/cars_arena.py"""
from meetkit import *

L = Life('cars_arena', (1425.0, -1922.0), 'riga'); R = L.r; A = At(L, 1421.2, -1918.2, 24.8); D = A.deg; TAU = 2 * math.pi        # (v runs from the car park towards the arena, u along the paving)

# ---- the aisle: a row on each side, the noses to the middle
bay = lambda i: -(1.25 + 2.5 * i)
WEST = {1: 'r32 ~3a3e44', 2: 'r32 white', 3: 'r32 #5b3a86', 6: 'evo6 #c80d14', 7: 'evo6 #e8c22e', 10: 'ae86 white', 11: 'ae86 #c8453e', 14: 'datsun100a #d98a2b', 15: 'datsun100a #7fb3a6'}
EAST = {1: 'impreza blue', 2: 'impreza #f2f2ee', 3: 'impreza ~8d2436', 6: 'accord ~2f5d8a', 7: 'accord #f0ede4', 10: 'mazda6 ~a3262b', 11: 'mazda6 silver', 14: 'r32 ~27456e', 15: 'hiace #e9dfc8'}
GLOWS = {('w', 2): VIOLET, ('w', 6): PINK, ('w', 10): CYAN, ('e', 1): CYAN, ('e', 7): PINK, ('e', 11): AMBER}
for k, S, e, d in (('w', WEST, -5.9, -90), ('e', EAST, 5.9, 90)):
    for i, c in S.items(): A.car(e + R.uniform(-0.15, 0.15), bay(i), d + R.uniform(-1.6, 1.6), c, neon=GLOWS.get((k, i)))

# ---- lanterns over it, from the middle of one double row to the other's
P = [(-8.25, 0.4), (8.25, -10.0), (-8.25, -20.0), (8.25, -30.0), (-8.25, -40.5)]; Q = [(8.25, 0.4), (-8.25, -10.0), (8.25, -20.0), (-8.25, -30.0), (8.25, -40.5)]
for i, S in enumerate((P, Q)): lanterns(L, [A.w(*p) for p in S], 4.9, 0.8, 1.8, posts=(0, 1, 2, 3, 4), glow=0.05 if i else 0.07)

# ---- the gate: two columns and a bow of light truss, blossom up its shoulders, the word in the bow
T = A.T(0, 2.2); F = T.small(); y = L.gy(T); W, H = 4.6, 5.2
arc = [(W * math.cos(math.radians(a)), y + H - 1.2 + 1.9 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
for s in (-1, 1): truss(T, (s * W, y + 0.1), (s * W, y + H - 1.2)); T.box('concrete', s * W - 0.55, s * W + 0.55, -0.55, 0.55, y - 0.1, y + 0.16, 0xb9b4ae, 'b'); L.solid(T, s * W - 0.3, s * W + 0.3, -0.3, 0.3, y + 4)
for p, q in zip(arc, arc[1:]): truss(T, p, q)
L.tube(T, [(a * 0.94, 0.26, b - 0.14) for a, b in arc], PINK, 0.03, 4); L.tube(T, [(a * 0.94, -0.26, b - 0.14) for a, b in arc], CYAN, 0.03, 4)
for s in (1, -1):
    t = A.T(0, 2.2, 0 if s > 0 else 180); hold(0.45); t.box('sheet', -3.5, 3.5, 0.24, 0.27, y + 4.32, y + 5.34, lambda u, v, q: mixed(0x5a3a7a, 0xd9688e, 0.5 + 0.5 * math.sin(u * 0.5 + 0.4)), 'bsew'); L.word(t.small(), 0, 0.285, y + 4.86, 'PAVASARA', 0.34, 0xfff3e4, 'lamp', lit=True); L.word(t.small(), 0, 0.285, y + 4.42, 'SALIDOJUMS', 0.3, 0xffd3dc, 'lamp', lit=True)
C = (0xf6b6c8, 0xfbd3dd, 0xf09cb4, 0xfde6ea)
for s in (-1, 1):
    for i, (e, h, r) in enumerate(((0.0, 1.2, 0.5), (0.1, 2.3, 0.55), (0.0, 3.4, 0.62), (-0.35, 4.6, 0.6))): c = T.P(s * (W + e * 0.6), 0); hold(0.3); leafy(L.f, (c[0], c[1], y + h), (r * 0.8, r * 0.75, r), 38, C, 0.19, i + (7 if s > 0 else 1)); hold(1.0)

for u, v, s in ((-7.6, 3.2, 1), (7.6, 3.2, 2), (-6.6, 13.6, 3), (6.6, 13.6, 4), (-19.5, 13.2, 5), (19.6, 13.2, 6), (-33.0, 14.5, 7)): blossom(L, *A.w(u, v), 3.9 + 0.5 * noise(s, 3), 1.45 + 0.3 * noise(s, 5), s, leaves=160)

# ---- the stage at the aisle's end, its car before an evening sun
stage(L, *A.w(0, 17.0), D + 180 + 24, 'r32 ~1f4f9c', 0xff8fb0, card='SPOKS')
T = A.T(0, 21.6, 180); F = T.small(); y = L.gy(T); r = 3.0; hold(0.5); T.box('concrete', -2.6, 2.6, -0.7, 0.4, y - 0.1, y + 0.22, 0xc9c4c0, 'b')
for s in (-1, 1): T.bar('metal', (s * 1.7, -0.12, y), (s * 1.7, -0.12, y + 4.4), 0.1, 0.1, 0x8d919b); F.bar('metal', (s * 1.7, -0.7, y + 0.1), (s * 1.7, -0.15, y + 3.0), 0.06, 0.06, 0x8d919b, skip='az')
cuts = [(0.07, 0.115), (0.18, 0.217), (0.285, 0.314), (0.38, 0.403), (0.47, 0.485)]; hold(0.25)
disc(T, 0, 0.0, y + 0.7 + r, r, lambda e: mixed(0xff5f9e, 0xffd27a, e), True, cuts=cuts); hold(0.6); disc(T, 0, -0.03, y + 0.7 + r, r, lambda e: 0x6b5a86, False, cuts=cuts, part='metal', back=True); hold(1.0); L.halo(T, 0, -0.05, y + 0.7 + r, 4.6, 4.4, 0xff8a9c, 0.2, 18); L.pool(*A.w(0, 19.6), 5.0, 0xff8a9c, 0.16, oval=1.3, deg=D); L.solid(T, -2.6, 2.6, -0.7, 0.4, y + 3)
L.neon(T, 0, 0.12, y + 0.32, 'ĶIRŠU ZIEDI UN BENZĪNS', 0.36, CYAN, solid=0x3c3350)
for s in (-1, 1): A.do('flags', s * 5.0, 21.6, 6.2, ((0xf08fb4, 0xfff3e4, 0x7f8fd0), (0x6fc3bb, 0xfff3e4, 0xf0b05a))[s > 0], math.radians(D) + 0.3)

# ---- carp of cloth in the wind on a pole
def carp(x, z, h=7.6, wind=0.5, cols=(0xe8506a, 0x4f86c6, 0xf0a83c)):
    u, v = L.S.uv((x, z)); y = M.ground(x, z); L.k.lathe('metal', u, v, [(0.06, y - 0.2), (0.045, y + h)], 0xe7e8e6, 6); L.S.post(x, z, 0.12, y + 3); c, s = math.cos(wind), math.sin(wind); hold(0.35)
    for j, col in enumerate(cols):
        l, Y = 2.6 - 0.45 * j, y + h - 0.45 - 0.95 * j; r = l * 0.105; prof = [(0.0, 0.8), (0.12, 1.0), (0.3, 1.0), (0.5, 0.82), (0.68, 0.55), (0.8, 0.36)]; X = lambda t, a, e: (u + c * (0.12 + l * t) - s * (e * r * math.cos(a) + 0.12 * math.sin(t * 4 + j)), v + s * (0.12 + l * t) + c * (e * r * math.cos(a) + 0.12 * math.sin(t * 4 + j)), Y + e * r * math.sin(a) - 0.35 * t * t * l * 0.4)
        for i, ((t0, e0), (t1, e1)) in enumerate(zip(prof, prof[1:])):
            for q in range(7): a0, a1 = TAU * q / 7, TAU * (q + 1) / 7; m = (a0 + a1) / 2; L.k.face('sheet', [X(t0, a0, e0), X(t0, a1, e0), X(t1, a1, e1), X(t1, a0, e1)], 0xfdf3ea if i == 0 or math.sin(m) < -0.6 else mixed(col, 0xffffff, 0.22 * (i % 2)), (-s * math.cos(m), c * math.cos(m), math.sin(m)))
        for g in (1, -1): p = lambda t, e: (*X(t, 0, 0)[:2], X(t, 0, 0)[2] + e * r); L.k.face('sheet', [p(0.8, 0.3 * g), p(1.0, 1.15 * g), p(0.93, 0.1 * g), p(0.8, 0)], mixed(col, 0xffffff, 0.2), (-s, c, 0)); q = [X(0.07 + 0.03 * math.cos(TAU * i / 6), 0 if g > 0 else math.pi, 1.0) for i in range(6)]; L.f.face('sheet', [(b[0] - s * 0.012 * g, b[1] + c * 0.012 * g, b[2] + 0.05 + 0.035 * math.sin(TAU * i / 6)) for i, b in enumerate(q)], 0x2c2a38, (-s * g, c * g, 0))
    hold(1.0)
carp(*A.w(-10.8, 12.4), wind=math.radians(D) - 0.5); carp(*A.w(12.4, 12.2), 7.2, math.radians(D) - 0.3, (0x7a5fb8, 0xf08fb4, 0x5fb8a8))

# ---- the stall: little cars on a stepped table, wheels on a wall
for u, c in ((-11.6, 0xf3b9c6), (-15.0, 0xfaf0e4)): A.dd('gazebo', u, 18.2, 180, 3.2, c, dim(c, 0.9))
T = A.T(-13.3, 18.2, 180); F = T.small(); y = L.gy(T); L.word(F, 1.7, 1.63, y + 2.21, 'MAZIE AUTO', 0.17, 0x6a2f4c); L.word(F, -1.7, 1.63, y + 2.21, 'DISKI', 0.19, 0x6a2f4c)
MC = (0xe8506a, 0x4f86c6, 0xf0c63e, 0xf4f0e6, 0x5fb8a8, 0x7a5fb8, 0xe88a3c, 0x33343b)
for j, (v, h) in enumerate(((1.0, 0.72), (0.6, 0.92), (0.2, 1.12))):
    table(L, T, 1.7, v, y, 2.7, 0.42, h, 0x5c4a78 if j % 2 else 0x6b5688)
    for i in range(7): minicar(F, 0.62 + i * 0.36, v, y + h, 0.27, MC[(i * 3 + j * 5) % 8], 90 + 14 * noise(i, j), i + j)
minicar(F, 0.95, -0.6, y + 1.02, 0.8, 0xe8506a, 30, 0); table(L, T, 0.95, -0.6, y, 0.95, 0.6, 1.0, 0xfaf0e4); minicar(F, 2.45, -0.6, y + 1.02, 0.8, 0x4f86c6, 150, 1); table(L, T, 2.45, -0.6, y, 0.95, 0.6, 1.0, 0xfaf0e4)
hold(0.6); T.box('boards', -3.1, -0.3, -1.05, -0.95, y + 0.1, y + 2.1, 0xf0e2d2, 'b'); hold(1.0)
for i in range(4):
    for j in range(3): L.wheel(F, -2.75 + i * 0.7, -0.83, y + 0.46 + j * 0.64, 0.29, 0.17, (0xe9e4d8, 0xd8b04a, 0xf08fb4, 0xb9bec8, 0x7fd0c8, 0x44464f)[(i * 2 + j) % 6], (5, 6, 8, 10)[(i + j) % 4])
L.solid(T, -3.1, 3.05, -1.1, 1.2, y + 1.3); A.do('tyres', -18.0, 17.0, 4); A.do('tyres', -18.1, 18.3, 3); A.dd('aframe', -8.6, 15.6, 180, [('MODEĻI', 0.15, 0xffc4d4), ('1 : 18', 0.13, WHITE)])

# ---- the tyre stand: a car up on four jacks, the machine that turns a tyre off its rim, the balancer, an air tank
A.dd('gazebo', 12.8, 18.4, 180, 3.4, 0x8fc7c4, 0xcfe6e2); T = A.T(12.8, 18.4, 180); F = T.small(); y = L.gy(T); L.word(F, 0, 1.73, y + 2.2, 'RIEPU STENDS', 0.18, 0x24404a); hold(0.6)
T.box('metal', -1.35, -0.65, -0.5, 0.2, y, y + 0.72, 0xc8453e, 'b'); T.lathe('metal', -1.0, -0.12, [(0.33, y + 0.72), (0.33, y + 0.8), (0.12, y + 0.82), (0.05, y + 0.95)], 0x8d939b, 12); T.box('metal', -1.12, -0.88, -0.72, -0.5, y, y + 1.75, 0xc8453e, 'b'); F.bar('metal', (-1.0, -0.6, y + 1.68), (-1.0, 0.1, y + 1.68), 0.09, 0.09, 0xc8453e); F.bar('metal', (-1.0, 0.06, y + 1.7), (-1.0, 0.06, y + 1.02), 0.05, 0.05, CHROME, skip='az'); F.lathe('paint', -1.0, -0.12, [(0.3, y + 0.83), (0.31, y + 0.9), (0.31, y + 0.98), (0.29, y + 1.03), (0.19, y + 1.03), (0.18, y + 0.9)], RUBBER, 14, cap=False)
T.box('metal', 0.35, 1.05, -0.6, -0.05, y, y + 0.85, 0x4f86c6, 'b'); T.box('metal', 0.4, 1.0, -0.62, -0.5, y + 0.85, y + 1.35, 0x3a3c46, 'b'); F.box('lamp', 0.46, 0.94, -0.5, -0.49, y + 0.95, y + 1.27, 0x9fe8ee, 'nbt', True); hold(1.0); L.wheel(F, 0.7, 0.18, y + 0.66, 0.31, 0.2, 0xe9e4d8, 5)
hold(0.5); F.tube('metal', [(-0.35, -1.2, y + 0.45), (0.65, -1.2, y + 0.45)], 0.24, 0xd9584f, 9); [F.box('metal', a - 0.03, a + 0.03, -1.35, -1.05, y, y + 0.25, DARK) for a in (-0.25, 0.55)]; F.tube('paint', [(0.65, -1.1, y + 0.5), (0.9, -0.6, y + 0.03), (0.6, 0.6, y + 0.03), (1.2, 1.3, y + 0.03)], 0.014, 0xe88a3c, 4); hold(1.0); L.solid(T, -1.4, 1.1, -1.4, 0.2, y + 1.6)
A.car(17.8, 18.4, 180 + 4, 'evo6 #f4f3ee', lift=0.42); t = A.T(17.8, 18.4, 184)
for a in (-0.62, 0.62):
    for b in (-1.15, 1.2): g = L.gy(t, a, b); hold(0.5); t.small().lathe('metal', a, b, [(0.16, g), (0.05, g + 0.3), (0.05, g + 0.5)], 0xe0b43c, 4, cap=False); hold(1.0)
for i, (u, v) in enumerate(((15.6, 16.2), (15.75, 17.0), (20.2, 16.4))): A.do('tyres', u, v, 1 + i, solid=False)
A.dd('jack', 16.7, 15.3, 200); A.do('tyres', 9.7, 17.2, 5); A.do('tyres', 9.6, 18.6, 4); A.do('tyres', 9.8, 19.9, 5)

# ---- power, measured on rollers: a ramp of chequered plate with a car strapped on it, a big fan before it, the figure on a screen
T = A.T(27.4, 18.0, 180); F = T.small(); lo, y = L.foot(T, -1.2, 1.2, -2.7, 2.7); h = 0.26; hold(0.7)
T.box('metal', -1.25, 1.25, -2.5, 2.4, lo - 0.05, y + h, 0x6f7480, 'b')
for v0, v1 in ((2.4, 3.6), (-2.5, -3.7)): T.face('metal', [(-1.25, v0, y + h), (1.25, v0, y + h), (1.25, v1, L.gy(T, 1.25, v1)), (-1.25, v1, L.gy(T, -1.25, v1))], 0x7d828d, (0, 0.2 if v1 > 0 else -0.2, 1))
for s in (-1, 1): T.box('paint', s * 1.2 - 0.05, s * 1.2 + 0.05, -2.5, 2.4, y + h, y + h + 0.06, 0xf0c63e, 'b'); F.tube('paint', [(s * 0.7, -2.0, y + 0.55), (s * 1.6, -3.2, L.gy(T, s * 1.6, -3.2) + 0.05)], 0.02, 0xe88a3c, 4)
hold(1.0); A.car(27.4, 18.0, 180, 'impreza #f0c63e', lift=round(y + h - M.ground(*A.w(27.4, 18.0)), 2)); hold(0.6)
T.box('metal', -0.75, 0.75, 4.35, 4.75, y, y + 1.35, 0x4f86c6, 'b');
for o in (-1, 1):                                                  # (the fan's mouth on both its sides)
    q = lambda e, i: (e * math.cos(TAU * i / 12), 4.55 + o * 0.21, y + 0.7 + e * math.sin(TAU * i / 12)); [F.face('paint', [q(0.1, i), q(0.56, i), q(0.56, i + 1), q(0.1, i + 1)], 0x2c2e38 if i % 3 else 0xd9dce2, (0, o, 0)) for i in range(12)]
hold(1.0); L.solid(T, -0.75, 0.75, 4.35, 4.75, y + 1.4)
T = A.T(31.6, 17.4, 180 + 22); F = T.small(); y = L.gy(T); hold(0.5); [T.bar('metal', (s * 0.9, 0, y), (s * 0.9, 0, y + 2.6), 0.08, 0.08, 0x4a4b55) for s in (-1, 1)]; T.box('metal', -1.35, 1.35, -0.1, 0.1, y + 1.15, y + 2.85, 0x33343e, ''); hold(0.2); T.face('lamp', [(-1.25, 0.105, y + 1.25), (1.25, 0.105, y + 1.25), (1.25, 0.105, y + 2.75), (-1.25, 0.105, y + 2.75)], lambda u, v, e: mixed(0x2b2350, 0x6a3f86, (e - y - 1.25) / 1.5), (0, 1, 0), True)
for k, (c, pw) in enumerate(((0xff8fb0, 1.0), (0x7fe9ee, 0.72))):         # (the two curves of a measuring: power and pull)
    N = [(-1.1 + 1.55 * i / 12, 0.115, y + 1.38 + 0.95 * pw * math.sin(1.75 * (i / 12) ** (1.25 if k == 0 else 0.6)) ** 1.1) for i in range(13)]; F.tube('lamp', N, 0.016, c, 3)
hold(1.0); L.word(F, 0.86, 0.12, y + 2.2, '312', 0.3, 0xfff0c8, 'lamp', lit=True); L.word(F, 0.86, 0.12, y + 1.92, 'ZS', 0.16, 0xffc4d4, 'lamp', lit=True); L.word(F, 0, 0.12, y + 2.56, 'JAUDAS TESTS', 0.12, 0xfff0c8, 'lamp', lit=True); L.pool(*A.w(31.2, 15.9), 2.4, 0xb88cff, 0.2); L.solid(T, -1.35, 1.35, -0.15, 0.15, y + 2.5)
barriers(L, [A.w(24.9, 13.4), A.w(24.9, 22.4)]); barriers(L, [A.w(29.9, 13.4), A.w(29.9, 18.0)])

# ---- two seats to drive in: a hoop, a wheel, a wide screen with a road into the evening
A.dd('gazebo', -23.0, 18.6, 180, 3.6, 0x8d7fc4, 0x4a3f6e); T0 = A.T(-23.0, 18.6, 180); y = L.gy(T0); L.word(T0.small(), 0, 1.83, y + 2.2, 'BRAUC PATS', 0.18, 0xfff3e4)
for s in (-1, 1):
    T = A.T(-23.0 + s * 0.85, 18.3, 0); F = T.small(); hold(0.45); T.box('paint', -0.27, 0.27, -0.95, -0.35, y + 0.2, y + 0.42, 0xc8453e if s > 0 else 0x4f86c6, 'b'); T.face('paint', [(-0.26, -0.95, y + 0.4), (0.26, -0.95, y + 0.4), (0.2, -1.3, y + 1.25), (-0.2, -1.3, y + 1.25)], 0x33343e, (0, 1, 0.3)); T.face('paint', [(-0.26, -1.0, y + 0.3), (0.26, -1.0, y + 0.3), (0.2, -1.36, y + 1.25), (-0.2, -1.36, y + 1.25)], 0xc8453e if s > 0 else 0x4f86c6, (0, -1, 0))
    for e in (-0.36, 0.36): F.bar('metal', (e, -1.2, y + 0.12), (e, 1.0, y + 0.12), 0.06, 0.06, 0x8d919b); F.bar('metal', (e, 0.35, y + 0.12), (e, 0.35, y + 0.86), 0.05, 0.05, 0x8d919b, skip='az')
    F.bar('metal', (-0.36, 0.35, y + 0.86), (0.36, 0.35, y + 0.86), 0.06, 0.06, 0x8d919b); F.tube('paint', [(0.16 * math.cos(TAU * i / 10), 0.12 - 0.05 * math.sin(TAU * i / 10), y + 0.94 + 0.16 * math.sin(TAU * i / 10)) for i in range(11)], 0.018, DARK, 4); T.box('paint', -0.62, 0.62, 0.95, 1.02, y + 0.82, y + 1.56, 0x2c2e38, ''); hold(0.2)
    q = lambda a, b, d=0.0: (a * 0.58, 0.945 - d, y + 0.86 + b * 0.66)
    for b0, b1, c0, c1 in ((0.45, 0.7, 0xffb27a, 0xff7fa8), (0.7, 1.0, 0xff7fa8, 0x5a4a9c)): F.face('lamp', [q(-1, b0), q(1, b0), q(1, b1), q(-1, b1)], lambda u, v, e: mixed(c0, c1, ((e - y - 0.86) / 0.66 - b0) / (b1 - b0)), (0, -1, 0), True)
    F.face('lamp', [q(-1, 0), q(1, 0), q(1, 0.45), q(-1, 0.45)], 0x4a6a78, (0, -1, 0), True); F.face('lamp', [q(-0.7, 0, 0.004), q(0.55, 0, 0.004), q(0.06, 0.45, 0.004), q(0.0, 0.45, 0.004)], 0x3a3650, (0, -1, 0), True); F.face('lamp', [q(-0.08, 0, 0.008), q(0.0, 0, 0.008), q(0.035, 0.42, 0.008), q(0.03, 0.42, 0.008)], 0xfff0c8, (0, -1, 0), True); F.face('lamp', [q(0.3 + 0.14 * math.cos(TAU * i / 12), 0.6 + 0.24 * math.sin(TAU * i / 12), 0.004) for i in range(12)], 0xfff0b8, (0, -1, 0), True); hold(1.0)
    L.solid(T, -0.5, 0.5, -1.3, 1.0, y + LOW)

# ---- noodles, dumplings, tea; tables under parasols
L.trailer(*A.w(-31.4, 20.4), D + 180 - 12, 'NŪDELES', 0xf0a0ac, 0xfaf0e4, AMBER); L.trailer(*A.w(-39.0, 18.4), D + 180 - 24, 'TĒJA', 0xa7cfc0, 0xfaf0e4, PINK, 3.6)
for u, v, d in ((-30.2, 14.6, 8), (-35.4, 13.0, -10)): A.dd('picnic', u, v, d)
for u, v, c in ((-32.3, 14.6, 0xf08fb4), (-36.4, 12.2, 0x8fc7c4)): A.do('parasol', u, v, c)
lanterns(L, [A.w(-27.0, 16.2), A.w(-34.4, 16.0), A.w(-41.8, 13.2)], 3.7, 0.4, 0.95, r=0.16); A.do('rubbish', -28.2, 17.6); A.dd('aframe', -27.6, 12.4, 200, [('NŪDELES', 0.14, 0xffc4d4), ('KLIMPAS', 0.13, WHITE), ('TĒJA', 0.13, 0xc8f0d8)])

# ---- what lies about between the cars: seats, a cooler, music, an engine, a table for the vote, wheels
for u, v, d, c in ((-6.6, bay(0) - 0.3, -70, 0xe58f9e), (-6.9, bay(4) + 0.5, -95, 0x5f9ea8), (-6.8, bay(4) - 0.6, -80, 0x8f7fc0), (6.7, bay(4) + 0.6, 95, 0xe0b45a), (6.8, bay(4) - 0.5, 80, 0x5f9ea8), (-6.9, bay(12) - 0.4, -90, 0xe58f9e), (6.9, bay(8) + 0.2, 85, 0x8f7fc0), (6.6, bay(12) + 0.4, 100, 0xe58f9e), (6.8, bay(12) - 0.8, 80, 0x5f9ea8)): A.dd('chair', u, v, d, c)
for u, v, c in ((-7.0, bay(5) + 0.9, 0x5f9fc0), (6.9, bay(5) + 1.0, 0xe88a3c), (7.0, bay(13) + 0.6, 0x5fb8a8)): A.dd('cooler', u, v, 70, c)
A.dd('engine', -6.4, bay(8) - 0.2, -60, 0xd9688e); A.dd('boombox', 6.3, bay(5) - 0.2, 90); A.dd('boombox', -6.2, bay(13), -90, col=0xe08fa8); A.do('reel', -6.5, bay(12) + 0.7, 0.42, 0.55); A.do('reel', 6.2, bay(8) - 0.9, 0.42, 0.55)
A.do('tyres', -7.3, bay(9) + 0.2, 4); A.do('tyres', 7.2, bay(9), 3); A.do('tyres', 7.3, bay(0), 4)
easel(L, *A.w(-9.6, 4.6), D + 10, [('BALSO PAR', 0.12, WHITE), ('SKAISTĀKO', 0.15, 0xffc4d4), ('1    2    3', 0.14, 0xfff0b8)], 0.95, 1.1); easel(L, *A.w(9.8, 4.6), D - 10, [('LĒNĀM', 0.17, 0xffc4d4), ('PA EJU', 0.13, WHITE)], 0.85, 0.95)

# ---- club flags along the drive's edge and the sign by the way in from Skanstes iela
FL = ((0xe8506a, 0xfff3e4, 0x3f5f9c), (0x5fb8a8, 0xfff3e4, 0xf0a83c), (0x7a5fb8, 0xf08fb4, 0xfff3e4), (0xf0c63e, 0x3f4a6a, 0xfff3e4), (0x4f86c6, 0xe58f9e, 0xfff3e4), (0xe88a3c, 0xfff3e4, 0x5a3f8c))
for i in range(6): A.do('flags', (-46, -38.6, -31.2, 27.0, 34.4, 41.8)[i], 9.0 if i < 3 else 10.6, 6.0, FL[i], math.radians(D) + 0.2 + 0.1 * noise(i), 0.8, 2.5)
A.dd('pylon', 60.0, 7.4, -78, 5.6, 2.9, 0x3b3158, [('JAPĀŅU', 0.58, PINK, 'neon'), ('AUTO', 0.62, CYAN, 'neon'), ('SVĒTDIEN 10–18', 0.22, CREAM, True)], None, AMBER)
for u, v in ((-4.6, 5.0), (4.6, 5.0), (52.0, 2.0), (52.0, 9.4), (45.0, 9.8), (38, 9.9)): L.cones([A.w(u, v)])
L.donut(*A.w(-29, 2.4), 4.0, 1.7, 0.6, dark=0.5); L.burn(A.w(24, 4.2), A.w(9, 5.0), 0.8, dark=0.5); L.burn(A.w(-2.0, -47), A.w(-1.2, -36), 0.4, dark=0.55)
L.done()
