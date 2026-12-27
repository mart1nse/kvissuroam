"""St Peter's church in Riga from inside: in by the great west door, round the whole church and out again. Its plan is the real one as far as it is written down
(medievalheritage.eu): the square tower's room, a nave of four bays on three pairs of cross-shaped pillars, a chancel of two bays with a many-sided end on
ten square ones, the way round it with its ring of chapels, ribbed vaults; the windows stand where petera.py has them on the fronts. What stands on the floor, the glass's colours
and the vaults' exact heights are made up. The door is 3.1 m wide where the real one is some 2.6.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/peterain.py"""
from inside import *

F0, VN, VS = 6.75, -5.65, 5.25                                         # (the floor; the nave walls' faces)
OUT = [(-6.4, -17.1), (22.1, -17.1), (22.1, -24.35), (32.1, -24.35), (32.1, -17.1), (39.4, -17.1), (39.4, -17.75), (54.0, -17.9), (57.3, -16.8), (62.4, -15.5), (67.4, -12.1), (70.4, -8.1), (71.45, -5.2), (72.35, -1.45), (72.1, 2.0), (69.5, 9.0), (67.1, 12.3), (61.6, 15.6), (56.5, 16.35), (53.2, 17.0), (38.44, 17.0), (38.44, 16.4), (-6.4, 16.4)]
IN = [tuple(p) for p in Polygon(OUT).buffer(-1.2, join_style=2).exterior.coords[:-1]]
start('petera', (617.77, 455.39), -5, IN, F0, 34.0, 22.4)
k = kit('in'); PU = [6.4, 14.5, 22.4, 30.75, 38.75, 47.4, 54.2]; AP = [(54.2, VS), (58.6, 4.9), (61.4, 2.2), (61.4, -2.6), (58.6, -5.3), (54.2, VN)]; T = 1.3
print('ground inside', [round(land(u, v), 2) for u, v in ((-4, 0), (20, 0), (40, 10), (60, 0), (68, 0), (27, -20))])

west = way('west', (-5.2, 0), 3.1, 2.12, 3.0, spring=3.35, rise=1.5, part='lit slabs', col=STONE)
W1 = [(0.1, 15.2, 2.9, 9.2, 19.2), (10.5, 15.2, 2.7, 9.2, 19.2), (18.3, 15.2, 2.5, 9.2, 19.2), (26.6, 15.2, 2.9, 9.2, 19.2), (34.9, 15.2, 2.9, 9.2, 19.2), (41.74, 15.8, 2.05, 9.5, 19.0), (44.44, 15.8, 2.05, 9.5, 19.0), (50.04, 15.8, 2.7, 9.5, 19.2),
      (-0.24, -15.9, 2.7, 9.4, 19.0), (10.5, -15.9, 2.7, 9.4, 19.0), (18.8, -15.9, 2.7, 9.4, 19.0), (27.1, -23.1, 2.7, 9.2, 18.8), (35.6, -15.9, 2.6, 9.3, 18.9), (42.72, -16.5, 2.05, 9.5, 19.0), (45.45, -16.5, 2.05, 9.5, 19.0), (50.7, -16.5, 2.7, 9.5, 19.2), (-5.2, 0, 2.7, 14.3, 19.4, dict(rise=1.35, plain=True)),
      (-5.2, -10.25, 2.1, 13.0, 17.6, dict(rise=1.05, plain=True)), (-5.2, 10.1, 2.1, 13.0, 17.6, dict(rise=1.05, plain=True))]
for l in H.G:                                                               # (the chapels round the choir: a window in each of their sides)
    m = l.p(l.L / 2)
    if m[0] > 54.3 and l.L > 3: W1.append((*m, min(2.3, l.L * 0.5), 9.6, 18.4))
walls_(k, [(u, v, w, a, b, dict(lights=3 if w > 2.2 else 2, **(m[0] if m else {}))) for u, v, w, a, b, *m in W1], 21.5, base=(1.7, 'lit brick', BRICK), holes=[((-5.2, 0), west)], case=('lit brick', BRICKL))
tiles(k, 'lit slabs', H.poly, F0, 1.8, cells(1.8, (0xcfc6ba, 0xb9aea4)), 1)

# the nave and the chancel: walls on pointed arches, windows high up
for v, n in ((VS, (0, -1)), (VN, (0, 1))):
    l = line((-5.2, v), (54.2, v), n); hi = []
    for u, w in ((10.8, 2.1), (18.6, 2.1), (26.6, 2.1), (34.7, 2.1), (43.6, 1.55), (45.7, 1.55), (49.7, 1.55), (51.9, 1.55)): hi.append(window(k, l, u + 5.2, w, 31.0, 34.6, w / 2, 0.8, 2, plain=True, power=5.0))
    arcade_(k, l, T, [0, *[u + 5.2 for u in PU]], 0.8, F0, 12.2, 5.6, 35.6, 'lit render', CHALK, hi, edge=('lit brick', BRICK), both_=21.5, y0=12.2)
    for u in PU[1:-1]: pier(k, u, v + (T / 2 if v > 0 else -T / 2), 1.15, F0, 12.4, arm=0.62)
    for u in PU[1:]:
        for a, b in ((12.4, 19.0), (19.0, 27.0)): k.box('lit brick', u - 0.34, u + 0.34, *sorted((v, v - math.copysign(0.32, v))), a, b, BRICK, 'b')
for i, (a, b) in enumerate(zip(PU, PU[1:])): vault(k, a, b, VN, VS, 26.6, 8.6, sides_='we' if i == 0 else 'e')
fan(k, AP, (54.9, -0.2), 26.6, 8.6)
for a, b in zip(AP, AP[1:]):
    l = line(a, b, (54.9 - (a[0] + b[0]) / 2, -0.2 - (a[1] + b[1]) / 2)); g = window(k, l, l.L / 2, 1.5, 30.0, 33.0, 0.75, 0.6, 2, plain=True, power=5.0); arcade_(k, l, 1.1, [0, l.L], 0.5, F0, 12.2, 5.6, 35.6, 'lit render', CHALK, [g], edge=('lit brick', BRICK), both_=21.5, y0=12.2)
for u, v in AP: pier(k, u, v + math.copysign(0.45, v), 0.72, F0, 12.4)
# the tower: heavy piers, an arch as wide as the nave, its room under a vault of its own
for v in (VS + T / 2, VN - T / 2): pier(k, 6.2, v, 1.3, F0, 26, arm=1.3, shaft=False)
l = line((6.9, VN), (6.9, VS), (1, 0)); P = pts(l.L / 2, 8.6, F0, 17.0, 6.6); R = box(0, F0, l.L, 35.6).difference(Polygon(P)); plate(k, l, R, 'lit render', CHALK); plate(k, line((5.4, VN), (5.4, VS), (-1, 0)), R.intersection(box(-9, 0, 99, 24)), 'lit render', CHALK); reveal(k, l, P, 0, -1.5, 'lit brick', BRICK); casing(k, l, P, 0.4, 0.07, 'lit brick', BRICK)
vault(k, -5.2, 5.4, VN, VS, 16.4, 6.6, sides_='we')
# the aisles, bay by bay; the chapel by the north door; the way round the choir
for v0, v1 in ((VS + T, 15.2), (-15.9, VN - T)):
    vault(k, -5.2, 6.2, v0, v1, 13.4, 6.8, sides_='e')
    for a, b in zip(PU, PU[1:5]): vault(k, a, b, v0, v1, 13.4, 6.8, sides_='e')
    for a, b in zip(PU[4:], PU[5:]): vault(k, a, b, v0 if v0 > 0 else -16.55, 15.8 if v0 > 0 else v1, 13.4, 6.8, sides_='e')
vault(k, 23.3, 30.9, -23.15, -15.9, 13.4, 6.0, sides_='s')
apse = Polygon([(54.2, VS + T), (59.1, 6.0), (62.6, 2.7), (62.6, -3.1), (59.1, -6.4), (54.2, VN - T)]); swept(k, H.poly.intersection(box(54.2, -30, 99, 30)).difference(apse), 13.4, 6.6)

# what stands in it
for a, b in ((16.2, 21.2), (24.2, 29.4), (32.6, 37.2)):
    for v0, v1 in ((-4.9, -2.3), (1.9, 4.5)): pews(k, a, b, v0, v1, F0)
rug(k, 8, 51.5, -0.95, 0.55, F0); altar(k, 55.6, -0.2, F0, 3.0)
for u in (18.6, 34.7, 48.0): chandelier(k, u, -0.2, 15.5, 1.7, 34.6, 12)
for u in (10.5, 26.6, 43.0):
    for v in (11.0, -11.3): chandelier(k, u, v, 12.8, 1.0, 19.6, 6, 8)
for i, (u, v, w, h) in enumerate(((14.4, 15.2, 1.7, 4.2), (22.4, 15.2, 1.8, 4.6), (30.8, 15.2, 1.7, 4.2), (6.3, 15.2, 1.6, 4.0), (6.3, -15.9, 1.7, 4.4), (14.6, -15.9, 1.7, 4.2), (38.0, 15.2, 0.9, 3.0), (47.4, 15.8, 1.7, 4.4), (48.0, -16.5, 1.6, 4.2), (39.0, -16.5, 0.1, 0.1))[:9]): l = front(u, v); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); epitaph(k, r, r.at(u, v), F0 + 2.4, w, h, i)
u, v = 51.6, -3.9                                                       # (the great candlestick of seven arms)
k.lathe('lit paint', u, v, [(0.75, F0), (0.7, F0 + 0.2), (0.16, F0 + 0.4), (0.12, F0 + 1.6), (0.2, F0 + 1.75), (0.1, F0 + 1.9), (0.09, F0 + 3.4)], GILT, 9, cap=False); post(u, v, 0.7, 0.7, F0 + 2.2)
for i in (1, 2, 3):
    P = [(u, v + 0.5 * i * math.sin(q), F0 + 3.4 - 0.55 * i * math.cos(q)) for q in [math.pi / 2 * j / 6 for j in range(-6, 7)]]
    for a, b in zip(P, P[1:]): k.bar('lit paint', a, b, 0.09, 0.09, GILT)
for i in range(-3, 4): k.lathe('lamp', u, v + 0.5 * i, [(0.05, F0 + 3.42), (0.05, F0 + 3.8), (0.08, F0 + 3.88), (0.01, F0 + 4.05)], 0xffe2a8, 5); H.lamps.append((u, v + 0.5 * i, F0 + 4.0, 0.6))
done(power=1.8)
