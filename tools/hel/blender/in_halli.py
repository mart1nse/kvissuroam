"""Inside the Old Market Hall by Helsinki's South Harbour (Gustaf Nyström, 1889), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is halli.py, whose four doors stand open at the same places.

What is known: the plan off the city's air photo and the laser flight (85 by 16 m, a cross house in the middle), the doors in the two ends and in the cross house; from
photographs the one long way from end to end between stalls of red-brown carved wood: a panelled front as high as a counter, posts with brackets, a cornice with balls over
the posts and a name under a small roof over each stall, white enamel lamps on bent arms before it; the dark brown brick floor with a pale strip along both sides and across;
light steel trusses under white corrugated sheets, a row of windows high up; pale plaster walls between the halls and the cross house with a low round arch of white stones
over the way and a clock; the cross house tall and cream, its fields between flat pilasters, the great round windows, a coffee counter with dark boards. What is guessed: how
wide the way is (4.4 m here, some 3 in life, for a car), which stall sells what. The words over the stalls are only what they sell.
u: across, v: along to the south, 0 0 in the middle of the cross house.
Run: /tmp/bv/bin/python tools/hel/blender/in_halli.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

FL, HEAD, W2, L2, CU, CV = 2.35, 5.55, 8.0, 42.85, 9.1, 5.4                               # (as in halli.py)
IN, IE, UI, VI, W, D = 7.6, 42.35, 8.6, 5.15, 2.2, 5.0                                    # (inside: half its width, half its length, the cross house's; half the way's width, the stalls' back)
MAHOG, DARK_, WHITE_, BRICK_, PALE_, PLAST, CREAM, ENAMEL = 0x70442f, 0x48291c, 0xe9e9e4, 0x5c4338, 0xc9bda2, 0xdcdcd2, 0xe6d9bc, 0xf2efe6
out = [(-W2, -L2), (W2, -L2), (W2, -CV), (CU, -CV), (CU, CV), (W2, CV), (W2, L2), (-W2, L2), (-W2, CV), (-CU, CV), (-CU, -CV), (-W2, -CV)]
t = math.radians(-1.24); begin('halli', (395.9, 10322.9), (395.9 + math.cos(t), 10322.9 + math.sin(t)), out, FL, 11.6, HEAD, 13.0, city='hel'); k = kit('in'); parts.hold(0.3); H.bright = 0.5
for name, at in (('the north door', (0, -L2)), ('the south door', (0, L2)), ('the door to the street', (-CU, 0)), ('the door to the harbour', (CU, 0))): gate(door(name, at, 3.3, 2.6, HEAD), leaf=0x4b4139, thick=0.5, col=WHITE_)

# ---------------------------------------------------------------- the floor: dark brick, a pale strip along each side of the way and one across at every truss
way = unary_union([box(-W, -L2, W, L2), box(-UI, -VI, UI, VI), box(-IN, -VI - 0.5, IN, VI + 0.5), box(-CU, -1.65, CU, 1.65)])
hall(way, part='lit pavers', col=lambda i, j: dim(BRICK_, 0.94 + 0.04 * ((i * 7 + j * 5) % 4)), ceil=None, size=1.6, cy=11.6)
pale = lambda a, b, c, d: k.face('lit slabs', [(a, c, FL + 0.008), (b, c, FL + 0.008), (b, d, FL + 0.008), (a, d, FL + 0.008)], PALE_, (0, 0, 1))
for e in (-1, 1):
    for a, b in ((VI + 0.4, 18), (18, 30), (30, IE)): [pale(u - 0.12, u + 0.12, min(e * a, e * b), max(e * a, e * b)) for u in (-W + 0.32, W - 0.32)]
BAY = (L2 - CV) / 14; X = [CV + BAY * 2 * i for i in range(1, 7)]                           # (a truss at every second post of the outer wall)
for e in (-1, 1): [pale(-W + 0.44, W - 0.44, e * x - 0.09, e * x + 0.09) for x in X]
for a, b, c, d in ((-W + 0.44, W - 0.44, -3.0, -2.82), (-W + 0.44, W - 0.44, 2.82, 3.0)): pale(a, b, c, d)
shine((-W, -L2, W, L2), 9.0, k=0.3, blur=5)


# ---------------------------------------------------------------- the two long halls: walls, windows, the roof on its trusses
def prof(u): u = abs(u); return 8.5 + (4.9 - u) * 0.265 if u < 4.6 else 6.2 + (IN - u) * 0.36
STEEL_, SHEET_ = 0xd9d8d0, 0xe6e6e1
for e in (-1, 1):
    v0, v1 = sorted((e * VI, e * IE))
    for g in (-1, 1):
        l = Line((g * IN, v0), (g * IN, v1), (-g, 0)); L = l.L; n = 28
        face(k, 'lit render', l, sheet(0, L, FL + 2.6, 4.9), 2.7, PLAST); face(k, 'lit render', l, sheet(0, L, 6.0, 6.25), 2.7, PLAST)
        for i in range(n): a, b = L * i / n, L * (i + 1) / n; k.face('lamp', [l.P(a, -0.05, 4.9), l.P(b, -0.05, 4.9), l.P(b, -0.05, 6.0), l.P(a, -0.05, 6.0)], mixed(DUSK, DUSK2, 0.5), l.N, True); l.block(k, 'lit wood', a - 0.07, a + 0.07, -0.05, 0.05, 4.9, 6.0, 0x8b7f72, 'tb')
        # the low roof over the stalls, the windows over it, the upper slope: white corrugated sheets, their waves down the slope
        w = Line((g * 4.6, v0), (g * 4.6, v1), (-g, 0)); m = 7; q = lambda s, o, y: w.P(s, o, y)
        for i in range(m):
            a, b = L * i / m, L * (i + 1) / m; c = dim(SHEET_, 0.98 if i % 2 else 1.0); T = lambda *P: [(y * 1.0, s * 2.0) for s, y in P]
            k.face('lit boards', [q(a, -3.0, 6.2), q(b, -3.0, 6.2), q(b, 0, 7.3), q(a, 0, 7.3)], c, (0, 0, -1), uv=T((a, 0), (b, 0), (b, 3), (a, 3))); k.face('lit boards', [q(a, -0.3, 8.42), q(b, -0.3, 8.42), q(b, 4.6, 9.72), q(a, 4.6, 9.72)], c, (0, 0, -1), uv=T((a, 0), (b, 0), (b, 5), (a, 5)))
            k.face('lamp', [q(a, 0, 7.5), q(b, 0, 7.5), q(b, 0, 8.4), q(a, 0, 8.4)], mixed(DUSK, DUSK2, 0.6), w.N, True); H.lamps.append((*w.p((a + b) / 2, 0.5), 8.0, 0.5))
        w.block(k, 'lit wood', 0, L, -0.05, 0.07, 7.25, 7.5, WHITE_, 'az'); w.block(k, 'lit wood', 0, L, -0.05, 0.07, 8.34, 8.5, WHITE_, 'az')
        for i in range(1, 42): s = L * i / 42; w.sheet(k, 'lit wood', s - 0.03, s + 0.03, 7.5, 8.36, WHITE_, 0.03)
        for f_ in (1.5, 3.0): k.bar('lit metal', w.P(0, f_, 8.42 + 0.0 + (f_ + 0.3) * 0.265 - 0.1), w.P(L, f_, 8.42 + (f_ + 0.3) * 0.265 - 0.1), 0.06, 0.08, STEEL_, 'az')
    for x in X:
        v = e * x
        for g in (-1, 1):
            k.box('lit metal', g * 4.6 - 0.08, g * 4.6 + 0.08, v - 0.08, v + 0.08, FL + 2.75, 8.45, STEEL_, 'tb'); k.bar('lit metal', (g * 4.6, v, 8.32), (0, v, 9.56), 0.1, 0.14, STEEL_, 'az'); k.bar('lit metal', (g * 4.6, v, 7.2), (g * IN, v, 6.1), 0.08, 0.12, STEEL_, 'az')
            for a, b in (((4.6, 7.25), (2.3, 7.9)), ((2.3, 7.9), (0, 8.1)), ((2.3, 7.9), (2.3, 8.94)), ((2.3, 7.9), (0, 9.5)), ((4.6, 8.3), (2.3, 7.9))): k.bar('lit metal', (g * a[0], v, a[1]), (g * b[0], v, b[1]), 0.05, 0.06, STEEL_, 'az')
        k.bar('lit metal', (0, v, 8.1), (0, v, 9.55), 0.05, 0.05, STEEL_, 'az')
    # the end wall of plaster, its door, two round windows and the tall one in the gable
    l = Line((-IN, e * IE), (IN, e * IE), (0, -e)); L = l.L; shape = Polygon([(0, FL), (L, FL), (L, 6.2), (L - 3.0, 7.3), (L - 3.0, 8.45), (L / 2, 9.72), (3.0, 8.45), (3.0, 7.3), (0, 6.2)]); w = arch(L / 2, 2.2, 6.6, 7.9); d = sheet(L / 2 - 1.65, L / 2 + 1.65, FL, HEAD)
    face(k, 'lit render', l, shape.difference(d).difference(w), 2.4, PLAST); window(k, l, w, 0.3, WHITE_, bars=(4, 4), glow=1.0); band(k, l, d, 0.22, 0x8b7f72, thick=0.06, part='lit wood')
    l.block(k, 'lit render', 3.0, L / 2 - 1.3, 0, 0.1, 6.25, 6.4, WHITE_, 'iaz'); l.block(k, 'lit render', L / 2 + 1.3, L - 3.0, 0, 0.1, 6.25, 6.4, WHITE_, 'iaz')
    for a, b in ((0, L / 2 - 1.65), (L / 2 + 1.65, L)): q = Line(l.p(a), l.p(b), l.n); both(q.a, q.b, q.n, 9)


# ---------------------------------------------------------------- the stalls
def lumps(l, s0, s1, o0, o1, y, r, h, cols, long=1.0, n=6):
    """Things lying close together: apples, loaves, cheeses; each a low round cap."""
    a, b = max(1, round((s1 - s0) / (r * 2.05 * long))), max(1, round((o1 - o0) / (r * 2.05)))
    for i in range(a):
        for j in range(b):
            s, o = s0 + (s1 - s0) * (i + 0.5) / a + (r * 0.4 if j % 2 else 0) * (0 if a < 3 else 1), o0 + (o1 - o0) * (j + 0.5) / b; q = 0.85 + 0.25 * rnd.random(); c = dim(rnd.choice(cols), 0.85 + 0.25 * rnd.random()); t = y + h * q
            R = [(math.cos(2 * math.pi * m / n), math.sin(2 * math.pi * m / n)) for m in range(n)]; low, up = [l.P(s + x * r * long, o + z * r, y) for x, z in R], [l.P(s + x * r * long * 0.66, o + z * r * 0.66, t) for x, z in R]
            if r > 0.1:                                                  # (loaves and cheeses: a rounder back)
                mid_, low = low, [l.P(s + x * r * long * 0.95, o + z * r * 0.95, y) for x, z in R]; mid_ = [(a_, b_, y + h * q * 0.6) for a_, b_, _ in mid_]
                for m in range(n): m1 = (m + 1) % n; x, z = R[m][0] + R[m1][0], R[m][1] + R[m1][1]; k.face('lit render', [low[m], low[m1], mid_[m1], mid_[m]], dim(c, 0.82), (l.d[0] * x + l.n[0] * z, l.d[1] * x + l.n[1] * z, 0.1))
                low = mid_
            k.face('lit render', up, dim(c, 1.06), (0, 0, 1))
            for m in range(n): m1 = (m + 1) % n; x, z = R[m][0] + R[m1][0], R[m][1] + R[m1][1]; k.face('lit render', [low[m], low[m1], up[m1], up[m]], dim(c, 0.95), (l.d[0] * x + l.n[0] * z, l.d[1] * x + l.n[1] * z, 0.8))
FRUIT = [(0xd8402f, 0xc9352a), (0xf0a030, 0xf2b040), (0x8fb84a, 0x9cc456), (0xe9cf4a, 0xf0d860), (0xb8283a, 0xa82034), (0x3f3f7a, 0x4a4a8a)]
def crates(l, a, b):
    n = max(2, round((b - a) / 0.62)); w = (b - a) / n
    for i in range(n):
        s = a + w * i; l.block(k, 'lit wood', s + 0.02, s + w - 0.02, -0.66, -0.06, FL + 0.99, FL + 1.12, 0xb08a58, 'b'); c = FRUIT[(i * 5 + int(a * 7)) % 6]; r = (0.07, 0.085, 0.075, 0.06, 0.05, 0.045)[(i * 5 + int(a * 7)) % 6]; lumps(l, s + 0.06, s + w - 0.06, -0.62, -0.1, FL + 1.12, max(0.08, r), 0.1, c)
def jars(l, s0, s1, o, y, h, r, cols):
    """Jars side by side, each with its lid and its label."""
    n = max(1, round((s1 - s0) / (r * 2.25)))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; u, v = l.p(s, o); c = cols[(i // 2 + round(y * 7)) % len(cols)]; k.lathe('lit render', u, v, [(r, y), (r * 0.96, y + h * 0.83)], c, 6, cap=False); k.lathe('lit render', u, v, [(r * 0.86, y + h * 0.84), (r * 0.86, y + h), (0.0, y + h)], (0xd9d2c0, 0x4a3a30, 0xb9923f)[(i // 3) % 3], 6, cap=False)
        l.sheet(k, 'lit render', s - r * 0.55, s + r * 0.55, y + h * 0.22, y + h * 0.6, 0xf0ead8, o + r * 1.01)
def stock(l, a, b, o, y0, rows, cols, back, i):
    """Shelves on a stall's back wall: boxes, tins and jars, no two rows alike."""
    for j in range(rows):
        y = y0 + 0.44 * j; l.block(k, 'lit wood', a, b, o - 0.34, o, y - 0.03, y, dim(back, 0.9), 'iaz'); s = a + 0.04; z = 0
        while s < b - 0.14:
            w = 0.1 + 0.12 * rnd.random(); n = rnd.randint(1, 4); h = 0.16 + 0.18 * rnd.random(); c = rnd.choice(cols); z += 1
            for q in range(n):
                if s + w > b - 0.04: break
                l.block(k, 'lit render', s, s + w * 0.93, o - 0.26, o - 0.05 - 0.02 * (q % 2), y, y + h, dim(c, 0.9 + 0.12 * rnd.random()), 'bi'); l.sheet(k, 'lit render', s + w * 0.16, s + w * 0.77, y + h * 0.3, y + h * 0.62, 0xf0ead8 if z % 3 else 0x3a2a22, o - 0.045 - 0.02 * (q % 2) + 0.002) if z % 4 else None; s += w
            s += 0.05
def ice(l, a, b, cols):
    """The fish: slabs of it on crushed ice behind a low pane."""
    k.face('lit render', [l.P(a, -0.06, FL + 1.02), l.P(b, -0.06, FL + 1.02), l.P(b, -0.72, FL + 1.2), l.P(a, -0.72, FL + 1.2)], 0xe4ecf0, (0, 0, 1)); n = max(3, round((b - a) / 0.34))
    for i in range(n):
        for j in (0, 1):
            s = a + (b - a) * (i + 0.5) / n; o = -0.22 - 0.3 * j; y = FL + 1.05 + 0.08 * j; c = rnd.choice(cols); f = 0.13; l.block(k, 'lit render', s - f, s + f, o - 0.11, o + 0.11, y, y + 0.07 + 0.03 * rnd.random(), dim(c, 0.92 + 0.14 * rnd.random()), 'bi')
            if (i + j) % 3 == 0: l.sheet(k, 'lit render', s - 0.05, s + 0.05, y + 0.09, y + 0.17, 0xfbfaf4, o + 0.12)
def case(l, a, b):
    """The glass over a counter, its steel edge."""
    k.face('clear', [l.P(a, 0.0, FL + 1.0), l.P(b, 0.0, FL + 1.0), l.P(b, -0.1, FL + 1.44), l.P(a, -0.1, FL + 1.44)], 0x9fb0b0, l.N); l.block(k, 'lit metal', a, b, -0.36, -0.08, FL + 1.44, FL + 1.47, 0xcfd2d2, 'az')
def ball(l, s, o, y, r, col):
    u, v = l.p(s, o); k.lathe('lit wood', u, v, [(r * 0.75, y), (r * 0.8, y + r * 0.3), (r * 0.4, y + r * 0.6), (r * 0.95, y + r * 1.4), (r, y + r * 1.8), (r * 0.7, y + r * 2.5), (0.0, y + r * 2.8)], col, 8, cap=False)
def enamel(l, s, y):
    """A white enamel lamp on its bent arm before a cornice."""
    k.bar('lit metal', l.P(s, 0.1, y + 0.34), l.P(s, 0.42, y + 0.36), 0.03, 0.03, 0x3a3230, 'az'); k.bar('lit metal', l.P(s, 0.42, y + 0.37), l.P(s, 0.42, y + 0.18), 0.03, 0.03, 0x3a3230, 'az'); u, v = l.p(s, 0.42)
    k.lathe('lit render', u, v, [(0.22, y), (0.19, y + 0.05), (0.07, y + 0.12), (0.05, y + 0.2), (0.0, y + 0.2)], ENAMEL, 9, cap=False); m = len(k.f); k.lathe('lamp', u, v, [(0.0, y - 0.03), (0.09, y - 0.02), (0.19, y + 0.015)], 0xffe6b8, 9, cap=False)
    for f in k.f[m:]: f.lit = True
    H.lamps.append((u, v, y - 0.12, 0.62))
FISH = (0xe8875e, 0xe07a52, 0xd8dee0, 0xf0b498, 0xb9c4ca); BREAD = (0xc98f4f, 0xb87a3e, 0xd9a55e, 0x9c6236); CHEESE = (0xf0cf6a, 0xf5e6b0, 0xe6b54c, 0xf3efe0, 0xd98f3e)
SOLD = [('KALAA', 'ice', FISH), ('VIHANNEKSIA', 'fruit', FRUIT[0] + FRUIT[2]), ('LEIPÄÄ', 'bread', BREAD), ('KAHVILA', 'cafe', (0x5b3a28, 0xe9dcc4, 0x8a5a38)), ('JUUSTOA', 'cheese', CHEESE), ('TEETÄ', 'shut', (0x7d8a3a, 0xc9d3b0)), ('MAUSTEITA', 'jars', (0xc9502f, 0xe0a030, 0x7d8a3a, 0x8c4a2a, 0xf0e0b8)),
        ('LOHTA', 'ice', FISH[:2] + FISH[3:]), ('MARJOJA', 'fruit', FRUIT[4]), ('KEITTOA', 'cafe', (0xe0793a, 0xf0e4cc, 0xc9502f)), ('SUKLAATA', 'jars', (0x4b2a20, 0x6e4030, 0xe9d9c4, 0xc98aa0, 0xd2a94c)), ('LIHAA', 'ice', (0xb0403a, 0xd98a80, 0x8c2f2c, 0xe9b8a8)), ('PULLAA', 'bread', (0xe0b878, 0xc98f4f, 0xf3e3b3, 0xa86a3a)), ('HUNAJAA', 'jars', (0xe0a030, 0xf0c25a, 0xc97f2a, 0xf5e6b0))]
STOCK = dict(ice=(0xd9dee0, 0x35506a, 0xe9e4d4, 0x7fa3b0, 0xc9543a), fruit=(0xd9a23c, 0x7f9a4a, 0xb8432f, 0xe9dcb4, 0x8a5a38), bread=(0xc99a5a, 0xe9dcc0, 0x8a5a38, 0xd9b97a), cheese=(0xe9d9a0, 0xc9a24a, 0x8a3a30, 0xf0ead8, 0x4a5a48), jars=(0xc97f2a, 0x7a3a28, 0x55704a, 0xe9d9a8, 0x4a2a22, 0xb8923f), cafe=(0x4a3026, 0xe9e2d2, 0xb8432f, 0x3f5a52, 0xd9b97a))
rnd.seed(1889); Z = FL + 2.5
def stall(l, a, b, what, i):
    """A stall between a and b along the way's side: its panelled front, what lies on it, posts, the cornice with a name, the lamps before it, shelves at its back."""
    word, kind, cols = what; m = (a + b) / 2; col = dim(MAHOG, 0.94 + 0.04 * (i % 4)); back = (0xc9a878, 0xe0d2b4, 0xa87650)[i % 3]; H.fat = 1.15
    if kind == 'cafe':                                                   # (open to the way: a high bar along it, stools, tables inside)
        l.block(k, 'lit wood', a + 0.9, b - 0.1, -0.5, -0.02, FL + 1.02, FL + 1.08, 0xb8814e, ''); panelled(k, l, a + 0.9, b - 0.1, 0.99, col, 0.8, -0.3, 0.06)
        for s in (a + 1.5, a + 2.6, a + 3.7):
            if s < b - 0.5: u, v = l.p(s, -0.95); k.lathe('lit wood', u, v, [(0.17, FL + 0.7), (0.18, FL + 0.74), (0.0, FL + 0.75)], 0x9a6a3c, 8, cap=False); [k.bar('lit metal', (u, v, FL + 0.7), (u + 0.17 * math.cos(g), v + 0.17 * math.sin(g), FL), 0.03, 0.03, 0x2a2624, 'az') for g in (0.4, 2.5, 4.6)]
        u, v = l.p(m, -1.55); globes(k, u, v, FL + 1.95, FL + 2.7, 0.16, 1, power=0.9)
    else:
        panelled(k, l, a + 0.07, b - 0.07, 0.95, col, 0.62, -0.03, 0.06, both_=False, cap=DARK_); l.block(k, 'lit wood', a + 0.07, b - 0.07, -0.78, 0.04, FL + 0.95, FL + 0.995, dim(col, 1.15), 'b')
    c0, c1 = a + 0.12, b - 0.12
    if kind == 'ice': ice(l, c0, c1, cols); case(l, c0, c1)
    elif kind == 'fruit': crates(l, c0, c1)
    elif kind == 'bread': lumps(l, c0, c1, -0.7, -0.12, FL + 1.0, 0.115, 0.13, cols, 1.7, 7); case(l, c0, c1)
    elif kind == 'cheese': lumps(l, c0, c1, -0.72, -0.1, FL + 1.0, 0.15, 0.16, cols, 1.0, 8); case(l, c0, c1)
    elif kind == 'jars': jars(l, c0, c1, -0.14, FL + 1.0, 0.17, 0.07, cols); l.block(k, 'lit wood', c0, c1, -0.62, -0.26, FL + 1.0, FL + 1.12, dim(col, 1.2), 'b'); jars(l, c0, c1, -0.42, FL + 1.12, 0.26, 0.09, cols)
    elif kind == 'shut':                                                 # (closed for the day: its rolled shutter down on the counter)
        n = 12; [l.block(k, 'lit wood', c0, c1, -0.12, -0.05 - 0.02 * (q % 2), FL + 1.0 + q * 0.125, FL + 1.0 + (q + 1) * 0.125, dim(MAHOG, 1.1 if q % 2 else 0.98), 'ibaz') for q in range(n)]
    for s in (a, m, b):                                                  # (posts, their caps, the brackets bent out to the cornice)
        if kind == 'cafe' and s == m: continue
        l.block(k, 'lit wood', s - 0.075, s + 0.075, -0.1, 0.05, FL + (0 if s != m else 0.99), Z, DARK_ if s != m else col, 'tb'); l.block(k, 'lit wood', s - 0.11, s + 0.11, -0.12, 0.09, Z - 0.42, Z - 0.35, dim(col, 1.2), '')
        for e in (-1, 1):
            if (s == a and e < 0) or (s == b and e > 0): continue
            P = [(s + e * 0.07, Z - 0.35), (s + e * 0.13, Z - 0.16), (s + e * 0.3, Z - 0.05), (s + e * 0.42, Z), (s + e * 0.07, Z)]; k.face('lit wood', [l.P(x, 0.03, y) for x, y in P], col, l.N)
    l.block(k, 'lit wood', a - 0.075, b + 0.075, -0.14, 0.08, Z, Z + 0.26, col, 'az'); l.block(k, 'lit wood', a - 0.075, b + 0.075, -0.14, 0.18, Z + 0.26, Z + 0.33, dim(col, 1.18), 'az'); l.block(k, 'lit wood', a - 0.075, b + 0.075, -0.14, 0.12, Z + 0.33, Z + 0.4, DARK_, 'az')
    n = round((b - a) / 0.3); [l.block(k, 'lit wood', a + (b - a) * (q + 0.3) / n, a + (b - a) * (q + 0.7) / n, 0.08, 0.13, Z + 0.17, Z + 0.26, dim(col, 1.12), 'i') for q in range(n)]
    wd = min(b - a - 1.0, width(word, 0.2) + 0.4); s0, s1 = m - wd / 2, m + wd / 2; l.block(k, 'lit wood', s0 - 0.12, s1 + 0.12, -0.05, 0.1, Z + 0.4, Z + 0.78, col, 'b'); l.sheet(k, 'lit render', s0, s1, Z + 0.45, Z + 0.72, 0xe9dcc0, 0.106)
    letters(k, l, m, Z + 0.49, word, 0.2, 0x3a2018, 0.112, 'lit render', 0, BOLD); l.block(k, 'lit wood', s0 - 0.2, s1 + 0.2, -0.08, 0.17, Z + 0.78, Z + 0.84, dim(col, 1.18), ''); P = [(s0 - 0.1, Z + 0.84), (s1 + 0.1, Z + 0.84), (m + 0.16, Z + 1.04), (m - 0.16, Z + 1.04)]; k.face('lit wood', [l.P(s, 0.08, y) for s, y in P], col, l.N); k.face('lit wood', [l.P(s, -0.02, y) for s, y in P], col, l.I)
    ball(l, a, 0.0, Z + 0.4, 0.105, DARK_)
    for s in (a + (b - a) * 0.25, a + (b - a) * 0.75): enamel(l, s, Z - 0.02)
    # inside: the back wall, the boards towards the next stall (a closed one's too: one looks past its shutter from beside it), shelves under a warm lamp, a ceiling of boards
    w = Line(l.p(0, -(D - W)), l.p(l.L, -(D - W)), l.n); w.sheet(k, 'lit boards', a, b, FL, FL + 2.75, back, 0.0); l.block(k, 'lit boards', b - 0.03, b + 0.03, -(D - W), -0.12, FL, FL + 2.5, dim(MAHOG, 1.25 if i % 2 else 1.05), 'bi')
    if kind == 'shut': return
    stock(w, a + 0.1, b - 0.1, 0.36, FL + 0.95, 4, STOCK[kind], back, i)
    k.face('lamp', [l.P(a + 0.3, -1.3, Z + 0.12), l.P(b - 0.3, -1.3, Z + 0.12), l.P(b - 0.3, -1.16, Z + 0.12), l.P(a + 0.3, -1.16, Z + 0.12)], 0xffe2b4, (0, 0, -1), True); [H.lamps.append((*l.p(s, -1.25), Z - 0.05, 0.85)) for s in (a + (b - a) * 0.28, a + (b - a) * 0.72)]
    if kind != 'cafe' and i % 2: l.sheet(k, 'lit render', b - 1.15, b - 0.45, FL + 1.75, FL + 2.2, 0x23262a, -0.2); [l.sheet(k, 'lit render', b - 1.07, b - 0.6 - 0.1 * (q % 2), FL + 2.08 - 0.09 * q, FL + 2.11 - 0.09 * q, 0xe9e4d6, -0.195) for q in range(4)]


for e in (-1, 1):
    for g in (-1, 1):
        v0, v1 = sorted((e * (VI + 0.45), e * (IE - 0.35))); l = Line((g * W, v0), (g * W, v1), (-g, 0))
        for i in range(7): a, b = l.L * i / 7, l.L * (i + 1) / 7; stall(l, a, b, SOLD[(i * 3 + (e > 0) * 5 + (g > 0) * 2) % len(SOLD)], i)
        both(l.a, l.b, l.n, FL + 3.2); l.block(k, 'lit wood', -0.03, 0.03, -(D - W), 0, FL, FL + 2.55, MAHOG, 'b'); l.block(k, 'lit wood', l.L - 0.03, l.L + 0.03, -(D - W), 0, FL, FL + 2.55, MAHOG, 'b'); ball(l, l.L, 0.0, Z + 0.4, 0.105, DARK_)
        q = Line((g * D, e * (VI + 0.45)), (g * IN, e * (VI + 0.45)), (0, -e)); q.block(k, 'lit wood', 0, q.L, -0.05, 0, FL, FL + 2.75, dim(MAHOG, 0.95), 'bi')
        for s in (0, l.L): q = l.p(s), l.p(s, -(IN - W)); both(*q, (0, -1 if s == 0 else 1), FL + 3.2)
        tiles(k, 'lit strips', box(min(g * W, g * D), v0, max(g * W, g * D), v1), FL + 0.01, 2.5, 0x8a6a4a, 1); tiles(k, 'lit wood', box(min(g * (D - 0.05), g * IN), v0, max(g * (D - 0.05), g * IN), v1), FL + 2.75, 2.6, 0x8a7a68, 1)

# ---------------------------------------------------------------- the walls between the halls and the cross house: plaster, a low round arch of white stones over the way, a clock
AW, ASP, ARI = 4.7, FL + 3.05, 0.75; o = UI; gap = arch(o, AW, FL, ASP, ARI, 14)
def voussoirs(l, s):
    n = 11; r = (AW / 2 + 0.05); g0 = 0.0
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n; f = lambda t, q: (s - (r + q) * math.cos(t), ASP + (ARI + 0.05 + q * 0.92) * math.sin(t)); d = 0.55 if i != n // 2 else 0.78
        P = [f(t0 + 0.012, 0), f(t1 - 0.012, 0), f(t1 - 0.012, d), f(t0 + 0.012, d)]; k.face('lit render', [l.P(x, 0.09 if i != n // 2 else 0.14, y) for x, y in P], 0xf0eee6, l.N); Q = [f(t0, d if i != n // 2 else 0.55), f(t1, d if i != n // 2 else 0.55), f(t1, 0.64), f(t0, 0.64)]
        if i != n // 2: k.face('lit render', [l.P(x, 0.06, y) for x, y in Q], 0x9a4a38, l.N)
    for e in (-1, 1): l.block(k, 'lit render', s + e * (r + 0.3) - 0.36, s + e * (r + 0.3) + 0.36, 0, 0.16, ASP - 0.2, ASP, 0xf0eee6, 'i')
for e in (-1, 1):
    l = Line((-UI, e * VI), (UI, e * VI), (0, -e)); q = Line((-UI, e * (VI + 0.4)), (UI, e * (VI + 0.4)), (0, e))
    face(k, 'lit render', l, sheet(0, l.L, FL, 8.8).difference(gap), 2.4, CREAM); hallside = Polygon([(o - IN, FL), (o + IN, FL), (o + IN, 6.2), (o + 4.6, 7.3), (o + 4.6, 8.45), (o, 9.72), (o - 4.6, 8.45), (o - 4.6, 7.3), (o - IN, 6.2)]); face(k, 'lit render', q, hallside.difference(gap), 2.4, PLAST); reveal(k, l, gap, 0, 0.4, WHITE_, foot=False)
    voussoirs(l, o); voussoirs(q, o); dial(k, q, o, 7.75, 0.36, 0.05, (10, 9), 0xdfe9ea, 0x3f6f86)
    for g in (-1, 1): a, b = sorted((o + g * AW / 2, o + g * UI)); both(l.p(a), l.p(b), l.n, 8); l.block(k, 'lit wood', min(o + g * (AW / 2 + 0.7), o + g * 8.55), max(o + g * (AW / 2 + 0.7), o + g * 8.55), 0, 0.05, FL, FL + 1.1, 0x5b6a70, 'iaz')
    for g in (-1, 1):                                                    # (flat pilasters between shallow fields, the cornice)
        for s in (3.35, 8.35): c = o + g * s; l.block(k, 'lit render', c - 0.28, c + 0.28, 0, 0.09, FL, 8.1, dim(CREAM, 1.04), 'itb'); l.block(k, 'lit render', c - 0.34, c + 0.34, 0, 0.13, 7.82, 8.1, WHITE_, 'i')
        a, b = sorted((o + g * 3.9, o + g * 7.8)); fr = sheet(a, b, FL + 1.6, 7.4); band(k, l, fr, 0.09, dim(CREAM, 1.06), 0, 0.045, open_foot=False)
    l.block(k, 'lit render', 0, l.L, 0, 0.16, 8.1, 8.3, WHITE_, 'iaz'); l.block(k, 'lit render', 0, l.L, 0, 0.09, 8.3, 8.42, WHITE_, 'iaz')
    for i in range(6): a, b = -UI + 2 * UI * i / 6, -UI + 2 * UI * (i + 1) / 6; k.face('lit boards', [(a, e * VI, 8.8), (b, e * VI, 8.8), (b, 0, 11.3), (a, 0, 11.3)], dim(SHEET_, 0.98 if i % 2 else 1.0), (0, 0, -1), uv=[(0, a * 2), (0, b * 2), (5.7, b * 2), (5.7, a * 2)])
    for u in (-5.7, -2.9, 0, 2.9, 5.7): k.bar('lit metal', (u, e * VI, 8.7), (u, 0, 11.15), 0.1, 0.16, STEEL_, 'az')
    for f_ in (0.33, 0.66): k.bar('lit metal', (-UI, e * VI * f_, 8.7 + 2.45 * (1 - f_) - 0.02), (UI, e * VI * f_, 8.7 + 2.45 * (1 - f_) - 0.02), 0.06, 0.08, STEEL_, 'az')
for u in (-5.7, 0, 5.7): k.bar('lit metal', (u, -VI, 8.75), (u, VI, 8.75), 0.05, 0.07, STEEL_, 'az'); k.bar('lit metal', (u, 0, 8.75), (u, 0, 11.1), 0.04, 0.04, STEEL_, 'az')

# ---------------------------------------------------------------- the cross house: its gables' great windows round the doors, the coffee counter, tables
for g in (-1, 1):
    l = Line((g * UI, -VI), (g * UI, VI), (-g, 0)); L = l.L; w = arch(L / 2, 6.4, FL, 5.9, 2.7, 16); dr = sheet(L / 2 - 1.65, L / 2 + 1.65, FL, HEAD)
    face(k, 'lit render', l, Polygon([(0, FL), (L, FL), (L, 8.8), (L / 2, 11.3), (0, 8.8)]).difference(w), 2.4, CREAM); window(k, l, w.intersection(sheet(0, L, HEAD + 0.27, 12)), 0.14, WHITE_, bars=(13, 6), glow=2.0, thick=0.045); band(k, l, w, 0.2, WHITE_, 0, 0.08)
    for a, b in ((L / 2 - 3.2, L / 2 - 1.65), (L / 2 + 1.65, L / 2 + 3.2)): window(k, l, sheet(a, b, FL + 0.9, HEAD), 0.14, WHITE_, bars=(3, 5), glow=0.7, thick=0.045); l.block(k, 'lit wood', a, b, -0.1, 0.06, FL, FL + 0.9, 0x5b6a70, 'ib')
    for s in (-1, 1): l.block(k, 'lit render', L / 2 + s * 1.85 - 0.2, L / 2 + s * 1.85 + 0.2, -0.14, 0.06, FL, 8.0, WHITE_, 'bi')
    l.block(k, 'lit render', L / 2 - 3.2, L / 2 + 3.2, -0.14, 0.08, HEAD, HEAD + 0.27, WHITE_, 'i')
    for a, b in ((0, L / 2 - 1.65), (L / 2 + 1.65, L)): both(l.p(a), l.p(b), l.n, 9)
BLACKB, OAKY = 0x25343a, 0xb98a55                                           # (the coffee counter in the north-east corner)
c = Line((3.3, -2.3), (6.7, -2.3), (0, 1)); panelled(k, c, 0, c.L, 1.0, 0xe6dcc8, 0.42, -0.1, 0.1, cap=0xf2ede2); post(5.0, -2.45, 1.75, 0.35, FL + 1.3); s_ = Line((3.3, -4.6), (3.3, -2.3), (-1, 0)); panelled(k, s_, 0, s_.L, 1.0, 0xe6dcc8, 0.42, -0.1, 0.1, cap=0xf2ede2); post(3.45, -3.5, 0.3, 1.2, FL + 1.3)
c.block(k, 'lit metal', 0.3, 2.0, -0.42, 0.04, FL + 1.34, FL + 1.37, 0x2a2624, ''); [k.face('clear', [c.P(0.3, o_, FL + 1.0), c.P(2.0, o_, FL + 1.0), c.P(2.0, o_, FL + 1.35), c.P(0.3, o_, FL + 1.35)], 0x9fb0b0, c.N) for o_ in (0.03,)]; lumps(c, 0.4, 1.9, -0.38, -0.02, FL + 1.0, 0.09, 0.1, BREAD, 1.3)
c.block(k, 'lit metal', 2.4, 3.1, -0.4, -0.05, FL + 1.0, FL + 1.42, 0xb9bcbe, 'b'); b_ = Line((4.4, -4.75), (7.6, -4.75), (0, 1)); SHELVES['x'] = (0.3, 0.2, (0x7a4a2c, 0xe9e2d2, 0x3a4a3a, 0xc9a25a, 0xf4f1ea)); shelf(k, b_, 0, 3.2, 'x', 0.4, 6, FL + 0.6, 0.46, OAKY); b_.block(k, 'lit wood', -0.05, 3.25, 0, 0.42, FL, FL + 0.7, OAKY, 'ib'); post(6.0, -4.6, 1.65, 0.25, FL + 3)
for a, z in ((0.1, 0), (2.1, 1)):
    b_.block(k, 'lit render', a, a + 0.95, 0.44, 0.47, FL + 1.9, FL + 3.3, BLACKB, 'i'); letters(k, b_, a + 0.48, FL + 3.0, 'KAHVIA' if not z else 'KEITTOA', 0.17, 0xf4f1ea, 0.48, 'lit render'); [b_.sheet(k, 'lit render', a + 0.12, a + 0.55 + 0.1 * (q % 3), FL + 2.78 - 0.12 * q, FL + 2.81 - 0.12 * q, 0xd9d6cc, 0.476) for q in range(6)]
    b_.block(k, 'lit metal', a + 0.4, a + 0.52, 0.5, 0.95, FL + 3.42, FL + 3.46, 0x1d1b1a, ''); H.lamps.append((*b_.p(a + 0.45, 1.3), FL + 3.3, 1.4))
for u, v, m in ((-5.4, -3.6, 3.2), (5.6, 3.7, 3.4)):                        # (long pale tables, stools of steel)
    table(k, u, v, (1, 0), m, 0.8, 0xe9e4da, 0.92); post(u, v, m / 2, 0.5, FL + 1.2)
    for i in range(4):
        for e in (-1, 1): x, z = u - m / 2 + m * (i + 0.5) / 4, v + e * 0.72; k.lathe('lit metal', x, z, [(0.16, FL + 0.62), (0.17, FL + 0.66), (0.0, FL + 0.66)], 0x5f7a78, 7, cap=False); [k.bar('lit metal', (x + 0.1 * math.cos(q), z + 0.1 * math.sin(q), FL + 0.62), (x + 0.19 * math.cos(q), z + 0.19 * math.sin(q), FL), 0.025, 0.025, 0x5f7a78, 'az') for q in (0.8, 2.4, 3.9, 5.5)]
for u, v in ((-4.2, 3.9), (-6.6, 3.9)): cafe(k, u, v, 0x7a4a34, 3)
for u, v in ((-8.0, 2.45), (8.0, 2.45), (-8.0, -2.45)): plant(k, u, v, 1.5, 0.34, 0x8a5a40)
for u, v in ((-4.4, 0), (4.4, 0)): globes(k, u, v, 6.4, 8.8, 0.24, 4, 0.55, power=1.5, stem=0x3a4a55)
for e in (-1, 1):
    for x in (*X, 39.8): u, v = 0, e * (x - BAY); k.bar('lit metal', (u, v, 6.9), (u, v, 9.6), 0.03, 0.03, 0x55504a, 'az'); k.lathe('lit render', u, v, [(0.34, 6.6), (0.3, 6.68), (0.1, 6.8), (0.06, 6.9), (0.0, 6.9)], ENAMEL, 11, cap=False); m = len(k.f); k.lathe('lamp', u, v, [(0.0, 6.55), (0.15, 6.56), (0.3, 6.62)], 0xffeccb, 11, cap=False); [setattr(f, 'lit', True) for f in k.f[m:]]; H.lamps.append((u, v, 6.4, 2.2))
end(power=1.35, sky=(0.5, 0.54, 0.66))
