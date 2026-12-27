"""The House of the Blackheads from inside: in from the square by the great door, a low hall with the guild's silver, then through the gable's arches into the festival
hall, and out by one of the five glass doors to the side street. Outer walls, windows and doors stand where melngalvji.py has them; no floor plan of the house was found, so
the way its rooms lie is a guess (the real festival hall is a floor higher). The great door is 2.6 m wide where the real one is 1.9, the side one 3.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/melngalvjiin.py"""
from inside import *

A, DEG, F0 = (505.07, 481.87), 158.44, 5.6; a = math.radians(DEG); uv = lambda x, z: ((x - A[0]) * math.cos(a) + (z - A[1]) * math.sin(a), -(x - A[0]) * math.sin(a) + (z - A[1]) * math.cos(a))
FA, FB, WA, SA, SB = (498.52, 474.28), (483.55, 482.50), (485.61, 489.56), (494.53, 512.09), (513.75, 506.62)
IN = [tuple(p) for p in Polygon([uv(*p) for p in (FA, FB, (485.9, 489.45), SA, SB, A, (502.35, 482.95))]).buffer(-0.65, join_style=2).exterior.coords[:-1]]
Y1, Y2 = 9.9, 14.35; start('melngalvji', A, DEG, IN, F0, Y2, Y2); k = kit('in'); PINK, IVORY, GREEN = 0xecd2c8, 0xf4eadb, 0xc4d2c4
at = lambda P, Q, s, o=0.65: uv(P[0] + (Q[0] - P[0]) * s / math.dist(P, Q) - (Q[1] - P[1]) * o / math.dist(P, Q) * E, P[1] + (Q[1] - P[1]) * s / math.dist(P, Q) + (Q[0] - P[0]) * o / math.dist(P, Q) * E)
E = 1; E = 1 if H.poly.buffer(0.1).contains(Point(at(FA, FB, 5.45, 0.8))) else -1
print('ground', [round(land(*p), 2) for p in ((10, 4), (10, -10), (4, -20), at(FA, FB, 5.45, -2), at(WA, SA, 12.3, -2))])
G = at(FA, FB, 5.45); W = at(WA, SA, 12.3)
gate = way('square', G, 2.6, 0.65, 2.6, head=4.1, spring=3.0, rise=1.12, part='lit slabs', col=STONE, seen=0.0, out=1.2)
side = way('street', W, 3.0, 0.65, 2.4, head=2.72, part='lit slabs', col=STONE, seen=0.36, out=1.2)
WINS = [(*at(FA, FB, m), 1.35, 6.45, 8.4, dict(rise=0, lights=2, plain=True, power=1.4)) for m in (1.4, 9.47, 12.42, 15.35)] + [(*at(FB, (486.12, 489.33), m), 1.35, 6.45, 8.4, dict(rise=0, lights=2, plain=True, power=1.4)) for m in (1.95, 4.45)]
WINS += [(*at(WA, SA, m), 1.95, 10.62, 14.05, dict(rise=0.97, lights=4, plain=True, power=2.6)) for m in (2.95, 7.5, 12.1, 16.7, 21.25)] + [(*at(WA, SA, m), 1.35, F0 + 0.1, 8.3, dict(rise=0, lights=2, plain=True, power=1.2)) for m in (2.6, 7.4, 17.1, 21.6)]
WINS += [(*at(SA, SB, 4.6), 1.7, 8.7, 11.5, dict(rise=0.85, lights=3, plain=True)), (*at(SA, SB, 9.7), 2.6, 6.6, 9.1, dict(rise=0, lights=4, plain=True))]
top = lambda l: Y1 if l.p(l.L / 2)[1] > 0 else Y2
walls_(k, WINS, top, 'lit render', PINK, base=(1.15, 'lit wood', IVORY), holes=[(G, gate), (W, side)], case=('lit paint', GILT), deep=0.45)
HALL, LOBBY = H.poly.intersection(box(-9, -99, 99, -0.65)), H.poly.intersection(box(-9, 0.12, 99, 99))
tiles(k, 'lit slabs', H.poly.intersection(box(-9, -0.65, 99, 99)), F0, 1.2, cells(1.2, (0xe4dcd2, 0x8d8290)), 1)
tiles(k, 'lit boards', HALL, F0, 1.7, cells(1.7, (0xc79c6d, 0xa9784f, 0xb98a5e)), 1); tiles(k, 'lit render', HALL, Y2, 2.4, 0xfaf4ea, -1); tiles(k, 'lit render', LOBBY, Y1, 2.0, IVORY, -1)

# the gable between the two: three arches, a musicians' gallery over them
u0, u1 = HALL.bounds[0], HALL.bounds[2]; L0, L1 = LOBBY.intersection(box(-9, 0.12, 99, 0.3)).bounds[::2]
g = line((u0, -0.65), (u1, -0.65), (0, -1)); m = [L0 + (L1 - L0) * f for f in (0.18, 0.5, 0.82)]; P = [pts(q - u0, 4.0, F0, F0 + 2.3, 1.55) for q in m]; cut = unary_union([Polygon(p) for p in P])
plate(k, g, box(0, F0, g.L, Y2).difference(cut), 'lit render', PINK); plate(k, line((u0, 0.12), (u1, 0.12), (0, 1)), box(L0 - u0, F0, L1 - u0, Y1).difference(cut), 'lit render', PINK)
for p in P: reveal(k, g, p, 0, -0.77, 'lit paint', IVORY); casing(k, g, p, 0.26, 0.06, 'lit paint', GILT)
e = [L0 - 0.3, *[x for q in m for x in (q - 2, q + 2)], L1 + 0.3]
for x0, x1 in zip(e[::2], e[1::2]): post((x0 + x1) / 2, -0.27, (x1 - x0) / 2, 0.4, Y2)
k.box('lit boards', m[0] - 2.6, m[2] + 2.6, -2.9, -0.65, 10.0, 10.3, IVORY, ''); x0 = m[0] - 2.6
for i in range(int((m[2] - m[0] + 5.2) / 0.45) + 1): k.lathe('lit paint', x0 + 0.45 * i, -2.8, [(0.09, 10.3), (0.05, 10.45), (0.1, 10.7), (0.05, 11.0), (0.08, 11.15)], IVORY, 5, cap=False)
k.box('lit paint', m[0] - 2.65, m[2] + 2.65, -2.92, -2.66, 11.15, 11.27, GILT, '')
for q in m: k.box('lit paint', q - 2.55, q - 2.2, -2.5, -0.65, 9.2, 10.0, GILT, 't'); k.box('lit paint', q + 2.2, q + 2.55, -2.5, -0.65, 9.2, 10.0, GILT, 't')

# pilasters and a gilt cornice round the festival hall, its painted ceiling
for l in H.G:
    r = Line(l.b, l.a, (-l.n[0], -l.n[1])); hall_ = l.p(l.L / 2)[1] < 0
    y = Y2 if hall_ else Y1
    for a_, b_, o, c in ((y - 0.75, y - 0.6, 0.16, GILT), (F0 + 1.15, F0 + 1.25, 0.07, GILT), (F0, F0 + 0.2, 0.06, WOODD)):
        if a_ < F0 + 2:                                                     # (not across a door or a low window)
            holes_ = sorted((r.at(*p), w) for p, w in ((G, 2.6), (W, 3.0), *(((q[0], q[1]), q[2] + 0.3) for q in WINS if q[3] < b_)) if abs((p[0] - l.a[0]) * l.n[0] + (p[1] - l.a[1]) * l.n[1]) < 0.1 and 0 < r.at(*p) < r.L); s = [0, *[x for q, w in holes_ for x in (q - w / 2, q + w / 2)], r.L]
        else: s = [0, r.L]
        for s0, s1 in zip(s[::2], s[1::2]): r.block(k, 'lit paint', s0, s1, 0, o, a_, b_, c, 'i')
    for i in range(3): p, q = (0.02 + 0.5 * math.sin(i * math.pi / 6), y - 0.6 + 0.6 * (1 - math.cos(i * math.pi / 6))), (0.02 + 0.5 * math.sin((i + 1) * math.pi / 6), y - 0.6 + 0.6 * (1 - math.cos((i + 1) * math.pi / 6))); [k.face('lit paint', [r.P(r.L * j / 4, p[0], p[1]), r.P(r.L * (j + 1) / 4, p[0], p[1]), r.P(r.L * (j + 1) / 4, q[0], q[1]), r.P(r.L * j / 4, q[0], q[1])], IVORY, (r.N[0], r.N[1], -1)) for j in range(4)]
    if hall_ and l.L > 9:
        n = 5 if l.L > 21 else 4
        for i in range(n + 1):
            s = {True: (0.5, 5.2, 9.85, 14.6, 19.3, 22.4)}.get(n == 5, (0, 0, 0, 0, 0, 0))[i] if n == 5 else 0.6 + (l.L - 1.2) * i / n
            if n == 5 and l.p(0)[0] < 10: s = 0.6 + (l.L - 1.2) * i / n                   # (the blind wall on the other side)
            if n == 5 and l.p(0)[0] >= 10: s = r.at(*at(WA, SA, (0.95, 5.1, 9.85, 14.6, 19.3, 23.3)[i])); s = min(max(s, 0.4), r.L - 0.4)
            r.block(k, 'lit paint', s - 0.3, s + 0.3, 0, 0.14, F0 + 1.25, Y2 - 1.2, IVORY, 'i'); r.block(k, 'lit paint', s - 0.4, s + 0.4, 0, 0.2, Y2 - 1.2, Y2 - 0.75, GILT, 'i')
C = HALL.centroid; cu, cv = C.x, C.y
def oval(ru, rv, n=28): return Polygon([(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n)) for i in range(n)])
tiles(k, 'lit paint', oval(5.6, 7.6), Y2 - 0.12, 2.0, lambda i, j: mixed(0xbcd0ee, 0xf2c9c2, 0.5 + 0.5 * math.sin(i * 1.3 + j * 0.9)), -1); tiles(k, 'lit paint', oval(6.0, 8.0).difference(oval(5.6, 7.6)), Y2 - 0.16, 3.0, GILT, -1)
for e_ in (-1, 1): tiles(k, 'lit paint', Polygon([(cu + e_ * 7.6 + 1.1 * math.cos(i * 0.5236), cv + 1.1 * math.sin(i * 0.5236)) for i in range(12)]), Y2 - 0.1, 3.0, GILT, -1)
for u, v in ((cu, cv), (cu - 5.2, cv - 7.4), (cu + 5.2, cv - 7.4), (cu - 5.2, cv + 6.6), (cu + 5.2, cv + 6.6)): big = u == cu; chandelier(k, u, v, 11.0 if big else 11.4, 1.9 if big else 1.2, Y2 - 0.1, 12 if big else 7, 14 if big else 9); chandelier(k, u, v, 11.9 if big else 12.0, 1.0 if big else 0.6, Y2 - 0.1, 4, 7) if big else None
for q in (m[0], m[2]): chandelier(k, q, 3.6, 8.7, 0.7, Y1, 4, 6)
# paintings on the blind walls, the guild's silver behind glass in the first hall, a dais with its two chairs at the hall's far end
for l in H.G:
    if l.L < 9 or l.p(l.L / 2)[1] > 0: continue
    r = Line(l.b, l.a, (-l.n[0], -l.n[1])); mu = l.p(l.L / 2)
    if mu[0] < 4:
        for i in range(5): s = 0.6 + (l.L - 1.2) * (i + 0.5) / 5; epitaph(k, r, s, F0 + 2.0, 2.3, 4.2, i)
for l in H.G:
    if l.L < 5 or l.p(l.L / 2)[1] < 0: continue
u = (m[0] + m[1]) / 2
for u in ((m[0] + m[1]) / 2, (m[1] + m[2]) / 2):
    k.box('lit wood', u - 0.55, u + 0.55, 0.12, 0.7, F0, F0 + 0.9, WOODD, 'b'); kit('in').box('clear', u - 0.55, u + 0.55, 0.12, 0.7, F0 + 0.9, F0 + 2.1, 0xdce6ee, 'b'); post(u, 0.42, 0.55, 0.32, F0 + 2.1)
    for i, h in ((-1, 0.5), (0, 0.8), (1, 0.42)): k.lathe('lit paint', u + i * 0.32, 0.4, [(0.11, F0 + 0.9), (0.04, F0 + 1.0), (0.05, F0 + 0.95 + h * 0.4), (0.13, F0 + 0.9 + h * 0.7), (0.1, F0 + 0.9 + h), (0.02, F0 + 1.0 + h)], 0xe8e8ee, 8, cap=False)
v = HALL.bounds[1] + 2.2; u = cu + 4.2; k.box('lit boards', u - 2.4, u + 2.4, v - 1.3, v + 1.2, F0, F0 + 0.3, RUG, 'b'); post(u, v, 2.4, 1.25, F0 + 1.6)
for e_ in (-0.9, 0.9): k.box('lit wood', u + e_ - 0.4, u + e_ + 0.4, v - 0.8, v, F0 + 0.7, F0 + 0.85, RUG, ''); k.box('lit wood', u + e_ - 0.42, u + e_ + 0.42, v - 0.92, v - 0.8, F0 + 0.3, F0 + 2.0, WOODD, 'b'); [k.box('lit wood', u + e_ + x - 0.05, u + e_ + x + 0.05, v - 0.85, v, F0 + 0.3, F0 + 1.1, WOODD, 'b') for x in (-0.4, 0.4)]
done(power=1.7)
