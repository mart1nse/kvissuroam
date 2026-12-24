"""Lautatarhankatu by the metro's viaduct (tools/hel/blender/blocks.py), after street photographs of 2024: Trooli, the orange brick office quarter between the
steel pipes on its piers, with its frames standing over the roof's edge, a tower and a canopy at each corner; and the old red brick factory over the street,
its white-barred windows five floors high under a red tin roof.

    /tmp/bv/bin/python tools/hel/blender/thunder_trooli.py
"""
import math

import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Fr, Kit, Point, Polygon, Site, awning, box, dim, finish, mixed, unary_union
from blocks import M

S = Site('thundertrooli', (1492.0, 7800.0), 3.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
ORANGE, PIPE, RED, TIN = 0xd98660, 0x565c60, 0x9d5746, 0xb4574a


def trooli():
    G = [Block(S, k, f, b, x, z, simp=0.0) for b, x, z in ((359, 1510, 7814), (357, 1563, 7865), (339, 1596, 7821))]; U = unary_union([g.poly.buffer(0.35, join_style=2) for g in G]).buffer(-0.35, join_style=2)
    P = Polygon(U.exterior, [h for h in U.interiors if Polygon(h).area > 60]).simplify(0.5); T0 = 22.7; belt = 11.3; B = Block(S, k, f, poly=P, top=T0); yard = [Polygon(h) for h in P.interiors]
    corners = [(1489.6, 7833.2), (1579.6, 7872.9), (1608.8, 7817.4), (1527.0, 7770.2)]; towers = [P.intersection(Point(*c).buffer(10.5, quad_segs=2)).buffer(0) for c in corners]
    for w in B.sides():
        if any(q.buffer(0.4).contains(Point(*w.mid)) for q in yard):
            if w.L > 6: w.wall('brick', ORANGE, w.ribbon(w.g + 0.6, 5, 3.6, 1.9, 0.9, 0.7), depth=0.14, nx=max(1, round(w.L / 1.2)), frame=0x6a7074)
            else: w.face('brick', w.poly, w.tone(ORANGE))
            continue
        if w.L < 12: w.face('brick', w.poly, w.tone(ORANGE)); continue
        n = max(1, round(w.L / 6.25)); b = w.L / n; R = [(i * b + 0.62, (i + 1) * b - 0.62, belt + 0.55 + j * 3.65 + 0.35, belt + 0.55 + j * 3.65 + 2.75) for i in range(n) for j in range(3)]
        gate = w.looks(28) and w.near(1586, 7861, 14)
        for i in range(n):
            g = min(w.yg(i * b), w.yg((i + 1) * b)) + 0.95
            if gate and i in (1, 2): w.box('concrete', i * b + 0.62, (i + 1) * b - 0.62, -5.0, -4.9, g - 1.4, belt - 3.2, 0x2f2e31, 'b'); R.append((i * b + 0.62, (i + 1) * b - 0.62, belt - 2.9, belt - 0.5)); w.box('metal', i * b + 0.3, (i + 1) * b - 0.3, 0, 1.5, belt - 3.3, belt - 3.1, PIPE, ''); continue
            h = (belt - 0.35 - g) / 2; R += [(i * b + 0.62, (i + 1) * b - 0.62, g, g + h - 0.12), (i * b + 0.62, (i + 1) * b - 0.62, g + h + 0.12, belt - 0.35)]
        w.wall('brick', ORANGE, R, depth=0.2, nx=5, frame=0x666c70, lo=0x9aa3aa, hi=0xd6dbdc, cell=1.7)
        for r in R:
            if r[2] > belt: k.face('metal', [w.P(r[0], -0.17, r[2]), w.P(r[1], -0.17, r[2]), w.P(r[1], -0.17, r[2] + 0.62), w.P(r[0], -0.17, r[2] + 0.62)], 0xaeb3ae, w.N)
        w.box('stone', 0, w.L, 0, 0.07, w.g - 0.8, max(w.gs) + 0.75, 0x55565b, 'b'); w.box('metal', 0, w.L, 0.0, 0.32, belt, belt + 0.3, PIPE, '')
        for i in range(n + 1):
            s = min(w.L - 0.3, max(0.3, i * b)); k.bar('metal', w.P(s, 0.2, w.yg(s)), w.P(s, 0.2, T0 + 2.0), 0.17, 0.17, PIPE, skip='az'); k.bar('metal', w.P(s, 0.2, T0 + 2.0), w.P(s, -2.6, T0 + 2.0), 0.14, 0.14, PIPE); k.bar('metal', w.P(s, -2.6, T0 + 2.0), w.P(s, -2.6, T0), 0.12, 0.12, PIPE, skip='az')
    B.roof(0x96908a); B.coping(0x6d7174, 0.3, 0.15)
    U2 = B.upper(4.5, T0, T0 + 3.3, poly=P.buffer(-4.0, join_style=2).difference(unary_union([q.buffer(3.5, join_style=2) for q in yard])))
    for w in U2.sides(): w.wall('metal', 0x7b7f80, w.ribbon(T0, 1, 3, 1.4, 1.0, 0.8), depth=0.08, nx=max(1, round(w.L / 1.6)), frame=0x9a9e9e)
    U2.roof(0x918c86)
    # the four corners: a brick tower with slots, a strip of glass from the door to the roof, and a canopy with the quarter's name standing on it
    for q, c in zip(towers, corners):
        q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area).simplify(0.3); W = Block(S, k, f, poly=q, top=27.6); mid = P.centroid; front = []
        for w in W.sides():
            if P.buffer(-0.5).contains(Point(w.mid[0] + w.n[0], w.mid[1] + w.n[1])): w.face('brick', w.zone(T0 - 0.2), dim(ORANGE, 0.96)); continue
            front.append(w); w.face('brick', w.poly, w.tone(dim(ORANGE, 0.99)), 0.03)
            if w.L > 3.4 and w.n[0] * (c[0] - 1549) + w.n[1] * (c[1] - 7822) > 0:
                south = w.n[1] > 0.4
                if not south:
                    for j in range(5): w.pane(0.5, min(w.L - 0.5, 4.2), 8.0 + j * 3.65, 8.9 + j * 3.65, 0.05, j, 0x5a6064, 3, lo=0x8d979f, hi=0xc8cfd2, cell=1.8)
                else: w.pane(w.L / 2 - 1.9, w.L / 2 + 1.9, w.g + 0.2, 26.4, 0.06, 3, 0x5a6064, 3, 14, lo=0x7f8a92, hi=0xc3ccd0, cell=2.2)
        d = (c[0] - 1549, c[1] - 7822); l = math.hypot(*d); d = (d[0] / l, d[1] / l); W.roof(0x96908a); W.coping(0x6d7174, 0.4, 0.15)
        a = math.atan2(d[1], d[0]); a = math.radians(118) if d[1] > 0 else math.radians(-62); e, t = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a)); g = M.ground(c[0] + e[0] * 3, c[1] + e[1] * 3); y = g + 6.3
        Q = lambda s, o, y: (*S.uv((c[0] + t[0] * s + e[0] * o, c[1] + t[1] * s + e[1] * o)), y); N = lambda s, o: (t[0] * s + e[0] * o, t[1] * s + e[1] * o, 0); s0, s1 = (-7.5, 2.0) if (d[0] * t[0] + d[1] * t[1]) > 0 else (-2.0, 7.5)
        for pts, nn, h in (([Q(s0, 3.6, y), Q(s1, 3.6, y), Q(s1, 3.6, y + 0.45), Q(s0, 3.6, y + 0.45)], N(0, 1), PIPE), ([Q(s0, -1, y), Q(s0, 3.6, y), Q(s0, 3.6, y + 0.45), Q(s0, -1, y + 0.45)], N(-1, 0), PIPE), ([Q(s1, -1, y), Q(s1, 3.6, y), Q(s1, 3.6, y + 0.45), Q(s1, -1, y + 0.45)], N(1, 0), PIPE), ([Q(s0, -1, y + 0.45), Q(s1, -1, y + 0.45), Q(s1, 3.6, y + 0.45), Q(s0, 3.6, y + 0.45)], (0, 0, 1), 0x7a7f82), ([Q(s0, -1, y), Q(s1, -1, y), Q(s1, 3.6, y), Q(s0, 3.6, y)], (0, 0, -1), 0x6f6a66)): k.face('metal', pts, h, nn)
        for s in (s0 + 0.5, s1 - 0.5): k.bar('metal', Q(s, 3.2, g - 0.3), Q(s, 3.2, y), 0.18, 0.18, PIPE, skip='az')
        L_ = Block(S, k, f, poly=Polygon([Q2 for Q2 in [(c[0] + t[0] * s + e[0] * o, c[1] + t[1] * s + e[1] * o) for s, o in ((s0, -1), (s1, -1), (s1, 3.4), (s0, 3.4))]]), y0=y, top=y + 1.8)
        w = max(L_.sides(), key=lambda w: w.n[0] * e[0] + w.n[1] * e[1]); w.sign(w.L / 2, y + 0.5, 'TROOLI', 1.25, WHITE, depth=0.16, o=0.0)


def factory():
    """The red brick factory at Junatie's corner."""
    B = Block(S, k, f, 342, 1478, 7779, simp=0.8, top=24.6); rows, row = 5, 4.08; y0 = B.top - 0.9 - rows * row
    for w in B.sides():
        if w.L < 3: w.face('brick', w.poly, w.tone(RED)); continue
        street = (w.looks(107) or w.looks(28) or w.looks(-61)) and w.L > 40; n = max(1, round(w.L / 4.15)); b = w.L / n; ww = min(2.75, b - 1.1)
        R = [((i + 0.5) * b - ww / 2, (i + 0.5) * b + ww / 2, y0 + j * row + 1.0, y0 + j * row + (3.35 if j else 3.6)) for i in range(n) for j in range(rows) if y0 + j * row + 1.0 > w.yg((i + 0.5) * b) + 0.5]
        w.wall('brick', RED, R, depth=0.28, nx=4 if street else 2, ny=4 if street else 2, frame=0xf1eee6, fw=0.08, sill=0xb9b0a2 if street else None, lo=0xb3bbc2, hi=0xe6e8e8, cell=1.5)
        if not street: continue
        for i in range(n + 1): s = min(w.L - 0.35, max(0.35, i * b)); w.box('brick', s - 0.35, s + 0.35, 0, 0.16, y0 + 2 * row + 0.5, B.top - 0.9, dim(RED, 0.97), 'b'); w.box('brick', s - 0.42, s + 0.42, 0, 0.2, w.yg(s) - 0.6, y0 + 2 * row - 0.1, dim(RED, 0.95), 'b')
        w.line(y0 + 2 * row - 0.1, 0.55, 0.3, dim(RED, 0.86), 'brick'); w.line(B.top - 0.75, 0.75, 0.34, dim(RED, 0.84), 'brick'); w.box('granite', 0, w.L, 0, 0.24, w.g - 0.8, w.g + 0.8, 0x9c918b, 'b')
        for s in (b * 2, w.L * 0.5, w.L - b * 3): w.box('metal', s - 0.09, s + 0.09, 0.2, 0.38, w.yg(s), B.top - 0.7, 0xb3392f)
        if w.looks(107):                                             # (the tenants' letters between the third and the fourth floor)
            for s, t, h, c in ((w.L - 4.5, 'BIOPHARMA', 0.42, WHITE), (w.L - 9.6, 'LAW.FI', 0.95, WHITE), (w.L - 14.6, 'PAPER PLANES', 0.5, WHITE), (w.L - 20.0, 'PILKKOSET', 0.75, 0xf0e2a4), (w.L - 26.5, 'WORLD VISION', 0.62, WHITE)): w.sign(s if w.at(w.L)[0] > w.at(0)[0] else w.L - s, y0 + 3 * row + 0.22, t, h, c, depth=0.1, o=0.2)
        elif w.looks(28): s = 26 if w.at(0)[1] > w.at(w.L)[1] else w.L - 26; w.sign(s, y0 + 4 * row + 0.2, 'CASTELLUM', 0.75, WHITE, depth=0.1, o=0.2)
    B.skirt(3.2, B.top, B.top + 1.5, TIN, 'metal', 0.5); U = B.upper(3.0, B.top + 0.9, B.top + 4.1)
    for w in U.sides():
        w.wall('metal', TIN, w.grid(B.top + 0.9, 1, 3, 2.4, 1.9, 1.35, 1.25, 0.4), depth=0.1, nx=2, frame=0xf1eee6, lo=0xb3bbc2, hi=0xe6e8e8); w.line(U.top - 0.3, 0.3, 0.3, dim(TIN, 0.9), 'metal')
    U.roof(TIN, None, 'metal'); w = max((w for w in B.sides() if w.looks(107)), key=lambda w: w.L); s = w.L - 9.5 if w.at(w.L)[0] > w.at(0)[0] else 9.5
    for i in range(8): e = s - 6.0 + i * 12.0 / 7; k.bar('metal', w.P(e, -0.6, B.top + 0.2), w.P(e, -0.6, B.top + 2.3), 0.07, 0.07, 0x8b4a42, skip='az')
    for y in (B.top + 1.1, B.top + 2.1): k.bar('metal', w.P(s - 6, -0.6, y), w.P(s + 6, -0.6, y), 0.07, 0.07, 0x8b4a42)
    w.sign(s, B.top + 1.05, 'LINDSTRÖM TALO', 1.35, WHITE, depth=0.12, o=-0.55); C.rail(f, S, list(U.poly.buffer(-0.3).exterior.coords), U.top, 0.9, 0x9a5a50, 3)


def cone():
    """The bank of field stones under Junatie's end, and the stair with the white railing down it (his pictures 11 and 17). The bank's shape is tools/hel/thunder/foot.py's."""
    things.rubble(k, f, S, [(1413.6, 7873.4), (1415.6, 7866.4), (1428.6, 7869.6), (1432.4, 7866.8), (1433.6, 7862.6), (1435.4, 7858.4), (1437.4, 7855.4), (1441.6, 7857.2), (1443.4, 7861.5), (1443.6, 7867), (1441.4, 7871.8), (1437.4, 7876), (1432, 7878.4), (1413, 7879)], 1.0, 260, 0xc4beb1)
    F = Fr(S, (1432.7 - 0.396 * 6.9, 7862.7 + 0.918 * 6.9), (0.918, 0.396), (-0.396, 0.918))
    for a, b in (((-3.0, 11.2), (-1.5, 11.2)), ((-1.5, 11.2), (4.2, 7.75)), ((4.2, 7.75), (5.7, 7.75)), ((5.7, 7.75), (11.2, M.ground(*F.xz(11.2, 0)) + 0.02))): things.flight(k, f, F, a, b, 1.9)
    c = [(4.2, -0.95), (5.7, -0.95), (5.7, 0.95), (4.2, 0.95)]
    for (a, b), (d, e), w in zip(c, c[1:] + c[:1], ((0, -1), (1, 0), (0, 1), (-1, 0))): k.face('concrete', [F.P(a, b, 5.4), F.P(d, e, 5.4), F.P(d, e, 7.75), F.P(a, b, 7.75)], 0xa9a398, F.way(*w))


trooli(); factory(); cone()
things.trooli(S, k, f)
finish(S, k, f)
