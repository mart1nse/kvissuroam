"""Tamme staadion's grandstand (2011) and the yard before it on Kungla street (Martin, 31 Dec 2026: "Implement in pristine quality and realism the tamme staadion in Tartu. Use for all the
elements blender to get max realism"). Measured on the laser flight of 2024 and the Land Board's slanted air photos; what stands under the roof, its windows, stairs and railings off
photographs that were looked at only. tools/tartu/README.md, "Tamme staadion".

Eleven glued timber frames 9 m apart on concrete columns and steel posts carry one shallow V of a roof, 93 by 19 m. Under it, from the north-west: a tower and a block of raw concrete with
the upper seats on its top, an open yard one walks and drives through, a box clad in dark plates over a glazed ground floor. Eight blocks of red seats go down to the track, the players'
tunnel between them. Behind it a dry moat gives light to the basement; bridges and the yard cross it.

u along the stand, b back from the pitch (towards the street): the field frame of tammekit.py moved to the stand's middle."""
import math
import random

from tammekit import *                                            # noqa: F401,F403
from tammekit import BLACK, CONC, CONCD, DEG, G, STEEL, WHITE, ZINC, X, barfence, dim, letters, mixed, rail, sheet, site, span, window

S, k, f, F = site('tamme', 0.0, 66.0, 30.0)
OU, OW = -0.37, 65.03
t = F.turn((OU, OW)); q = t.small()
W = lambda u, b: X(u + OU, b + OW)
g = lambda u, b: G(u + OU, b + OW)
R = random.Random(11)

TIMBER, BOARD, PURLIN, MEMBRANE = 0xb07a48, 0x9c6b41, 0xa87546, 0xd9d9d6
PLATE, PLATED, SEAT, DARK, FLOOR = 0x50535b, 0x3c3e45, 0xd8462c, 0x33343a, 0xa8a39a
Y0, YF = 30.0, 33.0                                               # (the basement's floor, the walk's)


def cbox(u0, u1, b0, b1, y0, y1, col=CONC, skip='b', joint=True, kit=None):
    """Raw concrete as it left its boards: plates 2.7 m long with a joint between, each its own grey, darker at its foot and under its top."""
    T = kit or t
    def face(pts, out, L, fr):
        n = max(1, round(L / 2.7)); m = max(1, round((y1 - y0) / 2.7))
        for i in range(n):
            for j in range(m):
                c = dim(col, 0.94 + 0.11 * R.random()); a, e, l, h = i / n, (i + 1) / n, y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
                T.face('concrete', [(*fr(a), l), (*fr(e), l), (*fr(e), h), (*fr(a), h)], lambda u, v, y, c=c: dim(c, 0.86 if y < y0 + 0.05 else 1.0), out)
                if joint and L > 3 and i: q.bar('concrete', (*fr(a, 0.004), l), (*fr(a, 0.004), h), 0.02, 0.02, dim(col, 0.6), 'az')
    if 'n' not in skip: face(None, (0, -1, 0), u1 - u0, lambda s, e=0: (u0 + (u1 - u0) * s, b0 - e))
    if 's' not in skip: face(None, (0, 1, 0), u1 - u0, lambda s, e=0: (u0 + (u1 - u0) * s, b1 + e))
    if 'w' not in skip: face(None, (-1, 0, 0), b1 - b0, lambda s, e=0: (u0 - e, b0 + (b1 - b0) * s))
    if 'e' not in skip: face(None, (1, 0, 0), b1 - b0, lambda s, e=0: (u1 + e, b0 + (b1 - b0) * s))
    if 't' not in skip:
        for a, b in zip(span(u0, u1, 5), span(u0, u1, 5)[1:]): T.face('concrete', [(a, b0, y1), (b, b0, y1), (b, b1, y1), (a, b1, y1)], dim(col, 1.03), (0, 0, 1))
    if 'b' not in skip: T.face('concrete', [(u0, b0, y0), (u1, b0, y0), (u1, b1, y0), (u0, b1, y0)], dim(col, 0.8), (0, 0, -1))


# ---------------------------------------------------------------- the roof
U0, U1, B0, B1, GUT = -46.65, 46.65, -9.55, 9.55, 1.6
ytop = lambda b: 43.6 - 0.45 * (1 - (GUT - b) / (GUT - B0)) if b < GUT else 43.6 - 0.45 * (1 - (b - GUT) / (B1 - GUT))
FRAMES = [-44.5 + 9 * i for i in range(11)]
us = [U0, *FRAMES, U1]
for a, b in zip(us, us[1:]):
    for v0, v1 in ((B0, -4), (-4, GUT), (GUT, 5.6), (5.6, B1)):
        t.face('plaster', [(a, v0, ytop(v0)), (b, v0, ytop(v0)), (b, v1, ytop(v1)), (a, v1, ytop(v1))], dim(MEMBRANE, 0.97 + 0.05 * R.random()), (0, 0, 1))
        t.face('boards', [(a, v0, ytop(v0) - 0.32), (b, v0, ytop(v0) - 0.32), (b, v1, ytop(v1) - 0.32), (a, v1, ytop(v1) - 0.32)], BOARD, (0, 0, -1), uv=[(v0, a), (v0, b), (v1, b), (v1, a)])
    q.box('metal', a, b, GUT - 0.12, GUT + 0.12, ytop(GUT), ytop(GUT) + 0.02, 0x8b8d90)
for i in range(31):                                               # (the purlins, long lines from end to end)
    v = B0 + 0.32 + i * (B1 - B0 - 0.64) / 30
    for a, b in zip(us, us[1:]):
        y = ytop(v) - 0.32; c = dim(PURLIN, 0.9 + 0.2 * R.random())
        for pts, o in (([(a, v - 0.05, y), (b, v - 0.05, y), (b, v - 0.05, y - 0.2), (a, v - 0.05, y - 0.2)], (0, -1, 0)), ([(a, v + 0.05, y), (b, v + 0.05, y), (b, v + 0.05, y - 0.2), (a, v + 0.05, y - 0.2)], (0, 1, 0)),
                       ([(a, v - 0.05, y - 0.2), (b, v - 0.05, y - 0.2), (b, v + 0.05, y - 0.2), (a, v + 0.05, y - 0.2)], (0, 0, -1))): t.face('wood', pts, c, o)
for v, s in ((B0, -1), (B1, 1)):                                  # (its edges: a broad timber board under a strip of dark metal)
    for a, b in zip(us, us[1:]):
        c = dim(TIMBER, 0.95 + 0.12 * R.random())
        t.box('wood', a, b, v - s * 0.12, v, ytop(v) - 0.58, ytop(v) - 0.08, c, 'we'); t.box('paint', a, b, v - s * 0.16, v + s * 0.03, ytop(v) - 0.08, ytop(v) + 0.05, PLATED, 'we')
for u, s in ((U0, -1), (U1, 1)):
    for v0, v1 in ((B0, GUT), (GUT, B1)):
        t.face('wood', [(u, v0, ytop(v0) - 0.58), (u, v1, ytop(v1) - 0.58), (u, v1, ytop(v1) - 0.06), (u, v0, ytop(v0) - 0.06)], TIMBER, (s, 0, 0)); t.face('wood', [(u - s * 0.12, v0, ytop(v0) - 0.58), (u - s * 0.12, v1, ytop(v1) - 0.58), (u - s * 0.12, v1, ytop(v1) - 0.3), (u - s * 0.12, v0, ytop(v0) - 0.3)], dim(TIMBER, 0.8), (-s, 0, 0))
        t.face('wood', [(u, v0, ytop(v0) - 0.58), (u, v1, ytop(v1) - 0.58), (u - s * 0.12, v1, ytop(v1) - 0.58), (u - s * 0.12, v0, ytop(v0) - 0.58)], dim(TIMBER, 0.8), (0, 0, -1)); t.bar('paint', (u, v0, ytop(v0)), (u, v1, ytop(v1)), 0.2, 0.12, PLATED)
under = lambda b: ytop(b) - 0.5 - (1.32 * max(0, 1 - ((GUT - 0.5 - b) / 10.2)) ** 0.85 if b < GUT - 0.5 else 1.32 * max(0, 1 - max(0, b - GUT - 0.5) / 9.2) ** 0.9)
BS = [B0 + 0.25, -7, -4.5, -2, 0, 1.1, 2.1, 3.4, 5.2, 7, 8.7, B1 - 0.14]
for i, u in enumerate(FRAMES):                                    # (the frames: deep over the concrete column, thin at both edges)
    c = dim(TIMBER, 0.98 + 0.1 * R.random()); w = 0.13
    for a, b in zip(BS, BS[1:]):
        for s in (-1, 1): t.face('wood', [(u + s * w, a, under(a)), (u + s * w, b, under(b)), (u + s * w, b, ytop(b) - 0.32), (u + s * w, a, ytop(a) - 0.32)], c, (s, 0, 0))
        t.face('wood', [(u - w, a, under(a)), (u + w, a, under(a)), (u + w, b, under(b)), (u - w, b, under(b))], dim(c, 0.9), (0, 0, -1))
    t.face('wood', [(u - w, BS[0], under(BS[0])), (u + w, BS[0], under(BS[0])), (u + w, BS[0], ytop(B0) - 0.32), (u - w, BS[0], ytop(B0) - 0.32)], c, (0, -1, 0))
    for s in (-1, 1): q.box('metal', u + s * w - 0.015 * (s < 0), u + s * w + 0.015 * (s > 0), GUT - 0.32, GUT + 0.32, under(GUT) + 0.02, under(GUT) + 0.5, STEEL)       # (the shoe on the column)
    foot = {0: 40.9, 1: 35.9, 2: 35.9, 3: 35.9, 4: 35.9}.get(i, YF if i < 7 else 39.9 if i > 6 else YF)
    t.box('concrete', u - 0.2, u + 0.2, GUT - 0.33, GUT + 0.33, foot, under(GUT) + 0.02, dim(CONC, 1.06), 'bt')
    if i > 6: t.box('concrete', u - 0.2, u + 0.2, GUT - 0.33, GUT + 0.33, YF, 36.2, dim(CONC, 1.06), 'bt')
    y = min(g(u, 8.7), YF) - 0.3                                  # (the steel posts by the street, from the moat's bank up)
    t.tube('paint', [(u, 8.7, y), (u, 8.7, under(8.7) + 0.05)], 0.13, STEEL, 10); t.lathe('paint', u, 8.7, [(0.24, max(y + 0.3, g(u, 8.7) - 0.05)), (0.24, max(y + 0.3, g(u, 8.7)) + 0.04), (0.13, max(y + 0.3, g(u, 8.7)) + 0.05)], STEEL, 10, False)
    S.post(*W(u, 8.7), 0.16, 42); S.post(*W(u, GUT), 0.36, 42) if 4 < i < 7 else None
    for v, s in ((B0, -1), (B1, 1)):                              # (a small flood lamp at each frame on both edges)
        if i % 2 == 0: q.box('metal', u - 0.16, u + 0.16, v + s * 0.05, v + s * 0.2, ytop(v) + 0.02, ytop(v) + 0.26, BLACK, ''); q.face('lamp', [(u - 0.13, v + s * 0.21, ytop(v) + 0.05), (u + 0.13, v + s * 0.21, ytop(v) + 0.05), (u + 0.13, v + s * 0.21, ytop(v) + 0.23), (u - 0.13, v + s * 0.21, ytop(v) + 0.23)], 0xfff1d6, (0, s, 0), lit=True)
ty = under(8.7) - 0.15
t.tube('paint', [(FRAMES[0], 8.7, ty), (FRAMES[-1], 8.7, ty)], 0.07, ZINC, 8)
for i, (a, b) in enumerate(zip(FRAMES, FRAMES[1:])):              # (the thin cross rods under the boards)
    for v0, v1 in ((8.6, 2.2),):
        for p, r in (((a + 0.2, v0), (b - 0.2, v1)), ((a + 0.2, v1), (b - 0.2, v0))): q.tube('metal', [(*p, ytop(p[1]) - 0.66), (*r, ytop(r[1]) - 0.66)], 0.014, ZINC, 4)
    if i in (0, 9):
        t.tube('paint', [(a if i else b, 8.7, ty - 0.1), (b if i else a, 8.7, 33.6 if i else 33.2)], 0.05, STEEL, 6)

# ---------------------------------------------------------------- the walk at 33.0 and the seats down to the track
TUN = (15.0, 18.0)
ROWS, RUN, RISE = 7, 0.82, 0.35
EDGE = -3.1; YE = YF - 0.02
edge = lambda u: -0.2 if u < -40.5 else EDGE
for a, b in zip(span(-45.4, 46, 4.6), span(-45.4, 46, 4.6)[1:]):
    for v0, v1 in ((EDGE, -0.7), (-0.7, 2.0)):
        t.face('concrete', [(a, v0, YF), (b, v0, YF), (b, v1, YF), (a, v1, YF)], dim(FLOOR, 0.95 + 0.1 * R.random()), (0, 0, 1))
for a, b in zip(span(-5.2, 24.6, 5), span(-5.2, 24.6, 5)[1:]):
    for v0, v1 in ((2.0, 5.2), (5.2, 8.5)): t.face('pavers', [(a, v0, YF), (b, v0, YF), (b, v1, YF), (a, v1, YF)], dim(0xaca69c, 0.96 + 0.08 * R.random()), (0, 0, 1))
AISLES = [-45.4, -44.4, -32.2, -20.4, -7.6, 4.4, 14.0, 19.0, 28.4, 40.4, 45.6]     # (concrete stairs between the blocks)
AW = 1.3
yr = lambda i: YF - 0.12 - RISE * i                               # (row i's floor, 0 at the top)
br = lambda i: EDGE - RUN * i


def blocks():
    A = [(-45.4, -45.0), *[(a - AW / 2, a + AW / 2) for a in (-32.4, -20.2, -8.0, 4.4)], (13.7, 19.3), *[(a - AW / 2, a + AW / 2) for a in (28.4, 40.6)], (45.6, 46.0)]
    return [(a[1], b[0]) for a, b in zip(A, A[1:])], A


BL, AI = blocks()


def seat(T, u, b, y, c, s=-1):
    """A shell of red plastic: its pan with a turned lip, its back leaned."""
    w = 0.21; P = [(0.0, 0.40), (-0.05, 0.43), (0.30, 0.41), (0.38, 0.52), (0.44, 0.80)]; P = [(b + s * (0.36 - p), y + h) for p, h in P]     # (from the lip to the top of its back)
    for i, ((v0, h0), (v1, h1)) in enumerate(zip(P, P[1:])):
        if i == 0: o = (0, s, 0.2)
        elif i == 1: o = (0, 0, 1)
        else: o = (0, s, 0.4 if i == 2 else 0.15)
        T.face('paint', [(u - w, v0, h0), (u + w, v0, h0), (u + w, v1, h1), (u - w, v1, h1)], c if i < 3 else (lambda a, b, y1, c=c, h=h1: dim(c, 1.06 if y1 > h - 0.05 else 0.96)), o)
    for (v0, h0), (v1, h1) in zip(P[2:], P[3:]): T.face('paint', [(u - w, v0 - s * 0.03, h0), (u + w, v0 - s * 0.03, h0), (u + w, v1 - s * 0.03, h1), (u - w, v1 - s * 0.03, h1)], dim(c, 0.8), (0, -s, 0.1))
    T.face('paint', [(u - w, P[4][0], P[4][1]), (u + w, P[4][0], P[4][1]), (u + w, P[4][0] - s * 0.03, P[4][1]), (u - w, P[4][0] - s * 0.03, P[4][1])], c, (0, 0, 1))


def row(T, a, b, v, y, s=-1):
    n = int((b - a - 0.1) / 0.5); p = (b - a) / n
    for i in range(n):
        d = 0.95 + 0.1 * R.random(); seat(T, a + p * (i + 0.5), v, y, dim(SEAT, d), s)
    q.bar('metal', (a + 0.05, v + s * 0.12, y + 0.36), (b - 0.05, v + s * 0.12, y + 0.36), 0.05, 0.05, BLACK)
    for u in span(a + 0.3, b - 0.3, 1.5): q.box('metal', u - 0.02, u + 0.02, v + s * 0.10, v + s * 0.14, y, y + 0.36, BLACK, 'bt')


for a, b in BL:
    for i in range(ROWS):
        y, v0, v1 = yr(i), br(i), br(i + 1)
        if i == 0: t.face('concrete', [(a, v0, YF), (b, v0, YF), (b, v0, y), (a, v0, y)], CONCD, (0, -1, 0))
        for c0, c1 in zip(span(a, b, 4.5), span(a, b, 4.5)[1:]):
            t.face('concrete', [(c0, v0, y), (c1, v0, y), (c1, v1, y), (c0, v1, y)], dim(CONC, 0.92 + 0.1 * R.random()), (0, 0, 1))
            t.face('concrete', [(c0, v1, y), (c1, v1, y), (c1, v1, yr(i + 1) if i < ROWS - 1 else Y0 - 0.1), (c0, v1, yr(i + 1) if i < ROWS - 1 else Y0 - 0.1)], dim(CONCD, 0.95 + 0.1 * R.random()), (0, -1, 0))
        row(t, a, b, v0 - 0.06, y)
VF = br(ROWS); YB = yr(ROWS - 1)
for j, (a, b) in enumerate(AI):                                   # (the stairs: two treads to a row)
    if j == 5 or b - a < 0.6: continue
    for i in range(ROWS * 2):
        v0, v1 = EDGE - RUN / 2 * i, EDGE - RUN / 2 * (i + 1); y = YF - 0.12 - RISE / 2 * i
        t.face('concrete', [(a, v0, y), (b, v0, y), (b, v1, y), (a, v1, y)], dim(FLOOR, 1.04), (0, 0, 1)); y2 = y - RISE / 2 if i < 13 else Y0 - 0.1
        t.face('concrete', [(a, v1, y), (b, v1, y), (b, v1, y2), (a, v1, y2)], CONCD, (0, -1, 0)); q.box('paint', a + 0.02, b - 0.02, v1, v1 + 0.05, y, y + 0.006, 0xd8c98a, 'b')
    t.face('concrete', [(a, EDGE, YF), (b, EDGE, YF), (b, EDGE, YF - 0.12), (a, EDGE, YF - 0.12)], CONCD, (0, -1, 0))
    m = (a + b) / 2; rail(t, [(m, EDGE - 0.3, YF - 0.2), (m, VF + 0.3, YB)], 0.95, 2.6, STEEL, 0)
for u, s in ((-45.4, -1), (46.0, 1)):                             # (the sloping end walls with their railing)
    a, b = sorted((u, u + s * 0.3)); pr = [(EDGE + 0.2, YF + 0.35), (EDGE - 0.2, YF + 0.35), (VF - 0.15, YB + 0.42)]
    for uu, o in ((a, -1), (b, 1)):
        for (v0, y0), (v1, y1) in zip(pr, pr[1:]): t.face('concrete', [(uu, v0, Y0 - 0.2), (uu, v1, Y0 - 0.2), (uu, v1, y1), (uu, v0, y0)], CONC, (o, 0, 0))
    for (v0, y0), (v1, y1) in zip(pr, pr[1:]): t.face('concrete', [(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)], dim(CONC, 1.05), (0, 0, 1))
    t.face('concrete', [(a, VF - 0.15, Y0 - 0.2), (b, VF - 0.15, Y0 - 0.2), (b, VF - 0.15, YB + 0.42), (a, VF - 0.15, YB + 0.42)], CONC, (0, -1, 0))
    rail(t, [((a + b) / 2, v, y) for v, y in pr[1:]], 0.7, 1.6, STEEL, 1)
    S.wall(*( [W(u + s * 0.15, EDGE), W(u + s * 0.15, VF)]), top=YF + 1, both=True)
rail(t, [(-45.2, EDGE - 0.05, YF), (-45.2, 2.0, YF)], 1.05, 1.8, STEEL, 3)
# the players' tunnel: a ramp down out of the basement between two concrete walls, a railing round it above
a, b = TUN; VT = -5.0
for u0, u1 in ((13.7, 15.0), (18.0, 19.3)):                       # (a stair on each side of it, as the others)
    for i in range(ROWS * 2):
        v0, v1 = EDGE - RUN / 2 * i, EDGE - RUN / 2 * (i + 1); y = YF - 0.12 - RISE / 2 * i; y2 = y - RISE / 2 if i < 13 else Y0 - 0.1
        t.face('concrete', [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], dim(FLOOR, 1.04), (0, 0, 1)); t.face('concrete', [(u0, v1, y), (u1, v1, y), (u1, v1, y2), (u0, v1, y2)], CONCD, (0, -1, 0)); q.box('paint', u0 + 0.22, u1 - 0.02, v1, v1 + 0.05, y, y + 0.006, 0xd8c98a, 'b')
for u, s in ((a, 1), (b, -1)):
    w0, w1 = sorted((u, u - s * 0.22)); cbox(w0, w1, VF - 0.1, VT, Y0 - 0.1, YB + 1.0); t.face('concrete', [(u, VT, Y0 - 0.1), (u, EDGE, Y0 - 0.1), (u, EDGE, YF), (u, VT, YF)], dim(CONC, 0.8), (s, 0, 0)); cbox(w0, w1, VT, EDGE, YF - 1.4, YF + 0.1)
t.box('concrete', a - 0.2, b + 0.2, VT, VT + 0.25, 32.35, YF + 0.3, CONC, ''); t.face('concrete', [(a, VT, YF), (b, VT, YF), (b, EDGE, YF), (a, EDGE, YF)], FLOOR, (0, 0, 1)); t.face('concrete', [(a, VT, 32.35), (b, VT, 32.35), (b, EDGE, 32.35), (a, EDGE, 32.35)], dim(CONC, 0.55), (0, 0, -1), lit=True)
t.box('paint', a, b, -3.5, -3.4, Y0 - 0.1, 32.35, 0x6b6e75); t.box('paint', a + 0.35, b - 0.35, -3.56, -3.5, Y0, 32.1, 0x9aa0a6); t.box('paint', 16.47, 16.53, -3.6, -3.5, Y0, 32.1, BLACK)
t.face('concrete', [(a, VF - 0.1, g(16.5, VF) + 0.03), (b, VF - 0.1, g(16.5, VF) + 0.03), (b, -3.5, Y0 + 0.28), (a, -3.5, Y0 + 0.28)], dim(FLOOR, 0.9), (0, 0, 1))
rail(t, [(a - 0.1, VF, YB + 1.0), (a - 0.1, VT, YB + 1.0), (a - 0.1, VT, YF + 0.3), (b + 0.1, VT, YF + 0.3), (b + 0.1, VT, YB + 1.0), (b + 0.1, VF, YB + 1.0)], 0.9, 1.6, STEEL, 2)
S.solid(*W(16.5, (VF + EDGE) / 2 - 0.05), DEG, 1.75, (EDGE - VF) / 2, YF + 0.6)

# ---------------------------------------------------------------- the block of raw concrete, the upper seats on its top
C0, C1, V0, V1 = -45.0, -5.2, 2.0, 8.1
cbox(C0, C1, V1 - 0.3, V1, Y0 - 0.2, 38.0, skip='bnwt'); cbox(C0, C1, V0, V0 + 0.3, YF, 35.95, skip='bsw')
for u, s in ((C1, 1),):                                           # (its inner end follows the seats up)
    P = [(V0, YF), (V1, YF), (V1, 38.0), (V1 - 0.5, 38.0), (V0 + 0.1, 35.95), (V0, 35.95)]
    for tri in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)): t.face('concrete', [(u, *P[i]) for i in tri], dim(CONC, 0.97), (s, 0, 0))
t.box('concrete', C0, C1 + 1.25, 5.1, V1 + 0.02, 37.72, 38.0, dim(CONC, 1.02), '')                      # (the slab along its back reaches out over its end)
UR = 5
for i in range(UR):
    y, v0, v1 = 35.95 + 0.42 * i, V0 + 0.35 + 0.88 * i, V0 + 0.35 + 0.88 * (i + 1)
    for c0, c1 in zip(span(C0, C1, 5), span(C0, C1, 5)[1:]):
        t.face('concrete', [(c0, v0, y), (c1, v0, y), (c1, v1, y), (c0, v1, y)], dim(CONC, 0.92 + 0.1 * R.random()), (0, 0, 1)); t.face('concrete', [(c0, v1, y), (c1, v1, y), (c1, v1, y + 0.42), (c0, v1, y + 0.42)], dim(CONCD, 1.0), (0, -1, 0))
UA = [(-43.6, -43.6), (-34.6, -33.3), (-25.6, -24.3), (-16.6, -15.3), (-6.2, -6.2)]
for (p, a), (b, r) in zip(UA, UA[1:]):
    for i in range(UR): row(t, a, b, V0 + 0.35 + 0.88 * (i + 1) - 0.1, 35.95 + 0.42 * i)
for a, b in UA[1:-1]:
    for i in range(UR): t.box('concrete', a, b, V0 + 0.35 + 0.88 * i + 0.44, V0 + 0.35 + 0.88 * (i + 1), 35.95 + 0.42 * i, 36.16 + 0.42 * i, FLOOR, 'bs')
rail(t, [(C0 + 0.1, V0 + 0.15, 35.95), (C1 - 0.1, V0 + 0.15, 35.95)], 1.05, 2.2, STEEL, 4)
rail(t, [(C0 + 0.1, V1 - 0.15, 38.0), (C1 + 1.15, V1 - 0.15, 38.0), ], 1.05, 2.4, STEEL, 3); rail(t, [(C1 - 0.1, V0 + 0.15, 35.95), (C1 - 0.1, 5.0, 37.8)], 1.05, 1.6, STEEL, 3); rail(t, [(C1 + 1.15, V1 - 0.15, 38.0), (C1 + 1.15, 7.7, 38.0)], 1.05, 1, STEEL, 3); rail(t, [(C1 + 1.15, 6.3, 38.0), (C1 + 1.15, 5.2, 38.0), (C1 - 0.1, 5.2, 38.0)], 1.05, 1.4, STEEL, 3)
wall = lambda a, b, v: ((b, v), (a, v)) if v > 0 else ((a, v), (b, v))                                   # (a wall of the street's side, or of the pitch's: windows want its way round)
for a, b, n in ((-38.6, -35.2, 3), (-31.2, -27.8, 3), (-12.6, -9.2, 3)): window(t, *wall(a, b, V1 + 0.01), 33.9, 36.2, n)
for a, b in ((-26.8, -24.8), (-18.6, -17.0)): window(t, *wall(a, b, V1 + 0.01), 34.7, 36.0, 1)
t.box('paint', -8.4, -7.2, V1, V1 + 0.05, 34.5, 36.1, DARK, 'bn')                                        # (a louvred vent)
for i in range(9): q.box('metal', -8.34, -7.26, V1 + 0.05, V1 + 0.09, 34.58 + 0.165 * i, 34.66 + 0.165 * i, STEEL, '')
for a, b, y in ((-22.4, -20.1, 35.7), (-43.6, -42.4, 35.2)):                                             # (the doors on the bridges)
    t.box('paint', a, b, V1, V1 + 0.03, YF, y, 0x26272c, 'bn'); t.box('paint', a - 0.1, a, V1, V1 + 0.08, YF, y + 0.1, DARK, 'bn'); t.box('paint', b, b + 0.1, V1, V1 + 0.08, YF, y + 0.1, DARK, 'bn'); t.box('paint', a - 0.1, b + 0.1, V1, V1 + 0.08, y, y + 0.1, DARK, 'n')
for a, b, n in ((-17.8, -13.4, 4), (-11.6, -9.4, 2)): window(t, *wall(a, b, V0 - 0.01), 34.35, 35.25, n)
for a in (-40, -31, -22):                                          # (steel doors to the rooms under the upper seats)
    t.box('paint', a, a + 1.0, V0 - 0.03, V0, YF, 35.1, 0x7d8188, 'bs'); t.box('paint', a - 0.07, a + 1.07, V0 - 0.05, V0, 35.1, 35.17, DARK, 's'); q.box('metal', a + 0.85, a + 0.9, V0 - 0.09, V0 - 0.03, 34.0, 34.12, ZINC, '')
# the tower at its far end
cbox(-48.7, -45.0, 1.7, 8.1, Y0 - 0.2, 40.9); t.box('paint', -48.72, -48.7, 2.6, 3.9, YF, 35.3, 0x26272c, 'be'); q.box('metal', -48.8, -44.9, 1.6, 8.2, 40.9, 40.96, ZINC, 'b')
t.box('paint', -47.9, -46.4, 1.66, 1.7, YF, 35.5, 0x26272c, 'bs')

# the dark steel stair down from the upper seats
def flight(u0, y0, u1, y1, b0, b1):
    n = round((y0 - y1) / 0.18); d = (u1 - u0) / n
    for i in range(n): t.box('metal', u0 + d * i, u0 + d * (i + 1), b0, b1, y0 - (y0 - y1) * (i + 1) / n + 0.13, y0 - (y0 - y1) * (i + 1) / n + 0.18, STEEL, '')
    for v in (b0, b1): t.bar('paint', (u0, v, y0 - 0.1), (u1, v, y1 + 0.02), 0.06, 0.26, BLACK); rail(t, [(u0, v, y0), (u1, v, y1 + 0.05)], 1.0, 1.4, BLACK, 2)


flight(-3.95, 38.0, -1.1, 35.6, 6.4, 7.6); t.box('metal', -1.1, 0.2, 6.4, 7.6, 35.5, 35.6, STEEL, ''); rail(t, [(-1.1, 7.6, 35.6), (0.2, 7.6, 35.6)], 1.0, 1.3, BLACK, 2); rail(t, [(-1.1, 6.4, 35.6), (0.2, 6.4, 35.6)], 1.0, 1.3, BLACK, 2)
flight(0.2, 35.6, 3.3, YF, 6.4, 7.6)
for u in (-0.45,):
    for v in (6.5, 7.5): t.box('paint', u - 0.05, u + 0.05, v - 0.05, v + 0.05, YF, 35.5, BLACK, 'b')
S.solid(*W(0.1, 7.0), DEG, 3.4, 0.7, 36.5)

# ---------------------------------------------------------------- the box of dark plates, its glazed ground floor
D0, D1, E0, E1, YU, YT = 18.9, 46.0, -1.4, 8.2, 36.2, 40.05
def plates(a, b, axis, at, s, y0, y1, holes=(), w=2.45, h=1.28):
    """Fibre cement plates on a wall with a dark joint between them. axis 'u': along u at b = at, looking to s; 'b': along b at u = at. holes: windows left open (from, to, y, y)."""
    n = max(1, round((b - a) / w)); m = max(1, round((y1 - y0) / h)); j = 0.011
    for i in range(n):
        for r in range(m):
            p, e, l, o = a + (b - a) * i / n + j, a + (b - a) * (i + 1) / n - j, y0 + (y1 - y0) * r / m + j, y0 + (y1 - y0) * (r + 1) / m - j; c = dim(PLATE, 0.93 + 0.13 * R.random())
            cells = [(p, e, l, o)]
            for x0, x1, h0, h1 in holes:
                out = []
                for q0, q1, z0, z1 in cells:
                    if q1 <= x0 or q0 >= x1 or z1 <= h0 or z0 >= h1: out.append((q0, q1, z0, z1)); continue
                    if q0 < x0: out.append((q0, x0, z0, z1))
                    if q1 > x1: out.append((x1, q1, z0, z1))
                    lo, hi = max(q0, x0), min(q1, x1)
                    if z0 < h0: out.append((lo, hi, z0, h0))
                    if z1 > h1: out.append((lo, hi, h1, z1))
                cells = out
            for q0, q1, z0, z1 in cells:
                if q1 - q0 < 0.03 or z1 - z0 < 0.03: continue
                P = [(q0, z0), (q1, z0), (q1, z1), (q0, z1)]; t.face('paint', [(x, at + s * 0.03, y) if axis == 'u' else (at + s * 0.03, x, y) for x, y in P], c, (0, s, 0) if axis == 'u' else (s, 0, 0))
for a, b, x, at, s in ((D0, D1, 'u', E0, -1), (D0, D1, 'u', E1, 1), (E0, E1, 'b', D0, -1), (E0, E1, 'b', D1, 1)):          # (the dark wall that shows in the joints)
    P = [(a, YU), (b, YU), (b, YT), (a, YT)]; t.face('paint', [(p, at, y) if x == 'u' else (at, p, y) for p, y in P], 0x1c1d21, (0, s, 0) if x == 'u' else (s, 0, 0), lit=True)
RB = (D0 + 0.05, 44.6, 37.45, 38.95)
plates(D0, D1, 'u', E0, -1, YU, YT, [RB]); plates(D0, D1, 'u', E1, 1, YU, YT, [(39.6, 42.4, 36.9, 39.2)]); plates(E0, E1, 'b', D0, -1, YU, YT, [(E0, 0.6, 37.45, 38.95)]); plates(E0, E1, 'b', D1, 1, YU, YT)
window(t, (D0, E0 - 0.02), (44.6, E0 - 0.02), 37.45, 38.95, 17, sill=False, cross=0.72); window(t, (D0 - 0.02, 0.6), (D0 - 0.02, E0), 37.45, 38.95, 2, sill=False, cross=0.72); window(t, *wall(39.6, 42.4, E1 + 0.02), 36.9, 39.2, 2)
t.box('metal', D0 - 0.06, D1 + 0.06, E0 - 0.06, E1 + 0.06, YT, YT + 0.06, PLATED, '')
for a, b in zip(span(D0, D1, 4.5), span(D0, D1, 4.5)[1:]): t.face('panels', [(a, E0, YU), (b, E0, YU), (b, E1, YU), (a, E1, YU)], 0x8d8f94, (0, 0, -1), lit=True)
for u in span(20.4, 24.0, 1.8):
    for v in (1.0, 3.6, 6.2): q.box('lamp', u - 0.09, u + 0.09, v - 0.09, v + 0.09, YU - 0.02, YU - 0.002, 0xffe6bd, lit=True, skip='t')
H0 = 24.6                                                         # (the ground floor: rooms from here to the end)
for (p, r), v, n in ((((H0, 0.0), (45.8, 0.0)), 0.0, 9),):
    cbox(H0, 45.8, 0.02, 0.3, YF, YU, 0x8d8f95, skip='bst'); L = 45.8 - H0
    for a, b, kind in ((25.0, 27.4, 'door'), (28.0, 33.4, 'glass'), (34.0, 39.4, 'glass'), (40.0, 42.0, 'door'), (42.4, 45.4, 'glass')): window(t, (a, 0.0), (b, 0.0), YF + (0.02 if kind == 'door' else 0.75), 35.75, 2 if kind == 'door' else 4, sill=kind != 'door', frame=WHITE if kind == 'glass' else 0x74777d)
cbox(H0, 45.8, 7.75, 7.95, Y0, YU, 0x8d8f95, skip='bnt'); cbox(H0, H0 + 0.2, 0.3, 7.75, YF, YU, 0x8d8f95, skip='bet'); cbox(45.7, 45.9, -0.2, 7.95, Y0 - 0.2, YU, CONC, skip='bwt')
for a, b in ((31.8, 38.2), (39.2, 43.4)): window(t, *wall(a, b, 7.97), 33.7, 35.75, 5 if b - a > 5 else 3)
t.box('paint', H0 - 0.04, H0, 3.2, 5.4, YF, 35.4, 0x26272c, 'be'); t.box('paint', H0 - 0.08, H0 - 0.04, 4.26, 4.34, YF, 35.4, ZINC, 'be')
letters(t, (28.6, E1), (19.6, E1), 36.55, 'TAMME STAADION', 0.52, 0xf4f3ee, 0.06, space=1.25)
# the outside stair on its gable, down into the bank
for i in range(17):
    y = YF + 3.2 - 0.188 * i; v = -4.2 + 0.0 + 0.3 * i
    t.box('metal', 46.12, 47.3, v, v + 0.3, y - 0.05, y, STEEL, '')
for u in (46.12, 47.3): t.bar('paint', (u, -4.2, YF + 3.1), (u, 0.9, YF - 0.05), 0.06, 0.24, BLACK); rail(t, [(u, -4.2, YF + 3.2), (u, 0.9, YF)], 1.0, 1.3, BLACK, 2)
t.box('metal', 46.0, 47.3, -5.6, -4.2, YF + 3.15, YF + 3.22, STEEL, ''); rail(t, [(46.1, -5.6, YF + 3.2), (47.3, -5.6, YF + 3.2), (47.3, -4.2, YF + 3.2)], 1.0, 1.3, BLACK, 2)
for u in (46.15, 47.25): t.box('paint', u - 0.05, u + 0.05, -5.55, -5.45, g(47, -5.5) - 0.2, YF + 3.15, BLACK, 'b')
S.solid(*W(46.7, -2.4), DEG, 0.75, 3.3, 36)

# ---------------------------------------------------------------- the basement behind, its windows in the moat; the bridges and the yard
cbox(H0, 45.8, 7.75, 8.1, Y0 - 0.2, YF, skip='bnt')
for a, b in ((-42.6, -40.2), (-37.6, -33.2), (-30.8, -26.4), (-16.8, -12.6), (-11.4, -7.2)): window(t, *wall(a, b, V1 + 0.01), 31.35, 32.55, 3 if b - a > 3 else 2)
for a, b in ((30.6, 35.0), (37.2, 43.0)): window(t, *wall(a, b, 8.11), 31.35, 32.55, 4)
for u, s in ((-6.0, -1), (27.2, 1)): cbox(*sorted((u, u - s * 0.3)), 8.0, 12.4, Y0 - 0.1, YF + 0.02, skip='b')           # (the walls that hold the yard's bank up)
cbox(27.2, 27.21, 7.9, 8.1, Y0, YF, joint=False)
yard = lambda u, b: YF if b < 8.6 else max(g(u, b) + 0.03, YF - (b - 8.6) * 0.16) if b < 13 else g(u, b) + 0.03
from tammekit import lay, tris                                    # noqa: E402
for c in tris([(-6, 8.4), (27.2, 8.4), (27.2, 13.6), (-6, 13.6)], 2.2): t.face('tarmac', [(*p, yard(*p) if p[1] < 13.5 else g(*p) - 0.03) for p in c], 0xa9a59f, (0, 0, 1), lit=True)
for a, b, v0, v1 in ((-22.6, -19.9, 8.1, 12.6), (-51.2, -48.7, -2.5, 11.0)):                             # (the two bridges over the moat)
    t.box('concrete', a, b, v0, v1, YF - 0.28, YF, CONC, '' if v0 < 0 else 'n')
    for u in (a + 0.06, b - 0.06): rail(t, [(u, v0 + 0.1, YF), (u, v1 - 0.1, YF)] if u < b - 1 or v0 > 0 else [(u, 8.2, YF), (u, v1 - 0.1, YF)], 1.05, 1.5, STEEL, 4)
    y1 = g((a + b) / 2, v1 + 2.2); t.face('concrete', [(a, v1, YF), (b, v1, YF), (b, v1 + 2.2, y1 + 0.02), (a, v1 + 2.2, y1 + 0.02)], FLOOR, (0, 0, 1))
    S.slab([W(a, v0), W(b, v0), W(b, v1), W(a, v1)], YF); S.slab([W(a, v1), W(b, v1), W(b, v1 + 2.4), W(a, v1 + 2.4)], [(*W(a, v1), YF), (*W(b, v1), YF), (*W(a, v1 + 2.2), y1)])
    if v0 > 0:
        for s, u in ((-1, a), (1, b)): S.wall(*([W(u, v0), W(u, v1)] if s > 0 else [W(u, v1), W(u, v0)]), top=YF + 1.05, both=True)
        S.wall(W(b, v0 + 0.05), W(a, v0 + 0.05), top=36, both=True)
t.box('concrete', -48.7, -45.2, -2.5, 1.7, YF - 0.28, YF, CONC, ''); rail(t, [(-51.1, -2.4, YF), (-45.3, -2.4, YF)], 1.05, 1.5, STEEL, 4); t.box('concrete', -48.9, -48.5, -2.3, -1.9, Y0 - 0.2, YF - 0.28, CONCD, 'bt'); t.box('concrete', -51.0, -50.6, -2.3, -1.9, g(-51, -2) - 0.2, YF - 0.28, CONCD, 'bt'); t.box('concrete', -51.0, -50.6, 3.6, 4.0, g(-51, 4) - 0.2, YF - 0.28, CONCD, 'bt')
S.slab([W(-48.8, -2.5), W(-45, -2.5), W(-45, 1.7), W(-48.8, 1.7)], YF); S.wall(W(-51.2, -2.5), W(-45.4, -2.5), top=YF + 1.05, both=True); S.wall(W(-51.2, 11), W(-51.2, -2.5), top=YF + 1.05, both=True); S.wall(W(-48.7, 8.1), W(-48.7, 11.0), top=YF + 1.05, both=True)

# ---- the row of black bars along Kungla street, the two gates with their piers
FW = 20.2; line = lambda u: FW + 0.0 * u
gate = [(6.4, 10.4), (14.4, 18.4)]
P = [(-150, 0), (6.0, 0), (10.8, 0), (14.0, 0), (18.8, 0), (36.0, 0)]
barbay = lambda p, r, y, z, h: S.plan.setdefault('bays', []).append([round(v, 2) for v in (*W(*p), *W(*r), y, z, h)] + [55, 0.15])
tb = lambda pts: barfence(t, pts, 1.9, BLACK, 2.6, g, lambda p, r, y, z, h: barbay(p, r, y, z, h))
for a, b in ((-60, 5.7), (11.1, 13.7), (19.1, 34)): tb([(a, FW), (b, FW)])
for a, b in gate:
    for u in (a - 0.35, b + 0.35):
        y = g(u, FW); t.box('concrete', u - 0.28, u + 0.28, FW - 0.28, FW + 0.28, y - 0.2, y + 2.1, dim(CONC, 1.08)); t.box('concrete', u - 0.33, u + 0.33, FW - 0.33, FW + 0.33, y + 2.1, y + 2.18, CONC, ''); S.post(*W(u, FW), 0.36, y + 2.1)
    for u, s in ((a, 1), (b, -1)):                                # (its two leaves stand open, folded in towards the yard)
        y = g(u, FW - 1); L = 1.95
        for p in (0.03, L): t.box('paint', u - 0.03, u + 0.03, FW - p - 0.03, FW - p + 0.03, y + 0.08, y + 1.95, BLACK, '')
        for h in (0.12, 1.75): t.bar('paint', (u, FW - 0.03, y + h), (u, FW - L, y + h), 0.045, 0.05, BLACK)
        t.bar('metal', (u, FW - 0.05, y + 0.15), (u, FW - L, y + 1.72), 0.04, 0.04, BLACK); sheet(t, 'bars', (u, FW - 0.05), (u, FW - L), y + 0.12, y + 1.95, BLACK)
        barbay((u, FW), (u, FW - L), y, y, 1.9)
# lamps on tall thin masts before the stand, the WC's sign, a bin and a cycle rack in the yard
for u, v in ((-34.0, 11.8), (-8.2, 13.6), (27.4, 13.6)):
    y = g(u, v); t.tube('paint', [(u, v, y - 0.2), (u, v, y + 8.0)], 0.06, ZINC, 8); t.lathe('paint', u, v, [(0.12, y - 0.1), (0.12, y + 0.5), (0.06, y + 0.55)], ZINC, 8, False); t.lathe('paint', u, v, [(0.05, y + 8.0), (0.24, y + 8.05), (0.27, y + 8.16), (0.1, y + 8.3)], STEEL, 10); t.lathe('lamp', u, v, [(0.2, y + 8.02), (0.23, y + 8.05)], 0xffe9c4, 10, False); S.post(*W(u, v), 0.1, y + 8)
u, v = -10.6, 14.2; y = g(u, v); t.tube('metal', [(u, v, y - 0.1), (u, v, y + 2.3)], 0.035, ZINC, 6); t.box('paint', u - 0.3, u + 0.3, v + 0.03, v + 0.06, y + 1.75, y + 2.25, WHITE, ''); letters(t, (u + 0.2, v + 0.06), (u - 0.3, v + 0.06), y + 1.9, 'WC', 0.2, 0x34353c, 0.01)
for u, v in ((23.4, 7.2), (-3.4, 2.9)): t.lathe('paint', u, v, [(0.2, YF), (0.22, YF + 0.8), (0.24, YF + 0.86), (0.2, YF + 0.86)], 0x46494f, 10); S.post(*W(u, v), 0.24, YF + 0.86)
for i in range(6): t.tube('metal', [(20.0 + i * 0.75, 6.0, YF), (20.0 + i * 0.75, 6.0, YF + 0.75), (20.0 + i * 0.75, 6.75, YF + 0.75), (20.0 + i * 0.75, 6.75, YF)], 0.024, ZINC, 6)
S.solid(*W(21.9, 6.4), DEG, 2.1, 0.5, YF + 0.8)
# the marks painted before the gates (white and yellow bars)
from tammekit import tris as _t                                   # noqa: E402,F401
for a, b in ((7.3, 9.7), (15.3, 17.7)):
    for i in range(6):
        v = FW - 5.4 + i * 0.95; t.face('line', [(a, v, g(a, v) + 0.045), (b, v, g(b, v) + 0.045), (b, v + 0.45, g(b, v + 0.45) + 0.045), (a, v + 0.45, g(a, v + 0.45) + 0.045)], 0xe9e6dc, (0, 0, 1), lit=True)

# ---------------------------------------------------------------- what a car meets
S.house(2820, *W(0, 0), hide=True, r=60, reach=60); S.free(*W(0, 0), DEG, 52, 12)
S.slab([W(-45.2, EDGE), W(46, EDGE), W(46, 0.02), W(-45.2, 0.02)], YF); S.slab([W(-45.2, 0), W(-5.2, 0), W(-5.2, 2.0), W(-45.2, 2.0)], YF); S.slab([W(-5.2, 0), W(24.6, 0), W(24.6, 8.6), W(-5.2, 8.6)], YF)
S.slab([W(-6, 8.6), W(27.2, 8.6), W(27.2, 14.0), W(-6, 14.0)], [(*W(-6, 8.6), YF), (*W(27.2, 8.6), YF), (*W(-6, 14.0), YF - 5.4 * 0.16)])
for a, b in ((-45.2, 13.7), (19.3, 46.0)):                        # (over the seats' tops: whoever dares goes down to the track)
    S.slab([W(a, EDGE), W(b, EDGE), W(b, VF), W(a, VF)], [(*W(a, EDGE), YF - 0.02), (*W(b, EDGE), YF - 0.02), (*W(a, VF), YB + 0.3)])
S.wall(W(46, VF - 0.05), W(-45.4, VF - 0.05), top=YB + 0.35)
S.solid(*W((C0 + C1) / 2, (V0 + V1) / 2), DEG, (C1 - C0) / 2, (V1 - V0) / 2, 41); S.solid(*W(-46.85, 4.9), DEG, 1.85, 3.2, 41); S.solid(*W((H0 + 45.9) / 2, 4.0), DEG, (45.9 - H0) / 2, 4.05, 40)
S.wall(W(-6.0, 12.4), W(-6.0, 8.1), top=YF + 0.9, both=True); S.wall(W(27.2, 8.1), W(27.2, 12.4), top=YF + 0.9, both=True); rail(t, [(-5.9, 8.2, YF), (-5.9, 12.4, YF - 0.6)], 1.05, 1.5, STEEL, 4); rail(t, [(27.1, 8.2, YF), (27.1, 12.4, YF - 0.6)], 1.05, 1.5, STEEL, 4)
S.clear(W(-60, -12), W(52, -12), W(52, 21), W(-60, 21))

if __name__ == '__main__':
    import time; T0 = time.time()
    k.shade(2.2, 26, 0.62, others=[f]); f.shade(0.5, 8, 0.4, others=[k]); print('shade', round(time.time() - T0), 's')
    S.save(dict(main=k, fine=f))
