"""The embankment 11. novembra krastmala between the stone bridge and the old town, a Saturday late in April (24 Dec 2026). Told of it: the motorcyclists open their season with a ride
through the city, and on 28 April 2018 it ended here on the embankment with a stage and a concert. The street and its lanes stay as they are; all of this is on the strip of parking
bays on the town's side of it and on the small paved green between the two rows of trees. One turns off the street into the bays through a light arch: motorcycles by the dozen on their
stands, all leaning one way, choppers and some with a sidecar among them, then the stage with a painted evening behind the band's things (nobody is on it: a drum kit, guitars on
their stands, a keyboard), its lamps and loudspeakers, a grill with skewers, a yellow barrel of kvass, benches, flags. Made up: every word, the flags' colours (no club has them),
the motorcycles (no make), the band's picture and that the stage stands just here.
    <Blender python> tools/riga/blender/cars_krastmala.py"""
from meetkit import *

from carbikes import bike

L = Life('cars_krastmala', (184.0, 276.0), 'riga'); R = L.r; A = At(L, 183.5, 274.0, 60.0); D = A.deg; TAU = 2 * math.pi       # (u along the bays, downstream to the south east; v to the street and the river)
SKY, ROSE, CREAM_, TEAL = 0x5b4a8c, 0xf08fb4, 0xfaf0e0, 0x5fb0ac
COLS = (0x8f3f46, 0x2f4f6f, 0xd9b04a, 0x2f3038, 0xb5503c, 0x5f8f84, 0xe9e2d2, 0x7a5fa8, 0x3f6f9e, 0xc8788e, 0x44464f, 0xd98a3c)

# ---- the ranks: noses to the street, a little downstream, every one leaning to its stand
EDGE = lambda u: 9.2 if u > 0 else 9.2 - 0.022 * u                    # (where the pavement ends)
def sidecar(u, v, col, deg):
    """A motorcycle with its boat beside it: a rounded shell, a small screen, its own wheel."""
    x, z = A.w(u, v); bike(L, x, z, D + deg, col, 'tour', 0.0, lite=True); T = L.T(x, z, D + deg); F = T.small(); y = L.gy(T); w = 0.92; hold(0.45)
    S = [(-0.95, 0.16, 0.5), (-0.6, 0.29, 0.44), (0.0, 0.33, 0.42), (0.55, 0.27, 0.42), (0.95, 0.1, 0.5)]; q = lambda s, i: (s[0], w + s[1] * math.cos(TAU * i / 8), y + s[2] + s[1] * 0.8 * math.sin(TAU * i / 8) * (1.15 if i > 4 else 0.75))
    for a, b in zip(S, S[1:]): [F.face('paint', [q(a, i), q(a, i + 1), q(b, i + 1), q(b, i)], col, (0, math.cos(TAU * (i + 0.5) / 8), math.sin(TAU * (i + 0.5) / 8))) for i in range(8)]
    F.face('paint', [(0.2, w - 0.2, y + 0.69), (0.2, w + 0.2, y + 0.69), (-0.4, w + 0.2, y + 0.69), (-0.4, w - 0.2, y + 0.69)], 0x3a2f34, (0, 0, 1)); F.face('sheet', [(0.26, w - 0.2, y + 0.66), (0.26, w + 0.2, y + 0.66), (0.14, w + 0.17, y + 0.92), (0.14, w - 0.17, y + 0.92)], 0x9fb3c4, (1, 0, 0.4)); F.bar('metal', (0.0, 0.1, y + 0.36), (0.0, w - 0.2, y + 0.36), 0.04, 0.04, CHROME); hold(1.0); L.wheel(F, -0.15, w + 0.42, y + 0.31, 0.3, 0.11, 0xc9ccd2, 5)

def rank(u0, u1, seed, special):
    n = int((u1 - u0) / 1.16); i = 0; u = u0
    while u < u1:
        k = i % 23; c = COLS[int(noise(i, seed) * 11.99)]; v = EDGE(u) + 1.55 + 0.12 * (noise(i, seed + 3) - 0.5); d = 76 + 5 * (noise(i, seed + 5) - 0.5)
        if k in special[0]: L.bike(*A.w(u, v + 0.1), D + d, c, -0.16, long=0.28); u += 1.28
        elif k in special[1]: sidecar(u, v, c, d); u += 2.15
        elif k in special[2]: u += 1.3                               # (one has ridden off)
        else: bike(L, *A.w(u, v), D + d, c, ('cruiser', 'naked', 'cruiser', 'tour', 'naked', 'sport')[int(noise(i, seed + 9) * 5.99)], -0.16, lite=True); u += 1.14
        i += 1
    e = lambda t: EDGE(t) + 1.55; a, b = L.T(*A.w((u0 + u1) / 2, e((u0 + u1) / 2)), D), (u1 - u0) / 2 + 0.4; g = L.gy(a); m = 4
    for j in range(m): L.solid(a, -b + 2 * b * j / m, -b + 2 * b * (j + 1) / m, -0.95, 0.95, max(L.gy(a, -b + 2 * b * (j + q) / m, 0) for q in (0, 1)) + LOW)
rank(-51.0, -15.5, 3, ((4, 13), (9, 20), (17,))); rank(27.5, 56.0, 8, ((3, 16), (10,), (6,)))

# ---- the way in: a light arch over the bays, its foot on the street's side clear of the lane
T = A.T(-55.0, 12.9, 90); F = T.small(); y = L.gy(T); W, H = 3.0, 4.6           # (T looks upstream to who comes)
for s in (-1, 1): truss(T, (s * W, y + 0.05), (s * W, y + H)); T.box('concrete', s * W - 0.42, s * W + 0.42, -0.42, 0.42, y - 0.1, y + 0.22, 0xb9b4ae, 'b'); L.solid(T, s * W - 0.35, s * W + 0.35, -0.35, 0.35, y + 4)
truss(T, (-W, y + H), (W, y + H))
for d in (1, -1):
    t = A.T(-55.0, 12.9, 90 if d > 0 else 270); hold(0.45); t.box('sheet', -2.7, 2.7, 0.24, 0.27, y + H - 0.42, y + H + 0.62, lambda u, v, q: mixed(SKY, 0xe0789a, 0.5 + 0.5 * math.sin(u * 0.55 + 0.4)), 'bsew'); hold(1.0); L.word(t.small(), 0, 0.285, y + H + 0.06, 'MOTOSEZONA', 0.42, 0xfff3e4, 'lamp', lit=True); L.word(t.small(), 0, 0.285, y + H - 0.28, 'ATKLĀTA' if d > 0 else 'LAI BALTS CEĻŠ', 0.22, 0xffd3dc, 'lamp', lit=True)
    L.tube(t, [(-W + 0.26, 0.24, y + 0.4), (-W + 0.26, 0.24, y + H - 0.5)], PINK, 0.025, 4); L.tube(t, [(W - 0.26, 0.24, y + 0.4), (W - 0.26, 0.24, y + H - 0.5)], CYAN, 0.025, 4)
for s, c in ((-1, PINK), (1, CYAN)): L.pool(*L.xz(T, s * (W - 0.4), 0), 1.8, c, 0.16)

# ---- the stage on the green: a deck, four legs of truss, a bowed roof, a painted evening behind, lamps, the band's things
T = A.T(1.2, -1.6); F = T.small(); lo, y = L.foot(T, -4.4, 4.4, -2.6, 2.4); h = y + 0.95; W, V0, V1, H = 4.4, -2.6, 2.4, 5.1; hold(0.6)
T.box('wood', -W, W, V0, V1, h - 0.12, h, 0x5a4a55, 'b')
for i in range(12): a = -W + 2 * W * i / 12; T.face('sheet', [(a, V1 - 0.02, lo - 0.1), (a + W / 6, V1 - 0.02, lo - 0.1), (a + W / 6, V1 - 0.02, h - 0.12), (a, V1 - 0.02, h - 0.12)], dim(SKY, 0.82 + 0.16 * (i % 2)), (0, 1, 0))
for s in (-1, 1): T.face('sheet', [(s * W, V0, lo - 0.1), (s * W, V1, lo - 0.1), (s * W, V1, h - 0.12), (s * W, V0, h - 0.12)], dim(SKY, 0.85), (s, 0, 0))
T.face('sheet', [(-W, V0, lo - 0.1), (W, V0, lo - 0.1), (W, V0, h), (-W, V0, h)], dim(SKY, 0.8), (0, -1, 0)); hold(1.0)
for s in (-1, 1):
    for v in (V0 + 0.2, V1 - 0.2): truss(T, (s * (W + 0.25), y), (s * (W + 0.25), y + H), v=v, step=0.8); L.solid(T, s * (W + 0.25) - 0.25, s * (W + 0.25) + 0.25, v - 0.25, v + 0.25, y + 4)
L.solid(T, -W, W, V0, V1, y + LOW)
bow = [(-W - 0.7 + (2 * W + 1.4) * i / 10, y + H + 0.95 * math.sin(math.pi * i / 10)) for i in range(11)]
for v in (V0 + 0.2, V1 - 0.2):
    for p, q in zip(bow[::2], bow[2::2]): truss(T, p, q, v=v, w=0.14, step=0.9)
hold(0.5)
for i, (p, q) in enumerate(zip(bow, bow[1:])):
    n = (-(q[1] - p[1]), 0, q[0] - p[0]); c = (0xf4c4cf, CREAM_)[i % 2]; T.face('sheet', [(p[0], V0 - 0.3, p[1] + 0.2), (q[0], V0 - 0.3, q[1] + 0.2), (q[0], V1 + 0.7, q[1] + 0.2), (p[0], V1 + 0.7, p[1] + 0.2)], c, n); T.face('sheet', [(p[0], V0 - 0.3, p[1] + 0.18), (q[0], V0 - 0.3, q[1] + 0.18), (q[0], V1 + 0.7, q[1] + 0.18), (p[0], V1 + 0.7, p[1] + 0.18)], 0x8f7fb4, (-n[0], 0, -n[2])); T.face('sheet', [(p[0], V1 + 0.7, p[1] - 0.16), (q[0], V1 + 0.7, q[1] - 0.16), (q[0], V1 + 0.7, q[1] + 0.2), (p[0], V1 + 0.7, p[1] + 0.2)], (0xe0789a, SKY)[i % 2], (0, 1, 0))
hold(0.2); B0, B1 = h + 0.02, y + H - 0.05; T.face('lamp', [(-W, V0 + 0.08, B0), (W, V0 + 0.08, B0), (W, V0 + 0.08, B0 + 1.5), (-W, V0 + 0.08, B0 + 1.5)], lambda u, v, q: mixed(0x3a3058, 0x7a4f8c, (q - B0) / 1.5), (0, 1, 0), True); T.face('lamp', [(-W, V0 + 0.08, B0 + 1.5), (W, V0 + 0.08, B0 + 1.5), (W, V0 + 0.08, B1), (-W, V0 + 0.08, B1)], lambda u, v, q: mixed(0xff9f7a, SKY, min(1, (q - B0 - 1.5) / (B1 - B0 - 1.5))), (0, 1, 0), True)
disc(T, 0.4, V0 + 0.1, B0 + 1.5, 1.55, lambda e: mixed(0xff6f9e, 0xffe09a, e), True, half=True, cuts=[(0.08, 0.13), (0.24, 0.28), (0.4, 0.43)])
F.face('lamp', [(-2.6, V0 + 0.11, B0), (3.4, V0 + 0.11, B0), (0.55, V0 + 0.11, B0 + 1.5), (0.25, V0 + 0.11, B0 + 1.5)], 0x2c2748, (0, 1, 0), True)
for a, b, g in ((0.0, 0.22, 1.0), (0.36, 0.52, 0.6), (0.64, 0.75, 0.33), (0.84, 0.9, 0.16)): m = lambda t: 0.4 * 1.0 + 0.0 * t; F.face('lamp', [(m(a) - 0.09 * g, V0 + 0.115, B0 + 1.5 * a), (m(a) + 0.09 * g, V0 + 0.115, B0 + 1.5 * a), (m(b) + 0.07 * g, V0 + 0.115, B0 + 1.5 * b), (m(b) - 0.07 * g, V0 + 0.115, B0 + 1.5 * b)], 0xfff0c8, (0, 1, 0), True)
for u, c in ((-3.6, 1.05), (-3.05, 0.7), (3.7, 1.15), (3.1, 0.65)): F.face('lamp', [(u - 0.33 * c, V0 + 0.112, B0 + 1.2), (u + 0.33 * c, V0 + 0.112, B0 + 1.2), (u + 0.05, V0 + 0.112, B0 + 1.2 + 2.0 * c), (u - 0.05, V0 + 0.112, B0 + 1.2 + 2.0 * c)], 0x33294f, (0, 1, 0), True)      # (dark trees at its edges)
hold(1.0); hold(0.5); T.face('sheet', [(-W, V0 - 0.02, B0), (W, V0 - 0.02, B0), (W, V0 - 0.02, B1), (-W, V0 - 0.02, B1)], 0x7a6aa8, (0, -1, 0)); hold(1.0); L.word(A.T(1.2, -1.6, 180), 0, -V0 + 0.04, h + 1.5, 'LAI BALTS CEĻŠ!', 0.72, CREAM_, font='slant')

def neonbike(T, u, v, y, l, a, b):
    """A chopper drawn in tube, l metres long."""
    P = lambda p, q: (u + (p - 0.5) * l, v, y + q * l); ring = lambda c, r: [P(c + r * math.cos(t), r + 0.0 + r * math.sin(t)) for t in (TAU * i / 14 for i in range(15))]
    L.tube(T, ring(0.17, 0.155), a, 0.024); L.tube(T, ring(0.86, 0.14), a, 0.024); L.tube(T, ring(0.17, 0.06)[::2], a, 0.018); L.tube(T, [P(0.86, 0.14), P(0.62, 0.46), P(0.6, 0.52), P(0.52, 0.52)], b, 0.024); L.tube(T, [P(0.17, 0.155), P(0.36, 0.13), P(0.52, 0.13), P(0.62, 0.42), P(0.42, 0.34), P(0.24, 0.3), P(0.36, 0.13)], b, 0.024)
    L.tube(T, [P(0.42, 0.34), P(0.47, 0.41), P(0.58, 0.42)], b, 0.024); L.tube(T, [P(0.02, 0.3), P(0.08, 0.34), P(0.2, 0.33), P(0.3, 0.27), P(0.42, 0.32)], a, 0.024); L.tube(T, [P(0.44, 0.17), P(0.2, 0.08), P(-0.02, 0.1)], b, 0.018); L.tube(T, [P(0.64, 0.43), P(0.68, 0.45), P(0.68, 0.39), P(0.64, 0.4)], AMBER, 0.02)
t = A.T(1.2, -1.6 + V1 + 0.72); neonbike(t, 0, 0.06, y + H + 1.02, 2.5, PINK, CYAN); L.halo(t, 0, 0.0, y + H + 1.6, 3.2, 1.8, PINK, 0.12, 14); hold(0.6); [T.bar('metal', (s, V1 + 0.62, y + H + 0.9), (s, V1 + 0.62, y + H + 2.0), 0.05, 0.05, 0x4a4b55, skip='az') for s in (-0.8, 0.75)]; hold(1.0)

for i in range(7):                                                  # (lamps in the roof, their light in the haze and on the deck)
    u = -3.6 + 1.2 * i; c = (PINK, AMBER, CYAN, VIOLET, CYAN, AMBER, PINK)[i]; g = y + H + 0.95 * math.sin(math.pi * (u + W + 0.7) / (2 * W + 1.4)) - 0.35; hold(0.6); F.lathe('metal', u, V1 - 0.2, [(0.11, g - 0.2), (0.13, g - 0.02), (0.07, g + 0.06)], 0x3a3b45, 7, cap=False); hold(0.15); F.lathe('lamp', u, V1 - 0.2, [(0.1, g - 0.17), (0.0, g - 0.16)], mixed(c, 0xffffff, 0.35), 7, cap=False); hold(1.0)
    col = [(((c >> s) & 255) / 255) ** 2.2 * 0.13 for s in (16, 8, 0)]; e = -0.55 * (u / 3.6) * 2.0; o = T.D((0, 1, 0)); Q = lambda a, v, q: (*T.P(a, v), q); v0, v1 = V1 - 0.2, V1 - 1.7
    for s in (-1, 1): L.raw('glow', [Q(u, v0, g - 0.2), Q(u + e, v1, h + 0.05), Q(u + e + s * 0.75, v1, h + 0.05), Q(u + s * 0.08, v0, g - 0.2)], [tuple(col), tuple(k * 0.35 for k in col), (0, 0, 0), (0, 0, 0)], out=o)

def drums(u, v):
    """A kit: a bass drum with a sun on its skin, two toms, a floor tom, a snare, three cymbals, its stool."""
    t = T.turn((u, v), 0); f = t.small(); q = lambda r, i, d, Y: (r * math.cos(TAU * i / 14), d, Y + r * math.sin(TAU * i / 14)); Y = h + 0.33; hold(0.45)
    for i in range(14): m = TAU * (i + 0.5) / 14; f.face('paint', [q(0.32, i, -0.2, Y), q(0.32, i + 1, -0.2, Y), q(0.32, i + 1, 0.24, Y), q(0.32, i, 0.24, Y)], 0xc8506a, (math.cos(m), 0, math.sin(m)))
    f.face('paint', [q(0.32, i, 0.24, Y) for i in range(14)], CREAM_, (0, 1, 0)); f.face('paint', [q(0.32, i, -0.2, Y) for i in range(14)], CREAM_, (0, -1, 0)); f.face('paint', [q(0.17, i, 0.246, Y) for i in range(14)], 0xf0a83c, (0, 1, 0))
    for a, b, r, y0, y1 in ((-0.2, 0.0, 0.15, 0.68, 0.88), (0.2, 0.0, 0.16, 0.68, 0.88), (0.62, -0.35, 0.2, 0.12, 0.62), (-0.55, -0.35, 0.17, 0.5, 0.64)): f.lathe('paint', a, b, [(r, h + y0), (r, h + y1)], 0xc8506a, 12, cap=False); f.lathe('paint', a, b, [(r, h + y1), (0, h + y1 + 0.004)], CREAM_, 12, cap=False)
    for a, b, r, H_ in ((-0.8, -0.05, 0.24, 1.18), (0.78, 0.0, 0.26, 1.26), (-0.95, -0.5, 0.18, 0.92)): f.bar('metal', (a, b, h), (a, b, h + H_), 0.025, 0.025, CHROME, skip='az'); f.lathe('metal', a, b, [(r, h + H_), (0.05, h + H_ + 0.03), (0, h + H_ + 0.05)], 0xd9b04a, 14, cap=False); f.lathe('metal', a, b, [(0.05, h + H_ - 0.004), (r, h + H_ - 0.004)], 0xc29a3c, 14, cap=False)
    f.lathe('paint', 0.1, -0.75, [(0.16, h + 0.5), (0.17, h + 0.56), (0, h + 0.58)], DARK, 10); f.bar('metal', (0.1, -0.75, h), (0.1, -0.75, h + 0.5), 0.05, 0.05, 0x55565e, skip='az'); hold(1.0)
drums(0.2, -1.0)
def guitar(u, v, deg, col):
    """An electric guitar leaning on its stand."""
    t = T.turn((u, v), deg).small(); hold(0.4); P = lambda a, b, d=0.0: (a, d - 0.2 * b, h + 0.12 + b); S = [(-0.13, 0.0), (0.13, 0.0), (0.17, 0.12), (0.1, 0.22), (0.15, 0.34), (0.06, 0.36), (0.0, 0.3), (-0.06, 0.38), (-0.16, 0.34), (-0.1, 0.22), (-0.17, 0.12)]
    for d, o in ((0.03, 1), (-0.02, -1)): t.face('paint', [P(0, 0.17, d), P(-0.13, 0.0, d), P(0.13, 0.0, d), P(0.17, 0.12, d), P(0.1, 0.22, d)], col, (0, o, 0.2)); t.face('paint', [P(0, 0.17, d), P(0.1, 0.22, d), P(0.15, 0.34, d), P(0.06, 0.36, d), P(0, 0.3, d)], col, (0, o, 0.2)); t.face('paint', [P(0, 0.17, d), P(0, 0.3, d), P(-0.06, 0.38, d), P(-0.16, 0.34, d), P(-0.1, 0.22, d)], col, (0, o, 0.2)); t.face('paint', [P(0, 0.17, d), P(-0.1, 0.22, d), P(-0.17, 0.12, d), P(-0.13, 0.0, d)], col, (0, o, 0.2))
    for a, b in zip(S, S[1:] + S[:1]): t.face('paint', [P(*a, -0.02), P(*b, -0.02), P(*b, 0.03), P(*a, 0.03)], dim(col, 0.85), (b[1] - a[1], 0, a[0] - b[0]))
    t.bar('wood', P(0, 0.25, 0.045), P(0, 0.95, 0.045), 0.05, 0.03, 0x8a5a44); t.box('paint', -0.045, 0.045, -0.2 * 1.0 + 0.02, -0.2 * 1.0 + 0.06, h + 1.06, h + 1.24, col); t.bar('metal', (0, 0.12, h), (0, -0.12, h + 0.55), 0.02, 0.02, 0x3a3b45, skip='az'); [t.bar('metal', (0, 0.0, h + 0.2), (s * 0.2, 0.14, h), 0.02, 0.02, 0x3a3b45, skip='az') for s in (-1, 1)]; hold(1.0)
for u, v, d, c in ((-2.4, -0.5, 24, 0xd98a3c), (-1.75, -0.7, 10, 0x5fb0ac), (2.5, -0.6, -20, 0xe9e2d2)): guitar(u, v, d, c)
for u, v, c in ((-2.9, -1.35, 0x4a3f48), (-1.95, -1.4, 0x5a4a3c), (2.75, -1.4, 0x4a3f48)):               # (amplifiers)
    hold(0.5); F.box('paint', u - 0.36, u + 0.36, v - 0.16, v + 0.16, h, h + 0.72, c, 'b'); F.face('paint', [(u - 0.31, v + 0.165, h + 0.05), (u + 0.31, v + 0.165, h + 0.05), (u + 0.31, v + 0.165, h + 0.52), (u - 0.31, v + 0.165, h + 0.52)], 0xc9b48f, (0, 1, 0)); F.face('lamp', [(u + 0.2, v + 0.168, h + 0.6), (u + 0.25, v + 0.168, h + 0.6), (u + 0.25, v + 0.168, h + 0.65), (u + 0.2, v + 0.168, h + 0.65)], 0xff5a4a, (0, 1, 0), True); hold(1.0)
for u in (-1.4, 0.3, 1.9):                                          # (microphones; a floor monitor before each)
    hold(0.5); F.lathe('metal', u, 1.25, [(0.16, h), (0.02, h + 0.04), (0.012, h + 1.1)], 0x3a3b45, 8, cap=False); F.bar('metal', (u, 1.25, h + 1.1), (u, 1.5, h + 1.42), 0.022, 0.022, 0x3a3b45, skip='az'); F.lathe('metal', u, 1.53, [(0.02, h + 1.4), (0.032, h + 1.47), (0.0, h + 1.5)], 0x9aa1a8, 6); F.face('paint', [(u - 0.26, 1.95, h), (u + 0.26, 1.95, h), (u + 0.26, 1.72, h + 0.3), (u - 0.26, 1.72, h + 0.3)], DARK, (0, 1, 0.6)); F.face('paint', [(u - 0.26, 1.72, h + 0.3), (u + 0.26, 1.72, h + 0.3), (u + 0.26, 1.6, h), (u - 0.26, 1.6, h)], 0x4a4b55, (0, -1, 0.3)); hold(1.0)
hold(0.4); F.box('paint', 2.9, 3.95, -0.25, 0.1, h + 0.82, h + 0.92, 0xb5333a, ''); F.box('paint', 2.96, 3.89, -0.08, 0.09, h + 0.92, h + 0.935, 0xfaf6ee, 'b'); [F.box('paint', 2.99 + 0.0785 * i, 3.02 + 0.0785 * i, -0.08, 0.02, h + 0.935, h + 0.945, DARK, 'b') for i in range(12) if i % 7 not in (2, 6)]; [F.bar('metal', (3.0 if s < 0 else 3.85, -0.3 * s, h), (3.85 if s < 0 else 3.0, 0.2 * s - 0.05, h + 0.82), 0.03, 0.03, 0x3a3b45, skip='az') for s in (-1, 1)]; hold(1.0)
for s in (-1, 1): L.speakers(*L.xz(T, s * 5.6, 2.0), D - 8 * s, 4)
t = A.T(1.2 - W - 0.95, -2.6, -90)                                  # (steps up its side)
for i in range(4): hold(0.6); t.box('wood', -0.5, 0.5, -0.35 + 0.28 * (3 - i) - 0.0, 0.0 + 0.28 * (3 - i) + 0.0, y + 0.95 * i / 4, y + 0.95 * (i + 1) / 4, 0x8a7a86); hold(1.0)
for u, c, k in ((-2.4, PINK, 0.2), (1.2, AMBER, 0.22), (4.8, CYAN, 0.16)): L.pool(*A.w(u, 2.6), 3.6, c, k, oval=1.2, deg=D)
L.neon(T, 0, V1 + 0.02, lo + 0.34, 'KRASTMALAS KONCERTS', 0.42, 0xfff0dc, 'slim', halo=0.08, solid=0x2e2550)

# ---- the grill: a long trough of coals with skewers under a canopy, a counter, a chimney; a kvass barrel on wheels; tables
A.dd('gazebo', 17.6, 12.4, 90, 3.4, 0xe58a6a, 0xf6e2c4); T = A.T(17.6, 12.4, 90); F = T.small(); y = L.gy(T); L.word(F, 0, 1.73, y + 2.2, 'ŠAŠLIKI', 0.2, 0x5a2f2c)          # (looks to the open place before the stage)
table(L, T, 0, 1.2, y, 3.0, 0.55, 0.95, 0xf6e2c4); hold(0.6); T.box('metal', -1.35, 1.0, -0.35, 0.15, y + 0.62, y + 0.85, 0x3a3b45, 't'); [F.bar('metal', (a, b, y), (a, b, y + 0.62), 0.045, 0.045, 0x3a3b45, skip='az') for a in (-1.28, 0.93) for b in (-0.3, 0.1)]; hold(0.15); T.face('lamp', [(-1.33, -0.33, y + 0.8), (0.98, -0.33, y + 0.8), (0.98, 0.13, y + 0.8), (-1.33, 0.13, y + 0.8)], lambda u, v, q: mixed(0xff6a2c, 0xffb84a, 0.5 + 0.5 * math.sin(u * 9 + v * 14)), (0, 0, 1), True); hold(0.5)
for i in range(14): a = -1.22 + 0.165 * i; F.bar('metal', (a, -0.48, y + 0.9), (a, 0.3, y + 0.9), 0.012, 0.012, CHROME, skip='az'); [F.box('paint', a - 0.032, a + 0.032, -0.32 + j * 0.085, -0.26 + j * 0.085, y + 0.875, y + 0.94, (0xa9583c, 0xb8683f, 0xd98a4a, 0x9a4c38, 0xf0c063)[(i + j * 2) % 5], 'b') for j in range(5)]
hold(0.6); T.tube('metal', [(1.35, -0.7, y), (1.35, -0.7, y + 3.3)], 0.09, 0x5b5e67, 7); T.box('metal', 1.05, 1.62, -1.0, -0.4, y, y + 0.9, 0x4a4b55, 'b'); hold(0.4); F.lathe('paint', -1.1, 1.2, [(0.12, y + 0.95), (0.15, y + 1.03)], 0xc8506a, 9); F.lathe('paint', -0.75, 1.15, [(0.05, y + 0.95), (0.05, y + 1.12), (0.02, y + 1.18)], 0xc8302a, 7); F.lathe('paint', -0.6, 1.15, [(0.05, y + 0.95), (0.05, y + 1.12), (0.02, y + 1.18)], 0xe8b83c, 7)
for i in range(5): F.lathe('paint', 0.1 + i * 0.26, 1.2, [(0.11, y + 0.95), (0.12, y + 0.97)], WHITE, 9); [F.box('paint', 0.03 + i * 0.26 + 0.05 * j, 0.07 + i * 0.26 + 0.05 * j, 1.13, 1.27, y + 0.97, y + 1.01, 0xa9583c, 'b') for j in range(3)]
hold(1.0); L.solid(T, -1.6, 1.65, -1.0, 1.5, y + LOW); L.pool(*L.xz(T, 0, 0.2), 2.4, 0xff8a3c, 0.26); L.halo(T, -0.15, 0.18, y + 1.0, 2.6, 0.9, 0xff8a3c, 0.12)
A.dd('aframe', 14.2, 14.6, 105, [('ŠAŠLIKS', 0.13, 0xffc4a8), ('KĀPOSTI', 0.12, WHITE), ('RUPJMAIZE', 0.1, 0xfff0b8)])
def barrelcart(u, v, deg, word):
    """A barrel on two wheels as they stood on every corner in summer: yellow, a tap, a stool, a towing eye."""
    T = A.T(u, v, deg); F = T.small(); y = L.gy(T); r, l, Y = 0.62, 1.15, y + 1.2; n = 14; q = lambda a, i, e: (a, e * math.cos(TAU * i / n), Y + e * math.sin(TAU * i / n)); hold(0.45)
    for a0, r0, a1, r1 in ((-l, r * 0.82, -l + 0.12, r), (-l + 0.12, r, l - 0.12, r), (l - 0.12, r, l, r * 0.82)):
        for i in range(n): m = TAU * (i + 0.5) / n; T.face('paint', [q(a0, i, r0), q(a0, i + 1, r0), q(a1, i + 1, r1), q(a1, i, r1)], 0xf0bf4a, (0, math.cos(m), math.sin(m)))
    for s in (-1, 1): T.face('paint', [q(s * l, i, r * 0.82) for i in range(n)], 0xe3ae3c, (s, 0, 0)); [F.tube('metal', [q(s * 0.6, i, r + 0.01) for i in range(n + 1)], 0.02, CREAM_, 3)]; L.wheel(F, -0.1, s * 0.7, y + 0.36, 0.34, 0.17, 0xf4efe6, 6)
    T.box('metal', -l, l, -0.5, 0.5, y + 0.48, y + 0.58, 0x8a5a44, ''); T.bar('metal', (l, 0, y + 0.53), (l + 0.9, 0, y + 0.5), 0.07, 0.07, 0x8a5a44); F.bar('metal', (l + 0.75, 0, y), (l + 0.75, 0, y + 0.5), 0.05, 0.05, 0x55565e, skip='az'); F.lathe('metal', 0, 0, [(0.2, Y + r - 0.02), (0.2, Y + r + 0.08), (0, Y + r + 0.1)], CHROME, 10); hold(1.0)
    L.word(F, 0, r + 0.02, Y - 0.17, word, 0.36, 0x7a3f2c, font='diner', keep=0.35); L.word(A.T(u, v, deg + 180).small(), 0, r + 0.02, Y - 0.17, word, 0.36, 0x7a3f2c, font='diner', keep=0.35); hold(0.5); F.box('metal', -l - 0.12, -l, -0.1, 0.1, y + 0.72, y + 0.8, CHROME); hold(1.0); table(L, T, -1.75, 0.1, y, 0.8, 0.6, 0.8, CREAM_); hold(0.3); [F.lathe('glass', -2.0 + 0.13 * i, 0.12, [(0.045, y + 0.8), (0.05, y + 0.95)], 0xb8743c, 7) for i in range(5)]; hold(1.0); L.solid(T, -2.1, 1.3, -0.7, 0.7, y + LOW)
barrelcart(12.6, 15.6, 168, 'KVASS')
for u, v, d in ((-6.6, 4.4, 14), (9.6, 4.0, -10), (13.4, 5.2, 70)): A.dd('picnic', u, v, d)
for u, v, c in ((-5.2, 6.0, ROSE), (11.4, 6.4, TEAL)): A.do('parasol', u, v, c)
A.do('rubbish', 15.6, 7.4); A.do('rubbish', -8.8, 7.2); L.barrel(*A.w(-9.6, 4.6)); L.barrel(*A.w(8.0, 6.6))

# ---- the prize on its plinth, patches on a board, a workbench, flags and lights
T = A.T(-9.6, 12.6, 0); lo, y = L.foot(T, -1.3, 1.3, -1.3, 1.3); r, h2 = 1.45, y + 0.3; hold(0.45); T.lathe('paint', 0, 0, [(r, lo - 0.1), (r, h2 - 0.06), (r - 0.05, h2)], 0x3f3a52, 18, cap=False); T.lathe('paint', 0, 0, [(r - 0.05, h2), (0, h2 + 0.005)], 0xf4c4cf, 18, cap=False); hold(1.0); L.tube(T, [(1.02 * r * math.cos(TAU * i / 18), 1.02 * r * math.sin(TAU * i / 18), y + 0.16) for i in range(19)], ROSE, 0.025, 3); L.pool(*A.w(-9.6, 12.6), 2.6, ROSE, 0.24)
g0 = M.ground; M_y = h2 - g0(*A.w(-9.6, 12.6)); x, z = A.w(-9.4, 12.6)
bike(L, x, z, D + 34, 0xc8506a, 'cruiser', -0.12, y=h2, lamp=True); L.solid(T, -1.3, 1.3, -1.3, 1.3, y + LOW); easel(L, *A.w(-11.6, 14.6), D + 24, [('LOTERIJAS', 0.12, WHITE), ('BALVA', 0.18, 0xffc4d4), ('2 EIRO', 0.12, 0xfff0b8)], 0.85, 0.95)
t = A.T(-13.0, 4.6, 30); f = t.small(); y = L.gy(t); hold(0.6); t.box('boards', -1.1, 1.1, -0.04, 0.04, y + 0.7, y + 2.1, 0xf2e2cc, ''); [t.box('wood', s * 1.0 - 0.04, s * 1.0 + 0.04, -0.06, 0.02, y, y + 2.15, 0x8a6a54, 'b') for s in (-1, 1)]; hold(0.35)
for i in range(18):                                                 # (embroidered patches: wheels, wings, suns, nobody's sign)
    a, b = -0.85 + 0.34 * (i % 6), y + 0.92 + 0.34 * (i // 6); c = (0xe8506a, 0x4f86c6, 0xf0c63e, 0x5fb0ac, 0x8f7fc0, 0xe88a3c)[(i * 5 + i // 6) % 6]; n = (8, 4, 3, 6)[i % 4]; w = 0.13; f.face('paint', [(a + w * math.cos(TAU * j / n + 0.5), 0.045, b + w * math.sin(TAU * j / n + 0.5)) for j in range(n)], c, (0, 1, 0)); f.face('paint', [(a + w * 0.55 * math.cos(TAU * j / n + 0.5), 0.049, b + w * 0.55 * math.sin(TAU * j / n + 0.5)) for j in range(n)], CREAM_, (0, 1, 0))
hold(1.0); L.word(f, 0, 0.045, y + 1.84, 'UZŠUVES', 0.17, 0x6a2f4c); L.solid(t, -1.1, 1.1, -0.1, 0.1, y + 2)
FL = ((0xe8506a, CREAM_, 0xf0b05a), (0x5fb0ac, CREAM_, 0xf0a83c), (0x8f7fc0, ROSE, CREAM_), (0xf0c63e, 0x3f4a6a, CREAM_))
for i, u in enumerate((-46.0, -34.5, -23.0, 24.0, 35.0, 46.0, 57.0)): A.do('flags', u, EDGE(u) - 0.55, 6.6, FL[i % 4], math.radians(D) + 1.0 + 0.12 * noise(i), 0.85, 2.7)
L.lights([(*A.w(-8.2, 7.9), 4.0), (*A.w(-3.4, 1.4), 4.9), (*A.w(5.8, 1.4), 4.9), (*A.w(11.0, 7.9), 4.0)], posts=(0, 3), step=0.7, glow=0.045)
L.bunting([A.w(-8.2, 8.0), A.w(11.0, 8.0)], 4.05, (ROSE, CREAM_, TEAL, 0xf0c063), sag=0.75, posts=False, step=0.55)

# ---- three cars that came along, marks of somebody's joy before the stage
A.car(60.5, 11.9, 0 + 4, 'belair #7fc4c0'); A.car(63.6, 11.8, 2, 'mustang #2f3a5c'); A.car(21.6, 12.0, 184, 'hiace #e9dfc8')
L.donut(*A.w(0.6, 13.0), 1.9, 1.5, 0.4, track=0.0, dark=0.5, drift=0.25); L.skid([A.w(-4 - 0.9 * i, 14.6 + 0.35 * math.sin(i * 0.8)) for i in range(16)], 0.16, 0.5)
L.done()
