"""Endla Theatre in Pärnu, its foyer, hall and stage one drives through. Run: <venv python> tools/prn/blender/teater.py

Its outside stays tools/prn/blender/endla.py's (endlafine.js opens its walls at the two doors). The way in is the middle one of the glass doors under the canopy
(3 m wide for a car, 2.3 in life); the other is the scenery's door at the back, in the corner where the slanted air photos of two years have a lorry standing. No plan was
found. What is known is the shape from the roofs: the front block with its glass bands, the hall behind it under the arched roof, the stage under the tower, a side stage
to each side; the foyer's gallery, the hall's seats and the scenery are made up in it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

CREAM, NIGHT, WINE, STONE_, BLACK_ = 0xf1ebdf, 0x5d6a8c, 0xb85868, 0xbfb6a8, 0x35333b
OUT = [(-14.7, -0.2), (13.8, -0.2), (13.8, -41.4), (12.5, -41.4), (12.5, -60), (-14.8, -60), (-14.8, -56.2), (-23.1, -56.2), (-23.1, -41.5), (-14.7, -41.5)]
Y, S, FOY, C = 5.16, 6.1, 17.3, -0.45                                  # (the floor, the stage's boards, the foyer's ceiling, the hall's middle)
begin('teater', (2747.4, 2017.45), (2737.438, 2018.322), OUT, Y, 9.2, 8.0, 21.0, city='prn')      # (u: to the right as one stands before it, v: out to the square)
kept(); thick(0.5)
F, W, E, L_ = front(0, -0.2, H.F), front(13.8, -20, H.F), front(-14.7, -20, H.F), front(-19, -56.2, H.F); i = kit('in'); over = roof_over(415, 2752, 2047)
main = gate('front door', F, F.at(-0.35, -0.2), 3.0, 3.2, 'flat', far=1.2, wood=0x3b4046, trim=0x3b4046, wall=0xadaba7, inwall=CREAM, band=0.12, leaf=False, g=5.14, stone=0xb5b2ab, deep=0.25)
dock = gate('scenery door', L_, L_.at(-19.2, -56.2), 4.0, 3.9, 'flat', far=2.4, trim=0x8f9499, wall=0xc3c1bc, inwall=0xb9b4ac, band=0.18, leaf=False, deep=0.25)
for q, o in ((main, F), (dock, L_)): o.block(i, 'lit render', q.s - q.w / 2 - 0.1, q.s + q.w / 2 + 0.1, -0.95, -0.5, q.y1 + 0.02, q.y1 + 0.4, 0x7d8288, '')                       # (what the door goes up into)

# ---------------------------------------------------------------- the ground one drives on: foyer, hall, two ramps up to the stage, the side stage, a ramp down to its door
AL, AR = [(C + s * 7.2 - 1.75, C + s * 7.2 + 1.75) for s in (-1, 1)]
FO, HA = box(-14.2, -13.5, 13.3, -0.7), box(-14.2, -40.5, 13.3, -14.0)
UPS = [box(a, -38.4, b, -31.8) for a, b in (AL, AR)]; up = lambda u, v: Y + (S - Y) * (-31.8 - v) / 6.6
APR = box(C - 5.45, -40.5, C + 5.45, -36.4).union(box(AL[0], -40.5, AR[1], -38.4)); SCN = box(-9.7, -57.9, 8.55, -41.1); MOUTH = box(AL[0], -41.15, AR[1], -40.45)
SIDE, DOWN = box(-22.6, -55.7, -10.3, -42.0), box(-21.3, -55.75, -17.1, -48.6); down = lambda u, v: S + (Y - S) * min(1.0, (-48.6 - v) / 7.1); GAPS = box(-10.4, -48.6, -9.6, -43.4)
level_ = lambda y: (lambda u, v: y)
for q in UPS: hall(q, 'lit boards', 0x9b7a5a, None, 1.6, plane=up)
hall(DOWN, 'lit slabs', 0xa9a49c, None, 1.8, plane=down)
hall(APR, 'lit boards', 0x8a6a4e, None, 1.6, plane=level_(S)); hall(MOUTH, 'lit boards', 0x6d5644, None, 1.6, plane=level_(S)); hall(SCN, 'lit boards', 0x5f5048, None, 1.6, plane=level_(S), cy=24.0)
hall(GAPS, 'lit boards', 0x5f5048, None, 1.6, plane=level_(S), cy=11.5); hall(SIDE.difference(DOWN), 'lit boards', 0x8d8379, None, 1.6, plane=level_(S), cy=14.0); tiles(i, 'lit render', SIDE, 14.0, 2.2, 0xb9b4ac, -1); tiles(i, 'lit render', SCN, 24.0, 3.0, BLACK_, -1)
hall(FO, 'lit slabs', STONE_, None, 1.5, cy=FOY); hall(HA.difference(unary_union([*UPS, APR])), 'lit boards', 0x7e6354, None, 1.8, cy=17.0)
for a in (AL, AR): hall(box(a[0] + 0.1, -14.05, a[1] - 0.1, -13.45), 'lit boards', 0x7e6354, None, 1.5)
bow = lambda u, v: 17.2 + 2.7 * math.cos(math.pi * (u - C) / 30.0)
under(over, 'the foyer', FO, FOY); under(over, 'the hall', HA, bow, 0.9); under(over, 'the stage', SCN, 24.0); under(over, 'the side stage', SIDE, 14.0)

# ---------------------------------------------------------------- the foyer: two storeys high behind the glass, a gallery along its back
glassy = [Op(F.at(-0.35, -0.2), 17.0, y0, y1, 'flat') for y0, y1 in ((10.0, 14.2), (15.05, 17.1))]; small = [Op(F.at(u, -0.2), 2.3, 5.85, 8.1, 'flat') for u in (-7.19, -3.77, 3.07, 6.49)]
for q in glassy: window(F, q, CREAM, frame=0x3b4046, across=11, rows=1.4, out=False, inwall=CREAM, din=0.3, power=0.4)
for q in small: window(F, q, CREAM, frame=0x3b4046, across=2, rows=1.6, out=False, inwall=CREAM, din=0.3)
lining(F, [main, *glassy, *small], Y, FOY, CREAM)
OAKY = (2.6, 0xc79a6b, 'lit boards'); part_ = lambda l, a, b, ops, top, **o: lining(l, ops, Y, top, s0=min(l.at(l.p(0)[0], a), l.at(l.p(0)[0], b)), s1=max(l.at(l.p(0)[0], a), l.at(l.p(0)[0], b)), **o)
rounds = {id(l): [Op(l.at(l.p(0)[0], v), 0.95, y, y + 0.95, 'round') for v in (-2.2, -4.5, -6.8) for y in (11.0, 13.2, 15.4)] for l in (E, W)}
for l in (E, W):
    for q in rounds[id(l)]: window(l, q, CREAM, frame=0x3b4046, across=1, rows=2.0, out=False, inwall=CREAM, din=0.3)
    part_(l, -0.7, -13.5, rounds[id(l)], FOY, col=CREAM, dado=OAKY)
tiles(i, 'lit boards', box(-14.2, -8.0, 13.3, -0.7), FOY, 1.6, 0xd8b288, -1); tiles(i, 'lit render', box(-14.2, -13.5, 13.3, -8.0), FOY, 1.6, CREAM, -1)
G_ = box(-14.2, -13.5, 13.3, -8.0); tiles(i, 'lit render', G_, 9.3, 1.4, CREAM, -1); tiles(i, 'lit boards', G_, 9.75, 1.6, 0xa77d58, 1); gl = Line((-14.2, -8.0), (13.3, -8.0), (0, 1))      # (the gallery)
gl.block(i, 'lit render', 0, gl.L, 0.0, 0.12, 9.2, 9.95, CREAM, 'i'); gl.block(i, 'lit wood', 0, gl.L, 0.0, 0.1, 10.72, 10.82, 0xc79a6b, '')
for s in np.arange(0.2, gl.L, 0.42): gl.block(i, 'lit render', s, s + 0.035, 0.03, 0.065, 9.95, 10.72, BRASS, 'tb')
strip(i, (-13.4, -8.4), (12.5, -8.4), 9.29, 0.14, 0.45); strip(i, (-13.4, -12.9), (12.5, -12.9), 9.29, 0.14, 0.4)
for u in (-11.6, -5.4, 4.5, 10.7): column(i, u, -8.35, 0.27, 0xe7dfd2, y0=Y, y1=9.3); column(i, u, -8.35, 0.2, 0xe7dfd2, y0=9.75, y1=FOY)
for n, (u, v, y, r) in enumerate(((-8.6, -4.3, 13.6, 1.5), (-4.4, -4.6, 12.2, 1.1), (-0.4, -4.2, 14.2, 1.8), (3.6, -4.6, 12.4, 1.1), (7.8, -4.3, 13.8, 1.5))):
    ring(i, u, v, y, r, up=FOY); H.lamps.append((u, v, y - 0.4, 2.1))
B1 = Line((-14.2, -13.5), (13.3, -13.5), (0, 1)); DOORS = [Op(B1.at(C + s * 7.2, -13.5), 3.3, Y, Y + 3.3, 'flat') for s in (-1, 1)]
edges = [(s, bow(-14.2 + s, 0)) for s in np.linspace(0, B1.L, 13)]
arches(B1, 0.5, DOORS, Y, FOY, edges, CREAM, trim=0x8c5f43, band=0.2, bcol=NIGHT)
letters(i, B1, B1.at(C, 0), Y + 1.75, 'SUUR SAAL', 0.5, 0xffe9c4, 0.06, 'lamp'); letters(i, B1, B1.at(C, 0), 11.9, 'ENDLA', 1.3, BRASS, 0.06, 'lit wood', 0.12)
PICS = [lambda a, b: mixed(0xd98c78, 0xf2d7a6, abs(math.sin(a * 5 + b * 3))), lambda a, b: mixed(0x5f7fa0, 0xe9e2d2, 1.0 if math.hypot(a - 0.5, b - 0.6) < 0.28 else 0.25 * b), lambda a, b: mixed(0x8f6aa0, 0xf0b9a8, 1.0 if abs(a - 0.5) < 0.32 * (1 - b) else 0.1), lambda a, b: mixed(0x3f6d68, 0xf3e3b8, 0.5 + 0.5 * math.sin(14 * a + 9 * b))]
for l, e in ((E, 1), (W, -1)):                                         # (plays' posters, a cloakroom to one side and a buffet to the other)
    q = Line(l.p(0, -0.5), l.p(l.L, -0.5), (-l.n[0], -l.n[1]))
    for n, v in enumerate((-2.6, -4.8, -7.0)): panel(i, q, q.at(q.p(0)[0], v), Y + 0.75, 1.15, 1.6, 0xd98c78, 0x3b4046, 0.02, 'flat', PICS[(n + (e > 0) * 2) % 4])
cl = Line((-11.0, -13.2), (-11.0, -9.2), (1, 0)); counter(i, cl, 0.0, 3.9, 0xc79a6b, 0xf0e7da, solid=True)
for v in np.arange(-13.1, -9.4, 0.62): i.bar('lit render', (-13.9, v, Y + 1.75), (-12.2, v, Y + 1.75), 0.03, 0.03, STEEL, 'az'); [i.box('lit render', x, x + 0.1, v - 0.2, v + 0.2, Y + 0.75, Y + 1.68, rnd.choice((0x6d5f72, 0x4f6470, 0x9a6d5c, 0x77806a, 0xb59a7c, 0x55505a)), '') for x in np.arange(-13.8, -12.3, 0.21)]
bf = Line((10.4, -13.2), (10.4, -9.2), (-1, 0)); counter(i, bf, 0.0, 3.9, NIGHT, 0xf0e7da, solid=True)
for u, v in ((-10.6, -2.6), (-7.4, -2.4), (7.0, -2.5), (10.4, -2.6)): cafe(i, u, v, WINE, 3)
for u in (-13.4, 12.6): plant(i, u, -1.5, 2.0)
sofa(i, C, -12.6, (1, 0), 4.6, WINE)

# ---------------------------------------------------------------- the hall: seats that rise from the stage, an aisle to each side of the middle block
TIER = lambda u, v: Y + 0.12 + 2.3 * (-33.0 - v) / -16.2 if v > -33.0 else Y + 0.12
BLOCKS = [(C - 5.3, C + 5.3), (-14.2, AL[0] - 0.1), (AR[1] + 0.1, 13.3)]
for a, b in BLOCKS:
    tiles(i, 'lit boards', box(a, -33.0, b, -16.8), TIER, 1.8, 0x7e6354, 1); rows(i, a + 0.25, b - 0.25, -32.9, -17.3, (0, -1), step=1.04, kind='seat', cloth=WINE, col=0x9b7a5a, plane=TIER, solid=False)
    post((a + b) / 2, -24.9, (b - a) / 2, 8.1, Y + 3.4)
    for u, n in ((a, -1), (b, 1)):
        for v0, v1 in zip(np.linspace(-33, -16.8, 8), np.linspace(-33, -16.8, 8)[1:]): i.face('lit boards', [(u, v0, Y), (u, v1, Y), (u, v1, TIER(u, v1) + 0.06), (u, v0, TIER(u, v0) + 0.06)], 0xb08660, (n, 0, 0))
        i.bar('lit wood', (u, -33, TIER(u, -33) + 0.08), (u, -16.8, TIER(u, -16.8) + 0.08), 0.1, 0.08, 0xc79a6b, 'az')
    i.box('lit boards', a, b, -16.85, -16.75, Y, TIER(0, -16.8) + 0.95, 0xb08660, 'b')
    for v in np.arange(-31, -17, 3.0): [i.box('lamp', u - 0.03 * n, u + 0.03 * n, v - 0.12, v + 0.12, Y + 0.16, Y + 0.24, 0xffd9a0, '') for u, n in ((a, -1), (b, 1)) if abs(u - C) < 10]; [H.lamps.append((u + 0.5 * n, v, Y + 0.6, 0.25)) for u, n in ((a, -1), (b, 1)) if abs(u - C) < 10]
BAL = box(-14.2, -20.5, 13.3, -14.0); tiles(i, 'lit render', BAL, 10.6, 1.5, 0xd9cfc0, -1); spots(i, BAL, 3.2, 1.5, y=10.6); bl = Line((-14.2, -20.5), (13.3, -20.5), (0, -1))      # (the balcony over the last rows)
bl.block(i, 'lit boards', 0, bl.L, 0.0, 0.16, 10.5, 12.1, 0xc79a6b, 'i'); bl.block(i, 'lamp', 0.3, bl.L - 0.3, 0.16, 0.2, 10.72, 10.78, 0xffe2b0, 'i'); tiles(i, 'lit boards', BAL, 11.1, 2.0, 0x7e6354, 1)
rows(i, -13.6, 12.7, -20.0, -15.0, (0, -1), step=1.1, kind='seat', cloth=WINE, col=0x9b7a5a, plane=lambda u, v: 11.1 + (v + 20.5) * 0.35, solid=False)
for l in (E, W): part_(l, -14.0, -40.5, [], 17.7, col=NIGHT)
for l in (E, W):
    q = Line(l.p(0, -0.5), l.p(l.L, -0.5), (-l.n[0], -l.n[1]))
    for v in np.arange(-21.5, -40, -1.5): s = q.at(q.p(0)[0], v); q.block(i, 'lit boards', s - 0.42, s + 0.42, 0.0, 0.22 + 0.14 * (round(v * 2) % 3), Y + 2.4, 15.6, 0xb98a60, 'i')
    for v in (-24.5, -30.5, -36.5): s = q.at(q.p(0)[0], v - 0.75); q.block(i, 'lamp', s - 0.05, s + 0.05, 0.02, 0.1, Y + 2.6, Y + 4.4, 0xffdca6, 'i'); H.lamps.append((*q.p(s, 0.5), Y + 3.6, 1.8))
vault(HA, bow, 2.2, 0x4a4658)
for v in (-22.5, -26.5, -30.5, -34.5, -38.3):                          # (wooden sails under the ceiling, lamps between them)
    tiles(i, 'lit boards', box(-12.4, v - 1.45, 11.5, v + 1.45), lambda u, w, v=v: bow(u, 0) - 1.35 + 0.28 * (w - v), 1.6, 0xc99a6c, -1)
    for u in np.linspace(-11, 10.1, 8): H.lamps.append((u, v + 2.0, bow(u, 0) - 2.0, 4.2)); i.lathe('lamp', u, v + 2.0, [(0.0, bow(u, 0) - 1.5), (0.17, bow(u, 0) - 1.44), (0.17, bow(u, 0) - 1.2)], 0xffe8c4, 8, cap=False)

# ---------------------------------------------------------------- the stage: its front and ramps, the arch with its curtain, a seaside evening for scenery
PR = Line((-14.2, -40.5), (13.3, -40.5), (0, 1)); hole = Op(PR.at(C, 0), 2 * 8.95, Y, 13.6, 'flat')
arches(PR, 0.6, [hole], Y, edges, 24.0, 0x6d678c, trim=BRASS, band=0.35, bcol=BLACK_)
sf = Line((C - 5.45, -36.4), (C + 5.45, -36.4), (0, 1)); sf.block(i, 'lit boards', 0, sf.L, -0.1, 0.0, Y, S, 0xb08660, 'itb'); sf.block(i, 'lit wood', 0, sf.L, -0.06, 0.05, S - 0.09, S + 0.02, BRASS, 'i'); wall((C - 5.45, -36.4), (C + 5.45, -36.4), (0, 1), S)
for (a, b), n in ((AL, -1), (AR, 1)):
    for u, w in ((a, -1), (b, 1)):
        i.face('lit boards', [(u, -31.8, Y), (u, -38.4, Y), (u, -38.4, S)], 0xb08660, (w, 0, 0))
        if w == n: i.face('lit boards', [(u, -38.4, Y), (u, -40.5, Y), (u, -40.5, S), (u, -38.4, S)], 0xb08660, (w, 0, 0)); wall((u, -33.5), (u, -40.5), (w, 0), S)
        else: wall((u, -33.5), (u, -36.4), (w, 0), S)
        i.bar('lit wood', (u, -31.8, Y + 0.02), (u, -38.4, S + 0.02), 0.09, 0.06, BRASS, 'az')
for s in np.arange(0.6, sf.L, 1.1): sf.block(i, 'lamp', s - 0.12, s + 0.12, -0.35, -0.2, S, S + 0.1, 0xffe2b0, 'b')
for u, sg in ((-13.0, 1), (12.1, -1)):                                 # (loudspeakers in the two corners)
    i.box('lit render', u - 0.45, u + 0.45, -39.8, -39.0, Y, Y + 3.2, BLACK_, 'b'); post(u, -39.4, 0.45, 0.4, Y + 3.2)
bk = Line((-10.0, -41.3), (9.4, -41.3), (0, 1)); [drape(i, bk, bk.at(a, 0), bk.at(b, 0), S, 13.6, WINE, 0.0, 0.42, 0.22) for a, b in ((-9.75, -8.6), (7.4, 8.6))]; drape(i, bk, bk.at(-9.4, 0), bk.at(8.6, 0), 11.6, 13.7, WINE, 0.1, 0.5, 0.22)
bk.block(i, 'lit wood', bk.at(-9.4, 0), bk.at(8.5, 0), 0.05, 0.4, 11.5, 11.62, BRASS, '')
room = [Line((-9.7, -57.9), (-9.7, -41.1), (1, 0)), Line((8.55, -57.9), (8.55, -41.1), (-1, 0)), Line((-9.7, -57.9), (8.55, -57.9), (0, 1))]
side_ = Op(room[0].at(0, -46.0), 5.0, S, S + 4.6, 'flat'); inner(room[1], [], S, 24.0, BLACK_, size=3.0); inner(room[2], [], S, 24.0, BLACK_, size=3.0)
arches(room[0], 0.6, [side_], S, 24.0, 14.0, BLACK_, trim=0x6d6a70, band=0.12, bcol=0xb9b4ac); wall((8.55, -57.9), (8.55, -41.1), (-1, 0), 20.0); wall((-9.7, -57.9), (8.55, -57.9), (0, 1), 20.0)
def dusk(a, b):
    if b < 0.3: return mixed(0x3f5f86, 0xf0a987, max(0.0, 1 - abs(a - 0.62) * 9) * (0.55 + 0.45 * math.sin(b * 190)))
    if math.hypot((a - 0.62) * 1.75, b - 0.38) < 0.095: return 0xffe3b0
    return mixed(mixed(0xf3a98c, 0xd88fae, min(1.0, (b - 0.3) * 2.4)), 0x6b6aa8, max(0.0, (b - 0.62) * 2.4))
pg = Line((-9.0, -57.3), (7.6, -57.3), (0, 1)); panel(i, pg, pg.L / 2, S + 0.05, 16.4, 9.4, 0xf3a98c, BLACK_, 0.0, 'flat', dusk)
for n, (v, col) in enumerate(((-56.6, 0x5b7da6), (-56.1, 0x456694), (-55.6, 0x34547f))):      # (three rows of waves)
    q = Line((-9.2, v), (7.8, v), (0, 1)); cutout(i, q, [(0, 0), (17, 0)] + [(17 - 0.5 * j, 0.75 - 0.16 * n + 0.2 * math.sin(j * 1.05 + n * 2)) for j in range(35)], col, t=0.06)
bt = Line((-7.2, -55.0), (-1.4, -55.0), (0, 1)); cutout(i, bt, [(0.4, 0.25), (4.9, 0.25), (5.6, 1.15), (0, 1.0)], 0xb4574c); cutout(i, bt, [(2.7, 1.0), (2.8, 1.0), (2.8, 5.6), (2.7, 5.6)], WOOD); cutout(i, bt, [(2.95, 1.4), (5.1, 1.6), (2.95, 5.4)], 0xf2e6cf); cutout(i, bt, [(2.55, 1.5), (0.7, 1.6), (2.55, 4.9)], 0xead0a8)
lt = Line((4.4, -54.6), (7.0, -54.6), (0, 1)); cutout(i, lt, [(0.4, 0), (2.2, 0), (1.85, 5.6), (0.75, 5.6)], 0xf1ebdf); [cutout(i, lt, [(0.4 + 0.063 * y, y), (2.2 - 0.063 * y, y), (2.2 - 0.063 * (y + 0.9), y + 0.9), (0.4 + 0.063 * (y + 0.9), y + 0.9)], 0xb4574c, t=0.12) for y in (0.8, 2.6, 4.4)]; cutout(i, lt, [(0.5, 5.6), (2.1, 5.6), (2.1, 5.75), (0.5, 5.75)], BLACK_); cutout(i, lt, [(0.95, 5.75), (1.65, 5.75), (1.65, 6.6), (0.95, 6.6)], 0xffe2a0, part='lamp'); cutout(i, lt, [(0.8, 6.6), (1.8, 6.6), (1.3, 7.2)], 0xb4574c); H.lamps.append((5.7, -53.6, S + 6.2, 4.0))
post(C, -56.2, 9.0, 1.5, S + 5.0)
for v in (-43.0, -50.0, -53.4):                                        # (black legs of cloth to the west, two to the east past the way to the side stage)
    drape(i, Line((6.2, v), (8.5, v), (0, 1)), 0, 2.3, S, 17.0, BLACK_, 0, 0.4, 0.14); drape(i, Line((6.2, v), (8.5, v), (0, -1)), 0, 2.3, S, 17.0, BLACK_, 0, 0.4, 0.14); post(7.45, v, 1.1, 0.2, S + 5)
for v in (-50.0, -53.4): drape(i, Line((-9.7, v), (-7.6, v), (0, 1)), 0, 2.1, S, 17.0, BLACK_, 0, 0.4, 0.14); drape(i, Line((-9.7, v), (-7.6, v), (0, -1)), 0, 2.1, S, 17.0, BLACK_, 0, 0.4, 0.14); post(-8.7, v, 1.0, 0.2, S + 5)
for v in (-43.6, -47.6, -51.6):                                        # (three bars of lamps over it)
    i.bar('lit render', (-9.0, v, 15.4), (7.5, v, 15.4), 0.07, 0.07, STEEL, 'az')
    for n, u in enumerate(np.linspace(-8, 6.6, 7)): c = (0xffd9a8, 0xffb7a0, 0xc9b6ff)[n % 3]; i.lathe('lit render', u, v, [(0.16, 14.75), (0.13, 15.2), (0.0, 15.3)], BLACK_, 8, cap=False); i.lathe('lamp', u, v, [(0.0, 14.74), (0.15, 14.76)], c, 8, cap=False); H.lamps.append((u, v, 13.6, 4.2))

# ---------------------------------------------------------------- the side stage: flats and boxes, the ramp down to the scenery's door
for l, ops in ((L_, [dock]), (front(-23.1, -49, H.F), []), (front(-19, -41.5, H.F), [])):
    a, b = (l.at(-22.6, l.p(0)[1]), l.at(-10.3, l.p(0)[1])) if abs(l.n[1]) > 0.5 else (l.at(l.p(0)[0], -42.0), l.at(l.p(0)[0], -55.7)); lining(l, ops, Y, 14.0, 0xb9b4ac, s0=max(0.0, min(a, b)), s1=min(l.L, max(a, b)), dado=(2.4, 0x8d9296))
inner(Line((-14.8, -55.7), (-10.3, -55.7), (0, 1)), [], S, 14.0, 0xb9b4ac); inner(Line((-14.7, -42.0), (-10.3, -42.0), (0, -1)), [], S, 14.0, 0xb9b4ac)
wall((-17.1, -55.7), (-10.3, -55.7), (0, 1), 9.0); wall((-14.7, -42.0), (-10.3, -42.0), (0, -1), 9.0)
for u, w in ((-21.3, -1), (-17.1, 1)):                                 # (the ramp's two sides: a kerb of steel along the boards' edge)
    i.face('lit render', [(u, -48.6, S), (u, -55.7, S), (u, -55.7, Y)], 0x9b978f, (-w, 0, 0)); i.box('lit render', u - 0.07, u + 0.07, -55.7, -48.6, S, S + 0.22, 0xe0b04a, 'b'); post(u + 0.05 * w, -52.4, 0.07, 3.2, S + 0.9); [i.box('lit render', u - 0.03, u + 0.03, v - 0.03, v + 0.03, S, S + 0.95, STEEL, 'b') for v in (-49, -51.2, -53.4, -55.4)]; i.bar('lit render', (u, -48.9, S + 0.95), (u, -55.5, S + 0.95), 0.05, 0.05, STEEL, 'az')
for n, (v, col, h) in enumerate(((-50.2, 0xd8a48f, 4.6), (-50.9, 0x7f9fa6, 5.4), (-51.6, 0xe6d3a8, 4.2), (-52.3, 0x9a86ab, 5.0))): q = Line((-16.2, v), (-11.6, v), (0, 1)); cutout(i, q, [(0.1 * n, 0), (4.6 - 0.2 * n, 0), (4.6 - 0.2 * n, h * 0.8), (2.4, h), (0.1 * n, h * 0.75)], col, t=0.07); q.block(i, 'lit wood', 0.2, 0.3, -0.1, 0.0, S, S + h * 0.7, WOOD, 'b')
post(-13.9, -51.3, 2.5, 1.5, S + 4.0)
for u, v, a, h, col in ((-12.6, -54.4, 0.7, 1.1, WOOD), (-14.2, -54.6, 0.6, 0.8, 0x6d7f8f), (-21.9, -43.2, 0.5, 1.5, WOOD), (-21.8, -44.6, 0.55, 0.9, 0x8f6a5c)): i.box('lit boards', u - a, u + a, v - 0.5, v + 0.5, S, S + h, col, 'b'); i.box('lit render', u - a - 0.02, u + a + 0.02, v - 0.52, v + 0.52, S + h - 0.12, S + h - 0.05, BRASS, ''); post(u, v, a, 0.5, S + h + 0.3)
for v in (-44.5, -48.5, -52.5): strip(i, (-21.8, v), (-11.2, v), 13.9, 0.18, 2.2)
solid(9.0)
finish(power=1.3)
