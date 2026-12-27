"""The Kuursaal on Mere puiestee in Pärnu, its rooms one drives into. Run: <venv python> tools/prn/blender/kuur.py

Its outside stays the painted one (src/world/prn/kuursaal.js, after street photographs). The three doors are where they are: the arched one under the board
KUURSAAL in the corner pavilion, the square one of the other pavilion, and the pair at the far end of the lawn side, one gate here; all are wider than
in life. Inside: the outline and the heights of the rooms follow the roofs of the survey (a long hall with its own high roof between two wings); no plan was
found, so the tavern's bar, stage, tables and beams are made up."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

SAGE, CREAM, BEAM, FLOOR, WALLS, RED, GREEN = 0xa9c79a, 0xf5f2ea, 0x6a4c39, 0xb08a66, 0xefe3c6, 0x9c4a4a, 0x7f9a7c
Y, AISLE = 3.05, 5.85                                                  # (the floor; the low rooms' ceiling)
OUT = [(0, 0), (61.0, 0), (61.0, -38.8), (49.1, -38.8), (49.1, -20.2), (14.9, -20.2), (14.9, -9.2), (0, -9.2)]
begin('kuur', (2558.3, 3010.6), (2607.6, 3046.6), OUT, Y, AISLE, 5.6, 6.6, city='prn')
kept(); thick(0.4)
side = lambda u, v: front(u, v, H.F)
F, E, B, EI, HB, HW, WB, W = (side(*q) for q in ((30, 0), (61, -20), (55, -38.8), (49.1, -30), (30, -20.2), (14.9, -15), (7, -9.2), (0, -4)))
over = roof_over(212, 2594, 3012); i = kit('in')

# ---------------------------------------------------------------- the doors
main = gate('arched door', F, F.at(55.3, 0), 2.7, 2.95, 0.7, far=2.6, wood=0x7d6a5c, trim=CREAM, wall=SAGE, inwall=WALLS, band=0.24)
west = gate('west door', F, F.at(7.45, 0), 2.7, 2.7, 'flat', far=2.6, wood=0x5a5048, trim=CREAM, wall=SAGE, inwall=WALLS, band=0.24)
lawn = gate('lawn door', E, E.at(61, -36.6), 3.0, 2.6, 'flat', far=2.6, wood=0x8a6c58, trim=CREAM, inwall=WALLS, band=0.2)

# (the board stands in the gap of the balustrade over the arched door)
board(kit('shell'), F, F.at(55.3, 0), 8.15, 'KUURSAAL', 0.5, 0x6b6a3e, 0xe8d58c, 0.2, 0.14, 0.08)
# ---------------------------------------------------------------- floors and ceilings
LAWN, HALL = box(49.5, -38.4, 60.6, -6.4), box(15.3, -19.8, 48.9, -10.0)
hall(H.inside.difference(box(-1, -9.5, 14.7, 1)).difference(box(49.3, -6.2, 62, 1)), 'lit boards', FLOOR, None, 1.7)
hall(H.inside.intersection(box(-1, -9.5, 14.7, 1)), 'lit slabs', 0xd9cdb6, CREAM, 1.3, cy=6.2); hall(H.inside.intersection(box(49.3, -6.2, 62, 1)), 'lit slabs', 0xd9cdb6, CREAM, 1.3, cy=6.2)
AIS = box(15.1, -9.5, 48.9, -0.4); hall(AIS, None, ceil=0xe9dcc0, cy=AISLE)
mid = lambda x, c, half, lo, hi, flat_: lo + (hi - lo) * min(1.0, max(0.0, (half - abs(x - c)) / (half - flat_)))
high = lambda u, v: mid(v, -14.9, 4.9, 9.5, 11.2, 1.0); tall = lambda u, v: mid(u, 55.2, 5.7, 7.7, 11.3, 1.0)
vault(HALL, high, 1.5, 0xc9a983, 'lit boards'); vault(LAWN, tall, 1.5, 0xe4d6b8, 'lit boards')
for n, p, f in (('the hall', HALL, high), ('the lawn hall', LAWN, tall), ('the aisle', AIS, AISLE), ('the foyer', box(0.4, -8.8, 14.7, -0.4), 6.2), ('the corner', box(49.5, -6.2, 60.6, -0.4), 6.2)): under(over, n, p, f)

# ---------------------------------------------------------------- the walls inside, with the windows the street sees
OPS = {id(l): [] for l in H.F}
def win(l, s, w, y0, y1, **o): q = Op(s, w, y0, y1, 'flat'); OPS[id(l)].append(q); window(l, q, WALLS, frame=0x6f5646, across=2, rows=0.7, out=False, inwall=WALLS, din=0.24, **o)
for a, b in ((15.4, 48.9),):
    for j in range(11): s = 14.9 + 34.7 * (j + 0.5) / 11; win(F, F.at(s, 0), 1.3, Y + 0.95, Y + 2.3)
for u in (2.2, 12.6, 51.5, 59.0): win(F, F.at(u, 0), 1.7, Y + 0.8, Y + 2.9)
for j in range(12): win(E, 0.6 + (j + 0.5) * 34.6 / 13 if E.p(0)[1] > -1 else E.L - (0.6 + (j + 0.5) * 34.6 / 13), 1.24, Y + 0.7, Y + 3.2)
for v in (-24, -28, -32, -36): win(EI, EI.at(49.1, v), 1.2, Y + 0.9, Y + 3.0)
DADO = (1.15, 0x9fb08c, 'lit boards')
lining(F, OPS[id(F)] + [main, west], Y, 6.5, WALLS, dado=DADO); lining(E, OPS[id(E)] + [lawn], Y, 7.9, WALLS, dado=DADO); lining(EI, OPS[id(EI)], Y, 7.9, WALLS, dado=DADO)
gable = [(0, 7.8), (B.L / 2 - 1.2, 11.5), (B.L / 2 + 1.2, 11.5), (B.L, 7.8)]
p, q = H.span[id(B)]; lining(B, [], Y, [(p, 7.9), (B.at(56.2, -38), 11.5), (B.at(54.2, -38), 11.5), (q, 7.9)] if B.at(56.2, -38) < B.at(54.2, -38) else [(p, 7.9), (B.at(54.2, -38), 11.5), (B.at(56.2, -38), 11.5), (q, 7.9)], WALLS, dado=DADO)
lining(HB, [], Y, 9.7, WALLS, dado=DADO); lining(HW, [], Y, 11.4, WALLS, dado=DADO); lining(WB, [], Y, 6.4, WALLS, dado=DADO); lining(W, [], Y, 6.4, WALLS, dado=DADO)
# the high hall and the bar under the lower roof: an arcade of posts, small windows over it
bay = lambda j: 1.2 + 2.0 + 4.35 * j
ARC = Line((15.1, -9.5), (49.0, -9.5), (0, 1)); ways = [Op(2.35 + 4.2 * j, 3.6, Y, Y + 2.65, 0.6) for j in range(8)]
arches(ARC, 0.5, ways, Y, 6.1, 9.8, WALLS, trim=BEAM, band=0.14)
for j in range(8): q = Op(2.35 + 4.2 * j, 1.9, 7.7, 9.1, 'flat'); l = Line(ARC.p(0, -0.5), ARC.p(ARC.L, -0.5), (0, -1)); sheet(i, 'lamp', l, q.poly(), 0xe9c0a8, 0.02, size=9, lit=True); [l.block(i, 'lit wood', q.s - 0.95 + t * 0.95 - 0.03, q.s - 0.95 + t * 0.95 + 0.03, 0.02, 0.07, 7.7, 9.1, BEAM, 'i') for t in range(3)]; l.block(i, 'lit wood', q.s - 1.05, q.s + 1.05, 0.0, 0.09, 7.6, 7.7, BEAM, 'i'); l.block(i, 'lit wood', q.s - 1.05, q.s + 1.05, 0.0, 0.09, 9.1, 9.2, BEAM, 'i')
# between the foyers and the rooms behind them, and into the lawn hall
arches(Line((14.7, -8.8), (14.7, -0.4), (-1, 0)), 0.4, [Op(4.3, 4.6, Y, Y + 2.75, 0.6)], Y, 6.4, None, WALLS, trim=BEAM, band=0.16)
arches(Line((49.1, -19.8), (49.1, -0.4), (-1, 0)), 0.4, [Op(5.0, 5.0, Y, Y + 3.3, 0.9), Op(15.2, 4.6, Y, Y + 2.65, 0.6)], Y, [(0, 9.6), (3.7, 11.4), (6.1, 11.4), (9.8, 9.6), (9.9, 6.1), (19.4, 6.1)], [(0, 7.9), (19.4, 7.9)], WALLS, trim=BEAM, band=0.16)
arches(Line((49.5, -6.4), (60.6, -6.4), (0, -1)), 0.3, [Op(5.6, 6.0, Y, Y + 3.0, 0.5)], Y, [(0, 7.9), (4.7, 11.5), (6.7, 11.5), (11.1, 7.9)], 6.4, WALLS, trim=BEAM, band=0.16)
solid(6.5)

# ---------------------------------------------------------------- timber, lights and what stands there
for j in range(8): u = 17.4 + 4.2 * j; truss(i, (u, -10.0), (u, -19.8), 9.2, 1.75, BEAM, 0.22)
for j in range(7): v = -9.4 - 4.3 * j; truss(i, (49.5, v), (60.6, v), 7.5, 3.3, BEAM, 0.2)
for u in range(8): i.bar('lit wood', (17.4 + 4.2 * u, -9.5, AISLE - 0.12), (17.4 + 4.2 * u, -0.4, AISLE - 0.12), 0.2, 0.24, BEAM, 'az')
wheel = lambda u, v, y, r, up: chandelier(i, u, v, y, r, 10, up, 0x4a3a30, power=3.4)
for u in (23.7, 32.1, 40.5): wheel(u, -14.9, 7.6, 1.2, 9.1)
for v in (-15.9, -24.5, -33.1): wheel(55.05, v, 6.6, 1.1, 7.4)
for u in (7.4, 55.0): chandelier(i, u, -4.0 if u < 10 else -3.2, 5.4, 0.8, 8, 6.2, BRASS, power=3.0)
for u in (19.5, 27.9, 36.3, 44.7): H.lamps.append((u, -4.6, 5.2, 3.2)); i.lathe('lamp', u, -4.6, [(0.0, 5.05), (0.16, 5.15), (0.2, 5.3), (0.06, 5.45)], 0xffe9c4, 8, cap=False); i.bar('lit render', (u, -4.6, 5.45), (u, -4.6, AISLE), 0.02, 0.02, 0x4a3a30, 'az')
# the stage at the hall's west end; long tables on both sides of the way down its middle
stage(i, Line((15.3, -19.8), (15.3, -10.0), (1, 0)), 0.2, 9.6, 4.0, 0.9, 8.6, RED, back=0x5c4a58)
tables(i, 21.0, 46.0, -12.9, -10.6, 2.5, 0x9a7552); tables(i, 21.0, 43.5, -19.3, -17.0, 2.5, 0x9a7552)
# the bar along the street side under the low ceiling, its barrels and shelves
bar_ = Line((17.0, -0.4), (47.0, -0.4), (0, -1)); s0 = min(bar_.at(20.0, 0), bar_.at(33.0, 0)); counter(i, bar_, s0, s0 + 13.0, 0x7d5a42, 0xe9dcc0, 1.3, 1.95, 1.1, 'lit boards', solid=True)
for j in range(5): u = 20.6 + j * 2.9; i.lathe('lit wood', u, -0.95, [(0.32, Y), (0.42, Y + 0.45), (0.32, Y + 0.9), (0.0, Y + 0.9)], 0x8a6242, 10, cap=False); [i.lathe('lit render', u, -0.95, [(r, y), (r + 0.01, y + 0.06)], 0x4a4644, 10, cap=False) for r, y in ((0.375, Y + 0.18), (0.375, Y + 0.66))]
for u in (37.0, 41.0, 45.0): cafe(i, u, -2.3, 0x9a7552, 4)
# the lawn hall: tables by its walls, the middle a dance floor
for v in (-11.0, -16.5, -22.0, -27.5): table(i, 51.2, v, (0, 1), 2.4, 0.9, CREAM); [chair(i, 51.2 + a, v + b, (-a / abs(a), 0), RED) for a in (-0.8, 0.8) for b in (-0.7, 0.0, 0.7)]; post(51.2, v, 1.15, 1.3, Y + 0.9)
for v in (-11.0, -16.5, -22.0, -27.5): table(i, 58.9, v, (0, 1), 2.4, 0.9, CREAM); [chair(i, 58.9 + a, v + b, (-a / abs(a), 0), GREEN) for a in (-0.8, 0.8) for b in (-0.7, 0.0, 0.7)]; post(58.9, v, 1.15, 1.3, Y + 0.9)
tiles(i, 'lit slabs', box(52.9, -30.5, 57.2, -8.5), Y + 0.012, 1.1, 0xe7d3b4, 1)
# the foyers: a cloakroom's counter, coats, a sofa, tall plants, old posters
counter(i, Line((1.6, -8.6), (1.6, -5.2), (1, 0)), 0, 3.4, 0x7d5a42, 0xe9dcc0, -0.3, 0.3, 1.05, 'lit boards', solid=True); rack(i, 0.9, -6.9, (0, 1), 2.8)
sofa(i, 3.0, -1.2, (0, -1), 2.2, GREEN); post(3.0, -1.2, 1.1, 0.5, Y + 0.8)
for u, v in ((13.8, -1.2), (13.8, -8.0), (50.4, -1.1), (59.8, -1.1), (50.3, -37.6)): plant(i, u, v, 1.7)
WBi = Line(WB.p(0, -0.4), WB.p(WB.L, -0.4), (0, 1))
for u, c in ((5.4, 0xd89a7c), (7.6, 0x8fa7b8), (9.8, 0xc7a5b5), (12.0, 0xb7b98c)): panel(i, WBi, WBi.at(u, 0), Y + 1.5, 1.2, 1.7, c, BEAM, 0.0, 'flat', lambda a, b, c=c: mixed(c, 0xf6ead0, max(0.0, 1 - 2.6 * math.hypot(a - 0.5, b - 0.62))))
back_ = Line(B.p(0, -0.4), B.p(B.L, -0.4), (0, 1)); letters(i, back_, back_.L / 2 - width('KUURSAAL', 0.9) / 2, Y + 4.3, 'KUURSAAL', 0.9, BEAM, 0.05, 'lit render')
finish(power=1.3)
