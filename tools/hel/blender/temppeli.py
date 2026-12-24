"""Temppeliaukio church, the church in the rock (Timo and Tuomo Suomalainen, 1969): a low dome of copper on a ring of glass between the walls of a hole blasted into the
hill; what stands over the ground is that dome, the wall of the hill's own stones round it and the way in at the street. Measured on the laser scan.
    <Blender python> tools/hel/blender/temppeli.py"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import skin  # noqa: E402

C = (-1108.1, 9513.6); S = Site('temppeli', C, 30.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, C, 0.0, f); F = T.small(); R = random.Random(1969)
S.house(2800, -1109, 9515, hide=True, r=60, reach=26)
COPPER, ROCK, PALE = 0x8f9a86, 0xa79a90, 0xc9c5bd; G = lambda u, v: M.ground(C[0] + u, C[1] + v); N = 48
at = lambda i, r, y, n=N: (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), y); ray = lambda i, j, n=N: (math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n), 0.3)
# the dome, its copper in rings of sheets, its edge, and the ring of glass between a hundred and eighty ribs of concrete
D = [(12.2, 34.45), (11.0, 35.0), (9.0, 35.9), (7.0, 36.65), (5.0, 37.2), (3.0, 37.6), (1.2, 37.85), (0.0, 37.95)]
skin(T, 'plaster', [[at(i, r, y) for r, y in D] for i in range(N)], lambda i, j: dim(COPPER, 0.96 + 0.07 * ((i * 5 + j * 3) % 5) / 4), lambda i, j: (0, 0, 1), closed=True)
skin(T, 'plaster', [[at(i, 12.2, 34.1), at(i, 12.2, 34.45)] for i in range(N)], dim(COPPER, 0.8), ray, closed=True)
out = [17.9 + 0.7 * math.sin(3 * 2 * math.pi * i / N + 0.6) + 0.4 * math.sin(5 * 2 * math.pi * i / N) for i in range(N)]
for i in range(N):
    j = (i + 1) % N; T.face('glass', [at(i, 12.2, 34.1), at(j, 12.2, 34.1), at(j, out[j], 31.7), at(i, out[i], 31.7)], 0x51616b, (0, 0, 1))
    for q in (0.0, 0.33, 0.67): a = i + q; r1 = out[i] + (out[j] - out[i]) * q; F.bar('plaster', at(a, 12.2, 34.2), at(a, r1, 31.75), 0.16, 0.3, PALE)
    T.bar('plaster', at(i, 12.2, 34.15), at(i, out[i], 31.72), 0.2, 0.2, PALE)
# the wall of stones round it, laid dry, its top level at 33.3
n = 96; thick = [2.0 + 0.5 * math.sin(4 * 2 * math.pi * i / n + 1) for i in range(n)]; ri = lambda i: out[(i // 2) % N] * (1 - (i % 2) / 2) + out[(i // 2 + 1) % N] * ((i % 2) / 2); ro = [ri(i) + thick[i] for i in range(n)]
gate = lambda i: 60 < (360 * (i + 0.5) / n) % 360 < 86                                          # (where the way in goes under it)
top = [33.25 + R.uniform(-0.14, 0.14) for _ in range(n)]
for face, sg in ((lambda i: ro[i % n], 1), (lambda i: ri(i % n), -1)):
    lo = [(min(G(*at(i, face(i) + 0.4 * sg, 0, n)[:2]) - 0.6, 32.0) if sg > 0 else 31.2) for i in range(n)]; rows = 7 if sg > 0 else 3
    net = [[(lambda r, y, a: (r * math.cos(a), r * math.sin(a), y))(face(i) + (R.uniform(-0.16, 0.2) if 0 < j < rows else 0), lo[i] + (top[i] - lo[i]) * (j / rows) + (R.uniform(-0.14, 0.14) if 0 < j < rows else 0), 2 * math.pi * (i + (R.uniform(-0.25, 0.25) if j % 2 else 0)) / n) for j in range(rows + 1)] for i in range(n)]
    for i in range(n):
        e = (i + 1) % n; o = ray(i, 0, n)
        for j in range(rows):
            c = dim([ROCK, 0xb3a398, 0x968c86, 0xbba79a][R.randrange(4)], R.uniform(0.86, 1.08)); p = [net[i][j], net[e][j], net[e][j + 1], net[i][j + 1]]
            for t in ((p[0], p[1], p[2]), (p[0], p[2], p[3])): T.face('rubble', list(t), c, (o[0] * sg, o[1] * sg, 0.1))
for i in range(n): e = (i + 1) % n; T.face('rubble', [at(i, ri(i), top[i], n), at(i + 1, ri(e), top[e], n), at(i + 1, ro[e], top[e], n), at(i, ro[i], top[i], n)], dim(ROCK, R.uniform(0.95, 1.1)), (0, 0, 1))
# the way in: concrete, a wide low opening under a beam, at the street
g = G(9.6, 31.4); y0, y1 = g - 0.6, g + 4.1; L = [(-0.5, 30.9), (13.6, 28.0)]; dx, dz = L[1][0] - L[0][0], L[1][1] - L[0][1]; l = math.hypot(dx, dz); E = T.turn(L[0], math.degrees(math.atan2(dz, dx))); e = E.small()      # (u along the front, v into the street)
for a, b in ((0, 1.6), (l - 1.6, l)): E.box('plaster', a, b, -9.0, 0, y0, y1, PALE, 'b')
E.box('plaster', 1.6, l - 1.6, -9.0, 0, y1 - 1.35, y1, PALE, ''); E.box('glass', 1.6, l - 1.6, -3.2, -3.1, g, y1 - 1.35, 0x3b454c, 'nwetb'); E.box('slabs', 1.6, l - 1.6, -3.2, 0.2, g - 0.4, g + 0.04, 0xb9b3aa, 'b')
for i in range(6): u = 1.6 + (l - 3.2) * i / 5; e.box('paint', u - 0.05, u + 0.05, -3.1, -3.0, g, y1 - 1.35, 0x4a4642, 'nb')
e.box('paint', 2.4, 7.6, 0.02, 0.05, y1 - 0.95, y1 - 0.5, 0x7a746c, 'n')
W = lambda p: (C[0] + p[0], C[1] + p[1]); ring = [W(at(i * 4, ro[i * 4], 0, n)) for i in range(24)]
S.wall(*reversed(ring), ring[-1], top=33.6, half=0.4); q = lambda u, v: W((L[0][0] + (dx * u - dz * v) / l, L[0][1] + (dz * u + dx * v) / l)); S.wall(q(0, -9), q(0, 0), q(1.6, -0.2), q(1.6, -3.0), q(l - 1.6, -3.0), q(l - 1.6, -0.2), q(l, 0), q(l, -9), top=y1 + 0.2)
S.clear(*[W(at(i * 8, 24.5, 0, n)) for i in range(12)]); S.clear(q(-2, -10), q(-2, 3), q(l + 2, 3), q(l + 2, -10))
k.shade(2.4, 24, 0.75); f.shade(0.5, 8, 0.4)
S.save({'main': k, 'fine': f})
