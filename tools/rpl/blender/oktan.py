"""Rapla's Okta Centrum, the KEK's octagon of 1977 (architect Toomas Rein, interior Aulo Padar), open to drive through: in under its overhanging upper floor from the forecourt,
through the ring of the ground floor into the hall in its middle, out by the garden door. Run: <venv python> tools/rpl/blender/oktan.py

The whole house is drawn here in place of the map's. Its shape, its steps, its windows and both doors' places are off the Land Board's laser flight and slanted air photographs.
Its rooms are after two photographers' pictures of the empty house (failedarchitecture.com and hansvonlens.minevikumasin.ee, seen on 27 Dec 2026): dark blue tiles with pale joints on
the walls and round the columns by the entrance, blue doors under a copper lintel; the sports hall's orange brown boards on black ribs up to an eight cornered skylight, its red
parquet and grey blue walls; the winter garden's green eight cornered lamps over a plank floor, green leather seats and palms; a corridor under a green mesh; a mint green room with
table tennis and seats in wooden booths; light blue walls with dark blue handrails; the canteen's copper lamps. All those rooms are real. Where each of them lies in the ring is a
guess (the winter garden is on the upper floor in life), as no plan was found. The doors are widened for a car.
u: along the north front from its east end to the west; v: out of it to the north."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

PANEL, SOFFIT, TAR, FRAME = 0xf0eee8, 0xe2dfd6, 0x55565c, 0x35373c           # (outside)
CREAM, PARQUET, BOARDS, STEEL_, WHITE_ = 0xefe8da, 0x8a4322, 0xdc8240, 0x8d9296, 0xf6f2ea
BLUE, JOINT, DOOR, COPPER, GREEN, MINT, SKY_, SLATE_, RIB, PLANK = 0x102590, 0xa9aeb8, 0x182c80, 0x9a4f28, 0x0f5a34, 0x9ccfaf, 0x9dbbdc, 0x8f9bb0, 0x2a2829, 0x8a5a34
MU, MV, Y, RING = 11.3, -23.2, 60.12, 63.05                               # (its middle; the floor; the ring's ceiling)
def octa(n, s, e, w, d):
    """An octagon round the middle: how far it reaches north, south, east and west, and d to its slanting sides. Its corners from the north side's east end on."""
    r = d * math.sqrt(2); p = box(e, s, w, n).intersection(Polygon([(MU + r, MV), (MU, MV + r), (MU - r, MV), (MU, MV - r)])); q = list(orient(p, -1).exterior.coords)[:-1]
    i = min(range(len(q)), key=lambda j: (round(-q[j][1], 2), q[j][0])); return q[i:] + q[:i]
OUTER, GROUND = octa(0, -46.2, -14.2, 36.8, 24.9), octa(-2.2, -44.0, -12.0, 34.6, 22.7)
STEP = [(octa(-8.0, -38.6, -6.6, 29.3, 17.3), 68.3, 67.85), (octa(-8.03, -35.9, -4.0, 26.6, 14.8), 69.6, 69.15), (octa(-13.0, -33.4, -1.5, 24.1, 12.3), 70.9, 70.45),
        (octa(-15.4, -30.9, 1.0, 21.6, 9.8), 72.15, 71.7), (octa(-18.0, -28.4, 3.5, 19.0, 7.3), 73.45, 73.0)]          # (each step of the roof: its outline, its top, its ceiling)
R0, LAN = 67.2, box(6.3, -26.0, 16.4, -20.6); R1 = STEP[0][0]
begin('okta', (-2524.8, 2772.8), (-2548.05, 2770.3), GROUND, Y, RING, 62.75, R0, city='rpl'); H.banked = True; thick(0.4); i, k = kit('in'), kit('shell')
side = lambda u, v, of=None: front(u, v, of or H.F)
N, S = side(MU, -2.2), side(MU, -44.0)
fore = gate('the forecourt', N, N.at(MU, 0), 4.4, 2.6, 'flat', far=3.0, wall=BLUE, trim=DOOR, inwall=DOOR, band=0.14, deep=0.3, leaf=False)
gard = gate('the garden', S, S.at(MU, 0), 4.4, 2.6, 'flat', far=3.0, wall=BLUE, trim=DOOR, inwall=DOOR, band=0.14, deep=0.3, leaf=False)

# ---------------------------------------------------------------- the ring: eight rooms round the hall, each by the way it lies
def way_of(n): return ('n' if n[1] > 0.6 else 's' if n[1] < -0.6 else '') + ('e' if n[0] < -0.6 else 'w' if n[0] > 0.6 else '')
def joints(k, line, s0, s1, y0, y1, o, ops=(), part='lit render', w=0.24, h=0.31, col=JOINT, step=2.4):
    """The pale joints of a wall of glazed tiles: level and upright lines a finger before it, left out at its openings."""
    hole = unary_union([q.poly(0.02) for q in ops]) if ops else Polygon(); area_ = box(s0, y0, s1, y1).difference(hole); lines = [box(s0, y - 0.009, s1, y + 0.009) for y in np.arange(y0 + h, y1 - 0.05, h)] + [box(s - 0.009, y0, s + 0.009, y1) for s in np.arange(s0 + w, s1 - 0.05, w)]
    for q in lines:
        c = q.intersection(area_)
        for g in getattr(c, 'geoms', [c]):
            if g.is_empty: continue
            a, z0, b, z1 = g.bounds; n = max(1, round((b - a) / step)); [line.sheet(k, part, a + (b - a) * j / n, a + (b - a) * (j + 1) / n, z0, z1, col, o) for j in range(n)]
FLOOR_ = lambda a, b: (0xb9b5aa, 0xaeaaa0, 0xc0bcb1)[(a * 2 + b) % 3]
ROOMS = {'n': (('lit slabs', FLOOR_, 1.2), (0xe6e2d6, 'lit boards'), BLUE), 'nw': (('lit slabs', FLOOR_, 1.2), (0x3c5f38, 'lit render'), BLUE), 'ne': (('lit render', 0x9d9a92, 1.6), (WHITE_, 'lit render'), SKY_),
         'e': (('lit strips', lambda a, b: dim(0x84695a, 0.97 + 0.02 * ((a + b) % 3)), 1.6), (0x3a7350, 'lit slabs'), 0xd2d6d0), 'w': (('lit render', 0x37465f, 1.6), (WHITE_, 'lit render'), MINT),
         **{q: (('lit strips', PLANK, 1.6), (0xc9a676, 'lit boards'), c) for q, c in (('s', CREAM), ('se', 0x2b4b3a), ('sw', CREAM))}}
IN = octa(-2.6, -43.6, -11.6, 34.2, 22.3); part_of = {}
for a, b, c, d in zip(R1, R1[1:] + R1[:1], IN[1:] + IN[:1], IN):
    p = Polygon([a, b, c, d]); m = lerp(lerp(a, b, 0.5), lerp(c, d, 0.5), 0.5); q = ('n' if m[1] > -12 else 's' if m[1] < -34 else '') + ('e' if m[0] < 2 else 'w' if m[0] > 20 else ''); part_of[q] = p; (fp, fc, fs), (cc, cp), _ = ROOMS[q]
    hall(p, fp, fc, cc, fs, cpart=cp); p0, p1 = lerp(lerp(a, d, 0.5), lerp(b, c, 0.5), 0.1), lerp(lerp(a, d, 0.5), lerp(b, c, 0.5), 0.9)
    if q in ('ne', 'e', 'w'): strip(i, p0, p1, RING - 0.02, 0.2, power=0.95)
    elif q in ('n', 'nw'): spots(i, p, 1.9, 0.95, 0.12, RING)
strips_ = [Op(q.L * (j + 0.5) / n, 2.0, 61.85, 62.7, 'flat') for q in H.F for n in (round(q.L / 2.4),) for j in range(n)]; j = 0
for l in H.F:                                                            # (to the forecourt and the garden tall windows, elsewhere a strip over the bank)
    n = round(l.L / 2.4); col = ROOMS[way_of(l.n)][2]
    if l in (N, S): ops = [Op(l.at(MU, 0) + e * (3.9 + 2.5 * t), 2.2, Y + 0.35 if l is S else Y + 0.6, 62.7 if l is S else 62.55, 'flat') for e in (-1, 1) for t in range(3) if l.L / 2 > 3.9 + 2.5 * t + 1.2]
    else: ops = strips_[j:j + n]
    j += n
    for o in ops: window(l, o, BLUE, 0.12, DOOR if l in (N, S) else FRAME, across=1 if l is S else 2, rows=9, sill=False, inwall=col, din=0.25, power=0.8)
    ways_ = [fore] if l is N else [gard] if l is S else []
    face(l, ops + ways_, 59.4, 62.9, [(59.4, BLUE)]); joints(k, l, 0, l.L, 59.6, 62.88, 0.012, ops + ways_, 'concrete', 0.42, 0.42, 0x8d97b2, 9)
    lining(l, ops + ways_, Y, RING, col, dado=(0.14, dim(DOOR, 0.8)) if col == SKY_ else None)
    if col == BLUE: q = back(l, 0.4); joints(i, q, 0.4, q.L - 0.4, Y, RING, 0.012, [Op(l.L - o.s, o.w, o.y0, o.y1, 'flat') for o in ops + ways_])
    for o in ways_: q = back(l, 0.4); s = l.L - o.s; q.block(i, 'lit metal', s - o.w / 2 - 0.25, s + o.w / 2 + 0.25, 0.0, 0.14, o.y1 - 0.02, o.y1 + 0.24, COPPER, 'i'); [leafdoor(i, q, s + e * (o.w / 2 + 0.95), 1.3, Y, 2.4, DOOR, o=0.12, handle=0xd4d6d8, panels=1) for e in ((-1, 1) if l is N else ())]
    for e in (-1, 1) if ways_ and l is N else (): c = s + e * (o.w / 2 + 0.95); q.sheet(i, 'lamp', c - 0.46, c + 0.46, Y + 0.45, Y + 2.2, 0xaeb2d2, 0.15, True)

# ---------------------------------------------------------------- the hall: red parquet, grey blue walls with a row of small lit squares on top, boards on black ribs up to the skylight
hall(Polygon(R1), 'lit strips', PARQUET, None, 1.7); H.base = [(R1, Y, 66.8), (GROUND, Y, RING)]; EAVES = 66.75
wide = 5.0
for l in sides(R1):
    straight = abs(l.n[0]) > 0.98 or abs(l.n[1]) > 0.98; ops = [Op(l.at(MU, MV), wide, Y, 62.75, 'flat')] if straight else []; c = ROOMS[way_of(l.n)][2]
    arches(l, 0.4, ops, Y, RING, EAVES, c, trim=DOOR, band=0.16, bcol=SLATE_, stop=66.0)
    if c == BLUE: joints(i, l, 0.0, l.L, Y, RING, 0.012, [Op(o.s, o.w + 0.36, o.y0, o.y1 + 0.18, 'flat') for o in ops])
    w = Line(l.p(0, -0.4), l.p(l.L, -0.4), l.I[:2]); n = max(3, round((l.L - 2.0) / 2.0)); w.block(i, 'lit render', 0, w.L, 0.0, 0.05, 65.55, EAVES, 0x3a3f4c, 'i')
    for q in range(n): s = l.L / 2 + (q - (n - 1) / 2) * 2.0; w.sheet(i, 'lamp', s - 0.24, s + 0.24, 65.85, 66.3, 0xdfe6ea, 0.06, True)
    for y in (65.6, 66.6): w.block(i, 'lit render', 0.2, l.L - 0.2, 0.08, 0.2, y, y + 0.09, RIB, 'i')
u0, v0, u1, v1 = LAN.bounds; c = 1.9; SKY8 = [(u0 + c, v1), (u1 - c, v1), (u1, v1 - c), (u1, v0 + c), (u1 - c, v0), (u0 + c, v0), (u0, v0 + c), (u0, v1 - c)]; SKY_Y = 73.4
in_ = lambda q, d: list(orient(Polygon(q).buffer(-d, join_style=2), -1).exterior.coords)[:-1]
def first_(q): j = min(range(len(q)), key=lambda j: (round(-q[j][1], 1), q[j][0])); return q[j:] + q[:j]
rounds = [(first_(in_(R1, 0.4)), EAVES)] + [(first_(in_(STEP[j][0], 0.05)), STEP[j - 1][1] - 0.12) for j in range(1, 5)] + [(first_(SKY8), SKY_Y)]
for j, ((A, ya), (B, yb)) in enumerate(zip(rounds, rounds[1:])):          # (each round of boards, lower and further out than the next; a dark lath where two meet)
    for q in range(8):
        a, b, c, d = A[q], A[(q + 1) % 8], B[(q + 1) % 8], B[q]; mid = lerp(lerp(a, b, 0.5), lerp(c, d, 0.5), 0.5); out = (MU - mid[0], MV - mid[1], -9)
        i.face('lit boards', [(*a, ya), (*b, ya), (*c, yb), (*d, yb)], dim(BOARDS, 0.97 + 0.03 * (j % 2)), out)      # (whole: a small one at a fold has its light in its corners)
        i.bar('lit render', (*a, ya - 0.05), (*b, ya - 0.05), 0.1, 0.12, RIB, 'azt') if j else None
for q in range(8):                                                       # (the ribs: up from the floor in each corner, then under the boards to the skylight)
    path = [(*lerp(p[q], (MU, MV), 0.35 / math.dist(p[q], (MU, MV))), y - 0.42) for p, y in rounds]; a = path[0]; i.bar('lit render', (a[0], a[1], Y), a, 0.34, 0.5, RIB, 'az'); post(a[0], a[1], 0.25, 0.25, 66.0)
    for a, b in zip(path, path[1:]): i.bar('lit render', a, b, 0.3, 0.62, RIB, 'azt')
tiles(i, 'lamp', Polygon(SKY8), SKY_Y + 0.02, 1.8, lambda a, b: mixed(0xd6def0, 0xf2dde0, 0.5 + 0.5 * math.sin(a * 0.9 + b * 0.5)), -1, lit=True); hips = ((u0 + 3.0, MV), (u1 - 3.0, MV))
SK = Polygon(SKY8)
for u in np.arange(u0 + 0.72, u1, 0.72): q = SK.intersection(LineString([(u, v0 - 1), (u, v1 + 1)])); (_, a, _, b) = q.bounds; i.bar('lit render', (u, a, SKY_Y - 0.02), (u, b, SKY_Y - 0.02), 0.04, 0.05, 0xe9ebec, 'azt')
for v in np.arange(v0 + 0.9, v1, 0.9): q = SK.intersection(LineString([(u0 - 1, v), (u1 + 1, v)])); (a, _, b, _) = q.bounds; i.bar('lit render', (a, v, SKY_Y - 0.05), (b, v, SKY_Y - 0.05), 0.05, 0.06, 0xe9ebec, 'azt')
for p in SKY8: h = min(hips, key=lambda q: math.dist(p, q)); i.bar('lit render', (*p, SKY_Y - 0.09), (*h, SKY_Y - 0.09), 0.09, 0.1, 0xcfd2d6, 'azt')
i.bar('lit render', (*hips[0], SKY_Y - 0.09), (*hips[1], SKY_Y - 0.09), 0.09, 0.1, 0xcfd2d6, 'azt')
for a, b in zip(SKY8, SKY8[1:] + SKY8[:1]): i.bar('lit render', (*a, SKY_Y - 0.1), (*b, SKY_Y - 0.1), 0.2, 0.22, 0xe3e0da, 'az')
for u in (8, 11.3, 14.6): lamp(u, MV, 71.2, 22.0)
for a in range(8): lamp(MU + 7.5 * math.cos(math.pi * (a + 0.5) / 4), MV + 6.5 * math.sin(math.pi * (a + 0.5) / 4), 66.4, 7.0)      # (up at the boards)
for q in range(8):                                                       # (lamps in cages at the ribs)
    for j in (1, 3): p, y = rounds[j]; a = lerp(lerp(p[q], p[(q + 1) % 8], 0.5), (MU, MV), 0.05); i.box('lamp', a[0] - 0.18, a[0] + 0.18, a[1] - 0.18, a[1] + 0.18, y - 0.62, y - 0.5, 0xffe2b0, 't'); i.box('lit render', a[0] - 0.24, a[0] + 0.24, a[1] - 0.24, a[1] + 0.24, y - 0.5, y - 0.2, RIB, 't'); lamp(a[0], a[1], y - 1.9, 4.5)
for u in (-0.5, 11.3, 23.1): [lamp(u, v, 65.2, 7.0) for v in (-32.0, MV, -14.4)]                      # (their light where it is wanted: on the floor)

# the court's lines, a basket at each end, held out from the wall over the way; what an old school's gym has along its walls
def line_(shape, col, w=0.06, y=0.012):
    q = shape.buffer(w / 2, cap_style=2, join_style=2) if shape.geom_type == 'LineString' else shape.exterior.buffer(w / 2, join_style=2); tiles(i, 'lit render', q, Y + y, 2.4, col, 1)
YEL = 0xd8b03a; court = box(MU - 14, MV - 7.5, MU + 14, MV + 7.5); volley = box(MU - 9, MV - 4.5, MU + 9, MV + 4.5)
line_(court, WHITE_); line_(volley, YEL, 0.05, 0.02); line_(LineString([(MU, MV - 7.5), (MU, MV + 7.5)]), WHITE_, 0.06, 0.016); line_(Point(MU, MV).buffer(1.8, 12), WHITE_)
for e in (-1, 1):
    u = MU + e * 14; key = box(min(u, u - e * 5.8), MV - 2.45, max(u, u - e * 5.8), MV + 2.45); line_(key, WHITE_)
    line_(LineString([(u, MV - 6.6)] + [(u - e * (1.58 + 6.6 * math.sin(t)), MV - 6.6 * math.cos(t)) for t in np.linspace(0, math.pi, 17)] + [(u, MV + 6.6)]), WHITE_)
    b = MU + e * 12.8; bl = Line((b, MV - 0.9), (b, MV + 0.9), (-e, 0)); bl.block(i, 'lit render', 0, 1.8, -0.05, 0.0, Y + 2.9, Y + 3.95, 0xf2efe8); bl.block(i, 'lit render', 0.6, 1.2, 0.0, 0.012, Y + 3.05, Y + 3.5, 0x9c2f24, 'i'); bl.block(i, 'lit render', 0.65, 1.15, 0.012, 0.02, Y + 3.1, Y + 3.45, 0xf2efe8, 'i')
    hp = lambda t, r, y: (b - e * (0.38 + r * math.sin(t)), MV + r * math.cos(t), y)
    for q in range(10): t0, t1 = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10; i.bar('lit render', hp(t0, 0.23, Y + 3.05), hp(t1, 0.23, Y + 3.05), 0.025, 0.025, 0xd0673f); i.bar('lit render', hp(t0, 0.23, Y + 3.04), hp(t0, 0.14, Y + 2.6), 0.012, 0.012, 0xf4f0e8)
    for s in (-0.75, 0.75): i.bar('lit render', (b + e * 0.05, MV + s, Y + 3.8), (MU + e * 17.45, MV + s, Y + 4.05), 0.08, 0.08, STEEL_); i.bar('lit render', (b + e * 0.05, MV + s, Y + 3.0), (MU + e * 17.45, MV + s, Y + 4.0), 0.06, 0.06, STEEL_)
HL = {('n' if l.n[1] > 0.6 else 's' if l.n[1] < -0.6 else '') + ('e' if l.n[0] < -0.6 else 'w' if l.n[0] > 0.6 else ''): Line(l.p(0, -0.4), l.p(l.L, -0.4), l.I[:2]) for l in sides(R1)}
for q in ('ne', 'sw'):                                                     # wall bars, mats rolled out before them
    l = HL[q]
    for c in (l.L / 2 + 2.3 * t for t in range(-2, 3)):
        for y in np.arange(Y + 0.3, Y + 2.7, 0.24): l.block(i, 'lit wood', c - 0.95, c + 0.95, 0.14, 0.18, y, y + 0.05, 0x8a5233, 'i')
        for d in (-0.98, 0.0, 0.98): l.block(i, 'lit wood', c + d - 0.03, c + d + 0.03, 0.05, 0.2, Y, Y + 2.8, 0x6e3f29, 'i')
    for c in (l.L / 2 - 4.4, l.L / 2 + 4.4): l.block(i, 'lit render', c - 1.0, c + 1.0, 0.4, 1.7, Y, Y + 0.09, 0x3f5f94 if q == 'ne' else 0x8f4a3a, 'b')
    post(*l.p(l.L / 2, 0.1), l.L / 2 - 0.4, 0.1, Y + 2.8, l.d)
for q in ('nw', 'se'):                                                     # long low benches; wooden doors, blue as all of them
    l = HL[q]
    for c in (l.L / 2 - 3.7, l.L / 2 + 3.7): bench(i, *l.p(c, 0.55), l.d, 3.4, 0x9a6440)
    leafdoor(i, l, l.L / 2, 1.7, Y, 2.3, DOOR, leaves=2, panels=1)
l = HL['se']; u, v = l.p(3.2, 2.2); i.box('lit boards', u - 0.5, u + 0.5, v - 0.75, v + 0.75, Y, Y + 0.95, OAK2, 'b'); i.box('lit render', u - 0.42, u + 0.42, v - 0.8, v + 0.8, Y + 0.95, Y + 1.15, 0x9a5b44, 'b'); post(u, v, 0.55, 0.85, Y + 1.2)
l = HL['nw']; u, v = l.p(3.4, 2.2); [i.box('lit render', u - 1.0, u + 1.0, v - 0.6, v + 0.6, Y + 0.14 * t, Y + 0.14 * t + 0.13, (0x3f5f94, 0x5474a4)[t % 2], 'b') for t in range(5)]; post(u, v, 1.05, 0.65, Y + 0.8)
l = HL['n']; m = l.at(MU, 0)                                              # (the score on plates that are turned by hand)
l.block(i, 'lit wood', m - 1.6, m + 1.6, 0.02, 0.1, 63.25, 64.45, 0x5a3524, 'i')
for t, a in (('8', -1.15), ('7', -0.5), ('8', 0.5), ('5', 1.15)): l.block(i, 'lit render', m + a - 0.28, m + a + 0.28, 0.1, 0.13, 63.38, 64.32, 0xe2d5ab, 'i'); letters(i, l, m + a, 63.55, t, 0.62, INKY, 0.14, 'lit paint', 0.0)

# ---------------------------------------------------------------- the ring's rooms: the lobby with a desk and the house in white under glass; pictures of its shapes; the cafe by the garden
def octagon(u, v, y, r, h, col): i.lathe('lit render', u, v, [(r, y), (r, y + h), (0.0, y + h)], col, 8, cap=False)
RW = {way_of(l.n): l for l in sides(R1)}; FW = {way_of(l.n): back(l, 0.4) for l in H.F}       # (each room's wall to the hall, and its outer one)
# the entrance: a counter, the house in white under glass, blue bins with an eight cornered mouth and a brass lid
m = Line((3.6, -7.4), (7.4, -7.4), (0, 1)); counter(i, m, 0, m.L, 0x6b4a36, 0xd8d2c4, solid=True); letters(i, RW['n'], 2.6, 62.2, 'KEK 1977', 0.42, WHITE_, 0.05, 'lit paint', 0.04)
i.box('lit render', 17.3, 19.7, -6.5, -4.1, Y, Y + 0.8, WHITE_, 'b'); i.box('lit render', 17.35, 19.65, -6.45, -4.15, Y + 0.8, Y + 0.82, 0x6c8a58, 'b'); post(18.5, -5.3, 1.25, 1.25, Y + 1.5)
for t, (ra, h) in enumerate(((1.0, 0.24), (0.7, 0.31), (0.6, 0.38), (0.5, 0.45), (0.4, 0.51), (0.3, 0.57))): octagon(18.5, -5.3, Y + 0.82, ra, h, dim(0xf6f3ec, 1.0 - 0.03 * (t % 2)))
def bin_(l, s):
    l.block(i, 'lit wood', s - 0.2, s + 0.2, 0.05, 0.42, Y, Y + 0.95, 0x1f6cab, 'i'); l.block(i, 'lit metal', s - 0.21, s + 0.21, 0.04, 0.43, Y + 0.95, Y + 1.04, BRASS, 'i')
    for ra, c, o in ((0.145, 0x16233f, 0.425), (0.115, 0xa9a89e, 0.43)): sheet(i, 'lit render', l, Polygon([(s + ra * math.cos(math.pi * (t + 0.5) / 4), Y + 0.72 + ra * math.sin(math.pi * (t + 0.5) / 4)) for t in range(8)]), c, o, size=9)
    post(*l.p(s, 0.25), 0.22, 0.22, Y + 1.0, l.d)
bin_(FW['n'], FW['n'].at(MU + 4.1, 0)); bin_(RW['n'], RW['n'].at(MU + 3.6, 0)); bin_(RW['ne'], 3.0)
def folding(u, v, way, col=0xb03222):
    """A red wooden folding chair."""
    a, b = way; P = lambda x, z, y: (u + a * x - b * z, v + b * x + a * z, Y + y)
    for z in (-0.2, 0.2): i.bar('lit wood', P(0.24, z, 0), P(-0.2, z, 0.82), 0.03, 0.045, col); i.bar('lit wood', P(-0.24, z, 0), P(0.2, z, 0.45), 0.03, 0.045, col)
    i.bar('lit wood', P(-0.2, 0, 0.45), P(0.22, 0, 0.45), 0.4, 0.025, col)
    for y in (0.6, 0.76): i.bar('lit wood', P(-0.19 + (0.76 - y) * 0.3, -0.2, y), P(-0.19 + (0.76 - y) * 0.3, 0.2, y), 0.02, 0.08, col)
# light blue walls: a stair up along the outer one with square dark blue rails, two red chairs, white radiators, a plant that hangs down
l = FW['ne']; n = 15; s0 = l.L / 2 - 1.8
for t in range(n): l.block(i, 'lit render', s0 + 0.3 * t, s0 + 0.3 * t + 0.31, 0.0, 1.25, Y + 0.19 * t, Y + 0.19 * (t + 1), dim(0xa8a59c, 0.97 + 0.04 * (t % 2)), 'i'); l.sheet(i, 'lit render', s0 + 0.3 * t, s0 + 0.3 * t + 0.3, Y, Y + 0.19 * t, SKY_, 1.26) if t else None
P = lambda t, h: l.P(s0 + 0.3 * t, 1.2, min(RING - 0.1, Y + 0.19 * t + h))
for h in (0.5, 0.95): i.bar('lit render', P(0, h), P(10.3, h), 0.06, 0.08, dim(DOOR, 0.6))
for t in (0.1, 3.5, 7.0, 10.2): i.bar('lit render', P(t, 0.0), P(t, 0.98), 0.06, 0.06, dim(DOOR, 0.6))
post(*l.p(s0 + 2.3, 0.65), 2.3, 0.65, Y + 2.8, l.d); l = RW['ne']; w = (-l.n[0], -l.n[1])
folding(*l.p(l.L / 2 - 1.0, 0.7), l.n); folding(*l.p(l.L / 2 + 0.3, 0.8), (l.n[0] * 0.8 - l.d[0] * 0.6, l.n[1] * 0.8 - l.d[1] * 0.6))
def radiator(l, s, n=11, col=0xe9ecec): [l.block(i, 'lit render', s + 0.09 * (t - n / 2), s + 0.09 * (t - n / 2) + 0.06, 0.06, 0.2, Y + 0.18, Y + 0.8, col, 'i') for t in range(n)]
radiator(l, l.L / 2 + 2.6); [leafdoor(i, l, l.L / 2 + e, 0.95, Y, 2.15, dim(DOOR, 0.8), panels=1, handle=0xd4d6d8) for e in (-3.2, 5.0)]
# blue tiles under a green ceiling: grey lockers, doors of blue boards
l = FW['nw']
for t in range(6): l.block(i, 'lit render', l.L / 2 - 1.8 + 0.6 * t, l.L / 2 - 1.22 + 0.6 * t, 0.0, 0.5, Y, Y + 2.0, 0x8c8d7c, 'i'); [l.block(i, 'lit render', l.L / 2 - 1.72 + 0.6 * t, l.L / 2 - 1.3 + 0.6 * t, 0.5, 0.515, Y + 0.12 + 0.31 * q, Y + 0.38 + 0.31 * q, 0x9b9c8a, 'i') for q in range(6)]
post(*l.p(l.L / 2, 0.27), 1.85, 0.27, Y + 2.0, l.d); l = RW['nw']
for e in (-4.6, -2.0, 2.0, 4.6): leafdoor(i, l, l.L / 2 + e, 1.0, Y, 2.1, DOOR, panels=1, handle=0x9a9b98); slats(i, l, l.L / 2 + e - 0.5, l.L / 2 + e + 0.5, Y + 0.03, Y + 2.07, dim(DOOR, 0.9), 0.045, 0.125, 0.115, 0.012)
# the corridor under the green mesh: dark doors, a skirting of wood
for l, es in ((FW['e'], (-5.0, -1.4, 2.2, 5.8)), (RW['e'], (-6.0, 6.0))):
    for e in es:
        if abs(e) < l.L / 2 - 0.8: leafdoor(i, l, l.L / 2 + e, 0.95, Y, 2.1, 0x33302f, frame=0xc9b9a0, panels=1, handle=0xd4d6d8)
    l.block(i, 'lit wood', 0.2, l.L - 0.2, 0.0, 0.025, Y, Y + 0.09, 0xa87a50, 'i') if l is FW['e'] else None
for v in np.arange(-33.4, -12.9, 0.62): q = part_of['e'].intersection(LineString([(-30, v), (10, v)])); (a, _, b, _) = q.bounds; i.bar('lit render', (a, v, RING - 0.05), (b, v, RING - 0.05), 0.025, 0.09, 0x2c5a3c, 'azt')
# the mint green room: table tennis on red legs, seats in booths of wood, radiators in the walls' own green
c = part_of['w'].centroid
for v in (MV + 5.2, MV - 5.2):
    u = c.x + 0.4; top = Y + 0.76; i.box('lit render', u - 0.76, u + 0.76, v - 1.37, v + 1.37, top - 0.05, top, 0x4a5a4c); i.box('lit render', u - 0.88, u + 0.88, v - 0.014, v + 0.014, top, top + 0.15, WHITE_); post(u, v, 0.76, 1.37, Y + 0.8)
    for b in (-1.1, -0.3, 0.3, 1.1):
        for a in (-0.6, 0.6): i.bar('lit render', (u + a, v + b, Y), (u + a, v + b, top - 0.05), 0.04, 0.04, 0xc03326, 'az')
        i.bar('lit render', (u - 0.6, v + b, Y + 0.32), (u + 0.6, v + b, Y + 0.32), 0.03, 0.03, 0xc03326, 'az')
l = FW['w']
for t in range(5):
    s = l.L / 2 - 1.75 + 0.7 * t; l.block(i, 'lit render', s - 0.27, s + 0.27, 0.08, 0.62, Y + 0.22, Y + 0.45, 0xc2405a, 'i'); l.block(i, 'lit render', s - 0.27, s + 0.27, 0.05, 0.16, Y + 0.45, Y + 1.0, 0xb93a54, 'i'); l.block(i, 'lit wood', s - 0.27, s + 0.27, 0.06, 0.58, Y, Y + 0.22, 0x9a6440, 'i')
for t in range(6): s = l.L / 2 - 2.1 + 0.7 * t; l.block(i, 'lit wood', s - 0.05, s + 0.05, 0.0, 0.66, Y, Y + 1.12, 0x5f3a26, 'i')
post(*l.p(l.L / 2, 0.35), 2.15, 0.35, Y + 1.1, l.d); radiator(l, l.L / 2 - 4.2, 13, dim(MINT, 0.8)); radiator(l, l.L / 2 + 4.2, 13, dim(MINT, 0.8))
# the winter garden: eight cornered lamps with a net, green leather seats of the same shape, palms, dark ribbed columns
def caisson(u, v, ra=0.72, h=0.24, col=GREEN):
    ring_ = lambda q, y: [(u + q * math.cos(math.pi * (t + 0.5) / 4), v + q * math.sin(math.pi * (t + 0.5) / 4), y) for t in range(9)]; b = RING - h
    for lo, hi, w in ((ring_(ra, b), ring_(ra, RING), 1), (ring_(ra - 0.13, b), ring_(ra - 0.13, RING - 0.08), -1)):
        for t in range(8): a = math.pi * (t + 1) / 4; i.face('lit render', [lo[t], lo[t + 1], hi[t + 1], hi[t]], dim(col, 1.0 if w > 0 else 0.8), (w * math.cos(a), w * math.sin(a), 0))
    o, n = ring_(ra, b), ring_(ra - 0.13, b); [i.face('lit render', [o[t], o[t + 1], n[t + 1], n[t]], mixed(col, 0xb9d2b4, 0.16), (0, 0, -1)) for t in range(8)]
    g = ring_(ra - 0.13, RING - 0.1)[:8]; [i.face('lamp', [g[0], g[t], g[t + 1], g[t + 2]], 0xd9b98c, (0, 0, -1), True) for t in (1, 3, 5)]
    for t in range(-3, 4): x = t * 0.16; q = math.sqrt(max(0.02, (ra - 0.15) ** 2 - x * x)) * 0.96; i.bar('lit render', (u + x, v - q, RING - 0.12), (u + x, v + q, RING - 0.12), 0.015, 0.02, 0x6a4a38, 'azt'); i.bar('lit render', (u - q, v + x, RING - 0.125), (u + q, v + x, RING - 0.125), 0.02, 0.015, 0x6a4a38, 'azt')
    lamp(u, v, RING - h - 0.1, 1.05)
def pouf(u, v, ra=0.58, col=0x0d5c33):
    i.lathe('lit render', u, v, [(ra * 0.86, Y + 0.02), (ra, Y + 0.12), (ra, Y + 0.34), (ra * 0.84, Y + 0.44), (ra * 0.4, Y + 0.42)], col, 8, cap=False); i.lathe('lit render', u, v, [(ra * 0.42, Y + 0.41), (ra * 0.36, Y + 0.46), (0.0, Y + 0.47)], dim(col, 1.15), 8, cap=False); post(u, v, ra * 0.85, ra * 0.85, Y + 0.6)
for q in ('s', 'se', 'sw'):
    inn, out = RW[q], FW[q]; g = part_of[q].buffer(-0.8)
    for t in range(-4, 5):
        for o in (1.35, 3.0): p = inn.p(inn.L / 2 + 1.72 * t, o); caisson(*p) if g.contains(Point(p)) and abs(1.72 * t) < inn.L / 2 + 1.5 else None
for u, v in ((5.0, -40.9), (6.6, -39.4), (16.8, -40.6), (18.6, -39.2), (18.7, -41.6)): pouf(u, v)
l = RW['sw']; [pouf(*l.p(l.L / 2 + a, b)) for a, b in ((-2.6, 2.0), (-0.9, 3.0), (2.4, 1.6))]
def palm(u, v, h=1.7): pot(i, u, v, h, 0.34, CLAY, 0.55, leaf=0x6d9a55); leaves(i, u, v, Y + h - 1.05, 1.25, 15)
palm(3.2, -42.4); palm(20.2, -42.3, 1.9); palm(16.0, -42.7, 1.5); p = FW['sw'].p(FW['sw'].L / 2 - 2.0, 0.8); palm(*p); p = FW['sw'].p(FW['sw'].L / 2 + 3.0, 0.8); plant(i, *p, 1.4)
for u, v in ((6.2, -41.6), (16.4, -38.4)):
    i.lathe('lit render', u, v, [(0.17, Y), (0.17, RING)], 0x2f2521, 10, cap=False); post(u, v, 0.18, 0.18, RING)
    for t in range(10): a = math.pi * t / 5; i.bar('lit render', (u + 0.17 * math.cos(a), v + 0.17 * math.sin(a), Y), (u + 0.17 * math.cos(a), v + 0.17 * math.sin(a), RING), 0.035, 0.035, 0x4a3a32, 'az')
# the canteen: old planks upright behind its counter, copper lamps in a row on them
l = RW['se']; m = l.shifted(1.25); s0 = l.L / 2; slats(i, l, s0 - 2.9, s0 + 2.9, Y, RING - 0.05, 0x8a6a56, 0.02, 0.17, 0.155, 0.03, behind=0x4a382e); counter(i, m, s0 - 2.3, s0 + 2.3, 0x6b4a36, 0xd8d2c4, solid=True)
l.block(i, 'lit render', s0 - 2.4, s0 + 2.4, 0.06, 0.09, RING - 0.52, RING - 0.46, WHITE_, 'i')
for t in range(6): s = s0 - 2.0 + 0.8 * t; i.bar('lit metal', l.P(s, 0.12, RING - 0.42), l.P(s, 0.34, RING - 0.62), 0.11, 0.11, 0xb8692c, ''); i.bar('lit metal', l.P(s, 0.33, RING - 0.61), l.P(s, 0.43, RING - 0.7), 0.17, 0.17, 0xb8692c, ''); lamp(*l.p(s, 0.75), RING - 0.9, 0.9)
letters(i, l, s0, Y + 1.55, 'SÖÖKLA', 0.4, WHITE_, 0.07, 'lit paint', 0.03)
o = FW['se']; [cafe(i, *o.p(o.L / 2 + a, 1.15), c) for a, c in ((-3.4, 0x9a6440), (0.0, 0x9a6440), (3.4, 0x9a6440))]
solid(RING)

# ---------------------------------------------------------------- outside: the upper floor on its overhang, a ribbon of windows round it; the roof in five steps to the glass on top
for a, b, c, d in zip(OUTER, OUTER[1:] + OUTER[:1], GROUND[1:] + GROUND[:1], GROUND): tiles(k, 'boards', Polygon([a, b, c, d]), 62.9, 6, SOFFIT, -1)
for l in sides(OUTER):
    south = l.n[1] < -0.98; m = l.at(MU, 0); n = round((l.L - 0.6) / 1.62); g = [Op(l.L / 2 + (q - (n - 1) / 2) * 1.62, 1.3, 64.55, 65.5, 'flat') for q in range(n)]
    if south: g = [o for o in g if abs(o.s - m) > 5.2] + [Op(m + (q - 5.5) * 0.82, 0.62, 63.5, 66.2, 'flat') for q in range(12)]
    for q, o in enumerate(g): window(l, o, PANEL, 0.14 if o.w > 1 else 0.3, FRAME, across=1, rows=9, sill=False, seen=False, glass=0x9a7f62 if (q * 7 + n) % 5 == 0 else WIN)
    p = max(1, round(l.L / 3.24)); ends = [l.L * q / p for q in range(p + 1)]
    for a, b in zip(ends, ends[1:]): face(l, g, 62.9, R0 + 0.35, [(62.9, dim(PANEL, 0.965 + 0.05 * rnd.random()))], s0=a, s1=b, size=1.7)
    l.block(k, 'concrete', 0, l.L, 0.0, 0.05, 62.9, 63.0, 0xd9d6ce, 'iaz')
    if abs(l.n[1]) > 0.98: wall(l.p(0), l.p(l.L), l.n, R0, 62.85)
    else: wall(l.p(0), l.p(l.L), l.n, R0)
n_ = side(MU, 0, sides(OUTER)); letters(k, n_, n_.at(MU, 0), 63.3, 'OKTA CENTRUM', 0.62, 0x3a3d42, 0.03, 'paint', 0.08)
for a, b in ((OUTER[0], GROUND[0]), (OUTER[1], GROUND[1]), (OUTER[4], GROUND[4]), (OUTER[5], GROUND[5])):          # (concrete cheeks that hold the bank beside both entrances)
    l = Line(a, b, (1, 0)); l.block(k, 'concrete', 0, l.L, -0.12, 0.12, 59.4, 62.9, BLUE, 'tb'); both(a, b, l.n, 62.85)
for u in (MU - 7.2, MU - 3.6, MU + 3.6, MU + 7.2):                        # (round columns in the same blue tiles)
    k.lathe('concrete', u, -0.75, [(0.23, 59.4), (0.23, 62.9)], BLUE, 12, cap=False); post(u, -0.75, 0.24, 0.24, 62.85); q = 0.23 * math.cos(math.pi / 12) + 0.004
    for y in np.arange(59.8, 62.8, 0.42): k.lathe('concrete', u, -0.75, [(0.236, y - 0.011), (0.236, y + 0.011)], 0x8d97b2, 12, cap=False)
    for t in range(12): a = math.pi * (t + 0.0) / 6; k.bar('concrete', (u + 0.232 * math.cos(a), -0.75 + 0.232 * math.sin(a), 59.4), (u + 0.232 * math.cos(a), -0.75 + 0.232 * math.sin(a), 62.9), 0.014, 0.014, 0x8d97b2, 'az')
ring = lambda p, j: Polygon(p).difference(Polygon(STEP[j][0]).buffer(-0.5, join_style=2)) if j < len(STEP) else Polygon(p)      # (open where the next step stands, less the 0.35 `roof` takes off an outline: a whole sheet cut the hall's light in layers)
roof(ring(OUTER, 0), R0, R0 + 0.35, TAR, PANEL, wallcol=PANEL)
low = R0
for j, (p, y, _) in enumerate(STEP):
    roof(ring(p, j + 1), y, y + 0.35, TAR, PANEL, wallcol=PANEL)
    for l in sides(p):
        glazed = j == 0 and l.n[1] > 0.98; w = 0.95 if glazed else 1.35; n = max(1, int((l.L - 0.5) / w)); g = [Op(l.L / 2 + (q - (n - 1) / 2) * w, w - (0.12 if glazed else 0.3), low + 0.18, low + (0.98 if glazed else 0.72), 'flat') for q in range(n)] if j < 3 else []
        for o in g: window(l, o, PANEL, 0.1, FRAME, across=1, rows=9, sill=False, seen=False)
        face(l, g, low - 0.05, y + 0.35, [(0, PANEL)], size=40)
    storey(p, low); low = y
for l in sides(list(LAN.exterior.coords)[:-1]): face(l, [], low - 0.05, 74.0, [(0, PANEL)], size=40)
storey(list(LAN.exterior.coords)[:-1], low); H.roofs.append(dict(p=list(LAN.exterior.coords)[:-1], y=74.3)); u0, v0, u1, v1 = LAN.bounds; skylight([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 74.0, 0.7, 0.12)
for u, v, w in ((-8.5, -14.0, 1.1), (31.5, -33.0, 1.4), (20.0, -42.6, 0.9)): k.box('metal', u, u + w, v, v + w, R0, R0 + 0.8, 0xc3c6ca, 'b')
for e in (-1, 1):                                                         # (the red bed before the garden door: an open middle for the path)
    a, b = sorted((MU + e * 3.1, MU + e * 7.4)); k.box('concrete', a, b, -47.6, -46.7, 59.4, 60.5, 0xcfccc4, 'b')
    for u in np.arange(a + 0.35, b, 0.42): [leaves(k, u + 0.2 * rnd.random(), -47.15 + 0.3 * (rnd.random() - 0.5), 60.35, 0.62, 5, 'paint')]
    for u in np.arange(a + 0.2, b, 0.3): v = -47.15 + 0.5 * (rnd.random() - 0.5); z = 60.75 + 0.2 * rnd.random(); k.box('paint', u - 0.08, u + 0.08, v - 0.08, v + 0.08, z, z + 0.1, dim(0xc4574f, 0.85 + 0.3 * rnd.random()), 'b')
    post((a + b) / 2, -47.15, (b - a) / 2, 0.45, 60.9)
H.hide = Polygon(OUTER).buffer(0.7, join_style=2)
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(ground=60.0, free=Polygon(OUTER).buffer(1, join_style=2), power=1.3)
