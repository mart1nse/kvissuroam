"""Hämeenlinna Art Museum, its two crown granaries on one yard, their outsides (27 Dec 2026; hamelinna.py has Martin's words): the yellow one by C. L. Engel (1838) and the red brick
one by E. B. Lohrmann (1852). Their halls are in_engel.py and in_lohrmann.py, whose doorways stand open at the same places.

What is known: both outlines, eaves and ridges are the city's laser survey's; the rest is off photographs: Engel's cube with four windows a storey to the street, small round headed ones
above and square ones below, the white belt and cornice, the foot of rough granite that grows as the ground falls to the street, the white portal of banded piers under a pediment to
the yard, the glazed lantern and the two black boxes on its low roof; Lohrmann's eight narrow windows a storey, the brick teeth under the eaves, the grey sheet roof with three
lanterns, the brown door left of the middle under its folded canopy of steel and glass, the long banner beside it.
What is guessed: the windows of the sides no photograph shows. Both doorways are 3.1 m wide for a car, so Engel's portal is 1.3 m wider than it is.
    /tmp/bv/bin/python tools/hel/blender/taidemuseo.py          (0 0 at (3110.0, 760.0))"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from hel import Kit, M, Site, dim  # noqa: E402
from parts import hold  # noqa: E402
from massing import eave, edges, slope, wall  # noqa: E402

hold(0.22)
O = (3110.0, 760.0); S = Site('taidemuseo', O, -11.0); k, f = Kit(S.y0), Kit(S.y0)
OCHRE, WH, GRAN, DARK, OAK, BRICK, BRICK2, TIN, TAR, GLASS = 0xe4c47c, 0xf1ebdd, 0x9a918a, 0x2f2d33, 0x7a4526, 0xb4553c, 0xc26a4c, 0xa3a8ad, 0x4a474c, 0x8fa6b4


def lantern(T, u, v, hu, hv, y0, y1, y2, col, nu, nv, lit=True):
    """A glazed box on a roof: its posts, its panes, a low roof with a wide eave."""
    P = [(u - hu, v - hv), (u + hu, v - hv), (u + hu, v + hv), (u - hu, v + hv)]
    for i, (a, b) in enumerate(edges(P)):
        Q = T.front(a, b, y1, y0, col, part='plaster', proud=0.0, yg=lambda s: y0, foot=1.0, seed=i, lit=0.0); n = nu if abs(a[1] - b[1]) < 0.01 else nv; w = Q.L / n
        for j in range(n): Q.win((j + 0.5) * w, w - 0.12, y0 + 0.32 * (y1 - y0), y1 - 0.08, panes=(1, 1), depth=0.05, frame=col, fw=0.03, sill=None, case=0.0, lit=lit)
        Q.done(ends='', cap=False)
    E = [(u - hu - 0.45, v - hv - 0.45), (u + hu + 0.45, v - hv - 0.45), (u + hu + 0.45, v + hv + 0.45), (u - hu - 0.45, v + hv + 0.45)]; r = max(0.0, hu - hv); R = [(u - r, v), (u + r, v)]
    for a, b, c, d in ((E[0], E[1], R[0], R[1]), (E[1], E[2], R[1], R[1]), (E[2], E[3], R[1], R[0]), (E[3], E[0], R[0], R[0])): slope(T, a, b, c, d, y1, y2, TAR if col == WH else TIN, rows=1)
    eave(T, E, y1 + 0.02, DARK if col == WH else dim(TIN, 0.8), 0.14, 0.1); T.box('plaster', E[0][0], E[1][0], E[0][1], E[2][1], y1 - 0.06, y1 - 0.02, dim(WH, 0.85), 't')




# ---------------------------------------------------------------- Engel's granary: u to the yard's door (east), v to the south
DEG, FL, EV, H = -20.0, -10.6, -1.95, 10.4; O1 = (3078.8, 768.9); T = S.turn(k, O1, DEG, f); W = lambda u, v: (O[0] + T.P(u, v)[0], O[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v)); DV = -0.35; FT = FL + 0.12
def low(Q, s, w=0.95, lit=None): Q.win(s, w, FL + 1.55, FL + 3.2, panes=(2, 2), depth=0.3, frame=dim(WH, 0.95), fw=0.05, sill=WH, case=0.0, lit=lit)
def high(Q, s, w=0.78, lit=False): Q.win(s, w, FL + 5.5, FL + 7.05, panes=(2, 3), head='round', rise=w / 2, depth=0.32, frame=0x5a5550, fw=0.05, sill=None, case=0.0, lit=lit); Q.box('plaster', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.14, FL + 5.34, FL + 5.5, WH, '')
for i, (a, b) in enumerate(((((-H, -H), (H, -H)), ((H, -H), (H, H)), ((H, H), (-H, H)), ((-H, H), (-H, -H))))):
    a, b = b, a; Q = wall(T, a, b, EV, G, OCHRE, 'plaster', 10 + i, foot=0.97, deep=0.8, lit=0.1); L = Q.L
    if i == 1:                                                                  # (the yard: the portal between two windows)
        low(Q, 3.4, 1.05, True); low(Q, L - 3.4, 1.05, False); [high(Q, s, lit=s == L / 2) for s in (3.4, L / 2, L - 3.4)]; m = H - DV
        Q.cut(m, 3.1, FL - 0.02, FL + 3.0, None, 0, 0.9, dim(WH, 0.95), floor=False)
    elif i == 2:                                                                # (the south side: one tall window by the yard's corner)
        Q.win(2.9, 1.3, FL + 3.75, FL + 7.1, panes=(2, 4), depth=0.25, frame=WH, sill=WH, case=0.0, lit=True); [low(Q, s, 0.8, s > 12) for s in (7.9, 12.9, 17.9)]; [high(Q, s, 0.62) for s in (7.9, 12.9, 17.9)]
        for j in range(3): Q.box('boards', 2.4 + 0.42 * j, 2.58 + 0.42 * j, 0, 0.02, FL + 1.6, FL + 2.7, 0x9a7a4a, '')
    else: [(low(Q, s, lit=(j + i) % 3 == 0), high(Q, s, lit=(j + i) % 4 == 1)) for j, s in enumerate((2.9, 7.9, 12.9, 17.9))]
    Q.box('rubble', 0, L if i != 1 else m - 2.5, 0, 0.14, min(Q.yg(0), Q.yg(L)) - 0.8, FT, GRAN, 'b')
    if i == 1: Q.box('rubble', m + 2.5, L, 0, 0.14, min(Q.yg(0), Q.yg(L)) - 0.8, FT, GRAN, 'b')
    Q.box('plaster', 0, L, 0, 0.06, FL + 7.45, FL + 7.62, WH, ''); Q.done(ends='', cap=False)
P = [(-H, -H), (H, -H), (H, H), (-H, H)]; OUT = P[::-1]
T.mould(OUT, [(0, EV - 0.72), (0.08, EV - 0.7), (0.1, EV - 0.5), (0.22, EV - 0.42), (0.24, EV - 0.28), (0.42, EV - 0.16), (0.5, EV), (0, EV + 0.04)], WH)
E = [(x * 1.055, z * 1.055) for x, z in P]; I = [(x * 0.27, z * 0.27) for x, z in P]
for i in range(4): j = (i + 1) % 4; slope(T, E[i], E[j], I[i], I[j], EV + 0.06, 0.95, TAR, rows=2, seams=1.2)
eave(T, E, EV + 0.08, DARK, 0.18, 0.12); lantern(T, 0, 0, 2.8, 2.8, 0.7, 1.75, 2.4, WH, 7, 7)
for v in (-2.6, 0.2): T.box('metal', 4.9, 6.5, v, v + 1.9, -0.9, 1.35, DARK, 'b')
for u, v in ((H + 0.12, H - 0.25), (H + 0.12, -H + 0.25), (-H + 0.25, -H - 0.12), (H - 0.25, H + 0.12)): T.small().tube('metal', [(u, v, G(u, v) + 0.1), (u, v, EV - 0.5)], 0.06, 0x5a4a40, 6)
B = T.front((H + 1.1, DV + 2.45), (H + 1.1, DV - 2.45), FL + 3.55, FL - 0.6, WH, part='plaster', proud=0.0, yg=lambda s: FL, foot=0.96, seed=31); B.cut(2.45, 3.1, FL - 0.02, FL + 3.0, None, 0, 1.12, dim(WH, 0.97), floor=False)
for e in (0, 1):
    s0 = 0.0 if e == 0 else 4.0
    for j in range(6): B.box('plaster', s0 - (0.05 if e == 0 else 0), s0 + 0.9 + (0.05 if e else 0), 0, 0.09, FL + 0.08 + 0.49 * j, FL + 0.5 + 0.49 * j, dim(WH, 1.02), '')
B.box('plaster', -0.12, 5.02, 0, 0.14, FL + 3.0, FL + 3.12, WH, ''); B.done(ends='lr', cap=True)
t = T.turn(deg=-90); t.gable(-DV - 2.62, -DV + 2.62, H + 1.12, FL + 3.55, FL + 4.45, WH, p=0.2, t=0.28, back=1.15, blocks=False, roof=TAR)
T.face('slabs', [(H - 0.9, DV - 1.55, FL + 0.005), (H + 1.35, DV - 1.55, FL + 0.005), (H + 1.35, DV + 1.55, FL + 0.005), (H - 0.9, DV + 1.55, FL + 0.005)], 0xa39a90, (0, 0, 1))
for e in (-1, 1): S.solid(*W(H + 0.6, DV + e * 2.0), DEG, 0.62, 0.45, FL + 3.4)
S.wall(*[W(*p) for p in ((H, DV - 1.55), (H, -H), (-H, -H), (-H, H), (H, H), (H, DV + 1.55))][::-1], top=EV)
for u in (7.4, 3.6, -0.4): v = -H - 4.2; y = G(u, v); T.lathe('plaster', u, v, [(0.09, y - 0.3), (0.09, y + 1), (0.045, y + 8.4), (0.09, y + 8.45), (0.06, y + 8.6)], WH, 8); S.post(*W(u, v), 0.1, y + 6)
for u, c in ((5.4, 0x9c4a3c), (-4.9, 0x3f5a6a)):                                   # (two long banners on iron arms to the street, invented)
    F = T.small(); F.box('paint', u - 0.04, u + 0.04, -H - 1.05, -H - 0.2, FL + 1.2, FL + 6.9, c, ''); F.box('metal', u - 0.03, u + 0.03, -H - 1.2, -H, FL + 6.95, FL + 7.0, DARK, ''); F.box('metal', u - 0.03, u + 0.03, -H - 1.2, -H, FL + 1.1, FL + 1.15, DARK, '')

# ---------------------------------------------------------------- Lohrmann's granary: u to the south, v to the yard (west)
DEG2, FL2, EV2, HU, HV = 69.0, -11.25, -3.0, 16.25, 9.6; O2 = (3151.2, 740.9); T2 = S.turn(k, O2, DEG2, f); W2 = lambda u, v: (O[0] + T2.P(u, v)[0], O[1] + T2.P(u, v)[1]); G2 = lambda u, v: M.ground(*W2(u, v)); DU = -1.7
def slit(Q, s, y, lit=None):
    Q.win(s, 0.62, y, y + 1.3, panes=(2, 4), head='seg', rise=0.08, depth=0.24, frame=0x4f5a58, fw=0.05, sill=None, case=0.0, lit=lit); Q.box('stone', s - 0.42, s + 0.42, 0, 0.07, y - 0.12, y, GRAN, '')
    N = Q.dirs()[0]; Q.quad('brick', [(s - 0.4, 0.025, y + 1.24), (s + 0.4, 0.025, y + 1.24), (s + 0.46, 0.025, y + 1.52), (s - 0.46, 0.025, y + 1.52)], BRICK2, N)
P2 = [(-HU, -HV), (HU, -HV), (HU, HV), (-HU, HV)]
for i, (a, b) in enumerate(zip(P2, P2[1:] + P2[:1])):
    a, b = b, a; Q = wall(T2, a, b, EV2, G2, BRICK, 'brick', 40 + i, foot=0.95, deep=0.8, lit=0.08); L = Q.L; n = 8 if i % 2 == 0 else 4; g = 3.7 if n == 8 else 4.4
    for j in range(n):
        s = L / 2 + (j - (n - 1) / 2) * g; u = a[0] + (b[0] - a[0]) * s / L
        slit(Q, s, FL2 + 5.1, (j + i) % 4 == 1)
        if i == 2 and abs(u - DU) < 2.2: continue
        slit(Q, s, FL2 + 1.75, (j * 3 + i) % 4 == 0)
    if i == 2:
        s = abs(DU - a[0]); Q.cut(s, 3.1, FL2 - 0.02, FL2 + 3.0, 'seg', 0.2, 0.9, dim(BRICK, 0.9), floor=False)
        for s0, s1 in ((0, s - 1.6), (s + 1.6, L)): Q.box('stone', s0, s1, 0, 0.12, min(Q.yg(0), Q.yg(L)) - 0.7, FL2 + 0.42, GRAN, 'b')
        q = s + 5.6; Q.k = f; Q.box('paint', q - 0.55, q + 0.55, 0.12, 0.16, FL2 + 1.0, FL2 + 6.7, 0x3d4a9a, ''); Q.box('paint', q - 0.55, q + 0.55, 0.16, 0.18, FL2 + 4.5, FL2 + 6.7, 0x9aa98c, ''); Q.k = k
    else: Q.box('stone', 0, L, 0, 0.12, min(Q.yg(0), Q.yg(L)) - 0.7, FL2 + 0.42, GRAN, 'b')
    Q.done(ends='', cap=False)
OUT = P2[::-1]; T2.mould(OUT, [(0, EV2 - 1.0), (0.06, EV2 - 0.98), (0.06, EV2 - 0.86), (0, EV2 - 0.84)], BRICK2, part='brick'); T2.blocks(OUT, EV2 - 0.62, 0.3, 0.2, 0.24, 0.13, BRICK2, part='brick'); T2.mould(OUT, [(0, EV2 - 0.33), (0.16, EV2 - 0.31), (0.16, EV2 - 0.18), (0.3, EV2 - 0.1), (0.36, EV2), (0, EV2 + 0.03)], BRICK2, part='brick')
E = [(-HU - 0.6, -HV - 0.5), (HU + 0.6, -HV - 0.5), (HU + 0.6, HV + 0.5), (-HU - 0.6, HV + 0.5)]; R = ((-6.65, 0.0), (6.65, 0.0)); RY = 1.5
for a, b, c, d in ((E[0], E[1], R[0], R[1]), (E[1], E[2], R[1], R[1]), (E[2], E[3], R[1], R[0]), (E[3], E[0], R[0], R[0])): slope(T2, a, b, c, d, EV2 + 0.05, RY, TIN, rows=3, seams=0.95)
eave(T2, E, EV2 + 0.08, dim(TIN, 0.75), 0.18, 0.14); T2.bar('plaster', (*R[0], RY + 0.02), (*R[1], RY + 0.02), 0.2, 0.1, dim(TIN, 0.9))
lantern(T2, 0.2, 0, 2.3, 1.7, 0.7, 2.05, 2.75, TIN, 5, 3); [lantern(T2, u, 0, 1.25, 1.25, 0.2, 1.65, 2.2, TIN, 3, 3) for u in (-7.9, 8.2)]
F = T2.small()                                                                    # (the canopy: a sheet that rises from the wall and is bent over it, steel struts, glass)
for e in (-1, 1):
    u = DU + e * 1.95; F.tube('metal', [(u, HV + 0.05, FL2 + 1.9), (u, HV + 1.7, FL2 + 3.55)], 0.05, DARK, 6); F.tube('metal', [(u, HV + 0.05, FL2 + 3.35), (u, HV + 1.0, FL2 + 3.7), (u, HV + 2.1, FL2 + 3.5)], 0.05, DARK, 6); F.tube('metal', [(u, HV + 0.05, FL2 + 1.9), (u, HV + 0.05, FL2 + 3.4)], 0.05, DARK, 6)
for (v0, y0), (v1, y1) in (((0.05, 3.42), (1.0, 3.77)), ((1.0, 3.77), (2.15, 3.55))): T2.face('glass', [(DU - 2.15, HV + v0, FL2 + y0), (DU + 2.15, HV + v0, FL2 + y0), (DU + 2.15, HV + v1, FL2 + y1), (DU - 2.15, HV + v1, FL2 + y1)], GLASS, (0, 0.2, 1)); T2.face('metal', [(DU - 2.15, HV + v0, FL2 + y0 - 0.05), (DU + 2.15, HV + v0, FL2 + y0 - 0.05), (DU + 2.15, HV + v1, FL2 + y1 - 0.05), (DU - 2.15, HV + v1, FL2 + y1 - 0.05)], 0x6a7078, (0, -0.2, -1))
for v, y in ((1.0, 3.72), (2.15, 3.5)): T2.bar('metal', (DU - 2.15, HV + v, FL2 + y), (DU + 2.15, HV + v, FL2 + y), 0.07, 0.07, DARK)
T2.face('slabs', [(DU - 1.55, HV - 0.9, FL2 + 0.005), (DU + 1.55, HV - 0.9, FL2 + 0.005), (DU + 1.55, HV + 1.2, FL2 + 0.005), (DU - 1.55, HV + 1.2, FL2 + 0.005)], 0xa39a90, (0, 0, 1))
S.wall(*[W2(*p) for p in ((DU - 1.55, HV), (-HU, HV), (-HU, -HV), (HU, -HV), (HU, HV), (DU + 1.55, HV))][::-1], top=EV2)

# ---------------------------------------------------------------- what a car meets, what goes: the survey's two houses, the yard's trees before the doors
S.house(-1240, *O1, hide=True, r=20, reach=20); S.free(*O1, DEG, 11.9, 11.0); S.house(-1218, *O2, hide=True, r=24, reach=24); S.free(*O2, DEG2, 16.8, 10.2)
S.clear(*[W(u, v) for u, v in ((-11, -11), (11, -11), (13, -6), (24, -6), (24, 7), (13, 12), (-11, 11))]); S.clear(*[W2(u, v) for u, v in ((-17, -10), (17, -10), (17, 10), (6, 11), (6, 24), (-9, 24), (-9, 11), (-17, 10))])
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
