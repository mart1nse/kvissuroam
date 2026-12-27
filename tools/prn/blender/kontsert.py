"""Pärnu Concert Hall, its foyer, the walk round the hall and the hall itself one drives through. Run: <venv python> tools/prn/blender/kontsert.py

Its outside stays tools/prn/blender/marks.py's (marksfine.js leaves the door's bay of glass out). The way in is where the doors are, on the square under the canopy: one
bay of the glass, 3 m wide for a car. No plan was found. What is known: a great hall of some 360 m2 and a stage of 234, a stair in the south-west up to a gallery on the
second floor, glass from the ground to the roof round the west end. How the hall stands in the house, its seats, its organ and its sails are made up in that."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

BIRCH, WHITE_, STEEL_, SEA, SAND_ = 0xdcb685, 0xf2efe8, 0x8d979e, 0x5f8a94, 0xcac4ba
# the block's outline (marksfine.js HALL), the door's bay of glass set into it as a wall of its own
RIM = [(2924.95, 1798.65), (2917.9, 1799.7), (2912.85, 1800.8), (2908.15, 1804.05), (2905.45, 1809.0), (2905.15, 1812.8), (2905.35, 1816.35), (2906.05, 1821.37), (2906.93, 1824.4), (2908.45, 1828.25), (2910.9, 1830.85), (2915.4, 1834.2), (2918.95, 1835.15),
       (2954.4, 1833.95), (2960.35, 1831.35), (2963.95, 1826.2), (2965.35, 1818.1), (2964.7, 1809.85), (2962.1, 1801.25), (2957.9, 1798.3), (2945.75, 1797.4)]
O = (2905.2, 1816.4); Y, S, TOP = 3.2, 4.25, 20.6                      # (the floor, the stage, the foyer's ceiling)
begin('kontsert', O, (O[0], O[1] + 10), [(z - O[1], O[0] - x) for x, z in RIM], Y, 7.6, 6.6, 21.5, city='prn')     # (u: to the south, v: out to the square)
kept(0.34); thick(0.5)
i = kit('in'); over = roof_over(252, 2935, 1816, 60); A, B = [(z - O[1], O[0] - x) for x, z in ((2906.05, 1821.37), (2906.93, 1824.4))]
D = front((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, H.F); main = gate('front door', D, D.L / 2, 2.96, 3.3, 'flat', far=1.4, wood=0x5a6066, trim=0x9aa1a5, wall=0x9aa1a5, inwall=STEEL_, band=0.1, leaf=False, stone=0xb5b2ab, deep=0.2)
IN = H.poly.buffer(-0.5, join_style=2)

# ---------------------------------------------------------------- the hall's own body in the middle, a round-cornered box of birch; foyer to the west, a walk round it
FACE = box(-7.7, -50.1, 7.7, -20.9).buffer(3.9, 6); CORE = FACE.buffer(-0.6); V0, V1, U = -17.0, -54.0, 11.6
FOY = IN.intersection(box(-30, -17.0, 30, 0)).difference(FACE); RUN = IN.intersection(box(-30, -70, 30, -17.0)).difference(FACE)
hall(FOY, 'lit slabs', SAND_, None, 1.6, cy=TOP, first=True); hall(RUN, 'lit boards', 0xb99a78, WHITE_, 1.7, cy=7.4)
GALL = [IN.intersection(box(-30, -17.0, 30, 0)).difference(Point(0.0, 3.0).buffer(r, 24)).difference(FACE) for r in (13.4, 14.4, 15.4)]; LEV = (8.0, 12.3, 16.6)
tiles(i, 'lit render', FOY, TOP, 2.0, WHITE_, -1); under(over, 'the foyer', FOY, TOP, 1.0)
for g, y in zip(GALL, LEV):                                            # (three galleries round the open middle, white fronts and a thin rail)
    tiles(i, 'lit render', g, y, 1.6, WHITE_, -1); tiles(i, 'lit boards', g, y + 0.45, 1.8, 0xb99a78, 1)
    for a, b in zip(list(g.exterior.coords), list(g.exterior.coords)[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if math.hypot(m[0], m[1] - 3.0) > 15.6 or IN.exterior.distance(Point(m)) < 0.05 or FACE.exterior.distance(Point(m)) < 0.3 or math.dist(a, b) < 0.05: continue
        q = 1 / math.hypot(m[0], m[1] - 3.0); q = Line(a, b, (-m[0] * q, (3.0 - m[1]) * q)); q.block(i, 'lit render', 0, q.L, 0.0, 0.1, y - 0.04, y + 0.62, WHITE_, 'i'); q.block(i, 'lit wood', 0, q.L, 0.0, 0.08, y + 1.42, y + 1.5, BIRCH, ''); q.block(i, 'lit render', 0.0, 0.04, 0.02, 0.06, y + 0.6, y + 1.42, STEEL_, 'tb')
for y in LEV: [H.lamps.append((u, v, y - 0.6, 2.4)) for u in (-13.5, -8, 8, 13.5) for v in (-14.0,)]

# ---------------------------------------------------------------- the outer wall from inside: glass from the floor to the roof round the foyer, windows along the walk
for l in H.F:
    p, q = H.span[id(l)] if id(l) in H.span else (0.55, l.L - 0.55); m = l.p((p + q) / 2, -0.5)
    if l is D: lining(l, [main, w_ := Op(main.s, 2.9, 7.0, TOP - 0.3, 'flat')], Y, TOP, STEEL_); window(l, w_, STEEL_, frame=0x59636a, across=2, rows=1.45, out=False, inwall=STEEL_, din=0.22, power=0.35); continue
    west = m[1] > -13; n = 1 if q - p < 5.5 else 2 if q - p < 9 else round((q - p) / 4.6); top = TOP if west else 7.4; ops = [Op(p + (q - p) * (j + 0.5) / n, min(3.4, (q - p) / n - 0.5) if west else 1.5, Y + (0.35 if west else 0.8), TOP - 0.3 if west else 6.7, 'flat') for j in range(n)]
    for o in ops: window(l, o, STEEL_, frame=0x59636a, across=3 if o.w > 2.6 else 2 if o.w > 1.6 else 1, rows=1.45, out=False, inwall=STEEL_ if west else WHITE_, din=0.22, power=0.3)
    lining(l, ops, Y, top, STEEL_ if west else WHITE_, dado=None if west else (1.0, 0xb99a78, 'lit boards'))

# ---------------------------------------------------------------- the birch body: a way through its front, one to each side before the stage
FR = Line((-7.7, V0), (7.7, V0), (0, 1)); mid = Op(FR.at(0, V0), 4.8, Y, Y + 3.5, 'flat')
SD = [Line((s * U, -50.1), (s * U, -20.9), (s, 0)) for s in (-1, 1)]; side_ = [Op(l.at(l.p(0)[0], -36.6), 4.4, Y, Y + 3.4, 'flat') for l in SD]
C1 = 18.4
arches(FR, 0.6, [mid], Y, TOP, C1, BIRCH, 'lit boards', trim=0x6b5a4a, band=0.16, bcol=0xd2a877)
for l, o in zip(SD, side_): arches(l, 0.6, [o], Y, 7.4, C1, BIRCH, 'lit boards', trim=0x6b5a4a, band=0.16, bcol=0xd2a877)
for sg, ring_ in ((1, FACE), (-1, CORE)):                              # (its round corners and the wall behind the stage)
    c = list(ring_.exterior.coords)
    for a, b in zip(c, c[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); flat = math.dist(a, b) > 5
        if flat and m[1] > -50: continue
        e = (-(b[1] - a[1]), b[0] - a[0]); e = e if (e[0] * m[0] + e[1] * (m[1] + 35.5)) * sg > 0 else (-e[0], -e[1]); n = 1 / math.hypot(*e); q = Line(a, b, (e[0] * n, e[1] * n))
        inner(q, [], Y, (TOP if m[1] > V0 - 4 else 7.4) if sg > 0 else C1, BIRCH if sg > 0 else 0xd2a877, part='lit boards')
        wall(a, b, q.n, 12.0)
for l, n in ((FR, 1), *((q, 0) for q in SD)):                          # (upright battens on its outside, the name over the way in)
    for s in np.arange(0.35, l.L, 0.7):
        o = mid if n else side_[SD.index(l)]; y = o.y1 + 0.3 if abs(s - o.s) < o.w / 2 + 0.3 else Y
        l.block(i, 'lit boards', s - 0.06, s + 0.06, 0.0, 0.14, y, (8.0 if n else 7.4), 0xc79a66, 'tb')
for sg in (-1, 1):                                                     # (over the two ways round it: the foyer's back wall)
    q = [u for g in [IN.intersection(LineString([(sg * 8, V0), (sg * 30, V0)]))] for u, _ in g.coords]; q = Line((min(q), V0), (max(q), V0), (0, 1)); inner(q, [], 7.4, TOP, WHITE_)
for q in (box(-2.4, V0 - 0.62, 2.4, V0 + 0.02), box(-U - 0.02, -38.8, -U + 0.62, -34.4), box(U - 0.62, -38.8, U + 0.02, -34.4)): hall(q, 'lit boards', 0xa98766, None, 1.8)
letters(i, FR, FR.L / 2, 9.55, 'PÄRNU', 1.25, 0xfff0d2, 0.08, 'lamp', space=1.12); letters(i, FR, FR.L / 2, 13.75, 'KONTSERDIMAJA', 0.95, 0x6b5a4a, 0.06, 'lit wood', 0.1)
for u in (-6, -2, 2, 6): H.lamps.append((u, V0 + 1.4, 11.2, 3.0)); H.lamps.append((u, V0 + 1.6, 7.0, 1.5))

# ---------------------------------------------------------------- the foyer: a stair that winds up in the south-west, a bar, tables by the glass, lamps like drops of rain
SC = (11.6, -8.6)
for n in range(30):
    a0, a1 = [math.radians(200 - 13 * (n + e)) for e in (0, 1.02)]; y = Y + 0.16 * (n + 1); r0, r1 = 0.75, 2.5
    P = [(SC[0] + r * math.cos(a), SC[1] + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
    i.face('lit boards', [(*p, y) for p in P], 0xb99a78, (0, 0, 1)); i.face('lit render', [(*p, y - 0.24) for p in P[::-1]], WHITE_, (0, 0, -1)); i.face('lit render', [(*P[0], y - 0.16), (*P[1], y - 0.16), (*P[1], y), (*P[0], y)], WHITE_, (math.sin(a0), -math.cos(a0), 0))
    i.face('lit render', [(*P[1], y - 0.3), (*P[2], y - 0.14), (*P[2], y + 1.05), (*P[1], y + 0.9)], WHITE_, (math.cos(a0), math.sin(a0), 0)); i.face('lit render', [(*P[1], y - 0.3), (*P[2], y - 0.14), (*P[2], y + 1.05), (*P[1], y + 0.9)], WHITE_, (-math.cos(a0), -math.sin(a0), 0))
i.lathe('lit render', *SC, [(0.75, Y), (0.75, 9.4)], WHITE_, 18, cap=True); post(SC[0], SC[1], 2.35, 2.35, 9.0)
bar = Line((-13.6, -15.4), (-13.6, -10.2), (1, 0)); counter(i, bar, 0.1, 5.1, SEA, WHITE_, solid=True); BK = Line((-15.7, -15.0), (-15.7, -10.8), (1, 0)); BK.block(i, 'lit boards', 0, BK.L, -0.3, 0.0, Y, Y + 2.4, BIRCH, 'b')
for y in (Y + 1.1, Y + 1.6, Y + 2.05):
    BK.block(i, 'lit wood', 0.1, BK.L - 0.1, 0.0, 0.24, y - 0.04, y, 0x6b5a4a, 'o')
    for s in np.arange(0.3, BK.L - 0.2, 0.24): u, v = BK.p(s, 0.12); i.lathe('lit render', u, v, [(0.045, y), (0.045, y + 0.17), (0.015, y + 0.24), (0.015, y + 0.3)], rnd.choice((0x7fa08a, 0xc79a6b, 0xa9626a, 0xd8d2b8, 0x5f7f98)), 6)
post(-15.85, -12.9, 0.3, 2.2, Y + 2.4)
for u, v in ((-13.2, -7.2), (-11.0, -4.6), (-7.9, -2.9), (-10.0, -8.3)): cafe(i, u, v, SEA, 3)
sofa(i, 13.9, -14.2, (0, 1), 3.4, SEA); plant(i, 9.4, -3.4, 2.2); plant(i, -4.6, -2.0, 2.0)
for n in range(26):                                                    # (drops of glass on long wires over the open middle)
    a, r = n * 2.4, 0.9 * math.sqrt(n + 0.5); u, v, y = r * 1.25 * math.cos(a), -7.4 + r * math.sin(a), 9.2 + 6.2 * ((n * 0.618) % 1.0)
    i.lathe('lamp', u, v, [(0.0, y - 0.3), (0.13, y - 0.16), (0.1, y + 0.02), (0.0, y + 0.3)], (0xfff0d2, 0xffe0b0, 0xe8f2f4)[n % 3], 8, cap=False); i.bar('lit render', (u, v, y + 0.28), (u, v, TOP), 0.012, 0.012, STEEL_, 'az')
    if n % 3 == 0: H.lamps.append((u, v, y, 3.4))

# ---------------------------------------------------------------- the walk round the hall: a line of light, pictures on the birch
for l, s in zip(SD, (-1, 1)):
    strip(i, (s * 14.4, -20), (s * 14.4, -52), 7.38, 0.16, 0.9)
    for n, v in enumerate((-23.5, -27.0, -30.5, -42.5, -46.0)):
        f = (lambda a, b, n=n: mixed(mixed(0xf0b79a, 0x8a7fae, b), 0x5f8a94, 1.0 if b < 0.3 + 0.1 * math.sin(a * 7 + n) else 0.0), lambda a, b, n=n: mixed(0xe9dcc4, 0xa9626a, 0.5 + 0.5 * math.sin(6 * (a + b) + n)), lambda a, b, n=n: mixed(0x7fa08a, 0xf1ddb2, 0.5 + 0.5 * math.sin(a * 9 + 5 * math.sin(b * 4 + n))))[n % 3]
        panel(i, l, l.at(l.p(0)[0], v), Y + 0.95, 1.9, 1.5, WHITE_, 0x6b5a4a, 0.16, 'flat', f)
strip(i, (-9, -56.6), (9, -56.6), 7.38, 0.16, 0.9)
for u, v in ((-15.6, -21), (15.6, -46), (-14.6, -51.5)): bench(i, u, v, (0, 1), 2.4, BIRCH); post(u, v, 0.35, 1.3, Y + 0.6)

# ---------------------------------------------------------------- the great hall
AIS = 2.35; TIER = lambda u, v: Y + 0.14 + 2.2 * max(0.0, (v + 32.8) / 12.4)
hall(CORE, 'lit boards', 0xa98766, None, 1.8, cy=C1); under(over, 'the hall', CORE, C1, 1.0)
for a, b in ((-10.9, -AIS), (AIS, 10.9)):
    blk = box(a, -32.8, b, -18.4).intersection(CORE.buffer(-0.02)); tiles(i, 'lit boards', blk, TIER, 1.8, 0xa98766, 1)
    rows(i, a + 0.35, b - 0.35, -32.6, -20.6, (0, -1), step=1.05, kind='seat', cloth=SEA, col=0xc79a66, plane=TIER, solid=False); post((a + b) / 2, -25.6, (b - a) / 2, 7.2, Y + 3.2)
    u, n = (b, 1) if b < 0 else (a, -1)
    for v0, v1 in zip(np.linspace(-32.8, -17.7, 8), np.linspace(-32.8, -17.7, 8)[1:]): i.face('lit boards', [(u, v0, Y), (u, v1, Y), (u, v1, TIER(u, v1) + 0.95), (u, v0, TIER(u, v0) + 0.95)], 0xc79a66, (n, 0, 0)); i.face('lit boards', [(u - 0.1 * n, v0, Y), (u - 0.1 * n, v1, Y), (u - 0.1 * n, v1, TIER(u, v1) + 0.95), (u - 0.1 * n, v0, TIER(u, v0) + 0.95)], 0xc79a66, (-n, 0, 0))
    i.bar('lit wood', (u - 0.05 * n, -32.8, TIER(u, -32.8) + 0.98), (u - 0.05 * n, -17.7, TIER(u, -17.7) + 0.98), 0.16, 0.07, 0x6b5a4a, 'az')
    for v in np.arange(-31.5, -18, 2.6): i.box('lamp', u, u + 0.03 * n, v - 0.14, v + 0.14, Y + 0.22, Y + 0.3, 0xffe2b0, ''); H.lamps.append((u + 0.5 * n, v, Y + 0.7, 0.3))
    i.face('lit boards', [(a, -32.8, Y), (b, -32.8, Y), (b, -32.8, Y + 0.95), (a, -32.8, Y + 0.95)], 0xc79a66, (0, -1, 0)); i.box('lit wood', a, b, -32.85, -32.68, Y + 0.92, Y + 0.99, 0x6b5a4a, '')
BY = 9.6                                                               # (a balcony round three sides)
RIMB = CORE.difference(box(-8.6, -60, 8.6, -22.4)).intersection(box(-12, -40.0, 12, -10)); tiles(i, 'lit render', RIMB, BY, 1.4, 0xe9dcc4, -1); tiles(i, 'lit boards', RIMB, BY + 0.4, 1.8, 0xa98766, 1); spots(i, RIMB, 3.0, 1.3, y=BY)
for a, b, n in (((-8.6, -22.4), (8.6, -22.4), (0, -1)), ((-8.6, -40.0), (-8.6, -22.4), (1, 0)), ((8.6, -40.0), (8.6, -22.4), (-1, 0)), ((-11, -40.0), (-8.6, -40.0), (0, -1)), ((8.6, -40.0), (11, -40.0), (0, -1))):
    q = Line(a, b, n); q.block(i, 'lit boards', 0, q.L, 0.0, 0.14, BY - 0.1, BY + 1.4, 0xe0bd8d, 'i'); q.block(i, 'lamp', 0.2, q.L - 0.2, 0.14, 0.17, BY + 0.04, BY + 0.09, 0xffe2b0, 'i'); q.block(i, 'lit wood', 0, q.L, -0.02, 0.16, BY + 1.4, BY + 1.47, 0x6b5a4a, '')
rows(i, -8.4, 8.4, -22.0, -18.6, (0, -1), step=1.05, kind='seat', cloth=SEA, col=0xc79a66, plane=lambda u, v: BY + 0.4 + 0.3 * (v + 22.4), solid=False)
for s in (-1, 1): rows(i, *sorted((s * 9.0, s * 10.6)), -39.4, -23.4, (-s, 0), step=0.95, kind='seat', cloth=SEA, col=0xc79a66, plane=lambda u, v: BY + 0.4 + 0.25 * (abs(u) - 8.6), solid=False)
STG = CORE.intersection(box(-12, -60, 12, -40.2)); tiles(i, 'lit boards', STG, S, 1.6, 0xd2a877, 1); sf = Line((-10.99, -40.2), (10.99, -40.2), (0, 1)); sf.block(i, 'lit boards', 0, sf.L, -0.1, 0.0, Y, S, 0xc79a66, 'itb'); sf.block(i, 'lit wood', 0, sf.L, -0.08, 0.05, S - 0.08, S + 0.015, 0x6b5a4a, 'i')
post(0, -47.0, 10.9, 6.75, S)
pn = 0x1f2126                                                          # (a grand piano with its lid up, the players' chairs and desks in arcs, drums behind)
G = [(-6.2, -42.0), (-4.5, -42.0), (-4.5, -42.5), (-4.55, -43.3), (-4.95, -44.0), (-5.35, -44.35), (-5.9, -44.3), (-6.2, -43.8)]; g_ = Polygon(G)
for a, b in zip(G, G[1:] + G[:1]): q = Line(a, b, (0, 1)); e = (b[1] - a[1], a[0] - b[0]); n = 1 / math.hypot(*e); e = (e[0] * n, e[1] * n); e = e if (e[0] * ((a[0] + b[0]) / 2 + 5.3) + e[1] * ((a[1] + b[1]) / 2 + 43.1)) > 0 else (-e[0], -e[1]); i.face('lit wood', [(*a, S + 0.62), (*b, S + 0.62), (*b, S + 0.98), (*a, S + 0.98)], pn, (*e, 0))
tiles(i, 'lit wood', g_, S + 0.98, 1.0, 0x3a3230, 1); i.face('lit wood', [(-6.2, -42.4, S + 1.0), (-6.2, -43.9, S + 1.0), (-4.75, -43.75, S + 1.95), (-4.7, -42.4, S + 1.95)], pn, (0.5, 0, -0.8)); i.face('lit wood', [(-6.2, -42.4, S + 1.0), (-6.2, -43.9, S + 1.0), (-4.75, -43.75, S + 1.95), (-4.7, -42.4, S + 1.95)], pn, (-0.5, 0, 0.8))
i.box('lit render', -6.1, -4.6, -42.02, -41.8, S + 0.66, S + 0.72, WHITE_, 'b'); [i.box('lit wood', u - 0.05, u + 0.05, v - 0.05, v + 0.05, S, S + 0.62, pn, 'tb') for u, v in ((-6.05, -42.2), (-4.65, -42.2), (-5.6, -44.0))]; i.box('lit wood', -5.8, -4.95, -41.5, -41.15, S + 0.36, S + 0.46, 0x5a2f33, 'b')
for r, m in ((3.4, 8), (4.7, 12), (6.0, 15), (7.3, 17)):
    for j in range(m):
        t = math.radians(8 + 164 * (j + 0.5) / m); u, v = 1.6 + r * math.cos(t) * 1.05, -41.0 - r * math.sin(t)
        if not CORE.buffer(-0.7).contains(Point(u, v)) or (u < -3.8 and v > -45): continue
        y = S + (0.0 if r < 5 else 0.18 if r < 7 else 0.36); d = (1.6 - u, -41.0 - v); l = math.hypot(*d); d = (d[0] / l, d[1] / l)
        i.box('lit wood', u - 0.21, u + 0.21, v - 0.21, v + 0.21, y + 0.42, y + 0.47, 0x2f3338, 'b'); i.box('lit wood', u - d[0] * 0.2 - 0.18 * abs(d[1]) - 0.02, u - d[0] * 0.2 + 0.18 * abs(d[1]) + 0.02, v - d[1] * 0.2 - 0.18 * abs(d[0]) - 0.02, v - d[1] * 0.2 + 0.18 * abs(d[0]) + 0.02, y + 0.5, y + 0.9, 0x2f3338, 'b')
        x, z = u + d[0] * 0.55, v + d[1] * 0.55; i.bar('lit render', (x, z, y), (x, z, y + 0.95), 0.03, 0.03, 0x2f3338, 'az'); w = (-d[1] * 0.24, d[0] * 0.24); i.face('lit render', [(x - w[0], z - w[1], y + 0.92), (x + w[0], z + w[1], y + 0.92), (x + w[0] + d[0] * 0.12, z + w[1] + d[1] * 0.12, y + 1.24), (x - w[0] + d[0] * 0.12, z - w[1] + d[1] * 0.12, y + 1.24)], 0xf2ead8, (-d[0], -d[1], 0.4))
for n, u in enumerate((-2.6, -1.3, 0.0, 1.3)): i.lathe('lit wood', u, -50.6 - 0.2 * (n % 2), [(0.1, S + 0.2), (0.42, S + 0.5), (0.45, S + 0.86)], 0xb5704f, 14, cap=False); i.lathe('lit render', u, -50.6 - 0.2 * (n % 2), [(0.0, S + 0.88), (0.45, S + 0.87)], 0xf2ead8, 14, cap=False)
i.box('lit wood', 1.0, 2.0, -41.35, -40.75, S, S + 0.2, 0x6b5a4a, 'b')
ow = Line((-7.6, -52.9), (7.6, -52.9), (0, 1)); ow.block(i, 'lit boards', 0.3, ow.L - 0.3, 0.0, 0.75, S, S + 3.0, 0xe0bd8d, 'ib')    # (an organ over the players)
for n in range(39):
    t = (n - 19) / 19.0; h = 2.6 + 5.2 * (0.5 + 0.5 * math.cos(3 * math.pi * t)) * (1 - 0.35 * abs(t)) + 0.6 * abs(t); u = t * 6.8; r = 0.15
    i.lathe('lit render', u, -52.4, [(0.05, S + 3.0), (r, S + 3.5), (r, S + 3.0 + h)], 0xdfe3e2 if n % 2 else 0xd3c6a4, 8, cap=False)
    if n % 6 == 0: H.lamps.append((u, -50.8, S + 6.5, 4.6))
for s in (-1, 1): ow.block(i, 'lit boards', ow.L / 2 + s * 7.15 - 0.2, ow.L / 2 + s * 7.15 + 0.2, 0.0, 0.8, S, 15.0, 0xe0bd8d, 'ib')
# sails of birch under the ceiling, each a wave across the hall; panels that turn along the walls
for n, v in enumerate(np.arange(-20.8, -51.5, -4.4)):
    w = lambda u, z, v=v: 15.8 + 0.6 * math.cos(u * 0.42) + 0.22 * (z - v); tiles(i, 'lit boards', box(-8.8, v - 1.6, 8.8, v + 1.6), w, 1.3, 0xe0bd8d, -1)
    for u in (-7.2, -2.4, 2.4, 7.2): H.lamps.append((u, v - 2.2, 14.6, 5.2)); i.lathe('lamp', u, v - 2.2, [(0.0, 15.7), (0.2, 15.78), (0.2, 16.1)], 0xfff0d2, 9, cap=False)
tiles(i, 'lit render', CORE, C1 - 0.02, 2.2, 0x565d66, -1)
for l in SD:
    q = Line(l.p(0, -0.6), l.p(l.L, -0.6), (-l.n[0], -l.n[1]))
    for n, v in enumerate(np.arange(-24.0, -50.0, -2.1)):
        s = q.at(q.p(0)[0], v); e = 0.32 if n % 2 else 0.1; y0 = 11.6 if v > -40.5 else 7.2; y1 = 14.9; a, b = q.P(s - 0.85, 0.05 + e, y0), q.P(s + 0.85, 0.42 - e, y0)
        i.face('lit boards', [a, b, (b[0], b[1], y1), (a[0], a[1], y1)], 0xc79a66 if n % 3 else 0xe9cfa4, (q.n[0], q.n[1], 0))
solid(12.0)
finish(power=1.15)
