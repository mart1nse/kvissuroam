"""The House of the Blackheads (Melngalvju nams, 1334, 1999) and the Schwab house beside it on Riga's Town Hall Square: the great stepped gable in red brick
and pale stone with its clock, statues and gilded vanes, the low forecourt with the portal's two painted figures, both long sides and the roofs.

Measured on the city's 3D model (GEO RIGA, CC BY 4.0) and the laser flight, its ornament read off street photographs drawn square on (none kept here).
s runs along each front from its left end as the street sees it, y is the height over the sea; the square lies at 5.4.
"""
import math

import bpy                                                       # noqa: F401

import figurines as fg
from flatwork import *                                           # noqa: F401,F403
from riga import *                                               # noqa: F401,F403
from riga import M, Site
import parts

parts.hold(0.42); G0 = 5.38
S = Site('melngalvji', (503, 491), 5.4); k, f = Kit(5.4, 3), Kit(5.4, 5); T = S.turn(k, (503, 491), 0, f); t = T.small()
BRICK, BRICK2, DARK, STONE_, SHADE = 0xb0533e, 0xa04838, 0x84392f, 0xe6e2d8, 0xcfcac0
BLUE, GILT, FRAME, TILE, SLATE, PLINTH, LEAD, BLACK, DOOR = 0x2c5ea8, 0xf0c04c, 0x5a3327, 0xa2553f, 0x8a94a3, 0x7d7c80, 0x6a7078, 0x26262c, 0x6e2f25
ground = lambda *a: G0

A, B = (505.07, 481.87), (485.61, 489.56); C = 9.2                # (the gable's plane, and its middle)
F = T.front(S.uv(A), S.uv(B), 15.45, G0 - 0.6, BRICK, part='brick', proud=0.0, seed=4); q = twin(F, f); N = F.dirs()[0]; IN = (-N[0], -N[1])
W3 = lambda s, d: (A[0] + F.d[0] * s - F.n[0] * d, A[1] + F.d[1] * s - F.n[1] * d)          # (a point of the map s along the gable and d behind it)
both = lambda g: [g, mirror(g, C)]
up = lambda y: 30.3 + (y - 30.3) * 1.07

# ------------------------------------------------------------------ the gable's outline, right half (mirrored about its middle)
R = [(9.2, up(33.2)), (9.75, up(33.05)), (10.25, up(32.85)), (10.1, up(32.5)), (10.05, up(32.15)), (10.2, up(31.9)), (10.42, up(31.65)), (10.45, up(31.35)), (10.62, up(31.32)), (10.72, up(31.05)), (10.9, up(30.98)),
     (11.02, up(31.16)), (11.25, up(31.2)), (11.45, up(31.05)), (11.55, up(30.84)), (12.0, up(30.84)), (12.2, up(30.95)), (12.45, up(30.86)), (12.7, up(30.58)), (13.0, up(30.46)), (13.35, 30.45), (13.4, 30.3),
     (14.62, 30.25), (14.4, 29.95), (14.4, 29.4), (14.56, 29.35), (14.55, 28.35), (14.74, 28.24), (14.88, 27.97), (15.05, 27.8), (15.68, 27.84), (15.5, 27.5), (15.45, 27.22), (15.7, 27.18), (15.92, 26.95),
     (16.0, 26.6), (15.95, 26.28), (16.12, 26.18), (16.33, 25.95), (16.27, 25.66), (16.45, 25.5), (16.56, 25.18), (16.42, 24.86), (16.36, 24.68), (16.56, 24.55), (16.66, 24.2), (16.76, 23.85), (16.95, 23.56),
     (17.75, 23.52), (17.55, 23.25), (17.55, 22.7), (17.68, 22.6), (17.68, 21.85), (17.95, 21.78), (18.16, 21.52), (18.8, 21.45), (18.62, 21.08), (18.48, 20.84), (18.8, 20.64), (19.0, 20.3), (19.03, 19.92),
     (18.95, 19.52), (19.15, 19.47), (19.38, 19.25), (19.25, 18.98), (19.45, 18.66), (19.68, 18.36), (19.7, 18.08), (19.54, 17.88), (19.55, 17.74), (19.74, 17.55), (19.86, 17.2), (19.95, 16.92), (20.7, 16.92),
     (20.88, 16.62), (20.95, 16.4), (20.92, 15.5)]
HALF = [(C, 15.5), *R]; GABLE = Polygon([*[(2 * C - s, y) for s, y in R[::-1]], *R[1:]]).buffer(0)
GABLE = GABLE.intersection(rect(-2.55, 15.4, 21, 40))

# the wall under it, down to the front house's roof (behind that house the hall's own arches stand), and its four round-headed windows
LOW = rect(0.0, G0 - 0.6, 20.92, 15.5).difference(rect(2.95, G0 - 1, 20.1, 9.95)); WINS = [3.75, 7.2, 10.65, 14.1]
tall = [(5.68, 1.95), (8.1, 2.0), (10.5, 2.0), (12.85, 1.9)]; side = [3.25, 15.15]
NICHE = [lancet(m, w, 15.6, 27.15, 28.42) for m, w in tall] + [lancet(m, 2.0, 15.6, 20.95, 22.15) for m in side]
hole = join(*NICHE, *[arched(m, 1.95, 10.5, 13.1, 14.12) for m in WINS])
fill(F, 'brick', join(GABLE, LOW).difference(hole), 0.0, BRICK, 1.7, lift=0.05)
for g in NICHE:                                                  # (a stepped edge of dark moulded brick, the field behind it)
    m = g.centroid.x; g2 = g.buffer(-0.14, join_style='mitre'); g3 = g.buffer(-0.27, join_style='mitre')
    rim(F, 'brick', g, -0.12, 0.0, DARK, True); fill(F, 'brick', g.difference(g2), -0.12, DARK); rim(F, 'brick', g2, -0.24, -0.12, DARK, True); fill(F, 'brick', g2.difference(g3), -0.24, DARK); rim(F, 'brick', g3, -0.4, -0.24, DARK, True)
    fill(F, 'brick', g3, -0.4, BRICK2, 1.6)
    # white tracery: an arch of two lights that meet in a drop, its shafts down to the sill
    x0, _, x1, top = g3.bounds; w = x1 - x0 - 0.06; sp = top - 1.12; m = (x0 + x1) / 2; o = lancet(m, w, 15.62, sp, top - 0.03); i = lancet(m, w - 0.2, 15.0, sp - 0.02, top - 0.2)
    long_ = top < 25; L = lancet(m - w / 4 + 0.01, w / 2 - 0.13, 15.0, sp - 0.55, sp + 0.2, 4); L = join(L, mirror(L, m))
    eye = Polygon([(m, sp + 0.92), (m + 0.21, sp + 0.45), (m, sp - 0.08), (m - 0.21, sp + 0.45)]).buffer(0.03, quad_segs=1)
    head = i.intersection(rect(x0, sp - 0.45, x1, top)).difference(join(L, eye)); shaft = rect(m - 0.05, 16.95 if long_ else sp - 0.75, m + 0.05, sp - 0.3)
    drop = Polygon([(m - 0.09, sp - 0.4), (m + 0.09, sp - 0.4), (m + 0.07, sp - 0.72), (m, sp - 0.92), (m - 0.07, sp - 0.72)])
    tr = join(o.difference(i), head, shaft if long_ else drop).simplify(0.012); plate(F, 'plaster', tr, -0.4, -0.3, STONE_, fine=q)
    F.box('plaster', x0 + 0.06, x1 - 0.06, -0.4, -0.31, 16.78, 16.92, SHADE, '')

for m in WINS:                                                   # (the great hall's windows: brown frames, a white arch with its keystone)
    g = arched(m, 1.95, 10.5, 13.1, 14.12); rim(F, 'brick', g, -0.32, 0.0, BRICK2, True); fill(F, 'glass', g, -0.32, 0x4b5768)
    bars = join(g.difference(g.buffer(-0.09)), rect(m - 0.05, 10.5, m + 0.05, 14.1), rect(m - 0.98, 12.95, m + 0.98, 13.07), *[strip([(m + e * 0.45 - 0.42, 13.02), (m + e * 0.45, 13.5), (m + e * 0.45 + 0.42, 13.02)], 0.05) for e in (-1, 1)]).intersection(g)
    plate(F, 'wood', bars, -0.32, -0.25, FRAME, fine=q); thin = join(*[rect(m - 0.95 + 0.32 * i, 10.5, m - 0.92 + 0.32 * i, 12.95) for i in range(1, 6)], *[rect(m - 0.95, 10.5 + 0.62 * i, m + 0.95, 10.53 + 0.62 * i) for i in range(1, 4)]).intersection(g); fill(q, 'wood', thin, -0.28, FRAME)
    a = arched(m, 2.5, 13.0, 13.1, 14.42); plate(F, 'plaster', a.difference(arched(m, 1.95, 12, 13.1, 14.12)), 0.0, 0.1, STONE_, fine=q); plate(F, 'plaster', Polygon([(m - 0.14, 14.0), (m + 0.14, 14.0), (m + 0.2, 14.62), (m - 0.2, 14.62)]), 0.0, 0.17, STONE_, fine=q)
    for e in (-1, 1): F.box('plaster', m + e * 1.13 - 0.16, m + e * 1.13 + 0.16, 0, 0.09, 12.8, 13.02, STONE_, ''); F.box('plaster', m + e * 1.12 - 0.13, m + e * 1.12 + 0.13, 0, 0.05, 10.5, 12.8, STONE_, '')
    F.box('plaster', m - 1.3, m + 1.3, 0, 0.14, 10.32, 10.5, STONE_, '')
for i, (s0, s1) in enumerate(zip([2.0, 5.0, 8.5, 11.95], [2.4, 5.95, 9.35, 12.85])):                          # (diamonds in darker brick between them)
    m = (s0 + s1) / 2
    for y in (11.2, 12.0, 12.8): fill(q, 'brick', Polygon([(m - 0.34, y), (m, y - 0.36), (m + 0.34, y), (m, y + 0.36)]).difference(Polygon([(m - 0.2, y), (m, y - 0.21), (m + 0.2, y), (m, y + 0.21)])), 0.006, DARK)

# the stone strips: up the right side long and short, and at the corner
for s0, d in ((17.45, -1), (2 * C - 17.45, 1)):
    for i in range(14):
        y0, a = 15.75 + 0.5 * i, 1.0 if i % 2 == 0 else 0.68
        if s0 < 9 and y0 < 15.7: continue
        F.box('plaster', s0, s0 + d * a, 0, 0.07, y0 + 0.012, y0 + 0.488, STONE_, 'b' if i % 2 else '')
F.box('plaster', 16.2, 17.5, 0, 0.05, 9.3, 14.75, STONE_, 'b'); [q.box('plaster', 16.18, 17.52, 0.05, 0.062, 9.3 + 0.55 * i, 9.32 + 0.55 * i, dim(STONE_, 0.75), 'blr') for i in range(1, 10)]
F.quoins(20.92, -1, 9.3, 15.4, STONE_, w=1.0, h=0.55, p=0.06)

# ------------------------------------------------------------------ belts and cornices
def cornice(s0, s1, y, h, p, col=STONE_, ends=True): F.mould(s0, s1, y, [(0.0, 0), (p * 0.25, h * 0.1), (p * 0.3, h * 0.35), (p * 0.75, h * 0.55), (p * 0.78, h * 0.72), (p, h * 0.85), (p, h), (0.0, h + 0.05)], col, 'plaster', ends)


def belt(s0, s1, y0, y1, lines, h, field=BLUE, a=None, b=None):
    """A blue band with gilded letters in it."""
    a, b = a if a is not None else s0, b if b is not None else s1; F.box('plaster', s0, s1, 0, 0.1, y0 - 0.1, y1 + 0.1, STONE_, ''); F.box('paint', a, b, 0.1, 0.115, y0, y1, field, 'lrtb')
    for i, (m, tx, z) in enumerate(lines): letters(q, m, z, tx, h, GILT, 0.127)


cornice(3.72, 14.68, 30.0, 0.32, 0.42); belt(4.0, 14.4, 29.52, 29.94, [(6.9, 'ANNO 1334', 29.6), (12.1, 'RENOV. ANNO 1999', 29.6)], 0.25, a=4.45, b=13.98)
for s0, s1, tx in ((0.62, 4.02, ('SOLL ICH EINMAL FALLEN NIEDER,', 'SO ERRICHTET MICH DOCH WIEDER!')), (14.38, 17.6, ('JA MAN KĀDREIZ SAGRŪT BŪS,', 'MANI ATKAL CELIET JŪS!'))): cornice(s0 - 0.05, s1 + 0.12, 23.2, 0.32, 0.34); belt(s0, s1, 22.62, 23.16, [((s0 + s1) / 2 + 0.05, tx[0], 22.94), ((s0 + s1) / 2 + 0.05, tx[1], 22.7)], 0.115, a=s0 + 0.55, b=s1 - 0.45)
cornice(0.0, 21.05, 15.32, 0.36, 0.4); F.box('plaster', 0.0, 20.95, 0, 0.09, 14.62, 14.74, STONE_, ''); F.box('paint', 0.3, 17.45, 0.0, 0.05, 14.74, 15.32, BLUE, 'lrtb'); F.box('plaster', 17.45, 20.92, 0, 0.06, 14.74, 15.32, STONE_, 'b')
letters(q, 9.6, 15.06, 'MELNGALVJU NAMS TIKA SAGRAUTS 1941. GADĀ.', 0.17, GILT, 0.062); letters(q, 9.6, 14.81, 'PILSĒTAS ASTOŅSIMTGADEI PAR GODU NAMU UZ VECAJIEM PAMATIEM NO JAUNA UZCĒLA RĪGAS PILSĒTA.', 0.17, GILT, 0.062)
cornice(17.3, 21.0, 16.18, 0.26, 0.26); [plate(F, 'plaster', Polygon([(s - 0.13, 15.97), (s, 15.84), (s + 0.13, 15.97), (s, 16.1)]), 0, 0.09, STONE_, fine=q) for s in (17.75, 20.62)]

# ------------------------------------------------------------------ the scrollwork along its edges: white stone lying on the brick
P_ = [strip([(14.45, 29.35), (14.45, 28.3)], 0.22, 1), strip([(14.42, 28.3), (14.62, 28.2), (14.78, 27.97), (14.95, 27.78), (15.2, 27.72), (15.45, 27.75)], 0.17), Polygon([(15.1, 27.6), (15.2, 27.45), (15.5, 27.45), (15.68, 27.84), (15.05, 27.84)]), rect(15.22, 27.1, 15.45, 27.5),
      disc(15.22, 26.92, 0.31), rect(14.28, 26.8, 15.0, 26.96), rect(14.28, 26.68, 14.42, 27.08), rect(14.6, 26.72, 14.72, 27.04), strip([(15.3, 27.14), (15.62, 27.1), (15.84, 26.88), (15.9, 26.6), (15.82, 26.3), (15.62, 26.06), (15.36, 25.94)], 0.18),
      strip([(15.26, 26.4), (15.38, 26.18), (15.6, 26.06)], 0.13), disc(16.1, 25.95, 0.23), strip([(15.32, 25.84), (15.8, 25.86), (16.12, 25.7), (16.38, 25.42), (16.46, 25.16), (16.3, 24.92)], 0.19), disc(16.2, 25.16, 0.25), rect(14.55, 25.12, 16.0, 25.24),
      rect(15.14, 24.3, 15.31, 25.2), Polygon([(15.0, 24.2), (15.22, 23.92), (15.44, 24.2), (15.22, 24.48)]), strip([(14.78, 23.55), (14.93, 23.83), (15.22, 23.97), (15.5, 23.83), (15.68, 23.55)], 0.15),
      strip([(14.28, 25.8), (14.48, 25.62), (14.7, 25.6), (14.7, 25.18), (14.7, 24.74), (14.5, 24.7), (14.3, 24.5)], 0.17, 1), disc(16.1, 24.38, 0.29), strip([(16.15, 24.62), (16.42, 24.55), (16.53, 24.25), (16.6, 23.9), (16.82, 23.6)], 0.17),
      # (the lower flank)
      strip([(17.56, 22.65), (17.56, 21.75)], 0.22, 1), strip([(17.5, 21.76), (17.86, 21.7), (18.08, 21.46), (18.32, 21.36)], 0.15), Polygon([(18.1, 21.45), (18.25, 21.05), (18.56, 21.05), (18.8, 21.45)]), rect(18.28, 20.75, 18.48, 21.1), disc(18.24, 20.56, 0.2),
      strip([(18.3, 20.75), (18.66, 20.6), (18.88, 20.3), (18.92, 19.98), (18.8, 19.66), (18.55, 19.5), (18.34, 19.52)], 0.15), disc(18.36, 19.7, 0.17), strip([(18.28, 19.18), (18.6, 19.25), (18.95, 19.25)], 0.17), disc(19.13, 19.24, 0.24),
      strip([(18.78, 19.12), (18.98, 18.82), (19.3, 18.62), (19.55, 18.38), (19.6, 18.12), (19.45, 17.9)], 0.17), disc(19.3, 18.14, 0.25), disc(19.3, 17.45, 0.29), strip([(19.42, 17.74), (19.62, 17.58), (19.74, 17.28), (19.83, 16.9), (19.98, 16.6), (20.2, 16.5)], 0.17),
      rect(19.95, 16.45, 20.7, 16.92), disc(20.68, 16.63, 0.2)]
# (the crown over the upper cornice)
Y = lambda pts: [(s, up(y)) for s, y in pts]
P_ += [Polygon(Y([(12.0, 30.75), (12.15, 30.93), (12.4, 30.9), (12.65, 30.62), (12.95, 30.47), (13.36, 30.44), (13.36, 30.3), (12.7, 30.3), (12.5, 30.42), (12.2, 30.42), (12.02, 30.55)])), strip(Y([(10.55, 31.28), (10.66, 31.02), (10.86, 30.96), (11.02, 31.08), (11.22, 31.12), (11.4, 31.0), (11.5, 30.8), (12.0, 30.78)]), 0.16),
       strip(Y([(10.35, 31.3), (10.34, 30.95), (10.12, 30.72), (9.95, 30.35)]), 0.15), strip(Y([(10.36, 30.95), (10.55, 30.7), (10.68, 30.36)]), 0.15), rect(9.2, up(31.08), 10.45, up(31.28)), disc(10.02, up(31.6), 0.32), strip(Y([(9.92, 32.35), (10.02, 32.02), (10.26, 31.8), (10.36, 31.5), (10.36, 31.25)]), 0.2), rect(8.2 + 1.0, up(32.25), 10.1, up(32.6))]
P_ = [mirror(g, C) if False else g for g in P_]
right = join(*P_); left = mirror(right, C); mid = join(Polygon(Y([(8.4, 31.18), (9.0, 31.72), (9.4, 31.72), (10.0, 31.18), (9.45, 30.66), (9.32, 30.36), (9.08, 30.36), (8.95, 30.66)])), Polygon(Y([(8.92, 32.3), (9.48, 32.3), (9.38, 31.95), (9.26, 31.7), (9.14, 31.7), (9.02, 31.95)])))
SCROLL = join(right, left, mid).intersection(GABLE.buffer(0.03)).simplify(0.014); plate(F, 'plaster', SCROLL, 0.0, 0.13, STONE_, dim(STONE_, 0.92), fine=q)
rolls = [(15.22, 26.92, 0.31), (16.2, 25.16, 0.25), (16.1, 24.38, 0.29), (18.24, 20.56, 0.2), (19.13, 19.24, 0.24), (19.3, 18.14, 0.25), (19.3, 17.45, 0.29), (10.02, up(31.6), 0.32), (12.3, up(30.7), 0.16), (18.36, 19.7, 0.15), (20.68, 16.63, 0.2), (16.1, 25.95, 0.22)]
for s, y, r in rolls:
    for e in (s, 2 * C - s): g = disc(e, y, r * 0.62, 10); plate(q, 'plaster', g.difference(disc(e, y, r * 0.4, 10)), 0.13, 0.17, STONE_); plate(q, 'plaster', disc(e, y, r * 0.2, 6), 0.13, 0.19, SHADE)
plate(F, 'plaster', disc(C, up(31.2), 0.42, 16).difference(disc(C, up(31.2), 0.33, 16)), 0.13, 0.2, STONE_, fine=q); T.fine and q.k.lathe('plaster', *q.P(C, 0.14, 0)[:2], [(0.001, up(31.08)), (0.13, up(31.12)), (0.15, up(31.24)), (0.08, up(31.36)), (0.09, up(31.42)), (0.0, up(31.5))], SHADE, 8)
# the slab's own thickness, stone along the scrolls' tops, and its plain back
BACK = -0.95; rim(F, 'plaster', GABLE, BACK, 0.0, STONE_, keep=lambda s, y: y > 15.6); fill(F, 'brick', GABLE, BACK, BRICK2, 2.4, out=(-N[0], -N[1], 0))
cornice(8.18, 10.22, up(32.55), 0.34, 0.24); [plate(F, 'plaster', Polygon([(C + e * 0.24, up(33.32)), (C + e * 0.3, up(32.9)), (C + e * 1.0, up(32.88))]), -0.6, 0.16, STONE_) for e in (-1, 1)]
F.k.lathe('plaster', *F.P(C, -0.3, 0)[:2], [(0.12, up(32.85)), (0.16, up(33.0)), (0.1, up(33.1)), (0.17, up(33.2)), (0.19, up(33.35)), (0.08, up(33.5)), (0.05, up(33.55))], STONE_, 10)

# ------------------------------------------------------------------ shields, statues on their consoles, rosettes, iron anchors
for s in (5.68, 8.1, 10.5, 12.85):
    g = Polygon([(s - 0.37, 24.52), (s - 0.2, 24.47), (s, 24.54), (s + 0.2, 24.47), (s + 0.37, 24.52), (s + 0.36, 23.95), (s + 0.27, 23.72), (s, 23.58), (s - 0.27, 23.72), (s - 0.36, 23.95)]); plate(F, 'plaster', g, -0.4, -0.28, STONE_, fine=q)
    kk = {5.68: [rect(s - 0.24, 23.85, s - 0.17, 24.35), rect(s - 0.04, 23.85, s + 0.04, 24.35), rect(s + 0.17, 23.85, s + 0.24, 24.35), rect(s - 0.27, 23.8, s + 0.27, 23.95)], 8.1: [Polygon([(s - 0.25, 24.3), (s - 0.15, 24.38), (s + 0.25, 23.85), (s + 0.15, 23.78)])], 10.5: [Polygon([(s, 24.38), (s + 0.24, 24.1), (s + 0.05, 24.05), (s, 23.75), (s - 0.05, 24.05), (s - 0.24, 24.1)])], 12.85: [rect(s - 0.05, 23.78, s + 0.05, 24.35), rect(s - 0.25, 24.08, s + 0.25, 24.18)]}[s]
    plate(q, 'plaster', join(*kk), -0.28, -0.24, SHADE)
    F.k.lathe('plaster', *F.P(s, -0.1, 0)[:2], [(0.03, 18.0), (0.12, 18.2), (0.16, 18.55), (0.27, 18.85), (0.34, 18.95), (0.3, 19.02), (0.26, 19.12), (0.27, 19.75), (0.33, 19.88), (0.36, 19.98), (0.36, 20.08)], STONE_, 10)
MEN = [fg.man('tunic', (((-.3, .02, 1.2), (-.3, .14, 1.42)), ((.3, .06, 1.2), (.26, .2, 1.05))), ((-.1, .02), (.14, .14)), 'curls', .7, .2, 900, beard=.12), fg.man('robe', (((-.27, .08, 1.18), (-.12, .22, 1.2)), ((.28, .05, 1.16), (.2, .2, 1.02))), head='curls', look=-.2, n=900, seed=2.),
       fg.man('robe', (((-.32, .02, 1.5), (-.36, .1, 1.8)), ((.28, .0, 1.18), (.34, .1, .95))), head='curls', look=.3, n=900, seed=4.), fg.man('tunic', (((-.28, -.02, 1.16), (-.2, .13, 1.0)), ((.3, .05, 1.16), (.33, .2, 1.0))), ((-.12, .1), (.1, .0)), 'helmet', .8, -.3, 900)]
OUT = (F.n[0], F.n[1])
for s, m in zip((5.68, 8.1, 10.5, 12.85), MEN): u, v = F.P(s, -0.06, 0)[:2]; fg.stand(k, 'plaster', m, u, v, 20.08, 2.2, OUT, STONE_)
hand = lambda s, y, h, p: fg.at(*F.P(s, -0.06, 0)[:2], y, h, OUT, p)
a = hand(5.68, 20.08, 2.2, (-.3, .14, 0)); f.bar('plaster', a, (a[0], a[1], 22.9), 0.05, 0.05, STONE_); [f.bar('plaster', *[(*q.P(6.05 + s0, 0.13, 0)[:2], y) for s0, y in ((e, 22.75), (e, 23.1))], 0.035, 0.035, STONE_) for e in (-0.0,)]
f.lathe('plaster', *fg.at(*F.P(5.68, -0.06, 0)[:2], 0, 2.2, OUT, (.3, .24, 0))[:2], [(0.02, 20.9), (0.24, 21.05), (0.27, 21.3), (0.2, 21.55), (0.02, 21.62)], STONE_, 8)
a, b = hand(10.5, 20.08, 2.2, (-.36, .1, 1.8)), hand(10.5, 20.08, 2.2, (-.4, .18, 2.45)); k.bar('plaster', a, b, 0.07, 0.03, STONE_); a, b = hand(10.5, 20.08, 2.2, (.34, .12, .95)), hand(10.5, 20.08, 2.2, (.42, .2, .1)); k.bar('plaster', a, b, 0.05, 0.05, STONE_)
for i, s in enumerate((4.75, 6.88, 11.62, 13.75)):
    g = disc(s, 28.72, 0.37, 16); plate(F, 'plaster', g if i in (0, 3) else g.difference(disc(s, 28.72, 0.12, 8)), 0, 0.09, STONE_, fine=q)
    if i in (1, 2): fill(F, 'brick', disc(s, 28.72, 0.13, 8), 0.02, 0x3a2322)
    plate(q, 'plaster', join(*[Polygon([(s + 0.06 * math.cos(a), 28.72 + 0.06 * math.sin(a)), (s + 0.3 * math.cos(a - 0.36), 28.72 + 0.3 * math.sin(a - 0.36)), (s + 0.3 * math.cos(a + 0.36), 28.72 + 0.3 * math.sin(a + 0.36))]) for a in [math.pi / 2 * j + (0 if i in (0, 3) else math.pi / 4) for j in range(4)]]), 0.09, 0.13, SHADE)
for s, y in ((6.88, 25.4), (11.62, 25.4), (6.88, 22.85), (9.3, 22.85), (11.62, 22.85), (4.42, 20.05), (14.0, 20.05)):
    for e in (-1, 1): q.k.bar('metal', q.P(s + e * 0.15, 0.03, y - 0.24), q.P(s + e * 0.05, 0.03, y), 0.05, 0.07, 0x5f211d); q.k.bar('metal', q.P(s + e * 0.05, 0.03, y), q.P(s + e * 0.15, 0.03, y + 0.24), 0.05, 0.07, 0x5f211d)
    q.box('metal', s - 0.1, s + 0.1, 0, 0.06, y - 0.05, y + 0.05, 0x5f211d, '')

# ------------------------------------------------------------------ the great clock: a blue wheel in a gilded toothed rim
def wheel(s, y, r, o, teeth, field=BLUE):
    n = max(18, teeth); ring_ = disc(s, y, r, n); T_ = join(ring_, *[Point(s + r * math.cos(2 * math.pi * i / teeth), y + r * math.sin(2 * math.pi * i / teeth)).buffer(0.048 * min(1.3, r ** 0.4 + 0.15), quad_segs=1) for i in range(teeth)])
    plate(F, 'paint', T_.difference(disc(s, y, r * 0.93, n)), o - 0.1, o + 0.03, GILT, dim(GILT, 0.8), fine=None); fill(F, 'paint', disc(s, y, r * 0.94, n), o, field)


wheel(C, 28.1, 1.24, 0.18, 44); wheel(C, 29.66, 0.33, 0.26, 16); wheel(C, 26.5, 0.5, 0.2, 22)
ri = lambda r0, r1, n=32: disc(C, 28.1, r1, n).difference(disc(C, 28.1, r0, n))
plate(F, 'paint', ri(0.98, 1.01), 0.18, 0.195, GILT); plate(F, 'paint', ri(0.6, 0.66), 0.18, 0.2, 0xf3efe4)
for i in range(24): a = 2 * math.pi * i / 24; c, s_ = math.cos(a), math.sin(a); fill(q, 'paint', Polygon([(C + r * c - w * s_, 28.1 + r * s_ + w * c) for r, w in ((0.72, -0.022), (0.94, -0.034), (0.94, 0.034), (0.72, 0.022))]), 0.196, 0xf3efe4 if i % 2 == 0 else GILT)
rays = Polygon([(C + (0.52 if i % 2 == 0 else 0.33) * math.cos(math.pi * i / 12), 28.1 + (0.52 if i % 2 == 0 else 0.33) * math.sin(math.pi * i / 12)) for i in range(24)]); plate(F, 'paint', rays, 0.18, 0.24, GILT); plate(F, 'paint', disc(C, 28.1, 0.27, 12), 0.24, 0.3, dim(GILT, 1.1))
[fill(q, 'paint', disc(C + e * 0.09, 28.16, 0.03, 6), 0.305, 0x6b4a1a) for e in (-1, 1)]; fill(q, 'paint', rect(C - 0.08, 27.97, C + 0.08, 28.0), 0.305, 0x6b4a1a)
for a, l, w in ((math.radians(125), 0.9, 0.05), (math.radians(40), 0.56, 0.06)): c, s_ = math.cos(a), math.sin(a); plate(F, 'paint', Polygon([(C - 0.2 * c - w * s_, 28.1 - 0.2 * s_ + w * c), (C + l * 0.7 * c - w * s_, 28.1 + l * 0.7 * s_ + w * c), (C + l * c, 28.1 + l * s_), (C + l * 0.7 * c + w * s_, 28.1 + l * 0.7 * s_ - w * c), (C - 0.2 * c + w * s_, 28.1 - 0.2 * s_ - w * c)]), 0.32, 0.345, 0xfff3cf)
plate(F, 'paint', disc(C + 0.03, 29.7, 0.12, 10), 0.26, 0.3, 0xf6f1e2); q.sign(C, 26.34, 'M', 0.32, 0xf6f1e2, 0.02, 'paint', 0.205)

# ------------------------------------------------------------------ what stands along its edges: obelisks, urns with iron flowers, guards with their spears, the vanes
def obelisk(s, y, h, r=0.13, o=-0.3): c = F.P(s, o, 0)[:2]; F.k.lathe('plaster', *c, [(r * 1.5, y - 0.05), (r * 1.5, y + 0.08), (r * 0.9, y + 0.14), (r * 0.35, y + h * 0.86), (r * 0.6, y + h * 0.9), (0.0, y + h)], STONE_, 5)


for s, y, h in ((12.95, 30.45, 1.35), (10.6, up(31.25), 1.4), (15.12, 27.82, 1.15), (16.08, 26.12, 0.85), (18.42, 21.45, 0.95), (19.1, 19.45, 0.9)): obelisk(s, y, h); obelisk(2 * C - s, y, h)


def bloom(s, y0, o=-0.3):
    """An urn on the gable's edge with a bunch of iron flowers, and a small vane over them."""
    c = F.P(s, o, 0)[:2]; F.k.lathe('plaster', *c, [(0.16, y0), (0.1, y0 + 0.1), (0.26, y0 + 0.36), (0.3, y0 + 0.42), (0.24, y0 + 0.46)], STONE_, 8); k.tube('metal', [(*c, y0 + 0.4), (*c, y0 + 2.75)], 0.025, BLACK, 4)
    for i in range(26):
        a = i * 2.4; h = y0 + 0.8 + 0.95 * i / 26; r = 0.5 * math.sin(math.pi * (0.14 + 0.8 * i / 26)); e = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), h + 0.18); f.bar('metal', (*c, h - 0.12), e, 0.018, 0.018, BLACK)
        f.lathe('metal', e[0], e[1], [(0.0, e[2] - 0.05), (0.07, e[2] + 0.0), (0.04, e[2] + 0.07), (0.0, e[2] + 0.09)], BLACK if i % 4 else 0x6f6a5a, 5)
    k.lathe('metal', *c, [(0.0, y0 + 0.95), (0.13, y0 + 1.15), (0.14, y0 + 1.4), (0.06, y0 + 1.7), (0.0, y0 + 1.8)], BLACK, 5)
    q.box('metal', s - 0.22, s + 0.2, o - 0.012, o + 0.012, y0 + 2.62, y0 + 2.72, 0x8c8462, ''); f.lathe('metal', *c, [(0, y0 + 2.2), (0.07, y0 + 2.28), (0, y0 + 2.36)], BLACK, 6)


bloom(6.72, up(30.84)); bloom(2 * C - 6.72, up(30.84))
GUARD = fg.man('tunic', (((-.28, .0, 1.16), (-.3, .16, 1.0)), ((.32, .02, 1.26), (.3, .16, 1.46))), ((-.1, .0), (.12, .1)), 'helmet', .0, .2, 520)
for s, e in ((4.35, -1), (2 * C - 4.35, 1)):
    c = F.P(s, -0.3, 0)[:2]; F.box('plaster', s - 0.28, s + 0.28, -0.55, -0.05, 30.3, 30.5, STONE_, 'b'); fg.stand(k, 'plaster', GUARD, *c, 30.5, 1.75, OUT, SHADE); p = fg.at(*c, 30.5, 1.75, OUT, (.3, .16, 0)); k.bar('metal', p, (p[0], p[1], 33.3), 0.035, 0.035, 0x5c5a58); f.lathe('metal', p[0], p[1], [(0.0, 32.7), (0.1, 32.82), (0.02, 33.2), (0, 33.35)], 0x5c5a58, 4)
SAINT = fg.man('robe', (((-.26, .08, 1.18), (-.1, .24, 1.1)), ((.27, .06, 1.18), (.16, .22, 1.25))), head='curls', n=420, seed=1.)
for s, e in ((17.12, 1), (2 * C - 17.12, -1)):
    c = F.P(s, -0.3, 0)[:2]; F.box('plaster', s - 0.28, s + 0.28, -0.55, -0.02, 23.5, 23.75, STONE_, 'b'); fg.stand(k, 'plaster', SAINT, *c, 23.75, 1.35, OUT, SHADE); p = q.P(s + 0.02 * e, -0.55, 0)[:2]; k.tube('metal', [(*p, 23.6), (*p, 26.6)], 0.022, BLACK, 4); f.lathe('metal', *p, [(0, 25.42), (0.09, 25.52), (0, 25.62)], BLACK, 6)
    g = join(rect(s, 25.95, s + 0.75, 26.0), rect(s, 26.17, s + 0.75, 26.22), rect(s + 0.7, 25.95, s + 0.75, 26.22)); fill(q, 'sheet', g, -0.55, 0x8c8462)
# the main vane: a tree of iron scrolls, a gilded rider on its top
c = F.P(C, -0.3, 0)[:2]; k.tube('metal', [(*c, up(33.5)), (*c, 37.75)], 0.045, BLACK, 6)
for y, h in ((35.4, 0.12), (36.9, 0.07), (34.3, 0.07)): k.lathe('metal', *c, [(0.03, y - h), (h, y - h * 0.4), (h, y + h * 0.4), (0.03, y + h)], GILT if h > 0.1 else BLACK, 8)
for e in (-1, 1):
    for y, w, h in ((34.15, 0.75, 0.55), (34.75, 0.85, 0.65), (35.55, 0.72, 0.55), (36.1, 0.5, 0.42)):
        line(q, 'metal', [(C, y), (C + e * w * 0.5, y - h * 0.42), (C + e * w * 0.95, y), (C + e * w * 0.72, y + h * 0.5), (C + e * w * 0.38, y + h * 0.36), (C + e * w * 0.45, y + h * 0.05), (C + e * w * 0.62, y + h * 0.12)], 0.02, -0.3, BLACK, 3, 3); q.k.lathe('metal', *q.P(C + e * w * 0.62, -0.3, 0)[:2], [(0, y), (0.05, y + 0.07), (0, y + 0.14)], GILT, 4)
    for y, w in ((35.1, 1.1), (34.3, 0.95), (36.85, 0.45)): q.k.bar('metal', q.P(C, -0.3, y), q.P(C + e * w, -0.3, y + 0.05), 0.022, 0.022, BLACK); q.k.lathe('metal', *q.P(C + e * w, -0.3, 0)[:2], [(0, y - 0.05), (0.06, y + 0.05), (0, y + 0.17)], BLACK, 4)
rider = join(Polygon([(8.75, 37.72), (9.0, 37.85), (9.35, 37.8), (9.6, 37.98), (9.72, 38.22), (9.86, 38.12), (9.92, 37.95), (9.72, 37.82), (9.62, 37.62), (9.66, 37.45), (9.5, 37.55), (9.2, 37.6), (9.02, 37.42), (8.98, 37.62)]), Polygon([(9.2, 37.75), (9.45, 37.8), (9.42, 38.15), (9.5, 38.3), (9.36, 38.42), (9.26, 38.3), (9.12, 38.35), (8.9, 38.2), (9.18, 38.12)]))
plate(F, 'paint', shift(rider, -0.1, 0), -0.36, -0.24, GILT); fill(F, 'paint', shift(rider, -0.1, 0), -0.36, GILT, out=(-N[0], -N[1], 0))


# ================================================================== the forecourt: a low arcade with the portal between two piers
def arcade(F, q, openings, bricks, y0=6.25, y1=9.85, col=STONE_, back=0.0):
    """White stone laid over brick: the stone's board with its openings and the brick fields left free in it."""
    O = join(*openings) if openings else Polygon(); Bk = join(*bricks).difference(O.buffer(0.001)); fill(F, 'brick', Bk, back, BRICK, 1.5); W = rect(0, y0, F.L, y1).difference(O).difference(Bk)
    fill(F, 'plaster', W, 0.06, col, 1.6, lift=0.05); rim(q, 'brick', Bk, back, 0.06, dim(col, 0.9), True)


def glow(F, q, s0, s1, y0, y1, o):
    """A lit room behind glass: warm low down, paler under its ceiling, a dark sill's shelf with a few things on it, two hanging lamps."""
    y2 = y0 + (y1 - y0) * 0.55; c = lambda u, v, y: 0x9c6a48 if y < y0 + 0.02 else 0xe2aa72 if y < y1 - 0.02 else 0xf2cf9c; m, w = (s0 + s1) / 2, s1 - s0
    for a, b in ((y0, y2), (y2, y1)): fill(F, 'lamp', rect(s0, a, s1, b), o, c, lit=True)
    for i in range(max(2, round(w / 0.42))): a = s0 + 0.18 + i * 0.42; h = (0.42, 0.26, 0.55, 0.33)[(i + round(m * 3)) % 4]; a < s1 - 0.2 and q.box('paint', a, a + 0.24, o, o + 0.03, y0, y0 + h, (0x6d4a52, 0x8a5a4a, 0x59505e, 0xa87a5c)[(i * 3 + round(m)) % 4], 'b')
    for e in (-0.27, 0.27): q.box('lamp', m + e * w - 0.1, m + e * w + 0.1, o, o + 0.05, y1 - 0.55, y1 - 0.42, 0xfff0cc, '', True); q.box('metal', m + e * w - 0.012, m + e * w + 0.012, o, o + 0.03, y1 - 0.42, y1, BLACK, '')


def bay(F, q, m, w=1.4, y0=6.35, y1=8.4, r=1.05, top=9.64, lit=True, kind='shop'):
    """A window under a blind round arch with its keystone."""
    g = rect(m - w / 2, y0, m + w / 2, y1); rim(F, 'plaster', g, -0.3, 0.06, STONE_, True)
    if lit: glow(F, q, m - w / 2, m + w / 2, y0, y1, -0.3)
    else: fill(F, 'glass', g, -0.3, 0x46566a)
    n = 2 if kind == 'door' else 1; fr = join(g.difference(g.buffer(-0.07)), *[rect(m - 0.045, y0, m + 0.045, y1)] if n == 2 else []); plate(F, 'wood', fr, -0.3, -0.22, FRAME, fine=q)
    if kind == 'door': fill(q, 'wood', join(*[rect(m + e * 0.35 - 0.02, y0, m + e * 0.35 + 0.02, y1) for e in (-1, 1)], *[rect(m - w / 2, y0 + (y1 - y0) * i / 5, m + w / 2, y0 + (y1 - y0) * i / 5 + 0.04) for i in range(1, 5)]), -0.25, FRAME); F.box('wood', m - w / 2, m + w / 2, -0.3, -0.23, y0, y0 + 0.45, FRAME, 'blr')
    A_ = arched(m, 2 * r, y1 + 0.18, y1 + 0.2, top).difference(arched(m, 2 * r - 0.34, y1, y1 + 0.2, top - 0.17)); plate(F, 'plaster', A_, 0.06, 0.15, STONE_, fine=q); A2 = arched(m, 2 * r - 0.36, y1 + 0.18, y1 + 0.2, top - 0.18).difference(arched(m, 2 * r - 0.52, y1, y1 + 0.2, top - 0.26)); fill(q, 'plaster', A2, 0.1, SHADE)
    plate(F, 'plaster', Polygon([(m - 0.1, top - 0.24), (m + 0.1, top - 0.24), (m + 0.15, top + 0.16), (m - 0.15, top + 0.16)]), 0.06, 0.24, STONE_, fine=q)
    for e in (-1, 1): F.mould(*sorted((m + e * (w / 2 + 0.03), m + e * (r + 0.13))), y1 + 0.02, [(0.06, 0), (0.12, 0.04), (0.14, 0.12), (0.06, 0.17)], STONE_)


FA, FB = (498.52, 474.28), (483.55, 482.50); P = T.front(S.uv(FA), S.uv(FB), 10.42, G0 - 0.6, STONE_, proud=0.0); p = twin(P, f); L = P.L; NP = P.dirs()[0]
BAYS = [1.4, 9.47, 12.42, 15.35]; X = 5.45; GW = 2.6; gate = arched(X, GW, G0, 8.6, 9.75, 14)          # (the way in stands open, melngalvjiin.py: 2.6 m between the two pillars, where the real one is 1.9)
wins = [rect(m - 0.7, 6.35, m + 0.7, 8.4) for m in BAYS]; heads = [arched(m, 2.1, 8.5, 8.6, 9.64) for m in BAYS]
spand = [rect(0.22, 8.62, 2.5, 9.72), rect(8.32, 8.62, 10.6, 9.72), rect(11.32, 8.62, 13.52, 9.72), rect(14.38, 8.62, 16.45, 9.72)]; spand = [a.difference(b.buffer(0.02)) for a, b in zip(spand, heads)]
fields = [rect(a, 6.72, b, 8.05) for a, b in ((0.12, 0.42), (2.42, 2.72), (8.25, 8.5), (10.68, 11.36), (13.66, 14.38), (16.3, 16.52))]
arcade(P, p, [*wins, gate], [*spand, *fields, rect(4.05, 8.98, 6.9, 10.1).difference(arched(X, 2.85, 8.4, 8.6, 10.0))], y1=10.2)
for m in BAYS: bay(P, p, m)
F_ = [(0, 4.42), (6.5, L)]
for a, b in [(0, 4.1), (6.8, L)]: P.box('stone', a, b, 0, 0.16, G0 - 0.6, 6.25, PLINTH, 'b'); P.box('stone', a, b, 0, 0.2, 6.2, 6.3, dim(PLINTH, 1.1), '')
for m in (11.02, 14.02):                                         # (shields between the arches)
    g = Polygon([(m - 0.2, 9.68), (m, 9.74), (m + 0.2, 9.68), (m + 0.24, 9.3), (m + 0.16, 9.02), (m, 8.92), (m - 0.16, 9.02), (m - 0.24, 9.3)]); plate(P, 'plaster', g, 0.06, 0.15, STONE_, fine=p); plate(p, 'plaster', g.buffer(-0.07), 0.15, 0.18, SHADE)
for a, b in ((0.0, 2.82), (8.12, L + 0.25)): P.mould(a, b, 9.84, [(0.06, 0), (0.1, 0.03), (0.1, 0.14), (0.06, 0.17), (0.08, 0.27), (0.2, 0.36), (0.32, 0.42), (0.34, 0.5), (0.38, 0.58), (0.0, 0.62)], STONE_)
for i in range(16): m = 0.5 + i * 1.06; (m < 2.7 or m > 8.4) and p.box('plaster', m - 0.12, m + 0.12, 0.06, 0.2, 10.08, 10.18, STONE_, 't')
# the portal: a deep white porch, its red-brown doors, a warm lamp
rim(P, 'plaster', gate, -0.7, 0.06, dim(STONE_, 0.98), True); P.k.lathe('lamp', *P.P(X, -0.35, 0)[:2], [(0.0, 9.2), (0.13, 9.28), (0.15, 9.42), (0.06, 9.52)], 0xffdca2, 8); p.k.bar('metal', p.P(X, -0.35, 9.5), p.P(X, -0.35, 9.74), 0.02, 0.02, BLACK)
plate(P, 'plaster', arched(X, 2.84, 8.58, 8.6, 10.0).difference(arched(X, GW, 8, 8.6, 9.75)), 0.06, 0.18, STONE_, fine=p); plate(P, 'plaster', Polygon([(X - 0.13, 9.66), (X + 0.13, 9.66), (X + 0.18, 10.24), (X - 0.18, 10.24)]), 0.06, 0.3, STONE_, fine=p)
for e in (-1, 1): P.mould(*sorted((X + e * 1.31, X + e * 1.45)), 8.42, [(0.06, 0), (0.16, 0.05), (0.18, 0.13), (0.06, 0.19)], STONE_); P.box('stone', *sorted((X + e * 1.31, X + e * 1.45)), 0, 0.26, G0 - 0.6, 6.25, PLINTH, 'b')
P.mould(3.95, 7.02, 10.2, [(0.06, 0), (0.12, 0.04), (0.12, 0.18), (0.08, 0.2), (0.1, 0.3), (0.26, 0.38), (0.32, 0.46), (0.32, 0.54), (0.0, 0.6)], STONE_)
top_ = join(rect(4.1, 10.78, 6.8, 11.6)); fill(P, 'brick', top_, 0.0, BRICK, 1.4); fill(P, 'plaster', rect(4.0, 10.78, 6.9, 12.0), -0.4, STONE_, 1.4, out=(-NP[0], -NP[1], 0)); rim(P, 'plaster', top_, -0.4, 0.0, STONE_)
for e in (-1, 1):                                                # (a pediment broken in its middle, scrolls under it, the medallion with a head)
    a, b = X + e * 1.52, X + e * 0.32; P.slope('plaster', min(a, b), 11.62 if e < 0 else 12.2, max(a, b), 12.2 if e < 0 else 11.62, 0.2, 0.34, STONE_, -0.4); fill(P, 'plaster', Polygon([(a, 11.6), (b, 11.6), (b, 12.2)]), 0.06, STONE_); P.box('plaster', *sorted((a, X + e * 0.5)), 0, 0.26, 11.5, 11.64, STONE_, '')
    P.box('plaster', *sorted((X + e * 0.62, X + e * 1.0)), 0, 0.2, 10.8, 11.5, STONE_, 'b'); plate(P, 'plaster', disc(X + e * 0.62, 11.34, 0.2, 10), 0, 0.24, STONE_, fine=p); plate(p, 'plaster', disc(X + e * 0.62, 11.34, 0.09, 8), 0.24, 0.28, SHADE)
plate(P, 'plaster', disc(X, 11.26, 0.42, 16).difference(disc(X, 11.26, 0.3, 16)), 0.0, 0.2, STONE_, fine=p); fill(P, 'plaster', disc(X, 11.26, 0.31, 12), 0.05, SHADE); p.k.lathe('plaster', *p.P(X, 0.1, 0)[:2], [(0.12, 11.02), (0.15, 11.1), (0.06, 11.18), (0.11, 11.28), (0.1, 11.4), (0.0, 11.48)], STONE_, 8)
P.box('plaster', X - 0.28, X + 0.28, -0.35, 0.2, 11.75, 12.3, STONE_, 'b'); P.box('plaster', X - 0.36, X + 0.36, -0.4, 0.28, 12.3, 12.42, STONE_, '')


def spray(c, y, h, w, n=14, gold=3):
    """Iron stalks with leaves and gilded buds rising from one foot."""
    k.tube('metal', [(*c, y), (*c, y + h)], 0.025, BLACK, 4)
    for i in range(n):
        a = i * 2.4; g = 0.25 + 0.6 * i / n; r = w * math.sin(math.pi * (0.2 + 0.7 * i / n)); m = (c[0] + r * 0.7 * math.cos(a), c[1] + r * 0.7 * math.sin(a), y + h * g); e = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), y + h * (g + 0.12))
        f.bar('metal', (*c, y + h * (g - 0.12)), m, 0.02, 0.02, BLACK); f.bar('metal', m, e, 0.03, 0.014, BLACK); f.lathe('metal', e[0], e[1], [(0, e[2] - 0.04), (0.05, e[2] + 0.02), (0, e[2] + 0.1)], GILT if i % gold == 0 else BLACK, 4)


spray(P.P(X, -0.08, 0)[:2], 12.42, 1.05, 0.34)
# the two piers with their painted reliefs
LION = fg.lion(900)
def pier(s0, s1, who):
    m, O = (s0 + s1) / 2, 0.45; P.box('plaster', s0, s1, 0.0, O, 6.25, 11.8, STONE_, 'b'); P.box('plaster', s0, s1, -0.5, 0.0, 10.3, 11.8, STONE_, 'bw'); P.box('stone', s0 - 0.05, s1 + 0.05, 0, O + 0.08, G0 - 0.6, 6.25, PLINTH, 'b'); p.box('plaster', s0 + 0.12, s1 - 0.12, O, O + 0.03, 6.55, 7.2, dim(STONE_, 0.94), '')
    P.box('plaster', s0 - 0.05, s1 + 0.05, 0, O + 0.05, 7.42, 7.52, STONE_, ''); Z = P.P(m, 0, 0); path = [P.P(s0, -0.5, 0)[:2], P.P(s0, O, 0)[:2], P.P(s1, O, 0)[:2], P.P(s1, -0.5, 0)[:2]]
    T.turn((0, 0)).k; W0 = lambda e, o, y0, y1: P.box('plaster', s0 - e, s1 + e, -0.5 - e, O + e, y0, y1, STONE_, 'b' if e < 0.1 else '')
    W0(0.06, 0, 11.46, 11.56); W0(0.14, 0, 11.74, 11.86); W0(0.22, 0, 11.86, 12.0); W0(0.26, 0, 12.0, 12.08)
    W0(0.02, 0, 12.08, 12.26); P.box('plaster', m - 0.42, m + 0.42, -0.42, 0.4, 12.26, 12.44, STONE_, 'b'); P.box('plaster', m - 0.32, m + 0.32, -0.34, 0.32, 12.44, 12.64, STONE_, 'b')
    c = P.P(m, -0.02, 0)[:2]; fg.stand(k, 'plaster', LION, *c, 12.62, 1.32, (P.n[0], P.n[1]), STONE_, tall=1.3); plate(P, 'plaster', Polygon([(m - 0.17, 13.35), (m + 0.17, 13.35), (m + 0.16, 13.0), (m, 12.84), (m - 0.16, 13.0)]), 0.26, 0.33, STONE_, fine=p)
    c = P.P(m, -0.36, 0)[:2]; k.tube('metal', [(*c, 12.5), (*c, 15.0)], 0.022, BLACK, 4); q_ = join(rect(m - 0.38, 14.62, m - 0.03, 14.86), Polygon([(m + 0.02, 14.68), (m + 0.3, 14.74), (m + 0.02, 14.8)])); fill(p, 'sheet', q_, -0.36, GILT); [f.lathe('metal', *c, [(0, y), (0.05, y + 0.06), (0, y + 0.12)], GILT, 6) for y in (14.35, 14.95)]
    f0, f1, y0, y1 = s0 + 0.1, s1 - 0.1, 7.56, 10.02; J = lambda u, v: (m + u * 0.5 * (s1 - s0 - 0.2), y0 + v * (y1 - y0)); G = lambda pts: Polygon([J(*a) for a in pts]).buffer(0); o = [O + 0.012]
    fill(P, 'paint', rect(f0, y0, f1, y1), O + 0.01, 0x7a2231)
    def on(g, c, up_=0.028, kit=P): o[0] += 0.007; plate(kit, 'paint', g, o[0] - 0.01, o[0] + up_, c, dim(c, 0.8), fine=p)
    if who == 'mary':
        on(G([(-0.62, 0.0), (0.72, 0.0), (0.62, 0.3), (0.72, 0.5), (0.55, 0.66), (0.2, 0.74), (-0.25, 0.74), (-0.6, 0.6), (-0.72, 0.42), (-0.55, 0.25)]), 0x2f6fc4, 0.06); on(G([(-0.5, 0.0), (0.0, 0.0), (0.35, 0.5), (0.1, 0.62), (-0.2, 0.4)]), 0x3b80d6, 0.03); on(G([(-0.35, 0.86), (-0.1, 0.93), (0.25, 0.86), (0.3, 0.7), (-0.4, 0.66)]), 0x9a3442, 0.03)
        on(shapely.affinity.scale(disc(*J(-0.05, 0.8), 0.17, 12), 0.8, 1.05), 0xf2cba8, 0.05); on(G([(-0.32, 0.86), (-0.3, 0.95), (-0.05, 0.98), (0.2, 0.95), (0.22, 0.86)]), GILT, 0.05); on(shapely.affinity.rotate(shapely.affinity.scale(disc(*J(0.3, 0.6), 0.2, 12), 1.25, 0.75), 20), 0xf2cba8, 0.06); on(disc(*J(0.42, 0.72), 0.1, 10), 0xf2cba8, 0.06, p); on(G([(0.3, 0.62), (0.7, 0.5), (0.62, 0.44), (0.2, 0.55)]), 0xf7f1e6, 0.04, p); on(G([(-0.6, 0.0), (-0.72, 0.42), (-0.55, 0.25), (-0.45, 0.0)]), GILT, 0.03, p)
    else:
        on(G([(-0.35, 0.0), (-0.05, 0.02), (0.0, 0.28), (-0.3, 0.3)]), 0xf0ece2, 0.05); on(G([(0.15, 0.02), (0.55, 0.0), (0.4, 0.3), (0.1, 0.3)]), 0xf0ece2, 0.05); on(G([(-0.55, 0.22), (0.5, 0.22), (0.35, 0.5), (0.2, 0.58), (-0.3, 0.58), (-0.45, 0.42)]), 0x3f8a4c, 0.05); on(G([(-0.35, 0.5), (0.45, 0.5), (0.6, 0.74), (0.3, 0.84), (-0.15, 0.84), (-0.5, 0.72)]), 0xf3eee2, 0.06)
        on(shapely.affinity.scale(disc(*J(0.1, 0.885), 0.14, 12), 0.85, 1.05), 0x5a3a2c, 0.05); on(G([(-0.15, 0.93), (0.05, 1.0), (0.45, 0.95), (0.35, 0.9), (0.1, 0.94)]), 0x2f7a45, 0.04); on(G([(0.25, 0.44), (0.85, 0.44), (0.82, 0.26), (0.55, 0.16), (0.28, 0.26)]), 0xc8323e, 0.07); on(join(G([(0.5, 0.42), (0.6, 0.42), (0.6, 0.2), (0.5, 0.2)]), G([(0.3, 0.355), (0.8, 0.355), (0.8, 0.315), (0.3, 0.315)])), 0xf7f3ea, 0.02, p)
        on(G([(-0.62, 0.35), (-0.56, 0.35), (-0.5, 0.97), (-0.56, 0.97)]), GILT, 0.03, p); on(G([(-0.95, 0.72), (-0.53, 0.66), (-0.5, 0.88), (-0.92, 0.93)]), 0xf7f3ea, 0.03); on(join(G([(-0.74, 0.7), (-0.68, 0.69), (-0.65, 0.91), (-0.71, 0.92)]), G([(-0.94, 0.8), (-0.52, 0.75), (-0.51, 0.79), (-0.93, 0.84)])), 0xc8323e, 0.012, p)
    for e in (-1, 1):                                            # (its gilded frame: beads up the sides, leaves over the top)
        P.box('paint', *sorted((m + e * (s1 - s0) * 0.5 - e * 0.08, m + e * (s1 - s0) * 0.5 - e * 0.13)), O, O + 0.05, y0, 9.75, GILT, ''); [p.k.lathe('paint', *p.P(m + e * ((s1 - s0) * 0.5 - 0.105), O + 0.05, 0)[:2], [(0, y - 0.05), (0.05, y), (0, y + 0.05)], GILT, 6) for y in (7.7, 8.2, 8.7, 9.2, 9.7)]
        for j, pts in enumerate(([(0.1, 9.98), (0.3, 10.24), (0.5, 10.1), (0.42, 9.86), (0.28, 9.94)], [(0.02, 10.12), (0.14, 10.36), (0.3, 10.34)], [(0.5, 9.9), (0.55, 9.7), (0.44, 9.62)])): plate(P if j == 0 else p, 'paint', strip([(m + e * a, b) for a, b in pts], 0.07), O, O + 0.07, GILT, dim(GILT, 0.8), fine=p)
    oc = lambda r: Polygon([(m + r * math.cos(math.pi / 8 + math.pi * i / 4) / math.cos(math.pi / 8), 10.93 + r * math.sin(math.pi / 8 + math.pi * i / 4) / math.cos(math.pi / 8)) for i in range(8)])
    plate(P, 'plaster', oc(0.52).difference(oc(0.46)), O, O + 0.06, STONE_, fine=p); fill(P, 'paint', oc(0.46), O + 0.012, 0x3a74c0 if who == 'mary' else 0x8c2230)
    if who == 'mary': plate(P, 'paint', Polygon([(m - 0.26, 10.6), (m + 0.26, 10.6), (m + 0.26, 11.1), (m + 0.3, 11.1), (m + 0.3, 11.22), (m + 0.1, 11.22), (m + 0.1, 11.14), (m - 0.1, 11.14), (m - 0.1, 11.22), (m - 0.3, 11.22), (m - 0.3, 11.1), (m - 0.26, 11.1)]), O, O + 0.06, 0xb42f35, fine=p); fill(p, 'paint', arched(m, 0.2, 10.6, 10.8, 10.92, 8), O + 0.065, 0x2c2a34); plate(p, 'paint', Polygon([(m - 0.12, 11.2), (m - 0.14, 11.34), (m, 11.28), (m + 0.14, 11.34), (m + 0.12, 11.2)]), O, O + 0.07, GILT)
    else:
        for e in (-1, 1): plate(P, 'paint', join(strip([(m + e * 0.08, 10.62), (m + e * 0.3, 10.7), (m + e * 0.36, 10.95), (m + e * 0.2, 11.05), (m + e * 0.16, 10.9)], 0.06), strip([(m + e * 0.12, 11.1), (m + e * 0.3, 11.2), (m + e * 0.36, 11.05)], 0.06)), O, O + 0.05, GILT, fine=p)
        plate(P, 'paint', shapely.affinity.scale(disc(m, 11.12, 0.13, 10), 1, 1.1), O, O + 0.08, 0xf0ece2, fine=p); plate(P, 'paint', Polygon([(m - 0.15, 10.95), (m + 0.15, 10.95), (m + 0.14, 10.7), (m, 10.56), (m - 0.14, 10.7)]), O, O + 0.06, 0xf0ece2, fine=p); plate(p, 'paint', disc(m, 10.8, 0.07, 8), O + 0.06, O + 0.08, 0x3a2a28)


pier(2.8, 3.97, 'mary'); pier(7.0, 8.15, 'maurice')
# what stands along the parapet: two scrolled gablets with gilded lilies, the rider of the waves on the corner pier, six flags
for m in (11.02, 14.02):
    g = Polygon(smooth([(m - 0.6, 10.44), (m - 0.4, 10.5), (m - 0.24, 10.72), (m - 0.14, 10.98), (m, 11.06), (m + 0.14, 10.98), (m + 0.24, 10.72), (m + 0.4, 10.5), (m + 0.6, 10.44)])); plate(P, 'plaster', g, -0.1, 0.14, STONE_); fill(P, 'plaster', g, -0.1, STONE_, out=(-NP[0], -NP[1], 0)); c = P.P(m, 0.02, 0)[:2]; k.lathe('paint', *c, [(0.03, 11.04), (0.03, 11.14), (0.11, 11.26), (0.05, 11.36), (0, 11.5)], GILT, 6)
    for i in range(5): a = 2 * math.pi * i / 5; f.bar('paint', (*c, 11.26), (c[0] + 0.14 * math.cos(a), c[1] + 0.14 * math.sin(a), 11.36), 0.04, 0.02, GILT)
P.box('plaster', 16.52, L + 0.06, -0.5, 0.2, 6.25, 10.42, STONE_, 'b'); P.box('stone', 16.46, L + 0.12, -0.5, 0.3, G0 - 0.6, 6.25, PLINTH, 'b'); P.box('plaster', 16.5, L + 0.08, -0.5, 0.24, 10.42, 11.5, STONE_, 'b'); P.mould(16.42, L + 0.16, 11.5, [(0.2, 0), (0.32, 0.06), (0.36, 0.16), (0.0, 0.2)], STONE_); P.box('plaster', 16.42, L + 0.16, -0.58, 0.2, 11.5, 11.7, STONE_, 'bw')
fill(p, 'plaster', rect(16.64, 7.9, 17.02, 9.7), 0.215, dim(STONE_, 0.88)); [plate(p, 'plaster', strip([(16.83 + e * 0.03, 8.0 + 0.42 * i), (16.83 + e * 0.14, 8.14 + 0.42 * i), (16.83 + e * 0.08, 8.3 + 0.42 * i), (16.83, 8.22 + 0.42 * i)], 0.05), 0.215, 0.25, STONE_) for i in range(4) for e in (-1, 1)]
MAN = fg.man('bare', (((-.26, .06, 1.2), (-.12, .2, 1.1)), ((.32, .02, 1.6), (.3, .06, 1.92))), ((-.2, .15), (.16, -.12)), 'curls', .5, .3, 620); c = P.P(16.85, -0.18, 0)[:2]; FISH = fg.cast(lambda Q: fg.melt(fg.melt(fg.ball(Q, (0, .1, .16), (.2, .36, .17)), fg.capsule(Q, (0, -.2, .16), (.05, -.42, .42), .1, .05), .06), fg.ball(Q, (.05, -.44, .52), (.16, .05, .1)), .05), ((-.4, -.65, -.02), (.4, .6, .7)), 220, .03)
fg.stand(k, 'plaster', FISH, *c, 11.7, 1.0, (P.n[0] + P.d[0], P.n[1] + P.d[1]), STONE_, tall=1.0); fg.stand(k, 'plaster', MAN, *c, 11.96, 1.62, (P.n[0] + P.d[0] * 0.5, P.n[1] + P.d[1] * 0.5), STONE_)
for s in (8.7, 10.12, 11.62, 13.05, 14.45, 15.9):
    c = P.P(s, -0.25, 0)[:2]; k.tube('metal', [(*c, 9.2), (*c, 14.5)], 0.045, 0xeceae6, 6); f.lathe('metal', *c, [(0, 14.46), (0.075, 14.55), (0, 14.65)], 0xeceae6, 6); w_ = 0.09 * math.sin(s * 3)
    pts = [(s + 0.06 + 0.5 * j / 3, -0.25 + 0.07 * math.sin(j * 1.9 + s)) for j in range(4)]
    for (a, oa), (b, ob) in zip(pts, pts[1:]):
        for y0, y1 in ((12.25, 13.3), (13.3, 14.3)): P.quad('sheet', [(a, oa + w_ * (14.3 - y0) / 4, y0), (b, ob + w_ * (14.3 - y0) / 2, y0), (b, ob + w_ * (14.3 - y1) / 2, y1), (a, oa, y1)], 0xb8293a, NP)
# its west side: two bays with glazed doors, then the house; its flat roof behind the parapet
Q = T.front(S.uv(FB), S.uv((486.12, 489.33)), 10.42, G0 - 0.6, STONE_, proud=0.0); r = twin(Q, f); QB = [1.95, 4.45]
arcade(Q, r, [rect(m - 0.62, 5.75, m + 0.62, 8.4) for m in QB], [rect(0.75, 8.62, 3.12, 9.72).difference(arched(QB[0], 2.1, 8.5, 8.6, 9.66)), rect(3.3, 8.62, 5.65, 9.72).difference(arched(QB[1], 2.1, 8.5, 8.6, 9.66)), rect(3.05, 6.72, 3.35, 8.05), rect(5.4, 6.72, 5.7, 8.05)], y1=10.2)
for m in QB: bay(Q, r, m, 1.24, 5.75, 8.4, kind='door')
[Q.box('stone', a, b, 0, 0.14, G0 - 0.6, 6.25, PLINTH, 'b') for a, b in ((0.0, 1.32), (2.58, 3.82), (5.08, Q.L))]; [Q.box('stone', m - 0.75, m + 0.75, -0.2, 0.42, G0 - 0.5, 5.72, 0xa8a3a0, 'b') for m in QB]; Q.mould(-0.2, Q.L, 9.84, [(0.06, 0), (0.1, 0.03), (0.1, 0.14), (0.06, 0.17), (0.08, 0.27), (0.2, 0.36), (0.32, 0.42), (0.34, 0.5), (0.38, 0.58), (0.0, 0.62)], STONE_)
ROOF = [(498.4, 474.9), (483.95, 482.85), (486.4, 489.2), (502.3, 482.9)]; from shapes import flat                       # noqa: E402
flat(T, [S.uv(a) for a in ROOF], 10.0, LEAD, 'sheet', 4.0); wall_in = [S.uv(a) for a in ((486.4, 489.2), (483.95, 482.85), (498.4, 474.9))]
for a, b, (cx, cy) in zip(wall_in, wall_in[1:], ((1, -0.3), (0.5, 0.87))): T.face('plaster', [(*a, 9.95), (*b, 9.95), (*b, 10.46), (*a, 10.46)], STONE_, (cx, cy, 0))
for a, b, c, d in ((FA, FB, (483.95, 482.85), (498.4, 474.9)), (FB, (486.12, 489.33), (486.4, 489.2), (483.95, 482.85))): T.face('metal', [(*S.uv(z), 10.45) for z in (a, b, c, d)], LEAD, (0, 0, 1))
u, v = S.uv((492.8, 480.6)); T.turn((u, v), -28.8).box('glass', -2.6, 2.6, -0.8, 0.8, 10.0, 10.35, 0x9fb6c6)


# ================================================================== the long west side: a plaster ground floor with glazed doors, five tall windows in the brick over it
GREY = 0xd6d3cc; WA, WB = (485.61, 489.56), (494.53, 512.09); W = T.front(S.uv(WA), S.uv(WB), 15.6, G0 - 0.6, BRICK, part='brick', proud=0.0); w = twin(W, f); w.done = None
W.zone(G0 - 0.6, 9.3, GREY, 'plaster'); W5, D5 = [2.95, 7.5, 12.1, 16.7, 21.25], [2.6, 7.4, 12.3, 17.1, 21.6]
for m in W5:
    o = W.win(m, 1.95, 10.62, 13.1, (4, 5), 'round', 1.0, FRAME, 0.09, 0.09, 0.78, 0.26, 0.0, sill=None, curtain=False, bar=0.035); plate(W, 'plaster', arched(m, 2.5, 13.0, 13.1, 14.42).difference(arched(m, 1.96, 12, 13.1, 14.11)), 0, 0.08, STONE_, fine=w)
    plate(W, 'plaster', Polygon([(m - 0.14, 14.0), (m + 0.14, 14.0), (m + 0.2, 14.62), (m - 0.2, 14.62)]), 0, 0.16, STONE_, fine=w); W.box('plaster', m - 1.32, m + 1.32, 0, 0.16, 10.42, 10.6, STONE_, '')
    for e in (-1, 1): W.box('plaster', *sorted((m + e * 0.98, m + e * 1.25)), 0, 0.06, 10.6, 13.1, STONE_, 'b')
for i, m in enumerate(D5):
    if i == 2: W.cut(m, 3.0, G0 - 0.1, 8.35, None, 0, 0.3); [W.box('plaster', *sorted((m + e * 1.5, m + e * 1.75)), 0, 0.08, G0, 8.45, STONE_, 'b') for e in (-1, 1)]; continue      # (the way out to the side street: one of the five glass doors, taken as wide as a car)
    W.door(m, 1.35, 5.6, 8.35, None, col=FRAME, leaves=2, light=0.0, frame=FRAME, depth=0.28, kind='glass'); W.box('stone', m - 0.85, m + 0.85, 0.0, 0.36, G0 - 0.5, 5.6, 0xa8a3a0, 'b')
    if i != 1:
        for e in ((-0.5, 0, 0.5) if i % 2 == 0 else (-0.26, 0.26)): plate(w, 'plaster', arched(m + e, 0.42, 8.5, 8.68, 8.9, 8).difference(arched(m + e, 0.3, 8.5, 8.68, 8.84, 8)), 0, 0.045, STONE_)
        w.box('plaster', m - 0.8, m + 0.8, 0, 0.05, 8.44, 8.5, STONE_, '')
for m in (0.95, 5.0, 9.85, 14.7, 19.35, 23.4): W.lantern(m, 7.7, BLACK)
for m in (0.45, 10.4, 23.95): W.pipe(m, G0, 15.4, 0x8d9094)
W.box('stone', 0, W.L, 0, 0.07, G0 - 0.6, 5.85, PLINTH, 'b')
for i in range(37): m = 0.4 + i * 0.65; W.box('plaster', m - 0.13, m + 0.13, 0, 0.16, 9.28, 9.52, GREY, ''); w.k and plate(w, 'plaster', arched(m, 0.5, 9.62, 9.72, 9.94, 6).difference(arched(m, 0.34, 9.6, 9.72, 9.86, 6)), 0.1, 0.14, STONE_)
W.box('plaster', 0, W.L, 0, 0.1, 9.52, 10.0, GREY, ''); W.mould(0, W.L, 10.0, [(0.1, 0), (0.2, 0.04), (0.22, 0.14), (0.32, 0.22), (0.34, 0.32), (0.0, 0.4)], GREY)
W.box('plaster', 0, W.L, 0, 0.07, 14.72, 15.3, STONE_, ''); W.mould(-0.05, W.L + 0.05, 15.3, [(0.07, 0), (0.14, 0.05), (0.18, 0.18), (0.4, 0.28), (0.44, 0.42), (0.0, 0.5)], STONE_); W.quoins(0.0, 1, 10.45, 14.7, STONE_, w=0.95, h=0.55, p=0.06); W.quoins(W.L, -1, 10.45, 14.7, STONE_, w=0.95, h=0.55, p=0.06)
# (the few steps down the side, with the iron rail along them)
W.done((G0, 9.3, 12.0), 'lr', False)

# ================================================================== the south gable over the back street, and the wing beside it
SA, SB, SC, SD = (494.53, 512.09), (513.75, 506.62), (524.88, 503.12), (520.43, 491.66)
R_ = T.front(S.uv(SA), S.uv(SB), 20.0, G0 - 0.6, BRICK2, part='brick', proud=0.0); r = twin(R_, f); NR = R_.dirs()[0]
SG = Polygon([(0, G0 - 0.6), (0, 16.45), (0.5, 16.45), (3.4, 18.7), (3.4, 19.9), (4.3, 19.9), (10.4, 30.35), (10.4, 31.9), (11.4, 32.45), (12.4, 31.9), (12.4, 30.35), (18.75, 20.2), (19.98, 20.2), (19.98, G0 - 0.6)])
LN = [lancet(m, 1.15, y0, y1 - 0.9, y1) for m, y0, y1 in ((2.0, 11.6, 15.6), (5.0, 13.4, 19.6), (7.4, 13.4, 23.6), (9.8, 13.4, 27.4), (13.0, 13.4, 27.4), (15.4, 13.4, 23.6))]; big = arched(4.6, 1.7, 8.7, 10.7, 11.6); low = rect(8.4, 6.5, 11.0, 9.1); sm = rect(15.2, 6.4, 16.3, 8.6)
fill(R_, 'brick', SG.difference(join(*LN, big, low, sm)), 0.0, BRICK2, 2.0, lift=0.04); fill(R_, 'brick', SG.intersection(rect(-1, 15, 21, 40)), -0.6, BRICK2, 2.5, out=(-NR[0], -NR[1], 0)); rim(R_, 'plaster', SG, -0.66, 0.05, STONE_, keep=lambda s, y: y > 16.0)
plate(R_, 'plaster', SG.difference(SG.buffer(-0.16, join_style='mitre')).intersection(rect(-1, 16.3, 21, 40)), 0.0, 0.05, STONE_, fine=r)
for g in LN: rim(R_, 'brick', g, -0.22, 0.0, DARK, True); fill(R_, 'brick', g, -0.22, dim(BRICK2, 0.92), 1.8)
for m, y in ((5.0, 14.2), (7.4, 14.2), (9.8, 14.2), (13.0, 14.2), (15.4, 14.2), (7.4, 18.4), (9.8, 18.4), (13.0, 18.4), (9.8, 22.4), (13.0, 22.4)):
    g = rect(m - 0.36, y, m + 0.36, y + 1.35); fill(R_, 'glass', g, -0.2, 0x46566a); plate(r, 'wood', join(g.difference(g.buffer(-0.07)), rect(m - 0.03, y, m + 0.03, y + 1.35), rect(m - 0.36, y + 0.65, m + 0.36, y + 0.7)), -0.2, -0.15, FRAME); r.box('plaster', m - 0.45, m + 0.45, -0.22, 0.03, y - 0.09, y, STONE_, '')
for g, nx, ny in ((big, 3, 4), (low, 6, 3), (sm, 2, 4)):
    x0, y0, x1, y1 = g.bounds; rim(R_, 'brick', g, -0.24, 0.0, BRICK2, True); fill(R_, 'glass', g, -0.24, 0x4b5768) if g is not low else glow(R_, r, x0, x1, y0, y1, -0.24); fill(r, 'wood', join(g.difference(g.buffer(-0.08)), *[rect(x0 + (x1 - x0) * i / nx - 0.025, y0, x0 + (x1 - x0) * i / nx + 0.025, y1) for i in range(1, nx)], *[rect(x0, y0 + (y1 - y0) * i / ny - 0.02, x1, y0 + (y1 - y0) * i / ny + 0.02) for i in range(1, ny)]).intersection(g), -0.2, FRAME); R_.box('plaster', x0 - 0.12, x1 + 0.12, 0, 0.1, y0 - 0.12, y0, STONE_, '')
for i in range(5):                                               # (diamonds laid in darker bricks)
    for j in range(2): m, y = 2.4 + 3.3 * i + 1.65 * (j % 2), 12.35 - 1.6 * j; fill(r, 'brick', Polygon([(m - 0.7, y), (m, y - 0.7), (m + 0.7, y), (m, y + 0.7)]).difference(Polygon([(m - 0.52, y), (m, y - 0.52), (m + 0.52, y), (m, y + 0.52)])).difference(join(*LN, big, low, sm)), 0.006, DARK)
R_.box('stone', 0, R_.L, 0, 0.08, G0 - 0.6, 6.1, PLINTH, 'b'); R_.box('wood', 10.85, 11.95, 0, 1.9, 27.9, 29.0, 0x5d4a40, ''); R_.slope('wood', 10.7, 29.0, 11.4, 29.4, 0.1, 2.0, 0x6d5548); R_.slope('wood', 11.4, 29.4, 12.1, 29.0, 0.1, 2.0, 0x6d5548)
R_.k.tube('metal', [R_.P(11.4, -0.3, 32.4), R_.P(11.4, -0.3, 35.0)], 0.03, BLACK, 4); r.box('sheet', 11.4, 12.1, -0.31, -0.29, 34.3, 34.6, 0x8c8462, '')
# the eight-sided stair turret in the corner, with its slits
tc = R_.P(18.6, 0.35, 0)[:2]; ang = math.degrees(math.atan2(R_.d[1], R_.d[0])); O8 = lambda r0: [(tc[0] + r0 * math.cos(math.radians(ang + 22.5 + 45 * i)), tc[1] + r0 * math.sin(math.radians(ang + 22.5 + 45 * i))) for i in range(8)]
def eight(part, r0, r1, y0, y1, col):
    a, b = O8(r0), O8(r1)
    for i in range(8): j = (i + 1) % 8; mx, my = (a[i][0] + a[j][0]) / 2 - tc[0], (a[i][1] + a[j][1]) / 2 - tc[1]; T.face(part, [(*a[i], y0), (*a[j], y0), (*b[j], y1), (*b[i], y1)], col, (mx, my, 0.3 if r1 < r0 else 0))
eight('brick', 1.55, 1.55, G0 - 0.6, 17.2, BRICK2); eight('stone', 1.63, 1.63, G0 - 0.6, 6.1, PLINTH); eight('plaster', 1.66, 1.66, 13.9, 14.3, STONE_); eight('plaster', 1.55, 1.7, 17.0, 17.25, STONE_); eight('pantiles', 1.7, 0.02, 17.25, 19.6, TILE)
for i, (e, y) in enumerate(((0.45, 7.4), (-0.45, 8.6), (0.45, 9.8), (-0.45, 11.0), (0.45, 12.2), (-0.45, 15.0), (0.45, 15.6))): R_.box('glass', 18.6 + e - 0.14, 18.6 + e + 0.14, 1.7, 1.79, y, y + 0.7, 0x3c4250, ''); r.box('plaster', 18.6 + e - 0.2, 18.6 + e + 0.2, 1.7, 1.84, y - 0.08, y, STONE_, '')

V_ = T.front(S.uv(SB), S.uv(SC), 14.1, G0 - 0.6, BRICK, part='brick', proud=0.0); v_ = twin(V_, f); VB = [2.35, 5.0, 7.65, 10.3]
for i, m in enumerate(VB):
    V_.win(m, 1.25, 10.2, 12.0, (2, 4), 'round', 0.62, FRAME, 0.08, 0.09, 0.72, 0.22, 0.0, sill=None, curtain=False); plate(V_, 'brick', arched(m, 1.85, 11.9, 12.0, 12.95).difference(arched(m, 1.27, 11, 12.0, 12.64)), 0, 0.1, BRICK2, fine=v_); V_.box('brick', m - 0.95, m + 0.95, 0, 0.14, 10.02, 10.18, BRICK2, '')
    if i == 0:
        V_.door(m, 1.4, 5.75, 8.3, None, col=DOOR, leaves=2, light=0.45, frame=FRAME, depth=0.25, kind='panel'); V_.lantern(m - 1.0, 7.6, BLACK); V_.lantern(m + 1.0, 7.6, BLACK); V_.box('glass', m - 1.0, m + 1.0, 0, 0.9, 8.62, 8.66, 0xb8ccd6, ''); V_.box('stone', m - 0.95, m + 0.95, 0, 0.5, G0 - 0.5, 5.75, 0xa8a3a0, 'b')
    else: V_.win(m, 1.35, 6.75, 8.75, (3, 4), None, 0, FRAME, 0.08, 0.05, None, 0.22, 0.0, sill=None, curtain=False); V_.box('brick', m - 0.85, m + 0.85, 0, 0.16, 6.55, 6.74, BRICK2, '')
for m in (0.95, 3.68, 6.33, 8.98, 11.45): V_.box('brick', m - 0.2, m + 0.2, 0, 0.12, 6.1, 13.4, BRICK, 'b')
V_.box('stone', 0, V_.L, 0, 0.1, G0 - 0.6, 6.1, 0xa3a2a0, 'b'); V_.box('plaster', 0, V_.L, 0, 0.13, 13.4, 13.75, 0xa9aeaa, ''); V_.mould(-0.1, V_.L + 0.1, 13.75, [(0.13, 0), (0.2, 0.06), (0.24, 0.2), (0.42, 0.3), (0.46, 0.44), (0.0, 0.5)], 0xa9aeaa); V_.pipe(11.2, G0, 13.7, 0x8d9094); V_.done((G0, 9.4), 'lr', False)
E_ = T.front(S.uv(SC), S.uv(SD), 20.0, G0 - 0.6, BRICK, part='brick', proud=0.0); g = Polygon([(0, G0 - 0.6), (0, 14.3), (8.2, 20.4), (E_.L, 17.8), (E_.L, G0 - 0.6)]); fill(E_, 'brick', g, 0, BRICK, 2.5); rim(E_, 'plaster', g, -0.4, 0.05, STONE_, keep=lambda s, y: y > 14.2)
H_ = T.front(S.uv(SD), S.uv((508.55, 493.15)), 17.7, G0 - 0.6, GREY, proud=0.0); [H_.win(m, 1.1, y, y + 1.5, (2, 3), None, 0, FRAME, depth=0.15, curtain=False) for m in (2.0, 5.0, 8.0) for y in (10.0, 13.6)]; H_.done((9.0, 13.0), '', False)

# ================================================================== the roofs, as (along the west side, behind it, height)
X_ = lambda s, dp, y: W.P(s, -dp, y)
def tiles(pts, col=TILE, part='pantiles', cell=3.2, lift=0.0):
    """A plane of a roof cut in squares so its shade can vary, a little fresher along its foot."""
    a, b, c, d = pts; n, m = max(1, round(max(math.dist(a, b), math.dist(d, c)) / cell)), max(1, round(math.dist(a, d) / cell)); at = lambda i, j: tuple((a[e] * (1 - i / n) + b[e] * i / n) * (1 - j / m) + (d[e] * (1 - i / n) + c[e] * i / n) * j / m for e in range(3))
    for i in range(n):
        for j in range(m): T.face(part, [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], mixed(col, 0xb8694f if col == TILE else dim(col, 1.12), 0.1 * ((i * 7 + j * 5) % 4)), (0, 0, 1))


tiles([X_(0.9, -0.5, 15.7), X_(23.7, -0.5, 15.7), X_(23.7, 3.91, 18.53), X_(0.9, 3.91, 18.53)]); tiles([X_(0.9, 3.91, 18.53), X_(23.7, 3.91, 18.53), X_(24.0, 11.61, 31.38), X_(0.9, 11.61, 31.38)]); tiles([X_(24.6, 21.75, 15.2), X_(0.9, 21.75, 15.2), X_(0.9, 11.61, 31.38), X_(24.2, 11.61, 31.38)])
k.tube('pantiles', [X_(0.9, 11.61, 31.4), X_(12, 11.61, 31.4), X_(24.0, 11.61, 31.4)], 0.17, dim(TILE, 0.92), 5); T.face('brick', [X_(1.0, 21.45, 8.5), X_(18, 21.45, 8.5), X_(18, 21.45, 15.45), X_(1.0, 21.45, 15.45)], BRICK2, (0.93, -0.37, 0)); W.gutter(0.9, 23.8, 15.75, 0x8d9094, 0.55)
# the wing: its ridge, the long side to the street, the short one to the yard
wr0, wr1 = X_(18.9, 18.0, 20.3), (*S.uv((521.95, 495.49)), 20.3); s0_, s1_ = (*S.uv((512.6, 507.4)), 14.0), (*S.uv((525.0, 503.55)), 14.0); n0_, n1_ = (*S.uv((508.4, 493.2)), 17.5), (*S.uv((520.2, 491.3)), 17.9); tiles([s0_, s1_, wr1, wr0]); tiles([n1_, n0_, wr0, wr1]); k.tube('pantiles', [wr0, wr1], 0.15, dim(TILE, 0.92), 5)


def dormer(F, s, dp, wd, y0, y1, back, col, roof=TILE, gab=0.5, frame=FRAME, panes=(2, 2), part='plaster', rpart='pantiles'):
    """A small house on a roof: its front `dp` behind a front's face, running `back` metres into the roof."""
    a, b = F.P(s - wd / 2, -dp, 0)[:2], F.P(s + wd / 2, -dp, 0)[:2]; D_ = T.front(a, b, y1, y0, col, part=part, proud=0.0); D_.win(wd / 2, wd * 0.62, y0 + 0.35, y1 - 0.18, panes, None, 0, frame, 0.07, 0.07, depth=0.1, curtain=False); D_.done((), '', False); N_ = F.dirs()[0]
    g = Polygon([(0, y1), (wd, y1), (wd / 2, y1 + gab)]); fill(D_, part, g, 0, col); e = 0.16
    for q0, sg in ((0.0, -1), (wd, 1)): T.face(part, [D_.P(q0, 0, y0), D_.P(q0, -back, y1), D_.P(q0, 0, y1)], col, (sg * F.d[0], sg * F.d[1], 0)); T.face(rpart, [D_.P(q0 + sg * e, e, y1 - e * gab / wd * 2), D_.P(q0 + sg * e, -back - 0.3, y1 - e * gab / wd * 2), D_.P(wd / 2, -back - 0.5, y1 + gab + 0.04), D_.P(wd / 2, e, y1 + gab + 0.04)], roof, (sg * F.d[0] * 0.5, sg * F.d[1] * 0.5, 1))
    D_.slope('plaster', -e, y1 - 0.1, wd / 2, y1 + gab, 0.09, 0.1, STONE_); D_.slope('plaster', wd / 2, y1 + gab, wd + e, y1 - 0.1, 0.09, 0.1, STONE_)


for m, y in ((7.2, 21.0), (11.7, 24.0), (16.1, 21.0)): dormer(W, m, 3.91 + (y - 18.53) / 1.669 - 0.05, 1.6, y, y + 1.9, 1.35, STONE_)
for m in (3.0, 6.3, 9.6): dormer(V_, m, 1.55, 1.25, 15.2, 16.6, 1.75, BRICK)
def stack(p0, a0, l, w_, y0, y1):
    c = T.turn(p0, a0); c.box('brick', -l / 2, l / 2, -w_ / 2, w_ / 2, y0, y1, BRICK, 'b'); c.box('plaster', -l / 2 - 0.1, l / 2 + 0.1, -w_ / 2 - 0.1, w_ / 2 + 0.1, y1, y1 + 0.16, STONE_, '')
    for i in range(round(l / 0.45)): k.lathe('pantiles', *c.P(-l / 2 + 0.24 + 0.45 * i, 0)[:2], [(0.11, y1 + 0.16), (0.09, y1 + 0.5), (0.0, y1 + 0.5)], TILE, 6)


for q_, a_ in (((502.6, 493.0), 23), ((506.4, 502.6), 23)): stack(S.uv(q_), a_, 1.3, 0.7, 26.5, 31.9)

# ================================================================== the Schwab house (1891, rebuilt with the other): brick and pale stone, its own gable of five storeys of ornament
C1, C2, C3, C4 = (511.91, 467.67), (498.28, 473.65), (502.6, 483.5), (516.1, 477.5); PALE = 0xe3e0d9; BR = 0xb4553f; ST = 0xc9c6c0; GP = 0x84838a
Z = T.front(S.uv(C1), S.uv(C2), 13.4, G0 - 0.6, BR, part='brick', proud=0.0); z = twin(Z, f); M_ = Z.L / 2; NZ = Z.dirs()[0]


def pillow(F, q, s0, s1, y0, y1, h=0.5, p=0.1, col=PALE):
    """Courses of stone, each with a raised cushion."""
    n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n; F.box('plaster', s0, s1, 0, p * 0.45, y0, y1, dim(col, 0.9), 'b')
    for i in range(n):
        a, b = y0 + h * i + 0.035, y0 + h * (i + 1) - 0.035; e = 0.09; F.quad('plaster', [(s0 + e, p + 0.05, a + e), (s1 - e, p + 0.05, a + e), (s1 - e, p + 0.05, b - e), (s0 + e, p + 0.05, b - e)], col, F.dirs()[0])
        for pts, o in (([(s0, a), (s1, a), (s1 - e, a + e), (s0 + e, a + e)], (0, -1)), ([(s0, b), (s1, b), (s1 - e, b - e), (s0 + e, b - e)], (0, 1)), ([(s0, a), (s0, b), (s0 + e, b - e), (s0 + e, a + e)], (-1, 0)), ([(s1, a), (s1, b), (s1 - e, b - e), (s1 - e, a + e)], (1, 0))):
            F.quad('plaster', [(*[(u, p * 0.45, v) for u, v in pts[:2]][0],), (*[(u, p * 0.45, v) for u, v in pts[:2]][1],), (pts[2][0], p + 0.05, pts[2][1]), (pts[3][0], p + 0.05, pts[3][1])], col, (F.n[0] + F.d[0] * o[0], F.n[1] + F.d[1] * o[0], o[1]))


def shopbay(F, q, m, door=False):
    """An opening of the ground floor in its flat arch, a scrolled keystone over it."""
    A_ = Polygon([(m - 1.32, 8.28), *[(m + 1.32 * x, 8.3 + 0.46 * (1 - x * x)) for x in (-0.95, -0.7, -0.4, 0, 0.4, 0.7, 0.95)], (m + 1.32, 8.28)]); base = rect(m - 1.18, G0 - 0.6, m + 1.18, 8.3).union(A_)
    g = rect(m - 0.65, 5.75, m + 0.65, 8.1) if door else rect(m - 0.7, 6.5, m + 0.7, 8.18); F.cut(m, *((1.3, 5.75, 8.1) if door else (1.4, 6.5, 8.18)), depth=0.31); fill(F, 'plaster', base.difference(g), 0.03, PALE); rim(F, 'plaster', g, -0.3, 0.03, PALE, True)
    ar = LineString([(m + 1.32 * x, 8.3 + 0.46 * (1 - x * x)) for x in (-1, -0.7, -0.4, 0, 0.4, 0.7, 1)]).buffer(0.09, cap_style='flat', quad_segs=1); plate(F, 'plaster', ar, 0.0, 0.17, PALE, fine=q); plate(F, 'plaster', Polygon([(m - 0.15, 8.5), (m + 0.15, 8.5), (m + 0.2, 8.95), (m - 0.2, 8.95)]), 0, 0.27, PALE, fine=q); q.box('plaster', m - 0.17, m + 0.17, 0.27, 0.33, 8.8, 8.93, PALE, '')
    if door:
        fill(F, 'wood', g, -0.3, DOOR); [plate(q, 'wood', rect(m + e * 0.33 - 0.24, a, m + e * 0.33 + 0.24, b), -0.3, -0.26, dim(DOOR, 1.18)) for e in (-1, 1) for a, b in ((5.9, 6.6), (6.75, 7.55))]; fill(F, 'lamp', rect(m - 0.58, 7.7, m + 0.58, 8.03), -0.28, 0xe9b980, lit=True); q.box('wood', m - 0.03, m + 0.03, -0.3, -0.25, 5.75, 7.65, dim(DOOR, 0.8), 'b'); F.box('stone', m - 0.95, m + 0.95, -0.3, 0.34, G0 - 0.5, 5.75, 0xa8a3a0, 'b')
    else: glow(F, q, m - 0.7, m + 0.7, 6.5, 8.18, -0.3); plate(F, 'wood', g.difference(g.buffer(-0.07)), -0.3, -0.22, FRAME, fine=q); q.box('wood', m - 0.025, m + 0.025, -0.3, -0.25, 6.5, 8.18, FRAME, 'b')


def toothed(F, q, m, w, y0, y1, blind=False, seg=False):
    """An upper window: brown frames in a surround of long and short stones, its sill and small cornice."""
    if not blind: F.win(m, w, y0, y1, (2, 2), None, 0, FRAME, 0.07, 0.09, 0.66, 0.2, 0.0, sill=None, curtain=True)
    h = w / 2
    for e in (-1, 1):
        F.box('plaster', *sorted((m + e * h, m + e * (h + 0.16))), 0, 0.07, y0, y1 + 0.2, PALE, 'b')
        for i in range(4): a = y0 + (y1 - y0) * (i + 0.12) / 4; q.box('plaster', *sorted((m + e * (h + 0.16), m + e * (h + 0.32))), 0, 0.09, a, a + 0.24, PALE, '')
    F.box('plaster', m - h - 0.02, m + h + 0.02, 0, 0.07, y1, y1 + 0.2, PALE, 'lr'); F.box('plaster', m - h - 0.34, m + h + 0.34, 0, 0.16, y0 - 0.2, y0, PALE, '')
    if seg:
        F.mould(m - h - 0.3, m + h + 0.3, y1 + 0.2, [(0.05, 0), (0.2, 0.08), (0.2, 0.16), (0, 0.18)], PALE); sg = Polygon([(m + (h + 0.3) * x, y1 + 0.38 + 0.3 * (1 - x * x)) for x in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)]); plate(F, 'plaster', sg, 0, 0.1, PALE); plate(F, 'plaster', LineString([(m + (h + 0.32) * x, y1 + 0.42 + 0.3 * (1 - x * x)) for x in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)]).buffer(0.06, cap_style='flat', quad_segs=1), 0, 0.22, PALE, fine=q); plate(q, 'plaster', shapely.affinity.scale(disc(m, y1 + 0.49, 0.11, 8), 1.6, 0.9), 0.1, 0.14, SHADE)
    else: F.mould(m - h - 0.32, m + h + 0.32, y1 + 0.2, [(0.05, 0), (0.1, 0.06), (0.2, 0.12), (0.2, 0.22), (0.0, 0.26)], PALE)


def bcor(F, q, s0, s1, y0, y1, p=0.42, step=0.62, ends=True, field=None):
    """A frieze of brick with stone brackets between two mouldings, the cornice over it."""
    h = y1 - y0; F.mould(s0 + 0.05, s1 - 0.05, y0, [(0.0, 0), (0.1, 0.03), (0.12, h * 0.16), (0.02, h * 0.18)], PALE, 'plaster', ends); n = max(2, round((s1 - s0 - 0.3) / step))
    if field is None: field = BR
    F.box('brick' if field == BR else 'plaster', s0 + 0.08, s1 - 0.08, 0, 0.03, y0 + h * 0.16, y0 + h * 0.62, field, '' if ends else 'lr')
    for i in range(n + 1): m = s0 + 0.2 + (s1 - s0 - 0.4) * i / n; F.box('plaster', m - 0.09, m + 0.09, 0, p * 0.55, y0 + h * 0.3, y0 + h * 0.62, PALE, 'b'); q.box('plaster', m - 0.07, m + 0.07, 0, p * 0.3, y0 + h * 0.16, y0 + h * 0.3, PALE, 't')
    F.mould(s0, s1, y0 + h * 0.6, [(0.0, 0), (p * 0.6, h * 0.02), (p * 0.62, h * 0.12), (p * 0.92, h * 0.2), (p, h * 0.27), (p, h * 0.36), (0.0, h * 0.42)], PALE, 'plaster', ends)


def console(F, q, m, y0, y1, w=0.34, p=0.4):
    F.box('plaster', m - w / 2, m + w / 2, 0, p, y1 - (y1 - y0) * 0.42, y1, PALE, 'b'); F.box('plaster', m - w / 2 + 0.03, m + w / 2 - 0.03, 0, p * 0.6, y0 + (y1 - y0) * 0.22, y1 - (y1 - y0) * 0.42, PALE, ''); q.box('plaster', m - w / 3, m + w / 3, 0, p * 0.36, y0, y0 + (y1 - y0) * 0.22, PALE, ''); q.box('plaster', m - w / 5, m + w / 5, p * 0.6, p * 0.72, y0 + (y1 - y0) * 0.26, y1 - (y1 - y0) * 0.45, SHADE, '')


def pil(F, q, m, w, y0, y1, p=0.12):
    """A fluted strip on its base, a leafy head."""
    F.box('plaster', m - w / 2, m + w / 2, 0, p, y0, y1, PALE, 'b'); F.box('plaster', m - w / 2 - 0.06, m + w / 2 + 0.06, 0, p + 0.07, y0, y0 + 0.5, PALE, 'b'); F.box('plaster', m - w / 2 - 0.05, m + w / 2 + 0.05, 0, p + 0.06, y1 - 0.12, y1, PALE, ''); q.box('plaster', m - w / 2 - 0.02, m + w / 2 + 0.02, p, p + 0.05, y1 - 0.42, y1 - 0.12, SHADE, '')
    for e in (-0.25, 0, 0.25): q.box('plaster', m + e * w - 0.035, m + e * w + 0.035, p, p + 0.025, y0 + 0.6, y1 - 0.55, SHADE, '')


def lower(F, q, bays, doors=(), ground=True, first=(), blind=(), cons=()):
    """The two lower floors of any of its sides."""
    L = F.L
    if ground:
        F.zone(G0 - 0.6, 8.95, PALE, 'plaster')
        edges = [0.0] + [e for m in bays for e in (m - 1.2, m + 1.2)] + [L]
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a > 0.15: pillow(F, q, a, b, 6.55, 8.28, 0.43, 0.09); F.box('stone', a, b, 0, 0.18, G0 - 0.6, 6.55, GP, 'b'); b - a > 0.5 and F.mould(a, b, 8.28, [(0.05, 0), (0.18, 0.05), (0.2, 0.14), (0.0, 0.18)], PALE)
        for m in bays: shopbay(F, q, m, m in doors); m in doors or F.box('stone', m - 1.2, m + 1.2, 0, 0.06, G0 - 0.6, 6.0, GP, 'blr') if False else None
    for a, b in ((0.0, 1.05), (L - 1.05, L)): pillow(F, q, a, b, 8.5, 12.62, 0.46, 0.12); F.box('plaster', a - 0.05, b + 0.05, 0, 0.18, 8.46, 8.6, PALE, '')
    for m in first: toothed(F, q, m, 1.05, 10.0, 11.75)
    for m in blind: toothed(F, q, m, 1.45, 9.75, 11.95, True); fill(F, 'brick', rect(m - 0.72, 9.75, m + 0.72, 11.95), 0.012, mixed(BR, 0xd08a70, 0.25))
    bcor(F, q, -0.12, L + 0.12, 12.55, 13.42, 0.5, 0.64); [console(F, q, m, 11.25, 12.6, 0.42, 0.42) for m in cons]


X4 = [M_ - 4.7, M_ - 1.58, M_ + 1.58, M_ + 4.7]; lower(Z, z, X4, (X4[0], X4[3]), True, [M_ - 4.72, M_ - 1.55, M_ + 1.55, M_ + 4.72], (), (M_ - 3.1, M_, M_ + 3.1))
mon = join(strip([(M_ + 0.16, 11.02), (M_, 11.12), (M_ - 0.15, 10.98), (M_ - 0.08, 10.8), (M_ + 0.1, 10.68), (M_ + 0.16, 10.5), (M_, 10.36), (M_ - 0.17, 10.46)], 0.07), rect(M_ - 0.02, 10.3, M_ + 0.03, 11.18)); plate(Z, 'plaster', join(rect(M_ - 0.34, 10.2, M_ + 0.34, 11.2), disc(M_, 11.22, 0.18, 10), disc(M_ - 0.4, 10.75, 0.14, 8), disc(M_ + 0.4, 10.75, 0.14, 8), disc(M_, 10.16, 0.13, 8)), 0, 0.08, PALE, fine=z); plate(z, 'plaster', mon, 0.08, 0.13, SHADE)
Z.done((G0, 8.95), 'lr', False)
# the gable's outline, and its brick
GH = [(0.2, 27.25), (0.45, 26.9), (0.45, 26.6), (1.6, 25.75), (1.6, 25.4), (1.15, 25.3), (1.15, 24.4), (1.4, 24.2), (1.5, 23.9), (2.2, 23.6), (2.75, 23.4), (2.6, 23.1), (2.4, 22.8), (2.4, 21.9), (2.9, 21.7), (3.3, 21.45), (3.65, 21.42), (3.5, 21.1), (3.4, 20.9), (3.4, 20.5), (3.8, 20.1), (4.1, 19.6), (4.65, 19.52), (4.4, 19.1), (4.3, 18.9), (4.95, 17.75), (6.1, 17.5), (5.8, 17.1), (5.75, 16.6), (7.44, 14.2), (7.44, 13.4)]
SGa = Polygon([(M_ - a, b) for a, b in GH] + [(M_ + a, b) for a, b in GH[::-1]]).buffer(0); two = lambda g: join(g, mirror(g, M_))
w2 = two(rect(M_ + 1.05, 13.95, M_ + 2.1, 15.55)); w3 = two(arched(M_ + 0.72, 0.85, 19.5, 20.68, 21.1)); holes_ = join(w2, w3); fill(Z, 'brick', SGa.difference(holes_), 0.0, BR, 1.7, lift=0.05); fill(Z, 'plaster', SGa, -0.6, dim(PALE, 0.95), 2.4, out=(-NZ[0], -NZ[1], 0)); rim(Z, 'plaster', SGa, -0.6, 0.02, PALE, keep=lambda s, y: y > 13.45)
def panes(F, q, g, d=0.2):
    for a in geoms(g): x0, y0, x1, y1 = a.bounds; fill(F, 'glass', a, -d, 0x4b5768); rim(F, 'plaster', a, -d, 0.0, PALE, True); m = (x0 + x1) / 2; plate(F, 'wood', join(a.difference(a.buffer(-0.07)), rect(m - 0.045, y0, m + 0.045, y1), rect(x0, y0 + (y1 - y0) * 0.64, x1, y0 + (y1 - y0) * 0.64 + 0.07)).intersection(a), -d, -d + 0.06, FRAME, fine=q)
panes(Z, z, holes_)
# steps of stone and brick up the raking edges
def rake(a, b, n, w=0.22):
    (x0, y0), (x1, y1) = a, b; g = [strip([(M_ + x0, y0), (M_ + x1, y1)], w, 1)]; dx, dy = (x1 - x0) / n, (y1 - y0) / n
    for i in range(n): xa, ya = x0 + dx * i, y0 + dy * i; g.append(Polygon([(M_ + xa, ya), (M_ + xa + dx, ya + dy), (M_ + xa + dx * 1.0 - 0.02, ya - 0.05), (M_ + xa, ya - 0.05)]) if False else rect(M_ + min(xa, xa + dx) - 0.18, ya + dy * 0.1, M_ + min(xa, xa + dx) + 0.2, ya + dy * 0.62))
    plate(Z, 'plaster', two(join(*g).intersection(join(SGa, strip([(M_ + x0, y0), (M_ + x1, y1)], w, 1)))), 0, 0.09, PALE, fine=z)
rake((7.42, 14.25), (5.78, 16.62), 6); rake((5.0, 17.75), (4.36, 18.9), 3)
F_ = Z
for m in (0, 3.07, 4.83):
    for e in ((1,) if m == 0 else (-1, 1)): pil(Z, z, M_ + e * m, 0.44, 13.45, 17.0)
for e in (-1, 1):
    m = M_ + e * 1.58; h = 0.525
    for q_ in (-1, 1): Z.box('plaster', *sorted((m + q_ * h, m + q_ * (h + 0.15))), 0, 0.07, 13.95, 15.72, PALE, 'b'); [z.box('plaster', *sorted((m + q_ * (h + 0.15), m + q_ * (h + 0.3))), 0, 0.09, 14.05 + 0.42 * i, 14.28 + 0.42 * i, PALE, '') for i in range(4)]
    Z.box('plaster', m - 0.88, m + 0.88, 0, 0.12, 13.5, 13.95, PALE, ''); Z.mould(m - 0.86, m + 0.86, 15.72, [(0.05, 0), (0.22, 0.08), (0.22, 0.16), (0, 0.2)], PALE); cv = [(m + 0.88 * x, 15.92 + 0.34 * (1 - x * x)) for x in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)]; plate(Z, 'plaster', Polygon(cv), 0, 0.1, PALE); plate(Z, 'plaster', LineString(cv).buffer(0.07, cap_style='flat', quad_segs=1), 0, 0.24, PALE, fine=z)
    plate(Z, 'plaster', rect(m - 0.95, 16.48, m + 0.95, 16.98), 0, 0.09, PALE, fine=z)
    A1 = [(M_ + e * 1.53 + 1.32 * math.cos(a), 17.2 + 1.12 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]; plate(Z, 'plaster', LineString(A1).buffer(0.13, cap_style='flat', quad_segs=1).intersection(rect(0, 17.45, 20, 19)), 0, 0.14, PALE, fine=z); console(Z, z, M_ + e * 1.53, 17.9, 18.6, 0.24, 0.26)
    plate(Z, 'plaster', Polygon([(M_ + e * 3.0, 17.52), (M_ + e * 4.7, 17.52), (M_ + e * 3.9, 18.35), (M_ + e * 3.0, 18.5)]), 0, 0.05, PALE); fill(Z, 'brick', Polygon([(M_ + e * 3.2, 17.6), (M_ + e * 4.2, 17.6), (M_ + e * 3.2, 18.3)]), 0.056, BR)
plate(Z, 'plaster', disc(M_, 17.95, 0.2, 10), 0, 0.12, PALE); console(Z, z, M_, 17.5, 18.6, 0.3, 0.26)
bcor(Z, z, M_ - 6.12, M_ + 6.12, 16.98, 17.52, 0.42, 0.7); bcor(Z, z, M_ - 4.67, M_ + 4.67, 18.58, 19.55, 0.44, 0.6); bcor(Z, z, M_ - 2.78, M_ + 2.78, 22.72, 23.42, 0.4, 0.55); [bcor(Z, z, *sorted((M_ + e * 2.35, M_ + e * 3.68)), 20.95, 21.46, 0.34, 0.5) for e in (-1, 1)]; cor = Z.mould(M_ - 1.68, M_ + 1.68, 25.28, [(0.0, 0), (0.12, 0.04), (0.16, 0.12), (0.32, 0.2), (0.34, 0.34), (0.0, 0.38)], PALE)
for e in (-1, 1):
    pil(Z, z, M_ + e * 2.02, 0.4, 19.6, 22.72, 0.14); a3 = [(M_ + e * 0.72 + 0.52 * math.cos(a), 20.72 + 0.48 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]; plate(Z, 'plaster', LineString(a3).buffer(0.11, cap_style='flat', quad_segs=1), 0, 0.12, PALE, fine=z); [Z.box('plaster', *sorted((M_ + e * (0.72 + q_ * 0.44), M_ + e * (0.72 + q_ * 0.64))), 0, 0.1, 19.55, 20.72, PALE, 'b') for q_ in (-1, 1)]; plate(z, 'plaster', Polygon([(M_ + e * 0.62, 21.28), (M_ + e * 0.82, 21.28), (M_ + e * 0.86, 21.6), (M_ + e * 0.58, 21.6)]), 0.0, 0.2, PALE)
    Z.box('plaster', *sorted((M_ + e * 0.05, M_ + e * 1.8)), 0, 0.07, 21.75, 21.88, PALE, ''); vol = join(strip([(M_ + e * 2.5, 21.85), (M_ + e * 2.75, 22.1), (M_ + e * 2.66, 22.45), (M_ + e * 2.45, 22.5)], 0.14)); plate(Z, 'plaster', vol, -0.1, 0.12, PALE)
    vo = strip([(M_ + e * 3.95, 19.62), (M_ + e * 3.75, 20.1), (M_ + e * 3.42, 20.45), (M_ + e * 3.3, 20.8)], 0.2); plate(Z, 'plaster', vo, 0, 0.12, PALE, fine=z); plate(Z, 'plaster', disc(M_ + e * 3.8, 19.88, 0.24, 10), 0, 0.17, PALE, fine=z); plate(z, 'plaster', disc(M_ + e * 3.8, 19.88, 0.1, 6), 0.17, 0.21, SHADE)
    pe = strip([(M_ + e * 2.3, 23.45), (M_ + e * 1.7, 23.62), (M_ + e * 1.32, 24.0), (M_ + e * 1.18, 24.5), (M_ + e * 1.3, 24.9)], 0.2); plate(Z, 'plaster', pe, 0, 0.13, PALE, fine=z); plate(Z, 'plaster', disc(M_ + e * 1.55, 23.85, 0.22, 10), 0, 0.17, PALE, fine=z); Z.box('plaster', *sorted((M_ + e * 0.85, M_ + e * 1.15)), 0, 0.1, 23.45, 25.28, PALE, 'b'); Z.box('plaster', *sorted((M_ + e * 0.42, M_ + e * 0.85)), 0, 0.07, 24.2, 24.42, PALE, '')
    Z.slope('plaster', *((M_ - 1.72, 25.66, M_, 26.58) if e < 0 else (M_, 26.58, M_ + 1.72, 25.66)), 0.16, 0.34, PALE, -0.6)
plate(Z, 'plaster', disc(M_, 24.32, 0.52, 16).difference(disc(M_, 24.32, 0.4, 16)), 0, 0.16, PALE, fine=z); fill(Z, 'plaster', disc(M_, 24.32, 0.41, 12), 0.03, SHADE); z.k.lathe('plaster', *z.P(M_, 0.08, 0)[:2], [(0.16, 24.0), (0.2, 24.08), (0.08, 24.2), (0.14, 24.34), (0.13, 24.48), (0.0, 24.58)], PALE, 8); fill(Z, 'plaster', Polygon([(M_ - 1.5, 25.7), (M_ + 1.5, 25.7), (M_, 26.45)]), 0.06, PALE); Z.box('plaster', M_ - 0.4, M_ + 0.4, -0.6, 0.12, 26.55, 27.12, PALE, 'b'); Z.box('plaster', M_ - 0.5, M_ + 0.5, -0.7, 0.22, 27.12, 27.26, PALE, '')


def vane(c, y0, h, gold=True, big=False):
    """An iron staff with its small rays and buds, a gilded thing turning on it."""
    k.tube('metal', [(*c, y0), (*c, y0 + h)], 0.03 if big else 0.022, BLACK, 4)
    for i, g in enumerate((0.32, 0.5, 0.66, 0.8)): f.lathe('metal', *c, [(0, y0 + h * g - 0.05), (0.055, y0 + h * g), (0, y0 + h * g + 0.05)], GILT if gold and i % 2 else BLACK, 6)
    y = y0 + h * 0.58; r = 0.42 * h / 3 * (1.3 if big else 0.8)
    for i in range(8): a = math.pi * i / 4; e = (c[0] + r * math.cos(a) * Z.d[0], c[1] + r * math.cos(a) * Z.d[1], y + r * math.sin(a)); f.bar('metal', (*c, y), e, 0.016, 0.016, BLACK); f.lathe('metal', e[0], e[1], [(0, e[2] - 0.04), (0.035, e[2]), (0, e[2] + 0.04)], BLACK, 4)
    if big: [f.bar('metal', (*c, y0 + h * 0.3), (c[0] + e * 0.5 * Z.d[0], c[1] + e * 0.5 * Z.d[1], y0 + h * 0.4), 0.02, 0.02, BLACK) for e in (-1, 1)]
    if gold: f.box('sheet', c[0] - 0.22, c[0] + 0.24, c[1] - 0.008, c[1] + 0.008, y0 + h * 0.86, y0 + h * 0.94, GILT, '')


for m, y, h in ((5.42, 17.55, 1.35), (4.3, 19.55, 1.1), (3.42, 21.48, 0.95)):
    for e in (-1, 1): c = Z.P(M_ + e * m, -0.1, 0)[:2]; k.lathe('plaster', *c, [(0.24, y - 0.05), (0.24, y + 0.12), (0.17, y + 0.2), (0.05, y + h), (0.0, y + h + 0.06)], PALE, 4)
for e in (-1, 1): c = Z.P(M_ + e * 2.05, -0.2, 0)[:2]; Z.box('plaster', M_ + e * 2.05 - 0.2, M_ + e * 2.05 + 0.2, -0.45, 0.05, 23.4, 23.75, PALE, 'b'); vane(c, 23.7, 2.3)
vane(Z.P(M_, -0.2, 0)[:2], 27.2, 4.3, True, True)
HAT = fg.man('coat', (((-.28, -.02, 1.16), (-.24, .1, .92)), ((.34, .04, 1.5), (.36, .1, 1.78))), ((-.12, .12), (.14, -.04)), 'brim', .55, .25, 760); BRONZE = 0x5c6f66
for e in (-1, 1): c = Z.P(M_ + e * 7.08, -0.12, 0)[:2]; Z.box('plaster', M_ + e * 7.08 - 0.42, M_ + e * 7.08 + 0.42, -0.6, 0.3, 13.4, 14.15, PALE, 'b'); Z.box('plaster', M_ + e * 7.08 - 0.48, M_ + e * 7.08 + 0.48, -0.66, 0.36, 14.15, 14.27, PALE, ''); fg.stand(k, 'metal', HAT, *c, 14.27, 1.95, (NZ[0] + e * Z.d[0] * 0.4, NZ[1] + e * Z.d[1] * 0.4), BRONZE); p = fg.at(*c, 14.27, 1.95, (NZ[0] + e * Z.d[0] * 0.4, NZ[1] + e * Z.d[1] * 0.4), (.36, .1, 0)); vane(p[:2], 14.3, 4.2)

# its two long sides: the east one down to the street, the west one over the forecourt's roof; a tall dormer on each
def flank(a, b, ground):
    F = T.front(S.uv(a), S.uv(b), 13.4, G0 - 0.6 if ground else 9.0, BR, part='brick', proud=0.0); q = twin(F, f); L = F.L; m0 = L / 2; NF = F.dirs()[0]; XX = [m0 - 2.85, m0, m0 + 2.85]
    lower(F, q, XX, (), ground, (XX[0], XX[2]), (m0,), (m0 - 1.75, m0 + 1.75))
    for m in (1.12, L - 1.12): F.pipe(m, G0 if ground else 9.2, 12.6, 0x33323a)
    F.done((8.95,), 'lr', False); w_, y0, y1 = 2.0, 13.42, 16.75; back = 2.4            # (half the dormer's width)
    F.box('plaster', m0 - w_, m0 + w_, -back, 0.0, y0, y1, PALE, 'b'); o_ = 0.02
    for e in (-1, 1): fill(F, 'brick', rect(m0 + e * 0.95 - 0.2, 14.3, m0 + e * 0.95 + 0.2, 16.4), o_, BR); pil(F, q, m0 + e * 1.62, 0.5, y0, y1, 0.14)
    fill(F, 'brick', rect(m0 - 1.3, 13.55, m0 + 1.3, 14.05), o_, BR); F.box('plaster', m0 - 0.62, m0 + 0.62, 0, 0.12, 13.5, 14.12, PALE, ''); g = rect(m0 - 0.6, 14.35, m0 + 0.6, 16.15); fill(F, 'glass', g, 0.03, 0x4b5768); plate(F, 'wood', join(g.difference(g.buffer(-0.08)), rect(m0 - 0.05, 14.35, m0 + 0.05, 16.15), rect(m0 - 0.6, 15.5, m0 + 0.6, 15.6)), 0.03, 0.1, FRAME, fine=q); plate(F, 'plaster', rect(m0 - 0.8, 14.18, m0 + 0.8, 16.35).difference(g), 0.0, 0.13, PALE, fine=q); F.mould(m0 - 0.95, m0 + 0.95, 14.1, [(0.0, 0), (0.2, 0.04), (0.2, 0.12), (0, 0.16)], PALE)
    F.mould(m0 - 2.2, m0 + 2.2, y1, [(0.0, 0), (0.16, 0.05), (0.2, 0.18), (0.38, 0.28), (0.4, 0.42), (0.0, 0.46)], PALE); F.box('plaster', m0 - 2.2, m0 + 2.2, -back, 0.02, y1, y1 + 0.42, PALE, 'b')
    cv = [(m0 + 1.05 * x, 16.4 + 0.44 * (1 - x * x)) for x in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)]; plate(F, 'plaster', Polygon(cv), 0, 0.2, PALE); y = y1 + 0.42
    g = Polygon([(m0 - 1.35, y), (m0 - 1.05, y + 0.3), (m0 - 0.85, y + 0.8), (m0 - 0.85, y + 1.3), (m0 + 0.85, y + 1.3), (m0 + 0.85, y + 0.8), (m0 + 1.05, y + 0.3), (m0 + 1.35, y)]); fill(F, 'brick', g, -0.05, BR); rim(F, 'plaster', g, -0.6, 0.04, PALE); plate(F, 'plaster', g.difference(g.buffer(-0.17)), -0.05, 0.05, PALE, fine=q); plate(F, 'plaster', disc(m0, y + 0.68, 0.36, 14), -0.05, 0.06, PALE, fine=q); plate(q, 'plaster', disc(m0, y + 0.68, 0.2, 8), 0.06, 0.12, SHADE); fill(F, 'plaster', g, -0.6, PALE, out=(-NF[0], -NF[1], 0))
    F.mould(m0 - 1.1, m0 + 1.1, y + 1.28, [(0.0, 0), (0.14, 0.04), (0.28, 0.12), (0.3, 0.22), (0.0, 0.26)], PALE); F.box('plaster', m0 - 1.0, m0 + 1.0, -0.6, 0.02, y + 1.28, y + 1.52, PALE, 'b'); tr_ = Polygon([(m0 - 1.0, y + 1.5), (m0 + 1.0, y + 1.5), (m0, y + 2.05)]); fill(F, 'plaster', tr_, 0.04, PALE); [F.slope('plaster', *z_, 0.13, 0.28, PALE, -0.6) for z_ in ((m0 - 1.12, y + 1.52, m0, y + 2.12), (m0, y + 2.12, m0 + 1.12, y + 1.52))]
    for e in (-1, 1): plate(F, 'plaster', join(disc(m0 + e * 2.35, 13.75, 0.34, 12), Polygon([(m0 + e * 2.0, 13.45), (m0 + e * 2.6, 13.45), (m0 + e * 2.3, 14.3), (m0 + e * 2.0, 15.3)])), -0.35, 0.05, PALE, fine=None); plate(q, 'plaster', disc(m0 + e * 2.35, 13.75, 0.17, 8), 0.05, 0.12, SHADE); c = F.P(m0 + e * 1.75, -0.15, 0)[:2]; k.lathe('plaster', *c, [(0.24, y - 0.02), (0.24, y + 0.16), (0.16, y + 0.24), (0.04, y + 1.45), (0, y + 1.5)], PALE, 4)
    vane(F.P(m0, -0.3, 0)[:2], y + 2.05, 2.2)
    for e in (-1, 1): T.face('metal', [F.P(m0 + e * 2.2, 0.0, y), F.P(m0 + e * 2.2, -2.8, y), F.P(m0, -3.6, y + 1.35), F.P(m0, -0.5, y + 1.35)], SLATE, (e * F.d[0], e * F.d[1], 1.3))
    return F, q, m0


FE, qe, me = flank(C4, C1, True); FW, qw, mw = flank(C2, C3, False)
# the slate roof, its small lanterns, the rails that hold the snow, the wall behind it
E0, E1, W0_, W1_ = (516.5, 477.9), (511.75, 467.85), (498.45, 473.55), (502.9, 484.0); RA, RB = (505.38, 471.65), (509.15, 480.25); up3 = lambda p, y: (*S.uv(p), y)
tiles([up3(E0, 13.5), up3(E1, 13.5), up3(RA, 24.56), up3(RB, 24.56)], SLATE, 'shingles' if False else 'pavers', 2.6); tiles([up3(W0_, 13.5), up3(W1_, 13.5), up3(RB, 24.56), up3(RA, 24.56)], SLATE, 'pavers', 2.6); k.tube('metal', [up3(RA, 24.6), up3(RB, 24.6)], 0.11, LEAD, 5)
half = FE.L / 2; run = 7.4 if False else 7.25; slope_ = (24.56 - 13.5) / 7.35
for F, q in ((FE, qe), (FW, qw)):
    for m in (F.L / 2 - 2.95, F.L / 2 + 2.95):                    # (white lanterns with pointed hats)
        dp = (19.2 - 13.5) / slope_ - 0.3; F.box('plaster', m - 0.42, m + 0.42, -dp - 1.1, -dp, 18.9, 20.0, PALE, 'b'); fill(F, 'glass', arched(m, 0.36, 19.3, 19.62, 19.8, 8), -dp + 0.012, 0x4b5768); plate(q, 'brick', arched(m, 0.62, 19.2, 19.62, 19.93, 8).difference(arched(m, 0.38, 19.2, 19.62, 19.81, 8)), -dp, -dp + 0.05, BR); c = F.P(m, -dp - 0.5, 0)[:2]
        F.box('plaster', m - 0.52, m + 0.52, -dp - 1.15, -dp + 0.1, 20.0, 20.1, PALE, ''); T.face('metal', [F.P(m - 0.6, -dp + 0.18, 20.08), F.P(m + 0.6, -dp + 0.18, 20.08), (*c, 20.95)], SLATE, F.dirs()[0]); [T.face('metal', [F.P(m + e * 0.6, -dp + 0.18, 20.08), F.P(m + e * 0.6, -dp - 1.3, 20.08), (*c, 20.95)], SLATE, (e * F.d[0], e * F.d[1], 0.7)) for e in (-1, 1)]; vane(c, 20.9, 1.3, False)
    for a, b in ((0.5, F.L / 2 - 2.6), (F.L / 2 + 2.6, F.L - 0.5)): dp = (14.5 - 13.5) / slope_; [q.k.bar('metal', q.P(a, -dp - 0.03 * j, 14.62 + 0.13 * j), q.P(b, -dp - 0.03 * j, 14.62 + 0.13 * j), 0.025, 0.025, BLACK) for j in range(3)]; [q.k.bar('metal', q.P(a + (b - a) * i / 5, -dp, 14.45), q.P(a + (b - a) * i / 5, -dp - 0.06, 14.92), 0.025, 0.025, BLACK) for i in range(6)]
B_ = T.front(S.uv(C3), S.uv(C4), 20, G0 - 0.6, PALE, proud=0.0); b_l = B_.L; pg = Polygon([(-0.1, 9), (-0.1, 14.6), (0.9, 14.6), (b_l / 2 - 0.5, 24.9), (b_l / 2 + 0.5, 24.9), (b_l - 0.9, 14.6), (b_l + 0.1, 14.6), (b_l + 0.1, 9)]); NB = B_.dirs()[0]
fill(B_, 'plaster', pg, 0.05, PALE, 3); fill(B_, 'plaster', pg.intersection(rect(-1, 13.4, 30, 30)), -0.45, PALE, 3, out=(-NB[0], -NB[1], 0)); rim(B_, 'plaster', pg, -0.45, 0.05, LEAD, keep=lambda s, y: y > 14)
for m, y in ((0.4, 14.6), (b_l / 2, 24.9), (b_l - 0.4, 14.6)): B_.box('plaster', m - 0.45, m + 0.45, -0.5, 0.1, y, y + 0.35, PALE, 'b'); B_.box('brick', m - 0.42, m + 0.42, -0.47, 0.07, y + 0.35, y + 0.75, BR, 'b'); B_.box('plaster', m - 0.52, m + 0.52, -0.57, 0.17, y + 0.75, y + 0.9, PALE, '')

# ================================================================== the low grey house between the two at the back, its door with a stone cornice
J1, J2 = (519.4, 488.9), (516.1, 477.6); J = T.front(S.uv(J1), S.uv(J2), 13.2, G0 - 0.6, GREY, proud=0.0); j_ = twin(J, f); m = J.L - 1.9
J.win(m, 1.35, 9.9, 11.7, (2, 2), None, 0, FRAME, 0.08, 0.09, 0.66, 0.16, 0, sill=GREY, curtain=True); J.win(m - 4.4, 1.35, 9.9, 11.7, (2, 2), None, 0, FRAME, 0.08, 0.09, 0.66, 0.16, 0, sill=GREY, curtain=True); J.door(m, 1.25, 5.65, 7.95, None, col=DOOR, leaves=2, light=0.0, frame=FRAME, depth=0.25)
for e in (-1, 1): J.box('plaster', *sorted((m + e * 0.7, m + e * 1.0)), 0, 0.12, G0 - 0.3, 8.1, PALE, 'b')
J.box('plaster', m - 1.0, m + 1.0, 0, 0.12, 7.98, 8.35, PALE, ''); J.mould(m - 1.1, m + 1.1, 8.35, [(0.0, 0), (0.16, 0.05), (0.3, 0.16), (0.32, 0.3), (0.0, 0.34)], PALE); J.box('stone', m - 1.0, m + 1.0, 0, 0.5, G0 - 0.5, 5.65, 0xa8a3a0, 'b'); J.box('stone', 0, J.L, 0, 0.06, G0 - 0.6, 5.95, PLINTH, 'b'); J.mould(-0.1, J.L, 12.9, [(0.0, 0), (0.12, 0.05), (0.16, 0.2), (0.36, 0.32), (0.4, 0.5), (0.0, 0.56)], GREY); J.done((9.0,), 'lr', False)
jr0, jr1 = (*S.uv((514.0, 478.6)), 16.6), (*S.uv((517.0, 490.2)), 16.6); tiles([J.P(0, 0.35, 13.45), J.P(J.L, 0.35, 13.45), jr0, jr1]); tiles([(*S.uv((509.0, 480.6)), 13.4), (*S.uv((513.2, 491.6)), 13.4), jr1, jr0]); T.face('plaster', [J.P(0, 0, 13.3), jr1, (*S.uv((513.2, 491.6)), 13.4)], GREY, (0.3, 1, 0)); tiles([X_(1.0, 21.4, 15.45), X_(12, 21.4, 15.45), (*S.uv((513.2, 491.6)), 13.4), (*S.uv((509.0, 480.6)), 13.4)])


# ================================================================== what a car meets: the houses' own feet, and the piers that stand out before them
RING = [FA, FB, (486.12, 489.33), WA, WB, SA, SB, SC, SD, J1, J2, C4, C1, C2]; on = lambda a, b, m: (a[0] + (b[0] - a[0]) * m / math.dist(a, b), a[1] + (b[1] - a[1]) * m / math.dist(a, b))
S.wall(*[on(FA, FB, X + GW / 2), *RING[1:4], on(WA, WB, D5[2] - 1.5)][::-1], top=12.0); S.wall(*[on(WA, WB, D5[2] + 1.5), *RING[4:], FA, on(FA, FB, X - GW / 2)][::-1], top=12.0)      # (open at the great door and at the side one: melngalvjiin.py)
for s0, s1 in ((2.75, 4.02), (6.95, 8.2)): S.wall(*[W4 for W4 in ((FA[0] + P.d[0] * a + P.n[0] * o, FA[1] + P.d[1] * a + P.n[1] * o) for a, o in ((s1, 0.0), (s1, 0.5), (s0, 0.5), (s0, 0.0)))], top=12.0)
S.clear(*[(x + (3 if x > 503 else -3), y + (3 if y > 491 else -3)) for x, y in RING]); S.bare(480, 466, 527, 514)

if __name__ == '__main__':
    import sys
    gone(S, M, RING)
    if 'draft' not in sys.argv: k.shade(1.6, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k]); lighter(k, f)
    outward(S)
    S.save({'main': k, 'fine': f})
