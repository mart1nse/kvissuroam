"""Sörnäisten rantatie 29 and 31 and Suvilahdenkatu 10, the west side of the lap's fast sweep (tools/hel/blender/blocks.py), after street photographs of
2024 and 2026: the dark red office of 1993 with its corner of open red frames before mirrored glass, the yellow brick house, the red-brown office on its
concrete ground floor; and the white footbridge that comes out of the corner on one fat red pillar.

    /tmp/bv/bin/python tools/hel/blender/thunder_west.py
"""
import math

from blocks import C, DARK, STEEL, WHITE, Block, Kit, Point, Polygon, Site, box, dim, finish, flag, mixed
from blocks import M

S = Site('thunderwest', (1340.0, 7990.0), 2.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
RED, FRAME = 0x9c4a42, 0x8d3f39
MIR0, MIR1 = 0x9fb3c4, 0xdfe9f0


def office29():
    B = Block(S, k, f, 272, 1325, 8051, simp=1.4, top=21.3); rows = 4; row = 3.5; cx, cz = 1313.6, 8083.0; q = 9.0      # (its corner to the crossing)
    foot = 21.3 - 0.75 - rows * row
    for w in B.sides():
        if w.L < 2.2: w.face('panels', w.poly, w.tone(RED)); continue
        shore, hill = w.looks(30) and w.L > 40, w.looks(124) and w.L > 40
        if not (shore or hill):
            if max(w.gs) > foot: w.wall('panels', RED, w.ribbon(foot + row, rows - 1, row, 1.6, 0.95, 0.5), depth=0.14, nx=max(1, round(w.L / 1.5)), frame=0xb9b6ad)
            else: w.wall('panels', RED, w.ribbon(foot, rows, row, 1.6, 0.95, 0.5), depth=0.14, nx=max(1, round(w.L / 1.5)), frame=0xb9b6ad)
            continue
        flip = math.hypot(w.at(0)[0] - cx, w.at(0)[1] - cz) > 20; c0, c1 = (w.L - q, w.L) if flip else (0.0, q); a, b = (0.0, w.L - q) if flip else (q, w.L)
        w.wall('panels', RED, [(a + 0.6, b - 0.4, foot + j * row + 0.95, foot + j * row + 2.6) for j in range(rows)], Z=w.zone(foot, 99, a, b), depth=0.12, nx=round((b - a) / 1.5), frame=0xc9c6bc, lo=0x8d99a6, hi=0xcfd8e0, cell=1.5)
        # the ground floor: shop windows drawn in behind square red piers, a beige band over them
        w.face('panels', w.zone(foot - 1.3, foot, a, b), dim(RED, 0.92)); k.face('concrete', [w.P(a, 0, foot - 1.3), w.P(b, 0, foot - 1.3), w.P(b, -2.4, foot - 1.3), w.P(a, -2.4, foot - 1.3)], 0x7d6a62, (0, 0, -1))
        Z = w.zone(-9, foot - 1.3, a, b)
        for s0, s1 in [(a + i * (b - a) / 6, a + (i + 1) * (b - a) / 6) for i in range(6)]:
            g = min(w.yg(s0), w.yg(s1)); m = g + 0.9; k.face('concrete', [w.P(s0, -2.4, g - 0.6), w.P(s1, -2.4, g - 0.6), w.P(s1, -2.4, m), w.P(s0, -2.4, m)], 0xb9ae9c, w.N)
            if foot - 1.3 - m > 0.6: w.pane(s0, s1, m, foot - 1.3, -2.4, 3, 0x4a3f3c, 4, lo=0x9b968c, hi=0xd9d2c4, cell=2.0)
            w.pier(s0 + 0.5, 0.75, 0.22, g - 0.6, foot - 0.2, FRAME, 'panels')
            f.box('metal', *w.Q(s0 + 1.2, s1 - 0.4, -2.35, -1.2), foot - 1.9, foot - 1.75, 0xc23a34) if hasattr(w, 'Q') else None
        # signs on the bands by the corner (their words shortened)
        s = (b - 6.5) if flip else (a + 6.5); y = lambda j: foot + j * row + 2.72
        w.sign(s, y(2) + 0.1, 'KALASATAMAN', 0.8, WHITE, depth=0.06, o=0.05); w.sign(s, y(0) + 0.1, 'RAHOITTAMO', 0.62, WHITE, depth=0.06, o=0.05)
        e = [w.P(s + (4.6 if not flip else -4.6) + 1.35 * math.cos(2 * math.pi * i / 16), 0.08, y(3) - 0.2 + 0.72 * math.sin(2 * math.pi * i / 16)) for i in range(16)]; k.face('metal', e, 0xf4f0ea, w.N)
        k.face('metal', [(p[0] + w.n[0] * 0.03, p[1] + w.n[1] * 0.03, p[2] * 0.86 + (y(3) - 0.2) * 0.14) for p in e], 0xc6343a, w.N)
        # the corner's frame: open squares of red beams three wide and four high, mirrored glass two metres behind
        k.face('panels', [w.P(c0 if flip else c1, 0, foot - 1.0), w.P(c0 if flip else c1, -2.6, foot - 1.0), w.P(c0 if flip else c1, -2.6, B.top), w.P(c0 if flip else c1, 0, B.top)], dim(RED, 0.8), w.T if flip else w.W)
        for y0, y1 in ((foot - 0.4, foot + 3.1), (foot + 3.9, foot + 8.9), (foot + 9.7, B.top - 0.75)): w.pane(c0 + (0 if flip else 2.6), c1 - (2.6 if flip else 0), y0 + 0.2, y1 + 0.3, -2.6, 5, 0xd7dbd8, 4, 2, lo=MIR0, hi=MIR1, cell=1.6)
        for y0 in (foot - 1.1, foot + 3.1, foot + 8.9, B.top - 0.75): w.box('panels', c0, c1, -0.75, 0.05, y0, y0 + 0.8, FRAME, ''); w.box('concrete', c0, c1, -2.6, -0.75, y0 + 0.35, y0 + 0.6, 0x9a8f88, '')
        for s in ((c0 + 0.4, c1 - 0.4) if flip else (c1 - 0.4, c0 + 0.4)): w.box('panels', s - 0.42, s + 0.42, -0.75, 0.06, w.yg(s) - 0.6, B.top, FRAME, 'b')
        w.face('concrete', w.zone(-9, foot - 1.1, c0, c1), 0xa59a8a, -5.0)
    B.roof(0xa39d94); B.coping(FRAME, 0.35, 0.1)
    U = B.upper(2.6, 21.3, 24.4); keep = Polygon([(cx - 14, cz - 14), (cx + 6, cz - 14), (cx + 6, cz + 6), (cx - 14, cz + 6)])
    P = U.poly.difference(Point(cx - 3.4, cz - 4.4).buffer(6.4)); U = Block(S, k, f, poly=max(getattr(P, 'geoms', [P]), key=lambda g: g.area).simplify(0.4), y0=21.3, top=24.4)
    for w in U.sides(): w.wall('panels', dim(RED, 1.04), w.ribbon(21.3, 1, 3.1, 1.35, 1.1, 0.8), depth=0.1, nx=max(1, round(w.L / 1.5)), frame=0xb9b6ad)
    U.roof(0xa09a92); U.coping(0xc9b9b0, 0.25, 0.1); D = U.deck(30)
    # the glass drum on its corner with a white ring round it
    u, v = S.uv((cx - 3.6, cz - 4.6)); r = 5.4; n = 20; c = lambda i, e, y: (u + e * math.cos(2 * math.pi * i / n), v + e * math.sin(2 * math.pi * i / n), y)
    for i in range(n):
        N = (math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n), 0.1); q0, q1 = c(i, r, 21.3), c(i + 1, r, 21.3); p0, p1 = c(i, r, 26.2), c(i + 1, r, 26.2); t0, t1 = c(i, 1.6, 28.6), c(i + 1, 1.6, 28.6)
        for j, (a, b, d, e) in enumerate(((q0, q1, p1, p0), (p0, p1, t1, t0))): k.face('panes', [a, b, d, e], lambda u, v, y: mixed(MIR1, 0xb8c9d6, (y - 21) / 8), N, lit=True, uv=[(i % 8 + g, 2 + j + h) for g, h in ((0.06, 0.18), (0.94, 0.18), (0.94, 0.84), (0.06, 0.84))])
        k.bar('metal', c(i, r + 0.04, 21.3), c(i, r + 0.04, 26.2), 0.08, 0.08, 0xdfe3e2, skip='az'); k.bar('metal', p0, t0, 0.08, 0.08, 0xdfe3e2, skip='az')
    k.lathe('metal', u, v, [(1.6, 28.6), (0.05, 28.8)], 0xdfe3e2, n); k.lathe('metal', u, v, [(r + 0.02, 23.6), (r + 0.16, 23.62), (r + 0.16, 23.8), (r, 23.82)], 0xdfe3e2, n, cap=False)
    k.lathe('metal', u, v, [(r + 1.5, 24.1), (r + 2.0, 24.1), (r + 2.0, 24.75), (r + 1.5, 24.75), (r + 1.5, 24.1)], 0xf1f1ec, 28, cap=False)
    for i in range(8): a = 2 * math.pi * i / 8; f.bar('metal', (u + r * math.cos(a), v + r * math.sin(a), 24.4), (u + (r + 1.6) * math.cos(a), v + (r + 1.6) * math.sin(a), 24.4), 0.09, 0.09, 0xdfe3e2)


def yellow31():
    """Nr 31: yellow brick under orange tin, four rows of small windows, a taller half at its north end."""
    B = Block(S, k, f, 283, 1351, 8006, simp=0.8, top=17.6); col = 0xd6b275
    for w in B.sides():
        if w.L < 2.2: w.face('brick', w.poly, w.tone(col)); continue
        low = w.looks(-150) and w.near(1341.5, 8006, 6) or w.looks(120) and w.near(1341.6, 7988.7, 6)
        n = 3 if low else 4; w.wall('brick', col, w.grid(4.2, n, 3.35, 3.2, 1.5, 1.5, 0.95, 0.8), depth=0.16, nx=2, frame=0xf1ece0, sill=0xb7a98f, lo=0x9aa5b2, hi=0xd9dfe6)
        if w.looks(30) and w.L > 40:
            w.box('stone', 0, w.L, 0, 0.09, w.g - 0.6, w.g + 0.9, 0xa79f93, 'b')
            for i in range(5): s = 4.5 + i * 10.6; w.box('metal', s - 1.5, s + 1.5, 0.0, 0.06, w.yg(s) + 0.05, w.yg(s) + 2.6, 0x7b6a58, 'b')
    B.skirt(7.4, 17.6, 20.4, 0xcf7a52, 'metal', 0.4); R = B.poly.buffer(-7.4, join_style=2)
    if not R.is_empty: B.roof(0xcf7a52, 20.4, 'metal', poly=max(getattr(R, 'geoms', [R]), key=lambda g: g.area))


def office10():
    """Suvilahdenkatu 10: red-brown tiles, a window of five panes in each bay of its five floors, two storeys of concrete under them with a dark drive behind."""
    B = Block(S, k, f, 304, 1375, 7921, simp=1.0); BROWN, CON = 0x93493d, 0xa9a7a1; foot = 8.0; rows = 5; row = (B.top - 0.7 - foot) / rows
    for w in B.sides():
        if w.L < 2.5: w.face('panels', w.poly, w.tone(BROWN)); continue
        street = w.looks(30) and w.L > 60; end = w.looks(-60) and w.near(1409, 7904, 12)
        if end: w.face('panels', w.zone(w.g + 1.0), w.tone(BROWN)); w.face('concrete', w.zone(-9, w.g + 1.0), CON); continue                    # (blind to the north)
        n = max(1, round(w.L / 9.3)); b = w.L / n; R = [(i * b + 0.75, (i + 1) * b - 0.75, foot + j * row + 1.05, foot + j * row + 2.85) for i in range(n) for j in range(rows)]
        w.wall('panels', BROWN, R, Z=w.zone(foot), depth=0.22, nx=5, frame=0xd6d3cb, fw=0.09, lo=0x9ca8b4, hi=0xdfe5ea, cell=1.5)
        for i in range(1, n): w.small(lambda: w.box('metal', i * b - 0.04, i * b + 0.04, 0.0, 0.02, foot, B.top, dim(BROWN, 0.6), ''))
        if not street: w.wall('concrete', CON, [(i * b + 1.2, (i + 1) * b - 1.2, w.g + 1.4, foot - 1.2) for i in range(n)] if foot - w.g > 3.6 else [], Z=w.zone(-9, foot), depth=0.3, nx=4, kind='glass'); continue
        # towards the shore road: piers and two concrete parapets before a dark drive
        w.face('concrete', w.zone(-9, foot), 0x4e4a48, -4.2); k.face('concrete', [w.P(0, 0, foot), w.P(w.L, 0, foot), w.P(w.L, -4.2, foot), w.P(0, -4.2, foot)], 0x837a74, (0, 0, -1))
        for s, N in ((0, w.T), (w.L, w.W)): k.face('concrete', [w.P(s, 0, w.g - 0.6), w.P(s, -4.2, w.g - 0.6), w.P(s, -4.2, foot), w.P(s, 0, foot)], 0x6f6a66, N)
        for i in range(n + 1): s = min(w.L - 0.4, max(0.4, i * b)); w.box('concrete', s - 0.4, s + 0.4, -0.8, 0.12, w.yg(s) - 0.6, foot, CON, 'b')
        for i in range(n):
            if i == 0 and w.at(0)[1] < 7920 or i == n - 1 and w.at(w.L)[1] < 7920: continue                                                    # (the gate to the drive)
            g = min(w.yg(i * b), w.yg((i + 1) * b)); w.box('concrete', i * b + 0.4, (i + 1) * b - 0.4, -0.35, 0.0, g - 0.6, g + 1.15, dim(CON, 0.95), 'b'); w.box('concrete', i * b + 0.4, (i + 1) * b - 0.4, -0.35, 0.05, foot - 2.9, foot - 1.6, CON, '')
        # yellow window letters by the north end, and two beach flags at the gate
        north = w.at(0)[1] < w.at(w.L)[1]; at = lambda i: (i if north else n - 1 - i)
        for i, t in ((0, 'FIT' if north else 'EASY'), (1, 'EASY' if north else 'FIT')) if not north else ((1, 'FIT'), (0, 'EASY')):
            c = (at(i) + 0.5) * b; y = foot + 2 * row + 1.05; w.box('metal', c - b / 2 + 0.75, c + b / 2 - 0.75, -0.2, -0.13, y, y + 1.8, 0xd9d94a, ''); w.sign(c, y + 0.28, t, 1.25, 0x2c2c2c, depth=0.02, o=-0.12)
        for e in (0.8, 5.2):
            c = (at(0) + 0.5) * b - 2.2 + e; x, z = w.at(c, 1.6); u, v = S.uv((x, z)); g = M.ground(x, z); f.tube('metal', [(u, v, g - 0.1), (u, v, g + 4.3)], 0.03, 0xdadada, 5)
            f.face('sheet', [(u + w.t[0] * a, v + w.t[1] * a, g + h) for a, h in ((0, 0.7), (0.75, 0.9), (0.85, 3.2), (0.55, 4.0), (0, 4.3))] if hasattr(w, 't') else [(u, v, g + 0.7), (u + 0.75, v, g + 0.9), (u + 0.85, v, g + 3.2), (u, v, g + 4.3)], 0xe3dc4c, w.N)
    B.roof(0xa09a93); B.coping(dim(BROWN, 0.8), 0.3, 0.08); D = B.deck(30)
    x, z = 1398.0, 7898.0; u, v = S.uv((x, z)); g = M.ground(x, z); k.lathe('metal', u, v, [(1.7, g - 0.4), (1.7, g + 9.6), (1.2, g + 10.3), (0.0, g + 10.6)], 0xb9bcbd, 16)                 # (the silver silo at its back corner)
    for i in range(3): p = B.sides()[0]; x, z = 1391 + i * 3.4, 7950 - i * 5.9; u, v = S.uv((x, z)); f.tube('metal', [(u, v, B.top), (u, v, B.top + 5.5)], 0.05, 0xd9dbdc, 5)


office29(); yellow31(); office10()
finish(S, k, f)
