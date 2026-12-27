"""Linnahall from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact
door locations and if possible floor plan etc.", then "a realism update to all the insides ... use whatever tools needed to get photos or layouts"), over the kit of Tartu's
halls (tools/tartu/blender/halls.py, insides.py). Its outside is linnahall.py's, which has the ways in open.

Known: the architects' own plans of both levels with their sections (www.archiweb.cz) and the ground floor drawn anew after them (a thesis of 2021, repository.tudelft.nl),
laid over the measured outside: the hall a half circle of 38.8 m round a stage with a round front, its rows cut by a ring half way up and by ways out through the upper
rows, the round wall between hall and foyer, the straight walls beside the stage, broad stairs on both sides behind it, a row of columns to the south; the rink with round
corners, stands all round it that are open in the middle of both ends, columns along them. By photographs of 1980 and since: ochre seats, parapets with oak on them,
the ceiling's white shells in rings with ribs and holes, the gallery of lights on pillars, dolomite and dark panels by the stage, its rig, white cloth along the shell, the
curtain's colours; the foyers' low ceiling of dark slats with lines of light, white parapets with plants, stairwells of rough stone; the ice hall's ceiling of square panels
with a round shell in each. Not to scale in the plans, so a guess of some metres: how deep each room is where the measured outside is wider. Made up: slopes where there
are steps, the three ways out as wide as a car needs, the ways down to the ice, the two gates of the ice hall in the promenade's long walls and the two doors in the north
front, the curtain's own pattern.

  <python with bpy> tools/tln/blender/linnahallin.py      # public/data/tln/bake/halls/linnahallin.*, src/world/tln/halls/linnahall.json

Frame: linnahall.py's: u metres east, v metres south along the axis, heights the map's own."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import linnahall as LH                                                   # noqa: E402

LIME, LIME2, GRANITE, GRANITE2, DOLO, SHELL = 0xd6c9ab, 0xc8b994, 0xa89e96, 0x938a85, 0xcfc3a6, 0xe9e6de
F0, PIT, ICE_Y = 4.8, 3.6, 3.4                                            # the foyers and the stage; before the stage; the rink
W0, W1, HW0, HW1, N0, S1 = -52.0, 69.0, -36.0, 53.0, -40.5, 43.2         # the house inside, the concert hall in it
C0, C1 = -13.2, 30.3                                                     # the foyer under the walkways and the yard between them
I0, I1, IS0, IS1 = -18.0, 35.4, 72.0, 158.0                              # the ice hall
GATE = LH.ICE_GATE                                                       # (its gates in the long walls: where along, how wide, to what height)

SOUTH = [R(c - 4.75, 57.6, c + 4.75, 65.4) for c in LH.WAYS]             # under the ring on the town's side,
NORTH = [Polygon([(p, -62.9), (q, -62.9), (q, -62), (d, -55.5), (d, -54.6), (c, -54.6), (c, -55.5), (p, -62)]) for (p, q), (c, d) in LH.NWAY]  # and on the sea's
ARCH = [R(a, s - w / 2, b, s + w / 2) for a, b in ((-15.0, C0 + 0.1), (C1 - 0.1, 32.2)) for s, w in LH.ARCHES]
GATES = [R(-20.4, GATE[0] - GATE[1] / 2, I0 + 0.1, GATE[0] + GATE[1] / 2), R(I1 - 0.1, GATE[0] - GATE[1] / 2, 37.9, GATE[0] + GATE[1] / 2)]
NDOOR = [R(c - 3.6, -42.2, c + 3.6, N0 + 0.1) for c in LH.NDOORS]
# the half circle, by the plan: its middle, the round front of the stage, the first and the last of the lower rows, the ring behind them, the upper rows, the wall behind
CU, CV, RS, R0, R1, R2, R3, R4, R5, RW, VP = 8.5, 12.0, 8.2, 12.6, 18.6, 23.8, 37.6, 38.8, 39.4, 38.1, 4.0
AIS, AW, OP = [math.radians(a) for a in (-40, 0, 40)], 2.5, (-9.5, 26.5)  # the ways up through the rows (from north) and half their width; the stage's opening
pol = lambda r, t: (CU + r * math.sin(t), CV - r * math.cos(t))
disc = lambda r: Point(CU, CV).buffer(r, quad_segs=18)
NORTHERN = R(-60, -60, 80, VP); AISLES = unary_union([LineString([(CU, CV), pol(60, a)]).buffer(AW, cap_style=2) for a in AIS]); RAKE = Round((CU, CV), (1, 1), [(0, PIT), (R0, PIT), (R1, F0), (60, F0)])
LOW_ = disc(R1).difference(disc(R0)).intersection(NORTHERN).difference(AISLES); UP_ = disc(R4).difference(disc(R2)).intersection(NORTHERN).difference(AISLES)
APRON = disc(RS).intersection(R(-60, -60, 80, CV)); STAGE_ = R(HW0, CV, HW1, 32.5); EDGE = unary_union([APRON, R(OP[0], CV - 0.01, OP[1], CV + 1)])
FRONT = unary_union([R(CU - RW, VP, CU + RW, CV), disc(R0).intersection(R(-60, -60, 80, CV))]).difference(APRON)
COURT = R(4.6, 49.1, 12.2, 69.9)                                          # the light court, open to the sky

out = [(W0, N0), (W1, N0), (W1, S1), (C1, S1), (C1, 64), (I1, 64), (I1, IS1), (I0, IS1), (I0, 64), (C0, 64), (C0, S1), (W0, S1)]
begin('linnahall', LH.O, (LH.O[0] + LH.CS, LH.O[1] - LH.SN), out, F0, 14.6, 8.6, 16.0, city='tln'); H.level = True
H.G = []                                        # (its walls are said one by one below)
Kf, Kc, Ki = (lambda: kit('in', 'b')), (lambda: kit('in', 'a')), (lambda: kit('in', 'c'))
parts.hold(0.12)

# ---------------------------------------------------------------- the foyers
H.zone = 'b'; H.bright = 0.6; H.small, H.dots, H.even = 1.0, 1536, 2.0; DARK, LOWC = 0x3c3230, 9.2
west, east, grand = R(W0, N0, HW0, 32.5), R(HW1, N0, W1, 32.5), R(W0, 32.5, W1, S1)
back = R(HW0, N0, HW1, 3.7).difference(disc(R5))                          # round the back of the hall
south = R(C0, S1, C1, 64).difference(COURT); down = R(I0, 64, I1, IS0).difference(COURT)
FLOOR = lambda i, j: GRANITE if (i + j) % 5 else GRANITE2
RAMP = [R(-44, 4, HW0, 12), R(HW1, 4, 61, 12)]                            # from the side foyers down to the front of the hall
for q, s in zip(RAMP, (1, -1)):
    u0 = -44 if s > 0 else 61; hall(q, 'lit slabs', GRANITE2, None, plane=lambda u, v, u0=u0: F0 - (F0 - PIT) * abs(u - u0) / 8)
for p in (west.difference(RAMP[0]), east.difference(RAMP[1]), grand): hall(p, 'lit slabs', FLOOR, SHELL, 1.6, csize=2.4, cy=14.6)
for q in RAMP: tiles(kit('in'), 'lit render', q, 14.6, 2.4, SHELL, -1)
hall(back, 'lit slabs', FLOOR, SHELL, 1.6, csize=2.4, cy=9.0)
for p in (south, down): hall(p, 'lit slabs', FLOOR, SHELL, 1.6, csize=2.2, cy=9.3)
for q, y in zip(SOUTH, (4.7, 4.85)): passage(q, y, 4.55, 1, 8.85, (59.1 if q.bounds[0] < 0 else 58.6, 64.3))
for q in NORTH: passage(q, 4.55, 4.65, 1, 8.85, (-61.7, -55.8))
for i, q in enumerate(ARCH): passage(q, *((4.65, F0) if i < 2 else (F0, 4.65)), 0, LH.ARCH_HEAD, None)
for q in NDOOR: passage(q, 4.65, F0, 1, LH.NHEAD, (-40.7, N0) if q.bounds[0] < 0 else None)
shine((HW0, N0, HW1, 3.7), 9.0, F0, 0.45, 5, (CU, -34.0)); shine((W0, N0, HW0, 32.5), 14.6, F0, 0.45, 5, (-44, -10)); shine((HW1, N0, W1, 32.5), 14.6, F0, 0.45, 5, (61, -10)); shine((W0, 32.5, W1, S1), 14.6, F0, 0.45, 5, (CU, 39.5)); shine((I0, S1, I1, IS0), 9.3, F0, 0.45, 5, (-4, 56))

k = kit('in')
# the ramps' sides, for a car on them and to the eye
for q, s in zip(RAMP, (1, -1)):
    a, _, b, _ = q.bounds
    for v, o in ((4, 1), (12, -1)):
        l = Line((a, v), (b, v), (0, o)); hi, lo = (0, l.L) if s > 0 else (l.L, 0); k.face('lit flags', [l.P(hi, 0, F0), l.P(lo, 0, PIT), l.P(lo, 0, F0)], LIME2, l.N); wall(l.a, l.b, l.n, F0 + 0.02)
        k.box('lit concrete', a, b, *sorted((v - o * 0.35, v - o * 0.05)), F0, F0 + 0.95, SHELL, 'b'); k.box('lit boards', a, b, *sorted((v - o * 0.4, v)), F0 + 0.95, F0 + 1.02, 0x7a5636, 'b'); both((a, v - o * 0.25), (b, v - o * 0.25), (0, o), F0 + 1.0)
# the outer walls
run((W0, N0), (W0, S1), (1, 0), F0, 14.6, 'lit flags', LIME); run((W1, N0), (W1, S1), (-1, 0), F0, 14.6, 'lit flags', LIME)
nd = [(c - 3.6 - W0, c + 3.6 - W0, LH.NHEAD) for c in LH.NDOORS]
run((W0, N0), (HW0, N0), (0, 1), F0, 14.6, 'lit flags', LIME, [g for g in nd if g[1] < HW0 - W0]); run((HW1, N0), (W1, N0), (0, 1), F0, 14.6, 'lit flags', LIME)
run((HW0, N0), (HW1, N0), (0, 1), F0, 9.0, 'lit flags', LIME, [(g[0] + W0 - HW0, g[1] + W0 - HW0, g[2]) for g in nd])
for a, b, o in (((HW0, N0), (HW0, -31.5), -1), ((HW1, N0), (HW1, -31.5), 1)): l = Line(a, b, (o, 0)); inner(k, l, 0, l.L, 9.0, 14.6, 'lit flags', LIME); both(a, b, (o, 0), 14.5, 9.1)       # (over the lower way behind the hall)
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
# the straight walls between the side foyers and the hall, the stage's back wall: boards of dark oak over the stone; the hall's doors
HEAD = 8.2; SG = [(4.0 + 31.5, 12.0 + 31.5, 7.9), (16.5 + 31.5, 26.0 + 31.5, HEAD)]
for u, o in ((HW0, -1), (HW1, 1)):
    run((u, -31.5), (u, 32.5), (o, 0), F0, 14.6, 'lit boards', 0x9a7350, SG, size=2.4); run((u, -31.5), (u, 3.7), (-o, 0), F0, 9.0, 'lit flags', LIME, solid=False)
    l = Line((u, -31.5), (u, 32.5), (o, 0))
    for (a, b, h), t in zip(SG, ('SAAL', 'LAVA')): letters(k, l, (a + b) / 2, h + 0.35, t, 0.62, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True); l.block(k, 'lit flags', a - 0.5, a, 0, 0.12, F0, h + 0.1, LIME2, 'i'); l.block(k, 'lit flags', b, b + 0.5, 0, 0.12, F0, h + 0.1, LIME2, 'i')
run((HW0, 32.5), (HW1, 32.5), (0, 1), F0, 14.6, 'lit boards', 0x9a7350)
# the round wall of the hall, rough stone, and the three ways through it
for a, b in zip((-1.4, *(q + math.asin((AW + 0.02) / R5) for q in AIS)), (*(q - math.asin((AW + 0.02) / R5) for q in AIS), 1.4)):
    a, b = max(a, -math.acos(8.3 / R5)), min(b, math.acos(8.3 / R5)); n = max(1, round(math.degrees(b - a) / 5))
    for i in range(n): t = a + (b - a) * (i + 0.5) / n; run(pol(R5, a + (b - a) * i / n), pol(R5, a + (b - a) * (i + 1) / n), (math.sin(t), -math.cos(t)), F0, 9.0, 'lit limestone', LIME, skirt=LIME2)
for A, t in zip(AIS, ('VASAK', 'KESK', 'PAREM')):
    a = math.asin((AW + 0.02) / R5); l = Line(pol(R5, A - a), pol(R5, A + a), (math.sin(A), -math.cos(A))); inner(k, l, 0, l.L, HEAD, 9.0, 'lit limestone', LIME); both(l.a, l.b, l.n, 8.95, HEAD + 0.1); letters(k, l, l.L / 2, HEAD + 0.2, t, 0.42, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True)
# where that foyer runs out beside the seats: a flight of white steps up to the upper one (seen, not driven up)
for a, b in ((HW0 + 0.05, HW0 + 6.2), (HW1 - 6.2, HW1 - 0.05)):
    for i in range(14): k.box('lit slabs', a, b, -5.0 + i * 0.62, 3.7, F0 + i * 0.3, F0 + (i + 1) * 0.3, 0xdcd8ce, 'bi')
    post((a + b) / 2, -0.4, (b - a) / 2, 4.4, F0 + 1.8)
# stairwells going down, as they are there: walls of rough stone, white parapets with troughs of plants on them
for a, b in ((-34.6, -30.6), (47.6, 51.6)):
    v0, v1 = -25.5, -14.0; m = (a + b) / 2
    for l in sides([(a, v0), (b, v0), (b, v1), (a, v1)]):
        l.block(k, 'lit limestone', 0, l.L, -0.35, 0, F0, F0 + 0.55, LIME2, 'b'); l.block(k, 'lit concrete', -0.04, l.L + 0.04, -0.42, 0.06, F0 + 0.55, F0 + 1.02, SHELL, '')
        if l.L > 6:
            for s in (1.2, 5.2, 9.2): l.block(k, 'lit concrete', s, s + 2.0, -0.62, 0.1, F0 + 1.02, F0 + 1.3, SHELL, 'b'); [leaves(k, *l.p(s + t, -0.25), F0 + 1.15, 0.7, 9) for t in (0.35, 1.0, 1.65)]
    k.box('lit render', a + 0.35, b - 0.35, v0 + 0.35, v1 - 0.35, F0 + 0.02, F0 + 0.05, 0x1f1c20, 'b'); post(m, (v0 + v1) / 2, 2.05, 5.8, F0 + 1.4)
# behind the stage: a broad flight up on each side, between them the cloakrooms with their counters
for s in (1, -1):
    u = (lambda x, s=s: CU + s * x)
    for i in range(14): a, b = sorted((u(27.6 + i * 0.62), u(36.4))); k.box('lit slabs', a, b, 32.52, 36.4, F0 + i * 0.3, F0 + (i + 1) * 0.3, 0xdcd8ce, 'bn')
    k.box('lit limestone', *sorted((u(27.4), u(27.0))), 32.52, 36.6, F0, F0 + 1.05, LIME2, 'b'); k.bar('lit boards', (u(27.6), 36.3, F0 + 1.2), (u(36.3), 36.3, F0 + 5.3), 0.09, 0.09, 0x7a5636); post(u(31.9), 34.5, 4.9, 2.0, F0 + 1.8)
    l = Line(*sorted(((u(3.6), 32.55), (u(25.6), 32.55))), (0, 1)); counter(k, l, 0.2, l.L - 0.2, 0xe4dfd4, 0x7a5636, 2.4, 3.1, 1.05, solid=True); l.block(k, 'lit boards', 0, l.L, 0.0, 3.5, 7.9, 8.3, DARK, 'i'); both(l.p(0, 3.1), l.p(l.L, 3.1), l.n, F0 + 1.3)
    for t in np.arange(1.4, l.L - 1, 2.5): q = l.p(t, 1.2); rack(k, *q, (1, 0), 2.1, (0x3b3d4a, 0x6b4a42, 0x55606f, 0x8a7a66, 0x2b2c33))
    for e in (0, l.L): l.block(k, 'lit flags', e - 0.2, e + 0.2, 0, 3.3, F0, 8.0, LIME2, 'itb')
    letters(k, l, l.L / 2, 7.95, 'GARDEROOB', 0.3, 0xfff0d0, 3.53, 'lamp', 0, BOLD, True); strip(k, l.p(0.5, 3.2), l.p(l.L - 0.5, 3.2), 7.88, 0.2, 2.2)
# in the middle the box office, a round stone kiosk
k.lathe('lit limestone', CU, 33.9, [(2.2, F0), (2.2, F0 + 1.0)], LIME2, 18, cap=False); k.lathe('lit boards', CU, 33.9, [(2.35, F0 + 1.0), (2.35, F0 + 1.08), (0, F0 + 1.08)], 0x7a5636, 18); k.lathe('lit render', CU, 33.9, [(2.3, 7.6), (2.3, 8.3)], SHELL, 18, cap=False); k.face('lit render', [(CU + 2.3 * math.cos(q), 33.9 + 2.3 * math.sin(q), 7.6) for q in np.linspace(0, 2 * math.pi, 19)[:-1]], SHELL, (0, 0, -1)); post(CU, 33.9, 2.2, 2.2, F0 + 1.5)
letters(k, Line((CU - 3, 36.24), (CU + 3, 36.24), (0, 1)), 3.0, 7.72, 'KASSA', 0.42, 0xb3423a, 0.02, 'lit render', 0, BOLD); H.lamps.append((CU, 33.9, 7.3, 7.0))
letters(k, Line((HW0, 32.5), (HW1, 32.5), (0, 1)), (HW1 - HW0) / 2, 10.4, 'KONTSERDISAAL', 0.9, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True)
# columns: the row between the great foyer and the way to the ice, as in the plan; the arms of the side foyers
for u in (-10.2, -3.0, 20.0, 27.2): column(k, u, S1 - 0.55, 0.42, DOLO, 'lit flags', F0, 14.6)
for v in (47, 60): [column(k, u, v, 0.4, DOLO, 'lit flags', F0, 9.3) for u in (-5.5, 22.6)]
# along the side foyers' outer walls the upper foyer's gallery: under it a dark ceiling of slats with two lines of light, on it a white parapet with plants
for u0, s in ((W0, 1), (W1, -1)):
    a, b = sorted((u0, u0 + s * 4.4)); v0, v1 = N0, S1; e = u0 + s * 4.4
    k.box('lit concrete', *sorted((e, e - s * 0.4)), v0, v1, LOWC, LOWC + 1.55, SHELL, ''); tiles(k, 'lit slabs', R(a, v0, b, v1), LOWC + 0.5, 3.0, GRANITE2, 1)
    tiles(k, 'lit boards', R(a, v0, b, v1), LOWC, 2.4, DARK, -1); [k.box('lit boards', *sorted((u0 + s * x, u0 + s * (x + 0.1))), v0, v1, LOWC - 0.1, LOWC, 0x2c2524, 't') for x in np.arange(0.3, 3.9, 0.32) if min(abs(x - 1.3), abs(x - 3.3)) > 0.2]
    for x in (1.3, 3.3):
        for v in np.arange(v0 + 2, v1 - 3, 7.6): strip(k, (u0 + s * x, v), (u0 + s * x, v + 6.6), LOWC - 0.02, 0.18, 5.0, 0xfff4e2)
    for v in np.arange(v0 + 3, v1 - 3, 6.2): k.box('lit concrete', *sorted((e + s * 0.12, e - s * 0.7)), v, v + 3.4, LOWC + 1.55, LOWC + 1.9, SHELL, 'b'); [leaves(k, e - s * 0.28, v + t, LOWC + 1.75, 0.9, 9) for t in (0.5, 1.3, 2.1, 2.9)]
    for v in np.arange(v0 + 7, v1 - 3, 9.4): k.box('lit concrete', *sorted((e, e - s * 0.5)), v - 0.25, v + 0.25, F0, LOWC, SHELL, 'tb'); post(e - s * 0.25, v, 0.25, 0.25, LOWC)
    # doors of oak to the rooms behind, benches between them
    l = Line((u0, N0), (u0, S1), (s, 0))
    for t in np.arange(5, l.L - 4, 9.4): l.block(k, 'lit boards', t - 1.0, t + 1.0, 0.0, 0.08, F0, F0 + 2.5, 0x7a5636, 'ib'); [l.block(k, 'lit render', t + x - 0.04, t + x + 0.04, 0.08, 0.14, F0, F0 + 2.5, 0x2b2524, 'ib') for x in (-1.0, 0, 1.0)]; bench(k, *l.p(t + 4.7, 0.6), (0, 1), 3.0, 0x7a5636)
# round lamps in the high ceilings, in rows, with the great round grilles of the air between them
def cans(q, y, step, pw, clear=()):
    a0, b0, a1, b1 = q.bounds; g = q.buffer(-1.0)
    for i, u in enumerate(np.arange(a0 + step / 2, a1, step)):
        for j, v in enumerate(np.arange(b0 + step / 2, b1, step)):
            if not g.contains(Point(u, v)): continue
            k.lathe('lit render', u, v, [(0.2, y - 0.3), (0.2, y)], 0xd2cec4, 10, cap=False); k.face('lamp', [(u + 0.19 * math.cos(t), v + 0.19 * math.sin(t), y - 0.29) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 0xfff3df, (0, 0, -1), lit=True); H.lamps.append((u, v, y - 0.4, pw))
            if (i + j) % 3 == 0 and g.contains(Point(u + step / 2, v + step / 2)): [k.face('lit render', [(u + step / 2 + r * math.cos(t), v + step / 2 + r * math.sin(t), y - o) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], c, (0, 0, -1)) for r, o, c in ((0.62, 0.03, 0xb8b4aa), (0.46, 0.04, 0x55514e), (0.3, 0.05, 0xa09c92))]
cans(R(-47, N0, HW0, 32.5), 14.6, 4.6, 12.0); cans(R(HW1, N0, 64, 32.5), 14.6, 4.6, 12.0); cans(grand, 14.6, 4.8, 13.0); cans(back, 9.0, 4.2, 4.6)
for p in (south, down): cans(p, 9.3, 3.8, 4.0)
# the buffet along the north wall, benches, plants
l = Line((-10, -40.2), (27, -40.2), (0, 1)); counter(k, l, 0, 37, 0xe4dfd4, 0x7a5636, 1.0, 1.7, 1.08, solid=True); letters(k, l, 18.5, 7.7, 'PUHVET', 0.6, 0xfff0d0, 0.06, 'lamp', 0, BOLD, True); goods(k, l, 0.5, 36.5, 1.45, F0 + 1.14, 0.3, 0.45, SHELVES['food'][2]); both(l.p(0, 1.7), l.p(l.L, 1.7), l.n, F0 + 1.4)
l.block(k, 'lit boards', 0, l.L, 0.0, 0.1, F0 + 1.2, F0 + 2.9, DARK, 'i')
for i in range(9): l.sheet(k, 'lamp', 1.2 + i * 3.9, 4.4 + i * 3.9, F0 + 1.5, F0 + 2.6, mixed(0xd8b48a, 0xfff0d8, 0.4 + 0.3 * math.sin(i * 2)), 0.12, True)
for u in (-46, -26, 43, 62): bench(k, u, 41.9, (1, 0), 3.0, 0x7a5636)
for u in (-11.2, 28.3): [bench(k, u, v, (0, 1), 2.6, 0x7a5636) for v in (44.9, 67.5)]
letters(k, Line((C0, S1), (C1, S1), (0, -1)), 21.6, 10.6, 'LINNAHALL', 1.1, 0xfff0d0, 0.06, 'lamp', 0, HEAVY, True)
sg = Line((I0, IS0 - 0.2), (I1, IS0 - 0.2), (0, -1))
letters(k, sg, 26.7, 7.0, 'JÄÄHALL', 0.8, 0xe4f2ff, 0.06, 'lamp', 0, BOLD, True)

# ---------------------------------------------------------------- the concert hall: a half circle round the stage, by the plan
H.zone = 'a'; k = kit('in')
OCHRE, OAK2, NIGHT, STONE, BLUE, INK = 0xb07a3e, 0x7a5636, 0x2c2a33, 0xd9d4c8, 0x5c6a86, 0x3b4660
# what one drives on: the front before the stage, the ring half way up, the ways up to it, the three cuts through the upper rows to the foyer behind them
hall(FRONT, 'lit slabs', BLUE, None, 1.6, plane=lambda u, v: PIT, cy=17.7)
hall(unary_union([AISLES.intersection(disc(R1 + 0.01)).difference(disc(R0)), disc(R2).difference(disc(R1))]).intersection(NORTHERN), 'lit slabs', BLUE, None, 1.2, plane=RAKE, cy=17.7)
for q in AISLES.intersection(disc(R3)).difference(disc(R2)).intersection(NORTHERN).geoms: hall(q, 'lit slabs', BLUE, None, 1.5, plane=lambda u, v: F0, cy=17.7)
CUTS = AISLES.intersection(disc(R5 + 0.02)).difference(disc(R3)).intersection(NORTHERN); [hall(q, 'lit slabs', GRANITE, SHELL, 1.5, plane=lambda u, v: F0, cy=HEAD) for q in CUTS.geoms]
WAYIN = [R(HW0, VP, CU - RW, CV), R(CU + RW, VP, HW1, CV)]
for q in WAYIN: hall(q, 'lit slabs', BLUE, SHELL, 1.6, plane=lambda u, v: PIT, cy=7.9)
hall(STAGE_, 'lit boards', 0xb08c60, 0x33303a, 1.8, csize=3.0, cy=17.6); hall(APRON, 'lit boards', 0xb08c60, None, 1.8, plane=lambda u, v: F0, cy=17.7)
shine((CU - RW, VP - 0.2, CU + RW, CV), 17.0, PIT, 0.2, 9, (CU, 3.0)); shine((HW0, CV, HW1, 32.5), 16.0, F0, 0.4, 7, (CU, 20.0))

tread = lambda r: 5.55 + 0.41 * (r - R2 - 1.1)                            # (how high the upper rows stand; the lower ones lie on the ring's slope)
def turn(r, n=5.0):                                                      # the steps round at a way r from the middle: between the aisles and short of the front
    e = math.acos((CV - VP) / r); w = math.asin(AW / r); E = [-e, *(q for a in AIS for q in (a - w, a + w)), e]
    return [(a, b, max(1, round(math.degrees(b - a) / n))) for a, b in zip(E[::2], E[1::2]) if b - a > 0.02]
def band(kk, part, r0, y0, r1, y1, a, b, n, col, up=1, lit=False):         # a piece of a ring, from r0 at y0 to r1 at y1
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = (p + q) / 2; dy, dr = y1 - y0, r1 - r0; N_ = (-dy * math.sin(m) * up, dy * math.cos(m) * up, dr * up)
        kk.face(part, [(*pol(r0, p), y0), (*pol(r1, p), y1), (*pol(r1, q), y1), (*pol(r0, q), y0)], col(i) if callable(col) else col, N_, lit)
def drum(kk, part, r, y0, y1, a, b, n, col, in_=1, lit=False):             # a piece of an upright round wall, seen from the middle (in_ -1: from outside)
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = (p + q) / 2
        kk.face(part, [(*pol(r, p), y0), (*pol(r, q), y0), (*pol(r, q), y1), (*pol(r, p), y1)], col(i) if callable(col) else col, (-math.sin(m) * in_, math.cos(m) * in_, 0), lit)
def chairs(r, y, a, b):
    n = int((b - a) * r / 0.62)
    if n < 1: return
    s = (b - a) / n; w = 0.27 / r
    for i in range(n):
        t = a + s * (i + 0.5); c = dim(OCHRE, 0.78 + 0.34 * rnd.random()); In, Out = (-math.sin(t), math.cos(t), 0), (math.sin(t), -math.cos(t), 0); q = lambda d, e, h: (*pol(r + d, t + e * w), y + h)
        k.face('lit render', [q(-0.06, -1, 0.47), q(-0.06, 1, 0.47), q(0.38, 1, 0.44), q(0.38, -1, 0.44)], c, (0, 0, 1)); k.face('lit render', [q(-0.06, -1, 0.3), q(-0.06, 1, 0.3), q(-0.06, 1, 0.47), q(-0.06, -1, 0.47)], dim(c, 0.8), In)
        k.face('lit render', [q(0.36, -1, 0.44), q(0.36, 1, 0.44), q(0.47, 1, 1.0), q(0.47, -1, 1.0)], c, (In[0], In[1], 0.2)); k.face('lit render', [q(0.5, -1, 0.3), q(0.5, 1, 0.3), q(0.5, 1, 1.0), q(0.5, -1, 1.0)], 0x8a6238, Out)
LOWER = [(R0 + 0.62 + i * 0.93, RAKE(CU, CV - R0 - 0.62 - i * 0.93)) for i in range(6)]; UPPER = [(R2 + 1.1 + i * 0.95, tread(R2 + 1.1 + i * 0.95)) for i in range(13)]
for rows, d, y0 in ((LOWER, 0.465, PIT), (UPPER, 0.475, 5.0)):
    for i, (r, y) in enumerate(rows):
        for a, b, n in turn(r): band(k, 'lit slabs', r - d, y, r + d, y, a, b, n, INK); drum(k, 'lit slabs', r - d, y0, y, a, b, n, dim(INK, 1.25)); chairs(r, y, a + 0.12 / r, b - 0.12 / r)
        y0 = y
TOPY = tread(R3) + 0.1
for a, b, n in ((-math.acos(8 / R3), math.acos(8 / R3), 34),): band(k, 'lit slabs', R3 - 0.4, TOPY, R4, TOPY, a, b, n, BLUE); drum(k, 'lit slabs', R3 - 0.4, TOPY - 0.5, TOPY, a, b, n, INK)
# parapets round the blocks of seats: pale stone with a cap of oak, their ends down to the front
def parapet(g, foot, over, skip=lambda m: False):
    for q in getattr(g, 'geoms', [g]):
        for l in sides(list(q.exterior.coords[:-1])):
            m = l.p(l.L / 2)
            if skip(m): continue
            for i in range(n := max(1, round(l.L / 3.0))):
                A, B = l.p(l.L * i / n), l.p(l.L * (i + 1) / n); f0, f1 = foot(*A), foot(*B); h0, h1 = max(over(*A), f0 + 0.5), max(over(*B), f1 + 0.5)
                k.face('lit concrete', [(*A, f0), (*B, f1), (*B, h1), (*A, h0)], STONE, l.N); C, D = l.p(l.L * i / n, -0.24), l.p(l.L * (i + 1) / n, -0.24)
                k.face('lit boards', [(*A, h0), (*B, h1), (*D, h1), (*C, h0)], OAK2, (0, 0, 1)); k.face('lit concrete', [(*C, h0 - 0.9), (*D, h1 - 0.9), (*D, h1), (*C, h0)], INK, l.I)
            both(l.a, l.b, l.n, 14.2 if g is UP_ else F0 + 1.3)
way = lambda u, v: math.hypot(u - CU, v - CV)
parapet(LOW_, lambda u, v: PIT if v > VP - 0.05 else RAKE(u, v), lambda u, v: RAKE(u, v) + (0.55 if way(u, v) < R0 + 0.1 else 0.95))
parapet(UP_, lambda u, v: PIT if v > VP - 0.05 else F0, lambda u, v: max(F0 + 1.15, tread(way(u, v)) + 0.62), lambda m: way(*m) > R4 - 0.2)
for s in (-1, 1):                                                         # (the ring's two ends, over the front)
    a, b = sorted((CU + s * math.sqrt(R1 ** 2 - 64), CU + s * math.sqrt(R2 ** 2 - 64))); l = Line((a, VP), (b, VP), (0, 1)); l.block(k, 'lit concrete', 0, l.L, -0.2, 0.0, PIT, F0 + 1.0, STONE, 'b'); both(l.a, l.b, l.n, F0 + 1.3)
# the walls: the round one behind the last rows, boards; the gallery of the lights on its pillars; the straight ones beside the stage, dolomite and dark panels
EA = math.acos(8 / R4)
drum(k, 'lit boards', R4, TOPY, 12.6, -EA, EA, 34, lambda i: 0x6f5644 if i % 2 else 0x77604c); drum(k, 'lit render', R4 - 0.02, 12.6, 17.7, -EA, EA, 34, NIGHT)
drum(k, 'lit render', R4 - 4.0, 12.9, 13.9, -EA, EA, 34, SHELL); band(k, 'lit render', R4 - 4.0, 12.9, R4, 12.9, -EA, EA, 34, 0xcfcac0, -1); band(k, 'lit render', R4 - 4.0, 13.9, R4 - 3.4, 13.9, -EA, EA, 34, SHELL)
drum(k, 'glass', R4 - 3.2, 13.9, 15.7, -EA, EA, 34, lambda i: 0x33404f if i % 3 else 0x3d4a58); [k.box('lit render', p[0] - 0.2, p[0] + 0.2, p[1] - 0.2, p[1] + 0.2, TOPY - 0.3, 12.9, SHELL) for t in np.linspace(-1.2, 1.2, 13) for p in [pol(R4 - 3.6, t)]]
for t in np.linspace(-1.25, 1.25, 20): p = pol(R4 - 2.4, t); k.face('lamp', [(p[0] + 0.14 * math.cos(q), p[1] + 0.14 * math.sin(q), 12.88) for q in (0.4, 1.97, 3.54, 5.11)], 0xfff3df, (0, 0, -1), lit=True); H.lamps.append((*p, 12.7, 5.0))
for A in AIS:                                                             # the ways out under the last rows
    a = math.asin(AW / R3); drum(k, 'lit concrete', R3 - 0.02, HEAD, TOPY + 0.95, A - a, A + a, 1, STONE); l = Line(pol(R3 - 0.4, A - a), pol(R3 - 0.4, A + a), tuple(-q for q in (math.sin(A), -math.cos(A)))); letters(k, l, l.L / 2, HEAD + 0.35, 'VÄLJA', 0.42, 0xbfe8c8, 0.45, 'lamp', 0, BOLD, True); both(l.a, l.b, l.n, 14.2, HEAD + 0.1)
for q in getattr(CUTS, 'geoms', [CUTS]):
    for l in sides(list(q.exterior.coords[:-1])):
        if l.L > 1.0 and abs(way(*l.a) - way(*l.b)) > 0.8: inner(k, Line(l.a, l.b, l.I[:2]), 0, l.L, F0, HEAD, 'lit flags', LIME); both(l.a, l.b, l.n, 9.0)
for s, x in ((1, CU - RW), (-1, CU + RW)):
    l = Line((x, VP), (x, CV), (s, 0)); inner(k, l, 0, l.L, 7.9, 17.7, 'lit flags', LIME); both(l.a, l.b, l.n, 14.5, 8.0)
for q in WAYIN:
    a, _, b, _ = q.bounds
    for v, o in ((VP, 1), (CV, -1)): l = Line((a, v), (b, v), (0, o)); inner(k, l, 0, l.L, PIT, 7.9, 'lit flags', LIME); both(l.a, l.b, l.n, 14.5); [k.box('lamp', x - 0.5, x + 0.5, *sorted((v + o * 0.03, v + o * 0.14)), 6.9, 7.1, 0xffe9c4) for x in ((a + b) / 2,)]; H.lamps.append(((a + b) / 2, v + o * 1.4, 7.0, 8.0))
G_ = CU - RW, OP[0], OP[1], CU + RW
for x0, x1, s in ((G_[0], G_[1], 1), (G_[2], G_[3], -1)):
    l = Line((x0, CV), (x1, CV), (0, -1)); m = 11.0; w0, w1 = ((0, l.L - m) if s > 0 else (m, l.L)); d0, d1 = ((l.L - m, l.L) if s > 0 else (0, m))
    inner(k, l, w0, w1, PIT, 17.7, 'lit limestone', 0xcfc6b2); inner(k, l, d0, d1, PIT, 17.7, 'lit render', 0x4a4d52)
    for i in range(int(m / 0.55) + 1): l.block(k, 'lit render', d0 + i * 0.55 - 0.05, d0 + i * 0.55 + 0.05, 0, 0.12, PIT + 0.1, 13.0, 0x3f4247, 'itb')
    both(l.a, l.b, l.n, 14.5); inner(k, Line(l.a, l.b, (0, 1)), 0, l.L, F0, 17.6, 'lit render', 0x4b4744, o=0.4); e_ = l.L if s > 0 else 0; l.block(k, 'lit render', *sorted((e_, e_ - s * 0.5)), -0.4, 0.16, PIT, 14.5, 0x5a5d60, '')
inner(k, Line((OP[0], CV), (OP[1], CV), (0, -1)), 0, OP[1] - OP[0], 14.3, 17.7, 'lit render', NIGHT)
# its ceiling: shells of white panels in rings, each lapping the next, the lights in the dark between them
k.face('lit render', [(*pol(R4, a), 17.65) for a in np.linspace(-1.56, 1.56, 40)], NIGHT, (0, 0, -1)); tiles(k, 'lit render', R(CU - RW, VP, CU + RW, CV), 17.66, 3.0, NIGHT, -1)
HB = math.pi / 2; SH = [(7.4, 12.5, 14.6, 14.1, 54, 1), (15.9, 13.5, 20.4, 14.9, 48, 2), (21.7, 14.2, 26.0, 15.5, 60, 3), (27.3, 14.8, 31.0, 15.9, 60, 2), (32.2, 15.2, 36.4, 16.3, 60, 0)]
for r0, y0, r1, y1, n, kind in SH:
    m = 36; ym = lambda r: y0 + (y1 - y0) * (r - r0) / (r1 - r0); band(k, 'lit render', r0, y0, r1, y1, -HB, HB, m, SHELL, -1); band(k, 'lit render', r0, y0 + 0.02, r1, y1 + 0.02, -HB, HB, m // 2, 0x8d8a86, 1)
    drum(k, 'lit render', r0, y0, y0 + 0.4, -HB, HB, m, SHELL); drum(k, 'lit render', r1, y1 - 0.05, y1 + 0.3, -HB, HB, m, SHELL, -1); drum(k, 'lit render', r0 + 0.3, y0 + 0.07, y0 + 0.13, -HB, HB, m, 0xb9b5ac, -1)
    for i in range(n + 1): a = -HB + math.pi * i / n; k.bar('lit render', (*pol(r0, a), y0 - 0.03), (*pol(r1, a), y1 - 0.03), 0.12, 0.12, 0xf2efe8, 'az')
    if kind == 1:                                                         # (the shell over the stage's front: a long sunk panel between each two ribs)
        for i in range(n): a = -HB + math.pi * (i + 0.5) / n; w = lambda r: 0.32 * math.pi / n; k.face('lit render', [(*pol(r, a + e * w(r)), ym(r) - 0.015) for r, e in ((r0 + 0.8, -1), (r0 + 0.8, 1), (r1 - 0.7, 1), (r1 - 0.7, -1))], 0xbab5aa, (0, 0, -1))
    if kind in (2, 3):                                                    # (rows of round holes)
        for r in ((r0 + r1) / 2,) if kind == 2 else (r0 + 1.4, r1 - 1.4):
            for i in range(n): a = -HB + math.pi * (i + 0.5) / n; c_ = pol(r, a); k.face('lit render', [(c_[0] + 0.3 * math.cos(q), c_[1] + 0.3 * math.sin(q), ym(r) - 0.05) for q in np.linspace(0, 2 * math.pi, 9)[:-1]], 0x4a4744, (0, 0, -1))
for (r, y), n, pw in zip(((15.2, 14.2), (21.0, 15.0), (26.6, 15.7), (31.6, 16.1)), (7, 9, 11, 13), (34, 34, 32, 30)):
    for i in range(n): a = -1.45 + 2.9 * (i + 0.5) / n; p = pol(r, a); H.lamps.append((*p, y - 0.9, pw)); k.face('lamp', [(p[0] + 0.24 * math.cos(q), p[1] + 0.24 * math.sin(q), y - 0.42) for q in np.linspace(0, 2 * math.pi, 9)[:-1]], 0xffefd2, (0, 0, -1), lit=True); k.lathe('lit render', *p, [(0.26, y - 0.45), (0.2, y + 0.6)], 0x25242a, 8, cap=False)
for i in range(26):                                                       # (white cloth gathered along the front shell's lower edge)
    a, b = -HB + math.pi * i / 26, -HB + math.pi * (i + 1) / 26; m = (a + b) / 2; P_ = [(*pol(7.36, a + (b - a) * t), 12.5 - 0.62 * math.sin(math.pi * t) - 0.12) for t in np.linspace(0, 1, 6)]
    for sg in (1, -1): k.face('lit render', [(*pol(7.36, b), 12.56), (*pol(7.36, a), 12.56), *P_], 0xe8e2d6, (-math.sin(m) * sg, math.cos(m) * sg, 0))
# the stage's edge: a drop of 1.2 m, white cloth round it, two flights of steps beside its round front, a row of lamps
for l in sides(list(EDGE.exterior.coords[:-1])):
    if l.n[1] > 0.5 and l.a[1] > CV: continue
    inner(k, l, 0, l.L, PIT, F0, 'lit render', 0xdedad0); wall(l.a, l.b, l.n, F0 + 0.02)
for a, b in ((-5.6, -2.2), (19.2, 22.6)):
    for i in range(4): k.box('lit boards', a, b, CV - 1.6 + i * 0.4, CV, PIT, PIT + 0.3 * (i + 1), INK, 'bi')
for t in np.linspace(-1.35, 1.35, 26): p = pol(RS - 0.25, t); k.box('lamp', p[0] - 0.12, p[0] + 0.12, p[1] - 0.12, p[1] + 0.12, F0, F0 + 0.08, 0xffe2ae)
# the great curtain at the stage's back: a pale sun in a ring of blue flames, a band of fire on both sides of it, grey waves below (the pattern is ours, not the artist's)
c = Line((HW0 + 9, 30.6), (HW1 - 9, 30.6), (0, -1)); W_ = c.L; NS, NY = 142, 14; FIRE = (0xb8432f, 0xd8742f, 0xe3a63c, 0xc23b4a, 0xe08a4a, 0x8f3a52)
def woven(x, y):                                                          # x: -1 to 1 across, y: 0 to 1 up
    e = (x / 0.2) ** 2 + ((y - 0.47) / 0.27) ** 2; a = math.atan2(y - 0.47, x * 1.6)
    if (x / 0.022) ** 2 + ((y - 0.74 - 0.13) / 0.05) ** 2 < 1: return 0xc8372c
    if e < 1: return 0xc8372c if (x / 0.03) ** 2 + ((y - 0.52) / 0.05) ** 2 < 1 else mixed(0xe6d6bb, 0xc9b093, 0.5 + 0.5 * math.sin(y * 70 + 2 * math.sin(x * 40)))
    if e < 1.26 + 0.16 * math.sin(a * 22): return 0x3a4aa0
    if y > 0.62 + 0.16 * abs(x) + 0.03 * math.sin(x * 18): return 0x2c2a35 if (y * 9 + abs(x) * 7) % 2.4 < 0.7 and abs(x) > 0.3 else mixed(0xd9c9b0, 0xb9a48c, abs(x))
    if y > 0.44 + 0.1 * abs(x) + 0.05 * math.sin(x * 23 + 1): return FIRE[int(3 * (1 + math.sin(x * 31 + y * 9)) * 0.99) % 6] if math.sin(x * 57 + y * 41) > -0.2 else FIRE[int(abs(x) * 17 + y * 13) % 6]
    if y > 0.17 + 0.03 * math.sin(x * 14): return mixed(0x9a8b90, 0x6f6270, 0.5 + 0.5 * math.sin(x * 60 + 3 * math.sin(y * 24 + x * 9)))
    return 0xa8432c if 0.3 < abs(x) < 0.36 or 0.62 < abs(x) < 0.72 else 0x5f4a34
for i in range(NS):
    o0, o1 = (0.16 * math.sin(j * 1.9) for j in (i, i + 1)); s0, s1 = i * W_ / NS, (i + 1) * W_ / NS
    for j in range(NY * 2):
        y0, y1 = F0 + 0.12 + j * 10.4 / NY / 2, F0 + 0.12 + (j + 1) * 10.4 / NY / 2
        k.face('lit render', [c.P(s0, o0, y0), c.P(s1, o1, y0), c.P(s1, o1, y1), c.P(s0, o0, y1)], woven((s0 + s1) / W_ - 1, (j + 0.5) / NY / 2), (0.0, -1, 0))
both(c.a, c.b, c.n, F0 + 10)
for u in (*np.arange(HW0 + 4, OP[0] - 1, 6), *np.arange(OP[1] + 6, HW1 - 3, 6)): k.box('lit render', u - 1.5, u + 1.5, 29.0, 29.2, F0, 14.5, 0x3a3434)     # (black drapes in the wings)
l = Line((HW0, 32.5), (HW1, 32.5), (0, -1)); inner(k, l, 0, l.L, F0, 17.6, 'lit render', 0x4b4744, 3.0)
for u, o in ((HW0, 1), (HW1, -1)): l = Line((u, CV), (u, 32.5), (o, 0)); g = SG[1][0] - 43.5, SG[1][1] - 43.5; [inner(k, l, a, b, y, 17.6, 'lit render', 0x5d5049) for a, b, y in ((0, g[0], F0), (g[0], g[1], SG[1][2]), (g[1], l.L, F0))]
# the rig over it: three pipes with their lamps, a gallery with a rail along the back
for v, y in ((14.5, 13.6), (18.5, 13.9), (22.5, 14.2)):
    k.bar('lit metal', (OP[0] + 1, v, y + 0.3), (OP[1] - 1, v, y + 0.3), 0.1, 0.1, 0x6a6d73); k.bar('lit metal', (OP[0] + 1, v, y + 0.7), (OP[1] - 1, v, y + 0.7), 0.06, 0.06, 0x6a6d73)
    for i, u in enumerate(np.arange(OP[0] + 2.4, OP[1] - 1.5, 2.2)): k.box('lit render', u - 0.22, u + 0.22, v - 0.3, v + 0.3, y - 0.35, y + 0.2, 0x2d2e33); k.box('lamp' if i % 2 else 'lit render', u - 0.16, u + 0.16, v - 0.2, v + 0.2, y - 0.38, y - 0.34, 0xfff0d6 if i % 2 else 0x55585e)
    for u in np.arange(OP[0] + 5, OP[1] - 3, 8.7): H.lamps.append((u, v, y - 0.8, 30))
for u in (-28, 45): H.lamps.append((u, 22, 13, 20))
# a white grand piano and its stool to one side, boxes in the wing: the middle is free to drive over
PU, PV = 19.5, 14.4; k.face('lit render', [(PU + x, PV + y, F0 + 1.0) for x, y in ((-0.75, -0.8), (0.75, -0.8), (0.75, 0.1), (0.45, 0.75), (0.1, 1.2), (-0.35, 1.3), (-0.75, 1.0))], 0xf1ede2, (0, 0, 1)); [k.box('lit render', PU + x - 0.06, PU + x + 0.06, PV + y - 0.06, PV + y + 0.06, F0, F0 + 0.68, 0xd9d4c8) for x, y in ((-0.6, -0.6), (0.6, -0.6), (-0.2, 1.0))]
for l in sides([(PU + x, PV + y) for x, y in ((-0.75, -0.8), (0.75, -0.8), (0.75, 0.1), (0.45, 0.75), (0.1, 1.2), (-0.35, 1.3), (-0.75, 1.0))]): l.sheet(k, 'lit render', 0, l.L, F0 + 0.68, F0 + 1.0, 0xe4dfd3)
k.box('lit render', PU - 0.65, PU + 0.65, PV - 1.0, PV - 0.8, F0 + 0.66, F0 + 0.8, 0x2a2a2e); k.box('lit wood', PU - 0.4, PU + 0.4, PV - 1.75, PV - 1.35, F0 + 0.42, F0 + 0.5, 0x3b3532); [k.box('lit render', PU + x - 0.03, PU + x + 0.03, PV - 1.6, PV - 1.5, F0, F0 + 0.42, 0x3b3532) for x in (-0.33, 0.33)]; post(PU, PV - 0.1, 0.9, 1.5, F0 + 1.3)
for u, v in ((-15.5, 27.2), (-16.9, 26.2), (-15.9, 24.9)): k.box('lit boards', u - 0.55, u + 0.55, v - 0.4, v + 0.4, F0, F0 + 0.95, 0x2f2d2c); post(u, v, 0.55, 0.4, F0 + 1.1)

# ---------------------------------------------------------------- the ice hall: stands all round the rink, open in the middle of both ends, by the plan
H.zone = 'c'; k = kit('in'); CI = 9.2; RAMP2 = slope((0, IS0, F0), (0, 84, ICE_Y), (10, IS0, F0))
IU, IV, HU, HV, IR, GAP = 8.7, 118.0, 12.3, 24.7, 7.6, 3.7                # the rink: its middle, half its width and length, its corners; half the ways through at its ends
hall(R(I0, IS0, I1, 84), 'lit pavers', 0x9da1a3, None, 1.6, plane=RAMP2, cy=CI); hall(R(I0, 84, I1, IS1), None, None, None, plane=lambda u, v: ICE_Y, cy=CI)
RINK = Polygon([(IU - HU + IR, IV - HV + IR), (IU + HU - IR, IV - HV + IR), (IU + HU - IR, IV + HV - IR), (IU - HU + IR, IV + HV - IR)]).buffer(IR, quad_segs=7)
tiles(k, 'lit pavers', R(I0, 84, I1, IS1).difference(RINK), ICE_Y, 1.6, 0x9da1a3, 1); shine((IU - HU, IV - HV, IU + HU, IV + HV), CI, ICE_Y, 0.55, 5, (IU, IV))
LINES = [(R(-5, y - w / 2, 23, y + w / 2), c) for y, w, c in ((IV - 21, 0.12, 0xc9484a), (IV - 7.5, 0.4, 0x3f6fb5), (IV, 0.4, 0xc9484a), (IV + 7.5, 0.4, 0x3f6fb5), (IV + 21, 0.12, 0xc9484a))]
ring_ = lambda u, v, r, w: Point(u, v).buffer(r).difference(Point(u, v).buffer(r - w))
LINES += [(ring_(IU, IV, 4.0, 0.14), 0x3f6fb5), *((ring_(IU + s * 6.4, IV + t * 15, 4.0, 0.12), 0xc9484a) for s in (-1, 1) for t in (-1, 1))]
ice = RINK
for p, c_ in LINES: q = p.intersection(ice); tiles(k, 'lit render', q, ICE_Y, 3, c_, 1); ice = ice.difference(p)
tiles(k, 'lit render', ice, ICE_Y, 1.5, lambda i, j: dim(0xe6f1f8, 0.96 + 0.05 * rnd.random()), 1); H.ice = [RINK]
# round it from one way through to the other: places on the rink's edge, each with the way out from it; then the same on the other side
WEST = [(IU - GAP, IV - HV, 0, -1), (IU - HU + IR, IV - HV, 0, -1)] + [(IU - HU + IR - IR * math.sin(a), IV - HV + IR - IR * math.cos(a), -math.sin(a), -math.cos(a)) for a in [math.pi / 2 * i / 7 for i in range(1, 8)]]
WEST += [(IU - HU, IV - HV + IR + (HV - IR) * 2 * i / 12, -1, 0) for i in range(1, 12)]; WEST += [(u, 2 * IV - v, a, -b) for u, v, a, b in WEST[8::-1]]
for side in (WEST, [(2 * IU - u, v, -a, b) for u, v, a, b in WEST]):
    at = lambda s, d: (s[0] + s[2] * d, s[1] + s[3] * d)
    for A, B in zip(side, side[1:]):
        l = Line(at(A, 0), at(B, 0), (A[2] + B[2], A[3] + B[3])); L_ = l.L                 # the boards: white, a yellow foot, glass between tall posts
        l.block(k, 'lit render', 0, L_, 0, 0.12, ICE_Y, ICE_Y + 1.1, 0xf1f1ee, 'azb'); l.sheet(k, 'lit render', 0, L_, ICE_Y, ICE_Y + 0.22, 0xe0b84e, 0.13); Line(l.a, l.b, l.I[:2]).sheet(k, 'lit render', 0, L_, ICE_Y, ICE_Y + 0.22, 0xe0b84e, 0.01)
        l.sheet(kit('near'), 'clear', 0, L_, ICE_Y + 1.1, ICE_Y + 2.5, 0x5a6f74, 0.06); l.block(k, 'lit render', 0, 0.07, 0.02, 0.1, ICE_Y + 1.1, ICE_Y + 2.55, 0x3a3f45, 'b'); both(l.a, l.b, l.n, ICE_Y + 2.4)
        for i in range(7):                                                # seven steps of concrete with benches of wood, a rail behind the last
            d0, d1, y = 0.9 + i * 1.0, 1.9 + i * 1.0, ICE_Y + 0.75 + i * 0.42; P0, P1, Q0, Q1 = at(A, d0), at(A, d1), at(B, d0), at(B, d1); In = (-l.n[0], -l.n[1], 0)
            k.face('lit concrete', [(*P0, y), (*P1, y), (*Q1, y), (*Q0, y)], 0xa9aaa6, (0, 0, 1)); k.face('lit concrete', [(*P0, y - (0.75 if i == 0 else 0.42)), (*Q0, y - (0.75 if i == 0 else 0.42)), (*Q0, y), (*P0, y)], 0x8f918e, In)
            g = lambda s, d, t: tuple(p + (q - p) * t for p, q in zip(at(s, d), at(B if s is A else A, d))); c_ = dim(0x35557d if i % 2 else 0x3d608c, 0.88 + 0.24 * rnd.random())
            if math.dist(P1, Q1) > 0.6:
                a, b, c, d = g(A, d0 + 0.5, 0.03), g(B, d0 + 0.5, 0.03), g(B, d0 + 0.88, 0.03), g(A, d0 + 0.88, 0.03); k.face('lit wood', [(*a, y + 0.42), (*b, y + 0.42), (*c, y + 0.42), (*d, y + 0.42)], c_, (0, 0, 1)); k.face('lit wood', [(*a, y + 0.32), (*b, y + 0.32), (*b, y + 0.42), (*a, y + 0.42)], dim(c_, 0.8), In)
                k.face('lit wood', [(*d, y + 0.42), (*c, y + 0.42), (*c, y + 0.8), (*d, y + 0.8)], dim(c_, 1.08), In)
        o = Line(at(A, 7.9), at(B, 7.9), l.n); Y7 = ICE_Y + 0.75 + 6 * 0.42; o.sheet(k, 'lit concrete', 0, o.L, ICE_Y, Y7 + 0.3, 0xb9b8b2); both(o.a, o.b, o.n, Y7 + 1.4)
        k.bar('lit metal', (*o.a, Y7 + 1.1), (*o.b, Y7 + 1.1), 0.06, 0.06, 0x3f6fb5); k.bar('lit metal', (*o.a, Y7 + 0.3), (*o.a, Y7 + 1.1), 0.05, 0.05, 0x3f6fb5)
    for e in (side[0], side[-1]):                                         # the stands' ends at the ways through
        x = e[0]; s = 1 if x < IU else -1
        for i in range(7): y = ICE_Y + 0.75 + i * 0.42; k.face('lit concrete', [(*at(e, 0.9 + i), ICE_Y), (*at(e, 1.9 + i), ICE_Y), (*at(e, 1.9 + i), y + 0.35), (*at(e, 0.9 + i), y + 0.35)], 0xb9b8b2, (s, 0, 0))
        both(at(e, 0), at(e, 7.9), (1, 0), ICE_Y + 4.0); k.bar('lit metal', (*at(e, 0.9), ICE_Y + 1.6), (*at(e, 7.9), ICE_Y + 4.5), 0.06, 0.06, 0x3f6fb5)
    # columns that stand up through the last row, a box for the judges half way
    for v in (IV - 21, IV - 12.6, IV - 6, IV + 6, IV + 12.6, IV + 21): u = side[12][0] + side[12][2] * 7.4; k.box('lit concrete', u - 0.3, u + 0.3, v - 0.3, v + 0.3, ICE_Y, CI, 0xc3c4c0, 'tb')
u = IU - HU - 6.4
k.box('lit render', u - 1.9, u + 1.5, IV - 3.4, IV + 3.4, 6.7, 9.0, 0xe9e8e4, 't'); k.box('lamp', u + 1.5, u + 1.54, IV - 3.0, IV + 3.0, 7.3, 8.5, 0xe8d6b0); [k.box('lit render', u + 1.52, u + 1.6, IV - 3.0 + i * 1.2 - 0.05, IV - 3.0 + i * 1.2 + 0.05, 7.3, 8.5, 0x3a3f45) for i in range(6)]
# its walls, the gates in the promenade's two long ones
for u0, s in ((I0, 1), (I1, -1)):
    G0, G1 = (GATE[0] - GATE[1] / 2, GATE[0] + GATE[1] / 2)
    run((u0, IS0), (u0, IS1), (s, 0), ICE_Y, CI, 'lit concrete', 0xb9b8b2, [(G0 - IS0, G1 - IS0, GATE[2])], foot=False)
run((I0, IS1), (I1, IS1), (0, -1), ICE_Y, CI, 'lit concrete', 0xb9b8b2)
for q in GATES: passage(q, *((3.72, ICE_Y) if q.bounds[0] < 0 else (ICE_Y, 3.72)), 0, GATE[2], (-18.8, I0) if q.bounds[0] < 0 else (I1, 36.2))
back_ = Line((I0, IS1), (I1, IS1), (0, -1))
letters(k, back_, (I1 - I0) / 2, 6.6, 'LINNAHALL', 1.0, 0x3f6fb5, 0.06, 'lit render', 0, HEAVY)
back_.block(k, 'lit render', 23.7, 29.7, 0.05, 0.4, 7.85, 9.1, 0x23262d, 'i')
for s_, t in ((24.9, '2'), (28.5, '1'), (26.7, '19:80')): letters(k, back_, s_, 8.15, t, 0.6, 0xffb03a, 0.43, 'lamp', 0, BOLD, True)
# the ceiling: square panels of plaster, in each a round shell that hangs down a little; every fifth one a grille or a lamp; dark beams between
NP = 19; PU = (I1 - I0) / NP; NV = round((IS1 - IS0) / PU); PV_ = (IS1 - IS0) / NV
tiles(k, 'lit render', R(I0, IS0, I1, IS1), CI, 9.0, 0xc9c7c2, -1)
for i in range(NP):
    for j in range(NV):
        u, v = I0 + (i + 0.5) * PU, IS0 + (j + 0.5) * PV_; kind = (i * 2 + j * 3) % 9; circle = lambda r, y: [(u + r * math.cos(t), v + r * math.sin(t), y) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
        k.face('lit render', circle(1.12, CI - 0.02), 0x8f8c88, (0, 0, -1)); k.face('lit render', circle(0.98, CI - 0.1), 0xe4e1da if kind else 0x4a4a4c, (0, 0, -1))
        for a, b in zip(circle(0.98, CI - 0.1), circle(0.98, CI - 0.1)[1:] + circle(0.98, CI - 0.1)[:1]): k.face('lit render', [a, b, (b[0], b[1], CI), (a[0], a[1], CI)], 0xb5b2ac, (a[0] - u, a[1] - v, 0))
        if kind == 0: k.face('lit render', circle(0.62, CI - 0.12), 0x8a8986, (0, 0, -1)); k.face('lit render', circle(0.34, CI - 0.14), 0x3a3a3c, (0, 0, -1))
        if kind in (4, 7) or (kind == 1 and abs(u - IU) < 13 and abs(v - IV) < 26): k.face('lamp', circle(0.5, CI - 0.13), 0xf6faff, (0, 0, -1), lit=True); H.lamps.append((u, v, CI - 0.3, 12.0))
for i in range(1, NP, 1): x = I0 + i * PU; k.box('lit render', x - 0.05, x + 0.05, IS0, IS1, CI - 0.04, CI, 0x6f6d6b, 't')
for j in range(1, NV): x = IS0 + j * PV_; k.box('lit render', I0, I1, x - 0.05, x + 0.05, CI - 0.04, CI, 0x6f6d6b, 't')
for s in (-1, 1): k.box('lit concrete', *sorted((IU + s * 13.4, IU + s * 14.0)), IS0 + 8, IS1, CI - 0.75, CI, 0x55565a, 't')                 # (the two long beams over the first rows)
# the machine that mends the ice stands in its corner
k.box('lit render', 29.6, 33.2, 156.0, 157.6, ICE_Y + 0.5, ICE_Y + 1.7, 0x3f6fb5); k.box('lit render', 29.8, 31.2, 156.1, 157.5, ICE_Y + 1.7, ICE_Y + 2.2, 0xe3e6ea); [k.box('lit render', x - 0.45, x + 0.45, 155.9, 157.7, ICE_Y, ICE_Y + 0.9, 0x1f2024) for x in (30.5, 32.4)]; post(31.4, 156.8, 2.0, 1.0, ICE_Y + 2.2)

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
