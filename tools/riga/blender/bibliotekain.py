"""The National Library of Latvia from inside: in by the entrance under the overhanging corner, past the desk, under the atrium that goes up through eight floors to the light in the roof,
round the wall of books that stands in it, and out to the terrace by the river. The entrance, the river front's tall glass and the atrium's height are the real house's; no plan of
its ground floor was found, so the desk, the reading tables, the exhibition and the cafe stand where they were guessed. One of the two turning doors stands open here as a wide one, and so
does the glass of one bay by the terrace, or no car would come in.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/bibliotekain.py"""
from inside import *

F0, C0, TOP = 5.5, 10.2, 40.0; PALE, WARMW, STEELC, SAGE = 0xeeece6, 0xd9b48a, 0xc6cdd0, 0xb9cdc2; BOOKS = (0x8d5b52, 0x55708f, 0xcfa85d, 0x6e8c6c, 0xe2d8c6, 0x7b5f86, 0xc0705a, 0x4d5a72, 0xd99aa0, 0x9fb7cf)
LOBBY, MAIN = box(-59.4, -26.4, -40.0, -9.0), box(-40.0, -22.2, 62.0, 14.0); WELL = box(-8.0, -11.0, 28.0, 6.0); BAY = 34.77
start('biblioteka', (-119.0, 1170.0), 46.327, list(LOBBY.union(MAIN).exterior.coords[:-1]), F0, C0, 43.0, sun=230); k = kit('in')
inn = way('entrance', (-59.4, -19.3), 2.6, 0.6, 1.0, head=2.8, col=0xd9d3c6, g=5.5, seen=0.4, out=1.2)
bay = way('terrace', (BAY, -22.2), 2.6, 0.6, 2.7, head=4.0, col=0xaebcb8, g=4.93, seen=0.4, out=0.05)

# ---------------------------------------------------------------- floor, ceiling, walls of glass to the river
road = unary_union([box(-59.4, -20.8, -40, -17.8), box(-42, -19.6, 36.3, -14.6), box(33.3, -22.2, 36.3, 12), box(-14, 7.6, 36.3, 10.6), box(-14, -19.6, -11, 10.6)])
for g in H.poly.difference(road).geoms: hall(g, 'lit slabs', cells(1.6, (0xd9d7d0, 0xcfccc6)), 0xf4f2ec, 1.6)
hall(road, 'lit slabs', cells(1.6, (0xb9c3c6, 0xb0babf)), 0xe8cfa9, 1.6, cpart='lit boards')     # (the ways: grey stone, boards of pale wood over them)
SLOT = [18.4 + 3.747 * i for i in range(12)]; WINS = [(s + 1.37, -22.2, 2.7, 5.9, 9.6, dict(rise=0.0, lights=2, plain=True, deep=0.35, power=2.6)) for s in SLOT if s + 2.8 < 62 and abs(s + 1.37 - BAY) > 1.5]
WINS += [(-37.4 + 5.0 * i, -22.2, 4.4, 5.8, 9.8, dict(rise=0.0, lights=4, plain=True, deep=0.3, power=3.0)) for i in range(11)] + [(-55.5 + 5.2 * i, -26.4, 4.6, 5.8, 9.4, dict(rise=0.0, lights=4, plain=True, deep=0.3, power=3.0)) for i in range(3)]
WINS += [(-59.4, v, 1.5, 5.8, 8.2, dict(rise=0.0, lights=1, plain=True, deep=0.3, power=1.5)) for v in (-23.9, -16.6)]
walls_(k, WINS, C0, 'lit render', PALE, base=(0.5, 'lit slabs', 0xa9b0b2), holes=[((-59.4, -19.3), inn), ((BAY, -22.2), bay)], size=2.2)

# ---------------------------------------------------------------- the atrium: six floors of reading rooms behind glass rails, shelves of books at the back of each
well(WELL, [11.0, 15.8, 20.6, 25.4, 30.2, 35.0], TOP, cols=(WARMW, 0xcfa27a, SAGE, 0xb8c4d6, 0xd8b9a0, WARMW), power=5.0, ribs=2.4)
def spines(l, s0, s1, y0, y1, o, w=1.2, h=0.8):
    """Rows of books behind glass, each patch a handful of spines."""
    n, m = max(1, round((s1 - s0) / w)), max(1, round((y1 - y0) / h)); a, b = (s1 - s0) / n, (y1 - y0) / m; l.sheet(k, 'lit wood', s0 - 0.12, s1 + 0.12, y0 - 0.1, y1 + 0.1, 0xe6d3b4, o)
    for i in range(n):
        for j in range(m):
            x, y, c = s0 + a * i, y0 + b * j, 0.0
            while c < a - 0.12: q = min(a - 0.05, c + a * (0.2 + 0.3 * rnd.random())); l.sheet(k, 'lit render', x + c + 0.02, x + q, y + 0.05, y + b * (0.7 + 0.22 * rnd.random()), dim(rnd.choice(BOOKS), 0.9 + 0.25 * rnd.random()), o + 0.02); c = q
# (the people's bookshelf: a case of glass five floors high, both its sides full)
U0, U1, V0, V1 = 20.6, 22.0, -7.6, 2.6
for x, a, b, n in ((U0, (U0, V0), (U0, V1), (-1, 0)), (U1, (U1, V0), (U1, V1), (1, 0))): l = line(a, b, n); spines(l, 0.3, l.L - 0.3, F0 + 0.5, 32.0, 0.0, 1.35, 1.05); [l.block(k, 'lit wood', 0, l.L, 0, 0.12, F0 + 0.4 + 5.3 * i, F0 + 0.62 + 5.3 * i, 0xf0e4cd, 'i') for i in range(6)]
for v in (V0, V1): k.box('lit wood', U0 - 0.12, U1 + 0.12, v - 0.12, v + 0.12, F0, 32.6, 0xf0e4cd, 'b')
k.box('lit wood', U0 - 0.12, U1 + 0.12, V0, V1, 32.2, 32.6, 0xf0e4cd, 'b'); k.box('lit slabs', U0 - 0.4, U1 + 0.4, V0 - 0.4, V1 + 0.4, F0, F0 + 0.4, 0xa9b0b2, 'b'); post((U0 + U1) / 2, (V0 + V1) / 2, 1.0, 5.4, 33)
for v in (-6, -1.5, 3): H.lamps += [(U0 - 1.6, v, y, 4.0) for y in (9.0, 18.0, 27.0)] + [(U1 + 1.6, v, y, 3.0) for y in (9.0, 18.0, 27.0)]
escalator(k, (-5.5, -8.6), (9.5, -8.6), F0, 11.0, 1.5); escalator(k, (-5.5, -5.9), (9.5, -5.9), F0, 11.0, 1.5)
# (bridges across the atrium between the floors, as the real one has)
for y, u in ((20.6, 2.0), (30.2, 9.0)):
    k.box('lit render', u - 1.1, u + 1.1, -11, 6, y - 0.45, y + 0.12, 0xf4f2ec, '')
    for e in (-1.1, 1.1): kit('near').box('clear', u + e - 0.02, u + e + 0.02, -11, 6, y + 0.12, y + 1.1, 0x5a6f74, 'bns'); k.box('lit render', u + e - 0.04, u + e + 0.04, -11, 6, y + 1.1, y + 1.17, 0x8d9097, 'ns')
for u, y in ((-3, 27), (3, 23), (13, 29), (9, 19), (15, 21), (-2, 17)): ring(k, u, -2.5, y, 1.3, up=TOP)

# ---------------------------------------------------------------- posts and lamps
for u, v in [(u, -13.2) for u in (-35, -23, -11.6, 0, 10, 20, 40, 50, 59)] + [(u, 7.0) for u in (-35, -23, -11.6, 0, 10, 20, 31.4)]: column(k, u, v, 0.42, 0xf1efea)     # (none where the way turns to the terrace)
for u in np.arange(-57, 61, 6.0): strip(k, (u, -21.0), (u, -15.2), C0 - 0.03, 0.16, 1.9)
for u in np.arange(-36, 61, 8.0): strip(k, (u, 8.2), (u, 13.2), C0 - 0.03, 0.16, 1.8)
for u in (-33, -26, -19, 40, 48, 56): strip(k, (u, -9), (u, 4), C0 - 0.03, 0.16, 1.9)
for v in (-11.5, -24.6): strip(k, (-57, v), (-42, v), C0 - 0.03, 0.16, 1.6)

# ---------------------------------------------------------------- the lobby: the desk, the wardrobe
l = line((-55.5, -11.6), (-45.5, -11.6), (0, -1)); l.block(k, 'lit wood', 0, 10, -0.5, 0.5, F0, F0 + 1.1, WARMW, 'b'); l.block(k, 'lit render', -0.05, 10.05, -0.6, 0.6, F0 + 1.1, F0 + 1.16, 0xffffff, ''); post(-50.5, -11.6, 5.1, 0.65, F0 + 1.4)
w = line((-59.3, -9.05), (-40.1, -9.05), (0, -1)); w.block(k, 'lit wood', 3, 16, 0, 0.08, F0 + 0.5, C0 - 0.6, 0xe2c39c, 'i'); letters(k, w, 9.5, F0 + 2.9, 'BIBLIOTĒKA', 0.8, 0x4d5a5e, 0.1, 'lit paint', 0.05, BOLD)
for u, v in ((-57.6, -25.2), (-57.6, -13.2), (-41.5, -25.2)): plant(k, u, v, 1.9, 0.45)
for u in (-52, -46): bench(k, u, -24.4, (1, 0), 2.6)

# the west rooms: an exhibition of tall panels, round about; reading tables with their lamps along the street side; shelves on the walls
for u, v, c in ((-31, -6.5, 0xd9a49a), (-25.5, -6.5, 0x9fb7cf), (-20, -6.5, 0xd8c08e), (-31, 0.5, 0xb6cbb8), (-25.5, 0.5, 0xc3b2d3), (-20, 0.5, 0xe0b39b)):
    k.box('lit render', u - 1.7, u + 1.7, v - 0.14, v + 0.14, F0, F0 + 2.7, 0xf4f2ec, 'b'); post(u, v, 1.75, 0.2, F0 + 2.8)
    for g in (-1, 1):
        q = line((u - 1.7, v + 0.14 * g), (u + 1.7, v + 0.14 * g), (0, g)); q.sheet(k, 'lit render', 0.25, 1.75, F0 + 0.9, F0 + 2.4, c, 0.02); q.sheet(k, 'lit render', 1.95, 3.1, F0 + 1.5, F0 + 2.4, dim(c, 0.8), 0.02)
        for j in range(4): q.sheet(k, 'lit render', 1.95, 3.1 - 0.2 * (j % 2), F0 + 0.92 + 0.12 * j, F0 + 0.97 + 0.12 * j, 0x8d8a88, 0.02)
back = line((-39.9, 13.95), (61.9, 13.95), (0, -1))
for a, b in ((1, 23), (27, 60)): shelf(k, back, a, b, 'books', 0.45, 6)
wall((-39, 13.4), (22, 13.4), (0, -1), F0 + 2.8)
letters(k, back, 43.5, F0 + 3.25, 'LASĪTAVA', 0.6, 0x4d5a5e, 0.06, 'lit paint', 0.05, BOLD); letters(k, back, 12, F0 + 3.25, 'IZSTĀDE', 0.6, 0x4d5a5e, 0.06, 'lit paint', 0.05, BOLD)
def desk(u, v, way_=(1, 0)):
    table(k, u, v, way_, 3.4, 1.1, WARMW); post(u, v, 1.75 if way_[0] else 0.9, 0.9 if way_[0] else 1.75, F0 + 1.1); d, n = way_, (-way_[1], way_[0])
    for e in (-1.0, 0, 1.0):
        for g in (-0.85, 0.85): chair(k, u + d[0] * e + n[0] * g, v + d[1] * e + n[1] * g, d if g > 0 else (-d[0], -d[1]), 0x7f8f9a)
    for e in (-0.8, 0.8): x, y = u + d[0] * e, v + d[1] * e; k.lathe('lit metal', x, y, [(0.02, F0 + 0.74), (0.02, F0 + 1.15)], 0x9aa1a5, 4, False); k.lathe('lamp', x, y, [(0.16, F0 + 1.1), (0.08, F0 + 1.24)], 0xffe6b8, 7); H.lamps.append((x, y, F0 + 1.4, 0.8))
for u in (-33, -27, -21): desk(u, 9.4)
# the east end: a cafe behind the wall of books, more shelves
for u, v, c in ((42, -7, 0xd9a49a), (46, -3.5, 0x9fb7cf), (42, 0, 0xb6cbb8), (47, 2, 0xd8c08e), (51, -6.5, 0xd9a49a), (52, -1, 0x9fb7cf), (56, -4, 0xb6cbb8), (56.5, 1.5, 0xd8c08e)): cafe(k, u, v, c, 4)
for v0, v1 in ((-19, -8), (-5, 5)):
    q = line((61.95, v0), (61.95, v1), (-1, 0)); shelf(k, q, 0, q.L, 'books', 0.45, 6)
wall((61.4, -21), (61.4, 13), (-1, 0), F0 + 2.8); l = line((43, 7.6), (57, 7.6), (0, -1)); l.block(k, 'lit wood', 0, 14, -0.45, 0.45, F0, F0 + 1.1, 0xb98f6a, 'b'); l.block(k, 'lit render', -0.05, 14.05, -0.55, 0.55, F0 + 1.1, F0 + 1.16, 0xffffff, ''); post(50, 7.6, 7.1, 0.6, F0 + 1.4)
for u in (44, 47, 50, 53, 56): k.lathe('lamp', u, 7.6, [(0.05, F0 + 3.0), (0.26, F0 + 2.7), (0.0, F0 + 2.7)], 0xffe0b0, 9); k.box('lit metal', u - 0.01, u + 0.01, 7.59, 7.61, F0 + 3.0, C0, 0x8a8a90, 'bt'); H.lamps.append((u, 7.2, F0 + 2.5, 1.6))
letters(k, back, 90, F0 + 3.25, 'KAFEJNĪCA', 0.6, 0x4d5a5e, 0.06, 'lit paint', 0.05, BOLD)
for u, v in ((30.4, -20.6), (39.2, -20.6), (60.6, -20.8), (-38.6, -20.8), (30.6, 12.6), (38.6, 5)): plant(k, u, v, 2.0, 0.45)
done(power=1.3)
