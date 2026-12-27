"""The Central Market, its third and fourth hall (tools/riga/blender/tirguskit.py), the pale low houses between the halls and the square chimney at the corner towards
the meat hall.

    /tmp/bv/bin/python tools/riga/blender/tirgus2.py
"""
from riga import Kit, Site, dim
from tirguskit import PALE, SHEET, WALL, end, finish, house, roof, side, stencil
from warekit import hide, solid

S = Site('tirgus2', (1026.0, 850.0), 5.0); K = {n: Kit(S.y0) for n in ('h3', 'h3fine', 'h4', 'h4fine')}
V0, V1 = 1.25, 75.05
A = S.turn(K['h3'], (987.83, 831.98), -33.6, K['h3fine']); B = S.turn(K['h4'], (1032.19, 799.89), -36.91, K['h4fine'])
SKY1 = [(s, v, v + 1.9, 2) for s in (-1, 1) for v in (9.0, 17.0, 25.0, 33.0, 41.0, 49.0, 57.0, 65.0)]
end(A, V0, -1, 5.4, through=True, seed=3); end(A, V1, 1, 5.35, through=True, seed=4); roof(A, V0 + 2.2, V1 - 2.2, lights=SKY1, vent=(1.0, 25.75))
side(A, -1, 7.0, 69.3, 5.5, seed=6, plain=11.9); side(A, 1, 7.0, 69.3, 5.3, seed=5, plain=11.9)
end(B, V0, -1, 5.1, through=True, seed=13); end(B, V1, 1, 5.25, through=True, seed=14); roof(B, V0 + 2.2, V1 - 2.2, lights=SKY1, vent=(1.0, 26.0))
side(B, 1, 7.0, 69.3, 5.25, items=[('win', 9.8), ('win', 13.7), *[('win', v) for v in (17.6, 21.4, 25.2, 29.0)], ('bay', 32.0, 45.2), *[('win', v) for v in (47.9, 51.8, 55.7, 59.6, 63.5, 67.2)]], seed=15, pipes=(7.5, 31.6, 45.6, 68.9))
side(B, -1, 7.0, 69.3, 5.4, items=[('win', v) for v in (51.8, 55.7, 59.6)], seed=16)

# the chimney over the last corner: square, drawn in once, a cap on it
C = B
for a, b, y0, y1, c in ((13.1, 16.9, 13.6, 20.6, 1.0), (13.5, 16.5, 20.9, 28.5, 1.0)):
    for (p, q, r, s, o) in ((a, b, 1.0, 1.0, (0, -1, 0)), (a, b, 4.0, 4.0, (0, 1, 0)), (a, a, 1.0, 4.0, (-1, 0, 0)), (b, b, 1.0, 4.0, (1, 0, 0))):
        d = 0.0 if y0 < 15 else 0.35; z = lambda v: v + d if v < 2 else v - d
        for h0, h1 in ((y0, (y0 + y1) / 2), ((y0 + y1) / 2, y1)): C.face('plaster', [(p, z(r), h0), (q, z(s), h0), (q, z(s), h1), (p, z(r), h1)], dim(WALL, c), o)
sq = lambda a, b, c, d: [(a, d), (b, d), (b, c), (a, c)]
C.mould(sq(13.1, 16.9, 1.0, 4.0), [(0.0, 20.3), (0.22, 20.45), (0.22, 20.7), (-0.4, 21.0)], dim(WALL, 1.05)); C.mould(sq(13.5, 16.5, 1.35, 3.65), [(0.0, 28.1), (0.18, 28.3), (0.18, 28.55), (0.36, 28.7), (0.36, 29.1), (0.05, 29.3)], dim(WALL, 1.05)); C.box('paint', 13.45, 16.55, 1.3, 3.7, 29.0, 29.32, dim(SHEET, 0.9), 'bnsew')
for i in range(3): u = 14.1 + 0.9 * i; C.small().box('plaster', u - 0.2, u + 0.2, 1.26, 1.36, 22.0, 27.6, dim(WALL, 1.05), 'b'); C.small().box('plaster', 16.49, 16.59, 1.9 + 0.6 * i - 0.15, 1.9 + 0.6 * i + 0.15, 22.0, 27.6, dim(WALL, 1.05), 'b')

# the low houses: their fronts to the canal and to the market, flat roofs between
TAR = 0x8f979d
house(A, (-19.0, 1.4), (-33.6, 1.4), 5.4, seed=31); house(A, (-34.2, 74.4), (-19.0, 74.4), 5.4, seed=33); house(B, (-19.0, 1.1), (-36.8, 1.1), 5.2, seed=35); house(B, (-36.0, 74.9), (-22.8, 74.9), 5.3, seed=37, top=13.1, peak=14.5)
def flat(t, q, v0, v1, y, seed=0):
    """A roof between two walls that are not quite side by side: q(v) its two edges."""
    n = max(1, round((v1 - v0) / 7))
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; (l0, r0), (l1, r1) = q(a), q(b); m0, m1 = (l0 + r0) / 2, (l1 + r1) / 2
        for p in ([(l0, a), (m0, a), (m1, b), (l1, b)], [(m0, a), (r0, a), (r1, b), (m1, b)]): t.face('paint', [(*x, y) for x in p], dim(TAR, 0.96 + 0.06 * ((i + seed) % 2)), (0, 0, 1))
flat(A, lambda v: (-33.5 - 0.03 * v, -18.5), 1.4, 74.4, 12.8); flat(B, lambda v: (-37.2 - 0.05 * v, -18.5), 1.1, 43.9, 12.8, 1); flat(B, lambda v: (-36.0, -22.8), 65.2, 74.9, 13.0)
for t, u, v0, v1 in ((A, -26.0, 2.8, 10.0), (A, -27.2, 33.0, 41.6), (A, -28.0, 65.4, 73.7), (B, -28.3, 1.9, 6.2), (B, -28.4, 34.1, 41.3)):       # (the raised lights over their gates' halls)
    for g in (-1, 1): t.face('glass' if v0 > 20 else 'paint', [(u + g * 2.9, v0, 12.95), (u + g * 2.9, v1, 12.95), (u, v1, 14.8), (u, v0, 14.8)], 0x7f929e if v0 > 20 else SHEET, (g, 0, 1.5))
    for v, g in ((v0, -1), (v1, 1)): t.face('plaster', [(u - 2.9, v, 12.8), (u + 2.9, v, 12.8), (u, v, 14.75)], PALE, (0, g, 0))
for t, u, v, w, d, h in ((A, -22.0, 20.0, 2.6, 5.0, 1.5), (A, -30.0, 26.0, 1.6, 1.6, 1.2), (A, -23.0, 50.0, 3.0, 2.0, 1.3), (A, -31.0, 57.0, 1.4, 3.0, 1.1), (B, -34.3, 21.0, 3.8, 3.6, 3.4), (B, -20.5, 32.5, 2.2, 3.4, 3.4), (B, -26.0, 15.0, 1.6, 6.0, 1.0), (B, -23.0, 25.0, 2.0, 2.0, 1.3)): t.box('paint', u - w / 2, u + w / 2, v - d / 2, v + d / 2, 12.7, 12.8 + h, 0xc6cfd2, 'b')
# the yard behind the house beside the fourth hall: its back walls, two sheds
F = B.front((-39.0, 43.9), (-18.6, 43.9), 12.9, 4.7, PALE, proud=0.0, yg=lambda s: 5.4, seed=39)
for s in (3.0, 7.5, 12.0, 16.5): stencil(F, s, 1.7, 9.4, 11.4, nx=4, ny=4)
F.plinth(0.8, 0xb9b0a8, 0.08); F.done()
F = B.front((-22.8, 65.2), (-36.0, 65.2), 13.2, 4.7, PALE, proud=0.0, yg=lambda s: 5.4, seed=40); [stencil(F, s, 1.7, 9.4, 11.4, nx=4, ny=4) for s in (3.0, 10.2)]; F.done()
F = B.front((-22.8, 74.9), (-22.8, 65.2), 13.2, 4.7, PALE, proud=0.0, yg=lambda s: 5.4, seed=41); [stencil(F, s, 1.5, 9.4, 11.4, nx=4, ny=4) for s in (2.6, 7.0)]; F.plinth(0.8, 0xb9b0a8, 0.08); F.done()
F = B.front((-36.0, 65.2), (-36.0, 74.9), 13.2, 9.0, PALE, proud=0.0, yg=lambda s: 5.4, seed=42); F.done()
B.box('plaster', -35.6, -24.4, 55.2, 61.5, 5.0, 9.0, dim(PALE, 0.98), 'bt'); B.face('paint', [(-35.8, 55.0, 9.05), (-24.2, 55.0, 9.05), (-24.2, 61.7, 9.05), (-35.8, 61.7, 9.05)], SHEET, (0, 0, 1))

R = 18.4                                                                                # (what a car meets: both halls, the low houses between, the shed)
for t in (A, B): solid(S, t, (-2.15, V0), (-R, V0), (-R, V1), (-2.15, V1), gap=True); solid(S, t, (2.15, V1), (R, V1), (R, V0), (2.15, V0), gap=True)        # (open at both ends: tirgusin.py)
solid(S, A, (-33.5, 1.4), (-35.7, 74.4), (-18.5, 74.4), (-18.5, 1.4)); solid(S, B, (-37.2, 1.1), (-39.4, 43.9), (-18.5, 43.9), (-18.5, 1.1)); solid(S, B, (-36.0, 65.2), (-36.0, 74.9), (-22.8, 74.9), (-22.8, 65.2)); solid(S, B, (-35.6, 55.2), (-35.6, 61.5), (-24.4, 61.5), (-24.4, 55.2))
hide(S, (1008.7, 863.3), (1055.3, 829.6), (986.7, 879.8), (1024.4, 835.6), (1050.1, 870.1), (1040.7, 859.7))
finish(S, K)
