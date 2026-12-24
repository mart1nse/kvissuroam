"""The Central Station's office wing on Rautatientori's west side (Saarinen's administration house, a hotel since 2021): its south front on the square with the two
bowed towers, the long side to the theatre, the gabled end to the north, the new part with its arches, the roofs with their round dormers. Its outline off the map,
heights off the laser scan (eave 17.9, ridge 23.6), the fronts off street photographs. (The station's own recipe hides the map's house: base 166.)
    <Blender python> tools/hel/blender/asemasiipi.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import IRON, Kit, M, Site, dim, steps  # noqa: E402
from palace import palace, storey  # noqa: E402
from shapes import curve, reveal, ring, vault  # noqa: E402
from street import near as twin, sign  # noqa: E402

S = Site('asemasiipi', (-140.0, 9606.0), 2.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0.0, f); F = T.small(); uv = lambda x, z: S.uv((x, z))
G, OCH, ROOF, COP, WOOD = 0xb79a8c, 0xe0bd88, 0x4d5459, 0x7fc0ab, 0x9a6a3c; TR = dim(OCH, 1.05)
FL = [storey(3.7, 4.3, 7.7, 2.1, case=0.0, panes=(4, 4), depth=0.35, string=None, stone=G), storey(8.3, 9.0, 11.6, 2.1, case=0.0, panes=(4, 3), depth=0.35, string=None), storey(13.0, 13.9, 16.0, 2.0, case=0.0, panes=(4, 2), depth=0.3, string=(0.4, 0.2))]
O = dict(trim=TR, gran=G, ent=0.8, out=0.6, blocks=False, bare=False, roofed=ROOF, sill=dim(G, 1.05), door=WOOD)


def half(T0, at, xs, e=0.3, r=0.6):
    """Half columns of red granite between the windows of the two lower storeys, their round heads under the third's."""
    for s in xs: c = uv(*at(s, e)); T.lathe('stone', *c, [(r + 0.08, 3.0), (r + 0.08, 3.9), (r, 4.05), (r * 0.96, 11.7), (r, 12.0), (r * 0.8, 12.35), (r * 0.4, 12.6), (0, 12.65)], G, 10)


def dormer(p, d, n, y, seed, r=1.02, back=2.6):
    """A round window in the roof over an eave: p its middle on the front (x, z), d the way along it, n out of it."""
    a, b = (p[0] - d[0] * 1.6, p[1] - d[1] * 1.6), (p[0] + d[0] * 1.6, p[1] + d[1] * 1.6); D = T.front(uv(*a), uv(*b), y + 2 * r, y - 0.2, OCH, proud=-0.15, seed=seed, lit=0.3); s = 1.6; lit = D.rnd.random() < D.lit
    A, B = curve(s, r + 0.34, y - 0.1, y + 0.4, y + 0.4 + r + 0.34, 8), curve(s, r, y - 0.1, y + 0.4, y + 0.4 + r, 8); ring(D, 'plaster', A, B, 0.0, OCH); reveal(D, 'metal', A, -back, 0.06, ROOF, False)
    for q, w in zip(B[1:], B[2:-1]): D.quad('lamp' if lit else 'glass', [(q[0], -0.14, y - 0.1), (w[0], -0.14, y - 0.1), (w[0], -0.14, w[1]), (q[0], -0.14, q[1])], 0xf0bd7c if lit else 0x52647a, D.dirs()[0], lit)
    z = twin(F, D)
    for e in (-0.36, 0.36): D.box('metal', s + e * r - 0.04, s + e * r + 0.04, -0.14, -0.05, y - 0.1, y + 0.4 + r * 0.9, 0xeeeae0, 'bt')
    z.box('metal', s - r * 0.94, s + r * 0.94, -0.14, -0.05, y + 0.62, y + 0.7, 0xeeeae0, '')
    n_ = 9; [z.box('plaster', s + (r + 0.17) * math.cos(a_) - 0.05, s + (r + 0.17) * math.cos(a_) + 0.05, 0, 0.05, y + 0.4 + (r + 0.17) * math.sin(a_) - 0.05, y + 0.4 + (r + 0.17) * math.sin(a_) + 0.05, dim(OCH, 0.86), 'b') for a_ in (math.pi * (i + 0.5) / n_ for i in range(n_))]


# ---------------------------------------------------------------- the front to the square, from the station's own wall east to the theatre's lane
A, B = (-160.3, 9651.1), (-107.6, 9650.2); T1, T2 = (12.3, 19.1), (39.7, 46.5); W = 2.93
SEC = [(0.4, T1[0], 0.0, 4), (T1[1], T2[0], 0.0, 7), (T2[1], 49.6, 0.0, 1)]
P0, at, n = palace(S, k, f, A, B, 3.7, 17.9, OCH, SEC, FL, seed=3, pipes=(0.7, 19.4, 39.4), **O); d = ((B[0] - A[0]) / math.dist(A, B), (B[1] - A[1]) / math.dist(A, B)); L = math.dist(A, B)
for s0, s1, _, m in SEC: half(P0, at, [min(max(s0 + (s1 - s0) * i / m, s0 + 0.35), s1 - 0.35) for i in range(m + 1)]); [dormer(at(s0 + (s1 - s0) * (i + 0.5) / m, 0.0), d, n, 18.25, 60 + i + int(s0)) for i in range(m)]


def tower(s0, s1, seed):
    """A tower of the front: a door of oak in a stone frame, a bowed window under a copper lid, pairs of windows, a round gable."""
    w = s1 - s0; e = 1.35; m = w / 2; g0 = M.ground(*at((s0 + s1) / 2, e + 1.2)); top = [(0, 21.5), (1.0, 21.5), (1.0, 21.9), *[(m + 2.25 * math.cos(a), 21.9 + 1.55 * math.sin(a)) for a in (math.pi * (1 - i / 10) for i in range(11))], (w - 1.0, 21.9), (w - 1.0, 21.5), (w, 21.5)]
    Q = T.front(uv(*at(s0)), uv(*at(s1)), top, g0 - 0.8, OCH, proud=e, seed=seed, yg=lambda s: g0, foot=0.9, lit=0.2); q = twin(F, Q); Q.zone(0, 8.0, G, 'ashlar'); N = Q.dirs()[0]
    for a, b in ((0, 1.45), (w - 1.45, w)): Q.zone(8.0, 12.6, G, 'ashlar', a, b)
    fl = 3.45; Q.cut(m, 2.3, fl, 7.2, depth=0.7, reveal=dim(G, 0.95)); Q.box('wood', m - 1.15, m + 1.15, -0.7, -0.62, fl, 7.2, WOOD, 'b')
    for i in range(4):
        for j in range(6): c = m - 0.86 + 0.575 * i; y = fl + 0.75 + 0.5 * j; Q.quad('lamp', [(c - 0.17, -0.6, y), (c + 0.17, -0.6, y), (c + 0.17, -0.6, y + 0.34), (c - 0.17, -0.6, y + 0.34)], 0xd9a566, N, True); q.box('wood', c - 0.23, c + 0.23, -0.62, -0.59, y - 0.06, y - 0.01, dim(WOOD, 1.2), 'b')
    for i in range(3): p = 0.12 + 0.12 * i; Q.box('stone', m - 1.45 - 0.32 * i - 0.32, m - 1.45 - 0.32 * i, 0, 0.36 - p * 0.6, fl, 7.5 + 0.0 * i, dim(G, 1.06 - 0.03 * i), 'b'); Q.box('stone', m + 1.45 + 0.32 * i, m + 1.45 + 0.32 * i + 0.32, 0, 0.36 - p * 0.6, fl, 7.5, dim(G, 1.06 - 0.03 * i), 'b')
    Q.box('stone', m - 2.45, m + 2.45, 0, 0.42, 7.5, 7.95, dim(G, 1.06), '')
    # the bowed window: five sides, a foot that draws in, its copper lid
    u0, v0 = uv(*at((s0 + s1) / 2, e)); r = 1.95; K = [(math.cos(a), math.sin(a) * 0.62) for a in (math.pi * (1 - i / 5) for i in range(6))]
    pt = lambda c, h, y: (u0 + (d[0] * c[0] + n[0] * c[1]) * h, v0 + (d[1] * c[0] + n[1] * c[1]) * h, y)
    for a, b in zip(K, K[1:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 * 1.6); D = (d[0] * mid[0] + n[0] * mid[1], d[1] * mid[0] + n[1] * mid[1], 0); W_ = T.front(pt(a, r, 0)[:2], pt(b, r, 0)[:2], 12.35, 8.7, OCH, part='plaster', proud=0.0, seed=seed + 5, lit=0.15)
        if W_.L > 0.6: W_.win(W_.L / 2, min(0.8, W_.L - 0.3), 9.5, 11.7, panes=(2, 3), depth=0.16, case=0.0, sill=TR, curtain=False)
        W_.done(cap=False); T.face('plaster', [pt(a, r * 0.55, 8.05), pt(b, r * 0.55, 8.05), pt(b, r, 8.7), pt(a, r, 8.7)], TR, (*D[:2], -0.8)); T.face('metal', [pt(a, r + 0.16, 12.3), pt(b, r + 0.16, 12.3), pt(b, r + 0.16, 12.55), pt(a, r + 0.16, 12.55)], COP, D); T.face('metal', [pt(a, r + 0.16, 12.55), pt(b, r + 0.16, 12.55), pt(b, r * 0.5, 12.95), pt(a, r * 0.5, 12.95)], dim(COP, 1.05), (*D[:2], 2)); T.face('metal', [pt(a, r + 0.16, 12.3), pt(b, r + 0.16, 12.3), pt((0, 0), 1, 12.3)], dim(COP, 0.8), (0, 0, -1)); T.face('plaster', [pt(a, r * 0.55, 8.05), pt(b, r * 0.55, 8.05), pt((0, 0), 1, 8.05)], dim(TR, 0.8), (0, 0, -1))
    for y0, y1, wd in ((13.7, 16.0, 1.05), (18.2, 19.9, 1.0)): [Q.win(m + g * 0.95, wd, y0, y1, panes=(2, 3 if y0 < 15 else 2), depth=0.26, case=0.0, sill=TR) for g in (-1, 1)]
    Q.done(ends='lr', cap=False); Q.copings(TR, t=0.16, p=0.14, back=-0.35)
    for s in (0.42, w - 0.42): Q.box('plaster', s - 0.42, s + 0.42, 0, 0.12, 12.6, 21.5, OCH, 'b'); q.box('plaster', s - 0.28, s + 0.28, 0.12, 0.17, 19.6, 21.0, dim(OCH, 0.9), '')
    T.face('metal', [(*uv(*at(s0 + 0.2, e)), 21.45), (*uv(*at(s1 - 0.2, e)), 21.45), (*uv(*at(s1 - 0.2, -5.5)), 21.6), (*uv(*at(s0 + 0.2, -5.5)), 21.6)], ROOF, (0, 0, 1))
    for s in (s0, s1): g = -1 if s == s0 else 1; T.face('plaster', [(*uv(*at(s, 0.3)), 17.5), (*uv(*at(s, -5.5)), 17.5), (*uv(*at(s, -5.5)), 21.55), (*uv(*at(s, 0.3)), 21.55)], OCH, (d[0] * g, d[1] * g, 0))
    vault(T, 'metal', uv(*at((s0 + s1) / 2, e - 0.35)), uv(*at((s0 + s1) / 2, -5.5)), [(2.25 * math.cos(a), 21.9 + 1.55 * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))], ROOF, long=9)
    c0, c1 = at((s0 + s1) / 2 - 1.7, e + 0.02), at((s0 + s1) / 2 + 1.7, e + 0.02); rn = 0.32 * max(3, round((fl - g0) / 0.16)); steps(S, k, c1, c0, rn, g0, fl, dim(G, 1.08), crest=0.0)
    for g in (-1, 1): p = at((s0 + s1) / 2 + g * 2.05, e + rn * 0.5); a_, b_ = uv(*at((s0 + s1) / 2 + g * 2.05 - 0.32, e)), uv(*at((s0 + s1) / 2 + g * 2.05 + 0.32, e + rn)); T.box('stone', a_[0], b_[0], a_[1], b_[1], g0 - 0.5, fl + 0.3, G, 'b'); c = uv(*at((s0 + s1) / 2 + g * 2.05, e + rn - 0.5)); T.box('metal', c[0] - 0.13, c[0] + 0.13, c[1] - 0.13, c[1] + 0.13, fl + 0.3, fl + 2.2, IRON, 'b'); T.box('lamp', c[0] - 0.22, c[0] + 0.22, c[1] - 0.22, c[1] + 0.22, fl + 2.2, fl + 3.0, 0xffe6b8, 'b', True); T.box('metal', c[0] - 0.27, c[0] + 0.27, c[1] - 0.27, c[1] + 0.27, fl + 3.0, fl + 3.12, IRON, ''); S.post(*at((s0 + s1) / 2 + g * 2.05, e + rn - 0.4), 0.4, fl + 3)


tower(*T1, 21); tower(*T2, 23)
# the corner at the lane: a block of its own, higher, with ribs of stone up its two sides
C0 = 49.6; Q = T.front(uv(*at(C0)), uv(*at(L)), 22.0, 0.8, OCH, proud=0.75, seed=31, yg=lambda s: 1.9, foot=0.9); Q.zone(0, 12.6, G, 'ashlar'); [Q.win(Q.L / 2, 1.0, y0, y1, panes=(2, 3), depth=0.3, case=0.0, sill=TR) for y0, y1 in ((4.6, 7.4), (9.2, 11.5), (13.9, 16.0), (18.4, 19.9))]; Q.done(ends='lr', cap=False)
for s in (0.36, Q.L - 0.36): Q.box('plaster', s - 0.36, s + 0.36, 0, 0.16, 12.6, 22.7, TR, 'b')
Q.box('plaster', -0.05, Q.L + 0.05, -0.4, 0.22, 21.7, 22.05, TR, '')

# ---------------------------------------------------------------- the long side to the theatre's lane, its end to the north
EA, EB = (-107.55, 9649.6), (-109.5, 9559.0); LE = math.dist(EA, EB); GE = storey(3.7, 4.4, 7.4, 1.75, case=0.0, panes=(3, 4), depth=0.35, string=None, stone=G); FE = [GE, storey(8.3, 9.0, 11.6, 1.75, case=0.0, panes=(3, 3), depth=0.35, string=(0.4, 0.14)), storey(13.0, 13.9, 16.0, 1.7, case=0.0, panes=(3, 2), depth=0.3, string=(0.4, 0.2))]
E1, ate, ne = palace(S, k, f, EA, EB, 3.7, 17.9, OCH, [(3.4, 30.4, 0.0, 9), (30.4, 36.2, 0.5, 2, dict(up=3.2, doors={0: (None, 1.7, 6.8, 2.9)})), (36.2, 62.2, 0.0, 9), (62.2, 68.0, 0.5, 2, dict(up=3.2)), (68.0, LE, 0.0, 8)], FE, seed=5, pipes=(3.8, 36.5, 68.3), **dict(O, sill=TR)); de = ((EB[0] - EA[0]) / LE, (EB[1] - EA[1]) / LE)
for s0, s1, m in ((3.4, 30.4, 9), (36.2, 62.2, 9), (68.0, LE - 0.2, 8)):
    for i in range(m): dormer(ate(s0 + (s1 - s0) * (i + 0.5) / m, 0.0), de, ne, 18.25, 80 + i + int(s0))
    for i in range(m + 1): s = min(max(s0 + (s1 - s0) * i / m, s0 + 0.3), s1 - 0.3); c = uv(*ate(s, 0.42)); T.box('plaster', c[0] - 0.14, c[0] + 0.14, c[1] - 0.3, c[1] + 0.3, 8.3, 12.6, OCH, 'b'); [F.box('plaster', c[0] - 0.05, c[0] + 0.2, c[1] - 0.24 + 0.24 * j, c[1] - 0.08 + 0.24 * j, 12.05, 12.5, TR, 'b') for j in range(3)]
Q = T.front(uv(*ate(0)), uv(*ate(3.4)), 22.0, 0.8, OCH, proud=0.75, seed=33, yg=lambda s: 1.8, foot=0.9); Q.zone(0, 12.6, G, 'ashlar'); [Q.win(Q.L / 2 + 0.1, 0.95, y0, y1, panes=(2, 3), depth=0.3, case=0.0, sill=TR) for y0, y1 in ((4.6, 7.4), (9.2, 11.5), (13.9, 16.0), (18.4, 19.9))]; Q.done(ends='lr', cap=False)
for s in (0.36, 1.0, Q.L - 0.36): Q.box('plaster', s - 0.3, s + 0.3, 0, 0.16, 12.6, 22.7, TR, 'b')
Q.box('plaster', -0.05, Q.L + 0.05, -0.4, 0.22, 21.7, 22.05, TR, ''); a, b = uv(*at(C0, 0.7)), uv(-107.0, 9646.3); T.box('plaster', a[0], b[0], b[1], a[1], 17.5, 21.95, OCH, 'b'); T.box('plaster', b[0] - 3.4, b[0] - 0.4, b[1] - 0.6, b[1] + 0.4, 21.9, 23.4, TR, 'b')
NA, NB = (-109.4, 9558.95), (-126.35, 9559.5); LN = math.dist(NA, NB); m = LN / 2; top = [(0, 20.7), (1.7, 20.7), *[(m + (m - 1.7) * math.cos(a), 20.7 + 3.6 * math.sin(a)) for a in (math.pi * (1 - i / 12) for i in range(1, 12))], (LN - 1.7, 20.7), (LN, 20.7)]
Q = T.front(uv(*NA), uv(*NB), top, 1.0, OCH, proud=0.3, seed=35, yg=lambda s: 2.0, foot=0.9, lit=0.15); q = twin(F, Q); Q.zone(0, 5.2, G, 'ashlar')
for s, w in ((3.2, 1.9), (m, 1.9), (LN - 3.2, 1.6)):
    Q.win(s, 0.9, 2.7, 3.5, panes=(2, 1), depth=0.3, sill=None, curtain=False, lit=False); [Q.win(s, w, y0 + (0.0 if s != m else 0.5), y1 + (0.0 if s != m else 0.5), panes=(3, 4), depth=0.3, case=0.0, sill=TR) for y0, y1 in ((5.9, 8.5), (10.0, 12.4), (13.9, 16.0))]
[Q.win(m + 0.62 * e, 0.4, 19.6, 21.6, panes=(1, 3), depth=0.3, case=0.0, sill=None, curtain=False, lit=False) for e in (-1, 0, 1)]; Q.done(ends='lr', cap=False); Q.copings(ROOF, t=0.14, p=0.2, back=-0.5, part='metal')
A2, B2 = curve(m, m - 2.6, 19.0, 19.2, 23.3, 14), curve(m, m - 2.9, 19.0, 19.2, 23.0, 14); ring(q, 'plaster', A2, B2, 0.09, TR); [Q.box('plaster', m + g * (m - 0.85) - 0.8, m + g * (m - 0.85) + 0.8, 0, 0.14, 16.8, 21.0, TR, 'b') for g in (-1, 1)]

# ---------------------------------------------------------------- the new part to the north: round arches at the ground, quiet rows of windows over them
QA, QB = (-126.4, 9561.6), (-167.1, 9562.6); LQ = math.dist(QA, QB); NEW = dim(OCH, 1.04); Q = T.front(uv(*QA), uv(*QB), 20.8, 1.2, NEW, proud=0.0, seed=41, yg=lambda s: M.ground(QA[0] + (QB[0] - QA[0]) * s / LQ, 9560.8), foot=0.92, lit=0.25); m = 14
for i in range(m):
    s = LQ * (i + 0.5) / m; gy = Q.yg(s); Q.win(s, 1.9, gy + 0.25, gy + 4.4, panes=(2, 4), head='round', rise=0.95, frame=0x4f4a46, depth=0.45, case=0.0, sill=None, curtain=False, lit=i % 3 == 1)
    for y in (8.4, 12.3, 16.0): Q.win(s - 0.55 if i % 2 else s + 0.55, 1.15, y, y + 2.1, panes=(1, 1), frame=0x5a5550, depth=0.32, case=0.0, sill=None)
Q.done(cap=False); Q.box('metal', 0, LQ, -0.4, 0.14, 20.55, 20.85, 0x9a9b98, ''); a, b = uv(-167.1, 9562.6), uv(-126.0, 9574.0); T.face('metal', [(a[0], a[1], 20.7), (b[0], a[1] - 0.9, 20.7), (b[0], b[1], 20.7), (a[0], b[1], 20.7)], 0x8c8f90, (0, 0, 1)); T.box('metal', a[0] + 8, a[0] + 22, a[1] + 3, b[1] - 1.5, 20.6, 22.6, 0xa3a5a4, 'b')
# the old end by the tracks
WA, WB, WC = (-167.1, 9560.9), (-182.9, 9561.2), (-184.9, 9577.0); FW = [storey(3.7, 5.2, 7.6, 1.7, case=0.0, panes=(3, 3), depth=0.3, string=None), storey(8.3, 9.4, 11.8, 1.7, case=0.0, panes=(3, 3), depth=0.3, string=None), storey(13.0, 13.9, 16.0, 1.7, case=0.0, panes=(3, 2), depth=0.3, string=(0.4, 0.2))]
palace(S, k, f, WA, WB, 4.6, 20.8, OCH, [(0, 15.8, 0, 4)], FW, seed=7, **O); palace(S, k, f, WB, (-184.9, 9577.0), 4.6, 20.8, OCH, [(0, 15.8, 0, 4)], FW, seed=8, **O)
a, b = uv(-184.6, 9561.2), uv(-166.8, 9577.0); m_ = uv(-175.5, 9569.5); [T.face('metal', [(*p, 20.95), (*q_, 20.95), (*m_, 24.6)], ROOF, (sum(c[0] for c in (p, q_)) / 2 - m_[0], sum(c[1] for c in (p, q_)) / 2 - m_[1], 9)) for p, q_ in zip(((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])), ((b[0], a[1]), (b[0], b[1]), (a[0], b[1]), (a[0], a[1])))]
a, b = uv(-182.5, 9567.5), uv(-176.0, 9576.4); T.box('plaster', a[0], b[0], a[1], b[1], 20.8, 28.2, OCH, 'b'); T.box('metal', a[0] - 0.3, b[0] + 0.3, a[1] - 0.3, b[1] + 0.3, 28.1, 28.7, ROOF, '')

# ---------------------------------------------------------------- roofs, and the courtyard's plain walls as one sees them from the air
SEC_ = [(-0.55, 17.95), (0.9, 20.7), (4.0, 22.4), (9.0, 23.6), (13.6, 22.5), (16.2, 20.4), (17.0, 17.95)]          # (metres in from the front, height)
sN = lambda s, e: uv(*ate(s, e)); vault(T, 'metal', sN(3.0, 0), sN(LE - 0.3, 0), [(o, y) for o, y in SEC_], ROOF, sharp=0.93, ends='b', endpart='plaster', endcol=OCH)
SS = [(-0.55, 17.95), (0.9, 20.7), (4.2, 22.5), (11.0, 23.6), (16.6, 22.4), (19.6, 20.2), (20.6, 17.95)]; vault(T, 'metal', uv(*at(-0.4, 0)), uv(*at(L - 1.2, 0)), [(o, y) for o, y in SS], ROOF, sharp=0.93, ends='ab', endpart='plaster', endcol=OCH)
WO_ = [(-166.4, 17.95), (-167.2, 20.6), (-169.8, 22.3), (-173.5, 23.7), (-178.4, 22.4), (-180.8, 20.6), (-181.8, 17.95)]; z0, z1 = uv(0, 9577.0)[1], uv(0, 9650.8)[1]; vault(T, 'metal', (0, z0), (0, z1), sorted((uv(x, 0)[0], y) for x, y in WO_), ROOF, sharp=0.93, ends='a', endpart='plaster', endcol=OCH)
def yard(a, b, seed):
    Q = T.front(uv(*a), uv(*b), 17.95, 2.5, dim(OCH, 1.06), seed=seed, proud=0.0, lit=0.2); m = max(1, round(Q.L / 3.6)); [Q.win(Q.L * (i + 0.5) / m, 1.5, y0, y1, panes=(2, 3), depth=0.18, sill=None, curtain=False) for i in range(m) for y0, y1 in ((4.6, 7.2), (9.0, 11.4), (13.6, 15.8))]; Q.done(cap=False)
yard((-126.0, 9573.7), (-124.7, 9629.4), 91); yard((-165.5, 9630.2), (-166.8, 9574.6), 92); yard((-124.7, 9629.4), (-165.5, 9630.2), 93); a, b = uv(-166.8, 9574.2), uv(-126.0, 9574.2); T.box('plaster', a[0], b[0], a[1] - 0.3, a[1], 2.5, 20.7, dim(OCH, 1.06), 'nb')
a, b = uv(-157.5, 9596.8), uv(-133.0, 9615.2); T.box('plaster', a[0], b[0], a[1], b[1], 2.5, 11.4, dim(OCH, 1.02), 'bt'); mz = (a[1] + b[1]) / 2; [T.face('glass', [(a[0], v_, 11.4), (b[0], v_, 11.4), (b[0], mz, 13.6), (a[0], mz, 13.6)], 0xa9bcc8, (0, v_ - mz, 9)) for v_ in (a[1], b[1])]
for s, y in ((8, 23.2), (24, 23.4), (33, 23.4)): c = uv(*at(s, -10.0)); T.box('plaster', c[0] - 0.8, c[0] + 0.8, c[1] - 0.6, c[1] + 0.6, y - 1.0, y + 1.7, TR, 'b')
for s in (12, 26, 45, 58, 74, 86): c = uv(*ate(s, -9.0)); T.box('plaster', c[0] - 0.6, c[0] + 0.6, c[1] - 0.8, c[1] + 0.8, 22.6, 25.2, TR, 'b')
Q = T.front(uv(*at(20.5)), uv(*at(38.5)), 25, 20, 0xffffff, proud=-3.0); sign(Q, 9.0, 23.0, 'HOTEL  GRAND  CENTRAL', 0.95, 0xfff0d8, 0.08, part='lamp', lit=True); [T.bar('metal', (*uv(*at(21.5 + 3 * i, -3.05)), 21.8), (*uv(*at(21.5 + 3 * i, -3.05)), 24.0), 0.06, 0.06, IRON) for i in range(6)]
k.shade(1.8, 24, 0.72, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
S.save({'main': k, 'fine': f})
