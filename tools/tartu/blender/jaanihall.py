"""Inside St John's church in Tartu (Jaani kirik): in by the great west doorway, through the tower, the nave between its brick pillars, out by the north door
(Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if
possible floor plan"). Its outside is jaani.py's, in the same frame (u from the tower to the choir, v to the garden).
Known: a basilica of five bays whose pillars stand wider apart towards the east (the buttresses outside give each bay), four-sided pillars, niches in threes over a
frieze, vaulted aisles, a flat timber ceiling over the nave since its vaults fell, both doorways where they are. Made up: how thick the walls are, benches, lamps, organ.
Both doorways are wider than in life, or no car would pass.
Run: /tmp/bv/bin/python tools/tartu/blender/jaanihall.py (after jaani.py)"""
from inside import *

A = math.radians(16.3); O = (1270.0, 2570.0); FL = 4.15
BUT = [-13.3, -7.0, -1.2, 4.5, 10.1, 15.6, 21.2]
OUT = [(-21.7, -4), (-21.7, 4), (-20, 4), (-20, 6), (-14, 6), (-14, 10.2), (22.3, 10.2), (22.3, 6.5), (33.4, 6.5), (37, 3.1), (37, -2.8), (33.4, -6.2), (22.3, -6.2), (22.3, -10.2), (9.68, -10.2), (9.68, -11.2),
       (4.92, -11.2), (4.92, -10.2), (-14.3, -10.2), (-14.3, -6), (-20, -6), (-20, -4)]
begin('jaanihall', O, (O[0] + math.cos(A), O[1] - math.sin(A)), OUT, FL, 14.0, 8.0, 21.0)
WEST, NORTH, ND = 3.4, 3.2, 7.3                                    # (how wide the two ways in are, and where the north door is along the nave: jaani.py has the same)
door('the west doorway', (-21.7, 0), WEST, 2.0, g=4.16); door('the north door', (ND, -11.2), NORTH, 2.4)
BRICK, PALEB, PLASTER, STONE, TERRA, WOOD, FLOORC = 0xb4705a, 0xc98d74, 0xeadfce, 0xc9bfb0, 0xcf8f6e, 0x8a6a50, 0xb9aca0
hall(H.poly, 'lit slabs', lambda i, j: dim(FLOORC, 0.94 + 0.1 * ((i * 7 + j * 5) % 3) / 2), None, size=1.6)
k = kit('in'); TOP = 14.0
line = lambda a, b, out: Line(a, b, out)

# ---------------------------------------------------------------- the tower's ground floor, a vault over it
W_ = line((-18.1, -4), (-18.1, 4), (1, 0)); P = head(4.0, WEST, FL, 8.3, 2.2); edge(k, W_, P, -2.05, 0, 'lit brick', PALEB); plate(k, W_, rect(0, 8, FL, 13.2).difference(Polygon(P)), 'lit brick', BRICK)
E_ = line((-9, -4), (-9, 4), (-1, 0)); Q = head(4.0, 5.4, FL, 10.6, 3.6); edge(k, E_, Q, -2.0, 0, 'lit brick', PALEB); plate(k, E_, rect(0, 8, FL, 13.2).difference(Polygon(Q)), 'lit brick', BRICK)
for g in (-1, 1):
    l = line((-18.1, 4 * g), (-9, 4 * g), (0, -g)); q = head(4.55, 4.2, FL + 0.9, 9.6, 2.6); edge(k, l, q, -0.45, 0, 'lit brick', PALEB, foot=True); plate(k, l, Polygon(q), 'lit render', PLASTER, o=-0.45); plate(k, l, rect(0, l.L, FL, 13.2).difference(Polygon(q)), 'lit brick', BRICK)
    wall((-18.1, 4 * g), (-9, 4 * g), (0, -g), TOP); wall((-18.1, 1.7 * g), (-18.1, 4 * g), (1, 0), TOP); wall((-9, 2.7 * g), (-9, 4 * g), (-1, 0), TOP)
jambs(W_, 4 - WEST / 2, 4 + WEST / 2, -3.6, 0, TOP); jambs(E_, 1.3, 6.7, -2.0, 0, TOP)
vault(k, -18.1, -9, -4, 4, 8.6, 4.4, col=PLASTER, n=8, rib=BRICK, w=0.24); ring(k, -13.5, 0, 9.0, 1.3, up=12.9); H.lamps += [(-13.5, 0, 8.4, 5.0)]

# ---------------------------------------------------------------- the nave: arches on pillars, a frieze, niches in threes, round-headed windows, a ceiling of boards
C0, SPR, EAVE = -7.0, 9.0, 22.3
w = line((C0, -5), (C0, 5), (1, 0)); q = head(5.0, 5.4, FL, 10.6, 3.6); r = head(5.0, 3.6, 13.0, 19.6, 1.8, 'round'); edge(k, w, r, -0.6, 0, 'lit brick', PALEB, foot=True); plate(k, w, Polygon(r), 'lit render', PLASTER, o=-0.6); plate(k, w, rect(0, 10, FL, EAVE).difference(Polygon(q)).difference(Polygon(r)), 'lit brick', BRICK)
for g in (-1, 1): wall((C0, 2.7 * g), (C0, 6.3 * g), (1, 0), TOP)


def figure(u, v, y, h, way, i):
    """One of the terracotta people in the niches."""
    r = h * 0.17; k.lathe('lit render', u, v, [(r * 1.05, y), (r * 0.95, y + h * 0.5), (r * 1.1, y + h * 0.74), (r * 0.4, y + h * 0.83), (r * 0.62, y + h * 0.92), (0.02, y + h)], dim(TERRA, 0.92 + 0.08 * (i % 3)), 7)


for g in (-1, 1):
    l = line((C0, 5 * g), (21.7, 5 * g), (0, -g)); b = line((C0, 6 * g), (21.7, 6 * g), (0, g)); s = lambda u: u - C0; holes, arches = [], []
    for i, (a, c) in enumerate(zip(BUT[1:], BUT[2:])):
        m, wd = s((a + c) / 2), c - a - 1.24; q = head(m, wd, SPR, 12.5, 2.9); arches.append(Polygon(q)); edge(k, l, q, -1.0, 0, 'lit brick', PALEB)
        for o_, ln in ((0.05, l), (0.05, b)):                       # (a rim of paler brick round each arch)
            rim = Polygon(head(m, wd + 0.7, SPR, 12.95, 3.35)).difference(Polygon(q)); plate(k, ln, rim, 'lit brick', PALEB, 1.4, o_)
        holes.append(pane(k, l, m, 1.75, 18.2, 20.75, 0.87, 'round', 0.75, 'lit render', PLASTER, 3, 0.7, ROSE if g < 0 else DUSK, 4.6))
        for j in range(3):                                          # (the niches, a figure in each)
            x = m + (j - 1) * 1.45; q = head(x, 0.95, 14.7, 17.0, 0.75); edge(k, l, q, -0.42, 0, 'lit brick', PALEB, foot=True); plate(k, l, Polygon(q), 'lit render', PLASTER, 2.0, -0.42); holes.append(Polygon(q)); figure(*l.p(x, -0.16), 14.72, 1.7, g, i * 3 + j)
        for j in range(7): x = m + (j - 3) * 0.66; l.block(k, 'lit render', x - 0.2, x + 0.2, 0, 0.05, 13.55, 13.95, PALEB, 'i')      # (the frieze under them)
    l.block(k, 'lit render', 0, l.L, 0, 0.12, 14.2, 14.4, STONE, 'iaz'); l.block(k, 'lit render', 0, l.L, 0, 0.1, 13.2, 13.32, PALEB, 'iaz'); l.block(k, 'lit render', 0, l.L, 0, 0.12, 17.6, 17.75, STONE, 'iaz')
    gone = unary_union(arches); plate(k, l, rect(0, l.L, SPR, EAVE).difference(unary_union([gone, *holes])), 'lit brick', BRICK, 1.9); plate(k, b, rect(0, b.L, SPR, 14.9).difference(gone), 'lit brick', BRICK, 1.9)
    for u in BUT[2:-1]: pier(k, u, 5.5 * g, 0.62, 0.62, FL, SPR, 'lit brick', BRICK, 0.26, 1.7, STONE, STONE); post(u, 5.5 * g, 0.7, 0.7, TOP)
    for u in (BUT[1] + 0.37, BUT[-1]): pier(k, u, 5.5 * g, 0.4, 0.62, FL, SPR, 'lit brick', BRICK, 0.12, 1.7, STONE, STONE); post(u, 5.5 * g, 0.5, 0.72, TOP)
    for u, n in ((21.7, -1), (C0, 1)): e = line((u, 5 * g), (u, 6 * g), (n, 0)); plate(k, e, rect(0, 1, FL, 14.9), 'lit brick', BRICK)      # (behind the first and the last pillar)
beams(k, C0, 21.7, -5, 5, EAVE, WOOD, 1.35)

# ---------------------------------------------------------------- the aisles
for g in (-1, 1):
    l = line((BUT[0], 9.2 * g), (21.7, 9.2 * g), (0, -g)); s = lambda u: u - BUT[0]; holes = []
    for i, (a, c) in enumerate(zip(BUT, BUT[1:])):
        m = (a + c) / 2; vault(k, a, c, 6 * g, 9.2 * g, 10.4, 4.0, col=PLASTER, n=6, rib=PALEB)
        if i: k.box('lit brick', a - 0.22, a + 0.22, min(8.9 * g, 9.2 * g), max(8.9 * g, 9.2 * g), FL, 11.4, PALEB, 'b')
        if g < 0 and i == 3:                                          # (the north door, a short window over it)
            holes.append(pane(k, l, s(m), 1.75, 10.9, 13.6, 1.3, deep=0.7, part='lit brick', col=PALEB, lights=3, sky=ROSE, power=3.0)); q = head(s(m), NORTH, FL, 7.6, 1.6); edge(k, l, q, -1.45, 0, 'lit brick', PALEB); holes.append(Polygon(q)); jambs(l, s(m) - NORTH / 2, s(m) + NORTH / 2, -2.0, 0, TOP); D = s(m)
        elif g < 0 or i < 2: holes.append(pane(k, l, s(m), 1.75, 7.7, 13.6, 1.5, deep=0.7, part='lit brick', col=PALEB, lights=3, sky=ROSE if g < 0 else DUSK, power=5.0))
        else: q = head(s(m), 2.2, 6.0, 12.6, 1.7); edge(k, l, q, -0.4, 0, 'lit brick', PALEB, foot=True); plate(k, l, Polygon(q), 'lit render', PLASTER, o=-0.4); holes.append(Polygon(q))
    plate(k, l, rect(0, l.L, FL, 14.9).difference(unary_union(holes)), 'lit brick', BRICK)
    if g < 0: wall(l.p(0), l.p(D - NORTH / 2), l.n, TOP); wall(l.p(D + NORTH / 2), l.p(l.L), l.n, TOP)
    else: wall(l.p(0), l.p(l.L), l.n, TOP)
    # its two ends, and the tower's side
    e = line((BUT[0], 6 * g), (BUT[0], 9.2 * g), (1, 0)); q = pane(k, e, 1.6, 0.9, 8.0, 14.0, 0.75, deep=0.6, part='lit brick', col=PALEB, power=1.6); plate(k, e, rect(0, 3.2, FL, 14.9).difference(q), 'lit brick', BRICK); wall(e.a, e.b, e.n, TOP)
    e = line((21.7, 6 * g), (21.7, 9.2 * g), (-1, 0)); q = pane(k, e, 1.6, 1.5, 8.6, 13.6, 1.2, deep=0.6, part='lit brick', col=PALEB, lights=3, power=3.0); plate(k, e, rect(0, 3.2, FL, 14.9).difference(q), 'lit brick', BRICK); wall(e.a, e.b, e.n, TOP)
    e = line((BUT[0], 6 * g), (C0, 6 * g), (0, g)); plate(k, e, rect(0, e.L, FL, 14.9), 'lit brick', BRICK); wall(e.a, e.b, e.n, TOP)
    for u in (-10, -4.1, 1.6, 7.3, 12.8, 18.4): H.lamps.append((u, 7.6 * g, 9.4, 3.0)); k.lathe('lamp', u, 7.6 * g, [(0.02, 9.5), (0.16, 9.62), (0.16, 9.95), (0.02, 10.05)], 0xffe9c8, 8); k.bar('lit render', (u, 7.6 * g, 10.0), (u, 7.6 * g, 14.2), 0.02, 0.02, STEEL, 'az')

# ---------------------------------------------------------------- the choir behind its arch
a = line((21.7, -5), (21.7, 5), (-1, 0)); q = head(5.0, 8.2, FL, 16.6, 5.0); edge(k, a, q, -1.0, 0, 'lit brick', PALEB); plate(k, a, rect(0, 10, FL, EAVE).difference(Polygon(q)), 'lit brick', BRICK); rim = Polygon(head(5.0, 9.0, FL, 17.1, 5.4)).difference(Polygon(q)); plate(k, a, rim, 'lit brick', PALEB, 1.6, 0.05)
for g in (-1, 1): post(22.2, 4.7 * g, 0.55, 0.62, TOP)
IN = [(22.7, 5.4), (33.0, 5.4), (36.0, 2.6), (36.0, -2.3), (33.0, -5.1), (22.7, -5.1)]; c = (29, 0.1); CE = 18.4
for i, (p, q) in enumerate(zip(IN, IN[1:])):
    m = lerp(p, q, 0.5); l = line(p, q, (c[0] - m[0], c[1] - m[1])); X = [l.at(u, 0) for u in (24.7, 28.0, 31.3)] if i in (0, 4) else [l.L / 2]
    W = [pane(k, l, x, 1.45, 12.6 if i == 4 and x > 3 else 8.3, 16.3, 1.35, deep=0.7, part='lit brick', col=PALEB, lights=2 if i in (0, 4) else 3, sky=mixed(DUSK, ROSE, 0.2 * i), power=4.0) for x in X]
    plate(k, l, rect(0, l.L, FL, CE).difference(unary_union(W)), 'lit brick', mixed(BRICK, PLASTER, 0.25)); wall(p, q, l.n, TOP)
for g in (-1, 1): e = line((22.7, 4.1 * g), (22.7, 5.4 * g), (1, 0)); plate(k, e, rect(0, 1.3, FL, CE), 'lit brick', BRICK)
plate(k, line((22.7, -4.1), (22.7, 4.1), (1, 0)), rect(0, 8.2, FL, CE).difference(Polygon(head(4.1, 8.2, FL, 16.6, 5.0))), 'lit brick', BRICK)
tiles(k, 'lit boards', Polygon(IN), CE, 2.0, dim(WOOD, 1.15), -1)
for u in np.arange(24, 36, 1.6): v = 5.2 if u < 33 else 5.2 - (u - 33) * 0.93; k.box('lit wood', u - 0.11, u + 0.11, -v + 0.3, v, CE - 0.34, CE, WOOD, 't')
# the altar on its two steps, a cross over it, candles
for i, d in enumerate((0.0, 0.5)): k.box('lit slabs', 30.6 + d, 34.8 - d * 0.4, -2.3 + d, 2.4 - d, FL + 0.17 * i, FL + 0.17 * (i + 1), STONE, 'b')
k.box('lit render', 32.2, 33.4, -1.3, 1.4, FL + 0.34, FL + 1.3, PLASTER, 'b'); k.box('lit render', 32.1, 33.5, -1.45, 1.55, FL + 1.3, FL + 1.42, STONE); post(32.7, 0.05, 2.1, 2.35, FL + 2.0)
k.box('lit wood', 33.9, 34.05, -0.09, 0.09, FL + 0.34, FL + 5.4, WOOD, 'b'); k.box('lit wood', 33.9, 34.05, -1.1, 1.1, FL + 3.9, FL + 4.08, WOOD)
for v in (-1.0, -0.7, 0.8, 1.1): k.lathe('lit render', 32.6, v, [(0.05, FL + 1.42), (0.05, FL + 1.85)], WHITE, 5); k.lathe('lamp', 32.6, v, [(0.035, FL + 1.87), (0.05, FL + 1.93), (0.005, FL + 2.05)], 0xffd890, 5)
H.lamps += [(31.0, 0, 9.0, 6.0), (27.0, 0, 11.0, 7.0)]; ring(k, 27, 0, 11.4, 1.5, up=CE)

# ---------------------------------------------------------------- benches on both sides of the way to the choir, rings of light, the organ over the way in
for g in (-1, 1):
    for i in range(7): u = 12.0 + i * 1.25; v = sorted((2.0 * g, 4.5 * g)); pew(k, u, *v, back=-1)
    post(15.8, 3.25 * g, 4.2, 1.3, FL + 1.2)
for u in (-2.0, 5.5, 13.0, 19.0): ring(k, u, 0, 11.8, 1.7, up=EAVE); H.lamps += [(u, 0, 11.0, 8.0), (u, 0, 13.2, 7.0)]
b0, b1, y = C0, C0 + 2.6, 11.4
k.box('lit wood', b0, b1, -4.4, 4.4, y, y + 0.4, WOOD, 'w'); k.box('lit boards', b1 - 0.12, b1, -4.4, 4.4, y + 0.4, y + 1.35, dim(WOOD, 1.2), 'b')
for v in (-4.2, 4.2): k.bar('lit wood', (b0, v, y - 1.8), (b1 - 0.2, v, y), 0.2, 0.2, WOOD)
for j, (v0, v1, top) in enumerate(((-3.4, -1.9, 18.4), (-1.7, -0.6, 16.6), (-0.5, 0.5, 17.4), (0.6, 1.7, 16.6), (1.9, 3.4, 18.4))):
    k.box('lit wood', b0 + 0.02, b0 + 1.1, v0, v1, y + 0.4, y + 2.0, dim(WOOD, 1.1), 'bw'); k.box('lit wood', b0 + 0.02, b0 + 1.1, v0, v1, top, top + 0.25, dim(WOOD, 1.1), 'w'); n = round((v1 - v0) / 0.2)
    for i in range(n): t = abs(2 * (i + 0.5) / n - 1); v = v0 + (v1 - v0) * (i + 0.5) / n; h = top - 0.3 - (1 - t) * 1.1; k.lathe('lit metal', b0 + 0.85, v, [(0.02, y + 2.0), (0.075, y + 2.5), (0.075, h)], 0xd6d9de, 5)
    for v in (v0, v1 - 0.07): k.box('lit wood', b0 + 0.02, b0 + 1.1, v, v + 0.07, y + 2.0, top, dim(WOOD, 1.1), 'btw')
H.lamps += [(-3.6, 0, 17.0, 5.0)]
# the map's ground swells up to 5.3 m in here (it was guessed from outside, over the whole house): lowered under the floor, deep along the garden's wall, hardly at the two ways in
ways = unary_union([box(-22, -3.2, -18.5, 3.2), box(ND - 3.2, -11.5, ND + 3.2, -8.6)]); low = H.poly.buffer(-0.4, join_style=2).union(box(-0.6, 9, 23, 12.6)).difference(ways)
H.dig += [(H.poly.buffer(-0.4, join_style=2), FL - 0.12), (low, FL - 0.85)]
finish(ground=4.1)
