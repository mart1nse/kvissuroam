"""Kvartal (Riia 2), the block of shops, a spa and offices between Riia, Turu, Soola and Aleksandri, open to drive through (halls.py). The hill
comes down across it: from Aleksandri and the corner by Riia one drives into its upper floor, from Turu, from under the long canopy on Riia and by the
loading gate on Soola into the lower one, 3.15 m further down; a wide ramp joins them.
Its streets lie as on the architects' published plans of both floors (27 Dec 2026): slanted ones from both corners of Turu and from the corner of Riia to the
atrium in the middle, a narrow one from under the canopy (3.6 m there, 6.8 here); their look (pale stone, folded white ceilings with light in the folds,
ribbed columns with arms of white balls, glass balustrades with plants) is the architects' photographs'. Made up: the ramp where the escalators are, the
way in from the loading gate through an empty shop, the floors standing beside each other instead of one above the other, which shop is where.
Its heights are read from the Land Board's laser flight of 2024, its bays of brick, pale stone, brown timber and black plaster from street
photographs and the slanted air photos; none of them is in the repository. The names over its doors are the ones that hang there.
u: along Soola from Aleksandri to Turu; v: out over Soola, so the house lies at -v.
Run: /tmp/bv/bin/python tools/tartu/blender/kvartal.py"""
from real import *

BRICK, SALMON, TIMBER, BROWN, PLASTER, INK, SHADE = 0xc98058, 0xdca083, 0x71655f, 0x5a5250, 0xe2ded5, 0x41434d, 0x34363e
FL, FU, CL, CU, TOP, HIGH, LOW = 1.4, 4.55, 5.9, 8.9, 21.4, 28.8, 14.4
OUT = [(8.3, -100.6), (38.8, -100.6), (38.8, -87.2), (99.2, -87.2), (99.2, 0), (0, 0), (0.1, -33.6), (2.5, -33.6), (2.5, -57.7), (0.4, -57.7), (0.4, -82.2), (8.3, -82.2)]
begin('kvartal', (1812.1, 3252.7), (1883.4, 3183.8), OUT, FL, CL, FL + 3.3, TOP); H.level = 'rooms'
turu, soola, riia, burger, corner, side = (front(*p) for p in ((99.2, -40), (50, 0), (70, -87.2), (25, -100.6), (8.3, -92), (38.8, -94)))
alek, step, north, notch = (front(*p) for p in ((0, -15), (2.5, -45), (0.4, -70), (4.4, -82.2)))
s, k = kit('shell'), kit('in')
def span(l, *us): return sorted(l.at(*((u, l.a[1]) if abs(l.d[0]) > 0.5 else (l.a[0], u))) for u in us)

# ---------------------------------------------------------------- the ways in
D1 = door('Turu, by Riia', (99.2, -75), 6.8, 4.2); D2 = door('Turu, by Soola', (99.2, -13.5), 6.8, 4.2); D3 = door('Riia, under the canopy', (67, -87.2), 6.8, 3.0)
with level(2.45, CL, 5.7): D6 = door('Soola, the loading gate', (53.2, 0), 6.6, 3.0, col=0xd9b04a)
with level(FU, CU, FU + 3.4): D4 = door('the corner of Riia', (4.4, -82.2), 6.6, 3.0); D5 = door('Aleksandri', (0.4, -69.4), 6.8, 3.0)

# ---------------------------------------------------------------- the lower floor: from both corners of Turu to the atrium
STONE_ = mixtone(0xcfd4da, 0xc6ccd4, 0xd6d8da, 0xcbd2d6); R0, R1, V0, V1 = 35.2, 42.6, -50.6, -32.6          # (the ramp: from V0 down to V1)
MID = Polygon([(R1, -66.5), (50.2, -66.5), (50.2, -23.4), (R0, -23.4), (R0, V0), (R1, V0)]); PASS_ = box(63.6, -87.2, 70.4, -66.5); GATE = box(49.8, -9.5, 57, -23.4)
NE = Polygon([(50.2, -66.5), (76.8, -66.5), (88.5, -78.4), (99.2, -78.4), (99.2, -71.6), (91.4, -71.6), (81, -58.8), (55, -58.8), (50.2, -53.5)]); SE = Polygon([(50.2, -32.6), (64.9, -32.6), (93, -16.9), (99.2, -16.9), (99.2, -10.1), (87, -10.1), (57, -23.4), (50.2, -23.4)])
LOWER = [(R1, -87.2), (99.2, -87.2), (99.2, 0), (12, 0), (12, -33.2), (R0, -33.2), (R0, V0), (R1, V0)]; H.base = [(LOWER, FL, CL)]
up = slope((R0, V0, FU), (R1, V0, FU), (R0, V1, FL)); RAMP = box(R0, V0, R1, V1); hall(RAMP, 'lit slabs', STONE_, None, 1.4, plane=up, first=True)
gate = slope((50, -3, 2.45), (57, -3, 2.45), (50, -9.5, FL)); hall(box(49.8, -9.5, 57, -3), 'lit concrete', 0xb9b3aa, size=1.6, plane=gate, first=True); hall(box(49.8, -3, 57, 0), 'lit concrete', 0xb9b3aa, size=1.6, plane=flat(2.45), first=True)
hall(MID.difference(RAMP), 'lit flags', STONE_, CHALK, 1.4, way=turned((0.7071, 0.7071))); hall(PASS_, 'lit flags', STONE_, CHALK, 1.4); hall(GATE, 'lit concrete', 0xb9b3aa, size=1.6)
for q, w in ((NE, (0.7071, 0.7071)), (SE, (0.88, 0.475))): hall(q, 'lit flags', STONE_, None, 1.4, way=turned(w))
looks(ZARA='glass', KVARTALI='wood', VAPIANO='wood', coop='black', MANGO='black', APOTHEKA='white', WEEKEND='black', KROOKS='wood'); FRONT['H&M'] = 0xb8323a
Shop([(R0, -23.4), (R0, -32.6), (13, -32.6), (13, -6)], 'grocery', 'coop', 0x3f74a8, looks=('shop', 'wall', 'wall', 'wall'), size=0.85)
Shop([(42.8, -66.5), (50.4, -66.5), (50.4, -78), (42.8, -78)], 'phones', 'ELISA', 0x4f5f9a)
Shop([(50.4, -66.5), (57, -66.5), (57, -80), (50.4, -80)], 'beauty', 'DOUGLAS', INKY)
Shop([(57, -66.5), (63.6, -66.5), (63.6, -87.1), (57, -87.1)], 'beauty', 'SALON', 0xb0728c, looks=('shop', 'plain', '', 'wall'))
Shop([(70.4, -66.5), (76.8, -66.5), (76.8, -87.1), (70.4, -87.1)], 'phones', 'EUROONICS', 0x4f6f9a, looks=('shop', 'wall', '', 'plain'))
Shop([(76.8, -66.5), (88.5, -78.4), (88.5, -87.1), (76.8, -87.1)], 'cafe', 'VAPIANO', 0xb98a5c, looks=('shop', 'wall', '', 'wall'), size=0.6, air=1.2)
Shop([(88.5, -78.4), (99.1, -78.4), (99.1, -87.1), (88.5, -87.1)], 'cafe', 'KROOKS', 0xb98a5c, looks=('shop', '', '', 'wall'), air=1.2)
Shop([(50.2, -53.5), (55, -58.8), (55, -46), (50.2, -46)], 'clothes', 'MANGO', INKY, looks=('shop', 'wall', 'wall', 'shop'))
Shop([(50.2, -46), (50.2, -32.6), (64.9, -32.6), (64.9, -46)], 'clothes', 'ZARA', 0x3c3e42, looks=('shop', 'shop', 'wall', 'wall'), size=0.6)
Shop([(55, -58.8), (81, -58.8), (81, -46), (55, -46)], 'clothes', 'H&M', 0xb8323a, looks=('shop', 'wall', 'wall', 'wall'), size=0.85, air=1.3)
Shop([(81, -58.8), (91.4, -71.6), (91.4, -46), (81, -46)], 'home', 'KODU', 0x8a6f5a, looks=('shop', 'wall', 'wall', 'wall'))
Shop([(91.4, -71.6), (99.1, -71.6), (99.1, -46), (91.4, -46)], 'pharmacy', 'BENU', 0x5a9a5f, looks=('shop', '', 'wall', 'wall'))
Shop([(64.9, -32.6), (93, -16.9), (93, -46), (64.9, -46)], 'sport', 'WEEKEND', INKY, looks=('shop', 'wall', 'wall', 'wall'), size=0.6, air=1.3)
Shop([(93, -16.9), (99.1, -16.9), (99.1, -46), (93, -46)], 'books', 'RAAMATUD', 0x8d3f4e, looks=('shop', '', 'wall', 'wall'))
Shop([(57, -23.4), (72, -16.75), (72, -3), (57, -3)], 'sport', 'SPORTLAND', INKY, looks=('shop', 'wall', 'wall', 'plain'))
Shop([(72, -16.75), (87, -10.1), (87, -3), (72, -3)], 'home', 'JYSK', 0x44608f)
Shop([(87, -10.1), (99.1, -10.1), (99.1, -3), (87, -3)], 'cafe', 'PAGAR', 0xb98f6a, looks=('shop', '', 'wall', 'wall'))
Shop([(R0, -23.4), (49.8, -23.4), (49.8, -10), (R0, -10)], 'pharmacy', 'APOTHEKA', 0xc0484c, looks=('shop', 'plain', 'wall', 'wall'))
for a, c, n, look in (((R1, -66.5), (R1, -57.2), (1, 0), 'plain'), ((49.8, -10), (49.8, 0), (1, 0), 'plain'), ((57, -3), (57, 0), (-1, 0), 'plain')): plainwall(k, Line(a, c, n), look)
l = Line((49.8, -9.5), (57, -9.5), (0, -1)); board(k, l, l.L / 2, 4.95, 'KAUBA LAADIMISALA', 0.42, 0xd9b04a, 0x33343a, 0.0, 0.3, 0.12, 'lit paint', lit=False)
for x in (49.92, 56.88): k.box('lit paint', x - 0.1, x + 0.1, -9.6, -0.3, FL, 3.35, 0xd9b04a, 'b')
for v in (-5, -12, -16, -20): strip(k, (51.2, v), (55.4, v), CL - 0.02, 0.14, 1.4)
for v in (-84, -80, -76, -72): strip(k, (65, v), (69, v), CL - 0.02, 0.1, 1.5)

# the atrium: galleries on two sides, the ramp on the third, the upper street's end on the fourth
HOLE = Polygon([(R1, -57.1), (49, -57.1), (49, -30.8), (R0, -30.8), (R0, V0), (R1, V0)]); NAMES = [(n, c, i) for n, c, i in (('RESERVED', INKY, 0xfff6e6), ('MOHITO', CHALK, INKY), ('SINSAY', 0xd6a3a8, 0xfff6e6), ('RADEMAR', INKY, 0xfff6e6), ('MYFITNESS', 0x3c3e42, 0xfff6e6), ('AQVA SPA', CHALK, INKY), ('JUHU', 0xd88a4a, 0xfff6e6), ('JOIK', 0x9aa88a, 0xfff6e6))]
atrium(HOLE, (6.4, 10.2), 13.9, deep=3.6, rails='glass', drop=0.7, edge=CHALK, fronts=NAMES, floorcol=0xcfd4da, handrail=0x9a9da0, roof='sky', over=unary_union([box(R1, -60.7, 52.6, -27.2), box(R0, -30.8, 52.6, -27.2)]), power=4.2, green=True,
       shut=lambda u, v: FL if u < R0 + 0.1 else CU if v < V0 + 0.1 and u < R1 + 0.1 else None)
for l, y in ((Line((R1, -57.2), (R1, V0), (1, 0)), lambda s: FU), (Line((R1, V0), (R1, V1), (1, 0)), lambda s: up(R1, V0 + s))):      # (the upper street's end and the ramp's open side)
    n = max(2, round(l.L / 1.5))
    for i in range(n):
        a, c = l.L * i / n, l.L * (i + 1) / n; k.face('lit render', [l.P(a, 0.12, FL), l.P(c, 0.12, FL), l.P(c, 0.12, y(c) + 0.1), l.P(a, 0.12, y(a) + 0.1)], CHALK, l.N); k.face('lit render', [l.P(a, -0.04, y(a) + 0.1), l.P(c, -0.04, y(c) + 0.1), l.P(c, 0.12, y(c) + 0.1), l.P(a, 0.12, y(a) + 0.1)], CHALK, (0, 0, 1))
        k.face('lit render', [l.P(a, -0.04, y(a) - 0.05), l.P(c, -0.04, y(c) - 0.05), l.P(c, -0.04, y(c) + 0.1), l.P(a, -0.04, y(a) + 0.1)], CHALK, l.I); kit('near').face('clear', [l.P(a, 0.04, y(a) + 0.1), l.P(c, 0.04, y(c) + 0.1), l.P(c, 0.04, y(c) + 1.0), l.P(a, 0.04, y(a) + 1.0)], 0x5a6f74, l.N)
        k.bar('lit metal', l.P(a, 0.04, y(a) + 1.02), l.P(c, 0.04, y(c) + 1.02), 0.07, 0.06, 0x9a9da0, 'az')
    for i in range(4): both(l.p(l.L * i / 4), l.p(l.L * (i + 1) / 4), l.n, y(l.L * i / 4) + 1.05)
k.box('lit render', R1 - 0.1, R1 + 0.12, -57.28, -57.12, FL, CL, CHALK, 't')      # (the end of that wall: one looked between it and ELISA's out into the open)
for i in range(1, 4): hanging(k, Line((R1, -57.2), (R1, V0), (1, 0)), 1.65 * i, FU + 0.62, 1.3)
l = Line((R0, V0), (R0, V1), (1, 0)); both(l.a, l.b, l.n, CU)                                                                                    # (the wall the ramp goes down by: tall lit pictures between pale boards)
for i in range(6):
    a = 0.6 + i * 3.0; y = up(R0, V0 + a + 1.0); c = rnd.sample((0xf0c8a4, 0xc9b0dc, 0x9fc4dc, 0xf0b3bd, 0xf3e3b3, 0xb3d6c2), 2); l.block(k, 'lit paint', a - 0.07, a + 2.07, 0, 0.08, y + 0.8, y + 3.8, INKY, 'i'); l.sheet(k, 'lamp', a, a + 2, y + 0.87, y + 3.73, lambda u, v, w, c=c, y=y: mixed(*c, (w - y - 0.87) / 2.86), 0.09, True)
# the folded ceilings of the slanted streets, a gallery's hole in each
for q, h, w in ((NE, [(68.4, -64.6), (76.6, -64.6), (86.6, -74.6), (88.9, -71.8), (79.9, -61.0), (68.4, -61.0)], (0.7071, -0.7071)), (SE, [(66.5, -28.2), (88.4, -16.0), (87.2, -13.4), (64.9, -24.2)], (0.88, 0.475))):
    h = Polygon(h); folds(k, q.difference(h), CL, w, power=0.9); atrium(h, (6.4,), 10.1, deep=2.6, rails='glass', drop=0.3, edge=CHALK, fronts=NAMES[3:], floorcol=0xcfd4da, handrail=0x9a9da0, roof='sky', power=3.0, green=True)
for u, v in ((52.6, -64.8), (62.6, -60.6), (74.9, -65.4), (52.6, -31), (62.2, -31), (63.9, -22), (79.0, -23.0)): ribbed(k, u, v)
for q in (MID.difference(HOLE).difference(RAMP),): spots(k, q.buffer(-0.5), 2.4, 1.3)
for u, v, w in ((55.4, -65.7, (1, 0)), (55.6, -31.8, (1, 0)), (43.4, -63.0, (0, 1))):
    slatbench(k, u, v, w, 2.4, col=0xb98a5c); tree(k, u + w[0] * 2.0, v + w[1] * 2.0, 2.3, 0.9, 0.3, 60)
tree(k, 91.6, -77.3, 2.0, 0.8, 0.3, 50); tree(k, 98.3, -10.9, 2.0, 0.6, 0.3, 40)

# ---------------------------------------------------------------- the upper floor: from the corner of Riia and Aleksandri to the atrium
with level(FU, CU), zone('b'):
    b = kit('in'); UP = Polygon([(8.3, -100.6), (38.8, -100.6), (38.8, -87.2), (R1, -87.2), (R1, V0), (R0, V0), (R0, -33.2), (12, -33.2), (12, 0), (0, 0), (0.1, -33.6), (2.5, -33.6), (2.5, -57.7), (0.4, -57.7), (0.4, -82.2), (8.3, -82.2)]); H.base.append((list(UP.exterior.coords[:-1]), FU, CU))
    NW = Polygon([(0.4, -82.2), (8.3, -82.2), (8.3, -75), (37.3, -57.2), (R1, -57.2), (R1, V0), (R0, V0), (2.6, -61.3), (0.4, -62)]); hall(NW, 'lit flags', STONE_, None, 1.4, way=turned((0.85, 0.523)))
    Shop([(8.3, -75), (20, -67.82), (20, -100.5), (8.4, -100.5)], 'cafe', 'BURGER KING', 0xb5503c, looks=('shop', 'wall', '', ''), size=0.6, air=1.45); plainwall(b, Line((8.3, -82.2), (8.3, -75), (-1, 0)), 'wood')
    Shop([(20, -67.82), (28.65, -62.51), (28.65, -76), (20, -76)], 'clothes', 'DENIM DREAM', 0x3f5478); Shop([(28.65, -62.51), (37.3, -57.2), (37.3, -72), (28.65, -72)], 'clothes', 'GUESS', INKY); Shop([(37.3, -57.2), (R1 - 0.2, -57.2), (R1 - 0.2, -68), (37.3, -68)], 'beauty', 'JOIK', 0x9aa88a)
    Shop([(2.6, -61.3), (13, -57.9), (13, -34), (2.6, -34)], 'cafe', 'TOKUMARU', 0xa8434a, looks=('shop', 'wall', 'wall', 'wall'), air=1.2); Shop([(13, -57.9), (24, -54.28), (24, -38), (13, -38)], 'books', 'RAHVA RAAMAT', 0x8d3f4e); Shop([(24, -54.28), (R0, V0), (R0, -38), (24, -38)], 'sport', 'RADEMAR', 0x3f6a9a)
    plainwall(b, Line((0.4, -62), (2.6, -61.3), (0.3, -1)), 'plain'); Shop([(11.8, -14), (11.8, -33.1), (0.2, -33.1), (0.2, -14)], 'cafe', '', 0x4b4950, looks=('wall', 'wall', '', 'wall'), air=1.25); Shop([(11.8, -0.3), (11.8, -13.9), (0.2, -13.9), (0.2, -0.3)], 'home', '', 0x7f9f7a, looks=('wall', 'wall', '', 'wall'))
    folds(b, NW, CU, (0.85, 0.523), power=1.0)
    for u, v in ((10.2, -68.9), (30.4, -59.0)): ribbed(b, u, v)
    slatbench(b, 13.4, -59.1, (0.95, 0.31), 2.4, col=0xb98a5c); tree(b, 10.8, -59.9, 2.3, 0.9, 0.3, 60); tree(b, 1.4, -81.2, 2.0, 0.5, 0.3, 40); tree(b, 1.7, -63.3, 2.0, 1.0, 0.3, 50)

# the map's ground: dug out under the lower floor, raised to just under the upper one
LOW_ = Polygon(LOWER).buffer(-0.4, join_style=2)
H.dig = [(box(60.5, -86.9, 99, -83), 1.1), (LOW_.intersection(box(12, -84.2, 98.9, -2.9)), 1.05), (UP.buffer(-0.4, join_style=2), 4.3), (UP.difference(unary_union([box(33, -101, 44, 1), box(9, -36, 44, 1)])).buffer(-3, join_style=2), 4.3, True)]
H.hide = Polygon(OUT).buffer(1.2, join_style=2).union(box(38, -104.5, 103.6, -86)).union(box(-3.2, -104.5, 40, -82))

# ---------------------------------------------------------------- outside: the bays
MAT = {'brick': ('brick', BRICK), 'salmon': ('brick', SALMON), 'timber': ('boards', TIMBER), 'brown': ('boards', BROWN), 'white': ('concrete', PLASTER), 'black': ('concrete', INK)}
ROWS = [(9.7, 12.5), (13.7, 16.2), (17.3, 19.7)]; FIRST = (5.5, 8.4)
def openings(a, b, kind, i):
    """Where a bay has its windows on one storey, as shares of its width (a bay of one kind has them as the photographs show)."""
    w = b - a
    if kind in ('brick', 'salmon'): q = [(0.2, 0.42), (0.5, 0.58), (0.68, 0.88)] if w > 4.5 else [(0.22, 0.45), (0.58, 0.8)]
    elif kind == 'white': q = [(0.14, 0.34), (0.42, 0.62), (0.7, 0.88)] if w > 4.5 else [(0.25, 0.75)]
    elif kind == 'timber': q = [((0.08, 0.32), (0.62, 0.86)), ((0.14, 0.4), (0.68, 0.94))][i % 2] if w > 8 else [(0.24, 0.72)]
    elif kind == 'brown': q = [(0.12, 0.44), (0.58, 0.9)] if w > 4.5 else [(0.3, 0.72)]
    else:
        q, x = [], 0.8 + 0.5 * (i % 2)
        while x < w - 1.2: z = min(w - 0.7, x + rnd.choice((2.5, 0.75, 1.7, 0.75, 2.5))); q.append((x / w, z / w)); x = z + rnd.choice((0.55, 0.8, 1.2))
    return [(a + w * p, a + w * r) for p, r in q]
def bay(l, a, b, kind, y0, top, rows, o=0.0, back=TOP - 0.1):
    """One bay of a front, from a to b along it: its wall with the windows, its ends, the dark cap on its parapet and that parapet's back."""
    part, col = MAT[kind]; q = []
    for i, (y, z) in enumerate(rows):
        W = openings(a, b, kind, i); q += [(p, r, y, z) for p, r in W]
        if kind in ('brick', 'salmon') and b - a > 4.5 and y > 9: q.append((W[0][0], W[1][1], y - 0.75, y - 0.35))
    pierced(l, a, b, y0, top, q, part, col, deep=0.22, frame=BLACK, o=o, bay=1.35, step=5.0)
    if o > 0.01:
        for x, n in ((a, l.W), (b, l.E)): s.face(part, [l.P(x, -0.02, y0), l.P(x, o, y0), l.P(x, o, top), l.P(x, -0.02, top)], dim(col, 0.9), n)
    l.block(s, 'metal', a - 0.03, b + 0.03, -0.38, o + 0.08, top, top + 0.14, SHADE, 'b')
    if top - back > 0.3: l.sheet(s, part, a, b, back, top, col, -0.36); s.face(part, [l.P(b, -0.38, back), l.P(a, -0.38, back), l.P(a, -0.38, top), l.P(b, -0.38, top)], dim(col, 0.85), l.I)
def bays(l, y0, list_, first=True, rows=ROWS, top=21.5):
    for i, (u0, u1, kind, *more) in enumerate(list_):
        a, b = span(l, u0, u1); up_ = {'timber': 0.75, 'brown': 0.7, 'white': 0.35, 'black': -0.05}.get(kind, 0.1); o = {'white': 0.16, 'timber': 0.1, 'brown': 0.1, 'brick': 0.05, 'salmon': 0.05}.get(kind, 0.0)
        bay(l, a, b, kind, y0(u0, u1) if callable(y0) else y0, top + up_, ([more[0]] if more and more[0] else [FIRST] if first else []) + rows, o)
def flag(l, x, y0, y1, c0, c1, out=1.5):
    """A long cloth on two brackets, square to the wall."""
    for y in (y0 - 0.05, y1 + 0.05): s.bar('paint', l.P(x, 0.0, y), l.P(x, out + 0.1, y), 0.06, 0.06, BLACK)
    for w, n in ((0.012, l.E), (-0.012, l.W)):
        for i in range(4):
            a, b = y0 + (y1 - y0) * i / 4, y0 + (y1 - y0) * (i + 1) / 4
            s.face('paint', [l.P(x + w, 0.2, a), l.P(x + w, out, a), l.P(x + w, out, b), l.P(x + w, 0.2, b)], mixed(c0, c1, (i + 0.5) / 4), n)
def portal_box(l, a, b, y1, word, signs, y0=0.0, out=0.75, size=1.25):
    """A black frame two storeys high round a door: its name on the lintel, dark glass with the shops' signs between that and the door."""
    for x0, x1 in ((a, a + 0.75), (b - 0.75, b)): l.block(s, 'concrete', x0, x1, -0.1, out, y0, y1, INK, 'ib'); post(*l.p((x0 + x1) / 2, out / 2), 0.375, out / 2, y1, l.d)
    l.block(s, 'concrete', a, b, -0.1, out, y1 - 2.3, y1, INK, 'i'); letters(s, l, (a + b) / 2, y1 - 1.75, word, size, 0xf4f1ec, out + 0.05, 'paint', 0.12, SEMI)
    curtain(l, a + 0.75, b - 0.75, H.head + 0.35, y1 - 2.3, 'shopglass', 1.9, 3.0, 0x6f7a80, 0.0, H.head + 0.35); n = len(signs); w = (b - a - 1.8) / n
    for i, (t, h, c) in enumerate(signs): letters(s, l, a + 0.9 + w * (i + 0.5), H.head + 0.85, t, h, c, 0.09, 'lamp', 0, HEAVY, True)

# Turu: from the corner of Soola to the corner of Riia, two black portals, the glass box in the middle
bays(turu, 4.95, [(-3, -16, 'timber'), (-16, -25, 'brick'), (-25, -30.5, 'brown'), (-30.5, -38, 'white'), (-61, -65.5, 'brown'), (-65.5, -72, 'white'), (-72, -74.5, 'brown'), (-74.5, -82.5, 'brick'), (-82.5, -87.2, 'white')])
bays(turu, 9.2, [(-38, -61, 'black')], first=False); bays(turu, 0.6, [(0, -3, 'salmon')])
with level(FL, CL, FL + 3.2):
    glassfront(turu, *span(turu, -3, -87.2), FL + 3.62, foot=1.0)
portal_box(turu, *span(turu, -18.4, -8.6), 9.4, 'kvartal', (('H&M', 0.75, 0xe0453f), ('coop', 0.7, 0xf4f1ec)), out=0.8); portal_box(turu, *span(turu, -80, -70), 9.4, 'kvartal', (('VAPIANO', 0.55, 0xe0665a), ('DOUGLAS', 0.5, 0xf4f1ec)), out=0.8)
for q in ((-3, -8.6), (-18.4, -34), (-60, -70), (-80, -87.2)): canopy(turu, *span(turu, *q), 2.9, 4.72, 0.28, SHADE, 0x9c958d)
a, c = span(turu, -34, -60); turu.block(s, 'concrete', a, c, -0.1, 1.9, 8.75, 9.45, INK, 'i'); turu.block(s, 'concrete', a, c, -0.1, 1.5, 4.62, 5.05, INK, 'i')
for x0, x1 in ((a, a + 0.5), (c - 0.5, c)): turu.block(s, 'concrete', x0, x1, -0.1, 1.5, 5.05, 8.75, INK, 'itb')
curtain(turu, a + 0.5, c - 0.5, 5.05, 8.75, 'plaza', 1.95, 3.7, 0x9fb0b6, 1.2, 5.05); letters(s, turu, c - 6.5, 9.5, 'coop', 1.9, 0xf4f1ec, 1.5, 'paint', 0.25, HEAVY); letters(s, turu, c - 6.0, 6.2, 'H&M', 1.5, 0xe0453f, 1.24, 'lamp', 0, HEAVY, True)
for v in (-36, -58, -47): post(*turu.p(turu.at(99.2, v), 1.3), 0.08, 0.08, 4.7); s.box('paint', 99.2 + 1.22, 99.2 + 1.38, v - 0.08, v + 0.08, 0.2, 4.65, BLACK, 'tb')
PINK, BLUE, MINT, SAND = 0xe7a9b8, 0x9db6d8, 0xa9cdb8, 0xf0d2a8
for i, v in enumerate((-16, -25, -38, -61, -72, -82.5)): flag(turu, turu.at(99.2, v), 10.2, 17.0, *((MINT, BLUE), (PINK, SAND), (BLUE, PINK))[i % 3])

# Soola: down the hill, the black middle with the loading gate
foot = lambda u0, u1: min(land(u, 0.8) for u in np.linspace(u0, u1, 6)) - 0.7
bays(soola, foot, [(0, 7, 'salmon', (5.1, 8.2)), (7, 13, 'white', (5.0, 8.2)), (13, 21, 'brown', (4.9, 8.2)), (21, 26, 'salmon', (4.7, 8.2)), (26, 34, 'brown', (4.6, 8.2)), (34, 39, 'white', (4.4, 8.2)), (66, 71, 'brown'), (71, 75, 'white'), (75, 83, 'salmon'), (83, 88.5, 'white'), (88.5, 95.5, 'brown'), (95.5, 99.2, 'salmon')])
bays(soola, foot, [(39, 49.6, 'black')]); bays(soola, foot, [(56.8, 66, 'black')]); bays(soola, 6.1, [(49.6, 56.8, 'black')], first=False)
for u0, u1 in ((67, 70), (72, 74.2), (76.5, 81.5), (84.2, 87.6), (90, 94), (57.8, 65), (40.5, 48.2)):
    a, c = span(soola, u0, u1); y = max(land(u0, 0.5), land(u1, 0.5)) + 0.5; soola.block(s, 'paint', a - 0.08, c + 0.08, 0.1, 0.24, y - 0.08, 4.68, BLACK, 'i'); n = max(1, round((c - a) / 1.4))
    for i in range(n): soola.sheet(s, 'glass', a + (c - a) * i / n + 0.05, a + (c - a) * (i + 1) / n - 0.05, y, 4.6, dim(WIN, 0.8 + 0.35 * rnd.random()), 0.25)
a, c = span(soola, 49.6, 56.8)
with level(2.45, CL, 5.7): portal(D6)
for x0, x1 in ((a, D6['s'] - 3.3), (D6['s'] + 3.3, c)): soola.block(s, 'concrete', x0, x1, -0.3, 0.06, 1.4, 5.75, INK, 'itb')
soola.block(s, 'metal', a, c, -0.1, 0.5, 5.7, 6.15, 0x8d9092, 'i'); letters(s, soola, (a + c) / 2, 6.6, 'KAUBA LAADIMISALA', 0.62, 0xf4f1ec, 0.05, 'paint', 0.08)
for x in (a + 0.02, c - 0.02): soola.block(s, 'paint', x - 0.12, x + 0.12, 0.06, 0.3, 1.6, 3.0, 0xd9b04a, 'ib')
for i, u in enumerate((13, 34, 71, 88.5)): flag(soola, soola.at(u, 0), 10.2, 16.4, *((PINK, SAND), (MINT, BLUE))[i % 2])

# Aleksandri: glass under a long black canopy, the blue-black wall set back behind its flower trough
with level(FU, CU, FU + 3.4):
    glassfront(alek, *span(alek, 0, -33.6), 9.15, foot=1.2, stone=[tuple(span(alek, 0, -2.4)), tuple(span(alek, -32.6, -33.6))]); glassfront(north, *span(north, -57.7, -82.2), 9.15, foot=1.2, stone=[tuple(span(north, -81.4, -82.2))])
    glassfront(notch, 0, notch.L, 9.15, foot=1.2)
for l, q in ((alek, (0, -2.4)), (alek, (-32.6, -33.6)), (north, (-81.4, -82.2))): l.block(s, 'brick', *span(l, *q), -0.1, 0.06, 3.2, 9.15, SALMON, 'ib')
bays(alek, 9.15, [(0, -6, 'salmon'), (-6, -13, 'brown'), (-13, -17.5, 'white'), (-17.5, -23, 'timber'), (-23, -28, 'salmon'), (-28, -33.6, 'white')], first=False)
bays(step, 3.3, [(-33.6, -57.7, 'black', (5.6, 8.3))]); bays(north, 9.15, [(-57.7, -63, 'white'), (-63, -69.5, 'salmon'), (-69.5, -76.5, 'timber'), (-76.5, -82.2, 'white')], first=False)
for l in H.G:
    if l.L < 2.6: l.block(s, 'concrete', 0, l.L, -0.1, 0.0, 3.3, 21.6, PLASTER, 'iaztb')
bays(notch, 9.15, [(0.4, 8.3, 'brick')], first=False)
for l, q, o in ((alek, (0, -33.6), 2.8), (step, (-33.6, -57.7), 5.2), (north, (-57.7, -76), 3.1)): canopy(l, *span(l, *q), o, 9.0, 0.42, SHADE, 0xa79f96)
s.box('concrete', 0.5, 2.1, -57.2, -34.2, 3.3, 5.25, 0xa9b3ae, 'b'); post(1.3, -45.7, 0.8, 11.5, 5.9)
for v in np.arange(-56.8, -34.4, 0.75): c = rnd.random(); leaves(kit('fine'), 1.3 + 0.5 * (rnd.random() - 0.5), v, 5.15, 0.55 + 0.25 * rnd.random(), 7, 'paint'); [s.box('paint', 1.0 + 0.6 * rnd.random(), 1.12 + 0.6 * rnd.random(), v + 0.1 * j, v + 0.1 * j + 0.12, 5.5, 5.62, 0xf3eef0, 'b') for j in range(1)]
letters(s, alek, alek.at(0, -23), 7.98 + 0.25, 'JOYCE', 0.7, 0xf4f1ec, 0.1, 'lamp', 0, '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', True); letters(s, north, north.at(0.4, -69.4), 9.02, 'kvartal', 0.34, 0xf4f1ec, 2.83, 'paint', 0.03, SEMI)
for i, (l, v) in enumerate(((alek, -6), (alek, -17.5), (alek, -28), (north, -63), (north, -76.5))): flag(l, l.at(l.a[0], v), 10.2, 16.6, *((PINK, SAND), (BLUE, MINT))[i % 2])

# Riia: the block by the corner with its tall glass, then the long canopy with the screen at its end
with level(FU, CU, FU + 3.9):
    glassfront(burger, *span(burger, 8.3, 23), CU, foot=1.7); glassfront(corner, *span(corner, -82.2, -100.6), CU, foot=1.2)
curtain(burger, *span(burger, 8.3, 23), CU, 13.4, 'office', 1.9, 2.25, 0x8fa4aa, 0.0, CU); curtain(corner, *span(corner, -82.2, -100.6), CU, 13.4, 'office', 1.9, 2.25, 0x8fa4aa, 0.0, CU); curtain(burger, *span(burger, 23, 38.8), 3.0, 8.6, 'shopglass', 1.95, 2.8, 0x7f8a90, 0.0, 3.0)
curtain(side, 0, side.L, 2.4, 8.6, 'shopglass', 1.95, 2.8, 0x7f8a90, 0.0, 3.0)
bays(burger, 13.4, [(8.3, 14, 'white'), (14, 22.6, 'brick')], first=False, rows=ROWS[1:]); bays(corner, 13.4, [(-82.2, -88, 'brick'), (-88, -95, 'timber'), (-95, -100.6, 'white')], first=False, rows=ROWS[1:]); bays(burger, 8.6, [(22.6, 27.4, 'brown'), (27.4, 33.4, 'salmon'), (33.4, 38.8, 'white')], first=False); bays(side, 8.6, [(-87.2, -93, 'brown'), (-93, -100.6, 'white')], first=False)
for l, a, c in ((burger, 8.3, 38.8),):
    for u in (8.6, 14, 18.4, 22.8, 27.4, 33.2, 38.5): x = l.at(u, -100.6); l.block(s, 'brick', x - 0.32, x + 0.32, -0.05, 0.2, 2.2, 13.4 if u < 23 else 8.6, BRICK if u < 28 else PLASTER, 'itb')
board(s, burger, burger.at(16, -100.6), 9.3, 'BURGER KING', 0.95, SHADE, 0xf4f1ec, 0.05); board(s, corner, corner.at(8.3, -90), 9.3, 'BURGER KING', 0.95, SHADE, 0xf4f1ec, 0.05); letters(s, burger, burger.at(17.5, -100.6), TOP + 0.55, 'kvartal', 2.1, 0xf4f1ec, -0.6, 'paint', 0.2, SEMI)
canopy(burger, *span(burger, 5.6, 20.4), 2.8, 13.55, 0.5, SHADE, 0x9c958d, o0=-0.3); canopy(corner, *span(corner, -82.0, -103.4), 2.6, 13.55, 0.5, SHADE, 0x9c958d, o0=-0.3); canopy(burger, *span(burger, 20.4, 38.8), 2.6, 9.0, 0.42, SHADE, 0x9c958d)
with level(FL, CL, FL + 3.4): glassfront(riia, *span(riia, 60.5, 99.2), FL + 3.9, foot=0.8)
curtain(riia, *span(riia, 38.8, 60.5), 1.2, FL + 3.9, 'shopglass', 1.95, 3.6, 0x7f8a90, 0.0, FL + 0.6)
bays(riia, FL + 3.9, [(38.8, 45, 'timber'), (45, 52, 'black'), (52, 59, 'white'), (59, 66, 'brick'), (66, 74, 'brown'), (74, 81, 'white'), (81, 87, 'timber'), (87, 94.6, 'brick'), (94.6, 99.2, 'white')], top=21.5)
a, c = span(riia, 39.8, 101.6); OV = 15.9; n = 9
riia.block(s, 'metal', a, c, 0.0, OV, 9.02, 9.3, SHADE, 'iob'); H.roofs.append(dict(p=[(39.8, -87.2), (101.6, -87.2), (101.6, -103.1), (39.8, -103.1)], y=9.3))      # (a car may land on it)
for i in range(n):
    for j in range(3): p, q, o0, o1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n, OV * j / 3, OV * (j + 1) / 3; s.face('metal', [riia.P(p, o0, 8.95), riia.P(q, o0, 8.95), riia.P(q, o1, 8.95), riia.P(p, o1, 8.95)], 0x8d8a88, (0, 0, -1)); s.face('lamp', [riia.P(p + 1.2, o0 + 2.5, 8.93), riia.P(q - 1.2, o0 + 2.5, 8.93), riia.P(q - 1.2, o0 + 2.68, 8.93), riia.P(p + 1.2, o0 + 2.68, 8.93)], 0xffe3bd, (0, 0, -1), True)
riia.block(s, 'metal', a, c, OV - 0.3, OV, 8.4, 9.55, SHADE, 'az'); E_ = Line((101.6, -87.2), (101.6, -87.2 - OV), (1, 0)); E_.block(s, 'metal', 0, OV, -0.3, 0.0, 8.4, 9.55, SHADE, 'az'); W_ = Line((39.8, -87.2), (39.8, -87.2 - OV), (-1, 0)); W_.block(s, 'metal', 0, OV, -0.3, 0.0, 8.4, 9.55, SHADE, 'az')
out_ = riia.shifted(OV); LET = 0xf4f1ec
for u0, u1, y1, words in ((62.4, 71.6, 11.0, (('kvartal', 1.5, LET),)), (88.4, 101.6, 11.2, (('kvartal', 1.7, LET),)), (72.6, 87.4, 9.55, (('coop', 0.85, LET), ('weekend', 0.75, LET), ('H&M', 0.85, 0xf0605a))), (40.4, 61.4, 9.55, (('MELIVA', 0.7, LET), ('JUHU', 0.7, 0xf0b05a), ('VAPIANO', 0.7, 0xf0605a)))):
    a, c = span(out_, u0, u1)
    if y1 > 10: out_.block(s, 'metal', a, c, -0.34, 0.06, 7.9, y1, SHADE, '')
    for i, (t, h, col) in enumerate(words): letters(s, out_, a + (c - a) * (i + 0.5) / len(words), (7.9 + y1) / 2 - h / 2 if y1 > 10 else 8.55, t, h, col, 0.09, 'lamp', 0, SEMI if t == 'kvartal' else HEAVY, True)
E_.block(s, 'metal', OV - 9.5, OV + 0.06, -0.34, 0.06, 7.9, 11.2, SHADE, ''); letters(s, E_, OV - 4.7, 8.8, 'kvartal', 1.7, LET, 0.09, 'lamp', 0, SEMI, True)
def screen(l, a, c, y0, y1, o):
    l.block(s, 'paint', a - 0.15, c + 0.15, o - 0.4, o - 0.02, y0 - 0.15, y1 + 0.15, 0x1d1d23, ''); n = 6
    for i in range(n):
        p, q = i / n, (i + 1) / n
        s.face('lamp', [l.P(a + (c - a) * x, o, y) for x, y in ((p, y0), (q, y0), (q, y1), (p, y1))], mixed(mixed(0xff7ac8, 0x8a6cff, min(1, p + q)), 0x39d0ff, max(0, p + q - 1)), l.N, True)
    w = c - a; letters(s, l, a + w * 0.5, y0 + (y1 - y0) * 0.5, 'LINNARING', w * 0.13, 0xffffff, o + 0.03, 'lamp', 0, HEAVY, True); letters(s, l, a + w * 0.5, y0 + (y1 - y0) * 0.27, 'Tartu südames', w * 0.075, 0xffffff, o + 0.03, 'lamp', 0, SEMI, True)
screen(out_, *span(out_, 92.0, 100.9), 3.7, 7.75, -0.05); screen(E_, OV - 7.6, OV - 0.7, 3.7, 7.75, -0.05)
for u in (41.2, 50.6, 60.0, 73.4, 82.6, 91.4, 101.2): y = land(u, -102.7); s.box('metal', u - 0.13, u + 0.13, -102.83, -102.57, y - 0.6, 8.95, 0x9a9da3, 'tb'); post(u, -102.7, 0.15, 0.15, 8.9)
def trough(u0, u1, v0, v1, y, h=0.55, col=0x77757a, tall=0.9):
    s.box('concrete', u0, u1, v0, v1, y - 0.7, y + h, col, 'b'); post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, y + h + 0.6); s.box('wood', u0 - 0.1, u1 + 0.1, v0 - 0.55, v0 - 0.02, y + h - 0.12, y + h - 0.04, OAK)
    for x in np.arange(u0 + 0.4, u1 - 0.2, 0.7): leaves(kit('fine'), x, (v0 + v1) / 2 + 0.6 * (rnd.random() - 0.5), y + h - 0.12, tall * (0.7 + 0.5 * rnd.random()), 9, 'paint')
for u0, u1 in ((44, 50), (52.5, 58.5), (75, 81), (84, 90)): trough(u0, u1, -92.4, -90.8, (land(u0, -91.6) + land(u1, -91.6)) / 2)

# ---------------------------------------------------------------- the roofs
A = [(0, 0), (23.8, 0), (23.8, -35), (25, -35), (17.5, -35), (17.5, -75), (25, -75), (25, -79), (39.6, -79), (39.6, -87.2), (38.8, -87.2), (38.8, -100.6), (8.3, -100.6), (8.3, -82.2), (0.4, -82.2), (0.4, -57.7), (2.5, -57.7), (2.5, -33.6), (0.1, -33.6)]
M = [(39.6, -87.2), (66.5, -87.2), (66.5, -75), (68, -75), (68, -35), (25, -35), (25, -79), (39.6, -79)]
HI = [(23.8, 0), (43.5, 0), (43.5, -7), (66, -7), (66, 0), (99.2, 0), (99.2, -87.2), (66.5, -87.2), (66.5, -75), (74.5, -75), (74.5, -26), (68, -26), (68, -35), (23.8, -35)]
DARKR, SAND_ = 0x55565e, 0xc9c0b0
roof(A, TOP, top=TOP + 0.02, col=DARKR, cap=SHADE, edge=False, step=9); roof(M, TOP + 0.2, top=TOP + 0.65, col=SAND_, cap=0xb9b0a2, step=8, part='pavers', wallpart='concrete', wallcol=0xc4bbae)
NOTCH = [(43.5, -7), (43.5, 0), (66, 0), (66, -7)]; roof(NOTCH, TOP, top=TOP + 0.02, col=DARKR, edge=False); S1, S2 = [(17.5, -75), (25, -75), (25, -35), (17.5, -35)], [(68, -75), (74.5, -75), (74.5, -26), (68, -26)]
for q in (S1, S2): roof(q, LOW, top=LOW + 0.02, col=0x8b8a8c, edge=False)
roof(HI, HIGH - 0.4, top=HIGH, col=DARKR, cap=SHADE, step=9)
hi = Polygon(HI); GL = hi.intersection(box(23.8, -85.8, 97.8, -1.4)); ledge = hi.difference(GL)
tiles(s, 'concrete', ledge, TOP, 7, DARKR, 1); tiles(s, 'metal', ledge, HIGH - 0.95, 7, 0x6b6c74, -1)
for l in sides(HI): l.block(s, 'metal', 0, l.L, -0.05, 0.05, HIGH - 0.95, HIGH - 0.02, SHADE, 'itb')
g_ = [tuple(p) for p in GL.exterior.coords[:-1]]
for l in sides(g_ if area(g_) < 0 else g_[::-1]):
    m = l.p(l.L / 2, 0.5); curtain(l, 0, l.L, LOW if Polygon(S2).contains(Point(m)) else TOP, HIGH - 0.95, 'office', 1.6, 3.55, 0x6f8288, 0.0, TOP - 7.1)
storey(HI if area(HI) < 0 else HI[::-1], TOP + 0.3)
for q, who in ((S1, (A, M)), (S2, (M,))):
    for l in sides(q):
        i = Line(l.a, l.b, l.I[:2]); m = l.p(l.L / 2, 0.5)
        if any(Polygon(w).buffer(0.01).contains(Point(m)) for w in who): curtain(i, 0, i.L, LOW, TOP + (0.2 if Polygon(M).contains(Point(m)) else 0.0), 'office', 1.6, 3.55, 0x6f8288, 0.0, TOP - 7.1)
        both(l.a, l.b, l.n, TOP, LOW + 0.3)
skylight([(33.5, -76), (60, -76), (60, -58), (33.5, -58)], TOP + 0.2, 1.7, 0.5, 0x5f9aa8, 1.6); skylight([(42.5, -51), (42.5, -35.3), (47, -35.3), (47, -51)], TOP + 0.2, 0.7, 0.4, 0x5f9aa8, 1.6); s.box('metal', 42.7, 46.8, -53.4, -51, TOP, TOP + 2.7, 0xe3e1dc, 'b')
for i in range(6):
    for j in range(2): u, v = 40.8 + i * 2.7, -84.6 + j * 2.6; s.box('metal', u, u + 1.2, v, v + 1.2, TOP, TOP + 0.62, CAP, 'tb'); s.face('glass', [(u, v, TOP + 0.63), (u + 1.2, v, TOP + 0.63), (u + 1.2, v + 1.2, TOP + 0.63), (u, v + 1.2, TOP + 0.63)], 0x6f8fa6, (0, 0, 1))
s.box('metal', 23.0, 26.0, -48.6, -45.6, LOW, 25.0, 0x4b4d56, 'b'); s.box('metal', 33, 42.6, -27, -20.4, HIGH - 0.4, 29.7, 0x5d5f68, 'b')
for i in range(5):
    for e in (-25.4, -22.0): s.lathe('paint', 34.4 + i * 1.7, e, [(0.6, 29.7), (0.6, 29.85), (0.0, 29.8)], 0x3a3c44, 8, cap=False)
def walk(*p, y=HIGH - 0.37, w=0.45):
    for a, b_ in zip(p, p[1:]): l = Line(a, b_, (0, 1) if abs(b_[0] - a[0]) > abs(b_[1] - a[1]) else (1, 0)); n = max(1, round(l.L / 8)); [s.face('concrete', [l.P(l.L * i / n - (w if i == 0 else 0), -w, y), l.P(l.L * (i + 1) / n + (w if i == n - 1 else 0), -w, y), l.P(l.L * (i + 1) / n + (w if i == n - 1 else 0), w, y), l.P(l.L * i / n - (w if i == 0 else 0), w, y)], 0xe6e4df, (0, 0, 1)) for i in range(n)]
walk((80, -80), (93, -80)); walk((87, -79.5), (87, -6)); walk((86.5, -17), (52, -17)); walk((52, -17.5), (52, -27)); walk((45, -14), (30, -14)); walk((30, -13.5), (30, -31))
for i in range(34):
    q, y = ((HI, HIGH - 0.4), (A, TOP))[i % 2]; q = Polygon(q).buffer(-2.2); a0, b0, a1, b1 = q.bounds; u, v = a0 + (a1 - a0) * rnd.random(), b0 + (b1 - b0) * rnd.random(); h = 0.35 + 0.3 * rnd.random()
    if q.contains(Point(u, v)): s.box('metal', u - h, u + h, v - h, v + h, y, y + 0.7 + h, dim(0xa9adb3, 0.8 + 0.3 * rnd.random()), 'b')
# the name over the corner of Turu and Riia, on the high roof
top = Line((99.2, -86.6), (66.5, -86.6), (0, -1)); w = width('kvartal', 3.4, SEMI); letters(s, top, 1.6 + w / 2, HIGH + 0.35, 'kvartal', 3.4, 0xf4f1ec, 0.0, 'paint', 0.3, SEMI, False, 0x9fa0a6)
for i in range(6): p = top.p(2.0 + (w - 0.8) * i / 5, -0.3); s.bar('paint', (*p, HIGH - 0.3), (*p, HIGH + 2.4), 0.08, 0.08, BLACK)

H.bright, H.small, H.dots, H.ways = 0.44, 2.5, 1536, 16
finish(ground=None, zones={'a': (75, -45, 4, 50), 'b': (24, -48, 7, 58)}, power=1.3, free=H.hide)
