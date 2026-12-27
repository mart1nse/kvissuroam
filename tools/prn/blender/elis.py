"""St Elizabeth's church in Pärnu (1744 to 1747, its wing of 1893): whole, with its rooms one drives into. Run: <venv python> tools/prn/blender/elis.py

From outside: the city's survey (its walls, eaves and ridges), the Land Board's slanted air photographs of 2023 and 2024 (the west front, the tower and its spire,
which the survey has not, each window) and street photographs. The two doors are where they are: the west portal under the tower and the deep one in the
north wall under its third window; both are a metre wider than in life. Inside: no plan was found. A white hall under a wooden vault, the organ loft over the west door,
the altar in the east end and the wing's own pews are what such a church has; where each thing stands is made up, with ways left for a car."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

RED, FOOT, OCHRE, CREAM, WHITE_, HELM, FRAME = 0xc47a68, 0xb0695c, 0xe2ba78, 0xeedcbc, 0xf5f1e9, 0xb25a52, 0x7d4234
OUT = [(0.0, 0.0), (26.7, 0.0), (32.3, 4.2), (32.25, 12.2), (27.2, 16.6), (25.65, 16.7), (25.6, 35.05), (9.75, 34.95), (9.8, 16.7), (-0.1, 16.65)]
Y, EAVE, RIDGE, BELT, MID = 4.55, 16.6, 25.4, 7.1, 8.35                   # (the floor, the eaves, the ridges; the belt over the plinth; the nave's middle)
begin('elis', (2934.2, 2203.8), (2960.8, 2201.5), OUT, Y, 13.2, 7.6, EAVE, city='prn')
thick(1.1)
side = lambda u, v: front(u, v, H.F)
N, NE, EE, SE, NOOK, WE, WS, WW, S, W = (side(*q) for q in ((13, 0), (29.5, 2.1), (32.3, 8), (29.7, 14.4), (26.4, 16.65), (25.6, 26), (17, 35), (9.8, 26), (5, 16.7), (0, 8)))
at = lambda l, u, v: l.at(u, v)

# ---------------------------------------------------------------- the doors and the windows
west = gate('west portal', W, at(W, 0, MID + 0.1), 3.0, 3.5, 0.75, far=2.4, wood=0x5b4338, trim=None, wall=WHITE_)
north = gate('north door', N, at(N, 17.1, 0), 2.8, 2.45, 0.22, far=2.0, wood=0x5b4338, trim=None, fan=False)
tall = lambda l, u, v, w=2.35, y0=BELT + 0.15, y1=13.0: Op(l.at(u, v), w, y0, y1)
OPS = {id(l): [] for l in H.F}
for l, col, spots_ in ((N, RED, ((4.7, 0), (10.9, 0), (17.1, 0), (23.2, 0))), (NE, RED, ((29.5, 2.1),)), (EE, RED, ((32.3, 8.2),)), (SE, RED, ((29.7, 14.4),)), (S, OCHRE, ((4.9, 16.7),)),
                       (WW, OCHRE, ((9.8, 19.6), (9.8, 25.4), (9.8, 31.2))), (WE, OCHRE, ((25.6, 24.5), (25.6, 30.6)))):
    for u, v in spots_: o = tall(l, u, v, 2.1 if l in (EE, NE, SE) else 2.35); OPS[id(l)].append(o); window(l, o, col, frame=FRAME, trim=WHITE_, across=4, rows=0.6, sill=False)
for v in (3.55, 13.2): o = Op(at(W, 0, v), 1.9, 8.5, 12.9); OPS[id(W)].append(o); window(W, o, CREAM, frame=0x8d9aa6, trim=WHITE_, across=4, rows=0.55)
o = Op(at(W, 0, MID + 0.1), 1.7, 9.7, 12.3); loft_ = [o]; window(W, o, CREAM, frame=0x8d9aa6, trim=WHITE_, across=4, rows=0.5, seen=False)
rose = Op(at(WS, 17.6, 35), 2.5, 9.2, 11.7, 'disc'); window(WS, rose, OCHRE, frame=WHITE_, trim=WHITE_, across=1, rows=9, sill=False, band=0.4)
for i in range(6): a = math.pi * i / 6; kit('shell').bar('paint', WS.P(rose.s - 1.2 * math.cos(a), -0.24, 10.45 - 1.2 * math.sin(a)), WS.P(rose.s + 1.2 * math.cos(a), -0.24, 10.45 + 1.2 * math.sin(a)), 0.07, 0.07, WHITE_)
eyes = [Op(rose.s + d, 0.95, y, y + 0.95, 'disc') for d, y in ((-2.3, 16.9), (2.3, 16.9), (0, 21.0))]
for o in eyes: window(WS, o, OCHRE, frame=WHITE_, trim=WHITE_, across=2, rows=0.48, sill=False, seen=False, band=0.22)
low = [Op(at(WW, 9.8, v + d), 0.75, 5.35, 6.5) for v in (19.6, 25.4, 31.2) for d in (-0.75, 0.75)]
for o in low: window(WW, o, FOOT, frame=FRAME, trim=WHITE_, across=2, rows=0.5, band=0.14, seen=False, sill=False)

# ---------------------------------------------------------------- the walls outside
G = 3.6                                                                   # (under the ground)
for l in (N, NE, EE, SE, NOOK): face(l, OPS[id(l)] + ([north] if l is N else []), G, EAVE, [(G, FOOT), (BELT, RED)])
face(S, OPS[id(S)], G, EAVE, [(G, FOOT), (BELT, 0xd99a63)])
face(WW, OPS[id(WW)] + low, G, EAVE, [(G, FOOT), (BELT, OCHRE)]); face(WE, OPS[id(WE)], G, EAVE, [(G, 0xd8ad6c), (BELT, OCHRE)])
for l in (N, NE, EE, SE, NOOK, S, WW, WE):
    course(l, BELT - 0.12, [(0.07, 0.16)], WHITE_); course(l, EAVE - 0.62, [(0.08, 0.16), (0.16, 0.16), (0.3, 0.2)], 0x8d5a4e if l in (N, NE, EE, SE) else WHITE_)
for l, e in ((N, 1), (NE, 0), (NE, 1), (EE, 0), (EE, 1), (SE, 0), (N, 0)):
    s, way = (0.0, 1) if e == 0 else (l.L, -1); quoins(l, s, way, BELT + 0.1, EAVE - 0.65, WHITE_)
for l, s, way in ((WS, 0, 1), (WS, WS.L, -1)): quoins(l, s, way, BELT + 0.1, EAVE, WHITE_)
m = at(WS, 17.65, 35); gable = [(0, EAVE + 0.5), (m, RIDGE + 0.75), (WS.L, EAVE + 0.5)]
face(WS, [rose, *eyes], G, gable, [(G, 0xd8ad6c), (BELT, OCHRE)]); course(WS, BELT - 0.12, [(0.07, 0.16)], WHITE_); course(WS, EAVE + 0.1, [(0.1, 0.18), (0.2, 0.14)], WHITE_)
k = kit('shell')
sheet(k, 'concrete', WS, Polygon([(0, EAVE), (WS.L, EAVE)] + gable[::-1]), OCHRE, -0.5, True, 5)
for a, b in zip(gable, gable[1:]): k.face('concrete', [WS.P(a[0], 0.12, a[1]), WS.P(b[0], 0.12, b[1]), WS.P(b[0], -0.55, b[1]), WS.P(a[0], -0.55, a[1])], WHITE_, (0, 0, 1)); k.face('concrete', [WS.P(a[0], 0.12, a[1]), WS.P(b[0], 0.12, b[1]), WS.P(b[0], 0.12, b[1] - 0.35), WS.P(a[0], 0.12, a[1] - 0.35)], WHITE_, WS.N)

# the west front: cream below, a white attic, two sweeps up to the tower
c = at(W, 0, MID + 0.1); HW, TOP = 3.2, 26.3
sweep = [(0.0, 17.3), (0.75, 17.3), (1.7, 17.9), (2.8, 18.9), (3.8, 20.3), (4.5, 21.9), (4.95, 23.6), (c - HW, 24.6), (c - HW, TOP)]; sweep += [(2 * c - s, y) for s, y in sweep[::-1]]; sweep[-1] = (W.L, 17.3)
shutters = [Op(c, 1.0, 18.2, 20.2), Op(c, 1.0, 22.6, 24.6)]
face(W, OPS[id(W)] + loft_ + [west] + shutters, G, sweep, [(G, 0xe2cba6), (5.5, CREAM), (14.4, WHITE_)], size=3.4)
for o in shutters: edge(k, 'concrete', W, o.pts(), 0, -0.25, WHITE_); sheet(k, 'boards', W, o.poly(), HELM, -0.22, size=9); W.block(k, 'concrete', o.s - 0.7, o.s + 0.7, 0, 0.12, o.y0 - 0.14, o.y0, WHITE_, 'i')
course(W, 14.3, [(0.1, 0.14), (0.2, 0.12), (0.32, 0.14)], WHITE_); course(W, 16.85, [(0.12, 0.14), (0.26, 0.12), (0.36, 0.1)], WHITE_); W.block(k, 'metal', 0, W.L, 0, 0.4, 17.21, 17.25, HELM, 'i'); W.block(k, 'metal', 0, W.L, 0, 0.36, 14.7, 14.74, HELM, 'i')
back = Polygon([(0, 16), (W.L, 16)] + sweep[::-1]).difference(box(c - HW, 0, c + HW, 40))
sheet(k, 'concrete', W, back, WHITE_, -0.6, True, 4)
for a, b in zip(sweep, sweep[1:]):
    if abs(a[0] - b[0]) > 0.02 and b[1] < TOP or a[1] < TOP - 0.1 and abs(a[0] - b[0]) > 0.02: k.face('metal', [W.P(a[0], 0.14, a[1]), W.P(b[0], 0.14, b[1]), W.P(b[0], -0.64, b[1]), W.P(a[0], -0.64, a[1])], HELM, (0, 0, 1))
for s, way in ((0.0, 1), (W.L, -1)): quoins(W, s, way, 5.5, 14.2, WHITE_)
for e in (-1, 1):                                                         # (the portal: pilasters, a beam, a flat gable; the window over it has a smaller one)
    s = c + e * 2.05; W.block(k, 'concrete', s - 0.32, s + 0.32, 0, 0.22, 4.0, 8.35, WHITE_, 'ib'); W.block(k, 'concrete', s - 0.4, s + 0.4, 0, 0.3, 8.1, 8.35, WHITE_, 'i')
    s = c + e * 1.35; W.block(k, 'concrete', s - 0.16, s + 0.16, 0, 0.12, 9.5, 12.6, WHITE_, 'i')
sheet(k, 'concrete', W, box(c - 1.75, 5.0, c + 1.75, 8.35).difference(west.poly()), WHITE_, 0.08, size=9); edge(k, 'concrete', W, west.pts(), 0.0, 0.08, WHITE_, foot=False)
course(W, 8.35, [(0.26, 0.3), (0.42, 0.14)], WHITE_, c - 2.55, c + 2.55)
for w, y, h, o in ((1.9, 12.75, 0.7, 0.3), ): course(W, y - 0.12, [(o, 0.12)], WHITE_, c - w, c + w); g_ = Polygon([(c - w, y), (c + w, y), (c, y + h)]); sheet(k, 'concrete', W, g_, WHITE_, 0.12, size=9); edge(k, 'concrete', W, [(c - w, y), (c + w, y), (c, y + h)], 0, o, WHITE_, into=False)

# the tower over the roof: a white block, a skirt of red metal, the open lantern, its cap and the spire
D, cv = 6.3, W.p(c)[1]; T4 = [(W.p(c)[0], cv - HW), (D, cv - HW), (D, cv + HW), (W.p(c)[0], cv + HW)]; cu = D / 2 + 0.03
for l in sides(T4)[0:]:
    if abs(l.n[0]) > 0.5 and l.n[0] < 0: continue
    o = [Op(l.L / 2, 0.95, 22.8, 24.7)]; face(l, o, 18.3, TOP, [(18.3, WHITE_)]); edge(k, 'concrete', l, o[0].pts(), 0, -0.25, WHITE_); sheet(k, 'boards', l, o[0].poly(), HELM, -0.22, size=9)
for l in sides(T4): course(l, TOP - 0.1, [(0.14, 0.14), (0.3, 0.12)], WHITE_, -0.3, l.L + 0.3)
sq = lambda r, y: [(cu + a * r, cv + b * r, y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
prof = [(3.55, TOP + 0.1), (3.2, 27.0), (2.95, 28.2), (2.8, 29.6), (2.45, 30.9), (2.0, 31.8)]
for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
    a, b = sq(r0, y0), sq(r1, y1)
    for i in range(4): j = (i + 1) % 4; n = ((a[i][0] + a[j][0]) / 2 - cu, (a[i][1] + a[j][1]) / 2 - cv, 1); k.face('metal', [a[i], a[j], b[j], b[i]], dim(HELM, 0.95 + 0.1 * rnd.random()), n)
k.face('metal', sq(2.0, 31.8), 0x8d8f8e, (0, 0, 1))
o8 = lambda r, y, t=math.pi / 8: [(cu + r * math.cos(t + i * math.pi / 4), cv + r * math.sin(t + i * math.pi / 4), y) for i in range(8)]
def eight(part, prof, col):
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        a, b = o8(r0, y0), o8(r1, y1)
        for i in range(8): j = (i + 1) % 8; n = ((a[i][0] + a[j][0]) / 2 - cu, (a[i][1] + a[j][1]) / 2 - cv, (r0 - r1) / max(0.05, y1 - y0) if y1 > y0 else 1 if r1 < r0 else -1); k.face(part, [a[i], a[j], b[j], b[i]] if r1 > 0.02 else [a[i], a[j], b[j]], col, n)
P8 = o8(1.62, 0)
for i in range(8):                                                        # (the lantern: an arch a side, a rail before it)
    p, q = P8[i][:2], P8[(i + 1) % 8][:2]; l = Line(p, q, ((p[0] + q[0]) / 2 - cu, (p[1] + q[1]) / 2 - cv)); o = Op(l.L / 2, l.L - 0.42, 31.8, 34.7)
    sheet(k, 'concrete', l, box(0, 31.8, l.L, 35.4).difference(o.poly()), WHITE_, 0, size=9); sheet(k, 'concrete', l, box(0.05, 31.8, l.L - 0.05, 35.4).difference(o.poly()), dim(WHITE_, 0.8), -0.2, True, 9); edge(k, 'concrete', l, o.pts(), 0, -0.2, WHITE_, foot=False)
    r = Line(*(tuple(cu + (z[0] - cu) * 1.22 if d == 0 else cv + (z[1] - cv) * 1.22 for d in (0, 1)) for z in (p, q)), l.n); r.block(k, 'metal', 0, r.L, -0.04, 0.04, 32.75, 32.83, 0x5d5a5e)
    for x in np.arange(0.12, r.L, 0.24): r.block(k, 'metal', x - 0.02, x + 0.02, -0.02, 0.02, 31.85, 32.75, 0x5d5a5e, 'tb')
eight('concrete', [(1.62, 35.3), (1.95, 35.5), (1.95, 35.65)], WHITE_)
eight('metal', [(2.05, 35.62), (2.2, 36.0), (2.05, 36.9), (1.55, 37.9), (1.3, 38.6), (1.42, 38.8), (1.3, 39.0), (0.95, 41.0), (0.5, 46.0), (0.0, 51.4)], HELM)
k.lathe('metal', cu, cv, [(0.03, 50.6), (0.03, 53.2)], 0x3f3d40, 5); k.lathe('metal', cu, cv, [(0.0, 51.5), (0.2, 51.7), (0.0, 51.95)], BRASS, 8, cap=False); k.box('metal', cu - 0.45, cu + 0.45, cv - 0.02, cv + 0.02, 52.4, 52.7, 0x3f3d40, '')

# ---------------------------------------------------------------- the roofs
E_ = [(*p, EAVE - 0.05) for p in inset(H.out, -0.4)]; J = lambda u, v: min(E_, key=lambda p: math.dist(p[:2], (u, v)))
apex, cross_, start, tail = (24.0, MID, RIDGE), (17.65, MID, RIDGE), (0.55, MID, RIDGE), (17.65, 34.6, RIDGE)
a, b, c4, d, e, v1, g1, g2, v0, w1 = (J(*q) for q in ((0, 0), (26.7, 0), (32.3, 4.2), (32.25, 12.2), (27.2, 16.6), (25.65, 16.7), (25.6, 35.05), (9.75, 34.95), (9.8, 16.7), (-0.1, 16.65)))
a, w1 = (0.55, a[1], a[2]), (0.55, w1[1], w1[2]); g1, g2 = (g1[0], 34.6, g1[2]), (g2[0], 34.6, g2[2])
for q in ([a, b, apex, start], [b, c4, apex], [c4, d, apex], [d, e, apex], [e, v1, cross_, apex], [w1, v0, cross_, start], [v0, g2, tail, cross_], [v1, g1, tail, cross_]): pitch(q, 0xc9764f, under=0x6f5a50)
for p, q in ((start, cross_), (cross_, apex), (cross_, tail), (apex, b), (apex, c4), (apex, d), (apex, e)): k.bar('concrete', (p[0], p[1], p[2] + 0.04), (q[0], q[1], q[2] + 0.04), 0.3, 0.14, 0xd9d2c6, 'az')
H.roofs.append(dict(p=T4, y=TOP + 3))

# ---------------------------------------------------------------- inside: one floor, two vaults, three arches between nave and wing
i = kit('in'); I = H.inn; hw = 7.2; SPRING, RISE = 13.2, 4.7
FLOOR = hall(H.inside, 'lit slabs', 0xd3c9ba, None, 1.5)
apse = [(l, l.shifted(-1.1)) for l in (N, S, NE, EE, SE)]; o0 = (23.0, MID)
def nave(u, v):
    r = max(-(q.off(u, v) - q.off(*((u, MID) if n < 2 else o0))) / q.off(*((u, MID) if n < 2 else o0)) for n, (l, q) in enumerate(apse) if n < 2 or u > o0[0]); return SPRING + RISE * math.sqrt(max(0.0, 1 - min(1.0, r) ** 2))
naveP = H.inside.intersection(box(0, 0, 40, 15.56)); vault(naveP, nave, 1.45, 0xf2ede2)
wu, wh = 17.7, 6.85; wing = lambda u, v: 12.6 + 4.2 * math.sqrt(max(0.0, 1 - min(1.0, abs(u - wu) / wh) ** 2)); vault(H.inside.intersection(box(0, 16.4, 40, 40)), wing, 1.45, 0xf2ede2)
UP = 0.9                                                                   # (the walls go on up behind the vaults' feet)
curve = lambda f, l, s0, s1, n=14: [(s0 + (s1 - s0) * j / n, f(*l.p(s0 + (s1 - s0) * j / n, -1.1)) + UP) for j in range(n + 1)]
DADO = (1.5, 0xd9cdb6)
for l in (N, NE, EE, SE): lining(l, OPS[id(l)] + ([north] if l is N else []), Y, SPRING + UP, LIME, dado=DADO)
lining(S, OPS[id(S)], Y, SPRING + UP, LIME, dado=DADO); lining(W, OPS[id(W)] + [west], Y, curve(nave, W, *H.span[id(W)]), LIME, dado=DADO)
lining(NOOK, [], Y, SPRING + UP, LIME, dado=DADO)
for l in (WW, WE): lining(l, OPS[id(l)], Y, 12.6 + UP, LIME, dado=DADO)
lining(WS, [rose], Y, curve(wing, WS, *H.span[id(WS)]), LIME, dado=DADO)
A3 = Line((10.9, 15.56), (24.55, 15.56), (0, -1)); arch = [Op(2.2 + 4.62 * j, 3.7, Y, 11.4) for j in range(3)]; lo = unary_union([o.poly() for o in arch])
sheet(i, 'lit render', A3, box(0, Y, A3.L, SPRING + UP).difference(lo), LIME); south = Line(A3.p(0, -0.84), A3.p(A3.L, -0.84), (0, 1))
sheet(i, 'lit render', south, Polygon([(A3.L, Y), (0, Y)] + [(x, wing(10.9 + x, 17) + UP) for x in np.linspace(0, A3.L, 15)]).difference(lo), LIME)
for o in arch: edge(i, 'lit render', A3, o.pts(), 0, -0.84, 0xe9e2d4, foot=False); sheet(i, 'lit render', A3, o.poly(0.3).difference(o.poly()), 0xdccfb8, 0.05, size=3)
for s0, s1 in ((0.0, 0.35), (4.05, 4.97), (8.67, 9.59), (13.29, A3.L)): post(*A3.p((s0 + s1) / 2, -0.42), (s1 - s0) / 2, 0.42, SPRING)
solid(SPRING)

# the organ loft over the west door, on two columns
zl = Y + 3.75; hall(box(1.0, 1.1, 5.6, 15.55), None, ceil=0xe6ddcb, cy=zl - 0.3, csize=1.6); loft = Line((5.6, 1.1), (5.6, 15.55), (1, 0))
loft.block(i, 'lit boards', 0, loft.L, -0.12, 0.0, zl - 0.45, zl + 1.0, 0xe9e0cd, 'az'); loft.block(i, 'lit wood', 0, loft.L, -0.2, 0.1, zl + 1.0, zl + 1.1, BRASS, 'az'); tiles(i, 'lit boards', box(1.1, 1.1, 5.5, 15.55), zl, 1.8, OAK2, 1)
for j in range(9): loft.block(i, 'lit render', 0.45 + j * 1.55, 1.6 + j * 1.55, 0.0, 0.05, zl - 0.1, zl + 0.8, 0xc9b48c, 'i')
for v in (MID - 2.9, MID + 3.1): column(i, 5.2, v, 0.2, 0xe9e0cd, y1=zl - 0.3)
organ(i, Line((3.0, 1.1), (3.0, 15.55), (1, 0)), MID - 1.1, zl, 7.4, 7.6, 0xefe8da)
for v in (3.0, 6.0, 10.8, 13.6): H.lamps.append((3.4, v, zl - 0.5, 1.6)); i.lathe('lamp', 3.4, v, [(0.0, zl - 0.52), (0.16, zl - 0.42), (0.1, zl - 0.31)], 0xfff0d2, 8, cap=False)

# pews, the altar in the east end, its rail, the pulpit, the font, the lights
for v0, v1 in ((1.9, 6.45), (10.25, 14.8)): rows(i, 6.6, 14.0, v0, v1, (1, 0), step=0.98)
for u0, u1 in ((11.7, 15.85), (19.55, 23.7)): rows(i, u0, u1, 20.0, 32.6, (0, -1), step=1.0)
tiles(i, 'lit render', box(1.2, MID - 0.8, 25.4, MID + 0.8), Y + 0.012, 1.6, 0xa4555a, 1); tiles(i, 'lit render', box(16.9, 16.6, 18.5, 33.0), Y + 0.012, 1.6, 0xa4555a, 1)
alt = Line((29.2, 3.0), (29.2, 13.7), (-1, 0)); ac = alt.at(29.2, MID)
i.box('lit slabs', 27.2, 30.6, MID - 3.2, MID + 3.2, Y, Y + 0.16, 0xc3b8a6); i.box('lit render', 27.75, 28.6, MID - 1.5, MID + 1.5, Y + 0.16, Y + 1.15, 0xf6f3ec); i.box('lit render', 27.68, 28.66, MID - 1.6, MID + 1.6, Y + 1.15, Y + 1.23, 0xe8dcc6)
alt.block(i, 'lit render', ac - 2.3, ac + 2.3, -0.5, 0.0, Y + 0.16, Y + 2.0, 0xe9e0cd, 'b'); alt.block(i, 'lit render', ac - 2.0, ac + 2.0, -0.35, -0.05, Y + 2.0, Y + 6.1, 0xd9ccb4, 'b')
panel(i, alt, ac, Y + 2.35, 2.1, 3.4, 0x6f6a7c, BRASS, -0.05, 'round', lambda x, y: mixed(mixed(0x5a5c78, 0xd9a98c, max(0.0, min(1.0, 1.25 * y))), 0xf6e6c0, max(0.0, 1 - 3.2 * math.hypot(x - 0.5, (y - 0.66) * 1.5))))
for e in (-1, 1):
    p = alt.p(ac + e * 1.65, 0.15); i.lathe('lit render', *p, [(0.22, Y + 2.0), (0.17, Y + 2.2), (0.16, Y + 5.6), (0.24, Y + 5.85)], 0xf0e9db, 12, cap=False)
    for s in (0.35, 0.8): q = (28.15, MID + e * s * 1.5); i.lathe('lit render', *q, [(0.07, Y + 1.23), (0.03, Y + 1.3), (0.03, Y + 1.62)], BRASS, 6, cap=False); i.lathe('lamp', *q, [(0.025, Y + 1.62), (0.025, Y + 1.9)], 0xfff0d2, 5)
alt.block(i, 'lit render', ac - 2.3, ac + 2.3, -0.4, 0.4, Y + 5.85, Y + 6.2, 0xe9e0cd, ''); g_ = [(ac - 1.9, Y + 6.2), (ac + 1.9, Y + 6.2), (ac, Y + 7.5)]; sheet(i, 'lit render', alt, Polygon(g_), 0xe9e0cd, 0.2, size=2); edge(i, 'lit render', alt, g_, -0.3, 0.32, BRASS, into=False)
i.box('lamp', 28.72, 28.76, MID - 0.03, MID + 0.03, Y + 6.5, Y + 7.05, 0xfff0d2, ''); post(28.9, MID, 1.7, 2.6, Y + 6)
rail = Line((26.2, 3.2), (26.2, 13.5), (-1, 0))
for s0, s1 in ((0.2, 3.1), (7.2, 10.1)):
    rail.block(i, 'lit wood', s0, s1, -0.1, 0.1, Y + 0.86, Y + 0.95, WOOD); rail.block(i, 'lit wood', s0, s1, -0.07, 0.07, Y, Y + 0.1, WOOD); post(*rail.p((s0 + s1) / 2), (s1 - s0) / 2, 0.12, Y + 1.0, rail.d)
    for s in np.arange(s0 + 0.1, s1, 0.28): i.lathe('lit render', *rail.p(s), [(0.05, Y + 0.1), (0.03, Y + 0.35), (0.06, Y + 0.6), (0.03, Y + 0.86)], 0xe9e0cd, 5, cap=False)
i.lathe('lit render', 23.6, 2.55, [(0.12, Y), (0.12, Y + 1.5), (0.75, Y + 2.0), (0.8, Y + 3.05), (0.86, Y + 3.12), (0.72, Y + 3.12), (0.7, Y + 2.1)], 0xe9e0cd, 8, cap=False); i.lathe('lit render', 23.6, 2.55, [(0.0, Y + 4.75), (1.0, Y + 4.8), (1.05, Y + 5.0), (0.5, Y + 5.35), (0.0, Y + 6.0)], BRASS, 8, cap=False); post(23.6, 2.55, 0.8, 0.8, Y + 5)
i.lathe('lit render', 24.6, 13.2, [(0.35, Y), (0.16, Y + 0.25), (0.14, Y + 0.7), (0.45, Y + 0.95), (0.42, Y + 1.0), (0.0, Y + 0.9)], 0xd6cdbd, 10, cap=False); post(24.6, 13.2, 0.4, 0.4, Y + 1.1)
for u, v, y in ((9.8, MID, 9.9), (19.4, MID, 9.9), (17.7, 22.4, 9.6), (17.7, 29.2, 9.6)): chandelier(i, u, v, y, 1.15, 12, (nave if v < 15 else wing)(u, v), power=3.2)
for l, ss in ((N, (7.8, 13.9, 20.2)), (S, (7.6,)), (WW, (22.5, 28.3)), (WE, (21.6, 27.6))):
    for q in ss: s = l.at(q, 0) if l in (N, S) else l.at(0, q); p = l.p(s, -1.25); l.block(i, 'lit render', s - 0.05, s + 0.05, -1.25, -1.1, Y + 2.3, Y + 2.4, BRASS, ''); i.lathe('lamp', *p, [(0.05, Y + 2.4), (0.09, Y + 2.62), (0.03, Y + 2.8)], 0xffe9c4, 6, cap=False); H.lamps.append((*l.p(s, -1.5), Y + 2.7, 0.9))
finish(power=1.35)
