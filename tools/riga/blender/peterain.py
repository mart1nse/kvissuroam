"""St Peter's church in Riga from inside: in by the great west door, round the whole church and out again. Its plan is the real one as far as it is written down
(medievalheritage.eu): the square tower's room, a nave of four bays on three pairs of cross-shaped pillars, a chancel of two bays with a many-sided end on
ten square ones, the way round it with its ring of chapels, ribbed vaults; the windows stand where petera.py has them on the fronts. How it looks is after some
twenty open photographs of it (Wikimedia Commons): bare red brick from floor to vault, white vaults with stars of thin brick ribs, clear panes in white bars, iron ties across the
nave, the tall oak altar with its spire, rows of brown chairs, the dark pulpit under its dome, gilt arms on the pillars, the iron candlestick of seven arms, the
white tomb behind its iron fence, the stone Roland and the old weathercock on its ball. Where each of those stands to the metre, and the vaults' exact heights, are by eye.
The door is 3.1 m wide where the real one is some 2.6.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/peterain.py"""
from inside import *
import figurines as fg

parts.hold(0.4)
RED, REDL, REDD, WEB, IRON, OAK, OAKD = 0xb06a54, 0xbf7c62, 0x9e5844, 0xfaf5ec, 0x34302e, 0x7d5236, 0x4a2f20; BR = 'lit brick'
FLAT.add(lambda f: f.part == BR and abs(f.n[1]) < 0.02)                 # (the choir's round wall: what is left of it between the windows had its light in corners far apart, in pale and dark triangles)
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
walls_(k, [(u, v, w, a, b, dict(lights=3 if w > 2.2 else 2, plain=True, **{q: e for q, e in (m[0] if m else {}).items() if q != 'plain'})) for u, v, w, a, b, *m in W1], 21.5, BR, RED, base=(0.5, 'lit render', 0xb9ab9c), holes=[((-5.2, 0), west)], case=(BR, REDL))
for u, v, w, h in ((3.4, 15.2, 2.2, 2.3), (14.4, 15.2, 2.4, 2.6), (30.8, 15.2, 2.2, 2.2), (14.6, -15.9, 2.4, 2.4), (47.4, 15.8, 1.6, 2.4)): l = front(u, v); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); r.sheet(k, 'lit render', r.at(u, v) - w / 2, r.at(u, v) + w / 2, F0 + 0.5, F0 + 0.5 + h, WEB, 0.03)      # (white plaster left low on the brick)
artfloor(k, H.poly, F0, 'blocks', 3.6, 0xada8a2, lift=1.2)

# the nave and the chancel: walls on pointed arches, windows high up
for v, n in ((VS, (0, -1)), (VN, (0, 1))):
    l = line((-5.2, v), (54.2, v), n); hi = []
    for u, w in ((10.8, 2.1), (18.6, 2.1), (26.6, 2.1), (34.7, 2.1), (43.6, 1.55), (45.7, 1.55), (49.7, 1.55), (51.9, 1.55)): hi.append(window(k, l, u + 5.2, w, 31.0, 34.6, w / 2, 0.8, 2, plain=True))
    arcade_(k, l, T, [0, *[u + 5.2 for u in PU]], 0.8, F0, 12.2, 5.6, 35.6, BR, RED, hi, edge=(BR, REDL), both_=21.5, y0=12.2)
    for u in PU[1:-1]: pier(k, u, v + (T / 2 if v > 0 else -T / 2), 1.15, F0, 12.4, BR, RED, arm=0.62, base=0xb9ab9c, cap=REDL)
    for u in PU[1:]:
        for a, b in ((12.4, 19.0), (19.0, 27.0)): k.box('lit brick', u - 0.34, u + 0.34, *sorted((v, v - math.copysign(0.32, v))), a, b, REDD, 'b')
for i, (a, b) in enumerate(zip(PU, PU[1:])): vault(k, a, b, VN, VS, 26.6, 8.6, WEB, REDD, w=0.26, sides_='we' if i == 0 else 'e', h=4.0); star(k, a, b, VN, VS, 26.6, 8.6, REDD, 0.18, h=4.0)
fan(k, AP, (54.9, -0.2), 26.6, 8.6, WEB, REDD, w=0.2)
CH = []
for a, b in zip([(54.24, AP[0][1]), *AP[1:]], [*AP[1:-1], (54.24, AP[-1][1])]):       # (a hand off the chancel's walls: a joint of so blunt a corner is taken for a round one, and its light is asked inside the shaft)
    l = line(a, b, (54.9 - (a[0] + b[0]) / 2, -0.2 - (a[1] + b[1]) / 2)); CH.append(l); g = window(k, l, l.L / 2, 1.5, 30.0, 33.0, 0.75, 0.6, 2, plain=True); arcade_(k, l, 1.1, [0, l.L], 0.5, F0, 12.2, 5.6, 35.6, BR, RED, [g], edge=(BR, REDL), both_=21.5, y0=12.2)
B_ = [(54.2, VS + T), *(q for l in CH for q in (l.p(0, -1.1), l.p(l.L, -1.1))), (54.2, VN - T)]
n_ = len(k.f)
for a, b in zip(B_[::2], B_[1::2]): plate(k, line(a, b, ((a[0] + b[0]) / 2 - 54.9 + 0.3, (a[1] + b[1]) / 2 + 0.2)), box(0, 12.2, math.dist(a, b), 21.5), BR, RED)      # (from outside, the corners between those walls: they stand a wall's thickness apart there)
WEBS.extend(k.f[n_:])          # (two are a hand wide, too narrow for the light's picture: theirs lies in their corners, as a vault's)
for u, v in AP: pier(k, u, v + math.copysign(0.45, v), 0.72, F0, 12.4, BR, RED, base=0xb9ab9c, cap=REDL)
# the tower: heavy piers, an arch as wide as the nave, its room under a vault of its own
for v in (VS + T / 2, VN - T / 2): pier(k, 6.2, v, 1.3, F0, 26, BR, RED, arm=1.3, base=0xb9ab9c, cap=REDL, shaft=False)
l = line((6.9, VN), (6.9, VS), (1, 0)); P = pts(l.L / 2, 8.6, F0, 17.0, 6.6); R = box(0, F0, l.L, 35.6).difference(Polygon(P)); plate(k, l, R, BR, RED); plate(k, line((5.4, VN), (5.4, VS), (-1, 0)), R.intersection(box(-9, 0, 99, 24)), BR, RED); reveal(k, l, P, 0, -1.5, BR, RED); casing(k, l, P, 0.4, 0.07, BR, REDL)
vault(k, -5.2, 5.4, VN, VS, 16.4, 6.6, WEB, REDD, sides_='we'); l = line((-5.19, VN), (-5.19, VS), (1, 0)); plate(k, l, box(0, 21.4, l.L, 23.3), BR, RED)
for v, n in ((VS, -1), (VN, 1)):                                            # (white pointed blind arches with an oval in them, either side by the tower)
    l = line((6.4, v), (14.5, v), (0, n)); P = pts(l.at(10.45, v), 2.6, 19.4, 21.4, 2.6); plate(k, l, Polygon(P), 'lit render', WEB, 2.0, 0.05); casing(k, l, P, 0.24, 0.12, BR, REDL)
# the aisles, bay by bay; the chapel by the north door; the way round the choir
for v0, v1 in ((VS + T, 15.2), (-15.9, VN - T)):
    vault(k, -5.2, 6.2, v0, v1, 13.4, 6.8, WEB, REDD, w=0.26, sides_='e')
    for a, b in zip(PU, PU[1:5]): vault(k, a, b, v0, v1, 13.4, 6.8, WEB, REDD, w=0.26, sides_='e', h=4.0); star(k, a, b, v0, v1, 13.4, 6.8, REDD, 0.18, h=4.0)
    for a, b in zip(PU[4:], PU[5:]): (vault(k, a, b, *q, 13.4, 6.8, WEB, REDD, w=0.26, sides_='e', h=4.0), star(k, a, b, *q, 13.4, 6.8, REDD, 0.18, h=4.0)) if (q := (v0 if v0 > 0 else -16.55, 15.8 if v0 > 0 else v1)) else 0
between(k, line((38.75, VS + T), (38.75, 15.8), (1, 0)), (0.0, 15.8 - VS - T, 13.4, 6.8, 4.0), (0.0, 15.2 - VS - T, 13.4, 6.8, 4.0), BR, RED)      # (the choir's aisles are wider than the nave's: what shows over the lower arch)
l = line((38.75, -16.55), (38.75, VN - T), (1, 0)); between(k, l, (0.0, l.L, 13.4, 6.8, 4.0), tuple(sorted((l.at(38.75, -15.9), l.at(38.75, VN - T)))) + (13.4, 6.8, 4.0), BR, RED)
vault(k, 23.3, 30.9, -23.15, -15.9, 13.4, 6.0, WEB, REDD, w=0.26, sides_='s'); star(k, 23.3, 30.9, -23.15, -15.9, 13.4, 6.0, REDD, 0.18)
l = line((22.4, -15.9), (30.75, -15.9), (0, 1)); arch = lambda u0, u1, rise, h: Polygon([(l.at((u0 + u1) / 2 + (u1 - u0) / 2 * i / 4, -15.9), 13.4 + arc_(abs(i) / 4, rise, h)) for i in range(-4, 5)])
plate(k, l, arch(22.4, 30.75, 6.8, 4.0).difference(arch(23.3, 30.9, 6.0, 3.625)).intersection(box(min(l.at(23.3, -15.9), l.at(30.75, -15.9)), 13.0, max(l.at(23.3, -15.9), l.at(30.75, -15.9)), 22.0)), BR, RED)      # (over the chapel's arch, which is lower than the aisle's before it)
apse = Polygon(B_).buffer(-0.08).union(box(54.2, VN - T + 0.08, 54.6, VS + T - 0.08)); swept(k, H.poly.intersection(box(54.2, -30, 99, 30)).difference(apse), 13.4, 6.6, WEB, reach=5.6, edge=H.poly.exterior.intersection(box(50, -30, 99, 30)))
for a, b in ((VS + T, 15.8), (-16.55, VN - T)): lunette(k, (54.2, a), (54.2, b), (1, 0), 13.4, 6.8, min(3.4, (b - a) / 2), 21.5, WEB)

for u in (*PU[1:], 6.9):                                                    # (iron ties across the nave and the aisles)
    for a, b, y in ((VN, VS, 25.4), (VN, VS, 13.0), (VS + T, 15.2, 13.6), (-15.9, VN - T, 13.6)): k.bar('lit metal', (u, a, y), (u, b, y), 0.09, 0.09, IRON); [k.box('lit metal', u - 0.05, u + 0.05, v - 0.05, v + 0.05, y - 0.6, y + 0.6, IRON, '') for v in (a + 0.05, b - 0.05)]

# what stands in it: rows of brown chairs
def chairs(u0, u1, v0, v1, pitch=1.05, seat=0.56):
    for i in range(round((u1 - u0) / pitch) + 1):
        for j in range(n := int((v1 - v0) / seat)):
            u, v = u0 + pitch * i + rnd.uniform(-0.03, 0.03), v0 + (v1 - v0 - n * seat) / 2 + seat * (j + 0.5); c = dim(0xa4683f, 0.92 + 0.16 * rnd.random()); w = 0.225
            k.box('lit wood', u - 0.24, u - 0.2, v - w, v + w, F0 + 0.6, F0 + 0.92, c, 'blr'); k.box('lit wood', u - 0.2, u + 0.22, v - w, v + w, F0 + 0.4, F0 + 0.45, 0x4a3a34, 'blr')
            for e in (-1, 1): x = v + e * (w - 0.02); k.box('lit wood', u - 0.24, u - 0.2, x - 0.02, x + 0.02, F0, F0 + 0.6, dim(c, 0.85), 'bt'); k.box('lit wood', u + 0.18, u + 0.22, x - 0.02, x + 0.02, F0, F0 + 0.4, dim(c, 0.85), 'btl')
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.3, (v1 - v0) / 2, F0 + 1.0)
for a, b in ((16.6, 20.8), (24.6, 28.8), (32.9, 36.0)): chairs(a, b, -4.9, -2.1); chairs(a, b, 1.7, 4.5)

# the oak altar: a table in white, behind it a wall of carved arches with a spire of open work; its rail, its steps, a strip of blue grey carpet
AU, AV = 56.9, -0.2; l = line((AU, AV - 4), (AU, AV + 4), (-1, 0)); c = 4.0
for i in range(2): k.box('lit slabs', 52.6 + 0.4 * i, 58.4, AV - 3.7 + 0.4 * i, AV + 3.7 - 0.4 * i, F0 + 0.17 * i, F0 + 0.17 * (i + 1), 0xc9c0b2, 'b')
Y = F0 + 0.34; [k.box('lit render', 52.55 + 0.4 * i, 53.0 + (2.0 if i else 0.0), AV - 0.9, AV + 0.9, F0 + 0.17 * i, F0 + 0.18 + 0.17 * i, 0x66748c, 'b') for i in (0, 1)]
l.block(k, 'lit wood', c - 2.7, c + 2.7, 0, 0.7, Y, Y + 1.15, OAK, 'ib'); l.block(k, 'lit wood', c - 1.5, c + 1.5, 0.7, 1.5, Y, Y + 0.95, OAK, 'ib'); l.block(k, 'lit paint', c - 1.6, c + 1.6, 0.66, 1.58, Y + 0.95, Y + 1.02, 0xfaf6ec, ''); l.sheet(k, 'lit paint', c - 1.6, c + 1.6, Y + 0.62, Y + 1.0, 0xfaf6ec, 1.59)
for i in range(3): l.sheet(k, 'lit wood', c - 1.3 + 0.9 * i, c - 0.6 + 0.9 * i, Y + 0.15, Y + 0.56, OAKD, 1.52)
def wing(name, s, w, y, gable, o):
    """A cell of the altar's back cut out along its gable (gable: how high its shoulders and its point stand, in shares of its height)."""
    h = w / cell_(name)[1][4]; G = [(-0.5, 0), (0.5, 0), (0.5, gable[0]), (0.0, 1.0), (-0.5, gable[0])]
    at_ = {l.P(s + x * w, o, y + z * h): (0.5 + (x if l.r else -x), z) for x, z in G}; artpoly(k, name, list(at_), lambda p: at_[tuple(p)], l.N); [k.face('lit wood', [l.P(s + a[0] * w, 0.02, y + a[1] * h), l.P(s + b[0] * w, 0.02, y + b[1] * h), l.P(s + b[0] * w, o, y + b[1] * h), l.P(s + a[0] * w, o, y + a[1] * h)], OAK, (0, (a[0] + b[0]) * l.d[1], 0.4)) for a, b in zip(G[1:], G[2:])]
    k.face('lit wood', [l.P(s + x * w, 0.02, y + z * h) for x, z in G], OAKD, (1, 0, 0)); return y + h
def pinnacle(s, o, y, h, r=0.13, col=OAK):
    p = l.p(s, o); k.lathe('lit wood', *p, [(r, y), (r, y + h * 0.5), (r * 1.5, y + h * 0.52), (r * 0.9, y + h * 0.58), (0.015, y + h * 0.92)], col, 4, cap=False); k.lathe('lit wood', *p, [(0.01, y + h * 0.9), (r * 0.55, y + h * 0.95), (0.01, y + h)], 0x9a6a45, 5, cap=False)
top_ = wing('rood', c, 2.5, Y + 1.15, (0.66, 1), 0.62); [wing('tracery', c + e * 1.98, 1.42, Y + 1.15, (0.7, 1), 0.5) for e in (-1, 1)]
for e in (-1, 1): pinnacle(c + e * 1.27, 0.6, Y + 1.15, 4.6, 0.15); pinnacle(c + e * 2.7, 0.45, Y + 1.15, 3.9, 0.14); pinnacle(c + e * 0.62, 0.35, Y + 3.8, 3.4, 0.1)
for i, (y, w, h) in enumerate(((top_ - 1.3, 0.95, 2.9), (top_ + 1.5, 0.62, 2.5), (top_ + 3.9, 0.36, 1.9))):              # (the spire: three stages of slender posts under gables)
    for a in (-1, 1):
        for b in (-1, 1): p = l.p(c + a * w / 2, 0.35 + b * w / 2); k.box('lit wood', p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, y, y + h, OAK, 'bt'); k.lathe('lit wood', *p, [(0.09, y + h), (0.01, y + h + 0.55)], OAK, 4, cap=False)
    l.block(k, 'lit wood', c - w / 2 - 0.06, c + w / 2 + 0.06, 0.29 - w / 2, 0.41 + w / 2, y + h - 0.12, y + h, OAK, ''); k.lathe('lit wood', *l.p(c, 0.35), [(0.07, y), (0.07, y + h)], OAKD, 5, cap=False); P = pts(c, w - 0.1, y, y + h * 0.62, h * 0.3, 4); [k.bar('lit wood', l.P(a[0], 0.35 + w / 2, a[1]), l.P(b[0], 0.35 + w / 2, b[1]), 0.06, 0.07, 0x9a6a45) for a, b in zip(P, P[1:]) if a[1] > y + h * 0.5]
y = top_ + 5.8; k.lathe('lit wood', *l.p(c, 0.35), [(0.24, y), (0.05, y + 1.4), (0.1, y + 1.5), (0.03, y + 1.6)], OAK, 6, cap=False); l.block(k, 'lit wood', c - 0.04, c + 0.04, 0.31, 0.39, y + 1.6, y + 2.6, OAKD, 'b'); l.block(k, 'lit wood', c - 0.3, c + 0.3, 0.31, 0.39, y + 2.15, y + 2.24, OAKD, '')
for x in (-0.7, 0.7): candle(k, *l.p(c + x, 1.0), Y + 1.02, 0.4)
R_ = [(53.5 + (1 - math.sin(t)) * 1.0, AV - 2.9 * math.cos(t)) for t in np.linspace(0.15, math.pi - 0.15, 25)]            # (its rail: little arches of oak)
for i, (a, b) in enumerate(zip(R_, R_[1:])):
    if abs((a[1] + b[1]) / 2 - AV) < 0.5: continue
    k.bar('lit wood', (*a, Y + 0.82), (*b, Y + 0.82), 0.13, 0.08, OAK); k.bar('lit wood', (*a, Y + 0.1), (*b, Y + 0.1), 0.08, 0.06, OAK); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); [k.box('lit wood', q[0] - 0.03, q[0] + 0.03, q[1] - 0.03, q[1] + 0.03, Y, Y + 0.8, 0xa87746, 'bt') for q in (a, m)]
post(55.6, AV, 3.0, 3.7, F0 + 2.5)
for v in (-3.7, 3.3): plant(k, 53.3, v, 1.5)

# the pulpit: dark oak on a stem like a glass, a ribbed dome of brown silk over it, a green cloth with a cross
def pulpit(u, v, e):
    n = 8; O = lambda r, y: [(u + r * math.cos(math.pi * 2 * (i + 0.5) / n), v + r * math.sin(math.pi * 2 * (i + 0.5) / n), y) for i in range(n + 1)]; f = F0 + 2.0
    k.lathe('lit wood', u, v, [(0.55, F0), (0.5, F0 + 0.2), (0.24, F0 + 0.4), (0.2, F0 + 1.1), (0.42, F0 + 1.5), (1.0, f - 0.08), (1.06, f)], OAKD, 8, cap=False)
    for r0, r1, y0, y1, c_ in ((0.98, 0.98, f, f + 1.15, OAKD), (1.12, 1.12, f + 1.15, f + 1.3, OAK), (1.08, 0.98, f - 0.02, f + 0.12, OAK)): [k.face('lit wood', [a, b, b2, a2], c_, ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v, 0)) for a, b, b2, a2 in zip(O(r0, y0), O(r0, y0)[1:], O(r1, y1)[1:], O(r1, y1))]
    for a, b in zip(O(1, 0), O(1, 0)[1:]):
        w = line(a[:2], b[:2], ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 - v)); w.sheet(k, 'lit wood', 0.12, w.L - 0.12, f + 0.24, f + 1.02, OAK, 0.0); w.sheet(k, 'lit wood', 0.2, w.L - 0.2, f + 0.33, f + 0.93, OAKD, 0.015)
    T_ = O(1.12, f + 1.3); [k.face('lit wood', [(u, v, f + 0.7), a, b], OAKD, (0, 0, 1)) for a, b in zip(T_, T_[1:])]
    w = line((u + 1.13, v - 0.35), (u + 1.13, v + 0.35), (1, 0)); g = F0 + 5.3; k.lathe('lit wood', u, v, [(0.1, g + 0.1), (1.35, g), (1.45, g), (1.45, g + 0.16), (1.3, g + 0.26)], OAKD, 8, cap=False); k.lathe('lit wood', u, v, [(1.28, g + 0.24), (1.22, g + 0.62), (0.98, g + 1.05), (0.55, g + 1.35), (0.06, g + 1.45)], 0x6a4a34, 8, cap=False); k.lathe('lit paint', u, v, [(0.03, g + 1.4), (0.07, g + 1.55), (0.02, g + 1.7)], GILT, 6, cap=False)
    for i in range(n): a = [(r * math.cos(math.pi * 2 * i / n), r * math.sin(math.pi * 2 * i / n), g + y) for r, y in ((1.3, 0.26), (1.24, 0.64), (1.0, 1.08), (0.55, 1.39), (0.05, 1.49))]; [k.bar('lit paint', (u + p[0], v + p[1], p[2]), (u + q[0], v + q[1], q[2]), 0.06, 0.05, 0xb08a4a) for p, q in zip(a, a[1:])]
    w = line((u - 1, v + e * 1.06), (u + 1, v + e * 1.06), (0, e)); w.block(k, 'lit paint', 0.68, 1.32, 0, 0.05, f + 0.5, f + 1.34, 0x2f6a56, ''); w.sheet(k, 'lit paint', 0.96, 1.04, f + 0.64, f + 1.14, GILT, 0.06); w.sheet(k, 'lit paint', 0.84, 1.16, f + 0.9, f + 0.98, GILT, 0.06)
    N = 8; A, B, q = u - 0.9, u - 4.0, v - e * 0.55                        # (its stair goes down along the pillar, to the west)
    for i in range(N): a = B + (A - B) * i / N; k.box('lit wood', a, a + (A - B) / N, q - 0.4, q + 0.4, F0 + (f - F0) * i / N, F0 + (f - F0) * (i + 1) / N, 0x5e3b26, '')
    for z in (-0.42, 0.42): k.face('lit wood', [(B, q + z, F0 + 0.2), (A, q + z, f), (A, q + z, f + 1.1), (B, q + z, F0 + 1.3)], OAKD, (0, z, 0)); k.face('lit wood', [(B, q + z, F0 + 0.2), (A, q + z, f), (A, q + z, f + 1.1), (B, q + z, F0 + 1.3)], OAKD, (0, -z, 0)); k.bar('lit wood', (B, q + z, F0 + 1.32), (A, q + z, f + 1.12), 0.1, 0.08, OAK)
    post(u, v, 1.0, 1.0, F0 + 5); post((A + B) / 2, q, 1.6, 0.45, F0 + 2); H.lamps.append((u, v + e * 0.3, g - 0.4, 0.8))
pulpit(40.0, VN + 1.55, 1)

# gilt arms on the pillars, grave stones in the walls, boards of the exhibition in the aisles
for i, (u, v, n, y, w) in enumerate(((14.5, VS - 0.5, -1, 5.0, 1.7), (22.4, VS - 0.5, -1, 4.6, 1.9), (22.4, VN + 0.5, 1, 4.8, 1.8), (30.75, VS - 0.5, -1, 5.2, 2.0), (30.75, VN + 0.5, 1, 4.6, 1.7), (38.75, VS - 0.5, -1, 4.8, 1.9), (47.4, VS - 0.5, -1, 4.4, 1.6), (14.5, VN + 0.5, 1, 5.0, 1.7), (47.4, VN + 0.5, 1, 4.4, 1.6), (22.4, VS + 1.8, 1, 4.4, 1.7), (30.75, VN - 1.8, -1, 4.4, 1.7))): l = line((u - 1.1, v), (u + 1.1, v), (0, n)); cartouche(k, l, 1.1, F0 + y, w, i, w * 1.7)
for u, v, y, w in ((14.5, VS - 0.51, 0.7, 1.25), (30.75, VS - 0.51, 0.7, 1.25), (22.4, VN + 0.51, 0.7, 1.25), (38.75, VS - 0.51, 0.9, 1.2)): l = line((u - 1, v), (u + 1, v), (0, -1 if v > 0 else 1)); art('stone', k, l, 1.0, F0 + y, w, None, 0.05); l.block(k, 'lit render', 1 - w / 2, 1 + w / 2, 0, 0.045, F0 + y, F0 + y + w * 1.5, 0xa39b8f, 'i')
for i, (u, v, w, h) in enumerate(((22.4, 15.2, 1.9, 4.8), (6.3, 15.2, 1.6, 4.0), (6.3, -15.9, 1.7, 4.4), (38.0, 15.2, 0.9, 3.0), (48.0, -16.5, 1.6, 4.2))): l = front(u, v); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); h = art('epitaph', k, r, r.at(u, v), F0 + 2.8, w * 0.7, None, 0.16); s_ = r.at(u, v); r.block(k, 'lit wood', s_ - w * 0.44, s_ + w * 0.44, 0, 0.15, F0 + 2.7, F0 + 2.9 + h, OAKD, 'i'); artband(k, r, s_ - w / 2, s_ + w / 2, F0 + 2.9 + h, F0 + 3.3 + h, 'carve', 0.3); r.block(k, 'lit wood', s_ - w / 2, s_ + w / 2, 0, 0.29, F0 + 2.9 + h, F0 + 3.3 + h, OAKD, 'i'); [k.lathe('lit paint', *r.p(s_ + e * w * 0.4, 0.24), [(0.1, F0 + 2.7), (0.07, F0 + 2.85), (0.07, F0 + 2.8 + h), (0.11, F0 + 2.9 + h)], 0xc79a50, 6, cap=False) for e in (-1, 1)]; cartouche(k, r, s_, F0 + 3.3 + h, w * 0.7, i + 3, w * 0.8)
for i, (u, v) in enumerate(((10.5, 14.9), (18.3, 14.9), (34.9, 14.9), (10.5, -15.6), (18.8, -15.6), (35.6, -15.6))):       # (what the church was before the war and how it was built up again)
    l = line((u - 1.6, v), (u + 1.6, v), (0, -1 if v > 0 else 1)); l.block(k, 'lit paint', 0.2, 3.0, -0.12, 0, F0 + 0.35, F0 + 2.35, 0xe9e5dc, 'b'); [l.block(k, 'lit metal', x - 0.03, x + 0.03, -0.09, -0.03, F0, F0 + 0.35, IRON, 'bt') for x in (0.5, 2.7)]; art('poster%d' % (i % 3), k, l, 0.85, F0 + 0.6, 0.98, None, 0.02); art('view', k, l, 2.15, F0 + 1.45, 1.4, None, 0.02); [l.sheet(k, 'lit paint', 1.5, 2.7 - 0.2 * (q % 3), F0 + 1.2 - 0.12 * q, F0 + 1.25 - 0.12 * q, 0x8a857c, 0.02) for q in range(5)]; post(u, v, 1.45, 0.25, F0 + 2.4)

# the iron candlestick of seven arms
u, v = 45.6, 3.2
k.lathe('lit metal', u, v, [(0.62, F0), (0.6, F0 + 0.12), (0.3, F0 + 0.3), (0.16, F0 + 0.4), (0.2, F0 + 1.2), (0.12, F0 + 1.3), (0.2, F0 + 1.45), (0.09, F0 + 1.6), (0.13, F0 + 2.3), (0.07, F0 + 2.5), (0.2, F0 + 3.2), (0.24, F0 + 3.25)], IRON, 9, cap=False); post(u, v, 0.6, 0.6, F0 + 2.2)
for i in (1, 2, 3):
    for e in (-1, 1): P = [(u, v + e * 0.62 * i * t, F0 + 2.9 - 0.42 * i + 0.52 * i * (t ** 2.2) - 0.28 * i * math.sin(math.pi * t) * 0.5) for t in np.linspace(0, 1, 6)]; [k.bar('lit metal', a, b, 0.06, 0.06, IRON) for a, b in zip(P, P[1:])]; k.lathe('lit metal', u, v + e * 0.62 * i, [(0.03, P[-1][2] - 0.02), (0.13, P[-1][2] + 0.08), (0.12, P[-1][2] + 0.1)], IRON, 6, cap=False); k.lathe('lit paint', u, v + e * 0.62 * i, [(0.045, P[-1][2] + 0.1), (0.04, P[-1][2] + 0.5)], 0xf6f0e2, 5); k.lathe('lamp', u, v + e * 0.62 * i, [(0.03, P[-1][2] + 0.5), (0.035, P[-1][2] + 0.58), (0.005, P[-1][2] + 0.68)], 0xffe2a8, 4, cap=False)
k.lathe('lit paint', u, v, [(0.05, F0 + 3.25), (0.045, F0 + 3.7)], 0xf6f0e2, 5); H.lamps += [(u, v - 1.2, F0 + 3.6, 0.7), (u, v + 1.2, F0 + 3.6, 0.7)]

# the white tomb in the chapel by the north door, a rider on it, a fence of wrought iron before it
WH = 0xe6e0d6; l = line((24.0, -22.9), (30.2, -22.9), (0, 1)); c = 3.1; f = F0
for w, d, y0, y1 in ((4.6, 2.0, 0, 0.3), (4.2, 1.8, 0.3, 2.2), (4.9, 2.1, 2.2, 2.42), (4.6, 1.95, 2.42, 2.6), (2.6, 1.5, 2.6, 3.1), (2.1, 1.3, 3.1, 3.7), (2.4, 1.45, 3.7, 3.85), (1.3, 0.9, 3.85, 4.1)): l.block(k, 'lit render', c - w / 2, c + w / 2, 0, d, f + y0, f + y1, WH, 'i')
P = pts(c, 1.2, f + 0.3, f + 1.4, 0.55); l.sheet(k, 'lit wood', c - 0.55, c + 0.55, f + 0.3, f + 1.5, 0x3a322e, 1.82); casing(k, Line(l.p(0, 1.8), l.p(l.L, 1.8), l.n), P, 0.18, 0.1, 'lit render', 0xf3efe6)
for x in (-1.9, -0.95, 0.95, 1.9): k.lathe('lit render', *l.p(c + x, 1.86), [(0.16, f + 0.3), (0.11, f + 0.5), (0.1, f + 1.95), (0.17, f + 2.2)], 0xf3efe6, 7, cap=False)
for x in (-2.1, 2.1): k.lathe('lit render', *l.p(c + x, 1.5), [(0.1, f + 2.6), (0.24, f + 2.85), (0.12, f + 3.1), (0.04, f + 3.3)], 0xf3efe6, 7, cap=False)
for e in (-1, 1):
    Q = [(c + e * (0.5 + 1.5 * t), f + 2.6 + 0.75 * max(0.0, math.cos(t * 1.5708)) ** 1.4) for t in np.linspace(0, 1, 6)]; [k.face('lit render', [l.P(a[0], o, a[1]), l.P(b[0], o, b[1]), l.P(b[0], o, f + 2.6), l.P(a[0], o, f + 2.6)], WH, l.N) for o in (1.8,) for a, b in zip(Q, Q[1:])]; [k.face('lit render', [l.P(a[0], 1.8, a[1]), l.P(b[0], 1.8, b[1]), l.P(b[0], 1.4, b[1]), l.P(a[0], 1.4, a[1])], 0xf3efe6, (e * 0.3 * l.d[0], 0, 1)) for a, b in zip(Q, Q[1:])]
art('shield1', k, l, c, f + 2.7, 0.62, None, 1.84)
g = f + 4.1; X = lambda s, o, y: (*l.p(c + s, 0.5 + o), g + y); [k.bar('lit render', X(*a), X(*b), w, h, WH) for a, b, w, h in (((-0.45, 0, 0.78), (0.4, 0, 0.78), 0.3, 0.34), ((0.36, 0, 0.85), (0.68, 0, 1.28), 0.17, 0.22), ((0.62, 0, 1.3), (0.9, 0, 1.12), 0.13, 0.15), ((-0.38, -0.1, 0.65), (-0.45, -0.1, 0.0), 0.09, 0.1), ((-0.38, 0.1, 0.65), (-0.3, 0.1, 0.0), 0.09, 0.1), ((0.35, -0.1, 0.65), (0.32, -0.1, 0.0), 0.09, 0.1), ((0.35, 0.1, 0.65), (0.62, 0.1, 0.36), 0.09, 0.1), ((0.62, 0.1, 0.36), (0.56, 0.1, 0.12), 0.08, 0.08), ((-0.45, 0, 0.8), (-0.62, 0, 0.35), 0.07, 0.09), ((-0.02, 0, 0.9), (0.0, 0, 1.42), 0.24, 0.26), ((0.02, 0.12, 1.32), (0.32, 0.12, 1.14), 0.08, 0.08), ((0.0, 0.17, 0.95), (0.12, 0.19, 0.45), 0.11, 0.11), ((0.0, -0.17, 0.95), (0.12, -0.19, 0.45), 0.11, 0.11))]; k.lathe('lit render', *X(0.01, 0, 0)[:2], [(0.02, g + 1.42), (0.11, g + 1.52), (0.1, g + 1.64), (0.16, g + 1.67), (0.02, g + 1.78)], WH, 6, cap=False)
def fence(l, h=1.25, lift=0.35):
    n = round(l.L / 0.2); [l.block(k, 'lit metal', 0, l.L, -0.02, 0.02, f + y, f + y + 0.04, IRON, 'b') for y in (0.08, h - 0.2)]
    for i in range(n + 1):
        s = l.L * i / n; e = h + lift * math.sin(math.pi * s / l.L) ** 2; m = i % 6 == 0; w = 0.035 if m else 0.014; p = l.p(s); k.box('lit metal', p[0] - w, p[0] + w, p[1] - w, p[1] + w, f, f + e, IRON, 'bt')
        if i < n: t = s + l.L / n / 2; q = l.p(t); [k.bar('lit metal', l.P(t + a, 0, f + y), l.P(t + b, 0, f + y + 0.16), 0.02, 0.02, IRON) for y in (0.35, 0.7) for a, b in ((-0.08, 0.08), (0.08, -0.08))]
fence(line((23.7, -20.0), (30.5, -20.0), (0, 1))); post(27.1, -21.5, 3.6, 1.6, F0 + 2.2)
H.lamps += [(27.1, -18.2, F0 + 4.5, 2.2)]

# the stone Roland of 1897 on his block, the old cock of the spire on its ball, stones from the ruin
u, v = 3.6, 13.0; k.box('lit render', u - 0.45, u + 0.45, v - 0.45, v + 0.45, F0, F0 + 0.55, 0xa79f94, 'b'); post(u, v, 0.5, 0.5, F0 + 2.4)
fg.stand(k, 'lit render', fg.man('armour', (((-.33, .05, 1.2), (-.2, .24, 1.05)), ((.31, .06, 1.2), (.2, .2, 1.0))), ((-.11, .06), (.12, -.02)), 'curls', .05, .0, 1500, broad=1.12, extra=lambda P: fg.ball(P, (.2, .24, .62), (.13, .035, .24))), u, v, F0 + 0.55, 2.6, (0.25, -1), 0xcfc7ba)
u, v = -3.0, -13.0; k.box('lit render', u - 0.4, u + 0.4, v - 0.4, v + 0.4, F0, F0 + 0.3, 0xa79f94, 'b'); k.lathe('lit metal', u, v, [(0.05, F0 + 0.3), (0.05, F0 + 0.9), (0.3, F0 + 1.05), (0.42, F0 + 1.35), (0.3, F0 + 1.65), (0.05, F0 + 1.8), (0.04, F0 + 2.5)], 0x5a5550, 10, cap=False); post(u, v, 0.5, 0.5, F0 + 2.4); g = F0 + 2.4; CK = 0x55504a
k.lathe('lit metal', u + 0.05, v, [(0.05, g), (0.24, g + 0.12), (0.3, g + 0.3), (0.2, g + 0.46), (0.06, g + 0.52)], CK, 8, cap=False)
for z in (-1, 1):
    k.face('lit metal', [(u + 0.12, v + z * 0.1, g + 0.35), (u + 0.33, v + z * 0.08, g + 0.4), (u + 0.36, v + z * 0.05, g + 0.95), (u + 0.24, v + z * 0.05, g + 0.95)], CK, (0, z, 0)); k.face('lit metal', [(u + 0.22, v + z * 0.04, g + 0.93), (u + 0.52, v, g + 0.9), (u + 0.38, v + z * 0.04, g + 1.08), (u + 0.24, v + z * 0.04, g + 1.12)], CK, (0, z, 0.1)); k.face('lit metal', [(u + 0.2, v + z * 0.01, g + 1.08), (u + 0.4, v + z * 0.01, g + 1.05), (u + 0.36, v + z * 0.01, g + 1.24), (u + 0.24, v + z * 0.01, g + 1.24)], 0x6e6258, (0, z, 0))
    for i in range(4): t = 0.12 * i; k.face('lit metal', [(u - 0.1, v + z * 0.02, g + 0.3 + t * 0.4), (u - 0.45 - t, v + z * 0.02, g + 0.75 - t * 0.6), (u - 0.62 - t, v + z * 0.02, g + 0.6 - t), (u - 0.55 - t * 0.6, v + z * 0.02, g + 0.42 - t)], dim(CK, 0.9 + 0.08 * i), (0, z, 0))
for i, (u, v, s, a) in enumerate(((-3.4, 13.6, 0.5, 0.3), (-2.6, 14.2, 0.35, 0.9), (31.6, 13.9, 0.45, 0.2), (32.4, 14.3, 0.3, 1.1))): c_, s_ = math.cos(a), math.sin(a); k.bar('lit render', (u - s * c_, v - s * s_, F0 + s * 0.45), (u + s * c_, v + s * s_, F0 + s * 0.45), s * 1.1, s * 0.9, 0xc0b8ab); post(u, v, s, s, F0 + 0.8)

# light: the evening through the clear panes, small lamps on the pillars
for u in (10.5, 18.5, 26.6, 34.8, 43.0, 50.6): H.lamps += [(u, -0.2, 23.5, 10.0), (u, -0.2, 11.6, 3.0)]
for u in (0.4, 10.5, 18.5, 26.6, 34.8, 43.0, 50.6): H.lamps += [(u, 10.6, 13.6, 5.0), (u, -11.0, 13.6, 5.0)]
H.lamps += [(55.4, -0.2, 29.5, 7.0), (0.0, -0.2, 14.0, 4.0), (66.4, -1.5, 12.5, 3.0), (62.5, -10.0, 12.5, 3.0), (62.5, 9.6, 12.5, 3.0), (52.0, -0.2, 9.4, 3.0), (54.2, 0, F0 + 6.0, 1.4)]
for u in PU[1:6]:
    for v, n in ((VS - 0.5, -1), (VN + 0.5, 1), (VS + 1.8, 1), (VN - 1.8, -1)):
        l = line((u - 0.5, v), (u + 0.5, v), (0, n)); l.block(k, 'lit metal', 0.42, 0.58, 0, 0.16, F0 + 3.35, F0 + 3.6, IRON, 'i'); l.block(k, 'lamp', 0.44, 0.56, 0.02, 0.14, F0 + 3.6, F0 + 3.66, 0xffe6bc, 'b'); H.lamps.append((*l.p(0.5, 0.7), F0 + 4.0, 0.7))
H.bright = 0.5
for b, y, at in (((5.4, VN, 54.2, VS), 34.0, (30.0, -0.2)), ((5.4, -24.0, 54.2, VN), 20.0, (30.0, -11.0)), ((5.4, VS, 54.2, 16.4), 20.0, (30.0, 10.5)), ((54.2, -17.0, 72.0, 17.0), 20.0, (57.5, -0.2)), ((-5.2, -16.0, 5.4, 16.0), 22.0, (0.0, 0.0))): shine(b, y, k=0.35, blur=8, at=at)       # (stone that is walked on)
done(power=1.8)
