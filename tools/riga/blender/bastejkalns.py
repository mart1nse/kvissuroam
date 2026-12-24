"""The gardens along Riga's city canal: the Opera's parterre between its two sand paths with the Nymph's fountain, hedges, benches, flags and bronzes; the clock where everybody
meets; the canal bridge of Brivibas bulvaris and the small bridges over the canal; Bastejkalns with its figures, pavilion and stone paths. Places are read off the city's
air photo and 3D model, the figures after what stands there in strong simple shapes."""
import json
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import linemerge, unary_union

from riga import *
import parts
from flatwork import gone
from greenkit import BR, LAWN, LEAF, Green
from statue import Field, joined

VEC = json.load(open('public/data/riga/vectors.json')); DECKS = VEC['decks']
O = (880.0, 60.0); S = Site('bastejkalns', O, 5.0); k, f = Kit(S.y0), Kit(S.y0); COP = 0xa9cabb; WATER = 0xe6f4f6
# ================================================================ the Opera's garden, in the Opera's own frame (tools/riga/blender/opera.py): u along its front, v out from it
OP = (945.0, 232.0); t = S.turn(k, OP, 151.9, f); q = t.small(); g_ = Green(S, k, f, t, OP); gy, W, noise = g_.gy, g_.W, g_.noise
# the red and pale stripes between the Opera's bed and the garden
for a, b in ((2.0, 3.4), (5.4, 6.9), (8.9, 10.3), (12.4, 13.8), (15.9, 17.3), (19.3, 20.7)): g_.carpet(sbox(a, 41.1, b, 46.0), 0xd99a8c, 0.03, 'pavers')
# the parterre: a carpet of flowers, two lawns cut like butterflies, a round bed in the middle
m, vm = 11.45, 70.6; FU = sbox(3.6, 47.6, 19.4, 91.2)
def wing(s):
    """One lawn: narrow at the waist, two rounded wings, from the middle bed outwards (s: to the Opera or to the fountain)."""
    P = [(0, 7.0), (2.4, 7.2), (4.6, 8.4), (6.3, 10.8), (6.6, 13.6), (5.4, 16.0), (3.2, 16.6), (1.7, 15.2), (0.8, 13.4)]; C = [(m + a, vm + s * b) for a, b in P] + [(m - a, vm + s * b) for a, b in P[::-1]]; return Polygon(C).buffer(0).buffer(0.5, 3).buffer(-0.5, 3)
G1, G2 = wing(-1), wing(1); C1 = Point(m, vm).buffer(4.7, 8); C2 = Point(m, vm).buffer(3.6, 8); C3 = Point(m, vm).buffer(1.6, 6); E1, E2 = G1.buffer(0.55, 3), G2.buffer(0.55, 3); C0 = Point(m, vm).buffer(5.3, 8)
up = lambda u, v: 0.1 * max(0.0, 1 - ((u - m) / 8) ** 2); drift = lambda A, w=2.2: lambda u, v: A[int((noise(u * w, v * w) + 0.24 * noise(v * w * 2.3 + 3, u * w * 2.1)) * 0.8 * len(A)) % len(A)]
BED = [(FU.difference(E1.union(E2).union(C0)), drift((0xc05f9f, 0xdf86b4, 0x9874c8, 0xe9a6c6)), 0.06, 0.52), *[(b.difference(a), (0xfdfbf4, 0xfff3d8), 0.1, 0.3) for a, b in ((G1, E1), (G2, E2))], (C0.difference(C1), (0xfdfbf4, 0xfff3d8), 0.12, 0.32),
       (C1.difference(C2), (0xe0533f, 0xef7a52, 0xd8465a), 0.18, 0.36), (C2.difference(C3), (0xf4b93c, 0xf8d05e, 0xf2a63a), 0.26, 0.36), (C3, (0x7d62c4, 0x9a7ed6), 0.36, 0.34)]
for A, c, y, w in BED:                                                               # (from afar one soft colour each, near by tufts and petals: greenkit.py bloom)
    for i in range(6 if callable(c) else 1):                                         # (the wide bed in squares: one sheet over all of it stood up through the tufts where the lawn sinks)
        for j in range(15 if callable(c) else 1): g_.carpet(A.intersection(sbox(3.6 + 2.65 * i, 47.6 + 2.91 * j, 6.25 + 2.65 * i, 50.51 + 2.91 * j)) if callable(c) else A, (lambda u, v, c=c: mixed(0x7fa06e, c(u, v), 0.5)) if callable(c) else mixed(0x7fa06e, c[0], 0.62), y, 'paint', 1.5, up)
    g_.bloom(A, c, y + 0.03, w, up, 0.12 if w > 0.4 else 0.1)
g_.edge(FU, 0.1, 0xd8d0c4)
for A, y in ((C3, 0.36), (C2, 0.26), (C1, 0.18), (C0, 0.12)): g_.edge(A, y + 0.1, 0x7fa06e, 1, 'paint', 1.2, -0.05)
for a in (G1, G2): g_.carpet(a, LAWN, 0.07, 'lawn', 2.0, up)
y = gy(m, vm) + 0.4; t.lathe('plaster', m, vm, [(0.44, y - 0.1), (0.42, y + 0.06), (0.3, y + 0.15), (0.2, y + 0.3), (0.19, y + 0.5), (0.27, y + 0.56), (0.36, y + 0.62), (0.56, y + 0.8), (0.68, y + 1.0), (0.74, y + 1.02), (0.74, y + 1.08), (0.6, y + 1.08), (0.0, y + 1.0)], 0xf3eee4, 18); t.lathe('paint', m, vm, [(0.62, y + 1.04), (0.46, y + 1.2), (0.22, y + 1.35), (0, y + 1.39)], 0x6f9660, 10)
for i in range(130):
    a, b = g_.r.uniform(0, 6.28), 0.64 * g_.r.uniform(0, 1) ** 0.5; c, s_, z, h = math.cos(a), math.sin(a), g_.r.uniform(0.045, 0.075), y + 1.42 - 0.36 * (b / 0.6) ** 2; e = g_.r.uniform(0, 1.5); P = lambda w: (m + b * c + z * math.cos(e + w), vm + b * s_ + z * math.sin(e + w), h + 0.02 * math.sin(3 * w) - 0.5 * z * math.cos(e + w - a) * b / 0.6)
    q.face('sheet', [P(w * math.pi / 2) for w in range(4)], (0xe0533f, 0xf0bdd4, 0xfdfbf4, 0xd8568e, 0x8fb078)[i % 5], (0.5 * c * b, 0.5 * s_ * b, 1))
g_.hedge(3.6, 19.4, 46.1, 47.5, 0.55); g_.hedge(-16.8, -1.4, 46.3, 47.6, 0.8); g_.hedge(24.3, 40.2, 46.3, 47.6, 0.8)
for v in (54, 63, 78, 86): g_.bench(-1.35, v, -90); g_.bench(24.3, v, 90)
# ---------------------------------------------------------------- the fountain: a stone pool, four boys on dolphins, the Nymph with her shell and the water falling from it
fc = (10.5, 102.5); RP = 4.75; rnd = lambda r, n: [(fc[0] + r * math.cos(2 * math.pi * i / n), fc[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
gf = float(np.mean([gy(*a) for a in rnd(7.4, 16)])); S.plan['level'] = [[round(gf, 2), *[round(c, 2) for a in rnd(6.9, 20) for c in W(*a)]]]                            # (the map digs its own pool out here: the ground laid level again under this one)
t.lathe('stone', *fc, [(RP + 0.45, gf - 0.4), (RP + 0.45, gf + 0.16), (RP + 0.28, gf + 0.2), (RP + 0.22, gf + 0.46), (RP + 0.36, gf + 0.5), (RP + 0.36, gf + 0.62), (RP - 0.12, gf + 0.64), (RP - 0.12, gf + 0.1)], 0xddd5cb, 36, False); t.lathe('glass', *fc, [(RP - 0.1, gf + 0.42), (2.4, gf + 0.43), (0, gf + 0.43)], 0x86b9c4, 36)
t.lathe('stone', *fc, [(1.5, gf + 0.1), (1.45, gf + 0.62), (1.1, gf + 0.72), (0.95, gf + 1.0), (0.62, gf + 1.2), (0.56, gf + 1.75), (0.74, gf + 1.9), (0.74, gf + 2.0), (0.0, gf + 2.02)], 0xd2cac0, 16)
for i in range(4):
    a = math.pi / 4 + i * math.pi / 2; ca, sa = math.cos(a), math.sin(a); z = lambda r, s, y: (fc[0] + ca * r - sa * s, fc[1] + sa * r + ca * s, gf + y); c = z(1.75, 0, 0.8)
    R = Field((c[0] - 0.8, c[1] - 0.8, gf + 0.38), (c[0] + 0.8, c[1] + 0.8, gf + 1.8), 0.032); R.limb([z(2.4, 0, 0.62), z(2.0, 0, 0.74), z(1.6, 0.05, 0.62), z(1.35, 0.1, 0.72), z(1.2, 0.05, 1.05)], [0.13, 0.2, 0.16, 0.1, 0.05], 0.04); R.limb([z(1.2, -0.2, 1.12), z(1.2, 0.05, 1.05), z(1.2, 0.28, 1.12)], 0.05, 0.03); R.person(z(1.85, 0, 0)[:2], gf + 0.6, 0.86, math.degrees(a), arms=(((0.2, 0.08, 0.66), (0.16, 0.2, 0.62)), ((0.2, 0.08, 0.66), (0.24, 0.12, 0.92))), feet=((0.15, 0.1), (0.15, 0.1)), broad=1.25, hair=True)
    R.cast(q, 'plaster', COP, 700, 1, 0.4); t.lathe('plaster', *z(1.75, 0, 0)[:2], [(0.42, gf + 0.3), (0.4, gf + 0.5), (0.0, gf + 0.62)], 0xb9b4aa, 8); e = [z(2.5 + 0.28 * j, 0, 0.66 + 0.32 * j - 0.115 * j * j) for j in range(5)]; q.tube('milk', e, 0.03, WATER, 5)
y = gf + 2.0; R = Field((fc[0] - 0.75, fc[1] - 0.75, y - 0.02), (fc[0] + 0.75, fc[1] + 0.75, y + 2.75), 0.034); R.person(fc, y, 1.95, -90, robe=0.12, folds=7, hair=True, turn=12, nod=-0.05, arms=(((0.21, 0.0, 0.93), (0.13, 0.02, 1.13)), ((0.21, 0.0, 0.93), (0.13, 0.02, 1.13)))); R.cast(t, 'plaster', COP, 2000, 1, 0.4); top = y + 2.2
for i in range(14):                                                                  # (the shell over her head, its ribs, water in thin threads from its edge)
    a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14; mi = (a + b) / 2; P = lambda r, a, y: (fc[0] + r * math.cos(a), fc[1] + r * math.sin(a), y)
    for (r0, y0), (r1, y1) in (((0.06, top), (0.42, top + 0.08)), ((0.42, top + 0.08), (0.72, top + 0.3))): t.face('plaster', [P(r0, a, y0), P(r0, b, y0), P(r1, b, y1), P(r1, a, y1)], COP if i % 2 else dim(COP, 0.9), (math.cos(mi) * 0.5, math.sin(mi) * 0.5, -1)); t.face('plaster', [P(r0, a, y0 + 0.04), P(r0, b, y0 + 0.04), P(r1, b, y1 + 0.02), P(r1, a, y1 + 0.02)], COP, (0, 0, 1))
    for e in (a, mi): r_ = 0.09; q.tube('milk', [P(0.74 + (0.1 + 0.33 * j) * 0.45 * (j > 0), e, top + 0.28 - (top + 0.28 - gf - 0.45) * (j / 3) ** 2) for j in range(4)], 0.016, WATER, 3)
q.lathe('milk', *fc, [(0.05, top + 0.1), (0.045, top + 0.7), (0.0, top + 0.9)], WATER, 6)
for i in range(18): a, b = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18; S.wall(W(fc[0] + 5.0 * math.cos(b), fc[1] + 5.0 * math.sin(b)), W(fc[0] + 5.0 * math.cos(a), fc[1] + 5.0 * math.sin(a)), top=gf + 0.7, half=0.2, both=True)
for a0 in (18, 108, 198, 288):                                                       # (four curved stone seats round it)
    P = lambda r, a, y: (fc[0] + r * math.cos(a), fc[1] + r * math.sin(a), gy(fc[0] + r * math.cos(a), fc[1] + r * math.sin(a)) + y)
    for i in range(6):
        a, b = math.radians(a0 + 9 * i), math.radians(a0 + 9 * (i + 1)); mi = (a + b) / 2; t.face('stone', [P(6.6, a, 0.46), P(6.6, b, 0.46), P(7.15, b, 0.46), P(7.15, a, 0.46)], 0xe2dcd3, (0, 0, 1))
        for r, s in ((6.6, -1), (7.15, 1)): t.face('stone', [P(r, a, -0.1), P(r, b, -0.1), P(r, b, 0.46), P(r, a, 0.46)], 0xcfc9c0, (s * math.cos(mi), s * math.sin(mi), 0))
    for a, s in ((a0, -1), (a0 + 54, 1)): a = math.radians(a); t.face('stone', [P(6.6, a, -0.1), P(7.15, a, -0.1), P(7.15, a, 0.46), P(6.6, a, 0.46)], 0xcfc9c0, (-math.sin(a) * s, math.cos(a) * s, 0))
    p = [W(fc[0] + 6.87 * math.cos(math.radians(a0 + 18 * i)), fc[1] + 6.87 * math.sin(math.radians(a0 + 18 * i))) for i in range(4)][::-1]; S.wall(*p, top=gf + 0.5, half=0.28, both=True)
RED, PALE = 0xa8434f, 0xfaf7f2; LV = ((0.4, RED), (0.2, PALE), (0.4, RED)); g_.flag(-22.4, 42.6, LV); g_.flag(-19.9, 42.6, ((0.5, 0x6fa3d8), (0.5, PALE))); g_.flag(-17.4, 42.6, LV)
# ---------------------------------------------------------------- bronze among the lawns: the mayor, his wife with her sunshade and their dog; the composer (the dancer: by the footbridge below)
HAT = lambda c, r=0.25, h=0.13: (lambda R: (R.egg((c[0], c[1], c[2]), (r, r, 0.03), 0.015), R.egg((c[0], c[1], c[2] + h * 0.6), (r * 0.52, r * 0.52, h), 0.02)))
g_.carpet(Point(-22.8, 68.0).buffer(2.3, 5), 0xd6cfc6, 0.04, 'slabs')
g_.cast((-23.35, 68.1), 1.85, 40, 1300, lambda R, y: HAT((-23.33, 68.12, y + 1.82))(R), feet=((0.06, 0.1), (0.05, -0.05)), arms=(((0.17, -0.01, 0.62), (0.15, 0.1, 0.5)), ((0.18, 0.0, 0.62), (0.2, 0.08, 0.52))), broad=1.08, cape=0.0)
g_.cast((-22.45, 68.85), 1.7, 40, 1500, lambda R, y: (HAT((-22.42, 68.88, y + 1.66), 0.24, 0.09)(R), R.limb([(-22.02, 69.2, y + 1.0), (-22.0, 69.3, y + 2.02)], 0.02, 0.01), R.egg((-22.0, 69.3, y + 1.98), (0.48, 0.48, 0.14), 0.02), R.egg((-22.0, 69.3, y + 1.86), (0.5, 0.5, 0.13), 0.01, less=True)), wide=0.66, robe=0.19, hair=True, arms=(((0.17, 0.02, 0.62), (0.12, 0.13, 0.6)), ((0.2, 0.03, 0.62), (0.28, 0.1, 0.62))))
dg = (-21.6, 67.4); y = gy(*dg); a = math.radians(40); c_, s_ = math.cos(a), math.sin(a); B = lambda x, z, h: (dg[0] + x * c_ - z * s_, dg[1] + x * s_ + z * c_, y + h); R = Field((dg[0] - 0.7, dg[1] - 0.7, y), (dg[0] + 0.7, dg[1] + 0.7, y + 0.85), 0.024)
R.egg(B(0, 0, 0.4), (0.3, 0.15, 0.16), 0.04, 40); R.limb([B(0.2, 0, 0.46), B(0.34, 0, 0.6)], 0.09, 0.05); R.egg(B(0.38, 0, 0.64), (0.12, 0.1, 0.1), 0.04, 40); R.limb([B(0.44, 0, 0.62), B(0.56, 0, 0.58)], [0.055, 0.035], 0.03); R.limb([B(-0.26, 0, 0.48), B(-0.38, 0, 0.62), B(-0.3, 0, 0.7)], [0.05, 0.04, 0.02], 0.02)
for x, z in ((0.2, 0.08), (0.2, -0.08), (-0.2, 0.08), (-0.2, -0.08)): R.limb([B(x, z, 0.35), B(x, z, 0.03)], [0.055, 0.035], 0.03)
for z in (0.08, -0.08): R.limb([B(0.34, z, 0.7), B(0.3, z * 1.5, 0.56)], [0.035, 0.03], 0.02)
R.cast(q, 'plaster', BR, 600, 1, 0.4)
y = gy(39.8, 91.7); t.box('stone', 39.3, 40.3, 91.2, 92.2, y - 0.2, y + 0.25, 0xc9c3bc, 'b'); t.box('stone', 39.5, 40.1, 91.4, 92.0, y + 0.25, y + 1.75, 0xbfb6ae, 'b'); S.post(*W(39.8, 91.7), 0.7, y + 2)
R = Field((39.3, 91.2, y + 1.74), (40.3, 92.2, y + 2.7), 0.024); R.egg((39.8, 91.7, y + 1.86), (0.3, 0.19, 0.24), 0.05); R.head((39.8, 91.74, y + 2.34), 0.42, 150, 0.0, beard=True, hair=True); R.cast(q, 'plaster', BR, 700, 1, 0.4)
S.clear(*[W(*a) for a in ((3.4, 45.8), (19.6, 45.8), (19.6, 91.4), (3.4, 91.4))]); S.clear(*[W(fc[0] + 5.4 * math.cos(math.radians(30 * i)), fc[1] + 5.4 * math.sin(math.radians(30 * i))) for i in range(12)])

# ================================================================ the clock where everybody meets: five lit panels on every side, a band of red light, four faces of an hour
BLACK, IRON, OPAL = 0x4b4644, 0x4d5f57, 0xfff3dc; CL = (811.6, 125.0); y = M.ground(*CL); INK = 0x8a3a44
c4 = S.turn(k, CL, 131, f); c4.box('stone', -0.62, 0.62, -0.62, 0.62, y - 0.3, y + 0.12, 0x6d6662); c4.box('stone', -0.5, 0.5, -0.5, 0.5, y + 0.12, y + 1.2, 0x5d5653); c4.box('stone', -0.56, 0.56, -0.56, 0.56, y + 1.2, y + 1.3, 0x6d6662)
c4.box('paint', -0.4, 0.4, -0.4, 0.4, y + 1.3, y + 6.25, BLACK, 'bt'); c4.box('paint', -0.5, 0.5, -0.5, 0.5, y + 6.15, y + 6.25, BLACK, ''); c4.box('paint', -0.44, 0.44, -0.44, 0.44, y + 6.25, y + 6.85, BLACK, 'bt'); c4.box('paint', -0.58, 0.58, -0.58, 0.58, y + 6.85, y + 7.86, BLACK, ''); c4.box('paint', -0.68, 0.68, -0.68, 0.68, y + 7.86, y + 7.96, BLACK, ''); c4.box('paint', -0.5, 0.5, -0.5, 0.5, y + 7.96, y + 8.06, BLACK, 'b')
star = [((-1, 0), (1, 0)), ((0, -1), (0, 1)), ((-0.72, -0.72), (0.72, 0.72)), ((-0.72, 0.72), (0.72, -0.72))]
SIGNS = (star + [((-0.42, 0), (0, 0.42)), ((0, 0.42), (0.42, 0)), ((0.42, 0), (0, -0.42)), ((0, -0.42), (-0.42, 0))],                                                     # the morning star
         [((0, -1), (0, 1)), ((-0.7, 0.95), (0, 0.25)), ((0.7, 0.95), (0, 0.25)), ((-0.7, 0.3), (0, -0.4)), ((0.7, 0.3), (0, -0.4)), ((-0.7, -0.35), (0, -1)), ((0.7, -0.35), (0, -1))],     # Laima's broom
         [((-1, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, -1), (-1, 0)), ((-0.5, 0), (0.5, 0)), ((0, -0.5), (0, 0.5))],                                      # the sun
         [((-0.8, -1), (0.25, 0.5)), ((0.8, -1), (-0.25, 0.5)), ((0.25, 0.5), (-0.1, 1)), ((-0.1, 1), (-0.6, 0.6)), ((-0.25, 0.5), (0.1, 1)), ((0.1, 1), (0.6, 0.6))],           # the crossed ears of corn
         [((-0.9, 0), (0.9, 0)), ((0, -0.9), (0, 0.9)), ((-0.9, -0.3), (-0.9, 0.3)), ((0.9, -0.3), (0.9, 0.3)), ((-0.3, 0.9), (0.3, 0.9)), ((-0.3, -0.9), (0.3, -0.9))])                  # the cross of crosses
def stroke(t, a, b, w, o, col, part='paint', lit=False):
    """A flat stroke from a to b (u, y) on a face at v = o."""
    l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; p, r = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2; t.face(part, [(a[0] + p, o, a[1] + r), (b[0] + p, o, b[1] + r), (b[0] - p, o, b[1] - r), (a[0] - p, o, a[1] - r)], col, (0, 1, 0), lit)
for j in range(4):
    s = S.turn(k, CL, 131 + 90 * j, f)
    for i in range(5):
        y0 = y + 5.26 - 0.97 * i; s.face('lamp', [(-0.33, 0.406, y0), (0.33, 0.406, y0), (0.33, 0.406, y0 + 0.83), (-0.33, 0.406, y0 + 0.83)], OPAL, (0, 1, 0), True); s.box('paint', -0.44, 0.44, 0.38, 0.45, y0 - 0.11, y0 - 0.03, BLACK, 'b')
        for a, b in SIGNS[i]: stroke(s, (a[0] * 0.23, y0 + 0.415 + a[1] * 0.3), (b[0] * 0.23, y0 + 0.415 + b[1] * 0.3), 0.055, 0.418, INK)
    parts.hold(0.1); s.face('lamp', [(-0.42, 0.446, y + 6.31), (0.42, 0.446, y + 6.31), (0.42, 0.446, y + 6.79), (-0.42, 0.446, y + 6.79)], 0xf0344c, (0, 1, 0), True); parts.hold(1.0)
    for q in (0.12, 0.25, 0.38): stroke(s, (-0.36, y + 6.31 + q), (0.36, y + 6.31 + q), 0.035, 0.455, 0xffc9b8, 'lamp', True)
    cy = y + 7.36; ring = lambda r, n=24: [(r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for r, o, c in ((0.47, 0.586, 0xc9c3bb), (0.43, 0.592, OPAL)): p = ring(r); [s.face('lamp' if r < 0.45 else 'paint', [(0, o, cy), (*p[i][:1], o, p[i][1]), (p[(i + 1) % 24][0], o, p[(i + 1) % 24][1])], c, (0, 1, 0), r < 0.45) for i in range(24)]
    for h in range(12): a = math.pi * h / 6; r0 = 0.3 if h % 3 == 0 else 0.34; stroke(s, (r0 * math.sin(a), cy + r0 * math.cos(a)), (0.4 * math.sin(a), cy + 0.4 * math.cos(a)), 0.045 if h % 3 == 0 else 0.025, 0.6, BLACK)
    for a, l, w in ((-0.96, 0.22, 0.045), (1.05, 0.34, 0.03)): stroke(s, (-0.06 * math.sin(a), cy - 0.06 * math.cos(a)), (l * math.sin(a), cy + l * math.cos(a)), w, 0.606, BLACK)
r = 0.62; p = [S.turn(k, CL, 131).P(a, b) for a, b in ((-r, r), (r, r), (r, -r), (-r, -r), (-r, r))]; S.wall(*[(a + O[0], b + O[1]) for a, b in p], top=y + 3); S.clear(*[(CL[0] + 3 * math.cos(i), CL[1] + 3 * math.sin(i)) for i in range(6)])

# ================================================================ the pavilion behind it: a white colonnade round pink walls, a glass winter garden at its back
PO = (835.4, 105.8); p = S.turn(k, PO, 131, f); q = p.small(); gp = Green(S, k, f, p, PO, 3); FL, WH, PINKW = 4.98, 0xfbf8f2, 0xeec2b4; L, D = 17.2, 9.6
p.box('slabs', -0.45, L + 0.45, -D - 0.2, 0.45, 4.2, FL, 0xe4ddd4, 'b'); p.box('stone', -0.8, L + 0.8, 0.45, 0.8, 4.2, 4.86, 0xd9d2c8, 'b'); S.slab([gp.W(*a) for a in ((-0.8, -D), (L + 0.8, -D), (L + 0.8, 0.8), (-0.8, 0.8))], FL)
CW = [(0.3 + (L - 0.6) * i / 7, -0.12) for i in range(8)] + [(u, -0.12 - 2.35 * i) for u in (0.3, L - 0.3) for i in (1, 2, 3)]
for u, v in CW: p.column(u, v, FL, 8.72, 0.21, WH, 'doric', 10); S.post(*gp.W(u, v), 0.27, 8.7)
w0, w1, wv = 1.95, L - 1.95, -2.0; F = p.front((w0, wv), (w1, wv), 8.72, FL, PINKW)
for i in range(6):
    s = (w1 - w0) * (i + 0.5) / 6
    if i in (1, 4): F.door(s, 1.25, FL, FL + 3.05, light=0.72, col=WH, case=0.14, cc=WH, leaves=2)
    else: F.win(s, 1.35, FL + 0.55, FL + 3.05, panes=(4, 6), frame=WH, case=0.14, cc=WH, sill=WH, mull=0.07, lit=0xffe6bd if i in (2, 5) else None); b = p.P(w0 + s, 0); q.box('wood', w0 + s - 0.72, w0 + s + 0.72, wv + 0.06, wv + 0.34, FL + 0.3, FL + 0.52, WH, ''); [gp.plant(w0 + s + g_.r.uniform(-0.65, 0.65), wv + 0.2, FL + 0.5, 0.2, 0.12, LEAF, (0xe8765f, 0xf0bdd4, 0xffffff)[e % 3], 3, 0.08) for e in range(11)]
F.zone(FL, FL + 0.22, 0xd9c9bf, 'stone'); F.done()
for a, b in (((w1, wv), (w1, -D)), ((w0, -D), (w0, wv))):
    F = p.front(a, b, 8.72, FL, PINKW)
    for s in (1.6, 4.0, 6.2): F.win(s, 1.35, FL + 0.55, FL + 3.05, panes=(4, 6), frame=WH, case=0.14, cc=WH, sill=WH, mull=0.07)
    F.zone(FL, FL + 0.22, 0xd9c9bf, 'stone'); F.done()
R4 = [(0.02, 0.12), (L - 0.02, 0.12), (L - 0.02, -D), (0.02, -D)]; p.face('plaster', [(u, v, 8.7) for u, v in R4], 0xf3efe8, (0, 0, -1)); p.entablature(R4, 8.7, 9.28, WH, 0.42, blocks=False); p.blocks(R4, 9.08, 0.065, 0.13, 0.2, 0.26, WH); RF = 0xc4c8ca; E = [(-0.45, 0.6), (L + 0.45, 0.6), (L + 0.45, -D - 0.45), (-0.45, -D - 0.45)]; Q1, Q2 = (4.4, -4.7, 10.72), (12.8, -4.7, 10.72); e = [(*a, 9.3) for a in E]
for P, o in (([e[0], e[1], Q2, Q1], (0, 0.3, 1)), ([e[1], e[2], Q2], (0.3, 0, 1)), ([e[2], e[3], Q1, Q2], (0, -0.3, 1)), ([e[3], e[0], Q1], (-0.3, 0, 1))): p.face('paint', P, RF, o)
for a, b in ((e[0], Q1), (e[1], Q2), (e[2], Q2), (e[3], Q1), (Q1, Q2)): p.bar('paint', (*a[:2], a[2] + 0.03), (*b[:2], b[2] + 0.03), 0.09, 0.07, dim(RF, 1.05), 'az')
for i in range(1, 24):
    u = -0.45 + (L + 0.9) * i / 24; yr = min(1, (u + 0.45) / 4.85, (L + 0.45 - u) / 4.85); vr = 5.3 * yr
    for s, v in ((1, 0.6), (-1, -D - 0.45)): q.bar('paint', (u, v, 9.32), (u, v - s * vr, 9.32 + 1.42 * yr), 0.035, 0.045, dim(RF, 0.93), 'az')
for i in range(1, 9):
    v = 0.6 - (D + 1.05) * i / 9; yr = 1 - abs(v + 4.72) / 5.32
    for s, u in ((1, -0.45), (-1, L + 0.45)): q.bar('paint', (u, v, 9.32), (u + s * 4.85 * yr, v, 9.32 + 1.42 * yr), 0.035, 0.045, dim(RF, 0.93), 'az')
S.wall(*[gp.W(*a) for a in ((w0, wv), (w1, wv), (w1, -D))], top=9, half=0.2); S.wall(gp.W(w0, -D), gp.W(w0, wv), top=9, half=0.2)
GV0, GV1, GE = -D - 0.35, -22.9, 8.6; GL = 0xd9e9e4; bs = lambda u, v: gp.gy(u, v)                                  # (the winter garden: a stone foot, white bars, glass)
for a, b, o in (((L, GV0), (L, GV1), (1, 0)), ((L, GV1), (0, GV1), (0, -1)), ((0, GV1), (0, GV0), (-1, 0))):
    n = round(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.45); at = lambda s, d=0.0, a=a, b=b, o=o: (a[0] + (b[0] - a[0]) * s + o[0] * d, a[1] + (b[1] - a[1]) * s + o[1] * d); g0 = min(bs(*a), bs(*b)) - 0.3
    p.face('stone', [(*at(0), g0), (*at(1), g0), (*at(1), 5.35), (*at(0), 5.35)], 0xe6dfd5, (*o, 0)); p.bar('stone', (*at(0), 5.38), (*at(1), 5.38), 0.24, 0.12, WH)
    for i in range(n):
        s, t_ = i / n, (i + 1) / n; p.face('glass', [(*at(s), 5.4), (*at(t_), 5.4), (*at(t_), GE), (*at(s), GE)], GL, (*o, 0))
        q.bar('paint', (*at((s + t_) / 2, 0.02), 5.4), (*at((s + t_) / 2, 0.02), GE), 0.04, 0.04, WH, 'az')
    for i in range(n + 1): p.bar('paint', (*at(i / n, 0.03), 5.4), (*at(i / n, 0.03), GE), 0.09, 0.09, WH, 'az')
    p.bar('paint', (*at(0, 0.03), 7.5), (*at(1, 0.03), 7.5), 0.07, 0.07, WH); p.bar('paint', (*at(0, 0.06), GE + 0.08), (*at(1, 0.06), GE + 0.08), 0.26, 0.22, WH)
    for i in range(int(n * 1.45 / 0.6)): s = (i + 0.5) / int(n * 1.45 / 0.6); u, v = at(s, 0.3); q.box('lamp', u - 0.035, u + 0.035, v - 0.035, v + 0.035, GE - 0.22 - 0.1 * abs(math.sin(i * 0.9)), GE - 0.13 - 0.1 * abs(math.sin(i * 0.9)), 0xffdf9e, 't', True)
    S.wall(*[gp.W(*x) for x in (a, b)], top=8.6, half=0.2)
gv, gh = (GV0 + GV1) / 2, 9.42; H = [(0, GV0, GE + 0.18), (L, GV0, GE + 0.18), (L, GV1, GE + 0.18), (0, GV1, GE + 0.18)]; J1, J2 = (4.2, gv, gh), (L - 4.2, gv, gh)
for P, o in (([H[0], H[1], J2, J1], (0, 0.2, 1)), ([H[1], H[2], J2], (0.2, 0, 1)), ([H[2], H[3], J1, J2], (0, -0.2, 1)), ([H[3], H[0], J1], (-0.2, 0, 1))): p.face('glass', P, 0xc6dedd, o)
for a, b in ((H[0], J1), (H[1], J2), (H[2], J2), (H[3], J1), (J1, J2)): p.bar('paint', (*a[:2], a[2] + 0.03), (*b[:2], b[2] + 0.03), 0.09, 0.07, WH, 'az')
for i in range(1, 12): u = L * i / 12; z = min(1, u / 4.2, (L - u) / 4.2); [p.bar('paint', (u, v, GE + 0.2), (u, v + (gv - v) * z, GE + 0.2 + (gh - GE - 0.18) * z), 0.05, 0.05, WH, 'az') for v in (GV0, GV1)]
for i in range(1, 7): v = GV0 + (GV1 - GV0) * i / 7; z = 1 - abs(v - gv) / abs(GV0 - gv); [p.bar('paint', (u, v, GE + 0.2), (u + s * 4.2 * z, v, GE + 0.2 + (gh - GE - 0.18) * z), 0.05, 0.05, WH, 'az') for u, s in ((0, 1), (L, -1))]
u, v = 9.0, -11.6; p.box('paint', u - 1.2, u + 1.2, v - 1.2, v + 1.2, 8.7, 9.35, 0xe4e6e6, 'bt'); [p.face('paint', [(u + a[0] * 1.35, v + a[1] * 1.35, 9.33), (u + b[0] * 1.35, v + b[1] * 1.35, 9.33), (u, v, 10.15)], RF, (a[0] + b[0], a[1] + b[1], 1.4)) for a, b in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)))]
S.clear(*[gp.W(*a) for a in ((-1.5, 2.5), (L + 1.5, 2.5), (L + 1.5, GV1 - 1), (-1.5, GV1 - 1))]); S.free(*gp.W(L / 2, -11.2), 131, L / 2 + 0.7, 12.3); gone(S, M, [gp.W(*a) for a in ((-0.5, 0.5), (L + 0.5, 0.5), (L + 0.5, GV1 - 0.5), (-0.5, GV1 - 0.5))])

# ================================================================ lamps the gardens share
GLOBE = lambda r, y: [(0.0, y - r), (r * 0.72, y - r * 0.68), (r, y), (r * 0.72, y + r * 0.7), (0.0, y + r)]
def candelabra(t, u, v, y):
    """Dark green iron, four white globes in a ring and one over them."""
    t.box('stone', u - 0.34, u + 0.34, v - 0.34, v + 0.34, y - 0.05, y + 0.1, 0xb8aba0, 'b'); t.lathe('paint', u, v, [(0.3, y + 0.1), (0.3, y + 0.22), (0.17, y + 0.34), (0.2, y + 0.62), (0.24, y + 0.72), (0.12, y + 0.86), (0.095, y + 1.2), (0.13, y + 1.26), (0.085, y + 1.34), (0.07, y + 3.1), (0.12, y + 3.16), (0.06, y + 3.26), (0.05, y + 3.85)], IRON, 9)
    t.lathe('lamp', u, v, GLOBE(0.24, y + 4.06), OPAL, 9)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; e = lambda r, h: (u + r * math.cos(a), v + r * math.sin(a), y + h); t.tube('paint', [e(0.05, 3.0), e(0.3, 2.94), e(0.5, 3.06), e(0.52, 3.26)], 0.03, IRON, 5); t.lathe('lamp', *e(0.52, 0)[:2], GLOBE(0.23, y + 3.48), OPAL, 9)
def lantern(t, u, v, y, h=2.7):
    """A black post with a four-sided lantern, as the park has."""
    t.lathe('paint', u, v, [(0.13, y), (0.13, y + 0.1), (0.075, y + 0.24), (0.06, y + 0.7), (0.08, y + 0.74), (0.045, y + 0.82), (0.036, y + h), (0.09, y + h + 0.05)], 0x46504c, 7); Y = y + h + 0.05; c = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); p_ = lambda c, r, h: (u + c[0] * r, v + c[1] * r, Y + h)
        t.face('lamp', [p_(a, 0.1, 0), p_(b, 0.1, 0), p_(b, 0.18, 0.42), p_(a, 0.18, 0.42)], OPAL, (*o, -0.2), True); t.face('paint', [p_(a, 0.22, 0.42), p_(b, 0.22, 0.42), p_(b, 0.05, 0.62), p_(a, 0.05, 0.62)], 0x46504c, (*o, 1)); t.face('paint', [p_(a, 0.22, 0.42), p_(b, 0.22, 0.42), p_(b, 0.17, 0.42), p_(a, 0.17, 0.42)], 0x46504c, (0, 0, -1)); t.small().bar('paint', p_(a, 0.1, 0), p_(a, 0.18, 0.42), 0.022, 0.022, 0x46504c, 'az')
    t.lathe('paint', u, v, [(0.05, Y + 0.6), (0.035, Y + 0.7), (0.0, Y + 0.78)], 0x46504c, 6)

# ================================================================ the bridge of Brivibas bulvaris over the canal: brown ashlar, one arch, parapets with red stone reliefs, four candelabra
BO = (845.72, 64.34); b_ = S.turn(k, BO, -50.35, f); bq = b_.small(); gb = Green(S, k, f, b_, BO, 5); U0, U1, A0, A1 = -13.3, 10.8, -6.25, 4.45; UC, HW, YS, YC = (A0 + A1) / 2, (A1 - A0) / 2, 0.9, 3.95
BROWN, GREY, REDS = 0xd8b8a9, 0xc9beb3, 0xc4604e; Rr = (HW * HW + (YC - YS) ** 2) / (2 * (YC - YS)); yarc = lambda u, r=0.0: YC - Rr + math.sqrt(max(0.0, (Rr + r) ** 2 - (u - UC) ** 2)); VS, VN = 16.9, -18.6; NA = 14; th = math.asin(HW / Rr)
arc = [(UC + Rr * math.sin(-th + 2 * th * i / NA), YC - Rr + Rr * math.cos(-th + 2 * th * i / NA)) for i in range(NA + 1)]; TOP = 6.28
for i in range(NA):                                                                  # (the vault, in four lengths so that it darkens inwards)
    (a, ya), (b, yb) = arc[i], arc[i + 1]; m = ((a + b) / 2 - UC, (ya + yb) / 2 - YC + Rr)
    for j in range(4): v0, v1 = VN + (VS - VN) * j / 4, VN + (VS - VN) * (j + 1) / 4; b_.face('stone', [(a, v0, ya), (a, v1, ya), (b, v1, yb), (b, v0, yb)], 0xcdbcae, (-m[0], 0, -m[1]))
for u, s in ((A0, 1), (A1, -1)): b_.face('ashlar', [(u, VN, -1.6), (u, VS, -1.6), (u, VS, YS), (u, VN, YS)], 0xc4b2a6, (s, 0, 0)); b_.bar('stone', (u, VN, 0.42), (u, VS, 0.42), 0.36, 0.5, GREY)
def relief(t, u, y, o, s, i):
    """One small red relief: a sunk square with a sign in it."""
    r = 0.255; t.face('stone', [(u - r, o - s * 0.05, y - r), (u + r, o - s * 0.05, y - r), (u + r, o - s * 0.05, y + r), (u - r, o - s * 0.05, y + r)], REDS, (0, s, 0)); K = t.small()
    for a, c in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))): K.face('stone', [(u + a[0], o, y + a[1]), (u + c[0], o, y + c[1]), (u + c[0], o - s * 0.05, y + c[1]), (u + a[0], o - s * 0.05, y + a[1])], dim(GREY, 0.85), (-(a[0] + c[0]), 0, -(a[1] + c[1])))
    for a, c in SIGNS[(i * 2) % 5]:
        x0, y0, x1, y1 = u + a[0] * 0.18, y + a[1] * 0.18, u + c[0] * 0.18, y + c[1] * 0.18; l = math.hypot(x1 - x0, y1 - y0); p_, q_ = -(y1 - y0) / l * 0.025, (x1 - x0) / l * 0.025; h = o - s * 0.02; e = o - s * 0.05; c1, c2 = dim(REDS, 1.2), dim(REDS, 1.05)
        K.face('stone', [(x0 + p_, h, y0 + q_), (x1 + p_, h, y1 + q_), (x1 - p_, h, y1 - q_), (x0 - p_, h, y0 - q_)], c1, (0, s, 0))
        for g in (-1, 1): K.face('stone', [(x0 + g * p_, h, y0 + g * q_), (x1 + g * p_, h, y1 + g * q_), (x1 + g * p_, e, y1 + g * q_), (x0 + g * p_, e, y0 + g * q_)], c2, (g * p_, 0, g * q_))
for vo, s in ((VS, 1), (VN, -1)):
    Z = lambda o: vo + s * o; n = (0, s, 0)                                            # (o: out from the bridge's face)
    fl = lambda part, u0, u1, y0, y1, o, col: b_.face(part, [(u0, Z(o), y0), (u1, Z(o), y0), (u1, Z(o), y1), (u0, Z(o), y1)], col, n)
    for u0, u1 in ((U0, A0), (A1, U1)): fl('ashlar', u0, u1, -1.6, 4.86, 0, BROWN)
    for (a, ya), (b, yb) in zip(arc, arc[1:]): b_.face('ashlar', [(a, vo, ya), (b, vo, yb), (b, vo, 4.86), (a, vo, 4.86)], BROWN, n)
    nv = 23; T = 0.62                                                                  # (the arch's stones, pale and dark in turn, a bigger one at its crown)
    for i in range(nv):
        a, b = -th * 1.02 + 2.04 * th * i / nv, -th * 1.02 + 2.04 * th * (i + 1) / nv; t1 = T + (0.16 if i == nv // 2 else 0.1 if i % 2 else 0); o = 0.14 if i == nv // 2 else 0.1 if i % 2 else 0.07; P = lambda a, r, o: (UC + (Rr + r) * math.sin(a), Z(o), YC - Rr + (Rr + r) * math.cos(a)); c = 0xd9cdbf if i % 2 else 0xa8968a
        b_.face('stone', [P(a, -0.03, o), P(b, -0.03, o), P(b, t1, o), P(a, t1, o)], c, n); m = (a + b) / 2; b_.face('stone', [P(a, t1, 0), P(b, t1, 0), P(b, t1, o), P(a, t1, o)], c, (math.sin(m), 0, math.cos(m))); b_.face('stone', [P(a, -0.03, -0.25), P(b, -0.03, -0.25), P(b, -0.03, o), P(a, -0.03, o)], c, (-math.sin(m), 0, -math.cos(m)))
        for e, g in ((a, -1), (b, 1)): bq.face('stone', [P(e, 0, 0), P(e, t1, 0), P(e, t1, o), P(e, 0, o)], c, (g * math.cos(m), 0, -g * math.sin(m)))
    PIL = ((U0, U0 + 0.9), (A0 - 1.25, A0 - 0.35), (A1 + 0.35, A1 + 1.25), (U1 - 0.9, U1)); bx = lambda part, u0, u1, o0, o1, y0, y1, col, skip='b': b_.box(part, u0, u1, *sorted((Z(o0), Z(o1))), y0, y1, col, skip)
    for a, b in PIL: bx('ashlar', a, b, 0, 0.14, -1.6, 4.62, GREY); bx('stone', a - 0.08, b + 0.08, 0, 0.22, 4.62, 4.78, 0xd2c6ba, '')
    pr = [(0.0, 4.72), (0.1, 4.78), (0.24, 4.86), (0.26, 4.98), (0.06, 5.04)]
    for (o0, y0), (o1, y1) in zip(pr, pr[1:]): b_.face('stone', [(U0 - 0.1, Z(o0), y0), (U1 + 0.1, Z(o0), y0), (U1 + 0.1, Z(o1), y1), (U0 - 0.1, Z(o1), y1)], 0xd2c6ba, (0, s * (y1 - y0), o0 - o1) if y1 > y0 else (0, 0, 1))
    w0, w1 = A0 - 0.35, A1 + 0.35; T1 = TOP - 0.13                                       # (the parapet: brown stone at its ends, the row of reliefs over the arch, a coping, piers)
    for a, b in ((U0 + 0.9, w0), (w1, U1 - 0.9)): bx('ashlar', a, b, 0, -0.52, 4.9, T1, BROWN, 'bt')
    for o, d in ((0, s), (-0.52, -s)):
        nr = 15; wv_ = (w1 - w0) / nr; F2 = lambda u0, u1, y0, y1: b_.face('stone', [(u0, Z(o), y0), (u1, Z(o), y0), (u1, Z(o), y1), (u0, Z(o), y1)], GREY, (0, d, 0)); yc = 5.6
        F2(w0, w1, 4.9, yc - 0.255); F2(w0, w1, yc + 0.255, T1)
        for i in range(nr): u = w0 + (i + 0.5) * wv_; relief(b_, u, yc, Z(o), d, i); F2(u - wv_ / 2, u - 0.255, yc - 0.255, yc + 0.255); F2(u + 0.255, u + wv_ / 2, yc - 0.255, yc + 0.255)
    bx('stone', U0 + 0.9, U1 - 0.9, 0.07, -0.59, T1, TOP, 0xe0d6ca, '')
    for a, b in ((U0, U0 + 0.9), (U1 - 0.9, U1)): bx('ashlar', a, b, 0.14, -0.66, 4.3, TOP + 0.02, GREY); bx('stone', a - 0.08, b + 0.08, 0.22, -0.74, TOP + 0.02, TOP + 0.16, 0xe0d6ca, ''); candelabra(b_, (a + b) / 2, Z(-0.26), TOP + 0.2)
    S.wall(gb.W(U0, Z(-0.26)), gb.W(U1, Z(-0.26)), top=TOP, low=4.0, half=0.33, both=True)
ST = ((U0, 4.86), (-11.4, 5.08), (0.0, 5.14), (9.2, 5.11), (U1 + 0.2, 4.98))                                  # (the pavements in pavers behind a granite kerb)
for v0, v1, kv in ((9.4, 16.36, 9.4), (-18.06, -11.7, -11.7)):
    for (a, ya), (b, yb) in zip(ST, ST[1:]):
        b_.face('pavers', [(a, v0, ya), (b, v0, yb), (b, v1, yb), (a, v1, ya)], 0xe3d8cc, (0, 0, 1)); S.slab([gb.W(a, v0), gb.W(b, v0), gb.W(b, v1), gb.W(a, v1)], [(*gb.W(a, v0), ya), (*gb.W(b, v0), yb), (*gb.W(a, v1), ya)])
        d = 1 if kv > 0 else -1; b_.face('kerb', [(a, kv, ya + 0.01), (b, kv, yb + 0.01), (b, kv + d * 0.28, yb + 0.01), (a, kv + d * 0.28, ya + 0.01)], 0xe0dbd4, (0, 0, 1)); b_.face('kerb', [(a, kv, ya - 0.24), (b, kv, yb - 0.24), (b, kv, yb + 0.01), (a, kv, ya + 0.01)], 0xe0dbd4, (0, -d, 0))
def tops(g, u, v, rails):
    """The map's own bridges inside this one's box (their lines move with each bake of the map): their tops are kept, all else of them is made here."""
    for d in DECKS:
        P = d['pts']; j = len(P) // 2; m = [round((P[j - 1][c] + P[j][c]) / 2, 2) for c in (0, 1)]; a, b = g.t.c * (m[0] - g.o[0]) + g.t.s * (m[1] - g.o[1]), -g.t.s * (m[0] - g.o[0]) + g.t.c * (m[1] - g.o[1])
        if abs(a) < u and abs(b) < v: S.plan.setdefault('decks', []).append([*m, rails])
tops(gb, 13.5, 19, 0); S.clear(*[gb.W(*a) for a in ((-13.2, 8.8), (10.9, 8.8), (10.9, 20.5), (-13.2, 20.5))]); S.clear(*[gb.W(*a) for a in ((-13.2, -22), (10.9, -22), (10.9, -11.2), (-13.2, -11.2))])

# ================================================================ the footbridge by the Opera: stone ends with lanterns, slim steel arches between them
TO = (968.8, 158.3); h_ = S.turn(k, TO, math.degrees(math.atan2(-0.670, 0.742)), f); hq = h_.small(); gt = Green(S, k, f, h_, TO, 6); prof = ((-16.1, 4.46), (-14.2, 4.7), (-4.74, 4.95), (0.95, 4.99), (6.64, 4.91), (14.2, 4.7), (16.1, 4.46)); yd = lambda u: float(np.interp(u, [a for a, _ in prof], [b for _, b in prof]))
STEEL, WARM = 0x93a8a0, 0xd0beac; E1 = 11.2; PW = 2.3
for (a, ya), (b, yb) in zip(prof, prof[1:]):
    n = max(1, round((b - a) / 3)); [h_.face('pavers', [(a + (b - a) * i / n, -PW, ya + (yb - ya) * i / n), (a + (b - a) * (i + 1) / n, -PW, ya + (yb - ya) * (i + 1) / n), (a + (b - a) * (i + 1) / n, PW, ya + (yb - ya) * (i + 1) / n), (a + (b - a) * i / n, PW, ya + (yb - ya) * i / n)], 0xddd2c6, (0, 0, 1)) for i in range(n)]
    S.slab([gt.W(a, -PW), gt.W(b, -PW), gt.W(b, PW), gt.W(a, PW)], [(*gt.W(a, -PW), ya), (*gt.W(b, -PW), yb), (*gt.W(a, PW), ya)])
for e in (-1, 1):
    a, b = sorted((e * 16.3, e * E1)); h_.box('ashlar', a, b, -2.72, 2.72, 0.0, 4.4, WARM, 'bt'); h_.box('stone', a - 0.06, b + 0.06, -2.84, 2.84, 4.2, 4.42, 0xdacec0, 'b')
    for v in (-2.5, 2.5):
        h_.box('ashlar', a + 0.7, b - 0.7, v - 0.2, v + 0.2, 4.3, 5.52, WARM, 'bt'); h_.box('stone', a + 0.7, b - 0.7, v - 0.27, v + 0.27, 5.52, 5.66, 0xefe8dd, '')
        for u in (a + 0.36, b - 0.36): h_.box('ashlar', u - 0.36, u + 0.36, v - 0.33, v + 0.33, 4.3, 5.82, WARM, 'bt'); h_.box('stone', u - 0.44, u + 0.44, v - 0.41, v + 0.41, 5.82, 5.98, 0xefe8dd, ''); h_.lathe('stone', u, v, [(0.42, 5.98), (0.0, 6.12)], 0xefe8dd, 4)
        lantern(h_, e * (E1 + 0.36), v, 6.05, 2.6); S.wall(gt.W(a, v), gt.W(b, v), top=5.7, low=3.6, half=0.3, both=True)
    h_.bar('stone', (e * E1 - e * 0.1, -2.72, 1.75), (e * E1 - e * 0.1, 2.72, 1.75), 0.4, 0.4, 0xc4b6a8)
rib = lambda u: 2.05 + (4.34 - 2.05) * (1 - (u / E1) ** 2); N = 10; us = [-E1 + 2 * E1 * i / (2 * N) for i in range(2 * N + 1)]
for v in (-2.35, 0.0, 2.35):
    for a, b in zip(us, us[1:]): h_.bar('paint', (a, v, rib(a)), (b, v, rib(b)), 0.16, 0.24, STEEL); h_.bar('paint', (a, v, yd(a) - 0.2), (b, v, yd(b) - 0.2), 0.14, 0.2, STEEL, 'az')
    for i, u in enumerate(us[1:-1], 1):
        if yd(u) - rib(u) > 0.75 and v: h_.bar('paint', (u, v, rib(u)), (u, v, yd(u) - 0.25), 0.07, 0.07, STEEL, 'az'); o = us[i - 1] if u < 0 else us[i + 1]; h_.bar('paint', (u, v, rib(u)), (o, v, yd(o) - 0.25), 0.055, 0.055, STEEL, 'az')
for a, b in zip(us, us[1:]):
    for v, s in ((-2.62, -1), (2.62, 1)): h_.face('paint', [(a, v, yd(a) - 0.16), (b, v, yd(b) - 0.16), (b, v, yd(b) + 0.03), (a, v, yd(a) + 0.03)], 0xe6e4dc, (0, s, 0)); h_.face('stone', [(a, v, yd(a) + 0.03), (b, v, yd(b) + 0.03), (b, s * PW, yd(b) + 0.03), (a, s * PW, yd(a) + 0.03)], 0xe3dbd0, (0, 0, 1)); h_.face('paint', [(a, v, yd(a) - 0.16), (b, v, yd(b) - 0.16), (b, s * 2.3, yd(b) - 0.16), (a, s * 2.3, yd(a) - 0.16)], STEEL, (0, 0, -1))
    h_.face('wood', [(a, -2.35, yd(a) - 0.14), (b, -2.35, yd(b) - 0.14), (b, 2.35, yd(b) - 0.14), (a, 2.35, yd(a) - 0.14)], 0xc9b49c, (0, 0, -1))
for v in (-2.5, 2.5):
    for y0, w in ((1.1, 0.055), (0.95, 0.03), (0.16, 0.03)):
        for a, b in ((-E1, -4.74), (-4.74, 0.95), (0.95, 6.64), (6.64, E1)): (h_ if w > 0.05 else hq).bar('paint', (a, v, yd(a) + y0), (b, v, yd(b) + y0), w, w, 0x4e5c57)
    for i in range(1, 12): u = -E1 + 2 * E1 * i / 12; h_.bar('paint', (u, v, yd(u)), (u, v, yd(u) + 1.1), 0.05, 0.05, 0x4e5c57, 'az')
    for i in range(150):
        u = -E1 + 2 * E1 * (i + 0.5) / 150; hq.face('sheet', [(u - 0.011, v, yd(u) + 0.16), (u + 0.011, v, yd(u) + 0.16), (u + 0.011, v, yd(u) + 0.95), (u - 0.011, v, yd(u) + 0.95)], 0x4e5c57, (0, 1, 0))
tops(gt, 16, 3, 3); S.clear(*[gt.W(*a) for a in ((-17, -3.6), (17, -3.6), (17, 3.6), (-17, 3.6))])
# ---------------------------------------------------------------- the dancer by its end: a pale leap of wings and ribbons on a dark stone
at = (961.4, 181.3); y = M.ground(*at); d_ = S.turn(k, at, 150, f); d_.lathe('stone', 0, 0, [(0.95, y - 0.2), (0.95, y + 0.22), (0.9, y + 0.26), (0.0, y + 0.26)], 0x8f8983, 20); S.post(*at, 0.95, y + 1); R = Field((-1.7, -0.7, y + 0.2), (1.7, 0.7, y + 4.9), 0.045)
R.limb([(-0.9, 0.0, y + 0.24), (-0.5, 0.04, y + 0.75), (-0.08, 0.0, y + 1.35), (0.05, 0.0, y + 2.0)], [0.05, 0.1, 0.13, 0.17], 0.05); R.limb([(0.05, 0, y + 2.0), (0.02, 0.02, y + 2.6), (-0.2, 0.0, y + 3.1), (-0.12, 0.0, y + 3.45)], [0.18, 0.2, 0.17, 0.08], 0.05); R.egg((-0.06, 0.02, y + 3.62), (0.11, 0.12, 0.16), 0.03)
R.limb([(0.1, 0, y + 2.1), (0.7, 0.05, y + 2.18), (1.45, 0.02, y + 2.42)], [0.15, 0.1, 0.035], 0.05); R.limb([(-0.14, 0, y + 3.2), (0.35, 0.1, y + 3.5), (0.95, 0.12, y + 3.95)], [0.09, 0.08, 0.03], 0.04); R.limb([(-0.22, 0, y + 3.2), (0.05, -0.1, y + 3.95), (0.35, -0.1, y + 4.65)], [0.09, 0.09, 0.03], 0.04); R.cast(d_, 'plaster', 0xded8cd, 1500, 1, 0.4)

# ================================================================ the small humped bridge hung with padlocks
LO = (802.3, 16.3); l_ = S.turn(k, LO, 79.0, f); lq = l_.small(); gl = Green(S, k, f, l_, LO, 8); X = 4.05; hb = lambda u: 2.14 + 0.36 * max(0.0, 1 - (u / X) ** 2); us = [-X + 2 * X * i / 8 for i in range(9)]; CARVED = 0xd3c9bd
for a, b in zip(us, us[1:]):
    l_.face('pavers', [(a, -1.55, hb(a)), (b, -1.55, hb(b)), (b, 1.55, hb(b)), (a, 1.55, hb(a))], 0xddd2c6, (0, 0, 1)); S.slab([gl.W(a, -1.6), gl.W(b, -1.6), gl.W(b, 1.6), gl.W(a, 1.6)], [(*gl.W(a, -1.6), hb(a)), (*gl.W(b, -1.6), hb(b)), (*gl.W(a, 1.6), hb(a))])
    for s in (-1, 1): l_.face('stone', [(a, s * 1.55, hb(a) + 0.1), (b, s * 1.55, hb(b) + 0.1), (b, s * 2.05, hb(b) + 0.1), (a, s * 2.05, hb(a) + 0.1)], 0xe6ded2, (0, 0, 1)); l_.face('stone', [(a, s * 1.55, hb(a)), (b, s * 1.55, hb(b)), (b, s * 1.55, hb(b) + 0.1), (a, s * 1.55, hb(a) + 0.1)], 0xe6ded2, (0, -s, 0))
ug = [-X, -1.9] + [-1.9 * math.cos(math.pi * i / 14) for i in range(1, 14)] + [1.9, X]; ar = lambda u: 0.0 + 1.66 * math.sqrt(max(0.0, 1 - (u / 1.9) ** 2)) if abs(u) < 1.9 else 0.0
for a, b in zip(ug, ug[1:]):
    for s in (-1, 1): l_.face('ashlar', [(a, s * 2.05, ar(a) - (0.5 if abs(a + b) > 3.9 else 0)), (b, s * 2.05, ar(b) - (0.5 if abs(a + b) > 3.9 else 0)), (b, s * 2.05, hb(b) + 0.1), (a, s * 2.05, hb(a) + 0.1)], 0xd9cbbd, (0, s, 0))
    if abs(a + b) < 3.85: l_.face('stone', [(a, -2.05, ar(a)), (b, -2.05, ar(b)), (b, 2.05, ar(b)), (a, 2.05, ar(a))], 0xc4b8ac, (-(a + b), 0, -1))
LOCKS = (0xe6bd62, 0xc99a52, 0xb9836a, 0xd9d6cf, 0xd86f6a, 0x7fb0c9, 0xe8c983, 0xa8a39c, 0xc58fb4, 0x8fbf9f)
for s in (-1, 1):
    v = s * 1.82; l_.tube('paint', [(u, v, hb(u) + 1.04) for u in us], 0.03, 0x4e5c57, 6)
    for i in range(36):                                                              # (from afar a mosaic, near by the locks themselves, body and shackle)
        for j in range(4):
            a, b = -X + 2 * X * i / 36, -X + 2 * X * (i + 1) / 36; h0, h1 = 0.17 + 0.21 * j, 0.17 + 0.21 * (j + 1) + 0.02 * gl.r.rand(); l_.face('sheet', [(a, v, hb(a) + h0), (b, v, hb(b) + h0), (b, v, hb(b) + h1), (a, v, hb(a) + h1)], dim(mixed(0xc0a47c, LOCKS[int(gl.r.rand() * 10)], 0.45), gl.r.uniform(0.62, 0.92)), (0, s, 0))
    for i in range(430):
        u = gl.r.uniform(-X + 0.1, X - 0.1); o = gl.r.choice((-1, 1)); w = gl.r.uniform(0.032, 0.055); y0 = hb(u) + 0.2 + 0.78 * gl.r.rand() ** 0.9; g = o * (0.05 + 0.07 * gl.r.rand()); e = gl.r.uniform(-0.03, 0.03); l = gl.r.uniform(-0.35, 0.35) * w; c = LOCKS[int(gl.r.rand() * 10)]
        lq.face('sheet', [(u - w - l, v + g, y0 - w), (u + w - l, v + g + e, y0 - w), (u + w, v + g + e, y0 + w * 0.7), (u - w, v + g, y0 + w * 0.7)], c, (e, o, 0.35)); lq.face('sheet', [(u - w * 0.62, v + g, y0 + w * 0.7), (u + w * 0.62, v + g + e, y0 + w * 0.7), (u + l, v + g * 0.8, y0 + w * 2.0)], 0x8b8580, (e, o, 0.2))
    for e in (-1, 1):
        u, v1 = e * (X + 0.2), s * 1.95; y = 2.0; l_.box('stone', u - 0.36, u + 0.36, v1 - 0.36, v1 + 0.36, 1.2, y + 0.3, 0xe6ded2, 'b'); l_.box('stone', u - 0.27, u + 0.27, v1 - 0.27, v1 + 0.27, y + 0.3, y + 1.22, CARVED, 'bt'); l_.box('stone', u - 0.34, u + 0.34, v1 - 0.34, v1 + 0.34, y + 1.22, y + 1.36, 0xe6ded2, '')
        for o, z in ((-1, 0), (1, 0), (0, -1), (0, 1)): lq.face('stone', [(u + o * 0.275 + z * a, v1 + z * 0.275 + o * a, y + h) for a, h in ((-0.16, 0.42), (0.16, 0.42), (0.16, 1.1), (-0.16, 1.1))], dim(CARVED, 0.88), (o, z, 0))
        lantern(l_, u, v1, y + 1.36, 2.5); S.post(*gl.W(u, v1), 0.36, y + 1.4)
    S.wall(gl.W(-X, v), gl.W(X, v), top=3.2, low=1.4, both=True)
tops(gl, 5, 2.5, 0); S.clear(*[gl.W(*a) for a in ((-5, -2.8), (5, -2.8), (5, 2.8), (-5, 2.8))])

# ================================================================ Bastejkalns: the brook down the hill in its pools, flat stones round every water, benches along the paths, its figures
w0_ = Green(S, k, f, S.turn(k, O, 0, f), O, 11)
POOLS = [(w['level'], Polygon(q['outer'] if isinstance(q['outer'][0], (list, tuple)) else np.reshape(q['outer'], (-1, 2)))) for w in VEC['water'] if not w['river'] for q in w['polys']]
POOLS = [(v, P.buffer(0)) for v, P in POOLS if 744 < P.bounds[0] and P.bounds[2] < 800 and -1 < P.bounds[1] and P.bounds[3] < 45]; r_ = w0_.r; lvl = lambda x, z: min(POOLS, key=lambda q: q[1].distance(Point(x, z)))[0]
def boulder(x, z, r, y0, y1, col):
    """A rock: five sides, a shoulder, a slanting top."""
    u, v = x - O[0], z - O[1]; a = r_.uniform(0, 6.28); R_ = [r * r_.uniform(0.8, 1.15) for i in range(5)]; e = lambda f_, y, d=0.0: [(u + R_[i] * f_ * math.cos(a + i * 1.257), v + R_[i] * f_ * math.sin(a + i * 1.257), y + d * math.cos(i * 1.257)) for i in range(5)]
    A, B, C_ = e(0.92, y0), e(1.0, y0 + (y1 - y0) * 0.72), e(0.6, y1, 0.05)
    for P, Q in ((A, B), (B, C_)):
        for i in range(5): j = (i + 1) % 5; m = ((P[i][0] + P[j][0]) / 2 - u, (P[i][1] + P[j][1]) / 2 - v); w0_.t.face('stone', [P[i], P[j], Q[j], Q[i]], dim(col, 0.94 if P is A else 1.04), (*m, 0.0 if P is A else r * 1.1))
    w0_.t.face('stone', C_, dim(col, 1.1), (0, 0, 1))
ROCK = (0xa39c90, 0x918d82, 0xb0a799, 0x868a76)                                     # (grey field stones, some a little mossy)
G_ = unary_union([P.buffer(0.03) for v, P in POOLS])                                 # (a rim of flat pale stones round each water, each stone from the water's edge up onto the lawn)
for P in getattr(G_, 'geoms', [G_]):
    l = shapely.geometry.polygon.orient(P.simplify(0.2), 1).exterior; s = 0.0
    while s < l.length - 0.3:
        e = min(s + r_.uniform(0.7, 1.35), l.length); a, b = l.interpolate(s + 0.03), l.interpolate(e - 0.03); d = math.hypot(b.x - a.x, b.y - a.y) or 1; n = ((b.y - a.y) / d, -(b.x - a.x) / d); lv = lvl((a.x + b.x) / 2, (a.y + b.y) / 2); s = e
        if d < 0.25 or r_.rand() < 0.1: continue
        if r_.rand() < 0.3: boulder((a.x + b.x) / 2 + n[0] * 0.2, (a.y + b.y) / 2 + n[1] * 0.2, d * r_.uniform(0.42, 0.55), lv - 0.4, max(lv, M.ground((a.x + b.x) / 2 + n[0] * 0.4, (a.y + b.y) / 2 + n[1] * 0.4)) + r_.uniform(0.08, 0.26), ROCK[int(r_.rand() * 4)]); continue
        w1, w2 = r_.uniform(0.35, 0.75, 2); h = lv + r_.uniform(0.07, 0.17); q_ = lambda p, o: (p.x + n[0] * o - O[0], p.y + n[1] * o - O[1]); up_ = lambda p, o: max(h, min(M.ground(p.x + n[0] * o, p.y + n[1] * o) + 0.05, h + 0.7)); c = dim(ROCK[int(r_.rand() * 4)], r_.uniform(0.92, 1.1))
        I0, I1, E1, E0 = (*q_(a, -0.14), h), (*q_(b, -0.14), h), (*q_(b, w2), up_(b, w2)), (*q_(a, w1), up_(a, w1)); D0, D1 = (*I0[:2], lv - 0.35), (*I1[:2], lv - 0.35); w0_.t.face('stone', [I0, I1, E1, E0], c, (0, 0, 1)); w0_.t.face('stone', [D0, D1, I1, I0], dim(c, 0.85), (-n[0], -n[1], 0))
        for X_, Y_, F_, g in ((I0, E0, D0, a), (I1, E1, D1, b)): w0_.t.face('stone', [X_, Y_, (*Y_[:2], Y_[2] - 0.5), F_], dim(c, 0.88), ((-1 if g is a else 1) * (b.x - a.x), (-1 if g is a else 1) * (b.y - a.y), 0))
        w0_.t.face('stone', [E0, E1, (*E1[:2], E1[2] - 0.4), (*E0[:2], E0[2] - 0.4)], dim(c, 0.88), (*n, 0))
for i, (va, A) in enumerate(POOLS):                                                  # (the brook's steps down the hill: a row of rocks holds each pool, its water falls between them into the next)
    for vb, B in POOLS[i + 1:]:
        if va == vb or A.distance(B) > 0.02: continue
        L_ = A.boundary.intersection(B.buffer(0.04)); hi, lo, low = max(va, vb), min(va, vb), B if va > vb else A
        for l in getattr(linemerge(L_) if L_.geom_type.startswith('Multi') else L_, 'geoms', [linemerge(L_) if L_.geom_type.startswith('Multi') else L_]):
            if l.geom_type != 'LineString' or l.length < 0.4: continue
            m = max(1, round(l.length / 0.62))
            for g in range(m):
                p_ = l.interpolate((g + 0.5) / m, True); a, b = l.interpolate(max(0, (g + 0.5) / m - 0.02), True), l.interpolate(min(1, (g + 0.5) / m + 0.02), True); d = math.hypot(b.x - a.x, b.y - a.y) or 1; n = ((b.y - a.y) / d, -(b.x - a.x) / d); x, z = p_.x, p_.y
                if low.distance(Point(x + n[0] * 0.3, z + n[1] * 0.3)) > low.distance(Point(x - n[0] * 0.3, z - n[1] * 0.3)): n = (-n[0], -n[1])
                if g % 2 == 0: boulder(x + r_.uniform(-0.15, 0.15), z + r_.uniform(-0.15, 0.15), r_.uniform(0.34, 0.56), lo - 0.35, hi + r_.uniform(0.04, 0.3), ROCK[int(r_.rand() * 4)]); continue
                w = r_.uniform(0.2, 0.3); at = lambda s, o, y: (x + n[0] * o - n[1] * s - O[0], z + n[1] * o + n[0] * s - O[1], y); C_ = ((-0.2, hi + 0.03), (0.12, hi + 0.03), (0.3, (hi + lo) / 2 + 0.08), (0.36, lo + 0.03), (0.95, lo + 0.025))
                for (o0, y0), (o1, y1) in zip(C_, C_[1:]): t0, t1 = (1.0, 1.0) if o1 < 0.9 else (1.1, 0.35); w0_.q.face('milk', [at(-w * t0, o0, y0), at(w * t0, o0, y0), at(w * t1, o1, y1), at(-w * t1, o1, y1)], WATER, (n[0] * (y0 - y1), n[1] * (y0 - y1), o1 - o0))
                boulder(x, z, 0.3, lo - 0.3, hi - 0.02, ROCK[3])
for x, z, a, b, g in ((769.0, 24.4, 1.25, 0.65, 5), (775.5, 28.0, 1.75, 0.62, -38)):                                                # (two beds of yellow flowers beside it)
    e = shapely.affinity.rotate(shapely.affinity.scale(Point(x - O[0], z - O[1]).buffer(1, 5), a, b), g); w0_.carpet(e, lambda u, v: mixed(LEAF, 0xf5d767, 0.45 + 0.3 * noise(u * 5, v * 5)), 0.12, 'paint', 1.5); w0_.bloom(e, (0xf6c93e, 0xffe27a, 0xfff6d8), 0.14, 0.32)
    for i in range(24): t_, d = r_.uniform(0, 6.28), math.sqrt(r_.uniform(0, 0.95)); u, v = d * a * math.cos(t_), d * b * math.sin(t_); c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g)); u, v = x - O[0] + u * c - v * s_, z - O[1] + u * s_ + v * c; w0_.plant(u, v, w0_.gy(u, v) + 0.08, r_.uniform(0.16, 0.26), 0.15, LEAF, 0xffe27a if i % 4 else 0xfff6d8, 2, 0.085)
for x, z, a in ((848.0, -5.8, -64), (850.8, -10.8, -64), (853.5, -16.1, -54), (857.9, -21.9, -54), (861.5, -26.4, -51), (864.6, -30.8, -51), (867.7, -35.0, -51), (784.9, 9.4, -147), (783.4, -19.8, -44), (778.2, 2.9, -121), (776.3, -4.6, -91), (778.0, -14.0, -53), (858.1, 100.7, 42), (832.9, -85.1, 95), (832.5, -88.3, 95), (866.2, -69.0, -140), (870.1, -65.5, -140), (875.3, -62.4, -140), (927.2, 189.8, -28), (930.3, 188.1, -28), (933.6, 186.0, -31), (937.1, 184.2, -31), (999.0, 139.4, -168), (1002.9, 138.6, 141), (1005.0, 135.5, 109), (1002.6, 130.1, 41), (996.9, 130.2, -40), (994.7, 134.9, -91)): w0_.bench(x - O[0], z - O[1], a)
def figure(x, z, h, look, foot, stone=0xcfc7bd, wide=0.5, **o):
    """A figure of the gardens on its block of stone."""
    y = M.ground(x, z); t = S.turn(k, (x, z), look - 90, f); t.box('stone', -0.42, 0.42, -0.42, 0.42, y - 0.3, y + foot, stone, 'b'); w0_.cast((x - O[0], z - O[1]), h, look, 1500, y=y + foot, col=o.pop('col', 0xe9e3d8), wide=wide, **o)
figure(791.5, 6.7, 1.7, 20, 0.45, robe=0.13, hair=True, folds=5, turn=10, nod=-0.05, wide=0.6, arms=(((0.2, 0.0, 0.93), (0.12, 0.05, 1.1)), ((0.2, 0.03, 0.62), (0.12, 0.14, 0.66))))        # (Spring)
figure(781.3, 28.7, 1.75, -40, 0.45, col=BR, feet=((0.06, 0.1), (0.08, -0.12)), hair=True, nod=-0.12, lean=-0.03, wide=0.6, arms=(((0.24, 0.02, 0.9), (0.34, 0.06, 1.06)), ((0.24, 0.02, 0.9), (0.34, 0.06, 1.06))))        # (Towards the sun)
x, z = 820.9, -88.0; y = M.ground(x, z); t = S.turn(k, (x, z), 95, f); t.box('stone', -1.1, 1.1, -0.9, 0.9, y - 0.4, y + 0.35, 0xb9aea4, 'b'); t.box('stone', -0.42, 0.42, -0.26, 0.26, y + 0.35, y + 4.4, 0xe2dbd0, 'b'); S.post(x, z, 1.0, y + 2)           # (the flight over the town: a tall stone with two wings)
for s in (-1, 1):
    for i in range(4): a, b = (s * 0.3, y + 3.1 + 0.22 * i), (s * (1.5 + 0.28 * i), y + 3.7 + 0.34 * i); t.bar('plaster', (a[0], 0.0, a[1]), (b[0], 0.16 * (i - 1.5), b[1]), 0.16, 0.2, dim(COP, 0.94 + 0.04 * i))
x, z = 838.2, 102.0; y = M.ground(x, z); t = S.turn(k, (x, z), -50, f); t.box('stone', -0.6, 0.6, -0.6, 0.6, y - 0.2, y + 0.85, 0xb9aea4, 'b'); t.box('plaster', -0.5, 0.5, -0.5, 0.5, y + 0.85, y + 0.93, BR, 'b'); S.post(x, z, 0.75, y + 1.6)                      # (the monument small, to be felt with the hands)
for r, a, b in ((0.3, 0.93, 1.0), (0.2, 1.0, 1.12), (0.12, 1.12, 1.3), (0.055, 1.3, 1.95)): t.box('plaster', -r, r, -r, r, y + a, y + b, BR, 'b')
t.lathe('plaster', 0, 0, [(0.05, y + 1.95), (0.035, y + 2.05), (0.045, y + 2.16), (0.02, y + 2.3), (0.0, y + 2.4)], COP, 7)

S.plan['lamps'] = [[round(c, 2) for a in P for c in g.W(*a)] for g, P in ((gb, ((-14, -21), (12, -21), (12, 20), (-14, 20))), (gt, ((-17, -3.6), (17, -3.6), (17, 3.6), (-17, 3.6))))]     # (the city's own lanterns there stood in the water under these bridges, which have their own)
k.shade(1.0, 20, 0.55); f.shade(0.4, 8, 0.3, others=[k]); joined(k)
S.save(dict(main=k, fine=f))
