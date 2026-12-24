"""Hanasaari, the power plant the lap turns round (tools/hel/blender/blocks.py), after street photographs of 2023 to 2026 and the air photo of 2026: red brick
between dark steel seams, its two boiler houses with their towers, both concrete chimneys, the grey clad hall and the brick hall the old street runs between,
the switchyard, a pylon, the oil tanks; and on the lawn at the street's end a frame of steel with a racing car's parts in it, like a model kit's (the game's own).

    /tmp/bv/bin/python tools/hel/blender/thunder_hanasaari.py
"""
import math
import random

import thunder_things as things
from blocks import C, DARK, STEEL, WHITE, Block, Fr, Kit, M, Point, Polygon, Site, box, dim, finish, flag, mixed, pylon, stack, unary_union

S = Site('thunderhana', (1430.0, 8349.0), 3.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
BRICK, SEAM, DARKER = 0xa95644, 0x4b3936, 0x5e4a46


def clad(w, y0, y1, step=5.6, col=BRICK, level=(), part='brick', seam=SEAM):
    """Brick panels between upright steel seams, a dark band under the roof."""
    if y1 - y0 < 0.5: return
    w.face(part, w.zone(y0, y1), w.tone(col)); n = max(1, round(w.L / step)); b = w.L / n
    for i in range(n + 1): s = min(w.L - 0.16, max(0.16, i * b)); w.box('metal', s - 0.16, s + 0.16, 0, 0.12, y0, y1, seam, 'b')
    for y in (y1 - 1.0, *level): w.box('metal', 0, w.L, 0, 0.1, y, y + (1.0 if y == y1 - 1.0 else 0.5), seam, '')


def plant():
    O = Block(S, k, f, 267, 1435, 8383, r=130, simp=1.0); U = O.poly; T = [(Polygon([(1407.5, 8340.7), (1427.3, 8319.8), (1438.4, 8329.6), (1418.0, 8350.4)]), 33.5, 'office'),
        (Polygon([(1475, 8357), (1494, 8338.5), (1521, 8365.5), (1502, 8386)]), 46.0, 'boiler'), (Polygon([(1433, 8402), (1451, 8383), (1481, 8411), (1462.5, 8431)]), 46.0, 'boiler'),
        (Polygon([(1471.5, 8338.5), (1477.5, 8332.3), (1483.5, 8338.2), (1477.5, 8344.5)]), 55.0, 'tower'), (Polygon([(1431.5, 8384.5), (1437.5, 8378.3), (1443.5, 8384.2), (1437.5, 8390.5)]), 55.0, 'tower'),
        (Polygon([(1387.3, 8381.2), (1467.0, 8298.2), (1488.0, 8318.2), (1407.6, 8401.0)]), 28.0, 'hall')]; done = []; parts_ = []
    for q, h, what in T:
        p = q.difference(unary_union(done)) if done else q; done.append(q.buffer(0.02))
        for g in getattr(p, 'geoms', [p]):
            if g.area > 8: parts_.append((g, h, what))
    rest = U.difference(unary_union(done)); parts_ += [(g.simplify(0.8), 19.5, 'low') for g in getattr(rest, 'geoms', [rest]) if g.area > 25]
    for g, h, what in parts_:
        B = Block(S, k, f, poly=g, y0=1.8, top=h)
        for w in B.sides():
            if w.L < 1.0: continue
            by = [hh for q, hh, _ in parts_ if q is not g and q.buffer(0.3).contains(Point(w.mid[0] + w.n[0] * 0.6, w.mid[1] + w.n[1] * 0.6))]; y0 = max([1.8, *[min(q, h) for q in by]])
            if h - y0 < 0.6: continue
            if what == 'office':
                clad(w, y0, h, 5.2)
                for j in range(8):
                    y = 5.2 + j * 3.45
                    if y > y0 and w.L > 6: n = max(1, round(w.L / 5.2)); b = w.L / n; [w.pane(i * b + 0.5, (i + 1) * b - 0.5, y, y + 1.35, 0.03, i + j, 0x3b3a3d, 4, lo=0x59616c, hi=0x9aa5b2, cell=1.6) for i in range(n)]
            elif what == 'boiler':
                m = max(y0, 34.0 if not w.looks(-46) else 40.0); clad(w, y0, m, 4.6) if m > y0 + 1 else None; w.face('metal', w.zone(m), w.tone(DARKER))
                for i in range(round(w.L / 1.2)): w.small(lambda: w.box('metal', i * 1.2 + 0.5, i * 1.2 + 0.62, 0, 0.1, m, h, SEAM, 'b'))
                if w.looks(-46): w.sign(w.L / 2, 35.2, 'HELEN', 2.4, WHITE, depth=0.15, o=0.12); w.pane(w.L * 0.2, w.L * 0.2 + 1.8, y0 + 1, 31, 0.04, 2, 0x3b3a3d, 2, 8, lo=0x3f454d, hi=0x6d7782, cell=1.8)
            elif what == 'tower':
                clad(w, y0, h, 6.4, level=(y0 + (h - y0) * 0.55,))
            elif what == 'hall': clad(w, y0, h, 5.4, level=(8.0, 13.5) if y0 < 3 else ()); w.looks(-46) and w.L > 12 and [w.box('metal', a, a + 3.4, 0, 0.14, w.g - 0.4, w.g + 4.6, 0x6a5a55, 'b') for a in (4, 12)]
            else: clad(w, y0, h, 6.0)
        B.roof(0x5f5d61 if what != 'low' else 0x7a6a64); B.coping(SEAM, 0.5, 0.12)
    # the coal bridge on its brick leg at the north-east corner
    F = Fr(S, (1522, 8371), (0.7, 0.714), (0.714, -0.7)); P = F.P
    for s0, s1, t0, t1, y0, y1, c, part in ((-2, 14, -3.0, 3.0, 24.0, 29.5, DARKER, 'metal'), (12, 17, -3.2, 3.2, 2.0, 31.0, BRICK, 'brick')):
        for (a, b), (c_, d), N in (((s0, t0), (s1, t0), F.way(0, -1)), ((s1, t0), (s1, t1), F.way(1, 0)), ((s1, t1), (s0, t1), F.way(0, 1)), ((s0, t1), (s0, t0), F.way(-1, 0))): k.face(part, [P(a, b, y0), P(c_, d, y0), P(c_, d, y1), P(a, b, y1)], c, N)
        k.face('metal', [P(s0, t0, y1), P(s1, t0, y1), P(s1, t1, y1), P(s0, t1, y1)], 0x5f5d61, (0, 0, 1)); k.face('metal', [P(s0, t0, y0), P(s1, t0, y0), P(s1, t1, y0), P(s0, t1, y0)], 0x4a3f3c, (0, 0, -1))
    con = lambda u, v, y: mixed(0xbdb3a6, 0xa89f95, 0.5 + 0.5 * math.sin(y * 0.6))
    for x, z, p in ((1498.0, 8404.0, [(5.7, 1.0), (4.9, 45.0), (4.2, 100.0), (3.6, 148.0)]), (1435.5, 8288.5, [(4.0, 1.0), (3.5, 45.0), (3.0, 92.0)])):
        u, v = S.uv((x, z)); stack(k, u, v, p, con, 'concrete', 22, bands=[(p[-1][1] - 3, 0x8a837b), (p[-1][1] - 7, 0x8a837b)], top=0x4a4644); S.post(x, z, p[0][0], 20)
        f.bar('metal', (u - p[0][0] - 0.2, v, 3), (u - p[-1][0] - 0.2, v, p[-1][1]), 0.5, 0.06, 0x8f8a84)
        for i in range(6): a = i * math.pi / 3; k.bar('metal', (u + p[-1][0] * math.cos(a), v + p[-1][0] * math.sin(a), p[-1][1]), (u + p[-1][0] * math.cos(a), v + p[-1][0] * math.sin(a), p[-1][1] + 1.6), 0.09, 0.09, 0x8a837b, skip='az')


def greyhall():
    """The boiler hall of grey sheet: a band of glass under its roof towards the street, a stair in an open frame at its corner."""
    B = Block(S, k, f, 258, 1410, 8285, simp=0.6, top=17.2); col = 0xa6b1ba
    for w in B.sides():
        w.face('metal', w.poly, w.tone(col))
        if w.L > 10:
            for i in range(int((17 - w.g) / 0.62)): y = w.g + 0.6 + i * 0.62; f.face('metal', [w.P(0, 0.012, y), w.P(w.L, 0.012, y), w.P(w.L, 0.012, y + 0.07), w.P(0, 0.012, y + 0.07)], dim(col, 0.8), w.N)
        if w.looks(-137) and w.L > 40:                               # (over the street)
            w.box('metal', 0.0, w.L, 0, 0.6, 8.6, 9.3, dim(col, 0.9), ''); n = round(w.L / 1.65); b = w.L / n
            for i in range(0, n, 3): w.pane(i * b, min(w.L, (i + 3) * b), 9.3, 16.6, 0.5, i, 0xd5dbde, 3, 4, lo=0x8c9aa6, hi=0xc3d0d8, cell=1.65)
            w.box('metal', 0, w.L, 0, 0.62, 16.6, 17.4, dim(col, 0.92), '')
            for i in range(round(w.L / 2.2)): s = 1 + i * 2.2; f.bar('metal', w.P(s, 0.6, 17.2), w.P(s, 1.7, 18.4), 0.09, 0.09, 0xb9c0c4); 
            for e in (0.9, 1.25, 1.6): f.bar('metal', w.P(0, e, 17.3 + e * 0.72), w.P(w.L, e, 17.3 + e * 0.72), 0.1, 0.05, 0xb9c0c4)
            w.box('brick', w.L * 0.02, w.L * 0.98, 0, 0.12, w.g - 0.4, w.g + 1.0, 0xb06a55, 'b')
        elif w.looks(-46) and w.L > 12: w.box('metal', 3.4, 5.8, 0.0, 0.08, 9.4, 13.6, 0x54565b, ''); w.slats(3.4, 5.8, 9.4, 13.6, 0.1, 12, 0x77797e); w.box('brick', 0, w.L, 0, 0.1, w.g - 0.4, w.g + 1.0, 0xb06a55, 'b')
    B.roof(0x77757a); B.coping(dim(col, 0.8), 0.4, 0.15)
    F = Fr(S, (1433.4, 8259.8), (0.7, 0.714), (0.714, -0.7)); g = 2.6                                                     # (the stair)
    for s, t in ((0, 0), (5.4, 0), (5.4, 3.0), (0, 3.0)): k.bar('metal', F.P(s, t, g - 0.3), F.P(s, t, 19.0), 0.3, 0.3, 0x8c979f, skip='a')
    for i in range(6):
        y = g + i * 3.1; a, b = (0.5, 4.9) if i % 2 else (4.9, 0.5); t = 0.8 if i % 2 else 2.2
        if y < 17: k.bar('metal', F.P(a, t, y), F.P(b, t, y + 3.1), 1.2, 0.2, 0x9aa5ad); k.face('metal', [F.P(0, 0, y), F.P(5.4, 0, y), F.P(5.4, 0, y + 0.25), F.P(0, 0, y + 0.25)], 0x8c979f, F.way(0, -1)); f.bar('metal', F.P(a, t, y + 1.1), F.P(b, t, y + 4.2), 0.06, 0.06, 0xc2c9cd)
    k.face('metal', [F.P(0, 0, 19.0), F.P(5.4, 0, 19.0), F.P(5.4, 3, 19.0), F.P(0, 3, 19.0)], 0x8c979f, (0, 0, 1)); k.face('metal', [F.P(0, 3, g - 0.3), F.P(5.4, 3, g - 0.3), F.P(5.4, 3, 19.0), F.P(0, 3, 19.0)], 0x9aa5ad, F.way(0, -1))


def brickhall():
    B = Block(S, k, f, 275, 1345, 8242, simp=0.8); col = 0xae5e4d
    for w in B.sides():
        clad(w, w.y0, B.top, 6.1, col, seam=0x57433f)
        if w.L > 60:                                                 # (towards the street: a low strip of glass at one end, two louvres high up)
            q = (lambda s: s) if w.at(0)[1] < w.at(w.L)[1] else (lambda s: w.L - s)
            for a, b in ((6.5, 12.0), (12.6, 18.1), (18.7, 24.2)): s0, s1 = sorted((q(a), q(b))); w.pane(s0, s1, 4.9, 6.2, 0.04, 1, 0x4b4a4c, 4, lo=0x59616c, hi=0xa9b4bc)
            for a in (55.5, 61.6): s0, s1 = sorted((q(a), q(a + 4.6))); w.box('metal', s0, s1, 0, 0.06, 10.9, 12.8, 0x6d4a42, ''); w.slats(s0, s1, 10.9, 12.8, 0.08, 7, 0x8d6358)
            for a in (30, 42): s0, s1 = sorted((q(a), q(a + 3.6))); w.box('metal', s0, s1, 0, 0.1, w.g - 0.4, w.g + 4.2, 0x5b4844, 'b')
    B.roof(0x807b78); B.coping(0x4f4442, 0.5, 0.16)
    F = Fr(S, (1303.4, 8257.0), (0.69, -0.724), (0.724, 0.69))         # (its roof lies under solar cells, in long rows)
    for i in range(9):
        for j in range(5): a, t = 3 + j * 16.6, 3.2 + i * 4.2; k.face('panes', [F.P(a, t, B.top + 0.2), F.P(a + 15.2, t, B.top + 0.2), F.P(a + 15.2, t + 3.2, B.top + 0.8), F.P(a, t + 3.2, B.top + 0.8)], 0x55637a, F.way(0, -0.2, 1), uv=[(0.1, 0.2), (0.9, 0.2), (0.9, 0.8), (0.1, 0.8)])
    # the low dark steel hall and the switchyard beside it
    for base, x, z, top in ((242, 1388, 8249, 7.4), (263, 1400, 8209, None)):
        if top is None: S.house(base, x, z, hide=True); continue
        Q = Block(S, k, f, base, x, z, simp=0.6, top=top)
        for w in Q.sides():
            # (steel boards gone brown, a shade apart sheet by sheet; ribs; a gate and vents where it is long; creepers climbing it in clumps)
            w.face('paint', w.poly, w.tone(0x8c6d5e)); n = max(1, round(w.L / 0.9)); b = w.L / n; m = max(1, round(w.L / 5.4)); q = w.L / m
            for i in range(m): k.face('paint', [w.P(i * q + 0.06, 0.02, w.g + 0.5), w.P((i + 1) * q - 0.06, 0.02, w.g + 0.5), w.P((i + 1) * q - 0.06, 0.02, top - 0.5), w.P(i * q + 0.06, 0.02, top - 0.5)], dim(0x937363, (0.92, 1.06, 0.98, 1.1)[(i * 3 + round(w.L)) % 4]), w.N)
            for i in range(n): w.small(lambda: w.box('paint', (i + 0.36) * b, (i + 0.6) * b, 0.02, 0.09, w.g + 0.1, top - 0.1, 0xa58472, ''))
            w.box('concrete', 0, w.L, 0, 0.1, w.g - 0.6, w.g + 0.5, 0xa9a29b, 'b'); w.box('metal', 0, w.L, 0, 0.12, top - 0.5, top - 0.32, 0xb79a88, '')
            if w.L > 18:
                for s, l in ((w.L * 0.3, 4.4), (w.L * 0.72, 3.6)): w.box('paint', s - l / 2, s + l / 2, 0.02, 0.13, w.g + 0.05, w.g + 4.2, 0x6f7f86, ''); [f.face('paint', [w.P(s - l / 2 + 0.1, 0.14, w.g + 0.5 + j * 0.6), w.P(s + l / 2 - 0.1, 0.14, w.g + 0.5 + j * 0.6), w.P(s + l / 2 - 0.1, 0.14, w.g + 0.55 + j * 0.6), w.P(s - l / 2 + 0.1, 0.14, w.g + 0.55 + j * 0.6)], 0x56646b, w.N) for j in range(6)]
                for s in (w.L * 0.12, w.L * 0.5, w.L * 0.9): w.box('paint', s - 0.7, s + 0.7, 0.02, 0.16, top - 2.4, top - 1.2, 0x9c8375, ''); [f.face('paint', [w.P(s - 0.62, 0.17, top - 2.3 + j * 0.2), w.P(s + 0.62, 0.17, top - 2.3 + j * 0.2), w.P(s + 0.62, 0.17, top - 2.2 + j * 0.2), w.P(s - 0.62, 0.17, top - 2.2 + j * 0.2)], 0x5f4c44, w.N) for j in range(5)]
        Q.roof(0x77706c); Q.coping(0x43352f, 0.3, 0.08)
    for i in range(4):                                               # (steel portals over the yard)
        F = Fr(S, (1364.5 + i * 6.0, 8197.5 + i * 5.0), (0.69, -0.724), (0.724, 0.69)); g = 2.8
        for s in (0, 9): k.bar('metal', F.P(s, 0, g - 0.3), F.P(s, 0, g + 12.5), 0.35, 0.35, 0x5a4a44, skip='az')
        k.bar('metal', F.P(-1.2, 0, g + 12.2), F.P(10.2, 0, g + 12.2), 0.4, 0.45, 0x5a4a44)
        for s in (1.5, 4.5, 7.5): u, v, _ = F.P(s, 0, 0); f.lathe('metal', u, v, [(0.05, g + 12.0), (0.17, g + 11.7), (0.1, g + 11.2), (0.17, g + 10.7), (0.1, g + 10.2), (0.16, g + 9.9), (0.0, g + 9.7)], 0x4d9a90, 7)
    pylon(S, k, f, 1400.0, 8209.0, 46.0, 44, 0x5f5049); S.post(1400.0, 8209.0, 3.6, 8)


def tanks():
    for x, z, r, h in ((1327.0, 8476.0, 13.0, 11.0), (1353.6, 8499.6, 12.2, 11.0), (1369.5, 8314.5, 9.6, 9.0), (1346.5, 8335.5, 9.6, 9.0)):
        u, v = S.uv((x, z)); g = M.ground(x, z); n = 30; k.lathe('metal', u, v, [(r, g - 0.6), (r, g + h)], 0xc9c4bb, n, cap=False); k.lathe('metal', u, v, [(r + 0.25, g + h - 0.15), (r + 0.25, g + h + 0.1), (0.4, g + h + 2.0), (0.4, g + h + 2.5), (0.0, g + h + 2.6)], 0xb0685a, n); S.post(x, z, r, g + h)
        C.rail(f, S, [(x + r * math.cos(2 * math.pi * i / 24), z + r * math.sin(2 * math.pi * i / 24)) for i in range(24)], g + h + 0.1, 1.0, 0xb9b4ab, 3)
        for i in range(10): a = 2 * math.pi * i / 10; k.bar('metal', (u + r * math.cos(a), v + r * math.sin(a), g + h + 0.14), (u + 0.6 * math.cos(a), v + 0.6 * math.sin(a), g + h + 2.0), 0.14, 0.06, 0xc58575)


def kitframe(x, z, deg):
    """A steel frame on red granite with the parts of a touring car hung in it as in a model kit, still on their runners."""
    a = math.radians(deg); F = Fr(S, (x, z), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))); g = M.ground(x, z); P = F.P; col, w, h = 0x7a675c, 3.3, 5.6; y = g + 1.25
    for s0, s1, t0, t1, y0, y1 in ((-3.7, 3.7, -1.0, 1.0, g - 0.5, y),):
        for (p, q), (r, s), N in (((s0, t0), (s1, t0), F.way(0, -1)), ((s1, t0), (s1, t1), F.way(1, 0)), ((s1, t1), (s0, t1), F.way(0, 1)), ((s0, t1), (s0, t0), F.way(-1, 0))): k.face('granite', [P(p, q, y0), P(r, s, y0), P(r, s, y1), P(p, q, y1)], 0xa06a5e, N)
        k.face('granite', [P(s0, t0, y1), P(s1, t0, y1), P(s1, t1, y1), P(s0, t1, y1)], 0xb27a6c, (0, 0, 1))
    B = lambda p, q, t=0.22: k.bar('metal', P(p[0], 0, y + p[1]), P(q[0], 0, y + q[1]), t, t, col)
    for p, q in (((-w, 0), (-w, h)), ((w, 0), (w, h)), ((-w, h), (w, h)), ((-w, 0.15), (w, 0.15))): B(p, q, 0.3)
    for p, q in (((-w, 3.5), (w, 3.5)), ((-0.9, 0.2), (-0.9, 3.5)), ((1.2, 3.5), (1.2, h)), ((-w, 1.8), (-0.9, 1.8))): B(p, q, 0.12)
    ring = lambda s, yy, r, t, h_=col: k.tube('metal', [P(s + r * math.cos(2 * math.pi * i / 14), 0, y + yy + r * math.sin(2 * math.pi * i / 14)) for i in range(15)], t, h_, 6); disc = lambda s, yy, r, c, o: k.face('metal', [P(s + r * math.cos(2 * math.pi * i / 14), o, y + yy + r * math.sin(2 * math.pi * i / 14)) for i in range(14)], c, F.way(0, 1 if o > 0 else -1))
    for s, yy in ((-2.6, 0.95), (-1.5, 0.95), (-2.6, 2.65), (-1.5, 2.65)):                        # (four wheels)
        ring(s, yy, 0.42, 0.13); [disc(s, yy, 0.3, dim(col, 1.15), o) for o in (0.05, -0.05)]; [B((s, yy), (s + 0.4 * math.cos(q * 1.2566), yy + 0.4 * math.sin(q * 1.2566)), 0.07) for q in range(5)]
    car = [(-0.5, 0.75), (0.1, 0.62), (2.7, 0.62), (2.95, 0.95), (2.85, 1.4), (2.1, 1.55), (1.7, 2.15), (0.7, 2.2), (0.1, 1.6), (-0.45, 1.45)]        # (the body's side, cut out of plate)
    for o in (0.06, -0.06):
        for i in range(1, len(car) - 1): k.face('metal', [P(car[0][0], o, y + car[0][1]), P(car[i][0], o, y + car[i][1]), P(car[i + 1][0], o, y + car[i + 1][1])], dim(col, 1.12), F.way(0, 1 if o > 0 else -1))
    for i in range(len(car)): p, q = car[i], car[(i + 1) % len(car)]; k.face('metal', [P(p[0], -0.06, y + p[1]), P(q[0], -0.06, y + q[1]), P(q[0], 0.06, y + q[1]), P(p[0], 0.06, y + p[1])], col, F.way(q[1] - p[1], 0, p[0] - q[0]))
    B((1.2, 2.2), (1.2, 3.5), 0.1); B((-0.9, 1.1), (-0.5, 1.1), 0.1); B((2.95, 1.1), (w, 1.1), 0.1)
    ring(-2.2, 4.55, 0.55, 0.07); [B((-2.2, 4.55), (-2.2 + 0.55 * math.cos(q), 4.55 + 0.55 * math.sin(q)), 0.09) for q in (0.5, 2.64, 4.71)]; B((-2.2, 5.1), (-2.2, h), 0.1)          # (its steering wheel, a spanner, a helmet, two pistons)
    B((-1.1, 3.95), (0.1, 5.15), 0.16); ring(-1.2, 3.85, 0.17, 0.07); ring(0.2, 5.25, 0.17, 0.07); B((0.2, 5.4), (0.2, h), 0.08); u, v, _ = P(1.95, 0, 0); k.lathe('metal', u, v, [(0.3, y + 4.2), (0.5, y + 4.4), (0.55, y + 4.75), (0.42, y + 5.05), (0.0, y + 5.2)], dim(col, 1.1), 10); B((1.95, 5.2), (1.95, h), 0.08)
    for s in (0.75, 2.85): u, v, _ = P(s, 0, 0); k.lathe('metal', u, v, [(0.0, y + 4.55), (0.2, y + 4.55), (0.2, y + 5.0), (0.0, y + 5.02)], col, 9); B((s, 3.9), (s, 4.6), 0.08); B((s, 5.0), (s, h), 0.08)
    S.wall(F.xz(-3.7, 0), F.xz(3.7, 0), top=y + 2, half=1.0, both=True)


def switchhouse():
    """The switch house along the new street, nearly black: ribbed steel in wide fields and two towers of the same on its roof, each with a fin of concrete.
    A place of its own, as a model's corners reach 163 m from its middle."""
    S = Site('thunderswitch', (1380.0, 8202.0), 2.0); k, f = Kit(S.y0), Kit(S.y0, seed=5)
    H = Block(S, k, f, 266, 1377, 8201, r=40, simp=0.6, top=7.4); DEEP = 0x64574f
    def boards(w, lo, hi):
        w.face('paint', w.poly, w.tone(DEEP)); m = max(1, round(w.L / 5.2)); q = w.L / m; n = max(1, round(w.L / 0.42))
        for i in range(m): w.box('paint', i * q - 0.04, i * q + 0.1, 0.0, 0.08, lo, hi, 0x3d3430, '')
        for i in range(n): w.small(lambda: f.face('paint', [w.P((i + 0.3) * w.L / n, 0.03, lo + 0.3), w.P((i + 0.62) * w.L / n, 0.03, lo + 0.3), w.P((i + 0.62) * w.L / n, 0.03, hi - 0.3), w.P((i + 0.3) * w.L / n, 0.03, hi - 0.3)], dim(DEEP, 1.14), w.N))
    for w in H.sides(): boards(w, w.g, H.top); w.box('concrete', 0, w.L, 0, 0.08, w.g - 0.6, w.g + 0.35, 0x8f8a84, 'b')
    H.roof(0x6f6a67); H.coping(0x3d3430, 0.3, 0.1)
    for x, z in ((1379.0, 8198.8), (1390.9, 8209.4)):
        F = Fr(S, (x, z), (0.74, 0.67), (0.67, -0.74)); a, b = 3.6, 3.0; y0, y1 = H.top, H.top + 5.2
        for p, q, N in (((-a, b), (a, b), F.way(0, 1)), ((a, b), (a, -b), F.way(1, 0)), ((a, -b), (-a, -b), F.way(0, -1)), ((-a, -b), (-a, b), F.way(-1, 0))):
            L = math.dist(p, q); at = lambda s, o, y, p=p, q=q, L=L: F.P(p[0] + (q[0] - p[0]) * s / L * 1.0 + (o if N == F.way(1, 0) else -o if N == F.way(-1, 0) else 0), p[1] + (q[1] - p[1]) * s / L + (o if N == F.way(0, 1) else -o if N == F.way(0, -1) else 0), y)
            k.face('paint', [at(0, 0, y0), at(L, 0, y0), at(L, 0, y1), at(0, 0, y1)], DEEP, N); [f.face('paint', [at((i + 0.3) * L / 12, 0.03, y0 + 0.2), at((i + 0.62) * L / 12, 0.03, y0 + 0.2), at((i + 0.62) * L / 12, 0.03, y1 - 0.2), at((i + 0.3) * L / 12, 0.03, y1 - 0.2)], dim(DEEP, 1.14), N) for i in range(12)]
        k.face('paint', [F.P(-a, -b, y1), F.P(a, -b, y1), F.P(a, b, y1), F.P(-a, b, y1)], 0x4a413d, (0, 0, 1)); k.bar('concrete', F.P(-a - 0.9, 0, y0), F.P(-a - 0.9, 0, y1 - 1.0), 0.35, 4.4, 0xb9b29f, skip='a')
    finish(S, k, f)


plant(); greyhall(); brickhall(); tanks(); kitframe(1281.0, 8318.0, -28)
for i in range(3): x, z = 1296 + i * 5.5, 8326 + i * 3.0; flag(S, f, x, z, M.ground(x, z), 10.5, (0xf2f2f0, 0xe9d36a, 0xf2f2f0)[i], (0x3b5c93, None, 0x3b5c93)[i], 0.5 + i * 0.15)
things.hanasaari(S, k, f)
finish(S, k, f)
switchhouse()
