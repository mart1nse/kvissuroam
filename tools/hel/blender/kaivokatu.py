"""The south side of Kaivokatu, before the railway station: City-Center (Viljo Revell, 1967) with its bands of dark slate and the round concrete rim over its shops,
Ylva's white house with the roof sign (Kaivopiha), and the granite hotel with its battlements on the corner of Mannerheimintie (the old Seurahuone, 1913).
Outlines off the map, heights off the laser scan, the fronts off street photographs.
    <Blender python> tools/hel/blender/kaivokatu.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import flat, inset, skin  # noqa: E402
from street import near as twin, noise as hash_, panes, sign  # noqa: E402

O = (-250.0, 9880.0); S = Site('kaivokatu', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = M.ground
S.house(374, -222, 9880, hide=True, r=40, reach=60); S.house(279, -178, 9880, hide=True, r=60, reach=90); S.house(410, -268, 9880, hide=True, r=40, reach=60); S.house(432, -320, 9880, hide=True, r=60, reach=70)
SLATE, DARK, RIM, GLASS, FRAME, WHITE, PANEL, LAMP = 0x60656b, 0x474a4f, 0x8b8a85, 0x57647a, 0x35363a, 0xeceae4, 0xdcdedb, 0xf0c88c
near = lambda Q: twin(F, Q)


# ---- City-Center: six ribbons of windows between bands of slate that swell and draw in at every bay
def centre(a, b, bays, seed, names=()):
    x = lambda p: (p[0] + O[0], p[1] + O[1]); L = math.hypot(b[0] - a[0], b[1] - a[1]); gy = [G(*x((a[0] + (b[0] - a[0]) * i / 20, a[1] + (b[1] - a[1]) * i / 20))) for i in range(21)]; lo, hi = min(gy), max(gy)
    Q = T.front(a, b, 31.2, lo - 0.6, SLATE, proud=0.0, yg=lambda s: gy[min(20, max(0, round(20 * s / L)))], seed=seed, lit=0.6); q = near(Q); N, E_, W_ = Q.dirs(); w = L / bays; R0, H = 12.55, 3.02
    for e in range(6):
        y = R0 + H * e; panes(Q, 0.9, L - 0.9, y, y + 1.32, -0.28, bays * 7, seed + e, 0.16)
        for i in range(bays * 7 + 1): s = 0.9 + (L - 1.8) * i / (bays * 7); q.box('paint', s - 0.035, s + 0.035, -0.28, -0.12, y, y + 1.32, FRAME, 'bt')
        y0, y1 = y + 1.32, min(y + H, 30.7)
        for i in range(bays):
            s0, s1 = max(0.0, w * i), min(L, w * (i + 1)); c = dim(SLATE, 0.95 + 0.1 * hash_(i, e, seed)); m0, m1 = s0 + 0.55, s1 - 0.55; ys = (y0, y0 + 0.35, y1 - 0.3, y1); os_ = (0.0, 0.34, 0.34, 0.06)      # (the band's own section: it leans out from its foot)
            for (ya, oa), (yb, ob) in zip(zip(ys, os_), zip(ys[1:], os_[1:])):
                P = lambda s, o, y_: (s, o, y_); up = (N[0], N[1], (oa - ob) / max(0.05, yb - ya))
                Q.quad('plaster', [P(m0, oa, ya), P(m1, oa, ya), P(m1, ob, yb), P(m0, ob, yb)], c, up)
                for p, r, out in ((s0, m0, W_), (s1, m1, E_)): Q.quad('plaster', [P(p, oa * 0.25, ya), P(r, oa, ya), P(r, ob, yb), P(p, ob * 0.25, yb)], dim(c, 0.86), (N[0] + out[0] * 0.5, N[1] + out[1] * 0.5, 0))
            Q.quad('plaster', [(s0, -0.28, y0), (s1, -0.28, y0), (s1, 0.02, y0), (s0, 0.02, y0)], dim(DARK, 0.7), (0, 0, -1)); Q.quad('plaster', [(s0, -0.28, y1), (s1, -0.28, y1), (s1, 0.06, y1), (s0, 0.06, y1)], dim(c, 1.05), (0, 0, 1))
            for j in range(1, 13): p = m0 + (m1 - m0) * j / 13; q.box('plaster', p - 0.02, p + 0.02, 0.34, 0.365, y0 + 0.35, y1 - 0.3, dim(c, 0.78), 'bt')      # (the slates' upright joints)
    for s0, s1 in ((0, 0.9), (L - 0.9, L)): Q.box('plaster', s0, s1, -0.3, 0.3, 11.0, 31.2, DARK, 'b')
    Q.box('plaster', 0, L, -0.5, 0.32, 30.7, 31.2, DARK, '')
    # the shops: two storeys of glass in dark frames, a band with the names between them
    n = bays * 2; u = L / n
    for i in range(n):
        s = u * (i + 0.5); g = Q.yg(s); Q.shop(s, u - 0.35, g + 0.1, 7.35, nx=3, frame=FRAME, depth=0.5, riser=0.25, trans=0, lit=hash_(i, seed, 5) > 0.25); Q.box('plaster', s - u / 2 - 0.0, s - u / 2 + 0.18, -0.4, 0.12, lo - 0.5, 10.6, DARK, 'b'); Q.box('plaster', s + u / 2 - 0.18, s + u / 2, -0.4, 0.12, lo - 0.5, 10.6, DARK, 'b')
        panes(Q, s - u / 2 + 0.18, s + u / 2 - 0.18, 8.2, 10.5, -0.35, 3, seed + 50 + i, 0.45)
        Q.quad('plaster', [(s - u / 2, -0.45, lo - 0.5), (s + u / 2, -0.45, lo - 0.5), (s + u / 2, -0.45, g + 0.4), (s - u / 2, -0.45, g + 0.4)], DARK, N)
    Q.box('plaster', 0, L, -0.5, 0.2, 7.35, 8.2, dim(DARK, 0.9), ''); Q.box('plaster', 0, L, -0.4, 0.05, 10.5, 12.55, SLATE, 'b')
    for s, y, text, h, col in names: sign(q, s, y, text, h, col, 0.14, o=0.36 if y > 12 else 0.22, part='lamp', lit=True)
    # the storey set back behind the parapet, and the louvred frame along the edge
    for i in range(int(L / 2.2) + 1):
        s = min(L - 0.05, 2.2 * i); t = Q.P(s, 0.1, 31.2), Q.P(s, 0.55, 33.0); T.bar('paint', *t, 0.07, 0.07, 0xb9b7b2)
    for r in range(5): y = 31.5 + 0.36 * r; o = 0.1 + 0.45 * (y - 31.2) / 1.8; (T if r in (0, 4) else F).bar('paint', Q.P(0, o, y), Q.P(L, o, y), 0.06, 0.06, 0xb9b7b2)
    return Q


CF = [W(*p) for p in ((-157.8, 9851.5), (-246.4, 9852.8))]; CE = [W(*p) for p in ((-154.6, 9950.0), (-157.8, 9851.5))]
RED_, GRN, BLU, WHT = 0xd8413c, 0x6fb24e, 0x3a62b8, 0xf2f1ec; row = lambda e: 12.55 + 3.02 * e + 1.32 + 0.45
q1 = centre(*CF, 10, 1, [(34, row(5) - 0.05, 'TOKMANNI', 0.85, RED_), (33, row(4), 'MR. BIC', 0.75, WHT), (45.5, row(4), 'VERO MODA', 0.8, 0xcfccc6), (33.5, row(3), 'ELIXIA', 1.0, GRN), (46, row(3) - 0.15, 'LiDL', 1.25, BLU), (33, row(2), 'SILMÄASEMA', 0.7, 0x8a7ad0), (46, row(2), 'Telia', 0.85, 0x9b5fd0), (34, row(1), 'Alko', 0.95, RED_), (36, row(0) + 0.05, 'BURGER KING', 0.95, WHT),
    (72.5, row(2) - 0.05, 'ZURE', 1.05, WHT), (75, row(1), 'TFBank', 0.7, WHT), (82.6, row(0), 'AVARDA', 0.6, 0x5aa6c8), (70, row(5), '7martia', 0.8, WHT), (70, row(4), 'freedom rahoitus', 0.62, 0xe08a4a), (12, row(4), 'Duodecim', 0.75, WHT), (12, row(3), 'unity', 0.8, WHT), (10, row(2), 'solita', 0.85, WHT),
    (46.5, 7.45, 'CITYCENTER', 0.68, 0xd9c8f0), (33, 7.48, 'NAPULE PIZZERIA NAPOLETANA', 0.42, 0xcfe0b8), (21, 7.47, 'ginatricot', 0.55, WHT), (60, 7.47, 'ESPRESSO HOUSE', 0.55, 0xbfe08a), (76, 7.47, 'SOCIAL BURGERJOINT', 0.45, 0xb8e07a), (69, 8.9, 'NAKED TACO', 0.42, 0xe8b05a), (8, 7.47, 'LINDEX', 0.52, WHT)])
q2 = centre(*CE, 11, 2, [(60, 7.45, 'CITYCENTER', 0.62, 0xd9c8f0), (76, 7.46, 'VERO MODA', 0.52, WHT), (44, 7.46, 'Skohan', 0.6, WHT), (28, 7.46, 'NEWYORKER', 0.52, WHT), (84, row(4), 'TOKMANNI', 0.85, RED_), (84, row(2), 'ELIXIA', 0.9, GRN)])
OUT = [W(*p) for p in ((-157.8, 9851.5), (-246.4, 9852.8), (-245.8, 9906.0), (-234.7, 9905.9), (-233.7, 9950.8), (-154.6, 9950.0))]
for i in (1, 2, 3, 4):
    a, b = OUT[i], OUT[i + 1]; n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 9)); L = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for j in range(n):
        for y0, y1, c in ((2.4, 12.5, DARK), *[(12.55 + 3.02 * e + d, 12.55 + 3.02 * e + d2, c) for e in range(6) for d, d2, c in ((0, 1.32, dim(GLASS, 0.9 + 0.2 * hash_(i, j, e))), (1.32, 3.02 if e < 5 else 3.55, dim(SLATE, 1.0)))]): T.face('glass' if y1 - y0 < 1.4 else 'plaster', [(*P(j / n), y0), (*P((j + 1) / n), y0), (*P((j + 1) / n), y1), (*P(j / n), y1)], c, (*o, 0))
flat(T, OUT, 30.9, 0x9b9894); IN = [W(*p) for p in ((-162, 9857), (-243, 9858), (-243, 9902), (-205, 9902), (-204, 9946), (-160, 9946))]
for a, b in zip(IN, [*IN[1:], IN[0]]):
    Q = T.front(a, b, 34.7, 30.9, DARK, proud=0.0); panes(Q, 0.4, Q.L - 0.4, 31.6, 33.6, 0.02, max(2, round(Q.L / 1.6)), 71, 0.1); Q.quad('plaster', [(0, 0, 30.9), (Q.L, 0, 30.9), (Q.L, 0, 34.7), (0, 0, 34.7)], DARK, Q.dirs()[0]); Q.box('plaster', 0, Q.L, -0.2, 0.35, 34.4, 34.75, SLATE, '')
flat(T, IN, 34.7, 0x8f8d8a); [T.box('plaster', x - 4, x + 4, z - 3, z + 3, 34.7, 37.4, 0x8a8886) for x, z in (W(-185, 9872), W(-222, 9875), W(-180, 9925))]
# the rim over the pavement, as thick as a man is tall and more, round at its end and round the corner: "the sausage"
R, YC, OC = 1.52, 10.35, 4.5; west, corner = -245.6, 5.0
A0, D0 = CF[0], ((CF[1][0] - CF[0][0]) / q1.L, (CF[1][1] - CF[0][1]) / q1.L); path = [q1.P(s, OC, 0)[:2] for s in (87.6, 87.4, 86.9, 86.0, 70, 54, 38, 22, 8, 3.0)]; e0 = q2.L
turn_ = lambda t: (q2.P(e0 - 3.0, OC, 0), q1.P(3.0, OC, 0), (q1.P(-OC, OC, 0)))
B0, B1, C0 = q1.P(1.0, OC, 0)[:2], q2.P(e0 - 1.0, OC, 0)[:2], (q2.P(e0, OC, 0)[0], q1.P(0, OC, 0)[1])
path += [tuple((1 - t) ** 2 * B0[i] + 2 * t * (1 - t) * C0[i] + t * t * B1[i] for i in (0, 1)) for t in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9)] + [q2.P(e0 - s, OC, 0)[:2] for s in (4, 14, 30, 46, 62, 78, 94, 96.0, 96.9, 97.4, 97.6)]
rad = [0.05, 0.7, 1.15, 1.45] + [R] * (len(path) - 8) + [1.45, 1.15, 0.7, 0.05]; NR = 14; net = []
for i, p in enumerate(path):
    a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
    net.append([(p[0] + n[0] * rad[i] * math.cos(2 * math.pi * j / NR), p[1] + n[1] * rad[i] * math.cos(2 * math.pi * j / NR), YC + rad[i] * 1.0 * math.sin(2 * math.pi * j / NR)) for j in range(NR + 1)])
mid = lambda i, j: tuple(sum(v) / 4 for v in zip(net[i][j], net[i + 1][j], net[i][j + 1], net[i + 1][j + 1]))
skin(T, 'plaster', net, lambda i, j: dim(RIM, (0.8 if math.sin(2 * math.pi * (j + 0.5) / NR) < -0.5 else 0.92 if math.sin(2 * math.pi * (j + 0.5) / NR) < 0.2 else 1.0) * (0.95 + 0.09 * hash_(i, 3))), lambda i, j: (mid(i, j)[0] - (path[i][0] + path[i + 1][0]) / 2, mid(i, j)[1] - (path[i][1] + path[i + 1][1]) / 2, mid(i, j)[2] - YC))
for Q, s0, s1 in ((q1, -OC, 87.2), (q2, 0.8, e0 + OC)):                                  # (the deck between the rim and the house, its lights under it)
    n = round((s1 - s0) / 8)
    for i in range(n): a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; Q.quad('plaster', [(a, 0, 10.75), (b, 0, 10.75), (b, OC, 10.75), (a, OC, 10.75)], 0x8d857c, (0, 0, 1)); Q.quad('plaster', [(a, 0, 10.0), (b, 0, 10.0), (b, OC, 10.0), (a, OC, 10.0)], 0x6d655d, (0, 0, -1)); near(Q).box('lamp', (a + b) / 2 - 0.9, (a + b) / 2 + 0.9, 1.6, 1.85, 9.92, 10.0, 0xfff0d2, 't', True)
    q = near(Q); q.box('paint', s0 + 5, s1 - 5, OC - 1.2, OC - 1.12, 12.5, 12.58, 0xa9a6a0, 'b'); [q.box('paint', s - 0.03, s + 0.03, OC - 1.19, OC - 1.13, 11.5, 12.5, 0xa9a6a0, 'bt') for s in range(int(s0) + 5, int(s1) - 4, 3)]

# ---- Ylva: white fins and white panels between two strips of slate, a floor of glass under the roof's edge, the sign standing on it
YA, YB = W(-246.5, 9852.85), W(-291.5, 9853.5); Q = T.front(YA, YB, 31.2, 3.4, WHITE, proud=0.0, seed=9, lit=0.6); q = near(Q); L = Q.L; N = Q.dirs()[0]; NB, S0, S1 = 40, 1.7, L - 1.7; w = (S1 - S0) / NB; R0, H = 11.3, 2.84
for e in range(7):
    y = R0 + H * e; panes(Q, S0, S1, y + 1.35, y + H - 0.12, -0.16, NB, 100 + e, 0.1, 0x4d5868)
    for i in range(NB): s = S0 + w * i; Q.quad('plaster', [(s, -0.1, y), (s + w, -0.1, y), (s + w, -0.1, y + 1.35), (s, -0.1, y + 1.35)], dim(PANEL, 0.95 + 0.07 * hash_(i, e)), N)
    Q.box('plaster', S0, S1, -0.16, 0.05, y - 0.1, y + 0.02, WHITE, ''); Q.quad('plaster', [(S0, -0.16, y + 1.35), (S1, -0.16, y + 1.35), (S1, -0.1, y + 1.35), (S0, -0.1, y + 1.35)], WHITE, (0, 0, 1))
for i in range(NB + 1): s = S0 + w * i; Q.box('plaster', s - 0.055, s + 0.055, -0.16, 0.16, 11.2, 31.15, WHITE, 'bt')
for s0, s1 in ((0, S0), (S1, L)): Q.box('plaster', s0, s1, -0.2, 0.12, 3.4, 31.2, DARK, 'b')
Q.box('plaster', 0, L, -0.6, 0.2, 31.0, 31.3, WHITE, '')
for i in range(10):
    u = (S1 - S0) / 10; s = S0 + u * (i + 0.5); Q.shop(s, u - 0.25, 4.15, 7.3, nx=3, frame=0x55575c, depth=0.45, riser=0.12, trans=0, lit=i != 6); Q.box('plaster', s - u / 2, s - u / 2 + 0.13, -0.4, 0.05, 3.5, 11.2, 0x5b5d61, 'b'); Q.box('plaster', s + u / 2 - 0.13, s + u / 2, -0.4, 0.05, 3.5, 11.2, 0x5b5d61, 'b')
    if i in (3, 5, 8, 9): Q.quad('paint', [(s - u / 2 + 0.13, -0.3, 8.1), (s + u / 2 - 0.13, -0.3, 8.1), (s + u / 2 - 0.13, -0.3, 11.0), (s - u / 2 + 0.13, -0.3, 11.0)], 0x5d9cc4, N)
    else: panes(Q, s - u / 2 + 0.13, s + u / 2 - 0.13, 8.1, 11.0, -0.35, 3, 130 + i, 0.5)
Q.quad('plaster', [(0, -0.42, 3.4), (L, -0.42, 3.4), (L, -0.42, 4.4), (0, -0.42, 4.4)], 0x55575c, N); Q.box('plaster', S0, S1, -0.4, 0.9, 7.35, 7.55, 0x64666a, ''); Q.box('plaster', S0, S1, -0.4, 0.12, 7.55, 8.1, 0x4b4d52, ''); Q.box('plaster', S0, S1, -0.4, 0.2, 11.0, 11.2, WHITE, '')
for i, c in enumerate('YLIOPISTON APTEEKKI'): sign(q, S0 + w * (6.5 + i), R0 + H * 2 + 0.22, c, 0.92, 0x7f8487, 0.08, o=-0.08, part='paint') if c != ' ' else None
for i, c in enumerate('POP PANKKI'): sign(q, S0 + w * (30.5 + 0.92 * i), R0 + H * 4 + 0.25, c, 1.05, 0x8d4fb0, 0.12, o=0.16, part='lamp', lit=True) if c != ' ' else None
sign(q, 24, 7.58, 'KAIVOPIHA', 0.5, WHT, 0.08, o=0.14, part='lamp', lit=True); sign(q, 20.5, 11.35, 'Zetor', 1.0, RED_, 0.12, o=0.18, part='lamp', lit=True); sign(q, 13, 8.9, 'integrata', 0.55, WHT, 0.08, o=-0.28, part='lamp', lit=True); sign(q, 6.6, 7.6, 'QI TEA', 0.44, WHT, 0.08, o=0.14, part='lamp', lit=True)
for s in (15.2, 24.0, 36.6): sign(q, s, 9.3, 'clas ohlson', 0.42, 0x1f4a78, 0.03, o=-0.29, part='paint')
Q.box('paint', 36.4, 41.6, 0.16, 0.34, 11.4, 12.9, 0x2f9a57, ''); sign(q, 39.2, 12.2, 'Yliopiston', 0.42, WHT, 0.04, o=0.34, part='lamp', lit=True); sign(q, 39.2, 11.62, 'Apteekki', 0.42, WHT, 0.04, o=0.34, part='lamp', lit=True)
YO = [W(*p) for p in ((-246.5, 9852.85), (-291.5, 9853.5), (-290.8, 9906.8), (-245.8, 9906.0))]; YI = [W(*p) for p in ((-247.2, 9856.5), (-290.8, 9857.1), (-290.2, 9904), (-246.6, 9903))]
for i in (1, 2, 3):
    a, b = YO[i], YO[(i + 1) % 4]; P = T.front(a, b, 31.2, 3.2, PANEL, proud=0.0); P.quad('plaster', [(0, 0, 3.2), (P.L, 0, 3.2), (P.L, 0, 31.2), (0, 0, 31.2)], dim(PANEL, 0.9), P.dirs()[0])
    if i == 2: [panes(P, 1, P.L - 1, R0 + H * e + 1.2, R0 + H * e + 2.5, 0.02, 24, 140 + e, 0.1) for e in range(7)]
flat(T, YO, 31.0, 0xa3a19d)
for i in range(4): P = T.front(YI[i], YI[(i + 1) % 4], 34.7, 31.0, WHITE, proud=0.0); panes(P, 0.2, P.L - 0.2, 31.5, 34.1, 0.02, max(3, round(P.L / 1.5)), 150 + i, 0.12); P.quad('plaster', [(0, 0, 31), (P.L, 0, 31), (P.L, 0, 34.7), (0, 0, 34.7)], WHITE, P.dirs()[0]); P.box('plaster', -0.3, P.L + 0.3, -0.5, 0.7, 34.4, 34.75, WHITE, '')
flat(T, YI, 34.7, 0x9d9b97)
for i in range(16):                                                              # (the steel the sign hangs on, along the whole edge of the roof)
    s = 0.8 + (L - 1.6) * i / 15; T.bar('paint', Q.P(s, -0.7, 31.2), Q.P(s, -0.7, 37.0), 0.09, 0.09, 0xc9c8c4); F.bar('paint', Q.P(s, -0.7, 36.9), Q.P(s, -4.0, 34.7), 0.07, 0.07, 0xc9c8c4)
for y in (35.0, 37.0): T.bar('paint', Q.P(0.8, -0.7, y), Q.P(L - 0.8, -0.7, y), 0.08, 0.08, 0xc9c8c4)
for i, c in enumerate('YLVA'): sign(T.front(YA, YB, 40, 30, 0, proud=0.0), 6.5 + 4.4 * i, 34.9, c, 2.0, 0xdfe6e4, 0.15, o=-0.6, part='lamp', lit=True)
sign(T.front(YA, YB, 40, 30, 0, proud=0.0), 37.5, 35.3, 'SUPERMETRICS', 1.35, 0xd9c6e8, 0.12, o=-0.6, part='lamp', lit=True, space=0.95); sign(T.front(YA, YB, 40, 30, 0, proud=0.0), 40.6, 33.0, '8:32', 1.35, 0xff6a55, 0.1, o=0.0, part='lamp')

# ---- the hotel: red-brown granite, a gallery on brackets over its two lowest storeys, hoods of carved stone, bays that swell, battlements
ST = 0xa99c90; ND = dim(ST, 0.8); PALE = dim(ST, 1.1); FR = 0x3d3a3a; HW = 0x515c6c


def hotel(a, b, cols, seed, door=None, name=None):
    x = lambda p: (p[0] + O[0], p[1] + O[1]); L = math.hypot(b[0] - a[0], b[1] - a[1]); gy = lambda s: G(*x((a[0] + (b[0] - a[0]) * s / L - (b[1] - a[1]) / L * 0.8, a[1] + (b[1] - a[1]) * s / L + (b[0] - a[0]) / L * 0.8))); lo = min(gy(L * i / 10) for i in range(11))
    Q = T.front(a, b, 29.5, lo - 0.6, ST, part='ashlar', proud=0.0, yg=gy, seed=seed, lit=0.25); q = near(Q); R = lambda part, *p: q.box(part, *p)
    for i, (s, wide) in enumerate(cols):
        g = gy(s); w = 2.5 if wide else 1.55; pn = (4, 3) if wide else (2, 3)
        if door is not None and i == door: Q.door(s, 2.4, g + 0.05, 7.3, col=0x4a3c36, kind='glass', frame=FR, depth=0.5); Q.box('paint', s - 2.6, s + 2.6, 0, 2.4, 7.75, 8.15, 0x57504c, ''); sign(q, s, 7.82, 'GRAND HANSA', 0.26, WHT, 0.04, o=2.4, part='lamp', lit=True); [T.bar('paint', Q.P(s + e, 2.2, 8.1), Q.P(s + e, 0.1, 9.6), 0.05, 0.05, 0x3b3837) for e in (-2.3, 2.3)]
        elif g < 5.6: Q.win(s, 2.45, g + 0.25 if hash_(i, seed) > 0.4 else g + 0.9, 7.35, panes=(2, 2), trans=0.72, frame=FR, depth=0.42, sill=PALE, lit=hash_(i, seed, 2) > 0.45, curtain=False, mull=0.07, tone=0x3f4650)
        Q.win(s, 2.2, 8.75 if g < 5.6 else max(g + 0.6, 7.4), 10.55, panes=(4, 3), frame=FR, depth=0.35, sill=PALE, curtain=False, bar=0.045, mull=0.05, tone=HW)
        for e, (y0, y1) in enumerate(((13.15, 15.35), (17.95, 20.15), (21.7, 24.05), (25.75, 27.45))):
            ww = (2.05 if wide else 1.6) if e == 3 else w; Q.win(s, ww, y0, y1, panes=pn if e < 3 else (3 if wide else 2, 3), frame=0xd9d3c8 if e == 3 else 0x4b4643, depth=0.3, sill=PALE, bar=0.045, mull=0.07, tone=HW)
            if e == 2:                                                          # the hood over the third row: a slab on scrolls, a carved tuft over it
                h = w / 2 + 0.4; Q.box('stone', s - h, s + h, 0, 0.42, y1 + 0.12, y1 + 0.34, PALE, ''); Q.box('stone', s - h + 0.15, s + h - 0.15, 0, 0.26, y1, y1 + 0.12, ND, 't')
                for d in (-1, 1): Q.box('stone', s + d * (h - 0.16) - 0.12, s + d * (h - 0.16) + 0.12, 0, 0.3, y1 - 0.55, y1, ST, 't')
                for d, hh in ((-0.34, 0.3), (0, 0.55), (0.34, 0.3)): R('stone', s + d - 0.17, s + d + 0.17, 0, 0.26, y1 + 0.34, y1 + 0.34 + hh, dim(PALE, 0.97), 'b')
        if wide:                                                                # the bay: three storeys that stand out a hand's breadth and more, with carved panels between the windows
            for y0, y1 in ((20.35, 21.5), (15.55, 17.3)): Q.box('stone', s - 1.35, s + 1.35, 0, 0.26, y0, y1, dim(ST, 1.02), ''); [R('stone', s - 1.1 + 0.55 * j - 0.17, s - 1.1 + 0.55 * j + 0.17, 0.26, 0.34, y0 + 0.2, y1 - 0.2, dim(ST, 0.92 + 0.12 * (j % 2)), 'b') for j in range(5)]
            for d in (-1.5, 1.5): Q.box('ashlar', s + d - 0.17, s + d + 0.17, 0, 0.22, 17.7, 24.0, ST, 'b')
        else: Q.box('stone', s - 0.75, s + 0.75, 0, 0.14, 20.55, 21.4, dim(ST, 0.96), ''); [R('stone', s - 0.4 + 0.4 * j - 0.12, s - 0.4 + 0.4 * j + 0.12, 0.14, 0.2, 20.7, 21.25, PALE, 'b') for j in range(3)]
        for r in range(4): R('stone', s - w / 2 - 0.14, s - w / 2, 0, 0.05, 13.3 + 0.55 * r, 13.7 + 0.55 * r, PALE, 'b'); R('stone', s + w / 2, s + w / 2 + 0.14, 0, 0.05, 13.3 + 0.55 * r, 13.7 + 0.55 * r, PALE, 'b')
    ss = [c[0] for c in cols]; mids = [ss[0] - 2.0, *[(p + r) / 2 for p, r in zip(ss, ss[1:])], ss[-1] + 2.0]
    for s, wide in zip(mids, [False] + [p[1] and r[1] for p, r in zip(cols, cols[1:])] + [False]):
        if not 0.4 < s < L - 0.4: continue
        Q.box('stone', s - 0.42, s + 0.42, 0, 1.15, 11.3, 13.35, PALE, 'b'); Q.box('stone', s - 0.36, s + 0.36, 0, 0.75, 10.2, 11.3, ST, ''); Q.box('stone', s - 0.3, s + 0.3, 0, 0.4, 9.3, 10.2, ST, ''); R('stone', s - 0.1, s + 0.1, 1.15, 1.24, 11.5, 13.0, ND, 'b')
        if wide:
            for y0, y1 in ((18.3, 20.0), (21.9, 23.7)): Q.box('glass', s - 0.17, s + 0.17, -0.02, 0.012, y0, y1, 0x353c48, 'lrbt')
            for r in range(3): R('stone', s - 0.1, s + 0.1, -0.02, 0.012, 25.9 + 0.5 * r, 26.1 + 0.5 * r, 0x5b4e48, 'lrbt')
    Q.mould(0, L, 11.0, [(0.0, 0), (0.45, 0.12), (0.8, 0.35), (0.9, 0.45), (0.9, 1.35), (0.7, 1.4), (0.0, 1.4)], ST, 'stone')      # (the gallery, its rounded merlons)
    n = round(L / 0.72)
    for i in range(n): s = L * (i + 0.5) / n; Q.box('stone', s - 0.24, s + 0.24, 0.66, 0.95, 12.35, 12.78, dim(PALE, 0.95 + 0.08 * (i % 3) / 2), 'b')
    Q.mould(0, L, 17.35, [(0.0, 0), (0.14, 0.06), (0.24, 0.2), (0.24, 0.3), (0.0, 0.42)], PALE, 'stone'); Q.plinth(0.7, dim(ST, 0.86), 0.12)
    m = max(2, round(L / 1.62)); u = L / m                                       # (the battlements: a merlon, a gap, a groove under each)
    for i in range(m): s = u * (i + 0.5); Q.box('ashlar', s - u * 0.34, s + u * 0.34, -0.55, 0.16, 29.2, 30.75, dim(ST, 1.0 + 0.05 * hash_(i, seed)), 'b'); Q.quad('stone', [(s - u * 0.34, 0.16, 30.75), (s + u * 0.34, 0.16, 30.75), (s + u * 0.34, -0.55, 31.05), (s - u * 0.34, -0.55, 31.05)], PALE, (N[0], N[1], 1)); Q.box('ashlar', s - u * 0.34, s + u * 0.34, 0, 0.16, 28.5, 29.2, ST, '')
    Q.box('ashlar', 0, L, -0.55, 0.05, 29.2, 29.75, ST, 'b')
    if name: sign(q, name, 27.95, 'NH COLLECTION HELSINKI GRAND HANSA', 0.42, 0x4a4240, 0.06, o=0.02, part='paint')
    Q.done(); return Q


HA, HB, HC, HD, HE, HF = (W(*p) for p in ((-291.6, 9853.5), (-314.5, 9853.9), (-351.8, 9880.0), (-351.1, 9888.4), (-338.0, 9907.0), (-290.8, 9906.8)))
hotel(HA, HB, [(2.1, False), (7.1, True), (12.1, True), (16.6, True), (20.9, False)], 21, door=2, name=11.8)
hotel(HB, HC, [(2.2 + 4.12 * i, i in (5,)) for i in range(11)], 22); hotel(HC, HD, [(2.3, False), (6.2, False)], 23); hotel(HD, HE, [(2.6 + 4.4 * i, False) for i in range(5)], 24)
for a, b in ((HE, HF), (HF, HA)): P = T.front(a, b, 29.5, 3.2, ST, proud=0.0); P.quad('plaster', [(0, 0, 3.2), (P.L, 0, 3.2), (P.L, 0, 30.2), (0, 0, 30.2)], 0xcbbcae, P.dirs()[0]); [panes(P, 2, P.L - 2, 7.6 + 3.9 * e, 9.4 + 3.9 * e, 0.02, round(P.L / 3), 180 + e, 0.15) for e in range(5)] if a is HE else None
HO = [HA, HB, HC, HD, HE, HF]; flat(T, HO, 29.4, 0x8f8a86); HI, HR = inset(HO, [3.0, 3.0, 3.0, 3.0, 1.5, 0.4]), inset(HO, [7.5, 7.5, 6.5, 6.5, 5.0, 0.6])
for i in range(6):
    (a, b), (c, d) = (HI[i], HI[(i + 1) % 6]), (HR[i], HR[(i + 1) % 6]); l = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); m = max(1, round(l / 7)); mix = lambda p, r, t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
    for e in range(m): T.face('metal' if False else 'plaster', [(*mix(a, b, e / m), 29.4), (*mix(a, b, (e + 1) / m), 29.4), (*mix(c, d, (e + 1) / m), 34.0), (*mix(c, d, e / m), 34.0)], dim(0x77726f, 0.95 + 0.08 * (e % 3) / 2), (o[0] * 4.6, o[1] * 4.6, 4.4))
flat(T, HR, 34.0, 0x85817d)
S.bare(-353, 9843, -152, 9908); S.bare(-160, 9905, -145, 9952)
k.shade(2.2, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
