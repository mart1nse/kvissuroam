"""The Central Market, its first two halls (tools/riga/blender/tirguskit.py): the one at the corner by the bridges, the next one, and the low house
and the yard between them. What is inside, and what a car meets there, is tirgusin.py's.

    /tmp/bv/bin/python tools/riga/blender/tirgus1.py
"""
from riga import Kit, Site, dim
from tirguskit import PALE, SHEET, end, finish, roof, side, stencil
from warekit import hide, solid

S = Site('tirgus1', (936.0, 905.0), 5.0); K = {n: Kit(S.y0) for n in ('h1', 'h1fine', 'h2', 'h2fine')}
V0, V1 = 1.25, 75.05                                                                    # the two end walls' own planes along each hall
A = S.turn(K['h1'], (896.86, 884.91), -29.06, K['h1fine']); B = S.turn(K['h2'], (943.26, 858.79), -30.39, K['h2fine'])
WINS = [17.6, 21.4, 25.2, 29.0]; WINM = [47.9, 51.8, 55.7, 59.6, 63.5]                  # (a window every 3.9 m: those towards the canal, those towards the market)

# ---- the hall by the street, open from end to end
end(A, V0, -1, 5.2, through=True, seed=3); end(A, V1, 1, 5.25, through=True, seed=4)
side(A, -1, 7.0, 69.3, 5.2, items=[('blind', 9.6), ('win', 13.7), *[('win', v) for v in WINS], ('bay', 32.0, 45.2), *[('win', v) for v in WINM], ('win', 67.2)], seed=5, pipes=(7.5, 31.6, 45.6, 68.9))
side(A, 1, 7.0, 69.3, 5.3, seed=6, plain=11.6)
roof(A, V0 + 2.2, V1 - 2.2, lights=[(s, v, v + 4.4, 4) for s in (-1, 1) for v in (13.0, 27.5, 44.5, 59.0)])

# ---- the next one
end(B, V0, -1, 5.5, through=True, seed=7); end(B, V1, 1, 5.4, through=True, seed=8)
side(B, -1, 7.0, 69.3, 5.5, items=[('win', v) for v in (10.5, 14.4, 18.3, 22.2, 52.0, 55.9, 59.8, 63.7)], seed=9, pipes=(7.5, 68.9)); side(B, 1, 7.0, 69.3, 5.6, seed=10, plain=11.9)
roof(B, V0 + 2.2, V1 - 2.2, lights=[(s, v, v + 1.9, 2) for s in (-1, 1) for v in (9.0, 17.0, 25.0, 33.0, 41.0, 49.0, 57.0, 65.0)])

# ---- the low house beside the first hall and the shed behind it
CREAM, GY = dim(PALE, 0.98), 5.3; u0, u1 = 18.6, 25.1
F = A.front((u1, 6.4), (u0, 6.4), 13.35, GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=21); L = F.L
F.door(L / 2, 3.0, GY + 0.05, GY + 3.1, col=0x6f8f95, kind='plank', leaves=2, depth=0.3)
for s in (1.3, L - 1.3): stencil(F, s, 1.1, 9.4, 11.6, nx=2, ny=4)
stencil(F, L / 2, 2.2, 9.4, 11.6, nx=4, ny=4); F.plinth(0.9, 0xb9b0a8, 0.08); F.string(0, L, 8.8, dim(CREAM, 1.03)); F.cornice(0, L, 12.55, dim(CREAM, 1.04), 0.45, 0.4); F.done()
F = A.front((u1, 70.4), (u1, 6.4), [(0, 12.35), (27.5, 12.35), (27.51, 13.5), (36.9, 13.5), (36.91, 13.2), (64.0, 13.2)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=22)
for s in (3.0, 7.4, 11.8, 16.2, 44.5, 48.9, 53.3, 57.7): stencil(F, s, 1.9, 9.2, 11.2, nx=4, ny=4)
for s in (5.2, 14.0, 46.7, 55.5): F.door(s, 2.6, GY + 0.05, GY + 2.9, col=0x7fa3a6, kind='plank', depth=0.25)
F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
F = A.front((u0, 70.4), (u1, 70.4), 12.35, GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=23); stencil(F, F.L / 2, 2.0, 8.8, 11.0, nx=4, ny=4); F.door(F.L / 2, 2.6, GY + 0.05, GY + 2.9, col=0x7fa3a6, kind='plank', depth=0.25); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
TAR = 0x8f979d
for v0, v1, y in ((6.4, 33.6, 12.9), (33.6, 42.9, 13.3), (42.9, 70.4, 12.05)):
    n = max(1, round((v1 - v0) / 7))
    for i in range(n): a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; A.face('paint', [(u0, a, y), (u1, a, y), (u1, b, y), (u0, b, y)], dim(TAR, 0.97 + 0.05 * (i % 2)), (0, 0, 1))
for v, w, d, h in ((14.0, 1.6, 2.2, 1.1), (24.0, 1.0, 1.0, 1.4), (38.0, 1.8, 1.8, 1.2), (52.0, 1.4, 2.4, 1.0), (62.0, 1.0, 1.0, 1.3)): A.box('paint', 21.8 - w / 2, 21.8 + w / 2, v - d / 2, v + d / 2, 12.0, 13.3 + h * 0.6, 0xc3ccd0, 'b')
F = A.front((35.4, 29.0), (u1, 29.0), [(0, 10.1), (10.3, 12.7)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=24)
F.door(5.1, 3.4, GY + 0.05, GY + 3.4, col=0x6f8f95, kind='plank', depth=0.3); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
F = A.front((u1, 48.5), (35.4, 48.5), [(0, 12.7), (10.3, 10.1)], GY - 0.6, CREAM, proud=0.0, yg=lambda s: GY, seed=25); F.door(5.1, 3.4, GY + 0.05, GY + 3.4, col=0x6f8f95, kind='plank', depth=0.3); F.plinth(0.7, 0xb9b0a8, 0.08); F.done()
for i in range(4): a, b = 28.7 + 5.05 * i, 28.7 + 5.05 * (i + 1); A.face('paint', [(u1, a, 12.85), (35.5, a, 10.2), (35.5, b, 10.2), (u1, b, 12.85)], dim(SHEET, 0.96 + 0.06 * (i % 2)), (0.25, 0, 1))

R = 18.4                                                                                # (from outside: both halls beside their two portals (from inside they are tirgusin.py's), the low house and its shed)
solid(S, A, (-2.15, V0), (-R, V0), (-R, V1), (-2.15, V1), gap=True); solid(S, A, (2.15, V1), (R, V1), (R, V0), (2.15, V0), gap=True)
solid(S, B, (-2.15, V0), (-R, V0), (-R, V1), (-2.15, V1), gap=True); solid(S, B, (2.15, V1), (R, V1), (R, V0), (2.15, V0), gap=True); solid(S, A, (u0, 6.4), (u0, 70.4), (u1, 70.4), (u1, 6.4)); solid(S, A, (u1, 29.0), (u1, 48.5), (35.4, 48.5), (35.4, 29.0))
hide(S, (917.6, 917.4), (960.4, 892.6), (921.5, 883.6))
finish(S, K)
