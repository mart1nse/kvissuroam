"""An importer's hidden yard in Aviapolis, Vantaa (24 Dec 2026): a hall of 1972 in a ring of tall trees where, about 2022 to 2025, used cars from Japan were
sold; an article called its yard a car lot out of a racing game, dim and more a club than a shop, its cars weeks on a ship. Built here: a lean-to against the
hall with one door up and one half up on a blue-violet room of cars asleep under cloths, a neon sun over a wave on the roof, rows of low coupes with price
sheets, one still in its transport film, one on a carrier, two box-shaped small vans with coffee in the back of one, paper lanterns across the way in.
    <Blender python> tools/hel/blender/cars_tuonti.py"""
import math

from tunerlife import AMBER, DARK, Life, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, noise, outline
from parts import soft                                               # noqa: E402  (tunerlife has its folder on the path)

L = Life('cars_tuonti', (556.0, -4396.0))
MINT, SALMON, PAPER, NIGHT = 0xa9d8c8, 0xeda69a, 0xf7ecd9, 0x4a4272
ring = lambda r, n, a=0.0: [(r * math.cos(a + 2 * math.pi * i / n), r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]


# ================================================================ shapes the toolbox lacks
def skin(T, G, col, part='paint', closed=True, near=False, skip=None, mid=None):
    """A smooth skin over rows of as many points (u, v, y) each; closed: a row runs round; skip(i, j): a gap; mid(point): what the skin looks away from."""
    k = T.fine if near else T.k; n, m = len(G), len(G[0]); e_ = m if closed else m - 1; N = [[[0.0] * 3 for _ in range(m)] for _ in range(n)]; Q = []; C = [[sum(p[e] for p in r) / m for e in range(3)] for r in G]
    for i in range(n - 1):
        for j in range(e_):
            I = ((i, j), (i + 1, j), (i + 1, (j + 1) % m), (i, (j + 1) % m)); a, b, c, d = (G[r][s] for r, s in I); p, q = [c[e] - a[e] for e in range(3)], [d[e] - b[e] for e in range(3)]
            w = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; o = [(a[e] + b[e] + c[e] + d[e]) / 4 for e in range(3)]; z = mid(o) if mid else [(C[i][e] + C[i + 1][e]) / 2 for e in range(3)]
            if sum(w[e] * (o[e] - z[e]) for e in range(3)) < 0: w = [-e for e in w]
            for r, s in I: N[r][s] = [N[r][s][e] + w[e] for e in range(3)]
            if not (skip and skip(i, j)): Q.append(I)
    unit = lambda w: tuple(e / (math.sqrt(sum(g * g for g in w)) or 1) for e in w)
    for I in Q: P = [G[r][s] for r, s in I]; k._smooth(part, [(*T.P(p[0], p[1]), p[2]) for p in P], [T.D(unit(N[r][s])) for r, s in I], [soft(col(*p) if callable(col) else col) for p in P])


COUPE = [(2.2, .6, .46, .5), (1.95, .71, .58, .6), (1.3, .82, .69, .66), (.72, .9, .74, .62), (.25, 1.14, .8, .52), (-.1, 1.24, .82, .5), (-.6, 1.23, .82, .5), (-1.15, 1.06, .8, .54), (-1.6, .96, .78, .62), (-2.0, .95, .74, .62), (-2.2, .82, .6, .56)]
WINGED = COUPE[:8] + [(-1.55, 1.0, .78, .64), (-1.95, 1.18, .74, .72), (-2.2, 1.16, .7, .7), (-2.32, .8, .55, .6)]


def cloth(T, u0, v0, y, P, col, hem=0.05, w=0.93, fold=1.0, up=None, near=False, mirror=0.17, taper=0.13):
    """A cloth thrown over a car whose nose looks along +v: P its line [(v, top, shoulder, half the roof)] from nose to tail; up: (v, side) where the hem hangs on a wheel."""
    V = sorted({p[0] for p in P} | {P[0][0] - 0.31 * i for i in range(1, 15) if min(abs(P[0][0] - 0.31 * i - p[0]) for p in P) > 0.12 and P[0][0] - 0.31 * i > P[-1][0]}, reverse=True); P = [next(tuple(a[e] + (b[e] - a[e]) * (a[0] - v) / (a[0] - b[0]) for e in range(4)) for a, b in zip(P, P[1:]) if a[0] >= v >= b[0]) for v in V]
    G = []; E = [(P[0][0] + 0.05, *P[0][1:], True), *[(*p, False) for p in P], (P[-1][0] - 0.05, *P[-1][1:], True)]
    w0 = w
    for v, top, sh, r, end in E:
        w = w0 * (1 - taper * max(0.0, (abs(v) - 1.5) / 0.7) ** 2); row = []; f = lambda a, k: fold * k * (math.sin(v * 7.3 + a) + 0.6 * math.sin(v * 12.1 + a * 2))
        for s in (-1, 1):
            h = hem + (0.02 * math.sin(v * 5 + s)) + (0.42 * max(0.0, 1 - abs(v - up[0]) / 0.75) if up and up[1] == s else 0.0); q = [(w + 0.05 + f(s, 0.035), h), (w + 0.02 + f(s + 0.4, 0.022), max(h + 0.05, sh * 0.42)), (w - 0.01 + mirror * max(0.0, 1 - abs(v - 0.62) / 0.24), max(h + 0.1, sh)), ((w + r) / 2 + 0.03 + 0.4 * mirror * max(0.0, 1 - abs(v - 0.62) / 0.24), sh + (top - sh) * 0.66), (r, top - 0.015)]
            if end: q = [(a * 0.985, h + 0.004 * i) for i, (a, b) in enumerate(q)]
            row += [(s * a, b) for a, b in q] + ([(0.0, h if end else top + 0.012)] if s < 0 else []) if s < 0 else [(s * a, b) for a, b in q[::-1]]
        G.append([(u0 + a, v0 + v + (0.04 * math.sin(a * 8) * fold if end else 0), y + b) for a, b in row])
    hold(0.6); skin(T, G, lambda u, v, e: dim(col, 0.92 + 0.13 * math.sin(v * 9.7 + (3 if u > u0 else 1)) * (1 if e < y + 0.75 else 0.25)), 'sheet', closed=False, near=near, mid=lambda o: (u0, o[1] if abs(o[1] - v0) < 1.9 else v0 + math.copysign(1.6, o[1] - v0), y + 0.35)); hold(1.0)


def hoop(F, u, v, y, r=0.25, w=0.15, rim=0xe9e6df, s=1):
    """A small van's wheel: its tread, its outer face (to side s), a cap."""
    n = 11; c = ring(r, n)
    for i in range(n): (a, b), (p, q) = c[i], c[(i + 1) % n]; F.face('paint', [(u - w / 2, v + a, y + r + b), (u + w / 2, v + a, y + r + b), (u + w / 2, v + p, y + r + q), (u - w / 2, v + p, y + r + q)], RUBBER, (0, a + p, b + q))
    for e, o, k, part in ((r, 0.0, RUBBER, 'paint'), (r * 0.66, 0.006, dim(rim, 0.72), 'metal'), (r * 0.4, 0.014, rim, 'metal')): F.face(part, [(u + s * (w / 2 + o), v + a, y + r + b) for a, b in ring(e, n)], k, (s, 0, 0))


VAN = [(.29, .655, 1.55, -1.57), (.35, .70, 1.62, -1.635), (.62, .712, 1.648, -1.65), (.93, .712, 1.64, -1.65), (.96, .708, 1.625, -1.648), (1.3, .668, 1.475, -1.62), (1.57, .628, 1.345, -1.58), (1.73, .585, 1.23, -1.53), (1.81, .49, 1.05, -1.4), (1.835, .25, .6, -.8)]


def kei(x, z, deg, low, high=PAPER, tail=False, load=None):
    """A box-shaped small van of the sixties' kind, 3.3 m long, two colours, round lamps, a rack on its roof, no maker's sign; tail: its back door up on a lit counter."""
    T = L.T(x, z, deg); F = T.small(); y = sum(L.gy(T, u, v) for u in (-0.6, 0.6) for v in (-1.0, 1.05)) / 4; r = 0.15; hold(0.55)
    def at(q, i):                                                     # (half the width, the front, the back at a height)
        for a, b in zip(VAN, VAN[1:]):
            if q <= b[0]: t = max(0.0, (q - a[0]) / (b[0] - a[0])); return a[i] + (b[i] - a[i]) * t
        return VAN[-1][i]
    G = []
    for q, w, f, b in VAN:
        e = min(r, w * 0.5); G.append([(c[0] * (w - e) + e * math.cos(t), (f - e if c[1] > 0 else b + e) + e * math.sin(t), y + q) for k, c in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for t in (math.pi / 2 * (k + g / 3) for g in range(4))])
    skin(T, G, lambda u, v, q: low if q < y + 0.945 else high, skip=(lambda i, j: j == 11 and 1 <= i <= 5) if tail else None); T.face('paint', G[-1], high, (0, 0, 1)); T.box('metal', -0.62, 0.62, -1.5, 1.45, y + 0.17, y + 0.33, 0x2a2b31, 't')
    for s in (-1, 1):
        side = lambda q, v: (s * (at(q, 1) + 0.007), v, y + q)
        for v in (1.03, -1.0): F.face('paint', [(s * (at(max(0.3, 0.25 + 0.31 * math.sin(t)), 1) + 0.004), v + 0.31 * math.cos(t), y + max(0.3, 0.25 + 0.31 * math.sin(t))) for t in (math.pi * (0.06 + 0.88 * i / 9) for i in range(10))], 0x26262c, (s, 0, 0)); hoop(F, s * 0.655, v, y, s=s)
        for a, b, c, d in ((1.37, 0.5, 1.15, 0.5), (0.41, -0.46, 0.41, -0.46), (-0.55, -1.42, -0.55, -1.36)): F.face('metal', [(s * (at(q, 1) + 0.005), v, y + q) for q, v in ((1.0, a + 0.03), (1.0, b - 0.03), (1.54, d - 0.03), (1.54, c + 0.03))], 0xd9d5cc, (s, 0, 0.1)); F.face('glass', [(s * (at(q, 1) + 0.009), v, y + q) for q, v in ((1.03, a), (1.03, b), (1.51, d), (1.51, c))], 0x46566e, (s, 0, 0.1))
        for v in (0.455, -0.505): F.face('paint', [side(0.36, v - 0.007), side(0.36, v + 0.007), side(0.93, v + 0.007), side(0.93, v - 0.007)], dim(low, 0.66), (s, 0, 0))
        F.face('paint', [side(0.93, 1.5), side(0.93, -1.52), side(0.965, -1.52), side(0.965, 1.5)], 0xf6f2ea, (s, 0, 0)); [F.box('metal', *sorted((s * 0.712, s * 0.74)), v - 0.07, v + 0.07, y + 0.83, y + 0.855, STEEL, '') for v in (0.62, 0.32)]
        F.bar('metal', (s * 0.67, 1.3, y + 1.12), (s * 0.82, 1.36, y + 1.2), 0.015, 0.015, STEEL); F.box('metal', *sorted((s * 0.76, s * 0.9)), 1.33, 1.37, y + 1.16, y + 1.29, 0xd9d5cc, '')
        for e, o, k, p in ((0.12, 0.004, 0xd9d5cc, 'metal'), (0.09, 0.012, 0xfff1cf, 'lamp')): F.face(p, [(s * 0.46 + a, at(0.68, 2) + o, y + 0.68 + b) for a, b in ring(e, 12)], k, (0, 1, 0), p == 'lamp')
        F.box('paint', s * 0.46 - 0.05, s * 0.46 + 0.05, 1.63, 1.66, y + 0.49, y + 0.53, 0xf0a04a, 's'); F.box('lamp', *sorted((s * 0.56, s * 0.64)), -1.665, -1.64, y + 0.62, y + 0.82, 0xff6a5a, 'n', True)
        F.tube('metal', [(s * 0.44, v, y + 1.95) for v in (0.95, -1.35)], 0.014, 0xd9d5cc, 5); [F.tube('metal', [(s * 0.44, v, y + 1.95), (s * 0.5, v, y + 1.79)], 0.011, 0xd9d5cc, 4) for v in (0.8, -0.2, -1.2)]
    for v in (0.8, 0.4, 0.0, -0.4, -0.8, -1.2): F.tube('metal', [(-0.44, v, y + 1.955), (0.44, v, y + 1.955)], 0.011, 0xd9d5cc, 4)
    F.face('metal', [(-0.54, at(0.985, 2) + 0.004, y + 0.985), (0.54, at(0.985, 2) + 0.004, y + 0.985), (0.5, at(1.55, 2) + 0.004, y + 1.55), (-0.5, at(1.55, 2) + 0.004, y + 1.55)], 0xd9d5cc, (0, 1, 0.4)); F.face('glass', [(-0.51, at(1.01, 2) + 0.011, y + 1.01), (0.51, at(1.01, 2) + 0.011, y + 1.01), (0.47, at(1.525, 2) + 0.011, y + 1.525), (-0.47, at(1.525, 2) + 0.011, y + 1.525)], 0x46566e, (0, 1, 0.4))
    T.box('metal', -0.66, 0.66, 1.62, 1.7, y + 0.36, y + 0.45, 0xf0ece2, ''); [F.box('metal', -0.3 + 0.03 * i, 0.3 - 0.03 * i, 1.645, 1.662, y + 0.705 - i * 0.04, y + 0.718 - i * 0.04, 0xe9e6df, 's') for i in range(3)]
    T.box('metal', -0.66, 0.66, -1.72, -1.63, y + 0.36, y + 0.45, 0xf0ece2, '')
    if not tail: F.face('glass', [(-0.5, at(1.06, 3) - 0.01, y + 1.06), (0.5, at(1.06, 3) - 0.01, y + 1.06), (0.47, at(1.5, 3) - 0.01, y + 1.5), (-0.47, at(1.5, 3) - 0.01, y + 1.5)], 0x46566e, (0, -1, 0.1))
    else:                                                             # (its inside lit, a counter over the sill, the door above it)
        for s in (-1, 1): T.face('paint', [(s * 0.6, -1.6, y + 0.5), (s * 0.6, -0.5, y + 0.5), (s * 0.55, -0.5, y + 1.6), (s * 0.55, -1.55, y + 1.6)], 0xf3dcb8, (-s, 0, 0))
        T.face('wood', [(-0.6, -0.5, y + 0.5), (0.6, -0.5, y + 0.5), (0.55, -0.5, y + 1.6), (-0.55, -0.5, y + 1.6)], 0xd9b488, (0, -1, 0)); T.face('wood', [(-0.6, -1.64, y + 0.5), (0.6, -1.64, y + 0.5), (0.6, -0.5, y + 0.5), (-0.6, -0.5, y + 0.5)], 0xb99a78, (0, 0, 1)); T.face('paint', [(-0.55, -1.57, y + 1.6), (0.55, -1.57, y + 1.6), (0.55, -0.5, y + 1.6), (-0.55, -0.5, y + 1.6)], 0xf7ead2, (0, 0, -1))
        hold(0.15); F.box('lamp', -0.42, 0.42, -1.3, -1.25, y + 1.55, y + 1.58, WARM, 't', True); hold(0.6); T.box('wood', -0.62, 0.62, -1.98, -1.1, y + 0.8, y + 0.84, 0xc99a68, ''); [F.bar('metal', (s * 0.55, -1.94, y + 0.8), (s * 0.55, -1.64, y + 0.45), 0.025, 0.025, STEEL) for s in (-1, 1)]
        for i in range(6): F.lathe('paint', -0.5 + 0.09 * (i % 3), -1.82 + 0.1 * (i // 3), [(0.026, y + 0.84), (0.036, y + 0.93)], WHITE, 7, cap=False)
        F.box('metal', 0.08, 0.46, -1.62, -1.3, y + 0.84, y + 1.2, 0xc9ccd2, 'b'); F.box('paint', 0.1, 0.44, -1.63, -1.62, y + 1.06, y + 1.18, SALMON, 'n'); F.box('metal', 0.1, 0.44, -1.72, -1.62, y + 0.845, y + 0.875, DARK, 'b'); [(F.lathe('metal', 0.18 + i * 0.18, -1.68, [(0.035, y + 1.0), (0.035, y + 1.05)], 0x8a8f98, 8), F.bar('wood', (0.18 + i * 0.18, -1.7, y + 1.01), (0.15 + i * 0.18, -1.84, y + 0.985), 0.022, 0.022, 0x5a3f30)) for i in (0, 1)]; [F.lathe('paint', 0.14 + i * 0.08, -1.46, [(0.024, y + 1.2), (0.032, y + 1.27)], (WHITE, SALMON)[i % 2], 7, cap=False) for i in range(4)]; [F.lathe('glass', -0.45 + i * 0.16, -1.3, [(0.05, y + 0.84), (0.05, y + 1.02), (0.03, y + 1.06)], (0xd98a5a, 0x9fd0a2, 0xe9c46a)[i], 8) for i in range(3)]
        T.box('paint', -0.6, 0.6, -2.42, -1.56, y + 1.76, y + 1.795, high, ''); F.face('glass', [(-0.45, -2.3, y + 1.752), (0.45, -2.3, y + 1.752), (0.45, -1.78, y + 1.752), (-0.45, -1.78, y + 1.752)], 0x46566e, (0, 0, -1)); [F.tube('metal', [(s * 0.56, -1.6, y + 1.3), (s * 0.56, -2.1, y + 1.76)], 0.012, STEEL, 4) for s in (-1, 1)]
        L.pool(*L.xz(T, 0, -2.7), 2.3, WARM, 0.42)
    if load: [L.flat(F, u, v, y + 1.965, 0.27, 0.2, c, 6) for u, v, c in load]
    hold(1.0); L.solid(T, -0.72, 0.72, -1.72 if not tail else -1.98, 1.7, y + 1.85)


GLASS = dict(rx7=(-.66, .81, -.06, 1.08), s14=(-.49, .96, .01, 1.17), supra=(-.39, .93, .11, 1.15), r32=(-.59, .95, .01, 1.24), ae86=(-.47, .98, -.07, 1.23), civic=(-.69, .92, -.09, 1.18), evo6=(-.63, 1.04, -.13, 1.33), impreza=(-.7, 1.05, -.3, 1.25))   # (where each kind's windscreen lies: along the car and up, its foot and its head)


def car(x, z, deg, what, price=None, side=1, lift=0.0, neon=None, band=PINK):
    """A parked car, a sheet with its price (figures alone) in the windscreen."""
    L.car(x, z, deg, what, lift, neon)
    if not price: return
    T = L.T(x, z, deg); F = T.small(); g = {(u, v): L.gy(T, u, v) for u in (-0.72, 0.72) for v in (-1.25, 1.25)}; y = sum(g.values()) / 4 + lift; gu = (g[0.72, 1.25] + g[0.72, -1.25] - g[-0.72, 1.25] - g[-0.72, -1.25]) / 2.88; gv = (g[0.72, 1.25] + g[-0.72, 1.25] - g[0.72, -1.25] - g[-0.72, -1.25]) / 5.0
    z0, y0, z1, y1 = GLASS[what.split(' ')[0]]; l = math.hypot(z1 - z0, y1 - y0); a, b = (z1 - z0) / l, (y1 - y0) / l; m = l * 0.47
    def at(p, q, o=0.03): v, e = -(z0 + a * (m + q)) + b * o, y0 + b * (m + q) + a * o; return (p + side * 0.27, v, y + e + gu * (p + side * 0.27) + gv * v)
    n = (0, b, a); q = lambda x0, x1, e0, e1, o: [at(x0, e0, o), at(x1, e0, o), at(x1, e1, o), at(x0, e1, o)]; hold(0.35); F.face('paint', q(-0.27, 0.27, -0.17, 0.17, 0.03), 0xfbf8f0, n); F.face('paint', q(-0.27, 0.27, 0.115, 0.17, 0.033), band, n)
    for P, _ in outline(price, 0.15, 'sans')[0]: F.face('paint', [at(p[0], p[1] - 0.06, 0.034) for p in P], 0xc8203c, n)
    for i, e in enumerate((0.2, 0.14)): F.face('paint', q(-0.23, -0.23 + e * 2, -0.105 - i * 0.032, -0.09 - i * 0.032, 0.033), 0x6a6672, n)
    hold(1.0)


def lantern(p, i, d):
    """A paper lantern on its line, ribbed, lit from within."""
    c = (0xff9d8c, 0xffe3b0, 0xffb3cf, 0xfff0d2)[i % 4]; r = 0.17 + 0.03 * (i % 3 == 0); y = p[2] - 0.12; hold(0.4)
    for a, b in zip(((0.45, 0.0), (0.92, 0.25), (1.0, 0.55), (0.92, 0.85)), ((0.92, 0.25), (1.0, 0.55), (0.92, 0.85), (0.45, 1.1))): L.f.lathe('lamp', p[0], p[1], [(r * b[0], y - 2.05 * r * b[1]), (r * a[0], y - 2.05 * r * a[1])], dim(c, 0.98 - 0.1 * abs(a[1] + b[1] - 1.1)), 8, cap=False)
    for e in (0.0, 1.1): L.f.lathe('paint', p[0], p[1], [(r * 0.5, y - 2.05 * r * e - 0.02), (r * 0.5, y - 2.05 * r * e + 0.02)], 0x4a3a3e, 7)
    L.f.bar('metal', (p[0], p[1], y), (p[0], p[1], p[2]), 0.01, 0.01, DARK, skip='az'); hold(1.0)


def nobori(x, z, col, ink, word, h=4.4):
    """An upright cloth on a pole with a word down it, as stands in rows before such yards."""
    T = L.T(x, z, -6 + 60 * noise(x, z) - 30); F = T.small(); y = L.gy(T); hold(0.5); T.tube('metal', [(0, 0, y - 0.2), (0, 0, y + h)], 0.022, 0xe9e6df, 5); F.tube('metal', [(0, 0, y + h - 0.05), (0.62, 0, y + h - 0.05)], 0.012, 0xe9e6df, 4); F.lathe('concrete', 0, 0, [(0.2, y), (0.16, y + 0.14)], 0xaaa69e, 9)
    b = lambda e: 0.0 if e < 0.75 else 0.3 * (e - 0.75) ** 1.4 * 3; P = lambda a, e: (0.03 + 0.56 * a - 0.12 * a * b(e), 0.16 * a * b(e), y + h - 0.08 - 2.7 * e)
    for e0, e1 in ((0, 0.4), (0.4, 0.75), (0.75, 0.88), (0.88, 1.0)): T.face('sheet', [P(0, e0), P(1, e0), P(1, e1), P(0, e1)], col, (0, 1, 0))
    for i, c in enumerate(word):
        for s in (1, -1):
            for q, _ in outline(c, 0.27, 'sans')[0]: F.face('paint', [(0.31 + s * p[0], s * 0.012, y + h - 0.5 - i * 0.345 + p[1]) for p in q], ink, (0, s, 0))
    hold(1.0); L.S.post(x, z, 0.16, y + 2.5)


def half(x, z, deg, col, y, l=3.0, open_=False, post=None):
    """Half a sea container, 3 m long, its doors to +v, standing at height y; post: timber cribs under it down to the ground."""
    T = L.T(x, z, deg); F = T.small(); a, b, h = 1.22, l / 2, 2.59; t = y + h; hold(0.55); T.box('metal', -a, a, -b, b, y, t, col, 'bs' if open_ else 'b')
    for s in (-1, 1):
        for i in range(5): e = -b + 0.17 + i * 0.56; F.box('metal', *sorted((s * a, s * (a + 0.035))), e, e + 0.3, y + 0.16, t - 0.12, dim(col, 1.06), 'b')
        for q in (y + 0.07, t - 0.06): T.box('metal', *sorted((s * a, s * (a + 0.05))), -b, b, q - 0.07, q + 0.06, dim(col, 0.84), '')
        for e in (-b, b): T.box('metal', s * a - 0.06, s * a + 0.06, e - 0.06, e + 0.06, y - 0.02, t + 0.02, dim(col, 0.78), 'b')
    for q in (y + 0.07, t - 0.06): T.box('metal', -a, a, b, b + 0.05, q - 0.07, q + 0.06, dim(col, 0.84), 'n')
    if open_:
        for s in (-1, 1): D = T.turn((s * a, b), s * 108); D.box('metal', *sorted((0, -s * 1.18)), -0.03, 0.02, y + 0.12, t - 0.12, dim(col, 0.94), ''); T.face('metal', [(s * (a - 0.05), -b, y + 0.05), (s * (a - 0.05), b, y + 0.05), (s * (a - 0.05), b, t), (s * (a - 0.05), -b, t)], dim(col, 0.86), (-s, 0, 0))
        T.face('metal', [(-a, -b + 0.05, y), (a, -b + 0.05, y), (a, -b + 0.05, t), (-a, -b + 0.05, t)], dim(col, 0.8), (0, 1, 0)); T.face('wood', [(-a, -b, y + 0.05), (a, -b, y + 0.05), (a, b, y + 0.05), (-a, b, y + 0.05)], 0x9c8268, (0, 0, 1)); T.face('metal', [(-a, -b, t - 0.05), (a, -b, t - 0.05), (a, b, t - 0.05), (-a, b, t - 0.05)], dim(col, 0.8), (0, 0, -1))
        L.tube(T, [(0, b - 0.5, t - 0.12), (0, -b + 0.5, t - 0.12)], WARM, 0.025); L.pool3(T, 0, 0.2, y + 0.07, 1.1, 1.3, WARM, 0.6); L.pool(*L.xz(T, 0, b + 1.3), 2.0, WARM, 0.32)
        for i, (u, v, c) in enumerate(((-0.8, -0.9, 0xe7c25a), (-0.75, -0.2, 0xd97a9c), (0.8, -0.95, 0xe9e9ee))): [L.flat(F, u, v, y + 0.05 + k * 0.22, 0.3, 0.21, c) if k == 3 + i % 2 else F.lathe('paint', u, v, [(0.24, y + 0.05 + k * 0.22), (0.3, y + 0.09 + k * 0.22), (0.3, y + 0.22 + k * 0.22), (0.24, y + 0.26 + k * 0.22)], RUBBER, 11, cap=False) for k in range(4 + i % 2)]
        for i in range(4): hold(0.6); F.box('paint', 0.2 + 0.03 * i, 0.72 + 0.03 * (i % 2), -0.3, 0.2, y + 0.05 + i * 0.3, y + 0.33 + i * 0.3, (0xc9a57c, 0xb99a78, 0xd9c2a0, 0xc09a72)[i], 'b')
    else:
        T.face('paint', [(-0.012, b + 0.012, y + 0.12), (0.012, b + 0.012, y + 0.12), (0.012, b + 0.012, t - 0.12), (-0.012, b + 0.012, t - 0.12)], dim(col, 0.5), (0, 1, 0))
        for u in (-0.86, -0.32, 0.32, 0.86): F.tube('metal', [(u, b + 0.05, y + 0.12), (u, b + 0.05, t - 0.1)], 0.017, 0xd6d8dc, 5); F.bar('metal', (u, b + 0.06, y + 1.05), (u - 0.2 * (1 if u > 0 else -1), b + 0.07, y + 1.05), 0.03, 0.02, 0xd6d8dc)
    if post:                                                          # (sleepers laid crosswise)
        for v in (-b + 0.25, b - 0.25):
            for u in (-0.95, 0.95):
                g = min(L.gy(T, u + p, v + q) for p in (-0.3, 0.3) for q in (-0.2, 0.2)); n = max(1, round((y - g) / 0.16))
                for i in range(n): e = y - (i + 1) * (y - g + 0.06) / n; k = i % 2; T.box('wood', u - (0.3 if k else 0.12), u + (0.3 if k else 0.12), v - (0.12 if k else 0.22), v + (0.12 if k else 0.22), e, e + (y - g + 0.06) / n, dim(0x8a7460, 0.9 + 0.2 * noise(i, u, v)), '')
    hold(1.0); L.solid(T, -a - 0.05, a + 0.05, -b, b, t)
    return t


# ================================================================ the lean-to against the hall's wall: a level floor, its west door at the ground's height, its east end a dock
A = L.T(553.4, -4414.7, 2.5); S = A.small(); FL = 36.93; W, D, H = 5.5, -5.75, 3.75; HOUSE = -7.75; col = 0xf3ecfb; trim = 0x8a78bd; hold(0.7)
DOORS = ((-5.15, -1.65), (1.9, 5.15)); HEAD = 2.95
lo = min(L.gy(A, u, v) for u in (-W, 0, W) for v in (0, D)) - 0.5
A.box('concrete', -W, W, HOUSE, 0, lo, FL, 0xa9a49f, 'b')
for u0, u1 in ((-W, DOORS[0][0]), (DOORS[0][1], DOORS[1][0]), (DOORS[1][1], W)): A.box('panels', u0, u1, -0.14, 0, FL, FL + H, col, 'b')
for u0, u1 in DOORS: A.box('panels', u0, u1, -0.14, 0, FL + HEAD, FL + H, col, 'we'); [S.box('metal', *sorted((e, e + k * 0.1)), 0, 0.05, FL, FL + HEAD + 0.1, trim, 'bn') for e, k in ((u0, -1), (u1, 1))]; S.box('metal', u0 - 0.1, u1 + 0.1, 0, 0.05, FL + HEAD, FL + HEAD + 0.1, trim, 'n')
R0, R1 = FL + H + 0.1, FL + H + 0.42                                  # (the roof's fall, from the hall's wall to the front)
for s in (-1, 1):
    A.face('panels', [(s * W, 0, FL), (s * W, HOUSE, FL), (s * W, HOUSE, R1), (s * W, 0, R0)], dim(col, 0.95), (s, 0, 0)); A.face('plaster', [(s * (W - 0.14), -0.14, FL), (s * (W - 0.14), D, FL), (s * (W - 0.14), D, FL + H), (s * (W - 0.14), -0.14, FL + H)], NIGHT, (-s, 0, 0))
A.face('metal', [(-W - 0.2, 0.3, R0), (W + 0.2, 0.3, R0), (W + 0.2, HOUSE, R1), (-W - 0.2, HOUSE, R1)], 0x8d86a8, (0, 0, 1)); A.box('metal', -W - 0.22, W + 0.22, 0.28, 0.4, R0 - 0.16, R0 + 0.03, trim, ''); A.face('metal', [(-W - 0.2, 0.3, R0 - 0.02), (W + 0.2, 0.3, R0 - 0.02), (W + 0.2, 0, FL + H), (-W - 0.2, 0, FL + H)], dim(trim, 0.8), (0, 0, -1))
for i in range(11): u = -W + i * 1.1; A.bar('metal', (u, 0.28, R0 + 0.02), (u, HOUSE, R1 + 0.02), 0.05, 0.04, 0x9d96b8)
A.face('plaster', [(-W, D, FL), (W, D, FL), (W, D, FL + H), (-W, D, FL + H)], dim(NIGHT, 1.12), (0, 1, 0)); A.face('plaster', [(-W, -0.14, FL + H - 0.02), (W, -0.14, FL + H - 0.02), (W, D, FL + H - 0.02), (-W, D, FL + H - 0.02)], dim(NIGHT, 0.7), (0, 0, -1)); A.face('plaster', [(-W, -0.145, FL), (W, -0.145, FL), (W, -0.145, FL + 0.01), (-W, -0.145, FL + 0.01)], NIGHT, (0, -1, 0))
A.face('concrete', [(-W + 0.1, 0, FL + 0.004), (W - 0.1, 0, FL + 0.004), (W - 0.1, D, FL + 0.004), (-W + 0.1, D, FL + 0.004)], 0x77709a, (0, 0, 1)); hold(1.0)
# the way in, a wedge of concrete at the west door; the dock's edge with its rubber blocks; two steps at the small door
hold(0.8); g0, g1 = (L.gy(A, u, 1.5) + 0.015 for u in DOORS[0]); A.face('concrete', [(DOORS[0][0] - 0.1, 0, FL), (DOORS[0][1] + 0.1, 0, FL), (DOORS[0][1] + 0.1, 1.5, g1), (DOORS[0][0] - 0.1, 1.5, g0)], 0xaca79f, (0, 0, 1)); A.face('concrete', [(DOORS[0][1] + 0.1, 0, FL), (DOORS[0][1] + 0.1, 1.5, g1), (DOORS[0][1] + 0.1, 0, FL - 0.6)], 0x99948c, (1, 0, 0))
for u in (2.3, 3.5, 4.75): S.box('paint', u - 0.13, u + 0.13, 0, 0.12, FL - 0.42, FL - 0.06, RUBBER, '')
S.box('paint', DOORS[1][0], DOORS[1][1], 0, 0.02, FL - 0.05, FL + 0.01, 0xf0c98a, 'b')
for i in range(3): A.box('concrete', 0.72, 1.78, i * 0.3, (i + 1) * 0.3, FL - 0.9, FL - 0.02 - i * 0.16, 0xb4afa6, 'b')
# the west door rolled up, the east one half way, light under it; the small door behind a cloth cut in two
hold(0.75); u0, u1 = DOORS[0]; A.box('metal', u0, u1, -0.5, -0.12, FL + HEAD - 0.36, FL + HEAD, 0xf0e6ea, ''); u0, u1 = DOORS[1]; HALF = 1.42
for j in range(5): q0 = FL + HALF + (HEAD - HALF) * j / 5; A.box('metal', u0, u1, -0.12, -0.05, q0 + 0.014, q0 + (HEAD - HALF) / 5 - 0.012, dim(0xf0e6ea, 0.96 + 0.05 * (j % 2)), 'we')
A.face('metal', [(u0, -0.1, FL + HALF), (u1, -0.1, FL + HALF), (u1, -0.1, FL + HEAD), (u0, -0.1, FL + HEAD)], 0xa79fb4, (0, 1, 0)); S.box('metal', u0, u1, -0.14, -0.03, FL + HALF - 0.05, FL + HALF + 0.02, DARK, '')
A.box('paint', 0.8, 1.7, 0, 0.03, FL - 0.02, FL + 2.1, 0x8d5f86, 'bn'); hold(0.5)
for i, (p, q) in enumerate(((0.78, 1.23), (1.27, 1.72))): S.face('sheet', [(p, 0.09, FL + 2.05), (q, 0.09, FL + 2.05), (q + 0.02, 0.14, FL + 1.2), (p - 0.02, 0.17 - 0.05 * i, FL + 1.2)], 0x3f5a9a, (0, 1, 0.1))
S.tube('wood', [(0.66, 0.09, FL + 2.07), (1.84, 0.09, FL + 2.07)], 0.018, 0x8a6a4a, 5); [S.face('paint', [(1.25 + s * 0.02, 0.175, FL + 1.42), *[(1.25 + s * (0.02 + 0.27 * math.sin(math.pi * i / 12)), 0.175, FL + 1.42 + 0.27 * math.cos(math.pi * i / 12)) for i in range(7)]], 0xffd0dc, (0, 1, 0)) for s in (-1, 1)]; hold(1.0)
L.word(S, 0.0, 0.012, FL + HEAD + 0.27, 'AUTOJA MEREN TAKAA', 0.36, 0x6a3f8f, font='slant', keep=0.5)
for u in (-4.6, -2.2, 2.7, 4.3): S.tube('metal', [(u, 0, FL + H - 0.12), (u, 0.42, FL + H - 0.04), (u, 0.62, FL + H - 0.2)], 0.014, DARK, 5); S.lathe('paint', u, 0.62, [(0.15, FL + H - 0.34), (0.05, FL + H - 0.2)], 0x5a3f86, 9); hold(0.15); S.face('lamp', [(u + a, 0.62 + b, FL + H - 0.335) for a, b in ring(0.12, 8)], 0xffe6bd, (0, 0, -1), True); hold(1.0); L.pool(*L.xz(A, u, 1.5), 1.9, WARM, 0.22)
# the room: three cars asleep, tubes of violet and pink, wheels on the back wall
for u, P, c, up, a in ((-3.35, WINGED, 0xb9c4e6, (1.3, 1), 9), (0.1, COUPE, 0xe6c8dc, None, -2), (3.5, COUPE, 0xc2d6e4, (1.3, -1), -7)):
    C_ = L.T(*L.xz(A, u, -3.05), 2.5 + a); cloth(C_, 0, 0, FL, P, c, up=up, fold=1.5)
    if up: w_ = L.T(*L.xz(C_, up[1] * 0.8, 1.3), 2.5 + a - 90 * up[1]); L.wheel(w_.small(), 0, 0, FL + 0.31, 0.31, 0.22, 0xe7c25a if up[1] > 0 else 0xe9e9ee, 6)
L.rimwall(A, -2.6, D + 0.02, FL + 2.05, 6, 2); hold(1.0)
for v, c in ((-1.4, VIOLET), (-4.4, PINK)): L.tube(A, [(-4.9, v, FL + H - 0.12), (4.9, v, FL + H - 0.12)], c, 0.028)
for u, v, r, c, k in ((-3.4, -1.0, 2.2, 0xa98cff, 0.85), (0, -2.6, 3.0, 0x8c9cff, 0.55), (3.4, -1.0, 2.2, 0xc58cff, 0.85)): L.pool3(A, u, v, FL + 0.02, r, 1.9, c, k)
G_ = lambda c, k: tuple((((c >> s) & 255) / 255) ** 2.2 * k for s in (16, 8, 0))
for i in range(5): u0, u1 = -W + 0.16 + i * 2.14, -W + 0.16 + (i + 1) * 2.14; L.raw('glow', [(*A.P(u, D + 0.03), e) for u, e in ((u0, FL), (u1, FL), (u1, FL + H), (u0, FL + H))], [G_(0x7a6cff, 0.03), G_(0x7a6cff, 0.03), G_(0xd98cff, 0.34), G_(0xd98cff, 0.34)], out=A.D((0, 1, 0)))
for s in (-1, 1): L.raw('glow', [(*A.P(s * (W - 0.17), v), e) for v, e in ((-0.2, FL), (D, FL), (D, FL + H), (-0.2, FL + H))], [G_(0x7a6cff, 0.05), G_(0x7a6cff, 0.03), G_(0xd98cff, 0.3), G_(0xd98cff, 0.2)], out=A.D((-s, 0, 0)))
L.pool(*L.xz(A, -3.4, 1.9), 2.7, 0xb48cff, 0.5); L.pool(*L.xz(A, 3.5, 1.6), 2.4, 0xb48cff, 0.42, oval=1.3)
L.S.slab([L.xz(A, *p) for p in ((-W, HOUSE), (W, HOUSE), (W, 0), (-W, 0))], FL); L.S.slab([L.xz(A, DOORS[0][0] - 0.1, 0), L.xz(A, DOORS[0][1] + 0.1, 0), L.xz(A, DOORS[0][1] + 0.1, 1.5), L.xz(A, DOORS[0][0] - 0.1, 1.5)], [(*L.xz(A, DOORS[0][0] - 0.1, 0), FL), (*L.xz(A, DOORS[0][1] + 0.1, 0), FL), (*L.xz(A, DOORS[0][1] + 0.1, 1.5), g1)])
L.S.wall(*[L.xz(A, *p) for p in ((-W, 0), (-W, HOUSE), (W, HOUSE), (W, 0))], top=FL + H, both=True); L.S.wall(L.xz(A, DOORS[0][1], 0), L.xz(A, W, 0), top=FL + H, both=True); L.S.wall(L.xz(A, -W, 0), L.xz(A, DOORS[0][0], 0), top=FL + H, both=True); L.S.wall(L.xz(A, -W, -0.9), L.xz(A, W, -0.9), top=FL + 1.2, both=True)

# ---- by the doors: two drinks machines, cold and hot, sets of deep wheels, tyres
L.vending(*L.xz(A, -1.02, 0.42), 2.5, 0xf4eef2, PINK, 'KYLMÄÄ'); L.vending(*L.xz(A, 0.06, 0.42), 2.5, 0xe99fb4, AMBER, 'KUUMAA')

# ================================================================ the sign on the hall's roof: a sun of bent tube over a wave, and the word
ROOF, Y = 41.73, 42.45; B = L.T(554.6, -4423.2, 2.5); K = B.small(); hold(0.8); word = 1.75
for q in (0.35, 1.45, 2.5): B.bar('metal', (-6.1, -0.12, Y + q), (4.6, -0.12, Y + q), 0.07, 0.07, 0x55516a)
for u in (-6.0, -3.6, -1.2, 1.7, 4.5): B.bar('metal', (u, -0.12, ROOF - 0.05), (u, -0.12, Y + 2.65), 0.08, 0.08, 0x55516a, skip='az'); B.bar('metal', (u, -0.12, Y + 2.0), (u, -1.7, ROOF), 0.05, 0.05, 0x55516a); B.box('concrete', u - 0.22, u + 0.22, -1.95, -1.5, ROOF - 0.02, ROOF + 0.16, 0xaaa69e); B.box('metal', u - 0.12, u + 0.12, -0.24, 0.0, ROOF - 0.02, ROOF + 0.03, 0x55516a, 'b')
hold(1.0); cx, cy = -4.45, Y + 1.02
B.face('metal', [(cx + 1.78 * math.cos(math.pi * i / 16), -0.06, cy + 1.78 * math.sin(math.pi * i / 16)) for i in range(17)], 0x4a2f52, (0, 1, 0)); B.face('metal', [(cx + 1.78 * math.cos(math.pi * i / 16), -0.08, cy + 1.78 * math.sin(math.pi * i / 16)) for i in range(17)], 0x4a2f52, (0, -1, 0))
for i, (r, c) in enumerate(((1.72, 0xffb0cf), (1.36, 0xffa9a4), (1.0, 0xffbf96), (0.64, 0xffd894), (0.28, 0xffeeb8))): L.tube(B, [(cx + r * math.cos(math.pi * j / (16 - 2 * i)), 0.02, cy + r * math.sin(math.pi * j / (16 - 2 * i))) for j in range(17 - 2 * i)], c, 0.062)
for i in range(3): L.tube(B, [(cx - 1.95 + 3.9 * j / 18, 0.03, cy - 0.2 - i * 0.24 + 0.075 * math.sin(j * 1.05 + i * 1.6)) for j in range(19)], (0x7fe9ee, 0x6fcff2, 0x8fb0ff)[i], 0.045)
L.neon(B, 1.4, -0.02, Y + 0.55, 'TUONTI', word, 0xa6fff6, 'slant', r=0.075, halo=0.2, solid=0x3a2450); L.halo(B, cx, -0.05, cy + 0.5, 3.0, 2.6, PINK, 0.2)

# ================================================================ the rows: noses to the way in, a price in each windscreen
WEST = [('rx7 #f2b41c', '219'), None, ('s14 ~5a3f86', '165'), ('r32 ~b4b8bb', '296'), ('ae86 #f0f0ec', '172'), None, ('supra #1c2a52', '389'), ('civic #eeeeea', '94'), ('evo6 #f2f2ee', '176')]
for i, c in enumerate(WEST):
    x, z = 544.55, -4391.6 + i * 2.95
    if c: car(x + 0.12 * math.sin(i * 2.1), z, 270 + 2.4 * math.sin(i * 1.7), c[0], c[1], side=(-1) ** i, band=(PINK, 0x7fc9d6, 0xf0b25a)[i % 3])
MID = [('evo6 #c80d14', '183'), ('rx7 #c9ccd0', '205'), None, ('impreza blue', '139'), ('s14 #eeeeea', '149'), None, ('r32 ~3a3e44', '275'), ('civic #c21a20', '79')]
for i, c in enumerate(MID):
    x, z = 556.55, -4391.0 + i * 2.95
    if c: car(x + 0.1 * math.sin(i * 1.3 + 1), z, 90 + 2.2 * math.sin(i * 2.3 + 1), c[0], c[1], side=(-1) ** (i + 1), band=(0x7fc9d6, PINK, 0xf0b25a)[i % 3])
for i, c in enumerate((('civic #f2b90f', '92'), ('ae86 #b3191b', '159'), None, ('s14 ~2b4f8a', '153'))):
    if c: car(565.7, -4389.6 + i * 2.95, 270 + 2 * math.sin(i * 1.9), c[0], c[1], side=(-1) ** i)
car(575.4, -4386.2, 91, 'rx7 #5c0815', '248')
# the one in its film: milky sheets taped over its bonnet, glass, roof and doors, foam against its sides, a gap left for whoever drove it off the ship
x, z = 545.15, -4388.65; L.car(x, z, 271, 's14 ~a01c2a'); T = L.T(x, z, 271); F = T.small(); g = {(u, v): L.gy(T, u, v) for u in (-0.72, 0.72) for v in (-1.25, 1.25)}; y = sum(g.values()) / 4; gu = (g[0.72, 1.25] + g[0.72, -1.25] - g[-0.72, 1.25] - g[-0.72, -1.25]) / 2.88; gv = (g[0.72, 1.25] + g[-0.72, 1.25] - g[0.72, -1.25] - g[-0.72, -1.25]) / 5.0
TOP = [(-2.0, .67, .65, .64), (-1.7, .74, .73, .70), (-1.3, .81, .79, .77), (-.9, .86, .855, .83), (-.6, .91, .90, .87), (-.46, .975, .975, .95), (-.2, 1.09, 1.085, 1.06), (.06, 1.19, 1.185, 1.155), (.17, 1.21, 1.20, 1.175), (.5, 1.25, 1.24, 1.205), (.95, 1.215, 1.205, 1.17), (1.54, .975, .955, .935), (1.78, .935, .94, .925), (2.02, .925, .92, .91)]   # (how high this kind stands: along it, at its middle, 0.3 and 0.6 m out)
def on(u, w, o):
    """The point o over the car's skin, u across it, w along it from the nose."""
    a, b = next((a, b) for a, b in zip(TOP, TOP[1:]) if a[0] <= w <= b[0]); t = (w - a[0]) / (b[0] - a[0]); h = [p + (q - p) * t for p, q in zip(a[1:], b[1:])]; k = min(abs(u) / 0.3, 2.0); e = h[int(k)] + (h[min(2, int(k) + 1)] - h[int(k)]) * (k - int(k)); return (u, -w, y + e + o + gu * u - gv * w)
def sheet(u0, u1, w0, w1, o=0.03):
    W_ = [w0, *[p[0] for p in TOP if w0 + 0.03 < p[0] < w1 - 0.03], w1]; n = max(2, round((u1 - u0) / 0.3)); G = [[on(u0 + (u1 - u0) * i / n + (0.02 * math.sin(w * 9 + i) if i in (0, n) else 0), w, o + 0.008 * math.sin(i * 2.1 + w * 6)) for i in range(n + 1)] for w in W_]; hold(0.7); skin(T, G, lambda u, v, e: dim(0xeef3fb, 0.94 + 0.06 * math.sin(u * 9 + v * 5)), 'sheet', closed=False, near=True, mid=lambda q: (q[0], q[1], y)); hold(1.0)
def tape(u0, u1, w0, w1, col=0x5fa3dc):
    n = max(1, round(max(u1 - u0, w1 - w0) / 0.3)); hold(0.45)
    for i in range(n):
        a, b = ((u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n), (w0, w1)) if u1 - u0 > w1 - w0 else ((u0, u1), (w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n)); F.face('sheet', [on(p, q, 0.043) for p, q in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1]))], col, (0, 0, 1))
    hold(1.0)
sheet(-.6, .6, -1.97, -.63); sheet(0.02, .56, -.44, .05); sheet(-.56, 0.02, -.14, .05); sheet(-.57, .57, .18, .96); sheet(-.6, .6, 1.55, 2.0)
for a in ((-.62, .62, -1.98, -1.93), (-.62, .62, -.67, -.62), (-.6, .6, .16, .21), (-.6, .6, .93, .98), (-.62, .62, 1.54, 1.59), (-.05, .0, -1.93, -.67), (-0.01, 0.04, -.44, -.14), (-.57, 0.04, -.17, -.12)): tape(*a, col=0x5fa3dc if a[0] < -0.5 else 0xff8fb4)
for s in (-1, 1):
    P = lambda w, e, o=0.02: (s * (0.835 - 0.02 * max(0, (e - 0.62) / 0.17) + o), -w, y + e + gu * s * 0.83 - gv * w); hold(0.7)
    for w0, w1 in ((-.42, .3), (.32, 1.0)): [F.face('sheet', [P(w0, a), P(w1, a), P(w1, b), P(w0, b)], 0xe6edf8, (s, 0, 0.1)) for a, b in ((0.34, 0.62), (0.62, 0.79))]
    hold(0.45)
    for w in (-.3, .22, .8): F.box('sheet', *sorted((s * 0.855, s * 0.885)), -w - 0.09, -w + 0.09, y + 0.52, y + 0.61, 0x7fb8e6, '')
    F.face('sheet', [P(-.44, 0.76, 0.025), P(1.02, 0.76, 0.025), P(1.02, 0.8, 0.025), P(-.44, 0.8, 0.025)], 0x5fa3dc, (s, 0, 0.1)); hold(1.0)
# the one that came today, on the carrier at the head of the lower yard
L.carrier(572.0, -4396.2, 0); L.car(572.05, -4396.2, 270, 'supra #d4500f', lift=0.55)
# one just let out, its lamps to the way in
car(556.6, -4409.3, 66, 'rx7 #1b2a55', neon=VIOLET)

# ================================================================ where people stood a minute ago: coffee out of the small van's back
kei(557.3, -4403.6, 238, MINT, tail=True, load=((0.0, 0.35, 0xe7c25a), (0.02, -0.75, 0xe9e9ee)))
T = L.T(553.7, -4400.3, 32); F = T.small(); y = L.gy(T); hold(0.6); T.box('wood', -0.6, 0.6, -0.36, 0.36, y + 0.68, y + 0.71, 0xe9d9bd, ''); [F.bar('metal', (s * 0.5, e * 0.3, L.gy(T, s * 0.5, e * 0.3)), (s * 0.35, -e * 0.3, y + 0.68), 0.025, 0.025, STEEL) for s in (-1, 1) for e in (-1, 1)]
for u, v, c in ((-0.35, 0.1, WHITE), (-0.1, -0.18, 0xf2c9d4), (0.3, 0.16, WHITE), (0.42, -0.1, 0xbfe0da)): F.lathe('paint', u, v, [(0.028, y + 0.71), (0.04, y + 0.8)], c, 8, cap=False); F.face('paint', [(u + a, v + b, y + 0.785) for a, b in ring(0.034, 8)], 0x6a4a3a, (0, 0, 1))
F.box('sheet', -0.02, 0.22, -0.06, 0.12, y + 0.71, y + 0.72, 0xf4f0e6, 'b'); F.box('paint', 0.0, 0.2, -0.05, 0.11, y + 0.72, y + 0.75, 0xe58fae, 'b'); hold(1.0); L.solid(T, -0.6, 0.6, -0.36, 0.36, y + 0.71)
L.chair(552.9, -4399.2, 205, 0xe99fb4); L.chair(554.9, -4399.3, 150, 0x7fb8c4); L.chair(552.7, -4401.6, 300, 0xf0d08a)

# ---- half containers off the ship, one on another, one open on what came in it
g = lambda x, z: max(M.ground(x + a, z + b) for a in (-1.2, 1.2) for b in (-1.4, 1.4)) + 0.12
q1, q2 = g(563.4, -4417.0), g(566.5, -4416.6); t = half(563.4, -4417.0, 4, SALMON, q1, post=True); half(566.5, -4416.6, -3, MINT, q2, open_=True, post=True); half(563.8, -4417.1, -7, 0x9fc4e2, t + 0.02)

# ---- the second small van by the dock, wheels to go in it
kei(560.6, -4410.4, 28, SALMON)
L.rims(559.0, -4412.6, 10, 5, 0xe7c25a); L.rims(558.2, -4412.9, 40, 3, 0xe9e9ee, 8); L.tyres(546.3, -4412.2, 5); L.tyres(546.9, -4411.5, 3)
T = L.T(547.25, -4413.35, 28); F = T.small(); y = L.gy(T); hold(0.7); [T.box('wood', u - 0.055, u + 0.055, -0.4, 0.4, y + 0.1, y + 0.125, dim(WOOD, 0.9 + 0.2 * noise(i, 3)), '') for i, u in enumerate((-0.62, -0.42, -0.21, 0.0, 0.21, 0.42, 0.62))]; [T.box('wood', -0.67, 0.67, v - 0.05, v + 0.05, y - 0.04, y + 0.1, dim(WOOD, 0.8), 'b') for v in (-0.34, 0, 0.34)]; hold(1.0)
for i, c in enumerate((0xe7c25a, 0xe9e9ee, 0xd97a9c)): w_ = L.T(*L.xz(T, -0.46 + i * 0.44, 0.02 - 0.1 * i), 28 + 52); L.wheel(w_.small(), 0, 0, y + 0.435, 0.31, 0.22, c, (6, 8, 5)[i], 0.4 * i)
L.moped(557.3, -4413.55, 96, 0xf0b9a4)

# ---- lanterns from tree to post over the way in, bulbs along the lean-to
Q = [(546.9, -4397.4, 4.6), (556.2, -4397.2, 4.3), (546.2, -4405.6, 4.5), (559.4, -4406.6, 4.3)]
L._line(Q, 4.3, 0.55, [1, 3], 1.15, lantern)
for a, b in zip(Q, Q[1:]): L.pool((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.8, 0xffb98c, 0.2, oval=1.7, deg=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))

# ---- cloths in a row behind the west cars, a board where one turns in
for i, z in enumerate((-4393.2, -4387.2, -4381.3, -4375.3, -4369.5)): nobori(541.7, z, (0xf6c6d4, 0xf7f1e6, 0xbfe0da, 0xf6dfb4, 0xf6c6d4)[i], (0x5a3f86, 0xd0507a, 0x35607a, 0xb0506a, 0x5a3f86)[i], ('TUONTI', 'AUTOT', 'TUONTI', 'KAHVI', 'TUONTI')[i])
L.aframe(547.5, -4365.2, 12, [('TUONTI', 0.15, 0xffb3cf), ('AUTOJA', 0.1, WHITE), ('JA KAHVIA', 0.09, 0xbfe0da), ('AUKI', 0.15, 0xffe3b0)])

# ---- marks: a slow S of rubber from the way in to the court, drips where cars stood long
T = L.T(547.6, -4393.9, 20); F = T.small(); y = L.gy(T); hold(0.5); F.lathe('paint', 0, 0, [(0.12, y), (0.15, y + 0.26)], 0x5f9fd8, 10, cap=False); F.lathe('paint', 0, 0, [(0.145, y + 0.22), (0.07, y + 0.29), (0.0, y + 0.3)], 0xf7fbff, 10, cap=False); F.box('sheet', 0.24, 0.4, -0.05, 0.06, y, y + 0.07, 0xf0c95a, 'b'); F.box('sheet', -0.5, -0.2, 0.1, 0.35, y, y + 0.03, 0xf3b9cf, 'b'); hold(1.0)
L.burn((550.4, -4383.0), (549.4, -4408.0), -0.9, dark=0.62)
L.done()
