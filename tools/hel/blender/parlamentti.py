"""Finland's Parliament on its hill (tools/hel/blender/hel.py): the red granite block with fourteen columns, its frieze of medallions, the great steps and the low
arcaded wings to both sides, whose courts lie open. Measured on the 2008 laser flight, the rest from street photographs. A car may drive up the steps and along the terrace.

    /tmp/bv/bin/python tools/hel/blender/parlamentti.py
"""
import math

from hel import granite_wall, IRON, M, Kit, Site, dim, paved, steps
from shapes import curve, reveal, ring

A = -105.5; S = Site('parlamentti', (-657.5, 9570.0), 18.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, A, f)       # (u runs north along the front, v out over the steps)
W_ = lambda u, v: (S.o[0] + T.P(u, v)[0], S.o[1] + T.P(u, v)[1])
G, LIGHT, WALL, TIN = 0xd5b59d, 0xdfcab8, 0xcaa78f, 0x8f9296
FL, TOP, H, C0, V1, BACK = 18.66, 45.2, 38.7, 0.3, 1.1, -53.6; ARC, FRZ, COR = 36.0, 37.5, 40.2; IN = 27.2; DEEP = -4.6

# ------------------------------------------------------------ the block: its front with the colonnade between two plain walls
T = T.turn((C0, 0)); W_ = lambda u, v: (S.o[0] + T.P(u, v)[0], S.o[1] + T.P(u, v)[1])


def upper(F, L, blocks=True):
    """The mouldings that go round the block over its walls."""
    for y, q in ((ARC, [(0.0, 0), (0.08, 0.0), (0.08, 0.5), (0.16, 0.52), (0.16, 1.0), (0.3, 1.2), (0.0, 1.3)]), (COR, [(0.0, 0), (0.2, 0.05), (0.55, 0.3), (0.62, 0.62), (0.0, 0.8)]), (TOP - 0.5, [(0.0, 0), (0.12, 0.05), (0.2, 0.2), (0.2, 0.5), (0.0, 0.5)])): F.mould(0, L, y, q, LIGHT, 'stone')


for a, b in ((-H, -IN), (IN, H)):
    F = T.front((a, V1), (b, V1), TOP, FL - 0.4, G, part='ashlar', proud=0.0, yg=lambda s: FL, foot=0.9, seed=3); upper(F, F.L); m = F.L / 2; N = F.dirs()[0]
    R = [(m + 0.95 * math.cos(2 * math.pi * i / 18), 38.85 + 0.95 * math.sin(2 * math.pi * i / 18)) for i in range(19)]; ring(F, 'stone', [(m + (s - m) * 0.72, 38.85 + (y - 38.85) * 0.72) for s, y in R], R, 0.1, LIGHT); reveal(F, 'stone', R, 0, 0.1, LIGHT, False)
    for y in (22.0, 25.5, 29.0, 32.5): F.box('stone', 0, F.L, 0, 0.015, y, y + 0.05, dim(G, 0.85), 'b')
    F.done(ends='')
# over the columns: beam, frieze with a medallion a bay, attic
F = T.front((-IN, V1), (IN, V1), TOP, ARC, G, part='ashlar', proud=0.0, yg=lambda s: 0, foot=1.0, seed=4); upper(F, F.L); N = F.dirs()[0]
for i in range(15):
    m = 1.95 + (2 * IN - 3.9) * i / 14; c = 38.85; R = [(m + 0.86 * math.cos(2 * math.pi * j / 18), c + 0.86 * math.sin(2 * math.pi * j / 18)) for j in range(19)]; inner = [(m + (s - m) * 0.66, c + (y - c) * 0.66) for s, y in R]
    ring(F, 'stone', inner, R, 0.12, LIGHT); reveal(F, 'stone', R, 0, 0.12, LIGHT, False); F.quad('glass', [(s, 0.03, y) for s, y in inner[:-1]], 0x3c4650, N)
    if i < 14:
        for g in (-0.34, 0.34): F.box('stone', m + 1.8 + g - 0.13, m + 1.8 + g + 0.13, 0, 0.12, 37.95, 39.75, LIGHT, '')
F.done(ends='')
T.face('stone', [(-IN, DEEP, ARC), (IN, DEEP, ARC), (IN, V1, ARC), (-IN, V1, ARC)], dim(G, 0.8), (0, 0, -1))
for g in (-1, 1): T.face('ashlar', [(g * IN, DEEP, FL), (g * IN, V1, FL), (g * IN, V1, ARC), (g * IN, DEEP, ARC)], dim(G, 0.96), (-g, 0, 0))
F = T.front((-IN, DEEP), (IN, DEEP), ARC, FL - 0.4, WALL, part='ashlar', proud=0.0, yg=lambda s: FL, foot=0.92, seed=5)
for i in range(15):                                                                     # (behind them: an arched door, a tall window, a small one a bay)
    m = 1.95 + (2 * IN - 3.9) * i / 14; o = F.cut(m, 1.75, FL + 0.05, 21.9, 'round', 0.875, 0.5); A_ = curve(m, 0.875, 21.02, 21.02, 21.9, 12); F.quad('glass', [(m - 0.875, -0.5, FL), (m + 0.875, -0.5, FL), *[(s, -0.5, y) for s, y in A_[::-1][1:-1]]], 0x3b444c, F.dirs()[0])
    for s in (-0.8, -0.03, 0.74): F.box('metal', m + s, m + s + 0.06, -0.5, -0.42, FL, 21.0 + (0.8 if abs(s) < 0.1 else 0), IRON, 'b')
    for y in (FL + 1.0, 21.0): F.box('metal', m - 0.87, m + 0.87, -0.5, -0.42, y, y + 0.08, IRON, 'b')
    B = curve(m, 1.12, 21.02, 21.02, 22.14, 12); ring(F, 'stone', A_, B, 0.06, LIGHT); reveal(F, 'stone', B, 0, 0.06, LIGHT, False)
    F.win(m, 1.45, 24.2, 30.4, panes=(3, 8), depth=0.4, case=0.22, cc=LIGHT, cp=0.06, frame=0x5a5348, sill=LIGHT); F.win(m, 1.35, 32.6, 34.4, panes=(3, 2), depth=0.35, case=0.0, frame=0x5a5348, sill=LIGHT)
F.done(ends='')
for i in range(14): T.column(-24.95 + 49.9 * i / 13, -0.15, FL, ARC, 0.88, LIGHT, 'corinthian', 18, 'stone', flutes=False)
T.box('ashlar', -IN, IN, DEEP - 1.0, -1.6, ARC + 0.02, TOP - 0.3, G, 'bsew')
# its other three sides: four rows of windows between the same mouldings
for a, b, n, s in (((H, V1), (H, BACK), 13, 6), ((H, BACK), (-H, BACK), 19, 7), ((-H, BACK), (-H, V1), 13, 8)):
    F = T.front(a, b, TOP, FL - 1.0, G, part='ashlar', proud=0.0, yg=lambda s_: FL, foot=0.9, seed=s); L = F.L; upper(F, L); w = (L - 9.0) / n; e0 = 6.5 if s == 6 else 2.5 if s == 8 else 4.5
    for i in range(n):
        m = e0 + (i + 0.5) * w
        for y0, y1, q in ((19.9, 22.3, 1.3), (24.4, 28.6, 1.35), (30.2, 32.2, 1.3), (33.2, 34.9, 1.3), (41.6, 43.4, 1.2)): F.win(m, q, y0, y1, panes=(2, 4 if y1 - y0 > 3 else 2), depth=0.3, frame=0x5a5348, sill=LIGHT, case=0.16 if y0 == 24.4 else 0, cc=LIGHT, cp=0.05)
    F.done(ends='')
# the roof: its parapet's inside, the two light wells, the chamber's drum and dome between them
RF = 44.4; W0, W1 = -44.5, -36.0; X0, X1 = -14.2, -20.8
def deck(u0, u1, v0, v1, y=RF, c=TIN): T.face('metal', [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], c, (0, 0, 1))
H1 = H - 0.6
wells = [(-26.5, -16.0, -42.5, -13.5), (16.0, 26.5, -42.5, -13.5)]
for a, b, c, d in ((-H1, H1, BACK + 0.6, -42.5), (-H1, H1, -13.5, V1 - 0.6), (-H1, -26.5, -42.5, -13.5), (26.5, H1, -42.5, -13.5), (-16.0, 16.0, -42.5, -13.5)): deck(a, b, c, d)
for u0, u1, v0, v1 in wells:
    for p, q, o in (((u0, v0), (u1, v0), (0, 1, 0)), ((u0, v1), (u1, v1), (0, -1, 0)), ((u0, v0), (u0, v1), (1, 0, 0)), ((u1, v0), (u1, v1), (-1, 0, 0))): T.face('plaster', [(*p, 30), (*q, 30), (*q, RF), (*p, RF)], 0xb9b2a8, o)
    T.face('metal', [(u0, v0, 30), (u1, v0, 30), (u1, v1, 30), (u0, v1, 30)], 0x6b6d70, (0, 0, 1))
for p, q, o in (((-H1, V1 - 0.6), (H1, V1 - 0.6), (0, -1, 0)), ((-H1, BACK + 0.6), (H1, BACK + 0.6), (0, 1, 0)), ((-H1, BACK + 0.6), (-H1, V1 - 0.6), (1, 0, 0)), ((H1, BACK + 0.6), (H1, V1 - 0.6), (-1, 0, 0))): T.face('stone', [(*p, RF), (*q, RF), (*q, TOP), (*p, TOP)], LIGHT, o)
for u0, u1, v0, v1 in ((-H, H, V1 - 0.62, V1 + 0.18), (-H, H, BACK - 0.18, BACK + 0.62), (-H - 0.18, -H1, BACK, V1), (H1, H + 0.18, BACK, V1)): T.face('stone', [(u0, v0, TOP), (u1, v0, TOP), (u1, v1, TOP), (u0, v1, TOP)], LIGHT, (0, 0, 1))
T.lathe('plaster', 0, -28.5, [(13.6, RF), (13.6, RF + 0.8)], 0xc9c4ba, 28, False); T.lathe('metal', 0, -28.5, [(13.8, RF + 0.8), (12.0, RF + 1.6), (6.4, RF + 2.4), (6.4, RF + 3.1), (4.6, RF + 3.4), (0.0, RF + 3.6)], TIN, 28)
for i in range(13): T.box('glass', -26 + 52 * i / 12 - 1.2, -26 + 52 * i / 12 + 1.2, -10.5, -8.2, RF, RF + 0.5, 0x7fa0ae, 'b')

# ------------------------------------------------------------ the terrace: low arcaded wings with their courts, the great steps between two stone cheeks
E, V2 = 70.2, 10.9; GF = lambda u: M.ground(*W_(u, V2 + 1.0))
for g in (-1, 1):
    a, b = sorted((g * 35.4, g * E)); F = T.front((a, V2), (b, V2), 19.1, 9.6, G, part='ashlar', proud=0.0, yg=lambda s, a=a: GF(a + s), foot=0.84, seed=9 + g); n = 9
    for i in range(n):
        m = (i + 0.5) * F.L / n; y0 = GF(a + m) + 0.25; o = F.cut(m, 1.7, y0, 16.6, 'round', 0.85, 0.7); A_ = curve(m, 0.85, 15.75, 15.75, 16.6, 12); F.quad('glass' if i % 3 else 'wood', [(m - 0.85, -0.7, y0), (m + 0.85, -0.7, y0), *[(s, -0.7, y) for s, y in A_[::-1][1:-1]]], 0x3b444c if i % 3 else 0x5b4638, F.dirs()[0])
        B = curve(m, 1.12, 15.75, 15.75, 16.87, 12); ring(F, 'stone', A_, B, 0.07, LIGHT, 2, i); reveal(F, 'stone', B, 0, 0.07, LIGHT, False)
        for s in (-0.42, 0.0, 0.42): F.box('metal', m + s - 0.03, m + s + 0.03, -0.7, -0.62, y0, 16.3, IRON, 'b')
    F.mould(0, F.L, 18.1, [(0, 0), (0.12, 0.05), (0.3, 0.3), (0.34, 0.6), (0, 0.7)], LIGHT, 'stone'); F.done(ends='')
    p, q = (W_(a, V2), W_(b, V2)); S.wall(p, q, top=19.1); T.box('stone', a, b, V2 - 0.5, V2 + 0.08, 18.8, 19.12, LIGHT, 'b')
    # the wing's other sides, its floor and its courts
    e = g * E; o0, o1 = ((e, V2), (e, BACK - 1.0)) if g > 0 else ((e, BACK - 1.0), (e, V2)); F = T.front(o0, o1, 19.8, 9.0, G, part='ashlar', proud=0.0, yg=lambda s: M.ground(*W_(e + g, (V2 - s) if g > 0 else (BACK - 1 + s))), foot=0.86, seed=12)
    for i in range(12): m = (i + 0.7) * F.L / 12.4; y0 = M.ground(*W_(e + g, (V2 - m) if g > 0 else (BACK - 1 + m))); (F.win(m, 1.5, max(13.6, y0 + 1.0), 17.6, panes=(2, 3), depth=0.3, frame=0x5a5348, sill=LIGHT) if y0 < 15.8 else None)
    F.done(ends=''); S.wall(W_(*o0), W_(*o1), top=19.8)
    CT = [(42.5, 65.0, -48.0, -37.0), (42.5, 65.0, -24.0, -8.0)]
    for u0, u1, v0, v1 in CT:
        u0, u1 = sorted((g * u0, g * u1)); T.face('stone', [(u0, v0, 14.0), (u1, v0, 14.0), (u1, v1, 14.0), (u0, v1, 14.0)], 0x9aa07c, (0, 0, 1))
        for p, q, o in (((u0, v0), (u1, v0), (0, 1, 0)), ((u0, v1), (u1, v1), (0, -1, 0)), ((u0, v0), (u0, v1), (1, 0, 0)), ((u1, v0), (u1, v1), (-1, 0, 0))):
            T.face('ashlar', [(*p, 14), (*q, 14), (*q, 19.8), (*p, 19.8)], G, o); L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / 3.2)
            for i in range(n): s = (i + 0.5) / n; w = 0.65 / L; P = lambda e_, y: (p[0] + (q[0] - p[0]) * e_ + o[0] * 0.03, p[1] + (q[1] - p[1]) * e_ + o[1] * 0.03, y); T.face('glass', [P(s - w, 15.0), P(s + w, 15.0), P(s + w, 17.4), P(s - w, 17.4)], 0x414b54, o)
    r0, r1 = sorted((g * H, g * E)); cu = sorted((g * 42.5, g * 65.0))
    def floor(u0, u1, v0, v1, y):
        T.face('slabs', [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], 0xc4bcb4, (0, 0, 1))
    for v0, v1 in ((BACK - 1.0, -48.0), (-37.0, -24.0), (-8.0, 0.0)): floor(r0, r1, v0, v1, 19.8)
    for v0, v1 in ((-48.0, -37.0), (-24.0, -8.0)): floor(r0, cu[0], v0, v1, 19.8); floor(cu[1], r1, v0, v1, 19.8)
    T.face('stone', [(r0, 0.0, FL), (r1, 0.0, FL), (r1, 0.0, 19.8), (r0, 0.0, 19.8)], LIGHT, (0, 1, 0)); S.wall(W_(r0, 0.0), W_(r1, 0.0), top=20.4)
    F = T.front((r1, BACK - 1.0), (r0, BACK - 1.0), 19.8, 13.0, G, part='ashlar', proud=0.0, yg=lambda s: 18.0, foot=0.95, seed=15); F.done(ends='')
    # the stone houses at the foot of the steps' two sides
    a, b = sorted((g * 27.6, g * 35.4)); T.box('ashlar', a, b, 5.95, 13.4, 10.5, 19.15, G, 'b'); T.box('stone', a - 0.12, b + 0.12, 5.5, 13.52, 18.75, 19.17, LIGHT, 'b'); m = (a + b) / 2; T.face('glass', [(m - 1.6, 13.44, 15.95), (m + 1.6, 13.44, 15.95), (m + 1.6, 13.44, 18.2), (m - 1.6, 13.44, 18.2)], 0x38414a, (0, 1, 0)); [T.box('metal', m + s - 0.05, m + s + 0.05, 13.4, 13.5, 15.95, 18.2, IRON, 'b') for s in (-1.6, -0.53, 0.53, 1.6)]
    Q = [W_(b, 5.6), W_(a, 5.6), W_(a, 13.4), W_(b, 13.4), W_(b, 5.6)]; S.wall(*Q[1:4], top=19.2); S.wall(Q[3], Q[4], top=19.2); S.wall(Q[0], Q[1], top=19.2)
paved(S, k, [W_(-E, 0.0), W_(E, 0.0), W_(E, V2 - 0.5), W_(27.6, V2 - 0.5), W_(27.6, 5.95), W_(-27.6, 5.95), W_(-27.6, V2 - 0.5), W_(-E, V2 - 0.5)], FL, 0xc4bcb4, drive=False)
S.slab([W_(-E, DEEP), W_(E, DEEP), W_(E, V2 - 0.5), W_(27.6, V2 - 0.5), W_(27.6, 4.5), W_(-27.6, 4.5), W_(-27.6, V2 - 0.5), W_(-E, V2 - 0.5)], FL)
T.face('slabs', [(-IN, DEEP, FL), (IN, DEEP, FL), (IN, 0.0, FL), (-IN, 0.0, FL)], 0xc4bcb4, (0, 0, 1))
yb, RUN, STONE = 12.0, 17.6, 0xd2bcab; steps(S, k, W_(-27.6, 5.9), W_(27.6, 5.9), RUN, yb, FL, STONE, rise=0.155); y1 = FL - (FL - yb) * (13.4 - 5.9) / RUN
for g in (-1, 1):                                                                       # (they go on past the stone houses, wider)
    a, b = sorted((g * 27.6, g * 35.2)); steps(S, k, W_(a, 13.4), W_(b, 13.4), RUN - 7.5, yb, y1, STONE, rise=0.155); u = g * 35.35; o = [W_(u, 13.4), W_(u, 23.0)]
    T.face('ashlar', [(u, 13.4, 11.5), (u, 23.5, 11.5), (u, 23.5, yb), (u, 13.4, y1 + 0.02)], G, (g, 0, 0)); S.wall(*(o if g < 0 else o[::-1]), top=y1, low=11)
for u in (-13.8, 0.0, 13.8):
    for y in (0.45, 0.9): f.bar('metal', (*T.P(u, 6.0), FL + y), (*T.P(u, 23.4), yb + y), 0.05, 0.05, IRON, 'be')
    for i in range(7): v = 6.1 + 17.2 * i / 6; y = FL - (FL - yb) * (v - 5.9) / RUN; T.small().bar('metal', (u, v, y - 0.05), (u, v, y + 0.9), 0.05, 0.05, IRON, 'be')
# what a car meets of the block: its front walls and the columns
for a, b in ((-H, -IN), (IN, H)): S.wall(W_(a, V1), W_(b, V1), top=40)
for g in (-1, 1): S.wall(*([W_(-IN, DEEP), W_(-IN, V1)] if g < 0 else [W_(IN, V1), W_(IN, DEEP)])[::-1], top=40, both=True)
S.wall(W_(-IN, DEEP), W_(IN, DEEP), top=40)
for i in range(14): S.post(*W_(-24.95 + 49.9 * i / 13, -0.15), 0.95, 36)
# the lawn's low wall of rough granite along the tramway
L_ = [(-620.4, 9520.0), (-613.0, 9548.0), (-607.2, 9575.0), (-602.2, 9602.0)]
granite_wall(S, k, L_[::-1], [M.ground(*p) + 0.45 for p in L_[::-1]], 0xcdb3a2, part='rubble', t=0.45, coping=0.16, over=0.03)
S.house(1138, -684.6, 9580, hide=True, roof=True, r=140, reach=90)
c = [W_(0, 0)]; q = W_(0, 6.0); S.free(q[0], q[1], A, E + 3, 14.0); x = [W_(u, v) for u, v in ((-E, -12), (E, -12), (E, 14), (-E, 14))]; S.drop(1138, min(p[0] for p in x) - 1, min(p[1] for p in x) - 1, max(p[0] for p in x) + 1, max(p[1] for p in x) + 1)
S.clear(*[W_(u, v) for u, v in ((-36, V1), (36, V1), (36, 21), (-36, 21))])
k.shade(2.2, 26, 0.7, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
S.save({'main': k, 'fine': f})
