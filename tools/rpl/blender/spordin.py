"""Rapla's Sadolin sports hall from inside: its arena, the glazed way beside it and the lobby, all of them driven into. Run: <venv python> tools/rpl/blender/spordin.py

Its outside is the map's house painted by src/world/rpl/sights.js after street photographs of 2022 and 2026; what stands out from it (the canopy along the car park, the green gates
under it, the glass corner's sign, steps) is here. Both doors are the real ones off those photographs: the grey green double door that has a ramp under the canopy, and the door
beside the glass corner to the school's yard. The way along the south side behind green curtains is real too, and that the hall holds one court with stands for some 950.
No plan was found: how the court lies, the stands, the lobby and all furniture are made up."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

CREAM, GREEN, SEAG, OLIVE, PARQUET, PLUM, GREYF, STEEL, TEAL = 0xe9e4d8, 0x3f5e54, 0x5d7a6e, 0x74805f, 0xcfa069, 0xa4596a, 0xb9b8b4, 0x8d9296, 0x4fa58c
NAME = os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla.ttf')
A0, B0, Y, SIDE = (-1657.1, 2784.75), (-1684.3, 2828.3), 61.7, 65.8       # (u from the north corner along the car park's front, v out to it; the lower rooms' ceiling)
OUT = [(0, 0), (51.35, 0), (51.35, -42.1), (54.5, -49.9), (54.5, -58.0), (45.6, -58.0), (45.6, -41.7), (6.9, -41.7), (6.9, -9.6), (0, -9.6)]
begin('spordi', A0, B0, OUT, Y, SIDE, 4.4, 73.0, city='rpl'); kept(0.06); thick(0.45); i, k = kit('in'), kit('shell')
side = lambda u, v: front(u, v, H.F)
F, S, CORNER, D, BACK, LW, EW, N_, NS, NW = (side(*q) for q in ((26, 0), (51.35, -20), (53, -46), (54.5, -54), (50, -58), (45.6, -50), (26, -41.7), (6.9, -25), (3.4, -9.6), (0, -5)))
over = roof_over(6072, -1647, 2828, 80)
park = gate('the car park', F, F.at(16.2, 0), 3.3, 3.0, 'flat', far=4.6, wood=SEAG, trim=SEAG, wall=CREAM, inwall=CREAM, band=0.12, deep=0.3)
yard = gate('the school yard', D, D.at(54.5, -53.4), 3.2, 3.0, 'flat', far=3.0, wood=OLIVE, trim=OLIVE, wall=OLIVE, inwall=CREAM, band=0.12, deep=0.3)

# ---------------------------------------------------------------- the rooms: the arena under its pitched roof on beams of glued timber; the way beside it; the lobby
U0, U1, V0, V1 = 7.35, 44.85, -0.45, -41.25; MID = (U0 + U1) / 2; VM = (V0 + V1) / 2
roof = lambda u, v=0: 74.75 - 2.55 * abs(u - 26.2) / 19.0
ARENA = box(U0, V1, U1, V0); court = box(MID - 7.5, VM - 14, MID + 7.5, VM + 14); field = box(MID - 10, VM - 19.2, MID + 10, VM + 19.2)
def boards(u, v):
    p = Point(u, v); c = PARQUET if not court.contains(p) else 0xd9ae78
    return dim(c, 0.96 + 0.07 * ((int(u * 3) * 7 + int(v / 1.7) * 3) % 5) / 4)
hall(ARENA, 'lit boards', PARQUET, None, 1.7, cy=71.8); vault(ARENA, roof, 1.7, 0xe3dccd); under(over, 'the arena', ARENA, lambda u, v: roof(u))
WAY, LOBBY = box(45.3, -41.9, 50.9, V0), Polygon([(46.05, -57.55), (54.05, -57.55), (54.05, -49.9), (51.0, -42.0), (46.05, -42.0)]); STORE = box(0.45, -9.15, 6.9, V0)
hall(WAY, 'lit slabs', lambda a, b: (GREYF, 0xc2c0ba)[(a + b) % 2], CREAM, 1.2, cy=SIDE); hall(LOBBY, 'lit slabs', lambda a, b: (GREYF, 0xc2c0ba)[(a + b) % 2], CREAM, 1.2, cy=SIDE + 1.2, first=True)
for n, p, y in (('the way', WAY, SIDE), ('the lobby', LOBBY, SIDE + 1.2)): under(over, n, p, y)
def line_(shape, col, w=0.06, y=0.012):
    """A painted line of the court: a band along an outline."""
    q = shape.buffer(w / 2, cap_style=2, join_style=2) if shape.geom_type == 'LineString' else shape.exterior.buffer(w / 2, join_style=2)
    tiles(i, 'lit render', q, Y + y, 2.4, col, 1)
WHITE_, BLUE, RED = 0xf6f2ea, 0x5b7fa6, 0xb35a52
line_(field, BLUE, 0.07); line_(LineString([(MID - 10, VM), (MID + 10, VM)]), BLUE, 0.07); line_(court, WHITE_); line_(LineString([(MID - 7.5, VM), (MID + 7.5, VM)]), WHITE_, 0.06, 0.016); line_(Point(MID, VM).buffer(1.8, 12), WHITE_)
for e in (-1, 1):
    v = VM + e * 14; line_(LineString([(MID - 2.45, v), (MID - 2.45, v - e * 5.8), (MID + 2.45, v - e * 5.8), (MID + 2.45, v)]), WHITE_); arc_ = [(MID + 6.6 * math.cos(t), v - e * (1.58 + 6.6 * math.sin(t))) for t in np.linspace(0, math.pi, 17)]
    line_(LineString([(MID + 6.6, v), *arc_, (MID - 6.6, v)]), WHITE_); g = VM + e * 19.2; line_(LineString([(MID + 1.5 + 6 * math.cos(t), g - e * 6 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)] + [(MID - 1.5 - 6 * math.cos(t), g - e * 6 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 9)]), RED, 0.07)
tiles(i, 'lit render', Point(MID, VM).buffer(1.74, 12), Y + 0.01, 1.2, TEAL, 1)
for j in range(8):                                                      # the beams, a rail of lamps between two of them
    v = V0 - 2.6 - j * 5.1
    for a, b in ((U0, 26.2), (26.2, U1)): i.bar('lit wood', (a, v, roof(a) - 0.55), (b, v, roof(b) - 0.55), 0.26, 1.0, 0xc79a63, 'az')
    if j < 7:
        for u in (13.5, 22.0, 30.4, 38.9): strip(i, (u, v - 1.2), (u, v - 3.9), roof(u) - 0.55, 0.3, power=5.0)

# ---------------------------------------------------------------- the walls
hi = [Op(F.at(u, 0), 1.35, Y + 4.7, Y + 6.0, 'flat') for u in np.arange(21.8, 35.4, 1.72)] + [Op(F.at(10.0, 0), 1.7, Y + 4.4, Y + 5.6, 'flat'), Op(F.at(10.0, 0), 1.7, Y + 7.1, Y + 8.4, 'flat')]
for o in hi: window(F, o, CREAM, frame=OLIVE, across=1, rows=1.2, out=False, inwall=CREAM, din=0.3)
gab = lambda l, s0, s1: [(s, roof(l.p(s)[0])) for s in sorted({s0, s1, l.at(26.2, l.a[1])})]
a, b = sorted((F.at(U0, 0), F.at(U1, 0))); PAD = (2.0, 0x7e9a8e); lining(F, [park, *hi], Y, gab(F, a, b), CREAM, s0=a, s1=b, dado=PAD)
a, b = sorted((EW.at(U0, 0), EW.at(U1, 0))); lining(EW, [], Y, gab(EW, a, b), CREAM, s0=a, s1=b, dado=PAD)
inner(Line((U0, V1), (U0, V0), (1, 0)), [], Y, roof(U0), CREAM, dado=PAD)
W1 = Line((U1, V0), (U1, V1), (-1, 0)); ways_ = [Op(W1.at(0, v), 4.6, Y, Y + 3.2, 'flat') for v in (-4.2, -37.0)]
upper = [Op(W1.at(0, -9.5 - 5.6 * j), 3.4, 68.2, 69.7, 'flat') for j in range(5)]
arches(W1, 0.45, ways_, Y, roof(U1), SIDE, CREAM, trim=GREEN, band=0.14)
for o in upper: sheet(i, 'lamp', W1, o.poly(), 0xd6b7c4, 0.02, size=9, lit=True); [W1.block(i, 'lit wood', o.s - 1.7 + 0.85 * t - 0.04, o.s - 1.7 + 0.85 * t + 0.04, 0.02, 0.08, 68.2, 69.7, OLIVE, 'i') for t in range(5)]
band = [Op(S.at(51.35, -1.6 - 2.02 * j), 1.86, Y + 0.45, Y + 3.3, 'flat') for j in range(20)]
for j, o in enumerate(band): window(S, o, CREAM, frame=OLIVE, across=2, rows=2.0, out=False, inwall=CREAM, din=0.2, power=0.7)
lining(S, band, Y, SIDE, CREAM); SI = S.shifted(-0.45); SI = Line(SI.a, SI.b, (-S.n[0], -S.n[1]))
for j in (1, 2, 5, 6, 9, 12, 13, 17): q = band[j]; drape(i, SI, q.s - 0.95, q.s - 0.1, Y + 0.3, Y + 3.45, TEAL, 0.06)
glass = [Op(CORNER.L * (j + 0.5) / 5, CORNER.L / 5 - 0.12, Y + 0.35, Y + 4.7, 'flat') for j in range(5)]
for o in glass: window(CORNER, o, OLIVE, frame=OLIVE, across=1, rows=1.4, out=False, inwall=OLIVE, din=0.2, power=1.2)
lining(CORNER, glass, Y, SIDE + 1.2, OLIVE); lining(D, [yard], Y, SIDE + 1.2, CREAM); inner(Line((54.05, -57.55), (46.05, -57.55), (0, 1)), [], Y, SIDE + 1.2, 0x8fae9f); inner(Line((46.05, -57.55), (46.05, -42.0), (1, 0)), [], Y, SIDE + 1.2, CREAM)
inner(Line((50.9, V0), (45.3, V0), (0, -1)), [], Y, SIDE, 0x8fae9f); T = Line((45.3, -42.0), (51.0, -42.0), (0, -1)); sheet(i, 'lit render', T, box(0, SIDE, 5.7, SIDE + 1.2), CREAM, size=2); tiles(i, 'lit slabs', box(45.3, -42.05, 50.95, -41.85), Y, 1.2, GREYF, 1)
inner(Line((46.05, -42.0), (45.3, -42.0), (0, 1)), [], Y, SIDE, CREAM)

# ---------------------------------------------------------------- the stands, both long sides; goals, baskets, the board
def stand(u0, way, n, v0, v1, cols, gaps=()):
    """Benches drawn out from a long wall: steps of 0.36 m and 0.8 m, seats on them, stairs between their blocks."""
    d = 0.82
    for j in range(n):
        a = u0 + way * d * (n - j - 1); b = a + way * d; top = Y + 0.38 * (j + 1); lo, hi_ = sorted((a, b)); i.box('lit boards', lo, hi_, v0, v1, Y, top, dim(0x9a938a, 0.95 + 0.05 * (j % 2)))
        m = round((v1 - v0) / 0.62)
        for q in range(m):
            v = v0 + (v1 - v0) * (q + 0.5) / m
            if q % 12 == 11 or any(abs(v - g) < 0.9 for g in gaps): continue
            i.box('lit render', a + way * 0.12 if way > 0 else a - 0.5, a + 0.5 if way > 0 else a - way * -0.12, v - 0.24, v + 0.24, top, top + 0.1, cols[(q // 12 + j // 3) % len(cols)])
            s = a + way * 0.12; i.box('lit render', min(s, s - way * 0.06), max(s, s - way * 0.06), v - 0.24, v + 0.24, top + 0.08, top + 0.4, cols[(q // 12 + j // 3) % len(cols)])
    lo, hi_ = sorted((u0, u0 + way * d * n)); post((lo + hi_) / 2, (v0 + v1) / 2, (hi_ - lo) / 2, (v1 - v0) / 2, Y + 0.38 * n + 0.5)
stand(U0 + 0.05, 1, 7, V1 + 1.2, V0 - 1.2, (TEAL, 0x4a6d86, 0xd7d2c6)); stand(U1 - 0.05, -1, 4, -33.8, -7.6, (0xd7d2c6, TEAL))
for e in (-1, 1):
    g = VM + e * 19.35; c = (0xf4f0e8, 0xb35a52)
    for q in range(7):
        for s in (-1.54, 1.54): i.box('lit render', MID + s - 0.04, MID + s + 0.04, g - 0.04, g + 0.04, Y + q * 0.3, Y + q * 0.3 + 0.3, c[q % 2])
    for q in range(10): i.box('lit render', MID - 1.5 + q * 0.3, MID - 1.2 + q * 0.3, g - 0.04, g + 0.04, Y + 2.0, Y + 2.08, c[q % 2])
    for s in (-1.54, 1.54): i.bar('lit render', (MID + s, g, Y + 2.04), (MID + s, g + e * 0.8, Y + 1.95), 0.04, 0.04, 0xd8d4cc); i.bar('lit render', (MID + s, g + e * 0.8, Y + 1.95), (MID + s, g + e * 1.1, Y), 0.04, 0.04, 0xd8d4cc)
    for q in range(11): s = -1.5 + 0.3 * q; i.bar('lit render', (MID + s, g + e * 0.8, Y + 1.95), (MID + s, g + e * 1.1, Y), 0.012, 0.012, 0xe8e4dc)
    for q in range(6): h = 0.3 + 0.32 * q; i.bar('lit render', (MID - 1.54, g + e * (1.1 - 0.15 * h), Y + h), (MID + 1.54, g + e * (1.1 - 0.15 * h), Y + h), 0.012, 0.012, 0xe8e4dc)
    post(MID, g + e * 0.5, 1.6, 0.6, Y + 2.1)
    bv = VM + e * 12.8; bl = Line((MID - 0.9, bv), (MID + 0.9, bv), (0, -e)); bl.block(i, 'lit render', 0, 1.8, -0.05, 0.0, Y + 2.9, Y + 3.95, 0xf2efe8, ''); bl.block(i, 'lit render', 0.6, 1.2, 0.0, 0.012, Y + 3.05, Y + 3.5, RED, 'i'); bl.block(i, 'lit render', 0.65, 1.15, 0.012, 0.02, Y + 3.1, Y + 3.45, 0xf2efe8, 'i')
    for q in range(10): t0, t1 = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10; hp = lambda t, r, y: (MID + r * math.cos(t), bv - e * (0.38 + r * math.sin(t)), y); i.bar('lit render', hp(t0, 0.23, Y + 3.05), hp(t1, 0.23, Y + 3.05), 0.025, 0.025, 0xd0673f); i.bar('lit render', hp(t0, 0.23, Y + 3.04), hp(t0, 0.14, Y + 2.6), 0.012, 0.012, 0xf4f0e8)
    for s in (-0.8, 0.8): i.bar('lit render', (MID + s, bv + e * 0.06, Y + 3.8), (MID + s, bv + e * 4.2, roof(MID + s) - 1.1), 0.09, 0.09, STEEL)
E_ = Line(EW.p(0, -0.45), EW.p(EW.L, -0.45), (0, 1)); m = E_.at(MID, V1)                 # (the far end's wall: the board, RAPLA over the pads)
E_.block(i, 'lit render', m - 2.6, m + 2.6, 0.02, 0.24, Y + 6.2, Y + 8.6, 0x2f3238, 'i')
for t, s, y, h, c in (('78', m - 1.75, Y + 7.2, 0.95, 0xffc27a), ('74', m + 1.75, Y + 7.2, 0.95, 0xffc27a), ('02:14', m, Y + 7.6, 0.55, 0xff9a86), ('4', m, Y + 6.75, 0.42, 0xbfe3c4)): letters(i, E_, s, y, t, h, c, 0.26, 'lamp', 0)
letters(i, E_, m - 11.5, Y + 4.6, 'RAPLA', 1.6, GREEN, 0.04, 'lit paint', 0.04, font=NAME); letters(i, E_, m + 11.5, Y + 4.6, 'RAPLA', 1.6, GREEN, 0.04, 'lit paint', 0.04, font=NAME)
for q, c in enumerate((TEAL, 0xd98a72, 0xe0bd84, 0x7d93b0, 0xd7d2c6, TEAL, 0xd98a72, 0x7d93b0)): v = -6.0 - q * 4.2; w = Line((U0, V1), (U0, V0), (1, 0)); s = w.at(U0, v); w.block(i, 'lit render', s - 0.7, s + 0.7, 0.04, 0.07, 66.6, 69.6, c, 'i'); w.block(i, 'lit render', s - 0.7, s + 0.7, 0.07, 0.08, 67.2, 67.35, 0xf4ead8, 'i')
for u0 in (31.0, 34.2, 37.4):                                             # wall bars at the end by the lobby
    for y in np.arange(Y + 0.3, Y + 2.7, 0.24): E_.block(i, 'lit wood', E_.at(u0, V1) - 0.95, E_.at(u0, V1) + 0.95, 0.12, 0.16, y, y + 0.05, 0xd0a878, 'i')
    for d in (-0.98, 0.0, 0.98): E_.block(i, 'lit wood', E_.at(u0, V1) + d - 0.03, E_.at(u0, V1) + d + 0.03, 0.02, 0.18, Y, Y + 2.8, 0xb98f60, 'i')

# ---------------------------------------------------------------- the lobby and the way: a desk, a case of cups, benches, tables to sit at; pictures of teams without faces: shirts
m = Line((46.75, -56.3), (46.75, -53.6), (1, 0)); counter(i, m, 0, m.L, GREEN, 0xd9c6a4, solid=True); strip(i, (47.4, -56), (47.4, -50), SIDE + 0.9, 0.12); strip(i, (50.6, -56.5), (50.6, -44), SIDE + 1.16, 0.14, power=1.6)
case(i, 49.4, -57.0, (1, 0), 3.4, 0.6); [i.lathe('lit render', 48.1 + 0.62 * q, -57.0, [(0.1, Y + 0.88), (0.03, Y + 0.95), (0.03, Y + 1.05), (0.12, Y + 1.15), (0.14, Y + 1.32 + 0.06 * (q % 3))], (0xd9b566, 0xc9c9cc, 0xc08a5a)[q % 3], 7, cap=False) for q in range(5)]
letters(i, Line((46.05, -57.55), (46.05, -42.0), (1, 0)), 15.55 / 2 - 1.0, Y + 2.7, 'SPORDIHOONE', 0.5, GREEN, 0.05, 'lit paint', 0.05)
for v in (-10.6, -16.8, -23.0, -29.2): l = Line((45.62, v - 1.5), (45.62, v + 1.5), (1, 0)); l.block(i, 'lit boards', 0, 3.0, -0.2, 0.22, Y + 0.38, Y + 0.45, OAK2); [l.block(i, 'lit render', a, a + 0.08, -0.15, 0.17, Y, Y + 0.38, STEEL) for a in (0.2, 2.7)]; post(45.65, v, 0.3, 1.5, Y + 0.6)
WI = Line((45.3, V1), (45.3, V0), (1, 0))
for q, v in enumerate((-9.6, -11.6, -15.8, -17.8, -22.0, -24.0, -28.2, -30.2)):
    s = WI.at(0, v); c = (TEAL, 0xd98a72, 0x4a6d86, 0xe0bd84)[q % 4]; WI.block(i, 'lit render', s - 0.62, s + 0.62, 0.01, 0.05, Y + 1.3, Y + 2.7, 0xf0ece2, 'i')
    sh = [(-0.2, 0.2), (0.2, 0.2), (0.2, 0.75), (0.42, 0.62), (0.5, 0.85), (0.2, 1.1), (0.08, 1.02), (-0.08, 1.02), (-0.2, 1.1), (-0.5, 0.85), (-0.42, 0.62), (-0.2, 0.75)]; sheet(i, 'lit render', WI, Polygon([(s + a, Y + 1.35 + b) for a, b in sh]), c, 0.06, size=9); letters(i, WI, s, Y + 1.7, str((7, 10, 4, 23)[q % 4]), 0.3, 0xf6f2ea, 0.07, 'lit paint', 0.0)
strip(i, (48.1, -2), (48.1, -41), SIDE - 0.02, 0.14, power=1.5); plant(i, 53.2, -57.0, 1.7); plant(i, 50.2, -1.1, 1.5); sofa(i, 52.6, -47.6, (0.374, 0.927), 2.2, PLUM)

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
for q in range(3): k.box('flags', -0.3, 14.0, 0.0, OUT_ + 0.6 - 0.35 * q, low, Y - 0.32 + 0.16 * q, dim(0xa9a69e, 0.95 + 0.04 * q))         # (the steps up to the platform before the small doors)
post(6.85, OUT_ / 2 + 0.1, 7.15, OUT_ / 2 + 0.1, Y)
k.box('concrete', 36.2, 45.0, 0.0, 0.05, low, low + 0.1, 0xa9a69e)
sg = CORNER; mid_ = sg.L / 2
for s0, s1, y0, y1 in ((0.7, sg.L - 0.7, Y + 3.0, Y + 3.12), (0.7, sg.L - 0.7, Y + 5.5, Y + 5.62), (0.7, 0.82, Y + 3.0, Y + 5.6), (sg.L - 0.82, sg.L - 0.7, Y + 3.0, Y + 5.6)): sg.block(k, 'concrete', s0, s1, 0.12, 0.3, y0, y1, 0xeceae4)
letters(k, sg, mid_, Y + 4.25, 'Sadolin', 1.0, 0xf6f5f0, 0.22, 'paint', 0.12); letters(k, sg, mid_, Y + 3.42, 'SPORDIHOONE', 0.52, 0xf6f5f0, 0.22, 'paint', 0.1)
for q in range(3):
    for a, b in ((-51.3, -51.75), (-55.1, -57.4)): v0, v1 = sorted((a, b)); k.box('flags', 54.5, 56.2 - 0.38 * q, v0, v1, low, Y - 0.32 + 0.15 * q, 0x9d9b95); post(55.3, (a + b) / 2, 0.8, abs(a - b) / 2, Y) if not q else None
solid(6.0); wall((U0 - 0.05, V0), (U0 - 0.05, V1), (1, 0), Y + 8)
finish(free=unary_union([H.poly.buffer(0.5, join_style=2), box(-0.8, -1, 52, 3.6)]), power=1.2)
