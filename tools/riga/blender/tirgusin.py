"""The Central Market's five halls from inside: vegetables and fruit, fish, food, dairy and the long meat hall lying across them. Each is one great room under its airship hangar's steel
arches, entered by the portal in the middle of either end, the meat hall by the door in its long side too. The portals, walls, windows and roofs are where tirgus1.py to tirgus3.py have
them; what the roof, its arches, the end windows, the pipes, the floor and the glass counters look like is from two round photographs taken in the meat hall (Mapillary, 2017); the food hall
(kitchens in containers, white boards and yellow awnings towards the canal, small trees in crates, then eight-cornered islands of counters under canopies of plywood) from Latvian
radio's fourteen photographs of its opening (January 2019). How many stalls there are and where each stands is a guess, and so are the vegetable, fish and dairy halls' own trades.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/tirgusin.py [a b c d g]"""
import subprocess

from inside import *

WHICH = [a for a in sys.argv[1:] if len(a) == 1]
if len(WHICH) != 1:
    for w in WHICH or 'abcdg': subprocess.run([sys.executable, os.path.abspath(__file__), w], check=True)
    sys.exit()
W = WHICH[0]; MEAT = W == 'g'; d2 = lambda p: (math.cos(math.radians(p)), math.sin(math.radians(p))); parts.hold(0.35); FLAT.add('lit boards')
O, DEG = {'a': ((896.86, 884.91), -29.06), 'b': ((943.26, 858.79), -30.39), 'c': ((987.83, 831.98), -33.6), 'd': ((1032.19, 799.89), -36.91), 'g': ((1090.1 + 17.5 * d2(-126.67)[0], 799.7 + 17.5 * d2(-126.67)[1]), -127.07)}[W]
F0 = {'a': 5.42, 'b': 5.6, 'c': 5.5, 'd': 5.3, 'g': 5.25}[W]; HW = 15.35 if MEAT else 18.05; I0, I1 = (1.4, 111.65) if MEAT else (1.9, 74.4); PO, PP = (1.95, 0.55) if MEAT else (2.15, 0.6); C0 = 56.6
CR, WALLC, BOARD, PALEB, IRON, FRAME, ZINC = 0xf0e6d2, 0xe9dcc6, 0xc4a585, 0xe6dccb, 0xc2b4a2, 0x8f938f, 0xc9d0d4; SKYA, SKYB = 0xf9d3b6, 0xd9cbe6; WHITE_, STEEL_ = 0xf4f3ef, 0xc3cacd
BOARD, IRON = (0xd0b190, 0xc9bba8) if MEAT else (0xdccaa9, 0xd6ccb8)
RF = [(HW, 13.0), (14.3, 13.7), (9.7, 20.0), (4.9, 21.5), (0.0, 22.0)] if MEAT else [(HW, 13.4), (16.6, 14.0), (12.7, 19.45), (6.95, 23.4), (0.0, 24.8)]
AR, AY, AS, AH = (10.1, 12.55, 12.8, 9.0) if MEAT else (12.3, 13.35, 13.6, 9.2); R = [(-u, y) for u, y in RF] + RF[-2::-1]
start('tirgus' + W, O, DEG, [(-HW, I0), (HW, I0), (HW, I1), (-HW, I1)], F0, RF[0][1], 25.0); k = kit('in')

# ---------------------------------------------------------------- the ways in
HOLES = []
for n, v in (('canal', I0), ('market', I1)): HOLES.append(((0, v), way(n if not MEAT else {'canal': 'street', 'market': 'yard'}[n], (0, v), 2 * PO, 0.62 + PP, 1.8, head=3.4, part='lit render', col=CR, seen=0.0, out=1.7)))
if MEAT: HOLES.append(((-HW, C0), way('square', (-HW, C0), 3.6, 1.3, 2.2, head=2.75, part='lit render', col=CR, seen=0.7, out=1.4)))


# ---------------------------------------------------------------- the shell
def grid(poly, a, b):
    """An outline in cells of a by b, each a convex piece of it."""
    x0, y0, x1, y1 = poly.bounds; m, n = max(1, round((x1 - x0) / a)), max(1, round((y1 - y0) / b))
    for i in range(m):
        for j in range(n):
            q = poly.intersection(box(x0 + (x1 - x0) * i / m, y0 + (y1 - y0) * j / n, x0 + (x1 - x0) * (i + 1) / m, y0 + (y1 - y0) * (j + 1) / n))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type == 'Polygon' and g.area > 0.01: yield from convexes(g)
def lay(part, q, col, N, lit=False):
    for n in range(1, len(q) - 1, 2): k.face(part, [q[0], q[n], q[n + 1]] + ([q[n + 2]] if n + 2 < len(q) else []), col, N, lit=lit)
def tube(A, B, r, col, n=8, part='lit metal'):
    """A round pipe."""
    d = [b - a for a, b in zip(A, B)]; L = math.sqrt(sum(q * q for q in d)); d = [q / L for q in d]; e = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0); x = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]); h = math.sqrt(sum(q * q for q in x)); x = [q / h for q in x]; y = (d[1] * x[2] - d[2] * x[1], d[2] * x[0] - d[0] * x[2], d[0] * x[1] - d[1] * x[0])
    P = [[x[i] * math.cos(2 * math.pi * j / n) + y[i] * math.sin(2 * math.pi * j / n) for i in range(3)] for j in range(n + 1)]; at = lambda C, p: tuple(C[i] + r * p[i] for i in range(3))
    for p, q in zip(P, P[1:]): k.face(part, [at(A, p), at(B, p), at(B, q), at(A, q)], col, tuple(p[i] + q[i] for i in range(3)))
def great(l, AR, AY, AS, AH, piers, bars, face):
    """The great arched window of an end: milky panes in thin bars between its piers. l: a line whose 0 is the window's middle; face: the wall round it."""
    arch = Polygon([(-AR, AY), *[(-AR * math.cos(math.pi * i / 20), AS + AH * math.sin(math.pi * i / 20)) for i in range(21)], (AR, AY)]); plate(k, l, face.difference(arch), 'lit render', WALLC, 3.0); reveal(k, l, list(arch.exterior.coords)[:-1], 0, -0.35, 'lit render', CR, True); top = lambda a: AS + AH * math.sqrt(max(0, 1 - (a / AR) ** 2))
    for m in grid(arch, 1.7, 1.9): q = [l.P(a, -0.33, y) for a, y in m]; c = sum(p[2] for p in q) / len(q); j = rnd.random(); lay('lamp', q, lambda a, b, y, j=j: dim(mixed(SKYA, SKYB, min(1, max(0, (y - AS) / 7))), 0.93 + 0.1 * j), l.N, lit=True)
    for p in piers:
        for s in (-1, 1): l.block(k, 'lit render', s * p - 0.32, s * p + 0.32, -0.3, 0.1, AY, top(p) + 0.05, CR, 'tb')
    for a in bars: l.block(k, 'lit paint', a - 0.035, a + 0.035, -0.3, -0.22, AY, top(a), FRAME, 'tbi')
    for j in range(1, int(AH / 1.25)): y = AS + 1.25 * j; a = AR * math.sqrt(max(0, 1 - ((y - AS) / AH) ** 2)); l.block(k, 'lit paint', -a, a, -0.3, -0.22, y - 0.03, y + 0.03, FRAME, 'azib'); l.sheet(k, 'lit paint', -a, a, y - 0.03, y + 0.03, FRAME, -0.21)
    l.block(k, 'lit render', -AR - 0.4, AR + 0.4, 0, 0.32, AY - 0.42, AY, dim(CR, 0.97), 'i'); H.lamps.extend([(*l.p(a, 1.3), AS + 3, 5.0) for a in (-8, -4, 0, 4, 8) if abs(a) < AR])

LOW = (7.6, 11.3); LW = 1.7                                                        # (the low windows along the walls)
if MEAT: VS = {-1: [17.2 + 4.05 * i for i in range(6)] + [C0 + s * (4.6 + 3.55 * i) for s in (-1, 1) for i in range(3)] + [75.7 + 4.05 * i for i in range(6)], 1: [16 + 5.4 * i for i in range(16)]}
else: VS = {s: [10.5 + 3.9 * i for i in range(15)] for s in (-1, 1)}
WINS = [(s * HW, v, LW, LOW[0] if s < 0 or not MEAT else 9.2, LOW[1], dict(rise=0, lights=2, plain=True, deep=0.4)) for s in (-1, 1) for v in VS[s]]
walls_(k, WINS, RF[0][1], 'lit render', WALLC, 2.4, base=(1.6, 'lit pavers', 0xf6f3ec), holes=HOLES)
G = Polygon(R); BARS = [a * AR / 11 for a in range(-10, 11) if a % 2]; mid = lambda v, g: (lambda l: (setattr(l, 'L', 1), l)[1])(line((0, v), (1, v), (0, g)))
for v, g in ((I0, 1), (I1, -1)): great(mid(v, g), AR, AY, AS, AH, [p * AR for p in (0.21, 0.5, 0.8)], BARS, G)

# the roof: narrow boards along the hall; the meat hall's middle bay opens to the square with a second great window under a pale vault of its own
TW, TY = 13.9, [(-13.9, 17.8), (-4.4, 20.35), (0.0, 21.4), (4.4, 20.35), (13.9, 17.8)]
CUT = Polygon([(C0 - TW, 12.0), *[(C0 + a, y) for a, y in TY], (C0 + TW, 12.0)]) if MEAT else None
def slope(y):
    """How far out the roof stands at a height."""
    for (a, ya), (b, yb) in zip(RF, RF[1:]):
        if ya <= y <= yb: return a + (b - a) * (y - ya) / (yb - ya)
    return RF[0][0] if y < RF[0][1] else 0.0
SLOT = ({-1: [23.0 + 2.6 * i for i in range(6)] + [76.5 + 2.6 * i for i in range(6)], 1: [16.0 + 5.4 * i for i in range(16)]} if MEAT else {s: [v + 1.1 * i for v in (13.0, 27.5, 44.5, 59.0) for i in range(4)] for s in (-1, 1)} if W == 'a' else {s: [v + 1.0 * i for v in (9.0, 17.0, 25.0, 33.0, 41.0, 49.0, 57.0, 65.0) for i in range(2)] for s in (-1, 1)})
for s in (-1, 1):
    for i, ((a, ya), (b, yb)) in enumerate(zip(RF, RF[1:])):
        w = math.hypot(a - b, ya - yb); at = lambda t: (s * (a + (b - a) * t / w), ya + (yb - ya) * t / w); P = Polygon([(I0, 0), (I1, 0), (I1, w), (I0, w)]); N = (-s * (yb - ya), 0, -(a - b))
        if MEAT and s < 0: P = P.difference(Polygon([(v, min(w * 1.0001, max(-1e-3, (min(yb, max(ya, y)) - ya) / (yb - ya) * w))) for v, y in CUT.segmentize(0.5).exterior.coords]).buffer(0)) if ya < TY[2][1] else P
        S_ = [box(v + 0.06, w * 0.32, v + 0.89, w * 0.85) for v in SLOT[s]] if i == 1 else []
        for z in S_: P = P.difference(z)
        for m in grid(P, 3.0, 2.8): q = [(at(t)[0], v, at(t)[1]) for v, t in m]; lay('lit boards', q, lambda u, v, y: mixed(dim(BOARD, 1.0), dim(BOARD, 1.12), min(1, max(0, (y - 13) / 10))), N)
        for z in S_:                                                                   # (its slots of milky glass, set in a hand's breadth)
            v0, t0, v1, t1 = z.bounds; n = [N[0] / w, 0, N[2] / w]; q = lambda v, t, e: (at(t)[0] - n[0] * e, v, at(t)[1] - n[2] * e); C = [(v0, t0), (v1, t0), (v1, t1), (v0, t1)]
            k.face('lamp', [q(*c, 0.16) for c in C], lambda u, v, y: mixed(SKYA, SKYB, min(1, max(0, (y - 15) / 5))), N, lit=True); [k.face('lit paint', [q(*c, 0), q(*d, 0), q(*d, 0.16), q(*c, 0.16)], CR, ((v0 + v1) / 2 - (c[0] + d[0]) / 2 and 0, (v0 + v1) / 2 - (c[0] + d[0]) / 2, 0.01 if c[0] != d[0] else 0)) for c, d in zip(C, C[1:] + C[:1]) if c[0] == d[0]]
            t = (t0 + t1) / 2; k.face('lit paint', [q(v0, t - 0.04, 0.1), q(v1, t - 0.04, 0.1), q(v1, t + 0.04, 0.1), q(v0, t + 0.04, 0.1)], FRAME, N); H.lamps.append((at(t)[0] - s * 1.2, (v0 + v1) / 2, at(t)[1] - 1.0, 0.9 if W != 'a' else 0.6))
if MEAT:
    l = Line((-HW, C0), (-HW, C0 + 1), (1, 0)); l.L = 1; great(l, 9.0, 14.35, 14.6, 5.9, (2.55, 6.0), [a for a in (-7.6, -4.3, -0.85, 0.85, 4.3, 7.6)], Polygon([(-TW, RF[0][1]), *TY, (TW, RF[0][1])]))
    for (a, ya), (b, yb) in zip(TY, TY[1:]):
        n = max(1, round(abs(b - a) / 2.4))
        for i in range(n):
            q = [(a + (b - a) * (i + e) / n, ya + (yb - ya) * (i + e) / n) for e in (0, 1)]; m = 3
            for j in range(m): X_ = lambda y, j: -HW + (HW - slope(y)) * j / m; k.face('lit boards', [(X_(q[0][1], j), C0 + q[0][0], q[0][1]), (X_(q[1][1], j), C0 + q[1][0], q[1][1]), (X_(q[1][1], j + 1), C0 + q[1][0], q[1][1]), (X_(q[0][1], j + 1), C0 + q[0][0], q[0][1])], PALEB, (0, -(a + b) / 2 * 0.3, -9))
    for g in (-1, 1): k.face('lit render', [(-HW, C0 + g * TW, 13.0), (-14.3, C0 + g * TW, 13.7), (-slope(17.8), C0 + g * TW, 17.8), (-HW, C0 + g * TW, 17.8)], CR, (0, -g, 0))
    for (a, ya), (b, yb) in zip(TY, TY[1:]): k.bar('lit metal', (-slope(ya) + 0.05, C0 + a, ya - 0.1), (-slope(yb) + 0.05, C0 + b, yb - 0.1), 0.3, 0.2, IRON)

# its thin arches of riveted steel, two chords and the lattice between them; three beams along the ridge, purlins at every bend, wires across a few bays
M = 9 if not MEAT else 15; AV = [I0 + 2.6 + (I1 - I0 - 5.2) * n / (M - 1) for n in range(M)]; open_ = lambda v, u, y: MEAT and u < 0 and abs(v - C0) < TW - 0.3 and y < CUT.intersection(box(v - 0.01, 0, v + 0.01, 30)).bounds[3]
for v in AV:
    A = [(a, y - 0.1) for a, y in R[1:-1]]; B = [(a * 0.95, y - 0.95) for a, y in A]; B[0], B[-1] = (-HW + 1.35, RF[0][1] - 0.5), (HW - 1.35, RF[0][1] - 0.5)
    for c, w in ((A, 0.13), (B, 0.11)): [k.bar('lit metal', (p[0], v, p[1]), (q[0], v, q[1]), 0.16, w, IRON, 'az') for p, q in zip(c, c[1:]) if not open_(v, min(p[0], q[0]), (p[1] + q[1]) / 2)]
    for p, q, a, b in zip(A, A[1:], B, B[1:]):
        if open_(v, min(p[0], q[0]), (p[1] + q[1]) / 2): continue
        m = max(3, round(math.dist(p, q) / 1.0)); x = lambda c, d, f: (c[0] + (d[0] - c[0]) * f, c[1] + (d[1] - c[1]) * f)
        for j in range(m):
            for c, d in ((x(a, b, j / m), x(p, q, (j + 0.5) / m)), (x(p, q, (j + 0.5) / m), x(a, b, (j + 1) / m))):
                e = math.dist(c, d); n = ((c[1] - d[1]) / e * 0.028, (d[0] - c[0]) / e * 0.028)
                for g in (-1, 1): k.face('lit metal', [(c[0] - n[0], v + g * 0.02, c[1] - n[1]), (d[0] - n[0], v + g * 0.02, d[1] - n[1]), (d[0] + n[0], v + g * 0.02, d[1] + n[1]), (c[0] + n[0], v + g * 0.02, c[1] + n[1])], dim(IRON, 0.95), (0, g, 0))
    for s in (-1, 1):
        if open_(v, s * HW, 13.5): continue
        k.box('lit paint', s * (HW - 0.2) - 0.1, s * (HW - 0.2) + 0.1, v - 0.1, v + 0.1, F0, RF[0][1] + 0.7, dim(IRON, 1.12), 'bt'); k.bar('lit metal', (s * (HW - 0.25), v, RF[0][1] - 2.0), (s * (HW - 1.35), v, RF[0][1] - 0.5), 0.1, 0.1, IRON, 'az')
PUR = [(s * (a + (b - a) * f), ya + (yb - ya) * f - 0.16) for s in (-1, 1) for (a, ya), (b, yb) in zip(RF[1:], RF[2:]) for f in ((0.02, 0.5) if ya < 21 else (0.02, 0.5))]
for u, y in PUR:
    for v0, v1 in zip(AV, AV[1:]): not open_((v0 + v1) / 2, u, y) and k.bar('lit metal', (u, v0, y), (u, v1, y), 0.09, 0.14, dim(IRON, 0.96), 'az')
for u in (-0.55, 0.0, 0.55): k.bar('lit metal', (u, AV[0], RF[-1][1] - 0.75 - 0.12 * (u == 0)), (u, AV[-1], RF[-1][1] - 0.75 - 0.12 * (u == 0)), 0.08, 0.12, IRON, 'az')
for i in range(int((AV[-1] - AV[0]) / 1.5)): v = AV[0] + 1.5 * i; s = (-1) ** i; k.bar('lit metal', (-0.55 * s, v, RF[-1][1] - 0.76), (0.55 * s, v + 1.5, RF[-1][1] - 0.76), 0.05, 0.05, IRON, 'az')
for i in (0, M // 2 - 1, M - 2):
    for s in (-1, 1):
        for (a, ya), (b, yb) in zip(RF[1:], RF[2:]):
            for v0, v1 in ((AV[i], AV[i + 1]), (AV[i + 1], AV[i])): not open_((v0 + v1) / 2, s * a, (ya + yb) / 2) and k.bar('lit metal', (s * a, v0, ya - 0.25), (s * b, v1, yb - 0.25), 0.03, 0.03, dim(IRON, 0.85), 'az')
for s in (-1, 1):                                                                   # (the air's round pipe along each wall, its nozzles)
    u, y = s * (HW - 0.75), 12.15; E = [(I0 + 1.5, C0 - TW), (C0 + TW, I1 - 1.5)] if MEAT and s < 0 else [(I0 + 1.5, I1 - 1.5)]
    if MEAT and s < 0: E = [(I0 + 1.5, I1 - 1.5)]
    for v0, v1 in E:
        n = round((v1 - v0) / 4)
        for i in range(n): a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; tube((u, a, y), (u, b, y), 0.36, dim(ZINC, 0.96 + 0.06 * (i % 2)))
        for i in range(1, n, 2):
            v = v0 + (v1 - v0) * i / n; d = (-s * 0.86, 0, -0.5); A_, B_ = (u - s * 0.25, v, y - 0.15), (u - s * 0.85, v, y - 0.5); tube(A_, B_, 0.17, ZINC, 6)
            for r0, r1, c in ((0.0, 0.1, 0x7d8488), (0.1, 0.26, WHITE_), (0.26, 0.3, 0x9aa1a5), (0.3, 0.42, WHITE_)): [k.face('lit paint', [tuple(B_[i_] + d[i_] * 0.03 + r_ * (math.cos(t) * (0, 1, 0)[i_] + math.sin(t) * (s * 0.5, 0, -0.86)[i_] * -1) for i_ in range(3)) for r_, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))], c, d) for t0, t1 in [(2 * math.pi * z / 10, 2 * math.pi * (z + 1) / 10) for z in range(10)]]

# the lamps under the roof: white stars of eight arms
for i in range(M - 1):
    v = (AV[i] + AV[i + 1]) / 2
    for u in ((-HW * 0.42, HW * 0.42) if i % 2 == 0 else (0,)):
        y = 14.6 if u else 15.4; k.bar('lit metal', (u, v, y), (u, v, 21.0 if u else RF[-1][1] - 0.7), 0.04, 0.04, FRAME, 'az'); k.lathe('lit paint', u, v, [(0.02, y - 0.16), (0.24, y - 0.1), (0.24, y + 0.1), (0.04, y + 0.25)], WHITE_, 8, cap=False)
        for j in range(8): c, s = math.cos(j * math.pi / 4 + 0.39), math.sin(j * math.pi / 4 + 0.39); k.bar('lit paint', (u + 0.2 * c, v + 0.2 * s, y), (u + 1.25 * c, v + 1.25 * s, y + 0.06), 0.13, 0.08, WHITE_); a, b = (u + 0.3 * c, v + 0.3 * s), (u + 1.22 * c, v + 1.22 * s); k.face('lamp', [(a[0] - s * 0.05, a[1] + c * 0.05, y - 0.045), (b[0] - s * 0.05, b[1] + c * 0.05, y + 0.01), (b[0] + s * 0.05, b[1] - c * 0.05, y + 0.01), (a[0] + s * 0.05, a[1] - c * 0.05, y - 0.045)], 0xfff6e6, (0, 0, -1), lit=True)
        H.lamps += [(u, v, y - 0.7, 15.0), (u, v, y + 2.6, 5.0)]

# ---------------------------------------------------------------- where the stalls stand; the floor of poured stone round them, a pale star where the ways cross
X = [(2.8, 5.5), (8.9, 11.4), (14.1, 15.25)] if MEAT else [(2.8, 5.85), (9.3, 12.3), (15.3, 17.95)]; Y = [(9.0, 24.0), (29.5, 51.0), (62.2, 84.0), (89.5, 104.0)] if MEAT else [(8.6, 24.4), (30.6, 45.9), (52.1, 67.8)]
hall([(-HW, I0), (HW, I0), (HW, I1), (-HW, I1)], None, ceil=None)
STARS = [(0.0, C0)] if MEAT else [(0.0, (Y[i][1] + Y[i + 1][0]) / 2) for i in range(2)]; star8 = lambda u, v, r: Polygon([(u + (r if i % 2 == 0 else r * 0.62) * math.cos(i * math.pi / 8), v + (r if i % 2 == 0 else r * 0.62) * math.sin(i * math.pi / 8)) for i in range(16)])
FL = box(-HW, I0, HW, I1); SP = [star8(u, v, 2.35) for u, v in STARS]; BAND = [box(-2.55, I0, -2.3, I1), box(2.3, I0, 2.55, I1)]
stands = unary_union([box(min(s * a, s * b) + 0.2, v0 + 0.2, max(s * a, s * b) - 0.2, v1 - 0.2) for s in (-1, 1) for i, (a, b) in enumerate(X) for v0, v1 in Y if not (W == 'c' and (i == 0 or v0 > 50))] + ([box(s * 6 - 2.6, 53.8, s * 6 + 2.6, 66.1) for s in (-1, 1)] + [box(s * 4.32 - 1.3, 31.4, s * 4.32 + 1.3, 40.1) for s in (-1, 1)] if W == 'c' else []))
FL = FL.difference(stands); artfloor(k, FL.difference(unary_union(SP + BAND)), F0, 'terrazzo', 2.4 if W != 'c' else 3.2, 0xf2ebe0 if W != 'c' else 0x8f8682)
for p in SP: artfloor(k, p, F0, 'terrazzo', 2.4, 0xffffff if W != 'c' else 0xb9afa6, lift=1.75)
artfloor(k, unary_union(BAND).difference(unary_union(SP)), F0, 'terrazzo', 2.4, 0xb9a698 if W != 'c' else 0x857c78)

# ---------------------------------------------------------------- the stalls
CASE = {'a': None, 'b': 'casefish', 'c': 'casedeli', 'd': 'casecheese', 'g': 'casemeat'}[W]
FRONT = {'a': (0x8fae7c, 0xb7c48c, 0xe0c27c, 0xd9a07c), 'b': (0x7fa9bd, 0xe9eef0, 0x6f93b4), 'c': (0x6f8f86, 0xc98a6a, 0x8a7fa6, 0xd2a85c, 0xa9606a), 'd': (0xf0e6cc, 0xa9c4dc, 0xe6cf94), 'g': (0xb8403c, 0xb8403c, 0xc4584a, 0xd98a4c)}[W]
WORDS = {'a': ('DĀRZEŅI', 'AUGĻI', 'OGAS', 'ZIEDI', 'SĒNES', 'RIEKSTI', 'MEDUS'), 'b': ('ZIVIS', 'LASIS', 'SILĶE', 'KŪPINĀTAS ZIVIS', 'KARPAS', 'NĒĢI'), 'c': ('KAFIJA', 'PELMEŅI', 'ZUPAS', 'PICA', 'DESERTI', 'ALUS', 'MAIZE', 'TĒJA'), 'd': ('SIERS', 'PIENS', 'BIEZPIENS', 'SVIESTS', 'KRĒJUMS', 'JĀŅU SIERS', 'OLAS'), 'g': ('GAĻA', 'DESAS', 'VISTAS', 'SPEĶIS', 'ŠĶIŅĶI', 'TEĻA GAĻA', 'KŪPINĀJUMI')}[W]
LIGHT = 0xfff1ea if MEAT else 0xfff4e2; NW = [0]


def word():
    NW[0] += 1; return WORDS[(NW[0] * 3) % len(WORDS)]
def end_cards(l, s0, s1, y, n=2):
    for i in range(n): s = s0 + (s1 - s0) * (i + 0.5) / n; l.sheet(k, 'lit paint', s - 0.13, s + 0.13, y, y + 0.17, 0xffffff, 0.012); l.sheet(k, 'lit paint', s - 0.09, s + 0.07, y + 0.09, y + 0.12, 0x5a606a, 0.016); l.sheet(k, 'lit paint', s - 0.09, s + 0.02, y + 0.03, y + 0.065, 0xb8403c, 0.016)


def case(l, s0, s1, col, name, back=True, mit=0.0):
    """A stretch of glass counter on the line l (its customers' side): a dark kick, a coloured front between bands of white and steel, the trays aslant under leaning glass, a shelf over them with its lamp.
    mit: how much shorter it is at the back, at either end (where it goes round a corner)."""
    f = F0; L = s1 - s0; n = max(1, round(L / 3.0)); S_ = lambda i: s0 + L * i / n
    for i in range(n):
        a, b = S_(i), S_(i + 1); l.sheet(k, 'lit metal', a, b, f, f + 0.13, 0x54585c, -0.08); l.sheet(k, 'lit pavers' if W == 'b' else 'lit paint', a, b, f + 0.13, f + 0.6, col, 0.0); l.sheet(k, 'lit metal', a, b, f + 0.6, f + 0.66, STEEL_, 0.02); l.sheet(k, 'lit paint', a, b, f + 0.66, f + 0.82, WHITE_, 0.02); k.face('lit paint', [l.P(a, 0.02, f + 0.82), l.P(b, 0.02, f + 0.82), l.P(b, -0.05, f + 0.83), l.P(a, -0.05, f + 0.83)], WHITE_, (0, 0, 1))
        k.face('lit metal', [l.P(a, -0.08, f + 0.13), l.P(b, -0.08, f + 0.13), l.P(b, 0.0, f + 0.13), l.P(a, 0.0, f + 0.13)], 0x3f4346, (0, 0, -1)); g = kit('in')
        g.face('clear', [l.P(a, -0.02, f + 0.83), l.P(b, -0.02, f + 0.83), l.P(b, -0.16, f + 1.2), l.P(a, -0.16, f + 1.2)], 0xc4d6d8, (*[q * 1.0 for q in l.n], 0.35)); l.block(k, 'lit metal', a, b, -0.62, -0.15, f + 1.2, f + 1.235, STEEL_, 'iaz'); l.block(k, 'lamp', a + 0.05, b - 0.05, -0.3, -0.22, f + 1.165, f + 1.2, LIGHT, 'taz', lit=True); l.block(k, 'lit metal', a - 0.02, a + 0.02, -0.62, -0.56, f + 1.0, f + 1.2, STEEL_, 'tb')
        H.lamps.append((*l.p((a + b) / 2, -0.35), f + 1.12, 0.8 * (b - a) / 3)); end_cards(l, a, b, f + 1.24, 2) if (i + round(s0)) % 2 else None
    A, B = [l.P(s0, -0.06, f + 0.8), l.P(s1, -0.06, f + 0.8)], [l.P(s0 + mit, -0.84, f + 1.02), l.P(s1 - mit, -0.84, f + 1.02)]
    if not l.r: A.reverse(); B.reverse()
    artstrip(k, name, A, B, (l.n[0] * 0.3, l.n[1] * 0.3, 1), width=2.1, lift=1.55, step=2.1)
    for s, N in ((s0, l.W), (s1, l.E)) if not mit else (): k.face('lit paint', [l.P(s, 0.02, f), l.P(s, -0.88, f), l.P(s, -0.88, f + 1.05), l.P(s, 0.02, f + 0.83)], WHITE_, N); k.face('clear', [l.P(s, -0.02, f + 0.83), l.P(s, -0.6, f + 1.0), l.P(s, -0.6, f + 1.2), l.P(s, -0.16, f + 1.2)], 0xc4d6d8, N)
    if back: l.block(k, 'lit paint', s0 + mit, s1 - mit, -0.9, -0.86, f, f + 1.04, 0xdedcd6, 'oazb')


def wall_of(l, s0, s1, o, h=2.25):
    """What stands behind the seller: a white partition hung with what the trade hangs up or shelves."""
    f = F0; name = {'g': 'back', 'd': 'jars', 'c': 'jars', 'a': 'jars', 'b': None}[W]; l.block(k, 'lit paint', s0, s1, o - 0.05, o + 0.05, f, f + h, WHITE_, 'b')
    for g in (-1, 1):
        a, b = (s0, s1) if (l.r) == (g > 0) else (s1, s0); N = l.N if g > 0 else l.I; Q = [l.P(q, o + g * 0.065, f + 1.0) for q in (a, b)], [l.P(q, o + g * 0.065, f + h - 0.03) for q in (a, b)]
        if name: artstrip(k, name, *Q, N, lift=1.5, step=2.2)
        else: l.sheet(k, 'lit pavers', s0 + 0.02, s1 - 0.02, f + 0.9, f + h - 0.05, 0xdce8ee, o + 0.06) if g > 0 else k.face('lit pavers', [l.P(s0, o - 0.06, f + 0.9), l.P(s1, o - 0.06, f + 0.9), l.P(s1, o - 0.06, f + h - 0.05), l.P(s0, o - 0.06, f + h - 0.05)], 0xdce8ee, l.I)
def frame(u0, u1, v0, v1, n, signs=(-1, 1)):
    """The white frame over an island: posts and rails of steel tube, lamps in long tubes under the rails, small boards with the trade's name."""
    f = F0; y = f + 2.85; L = v1 - v0; m = max(1, round(L / 5.0)); w = u1 - u0
    for i in range(m + 1):
        v = v0 + 0.06 + (L - 0.12) * i / m
        for u in (u0 + 0.06, u1 - 0.06): k.box('lit paint', u - 0.035, u + 0.035, v - 0.035, v + 0.035, f + 0.8, y, WHITE_, 'bt')
        k.bar('lit paint', (u0, v, y), (u1, v, y), 0.06, 0.06, WHITE_, 'az')
    for u, g in ((u0 + 0.06, 1), (u1 - 0.06, -1)):
        k.bar('lit paint', (u, v0, y), (u, v1, y), 0.07, 0.07, WHITE_, 'az')
        for i in range(m):
            a, b = v0 + 0.4 + (L - 0.8) * i / m + 0.25, v0 + 0.4 + (L - 0.8) * (i + 1) / m - 0.25; e = u + g * 0.3; k.box('lit paint', e - 0.06, e + 0.06, a, b, y - 0.1, y - 0.04, WHITE_, ''); k.box('lamp', e - 0.035, e + 0.035, a + 0.04, b - 0.04, y - 0.15, y - 0.1, LIGHT, 't', lit=True); H.lamps.append((e, (a + b) / 2, y - 0.45, 1.5 * min(1.0, (b - a) / 4)))
    for u, g in ((u0, -1), (u1, 1)):
        if g in signs:
            for i in range(m):
                if (i + n) % 2: continue
                t = word(); v = v0 + L * (i + 0.5) / m; w_ = width(t, 0.3) / 2 + 0.25; c = dim(FRONT[(n + i) % len(FRONT)], 0.95); l = line((u, v - w_), (u, v + w_), (g, 0)); l.block(k, 'lit paint', 0, 2 * w_, -0.02, 0.05, y - 0.06, y + 0.46, c if sum(rgb_(c)) < 560 else 0x5f7f94, ''); letters(k, l, w_, y + 0.06, t, 0.3, 0xfdfaf2, 0.056, 'lit paint')
rgb_ = lambda c: (c >> 16 & 255, c >> 8 & 255, c & 255)


def crates(l, s0, s1, n):
    """A greengrocer's stand: three steps of crates that rise to the back, each heaped with one thing, a card stuck in it."""
    f = F0; L = s1 - s0; m = max(1, round(L / 1.05)); T = ((-0.0, 0.62), (-0.42, 0.82), (-0.84, 1.04)); l.sheet(k, 'lit boards', s0, s1, f, f + 0.55, dim(FRONT[n % 4], 1.05), -0.03); KIND = ('apples', 'tomatoes', 'greens', 'oranges', 'roots', 'berries', 'apples', 'greens', 'nuts')
    for i in range(m):
        a, b = s0 + L * i / m + 0.02, s0 + L * (i + 1) / m - 0.02
        for j, (o, h) in enumerate(T):
            y = f + h; o1 = o - 0.41; W_ = 0xc9a274 if (i * 3 + j + n) % 4 else 0x6f9a6a; l.sheet(k, 'lit wood', a, b, y - 0.18, y + 0.05, W_, o); name = KIND[(i // 2 * 5 + j * 4 + n * 2) % len(KIND)]; c = l.P((a + b) / 2, (o + o1) / 2, y + 0.17 + 0.05 * rnd.random()); part, (x0, y0, x1, y1, _) = cell_(name); q0 = rnd.random() * 0.25
            E = [(a, o - 0.02, y), (b, o - 0.02, y), (b, o1, y + 0.05), (a, o1, y + 0.05)]; V = [(q0, 0.1), (q0 + 0.75, 0.1), (q0 + 0.75, 0.45), (q0, 0.45)]
            for e in range(4):
                z = (e + 1) % 4; F = [l.P(*E[e]), l.P(*E[z]), c]; uv = [(x0 + (x1 - x0) * p, y0 + (y1 - y0) * q) for p, q in (V[e], V[z], (q0 + 0.375, 0.28))]; w = len(k.f); mu = [sum(p[t] for p in F) / 3 for t in range(3)]; M_ = l.P((a + b) / 2, (o + o1) / 2, y - 0.4); k.face(part, F, 0xffffff, tuple(p - q for p, q in zip(mu, M_)), uv=uv)
                for g in k.f[w:]: g.c = [tuple(t * 1.5 for t in c_) for c_ in g.c]
            if (i + j) % 3 != 2: s = (a + b) / 2 + 0.1; k.face('lit paint', [l.P(s - 0.08, o - 0.12, y + 0.17), l.P(s + 0.08, o - 0.12, y + 0.17), l.P(s + 0.08, o - 0.16, y + 0.31), l.P(s - 0.08, o - 0.16, y + 0.31)], 0xffffff if (i + n) % 3 else 0xfff0a0, l.N); k.face('lit paint', [l.P(s - 0.05, o - 0.115, y + 0.2), l.P(s + 0.02, o - 0.115, y + 0.2), l.P(s + 0.02, o - 0.13, y + 0.24), l.P(s - 0.05, o - 0.13, y + 0.24)], 0xb8403c, l.N)
    for s, N in ((s0, l.W), (s1, l.E)): k.face('lit boards', [l.P(s, -0.03, f), l.P(s, -1.26, f), l.P(s, -1.26, f + 1.08), l.P(s, -0.03, f + 0.62)], 0xb98f62, N)
def flowers(l, s0, s1, n):
    """Buckets of cut flowers on two steps."""
    f = F0; L = s1 - s0; m = max(1, round(L / 0.5))
    for o, h, r in ((-0.25, 0.0, 0.17), (-0.72, 0.38, 0.17)):
        l.block(k, 'lit boards', s0, s1, o - 0.24, o + 0.24, f, f + h, 0xb98f62, 'b') if h else None
        for i in range(m):
            q = l.p(s0 + L * (i + 0.5) / m, o); y = f + h; k.lathe('lit metal', *q, [(r * 0.8, y), (r, y + 0.32)], (0x8fa3a8, 0x6f9a8a)[i % 2], 7, cap=False); k.lathe('lit render', *q, [(r * 0.9, y + 0.3), (r * 1.5, y + 0.56)], 0x5f8a55, 6, cap=False)
            part, (x0, y0, x1, y1, _) = cell_('blooms'); d = r * 1.6; z = y + 0.56; e = 0.5 * (h > 0) + 0.12 * (i % 4); R_ = [(q[0] + d * math.cos(t * math.pi / 3), q[1] + d * math.sin(t * math.pi / 3), z) for t in range(6)]; w = len(k.f); U = lambda x, v_: (x0 + (x1 - x0) * min(1, e * 0.7 + 0.18 + x * 0.18), y0 + (y1 - y0) * (0.5 + v_ * 0.4))
            for t in range(6): k.face(part, [R_[t], R_[(t + 1) % 6], (*q, z + 0.17)], 0xffffff, (math.cos((t + 0.5) * math.pi / 3), math.sin((t + 0.5) * math.pi / 3), 1.4), uv=[U(math.cos(t * math.pi / 3), math.sin(t * math.pi / 3)), U(math.cos((t + 1) * math.pi / 3), math.sin((t + 1) * math.pi / 3)), U(0, 0)])
            for g in k.f[w:]: g.c = [tuple(t * 1.5 for t in c_) for c_ in g.c]
def tanks(l, s0, s1):
    """Glass tanks with live fish on a tiled foot."""
    f = F0; L = s1 - s0; m = max(1, round(L / 2.0)); l.block(k, 'lit pavers', s0, s1, -0.8, 0.0, f, f + 0.6, 0x9fc0cc, 'ib'); l.block(k, 'lit metal', s0, s1, -0.82, 0.03, f + 0.6, f + 0.66, STEEL_, 'ib')
    for i in range(m):
        a, b = s0 + L * i / m, s0 + L * (i + 1) / m; Q = [(a + 0.05, b - 0.05)[::1 if l.r else -1]][0]; artface(k, 'aquarium', [l.P(Q[0], -0.03, f + 0.68), l.P(Q[1], -0.03, f + 0.68), l.P(Q[1], -0.03, f + 1.55), l.P(Q[0], -0.03, f + 1.55)], l.N, lift=1.7, n=(2, 1)); l.block(k, 'lit metal', a - 0.03, a + 0.03, -0.8, 0.02, f + 0.66, f + 1.6, STEEL_, 'tb')
        l.block(k, 'lamp', a + 0.1, b - 0.1, -0.5, -0.3, f + 1.6, f + 1.63, 0xdff2f6, 'b', lit=True); H.lamps.append((*l.p((a + b) / 2, 0.35), f + 1.5, 0.5))
    l.block(k, 'lit metal', s0, s1, -0.8, 0.02, f + 1.55, f + 1.6, STEEL_, 'i'); l.block(k, 'lit pavers', s0, s1, -0.8, -0.78, f + 0.66, f + 1.55, 0xdce8ee, 'aztbo')
    for s, N in ((s0, l.W), (s1, l.E)): k.face('lit paint', [l.P(s, 0, f + 0.66), l.P(s, -0.8, f + 0.66), l.P(s, -0.8, f + 1.55), l.P(s, 0, f + 1.55)], 0x6fa6b8, N)


def island(u0, u1, v0, v1, n, faces=(-1, 1)):
    """A row of stalls with a way to walk along either side of it, or (faces one) with its back to the hall's wall."""
    f = F0; L = v1 - v0; um = (u0 + u1) / 2; w = u1 - u0; q = max(2, round(L / 7.5))                 # (that many traders one after another)
    tiles(k, 'lit pavers', box(u0 + 0.05, v0 + 0.05, u1 - 0.05, v1 - 0.05), f + 0.01, 1.5, 0xb9b0a6, 1)
    for g in faces:
        l = line((u0 if g < 0 else u1, v0), (u0 if g < 0 else u1, v1), (g, 0))
        for i in range(q):
            a, b = L * i / q + (0.0 if i == 0 else 0.03), L * (i + 1) / q - (0.0 if i == q - 1 else 0.03); c = FRONT[(n * 2 + i + (g > 0)) % len(FRONT)] if not MEAT else FRONT[(n + i // 2) % 4]
            if W == 'a': flowers(l, a + 0.1, b - 0.1, n) if (n + i * 2 + g) % 7 == 0 else crates(l, a, b, n + i)
            elif W == 'b' and (n + i + g) % 5 == 0: tanks(l, a, b)
            else: case(l, a, b, c, CASE)
    if len(faces) == 2:
        l = line((um, v0), (um, v1), (1, 0))
        for i in range(q):
            if (i + n) % 3 != 1: wall_of(l, L * i / q + 0.5, L * (i + 1) / q - 0.5, 0.0, 2.2 if W != 'a' else 1.9)
    else:
        g = faces[0]; e = u1 if g < 0 else u0; l = line((e, v0), (e, v1), (g, 0)); wall_of(l, 0.1, L - 0.1, 0.06, 2.7)
    if W == 'a':                                                                     # (over the greengrocers: awnings of striped cloth on the same white frame)
        for g in faces:
            e = u0 if g < 0 else u1; m = round(L / 0.9); c = FRONT[(n + 1) % 4]
            for i in range(m): a, b = v0 + L * i / m, v0 + L * (i + 1) / m; k.face('lit render', [(e - g * 0.5, a, f + 3.15), (e - g * 0.5, b, f + 3.15), (e + g * 0.3, b, f + 2.72), (e + g * 0.3, a, f + 2.72)], c if i % 2 else 0xfaf4e8, (g, 0, 1.6)); k.face('lit render', [(e + g * 0.3, a, f + 2.72), (e + g * 0.3, b, f + 2.72), (e + g * 0.3, b, f + 2.58), (e + g * 0.3, a, f + 2.58)], c if i % 2 else 0xfaf4e8, (g, 0, 0)); k.face('lit render', [(e - g * 0.5, a, f + 3.14), (e - g * 0.5, b, f + 3.14), (e + g * 0.3, b, f + 2.71), (e + g * 0.3, a, f + 2.71)], dim(c if i % 2 else 0xfaf4e8, 0.8), (-g, 0, -1.6))
    frame(u0, u1, v0, v1, n, faces if W != 'a' else faces); post(um, (v0 + v1) / 2, w / 2 + 0.06, L / 2 + 0.06, f + 3.0)


def ribs(l, s0, s1, y0, y1, o, col, step=0.24):
    """A container's folded steel."""
    n = max(1, round((s1 - s0) / step)); w = (s1 - s0) / n
    for i in range(n):
        a = s0 + w * i; q = lambda b, d, y: l.P(a + w * b, o + d, y)
        for b0, d0, b1, d1, c in ((0, 0, 0.3, 0, 1.0), (0.3, 0, 0.5, -0.05, 0.82), (0.5, -0.05, 0.8, -0.05, 0.92), (0.8, -0.05, 1, 0, 1.08)): k.face('lit paint', [q(b0, d0, y0), q(b1, d1, y0), q(b1, d1, y1), q(b0, d0, y1)], dim(col, c), l.N)
def boards_(l, s0, s1, y0, y1, o, col, step=0.2):
    """White weatherboards, each a little out over the next."""
    n = max(1, round((y1 - y0) / step)); h = (y1 - y0) / n
    for i in range(n): y = y0 + h * i; k.face('lit wood', [l.P(s0, o + 0.03, y), l.P(s1, o + 0.03, y), l.P(s1, o, y + h), l.P(s0, o, y + h)], dim(col, 0.97 + 0.05 * (i % 2)), l.N); k.face('lit paint', [l.P(s0, o + 0.03, y), l.P(s1, o + 0.03, y), l.P(s1, o - 0.01, y), l.P(s0, o - 0.01, y)], dim(col, 0.6), (0, 0, -1))
def hedge(l, s0, s1, y0, y1, o, frame_=0xe9c53c):
    """Green leaves behind a yellow frame of mesh."""
    m, n = max(1, round((s1 - s0) / 0.24)), max(1, round((y1 - y0) / 0.23)); w, h = (s1 - s0) / m, (y1 - y0) / n
    for i in range(m):
        for j in range(n): a, y = s0 + w * i, y0 + h * j; e = 0.05 * rnd.random(); k.face('lit render', [l.P(a, o - 0.05 + e, y), l.P(a + w, o - 0.05, y), l.P(a + w, o - 0.02, y + h), l.P(a, o - 0.02, y + h)], dim((0x4f7a45, 0x5f8f4e, 0x3f6b41)[rnd.randrange(3)], 0.85 + 0.4 * rnd.random()), l.N)
    for a, b in ((s0, s0 + 0.06), (s1 - 0.06, s1)): l.block(k, 'lit paint', a, b, o - 0.06, o + 0.03, y0, y1, frame_, 'bi')
    for y in (y0, y1 - 0.06): l.block(k, 'lit paint', s0, s1, o - 0.06, o + 0.03, y, y + 0.06, frame_, 'iaz')
    n = max(2, round((s1 - s0) / 0.3))
    for i in range(n):
        for g in (0, 1): a, b = s0 + (s1 - s0) * (i + g) / n, s0 + (s1 - s0) * (i + 1 - g) / n; k.face('lit paint', [l.P(a - 0.008, o + 0.01, y0), l.P(a + 0.008, o + 0.01, y0), l.P(b + 0.008, o + 0.01, y1), l.P(b - 0.008, o + 0.01, y1)], frame_, l.N)
def mural(l, s0, s1, y0, y1, o):
    """Long painted leaves, violet and gold."""
    l.sheet(k, 'lit paint', s0, s1, y0, y1, 0x5c3f86, o); s = s0; i = 0; C = (0x8a5fb8, 0xd8b43c, 0x7a5a2e, 0xa77fd0, 0xe9cf6a, 0x4a3370)
    while s < s1 - 0.1:
        w = 0.12 + 0.1 * rnd.random(); t = min(s1, s + 0.5 * (rnd.random() - 0.2) + w); m = (y0 + y1) / 2; u = s + (t - s) * 0.5; k.face('lit paint', [l.P(s, o + 0.004, y0), l.P(min(s1, s + w), o + 0.004, y0), l.P(min(s1, u + w * 1.3), o + 0.004, m), l.P(max(s0, u - w * 0.2), o + 0.004, m)], C[i % 6], l.N); k.face('lit paint', [l.P(max(s0, u - w * 0.2), o + 0.004, m), l.P(min(s1, u + w * 1.3), o + 0.004, m), l.P(min(s1, t + 0.02), o + 0.004, y1)], C[i % 6], l.N); s += 0.17; i += 1
def awning(l, s0, s1, y, col, out=1.15, drop=0.75, stripe=None, step=0.42):
    """A cloth hung out over a counter, its edge cut in scallops."""
    n = max(2, round((s1 - s0) / step)); w = (s1 - s0) / n; R_ = 5
    for i in range(n):
        a, b = s0 + w * i, s0 + w * (i + 1); c = stripe if stripe and i % 2 else col; up = tuple(q * drop for q in l.n) + (out,)
        k.face('lit render', [l.P(a, 0, y), l.P(b, 0, y), l.P(b, out, y - drop), l.P(a, out, y - drop)], c, up); k.face('lit render', [l.P(a, 0, y - 0.01), l.P(b, 0, y - 0.01), l.P(b, out, y - drop - 0.01), l.P(a, out, y - drop - 0.01)], dim(c, 0.82), tuple(-q for q in up))
        E = [l.P(a + w * (0.5 - 0.5 * math.cos(math.pi * j / R_)), out, y - drop - 0.12 - 0.12 * math.sin(math.pi * j / R_)) for j in range(R_ + 1)]; Q = [l.P(b, out, y - drop), l.P(a, out, y - drop), *E]
        for j in range(1, len(Q) - 1): [k.face('lit render', [Q[0], Q[j], Q[j + 1]], dim(c, 1.0 if N is l.N else 0.8), N) for N in (l.N, l.I)]


def kitchen(u0, u1, v0, v1, st, words, faces=(-1, 1)):
    """A kitchen of the food hall: its bar to one side or both, a counter of glass in it, stools, chalk boards; built of a red container (0), white boards (1), a yellow awning over a green
    front (2) or timber with painted leaves under a black steel frame (3)."""
    f = F0; L = v1 - v0; um = (u0 + u1) / 2; TOP = {0: 3.75, 1: 3.6, 2: 3.2, 3: 2.9}[st]; HEAD = 2.55; STEEL2 = {0: 0x7e8488, 1: 0xe9e6de, 2: 0xd9d5cc, 3: 0x3a3a3e}[st]; WOOD = 0xb98a5c; tiles(k, 'lit pavers', box(u0 + 0.05, v0 + 0.05, u1 - 0.05, v1 - 0.05), f + 0.01, 1.5, 0xa39a92, 1)
    for u in (u0 + 0.08, u1 - 0.08):
        for v in (v0 + 0.08, (v0 + v1) / 2, v1 - 0.08): k.box('lit paint', u - 0.07, u + 0.07, v - 0.07, v + 0.07, f, f + HEAD, STEEL2, 'bt')
    SIDES = [line((u0 if g < 0 else u1, v0), (u0 if g < 0 else u1, v1), (g, 0)) for g in (-1, 1)] + [line((u0, v0 if g < 0 else v1), (u1, v0 if g < 0 else v1), (0, g)) for g in (-1, 1)]
    for i, l in enumerate(SIDES):                                                      # (what the block above the bar is made of, and its foot at the two ends)
        o = -0.02
        if i < 2 and (-1, 1)[i] not in faces: continue
        if st == 0: ribs(l, 0, l.L, f + HEAD, f + TOP, 0.0, 0xa93f36); l.block(k, 'lit paint', 0, l.L, -0.08, 0.03, f + HEAD - 0.12, f + HEAD, 0x8f8f90, 'i'); l.block(k, 'lit paint', 0, l.L, -0.08, 0.03, f + TOP, f + TOP + 0.1, 0x8f8f90, 'i')
        elif st == 1: boards_(l, 0, l.L, f + HEAD, f + TOP, 0.0, 0xf2eee4); l.block(k, 'lit paint', -0.12, l.L + 0.12, -0.2, 0.14, f + TOP, f + TOP + 0.08, 0x8b9298, '')
        elif st == 2: l.block(k, 'lit paint', 0, l.L, -0.1, 0.0, f + HEAD, f + TOP, 0xf0e9da, 'i')
        else: l.block(k, 'lit wood', 0, l.L, -0.1, 0.0, f + HEAD, f + TOP, 0x9a6f48, 'i')
        if i > 1:
            if st == 0: ribs(l, 0, l.L, f, f + 1.0, 0.0, 0xa93f36)
            elif st == 1: boards_(l, 0, l.L, f, f + 1.0, 0.0, 0xf2eee4)
            elif st == 2: hedge(l, 0.0, l.L, f + 0.08, f + 1.0, 0.0)
            else: mural(l, 0.0, l.L, f, f + 1.0, 0.0)
            l.block(k, 'lit wood', -0.02, l.L + 0.02, -0.5, 0.1, f + 1.0, f + 1.06, WOOD, '')
    tiles(k, 'lit render', box(u0 + 0.16, v0 + 0.16, u1 - 0.16, v1 - 0.16), f + HEAD, 1.7, 0xf4efe6, -1); k.face('lit paint', [(u0, v0, f + TOP), (u1, v0, f + TOP), (u1, v1, f + TOP), (u0, v1, f + TOP)], 0x9a9c9c, (0, 0, 1))
    for u in ((um - 0.6, um + 0.6) if len(faces) == 2 else (um - 0.3 * -faces[0],)): k.box('lamp', u - 0.05, u + 0.05, v0 + 0.5, v1 - 0.5, f + HEAD - 0.05, f + HEAD, 0xffe6bf, 't', lit=True); H.lamps += [(u, v0 + L * t, f + HEAD - 0.5, 2.0) for t in (0.2, 0.5, 0.8)]
    for g in faces:
        l = SIDES[0 if g < 0 else 1]; c0, c1 = (0.25, L * 0.42) if (g > 0) ^ (st % 2 == 0) else (L * 0.58, L - 0.25); b0, b1 = (c1 + 0.05, L - 0.02) if c0 < 1 else (0.02, c0 - 0.05); case(l, c0, c1, (0xa93f36, 0xe9e4d8, 0xe0b93e, 0x6b4a86)[st], 'casedeli', back=False)
        if st == 0: ribs(l, b0, b1, f, f + 0.96, -0.02, 0xc0483a); l.block(k, 'lamp', b0 + 0.05, b1 - 0.05, -0.02, 0.03, f + 0.94, f + 0.97, 0xffb070, 'iaz', lit=True); H.lamps.append((*l.p((b0 + b1) / 2, 0.5), f + 0.8, 1.6))
        elif st == 1: boards_(l, b0, b1, f, f + 0.96, -0.02, 0xf2eee4)
        elif st == 2: hedge(l, b0, b1, f + 0.08, f + 0.98, 0.0)
        else: mural(l, b0, b1, f, f + 0.97, -0.01)
        l.block(k, 'lit wood', b0, b1, -0.6, 0.16, f + 1.0, f + 1.06, WOOD, ''); m = (b0 + b1) / 2; k.lathe('lit metal', *l.p(m - 0.7, -0.3), [(0.17, f + 1.06), (0.17, f + 1.46), (0.05, f + 1.56)], 0xb9774f, 9, cap=False); l.block(k, 'lit paint', m + 0.3, m + 0.8, -0.5, -0.1, f + 1.06, f + 1.38, 0x4a4a4e, 'b')
        for i in range(max(2, round((b1 - b0) / 0.75))): q = l.p(b0 + 0.4 + 0.75 * i, 0.5); b0 + 0.4 + 0.75 * i < b1 - 0.2 and [k.lathe('lit metal', *q, [(0.17, f), (0.03, f + 0.04), (0.03, f + 0.68)], 0x4f4a48, 7, cap=False), k.lathe('lit wood', *q, [(0.17, f + 0.68), (0.18, f + 0.74), (0.01, f + 0.75)], 0xc99c6c, 9, cap=False)]
        t = words[0 if g < 0 else -1]; y = f + HEAD + 0.38
        if st in (0, 1): w_ = width(t, 0.44) / 2 + 0.35; l.block(k, 'lit paint', L / 2 - w_, L / 2 + w_, 0.0, 0.1, y - 0.2, y + 0.66, 0x3f2f3a if st == 0 else 0x4f7f8a, 'i'); letters(k, l, L / 2, y + 0.02, t, 0.44, 0xfff0d0, 0.11, 'lamp', lit=True)
        elif st == 2: awning(l, 0, L, f + 3.3, 0xeab23a); w_ = width(t, 0.34) / 2; letters(k, l, L / 2, f + TOP + 0.05, t, 0.34, 0xeab23a, 0.0, 'lit paint')
        else:                                                                             # (a frame of black steel over the bar, the hall's name in it)
            for e in (0.3, L * 0.5, L - 0.3): l.block(k, 'lit paint', e - 0.03, e + 0.03, -0.09, -0.03, f + TOP, f + TOP + 1.75, 0x2f3134, 'b')
            for y_ in (0.35, 1.05, 1.72): l.block(k, 'lit paint', 0.3, L - 0.3, -0.09, -0.03, f + TOP + y_, f + TOP + y_ + 0.05, 0x2f3134, '')
            letters(k, l, L / 2, f + TOP + 0.5, t, min(0.62, 0.62 * (L - 1.2) / width(t, 0.62)), 0xfdf6e6, 0.0, 'lamp', lit=True); H.lamps.append((*l.p(L / 2, 0.7), f + TOP + 0.8, 1.2))
    two = len(faces) == 2; e = um if two else (u1 if faces[0] < 0 else u0) + faces[0] * 0.08; l = line((e, v0), (e, v1), (1 if two else faces[0], 0)); l.block(k, 'lit pavers', 0.3, L - 0.3, -0.06, 0.06, f, f + HEAD, 0xe6ebe9 if st != 3 else 0x6a5a78, '')
    for g, q in ((1, l), (-1, line((e, v0), (e, v1), (-1, 0)))) if two else ((1, l),):
        for i in range(max(1, int(L / 2.4))): art(f'menu{(i + st) % 3}', k, q, 1.3 + 2.4 * i, f + 1.35, 0.66, None, 0.08, ('lit wood', 0x6a4a34, 0.03, 0.02), lift=1.5)
        artstrip(k, 'jars', *[[q.P(a, 0.075, f + y) for a in ((0.35, L - 0.35) if q.r else (L - 0.35, 0.35))] for y in (0.55, 1.2)], q.N, lift=1.4, step=2.2)
    g = [0.6 if -1 in faces else 0.06, 0.6 if 1 in faces else 0.06]; post((u0 - g[0] + u1 + g[1]) / 2, (v0 + v1) / 2, (u1 - u0 + g[0] + g[1]) / 2, L / 2 + 0.05, f + 3.0)
def booth(u0, u1, v0, v1, n, faces=(-1, 1), q=2):
    """A row of them."""
    L = (v1 - v0) / q; [kitchen(u0, u1, v0 + L * i + (0.12 if i else 0), v0 + L * (i + 1) - (0.12 if i < q - 1 else 0), (n + i) % 3, [WORDS[(n * 3 + i * 2 + g) % len(WORDS)] for g in (0, 1)], faces) for i in range(q)]


def stock(l, s0, s1, rows, y0=0.2, step=0.42, back=0xf1efe9, o=0.36):
    """Shelves with jars, tins and bottles, painted."""
    f = F0; l.sheet(k, 'lit paint', s0, s1, f, f + y0 + rows * step + 0.1, dim(back, 0.85), 0.015)
    for r in range(rows):
        y = f + y0 + r * step; Q = lambda y_: [l.P(e, o * 0.6, y_) for e in ((s0, s1) if l.r else (s1, s0))]; artstrip(k, 'jars', Q(y), Q(y + step - 0.08), l.N, lift=1.45, step=0.9 + 0.12 * (r % 3)); l.block(k, 'lit paint', s0, s1, 0, o, y - 0.05, y, back, 'iaz' if r else 'iazb')
    for s in (s0, s1 - 0.03): l.block(k, 'lit paint', s, s + 0.03, 0, o, f, f + y0 + rows * step, back, 'ib')
def canopy(u0, u1, v0, v1, n, c=1.75):
    """An island of counters with its corners cut, under a broad band of plywood on steel trees, a line of light along its edge, spots on rails below."""
    f = F0; um, vm = (u0 + u1) / 2, (v0 + v1) / 2; oct_ = lambda e, c=c: [(u0 - e, v0 + c - e * 0.41), (u0 + c - e * 0.41, v0 - e), (u1 - c + e * 0.41, v0 - e), (u1 + e, v0 + c - e * 0.41), (u1 + e, v1 - c + e * 0.41), (u1 - c + e * 0.41, v1 + e), (u0 + c - e * 0.41, v1 + e), (u0 - e, v1 - c + e * 0.41)]
    tiles(k, 'lit pavers', Polygon(oct_(-0.05)), f + 0.01, 1.5, 0x9a918b, 1); E = oct_(0); top = lambda v: f + 3.45 + 1.0 - 0.45 * max(0, abs(v - vm) - (v1 - v0) / 2 + c + 0.4) / (c + 0.4)
    side = lambda a, b: line(a, b, tuple(q / math.hypot(b[1] - a[1], b[0] - a[0]) for q in (b[1] - a[1], a[0] - b[0])))
    ccw = Polygon(E).exterior.is_ccw; ring_ = lambda e: list(zip(oct_(e), oct_(e)[1:] + oct_(e)[:1]))
    for i, (a, b) in enumerate(ring_(0)):
        l = side(a, b) if ccw else line(a, b, tuple(-q for q in side(a, b).n)); case(l, 0, l.L, (0xc9ccc8, 0xc9ccc8, 0x54504e)[n % 3], ('casecheese', 'casedeli', 'casemeat')[(n + i // 3) % 3], True, 0.34); l.block(k, 'lit metal', 0, l.L, 0.05, 0.09, f + 0.22, f + 0.3, 0x9fa5a8, 'iaz')
    for (a, b), (c0, d0), (r0, r1) in zip(ring_(0.35), ring_(0.25), ring_(-0.95)):
        l = side(a, b) if ccw else line(a, b, tuple(-q for q in side(a, b).n)); m = max(1, round(l.L / 3)); lerp = lambda p, q, t: tuple(x + (y - x) * t for x, y in zip(p, q))
        for j in range(m):
            p, q = lerp(a, b, j / m), lerp(a, b, (j + 1) / m); P, Q = lerp(c0, d0, j / m), lerp(c0, d0, (j + 1) / m)
            k.face('lit wood', [(*p, f + 3.45), (*q, f + 3.45), (*q, top(q[1])), (*p, top(p[1]))], 0xd9bf98, l.N); k.face('lit wood', [(*P, f + 3.45), (*Q, f + 3.45), (*Q, top(q[1])), (*P, top(p[1]))], 0xcdb28c, l.I); k.face('lit wood', [(*p, f + 3.45), (*q, f + 3.45), (*Q, f + 3.45), (*P, f + 3.45)], 0xc9ab82, (0, 0, -1)); k.face('lit wood', [(*p, top(p[1])), (*q, top(q[1])), (*Q, top(q[1])), (*P, top(p[1]))], 0xd9bf98, (0, 0, 1))
        s = line(c0, d0, l.I[:2] if l.N[0] * l.I[0] + l.N[1] * l.I[1] < 0 else l.n); s.block(k, 'lamp', 0.05, s.L - 0.05, 0.0, 0.06, f + 3.44, f + 3.52, 0xfff4e2, 'iaz', lit=True); H.lamps += [(*lerp(c0, d0, t), f + 3.0, 0.7 * s.L / 3) for t in (0.25, 0.75)]
        k.bar('lit paint', (*r0, f + 2.95), (*r1, f + 2.95), 0.06, 0.05, WHITE_); w = math.dist(r0, r1); nn = max(1, round(w / 1.2))
        for j in range(nn): p = lerp(r0, r1, (j + 0.5) / nn); k.lathe('lit paint', *p, [(0.055, f + 2.66), (0.055, f + 2.9)], WHITE_, 6, cap=False); k.lathe('lamp', *p, [(0.0, f + 2.665), (0.05, f + 2.665)], 0xfff0d0, 6, cap=False)
    T = [v0 + (v1 - v0) * t for t in (0.2, 0.5, 0.8)]
    for i, v in enumerate(T):                                                             # (the steel trees that carry it)
        k.box('lit paint', um - 0.11, um + 0.11, v - 0.11, v + 0.11, f, f + 3.0, 0xd6d2c8, 'bt')
        for a in range(8): d = (math.cos(math.pi * a / 4), math.sin(math.pi * a / 4)); r = min((u1 - u0) / 2 / max(0.01, abs(d[0])), 2.9 if abs(d[1]) > 0.8 and i == 1 else 3.6); k.bar('lit paint', (um, v, f + 2.35), (um + d[0] * r, min(v1, max(v0, v + d[1] * r)), f + 3.62), 0.08, 0.08, 0xd6d2c8, 'az')
        k.bar('lit paint', (u0, v, f + 3.6), (u1, v, f + 3.6), 0.08, 0.1, 0xd6d2c8, 'az')
    k.box('lit paint', um - 0.3, um + 0.3, T[0] - 0.3, T[0] + 0.3, f + 2.9 - 0.62, f + 2.9, 0xe8a03c, '')
    for l in (line((um - 0.3, T[0] - 0.3), (um + 0.3, T[0] - 0.3), (0, -1)), line((um + 0.3, T[0] - 0.3), (um + 0.3, T[0] + 0.3), (1, 0)), line((um - 0.3, T[0] - 0.3), (um - 0.3, T[0] + 0.3), (-1, 0))): letters(k, l, 0.3, f + 2.42, str(30 + n), 0.32, 0x5a3a2a, 0.01, 'lit paint')
    for g in (-1, 1): l = line((um + g * 0.12, v0 + 2.6), (um + g * 0.12, v1 - 2.6), (g, 0)); [stock(l, l.L * i / 3 + 0.12, l.L * (i + 1) / 3 - 0.12, 3) for i in range(3)]
    H.lamps += [(um + g * 1.6, v, f + 2.6, 2.6) for g in (-1, 1) for v in T]; post(um, vm, (u1 - u0) / 2 + 0.08, (v1 - v0) / 2 - c, f + 3.0); post(um, vm, (u1 - u0) / 2 - c, (v1 - v0) / 2 + 0.08, f + 3.0); d = math.sqrt(0.5)
    for a in (-1, 1):
        for b in (-1, 1): post(um + a * ((u1 - u0) / 2 - c / 2 - 0.35), vm + b * ((v1 - v0) / 2 - c / 2 - 0.35), c * d, 0.55, f + 3.0, (d, -a * b * d))


def shops(u0, u1, v0, v1, n, g):
    """Small shops along the hall's wall: white piers, a band of wood with the trade in lit letters, a counter, shelves before a tiled wall; one has a striped awning, one its shutter down."""
    f = F0; e, b = (u0, u1) if g < 0 else (u1, u0); l, w = line((e, v0), (e, v1), (g, 0)), line((b, v0), (b, v1), (g, 0)); q = max(2, round(l.L / 5.2)); D = u1 - u0
    for i in range(q):
        a, z = l.L * i / q, l.L * (i + 1) / q; m = (a + z) / 2; st = (n + i) % 3; wood_ = (0xc9a878, 0x6a4038, 0xd6c3a2)[st]
        for s in (a, z - 0.32): l.block(k, 'lit paint', s, s + 0.32, -D, 0.02, f, f + 3.4, WHITE_, 'b')
        l.block(k, 'lit wood', a + 0.32, z - 0.32, -0.25, 0.0, f + 2.55, f + 3.4, wood_, 'az'); l.block(k, 'lit paint', a, z, -D, 0.04, f + 3.4, f + 3.48, 0xe0dcd2, ''); k.face('lit render', [l.P(a, 0, f + 2.9), l.P(z, 0, f + 2.9), l.P(z, -D, f + 2.9), l.P(a, -D, f + 2.9)], 0xf1ece2, (0, 0, -1))
        t = WORDS[(n * 2 + i * 3) % len(WORDS)]; l.block(k, 'lit paint', m - width(t, 0.4) / 2 - 0.3, m + width(t, 0.4) / 2 + 0.3, 0.0, 0.07, f + 2.66, f + 3.28, (0x3f6f8a, 0xf4ead6, 0xa9423c)[st], 'i'); letters(k, l, m, f + 2.78, t, 0.4, (0xffffff, 0x7a3a34, 0xfff0d2)[st], 0.08, 'lamp', lit=True)
        if st == 2 and i == q - 1: l.block(k, 'lit metal', a + 0.32, z - 0.32, -0.12, -0.06, f, f + 2.55, 0x8a9094, 'tb'); [l.block(k, 'lit metal', a + 0.32, z - 0.32, -0.06, -0.04, f + 0.17 * j, f + 0.17 * j + 0.05, 0xa9b0b3, 'azi') for j in range(15)]; continue
        w.sheet(k, 'lit pavers', a + 0.32, z - 0.32, f, f + 2.9, (0x8accc4, 0xb5887a, 0xe9e4d8)[st], 0.02); stock(w, a + 0.5, z - 0.5, 5, back=(0xf1efe9, 0x7a4c42, 0xf1efe9)[st]); case(l, a + 0.34, z - 1.3, (0xd6d8d4, 0x6a4038, 0xd6d8d4)[st], ('casedeli', 'casecheese', 'casefish')[(i + n) % 3], True)
        H.lamps += [(*l.p(m, -0.9), f + 2.3, 4.0), (*l.p(m, 0.5), f + 2.3, 1.0)]; l.block(k, 'lamp', a + 0.6, z - 0.6, -1.0, -0.9, f + 2.86, f + 2.9, 0xfff0d8, 't', lit=True)
        if st == 1: awning(l, a + 0.1, z - 0.1, f + 2.6, 0x7a2f38, 0.8, 0.42, 0xf6efe2, 0.3)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.04, (v1 - v0) / 2, f + 3.0)
SEAT = (0xd98a5c, 0x7f9f8a, 0xd9b45a, 0x8f86b0, 0xb96a6a)
def tables_(u0, u1, v0, v1, n):
    """Long tables of oak with benches, small round ones between."""
    f = F0; v = v0 + 0.3; i = 0; um = (u0 + u1) / 2
    while v < v1 - 1.0:
        if i % 3 != 2 and v + 2.2 <= v1:
            for u in (um - 0.42, um + 0.42): pass
            table(k, um, v + 1.05, (0, 1), 2.1, 0.8, 0xc99c6c); [bench(k, um + s * 0.72, v + 1.05, (0, 1), 1.9, SEAT[(n + i) % 5]) for s in (-1, 1)]; k.lathe('lamp', um, v + 1.05, [(0.05, f + 0.74), (0.05, f + 0.84), (0.01, f + 0.88)], 0xffdca0, 5); post(um, v + 1.05, 1.0, 1.1, f + 0.9); H.lamps.append((um, v + 1.05, f + 1.2, 0.5)); y = f + 2.3; k.bar('lit metal', (um, v + 1.05, y), (um, v + 1.05, 13.0), 0.015, 0.015, 0x4a4644, 'az'); k.lathe('lit paint', um, v + 1.05, [(0.26, y - 0.18), (0.08, y)], SEAT[(n + i + 2) % 5], 9, cap=False); k.lathe('lamp', um, v + 1.05, [(0.09, y - 0.22), (0.09, y - 0.1)], 0xffe2b0, 6); H.lamps.append((um, v + 1.05, y - 0.45, 1.6)); v += 2.75
        else: cafe(k, um, v + 0.8, SEAT[(n + i) % 5], 4, False); post(um, v + 0.8, 0.95, 0.95, f + 0.9); v += 2.1
        i += 1
def tree(u, v, h=3.3, word_=None):
    """A small tree in a crate of plywood on castors."""
    f = F0; c = 0.46; PLY = 0xcf9a5e; k.box('lit wood', u - c, u + c, v - c, v + c, f + 0.12, f + 0.98, PLY, 'bt'); k.face('lit render', [(u - c, v - c, f + 0.9), (u + c, v - c, f + 0.9), (u + c, v + c, f + 0.9), (u - c, v + c, f + 0.9)], 0x5a4234, (0, 0, 1))
    for g in (-1, 1):
        for a, b in ((u - c - 0.02, u + c + 0.02),): [k.box('lit wood', a, b, v + g * c - 0.035, v + g * c + 0.035, y, y + 0.08, dim(PLY, 1.1), '') for y in (f + 0.12, f + 0.92)]
        [k.box('lit wood', u + g * c - 0.035, u + g * c + 0.035, v - c, v + c, y, y + 0.08, dim(PLY, 1.1), '') for y in (f + 0.12, f + 0.92)]
        for q in (-1, 1): k.box('lit wood', u + g * c - 0.05, u + g * c + 0.05, v + q * c - 0.05, v + q * c + 0.05, f + 0.12, f + 1.0, dim(PLY, 1.1), 'b'); k.lathe('lit paint', u + g * 0.36, v + q * 0.36, [(0.05, f), (0.05, f + 0.12)], 0xd9dcdc, 6, cap=False)
        l = line((u - c, v + g * c), (u + c, v + g * c), (0, g)); word_ and letters(k, l, c, f + 0.5, word_, 0.1, 0x4a3426, 0.012, 'lit paint'); [l.sheet(k, 'lit paint', c + e - 0.03, c + e + 0.03, f + 0.28, f + 0.4, 0xc0483a, 0.012) for e in (-0.14, 0.0, 0.14)]
    for i in range(3): a = 2.1 * i + u; k.bar('lit wood', (u + 0.05 * math.cos(a), v + 0.05 * math.sin(a), f + 0.88), (u + 0.24 * math.cos(a), v + 0.24 * math.sin(a), f + h * 0.62), 0.045, 0.045, 0xb99a72, 'az')
    for i in range(100):
        a, b, r = rnd.random() * 6.283, math.acos(1 - 1.75 * rnd.random()), 0.85 * (0.5 + 0.5 * rnd.random()); p = (u + r * math.sin(b) * math.cos(a), v + r * math.sin(b) * math.sin(a), f + h * 0.74 + 0.85 * r * math.cos(b)); n = (math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b) + 0.5); e = a + (rnd.random() - 0.5); s = 0.2 + 0.1 * rnd.random(); d = (math.cos(e) * s, math.sin(e) * s, (0.4 - rnd.random()) * s); q = (-math.sin(e) * s * 0.32, math.cos(e) * s * 0.32, 0.06 * (rnd.random() - 0.5)); c_ = dim(PLANT, 0.8 + 0.6 * rnd.random()); Q = [tuple(p[t] - d[t] for t in range(3)), tuple(p[t] + q[t] for t in range(3)), tuple(p[t] + d[t] for t in range(3)), tuple(p[t] - q[t] for t in range(3))]
        k.face('lit render', Q, c_, n); k.face('lit render', Q, dim(c_, 0.8), tuple(-z for z in n))
    post(u, v, c + 0.05, c + 0.05, f + 1.2)
def rope(a, b):
    """A rope from crate to crate."""
    P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, F0 + 0.86 - 0.28 * (1 - (2 * t - 1) ** 2)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]; [k.bar('lit render', p, q, 0.035, 0.035, 0xd9c9a4, 'az') for p, q in zip(P, P[1:])]


n = 0
for s in (-1, 1):
    for i, (a, b) in enumerate(X):
        for j, (v0, v1) in enumerate(Y):
            n += 1; u0, u1 = sorted((s * a, s * b)); faces = (-1, 1) if i < 2 else (-s,)
            if W != 'c': island(u0, u1, v0, v1, n + i, faces)
            elif j < 2 and i == 0 and (j == 0): tables_(u0, u1, v0, v1, n)
            elif j < 2 and i == 0: kitchen(u0, u1, v0 + 0.6, v1 - 5.6, 3 if s < 0 else 2, ['GASTRO TIRGUS'] * 2 if s < 0 else ['KAFIJA'] * 2); tables_(u0, u1, v1 - 5.0, v1, n)
            elif j < 2: booth(u0, u1, v0, v1, n + 2 * j + (s > 0), faces)
            elif i == 2: shops(u0, u1, v0, v1, n, -s)
if W == 'c':
    for s in (-1, 1):
        canopy(*sorted((s * 2.8, s * 9.2)), *Y[2], 3 + (s > 0)); T_ = [9.3, 11.2, 13.1, 15.0, 16.9]; [tree(s * u, 49.0, 3.3 - 0.25 * (i % 2), 'TIRGUS' if i == 0 else None) for i, u in enumerate(T_)]; [rope((s * (a + 0.46), 49.0), (s * (b - 0.46), 49.0)) for a, b in zip(T_, T_[1:])]
for u, v in STARS if MEAT else STARS[:1] if W != 'c' else STARS[1:]:                      # (the slate-blue sign that hangs where the ways cross)
    y = F0 + 5.2; k.bar('lit metal', (u, v, y + 1.35), (u, v, RF[-1][1] - 0.7), 0.05, 0.05, FRAME, 'az'); k.box('lit paint', u - 1.35, u + 1.35, v - 0.09, v + 0.09, y, y + 1.38, 0x5a6876, ''); k.box('lit paint', u - 1.4, u + 1.4, v - 0.13, v + 0.13, y - 0.05, y, WHITE_, ''); k.box('lit paint', u - 1.4, u + 1.4, v - 0.13, v + 0.13, y + 1.38, y + 1.43, WHITE_, '')
    for g in (-1, 1): l = line((u - 1.35, v + g * 0.09), (u + 1.35, v + g * 0.09), (0, g)); art('ways', k, l, 1.35, y + 0.01, 2.68, 1.36, 0.015, lift=1.5)
for i, (s, v) in enumerate(((-1, 27.0), (1, 27.0), (1, 48.4), (-1, 48.4)) if not MEAT else ((1, 26.7), (1, C0), (1, 86.7), (-1, 26.7), (-1, 86.7))): l = line((s * (HW - 0.02), v - 1.2), (s * (HW - 0.02), v + 1.2), (-s, 0)); art(f'poster{i % 3}', k, l, 1.2, F0 + 1.7, 1.5, None, 0.03, ('lit wood', 0x6f6a64, 0.06, 0.03), lift=1.4)
H.bright = 0.62
for i in range(3): a, b = I0 + (I1 - I0) * i / 3, I0 + (I1 - I0) * (i + 1) / 3; shine((-HW, a, HW, b), 22.0 if MEAT else 24.8, k=0.4, blur=6, at=(0.0, (a + b) / 2))       # (terrazzo, trodden)
done(power=0.85)
