"""Kamppi chapel (K2S, 2012): a windowless bowl of spruce boards on Narinkka square, 12 m high, wider at its rim than at its foot. Its outline off the map, the way it
leans off street photographs.
    <Blender python> tools/hel/blender/kappeli.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import skin  # noqa: E402

C = (-527.9, 9928.0); S = Site('kappeli', C, 10.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, C, 0.0, f); F = T.small()
S.house(835, *C, hide=True, r=30, reach=16)
OAK = 0xd98f48; A, B, N = 9.9, 6.6, 36                                                        # (its rim's half lengths along x and z)
gr = [M.ground(C[0] + 8.6 * math.cos(a), C[1] + 5.6 * math.sin(a)) for a in [2 * math.pi * i / N for i in range(N)]]; LOW = min(gr) - 0.4; FOOT = sorted(gr)[N // 2]; TOP = FOOT + 11.6


def rim(i, y, d=0.0):
    e = max(0.0, (y - FOOT) / (TOP - FOOT)); g = 0.8 + 0.2 * math.sin(min(1.0, e * 1.12) * math.pi / 2) - 0.02 * max(0, e - 0.8) / 0.2; a = 2 * math.pi * i / N; c, s = math.cos(a), math.sin(a); w = (abs(c) ** 2.2 + abs(s) ** 2.2) ** (-1 / 2.2)
    return (A * g - d) * c * w, (B * g - d) * s * w, y


Y = [FOOT + (TOP - FOOT) * j / 14 for j in range(15)]; ray = lambda i, j: (math.cos(2 * math.pi * (i + 0.5) / N), math.sin(2 * math.pi * (i + 0.5) / N), 0)
skin(T, 'boards', [[rim(i, y) for y in Y] for i in range(N)], lambda i, j: dim(OAK, 0.97 + 0.05 * ((i * 7 + j * 5) % 6) / 5), ray, closed=True)
skin(T, 'stone', [[rim(i, LOW, 0.12), rim(i, FOOT + 0.02, 0.12)] for i in range(N)], 0x55504c, ray, closed=True)
for i in range(N):                                                                            # (its rim, and the roof a little lower inside it)
    a, b, c, d = rim(i, TOP), rim(i + 1, TOP), rim(i + 1, TOP, 0.55), rim(i, TOP, 0.55); T.face('wood', [a, b, c, d], dim(OAK, 1.06), (0, 0, 1)); lo = lambda p: (p[0], p[1], TOP - 0.6); T.face('wood', [d, c, lo(c), lo(d)], dim(OAK, 0.8), (-ray(i, 0)[0], -ray(i, 0)[1], 0)); T.face('plaster', [lo(d), lo(c), (0, 0, TOP - 0.45)], 0x9b9a96, (0, 0, 1))
for j in range(1, 40):                                                                        # (the boards' own shadow lines, seen from the square)
    y = FOOT + (TOP - FOOT) * j / 40
    for i in range(N): p, q = rim(i, y, -0.015), rim(i + 1, y, -0.015); F.face('wood', [p, q, (q[0], q[1], y - 0.045), (p[0], p[1], y - 0.045)], 0x8d5a30, ray(i, 0))
# the way in: a low hall under a black roof at its south side
u0, u1, v0, v1 = -1.5, 15.5, 6.4, 12.8; g = M.ground(C[0] + 7, C[1] + 13.5); y1 = max(FOOT, g) + 3.3
T.box('paint', u0 - 0.5, u1 + 0.6, v0 - 0.8, v1 + 0.6, y1, y1 + 0.45, 0x33323a, ''); T.box('boards', u0, u1, v0, v1, LOW - 2.0, y1, dim(OAK, 0.94), 'bt')
for u in (2.0, 5.2, 8.4): T.box('glass', u, u + 2.9, v0 - 0.06, v0, FOOT + 0.1, y1 - 0.15, 0x5d6d74, 'sb')
T.box('glass', u1, u1 + 0.06, v0 + 0.8, v1 - 0.6, FOOT - 1.4, y1 - 0.2, 0x5d6d74, 'wb')
W = lambda u, v: (C[0] + u, C[1] + v); ring = [W(*rim(i * 3, FOOT + 1.0)[:2]) for i in range(12)]
S.wall(*reversed(ring), ring[-1], top=TOP); S.wall(W(u0, v1), W(u1, v1), W(u1, v0), W(u0, v0), W(u0, v1), top=y1 + 0.3)
S.clear(*[W(*rim(i * 4, TOP, -1.0)[:2]) for i in range(9)]); S.clear(W(u0 - 1, v0 - 1), W(u1 + 1, v0 - 1), W(u1 + 1, v1 + 1), W(u0 - 1, v1 + 1))
k.shade(2.0, 24, 0.7); f.shade(0.4, 8, 0.4)
S.save({'main': k, 'fine': f})
