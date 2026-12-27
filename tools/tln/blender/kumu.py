"""Kumu, the art museum in the limestone bank, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls.

What is measured (the Land Board's laser scanned model, its air photo): the long block, a piece of a circle of 79.7 m whose straight side looks to the
courtyard; its roofs, the glazed strip along the curve; the courtyard, the way down into it, the garden terrace beside it a storey higher with its three
long skylights. What is written of it (kumu.ekm.ee): a round plan, the main entrance from the inner courtyard with its wide stairs and ramps, seven
storeys, a tall hall along the curved wall. No plan of its rooms was found, so all inside is made up: the hall under the gallery, the straight slope up
between it and the tall hall, the upper room and its door to the terrace, which doors stand where, and every picture and figure in it.

  <python with bpy> tools/tln/blender/kumu.py    # public/data/tln/bake/halls/kumu(in).bin, src/world/tln/halls/kumu.json

The curved wing, the band of glass along the curve, the skylights and the courtyard's low walls stay src/world/tln/kumu.js's.
Frame: u metres along the straight side (to the southeast), v metres into the block; heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402

O, YAW = (-2812.95, 3017.5), -0.65263
F, C, HEAD = 27.55, 33.6, 32.4                                             # (the courtyard's floor, the ceiling under the gallery)
F2, C2, HEAD2 = 34.35, 39.9, 38.4                                          # (the gallery, level with the terrace)
SKY, TOP = 48.2, 49.2                                                      # (the tall hall's ceiling, the roof)
CC, RO, RI = -49.7, 79.65, 74.0                                            # (the circle's middle, its wall outside and inside)
arc = lambda u, r=RI: math.sqrt(r * r - u * u) + CC
curve = lambda a, b, r=RI, n=None: [(u, arc(u, r)) for u in np.linspace(a, b, n or max(2, round(abs(b - a) / 2.6) + 1))]
E0, W0, W2, V0 = 38.3, -38.0, -46.0, 0.35                                  # (the lobby's east end, the lower and the upper room's west ends, inside the glass)
RV0, RV1, RU0, RU1 = 8.6, 14.0, 26.0, -20.0                                # (the slope: its two sides, its foot, its head)
HALL = 22.0                                                                # (from here east the lobby is open to the top)
BACK = [(47.0, 14.6), *curve(44.6, -39.0, RO, 33), (-41.2, 18.1)]
OUT = [(-53.7, 0.0), (53.7, 0.0), (50.4, 2.7), (43.0, 8.8), *BACK, (-38.8, 11.9), (-43.2, 8.7), (-48.2, 5.2)]
begin('kumu', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C, HEAD, TOP, city='tln'); H.level = True
GLASS, FRAME, STONE_, STONE2, CONC, ROOF_ = 0x5f9c92, 0x26443f, 0xd9d2c2, 0xc9c1af, 0xcfccc4, 0x9b9d9a
s, far = kit('shell'), kit('far')
yard = front(0, 0.0); X = lambda u: yard.at(u, 0.0)
door('yard', (14.0, 0), 6.0, far=1.2, line=yard, g=F + 0.0); door('east', (32.6, 0), 5.6, far=1.2, line=yard, g=F - 0.2)
with level(F2, C2, HEAD2): door('terrace', (-8.0, 0), 6.0, far=1.0, line=yard, g=34.3)

# ================================================================ the outside
sp = lambda a, b: sorted((X(a), X(b)))
glassfront(yard, *sp(5.35, E0 + 0.6), C + 0.15, bay=2.2, foot=0.4, bar=FRAME, band=FRAME)
with level(F2, C2, HEAD2): glassfront(yard, *sp(-25.0, 5.0), C2 + 0.1, bay=2.2, foot=0.4, bar=FRAME, band=FRAME)
def panes(a, b, y0, y1): curtain(yard, *sp(a, b), y0, y1, 'greenfoot', 1.75, 1.75, GLASS, base=27.0)
panes(5.0, E0 + 0.6, C + 0.15, TOP - 0.1); panes(-25.0, 5.0, C2 + 0.1, TOP - 0.1)
for a, b in [(E0 + 0.6, 46.0), (46.0, 53.7)] + [(-25.0 - 5.75 * i, -30.75 - 5.75 * i if i < 4 else -53.7) for i in range(5)]:
    y = min(land(u, -0.5) for u in np.linspace(a, b, 5)); panes(a, b, y + 0.7, TOP - 0.1); yard.block(s, 'concrete', *sp(a, b), 0, 0.14, y - 1.0, y + 0.7, CONC, 'bi')
for i, u in enumerate(np.linspace(-53.6, 53.6, 19)):                       # (the dark ribs of the bays, the lines of its storeys)
    y = max(land(u, -0.4), F if 5 < u < 40 else 0); d = [q for q in H.doors if abs(X(u) - q['s']) < q['w'] / 2 + 0.2]; y = max([y, *[q['head'] for q in d]]); yard.block(s, 'metal', X(u) - 0.09, X(u) + 0.09, 0.02, 0.34, y, TOP + 0.1, FRAME, 'bi')
for y in (C2 + 0.1, 44.6): yard.block(s, 'metal', 0, yard.L, 0.02, 0.16, y - 0.12, y + 0.12, FRAME, 'i')
letters(s, yard, X(22.8), 34.6, 'KUMU', 2.6, 0xf4f1ea, 0.4, 'paint', 0.22, BOLD)
for l in H.F:                                                              # (the curved back: pale stone up to the band of glass, and both ends)
    if l is yard or l.L < 0.05: continue
    y = min(land(*l.p(t, 0.6)) for t in (0.1, l.L / 2, l.L - 0.1)) - 0.9; skin(l, 'stone', 0, l.L, y, TOP - 0.02, STONE_, 0.0, 2.6, [30, 34, 38, 41.3, 45], 0.05)
    if l.L > 2: l.block(s, 'concrete', 0, l.L, 0, 0.1, y, y + 1.2, CONC, 'bi')
roof(OUT, TOP - 0.05, TOP + 0.3, ROOF_, 0xc4c5c1)
V_, T_, _ = glyphs('ENTER HERE', 5.2, BOLD); cu = lambda i: (0.4 + V_[i][0], 9.8 - V_[i][1], TOP + 0.02)      # (what is painted on its roof, to be read from the air)
for t in T_: s.face('paint', [cu(i) for i in t], 0xd9dad6, (0, 0, 1))
for p in ([(27.5, 6.6), (31.6, 6.6), (31.6, 7.6), (27.5, 7.6)], [(30.6, 4.8), (33.4, 7.1), (30.6, 9.4)]): s.face('paint', [(*q, TOP + 0.02) for q in p], 0xd9dad6, (0, 0, 1))
for u, v, w, d, h in ((-21.5, 17.6, 8.0, 3.0, 1.7), (22.6, 18.2, 6.0, 2.4, 1.4), (-4, 13.6, 4.0, 2.2, 1.2), (12, 14.2, 3.0, 2.0, 1.1), (-41, 3.6, 3.0, 2.0, 1.0)): s.box('metal', u - w / 2, u + w / 2, v - d / 2, v + d / 2, TOP, TOP + h, 0xb3b6b5, 'b')

# ---------------------------------------------------------------- the courtyard and the terrace before it
slab_ = lambda i, j: dim(mixed(0xc9c4ba, 0xd6cfc6, 0.25 * ((i * 7 + j * 5) % 5)), 0.95 + 0.02 * ((i * 3 + j) % 4))
ring_ = Polygon([(69.4 * math.cos(t), CC + 69.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 91)[:-1]])
WU, WN = 5.0, -34.0                                                        # (the wall between the two, how far north it goes)
level_, tilt = R(WU + 0.3, -26.5, 26.0, 0.36), R(26.0, -26.5, 50.0, 0.36).intersection(ring_); py = lambda u, v: F + 0.0 - 0.0375 * (u - 26.0)
hall(level_, None, ceil=None); hall(tilt, None, ceil=None, plane=py); tiles(s, 'slabs', level_, F, 3.5, slab_, 1); tiles(s, 'slabs', tilt, py, 3.5, slab_, 1)
TY = 34.3; terr = unary_union([R(-26.0, -5.6, WU, 0.36), R(-0.9, WN, WU, 0.0)])
hall(R(-26.0, -5.6, WU, 0.36), None, ceil=None, plane=lambda u, v: TY); hall(R(-0.9, WN, WU, -5.6), None, ceil=None, plane=lambda u, v: TY); tiles(s, 'slabs', terr, TY, 3.5, slab_, 1)
H.dig.append((R(2.2, WN + 1.0, 6.2, 0.2), F - 0.35))
w = Line((WU, WN), (WU, -0.02), (1, 0)); w.block(s, 'concrete', 0, w.L, -0.02, 0.3, F - 1.2, TY + 0.45, CONC, 'b'); both(w.p(0), w.p(w.L), w.n, TY + 0.5)
for i in range(1, 8): x = w.L * i / 8; w.block(s, 'concrete', x - 0.03, x + 0.03, 0.29, 0.305, F, TY + 0.4, dim(CONC, 0.8), 'tb')
n = Line((3.4, WN), (WU + 0.3, WN), (0, -1)); n.block(s, 'concrete', 0, n.L, -0.3, 0, F - 1.2, TY + 0.45, CONC, 'b'); both(n.p(0), n.p(n.L), n.n, TY + 0.5)
q = Line((-26.0, -5.6), (-0.9, -5.6), (0, -1)); q.block(s, 'concrete', 0, q.L, -0.2, 0, TY - 0.5, TY - 0.02, CONC, 'b')
for u, v in ((9.0, -21.0), (9.0, -12.0), (42.0, -20.0), (47.0, -9.0)):     # (benches of concrete with a wooden top)
    s.box('concrete', u - 1.6, u + 1.6, v - 0.3, v + 0.3, F - 0.6, F + 0.36, CONC, 'b'); s.box('wood', u - 1.62, u + 1.62, v - 0.32, v + 0.32, F + 0.36, F + 0.45, 0xa87c52, ''); post(u, v, 1.62, 0.32, F + 0.9)
# (a red steel figure in the court, and a white one on the terrace)
def steel(u, v, y, h, col, part='metal', k=s):
    P = [(u - 1.1, v, y), (u + 0.7, v + 0.3, y + h * 0.34), (u - 0.5, v - 0.2, y + h * 0.62), (u + 0.9, v, y + h)]
    for a, b in zip(P, P[1:]): k.bar(part, a, b, 0.34, 0.34, col, '')
    k.lathe(part, u, v, [(1.3, y - 0.1), (1.3, y + 0.12)], 0x8d8b87, 16); post(u, v, 1.2, 1.2, y + h)
steel(40.0, -12.5, py(40, 0), 4.6, 0xc8553f); steel(-20.0, -3.0, TY, 3.4, 0xf1efe9)

# ================================================================ inside
WHITE_, WARM, LIME, LIME2, FLOOR_, NIGHT, TEAK = 0xf2efe8, 0xe9e2d6, 0xdcd0b8, 0xcfc2a8, 0xaaa59c, 0x2a3138, 0x9a6f48
floor_ = lambda i, j: dim(mixed(0xa8a29a, 0xb9b1a6, 0.33 * ((i * 7 + j * 3) % 4)), 0.95 + 0.02 * ((i * 5 + j) % 4))
rise_ = lambda u, v: F + (F2 - F) * (RU0 - u) / (RU0 - RU1)
def art(k, l, x, y, w, h, i, frame=0x3a3430, o=0.02):
    """A large picture that nobody painted: fields and rounds of a few colours."""
    P = ((0x2f3f63, 0xe9b27a, 0xd9645a, 0xf3e6cf), (0xb9d3cf, 0x3f6f78, 0xf0c9a0, 0x26323c), (0xe8c3cf, 0x7d5a94, 0xf6e7c8, 0x3a4f8a), (0xdfe4da, 0x7f9a5f, 0xc97f3f, 0x2f4a3a), (0xf1d9a6, 0xb84a3c, 0x2d3540, 0x8fb4c4), (0x23283a, 0x6f7fc0, 0xf09ab0, 0xffd9a0))[i % 6]
    l.block(k, 'lit wood', x - 0.07, x + w + 0.07, 0, o + 0.06, y - 0.07, y + h + 0.07, frame, 'i'); z = o + 0.065; S = lambda a, b, p, q, c, d=0.0: l.sheet(k, 'lit render', x + w * a, x + w * b, y + h * p, y + h * q, c, z + d)
    for j in range(4): S(0, 1, j / 4, (j + 1) / 4, lambda u, v, yy: mixed(P[0], P[3], ((yy - y) / h) ** (1 + i % 3)))
    disc = lambda a, p, r, c, d: k.face('lit render', [l.P(x + w * a + h * r * math.cos(t), z + d, min(y + h, max(y, y + h * p + h * r * math.sin(t)))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]], c, l.N)
    if i % 3 == 0: S(0, 1, 0, 0.3, P[3], 0.004); disc(0.62, 0.55, 0.26, P[1], 0.008); S(0.1, 0.34, 0.12, 0.8, P[2], 0.012); S(0.42, 0.46, 0.05, 0.95, P[3], 0.014)
    elif i % 3 == 1: disc(0.3, 0.38, 0.3, P[2], 0.006); disc(0.56, 0.6, 0.24, P[1], 0.01); disc(0.78, 0.34, 0.14, P[3], 0.013); S(0.04, 0.96, 0.08, 0.12, P[3], 0.015)
    else:
        for j in range(5): S(0.08 + 0.17 * j, 0.2 + 0.17 * j, 0.1 + 0.06 * ((j * 3) % 4), 0.62 + 0.07 * ((j * 5) % 5), P[1 + j % 3], 0.006 + 0.002 * j)
        disc(0.8, 0.82, 0.1, P[2], 0.02)
def spot(l, s_, y, power=16, o=1.7): u, v = l.p(s_, o); lamp_at(u, v, y, power)
def figure(k, u, v, y, i, col=0xeeeae1, h=1.0):
    """A bust on nobody's likeness: shoulders, neck, head."""
    r = 0.9 + 0.16 * math.sin(i * 2.3); k.lathe('lit render', u, v, [(0.24 * h, y), (0.26 * h, y + 0.12 * h), (0.1 * h, y + 0.27 * h), (0.085 * h, y + 0.33 * h), (0.13 * r * h, y + 0.42 * h), (0.14 * r * h, y + 0.52 * h), (0.09 * h, y + 0.64 * h), (0.01, y + 0.67 * h)], dim(col, 0.9 + 0.1 * ((i * 7) % 3) / 2), 9, cap=False)
def plinth(k, u, v, y, w=0.45, h=1.0, col=WHITE_): k.box('lit render', u - w, u + w, v - w, v + w, y, y + h, col, 'b')

with zone('a'):
    k = kit('in')
    tall_ = Polygon([(HALL, V0), (E0, V0), (E0, arc(E0)), *curve(E0 - 2.0, RU1, RI), (RU1, RV0 - 0.1), (HALL, RV0 - 0.1)]); low_ = R(RU1, V0, HALL, RV0 - 0.1); slope_ = R(RU1, RV0, RU0, RV1)
    # floors: the lobby and the tall hall (the slope stands on it), the way out to the doors
    fl = unary_union([tall_, low_]); H.base = [(list(fl.exterior.coords[:-1]), F, SKY - 0.1)]; tiles(k, 'lit slabs', fl.difference(slope_), F, 1.8, floor_, 1)
    for d in H.doors[:2]: u = d['line'].p(d['s'])[0]; q = R(u - d['w'] / 2, -0.05, u + d['w'] / 2, V0); hall(q, None, ceil=None); tiles(k, 'lit slabs', q, F, 1.8, floor_, 1)
    H.under.append((low_, C - 0.15)); H.under.append((tall_, SKY - 0.2))
    # the tall hall's ceiling: a strip of glass along the curve with the evening in it, white beside it
    band = Polygon([*curve(E0 - 0.6, RU1, RI - 0.3), *curve(RU1, E0 - 0.6, RI - 6.3)]); tiles(k, 'lit render', tall_.difference(band), SKY, 3.0, WHITE_, -1)
    A = np.linspace(E0 - 0.6, RU1, 25)
    for i, (a, b) in enumerate(zip(A, A[1:])):
        for r0, r1 in ((RI - 0.3, RI - 3.3), (RI - 3.3, RI - 6.3)): k.face('lamp', [(a, arc(a, r0), SKY + 0.4), (b, arc(b, r0), SKY + 0.4), (b, arc(b, r1), SKY + 0.4), (a, arc(a, r1), SKY + 0.4)], mixed(0xb9c4ea, 0xf3cfd2, 0.5 + 0.5 * math.sin(i * 0.5 + r0)), (0, 0, -1), lit=True)
        k.bar('lit render', (a, arc(a, RI - 0.3), SKY + 0.15), (a, arc(a, RI - 6.3), SKY + 0.15), 0.16, 0.5, WHITE_, ''); H.lamps.append(((a + b) / 2, arc((a + b) / 2, RI - 3), SKY - 0.4, 22)); H.lamps.append(((a + b) / 2, arc((a + b) / 2, RI - 2.6), 40.5, 12))
    for r in (RI - 0.3, RI - 3.3, RI - 6.3): c = curve(E0 - 0.6, RU1, r); [k.bar('lit render', (*a, SKY + 0.12), (*b, SKY + 0.12), 0.18, 0.56, WHITE_, 'az') for a, b in zip(c, c[1:])]
    # the curved wall of limestone, in slabs, with a dark foot
    c = curve(E0, RU1, RI, 24)
    for j, (a, b) in enumerate(zip(c, c[1:])):
        l = Line(a, b, (-(a[0] + b[0]) / 2, CC - (a[1] + b[1]) / 2)); ys = [F, F + 1.6, F + 3.4, F + 5.6, 35.6, 38.2, 41.0, 44.0, SKY]
        for i, (y0, y1) in enumerate(zip(ys, ys[1:])): l.sheet(k, 'lit stone', 0, l.L, y0, y1, dim(mixed(LIME, LIME2, ((i * 5 + j * 3) % 7) / 7), 0.97 + 0.03 * ((i + j) % 2)), 0)
        l.block(k, 'lit render', 0, l.L, 0, 0.05, F, F + 0.2, NIGHT, 'azb'); both(a, b, l.n, SKY)
    # the east end: a white wall the whole height, one great picture
    l = run((E0, V0), (E0, arc(E0)), (-1, 0), F, SKY, 'lit render', WHITE_, k=k, size=2.4); art(k, l, l.L / 2 - 3.9, F + 1.9, 7.8, 5.6, 0); art(k, l, l.L / 2 - 3.0, 37.6, 6.0, 6.0, 4); spot(l, l.L / 2, F + 8.4, 30, 3.0)
    # the glass to the court: two storeys of it, the lobby's own under the gallery
    g = Line((WU + 0.4, V0), (E0, V0), (0, 1)); gx = lambda u: g.at(u, V0); gap = lambda d: (gx(d['line'].p(d['s'])[0]) - d['w'] / 2, gx(d['line'].p(d['s'])[0]) + d['w'] / 2)
    glassy(k, (WU + 0.4, V0), (HALL, V0), (0, 1), F + 0.3, HEAD, C - 0.02, gaps=[gap(H.doors[0])], step=2.2, col=WARM); glassy(k, (HALL, V0), (E0, V0), (0, 1), F + 0.3, HEAD, C, gaps=[tuple(x - gx(HALL) for x in gap(H.doors[1]))], step=2.2, col=WARM)
    for d in H.doors[:2]: a, b = gap(d); g.sheet(k, 'lit render', a, b, HEAD, C, WARM); g.block(k, 'lit metal', a, b, 0, 0.1, HEAD - 0.06, HEAD + 0.06, NIGHT, '')
    with level(C, SKY, 47.6): glassy(k, (HALL, V0), (E0, V0), (0, 1), C + 0.3, 47.6, SKY, step=2.2, col=WARM)
    for y in (37.0, 40.4, 44.0): g.block(k, 'lit render', gx(HALL), g.L, -0.12, 0.05, y - 0.05, y + 0.05, STEEL, 'az')
    # the gallery's side, over the ticket desk: the bank's own wall, KUMU in light, the prices
    l = run((RU1, V0), (WU + 0.4, V0), (0, 1), F, C, 'lit concrete', 0xc7c2b8, k=k); x = lambda u: l.at(u, V0)
    l.block(k, 'lit boards', x(-8.0), x(3.6), 0, 0.12, F, F + 3.6, TEAK, 'bi'); letters(k, l, x(-2.2), F + 1.9, 'KUMU', 1.15, 0xfff0d6, 0.16, 'lamp', 0, BOLD, True); H.lamps.append((-2.2, 2.2, F + 3.6, 14))
    q = Line((-7.0, 2.1), (2.6, 2.1), (0, 1)); counter(k, q, 0, q.L, 0xe9e2d6, 0xf6f3ec, h=1.05); [q.sheet(k, 'lamp', a, a + 1.5, F + 0.25, F + 0.75, c_, 0.37, True) for a, c_ in ((0.6, 0xe59ab0), (2.6, 0xa9b4e4), (4.6, 0xf3cf9a), (6.6, 0x9fd8c8))]; post(-2.2, 1.6, 4.9, 1.0, F + 1.2)
    letters(k, q, q.L / 2, F + 3.95, 'PILETID  ·  TICKETS', 0.32, 0xffe6bd, -1.9, 'lamp', 0, BOLD, True)
    for i in range(6): a = -18.6 + 1.6 * i; l.block(k, 'lit boards', x(a) - 0.72, x(a) + 0.72, 0.02, 0.5, F, F + 2.5, 0xe6dfd2, 'bi'); [l.block(k, 'lit render', x(a) - 0.66 + 0.165 * j, x(a) - 0.54 + 0.165 * j, 0.5, 0.56, F + 0.25 + 0.46 * r, F + 0.55 + 0.46 * r + 0.06 * ((i + j) % 2), (0xd9645a, 0x3f6f78, 0xe9b27a, 0x7d5a94, 0xf3e6cf, 0x2f3f63, 0x7f9a5f)[(i * 3 + j * 2 + r) % 7], 'bi') for r in range(5) for j in range(8)]
    post(-14.6, 0.75, 4.9, 0.45, F + 2.4); letters(k, l, x(-14.6), F + 3.0, 'KUNSTIPOOD  ·  MUSEUM SHOP', 0.34, 0xfff0d6, 0.05, 'lamp', 0, BOLD, True)
    for u in np.arange(RU1 + 1.6, HALL - 1, 3.4): strip(k, (u, 1.2), (u, RV0 - 0.8), y=C - 0.02, power=2.0)
    # the slope: closed under it down to the floor, pictures along the lobby, glass along both its sides
    m = 23
    for v, o in ((RV0, -1), (RV1, 1)):
        l = Line((RU1, v), (RU0, v), (0, o))
        for i in range(m):
            a, b = l.L * i / m, l.L * (i + 1) / m; ya, yb = rise_(*l.p(a)), rise_(*l.p(b))
            for t0, t1 in ((0, 0.5), (0.5, 1)): k.face('lit render', [l.P(a, 0, F + (ya - F) * t0), l.P(b, 0, F + (yb - F) * t0), l.P(b, 0, F + (yb - F) * t1), l.P(a, 0, F + (ya - F) * t1)], WHITE_, l.N)
            both(l.p(a), l.p(b), l.n, max(ya, yb) + 1.05)
        railing(l, rise_, k, solid=False)
        for i, (u, w_, h_) in enumerate(((-17.0, 5.0, 3.4), (-10.0, 4.2, 2.8), (-3.6, 3.4, 2.2), (2.4, 2.6, 1.7))): art(k, l, l.at(u, v) - w_ / 2, F + 1.15, w_, h_, i + (1 if o < 0 else 3))
        for i in range(4): spot(l, l.at(-17 + 6.6 * i, v), F + 4.8, 12, 2.2)
    P_ = [(RU1, RV0), (RU0, RV0), (RU0, RV1), (RU1, RV1)]; H.decks.append(dict(p=P_, y=rise_)); tiles(k, 'lit slabs', slope_, rise_, 1.9, lambda i, j: dim(0xc4bcae, 0.95 + 0.03 * ((i + j) % 3)), 1)
    l = Line((RU1, RV0), (RU1, RV1), (-1, 0)); inner(k, l, 0, l.L, F, C + 0.3, 'lit render', WHITE_, 2.4, (1.4, 2.8, 4.4)); both(l.p(0), l.p(l.L), l.n, C); art(k, l, 0.8, F + 1.3, 3.9, 3.0, 2)
    # the storeys over the gallery: white walls to the tall hall, their lit rooms behind long windows
    for a, b, o in (((RU1, RV0 - 0.1), (HALL, RV0 - 0.1), (0, 1)), ((HALL, RV0 - 0.1), (HALL, V0), (1, 0)), ((RU1, arc(RU1)), (RU1, RV0 - 0.1), (1, 0))):
        l = Line(a, b, o); inner(k, l, 0, l.L, C2, SKY, 'lit render', WHITE_, 2.6, ()); n = max(1, round(l.L / 5.6)); both(a, b, o, SKY, C2 + 0.1)
        for y0, y1 in ((C2 + 1.0, C2 + 3.5), (C2 + 4.9, C2 + 7.2)):
            for i in range(n):
                p, q = l.L * i / n + 0.35, l.L * (i + 1) / n - 0.35; l.sheet(k, 'lamp', p, q, y0, y1, lambda u, v, y, y0=y0: dim(mixed(0xe6c79c, 0xfff0d8, (y - y0) / 2.4), 0.9), 0.02, True); l.block(k, 'lit metal', p - 0.05, q + 0.05, 0.0, 0.1, y0 - 0.08, y0, NIGHT, ''); l.block(k, 'lit metal', p - 0.05, q + 0.05, 0.0, 0.1, y1, y1 + 0.08, NIGHT, '')
                for j in range(2): z = p + (q - p) * (0.2 + 0.42 * j); l.sheet(k, 'lit render', z, z + 1.1, y0 + 0.7, y0 + 1.9, (0x5a6f9a, 0xc9705f, 0x7f9a7a, 0x8a6a9a, 0xd9a060)[(i * 3 + j * 2 + int(y0)) % 5], 0.035)
    # the gallery itself
    G_ = [(RU1, V0), (HALL, V0), (HALL, RV0 - 0.1), (RU1, RV0 - 0.1)]; deck(G_, F2, F2 - C, 'lit boards', 0xb8976c, WHITE_, 0xe9e6df, 2.2, k=k); tiles(k, 'lit render', R(RU1, V0, HALL, RV0 - 0.1), C2, 2.6, WHITE_, -1); H.under.append((R(RU1, V0, HALL, RV0 - 0.1), C2 - 0.1))
    railing(Line((HALL, V0), (HALL, RV0 - 0.1), (-1, 0)), F2, k); railing(Line((RU1, RV0 - 0.1), (HALL, RV0 - 0.1), (0, -1)), F2, k); railing(Line((RU1, RV1), (RU1, arc(RU1)), (-1, 0)), F2, k)
    with level(F2, C2, HEAD2):
        d = H.doors[2]; q = Line((RU1, V0), (HALL, V0), (0, 1)); a = q.at(-8.0, V0); glassy(k, (RU1, V0), (HALL, V0), (0, 1), F2 + 0.3, HEAD2 + 0.9, C2, gaps=[(a - 3, a + 3)], step=2.2, col=WARM); q.sheet(k, 'lit render', a - 3, a + 3, HEAD2, C2, WARM)
        both((RU1, V0), (-11.0, V0), (0, 1), C2, F2 - 0.4); both((-5.0, V0), (HALL, V0), (0, 1), C2, F2 - 0.4); q_ = R(-11.0, -0.05, -5.0, V0); H.decks.append(dict(p=list(q_.exterior.coords[:-1]), y=F2)); tiles(k, 'lit boards', q_, F2, 2.2, 0xb8976c, 1)
        for u in np.arange(RU1 + 1.8, HALL - 1, 3.6): strip(k, (u, 1.4), (u, RV0 - 1.0), power=1.9)
        for i, u in enumerate((2.0, 8.0, 14.0)): plinth(k, u, 1.6, F2, 0.42, 1.1); block_at(u, 1.6, 0.45, 0.45, F2 + 2.0, F2 - 0.4)
        k.lathe('lit metal', 2.0, 1.6, [(0.05, F2 + 1.1), (0.34, F2 + 1.4), (0.12, F2 + 1.8), (0.3, F2 + 2.2), (0.02, F2 + 2.4)], 0xb98a4a, 14, cap=False); ball(k, 8.0, 1.6, F2 + 1.5, 0.38, 0xd9645a); loft(k, 'lit render', [[(14 + 0.36 * math.cos(t + z) * (1 - 0.3 * z), 1.6 + 0.2 * math.sin(t + z), F2 + 1.1 + 0.42 * z) for t in np.linspace(0, 2 * math.pi, 9)[:-1]] for z in range(4)], 0xe9e2d6)
    # what hangs in the tall hall: long cloths of colour over the way along the wall, a mobile over the lobby's east end
    for i, (u, w_, y0, y1, c0, c1) in enumerate(((-11.0, 2.8, 35.2, 46.8, 0x2f3f63, 0xe59ab0), (-1.0, 2.4, 34.6, 45.6, 0xf3cf9a, 0xd9645a), (9.0, 2.8, 35.4, 46.6, 0x3f6f78, 0xbfe0d8), (19.0, 2.4, 34.8, 45.8, 0x7d5a94, 0xf0c3a8))):
        for g_ in (1, -1):
            l = Line((u - w_ / 2, 17.4), (u + w_ / 2, 17.4), (0, g_))
            for j in range(6): l.sheet(k, 'lit render', 0, w_, y0 + (y1 - y0) * j / 6, y0 + (y1 - y0) * (j + 1) / 6, lambda a, b, y: mixed(c0, c1, (y - y0) / (y1 - y0)), 0.015)
            k.face('lit render', [l.P(w_ / 2 + w_ * 0.33 * math.cos(t), 0.03, y0 + (y1 - y0) * (0.35 + 0.08 * i) + w_ * 0.33 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 19)[:-1]], mixed(c1, 0xffffff, 0.35), l.N)
        k.bar('lit metal', (u - w_ / 2 - 0.1, 17.4, y1), (u + w_ / 2 + 0.1, 17.4, y1), 0.07, 0.07, NIGHT, ''); [k.bar('lit render', (u + e, 17.4, y1), (u + e, 17.4, SKY), 0.025, 0.025, STEEL, 'az') for e in (-w_ / 2, w_ / 2)]
    mu, mv = 31.0, 6.4
    for i, (r, t, y, q, c_) in enumerate(((2.6, 0.3, 41.5, 0.9, 0xd9645a), (2.2, 2.6, 40.4, 0.7, 0xf3cf9a), (1.7, 4.4, 39.2, 0.8, 0x3f6f78), (2.9, 5.4, 42.4, 0.6, 0x7d5a94), (1.1, 1.4, 38.2, 0.5, 0xe59ab0))):
        p = (mu + r * math.cos(t), mv + r * math.sin(t)); k.bar('lit metal', (mu, mv, y + 0.9), (*p, y + 0.7), 0.05, 0.05, NIGHT, ''); k.bar('lit metal', (*p, y + 0.7), (*p, y), 0.03, 0.03, NIGHT, 'az')
        for g_ in (1, -1): k.face('lit render', [(p[0] + q * math.cos(a) * math.cos(t), p[1] + q * math.cos(a) * math.sin(t), y - q * 0.2 + q * 0.7 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], c_, (g_ * math.sin(t), -g_ * math.cos(t), 0))
    k.bar('lit metal', (mu, mv, 39.0), (mu, mv, SKY), 0.04, 0.04, NIGHT, 'az'); lamp_at(mu, mv, 36.4, 34); lamp_at(mu, mv, 45.0, 40); lamp_at(27.0, 11.0, 36.0, 26)
    # what stands on the floor: three figures along the wall, seats, plants
    for i, (u, c_) in enumerate(((-6.0, 0xeae5da), (8.0, 0x3a3f46), (22.0, 0xb98a4a))):
        v = arc(u) - 1.5; k.lathe('lit render', u, v, [(0.95, F), (0.95, F + 0.45)], WHITE_, 20); post(u, v, 0.8, 0.8, F + 3.4)
        if i == 0: loft(k, 'lit render', [[(u + (0.62 - 0.1 * z) * math.cos(t + 0.35 * z), v + (0.4 - 0.05 * z) * math.sin(t + 0.35 * z), F + 0.45 + 0.62 * z) for t in np.linspace(0, 2 * math.pi, 13)[:-1]] for z in range(6)], c_)
        elif i == 1:
            for z in range(5): k.box('lit render', u - 0.62 + 0.1 * z, u + 0.62 - 0.1 * z, v - 0.35, v + 0.35, F + 0.45 + 0.62 * z, F + 1.0 + 0.62 * z, dim(c_, 1 + 0.15 * z), '')
        else: k.lathe('lit metal', u, v, [(0.2, F + 0.45), (0.7, F + 1.0), (0.16, F + 1.7), (0.55, F + 2.3), (0.1, F + 2.9), (0.3, F + 3.2), (0.02, F + 3.4)], c_, 18, cap=False)
        H.lamps.append((u, v - 1.8, F + 4.2, 14))
    for u, v, w_ in ((36.9, 11.0, (0, 1)),): seats(k, u, v, w_, 5, 0x3f6f78, twin=False)
    for u, v in ((37.4, 1.4), (23.6, 1.3), (37.2, 13.0)): plant(k, u, v, 2.2, 0.42)
    sign(k, 25.4, 5.0, C - 0.2, 'NÄITUSED  ·  GALLERIES', 0.3, 0x2f3f63, way=(0, 1), up=SKY)

# the rooms at the west end: the wall of heads and the cafe below, the exhibition above
with zone('b'):
    k = kit('in'); LV = 3.0
    lowr = Polygon([(W0, LV), (RU1, LV), (RU1, arc(RU1)), *curve(RU1 - 2, W0, RI)]); hall(lowr, 'lit slabs', floor_, None); H.under.append((lowr, C - 0.15))
    P_ = [(W2, V0), (RU1, V0), (RU1, arc(RU1)), *curve(RU1 - 2, W2, RI)]; up = Polygon(P_)
    deck(P_, F2, 0.45, 'lit boards', 0xb8976c, WHITE_, 0xe9e6df, 2.2, k=k); H.under.append((up, C2 - 0.1)); tiles(k, 'lit render', up, C2, 2.6, WHITE_, -1)
    tiles(k, 'lit render', lowr, C + 0.28, 2.6, WHITE_, -1) if False else None
    run((W0, LV), (RU1, LV), (0, 1), F, F2 - 0.4, 'lit concrete', 0xc7c2b8, k=k, top=F2 - 0.6); l = Line((RU1, V0), (RU1, LV), (-1, 0)); both(l.p(0), l.p(l.L), l.n, F2 - 0.6); inner(k, Line((RU1, V0), (RU1, LV), (1, 0)), 0, LV - V0, F, C + 0.3, 'lit concrete', 0xc7c2b8, 2.4)
    c = curve(RU1, W2, RI)
    for j, (a, b) in enumerate(zip(c, c[1:])):
        l = Line(a, b, (-(a[0] + b[0]) / 2, CC - (a[1] + b[1]) / 2)); low = max(a[0], b[0]) > W0
        for i, (y0, y1) in enumerate(zip((F, F + 1.6, F + 3.4, F2 - 0.4), (F + 1.6, F + 3.4, F2 - 0.4)) if low else ()): l.sheet(k, 'lit stone', 0, l.L, y0, y1, dim(mixed(LIME, LIME2, ((i * 5 + j * 3) % 7) / 7), 0.97 + 0.03 * ((i + j) % 2)), 0)
        for y0, y1 in ((F2, F2 + 1.4), (F2 + 1.4, F2 + 3.2), (F2 + 3.2, C2)): l.sheet(k, 'lit render', 0, l.L, y0, y1, WHITE_, 0)
        both(a, b, l.n, SKY)
    # the wall of heads: nine shelves of plaster busts, a red light among them
    l = run((W0, LV), (W0, arc(W0)), (1, 0), F, F2 - 0.4, 'lit render', 0x7a2f33, k=k, top=F2 - 0.6)
    for r in range(5):
        y = F + 0.75 + 1.05 * r; l.block(k, 'lit boards', 0.4, l.L - 0.4, 0.02, 0.62, y - 0.07, y, 0x4a2428, 'i')
        for i in range(int((l.L - 1.2) / 0.88)): figure(k, *l.p(0.95 + 0.88 * i + 0.2 * (r % 2), 0.34), y, i * 5 + r * 3, (0xeeeae1, 0xe4ddcf, 0xd9cdb8, 0xb59a78)[(i * 3 + r) % 4], 0.98)
    both((W0 + 0.75, LV), (W0 + 0.75, arc(W0 + 0.75)), (1, 0), F + 5.0); [H.lamps.append((W0 + 3.0, v, F + 4.9, 15)) for v in (5.0, 8.4, 11.6)]; strip(k, (W0 + 2.2, 4.0), (W0 + 2.2, 13.0), y=F2 - 0.47, power=1.0, col=0xffd9c8)
    for u in np.arange(W0 + 5.6, RU1 - 1, 3.6): strip(k, (u, LV + 1.0), (u, arc(u) - 1.6), y=F2 - 0.47, power=2.0)
    for u, v in ((-30.9, 15.0), (-33.9, 12.6)): cafe(k, u, v, 0xb8653f)
    # above: white walls, a wall standing free with pictures on both sides, benches, two figures
    with level(F2, C2, HEAD2):
        glassy(k, (W2, V0), (RU1, V0), (0, 1), F2 + 0.3, HEAD2 + 0.9, C2, step=2.2, col=WARM); both((W2, V0), (RU1, V0), (0, 1), C2, F2 - 0.4)
        l = run((W2, V0), (W2, arc(W2)), (1, 0), F2, C2, 'lit render', WHITE_, k=k, solid=False); both(l.p(0), l.p(l.L), l.n, C2, F2 - 0.4); art(k, l, l.L / 2 - 2.6, F2 + 1.0, 5.2, 3.4, 5)
        for g_ in (1, -1):
            l = Line((-34.6 + 0.16 * g_, 5.6), (-34.6 + 0.16 * g_, 11.8), (g_, 0)); inner(k, l, 0, l.L, F2, C2 - 0.9, 'lit render', WHITE_, 1.6, (1.4, 2.8)); art(k, l, 0.7, F2 + 0.95, 4.8, 2.9, 1 if g_ > 0 else 3)
        k.box('lit render', -34.76, -34.44, 5.6, 11.8, C2 - 0.92, C2 - 0.9, WHITE_, 'bnsew'); [Line((-34.76, v), (-34.44, v), (0, g_)).sheet(k, 'lit render', 0, 0.32, F2, C2 - 0.9, WHITE_, 0) for v, g_ in ((5.6, -1), (11.8, 1))]; block_at(-34.6, 8.7, 0.2, 3.1, C2 - 0.9, F2 - 0.4)
        c = curve(-22.6, -44.0, RI - 0.0, 8)
        for i, (a, b) in enumerate(zip(c, c[1:])): l = Line(a, b, (-(a[0] + b[0]) / 2, CC - (a[1] + b[1]) / 2)); w_ = l.L - 0.7; art(k, l, 0.35, F2 + 1.0, w_, 2.4 + 0.3 * (i % 2), (0, 4, 1, 5, 2, 3, 0)[i % 7], o=0.1); spot(l, l.L / 2, C2 - 0.6, 11, 1.8)
        for u in (-24.5, -28.7, -32.9, -37.0, -41.2): strip(k, (u, 1.6), (u, arc(u) - 2.4), power=1.7)
        plinth(k, -40.2, 6.0, F2, 0.6, 0.5); block_at(-40.2, 6.0, 0.62, 0.62, F2 + 2.2, F2 - 0.4); ball(k, -40.2, 6.0, F2 + 1.25, 0.72, 0xb98a4a, part='lit metal'); bench(k, -30.0, 1.1, (1, 0), 2.4, TEAK); block_at(-30.0, 1.1, 1.2, 0.3, F2 + 0.9, F2 - 0.4)

# ---------------------------------------------------------------- hidden of the map: the block; and what the survey has standing in the court
own = Polygon(OUT); H.hide = unary_union([own.buffer(1.2, join_style=2), R(-1.2, WN, 50.0, 0.5).intersection(ring_), R(-26.5, -6.0, 6, 0.5)])
if __name__ == '__main__': finish(ground=30.0, power=0.74, zones={'a': (9, 8, 37, 34), 'b': (-33, 7, 34, 17)}, free=unary_union([own.buffer(1.2, join_style=2), R(-0.9, WN, WU + 0.4, 0.5)]))
