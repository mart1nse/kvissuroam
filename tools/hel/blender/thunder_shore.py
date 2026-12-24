"""Sörnäisten rantatie 23a to 27, the houses the lap goes by on its way north (tools/hel/blender/blocks.py), after street photographs of August 2026: the
union's house of 1988 in pale green tiles with its round glass-topped tower, the grey office beside it, the brick office and the old brick factory at
the corner of Vilhonvuorenkatu.

    /tmp/bv/bin/python tools/hel/blender/thunder_shore.py
"""
import math

import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Kit, Point, Site, awning, box, dim, finish, flag

S = Site('thundershore', (1200.0, 8190.0), 2.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
TILE, TEAL, TEAL2, RIM = 0xc3c4b6, 0x7ea8a2, 0xb9dcd4, 0xd9dcd8


def bands(w, foot, rows, row, h, col, part='slabs', bay=8.0, gap=1.2, **o):
    """Ribbons of windows, `bay` long with a ribbed panel `gap` wide between them."""
    n = max(1, round(w.L / bay)); b = w.L / n; g = gap if n > 1 else 0.0; R = [(max(0.35, i * b + g / 2), min(w.L - 0.35, (i + 1) * b - g / 2), foot + j * row + 1.05, foot + j * row + 1.05 + h) for j in range(rows) for i in range(n)]
    w.wall(part, col, R, Z=o.pop('Z', None), depth=0.14, nx=max(1, round(b / 1.9)), frame=o.pop('frame', 0xe3e8e4), lo=TEAL, hi=TEAL2, cell=2.0)
    for j in range(rows):
        for i in range(1, n):
            for q in range(5): w.small(lambda: w.box('metal', i * b - g / 2 + 0.06, i * b + g / 2 - 0.06, 0, 0.07, foot + j * row + 1.1 + q * h / 5, foot + j * row + 1.1 + (q + 0.55) * h / 5, dim(col, 1.04), ''))
    return R


def jhl():
    B = Block(S, k, f, 268, 1161, 8263, simp=1.2); c, r = (1171.9, 8254.5), 8.3; top = B.top; row = 3.55; tower = Point(*c).buffer(r + 0.3)
    B.poly = max(getattr(B.poly.difference(Point(*c).buffer(r - 0.4)), 'geoms', [B.poly.difference(Point(*c).buffer(r - 0.4))]), key=lambda g: g.area).simplify(0.4)
    B = Block(S, k, f, poly=B.poly, y0=B.y0, top=top)
    for w in B.sides():
        if tower.contains(Point(*w.mid)): continue
        if w.L < 2.5: w.face('slabs', w.poly, w.tone(TILE)); continue
        street = w.looks(53) and w.L > 30 or w.looks(54) and w.L > 8; g = w.g if street else max(w.g, 2.6)
        if not street:
            n = max(1, int((top - g - 0.8) / row)); bands(w, top - n * row - 0.1, n, row, 1.7, TILE, bay=7.8); continue
        top2 = top - 2 * row; base = 2.6 + 4.3                                    # (its two upper storeys are painted lighter, behind a ledge)
        bands(w, base, 3, row, 1.7, TILE, Z=w.zone(base, top2)); bands(w, top2, 2, row, 1.75, 0xe6e6de, 'plaster', gap=0.25, Z=w.zone(top2, top)); w.line(top2 - 0.12, 0.24, 0.35, RIM, 'metal')
        w.shops(w.zone(-9, base - 1.0).difference(box(0, 0, 0, 0)), w.g, base - 1.0 - w.g, 2.6, 0x9fc4bd, 0x6d9d97, fc=0xa9cfc7); w.face('slabs', w.zone(base - 1.0, base), w.tone(TILE), 0.16)
        n = max(1, round(w.L / 7.8))
        for i in range(n + 1): s = min(w.L - 0.55, max(0.55, i * w.L / n)); w.pier(s, 1.1, 0.35, w.g - 0.6, base + 0.7, dim(TILE, 0.94), 'slabs')
        w.line(base + 0.5, 0.3, 0.3, RIM, 'metal')
        if w.L > 30:
            for i in (n - 1, n - 3):                                              # (the sign on its ground floor's glass)
                w.sign((i + 0.62) * w.L / n, w.g + 1.5, 'JHL', 0.85, WHITE, depth=0.03, o=0.03); q = w.P((i + 0.3) * w.L / n, 0.05, w.g + 1.9)
                R = lambda a, m=14: [w.P((i + 0.3) * w.L / n + a * math.cos(2 * math.pi * t / m), 0.05, w.g + 1.9 + a * math.sin(2 * math.pi * t / m)) for t in range(m)]
                k.face('metal', R(1.0), WHITE, w.N); k.face('metal', [(p[0] + w.n[0] * 0.02, p[1] + w.n[1] * 0.02, p[2] - 0.12) for p in R(0.62)], 0x8fbdb5, w.N)
            w.sign(w.L * 0.86, base + 3 * row - 0.15, 'JHL', 1.1, 0xc4483c, depth=0.1, o=0.04)
    B.roof(0xa8a59d); B.coping(RIM, 0.4, 0.28)
    P = B.upper(6.0, top, top + 3.2)
    for w in P.sides(): w.wall('metal', 0xaeb4b2, depth=0)
    P.roof(0x9c9992)
    # the round tower: a ribbon a floor, steel rings before its bands, a glass drum, a lantern and the mast on it
    T = Block(S, k, f, poly=Point(*c).buffer(r, 5), y0=1.8, top=top + 0.6); u, v = S.uv(c); base = 2.6 + 6.0; n = 5; row = (T.top - base) / n
    for w in T.sides():
        w.wall('slabs', TILE, [(0.0, w.L, base + j * row + 1.35, base + j * row + 3.0) for j in range(n)], Z=w.zone(base), depth=0.12, nx=1, frame=0xe3e8e4, lo=TEAL, hi=TEAL2, cell=2.6)
    G = Block(S, k, f, poly=Point(*c).buffer(r - 1.5, 5), y0=1.8, top=base)       # (its foot: glass behind steel columns)
    for w in G.sides(): w.panes(w.poly, 2.0, 3.1, y0=2.5, lo=0x7ea8a2, hi=0xaed6ce, h=(0.05, 0.1, 0xdfe6e2), v=(0.06, 0.08, 0xdfe6e2))
    k.lathe('metal', u, v, [(r, base), (r - 1.6, base)], 0xc9ccc6, 20, cap=False); T.roof(0xa8a59d)
    k.lathe('metal', u, v, [(r + 0.9, 5.55), (r + 1.0, 5.6), (r + 1.0, 5.85), (r - 1.6, 5.9)], 0xe1e4e0, 20, cap=False); k.lathe('metal', u, v, [(r - 1.6, 5.5), (r + 0.9, 5.55)], 0xb9bcb8, 20, cap=False)
    for i in range(6): a = math.radians(-60 + 34 * i); k.lathe('metal', u + (r - 0.3) * math.cos(a), v + (r - 0.3) * math.sin(a), [(0.33, 1.9), (0.33, base)], 0xc3c8c8, 10, cap=False)
    for j in range(n):
        y = base + j * row + 3.05; R = [(u + (r + 0.32) * math.cos(math.radians(-100 + 12 * i)), v + (r + 0.32) * math.sin(math.radians(-100 + 12 * i)), y) for i in range(18)]; f.tube('metal', R, 0.06, RIM, 5)
    k.lathe('metal', u, v, [(r, T.top - 0.2), (r + 0.35, T.top - 0.15), (r + 0.35, T.top + 0.25), (r - 0.8, T.top + 0.3)], RIM, 20, cap=False)
    for rr, y0, y1, r1 in ((6.6, T.top, T.top + 3.0, 6.6), (4.4, T.top + 3.0, T.top + 6.6, 5.0)):
        m = 20
        for i in range(m):
            a, b = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m; q = lambda a, rr, y: (u + rr * math.cos(a), v + rr * math.sin(a), y)
            k.face('panes', [q(a, rr, y0), q(b, rr, y0), q(b, r1, y1), q(a, r1, y1)], 0xa9d6cc, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0), lit=True, uv=[(i % 8 + e, 3 + g) for e, g in ((0.05, 0.16), (0.95, 0.16), (0.95, 0.86), (0.05, 0.86))])
            k.bar('metal', q(a, rr + 0.04, y0), q(a, r1 + 0.04, y1), 0.09, 0.09, 0xd9dedb, skip='az')
        for y, e in ((y0 + 0.05, rr), (y1, r1)): k.lathe('metal', u, v, [(e, y - 0.12), (e + 0.16, y - 0.1), (e + 0.16, y + 0.12), (0.1, y + 0.16)], RIM, 20)
    y0 = T.top + 6.7; h = 13.0; q = [(u + 0.42 * a, v + 0.42 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p in q: k.bar('metal', (*p, y0), (*p, y0 + h), 0.09, 0.09, 0xe6e9e8, skip='az')
    for j in range(13):
        for a in range(4): b = (a + 1) % 4; e = j % 2; f.bar('metal', (*q[a], y0 + j + e), (*q[b], y0 + j + 1 - e), 0.05, 0.05, 0xe6e9e8)
    k.bar('metal', (u, v, y0 + h), (u, v, y0 + h + 3), 0.06, 0.06, 0xe6e9e8, skip='a')
    for i in range(5): x, z = 1178.0 - i * 6.1, 8272.0 + i * 4.5; flag(S, f, x, z, 2.6, 10.5, 0xe07a4a if i in (0, 2) else 0xf2f1ec, None)      # (the poles on the lawn before it)


def office25():
    """Nr 25: warm grey slabs, long dark ribbons, deep balconies at its end; the ground floor drawn in behind dark columns; the northern half painted white."""
    B = Block(S, k, f, 234, 1223, 8194, simp=1.6); top = B.top; g = 2.3; foot = g + 4.1; rows = 6; row = (top - 1.0 - foot) / rows; GREY, W = 0xc6bba9, 0xeae7df
    for w in B.sides():
        if w.L < 2.2: w.face('panels', w.poly, w.tone(GREY)); continue
        street, end = w.looks(36) and w.L > 60, w.looks(126) and w.L > 10
        if street:
            flip = w.at(0)[0] > w.at(w.L)[0]; near = w.L - 27 if flip else 27     # (s of the change from grey to white: 27 m from the end by the union's house)
            for a, b, col, part in ((near, w.L, GREY, 'panels'), (0, near, W, 'plaster')) if flip else ((0, near, GREY, 'panels'), (near, w.L, W, 'plaster')):
                R = [(a + 0.5, b - 0.3, foot + j * row + 0.95, foot + j * row + 2.55) for j in range(rows)]
                w.wall(part, col, R, Z=w.zone(foot, 99, a, b), depth=0.2, frame=0x59534c if col == GREY else 0xe3e2dc, nx=round((b - a) / 1.6), lo=0x8a9099, hi=0xc3c8ce, cell=1.6)
                if col == GREY:
                    for j in range(rows): w.box('metal', a + 0.5, b - 0.3, 0, 0.75, foot + j * row + 2.6, foot + j * row + 2.68, 0xb3aa9b, '')          # (the shades over its ribbons)
            w.line(foot - 0.3, 0.3, 0.0, dim(GREY, 0.9), 'panels'); k.face('concrete', [w.P(0, 0, foot), w.P(w.L, 0, foot), w.P(w.L, -2.6, foot), w.P(0, -2.6, foot)], 0x8d857a, (0, 0, -1))
            w.shops(w.zone(-9, foot), w.g, foot - w.g, 2.6, 0x4b443d, 0x4a4a4c, fc=0x6b6259)
            for i in range(18): s = min(w.L - 0.4, 0.4 + i * w.L / 17); w.pier(s, 0.6, 0.45, w.g - 0.5, foot, 0x7a6f63, 'concrete')
        elif end:                                                    # its end by the crossing: a blind stair, open balconies, a blind panel
            a, b = 3.0, 8.6; w.face('panels', w.zone(foot, 99, -1, a), w.tone(dim(GREY, 0.93))); w.face('panels', w.zone(foot, 99, b, 99), w.tone(GREY)); w.face('glass', w.zone(-9, foot), 0x3d3d3f, -0.6)
            for j in range(rows):
                y = foot + j * row; w.pane(a, b, y + 1.0, y + row, -0.9, j, 0x4b443d, 4, lo=0x6d737c, hi=0x9aa0a8); w.face('panels', box(a, y, b, y + 1.05), dim(GREY, 1.02), 0.12)
                for s, n in ((a, w.T), (b, w.W)): k.face('panels', [w.P(s, 0.12, y), w.P(s, -0.9, y), w.P(s, -0.9, y + row), w.P(s, 0.12, y + row)], dim(GREY, 0.85), n)
                k.face('concrete', [w.P(a, 0.12, y + 1.05), w.P(b, 0.12, y + 1.05), w.P(b, -0.9, y + 1.05), w.P(a, -0.9, y + 1.05)], dim(GREY, 0.9), (0, 0, 1)); k.face('concrete', [w.P(a, 0.12, y), w.P(b, 0.12, y), w.P(b, -0.9, y), w.P(a, -0.9, y)], dim(GREY, 0.6), (0, 0, -1))
        else: w.wall('panels', GREY, w.ribbon(foot, rows, row, 1.5, 0.95, 0.6), depth=0.15, nx=max(1, round(w.L / 1.6)), frame=0x59534c, lo=0x8a9099, hi=0xc3c8ce)
    B.roof(0xa29c93); B.coping(0x8d857a, 0.35, 0.12); P = B.upper(3.0, top, top + 2.9)
    for w in P.sides(): w.wall('metal', 0xb3aca1, depth=0)
    P.roof(0x9a958d)


def brick27():
    """The office of 1989 in light brick: rows of six white windows, narrow slits up its stairs, a flat canopy."""
    B = Block(S, k, f, 249, 1250, 8144, simp=2.4, top=25.2); foot = 2.2; rows = 6; row = 3.75; brick = 0xc98a70
    for w in B.sides():
        if w.L < 2.5: w.face('brick', w.poly, w.tone(brick)); continue
        n = max(1, round(w.L / 9.4)); b = w.L / n; R = [(i * b + 0.9, (i + 1) * b - 1.9, foot + j * row + 1.0, foot + j * row + 2.65) for i in range(n) for j in range(rows) if b > 5]
        R += [((i + 1) * b - 0.75, (i + 1) * b - 0.3, foot + j * row + 0.6, foot + j * row + 3.0) for i in range(n) for j in range(1, rows) if b > 5]
        w.wall('brick', brick, R, depth=0.16, frame=0xf2f0ea, nx=1, lo=0x9ba6b2, hi=0xd6dce4, cell=1.05, sill=0xf0ede6)
        for r in R:
            for i in range(1, round((r[1] - r[0]) / 1.05)): s = r[0] + i * (r[1] - r[0]) / round((r[1] - r[0]) / 1.05); w.small(lambda: w.box('metal', s - 0.05, s + 0.05, -0.16, -0.06, r[2], r[3], 0xf2f0ea))
        if w.looks(36) and w.L > 30: awning(w, w.L - b * 0.35, w.L - 0.4, foot + 3.0, 1.8, 0xb9beb9, posts=2); w.box('stone', 0, w.L, 0, 0.08, w.g - 0.5, w.g + 0.5, 0xaaa198, 'b')
    B.roof(0x9d978f); B.coping(0xd6d1c8, 0.3, 0.12)


def factory():
    """The factory of 1937: dark red brick, wide windows of small white panes in deep frames, boxed eaves, a tin roof."""
    B = Block(S, k, f, 277, 1248, 8090, simp=1.2, top=29.6); foot = 6.6; rows = 6; row = 3.82; brick = 0xb0654f
    for w in B.sides():
        if w.L < 2.5: w.face('brick', w.poly, w.tone(brick)); continue
        n = max(1, round((w.L - 1.6) / 4.3)) if w.L > 20 else 3 if w.L > 14 else 1; m = (w.L - 1.6) / n; street = w.looks(36) and w.L > 10
        if street: n = 2; m = 4.4                                    # (its end on the shore road: two rows of windows between two dark piers)
        a = (w.L - n * m) / 2; R = [(a + (i + 0.5) * m - 1.5, a + (i + 0.5) * m + 1.5, foot + j * row + 0.75, foot + j * row + 3.35) for i in range(n) for j in range(rows)]
        low = [(a + (i + 0.5) * m - 1.5, a + (i + 0.5) * m + 1.5, w.yg(a + (i + 0.5) * m) + 0.25, foot - 0.7) for i in range(n) if foot - 0.7 - w.yg(a + (i + 0.5) * m) > 1.2]
        w.wall('brick', brick, R, Z=w.zone(foot - 0.3), depth=0.2, frame=0xf4f2ec, nx=5, ny=4, fw=0.09, lo=0xa3adb8, hi=0xdde2e8, cell=1.5, sill=0xcfc9c0)
        w.wall('brick', dim(brick, 0.96), low, Z=w.zone(-9, foot - 0.3), depth=0.25, frame=0x3b3f45, nx=3, kind='glass')
        if street:
            for s, q in ((0.9, 1.7), (w.L - 0.9, 1.7)): w.pier(s, q, 0.35, w.g - 0.5, 29.0, 0x8f4b3b, 'brick')
            w.box('metal', a + m + 0.5, a + m + 4.0, 0.02, 0.2, w.g + 3.55, w.g + 4.35, 0x2b2c30, ''); w.sign(a + m + 2.25, w.g + 3.75, 'BURTON', 0.42, WHITE, depth=0.05, o=0.2)
        if w.looks(-57) and w.L > 40:
            s = w.L - 6.0 if w.at(w.L)[0] > w.at(0)[0] else 6.0; w.box('metal', s - 3.1, s + 3.1, 0.02, 0.22, foot + 3.55, foot + 4.65, 0x3b57a0, ''); w.sign(s, foot + 3.8, 'ELIXIA', 0.62, WHITE, depth=0.05, o=0.22)
        w.line(foot - 0.55, 0.25, 0.08, 0xc9c1b5)
    B.skirt(8.0, 29.6, 32.6, 0x77736e, 'metal', 0.9); R = B.poly.buffer(-8.0, join_style=2)
    if not R.is_empty: B.roof(0x77736e, 32.6, 'metal', poly=max(getattr(R, 'geoms', [R]), key=lambda g: g.area))


jhl(); office25(); brick27(); factory()
things.shore(S, k, f)
finish(S, k, f)
