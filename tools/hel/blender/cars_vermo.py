"""The car park of the Vermo trotting track, on Helsinki's border (24 Dec 2026): in May 2017 "Vermo Drift" was driven on it, told of as Finland's first gymkhana
grid, two cars at a time side by side on mirrored courses of cones and car tyres, the class winners off to a final in South Africa. What a course looked like is
not told, so this one is laid out here: the start under a gate of scaffolding with the judges' box in its middle and a clock over each lane, a slalom of three
gates, one and a half turns round the ring of cones, a figure of eight, a hairpin round tyres right before the crowd and the finish box; the western course
pink, the eastern one cyan, the car park's own lamp on the line between them. North of it the paddock: team tents, one with a bare shell on stands, tow vans and
trailers, a heap of worn tyres, a grill; in the west the sea containers of today's flea market, painted, three of them the course's wall with a stand on top.
Horses run here on other days: a horseshoe of neon, a sign that asks for horsepower, a trotting sulky lent out to carry slicks.
    <Blender python> tools/hel/blender/cars_vermo.py"""
from tunerlife import AMBER, CYAN, DARK, Life, M, PINK, RED, RUBBER, STEEL, WARM, WHITE, WOOD, dim, hold, math, mixed, noise

L = Life('cars_vermo', (-5706.0, 4752.0)); D = 2.0; O = (-5706.4, 4739.0)              # (the courses' own frame: v down them from the start line to the south, u to the east of the middle line, which runs through the lamp)
C = L.T(*O, D); F = C.small(); at = lambda u, v: L.xz(C, u, v); gy = lambda u, v: L.gy(C, u, v); S_, W_, N_, E_ = D, D + 90, D + 180, D + 270
POST = {-1: PINK, 1: CYAN}; CLOTH = 0x2f3340
ring = lambda r, n, a=0.0: [(r * math.cos(a + 2 * math.pi * i / n), r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


# ================================================================ shapes the toolbox lacks, light ones: there are many of each
def cone(u, v, col=0xe8703a):
    y = gy(u, v); hold(0.4); F.box('paint', u - 0.17, u + 0.17, v - 0.17, v + 0.17, y + 0.01, y + 0.035, col, 'bwens'); F.lathe('paint', u, v, [(0.13, y + 0.03), (0.092, y + 0.21)], col, 6, cap=False); F.lathe('paint', u, v, [(0.092, y + 0.21), (0.062, y + 0.35)], WHITE, 6, cap=False); F.lathe('paint', u, v, [(0.062, y + 0.35), (0.028, y + 0.52)], col, 6); hold(1.0)


def tyre(T, u, v, y, col=None, r=0.31, w=0.2, n=9, top=None):
    """One tyre lying down, its hole dark."""
    c = col or dim(RUBBER, 0.95 + 0.3 * noise(u, v)); T.lathe('paint', u, v, [(r * 0.9, y + 0.01), (r, y + w * 0.5), (r * 0.9, y + w)], c, n, cap=False); T.lathe('paint', u, v, [(r * 0.9, y + w), (r * 0.58, y + w * 0.9)], top or c, n, cap=False); T.lathe('paint', u, v, [(r * 0.58, y + w * 0.9), (0.0, y + w * 0.5)], 0x1b1c20, n, cap=False)


def rim(u, v, y, col, n=12, r=0.31):
    """A wheel lying face up: its tyre, a deep lip, six spokes."""
    F.lathe('paint', u, v, [(r * 0.93, y), (r, y + 0.11), (r * 0.93, y + 0.22), (r * 0.74, y + 0.22)], RUBBER, n, cap=False); F.lathe('metal', u, v, [(r * 0.74, y + 0.225), (r * 0.7, y + 0.13), (0.0, y + 0.1)], dim(col, 0.62), n, cap=False)
    for i in range(6): t = math.pi * i / 3; c, s = math.cos(t), math.sin(t); F.face('metal', [(u - s * 0.02, v + c * 0.02, y + 0.17), (u + s * 0.02, v - c * 0.02, y + 0.17), (u + c * r * 0.72 + s * 0.045, v + s * r * 0.72 - c * 0.045, y + 0.15), (u + c * r * 0.72 - s * 0.045, v + s * r * 0.72 + c * 0.045, y + 0.15)], col, (0, 0, 1))


def stack(u, v, n=3, top=None, r=0.32):
    """Tyres one on another at the course's edge, the uppermost painted; solid."""
    y = gy(u, v)
    for i in range(n - 1): e = 0.03 * math.sin(i * 2.1 + u); C.lathe('paint', u + e, v - e, [(r * 0.9, y + i * 0.2 + 0.01), (r, y + i * 0.2 + 0.1), (r * 0.9, y + i * 0.2 + 0.2)], dim(RUBBER, 0.95 + 0.3 * noise(i, u, v)), 9, cap=False)
    hold(0.5); tyre(C, u, v, y + (n - 1) * 0.2, top and dim(top, 0.95), r); hold(1.0); L.S.post(*at(u, v), r, y + n * 0.2)


def leaning(T, c, a, tilt, r=0.31, w=0.2, col=RUBBER, bald=False, n=10):
    """A tyre lying as it fell: its axle leans `tilt` degrees over towards a; bald: worn to the cords."""
    t, a = math.radians(tilt), math.radians(a); ax = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)); p = (math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), -math.sin(t)); q = (-math.sin(a), math.cos(a), 0.0)
    P = lambda e, o, i: tuple(c[j] + ax[j] * o + (p[j] * math.cos(2 * math.pi * i / n) + q[j] * math.sin(2 * math.pi * i / n)) * e for j in range(3)); prof = [(r * 0.58, -w * 0.36), (r * 0.93, -w / 2), (r, 0.0), (r * 0.93, w / 2), (r * 0.58, w * 0.36), (0.0, w * 0.1)]
    for j, ((e0, o0), (e1, o1)) in enumerate(zip(prof, prof[1:])):
        for i in range(n):
            m = 2 * math.pi * (i + 0.5) / n; k = (o1 - o0, e0 - e1); d = tuple((p[g] * math.cos(m) + q[g] * math.sin(m)) * k[0] + ax[g] * k[1] for g in range(3)); T.face('paint', [P(e0, o0, i), P(e0, o0, i + 1), P(e1, o1, i + 1), P(e1, o1, i)][:4 if e1 else 3], 0x1b1c20 if j == 4 else 0x55535a if bald and j in (1, 2) and noise(i, c[0], c[1]) > 0.35 else col, d)


def barrier(pts, cols=(0xe5503f, 0xf1efe8), h=0.8, step=1.9, start=0):
    """Water filled barriers end to end along points (u, v) of the courses, red and white in turn; solid."""
    k = start
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l / step)); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        for i in range(n):
            t = l * (i + 0.5) / n; T = C.turn((a[0] + d[0] * t, a[1] + d[1] * t), math.degrees(math.atan2(d[1], d[0]))); f = T.small(); y = L.gy(T); e = l / n / 2 - 0.03; c = dim(cols[k % len(cols)], 0.92 + 0.12 * noise(k, a[0])); k += 1; hold(0.45)
            for s in (-1, 1):
                T.face('paint', [(-e, s * 0.24, y), (e, s * 0.24, y), (e, s * 0.23, y + 0.17), (-e, s * 0.23, y + 0.17)], dim(c, 0.86), (0, s, 0.05)); T.face('paint', [(-e, s * 0.23, y + 0.17), (e, s * 0.23, y + 0.17), (e, s * 0.11, y + 0.36), (-e, s * 0.11, y + 0.36)], c, (0, s, 0.7)); T.face('paint', [(-e, s * 0.11, y + 0.36), (e, s * 0.11, y + 0.36), (e, s * 0.08, y + h), (-e, s * 0.08, y + h)], c, (0, s, 0.05))
                [f.face('paint', [(q - 0.13, s * 0.112, y + 0.46), (q + 0.13, s * 0.112, y + 0.46), (q + 0.13, s * 0.106, y + 0.6), (q - 0.13, s * 0.106, y + 0.6)], dim(c, 0.62), (0, s, 0.05)) for q in (-0.5 * e, 0.5 * e)]
                T.face('paint', [(s * e, -0.23, y), (s * e, 0.23, y), (s * e, 0.1, y + 0.36), (s * e, -0.1, y + 0.36)], dim(c, 0.8), (s, 0, 0)); T.face('paint', [(s * e, -0.1, y + 0.36), (s * e, 0.1, y + 0.36), (s * e, 0.08, y + h), (s * e, -0.08, y + h)], dim(c, 0.8), (s, 0, 0))
            T.face('paint', [(-e, -0.08, y + h), (e, -0.08, y + h), (e, 0.08, y + h), (-e, 0.08, y + h)], dim(c, 1.05), (0, 0, 1)); hold(1.0)
        L.S.wall(at(*a), at(*b), top=max(gy(*a), gy(*b)) + h, both=True)


SEG = dict(a=(0, 1, 1, 1), b=(1, 0.5, 1, 1), c=(1, 0, 1, 0.5), d=(0, 0, 1, 0), e=(0, 0, 0, 0.5), f=(0, 0.5, 0, 1), g=(0, 0.5, 1, 0.5))
FIG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def clock(T, v, y, text, h, col, u=0.0, off=True):
    """Figures of seven lit bars each, their middle at u."""
    f = T.small(); w, t = h * 0.52, h * 0.06; u -= (sum(h * 0.12 if c == '.' else w + h * 0.24 for c in text) - h * 0.24) / 2
    for c in text:
        if c == '.': hold(0.2); f.face('lamp', [(u - h * 0.13, v, y - t), (u - h * 0.02, v, y - t), (u - h * 0.02, v, y + t * 1.2), (u - h * 0.13, v, y + t * 1.2)], col, (0, 1, 0), True); hold(1.0); u += h * 0.12; continue
        for k, (a, b, p, q) in SEG.items():
            on = k in FIG[c]
            if not (on or off): continue
            A, B = (u + w * a, y + h * b), (u + w * p, y + h * q); g = t * 1.25; hold(0.2)
            m = [(A[0] - t, A[1] + g), (A[0] + t, A[1] + g), (B[0] + t, B[1] - g), (B[0] - t, B[1] - g)] if a == p else [(A[0] + g, A[1] - t), (B[0] - g, B[1] - t), (B[0] - g, B[1] + t), (A[0] + g, A[1] + t)]
            f.face('lamp' if on else 'metal', [(i, v, j) for i, j in m], col if on else 0x322f3c, (0, 1, 0), on); hold(1.0)
        u += w + h * 0.24


# ================================================================ the courses: the way a car goes round the eastern one, in the courses' frame; the western one is its mirror
GATES = ((9.3, 10.0), (5.7, 22.0), (9.3, 34.0)); IS, IR = (16.4, 47.0), 8.6; A_, B_, ER = (33.0, 29.0), (33.0, 13.4), 7.4; H_, HR = (20.5, 2.6), 5.1; FIN = 15.4
def arc(c, r, t0, t1): n = max(4, round(abs(math.radians(t1 - t0)) * r / 0.5)); return [(c[0] + r * math.cos(math.radians(t0 + (t1 - t0) * i / n)), c[1] + r * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]
def join(p, a, q, b, k=0.95):
    l = math.dist(p, q) * k; n = max(4, round(l / 0.5)); out = []
    for i in range(1, n): t = i / n; h = (2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t); out.append(tuple(h[0] * p[e] + h[1] * l * a[e] + h[2] * q[e] + h[3] * l * b[e] for e in (0, 1)))
    return out


down, up = (0, 1), (0, -1); X = 71.6; I1 = arc(IS, IR, 180, 34 - 360); way = lambda P: (lambda d: (d[0] / math.hypot(*d), d[1] / math.hypot(*d)))((P[-1][0] - P[-2][0], P[-1][1] - P[-2][1]))
PATH = [(6, -4.6), *join((6, -4.6), down, GATES[0], down), GATES[0], *join(GATES[0], down, GATES[1], down), GATES[1], *join(GATES[1], down, GATES[2], down), GATES[2], *join(GATES[2], down, I1[0], down), *I1, *join(I1[-1], way(I1), (A_[0] + ER, A_[1]), up, 1.05),
        *arc(A_, ER, 0, -X), *arc(B_, ER, 180 - X, 360 + X), *arc(A_, ER, X - 180, -360 - X), *arc(B_, ER, 180 - X, 180), *join((B_[0] - ER, B_[1]), up, (H_[0] + HR, H_[1] + 2), up), *arc(H_, HR, 0, -180), *join((FIN, H_[1]), down, (FIN, 14.0), down), (FIN, 14.0)]


def even(P, step=1.2):
    s = [0.0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + math.dist(a, b))
    n = round(s[-1] / step); out, j = [], 0
    for i in range(n + 1):
        t = s[-1] * i / n
        while j < len(P) - 2 and s[j + 1] < t: j += 1
        e = (t - s[j]) / max(1e-6, s[j + 1] - s[j]); out.append((P[j][0] + (P[j + 1][0] - P[j][0]) * e, P[j][1] + (P[j + 1][1] - P[j][1]) * e))
    return out


def smooth(V, k): return [sum(V[max(0, min(len(V) - 1, i + j))] for j in range(-k, k + 1)) / (2 * k + 1) for i in range(len(V))]


def rub(pts, f, w):
    """One tyre's mark along points (u, v): f how much of the ground's light is left at each, w its breadth there."""
    prev, s = None, 0.6
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; du, dv = b[0] - a[0], b[1] - a[1]; l = math.hypot(du, dv) or 1
        if i: s += math.dist(p, pts[i - 1])
        r = [(lambda q: (*L.S.uv(q), M.ground(*q) + 0.03))(at(p[0] - dv / l * w[i] / 2 * e, p[1] + du / l * w[i] / 2 * e)) for e in (-1, 1)]; c = (f[i], f[i], min(1.0, f[i] * 1.04))
        if prev: L.raw('skid', [prev[0][0], prev[0][1], r[1], r[0]], [prev[2], prev[2], c, c], [(0, prev[1]), (1, prev[1]), (1, s), (0, s)])
        prev = (r, s, c)


def slide(P, side, off=0.0, seed=0.0, dark=0.5, start=0.0, stop=0.0, front=True, lock=0.62, low=0.0):
    """The marks of a car driven sideways along P: its tail hangs out of each bend, its driven tyres draw broad and dark where it slides and nothing where it rolls (low: how much is left there all the same);
    start: metres of wheelspin off the line, stop: metres of braking at the end."""
    P = even([(q[0], q[1]) for q in P]); n = len(P); d = [(lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0]))(P[max(0, i - 1)], P[min(n - 1, i + 1)]) for i in range(n)]
    for i in range(1, n):
        while d[i] - d[i - 1] > math.pi: d[i] -= 2 * math.pi
        while d[i] - d[i - 1] < -math.pi: d[i] += 2 * math.pi
    k = smooth([(d[min(n - 1, i + 1)] - d[max(0, i - 1)]) / 2.4 for i in range(n)], 2); b = [lock * math.tanh(q / 0.14) for q in k]; b = smooth([b[min(n - 1, i + 2)] for i in range(n)], 2); R = [[], [], [], []]
    P = [(p[0] - math.sin(d[i]) * (off + 0.35 * math.sin(i * 0.11 + seed * 2.7) + 0.16 * math.sin(i * 0.31 + seed)), p[1] + math.cos(d[i]) * (off + 0.35 * math.sin(i * 0.11 + seed * 2.7) + 0.16 * math.sin(i * 0.31 + seed))) for i, p in enumerate(P)]
    for i, p in enumerate(P):
        a = d[i] + b[i]; f = (math.cos(a), math.sin(a)); s = i * 1.2; e = max(0.0, min(1.0, (abs(b[i]) - 0.05) / 0.36)); go = max(0.0, 1 - s / start) if start else 0.0; br = max(0.0, 1 - ((n - 1 - i) * 1.2) / stop) if stop else 0.0
        for j, (x, y) in enumerate(((-1.25, -0.74), (-1.25, 0.74), (1.25, -0.72), (1.25, 0.72))):
            q = max(e, low * (0.75 + 0.25 * math.sin(i * 0.37 + seed)), go ** 0.5, min(1, br * 2)) if j < 2 else min(1, br * 2) * 0.7; q *= 1.0 if j % 2 == (b[i] > 0) else 0.86
            R[j].append(((side * (p[0] + f[0] * x - f[1] * y), p[1] + f[1] * x + f[0] * y), 1 - (1 - dark) * q * (0.85 + 0.15 * math.sin(i * 0.23 + seed + j)), 0.19 + 0.17 * abs(math.sin(b[i])) * (j < 2), q))
    for j in range(4 if front else 2):
        run = []
        for q in [*R[j], None]:
            if q and q[3] > 0.07: run.append(q); continue
            if len(run) > 3: rub([g[0] for g in run], [1.0 if e in (0, len(run) - 1) and not (start and run is not None and e == 0 and run[0][3] > 0.9) else g[1] for e, g in enumerate(run)], [g[2] for g in run])
            run = []


for s in (-1, 1):
    sd = 1.7 * s; slide(PATH, s, 0.0, sd, 0.5, 13, 8, low=0.42); slide(PATH, s, 0.45 * s, sd + 3.1, 0.56, 11, 6, front=False, low=0.12)
    slide(arc(IS, IR + 0.7, 160, -470), s, 0.0, sd + 5, 0.56, front=False); slide([(25.6, 9.0), (25.6, 5.0), *arc(H_, HR + 0.4, 0, -190)], s, 0.2, sd + 7, 0.5, front=False, lock=0.8); slide(arc(B_, ER + 0.5, 120, 420), s, 0.0, sd + 8, 0.6, front=False)
# (rubber lies as a grey shine where everybody slides)
for s in (-1, 1):
    for P, w in ((arc(IS, IR, 180, -185), 3.0), (arc(A_, ER, 0, -360), 2.6), (arc(B_, ER, 0, 360), 2.6), (arc(H_, HR, 20, -200), 2.6), ([(6, -5 + i) for i in range(12)], 2.6)): P = even(P, 2.6); rub([(s * p[0], p[1]) for p in P], [0.84] * len(P), [w] * len(P))

# (one of them lost it on the way to the eight: round and round, tail first into the barrier, which has been leaking since)
R = [[], [], [], []]
for i in range(41):
    t = i / 40; a = -0.9 + 9.3 * t * t * (3 - 2 * t); c = (27.6 + 14.2 * t, 50.4 - 13.2 * t - 2.4 * math.sin(math.pi * t)); f = (math.cos(a), math.sin(a)); [R[j].append((c[0] + f[0] * x - f[1] * y, c[1] + f[1] * x + f[0] * y)) for j, (x, y) in enumerate(((-1.25, -0.74), (-1.25, 0.74), (1.25, -0.72), (1.25, 0.72)))]
for j in range(4): rub(R[j], [1 - min(1.0, i / 7) * (0.46 if j < 2 else 0.34) * (0.8 + 0.2 * math.sin(i * 0.8 + j)) for i in range(41)], [0.2 + 0.08 * math.sin(i * 0.55 + j) for i in range(41)])
for c, k in (((42.6, 36.6), 1.0), ((41.4, 37.9), 0.62)): z = [(c[0] + k * e * math.cos(t), c[1] + k * 0.8 * e * math.sin(t)) for i in range(12) for t in (math.pi * i / 6,) for e in (1.5 + 0.5 * noise(i, k),)]; [L.raw('skid', [(*L.S.uv(at(*q)), gy(*q) + 0.028) for q in (c, z[i], z[(i + 1) % 12])], [(0.62, 0.62, 0.68), (0.8, 0.8, 0.85), (0.8, 0.8, 0.85)], [(0.5, 3), (0.5, 3), (0.5, 3)]) for i in range(12)]

# ---- what marks the way: gates, the ring of cones, the eight's two rings, the hairpin's tyres, the finish; clipping posts at the bends' insides, pink west, cyan east. Nothing of it is solid
def post(u, v, deg, col):
    """A clipping post: a soft pole on a rubber foot, a pennant from it; it gives way."""
    T = L.T(*at(u, v), D + deg); f = T.small(); y = L.gy(T); hold(0.45); f.lathe('paint', 0, 0, [(0.2, y + 0.01), (0.17, y + 0.07)], RUBBER, 8); T.lathe('paint', 0, 0, [(0.05, y + 0.06), (0.05, y + 0.5)], WHITE, 6, cap=False); T.lathe('paint', 0, 0, [(0.05, y + 0.5), (0.05, y + 0.78)], col, 6, cap=False); T.lathe('paint', 0, 0, [(0.05, y + 0.78), (0.04, y + 1.4)], WHITE, 6)
    for s in (-1, 1): T.face('sheet', [(0.05, 0, y + 0.86), (0.62, 0.05, y + 1.1), (0.05, 0, y + 1.36)], col, (0, s, 0))
    hold(1.0)


for s in (-1, 1):
    c = POST[s]
    for i, (u, v) in enumerate(GATES): q = (-1 if i == 1 else 1); cone(s * (u - 2.0), v); cone(s * (u + 2.0), v); cone(s * (u + 2.0 * q), v + 1.1)
    for p, r, n in ((IS, 2.6, 9), (A_, 1.5, 4), (B_, 1.5, 4)): [cone(s * (p[0] + a), p[1] + b) for a, b in ring(r, n, 0.3)]
    for p, n, a in ((IS, 6, 0.0), (H_, 5, 0.5)):
        for i, (u, v) in enumerate([(0, 0), *ring(0.66, n, a)]): hold(0.4); tyre(F, s * (p[0] + u), p[1] + v, gy(s * (p[0] + u), p[1] + v), top=(c, WHITE)[(i + n) % 2]); hold(1.0)
        hold(0.4); tyre(F, s * p[0], p[1], gy(s * p[0], p[1]) + 0.2, top=c); hold(1.0)
    for u, v, d in ((*A_, 0), (*B_, 180), (H_[0], H_[1] - 1.25, 0), (GATES[1][0] - 2.0, GATES[1][1] + 0.5, 90), (GATES[0][0] + 2.0, GATES[0][1] + 0.5, -90), (GATES[2][0] + 2.0, GATES[2][1] + 0.5, -90), (IS[0], IS[1] - 0.95, 120)): post(s * u, v, d * s, c)
    for v in (8.5, 14.5): cone(s * (FIN - 1.6), v); cone(s * (FIN + 1.6), v)
    L.lane([at(s * (FIN - 1.6), 8.5), at(s * (FIN - 1.6), 14.5), at(s * (FIN + 1.6), 14.5), at(s * (FIN + 1.6), 8.5)], 0.12, 0xe9dff0)
    for i in range(10):
        for j in range(2): u0 = s * (FIN - 1.6 + 0.32 * i); u1 = u0 + s * 0.32; v0 = 7.86 + 0.32 * j; F.face('paint', [(u0, v0, gy(u0, v0) + 0.022), (u1, v0, gy(u1, v0) + 0.022), (u1, v0 + 0.32, gy(u1, v0 + 0.32) + 0.022), (u0, v0 + 0.32, gy(u0, v0 + 0.32) + 0.022)], 0xece6f2 if (i + j) % 2 else 0x4b4757, (0, 0, 1))
    L.lane([at(s * 4.4, -1.9), at(s * 4.4, -7.3), at(s * 7.6, -7.3), at(s * 7.6, -1.9), at(s * 4.4, -1.9)], 0.12, 0xe9dff0); L.lane([at(s * 4.4, -2.25), at(s * 7.6, -2.25)], 0.1, mixed(c, WHITE, 0.5))
for s in (-1, 1):                                                   # (chalk arrows along the way, a lane's own pastel)
    P, i = even([(q[0], q[1]) for q in PATH], 0.5), 0
    for g0 in ((6.3, 2.0), (7.4, 16.0), (7.5, 28.0), (7.9, 42.0), (16.4, 55.6), (25.0, 47.0), (29.5, 48.0), (40.4, 29.0), (33.0, 21.2), (25.6, 14.0), (33.0, 6.0), (40.4, 13.4), (25.6, 7.0), (20.5, -2.5)):
        i = min(range(i, len(P) - 2), key=lambda e: math.dist(P[e], g0) + 0.004 * (e - i)); (a, b), (c, d) = P[i], P[i + 2]; l = math.dist(P[i], P[i + 2]); n, t = (-(d - b) / l, (c - a) / l), ((c - a) / l, (d - b) / l); q = lambda e, o: (lambda h: (*h, gy(*h) + 0.02))((s * (a + t[0] * e + n[0] * o), b + t[1] * e + n[1] * o))
        for o in (-1, 1): F.face('paint', [q(1.3, 0), q(0.75, 0), q(-0.25, 1.0 * o), q(0.3, 1.0 * o)], mixed(POST[s], WHITE, 0.25), (0, 0, 1))
L.lane([at(0, 13), at(0, 43)], 0.12, 0xe9dff0, 1.5); [cone(0, v, 0xf0c23e) for v in (15, 24, 33)]
for i in range(110):                                                # (crumbs of rubber, thrown to the bends' outsides)
    p, r = ((IS, IR), (A_, ER), (B_, ER), (H_, HR))[i % 4]; t = 6.28 * noise(i, 3); e = r + 1.4 + 2.2 * noise(i, 5) ** 2; u, v = (1, -1)[i // 4 % 2] * (p[0] + e * math.cos(t)), p[1] + e * math.sin(t); q = 0.05 + 0.07 * noise(i, 7); y = gy(u, v) + 0.02; F.face('paint', [(u - q, v, y), (u + q * 0.4, v - q * 0.6, y), (u + q, v + q * 0.5, y + 0.015)], 0x3a3a42, (0, 0, 1))

# ---- the edge: barriers full of water, tyres before them where a car comes out of a bend
for s in (-1, 1):
    barrier([(s * 13.6, -8.4), (s * 44.4, -8.4)], start=int(s > 0)); barrier([(s * 47.4, -5.0), (s * 47.4, 27.4)]); barrier([(46.0, 31.2), (43.7, 34.8)] if s > 0 else [(-46.0, 31.2), (-29.8, 56.4)]); barrier([(s * 26.2, 59.6), (s * 7.6, 62.4)])
    for i, (u, v, n) in enumerate(((45.6, -6.8, 3), (46.4, -6.2, 2), (46.9, 29.0, 3), (46.6, 29.9, 2), (28.3, 57.4, 3), (27.6, 58.0, 2), (19.1, -7.6, 3), (22.2, -7.5, 2), (13.6, 60.6, 3), (18.6, 59.9, 2), (39.7, 39.3, 3), (46.5, 13.0, 2))): stack(s * u, v, n, (WHITE, 0xd9584f)[i % 2])

barrier([(44.9, 35.4), (43.0, 38.5)]); barrier([(41.0, 39.0), (29.8, 56.4)], start=1)


# ================================================================ the start: a gate of scaffolding tubes over both lanes, the judges' box in its middle, a clock over each lane, a horseshoe over it all
GIRD, g = 0xc3c7cd, max(gy(u, 0) for u in (-10.4, 0, 10.4)); rod = lambda T, a, b, r=0.018, col=GIRD: T.tube('metal', [a, b], r, dim(col, 0.9), 3)
def girder(T, p, q, w=0.36, h=0.5, every=0.9):
    """Four tubes and the zigzag between them: upright, or level along u, h high."""
    up = abs(q[2] - p[2]) > 1; l = (q[2] - p[2]) if up else (q[0] - p[0]); n = max(2, round(abs(l) / every)); X = lambda t, a, b: (p[0] + a * w / 2, p[1] + b * w / 2, p[2] + l * t) if up else (p[0] + l * t, p[1] + a * w / 2, p[2] + (b + 1) / 2 * h); f = T.small()
    for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1)): T.bar('metal', X(0, a, b), X(1, a, b), 0.05, 0.05, GIRD, 'az')
    for i in range(n):
        for a, b, c, d in ((-1, -1, -1, 1), (1, -1, 1, 1), *(((-1, -1, 1, -1), (-1, 1, 1, 1)) if up else ((-1, -1, 1, -1),))): (a, b), (c, d) = ((a, b), (c, d)) if i % 2 else ((c, d), (a, b)); rod(f, X(i / n, a, b), X((i + 1) / n, c, d))


hold(0.7); a, b, dk, rf = 1.5, 1.3, g + 4.4, g + 6.7
for s in (-1, 1):
    girder(C, (s * 10.4, 0, gy(s * 10.4, 0)), (s * 10.4, 0, g + 5.4)); girder(C, (s * a, 0, g + 4.85), (s * 10.22, 0, g + 4.85)); y = gy(s * 10.4, 0); C.box('metal', s * 10.4 - 0.55, s * 10.4 + 0.55, -0.55, 0.55, y - 0.05, y + 0.04, STEEL); L.solid(C, s * 10.4 - 0.55, s * 10.4 + 0.55, -1.0, 1.0, g + 5.4)
    for e in (-1, 1): C.box('concrete', s * 10.4 - 0.5, s * 10.4 + 0.5, e * 0.74 - 0.24, e * 0.74 + 0.24, y - 0.05, y + 0.5, dim(0xaaa69e, 0.95 + 0.06 * e)); rod(C, (s * 10.4, e * 0.74, y + 0.5), (s * 10.4, e * 0.12, y + 2.6), 0.024)
    for e in (-1, 1):                                               # (the box's tubes, its rails and braces, a block of concrete at each foot)
        y = gy(s * a, e * b); C.bar('metal', (s * a, e * b, y - 0.05), (s * a, e * b, rf), 0.06, 0.06, GIRD, 'az'); C.box('concrete', s * a - 0.3, s * a + 0.3, e * b - 0.3, e * b + 0.3, y - 0.05, y + 0.42, 0xaaa69e); rod(C, (s * a, -e * b, g + 0.5), (s * a, e * b, dk), 0.022)
        rod(C, (-s * a, e * b, g + 0.5), (s * a, e * b, dk), 0.022)
    for e in (g + 2.3, dk + 0.5, dk + 1.0): C.bar('metal', (s * a, -b, e), (s * a, b, e), 0.05, 0.05, GIRD, 'az'); C.bar('metal', (-a, s * b, e), (a, s * b, e), 0.05, 0.05, GIRD, 'az')
    hold(0.55); C.face('sheet', [(-a, s * (b + 0.04), dk - 0.12), (a, s * (b + 0.04), dk - 0.12), (a, s * (b + 0.04), dk + 1.02), (-a, s * (b + 0.04), dk + 1.02)], lambda u, v, y: mixed(0x8d6fb8, PINK, 0.25 + 0.5 * (y - dk)), (0, s, 0)); C.face('sheet', [(s * (a + 0.04), -b, dk - 0.12), (s * (a + 0.04), b, dk - 0.12), (s * (a + 0.04), b, dk + 1.02), (s * (a + 0.04), -b, dk + 1.02)], lambda u, v, y: mixed(0x8d6fb8, PINK, 0.25 + 0.5 * (y - dk)), (s, 0, 0)); hold(0.7)
    L.word(L.T(*at(0, 0), S_ if s > 0 else N_).small(), 0, b + 0.055, dk + 0.28, 'TUOMARIT', 0.36, WHITE, font='slant', keep=0.5)
for i in range(4): C.box('wood', -a, a, -b + 0.65 * i + 0.01, -b + 0.65 * i + 0.64, dk - 0.05, dk, dim(WOOD, 0.9 + 0.15 * noise(i, 2)), '')
C.box('sheet', -a - 0.2, a + 0.2, -b - 0.2, b + 0.2, rf, rf + 0.07, CLOTH, ''); hold(0.2); F.box('lamp', -1.1, 1.1, -0.04, 0.04, rf - 0.1, rf - 0.04, WARM, 't', True); hold(0.7); F.box('wood', -a + 0.1, a - 0.1, 0.55, 0.95, dk + 0.72, dk + 0.76, WOOD, 'b'); L.solid(C, -a - 0.1, a + 0.1, -b - 0.1, b + 0.1, rf)
for u in (-0.8, 0.0, 0.8): F.box('paint', u - 0.2, u + 0.2, -0.25, 0.13, dk + 0.42, dk + 0.46, 0x5f9ea8, 'b'); F.box('paint', u - 0.2, u + 0.2, -0.3, -0.26, dk + 0.46, dk + 0.95, 0x5f9ea8, 'b'); F.box('metal', u - 0.17, u + 0.17, 0.7, 0.73, dk + 0.76, dk + 0.98, DARK, 'b'); [rod(F, (u + 0.17 * e, -0.2, dk), (u + 0.17 * e, 0.1, dk + 0.42), 0.012) for e in (-1, 1)]
[rod(C, (e * 0.22 - 1.05, b + 0.95, gy(-1.05, b + 0.95)), (e * 0.22 - 1.05, b + 0.06, dk + 1.0), 0.025) for e in (-1, 1)]; [rod(F, (-1.27, b + 0.95 - 0.89 * t, g + (dk + 1 - g) * t), (-0.83, b + 0.95 - 0.89 * t, g + (dk + 1 - g) * t), 0.014) for t in (i / 13 for i in range(1, 12))]; hold(1.0)
for s, k in ((-1, '47.82'), (1, '48.06')):                          # (the clocks: a lane's colour each, read from the grid and from the course)
    c = POST[s]; hold(0.5); C.box('metal', s * 6 - 1.75, s * 6 + 1.75, -0.2, 0.2, g + 5.45, g + 6.75, CLOTH, ''); [C.box('metal', s * 6 + e * 1.3 - 0.05, s * 6 + e * 1.3 + 0.05, -0.05, 0.05, g + 5.3, g + 5.5, STEEL, 'bt') for e in (-1, 1)]; hold(1.0)
    for d, e in ((S_, 1), (N_, -1)): T = L.T(*at(s * 6, 0), d); clock(T, 0.215, g + 5.6, k, 0.74, c); L.word(T.small(), 0, 0.215, g + 6.47, 'KUJA ' + ('1' if s < 0 else '2'), 0.17, WHITE, 'lamp', lit=True, keep=0.2); L.tube(T, [(-1.7, 0.215, g + 5.5), (1.7, 0.215, g + 5.5)], c); L.halo(T, 0, 0.23, g + 6.1, 2.6, 1.3, c, 0.16)
    L.tube(C, [(s * 2.0, 0, g + 4.82), (s * 10.0, 0, g + 4.82)], c, 0.03); L.pool(*at(s * 6, 0), 2.6, c, 0.34, 12, 1.5, D)
hold(0.5); C.box('metal', -3.95, 3.95, -0.09, 0.09, rf + 0.68, rf + 1.9, 0x2b2a3a, ''); [C.bar('metal', (e * 3.2, 0, g + 5.35), (e * 3.2, 0, rf + 0.7), 0.07, 0.07, GIRD, 'az') for e in (-1, 1)]; [C.bar('metal', (e * 1.2, 0, rf), (e * 1.2, 0, rf + 0.7), 0.07, 0.07, GIRD, 'az') for e in (-1, 1)]; hold(1.0)
T = L.T(*at(0, 0), N_); L.neon(T, 0, 0.1, rf + 0.93, 'HEVOSVOIMIA', 0.74, PINK, halo=0.14, solid=0x8a3a6c); L.word(C, 0, 0.1, rf + 0.93, 'HEVOSVOIMIA', 0.74, PINK, 'lamp', lit=True, keep=0.25); L.halo(C, 0, 0.11, rf + 1.3, 4.6, 1.2, PINK, 0.18)
shoe = lambda r, t, w=0: (lambda q: ((r + w) * 0.9 * math.cos(q) * (1 - 0.14 * max(0, math.sin(q))), rf + 3.3 + (r + w) * 1.12 * math.sin(q)))(math.radians(130 + 280 * t)); m = 16          # (the horseshoe, its ends up so that the luck stays in)
for s in (-1, 1):
    hold(0.5)
    for i in range(m): (p, q), (x, y), (z, w), (c, d) = shoe(1.36, i / m), shoe(1.36, (i + 1) / m), shoe(0.92, (i + 1) / m), shoe(0.92, i / m); C.face('metal', [(p, s * 0.05, q), (x, s * 0.05, y), (z, s * 0.05, w), (c, s * 0.05, d)], 0x3a3550, (0, s, 0))
    hold(0.2)
    for i in range(8): p, q = shoe(1.14, 0.1 + 0.8 * i / 7); F.box('lamp', p - 0.055, p + 0.055, *sorted((s * 0.05, s * 0.075)), q - 0.055, q + 0.055, CYAN, 'n' if s > 0 else 's', True)
    hold(1.0); L.halo(L.T(*at(0, 0), S_ if s > 0 else N_), 0, 0.12, rf + 3.3, 2.5, 2.5, PINK, 0.12)
P = [shoe(1.4, i / m) for i in range(m + 1)] + [shoe(0.88, 1 - i / m) for i in range(m + 1)]; L.tube(C, [(p[0], 0, p[1]) for p in P + P[:1]], PINK, 0.035, 4); [C.bar('metal', (e * 0.5, 0, rf + 1.9), (e * 0.5, 0, rf + 2.08), 0.07, 0.07, GIRD, 'az') for e in (-1, 1)]
barrier([(-1.9, -2.7), (0, -4.5)]); barrier([(0.12, -4.5), (1.9, -2.7)], start=1); stack(-1.95, 1.9, 3, WHITE); stack(1.95, 1.9, 3, 0xd9584f)

# ---- the light tree on the line between the lanes: amber, amber, amber, green; tyres round its foot
T = L.T(*at(0, 8.5), N_); f = T.small(); y = L.gy(T); hold(0.5); T.box('metal', -0.07, 0.07, -0.07, 0.07, y, y + 2.75, DARK, 'b'); T.box('metal', -0.42, 0.42, -0.06, 0.06, y + 0.75, y + 2.7, 0x26262e, '')
for i, (c, r) in enumerate(((WHITE, 0.055), (AMBER, 0.12), (AMBER, 0.12), (AMBER, 0.12), (0x7dff9a, 0.13), (RED, 0.1))):
    q = y + 2.52 - i * 0.31
    for s in (-1, 1): on = i in (0, 4) or (i == 3 and s < 0); hold(0.2); f.face('lamp' if on else 'metal', [(s * 0.22 + r * math.cos(math.pi * j / 4), 0.075, q + r * math.sin(math.pi * j / 4)) for j in range(8)], c if on else mixed(c, 0x26262e, 0.62), (0, 1, 0), on); hold(0.5); f.box('metal', s * 0.22 - r, s * 0.22 + r, 0.06, 0.2, q + r, q + r + 0.02, DARK, 'n')
hold(1.0); L.halo(T, 0, 0.09, y + 1.4, 0.9, 0.7, 0x7dff9a, 0.2); L.post(T, 0, 0, 0.35, 2.7)
for i, (u, v) in enumerate(ring(0.62, 5, 0.6)): hold(0.4); tyre(C, u, 8.5 + v, gy(u, 8.5 + v), top=(PINK, WHITE, CYAN, WHITE, AMBER)[i]); hold(1.0)
# ---- the car park's own lamp stands on the line at v 47.5: a ring of barriers round its foot
barrier([(2.5 * math.cos(math.pi * i / 4 + 0.39), 47.5 + 2.5 * math.sin(math.pi * i / 4 + 0.39)) for i in range(9)])


# ================================================================ the paddock along the north side
def seat(T, u, v, y, col):
    """A folding chair looking along +v, a light one."""
    f = T.small(); hold(0.5)
    for s in (-1, 1): f.face('sheet', [(u - 0.26, v + 0.22, y + 0.44), (u + 0.26, v + 0.22, y + 0.44), (u + 0.26, v - 0.2, y + 0.38), (u - 0.26, v - 0.2, y + 0.38)], col, (0, 0, s)); f.face('sheet', [(u - 0.26, v - 0.2, y + 0.38), (u + 0.26, v - 0.2, y + 0.38), (u + 0.26, v - 0.36, y + 0.9), (u - 0.26, v - 0.36, y + 0.9)], dim(col, 0.9), (0, s, 0)); [rod(f, (u + s * 0.26, v + 0.25 * e, y), (u + s * 0.26, v - 0.27 * e, y + 0.58), 0.012, 0x6b6c75) for e in (-1, 1)]
    hold(1.0)


def bottle(u, v):
    """A fire extinguisher set ready."""
    y = gy(u, v); hold(0.35); F.lathe('paint', u, v, [(0.085, y), (0.085, y + 0.42), (0.03, y + 0.5)], 0xd8352c, 7); hold(1.0); F.box('metal', u - 0.03, u + 0.09, v - 0.02, v + 0.02, y + 0.5, y + 0.55, DARK, 'b')


def bulbs(pts, h, sag=0.5, posts=True, cols=(WARM, WARM, 0xffc2d8, WARM, 0xbdf3f2), glow=0.13):
    def one(p, i, d): hold(0.2); L.f.lathe('lamp', p[0], p[1], [(0.0, p[2] - 0.2), (0.055, p[2] - 0.11), (0.0, p[2] - 0.02)], cols[i % len(cols)], 4, cap=False); hold(1.0)
    q = [at(*p[:2]) + tuple(p[2:]) for p in pts]; L._line(q, h, sag, posts, 1.05, one); [L.pool((p[0] + r[0]) / 2, (p[1] + r[1]) / 2, 2.5, WARM, glow, 10, max(1, math.dist(p[:2], r[:2]) / 4.5), math.degrees(math.atan2(r[1] - p[1], r[0] - p[0]))) for p, r in zip(q, q[1:]) if glow]


def carrier(u, v, deg, ramps=True):
    """A twin-axle car trailer, its drawbar to +u (a car stands on it by the list of parked cars, lift 0.55)."""
    T = L.T(*at(u, v), D + deg); f = T.small(); y = L.gy(T); q = y + 0.52; hold(0.6)
    for s in (-1, 1):
        T.box('metal', -2.7, 2.7, s * 0.42, s * 0.95, q - 0.05, q, 0x9aa1a8, ''); T.box('metal', -2.7, 2.7, s * 0.95, s * 1.02, q - 0.12, q + 0.06, CLOTH, ''); T.box('paint', -0.95, 0.6, s * 1.03, s * 1.28, y + 0.63, y + 0.66, CLOTH, ''); f.bar('metal', (2.7, s * 0.7, q - 0.08), (3.9, 0, q - 0.1), 0.08, 0.08, CLOTH, 'az'); hold(0.2); f.box('lamp', -2.72, -2.7, s * 0.85 - 0.1, s * 0.85 + 0.1, q - 0.1, q - 0.02, RED, 'e', True); hold(0.6)
        for e in (-0.55, 0.2): f.tube('paint', [(e, s * 1.06, y + 0.3), (e, s * 1.24, y + 0.3)], 0.3, RUBBER, 12); f.face('paint', [(e + 0.3 * math.cos(math.pi * i / 6), s * 1.24, y + 0.3 + 0.3 * math.sin(math.pi * i / 6)) for i in range(12)], RUBBER, (0, s, 0)); f.face('metal', [(e + 0.18 * math.cos(math.pi * i / 4), s * 1.245, y + 0.3 + 0.18 * math.sin(math.pi * i / 4)) for i in range(8)], 0xc9ccd2, (0, s, 0))
        if ramps: f.bar('metal', (-2.7, s * 0.68, q - 0.03), (-4.3, s * 0.68, L.gy(T, -4.3, s * 0.68) + 0.03), 0.4, 0.05, 0x9aa1a8)
    for i in range(4): f.box('metal', -2.7 + 1.76 * i, -2.6 + 1.76 * i, -0.95, 0.95, q - 0.13, q - 0.05, CLOTH, '')
    f.box('paint', 2.3, 2.65, -0.3, 0.3, q, q + 0.3, 0xc8453e); f.lathe('metal', 3.7, 0.14, [(0.09, y), (0.03, y + 0.06), (0.03, y + 0.72)], STEEL, 6); hold(1.0); L.solid(T, -2.7, 2.7, -1.05, 1.05, q + 0.05)


# ---- three teams and their cars, a fourth with a bare shell on stands; what was put down when the drivers were called
for u, n, c, t, car in ((-21.4, 'LUISU', 0xd98a5a, 0x55506e, 'e36d #ef5a1e'), (-28.4, 'TIILI', 0xa85a5e, 0x57404f, 'v940d #f3f1ec'), (-35.4, 'KIERTO', 0x8fcfc4, 0x4f6f8a, 'rx7d #f2b41c'), (-42.4, 'PUKKI', 0x9a88c0, 0x6a5a96, None)):
    L.tent(*at(u, -23), S_, 4.5, 6.0, c, t, name=n, floor=0x5a5c66 if car else None); car and L.car(*at(u + 0.1, -22.1), S_ + (4 if n == 'TIILI' else -3), car)


def shell(u, v, deg):
    """A race car being built: two doors and no doors, no wheels, no bonnet, its cage and engine to be seen, on four stands; nose to +u."""
    from shapely.geometry import Polygon
    from shapely import constrained_delaunay_triangles as cut
    T = L.T(*at(u, v), D + deg); f = T.small(); z = L.gy(T); y = z + 0.5; col = 0xe9e4ea; half = lambda e: 0.8 if e < 0.66 else 0.8 - (e - 0.66) * 0.46; arc_ = lambda c: [(c + 0.37 * math.cos(math.pi * i / 6), 0.02 + 0.37 * math.sin(math.pi * i / 6)) for i in range(6, -1, -1)]
    side = Polygon([(-2.0, 0.16), *arc_(-1.26), *arc_(1.3), (2.02, 0.12), (2.08, 0.5), (0.98, 0.64), (0.34, 1.12), (-0.7, 1.14), (-1.34, 0.76), (-2.02, 0.72)]).difference(Polygon([(0.78, 0.1), (0.8, 0.66), (0.28, 1.04), (-0.22, 1.05), (-0.26, 0.1)])).difference(Polygon([(-0.36, 0.7), (-0.36, 1.05), (-0.66, 1.05), (-1.1, 0.75)])); hold(0.5)
    for q in cut(side).geoms:
        for s in (-1, 1): P = [(p[0], s * half(p[1]), y + p[1]) for p in list(q.exterior.coords)[:3]]; T.face('paint', P, lambda a, b, e: mixed(col, 0x8f8a94, 0.5 if e < y + 0.14 else 0), (0, s, 0.1)); f.face('paint', [(a, b - s * 0.012, e) for a, b, e in P], 0x8b8794, (0, -s, 0))
    for A, B, w0, w1, c, o in (((0.34, 1.12), (-0.7, 1.14), 0.59, 0.58, col, (0, 0, 1)), ((-1.34, 0.76), (-2.02, 0.72), 0.75, 0.76, col, (0, 0, 1)), ((2.08, 0.5), (1.86, 0.53), 0.79, 0.79, col, (0, 0, 1)), ((2.02, 0.12), (2.08, 0.5), 0.8, 0.79, dim(col, 0.93), (1, 0, 0)), ((-2.0, 0.16), (-2.02, 0.72), 0.8, 0.76, dim(col, 0.9), (-1, 0, 0)), ((0.98, 0.08), (0.98, 0.64), 0.79, 0.79, 0x8b8794, (1, 0, 0))): T.face('paint', [(A[0], -w0, y + A[1]), (B[0], -w1, y + B[1]), (B[0], w1, y + B[1]), (A[0], w0, y + A[1])], c, o)
    for q in (-0.58, 0.58): f.face('paint', [(2.075, q + 0.13 * math.cos(math.pi * i / 5), y + 0.36 + 0.12 * math.sin(math.pi * i / 5)) for i in range(10)], 0x17171c, (1, 0, 0))
    f.face('metal', [(2.06, -0.4, y + 0.24), (2.06, 0.4, y + 0.24), (2.072, 0.4, y + 0.44), (2.072, -0.4, y + 0.44)], 0xc3c7cd, (1, 0, 0)); T.box('paint', -1.9, 1.95, -0.6, 0.6, y + 0.04, y + 0.08, 0x77737f, ''); f.face('paint', [(0.34, -0.57, y + 1.1), (-0.7, -0.57, y + 1.12), (-0.7, 0.57, y + 1.12), (0.34, 0.57, y + 1.1)], 0x8b8794, (0, 0, -1)); hold(0.25)
    for s in (-1, 1): f.tube('paint', [(-0.3, s * 0.64, y + 0.1), (-0.3, s * 0.57, y + 1.05), (0.3, s * 0.55, y + 1.04), (0.84, s * 0.66, y + 0.6), (0.84, s * 0.68, y + 0.1)], 0.024, PINK, 5); f.tube('paint', [(-0.3, s * 0.6, y + 0.98), (-1.25, s * 0.5, y + 0.3)], 0.022, PINK, 5); f.tube('paint', [(-0.3, s * 0.64, y + 0.2), (0.8, s * 0.68, y + 0.52)], 0.022, PINK, 5)
    f.tube('paint', [(-0.3, -0.57, y + 1.05), (-0.3, 0.57, y + 1.05)], 0.024, PINK, 5); f.tube('paint', [(-0.3, -0.64, y + 0.1), (-0.3, 0.57, y + 1.02)], 0.022, PINK, 5); hold(0.5); f.box('paint', -0.1, 0.32, -0.58, -0.12, y + 0.12, y + 0.3, 0x39508a, ''); f.bar('paint', (-0.06, -0.35, y + 0.28), (-0.24, -0.35, y + 0.95), 0.46, 0.1, 0x39508a)          # (cage and bucket seat)
    f.box('metal', 1.1, 1.72, -0.2, 0.2, y + 0.14, y + 0.44, 0x9aa1a8, 'b'); f.box('paint', 1.12, 1.7, -0.12, 0.12, y + 0.44, y + 0.53, 0xd8453f, 'b'); [f.tube('metal', [(1.2 + 0.15 * i, 0.2, y + 0.38), (1.2 + 0.15 * i, 0.38, y + 0.34), (1.05, 0.5, y + 0.12)], 0.025, 0xb89a80, 4) for i in range(4)]; f.box('metal', 1.8, 1.88, -0.6, 0.6, y + 0.12, y + 0.44, 0xb9bdc3, 'b')
    for e in (-1.26, 1.3):
        for s in (-1, 1): f.tube('metal', [(e, s * 0.6, y - 0.02), (e, s * 0.66, y - 0.02)], 0.15, 0xb9bdc3, 12); f.face('metal', [(e + 0.15 * math.cos(math.pi * i / 6), s * 0.66, y - 0.02 + 0.15 * math.sin(math.pi * i / 6)) for i in range(12)], 0xc9ccd2, (0, s, 0)); f.box('paint', e - 0.16, e - 0.06, s * 0.57, s * 0.69, y - 0.09, y + 0.07, 0xe5503f, ''); f.tube('paint', [(e, s * 0.52, y), (e, s * 0.5, y + 0.34)], 0.05, CYAN, 6)          # (discs, their calipers, the springs)
    for e in (-0.72, 0.78):
        for s in (-1, 1): f.tube('metal', [(e, s * 0.62, z + 0.2), (e, s * 0.62, y + 0.05)], 0.03, STEEL, 5); [rod(f, (e + 0.15 * a, s * 0.62 + 0.15 * b, z), (e, s * 0.62, z + 0.3), 0.018, 0xd8453f) for a in (-1, 1) for b in (-1, 1)]
    hold(1.0); L.solid(T, -2.05, 2.1, -0.82, 0.82, y + 1.1)


def mat(u, v, a, b):
    """A cloth on the ground against oil, and the oil on it."""
    f = lambda e, o, k: (u + e, v + o, gy(u + e, v + o) + k); F.face('paint', [f(-a / 2, -b / 2, 0.02), f(a / 2, -b / 2, 0.02), f(a / 2, b / 2, 0.02), f(-a / 2, b / 2, 0.02)], 0x6f86a0, (0, 0, 1)); F.face('paint', [f(0.12 + (0.16 + 0.08 * noise(i, u)) * math.cos(0.7 * i), 0.1 + (0.16 + 0.08 * noise(i, u)) * math.sin(0.7 * i), 0.026) for i in range(9)], 0x2e3036, (0, 0, 1))


def machine(u, v):
    """The tyre machine: its table with a wheel on it, the post behind, the arm over it."""
    y = gy(u, v); hold(0.45); C.box('paint', u - 0.38, u + 0.38, v - 0.4, v + 0.4, y, y + 0.6, 0xc8453e); C.box('paint', u - 0.12, u + 0.12, v - 0.66, v - 0.42, y, y + 1.75, 0xc8453e); F.bar('metal', (u, v - 0.55, y + 1.66), (u, v + 0.12, y + 1.6), 0.1, 0.1, STEEL); F.bar('metal', (u, v + 0.08, y + 1.62), (u, v + 0.08, y + 0.92), 0.05, 0.05, 0xd9dce0, 'a'); tyre(F, u, v, y + 0.64, w=0.24); hold(1.0); L.solid(C, u - 0.38, u + 0.38, v - 0.66, v + 0.4, y + 1.2)


shell(-42.4, -22.2, 92); hold(0.5)
for u, v, y, r in ((-39.6, -19.7, 0, 0), (-39.5, -19.6, 0.22, 0), (-39.6, -19.75, 0.44, 0), (-39.0, -20.6, 0, 0)): rim(u, v, gy(u, v) + y, 0xe7c25a) if y == 0.44 or u == -39.0 else tyre(F, u, v, gy(u, v) + y, w=0.22)
hold(1.0); L.S.post(*at(-39.55, -19.7), 0.4, gy(-39.5, -19.7) + 0.7); L.engine(*at(-45.4, -20.2), D + 30); L.jack(*at(-24.6, -20.2), D + 70); mat(-24.9, -20.6, 1.5, 1.1); mat(-17.6, -21.0, 1.1, 1.6); machine(-31.9, -24.4); L.cans(*at(-25.2, -24.6), D + 90, 3); L.cans(*at(-38.8, -23.4), D + 100, 2)
for u, v in ((-24.0, -22.6), (-30.9, -20.6), (-38.0, -20.6), (-14.4, -9.5), (14.6, -9.6), (-45.0, -9.6), (45.4, -9.8), (0.95, 9.5)): bottle(u, v)
heap = [(0.62 * a, 0.62 * b, 0.13, 12 + 9 * noise(i, 1), 40 * i, 0) for i, (a, b) in enumerate([(0, 0), *ring(1.02, 6), (1.9, 0.5), (-1.7, 1.2)])] + [(*[0.62 * e for e in q], 0.36, 24, 71 * i, 0) for i, q in enumerate(ring(0.62, 4, 0.4))] + [(0.05, -0.05, 0.56, 14, 200, 0), (0.35, 0.3, 0.62, 48, 30, 0), (1.32, -0.62, 0.3, 66, -20, 1), (-1.05, -0.95, 0.31, 70, 215, 1), (0.1, 1.5, 0.31, 74, 95, 1)]
hu, hv = -17.4, -11.0; hold(0.8); [leaning(F, (hu + p[0], hv + p[1], gy(hu + p[0], hv + p[1]) + p[2]), p[4], p[3], bald=i % 3 != 1) for i, p in enumerate(heap)]; hold(1.0); L.S.post(*at(hu, hv), 1.15, gy(hu, hv) + 0.7)          # (worn out this morning: the heap everybody throws his on)
rod(F, (-19.4, -10.4, gy(-19.4, -10.4) + 0.05), (-19.0, -9.0, gy(-19, -9) + 0.82), 0.016, WOOD); F.box('paint', -19.62, -19.2, -10.5, -10.36, gy(-19.4, -10.4), gy(-19.4, -10.4) + 0.1, 0xc85a4e)

# ---- a trotting sulky, lent by the stables across the yard to carry slicks
T = L.T(*at(-13.6, -26.4), D + 25); f = T.small(); y = L.gy(T); hold(0.4)
for s in (-1, 1):
    f.tube('paint', [(0.36 * math.cos(math.pi * i / 6), s * 0.62, y + 0.37 + 0.36 * math.sin(math.pi * i / 6)) for i in range(13)], 0.022, RUBBER, 4); [rod(f, (0, s * 0.62, y + 0.37), (0.35 * math.cos(t), s * 0.62, y + 0.37 + 0.35 * math.sin(t)), 0.006, 0xe3e5ea) for t in (math.pi * i / 4 for i in range(8))]
    T.tube('paint', [(-0.1, s * 0.5, y + 0.62), (0.5, s * 0.52, y + 0.66), (1.6, s * 0.42, y + 0.78), (2.4, s * 0.36, y + 0.55)], 0.022, 0xc8322c, 5); f.tube('paint', [(0, s * 0.62, y + 0.37), (0, s * 0.5, y + 0.62), (0, 0, y + 0.66)], 0.02, 0xc8322c, 5); rod(f, (2.4, s * 0.36, y + 0.55), (2.42, s * 0.36, y), 0.014, STEEL)
f.box('paint', -0.24, 0.2, -0.24, 0.24, y + 0.7, y + 0.75, DARK, ''); hold(1.0); [tyre(f, *q, w=0.24) for q in ((0, 0, y + 0.76), (0.02, 0.02, y + 1.0), (0.62, 0.0, y + 0.68))]; L.solid(T, -0.4, 2.4, -0.65, 0.65, y + 1.1)

# ---- who watches: chairs along the barrier, the board of times, loudspeakers; the grill at the end of the row, tables, bulbs over the lane
for i, u in enumerate((-41.6, -40.7, -39.7, -37.2, -36.3, -33.4, -32.5, -31.6, 20.4, 21.3, 24.6, 25.5, 26.5, 36.4, 37.3)): T = L.T(*at(u, -10.3 - 0.35 * noise(i, 9)), S_ + 24 * noise(i, 4) - 12); seat(T, 0, 0, L.gy(T), (0x5f9ea8, 0xd97a9c, 0x8d6fb8, 0xe3a25a, 0x6f86b0)[i * 3 % 5])
for u, v, d in ((-38.5, -10.6, 20), (-34.6, -10.6, -8), (23.0, -10.5, 5)): L.cooler(*at(u, v), D + d, (0x5f9fc0, 0xd9584f, 0x6fae9a)[int(abs(u)) % 3])
T = L.T(*at(-29.0, -10.6), N_); y = L.gy(T) + 1.75; hold(0.6); [(T.box('metal', e * 1.1 - 0.05, e * 1.1 + 0.05, -0.05, 0.05, L.gy(T, e * 1.1) - 0.05, y, 0x5a5b64, 'bt'), L.post(T, e * 1.1, 0, 0.12, 1.75)) for e in (-1, 1)]; T.box('metal', -1.6, 1.6, -0.12, 0.1, y, y + 2.2, 0x1b1c24, ''); hold(1.0); L.tube(T, [(-1.54, 0.11, y + 0.05), (1.54, 0.11, y + 0.05), (1.54, 0.11, y + 2.15), (-1.54, 0.11, y + 2.15), (-1.54, 0.11, y + 0.05)], 0xb88cff, 0.014); L.pool(*L.xz(T, 0, 1.6), 2.2, 0xb88cff, 0.16, 10, 1.4, N_)
for i, (k, c) in enumerate((('47.82', PINK), ('48.06', CYAN), ('48.71', WHITE), ('49.90', WHITE), ('51.35', WHITE))): e = y + 1.76 - 0.4 * i; clock(T, 0.112, e, str(i + 1), 0.27, c, -1.2, False); clock(T, 0.112, e, k, 0.27, c, 0.72, False)
L.speakers(*at(-21.6, -10.4), N_); L.speakers(*at(17.4, -10.4), N_)
L.trailer(*at(-50.6, -23.2), S_, 'GRILLI', 0xf0c9b4, 0xf6ead6, AMBER); L.picnic(*at(-56.6, -20.6), D + 12); L.picnic(*at(-57.8, -15.6), D - 18, 0xa98a6a); L.parasol(*at(-58.6, -18.3), 0xe58f9e); L.rubbish(*at(-54.3, -22.8), 0x6f86b0)
bulbs([(-46.6, -18.9), (-53.2, -12.4), (-53.6, -20.0), (-59.8, -13.2)], 3.9); bulbs([(-46.6, -18.9), (-39.2, -12.6), (-32.0, -19.3), (-25.0, -12.6), (-18.4, -18.9)], 4.5, 0.45, (1, 2, 3, 4))

# ---- east of the gate: two vans with their trailers, one with a car still on it; the tent where cars are looked over
L.car(*at(18.6, -17.6), W_ + 2, 'hiace #2f5f95'); carrier(25.05, -17.7, 180, False); L.car(*at(25.05, -17.7), W_, 'v940d #1d3a6e', 0.55); L.car(*at(35.6, -17.9), W_ - 2, 'hiace #c2ab7e'); carrier(42.05, -18.1, 180); L.cans(*at(39.0, -15.4), D + 15, 2, 0x3f6f9a)
L.tent(*at(54.5, -17.0), S_, 4.6, 6.0, 0xd9d5cb, 0x3f8a9c, name='KATSASTUS', floor=None); L.car(*at(54.5, -16.4), S_ + 2, 'delta #f0efe9'); L.car(*at(59.8, -14.6), S_ + 14, 'evo6 #c80d14'); hold(0.5); [F.box('metal', 54.5 + a * 0.78 - 0.22, 54.5 + a * 0.78 + 0.22, -16.4 + b * 1.24 - 0.25, -16.4 + b * 1.24 + 0.25, gy(54.5, -16) + 0.015, gy(54.5, -16) + 0.03, STEEL) for a in (-1, 1) for b in (-1, 1)]; hold(1.0)
L.row(at(57.6, 0.5), at(57.6, 22), 3.3, W_, ['s14 ~5a3f86', 'e36 #e3ab12', '', 'evo6 ~b9bcc0', 'ae86 #b3191b', '', 's14 #eeeeea'], 3)

# ---- the grid: who waits behind the start boxes, a lane between them left free
L.car(*at(9.7, -12.4), S_ + 9, 's14d #f3f1ec'); L.car(*at(-9.7, -12.6), S_ - 9, 'rx7d #7fd6c6'); L.car(*at(9.9, -18.5), S_ + 5, 'ae86 #f0f0ec'); L.car(*at(-9.8, -18.8), S_ - 6, 'e36d #18a06a')


# ================================================================ the west: the market's sea containers. Three of them stand at the course's edge, painted, people's chairs on their roofs; the others where they always stand
def crate(x, z, deg, col, l=6.06, open_=False):
    """A sea container, fewer ribs than carlife's; open_: its doors to +u wide, tyres to the roof inside."""
    T = L.T(x, z, deg); f = T.small(); a, b, h = l / 2, 1.22, 2.6; lo, y = L.foot(T, -a, a, -b, b); t = y + h; hold(0.55); T.box('metal', -a, a, -b, b, lo - 0.1, t, col, 'be' if open_ else 'b')
    for s in (-1, 1):
        for i in range(int(l / 1.1)): e = -a + 0.3 + i * 1.1; f.box('metal', e, e + 0.5, s * b, s * (b + 0.035), y + 0.16, t - 0.12, dim(col, 1.06), 'bt' + ('n' if s > 0 else 's'))
        for q in (y + 0.06, t - 0.06): f.box('metal', -a, a, s * b, s * (b + 0.045), q - 0.06, q + 0.06, dim(col, 0.84), 'n' if s > 0 else 's')
        for e in (-a, a): T.box('metal', e - 0.05, e + 0.05, s * b - 0.05, s * b + 0.05, lo - 0.1, t + 0.02, dim(col, 0.8), 'b')
    if open_:
        for s in (-1, 1): Q = T.turn((a, s * b), s * 105); Q.box('metal', -0.02, 0.03, 0, -s * 1.2, y + 0.1, t - 0.1, dim(col, 0.92), ''); T.face('metal', [(-a + 0.1, s * (b - 0.05), y), (a, s * (b - 0.05), y), (a, s * (b - 0.05), t), (-a + 0.1, s * (b - 0.05), t)], dim(col, 0.7), (0, -s, 0))
        hold(0.3); T.face('lamp', [(a - 0.02, -b + 0.1, t - 0.1), (a - 0.02, b - 0.1, t - 0.1), (a - 2.2, b - 0.1, t - 0.1), (a - 2.2, -b + 0.1, t - 0.1)], 0xffe9c8, (0, 0, -1), True); hold(1.0); T.face('wood', [(a - 2.4, -b, y + 0.03), (a, -b, y + 0.03), (a, b, y + 0.03), (a - 2.4, b, y + 0.03)], 0x8f7a63, (0, 0, 1)); T.face('metal', [(a - 1.9, -b, y), (a - 1.9, b, y), (a - 1.9, b, t), (a - 1.9, -b, t)], 0x2a2830, (1, 0, 0)); [f.lathe('paint', a - 0.75 - 0.75 * i, s * 0.76, [(0.3, y + 0.03 + 0.21 * k), (0.32, y + 0.13 + 0.21 * k), (0.3, y + 0.23 + 0.21 * k)], dim(RUBBER, 0.95 + 0.4 * noise(i, k, s)), 8, cap=k == 9 - i) for i in range(2) for s in (-1, 0, 1) for k in range(10 - i)]; L.pool(*L.xz(T, a + 1.5, 0), 2.2, WARM, 0.32, 12)
    else: [f.bar('metal', (a + 0.04, q, y + 0.1), (a + 0.04, q, t - 0.1), 0.03, 0.03, 0xd6d8dc, 'az') for q in (-0.85, -0.3, 0.3, 0.85)]
    hold(1.0); L.solid(T, -a, a, -b, b, t); return T, t


crate(-5790.2, 4726.8, 3, 0xd9cba4, 12.1); crate(-5790.3, 4729.5, 3, 0xb9704e, 12.1, True); crate(-5793.1, 4732.7, 3, 0xa8505a); crate(-5803.0, 4715.0, 3, 0xb5685a, 12.1); crate(-5803.1, 4717.7, 3, 0xc08a72, 12.1)
L.car(-5776.6, 4729.8, E_ + 3, 'hiace #8a1f1c'); T = L.T(-5781.6, 4729.9); [tyre(T.small(), u, v, L.gy(T, u, v) + y, n=10) for u, v, y in ((0.5, -0.5, 0), (0.55, -0.48, 0.2), (0.45, -0.5, 0.4), (-0.4, 0.75, 0), (0.6, 0.9, 0))]
for i, c in enumerate((0x5f86b0, 0xb0607a, 0x5a9a92)): L.box(*at(-51.6, 0.4 + 6.2 * i), E_, c, words=f'vermo{i}')
for i in (0, 1):                                                    # (the stand on two of the roofs: rail, chairs, a parasol, a ladder up the end)
    T = L.T(*at(-51.6, 0.4 + 6.2 * i), E_); y = L.foot(T, -3.03, 3.03, -1.22, 1.22)[1] + 2.6; hold(0.6); T.box('wood', -2.95, 2.95, -1.15, 1.15, y + 0.01, y + 0.06, dim(WOOD, 0.92), 'b')
    for e in (y + 0.55, y + 1.05): T.bar('metal', (-3.0, 1.16, e), (3.0, 1.16, e), 0.045, 0.045, 0xe7c25a, 'az')
    for e in (-3.0, -1.0, 1.0, 3.0): T.bar('metal', (e, 1.16, y), (e, 1.16, y + 1.07), 0.045, 0.045, 0xe7c25a, 'a')
    for j, e in enumerate((-2.3, -1.3, 0.5, 1.4, 2.4)): (i + j) % 4 != 3 and seat(T, e, 0.25 - 0.3 * noise(i, j), y + 0.06, (0xd97a9c, 0x5f9ea8, 0xe3a25a, 0x8d6fb8)[(i * 2 + j) % 4])
    hold(1.0)
T = L.T(*at(-51.6, 0.4), E_); y = L.gy(T); [rod(T, (3.75, 0.3 * e, y), (3.05, 0.3 * e, y + 3.6), 0.028) for e in (-1, 1)]; [rod(T.small(), (3.75 - 0.7 * t, -0.3, y + 3.6 * t), (3.75 - 0.7 * t, 0.3, y + 3.6 * t), 0.016) for t in (i / 11 for i in range(1, 11))]
bulbs([(-50.2, -2.4, 4.9), (-50.0, 15.6, 4.9)], 4.9, 0.3)

# ---- behind them a few who came to look, bonnets towards one another round a fire
L.car(*at(-65.4, -1.4), D - 38, 's14 ~2b4f8a'); L.car(*at(-61.8, 7.8), D + 118, 'e36 #5a2f94'); L.car(*at(-70.0, 6.6), D - 118, 'evo6 #1c3f8f'); L.car(*at(-68.0, 11.6), D + 176, 'e36 #b01217')
L.barrel(*at(-66.0, 4.6)); L.pallets(*at(-68.0, 3.0), D + 40, 2, cushion=0xd97a9c); L.pallets(*at(-63.8, 3.2), D - 35, 2, cushion=0x5f9ea8); L.reel(*at(-64.2, 5.6)); L.boombox(*at(-64.2, 5.6), D + 60, gy(-64.2, 5.6) + 0.72); slide(arc((-72.5, 20.0), 5.2, 30, 660), 1, 0.0, 2.2, 0.5, front=False)

# ---- flags, floods, the way in, the marshal at the far end
for u, v, w in ((-15.4, -28.6, 0.5), (14.4, -27.2, 0.6), (-7.0, 63.4, 0.4), (7.0, 63.4, 0.5)): L.flags(*at(u, v), 5.4, (POST[1 if u > 0 else -1], WHITE, 0x8d6fb8), w)
L.bunting([at(-13.4, -9.6), at(-10.7, -1.2)], 3.0, posts=(0,)); L.bunting([at(13.4, -9.6), at(10.7, -1.2)], 3.0, posts=(0,)); L.bunting([at(-47.9, 17.2), at(-47.9, 28.4)], 3.0); L.bunting([at(48.4, -4), at(48.4, 12), at(48.4, 28)], 3.0, step=0.9)
for u, v, d in ((-46.8, -10.6, -40), (47.6, -10.4, 40), (-31.6, 58.8, 215), (31.6, 58.8, 145)):          # (four masts on concrete feet at the corners)
    T = L.T(*at(u, v), D + d); f = T.small(); y = L.gy(T); hold(0.5); T.lathe('metal', 0, 0, [(0.11, y - 0.1), (0.06, y + 8.6)], 0x8c929a, 6, cap=False); T.box('concrete', -0.45, 0.45, -0.45, 0.45, y - 0.05, y + 0.45, 0xaaa69e); T.box('metal', -0.95, 0.95, -0.04, 0.04, y + 8.5, y + 8.6, 0x55565e, ''); L.post(T, 0, 0, 0.45, 8)
    for e in (-0.66, 0.0, 0.66): f.bar('metal', (e, 0.0, y + 8.55), (e, 0.24, y + 8.38), 0.5, 0.3, DARK, 'z'); hold(0.15); f.face('lamp', [(e - 0.23, 0.155, y + 8.25), (e + 0.23, 0.155, y + 8.25), (e + 0.23, 0.325, y + 8.51), (e - 0.23, 0.325, y + 8.51)], 0xf3ecff, (0, 0.7, -0.6), True); hold(0.5)
    hold(1.0)
L.aframe(*at(-11.6, -28.4), N_ + 12, [('KAKSINAJO', 0.085, PINK), ('TÄNÄÄN', 0.12, WHITE), ('5 €', 0.2, CYAN)]); L.gazebo(*at(0, 65.4), N_, 3.0, 0x8d6fb8, 0xb9a6d8); T = L.T(*at(0.6, 65.2), N_ + 10); seat(T, 0, 0, L.gy(T), 0xe3a25a); bottle(-1.0, 64.4)
L.done()
