"""The House of the Blackheads from inside: in from the square by the great door, the guild's old cabinet with its silver, then through the gable's arches into the festival
hall, and out by one of the five glass doors to the side street. Outer walls, windows and doors stand where melngalvji.py has them. What the two rooms look like is off the
house's own photographs of its Celebration hall and its historical cabinets: cream walls over dark wood, the coved ceiling of gilded plaster with the great painted oval,
crystal chandeliers, kings on horseback in broad gilt frames, green benches of gilded wood; next door terracotta panels between stencilled pilasters under a dark coffered
ceiling, the long carved table, the tiled stove. Where the rooms lie is a guess (no floor plan was found; the real festival hall is a floor higher, its stage recess on a long side).
The great door is 2.6 m wide where the real one is 1.9, the side one 3.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/melngalvjiin.py"""
from inside import *

A, DEG, F0 = (505.07, 481.87), 158.44, 5.6; a = math.radians(DEG); uv = lambda x, z: ((x - A[0]) * math.cos(a) + (z - A[1]) * math.sin(a), -(x - A[0]) * math.sin(a) + (z - A[1]) * math.cos(a))
FA, FB, WA, SA, SB = (498.52, 474.28), (483.55, 482.50), (485.61, 489.56), (494.53, 512.09), (513.75, 506.62)
IN = [tuple(p) for p in Polygon([uv(*p) for p in (FA, FB, (485.9, 489.45), SA, SB, A, (502.35, 482.95))]).buffer(-0.65, join_style=2).exterior.coords[:-1]]
Y1, Y2 = 9.9, 15.45; start('melngalvji', A, DEG, IN, F0, Y2, Y2); k = kit('in'); parts.hold(0.4); IVORY, SAGE, TERRA = 0xf5ecdc, 0xa3b2a2, 0xc87c4e
at = lambda P, Q, s, o=0.65: uv(P[0] + (Q[0] - P[0]) * s / math.dist(P, Q) - (Q[1] - P[1]) * o / math.dist(P, Q) * E, P[1] + (Q[1] - P[1]) * s / math.dist(P, Q) + (Q[0] - P[0]) * o / math.dist(P, Q) * E)
E = 1; E = 1 if H.poly.buffer(0.1).contains(Point(at(FA, FB, 5.45, 0.8))) else -1
print('ground', [round(land(*p), 2) for p in ((10, 4), (10, -10), (4, -20), at(FA, FB, 5.45, -2), at(WA, SA, 12.3, -2))])
G = at(FA, FB, 5.45); W = at(WA, SA, 12.3)
gate = way('square', G, 2.6, 0.65, 2.6, head=4.1, spring=3.0, rise=1.12, part='lit slabs', col=STONE, seen=0.0, out=1.2)
side = way('street', W, 3.0, 0.65, 2.4, head=2.72, part='lit slabs', col=STONE, seen=0.36, out=1.2)
WINS = [(*at(FA, FB, m), 1.35, 6.45, 8.4, dict(rise=0, lights=2, plain=True)) for m in (1.4, 9.47, 12.42, 15.35)] + [(*at(FB, (486.12, 489.33), m), 1.35, 6.45, 8.4, dict(rise=0, lights=2, plain=True)) for m in (1.95, 4.45)]
WINS += [(*at(WA, SA, m), 1.95, 10.62, 14.05, dict(rise=0.97, lights=4, plain=True)) for m in (2.95, 7.5, 12.1, 16.7, 21.25)] + [(*at(WA, SA, m), 1.35, F0 + 0.1, 8.3, dict(rise=0, lights=2, plain=True)) for m in (2.6, 7.4, 17.1, 21.6)]
WINS += [(*at(SA, SB, 4.6), 1.7, 8.7, 11.5, dict(rise=0.85, lights=3, plain=True)), (*at(SA, SB, 9.7), 2.6, 6.6, 9.1, dict(rise=0, lights=4, plain=True))]
top = lambda l: Y1 if l.p(l.L / 2)[1] > 0 else Y2
walls_(k, WINS, top, base=(1.35, 'lit wood', MAHOG), holes=[(G, gate), (W, side)], case=('lit wood', MAHOG), deep=0.45, look=lambda l: ('lit render', SAGE if l.p(l.L / 2)[1] > 0 else IVORY))
HALL, LOBBY = H.poly.intersection(box(-9, -99, 99, -0.65)), H.poly.intersection(box(-9, 0.12, 99, 99)); lobby = lambda l: l.p(l.L / 2)[1] > 0
R = [Line(l.b, l.a, (-l.n[0], -l.n[1])) for l in H.G]; on = lambda r, p, d=0.45: abs(r.off(*p)) < d and 0 < r.at(*p) < r.L
def taken(r, y0, y1):
    """What of a wall is window or door between two heights."""
    return [(r.at(q[0], q[1]), q[2] + 0.5) for q in WINS if on(r, q[:2]) and q[3] - 0.2 < y1 and q[4] + 0.2 > y0] + [(r.at(*p), w + 0.6) for p, w in ((G, 2.6), (W, 3.0)) if on(r, p) and y0 < F0 + 3.4]


for r in R:                                                                 # (what holds a window's panes: dark wood behind them, its bars in the gaps)
    for q in WINS:
        if on(r, q[:2]): o = q[5]; rise = o['rise'] or 0; plate(k, r, Polygon(pts(r.at(q[0], q[1]), q[2], q[3], q[4] - rise, rise, 5)), 'lit wood', MAHOGD, 3.0, -0.445)
artfloor(k, HALL, F0, 'parquet', 1.3, 0xe3bd8c); artfloor(k, H.poly.intersection(box(-9, -0.65, 99, 99)), F0, 'parquet', 1.1, 0xc9a074)

# the gable between the two: three arches framed in dark wood, the musicians' gallery over them with red cloth hung under it
u0, u1 = HALL.bounds[0], HALL.bounds[2]; L0, L1 = LOBBY.intersection(box(-9, 0.12, 99, 0.3)).bounds[::2]
g = line((u0, -0.65), (u1, -0.65), (0, -1)); b_ = line((u0, 0.12), (u1, 0.12), (0, 1)); m = [L0 + (L1 - L0) * f for f in (0.18, 0.5, 0.82)]; P = [pts(q - u0, 4.0, F0, F0 + 2.3, 1.55) for q in m]; cut = unary_union([Polygon(p) for p in P])
for l, x0, x1, y1, c in ((g, 0, g.L, Y2, IVORY), (b_, L0 - u0, L1 - u0, Y1, SAGE)):
    w = box(x0, F0, x1, y1).difference(cut); plate(k, l, w.intersection(box(-9, F0, 99, F0 + 1.35)), 'lit wood', MAHOG); plate(k, l, w.difference(box(-9, F0, 99, F0 + 1.35)), 'lit render', c)
    for p in P: casing(k, l, p, 0.24, 0.07, 'lit wood', MAHOGD)
for p in P: reveal(k, g, p, 0, -0.77, 'lit wood', MAHOG)
e = [L0 - 0.3, *[x for q in m for x in (q - 2, q + 2)], L1 + 0.3]; x0, x1 = m[0] - 2.6, m[2] + 2.6
for a_, c in zip(e[::2], e[1::2]): post((a_ + c) / 2, -0.27, (c - a_) / 2, 0.4, Y2)
k.box('lit boards', x0, x1, -2.9, -0.65, 10.0, 10.3, MAHOG, ''); k.box('lit wood', x0 - 0.08, x1 + 0.08, -3.0, -2.66, 9.86, 10.02, MAHOGD, ''); k.box('lit wood', x0 - 0.05, x1 + 0.05, -2.96, -2.66, 11.15, 11.29, MAHOGD, '')
for i in range(int((x1 - x0) / 0.42) + 1): k.lathe('lit wood', x0 + 0.42 * i, -2.8, [(0.1, 10.3), (0.05, 10.42), (0.12, 10.62), (0.05, 11.0), (0.09, 11.15)], MAHOG, 5, cap=False)
for q in (x0, (m[0] + m[1]) / 2, (m[1] + m[2]) / 2, x1): k.box('lit wood', q - 0.2, q + 0.2, -3.02, -2.62, 10.0, 11.4, MAHOGD, ''); k.lathe('lit paint', q, -2.82, [(0.05, 11.4), (0.16, 11.55), (0.02, 11.78)], GILT, 7, cap=False)
for q in m:
    for s in (-2.4, 2.4): k.box('lit wood', q + s - 0.17, q + s + 0.17, -2.4, -0.65, 9.2, 10.0, MAHOGD, 't')
f_ = line((x0, -2.96), (x1, -2.96), (0, -1)); swag(k, f_, 0, f_.L, 9.88, 0.75, 14, o=0.02)
for q in m:
    for s in (-1, 1): drape(k, g, q - u0 + s * 2.16, 0.62, F0 + 0.05, 9.0, tie=s)

# along the walls: panels in the dado, its rail, the plaster cove with a green line under it, the pictures, the benches
ROOM = [(r, Y1 if lobby(r) else Y2) for r in R] + [(g, Y2), (b_, Y1)]; skip = lambda r: [(q - u0, 4.5) for q in m] if r in (g, b_) else []
for r, y in ROOM:
    lo, hi = (L0 - u0, L1 - u0) if r is b_ else (0, r.L); low = y == Y1; fit = lambda T: [(max(lo, a_), min(hi, c)) for a_, c in T if min(hi, c) - max(lo, a_) > 0.35]
    for a_, c in fit(free_(r, taken(r, F0, F0 + 1.35) + skip(r), 0)):
        r.block(k, 'lit wood', a_, c, 0, 0.09, F0 + 1.35, F0 + 1.45, MAHOGD, 'i'); r.block(k, 'lit wood', a_, c, 0, 0.05, F0, F0 + 0.18, MAHOGD, 'ib'); n = max(1, round((c - a_) / 1.05))
        for i in range(n): r.block(k, 'lit wood', a_ + (c - a_) * i / n + 0.12, a_ + (c - a_) * (i + 1) / n - 0.12, 0, 0.035, F0 + 0.32, F0 + 1.2, dim(MAHOG, 1.16), 'i')
    if low:                                                                 # (the cabinet: panels of terracotta in grey green, pilasters with an old gold stencil between them)
        for a_, c in fit(free_(r, taken(r, F0 + 1.45, Y1 - 0.5) + skip(r), 0.05)):
            n = max(1, round((c - a_) / 2.6)); w = 0.42 if c - a_ > 1.3 else 0
            for i in range(n):
                s0, s1 = a_ + (c - a_) * i / n, a_ + (c - a_) * (i + 1) / n
                if w: art('stencil', k, r, s0 + 0.27, F0 + 1.55, w, Y1 - F0 - 2.0, 0.03)
                s0 += 0.62 if w else 0.12; s1 -= 0.12
                if s1 - s0 > 0.25: r.block(k, 'lit paint', s0 - 0.05, s1 + 0.05, 0, 0.02, F0 + 1.65, Y1 - 0.5, 0x5e6e62, 'i'); r.sheet(k, 'lit render', s0, s1, F0 + 1.7, Y1 - 0.55, TERRA, 0.026)
        r.block(k, 'lit wood', lo, hi, 0, 0.22, Y1 - 0.4, Y1 - 0.22, MAHOGD, 'i'); r.block(k, 'lit wood', lo, hi, 0, 0.36, Y1 - 0.22, Y1, MAHOG, 'i')
    else:
        r.block(k, 'lit paint', 0, r.L, 0, 0.12, y - 1.42, y - 1.34, GILT, 'i'); r.block(k, 'lit paint', 0, r.L, 0, 0.1, y - 1.34, y - 1.22, 0x5f8a7c, 'i'); r.block(k, 'lit paint', 0, r.L, 0, 0.2, y - 1.22, y - 1.12, IVORY, 'i')
        a_, c = (0, r.L) if r.r else (r.L, 0); t = 1 if r.r else -1; q = lambda o, z: ([r.P(a_ + t * o, o, z)], [r.P(c - t * o, o, z)]); A, B = q(0.16, y - 1.12); C_, D_ = q(1.25, y - 0.03); artstrip(k, 'stucco', A + B, C_ + D_, (r.N[0], r.N[1], -1.0))
C = HALL.centroid; cu, cv = C.x, C.y; tiles(k, 'lit render', HALL, Y2, 2.4, 0xfbf5ea, -1); el = lambda ru, rv, y, n=32: [(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n), y) for i in range(n + 1)]
artdisc(k, 'sky', lambda x, y: (cu + 4.7 * y, cv + 6.6 * x, Y2 - 0.05), (0, 0, -1), 28, 3); artstrip(k, 'stucco', el(4.65, 6.55, Y2 - 0.06), el(5.6, 7.5, Y2 - 0.16), (0, 0, -1), width=2.1); tiles(k, 'lit paint', Polygon([p[:2] for p in el(5.72, 7.62, 0)]).difference(Polygon([p[:2] for p in el(5.56, 7.46, 0)])), Y2 - 0.18, 3.0, GILT, -1)
for s in (-1, 1):                                                           # (the two round grilles beside the painting, a chandelier under each)
    v = cv + s * 9.2; ro = lambda r, n=16: Polygon([(cu + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n)) for i in range(n)]); tiles(k, 'lit paint', ro(1.0), Y2 - 0.06, 3.0, 0x7a5e34, -1); [tiles(k, 'lit paint', ro(r).difference(ro(r - 0.09)), Y2 - 0.08, 3.0, 0xc79a4e, -1) for r in (0.3, 0.55, 0.8)]; tiles(k, 'lit paint', ro(1.25).difference(ro(0.98)), Y2 - 0.1, 3.0, GILT, -1); crystal(k, cu, v, 12.0, 0.95, Y2 - 0.1, 7)
for u in (cu - 6.0, cu + 6.0):
    for v in (cv - 7.6, cv, cv + 6.6): crystal(k, u, v, 11.8, 1.05, Y2 - 0.1, 7)

far, blind = next(r for r in R if not lobby(r) and 15 < r.L < 21 and abs(r.d[0]) > 0.9), next(r for r in R if not lobby(r) and r.L > 20 and r.p(r.L / 2)[0] < 4)
for i, (s, n) in enumerate(((2.3, 'portrait1'), (8.0, 'rider0'), (12.4, 'portrait0'), (16.8, 'rider1'), (22.6, 'portrait2'))): big = n[0] == 'r'; gilded(k, blind, n, s, F0 + (2.3 if big else 2.6), 2.9 if big else 1.9)
for s, c in ((5.1, False), (19.8, True)): doorcase(k, blind, s, 1.7, 2.9, clock=c)
for s, w in ((2.3, 2.2), (8.0, 2.4), (10.9, 0.75), (12.4, 0.75), (13.9, 0.75), (16.8, 2.4), (22.6, 2.2)): settee(k, blind, s, w)
street = next(r for r in R if not lobby(r) and r.L > 20 and r is not blind)
for a_, c in free_(street, taken(street, F0, F0 + 2.7), 0.3):               # (mirrors as tall as the doors between the low windows, a bench under each)
    if c - a_ < 1.5: continue
    s = (a_ + c) / 2; art('gilt', k, street, s, F0 + 4.35, 1.5, 0.3, 0.09); street.block(k, 'lit paint', s - 0.62, s + 0.62, 0, 0.07, F0 + 1.5, F0 + 4.3, GILT, 'i'); [street.sheet(k, 'lit render', s - 0.52, s + 0.52, F0 + 1.6 + 0.65 * i, F0 + 1.6 + 0.65 * (i + 1), mixed(0xc9ccd0, 0xf4f0e6, i / 3), 0.075) for i in range(4)]; settee(k, street, s, min(2.2, c - a_ - 0.3))
# the far end: the stage's red curtain between dark columns, a grand piano before it
T = free_(far, taken(far, F0, F0 + 6), 0.4); a_, c = max(T, key=lambda q: q[1] - q[0]); s = (a_ + c) / 2; w = min(5.6, c - a_ - 1.6); far.block(k, 'lit wood', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.04, F0, F0 + 4.4, MAHOGD, 'i')
drape(k, far, s, w, F0 + 0.05, F0 + 4.1, dim(VELVET, 0.85), 0.08); swag(k, far, s - w / 2, s + w / 2, F0 + 4.3, 0.85, 5, o=0.16); doorcase(k, far, s, w, 4.4, leaf=False, o=0.34)
for q in (s - w / 2 - 1.9, s + w / 2 + 1.9):
    if a_ + 0.9 < q < c - 0.9: gilded(k, far, 'portrait0' if q < s else 'portrait1', q, F0 + 2.5, 1.35, f=0.26)
pu, pv = far.p(s, 2.3); O = [(-0.75, -0.7), (0.75, -0.7), (0.75, 0.55), (0.62, 1.05), (0.25, 1.35), (-0.3, 1.4), (-0.75, 1.1)]; O = [(pu + x, pv + y) for x, y in O]
tiles(k, 'lit paint', Polygon(O), F0 + 1.0, 0.7, 0x2c2628, 1); [k.face('lit paint', [(*p, F0 + 0.68), (*q, F0 + 0.68), (*q, F0 + 1.0), (*p, F0 + 1.0)], 0x3a3234, (p[1] - q[1], q[0] - p[0], 0) if Polygon(O).exterior.is_ccw is False else (q[1] - p[1], p[0] - q[0], 0)) for p, q in zip(O, O[1:] + O[:1])]
k.box('lit paint', pu - 0.66, pu + 0.66, pv - 0.92, pv - 0.7, F0 + 0.68, F0 + 0.8, 0xf2ece0, ''); k.box('lit paint', pu - 0.35, pu + 0.35, pv - 1.5, pv - 1.15, F0 + 0.4, F0 + 0.5, 0x3a3234, ''); [k.box('lit paint', pu + x - 0.05, pu + x + 0.05, pv + y - 0.05, pv + y + 0.05, F0, F0 + 0.68, 0x3a3234, 'tb') for x, y in ((-0.6, -0.55), (0.6, -0.55), (0, 1.1))]
k.face('lit paint', [(pu + 0.75, pv - 0.6, F0 + 1.02), (pu + 0.75, pv + 1.0, F0 + 1.02), (pu + 0.05, pv + 1.2, F0 + 2.0), (pu + 0.0, pv - 0.6, F0 + 2.0)], 0x3a3234, (-0.7, 0, -0.7)); k.face('lit paint', [(pu + 0.75, pv - 0.6, F0 + 1.03), (pu + 0.75, pv + 1.0, F0 + 1.03), (pu + 0.05, pv + 1.2, F0 + 2.02), (pu + 0.0, pv - 0.6, F0 + 2.02)], 0x2c2628, (0.7, 0, 0.7)); post(pu, pv + 0.1, 0.8, 1.35, F0 + 1.6)

# the cabinet: its dark coffered ceiling with a pale eight-cornered field, the table, the stove, the sideboard, the silver
bu, bv = (L0 + L1) / 2 + 0.6, 4.1; oc = lambda a_, b: Polygon([(bu + x * a_, bv + y * b) for x, y in ((-1, -.45), (-.6, -1), (.6, -1), (1, -.45), (1, .45), (.6, 1), (-.6, 1), (-1, .45))]); artfloor(k, LOBBY.difference(oc(3.6, 2.5)), Y1, 'coffer', 1.5, 0xc07c58, -1, 1.25, (bu, bv)); tiles(k, 'lit wood', oc(3.6, 2.5).difference(Point(bu, bv).buffer(0.4, 4)), Y1 + 0.12, 1.2, 0xd9a970, -1)
q = list(oc(3.6, 2.5).exterior.coords); Q = list(oc(3.3, 2.2).exterior.coords)
for i in range(8): k.face('lit wood', [(*q[i], Y1 - 0.08), (*q[i + 1], Y1 - 0.08), (*Q[i + 1], Y1 + 0.1), (*Q[i], Y1 + 0.1)], MAHOGD, (bu - (q[i][0] + q[i + 1][0]) / 2, bv - (q[i][1] + q[i + 1][1]) / 2, -2.0))
for r_, y, c in ((0.86, 0.04, 0xa87646), (0.62, 0.0, 0xc99458), (0.3, -0.05, 0x9a6a3e)): tiles(k, 'lit wood', Point(bu, bv).buffer(r_, 4), Y1 + y, 3.0, c, -1)
crystal(k, bu, bv, 8.2, 0.75, Y1 - 0.05, 8, 8)
for u in (L0 + 2.2, L1 - 1.9): crystal(k, u, 4.0, 8.5, 0.5, Y1 - 0.05, 6, 6, 1)
for u in ((m[0] + m[1]) / 2, (m[1] + m[2]) / 2): H.lamps.append((u, 1.6, 8.6, 2.5))
tu = L1 - 4.4; BLK = 0x4a3530; k.box('lit wood', tu - 2.3, tu + 2.3, 3.5, 4.6, F0 + 0.7, F0 + 0.8, BLK, ''); k.box('lit wood', tu - 2.1, tu + 2.1, 3.62, 4.48, F0 + 0.58, F0 + 0.7, dim(BLK, 0.8), 't'); post(tu, 4.05, 2.4, 1.15, F0 + 1.2)
for x in (-1.9, 1.9):
    for y in (3.75, 4.35): k.lathe('lit wood', tu + x, y, [(0.1, F0), (0.05, F0 + 0.1), (0.12, F0 + 0.32), (0.06, F0 + 0.58)], BLK, 6, cap=False)
def carved(u, v, s):
    """A high carved chair in red leather, its back to the side s."""
    k.box('lit wood', u - 0.26, u + 0.26, v - 0.26, v + 0.26, F0 + 0.4, F0 + 0.47, BLK, 'b'); k.box('lit render', u - 0.21, u + 0.21, v - 0.21, v + 0.21, F0 + 0.47, F0 + 0.52, VELVET, 'b'); a_, b = sorted((v + s * 0.2, v + s * 0.28)); k.box('lit wood', u - 0.26, u + 0.26, a_, b, F0 + 0.47, F0 + 1.3, BLK, 'b'); a_, b = sorted((v + s * 0.17, v + s * 0.31)); k.box('lit render', u - 0.18, u + 0.18, a_, b, F0 + 0.68, F0 + 1.05, VELVET, 'tb')
    for x in (-0.24, 0.24): k.lathe('lit wood', u + x, v + s * 0.24, [(0.05, F0 + 1.28), (0.06, F0 + 1.4), (0.01, F0 + 1.5)], BLK, 5, cap=False); [k.box('lit wood', u + x - 0.03, u + x + 0.03, v + z - 0.03, v + z + 0.03, F0, F0 + 0.4, BLK, 'tb') for z in (-0.22, 0.22)]


for i in range(5): [carved(tu - 1.8 + 0.9 * i, 4.05 + s * 0.8, s) for s in (-1, 1)]
def candles(u, v, y, n=5, h=0.5, col=GILT):
    """A branched candlestick."""
    k.lathe('lit paint', u, v, [(0.14, y), (0.03, y + 0.06), (0.05, y + h * 0.5), (0.025, y + h)], col, 6, cap=False); H.lamps.append((u, v, y + h + 0.3, 0.8))
    for i in range(n): r_ = 0 if i == 0 else 0.24; a_ = i * 2 * math.pi / max(1, n - 1); p = (u + r_ * math.cos(a_), v + r_ * math.sin(a_)); k.bar('lit paint', (u, v, y + h * 0.7), (*p, y + h), 0.02, 0.02, col, 'az') if i else None; k.lathe('lit render', *p, [(0.018, y + h), (0.018, y + h + 0.26)], 0xf4ecdc, 4, cap=False); k.lathe('lamp', *p, [(0.018, y + h + 0.26), (0.004, y + h + 0.36)], 0xffdf9c, 4, cap=False)


for x in (-1.2, 0.9): candles(tu + x, 4.05, F0 + 0.8)
for u, v in ((L0 + 0.9, 7.6), (L1 - 0.7, 6.0)): k.lathe('lit wood', u, v, [(0.24, F0), (0.08, F0 + 0.1), (0.06, F0 + 0.7), (0.12, F0 + 1.05), (0.2, F0 + 1.12)], BLK, 8, cap=False); candles(u, v, F0 + 1.12, 6, 0.6); post(u, v, 0.24, 0.24, F0 + 2)
for u in ((m[0] + m[1]) / 2, (m[1] + m[2]) / 2): showcase(k, u, 0.42, 1.1, 0.6, F0)
u, v = L1 - 0.95, 0.75; k.box('lit paint', u - 0.55, u + 0.55, v - 0.5, v + 0.5, F0, F0 + 0.3, 0x4a4648, 'b')             # (the stove: black tiles with a little gold on their edges)
for i, (y0, y1, z) in enumerate(((0.3, 1.5, 0.5), (1.6, 2.7, 0.43), (2.8, 3.3, 0.3))):
    k.box('lit paint', u - z, u + z, v - z, v + z, F0 + y0, F0 + y1, 0x3c3a3e, 'b'); k.box('lit paint', u - z - 0.07, u + z + 0.07, v - z - 0.07, v + z + 0.07, F0 + y1, F0 + y1 + 0.1, 0x57504c, ''); n = max(2, round((y1 - y0) / 0.4))
    for j in range(n):
        for x in range(2): y = F0 + y0 + (y1 - y0) * j / n; w = z - 0.05; k.box('lit paint', u - z - 0.02, u - z, v - z + 0.05 + x * w, v - z + w + x * w, y + 0.05, y + (y1 - y0) / n - 0.04, 0x8a6f42, 'e'); k.box('lit paint', u - z + 0.05 + x * w, u - z + w + x * w, v + z, v + z + 0.02, y + 0.05, y + (y1 - y0) / n - 0.04, 0x8a6f42, 'n')
post(u, v, 0.6, 0.6, F0 + 3)
west = next(r for r in R if lobby(r) and r.p(r.L / 2)[0] < 5 and r.L > 5); s = west.L / 2; gilded(k, west, 'view', s, F0 + 2.55, 2.9, 1.1, 0.14); west.block(k, 'lit wood', s - 1.4, s + 1.4, 0.02, 0.62, F0, F0 + 1.05, BLK, 'i'); west.block(k, 'lit wood', s - 1.46, s + 1.46, 0.02, 0.68, F0 + 1.05, F0 + 1.12, dim(BLK, 1.3), 'i'); [west.block(k, 'lit wood', s - 1.3 + 0.67 * i, s - 0.72 + 0.67 * i, 0.62, 0.65, F0 + 0.2, F0 + 0.9, dim(BLK, 1.35), 'i') for i in range(4)]; post(*west.p(s, 0.35), 1.45, 0.35, F0 + 1.3, west.d)
for x in (-1.0, 1.0): candles(*west.p(s + x, 0.35), F0 + 1.12, 5, 0.45)
k.lathe('lit paint', *west.p(s, 0.35), [(0.16, F0 + 1.12), (0.05, F0 + 1.2), (0.2, F0 + 1.42), (0.1, F0 + 1.55), (0.02, F0 + 1.8)], 0xeef0f4, 9, cap=False)
for r in R:                                                                 # (red cloth at the cabinet's windows)
    if not lobby(r): continue
    for q in WINS:
        if on(r, q[:2]): s = r.at(q[0], q[1]); [drape(k, r, s + z * (q[2] / 2 + 0.1), 0.42, F0 + 0.75, q[4] + 0.3, tie=z) for z in (-1, 1)]; swag(k, r, s - q[2] / 2 - 0.35, s + q[2] / 2 + 0.35, q[4] + 0.42, 0.5, 3)
H.bright = 0.55
b = HALL.bounds; shine(b, Y2, k=0.5, blur=5); b = LOBBY.bounds; shine(b, Y1, k=0.5, blur=5)       # (waxed parquet)
done(power=1.0)
