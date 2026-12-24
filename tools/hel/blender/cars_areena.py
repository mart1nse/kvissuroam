"""Pulleri's sports halls: in summer the car park between the two of them fills with old cars, a show of the sixties to the nineties with a band, and in the
evening they roll out for a cruise along the road past it. The evening of that day: the show line with its boards, the judges' tent and its cups, a dance floor
before a stage whose back wall is a jukebox as tall as the door of a barn, ice cream, a pump of the fifties for the pictures, a tailfin drawn in tube on a
scaffold at the end of the line, and the start: an arch of scaffold with bulbs and flags, the first cars waiting under it. Nothing here names the real show.
    <Blender python> tools/hel/blender/cars_areena.py"""
import math

from carlife import AMBER, CYAN, Life, PINK, RED, VIOLET, WARM, WHITE, WOOD
from hel import dim, mixed
from parts import hold, soft
from shapes import skin

L = Life('cars_areena', (780.0, -160.0), 'hml')
D = -26.57; O = L.T(780.0, -160.0, D); at = lambda u, v: L.xz(O, u, v); CHROME, ROSE, MINT, BUTTER = 0xd6d8dc, 0xf0a8ba, 0xa9dccf, 0xf6dc9c          # (u runs along the painted rows, north of east; v towards the ball hall)
WEST, EAST, SOUTH, NORTH = D + 90, D - 90, D, D + 180


def spin(T, part, c, prof, col, n=12, lit=False):
    """A round thing about the level axis v through c (u, v, y): prof [(radius, how far along it)...]."""
    for (r0, o0), (r1, o1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, o1 - o0) or 1; nr, no = abs(o1 - o0) / l, (1 if (r0 - r1) * (1 if o1 >= o0 else -1) >= 0 else -1) * abs(r1 - r0) / l; no = no if r1 != r0 and o1 != o0 else (0 if r1 == r0 else (1 if prof[-1][1] >= prof[0][1] and r1 < r0 else -1))
        for k in range(n):
            A = [2 * math.pi * (k + e) / n for e in (0, 1)]; f = lambda r, o, a: (*T.P(c[0] + r * math.cos(a), c[1] + o), c[2] + r * math.sin(a)); g = lambda a: T.D((nr * math.cos(a), no, nr * math.sin(a))); q = [(r0, o0, A[0]), (r0, o0, A[1]), (r1, o1, A[1]), (r1, o1, A[0])]
            if r1 < 1e-4: q = q[:3]
            elif r0 < 1e-4: q = [q[0], q[2], q[3]]
            m = len(T.k.f); T.k._smooth(part, [f(*e) for e in q], [g(e[2]) for e in q], [soft(col)] * len(q)); [setattr(e, 'lit', lit) for e in T.k.f[m:]]


def by(T, f):
    """A colour worked out from a place in the frame T: f(u, v, y)."""
    return lambda a, b, y: f((a - T.o[0]) * T.c + (b - T.o[1]) * T.s, (b - T.o[1]) * T.c - (a - T.o[0]) * T.s, y)


# ---- the start: two towers of scaffold tube and a beam over the way out, bulbs round its board, flags on its back
def tower(T, u, y, h, a=0.55, solid=True):
    F = T.small(); hold(0.6)
    for p in (-a, a):
        for q in (-a, a): T.bar('metal', (u + p, q, y - 0.3), (u + p, q, y + h), 0.06, 0.06, 0xb9bfc6, 'az')
    for i in range(int(h / 1.1) + 1):
        e = y + 0.15 + i * 1.1
        if e > y + h: break
        for q in (-a, a): F.bar('metal', (u - a, q, e), (u + a, q, e), 0.045, 0.045, 0xb9bfc6, 'az'); F.bar('metal', (u + q, -a, e), (u + q, a, e), 0.045, 0.045, 0xb9bfc6, 'az')
        if e + 1.1 < y + h: F.bar('metal', (u - a, a, e), (u + a, a, e + 1.1), 0.04, 0.04, 0xa9b0b8, 'az'); F.bar('metal', (u + a, -a, e), (u - a, -a, e + 1.1), 0.04, 0.04, 0xa9b0b8, 'az'); F.bar('metal', (u - a, -a, e), (u - a, a, e + 1.1), 0.04, 0.04, 0xa9b0b8, 'az')
    T.box('concrete', u - a - 0.12, u + a + 0.12, -a - 0.12, a + 0.12, y - 0.3, y + 0.14, 0xb5b0a7, 'b'); hold(1.0)
    if solid: L.solid(T, u - a - 0.1, u + a + 0.1, -a - 0.1, a + 0.1, y + h)


S = L.T(*at(-30.0, -36.0), EAST); SF = S.small(); half = 5.9; y0 = L.foot(S, -half, half, -0.6, 0.6)[0]; top = y0 + 6.3
for s in (-1, 1):
    tower(S, s * half, L.gy(S, s * half), top + 0.35 - L.gy(S, s * half)); hold(0.5); e = L.gy(S, s * half) + 0.15
    for i in range(6): [S.face('sheet', [(s * half - 0.6 + 0.4 * j, f * 0.6, e + 0.4 * i), (s * half - 0.2 + 0.4 * j, f * 0.6, e + 0.4 * i), (s * half - 0.2 + 0.4 * j, f * 0.6, e + 0.4 * i + 0.4), (s * half - 0.6 + 0.4 * j, f * 0.6, e + 0.4 * i + 0.4)], (0xf4efe4, 0x3b3a48)[(i + j) % 2], (0, f, 0)) for j in range(3) for f in (-1, 1)]
    hold(1.0)
for q in (-0.5, 0.5):
    for e in (top - 1.55, top): S.bar('metal', (-half, q, e), (half, q, e), 0.06, 0.06, 0xb9bfc6)
    for i in range(10): a = -half + 1.18 * i; SF.bar('metal', (a, q, top - 1.55 * (i % 2)), (a + 1.18, q, top - 1.55 * ((i + 1) % 2)), 0.04, 0.04, 0xa9b0b8)
hold(0.6); S.box('sheet', -4.5, 4.5, -0.6, 0.6, top - 1.62, top + 0.12, 0xb94f63); hold(1.0)
for f, t in ((S, 'LÄHTÖ'), (S.turn((0, 0), 180), 'TERVETULOA')):
    F = f.small(); L.word(F, 0, 0.62, top - 1.32, t, 1.12, 0xfff2d6, 'lamp', 'slant', lit=True, keep=0.2); hold(0.2)
    P = [(-4.36 + 0.56 * i, e) for e in (top - 1.52, top + 0.02) for i in range(int(8.8 / 0.56) + 1)] + [(s * 4.38, top - 1.52 + 0.51 * i) for s in (-1, 1) for i in (1, 2)]
    for i, (a, e) in enumerate(P): F.box('lamp', a - 0.055, a + 0.055, 0.6, 0.68, e - 0.055, e + 0.055, mixed((WARM, PINK)[i % 2], 0xffffff, 0.35), 'b', True)
    hold(1.0)
for i in range(9):                                                   # (the flags on its back)
    a = -4.8 + 1.2 * i; SF.bar('metal', (a, 0, top + 0.1), (a, 0, top + 1.35), 0.03, 0.03, CHROME, 'a'); hold(0.45); w = 0.12 * math.sin(i * 2.1); c = (ROSE, WHITE, MINT, BUTTER)[i % 4]
    S.face('sheet', [(a, 0, top + 1.32), (a + 0.42, 0.1 + w, top + 1.27), (a + 0.42, 0.1 + w, top + 0.85), (a, 0, top + 0.88)], c, (0, 1, 0)); S.face('sheet', [(a + 0.42, 0.1 + w, top + 1.27), (a + 0.8, w, top + 1.3), (a + 0.8, w, top + 0.88), (a + 0.42, 0.1 + w, top + 0.85)], dim(c, 0.93), (0, 1, 0)); hold(1.0)
for v in (-39.0, -33.6): L.pool(*at(-28.6, v), 3.6, 0xffdcb0, 0.3)
L.burn(at(-26.0, -34.0), at(-43.0, -37.0), 0.8); L.burn(at(-18.0, -33.2), at(-29.0, -34.6), -0.5)
for i, (c, n) in enumerate((('belair #0d0d0f', PINK), ('mustang #16243f', None), ('saab96 #b52d0c', None), ('w123 #5a2a22', AMBER), ('escort2 #e0b01c', None))): L.car(*at(-24.4 + 6.1 * i, -38.4 + 0.12 * (i % 2)), WEST + (i % 3 - 1) * 1.5, c, neon=n)

# ---- the show line: each car turned a little to whoever walks by, its board before it, a rope along them
YEARS = (('belair #2f9c9a', '1957', ROSE), ('kupla #d9cfae', '1964', MINT), ('mustang #8f1216', '1967', BUTTER), ('amazon #f0ede0', '1966', ROSE), ('datsun100a #d8a13a', '1973', MINT), ('escort2 #c4c8ca', '1977', BUTTER), ('w123 #d8c59c', '1979', ROSE), ('e30 #a3161c', '1988', MINT))


def board(u, v, deg, year, col, i):
    """A car's board on its stand: a card behind plastic, its year in big figures, lines nobody reads, a rosette on two of them."""
    T = L.T(*at(u, v), deg); F = T.small(); y = L.gy(T); F.bar('metal', (0, 0, y), (0, 0, y + 0.98), 0.035, 0.035, CHROME, 'az'); F.box('metal', -0.2, 0.2, -0.15, 0.15, y, y + 0.03, 0x4b4d55, 'b'); hold(0.5); A, B = (lambda a, e, o=0.0: (a, -0.12 + e * 0.72 * -0.35 + 0.16 + o * 0.94, y + 0.92 + e * 0.72 + o * 0.35)), (0, 0.94, 0.35)
    T.face('metal', [A(-0.31, 0), A(0.31, 0), A(0.31, 0.72), A(-0.31, 0.72)], 0x4b4d55, (0, -0.94, -0.35)); T.face('paint', [A(-0.31, 0, 0.01), A(0.31, 0, 0.01), A(0.31, 0.72, 0.01), A(-0.31, 0.72, 0.01)], 0xf8f2e4, B); T.face('paint', [A(-0.31, 0.58, 0.014), A(0.31, 0.58, 0.014), A(0.31, 0.72, 0.014), A(-0.31, 0.72, 0.014)], col, B)
    for j in range(5): w = (0.24, 0.21, 0.25, 0.18, 0.12)[(j + i) % 5]; F.face('paint', [A(-0.25, 0.09 + 0.05 * j, 0.016), A(-0.25 + 2 * w, 0.09 + 0.05 * j, 0.016), A(-0.25 + 2 * w, 0.105 + 0.05 * j, 0.016), A(-0.25, 0.105 + 0.05 * j, 0.016)], 0x8a8580, B)
    m = len(F.k.f); L.word(F, 0, 0.0, y + 1.29, year, 0.13, 0x3b3a48, keep=0.4)
    for f in F.k.f[m:]:                                              # (its figures are laid back onto the card)
        q = []
        for a, b, c in f.p: e = (b + L.y0 - y - 1.29) + 0.36; k = T.D((0, 1, 0)); q.append((a + k[0] * (0.082 - 0.35 * e), b - 0.06 * e, c + k[1] * (0.082 - 0.35 * e)))
        f.p = q
    if i in (0, 3): c = (0xe9b94a, 0xc7ccd4)[i > 0]; F.face('paint', [A(0.2 + 0.085 * math.cos(0.524 * j), 0.43 + 0.085 * math.sin(0.524 * j), 0.03) for j in range(12)], c, B); [F.face('sheet', [A(0.2 + s * 0.015, 0.37, 0.024), A(0.2 + s * 0.07, 0.36, 0.024), A(0.2 + s * 0.1, 0.18, 0.024), A(0.2 + s * 0.04, 0.2, 0.024)], (RED, 0x5f86c8)[i > 0], B) for s in (-1, 1)]
    hold(1.0)


for i, (c, year, col) in enumerate(YEARS): u = -20.6 + 3.95 * i; L.car(*at(u, -24.9), SOUTH + 24 + (i * 7 % 5 - 2) * 1.2, c); board(u + 1.05, -22.05, SOUTH + 6, year, col, i)
for i in range(9):                                                   # (the rope)
    u = -22.6 + 3.95 * i; T = L.T(*at(u, -21.35), SOUTH); F = T.small(); y = L.gy(T); F.lathe('metal', 0, 0, [(0.15, y), (0.15, y + 0.03), (0.025, y + 0.06), (0.025, y + 0.86), (0.05, y + 0.9), (0.0, y + 0.95)], 0xd8b45a, 7); L.post(T, 0, 0, 0.08, 0.9)
    if i < 8: b = L.gy(T, 3.95); F.tube('sheet', [(3.95 * t, 0, y + 0.82 + (b - y) * t - 1.2 * t * (1 - t)) for t in (0, 0.18, 0.36, 0.5, 0.64, 0.82, 1)], 0.022, 0xb04a62, 5)
L.bunting([at(-23.4, -28.3), at(-14.4, -28.3), at(-5.4, -28.3), at(3.6, -28.3), at(11.4, -28.3)], h=3.7, cols=(ROSE, MINT, BUTTER, WHITE))

# ---- the tailfin on its scaffold at the end of the line
N = L.T(*at(15.2, -24.6), D + 62); y = L.gy(N); [tower(N, s * 1.75, L.gy(N, s * 1.75), y + 6.6 - L.gy(N, s * 1.75)) for s in (-1, 1)]; hold(0.5); NF = N.small()
for e in (3.1, 6.5): [N.bar('metal', (-2.3, q, y + e), (2.3, q, y + e), 0.06, 0.06, 0xb9bfc6) for q in (-0.55, 0.55)]
N.box('sheet', -2.75, 2.75, 0.6, 0.66, y + 3.0, y + 6.55, 0x3d3857); hold(1.0); L.neoncar(N, 0, 0.72, y + 4.45, 4.7, PINK, 'fin', CYAN); L.neon(N, 0, 0.68, y + 3.35, 'KROMI-ILTA', 0.72, AMBER, 'slant', halo=0.0); L.tube(N, [(-2.65, 0.7, y + 3.1), (2.65, 0.7, y + 3.1), (2.65, 0.7, y + 6.45), (-2.65, 0.7, y + 6.45), (-2.65, 0.7, y + 3.1)], VIOLET, 0.022)
L.halo(N, 0, 0.67, y + 4.8, 2.6, 1.6, PINK, 0.1, 10); L.pool(*L.xz(N, 0, 3.4), 4.4, PINK, 0.24)
for a, b, e in ((0.9, 2.1, 6.0), (1.35, 2.35, 5.78), (-2.35, -1.5, 6.1)): L.tube(N, [(a, 0.72, y + e), (b, 0.72, y + e)], CYAN, 0.016)

# ---- the dance floor, its bulbs, and the stage with the jukebox for a back wall
FL = L.T(*at(0, -12.1), NORTH); hold(0.55)
for i in range(8):
    for j in range(7):
        q = [(-3.2 + 0.8 * (i + a), -2.8 + 0.8 * (j + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; FL.face('paint', [(*p, L.gy(FL, *p) + 0.06) for p in q], (ROSE, 0xf8efe0)[(i + j) % 2], (0, 0, 1))
for a, b, o in (((-3.2, -2.8), (3.2, -2.8), (0, -1, 0)), ((3.2, -2.8), (3.2, 2.8), (1, 0, 0)), ((3.2, 2.8), (-3.2, 2.8), (0, 1, 0)), ((-3.2, 2.8), (-3.2, -2.8), (-1, 0, 0))): FL.face('wood', [(*a, L.gy(FL, *a) - 0.1), (*b, L.gy(FL, *b) - 0.1), (*b, L.gy(FL, *b) + 0.06), (*a, L.gy(FL, *a) + 0.06)], WOOD, o)
hold(1.0); L.lights([at(-4.3, -15.3), at(4.3, -15.3), at(4.3, -9.0), at(-4.3, -9.0), at(-4.3, -15.3)], h=4.0, sag=0.5, cols=(WARM, PINK, WARM, CYAN), glow=0.1); L.pool(*at(0, -12.1), 4.6, WARM, 0.2)
Q = L.T(*at(0, -7.0), NORTH); QF = Q.small(); lo, y = L.foot(Q, -3.4, 3.4, -1.7, 1.7); y += 0.42; Q.box('boards', -3.4, 3.4, -1.7, 1.7, lo - 0.2, y - 0.06, 0x8fb9b0, 'bt'); Q.box('wood', -3.45, 3.45, -1.75, 1.75, y - 0.06, y, dim(WOOD, 0.95), 'b'); L.solid(Q, -3.4, 3.4, -1.7, 1.7, y + 2.4)
for i in range(12): hold(0.2); QF.box('lamp', -3.2 + 0.58 * i, -3.12 + 0.58 * i, 1.75, 1.8, y - 0.19, y - 0.11, mixed((WARM, PINK, CYAN)[i % 3], 0xffffff, 0.3), 'n', True); hold(1.0)


def jukebox(T, y, r=1.02, ys=1.62, d=0.8):
    """A jukebox of the forties as tall as a barn door: a round-topped case, bands of lit colour with tubes in them, its record behind glass, its buttons, a grille."""
    F = T.small(); n = 12; arc = lambda q, e0=0.0, yc=ys: [(-q, y + e0), *[(-q * math.cos(math.pi * i / n), y + yc + q * math.sin(math.pi * i / n)) for i in range(n + 1)], (q, y + e0)]; m = n + 3
    hold(0.5); A = arc(r); nn = lambda i: (0, 0, 0)
    skin(T, 'wood', [[(u, v, e) for v in (-d / 2, d / 2)] for u, e in A], 0x8a5a48, lambda i, j: (A[i][0] + A[i + 1][0], 0, A[i][1] + A[i + 1][1] - 2 * (y + ys) if A[i][1] > y + ys - 0.1 else 0)); T.face('wood', [(u, -d / 2, e) for u, e in A], 0x6f4a40, (0, -1, 0))
    def band(q0, q1, v0, v1, col, part='paint', lit=False, e0=0.0):
        a, b = arc(q0, e0), arc(q1, e0)
        for i in range(m - 1): T.face(part, [(a[i][0], v0, a[i][1]), (a[i + 1][0], v0, a[i + 1][1]), (b[i + 1][0], v1, b[i + 1][1]), (b[i][0], v1, b[i][1])], col(i / (m - 2)) if callable(col) else col, (0, 1, 0), lit)
    band(1.02, 0.95, d / 2, d / 2 + 0.07, CHROME, 'metal'); hold(0.2); band(0.95, 0.72, d / 2 + 0.05, d / 2 + 0.05, lambda t: mixed(mixed(0xffb765, 0xf77a9a, min(1, abs(2 * t - 1) * 1.7)), 0x9a7af0, max(0, abs(2 * t - 1) * 2.6 - 1.7)), 'lamp', True); hold(0.5); band(0.72, 0.66, d / 2 + 0.07, d / 2 + 0.07, CHROME, 'metal')
    for q, c in ((0.88, CYAN), (0.79, WHITE)): L.tube(T, [(u, d / 2 + 0.09, e) for u, e in arc(q, 0.2)], c, 0.018)
    v = d / 2 + 0.03; hold(0.5); T.face('wood', [(u, v, e) for u, e in arc(0.66)], 0x7a4f42, (0, 1, 0)); hold(0.2); w = [(-0.58, y + 1.42), *[(-0.58 * math.cos(math.pi * i / n), y + ys + 0.58 * math.sin(math.pi * i / n)) for i in range(n + 1)], (0.58, y + 1.42)]; T.face('lamp', [(u, v + 0.01, e) for u, e in w], by(T, lambda u, q, e: mixed(0xfff0c8, 0xf08a5e, min(1, 1.1 * math.hypot(u, e - y - ys) / 0.62))), (0, 1, 0), True)
    hold(0.4); spin(F, 'paint', (0, v + 0.02, y + ys + 0.14), [(0.34, 0.0), (0.34, 0.03), (0.13, 0.032), ], 0x23222a, 20); spin(F, 'paint', (0, v + 0.05, y + ys + 0.14), [(0.13, 0.0), (0.02, 0.004), (0.0, 0.004)], 0xd8566a, 14); F.bar('metal', (0.42, v + 0.06, y + ys + 0.36), (0.12, v + 0.07, y + ys + 0.06), 0.035, 0.03, CHROME)
    for i in range(9): u = -0.48 + 0.12 * i; F.box('paint', u - 0.045, u + 0.045, v + 0.01, v + 0.05, y + 1.43, y + 1.62, (ROSE, MINT, BUTTER, WHITE)[i % 4], 'b')
    T.face('metal', [(-0.62, v + 0.24, y + 1.12), (0.62, v + 0.24, y + 1.12), (0.62, v + 0.02, y + 1.4), (-0.62, v + 0.02, y + 1.4)], CHROME, (0, 0.8, 0.6)); T.face('metal', [(-0.62, v, y + 1.05), (0.62, v, y + 1.05), (0.62, v + 0.24, y + 1.12), (-0.62, v + 0.24, y + 1.12)], 0x9a9ea6, (0, 0.3, -1)); [T.face('metal', [(s * 0.62, v, y + 1.05), (s * 0.62, v + 0.24, y + 1.12), (s * 0.62, v, y + 1.4)], 0x9a9ea6, (s, 0, 0)) for s in (-1, 1)]; hold(0.2)
    for i in range(10):
        for j in range(2): a, b = -0.54 + 0.11 * i, 0.25 + 0.38 * j; F.face('lamp', [(a, v + 0.245 - 0.22 * b, y + 1.12 + 0.28 * b), (a + 0.08, v + 0.245 - 0.22 * b, y + 1.12 + 0.28 * b), (a + 0.08, v + 0.245 - 0.22 * (b + 0.24), y + 1.12 + 0.28 * (b + 0.24)), (a, v + 0.245 - 0.22 * (b + 0.24), y + 1.12 + 0.28 * (b + 0.24))], ((RED, 0xfff0c8), (0xfff0c8, 0x9fe6ea))[j][i % 2], (0, 0.8, 0.6), True)
    T.face('lamp', [(-0.56, v + 0.01, y + 0.16), (0.56, v + 0.01, y + 0.16), (0.56, v + 0.01, y + 1.0), (-0.56, v + 0.01, y + 1.0)], by(T, lambda u, q, e: mixed(0xffa878, 0xc8486a, min(1, abs(u) / 0.5))), (0, 1, 0), True); hold(0.5)
    for i in range(7): u = -0.54 + 0.18 * i; F.tube('metal', [(u * 0.25, v + 0.05, y + 0.14), (u * 0.8, v + 0.07, y + 0.55), (u, v + 0.05, y + 1.02)], 0.016, CHROME, 4)
    for e in (0.13, 1.02): F.box('metal', -0.6, 0.6, v, v + 0.06, y + e - 0.03, y + e + 0.03, CHROME, 'b')
    hold(1.0); L.halo(T, 0, d / 2 + 0.1, y + 1.5, 2.2, 2.5, 0xffa07a, 0.1, 16)


J = L.T(*at(0, -5.95), NORTH); jukebox(J, y); hold(0.5)
for s in (-1, 1):                                                    # (cloth to its sides, in broad stripes)
    for i in range(6): a = s * (1.05 + 0.38 * i); Q.face('sheet', [(a, -1.62 + 0.05 * (i % 2), y), (a + s * 0.38, -1.62 + 0.05 * ((i + 1) % 2), y), (a + s * 0.38, -1.62 + 0.05 * ((i + 1) % 2), y + 2.25), (a, -1.62 + 0.05 * (i % 2), y + 2.25)], (0xf6ecd8, 0xd98a9c)[i % 2], (0, 1, 0)); Q.face('sheet', [(a, -1.63 + 0.05 * (i % 2), y), (a + s * 0.38, -1.63 + 0.05 * ((i + 1) % 2), y), (a + s * 0.38, -1.63 + 0.05 * ((i + 1) % 2), y + 2.25), (a, -1.63 + 0.05 * (i % 2), y + 2.25)], (0xe8dcc4, 0xc87a8c)[i % 2], (0, -1, 0))
    Q.bar('metal', (s * 1.05, -1.65, y + 2.27), (s * 3.36, -1.65, y + 2.27), 0.05, 0.05, CHROME); [QF.bar('metal', (s * e, -1.65, y), (s * e, -1.65, y + 2.27), 0.045, 0.045, CHROME) for e in (3.33,)]
b = Q.turn((0, -1.72), 180); hold(0.5); b.box('paint', -2.5, 2.5, 0.0, 0.05, y + 1.0, y + 1.72, 0x3d3857, 'n'); L.word(b.small(), 0, 0.06, y + 1.17, 'TANSSIT TÄNÄÄN', 0.38, 0xf6dc9c, font='slant', keep=0.4)          # (its back, for those by the ball hall)
c, v = -1.95, 0.15; spin(QF, 'paint', (c, v, y + 0.31), [(0.0, 0.215), (0.28, 0.21), (0.31, 0.2), (0.31, -0.2), (0.28, -0.21), (0.0, -0.21)][::-1], 0xe58f9e, 16); spin(QF, 'milk', (c, v + 0.212, y + 0.31), [(0.275, 0.0), (0.0, 0.006)], 0xfaf4e6, 16)          # (the drums)
for a, b, e, r, h in ((-0.42, -0.25, 0.42, 0.18, 0.17), (0.45, -0.2, 0.28, 0.2, 0.34), (-0.13, -0.02, 0.66, 0.14, 0.19), (0.18, -0.02, 0.66, 0.15, 0.19)): QF.lathe('paint', c + a, v + b, [(r, y + e), (r, y + e + h), (0.0, y + e + h + 0.004)], 0xe58f9e, 10); QF.lathe('metal', c + a, v + b, [(r + 0.012, y + e + h - 0.03), (r + 0.012, y + e + h)], CHROME, 10, cap=False)
for a, b, e, r in ((-0.72, 0.05, 0.98, 0.24), (0.66, 0.1, 1.05, 0.26), (-0.75, -0.25, 0.8, 0.17)): QF.lathe('metal', c + a, v + b, [(0.012, y), (0.012, y + e)], CHROME, 4); QF.lathe('metal', c + a, v + b, [(r, y + e), (0.04, y + e + 0.035), (0.0, y + e + 0.04)], 0xe0b860, 10)
QF.lathe('paint', c, v - 0.7, [(0.03, y), (0.03, y + 0.45), (0.17, y + 0.46), (0.17, y + 0.54), (0.0, y + 0.55)], 0x3b3a48, 8)
def strung(T, u, v, y, prof, thick, col, neck, lean=0.0):
    """A bass or a guitar on its stand, flat to the front: prof [(height, half its width)...], its neck up to `neck`."""
    X = lambda a, b, e: (u + a, v + b - lean * (e - y), e); hold(0.5)
    for (e0, w0), (e1, w1) in zip(prof, prof[1:]):
        for s, o in ((thick, 1), (0, -1)): T.face('paint', [X(-w0, s, y + e0), X(w0, s, y + e0), X(w1, s, y + e1), X(-w1, s, y + e1)], col if o > 0 else dim(col, 0.75), (0, o, lean))
        for s in (-1, 1): T.face('paint', [X(s * w0, 0, y + e0), X(s * w0, thick, y + e0), X(s * w1, thick, y + e1), X(s * w1, 0, y + e1)], dim(col, 0.7), (s, 0, 0.1))
    m = prof[-1][0]; T.bar('wood', X(0, thick, y + m * 0.45), X(0, thick, y + neck), 0.05, 0.03, 0x2f2a2c); T.box('wood', u - 0.05, u + 0.05, v - lean * neck, v - lean * neck + 0.08, y + neck, y + neck + 0.16, dim(col, 0.8), ''); hold(1.0)
strung(QF, 1.75, 0.0, y, [(0.1, 0.1), (0.18, 0.27), (0.36, 0.33), (0.56, 0.29), (0.72, 0.19), (0.84, 0.21), (1.0, 0.25), (1.12, 0.2), (1.2, 0.06)], 0.2, 0xa8623c, 1.78, 0.12); strung(QF, 2.55, -0.1, y, [(0.12, 0.08), (0.18, 0.17), (0.3, 0.19), (0.4, 0.13), (0.5, 0.14), (0.58, 0.05)], 0.06, 0x5fb8b0, 1.05, 0.2)
QF.box('paint', 2.75, 3.25, -1.15, -0.85, y, y + 0.5, 0xe8d9b8, 'b'); QF.box('metal', 2.79, 3.21, -0.85, -0.84, y + 0.04, y + 0.4, 0x6b5548, ''); QF.lathe('metal', 0.1, 1.15, [(0.16, y), (0.16, y + 0.03), (0.014, y + 0.05), (0.014, y + 1.45)], CHROME, 7); hold(0.4); QF.box('metal', 0.04, 0.16, 1.1, 1.2, y + 1.45, y + 1.65, CHROME, 'b'); hold(1.0)
for s in (-1, 1): L.speakers(*at(s * 4.45, -7.6), NORTH + s * 8, 2)
R = L.T(*at(-5.9, -8.6), NORTH + 14); RF = R.small(); y = L.gy(R); hold(0.5); R.box('wood', -0.75, 0.75, -0.32, 0.32, y + 0.74, y + 0.79, WOOD, ''); R.face('sheet', [(-0.75, 0.33, y + 0.06), (0.75, 0.33, y + 0.06), (0.75, 0.33, y + 0.78), (-0.75, 0.33, y + 0.78)], ROSE, (0, 1, 0)); [R.face('sheet', [(s * 0.76, -0.32, y + 0.06), (s * 0.76, 0.33, y + 0.06), (s * 0.76, 0.33, y + 0.78), (s * 0.76, -0.32, y + 0.78)], dim(ROSE, 0.93), (s, 0, 0)) for s in (-1, 1)]          # (the records, and what plays them)
for s in (-0.42, 0.1): RF.box('wood', s - 0.21, s + 0.21, -0.18, 0.2, y + 0.79, y + 0.9, 0x9a6a52, 'b'); RF.lathe('paint', s - 0.03, 0.01, [(0.155, y + 0.905), (0.155, y + 0.92), (0.05, y + 0.922)], 0x23222a, 14); RF.lathe('paint', s - 0.03, 0.01, [(0.05, y + 0.922), (0.0, y + 0.924)], (RED, 0x5fb8b0)[s > 0], 10); RF.bar('metal', (s + 0.17, -0.12, y + 0.94), (s + 0.08, 0.06, y + 0.93), 0.012, 0.012, CHROME)
RF.box('wood', 0.38, 0.7, -0.2, 0.18, y + 0.79, y + 1.0, 0xb08d68, 'bt'); [RF.box('paint', 0.4, 0.68, -0.18 + 0.045 * i, -0.15 + 0.045 * i, y + 0.8, y + 1.09, (ROSE, MINT, 0x5f86c8, BUTTER, RED, WHITE, VIOLET, CYAN)[i], 'b') for i in range(8)]; hold(1.0); L.solid(R, -0.75, 0.75, -0.33, 0.33, y + 0.8)

# ---- the judges' tent: cups on a cloth, cards, their chairs
U, V = 9.2, -11.6; L.gazebo(*at(U, V), NORTH, 3.0, 0xe9b5c2, 0xf3e6d6); T = L.T(*at(U, V), NORTH); F = T.small(); y = L.gy(T); hold(0.5); T.box('sheet', -1.1, 1.1, 0.35, 1.0, y + 0.05, y + 0.78, 0xf7f1e6, 'b'); T.box('sheet', -0.35, 0.35, 0.99, 1.012, y + 0.05, y + 0.785, 0xd98a9c, 'bn'); L.solid(T, -1.1, 1.1, 0.35, 1.0, y + 0.8)


def cup(F, u, v, y, h, col=0xe6bb52):
    """A cup on its foot, two ears."""
    r = h * 0.3; hold(0.4); F.box('wood', u - r * 0.8, u + r * 0.8, v - r * 0.8, v + r * 0.8, y, y + h * 0.18, 0x5a4038, 'b'); F.lathe('metal', u, v, [(r * 0.6, y + h * 0.18), (r * 0.2, y + h * 0.27), (r * 0.18, y + h * 0.4), (r * 0.75, y + h * 0.55), (r, y + h * 0.8), (r * 1.08, y + h), (r * 0.9, y + h * 0.98), (0.0, y + h * 0.7)], col, 10, cap=False)
    for s in (-1, 1): F.tube('metal', [(u + s * r * 0.95, v, y + h * 0.9), (u + s * r * 1.6, v, y + h * 0.86), (u + s * r * 1.45, v, y + h * 0.64), (u + s * r * 0.7, v, y + h * 0.55)], h * 0.028, col, 4)
    hold(1.0)


for u, h, c in ((0.0, 0.62, 0xe6bb52), (-0.42, 0.46, 0xc9ced6), (0.42, 0.42, 0xc98a5a), (-0.78, 0.27, 0xe6bb52), (0.76, 0.26, 0xe6bb52), (0.96, 0.24, 0xc9ced6)): cup(F, u, 0.66, y + 0.78, h, c)
L.word(F, 0, 1.52, y + 2.17, 'TUOMARIT', 0.17, 0x7a3a4a, keep=0.5); F.box('paint', -0.98, -0.62, 0.42, 0.52, y + 0.785, y + 0.8, WHITE, ''); L.chair(*at(U + 0.7, V + 0.5), NORTH + 10, 0x5fb8b0); L.chair(*at(U - 0.5, V + 0.45), NORTH - 14, 0xd98a9c); L.pool(*at(U, V - 0.6), 2.6, WARM, 0.24); hold(0.2); F.box('lamp', -0.09, 0.09, -0.09, 0.09, y + 2.2, y + 2.32, 0xffeec8, '', True); hold(1.0)
L.flags(*at(U + 2.6, V - 1.6), 5.4, (ROSE, WHITE, MINT)); L.flags(*at(U + 3.8, V - 1.6), 5.4, (BUTTER, WHITE, ROSE)); L.aframe(*at(U - 2.4, V - 2.4), NORTH + 12, [('PARAS', 0.12, 0xf6ecd8), ('KROMI?', 0.12, 0xffd27a), ('ÄÄNESTÄ!', 0.09, 0xf2a9b8)], 0x3d3857, 1.1)

# ---- ice cream, the pump for the pictures, tables
T = L.T(*at(-7.6, -13.2), NORTH - 10); F = T.small(); y = L.gy(T) + 0.03; hold(0.5)
for i in range(10): a = -0.8 + 0.16 * i; T.box('paint', a, a + 0.16, -0.36, 0.36, y + 0.32, y + 1.02, (0xf8efe0, ROSE)[i % 2], 'b' + ('w' if i else '') + ('e' if i < 9 else ''))
T.box('metal', -0.86, 0.86, -0.42, 0.42, y + 1.02, y + 1.08, CHROME, ''); [F.lathe('metal', s, -0.05, [(0.17, y + 1.08), (0.16, y + 1.13), (0.03, y + 1.15), (0.03, y + 1.19), (0.0, y + 1.2)], CHROME, 10) for s in (-0.42, 0.1)]
for s in (-1, 1): L.wheel(F, -0.42, s * 0.42, y + 0.26, 0.26, 0.06, 0xd98a9c, 8); [F.bar('metal', (0.78, s * 0.3, y + 0.32), (0.72, s * 0.3, y), 0.035, 0.035, CHROME), F.tube('metal', [(-0.8, s * 0.3, y + 0.85), (-1.15, s * 0.3, y + 0.95)], 0.02, CHROME, 5)]; [F.box('metal', q - 0.02, q + 0.02, s * 0.36 - 0.02, s * 0.36 + 0.02, y + 1.08, y + 2.15, CHROME, '') for q in (-0.78, 0.78)]
F.tube('metal', [(-1.15, -0.3, y + 0.95), (-1.15, 0.3, y + 0.95)], 0.02, CHROME, 5); n = 8
for i in range(n): a, b = -1.0 + 0.25 * i, -0.75 + 0.25 * i; c = (ROSE, 0xf8efe0)[i % 2]; [(T.face('sheet', [(a, 0, y + 2.42), (b, 0, y + 2.42), (b, s * 0.62, y + 2.15), (a, s * 0.62, y + 2.15)], c, (0, s * 0.4, 1)), T.face('sheet', [(a, s * 0.62, y + 2.15), (b, s * 0.62, y + 2.15), (b, s * 0.62, y + 2.02), (a, s * 0.62, y + 2.02)], dim(c, 0.92), (0, s, 0))) for s in (-1, 1)]
F.lathe('paint', 0.0, 0.0, [(0.03, y + 2.4), (0.27, y + 3.12), (0.29, y + 3.13), (0.29, y + 3.17)], 0xd9a565, 12); hold(0.35)          # (the cone on its roof, three balls)
for a, b, e, r, c in ((-0.13, 0.05, 3.3, 0.21, 0xf6b6c4), (0.14, 0.04, 3.31, 0.21, 0xfbf1dc), (0.0, 0.02, 3.56, 0.21, 0xa9dccf)): F.lathe('paint', a, b, [(r * math.cos(t), y + e + r * math.sin(t)) for t in (-1.2, -0.7, -0.25, 0.2, 0.65, 1.1)] + [(0.0, y + e + r)], c, 10)
hold(1.0); L.word(F, 0, 0.365, y + 0.62, 'JÄÄTELÖ', 0.25, 0xa8425a, font='diner', keep=0.4); L.solid(T, -0.9, 0.9, -0.45, 0.45, y + 2.2); L.pool(*at(-7.7, -14.6), 2.2, 0xffd9d0, 0.22)
P = at(-10.9, -13.0); L.pump(*P, NORTH + 8, 0xe07a72); L.pump(*at(-12.1, -12.9), NORTH + 2, 0x7fc4bb); L.halo(L.T(*P, NORTH), 0.6, 0.0, L.gy(L.T(*P)) + 2.0, 1.3, 0.8, WARM, 0.12); L.post(L.T(*P), 0, 0, 0.45, 2); L.post(L.T(*at(-12.1, -12.9)), 0, 0, 0.45, 2); L.drums(*at(-13.4, -12.5), NORTH, 2)
L.picnic(*at(-9.3, -7.4), D + 12, 0xe0a0ac); L.picnic(*at(8.4, -6.9), D - 8, 0xa9cfc4); L.parasol(*at(-9.4, -5.6), 0xe58f9e); L.cooler(*at(7.0, -7.6), 20); L.chair(*at(-6.1, -11.2), NORTH - 60, 0xd9a24a); L.rubbish(*at(5.4, -5.2))

# ---- the swap meet over the way: what somebody's father kept in a barn, on tables and on a sheet
L.car(*at(-13.6, 3.4), NORTH + 3, 'hiace #d9cfb8'); L.banner(at(-10.4, 4.6), at(-1.6, 4.6), 3.5, 'ROMPETORI', 0.62, 0xf3e6cf, 0xa8425a)


def cap(F, u, v, y, r, lean, c=CHROME):
    """A hub cap: flat on the ground, or stood up against something."""
    if lean: spin(F, 'metal', (u, v, y + r), [(r, 0.0), (r * 0.8, 0.03), (r * 0.45, 0.035), (r * 0.4, 0.06), (0.0, 0.075)], c, 12)
    else: F.lathe('metal', u, v, [(r, y), (r * 0.8, y + 0.03), (r * 0.45, y + 0.035), (r * 0.4, y + 0.06), (0.0, y + 0.075)], c, 12)


for n, (u, v, turn, cloth) in enumerate(((-9.4, 2.6, 6, 0x9fb8d8), (-3.4, 2.7, -5, ROSE))):
    T = L.T(*at(u, v), NORTH + turn); F = T.small(); y = L.gy(T); hold(0.5); T.box('wood', -1.2, 1.2, -0.4, 0.4, y + 0.74, y + 0.78, dim(WOOD, 0.9), ''); L.solid(T, -1.2, 1.2, -0.4, 0.4, y + 0.8)
    for s in (-0.95, 0.95): [F.bar('wood', (s - q, e, y), (s + q, e, y + 0.74), 0.05, 0.05, dim(WOOD, 0.7)) for q in (-0.2, 0.2) for e in (-0.3, 0.3)]
    for i in range(4): cap(F, -0.95 + 0.37 * i, 0.15 - 0.1 * (i % 2), y + 0.78, 0.17, True, dim(CHROME, 1 - 0.07 * (i % 3)))
    for i, (a, w, h, c) in enumerate(((0.55, 0.4, 0.16, 0xb08d68), (0.95, 0.3, 0.22, 0x5f86a8), (0.52, 0.26, 0.3, 0xc8584a))): F.box('wood' if i == 0 else 'paint', a - w / 2, a + w / 2, -0.32 + 0.3 * (i == 0), -0.02 + 0.32 * (i == 0), y + 0.78, y + 0.78 + h, c, 'b')
    hold(0.5); q = [(-1.3, 0.75), (1.2, 0.7), (1.35, 2.15), (-1.2, 2.25)]; T.face('sheet', [(*e, L.gy(T, *e) + 0.025) for e in q], cloth, (0, 0, 1))          # (the sheet on the ground)
    for i in range(6): a, b = -0.95 + 0.42 * (i % 3), 1.0 + 0.42 * (i // 3); cap(F, a, b, L.gy(T, a, b) + 0.03, 0.16 if i % 2 else 0.18, False, dim(CHROME, 1 - 0.06 * (i % 3)))
    g = L.gy(T, 0.7, 1.5) + 0.05; F.tube('metal', [(0.35, 0.9, g), (0.5, 1.6, g + 0.02), (0.85, 1.75, g + 0.02), (1.0, 2.0, g)], 0.03, 0xa08a78, 6)
    for i in range(2): c, e = 0.95 - 0.12 * i, 1.1 + 0.44 * i; F.tube('paint', [(c + 0.18 * math.cos(0.785 * k), e + 0.18 * math.sin(0.785 * k), g + 0.02) for k in range(9)], 0.014, (0x2b2b30, 0xf0e2c8)[i], 5); F.bar('metal', (c - 0.18, e, g + 0.02), (c + 0.18, e, g + 0.02), 0.03, 0.012, CHROME)
    hold(1.0)
L.tyres(*at(-6.6, 3.5), 3); L.tyres(*at(-5.9, 3.9), 2); L.engine(*at(-6.4, 1.6), NORTH + 30, 0x8fa39b); L.chair(*at(-8.6, 3.9), NORTH, 0x5fb8b0); L.chair(*at(-2.6, 3.9), NORTH + 12, 0xd98a9c); L.cooler(*at(-3.6, 4.0), 30)
T = L.T(*at(0.9, 2.4), NORTH - 30); y = L.gy(T); hold(0.5); T.bar('wood', (-0.5, -0.45, y), (-0.5, 0.0, y + 1.25), 0.05, 0.05, WOOD); T.bar('wood', (0.5, -0.45, y), (0.5, 0.0, y + 1.25), 0.05, 0.05, WOOD); B = [(-0.62, 0.32, y + 0.3), (0.62, 0.32, y + 0.3), (0.62, 0.02, y + 1.3), (-0.62, 0.02, y + 1.3)]; T.face('paint', B, 0x3f6f8f, (0, 1, 0.3)); T.face('paint', [(a, b - 0.02, c) for a, b, c in B], 0x55565e, (0, -1, -0.3)); hold(1.0)          # (an old enamel sign for sale)
F = T.small(); m = len(F.k.f); L.word(F, 0, 0, y + 0.86, 'BENSA', 0.3, 0xf6ecd8, font='diner', keep=0.4); L.word(F, 0, 0, y + 0.48, 'ÖLJYT', 0.22, 0xf2b9a0, font='diner', keep=0.4); k = T.D((0, 1, 0))
for f in F.k.f[m:]: f.p = [(a + k[0] * (0.42 - 0.3 * (b + L.y0 - y)), b, c + k[1] * (0.42 - 0.3 * (b + L.y0 - y))) for a, b, c in f.p]
L.lights([at(-11.7, 0.2), at(0.9, 0.2)], h=3.4, sag=0.8, cols=(WARM,), glow=0.16)

# ---- those who came to look, and the evening's light
L.row(at(-33.0, -12.3), at(-17.0, -12.3), 3.1, NORTH, ['belair #a3161c', '', 'mustang #17402a', 'saab96 #4f6b3a', 'datsun100a #8f2a24'], 2.5)
L.row(at(15.2, -12.3), at(28.0, -12.3), 3.1, NORTH, ['amazon #9fb6c4', 'e30 #b8bcc4', '', 'kupla #c8604a'], 2.5); L.row(at(-31.0, -7.2), at(-22.0, -7.2), 3.0, SOUTH, ['w123 #23392c', '', 'escort2 #eeeeea'], 2.5)
for i, c in enumerate((0x4f8fb0, 0xc0574f, 0xd9a24a)): L.moped(*at(12.4 + 1.0 * i, -7.0 + 0.1 * (i % 2)), SOUTH + 84 + 5 * i, c)
L.aframe(*at(-40.0, -29.5), WEST - 25, [('VANHAT', 0.12, 0xf6ecd8), ('AUTOT', 0.14, 0xffd27a), ('LA 12-20', 0.11, 0xa9e6ea)], 0x3d3857, 1.15); L.flood(*at(12.6, -28.9), SOUTH + 40, 8.0, 2, WARM, 10, 0.2)
L.done()
