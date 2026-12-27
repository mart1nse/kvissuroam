"""Endla Theatre in Pärnu, its foyer, hall and stage one drives through. Run: <venv python> tools/prn/blender/teater.py

Its outside stays tools/prn/blender/endla.py's (endlafine.js opens its walls at the two doors). The way in is the middle one of the glass doors under the canopy
(3 m wide for a car, 2.3 in life); the other is the scenery's door at the back, in the corner where the slanted air photos of two years have a lorry standing. No plan was
found. What is known is the shape from the roofs: the front block with its glass bands, the hall behind it under the arched roof, the stage under the tower, a side stage
to each side. After photographs of its rooms: the column hall with its pale parquet and small inlaid squares, round white columns, lamps of glass cups, black walls that bow
out with paintings on them, tables under red cloths before the tall glass; the great hall with red seats between walls of dark slats, the black stage house, the turntable,
a set as one stood there. In life the column hall lies a storey up over a low entrance; here one drives into it from the door, under its gallery. The gallery, the cloakroom,
the balcony's depth and all ways for a car are made up."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

CREAM, SLATE, RED_, PARQ, BLACK_, GREYW = 0xf2efe8, 0x65635f, 0x9c1c26, 0xbf9762, 0x35333b, 0x6f6e6b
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
for q in UPS: hall(q, 'lit boards', 0x6a615a, None, 1.6, plane=up)
hall(DOWN, 'lit slabs', 0xa9a49c, None, 1.8, plane=down)
hall(APR, 'lit boards', 0x57504b, None, 1.6, plane=level_(S)); hall(MOUTH, 'lit boards', 0x57504b, None, 1.6, plane=level_(S)); hall(SCN, 'lit boards', 0x57504b, None, 1.6, plane=level_(S), cy=24.0)
hall(GAPS.difference(SCN.union(SIDE)), 'lit boards', 0x57504b, None, 1.6, plane=level_(S), cy=11.5); hall(SIDE.difference(DOWN), 'lit boards', 0x8d8379, None, 1.6, plane=level_(S), cy=14.0); tiles(i, 'lit render', SIDE, 14.0, 2.2, 0xb9b4ac, -1); tiles(i, 'lit render', SCN, 24.0, 3.0, BLACK_, -1)
hall(FO, 'lit strips', lambda a, b: dim(PARQ, 0.96 + 0.08 * rnd.random()), None, 1.5, cy=FOY); hall(HA.difference(unary_union([*UPS, APR])), 'lit render', 0x5d5450, None, 1.8, cy=17.0)
for u in np.arange(-12.4, 13, 2.75):                                   # (the parquet's inlaid squares)
    for v in (-2.6, -5.8, -9.0, -12.0): [tiles(i, 'lit wood', box(u - d, v - d, u + d, v + d), Y + h, 2.0, c, 1) for d, h, c in ((0.3, 0.008, 0x7d5638), (0.22, 0.014, 0xd2ab78), (0.12, 0.02, 0x7d5638))]
for a in (AL, AR): hall(box(a[0] + 0.1, -14.0, a[1] - 0.1, -13.5), 'lit strips', PARQ, None, 1.5)
bow = lambda u, v: 17.2 + 2.7 * math.cos(math.pi * (u - C) / 30.0)
under(over, 'the foyer', FO, FOY); under(over, 'the hall', HA, bow, 0.9); under(over, 'the stage', SCN, 24.0); under(over, 'the side stage', SIDE, 14.0)

# ---------------------------------------------------------------- the foyer: two storeys high behind the glass, a gallery along its back
glassy = [Op(F.at(-0.35, -0.2), 17.0, y0, y1, 'flat') for y0, y1 in ((10.0, 14.2), (15.05, 17.1))]; small = [Op(F.at(u, -0.2), 2.3, 5.85, 8.1, 'flat') for u in (-7.19, -3.77, 3.07, 6.49)]
for q in glassy: window(F, q, CREAM, frame=0x3b4046, across=11, rows=1.4, out=False, inwall=CREAM, din=0.3, power=0.4)
for q in small: window(F, q, CREAM, frame=0x3b4046, across=2, rows=1.6, out=False, inwall=CREAM, din=0.3)
lining(F, [main, *glassy, *small], Y, FOY, CREAM)
part_ = lambda l, a, b, ops, top, **o: lining(l, ops, Y, top, s0=min(l.at(l.p(0)[0], a), l.at(l.p(0)[0], b)), s1=max(l.at(l.p(0)[0], a), l.at(l.p(0)[0], b)), **o)
rounds = {id(l): [Op(l.at(l.p(0)[0], v), 0.95, y, y + 0.95, 'round') for v in (-2.2, -4.5, -6.8) for y in (11.0, 13.2, 15.4)] for l in (E, W)}
for l in (E, W):
    for q in rounds[id(l)]: window(l, q, CREAM, frame=0x3b4046, across=1, rows=2.0, out=False, inwall=CREAM, din=0.3)
    part_(l, -0.7, -13.5, rounds[id(l)], FOY, col=CREAM)
tiles(i, 'lit render', FO, FOY, 1.6, CREAM, -1)
G_ = box(-14.2, -13.5, 13.3, -8.0); tiles(i, 'lit render', G_, 9.3, 1.4, CREAM, -1); tiles(i, 'lit wood', G_, 9.75, 1.6, PARQ, 1); gl = Line((-14.2, -8.0), (13.3, -8.0), (0, 1))      # (the gallery)
gl.block(i, 'lit render', 0, gl.L, 0.0, 0.12, 9.2, 9.95, CREAM, 'i'); gl.block(i, 'lit wood', 0, gl.L, 0.0, 0.1, 10.72, 10.82, 0x8a5a3c, '')
for s in np.arange(0.2, gl.L, 0.42): gl.block(i, 'lit render', s, s + 0.035, 0.03, 0.065, 9.95, 10.72, STEEL, 'tb')
strip(i, (-13.4, -8.4), (12.5, -8.4), 9.29, 0.14, 0.45); strip(i, (-13.4, -12.9), (12.5, -12.9), 9.29, 0.14, 0.4)
for u in (-11.6, -5.4, 4.5, 10.7): i.lathe('lit render', u, -8.3, [(0.34, Y), (0.34, 9.3)], CREAM, 16, cap=False); i.lathe('lit render', u, -8.3, [(0.34, 9.75), (0.34, FOY)], CREAM, 16, cap=False); post(u, -8.3, 0.32, 0.32, FOY)
for u, v, y, r in ((-9.2, -4.4, 13.2, 0.95), (-4.7, -4.4, 11.9, 0.8), (-0.35, -4.2, 13.6, 1.1), (4.0, -4.4, 11.9, 0.8), (8.5, -4.4, 13.2, 0.95)): cups(i, u, v, y, FOY, r, 10, 0xd9d9d6, power=1.5, cup=0.15); cups(i, u, v, y + 0.42, FOY, r * 0.55, 6, 0xd9d9d6, power=0.0, cup=0.13)
B1 = Line((-14.2, -13.5), (13.3, -13.5), (0, 1)); DOORS = [Op(B1.at(C + s * 7.2, -13.5), 3.3, Y, Y + 3.3, 'flat') for s in (-1, 1)]
edges = [(s, bow(-14.2 + s, 0)) for s in np.linspace(0, B1.L, 13)]
party(B1, 0.5, DOORS, Y, ('lit render', CREAM, FOY), ('lit render', SLATE, edges), stop=9.0, jamb=0x3b3835)
for q in DOORS: [B1.block(i, 'lit render', x - 0.1, x + 0.1, 0.0, 0.06, Y, q.y1 + 0.2, 0x3b3835, 'b') for x in (q.s - q.w / 2 - 0.1, q.s + q.w / 2 + 0.1)]; B1.block(i, 'lit render', q.s - q.w / 2, q.s + q.w / 2, 0.0, 0.06, q.y1, q.y1 + 0.2, 0x3b3835); letters(i, B1, q.s, Y + 3.62, 'SUUR SAAL', 0.26, 0x3b3835, 0.02, 'lit render')
letters(i, B1, B1.at(C, 0), 11.9, 'ENDLA', 1.3, 0x3b3835, 0.06, 'lit render', 0.12)
ART = [lambda a, b: mixed(0xd9903f, 0x6b2f2a, abs(math.sin(a * 6 + 5 * math.sin(b * 4)))), lambda a, b: mixed(0x2f6d62, 0x9fc7a8, abs(math.sin(a * 3 + b * 7))), lambda a, b: mixed(0xe9d9a2, 0x3f7f9c, 1.0 if b < 0.42 + 0.06 * math.sin(a * 9) else 0.15), lambda a, b: mixed(0x86ad52, 0xf0c9a4, 1.0 if b > 0.45 else 0.0),
       lambda a, b: mixed(0x3f8fd0, 0xf2f0ea, 1.0 if math.hypot((a - 0.5) * 1.3, b - 0.5) < 0.3 else 0.0), lambda a, b: mixed(0xb8492f, 0x3a5a8c, abs(math.sin(a * 11) * math.cos(b * 8)))]
BW = [(C + 5.35 * t, -13.5 + 1.45 * (1 - t * t)) for t in np.linspace(-1, 1, 13)]          # (the black wall that bows out between the hall's two doors, paintings on it, white spots on a rail)
for n, (a, b) in enumerate(zip(BW, BW[1:])):
    q = Line(a, b, ((a[0] + b[0]) / 2 - C, (a[1] + b[1]) / 2 + 30)); q.block(i, 'lit render', 0, q.L, -0.08, 0.0, Y + 0.12, 9.25, BLACK_, 'a'); q.block(i, 'lit wood', 0, q.L, -0.06, 0.015, Y, Y + 0.12, PARQ); post(*q.p(q.L / 2, -0.1), q.L / 2, 0.12, 9.2, q.d)
    if n % 2 == 0 or n in (5, 7): panel(i, q, q.L / 2, Y + 1.15 + 0.1 * (n % 3), 0.68, 0.72 + 0.12 * (n % 2), 0, 0xc9b48c, 0.0, 'flat', ART[n % 6])
for a, b in ((-13.9, -9.6), (8.7, 13.0)): B1.sheet(i, 'lit render', B1.at(a, 0), B1.at(b, 0), Y, 9.3, BLACK_, 0.012)
for l, e in ((E, 1), (W, -1)):                                         # (paintings on the black ends too; a cloakroom to one side, a buffet to the other)
    q = Line(l.p(0, -0.5), l.p(l.L, -0.5), (-l.n[0], -l.n[1])); a, b = sorted(q.at(q.p(0)[0], v) for v in (-8.2, -1.2)); q.block(i, 'lit render', a, b, 0.0, 0.05, Y, 9.2, BLACK_)
    for n, v in enumerate((-2.2, -3.7, -5.3, -7.0)): panel(i, q, q.at(q.p(0)[0], v), Y + 1.0, 1.1, 0.8 + 0.15 * (n % 2), 0, 0xc9b48c, 0.05, 'flat', ART[(n + (e > 0) * 3) % 6])
    [can(i, q.p(0, 1.4)[0], v, 9.05, 1.2, WHITE, up=FOY) for v in (-2.4, -4.6, -6.8)]
track(i, (C - 5.0, -10.4), (C + 5.0, -10.4), 9.2, 7, 1.3, WHITE)
cl = Line((-11.0, -13.2), (-11.0, -9.2), (1, 0)); counter(i, cl, 0.0, 3.9, 0xe9e4da, 0x8a5a3c, solid=True)
for v in np.arange(-13.1, -9.4, 0.62): i.bar('lit render', (-13.9, v, Y + 1.75), (-12.2, v, Y + 1.75), 0.03, 0.03, STEEL, 'az'); [i.box('lit render', x, x + 0.1, v - 0.2, v + 0.2, Y + 0.75, Y + 1.68, rnd.choice((0x6d5f72, 0x4f6470, 0x9a6d5c, 0x77806a, 0xb59a7c, 0x55505a)), '') for x in np.arange(-13.8, -12.3, 0.21)]
bf = Line((10.4, -13.2), (10.4, -9.2), (-1, 0)); counter(i, bf, 0.0, 3.9, BLACK_, 0xf0e7da, solid=True); bottles(i, Line((13.0, -13.0), (13.0, -9.4), (-1, 0)), 0.2, 3.4, Y + 1.1, 3)
for u in (-11.6, -8.2, 6.6, 9.8): covered(i, u, -2.0, 0xa82d40, 0.55, 0.76); [seat(i, u + 0.95 * math.cos(t), -2.0 + 0.95 * math.sin(t), (math.cos(t), math.sin(t)), INKY) for t in (0.2, 2.0, 3.3)]
for u, v in ((3.6, -11.6), (6.0, -9.9), (-2.9, -11.2), (1.6, -11.2)): covered(i, u, v, INKY, 0.4, 1.1, 0.14, False)
piano(i, 11.6, -5.6, (-1, 0)); plant(i, -13.4, -1.4, 2.0)

# ---------------------------------------------------------------- the hall: seats that rise from the stage, an aisle to each side of the middle block
TIER = lambda u, v: Y + 0.12 + 2.3 * (-33.0 - v) / -16.2 if v > -33.0 else Y + 0.12
BLOCKS = [(C - 5.3, C + 5.3), (-14.2, AL[0] - 0.1), (AR[1] + 0.1, 13.3)]
for a, b in BLOCKS:
    tiles(i, 'lit boards', box(a, -33.0, b, -16.8), TIER, 1.8, 0x5d5450, 1); rows(i, a + 0.25, b - 0.25, -32.9, -17.3, (0, -1), step=1.04, kind='seat', cloth=RED_, col=INKY, plane=TIER, solid=False)
    post((a + b) / 2, -24.9, (b - a) / 2, 8.1, Y + 3.4)
    for u, n in ((a, -1), (b, 1)):
        for v0, v1 in zip(np.linspace(-33, -16.8, 8), np.linspace(-33, -16.8, 8)[1:]): i.face('lit boards', [(u, v0, Y), (u, v1, Y), (u, v1, TIER(u, v1) + 0.06), (u, v0, TIER(u, v0) + 0.06)], 0x4a4745, (n, 0, 0))
        i.bar('lit render', (u, -33, TIER(u, -33) + 0.08), (u, -16.8, TIER(u, -16.8) + 0.08), 0.1, 0.08, STEEL, 'az')
    i.box('lit boards', a, b, -16.85, -16.75, Y, TIER(0, -16.8) + 0.95, 0x4a4745, 'b')
    for v in np.arange(-31, -17, 3.0): [i.box('lamp', u - 0.03 * n, u + 0.03 * n, v - 0.12, v + 0.12, Y + 0.16, Y + 0.24, 0xffd9a0, '') for u, n in ((a, -1), (b, 1)) if abs(u - C) < 10]; [H.lamps.append((u + 0.5 * n, v, Y + 0.6, 0.25)) for u, n in ((a, -1), (b, 1)) if abs(u - C) < 10]
BAL = box(-14.2, -20.5, 13.3, -14.0); tiles(i, 'lit render', BAL, 10.6, 1.5, GREYW, -1); spots(i, BAL, 3.2, 1.5, y=10.6); bl = Line((-14.2, -20.5), (13.3, -20.5), (0, -1))      # (the balcony over the last rows)
bl.block(i, 'lit boards', 0, bl.L, 0.0, 0.16, 10.5, 12.1, 0x4a4947, 'i'); bl.block(i, 'lamp', 0.3, bl.L - 0.3, 0.16, 0.2, 10.72, 10.78, 0xffe2b0, 'i'); tiles(i, 'lit boards', BAL, 11.1, 2.0, 0x5d5450, 1)
rows(i, -13.6, 12.7, -20.0, -15.0, (0, -1), step=1.1, kind='seat', cloth=RED_, col=INKY, plane=lambda u, v: 11.1 + (v + 20.5) * 0.35, solid=False)
for l in (E, W): part_(l, -14.0, -40.5, [], 17.7, col=SLATE)
for l in (E, W):
    q = Line(l.p(0, -0.5), l.p(l.L, -0.5), (-l.n[0], -l.n[1]))
    a, b = sorted(q.at(q.p(0)[0], v) for v in (-20.7, -40.3)); slats(i, q, a, b, Y + 0.1, 17.0, GREYW, 0.0, 0.62, 0.3, 0.1, 'lit render')     # (dark upright slats from floor to ceiling)
    for v in (-24.5, -30.5, -36.5): s = q.at(q.p(0)[0], v - 0.75); q.block(i, 'lamp', s - 0.05, s + 0.05, 0.1, 0.18, Y + 2.6, Y + 4.4, 0xffdca6, 'i'); H.lamps.append((*q.p(s, 0.5), Y + 3.6, 1.8))
vault(HA, bow, 2.2, 0x3d3c3b)
for v in (-23.0, -28.0, -33.0, -37.6): gantry(i, (-12.0, v), (11.1, v), 15.6, 8, bow(-12, 0), 6.5, 0x55575a)     # (bridges of lamps under the dark ceiling)

# ---------------------------------------------------------------- the stage: its front and ramps, the arch with its curtain, the turntable, a set of a workshop with a room before it
PR = Line((-14.2, -40.5), (13.3, -40.5), (0, 1)); hole = Op(PR.at(C, 0), 2 * 8.95, Y, 13.6, 'flat')
arches(PR, 0.6, [hole], Y, edges, 24.0, 0x45433f, trim=INKY, band=0.35, bcol=BLACK_)
sf = Line((C - 5.45, -36.4), (C + 5.45, -36.4), (0, 1)); sf.block(i, 'lit boards', 0, sf.L, -0.1, 0.0, Y, S, 0x3d3a38, 'itb'); sf.block(i, 'lit wood', 0, sf.L, -0.06, 0.05, S - 0.09, S + 0.02, STEEL, 'i'); wall((C - 5.45, -36.4), (C + 5.45, -36.4), (0, 1), S)
for (a, b), n in ((AL, -1), (AR, 1)):
    for u, w in ((a, -1), (b, 1)):
        i.face('lit boards', [(u, -31.8, Y), (u, -38.4, Y), (u, -38.4, S)], 0x3d3a38, (w, 0, 0))
        if w == n: i.face('lit boards', [(u, -38.4, Y), (u, -40.5, Y), (u, -40.5, S), (u, -38.4, S)], 0x3d3a38, (w, 0, 0)); wall((u, -33.5), (u, -40.5), (w, 0), S)
        else: wall((u, -33.5), (u, -36.4), (w, 0), S)
        i.bar('lit wood', (u, -31.8, Y + 0.02), (u, -38.4, S + 0.02), 0.09, 0.06, STEEL, 'az')
for s in np.arange(0.6, sf.L, 1.1): sf.block(i, 'lamp', s - 0.12, s + 0.12, -0.35, -0.2, S, S + 0.1, 0xffe2b0, 'b')
for u, sg in ((-13.0, 1), (12.1, -1)):                                 # (loudspeakers in the two corners)
    i.box('lit render', u - 0.45, u + 0.45, -39.8, -39.0, Y, Y + 3.2, BLACK_, 'b'); post(u, -39.4, 0.45, 0.4, Y + 3.2)
bk = Line((-10.0, -41.3), (9.4, -41.3), (0, 1)); [drape(i, bk, bk.at(a, 0), bk.at(b, 0), S, 13.6, BLACK_, 0.0, 0.42, 0.22) for a, b in ((-9.75, -8.6), (7.4, 8.6))]; drape(i, bk, bk.at(-9.4, 0), bk.at(8.6, 0), 11.6, 13.7, BLACK_, 0.1, 0.5, 0.22)
bk.block(i, 'lit wood', bk.at(-9.4, 0), bk.at(8.5, 0), 0.05, 0.4, 11.5, 11.62, INKY, '')
room = [Line((-9.7, -57.9), (-9.7, -41.1), (1, 0)), Line((8.55, -57.9), (8.55, -41.1), (-1, 0)), Line((-9.7, -57.9), (8.55, -57.9), (0, 1))]
side_ = Op(room[0].at(0, -46.0), 5.0, S, S + 4.6, 'flat'); inner(room[1], [], S, 24.0, BLACK_, size=3.0); inner(room[2], [], S, 24.0, BLACK_, size=3.0)
arches(room[0], 0.6, [side_], S, 24.0, 14.0, BLACK_, trim=0x6d6a70, band=0.12, bcol=0xb9b4ac); wall((8.55, -57.9), (8.55, -41.1), (-1, 0), 20.0); wall((-9.7, -57.9), (8.55, -57.9), (0, 1), 20.0)
TT = (C, -49.4); [tiles(i, 'lit render', Point(TT).buffer(q, 12).difference(Point(TT).buffer(q - 0.05, 12)), S + 0.008, 3.0, 0x8b8278, 1) for q in (7.0, 3.4)]
wk = Line((-6.9, -55.3), (6.0, -55.3), (0, 1)); GR = 0x8f8f88                 # (the workshop: grey piers, a floor on girders, a row of tall windows with bars, lamps behind them, a white sky)
wk.sheet(i, 'lamp', 0.3, wk.L - 0.3, S + 5.2, S + 9.6, 0xb9c0bd, -1.6, True); wk.block(i, 'lit render', 0, wk.L, -1.7, -1.6, S, S + 5.2, 0x6d6c67, 'i')
for n in range(5): x = wk.L * n / 4; wk.block(i, 'lit render', max(0, x - 0.22), min(wk.L, x + 0.22), -0.4, 0.0, S, S + 3.3, GR, 'b'); i.bar('lit render', wk.P(x, -0.2, S + 3.8), wk.P(x, -0.2, S + 9.2), 0.14, 0.14, GR, 'az')
wk.block(i, 'lit render', -0.3, wk.L + 0.3, -1.6, 0.2, S + 3.3, S + 3.8, 0x7d7c76); wk.block(i, 'lit render', 0, wk.L, -0.3, 0.0, S + 6.9, S + 7.2, GR); wk.block(i, 'lit render', 0, wk.L, -0.3, 0.0, S + 9.0, S + 9.3, GR)
for x in np.arange(0.4, wk.L, 0.62): i.bar('lit render', wk.P(x, -0.25, S + 3.8), wk.P(x, -0.25, S + 6.9), 0.035, 0.035, GR, 'az')
for y in (4.6, 5.4, 6.2, 7.8, 8.4): i.bar('lit render', wk.P(0, -0.25, S + y), wk.P(wk.L, -0.25, S + y), 0.035, 0.035, GR, 'az')
for a, b in ((1.4, 5.0), (7.9, 11.5)): wk.block(i, 'lit boards', a, b, -0.5, 0.1, S + 7.6, S + 8.3, 0x9b8a70); [can(i, *wk.p(x, -0.7), S + 5.6, 1.6, r=0.16, h=0.3, up=S + 7.6) for x in np.linspace(a + 0.5, b - 0.5, 3)]
for x, h in ((1.0, 1.5), (3.8, 1.1), (6.4, 1.7), (9.3, 1.2), (11.6, 1.6)): wk.block(i, 'lit boards', x - 0.5, x + 0.5, -1.2, -0.6, S, S + h, 0x7f7464, 'b')
i.box('lit render', -4.6, 4.6, -54.6, -51.8, S, S + 0.14, 0xd9d6cc, 'b'); f = S + 0.14
def table_(u, v, w, d, col=0x8a5436): i.box('lit wood', u - w, u + w, v - d, v + d, f + 0.7, f + 0.76, col); [i.box('lit wood', u + e * (w - 0.08) - 0.04, u + e * (w - 0.08) + 0.04, v + g * (d - 0.08) - 0.04, v + g * (d - 0.08) + 0.04, f, f + 0.7, col, 'tb') for e in (-1, 1) for g in (-1, 1)]
table_(0.2, -53.0, 0.75, 0.45); H.floor = f; [country(i, u, v, w) for u, v, w in ((-1.2, -53.1, (-1, 0)), (1.6, -53.0, (1, 0)), (0.2, -53.9, (0, -1)))]; H.floor = Y
ch = Line((2.6, -52.6), (4.5, -52.6), (0, 1)); ch.block(i, 'lit render', 0.0, 1.9, -0.35, 0.35, f + 0.28, f + 0.46, 0xbfcfae); i.bar('lit render', ch.P(1.55, 0, f + 0.5), ch.P(1.95, 0, f + 0.95), 0.7, 0.14, 0xbfcfae, 'z'); [i.lathe('lit wood', *ch.p(x, o), [(0.03, f), (0.05, f + 0.28)], 0x6a4a34, 5, cap=False) for x in (0.15, 1.75) for o in (-0.28, 0.28)]
for u in (-4.0, -2.4): i.box('lit render', u - 0.6, u + 0.6, -54.2, -53.6, f, f + 0.45 + 0.1 * (u > -3), 0x3a3a3c if u < -3 else 0xe9e0cf, 'b')
post(C, -55.2, 7.0, 3.5, S + 5.0)
for v in (-43.0, -50.0, -53.4):                                        # (black legs of cloth to the west, two to the east past the way to the side stage)
    drape(i, Line((6.2, v), (8.5, v), (0, 1)), 0, 2.3, S, 17.0, BLACK_, 0, 0.4, 0.14); drape(i, Line((6.2, v), (8.5, v), (0, -1)), 0, 2.3, S, 17.0, BLACK_, 0, 0.4, 0.14); post(7.45, v, 1.1, 0.2, S + 5)
for v in (-50.0, -53.4): drape(i, Line((-9.7, v), (-7.6, v), (0, 1)), 0, 2.1, S, 17.0, BLACK_, 0, 0.4, 0.14); drape(i, Line((-9.7, v), (-7.6, v), (0, -1)), 0, 2.1, S, 17.0, BLACK_, 0, 0.4, 0.14); post(-8.7, v, 1.0, 0.2, S + 5)
for v in (-43.6, -47.6, -51.6):                                        # (three bars of lamps over it)
    i.bar('lit render', (-9.0, v, 15.4), (7.5, v, 15.4), 0.07, 0.07, STEEL, 'az')
    for n, u in enumerate(np.linspace(-8, 6.6, 7)): c = (0xffe6c0, 0xfff3e0, 0xe2e8ff)[n % 3]; i.lathe('lit render', u, v, [(0.16, 14.75), (0.13, 15.2), (0.0, 15.3)], BLACK_, 8, cap=False); i.lathe('lamp', u, v, [(0.0, 14.74), (0.15, 14.76)], c, 8, cap=False); H.lamps.append((u, v, 13.6, 4.2))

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
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(power=1.3)
