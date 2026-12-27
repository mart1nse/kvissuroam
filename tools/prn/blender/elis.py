"""St Elizabeth's church in Pärnu (1744 to 1747, its wing of 1893): whole, with its rooms one drives into. Run: <venv python> tools/prn/blender/elis.py

From outside: the city's survey (its walls, eaves and ridges), the Land Board's slanted air photographs of 2023 and 2024 (the west front, the tower and its spire,
which the survey has not, each window) and street photographs. The two doors are where they are: the west portal under the tower and the deep one in the
north wall under its third window; both are a metre wider than in life. Inside, after photographs of its altar, pulpit, organ, chandelier and of a concert there: cream
yellow walls over a pale board dado, a grey-green ceiling with cream ribs, the brown neo-Gothic altar before the east window behind a pale curved rail, the brown pulpit with
its spire, the organ round the wing's round window, red runners. Guessed: how the pews stand, the lofts' fronts and the west loft; no plan was found."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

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
i = kit('in'); I = H.inn; SPRING, RISE = 13.2, 4.7; WARM, BOARD, SAGE, RIBS, BROWN, DARKB = 0xf0dcae, 0xe8d29c, 0xaeb49f, 0xeee5cc, 0x7b5238, 0x5b3b2a
FLOOR = hall(H.inside, 'lit boards', 0x9a6a52, None, 1.6)
apse = [(l, l.shifted(-1.1)) for l in (N, S, NE, EE, SE)]; o0 = (23.0, MID)
def nave(u, v):
    r = max(-(q.off(u, v) - q.off(*((u, MID) if n < 2 else o0))) / q.off(*((u, MID) if n < 2 else o0)) for n, (l, q) in enumerate(apse) if n < 2 or u > o0[0]); return SPRING + RISE * math.sqrt(max(0.0, 1 - min(1.0, r) ** 2))
naveP = H.inside.intersection(box(0, 0, 40, 15.56)); vault(naveP, nave, 1.45, SAGE)
wu, wh = 17.7, 6.85; wing = lambda u, v: 12.6 + 4.2 * math.sqrt(max(0.0, 1 - min(1.0, abs(u - wu) / wh) ** 2)); vault(H.inside.intersection(box(0, 16.4, 40, 40)), wing, 1.45, SAGE)
def bow_(f, a, b, n=14): rib(i, [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, f(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) - 0.17) for t in ((1 - math.cos(math.pi * j / n)) / 2 for j in range(n + 1))], 0.2, 0.12, RIBS)
for u in (4.6, 10.8, 17.0, 23.0): bow_(nave, (u, 1.15), (u, 15.5))
for v in (21.0, 26.0, 31.0): bow_(wing, (wu - 6.8, v), (wu + 6.8, v))
for p in ((26.2, 1.15), (31.1, 4.8), (31.1, 11.6), (26.8, 15.5)): rib(i, [(o0[0] + (p[0] - o0[0]) * t, o0[1] + (p[1] - o0[1]) * t, nave(o0[0] + (p[0] - o0[0]) * t, o0[1] + (p[1] - o0[1]) * t) - 0.17) for t in np.sin(np.linspace(0, math.pi / 2, 8))], 0.2, 0.14, RIBS)
rib(i, [(1.1, MID, SPRING + RISE - 0.12), (23.0, MID, SPRING + RISE - 0.12)], 0.24, 0.12, RIBS); rib(i, [(wu, 16.5, 16.68), (wu, 33.8, 16.68)], 0.24, 0.12, RIBS)
UP = 0.9                                                                   # (the walls go on up behind the vaults' feet)
curve = lambda f, l, s0, s1, n=14: [(s0 + (s1 - s0) * j / n, f(*l.p(s0 + (s1 - s0) * j / n, -1.1)) + UP) for j in range(n + 1)]
DADO = (2.55, BOARD, 'lit boards')
def trims(l, ops, top):
    """The mouldings: over the boards, and where the ceiling starts."""
    p, q = H.span[id(l)]; I_ = Line(l.p(q, -1.1), l.p(p, -1.1), (-l.n[0], -l.n[1])); cut = sorted((q - o.s - o.w / 2 - 0.05, q - o.s + o.w / 2 + 0.05) for o in ops if o.y0 < Y + 2.7); x = 0.0
    for a, b in cut + [(I_.L, I_.L)]:
        if a - x > 0.1: cornice(i, I_, Y + 2.55, [(0.04, 0.05), (0.1, 0.07)], RIBS, x, a); I_.block(i, 'lit wood', x, a, 0.0, 0.05, Y, Y + 0.22, BROWN, 'itb')
        x = b
    if top: cornice(i, I_, top - 0.5, [(0.08, 0.16), (0.2, 0.18), (0.34, 0.14)], RIBS, 0, I_.L)
for l in (N, NE, EE, SE): o = OPS[id(l)] + ([north] if l is N else []); lining(l, o, Y, SPRING + UP, WARM, dado=DADO); trims(l, [q for q in o if q is north], SPRING)
lining(S, OPS[id(S)], Y, SPRING + UP, WARM, dado=DADO); trims(S, [], SPRING); lining(W, OPS[id(W)] + [west], Y, curve(nave, W, *H.span[id(W)]), WARM, dado=DADO); trims(W, [west], None)
lining(NOOK, [], Y, SPRING + UP, WARM, dado=DADO)
for l in (WW, WE): lining(l, OPS[id(l)], Y, 12.6 + UP, WARM, dado=DADO); trims(l, [], 12.6)
lining(WS, [rose], Y, curve(wing, WS, *H.span[id(WS)]), WARM, dado=DADO)
A3 = Line((10.9, 15.56), (24.55, 15.56), (0, -1)); arch = [Op(2.2 + 4.62 * j, 3.7, Y, 11.4) for j in range(3)]; lo = unary_union([o.poly() for o in arch])
sheet(i, 'lit render', A3, box(0, Y, A3.L, SPRING + UP).difference(lo), WARM); south = Line(A3.p(0, -0.84), A3.p(A3.L, -0.84), (0, 1)); cornice(i, A3, SPRING - 0.5, [(0.08, 0.16), (0.2, 0.18), (0.34, 0.14)], RIBS, 0, A3.L)
sheet(i, 'lit render', south, Polygon([(A3.L, Y), (0, Y)] + [(x, wing(10.9 + x, 17) + UP) for x in np.linspace(0, A3.L, 15)]).difference(lo), WARM)
for o in arch: edge(i, 'lit render', A3, o.pts(), 0, -0.84, 0xf0e6cb, foot=False); sheet(i, 'lit render', A3, o.poly(0.3).difference(o.poly()), RIBS, 0.05, size=3)
for s0, s1 in ((0.0, 0.35), (4.05, 4.97), (8.67, 9.59), (13.29, A3.L)):
    post(*A3.p((s0 + s1) / 2, -0.42), (s1 - s0) / 2, 0.42, SPRING); A3.block(i, 'lit boards', s0 - 0.03, s1 + 0.03, -0.87, 0.03, Y, Y + 2.55, BOARD, 'tb'); A3.block(i, 'lit render', s0 - 0.09, s1 + 0.09, -0.93, 0.09, Y + 2.55, Y + 2.67, RIBS)
solid(SPRING)

def gallery(l, poly, zl, cols):
    """A loft on turned posts: its cream front of panels under a brown rail."""
    hall(poly, None, ceil=0xe9dfc6, cy=zl - 0.3, csize=1.6); l.block(i, 'lit boards', 0, l.L, -0.12, 0.0, zl - 0.45, zl + 1.0, 0xeadfc4, 'az'); l.block(i, 'lit wood', 0, l.L, -0.2, 0.1, zl + 1.0, zl + 1.1, BROWN, 'az'); tiles(i, 'lit boards', poly, zl, 1.8, OAK2, 1)
    cornice(i, l, zl - 0.45, [(0.06, 0.1), (0.14, 0.1)], RIBS, 0, l.L); n = max(3, round(l.L / 1.5))
    for j in range(n): a, b = l.L * j / n + 0.16, l.L * (j + 1) / n - 0.16; l.block(i, 'lit render', a, b, 0.0, 0.04, zl - 0.1, zl + 0.82, 0xc9b88c, 'i'); l.block(i, 'lit render', a + 0.09, b - 0.09, 0.03, 0.05, zl - 0.01, zl + 0.73, 0xf0e7cf, 'i')
    for u, v in cols: i.lathe('lit render', u, v, [(0.26, Y), (0.26, Y + 0.5), (0.17, Y + 0.6), (0.15, zl - 0.75), (0.24, zl - 0.55), (0.28, zl - 0.45)], 0xe9dfc6, 10, cap=False); post(u, v, 0.24, 0.24, zl)
zl = Y + 3.75; loft = Line((5.6, 1.1), (5.6, 15.55), (1, 0)); gallery(loft, box(1.0, 1.1, 5.6, 15.55), zl, [(5.2, MID - 2.9), (5.2, MID + 3.1)])
for v in (3.0, 6.0, 10.8, 13.6): bell(i, 3.4, v, zl - 0.62, zl - 0.31, 0.15, BRASS, 1.5)

# the organ's loft in the wing's end: white grilles, and pipes in a wave of silver and copper round the round window
OV = 30.2; gallery(Line((10.9, OV), (24.5, OV), (0, -1)), box(10.9, OV, 24.5, 33.9), zl, [(13.6, OV + 0.4), (21.8, OV + 0.4)])
org = Line((10.9, 33.0), (24.5, 33.0), (0, -1)); mid = org.at(17.65, 33); R = 1.42; oy = 10.45
org.block(i, 'lit boards', 0.1, org.L - 0.1, -0.7, 0.0, zl, zl + 0.95, 0xf1eee6, 'ib')
for j in range(11): org.block(i, 'lit render', 0.45 + j * 1.16, 1.05 + j * 1.16, 0.0, 0.03, zl + 0.2, zl + 0.75, 0xdad6cc, 'i')
for e in (-1, 1):
    a, b = sorted((mid + e * 4.35, mid + e * 6.55)); org.block(i, 'lit render', a, b, -0.7, 0.0, zl + 0.95, zl + 3.9, 0xf1eee6, 'b')
    for x in np.arange(a + 0.16, b - 0.1, 0.24):
        for y in np.arange(zl + 1.15, zl + 3.75, 0.24): org.sheet(i, 'lit render', x - 0.075, x + 0.075, y - 0.075, y + 0.075, 0x8b8579, 0.008)
for j in range(64):
    x = mid - 4.2 + 8.4 * (j + 0.5) / 64; t = (x - mid) / 4.2; h = 1.0 + 2.9 * math.exp(-(t * 1.75) ** 2) + 0.35 * math.sin(3 * t); r = 0.058; p = org.p(x, 0.12 if j % 2 else -0.02)
    col = mixed(0xc6cbd2, 0xb9764f, min(1.0, max(0.0, 0.5 + 1.1 * t + 0.25 * math.sin(j * 0.9)))); d = R ** 2 - (x - mid) ** 2; lo_, hi = zl + 0.95, zl + 0.95 + h
    if d > 0: hi = max(hi, oy + math.sqrt(d) + 0.45)
    for y0, y1 in (((lo_, oy - math.sqrt(d)), (oy + math.sqrt(d), hi)) if d > 0 else ((lo_, hi),)):
        if y1 - y0 > 0.12: i.lathe('lit render', *p, [(r * 0.4, y0), (r, y0 + min(0.12, (y1 - y0) / 3)), (r, y1), (r * 0.6, y1)], col, 6, cap=False)
ring_ = [(mid + R * math.cos(t), oy + R * math.sin(t)) for t in np.arange(0, 6.2, 0.2618)]; edge(i, 'lit render', org, ring_, -0.9, 0.2, 0xf4f1ea); edge(i, 'lit render', org, [(mid + (R + 0.12) * math.cos(t), oy + (R + 0.12) * math.sin(t)) for t in np.arange(0, 6.2, 0.2618)], 0.0, 0.2, 0xf4f1ea, into=False)
for (a, b), (c, d) in zip(ring_, ring_[1:] + ring_[:1]): q = lambda x, y: (mid + (x - mid) * (R + 0.12) / R, oy + (y - oy) * (R + 0.12) / R); i.face('lit render', [org.P(a, 0.2, b), org.P(c, 0.2, d), org.P(*(lambda z: (z[0], 0.2, z[1]))(q(c, d))), org.P(*(lambda z: (z[0], 0.2, z[1]))(q(a, b)))], 0xf4f1ea, org.N)
for u in (13.5, 17.7, 21.9): lamp(u, OV + 0.9, zl + 2.6, 1.6); bell(i, u, 32.0, zl - 0.62, zl - 0.31, 0.15, BRASS, 1.4)

# pews, runners, the altar before the east window, its curved rail, the pulpit, the font, the lights
for v0, v1 in ((1.9, 6.45), (10.25, 14.8)): pews(i, 6.6, 14.0, v0, v1, (1, 0))
for u0, u1 in ((11.7, 15.85), (19.55, 23.7)): pews(i, u0, u1, 19.6, 29.6, (0, -1))
carpet(i, box(1.2, MID - 0.8, 25.0, MID + 0.8), Y + 0.012); carpet(i, box(16.9, 16.6, 18.5, 33.0), Y + 0.018)
alt = Line((29.5, 3.0), (29.5, 13.7), (-1, 0)); ac = alt.at(29.5, MID); RC = (30.4, MID)
plat = lambda r, a=0.0: Polygon([(30.95, MID + r), (30.95, MID - r)] + [(RC[0] - r * math.cos(t), RC[1] + r * math.sin(t)) for t in np.linspace(-1.35, 1.35, 13)]).intersection(H.inside)
for r, y in ((4.75, 0.16), (4.4, 0.32)):
    tiles(i, 'lit render', plat(r), Y + y, 1.4, 0xa23338, 1)
    for l in sides([tuple(p) for p in orient(plat(r)).exterior.coords[:-1]]): l.sheet(i, 'lit render', 0, l.L, Y, Y + y, 0x7d3a34)
RAIL = [(RC[0] - 4.2 * math.cos(t), RC[1] + 4.2 * math.sin(t)) for t in np.linspace(-1.12, 1.12, 11)]
for a, b in zip(RAIL, RAIL[1:]):
    l = Line(a, b, (a[0] + b[0] - 2 * RC[0], a[1] + b[1] - 2 * RC[1])); f = Y + 0.32; l.block(i, 'lit render', 0, l.L, -0.09, 0.09, f + 0.78, f + 0.88, 0xd2bd94); l.block(i, 'lit render', 0, l.L, -0.06, 0.06, f, f + 0.08, 0xd2bd94); n = 3
    for j in range(n): x0, x1, m = l.L * j / n, l.L * (j + 1) / n, l.L * (j + 0.5) / n; [i.bar('lit render', p, q, 0.05, 0.05, 0xd8c69f, 'az') for p, q in ((l.P(x0, 0, f + 0.05), l.P(x0, 0, f + 0.5)), (l.P(x0, 0, f + 0.5), l.P(m, 0, f + 0.78)), (l.P(x1, 0, f + 0.5), l.P(m, 0, f + 0.78)))]
    post(*l.p(l.L / 2), l.L / 2, 0.14, f + 0.95, l.d)
f = Y + 0.32; i.box('lit render', 27.75, 28.6, MID - 1.45, MID + 1.45, f, f + 1.0, 0xb98f4e, 'b')
for j in range(7): q = MID - 1.2 + 0.4 * j; i.box('lit render', 27.72, 27.76, q - 0.09, q + 0.09, f, f + 0.78, 0x8f4c38, 'b')
i.box('lit render', 27.68, 28.66, MID - 1.6, MID + 1.6, f + 1.0, f + 1.06, 0xf6f3ec); i.box('lit render', 27.67, 27.7, MID - 1.6, MID + 1.6, f + 0.78, f + 1.0, 0xf6f3ec, '')
def spire(l, s, o, y, h, w, col=BROWN):
    """A pinnacle: a square post, four small gables, a steep cap with a finial."""
    l.block(i, 'lit wood', s - w, s + w, o - w, o + w, y, y + h * 0.42, col, 'b'); l.block(i, 'lit wood', s - w * 1.3, s + w * 1.3, o - w * 1.3, o + w * 1.3, y + h * 0.42, y + h * 0.46, dim(col, 1.15)); i.lathe('lit wood', *l.p(s, o), [(w * 1.15, y + h * 0.46), (w * 0.3, y + h * 0.86), (0.0, y + h * 0.88)], col, 4, cap=False); i.lathe('lit wood', *l.p(s, o), [(0.0, y + h * 0.84), (w * 0.8, y + h * 0.9), (0.0, y + h)], dim(col, 1.15), 5, cap=False)
alt.block(i, 'lit wood', ac - 2.0, ac + 2.0, -0.75, -0.15, f, f + 1.25, BROWN, 'b'); alt.block(i, 'lit wood', ac - 1.5, ac + 1.5, -0.6, -0.3, f + 1.25, f + 7.0, DARKB, '')
panel(i, alt, ac, f + 1.45, 2.05, 3.7, 0x6f6a7c, BROWN, -0.28, 'round', lambda x, y: mixed(mixed(0x4b4038, 0x8a5a44, max(0.0, min(1.0, 1.3 * y))), 0xf0d9a6, max(0.0, 1 - 2.7 * math.hypot(x - 0.5, (y - 0.62) * 1.5))))
for e in (-1, 1):
    for d, o in ((1.42, -0.1), (1.68, -0.1), (1.55, 0.1)): p = alt.p(ac + e * d, o); i.lathe('lit wood', *p, [(0.17, f + 1.25), (0.12, f + 1.45), (0.11, f + 4.9), (0.2, f + 5.25), (0.2, f + 5.35)], 0x94694a, 8, cap=False)
    alt.block(i, 'lit wood', ac + e * 1.55 - 0.42, ac + e * 1.55 + 0.42, -0.45, 0.35, f + 5.35, f + 5.6, dim(BROWN, 1.1)); spire(alt, ac + e * 1.55, -0.08, f + 5.6, 3.5, 0.26); alt.sheet(i, 'lit render', ac + e * 0.95 - 0.3, ac + e * 0.95 + 0.3, f + 5.3, f + 6.7, 0x7a2f36, -0.28)
    for a, b in (((1.25, 5.0), (0.62, 6.2)), ((0.62, 6.2), (0.0, 7.9))): i.bar('lit wood', alt.P(ac + e * a[0], -0.12, f + a[1]), alt.P(ac + e * b[0], -0.12, f + b[1]), 0.16, 0.2, 0x8d6244, 'az')
    for j in range(5): t = j / 5; p = alt.p(ac + e * (0.55 - 0.5 * t), -0.12); i.lathe('lit wood', *p, [(0.0, f + 6.3 + 1.5 * t), (0.13, f + 6.45 + 1.5 * t), (0.0, f + 6.62 + 1.5 * t)], 0x8d6244, 5, cap=False)
    for s in (0.35, 0.65, 0.95): q = (28.2, MID + e * s); i.lathe('lit render', *q, [(0.08, f + 1.06), (0.03, f + 1.12), (0.03, f + 1.32), (0.06, f + 1.36)], BRASS, 6, cap=False); i.lathe('lit render', *q, [(0.032, f + 1.36), (0.032, f + 1.74)], WHITE, 5); i.lathe('lamp', *q, [(0.012, f + 1.74), (0.02, f + 1.78), (0.0, f + 1.86)], 0xffe0a0, 4, cap=False)
alt.block(i, 'lit wood', ac - 1.35, ac + 1.35, -0.5, -0.05, f + 6.95, f + 7.1, dim(BROWN, 1.15))
for j in range(11): x = ac - 1.25 + 0.25 * j; i.lathe('lit wood', *alt.p(x, -0.25), [(0.05, f + 7.1), (0.02, f + 7.28), (0.05, f + 7.34), (0.0, f + 7.42)], BROWN, 4, cap=False)
i.lathe('lit wood', *alt.p(ac, -0.12), [(0.12, f + 7.8), (0.05, f + 8.3), (0.16, f + 8.45), (0.0, f + 8.6)], BROWN, 5, cap=False); i.box('lit wood', 29.6, 29.66, MID - 0.03, MID + 0.03, f + 8.5, f + 9.3, DARKB, ''); i.box('lit wood', 29.6, 29.66, MID - 0.22, MID + 0.22, f + 8.95, f + 9.02, DARKB, '')
i.box('lit wood', 28.4, 28.6, MID - 0.28, MID + 0.28, f + 1.06, f + 1.6, BROWN, 'b'); i.box('lit render', 28.48, 28.52, MID - 0.02, MID + 0.02, f + 1.6, f + 2.3, BRASS, 'b'); i.box('lit render', 28.48, 28.52, MID - 0.17, MID + 0.17, f + 2.02, f + 2.07, BRASS, ''); post(28.7, MID, 1.1, 2.2, f + 6)
for e in (-1, 1): lamp(27.3, MID + e * 1.6, f + 3.4, 1.8)
pu, pv = 23.4, 2.35; o8_ = lambda r, y: [(pu + r * math.cos(t), pv + r * math.sin(t), y) for t in np.arange(math.pi / 8, 6.4, math.pi / 4)][:8]   # (the pulpit: eight sides, arched panels, a stair, a canopy with a spire of ribs)
i.lathe('lit wood', pu, pv, [(0.0, Y + 1.0), (0.12, Y + 1.15), (0.1, Y + 1.35), (0.3, Y + 1.5), (0.85, Y + 1.95), (0.92, Y + 2.05), (0.82, Y + 2.12), (0.82, Y + 3.1), (0.95, Y + 3.2), (0.95, Y + 3.32), (0.8, Y + 3.32)], BROWN, 8, cap=False)
A8 = o8_(0.79, 0)
for a, b in zip(A8, A8[1:] + A8[:1]):
    l = Line(a[:2], b[:2], (a[0] + b[0] - 2 * pu, a[1] + b[1] - 2 * pv)); g_ = [(l.L * 0.18, Y + 2.25), (l.L * 0.82, Y + 2.25), (l.L * 0.82, Y + 2.72), (l.L * 0.5, Y + 3.02), (l.L * 0.18, Y + 2.72)]; i.face('lit render', [l.P(x, 0.04, y) for x, y in g_], 0xb98f4e, l.N); i.bar('lit wood', l.P(l.L / 2, 0.05, Y + 2.25), l.P(l.L / 2, 0.05, Y + 2.95), 0.03, 0.03, BROWN, 'az')
    m = l.p(l.L / 2, 0.22); i.lathe('lit wood', *l.p(0, 0.2), [(0.05, Y + 5.55), (0.05, Y + 6.1), (0.08, Y + 6.15), (0.0, Y + 6.6)], BROWN, 4, cap=False); q0, q1, q2 = l.P(0, 0.2, Y + 5.75), (m[0], m[1], Y + 6.15), l.P(l.L, 0.2, Y + 5.75); [i.bar('lit wood', c_, d_, 0.05, 0.05, BROWN, 'az') for c_, d_ in ((q0, q1), (q1, q2))]
    w0 = l.p(l.L / 2, 0.1); i.bar('lit wood', (*w0, Y + 5.6), (pu + (w0[0] - pu) * 0.35, pv + (w0[1] - pv) * 0.35, Y + 6.7), 0.07, 0.07, BROWN, 'az'); i.bar('lit wood', (pu + (w0[0] - pu) * 0.35, pv + (w0[1] - pv) * 0.35, Y + 6.7), (pu, pv, Y + 7.7), 0.07, 0.07, BROWN, 'az')
i.lathe('lit wood', pu, pv, [(0.0, Y + 5.3), (1.05, Y + 5.3), (1.1, Y + 5.55), (0.0, Y + 5.6)], dim(BROWN, 1.05), 8, cap=False); i.lathe('lit wood', pu, pv, [(0.1, Y + 7.5), (0.03, Y + 7.9), (0.1, Y + 8.0), (0.0, Y + 8.4)], BROWN, 5, cap=False); i.box('lit wood', pu - 0.45, pu + 0.45, 1.12, 1.24, Y + 3.0, Y + 5.4, DARKB, ''); post(pu, pv, 0.8, 0.9, Y + 5)
st = Line((pu + 0.75, 1.75), (pu + 3.3, 1.75), (0, 1))
for j in range(9): st.block(i, 'lit wood', 0.28 * j, 0.28 * j + 0.3, -0.5, 0.4, Y + 2.05 - 0.23 * (j + 1), Y + 2.1 - 0.23 * (j + 1), 0x8d6244); i.bar('lit wood', st.P(0.28 * j + 0.14, 0.4, Y + 2.05 - 0.23 * (j + 1)), st.P(0.28 * j + 0.14, 0.4, Y + 2.95 - 0.23 * (j + 1)), 0.035, 0.035, 0xa8784f, 'az')
i.bar('lit wood', st.P(0, 0.4, Y + 3.0), st.P(2.6, 0.4, Y + 0.9), 0.07, 0.09, BROWN, 'az'); i.bar('lit wood', st.P(0, 0.42, Y + 1.8), st.P(2.55, 0.42, Y + 0.0), 0.05, 0.22, BROWN, 'az'); post(*st.p(1.3, -0.05), 1.3, 0.5, Y + 2)
i.lathe('lit render', 24.6, 13.2, [(0.35, Y), (0.16, Y + 0.25), (0.14, Y + 0.7), (0.45, Y + 0.95), (0.42, Y + 1.0), (0.0, Y + 0.9)], 0xd6cdbd, 10, cap=False); post(24.6, 13.2, 0.4, 0.4, Y + 1.1)
for u, v, y, r in ((9.8, MID, 9.6, 1.0), (20.4, MID, 9.4, 1.45), (17.7, 22.4, 9.4, 1.0), (17.7, 27.6, 9.4, 1.0)):
    top_ = (nave if v < 15 else wing)(u, v); chandelier(i, u, v, y, r, 12, top_, power=2.6); i.lathe('lit render', u, v, [(0.0, y - 0.75), (0.2, y - 0.66), (0.3, y - 0.45), (0.2, y - 0.24), (0.0, y - 0.15)], 0xc99d45, 12, cap=False)
    for j in range(6): a = 1.047 * j + 0.5; i.tube('lit render', [(u, v, y + 0.4), (u + 0.35 * r * math.cos(a), v + 0.35 * r * math.sin(a), y + 0.3), (u + 0.6 * r * math.cos(a), v + 0.6 * r * math.sin(a), y + 0.55)], 0.018, BRASS, 4); i.box('lamp', u + 0.6 * r * math.cos(a) - 0.025, u + 0.6 * r * math.cos(a) + 0.025, v + 0.6 * r * math.sin(a) - 0.025, v + 0.6 * r * math.sin(a) + 0.025, y + 0.55, y + 0.74, 0xfff0d2, 'b')
for l, ss in ((N, (7.8, 13.9, 20.2)), (S, (7.6,)), (WW, (22.5, 28.3)), (WE, (21.6, 27.6))):
    for q in ss: s = l.at(q, 0) if l in (N, S) else l.at(0, q); I_ = Line(l.p(l.L, -1.1), l.p(0, -1.1), (-l.n[0], -l.n[1])); sconce(i, I_, l.L - s, Y + 3.0, 0.1, 0.9, 0.14, 0xffe9c4)
H.bright, H.open = 0.52, True      # (the low evening sun comes in at the windows)
finish(power=1.35)
