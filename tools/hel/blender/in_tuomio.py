"""Inside Helsinki's Cathedral (C. L. Engel, 1852), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is
senate.py, whose south, west and north doors stand open at the same places.

What is known, from some twenty photographs of the inside: a Greek cross whose arms each end round under a half dome with a light at its top, a gallery on white columns
round each end; the crossing under the dome between four piers, each with a pair of flat pillars to both sides, wide arches in sunk squares with rosettes, a cream dome with
a medallion; blue-grey walls, boarded under the galleries, white double doors, brown closed pews, a polished limestone floor with a dark red runner to the altar; the gilt
altarpiece under its pediment, two gilt angels, the pulpit of golden marble on the pier to its left, the reformers in their niches, the great gilt chandelier. What is guessed:
the depth of the walls, the vaults' height to a metre, where the pews end (the crossing is left empty and an aisle is kept in every arm).
u: east, v: south, 0 0 under the dome's middle.
Run: /tmp/bv/bin/python tools/hel/blender/in_tuomio.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

CREAM, DOME, SKYB, WALLB, BOARD, FLOOR, GILT, PEW = 0xeae2d3, 0xd3c7b2, 0xc6ced4, 0xb2bfca, 0xc9cdce, 0xaca18b, 0xd0a044, 0xa06a38
HW, IN, BLK, FL = 11.6, 23.0, 16.6, 19.7                                                       # (an arm's half width, its door wall, the block's corner)
R, A1, R2, C = 7.6, 10.4, 8.9, 13.0                                                            # (the crossing's half width, how far the wide arches go, an arm's own half width, where it turns round)
out = [(HW, IN), (HW, BLK), (BLK, BLK), (BLK, HW), (IN, HW), (IN, -HW), (BLK, -HW), (BLK, -BLK), (HW, -BLK), (HW, -IN), (-HW, -IN), (-HW, -BLK), (-BLK, -BLK), (-BLK, -HW), (-IN, -HW), (-IN, HW), (-BLK, HW), (-BLK, BLK), (-HW, BLK), (-HW, IN)]
t = math.radians(-1.27); begin('tuomio', (377.2, 9852.2), (377.2 + math.cos(t), 9852.2 + math.sin(t)), out, FL, 46.0, FL + 5.4, 48.0, city='hel')
SPRING = FL + 10.6; k = kit('in'); parts.hold(0.3); H.bright = 0.5; H.ways = 144      # (its piers are strips a few dots wide in the light's picture: with fewer ways followed they came out smudged)
D = {n: door(q, at, 3.0, 2.6, FL + 5.4, g=FL) for n, q, at in ((0, 'the south portico', (0, IN)), (1, 'the west portico', (-IN, 0)), (2, 'the north portico', (0, -IN)))}
for d in D.values(): gate(d, leaf=0xe9e6df, thick=1.05, col=CREAM)

# ---------------------------------------------------------------- the floor: square slabs of limestone, worn and waxed
stone = lambda i, j: dim(FLOOR, 0.95 + 0.035 * ((i * 5 + j * 3) % 4))
cross = unary_union([box(-A1, -R, A1, R), box(-R, -A1, R, A1), *[box(min(a * A1, a * C) - (0 if a else R2), min(b * A1, b * C) - (0 if b else R2), max(a * A1, a * C) + (0 if a else R2), max(b * A1, b * C) + (0 if b else R2)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))],
                     *[Point(a * C, b * C).buffer(R2, 8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], *[box(-1.55 if a == 0 else min(a * 20, a * IN), -1.55 if b == 0 else min(b * 20, b * IN), 1.55 if a == 0 else max(a * 20, a * IN), 1.55 if b == 0 else max(b * 20, b * IN)) for a, b in ((0, 1), (-1, 0), (0, -1))]])
hall(cross, 'lit polished', col=stone, ceil=None, size=1.3, cy=46.0)
shine((-22, -22, 22, 22), FL + 18, k=0.55, blur=7)
k.box('lit render', R + 0.4, C + 0.2, -1.15, 1.15, FL, FL + 0.015, 0x6b1c2a, 'b')                                                         # (the runner to the altar)

# ---------------------------------------------------------------- the four arms: i 0 south, 1 west, 2 north, 3 east (the altar)
def pilaster(l, s, w=0.86):
    """A flat fluteless pillar with a leafy capital."""
    l.block(k, 'lit render', s - w / 2 - 0.09, s + w / 2 + 0.09, 0, 0.27, FL, FL + 0.5, CREAM, 'ib'); l.block(k, 'lit render', s - w / 2, s + w / 2, 0, 0.17, FL + 0.5, SPRING - 2.35, CREAM, 'itb'); y = SPRING - 2.35
    for j, (h, o) in enumerate(((0.0, 0.2), (0.32, 0.25), (0.64, 0.32))):          # (leaf by leaf, every other one further out, no slit between them: one narrower than a dot of the light's picture comes out black)
        n = 5
        for i in range(n): out = (i + j) % 2; l.block(k, 'lit render', s - w / 2 + w * i / n, s - w / 2 + w * (i + 1) / n, 0, o + 0.045 * out, y + h, y + h + 0.32, dim(CREAM, 1.02 if out else 0.93), 'i')
    l.block(k, 'lit render', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.42, SPRING - 1.39, SPRING - 1.25, CREAM, 'i')
def cornice(l, a=0.0, b=0.0, big=True):
    """What the arches stand on: three bands, each further out."""
    for y0, y1, o in ((1.25, 0.8, 0.22), (0.8, 0.45, 0.17), (0.45, 0.22, 0.36), (0.22, 0.0, 0.58)) if big else ((0.7, 0.4, 0.1), (0.4, 0.15, 0.22), (0.15, 0.0, 0.36)): l.block(k, 'lit render', -a, l.L + b, 0, o, SPRING - y0, SPRING - y1, CREAM if y0 != 0.8 else dim(CREAM, 0.93), 'i')
def T(i, s, o): c, n = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; return (s * c - o * n, s * n + o * c)
for i in range(4):
    W = lambda s, o: T(i, s, o); mid = W(0, C); ang = 90 + 90 * i; way = W(0, -1)
    for e in (-1, 1):
        # a pier's side under the wide arch: two flat pillars, a niche between them
        l = Line(W(e * R, R), W(e * R, A1), W(-e, 0)); L = l.L; n = arch(L / 2, 1.06, FL + 1.5, FL + 4.2); who = (i, e) in ((3, -1), (1, 1), (0, 1))
        face(k, 'lit render', l, sheet(0, L, FL, SPRING).difference(n) if who else sheet(0, L, FL, SPRING), 2.4, CREAM)
        if who: reveal(k, l, n, 0, 0.75, dim(CREAM, 0.95)); face(k, 'lit render', l, n, 2.0, dim(WALLB, 1.05), -0.75); band(k, l, n, 0.12, CREAM, open_foot=False); u, v = l.p(L / 2, -0.32); l.block(k, 'lit render', L / 2 - 0.36, L / 2 + 0.36, -0.72, 0.02, FL + 1.5, FL + 1.72, CREAM, 'ib'); saint(k, u, v, FL + 1.72, 2.6, l.n)
        for s in (0.48, L - 0.48): pilaster(l, s, 0.8)
        l.block(k, 'lit render', -0.12 if e > 0 else 0.0, 0.09, 0, 0.12, FL, SPRING - 1.25, dim(CREAM, 0.97), 'itb')                                        # (the pier's own edge between its two pillars: no deep slit there)
        cornice(l, 0.0, 0.0); both(l.a, l.b, l.n, SPRING)
        # the step out to the arm's own width, its straight wall
        q = Line(W(e * R, A1), W(e * R2, A1), W(0, 1)); face(k, 'lit render', q, sheet(0, q.L, FL, SPRING), 2.4, CREAM); both(q.a, q.b, q.n, SPRING)
        l = Line(W(e * R2, A1), W(e * R2, C), W(-e, 0)); face(k, 'lit boards', l, sheet(0, l.L, FL, FL + 5.5), 2.4, BOARD, up=True); face(k, 'lit render', l, sheet(0, l.L, FL + 5.5, SPRING), 2.4, WALLB); cornice(l, big=False); both(l.a, l.b, l.n, SPRING); sconce(k, l, l.L / 2, FL + 2.6, 0.03)
    v = Line(W(0, R), W(0, C), W(1, 0)); coffers(k, v, (A1 - R) / 2 - 0.03, A1 - R + 0.06, R, SPRING, R, CREAM, 17, 0.2, ends=False)      # (out to the front of the band round it, or a slit of sky stands between them)
    q = Line(W(-R2, A1), W(R2, A1), W(0, 1)); face(k, 'lit render', q, lune(0, 2 * R2, SPRING, R2, 28).difference(lune(R2 - R + 0.2, R2 + R - 0.2, SPRING, R - 0.2, 17)), 2.4, CREAM)
    q = Line(W(-R, R), W(R, R), W(0, -1)); g = lune(0.2, 2 * R - 0.2, SPRING, R - 0.2, 17); face(k, 'lit render', q, g.buffer(0.42, join_style=2).difference(g).intersection(sheet(-1, 2 * R + 1, SPRING, 99)), 3.0, CREAM, 0.06)
    # the round end: blue-grey over the gallery, boards and doors under it, a light at the top of its half dome
    G = math.degrees(math.asin(1.6 / R2)); round_ = lambda r: [*bow(*mid, r, ang - 90, ang - G, 6), *bow(*mid, r, ang - G, ang + G, 1), *bow(*mid, r, ang + G, ang + 90, 6)]          # (its middle piece as wide as the door)
    P = round_(R2)
    for j, l in enumerate(P):
        open_ = j == 6 and i != 3; G0 = FL + 5.5; low = arch(l.L / 2, 1.25, FL + 1.3, FL + 4.2, 0.01, 2) if j in (1, 4, 8, 11) else None; w = arch(l.L / 2, 1.3, FL + 7.3, FL + 9.1, 0.01, 2) if j in (1, 4, 8, 11) else None
        if not open_: s = sheet(0, l.L, FL, G0); face(k, 'lit boards', l, s.difference(low) if low else s, 2.4, BOARD if i != 3 else WALLB, up=True)
        s = sheet(0, l.L, G0, SPRING); face(k, 'lit render', l, s.difference(w) if w else s, 2.4, WALLB)
        for q, g in ((low, 0.5), (w, 0.9)):
            if q: window(k, l, q, 0.45, CREAM, bars=(3, 4), glow=g)
        if j in (2, 5, 7, 10): sconce(k, l, l.L / 2, FL + 2.6, 0.03)
        cornice(l, 0.03, 0.03, False)
        if not open_: both(l.a, l.b, l.n, SPRING)
        elif i != 3: l.block(k, 'lit render', -0.1, 0.12, 0, 0.12, FL, FL + 5.5, 0xf2f0ea, 'i'); l.block(k, 'lit render', l.L - 0.12, l.L + 0.1, 0, 0.12, FL, FL + 5.5, 0xf2f0ea, 'i')
    conch(k, *mid, R2, SPRING, R2, lambda a, b: SKYB, ang - 90, ang + 90, 13, 7)
    r0, y0 = R2 * math.cos(math.radians(74)), SPRING + R2 * math.sin(math.radians(74)); arc = [math.radians(ang - 90 + 180 * q / 10) for q in range(11)]
    for a, b in zip(arc, arc[1:]):                                        # (the light: half a round, its glass, its rim)
        p, q = ((mid[0] + r0 * 0.94 * math.cos(z), mid[1] + r0 * 0.94 * math.sin(z)) for z in (a, b)); k.face('lamp', [(*mid, y0 + 0.16), (*p, y0 - 0.02), (*q, y0 - 0.02)], mixed(DUSK, DUSK2, 0.4), (0, 0, -1), True)
        p, q = ((mid[0] + r0 * math.cos(z), mid[1] + r0 * math.sin(z)) for z in (a, b)); k.bar('lit render', (*p, y0 - 0.03), (*q, y0 - 0.03), 0.22, 0.16, CREAM, 'az')
    H.lamps.append((*W(0, C + 1.4), y0 - 0.7, 2.6)); [H.lamps.append((*W(s, C + 4.6), SPRING + 0.6, 1.9)) for s in (-6.2, 6.2)]
    a, b = W(0, A1), W(0, C); barrel(k, a, b, R2, SPRING, R2, SKYB, n=14, step=2.6)
    # the gallery on its columns, with the way to the door between the middle two
    G0, G1, r = FL + 5.55, FL + 6.05, R2 - 1.75
    for j, l in enumerate(round_(r)):
        if i == 3 and j == 6: continue
        l.block(k, 'lit render', -0.02, l.L + 0.02, -0.3, 0, G0 - 0.2, G1, 0xf1efe9, 'iaz'); l.block(k, 'lit render', -0.02, l.L + 0.02, 0, 0.09, G1 - 0.14, G1, 0xf1efe9, 'iaz'); l.block(k, 'lit render', 0, l.L, -0.2, -0.08, G1, G1 + 0.9, dim(WALLB, 1.08), 'azb'); l.block(k, 'lit render', -0.02, l.L + 0.02, -0.28, 0.03, G1 + 0.9, G1 + 1.0, 0xf1efe9, 'az')
        o = P[j]; Q = [(*l.a, G0), (*l.b, G0), (*o.b, G0), (*o.a, G0)]; k.face('lit render', Q, 0xe9e8e4, (0, 0, -1)); k.face('lit wood', [(p[0], p[1], G1) for p in Q], 0x9a7850, (0, 0, 1))
    for g in (-80, -58, -36, -17, 17, 36, 58, 80): q = math.radians(ang + g); pillar(k, mid[0] + (r - 0.16) * math.cos(q), mid[1] + (r - 0.16) * math.sin(q), 0.29, FL, G0 - 0.12, 0xf3f1ec, cap=0xf3f1ec, n=12, foot=0.3)
    if i == 3: continue
    # the closed pews to both sides of the aisle
    for e in (-1, 1): p, q = W(e * 2.1, R + 1.3), W(e * 6.7, C + 1.6); boxpews(k, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), way, 0.96, PEW)
    lustre(k, *W(0, 14.0), FL + 6.6, 0.8, SPRING + R2 - 0.3, 9, GILT, 0.8, 1)
    if i == 1: l = Line(W(4, C + 6.6), W(-4, C + 6.6), W(0, -1)); organ(k, l, 4.0, 6.4, G1 + 0.1, 6.6, -0.6, 0.8, 0xe9e3d5, 0xd3d3cf, 5)

# ---------------------------------------------------------------- the crossing: pendentives, the dome with its rings and its medallion
TOP = SPRING + R
for a in (-1, 1):
    for b in (-1, 1): post(a * (R + 1.4), b * (R + 1.4), 1.36, 1.36, SPRING)
pendentives(k, 0, 0, R, R, SPRING, TOP, CREAM); drum(k, 0, 0, R, TOP, TOP + 0.7, lambda u, v, y: CREAM, n=28); dome(k, 0, 0, R - 0.25, TOP + 0.7, 5.6, DOME, n=28, m=7, eye=0.95)
for l in bow(0, 0, R - 0.02, 0, 360, 28):
    for y0, y1, o in ((-0.12, 0.1, 0.2), (0.1, 0.42, 0.1), (0.42, 0.72, 0.42)): l.block(k, 'lit render', -0.04, l.L + 0.04, 0, o, TOP + y0, TOP + y1, dim(CREAM, 1.02 if y0 != 0.1 else 0.85), 'iaz')
    for s in (0.42, 1.27): l.block(k, 'lit render', s - 0.13, s + 0.13, 0.1, 0.2, TOP + 0.16, TOP + 0.37, CREAM, 'i')      # (the row of blocks under it)
for r, y in ((1.5, 5.98), (1.05, 6.2)):
    for l in bow(0, 0, r, 0, 360, 16): l.block(k, 'lit render', -0.03, l.L + 0.03, -0.1, 0.06, TOP + y, TOP + y + 0.14, dim(CREAM, 0.9), 'iaz')
drum(k, 0, 0, 0.95, TOP + 6.24, TOP + 6.7, 0x8d8069, n=12); dome(k, 0, 0, 0.95, TOP + 6.7, 0.25, 0x9d8f76, n=12, m=2)
lustre(k, 0, 0, FL + 7.4, 1.75, TOP + 6.8, 18, GILT, 1.6, 3, 0.75, 2.4, 0.3); [H.lamps.append((a * 5.6, b * 5.6, SPRING + 1.2, 1.7)) for a in (-1, 1) for b in (-1, 1)]

# ---------------------------------------------------------------- the altar in the east, its rail, the pulpit on the pier to its left
dais(k, Polygon([(C - 0.2, -5.4), (C - 0.2, 5.4), (C + 4.4, 5.4), (C + 6.0, 2.6), (C + 6.0, -2.6), (C + 4.4, -5.4)]), FL, FL + 0.5, 0xb7ab94, 'lit polished', stairs=3)
l = Line((C + 5.7, -3.0), (C + 5.7, 3.0), (-1, 0)); y = FL + 0.5; altar(k, l, 3.0, 3.0, y, 1.7, front=0xe9e2d2); WG = 0xe7dcc0
l.block(k, 'lit render', 0.35, 5.65, 0, 0.62, y, y + 1.7, WG, 'ib'); l.block(k, 'lit metal', 0.3, 5.7, 0, 0.7, y + 1.62, y + 1.76, GILT, 'i')
l.block(k, 'lit render', 0.5, 5.5, 0, 0.36, y + 1.76, y + 7.6, 0xd8b566, 'ib'); PIC = arch(3.0, 2.7, y + 2.1, y + 5.5); picture(k, Line(l.p(0, 0.38), l.p(l.L, 0.38), l.n), PIC, 0, (0x231d1f, 0x5d3a2a, 0x8f6a48, 0x44506a, 0x2b2d38), 0.24, GILT)
for s in (0.95, 5.05): l.block(k, 'lit render', s - 0.34, s + 0.34, 0.36, 0.56, y + 1.76, y + 7.0, WG, 'ib'); l.block(k, 'lit metal', s - 0.2, s + 0.2, 0.56, 0.6, y + 2.1, y + 6.1, GILT, 'i'); l.block(k, 'lit metal', s - 0.42, s + 0.42, 0.36, 0.68, y + 6.4, y + 7.0, GILT, 'i')
for i in range(5): s = 1.8 + 0.6 * i; k.lathe('lit metal', *l.p(s, 0.4), [(0.0, y + 7.02), (0.16, y + 7.1), (0.16, y + 7.3), (0.0, y + 7.4)], GILT, 8, cap=False)
l.block(k, 'lit render', 0.3, 5.7, 0, 0.72, y + 7.0, y + 7.2, WG, 'i'); l.block(k, 'lit metal', 0.4, 5.6, 0, 0.66, y + 7.45, y + 7.7, GILT, 'i'); l.block(k, 'lit render', 0.2, 5.8, 0, 0.8, y + 7.7, y + 7.9, WG, 'i')
k.face('lit metal', [l.P(0.3, 0.66, y + 7.9), l.P(5.7, 0.66, y + 7.9), l.P(3.0, 0.66, y + 9.1)], dim(GILT, 0.9), l.N)
for s, e in ((0.2, -1), (5.8, 1)): k.bar('lit render', l.P(s, 0.55, y + 7.95), l.P(3.0, 0.55, y + 9.2), 0.7, 0.2, WG, 'az')
for s, e in ((-0.55, 1), (6.55, -1)): u, v = l.p(s, 1.0); k.lathe('lit render', u, v, [(0.62, y), (0.62, y + 0.1), (0.5, y + 0.2), (0.5, y + 1.0), (0.6, y + 1.1), (0.0, y + 1.1)], WG, 8); saint(k, u, v, y + 1.1, 1.7, (-0.7, 0.7 * e), 0xd6a94e, 'lit metal', False, True)
H.lamps += [(C + 2.6, 0, FL + 5.6, 5.0), (C + 1.2, -4.0, FL + 4.4, 2.0), (C + 1.2, 4.0, FL + 4.4, 2.0)]
rail(k, (C - 0.6, -5.0), (C - 0.6, -1.0), col=0xe9e4d9, part='lit render', w=0.13); rail(k, (C - 0.6, 1.0), (C - 0.6, 5.0), col=0xe9e4d9, part='lit render', w=0.13); k.box('lit wood', C - 0.75, C - 0.45, -5.0, 5.0, FL + 0.95, FL + 1.0, 0x7c1f2c, ''); post(C - 0.6, 0, 0.15, 1.0, FL + 1.2)
u, v, GM = R - 0.55, -R - 0.55, 0xb68a3e
k.lathe('lit marble', u, v, [(0.55, FL), (0.55, FL + 0.3), (0.42, FL + 0.5), (0.42, FL + 1.3), (1.05, FL + 1.9), (1.05, FL + 3.5), (1.05, FL + 3.55)], GM, 14); [k.lathe('lit metal', u, v, [(1.05, FL + a), (1.17, FL + a + 0.06), (1.17, FL + a + 0.2), (1.05, FL + a + 0.26)], GILT, 14, cap=False) for a in (1.82, 2.2, 3.4)]
k.lathe('lit metal', u, v, [(1.35, FL + 5.9), (1.5, FL + 6.05), (1.5, FL + 6.5), (1.15, FL + 6.7), (0.8, FL + 7.0), (0.42, FL + 7.15), (0.3, FL + 7.8), (0.55, FL + 8.2), (0.0, FL + 8.45)], GILT, 16); k.lathe('lamp', u, v, [(0.0, FL + 5.96), (1.0, FL + 5.96)], 0xffe6b4, 12, cap=False); k.lathe('lit metal', u, v, [(0.0, FL + 5.9), (1.36, FL + 5.9)], GILT, 14, cap=False)
for i in range(16): a = 2 * math.pi * i / 16; k.box('lit metal', u + 1.45 * math.cos(a) - 0.07, u + 1.45 * math.cos(a) + 0.07, v + 1.45 * math.sin(a) - 0.07, v + 1.45 * math.sin(a) + 0.07, FL + 5.72, FL + 5.92, dim(GILT, 1.1), 't')
H.lamps.append((u, v, FL + 5.5, 1.6)); post(u, v, 1.0, 1.0, FL + 4)
end(power=1.35, zones=None, free=[])
