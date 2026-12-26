"""Tasku (Turu 2), the shopping centre on the corner of Turu and Riia, open to drive through (halls.py): in from Turu, from the corner by the
bus station, from Soola or from the front of the curve by the glass tower, along the way between the shops and round the escalators under
the skylight. Measured on the Land Board's 3D houses, its slanted air photos and street photographs; none of them is in the repository.
u: along Turu from Soola's corner to Riia's; v: into the house. Run: /tmp/bv/bin/python tools/tartu/blender/tasku.py"""
from halls import *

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
way = hall(box(0, 20, 74, 32).intersection(P)); hall(box(6.2, 0, 14, 20)); hall(box(53, 0, 61.4, 20)); hall(box(40.4, 32, 48.4, 61).intersection(P)); hall(box(73.8, 0, 90, 90).intersection(P), size=1.6)
Shop([(6.2, 19.8), (6.2, 0.6), (0.4, 0.6), (0.4, 19.8)], 'cafe', 'KFC', 0xb8323a, looks=('shop', '', '', 'plain'), gate=9)
arcade(((14, 20), (53, 20)), ((14, 0.4), (53, 0.4)), [(11, 'clothes', 'NEW YORKER', 0x2f2f33), (8, 'clothes', 'MOHITO', 0x57504d), (9, 'shoes', 'CCC', 0xd98a3d), (11, 'clothes', 'MANGO', 0x8a7b6a)], ends=('plain', 'plain'), back='')
Shop([(61.4, 20), (73.8, 20), (73.8, 0.5), (61.4, 0.5)], 'books', 'RAHVA RAAMAT', 0x2f5d73, looks=('shop', 'plain', '', 'plain'))
Shop([(40.4, 32), (0.5, 32), (0.5, 51.6), (40.4, 51.4)], 'grocery', 'RIMI', 0xc23b36, looks=('shop', 'wall', 'wall', 'plain'), size=0.6, font=HEAVY, gate=8)
arcade(((73.8, 32), (48.4, 32)), ((73.8, 48), (48.4, 48)), [(9, 'phones', 'KLICK', 0x3f7a4f), (8.4, 'clothes', 'GANT', 0x24364f), (8, 'toys', 'JUKU', 0xe0a13c)], ends=('plain', 'plain'))
Shop([(48.4, 60.2), (48.4, 48), (54.6, 48), (54.6, 60.2)], 'dark', '', 0x4b4950, looks=('posters', '', '', ''))
Shop([(73.8, 63), (73.8, 48), (62, 48), (62, 63)], 'cafe', 'gustav', 0x6b4a3a, looks=('shop', 'wall', 'wall', 'wall'))
Shop([(73.8, 84.5), (73.8, 63), (65.6, 64.4), (63.2, 82.8)], 'clothes', 'GUESS', 0x3a3a3e, looks=('shop', '', 'wall', ''))
well(box(24, 21.6, 50, 30.4), (5.5, 10.3, 15.1), 20.2, names=('gardest', 'TAKKO', 'GOLDTIME', 'GIVEN', 'Sportland', 'norman optika', 'APOLLO KINO', 'Lido'))
k = kit('in')
escalator(k, (27.5, 25.2), (40.5, 25.2), H.floor, 5.62); escalator(k, (40.5, 26.8), (27.5, 26.8), H.floor, 5.62)
for u in (4, 10.1, 18, 57.2, 66): strip(k, (u, 21), (u, 31))
for v in (3.5, 8.5, 13.5): strip(k, (7, v), (13.2, v)); strip(k, (54, v), (60.6, v))
for v in (36, 41, 46, 51, 56): strip(k, (41.2, v), (47.6, v))
for v in np.arange(4, 80, 5): strip(k, (75, v), (min(86, 87 - abs(v - 25) * 0.07), v))
for u, v in ((22.6, 20.4), (22.6, 31.6), (51.4, 20.4), (51.4, 31.6), (73.4, 31.6), (73.4, 20.4)): column(k, u, v, 0.32)
for u, v, w in ((17.5, 26, (0, 1)), (63.5, 26, (0, 1))): bench(k, u, v, w, 2.6); plant(k, u, v + 2.2); plant(k, u, v - 2.2)
for u, v in ((85.2, 10), (85.6, 14.5), (85.8, 19), (85.8, 23.5), (83.6, 52), (83.0, 56.5), (82.4, 61)): cafe(k, u, v, SEATS[int(v) % 6]); plant(k, u + 1.3, v + 2.2, 1.7)
for v in (52, 58, 68): sofa(k, 76.0, v, (0, 1), 2.4, SEATS[int(v) % 6])
plant(k, 86.8, 28.5, 2.1); plant(k, 86.0, 47.5, 2.1)
ring(k, 80.5, 26, 4.2, 1.7); ring(k, 80.5, 14, 4.2, 1.2); ring(k, 80.5, 40, 4.2, 1.2)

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
finish(free=H.poly)
