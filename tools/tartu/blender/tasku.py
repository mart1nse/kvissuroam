"""Tasku (Turu 2), the shopping centre on the corner of Turu and Riia, open to drive through (halls.py): in from Turu, from the corner by the
bus station, from Soola or from the front of the curve by the glass tower, along the way between the shops and round the escalators under
the skylight. Its inside (27 Dec 2026) is laid out after the centre's own floor plan and photographs: the wide hall with bent sides under a
gallery with wires and a wooden rail, bare concrete columns, white stone with black lines, the way along the curve between two rows of shops,
the escalators at the hall's far end, a counter with red booths. Its shops stand in their real shape, which one is where is made up; the ways
from Turu are shops there, opened for the cars. Measured on the Land Board's 3D houses, its slanted air photos and street photographs; none of them is in the repository.
u: along Turu from Soola's corner to Riia's; v: into the house. Run: /tmp/bv/bin/python tools/tartu/blender/tasku.py"""
from real import *

STONE, SILVER, NAVY = 0xcbb9a0, 0xd9dcdf, 0x27405f
OUT = [(0, 0), (37, 0), (63.7, 0), (70.9, 0.1), (80.9, 0.3), (84.3, 1.5), (86.4, 4.0), (88.1, 9.3), (88.9, 20.6), (88.6, 33.5), (87.2, 48.3), (85.0, 63.1), (82.3, 76.3), (80.4, 85.7),
       (62.7, 83.0), (65.2, 64.1), (55.2, 63.1), (55.2, 60.5), (48.9, 60.8), (39.3, 60.5), (37.9, 57.8), (37.8, 51.9), (11.5, 52.3), (0, 52.3)]
begin('tasku', (1922.6, 3138.4), (1877.8, 3093.1), OUT, 0.75, 5.0, 4.4, 23.8)
TOP, MID_, SIDE = 23.8, 12.8, 20.1
P = H.poly
turu, turu2, soola, river, yard = front(20, 0), front(50, 0), front(0, 20), front(5, 52.3), front(44, 60.6)
curve = [l for l in H.G if min(l.a[0], l.b[0]) > 70 and l.n[0] > 0.1 or (l.L < 12 and min(l.a[0], l.b[0]) > 69 and abs(l.n[1]) > 0.7 and l.a[1] < 2 and l.b[1] < 2)]
for name, at, w, far in (('Turu by Riia', (57, 0), 7.0, 2.6), ('Turu by Soola', (10, 0), 6.4, 3.2), ('Soola', (0, 24.4), 7.2, 4.6), ('the curve', (87.9, 41), 7.4, 2.6), ('the yard', (44.2, 60.6), 6.4, 2.6)): door(name, at, w, far)

# ---------------------------------------------------------------- the ways and the shops
LOBE = Polygon([(26, 22.4), (37, 18.2), (50, 18.7), (66, 20.0), (73.4, 15.6), (73.8, 36.4), (48.5, 40.6), (40.3, 41.2), (26, 39.8)])
MARBLE = mixtone(0xf3f0ea, 0xefece6, 0xf6f3ee, 0xf1eee7); AISLE = 82.2
for q in (LOBE, box(0, 20.3, 26, 28.6), box(6.2, 0, 14, 20.4), box(53.4, 0, 60.8, 20.4), box(40.4, 41, 48.4, 61), box(73.3, 0, 90, 90)): hall(q.intersection(P), 'lit slabs', MARBLE, CHALK, size=1.2)
looks(MOHITO='black', KFC=0xb8323a, CCC='white', KLICK=0x3f7a4f, GUESS='black', gustav='wood', RIMI=0xc23b36, JUKU='white', GANT='white')
Shop([(6.2, 20.2), (6.2, 0.6), (0.4, 0.6), (0.4, 20.2)], 'cafe', 'KFC', 0xb8323a, looks=('shop', '', '', 'plain'), gate=9)
Shop([(14, 20.3), (26, 22.4), (26, 0.4), (14, 0.4)], 'clothes', 'NEW YORKER', INKY, looks=('shop', 'wall', '', 'plain'))
Shop([(26, 22.4), (37, 18.2), (37, 0.4), (26, 0.4)], 'clothes', 'MOHITO', INKY, looks=('shop', 'wall', '', 'wall'), gate=4)
Shop([(37, 18.2), (45, 18.5), (45, 0.4), (37, 0.4)], 'shoes', 'CCC', 0xd98a3d, looks=('shop', 'wall', '', 'wall'))
Shop([(45, 18.5), (53.4, 18.97), (53.4, 0.4), (45, 0.4)], 'clothes', 'MANGO', INKY, looks=('shop', 'plain', '', 'wall'))
Shop([(60.8, 19.57), (66, 20.0), (66, 0.5), (60.8, 0.5)], 'beauty', 'GOLDTIME', INKY, looks=('shop', 'wall', '', 'plain'))
Shop([(66, 20.0), (73.4, 15.6), (73.4, 0.5), (66, 0.5)], 'books', 'RAHVA RAAMAT', 0x2f5d73, looks=('shop', 'shop', '', 'wall'))
Shop([(26, 28.6), (0.5, 28.6), (0.5, 51.6), (26, 51.4)], 'grocery', 'RIMI', 0xc23b36, looks=('shop', 'wall', 'wall', 'shop'), size=0.6, font=HEAVY, gate=16)
Shop([(40.3, 41.2), (26, 39.8), (26, 51.4), (40.3, 51.4)], 'phones', 'KLICK', 0x3f7a4f, looks=('shop', 'wall', 'wall', 'plain'))
Shop([(61, 38.53), (48.5, 40.6), (48.5, 52), (61, 52)], 'toys', 'JUKU', 0xe0a13c, looks=('shop', 'plain', 'wall', 'wall'))
Shop([(73.8, 36.4), (61, 38.53), (61, 52), (73.8, 52)], 'clothes', 'GANT', 0x24364f, looks=('shop', 'wall', 'wall', 'shop'))
Shop([(48.4, 60.2), (48.4, 52.1), (54.6, 52.1), (54.6, 60.2)], 'dark', '', 0x4b4950, looks=('posters', '', '', ''))
Shop([(73.8, 63), (73.8, 52.1), (62, 52.1), (62, 63)], 'cafe', 'gustav', 0x6b4a3a, looks=('shop', 'wall', 'wall', 'wall'))
Shop([(73.8, 84.5), (73.8, 63), (65.6, 64.4), (63.2, 82.8)], 'clothes', 'GUESS', INKY, looks=('shop', '', 'wall', ''))
for v0, v1, u, kind, name in ((13.2, 21.4, 88.1, 'beauty', 'Tallinnfilm'), (21.4, 29.2, 88.3, 'phones', 'elisa'), (29.2, 36.8, 88.0, 'home', 'Sinsay'), (45.6, 53.5, 86.2, 'shoes', 'ABC KING'), (53.5, 61.5, 85.0, 'pharmacy', 'BENU')):
    Shop([(AISLE, v0), (AISLE, v1), (u, v1), (u, v0)], kind, name, INKY, looks=('shop', 'plain' if v1 in (36.8, 61.5) else 'wall', '', 'plain' if v0 in (13.2, 45.6) else 'wall'), air=1.2)
k = kit('in'); HOLE = Polygon([(29.2, 24.8), (37.6, 21.9), (50, 22.3), (65.5, 23.3), (71.2, 20.4), (72.6, 24), (71.6, 32.8), (48, 36.8), (41, 37.4), (29.2, 36.2)])
atrium(HOLE, (5.6,), 9.9, deep=5.2, fronts=[('dpäike', 0xd9b98a, 0xfff2b8), ('ZARA', CHALK, INKY), ('TAKKO', 0xc23b36, 0xfff6e6), ('Sportland', INKY, 0xfff6e6), ('norman optika', INKY, 0xfff6e6), ('APOLLO', INKY, 0xf0a040), ('Lido', 0x8a5a38, 0xfff6e6), ('GIVEN', CHALK, INKY)] * 2)
for v, y0 in ((29.4, 0), (31.4, 1)): escalator(k, *(((43.4, v), (30.2, v), H.floor, 5.62) if y0 else ((43.4, v), (30.2, v), H.floor, 5.62)), col=0x55585e)
for u, v in ((33.5, 21.6), (40.6, 20.2), (48.6, 20.7), (64.6, 21.6), (28.4, 38.2), (37.4, 39.2), (51.5, 38.0), (58.6, 36.8), (66.0, 35.6), (72.4, 34.4)): drum(k, u, v, 0.36)
for u, v in ((56.2, 29.6), (47.2, 34.2), (50.5, 24.6)): drum(k, u, v, 0.36, 9.9, collar=6.6)
roundbench(k, 56.2, 29.6); f = H.floor
def booths(u0, v0, u1, v1):
    """The counter with its red booths: low walls of grey boards about them, tables between the benches, the lit menu over the counter at the end."""
    l, m = Line((u0, v0), (u1, v0), (0, -1)), Line((u0, v1), (u1, v1), (0, 1))
    for w in (l, m): w.block(k, 'lit boards', 0, w.L - 1.6, -0.1, 0.0, f, f + 1.05, 0x8b7f76, 'b'); w.block(k, 'lit paint', 0, w.L - 1.6, -0.12, 0.02, f + 1.05, f + 1.09, INKY, 'b')
    for v, c in ((v0 + 0.5, 0xb8323a), (v1 - 0.64, 0x9da35a)):
        for i in range(4):
            u = u0 + 0.35 + i * 1.75; k.box('lit paint', u, u + 0.5, v - 0.38, v + 0.55, f, f + 0.45, c); k.box('lit paint', u - 0.02, u + 0.1, v - 0.38, v + 0.55, f + 0.45, f + 1.0, c)
            if i < 3: k.box('lit wood', u + 0.75, u + 1.35, v - 0.36, v + 0.5, f + 0.72, f + 0.76, 0xd9b98a, ''); k.box('lit metal', u + 1.0, u + 1.08, v, v + 0.08, f, f + 0.72, INKY)
    e = Line((u1, v1), (u1, v0), (-1, 0)); e.block(k, 'lit boards', 0.5, e.L - 0.5, 0.2, 0.9, f, f + 1.05, 0xd9b98a, 'b'); e.block(k, 'lit paint', 0.4, e.L - 0.4, 0.15, 0.95, f + 1.05, f + 1.1, CHALK, 'b')
    e.block(k, 'lit paint', 0, e.L, -0.35, -0.2, f, f + 2.7, 0xb8323a, 'b'); back = Line(e.b, e.a, (1, 0)); board(k, back, back.L / 2, f + 1.7, 'BURGER', 0.5, 0xb8323a, 0xfff6e6, 0.36, 0.3, 0.06, 'lit paint')
    for i in range(4): e.sheet(k, 'lamp', 0.35 + i * (e.L - 0.7) / 4, 0.25 + (i + 1) * (e.L - 0.7) / 4, f + 1.8, f + 2.5, rnd.choice((0xf0c8a4, 0xe9b0a0, 0xf3e3b3)), -0.18, True)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.3, (v1 - v0) / 2, f + 2.7)
booths(61.2, 26.6, 68.6, 30.6)
for u in np.arange(28, 73, 5.4): spots(k, box(u - 1.6, 18.5, u + 1.6, 41).intersection(LOBE).difference(HOLE.buffer(0.4)), 1.9, 1.5)
for q in (box(1, 20.6, 25, 28.4), box(6.4, 0.6, 13.8, 20), box(53.6, 0.6, 60.6, 19), box(40.6, 42, 48.2, 60.6), box(74, 0.8, 82, 84), box(82.4, 0.8, 90, 13), box(82.4, 37, 89, 45.4), box(80, 62, 90, 84)): spots(k, q.intersection(P), 2.7, 2.6)
for v in (3, 9): cafe(k, 85.0, v, SEATS[v % 6]); tree(k, 86.6, v + 3.0, 1.9, 0.7, 0.4)
for u, v in ((80.4, 66), (79.4, 73)): sofa(k, u - 0.6, v, (0, 1), 2.4, SEATS[int(v) % 6]); tree(k, u, v + 3.2, 1.8, 0.7, 0.5)
tree(k, 29.4, 34.6, 2.6, 1.5, 0.0, 240, 0xb0a99e, 0.34, 0.9, 1.1); tree(k, 69.2, 20.2, 2.6, 1.5, 0.0, 240, 0xb0a99e, 0.34, 0.9, 1.1)
for u, v, w in ((19.5, 27.8, (1, 0)), (77.6, 57.5, (0, 1))): slatbench(k, u, v, w, 2.2, col=0x5d3f30)
inlay([((26, 24), (53, 34)), ((53, 34), (75, 22)), ((37, 40), (60, 19)), ((44, 18), (73, 36)), ((26, 36), (53, 24.5)), ((53, 24.5), (82, 31)), ((60, 19), (78, 8)), ((74, 36), (82, 52)), ((82, 40), (74, 60)), ((74, 62), (82, 80)), ((0, 22), (26, 27)), ((44, 41), (47, 61)), ((55, 0), (59, 19)), ((8, 0), (12, 21)), ((82, 6), (74, 14))], 0.1)

# ---------------------------------------------------------------- outside: glass below, stone panels and blue glass over it
s = kit('shell'); band = 4.75
for l in H.G:
    if l in (river,) or l.n[1] > 0.5 or (l.n[0] < -0.5 and l is not soola and l.a[1] > 50):        # (to the yard: plain pale walls, their base darker)
        ds = [d for d in H.doors if d['line'] is l]
        if ds: d = ds[0]; a, b = d['s'] - 3.2 - 1.6, d['s'] + 3.2 + 1.6; a, b = max(0, a), min(l.L, b); glassfront(l, a, b, band); [skin(l, 'concrete', p, q, 0.2, band, STONE) for p, q in ((0, a), (b, l.L)) if q - p > 0.05]
        else: skin(l, 'concrete', 0, l.L, 0.2, band, dim(STONE, 0.95))
    else: glassfront(l, 0, l.L, band, stone=[(l.at(0, 45), l.at(0, 51.9))] if l is soola and l.at(0, 45) < l.at(0, 51.9) else [(l.at(0, 51.9), l.at(0, 45))] if l is soola else ())
q0, q1 = sorted((soola.at(0, 45), soola.at(0, 51.9))); skin(soola, 'concrete', q0, q1, 0, band, STONE); soola.block(s, 'paint', q0 + 1.2, q1 - 1.2, 0.02, 0.06, 0.4, 3.5, 0x55585e)
panel = lambda l, a, b, y0, y1, col=STONE: [skin(l, 'concrete', a, b, y0, y1, col, step=4.8, rows=np.arange(y0 + 1.35, y1, 1.35), vary=0.045)]
def joints(l, a, b, y0, y1):
    for y in np.arange(y0 + 2.7, y1 - 0.4, 2.7): l.sheet(s, 'paint', a, b, y - 0.02, y + 0.02, 0x8f806c, 0.012)
    for q in np.arange(a + 4.8, b - 0.5, 4.8): l.sheet(s, 'paint', q - 0.02, q + 0.02, y0, y1, 0x8f806c, 0.012)
panel(turu, 0, turu.L, band, MID_); joints(turu, 0, turu.L, band, MID_)
lo, hi = sorted((soola.at(0, 0), soola.at(0, 43))); panel(soola, lo, hi, band, MID_); joints(soola, lo, hi, band, MID_)
lo2, hi2 = sorted((soola.at(0, 43), soola.at(0, 52.3))); panel(soola, lo2, hi2, band, SIDE + 0.5); joints(soola, lo2, hi2, band, SIDE + 0.5)
for l in H.F:
    if l is H.F[H.G.index(turu)] or l is H.F[H.G.index(soola)]: continue
    if l.n[1] > 0.5 or (l.n[0] < -0.5 and l.a[1] > 50): y = SIDE if min(l.a[0], l.b[0]) < 5 else TOP; panel(l, 0, l.L, band, y + 0.4, dim(STONE, 1.05)); continue
    curtain(l, 0, l.L, band, TOP + 0.5, 'novira', 1.5, 3.6, 0xc4cfde, base=band)
    if l is not turu2: l.block(s, 'metal', 0, l.L, 0.0, 0.16, TOP + 0.3, TOP + 0.62, 0xe3e5e8, 'iaz')
# the storeys over Turu's and Soola's stone: set back behind the terrace on the corner, blue glass
diag, back, inner_ = Line((37, 0), (17, 6.1), (-1, -3)), Line((17, 6.1), (17, 14), (-1, 0)), Line((17, 14), (0, 14), (0, -1))
for l, y in ((diag, TOP), (back, TOP), (inner_, SIDE)): curtain(l, 0, l.L, MID_, y + 0.4, 'novira', 1.5, 3.6, 0xb6c4d6)
a, b = sorted((soola.at(0, 14), soola.at(0, 43))); curtain(soola, a, b, MID_, SIDE + 0.4, 'novira', 1.5, 3.6, 0xb6c4d6)
edge = Line((5, 14), (5, 52.1), (-1, 0)); skin(edge, 'metal', 0, edge.L, SIDE, TOP + 0.4, 0x8f959c)
main = Polygon([(37, 0), *OUT[2:-1], (5, 52.3), (5, 14), (17, 14), (17, 6.1)])
ROOF = 0x77787c
roof(main, TOP, TOP + 0.5, ROOF, 0xc8ccd0, wallcol=0x9a9da2); roof([(0, 14), (5, 14), (5, 52.3), (0, 52.3)], SIDE, SIDE + 0.5, ROOF, 0xc8ccd0); T = [(0, 0), (37, 0), (17, 6.1), (17, 14), (0, 14)]; roof(T, MID_, MID_ + 0.5, 0xa9a49c, SILVER)
for l in (diag, back, inner_): both(l.a, l.b, l.n, roof_at(*l.p(l.L / 2, -0.8)), MID_ + 0.3)
both(edge.a, edge.b, edge.n, TOP, SIDE + 0.3)
# the round brick wall on the terrace and the white steel frame over it
n, cu, cv, r = 26, 8.6, 6.9, 4.9
for i in range(n):
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f = lambda t, y, q=r: (cu + q * math.cos(t), cv + q * math.sin(t), y); N = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
    s.face('brick', [f(a, MID_), f(b, MID_), f(b, 16.8), f(a, 16.8)], 0xa5523f, N); s.face('metal', [f(a, 16.8), f(b, 16.8), f(b, 16.8, 0.01), f(a, 16.8, 0.01)], 0x55585c, (0, 0, 1))
    wall(f(a, 0)[:2], f(b, 0)[:2], N[:2], 16.8, MID_ + 0.3)
H.roofs.append(dict(p=[(cu + r * math.cos(2 * math.pi * i / 16), cv + r * math.sin(2 * math.pi * i / 16)) for i in range(16)], y=16.8))
W = 0xe9ebee
for p, q in (((0.3, 0.3), (31, 0.3)), ((0.3, 0.3), (0.3, 13.6)), ((0.3, 13.6), (17, 13.6)), ((16.6, 0.3), (16.6, 13.6)), ((31, 0.3), (17, 5.6)), ((8.5, 0.3), (8.5, 13.6))): s.bar('metal', (*p, 19.4), (*q, 19.4), 0.28, 0.4, W); s.bar('metal', (*p, 18.3), (*q, 18.3), 0.14, 0.14, W)
for p in ((0.3, 0.3), (8.5, 0.3), (16.6, 0.3), (24, 0.3), (31, 0.3), (0.3, 13.6)): s.bar('metal', (*p, MID_), (*p, 19.4), 0.24, 0.24, W)
for u in np.arange(0.3, 30.5, 2.05): s.bar('metal', (u, 0.3, 18.3), (u + 1.02, 0.3, 19.3), 0.09, 0.09, W); s.bar('metal', (u + 1.02, 0.3, 19.3), (u + 2.05, 0.3, 18.3), 0.09, 0.09, W)
# the pylon of pale slabs between Turu's glass and the curve
s.box('concrete', 63.9, 70.7, -3.8, 0.4, 0, 27.0, 0xe9e6df, 'b'); s.box('metal', 63.8, 70.8, -3.9, 0.5, 27.0, 27.2, 0xc8ccd0, 'b')
for y in np.arange(3.0, 27, 3.0): [s.box('paint', 63.88, 70.72, -3.82, 0.4, y - 0.02, y + 0.02, 0xb9b4aa, 'nbt')]
both((63.9, 0), (63.9, -3.8), (-1, 0), 27); both((63.9, -3.8), (70.7, -3.8), (0, -1), 27); both((70.7, -3.8), (70.7, 0), (1, 0), 27); H.roofs.append(dict(p=[(63.9, -3.8), (70.7, -3.8), (70.7, 0.4), (63.9, 0.4)], y=27.2))
pylon = Line((63.9, -3.8), (70.7, -3.8), (0, -1))           # (its picture to Turu: a band of warm colours, as the cinema's)
for i, c in enumerate((0xd9523f, 0xe27a4a, 0xeba25c, 0xf0c27a)): pylon.sheet(s, 'lamp', 0.9, pylon.L - 0.9, 21.4 - i * 3.6, 25.0 - i * 3.6, c, 0.06)
letters(s, pylon, pylon.L / 2, 17.0, 'KINO', 1.5, 0xfff6ea, 0.09, 'lamp', 0, HEAVY); letters(s, pylon, pylon.L / 2, 13.4, 'tasku', 1.3, 0xfff6ea, 0.09, 'lamp', 0, BOLD)
# the canopy along Turu and round into Soola, on its ties
canopy(turu, 0, turu.L, 2.3, band, 0.22, 0xf1f1ef, ties=6); canopy(turu2, 0, turu2.L, 2.3, band, 0.22, 0xf1f1ef); canopy(soola, *sorted((soola.at(0, 0), soola.at(0, 45))), 2.0, band, 0.22, 0xf1f1ef, ties=6)
# names: the shops' in silver letters on Turu's stone, the house's own on the roof
rows = [(10.8, ['MANGO', 'NEW YORKER', 'GUESS']), (8.6, ['Rahva Raamat', 'gardest', 'CCC']), (6.4, ['GOLDTIME', 'KLICK', 'MOHITO'])]
at = lambda u: turu.at(u, 0)
for y, names in rows:
    u = 35.0
    for t in names: h = 1.05 if len(t) < 9 else 0.85; w = width(t, h); letters(s, turu, at(u - w / 2), y, t, h, 0xfafbfc, 0.05, 'paint', 0.16, HEAVY, side=0x6f655a); u -= w + 1.6
letters(s, turu, at(5.2), 9.6, 'RIMI', 1.3, 0xe0403a, 0.05, 'lamp', 0.12, HEAVY); at2 = lambda v: soola.at(0, v)
letters(s, soola, at2(5.5), 10.2, 'KFC', 1.3, 0xd23c40, 0.05, 'lamp', 0.14, HEAVY); letters(s, soola, at2(47.6), 18.2, 'APOLLO', 1.0, 0xf08a3c, 0.05, 'lamp', 0.14, HEAVY)
soola.block(s, 'paint', at2(47.6) - 2.3, at2(47.6) + 2.3, 0.02, 0.18, 10.4, 16.8, 0x3a3340, 'i')
for i, c in enumerate((0xe7a0b8, 0xb59ad6, 0x7f8fcf, 0x4c5a96)): soola.sheet(s, 'lamp', at2(47.6) - 2.1, at2(47.6) + 2.1, 15.1 - i * 1.5, 16.6 - i * 1.5, c, 0.2)
letters(s, soola, at2(47.6), 14.6, 'KINO', 1.1, 0xfff2e0, 0.22, 'lamp', 0, HEAVY)
sign_ = Line((88.6, 26), (88.6, 8), (1, 0)); letters(s, sign_, 9, TOP + 1.2, 'tasku', 2.9, 0xbfe9ee, -1.4, 'paint', 0.3, BOLD, back=0x9fc9ce)
for q in (3.4, 9, 14.6): s.bar('paint', sign_.P(q, -1.7, TOP), sign_.P(q, -1.7, TOP + 3.9), 0.12, 0.12, STEEL)
s.bar('paint', sign_.P(2.6, -1.7, TOP + 1.05), sign_.P(15.4, -1.7, TOP + 1.05), 0.14, 0.14, STEEL)
# what stands on the roof
plantroom(8, 17, 33, 43, TOP, 1.3, 0x86898e); letters(s, Line((8, 17), (8, 43), (-1, 0)), 13, TOP + 0.2, 'tasku', 0.9, 0xbfe9ee, 0.05, 'paint', 0.1)
for u in (11, 15.5): [s.box('metal', u, u + 2.6, v, v + 2.6, TOP + 1.3, TOP + 2.7, 0xb9bec3) for v in (20, 24, 28, 32)]
for v in (36.5, 38.3, 40.1, 42): s.box('metal', 38, 58, v, v + 1.1, TOP + 0.5, TOP + 1.5, 0xc9cfd6)
for u in (40, 46, 52, 57): s.box('metal', u, u + 1.2, 34, 46, TOP + 0.4, TOP + 1.3, 0xbfc6cd)
glass = box(23.4, 20.8, 50.6, 31.2); skylight([(23.4, 20.8), (50.6, 20.8), (50.6, 31.2), (23.4, 31.2)], TOP, 1.5)
free_ = main.buffer(-2.2).difference(unary_union([glass.buffer(0.8), box(7, 16, 34, 44), box(37, 33, 60, 47)])); panels(free_.intersection(box(36, 1, 90, 20)), TOP); panels(free_.intersection(box(61, 22, 90, 62)), TOP); panels(free_.intersection(box(64, 64, 90, 84)), TOP)
print('laid', len(H.shops), 'shops')
# (the old stair tower in the yard and the old pylon are the survey's, and go with its walls)
H.hide = unary_union([H.poly.buffer(0.7, join_style=2), box(63.2, -4.5, 71.8, 0.6), box(31, 51, 40, 59.5)]).buffer(0.01)
H.bright, H.small, H.dots, H.ways = 0.44, 2, 1536, 16
finish(power=1.3, free=H.poly)
