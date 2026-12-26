"""Tigutorn, Tartu's Snail Tower (2008): 23 storeys inside one spiral wall that climbs, thinner and thinner, from a sharp tip on the car park's side to an open
cone 87 m up. The wall's way and the height of its top are read off the Land Board's laser flight of 2024 every ten degrees of three and a half turns; its
windows, round, square and slits, are set out floor by floor after the slanted air photographs and street photographs.

    /tmp/bv/bin/python tools/tartu/blender/tigutorn.py
"""
import math
import random

from tartu import M, Kit, Site, dim
import parts

parts.hold(0.8)
O = (2222.9, 3216.4); S = Site('tigutorn', O, 0.0); k, f = Kit(S.y0), Kit(S.y0); D = random.Random(23)
WALL, IN, CONC, GLASS, FRAME, DARK, RED, RAIL = 0xede5df, 0xdc9d92, 0xd2cbc5, 0x5d7488, 0xe9ecee, 0x3a4552, 0xa8404c, 0xd9dde0
# (how far the wall stands from the middle, by the angle it has turned: 254 is the tip, 612 where the body closes on itself, then the terraces' drums)
R_ = [(254, 19.4), (260, 18.56), (270, 17.12), (280, 15.9), (290, 14.85), (300, 14.0), (310, 13.35), (320, 12.93), (330, 12.6), (340, 12.33), (350, 12.15), (360, 12.02), (370, 11.87), (380, 11.77), (390, 11.58), (400, 11.38), (410, 11.18), (420, 10.99), (430, 10.8),
      (440, 10.62), (450, 10.43), (460, 10.29), (470, 10.17), (480, 10.11), (490, 10.05), (505, 10.04), (520, 10.06), (530, 10.13), (540, 10.27), (550, 10.36), (560, 10.35), (570, 10.31), (580, 10.17), (590, 9.94), (600, 9.59), (612, 9.12), (630, 8.45), (645, 7.6), (660, 7.0),
      (675, 6.42), (690, 6.02), (705, 5.72), (720, 5.45), (735, 5.2), (750, 4.98), (765, 4.7), (780, 4.4), (795, 4.15), (810, 3.95), (825, 3.72), (840, 3.62), (870, 3.5), (900, 3.72), (930, 3.95), (945, 4.24), (960, 4.45), (990, 4.5), (1005, 4.5), (1020, 4.42), (1035, 4.33),
      (1050, 4.15), (1065, 3.88), (1080, 3.65), (1095, 3.42), (1110, 3.17), (1125, 2.92), (1140, 2.65), (1155, 2.36), (1170, 2.16), (1185, 2.02), (1200, 1.92), (1230, 1.78), (1260, 1.68), (1290, 1.54), (1320, 1.4), (1350, 1.22), (1380, 1.14), (1410, 1.1), (1440, 1.18), (1470, 1.3), (1490, 1.4)]
T_ = [(254, 62.9), (270, 64.1), (285, 65), (300, 65.85), (330, 67.25), (360, 68.6), (390, 69.6), (420, 70.6), (450, 71.3), (480, 71.9), (510, 72.4), (540, 72.98), (570, 73.6), (600, 74.3), (630, 74.85), (660, 75.3), (690, 75.7), (720, 76.1), (750, 76.55), (780, 77.05), (810, 77.45), (840, 77.72),
      (870, 78.05), (900, 78.4), (930, 78.7), (960, 79.2), (990, 79.78), (1020, 80.5), (1050, 81.18), (1080, 81.9), (1110, 82.5), (1140, 83.0), (1170, 83.6), (1200, 84.05), (1230, 84.42), (1260, 84.82), (1290, 85.2), (1320, 85.45), (1380, 85.9), (1440, 86.45), (1490, 87.05)]
Y0, PITCH, N = 7.0, 2.917, 19                                                             # (the body's underside, its storeys, how many to the first terrace)


def at(table, x):
    for (a, p), (b, q) in zip(table, table[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return table[-1][1]


R, T = (lambda a: at(R_, a)), (lambda a: at(T_, a))
def W(a, o=0.0): r = R(a) + o; return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
def out(a):                                                                               # (which way the wall looks there)
    p, q = W(a - 1.5), W(a + 1.5); l = math.dist(p, q); return ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)


def strip(K, part, a, b, y0, y1, col, o=0.0, inner=False, tops=None):
    """A piece of the wall between two angles, round to the light; tops: its upper edge's two heights."""
    p, q = W(a, o), W(b, o); n, m = out(a), out(b); g = -1 if inner else 1; t0, t1 = tops or (y1, y1)
    K._smooth(part, [(*p, y0), (*q, y0), (*q, t1), (*p, t0)], [(n[0] * g, n[1] * g, 0), (m[0] * g, m[1] * g, 0), (m[0] * g, m[1] * g, 0), (n[0] * g, n[1] * g, 0)], [parts.soft(col)] * 4)


def flat(K, part, p, q, y0, y1, col, n): K.face(part, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], col, (*n, 0))


# ---------------------------------------------------------------- the body: 36 pieces a round, 19 storeys, one to three openings a piece
def cell(a, b, y0, y1, holes, near):
    """One piece of one storey with its openings cut out and set back: holes [(kind, middle 0..1, width, foot, head)]."""
    A, B = W(a), W(b); L = math.dist(A, B); d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L); nm = out((a + b) / 2); na, nb = out(a), out(b); c = parts.soft(WALL); DEEP = 0.24
    P = lambda s, o=0.0: (A[0] + d[0] * s + nm[0] * o, A[1] + d[1] * s + nm[1] * o); nn = lambda s: tuple(na[i] + (nb[i] - na[i]) * s / L for i in (0, 1)) + (0.0,)
    wall = lambda pts: k._smooth('plaster', [(*P(s), y) for s, y in pts], [nn(s) for s, _ in pts], [c] * len(pts))
    if not holes: wall([(0, y0), (L, y0), (L, y1), (0, y1)]); return
    cuts = [0.0] + [((h[1] + g[1]) / 2 * L + (h[2] - g[2]) / 4) for h, g in zip(holes, holes[1:])] + [L]
    for (kind, m, w, lo, hi), s0, s1 in zip(holes, cuts, cuts[1:]):
        s = m * L; e0, e1, g0, g1 = s - w / 2, s + w / 2, y0 + lo, y0 + hi; pane = D.choices([GLASS, dim(GLASS, 0.82), 0x7f98a8, 0x9fcfca, 0xf0c98a], [5, 4, 3, 0.5, 0.9 if not near else 0.5])[0]; lit = pane == 0xf0c98a; pp = 'lamp' if lit else 'glass'
        if kind == 'o':
            n = 14 if w > 1 else 10; cx, cy, r = s, (g0 + g1) / 2, w / 2; ring = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            def edge(x, y): q = min((s1 - cx) / x if x > 1e-6 else ((s0 - cx) / x if x < -1e-6 else 1e9), (y1 - cy) / y if y > 1e-6 else ((y0 - cy) / y if y < -1e-6 else 1e9)); return (cx + x * q, cy + y * q)
            turn = lambda z: math.atan2(z[1] - cy, z[0] - cx) % (2 * math.pi); corners = sorted(((turn(z), z) for z in ((s0, y0), (s1, y0), (s1, y1), (s0, y1))))
            for i in range(n):
                p, q = ring[i], ring[(i + 1) % n]; t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; E_ = [edge(math.cos(t0), math.sin(t0))] + [z for t, z in corners if t0 + 1e-6 < t < t1 - 1e-6] + [edge(math.cos(t1), math.sin(t1))]
                wall([p, q, E_[-1], E_[-2]])
                for u, v in zip(E_[:-1], E_[1:-1]): wall([p, v, u])
                w0 = ((cx - (p[0] + q[0]) / 2), (cy - (p[1] + q[1]) / 2)); k.face('plaster', [(*P(p[0]), p[1]), (*P(q[0]), q[1]), (*P(q[0], -DEEP), q[1]), (*P(p[0], -DEEP), p[1])], dim(WALL, 0.93), (d[0] * w0[0], d[1] * w0[0], w0[1]))
            for i in range(1, n - 1, 2): idx = [0, i, i + 1] + ([i + 2] if i + 2 < n else []); k.face(pp, [(*P(ring[j][0], -DEEP + 0.02), ring[j][1]) for j in idx], pane, (*nm, 0), lit)
            if near:
                rr = [(*P(cx + (r - 0.04) * math.cos(2 * math.pi * i / n), -DEEP + 0.05), cy + (r - 0.04) * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; f.tube('paint', rr, 0.045, FRAME, 4)
                if w > 1.2: f.bar('paint', (*P(cx, -DEEP + 0.05), cy - r), (*P(cx, -DEEP + 0.05), cy + r), 0.05, 0.05, FRAME)
        else:
            wall([(s0, y0), (e0, y0), (e0, y1), (s0, y1)]); wall([(e1, y0), (s1, y0), (s1, y1), (e1, y1)]); wall([(e0, y0), (e1, y0), (e1, g0), (e0, g0)]); wall([(e0, g1), (e1, g1), (e1, y1), (e0, y1)])
            for x, g in ((e0, 1), (e1, -1)): k.face('plaster', [(*P(x), g0), (*P(x, -DEEP), g0), (*P(x, -DEEP), g1), (*P(x), g1)], dim(WALL, 0.93), (d[0] * g, d[1] * g, 0))
            k.face('plaster', [(*P(e0), g1), (*P(e1), g1), (*P(e1, -DEEP), g1), (*P(e0, -DEEP), g1)], dim(WALL, 0.86), (0, 0, -1)); k.face('concrete', [(*P(e0, 0.05), g0 + 0.01), (*P(e1, 0.05), g0 + 0.01), (*P(e1, -DEEP), g0 + 0.03), (*P(e0, -DEEP), g0 + 0.03)], 0xd9d5d0, (0, 0, 1))
            k.face(pp, [(*P(e0, -DEEP + 0.02), g0), (*P(e1, -DEEP + 0.02), g0), (*P(e1, -DEEP + 0.02), g1), (*P(e0, -DEEP + 0.02), g1)], pane, (*nm, 0), lit)
            if near:
                B_ = lambda x0, x1, z0, z1: f.face('paint', [(*P(x0, -DEEP + 0.06), z0), (*P(x1, -DEEP + 0.06), z0), (*P(x1, -DEEP + 0.06), z1), (*P(x0, -DEEP + 0.06), z1)], FRAME, (*nm, 0)); t = 0.07
                B_(e0, e1, g0, g0 + t); B_(e0, e1, g1 - t, g1); B_(e0, e0 + t, g0 + t, g1 - t); B_(e1 - t, e1, g0 + t, g1 - t)
                if w > 1.2: B_(s - 0.04, s + 0.04, g0 + t, g1 - t)


PLANS = [  # (what a piece of a storey may hold, and how often)
    ([('q', 0.5, 1.5, 0.85, 2.45)], 5), ([('q', 0.36, 1.05, 0.8, 2.45), ('q', 0.84, 0.36, 0.8, 2.3)], 4), ([('q', 0.17, 0.36, 0.7, 2.3), ('q', 0.62, 1.0, 0.85, 2.4)], 4), ([('q', 0.3, 0.55, 1.5, 2.05), ('o', 0.74, 0.62, 1.2, 1.82)], 4),
    ([('o', 0.5, 1.55, 0.75, 2.3)], 1.6), ([('q', 0.5, 0.95, 0.75, 2.45)], 5), ([('q', 0.22, 0.5, 0.6, 1.1), ('q', 0.72, 0.85, 0.8, 2.4)], 3), ([('o', 0.25, 0.62, 1.4, 2.02), ('q', 0.72, 0.8, 0.9, 1.7)], 3), ([('q', 0.5, 0.5, 1.3, 1.8)], 2), ([], 2)]
wide = ([('q', 0.52, 1.84, 0.85, 2.45)], 0)


def body():
    n = 36; An = [254 + 358 * i / n for i in range(n + 1)]
    for a, b in zip(An, An[1:]):
        m = (a + b) / 2; w = math.dist(W(a), W(b)); calm = m < 292                           # (the long blank side by the tip has few and small ones)
        for i in range(N):
            y0, y1 = Y0 + PITCH * i, Y0 + PITCH * (i + 1); r = D.random()
            if calm: H = [] if r < 0.62 else [[('q', 0.4, 0.45, 1.2, 1.7)], [('o', 0.6, 0.5, 1.4, 1.9)], [('q', 0.5, 0.75, 0.9, 2.3)]][i % 3] if m > 262 else []
            else: H = D.choices([p for p, _ in PLANS], [q for _, q in PLANS])[0]; H = wide[0] if r < 0.13 and w > 2.0 else H
            if w < 1.9 and len(H) == 2: H = H[:1] if H[0][2] > 0.5 else [('q', 0.5, 0.95, 0.75, 2.45)]
            cell(a, b, y0, y1, [(q[0], q[1], min(q[2], w * 0.84) if q[0] == 'q' else q[2], q[3], q[4]) for q in H], i < 6)
        y = Y0 + PITCH * N; r0 = floor_at(m); e = y
        while e < r0 - 0.5 and m > 300:                                                    # (the storeys over the first terrace, as far as they go round)
            H = D.choices([p for p, _ in PLANS], [q for _, q in PLANS])[0]; H = H[:1] if w < 1.9 else H; t = min(e + PITCH, r0); cell(a, b, e, t, [q for q in H if q[4] < t - e - 0.1], False); e = t
        q = (a + b) / 2
        for u, v in ((a, q), (q, b)): strip(k, 'plaster', u, v, e, 0, WALL, 0, False, (T(u), T(v)))


# ---------------------------------------------------------------- the terraces in steps round the drums, the drums themselves, the spiral's inside in salmon
STEPS = [(254, 307, 62.4), (307, 366, 65.38), (366, 492, 68.36), (492, 600, 71.42), (600, 632, 73.95)]
TOPS = [(632, 990, 76.65), (990, 1490, 78.6)]
def floor_at(a): return next((y for p, q, y in STEPS if p <= a < q), STEPS[-1][2])


def crown():
    A = [254 + 6 * i for i in range(207)]; A[-1] = 1490
    for a, b in zip(A, A[1:]):                                                             # (the wall's inner face and its rounded top)
        if a < 1000 or (a // 6) % 1 == 0:
            m = (a + b) / 2; base = floor_at(m) if m < 632 else 76.6 if m < 1000 else 76.7
            strip(k, 'plaster', a, b, base, 0, IN, -0.34, True, (T(a), T(b)))
            p, q, r, s = W(a), W(b), W(b, -0.34), W(a, -0.34); k.face('concrete', [(*p, T(a)), (*q, T(b)), (*r, T(b)), (*s, T(a))], 0xf1ece8, (0, 0, 1))
        if a >= 612: strip(k, 'plaster', a, b, floor_at(a - 360) - 0.05 if a < 960 else 76.6, 0, WALL, 0, False, (T(a), T(b)))
    # (the tip's end and the last end, closed)
    for a, base, g in ((254, 62.4, -1), (1490, 76.7, 1)): t_ = out(a); k.face('plaster', [(*W(a), base), (*W(a, -0.34), base), (*W(a, -0.34), T(a)), (*W(a), T(a))], WALL, (-t_[1] * g, t_[0] * g, 0))
    for i, (a0, a1, y) in enumerate(STEPS):
        n = max(3, round((a1 - a0) / 9)); X = [a0 + (a1 - a0) * j / n for j in range(n + 1)]; half = a0 + (a1 - a0) * (0.48 if i else 0.62)
        for a, b in zip(X, X[1:]):
            mid = (a + b) / 2; inn = lambda q: W(max(612, q + 360), -0.05) if q + 360 >= 612 else W(612, 0); dark = mid > half
            k.face('concrete' if not dark else 'grit', [(*W(a, -0.3), y), (*W(b, -0.3), y), (*inn(b), y), (*inn(a), y)], 0xcfc9c4 if not dark else 0x5c5a62, (0, 0, 1))
        if i < len(STEPS) - 1:                                                             # (the storey that begins there: a wall of glass in bays, a dark coping)
            y1 = STEPS[i + 1][2]; p, q = W(a1, -0.3), inn(a1); l = math.dist(p, q); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l); nn = (d[1], -d[0]); nn = nn if nn[0] * (W(a1 - 5)[0] - p[0]) + nn[1] * (W(a1 - 5)[1] - p[1]) > 0 else (-nn[0], -nn[1]); m = max(2, round(l / 1.15))
            flat(k, 'glass', p, q, y, y1 - 0.25, 0x6d8494, nn); flat(k, 'metal', p, q, y1 - 0.25, y1 + 0.12, DARK, nn); k.face('metal', [(*p, y1 + 0.12), (*q, y1 + 0.12), (q[0] - nn[0] * 0.3, q[1] - nn[1] * 0.3, y1 + 0.12), (p[0] - nn[0] * 0.3, p[1] - nn[1] * 0.3, y1 + 0.12)], DARK, (0, 0, 1))
            for j in range(m + 1): c = (p[0] + d[0] * l * j / m + nn[0] * 0.04, p[1] + d[1] * l * j / m + nn[1] * 0.04); k.bar('paint', (*c, y), (*c, y1 - 0.25), 0.09, 0.09, FRAME)
    for a0, a1, y in TOPS:                                                                 # (the drums' own floors)
        n = 24; ring = [W(a0 + (a1 - a0) * j / n, -0.2) for j in range(n + 1)] if a1 - a0 < 361 else [W(990 + 15 * j, -0.2) for j in range(25)]; y = 76.65 if a0 < 900 else 76.7
        for p, q in zip(ring, ring[1:]): k.face('concrete', [(0, 0, y), (*p, y), (*q, y)], 0xb9b2ae, (0, 0, 1))
        break
    # (the drums' few windows, the stair's glass between two of them, laid on the wall as they are under a metre)
    for a, y, w, h, kind in ((640, 65.0, 1.5, 5.6, 'g'), (655, 72.6, 1.0, 1.4, 'q'), (672, 72.6, 1.0, 1.4, 'q'), (700, 73.4, 0.7, 0.7, 'q'), (735, 74.2, 0.8, 0.8, 'o'), (770, 74.0, 0.7, 0.7, 'q'), (800, 73.6, 0.35, 1.3, 'q'), (850, 73.0, 1.2, 1.3, 'q'), (875, 73.0, 1.2, 1.3, 'q'), (905, 74.2, 0.7, 0.7, 'o'), (930, 74.3, 0.35, 1.2, 'q'), (965, 74.6, 0.8, 0.8, 'q'),
                             (1180, 80.4, 0.8, 0.8, 'o'), (1260, 78.6, 0.35, 1.2, 'q'), (1330, 81.5, 0.7, 0.7, 'o'), (1420, 79.6, 0.6, 0.6, 'q')):
        c, nn = W(a, 0.03), out(a); d = (-nn[1], nn[0]); P = lambda s, o=0.0: (c[0] + d[0] * s + nn[0] * o, c[1] + d[1] * s + nn[1] * o)
        if kind == 'o': [k.face('glass', [(*P(0), y), (*P(w / 2 * math.cos(i * math.pi / 6)), y + w / 2 * math.sin(i * math.pi / 6)), (*P(w / 2 * math.cos((i + 1) * math.pi / 6)), y + w / 2 * math.sin((i + 1) * math.pi / 6))], GLASS, (*nn, 0)) for i in range(12)]; k.tube('paint', [(*P(w / 2 * math.cos(i * math.pi / 6), 0.02), y + w / 2 * math.sin(i * math.pi / 6)) for i in range(13)], 0.05, FRAME, 4)
        else:
            k.face('glass', [(*P(-w / 2), y), (*P(w / 2), y), (*P(w / 2), y + h), (*P(-w / 2), y + h)], GLASS, (*nn, 0)); E = [(-w / 2, y), (w / 2, y), (w / 2, y + h), (-w / 2, y + h)]
            for p, q in zip(E, E[1:] + E[:1]): k.bar('paint', (*P(p[0], 0.02), p[1]), (*P(q[0], 0.02), q[1]), 0.07, 0.07, FRAME)
            for j in range(1, round(h / 1.4) if h > 3 else 1): k.bar('paint', (*P(-w / 2, 0.02), y + 1.4 * j), (*P(w / 2, 0.02), y + 1.4 * j), 0.07, 0.07, FRAME)
    # (the thin rail the window cleaners' chair runs on goes up all the way under the top)
    X = [256 + 9 * i for i in range(41)]; k.tube('paint', [(*W(a, 0.5), T(a) - 0.8) for a in X], 0.05, 0xc9ccd0, 4)
    for a in X[::2]: k.bar('paint', (*W(a, 0.0), T(a) - 0.95), (*W(a, 0.5), T(a) - 0.8), 0.05, 0.05, 0xc9ccd0)
    X = [616 + 12 * i for i in range(30)]; k.tube('paint', [(*W(a, 0.3), T(a) - 0.6) for a in X], 0.04, 0xc9ccd0, 4)
    k.tube('metal', [(0.45, 0.85, 86.0), (0.45, 0.85, 88.4), (0.2, 0.95, 89.4), (0.3, 0.9, 90.3), (0.36, 0.88, 91.5)], 0.07, 0xdfe2e5, 6)      # (the mast on its last end)
    for a in (300, 420, 540): p = W(a, -0.17); k.lathe('lamp', *p, [(0.1, T(a)), (0.13, T(a) + 0.2), (0.0, T(a) + 0.3)], 0xff8f86, 6, cap=False)


# ---------------------------------------------------------------- the flat side from the tip to the drum: three bays of grey-blue glass, the slot with its landings
def flank():
    A, B = W(254), W(612); L = math.dist(A, B); d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L); n = (d[1], -d[0]); n = n if n[0] < 0 else (-n[0], -n[1]); P = lambda s, o=0.0: (A[0] + d[0] * s + n[0] * o, A[1] + d[1] * s + n[1] * o); y0, y1 = 4.35, 62.5; G = L - 2.6; bay = (G - 0.5) / 3
    flat(k, 'plaster', P(0), P(0.35), y0, y1, WALL, n); flat(k, 'plaster', P(G - 0.15), P(G), y0, y1, WALL, n)
    for i in range(20):
        a = y0 if i == 0 else Y0 + PITCH * (i - 1); b = Y0 + PITCH * i
        for j in range(3):
            s0, s1 = 0.35 + bay * j, 0.35 + bay * (j + 1); r = D.random(); lit = r > 0.955; c = 0xf0c98a if lit else mixed_(0x6f8fa3, 0x8fb0b8, D.random()) if r > 0.3 else 0x587083
            k.face('glass', [(*P(s0), a + 0.02), (*P(s1), a + 0.02), (*P(s1), a + 0.78), (*P(s0), a + 0.78)], 0x46586a, (*n, 0)); k.face('lamp' if lit else 'glass', [(*P(s0), a + 0.78), (*P(s1), a + 0.78), (*P(s1), b + 0.02), (*P(s0), b + 0.02)], c, (*n, 0), lit)
        for y, h in ((a, 0.16), (a + 0.8, 0.07)): k.bar('paint', (*P(0.3, 0.02), y), (*P(G - 0.12, 0.02), y), 0.08, h, 0xaeb6bd)
        # (the slot: a landing a storey, its rail, the salmon wall behind)
        k.face('concrete', [(*P(G), b), (*P(L + 0.4), b), (*P(L + 0.4, -2.0), b), (*P(G, -2.0), b)], CONC, (0, 0, 1)); k.face('concrete', [(*P(G), b - 0.22), (*P(L + 0.4), b - 0.22), (*P(L + 0.4, -2.0), b - 0.22), (*P(G, -2.0), b - 0.22)], dim(CONC, 0.8), (0, 0, -1)); flat(k, 'concrete', P(G), P(L + 0.4), b - 0.22, b, CONC, n)
        K = f if i < 6 else k
        for y in (0.55, 1.05): K.bar('paint', (*P(G, -0.05), b + y), (*P(L + 0.2, -0.05), b + y), 0.04, 0.04, RAIL)
    for j in range(4): s = 0.35 + bay * j; k.bar('paint', (*P(s, 0.03), y0), (*P(s, 0.03), y1), 0.11, 0.1, 0xb9c0c6)
    for j in range(3): s = 0.35 + bay * (j + 0.5); k.bar('paint', (*P(s, 0.02), y0), (*P(s, 0.02), y1), 0.05, 0.06, 0xaeb6bd)
    flat(k, 'plaster', P(G, -2.0), P(L + 3.5, -2.0), y0, y1, 0xc98e84, n); k.face('plaster', [(*P(G), y0), (*P(G, -2.0), y0), (*P(G, -2.0), y1), (*P(G), y1)], 0xc98e84, (d[0], d[1], 0)); k.face('concrete', [(*P(0), y1), (*P(L), y1), (*P(L, -0.4), y1), (*P(0, -0.4), y1)], CONC, (0, 0, 1)); flat(k, 'concrete', P(0), P(L), y1 - 0.12, y1 + 0.5, WALL, n)
    # (its lowest storey, a concrete foot beside the car park)
    flat(k, 'concrete', P(0), P(L), -0.6, y0, CONC, n)


mixed_ = parts.mixed


# ---------------------------------------------------------------- the foot: columns under the body's edge, two storeys of glass to the street, red walls behind the open side
def foot():
    X = [262 + 10 * i for i in range(21)]; k.lathe('concrete', 0, 0, [(9.0, 6.95), (0.01, 6.95)], dim(CONC, 0.8), 30, cap=False)
    for a in range(254, 612, 7):                                                           # (the underside of the body)
        b = min(a + 7, 612); k.face('concrete', [(*W(a), Y0), (*W(b), Y0), (*W(b, -4.5), Y0), (*W(a, -4.5), Y0)], dim(CONC, 0.86), (0, 0, -1))
    for a in range(266, 612, 14): p = W(a, -0.55); g = M.ground(p[0] + O[0], p[1] + O[1]); k.lathe('concrete', *p, [(0.36, g - 0.3), (0.36, Y0)], CONC, 14, cap=False); 456 < a and S.post(p[0] + O[0], p[1] + O[1], 0.4, Y0)
    for a, b in zip(X, X[1:]):                                                             # (the street's side: glass from the pavement up, a band of coloured panels between its storeys)
        for i in range(2):
            u, v = a + 5 * i, a + 5 * (i + 1); c = (0x9fb3c4, 0xc9b46a, 0xb7c6d2, 0xb5a45e)[(a // 10) % 4]; o = -1.0
            strip(k, 'glass', u, v, 0.25, 3.3, 0x61788a if (a // 10 + i) % 3 else 0x7b929f, o); strip(k, 'paint', u, v, 3.3, 4.15, c, o); strip(k, 'glass', u, v, 4.15, Y0, 0x6f8798, o); strip(k, 'concrete', u, v, -0.6, 0.25, CONC, o)
        for q in (a, a + 5): [k.bar('paint', (*W(q, -0.96), 0.2), (*W(q, -0.96), Y0), 0.09, 0.09, 0xd5dade)]
        for y in (0.25, 3.3, 4.15, 5.6): k.bar('paint', (*W(a, -0.95), y), (*W(b, -0.95), y), 0.07, 0.09, 0xd5dade)
    for a in (300, 340, 400, 440):                                                         # (glass doors, warm light in some of the shops)
        strip(k, 'lamp', a, a + 5, 0.4, 2.9, 0xf0cf98, -0.985); f.bar('paint', (*W(a + 2.5, -0.95), 0.25), (*W(a + 2.5, -0.95), 2.6), 0.06, 0.06, 0x8f979e); f.bar('paint', (*W(a, -0.94), 2.6), (*W(a + 5, -0.94), 2.6), 0.07, 0.08, 0x8f979e)
    for a in range(462, 612, 10):                                                          # (the open side: the deck between the columns, red walls under it, glass over it)
        b = min(612, a + 10); r = lambda q, o: W(q, o)
        strip(k, 'plaster', a, b, -0.6, 3.85, RED if (a // 10) % 5 else 0x7f8890, -3.4); strip(k, 'glass', a, b, 4.4, Y0, 0x70889a, -2.9); k.bar('paint', (*W(a, -2.87), 4.4), (*W(a, -2.87), Y0), 0.09, 0.09, 0xd5dade)
        k.face('slabs', [(*r(a, 1.0), 4.4), (*r(b, 1.0), 4.4), (*r(b, -3.0), 4.4), (*r(a, -3.0), 4.4)], 0xc5beb9, (0, 0, 1)); k.face('concrete', [(*r(a, 1.0), 3.85), (*r(b, 1.0), 3.85), (*r(b, -3.5), 3.85), (*r(a, -3.5), 3.85)], dim(CONC, 0.88), (0, 0, -1)); strip(k, 'concrete', a, b, 3.85, 5.42, CONC, 1.0); strip(k, 'concrete', a, b, 4.4, 5.42, CONC, 0.82, True)
        k.face('concrete', [(*r(a, 1.0), 5.42), (*r(b, 1.0), 5.42), (*r(b, 0.82), 5.42), (*r(a, 0.82), 5.42)], 0xe2ddd8, (0, 0, 1))
    p, q = W(462, -0.9), W(462, -4.0); flat(k, 'glass', p, q, 0.25, Y0, 0x61788a, out(552))
    for a in (485, 560): strip(k, 'paint', a, a + 5, 0.3, 2.4, 0x6a737b, -3.36)


# ---------------------------------------------------------------- the gangway from the deck to the stair on the south side
def gangway():
    A, B, w = (-5.4, 8.6), (-1.0, 18.3), 2.5; l = math.dist(A, B); t = S.turn(k, (A[0] + O[0], A[1] + O[1]), math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), f); q = t.small()
    t.box('concrete', 0, l, -w / 2, w / 2, 3.85, 4.4, CONC, 't'); t.face('slabs', [(0, -w / 2, 4.4), (l, -w / 2, 4.4), (l, w / 2, 4.4), (0, w / 2, 4.4)], 0xc5beb9, (0, 0, 1))
    for v, u1 in ((-w / 2 + 0.08, l - 2.0), (w / 2 - 0.08, l)): t.box('concrete', 0.4, u1, v - 0.08, v + 0.08, 4.4, 5.42, CONC, 'b'); t.box('concrete', 0.4, u1, v - 0.11, v + 0.11, 5.42, 5.48, 0xe6e1dc, '')
    t.box('concrete', l - 0.16, l, -w / 2, w / 2, 4.4, 5.42, CONC, 'b')
    for u, v in ((l - 1.0, 0.0), (l * 0.42, 0.0)): p = t.P(u, v); g = M.ground(p[0] + O[0], p[1] + O[1]); t.lathe('concrete', u, v, [(0.42, g - 0.3), (0.42, 3.85)], CONC, 16, cap=False); S.post(p[0] + O[0], p[1] + O[1], 0.45, 3.8)
    # (two flights of open concrete treads down to the pavement, white rails)
    u0 = l - 1.05; g = M.ground(O[0] + 3.5, O[1] + 16.5)
    def flight(a, b, y0, y1, u, n):
        for i in range(n): v = a + (b - a) * (i + 0.5) / n; y = y0 + (y1 - y0) * (i + 1) / n; t.box('concrete', u - 0.8, u + 0.8, v - 0.17, v + 0.17, y - 0.07, y, 0xd9d3ce, '')
        for s in (-0.8, 0.8):
            k_ = t; k_.bar('concrete', (u + s, a, y0 - 0.12), (u + s, b, y1 - 0.12), 0.1, 0.3, CONC)
            for h in (0.5, 0.8, 1.1): q.bar('paint', (u + s, a, y0 + h), (u + s, b, y1 + h), 0.04, 0.04, RAIL)
            m = round(abs(b - a) / 0.75)
            for i in range(m + 1): v = a + (b - a) * i / m; y = y0 + (y1 - y0) * i / m; q.bar('paint', (u + s, v, y), (u + s, v, y + 1.1), 0.04, 0.04, RAIL)
    v0 = -w / 2; flight(v0, v0 - 3.6, 4.4, 2.2, u0, 13); t.box('concrete', u0 - 2.7, u0 + 0.85, v0 - 5.1, v0 - 3.55, 2.0, 2.2, CONC, ''); flight(v0 - 3.6, v0, 2.2, g, u0 - 1.85, 13); q_ = t.P(u0 - 0.9, v0 - 4.3); t.lathe('concrete', u0 - 0.9, v0 - 4.3, [(0.2, g - 0.3), (0.2, 2.0)], CONC, 10, cap=False)
    c = t.P(u0 - 0.9, v0 - 2.5); S.solid(c[0] + O[0], c[1] + O[1], math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 1.8, 2.6, 5.4)
    m = t.P(l / 2 + 1.0, 0); S.free(m[0] + O[0], m[1] + O[1], math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), l / 2, 1.7)
    # (the deck's pointed end beyond the tip, over the street's bank)
    P4 = [(-5.4, -18.5), (0.5, -17.3), (1.1, -19.4), (-4.6, -21.6)]
    k.face('slabs', [(*p, 4.3) for p in P4], 0xc5beb9, (0, 0, 1))
    for a, b in zip(P4[1:], P4[2:]): n = (b[1] - a[1], -(b[0] - a[0])); flat(k, 'concrete', a, b, -0.6, 5.35, CONC, n); flat(k, 'concrete', a, b, 4.3, 5.35, CONC, (-n[0], -n[1]))


body(); crown(); flank(); foot(); gangway()
if __name__ == '__main__':
    S.house(-31, 2225.0, 3213.0, hide=True, r=30)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 20, 0.62, others=[f]); f.shade(0.7, 10, 0.55, others=[k])
    S.save(dict(main=k, fine=f))
