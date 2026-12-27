"""The A. Le Coq brewery's old malt house and its shop (Laulupeo pst 15), Tartu's beer museum, open to drive through (halls.py): in through the shop from the car
park and out over the crossing, then through the time tunnel, round under the malt tower, between the green drums and out through the pub (Martin, 27 Dec 2026:
"Let's do them! Find inside pics too, use whatever resource needed").
Known: the outlines, heights and roofs (the Land Board's laser flight), the fronts (its slanted air photographs, the brewery's own pictures), what the rooms show
and look like and the order they come in (the pictures and texts of the museum, ollemaailm.alecoq.ee): the wall of copper vessels, the glass tubes of malt, the black
tunnel with its frames of light, the riveted drums of 1898 under vaults of brick, the round room with the red bottles, the furnace, the stout of 1869, the pub.
Guessed: where each room lies in the house and how big it is, that all of them are on the ground floor, the two doors in the end with the picture (the one under
the red canopy is seen from the air), and what the picture on that wall shows: it is made up here. The doors are wider than they are.
u: along the yard from the corner by the crossing to the tower's end; v: from the yard into the malt house (under 0: the yard and, past it, the shop).
Run: /tmp/bv/bin/python tools/tartu/blender/alecoq.py"""
from inside import *
from naves import arch, dome, face, pillar, reveal, sheet

parts.hold(0.5)
FL, CL, HD = 21.9, 26.4, 25.0                                               # (the malt house: its floor, ceiling and doors' heads)
FS, CS, HS = 22.85, 25.75, 25.4                                             # (the shop's)
W, D, UO = 34.5, 17.5, 24.0                                                 # (the malt house; where its old red end begins)
TU, TV, TR, TI = 28.2, 5.3, 6.3, 5.7                                        # (the round tower: its middle, outside and inside)
P0, P1, Q0, Q1 = -24.4, 1.4, -23.5, -14.4                                   # (the shop)
disk = lambda r, n=32: Polygon([(TU + r * math.cos(2 * math.pi * i / n), TV + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
MALT, SHOP = box(0, 0, W, D).union(disk(TR)), box(P0, Q0, P1, Q1)
begin('alecoq', (511.0, 2281.5), (483.5, 2260.6), list(MALT.exterior.coords)[:-1], FL, CL, HD, 41.75)
ring_ = lambda g: list(orient(g, -1).exterior.coords)[:-1]
SF = sides(ring_(SHOP)); H.G = H.F = [*H.F, *SF]; H.poly = MALT.union(SHOP)
D1 = door('the time tunnel', (0, 3.3), 4.0, 3.0); D2 = door('the pub', (0, 12.55), 4.0, 3.4); D3 = door('the red canopy', (18.2, 0), 4.2, 2.6)
with level(FS, CS, HS): D4 = door('the shop', (P0, -19.6), 4.2, 3.2); D5 = door('the crossing', (-6.0, Q1), 4.6, 2.8)
YEL, OLDB, PLINTH, MER, SASH, PANE, COAL, ROOFD, RED, MAROON = 0xffd48c, 0xb9603f, 0xcfc4ae, 0xd9d5cc, 0x3a3432, 0x4a4f57, 0x24252a, 0x5b5e64, 0xb23a33, 0x7c2f2f
s, fine, k = kit('shell'), kit('fine'), kit('in')
B = 20.6                                                                    # (where the outer walls' feet are)
F = lambda a, b, n: Line(a, b, n)
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf'; ROMAN = SERIF.replace('BoldItalic', 'Bold')


# ---------------------------------------------------------------- outside
def sheer(l, y0, y1, part, col, opens=(), holes=(), deep=0.18, frame=SASH, glass=PANE, bay=0.8, warm=0.15, a=0.0, b=None, vary=0.05):
    """A front with its windows, open at its doors (holes: from, to along it, the head)."""
    x, b = a, l.L if b is None else b; go = lambda c, d, y, z, had: pierced(l, c, d, y, z, had, part, col, deep, frame, glass, warm, bay, vary=vary)
    h = max((h for p, q, h in holes), default=y0)
    go(a, b, h, y1, [w for w in opens if w[2] >= h and w[0] > a and w[1] < b]) if y1 > h else None
    for p, q, h_ in [*sorted(holes), (b, b, 0)] if holes else ():
        if p - x > 0.05: go(x, p, y0, h, [w for w in opens if w[3] < h and w[0] > x + 0.1 and w[1] < p - 0.1])
        x = q
def rowsof(c0, c1, n, w, ys): return [(c0 + (c1 - c0) * (i + 0.5) / n - w / 2, c0 + (c1 - c0) * (i + 0.5) / n + w / 2, y, z) for i in range(n) for y, z in ys]
hole = lambda d: (d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, d['head'])
span = lambda l, a, b, v: tuple(sorted((l.at(a, v), l.at(b, v))))

# the yellow house: a band of windows under the roof, a pale foot, the red canopy by the tower
Y1, T0 = 42.1, TU - math.sqrt(TR ** 2 - TV ** 2)                             # (its parapet; where the tower comes out of the yard's front)
S = F((0, 0), (T0, 0), (0, -1)); at = lambda u: S.at(u, 0)
hS = (at(18.2) - 2.1, at(18.2) + 2.1, HD) if D3 else None; wS = [(*span(S, 1.6 + 2.36 * i, 3.4 + 2.36 * i, 0), 38.7, 40.1) for i in range(9)]
sheer(S, B, Y1, 'brick', YEL, wS + [(*span(S, a, b, 0), 22.7, 23.8) for a, b in ((2.0, 5.2), (6.4, 9.6))], [hS], bay=0.9)
for a, b in ((0, hS[0]), (hS[1], S.L)): skin(S, 'plaster', a, b, B, 22.68, PLINTH, 0.05); skin(S, 'plaster', a, b, 23.85, 25.4, PLINTH, 0.05)
Q_ = sorted([0, *span(S, 2.0, 5.2, 0), *span(S, 6.4, 9.6, 0), hS[0], hS[1], S.L])
for a, b in zip(Q_[::2], Q_[1::2]): skin(S, 'plaster', a, b, 22.68, 23.85, PLINTH, 0.05)
a, b = span(S, 14.2, 22.0, 0); S.block(s, 'metal', a, b, 0, 1.9, 25.45, 25.62, MAROON); S.block(s, 'metal', a, b, 1.82, 1.94, 25.25, 25.7, dim(MAROON, 0.85), '')
portal(D3, COAL); letters(s, S, at(18.2), 26.05, 'ÕLLEMUUSEUM', 0.5, 0x2c2320, 0.05, 'paint', 0, ROMAN)
E_ = F((0, 0), (0, D), (-1, 0)); ev = lambda v: E_.at(0, v); hE = [(ev(d['line'].p(d['s'])[1]) - d['w'] / 2, ev(d['line'].p(d['s'])[1]) + d['w'] / 2, HD) for d in (D1, D2)]
sheer(E_, B, Y1, 'brick', YEL, [(*span(E_, 0, 0, 0), 0, 0)] * 0 + [(min(ev(a), ev(a + 2.5)), max(ev(a), ev(a + 2.5)), 38.5, 40.2) for a in (1.6, 5.4, 9.2, 13.0)], hE, bay=0.85)
x = 0.0
for a, b, h in [*sorted(hE), (E_.L, E_.L, 0)]: skin(E_, 'plaster', x, a, B, 25.9, PLINTH, 0.05) if a - x > 0.1 else None; x = b
for a, b, h in hE: skin(E_, 'plaster', a, b, HD, 25.9, PLINTH, 0.05)
for d in (D1, D2): portal(d, COAL)
for d, t in ((D1, 'AJATUNNEL'), (D2, 'PUBI')): board(s, d['line'], d['s'], 25.18, t, 0.34, 0x1b1b1e, 0xf3e6c8, 0.24, 0.3, 0.08, font=ROMAN)
# (the picture on it: an old engraving of a brewery, made up)
m0, m1 = min(ev(2.6), ev(14.9)), max(ev(2.6), ev(14.9)); My0, My1 = 28.6, 36.6; MW, MH = m1 - m0, My1 - My0
E_.block(s, 'metal', m0 - 0.12, m1 + 0.12, 0, 0.08, My0 - 0.12, My1 + 0.12, 0xe9e5da, 'i')
INKS = (0xe6e1d4, 0xc9c4b7, 0x9a968c, 0x6c6963, 0x45433f)
def ink(x0, x1, y0, y1, c, o): E_.sheet(s, 'paint', m0 + MW * x0, m0 + MW * x1, My0 + MH * y0, My0 + MH * y1, INKS[c], o)
for j in range(14): ink(0, 1, j / 14, (j + 1) / 14, 0 if j > 3 else 1, 0.1) if j % 2 or j < 4 else ink(0, 1, j / 14, (j + 1) / 14, 0, 0.1)
for i in range(9): x = 0.04 + 0.11 * i + 0.03 * math.sin(i * 2.1); ink(x, min(0.99, x + 0.09), 0.8 + 0.05 * math.sin(i * 1.7), 0.815 + 0.05 * math.sin(i * 1.7), 1, 0.105)
for x0, x1, h, c in ((0.05, 0.2, 0.42, 2), (0.2, 0.36, 0.56, 1), (0.36, 0.45, 0.78, 2), (0.45, 0.66, 0.6, 1), (0.66, 0.8, 0.46, 2), (0.8, 0.95, 0.36, 1)):
    ink(x0, x1, 0.2, h, c, 0.11); ink(x0 - 0.005, x1 + 0.005, h, h + 0.03, 4, 0.115); n = max(2, round((x1 - x0) / 0.025))
    for i in range(n):
        for y in np.arange(0.24, h - 0.07, 0.1): ink(x0 + (x1 - x0) * (i + 0.3) / n, x0 + (x1 - x0) * (i + 0.7) / n, y, y + 0.055, 4, 0.12)
for x, y0, y1 in ((0.27, 0.56, 0.9), (0.405, 0.78, 0.95), (0.72, 0.46, 0.8)): ink(x - 0.009, x + 0.009, y0, y1, 3, 0.11); [ink(x + 0.02 * i, x + 0.02 * i + 0.045, y1 + 0.01 * i, y1 + 0.018 + 0.01 * i, 2, 0.112) for i in range(3)]
for i in range(17): x = 0.03 + 0.056 * i; ink(x, x + 0.03, 0.08 + 0.03 * (i % 3), 0.13 + 0.05 * (i % 2) + 0.03 * (i % 3), 3 if i % 3 else 4, 0.12)
E_.block(s, 'metal', min(ev(1.0), ev(2.0)), max(ev(1.0), ev(2.0)), 0, 0.06, 26.6, 28.0, 0xf0ede4, 'i')
N = F((0, D), (W, D), (0, 1)); nu = lambda a, b, y, z: (*span(N, a, b, D), y, z)
sheer(N, B, Y1, 'brick', YEL, [nu(1.2 + 2.45 * i, 3.0 + 2.45 * i, 38.6, 40.2) for i in range(8)] + [nu(1.4 + 1.63 * i, 2.2 + 1.63 * i, y, y + 1.0) for i in range(12) for y in (28.4, 31.4, 34.6)], a=span(N, 0, UO, D)[0], b=span(N, 0, UO, D)[1], bay=0.9)
a, b = span(N, 0, UO, D); skin(N, 'plaster', a, b, B, 25.3, PLINTH, 0.05); a, b = span(N, 21.4, 23.2, D); N.block(s, 'glass', a, b, 0, 0.04, 26.0, 40.6, 0x5c7a9c, 'i')
for y in np.arange(27.2, 40, 1.2): N.block(fine, 'paint', a, b, 0.04, 0.09, y, y + 0.08, 0xbfc7d0, 'i')
for i, y in enumerate((27.0, 30.6, 34.2, 37.8)):                             # (the fire stair at the corner)
    a, b = span(N, 0.3, 4.4, D); N.block(s, 'metal', a, b, 0.05, 1.3, y, y + 0.08, SASH, ''); N.block(fine, 'metal', a, b, 1.25, 1.3, y + 1.0, y + 1.06, SASH, '')
    for x in (a, (a + b) / 2, b - 0.05): N.block(fine, 'metal', x, x + 0.05, 1.25, 1.3, y, y + 1.0, SASH, 'tb')
    if y < 37: p, q = (a + 0.4, b - 0.4) if i % 2 else (b - 0.4, a + 0.4); s.bar('metal', N.P(p, 0.9, y), N.P(q, 0.9, y + 3.6), 0.6, 0.1, SASH)
# the old red end, its parapet of stone caps, and the tower
OLD = box(UO, 0, W, D).difference(disk(TR)); YR = box(0, 0, UO, D).difference(disk(TR))
sheer(N, B, 44.0, 'brick', OLDB, [nu(u, u + 0.9, y, y + 1.6) for u in (25.6, 28.6, 31.6) for y in (25.2, 29.4, 33.6, 37.8)], a=span(N, UO, W, D)[0], b=span(N, UO, W, D)[1], bay=0.5)
v0 = TV + math.sqrt(TR ** 2 - (W - TU) ** 2) if W - TU < TR else 0.0; X = F((W, v0), (W, D), (1, 0)); sheer(X, B, 44.0, 'brick', OLDB, rowsof(1.4, X.L - 1.0, 3, 0.9, [(25.2, 26.8), (29.4, 31.0), (33.6, 35.2), (37.8, 39.4)]), bay=0.5)
q = F((UO, TV + math.sqrt(TR ** 2 - (UO - TU) ** 2)), (UO, D), (-1, 0)); skin(q, 'brick', 0, q.L, 41.7, 44.0, OLDB, 0.0)
for l in (F((UO, D), (W, D), (0, 1)), X, q): l.block(s, 'concrete', -0.1, l.L + 0.1, -0.45, 0.14, 44.0, 44.22, MER, '')
g = max(getattr(YR, 'geoms', [YR]), key=lambda q: q.area); roof(g, 41.75, Y1, ROOFD, 0x8b8d90, s, 0.3)
for g in getattr(OLD, 'geoms', [OLD]):
    if g.area > 4: tiles(s, 'concrete', g, 42.8, 6, ROOFD, 1); H.roofs.append(dict(p=ring_(g), y=42.8))
for u, v in ((3, 5), (7, 5.6), (11, 5), (15, 5.6), (5, 12), (16, 12)): s.lathe('metal', u, v, [(0.12, 41.75), (0.12, 42.7), (0.2, 42.75), (0.0, 42.9)], 0x4a4c50, 7)
n = 40; A = [(TU + TR * math.cos(2 * math.pi * i / n), TV + TR * math.sin(2 * math.pi * i / n)) for i in range(n)]; out_ = lambda p: not box(0.3, 0.3, W - 0.3, D - 0.3).contains(Point(p))
for i in range(n):
    p, q = A[i], A[(i + 1) % n]; c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); l = F(p, q, (c[0] - TU, c[1] - TV)); y0 = B if out_(c) else 41.7; w = [(l.L / 2 - 0.3, l.L / 2 + 0.3, y, y + 1.0) for y in ((25.4, 27.9, 30.9, 33.0, 37.0) if i % 4 == 0 else ()) if y > y0]
    col = lambda u, v, y: mixed(0xc96f4b, 0xb65f3f, 0.5 + 0.5 * math.sin(y * 1.3 + i * 0.7 + 2 * math.sin(y * 0.4))); pierced(l, 0, l.L, y0, 43.9, w, 'brick', 0xc06645, 0.15, MER, PANE, 0.3, 0.5, vary=0.07)
    if y0 == B: l.block(s, 'brick', 0, l.L, 0, 0.07, 29.6, 29.8, 0x6f3526, '')
def round_(kk, part, u, v, prof, col, n=40): kk.lathe(part, u, v, prof, col, n, cap=False)
round_(s, 'concrete', TU, TV, [(TR, 43.5), (6.75, 44.3), (6.95, 44.4)], MER); round_(s, 'brick', TU, TV, [(6.95, 44.4), (6.95, 45.9)], 0xc06645); round_(s, 'concrete', TU, TV, [(6.98, 45.75), (6.98, 45.9)], MER)
for i in range(n):                                                          # (the parapet's inner side, its merlons with their pale caps)
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; ri, ro = 6.45, 6.95; p = lambda r, t, y: (TU + r * math.cos(t), TV + r * math.sin(t), y); c = (a + b) / 2; nn = (math.cos(c), math.sin(c), 0); inn = (-nn[0], -nn[1], 0); top = 46.9 if i % 2 else 45.9
    s.face('brick', [p(ri, a, 45), p(ri, b, 45), p(ri, b, top), p(ri, a, top)], 0xa8573b, inn); s.face('concrete', [p(ri, a, top), p(ri, b, top), p(ro, b, top), p(ro, a, top)], MER, (0, 0, 1))
    if i % 2:
        s.face('brick', [p(ro, a, 45.9), p(ro, b, 45.9), p(ro, b, top), p(ro, a, top)], 0xc06645, nn)
        for t, g_ in ((a, -1), (b, 1)): s.face('brick', [p(ri, t, 45.9), p(ro, t, 45.9), p(ro, t, top), p(ri, t, top)], 0xb05c3f, (-math.sin(t) * g_, math.cos(t) * g_, 0))
        for f in (0, 1): r0, r1 = ((ro + 0.1, ro + 0.1), (ri - 0.1, ri - 0.1))[f]; s.face('concrete', [p(r0, a - 0.01, top), p(r0, b + 0.01, top), p(r1, b + 0.01, top + 0.2), p(r1, a - 0.01, top + 0.2)], MER, nn if f == 0 else inn)
        s.face('concrete', [p(ri - 0.1, a - 0.01, top + 0.2), p(ri - 0.1, b + 0.01, top + 0.2), p(ro + 0.1, b + 0.01, top + 0.2), p(ro + 0.1, a - 0.01, top + 0.2)], MER, (0, 0, 1))
DECK = disk(6.4); tiles(s, 'concrete', DECK, 45.0, 4, ROOFD, 1); H.roofs.append(dict(p=ring_(DECK), y=45.0))
round_(s, 'brick', TU, TV, [(1.35, 45.0), (1.35, 46.4), (1.15, 46.6), (1.1, 51), (1.05, 55.6)], 0xc06645, 18); round_(s, 'metal', TU, TV, [(1.05, 55.6), (1.3, 55.9), (1.35, 56.3), (2.1, 57.2)], 0xb9bec4, 20)
for i in range(20):
    a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 0.62) / 20; c = (a + b) / 2; P = [(TU + r * math.cos(t), TV + r * math.sin(t), y) for t, r, y in ((a, 2.1, 57.2), (b, 2.1, 57.2), (b, 2.25, 58.1), (a, 2.25, 58.1))]
    for g_ in (1, -1): s.face('metal', P, 0xd5dade, (math.cos(c) * g_, math.sin(c) * g_, 0))
s.lathe('metal', TU, TV, [(2.1, 57.2), (0.9, 57.7), (0.12, 58.3)], 0x9aa1a8, 20); s.lathe('metal', TU, TV, [(0.05, 58.2), (0.05, 61.8), (0.0, 61.9)], 0xd5dade, 6)
for g_ in (1, -1):
    for a in range(4): p = lambda t, y: (TU - 0.05 - 0.5 * t, TV - 0.05 - 0.12 * math.sin(t * 1.9), y); s.face('paint', [p(a, 60.5), p(a + 1, 60.5), p(a + 1, 61.7), p(a, 61.7)], 0xc4283a, (0, g_, 0))
both((TU - 1.2, TV), (TU + 1.2, TV), (0, 1), 56, 44.9); both((TU, TV - 1.2), (TU, TV + 1.2), (1, 0), 56, 44.9)

# the shop: red brick, a black canopy round its corner, glass under it
BR = 0xb3583c; C0 = -13.6
G1, G2, G3, G4 = F((P0, Q0), (P0, Q1), (-1, 0)), F((P0, Q1), (P1, Q1), (0, 1)), F((P1, Q0), (P1, Q1), (1, 0)), F((P0, Q0), (P1, Q0), (0, -1))
gv, gu = lambda v: G1.at(P0, v), lambda u: G2.at(u, Q1)
with level(FS, CS, HS):
    for d in (D4, D5): portal(d, COAL)
hv = (gv(D4['line'].p(D4['s'])[1]) - 2.1, gv(D4['line'].p(D4['s'])[1]) + 2.1, HS); hu = (gu(-6.0) - 2.3, gu(-6.0) + 2.3, HS)
sheer(G1, 21.8, 28.7, 'brick', BR, [(min(gv(a), gv(b)), max(gv(a), gv(b)), 22.95, HS - 0.05) for a, b in ((-17.4, -14.8), (-23.0, -21.9))], [hv], glass=0x2f3a42, frame=COAL, bay=1.2, warm=1.0)
sheer(G2, 21.4, 28.4, 'brick', BR, [(min(gu(a), gu(b)), max(gu(a), gu(b)), 23.0, HS - 0.05) for a, b in ((-24.0, -19.4), (-18.8, -14.4))] + [(min(gu(u), gu(u + 0.8)), max(gu(u), gu(u + 0.8)), 23.3, 25.3) for u in (-12.6, -11.0, -2.4, -0.9)], [hu], glass=0x2f3a42, frame=COAL, bay=1.15, warm=1.0)
sheer(G3, 21.4, 28.4, 'brick', BR); sheer(G4, 21.4, 28.4, 'brick', BR, [w for w in rowsof(1, 24.8, 9, 1.2, [(25.6, 26.6)])], bay=0.6)
CAN = [(-30.0, Q0 - 0.8), (P0, Q0 - 0.8), (P0, Q1), (C0, Q1), (C0, -12.4), (-30.0, -12.4)]; cy = 25.75
tiles(s, 'metal', Polygon(CAN), cy + 0.55, 5, 0x2d2f34, 1); tiles(s, 'metal', Polygon(CAN), cy, 2.4, 0x34363b, -1); H.under.append((Polygon(CAN), cy)); H.roofs.append(dict(p=CAN, y=cy + 0.55))
for l in sides(CAN): l.block(s, 'metal', 0, l.L, -0.05, 0.03, cy - 0.02, cy + 0.6, 0x26272b, 'i')
for u, v in ((-29.6, -23.9), (-29.6, -12.8), (-23, -12.8), (-17, -12.8)): s.box('metal', u - 0.09, u + 0.09, v - 0.09, v + 0.09, 22.0, cy, 0x26272b, 'tb'); post(u, v, 0.14, 0.14, cy)
for u, v in ((-27.4, -21.2), (-27.4, -17.6), (-27.4, -14.2), (-20, -13.4), (-16, -13.4)): s.box('lamp', u - 0.14, u + 0.14, v - 0.14, v + 0.14, cy - 0.05, cy - 0.01, 0xfff0d2, 't')
CF = F((-30.0, Q0 - 0.8), (-30.0, -12.4), (-1, 0)); letters(s, CF, CF.L / 2, cy + 0.17, 'TERE TULEMAST!', 0.26, 0xf4f0e6, 0.06, 'lamp', 0, BOLD, True, space=1.25); letters(s, G1, gv(-18.6), 26.95, 'A. Le Coq', 1.25, 0xf8f5ec, 0.12, 'lamp', 0, SERIF, True)
roof(ring_(SHOP), 28.1, 28.5, ROOFD, 0x3a3c40, s, 0.35)
l = F((-34.6, -11.0), (-34.6, -7.2), (-1, 0)); y = land(-33.6, -9) - 0.2; s.box('brick', -34.6, -31.6, -11.2, -7.0, y, y + 0.75, BR, 'b'); s.box('concrete', -34.4, -31.8, -11.0, -7.2, y + 0.7, y + 0.78, 0x6c5a4a, 'b'); post(-33.1, -9.1, 1.5, 2.1, y + 1.3)
for i in range(34):                                                         # (the raised bed before it)
    u, v, f = -34.2 + 2.3 * rnd.random(), -10.9 + 3.6 * rnd.random(), y + 0.72; t, h_ = rnd.random() * 6.3, 0.5 + 0.5 * rnd.random(); c_, s_ = math.cos(t), math.sin(t)
    for g_ in (1, -1): s.face('concrete', [(u - s_ * 0.16, v + c_ * 0.16, f), (u + s_ * 0.16, v - c_ * 0.16, f), (u + c_ * 0.25 + s_ * 0.05, v + s_ * 0.25, f + h_), (u + c_ * 0.25 - s_ * 0.05, v + s_ * 0.25, f + h_)], rnd.choice((0x6f8f5a, 0x86a266, 0x5f7f56, 0x9a8f5a)), (c_ * g_, s_ * g_, 0.2))


# ---------------------------------------------------------------- inside
def shut(l, a=0.0, b=None, gaps=(), top=26.9):
    x, b = a, l.L if b is None else b
    for p, q_ in [*sorted(gaps), (b, b)]:
        if p - x > 0.05: both(l.p(x), l.p(p), l.n, top)
        x = q_
def room(l, y1, part, col, gaps=(), panes=(), size=1.7, a=0.0, b=None, top=26.9, tone=0xf0d6a8, glow=1.2):
    """A wall of a room: its openings (from, to, head), its windows (from, to, foot, head)."""
    b = l.L if b is None else b; got = [rect(p, q_, H.floor - 1, h) for p, q_, h in gaps] + [pane(k, l, (p + q_) / 2, q_ - p, u_, z_, 0, None, 0.35, part, col, 2, 0.7, tone, glow, COAL) for p, q_, u_, z_ in panes]
    plate(k, l, rect(a, b, H.floor, y1).difference(unary_union(got)) if got else rect(a, b, H.floor, y1), part, col, size); shut(l, a, b, [(p, q_) for p, q_, h in gaps], top)
def neck(l, d, col, part='lit brick', deep=0.35): x = l.at(*d['line'].p(d['s'])); edge(k, l, head(x, d['w'], H.floor - 0.05, d['head'], 0, None), -deep, 0, part, col); return (x - d['w'] / 2, x + d['w'] / 2, d['head'])
def tube(P, r, col, part='lit metal', n=8):
    """A pipe through points."""
    for p, q in zip(P, P[1:]): k.bar(part, p, q, r * 2, r * 2, col, 'az')
def disc_(l, x, y, r, o, col, part='lit render', n=16, lit=False): k.face(part, [l.P(x + r * math.cos(2 * math.pi * i / n), o, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, l.N, lit)
def ringed(l, x, y, r0, r1, o, col, part='lit metal', n=16):
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; k.face(part, [l.P(x + r * math.cos(t), o, y + r * math.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], col, l.N)
def wheel(l, x, y, r, o0, o1, col, part='lit metal', n=16):
    """A round thing that stands out of a wall."""
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c = (a + b) / 2; k.face(part, [l.P(x + r * math.cos(a), o0, y + r * math.sin(a)), l.P(x + r * math.cos(b), o0, y + r * math.sin(b)), l.P(x + r * math.cos(b), o1, y + r * math.sin(b)), l.P(x + r * math.cos(a), o1, y + r * math.sin(a))], col, (l.d[0] * math.cos(c), l.d[1] * math.cos(c), math.sin(c)))
    disc_(l, x, y, r, o1, col, part, n)
def picture_(l, x, y, w, h, cols, o=0.05, rim=COAL, lit=False):
    """A poster: a ground, a sun of colour, bands and a word's bar."""
    l.block(k, 'lit render', x - w / 2 - 0.04, x + w / 2 + 0.04, 0, o, y - 0.04, y + h + 0.04, rim, 'i'); l.sheet(k, 'lit render', x - w / 2, x + w / 2, y, y + h, cols[0], o + 0.01); disc_(l, x, y + h * 0.58, w * 0.33, o + 0.018, cols[1]); disc_(l, x, y + h * 0.58, w * 0.2, o + 0.024, cols[2]); l.sheet(k, 'lit render', x - w * 0.42, x + w * 0.42, y + h * 0.08, y + h * 0.24, cols[3], o + 0.018)
def spot(u, v, y=None, power=4.0): y = y or H.ceil; k.lathe('lit render', u, v, [(0.07, y - 0.24), (0.07, y)], COAL, 8, cap=False); k.lathe('lamp', u, v, [(0.0, y - 0.25), (0.065, y - 0.24)], 0xffe6be, 8); H.lamps.append((u, v, y - 0.35, power))
WALLB, VAULTB, STEELR, DARKW, GREENM, GREEND, COPPER, GOLDY = 0xa1705a, 0xa66f54, 0x9b4530, 0x37383d, 0x6fa184, 0x4f7f66, 0xb87a4c, 0xd9ab45
POST = [(0xc8553d, 0xe9c46a, 0xf3e9d8, 0x2f4a6d), (0x2f4a6d, 0xd9a441, 0xc8553d, 0xf3e9d8), (0xe9dcc0, 0xc8553d, 0x2f4a6d, 0xc8553d), (0xd9a441, 0x7c2f2f, 0xf3e9d8, 0x3b3530), (0x4f7f66, 0xf3e9d8, 0xd9a441, 0xf3e9d8), (0xf3e9d8, 0x4f7f66, 0xe9c46a, 0x7c2f2f)]
CONC = lambda i, j: (0x858079, 0x817c75)[(i + j) % 2]
def vaults(u0, u1, v0, v1, step=1.9, y=26.05, rise=0.33):
    """Flat vaults of brick between steel beams, as over the drums and the pub."""
    n = max(1, round((u1 - u0) / step)); w = (u1 - u0) / n
    for i in range(n):
        c = u0 + w * (i + 0.5); m = 5
        for a in range(4):
            va, vb = v0 + (v1 - v0) * a / 4, v0 + (v1 - v0) * (a + 1) / 4
            for j in range(m):
                q = lambda t: (c - w / 2 * math.cos(math.pi * t), y + rise * math.sin(math.pi * t)); (p0, z0), (p1, z1) = q(j / m), q((j + 1) / m); k.face('lit brick', [(p0, va, z0), (p0, vb, z0), (p1, vb, z1), (p1, va, z1)], dim(VAULTB, 0.94 + 0.12 * rnd.random()), (0, 0, -1))
    for i in range(n + 1): c = min(u1 - 0.08, max(u0 + 0.08, u0 + w * i)); k.box('lit metal', c - 0.08, c + 0.08, v0, v1, y - 0.14, y + 0.04, STEELR, 't')

# ---- the shop
SV0, SV1, SU0, SU1 = Q0 + 0.35, Q1 - 0.35, P0 + 0.35, P1 - 0.35
with level(FS, CS, HS):
    sh = box(SU0, SV0, SU1, SV1); hall(box(P0, SV0, SU0, SV1), 'lit concrete', 0x6d6a66, None); hall(box(-8.6, SV1, -3.4, Q1), 'lit concrete', 0x6d6a66, None); hall(sh, 'lit boards', lambda i, j: (0xa98662, 0xa07d5a, 0xa5825e)[(i * 2 + j) % 3], 0x3a3a3f, size=1.0)
    Lw = [F((SU0, SV0), (SU0, SV1), (1, 0)), F((SU0, SV1), (SU1, SV1), (0, -1)), F((SU1, SV0), (SU1, SV1), (-1, 0)), F((SU0, SV0), (SU1, SV0), (0, 1))]
    g1, g2 = neck(Lw[0], D4, COAL, 'lit render'), neck(Lw[1], D5, COAL, 'lit render'); lv, lu = lambda v: Lw[0].at(SU0, v), lambda u: Lw[1].at(u, SV1)
    room(Lw[0], CS, 'lit render', 0x45464c, [g1], [(min(lv(-17.3), lv(-15.0)), max(lv(-17.3), lv(-15.0)), FS + 0.1, HS)], top=26.2, tone=0xcfe0ee); room(Lw[1], CS, 'lit render', 0x45464c, [g2], [(min(lu(a), lu(b)), max(lu(a), lu(b)), FS + 0.2, HS) for a, b in ((-23.6, -19.6), (-18.6, -14.6))], top=26.2, tone=0xcfe0ee)
    room(Lw[2], CS, 'lit brick', WALLB, top=26.2); room(Lw[3], CS, 'lit render', 0x45464c, top=26.2)
    l = Lw[3]; x = lambda u: l.at(u, SV0); l.sheet(k, 'lit render', 0.1, l.L - 0.1, FS + 2.05, CS - 0.25, 0xb8322f, 0.02)
    for i, t in enumerate(('A. LE COQ', '1807', 'A. LE COQ', '1807')): letters(k, l, 3.6 + i * 6.0, FS + 2.2, t, 0.28, 0xf6f0e2, 0.04, 'lit render', 0, ROMAN)
    for i in range(3): picture_(l, 6.6 + i * 6.0, FS + 2.12, 0.9, 0.42, POST[i], 0.04)
    JUICE = (0xd94f43, 0xe9b44c, 0x7fb35a, 0x4f86b5, 0xf0e4c8, 0xc9609a, 0xe07b39); SHELVES['juice'] = (0.3, 0.26, JUICE); SHELVES['beer'] = (0.32, 0.2, (0x5b3a26, 0x3f5a3c, 0x7a4b28, 0xc9973f, 0x2f2a28))
    for a, b, t in ((0.4, 6.2, 'beer'), (7.0, 12.0, 'juice'), (12.6, 17.0, 'beer')): shelf(k, l, a, b, t, 0.42, 4, back=0x8a6446)
    for i in range(6):                                                          # (the cold cupboards in the far corner)
        a = 17.8 + i * 1.15; l.block(k, 'lit render', a, a + 1.1, 0, 0.7, FS, FS + 2.0, 0x202126, 'ib'); l.block(k, 'lit render', a, a + 1.1, 0.68, 0.74, FS + 1.75, FS + 2.02, 0xb8322f, 'i')
        for j in range(4): goods(k, l, a + 0.06, a + 1.04, 0.71, FS + 0.2 + j * 0.38, 0.3, 0.16, JUICE)
        l.block(k, 'lamp', a + 0.04, a + 0.07, 0.7, 0.73, FS + 0.15, FS + 1.7, 0xeaf6ff, 'i')
    post(*l.p(21.2, 0.35), 3.5, 0.4, FS + 2, l.d); post(*l.p(8.7, 0.2), 8.4, 0.25, FS + 2, l.d)
    gondola(k, (-20.6, -16.1), (-15.4, -16.1), 'juice', 3); post(-18.0, -16.1, 2.6, 0.45, FS + 1.5)
    def barrel_(u, v, f, h=0.95, r=0.36):
        k.lathe('lit wood', u, v, [(r * 0.8, f), (r, f + h * 0.35), (r, f + h * 0.65), (r * 0.8, f + h), (0, f + h)], 0x9a6b42, 12); [k.lathe('lit metal', u, v, [(q * r + 0.012, f + h * t - 0.03), (q * r + 0.012, f + h * t + 0.03)], 0x4a4a4e, 12, cap=False) for t, q in ((0.12, 0.88), (0.36, 1.0), (0.64, 1.0), (0.88, 0.88))]; post(u, v, r, r, f + h + 0.3)
    for u, v in ((-13.2, -15.6), (-12.2, -15.3), (-11.4, -16.0), (0.3, -21.4), (0.2, -20.2)): barrel_(u, v, FS); [k.lathe('lit render', u + 0.17 * math.cos(q), v + 0.17 * math.sin(q), [(0.045, FS + 0.95), (0.045, FS + 1.15), (0.018, FS + 1.24), (0.018, FS + 1.32), (0, FS + 1.32)], 0x4a2f22, 6) for q in (0.4, 2.0, 3.6, 5.1)]
    l = Lw[2]; counter(k, l, l.L - 4.6 if l.at(SU1, -15) > 4 else 0.8, l.L - 0.8 if l.at(SU1, -15) > 4 else 4.6, 0x8a6446, COAL, 0.9, 1.6, 1.05, 'lit wood', True); board(k, l, l.L / 2, FS + 2.0, 'A. Le Coq', 0.5, 0x202126, 0xf6e7c8, 0.03, 0.4, 0.08, 'lit render', SERIF)
    for u in np.arange(-22.5, 1, 3.0):
        for v in (-21.4, -18.4, -15.8): spot(u, v, None, 3.6)

# ---- by the red canopy: the ingredients of beer on boards of wood, the brewing in copper on a dark wall
I0 = 0.4
with zone('b'):
    k = kit('in'); E0, E1, EV = 12.6, 22.1, 7.6; WOODW = lambda i, j: (0x8a5f3f, 0x7f5638, 0x94683f)[(i * 2 + j) % 3]
    hall(box(16.0, 0, 20.4, I0), 'lit concrete', 0x7d7770, None); hall(box(E0, I0, E1, EV), 'lit concrete', CONC, 0xa8a199, size=1.5)
    LS, LN, LW, LE = F((E0, I0), (E1, I0), (0, 1)), F((E0, EV), (E1, EV), (0, -1)), F((E0, I0), (E0, EV), (1, 0)), F((E1, I0), (E1, EV), (-1, 0))
    room(LS, CL, 'lit boards', 0x8a5f3f, [neck(LS, D3, 0x6e4a30, 'lit wood')], size=0.9); room(LN, CL, 'lit render', DARKW); TG = (1.0, 5.4); xo = lambda l, u, a, b: tuple(sorted((l.at(u, a), l.at(u, b))))
    gW, gE = (*xo(LW, E0, *TG), 25.3), (*xo(LE, E1, 1.9, 6.7), 25.5); room(LW, CL, 'lit render', DARKW, [gW]); room(LE, CL, 'lit brick', WALLB, [gE]); edge(k, LE, head((gE[0] + gE[1]) / 2, gE[1] - gE[0], FL - 0.05, gE[2], 0, None), -0.6, 0, 'lit brick', 0x95644e)
    letters(k, LW, LW.at(E0, 6.55), 24.6, 'Ajatunnel', 0.34, 0xe0855a, 0.03, 'lit render', 0, ROMAN); letters(k, LW, LW.at(E0, 6.55), 24.15, 'Time Tunnel', 0.27, 0xf0ece2, 0.03, 'lit render', 0, ROMAN)
    for l, a0, a1 in ((LS, 12.9, 15.8), (LS, 20.6, 21.9)):                       # (glass tubes of malt, lit from above; hops on lit panels)
        p, q_ = span(l, a0, a1, I0); n = round((q_ - p) / 0.42)
        for i in range(n):
            u, v = l.p(p + (q_ - p) * (i + 0.5) / n, 0.22); c = rnd.choice((0xd9b06a, 0xc28a4a, 0x8f5a30, 0x5a3622, 0xe3c588)); k.lathe('lit render', u, v, [(0.11, FL + 0.35), (0.11, FL + 0.75)], COAL, 9, cap=False); k.lathe('lit render', u, v, [(0.1, FL + 0.75), (0.1, FL + 1.9)], c, 9, cap=False); k.lathe('lit render', u, v, [(0.11, FL + 1.9), (0.11, FL + 2.1), (0, FL + 2.1)], COAL, 9); k.lathe('lamp', u, v, [(0, FL + 2.6), (0.05, FL + 2.62), (0.05, FL + 2.7)], 0xffe2ae, 7)
        post(*l.p((p + q_) / 2, 0.22), (q_ - p) / 2, 0.2, FL + 2.2, l.d); H.lamps.append((*l.p((p + q_) / 2, 0.8), FL + 2.6, 5.0))
    p, q_ = span(LN, 12.9, 15.6, EV); LN.block(k, 'lit boards', p, q_, 0, 0.08, FL, CL, 0x8a5f3f, 'ib'); letters(k, LN, (p + q_) / 2, FL + 3.05, 'Õlle koostisosad', 0.27, 0xf6f0e2, 0.1, 'lit render', 0, ROMAN); letters(k, LN, (p + q_) / 2, FL + 2.72, 'Ingredients of beer', 0.2, 0xf6f0e2, 0.1, 'lit render', 0, ROMAN)
    for i in range(2):                                                          # (hops: cones of overlapping scales among their leaves, before a lit ground)
        a = p + 0.2 + i * 1.18; LN.block(k, 'lit render', a - 0.05, a + 1.1, 0.08, 0.12, FL + 0.75, FL + 2.55, 0x2c2320, 'i'); LN.sheet(k, 'lamp', a, a + 1.05, FL + 0.8, FL + 2.5, 0x4d7a35, 0.13)
        leaf_ = lambda x, y, r, t, col, o: k.face('lamp', [LN.P(x + r * math.cos(t), o, y + r * math.sin(t)), LN.P(x + 0.42 * r * math.cos(t + 1.57), o, y + 0.42 * r * math.sin(t + 1.57)), LN.P(x - r * math.cos(t), o, y - r * math.sin(t)), LN.P(x - 0.42 * r * math.cos(t + 1.57), o, y - 0.42 * r * math.sin(t + 1.57))], col, LN.N)
        for j in range(26): leaf_(a + 0.16 + 0.73 * rnd.random(), FL + 0.98 + 1.34 * rnd.random(), 0.09 + 0.06 * rnd.random(), rnd.random() * 6.28, rnd.choice((0x3d6a2b, 0x5a8a3c, 0x456f30)), 0.133 + 0.0004 * j)
        for j, (x, y) in enumerate(((0.3, 0.5), (0.75, 0.75), (0.35, 1.05), (0.78, 1.3), (0.4, 1.5))):
            for q in range(5):
                for g_ in ((0,) if q == 4 else (-1, 1)): leaf_(a + x + g_ * 0.05 * (1.2 - 0.15 * q), FL + 0.8 + y - 0.05 * q + 0.1, 0.075, -1.57 + g_ * 0.5, (0xb7d27a, 0xa5c566)[(q + (g_ > 0)) % 2], 0.147 + 0.001 * q)
    lx = lambda u: LN.at(u, EV); PY = FL + 1.75                                   # (the copper line: vessels with glass eyes, pipes between them)
    US = [16.3 + 0.95 * i for i in range(6)]
    for i, u in enumerate(US):
        x = lx(u); y = PY + (0.28, -0.25, 0.32, -0.1, 0.3, -0.2)[i]
        if i % 3 == 1:                                                             # (a still with its long neck)
            k.lathe('lit metal', *LN.p(x, 0.22), [(0.2, y - 0.36), (0.33, y - 0.28), (0.33, y), (0.1, y + 0.36), (0.07, y + 0.75), (0, y + 0.76)], COPPER, 12); wheel(LN, x, y - 0.12, 0.15, 0.5, 0.57, 0xd9a878)
        else: wheel(LN, x, y, 0.33, 0, 0.32, COPPER); ringed(LN, x, y, 0.2, 0.31, 0.335, 0xd59a68); disc_(LN, x, y, 0.2, 0.33, (0xe3c588, 0x8fae5a, 0xd9a441, 0xf0dcae)[i % 4], 'lamp', 14); [k.box('lit metal', *(sorted((LN.p(x + 0.26 * math.cos(t), 0.33)[0] - 0.015, LN.p(x + 0.26 * math.cos(t), 0.33)[0] + 0.015))), EV - 0.37, EV - 0.33, y + 0.26 * math.sin(t) - 0.015, y + 0.26 * math.sin(t) + 0.015, 0x7a4f30) for t in np.arange(0, 6.2, 0.785)]
        if i < 5: z = PY - 0.75 if i % 2 else PY + 0.95; m_ = x + (lx(US[i + 1]) - x) / 2; tube([LN.P(x, 0.12, y), LN.P(m_, 0.12, y), LN.P(m_, 0.12, z), LN.P(m_ + (0.16 if lx(US[1]) > lx(US[0]) else -0.16), 0.12, z), LN.P(m_ + (0.16 if lx(US[1]) > lx(US[0]) else -0.16), 0.12, PY), LN.P(lx(US[i + 1]), 0.12, PY)], 0.035, COPPER)
        letters(k, LN, x, FL + 3.0, ('Jahvatamine', 'Meskimine', 'Filtreerimine', 'Humalad', 'Käärimine', 'Laagerdumine')[i], 0.13, 0xf3efe6, 0.02, 'lit render', 0, ROMAN)
    for u in (13.6, 15.8, 18.2, 20.6):
        for v in (2.0, 6.0): spot(u, v, CL, 4.5)
    for u in (14.2, 20.4): k.box('lit concrete', u - 0.16, u + 0.16, I0, EV, CL - 0.3, CL, 0x9a938b, 't')
    # ---- the time tunnel: black, a frame of light every step, years along the wall, a bright picture where it ends
    T0_, T1_ = I0, 12.35; TV0, TV1, TY = 1.05, 5.45, 25.3; BLK = 0x232329
    tn = box(T0_, TV0, T1_, TV1); hall(box(0, D1['line'].p(D1['s'])[1] - 2, I0, D1['line'].p(D1['s'])[1] + 2), 'lit concrete', 0x4a4a50, None); hall(box(T1_, TV0, E0, TV1), 'lit concrete', 0x3a3a40, None)
    hall(tn, 'lit concrete', lambda i, j: (0x44444b, 0x404047)[(i + j) % 2], BLK, size=1.4, cy=TY)
    TS, TN, TE = F((T0_, TV0), (T1_, TV0), (0, 1)), F((T0_, TV1), (T1_, TV1), (0, -1)), F((T0_, TV0), (T0_, TV1), (1, 0)); room(TS, TY, 'lit render', BLK); room(TN, TY, 'lit render', BLK); room(TE, TY, 'lit render', BLK, [neck(TE, D1, COAL, 'lit render')])
    edge(k, LW, head((gW[0] + gW[1]) / 2, gW[1] - gW[0], FL - 0.05, gW[2], 0, None), -0.25, 0, 'lit render', COAL)
    for i in range(6):
        u = 1.6 + 2.0 * i; e = 0.035; L_ = 0xf4f7ff
        for v, g_ in ((TV0, 1), (TV1, -1)): k.box('lamp', u - e, u + e, v + (0 if g_ > 0 else -0.05), v + (0.05 if g_ > 0 else 0), FL + 0.02, TY, L_, 'tb'); H.lamps.append((u, v + g_ * 0.35, FL + 1.7, 1.5))
        k.box('lamp', u - e, u + e, TV0, TV1, TY - 0.04, TY, L_, 't'); k.box('lamp', u - e, u + e, TV0, TV1, FL + 0.004, FL + 0.012, 0xd9dee8, 'b')
    YEARS = ('10000 eKr', '3000 eKr', '476', '822', '1040', '1516', '1807', '1826', '1869', '1898', '1912')
    for l, g_ in ((TS, 0), (TN, 1)):
        for i, t in enumerate(YEARS):
            x = 0.9 + i * 1.02; y = FL + 1.25 + 0.5 * ((i * 7 + g_ * 3) % 3) / 2
            if g_: letters(k, l, x, y + 0.5, t, 0.16, 0xe0483f if i % 2 else 0xf0ece2, 0.02, 'lamp', 0, ROMAN, True); disc_(l, x, y + 0.18, 0.2, 0.02, (0xd9c49a, 0xc9b9a0, 0xe0a45a, 0xb9b4aa)[i % 4]); [l.sheet(k, 'lit render', x - 0.22, x + 0.22 - 0.08 * (j % 2), y - 0.16 - 0.08 * j, y - 0.12 - 0.08 * j, 0xbdb8ae, 0.02) for j in range(4)]
            elif i % 2 == 0: l.block(k, 'lit render', x - 0.42, x + 0.42, 0, 0.03, y, y + 0.55, 0xc99b5e, 'i'); l.sheet(k, 'lit render', x - 0.38, x + 0.38, y + 0.04, y + 0.51, BLK, 0.035); letters(k, l, x, y + 0.32, t, 0.12, 0xf3e6c8, 0.045, 'lamp', 0, ROMAN, True); [l.sheet(k, 'lit render', x - 0.28, x + 0.28, y + 0.1 + 0.07 * j, y + 0.13 + 0.07 * j, 0xa89f90, 0.04) for j in range(3)]

    # ---- the round room under the malt tower: rough brick, red bottles as high as the wall, the years on white plates, the old furnace
    c0 = lambda r, a: (TU + r * math.cos(math.radians(a)), TV + r * math.sin(math.radians(a))); NR = 40; DOMEY, DR = 26.0, 2.6
    rd = disk(TI, NR); JA, JB = c0(TI, 150.0 + 0.3), c0(TI, 202.0); hall(rd.union(box(E1, 1.9, 23.6, 6.7)).union(Polygon([(E1, 6.7), (23.6, 6.7), JA])), 'lit concrete', CONC, None, size=1.5, first=True)
    for a_, b_, n_ in (((E1, 6.7), JA, (1, -1)), ((E1, 1.9), JB, (-1, 1))): l = F(a_, b_, n_); face(k, 'lit brick', l, rect(0, l.L, FL, CL), 1.2, WALLB); shut(l)      # (the opening's sides, on to the round wall)
    gapsT = lambda a: abs((a - 176 + 180) % 360 - 180) < 26 or abs((a - 86 + 180) % 360 - 180) < 38
    for i in range(NR):
        a, b = 360 * i / NR, 360 * (i + 1) / NR; c = (a + b) / 2; p, q_ = c0(TI, a), c0(TI, b); l = F(p, q_, (TU - (p[0] + q_[0]) / 2, TV - (p[1] + q_[1]) / 2)); col = lambda u, v, y: mixed(0xb07a5e, 0x8f5c49, 0.5 + 0.4 * math.sin(y * 2.3 + c * 0.09) * math.sin(c * 0.21 + y))
        if gapsT(c): face(k, 'lit brick', l, rect(0, l.L, 25.6, DOMEY), 1.2, col); continue
        w = i % 5 == 2 and rect(l.L / 2 - 0.3, l.L / 2 + 0.3, 24.55, 25.45); sh_ = rect(0, l.L, FL, DOMEY); plate(k, l, sh_.difference(pane(k, l, l.L / 2, 0.6, 24.55, 25.45, 0, None, 0.4, 'lit brick', WALLB, 2, 0.45, 0xbfd3e6, 2.2, COAL)) if w else sh_, 'lit brick', dim(0xa1705a, 0.94 + 0.1 * math.sin(i * 1.9)), 1.3); both(p, q_, l.n, 26.9)
    dome(k, TU, TV, TI, DOMEY, DR, lambda i, j: dim(VAULTB, 0.95 + 0.08 * math.sin(i * 2.2 + j * 1.3)), NR, 6, 'lit brick', 0.7); k.lathe('lit metal', TU, TV, [(0.7, DOMEY + DR - 0.06), (0.72, DOMEY + DR + 0.5)], STEELR, 16, cap=False); disc = [(TU + 0.72 * math.cos(t), TV + 0.72 * math.sin(t), DOMEY + DR + 0.45) for t in np.arange(0, 6.28, 0.4)]; k.face('lamp', disc, 0xffd9a0, (0, 0, -1)); H.lamps.append((TU, TV, DOMEY + DR - 0.4, 7.0))
    for a_ in (48.0, 124.0): u, v = c0(TI - 0.12, a_); k.box('lit metal', u - 0.12, u + 0.12, v - 0.12, v + 0.12, FL, 25.7, STEELR, 'b'); post(u, v, 0.15, 0.15, 26.5)
    def arcl(a, w): p, q_ = c0(TI, a - math.degrees(w / 2 / TI)), c0(TI, a + math.degrees(w / 2 / TI)); return F(p, q_, (TU - (p[0] + q_[0]) / 2, TV - (p[1] + q_[1]) / 2))
    for a_, t in ((-118, '1807-1913'), (-84, '1913-1941'), (14, '1945-1990'), (38, '1991-')):       # (the bottles: red frames lit inside, the company's things on their shelves)
        l = arcl(a_, 1.5); x = l.L / 2; BOT = [(-0.62, 0), (0.62, 0), (0.62, 1.75), (0.5, 2.15), (0.2, 2.5), (0.17, 3.35), (-0.17, 3.35), (-0.2, 2.5), (-0.5, 2.15), (-0.62, 1.75)]; P_ = [(x + p, FL + 0.08 + z) for p, z in BOT]
        k.face('lit render', [l.P(p, 0.5, z) for p, z in P_], 0xb8322f, l.N)
        for (p, z), (q_, z1) in zip(P_, P_[1:] + P_[:1]): k.face('lit render', [l.P(p, 0.05, z), l.P(q_, 0.05, z1), l.P(q_, 0.5, z1), l.P(p, 0.5, z)], 0x8f2723, ((l.d[0] * (z1 - z), l.d[1] * (z1 - z), -(q_ - p))))
        l.sheet(k, 'lit render', x - 0.45, x + 0.45, FL + 0.35, FL + 1.8, 0x2a1d1b, 0.51)
        for j in range(4): goods(k, l, x - 0.42, x + 0.42, 0.52, FL + 0.38 + 0.36 * j, 0.28, 0.13, (0x5b3a26, 0x3f5a3c, 0xd9c49a, 0xc9973f, 0xe9e0cc)); l.sheet(k, 'lamp', x - 0.45, x + 0.45, FL + 0.345 + 0.36 * j, FL + 0.365 + 0.36 * j, 0xffcf9a, 0.515)
        for q_ in (x - 0.5, x + 0.46): l.sheet(k, 'lamp', q_, q_ + 0.04, FL + 0.3, FL + 1.82, 0xff6a4a, 0.515)
        letters(k, l, x, FL + 2.2, t, 0.13, 0xf6e7c8, 0.52, 'lit render', 0, ROMAN); post(*l.p(x, 0.25), 0.62, 0.3, FL + 3.2, l.d); H.lamps.append((*l.p(x, 1.1), FL + 1.5, 2.2))
    for i, (a_, y, t) in enumerate(((-142, 1.7, '1807'), (-134, 2.2, '1826'), (-101, 1.6, '1914'), (-64, 2.1, '1921'), (-55, 1.6, '1924'), (-46, 2.2, '1926'), (-37, 1.7, '1938'), (-28, 2.2, '1941'), (-19, 1.6, '1971'), (-10, 2.1, '1997'), (26, 2.6, '2004'))): l = arcl(a_, 0.8); disc_(l, l.L / 2, FL + y, 0.27, 0.05, 0xf3f0e8); letters(k, l, l.L / 2, FL + y - 0.06, t, 0.14, 0x2c2320 if i % 4 else 0xb8322f, 0.06, 'lit render', 0, ROMAN)
    l = arcl(-30, 2.4)
    for i in range(18): x = l.L * i / 18; l.block(k, 'lit render', x, x + 0.09, 0.06, 0.2, FL + 0.15, FL + 0.85, 0x8a2f28, 'i')
    FU, FV = c0(3.85, -40)                                                      # (the furnace: a ring of pale stone with its fire doors, a red glow in them)
    k.lathe('lit concrete', FU, FV, [(1.42, FL), (1.38, FL + 0.95), (1.5, FL + 1.0), (1.5, FL + 1.1), (1.05, FL + 1.12)], 0xcdbfae, 20, cap=False); k.lathe('lit concrete', FU, FV, [(1.05, FL + 1.12), (0.95, FL + 0.8), (0, FL + 0.78)], 0x8c5a48, 20, cap=False); post(FU, FV, 1.25, 1.25, FL + 1.5)
    for i in range(8): t = 2 * math.pi * i / 8; l = F((FU + 1.44 * math.cos(t) + 0.2 * math.sin(t), FV + 1.44 * math.sin(t) - 0.2 * math.cos(t)), (FU + 1.44 * math.cos(t) - 0.2 * math.sin(t), FV + 1.44 * math.sin(t) + 0.2 * math.cos(t)), (math.cos(t), math.sin(t))); l.sheet(k, 'lit render', 0, l.L, FL + 0.15, FL + 0.8, 0x2a1a18, 0.0); l.sheet(k, 'lamp', 0.08, l.L - 0.08, FL + 0.2, FL + 0.55, 0xe0523a, 0.01)
    for t in (0.6, 2.3, 4.0, 5.6): k.lathe('lamp', FU + 0.7 * math.cos(t), FV + 0.7 * math.sin(t), [(0.0, FL + 1.12), (0.12, FL + 1.18), (0.12, FL + 1.4), (0.0, FL + 1.5)], 0xe8503a, 8)
    for t in (-70, -5, 60, 150, 215): u, v = c0(4.6, t); H.lamps.append((u, v, 25.7, 4.5)); k.lathe('lit render', u, v, [(0.07, 25.75), (0.07, 26.0), (0, 26.05)], COAL, 8); k.lathe('lamp', u, v, [(0, 25.74), (0.06, 25.75)], 0xffe2b4, 8)

# ---- behind the tower: the oldest beer in its blue light, the fillers and the still
with zone('c'):
    k = kit('in'); BU0, BU1, BV0, BV1 = 22.3, 34.0, 9.4, 17.1; back = box(BU0, BV0, BU1, BV1).difference(disk(TI + 0.02)); hall(back, 'lit concrete', CONC, 0x5b4a44, size=1.5)
    OB = lambda i, j: 0; LBN, LBE, LBW = F((BU0, BV1), (BU1, BV1), (0, -1)), F((BU1, 9.4), (BU1, BV1), (-1, 0)), F((BU0, 9.4), (BU0, BV1), (1, 0)); BLUEW = lambda u, v, y: mixed(WALLB, 0x3f6fd0, max(0.0, min(0.85, (u - 27.6) / 4.0)))
    gB = (*xo(LBW, BU0, 10.2, 15.1), 25.6); face(k, 'lit brick', LBN, rect(0, LBN.L, FL, CL), 1.2, BLUEW); shut(LBN); face(k, 'lit brick', LBE, rect(0, LBE.L, FL, CL), 1.2, BLUEW); shut(LBE); room(LBW, CL, 'lit brick', WALLB, [gB])
    for a, b in ((BU0, 24.2), (32.2, BU1)): l = F((a, 9.4), (b, 9.4), (0, 1)); face(k, 'lit brick', l, rect(0, l.L, FL, CL), 1.2, BLUEW); shut(l)
    for i in range(NR):                                                         # (the tower's round wall from behind, over the wide opening)
        a, b = 360 * i / NR, 360 * (i + 1) / NR; c = (a + b) / 2; p, q_ = c0(TI + 0.25, a), c0(TI + 0.25, b)
        if min(p[1], q_[1]) < 9.0: continue
        l = F(p, q_, (p[0] + q_[0] - 2 * TU, p[1] + q_[1] - 2 * TV)); hole_ = gapsT(c); face(k, 'lit brick', l, rect(0, l.L, 25.6 if hole_ else FL, CL), 1.2, 0x95644e); None if hole_ else shut(l)
        if hole_: k.face('lit brick', [(*c0(TI, a), 25.6), (*c0(TI, b), 25.6), (*q_, 25.6), (*p, 25.6)], 0x8f4f37, (0, 0, -1))
    for u in (24.8, 28.2, 31.6): k.box('lit metal', u - 0.12, u + 0.12, 10.6, BV1, CL - 0.32, CL, STEELR, 't')
    SU_, SV_ = 32.3, 14.9; k.box('lit render', SU_ - 0.55, SU_ + 0.55, SV_ - 0.95, SV_ + 0.95, FL, FL + 1.0, 0x1f1f24, 'b'); k.box('lit render', SU_ - 0.62, SU_ + 0.62, SV_ - 1.05, SV_ + 1.05, FL + 1.0, FL + 1.07, 0x2a2a30); post(SU_, SV_, 0.65, 1.05, FL + 1.7)
    l = F((SU_ - 0.56, SV_ - 0.95), (SU_ - 0.56, SV_ + 0.95), (-1, 0)); letters(k, l, 0.95, FL + 0.66, 'A. Le Coq Imperial', 0.15, 0xf6f0e2, 0.01, 'lamp', 0, ROMAN, True); letters(k, l, 0.95, FL + 0.43, 'Extra Double Stout. 1869', 0.13, 0xf6f0e2, 0.01, 'lamp', 0, ROMAN, True)
    k.lathe('lit render', SU_, SV_, [(0.13, FL + 1.07), (0.14, FL + 1.4), (0.06, FL + 1.58), (0.05, FL + 1.78), (0.06, FL + 1.8), (0, FL + 1.81)], 0xb59a78, 12); k.lathe('lamp', SU_, SV_, [(0.24, FL + 1.075), (0, FL + 1.08)], 0xfff0d2, 12)
    x = LBE.at(BU1, 14.9); BB = [(-0.45, 0), (0.45, 0), (0.45, 1.25), (0.17, 1.65), (0.15, 2.4), (-0.15, 2.4), (-0.17, 1.65), (-0.45, 1.25)]; k.face('lit render', [LBE.P(x + p, 0.03, FL + 1.0 + z) for p, z in BB], 0x2b1f1c, LBE.N); LBE.sheet(k, 'lit render', x - 0.15, x + 0.15, FL + 2.75, FL + 3.4, 0xb8322f, 0.04); disc_(LBE, x, FL + 1.7, 0.33, 0.04, 0xe9dcc0); disc_(LBE, x, FL + 1.7, 0.24, 0.05, 0x2b1f1c); disc_(LBE, x, FL + 1.7, 0.13, 0.06, 0xe9dcc0)
    for u, w_ in ((29.4, 1.5), (31.4, 1.2)): x = LBN.at(u, BV1); LBN.block(k, 'lit render', x - w_ / 2, x + w_ / 2, 0, 0.08, FL + 1.2, FL + 2.5, 0x3a2f28, 'i'); [LBN.sheet(k, 'lamp', x - w_ / 2 + 0.08 + (i % 2) * (w_ / 2 - 0.04), x - w_ / 2 + 0.04 + (i % 2 + 1) * (w_ / 2 - 0.06), FL + 1.28 + (i // 2) * 0.6, FL + 1.82 + (i // 2) * 0.6, (0x5fa39b, 0x3f7f86, 0xc98a4a, 0x4f8f96)[i], 0.09) for i in range(4)]
    for u, v, p_ in ((33.2, 13.0, 0), (30.8, 16.4, 0)): k.lathe('lamp', u, v, [(0.09, FL + 0.03), (0.0, FL + 0.05)], 0x7fa8ff, 8)
    for u, v, y in ((26.0, 12.4, 26.0), (24.0, 14.8, 26.0), (29.0, 14.6, 26.0), (32.0, 12.2, 26.0)): spot(u, v, CL - 0.02, 4.5)
    x = LBN.at(24.2, BV1)                                                        # (the green filler: a barrel of iron with three shields, a clock on top)
    for a in (-0.7, 0.62): LBN.block(k, 'lit metal', x + a, x + a + 0.08, 0.2, 0.7, FL, FL + 1.75, GREEND, 'b')
    k.bar('lit metal', LBN.P(x - 0.75, 0.45, FL + 1.75), LBN.P(x + 0.75, 0.45, FL + 1.75), 0.38, 0.38, GREENM)
    for a in (-0.42, 0, 0.42): k.bar('lit metal', LBN.P(x + a, 0.6, FL + 0.7), LBN.P(x + a, 0.75, FL + 1.4), 0.26, 0.1, GREENM); k.lathe('lit metal', *LBN.p(x + a, 0.6), [(0.07, FL + 1.4), (0.07, FL + 1.58)], COPPER, 7, cap=False)
    disc_(LBN, x, FL + 2.15, 0.14, 0.45, 0xf0ece2); ringed(LBN, x, FL + 2.15, 0.13, 0.17, 0.46, 0xc99b5e); post(*LBN.p(x, 0.45), 0.8, 0.35, FL + 1.9, LBN.d)
    u, v = 26.7, 16.2; k.lathe('lit metal', u, v, [(0.55, FL + 0.35), (0.62, FL + 0.6), (0.62, FL + 1.55), (0.66, FL + 1.6), (0.5, FL + 1.85), (0.1, FL + 2.0), (0.1, FL + 2.3), (0, FL + 2.3)], 0xa8663c, 16); post(u, v, 0.55, 0.55, FL + 2); [k.box('lit render', u + a - 0.05, u + a + 0.05, v + b - 0.05, v + b + 0.05, FL, FL + 0.45, 0xcfd2d4, 'b') for a, b in ((-0.45, 0), (0.45, 0), (0, 0.45), (0, -0.45))]

    # ---- between the drums: green, riveted, two a side under flat vaults of brick
    DU0, DU1, DV0, DV1 = 10.5, 22.1, 8.0, 17.1; RDR = 1.12; hall(box(DU0, DV0, DU1, DV1).union(box(DU1, 10.2, BU0, 15.1)), 'lit concrete', CONC, None, size=1.5); vaults(DU0, DU1, DV0, DV1)
    LDS, LDN, LDE, LDW = F((DU0, DV0), (DU1, DV0), (0, 1)), F((DU0, DV1), (DU1, DV1), (0, -1)), F((DU1, DV0), (DU1, DV1), (-1, 0)), F((DU0, DV0), (DU0, DV1), (1, 0)); room(LDS, CL, 'lit brick', WALLB); room(LDN, CL, 'lit brick', WALLB, panes=[(LDN.at(u, DV1) - 0.4, LDN.at(u, DV1) + 0.4, 24.7, 25.6) for u in (13.4, 19.2)])
    AV0, AV1 = 10.45, 14.65; gD = (*xo(LDE, DU1, 10.2, 15.1), 25.6); room(LDE, CL, 'lit brick', WALLB, [gD]); edge(k, LDE, head((gD[0] + gD[1]) / 2, gD[1] - gD[0], FL - 0.05, gD[2], 0, None), -0.2, 0, 'lit brick', 0x95644e)
    PLT = lambda i, j: (0x6a5a50, 0x62534a)[(i + j) % 2]; tiles(k, 'lit metal', box(DU0 + 0.4, 11.5, DU1 - 0.4, 13.6), FL + 0.012, 0.8, PLT, 1)
    def drum_(u0, u1, v, y, r, hatch):
        """A malting drum: its shell in hoops, rows of rivets, a toothed ring at each end, an open hatch to the way."""
        n, m = 22, 5; g_ = 1 if v < 12.5 else -1
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c = (a + b) / 2; N_ = (0, math.cos(c), math.sin(c))
            for j in range(m): p, q = u0 + (u1 - u0) * j / m, u0 + (u1 - u0) * (j + 1) / m; k.face('lit render', [(p, v + r * math.cos(a), y + r * math.sin(a)), (q, v + r * math.cos(a), y + r * math.sin(a)), (q, v + r * math.cos(b), y + r * math.sin(b)), (p, v + r * math.cos(b), y + r * math.sin(b))], dim(GREENM, 0.96 + 0.06 * math.sin(j * 2.1 + i * 0.6)), N_)
            for p, w, e, c_ in [(u0 + 0.02, 0.1, 0.13, 0x3f4a44), (u1 - 0.12, 0.1, 0.13, 0x3f4a44)] + [(u0 + (u1 - u0) * j / m - 0.06, 0.12, 0.03, GREEND) for j in range(1, m)]:
                R = r + e; Q = lambda x, t, z: (x, v + z * math.cos(t), y + z * math.sin(t)); k.face('lit render', [Q(p, a, R), Q(p + w, a, R), Q(p + w, b, R), Q(p, b, R)], c_ if e < 0.1 or i % 2 else dim(c_, 1.5), N_); [k.face('lit render', [Q(x, a, r), Q(x, b, r), Q(x, b, R), Q(x, a, R)], dim(c_, 0.9), (z, 0, 0)) for x, z in ((p, -1), (p + w, 1))]
            for x, z in ((u0, -1), (u1, 1)): k.face('lit render', [(x, v, y), (x, v + r * math.cos(a), y + r * math.sin(a)), (x, v + r * math.cos(b), y + r * math.sin(b))], GREEND, (z, 0, 0))
        for j in range(1, m):                                                      # (rivets on the side one passes)
            for q in range(9):
                t = -0.9 + 1.9 * q / 8 if g_ > 0 else math.pi + 0.9 - 1.9 * q / 8
                for e in (-0.11, 0.11): x = u0 + (u1 - u0) * j / m + e; k.box('lit render', x - 0.018, x + 0.018, v + (r + 0.0) * math.cos(t) - 0.02, v + (r + 0.0) * math.cos(t) + 0.02 , y + r * math.sin(t) - 0.018, y + r * math.sin(t) + 0.018, 0x8fbf9f)
        t0, t1 = (-0.25, 0.5) if g_ > 0 else (math.pi + 0.25, math.pi - 0.5); p, q = u0 + (u1 - u0) * 0.46, u0 + (u1 - u0) * 0.76; o = lambda t, z: (v + (r + z) * math.cos(t), y + (r + z) * math.sin(t))
        k.face('lit render', [(p, *o(t0, 0.09)), (q, *o(t0, 0.09)), (q, *o(t1, 0.09)), (p, *o(t1, 0.09))], 0x1c2320, (0, g_, 0.1)); k.face('lamp' if hatch else 'lit render', [(p + 0.12, *o(t0 * 0.6 if g_ > 0 else math.pi + 0.15, 0.1)), (q - 0.12, *o(t0 * 0.6 if g_ > 0 else math.pi + 0.15, 0.1)), (q - 0.12, *o(t1 * 0.8 if g_ > 0 else math.pi - 0.4, 0.1)), (p + 0.12, *o(t1 * 0.8 if g_ > 0 else math.pi - 0.4, 0.1))], 0x7f95bd if hatch else 0x4a3a2a, (0, g_, 0.1))
        lid = [(p, *o(t0, 0.09)), (q, *o(t0, 0.09)), (q, o(t0, 0.32)[0], o(t0, 0)[1] - 0.5), (p, o(t0, 0.32)[0], o(t0, 0)[1] - 0.5)]; [k.face('lit render', lid, GREENM, (0, z * g_, 0.3 * z)) for z in (1, -1)]
        for x in (u0 + 0.7, u1 - 0.7): k.box('lit concrete', x - 0.25, x + 0.25, v - 0.8, v + 0.8, FL, y - r + 0.22, 0x6f665e, 'b')
        post((u0 + u1) / 2, v, (u1 - u0) / 2, r + 0.1, y + r)
    for u0, u1 in ((10.9, 16.0), (16.5, 21.6)):
        for v in (DV0 + 0.08 + RDR + 0.13, DV1 - 0.08 - RDR - 0.13): drum_(u0, u1, v, FL + RDR + 0.45, RDR, (u0 < 12) == (v < 12))
    k.bar('lit metal', (DU0, DV0 + 1.2, 25.55), (DU1, DV0 + 1.2, 25.55), 0.26, 0.26, 0xb9bcbf); k.bar('lit metal', (DU0, 14.4, 25.7), (DU1, 14.4, 25.7), 0.1, 0.1, MAROON)
    for u in (12.4, 15.4, 18.2, 21.0):
        for v in (11.0, 14.0): spot(u, v, 26.0, 5.0)

    # ---- the pub: the kinds of beer on the brick, the black bar under rows of kegs, a window to the drums, rings of bulbs
    U0, U1 = I0, 10.2; hall(box(U0, DV0, U1, DV1).union(box(U1, AV0, DU0, AV1)), 'lit concrete', CONC, None, size=1.5); hall(box(0, 10.55, U0, 14.55), 'lit concrete', 0x7d7770, None); vaults(U0, U1, DV0, DV1, 2.0)
    PS, PN, PE, PW = F((U0, DV0), (U1, DV0), (0, 1)), F((U0, DV1), (U1, DV1), (0, -1)), F((U0, DV0), (U0, DV1), (1, 0)), F((U1, DV0), (U1, DV1), (-1, 0)); room(PS, CL, 'lit brick', 0xab7a5c, size=1.4); room(PN, CL, 'lit brick', WALLB, size=1.4); room(PE, CL, 'lit brick', WALLB, [neck(PE, D2, 0x95644e)]); gP = (*xo(PW, U1, AV0, AV1), 25.4)
    WINS = [(*xo(PW, U1, 8.25, 10.1), FL + 1.0, 25.4), (*xo(PW, U1, 15.0, 16.85), FL + 1.0, 25.4)]
    for l, g_ in ((PW, 1), (LDW, 0)):
        go = lambda a: l.at(U1 if g_ else DU0, a); hs = [rect(*sorted((go(AV0), go(AV1))), FL - 1, 25.4)] + [rect(*sorted((go(a), go(b))), FL + 1.0, 25.4) for a, b in ((8.25, 10.1), (15.0, 16.85))]; plate(k, l, rect(0, l.L, FL, CL).difference(unary_union(hs)), 'lit brick', WALLB, 1.4); shut(l, gaps=[tuple(sorted((go(AV0), go(AV1))))])
    for a, b in ((8.25, 10.1), (15.0, 16.85), (AV0, AV1)): l = PW; p, q_ = xo(PW, U1, a, b); edge(k, l, [(p, FL + 1.0 if b - a < 3 else FL), (p, 25.4), (q_, 25.4), (q_, FL + 1.0 if b - a < 3 else FL)], -0.3, 0, 'lit brick', 0x95644e, foot=b - a < 3)
    for a, b, y, z in WINS:
        for i in range(6): x = a + (b - a) * i / 5; PW.block(k, 'lit metal', x - 0.025, x + 0.025, -0.18, -0.12, y, z, COAL, 'tb')
        for i in range(1, 5): h_ = y + (z - y) * i / 5; PW.block(k, 'lit metal', a, b, -0.18, -0.12, h_ - 0.02, h_ + 0.02, COAL, 'az')
    KINDS = (('ALE', 2.2, 2.0), ('STOUT', 5.0, 2.7), ('LAGER', 7.6, 1.9)); SUBS = ('IPA', 'Porter', 'Pils', 'Bock', 'Wit', 'Brown', 'Amber', 'Tripel', 'Märzen', 'Gose', 'Mild', 'Saison', 'Helles', 'Dunkel', 'Bitter', 'Sour', 'Rye', 'Oat')
    for i, (t, x, y) in enumerate(KINDS):
        for j in range(12):
            a_ = 2 * math.pi * j / 12 + 0.3 * i; r_ = 0.78 + 0.32 * (j % 2); p, q_ = x + r_ * 1.15 * math.cos(a_), FL + y + r_ * 0.85 * math.sin(a_)
            if not FL + 0.75 < q_ < CL - 0.75 or not 0.4 < p < PS.L - 0.4: continue
            PS.face if 0 else None; k.bar('lit render', PS.P(x, 0.02, FL + y), PS.P(p, 0.02, q_), 0.02, 0.02, COAL, 'az')
            if j % 2: PS.block(k, 'lit render', p - 0.24, p + 0.24, 0.02, 0.05, q_ - 0.09, q_ + 0.09, 0x1f1f23, 'i'); letters(k, PS, p, q_ - 0.045, SUBS[(i * 5 + j) % 18], 0.09, 0xf0ece2, 0.055, 'lit render', 0, BOLD)
            else: disc_(PS, p, q_, 0.21, 0.05, GOLDY); letters(k, PS, p, q_ - 0.04, SUBS[(i * 7 + j) % 18], 0.085, 0x2c2320, 0.06, 'lit render', 0, BOLD)
        disc_(PS, x, FL + y, 0.42, 0.06, 0xf3f0e8); disc_(PS, x, FL + y, 0.38, 0.07, 0x1f1f23); letters(k, PS, x, FL + y - 0.09, t, 0.19, 0xf6f0e2, 0.08, 'lit render', 0, ROMAN)
    bx = lambda u: PN.at(u, DV1); a, b = span(PN, 1.0, 8.2, DV1); PN.block(k, 'lit boards', a, b, 0, 0.1, FL, CL - 0.35, 0x2a2a2f, 'ib')
    counter(k, PN, a, b, 0x2a2a2f, 0x1c1c20, 1.75, 2.3, 1.08, 'lit boards'); post(*PN.p((a + b) / 2, 1.15), (b - a) / 2, 1.2, FL + 1.5, PN.d); PN.block(k, 'lamp', a + 0.1, b - 0.1, 2.31, 2.33, FL + 0.03, FL + 0.07, 0xffe6c0, 'i')
    c_ = (a + b) / 2
    for i in range(7):                                                          # (three rows of kegs, red pipes up from them)
        for j in range(3): wheel(PN, c_ - 1.45 + i * 0.48, FL + 2.55 + 0.46 * j, 0.215, 0.1, 0.5, 0xc9ccce, 'lit metal', 14); ringed(PN, c_ - 1.45 + i * 0.48, FL + 2.55 + 0.46 * j, 0.06, 0.1, 0.51, 0x5a5c60)
        x = c_ - 1.45 + i * 0.48; k.bar('lit render', PN.P(x, 0.22, FL + 1.95), PN.P(x, 0.22, CL - 0.3), 0.07, 0.07, 0xb8322f, 'az')
    for i in range(4): x = a + 0.4 + i * 0.95; PN.block(k, 'lit render', x, x + 0.88, 0.1, 0.55, FL + 1.0, FL + 1.95, 0x3a3b42, 'i'); [goods(k, PN, x + 0.05, x + 0.83, 0.56, FL + 1.05 + 0.42 * j, 0.32, 0.1, (0x5b3a26, 0xc9973f, 0x3f5a3c, 0xe9dcc0, 0xb8322f)) for j in range(2)]; PN.sheet(k, 'lamp', x + 0.04, x + 0.84, FL + 1.88, FL + 1.92, 0xffe6c0, 0.565)
    for i in range(6): x = b - 2.8 + i * 0.18; PN.block(k, 'lit metal', x, x + 0.04, 1.95, 2.0, FL + 1.14, FL + 1.55, 0xd5dade, 'b')
    for i in range(7):
        x = a + 0.6 + i * 1.0; u, v = PN.p(x, 2.62); k.lathe('lit wood', u, v, [(0.17, FL + 0.74), (0.17, FL + 0.79), (0, FL + 0.8)], 0xd9b27a, 10); [k.bar('lit metal', (u + 0.16 * p, v + 0.16 * q_, FL), (u + 0.1 * p, v + 0.1 * q_, FL + 0.74), 0.025, 0.025, COAL, 'az') for p, q_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    board(k, PN, c_, CL - 0.75, 'A. Le Coq', 0.3, 0x1c1c20, 0xf6e7c8, 0.12, 0.3, 0.06, 'lit render', SERIF) if 0 else None
    for u in (2.6, 5.0, 7.4): table(k, u, 9.15, (1, 0), 1.9, 0.75, 0xc79a6b); [bench(k, u, v, (1, 0), 1.9, 0xb98a5c) for v in (8.5, 9.8)]
    for x, y, t, c in ((14.75, 2.9, 'Terviseks!', 0xf3e6c8), (15.9, 2.3, 'Skål', 0xf6f0e2), (15.0, 1.7, 'Santé', 0xf0b8a0), (16.0, 1.15, 'Prost', 0xf6f0e2), (9.2, 2.9, 'Kippis', 0xf6f0e2), (9.3, 2.1, 'Cheers', 0xf0b8a0), (9.2, 1.35, 'Priekā', 0xf6f0e2)): x = PE.at(U0, x if x > 12 else x + 0.1); board(k, PE, x, FL + y, t, 0.22, 0x1f1f23, c, 0.03, 0.12, 0.05, 'lit render', SERIF)
    for u, v in ((3.0, 12.55), (7.2, 12.55)):                                    # (rings of bulbs)
        y = 25.45; R = 0.95; P_ = [(u + R * math.cos(t), v + R * math.sin(t), y) for t in np.linspace(0, 2 * math.pi, 25)]
        for p, q_ in zip(P_, P_[1:]): k.bar('lit metal', p, q_, 0.05, 0.05, COAL, 'az')
        for p in P_[:-1:2]: k.lathe('lamp', p[0], p[1], [(0, y - 0.16), (0.055, y - 0.1), (0, y - 0.03)], 0xffe0a8, 6, cap=False)
        for t in (0, 2.1, 4.2): k.bar('lit metal', (u + R * math.cos(t), v + R * math.sin(t), y), (u, v, 26.05), 0.015, 0.015, COAL, 'az')
        H.lamps.append((u, v, y - 0.35, 8.0))
    k.bar('lit metal', (U0, 10.2, 25.55), (U1, 10.2, 25.55), 0.24, 0.24, 0xb9bcbf)
    for u in (1.8, 5.0, 8.4): spot(u, 9.2, 26.0, 4.5); spot(u, 15.0, 26.0, 4.5)

IN_, SH_ = MALT.buffer(-0.3, join_style=2), SHOP
shine((T0_, TV0, T1_, TV1), TY, FL, 0.6, 5); shine((SU0, SV0, SU1, SV1), CS, FS, 0.3, 7); shine((U0, DV0, U1, DV1), CL, FL, 0.25, 8)
H.base = [(ring_(MALT), FL, CL), (ring_(SHOP), FS, CS)]; H.banked = True
H.hide = unary_union([MALT.buffer(0.7, join_style=2), box(-1.9, -0.7, 1, D + 0.7), SHOP.buffer(0.7, join_style=2), box(0.2, Q1, 0.3, 1)])
finish(ground=22.2, power=1.25, free=H.hide, zones={'a': (-11.5, -19, 24.5, 15), 'b': (18, 4, 24.5, 18), 'c': (17, 13, 24.5, 19)})
