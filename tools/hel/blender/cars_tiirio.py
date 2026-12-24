"""Tiiriö, the service station by the motorway where hobby cars of every kind meet on Thursday evenings, to kick tyres and drink coffee. What anybody who has
stopped there knows is built on the air photo's places: the round roof on its slim posts before the entrance, the covered walk out through the parked cars under
its row of goalposts, the sign that is seen from the motorway. Under the round roof there is coffee, a sausage kiosk, a notice board with the evening's plan and
some tables; along the walk the cars stand in two rows, and one still on its trailer behind a van. No chain's name, no firm's.
    <Blender python> tools/hel/blender/cars_tiirio.py"""
import math

from carlife import AMBER, CYAN, LIME, Life, PINK, VIOLET, WARM
from hel import dim, mixed
from parts import hold

L = Life('cars_tiirio', (14.0, -1152.0), 'hml')
W = L.T(-3.3, -1146.1, -133.2); WF = W.small(); at = lambda u, v: L.xz(W, u, v); OUT = -133.2; G = L.gy(W, 0, 3) + 0.02          # (the wall with the entrance: u along it to the north-west, v out from it)
CHROME, POST, ROSE, MINT, BUTTER, PLUM = 0xd6d8dc, 0x4a5568, 0xf0a8ba, 0xa9dccf, 0xf6dc9c, 0x3d3857


def by(T, f):
    """A colour worked out from a place in the frame T: f(u, v, y)."""
    return lambda a, b, y: f((a - T.o[0]) * T.c + (b - T.o[1]) * T.s, (b - T.o[1]) * T.c - (a - T.o[0]) * T.s, y)


def mug(T, u, v, y, s, col=AMBER, steam=PINK, r=0.03):
    """A cup of coffee in tube, s metres wide, its steam over it."""
    P = lambda q: [(u + a * s, v, y + b * s) for a, b in q]
    L.tube(T, P([(-0.4, 0.72), (-0.36, 0.34), (-0.22, 0.14), (0.22, 0.14), (0.36, 0.34), (0.4, 0.72), (-0.4, 0.72)]), col, r); L.tube(T, P([(0.4, 0.64), (0.56, 0.6), (0.58, 0.42), (0.36, 0.34)]), col, r); L.tube(T, P([(-0.52, 0.06), (-0.3, 0.0), (0.3, 0.0), (0.52, 0.06)]), col, r)
    for a in (-0.2, 0.0, 0.2): L.tube(T, P([(a + 0.05 * math.sin(i * 1.5 + a * 9), 0.86 + 0.09 * i) for i in range(6)]), steam, r * 0.8)


# ---- the round roof: a thin disc that leans up towards the cars, ribs under it, slim posts, a tube of light round its edge
CV, R, N = -2.3, 10.5, 44; pl = lambda v: 0.35 + 0.085 * (v - CV); rim = lambda i, r, d=0.0: (r * math.sin(2 * math.pi * i / N), CV + r * math.cos(2 * math.pi * i / N), pl(CV + r * math.cos(2 * math.pi * i / N)) + d); hold(0.7)
for i in range(N):
    m = 2 * math.pi * (i + 0.5) / N; o = (math.sin(m), math.cos(m), 0)
    W.face('metal', [rim(i, R, 0.3), rim(i + 1, R, 0.3), rim(i, 0, 0.62)], 0x9a97a2, (0, 0, 1)); W.face('metal', [rim(i, R), rim(i + 1, R), rim(i + 1, R, 0.3), rim(i, R, 0.3)], 0xf1ece2, o); hold(0.3); soffit = by(W, lambda u, v, q: mixed(0xffd2a0, 0x9a7480, min(1, math.hypot(u, v - CV) / R) ** 1.2)); W.face('lamp', [rim(i, R), rim(i + 1, R), rim(i + 1, 5.6, -0.42), rim(i, 5.6, -0.42)], soffit, (0, 0, -1), True); W.face('lamp', [rim(i, 5.6, -0.42), rim(i + 1, 5.6, -0.42), rim(i + 1, 1.2, -0.8), rim(i, 1.2, -0.8)], soffit, (0, 0, -1), True); W.face('lamp', [rim(i, 1.2, -0.8), rim(i + 1, 1.2, -0.8), rim(i, 0, -0.8)], 0xffe0b4, (0, 0, -1), True); hold(0.7)          # (its underside washed with light from the middle)
for i in range(0, N, 2): a, b = rim(i, R - 0.15, -0.06), rim(i, 1.6, -0.82); WF.bar('metal', a, b, 0.09, 0.16, 0xb9b2ae)
hold(1.0); L.tube(W, [rim(i, R + 0.06, 0.15) for i in range(N + 1)], PINK, 0.045)
for i in range(6):
    t = math.radians(-62 + 24.8 * i); u, v = 8.3 * math.sin(t), CV + 8.3 * math.cos(t); y = L.gy(W, u, v); hold(0.6); W.lathe('metal', u, v, [(0.19, y - 0.2), (0.15, y + 0.1), (0.15, pl(v) - 0.12)], POST, 10, cap=False); hold(1.0); L.post(W, u, v, 0.2, 8)
for i in range(9):
    t = math.radians(-64 + 16 * i); r = 9.4 if i % 2 else 6.0; u, v = r * math.sin(t), CV + r * math.cos(t)
    if v > 0.5: hold(0.15); e = pl(v) - 0.08 - 0.7 * (R - r) / 8.3; WF.box('lamp', u - 0.17, u + 0.17, v - 0.17, v + 0.17, e - 0.05, e, 0xfff0d0, 't', True); hold(1.0)
hold(0.75)                                                           # (pavers under it, a round of them, and their kerb)
for i in range(18):
    for r0, r1 in ((0.0, 3.6), (3.6, 7.0), (7.0, 10.2)):
        q = [(r * math.sin(a), max(0.02, CV + 2.3 + r * math.cos(a) * 0.86)) for r, a in ((r0, math.pi * (i / 18 - 0.5)), (r1, math.pi * (i / 18 - 0.5)), (r1, math.pi * ((i + 1) / 18 - 0.5)), (r0, math.pi * ((i + 1) / 18 - 0.5)))]; q = q if r0 else q[1:] + [(0, 0.02)]; W.face('pavers', [(*p, L.gy(W, *p) + 0.03) for p in q], dim(0xd9a79c, 0.96 + 0.05 * (i % 2)), (0, 0, 1))
hold(1.0); L.pool(*at(0, 4.2), 9.0, 0xffdcae, 0.24, 24); L.pool(*at(0, 3.0), 4.5, WARM, 0.18, 18)

# ---- its name on top, on a frame, and the cup of coffee that says the rest
y, h = pl(6.0) + 0.32, 2.2; T = W.turn((0.9, 6.0), 0); F = T.small(); L.neon(T, 0, 0.1, y + 1.5, 'TIIRIÖ', h, LIME, 'slant', r=0.05, halo=0.1, solid=0x3f7a62)
for e in (1.75, 3.35): T.bar('metal', (-4.6, 0, y + e), (4.6, 0, y + e), 0.08, 0.08, POST)
for u in (-4.4, -1.5, 1.5, 4.4): T.box('metal', u - 0.05, u + 0.05, -0.05, 0.05, y - 0.1, y + 3.6, POST, 'b'); F.bar('metal', (u, -2.2, y - 0.16), (u, 0, y + 3.0), 0.06, 0.06, POST)
mug(T, -6.1, 0.1, y + 1.35, 2.0, AMBER, PINK, 0.045); T.bar('metal', (-6.1, 0, y - 0.3), (-6.1, 0, y + 1.38), 0.08, 0.08, POST); T.bar('metal', (-6.1, 0, y + 0.9), (-4.4, 0, y + 0.9), 0.06, 0.06, POST)

# ---- the entrance: a lit front of glass, its doors, the word over them
top = -4.55; X = [-7.0 + 1.0 * i for i in range(15)]; hold(0.3); inside = by(W, lambda u, v, e: mixed(0xffe6b8, 0xdd9a62, min(1, max(0, (G + 2.7 - e) / 2.6)) * (0.6 + 0.3 * math.sin(u * 2.3))))
for i, (a, b) in enumerate(zip(X, X[1:])): W.face('lamp', [(a, 0.1, G + 0.12), (b, 0.1, G + 0.12), (b, 0.1, top), (a, 0.1, top)], inside, (0, 1, 0), True)
hold(0.7); W.box('metal', -7.3, 7.3, 0.0, 0.34, top, top + 0.85, 0x5b6478, ''); W.box('metal', -7.15, 7.15, 0.0, 0.16, G - 0.3, G + 0.14, 0x5b6478, '')
for i, a in enumerate(X): WF.box('metal', a - 0.035, a + 0.035, 0.08, 0.2, G + 0.1, top, POST, 'bt')
for e in (G + 2.35,): W.box('metal', -7.0, 7.0, 0.09, 0.17, e - 0.05, e + 0.05, POST, 'we')
W.box('metal', -1.5, 1.5, 0.1, 0.75, G + 2.4, G + 2.62, POST, ''); [W.box('metal', *sorted((s * 1.5, s * 1.62)), 0.1, 0.75, G - 0.1, G + 2.62, POST, 'b') for s in (-1, 1)]; [WF.box('metal', a - 0.05, a + 0.05, 0.1, 0.24, G + 0.05, G + 2.4, POST, 'bt') for a in (-0.06, 0.06)]; hold(1.0); L.neon(W, 0, 0.34, top + 0.2, 'TERVETULOA', 0.5, AMBER, halo=0.08)
for u, c, d in ((-5.5, ROSE, 0.86), (4.5, MINT, 0.9), (5.5, BUTTER, 0.84)): hold(0.5); WF.box('paint', u - 0.34, u + 0.34, 0.12, 0.13, G + 1.0, G + 2.0, c, 'b'); WF.box('paint', u - 0.22, u + 0.22, 0.13, 0.135, G + 1.35, G + 1.8, dim(c, d - 0.25), 'b'); hold(1.0)          # (bills in the window)

# ---- coffee to one side of it, sausage to the other
L.kiosk(*at(-10.6, 2.3), OUT, 'KAHVI', 0xf3e2c8, 0x6f8f9a, neon=CYAN, sausage=False, menu=('KAHVI', 'MUNKKI', 'PULLA')); L.kiosk(*at(11.0, 2.3), OUT, 'GRILLI', 0xf0cfc4, 0xb95c5c, neon=PINK, menu=('MAKKARA', 'PORILAINEN', 'PERUNAT'))


def cafe(u, v, deg, seats, col, shade=None):
    """A round table with cups left on it, chairs pushed back from it, a parasol over some."""
    x, z = at(u, v); T = L.T(x, z, deg); F = T.small(); y = L.gy(T) + 0.03; hold(0.6); T.lathe('metal', 0, 0, [(0.24, y), (0.24, y + 0.03), (0.035, y + 0.06), (0.035, y + 0.7), (0.42, y + 0.71), (0.42, y + 0.745), (0.0, y + 0.746)], 0xefe6d8, 14); hold(0.5)
    for i, (a, b) in enumerate(((0.2, 0.1), (-0.18, 0.16), (0.02, -0.24))[:len(seats)]): F.lathe('milk', a, b, [(0.075, y + 0.747), (0.08, y + 0.757), (0.03, y + 0.76), (0.034, y + 0.765), (0.043, y + 0.83)], 0xfaf5ea, 8, cap=False); F.lathe('paint', a, b, [(0.04, y + 0.815), (0.0, y + 0.816)], 0x5a3a2c, 8, cap=False)
    hold(1.0); L.post(T, 0, 0, 0.3, 0.8); [L.chair(*L.xz(T, 0.95 * math.sin(a), 0.95 * math.cos(a)), deg + 180 - math.degrees(a) + 8 * (i - 1), dim(col, 1 - 0.08 * i)) for i, a in enumerate(seats)]
    if shade: L.parasol(x, z, shade, r=1.5, h=2.35)


cafe(-4.9, 3.2, 20, (0.4, 2.4, 4.3), 0x5fb8b0); cafe(-3.0, 6.3, 80, (0.0, 2.9), 0xd98a9c); cafe(4.6, 3.5, 140, (0.6, 2.2, 3.9), 0xd9a24a); cafe(3.2, 7.0, 210, (1.0, 3.6), 0x7f9fd0); cafe(-13.8, 4.2, 40, (0.5, 3.3), 0xd98a9c, 0xe58f9e); cafe(14.8, 4.4, 0, (0.2, 2.7), 0x5fb8b0, 0x7fc4bb)
L.boombox(*at(-3.05, 6.2), OUT + 20, y=L.gy(W, -3.0, 6.3) + 0.78); L.rubbish(*at(8.0, 6.4)); L.rubbish(*at(-8.0, 6.2), 0x7f7a9a); L.aframe(*at(-7.4, 8.0), OUT + 14, [('KAHVI', 0.13, 0xf6ecd8), ('+ MUNKKI', 0.1, 0xffd27a), ('TO 17-20', 0.1, 0xf2a9b8)], PLUM, 1.1)

# ---- the notice board, with the evening's plan
x, z = at(6.9, 8.4); T = L.T(x, z, OUT + 18); F = T.small(); y = L.gy(T); hold(0.6)
for s in (-1.25, 1.25): T.box('wood', s - 0.05, s + 0.05, -0.05, 0.05, y - 0.2, y + 2.35, 0x7a5a48, 'b'); L.post(T, s, 0, 0.12, 2.3)
T.box('wood', -1.2, 1.2, -0.04, 0.03, y + 0.75, y + 2.15, 0xc79f74, ''); [T.face('metal', [(-1.45, s * 0.36, y + 2.3), (1.45, s * 0.36, y + 2.3), (1.45, 0, y + 2.5), (-1.45, 0, y + 2.5)], 0x5f86a8, (0, s * 0.4, 1)) for s in (-1, 1)]; hold(0.5); F.box('paint', -1.1, 1.1, 0.03, 0.04, y + 1.72, y + 2.08, PLUM, 'n'); hold(1.0); L.word(F, 0, 0.045, y + 1.81, 'TORSTAI-MIITTI', 0.19, 0xffd27a, keep=0.4)
for i, (a, b, w, e, c) in enumerate(((-0.72, 0.86, 0.5, 0.74, 0xf8f2e4), (0.62, 1.24, 0.44, 0.4, ROSE), (0.98, 0.84, 0.28, 0.34, MINT), (0.45, 0.84, 0.4, 0.32, BUTTER), (-0.12, 0.92, 0.5, 0.68, 0xf4e9d2))):
    hold(0.5); k = 0.02 * (i % 3 - 1); F.face('paint', [(a - w / 2, 0.034, y + b - k), (a + w / 2, 0.034, y + b + k), (a + w / 2, 0.036, y + b + e + k), (a - w / 2, 0.036, y + b + e - k)], c, (0, 1, 0)); [F.box('paint', a - w * 0.38, a - w * 0.38 + w * (0.76, 0.6, 0.7, 0.4)[(j + i) % 4], 0.037, 0.039, y + b + e * (0.2 + 0.14 * j), y + b + e * (0.2 + 0.14 * j) + 0.016, 0x8a8580, 'b') for j in range(3 if e < 0.5 else 4)]
for t, e in (('POTKITAAN', 1.5), ('RENKAITA', 1.42)): L.word(F, -0.72, 0.039, y + e, t, 0.055, 0x7a3a4a, keep=0.4)
L.word(F, -0.12, 0.039, y + 1.5, 'KAHVIA!', 0.075, 0x3f6f8f, keep=0.4); L.pool(x + 0.6, z - 0.6, 2.2, WARM, 0.22); hold(0.2); F.box('lamp', -1.0, 1.0, 0.1, 0.15, y + 2.2, y + 2.24, 0xffeec8, 't', True); hold(1.0)

# ---- the covered walk out through the lot: a ribbed roof hung under eight goalposts, lamps under it, bulbs along its edges
A, B = (9.8, -1162.2), (42.2, -1188.8); LEN = math.hypot(B[0] - A[0], B[1] - A[1]); K = L.T(*A, math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))); KF = K.small(); along = lambda u, v: L.xz(K, u, v); ky = lambda u: L.gy(K, u); D = math.degrees(K.a); hold(0.65); n = 14
for i in range(n):                                                   # (the walk's setts and its roof follow the ground)
    a, b = LEN * i / n, LEN * (i + 1) / n; K.face('pavers', [(a, -1.05, ky(a) + 0.03), (b, -1.05, ky(b) + 0.03), (b, 1.05, ky(b) + 0.03), (a, 1.05, ky(a) + 0.03)], dim(0xc9b3ae, 0.97 + 0.05 * (i % 2)), (0, 0, 1)); p, q = ky(a) + 3.05, ky(b) + 3.05
    K.face('metal', [(a, -1.2, p + 0.14), (b, -1.2, q + 0.14), (b, 1.2, q + 0.24), (a, 1.2, p + 0.24)], 0x9aa3b0, (0, 0, 1)); K.face('panels', [(a, -1.2, p), (b, -1.2, q), (b, 1.2, q + 0.1), (a, 1.2, p + 0.1)], 0xe8e2da, (0, 0, -1)); [K.face('metal', [(a, s * 1.2, p + 0.05 * (s + 1)), (b, s * 1.2, q + 0.05 * (s + 1)), (b, s * 1.2, q + 0.14 + 0.05 * (s + 1)), (a, s * 1.2, p + 0.14 + 0.05 * (s + 1))], POST, (0, s, 0)) for s in (-1, 1)]
for u, o in ((0, -1), (LEN, 1)): K.face('metal', [(u, -1.2, ky(u) + 3.05), (u, 1.2, ky(u) + 3.15), (u, 1.2, ky(u) + 3.29), (u, -1.2, ky(u) + 3.19)], POST, (o, 0, 0))
for i in range(8):
    u = 0.6 + (LEN - 1.2) * i / 7; y = ky(u); hold(0.6)
    for s in (-1, 1): K.box('metal', u - 0.07, u + 0.07, s * 1.42 - 0.07, s * 1.42 + 0.07, y - 0.2, y + 4.7, POST, 'bt'); L.post(K, u, s * 1.42, 0.14, 4.5); KF.bar('metal', (u, s * 0.9, y + 3.2), (u, s * 0.9, y + 4.62), 0.03, 0.03, POST, 'az')
    K.box('metal', u - 0.08, u + 0.08, -1.5, 1.5, y + 4.6, y + 4.76, POST, ''); hold(0.2)
    if i < 7: m = u + (LEN - 1.2) / 14; KF.box('lamp', m - 0.6, m + 0.6, -0.06, 0.06, ky(m) + 3.03, ky(m) + 3.09, 0xfff0d0, 't', True); L.pool(*along(m, 0), 2.9, WARM, 0.2, 14, 1.2, D)
    hold(1.0)
for s, cs in ((-1, (WARM, PINK, WARM, CYAN)), (1, (WARM, AMBER, WARM, PINK))): L.lights([along(0.6 + (LEN - 1.2) * i / 7, s * 1.5) for i in range(0, 8)], h=4.35, sag=0.55, posts=False, step=0.75, cols=cs, glow=0)
T = K.turn((0.5, 0), 90); y = ky(0.5); hold(0.5); T.box('metal', -1.55, 1.55, 0.02, 0.16, y + 3.42, y + 4.5, PLUM, 'n'); hold(1.0); L.neon(T, 0, 0.16, y + 3.68, 'MIITTI', 0.56, PINK, 'slant', halo=0.12)          # (over its near end, for those coming out with their coffee)
L.lights([at(-1.6, 5.9), along(0.6, 1.4)], h=4.9, sag=0.3, posts=False, step=0.7, cols=(WARM, PINK), glow=0); L.lights([at(1.9, 5.9), along(0.6, -1.4)], h=4.9, sag=0.3, posts=False, step=0.7, cols=(WARM, CYAN), glow=0)

# ---- the sign by the motorway, as tall as the real one: a cup, the place's name down it, a car, knife and fork
L.S.clear((51.0, -1092.0), (60.6, -1092.0), (60.6, -1082.6), (51.0, -1082.6)); Y = L.T(55.8, -1087.3, 141); lo, y = L.foot(Y, -1.6, 1.6, -0.8, 0.8); hold(0.6); H = 33.5; Y.box('concrete', -2.0, 2.0, -1.2, 1.2, lo - 0.4, y + 0.35, 0xb5b0a7, 'b'); Y.box('metal', -1.55, 1.55, -0.6, 0.6, y + 0.35, y + H, 0xf3dcb2, 'b'); Y.box('metal', -1.3, 1.3, -0.4, 0.4, y + H, y + H + 0.5, POST, 'b'); L.solid(Y, -1.8, 1.8, -1.0, 1.0, y + 12)
hold(1.0); L.halo(Y, 0, 0.0, y + H - 8, 5.5, 13.0, 0xffc890, 0.1, 14)
for back in (0, 1):
    T = Y.turn((0, 0), 180 * back); F = T.small(); e = y + H - 0.5
    def panel(h, col, lit=True):
        global e
        hold(0.25 if lit else 0.6); T.face('lamp' if lit else 'metal', [(-1.38, 0.64, e - h), (1.38, 0.64, e - h), (1.38, 0.64, e), (-1.38, 0.64, e)], by(T, lambda u, v, q: mixed(col, 0xffffff, max(0, 0.3 * (1 - abs(u) / 1.4)))) if lit else col, (0, 1, 0), lit); hold(1.0); e -= h + 0.16; return e + 0.16
    b = panel(3.1, PLUM, False); mug(F, 0, 0.7, b + 0.25, 1.75, AMBER, PINK, 0.055)
    for i, c in enumerate('TIIRIÖ'): b = panel(1.95, (0xffdca6, 0xffbcc8, 0xb8e8de)[i % 3]); L.word(F, 0, 0.66, b + 0.32, c, 1.3, 0x5a3560, 'paint', 'sans', keep=0.4)
    b = panel(2.0, PLUM, False); L.neoncar(F, 0, 0.7, b + 0.35, 2.4, CYAN, 'fin', AMBER); b = panel(2.4, 0xffd9a0); hold(0.4)
    F.box('paint', -0.42, -0.3, 0.65, 0.67, b + 0.25, b + 2.1, 0x5a3560, 'n'); [F.box('paint', a - 0.035, a + 0.035, 0.65, 0.67, b + 1.35, b + 2.15, 0x5a3560, 'n') for a in (-0.56, -0.36, -0.16)]; F.box('paint', -0.6, -0.12, 0.65, 0.67, b + 1.28, b + 1.4, 0x5a3560, 'n'); F.box('paint', 0.28, 0.4, 0.65, 0.67, b + 0.25, b + 1.2, 0x5a3560, 'n'); F.face('paint', [(0.24, 0.67, b + 1.15), (0.44, 0.67, b + 1.15), (0.52, 0.67, b + 1.6), (0.44, 0.67, b + 2.15), (0.24, 0.67, b + 2.15)], 0x5a3560, (0, 1, 0)); hold(1.0)
    for s in (-1, 1): L.tube(T, [(s * 1.6, 0.62, y + 0.4), (s * 1.6, 0.62, y + H)], PINK, 0.045)
L.pool(*L.xz(Y, 0, 2.4), 4.6, 0xffcfa0, 0.26)

# ---- the cars: two rows along the walk with their noses out, three of them with their bonnets together, one that came on a trailer
L.row(along(4.3, -4.5), along(40.0, -4.5), 3.05, D + 180, ['belair #7fa9c4', 'mustang #8f1216', '', 'volvo240 #14233f', 'saab900 #0b0c0e', 'belair #0d0d0f', '', 'w123 #23392c', 'lada #d09a34', '', 'mustang #16243f'], 2.0)
L.row(along(4.3, 4.5), along(40.0, 4.5), 3.05, D, ['w123 #d8c59c', '', 'lada #6f93ad', 'volvo240 #6b1a1c', 'kupla #86b596', '', 'saab900 #5a0a10', 'lada #a8201a', '', 'belair #a3161c'], 2.0)
for u, v, a, c, n in ((19.6, 18.9, 152, 'evo6 #1c3f8f', CYAN), (24.0, 18.7, 206, 'r32 ~3a3e44', VIOLET), (13.2, 18.2, 173, 'volvo240 #e6e4dc', None)): L.car(*along(u, v), D + a, c, neon=n)
C = (38.0, -1141.5)                                                  # (and four further out, their owners round a grill between them)
for a, q, c in ((20, 5.0, 'saab900 ~4a4d50'), (78, 5.1, 'belair #2f9c9a'), (134, 4.9, 'kupla #e4dfcf'), (196, 5.0, 'lada #e6e0cc')): o = (math.cos(math.radians(a)), math.sin(math.radians(a))); L.car(C[0] + q * o[0], C[1] + q * o[1], math.degrees(math.atan2(o[0], -o[1])) + (a % 7 - 3), c)
L.grill(38.3, -1141.8); L.chair(36.9, -1143.0, 330, 0xd98a9c); L.chair(38.4, -1144.0, 5, 0x5fb8b0); L.chair(39.8, -1143.2, 40, 0xd9a24a); L.cooler(40.7, -1141.9, 70); L.boombox(36.0, -1141.6, 290); L.flood(36.6, -1148.6, 0, 8.5, 2, WARM, 9, 0.22)
L.car(58.6, -1146.6, 184, 'hiace #2f5f95'); L.flatbed(58.9, -1139.8, 274); L.car(58.9, -1140.0, 184, 'mustang #17402a', lift=0.62); L.tyres(56.2, -1138.0, 3); L.chair(55.6, -1140.4, 100, 0xd9a24a); L.chair(55.9, -1142.0, 70, 0x5fb8b0); L.cooler(55.2, -1143.2, 80)
for i, (c, g) in enumerate(((0x8f3f46, 0.0), (0x2f3f50, 0.35), (0xd9a24a, 0.0))): L.bike(*at(17.6 + 1.25 * i, 2.6), OUT - 90 + 6 * i, c, long=g)
L.chair(*along(8.4, 8.0), D + 170, 0xd98a9c); L.chair(*along(9.6, 8.2), D + 200, 0x5fb8b0); L.cooler(*along(10.4, 7.7), D)
L.burn(along(30.0, 11.8), along(8.0, 12.4), 0.9); L.donut(*along(44.5, 13.5), 4.4, 1.3, 1.0)
L.done()
