"""Helsinki Central Station (Eliel Saarinen, 1919): the granite front with its great arch and the four lantern bearers, the clock tower, the wings, the offices along
the tracks and the glass roof between them; the map's house of one height goes. Measured on the laser scan of 2008, the fronts read off street photographs.

    /tmp/bv/bin/python tools/hel/blender/station.py
"""
import math

from hel import GOLD, IRON, Kit, Site, dim, paved, steps
from palace import palace, storey
from shapes import block, curve, reveal, ribs, ring, vault

X, Z = -214.1, 9680.0
S = Site('station', (X, Z), 4.0); k, f, g = Kit(S.y0), Kit(S.y0), Kit(S.y0); t = S.turn(k, S.o, 0, f); q = t.small()
G, GD, COP, ROOF, BRONZE, OCH = 0xc49a86, 0xa67f6e, 0x7fc0ab, 0x4d5459, 0x54463c, 0xe0bd88
S.house(166, X, 9700, hide=True, r=170, reach=150)
u = lambda x: x - X; v = lambda z: z - Z

# ---- the front: its arch in rings, the great window with the clock, the canopy, the doors
ZF = 9793.3; W = 11.0; F = t.front((-W, v(ZF)), (W, v(ZF)), 25.0, 3.6, G, part='ashlar', proud=0.0); M = W; Y0 = 4.0
out = [curve(M, 10.8 - 0.44 * i, 8.4, 14.4 - 0.36 * i, 25.2 - 0.8 * i) for i in range(7)]
rim = curve(M, 11.25, 8.4, 14.4, 25.75); reveal(F, 'metal', rim, -1.4, 0.75, COP, False); ring(F, 'metal', rim, out[0], 0.75, COP); reveal(F, 'metal', out[0], 0.45, 0.75, dim(COP, 0.85))
for i in range(6):
    o = 0.45 - 0.13 * i; ring(F, 'ashlar', out[i], out[i + 1], o, dim(G, 1.03 - 0.02 * (i % 2)), 1, i); reveal(F, 'ashlar', out[i + 1], o - 0.13, o, dim(G, 0.8))
A, B, C = out[6], curve(M, 6.0, 8.4, 12.7, 18.7), curve(M, 5.5, 8.4, 12.4, 17.9); D = curve(M, 5.0, 8.4, 12.1, 17.1)
ring(F, 'ashlar', A, B, -0.33, dim(G, 1.06), 1, 3); reveal(F, 'ashlar', B, -0.7, -0.33, dim(G, 0.85)); ring(F, 'plaster', B, C, -0.7, dim(GOLD, 0.62)); reveal(F, 'plaster', C, -1.0, -0.7, dim(GOLD, 0.45)); ring(F, 'ashlar', C, D, -1.0, dim(G, 0.96)); reveal(F, 'ashlar', D, -1.5, -1.0, dim(G, 0.8))
Dt = lambda s: max([y for (a, _), (b, _), y in ((p, r, p[1] + (r[1] - p[1]) * (s - p[0]) / (r[0] - p[0] or 1)) for p, r in zip(D[1:], D[2:-1])) if a - 1e-6 <= s <= b + 1e-6] or [8.4])
for p, r in zip(D[1:], D[2:-1]): F.quad('glass', [(p[0], -1.5, 8.4), (r[0], -1.5, 8.4), (r[0], -1.5, r[1]), (p[0], -1.5, p[1])], lambda a, b, y: 0x8a7a63 if y < 9 else 0x5d6472, F.dirs()[0])
for i in range(1, 12): s = M - 5 + 10 * i / 12; F.box('metal', s - 0.07, s + 0.07, -1.5, -1.25, 8.4, Dt(s), BRONZE, 'bt')
for i in range(1, 10):
    y = 8.4 + 0.87 * i; xs = [s / 20 for s in range(int(20 * (M - 5)), int(20 * (M + 5)) + 1) if Dt(s / 20) > y]
    if xs: F.box('metal', xs[0], xs[-1], -1.5, -1.32, y - 0.04, y + 0.04, BRONZE, 'lr')
F.box('metal', M - 0.95, M + 0.95, -1.5, -1.05, 10.2, 12.1, BRONZE, ''); n = 16; cc = F.dirs()[0]
E = [(M + 0.72 * math.cos(2 * math.pi * i / n), 11.15 + 0.72 * math.sin(2 * math.pi * i / n)) for i in range(n)]
for i in range(1, n - 1): F.quad('lamp', [(E[0][0], -1.03, E[0][1]), (E[i][0], -1.03, E[i][1]), (E[i + 1][0], -1.03, E[i + 1][1])], 0xfff3dc, cc, True)
F.box('metal', M - 0.04, M + 0.04, -1.03, -1.0, 11.1, 11.72, IRON, ''); F.box('metal', M - 0.42, M + 0.03, -1.03, -1.0, 11.11, 11.19, IRON, '')
F.box('ashlar', 0, 2 * W, -1.5, 0.0, 7.4, 8.4, G, 'b')                                       # (the beam under it, behind the canopy)
for s0, s1 in ((0, 1.6), (4.6, 5.6), (8.4, 9.4), (12.6, 13.6), (16.4, 17.4), (20.4, 22.0)): F.box('ashlar', s0, s1, -1.5, 0.0, 3.6, 7.4, dim(G, 0.9), 'bt')
for s0, s1 in ((1.6, 4.6), (5.6, 8.4), (9.4, 12.6), (13.6, 16.4), (17.4, 20.4)):
    F.quad('lamp', [(s0, -1.45, 4.0), (s1, -1.45, 4.0), (s1, -1.45, 7.4), (s0, -1.45, 7.4)], lambda a, b, y: 0xa87c4e if y < 5 else 0xe6b878, cc, True)
    m = max(2, round((s1 - s0) / 0.95))
    for i in range(m + 1): s = s0 + (s1 - s0) * i / m; F.box('wood', s - 0.09, s + 0.09, -1.45, -1.3, 4.0, 7.4, 0x6a4733, 'bt')
    for y in (4.0, 6.35, 7.25): F.box('wood', s0, s1, -1.45, -1.32, y, y + (0.5 if y < 5 else 0.14), 0x6a4733, 'lr')
F.box('metal', 0.1, 2 * W - 0.1, 0.0, 5.4, 7.55, 7.75, dim(COP, 0.55), ''); F.mould(0.0, 2 * W, 7.55, [(5.4, 0.0), (5.5, 0.05), (5.5, 0.55), (5.75, 0.62), (5.75, 0.85), (0.0, 1.05)], COP, 'metal', ends=False)
for s, sg in ((0.0, -1), (2 * W, 1)): F.quad('metal', [(s, 0, 7.55), (s, 5.5, 7.55), (s, 5.75, 8.4), (s, 0, 8.6)], COP, (sg, 0, 0))
for i in range(44): s = 0.25 + (2 * W - 0.5) * i / 43; F.kf and q.box('metal', *(lambda p: (p[0] - 0.05, p[0] + 0.05, p[1] - 0.03, p[1] + 0.05))(t.P(s - W, v(ZF) + 5.5)), 7.35, 7.62, COP, '')
for i in range(9): F.box('lamp', 1.2 + 2.45 * i - 0.3, 1.2 + 2.45 * i + 0.3, 1.6, 2.2, 7.5, 7.56, 0xffe2b0, 't', True)
fs = q.front((-W, v(ZF)), (W, v(ZF)), 25, 4, G, proud=0.0); fs.sign(M, 8.66, 'RAUTATIEASEMA  JÄRNVÄGSSTATION', 0.52, dim(COP, 1.05), 0.08, o=5.2)
for s in (0.5, 7.4, 14.6, 21.5): k.tube('metal', [F.P(s, 5.3, 8.3), F.P(s, 0.0, 11.4 if 5 < s < 17 else 10.0)], 0.035, IRON, 5) if s in (0.5, 21.5) else None
vault(t, 'metal', (0, v(9755.5)), (0, v(ZF)), [(o, y) for o, y in ((-10.6, 14.2), (-10.45, 16.6), (-9.6, 18.8), (-8.3, 20.7), (-6.5, 22.2), (-4.4, 23.25), (-2.2, 23.9), (0, 24.1), (2.2, 23.9), (4.4, 23.25), (6.5, 22.2), (8.3, 20.7), (9.6, 18.8), (10.45, 16.6), (10.6, 14.2))], ROOF, ends='a', endcol=dim(COP, 0.9))
for i in range(12):
    z = v(9757 + 3.1 * i); q.tube('metal', [(o, z, y + 0.03) for o, y in ((-10.45, 16.6), (-9.6, 18.8), (-8.3, 20.7), (-6.5, 22.2), (-4.4, 23.25), (-2.2, 23.9), (0, 24.1), (2.2, 23.9), (4.4, 23.25), (6.5, 22.2), (8.3, 20.7), (9.6, 18.8), (10.45, 16.6))], 0.05, dim(ROOF, 1.2), 4)
t.lathe('metal', 0, v(ZF) - 1.2, [(0.09, 25.2), (0.06, 31.5), (0.1, 31.6), (0.02, 31.8)], 0xe8e6e0, 7)


# ---- the two towers beside it and the men with the lanterns
def bearer(u0, z, y0=5.5):
    """A giant grown out of the wall's own blocks, a lit globe in his hands."""
    c, d = dim(G, 1.04), dim(G, 0.94)
    for i in range(6): w = 1.62 - 0.07 * i; y = y0 + 0.92 * i; t.box('stone', u0 - w / 2, u0 + w / 2, z - 0.35, z + 0.52 - 0.03 * i, y, y + 0.9, dim(G, 0.98 + 0.05 * (i % 2)), 'b')
    b = y0 + 5.5; block(t, 'stone', u0, z + 0.05, 1.25, 0.95, 1.5, 1.05, b, b + 0.8, c, False, 0.2); block(t, 'stone', u0, z + 0.05, 1.5, 1.05, 1.72, 0.95, b + 0.8, b + 1.35, c, False, 0.24); block(t, 'stone', u0, z, 1.72, 0.95, 0.6, 0.55, b + 1.35, b + 1.68, c, False, 0.16)
    t.lathe('stone', u0, z + 0.06, [(0.2, b + 1.6), (0.22, b + 1.8), (0.33, b + 1.92), (0.37, b + 2.16), (0.34, b + 2.4), (0.2, b + 2.56), (0.0, b + 2.6)], c, 9); t.box('stone', u0 - 0.06, u0 + 0.06, z + 0.3, z + 0.46, b + 2.02, b + 2.24, c, '')
    t.lathe('stone', u0, z + 0.02, [(0.41, b + 2.14), (0.42, b + 2.36), (0.26, b + 2.62), (0.0, b + 2.68)], d, 9)
    for s in (-1, 1): t.tube('stone', [(u0 + s * 0.78, z + 0.05, b + 1.2), (u0 + s * 0.86, z + 0.28, b + 0.55), (u0 + s * 0.42, z + 0.9, b + 0.3)], 0.2, c, 7)
    t.lathe('lamp', u0, z + 1.12, [(0.0, b - 0.05), (0.36, b + 0.1), (0.52, b + 0.4), (0.52, b + 0.62), (0.36, b + 0.92), (0.0, b + 1.05)], 0xffefcf, 12)
    for g0 in (0.18, 0.5): q.lathe('metal', u0, z + 1.12, [(0.535 - 0.1 * (g0 < 0.3), b + g0 - 0.03), (0.545 - 0.08 * (g0 < 0.3), b + g0 + 0.03)], IRON, 12, cap=False)


for sg in (-1, 1):
    c, zz = sg * 14.35, v(9788.9); block(t, 'ashlar', c, zz, 7.9, 15.2, 7.7, 15.0, 3.4, 15.8, G, True, 1.0, rows=(5.5, 9.0, 12.5)); block(t, 'stone', c, v(9793.6), 8.3, 6.8, 8.1, 6.6, 3.4, 5.6, dim(G, 1.03), True, 1.1)
    y = 15.8
    for w, h in ((8.5, 0.45), (7.3, 1.05), (6.5, 0.35), (5.0, 0.6)): block(t, 'metal', c, zz, w, w + 7.2, w - 0.35, w + 6.8, y, y + h, COP if h != 1.05 else dim(COP, 0.88), True, 1.0); y += h
    for i in range(13): a = c - 3.0 + 0.5 * i; q.box('metal', a - 0.06, a + 0.06, zz + 7.0, zz + 7.22, 16.3, 17.25, dim(COP, 1.08), '')
    for d in (-1.15, 1.15): bearer(c + sg * 0.2 + d, v(9796.3))
    S.post(X + c - 2.5, 9796.6, 1.3, 8.0); S.post(X + c + 2.5, 9796.6, 1.3, 8.0)


# ---- the wings beside: tall windows between granite pillars, a copper gutter, the round-backed roof and its copper ends
SEC = [(9781.6, 15.7), (9780.6, 16.6), (9779.0, 17.7), (9777.0, 18.8), (9775.0, 19.8), (9773.0, 20.5), (9771.0, 20.8), (9769.0, 20.5), (9767.0, 19.6), (9765.2, 18.2), (9763.8, 16.4)]
def wing(a, b, blk, seed):
    """South front from x a to b; blk: (s0, s1) of its solid end block."""
    F = t.front((u(a), v(9781.6)), (u(b), v(9781.6)), 15.4, 3.4, G, part='ashlar', proud=0.15, seed=seed, lit=0.5); L = b - a; s0, s1 = (blk[1], L) if blk[0] == 0 else (0, blk[0]); n = 8; w = (s1 - s0) / n
    for i in range(n):
        s = s0 + w * (i + 0.5); F.win(s, w * 0.62, 5.2, 12.3, panes=(4, 7), frame=BRONZE, fw=0.09, mull=0.12, bar=0.055, depth=0.55, sill=dim(G, 1.08), curtain=False)
        for e in (-0.36, 0.36): F.box('ashlar', s + w * e - 0.14, s + w * e + 0.14, 0, 0.14, 4.4, 12.9, dim(G, 1.05), 'b')
        F.box('stone', s - 0.3, s + 0.3, 0, 0.12, 13.2, 13.9, dim(G, 1.1), '')
    m = (blk[0] + blk[1]) / 2; F.box('ashlar', blk[0], blk[1], 0, 0.55, 3.4, 15.0, dim(G, 1.02), 'b'); F.box('stone', blk[0] - 0.05, blk[1] + 0.05, 0, 0.62, 15.0, 15.25, dim(G, 1.1), '')
    for e in (-1.7, -1.0, 1.0, 1.7): F.box('ashlar', m + e - 0.2, m + e + 0.2, 0.55, 0.8, 5.0, 14.2, dim(G, 1.07), 'b')
    F.box('glass', m - 0.55, m + 0.55, 0.55, 0.58, 6.2, 12.6, 0x4d5666, '')
    F.mould(0, L, 12.75, [(0.0, 0), (0.1, 0.05), (0.1, 0.25), (0.0, 0.32)], dim(G, 1.08), 'stone'); F.plinth(0.9, dim(G, 0.92), 0.12); F.done()
    F.mould(0, L, 15.35, [(0.0, 0), (0.3, 0.05), (0.62, 0.3), (0.7, 0.35), (0.7, 0.62), (0.0, 0.75)], COP, 'metal')
wing(-270.6, -232.4, (0, 6.2), 3); wing(-195.8, -157.8, (31.8, 38.0), 5)
for a, b, e in ((-271.0, -224.0, 'a'), (-204.2, -157.6, 'b')):
    vault(t, 'metal', (u(a), 0), (u(b), 0), [(-v(z), y) for z, y in SEC], [COP] + [ROOF] * (len(SEC) - 2), ends=e, endpart='metal', endcol=COP, foot=15.3)
    s = u(a) if e == 'a' else u(b); g0 = -1 if e == 'a' else 1                                # (the copper gable's own rim and ribs)
    for (z0, y0), (z1, y1) in zip(SEC, SEC[1:]): t.bar('metal', (s + g0 * 0.2, v(z0), y0), (s + g0 * 0.2, v(z1), y1), 0.55, 0.4, dim(COP, 1.06))
    for z in (9768, 9771, 9774): t.box('metal', s, s + g0 * 0.14, v(z) - 0.35, v(z) + 0.35, 15.6, 19.0, dim(COP, 0.85), 'b')
    for i in range(1, 15): x = u(a) + (b - a) * i / 15; q.tube('metal', [(x, v(z), y + 0.03) for z, y in SEC[1:]], 0.045, dim(ROOF, 1.2), 4)
F = t.front((u(-157.7), v(9781.6)), (u(-157.7), v(9764.6)), 15.5, 2.0, G, part='ashlar', proud=0.1, seed=7)
for i in range(3): F.win(6.4 + 2.0 * i, 1.2, 6.2, 12.4, panes=(3, 7), frame=BRONZE, bar=0.05, depth=0.5, sill=dim(G, 1.08), curtain=False)
F.door(8.4, 1.6, 2.5, 5.2, col=0x6a4733, depth=0.5); ribs(F, 0.2, 4.6, 2.2, 14.6, 4, G, 0.25, cap=0.25); ribs(F, 12.4, 16.6, 2.2, 14.6, 4, G, 0.25, cap=0.25); F.mould(0, F.L, 12.9, [(0.0, 0), (0.1, 0.05), (0.1, 0.25), (0.0, 0.32)], dim(G, 1.08), 'stone'); F.done(); F.mould(0, F.L, 15.4, [(0.0, 0), (0.3, 0.05), (0.6, 0.3), (0.6, 0.5), (0.0, 0.6)], COP, 'metal')
F = t.front((u(-270.7), v(9759.5)), (u(-270.7), v(9781.6)), 15.5, 3.4, G, part='ashlar', proud=0.1, seed=8, lit=0.4)
for i in range(3): F.win(7.6 + 2.9 * i, 1.9, 5.2, 12.4, panes=(4, 7), frame=BRONZE, bar=0.05, depth=0.5, sill=dim(G, 1.08), curtain=False)
ribs(F, 0.6, 5.6, 3.6, 14.6, 4, G, 0.28, cap=0.25); ribs(F, 16.4, 21.6, 3.6, 14.6, 4, G, 0.28, cap=0.25); F.mould(0, F.L, 12.9, [(0.0, 0), (0.1, 0.05), (0.1, 0.25), (0.0, 0.32)], dim(G, 1.08), 'stone'); F.done(); F.mould(0, F.L, 15.4, [(0.0, 0), (0.3, 0.05), (0.6, 0.3), (0.6, 0.5), (0.0, 0.6)], COP, 'metal')
t.face('metal', [(u(-252), v(9740.3), 15.8), (u(-161.5), v(9740.3), 15.8), (u(-161.5), v(9764.2), 16.4), (u(-252), v(9764.2), 16.4)], 0xa9a7a4, (0, 0, 1))
for x in (-240, -228, -200, -188, -176): t.box('metal', u(x) - 1.3, u(x) + 1.3, v(9750) - 1.6, v(9750) + 1.6, 15.8, 17.6, 0x8d8f92)

# ---- the block at its north-west corner, copper in steps
x0, x1, z0, z1 = -274.0, -251.6, 9740.3, 9759.4
for a, b, nn in (((x0, z0), (x0, z1), 5), ((x0, z1), (-270.7, z1), 0), ((x1, z0), (x0, z0), 6)):
    F = t.front((u(a[0]), v(a[1])), (u(b[0]), v(b[1])), 17.6, 3.4, G, part='ashlar', proud=0.05, seed=9, lit=0.3); w = F.L / max(1, nn)
    for i in range(nn):
        if w > 3: F.win(w * (i + 0.5), 2.0, 5.0, 8.4, panes=(3, 3), frame=BRONZE, depth=0.45, curtain=False); F.win(w * (i + 0.5), 2.0, 10.2, 15.6, panes=(3, 5), frame=BRONZE, depth=0.45, curtain=False); F.box('ashlar', w * i - 0.3 if i else 0, w * i + 0.4, 0, 0.3, 4.2, 16.6, dim(G, 1.05), 'b')
    F.done()
y = 17.6; cx, cz = u((x0 + x1) / 2), v((z0 + z1) / 2)
for w, h, c in ((23.4, 0.7, COP), (22.0, 1.5, dim(COP, 0.88)), (20.6, 0.5, COP), (17.6, 1.7, ROOF), (13.0, 0.6, ROOF)): block(t, 'metal', cx, cz, w, w - 3.3, w - 0.6 if h < 1.6 else w - 3.4, w - 3.9 if h < 1.6 else w - 6.7, y, y + h, c); y += h

# ---- the clock tower
cx, cz, w0 = u(-162.7), v(9759.7), 9.4
block(t, 'ashlar', cx, cz, w0 + 0.7, w0 + 0.7, w0 + 0.5, w0 + 0.5, 1.6, 4.4, dim(G, 0.95)); block(t, 'ashlar', cx, cz, 8.5, 8.5, 7.5, 7.5, 4.4, 41.6, dim(G, 0.97), True, rows=(8, 14, 20, 26, 32, 38))
for a in (-1, 1):
    for b in (-1, 1):
        for y0, y1, e0, e1 in ((4.4, 40.6, w0 / 2 - 1.15, w0 / 2 - 1.65),): 
            for i in range(6): r0, r1 = i / 6, (i + 1) / 6; p, r = e0 + (e1 - e0) * (r0 + r1) / 2, 2.3 - 0.12 * i; block(t, 'ashlar', cx + a * p, cz + b * p, r, r, r - 0.1, r - 0.1, y0 + (y1 - y0) * r0, y0 + (y1 - y0) * r1, dim(G, 1.02 + 0.02 * (i % 2)), i == 5)
        y = 40.6
        for r, h, c in ((2.2, 0.5, COP), (1.95, 2.4, dim(COP, 0.95)), (2.05, 0.35, COP), (1.3, 1.1, COP)): block(t, 'metal', cx + a * 3.15, cz + b * 3.15, r, r, r - 0.12 if h < 1 or h > 2 else 0.5, r - 0.12 if h < 1 or h > 2 else 0.5, y, y + h, c, True, 0.3); y += h
for i in range(4):
    r = t.turn((cx, cz), 90 * i)
    for e in (-1.15, 0.0, 1.15): r.box('ashlar', e - 0.27, e + 0.27, 3.6, 4.28, 4.4, 36.5, dim(G, 1.05), 'bn'); r.box('metal', e - 0.32, e + 0.32, 3.5, 4.35, 36.5, 37.4, dim(COP, 0.95), 'n')
    for y in (10, 16, 22, 28, 34):
        for e in (-0.58, 0.58): r.box('glass', e - 0.2, e + 0.2, 3.8, 4.02 - 0.012 * (y - 8), y, y + 2.4, 0x3f4553, 'bn')
    r.box('ashlar', -2.0, 2.0, 3.4, 3.95, 38.0, 41.0, dim(G, 1.03), 'n')
    r.box('metal', -1.55, 1.55, 2.5, 3.22, 45.0, 48.4, dim(COP, 1.05), 'n')                                                 # (the clock on each side)
    E = [(1.18 * math.cos(2 * math.pi * j / 18), 46.7 + 1.18 * math.sin(2 * math.pi * j / 18)) for j in range(18)]
    for j in range(1, 17): r.face('lamp', [(E[0][0], 3.25, E[0][1]), (E[j][0], 3.25, E[j][1]), (E[j + 1][0], 3.25, E[j + 1][1])], 0xfff3dc, (0, 1, 0), True)
    r.box('metal', -0.05, 0.05, 3.25, 3.3, 46.65, 47.65, IRON, 'n'); r.box('metal', -0.05, 0.62, 3.25, 3.3, 46.64, 46.76, IRON, 'n')
    for j in range(12): c, s = math.cos(math.pi * j / 6), math.sin(math.pi * j / 6); r.small().box('metal', c * 1.03 - 0.05, c * 1.03 + 0.05, 3.25, 3.29, 46.7 + s * 1.03 - 0.05, 46.7 + s * 1.03 + 0.05, IRON, 'n')
for a, b, y0, y1, c in ((7.3, 7.0, 41.6, 42.3, COP), (6.6, 6.2, 42.3, 45.0, dim(COP, 0.95)), (5.9, 5.6, 45.0, 48.6, COP), (6.3, 6.0, 48.6, 49.0, dim(COP, 1.05)), (4.9, 4.5, 49.0, 49.9, dim(COP, 0.95))): block(t, 'metal', cx, cz, a, a, b, b, y0, y1, c, True, a * 0.17)
t.dome(cx, cz, 49.9, 2.35, 1.75, COP, 16, 5, 'metal', 8); t.lathe('metal', cx, cz, [(0.35, 51.5), (0.3, 52.1), (0.0, 52.6)], COP, 8)

# ---- the open gallery between the tower and the east block, and that block with its copper gable
F = t.front((u(-161.3), v(9755.0)), (u(-161.3), v(9738.0)), 14.6, 1.8, G, part='ashlar', proud=0.1, seed=11)
for i in range(5): F.cut(1.9 + 3.3 * i, 2.35, 3.0, 11.8, depth=0.9)
F.quad('plaster', [(0, -3.0, 2.0), (F.L, -3.0, 2.0), (F.L, -3.0, 14.6), (0, -3.0, 14.6)], dim(G, 0.62), F.dirs()[0]); F.box('metal', 0, F.L, -3.2, 0.0, 14.3, 14.5, dim(ROOF, 0.9), 'tb')
for i in range(5): s = 1.9 + 3.3 * i; F.box('lamp' if i % 2 else 'glass', s - 0.95, s + 0.95, -3.0, -2.94, 3.0, 6.2, 0xe6b878 if i % 2 else 0x39404c, 'n', bool(i % 2)); F.box('metal', s - 0.04, s + 0.04, -2.94, -2.88, 3.0, 6.2, IRON, 'n'); F.box('glass', s - 0.95, s + 0.95, -3.0, -2.94, 7.4, 11.4, 0x39404c, 'n')
S.bare(-172.0, 9737.0, -157.0, 9757.0)
F.mould(0, F.L, 14.5, [(0.0, 0), (0.3, 0.05), (0.55, 0.3), (0.55, 0.5), (0.0, 0.6)], COP, 'metal'); F.done()
EB = [(9738.3, 18.4), (9737.4, 20.4), (9735.4, 22.2), (9732.6, 23.7), (9728.5, 24.4), (9724.4, 23.7), (9721.6, 22.2), (9719.6, 20.4), (9718.7, 18.4)]
F = t.front((u(-159.6), v(9738.3)), (u(-159.6), v(9718.7)), 18.4, 1.8, G, part='ashlar', proud=0.1, seed=12)
for y0, y1 in ((3.6, 5.6), (7.4, 9.8), (11.6, 14.0)):
    for i in range(3): F.win(6.9 + 2.9 * i, 2.0, y0, y1, panes=(4, 3), frame=0xe9e4da, depth=0.4, sill=dim(G, 1.08))
ribs(F, 0.4, 5.0, 2.2, 16.6, 4, G, 0.3, cap=0.3); ribs(F, 14.6, 19.2, 2.2, 16.6, 4, G, 0.3, cap=0.3); F.done()
F = t.front((u(-181.0), v(9738.3)), (u(-159.6), v(9738.3)), 18.4, 1.8, G, part='ashlar', proud=0.05, seed=13); F.done()
vault(t, 'metal', (u(-181.0), 0), (u(-159.4), 0), [(-v(z), y) for z, y in EB], [COP] + [ROOF] * 6 + [COP], ends='ab', endpart='metal', endcol=COP, foot=18.3)
for (z0_, y0), (z1_, y1) in zip(EB, EB[1:]): t.bar('metal', (u(-159.2), v(z0_), y0), (u(-159.2), v(z1_), y1), 0.6, 0.45, dim(COP, 1.06))
for i in range(5): z = 9728.5 + 2.0 * (i - 2); t.box('glass', u(-159.4), u(-159.32), v(z) - 0.7, v(z) + 0.7, 19.4, 22.4 - 0.35 * abs(i - 2), 0x4d5666, 'w')


# ---- the offices along the tracks: the east one with its half columns, steps and round dormers, the west one in red plaster
def dormers(x, sg, z0, z1, n, y, col, r=1.05, lit=0.3):
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n; D = t.front((u(x), v(z + 1.6 * sg)), (u(x), v(z - 1.6 * sg)), y + 2 * r, y - 0.2, col, proud=0.0, seed=40 + i, lit=lit); s = 1.6
        A, B = curve(s, r + 0.32, y - 0.1, y + 0.45, y + 0.45 + r + 0.32, 8), curve(s, r, y - 0.1, y + 0.45, y + 0.45 + r, 8); ring(D, 'plaster', A, B, 0.0, col); reveal(D, 'metal', A, -2.4, 0.0, ROOF, False); L = D.rnd.random() < D.lit
        for p, w in zip(B[1:], B[2:-1]): D.quad('lamp' if L else 'glass', [(p[0], -0.12, y - 0.1), (w[0], -0.12, y - 0.1), (w[0], -0.12, w[1]), (p[0], -0.12, p[1])], 0xf0bd7c if L else 0x52647a, D.dirs()[0], L)
        for e in (-0.35, 0.35): D.box('metal', s + e * r - 0.04, s + e * r + 0.04, -0.12, -0.04, y - 0.1, y + 0.45 + r * 0.9, 0xeeeae0, 'bt')
FL = [storey(3.5, 4.3, 7.7, 2.1, case=0.0, panes=(4, 4), depth=0.35, string=None), storey(8.6, 9.0, 11.6, 2.1, case=0.0, panes=(4, 3), depth=0.35, string=None), storey(13.0, 13.9, 16.0, 2.0, case=0.0, panes=(4, 2), depth=0.3, string=(0.5, 0.3))]
T, at, _ = palace(S, k, f, (-160.4, 9718.7), (-160.4, 9651.6), 3.5, 17.9, OCH, [(0, 67.1, 0, 18, dict(doors={7: (None, 2.0, 6.6), 8: (None, 2.0, 6.6), 9: (None, 2.0, 6.6), 10: (None, 2.0, 6.6)}))], FL, trim=dim(OCH, 1.05), gran=G, seed=21, ent=0.8, out=0.6, blocks=False, bare=False, roofed=ROOF, sill=dim(G, 1.05), door=0x9a6a3c, pipes=(0.4, 22.4, 44.8, 66.7))
for i in range(19): s = 67.1 * i / 18; F = T.fronts[0]; s = min(max(s, 0.6), 66.5); t.lathe('stone', u(at(s, 0.3)[0]), v(at(s, 0.3)[1]), [(0.72, 2.0), (0.72, 4.0), (0.6, 4.2), (0.55, 12.0), (0.68, 12.3), (0.68, 12.55)], G, 10, cap=True)
paved(S, k, [(-160.6, 9693.0), (-156.6, 9693.0), (-156.6, 9677.6), (-160.6, 9677.6)], 3.5, dim(G, 1.08)); steps(S, k, (-156.6, 9693.0), (-156.6, 9677.6), 2.8, 2.3, 3.5, dim(G, 1.1))
for z in (9693.7, 9676.9): t.box('stone', u(-160.6), u(-153.6), v(z) - 0.6, v(z) + 0.6, 1.6, 3.9, G); t.box('metal', u(-155.0) - 0.22, u(-155.0) + 0.22, v(z) - 0.22, v(z) + 0.22, 3.9, 6.4, IRON); t.box('lamp', u(-155.0) - 0.2, u(-155.0) + 0.2, v(z) - 0.2, v(z) + 0.2, 6.4, 7.2, 0xffe6b8, 'b', True); S.wall((-153.6, z), (-160.6, z), top=4.6, half=0.6, both=True)
EO = [(-159.9, 17.95), (-161.4, 20.8), (-164.6, 22.4), (-170.8, 23.6), (-177.0, 22.4), (-180.2, 20.8), (-181.6, 17.95)]
vault(t, 'metal', (0, v(9650.6)), (0, v(9719.5)), [(u(x), y) for x, y in EO], ROOF, sharp=0.93, ends='a', endpart='plaster', endcol=OCH); dormers(-159.95, 1, 9718.7, 9651.6, 18, 18.6, OCH)
WF = [storey(4.0, 4.7, 7.6, 2.8, case=0.0, panes=(3, 2), depth=0.4, string=None), storey(8.4, 9.6, 12.2, 1.7, case=0.0, panes=(2, 3), string=(0.3, 0.14))]; RED = 0xcf9480
palace(S, k, f, (-273.3, 9612.6), (-272.2, 9740.3), 4.3, 14.7, RED, [(0, 127.7, 0, 29, dict(doors={4: (None, 2.4, 7.4), 13: (None, 2.4, 7.4), 22: (None, 2.4, 7.4)}))], WF, trim=dim(RED, 1.06), gran=G, seed=23, ent=0.7, out=0.55, blocks=False, bare=False, roofed=ROOF, sill=dim(G, 1.05), pipes=(30, 60, 90, 120))
WO = [(-273.4, 14.75), (-272.2, 17.6), (-269.6, 19.6), (-264.0, 20.7), (-258.4, 19.6), (-255.4, 17.6), (-254.2, 14.75)]
vault(t, 'metal', (0, v(9612.0)), (0, v(9740.3)), [(u(x), y) for x, y in WO], ROOF, sharp=0.93, ends='a', endpart='plaster', endcol=RED); dormers(-273.2, -1, 9614, 9739, 28, 15.3, RED, lit=0.7)

# ---- the sides that look at the tracks: shops under the roof, a yellow wall over them, and the glass roof on its black posts
def inner(a, b, top, y0, col, n, seed, shops=True):
    F = t.front((u(a[0]), v(a[1])), (u(b[0]), v(b[1])), top, y0, col, proud=0.0, seed=seed, lit=0.35); w = F.L / n
    for i in range(n):
        if shops: F.cut(w * (i + 0.5), w * 0.78, 4.1, 7.0, depth=0.3); F.quad('lamp', [(w * (i + 0.11), -0.3, 4.1), (w * (i + 0.89), -0.3, 4.1), (w * (i + 0.89), -0.3, 7.0), (w * (i + 0.11), -0.3, 7.0)], lambda p, r, y: 0xa87848 if y < 5 else 0xf2c78a, F.dirs()[0], True)
        F.win(w * (i + 0.5), w * 0.42, 9.0, 11.4, panes=(3, 3), depth=0.2, sill=None, curtain=False)
    F.done()
inner((-181.4, 9740.3), (-251.6, 9740.3), 15.8, 3.4, OCH, 14, 31); inner((-252.0, 9740.3), (-254.2, 9612.6), 14.75, 3.0, dim(OCH, 0.97), 24, 32); inner((-181.6, 9640.0), (-181.6, 9740.3), 17.95, 3.0, dim(OCH, 0.97), 20, 33); inner((-181.6, 9577.0), (-181.6, 9640.0), 17.95, 3.0, dim(OCH, 0.97), 12, 34, False)
GL = [(-250.6, 13.6), (-246.5, 14.0), (-243.0, 12.6), (-238.0, 14.8), (-231.0, 14.9), (-227.0, 12.6), (-222.0, 14.8), (-214.6, 14.9), (-211.0, 12.6), (-206.0, 14.8), (-198.6, 14.9), (-195.0, 12.6), (-190.0, 13.9), (-184.0, 13.9)]
PALE, SOLID = 0xb9cbd4, 0x8f979c; kinds = [PALE, PALE, PALE, SOLID, PALE, PALE, SOLID, PALE, PALE, SOLID, PALE, PALE, SOLID]; N0, N1 = 9560.0, 9722.5
# (the tracks run 1.27 degrees off the house's own line, and the roof and its posts, which stand between the two tracks of a pair, with them)
TURN = 0.02218; tg = S.turn(k, (X, N0), -math.degrees(math.atan(TURN)), f); tq = tg.small(); w = lambda z: z - N0
vault(tg, ['metal' if c == SOLID else 'glass' for c in kinds], (0, w(N0)), (0, w(N1)), [(u(x), y) for x, y in GL], kinds, sharp=0.985, long=14)
# (seen from below: the evening's sky through the panes, lit of itself, behind its trusses; the closed strips over the platforms)
for (xa, ya), (xb, yb), c in zip(GL, GL[1:], kinds):
    for i in range(18):
        z0, z1 = (w(N0) + (N1 - N0) * q / 18 for q in (i, i + 1)); tg.face('metal' if c == SOLID else 'lamp', [(u(xa), z0, ya - 0.35), (u(xb), z0, yb - 0.35), (u(xb), z1, yb - 0.35), (u(xa), z1, ya - 0.35)], 0x6f777d if c == SOLID else dim(0xb9a6c4, 0.93 + 0.05 * ((i * 7) % 4)), (0, 0, -1), lit=c != SOLID)
for j in range(int((N1 - N0) / 5.4)):
    z = w(N0 + 5.4 * j + 2.7); tq.tube('metal', [(u(x), z, y + 0.05) for x, y in GL], 0.07, 0x3f4549, 4); tq.tube('metal', [(u(x), z, y - 0.42) for x, y in GL], 0.06, 0x34393d, 4)
for (xa, ya), (xb, yb), c in zip(GL, GL[1:], kinds):
    if c != SOLID:
        for f0 in (0.25, 0.5, 0.75): tq.box('metal', u(xa + (xb - xa) * f0) - 0.03, u(xa + (xb - xa) * f0) + 0.03, w(N0), w(N1), ya + (yb - ya) * f0 - 0.44, ya + (yb - ya) * f0 - 0.36, 0x34393d, 'ns')
for x in (-243.0, -227.0, -211.0, -195.0):
    tg.box('metal', u(x) - 0.5, u(x) + 0.5, w(N0), w(N1), 12.05, 12.65, 0x3f4549, '')
    for j in range(9): z = N0 + 4 + 19.3 * j; tg.box('metal', u(x) - 0.28, u(x) + 0.28, w(z) - 0.28, w(z) + 0.28, 2.6, 12.1, 0x34393d, 'bt'); S.post(x + (z - N0) * TURN, z, 0.35, 12.0)
vault(t, ['metal', 'glass', 'glass', 'glass', 'metal'], (u(-250.6), 0), (u(-184.0), 0), [(-v(z), y) for z, y in ((9740.2, 15.9), (9738.6, 17.4), (9734.5, 18.1), (9729.5, 18.1), (9724.5, 17.3), (9722.4, 14.9))], [0x3f4549, PALE, PALE, PALE, 0x3f4549], ends='ab', endpart='glass', endcol=PALE, foot=14.0, long=8)
for i in range(1, 17): x = u(-250.6) + 66.6 * i / 17; q.tube('metal', [(x, v(z), y + 0.05) for z, y in ((9738.6, 17.4), (9734.5, 18.1), (9729.5, 18.1), (9724.5, 17.3))], 0.06, 0x3f4549, 4)
k.shade(1.8, 24, 0.72, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
S.save({'main': k, 'fine': f})
