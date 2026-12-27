"""The Central Market's other four halls from inside (the first is tirgus1.py's own): fish, a food court, dairy and the long meat hall lying across them. Each is one great room
under its airship hangar's steel arches, entered by the portal in the middle of either end, the meat hall by the door in its long side too. The portals, walls, windows and
roofs are where tirgus1.py to tirgus3.py have them. The trade of each hall is the market's own list read from the street by the bridges on; how the stalls stand is a guess.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/tirgusin.py [b c d g]"""
import subprocess

from inside import *

WHICH = [a for a in sys.argv[1:] if len(a) == 1]
if len(WHICH) != 1:
    for w in WHICH or 'bcdg': subprocess.run([sys.executable, os.path.abspath(__file__), w], check=True)
    sys.exit()
W = WHICH[0]; MEAT = W == 'g'; d2 = lambda p: (math.cos(math.radians(p)), math.sin(math.radians(p)))
O, DEG = {'b': ((943.26, 858.79), -30.39), 'c': ((987.83, 831.98), -33.6), 'd': ((1032.19, 799.89), -36.91), 'g': ((1090.1 + 17.5 * d2(-126.67)[0], 799.7 + 17.5 * d2(-126.67)[1]), -127.07)}[W]
F0 = {'b': 5.6, 'c': 5.5, 'd': 5.3, 'g': 5.25}[W]; HW = 15.35 if MEAT else 18.05; I0, I1 = (1.4, 111.65) if MEAT else (1.9, 74.4); PO, PP = (1.95, 0.55) if MEAT else (2.15, 0.6)
CR, IRON, FRAME, STEEL_ = 0xf3ead6, 0x8fb0ad, 0x6f7f80, 0xcfd8da; SKYA, SKYB = 0xf6c3a6, 0xcdbbe0
WALLC, FLOORS, WORD = {'b': (0xdfe8e6, (0xc9d3d6, 0x9fb3ba), 'ZIVIS'), 'c': (0xf0e2cf, (0xd9c2a8, 0xb1927c), 'GASTRONOMIJA'), 'd': (0xf4ecda, (0xe2d3b4, 0xb9b2c9), 'SIERS UN PIENS'), 'g': (0xf1ded2, (0xdcc3b4, 0xb98f82), 'GAĻA')}[W]
RF = [(HW, 13.0), (14.3, 13.7), (9.7, 20.0), (4.9, 21.5), (0.0, 22.0)] if MEAT else [(HW, 13.4), (16.6, 14.0), (12.7, 19.45), (6.95, 23.4), (0.0, 24.8)]
AR, AY, AS, AH = (10.1, 12.55, 12.8, 9.0) if MEAT else (12.3, 13.35, 13.6, 9.2); R = [(-u, y) for u, y in RF] + RF[-2::-1]
start('tirgus' + W, O, DEG, [(-HW, I0), (HW, I0), (HW, I1), (-HW, I1)], F0, RF[0][1], 25.0); k = kit('in')

# the ways in
HOLES = []
for n, v in (('canal', I0), ('market', I1)): HOLES.append(((0, v), way(n if not MEAT else {'canal': 'street', 'market': 'yard'}[n], (0, v), 2 * PO, 0.62 + PP, 1.8, head=3.4, part='lit render', col=CR, seen=0.0, out=1.7)))
if MEAT: HOLES.append(((-HW, 56.6), way('square', (-HW, 56.6), 3.6, 1.3, 2.2, head=2.75, part='lit render', col=CR, seen=0.7, out=1.4)))

# the shell: walls with their windows, the great arched one over each end, the roof's lining and its arches of steel
if MEAT: VS = {-1: [17.2 + 4.05 * i for i in range(6)] + [75.7 + 4.05 * i for i in range(6)], 1: [16 + 5.4 * i for i in range(16)]}
else: VS = {s: [10.5 + 3.9 * i for i in range(15)] for s in (-1, 1)}
WINS = [(s * HW, v, 1.7, 7.6 if s < 0 or not MEAT else 9.2, 11.3, dict(rise=0, lights=2, plain=True, power=1.2, deep=0.4)) for s in (-1, 1) for v in VS[s][::1]]
walls_(k, WINS, RF[0][1], 'lit render', WALLC, 2.4, base=(1.5, 'lit pavers', 0xf6f3ec), holes=HOLES)
G = Polygon([*[(u, y) for u, y in R]]); arch = Polygon([(-AR, AY), *[(-AR * math.cos(math.pi * i / 20), AS + AH * math.sin(math.pi * i / 20)) for i in range(21)], (AR, AY)])
for v, g in ((I0, 1), (I1, -1)):
    l = line((0, v), (1, v), (0, g)); l.L = 1; plate(k, l, G.difference(arch), 'lit render', WALLC, 3.0); reveal(k, l, list(arch.exterior.coords)[:-1], 0, -0.35, 'lit render', CR, True)
    for i in range(12):
        for j in range(5):
            c = arch.intersection(box(-AR + 2 * AR * i / 12, AY + (AS + AH - AY) * j / 5, -AR + 2 * AR * (i + 1) / 12, AY + (AS + AH - AY) * (j + 1) / 5))
            if not c.is_empty and c.area > 0.02: q = [l.P(a, -0.33, y) for a, y in c.exterior.coords[:-1]]; [k.face('lamp', [q[0], q[n], q[n + 1]] + ([q[n + 2]] if n + 2 < len(q) else []), lambda a, b, y: mixed(SKYA, SKYB, min(1, max(0, (y - AS) / 7))), l.N, lit=True) for n in range(1, len(q) - 1, 2)]
    top = lambda a: AS + AH * math.sqrt(max(0, 1 - (a / AR) ** 2)); b = lambda u0, u1, o0, o1, y0, y1, c, s: k.box('lit paint', u0, u1, min(v + g * o0, v + g * o1), max(v + g * o0, v + g * o1), y0, y1, c, s)
    for p in (0.21, 0.5, 0.8):
        for s in (-1, 1): b(s * p * AR - 0.34, s * p * AR + 0.34, -0.3, 0.3, AY, top(p * AR), CR, 'bt')
    for a in range(-10, 11):
        if a % 2: b(a * AR / 11 - 0.04, a * AR / 11 + 0.04, -0.3, -0.22, AY, top(a * AR / 11), FRAME, 'bt')
    for j in range(1, 7): y = AS + 1.3 * j; a = AR * math.sqrt(max(0, 1 - ((y - AS) / AH) ** 2)); b(-a, a, -0.3, -0.22, y - 0.04, y + 0.04, FRAME, 'we')
    for i in range(5): H.lamps.append((-8 + 4 * i, v + g * 1.2, AS + 3, 5.0))
N = round((I1 - I0) / 6)
for (a, ya), (b, yb) in zip(R, R[1:]):
    for i in range(N): v0, v1 = I0 + (I1 - I0) * i / N, I0 + (I1 - I0) * (i + 1) / N; sky = 1 < i < N - 2 and i % 3 and 12 < abs(a) + abs(b) < 31 and abs(abs(a) - abs(b)) > 2.5; k.face('lit render', [(a, v0, ya), (b, v0, yb), (b, v1, yb), (a, v1, ya)], dim(CR, 0.94), (-(a + b) / 2, 0, -12)); q = lambda f, v: (a + (b - a) * f, v, ya + (yb - ya) * f - 0.12); sky and abs(ya - yb) > 5 and k.face('lamp', [q(0.3, v0 + 1), q(0.3, v1 - 1), q(0.8, v1 - 1), q(0.8, v0 + 1)], SKYB, (-(a + b) / 2, 0, -12), lit=True)
M = 9 if not MEAT else 14
for n in range(M):
    v = I0 + 2.6 + (I1 - I0 - 5.2) * n / (M - 1); A = [(a, y - 0.12) for a, y in R[1:-1]]; B = [(a * 0.94, y - 1.15) for a, y in A]; B[0], B[-1] = (-HW + 1.5, RF[0][1] - 0.3), (HW - 1.5, RF[0][1] - 0.3)
    for c, w in ((A, 0.2), (B, 0.16)): [k.bar('lit metal', (p[0], v, p[1]), (q[0], v, q[1]), 0.22, w, IRON) for p, q in zip(c, c[1:])]
    for p, q, a, b in zip(A, A[1:], B, B[1:]):
        for j in range(3): x = lambda c, d, f: (c[0] + (d[0] - c[0]) * f, v, c[1] + (d[1] - c[1]) * f); k.bar('lit metal', x(a, b, j / 3), x(p, q, (j + 0.5) / 3), 0.07, 0.07, IRON); k.bar('lit metal', x(p, q, (j + 0.5) / 3), x(a, b, (j + 1) / 3), 0.07, 0.07, IRON)
    for s in (-1, 1): k.box('lit metal', s * (HW - 0.35) - 0.16, s * (HW - 0.35) + 0.16, v - 0.15, v + 0.15, F0, RF[0][1] + 0.6, IRON, 'bt')
hall([(-2.7, I0), (2.7, I0), (2.7, I1), (-2.7, I1)], 'lit slabs', cells(1.8, (dim(FLOORS[1], 0.95), FLOORS[1])), None, 1.8)
hall(H.poly, 'lit slabs', cells(1.8, FLOORS), None, 1.8)
for i in range(M - 1):                                                       # (lamps on long rods)
    v = I0 + 2.6 + (I1 - I0 - 5.2) * (i + 0.5) / (M - 1)
    for u in (-HW * 0.42, 0, HW * 0.42): y = 11.6; k.bar('lit metal', (u, v, y), (u, v, 21.0), 0.04, 0.04, FRAME); k.lathe('lit paint', u, v, [(0.55, y - 0.4), (0.12, y)], {'b': 0x9fc4be, 'c': 0xe0a890, 'd': 0xc6b8e0, 'g': 0xd99a94}[W], 8, cap=False); k.box('lamp', u - 0.28, u + 0.28, v - 0.28, v + 0.28, y - 0.38, y - 0.33, 0xffe8c2, '', lit=True); H.lamps.append((u, v, y - 0.6, 13.0))

# what is sold: a stretch of a counter's top, x along it from its middle, y its height
TOP = {'b': 0xd3dee2, 'c': 0xb98a63, 'd': 0xf7f4ec, 'g': 0xf2efe9}[W]; CLOTHS = {'b': (0x8fb9c4, 0xa9cbd6, 0x8fa9cc), 'c': (0xe3b08c, 0xc9a6bf, 0x9fbfa8, 0xe0c27c), 'd': (0xe8d596, 0xc3cfe8, 0xe6c3cf), 'g': (0xd98f8a, 0xe3b7a6, 0xc98a92)}[W]
def fish(P, x, y, L, c):
    a = 0.5 + 0.5 * rnd.random(); q = lambda s, o, h: (lambda p: (*p, y + h))(P(x + s * L * 0.18 + o * 0.12, -0.05 + s * L * a * 0.8 - o * 0.25)); T, H_, l, r, z = q(0.5, 0, 0.05), q(-0.42, 0, 0.05), q(-0.08, -0.55, 0.02), q(-0.08, 0.55, 0.02), q(-0.08, 0, 0.13)
    for f, c_ in (((T, l, z), c), ((l, H_, z), dim(c, 0.86)), ((H_, r, z), dim(c, 0.92)), ((r, T, z), dim(c, 1.08))): k.face('lit paint', f, c_, (0, 0, 1))
    k.face('lit paint', [T, q(0.68, -0.4, 0.06), q(0.68, 0.4, 0.06)], dim(c, 0.8), (0, 0, 1))
def round_(P, x, o, y, r, h, c, n=9): k.lathe('lit paint', *P(x, o), [(r, y), (r, y + h), (0.01, y + h + 0.004)], c, n, cap=False)
def goods(P, l, L, y, i):
    """One counter's front, L long on the line l (its middle at 0), P(x, o) a place on it."""
    if W == 'b':
        n = int(L / 0.42); c = rnd.choice((0xb9c6d2, 0xe39a86, 0xa3b3b0, 0xd2c1a0))
        for j in range(n): c = rnd.choice((0xb9c6d2, 0xe39a86, 0xa3b3b0, 0xd2c1a0)) if j % 7 == 0 else c; fish(P, -L / 2 + L * (j + 0.5) / n, y, 0.75, dim(c, 0.92 + 0.16 * rnd.random()))
    elif W == 'd' or W == 'c' and i % 2:
        n = int(L / 0.8)
        for j in range(n):
            x = -L / 2 + L * (j + 0.5) / n; t = (j // 4 + i) % 3
            if W == 'c': round_(P, x, 0, y, 0.24, 0.05, 0xf6f2ea, 8); k.lathe('lit paint', *P(x, 0), [(0.17, y + 0.05), (0.13, y + 0.13), (0.01, y + 0.17)], rnd.choice((0xd98a5c, 0x9fb56a, 0xe6c060, 0xc4685a)), 6, cap=False)
            elif t < 2: h = 0.16 + 0.12 * rnd.random(); [round_(P, x, 0, y + h * m, 0.26, h * 0.95, dim(rnd.choice((0xf0cf7a, 0xf4e2ae, 0xe6b45c, 0xf6ecd0)), 1), 7) for m in range(1 + (j * 7 + i) % 2)]
            else: [k.lathe('lit paint', *P(x + e, 0), [(0.07, y), (0.07, y + 0.22), (0.035, y + 0.28), (0.035, y + 0.34)], 0xfaf8f2, 5, cap=False) for e in (-0.15, 0.1)]
    elif W == 'c':
        for j in range(int(L / 1.6)): x = -L / 2 + 1.6 * (j + 0.5); [k.lathe('lit paint', *P(x + e, 0.05), [(0.05, y), (0.055, y + 0.2), (0.02, y + 0.27), (0.02, y + 0.33)], rnd.choice((0x6f9a7a, 0xc77f6a, 0xe0b860, 0x7f8fc0)), 5) for e in (-0.3, -0.1, 0.1)]
    else:
        for j in range(int(L / 0.62)): x = -L / 2 + 0.62 * (j + 0.5); c = rnd.choice((0xd98a86, 0xe0a49a, 0xc9706c, 0xecc4b8)) if (j // 5 + i) % 3 else 0xb0604e; h, w = (0.17, 0.2) if (j // 5 + i) % 3 else (0.09, 0.24); q = lambda a, o, z: (*P(x + a * w, o * 0.17), y + z); A = [q(-1, 1, 0), q(1, 1, 0), q(1, -1, 0), q(-1, -1, 0)]; B = [q(-0.7, 0.55, h), q(0.7, 0.55, h), q(0.7, -0.6, h), q(-0.7, -0.6, h)]; c = dim(c, 0.92 + 0.16 * rnd.random()); k.face('lit paint', B, dim(c, 1.08), (0, 0, 1)); k.face('lit paint', [A[0], A[1], B[1], B[0]], c, (P(0, 1)[0] - P(0, 0)[0], 0, 0.4))
def island(u0, u1, v0, v1, n, faces=(-1, 1)):
    c = dim(CLOTHS[n % len(CLOTHS)], 1.0); um = (u0 + u1) / 2; f = F0; high = f + 0.95; L = v1 - v0
    k.box('lit pavers' if W != 'c' else 'lit wood', u0, u1, v0, v1, f, high - 0.05, dim(CLOTHS[(n + 1) % len(CLOTHS)], 1.08) if W != 'c' else (0xb98a63, 0x9b7356, 0xcaa27a)[n % 3], 'bt')
    k.box('lit paint', u0 - 0.06, u1 + 0.06, v0 - 0.06, v1 + 0.06, high - 0.05, high, TOP, 'b'); m = max(1, round(L / 3.2))
    for i in range(m + 1):
        for u in (u0 + 0.12, u1 - 0.12): v = v0 + 0.1 + (L - 0.2) * i / m; k.box('lit metal', u - 0.035, u + 0.035, v - 0.035, v + 0.035, high, f + 2.75, 0xe9e6de, 'bt')
    k.box('lit paint', u0, u1, v0, v1, f + 2.65, f + 3.1, c, 'b'); k.box('lamp', um - 0.35, um + 0.35, v0 + 0.4, v1 - 0.4, f + 2.62, f + 2.64, 0xffe3b4, 'nsewt', lit=True)
    for i in range(m): H.lamps.append((um, v0 + L * (i + 0.5) / m, f + 2.45, 2.6))
    for e, g in ((u0, -1), (u1, 1)):
        if g not in faces: continue
        q = round(L / 0.65)                                                                          # (a striped edge of cloth)
        for i in range(q): a, b = v0 + L * i / q, v0 + L * (i + 1) / q; k.face('lit render', [(e, a, f + 3.05), (e, b, f + 3.05), (e + g * 0.5, b, f + 2.68), (e + g * 0.5, a, f + 2.68)], c if i % 2 else 0xfaf4e8, (g, 0, 1.3))
        P = lambda x, o, e=e, g=g: (e - g * 0.45 + g * o, (v0 + v1) / 2 + x); goods(P, None, L - 0.6, high, n + (g > 0))
        if W in 'dg' or W == 'c' and (n + (g > 0)) % 2:                                                    # (its glass)
            for a, b in ((v0 + 0.2, v1 - 0.2),): k.face('clear', [(e - g * 0.05, a, high), (e - g * 0.05, b, high), (e - g * 0.2, b, high + 0.42), (e - g * 0.2, a, high + 0.42)], 0x9fb4b8, (g, 0, 0.3)); k.face('clear', [(e - g * 0.2, a, high + 0.42), (e - g * 0.2, b, high + 0.42), (e - g * 0.85, b, high + 0.42), (e - g * 0.85, a, high + 0.42)], 0x9fb4b8, (0, 0, 1))
        if W == 'g':                                                                                 # (sausages and hams on a rail)
            r = e - g * 1.0; k.bar('lit metal', (r, v0 + 0.1, f + 2.3), (r, v1 - 0.1, f + 2.3), 0.04, 0.04, STEEL_)
            for i in range(int(L / 0.55)):
                v = v0 + 0.55 * (i + 0.6)
                if (i // 6 + n) % 3 == 0: k.lathe('lit paint', r, v, [(0.01, f + 1.64), (0.14, f + 1.85), (0.03, f + 2.28)], 0xc97a62, 6, cap=False)
                else: [k.face('lit paint', [(r + g * 0.02 * e, v + 0.13 * z - 0.035, f + 2.3), (r + g * 0.02 * e, v + 0.13 * z + 0.035, f + 2.3), (r + g * 0.02 * e, v + 0.13 * z + 0.045, f + 1.72 + 0.05 * abs(z)), (r + g * 0.02 * e, v + 0.13 * z - 0.045, f + 1.72 + 0.05 * abs(z))], (0xb35f50, 0xcf8474)[(i // 6) % 2], (g * e, 0, 0)) for z in (-1, 0, 1) for e in (-1, 1)]
    post(um, (v0 + v1) / 2, (u1 - u0) / 2 + 0.06, L / 2 + 0.06, f + 3.0)
def cafe(u, v, n):
    f = F0; c = SEATS[n % len(SEATS)]; k.lathe('lit wood', u, v, [(0.32, f), (0.05, f + 0.06), (0.05, f + 0.73), (0.62, f + 0.73), (0.62, f + 0.78), (0.01, f + 0.785)], 0xc79a6b, 10, cap=False); k.lathe('lamp', u, v, [(0.05, f + 0.79), (0.05, f + 0.9), (0.01, f + 0.93)], 0xffdca0, 5)
    for a in (0.6, 2.2, 3.7, 5.3): p = (u + 0.98 * math.cos(a), v + 0.98 * math.sin(a)); k.lathe('lit paint', *p, [(0.2, f), (0.04, f + 0.04), (0.04, f + 0.42), (0.23, f + 0.43), (0.23, f + 0.49), (0.01, f + 0.5)], c, 8, cap=False)
    post(u, v, 0.95, 0.95, f + 0.9); H.lamps.append((u, v, f + 1.2, 0.5))
X = [(2.8, 5.5), (8.9, 11.4), (14.1, 15.25)] if MEAT else [(2.8, 5.85), (9.3, 12.3), (15.3, 17.95)]; Y = [(9.0, 24.0), (29.5, 51.0), (62.2, 84.0), (89.5, 104.0)] if MEAT else [(8.6, 24.4), (30.6, 45.9), (52.1, 67.8)]; n = 0
for s in (-1, 1):
    for i, (a, b) in enumerate(X):
        for v0, v1 in Y:
            n += 1; u0, u1 = sorted((s * a, s * b))
            if W == 'c' and i == 0: [cafe((u0 + u1) / 2 + 0.35 * (-1) ** j, v0 + 1.4 + 3.2 * j, n + j) for j in range(5)]
            else: island(u0, u1, v0, v1, n + i, (-1, 1) if i < 2 else (-s,))
for v0, v1 in zip(Y, Y[1:]):                                                     # (its trade in gilt letters over each cross street)
    v = v0[1] + 0.9; y = F0 + 5.0; w = width(WORD, 0.8) / 2 + 0.5; [k.bar('lit metal', (u, v, y + 1.1), (u, v, 21), 0.04, 0.04, FRAME) for u in (-w + 0.2, w - 0.2)]; k.box('lit paint', -w, w, v - 0.07, v + 0.07, y - 0.2, y + 1.1, 0xf6efe2, '')
    for g in (-1, 1): letters(k, line((-w, v + g * 0.08), (w, v + g * 0.08), (0, g)), w, y + 0.05, WORD, 0.8, 0xa9824a, 0.02, 'lit paint')
done(power=0.85)
