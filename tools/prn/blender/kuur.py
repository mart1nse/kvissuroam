"""The Kuursaal on Mere puiestee in Pärnu, its rooms one drives into. Run: <venv python> tools/prn/blender/kuur.py

Its outside stays the painted one (src/world/prn/kuursaal.js, after street photographs). The three doors are where they are: the arched one under the board
KUURSAAL in the corner pavilion, the square one of the other pavilion, and the pair at the far end of the lawn side, one gate here; all are wider than
in life. The big tavern hall is made after photographs of it (visitparnu.com, visitestonia.com): the bar across its end under a gallery with turned
balusters, square posts with low boarded walls between it and the aisle, brown boards up to a row of high windows between dark timbers, a violet ceiling
with roses between beams, lamps of glass cups, antlers and shelves of mugs, trestle tables and chairs with hearts. The outline and the heights follow the
roofs of the survey. Guessed: how the hall lies in the house (no plan was found), and the hall on the lawn side, which is the same tavern's here."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                 # noqa: E402,F403

SAGE, CREAM, BEAM, BOARDS, FLOOR, PLASTER, VIOLET, TOPS = 0xa9c79a, 0xf5f2ea, 0x573a2c, 0x83553f, 0xa08c74, 0xf0e6cd, 0xa88aa6, 0xa9683c
Y, AISLE, FLAT = 3.05, 5.85, 9.42                                      # (the floor; the low rooms' ceiling; the tavern's)
OUT = [(0, 0), (61.0, 0), (61.0, -38.8), (49.1, -38.8), (49.1, -20.2), (14.9, -20.2), (14.9, -9.2), (0, -9.2)]
begin('kuur', (2558.3, 3010.6), (2607.6, 3046.6), OUT, Y, AISLE, 5.6, 6.6, city='prn')
kept(); thick(0.4)
side = lambda u, v: front(u, v, H.F)
F, E, B, EI, HB, HW, WB, W = (side(*q) for q in ((30, 0), (61, -20), (55, -38.8), (49.1, -30), (30, -20.2), (14.9, -15), (7, -9.2), (0, -4)))
over = roof_over(212, 2594, 3012); i = kit('in')

# ---------------------------------------------------------------- the doors
main = gate('arched door', F, F.at(55.3, 0), 2.7, 2.95, 0.7, far=2.6, wood=0x7d6a5c, trim=CREAM, wall=SAGE, inwall=PLASTER, band=0.24)
west = gate('west door', F, F.at(7.45, 0), 2.7, 2.7, 'flat', far=2.6, wood=0x5a5048, trim=CREAM, wall=SAGE, inwall=PLASTER, band=0.24)
lawn = gate('lawn door', E, E.at(61, -36.6), 3.0, 2.6, 'flat', far=2.6, wood=0x8a6c58, trim=CREAM, inwall=PLASTER, band=0.2)

# (the board stands in the gap of the balustrade over the arched door)
board(kit('shell'), F, F.at(55.3, 0), 8.15, 'KUURSAAL', 0.5, 0x6b6a3e, 0xe8d58c, 0.2, 0.14, 0.08)
# ---------------------------------------------------------------- floors and ceilings
LAWN, HALL = box(49.5, -38.4, 60.6, -6.4), box(15.3, -19.8, 48.9, -10.0)
worn = lambda a, b: dim(FLOOR, 0.96 + 0.08 * rnd.random())
hall(H.inside.difference(box(-1, -9.5, 14.7, 1)).difference(box(49.3, -6.2, 62, 1)), 'lit boards', worn, None, 1.5)
hall(H.inside.intersection(box(-1, -9.5, 14.7, 1)), 'lit slabs', 0xcdbfa6, CREAM, 1.3, cy=6.2); hall(H.inside.intersection(box(49.3, -6.2, 62, 1)), 'lit slabs', 0xcdbfa6, CREAM, 1.3, cy=6.2)
AIS = box(15.1, -9.5, 48.9, -0.4); hall(AIS, None, ceil=0xe9dcc0, cy=AISLE)
mid = lambda x, c, half, lo, hi, flat_: lo + (hi - lo) * min(1.0, max(0.0, (half - abs(x - c)) / (half - flat_)))
tall = lambda u, v: mid(u, 55.2, 5.7, 7.7, 11.3, 1.0); vault(LAWN, tall, 1.5, 0x9a6f55, 'lit boards')
for n, p, f in (('the hall', HALL, FLAT), ('the lawn hall', LAWN, tall), ('the aisle', AIS, AISLE), ('the foyer', box(0.4, -8.8, 14.7, -0.4), 6.2), ('the corner', box(49.5, -6.2, 60.6, -0.4), 6.2)): under(over, n, p, f)

# ---------------------------------------------------------------- the walls inside, with the windows the street sees
OPS = {id(l): [] for l in H.F}
def win(l, s, w, y0, y1, **o): q = Op(s, w, y0, y1, 'flat'); OPS[id(l)].append(q); window(l, q, PLASTER, frame=0x6f5646, across=2, rows=0.7, out=False, inwall=PLASTER, din=0.24, **o); a, b = H.T, l; [l.block(i, 'lit wood', s - w / 2 - 0.12, s + w / 2 + 0.12, -a - 0.07, -a, y, y + 0.12, BEAM, 'o') for y in (y0 - 0.12, y1)]; [l.block(i, 'lit wood', x, x + 0.12, -a - 0.07, -a, y0, y1, BEAM, 'otb') for x in (s - w / 2 - 0.12, s + w / 2)]
for j in range(11): win(F, F.at(14.9 + 34.7 * (j + 0.5) / 11, 0), 1.3, Y + 1.0, Y + 2.3)
for u in (2.2, 12.6, 51.5, 59.0): win(F, F.at(u, 0), 1.7, Y + 0.95, Y + 2.7)
for j in range(12): win(E, 0.6 + (j + 0.5) * 34.6 / 13 if E.p(0)[1] > -1 else E.L - (0.6 + (j + 0.5) * 34.6 / 13), 1.24, Y + 1.2, Y + 3.2)
for v in (-24, -28, -32, -36): win(EI, EI.at(49.1, v), 1.2, Y + 1.2, Y + 3.0)
DADO, HIGHER = (0.88, BOARDS, 'lit boards'), (1.08, BOARDS, 'lit boards')
lining(F, OPS[id(F)] + [main, west], Y, 6.5, PLASTER, dado=DADO); lining(E, OPS[id(E)] + [lawn], Y, 7.9, PLASTER, dado=HIGHER); lining(EI, OPS[id(EI)], Y, 7.9, PLASTER, dado=HIGHER)
p, q = H.span[id(B)]; a, b = sorted((B.at(56.2, -38), B.at(54.2, -38))); lining(B, [], Y, [(p, 7.9), (a, 11.5), (b, 11.5), (q, 7.9)], PLASTER, dado=HIGHER)
lining(HW, [], Y, FLAT + 0.1, 0x565d4a); lining(WB, [], Y, 6.4, PLASTER, dado=HIGHER); lining(W, [], Y, 6.4, PLASTER, dado=HIGHER)
# between the foyers and the rooms behind them, and into the lawn hall
arches(Line((14.7, -8.8), (14.7, -0.4), (-1, 0)), 0.4, [Op(4.3, 4.6, Y, Y + 2.6, 'flat')], Y, 6.4, None, PLASTER, trim=BEAM, band=0.2)
arches(Line((49.1, -19.8), (49.1, -0.4), (-1, 0)), 0.4, [Op(5.0, 5.0, Y, Y + 3.0, 'flat'), Op(15.2, 4.6, Y, Y + 2.6, 'flat')], Y, [(0, FLAT + 0.1), (9.9, FLAT + 0.1), (9.9, 6.1), (19.4, 6.1)], [(0, 7.9), (19.4, 7.9)], PLASTER, trim=BEAM, band=0.2)
arches(Line((49.5, -6.4), (60.6, -6.4), (0, -1)), 0.3, [Op(5.6, 8.4, Y, Y + 2.9, 'flat')], Y, [(0, 7.9), (4.7, 11.5), (6.7, 11.5), (11.1, 7.9)], 6.4, PLASTER, trim=BEAM, band=0.2)
solid(6.5)

# ---------------------------------------------------------------- the tavern: posts and low boarded walls, boards over them, a row of high windows, the violet ceiling
S0, S1, BAY = -10.0, -19.8, 4.2; BU = [15.3 + BAY * j for j in range(9)]; STREET, YARD = Line((48.9, S0), (15.3, S0), (0, -1)), Line((15.3, S1), (48.9, S1), (0, 1))
ARC = Line((15.3, -9.5), (48.9, -9.5), (0, 1)); OPEN = (2, 5); LOWW, BAND, CLER = 1.12, Y + 4.25, (Y + 4.5, Y + 6.05)
arches(ARC, 0.5, [Op(BAY * (j + 0.5), BAY - 0.42, Y, Y + 2.5, 'flat') for j in range(8)], Y, 6.1, Y + 2.8, BEAM, 'lit wood')
for l in (STREET, YARD):                                               # (what the hall's two long sides have over the posts)
    ops = [Op(l.at(u + BAY / 2 + d, S0 if l is STREET else S1), 0.78, *CLER, 'flat') for u in BU[:-1] for d in (-0.72, 0.72)]
    inner(l, ops, Y + 2.8, FLAT + 0.1, PLASTER, dado=(BAND - Y - 2.8, BOARDS, 'lit boards'))
    for o in ops:
        c = 0.12; edge(i, 'lit render', l, o.pts(), 0.0, -c, PLASTER); sheet(i, 'lamp', l, o.poly(), lambda u, v, y: mixed(DUSK[0], DUSK[1], (y - CLER[0]) / 1.55), -c, size=9, lit=True); l.block(i, 'lit render', o.s - 0.025, o.s + 0.025, -c, -c + 0.04, o.y0, o.y1, CREAM, 'itb'); l.block(i, 'lit render', o.s - 0.39, o.s + 0.39, -c, -c + 0.04, o.y0 + 1.0, o.y0 + 1.05, CREAM, 'iaz'); lamp(*l.p(o.s, 0.35), (o.y0 + o.y1) / 2, 0.5)
        for x in (o.s - 0.53, o.s + 0.39): l.block(i, 'lit wood', x, x + 0.14, 0.0, 0.05, BAND, FLAT, BEAM, 'itb')
    for y, h, o in ((Y + 2.8, 0.2, 0.07), (BAND, 0.18, 0.09), (CLER[1], 0.16, 0.06), (FLAT - 0.24, 0.24, 0.14)):
        for j in range(8): l.block(i, 'lit wood', BAY * j, BAY * (j + 1), 0.0, o, y, y + h, BEAM, 'iaz')
    for j in range(9): a, b = max(0.0, BAY * j - 0.21), min(l.L, BAY * j + 0.21); l.block(i, 'lit wood', a, b, 0.0, 0.1, Y if l is YARD else Y + 2.5, FLAT, BEAM, 'ib')
    for j in range(8):
        s = BAY * (j + 0.5)
        if j % 2 == (l is YARD): antlers(i, l, s - 1.0, Y + 3.45, 0.8); antlers(i, l, s + 1.05, Y + 3.6, 0.6); panel(i, l, s, Y + 3.2, 0.7, 0.62, mixed(0x8f8a5e, 0xd9c08a, rnd.random()), 0xa98a4a, 0.0)
        else: ledge(i, l, s - 1.1, s + 1.1, Y + 3.45, BEAM); antlers(i, l, s, Y + 3.85, 0.55)
for j in range(8):                                                     # (the low walls between the posts, two bays open to drive through; across the hall the same before the wall)
    u0, u1 = BU[j] + 0.21, BU[j + 1] - 0.21; l = Line((u0, -9.75), (u1, -9.75), (0, 1))
    if j not in OPEN: l.block(i, 'lit boards', 0, l.L, -0.09, 0.09, Y, Y + LOWW, 0xa06a45, 'baz'); l.block(i, 'lit wood', 0, l.L, -0.14, 0.14, Y + LOWW, Y + LOWW + 0.07, BEAM, 'az'); post((u0 + u1) / 2, -9.75, l.L / 2, 0.1, Y + LOWW + 0.1)
    a, b = BAY * j + 0.21, BAY * (j + 1) - 0.21; YARD.sheet(i, 'lit boards', a, b, Y, Y + LOWW, 0xa06a45, 0.0); YARD.block(i, 'lit wood', a, b, 0.0, 0.16, Y + LOWW, Y + LOWW + 0.07, BEAM, 'iaz'); YARD.sheet(i, 'lit render', a, (a + b) / 2, Y + LOWW, Y + 2.5, 0xb87f68, 0.0); YARD.sheet(i, 'lit render', (a + b) / 2, b, Y + LOWW, Y + 2.5, 0xb87f68, 0.0); YARD.block(i, 'lit wood', a, b, 0.0, 0.1, Y + 2.5, Y + 2.8, BEAM, 'iaz')
    ledge(i, YARD, a + 0.3, b - 0.3, Y + 1.9, BEAM) if j % 2 else pictures(i, YARD, a, b, Y + 1.45, 0.7, 0.62, 0.45, (0xa9b08a, 0xc9a06f, 0x8c9aa0), 0x9a7a3e)
    for e, l in ((1, YARD), (-1, STREET)):                             # (the braces under the ceiling's beams)
        for u in (BU[j] if j else None,): i.bar('lit wood', (u, S1 + 0.1, FLAT - 1.45), (u, S1 + 1.35, FLAT - 0.3), 0.2, 0.2, BEAM, 'az') if u and e > 0 else i.bar('lit wood', (u, S0 - 0.1, FLAT - 1.45), (u, S0 - 1.35, FLAT - 0.3), 0.2, 0.2, BEAM, 'az') if u else None
def rose(u, v, su, sv, y):
    """A corner of a painted ceiling: a rose and its leaves."""
    for a, r, w, c in ((0.45, 0.62, 0.15, 0x7c8a66), (1.12, 0.62, 0.15, 0x7c8a66), (0.78, 0.86, 0.2, 0xd98f9a)): q = [(0.18, 0), (r * 0.6, w), (r, 0), (r * 0.6, -w)]; i.face('lit render', [(u + su * (x * math.cos(a) - z * math.sin(a)), v + sv * (x * math.sin(a) + z * math.cos(a)), y) for x, z in q], c, (0, 0, -1))
    i.face('lit render', [(u + su * (0.3 + 0.2 * math.cos(t)), v + sv * (0.3 + 0.2 * math.sin(t)), y - 0.004) for t in np.arange(0, 6.2, 1.05)], 0xe3a7a4, (0, 0, -1))
VS = [S1, S1 + 3.27, S0 - 3.27, S0]; tiles(i, 'lit render', HALL, FLAT, 1.4, lambda a, b: dim(VIOLET, 0.96 + 0.08 * rnd.random()), -1)
for j in range(8):
    if j: i.bar('lit wood', (BU[j], S1, FLAT - 0.15), (BU[j], S0, FLAT - 0.15), 0.3, 0.3, BEAM, 'azt')
    for v0, v1 in zip(VS, VS[1:]):
        a, b, c, d = BU[j] + 0.42, BU[j + 1] - 0.42, v0 + 0.32, v1 - 0.32; tiles(i, 'lit render', box(a, c, b, d).difference(box(a + 0.07, c + 0.07, b - 0.07, d - 0.07)), FLAT - 0.012, 9, 0xd9b3ab, -1)
        for su, sv, u, v in ((1, 1, a, c), (-1, 1, b, c), (1, -1, a, d), (-1, -1, b, d)): rose(u + su * 0.1, v + sv * 0.1, su, sv, FLAT - 0.014)
for v in VS[1:-1]: [i.bar('lit wood', (a, v, FLAT - 0.07), (b, v, FLAT - 0.07), 0.16, 0.14, BEAM, 'azt') for a, b in zip(BU, BU[1:])]
for j in (2, 4, 6): [cups(i, BU[j] + BAY / 2, v, FLAT - 1.9, FLAT, 0.55, 5, power=2.6) for v in (-12.9, -16.9)]

# ---------------------------------------------------------------- the bar across the hall's end, the gallery over it
bar_, G0, G1 = Line((15.3, S1), (15.3, S0), (1, 0)), Y + 2.85, 19.5; L = bar_.L
tiles(i, 'lit boards', box(15.3, S1, G1, S0), G0, 1.6, 0x6a4a38, -1); tiles(i, 'lit boards', box(15.3, S1, G1, S0), G0 + 0.25, 2.4, 0x7a5a44, 1)
gal = Line((G1, S1), (G1, S0), (1, 0)); gal.block(i, 'lit wood', 0, L, -0.2, 0.04, G0 - 0.08, G0 + 0.3, BEAM, 'i'); gal.block(i, 'lit boards', 0, L, -0.06, 0.0, G0 + 0.3, G0 + 1.05, BOARDS, 'b'); gal.block(i, 'lit wood', 0, L, -0.12, 0.06, G0 + 1.05, G0 + 1.17, BEAM); balusters(i, gal, 0, L, G0 + 1.17, 0.85, -0.03, BOARDS, 0.27, 0.055)
panel(i, gal, 2.4, G0 + 0.42, 0.8, 0.55, 0xb99a62, 0xb08f4a, 0.0); antlers(i, gal, 5.0, G0 + 0.6, 0.7); antlers(i, gal, 7.6, G0 + 0.6, 0.6)
for s in (0.2, 3.35, 6.45, L - 0.2): u, v = gal.p(s, -0.1); i.box('lit wood', u - 0.13, u + 0.13, v - 0.13, v + 0.13, Y, G0, BEAM, 'tb')
bar_.block(i, 'lit boards', 0.5, L - 1.7, 2.9, 3.6, Y, Y + 1.08, 0x4f3024, 'bi'); bar_.block(i, 'lit wood', 0.4, L - 1.6, 2.8, 3.72, Y + 1.08, Y + 1.15, 0x7a4c33, ''); n = 11
for j in range(n): a = 0.5 + (L - 2.2) * j / n; bar_.block(i, 'lit wood', a, a + 0.09, 3.6, 3.64, Y, Y + 1.08, 0x7a4c33, 'itb'); bar_.sheet(i, 'lit wood', a + 0.2, a + (L - 2.2) / n - 0.1, Y + 0.2, Y + 0.9, 0x5f3a2a, 3.605)
bar_.sheet(i, 'lamp', 0.3, L - 0.3, Y + 2.0, G0 - 0.05, 0xd9b36a, 0.03, True)
for a, b in ((0.4, 3.2), (3.5, 6.3), (6.6, 9.4)): bottles(i, bar_, a, b, Y + 1.0, 4, 0.41); bar_.block(i, 'lit wood', a - 0.05, b + 0.05, 0.0, 0.5, Y, Y + 0.95, 0x6b4430, 'ib')
sheet(i, 'lit wood', bar_, Polygon([(3.7, G0 - 0.12), (3.7, Y + 2.35), (4.2, Y + 2.35), (4.5, Y + 2.2), (5.3, Y + 2.2), (5.6, Y + 2.35), (6.1, Y + 2.35), (6.1, G0 - 0.12)]), 0x8a5a3a, 0.44, size=9)
for s in (1.0, 2.6, 4.2, 5.8, 7.4): i.lathe('lit render', *bar_.p(s, 3.2), [(0.05, Y + 1.15), (0.04, Y + 1.4), (0.07, Y + 1.5), (0.0, Y + 1.56)], BRASS, 6, cap=False)
for s in (1.2, 3.4, 5.6, 7.8): bell(i, *bar_.p(s, 2.4), Y + 2.2, G0, 0.16, power=4.0)
for s in (2.0, 5.0, 8.0): bell(i, *bar_.p(s, 2.6), G0 + 2.3, FLAT, 0.18, power=1.6)
post(*bar_.p(L / 2 - 0.55, 1.85), L / 2 - 0.55, 1.9, G0 + 1.9, bar_.d); post(*bar_.p(L - 0.2, 4.1), 0.16, 0.16, G0, bar_.d)

# ---------------------------------------------------------------- what stands there: trestle tables with benches, chairs with hearts
def board_table(u, v, w=2.6, way=(1, 0), ends=(1, 1)):
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); l.block(i, 'lit boards', 0, w, -0.42, 0.42, Y + 0.7, Y + 0.76, TOPS, 'b'); l.block(i, 'lit wood', 0.5, w - 0.5, -0.03, 0.03, Y + 0.3, Y + 0.42, dim(TOPS, 0.7), 'baz')
    for s in (0.4, w - 0.4): [i.bar('lit wood', l.P(s, o * 0.6, Y + 0.7), l.P(s, o, Y), 0.09, 0.09, dim(TOPS, 0.75), 'az') for o in (-0.36, 0.36)]
    for o in (-0.74, 0.74):
        l.block(i, 'lit wood', 0.2, w - 0.2, o - 0.15, o + 0.15, Y + 0.42, Y + 0.47, TOPS, 'b'); [l.block(i, 'lit wood', s, s + 0.07, o - 0.11, o + 0.11, Y, Y + 0.42, dim(TOPS, 0.7), 'tb') for s in (0.45, w - 0.52)]
    [country(i, *l.p(-0.42 if e < 0 else w + 0.42), (-way[0], -way[1]) if e < 0 else way, dim(TOPS, 0.95)) for e, on in ((-1, ends[0]), (1, ends[1])) if on]
    i.box('lit render', u - 0.06, u + 0.06, v - 0.02, v + 0.02, Y + 0.76, Y + 0.98, 0xf0e2d6, 'b'); i.lathe('lit render', u + 0.3, v + 0.12, [(0.045, Y + 0.76), (0.05, Y + 0.92), (0.03, Y + 0.92)], 0xe3b45c, 6, cap=False); post(u, v, w / 2 + 0.3, 0.85, Y + 0.85, way)
for u in (22.3, 26.6, 30.9, 35.2, 39.5): board_table(u, -11.35, 2.4); board_table(u, -18.4, 2.4)
for u in (18.1, 21.2, 24.3, 27.4, 30.5, 33.6, 36.7, 39.8, 42.9): board_table(u, -1.75, 1.9, (0, 1), (0, 1))
for u in range(8): i.bar('lit wood', (BU[u] or 0, -9.5, AISLE - 0.12), (BU[u], -0.4, AISLE - 0.12), 0.2, 0.24, BEAM, 'az') if u else None
for j in range(8): [bell(i, BU[j] + BAY / 2, v, Y + 2.05, AISLE, 0.19, power=2.1) for v in (-1.9, -7.2)]
# the lawn hall: the same tavern under an open roof
for j in range(7): truss(i, (49.5, -9.4 - 4.3 * j), (60.6, -9.4 - 4.3 * j), 7.5, 3.3, BEAM, 0.24)
for l, u in ((E, 60.6), (EI, 49.5)):
    n_ = Line((u, -38.4), (u, -6.4), (-1 if u > 55 else 1, 0))
    for y, h, o in ((Y + 1.08, 0.1, 0.05), (Y + 3.35, 0.2, 0.08), (7.5, 0.24, 0.1)): [n_.block(i, 'lit wood', 4.0 * j, 4.0 * j + 4.0, 0.0, o, y, y + h, BEAM, 'iaz') for j in range(8) if u > 55 or y > Y + 2 or j < 4]
    for j in range(8): n_.block(i, 'lit wood', 1.0 + 4.3 * j - 0.09 + 0.0, 1.0 + 4.3 * j + 0.09, 0.0, 0.07, Y + 3.55, 7.5, BEAM, 'itb') if 1.0 + 4.3 * j < 31.8 else None
    for j in range(6): antlers(i, n_, 3.2 + 4.3 * j, Y + 3.85, 0.7) if j % 2 else ledge(i, n_, 2.3 + 4.3 * j, 4.1 + 4.3 * j, Y + 3.75, BEAM)
for v in (-13.7, -22.3, -30.9): cups(i, 55.05, v, 6.0, 7.4, 0.95, 8, power=4.2)
for v in (-10.6, -14.6, -18.6, -22.6, -26.6): board_table(51.7, v, 2.4); board_table(58.4, v, 2.4)
board_table(51.7, -30.6, 2.4); board_table(51.7, -34.4, 2.4)
# the foyers: a cloakroom's counter, coats, a bench, tall plants, old views of the resort
for u in (4.2, 10.8): cups(i, u, -4.6, 5.2, 6.2, 0.55, 5, power=2.6)
cups(i, 55.0, -3.2, 5.3, 6.2, 0.6, 6, power=3.4)
for a in (3.6, 7.4, 11.2): i.bar('lit wood', (a, -8.8, 6.1), (a, -0.4, 6.1), 0.18, 0.2, BEAM, 'azt')
for a in (52.3, 55.05, 57.8): i.bar('lit wood', (a, -6.2, 6.1), (a, -0.4, 6.1), 0.18, 0.2, BEAM, 'azt')
counter(i, Line((1.6, -8.6), (1.6, -5.2), (1, 0)), 0, 3.4, BOARDS, 0x7a4c33, -0.3, 0.3, 1.05, 'lit boards', solid=True); rack(i, 0.9, -6.9, (0, 1), 2.8)
bench(i, 3.0, -1.1, (1, 0), 2.2, TOPS, True)
for u, v in ((13.8, -1.2), (13.8, -8.0), (50.4, -1.1), (59.8, -1.1)): pot(i, u, v, 1.9, 0.3)
WBi = Line(WB.p(0, -0.4), WB.p(WB.L, -0.4), (0, 1))
for u, c in ((5.4, 0xd8b98c), (7.6, 0x9fb0b0), (9.8, 0xc7a98f), (12.0, 0xb7b98c)): panel(i, WBi, WBi.at(u, 0), Y + 1.5, 1.2, 1.5, c, BEAM, 0.0, 'flat', lambda a, b, c=c: mixed(c, 0xf6ead0, max(0.0, 1 - 2.6 * math.hypot(a - 0.5, b - 0.62))))
back_ = Line(B.p(0, -0.4), B.p(B.L, -0.4), (0, 1)); letters(i, back_, back_.L / 2 - width('KUURSAAL', 0.9) / 2, Y + 4.1, 'KUURSAAL', 0.9, BEAM, 0.05, 'lit render')
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(power=1.3)
