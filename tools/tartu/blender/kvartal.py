"""Kvartal (Riia 2), the block of shops, a spa and offices between Riia, Turu, Soola and Aleksandri, open to drive through (halls.py). The hill
comes down across it: from Aleksandri and the corner by Riia one drives into its upper floor, from Turu, from under the long canopy on Riia and by the
loading gate on Soola into the lower one, 3.15 m further down; two wide ramps join them, so one goes round.
Its heights are read from the Land Board's laser flight of 2024, its bays of brick, pale stone, brown timber and black plaster from street
photographs and the slanted air photos; none of them is in the repository. The names over its doors are the ones that hang there.
u: along Soola from Aleksandri to Turu; v: out over Soola, so the house lies at -v.
Run: /tmp/bv/bin/python tools/tartu/blender/kvartal.py"""
from halls import *

BRICK, SALMON, TIMBER, BROWN, PLASTER, INK, SHADE = 0xc98058, 0xdca083, 0x71655f, 0x5a5250, 0xe2ded5, 0x41434d, 0x34363e
FL, FU, CL, CU, TOP, HIGH, LOW = 1.4, 4.55, 5.9, 8.9, 21.4, 28.8, 14.4
OUT = [(8.3, -100.6), (38.8, -100.6), (38.8, -87.2), (99.2, -87.2), (99.2, 0), (0, 0), (0.1, -33.6), (2.5, -33.6), (2.5, -57.7), (0.4, -57.7), (0.4, -82.2), (8.3, -82.2)]
begin('kvartal', (1812.1, 3252.7), (1883.4, 3183.8), OUT, FL, CL, FL + 3.3, TOP)
turu, soola, riia, burger, corner, side = (front(*p) for p in ((99.2, -40), (50, 0), (70, -87.2), (25, -100.6), (8.3, -92), (38.8, -94)))
alek, step, north, notch = (front(*p) for p in ((0, -15), (2.5, -45), (0.4, -70), (4.4, -82.2)))
s, k = kit('shell'), kit('in')
def span(l, *us): return sorted(l.at(*((u, l.a[1]) if abs(l.d[0]) > 0.5 else (l.a[0], u))) for u in us)

# ---------------------------------------------------------------- the ways in
D1 = door('Turu, by Riia', (99.2, -75), 6.8, 4.2); D2 = door('Turu, by Soola', (99.2, -13.5), 6.8, 4.2); D3 = door('Riia, under the canopy', (67, -87.2), 6.8, 3.0)
with level(2.45, CL, 5.7): D6 = door('Soola, the loading gate', (53.2, 0), 6.6, 3.0, col=0xd9b04a)
with level(FU, CU, FU + 3.4): D4 = door('the corner of Riia', (4.4, -82.2), 6.6, 3.0); D5 = door('Aleksandri', (0, -10), 6.8, 3.0)

# ---------------------------------------------------------------- the lower floor: the street from Riia to Soola, the ways to Turu
TILE = lambda i, j: (0xd9d2c8, 0xd2cabe)[(i + j) % 2] if (i * 3 + j) % 11 else 0xc59a83
S_, N_, G_, GATE = box(63, -87.2, 71, -9.5), box(71, -79, 99.2, -71), box(41, -17.5, 99.2, -9.5), box(49.5, -9.5, 57, 0)
LOWER = [(40, -87.2), (99.2, -87.2), (99.2, 0), (40, 0)]; H.base = [(LOWER, FL, CL)]
gate = slope((50, -3, 2.45), (57, -3, 2.45), (50, -9.5, FL)); hall(box(49.5, -9.5, 57, -3), 'lit concrete', 0xb9b3aa, size=1.6, plane=gate, first=True); hall(box(49.5, -3, 57, 0), 'lit concrete', 0xb9b3aa, size=1.6, plane=flat(2.45), first=True)
hall(unary_union([S_, N_, G_]), 'lit slabs', TILE, size=1.6)
arcade(((63, -62), (63, -40)), ((51.5, -62), (51.5, -40)), [(11, 'home', 'KODU', 0x8a6f5a), (11, 'sport', 'SPORTLAND', 0xb8443f)], ends=('wall', 'wall'))
Shop([(63, -17.5), (41, -17.5), (41, -31.9), (63, -31.9)], 'grocery', 'coop', 0x3f74a8, looks=('shop', 'wall', 'wall', 'shop'), size=0.85, gate=8.0)
Shop([(63, -84), (63, -72), (50, -72), (50, -84)], 'cafe', 'VAPIANO', 0xa8434a, size=0.6, air=1.25)
arcade(((71, -79), (99.1, -79)), ((71, -87.1), (99.1, -87.1)), [(10, 'beauty', 'DOUGLAS', 0x4a8f8a), (8, 'phones', 'ELISA', 0x4f5f9a), (10, 'cafe', 'KOHVIK', 0x7a5a48)], ends=('shop', ''), back='')
arcade(((71, -71), (99.1, -71)), ((71, -60), (99.1, -60)), [(10, 'pharmacy', 'APTEEK', 0xc0484c), (9, 'toys', 'MÄNGUD', 0xd39a4e), (9, 'shoes', 'CROCS', 0x5f9466)], ends=('shop', ''))
Shop([(71, -60), (71, -34), (99.1, -34), (99.1, -60)], 'clothes', 'H&M', 0xf0ece6, ink=0xc8322e, looks=('shop', 'wall', '', 'wall'), size=0.85, air=1.4)
arcade(((71, -17.5), (99.1, -17.5)), ((71, -33.9), (99.1, -33.9)), [(10, 'clothes', 'WEEKEND', 0x3f4a66), (9, 'books', 'RAAMATUD', 0x8d3f4e), (9, 'beauty', 'SALON+', 0xb0728c)], ends=('shop', ''))
arcade(((57, -9.5), (99.1, -9.5)), ((57, -3), (99.1, -3)), [(9, 'home', 'LILLED', 0x7f9f7a), (8, 'beauty', 'JUUKSUR', 0x7f7fa8), (8, 'phones', 'PARANDUS', 0x5b7fa8), (8, 'toys', 'LEMMIK', 0xcf9a5a), (9, 'cafe', 'PAGAR', 0xb98f6a)], ends=('plain', 'wall'))
H.extra += [[(40, -62), (51.5, -62), (51.5, -40), (40, -40)], [(40, -87.2), (63, -87.2), (63, -84), (40, -84)], [(40, -84), (50, -84), (50, -72), (40, -72)], [(40, -9.5), (49.5, -9.5), (49.5, 0), (40, 0)], [(57, -3), (99.2, -3), (99.2, 0), (57, 0)], [(40, -32), (41, -32), (41, -9.5), (40, -9.5)]]
for a, c, n, look in (((41, -17.5), (41, -9.5), (1, 0), 'posters'), ((41, -9.5), (49.5, -9.5), (0, -1), 'wood'), ((49.5, -9.5), (49.5, 0), (1, 0), 'plain'), ((57, -3), (57, 0), (-1, 0), 'plain'), ((63, -87.2), (63, -84), (1, 0), 'brick')): plainwall(k, Line(a, c, n), look)
l = Line((49.5, -9.5), (57, -9.5), (0, -1)); board(k, l, l.L / 2, 4.95, 'KAUBA LAADIMISALA', 0.42, 0xd9b04a, 0x33343a, 0.0, 0.3, 0.12, 'lit paint', lit=False)
for x in (49.62, 56.88): k.box('lit paint', x - 0.1, x + 0.1, -9.6, -0.3, FL, 3.35, 0xd9b04a, 'b')
for v in (-20, -26, -32, -38, -44, -50, -56, -62, -68, -84): strip(k, (64.6, v), (69.4, v), CL - 0.02, 0.14, 1.7)
for u in (74, 79, 84, 89, 94, 98): strip(k, (u, -77.6), (u, -72.4), CL - 0.02, 0.14, 1.6)
for u in (44, 49, 54, 59, 64.5, 69.5, 74, 79, 84, 89, 94, 98): strip(k, (u, -16.1), (u, -10.9), CL - 0.02, 0.14, 1.6)
strip(k, (51.2, -5), (55.4, -5), CL - 0.02, 0.14, 1.5)
for u, v in ((62.3, -83.4), (71.7, -80), (98.4, -71.6), (98.4, -78.4), (41.7, -10.2), (98.4, -10.1), (98.4, -16.9)): plant(k, u + (0.4 if u < 50 else 1.4 if u < 63 else -0.6 if 71 < u < 72 else -0.2), v, 1.6)
well(box(64.4, -57, 69.6, -37), [6.55, 10.6], 14.3, deep=2.4, names=('SPAA', 'JÕUSAAL', 'KONTORID', 'SAUNAD', 'KOHVIK', 'STUUDIO'), power=4.0)

# ---------------------------------------------------------------- the ramps between the floors
with level(FL, CU), zone('b'):
    b = kit('in'); up = slope((40, 0, FU), (40, -9, FU), (63, 0, FL))
    for (v0, v1), cols, words in (((-72, -62), (0xe3a98d, 0xc58a78), ('II KORRUS', 'KVARTAL')), ((-40, -32), (0xb9c6de, 0x9fb0cc), ('II KORRUS', 'SPAA'))):
        hall(box(40, v0, 63, v1), 'lit pavers', lambda i, j: 0xcdbfae if i % 3 else 0xb79c86, WHITE, 1.5, plane=up, first=True)
        for v, w in ((v0, 1), (v1, -1)):
            l = Line((40, v), (63, v), (0, w)); n = 11; both(l.a, l.b, l.n, CU)
            for i in range(n):
                x0, x1 = l.L * i / n, l.L * (i + 1) / n; q = lambda x: up(40 + x, 0)
                for y0, y1, c in ((0.0, 1.0, cols[1]), (1.0, 2.7, cols[0]), (2.7, 9, WHITE)): P = lambda x, y: l.P(x, 0, min(CU, q(x) + y)); b.face('lit render', [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], c, l.N)
                b.face('lit paint', [l.P(x0, 0.06, q(x0) + 0.92), l.P(x1, 0.06, q(x1) + 0.92), l.P(x1, 0.06, q(x1) + 1.02), l.P(x0, 0.06, q(x0) + 1.02)], STEEL, l.N)
            b.face('lamp', [l.P(0.5, 0.05, up(40.5, 0) + 2.72), l.P(22.5, 0.05, up(62.5, 0) + 2.72), l.P(22.5, 0.05, up(62.5, 0) + 2.78), l.P(0.5, 0.05, up(40.5, 0) + 2.78)], 0xffe8c4, l.N, True)
        l = Line((63, v0), (63, v1), (-1, 0)); inner(b, l, 0, l.L, CL, CU, 'lit render', cols[0], 2.4, ()); letters(b, l, l.L / 2, CL + 0.9, 'TURU TÄNAV', 0.8, 0x5b3f3a, 0.05, 'lit paint', 0, HEAVY)
        l = Line((63, v0), (63, v1), (1, 0)); board(b, l, l.L / 2, CL - 0.78, words[0], 0.44, dim(cols[1], 0.8), 0xfff6e6, 0.0, 0.4, 0.1, 'lit paint')
    for u in (43, 48, 53, 58): strip(b, (u, -38.6), (u, -33.4), CU - 0.02, 0.14, 2.0)
    well(box(43, -71, 60, -63), [9.45, 13.6, 17.6], 21.5, names=('MYFITNESS', 'SPAA', 'JUHU', 'KONTORID', 'TANTSUKOOL', 'ILUSALONG', 'RESTORAN', 'KEEGEL'), power=6.5)

# ---------------------------------------------------------------- the upper floor: from the corner of Riia to Aleksandri
with level(FU, CU), zone('b'):
    U = [p for p in OUT if p[0] < 38.9]; UP = Polygon([(8.3, -100.6), (38.8, -100.6), (38.8, -87.2), (40, -87.2), (40, 0), (0, 0), (0.1, -33.6), (2.5, -33.6), (2.5, -57.7), (0.4, -57.7), (0.4, -82.2), (8.3, -82.2)])
    H.base.append((list(UP.exterior.coords[:-1]), FU, CU))
    hall(unary_union([box(0.4, -82.2, 16, -62), box(16, -72, 40, -62), box(8, -62, 16, -6), box(16, -40, 40, -32), box(0, -14, 8, -6)]), 'lit slabs', lambda i, j: (0xd9cfc4, 0xe0d8cd)[(i + j) % 2] if (i * j) % 9 else 0xb8a7c2, size=1.6)
    Shop([(8.4, -82.2), (23, -82.2), (23, -100.5), (8.4, -100.5)], 'cafe', 'BURGER KING', 0xb5503c, looks=('shop', 'wall', '', ''), size=0.6, gate=4.2, air=1.45)
    arcade(((16, -72), (39.9, -72)), ((16, -82), (39.9, -82)), [(8, 'beauty', 'JOIK', 0x9aa88a), (8, 'toys', 'JUHU', 0xd88a4a), (8, 'phones', 'EUROONICS', 0x4f6f9a)], ends=('shop', 'wall'))
    arcade(((16, -62), (39.9, -62)), ((16, -52), (39.9, -52)), [(12, 'books', 'RAHVA RAAMAT', 0x8d3f4e), (12, 'sport', 'RADEMAR', 0x3f6a9a)], ends=('shop', 'wall'))
    arcade(((16, -40), (39.9, -40)), ((16, -50), (39.9, -50)), [(12, 'clothes', 'DENIM DREAM', 0x3f5478), (12, 'shoes', 'ABC KING', 0xc0564c)], ends=('shop', 'wall'))
    arcade(((16, -32), (39.9, -32)), ((16, -21), (39.9, -21)), [(12, 'home', 'JYSK', 0x44608f), (12, 'toys', 'MÄNGUKOOBAS', 0xc8708a)], ends=('shop', 'wall'))
    Shop([(16, -20.9), (16, -6), (27, -6), (27, -20.9)], 'desk', 'MELIVA', 0x3f8f9a, looks=('shop', 'wall', 'wall', 'wall'))
    arcade(((0.1, -6), (16, -6)), ((0.1, -0.2), (16, -0.2)), [(8, 'cafe', 'JÄÄTIS', 0xc98aa0), (8, 'home', 'LILLED', 0x7f9f7a)], ends=('', 'wall'))
    Shop([(8, -57.7), (8, -61.9), (0.5, -61.9), (0.5, -57.7)], 'food', 'R-KIOSK', 0x3f64a8, looks=('shop', 'shop', '', 'wall'))
    arcade(((8, -33.7), (8, -57.6)), ((2.6, -33.7), (2.6, -57.6)), [(12, 'pharmacy', 'BENU', 0x5a9a5f), (12, 'beauty', 'TOKUMARU', 0xa8434a)], ends=('wall', 'wall'))
    Shop([(8, -14), (8, -33.6), (0.1, -33.6), (0.1, -14)], 'cafe', 'JOYCE', 0x4b4950, looks=('shop', 'wall', '', 'shop'), font='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', size=0.62, air=1.25)
    H.extra += [[(16, -52), (40, -52), (40, -50), (16, -50)], [(23, -100.6), (38.8, -100.6), (38.8, -82), (23, -82)], [(27, -21), (40, -21), (40, 0), (27, 0)], [(16, -6), (27, -6), (27, 0), (16, 0)]]
    plainwall(b, Line((16, -52), (16, -50), (-1, 0)), 'wood')
    for v in (-79, -75, -66): strip(b, (2.6, v), (13.8, v), CU - 0.02, 0.14, 2.0)
    for u in (18, 23, 28, 33, 38): strip(b, (u, -70.4), (u, -63.6), CU - 0.02, 0.14, 1.7); strip(b, (u, -38.6), (u, -33.4), CU - 0.02, 0.14, 1.6)
    for v in (-59, -54, -49, -44, -39, -34, -29, -24, -19, -13, -8): strip(b, (9.6, v), (14.4, v), CU - 0.02, 0.14, 1.6)
    strip(b, (3, -11.8), (3, -8.2), CU - 0.02, 0.14, 1.5); ring(b, 11.6, -77, CU - 0.9, 1.7)
    b.lathe('lit render', 11.8, -76.8, [(1.3, FU), (1.3, FU + 0.45), (1.15, FU + 0.5), (0.0, FU + 0.5)], 0xe6e0d6, 14); post(11.8, -76.8, 1.0, 1.0, FU + 3.0); leaves(b, 11.8, -76.8, FU + 0.4, 2.6, 26); b.tube('lit wood', [(11.8, -76.8, FU + 0.4), (11.8, -76.8, FU + 1.8)], 0.07, OAK2, 6)
    for u, v in ((1.1, -62.7), (15.2, -73.0), (8.7, -14.8), (0.8, -13.3), (15.3, -6.7), (15.3, -31.3), (15.3, -40.7), (15.3, -62.6)): plant(b, u, v, 1.7) if u < 15 else None

# the map's ground: dug out under the lower floor, raised to just under the upper one
H.dig = [(box(40.4, -86.9, 99, -84), 1.1), (box(40.4, -84.2, 98.9, -2.9), 1.05), (UP.buffer(-0.4, join_style=2), 4.3), (UP.difference(box(36.8, -101, 41, 1)).buffer(-3, join_style=2), 4.3, True)]
H.dig[0] = (box(60.5, -86.9, 99, -83), 1.1)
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
letters(s, alek, alek.at(0, -23), 7.98 + 0.25, 'JOYCE', 0.7, 0xf4f1ec, 0.1, 'lamp', 0, '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', True); letters(s, alek, alek.at(0, -10), 9.02, 'kvartal', 0.34, 0xf4f1ec, 2.83, 'paint', 0.03, SEMI)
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

finish(ground=None, zones={'a': (75, -45, 4, 50), 'b': (24, -48, 7, 58)}, power=1.15, free=H.hide)
