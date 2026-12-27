"""The Upside Down House in Tartu (Tagurpidi Maja, by the national museum): a pink boarded house that stands on the tip of its black roof, its ground floor up in the air, leaning
two ways, in a garden of pale gravel with round beds inside a boardwalk; the ticket house beside it is black.

Its outline, its lean and the height of its floor are the Land Board's laser flight of 2024, the garden the air photo's, the rest was read off the published photographs (pink as it is
in 2026; the air photo of 2024 still has it yellow). A car meets the map's own house where it stood.

    /tmp/bv/bin/python tools/tartu/blender/tagurpidi.py
"""
import math

from tartu import Kit, M, Site, dim
import parts

parts.hold(0.75)
O = (2494.3, 1305.5)
S = Site('tagurpidi', O, 21.4); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 25.2, f)
PINK, WHITE, SOFF, SLAB, BLACK, DECK, IRON, GLASS = 0xeeaab2, 0xf1eeea, 0xb9b3ab, 0x9a9a9c, 0x33343c, 0x8f8d90, 0x4a4c54, 0x4a5563
Y0, GU, GV = 29.95, -0.131, -0.122                                               # the floor's height over the middle, how it falls along u and v
L_ = math.sqrt(1 + GU * GU + GV * GV); N = (-GU / L_, -GV / L_, 1 / L_)         # (its upper side looks this way; "down" into the house is the other)


def X(u, v, h):
    """A place in the house as it was drawn: u, v over its floor plan, h metres up from its floor, which here is h metres down."""
    return (u - N[0] * h, v - N[1] * h, Y0 + GU * u + GV * v - N[2] * h)


def D(u, v, h):
    """A way in the house."""
    return (u - N[0] * h, v - N[1] * h, GU * u + GV * v - N[2] * h)


def quad(part, pts, col, out, to=t): to.face(part, [X(*p) for p in pts], col, D(*out))


def box(part, u0, u1, v0, v1, h0, h1, col, skip='', to=t):
    for key, P, n in (('l', [(u0, v0, h0), (u0, v1, h0), (u0, v1, h1), (u0, v0, h1)], (-1, 0, 0)), ('r', [(u1, v0, h0), (u1, v1, h0), (u1, v1, h1), (u1, v0, h1)], (1, 0, 0)),
                      ('n', [(u0, v0, h0), (u1, v0, h0), (u1, v0, h1), (u0, v0, h1)], (0, -1, 0)), ('s', [(u0, v1, h0), (u1, v1, h0), (u1, v1, h1), (u0, v1, h1)], (0, 1, 0)),
                      ('b', [(u0, v0, h0), (u1, v0, h0), (u1, v1, h0), (u0, v1, h0)], (0, 0, -1)), ('t', [(u0, v0, h1), (u1, v0, h1), (u1, v1, h1), (u0, v1, h1)], (0, 0, 1))):
        if key not in skip: quad(part, P, col, n, to)


q = t.small()
A, B = 4.3, 7.15                                                                 # half its width and its length
EAVE, RIDGE, OV = 3.55, 8.05, 0.62                                               # where the roof begins, its ridge, how far it hangs over
FL = 0.42                                                                        # the thickness of the floor that is on top now
rise = (RIDGE - EAVE) / (A + OV)                                                  # the roof's pitch
under = lambda u: EAVE + (A + OV - abs(u)) * rise                                 # the roof's height over a place across


class Wall:
    """One side of the house: s along it, o out of it, h from the floor. at: its foot's start, d: its way, n: out."""
    def __init__(self, at, d, n): self.at, self.d, self.n = at, d, n
    def P(self, s, o, h): return (self.at[0] + self.d[0] * s + self.n[0] * o, self.at[1] + self.d[1] * s + self.n[1] * o, h)
    def quad(self, part, pts, col, out=(0, 1, 0), to=t): quad(part, [self.P(*p) for p in pts], col, (self.d[0] * out[0] + self.n[0] * out[1], self.d[1] * out[0] + self.n[1] * out[1], out[2]), to)
    def box(self, part, s0, s1, o0, o1, h0, h1, col, skip='', to=t):
        a, b = self.P(s0, o0, 0), self.P(s1, o1, 0); box(part, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), h0, h1, col, skip, to)

    def boards(self, s0, s1, h0, h1):
        """Upright boarding with thin strips over its joints; h1 may be a function of s."""
        g = h1 if callable(h1) else (lambda s: h1); n = max(1, round((s1 - s0) / 1.1))
        for i in range(n): a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; self.quad('plaster', [(a, 0, h0), (b, 0, h0), (b, 0, g(b)), (a, 0, g(a))], PINK)
        m = max(1, round((s1 - s0) / 0.24))
        for i in range(1, m):
            s = s0 + (s1 - s0) * i / m; w = 0.022
            if g(s) - h0 > 0.2: self.quad('paint', [(s - w, 0.02, h0), (s + w, 0.02, h0), (s + w, 0.02, g(s)), (s - w, 0.02, g(s))], dim(PINK, 0.88), to=q)

    def trim(self, s0, s1, h, w=0.17): self.box('paint', s0, s1, 0, 0.045, h, h + w, WHITE)
    def post(self, s, h0, h1, w=0.17): self.box('paint', s - w / 2, s + w / 2, 0, 0.05, h0, h1, WHITE)

    def win(self, s, h0, w=1.15, high=1.45, door=False):
        """A window with its small panes at the top (which is below now) in a white frame."""
        a, b, h1 = s - w / 2, s + w / 2, h0 + high; self.quad('glass', [(a, 0.03, h0), (b, 0.03, h0), (b, 0.03, h1), (a, 0.03, h1)], GLASS); c = 0.13
        for x0, x1, y0, y1 in ((a - c, a, h0 - c, h1 + c), (b, b + c, h0 - c, h1 + c), (a, b, h0 - c, h0), (a, b, h1, h1 + c)): self.box('paint', x0, x1, 0, 0.09, y0, y1, WHITE)
        self.box('paint', s - 0.04, s + 0.04, 0.03, 0.075, h0, h1, WHITE); m = h0 + high * 0.68; self.box('paint', a, b, 0.03, 0.075, m - 0.03, m + 0.03, WHITE)
        for x in (s - w / 4, s + w / 4): self.box('paint', x - 0.018, x + 0.018, 0.03, 0.06, m, h1, WHITE, to=q)


# ---------------------------------------------------------------- the floor (on top), the walls
def slab(u0, u1, v0, v1): box('concrete', u0 - 0.42, u1 + 0.42, v0 - 0.42, v1 + 0.42, -0.12, 0.1, SLAB); box('paint', u0 - 0.36, u1 + 0.36, v0 - 0.36, v1 + 0.36, 0.1, 0.2, WHITE); box('wood', u0 - 0.05, u1 + 0.05, v0 - 0.05, v1 + 0.05, 0.2, FL + 0.22, SOFF, 'bt')


NOTCH = 1.45                                                                     # (how much shorter the north end is beside its small porch)
slab(-A, A, -B + NOTCH, B); slab(-A, -0.5, -B, -B + NOTCH + 1); slab(A, 7.1, -2.6, 3.3); slab(-6.1, -A, -0.8, 2.7)
W0 = FL + 0.2
ends = {1: Wall((A, B), (-1, 0), (0, 1)), -1: Wall((-A, -B + NOTCH), (1, 0), (0, -1))}
for g, W in ends.items():
    lim = lambda s: under(s - A) - 0.12
    W.boards(0, 2 * A, W0, lim); W.trim(0, 2 * A, W0); W.trim(0, 2 * A, 2.95); W.post(0.09, W0, EAVE + 0.3); W.post(2 * A - 0.09, W0, EAVE + 0.3)
    if g > 0: [W.win(s, 1.25) for s in (2.2, 6.4)]; [W.win(s, 4.2, 1.05, 1.35) for s in (3.4, 5.2)]
    else: W.win(6.6, 1.25); W.win(A, 4.2, 1.15, 1.4)
    # a round vent, two small ones by the tip
    for s in (A - 0.7, A + 0.7): W.box('paint', s - 0.14, s + 0.14, 0, 0.06, 6.3, 6.58, WHITE)
for g in (1, -1):
    v0, v1 = -B + NOTCH, B; W = Wall((A * g, v0 if g > 0 else v1), (0, g), (g, 0)); L = v1 - v0; W.boards(0, L, W0, EAVE + 0.45); W.trim(0, L, W0); W.trim(0, L, 2.95); W.post(0.09, W0, EAVE + 0.4); W.post(L - 0.09, W0, EAVE + 0.4)
    for s in ((1.6, L - 1.9) if g > 0 else (2.2, L - 2.0)): W.win(s, 1.25)
# ---------------------------------------------------------------- the roof it stands on
def verge(a, b):
    """The white board along a gable's edge."""
    t.bar('paint', X(*a), X(*b), 0.1, 0.34, WHITE, '')


v0, v1 = -B + NOTCH - 0.5, B + 0.55
for g in (1, -1):
    E, R = (A + OV) * g, 0.0
    P = [(E, v0, EAVE), (E, v1, EAVE), (R, v1, RIDGE), (R, v0, RIDGE)]
    quad('concrete', [(p[0], p[1], p[2] + 0.17) for p in P], BLACK, (g * 0.7, 0, 1)); quad('wood', P, 0xc9b49a, (-g * 0.7, 0, -1))
    n = 26
    for i in range(n + 1): v = v0 + (v1 - v0) * i / n; q.bar('metal', X(E, v, EAVE + 0.2), X(R, v, RIDGE + 0.2), 0.045, 0.07, 0x4b4d57, 'az')
    for v in (v0, v1): verge((E, v, EAVE + 0.02), (R, v, RIDGE + 0.02))
    box('paint', min(E, E + g * 0.07), max(E, E + g * 0.07), v0, v1, EAVE - 0.05, EAVE + 0.24, WHITE); t.bar('metal', X(E + g * 0.12, v0, EAVE + 0.02), X(E + g * 0.12, v1, EAVE + 0.02), 0.12, 0.1, IRON, '')


def gable(g, reach, c, w, e, r, back):
    """A cross gable on the long side g: its own small roof (eave e, ridge r) over a front w wide round c, `reach` out from the middle; pink boards under a white edge."""
    W = Wall((reach * g, c - w / 2 if g > 0 else c + w / 2), (0, g), (g, 0)); m = w / 2; o = 0.45; h = lambda s: e + (m + o - abs(s - m)) * (r - e) / (m + o) - 0.1; W.boards(0, w, e - 0.1, h); W.trim(-0.02, w + 0.02, e - 0.24, 0.2)
    for s in (-1, 1):
        v = c + s * (m + o); P = [((reach + 0.45) * g, v, e), (back * g, v, e), (back * g, c, r), ((reach + 0.45) * g, c, r)]
        quad('concrete', [(p[0], p[1], p[2] + 0.15) for p in P], BLACK, (0, s * 0.7, 1)); quad('wood', P, 0xc9b49a, (0, -s * 0.7, -1)); verge(P[0], P[3]); n = 7
        for i in range(n + 1): u = (reach + 0.45 + (back - reach - 0.45) * i / n) * g; q.bar('metal', X(u, v, e + 0.18), X(u, c, r + 0.18), 0.045, 0.07, 0x4b4d57, 'az')


def rail(u0, v0, u1, v1, h0, h1):
    """A balustrade of white slats between two rails."""
    n = max(2, round(math.hypot(u1 - u0, v1 - v0) / 0.17))
    for h in (h0, h1): t.bar('paint', X(u0, v0, h), X(u1, v1, h), 0.09, 0.09, WHITE, '')
    for i in range(1, n): e = i / n; u, v = u0 + (u1 - u0) * e, v0 + (v1 - v0) * e; q.bar('paint', X(u, v, h0), X(u, v, h1), 0.035, 0.07, WHITE, 'az')


# the balconies on the garden's side: two storeys of white slats between posts, glass doors behind, a gable under them
gable(1, 6.9, 0.35, 5.5, 5.75, 8.0, 2.6)
for h in (3.0, 5.35): box('paint', A, 7.05, -2.55, 3.25, h, h + 0.3, WHITE); box('wood', A, 6.95, -2.45, 3.15, h - 0.03, h, 0xb98d62, 'lrnst')
for v in (-2.45, 3.15):
    box('paint', 6.8, 7.0, v - 0.1, v + 0.1, FL, 5.6, WHITE, 'bt'); box('plaster', A, A + 0.9, v - 0.06, v + 0.06, FL, 5.6, PINK, 'bt')
    for h in (FL + 0.28, 3.42): rail(A + 0.9, v, 6.8, v, h, h + 0.95)
for h in (FL + 0.28,): rail(6.9, -2.35, 6.9, 3.05, h, h + 0.95)
rail(6.9, 1.0, 6.9, 3.05, 3.42, 4.37)
W = Wall((A, -2.45), (0, 1), (1, 0)); W.boards(0, 5.6, 3.3, 5.4)
for s in (1.0, 2.8, 4.6): W.win(s, 0.9, 1.25, 1.95); W.win(s, 3.45, 1.25, 1.75)
# the small bay across from them, and the porch at the north end with its own little roof
gable(-1, 5.95, 0.95, 3.2, 3.55, 5.0, 3.6); W = Wall((-5.95, 2.55), (0, -1), (-1, 0)); W.boards(0, 3.2, W0, 3.5); W.post(0.09, W0, 3.5); W.post(3.11, W0, 3.5); W.win(1.6, 1.2, 1.5, 1.5)
for v, n in ((2.55, 1), (-0.65, -1)): quad('plaster', [(-5.95, v, W0), (-A, v, W0), (-A, v, 3.6), (-5.95, v, 3.6)], PINK, (0, n, 0))
box('concrete', -A - 0.3, -0.3, -B - 0.35, -B + NOTCH, 2.95, 3.3, BLACK); box('paint', -A - 0.32, -0.28, -B - 0.4, -B - 0.33, 2.9, 3.34, WHITE); box('wood', -A - 0.2, -0.4, -B - 0.25, -B + NOTCH, 2.92, 2.95, 0xb98d62, 'lrnst')
for u in (-A + 0.15, -0.65): box('metal', u - 0.07, u + 0.07, -B + 0.05, -B + 0.19, FL, 2.95, IRON, 'bt')
W = ends[-1]; W.box('wood', 1.3, 2.4, 0, 0.08, W0 + 0.05, 2.75, 0x6f5140)
# downpipes, the ladder up the end, the aerial, a chimney that hangs
for u, v, o in ((A, -B + NOTCH + 0.35, 1), (A, B - 0.4, 1), (-A, B - 0.4, -1), (7.0, 3.35, 1)): t.tube('metal', [X(u + 0.1 * o, v, FL), X(u + 0.1 * o, v, EAVE - 0.25), X(u + 0.55 * o, v, EAVE)], 0.055, IRON, 6)
for u in (3.35, 3.8): t.tube('metal', [X(u, B + 0.32, -1.2), X(u, B + 0.32, 5.0)], 0.03, 0x3a3b42, 5)
for i in range(17): q.tube('metal', [X(3.35, B + 0.32, 0.1 + 0.3 * i), X(3.8, B + 0.32, 0.1 + 0.3 * i)], 0.018, 0x3a3b42, 4)
q.tube('metal', [X(3.35, B + 0.32, -1.2), X(3.35, B - 0.1, -1.55), X(3.35, B - 0.5, -1.2), X(3.35, B - 0.5, 0)], 0.028, 0x3a3b42, 5); q.tube('metal', [X(3.8, B + 0.32, -1.2), X(3.8, B - 0.1, -1.55), X(3.8, B - 0.5, -1.2), X(3.8, B - 0.5, 0)], 0.028, 0x3a3b42, 5)

# ---------------------------------------------------------------- the ground: stairs, boulders, garden
gy = lambda u, v: float(M.ground(*[a + b for a, b in zip(t.P(u, v)[:2], S.o)]))
top = X(7.0, -0.9, 5.35)[2]; g0 = gy(12.4, -0.9); n = 11
for i in range(n):
    e = (i + 0.5) / n; u, y = 7.4 + 4.6 * i / n, top + (g0 + 0.12 - top) * e; t.box('metal', u, u + 0.44, -1.5, -0.25, y - 0.04, y, 0x80838c, '')
for v in (-1.55, -0.2):
    t.bar('metal', (7.0, v, top - 0.1), (12.0, v, g0 + 0.02), 0.07, 0.24, 0x6d7079, ''); t.bar('metal', (7.0, v, top + 0.98), (12.0, v, g0 + 1.05), 0.05, 0.05, 0x6d7079, '')
    for i in range(17): e = i / 16; u, y = 7.0 + 5.0 * e, top + (g0 - top) * e; q.bar('metal', (u, v, y), (u, v, y + 0.98), 0.025, 0.025, 0x6d7079, 'az')
import random
R_ = random.Random(7)
for i in range(64):                                                              # (the heap of stones under the tip)
    a, r = R_.uniform(0, 6.283), abs(R_.gauss(0, 1.0)); u, v = -0.9 + math.cos(a) * r * 1.5, R_.uniform(-6.6, 6.9) + math.sin(a) * r * 0.4; h = R_.uniform(0.22, 0.75) if i % 6 else R_.uniform(0.9, 1.25); y = gy(u, v)
    t.lathe('stone', u, v, [(h * 0.55, y - 0.15), (h * 0.72, y + h * 0.22), (h * 0.5, y + h * 0.55), (0.02, y + h * 0.66)], dim((0x9d9690, 0xb3a79c, 0x8b8a90)[i % 3], R_.uniform(0.9, 1.08)), 6)

w = S.turn(k, O, 0, f); G = lambda x, z: float(M.ground(x, z)); uv = lambda x, z: (x - O[0], z - O[1])
RING = [(2495.7, 1284.9), (2511.6, 1292.0), (2514.2, 1299.5), (2506.9, 1313.0), (2505.0, 1319.9), (2501.4, 1323.8), (2480.0, 1318.6), (2476.8, 1310.5), (2487.1, 1288.1)]
YARD = [(2512.6, 1293.6), (2520, 1298), (2525, 1298.2), (2527, 1301), (2526, 1304.5), (2521.8, 1307), (2520.6, 1314), (2519.8, 1319), (2517.2, 1324.6), (2508.2, 1320.6), (2505.4, 1319.6), (2507.2, 1313), (2514.6, 1299.6)]
for P in (RING, YARD): S.ground('gravel', *P); S.clear(*P)


def strip(a, b, w0, w1, up, col, part='wood', to=w):
    """A flat strip along a-b (x, z), from w0 to w1 to its right, lying on the ground."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); m = (-d[1], d[0]); n = max(1, round(L / 2)); p = lambda s, o: (a[0] + d[0] * s + m[0] * o, a[1] + d[1] * s + m[1] * o)
    for i in range(n): C = [p(L * i / n, w0), p(L * (i + 1) / n, w0), p(L * (i + 1) / n, w1), p(L * i / n, w1)]; to.face(part, [(*uv(*c), G(*c) + up) for c in C], col, (0, 0, 1))


for a, b in [*zip(RING, RING[1:] + RING[:1]), ((2506.8, 1313.2), (2501.0, 1310.2))]:
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); strip(a, b, -0.6, 0.62, 0.09, DECK, 'boards')
    for o in (-0.6, 0.62):
        m = (-d[1] * o, d[0] * o); w.bar('wood', (*uv(a[0] + m[0], a[1] + m[1]), G(*a) + 0.06), (*uv(b[0] + m[0], b[1] + m[1]), G(*b) + 0.06), 0.06, 0.14, dim(DECK, 0.85), '')
def tuft(u, v, y, h, kind):
    """A plant in a bed: a handful of leaves, and three tulips on their stems beside every other one."""
    to, col = w.small(), (0x6d8a50, 0x8aa362, 0x8a5058, 0x769457)[kind]
    for j in range(7):
        a = 0.9 * j + kind; l, o = h * (0.55 + 0.1 * (j % 3)), (-math.sin(a) * 0.035, math.cos(a) * 0.035); m = (u + math.cos(a) * l * 0.35, v + math.sin(a) * l * 0.35); e = (u + math.cos(a) * l, v + math.sin(a) * l)
        for s in (-1, 1): to.face('lawn', [(u, v, y), (m[0] + o[0], m[1] + o[1], y + h * 0.75), (*e, y + h), (m[0] - o[0], m[1] - o[1], y + h * 0.75)], col, (-s * math.cos(a), -s * math.sin(a), s * 0.6))
    if kind < 2:
        for j in range(3): a = 2.1 * j + u; x, z_ = u + 0.17 * math.cos(a), v + 0.17 * math.sin(a); t_ = y + 0.34 + 0.05 * j; to.tube('lawn', [(x, z_, y), (x, z_, t_)], 0.008, 0x7d9a5c, 3); to.lathe('paint', x, z_, [(0.012, t_), (0.034, t_ + 0.03), (0.024, t_ + 0.085)], (0xe58fa0, 0xf2e6b8, 0xd9707f, 0xf3f0ec)[int(u * 3 + v) % 4], 5)


for x, z, r, kind in ((2493, 1293, 3.2, 0), (2501.2, 1292.7, 1.6, 1), (2505.5, 1299.7, 3.8, 0), (2506, 1306.6, 1.9, 1), (2484, 1312.2, 3.5, 0), (2489.5, 1316.5, 1.9, 0), (2494.8, 1318.7, 1.3, 2), (2500.6, 1317.7, 2.9, 0), (2515, 1311.6, 2.4, 2), (2510.3, 1317.8, 1.2, 2), (2515.2, 1320, 1.8, 2), (2484.4, 1305.2, 1.4, 1)):
    n = 28; y = G(x, z); c = uv(x, z); P = [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; up = lambda u, v: float(M.ground(u + O[0], v + O[1]))
    for a, b in zip(P, P[1:]): w.face('lawn', [(*a, up(*a) + 0.04), (*b, up(*b) + 0.04), (*c, y + 0.14)], (0x809a5c, 0x7f8f60, 0x7d6a54)[kind], (0, 0, 1))
    for i in range(round(r * r * 1.1) + 4): a, e = R_.uniform(0, 6.283), r * math.sqrt(R_.random()) * 0.88; tuft(c[0] + e * math.cos(a), c[1] + e * math.sin(a), up(c[0] + e * math.cos(a), c[1] + e * math.sin(a)) + 0.08, R_.uniform(0.2, 0.42), R_.randrange(4))

# ---------------------------------------------------------------- the ticket house: black boards, glass to the garden
g = min(G(2508, 1322), G(2514, 1330))
C = S.turn(k, (2510.7, 1326.3), 24.0, f); H = 3.1
for p0, p1 in (((-4.3, 3.6), (4.3, 3.6)), ((4.3, 3.6), (4.3, -3.6)), ((4.3, -3.6), (-4.3, -3.6)), ((-4.3, -3.6), (-4.3, 3.6))):
    F = C.front(p0, p1, g + H, g - 0.2, 0x3b3a40, part='boards', proud=0.0, yg=lambda s: g, foot=0.2)
    if p0[1] < 0 and p1[1] < 0:
        for s in (1.6, 3.6, 5.6): F.shop(s, 1.8, g + 0.1, g + 2.6, 2, 0x26262c, riser=0.15)
        F.door(7.5, 1.0, g + 0.05, g + 2.3, None, 0, 0x26262c, 1, light=0.0, kind='glass', depth=0.15)
    elif p0[0] > 0 and p1[0] > 0: F.win(3.6, 1.6, g + 0.9, g + 2.2, (2, 1), frame=0x26262c, sill=None)
    F.done(ends='')
C.box('concrete', -4.6, 4.6, -4.4, 3.9, g + H, g + H + 0.28, 0x4b4c55, ''); C.box('wood', -4.5, 4.5, -4.3, -3.6, g + H - 0.03, g + H, 0xb98d62, 'nstlr')
for u in (-4.4, 4.4): C.box('wood', u - 0.07, u + 0.07, -4.3, -4.16, g - 0.1, g + H, 0x3b3a40, 'bt')
S.solid(2510.7, 1326.3, 24.0, 4.3, 3.6, g + H + 0.28)
# a bench by the walk, the flagpole
B_ = S.turn(k, (2513.4, 1303.4), 118, f)
for i in range(3): B_.box('wood', -0.9, 0.9, -0.2 + 0.15 * i, -0.08 + 0.15 * i, G(2513.4, 1303.4) + 0.42, G(2513.4, 1303.4) + 0.47, 0xa98a68, '')
for s in (-0.7, 0.7): B_.box('metal', s - 0.04, s + 0.04, -0.18, 0.2, G(2513.4, 1303.4), G(2513.4, 1303.4) + 0.42, IRON, 'b')

if __name__ == '__main__':
    S.house(2068, 2495, 1305, hide=True, r=20); S.house(2074, 2511, 1326, hide=True)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.4, 18, 0.62, others=[f]); f.shade(0.6, 9, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
