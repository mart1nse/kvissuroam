"""Riga Cathedral from inside: in by the west door under the tower or by the porch on the square, and through. Its plan is the real one as far as it is written down
(medievalheritage.eu): the tower's room with a chapel on each side of it, a nave of four square bays between two aisles, chapels along both, a transept with a shallow apse
in each arm, the chancel and its round end; ribbed vaults on cross-shaped pillars, the great organ on its loft in the west. The windows stand where doms.py has them on the fronts.
Vault heights, colours of the glass and what stands on the floor are made up. The west door is 3.4 m wide where the real one is some 2.6.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/domsin.py"""
from inside import *

F0, VN, VS = 4.9, -4.85, 5.35; PALE, WARM = 0xf2ecdf, 0xe9dcc8
ring_ = lambda u, v, ru, rv, n, a=90: [(u + ru * math.cos(math.radians(q)), v + rv * math.sin(math.radians(q))) for q in [-a + 2 * a * i / n for i in range(n + 1)]]
IN = [(-5.2, -17.5), (8.6, -17.5), (8.6, -18.2), (62.4, -18.2), (62.4, -14.3), *ring_(63.2, -12.1, 1.1, 2.0, 3, 80), (62.4, -9.9), (62.4, -5.5), (76.0, -5.5), (76.0, -3.7), *ring_(76.6, 0.55, 3.9, 4.0, 6), (76.0, 4.8), (76.0, 6.6), (61.8, 6.6), (61.8, 12.4), *ring_(62.5, 14.2, 1.1, 1.7, 3, 80), (61.8, 16.0), (61.8, 18.4), (47.8, 18.4), (47.8, 21.7), (8.6, 21.7), (8.6, 18.5), (-5.2, 18.5)]
start('doms', (341.5, 268.4), 10.8, IN, F0, 23.0, 17.0)
k = kit('in'); PU = [7.7, 18.1, 28.6, 39.0, 49.5]; DN = [8.6, 18.1, 23.2, 27.4, 32.5, 38.4, 44.0, 49.5]; DS = [8.6, 14.4, 19.0, 23.9, 28.9, 33.9, 38.8, 43.7, 47.8]
print('ground inside', [round(land(u, v), 2) for u, v in ((-4, 0), (20, 0), (40, 0), (60, 0), (72, 0), (14, -15), (30, 18), (14, -23), (-9, 0))])

west = way('west', (-5.2, 0), 3.4, 1.5, 3.0, head=3.3, part='lit slabs', col=STONE, seen=0.3)
north = way('north', (14.6, -18.2), 3.4, 3.4, 3.0, spring=2.2, rise=2.1, part='lit slabs', col=STONE, seen=2.7)
W1 = [(u, -18.2, 2.5, 8.0, 14.2, dict(rise=1.7)) for u in (46.4, 41.5, 35.3, 29.8)] + [(25.1, -18.2, 1.5, 8.4, 13.6, dict(lights=2)), (57.9, -18.2, 1.5, 9.4, 16.9, dict(rise=0.75, lights=2)), (54.9, -18.2, 1.5, 9.4, 16.9, dict(rise=0.75, lights=2)), (-5.2, -12.4, 2.1, 8.9, 14.8, dict(lights=2)), (-5.2, 12.4, 2.5, 9.3, 15.6)]
W1 += [(u, -17.5, 1.7, 9.9, 14.8, dict(lights=2)) for u in (-0.5, 1.8)] + [(u, 18.5, 1.7, 9.9, 14.8, dict(lights=2)) for u in (-0.5, 1.8)] + [(u, 21.7, w, 7.4, 13.7, dict(rise=1.35, lights=n)) for u, w, n in ((16.65, 1.95, 2), (21.6, 2.5, 3), (26.05, 2.5, 3), (31.65, 2.5, 3), (36.05, 2.5, 3), (41.5, 2.5, 3), (45.9, 2.5, 3))]
W1 += [(u, v, 1.5, 12.0, 16.4, dict(rise=0.75, lights=2)) for u in (66.8, 70.3) for v in (-5.5, 6.6)] + [(61.8, 9.8, 1.4, 11.0, 15.8, dict(rise=0.7, lights=2)), (64.3, -12.1, 1.1, 8.6, 11.8, dict(rise=0.55, lights=1)), (63.6, 14.2, 0.95, 8.0, 10.8, dict(rise=0.48, lights=1))]
for i, l in enumerate(H.G):                                                 # (the great apse: a window in every second of its sides)
    m = l.p(l.L / 2)
    if m[0] > 76.5 and round((math.degrees(math.atan2(m[1] - 0.55, m[0] - 76.6)) + 75) / 30) % 2 == 1: W1.append((*m, 1.3, 9.0, 13.4, dict(rise=0.65, lights=2, pal=1)))
top = lambda l: 23.0 if l.p(l.L / 2)[0] > 47 else 17.2
walls_(k, W1, top, 'lit render', PALE, base=(1.5, 'lit slabs', STONE), holes=[((-5.2, 0), west), ((14.6, -18.2), north)], case=('lit brick', BRICKL))
tiles(k, 'lit slabs', H.poly, F0, 1.8, cells(1.8, (0xd6cabb, 0xc2b2a4, 0xcdbfae)), 1)

# the nave's walls on their four arches, a pale frieze over them; the chapels' own arches
for v, n in ((VS, (0, -1)), (VN, (0, 1))):
    l = line((-5.2, v), (49.5, v), n); arcade_(k, l, 1.45, [u + 5.2 for u in PU], 1.0, F0, 10.2, 5.6, 21.0, 'lit render', PALE, edge=('lit brick', BRICK), both_=17.0, y0=10.4)
    for u in PU[1:-1]: pier(k, u, v + math.copysign(0.72, v), 1.25, F0, 10.6, arm=0.68)
    for u in PU[1:-1]: k.box('lit brick', u - 0.36, u + 0.36, *sorted((v, v - math.copysign(0.34, v))), 10.6, 15.4, BRICK, 'b')
    for i in range(27): u = 8.8 + 1.5 * i; plate(k, l, Polygon(pts(u + 5.2, 0.8, 16.4, 17.0, 0.5, 3)), 'lit render', 0xdcc3a4, 9, 0.03)
for i, (a, b) in enumerate(zip(PU, PU[1:])): vault(k, a, b, VN, VS, 14.8, 7.0, PALE, sides_='we' if i == 0 else 'e')
for v, D, n in ((-12.4, DN, (0, 1)), (13.0, DS, (0, -1))):
    l = line((-5.2, v), (49.5, v), n); arcade_(k, l, 0.9, [d + 5.2 for d in D], 0.5, F0, 9.4, 3.2, 17.0, 'lit render', WARM, edge=('lit brick', BRICKL), y0=9.6)
    for u in D[1:-1]: pier(k, u, v + math.copysign(0.45, v), 0.55, F0, 9.7, shaft=False)
    w = (-18.2, -13.3) if v < 0 else (13.9, 21.7)
    for a, b in zip(D, [*D[1:-1], 49.1]): vault(k, a, b, *w, 10.4, 5.4 if v < 0 else 5.6, PALE, BRICKL, w=0.26, n=3)
for v0, v1 in ((-12.4, VN - 1.45), (VS + 1.45, 13.0)):
    for a, b in zip(PU, PU[1:]): vault(k, a, b, v0, v1, 10.4, 5.8, PALE, sides_='e')
# the tower's room, the organ over the way out of it, a chapel on each side
for e, v0, v1 in ((-1, -6.7, VN), (1, VS, 7.2)):
    k.box('lit render', -5.2, 7.0, v0, v1, F0, 17.2, PALE, 'btw'); post(0.9, (v0 + v1) / 2, 6.1, (v1 - v0) / 2, 17)
    pier(k, 7.7, (v0 + v1) / 2, 1.0, F0, 14.8, arm=1.0, shaft=False)
l = line((8.4, VN), (8.4, VS), (1, 0)); P = pts(l.L / 2, 7.2, F0, 7.4, 2.9, 5); R = box(0, F0, l.L, 22.0).difference(Polygon(P)); plate(k, l, R, 'lit render', PALE); plate(k, line((7.0, VN), (7.0, VS), (-1, 0)), R.intersection(box(-9, 0, 99, 15)), 'lit render', PALE); reveal(k, l, P, 0, -1.4, 'lit brick', BRICK); casing(k, l, P, 0.4, 0.07, 'lit brick', BRICK)
for v in (-4.2, 4.7): post(7.7, v, 0.7, 0.85, 12)
vault(k, -5.2, 7.0, VN, VS, 7.9, 4.6, PALE, sides_='we')
for v0, v1 in ((-17.5, -6.7), (7.2, 18.5)):
    vault(k, -5.2, 7.0, v0, v1, 10.2, 5.8, PALE, sides_='we'); l = line((8.6, v0), (8.6, v1), (1, 0)); P = pts(l.L / 2, 7.6, F0, 9.6, 4.6, 5); R = box(0, F0, l.L, 17.2).difference(Polygon(P)); plate(k, l, R, 'lit render', PALE); plate(k, line((7.0, v0), (7.0, v1), (-1, 0)), R, 'lit render', PALE); reveal(k, l, P, 0, -1.6, 'lit brick', BRICK)
    for v in (v0, v1): e = (l.L - 7.6) / 4; post(7.8, v + (e if v == v0 else -e), 0.8, e, 16)
loft(k, 8.4, 11.6, VN, VS, 11.3, 1, WOODD, WOODL); organ(k, line((8.4, VN), (8.4, VS), (1, 0)), 5.1, 9.6, 11.6, 21.6, 2.4, 0x7a5140, 5)
for v in (-3.9, 4.4): k.lathe('lit wood', 11.2, v, [(0.32, F0), (0.2, F0 + 0.5), (0.17, 10.2), (0.36, 10.9)], WOODD, 8, cap=False); post(11.2, v, 0.3, 0.3, 11)

# the crossing, the two arms of the transept, the chancel and its round end
for u in (49.5, 62.7):
    for v, e in ((VN - 0.72, -1), (VS + 0.72, 1)): pier(k, u, v, 1.35, F0, 14.8, arm=0.75)
vault(k, 49.5, 62.7, VN, VS, 14.6, 7.4, PALE, sides_='we')
for v0, v1, s in ((-18.2, VN - 1.45, 's'), (VS + 1.45, 18.4, 'n')): vault(k, 49.5, 62.4 if v0 < 0 else 61.8, v0, v1, 12.6, 6.8, PALE, sides_='wens')
for v0, v1, w, n in ((-18.2, VN - 1.45, (49.5, 1), 1), (VS + 1.45, 18.4, (49.5, 1), 1)):      # (from the aisles and chapels into the arms: two arches in one wall)
    l = line((49.9, v0), (49.9, v1), (1, 0)); mid = (-12.85 if v0 < 0 else 13.45) - v0; P = [pts(mid / 2, min(4.6, mid - 0.9), F0, 9.2, 3.0, 4), pts((mid + l.L) / 2, min(5.0, l.L - mid - 1.2), F0, 9.8, 3.6, 4)]
    R = box(0, F0, l.L, 20.0).difference(unary_union([Polygon(p) for p in P])); plate(k, l, R, 'lit render', PALE); plate(k, line((49.1, v0), (49.1, v1), (-1, 0)), R.intersection(box(-9, 0, 99, 17)), 'lit render', PALE)
    e = [0, *[q[i][0] for q in P for i in (0, -1)], l.L]; [post(49.5, v0 + (a + b) / 2, 0.42, (b - a) / 2, 16) for a, b in zip(e[::2], e[1::2]) if b - a > 0.05]; [reveal(k, l, p, 0, -0.8, 'lit brick', BRICKL) for p in P]
for v, n, h in ((VN, 1, 5.95), (VS, -1, 5.8)): over(k, line((49.5, v), (62.7, v), (0, n)), 6.6, 12.6, 6.8, h, 22.2, PALE)
over(k, line((62.7, VN), (62.7, VS), (-1, 0)), 6.05, 11.6, 6.6, 6.05, 22.2, PALE)
vault(k, 62.7, 76.0, -5.5, 6.6, 11.6, 6.6, PALE, sides_='we')
A = ring_(76.6, 0.55, 3.9, 4.0, 6); fan(k, A, (76.2, 0.55), 11.0, 4.0, PALE)
l = line((76.0, -5.5), (76.0, 6.6), (-1, 0)); P = pts(6.05, 7.6, F0, 11.0, 3.8, 5); plate(k, l, box(0, F0, l.L, 18.4).difference(Polygon(P)), 'lit render', PALE); casing(k, l, P, 0.36, 0.06, 'lit brick', BRICK)

# what stands in it
for a, b in ((20.4, 26.4), (30.8, 37.0), (41.2, 46.8)):
    for v0, v1 in ((-4.3, -1.5), (2.0, 4.8)): pews(k, a, b, v0, v1, F0, col=0x8a5f48)
rug(k, 12.5, 63.0, -0.7, 1.2, F0, 0x7d6f9c); altar(k, 73.6, 0.55, F0, 3.0, back=6.4)
for u in (23.4, 39.0, 56.1): chandelier(k, u, 0.25, 13.2, 1.8, 21.6 if u < 50 else 21.8, 12)
for u in (12.9, 23.4, 33.8, 44.2):
    for v in (-9.4, 9.9): chandelier(k, u, v, 9.6, 0.95, 16, 6, 8)
chandelier(k, 1.0, 0.25, 9.0, 0.9, 12.3, 7, 8)
for v in (-12, 12): chandelier(k, 56, v, 11.4, 1.0, 19, 6, 8)
# (the pulpit on the third pillar: eight carved sides, a sounding board like a crown over it)
u, v = 39.0, VS - 1.2; k.lathe('lit wood', u, v, [(0.3, F0), (0.22, F0 + 1.6), (1.0, F0 + 2.4), (1.05, F0 + 3.7), (1.15, F0 + 3.75), (1.15, F0 + 3.9)], 0x7a5140, 8, cap=False); k.lathe('lit paint', u, v, [(1.3, F0 + 5.8), (1.35, F0 + 6.1), (0.8, F0 + 6.6), (0.5, F0 + 7.6), (0.2, F0 + 8.0), (0.03, F0 + 9.0)], GILT, 8, cap=False); post(u, v, 1.0, 0.9, F0 + 4)
for i, (u, v, w, h) in enumerate(((20.6, -18.2, 1.8, 4.6), (32.5, -18.2, 1.5, 4.2), (38.4, -18.2, 1.5, 4.2), (44.0, -18.2, 1.5, 4.0), (19.1, 21.7, 1.5, 4.2), (28.9, 21.7, 1.6, 4.4), (38.8, 21.7, 1.6, 4.2), (51.6, -18.2, 1.5, 4.4), (56.0, 18.4, 2.0, 5.2))): l = front(u, v); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); epitaph(k, r, r.at(u, v), F0 + 2.3, w, h, i)
done(power=1.8)
