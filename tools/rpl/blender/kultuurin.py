"""Rapla's culture centre from inside: its foyer, its great hall and the Black Box, all of them driven into. Run: <venv python> tools/rpl/blender/kultuurin.py, then places.py kultuur

Its outside is places.py's, the doorways cut in it there. Both doors are the real ones, off street photographs: the red glazed entrance to the square under the white block, and
the one under the red canopy to the yard, across the same foyer. The foyer is dressed as the house's gallery is on the centre's own pictures (raplakultuur.ee, seen on 27 Dec
2026): white walls with small framed pictures and big round ones, a floor of wide dark boards, black rails with spots, the old grand piano, a carved settee. Beside the windows
to the square is its café as it is there: a ceiling of dark slats, yellow blinds, lamps in balls of slats, dark chairs round wooden tables; the red brown slats behind the
cinema's seats are the house's sound studio's. That there is a great hall of 190 seats with a balcony of 60 is known; no picture and no plan was found of it, so it and where
the rooms lie are made up."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

RED, INK, MILK, WARMW, CLOTH, BLIND = 0xa8423f, 0x45454c, 0xece8df, 0xc79a6b, 0xb0504c, 0xa06a0a
RIM = [(-2764.87, 2133.2), (-2753.5, 2134.45), (-2745.25, 2135.65), (-2745.45, 2136.75), (-2722.95, 2140.03), (-2721.45, 2126.32), (-2748.8, 2122.35), (-2762.95, 2120.3)]
Y, FOY, HALL_, BOX_ = 62.12, 69.2, 72.0, 68.4
begin('kultuur', RIM[1], RIM[2], [(0, 0), (1, 0), (1, -1)], Y, FOY, 6.2, 73.0, city='rpl'); PTS = [uv(*p) for p in RIM]
begin('kultuur', RIM[1], RIM[2], PTS, Y, FOY, 6.2, 73.0, city='rpl')        # (u: along the front to the east, v: out to the square)
kept(); thick(0.4); i = kit('in'); over = roof_over(6028, -2744, 2113, 60); IN = H.poly.buffer(-0.4, join_style=2)
WF, F, NOTCH, S, E, N, WN, W = H.F
main = gate('the square', F, F.at(4.35, 0), 3.4, 2.95, 'flat', far=2.4, wood=RED, trim=None, wall=RED, inwall=MILK, leaf=False, deep=0.3)
yard = gate('the yard', N, N.at(*uv(-2745.8, 2122.8)), 3.3, 2.9, 'flat', far=3.0, wood=RED, trim=None, wall=RED, inwall=MILK, leaf=False, deep=0.3)

# ---------------------------------------------------------------- the three rooms
A1, A2 = 0.9, 11.2                                                     # (the walls between them, by u)
FOYER, GREAT, KINO = IN.intersection(box(A1, -20, A2, 5)), IN.intersection(box(A2 + 0.4, -20, 31, 5)), IN.intersection(box(-20, -20, A1 - 0.4, 5))
hall(FOYER, 'lit strips', lambda a, b: dim(0x3b3431, 0.985 + 0.015 * ((a * 2 + b) % 3)), None, 1.6); tiles(i, 'lit render', FOYER, FOY, 1.8, MILK, -1); under(over, 'the foyer', FOYER, FOY, 1.0)
hall(GREAT, 'lit strips', 0xb48e66, None, 1.6, cy=HALL_); tiles(i, 'lit render', GREAT, HALL_, 2.2, 0x6a6266, -1); under(over, 'the great hall', GREAT, HALL_, 1.0)
CAFE, CUT = KINO.intersection(box(-20, -3.5, A1, 5)), KINO.intersection(box(-20, -20, A1, -3.5)); LOW = Y + 3.2                          # (the café along its windows, open to the seats)
hall(CUT, 'lit strips', 0x6a5a50, None, 1.6, cy=BOX_); tiles(i, 'lit render', CUT, BOX_, 1.8, 0x3a383e, -1); under(over, 'the Black Box', KINO, BOX_, 1.0)
hall(CAFE, 'lit strips', lambda a, b: dim(0x5f5349, 0.96 + 0.04 * ((a * 2 + b) % 3)), None, 1.2, cy=LOW); tiles(i, 'lit render', CAFE, LOW, 1.8, 0x2b2623, -1)
v0, v1 = FOYER.bounds[1], FOYER.bounds[3]; s = lambda u, v, l: l.at(u, v)

# the walls inside: the foyer white over a red skirting, with the high window over the yard's door; the hall in upright timber; the Black Box dark
hi = Op(yard.s, 3.3, Y + 3.5, Y + 6.7, 'flat'); window(N, hi, RED, frame=RED, across=3, rows=1.5, out=False, inwall=MILK, din=0.2, power=1.6)
lo = [Op(s(u, 0, F), 1.6, Y + 0.12, Y + 2.95, 'flat') for u in (1.72, 7.05)]
for o in lo: window(F, o, RED, frame=RED, across=2, rows=2.2, out=False, inwall=MILK, din=0.2, power=0.8)
f0, f1 = sorted((F.at(A1, 0), F.at(8.3, 0))); n0, n1 = sorted((N.at(A1, -12.4), N.at(A2, -12.4))); n0, n1 = max(0, n0), min(N.L, n1); y0, y1 = sorted((WN.at(A1, -12), WN.at(9, -12))); y0, y1 = max(0, y0), min(WN.L, y1)
lining(F, [main, *lo], Y, FOY, MILK, s0=f0, s1=f1); lining(N, [yard, hi], Y, FOY, MILK, s0=n0, s1=n1); lining(NOTCH, [], Y, FOY, MILK); lining(WN, [], Y, FOY, MILK, s0=y0, s1=y1) if y1 > y0 else None; inner(Line((8.2, 0.7), (A2, 0.7), (0, -1)), [], Y, FOY, MILK)
kw = [Op(s(u, 0, WF), 1.35, Y + 0.3, Y + 2.7, 'flat') for u in (-9.2, -6.9, -4.3, -1.6)]; CREAMY = 0xe6dccb
for o in kw: window(WF, o, INK, frame=RED, across=2, rows=2.0, out=False, inwall=CREAMY, din=0.2, power=0.8)
DARK_ = 0x5a565e; g0, g1 = sorted((WF.at(-11.1, 0), WF.at(A1 - 0.4, 0))); lining(WF, kw, Y, LOW, CREAMY, s0=g0, s1=g1); x0, x1 = sorted((WN.at(-11.5, -12), WN.at(A1 - 0.4, -12))); lining(WN, [], Y, BOX_, DARK_, s0=max(0, x0), s1=min(WN.L, x1)); lining(W, [], Y, BOX_, DARK_)
def panels(l, s0, s1, y0, y1, w=0.62, skip=()):
    """Upright timber on a hall's wall, boards of three depths, so that it does not echo."""
    n = max(1, round((s1 - s0) / w)); w = (s1 - s0) / n
    for j in range(n):
        a = s0 + w * j; t = (0.05, 0.12, 0.08, 0.16)[(j * 7 + j // 3) % 4]
        if any(p < a + w / 2 < q for p, q in skip): continue
        l.block(i, 'lit wood', a + 0.03, a + w - 0.03, 0.0, t, y0, y1, dim(WARMW, 0.9 + 0.16 * ((j * 5) % 4) / 3), 'ib')
p0, p1 = sorted((S.at(A2 + 0.4, 1), S.at(30.6, 1))); q0, q1 = sorted((N.at(A2 + 0.4, -12), N.at(30.6, -12)))
lining(S, [], Y, HALL_, 0x5f5558, s0=p0, s1=p1); lining(N, [], Y, HALL_, 0x5f5558, s0=q0, s1=q1); lining(E, [], Y, HALL_, 0x3f3a42)
inn = lambda l: Line(l.p(0, -0.42), l.p(l.L, -0.42), (-l.n[0], -l.n[1])); panels(inn(S), p0 + 3.6, p1 - 6.2, Y + 0.12, Y + 6.4); panels(inn(N), q0 + 6.2 if N.p(0)[0] > N.p(N.L)[0] else q0 + 3.6, q1 - 3.6 if N.p(0)[0] > N.p(N.L)[0] else q1 - 6.2, Y + 0.12, Y + 6.4)
WALL1, WALL2 = Line((A1, v0 - 0.3), (A1, v1 + 0.3), (1, 0)), Line((A2, v0 - 0.3), (A2, v1 + 1.5), (-1, 0))
kino = Op(WALL1.at(A1, -5.4), 4.2, Y, Y + 3.0, 'flat'); ways_ = [Op(WALL2.at(A2, v), 3.6, Y, Y + 3.0, 'flat') for v in (-10.0, -1.35)]
arches(WALL1, 0.4, [kino], Y, FOY, BOX_, MILK, trim=0x3a3634, band=0.1, bcol=DARK_); arches(WALL2, 0.4, ways_, Y, FOY, HALL_, MILK, trim=0x3a3634, band=0.1)
for l, ops, c in ((WALL1, [kino], 0x8d6a5a), (WALL2, ways_, 0xa07a58)):
    for o in ops: hall([l.p(o.s - o.w / 2, 0.02), l.p(o.s + o.w / 2, 0.02), l.p(o.s + o.w / 2, -0.42), l.p(o.s - o.w / 2, -0.42)], 'lit boards', c, None, 1.6, first=True)
letters(i, WALL1, WALL1.at(A1, -5.4) - width('BLACK BOX', 0.62) / 2, Y + 3.35, 'BLACK BOX', 0.5, INKY, 0.05, 'lit paint', 0.04)
t = 'SUUR SAAL'; letters(i, WALL2, WALL2.at(A2, -5.7) - width(t, 0.5) / 2, Y + 3.35, t, 0.5, INKY, 0.05, 'lit paint', 0.05)

# ---------------------------------------------------------------- the foyer as the house's gallery: black rails with spots, pictures, the old piano, a carved settee
for u in (2.3, 9.6): track(i, (u, -12.6), (u, -1.4), Y + 4.5, 7, 1.0, up=FOY)
track(i, (3.0, -7.0), (9.0, -7.0), Y + 4.5, 4, 1.0, up=FOY); spots(i, FOYER.buffer(-0.6), 3.0, 1.1, y=FOY); H.lamps += [(6.0, v, FOY - 2.4, 2.6) for v in (-10.5, -6.3, -2.6)]
at1 = lambda v: WALL1.at(A1, v); PIC = (0x7f8a94, 0x9c9488, 0x6f7f78, 0xb0a48f)
for a, b in ((-11.6, -7.9), (-2.95, -1.0)): s0, s1 = sorted((at1(a), at1(b))); pictures(i, WALL1, s0, s1, Y + 1.5, 0.34, 0.42, 0.42, PIC, vary=0.08)
nl = back(NOTCH, 0.4); pictures(i, nl, 0.5, nl.L - 0.3, Y + 1.5, 0.34, 0.42, 0.42, PIC)
leafdoor(i, WALL1, at1(-12.5), 0.95, Y, 2.1, 0xb98a4c, panels=1, handle=0xd4d6d8)
def disc(l, s, y, r, a, b, c):
    """A round picture: a land under a pale sky, on a plate a finger thick."""
    P = [(s + r * math.cos(math.pi * q / 9), y + r * math.sin(math.pi * q / 9)) for q in range(18)]; cutout(i, l, [(s + (x - s) * 1.05, y + (z - y) * 1.05) for x, z in P], 0x4a4644, 0.0, 0.05); D = Polygon(P); H_ = [(s - r + 2 * r * q / 8, y + r * (0.05 + 0.16 * math.sin(q * 2.3 + s))) for q in range(9)]
    low = Polygon([(s - r, y - r)] + H_ + [(s + r, y - r)]).buffer(0); sheet(i, 'lit render', l, D.difference(low), a, 0.054, size=9); sheet(i, 'lit render', l, D.intersection(low), b, 0.054, size=9)
    m = Polygon([(s - r * 0.5, y + r * 0.02), (s - r * 0.1, y + r * 0.52), (s + r * 0.12, y + r * 0.34), (s + r * 0.55, y)]).intersection(D); sheet(i, 'lit render', l, m, c, 0.058, size=9)
for v, y, r_, c in ((-7.5, 1.95, 0.32, (0xaeb0b2, 0x34363c, 0x6a6e76)), (-6.35, 1.9, 0.5, (0x2c2d32, 0xd9d6cc, 0x8c8d90)), (-4.6, 1.85, 0.62, (0xa9abae, 0x7f8288, 0x55585e)), (-3.5, 2.0, 0.3, (0xb8b3a8, 0x6a6d72, 0x3f4148))): disc(WALL2, WALL2.at(A2, v), Y + y, r_, *c)
piano(i, 9.9, -5.6, (0, 1), 0x3a1f17)
def settee(k, u, v, way, w=1.85, cloth=0xd6cdb9, wood=0x5a301c):
    """An old settee: pale cloth in a carved frame, its back rising to the middle, on turned legs."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); f = fy(u, v); T = [(w * q / 8, f + 0.94 + 0.1 * math.sin(math.pi * q / 8) + 0.05 * math.sin(math.pi * 3 * q / 8)) for q in range(9)]
    l.block(k, 'lit wood', 0, w, -0.34, 0.3, f + 0.3, f + 0.38, wood, 'b'); l.block(k, 'lit render', 0.03, w - 0.03, -0.33, 0.24, f + 0.38, f + 0.48, cloth, 'b'); q = Polygon([(0.04, f + 0.46), (w - 0.04, f + 0.46)] + T[::-1]).buffer(0)
    b = back(l); sheet(k, 'lit render', b, affinity.scale(q, -1, 1, origin=(w / 2, 0)), dim(cloth, 0.94), -0.24, size=9); sheet(k, 'lit render', l, q, dim(cloth, 0.8), 0.31, size=9)
    for (s0, y0), (s1, y1) in zip(T, T[1:]): k.bar('lit wood', l.P(s0, 0.28, y0), l.P(s1, 0.28, y1), 0.07, 0.08, wood)
    for s in (0.03, w - 0.03):
        for o0, y0, o1, y1 in ((0.28, 0.3, 0.28, 0.97), (0.26, 0.74, -0.26, 0.68), (-0.26, 0.7, -0.3, 0.38)): k.bar('lit wood', l.P(s, o0, f + y0), l.P(s, o1, f + y1), 0.05, 0.06, wood)
        for o in (-0.29, 0.27): k.lathe('lit wood', *l.p(s, o), [(0.02, f), (0.045, f + 0.2), (0.03, f + 0.3)], wood, 5, cap=False)
    post(u, v, w / 2, 0.36, f + 1.0, way)
settee(i, A1 + 0.48, -9.9, (0, -1)); [seat(i, A1 + 0.42, v, (-1, 0), 0xcdbfa6, wood=0x5a301c, w=0.5) for v in (-11.5, -8.3)]; plant(i, 10.3, -0.4, 1.7)

# ---------------------------------------------------------------- the great hall: rows with a way on each side and before the stage, a balcony over the doors, the stage at its far end
mid = -5.65; rows(i, 16.2, 23.6, mid - 3.05, mid + 3.05, (1, 0), kind='seat', cloth=CLOTH, col=0x8a5a4a, step=0.98)
st = Line((30.55, -12.1), (30.55, 0.75), (-1, 0)); a, b = sorted((st.at(0, -11.75), st.at(0, 0.4))); stage(i, st, a, b, 4.0, h=0.75, top=HALL_ - 0.9, cloth=0x9a3f4c, back=0x5a4a62, front_=0x7a5f4c, side=1.6)
bv0, bv1 = GREAT.bounds[1], GREAT.bounds[3]; bal = GREAT.intersection(box(A2 + 0.4, -20, 15.2, 5)); by = Y + 3.85                       # (the balcony)
tiles(i, 'lit render', bal, by - 0.3, 2.0, 0xd8c7ac, -1); tiles(i, 'lit boards', bal, by, 1.6, 0xa07a58, 1); front_ = Line((15.2, bv0), (15.2, bv1 - 0.0), (1, 0)); front_.block(i, 'lit wood', 0, front_.L, -0.06, 0.06, by - 0.45, by + 0.95, WARMW, 'az'); front_.block(i, 'lamp', 0.3, front_.L - 0.3, 0.06, 0.08, by - 0.3, by - 0.24, 0xffdca4, 'i')
rows(i, 12.2, 15.0, bv0 + 0.5, bv1 - 0.5, (1, 0), kind='seat', cloth=CLOTH, col=0x8a5a4a, step=0.95, plane=lambda u, v: by, solid=False)
for v in (bv0 + 3.1, mid + 0.8, bv1 - 2.6): i.lathe('lamp', 13.4, v, [(0.0, by - 0.33), (0.2, by - 0.32)], 0xfff0d2, 10, cap=False); H.lamps.append((13.4, v, by - 0.6, 2.2))
for u in (17.4, 21.0, 24.6):                                           # (lighting bars across the hall)
    i.bar('lit render', (u, bv0 + 0.6, HALL_ - 0.8), (u, bv1 - 0.6, HALL_ - 0.8), 0.08, 0.08, 0x8a8790)
    for v in np.arange(bv0 + 1.4, bv1 - 1, 2.0): i.lathe('lit render', u, v, [(0.12, HALL_ - 1.25), (0.14, HALL_ - 0.95), (0.05, HALL_ - 0.85)], 0x4a474e, 8, cap=False); i.lathe('lamp', u, v, [(0.0, HALL_ - 1.26), (0.11, HALL_ - 1.25)], 0xffe9c4, 8, cap=False); H.lamps.append((u, v, HALL_ - 1.5, 2.6))
for l, a in ((inn(S), p0), (inn(N), q0)):
    for x in (18.0, 21.4, 24.8): q = l.at(x, l.a[1]); l.block(i, 'lamp', q - 0.05, q + 0.05, 0.17, 0.22, Y + 2.2, Y + 3.4, 0xffd9a0, 'i'); H.lamps.append((*l.p(q, 0.7), Y + 2.8, 0.9))

# ---------------------------------------------------------------- the Black Box: a screen, some rows, a beam of light, small tables by the windows
w = Line((-10.98, -11.6), (-10.98, -1.4), (1, 0)); w.block(i, 'lit render', 1.6, 8.6, 0.05, 0.14, Y + 1.25, Y + 5.3, 0x2f2c33, 'i'); sky_ = lambda u, v, y: mixed(0xf6c49a, 0x9a8fc8, min(1, max(0, (y - Y - 1.4) / 3.7)))
for a in range(7):
    for b in range(6): w.sheet(i, 'lamp', 1.75 + 0.957 * a, 1.75 + 0.957 * (a + 1), Y + 1.4 + 0.62 * b, Y + 1.4 + 0.62 * (b + 1), sky_, 0.15, lit=True)
cutout(i, w, [(1.75, Y + 1.4), (8.45, Y + 1.4), (8.45, Y + 2.25), (7.4, Y + 2.7), (6.6, Y + 2.35), (5.6, Y + 2.55), (4.4, Y + 2.05), (3.2, Y + 2.45), (2.4, Y + 2.15), (1.75, Y + 2.35)], 0x4f4668, 0.155, 0.01)
H.lamps += [(-9.8, v, Y + 3.2, 2.2) for v in (-9.5, -6.5, -3.5)]
rows(i, -8.6, -5.0, -11.6, -7.9, (-1, 0), kind='seat', cloth=0x3b3d47, col=0x2f2b2b); i.bar('lit render', (-1.2, -9.4, BOX_ - 0.9), (-0.6, -9.4, BOX_ - 0.9), 0.4, 0.34, 0x3a3840)
for v in (-10.6, -7.9, -5.2): track(i, (-9.4, v), (-0.6, v), BOX_ - 0.7, 5, 1.7, 0x26252a, up=BOX_)
wn = back(WN, 0.4); a, b = sorted((wn.at(-10.0, -12), wn.at(A1 - 0.8, -12))); slats(i, wn, max(0.2, a), min(wn.L - 0.2, b), Y + 0.1, Y + 3.9, 0x7a3c28, 0.02, 0.34, 0.17, 0.08, behind=0x231d1e)
# the café by the windows: slats under a dark ceiling with square lights, yellow blinds and curtains, wooden tables, lamps in balls of slats
u0, _, u1, v1_ = CAFE.bounds; m = Line((u0, -3.5), (u1, -3.5), (0, -1)); m.block(i, 'lit render', 0, m.L, -0.1, 0.0, LOW - 0.12, BOX_, DARK_, 't'); s0 = m.at(-3.1, 0); letters(i, m, s0, LOW + 0.35, 'KOHVIK', 0.46, 0xd9ab4a, 0.03, 'lit paint', 0.04)
PANELS = [(u, v) for u in (-9.3, -6.9, -4.5, -2.1) for v in (-2.7, -1.3)]
for v in np.arange(-3.35, v1_ - 0.1, 0.24):
    for x in range(4): a, b = u0 + (u1 - u0) * x / 4, u0 + (u1 - u0) * (x + 1) / 4; i.bar('lit render', (a, v, LOW - 0.09), (b, v, LOW - 0.09), 0.05, 0.1, 0x3b322c, 'azt')
for u, v in PANELS: i.box('lamp', u - 0.36, u + 0.36, v - 0.3, v + 0.3, LOW - 0.17, LOW - 0.15, 0xfff0d8, 't'); lamp(u, v, LOW - 0.5, 1.5)
wl = back(WF, 0.4)
for o in kw:
    s = wl.L - o.s
    for q in range(4): wl.block(i, 'lit render', s - 0.78, s + 0.78, 0.03, 0.06 + 0.025 * q, Y + 2.72 - 0.24 * q, Y + 2.96 - 0.24 * q, dim(BLIND, 1.05 - 0.05 * q), 'i')
for l, a, b in ((m, m.L - 1.3 if m.p(0)[0] > 0 else 0.1, m.L - 0.1 if m.p(0)[0] > 0 else 1.4),): drape(i, l, a, b, Y + 0.03, LOW - 0.1, BLIND, -0.12, 0.3, 0.12)
for n, u in enumerate((-8.9, -5.6, -2.4)):
    table(i, u, -1.95, (1, 0), 1.5, 0.8, 0x7a4a30); post(u, -1.95, 0.78, 0.42, Y + 1.0); slatted(i, u, -1.95, Y + 2.2, 0.3, LOW, power=1.2); i.lathe('lit render', u, -1.95, [(0.05, Y + 0.74), (0.06, Y + 0.86), (0.0, Y + 0.84)], 0x3d4a52, 6, cap=False)
    for a, w_ in ((-0.4, 1), (0.4, 1), (-0.4, -1), (0.4, -1)): seat(i, u + a, -1.95 + 0.68 * w_, (0, w_), 0x33302f, wood=0x2a2727, w=0.52)
for u in (-10.25, -0.35): plant(i, u, -0.95, 2.0, col=0x6a6460)
for u in (-7.25, -4.0): sofa(i, u, -0.85, (1, 0), 0.8, 0xd8cdbd)
solid(6.5)
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(power=1.15)
