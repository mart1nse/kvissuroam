"""Uspenski cathedral (Aleksey Gornostayev, 1868) on its rock over Katajanokka: red brick, four gabled arms between eight square turrets, the drum with its
twelve arches, green copper and thirteen gilded onions, the bell tower down the hill in front. The plan is the city register's outline, the heights are the
laser scan's of 2008 (ground 18.2, eaves 31.2, ridges 39.3, drum 40 to 48.5, onion 61.7, cross 66.8), the fronts read off street photographs. The bell tower's door to the
square, the covered stairs up from it and the west porch stand open (27 Dec 2026): in_uspenski.py is what is inside.

    /tmp/bv/bin/python tools/hel/blender/uspenski.py
"""
import math

from hel import GOLD, IRON, Kit, Site, dim, granite_wall, paved, rail_posts, steps

C = (799.1, 10072.3)
S = Site('uspenski', C, 14.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, C, -1.9, f); q = t.small()
B, BD, COP, STONE, GLASS = 0x8e3f2e, 0x702f24, 0x78b09a, 0xa39a92, 0x5b5148
G0, EAVE, RIDGE = 18.2, 31.2, 39.3
S.house(1474, *C, hide=True, r=60, reach=40)


def onion(u, v, y, r, h, arm, n=12, neck=0.4):
    """A gilded onion on its neck, r wide and h high from y, a cross `arm` high on its tip."""
    t.lathe('metal', u, v, [(r * neck * 1.25, y - 0.05), (r * neck, y + h * 0.1), (r * neck, y + h * 0.16)], COP, n, cap=False)
    t.lathe('paint', u, v, [(r * p, y + h * e) for p, e in ((neck, 0.14), (0.62, 0.18), (0.92, 0.3), (1.0, 0.42), (0.93, 0.54), (0.7, 0.66), (0.42, 0.77), (0.2, 0.88), (0.08, 1.0))], GOLD, n)
    w = max(0.035, arm * 0.022); q.box('paint', u - w, u + w, v - w, v + w, y + h * 0.98, y + h + arm, GOLD, '')
    for e, a in ((0.62, 0.24), (0.8, 0.11)): q.box('paint', u - w, u + w, v - arm * a, v + arm * a, y + h + arm * e - w, y + h + arm * e + w, GOLD, '')


def bands(F, s0, s1, y, h=0.62, p=0.26, row=True):
    """A brick cornice: a row of small blocks under courses that step out."""
    F.mould(s0, s1, y + h * 0.45, [(0, 0), (p * 0.55, 0), (p * 0.55, h * 0.18), (p * 0.8, h * 0.18), (p * 0.8, h * 0.36), (p, h * 0.36), (p, h * 0.55), (0, h * 0.62)], dim(B, 1.02), 'brick')
    if row and F.kf: k0, F.k = F.k, F.kf; F.dentils(s0, s1, y + h * 0.1, dim(B, 0.95), h * 0.36, 0.17, 0.17, p * 0.5, 'brick'); F.k = k0


def arch(F, s, w, y0, y1, case=0.22, panes=(2, 5), depth=0.32, **o):
    """A round-headed window in a brick frame, small columns at its sides."""
    F.win(s, w, y0, y1, panes, 'round', w / 2, frame=GLASS, fw=0.05, mull=0.05, bar=0.035, depth=depth, case=case, cc=dim(B, 1.05), cp=0.09, sill=None, **o)
    F.box('stone', s - w / 2 - case - 0.05, s + w / 2 + case + 0.05, 0, 0.16, y0 - 0.16, y0, dim(B, 0.9), '')


def turret(u, v, w, foot, top, tip, r=0.42, arm=1.3):
    """A square turret: its brick shaft with a sunk arch each side at the top, a cornice, a copper pyramid, an onion."""
    h = w / 2; y = top - 3.0; t.box('brick', u - h, u + h, v - h, v + h, foot, y, B, 'b')
    P = [(u - h, v + h), (u + h, v + h), (u + h, v - h), (u - h, v - h)]
    for yy, p in ((y - 0.05, 0.13), (top - 0.42, 0.3)): t.mould(P, [(0, yy), (p * 0.5, yy + 0.08), (p, yy + 0.2), (p, yy + 0.36), (0, yy + 0.44)], dim(B, 1.04), True, 'brick')
    for a, b in zip(P, P[1:] + P[:1]):
        F = t.front(a, b, top, y - 0.02, B, part='brick', proud=0.0); F.cut(w / 2, w * 0.42, y + 0.5, top - 0.55, 'round', w * 0.21, 0.24); F.quad('brick', [(w * 0.26, -0.24, y + 0.4), (w * 0.74, -0.24, y + 0.4), (w * 0.74, -0.24, top - 0.4), (w * 0.26, -0.24, top - 0.4)], BD, F.dirs()[0]); F.done(ends='', cap=False)
    e = h + 0.36; t.box('metal', u - e, u + e, v - e, v + e, top, top + 0.1, COP, 'b')
    for a, b in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1))):
        L = [(e, top + 0.1), (e * 0.62, top + 0.1 + (tip - top) * 0.3), (0.13, tip)]
        for (r0, y0), (r1, y1) in zip(L, L[1:]):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); t.face('metal', [(u + a[0] * r0, v + a[1] * r0, y0), (u + b[0] * r0, v + b[1] * r0, y0), (u + b[0] * r1, v + b[1] * r1, y1), (u + a[0] * r1, v + a[1] * r1, y1)], dim(COP, 1.0 if m[1] > 0 else 0.94), (m[0], m[1], 0.4))
    onion(u, v, tip - 0.15, r, r * 3.1, arm)


def lantern(u, v, y0, y1, r=0.82):
    """The round turret on a gable's tip: arches round it, a small copper dome, an onion."""
    n = 8; t.lathe('brick', u, v, [(r * 1.15, y0), (r * 1.15, y0 + 0.5), (r * 0.94, y0 + 0.62), (r * 0.94, y1 - 0.45), (r * 1.2, y1 - 0.2), (r * 1.2, y1)], B, 16, cap=False)
    for i in range(n):
        a = 2 * math.pi * i / n; p = lambda b, d: (u + math.cos(a + b) * d, v + math.sin(a + b) * d); w = 0.2
        q.face('brick', [(*p(-w, r * 0.96), y0 + 0.8), (*p(w, r * 0.96), y0 + 0.8), (*p(w, r * 0.96), y1 - 0.75), (*p(0, r * 0.98), y1 - 0.5), (*p(-w, r * 0.96), y1 - 0.75)], dim(BD, 0.75), (math.cos(a), math.sin(a), 0))
    t.lathe('metal', u, v, [(r * 1.28, y1), (r * 1.22, y1 + 0.2), (r * 0.95, y1 + 0.62), (r * 0.5, y1 + 0.95), (r * 0.36, y1 + 1.05)], COP, 16); onion(u, v, y1 + 0.95, 0.5, 1.5, 1.35)


# ---- the four arms: a gable each, its great window over a lower one, pairs of small ones beside, a turret at each side
W = 6.3
FL, FOOT = 18.75, 14.9                                                        # (the church's floor, the foot of the covered stairs)
def arm(deg, d, plain=False, porch=False, way=False):
    a = S.turn(k, (t.P(0, 0)[0] + C[0], t.P(0, 0)[1] + C[1]), -1.9 + deg, f); F = a.front((-W, d), (W, d), [(0, 34.9), (W, RIDGE), (2 * W, 34.9)], 17.0, B, part='brick', proud=0.0, yg=lambda s: G0)
    if not plain:
        arch(F, W, 3.1, 32.2, 36.6, 0.3, (4, 7), 0.45, lit=0); F.win(W, 3.0, 27.4, 30.6, (4, 5), frame=GLASS, fw=0.05, mull=0.05, bar=0.035, depth=0.4, case=0.2, cc=dim(B, 1.05), cp=0.08, sill=None, lit=0)
        for g in (-1, 1):
            for x in (2.85, 4.2): arch(F, W + g * x, 0.72, 27.6, 30.2, 0.14, (1, 4), 0.26); arch(F, W + g * x, 0.72, 21.4, 24.4, 0.14, (1, 4), 0.26)
            n = 14; m = W + g * 3.1
            for r0, r1, o, c in ((0.0, 0.52, 0.03, BD), (0.52, 0.78, 0.12, dim(B, 1.06))):
                R = lambda r: [(m + r * math.cos(2 * math.pi * i / n), 33.6 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
                for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in zip(R(r0), R(r0)[1:] + R(r0)[:1], R(r1), R(r1)[1:] + R(r1)[:1]): F.quad('brick', [p for p in ((x0, o, y0), (x1, o, y1), (x3, o, y3), (x2, o, y2)) if r0 or p[0] != x0 or p is not None][: 4 if r0 else 4], c, F.dirs()[0]) if r0 else F.quad('brick', [(m, o, 33.6), (x2, o, y2), (x3, o, y3)], c, F.dirs()[0])
        if way: F.cut(W, 3.0, FL, FL + 4.2, 'round', 1.5, 0.5, floor=False)
        elif not porch: F.door(W, 2.6, G0 + 0.3, 22.8, 'round', 1.3, col=0x5a3b2c, light=0.32, depth=0.5, case=0.35, cc=dim(B, 1.06), cp=0.16, steps=2, sc=STONE)
        F.plinth(1.3, STONE, 0.12)
    F.done(ends='', cap=False)
    bands(F, 0.0, 2 * W, 31.15); bands(F, 0.0, 2 * W, 25.7, 0.5, 0.2)
    l = math.hypot(W, RIDGE - 34.9)                                         # the gable's edge: brick steps and a copper cap
    for g in (-1, 1):
        E = lambda s, up, o: (W + g * W * s - g * up * (RIDGE - 34.9) / l * -1, o, RIDGE - (RIDGE - 34.9) * s + up * W / l)
        for (u0, o0), (u1, o1), p, c in (((-0.55, 0.0), (-0.55, 0.2), 'brick', B), ((-0.55, 0.2), (-0.25, 0.2), 'brick', dim(B, 1.04)), ((-0.25, 0.2), (-0.25, 0.38), 'brick', dim(B, 0.9)), ((-0.25, 0.38), (0.18, 0.38), 'brick', dim(B, 1.04)), ((0.18, 0.46), (0.26, 0.46), 'metal', COP), ((0.26, 0.46), (0.26, -1.0), 'metal', COP)):
            N = F.dirs()[0]; out = N if u1 != u0 else ((g * F.d[0] * 0.6, g * F.d[1] * 0.6, 0.8) if u0 > 0 else (-g * F.d[0] * 0.6, -g * F.d[1] * 0.6, -0.8)); F.quad(p, [E(0, u0, o0), E(1, u0, o0), E(1, u1, o1), E(0, u1, o1)], c, out)
        if F.kf:
            for i in range(11): s = (i + 0.7) / 11.5; F.kf.face('brick', [F.P(*E(s - 0.018, -0.95, 0.12)), F.P(*E(s + 0.018, -0.95, 0.12)), F.P(*E(s + 0.018, -0.55, 0.12)), F.P(*E(s - 0.018, -0.55, 0.12))], dim(B, 0.95), F.dirs()[0])
    for g in (-1, 1):                                                       # its roof
        a.face('metal', [(0, 4.5, RIDGE + 0.12), (0, d + 0.1, RIDGE + 0.12), (g * (W + 0.5), d + 0.1, 34.6), (g * (W + 0.5), 4.5, 34.6)], dim(COP, 1.0 if g > 0 else 0.95), (g * 0.57, 0, 0.8))
        for i in range(8): z = 5.2 + (d - 5.6) * i / 7; f_ = a.small(); f_.bar('metal', (0, z, RIDGE + 0.15), (g * (W + 0.5), z, 34.63), 0.05, 0.06, dim(COP, 1.06))
    if not plain: lantern(*(lambda p: (p[0], p[1]))(rel(a, (0, d - 0.35))), RIDGE - 0.5, 41.4)
    for g in (-1, 1): turret(*rel(a, (g * 7.15, d - (0.35 if not plain else 0.0))), 1.75, 17.0, 36.8, 40.4)
    return a


def rel(a, p):
    """A place of a turned frame in the cathedral's own."""
    x, z = a.P(*p)[0] - t.o[0], a.P(*p)[1] - t.o[1]; return (x * t.c + z * t.s, -x * t.s + z * t.c)


arm(0, 12.9, way=True); arm(90, 12.9, way=True); arm(180, 12.4); arm(-90, 11.6, plain=True)

# ---- the lower corners between them: arched windows, a cornice, copper roofs rising to the arms
for g, h, d0, d1 in ((-1, 1, 12.3, 12.3), (-1, -1, 12.3, 11.6), (1, -1, 11.6, 11.6), (1, 1, 11.6, 12.3)):
    c = [(g * d0, h * 6.4), (g * d0, h * d1), (g * 6.4, h * d1)]            # (round the outer corner)
    for a, b, east in ((c[0], c[1], g > 0), (c[1], c[2], False)):
        a, b = (a, b) if (b[0] - a[0]) * (-(a[1] + b[1])) + (b[1] - a[1]) * (a[0] + b[0]) < 0 else (b, a)      # (its left from outside first)
        F = t.front(a, b, EAVE, 17.0, B, part='brick', proud=0.0, yg=lambda s: G0); L = F.L
        if not east:
            for x in ((0.62, 0.62) if L < 3 else (0.5,)): pass
            m = L / 2 + (0.45 if (abs(a[0]) < 7 or abs(a[1]) < 7) else -0.45)
            arch(F, m, 0.95, 27.4, 30.2, 0.2, (2, 4)); arch(F, m, 1.0, 21.2, 24.6, 0.22, (2, 5))
        F.plinth(1.3, STONE, 0.12); F.done(ends='', cap=False); bands(F, 0, L, EAVE - 0.62, 0.7, 0.3); bands(F, 0, L, 25.7, 0.5, 0.2)
        e = 0 if math.hypot(*a) > math.hypot(*b) else L; F.pilaster(*sorted((abs(e - 0.02), abs(e - 0.85))), 17.0, EAVE - 0.55, dim(B, 1.02), 0.16, 'brick', cap=False)
    o = 0.42; A = [(g * (d0 + o), h * 6.2), (g * (d0 + o), h * (d1 + o)), (g * 6.2, h * (d1 + o))]; T = (g * 5.6, h * 5.6, 35.2)
    t.face('metal', [(*A[0], EAVE + 0.12), (*A[1], EAVE + 0.12), T, (g * 5.6, h * 6.0, 35.0)], COP, (g * 0.5, 0, 0.8)); t.face('metal', [(*A[1], EAVE + 0.12), (*A[2], EAVE + 0.12), (g * 6.0, h * 5.6, 35.0), T], dim(COP, 0.95), (0, h * 0.5, 0.8))

# ---- the apses to the east: the great one with a row of tall arches, a small one at each side
def apse(u, v, r, y1, tip, at, n, wins, foot=17.0, low=25.0):
    P = [(u + r * math.cos(math.pi * i / n - math.pi / 2), v + r * math.sin(math.pi * i / n - math.pi / 2)) for i in range(n + 1)]; P = [(at[0] - 0.4, v - r), *P, (at[0] - 0.4, v + r)]
    for i, (a, b) in enumerate(zip(P[::-1], P[::-1][1:])):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.3: continue
        F = t.front(a, b, y1, foot, B, part='brick', proud=0.0, yg=lambda s: G0); L = F.L; mid = 0 < i < len(P) - 2
        if mid and wins: 
            w = L * 0.66
            if i % 2 == 0: arch(F, L / 2, 0.8, y1 - 5.6, y1 - 2.0, 0.16, (1, 5), 0.4)
            else: F.cut(L / 2, w, y1 - 6.0, y1 - 1.5, 'round', w / 2, 0.22); F.quad('brick', [(L / 2 - w / 2, -0.22, y1 - 6.1), (L / 2 + w / 2, -0.22, y1 - 6.1), (L / 2 + w / 2, -0.22, y1 - 1.4), (L / 2 - w / 2, -0.22, y1 - 1.4)], dim(BD, 1.05), F.dirs()[0])
            for x in (0.0, L): F.pilaster(x - 0.14, x + 0.14, G0 + 1.2, y1 - 1.35, dim(B, 1.04), 0.14, 'brick')
        F.plinth(1.3, STONE, 0.12); F.done(ends='', cap=False)
    R = P[::-1]; t.mould(R, [(0, y1 - 0.75), (0.12, y1 - 0.72), (0.12, y1 - 0.5), (0.26, y1 - 0.42), (0.26, y1 - 0.2), (0.4, y1 - 0.14), (0.4, y1 + 0.1), (0, y1 + 0.14)], dim(B, 1.03), False, 'brick', 9)
    t.mould(R, [(0, y1 - 7.2), (0.16, y1 - 7.1), (0.16, y1 - 6.9), (0, y1 - 6.7)], dim(B, 0.95), False, 'brick', 9) if y1 > 28 else None
    for a, b in zip(R, R[1:]):
        o = lambda p: (p[0] + (p[0] - at[0]) * 0.42 / r, p[1] + (p[1] - v) * 0.42 / r); m = ((a[0] + b[0]) / 2 - at[0], (a[1] + b[1]) / 2 - v)
        t.face('metal', [(*o(a), y1 + 0.1), (*o(b), y1 + 0.1), (*at, tip)], dim(COP, 0.97), (m[0], m[1], r * 1.1)); q.bar('metal', (*o(a), y1 + 0.13), (*at, tip + 0.03), 0.05, 0.05, dim(COP, 1.05))


apse(14.5, -0.3, 5.6, 31.0, 36.0, (11.4, -0.3), 10, True); apse(12.4, -8.2, 3.3, 25.7, 28.4, (11.4, -8.2), 7, True); apse(12.6, 8.3, 3.4, 25.7, 28.4, (11.4, 8.3), 7, True)

# ---- the drum: twelve arches between columns, the copper tent, its row of small gables, the spire and the great onion
t.lathe('metal', 0, 0, [(9.5, 33.9), (8.9, 36.2), (8.2, 37.9), (7.2, 39.1), (6.0, 39.9), (5.7, 40.0)], COP, 24, cap=False)
n = 12; R = 5.35; V = [(R / math.cos(math.pi / n) * math.cos(2 * math.pi * (i + 0.5) / n), R / math.cos(math.pi / n) * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
for i in range(n):
    b, a = V[i], V[(i + 1) % n]; F = t.front(a, b, 48.6, 39.6, B, part='brick', proud=0.0); L = F.L
    arch(F, L / 2, 1.25, 41.4, 46.9, 0.22, (2, 8), 0.4, lit=0); F.done(ends='', cap=False)
    F.mould(0, L, 40.4, [(0, 0), (0.22, 0.05), (0.22, 0.3), (0, 0.42)], dim(B, 1.04), 'brick', ends=False)
    H = [(L / 2 + 1.22 * math.cos(math.pi * (1 - e / 10)), 47.35 + 1.45 * math.sin(math.pi * e / 10)) for e in range(11)]; I = [(L / 2 + 0.98 * math.cos(math.pi * (1 - e / 10)), 47.0 + 1.35 * math.sin(math.pi * e / 10)) for e in range(11)]     # (its arch stands out, and up into the roof's edge)
    for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in zip(I, I[1:], H, H[1:]): F.quad('brick', [(x0, 0.42, y0), (x1, 0.42, y1), (x3, 0.42, y3), (x2, 0.42, y2)], dim(B, 1.05), F.dirs()[0]); F.quad('brick', [(x0, 0.0, y0), (x1, 0.0, y1), (x1, 0.42, y1), (x0, 0.42, y0)], dim(B, 0.8), (0, 0, -1)); F.quad('metal', [(x2, 0.46, y2), (x3, 0.46, y3), (x3, -0.8, y3 + 0.35), (x2, -0.8, y2 + 0.35)], COP, ((x2 + x3 - L) * F.d[0], (x2 + x3 - L) * F.d[1], 1.2))
    F.quad('brick', [(p[0], 0.4, p[1]) for p in H], dim(B, 0.98), F.dirs()[0])
    cu, cv = V[i]; l = math.hypot(cu, cv); cu, cv = cu * (1 + 0.24 / l), cv * (1 + 0.24 / l)
    t.lathe('brick', cu, cv, [(0.34, 40.8), (0.34, 41.2), (0.24, 41.35), (0.24, 46.4), (0.38, 46.75), (0.4, 47.3), (0.4, 47.6)], dim(B, 1.05), 8)
m = 24; ring = lambda r, y: [(r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m), y) for i in range(m)]
prof = [(5.75, 48.55), (5.2, 50.4), (4.5, 52.2), (3.75, 53.7), (3.45, 54.0), (2.75, 54.8), (2.1, 55.9), (1.6, 57.1), (1.2, 58.2), (1.0, 58.9)]
t.lathe('metal', 0, 0, prof, COP, 24)
for i in range(12): a = 2 * math.pi * (i + 0.5) / 12; q.tube('metal', [((r + 0.03) * math.cos(a), (r + 0.03) * math.sin(a), y) for r, y in prof], 0.09, dim(COP, 1.07), 5)
for i in range(12):
    a = 2 * math.pi * i / 12; ca, sa = math.cos(a), math.sin(a); w, r = 0.78, 3.95; L = [(w * math.cos(math.pi * (1 - e / 6)), 53.55 + (0.95 + 0.25 * (e == 3)) * math.sin(math.pi * e / 6)) for e in range(7)]
    p = lambda s, o: (ca * o - sa * s, sa * o + ca * s); t.face('metal', [(*p(s, r), y) for s, y in L], dim(COP, 0.78), (ca, sa, 0.1))
    for (s0, y0), (s1, y1) in zip(L, L[1:]): t.face('metal', [(*p(s0, r + 0.12), y0), (*p(s1, r + 0.12), y1), (*p(s1, 2.7), y1 + 0.1), (*p(s0, 2.7), y0 + 0.1)], dim(COP, 1.05), (ca * 0.1 - sa * (s0 + s1), sa * 0.1 + ca * (s0 + s1), 1))
onion(0, 0, 58.6, 1.45, 3.4, 4.4, 20, 0.55)

# ---- the west porch, the passage down the hill and the bell tower with the door to the square
def gabled(a0, b0, y, top, depth, foot, door=True, w=2.2):
    """A gabled brick porch: its front from a0 to b0 (left to right from outside), `depth` back."""
    F = t.front(a0, b0, [(0, y), (math.dist(a0, b0) / 2, top), (math.dist(a0, b0), y)], foot - 0.8, B, part='brick', proud=0.0, yg=lambda s: foot); L = F.L
    if door: F.casing(F.cut(L / 2, 3.2, FL, FL + 3.75, 'round', 1.6, 0.8, floor=False), 0.3, dim(B, 1.06), 0.14)
    F.plinth(0.9, STONE, 0.1); F.done(ends='', cap=False); n = F.n; O = lambda p, d: (p[0] - n[0] * d, p[1] - n[1] * d)
    n_ = (-(b0[1] - a0[1]) / L, (b0[0] - a0[0]) / L); O = lambda p, d: (p[0] - n_[0] * d, p[1] - n_[1] * d); m = ((a0[0] + b0[0]) / 2, (a0[1] + b0[1]) / 2); dx, dz = (b0[0] - a0[0]) / L, (b0[1] - a0[1]) / L
    for p, s in ((a0, -1), (b0, 1)):
        c = (O(p, depth), p) if s < 0 else (p, O(p, depth)); G = t.front(c[0], c[1], y, foot - 0.8, B, part='brick', proud=0.0, yg=lambda s: foot)
        N3 = 3 if depth > 6 else 2
        for i in range(N3): arch(G, depth * (i + 0.5) / N3, 0.8, foot + 2.2, foot + 4.4, 0.16, (1, 4))
        G.plinth(0.9, STONE, 0.1); G.done(ends='', cap=False); bands(G, 0, depth, y - 0.5, 0.55, 0.22)
        e = (p[0] + dx * s * 0.4 + n_[0] * 0.35, p[1] + dz * s * 0.4 + n_[1] * 0.35); r = (m[0] + n_[0] * 0.35, m[1] + n_[1] * 0.35); sl = (top - y) / (L / 2)
        t.face('metal', [(*r, top + 0.16), (*O(r, depth + 0.35), top + 0.16), (*O(e, depth + 0.35), y + 0.16 - 0.4 * sl), (*e, y + 0.16 - 0.4 * sl)], COP, (dx * s * sl, dz * s * sl, 1)); t.face('brick', [(*r, top + 0.14), (*e, y + 0.14 - 0.4 * sl), (*e, y - 0.12 - 0.4 * sl), (*r, top - 0.2)], dim(B, 1.05), (n_[0], n_[1], 0))


gabled((-17.6, -2.7), (-17.6, 2.7), 23.6, 25.9, 5.2, G0)
gabled((-2.75, 21.6), (2.75, 21.6), 23.8, 25.5, 9.0, 17.6, False)
W_ = lambda u, v: (C[0] + t.P(u, v)[0], C[1] + t.P(u, v)[1])                       # (a point of the church's own frame on the map)
S.free(C[0] + 2.4, C[1], -1.9, 21.5, 14.5); S.free(*W_(0.05, 21.0), -1.9, 4.0, 8.6)          # (what a car meets of it is in_uspenski.py's)
u0, v0, h, YT = 0.05, 25.4, 3.35, 13.6; Q = [(u0 - h, v0 + h), (u0 + h, v0 + h), (u0 + h, v0 - h), (u0 - h, v0 - h)]
for i, (a, b) in enumerate(zip(Q, Q[1:] + Q[:1])):
    F = t.front(a, b, 27.4, YT - 0.8, B, part='brick', proud=0.0, yg=lambda s: 14.3)
    if i == 0: F.casing(F.cut(h, 3.4, FOOT, FOOT + 4.6, 'round', 1.7, 0.9, floor=False), 0.4, dim(B, 1.07), 0.18); arch(F, h, 1.5, 22.4, 26.2, 0.26, (2, 5), 0.4)
    elif i != 2: arch(F, h, 1.0, 16.6, 19.4, 0.2, (2, 4)); arch(F, h, 1.5, 22.4, 26.2, 0.26, (2, 5), 0.4)
    F.plinth(1.6, STONE, 0.14); F.done(ends='', cap=False)
    for s in (0.45, 2 * h - 0.45): F.pilaster(s - 0.45, s + 0.45, YT, 27.0, dim(B, 1.03), 0.18, 'brick', cap=False)
    bands(F, 0, 2 * h, 20.4, 0.55, 0.26); bands(F, 0, 2 * h, 26.8, 0.7, 0.36)
    w = h - 0.25; F = t.front(*[(u0 + (p[0] - u0) * w / h, v0 + (p[1] - v0) * w / h) for p in (a, b)], 33.5, 27.3, B, part='brick', proud=0.0)
    for s in (w - 1.25, w + 1.25): arch(F, s, 1.25, 28.7, 32.2, 0.2, (1, 1), 0.6, tone=0x3a3032, lit=0); F.box('metal', s - 0.62, s + 0.62, -0.5, -0.42, 28.7, 29.5, IRON, 'b')
    F.done(ends='', cap=False)
    for s in (0.35, 2 * w - 0.35): F.pilaster(s - 0.35, s + 0.35, 27.6, 33.1, dim(B, 1.03), 0.14, 'brick', cap=False)
    bands(F, 0, 2 * w, 32.7, 0.75, 0.42)
    for j in range(3):                                                       # the copper crown of small arches at the spire's foot
        s = 2 * w * (j + 0.5) / 3; L = [(s + 0.98 * math.cos(math.pi * (1 - e / 6)), 33.55 + (1.2 + 0.25 * (e == 3)) * math.sin(math.pi * e / 6)) for e in range(7)]
        F.quad('metal', [(x, 0.34, y) for x, y in L], dim(COP, 0.82), F.dirs()[0])
        for (x0, y0), (x1, y1) in zip(L, L[1:]): F.quad('metal', [(x0, 0.42, y0), (x1, 0.42, y1), (x1, -1.1, y1 + 0.1), (x0, -1.1, y0 + 0.1)], dim(COP, 1.05), ((x0 + x1 - 2 * s) * F.d[0], (x0 + x1 - 2 * s) * F.d[1], 1))
t.box('metal', u0 - h - 0.2, u0 + h + 0.2, v0 - h - 0.2, v0 + h + 0.2, 33.42, 33.58, COP, '')
SP = [(3.0, 33.5), (2.35, 34.9), (1.5, 37.3), (0.75, 39.9), (0.36, 41.4)]; n = 8
for (r0, y0), (r1, y1) in zip(SP, SP[1:]):
    for i in range(n):
        a, b = 2 * math.pi * (i + 0.5) / n, 2 * math.pi * (i + 1.5) / n; m_ = (a + b) / 2; t.face('metal', [(u0 + r0 * math.cos(a), v0 + r0 * math.sin(a), y0), (u0 + r0 * math.cos(b), v0 + r0 * math.sin(b), y0), (u0 + r1 * math.cos(b), v0 + r1 * math.sin(b), y1), (u0 + r1 * math.cos(a), v0 + r1 * math.sin(a), y1)], dim(COP, 0.95 + 0.05 * (i % 2)), (math.cos(m_), math.sin(m_), 0.35))
onion(u0, v0, 41.2, 0.62, 1.9, 1.9, 14)

# ---- the rock's edge: the old wall of rough granite with its pale railing, the steps up from the square
edge = [(828.6, 10101.5), (827.6, 10093.0), (826.9, 10086.0), (826.6, 10062.0), (825.0, 10056.5), (820.0, 10052.3), (812.0, 10050.4), (800.0, 10050.0), (789.0, 10050.8), (781.0, 10053.8), (775.6, 10059.5), (773.4, 10067.0), (773.2, 10080.0), (773.6, 10091.4), (779.2, 10091.4)]       # (its last stretch goes over to the steps: it had ended in the air where the hill falls away; 30 Dec 2026)
granite_wall(S, k, edge, [14.9, 17.2, *[18.45] * 13], col=0x9f8f86, part='rubble', coping=0.22, inner=17.6)
paved(S, k, [(822.6, 10060.0), (826.3, 10060.0), (826.6, 10086.0), (822.6, 10086.0)], 18.2, 0x8d8a88, cell=4.0)
for a, b in zip(edge[2:], edge[3:]): rail_posts(S, f, a, b, 18.45, 1.05, 3.2, 0xc9a892, 0.3, 0xc9a892)
steps(S, k, (779.6, 10091.4), (785.4, 10091.4), 7.8, 15.2, 18.12, 0xb5aaa2, crest=0.8); k.box('stone', 779.6 - S.o[0], 785.4 - S.o[0], 10090.6 - S.o[1], 10091.4 - S.o[1], 17.5, 18.12, 0xb5aaa2)           # (as steep as the hill is there, and a little over it from top to foot; a stone edge down each side; its lowest step stands in the ground)
k.box('stone', 779.6 - S.o[0], 785.4 - S.o[0], 10099.1 - S.o[1], 10099.5 - S.o[1], 14.5, 15.2, 0xb5aaa2)
for x in (779.2, 785.4): granite_wall(S, k, [(x, 10091.1), (x, 10099.5)], [18.32, 15.3], 0xb5aaa2, part='stone', t=0.4, coping=0.14, over=0.02, solid=False)
k.shade(1.8, 24, 0.7, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
S.save({'main': k, 'fine': f})
