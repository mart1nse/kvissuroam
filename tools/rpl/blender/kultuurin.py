"""Rapla's culture centre from inside: its foyer, its great hall and the Black Box, all of them driven into. Run: <venv python> tools/rpl/blender/kultuurin.py, then places.py kultuur

Its outside is places.py's, the doorways cut in it there. Both doors are the real ones, off street photographs: the red glazed entrance to the square under the white block, and
the one under the red canopy to the yard, across the same foyer. That there is a great hall of 190 seats with a balcony of 60 is known; that it lies in the white block's
length and the cinema in the black wing follows from the house's shape and its sign (KINO, BLACK BOX). No plan was found: the rest is made up."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

RED, INK, MILK, GREYF, WARMW, CLOTH, SANDC = 0xa8423f, 0x45454c, 0xefeeea, 0xb9b6b0, 0xc79a6b, 0xb0504c, 0xd9cbb4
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
hall(FOYER, 'lit slabs', lambda a, b: (GREYF, 0xc1beb8, 0xb3b0aa)[(a * 5 + b * 3) % 3], None, 1.2); tiles(i, 'lit render', FOYER, FOY, 1.8, MILK, -1); under(over, 'the foyer', FOYER, FOY, 1.0)
hall(GREAT, 'lit boards', 0xb48e66, None, 1.6, cy=HALL_); tiles(i, 'lit render', GREAT, HALL_, 2.2, 0x6a6266, -1); under(over, 'the great hall', GREAT, HALL_, 1.0)
hall(KINO, 'lit boards', 0x7d6a5e, None, 1.6, cy=BOX_); tiles(i, 'lit render', KINO, BOX_, 1.8, 0x4a474e, -1); under(over, 'the Black Box', KINO, BOX_, 1.0)
v0, v1 = FOYER.bounds[1], FOYER.bounds[3]; s = lambda u, v, l: l.at(u, v)

# the walls inside: the foyer white over a red skirting, with the high window over the yard's door; the hall in upright timber; the Black Box dark
hi = Op(yard.s, 3.3, Y + 3.5, Y + 6.7, 'flat'); window(N, hi, RED, frame=RED, across=3, rows=1.5, out=False, inwall=MILK, din=0.2, power=1.6)
lo = [Op(s(u, 0, F), 1.6, Y + 0.12, Y + 2.95, 'flat') for u in (1.72, 7.05)]
for o in lo: window(F, o, RED, frame=RED, across=2, rows=2.2, out=False, inwall=MILK, din=0.2, power=0.8)
f0, f1 = sorted((F.at(A1, 0), F.at(8.3, 0))); n0, n1 = sorted((N.at(A1, -12.4), N.at(A2, -12.4)))
lining(F, [main, *lo], Y, FOY, MILK, s0=f0, s1=f1); lining(N, [yard, hi], Y, FOY, MILK, s0=n0, s1=n1); lining(NOTCH, [], Y, FOY, MILK); inner(Line((8.2, 0.7), (A2, 0.7), (0, -1)), [], Y, FOY, MILK)
kw = [Op(s(u, 0, WF), 1.35, Y + 0.3, Y + 2.7, 'flat') for u in (-9.2, -6.9, -4.3, -1.6)]
for o in kw: window(WF, o, INK, frame=RED, across=2, rows=2.0, out=False, inwall=0x5a565e, din=0.2, power=0.5)
DARK_ = 0x5a565e; g0, g1 = sorted((WF.at(-11.1, 0), WF.at(A1 - 0.4, 0))); lining(WF, kw, Y, BOX_, DARK_, s0=g0, s1=g1); lining(WN, [], Y, BOX_, DARK_); lining(W, [], Y, BOX_, DARK_)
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
arches(WALL1, 0.4, [kino], Y, FOY, BOX_, INK, trim=RED, band=0.14); arches(WALL2, 0.4, ways_, Y, FOY, HALL_, MILK, trim=RED, band=0.14)
for l, ops, c in ((WALL1, [kino], 0x8d6a5a), (WALL2, ways_, 0xa07a58)):
    for o in ops: hall([l.p(o.s - o.w / 2, 0.02), l.p(o.s + o.w / 2, 0.02), l.p(o.s + o.w / 2, -0.42), l.p(o.s - o.w / 2, -0.42)], 'lit boards', c, None, 1.6, first=True)
letters(i, WALL1, WALL1.at(A1, -5.4) - width('BLACK BOX', 0.62) / 2, Y + 3.45, 'BLACK BOX', 0.62, 0xe6e4e0, 0.05, 'lamp', 0.05)
t = 'SUUR SAAL'; letters(i, WALL2, WALL2.at(A2, -5.7) - width(t, 0.62) / 2, Y + 3.45, t, 0.62, RED, 0.05, 'lit paint', 0.05)

# ---------------------------------------------------------------- the foyer: a desk that sells tickets, coats on their rails, a stair to the balcony, bills of what is on, a cloud of lamps
m = Line((A2 - 1.0, -8.0), (A2 - 1.0, -3.5), (-1, 0)); counter(i, m, 0, m.L, RED, 0xe6e4e0, solid=True); [m.block(i, 'lamp', a, a + 0.05, 0.36, 0.38, Y + 0.12, Y + 0.95, 0xffe0ae, 'i') for a in (0.5, m.L - 0.55)]
def bill(l, s0, y, w, h, n):
    """A bill: a coloured sheet with a shape and two lines on it, in a thin frame."""
    a, b, c = ((0xd98a72, 0xf2e2c4, 0x5a6b86), (0x86a59c, 0xf0d9b0, 0xa8423f), (0xe0bd84, 0x7a5a78, 0xf4ead8), (0x7d93b0, 0xf2cdb8, 0x4f4a5c))[n % 4]; l.block(i, 'lit render', s0 - 0.04, s0 + w + 0.04, 0.0, 0.03, y - 0.04, y + h + 0.04, 0x55525a, 'i'); l.sheet(i, 'lit render', s0, s0 + w, y, y + h, a, 0.034)
    p = [(s0 + w / 2 + w * 0.32 * math.cos(q * math.pi / 5) * (1 if q % 2 or n % 2 else 0.55), y + h * 0.6 + w * 0.32 * math.sin(q * math.pi / 5) * (1 if q % 2 or n % 2 else 0.55)) for q in range(10)]; cutout(i, l, p, b, 0.036, 0.004)
    for z, k_ in ((0.2, 0.75), (0.12, 0.5)): l.sheet(i, 'lit render', s0 + w * (1 - k_) / 2, s0 + w * (1 + k_) / 2, y + h * z, y + h * (z + 0.045), c, 0.036)
for n, v in enumerate((-11.6, -10.2, -8.8, -1.9)): bill(WALL1, WALL1.at(A1, v) - 0.5, Y + 0.95, 1.0, 1.45, n)
for j in range(20): i.lathe('lit render', 6.0 + 2.6 * math.cos(j * 2.4) * math.sqrt((j + 0.5) / 20), -6.3 + 3.6 * math.sin(j * 2.4) * math.sqrt((j + 0.5) / 20), [(0.0, FOY - 1.0 - 0.09 * (j * 7 % 13)), (0.17, FOY - 0.98 - 0.09 * (j * 7 % 13)), (0.05, FOY - 0.6 - 0.09 * (j * 7 % 13))], (RED, 0xf2e2c4, SANDC)[j % 3], 10, cap=False)
for j in range(20): u, v, y = 6.0 + 2.6 * math.cos(j * 2.4) * math.sqrt((j + 0.5) / 20), -6.3 + 3.6 * math.sin(j * 2.4) * math.sqrt((j + 0.5) / 20), FOY - 1.0 - 0.09 * (j * 7 % 13); i.bar('lit render', (u, v, y + 0.4), (u, v, FOY), 0.012, 0.012, STEEL, 'az'); i.lathe('lamp', u, v, [(0.0, y - 0.03), (0.09, y - 0.01)], 0xfff0d2, 8, cap=False)
H.lamps += [(6.0 + 2.2 * math.cos(a), -6.3 + 3.0 * math.sin(a), FOY - 1.9, 4.0) for a in np.arange(0, 6.2, 1.05)]
spots(i, FOYER.buffer(-0.6), 3.0, 1.5, y=FOY)
for u, v in ((1.8, -0.95 - 1.1), (10.3, -0.4)): plant(i, u, v, 1.7)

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
rows(i, -8.6, -5.0, -11.6, -7.6, (-1, 0), kind='seat', cloth=0x5f6f92, col=0x5a4a44); [cafe(i, u, -2.3, (0xa8423f, 0x5f6f92, 0xc79a6b)[n]) for n, u in enumerate((-8.6, -5.8, -3.0))]
i.bar('lit render', (-1.2, -9.4, BOX_ - 0.9), (-0.6, -9.4, BOX_ - 0.9), 0.4, 0.34, 0x3a3840); strip(i, (-8.5, -5.6), (-1.0, -5.6), BOX_ - 0.05, 0.1, 1.5); strip(i, (-8.5, -2.2), (-1.0, -2.2), BOX_ - 0.05, 0.1, 1.3)
solid(6.5)
finish(power=1.15)
