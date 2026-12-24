"""What stands on the squares round the Central Station: the tram stop's glass shelters and railings on Kaivokatu, the ramp down to the garage under Elielinaukio with
its granite parapet, the yellow city bikes in their docks and everybody's own by the station's wall, the railings with their bands, the red boards, planters.
Where each stands is read off the city's air photo, how it looks off street photographs. The taxis are cars: src/world/hel/meets.js.
    <Blender python> tools/hel/blender/asematori.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim, granite_wall, paved  # noqa: E402
from parts import hold  # noqa: E402
from street import noise  # noqa: E402

O = (-270.0, 9795.0); S = Site('asematori', O, 4.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); W = lambda x, z: (x - O[0], z - O[1]); G = lambda x, z: M.ground(x, z) + 0.06
PANEL, GREEN, STEEL, DARK, STONE, YEL = 0xc3d2c9, 0x2f4a42, 0xb4b8bc, 0x3a3b3f, 0x9a8f88, 0xffc727


# ---- the tram stop: railings of frosted glass along the cars' side of both platforms, shelters of green iron and glass
def glass_rail(x0, x1, za, zb, ends=(1, 1)):
    """From x0 to x1 (za, zb its z at both), a post every 2.2 m, a pane between, a steel rail on top."""
    n = max(1, round((x1 - x0) / 2.2)); P = [(x0 + (x1 - x0) * i / n, za + (zb - za) * i / n) for i in range(n + 1)]
    for i, (x, z) in enumerate(P):
        u, v = W(x, z); y = G(x, z); F.box('paint', u - 0.045, u + 0.045, v - 0.05, v + 0.05, y - 0.3, y + 1.06, GREEN, 'b')
        if i == n: continue
        a, b = W(*P[i + 1]); y1 = G(*P[i + 1]); lo, hi = (y + 0.12, y1 + 0.12), (y + 0.92, y1 + 0.92); c = dim(PANEL, 0.94 + 0.1 * noise(i, x0))
        for e, o in ((0.02, (0, 1, 0)), (-0.02, (0, -1, 0))): F.face('paint', [(u + 0.09, v + e, lo[0]), (a - 0.09, b + e, lo[1]), (a - 0.09, b + e, hi[1]), (u + 0.09, v + e, hi[0])], c, o)
        F.bar('paint', (u, v, y + 1.05), (a, b, y1 + 1.05), 0.07, 0.05, STEEL)
    S.wall(P[0], P[-1], top=max(G(*P[0]), G(*P[-1])) + 1.1, both=True)


def shelter(x0, x1, zb, side, seed):
    """A shelter from x0 to x1, its glass back at zb, open to the tracks (side: +1 they lie to the south), a lit poster at its end, a bench along the back."""
    y = G((x0 + x1) / 2, zb); a, b = x0 - O[0], x1 - O[0]; v = lambda o: zb - O[1] + side * o; B = lambda kit, part, u0, u1, o0, o1, *r, **e: kit.box(part, u0, u1, *sorted((v(o0), v(o1))), *r, **e)
    B(T, 'paint', a - 0.25, b + 0.25, -0.25, 1.75, y + 2.42, y + 2.56, dim(GREEN, 1.1), ''); B(T, 'paint', a - 0.18, b + 0.18, -0.18, 1.68, y + 2.56, y + 2.64, 0xcfd6d4, 'b')
    n = max(2, round((b - a) / 1.55))
    for i in range(n + 1):
        u = a + (b - a) * i / n; B(T, 'paint', u - 0.04, u + 0.04, -0.04, 0.04, y - 0.3, y + 2.45, GREEN, 'bt')
        if i < n:
            for e in (-0.012, 0.012): T.face('glass', [(u + 0.05, v(e), y + 0.25), (u + (b - a) / n - 0.05, v(e), y + 0.25), (u + (b - a) / n - 0.05, v(e), y + 2.3), (u + 0.05, v(e), y + 2.3)], dim(0xa9b8b6, 0.92 + 0.16 * noise(i, seed)), (0, side * (1 if e > 0 else -1), 0))
            F.box('paint', u + 0.04, u + (b - a) / n - 0.04, *sorted((v(-0.03), v(0.03))), y + 0.98, y + 1.03, GREEN, 'lr')
    for u in (a + 0.02, b - 0.02):
        B(T, 'paint', u - 0.04, u + 0.04, 1.3, 1.38, y - 0.3, y + 2.45, GREEN, 'bt')
    u = b - 0.1 if seed % 2 else a + 0.1; B(T, 'paint', u - 0.12, u + 0.12, 0.12, 1.34, y + 0.2, y + 2.2, DARK, '')          # (the poster's lit case)
    hold(0.6)
    for e in (-0.125, 0.125):
        c = (0xe88f7d, 0x7fb6c9, 0xe9c06f, 0x9cba84)[seed % 4]; s = 1 if e > 0 else -1
        for z0, z1, y0, y1, d in ((0.2, 1.26, 0.35, 1.2, dim(c, 0.92)), (0.2, 1.26, 1.2, 2.08, c), (0.45, 1.0, 1.0, 1.62, 0xf6efe2)): T.face('lamp', [(u + e + s * (0.004 if y1 < 1.7 and y0 > 0.9 else 0.0), v(z0), y + y0), (u + e + s * (0.004 if y1 < 1.7 and y0 > 0.9 else 0.0), v(z1), y + y0), (u + e + s * (0.004 if y1 < 1.7 and y0 > 0.9 else 0.0), v(z1), y + y1), (u + e + s * (0.004 if y1 < 1.7 and y0 > 0.9 else 0.0), v(z0), y + y1)], d, (s, 0, 0), True)
    hold(1.0)
    for i in range(4): B(F, 'wood', a + 1.7, b - 1.7, 0.24 + 0.1 * i, 0.32 + 0.1 * i, y + 0.44, y + 0.48, 0xa2795a, '')
    for u in (a + 1.9, (a + b) / 2, b - 1.9): B(F, 'paint', u - 0.03, u + 0.03, 0.22, 0.62, y - 0.1, y + 0.44, GREEN, 'b')
    B(F, 'lamp', a + 0.6, b - 0.6, 0.75, 0.83, y + 2.38, y + 2.42, 0xfff0d2, 't', lit=True)
    S.wall((x0, zb), (x1, zb), top=y + 2.4, both=True)


NZ, SZ = 9824.0, 9837.9
shelter(-265.5, -256.3, NZ, 1, 1); shelter(-255.0, -245.0, NZ, 1, 2); shelter(-244.6, -236.0, SZ, -1, 3); shelter(-233.0, -223.0, SZ, -1, 4)
glass_rail(-271.6, -265.9, 9824.2, 9824.1); glass_rail(-244.6, -218.0, NZ, 9823.7)
glass_rail(-271.6, -245.0, 9838.1, SZ); glass_rail(-235.6, -233.4, SZ, SZ); glass_rail(-222.6, -217.8, 9837.8, 9837.7)
for x, z in ((-248.0, 9827.6), (-241.5, 9834.9)):                                                       # (the stop's post: a yellow sign with a tram on it, the times under it)
    u, v = W(x, z); y = G(x, z); F.box('paint', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y - 0.2, y + 3.0, STEEL, 'b'); hold(0.5); F.box('paint', u - 0.36, u + 0.36, v - 0.05, v + 0.05, y + 2.35, y + 3.05, 0x3f7f5b, ''); hold(1.0)
    for s in (1, -1): F.box('paint', u - 0.2, u + 0.2, *sorted((v + s * 0.05, v + s * 0.06)), y + 2.5, y + 2.86, 0xf4f1e8, 'n' if s > 0 else 's')
    F.box('paint', u - 0.25, u + 0.25, v - 0.04, v + 0.04, y + 1.1, y + 1.9, 0xe7e4da, '')
S.clear((-272.4, 9823.2), (-217.3, 9822.8), (-217.3, 9824.7), (-272.4, 9825.0)); S.clear((-272.4, 9837.3), (-217.3, 9836.9), (-217.3, 9838.4), (-272.4, 9838.9))


# ---- the garage's ramp: the ground goes down 1.6 m there; a parapet of granite with a rail, the floor in ribbed red concrete, a dark door at its end
XW, XE, ZN, ZS = -320.7, -313.0, 9765.0, 9789.4; ZF, Y0, Y1 = 9772.0, 2.74, 4.34; RAMP = [(XW + 0.4, ZN), (XE - 0.4, ZN), (XE - 0.4, ZF), (XW + 0.4, ZF)]
S.slab(RAMP, Y0); S.slab([(XW + 0.4, ZF), (XE - 0.4, ZF), (XE - 0.4, ZS - 1.2), (XW + 0.4, ZS - 1.2)], [(XW, ZF, Y0), (XE, ZF, Y0), (XW, ZS - 1.2, Y1)])
fy = lambda z: Y0 if z <= ZF else Y0 + (Y1 - Y0) * (z - ZF) / (ZS - 1.2 - ZF)
cols = [(XW + 0.3, 0x857a76), (XW + 1.0, 0xa8766e), (XW + 2.3, 0x8c7b77), (XW + 3.3, 0xb0776d), (XW + 4.4, 0x8c7b77), (XW + 5.4, 0xa8766e), (XW + 6.7, 0x857a76), (XE - 0.3, 0)]
zs = [ZN - 1.6, ZN, ZN + 2, ZN + 4.5, ZF, ZF + 3, ZF + 6, ZF + 9, ZF + 12, ZS - 1.2, ZS + 0.4]
for (x0, c), (x1, _) in zip(cols, cols[1:]):
    for z0, z1 in zip(zs, zs[1:]):
        a, b = W(x0, z0), W(x1, z1); y0, y1 = (fy(z0), fy(z1)) if z1 < ZS else (Y1, Y1 - 0.02)
        T.face('plaster', [(a[0], a[1], y0), (b[0], a[1], y0), (b[0], b[1], y1), (a[0], b[1], y1)], dim(c, 0.55 if z1 <= ZN else 0.8 if z1 < ZF else 1.0), (0, 0, 1))
for z in range(int(ZF) + 1, int(ZS) - 1): a, b = W(XW + 0.9, z + 0.5), W(XE - 0.9, z + 0.62); F.box('plaster', a[0], b[0], a[1], b[1], fy(z + 0.5) - 0.1, fy(z + 0.5) + 0.015, 0x9a716a, 'blr')
for x0, x1 in ((XW - 0.1, XW + 0.4), (XE - 0.4, XE + 0.1)):                                              # (the parapets: granite blocks 1.5 m long, a rail of steel over them)
    n = 16; e = (ZS - ZN) / n; inn = x1 if x0 < -317 else x0
    for i in range(n):
        z0, z1 = ZN + e * i, ZN + e * (i + 1); a, b = W(x0, z0), W(x1, z1); g = max(G(x0 - 1.4, z0), G(x1 + 1.4, z0)); T.box('ashlar', a[0], b[0], a[1], b[1], fy(z0) - 0.4, g + 0.72, dim(STONE, 0.95 + 0.1 * noise(i, x0)), 'b' + ('n' if i else '') + ('s' if i < n - 1 else ''))
        T.box('stone', a[0] - 0.05, b[0] + 0.05, a[1], b[1], g + 0.72, g + 0.84, dim(STONE, 1.12), 'b' + ('n' if i else '') + ('s' if i < n - 1 else ''))
    um = W((x0 + x1) / 2, 0)[0]; hs = [G(x0 - 1.4 if x0 < -317 else x1 + 1.4, ZN + e * i) + 1.32 for i in range(0, n + 1, 2)]
    for i, h in enumerate(hs):
        v = W(0, ZN + e * 2 * i)[1]; F.box('paint', um - 0.03, um + 0.03, v - 0.03, v + 0.03, h - 0.5, h, STEEL, 'b')
        if i: p = W(0, ZN + e * 2 * (i - 1))[1]; [F.bar('paint', (um, p, hs[i - 1] - d), (um, v, h - d), 0.05, 0.05, STEEL) for d in (0.0, 0.24)]
    xm = (x0 + x1) / 2; S.wall((xm, ZN), (xm, ZS), top=G(xm, ZN - 2) + 1.2, both=True, half=0.3)
a, b = W(XW - 0.3, ZN - 1.4), W(XE + 0.3, ZN); top = 5.35                                              # (its end: a portal over a dark way in, the name over it)
T.box('ashlar', a[0], b[0], a[1], b[1], 4.75, top, dim(STONE, 1.02), ''); T.box('metal', a[0] - 0.1, b[0] + 0.1, a[1] - 0.1, b[1] + 0.12, top, top + 0.12, 0x5d6163, '')
for u0, u1 in ((a[0], a[0] + 0.75), (b[0] - 0.75, b[0]), (a[0] + 4.0, a[0] + 4.35)): T.box('ashlar', u0, u1, a[1], b[1], Y0 - 0.4, 4.75, dim(STONE, 0.95), 'bt')
T.box('ashlar', a[0], b[0], a[1], a[1] + 0.3, 3.0, 4.75, STONE, 'bt')
T.face('plaster', [(a[0], a[1] + 0.35, Y0 - 0.1), (b[0], a[1] + 0.35, Y0 - 0.1), (b[0], a[1] + 0.35, 4.76), (a[0], a[1] + 0.35, 4.76)], lambda u, v, y: dim(0x4a4448, 0.55 + 0.35 * (y - Y0) / 2), (0, 1, 0))
for u in (a[0] + 2.4, a[0] + 6.2): F.box('lamp', u - 0.9, u + 0.9, a[1] + 0.8, a[1] + 0.95, 4.6, 4.7, 0xffe0ad, 't', True)
q = T.front((a[0], b[1]), (b[0], b[1]), top, Y0, STONE, part='ashlar', proud=0.0); hold(0.35); q.sign(q.L / 2, 4.86, 'P-ELIEL', 0.34, 0x3f6fc0, 0.06, lit=True); hold(1.0)
S.wall((XW, ZN - 0.7), (XE, ZN - 0.7), top=top, both=True, half=0.7)
for x0, x1, xi in ((-324.3, XW, 0), (XE, -309.9, 1)):                                                   # (the street beside it, level: the ground's own grid sinks a stride too far out)
    r = [ZN - 1.4, ZN + 1, ZN + 5, ZN + 9, ZN + 13, ZN + 17, ZN + 21, ZN + 26.2 - 1.8 * xi]
    for z0, z1 in zip(r, r[1:]):
        xo = x0 if xi == 0 else x1; y0, y1 = G(xo, z0) + (0.05 if xi else 0.12), G(xo, z1) + (0.05 if xi else 0.12); a, b = W(x0, z0), W(x1, z1); T.face('slabs', [(a[0], a[1], y0), (b[0], a[1], y0), (b[0], b[1], y1), (a[0], b[1], y1)], 0xa7a3a1, (0, 0, 1)); S.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(x0, z0, y0), (x1, z0, y0), (x0, z1, y1)])
NA, NB, YN = (-324.3, 9758.3), (-309.9, ZN - 1.4), 4.3                                                    # (and before its end, where bicycles stand: a stone's edge round it)
S.slab([NA, (NB[0], NA[1]), NB, (NA[0], NB[1])], YN); a, b = W(*NA), W(*NB); T.box('slabs', a[0] + 0.25, b[0] - 0.25, a[1] + 0.25, b[1], YN - 0.02, YN, 0xa7a3a1, 'bnsew')
for u0, u1, v0, v1 in ((a[0], b[0], a[1], a[1] + 0.25), (a[0], a[0] + 0.25, a[1] + 0.25, b[1]), (b[0] - 0.25, b[0], a[1] + 0.25, b[1])): T.box('stone', u0, u1, v0, v1, YN - 0.6, YN + 0.004, 0xb3aba4, 'b')
u, v = W(-311.7, 9791.4); y = G(-311.7, 9791.4)                                                         # (the garage's blue sign on its post)
T.box('paint', u - 0.07, u + 0.07, v - 0.07, v + 0.07, y - 0.3, y + 3.1, DARK, 'b'); hold(0.4); T.box('lamp', u - 0.6, u + 0.6, v - 0.11, v + 0.11, y + 3.1, y + 4.3, 0x3f74cf, '', True); T.box('lamp', u - 0.6, u + 0.6, v - 0.11, v + 0.11, y + 2.6, y + 3.02, 0x4d9a6a, '', True); hold(1.0)
for s in (1, -1):
    e = v + s * 0.12; P = [(-0.24, -0.1, 3.3, 4.1), (-0.1, 0.24, 3.96, 4.1), (-0.1, 0.24, 3.62, 3.76), (0.12, 0.26, 3.66, 4.06)]
    for p0, p1, y0, y1 in P: x0, x1 = sorted((u + s * p0, u + s * p1)); T.face('lamp', [(x0, e, y + y0), (x1, e, y + y0), (x1, e, y + y1), (x0, e, y + y1)], 0xffffff, (0, s, 0), True)
    q = T.front(*(((u - 0.6, e), (u + 0.6, e)) if s > 0 else ((u + 0.6, e), (u - 0.6, e))), y + 3.0, y + 2.6, DARK, proud=0.0); q.sign(0.6, y + 2.72, 'ELIEL', 0.2, 0xffffff, 0.02, lit=True)
S.post(-311.7, 9791.4, 0.12, y + 4)


# ---- bicycles: the city's yellow ones in their docks, the others on their stands
def bike(x, z, deg, col, city=False, seed=0, y=None):
    """A bicycle 1.75 m long, its front wheel towards +v; (x, z) its middle on the map."""
    t = F.turn(W(x, z), deg); y = y or G(x, z); R = 0.33; lean = 0.03 * (noise(seed, x) - 0.5)
    for c in (-0.54, 0.54):
        t.tube('paint', [(lean, c + R * math.cos(a), y + R + R * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(13))], 0.022, 0x55565c, 3)
        for i in range(3): a = math.pi * i / 3 + seed; t.bar('paint', (lean, c - R * math.cos(a), y + R - R * math.sin(a)), (lean, c + R * math.cos(a), y + R + R * math.sin(a)), 0.014, 0.014, 0xc3c6ca)
    r, b, s, h, fr = (0, -0.54, y + R), (0, -0.1, y + 0.3), (0, -0.24, y + 0.86), (0, 0.38, y + 0.94), (0, 0.54, y + R)
    for p, q_, w in ((r, b, 0.03), (b, s, 0.045), (r, s, 0.025), (b, (0, 0.4, y + 0.72), 0.06 if city else 0.045), (h, fr, 0.035)) + (() if city else ((s, h, 0.035),)): t.bar('paint', p, q_, w, w, col)
    t.box('paint', -0.07, 0.07, -0.4, -0.14, y + 0.9, y + 0.96, 0x55565c, ''); t.box('paint', -0.28, 0.28, 0.32, 0.36, y + 1.0, y + 1.035, 0x55565c, '')
    if city:
        for e, o in ((0.05, 1), (-0.05, -1)): t.face('paint', [(e, -0.92, y + 0.36), (e, -0.3, y + 0.42), (e, -0.32, y + 0.74), (e, -0.78, y + 0.7)], dim(col, 1.04), (o, 0, 0))
        t.box('paint', -0.17, 0.17, 0.42, 0.7, y + 0.78, y + 1.02, 0x5a5c63, 't'); t.box('paint', -0.14, 0.14, 0.98, 1.12, y - 0.1, y + 0.82, 0x74777d, 'b'); t.box('paint', -0.145, 0.145, 0.96, 1.14, y + 0.7, y + 0.84, YEL, 'b')


hold(0.2)
for i in range(17):
    if noise(i, 3.1) > 0.2: bike(-315.2 + 0.62 * i, 9805.2, 0, YEL, True, i)
u, v = W(-303.9, 9805.6); y = G(-303.9, 9805.6); F.box('paint', u - 0.35, u + 0.35, v - 0.09, v + 0.09, y - 0.2, y + 2.05, 0x5a5c63, 'b'); F.box('paint', u - 0.35, u + 0.35, v - 0.095, v + 0.095, y + 1.5, y + 2.0, YEL, ''); S.wall((-315.6, 9805.4), (-303.6, 9805.4), top=y + 1.0, both=True, half=0.5)
hold(0.6); INK = (0x5c5e68, 0x6f8fa6, 0xb5564a, 0x4f7a64, 0xc4c7cc, 0x6b6fa0)
for i in range(12): bike(-320.0 + 0.62 * i, 9760.6, 5 * (noise(i) - 0.5), INK[int(noise(i, 7) * 6)], False, i, YN)
S.wall((-320.4, 9760.6), (-312.8, 9760.6), top=YN + 0.9, both=True, half=0.6)
for j, (z0, n) in enumerate(((9662.0, 16), (9686.0, 14))):
    for i in range(n):
        if noise(i, j, 5) > 0.25: bike(-275.9, z0 + 0.6 * i, 90 + 8 * (noise(i, j) - 0.5), INK[int(noise(i, j, 9) * 6)], False, i + 20 * j)
hold(1.0)


# ---- railings of two steel tubes with bands of red and yellow on feet of concrete; the red boards; planters of rusty steel with their grasses
def banded(*pts):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 1.8)); P = [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]
        for i, p in enumerate(P):
            u, v = W(*p); y = G(*p); F.box('paint', u - 0.035, u + 0.035, v - 0.035, v + 0.035, y - 0.1, y + 0.98, STEEL, 'b'); F.box('stone', u - 0.22, u + 0.22, v - 0.22, v + 0.22, y - 0.2, y + 0.16, 0xa9a6a0, 'b')
            if i == n: continue
            a, b = W(*P[i + 1]); y1 = G(*P[i + 1])
            for h, r in ((0.98, 0.06), (0.55, 0.045)):
                for t0, t1, c in ((0, 0.36, STEEL), (0.36, 0.5, 0xd8584e), (0.5, 0.64, 0xf0c24a), (0.64, 1, STEEL)): F.bar('paint', (u + (a - u) * t0, v + (b - v) * t0, y + h + (y1 - y) * t0), (u + (a - u) * t1, v + (b - v) * t1, y + h + (y1 - y) * t1), r, r, c)
        S.wall((x0, z0), (x1, z1), top=G(x0, z0) + 1.05, both=True)


banded((-323.0, 9757.6), (-312.0, 9757.4), (-308.9, 9759.4)); banded((-309.2, 9793.6), (-309.2, 9801.0)); banded((-292.5, 9811.6), (-279.0, 9811.9))
for x, z, deg in ((-292.0, 9814.0, 20), (-222.0, 9806.0, 0)):
    t = T.turn(W(x, z), deg); y = G(x, z); hold(0.5); t.box('paint', -0.5, 0.5, -0.11, 0.11, y - 0.2, y + 2.7, 0xc8473f, 'b'); hold(1.0)
    for s in (1, -1): t.box('paint', -0.42, 0.42, *sorted((0.0, s * 0.125)), y + 0.75, y + 1.95, 0xefe8d8, 'n' if s > 0 else 's'); [t.box('paint', *sorted((s * a, s * b)), *sorted((0.0, s * 0.13)), y + c, y + d, e, 'n' if s > 0 else 's') for a, b, c, d, e in ((-0.36, 0.1, 1.45, 1.88, 0x9fc3cc), (-0.2, 0.36, 0.86, 1.36, 0xb9cfa0), (0.16, 0.36, 1.5, 1.82, 0xe9b98a), (-0.36, 0.36, 2.2, 2.42, 0xf6f1e6))]
    S.post(x, z, 0.35, y + 2.7)
for x, z, w, l in ((-300.0, 9727.0, 1.1, 3.2), (-296.6, 9733.4, 3.2, 1.1), (-305.8, 9745.4, 3.2, 1.1)):
    u, v = W(x, z); y = G(x, z); T.box('paint', u - w / 2, u + w / 2, v - l / 2, v + l / 2, y - 0.2, y + 0.62, 0x9a6146, 'bt'); T.box('plaster', u - w / 2 + 0.06, u + w / 2 - 0.06, v - l / 2 + 0.06, v + l / 2 - 0.06, y + 0.4, y + 0.56, 0x55473d, 'bnsew')
    for i in range(70):                                                                                  # (blades that lean out from their tuft)
        a, b, c = noise(i, x) * 2 - 1, noise(i, z, 2) * 2 - 1, noise(i, 5) * 6.283; p, r, h = u + a * (w / 2 - 0.15), v + b * (l / 2 - 0.15), 0.45 + 0.5 * noise(i, 8); dx, dz = math.cos(c), math.sin(c); col = dim((0x8fa05f, 0x7d9359, 0xb3a768, 0xa07f92)[i % 4], 0.9 + 0.25 * noise(i, 4))
        for s in (1, -1): F.face('paint', [(p - dz * 0.035, r + dx * 0.035, y + 0.5), (p + dz * 0.035, r - dx * 0.035, y + 0.5), (p + dx * 0.22, r + dz * 0.22, y + 0.5 + h)], col, (dx * s, dz * s, 0.6))
    S.free(x, z, 0, w / 2, l / 2)

k.shade(0.8, 16, 0.6, others=[f]); f.shade(0.4, 8, 0.45, others=[k])
S.save({'main': k, 'fine': f})
