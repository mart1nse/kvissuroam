"""The inside of the rallycross track's bends, made anew (Martin, 29 Dec 2026, of a picture of the hairpin in the wood: "reblender these inside elements,
tyres, greenery, and the thing ontop of which the tyre is"): lorry tyres with a tread, a bank of earth with what grows on it, a bundle of tyres in
white film with two on top. rxwalls.py bakes the bank, rxthings.py the bundle; how the bank gives when a car leans on it is src/world/riga/bikgive.js.

A tyre here lies flat. Only what a driver can see of it is made: the tread's blocks and the dark between them over `arc`, its shoulder and side wall, and
on one that lies on top the bead and the hole."""
from walls import *

RUBBERS = (0x3d3c40, 0x47464a, 0x37373c, 0x424146)
MUD, EARTH, MOSS, TURF, STRAW = 0x8c7c62, 0x6f604c, 0x6e7f45, 0x5f7a3e, 0xa79f69


def lorry(k, u, v, y, r, h, seed, arc=(math.pi, 2 * math.pi), n=26, top=False, tilt=(0.0, 0.0), dust=0.35, rows=2, bead=0.56):
    """arc: from, to (the track lies at 1.5 pi); n: blocks round the whole tyre."""
    R = random.Random(seed); col = RUBBERS[seed % 4]; a0, a1 = arc; m = max(4, round(n * (a1 - a0) / 6.2832)); st = (a1 - a0) / m; whole = a1 - a0 > 6.2
    z = lambda a, q: y + (math.cos(a) * tilt[0] + math.sin(a) * tilt[1]) * q * r
    P = lambda a, q, t: (u + r * q * math.cos(a), v + r * q * math.sin(a), z(a, q) + h * t)
    N = lambda a, o, w: (o * math.cos(a), o * math.sin(a), w)
    def tone(a, t, c=None, more=0.0):                            # (mud at the foot and where it lies on the side wall, wet black between)
        g = dim(c or col, 1 + 0.14 * noise(a * 3.1, t * 3, seed)); return soft(mixed(g, MUD, clamp(dust * (0.55 * clamp(1 - t * 2.4) + 0.5 * clamp(noise(a * 2.3, t * 2, seed + 5) + 0.1)) + more)))
    def quad(a, b, q0, t0, q1, t1, n0, n1, c0, c1, cut=0.0):
        k._smooth('paint', [P(a, q0, t0), P(b, q0, t0), P(b - cut, q1, t1), P(a - cut, q1, t1)], [N(a, *n0), N(b, *n0), N(b, *n1), N(a, *n1)], [c0(a), c0(b), c1(b), c1(a)])
    dark = lambda a: soft(0x1c1c20)
    for i in range(m):
        a, b = a0 + st * i, a0 + st * (i + 1)
        quad(a, b, 0.955, 0.02, 0.955, 0.86, (1, 0), (1, 0), dark, dark)                                                     # the grooves' floor, all round
        for j in range(rows):                                    # the blocks, a row half a block on from the other, each leaning into its groove
            t0, t1 = 0.05 + 0.80 * j / rows + 0.025, 0.05 + 0.80 * (j + 1) / rows - 0.025; s = st * (0.5 * (j % 2)); w = 0.72 * st; x, e = a + s, a + s + w; sl = st * (0.16 if j % 2 else -0.16); f = 0.92 + 0.16 * R.random()
            c = lambda aa, tt: tone(aa, tt, dim(col, f))
            k._smooth('paint', [P(x, 1.0, t0), P(e, 1.0, t0), P(e + sl, 1.0 - 0.012 * (j == rows - 1), t1), P(x + sl, 1.0 - 0.012 * (j == rows - 1), t1)], [N(x, 0.98, -0.2 if j == 0 else 0), N(e, 0.98, -0.2 if j == 0 else 0), N(e, 0.95, 0.3 if j == rows - 1 else 0), N(x, 0.95, 0.3 if j == rows - 1 else 0)], [c(x, t0), c(e, t0), c(e, t1), c(x, t1)])
        side = lambda t, more=0.0, g=None: (lambda aa: tone(aa, t, g, more))
        quad(a, b, 0.985, 0.86, 0.90, 0.985, (0.86, 0.5), (0.35, 0.94), side(0.7), side(0.9, 0.10))                          # the shoulder, the side wall's bulge
        quad(a, b, 0.90, 0.985, 0.70, 0.99, (0.35, 0.94), (-0.05, 1.0), side(0.9, 0.10), side(0.95, 0.16))
        if top:
            quad(a, b, 0.70, 0.99, bead, 0.90, (-0.05, 1.0), (-0.45, 0.9), side(0.95, 0.16), side(1.0, 0.04))
            quad(a, b, bead, 0.90, bead + 0.02, 0.55, (-1, 0.1), (-1, 0), lambda aa: soft(dim(col, 0.62)), dark)
    if top: k.face('paint', [P(a0 + 6.2832 * i / 9, bead + 0.03, 0.55) for i in range(9)], 0x1b1b1f, UP)


def blade(k, u, v, y, r, l, w, a, lean, col, tip=STRAW, curl=1.0):
    """One blade of three triangles: up, then over."""
    o = (math.cos(a), math.sin(a)); s = (-o[1], o[0]); at = lambda t, half: [(u + o[0] * l * lean * t ** 2 + s[0] * h_, v + o[1] * l * lean * t ** 2 + s[1] * h_, y + l * (t - 0.32 * curl * lean * t * t)) for h_ in half]
    b, m, e = at(0, (-w, w)), at(0.55, (-w * 0.75, w * 0.75)), at(1.0, (0,)); c0, c1, c2 = soft(dim(col, 0.74)), soft(dim(col, 1.1)), soft(mixed(col, tip, 0.6)); n0, n1 = (o[0] * -0.3, o[1] * -0.3, 0.95), (o[0] * 0.25, o[1] * 0.25, 0.95)
    q = b + m[::-1]; k._smooth('net', q, [n0, n0, n1, n1], [c0, c0, c1, c1]); k._smooth('net', [m[0], m[1], e[0]], [n1] * 3, [c1, c1, c2])


def tussock(k, u, v, y, r, n=8, tall=0.34, col=TURF, wild=0.55):
    g = mixed(col, STRAW, 0.55 * r.random() ** 2); a = r.random() * 6.28
    for i in range(n): b = a + 6.283 * i / n + 0.5 * r.random(); q = 0.015 + 0.045 * r.random(); blade(k, u + q * math.cos(b), v + q * math.sin(b), y - 0.03, r, tall * (0.55 + 0.6 * r.random()), 0.008 + 0.006 * r.random(), b, 0.25 + wild * r.random(), dim(g, 0.86 + 0.28 * r.random()))


def rosette(k, u, v, y, r, n=6, l=0.13, col=0x5c8040):
    """Broad leaves flat on the ground: plantain, dandelion."""
    a = r.random() * 6.28
    for i in range(n):
        b = a + 6.283 * i / n + 0.4 * r.random(); o = (math.cos(b), math.sin(b)); s = (-o[1], o[0]); w = l * (0.20 + 0.08 * r.random()); q = l * (0.8 + 0.4 * r.random()); c = dim(col, 0.85 + 0.3 * r.random())
        p = [(u, v, y - 0.01), (u + o[0] * q * 0.55 + s[0] * w, v + o[1] * q * 0.55 + s[1] * w, y + 0.45 * q), (u + o[0] * q, v + o[1] * q, y + 0.30 * q), (u + o[0] * q * 0.55 - s[0] * w, v + o[1] * q * 0.55 - s[1] * w, y + 0.45 * q)]
        k._smooth('net', p, [(0, -0.2, 0.98)] * 4, [soft(dim(c, 0.55)), soft(c), soft(mixed(c, STRAW, 0.25)), soft(c)])


def bloom(k, u, v, y, r, col, tall=0.24):
    """A stem and a small head."""
    a = r.random() * 6.28; e = (u + 0.04 * math.cos(a), v + 0.04 * math.sin(a), y + tall); w = 0.022
    blade(k, u, v, y - 0.02, r, tall * 1.02, 0.004, a, 0.15, 0x6b8748, 0x6b8748)
    for f in (0.0, 1.571): c, s = math.cos(a + f) * w, math.sin(a + f) * w; k._smooth('net', [(e[0] - c, e[1] - s, e[2] - 0.012), (e[0] + c, e[1] + s, e[2] - 0.012), (e[0] + c, e[1] + s, e[2] + 0.014), (e[0] - c, e[1] - s, e[2] + 0.014)], [(0, -0.3, 0.95)] * 4, [soft(col)] * 4)


# ---------------------------------------------------------------- the bank
L, PITCH = 5.0, 1.0
def crest(u, v):
    """The earth's height: over the tyres' shoulder, a rounded hump, down to the grass behind. The same at both ends of a bay."""
    t = 2 * math.pi * u / L; w = lambda f, p: math.sin(f * t + p)
    up = 0.47 + 0.29 * (1 - math.exp(-max(0.0, v - 0.13) / 0.22)); down = clamp((v - 0.95) / 1.15); down = down * down * (3 - 2 * down)
    return (up + 0.035 * w(2, 0.6) * clamp((v - 0.3) * 3) + 0.03 * w(3, v * 2.2) * clamp((v - 0.3) * 3) + 0.018 * w(5, v * 5)) * (1 - down) - 0.09 * down


def soil(u, v, y=0):
    t = 2 * math.pi * u / L; g = noise(2 * math.cos(t) + 7, 2 * math.sin(t) + v * 2.6, 351); d = noise(4.4 * math.cos(t) + 3, 4.4 * math.sin(t) + v * 6, 77)
    c = mixed(TURF, MOSS, clamp(0.5 + 0.8 * d)); c = mixed(c, STRAW, 0.42 * clamp(d - g)); return dim(mixed(c, EARTH, clamp(1.15 * g + 0.25 + 0.7 * clamp(1 - (v - 0.12) / 0.3))), 0.90 + 0.12 * d)


def earth(k, nu=20, vs=(0.19, 0.32, 0.52, 0.80, 1.10, 1.45, 1.80, 2.15)):
    def nrm(u, v): d = 0.05; q = Vector((-(crest(u + d, v) - crest(u - d, v)) / (2 * d), -(crest(u, v + d) - crest(u, v - d)) / (2 * d), 1)).normalized(); return tuple(q)
    for i in range(nu):
        a, b = -L / 2 + L * i / nu, -L / 2 + L * (i + 1) / nu
        for v0, v1 in zip(vs, vs[1:]): q = [(a, v0), (b, v0), (b, v1), (a, v1)]; k._smooth('paint', [(*p, crest(*p)) for p in q], [nrm(*p) for p in q], [soft(soil(*p)) for p in q])


def rxbank():
    k = Kit(seed=351); r = random.Random(29); n = round(L / PITCH)
    for i in range(n):                                           # two courses, the upper set back and turned, no two alike
        u = -L / 2 + PITCH * (i + 0.5); j = lambda a: a * (r.random() - 0.5)
        lorry(k, u + j(0.05), 0.505 + j(0.03), -0.05, 0.5, 0.335, 11 + i, dust=0.62)
        lorry(k, u + j(0.10), 0.60 + j(0.05), 0.285 + j(0.012), 0.485, 0.315, 40 + 3 * i, arc=(math.pi * 0.96, math.pi * 2.04), tilt=(j(0.05), 0.02 + j(0.05)), dust=0.42)
    for i in range(n): u = -L / 2 + PITCH * i; k.face('paint', [(u, 0.34, UNDER), (u + PITCH, 0.34, UNDER), (u + PITCH, 0.40, 0.60), (u, 0.40, 0.60)], 0x26231f, FRONT)       # the dark between two stacks
    earth(k); shaded(k, ground=UNDER, strength=0.55, reach=0.5)
    for i in range(84):                                          # what grows: short turf with taller tufts in it, thickest behind the tyres, thin on the far side
        u = -L / 2 + L * (i + r.random()) / 84; v = 0.20 + (0.16 * r.random() if i % 3 == 0 else 1.25 * r.random() ** 1.2); tall = i % 4 == 0; tussock(k, u, v, crest(u, v), r, (8 if tall else 6) if v < 0.9 else 5, 0.24 + 0.2 * r.random() if tall else 0.10 + 0.09 * r.random(), mixed(TURF, 0x7d9150, r.random()), 0.55 if tall else 0.8)
    for i in range(12): u = -L / 2 + L * r.random(); v = 0.24 + 0.05 * r.random(); a = -1.571 + 1.2 * (r.random() - 0.5); [blade(k, u + 0.03 * j_, v, crest(u, v) - 0.02, r, 0.26 + 0.12 * r.random(), 0.008, a + 0.35 * j_, 1.0, dim(TURF, 0.9 + 0.3 * r.random()), curl=2.4) for j_ in (-1, 0, 1)]
    for i in range(9): u = -L / 2 + L * r.random(); v = 0.32 + 0.9 * r.random(); rosette(k, u, v, crest(u, v), r)
    for i in range(3):                                           # weeds out of a tyre's foot
        u = -L / 2 + PITCH * r.randrange(1, n) + 0.06 * (r.random() - 0.5); tussock(k, u, 0.16, 0.0, r, 7, 0.26, 0x6b8447, 0.4)
    for i in range(9): u = -L / 2 + L * r.random(); v = 0.35 + 0.9 * r.random(); bloom(k, u, v, crest(u, v), r, (0xe6dfd2, 0xd9c46a, 0xc9a9cf)[i % 3], 0.24 + 0.12 * r.random())
    return k


def rxbankfar():
    k = Kit(); n = 5
    for i in range(n):                                           # (a tyre is three sides and a top from afar)
        u = -L / 2 + PITCH * (i + 0.5)
        for y0, y1, v, c in ((UNDER, 0.275, 0.0, 0x5d574e), (0.295, 0.585, 0.11, 0x47464a)):
            q = [(u - 0.49, v + 0.36), (u - 0.27, v + 0.07), (u + 0.27, v + 0.07), (u + 0.49, v + 0.36)]
            for (a, va), (b, vb) in zip(q, q[1:]): k.face('paint', [(a, va, y0), (b, vb, y0), (b, vb, y1), (a, va, y1)], c, ((a + b) / 2 - u, -0.5, 0.1))
            k.face('paint', [(a, w, y1) for a, w in q], dim(c, 1.12), UP)
    k.face('paint', [(-L / 2, 0.36, UNDER), (L / 2, 0.36, UNDER), (L / 2, 0.36, 0.6), (-L / 2, 0.36, 0.6)], 0x26231f, FRONT)
    earth(k, 5, (0.15, 0.45, 1.0, 1.5, 2.15)); return k


def rxbankend(near=True):
    """The bank's end, for either of its two: the hump rounded off, a tyre dug in on edge before it."""
    k = Kit(seed=8); r = random.Random(8); n, m = (14, 5) if near else (7, 2); C = 0.98; ry = lambda q: 0.70 * math.sqrt(max(0.0, 1 - q ** 2.2)) - 0.09 * q
    pt = lambda i, j: ((0.92 * j / m) * math.cos(6.2832 * i / n), C + (0.86 if math.sin(6.2832 * i / n) < 0 else 1.1) * (j / m) * math.sin(6.2832 * i / n), ry(j / m))
    for i in range(n):
        for j in range(m):
            q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]; q = q if j else [q[0], q[2], q[3]]
            k._smooth('paint', q, [tuple(Vector((p[0] * 0.9, (p[1] - C) * 0.9, 0.55)).normalized()) for p in q], [soft(soil(p[0], p[1])) for p in q])
    if near:
        shaded(k, ground=UNDER, strength=0.4, reach=0.5)
        for i in range(26): a, q = 6.283 * r.random(), 0.2 + 0.75 * r.random(); u, v = 0.92 * q * math.cos(a), C + (0.86 if math.sin(a) < 0 else 1.1) * q * math.sin(a); tussock(k, u, v, ry(q), r, 7, 0.2 + 0.2 * r.random(), mixed(TURF, 0x7d9150, r.random()))
        for i in range(4): a, q = 6.283 * r.random(), 0.3 + 0.5 * r.random(); rosette(k, 0.9 * q * math.cos(a), C + 0.9 * q * math.sin(a), ry(q), r)
    return k
def rxbankendfar(): return rxbankend(False)


# ---------------------------------------------------------------- the bundle in white film
FILM = 0xe6e4df
def rxwrap(near=True):
    """Five car tyres a stack, four stacks, wound round with white film: it lies tight over each tyre, sinks in between them, creases slantwise; torn low
    down, where a black tyre looks out; earth thrown up its foot; two loose tyres on top."""
    k = Kit(seed=9); r = random.Random(9); C = 0.66; H = 1.02; n, ys = (36, 21) if near else (12, 1)
    def rad(a, y):                                               # four round stacks under a skin, five tyres high
        lobe = 0.585 + 0.06 * math.cos(4 * (a - 0.785)); tyre_ = 0.5 + 0.5 * math.cos(6.2832 * (y / (H / 5) - 0.5)); pull = 0.012 * math.sin(3 * a + y * 21) + 0.008 * math.sin(7 * a - y * 34)
        return lobe * (1 + (0.050 * tyre_ - 0.03 + pull if near else 0))
    P = lambda i, j: (lambda a, y: (rad(a, y) * math.cos(a), C + rad(a, y) * math.sin(a), y - 0.05 * (j == 0)))(6.2832 * i / n, H * j / ys)
    def nrm(i, j): a = Vector(P(i + 0.5, j)) - Vector(P(i - 0.5, j)); b = Vector(P(i, min(ys, j + 0.5))) - Vector(P(i, max(0, j - 0.5))); q = a.cross(b).normalized(); return tuple(q)
    def tone(i, j):
        a, y = 6.2832 * i / n, H * j / ys; gap = 0.5 - 0.5 * math.cos(6.2832 * (y / (H / 5) - 0.5)); s = 0.97 - (0.17 * gap if near else 0.05) + 0.06 * noise(3 * math.cos(a) + y * 6, 3 * math.sin(a) + 4, 5)
        crease = clamp(math.sin(5 * a + y * 26) * 2 - 1.3) if near else 0; c = dim(mixed(FILM, 0x77767a, 0.22 * gap if near else 0.06), s + 0.05 * crease)     # (the black shows through where it is pulled thin)
        return mixed(c, MUD, clamp(0.85 * (1 - y / (0.20 + 0.10 * noise(2 * math.cos(a), 2 * math.sin(a), 3)))) * 0.75)
    hole = lambda i, j: near and any((((i - a + n / 2) % n) - n / 2) ** 2 / w + (j - b) ** 2 / h_ < 1 for a, b, w, h_ in ((24, 6.5, 5.5, 6.0), (30, 14, 1.6, 2.2)))
    for i in range(n):
        for j in range(ys):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if hole(i + 0.5, j + 0.5): continue
            k._smooth('paint', [P(*x) for x in q], [nrm(*x) for x in q], [soft(tone(*x)) for x in q])
    rim = [P(i, ys) for i in range(n)]
    ins = lambda f, y: [(p[0] * f, C + (p[1] - C) * f, y + 0.015 * math.sin(i * 1.7)) for i, p in enumerate(rim)]
    a, b = ins(0.93, H + 0.025), ins(0.55, H - 0.01) if near else None
    for i in range(n):
        j = (i + 1) % n; k.face('paint', [rim[i], rim[j], a[j], a[i]], dim(FILM, 0.98), (rim[i][0], rim[i][1] - C, 0.7))
        if near: k.face('paint', [a[i], a[j], b[j], b[i]], dim(FILM, 0.90 + 0.07 * math.sin(i * 2.3)), UP)
    k.face('paint', b or a, dim(FILM, 0.86), UP)
    if near:
        for s, (u, v) in enumerate(((0.262, C - 0.262), (-0.262, C - 0.262))):                     # the tyres that look out of the tears
            for y in range(5): lorry(k, u, v, 0.204 * y, 0.235, 0.20, 60 + s * 5 + y, arc=(math.pi * 1.0, math.pi * 2.0), n=16, dust=0.5)
        shaded(k, reach=0.35, strength=0.4)
        lorry(k, -0.25, 0.50, H + 0.015, 0.315, 0.205, 71, arc=(0, 6.28318), n=22, top=True, tilt=(0.02, 0.03), dust=0.3)
        lorry(k, 0.29, 0.86, H + 0.015, 0.300, 0.195, 74, arc=(0, 6.28318), n=22, top=True, tilt=(-0.05, 0.02), dust=0.25)
        for i in range(7): t = 3.5 + 2.6 * r.random() if i % 2 else 6.283 * r.random(); tussock(k, 0.66 * math.cos(t), C + 0.66 * math.sin(t), 0.0, r, 6, 0.18 + 0.12 * r.random())
    else:
        for u, v, q in ((-0.25, 0.50, 0.31), (0.29, 0.86, 0.30)): tyre(k, u, v, H, q, 0.2, 3, 8, None, 0x47464a, top=True, tread=True)
    return k
