"""Työpajankatu, the lap's straight between brick walls (tools/hel/blender/blocks.py), after street photographs of 2024: the long gabled brick house behind the
fenced yard, the statistics office with its round glass bay and dark tower, the new flats in dark, cream and grey brick, the brown-grey grid with its arches,
and the entrepreneurs' house whose corner is a glass drum with red fins.

    /tmp/bv/bin/python tools/hel/blender/thunder_tyopajankatu.py
"""
import math
import random

import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Kit, Point, Polygon, Site, arch, awning, box, dim, finish, mixed, unary_union
from blocks import M

S = Site('thundertyopaja', (1745.0, 7832.0), 3.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
BRICK, TEAL = 0xa35a49, 0x2f7a78


def buried(w, polys, d=0.7): return any(p.contains(Point(w.mid[0] + w.n[0] * d, w.mid[1] + w.n[1] * d)) for p in polys)


def ridge(B, col, h, over=0.35, part='metal'):
    """A gabled roof over a long house: its ridge along the longer way, h over the eaves; the gables in their wall's brick."""
    R = B.poly.minimum_rotated_rectangle; c = list(R.exterior.coords)[:4]; L = [math.hypot(c[i][0] - c[(i + 1) % 4][0], c[i][1] - c[(i + 1) % 4][1]) for i in range(4)]
    if L[0] < L[1]: c = c[1:] + c[:1]
    a, b, d, e = c; m0, m1 = ((b[0] + d[0]) / 2, (b[1] + d[1]) / 2), ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2); y = B.top; T = lambda p, y: (*S.uv(p), y); cx, cz = R.centroid.x, R.centroid.y; grow = lambda p: (p[0] + (p[0] - cx) * 0.012, p[1] + (p[1] - cz) * 0.05 * 0)
    for p, q, r, s in ((a, b, m0, m1), (e, d, m0, m1)):
        n = ((p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cz); l = math.hypot(*n); o = (n[0] / l * over, n[1] / l * over); P, Q_ = (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]); k.face(part, [T(P, y - 0.1), T(Q_, y - 0.1), T(r, y + h), T(s, y + h)], col, (n[0], n[1], l * 2)); k.face(part, [T(P, y - 0.32), T(Q_, y - 0.32), T(Q_, y - 0.1), T(P, y - 0.1)], dim(col, 0.8), (n[0], n[1], 0))
    return [(a, e, m1), (b, d, m0)]


def yardhouse():
    """The long house behind the yard: four floors of brick under a low roof with its gable to Panimokatu, five and a white band in the higher part; teal at its foot."""
    A = Polygon([(1604.2, 7880.9), (1624.6, 7891.7), (1614.7, 7910.5), (1596.6, 7895.0)]); W = Polygon([(1604.2, 7880.9), (1626.5, 7892.7), (1617.6, 7906.2), (1596.6, 7895.1)]); H = Polygon([(1625.7, 7884.4), (1679.6, 7912.9), (1693.5, 7931.5), (1685.5, 7942.2), (1614.7, 7904.2)])
    S.house(342, 1703, 7912, hide=True, r=130, reach=125); B = Block(S, k, f, poly=W, top=18.0); D = Block(S, k, f, poly=H, top=21.2)
    for w in B.sides():
        if buried(w, [H]): continue
        end = w.looks(-152); rows = [w.g + 2.35 + j * 3.4 for j in range(4)]
        if end: R = [(a, a + 1.25, y, y + 1.75) for a in (2.1, 9.4, 12.0) for y in rows[1:]] + [(a, a + 1.2, rows[0] - 1.9 + q, rows[0] - 1.1 + q) for a in (1.8, 10.4, 12.6) for q in (0, 1.9)]
        else: R = [r for j in range(4) for r in w.grid(rows[j] - 0.9, 1, 3.4, 3.3, 1.7, 1.7, 0.9, 0.7)]
        w.wall('brick', BRICK, R, depth=0.16, nx=2, frame=0xf1eee6, sill=0xa9a39a, lo=0xa8b1b9, hi=0xdfe3e4)
        if w.looks(-62):
            w.box('metal', 0, w.L, 0, 0.12, w.g - 0.5, w.g + 4.1, TEAL, ''); [w.pane(r[0], r[1], w.g + 1.6, w.g + 3.1, 0.14, i, 0x24504f, 2, lo=0x6f8a8c, hi=0xa8bcbc) for i, r in enumerate(w.grid(0, 1, 3, 3.3, 1.7, 1, 0, 0.7))]
        if end:
            for i in range(24): y = w.g + 1 + i * 0.75; f.bar('metal', w.P(0.6, 0.35, y), w.P(1.15, 0.35, y), 0.04, 0.04, 0x55585a)
            for s in (0.6, 1.15): f.bar('metal', w.P(s, 0.35, w.g + 0.8), w.P(s, 0.35, 19.4), 0.05, 0.05, 0x55585a, skip='az')
            w.box('metal', 5.6, 6.6, 0, 0.06, w.g, w.g + 2.3, 0x6b4a3c, 'b'); w.box('metal', 7.4, 8.4, 0, 0.06, w.g, w.g + 2.3, 0x6b4a3c, 'b')
    for g in ridge(B, 0x6f6764, 3.2): p = [(*S.uv(g[0]), 18.0), (*S.uv(g[1]), 18.0), (*S.uv(g[2]), 21.2)]; m = ((g[0][0] + g[1][0]) / 2 - W.centroid.x, (g[0][1] + g[1][1]) / 2 - W.centroid.y, 0); k.face('brick', p, BRICK, m)
    for w in D.sides():
        if buried(w, [W]) and w.looks(-152): w.face('brick', w.zone(17.0), w.tone(BRICK)); 
        if w.L < 4: w.face('brick', w.poly, w.tone(BRICK)); continue
        n = max(1, round(w.L / 3.3)); y = [w.g + 4.6 + j * 3.35 for j in range(3)]; R = [r for q in y for r in w.grid(q, 1, 3, 3.3, 1.8, 1.75, 0.7, 0.5)]
        w.wall('brick', BRICK, R, Z=w.zone(-9, 17.9), depth=0.16, nx=2, frame=0xf1eee6, sill=0xa9a39a, lo=0xa8b1b9, hi=0xdfe3e4); w.wall('plaster', 0xe9e4d8, w.grid(17.9, 1, 3, 1.65, 1.35, 1.6, 0.8, 0.3), Z=w.zone(17.9), depth=0.1, nx=1, frame=0xd9d4c8, lo=0x8f989f, hi=0xc4cacc)
        if w.looks(-62):                                             # (the teal shop band with its white picture boards, a dark canopy over the door)
            w.box('metal', 0, w.L, 0, 0.14, w.g - 0.5, w.g + 4.2, TEAL, ''); r = random.Random(3); left = w.at(0)[0] < w.at(w.L)[0]
            for i in range(7):
                a = 12 + i * 4.4; q = lambda s: s if left else w.L - s; s0, s1 = sorted((q(a), q(a + 3.6))); w.box('metal', s0, s1, 0.14, 0.2, w.g + 1.5, w.g + 3.5, 0xf0eee7, ''); c = r.choice((0x3a3f45, 0x9a3b36, 0x8b949e)); e = (s0 + s1) / 2; f.face('paint', [w.P(e + 0.9 * math.cos(t) * (1 + 0.3 * math.sin(3 * t + i)), 0.21, w.g + 2.45 + 0.6 * math.sin(t)) for t in [2 * math.pi * z / 10 for z in range(10)]], c, w.N)
            for a in (18, 47): w.sign(a if left else w.L - a, 7.95, 'WÜRTH', 0.6, 0xc23a34, depth=0.06, o=0.05)
            a, b = sorted((q(0.5), q(11.0))); awning(w, a, b, w.g + 4.0, 5.2, 0x3c4245, posts=4); w.pane(a + 0.4, b - 0.4, w.g + 0.1, w.g + 3.9, 0.16, 2, 0x2f4a4a, 6, 2, lo=0x5f7476, hi=0x9fb0b0); w.box('concrete', a, b, 0.2, 3.5, w.g - 0.5, w.g + 0.55, 0xa9a49b, 'b')
            C.rail(f, S, [w.at(a, 3.4), w.at(b, 3.4)], w.g + 0.55, 1.0, 0x8b949e, 1.2)
    D.skirt(6.5, 21.2, 24.2, 0x6f6764, 'metal', 0.5); R = D.poly.buffer(-6.4, join_style=2); D.roof(0x6f6764, 24.2, 'metal', poly=max(getattr(R, 'geoms', [R]), key=lambda g: g.area)) if not R.is_empty else None


def statistics():
    """The statistics office: five floors of ribbon windows between brick piers, a drive at its foot, the round glass bay on its granite column at the bend."""
    A = Block(S, k, f, 342, 1703, 7912, r=130, simp=0.5, hide=False, part=lambda c: abs(c[1] - 25.5) < 0.6 and c[0] > 1681); BR = 0xa9604d; D = Polygon([(1760.2, 7950.0), (1775.7, 7920.9), (1788.7, 7927.8), (1773.2, 7956.8)]); T0 = 21.9; A.top = T0
    A.poly = A.poly.difference(D.buffer(-0.5)); A.poly = max(getattr(A.poly, 'geoms', [A.poly]), key=lambda g: g.area).simplify(0.4)
    for w in A.sides():
        if w.L < 3.5: w.face('brick', w.poly, w.tone(BR)); continue
        west, street = w.looks(-151) and w.L > 40, w.looks(-62) and w.L > 25; blind = 20.5 if west else 0.6; left = w.at(0)[1] < w.at(w.L)[1]; a, b = (blind, w.L - 0.6) if left or not west else (0.6, w.L - blind)
        n = max(1, round((b - a) / 7.6)); q = (b - a) / n; foot = w.g + 3.9; row = (T0 - 1.0 - foot) / 5; R = [(a + i * q + 0.5, a + (i + 1) * q - 0.5, foot + j * row + 1.0, foot + j * row + 2.35) for i in range(n) for j in range(5)]
        low = [(a + i * q + 0.6, a + (i + 1) * q - 0.6, min(w.yg(a + i * q), w.yg(a + (i + 1) * q)) + 0.05, foot - 0.5) for i in range(n)] if west or street else []
        w.wall('brick', BR, R, Z=w.zone(foot) if low else None, depth=0.18, nx=5, frame=0xf1eee6, lo=0x8f989f, hi=0xc9d0d3, cell=1.5)
        if low:
            w.wall('brick', dim(BR, 0.95), [], Z=w.zone(-9, foot).difference(unary_union([box(r[0], r[2] - 2, r[1], r[3]) for r in low]))); [w.box('concrete', r[0] - 0.1, r[1] + 0.1, -3.3, -3.2, r[2] - 1.2, r[3], 0x3a3634, 'b') for r in low]; [k.face('concrete', [w.P(r[0], 0, r[3]), w.P(r[1], 0, r[3]), w.P(r[1], -3.2, r[3]), w.P(r[0], -3.2, r[3])], 0x6f5a50, (0, 0, -1)) for r in low]
        for i in range(n + 1): s = min(w.L - 0.4, max(0.4, a + i * q)); w.box('brick', s - 0.36, s + 0.36, 0, 0.42 if street else 0.2, w.yg(s) - 0.5, T0 - 0.4, dim(BR, 0.96), 'b')
        if west:
            c = 13.6 if left else w.L - 13.6; w.box('metal', c - 4.1, c + 4.1, 0, 0.1, 8.2, 20.6, 0x43525f, ''); f.face('paint', [w.P(c - 3.4, 0.12, 9.0), w.P(c + 3.4, 0.12, 9.0), w.P(c + 3.4, 0.12, 9.06), w.P(c - 3.4, 0.12, 9.06)], 0xd9dee0, w.N)
            for y, t, h, e in ((18.6, 'KE', 1.0, 1.7), (17.4, 'VA', 1.0, 2.4), (14.6, 'TOIMITILAA', 0.8, 0), (12.9, 'VUOKRATAAN', 0.8, 0), (9.5, 'KEVA', 0.9, -1.8)): w.sign(c + e, y, t, h, 0xe9edee, depth=0.02, o=0.12)
            w.sign(4.8 if left else w.L - 4.8, 19.6, 'TILASTOKESKUS', 0.62, 0xe9e6df, depth=0.06, o=0.05)
    A.roof(0x99938d); A.coping(0x8a4d3f, 0.3, 0.12); U = A.upper(5, T0, T0 + 3.4)
    for w in U.sides(): w.wall('metal', 0x5d5450, w.ribbon(T0, 1, 3, 1.2, 1.1, 1.0), depth=0.08, nx=max(1, round(w.L / 2.0)), frame=0x8d8a86)
    U.roof(0x8f8a84)
    # the dark tower
    T = Block(S, k, f, poly=D, top=40.4)
    for w in T.sides():                                              # (cassettes of bronzed steel, no two of quite one shade, a bright joint at each floor)
        w.wall('paint', 0x857677, [(w.L / 2 - 0.9, w.L / 2 + 0.9, 8 + j * 3.6, 10.2 + j * 3.6) for j in range(8)] if w.L < 16 else [], depth=0.12, nx=2, frame=0x9a9496, lo=0x8f9ca6, hi=0xc9d4da)
        n = max(1, round(w.L / 2.75)); b = w.L / n
        for j in range(9):
            for i in range(n):
                if w.L < 16 and abs((i + 0.5) * b - w.L / 2) < b * 0.5 + 0.9: continue
                k.face('paint', [w.P(i * b + 0.05, 0.03, 5.7 + j * 4), w.P((i + 1) * b - 0.05, 0.03, 5.7 + j * 4), w.P((i + 1) * b - 0.05, 0.03, 9.45 + j * 4 if j < 8 else 40.3), w.P(i * b + 0.05, 0.03, 9.45 + j * 4 if j < 8 else 40.3)], dim(0x8d7d7c, 0.9 + 0.2 * ((i * 7 + j * 5 + i * j) % 9) / 8), w.N)
            w.box('metal', 0, w.L, 0, 0.06, 5.5 + j * 4, 5.65 + j * 4, 0xa89fa0, '')
    T.roof(0x7d7875); T.coping(0x4d484a, 0.4, 0.1)
    # the bay: a half round of dark glass from the first floor to the roof, on a ribbed neck and a polished column
    u, v = S.uv((1750.6, 7889.4)); g = M.ground(1750.6, 7888.2); r = 2.35; n = 14; c = lambda i, r, y: (u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n), y)
    k.lathe('granite', u, v, [(1.05, g - 0.4), (1.05, g + 3.0), (1.2, g + 3.05), (1.2, g + 3.2)], 0x77716f, 16, cap=False); k.lathe('metal', u, v, [(1.2, g + 3.2), (1.3, g + 4.4), (r, g + 5.0)], 0x4a4d50, 16, cap=False); rows = 5; row = (T0 + 1.0 - g - 5.0) / rows
    for j in range(rows):
        for i in range(n):
            y0, y1 = g + 5.0 + j * row, g + 5.0 + (j + 1) * row; N = (math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n), 0); k.face('panes', [c(i, r, y0 + 0.5), c(i + 1, r, y0 + 0.5), c(i + 1, r, y1), c(i, r, y1)], mixed(0x5f6f78, 0x9fb0b8, (i % 3) / 3), N, uv=[(i % 8 + a, j + b) for a, b in ((0.08, 0.2), (0.92, 0.2), (0.92, 0.82), (0.08, 0.82))]); k.face('metal', [c(i, r, y0), c(i + 1, r, y0), c(i + 1, r, y0 + 0.5), c(i, r, y0 + 0.5)], 0x4a4d50, N)
            if j == 0: f.bar('metal', c(i, r + 0.05, y0), c(i, r + 0.05, g + 5.0 + rows * row), 0.07, 0.07, 0x3f4245, skip='az')
    k.lathe('metal', u, v, [(r + 0.15, T0 + 0.9), (r + 0.15, T0 + 1.3), (0, T0 + 1.5)], 0x4a4d50, 16)


def flats():
    """New flats: dark brown brick over cream brick laid open in patterns, and the grey brick house beside it."""
    for base, x, z, col, foot in ((-44, 1685, 7821, 0x7d5a4a, 'cream'), (-55, 1714, 7837, 0x8d98a4, 'grey'), (-75, 1714, 7837, 0xb7a48e, 'sand'), (-47, 1714, 7837, 0xc9c3b8, 'sand')):
        B = Block(S, k, f, base, x, z, simp=0.6); g0 = min(M.ground(*c) for c in B.poly.exterior.coords); B.top = max(B.top, 22.6 if base == -44 else B.top); low = 6.9 if base != -75 else 5.4
        for w in B.sides():
            if w.L < 2.0: w.face('brick', w.poly, w.tone(col)); continue
            rows = round((B.top - 0.9 - low) / 3.05); row = (B.top - 0.7 - low) / rows; end = 4.0 if base == -44 and w.L > 20 else 0.7
            R = w.grid(low, rows, row, 3.15 if base == -44 else 3.7, 1.55 if base == -44 else 1.8, row - 0.75, 0.42, 0.7, end if w.at(w.L)[0] > w.at(0)[0] else 0.7); w.wall('brick', col, R, Z=w.zone(low), depth=0.2, nx=2, ny=1, frame=0xc9ccc8 if base != -55 else 0xeceeee, lo=0xa3abb0, hi=0xdfe3e4, cell=1.6)
            for r in R if w.seen() else []:
                if base == -44: w.small(lambda: w.box('brick', r[0] - 0.1, r[1] + 0.1, 0, 0.03, r[3], r[3] + 0.3, 0xc9b49a, ''))
                else: w.small(lambda: w.box('brick', r[0] - 0.05, r[1] + 0.05, 0, 0.04, r[3], r[3] + 0.32, dim(col, 1.12), ''))
                if (round(r[0] * 7) + round(r[2])) % 3 == 0: w.bars(r[0], r[1], r[2], 1.0, 0x70757a) if w.seen() else None
            cc = 0xd9cbb2 if foot != 'grey' else 0x99a2ab; n = max(1, round(w.L / 3.6)); b = w.L / n
            w.wall('brick' if foot != 'grey' else 'metal', cc, [((i + 0.5) * b - 1.0, (i + 0.5) * b + 1.0, max(w.yg((i + 0.5) * b), g0) + 0.35, low - 0.7) for i in range(n) if i % 4 != 3 or foot == 'grey'], Z=w.zone(-9, low), depth=0.3, nx=2, ny=2, frame=0x4c5356, lo=0x8f9a9c, hi=0xc9d2d0, cell=2.0)
            w.line(low - 0.15, 0.4, 0.06, dim(col, 0.9), 'brick')
            if foot == 'cream' and w.seen():
                for i in range(n):
                    if i % 4 == 3:
                        for j in range(12):
                            for e in range(4): s = (i + 0.5) * b - 1.2 + e * 0.6 + (0.3 if j % 2 else 0); y = w.yg(s) + 0.4 + j * 0.27; f.face('brick', [w.P(s, 0.05, y), w.P(s + 0.26, 0.05, y), w.P(s + 0.26, 0.05, y + 0.13), w.P(s, 0.05, y + 0.13)], 0xf0e4cc, w.N); f.face('brick', [w.P(s, 0.01, y - 0.09), w.P(s + 0.26, 0.01, y - 0.09), w.P(s + 0.26, 0.05, y), w.P(s, 0.05, y)], 0x8d7f6a, (0, 0, -1))
            if base == -44 and w.looks(118): e = w.L - 2.2 if w.at(w.L)[0] > w.at(0)[0] else 2.2; w.box('metal', e - 0.6, e + 0.6, 0, 0.08, 17.6, 20.8, 0x4a3b34, ''); [w.sign(e, 20.0 - j * 0.72, t, 0.6, 0xb79f86, depth=0.02, o=0.09) for j, t in enumerate('HOAS')]
        B.roof(0x8d8a86 if base != -75 else 0x8a9a78); B.coping(dim(col, 0.8), 0.3, 0.06); D = B.deck(30)


def grid265():
    """The brown-grey brick grid: deep square lights eight floors up, the topmost two joined into tall slots, great flat arches at the west end's foot."""
    B = Block(S, k, f, 265, 1793, 7826, simp=0.8); col = 0xa28d7d; low = 7.3; rows = 6; row = (B.top - 0.9 - low) / (rows + 0.9)
    for w in B.sides():
        if w.L < 2.4: w.face('brick', w.poly, w.tone(col)); continue
        street = w.looks(119) and w.L > 40; west = w.looks(-144); n = max(1, round(w.L / (4.3 if street else 3.4))); b = w.L / n; m = 0.42
        R = [(i * b + m, (i + 1) * b - m, low + j * row + 0.5, low + (j + (1 if j < rows - 1 else 1.9)) * row - 0.1) for i in range(n) for j in range(rows)]
        w.wall('brick', col, R, Z=w.zone(low), depth=0.42, nx=2, frame=0x55504e, lo=0x8a99a6, hi=0xcfdbe4, cell=2.0)
        for i, r in enumerate(R):                                    # (a wine-red board beside each light)
            if (i // rows + i) % 2 == 0: s = r[0] if (i // rows) % 2 else r[1] - 0.75; k.face('metal', [w.P(s, -0.36, r[2]), w.P(s + 0.75, -0.36, r[2]), w.P(s + 0.75, -0.36, r[3]), w.P(s, -0.36, r[3])], 0x84545a, w.N)
        if west and w.L > 30:
            Z = w.zone(-9, low); H = [Polygon([(s, w.g - 1), (s + l, w.g - 1), *arch(l, 2.6, w.g + 1.3, 14, s)[::-1]]) for s, l in ((3, 12.5), (17.5, 12.5), (32, 11))]; w.face('brick', Z.difference(unary_union(H)), w.tone(col)); w.face('glass', Z, 0x3d4247, -1.6)
            for h in H:
                c = list(h.exterior.coords)[2:-1]; [k.face('brick', [w.P(p[0], 0, p[1]), w.P(q[0], 0, q[1]), w.P(q[0], -1.6, q[1]), w.P(p[0], -1.6, p[1])], dim(col, 0.8), (0, 0, -1)) for p, q in zip(c, c[1:])]
        else:
            w.wall('brick', col, [(i * b + 0.55, (i + 1) * b - 0.55, max(w.yg(i * b), w.yg((i + 1) * b)) + 0.8, low - 0.75) for i in range(n)], Z=w.zone(-9, low), depth=0.4, nx=2, frame=0x55504e, lo=0x77838b, hi=0xb9c3c8, cell=2.2)
            for i in range(n): w.small(lambda: w.box('metal', i * b + 0.6, (i + 1) * b - 0.6, -0.2, 0.02, low - 1.25, low - 0.8, 0xa9713f, '')) if street and i % 3 else None
            for i in range(n + 1): s = min(w.L - 0.5, max(0.5, i * b)); w.box('concrete', s - 0.52, s + 0.52, 0, 0.05, w.yg(s) - 0.6, w.yg(s) + 0.8, 0xc4b5a6, 'b')
        if street: [w.sign((i + 0.5) * b, w.yg((i + 0.5) * b) + 1.5, 'MERIA', 0.55, 0xdfe3e3, depth=0.01, o=-0.3) for i in (2, 5)]
    B.roof(0x8b9478); B.coping(dim(col, 0.85), 0.35, 0.08); D = B.deck(30)


def drum266():
    """Yrittäjätalo: brick with pairs of white windows, and at the crossing a drum of glass with red fins under a ring of letters."""
    B = Block(S, k, f, 266, 1841, 7854, simp=0.8, top=28.0); BR = 0xa8584a; c0, r = (1831.6, 7898.6), 6.6; rows = 6; low = 7.6; row = (B.top - 1.0 - low) / rows
    P = B.poly.difference(Point(*c0).buffer(r - 0.8)); B.poly = max(getattr(P, 'geoms', [P]), key=lambda g: g.area).simplify(0.8)
    for w in B.sides():
        if Point(*c0).distance(Point(*w.mid)) < r + 0.3: continue
        if w.L < 3: w.face('brick', w.poly, w.tone(BR)); continue
        n = max(1, round(w.L / 4.9)); b = w.L / n; R = [(i * b + b / 2 - 1.55, i * b + b / 2 + 1.55, low + j * row + 1.0, low + j * row + 2.55) for i in range(n) for j in range(rows)]
        w.wall('brick', BR, R + [(i * b + 0.6, (i + 1) * b - 0.6, max(w.yg(i * b), w.yg((i + 1) * b)) + 1.5, low - 1.0) for i in range(n)], depth=0.16, nx=3, frame=0xf3f1ea, lo=0x8f989f, hi=0xc9d0d3, cell=1.6)
        for i in range(n + 1): s = min(w.L - 0.3, max(0.3, i * b)); w.box('brick', s - 0.3, s + 0.3, 0, 0.18, low, B.top - 0.5, dim(BR, 0.96), 'b')
        w.line(low - 0.55, 0.5, 0.1, 0xcfc6b8, 'plaster'); w.box('granite', 0, w.L, 0, 0.1, w.g - 0.6, w.g + 1.35, 0x8d8585, 'b')
        if w.looks(119): w.sign(w.L - 6 if w.at(w.L)[0] > w.at(0)[0] else 6, low + row + 0.1, 'KALASATAMA', 0.8, WHITE, depth=0.1, o=0.2)
    B.roof(0x8f8983); B.coping(dim(BR, 0.85), 0.35, 0.1); u, v = S.uv(c0); g = M.ground(c0[0] + 5, c0[1] + 6); n = 20; q = lambda i, r, y: (u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n), y); top = 29.2
    for j in range(rows + 1):
        y0, y1 = (g - 0.4, low) if j == 0 else (low + (j - 1) * row, low + j * row)
        for i in range(n):
            N = (math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n), 0); m = y0 + (0.5 if j else 1.0)
            if B.poly.contains(Point(c0[0] + N[0] * (r + 0.6), c0[1] + N[1] * (r + 0.6))): continue
            k.face('panes', [q(i, r, m), q(i + 1, r, m), q(i + 1, r, y1), q(i, r, y1)], mixed(0x6f8290, 0xb4c4cc, ((i * 5 + j * 3) % 7) / 7), N, lit=True, uv=[(i % 8 + a, j + e) for a, e in ((0.07, 0.18), (0.93, 0.18), (0.93, 0.84), (0.07, 0.84))]); k.face('metal', [q(i, r, y0), q(i + 1, r, y0), q(i + 1, r, m), q(i, r, m)], 0x9c4840 if j else 0x5b5658, N)
            f.bar('metal', q(i, r + 0.05, y0), q(i, r + 0.05, y1), 0.08, 0.08, 0xd5d8d6 if j else 0x4b4e52, skip='az')
        if j:
            for e, h in ((0.55, 0.28), (0.95, 0.05)): k.lathe('metal', u, v, [(r + e - 0.1, y0 + h), (r + e + 0.1, y0 + h), (r + e + 0.1, y0 + h + 0.12), (r + e - 0.1, y0 + h + 0.12)], 0xb8483e, n, cap=False)
            for i in range(0, n, 2): f.bar('metal', q(i, r, y0 + 0.3), q(i, r + 1.0, y0 + 0.1), 0.05, 0.05, 0xb8483e)
    k.lathe('metal', u, v, [(r + 0.1, low - 0.7), (r + 2.2, low - 0.5), (r + 2.3, low - 0.25), (r + 2.2, low - 0.05), (r, low + 0.1)], 0x6b7a88, n, cap=False); k.lathe('metal', u, v, [(r + 0.2, B.top - 0.9), (r + 0.35, B.top - 0.6), (r + 0.35, top - 0.7), (r - 0.4, top), (0, top + 0.6)], 0x5f6a72, n)
    for i in range(10): a = math.radians(-20 + i * 16); f.bar('metal', (u + (r + 1.7) * math.cos(a), v + (r + 1.7) * math.sin(a), g - 0.2), (u + (r + 1.7) * math.cos(a), v + (r + 1.7) * math.sin(a), low - 0.5), 0.14, 0.14, 0x5b6b7c, skip='az')
    for i, ch in enumerate('YRITTÄJÄTALO'):                          # (the letters stand round its edge, read from the crossing)
        a = math.radians(118 - i * 9.2); e, t = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); x, z = c0[0] + e[0] * (r + 0.3), c0[1] + e[1] * (r + 0.3); L_ = Block(S, k, f, poly=Polygon([(x - t[0], z - t[1]), (x + t[0], z + t[1]), (x + t[0] - e[0], z + t[1] - e[1]), (x - t[0] - e[0], z - t[1] - e[1])]), y0=20, top=30); w = max(L_.sides(), key=lambda w: w.n[0] * e[0] + w.n[1] * e[1]); w.sign(w.L / 2, B.top - 0.35, ch, 1.35, WHITE, depth=0.12, o=0.1)


for fn in (yardhouse, statistics, flats, grid265, drum266):
    a = [sum(len(g.p) - 2 for g in q.f) for q in (k, f)]; fn(); print(fn.__name__, *(sum(len(g.p) - 2 for g in q.f) - e for q, e in zip((k, f), a)))
things.tyopaja(S, k, f)
finish(S, k, f)
