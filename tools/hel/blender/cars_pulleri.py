"""The tuners' side of the show in Pulleri's halls. In September the show that ends the season filled the two halls, and the car park before them became one
of its own, because the visitors came in their hobby cars too; on Saturday evening the cruise left from this yard. Built here is the car park's free eastern
part that evening: a gate of girders with a boost gauge on its top, two club rows with their noses to the lane one rolls down, bulbs across it, a car on its
own spare wheels over mirrors, bonnets up, a boot full of loudspeakers, a polishing corner where only the wing is polished, a stand of wheels, and at the
lane's end the winner on a stage before a wall of light. The names, figures and prizes are invented.
    <Blender python> tools/hel/blender/cars_pulleri.py"""
import math

from tunerlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_pulleri', (818.0, -172.0), 'hml')
D = -26.57; O = L.T(780.0, -160.0, D); at = lambda u, v: L.xz(O, u, v)            # (the older recipe's own frame: u along the painted rows, north of east; v towards the ball hall)
WEST, EAST, SOUTH, NORTH = D + 90, D - 90, D, D + 180; MID = 1.75                 # (MID: the middle of the lane between the two rows)
ring = lambda c, r, n, v, a=0.0: [(c[0] + r * math.cos(a + 2 * math.pi * i / n), v, c[1] + r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]
lit = lambda T, q, c, o: T.face('lamp', q, c, o, True)


def car(u, v, deg, what, lift=0.0, neon=None, crook=0.0): L.car(*at(u, v), deg + crook, what, lift, neon)


def beam(p, q, r0, r1, col, k=0.2):
    """A lamp's ray in the air from p to q (u, v, y) of the site, r0 wide and then r1, gone at its end."""
    c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [(e ** 2.2) * k for e in c]; O_ = [0.0] * 3; d = [q[i] - p[i] for i in range(3)]; l = math.hypot(d[0], d[1]) or 1
    for e in ((-d[1] / l, d[0] / l, 0.0), (d[0] / l * 0.7, d[1] / l * 0.7, 0.7)):
        for s in (-1, 1): a = [p, tuple(p[i] + e[i] * s * r0 for i in range(3)), tuple(q[i] + e[i] * s * r1 for i in range(3)), q]; [L.raw('glow', a, [c, O_, O_, O_], out=o) for o in ((1, 0, 0), (-1, 0, 0))]


# ---- the gate: two towers of girder, a beam, the name under it in tube and a boost gauge on it, its needle in the red; read from both sides
def dial(T, v, y, R):
    """A gauge's face as big as a door, looking along +v."""
    F = T.small(); hold(0.5); T.face('paint', ring((0, y), R, 28, v), 0x1b1a26, (0, 1, 0)); hold(0.15); ang = lambda t: math.radians(225 - 270 * t); P = lambda r, t, o=0.02: (r * R * math.cos(ang(t)), v + o, y + r * R * math.sin(ang(t)))
    for i in range(12): lit(F, [P(0.8, 0.7 + 0.3 * i / 12), P(0.8, 0.7 + 0.3 * (i + 0.8) / 12), P(0.9, 0.7 + 0.3 * (i + 0.8) / 12), P(0.9, 0.7 + 0.3 * i / 12)], mixed(AMBER, RED, i / 8 if i < 8 else 1.0), (0, 1, 0))
    for i in range(21):
        w = 0.0035 if i % 5 else 0.007; lit(F, [P(0.68 if i % 5 else 0.6, i / 20 - w), P(0.68 if i % 5 else 0.6, i / 20 + w), P(0.77, i / 20 + w), P(0.77, i / 20 - w)], 0xf4f1ff if i < 14 else 0xffb0a0, (0, 1, 0))
    for i, t in enumerate('01234'): p = P(0.43, i / 4); L.word(F, p[0], v + 0.02, p[2] - R * 0.075, t, R * 0.16, 0xf4f1ff if i < 3 else 0xffb0a0, 'lamp', lit=True, keep=0.2)
    L.word(F, 0, v + 0.02, y - R * 0.62, 'BAR', R * 0.17, CYAN, 'lamp', lit=True, keep=0.2); hold(0.15); a = ang(0.87); c, s = math.cos(a), math.sin(a)
    lit(F, [(-c * 0.16 * R - s * 0.05 * R, v + 0.05, y - s * 0.16 * R + c * 0.05 * R), (c * 0.76 * R, v + 0.05, y + s * 0.76 * R), (-c * 0.16 * R + s * 0.05 * R, v + 0.05, y - s * 0.16 * R - c * 0.05 * R)], 0xff5f7a, (0, 1, 0))
    F.face('metal', ring((0, y), R * 0.1, 12, v + 0.07), 0xd6d8dc, (0, 1, 0)); hold(1.0); L.tube(T, [(*q[:2], q[2]) for q in ring((0, y), R * 0.965, 29, v + 0.05)[:29]] + [(R * 0.965, v + 0.05, y)], PINK, 0.03)


GU = 19.6; G = {s: L.T(*at(GU, MID), D + 90 * s) for s in (1, -1)}; T = G[1]; y0 = max(L.gy(T, s * 5.3) for s in (-1, 1)); top = y0 + 5.7; hold(0.7)
for s in (-1, 1):
    y = L.gy(T, s * 5.3); L.truss(T, (s * 5.3, 0, y), (s * 5.3, 0, top + 0.17), 0.36, every=0.72); T.box('metal', s * 5.3 - 0.5, s * 5.3 + 0.5, -0.5, 0.5, y, y + 0.05, STEEL, 'b'); L.S.post(*L.xz(T, s * 5.3, 0), 0.45, y + 4)
    for e in (-1, 1): T.box('concrete', s * 5.3 - 0.34, s * 5.3 + 0.34, e * 0.66 - 0.18, e * 0.66 + 0.18, y, y + 0.42, 0xaaa69e)
    T.small().bar('metal', (s * 5.3, 0, top - 1.3), (s * 4.0, 0, top - 0.05), 0.05, 0.05, 0xc3c7cd, skip='az')
L.truss(T, (-5.3, 0, top), (5.3, 0, top), 0.36, every=0.72); hold(1.0); gy = top + 1.62
T.lathe('metal', 0, 0, [(0.05, top), (0.05, top + 0.2)], STEEL, 5)
for i in range(28):                                                # (the gauge's drum)
    a, b = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28; f = lambda t, v: (1.42 * math.cos(t), v, gy + 1.42 * math.sin(t)); T.face('metal', [f(a, -0.2), f(b, -0.2), f(b, 0.2), f(a, 0.2)], 0x8d90a0, (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
for s in (-1, 1): T.bar('metal', (s * 1.0, 0, gy - 1.0), (s * 1.9, 0, top + 0.15), 0.07, 0.07, STEEL, skip='az')
for s in (1, -1):
    dial(G[s], 0.2, gy, 1.4); L.neon(G[s], 0, 0.2, top - 1.12, 'VIRITYS', 0.82, CYAN, 'slant', halo=0.24, solid=0x3f8f9e); L.halo(G[s], 0, 0.0, gy, 2.5, 2.5, PINK, 0.16, 16)
    L.tube(G[s], [(-5.05, 0.24, top + 0.1), (-1.6, 0.24, top + 0.1)], PINK); L.tube(G[s], [(1.6, 0.24, top + 0.1), (5.05, 0.24, top + 0.1)], PINK)
T.small().box('metal', -2.6, 2.6, -0.03, 0.03, top - 1.17, top - 1.13, DARK, ''); [T.small().bar('metal', (s * 2.3, 0, top - 1.15), (s * 2.3, 0, top), 0.03, 0.03, DARK, skip='az') for s in (-1, 1)]; L.pool(*at(GU, MID), 3.4, CYAN, 0.3, oval=1.5, deg=WEST)

# ---- bulbs in a zigzag over the lane, from posts between the bumpers of the two rows
L.lights([at(21.4, -7.6), at(27.8, 11.1), at(34.2, -7.6), at(40.6, 11.1), at(47.0, -7.6)], 5.3, 0.75, step=1.05, cols=(WARM, PINK, WARM, CYAN, WARM, AMBER), glow=0.11)

# ---- bonnets up: what is under them laid on the parked car's own bonnet (its height at the middle and at the wing, from the windscreen forwards)
HOOD = dict(golf2=((.88, .849, .813, .761), (.862, .829, .795, .748)), civic=((.852, .807, .752, .682), (.826, .784, .712, .636)), s2=((.889, .867, .837, .788), (.863, .833, .805, .763)), v940=((.886, .857, .821, .781), (.862, .826, .79, .753)), r32=((.908, .88, .847, .796), (.888, .857, .825, .773)))


def bonnet(u, v, deg, kind, col, cam=PINK, along=False, open_=64):
    x, z = at(u, v); T = L.T(x, z, deg); F = T.small(); V = (0.92, 1.2, 1.5, 1.8); W = 0.62; mid, edge = HOOD[kind]; gu, gv = (L.gy(T, 0.7) - L.gy(T, -0.7)) / 1.4, (L.gy(T, 0, 1.2) - L.gy(T, 0, -1.2)) / 2.4; g = L.gy(T)
    Y = lambda a, b, o=0.0: g + gu * a + gv * b + o; h = lambda i, s: (mid if s == 0 else edge)[i]; hold(0.6)
    for i in range(3):
        for s in (-1, 1): T.face('paint', [(0, V[i], Y(0, V[i], h(i, 0) + 0.055)), (s * W, V[i], Y(s * W, V[i], h(i, 1) + 0.055)), (s * W, V[i + 1], Y(s * W, V[i + 1], h(i + 1, 1) + 0.055)), (0, V[i + 1], Y(0, V[i + 1], h(i + 1, 0) + 0.055))], 0x1f2027, (0, 0, 1)); F.bar('metal', (s * W, V[i], Y(s * W, V[i], h(i, 1) + 0.06)), (s * W, V[i + 1], Y(s * W, V[i + 1], h(i + 1, 1) + 0.06)), 0.05, 0.03, dim(col, 0.8), skip='az')
    c = Y(0, 1.3, mid[1] + 0.045); hold(0.3); q = (-0.12, 0.12, 1.02, 1.62) if along else (-0.38, 0.26, 1.24, 1.48); T.box('paint', *q, c - 0.1, c + 0.055, cam, 'b'); hold(0.7)                                   # (the engine's cover, its caps)
    for i in range(4): F.lathe('metal', *((0, 1.12 + i * 0.13) if along else (-0.28 + i * 0.145, 1.36)), [(0.028, c + 0.055), (0.024, c + 0.075)], 0xe6e8ec, 6)
    F.bar('metal', (-0.52, 1.03, c + 0.1), (0.52, 1.03, c + 0.1), 0.05, 0.03, 0xd9dce2); [F.lathe('metal', s * 0.52, 1.03, [(0.09, c - 0.03), (0.085, c + 0.08), (0.03, c + 0.1)], 0xc9ccd2, 9) for s in (-1, 1)]                 # (the brace between the towers)
    L.turbo(F, 0.33 if along else 0.4, 1.36 if along else 1.62, c - 0.07, 0.075); F.tube('metal', [(0.4, 1.5, c + 0.03), (0.2, 1.68, c + 0.01), (-0.25, 1.7, c + 0.01), (-0.42, 1.55, c + 0.03), (-0.34, 1.4, c + 0.03)], 0.034, 0xd9dce2, 7)
    F.box('paint', 0.34, 0.54, 1.12, 1.3, c - 0.05, c + 0.05, 0x3a3c46, 'b'); F.box('milk', -0.55, -0.42, 1.2, 1.36, c - 0.05, c + 0.05, 0xe9efe9, 'b'); F.box('metal', -0.55, 0.55, 1.74, 1.79, Y(0, 1.76, mid[3] + 0.02), Y(0, 1.76, mid[3] + 0.065), 0xb9bdc3, 'b')
    a = math.radians(open_); l = 0.98; P = lambda e, t, o=0.0: (e * W * (1.06 - 0.06 * t), 0.86 + l * t * math.cos(a) + o * math.sin(a), Y(0, 0.86, mid[0] + 0.045) + l * t * math.sin(a) - o * math.cos(a)); hold(0.12)
    T.face('metal', [P(-1, 0), P(1, 0), P(1, 1), P(-1, 1)], col, (0, -math.sin(a), math.cos(a))); [T.face('metal', [P(s, 0), P(s, 1), P(s, 1, 0.035), P(s, 0, 0.035)], col, (s, 0, 0)) for s in (-1, 1)]; T.face('metal', [P(-1, 1), P(1, 1), P(1, 1, 0.035), P(-1, 1, 0.035)], col, (0, math.cos(a), math.sin(a)))
    hold(0.6); T.face('paint', [P(-1, 0, 0.035), P(1, 0, 0.035), P(1, 1, 0.035), P(-1, 1, 0.035)], mixed(col, 0x1c1d24, 0.72), (0, math.sin(a), -math.cos(a)))
    for p, q in (((-0.8, 0.12), (-0.3, 0.88)), ((0.8, 0.12), (0.3, 0.88)), ((-0.8, 0.88), (0.8, 0.88))): F.bar('metal', P(*p, 0.05), P(*q, 0.05), 0.05, 0.03, mixed(col, 0x2a2b34, 0.45), skip='az')
    F.bar('metal', (0.5, 1.74, Y(0.5, 1.74, edge[3] + 0.03)), P(0.78, 0.72, 0.04), 0.014, 0.014, STEEL, skip='az'); hold(0.15); F.bar('lamp', P(-0.5, 0.5, 0.06), P(0.5, 0.5, 0.06), 0.03, 0.02, 0xfff3dc); hold(1.0)


# ---- the two rows: Japan's on the left as one comes in, Germany's on the right, noses to the lane, a gap in each where something else is shown
N_, S_ = -5.0, 8.5; X = [23.0 + 3.2 * i for i in range(8)]
for u, w, n, c in ((X[0], 'r32 ~3a3e44', None, 1.2), (X[1], 's14 ~5a3f86', PINK, -1.5), (X[2], 'rx7 #c9ccd0', None, 0.6), (X[3], 'civic #f2b90f', None, -0.8), (X[5], 'supra #1c2a52', CYAN, 2.4), (X[6], 'rx7 #5c0815', None, -1.0), (X[7], 'civic #eeeeea', None, 1.6)): car(u, N_, SOUTH, w, neon=n, crook=c)
for u, w, n, c in ((X[0], 'golf2 #0f4d38', None, -1.4), (X[1], 'e30 #b01217', None, 1.0), (X[3], 's2 #c4c8cc', None, 1.3), (X[5], 'golf2 #b01217', None, -1.2), (X[6], 'e36 #e9e9e6', VIOLET, 0.8)): car(u, S_, NORTH, w, neon=n, crook=c)
bonnet(X[3], N_, SOUTH - 0.8, 'civic', 0xf2b90f, 0xc8323c); bonnet(X[3], S_, NORTH + 1.3, 's2', 0xc4c8cc, CYAN, True); bonnet(X[5], S_, NORTH - 1.2, 'golf2', 0xb01217, 0xe9e4d8)
for u, w, c in ((26.2, 's14 #eeeeea', 1.5), (32.6, 'v940 #5a1418', -2.2), (35.8, 'e30 ~b9bdc1', 1.4), (45.4, 'golf2 #1b1c20', -1.0)): car(u, 13.7, SOUTH, w, crook=c)                # (behind them, those who came late)
for u, w, c in ((35.8, 's2 #16264f', 2.0), (39.0, 'e36 #b01217', -1.6), (45.4, 'r32 #8e1014', 1.2)): car(u, -10.2, NORTH, w, crook=c)

# ---- the car on its own spare wheels, over mirrors: they show the pipe under it and the pink of the evening
u, v = X[2], S_; T = L.T(*at(u, v), NORTH); F = T.small(); g = L.foot(T, -0.8, 0.8, -1.35, 1.35); up = 0.46; car(u, v, NORTH, 'e36 #e3ab12', up)
for a in (-0.74, 0.74):
    for b in (-1.35, 1.35): y = L.gy(T, a, b); [L.flat(F, a, b, y + i * 0.225, 0.3, 0.215, 0xe7c25a if i else 0xd9dce0, 5) if i else F.lathe('paint', a, b, [(0.24, y), (0.3, y + 0.05), (0.3, y + 0.17), (0.24, y + 0.215)], RUBBER, 12, cap=False) for i in range(2)]
for i in range(4):
    for j in range(2):                                              # (the mirrors, a tile's width apart, each a little askew)
        a, b, e = -0.36 + 0.72 * j, -1.5 + i * 1.0, 0.012 * ((i + j) % 3); q = [(a - 0.33, b - 0.46), (a + 0.33, b - 0.46), (a + 0.33, b + 0.46), (a - 0.33, b + 0.46)]; hold(0.5); F.box('metal', a - 0.345, a + 0.345, b - 0.475, b + 0.475, g[1] - 0.02, g[1] + 0.05, 0xc7ccd4, 'b')
        F.face('lamp', [(*p, g[1] + 0.056 + e) for p in q], lambda x_, z_, y_, i=i, j=j: mixed(0x2c2438, 0xd88fb8, 0.15 + 0.5 * noise(i * 3 + j, x_ * 1.7 + z_)), (0, 0, 1), True); hold(1.0)
F.tube('metal', [(0.2, -2.12, g[1] + up + 0.17), (0.2, -1.5, g[1] + up + 0.12), (0.08, -0.4, g[1] + up + 0.1), (0.05, 1.0, g[1] + up + 0.12)], 0.038, 0xd6c9e6, 7); F.tube('metal', [(0.2, -1.75, g[1] + up + 0.15), (0.2, -1.2, g[1] + up + 0.12)], 0.1, 0xc9ccd2, 9)
F.lathe('metal', 0, -1.35, [(0.12, g[1] + up + 0.08), (0.14, g[1] + up + 0.16)], 0x7d8088, 8); L.tube(T, [(-0.95, -2.0, g[1] + 0.06), (-0.95, 2.1, g[1] + 0.06), (0.95, 2.1, g[1] + 0.06), (0.95, -2.0, g[1] + 0.06)], PINK, 0.022); L.pool(*at(u, v), 2.3, PINK, 0.6, oval=1.5, deg=NORTH + 90)


# ---- the boot full of loudspeakers, its tail to the lane, and what it was measured at
def horn(T, u, v, y, r, col, s=1, n=16):
    """A loudspeaker's cone in a flat front, looking along +v (s 1) or -v: rim, rubber, cone, cap."""
    F = T.small(); R = ((1.0, 0.0), (0.86, 0.035), (0.78, 0.05), (0.66, 0.035), (0.26, 0.012), (0.0, 0.05)); C = (0xb9bdc6, 0x3a3c46, 0x24252c, col, mixed(col, 0xffffff, 0.35))
    for (a, p), (b, q), c in zip(R, R[1:], C):
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f = lambda e, o, t: (u + e * r * math.cos(t), v + s * o, y + e * r * math.sin(t)); F.face('paint', [f(a, p, t0), f(a, p, t1), f(b, q, t1), f(b, q, t0)][:4 if b else 3], c, ((q - p) * 6 * math.cos((t0 + t1) / 2) * 1.0, s, (q - p) * 6 * math.sin((t0 + t1) / 2)))


u, v = X[7], S_ + 0.35; car(u, v, SOUTH, 'v940 #16382c'); T = L.T(*at(u, v), SOUTH); F = T.small(); g = L.gy(T); hold(0.45)
T.box('paint', -0.66, 0.66, -2.64, -2.2, g + 0.5, g + 1.3, 0x24222e, ''); F.box('paint', -0.7, 0.7, -2.62, -2.56, g + 0.47, g + 0.5, 0x4a3f63, ''); [horn(T, s * 0.33, -2.645, g + 0.8, 0.27, PINK if s < 0 else CYAN, -1) for s in (-1, 1)]; [horn(T, e * 0.21, -2.645, g + 1.19, 0.085, 0xd9d3ea, -1, 10) for e in (-2.4, -0.8, 0.8, 2.4)]
hold(0.12); q = [(-0.64, -2.12, g + 1.36), (0.64, -2.12, g + 1.36), (0.6, -3.02, g + 1.72), (-0.6, -3.02, g + 1.72)]; T.face('metal', q, 0x16382c, (0, -0.4, 1)); T.face('paint', [(a, b, y - 0.04) for a, b, y in q], 0x3a4a48, (0, 0.4, -1)); T.face('metal', [q[2], q[3], (*q[3][:2], q[3][2] - 0.04), (*q[2][:2], q[2][2] - 0.04)], 0x16382c, (0, -1, 0)); hold(0.6); T.face('glass', [(-0.5, -2.22, g + 1.415), (0.5, -2.22, g + 1.415), (0.48, -2.68, g + 1.6), (-0.48, -2.68, g + 1.6)], 0x2a3446, (0, -0.4, 1))
[F.bar('metal', (s * 0.68, -2.45, g + 1.05), (s * 0.6, -2.7, g + 1.55), 0.02, 0.02, STEEL, skip='az') for s in (-1, 1)]; hold(1.0); L.tube(T, [(-0.64, -2.68, g + 0.53), (0.64, -2.68, g + 0.53)], VIOLET, 0.014); L.pool(*L.xz(T, 0, -3.6), 2.2, VIOLET, 0.26, oval=1.3, deg=SOUTH)
L.board(*at(48.9, 6.4), NORTH - 52, [('ENNÄTYS', '141 DB', AMBER), ('NYT', '139 DB', LIME), ('IKKUNAT', 'EHJÄT', PINK)], 2.5, 1.35, 1.25, 'BASSOMITTARI', CYAN)

# ---- the polishing corner: buckets, cloths, foam run off towards the forest, and on the trestles the wing alone; its car went on without
u, v = X[4], N_; T = L.T(*at(u, v), SOUTH); F = T.small(); y = L.gy(T); L.gazebo(*at(u, v - 0.2), SOUTH, 3.0, 0x8fc9c4, 0xe9dff2); hold(0.6)
for s in (-1, 1):
    for e in (-1, 1): F.bar('wood', (s * 0.62, 0.25 + e * 0.28, y), (s * 0.62, 0.25, y + 0.78), 0.05, 0.05, WOOD, skip='az')
    F.box('wood', s * 0.62 - 0.05, s * 0.62 + 0.05, -0.08, 0.58, y + 0.76, y + 0.82, WOOD, '')
S9 = [(-0.2, 0.0), (-0.08, 0.05), (0.08, 0.06), (0.22, 0.09), (0.3, 0.14)]; hold(0.15)                          # (the wing's blade, its end plates, what held it)
for (a, p), (b, q) in zip(S9, S9[1:]):
    for i in range(6): e0, e1 = -0.98 + i * 0.3267, -0.98 + (i + 1) * 0.3267; T.face('metal', [(e0, 0.25 - a, y + 0.94 + p), (e1, 0.25 - a, y + 0.94 + p), (e1, 0.25 - b, y + 0.94 + q), (e0, 0.25 - b, y + 0.94 + q)], 0xd44a86 if i < 4 else mixed(0xd44a86, 0xffffff, 0.35), (0, (q - p) * 1.0, 1))
    T.face('metal', [(-0.98, 0.25 - a, y + 0.925 + p), (0.98, 0.25 - a, y + 0.925 + p), (0.98, 0.25 - b, y + 0.925 + q), (-0.98, 0.25 - b, y + 0.925 + q)], 0x7a2f55, (0, 0, -1))
for s in (-1, 1): T.box('metal', s * 0.99 - 0.012, s * 0.99 + 0.012, -0.12, 0.5, y + 0.84, y + 1.14, 0x2a2b34, ''); F.box('metal', s * 0.42 - 0.012, s * 0.42 + 0.012, 0.12, 0.34, y + 0.82, y + 0.97, 0xc7ccd4, '')
hold(0.5); F.lathe('paint', 0.35, 0.22, [(0.1, y + 1.005), (0.1, y + 1.03), (0.05, y + 1.05)], 0xf0c23e, 10); F.tube('paint', [(0.35, 0.22, y + 1.07), (0.35, 0.5, y + 1.09)], 0.035, 0x34363f, 7); F.tube('paint', [(0.35, 0.5, y + 1.08), (0.4, 0.75, y + 0.6), (0.7, 0.95, y + 0.02), (1.2, -0.6, y + 0.02)], 0.01, 0xe8793e, 4)       # (the polisher, left on the wing)
for a, b, c in ((-0.95, 1.05, 0x4f8fb0), (-0.55, 1.25, 0xf1efe8)): F.lathe('paint', a, b, [(0.13, y), (0.17, y + 0.34), (0.175, y + 0.36)], c, 11, cap=False); F.lathe('milk', a, b, [(0.165, y + 0.32), (0.12, y + 0.4), (0.0, y + 0.42)], 0xf3f1fa, 9, cap=False)
F.face('sheet', [(-1.12, 1.16, y + 0.37), (-0.86, 1.2, y + 0.38), (-0.84, 1.3, y + 0.12), (-1.1, 1.26, y + 0.1)], 0xf0a8ba, (0, 1, 0)); F.face('sheet', [(-0.5, 0.05, y + 1.03), (-0.2, 0.05, y + 1.03), (-0.22, 0.46, y + 0.97), (-0.5, 0.47, y + 0.85)], 0xa9dccf, (0, 0.3, 1))
T.box('wood', -1.3, -0.1, -1.3, -0.95, y + 0.66, y + 0.7, WOOD, ''); [F.bar('metal', (a, -1.12, y), (a, -1.12, y + 0.66), 0.03, 0.3, STEEL) for a in (-1.2, -0.2)]
for i, c in enumerate((0xd97a9c, 0x5f9ea8, 0xf0c23e, 0x8d6fb8, 0xe9e4d8, 0x6fae7a)): F.lathe('paint', -1.18 + i * 0.17, -1.12, [(0.045, y + 0.7), (0.045, y + 0.86), (0.015, y + 0.9), (0.015, y + 0.94)], c, 7)
hold(1.0); L.word(F, 0, -1.63, y + 1.5, 'KIILLOTUS', 0.26, 0x6a4a8c, font='slant', keep=0.5); L.pool(*at(u, v), 2.0, COOL, 0.35)
for i, (l, o, w, k) in enumerate(((11.0, 0.0, 0.3, 0.55), (7.5, 0.26, 0.34, 0.6), (4.6, -0.3, 0.36, 0.62), (9.0, -0.14, 0.2, 0.6), (3.0, 0.5, 0.4, 0.66), (2.2, -0.55, 0.42, 0.7))): L.skid([at(34.7 + 0.2 * i + l * t, -3.7 + o + 1.9 * (l * t / 11) ** 0.7 + 0.07 * math.sin(l * t * 1.7 + i)) for t in (j / 14 for j in range(15))], w * 1.0, k)          # (wet, in strands, the way the yard falls)
for i in range(16):                                                 # (what is left of the foam: small rags of it, thick by the buckets, single ones down the wet)
    e = (i / 15) ** 2; a, b, r = 34.75 + 5.5 * e + 0.5 * noise(i, 3), -3.75 + 1.5 * e ** 0.6 + 0.5 * (noise(i, 8) - 0.5), (0.11 - 0.06 * e) * (0.5 + noise(i, 1)); x, z = at(a, b); t = L.T(x, z, 50 * i).small(); q = L.gy(t) + 0.02; hold(0.5); t.face('milk', [(r * k * math.cos(j * 1.05) * 1.4, r * k * math.sin(j * 1.05), q) for j, k in enumerate((1, 0.6, 1.1, 0.8, 1.2, 0.7))], 0xf6f3fb, (0, 0, 1)); hold(1.0)

# ---- the wheel stand in the other gap: a lit back wall of deep wheels, a cloth of turbos and gauges before it
u, v = X[4], S_; T = L.T(*at(u, v + 1.5), NORTH); y = L.gy(T); hold(0.6); T.box('boards', -1.5, 1.5, -0.1, 0.0, y - 0.05, y + 2.35, 0x3a3550, ''); [T.box('metal', s * 1.5 - 0.04, s * 1.5 + 0.04, -0.75, 0.04, y - 0.05, y + 2.4, 0x6b6c75, 'b') for s in (-1, 1)]; hold(1.0); L.solid(T, -1.5, 1.5, -0.7, 0.3, y + 2.3)
L.rimwall(T, 0, 0.0, y + 0.42, 4, 2); L.neon(T, 0, 0.0, y + 1.72, 'VANTEET', 0.42, AMBER, 'slant', halo=0.2); L.parts(*at(u + 0.1, v - 0.9), NORTH + 4, 0x4f3f6e); L.rims(*at(u - 1.25, v - 0.6), 0, 4, 0xe7c25a, 5); L.rims(*at(u - 1.2, v + 0.15), 0, 2, 0x9fd8d2, 8); L.pool(*at(u, v - 0.4), 2.4, AMBER, 0.32)

# ---- small stories by the bumpers: the can that did not fit under, a hill of a road that won, a shopping trolley entered in its own class
x, z = at(X[0] - 0.1, S_ - 2.45); T = L.T(x, z, NORTH); F = T.small(); y = L.gy(T); hold(0.4); F.lathe('metal', 0.05, 0.1, [(0.026, y), (0.033, y + 0.012), (0.033, y + 0.11), (0.026, y + 0.122)], 0x5fc9c4, 9); F.lathe('paint', 0.05, 0.1, [(0.0335, y + 0.04), (0.0335, y + 0.08)], PINK, 9, cap=False); hold(1.0); L.aframe(*at(X[0] + 1.35, S_ - 2.6), NORTH + 14, [('TÖLKKI-', 0.12, PINK), ('TESTI', 0.12, PINK), ('EI MAHDU', 0.085, WHITE), ('HYVÄ!', 0.13, 0xc8f060)], h=0.95)
x, z = at(48.6, N_ + 1.2); T = L.T(x, z, SOUTH + 12); F = T.small(); y = L.gy(T); r = lambda a, b, h: (a, b, y + h); hold(0.4)
for h, w0, w1 in ((0.4, 0.2, 0.34), (0.62, 0.22, 0.4), (0.86, 0.25, 0.46)): F.tube('metal', [r(-w0, -w1, h), r(w0, -w1, h), r(w0, w1, h), r(-w0, w1, h), r(-w0, -w1, h)], 0.013, 0xd6d8dc, 5)          # (its basket, low over deep wheels)
for i in range(9): t = -1 + i / 4; [F.bar('metal', r(s * 0.2, t * 0.34, 0.4), r(s * 0.25, t * 0.46, 0.86), 0.008, 0.008, 0xd6d8dc, skip='az') for s in (-1, 1)]
for i in range(5): t = -1 + i / 2; [F.bar('metal', r(t * 0.2, s * 0.34, 0.4), r(t * 0.25, s * 0.46, 0.86), 0.008, 0.008, 0xd6d8dc, skip='az') for s in (-1, 1)]; F.bar('metal', r(t * 0.2, -0.34, 0.4), r(t * 0.2, 0.34, 0.4), 0.008, 0.008, 0xd6d8dc, skip='az')
F.tube('paint', [r(-0.27, -0.62, 1.0), r(0.27, -0.62, 1.0)], 0.022, PINK, 6); [F.bar('metal', r(s * 0.25, -0.46, 0.86), r(s * 0.27, -0.62, 1.0), 0.016, 0.016, STEEL, skip='az') for s in (-1, 1)]; F.box('metal', -0.42, 0.42, -0.86, -0.62, y + 1.12, y + 1.135, 0x2a2b34, ''); [F.box('metal', s * 0.42 - 0.008, s * 0.42 + 0.008, -0.9, -0.58, y + 1.04, y + 1.2, PINK, '') for s in (-1, 1)]; [F.bar('metal', r(s * 0.2, -0.62, 1.0), r(s * 0.2, -0.72, 1.12), 0.012, 0.012, STEEL, skip='az') for s in (-1, 1)]
hold(1.0); t = T.turn((0, 0), 90); [L.wheel(t.small(), s * 0.3, e * 0.26, y + 0.13, 0.13, 0.13, 0xe7c25a, 5) for s in (-1, 1) for e in (-1, 1)]; F.box('metal', -0.22, 0.22, -0.32, 0.32, y + 0.17, y + 0.2, DARK, ''); [F.tube('metal', [r(i * 0.2, j * 0.3, 0.19), r(i * 0.2, j * 0.33, 0.4)], 0.014, 0xd6d8dc, 5) for i in (-1, 1) for j in (-1, 1)]; L.turbo(F, 0.0, 0.1, y + 0.42, 0.12); L.pool(x, z, 1.0, LIME, 0.6); L.S.post(x, z, 0.4, y + 1.0); L.aframe(*at(47.6, N_ + 2.35), SOUTH - 10, [('LUOKKA', 0.12, WHITE), ('MUUT', 0.17, 0xc8f060)], h=0.8)

for u, v, d, w in ((X[1] + 1.5, N_ + 2.5, SOUTH - 14, [('412 HV', 0.13, PINK), ('EI MYYDÄ', 0.095, WHITE)]), (X[6] + 1.55, N_ + 2.55, SOUTH + 8, [('KAKSI', 0.12, CYAN), ('ROOTTORIA', 0.08, WHITE), ('0 MÄNTÄÄ', 0.08, WHITE)]), (X[6] - 1.6, S_ - 2.5, NORTH + 10, [('ÄITI EI', 0.12, WHITE), ('TIEDÄ', 0.13, PINK)])): L.aframe(*at(u, v), d, w, h=0.72)

# ---- the stage across the lane's end: deck, girders, a wall of lit tiles like a stereo's bars, spots, the winner on a disc
SU, SV = 66.2, MID; T = L.T(*at(SU, SV), WEST); F = T.small(); a, b = 4.0, 2.9; lo, hi = L.foot(T, -a, a, -b, b); y = hi + 0.5; hold(0.7); R0 = y + 4.7
T.box('paint', -a, a, -b, b, lo - 0.3, y - 0.05, 0x2f2c3e, 'bt'); T.box('wood', -a - 0.03, a + 0.03, -b - 0.03, b + 0.03, y - 0.05, y, 0x5a5468, 'b'); L.solid(T, -a, a, -b, b, y); L.tube(T, [(-a, b + 0.05, y - 0.03), (a, b + 0.05, y - 0.03)], PINK, 0.03)
for i in range(8): F.box('paint', -a + i * 1.0 + 0.04, -a + i * 1.0 + 0.96, b, b + 0.02, lo + 0.02, y - 0.1, (0x4f3f6e, 0x3a3550)[i % 2], 'n')
for i in range(3): T.box('wood', a + 0.02 + i * 0.32, a + 0.34 + i * 0.32, 0.6, 1.8, lo - 0.2, y - 0.2 * (i + 1), 0x6a6478, 'b')
hold(0.8); [L.truss(T, (s * (a - 0.2), e, y - 0.02), (s * (a - 0.2), e, R0 + 0.16), 0.3, every=0.7) for s in (-1, 1) for e in (-b + 0.25, b - 0.25)]; [L.truss(T, (-a + 0.2, e, R0), (a - 0.2, e, R0), 0.3, every=0.7) for e in (-b + 0.25, b - 0.25)]; [L.truss(T, (s * (a - 0.2), -b + 0.25, R0), (s * (a - 0.2), b - 0.25, R0), 0.3, every=0.7) for s in (-1, 1)]; hold(1.0)
hold(0.6); T.box('metal', -a + 0.45, a - 0.45, -b + 0.08, -b + 0.2, y + 0.55, R0 - 0.3, 0x17161f, ''); [F.box('metal', s * 2.2 - 0.05, s * 2.2 + 0.05, -b + 0.1, -b + 0.18, y, y + 0.55, DARK, 'bt') for s in (-1, 1)]; hold(0.12); n, m = 20, 12; w, h = (2 * a - 1.0) / n, (R0 - 0.35 - y - 0.6) / m
for i in range(n):                                                  # (the bars: what the bass, the middle and the hiss do this moment)
    k = max(2, min(m, round(m * (0.42 + 0.34 * math.sin(i * 0.55 + 0.6) + 0.3 * (noise(i, 4.4) - 0.4)))))
    for j in range(m): c = mixed(mixed(CYAN, VIOLET, min(1, j / 5)), PINK, max(0, (j - 4) / 5)) if j < k else 0x2a2438; e = -a + 0.5 + i * w; (lit(F, [(e + 0.03, -b + 0.215, y + 0.6 + j * h + 0.03), (e + w - 0.03, -b + 0.215, y + 0.6 + j * h + 0.03), (e + w - 0.03, -b + 0.215, y + 0.6 + (j + 1) * h - 0.03), (e + 0.03, -b + 0.215, y + 0.6 + (j + 1) * h - 0.03)], c, (0, 1, 0)) if j < k or (i + j) % 2 else None)
hold(0.6); T.box('metal', -2.75, 2.75, b - 0.16, b + 0.02, R0 + 0.2, R0 + 0.98, 0x2a2438, ''); hold(1.0); L.neon(T, 0, b + 0.03, R0 + 0.36, 'KAUDEN PÄÄTÖS', 0.42, WARM, halo=0.22); L.tube(T, [(-2.68, b + 0.06, R0 + 0.27), (2.68, b + 0.06, R0 + 0.27), (2.68, b + 0.06, R0 + 0.91), (-2.68, b + 0.06, R0 + 0.91), (-2.68, b + 0.06, R0 + 0.27)], PINK)
gu, gv = (L.gy(T, 1.2, 0.15) - L.gy(T, -1.2, 0.15)) / 2.4, (L.gy(T, 0, 1.35) - L.gy(T, 0, -1.05)) / 2.4; q = y + 0.04 + 2.45 * math.hypot(gu, gv); f = lambda i, r, o=0.0: (r * math.cos(2 * math.pi * i / 32), 0.15 + r * math.sin(2 * math.pi * i / 32), q + o + gu * r * math.cos(2 * math.pi * i / 32) + gv * r * math.sin(2 * math.pi * i / 32))       # (the disc: tilted as the yard under it is, for the game sets a car the way its ground lies)
T.face('metal', [f(i, 2.45) for i in range(32)], 0x8d90a0, (0, 0, 1)); [T.face('metal', [(*f(i, 2.45)[:2], y), (*f(i + 1, 2.45)[:2], y), f(i + 1, 2.45), f(i, 2.45)], 0x5a5b6c, (math.cos(2 * math.pi * (i + 0.5) / 32), math.sin(2 * math.pi * (i + 0.5) / 32), 0)) for i in range(32)]; L.tube(T, [f(i, 2.47, -0.03) for i in range(33)], CYAN, 0.02); x, z = L.xz(T, 0, 0.15); L.car(x, z, WEST - 32, 'supra #d4500f', q - M.ground(x, z))
for i, c in enumerate((PINK, WARM, COOL, COOL, WARM, CYAN)):       # (six lamps on the front girder and the back one, their rays on the car)
    u = -2.9 + (i % 3) * 2.9; v = b - 0.25 if i < 3 else -b + 0.25; F.lathe('metal', u, v, [(0.13, R0 - 0.5), (0.13, R0 - 0.24), (0.06, R0 - 0.2)], DARK, 8); hold(0.15); F.lathe('lamp', u, v, [(0.11, R0 - 0.51), (0.0, R0 - 0.505)], c, 8, cap=False); hold(1.0); beam((*T.P(u, v), R0 - 0.52), (*T.P(u * 0.45, v * 0.15 + 0.1), y + 0.3), 0.1, 0.75, c, 0.3)
L.pool3(T, 0, 0.15, q + 0.09, 2.3, 2.3, WARM, 0.4); L.pool(*at(SU - 4.6, SV), 3.4, PINK, 0.3, oval=1.5, deg=WEST)

# ---- beside it the records and the prizes: what beat everybody this summer stands on the top step
T = L.T(*at(63.9, -5.6), WEST + 22); F = T.small(); lo, y = L.foot(T, -1, 1, -0.4, 0.4); hold(0.6); T.box('paint', -1.0, 1.0, -0.36, 0.36, lo - 0.05, y + 0.92, 0x34304a, 'b'); T.box('wood', -1.06, 1.06, -0.42, 0.42, y + 0.92, y + 0.97, 0x6a6478, ''); L.solid(T, -1.06, 1.06, -0.42, 0.42, y + 0.97); hold(1.0)
for i in range(9): h = 0.12 + 0.5 * abs(math.sin(i * 1.3 + 0.5)); lit(F, [(-0.86 + i * 0.2, 0.365, y + 0.12), (-0.74 + i * 0.2, 0.365, y + 0.12), (-0.74 + i * 0.2, 0.365, y + 0.12 + h), (-0.86 + i * 0.2, 0.365, y + 0.12 + h)], mixed(PINK, CYAN, i / 8), (0, 1, 0))
for s in (-1, 1): F.box('metal', s * 0.62 - 0.27, s * 0.62 + 0.27, -0.24, 0.24, y + 0.97, y + 1.05, 0xb9bdc3, 'b'); F.lathe('paint', s * 0.62 - 0.03, 0, [(0.2, y + 1.05), (0.2, y + 1.065)], 0x1d1d24, 16); F.lathe('paint', s * 0.62 - 0.03, 0, [(0.07, y + 1.066), (0.07, y + 1.068)], (PINK, AMBER)[s > 0], 10); F.bar('metal', (s * 0.62 + 0.2, -0.18, y + 1.1), (s * 0.62 + 0.09, 0.1, y + 1.08), 0.012, 0.012, WHITE, skip='az')
F.box('metal', -0.22, 0.22, -0.2, 0.2, y + 0.97, y + 1.04, 0x2a2b34, 'b'); hold(0.15); [F.box('lamp', -0.16 + i * 0.08, -0.13 + i * 0.08, -0.12 + j * 0.1, -0.09 + j * 0.1, y + 1.04, y + 1.046, (CYAN, PINK, AMBER, LIME, WHITE)[(i + j) % 5], 'b', True) for i in range(5) for j in range(3)]; hold(1.0); F.tube('paint', [(-0.12, 0.0, y + 1.06), (-0.1, 0.0, y + 1.15), (0.0, 0.02, y + 1.17), (0.1, 0.0, y + 1.15), (0.12, 0.0, y + 1.06)], 0.018, 0xe9e4d8, 5)
L.speakers(*at(63.0, -8.0), WEST + 26, 2); L.speakers(*at(64.0, -3.35), WEST + 12, 2); L.pallets(*at(65.6, -7.3), WEST + 15, 3, cushion=0xb86f86); L.flags(*at(66.6, -4.4), 6.6, (PINK, 0xf4f0ea, 0x6fc9c4), wind=0.9); L.flags(*at(66.6, 8.2), 6.6, (0x8d6fb8, 0xf4f0ea, AMBER), wind=0.9)
T = L.T(*at(64.6, 9.3), WEST - 14); F = T.small()                   # (the steps: a speed bump on the first, the front lips it broke on the two others)
for u, h, c in ((0, 0.62, 0xf6dc9c), (-1.35, 0.4, 0xd9dce2), (1.35, 0.26, 0xe0b48f)):
    lo, y = L.foot(T, u - 0.65, u + 0.65, -0.45, 0.45); hold(0.6); T.box('paint', u - 0.66, u + 0.66, -0.45, 0.45, lo - 0.05, y + h, c, 'b'); L.word(F, u, 0.455, y + h * 0.5 - 0.1, '1' if not u else '2' if u < 0 else '3', 0.2, 0x5a4a6e, keep=0.5); hold(1.0); L.solid(T, u - 0.66, u + 0.66, -0.45, 0.45, y + h); q = y + h
    if not u:
        for i in range(4):                                          # (the bump: rubber, a yellow piece and a black one in turn)
            e0, e1 = -0.6 + i * 0.3, -0.6 + (i + 1) * 0.3; c = 0xf0c23e if i % 2 else 0x26262c; hold(0.35); P = [(-0.2, 0.0), (-0.12, 0.05), (0, 0.07), (0.12, 0.05), (0.2, 0.0)]
            for (p, g), (r_, t) in zip(P, P[1:]): F.face('paint', [(e0, p, q + g), (e1, p, q + g), (e1, r_, q + t), (e0, r_, q + t)], c, (0, (p + r_), 0.3))
        F.lathe('metal', 0.3, -0.27, [(0.1, q), (0.03, q + 0.06), (0.025, q + 0.16), (0.12, q + 0.26), (0.15, q + 0.46)], 0xe7c25a, 12, cap=False); F.lathe('metal', -0.15, -0.3, [(0.07, q), (0.02, q + 0.04), (0.02, q + 0.1), (0.09, q + 0.18), (0.1, q + 0.3)], 0xd9dce2, 10, cap=False); hold(1.0)
    else:                                                            # (a lip, bent, a bite out of it)
        for i in range(6):
            if (i == 2 and u < 0) or (i == 4 and u > 0): continue
            t0, t1 = -1 + i / 3, -1 + (i + 1) / 3; f = lambda t, o, g: (u + 0.6 * t, 0.12 + 0.18 * (1 - t * t) + o, q + 0.02 + g + 0.05 * t * (1 if u < 0 else -1) + 0.05); hold(0.25); c = 0x1f5fae if u < 0 else 0xf0eee6
            F.face('sheet', [f(t0, 0.0, 0.0), f(t1, 0.0, 0.0), f(t1, -0.03, 0.14), f(t0, -0.03, 0.14)], c, (0, 1, 0.2)); F.face('sheet', [f(t0, 0.05, 0.0), f(t1, 0.05, 0.0), f(t1, -0.1, 0.0), f(t0, -0.1, 0.0)], dim(c, 0.7), (0, 0, 1)); hold(1.0)
L.board(*at(65.7, 9.6), WEST - 14, [('HIDASTE', '3', AMBER), ('ETUHELMAT', '0', PINK)], 2.5, 1.05, 1.5, None, AMBER)

# ---- where the cruise pulled out an hour ago: along the ring lane, two that could not leave it quietly
L.burn(at(56.6, 9.5), at(57.4, -9.5), 0.9); L.skid([at(55.4 + 1.8 * math.sin(i / 9), 5.0 - 1.3 * i) for i in range(14)], dark=0.5); L.skid([at(57.0 + 1.9 * math.sin(i / 9), 5.4 - 1.3 * i) for i in range(14)], dark=0.46); L.donut(*at(57.6, 17.0), 3.6, 1.4, 0.8)
L.flags(*at(18.4, -5.4), 6.2, (CYAN, 0xf4f0ea, PINK), wind=0.4); L.flags(*at(18.4, 8.9), 6.2, (PINK, 0xf4f0ea, CYAN), wind=0.4); L.rubbish(*at(48.3, 10.4)); L.cooler(*at(41.0, -7.9), SOUTH + 20)
L.chair(*at(29.4, 12.6), SOUTH + 12, 0xc97a8a); L.chair(*at(30.3, 12.9), SOUTH - 16, 0x5f9ea8); L.cooler(*at(29.8, 13.6), SOUTH + 5, 0xd97a5c); L.boombox(*at(29.0, 13.6), SOUTH + 10)
L.done()
