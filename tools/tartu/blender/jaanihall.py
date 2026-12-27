"""Inside St John's church in Tartu (Jaani kirik): in by the great west doorway, through the tower, the nave between its brick pillars, out by the north door
(Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if
possible floor plan"). Its outside is jaani.py's, in the same frame (u from the tower to the choir, v to the garden).
Known: a basilica of five bays whose pillars stand wider apart towards the east (the buttresses outside give each bay), four-sided pillars, niches in threes over a
frieze, vaulted aisles, a flat timber ceiling over the nave since its vaults fell, both doorways where they are. And since that evening ("a realism update to all the
insides") as photographs of the room show it (visitestonia.com, "St John's Church in Tartu"): red brick with near-white joints, the south side older and with some whitewash
left, the north pillars' heads of white stone and dark brick in turn, whitewashed aisles with brick round the windows, black glazed sills, a terracotta band and small niches
under them, vaults of brick, a floor of small clay tiles laid slantwise, honey-coloured timber, the white field over the choir arch, a white choir with a low altar and a
wooden cross, oak benches, upright wall lights on the pillars. Made up: how thick the walls are, the tower's ground floor, how many benches stand (a car needs its way).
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
parts.hold(0.15); OB = 'lit oldbrick'; BRICK, PALEB, OLD = 0xf0e8e4, 0xffffff, 0xd8cfc6      # (the brick's picture has its own colours: these only shade it)
PLASTER, WASH, STONE, TERRA, DARKT, BLACKB, WOOD, OAKB, FLOORC = 0xe9dfcc, 0xe6dcc6, 0xdcd6c8, 0x8e5240, 0x553a30, 0x2a282e, 0xb98658, 0x6a4c32, 0xf4ece6
hall(H.poly, 'lit quarry', lambda i, j: dim(FLOORC, 0.94 + 0.1 * ((i * 7 + j * 5) % 3) / 2), None, size=1.6)
shine((-7, -5, 21.7, 5), 22, k=0.3, blur=7)
k = kit('in'); TOP = 14.0
line = lambda a, b, out: Line(a, b, out); dice = __import__('random').Random(12)


def rim(l, m, w, y0, spring, top, by, o=0.045, kind='pointed', col=PALEB):
    """A frame of brick round an opening."""
    a = Polygon(head(m, w + 2 * by, y0 - 0.02, top + by, spring + by * 0.6, kind)); plate(k, l, a.difference(Polygon(head(m, w, y0 - 0.05, top, spring, kind))), OB, col, 1.6, o)


def worn(l, shape, n, col=0xbb9f8b, o=0.012, big=1.5):
    """What is left of the old whitewash (or of the bare brick under it: OB)."""
    a0, b0, a1, b1 = shape.bounds; Q = []
    for _ in range(n):
        x, y, r = dice.uniform(a0, a1), dice.uniform(b0, b1), dice.uniform(0.3, 1) * big
        Q.append(Polygon([(x + r * dice.uniform(0.55, 1) * math.cos(t), y + r * dice.uniform(0.3, 0.6) * math.sin(t)) for t in [i * math.pi / 7 for i in range(14)]]).buffer(0))
    plate(k, l, unary_union(Q).buffer(0).intersection(shape), OB if col == OB else 'lit brick', BRICK if col == OB else col, 2.4, o)


def timber(u0, u1, v0, v1, y, step=3.3):
    """The ceiling: boards on joists along the room, on heavy beams across it."""
    tiles(k, 'lit boards', box(u0, v0, u1, v1), y, 2.0, dim(WOOD, 1.08), -1)
    for i in range(round((v1 - v0) / 0.8)): v = v0 + 0.4 + i * 0.8; k.box('lit wood', u0, u1, v - 0.07, v + 0.07, y - 0.2, y, WOOD, 't')
    for i in range(round((u1 - u0) / step) + 1): u = min(u1 - 0.2, max(u0 + 0.2, u0 + (u1 - u0) * i / round((u1 - u0) / step))); k.box('lit wood', u - 0.17, u + 0.17, v0, v1, y - 0.62, y - 0.2, dim(WOOD, 0.9), 't')


def light(l, x, y=FL + 2.2):
    """One of the upright lights on the pillars."""
    for q in (-0.1, 0.1): l.block(k, 'lit metal', x + q - 0.075, x + q + 0.075, 0.03, 0.17, y, y + 0.62, 0xc9ccd0)
    l.block(k, 'lamp', x - 0.024, x + 0.024, 0.03, 0.12, y + 0.02, y + 0.6, 0xfff0d8); H.lamps.append((*l.p(x, 0.4), y + 0.3, 2.2))


# ---------------------------------------------------------------- the tower's ground floor, a vault over it
W_ = line((-18.1, -4), (-18.1, 4), (1, 0)); P = head(4.0, WEST, FL, 8.3, 2.2); edge(k, W_, P, -2.05, 0, OB, PALEB); plate(k, W_, rect(0, 8, FL, 13.2).difference(Polygon(P)), OB, BRICK)
E_ = line((-9, -4), (-9, 4), (-1, 0)); Q = head(4.0, 5.4, FL, 10.6, 3.6); edge(k, E_, Q, -2.0, 0, OB, PALEB); plate(k, E_, rect(0, 8, FL, 13.2).difference(Polygon(Q)), OB, BRICK)
for g in (-1, 1):
    l = line((-18.1, 4 * g), (-9, 4 * g), (0, -g)); q = head(4.55, 4.2, FL + 0.9, 9.6, 2.6); edge(k, l, q, -0.45, 0, OB, PALEB, foot=True); plate(k, l, Polygon(q), 'lit render', PLASTER, o=-0.45); plate(k, l, rect(0, l.L, FL, 13.2).difference(Polygon(q)), OB, BRICK)
    wall((-18.1, 4 * g), (-9, 4 * g), (0, -g), TOP); wall((-18.1, 1.7 * g), (-18.1, 4 * g), (1, 0), TOP); wall((-9, 2.7 * g), (-9, 4 * g), (-1, 0), TOP)
jambs(W_, 4 - WEST / 2, 4 + WEST / 2, -3.6, 0, TOP); jambs(E_, 1.3, 6.7, -2.0, 0, TOP)
vault(k, -18.1, -9, -4, 4, 8.6, 4.4, col=PLASTER, n=8, rib=0xa06250, w=0.24); H.lamps += [(-13.5, 0, 8.4, 5.0)]

# ---------------------------------------------------------------- the nave: arches on pillars, a frieze, niches in threes, round-headed windows, a ceiling of boards
C0, SPR, EAVE = -7.0, 9.0, 22.3
w = line((C0, -5), (C0, 5), (1, 0)); q = head(5.0, 5.4, FL, 10.6, 3.6); r = head(5.0, 3.6, 13.0, 19.6, 1.8, 'round'); edge(k, w, r, -0.6, 0, OB, PALEB, foot=True); plate(k, w, Polygon(r), 'lit render', PLASTER, o=-0.6); plate(k, w, rect(0, 10, FL, EAVE).difference(Polygon(q)).difference(Polygon(r)), OB, BRICK)
for g in (-1, 1): wall((C0, 2.7 * g), (C0, 6.3 * g), (1, 0), TOP)


def figure(u, v, y, h, way, i):
    """One of the terracotta people in the niches."""
    r = h * 0.15; k.lathe('lit render', u, v, [(r * 1.05, y), (r * 0.95, y + h * 0.5), (r * 1.1, y + h * 0.74), (r * 0.4, y + h * 0.83), (r * 0.62, y + h * 0.92), (0.02, y + h)], dim(DARKT, 0.85 + 0.12 * (i % 3)), 7)


for g in (-1, 1):
    l = line((C0, 5 * g), (21.7, 5 * g), (0, -g)); b = line((C0, 6 * g), (21.7, 6 * g), (0, g)); s = lambda u: u - C0; holes, arches = [], []
    for i, (a, c) in enumerate(zip(BUT[1:], BUT[2:])):
        m, wd = s((a + c) / 2), c - a - 1.24; q = head(m, wd, SPR, 12.5, 2.9); arches.append(Polygon(q)); edge(k, l, q, -1.0, 0, OB, PALEB)
        for o_, ln in ((0.05, l), (0.05, b)):                       # (a rim of paler brick round each arch)
            rim = Polygon(head(m, wd + 0.7, SPR, 12.95, 3.35)).difference(Polygon(q)); plate(k, ln, rim, OB, PALEB, 1.4, o_)
        holes.append(pane(k, l, m, 1.75, 18.2, 20.75, 0.87, 'round', 0.75, 'lit render', PLASTER, 3, 0.7, ROSE if g < 0 else DUSK, 4.6))
        for j in range(3):                                          # (the niches, a figure in each)
            x = m + (j - 1) * 1.45; q = head(x, 0.95, 14.7, 17.0, 0.75); edge(k, l, q, -0.42, 0, OB, PALEB, foot=True); plate(k, l, Polygon(q), OB if g < 0 else 'lit brick', BRICK if g < 0 else dim(WASH, 0.7), 2.0, -0.42); holes.append(Polygon(q)); (g > 0 and (i * 3 + j) % 5 != 3) and figure(*l.p(x, -0.16), 14.72, 1.5, g, i * 3 + j)
        for j in range(7): x = m + (j - 3) * 0.66; l.block(k, 'lit render', x - 0.2, x + 0.2, 0, 0.07, 13.5, 13.98, TERRA if g < 0 else DARKT, 'i')      # (the frieze under them)
    l.block(k, 'lit render', 0, l.L, 0, 0.1, 14.12, 14.3, dim(TERRA, 1.1) if g < 0 else STONE, 'iaz'); l.block(k, 'lit render', 0, l.L, 0, 0.08, 13.2, 13.36, TERRA if g < 0 else DARKT, 'iaz')
    gone = unary_union(arches); plate(k, l, rect(0, l.L, SPR, EAVE).difference(unary_union([gone, *holes])), OB, BRICK if g < 0 else OLD, 1.9); g > 0 and worn(l, rect(0, l.L, SPR + 0.3, 17.4).difference(unary_union([gone.buffer(0.3), *holes])), 170, big=0.7); plate(k, b, rect(0, b.L, SPR, 14.9).difference(gone), OB, BRICK, 1.9)
    for u in BUT[2:-1]:
        pier(k, u, 5.5 * g, 0.62, 0.62, FL, SPR, OB, BRICK if g < 0 else OLD, 0.14, 1.7); post(u, 5.5 * g, 0.7, 0.7, TOP)
        for a in (-1, 0, 1):                                        # (its head: white stone at the corners and dark brick between, a carved dark band on the south side)
            for c in (-1, 0, 1):
                if a or c: h = 0.2 if g < 0 and a and c else 0.16; k.box('lit render' if g < 0 else 'lit rock', u + a * 0.5 - 0.22 - 0.06 * (a == 0), u + a * 0.5 + 0.22 + 0.06 * (a == 0), 5.5 * g + c * 0.5 - 0.22 - 0.06 * (c == 0), 5.5 * g + c * 0.5 + 0.22 + 0.06 * (c == 0), SPR - 0.38, SPR - 0.02, (STONE if a and c else dim(TERRA, 0.7)) if g < 0 else DARKT)
        f = line((u - 0.48, 4.88 * g), (u + 0.48, 4.88 * g), (0, -g)); light(f, 0.48); g > 0 and worn(f, rect(0, 0.96, FL, SPR - 0.5), 16, big=0.34)
        k.box('lit metal', u - 0.16, u + 0.16, 4.78 * g - 0.08, 4.78 * g + 0.08, 7.2, 7.42, 0x1c1c20); H.lamps.append((u, 4.4 * g, 7.3, 2.5))
    for u in (BUT[1] + 0.37, BUT[-1]): pier(k, u, 5.5 * g, 0.4, 0.62, FL, SPR, OB, BRICK, 0.12, 1.7); post(u, 5.5 * g, 0.5, 0.72, TOP)
    for u, n in ((21.7, -1), (C0, 1)): e = line((u, 5 * g), (u, 6 * g), (n, 0)); plate(k, e, rect(0, 1, FL, 14.9), OB, BRICK)      # (behind the first and the last pillar)
timber(C0, 21.7, -5, 5, EAVE)

# ---------------------------------------------------------------- the aisles
for g in (-1, 1):
    l = line((BUT[0], 9.2 * g), (21.7, 9.2 * g), (0, -g)); s = lambda u: u - BUT[0]; holes = []
    for i, (a, c) in enumerate(zip(BUT, BUT[1:])):
        m = (a + c) / 2; vault(k, a, c, 6 * g, 9.2 * g, 10.4, 4.0, OB, BRICK, n=6, rib=0xa06250)
        if i: k.box(OB, a - 0.22, a + 0.22, min(8.9 * g, 9.2 * g), max(8.9 * g, 9.2 * g), FL, 11.4, PALEB, 'b')
        if g < 0 and i == 3:                                          # (the north door, a short window over it)
            holes.append(pane(k, l, s(m), 1.75, 10.9, 13.6, 1.3, deep=0.7, part=OB, col=PALEB, lights=3, sky=ROSE, power=3.0)); q = head(s(m), NORTH, FL, 7.6, 1.6); edge(k, l, q, -1.45, 0, OB, PALEB); holes.append(Polygon(q)); jambs(l, s(m) - NORTH / 2, s(m) + NORTH / 2, -2.0, 0, TOP); D = s(m)
        elif g < 0 or i < 2: holes.append(pane(k, l, s(m), 1.75, 7.7, 13.6, 1.5, deep=0.7, part=OB, col=PALEB, lights=3, sky=ROSE if g < 0 else DUSK, power=5.0))
        else: q = head(s(m), 2.2, 7.7, 12.6, 1.7); edge(k, l, q, -0.4, 0, OB, PALEB, foot=True); plate(k, l, Polygon(q), 'lit brick', WASH, o=-0.4); holes.append(Polygon(q))
        dr = g < 0 and i == 3; w = 2.2 if g > 0 and i >= 2 else 1.75; p = Polygon(holes[-1 if not dr else -2].exterior); x0, y0, x1, y1 = p.bounds; fr = p.buffer(0.46, join_style=2).difference(p); plate(k, l, fr.intersection(rect(0, l.L, y0, 15)), OB, PALEB, 1.6, 0.045)
        if dr: q = holes[-1]; plate(k, l, q.buffer(0.5, join_style=2).difference(q).intersection(rect(0, l.L, FL, 9)), OB, PALEB, 1.6, 0.045); continue
        l.block(k, 'lit brick', x0 - 0.35, x1 + 0.35, 0, 0.16, y0 - 0.42, y0, BLACKB)                              # (the sill of black glazed brick)
        for j in range(int((c - a - 0.6) / 0.42)): x = s(a) + 0.42 + j * 0.42; l.block(k, 'lit render', x - 0.16, x + 0.16, 0, 0.1, 6.42, 6.84, dim(TERRA, 0.9 + 0.1 * (j % 3)), 'i')
        l.block(k, 'lit render', s(a) + 0.24, s(c) - 0.24, 0, 0.07, 6.88, 7.0, TERRA, 'iaz'); l.block(k, 'lit render', s(a) + 0.24, s(c) - 0.24, 0, 0.07, 6.26, 6.38, TERRA, 'iaz')
        for x in (s(m) - 1.1, s(m) + 1.1): q = head(x, 0.72, FL + 0.75, 6.0, 0.36, 'round'); edge(k, l, q, -0.25, 0, OB, PALEB, foot=True); plate(k, l, Polygon(q), 'lit brick', dim(WASH, 0.85), 2.0, -0.25); holes.append(Polygon(q)); plate(k, l, Polygon(q).buffer(0.16, join_style=2).difference(Polygon(q)), OB, PALEB, 1.4, 0.03)
    bare = rect(0, l.L, FL, 14.9).difference(unary_union(holes)); plate(k, l, bare, 'lit brick', WASH); worn(l, bare.intersection(rect(0, l.L, FL, 5.2)), 60, OB, big=0.7)
    if g < 0: wall(l.p(0), l.p(D - NORTH / 2), l.n, TOP); wall(l.p(D + NORTH / 2), l.p(l.L), l.n, TOP)
    else: wall(l.p(0), l.p(l.L), l.n, TOP)
    # its two ends, and the tower's side
    e = line((BUT[0], 6 * g), (BUT[0], 9.2 * g), (1, 0)); q = pane(k, e, 1.6, 0.9, 8.0, 14.0, 0.75, deep=0.6, part=OB, col=PALEB, power=1.6); plate(k, e, rect(0, 3.2, FL, 14.9).difference(q), OB, BRICK); wall(e.a, e.b, e.n, TOP)
    e = line((21.7, 6 * g), (21.7, 9.2 * g), (-1, 0)); q = pane(k, e, 1.6, 1.5, 8.6, 13.6, 1.2, deep=0.6, part=OB, col=PALEB, lights=3, power=3.0); plate(k, e, rect(0, 3.2, FL, 14.9).difference(q), OB, BRICK); wall(e.a, e.b, e.n, TOP)
    e = line((BUT[0], 6 * g), (C0, 6 * g), (0, g)); plate(k, e, rect(0, e.L, FL, 14.9), OB, BRICK); wall(e.a, e.b, e.n, TOP)
    H.lamps += [(u, 7.6 * g, 9.0, 2.4) for u in (-10, -4.1, 1.6, 7.3, 12.8, 18.4)]                                  # (spots up in the vaults)

# ---------------------------------------------------------------- the choir behind its arch
a = line((21.7, -5), (21.7, 5), (-1, 0)); q = head(5.0, 8.2, FL, 16.6, 5.0); edge(k, a, q, -1.0, 0, OB, PALEB); plate(k, a, rect(0, 10, FL, EAVE).difference(Polygon(q)), OB, BRICK); plate(k, a, Polygon(head(5.0, 9.0, FL, 17.1, 5.4)).difference(Polygon(q)), OB, PALEB, 1.6, 0.05)
q = Polygon(head(5.0, 8.4, 18.3, 21.6, 3.2)); plate(k, a, q, 'lit brick', dim(WASH, 1.04), o=0.03); q = head(5.0, 1.9, 18.32, 20.9, 0.95, 'round'); plate(k, a, Polygon(q), OB, OLD, o=0.05); plate(k, a, Polygon(q).buffer(0.2, join_style=2).difference(Polygon(q)).intersection(rect(0, 10, 18.32, 22)), OB, PALEB, 1.4, 0.07)      # (a white field with a brick niche over the arch, a band of heads under it)
for j in range(20): a.block(k, 'lit render', 0.3 + j * 0.48, 0.62 + j * 0.48, 0, 0.1, 17.55, 18.0, dim(TERRA, 0.85 + 0.12 * (j % 3)), 'i')
for y in (17.38, 18.06): a.block(k, 'lit render', 0.05, 9.95, 0, 0.09, y, y + 0.13, TERRA, 'iaz')
for g in (-1, 1): post(22.2, 4.7 * g, 0.55, 0.62, TOP)
IN = [(22.7, 5.4), (33.0, 5.4), (36.0, 2.6), (36.0, -2.3), (33.0, -5.1), (22.7, -5.1)]; c = (29, 0.1); CE = 18.4
for i, (p, q) in enumerate(zip(IN, IN[1:])):
    m = lerp(p, q, 0.5); l = line(p, q, (c[0] - m[0], c[1] - m[1])); X = [l.at(u, 0) for u in (24.7, 28.0, 31.3)] if i in (0, 4) else [l.L / 2]
    W = [pane(k, l, x, 1.45, 12.6 if i == 4 and x > 3 else 8.3, 16.3, 1.35, deep=0.7, part=OB, col=PALEB, lights=2 if i in (0, 4) else 3, sky=mixed(DUSK, ROSE, 0.2 * i), power=4.0) for x in X]
    plate(k, l, rect(0, l.L, FL, CE).difference(unary_union(W)), 'lit brick', dim(WASH, 1.05)); [plate(k, l, w.buffer(0.32, join_style=2).difference(w), OB, PALEB, 1.6, 0.04) for w in map(lambda w: Polygon(w.exterior), W)]; worn(l, rect(0, l.L, 16.9, CE), 22, OB, big=0.55); wall(p, q, l.n, TOP)
for g in (-1, 1): e = line((22.7, 4.1 * g), (22.7, 5.4 * g), (1, 0)); plate(k, e, rect(0, 1.3, FL, CE), OB, BRICK)
plate(k, line((22.7, -4.1), (22.7, 4.1), (1, 0)), rect(0, 8.2, FL, CE).difference(Polygon(head(4.1, 8.2, FL, 16.6, 5.0))), OB, BRICK)
tiles(k, 'lit boards', Polygon(IN), CE, 2.0, dim(WOOD, 1.08), -1); far = lambda u: 5.2 if u < 33 else 5.2 - (u - 33) * 0.93
for u in np.arange(24.2, 36, 2.4): k.box('lit wood', u - 0.17, u + 0.17, -far(u) + 0.3, far(u), CE - 0.62, CE - 0.2, dim(WOOD, 0.9), 't')
for v in np.arange(-4.4, 4.9, 0.8): k.box('lit wood', 22.7, 33.0 + (5.2 - max(2.6, abs(v))) * 1.05, v - 0.07, v + 0.07, CE - 0.2, CE, WOOD, 't')
# the altar on its two low steps under a green picture, a wooden cross beside it, the pulpit's green cloth
for i, d in enumerate((0.0, 0.5)): k.box('lit quarry', 30.6 + d, 34.8 - d * 0.4, -2.3 + d, 2.4 - d, FL + 0.17 * i, FL + 0.17 * (i + 1), FLOORC, 'b')
k.box('lit render', 32.3, 33.2, -1.0, 1.1, FL + 0.34, FL + 1.2, 0x4a4e4c, 'b'); k.box('lit render', 32.24, 33.26, -1.06, 1.16, FL + 1.2, FL + 1.3, STONE); post(32.7, 0.05, 2.1, 2.35, FL + 2.0)
k.box('lit render', 32.2, 32.24, -0.45, 0.55, FL + 0.55, FL + 1.24, 0x2c6a48)
for v in (-0.8, 0.9): k.lathe('lit render', 32.7, v, [(0.045, FL + 1.3), (0.045, FL + 1.68)], WHITE, 5); k.lathe('lamp', 32.7, v, [(0.035, FL + 1.7), (0.05, FL + 1.76), (0.005, FL + 1.88)], 0xffd890, 5)
k.box('lit wood', 35.86, 35.94, -0.75, 0.55, 6.6, 8.0, 0x3f8a4a, 'x'); k.box('lit wood', 35.82, 35.88, -0.35, 0.2, 6.75, 7.7, 0x7cc06a)
k.box('lit wood', 32.6, 32.75, 1.72, 1.87, FL + 0.34, FL + 3.1, OAKB, 'b'); k.box('lit wood', 32.6, 32.75, 1.2, 2.39, FL + 2.3, FL + 2.45, OAKB)
k.box('lit wood', 31.0, 31.5, -2.1, -1.5, FL + 0.17, FL + 1.35, OAKB, 'b'); k.box('lit render', 30.95, 31.0, -2.05, -1.55, FL + 0.6, FL + 1.3, 0x2c6a48)
H.lamps += [(31.0, 0, 9.0, 5.0), (27.0, 0, 12.0, 6.0)]

# ---------------------------------------------------------------- oak benches on both sides of the way to the choir
def bench(u, v0, v1):
    k.box('lit wood', u - 0.2, u + 0.2, v0, v1, FL + 0.42, FL + 0.47, OAKB); k.box('lit wood', u - 0.29, u - 0.22, v0, v1, FL + 0.1, FL + 0.94, OAKB, 'b')
    k.box('lit wood', u - 0.31, u - 0.2, v0, v1, FL + 0.94, FL + 1.0, dim(OAKB, 1.25))
    for v in (v0, v1 - 0.07): k.box('lit wood', u - 0.3, u + 0.26, v, v + 0.07, FL, FL + 0.96, dim(OAKB, 1.1), 'b')
for g in (-1, 1):
    for us in ((-5.6, 4), (11.8, 8)):
        for i in range(us[1]): bench(us[0] + i * 1.05, *sorted((2.0 * g, 4.5 * g)))
        post(us[0] + (us[1] - 1) * 0.525, 3.25 * g, us[1] * 0.525, 1.3, FL + 1.2)
H.lamps += [(u, 0, 15.0, 5.0) for u in (-3.0, 5.5, 13.0, 19.0)]
# the map's ground swells up to 5.3 m in here (it was guessed from outside, over the whole house): lowered under the floor, deep along the garden's wall, hardly at the two ways in
ways = unary_union([box(-22, -3.2, -18.5, 3.2), box(ND - 3.2, -11.5, ND + 3.2, -8.6)]); low = H.poly.buffer(-0.4, join_style=2).union(box(-0.6, 9, 23, 12.6)).difference(ways)
H.dig += [(H.poly.buffer(-0.4, join_style=2), FL - 0.12), (low, FL - 0.85)]
finish(ground=4.1)
