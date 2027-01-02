"""What the drift event of July 2026 sets down at Biķernieki (Martin, 1 Jan 2027: "go frame by frame, investigate every small detail and try to recreate
it in maximum relaism in blender"), read off his recordings; every word on it is made up (rx/banners.py), no firm's:

    /path/to/python-with-bpy tools/riga/bikernieki/blender/drift.py        -> public/data/riga/bake/bikdrift.bin

    dmwall      4.0   the loop's outer wall: pale old panels, 0.95 m, black with rubber a hand over the road, their top edge worn round
    dmclothw, t, p, c   5.0   a printed cloth over a low fence of tubes, sandbags on its feet: white, teal, pink, coral
    dmrow       2.0   a low wall of tyres two high under a black belt, round the lawn inside
    dmtree            the start's lights on a pole by the score line       dmcone, dmconeo   tall cones, yellow and orange
    dmext             the red extinguisher beside the first cone           dmball            a white balloon on a red foot
    dmcan             a can of oil as big as a van, blown up                dmarch            the blown up arch over the start
    dmwedge1, 2, 3    low wedges of foam with a print, on the grass         dmflag            a white feather flag
    dmlounge          red tub chairs under a sunshade                       dmtruss           a camera's tower of scaffolding, nobody on it
    (and the walls of tyres round the corner all three tracks share: packs.py)

A bay lies as walls.py's do; a thing stands on its own foot, v = 0 its front, looking to -v. <name>far is the plain form."""
from rxthings import *
from rxthings import cloth, done, dress, hems, pic, pipe, printed, rod, skin, tint, tubes, wheel, slab, bagof, disc
from rxwalls import CELLS, uvs
from walls import panel, rubber, tyres_row, BLACKS, tyre
import walls
import packs
AIR = 'weave'                                                       # (what blown up things are sewn of)
W_ = lambda a, b: row(AIR, a, 0.05 + 0.9 * (b % 1))


def air(k, R, y0, y1, col, near, seams=0, n=10):
    """Something blown up, upright: R(t, y) -> (u, v) its outline at the height y, t 0 to 1 once round; in quarters, so each knows which way it looks."""
    m = n if near else 3; c = tint(AIR, col) if isinstance(col, int) else col
    for q in range(4):
        o = math.pi * (2 * q + 1) / 4; P = lambda a, b, q=q: (*R((q + a) / 4, y0 + (y1 - y0) * b), y0 + (y1 - y0) * b)
        skin(k, P, 5 if near else 2, m, (math.cos(o), math.sin(o), 0.0), lambda a, b, q=q: row(AIR, (q + a) * 0.35, 0.05 + 0.9 * b), c)


def blower(k, u, v):
    """The fan that keeps it up, its hose and its cable."""
    k.box('paint', u - 0.3, u + 0.3, v, v + 0.5, 0, 0.55, 0x3f4a58); k.lathe('paint', u, v + 0.25, [(0.2, 0.55), (0.2, 0.6), (0.0, 0.6)], 0x25272c, 10)
    pipe(k, [(u, v + 0.05, 0.3), (u, v - 0.5, 0.3)], [0.2, 0.24], 0xd8dadb, AIR, 8); pipe(k, [(u + 0.2, v + 0.5, 0.1), (u + 0.7, v + 1.0, 0.015), (u + 1.8, v + 1.3, 0.015)], 0.014, 0xd6683c, 'plastic', 4)


def guy(k, a, b): pipe(k, [a, b], 0.008, 0xe9e2d2, AIR, 3); bagof(k, b[0], b[1], 0.0, 0.5, 0.28, 0.14, a[0] * 0.7)


# ---------------------------------------------------------------- the walls
@lru_cache(None)
def dmwall1():
    k = panel(4.0, 0.95, 211, 0xc2bfb5, drips=5, chips=3, uneven=0.012, wear=0.07, chamfer=0.035, scuffs=rubber(31, -1.95, 1.9, 0.18, 0.66, 22, 0.75), foot=(0x3f3d3a, 0.24, 0.72), drip=0x77736a)
    return shaded(k, ground=UNDER)
@lru_cache(None)
def dmwall2():
    k = panel(4.0, 0.95, 223, 0xb6b2a6, drips=7, chips=5, uneven=0.016, wear=0.09, chamfer=0.045, scuffs=rubber(37, -1.95, 1.2, 0.14, 0.58, 16, 0.6) + rubber(38, 0.2, 1.95, 0.4, 0.8, 9, 0.5), foot=(0x4a4741, 0.2, 0.6), drip=0x6d695f)
    return shaded(k, ground=UNDER)
def dmwallfar(): return walls.lit(walls.far([dmwall1(), dmwall2()], 4.0, [(0, UNDER), (0, 0.2), (0, 0.62), (0, 0.95)], 0.20, gap=0.014), 0.965)


def clothfence(name, seed, tall=1.1):
    def make():
        k = Kit(seed=seed); L = 5.0; e = L / 2; ph = seed * 1.7
        for u in (-e + 0.04, 0.0, e - 0.04): tubes(k, [((u, 0.05, 0), (u, 0.05, tall + 0.02)), ((u, 0.05, tall - 0.15), (u, 0.72, 0.03)), ((u, 0.05, 0.03), (u, 0.74, 0.03))], 0.019, POLE, True); bagof(k, u + 0.04, 0.55, 0.03, 0.46, 0.26, 0.13, 1.3 + u)
        for y in (0.12, 0.6, tall): tubes(k, [((-e, 0.05, y), (e, 0.05, y))], 0.016, POLE, True)
        V = lambda u, t: 0.012 - 0.02 * abs(math.sin(u * 1.26 + ph)) * math.sin(math.pi * t) - 0.012 * math.sin(u * 4.1 + ph) * (1 - t)
        cloth(k, name, -e + 0.04, e - 0.04, V, lambda u: 0.07 + 0.02 * math.sin(u * 2 + ph), lambda u: tall - 0.02 * abs(math.sin(math.pi * u / 0.9)), nu=14); hems(k, -e, e, V, lambda u: tall, 7)
        k.face('paint', [(-e + 0.05, 0.03, 0.1), (e - 0.05, 0.03, 0.1), (e - 0.05, 0.03, tall - 0.02), (-e + 0.05, 0.03, tall - 0.02)], 0xc9c5bb, BACK)
        return dress(shaded(k, reach=0.5, strength=0.45))
    def plain():
        k = Kit(); L = 5.0; cloth(k, name, -L / 2 + 0.03, L / 2 - 0.03, lambda u, t: 0.0, lambda u: 0.07, lambda u: tall, nu=1, ny=1, tone=lambda *q: 0.94)
        k.face('paint', [(-L / 2, 0.03, 0.07), (L / 2, 0.03, 0.07), (L / 2, 0.03, tall), (-L / 2, 0.03, tall)], 0xb9b5ac, BACK); return k
    return make, plain


def dmrow():
    k = Kit(seed=91); r = random.Random(91); L, n = 2.0, 3; p = L / n
    for i in range(n):
        for j in range(3): tyre(k, -L / 2 + p * (i + 0.5) + 0.03 * (r.random() - 0.5), 0.36 + 0.03 * (r.random() - 0.5), 0.02 + 0.215 * j, 0.325, 0.215, 300 + i * 3 + j, 10, None, BLACKS[(i + j) % 4], top=j == 2)
    for y in (0.2, 0.44): k.box('paint', -L / 2, L / 2, -0.012, 0.022, y, y + 0.13, 0x2b2c31, skip=''); [disc(k, 'metal', u, -0.016, y + 0.065, 0.02, 0x9a9da0, 6) for u in (-0.66, 0.0, 0.66)]
    return dress(shaded(k, reach=0.5, strength=0.5))
def dmrowfar():
    k = Kit(); L = 2.0; k.box('paint', -L / 2, L / 2, 0.05, 0.66, UNDER, 0.64, 0x34353a, skip='bew'); k.face('paint', [(-L / 2, 0.02, 0.2), (L / 2, 0.02, 0.2), (L / 2, 0.02, 0.57), (-L / 2, 0.02, 0.57)], 0x2b2c31, FRONT); return k


# ---------------------------------------------------------------- the start
def dmtree(near=True):
    k = Kit(); H = 2.75; Y = 0xe9c53c
    k.box('paint', -0.45, 0.45, -0.32, 0.32, 0.0, 0.05, 0x4b4d52); tubes(k, [((0, 0, 0.05), (0, 0, H))], 0.035, POLE, near)
    k.box('paint', -0.15, 0.15, -0.09, 0.07, 1.2, H, Y, skip='')
    for i, c in enumerate((0xf0b43c, 0xf0b43c, 0xf0b43c, 0x59d884, 0xd8453f)):
        y = H - 0.18 - 0.28 * i
        for s in (-1, 1):
            if near: disc(k, 'paint', 0.07 * s, -0.094, y, 0.062, 0x23242a, 12); disc(k, 'glow', 0.07 * s, -0.102, y, 0.05, c if i < 4 else dim(c, 0.35), 10)
            elif i < 4: k.face('glow', [(0.07 * s - 0.045, -0.096, y - 0.045), (0.07 * s + 0.045, -0.096, y - 0.045), (0.07 * s + 0.045, -0.096, y + 0.045), (0.07 * s - 0.045, -0.096, y + 0.045)], c, FRONT)
    if near:
        for i in range(5): y = H - 0.1 - 0.28 * i; k.box('paint', -0.15, 0.15, -0.17, -0.09, y, y + 0.012, dim(Y, 0.8), skip='')
        for a in (0.5, 2.6, 4.7): pipe(k, [(0, 0, 1.1), (0.55 * math.cos(a), 0.55 * math.sin(a), 0.03)], 0.014, POLE)
        bagof(k, 0.28, 0.05, 0.05, 0.5, 0.27, 0.13, 1.2); bagof(k, -0.28, -0.03, 0.05, 0.5, 0.27, 0.13, 1.8); pipe(k, [(0, 0.08, 1.3), (0.05, 0.1, 0.5), (0.1, 0.3, 0.02), (0.6, 1.2, 0.015), (0.5, 2.4, 0.015)], 0.011, 0x2c2d33, 'plastic', 4)
    return done(k, near)


def cone_(col, near, seed):
    """As high as a door handle, soft, a little crooked; black rubber under it, tyre marks on it and a hand's breadth of tape."""
    k = Kit(); H = 1.12; n = 16 if near else 6; c = lambda y: 0x33343a if y < 0.05 else dim(col, 0.72) if y < 0.14 else col; lean = lambda y: (0.035 * (y / H) ** 2 * math.sin(seed), 0.03 * (y / H) ** 2 * math.cos(seed))
    k.box('paint', -0.33, 0.33, -0.33, 0.33, 0.0, 0.045, 0x33343a)
    ys = [0.045, 0.1, 0.35, 0.62, 0.88, H] if near else [0.045, H]; R = lambda y: 0.27 * (1 - y / H) + 0.045
    if near: pipe(k, [(*lean(y), y) for y in ys], [R(y) + (0.02 if y < 0.06 else 0) for y in ys], col, 'plastic', n); pipe(k, [(*lean(y), y) for y in (0.5, 0.64)], [R(0.5) + 0.004, R(0.64) + 0.004], 0xeceae4, 'plastic', n); k.lathe('paint', *lean(H), [(0.047, H - 0.005), (0.05, H + 0.01), (0.0, H + 0.012)], dim(col, 0.9), 10)
    else: rod(k, 'paint', [(0, 0, 0.045), (*lean(H), H)], [0.3, 0.05], [dim(col, 0.9), col], n=6, caps='z')
    return done(k, near, 0.4, 0.45)
def dmcone(near=True): return cone_(0xe4d33a, near, 1.0)
def dmconeo(near=True): return cone_(0xe2713c, near, 2.4)


def dmext(near=True):
    k = Kit(); R = 0xc23a38
    if not near: k.box('paint', -0.09, 0.09, -0.09, 0.09, 0, 0.62, R); return done(k, near)
    k.lathe('paint', 0, 0, [(0.085, 0.0), (0.09, 0.02), (0.09, 0.47), (0.075, 0.53), (0.03, 0.56), (0.03, 0.6), (0.0, 0.6)], R, 14); k.lathe('paint', 0, 0, [(0.0915, 0.16), (0.0915, 0.36)], 0xe7e3d8, 14, cap=False)
    k.box('paint', -0.015, 0.1, -0.012, 0.012, 0.61, 0.635, 0x2c2d33, skip=''); k.box('paint', -0.015, 0.11, -0.012, 0.012, 0.66, 0.68, 0x2c2d33, skip=''); pipe(k, [(-0.02, 0, 0.6), (-0.1, 0, 0.58), (-0.125, 0, 0.45), (-0.11, 0, 0.2)], [0.011, 0.011, 0.011, 0.024], 0x2c2d33, 'plastic', 6)
    return done(k, near, 0.3)


def dmball(near=True):
    k = Kit(); r, c0 = 2.15, 3.0; H = c0 + r
    def R(t, y):
        a = 2 * math.pi * t; q = (y - c0) / r; b = r * math.sqrt(max(0.0, 1 - q * q)) if y > c0 - r * 0.72 else max(1.35, r * math.sqrt(max(0.0, 1 - q * q)))
        b *= 1 - (0.018 * abs(math.cos(6 * a)) if near else 0); return b * math.cos(a), b * math.sin(a)
    air(k, R, 0.0, 0.72, 0xc93f3c, near, n=3); air(k, R, 0.72, 1.5, 0xe9e8e4, near, n=4); air(k, R, 1.5, H - 0.001, 0xf0efeb, near, n=14)
    for s in ((0, 1) if near else (0,)):                          # (a band of print round its waist, on the two sides one sees)
        o = 1 if s == 0 else -1
        for i in range(8):
            a0, a1 = (-math.pi / 2 + (q / 8 - 0.5) * 1.7 + s * math.pi for q in (i, i + 1)); ρ = r + 0.012; p = [(ρ * math.cos(a), ρ * math.sin(a), y) for a, y in ((a0, 2.72), (a1, 2.72), (a1, 3.3), (a0, 3.3))]
            k.face('rxprint', p, 0xf0f0f0, (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0), uv=[uvs('teal', q, t) for q, t in ((1 - i / 8, 0), (1 - (i + 1) / 8, 0), (1 - (i + 1) / 8, 1), (1 - i / 8, 1))])
    if near:
        for i in range(6): a = math.pi * i / 3 + 0.3; guy(k, (1.5 * math.cos(a), 1.5 * math.sin(a), 1.3), (2.5 * math.cos(a), 2.5 * math.sin(a), 0.05))
        blower(k, 0.4, 1.9)
    return done(k, near, 0.9, 0.5)


def dmcan(near=True):
    """A can of oil 4.4 m high, blown up: a flat body with soft corners, one shoulder that slants, a handle through it, a cap. LINNARING on its label."""
    k = Kit(); HW, D, H = 1.35, 0.72, 3.5; O = 0xe28a35
    def R(t, y):
        a = 2 * math.pi * t; f = 1 - 0.10 * max(0, 1 - y / 0.5) ** 2; top = clamp((y - 2.5) / 1.0); c, s = math.cos(a), math.sin(a); p = 0.5
        u = HW * f * math.copysign(abs(c) ** p, c); v = D * f * math.copysign(abs(s) ** p, s) * (1 - 0.35 * top ** 2) * (1 + 0.05 * math.cos(u * 1.2))
        if u < 0: u *= 1 - 0.62 * top ** 1.3                       # (the shoulder on the reader's right)
        return u, D + v
    air(k, R, 0.0, H, O, near, n=12); out = [(*R(t / 12, H), H) for t in range(12)]; k.face('paint', out, dim(O, 0.95), UP)
    pipe(k, [(-0.2, D, H - 0.05), (-0.2, D, H + 0.35)], [0.34, 0.30], O, AIR, 14 if near else 6); pipe(k, [(-0.2, D, H + 0.33), (-0.2, D, H + 0.78)], [0.37, 0.35], 0x34353c, AIR, 16 if near else 6, caps=True)
    pipe(k, [(0.9, D, H - 0.3), (0.95, D, H + 0.28), (0.72, D, H + 0.55), (0.15, D, H + 0.5)], [0.26, 0.24, 0.23, 0.2], dim(O, 0.97), AIR, 12 if near else 5)
    y0, y1, z = 0.75, 2.45, -0.045; F = lambda u, y: (u, D - D * (1 + 0.05 * math.cos(u * 1.2)) * (1 - min(0.999, abs(u) / HW) ** 4) ** 0.25 - 0.012, y)
    us = [-1.0 + 0.2 * i for i in range(11)] if near else [-1.0, -0.5, 0.5, 1.0]
    for a, b in zip(us, us[1:]):
        k.face('paint', [F(a, y0), F(b, y0), F(b, y1), F(a, y1)], 0x2c2d36, FRONT)
        for (p, q, cell_) in ((1.55, 2.0, 'white'), (0.82, 1.38, 'finish')):
            G = lambda u, y: (F(u, y)[0], F(u, y)[1] - 0.008, y); k.face('rxprint', [G(a, p), G(b, p), G(b, q), G(a, q)], 0xf0f0f0, FRONT, uv=[uvs(cell_, (1 - x) / 2, t) for x, t in ((a, 0), (b, 0), (b, 1), (a, 1))])
    if near:
        for u in (-HW, HW): guy(k, (u * 0.95, D, 2.3), (u * 1.9, D + 0.3, 0.05)); guy(k, (u * 0.8, D * 1.9, 2.3), (u * 1.3, D * 3.8, 0.05))
        blower(k, 0.3, 2 * D + 0.5)
    return done(k, near, 0.9, 0.5)


ARCH = 9.6                                                           # (half its way through, to the middle of a leg)
def dmarch(near=True):
    """Blown up, deep blue, over the whole road: two legs and a bow, its seams drawn in, a print over the middle."""
    k = Kit(); A, H, r = ARCH, 6.6, 0.78; B, V = 0x3f4fa8, 0xe7e6e1; n = 22 if near else 8; m = 16 if near else 6
    way = [(A * math.copysign(abs(math.cos(t)) ** 0.62, math.cos(t)), 0.0, H * math.sin(t) ** 0.72) for t in (math.pi * i / n for i in range(n + 1))]; way[0] = (A, 0, 0); way[-1] = (-A, 0, 0)
    for i, (a, b) in enumerate(zip(way, way[1:])):
        w = i in ((3, 18) if near else (1, 6)); g = r * (0.965 if near and i % 2 else 1.0); g2 = r * (1.0 if near and i % 2 else 0.965 if near else 1.0)
        pipe(k, [a, tuple((x + y) / 2 for x, y in zip(a, b)), b], [g, r * 1.015, g2], V if w else B, AIR, m, i * 1.1)
    for s in (-1, 1):                                              # (read from both ways: the crown is nearly level there)
        for i in range(6):
            a, b = (-2.6 + 5.2 * q / 6 for q in (i, i + 1)); Y = lambda u: float(np_interp(u, way)); v = s * (r + 0.02)
            p = [(a, v, Y(a) - 0.45), (b, v, Y(b) - 0.45), (b, v, Y(b) + 0.45), (a, v, Y(a) + 0.45)]; f = (lambda u: (2.6 - u) / 5.2) if s < 0 else (lambda u: (u + 2.6) / 5.2)
            k.face('rxprint', p, 0xf0f0f0, (0, s, 0), uv=[uvs('pink', f(a), 0), uvs('pink', f(b), 0), uvs('pink', f(b), 1), uvs('pink', f(a), 1)])
    for u in (-A, A):
        k.lathe('paint', u, 0, [(r * 1.04, 0.0), (r * 1.06, 0.1), (r * 1.0, 0.16)], dim(B, 0.7), m, cap=False)
        if near:
            o = 1 if u > 0 else -1
            for v in (-1.9, 1.9): guy(k, (u, v * 0.3, 2.6), (u + o * 0.9, v, 0.05))
    if near: blower(k, A + 0.1, 1.5)
    return done(k, near, 0.9, 0.45)
def np_interp(u, way):
    w = sorted((p[0], p[2]) for p in way)
    for (a, y0), (b, y1) in zip(w, w[1:]):
        if a <= u <= b: return y0 + (y1 - y0) * (u - a) / max(1e-9, b - a)
    return 0


# ---------------------------------------------------------------- on the grass
def wedge(name, near):
    """A wedge of foam in a printed skin, 3 m long: it leans back at the road and lies where it was thrown; a hit sends it over the lawn."""
    k = Kit(); w, h, d = 1.5, 0.78, 0.62; nu = 8 if near else 1; cloth(k, name, -w, w, lambda u, t: 0.0 + (d * 0.55) * t - (0.02 * math.cos(u * 1.05) * math.sin(math.pi * t) if near else 0), lambda u: 0.0, lambda u: h, nu=nu, ny=3 if near else 1)
    G = 0x55565e
    k.face('paint', [(-w, d, 0), (w, d, 0), (w, d * 0.55, h), (-w, d * 0.55, h)], G, BACK)
    for s in (-1, 1): k.face('paint', [(s * w, 0, 0), (s * w, d, 0), (s * w, d * 0.55, h)], dim(G, 1.1), (s, 0, 0))
    if near:
        for u in (-1.1, 1.1): pipe(k, [(u - 0.1, d * 0.8, 0.42), (u - 0.06, d * 0.8 + 0.09, 0.44), (u + 0.06, d * 0.8 + 0.09, 0.44), (u + 0.1, d * 0.8, 0.42)], 0.014, 0x2c2d33, AIR, 5)
    return done(k, near, 0.4, 0.4)
def dmwedge1(near=True): return wedge('coral', near)
def dmwedge2(near=True): return wedge('white', near)
def dmwedge3(near=True): return wedge('teal', near)


def dmflag(near=True):
    """A feather flag of white cloth with one dark word up it, on a pole that bends over."""
    k = Kit(); Y0, B, Y1, R = 0.55, 3.0, 4.1, 0.68; px = lambda y: 0.0 if y < B else (R - 0.02) * (1 - math.sqrt(max(0.0, 1 - ((y - B) / (Y1 - B)) ** 2)))
    def P(a, b): y = Y0 + (Y1 - Y0) * (1 - (1 - b) ** 1.25); x0 = px(y); u = x0 + (R - x0) * a; w = a * (R - x0) / R; return (-(u - 0.03 * w * math.sin(3 * b + 1)), 0.08 * (y / Y1) ** 2 + 0.10 * w * math.sin(5.2 * b + 2.2 * a) + 0.03 * w * math.sin(12 * b - 3 * a), y)
    n = 16 if near else 6
    for s in ((-1, 1) if near else (-1,)): skin(k, lambda a, b: (P(a, b)[0], P(a, b)[1] + 0.004 * s, P(a, b)[2]), 4 if near else 2, n, (0, s, 0), lambda a, b: row(AIR, b * 1.4, 0.1 + 0.3 * a), lambda a, b: tint(AIR, 0xefeeea if s < 0 else 0xdad9d5))
    for i in range(10 if near else 3):                             # the word, laid up along the pole: its foot to the free edge
        N = 10 if near else 3; a, b = 0.08 + 0.62 * i / N, 0.08 + 0.62 * (i + 1) / N; x0, x1 = 0.16, 0.86; q = [P(x0, a), P(x1, a), P(x1, b), P(x0, b)]; U = lambda t, r: uvs('white', 0.27 + 0.69 * t, 0.12 + 0.76 * r)
        k.face('rxprint', [(u, v - 0.016, y) for u, v, y in q], 0xf4f4f4, FRONT, uv=[U(i / N, 1), U(i / N, 0), U((i + 1) / N, 0), U((i + 1) / N, 1)])
    ys = [0.05, 1.2, 2.2, B] + [B + (Y1 - B) * math.sin(q * math.pi / 2 / (6 if near else 3)) for q in range(1, (6 if near else 3) + 1)]; pts = [(-px(y), 0.08 * (y / Y1) ** 2, y) for y in ys]
    if near: pipe(k, pts, [0.02, 0.017, 0.014, 0.012] + [0.009] * (len(ys) - 4), 0xdadcdb, 'plastic', 6); [k.bar('paint', (0.03 * math.cos(a), 0.03 * math.sin(a), 0.05), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.018), 0.035, 0.012, 0x6f7076) for a in (0.6, 2.17, 3.74, 5.31)]; bagof(k, 0.1, 0.02, 0.04, 0.5, 0.27, 0.12, 0.5)
    else: rod(k, 'paint', pts, 0.014, [0xdadcdb] * len(pts), n=3)
    return done(k, near, 0.5, 0.3)


def tub(k, u, v, turn, col, near):
    """A tub chair of moulded plastic: a round shell, its rim rolled, a cushion."""
    c, s = math.cos(turn), math.sin(turn); T = lambda p: (u + p[0] * c - p[1] * s, v + p[0] * s + p[1] * c, p[2]); tc = tint('plastic', col); m = 12 if near else 5
    for sgn in (1, -1):                                             # (its outside, its inside)
        for h in (0, 1):
            def P(a, b): q = math.pi * (0.06 + 0.44 * (h + a)) * 1.0; q = -0.32 + (math.pi + 0.64) * (h + a) / 2; r = (0.30 + 0.09 * b) - (0.03 if sgn < 0 else 0); top = 0.44 + 0.30 * max(0.0, math.sin(q)) ** 0.6 if b > 0.5 else 0; y = 0.06 + (0.44 + 0.30 * max(0.0, math.sin(q)) ** 0.6 - 0.06) * b; return T((r * math.cos(q), r * math.sin(q), y))
            o = (0.6 if h == 0 else -0.6, 0.8); o = (sgn * (o[0] * c - o[1] * s), sgn * (o[0] * s + o[1] * c), 0); skin(k, P, m // 2, 3 if near else 1, o, lambda a, b: row('plastic', a * 0.3, 0.1 + 0.7 * b), tuple(x * (1 if sgn > 0 else 0.86) for x in tc))
    k.face('paint', [T((0.28 * math.cos(q), 0.28 * math.sin(q), 0.40)) for q in (2 * math.pi * i / 10 for i in range(10))], dim(col, 0.9), UP); k.face('paint', [T((-0.28, -0.1, 0.06)), T((0.28, -0.1, 0.06)), T((0.28, -0.16, 0.40)), T((-0.28, -0.16, 0.40))], dim(col, 0.8), T((0, -1, 0))[0:2] + (0,) if False else (s, -c, 0))


def dmlounge(near=True):
    k = Kit(); R, H = 1.55, 2.55; RED = 0xc8413f; n = 8
    for i in range(n):                                             # the shade: eight slack panels, a valance
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m = (a0 + a1) / 2; c = tint(AIR, 0xe9e7df if i % 2 else 0xc8413f)
        def P(a, b): q = a0 + (a1 - a0) * a; r = R * (1 - b) * (1 - (0.05 * math.sin(math.pi * a) if near else 0)); return (r * math.cos(q), r * math.sin(q), H - 0.5 * (1 - b) ** 1.25 - 0.05 * math.sin(math.pi * a) * (1 - b))
        skin(k, P, 3 if near else 1, 4 if near else 1, (0.3 * math.cos(m), 0.3 * math.sin(m), 1), lambda a, b: row(AIR, a, 0.1 + 0.8 * b), c)
        if near:
            skin(k, lambda a, b: (*P(a, b)[:2], P(a, b)[2] - 0.012), 2, 2, (0, 0, -1), lambda a, b: row(AIR, a, 0.1 + 0.8 * b), tuple(x * 0.6 for x in c)); pipe(k, [(0, 0, H - 0.55), P(0, 0.35), P(0, 0.0)][1:], 0.008, POLE, 'zinc', 4)
            skin(k, lambda a, b: (P(a, 0)[0], P(a, 0)[1], P(a, 0)[2] - 0.17 * b - 0.02 * math.sin(a * 9) * b), 3, 1, (math.cos(m), math.sin(m), 0), lambda a, b: row(AIR, a, 0.1 + 0.4 * b), c)
    tubes(k, [((0, 0, 0.05), (0, 0, H + 0.06))], 0.024, 0xd9d8d3, near); k.lathe('paint', 0, 0, [(0.3, 0), (0.3, 0.06), (0.06, 0.1), (0.05, 0.35), (0, 0.35)], 0x8d8f94, 14 if near else 6)
    for u, v, t in ((0.95, -0.25, 2.3), (-0.85, -0.45, -2.2), (0.1, 0.95, 0.1)): tub(k, u, v, t, RED, near)
    if near: k.lathe('paint', -0.35, 0.55, [(0.03, 0.02), (0.03, 0.44), (0.26, 0.45), (0.26, 0.475), (0, 0.475)], 0xe9e8e3, 14); k.lathe('paint', -0.35, 0.55, [(0.18, 0), (0.18, 0.02), (0.03, 0.03)], 0xb9bcbd, 12); [k.lathe('paint', -0.35 + x, 0.55 + z, [(0.033, 0.475), (0.033, 0.59), (0, 0.59)], c, 8) for x, z, c in ((0.1, 0.03, 0x5fa8a8), (-0.08, 0.06, 0xe9c53c))]
    return done(k, near, 0.8, 0.45)


def dmtruss(near=True):
    """A tower of scaffolding for a camera: four standards, ledgers, braces, a floor of planks 5.2 m up with a rail, a ladder; on it a covered tripod."""
    k = Kit(); S, F, H = 1.05, 5.2, 6.35; C = 0xb4babd
    P = [(-S, 0), (S, 0), (S, 2 * S), (-S, 2 * S)]
    for u, v in P: tubes(k, [((u, v, 0.04), (u, v, H))], 0.026, C, near); k.box('wood', u - 0.17, u + 0.17, v - 0.13, v + 0.13, 0, 0.05, WOOD)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        for y in (0.35, 1.9, 3.5, F - 0.1, F + 0.55, H - 0.03): tubes(k, [((*a, y), (*b, y))], 0.022, C, near)
        for j, (y0, y1) in enumerate(((0.35, 1.9), (1.9, 3.5), (3.5, F - 0.1))): tubes(k, [((*(a if (i + j) % 2 else b), y0), (*(b if (i + j) % 2 else a), y1))], 0.02, dim(C, 0.95), near)
        if near:
            for y in (0.35, 1.9, 3.5, F - 0.1): k.box('paint', a[0] - 0.045, a[0] + 0.045, a[1] - 0.045, a[1] + 0.045, y - 0.035, y + 0.035, 0x77706a, skip='')
    for i in range(6 if near else 1):
        w = 2 * S / (6 if near else 1); k.box('wood', -S - 0.06, S + 0.06, i * w + 0.01, (i + 1) * w - 0.01, F - 0.07, F - 0.025, dim(WOOD, 0.9 + 0.04 * (i % 3)), skip='')
    o = lambda y0, y1, c: [pic(k, c, -S, S, y0, y1, -0.04), k.face('paint', [(-S, -0.03, y0), (S, -0.03, y0), (S, -0.03, y1), (-S, -0.03, y1)], 0xb9b5ac, BACK)]
    o(F + 0.02, F + 0.56, 'pink'); o(0.45, 0.95, 'white')
    if near:
        tubes(k, [((S - 0.5, 2 * S + 0.16, 0), (S - 0.5, 2 * S + 0.06, H - 0.1)), ((S - 0.1, 2 * S + 0.16, 0), (S - 0.1, 2 * S + 0.06, H - 0.1))], 0.02, C, True); [pipe(k, [(S - 0.5, 2 * S + 0.16 - 0.1 * y / H, y), (S - 0.1, 2 * S + 0.16 - 0.1 * y / H, y)], 0.013, C, 'zinc', 5) for y in [0.3 * i + 0.25 for i in range(18)]]
        for a in (0.4, 2.5, 4.6): pipe(k, [(0, 0.8, F + 1.0), (0.45 * math.cos(a), 0.8 + 0.45 * math.sin(a), F)], 0.02, 0x33343a, 'plastic', 5)
        k.box('paint', -0.14, 0.14, 0.5, 1.15, F + 1.0, F + 1.3, 0x3a3b41, skip=''); k.lathe('paint', 0, 0.8, [(0.07, F + 0.95), (0.07, F + 1.01)], 0x33343a, 8); pipe(k, [(0, 0.5, F + 1.15), (0, 0.28, F + 1.15)], [0.085, 0.1], 0x2a2b30, 'plastic', 10)
        [bagof(k, u * 0.72, v + (0.2 if v < 1 else -0.2), 0.0, 0.5, 0.28, 0.14, u) for u, v in P]
    else: k.box('paint', -0.16, 0.16, 0.3, 1.1, F + 0.9, F + 1.3, 0x3a3b41, skip='')
    return done(k, near, 0.8, 0.5)


EVENT = (dmtree, dmcone, dmconeo, dmext, dmball, dmcan, dmarch, dmwedge1, dmwedge2, dmwedge3, dmflag, dmlounge, dmtruss)
if __name__ == '__main__':
    M = {'dmwall1': dmwall1, 'dmwall2': dmwall2, 'dmwall1far': dmwallfar, 'dmwall2far': dmwallfar, 'dmrow': dmrow, 'dmrowfar': dmrowfar}
    for x, n, s in (('w', 'white', 3), ('t', 'teal', 5), ('p', 'pink', 8), ('c', 'coral', 11)): M[f'dmcloth{x}'], M[f'dmcloth{x}far'] = clothfence(n, s)
    bake('drift', M | packs.UNITS | {n: m for f in EVENT for n, m in ((f.__name__, f), (f.__name__ + 'far', lambda f=f: f(False)))})
