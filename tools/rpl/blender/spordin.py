"""Rapla's Sadolin sports hall from inside: its arena, the glazed way beside it and the lobby, all of them driven into. Run: <venv python> tools/rpl/blender/spordin.py

Its outside is the map's house painted by src/world/rpl/sights.js after street photographs of 2022 and 2026; what stands out from it (the canopy along the car park, the green gates
under it, the glass corner's sign, steps) is here. Both doors are the real ones off those photographs: the grey green double door that has a ramp under the canopy, and the door
beside the glass corner to the school's yard. The way along the south side behind green curtains is real too.
Its rooms are after the tourist board's photographs of them (visitestonia.com, seen on 27 Dec 2026): the great hall's pale parquet with lines in red, black and yellow, its arches of
red brown timber, the stand folded away under a gallery of green seats with the white box of the timekeepers in it, the baskets that hang from the roof on yellow frames; the gym's
dark speckled floor and its machines, the chequered floor and dark green posts of the table tennis room. Which way the great hall lies, and that the two small rooms open onto the
way beside it, is a guess: no plan was found."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

CREAM, GREEN, SEAG, OLIVE, PARQUET, PLUM, GREYF, STEEL, TEAL = 0xe9e4d8, 0x3f5e54, 0x5d7a6e, 0x74805f, 0xd3a970, 0xa4596a, 0xb9b8b4, 0x8d9296, 0x4fa58c
BEIGE, GLULAM, PINE, SEAT, WHITE_, RED, BLACK_, YEL = 0xe2d2b0, 0x93461f, 0x35524a, 0x26695a, 0xf3efe6, 0x9c1f1a, 0x35343a, 0xcfa81f
NAME = os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla.ttf')
A0, B0, Y, SIDE = (-1657.1, 2784.75), (-1684.3, 2828.3), 61.7, 65.8       # (u from the north corner along the car park's front, v out to it; the lower rooms' ceiling)
OUT = [(0, 0), (51.35, 0), (51.35, -42.1), (54.5, -49.9), (54.5, -58.0), (45.6, -58.0), (45.6, -41.7), (6.9, -41.7), (6.9, -9.6), (0, -9.6)]
begin('spordi', A0, B0, OUT, Y, SIDE, 4.4, 73.0, city='rpl'); kept(0.06); thick(0.45); i, k = kit('in'), kit('shell')
side = lambda u, v: front(u, v, H.F)
F, S, CORNER, D, BACK, LW, EW, N_, NS, NW = (side(*q) for q in ((26, 0), (51.35, -20), (53, -46), (54.5, -54), (50, -58), (45.6, -50), (26, -41.7), (6.9, -25), (3.4, -9.6), (0, -5)))
over = roof_over(6072, -1647, 2828, 80)
park = gate('the car park', F, F.at(16.2, 0), 3.3, 3.0, 'flat', far=4.6, wood=SEAG, trim=SEAG, wall=CREAM, inwall=CREAM, band=0.12, deep=0.3)
yard = gate('the school yard', D, D.at(54.5, -53.4), 3.2, 3.0, 'flat', far=3.0, wood=OLIVE, trim=OLIVE, wall=OLIVE, inwall=CREAM, band=0.12, deep=0.3)

# ---------------------------------------------------------------- the rooms: the great hall under its arches of glued timber; the way beside it with the gym and the table tennis; the lobby
U0, U1, V0, V1 = 7.35, 44.85, -0.45, -41.25; MID = (U0 + U1) / 2; VM = (V0 + V1) / 2; GAL = U0 + 5.4       # (the gallery's front)
roof = lambda u, v=0: 74.75 - 2.55 * abs(u - 26.2) / 19.0
ARENA = box(U0, V1, U1, V0); court = box(MID - 7.5, VM - 14, MID + 7.5, VM + 14); field = box(MID - 10, VM - 19.2, MID + 10, VM + 19.2)
hall(ARENA, 'lit strips', PARQUET, None, 1.7, cy=71.8); vault(ARENA, roof, 1.7, 0xdccbaa); under(over, 'the arena', ARENA, lambda u, v: roof(u))
GYM, PING, WAY, LOBBY = box(45.3, -16.6, 50.9, V0), box(45.3, -33.4, 50.9, -16.6), box(45.3, -41.9, 50.9, -33.4), Polygon([(46.05, -57.55), (54.05, -57.55), (54.05, -49.9), (51.0, -42.0), (46.05, -42.0)])
hall(GYM, 'lit render', lambda a, b: dim(0x5b5654, 0.99 + 0.02 * ((a * 3 + b * 7) % 5) / 4), WHITE_, 0.9, cy=SIDE); hall(PING, 'lit slabs', lambda a, b: (0xdcd3b8, 0x4d5557, 0x6f9076, 0xdcd3b8)[(a % 2) * 2 + b % 2] if (a // 2 + b // 2) % 3 else (0xdcd3b8, 0x6f9076, 0x4d5557, 0xdcd3b8)[(a % 2) * 2 + b % 2], WHITE_, 0.62, cy=SIDE)
hall(WAY, 'lit slabs', lambda a, b: (GREYF, 0xc2c0ba)[(a + b) % 2], CREAM, 1.2, cy=SIDE); hall(LOBBY, 'lit slabs', lambda a, b: (GREYF, 0xc2c0ba)[(a + b) % 2], CREAM, 1.2, cy=SIDE + 1.2, first=True)
for n, p, y in (('the gym', GYM, SIDE), ('the table tennis', PING, SIDE), ('the way', WAY, SIDE), ('the lobby', LOBBY, SIDE + 1.2)): under(over, n, p, y)
def line_(shape, col, w=0.06, y=0.012):
    """A painted line of the court: a band along an outline."""
    q = shape.buffer(w / 2, cap_style=2, join_style=2) if shape.geom_type == 'LineString' else shape.exterior.buffer(w / 2, join_style=2)
    tiles(i, 'lit render', q, Y + y, 2.4, col, 1)
some = lambda *q: (math.sin(sum(x * (12.9898 + 65.17 * n) for n, x in enumerate(q, 1))) * 43758.5453) % 1
def arc(u, v, ra, t0, t1, n=11): return [(u + ra * math.cos(t), v + ra * math.sin(t)) for t in np.linspace(t0, t1, n)]
for v in np.linspace(VM - 13.4, VM + 13.4, 5): line_(box(MID - 9.6, v - 2.6, MID - 3.2, v + 2.6), YEL, 0.04, 0.006); line_(box(MID + 3.2, v - 2.6, MID + 9.6, v + 2.6), YEL, 0.04, 0.006)       # (badminton, pale and thin)
line_(field, RED, 0.08, 0.016); line_(LineString([(MID - 10, VM), (MID + 10, VM)]), RED, 0.08, 0.016); line_(court, BLACK_)
for e in (-1, 1):
    v = VM + e * 14; g = VM + e * 19.2; a0 = 0 if e < 0 else math.pi; line_(LineString([(MID - 2.45, v), (MID - 2.45, v - e * 5.8), (MID + 2.45, v - e * 5.8), (MID + 2.45, v)]), BLACK_)
    line_(LineString([(MID + (6.6 if e < 0 else -6.6), v), *arc(MID, v - e * 1.58, 6.6, a0, a0 + math.pi, 17), (MID - (6.6 if e < 0 else -6.6), v)]), BLACK_); line_(LineString(arc(MID, v - e * 5.8, 1.8, a0, a0 + math.pi, 9)), BLACK_)
    line_(LineString(arc(MID + (1.5 if e < 0 else -1.5), g, 6, a0, a0 + math.pi / 2, 9) + arc(MID - (1.5 if e < 0 else -1.5), g, 6, a0 + math.pi / 2, a0 + math.pi, 9)), RED, 0.09, 0.02)
tiles(i, 'lit render', Point(MID, VM).buffer(1.8, 12), Y + 0.02, 1.2, 0x2f5fa8, 1)
for q in arc(MID, VM, 0.95, 0, 2 * math.pi, 13)[:-1]: tiles(i, 'lit render', Point(q).buffer(0.16, 2), Y + 0.028, 1.2, WHITE_, 1)

# the arches, down the walls in a bend; laths between them; the round air ducts; rows of small bright lamps
bend = ((0.2, 4.3), (0.35, 6.3), (1.0, 8.0), (2.3, 9.2), (4.6, 10.15))
for j in range(8):
    v = V0 - 2.6 - j * 5.1
    for u0, w in ((U0, 1), (U1, -1)): rib(i, [(u0 + w * a, v, Y + y) for a, y in bend] + [(26.2, v, roof(26.2) - 0.55)], 0.24, 0.85, GLULAM, 'lit wood')
    if j < 7:
        for u in (10.4, 13.6, 16.8, 20.0, 23.2, 29.2, 32.4, 35.6, 38.8, 42.0): i.bar('lit wood', (u, v, roof(u) - 0.16), (u, v - 5.1, roof(u) - 0.16), 0.1, 0.26, 0x8f4f31, 'azt')
        for u in (12.2, 18.2, 23.6, 28.8, 34.2, 40.2): strip(i, (u - 0.32, v - 2.5), (u + 0.32, v - 2.5), roof(u) - 0.85, 0.34, power=3.0); lamp(u, v - 2.5, roof(u) - 2.7, 4.9)
for u in (15.2, 37.4): i.tube('lit metal', [(u, V0 - 1.0 - 5.6 * q, roof(u) - 2.0) for q in range(8)], 0.34, 0xc3c7c8, 9)
for u0, w in ((15.2, -1), (37.4, 1)): [i.tube('lit metal', [(u0, V0 - 12 - 14 * q, roof(u0) - 2.0), (u0 + w * 5.6, V0 - 12 - 14 * q, roof(u0) - 2.6)], 0.2, 0xc3c7c8, 7) for q in range(2)]

# ---------------------------------------------------------------- the walls
hi = [Op(F.at(u, 0), 1.35, Y + 4.7, Y + 6.0, 'flat') for u in np.arange(21.8, 35.4, 1.72)] + [Op(F.at(10.0, 0), 1.7, Y + 7.1, Y + 8.4, 'flat')]
for o in hi: window(F, o, CREAM, frame=PINE, across=1, rows=1.2, out=False, inwall=BEIGE, din=0.3)
gab = lambda l, s0, s1: [(s, roof(l.p(s)[0])) for s in sorted({s0, s1, l.at(26.2, l.a[1])})]
a, b = sorted((F.at(U0, 0), F.at(U1, 0))); lining(F, [park, *hi], Y, gab(F, a, b), BEIGE, s0=a, s1=b)
a, b = sorted((EW.at(U0, 0), EW.at(U1, 0))); lining(EW, [], Y, gab(EW, a, b), BEIGE, s0=a, s1=b)
inner(Line((U0, V1), (U0, V0), (1, 0)), [], Y + 2.6, roof(U0), BEIGE)
W1 = Line((U1, V0), (U1, V1), (-1, 0)); ways_ = [Op(W1.at(0, v), 4.6, Y, Y + 3.2, 'flat') for v in (-4.2, -37.0)]
upper = [Op(W1.at(0, -5.6 - 5.1 * j), 3.4, 68.2, 69.7, 'flat') for j in range(7)]
arches(W1, 0.45, ways_, Y, roof(U1), SIDE, BEIGE, trim=PINE, band=0.14)
for o in upper: sheet(i, 'lamp', W1, o.poly(), 0xd6b7c4, 0.02, size=9, lit=True); [W1.block(i, 'lit wood', o.s - 1.7 + 0.85 * t - 0.04, o.s - 1.7 + 0.85 * t + 0.04, 0.02, 0.08, 68.2, 69.7, PINE, 'i') for t in range(5)]
band = [Op(S.at(51.35, -1.6 - 2.02 * j), 1.86, Y + 0.45, Y + 3.3, 'flat') for j in range(20)]
for j, o in enumerate(band): window(S, o, CREAM, frame=PINE, across=2, rows=2.0, out=False, inwall=CREAM, din=0.2, power=0.7)
lining(S, band, Y, SIDE, CREAM); SI = S.shifted(-0.45); SI = Line(SI.a, SI.b, (-S.n[0], -S.n[1]))
for j in (0, 1, 2, 16, 17, 19): q = band[j]; drape(i, SI, q.s - 0.95, q.s - 0.1, Y + 0.3, Y + 3.45, TEAL, 0.06)
for j in range(3, 16): q = band[j]; SI.block(i, 'lit render', q.s - 0.86, q.s + 0.86, 0.02, 0.05, Y + 2.35, Y + 3.25, 0xf2efe6, 'i')                          # (white blinds, half up)
glass = [Op(CORNER.L * (j + 0.5) / 5, CORNER.L / 5 - 0.12, Y + 0.35, Y + 4.7, 'flat') for j in range(5)]
for o in glass: window(CORNER, o, OLIVE, frame=PINE, across=1, rows=1.4, out=False, inwall=PINE, din=0.2, power=1.2)
lining(CORNER, glass, Y, SIDE + 1.2, PINE); lining(D, [yard], Y, SIDE + 1.2, CREAM); inner(Line((54.05, -57.55), (46.05, -57.55), (0, 1)), [], Y, SIDE + 1.2, 0x8fae9f); inner(Line((46.05, -57.55), (46.05, -42.0), (1, 0)), [], Y, SIDE + 1.2, CREAM)
inner(Line((50.9, V0), (45.3, V0), (0, -1)), [], Y, SIDE, 0xdfe4dd); T = Line((45.3, -42.0), (51.0, -42.0), (0, -1)); sheet(i, 'lit render', T, box(0, SIDE, 5.7, SIDE + 1.2), CREAM, size=2); tiles(i, 'lit slabs', box(45.3, -42.05, 50.95, -41.85), Y, 1.2, GREYF, 1)
inner(Line((46.05, -42.0), (45.3, -42.0), (0, 1)), [], Y, SIDE, CREAM)

# ---------------------------------------------------------------- the great hall: the stand folded away under the gallery, green seats on it, the timekeepers' white box
G0, G1 = V1 + 1.3, V0 - 1.3; W0 = Line((GAL, G0), (GAL, G1), (1, 0)); DECK = Y + 2.75; mid0 = W0.at(0, VM)
W0.sheet(i, 'lit render', 0, W0.L, Y, DECK, 0x3b3230, -0.12)
for q in range(6):
    s0, s1 = [(0.15, 6.3), (6.45, 12.6), (12.75, mid0 - 1.0), (mid0 + 1.0, W0.L - 12.75), (W0.L - 12.6, W0.L - 6.45), (W0.L - 6.3, W0.L - 0.15)][q]
    for n_ in range(10): W0.block(i, 'lit boards', s0, s1, -0.12, 0.02 * (n_ % 2), Y + 0.1 + 0.262 * n_, Y + 0.29 + 0.262 * n_, dim(0xe2bd88, 0.96 + 0.07 * some(q, n_)), 'i')
    for n_ in range(4): h = Y + 0.29 + 0.262 * (1 + int(some(q, n_, 3) * 7)); s = lerp((s0,), (s1,), 0.12 + 0.24 * n_)[0]; W0.block(i, 'lit render', s, s + 0.8, 0.0, 0.03, h, h + 0.075, 0x2e2827, 'i')
W0.sheet(i, 'lit render', mid0 - 1.0, mid0 + 1.0, Y, DECK, BEIGE, -0.1); leafdoor(i, W0, mid0, 1.5, Y, 2.15, PINE, o=-0.08, panes=1, leaves=2)
W0.block(i, 'lit render', -0.1, W0.L + 0.1, -0.3, 0.08, DECK - 0.1, DECK + 0.28, WHITE_, 'i')
for l in (Line((U0, G0), (GAL, G0), (0, -1)), Line((GAL, G1), (U0, G1), (0, 1))):                                                                       # (its two ends, stepped as the rows are)
    for n_ in range(5): a, b = sorted((l.at(GAL - 1.0 * n_ - (0 if n_ else -0.02), 0), l.at(max(U0, GAL - 1.0 * (n_ + 1) - (0.4 if n_ == 4 else 0)), 0))); l.sheet(i, 'lit render', a, b, Y, DECK + 0.42 * n_ - 0.45, BEIGE)
box_ = box(8.6, VM - 3.1, 12.3, VM + 3.1); aisles = (VM - 13.2, VM - 6.4, VM + 6.4, VM + 13.2)
for n_ in range(5):
    u1 = GAL - 1.0 * n_ - (0.28 if not n_ else 0); u0 = GAL - 1.0 * (n_ + 1) if n_ < 4 else U0; top = DECK + 0.42 * n_; i.box('lit render', u0, u1, G0, G1, top - 0.45, top, dim(0xa9a294, 0.98 + 0.04 * (n_ % 2)))
    if not n_: continue
    m = round((G1 - G0) / 0.58)
    for q in range(m):
        v = G0 + (G1 - G0) * (q + 0.5) / m
        if any(abs(v - g) < 0.7 for g in aisles) or abs(v - VM) < 3.4: continue
        c = dim(SEAT, 0.92 + 0.14 * some(q, n_)); i.box('lit render', u0 + 0.16, u0 + 0.55, v - 0.23, v + 0.23, top + 0.36, top + 0.42, c); i.box('lit render', u0 + 0.12, u0 + 0.17, v - 0.23, v + 0.23, top + 0.42, top + 0.8, c)
RL = W0.shifted(-0.12)
for s in np.arange(0.1, RL.L + 0.05, 2.02): RL.block(i, 'lit render', s - 0.025, s + 0.025, -0.05, 0.0, DECK + 0.28, DECK + 1.1, INKY)
for y in (0.55, 0.8, 1.08): i.bar('lit render', RL.P(0, -0.02, DECK + y), RL.P(RL.L, -0.02, DECK + y), 0.04, 0.04, INKY)
for s, w, t_, c, ink in ((4.6, 2.6, 'RAPLA', 0xf2efe6, 0x2c5b4c), (11.4, 2.3, 'KODUSAAL', 0x4e8b4a, 0xf4f1e6), (W0.L - 11.4, 2.3, 'RAPLA', 0x4e8b4a, 0xf4f1e6), (W0.L - 4.6, 2.6, 'KODUSAAL', 0xf2efe6, 0x2c5b4c)):
    W0.block(i, 'lit render', s - w / 2, s + w / 2, 0.02, 0.06, DECK + 0.34, DECK + 1.0, c, 'i'); letters(i, W0, s, DECK + 0.53, t_, 0.3, ink, 0.07, 'lit paint', 0.0)
for l in (Line((12.3, VM - 3.1), (12.3, VM + 3.1), (1, 0)), Line((8.6, VM - 3.1), (12.3, VM - 3.1), (0, -1)), Line((12.3, VM + 3.1), (8.6, VM + 3.1), (0, 1))): l.sheet(i, 'lit render', 0, l.L, DECK, DECK + 2.75, WHITE_)
tiles(i, 'lit render', box_, DECK + 2.75, 1.6, 0xd9d4c8, 1); PB = Line((12.3, VM - 3.1), (12.3, VM + 3.1), (1, 0))
for s in (1.75, 4.45): PB.block(i, 'lit render', s - 0.95, s + 0.95, 0.0, 0.05, DECK + 1.05, DECK + 2.15, INKY, 'i'); [PB.sheet(i, 'lit render', s + a, s + a + 0.82, DECK + 1.13, DECK + 2.07, 0x5f6f78, 0.055) for a in (-0.87, 0.05)]
post((U0 + GAL) / 2, (G0 + G1) / 2, (GAL - U0) / 2, (G1 - G0) / 2, Y + 4.6)

# goals; baskets hung from the roof on yellow frames, those of the cross courts folded up before the gallery
for e in (-1, 1):
    g = VM + e * 19.35; c = (0xf4f0e8, RED)
    for q in range(7):
        for s in (-1.54, 1.54): i.box('lit render', MID + s - 0.04, MID + s + 0.04, g - 0.04, g + 0.04, Y + q * 0.3, Y + q * 0.3 + 0.3, c[q % 2])
    for q in range(10): i.box('lit render', MID - 1.5 + q * 0.3, MID - 1.2 + q * 0.3, g - 0.04, g + 0.04, Y + 2.0, Y + 2.08, c[q % 2])
    for s in (-1.54, 1.54): i.bar('lit render', (MID + s, g, Y + 2.04), (MID + s, g + e * 0.8, Y + 1.95), 0.04, 0.04, 0xd8d4cc); i.bar('lit render', (MID + s, g + e * 0.8, Y + 1.95), (MID + s, g + e * 1.1, Y), 0.04, 0.04, 0xd8d4cc)
    for q in range(11): s = -1.5 + 0.3 * q; i.bar('lit render', (MID + s, g + e * 0.8, Y + 1.95), (MID + s, g + e * 1.1, Y), 0.012, 0.012, 0xe8e4dc)
    for q in range(6): h = 0.3 + 0.32 * q; i.bar('lit render', (MID - 1.54, g + e * (1.1 - 0.15 * h), Y + h), (MID + 1.54, g + e * (1.1 - 0.15 * h), Y + h), 0.012, 0.012, 0xe8e4dc)
    post(MID, g + e * 0.5, 1.6, 0.6, Y + 2.1)
def basket(u, v, way, up, far):
    """A basket on a folding frame of yellow bars: way, where it looks; up, the roof over its hinge, far metres behind it."""
    a, b = way; l = Line((u - b * 0.9, v + a * 0.9), (u + b * 0.9, v - a * 0.9), way); l.block(i, 'lit render', 0, 1.8, -0.04, 0.0, Y + 2.9, Y + 3.95, 0xdfe6e6, ''); y0 = Y + 3.7
    for s0, s1, h0, h1, o in ((0.6, 1.2, 0.15, 0.6, 0.0),): [l.block(i, 'lit render', p, q, o, o + 0.012, Y + 2.9 + r0, Y + 2.9 + r1, WHITE_, 'i') for p, q, r0, r1 in ((s0, s1, h1 - 0.05, h1), (s0, s1, h0, h0 + 0.05), (s0, s0 + 0.05, h0, h1), (s1 - 0.05, s1, h0, h1))]
    l.block(i, 'lit render', -0.02, 1.82, -0.05, 0.02, Y + 2.84, Y + 2.92, 0xc8503a)
    hp = lambda t, ra, y: (*l.p(0.9 + ra * math.cos(t), 0.38 + ra * math.sin(t)), y)
    for q in range(10): t0, t1 = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10; i.bar('lit render', hp(t0, 0.23, Y + 3.05), hp(t1, 0.23, Y + 3.05), 0.025, 0.025, 0xd0673f); i.bar('lit render', hp(t0, 0.23, Y + 3.04), hp(t0, 0.14, Y + 2.6), 0.012, 0.012, 0xf4f0e8)
    top = up - 1.0; c = 0xe4d596; P = lambda s, o, y: l.P(0.9 + s, -o, y)
    for s in (-0.75, 0.75):
        i.bar('lit render', P(s, 0.05, y0), P(s, far, top), 0.08, 0.08, c); i.bar('lit render', P(s, 0.05, y0 - 0.6), P(s, 0.9, y0 + (top - y0) * 0.9 / far), 0.05, 0.05, c); i.bar('lit render', P(s, 0.1, y0), P(s, 0.1, up - 0.5), 0.06, 0.06, c)
        for q in range(4): t0, t1 = q / 4, (q + 0.5) / 4; i.bar('lit render', P(s, far * t0 + 0.05, y0 + (top - y0) * t0), P(s, 0.1, y0 + (up - 0.5 - y0) * t1), 0.04, 0.04, c)
    for t in (0.3, 0.65, 0.98): i.bar('lit render', P(-0.75, far * t, y0 + (top - y0) * t), P(0.75, far * t, y0 + (top - y0) * t), 0.05, 0.05, c)
for e in (-1, 1): basket(MID, VM + e * 12.8, (0, -e), roof(MID), 4.4)
for v in (VM - 9.4, VM + 9.4): basket(GAL + 1.1, v, (1, 0), roof(GAL), 0.9)

# the far end: the board, RAPLA in the town's own letters, wall bars, wooden doors; the near one: doors, banners
E_ = Line(EW.p(0, -0.45), EW.p(EW.L, -0.45), (0, 1)); m = E_.at(MID, V1); FI = back(F, 0.45)
E_.block(i, 'lit render', m - 2.6, m + 2.6, 0.02, 0.24, Y + 6.2, Y + 8.6, 0x2f3238, 'i')
for t, s, y, h, c in (('78', m - 1.75, Y + 7.2, 0.95, 0xffc27a), ('74', m + 1.75, Y + 7.2, 0.95, 0xffc27a), ('02:14', m, Y + 7.6, 0.55, 0xff9a86), ('4', m, Y + 6.75, 0.42, 0xbfe3c4)): letters(i, E_, s, y, t, h, c, 0.26, 'lamp', 0)
letters(i, E_, m - 10.5, Y + 5.0, 'RAPLA', 1.6, PINE, 0.04, 'lit paint', 0.04, font=NAME)
for u, w, c, n_ in ((15.4, 1.1, 0xb8824c, 1), (19.0, 2.0, PINE, 2), (40.2, 1.1, 0xb8824c, 1)): leafdoor(i, E_, E_.at(u, V1), w, Y, 2.15, c, leaves=n_, panels=1)
for u0 in (31.0, 34.2, 37.0):
    for y in np.arange(Y + 0.3, Y + 2.7, 0.24): E_.block(i, 'lit wood', E_.at(u0, V1) - 0.95, E_.at(u0, V1) + 0.95, 0.12, 0.16, y, y + 0.05, 0xd0a878, 'i')
    for d in (-0.98, 0.0, 0.98): E_.block(i, 'lit wood', E_.at(u0, V1) + d - 0.03, E_.at(u0, V1) + d + 0.03, 0.02, 0.18, Y, Y + 2.8, 0xb98f60, 'i')
for u in (20.4, 42.6): leafdoor(i, FI, FI.at(u, V0), 1.05, Y, 2.15, 0xb8824c, panels=1)
def banner(l, s, y, w, h, col, t_, th, ink, glow=None):
    l.block(i, 'lit render', s - w / 2, s + w / 2, 0.03, 0.07, y, y + h, col, 'i')
    if glow: panel(i, l, s, y + h * 0.34, w * 0.9, h * 0.58, col, INKY, 0.0, 'flat', glow)
    letters(i, l, s, y + h * 0.1, t_, th, ink, 0.09, 'lit paint', 0.0)
haze = lambda s, y: mixed(0x1f2c3c, 0x7fa3c4, max(0.0, 1 - math.hypot(s - 0.55, (y - 0.5) * 0.8) * 2.2))
banner(FI, FI.at(38.6, V0), Y + 5.4, 3.2, 2.2, 0x1f2c3c, 'KOOS EDASI', 0.34, WHITE_, haze); banner(FI, FI.at(38.6, V0), Y + 3.6, 2.8, 1.1, INKY, 'RAPLA', 0.62, WHITE_)
for q, c in enumerate((0x2c5b4c, 0xb3372f, 0xd9b34a, 0x2f5fa8, 0xe9e4d8, 0x2c5b4c)): v = -5.6 - 5.1 * q; s = W1.at(0, v); W1.block(i, 'lit render', s - 0.55, s + 0.55, 0.03, 0.06, Y + 4.1, Y + 6.3, c, 'i'); W1.block(i, 'lit render', s - 0.55, s + 0.55, 0.06, 0.07, Y + 4.7, Y + 4.8, 0xf4ead8, 'i')
for v in (-14.0, -20.6, -27.2): l = Line((U1 - 0.5, v + 1.9), (U1 - 0.5, v - 1.9), (-1, 0)); l.block(i, 'lit boards', 0, 3.8, -0.16, 0.16, Y + 0.38, Y + 0.44, 0xe2bd88); [l.block(i, 'lit render', a, a + 0.06, -0.14, 0.14, Y, Y + 0.38, INKY) for a in (0.3, 1.9, 3.44)]; post(U1 - 0.5, v, 0.22, 1.9, Y + 0.6)

# ---------------------------------------------------------------- the lobby and the way: a desk, a case of cups, benches, tables to sit at; pictures of teams without faces: shirts
m = Line((46.75, -56.3), (46.75, -53.6), (1, 0)); counter(i, m, 0, m.L, GREEN, 0xd9c6a4, solid=True); strip(i, (47.4, -56), (47.4, -50), SIDE + 0.9, 0.12); strip(i, (50.6, -56.5), (50.6, -44), SIDE + 1.16, 0.14, power=1.6)
case(i, 49.4, -57.0, (1, 0), 3.4, 0.6); [i.lathe('lit render', 48.1 + 0.62 * q, -57.0, [(0.1, Y + 0.88), (0.03, Y + 0.95), (0.03, Y + 1.05), (0.12, Y + 1.15), (0.14, Y + 1.32 + 0.06 * (q % 3))], (0xd9b566, 0xc9c9cc, 0xc08a5a)[q % 3], 7, cap=False) for q in range(5)]
letters(i, Line((46.05, -57.55), (46.05, -42.0), (1, 0)), 15.55 / 2 - 1.0, Y + 2.7, 'SPORDIHOONE', 0.5, GREEN, 0.05, 'lit paint', 0.05)
WI = Line((45.3, V1), (45.3, V0), (1, 0))                               # the gym along the inner wall: a mirror, weight towers before it, benches; running belts that look out of the windows
gm = [WI.at(0, v) for v in (-11.4, -6.9)]; WI.block(i, 'lit render', gm[0], gm[1], 0.0, 0.03, Y + 0.5, Y + 2.5, 0x8c9698, 'i')
for q in range(6): a = gm[0] + 0.05 + q * (gm[1] - gm[0] - 0.05) / 6; sheet(i, 'lit render', WI, box(a, Y + 0.55, a + (gm[1] - gm[0]) / 6 - 0.05, Y + 2.45), lambda u, v, y: mixed(0x76716c, 0xdfe7e6, max(0.0, min(1.0, (y - Y - 0.6) / 1.7))), 0.035, size=0.7)
def tower(u, v):
    """A weight tower: a bent tube over black plates, a seat before it, an arm on each side."""
    i.tube('lit metal', [(u, v - 0.3, Y), (u, v - 0.3, Y + 1.75), (u, v - 0.16, Y + 2.05), (u, v + 0.16, Y + 2.05), (u, v + 0.3, Y + 1.75), (u, v + 0.3, Y)], 0.05, 0xb4b7b9, 6)
    for q in range(8): i.box('lit render', u - 0.1, u + 0.1, v - 0.2, v + 0.2, Y + 0.16 + 0.1 * q, Y + 0.245 + 0.1 * q, INKY)
    i.box('lit render', u + 0.62, u + 1.02, v - 0.17, v + 0.17, Y + 0.45, Y + 0.54, INKY); i.bar('lit render', (u + 0.55, v, Y + 0.55), (u + 0.36, v, Y + 1.3), 0.34, 0.08, INKY); i.bar('lit metal', (u + 0.05, v, Y + 0.08), (u + 1.2, v, Y + 0.08), 0.09, 0.08, 0xb4b7b9); i.bar('lit metal', (u + 0.82, v, Y + 0.08), (u + 0.82, v, Y + 0.45), 0.07, 0.07, 0xb4b7b9)
    for e in (-1, 1): i.tube('lit metal', [(u + 0.1, v + e * 0.2, Y + 1.8), (u + 0.35, v + e * 0.5, Y + 1.7), (u + 0.62, v + e * 0.48, Y + 1.25)], 0.032, 0xb4b7b9, 5); i.bar('lit render', (u + 0.62, v + e * 0.48, Y + 1.25), (u + 0.62, v + e * 0.48, Y + 1.05), 0.06, 0.06, INKY)
    i.lathe('lit render', u + 0.12, v + 0.36, [(0.045, Y + 0.7), (0.05, Y + 0.76), (0.0, Y + 0.8)], 0xe0a23a, 6, cap=False); post(u + 0.5, v, 0.7, 0.5, Y + 2.0)
def belt(u, v):
    i.box('lit render', u, u + 1.75, v - 0.4, v + 0.4, Y + 0.05, Y + 0.2, 0x3a3b3e); tiles(i, 'lit render', box(u + 0.08, v - 0.26, u + 1.45, v + 0.26), Y + 0.205, 0.7, 0x232326, 1)
    for e in (-1, 1): i.bar('lit render', (u + 1.62, v + e * 0.36, Y + 0.15), (u + 1.4, v + e * 0.36, Y + 1.25), 0.1, 0.07, 0x2f3134); i.bar('lit render', (u + 1.42, v + e * 0.36, Y + 1.12), (u + 0.75, v + e * 0.36, Y + 1.0), 0.06, 0.05, 0x9ea2a5)
    i.bar('lit render', (u + 1.38, v - 0.4, Y + 1.24), (u + 1.38, v + 0.4, Y + 1.24), 0.3, 0.08, 0x2f3134); i.bar('lit render', (u + 1.5, v, Y + 1.3), (u + 1.62, v, Y + 1.68), 0.5, 0.03, 0x4a5a68); post(u + 0.9, v, 0.9, 0.42, Y + 1.3)
for v in (-7.7, -9.15, -10.6): tower(45.75, v)
for v in (-12.2, -13.3, -14.4, -15.5): belt(45.5, v)
def pingpong(u, v):
    """A folding table: dark blue with white lines, a net, black legs on wheels."""
    top = Y + 0.76; i.box('lit render', u - 0.76, u + 0.76, v - 1.37, v + 1.37, top - 0.05, top, 0x2c4a7c); line_(box(u - 0.74, v - 1.35, u + 0.74, v + 1.35), WHITE_, 0.03, 0.765); line_(LineString([(u, v - 1.35), (u, v + 1.35)]), WHITE_, 0.015, 0.765)
    i.box('lit render', u - 0.88, u + 0.88, v - 0.012, v + 0.012, top, top + 0.15, 0x3a3d44); i.box('lit render', u - 0.88, u + 0.88, v - 0.016, v + 0.016, top + 0.14, top + 0.165, WHITE_)
    for a in (-0.62, 0.62):
        for b in (-1.05, -0.2, 0.2, 1.05): i.box('lit render', u + a - 0.04, u + a + 0.04, v + b - 0.03, v + b + 0.03, Y, top - 0.05, INKY)
        i.box('lit render', u + a - 0.02, u + a + 0.02, v - 1.05, v + 1.05, Y + 0.3, Y + 0.35, STEEL)
    post(u, v, 0.76, 1.37, Y + 0.8)
for v in (-19.4, -24.6, -29.8): pingpong(46.7, v)
for v in (-22.0, -27.2, -32.2): column(i, 47.7, v, 0.13, PINE); post(47.7, v, 0.16, 0.16, SIDE)
for v in (-22.0, -27.2): l = Line((45.62, v - 0.9), (45.62, v + 0.9), (1, 0)); l.block(i, 'lit boards', 0, 1.8, -0.2, 0.22, Y + 0.4, Y + 0.46, 0xe2bd88); [l.block(i, 'lit render', a, a + 0.05, -0.15, 0.17, Y, Y + 0.4, INKY) for a in (0.15, 1.6)]
leafdoor(i, WI, WI.at(0, -32.6), 0.95, Y, 2.1, 0xb8824c, panels=1); leafdoor(i, WI, WI.at(0, -17.4), 0.95, Y, 2.1, 0xb8824c, panels=1)
for v in (-2.4, -5.4, -8.4, -11.4, -14.4, -18.4, -21.4, -24.4, -27.4, -30.4, -35.4, -38.4): strip(i, (47.6, v), (48.7, v), SIDE - 0.05, 0.5, power=1.7)
plant(i, 53.2, -57.0, 1.7); sofa(i, 52.6, -47.6, (0.374, 0.927), 2.2, PLUM)

# ---------------------------------------------------------------- outside: the canopy along the car park on its white posts, the green gates that stand at its edge, the ramp; the glass corner's sign, the steps
EAVE, BACKY = Y + 2.95, Y + 3.95; C0, C1, OUT_ = -0.4, 45.4, 3.1; low = 60.9
slope = lambda u, v: BACKY + (EAVE - BACKY) * v / OUT_
for j in range(23):
    a, b = C0 + (C1 - C0) * j / 23, C0 + (C1 - C0) * (j + 1) / 23
    k.face('concrete', [(a, slope(0, 0.02), 0.02), (a, slope(0, OUT_), OUT_), (b, slope(0, OUT_), OUT_), (b, slope(0, 0.02), 0.02)], dim(0x54746a, 0.94 + 0.08 * (j % 2)), (0, 1, 0.3)); k.face('concrete', [(a, slope(0, 0.02) - 0.12, 0.02), (b, slope(0, 0.02) - 0.12, 0.02), (b, slope(0, OUT_) - 0.12, OUT_), (a, slope(0, OUT_) - 0.12, OUT_)], 0xcfcabd, (0, -1, 0))
    k.bar('concrete', (a, 0.02, slope(0, 0.02) + 0.03), (a, OUT_, slope(0, OUT_) + 0.03), 0.04, 0.06, 0x4a675e)
k.box('concrete', C0, C1, OUT_ - 0.02, OUT_ + 0.05, EAVE - 0.24, EAVE + 0.06, GREEN); k.box('concrete', C0, C1, OUT_ - 0.3, OUT_ - 0.14, EAVE - 0.34, EAVE - 0.14, 0xe9e4d8)
posts_ = [0.0, 5.0, 10.0, 13.6, 18.9]
for u in posts_: k.box('concrete', u - 0.07, u + 0.07, OUT_ - 0.3, OUT_ - 0.16, low, EAVE - 0.3, 0xefece4); post(u, OUT_ - 0.23, 0.12, 0.12, EAVE)
for q in range(3):
    a, b = 19.2 + 5.53 * q, 19.2 + 5.53 * (q + 1); k.box('concrete', a + 0.02, b - 0.02, OUT_ - 0.25, OUT_ - 0.1 - 0.06 * (q % 2), low, EAVE - 0.3, 0x4c6e62)
    for t in range(1, 11): k.box('concrete', a + 0.5 * t, a + 0.5 * t + 0.03, OUT_ - 0.1, OUT_ - 0.07, low, EAVE - 0.35, 0x416055)
    post((a + b) / 2, OUT_ - 0.2, 2.77, 0.14, EAVE)
for u in (19.2, 35.8): k.box('concrete', u - 0.08, u + 0.08, 0.0, OUT_ - 0.1, low, EAVE - 0.3, CREAM); post(u, OUT_ / 2, 0.12, OUT_ / 2, EAVE)
for q in range(3): k.box('flags', -0.3 + 0.03 * q, 14.0 - 0.03 * q, 0.0, OUT_ + 0.6 - 0.35 * q, low, Y - 0.32 + 0.16 * q, dim(0xa9a69e, 0.95 + 0.04 * q))         # (the steps up to the platform before the small doors)
post(6.85, OUT_ / 2 + 0.1, 7.15, OUT_ / 2 + 0.1, Y)
k.box('concrete', 36.2, 45.0, 0.0, 0.05, low, low + 0.1, 0xa9a69e)
sg = CORNER; mid_ = sg.L / 2
for s0, s1, y0, y1 in ((0.7, sg.L - 0.7, Y + 3.0, Y + 3.12), (0.7, sg.L - 0.7, Y + 5.5, Y + 5.62), (0.7, 0.82, Y + 3.0, Y + 5.6), (sg.L - 0.82, sg.L - 0.7, Y + 3.0, Y + 5.6)): sg.block(k, 'concrete', s0, s1, 0.12, 0.3, y0, y1, 0xeceae4)
letters(k, sg, mid_, Y + 4.25, 'Sadolin', 1.0, 0xf6f5f0, 0.22, 'paint', 0.12); letters(k, sg, mid_, Y + 3.42, 'SPORDIHOONE', 0.52, 0xf6f5f0, 0.22, 'paint', 0.1)
for q in range(3):
    for a, b in ((-51.3, -51.75), (-55.1, -57.4)): v0, v1 = sorted((a, b)); k.box('flags', 54.5, 56.2 - 0.38 * q, v0, v1, low, Y - 0.32 + 0.15 * q, 0x9d9b95); post(55.3, (a + b) / 2, 0.8, abs(a - b) / 2, Y) if not q else None
solid(6.0); wall((U0 - 0.05, V0), (U0 - 0.05, V1), (1, 0), Y + 8)
for q, y, k, b in ((LOBBY, SIDE + 1.2, 0.6, 4), (WAY, SIDE, 0.5, 5), (PING, SIDE, 0.5, 5), (ARENA, 71.8, 0.75, 3)): shine(q.bounds, y, k=k, blur=b)      # (the arena's floor is varnished: every lamp stands in it)
H.bright, H.open = 0.55, True      # (the low evening sun comes in at the windows)
finish(free=unary_union([H.poly.buffer(0.5, join_style=2), box(-0.8, -1, 52, 3.6)]), power=1.2)
