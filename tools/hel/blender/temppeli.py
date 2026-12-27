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
from temppeli_plan import C, FRONT, STREET, WIDE, WAY, dx, dz, glass  # noqa: E402

S = Site('temppeli', C, 30.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, C, 0.0, f); F = T.small(); R = random.Random(1969)
S.house(2800, -1109, 9515, hide=True, r=60, reach=26)
COPPER, ROCK, PALE = 0x8f9a86, 0xa79a90, 0xc9c5bd; G = lambda u, v: M.ground(C[0] + u, C[1] + v); N = 48
at = lambda i, r, y, n=N: (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), y); ray = lambda i, j, n=N: (math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n), 0.3)
# the dome, its copper in rings of sheets, its edge, and the ring of glass between a hundred and eighty ribs of concrete
D = [(12.2, 34.45), (11.0, 35.0), (9.0, 35.9), (7.0, 36.65), (5.0, 37.2), (3.0, 37.6), (1.2, 37.85), (0.0, 37.95)]
skin(T, 'plaster', [[at(i, r, y) for r, y in D] for i in range(N)], lambda i, j: dim(COPPER, 0.96 + 0.07 * ((i * 5 + j * 3) % 5) / 4), lambda i, j: (0, 0, 1), closed=True)
skin(T, 'plaster', [[at(i, 12.2, 34.1), at(i, 12.2, 34.45)] for i in range(N)], dim(COPPER, 0.8), ray, closed=True)
out = [glass(2 * math.pi * i / N) for i in range(N)]
for i in range(N):
    j = (i + 1) % N; T.face('glass', [at(i, 12.2, 34.1), at(j, 12.2, 34.1), at(j, out[j], 31.7), at(i, out[i], 31.7)], 0x51616b, (0, 0, 1))
    for q in (0.0, 0.33, 0.67): a = i + q; r1 = out[i] + (out[j] - out[i]) * q; F.bar('plaster', at(a, 12.2, 34.2), at(a, r1, 31.75), 0.16, 0.3, PALE)
    T.bar('plaster', at(i, 12.2, 34.15), at(i, out[i], 31.72), 0.2, 0.2, PALE)
# the wall of stones round it, laid dry, its top level at 33.3
n = 96; thick = [2.0 + 0.4 * math.sin(4 * 2 * math.pi * i / n + 1) for i in range(n)]; ri = lambda i: glass(2 * math.pi * (i % n) / n) + 1.15; ro = [ri(i) + thick[i] for i in range(n)]
top = [33.25 + R.uniform(-0.14, 0.14) for _ in range(n)]
for face, sg in ((lambda i: ro[i % n], 1), (lambda i: ri(i % n), -1)):
    lo = [(min(G(*at(i, face(i) + 0.4 * sg, 0, n)[:2]) - 1.8, 32.0) if sg > 0 else 31.2) for i in range(n)]; rows = 7 if sg > 0 else 3
    net = [[(lambda r, y, a: (r * math.cos(a), r * math.sin(a), y))(face(i) + (R.uniform(-0.16, 0.2) if 0 < j < rows else 0), lo[i] + (top[i] - lo[i]) * (j / rows) + (R.uniform(-0.14, 0.14) if 0 < j < rows else 0), 2 * math.pi * (i + (R.uniform(-0.25, 0.25) if j % 2 else 0)) / n) for j in range(rows + 1)] for i in range(n)]
    for i in range(n):
        e = (i + 1) % n; o = ray(i, 0, n)
        for j in range(rows):
            c = dim([ROCK, 0xb3a398, 0x968c86, 0xbba79a][R.randrange(4)], R.uniform(0.86, 1.08)); p = [net[i][j], net[e][j], net[e][j + 1], net[i][j + 1]]
            for t in ((p[0], p[1], p[2]), (p[0], p[2], p[3])): T.face('rubble', list(t), c, (o[0] * sg, o[1] * sg, 0.1))
for i in range(n): e = (i + 1) % n; T.face('rubble', [at(i, ri(i), top[i], n), at(i + 1, ri(e), top[e], n), at(i + 1, ro[e], top[e], n), at(i, ro[i], top[i], n)], dim(ROCK, R.uniform(0.95, 1.1)), (0, 0, 1))
for i in range(n): e = i + 1; T.face('metal', [at(i, glass(2 * math.pi * i / n), 31.66, n), at(e, glass(2 * math.pi * e / n), 31.66, n), at(e, ri(e), 31.66, n), at(i, ri(i), 31.66, n)], 0x4a4d50, (0, 0, 1))          # (the walk round the glass)
# the way in at the street: a wide low opening under a beam of concrete, open (in_temppeli.py), the wall of the terrace to its left
l, Y, TOP, IN0, IN1 = WIDE, STREET, 28.9, 1.56, WIDE - 1.26; L0 = FRONT[0]; E = T.turn(L0, math.degrees(WAY)); e = E.small()          # (u along the front, v into the street)
for a, b in ((0, IN0), (IN1, l)): E.box('plaster', a, b, -3.6, 0, Y - 0.8, TOP, PALE, 'b')
E.box('plaster', IN0, IN1, -3.6, 0, Y + 3.3, TOP, PALE, ''); E.box('plaster', l - 0.4, l, 0, 1.3, Y - 0.8, TOP + 0.15, PALE, 'b'); E.box('slabs', IN0, IN1, -3.3, 0.3, Y - 0.4, Y + 0.02, 0xb9b3aa, 'b')
for a, b in ((IN0, IN0 + 0.7), (IN1 - 0.7, IN1)): E.box('glass', a, b, -3.3, -3.2, Y, Y + 3.3, 0x3b454c, 'nwetb')
for u in (IN0 + 0.05, IN0 + 0.7, IN1 - 0.7, IN1 - 0.05): e.box('paint', u - 0.05, u + 0.05, -3.24, -3.14, Y, Y + 3.3, 0x4a4642, 'b')
for u in (0.8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6, 6.4, 7.2, 8.0, 8.8, 9.6): e.box('plaster', u - 0.015, u + 0.015, 0.0, 0.012, Y + 3.3, TOP, dim(PALE, 0.8), 'b')          # (the boards' marks)
w = T.turn(L0, math.degrees(math.atan2(46.4 - L0[1], 2.1 - L0[0]))); m = 15.2; H = lambda s: 28.0 - 1.9 * s / m
for i in range(6):
    s0, s1 = m * i / 6, m * (i + 1) / 6
    for v, sg in ((-0.35, -1), (0.0, 1)): w.face('plaster', [(s0, v, Y - 0.9), (s1, v, Y - 0.9), (s1, v, H(s1)), (s0, v, H(s0))], PALE, (0, sg, 0))
    w.face('plaster', [(s0, -0.35, H(s0)), (s1, -0.35, H(s1)), (s1, 0, H(s1)), (s0, 0, H(s0))], dim(PALE, 1.05), (0, 0, 1))
w.face('plaster', [(m, -0.35, Y - 0.9), (m, 0, Y - 0.9), (m, 0, H(m)), (m, -0.35, H(m))], PALE, (1, 0, 0)); w.small().box('glass', 0.5, 2.7, -0.37, -0.35, Y + 0.9, Y + 2.6, 0x3b454c, ''); [w.small().box('paint', a, b, -0.4, -0.34, y0, y1, 0x35322f, '') for a, b, y0, y1 in ((0.42, 0.5, Y + 0.82, Y + 2.68), (2.7, 2.78, Y + 0.82, Y + 2.68), (0.42, 2.78, Y + 0.82, Y + 0.9), (0.42, 2.78, Y + 2.6, Y + 2.68))]
# the heap of blasted stones over the passage, from the foot of the wall to the front
over = lambda v: 28.75 - 0.075 * v; heap = {}                                                 # (its height over the passage, v metres from the front: the hill's own at its other end)
for a in range(16):
    for b in range(12):
        u, v = -3.6 + 1.15 * a, -0.35 - 1.2 * b; p = E.P(u, v); h = max(G(*p) + 0.14, over(v) - max(0.0, -u - 0.1, u - l + 0.1) - (max(0.0, v + 3.0) * 0.9 if not 0 <= u <= l else 0)); heap[a, b] = (u + R.uniform(-0.2, 0.2) * (0 < b), v + R.uniform(-0.25, 0.25) * (b > 0), h + R.uniform(-0.12, 0.2) * (0 < b < 11))
for a in range(15):
    for b in range(11):
        P = [heap[a, b], heap[a + 1, b], heap[a + 1, b + 1], heap[a, b + 1]]
        for t in ((P[0], P[1], P[2]), (P[0], P[2], P[3])): E.face('rubble', list(t), dim([ROCK, 0xb3a398, 0x968c86, 0xbba79a][R.randrange(4)], R.uniform(0.84, 1.1)), (0, 0, 1))
W = lambda p: (C[0] + p[0], C[1] + p[1]); q = lambda u, v: W(E.P(u, v)); ring = lambda I: [W(at(i, ro[i % n], 0, n)) for i in I]
mid = round((WAY + math.pi / 2) / (2 * math.pi) * n); S.wall(*reversed(ring(range(mid + 7, mid + n - 6, 4))), top=33.6, half=0.4); S.wall(*reversed(ring(range(mid - 9, mid + 12, 4))), top=33.6, low=28.4, half=0.4)
S.wall(q(-0.2, -5), q(-0.2, 0), q(IN0, 0), q(IN0, -3.2), q(IN0 + 0.7, -3.2), top=TOP); S.wall(q(IN1 - 0.7, -3.2), q(IN1, -3.2), q(IN1, 0), q(l, 1.3), q(l + 0.1, -5), top=TOP)
S.wall(*[W(w.P(s, -0.35)) for s in (m, m / 2, 0)], top=26.6, both=True)
S.slab([q(-2.4, -0.1), q(l + 1.8, -0.1), q(l + 1.8, -13.6), q(-2.4, -13.6)], ((*q(0, 0), over(0)), (*q(l, 0), over(0)), (*q(0, -13), over(-13))))
S.clear(*[W(at(i * 8, 24.5, 0, n)) for i in range(12)]); S.clear(q(-4, -14), q(-4, 3), q(l + 2, 3), q(l + 2, -14))
k.shade(2.4, 24, 0.75); f.shade(0.5, 8, 0.4)
S.save({'main': k, 'fine': f})
