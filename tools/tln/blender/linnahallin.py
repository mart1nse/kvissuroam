"""Linnahall from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact
door locations and if possible floor plan etc."), over the kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py). Its outside is linnahall.py's, which has the ways in open.

What is known of it (the city's heritage terms for its repair, linnahall.ee; the Northern Voices' account of it; the laser model): one amphitheatre
of 4,200 seats with its stage under the tower, a curtain some 50 m wide and 10 m high, a foyer of 6,000 m2 wrapped round it that the public
comes into from behind the stage, dolomite walls, granite floors, an ice hall of 3,000 seats on the south side under the promenade. The two ways
in under the ring, the courts and the arches under the walkways are the building's own. Made up: where each wall inside stands, the ways down
to the ice, the two gates of the ice hall in the promenade's long walls and the two doors in the north front.

  <python with bpy> tools/tln/blender/linnahallin.py      # public/data/tln/bake/halls/linnahallin.bin, src/world/tln/halls/linnahall.json

Frame: linnahall.py's: u metres east, v metres south along the axis, heights the map's own."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import linnahall as LH                                                   # noqa: E402

LIME, LIME2, GRANITE, GRANITE2, DOLO, RED, REDD, CARPET = 0xd6c9ab, 0xc8b994, 0xa89e96, 0x938a85, 0xcfc3a6, 0xa4483f, 0x7d3632, 0x8d4b45
F0, PIT, TOP, ICE_Y = 4.8, 3.6, 8.4, 3.4                                 # the foyers and the stage; before the stage; behind the last row; the rink
W0, W1, HW0, HW1, N0, S1 = -52.0, 69.0, -36.0, 53.0, -40.5, 43.2         # the house inside, the concert hall in it
C0, C1 = -13.2, 30.3                                                     # the foyer under the walkways and the yard between them
I0, I1, IS0, IS1 = -18.0, 35.4, 72.0, 158.0                              # the ice hall
GATE = LH.ICE_GATE                                                       # (its gates in the long walls: where along, how wide, to what height)

SOUTH = [R(c - 4.75, 57.6, c + 4.75, 65.4) for c in LH.WAYS]             # under the ring on the town's side,
NORTH = [Polygon([(p, -62.9), (q, -62.9), (q, -62), (d, -55.5), (d, -54.6), (c, -54.6), (c, -55.5), (p, -62)]) for (p, q), (c, d) in LH.NWAY]  # and on the sea's
ARCH = [R(a, s - w / 2, b, s + w / 2) for a, b in ((-15.0, C0 + 0.1), (C1 - 0.1, 32.2)) for s, w in LH.ARCHES]
GATES = [R(-20.4, GATE[0] - GATE[1] / 2, I0 + 0.1, GATE[0] + GATE[1] / 2), R(I1 - 0.1, GATE[0] - GATE[1] / 2, 37.9, GATE[0] + GATE[1] / 2)]
NDOOR = [R(c - 3.6, -42.2, c + 3.6, N0 + 0.1) for c in LH.NDOORS]
COURT = R(4.6, 49.1, 12.2, 69.9)                                          # the light court, open to the sky

out = [(W0, N0), (W1, N0), (W1, S1), (C1, S1), (C1, 64), (I1, 64), (I1, IS1), (I0, IS1), (I0, 64), (C0, 64), (C0, S1), (W0, S1)]
begin('linnahall', LH.O, (LH.O[0] + LH.CS, LH.O[1] - LH.SN), out, F0, 14.6, 8.6, 16.0, city='tln'); H.level = True
H.G = []                                        # (its walls are said one by one below)
Kf, Kc, Ki = (lambda: kit('in', 'b')), (lambda: kit('in', 'a')), (lambda: kit('in', 'c'))


# ---------------------------------------------------------------- the foyers
H.zone = 'b'
west, east, grand = R(W0, N0, HW0, 32.5), R(HW1, N0, W1, 32.5), R(W0, 32.5, W1, S1)
back = R(HW0, N0, HW1, -31.5)                                             # behind the hall, under its last rows
south = R(C0, S1, C1, 64).difference(COURT); down = R(I0, 64, I1, IS0).difference(COURT)
RAMP = [R(-44, 4, HW0, 12), R(HW1, 4, 61, 12)]                            # from the side foyers down to the front of the hall
for q, s in zip(RAMP, (1, -1)):
    u0 = -44 if s > 0 else 61; hall(q, 'lit slabs', GRANITE2, None, plane=lambda u, v, u0=u0: F0 - (F0 - PIT) * abs(u - u0) / 8)
for p in (west.difference(RAMP[0]), east.difference(RAMP[1]), grand): hall(p, 'lit slabs', lambda i, j: GRANITE if (i + j) % 5 else GRANITE2, 0xe4ddcf, 1.6, csize=2.4, cy=14.6)
for q in RAMP: tiles(kit('in'), 'lit render', q, 14.6, 2.4, 0xe4ddcf, -1)
hall(back, 'lit slabs', lambda i, j: GRANITE if (i + j) % 5 else GRANITE2, 0xe4ddcf, 1.6, csize=2.4, cy=9.0)
for p in (south, down): hall(p, 'lit slabs', lambda i, j: GRANITE if (i + j) % 5 else GRANITE2, 0xe4ddcf, 1.6, csize=2.2, cy=9.3)
for q, y in zip(SOUTH, (4.7, 4.85)): passage(q, y, 4.55, 1, 8.85, (59.1 if q.bounds[0] < 0 else 58.6, 64.3))
for q in NORTH: passage(q, 4.55, 4.65, 1, 8.85, (-61.7, -55.8))
for i, q in enumerate(ARCH): passage(q, *((4.65, F0) if i < 2 else (F0, 4.65)), 0, LH.ARCH_HEAD, None)
for q in NDOOR: passage(q, 4.65, F0, 1, LH.NHEAD, (-40.7, N0) if q.bounds[0] < 0 else None)

k = kit('in')
# the ramps' sides, for a car on them and to the eye
for q, s in zip(RAMP, (1, -1)):
    a, _, b, _ = q.bounds
    for v, o in ((4, 1), (12, -1)):
        l = Line((a, v), (b, v), (0, o)); hi, lo = (0, l.L) if s > 0 else (l.L, 0); k.face('lit flags', [l.P(hi, 0, F0), l.P(lo, 0, PIT), l.P(lo, 0, F0)], LIME2, l.N); wall(l.a, l.b, l.n, F0 + 0.02)
        for x in (0.1, l.L - 0.1): k.box('lit render', l.p(x)[0] - 0.06, l.p(x)[0] + 0.06, v - o * 0.25 - 0.06, v - o * 0.25 + 0.06, F0, F0 + 1.0, STEEL)
        k.bar('lit metal', (a, v - o * 0.25, F0 + 1.0), (b, v - o * 0.25, F0 + 1.0), 0.07, 0.07, 0xc09a4e); both((a, v - o * 0.25), (b, v - o * 0.25), (0, o), F0 + 1.0)
# the outer walls
run((W0, N0), (W0, S1), (1, 0), F0, 14.6, 'lit flags', LIME); run((W1, N0), (W1, S1), (-1, 0), F0, 14.6, 'lit flags', LIME)
nd = [(c - 3.6 - W0, c + 3.6 - W0, LH.NHEAD) for c in LH.NDOORS]
run((W0, N0), (HW0, N0), (0, 1), F0, 14.6, 'lit flags', LIME, [g for g in nd if g[1] < HW0 - W0]); run((HW1, N0), (W1, N0), (0, 1), F0, 14.6, 'lit flags', LIME)
run((HW0, N0), (HW1, N0), (0, 1), F0, 9.0, 'lit flags', LIME, [(g[0] + W0 - HW0, g[1] + W0 - HW0, g[2]) for g in nd])
for a, b, o in (((HW0, N0), (HW0, -31.5), -1), ((HW1, N0), (HW1, -31.5), 1)): l = Line(a, b, (o, 0)); inner(k, l, 0, l.L, 9.0, 14.6, 'lit flags', LIME)       # (over the lower way behind the hall)
for a, b in ((W0, C0), (C1, W1)):                                         # to the courts: the row of windows, deep in the wall
    l = run((a, S1), (b, S1), (0, -1), F0, 14.6, 'lit flags', LIME); u0, u1 = (-34.7, -14.1) if a < 0 else (30.9, 51.5); n = 9
    for i in range(n): s0, s1 = (l.at(u0 + (u1 - u0) * (i + t), S1) for t in (0.04, 0.96)); l.sheet(k, 'lamp', *sorted((max(0.05, s0), min(l.L - 0.05, s1))), 9.4, 11.8, lambda u, v, y: 0xb9b4d6 if y > 10 else 0xd9b9b6, 0.03, True)
inner(k, Line((C0, S1), (C1, S1), (0, -1)), 0, C1 - C0, 9.3, 14.6, 'lit flags', LIME); both((C0, S1), (C1, S1), (0, 1), 14.5, 9.4)
for u, o, A in ((C0, 1, ARCH[:2]), (C1, -1, ARCH[2:])): run((u, S1), (u, 64), (o, 0), F0, 9.3, 'lit flags', LIME, sorted((q.bounds[1] - S1, q.bounds[3] - S1, LH.ARCH_HEAD) for q in A))
for u, o, x in ((C0, -1, I0), (C1, 1, I1)): run(*sorted(((u, 64), (x, 64))), (0, 1), F0, 9.3, 'lit flags', LIME)
for u, o in ((I0, 1), (I1, -1)): run((u, 64), (u, IS0), (o, 0), F0, 9.3, 'lit flags', LIME)
run((I0, IS0), (I1, IS0), (0, -1), F0, 9.3, 'lit flags', LIME, [(6.0, 21.0, 8.3), (32.4, 47.4, 8.3)], two=0.4)
# the light court: clear glass all round it, green inside
for l in sides(list(COURT.exterior.coords[:-1])):
    for i in range(n := max(1, round(l.L / 1.9))): l.sheet(kit('near'), 'clear', l.L * i / n, l.L * (i + 1) / n, F0, 9.3, 0x5a6f74)
    for i in range(n + 1): l.block(k, 'lit render', max(0, l.L * i / n - 0.04), min(l.L, l.L * i / n + 0.04), -0.06, 0.06, F0, 9.3, STEEL, 'tb')
    l.block(k, 'lit render', 0, l.L, -0.08, 0.08, 7.3, 7.4, STEEL, 'az'); l.block(k, 'lit flags', 0, l.L, -0.2, 0.2, F0, F0 + 0.45, LIME2, 'b'); both(l.a, l.b, l.n, 9.2)
for v in np.arange(51.5, 69, 2.6): leaves(k, 8.4 + 1.6 * math.sin(v * 3), v, F0 - 0.1, 2.6 + 0.6 * math.sin(v), 15)
# the stage's back wall and the hall's own long walls, boards of dark oak over the stone: its doors
HEAD = 8.4
SG = [(4.0 + 31.5, 12.0 + 31.5, HEAD - 0.6), (16.5 + 31.5, 26.0 + 31.5, HEAD)]
for u, o in ((HW0, -1), (HW1, 1)): run((u, -31.5), (u, 32.5), (o, 0), F0, 14.6, 'lit boards', 0x9a7350, SG, size=2.4)
run((HW0, 32.5), (HW1, 32.5), (0, 1), F0, 14.6, 'lit boards', 0x9a7350); run((HW0, -31.5), (HW1, -31.5), (0, -1), F0, 9.0, 'lit flags', LIME)
for w, t in ((HW0 + 13, 'KONTSERDISAAL'), (HW1 - 13, 'KONTSERDISAAL')): letters(k, Line((HW0, 32.5), (HW1, 32.5), (0, 1)), w - HW0, 9.6, t, 0.75, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True)
# the great stair behind the stage: two flights that meet on a landing (seen, not driven up)
for s in (1, -1):
    for i in range(14):
        a, b = sorted((8.4 + s * (17 - i * 0.62), 8.4 + s * (17 - (i + 1) * 0.62))); y = F0 + (i + 1) * 0.3; k.box('lit slabs', a, b, 32.52, 36.2, F0, y, GRANITE, 'bn')
    k.bar('lit metal', (8.4 + s * 17, 36.1, F0 + 1.1), (8.4 + s * 8.3, 36.1, F0 + 5.3), 0.07, 0.07, 0xc09a4e); post(8.4 + s * 12.65, 34.3, 4.4, 1.95, F0 + 1.6)
k.box('lit slabs', 0.08, 16.72, 32.52, 36.2, F0, F0 + 4.2, LIME2, 'bn'); k.bar('lit metal', (0.1, 36.1, F0 + 5.3), (16.7, 36.1, F0 + 5.3), 0.07, 0.07, 0xc09a4e); post(8.4, 34.3, 8.35, 1.95, F0 + 5.2)
# columns in stone, lamps in rings
COLS = [(-19.5, 38), (-32, 38), (36.5, 38), (49, 38), (-12.0 + 7, 38.6), (22.0, 38.6)]
for u, v in COLS: column(k, u, v, 0.55, DOLO, 'lit flags', F0, 14.6)
for v in (-25, -12, 27):
    for u in (-48.5, 65.5): column(k, u, v, 0.5, DOLO, 'lit flags', F0, 14.6)
for v in (47, 60): [column(k, u, v, 0.45, DOLO, 'lit flags', F0, 9.3) for u in (-5.5, 22.6)]
for u in np.arange(-45, 66, 10.6): ring(k, u, 39.6, 10.4, 1.5, up=14.6); H.lamps.append((u, 39.6, 10.2, 22))
for u in (-44, 61):
    for v in np.arange(-34, 30, 10.0): ring(k, u, v, 10.4, 1.4, up=14.6); H.lamps.append((u, v, 10.2, 22))
spots(k, back, 3.4, 2.3, 0.16, 9.0)
for p in (south, down): spots(k, p, 3.0, 2.0, 0.16, 9.3)
# cloakrooms, a bar, benches, plants
for (a, b, o) in (((-51.4, -22), (-51.4, 20), 1), ((68.4, -22), (68.4, 20), -1)):
    l = Line(a, b, (o, 0)); counter(k, l, 2, 24, 0x9a7350, 0x3c3e44, 2.2, 2.9, 1.05, solid=True)
    for s in np.arange(3, 23, 2.4): t = l.p(s, 1.0); rack(k, *t, (0, 1), 2.0, (0x3b3d4a, 0x6b4a42, 0x55606f, 0x8a7a66, 0x2b2c33))
    both(l.p(1.5, 2.9), l.p(24.5, 2.9), l.n, F0 + 1.3); letters(k, l, 13, 8.3, 'GARDEROOB', 0.55, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True)
l = Line((C0 + 0.2, 60.2), (C0 + 0.2, 63.8), (1, 0)); counter(k, l, 0.2, 3.4, 0x9a7350, 0x3c3e44, 0.4, 1.1, 1.05, solid=True); letters(k, l, 1.8, 7.6, 'KASSA', 0.42, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True)
l = Line((-10, -40.2), (27, -40.2), (0, 1)); counter(k, l, 0, 37, 0x9a7350, 0x3c3e44, 1.0, 1.7, 1.08, solid=True); letters(k, l, 18.5, 7.7, 'PUHVET', 0.6, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True); goods(k, l, 0.5, 36.5, 1.45, F0 + 1.14, 0.3, 0.45, SHELVES['food'][2])
for i in range(9): l.sheet(k, 'lamp', 1.2 + i * 3.9, 4.4 + i * 3.9, F0 + 1.5, F0 + 2.6, mixed(0xd8b48a, 0xfff0d8, 0.4 + 0.3 * math.sin(i * 2)), 0.05, True)
for v in (-30, -4, 30): [plant(k, u, v, 1.9, 0.5) for u in (-50.6, 67.6)]
for u in (-46, -26, 43, 62): bench(k, u, 41.9, (1, 0), 3.0, 0x9a7350)
for u in (-11.2, 28.3): [bench(k, u, v, (0, 1), 2.6, 0x9a7350) for v in (44.9, 67.5)]
letters(k, Line((C0, S1), (C1, S1), (0, -1)), 21.6, 10.6, 'LINNAHALL', 1.1, 0xfff0d0, 0.06, 'lamp', 0, HEAVY, True)
sg = Line((I0, IS0 - 0.2), (I1, IS0 - 0.2), (0, -1))
letters(k, sg, 26.7, 7.0, 'JÄÄHALL', 0.8, 0xe4f2ff, 0.06, 'lamp', 0, BOLD, True)

# ---------------------------------------------------------------- the concert hall
H.zone = 'a'; k = kit('in')
E0 = Line((0, 0), (1, 0), (0, 1)); rake = lambda u, v: PIT + (TOP - PIT) * max(0.0, min(1.0, (4.0 - v) / 29.0))
SLOPE = slope((0, 4.0, PIT), (0, -25.0, TOP), (10, 4.0, PIT))
hall(R(HW0, 4, HW1, 12), 'lit boards', 0xa9825c, 0xd9cfbd, 1.6, plane=lambda u, v: PIT, csize=2.6, cpart='lit boards', cy=17.8)
hall(R(HW0, -25, HW1, 4), 'lit slabs', CARPET, 0xd9cfbd, 1.5, plane=SLOPE, csize=2.6, cpart='lit boards', cy=17.8)
hall(R(HW0, -31.5, HW1, -25), 'lit slabs', CARPET, 0xd9cfbd, 1.5, plane=lambda u, v: TOP, csize=2.6, cpart='lit boards', cy=17.8)
STAGE = (-16.6, 33.4)                                                     # 50 m: the curtain's width
hall(R(HW0, 12, HW1, 32.5), 'lit boards', 0x7a5638, 0x4b4744, 1.8, csize=3.0, cy=17.6)
# its walls: stone below, oak above; the doors to the foyers
for u, o in ((HW0, 1), (HW1, -1)):
    l = Line((u, -31.5), (u, 32.5), (o, 0))
    for s0, s1, y in ((0, 6.5, TOP), (6.5, 35.5, None), (35.5, 43.5, PIT), (43.5, 64, F0)):
        n = max(1, round((s1 - s0) / 2.4))
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; g = [g for g in SG if a < g[1] - 0.05 and b > g[0] + 0.05]
            for p, q, open__ in ([(a, b, None)] if not g else [z for z in ((a, max(a, g[0][0]), None), (max(a, g[0][0]), min(b, g[0][1]), g[0][2]), (min(b, g[0][1]), b, None)) if z[1] - z[0] > 0.02]):
                f = y if y is not None else rake(0, l.p(p)[1]); f = min(f, y if y is not None else rake(0, l.p(q)[1])) if open__ is None else open__
                ys = [f] + [h for h in (f + 1.4, 9.6, 11.8, 14, 16) if h > f + 0.5] + [17.8]
                for y0, y1 in zip(ys, ys[1:]): l.sheet(k, 'lit flags' if y1 <= f + 1.41 and s0 < 43 else 'lit boards', p, q, y0, y1, (LIME2 if s0 < 43 else 0x5d5049) if y1 <= f + 1.41 else 0xb98a5c if s0 < 43 else 0x5d5049)
l = Line((HW0, -31.5), (HW1, -31.5), (0, 1)); inner(k, l, 0, l.L, TOP, 17.8, 'lit boards', 0xb98a5c, 2.6); both(l.a, l.b, l.n, 14.5)
l = Line((HW0, 32.5), (HW1, 32.5), (0, -1)); inner(k, l, 0, l.L, F0, 17.6, 'lit render', 0x4b4744, 3.0)
for i in range(18): u0 = HW0 + 4.3 * i + 5; k.box('lit boards', u0, u0 + 0.5, -31.45, -31.2, TOP + 1.2, 17.0, 0x8d6540)                   # (ribs of oak behind the last row)
# light booth over the last rows
k.box('lit boards', 0, 17, -31.4, -28.4, 13.0, 16.4, 0x6b4a32, 'n'); [k.face('lamp', [(1 + i * 5.2, -28.38, 14), (5.4 + i * 5.2, -28.38, 14), (5.4 + i * 5.2, -28.38, 15.6), (1 + i * 5.2, -28.38, 15.6)], 0xe7c48e, (0, 1, 0), lit=True) for i in range(3)]
# the seats: four blocks, three broad aisles and one at each side; each seat its own
rows, BLOCK = np.arange(3.0, -24.2, -1.15), [(-29.5, -16.5), (-8.5, 4.5), (12.5, 25.5), (33.5, 46.5)]
for b0, b1 in BLOCK:
    m, n = (b0 + b1) / 2, 20; w = (b1 - b0) / n
    for r, v in enumerate(rows):
        for i in range(n):
            u = b0 + w * (i + 0.5); z = v - (u - m) ** 2 / 130; f = rake(u, z); a, b = u - w * 0.45, u + w * 0.45; c = dim(RED, 0.82 + 0.3 * rnd.random())
            k.face('lit render', [(a, z, f + 0.46), (b, z, f + 0.46), (b, z - 0.5, f + 0.46), (a, z - 0.5, f + 0.46)], c, (0, 0, 1)); k.face('lit render', [(a, z, f + 0.12), (b, z, f + 0.12), (b, z, f + 0.46), (a, z, f + 0.46)], dim(c, 0.8), (0, 1, 0))
            k.face('lit render', [(a, z - 0.48, f + 0.46), (b, z - 0.48, f + 0.46), (b, z - 0.58, f + 1.0), (a, z - 0.58, f + 1.0)], c, (0, 1, 0.2)); k.face('lit render', [(a, z - 0.6, f + 0.3), (b, z - 0.6, f + 0.3), (b, z - 0.62, f + 1.0), (a, z - 0.62, f + 1.0)], dim(REDD, 0.9 + 0.2 * rnd.random()), (0, -1, 0))
    d = 27.4 / 7
    for i in range(7): v = 3.2 - d * (i + 0.5); post(m, v - 0.2, 6.6, d / 2, rake(m, v - d / 2) + 1.0)
    for u in (b0 - 0.1, b1 + 0.1):                                          # (small lights at the aisles)
        for v in np.arange(2, -24, -4.6): k.box('lamp', u - 0.05, u + 0.05, v - 0.12, v + 0.12, rake(u, v) + 0.16, rake(u, v) + 0.26, 0xffe2ae)
# the stage: its edge a drop of 1.2 m, stone at both sides of the opening, a frame of oak over it
e = Line((HW0, 12), (HW1, 12), (0, -1)); a, b = STAGE[0] - HW0, STAGE[1] - HW0
inner(k, e, a, b, PIT, F0, 'lit boards', 0x6b4a32, 2.4); wall(e.p(a), e.p(b), e.n, F0 + 0.02)
for p, q in ((0, a), (b, e.L)):
    inner(k, e, p, q, PIT, 17.8, 'lit flags', LIME, 2.6); both(e.p(p), e.p(q), e.n, 14.5); inner(k, Line(e.a, e.b, (0, 1)), p, q, F0, 17.6, 'lit render', 0x4b4744, 3, (), 0.4)
inner(k, e, a, b, 14.9, 17.8, 'lit boards', 0xb98a5c, 2.6); e.block(k, 'lit boards', a - 0.7, a, 0, 0.5, PIT, 15.4, 0x8d6540, 'bi'); e.block(k, 'lit boards', b, b + 0.7, 0, 0.5, PIT, 15.4, 0x8d6540, 'bi'); e.block(k, 'lit boards', a, b, 0, 0.5, 14.9, 15.4, 0x8d6540, 'iaz')
for i in range(40): k.box('lamp', STAGE[0] + 1 + i * 1.23, STAGE[0] + 1.5 + i * 1.23, 12.1, 12.3, F0, F0 + 0.1, 0xffe2ae)
# the great curtain at the stage's back: woven bands in the colours of a sunrise over the sea, its folds (the pattern is ours, not the artist's)
c = Line((STAGE[0], 30.6), (STAGE[1], 30.6), (0, -1)); BANDS = (0x35506b, 0x55758c, 0x8f9fa6, 0xc9a27c, 0xd98f5a, 0xb95a44, 0x7d3a3c)
for i in range(100):
    o0, o1 = (0.16 * math.sin(j * 1.9) for j in (i, i + 1)); s0, s1 = i * 0.5, (i + 1) * 0.5
    for j in range(8):
        y0, y1 = F0 + 0.15 + j * 1.22, F0 + 0.15 + (j + 1) * 1.22; t = j / 7 * 5.2 + 0.9 * math.sin(i * 0.13 + j * 0.5) + 0.6 * math.sin(i * 0.047); x = max(0, min(5.999, t)); col = mixed(BANDS[int(x)], BANDS[int(x) + 1], x % 1)
        if (i - 50) ** 2 / 90 + (j - 5) ** 2 / 5 < 1: col = mixed(col, 0xf3d08a, 0.75)
        k.face('lit render', [c.P(s0, o0, y0), c.P(s1, o1, y0), c.P(s1, o1, y1), c.P(s0, o0, y1)], col, (0.0, -1, 0))
both(c.a, c.b, c.n, F0 + 10)
for u in (*np.arange(HW0 + 8, STAGE[0] - 1, 6), *np.arange(STAGE[1] + 6, HW1 - 3, 6)): k.box('lit render', u - 1.5, u + 1.5, 29.4, 29.6, F0, 14.5, 0x3a3434)     # (black drapes in the wings)
# a grand piano, stands and boxes: at the sides, the middle is free to drive over
k.lathe('lit render', -12.5, 27.0, [(1.05, F0 + 0.65), (1.05, F0 + 1.0), (0.0, F0 + 1.02)], 0x17171b, 14); k.box('lit render', -13.4, -11.6, 25.4, 26.6, F0 + 0.65, F0 + 1.0, 0x17171b); [k.box('lit render', x - 0.07, x + 0.07, y - 0.07, y + 0.07, F0, F0 + 0.65, 0x17171b) for x, y in ((-13.2, 25.7), (-11.8, 25.7), (-12.5, 27.6))]; post(-12.5, 26.6, 1.1, 1.4, F0 + 1.4)
for u, v in ((29.5, 27.2), (30.9, 26.2), (29.9, 24.9)): k.box('lit boards', u - 0.55, u + 0.55, v - 0.4, v + 0.4, F0, F0 + 0.95, 0x2f2d2c); post(u, v, 0.55, 0.4, F0 + 1.1)
for u in np.arange(-28, 48, 9.6):
    for v in (-22, -13, -4, 6): ring(k, u, v, 13.6, 1.7, up=17.8); H.lamps.append((u, v, 13.3, 26))
for u in np.arange(STAGE[0] + 4, STAGE[1], 6): H.lamps.append((u, 19, 14.0, 34)); k.box('lamp', u - 0.4, u + 0.4, 18.8, 19.2, 14.0, 14.3, 0xfff0d6)
k.bar('lit metal', (STAGE[0], 19, 14.4), (STAGE[1], 19, 14.4), 0.12, 0.12, STEEL)
for u in (-28, 45): H.lamps.append((u, 22, 13, 20))

# ---------------------------------------------------------------- the ice hall
H.zone = 'c'; k = kit('in'); CI = 9.2; RAMP2 = slope((0, IS0, F0), (0, 84, ICE_Y), (10, IS0, F0))
hall(R(I0, IS0, I1, 84), 'lit pavers', 0x9da1a3, 0xc3c7c9, 1.6, plane=RAMP2, csize=2.6, cpart='lit concrete', cy=CI)
RINK = Polygon(inset([(-4.5, 89), (21.5, 89), (21.5, 147), (-4.5, 147)], 7)).buffer(7, quad_segs=5)
hall(R(I0, 84, I1, IS1), None, None, 0xc3c7c9, 1.6, plane=lambda u, v: ICE_Y, csize=2.6, cpart='lit concrete', cy=CI)
tiles(k, 'lit pavers', R(I0, 84, I1, IS1).difference(RINK), ICE_Y, 1.6, 0x9da1a3, 1)
LINES = [(R(-5, y - w / 2, 22, y + w / 2), c) for y, w, c in ((93, 0.12, 0xc9484a), (109.5, 0.4, 0x3f6fb5), (118, 0.4, 0xc9484a), (126.5, 0.4, 0x3f6fb5), (143, 0.12, 0xc9484a))]
ring_ = lambda u, v, r, w: Point(u, v).buffer(r).difference(Point(u, v).buffer(r - w))
LINES += [(ring_(8.5, 118, 4.5, 0.14), 0x3f6fb5), *((ring_(u, v, 4.5, 0.12), 0xc9484a) for u in (1.5, 15.5) for v in (99, 137))]
ice = RINK
for p, c_ in LINES: q = p.intersection(ice); tiles(k, 'lit render', q, ICE_Y, 3, c_, 1); ice = ice.difference(p)
tiles(k, 'lit render', ice, ICE_Y, 1.5, lambda i, j: dim(0xe6f1f8, 0.96 + 0.05 * rnd.random()), 1); H.ice = [RINK]
P_ = list(RINK.exterior.coords[:-1])
for l in sides(P_):                                                       # its boards: open 7 m at each end
    if abs(l.n[1]) > 0.99 and l.L > 10:
        g = [(l.L / 2 - 3.6, l.L / 2 + 3.6)]
        parts_ = [(0, g[0][0]), (g[0][1], l.L)]
    else: parts_ = [(0, l.L)]
    for a, b in parts_:
        for i in range(n := max(1, round((b - a) / 2.4))):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            l.block(k, 'lit render', p, q, 0, 0.12, ICE_Y, ICE_Y + 1.1, 0xf1f1ee, 'azb'); l.sheet(k, 'lit render', p, q, ICE_Y, ICE_Y + 0.22, 0xe0b84e, 0.13); Line(l.a, l.b, l.I[:2]).sheet(k, 'lit render', p, q, ICE_Y, ICE_Y + 0.22, 0xe0b84e, 0.01)
            l.sheet(kit('near'), 'clear', p, q, ICE_Y + 1.1, ICE_Y + 2.5, 0x5a6f74, 0.06)
        both(l.p(a), l.p(b), l.n, ICE_Y + 2.4)
# the stands along both sides, up to the promenade's long walls
for u0, s in ((I0, 1), (I1, -1)):
    G0, G1 = (GATE[0] - GATE[1] / 2, GATE[0] + GATE[1] / 2)
    for i in range(7):
        a, b = sorted((u0 + s * (8.4 - i * 1.2), u0 + s * (8.4 - (i + 1) * 1.2 if i < 6 else 0))); y = ICE_Y + 1.1 + i * 0.42
        for v0, v1 in ((88, 101), (102.4, 116), (117.4, 131), (132.4, 146)):
            for j in range(4):
                p, q = v0 + (v1 - v0) * j / 4, v0 + (v1 - v0) * (j + 1) / 4
                k.face('lit concrete', [(a, p, y), (b, p, y), (b, q, y), (a, q, y)], 0xa9aaa6, (0, 0, 1)); e_ = b if s > 0 else a; k.face('lit concrete', [(e_, p, y - (1.1 if i == 0 else 0.42)), (e_, q, y - (1.1 if i == 0 else 0.42)), (e_, q, y), (e_, p, y)], 0x8f918e, (s, 0, 0))
                f = u0 + s * (8.4 - i * 1.2 - 0.75); c_ = dim((0x3f6fb5, 0xe3e6ea, 0x4b86a5)[(j + int(v0)) % 3], 0.9 + 0.2 * rnd.random())
                k.box('lit wood', *sorted((f, f + s * 0.36)), p + 0.05, q - 0.05, y + 0.38, y + 0.45, c_, 'b')
        for v in (88, 102.4, 117.4, 132.4, 101, 116, 131, 146): k.face('lit concrete', [(a, v, ICE_Y), (b, v, ICE_Y), (b, v, y), (a, v, y)], 0x8f918e, (0, -1 if v in (88, 102.4, 117.4, 132.4) else 1, 0))
    f = u0 + s * 8.4; both((f, 88), (f, 146), (1, 0), ICE_Y + 4.0); both((u0, 88), (f, 88), (0, 1), ICE_Y + 4.0); both((u0, 146), (f, 146), (0, 1), ICE_Y + 4.0)
    # (its glass rail)
    kit('near').face('clear', [(f, 88, ICE_Y + 1.1), (f, 146, ICE_Y + 1.1), (f, 146, ICE_Y + 2.0), (f, 88, ICE_Y + 2.0)], 0x5a6f74, (s, 0, 0)); k.bar('lit metal', (f, 88, ICE_Y + 2.0), (f, 146, ICE_Y + 2.0), 0.06, 0.06, 0x3f6fb5)
    run((u0, IS0), (u0, IS1), (s, 0), ICE_Y, CI, 'lit concrete', 0xb9b8b2, [(G0 - IS0, G1 - IS0, GATE[2])], foot=False)
run((I0, IS1), (I1, IS1), (0, -1), ICE_Y, CI, 'lit concrete', 0xb9b8b2)
for q in GATES: passage(q, *((3.72, ICE_Y) if q.bounds[0] < 0 else (ICE_Y, 3.72)), 0, GATE[2], (-18.8, I0) if q.bounds[0] < 0 else (I1, 36.2))
back_ = Line((I0, IS1), (I1, IS1), (0, -1))
letters(k, back_, (I1 - I0) / 2, 6.6, 'LINNAHALL', 1.0, 0x3f6fb5, 0.06, 'lit render', 0, HEAVY)
back_.block(k, 'lit render', 23.7, 29.7, 0.05, 0.4, 7.85, 9.1, 0x23262d, 'i')
for s_, t in ((24.9, '2'), (28.5, '1'), (26.7, '19:80')): letters(k, back_, s_, 8.15, t, 0.6, 0xffb03a, 0.43, 'lamp', 0, BOLD, True)
# beams of concrete across, lamps in rows between them
for v in np.arange(76, 157, 6.4): k.box('lit concrete', I0, I1, v - 0.3, v + 0.3, 8.7, CI, 0xaeb1b1, 't')
for v in np.arange(79.2, 157, 6.4):
    for u in (-13.5, -4, 4.5, 12.5, 21, 30.5): strip(k, (u - 1.6, v), (u + 1.6, v), CI - 0.03, 0.3, 2.6, 0xf4f8ff)
# the machine that mends the ice stands in its corner
k.box('lit render', 29.0, 32.6, 148.6, 150.6 - 0.2, ICE_Y + 0.5, ICE_Y + 1.7, 0x3f6fb5); k.box('lit render', 29.2, 30.6, 148.7, 150.3, ICE_Y + 1.7, ICE_Y + 2.2, 0xe3e6ea); [k.box('lit render', x - 0.45, x + 0.45, 148.5, 150.5, ICE_Y, ICE_Y + 0.9, 0x1f2024) for x in (29.9, 31.8)]; post(30.8, 149.5, 2.0, 1.1, ICE_Y + 2.2)

# ---------------------------------------------------------------- the house over it, for a car up there and in the courts: linnahall.py's own steps
INSIDE = unary_union([Polygon(out), *SOUTH, *NORTH, *ARCH, *GATES, *NDOOR]); NEAR_ = INSIDE.buffer(2.2, join_style=2)
OPEN = [(q[0], q[1], q[3] - q[4] / 2, q[3] + q[4] / 2, min(q[6], LH.ARCH_HEAD if q[9] is LH.archdoor else 99)) for q in LH.HOLES if q[9] in (LH.opened, LH.archdoor)]
for ax, c, t0, t1, a, b in LH.runs():
    for p, q in LH.spans(t0, t1, 3.0):
        m = (p + q) / 2; e = (lambda t: (c, t)) if ax == 's' else (lambda t: (t, c))
        if not NEAR_.contains(Point(*e(m))): continue
        # (a stair up to the ring or over a court is a slab over the ground: no wall where it comes up to its floor)
        if ax == 'v' and any(min(q[0], q[1]) - 0.1 < m < max(q[0], q[1]) + 0.1 and abs(c - q[2]) < 0.8 for q in LH.UP): continue
        if any(q[2] - 0.1 < e(m)[1] < q[3] + 0.1 and min(abs(e(m)[0] - q[0]), abs(e(m)[0] - q[1])) < 0.3 for q in LH.YARD): continue
        ha, hb = (-1.0 if LH.open_(n) else min(LH.level(n, p if ax == 's' else c), LH.level(n, q if ax == 's' else c)) for n in (a, b))
        if abs(ha - hb) < 0.35: continue
        up = 1 if hb > ha else -1; o = (-up, 0) if ax == 's' else (0, -up); lo, hi = min(ha, hb), max(ha, hb)      # (it looks to the lower side)
        if lo > 0: wall(e(p), e(q), o, hi, lo - 0.6); continue
        x = p
        for g0, g1, h in sorted((max(p, g[2]), min(q, g[3]), g[4]) for g in OPEN if g[0] == ax and abs(g[1] - c) < 1.2 and g[2] < q and g[3] > p):
            wall(e(x), e(g0), o, hi); wall(e(g0), e(g1), o, hi, h + 0.1); x = g1
        wall(e(x), e(q), o, hi)

H.roofs += [dict(p=[(-31, 58.9), (-19.8, 58.9), (-19.8, 64.6), (-31, 64.6)], y=10.31)]      # (the ring over the way in: a piece of it the survey has not, which the map had closed with a lid)
H.hide = Polygon([(-53, -63), (70, -63), (70, IS1 + 0.5), (-53, IS1 + 0.5)]); H.base = [([(0, 0), (0.1, 0), (0.1, 0.1)], F0, 14)]
D_ = lambda p, y: H.dig.append((p, y))
D_(R(-54, -40, 71, 42.4), 4.45); D_(R(-54, 42, -30, 45.6), 4.45); D_(R(-45, -14, 62, 13), 3.2); D_(R(-14.5, 42, 31.5, 72), 4.45); D_(R(-17, 72, 34.4, 79), 3.9); D_(R(-17, 78, 34.4, 157), 3.1); D_(R(-21, GATE[0] - 4.4, 38.4, GATE[0] + 4.4), 3.3)
D_(R(-31, 56, -19.6, 66.6), 4.5); D_(R(37.6, 56, 48.0, 66.6), 4.5); D_(R(37.6, 66, 48.0, 71), 4.75); D_(R(-32, -65, -19.6, -54), 4.5); D_(R(38, -65, 48.1, -54), 4.5); D_(R(38, -70, 48.1, -64), 4.7)

if __name__ == '__main__':
    finish(4.6, zones={'a': (8.4, 0, 10, 58), 'b': (8.4, 10, 9, 92), 'c': (8.7, 115, 6, 58)}, free=INSIDE, power=1.25)
