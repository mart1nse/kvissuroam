"""Inside Hämeenlinna Church (Louis Jean Desprez, 1798), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is hmlkirkko.py, whose
west and south doorways stand open at the same places.

What is known, from photographs and from what is written of it: the round hall under one shallow dome after the Pantheon in Rome, 24 m across, the cornice with its row of
small blocks at the dome's foot, the four arms that the enlargement of 1892 made of it, each under a round vault that cuts up into the dome; the recess in the east with
the golden altarpiece, its two pairs of columns and its pediment, the white altar on steps of dark wood, the half round where one kneels; the round white pulpit on the wall beside it, its door a niche; the tall
windows in deep white openings; the smooth white galleries; dark brown pews, a red carpet, a grey floor.
What is guessed: the exact depth of the galleries, the organ over the west door, the rows of pews. The aisles are 3.5 m wide for a car, and the altarpiece's picture is
fields of colour alone.
u: along its long axis to the east, v: to the south, 0 0 under the dome.
Run: /tmp/bv/bin/python tools/hel/blender/in_hmlkirkko.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
from hmlart import R as ART                                                 # noqa: E402

WALL_, DOME, WHITE_, RECESS, GOLD_, OAK_, PEW, RED, FLOOR_ = 0xd6d6cd, 0xb3b59d, 0xf1efe8, 0xece4b8, 0xc79a48, 0x4a3226, 0x4b3328, 0x72121b, 0x5d3d2b
AQUA, OLIVE, GILT, FRONT = 0xafcdca, 0xa07f3c, 0xc08a30, 0x9a5a35                          # (the arms' vaults and their end walls; the altarpiece's green and its gold; the organ gallery's wooden front)
FL, R, H0, RISE = -4.65, 12.0, 2.35, 6.6                                             # (the floor; the round hall, its dome's foot and rise)
ARMS = {'E': (0, 3.7, 3.7, 17.6), 'S': (90, 5.6, 4.2, 17.8), 'W': (180, 4.4, 4.2, 13.0), 'N': (270, 5.6, 4.2, 17.3)}          # (which way, half its width, its vault's rise, how far it goes)
a = math.radians(-20.9); O_ = (2630.6, 852.7); cr = lambda h: math.sqrt(169 - h * h)
out = [(-15.6, 2.95), (-15.6, 5.65), (-cr(5.65), 5.65), *[(13 * math.cos(math.radians(q)), 13 * math.sin(math.radians(q))) for q in (147, 138, 130)], (-6.95, cr(6.95)), (-6.95, 19.1), (6.95, 19.1), (6.95, cr(6.95)),
       *[(13 * math.cos(math.radians(q)), 13 * math.sin(math.radians(q))) for q in (50, 41, 32)], (cr(5.35), 5.35), (25.85, 5.35), (25.85, -5.35), (cr(5.35), -5.35), *[(13 * math.cos(math.radians(q)), 13 * math.sin(math.radians(q))) for q in (-32, -41, -50)],
       (6.95, -cr(6.95)), (6.95, -18.65), (-6.95, -18.65), (-6.95, -cr(6.95)), *[(13 * math.cos(math.radians(q)), 13 * math.sin(math.radians(q))) for q in (-130, -138, -147)], (-cr(5.65), -5.65), (-15.6, -5.65), (-15.6, -2.95), (-13.9, -2.95), (-13.9, 2.95)]
begin('hmlkirkko', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), out, FL, H0, FL + 2.98, 5.9, city='hml')
k = kit('in'); west = door('the west door', (-13.9, 0), 3.0, 2.6, FL + 2.96, g=FL); south = door('the south door', (0, 19.1), 3.0, 2.6, FL + 2.96, g=FL)
gate(west, None, OAK_, 0.9, dim(WALL_, 0.98)); gate(south, None, OAK_, 1.3, dim(WALL_, 0.98))
turn = lambda q: (lambda s, t: (s * math.cos(math.radians(q)) - t * math.sin(math.radians(q)), s * math.sin(math.radians(q)) + t * math.cos(math.radians(q))))          # (an arm's own s along it, t across)

# ---------------------------------------------------------------- the floor, the red carpet along the aisles
floor_ = lambda i, j: (FLOOR_, dim(FLOOR_, 1.07), dim(FLOOR_, 0.93))[(i * 3 + j * 5) % 3]; ring = [(R * math.cos(math.radians(q)), R * math.sin(math.radians(q))) for q in range(0, 360, 6)]
hall(unary_union([Polygon(ring), box(0, -3.7, 17.6, 3.7), box(-5.6, 0, 5.6, 17.8), box(-13.0, -4.4, 0, 4.4), box(-5.6, -17.3, 5.6, 0), box(-13.9, -1.5, -12.9, 1.5), box(-1.5, 17.7, 1.5, 19.1)]), 'lit wood', col=floor_, ceil=None, size=1.3, cy=8.0); [shine(b_, 8.0, k=0.24, blur=8) for b_ in ((-12.0, -10.9, 12.0, 10.9),)]
def carpet(u0, v0, u1, v1, y=FL + 0.012):
    n = max(1, round(max(u1 - u0, v1 - v0) / 2))
    for i in range(n):
        p, q = i / n, (i + 1) / n; A, B = ((u0 + (u1 - u0) * p, v0), (u0 + (u1 - u0) * q, v1)) if u1 - u0 > v1 - v0 else ((u0, v0 + (v1 - v0) * p), (u1, v0 + (v1 - v0) * q))
        k.face('lit render', [(A[0], A[1], y), (B[0], A[1], y), (B[0], B[1], y), (A[0], B[1], y)], RED, (0, 0, 1))
halls.parts.hold(0.2); carpet(-12.6, -0.85, 8.6, 0.85); carpet(-0.85, 0.85, 0.85, 17.2); carpet(-0.85, -16.8, 0.85, -0.85); halls.parts.hold(1.0)

# ---------------------------------------------------------------- the dome, and the arms' vaults that cut up into it
dome_ = lambda p: H0 + RISE * math.sqrt(max(0.0, 1 - (p / R) ** 2)); fan = []
for q, w, h, L in ARMS.values():
    p0 = math.degrees(math.asin(w / R)); T = turn(q); A = [p0 * math.sin(math.pi / 2 * i / 7) for i in range(-7, 8)]                        # (closer together where the edge is steep)
    b = [math.sqrt((RISE ** 2 - h ** 2) / (RISE ** 2 / R ** 2 - h ** 2 * math.sin(math.radians(p)) ** 2 / w ** 2)) for p in A]; fan += [(q + p, r) for p, r in zip(A, b)]
    S = [(r * math.cos(math.radians(p)), r * math.sin(math.radians(p))) for p, r in zip(A, b)]; hy = lambda t: H0 + h * math.sqrt(max(0.0, 1 - (t / w) ** 2)); C = RECESS if w < 4 else AQUA
    for (s0, t0), (s1, t1) in zip(S, S[1:]):
        n = max(1, round((L - s0) / 2.4)); y0, y1 = hy(t0), hy(t1); m = (t0 + t1) / 2
        for i in range(n): f, g = i / n, (i + 1) / n; k.face('lit render', [(*T(s0 + (L - s0) * f, t0), y0), (*T(s0 + (L - s0) * g, t0), y0), (*T(s1 + (L - s1) * g, t1), y1), (*T(s1 + (L - s1) * f, t1), y1)], C, (*T(0, -m), -w))
E_ = {n: math.degrees(math.asin(v[1] / R)) for n, v in ARMS.items()}; QUART = [(E_['E'], 90 - E_['S'], 41.0), (90 + E_['S'], 180 - E_['W'], 138.3), (180 + E_['W'], 270 - E_['N'], 221.7), (270 + E_['N'], 360 - E_['E'], 319.0)]
for a0, a1, m in QUART: fan += [(a0 + (a1 - a0) * i / 7, R) for i in range(1, 7)]
fan = sorted((q % 360, r) for q, r in fan); fan.append((fan[0][0] + 360, fan[0][1])); M_ = 8
for (q0, r0), (q1, r1) in zip(fan, fan[1:]):
    if q1 - q0 < 1e-6: continue
    P = lambda q, r: (r * math.cos(math.radians(q)), r * math.sin(math.radians(q)), dome_(r)); c = math.radians((q0 + q1) / 2)
    for j in range(M_):
        e0, e1 = math.sin(math.pi / 2 * j / M_), math.sin(math.pi / 2 * (j + 1) / M_); F = [P(q0, r0 * e1), P(q1, r1 * e1), P(q1, r1 * e0), P(q0, r0 * e0)]; k.face('lit render', F if j else F[:3], DOME, (-math.cos(c) * 0.4, -math.sin(c) * 0.4, -1))

# ---------------------------------------------------------------- the round wall between the arms: its cornice, a tall window in the middle of each quarter
TALL = lambda s: arch(s, 2.7, FL + 1.1, FL + 4.6, 1.35)
def cornice(l, deep=0.24, blocks=True):
    l.block(k, 'lit render', -0.03, l.L + 0.03, 0, deep, H0 - 0.16, H0, WHITE_, 'iaz'); l.block(k, 'lit render', -0.02, l.L + 0.02, 0, deep * 0.55, H0 - 0.26, H0 - 0.16, WHITE_, 'iaztb'); l.block(k, 'lit render', -0.02, l.L + 0.02, 0, 0.05, H0 - 0.62, H0 - 0.5, WHITE_, 'iazt')
    n = max(1, round(l.L / 0.6))
    for i in range(n if blocks else 0): s = l.L * (i + 0.5) / n; l.block(k, 'lit render', s - 0.14, s + 0.14, 0, deep * 0.9, H0 - 0.4, H0 - 0.2, WHITE_, 'it')
def pane(l, w, glow=0.9):
    """A tall window: black steel, milky glass that shows the trees green, a white niche that narrows to it, flowers on its sill."""
    a0, b0, a1, b1 = w.bounds; c = (a0 + a1) / 2; g = arch(c, 1.8, FL + 1.6, FL + 4.65, 0.9); splay(k, l, w, g, 0.75, WHITE_, bars=(3, 6), bar=0x2b2a2a, tone=(0xc9dcae, 0xf1f2de), thick=0.04, glow=glow); l.block(k, 'lit render', c - 0.92, c + 0.92, -0.87, -0.8, FL + 3.2, FL + 3.29, 0x2b2a2a, '')
    k.lathe('lit render', *l.p(c + 0.4, -0.35), [(0.05, b0 + 0.14), (0.08, b0 + 0.22), (0.06, b0 + 0.32)], 0xe9ece8, 8, cap=False); [k.lathe('lit render', *l.p(c + 0.4 + 0.11 * math.cos(q * 1.57), -0.35 + 0.09 * math.sin(q * 1.57)), [(0.0, b0 + 0.3), (0.09, b0 + 0.42), (0.0, b0 + 0.54)], (0xc76a96, 0x5e7a4c, 0xb9587a, 0x6f8a56)[q], 6, cap=False) for q in range(4)]
def fence(P, top=H0):
    for p, q in zip(P, P[1:]): both(p, q, (-(p[0] + q[0]), -(p[1] + q[1])), top)
for a0, a1, m in QUART:
    K_ = [a0, (a0 + m - 7.2) / 2, m - 7.2, m + 7.2, (a1 + m + 7.2) / 2, a1]
    for i, (p, q) in enumerate(zip(K_, K_[1:])):
        l = bow(0, 0, R, p, q, 1)[0]; s = sheet(0, l.L, FL, H0); w = TALL(l.L / 2) if i == 2 else None
        face(k, 'lit render', l, s.difference(w) if w else s, 2.3, WALL_); cornice(l); l.block(k, 'lit render', -0.01, l.L + 0.01, 0, 0.05, FL, FL + 0.22, dim(WALL_, 0.86), 'iaz')
        if w: pane(l, w)
        # (a cut circle's edge stands a little inside the dome's round foot)
        k.face('lit render', [l.P(0, 0, H0), l.P(l.L, 0, H0), l.P(l.L / 2, -(R - math.sqrt(R * R - l.L ** 2 / 4)), H0)], WHITE_, (0, 0, -1))
        u, v = l.p(l.L / 2, 0.5)
        if i in (0, 1, 3, 4): H.lamps.append((u, v, H0 + 0.6, 1.5)); l.block(k, 'lit metal', l.L / 2 - 0.08, l.L / 2 + 0.08, 0.05, 0.2, H0, H0 + 0.14, GOLD_, 'b'); l.block(k, 'lamp', l.L / 2 - 0.05, l.L / 2 + 0.05, 0.08, 0.17, H0 + 0.14, H0 + 0.2, WAX, 'b', True)
    fence([(R * math.cos(math.radians(q)), R * math.sin(math.radians(q))) for q in (a0, m - 9, m + 9, a1)])

# ---------------------------------------------------------------- the arms' walls and ends
def aqua(l, s, w, C=AQUA): face(k, 'lit render', l, s.intersection(box(-1, H0, 2 * w + 1, H0 + 9)), 2.3, C); return s.intersection(box(-1, FL - 2, 2 * w + 1, H0))
def end_wall(q, w, h, L, cut=None):
    T = turn(q); l = Line(T(L, -w), T(L, w), T(-1, 0)); return l, unary_union([sheet(0, 2 * w, FL, H0), lune(0, 2 * w, H0, h, 14)])
for n, (q, w, h, L) in ARMS.items():
    T = turn(q); s0 = math.sqrt(R * R - w * w); C = WHITE_ if n == 'E' else WALL_
    for g in (-1, 1):
        l = Line(T(s0, g * w), T(L, g * w), T(0, -g)); s = sheet(0, l.L, FL, H0); W_ = TALL({'S': 14.99, 'N': 14.77}[n] - s0) if n in 'SN' else None
        face(k, 'lit render', l, s.difference(W_) if W_ else s, 2.3, C); cornice(l, 0.16 if n != 'E' else 0.1, n in 'SN')
        if W_: pane(l, W_, 1.6)
    l, s = end_wall(q, w, h, L)
    if n in 'SN':
        half = arch(w, 3.0, FL + 7.15, FL + 7.2, 1.45); s = s.difference(half)
        if n == 'S': s = s.difference(sheet(w - 1.5, w + 1.5, FL - 1, FL + 2.96))
        face(k, 'lit render', l, aqua(l, s, w), 2.3, C); window(k, l, half, 0.6, dim(AQUA, 1.05), bars=(6, 2), bar=0x2b2a2a, tone=(0xc9dcae, 0xf1f2de), thick=0.045, glow=1.2)
    elif n == 'W': g = disc(w, H0 + 2.35, 0.72, 24); window(k, l, g, 0.45, WHITE_, bars=(1, 1), tone=(0xf4f8f4, 0xffffff), glow=2.6); face(k, 'lit render', l, aqua(l, s.difference(sheet(w - 1.5, w + 1.5, FL - 1, FL + 2.96)).difference(g), w), 2.3, C)
    else: face(k, 'lit render', l, aqua(l, s, w, 0xd9e2c6), 2.0, WHITE_)
    d = 1.5 if n in 'SW' else 0; e = {'S': 19.1, 'W': 13.9}.get(n, L)
    for g in (-1, 1): both(T(s0, g * w), T(L, g * w), T(0, 1), H0); both(T(L, g * w), T(L, g * d), T(1, 0), H0)
    if d: [both(T(L, g * d), T(e - 0.05, g * d), T(0, 1), H0) for g in (-1, 1)]

# ---------------------------------------------------------------- the smooth white galleries in three of them, the organ over the west door
GY, GT = FL + 3.35, FL + 4.55
for n, s0 in (('S', 11.1), ('N', 11.1), ('W', 10.4)):
    q, w, h, L = ARMS[n]; T = turn(q); l = Line(T(s0, -w), T(s0, w), T(-1, 0)); m = 6
    l.block(k, 'lit wood' if n == 'N' else 'lit render', -0.02, 2 * w + 0.02, -0.14, 0.0, GY, GT, FRONT if n == 'N' else WHITE_, 'az'); l.block(k, 'lit render', 0, 2 * w, -0.17, 0.04, GT, GT + 0.05, WHITE_, 'az'); [l.block(k, 'lit wood', 2 * w * (i + 0.5) / 7 - 0.72, 2 * w * (i + 0.5) / 7 + 0.72, 0.0, 0.03, GY + 0.12, GT - 0.12, dim(FRONT, 1.08), 'i') for i in range(7 if n == 'N' else 0)]
    for i in range(m):
        t0, t1 = -w + 2 * w * i / m, -w + 2 * w * (i + 1) / m; F = lambda y: [(*T(s0 + 0.14, t0), y), (*T(L, t0), y), (*T(L, t1), y), (*T(s0 + 0.14, t1), y)]
        k.face('lit render', F(GY), WHITE_, (0, 0, -1)); k.face('lit wood', F(GY + 0.3), dim(PEW, 1.5), (0, 0, 1))
    for t in ((-3.4, 3.4) if n != 'W' else (-3.0, 3.0)): globes(k, *T((s0 + L) / 2, t), GY - 0.3, GY, 0.16, 1, power=1.7, col=0xfff0d6)
    H.lamps.append((*T(s0 + 0.9, 0), GT + 1.4, 1.6))
    if n == 'S':
        for r in range(3):                                            # (benches up there, a step higher each)
            z = Line(T(s0 + 1.5 + 1.5 * r, -w + 0.4), T(s0 + 1.5 + 1.5 * r, w - 0.4), T(-1, 0)); z.block(k, 'lit wood', 0, z.L, -0.24, -0.16, GY + 0.3, GY + 1.3 + 0.25 * r, PEW, 'b')
q, w, h, L = ARMS['N']; T = turn(q); l = Line(T(13.6, -w), T(13.6, w), T(-1, 0)); OY = GY + 0.3; OC = 0x8f6a45          # (the organ, of our own time: towers of copper pipes to both sides of cases of pale wood, their upper ends stepped)
for x, y0, y1, w_ in ((0, OY, OY + 1.5, 2.6), (0, OY + 2.55, OY + 3.7, 1.5), (-1.25, OY + 1.9, OY + 3.3, 0.8), (1.25, OY + 1.9, OY + 3.3, 0.8)):
    l.block(k, 'lit wood', w + x - w_ / 2, w + x + w_ / 2, -0.7, 0.0, y0, y1, 0xc2a45a, 'b'); z = max(4, round(w_ / 0.11))
    if y0 > OY: [k.lathe('lit metal', *l.p(w + x - w_ / 2 + 0.09 + (w_ - 0.18) * i / (z - 1), 0.04), [(0.012, y0 + 0.1), (0.042, y0 + 0.24), (0.042, y1 - 0.1 - 0.25 * abs(2 * i / (z - 1) - 1))], 0xdcdcd6, 6, cap=False) for i in range(z)]
for e in (-1, 1):
    for i in range(5): x = w + e * (1.95 + 0.27 * i); k.lathe('lit metal', *l.p(x, -0.25), [(0.03, OY), (0.115, OY + 0.35), (0.115, OY + (3.9, 4.25, 4.0, 3.6, 3.1)[i])], (0x9a5136, 0x8c4a33)[i % 2], 8, cap=False)
H.lamps.append((*T(10.6, 0), H0 + 0.9, 2.6)); H.lamps.append((-9.6, 0, H0 + 0.9, 1.6))

# ---------------------------------------------------------------- the altar: red steps, the white table, the golden altarpiece
dais(k, unary_union([box(9.1, -4.6, 11.45, 4.6), box(11.4, -3.7, 17.6, 3.7)]).intersection(unary_union([Polygon(ring).buffer(-0.1), box(11.3, -3.7, 17.6, 3.7)])), FL, FL + 0.45, FLOOR_, 'lit wood', 3, 0.36, size=1.5)
CU, RK = 13.4, 3.3; parts.hold(0.4); tiles(k, 'lit render', unary_union([Point(CU, 0).buffer(RK - 0.5, 14).intersection(box(9, -4, CU, 4)), box(CU, 0.5 - RK, 17.55, RK - 0.5)]), FL + 0.47, 1.2, 0x8c3a34, 1); parts.hold(1.0)
for b_ in bow(CU, 0, RK, 100, 260, 20):                                      # (where one kneels)
    s0, s1 = -0.01, b_.L + 0.01; q = 1 if b_.n[0] < 0 else -1; b_.block(k, 'lit wood', s0, s1, min(0, q * -0.45), max(0, q * -0.45), FL + 0.45, FL + 0.6, 0x3d281d, 'baz'); b_.block(k, 'lit render', s0, s1, min(0, q * -0.42), max(0, q * -0.42), FL + 0.6, FL + 0.74, RED, 'baz')
for b_ in bow(CU, 0, RK - 0.62, 100, 260, 20): b_.block(k, 'lit render', -0.01, b_.L + 0.01, -0.05, 0.05, FL + 0.95, FL + 1.32, WHITE_, 'az')
for q in range(100, 261, 20): k.lathe('lit metal', CU + (RK - 0.62) * math.cos(math.radians(q)), (RK - 0.62) * math.sin(math.radians(q)), [(0.025, FL + 0.46), (0.025, FL + 0.96)], WHITE_, 6, cap=False)
fu, fv = 10.6, 3.75; k.lathe('lit render', fu, fv, [(0.27, FL + 0.45), (0.27, FL + 0.5), (0.18, FL + 0.52), (0.18, FL + 1.36), (0.0, FL + 1.36)], WHITE_, 14, cap=False); k.lathe('lit metal', fu, fv, [(0.17, FL + 1.36), (0.17, FL + 1.41), (0.31, FL + 1.43), (0.31, FL + 1.55), (0.0, FL + 1.52)], 0xc9ccd0, 14, cap=False)          # (the font, a tall candle by it)
k.box('lit metal', fu + 0.62, fu + 0.98, fv - 0.18, fv + 0.18, FL + 0.45, FL + 0.48, 0x232326); k.lathe('lit render', fu + 0.8, fv, [(0.07, FL + 0.48), (0.07, FL + 1.55), (0.0, FL + 1.56)], WHITE_, 10, cap=False); k.box('lamp', fu + 0.78, fu + 0.82, fv - 0.02, fv + 0.02, FL + 1.56, FL + 1.64, WAX, '', True)
FC = FL + 0.45; l = Line((17.6, -3.7), (17.6, 3.7), (-1, 0)); c = 3.7; o = 0.25
l.block(k, 'lit wood', c - 2.5, c + 2.5, 0, 2.6, FC, FC + 0.32, FLOOR_, 'ib'); l.block(k, 'lit wood', c - 2.1, c + 2.1, 0, 2.3, FC + 0.32, FC + 0.5, FLOOR_, 'ib'); y = FC + 0.5
l.block(k, 'lit render', c - 1.95, c + 1.95, 1.2, 2.1, y, y + 0.88, 0xdcd8cc, 'b'); [k.bar('lit render', l.P(c + e * (0.9 + 0.09 * i), 2.105, y + 0.05), l.P(c + e * (0.35 + 0.16 * i), 2.105, y + 0.84), 0.016, 0.008, 0x9b978e) for e in (-1, 1) for i in range(7)]; l.block(k, 'lit render', c - 2.05, c + 2.05, 1.12, 2.18, y + 0.88, y + 0.97, WHITE_)
for t in (-1.7, -1.3, 1.3, 1.7): l.block(k, 'lit metal', c + t - 0.035, c + t + 0.035, 1.5, 1.57, y + 0.97, y + 1.35, GOLD_, 'b'); l.block(k, 'lamp', c + t - 0.025, c + t + 0.025, 1.51, 1.56, y + 1.35, y + 1.58, WAX, 'b', True)
l.block(k, 'lit metal', c - 0.035, c + 0.035, 1.5, 1.57, y + 0.97, y + 1.75, GOLD_, 'b'); l.block(k, 'lit metal', c - 0.2, c + 0.2, 1.51, 1.56, y + 1.45, y + 1.52, GOLD_)
for t in (-1.0, 1.0): halls.leaves(k, *l.p(c + t, 1.55), y + 0.97, 0.5, 9)
B0 = y + 0.98; B1 = B0 + 3.9; GD = dim(OLIVE, 0.86)                                 # (its foot, the head of its columns)
l.block(k, 'lit render', c - 1.75, c + 1.75, 0, 0.62, y, B0, OLIVE, 'ib'); l.block(k, 'lit metal', c - 1.8, c + 1.8, 0.0, 0.66, B0 - 0.09, B0, GILT, 'i'); l.block(k, 'lit metal', c - 1.8, c + 1.8, 0.0, 0.66, y, y + 0.1, GILT, 'ib'); l.block(k, 'lit render', c - 1.6, c + 1.6, 0.6, 0.68, y + 0.25, B0 - 0.2, GD, 'i')
face(k, 'lit render', l, sheet(c - 1.62, c + 1.62, B0, B1).difference(arch(c, 1.74, B0 + 0.22, B1 - 0.2, 0.001)), 1.6, GD, o); PI = sheet(c - 0.85, c + 0.85, B0 + 0.22, B1 - 0.2); painted(k, 'hml', ART['angel'], l, PI, o + 0.04, 9); band(k, l, PI, 0.13, GILT, o + 0.02, 0.14, 'lit render', False)
H.lamps.append((*l.p(c, 1.6), B1 + 0.4, 0.9))
for e in (-1, 1):
    l.block(k, 'lit render', min(c + e * 1.0, c + e * 1.75), max(c + e * 1.0, c + e * 1.75), 0, o + 0.02, B0, B1, OLIVE, 'itb')
    for t in (1.14, 1.55): k.lathe('lit render', *l.p(c + e * t, 0.46), [(0.16, B0), (0.16, B0 + 0.12), (0.125, B0 + 0.18), (0.12, B0 + 1.4), (0.105, B1 - 0.28), (0.12, B1 - 0.24), (0.17, B1 - 0.06), (0.17, B1)], OLIVE, 10, cap=False); [k.lathe('lit metal', *l.p(c + e * t, 0.46), [(0.13, B1 - 0.36), (0.13, B1 - 0.26), (0.19, B1 - 0.05), (0.19, B1)], GILT, 10, cap=False) for t in (1.14, 1.55)]; [k.lathe('lit render', *l.p(c + e * t, 0.46), [(0.17, B0 + 0.1), (0.175, B0 + 0.15), (0.14, B0 + 0.2)], GILT, 10, cap=False) for t in (1.14, 1.55)]
l.block(k, 'lit render', c - 1.78, c + 1.78, 0, 0.66, B1, B1 + 0.2, OLIVE, 'i'); l.block(k, 'lit render', c - 1.72, c + 1.72, 0, 0.56, B1 + 0.2, B1 + 0.48, GD, 'itb'); l.block(k, 'lit metal', c - 1.95, c + 1.95, 0, 0.82, B1 + 0.48, B1 + 0.62, GOLD_, 'i')
for i in range(15): t = -1.6 + 3.2 * i / 14; l.block(k, 'lit metal', c + t - 0.05, c + t + 0.05, 0.56, 0.7, B1 + 0.36, B1 + 0.48, GOLD_, 'it')
TRI = Polygon([(c - 1.95, B1 + 0.62), (c, B1 + 1.52), (c + 1.95, B1 + 0.62)]); face(k, 'lit render', l, TRI, 1.6, GD, 0.5); face(k, 'lit metal', l, disc(c, B1 + 0.98, 0.2, 12), 1, 0xe7c987, 0.56)
for e in (-1, 1): k.bar('lit metal', l.P(c + e * 1.98, 0.66, B1 + 0.66), l.P(c, 0.66, B1 + 1.56), 0.32, 0.16, GOLD_); k.lathe('lit metal', *l.p(c + e * 1.8, 0.5), [(0.06, B1 + 0.62), (0.13, B1 + 0.8), (0.05, B1 + 0.95), (0.0, B1 + 1.08)], GOLD_, 8, cap=False)
k.lathe('lit metal', *l.p(c, 0.5), [(0.08, B1 + 1.5), (0.18, B1 + 1.72), (0.07, B1 + 1.9), (0.0, B1 + 2.05)], GOLD_, 8, cap=False)
H.lamps.append((13.2, 0, FC + 4.6, 5.0)); H.lamps.append((14.6, -2.6, FC + 2.8, 1.6)); H.lamps.append((14.6, 2.6, FC + 2.8, 1.6))

# ---------------------------------------------------------------- the white pulpit on the wall to the left of it, a grand piano under it
u, v = 11.45 * math.cos(math.radians(-24.5)), 11.45 * math.sin(math.radians(-24.5)); k.lathe('lit render', u, v, [(0.0, FL + 2.1), (0.5, FL + 2.12), (0.98, FL + 2.35), (1.0, FL + 3.55), (0.93, FL + 3.58), (0.93, FL + 2.6)], WHITE_, 20, cap=False)
l = bow(0, 0, R, -29.5, -19.5, 1)[0]; face(k, 'lit render', l, arch(l.L / 2, 0.8, FL + 3.6, FL + 4.5, 0.4), 1, 0x77706a, 0.04); band(k, l, arch(l.L / 2, 0.8, FL + 3.6, FL + 4.5, 0.4), 0.07, WHITE_, 0.02, 0.04); H.lamps.append((u - 1.5, v + 0.4, FL + 4.7, 0.8))
z = Line((u - 0.96, v - 0.42), (u - 0.78, v + 0.62), (-1, 0.2)); m = z.L / 2; z.block(k, 'lit render', m - 0.32, m + 0.32, 0.02, 0.06, FL + 2.75, FL + 3.68, 0x9d9a94, ''); [k.bar('lit render', z.P(m + 0.3 - 0.06 * i, 0.065, FL + 2.8 + 0.05 * i), z.P(m - 0.3 + 0.06 * i, 0.065, FL + 2.8 + 0.05 * i), 0.014, 0.006, 0xd9d6ce) for i in range(5)]; [k.bar('lit render', z.P(m + 0.3 - 0.06 * i, 0.065, FL + 3.63 - 0.05 * i), z.P(m - 0.3 + 0.06 * i, 0.065, FL + 3.63 - 0.05 * i), 0.014, 0.006, 0xd9d6ce) for i in range(5)]
for q in (-32.5, 27.0): z = bow(0, 0, R, q - 1, q + 1, 1)[0]; z.block(k, 'lit render', z.L / 2 - 0.07, z.L / 2 + 0.07, 0.08, 0.24, FL + 2.2, FL + 3.7, 0xc9c8c2, 'i')
k.box('lit wood', 7.4, 9.0, -8.6, -7.2, FL + 0.7, FL + 1.02, 0x1f1a1a); k.box('lit wood', 7.0, 7.4, -8.5, -7.3, FL + 0.66, FL + 0.8, 0x1f1a1a); [k.box('lit wood', a_, a_ + 0.1, b_, b_ + 0.1, FL, FL + 0.7, 0x1f1a1a, 'tb') for a_, b_ in ((7.4, -8.6), (7.4, -7.3), (8.8, -8.0))]; post(8.0, -7.9, 1.05, 0.8, FL + 1.2)

# ---------------------------------------------------------------- the pews: they look to the altar, those in the side arms to the middle
for u0, u1, rim in ((-9.6, -7.4, 10.9), (-7.4, -5.3, 10.9), (-5.3, -3.1, 10.6), (2.9, 5.0, 10.6), (5.0, 7.0, 10.6)):
    far = math.sqrt(rim * rim - max(u0 * u0, u1 * u1))
    if -6 < u0 and u1 < 6: far = min(far, 9.6)
    for g in (-1, 1):
        if u0 > 4 and g < 0: far = min(far, 6.6)
        pews(k, u0, u1, min(g * 1.8, g * far), max(g * 1.8, g * far), (1, 0), 1.02, PEW, ends=dim(PEW, 0.8))
for g in (-1, 1):
    for t in (-1, 1): pews(k, min(t * 1.85, t * 5.2), max(t * 1.85, t * 5.2), *((11.4, 16.4) if g > 0 else (-16.2, -11.2)), (0, -g), 1.0, PEW, ends=dim(PEW, 0.8))
H.bright = 0.4; end(power=1.0, sky=(0.44, 0.48, 0.58))
