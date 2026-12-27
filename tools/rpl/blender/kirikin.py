"""Rapla's church of Mary Magdalene from inside: its nave between two rows of arches, the choir and the organ loft, driven into. Run: <venv python> tools/rpl/blender/kirikin.py,
then landmarks.py --file kirik

Its outside is landmarks.py's, in the same frame (u along the west front to the south, v out to the street), its two doors opened there. Both are the real ones: the west portal
between the towers and the side door in the south aisle's third bay, each about a metre wider than in life. No plan was found. What the outside tells is kept: the four bays, the high
nave over its narrow aisles, every window, the choir's five sides. The nave and its west end are after a photograph taken from under the great chandelier: a barrel ceiling of
dark boards on darker ribs, the grey pipes stepping up in a deep round arch, the loft's white boarded front on blue-grey posts with carved brackets, the wide door in mustard, cream
pews with shaped ends, the red runner on grey stone. The choir, the altar and the pulpit (of Ackermann's and Rabe's workshops, so written of the church) and where each thing stands
are made up, with ways left for a car."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                   # noqa: E402,F403

PLASTER, PIER, BOARDS, DADO, DARKW, GILT, DOORC, MUST, BLUEG, CREAM = 0xf1ecdf, 0xe4ddd0, 0x6d4530, 0xcfc8bb, 0x5a3e30, 0xb98f45, 0x8a3a3e, 0x9c7436, 0x66717f, 0xeee6d2
O, E0 = (-2743.8, 1751.78), 63.4                                          # (where landmarks.py's front has its middle and its y 0)
P0 = [(-4.77, -0.5), (4.77, -0.5), (4.77, -0.25), (11.07, -0.25), (11.07, -6.55), (9.95, -6.55), (9.95, -36.2), (9.45, -36.2), (9.45, -46.0), (6.7, -48.75)]
RIM = P0 + [(-u, v) for u, v in P0[:1:-1]]
Y, SPRING, RISE, AISLE_Y = 63.75, E0 + 13.0, 3.9, E0 + 10.2                # (the floor; where the nave's vault begins and how much it rises; the aisles' ceiling)
begin('kirik', O, (O[0] + 0.0245, O[1] + 0.9997), RIM, Y, AISLE_Y, 6.0, E0 + 13.9, city='rpl')
kept(0.02); thick(0.9); i = kit('in')
side = lambda u, v: front(u, v, H.F)
room = lambda l: Line(l.p(0, -0.9), l.p(l.L, -0.9), (-l.n[0], -l.n[1]))       # (a wall's inner face, looking into the room)
WEST, SOUTH, NORTH = side(0, -0.5), side(9.95, -20), side(-9.95, -20)
HALF, BACK, V0, V1 = 6.9, 7.8, -6.9, -35.5                                 # the nave: half its width, the arches' other face, its two ends
BAYS = [(-6.9, -13.75), (-13.75, -20.6), (-20.6, -27.5), (-27.5, -34.6)]; MIDS = [(a + b) / 2 for a, b in BAYS]
vault_ = lambda u, v=0: SPRING + RISE * math.sqrt(max(0.0, 1 - min(1.0, abs(u) / HALF) ** 2))
curve = lambda l, n=16: [(l.L * j / n, vault_(l.p(l.L * j / n)[0])) for j in range(n + 1)]

# ---------------------------------------------------------------- the doors
west = gate('the west portal', WEST, WEST.at(0, 0), 3.0, 4.55, far=3.2, wood=DOORC, trim=None, wall=0xd8d1c3, inwall=0xe9dcb8, col2=MUST, deep=0.3)
south = gate('the south door', SOUTH, SOUTH.at(9.95, MIDS[2]), 2.7, 3.75, far=2.4, wood=DOORC, trim=None, wall=0xd8d1c3, inwall=0xe9dcb8, col2=MUST, deep=0.3)

# ---------------------------------------------------------------- the floors: the porch under the towers, nave, aisles, choir
flags = lambda a, b: dim(0x8d9196, 0.94 + 0.05 * ((a * 5 + b * 3) % 4))
NAVE = box(-HALF, V1, HALF, V0)
CH = 6.05; CV, CK, C1 = -45.1, CH * 0.4142, -36.6; OCT = [(CH, C1), (CH, CV + CH * 0.5858), (CK, CV), (-CK, CV), (-CH, CV + CH * 0.5858), (-CH, C1)]; CHOIR = Polygon(OCT)
LOFT = Y + 4.1                                                             # (the organ loft's floor)
hall(NAVE, 'lit limestone', flags, None, 1.2, cy=SPRING); vault(NAVE, vault_, 1.6, BOARDS, 'lit boards')
hall(box(-4.0, V0, 4.0, -1.4), 'lit limestone', flags, 0x8a5a3e, 1.2, cy=LOFT - 0.35, csize=1.4)
for a, b in ((-9.05, -HALF), (HALF, 9.05)): hall(box(a, V1, b, V0), 'lit limestone', flags, PLASTER, 1.2, cy=AISLE_Y)
hall(box(-4.9, C1, 4.9, V1), 'lit limestone', flags, None, 1.2, cy=SPRING); hall(CHOIR, 'lit slabs', lambda a, b: (0xb9b6b0, 0x8d9196)[(a + b) % 2], None, 1.2, cy=E0 + 12)
norms = [(1, 0), (0.7071, -0.7071), (0, -1), (-0.7071, -0.7071), (-1, 0)]; CM = CV + CH
dome = lambda u, v: E0 + 12.0 + 3.0 * math.sqrt(max(0.0, 1 - min(1.0, max(u * a + (v - CM) * b for a, b in norms) / CH) ** 2))
vault(CHOIR, dome, 1.1, 0xb9cbd6)

# ---------------------------------------------------------------- the walls: the aisles with their windows, two by two over three small ones
dado = (1.25, DADO)
for l in (SOUTH, NORTH):
    ops = []
    for j, m in enumerate(MIDS):
        c = l.at(l.a[0], m); ops += [Op(c + d, 1.24, E0 + 4.95, E0 + 8.62) for d in (-0.95, 0.95)]
        if not (l is SOUTH and j == 2): ops += [Op(c + d, 0.6, E0 + 2.55, E0 + 3.7) for d in (-1.1, 0.0, 1.1)]
    for o in ops: window(l, o, PLASTER, frame=0x6d5b56, across=3 if o.w > 1 else 1, rows=0.6, out=False, inwall=PLASTER, din=0.4, power=0.8 if o.w > 1 else 0.2)
    a, b = sorted((l.at(l.a[0], V0), l.at(l.a[0], V1))); lining(l, ops + ([south] if l is SOUTH else []), Y, AISLE_Y, PLASTER, s0=a, s1=b, dado=dado)
    course(room(l), E0 + 4.6, [(0.08, 0.1), (0.14, 0.06)], PIER, a, b, 'lit render', i)
for e in (-1, 1):
    for v, n in ((V0, -1), (V1, 1)): z = Line((e * 7.8, v), (e * 9.05, v), (0, n)); inner(z, [], Y, AISLE_Y, PLASTER, dado=dado)

# the two rows of arches, a half column on each pier and a rib of the vault from it to the other side; blind arches under the vault as they stand outside
arch = [Op(V0 - m, 5.1, Y, Y + 8.1) for m in MIDS]
for e in (-1, 1):
    A = Line((e * HALF, V0), (e * HALF, V1), (-e, 0)); arches(A, BACK - HALF, arch, Y, SPRING + 0.3, AISLE_Y, PLASTER, trim=PIER, band=0.3, stop=AISLE_Y)
    A.block(i, 'lit render', 0, A.L, 0.0, 0.1, E0 + 9.3, E0 + 9.44, PIER, 'i'); A.block(i, 'lit render', 0, A.L, 0.0, 0.16, SPRING - 0.32, SPRING - 0.1, PIER, 'i')
    for m in MIDS:
        for j in range(-2, 3): o = Op(V0 - m + j * 1.12, 0.72, E0 + 9.95, E0 + 11.9); sheet(i, 'lit render', A, o.poly(0.1).difference(o.poly()), PIER, 0.03, size=9); sheet(i, 'lit render', A, o.poly(), 0xdccfbe, 0.012, size=9)
    for v in [b for a, b in BAYS[:3]] + [V0 - 0.35, V1 + 0.35]:
        s = V0 - v; c = A.p(s, 0.02); i.lathe('lit render', *c, [(0.34, Y), (0.34, Y + 0.3), (0.24, Y + 0.42), (0.22, SPRING - 0.95), (0.27, SPRING - 0.85), (0.24, SPRING - 0.78), (0.42, SPRING - 0.3), (0.42, SPRING - 0.1)], PIER, 10, cap=False)
for v in np.arange(V1 + 0.4, V0, 1.41):                                 # (the ceiling's dark ribs, close together)
    rib(i, [(HALF * math.cos(t) * 0.985, v, SPRING + RISE * math.sin(t) - 0.08) for t in np.linspace(0, math.pi, 15)], 0.2, 0.16, 0x3f2a20)

# the west wall: the towers' feet, between them the porch below and the loft over it; the wall with the arch to the choir
W_ = Line((HALF, V0), (-HALF, V0), (0, -1)); wide = Op(HALF, 8.0, Y, Y + 11.6); arches(W_, 0.6, [wide], Y, curve(W_), [(0, SPRING), (W_.L, SPRING)], PLASTER, trim=PIER, band=0.3); [sheet(i, 'lit render', W_, wide.poly(d + 0.16).difference(wide.poly(d)).difference(box(0, Y, W_.L, LOFT + 1.0)), dim(PIER, q), 0.04 + d * 0.3, size=9) for d, q in ((0.34, 0.82), (0.62, 1.04))]
for e in (-1, 1): z = Line((e * 4.0, -1.4), (e * 4.0, V0 + 0.61), (-e, 0)); inner(z, [], Y, LOFT - 0.35, 0xe9dcb8); inner(z, [], LOFT, E0 + 12.4, PLASTER); wall(z.a, z.b, z.n, LOFT)
gable = [Op(WEST.at(d, 0), 0.6, E0 + 11.5, E0 + 13.0) for d in (-2.34, 0.0, 2.34)]; lining(WEST, [west], Y, LOFT - 0.35, 0xe9dcb8, s0=WEST.at(-4.0, 0), s1=WEST.at(4.0, 0)); lining(WEST, [], LOFT, E0 + 12.4, PLASTER, s0=WEST.at(-4.0, 0), s1=WEST.at(4.0, 0)); tiles(i, 'lit render', box(-4.0, V0 + 0.6, 4.0, -1.4), E0 + 12.4, 1.5, PLASTER, -1)
T_ = Line((-HALF, V1), (HALF, V1), (0, 1)); ARCH = Op(HALF, 9.8, Y, Y + 11.2); arches(T_, V1 - C1, [ARCH], Y, curve(T_), [(0, E0 + 14), (T_.L, E0 + 14)], PLASTER, trim=GILT, band=0.14)
letters(i, T_, HALF - width('AU OLGU JUMALALE KÕRGES', 0.42) / 2, Y + 11.9, 'AU OLGU JUMALALE KÕRGES', 0.42, 0x9a7a45, 0.03, 'lit paint', 0.02)

# the choir: five sides with coloured windows
GLASS = (0xe8a9a0, 0xa9c4dc, 0xf0d49a, 0xb7a3cc, 0x9fc6b4, 0xf3e6cf, 0xd98f8a)
def stained(l, o):
    """A window of coloured glass, the evening behind it."""
    n, m = 4, max(4, round((o.y1 - o.y0) / 0.24)); edge(i, 'lit render', l, o.pts(), 0.0, -0.35, PLASTER)
    for a in range(n):
        for b in range(m):
            q = o.poly().intersection(box(o.s - o.w / 2 + o.w * a / n + 0.015, o.y0 + (o.y1 - o.y0) * b / m + 0.015, o.s - o.w / 2 + o.w * (a + 1) / n - 0.015, o.y0 + (o.y1 - o.y0) * (b + 1) / m - 0.015))
            if not q.is_empty and q.geom_type == 'Polygon': sheet(i, 'lamp', l, q, rnd.choice(GLASS), -0.33, size=9)
    sheet(i, 'lit render', l, o.poly(), 0x4a4046, -0.35, size=9); H.lamps.append((*l.p(o.s, 0.7), (o.y0 + o.y1) / 2, 0.7))
for p, q in zip(OCT, OCT[1:]):
    l = Line(p, q, (-(p[0] + q[0]) / 2, CM - (p[1] + q[1]) / 2)); c = l.L / 2; ops = [Op(c + d, 1.04, E0 + 7.9, E0 + 9.72) for d in (-0.85, 0.85)]
    inner(l, ops, Y, E0 + 12.0, PLASTER, dado=dado); [stained(l, o) for o in ops]; wall(l.a, l.b, l.n, E0 + 12)
    l.block(i, 'lit render', 0, l.L, 0, 0.12, E0 + 11.75, E0 + 11.95, PIER, 'iaz'); l.block(i, 'lit render', 0, l.L, 0, 0.08, E0 + 7.2, E0 + 7.32, PIER, 'iaz')
    for j in range(int(l.L / 1.05)): o = Op(l.L / 2 + (j - (int(l.L / 1.05) - 1) / 2) * 1.05, 0.74, Y + 1.7, Y + 3.9); sheet(i, 'lit render', l, o.poly(0.1).difference(o.poly()), PIER, 0.03, size=9); sheet(i, 'lit render', l, o.poly(), 0xd8c6b6, 0.012, size=9)

# ---------------------------------------------------------------- the organ loft over the west door, its front a little way out into the nave
front_ = Line((HALF - 0.05, V0 - 1.7), (-HALF + 0.05, V0 - 1.7), (0, -1)); over_ = box(-HALF + 0.05, V0 - 1.7, HALF - 0.05, V0)
tiles(i, 'lit boards', unary_union([over_, box(-4.0, V0, 4.0, -1.4)]), LOFT, 2.4, OAK2, 1)
hall(over_, None, ceil=0x8a5a3e, csize=1.5, cpart='lit boards', cy=LOFT - 0.35)
front_.block(i, 'lit render', 0, front_.L, -0.1, 0.0, LOFT - 0.1, LOFT + 1.0, 0xe6ebee, 'az'); front_.block(i, 'lit wood', 0, front_.L, -0.22, 0.12, LOFT + 1.0, LOFT + 1.12, CREAM, 'az'); front_.block(i, 'lit wood', 0, front_.L, 0.0, 0.1, LOFT - 0.14, LOFT + 0.02, CREAM, 'iaz')
front_.block(i, 'lit wood', 0, front_.L, -0.16, 0.06, LOFT - 0.62, LOFT - 0.14, BLUEG, 'az')       # (the beam it stands on)
FIELD = front_.L / 8
for j in range(9):                                                     # (the front: fields of upright white boards between cream posts, a bracket under each)
    s = FIELD * j; front_.block(i, 'lit wood', max(0, s - 0.09), min(front_.L, s + 0.09), 0.0, 0.11, LOFT, LOFT + 1.0, CREAM, 'i'); front_.block(i, 'lit wood', max(0, s - 0.07), min(front_.L, s + 0.07), 0.05, 0.3, LOFT - 0.32, LOFT - 0.14, BLUEG, 'i')
    if j < 8:
        front_.block(i, 'lit wood', s + 0.09, s + FIELD - 0.09, 0.0, 0.05, LOFT + 0.82, LOFT + 1.0, CREAM, 'i')
        for x in np.arange(s + 0.27, s + FIELD - 0.12, 0.18): front_.block(i, 'lit render', x, x + 0.02, 0.0, 0.012, LOFT + 0.06, LOFT + 0.82, 0x9aa4ac, 'itb')
POSTS = (-5.3, -2.35, 2.35, 5.3)
for u in POSTS:                                                        # (its timber posts: square, waisted, a carved head, a curved bracket to each side)
    v = V0 - 1.62; i.lathe('lit wood', u, v, [(0.24, Y), (0.24, Y + 0.5), (0.17, Y + 0.6), (0.17, LOFT - 1.7), (0.24, LOFT - 1.6), (0.24, LOFT - 1.42), (0.18, LOFT - 1.34), (0.18, LOFT - 0.6)], BLUEG, 4, cap=False); post(u, v, 0.2, 0.2, LOFT)
    for d in (-1, 1):
        P = [(d * 0.15, -1.5), (d * 0.3, -1.12), (d * 0.62, -0.78), (d * 1.0, -0.62), (d * 0.15, -0.62)]
        for o, n in ((0.05, 1), (-0.05, -1)): i.face('lit wood', [(u + a, v + o, LOFT + b) for a, b in P], BLUEG, (0, n, 0))
        [i.face('lit wood', [(u + a[0], v - 0.05, LOFT + a[1]), (u + a[0], v + 0.05, LOFT + a[1]), (u + b[0], v + 0.05, LOFT + b[1]), (u + b[0], v - 0.05, LOFT + b[1])], dim(BLUEG, 0.8), (d * 0.7, 0, -0.7)) for a, b in zip(P[:3], P[1:4])]
    for v_ in (V0 - 0.1, -3.4) if abs(u) < 4 else (V0 - 0.1,):         # (brown ones behind them, each with a cup of light)
        x = u * 1.1 if abs(u) < 4 else u; i.lathe('lit wood', x, v_, [(0.17, Y), (0.17, Y + 0.4), (0.12, Y + 0.5), (0.12, LOFT - 1.5), (0.17, LOFT - 1.4), (0.13, LOFT - 1.2), (0.13, LOFT - 0.35)], 0x7a5a45, 4, cap=False); post(x, v_, 0.15, 0.15, LOFT)
        e = -1 if u > 0 else 1; i.lathe('lit render', x + 0.26 * e, v_ - 0.1, [(0.03, LOFT - 1.75), (0.09, LOFT - 1.55), (0.12, LOFT - 1.45)], GILT, 7, cap=False); i.lathe('lamp', x + 0.26 * e, v_ - 0.1, [(0.11, LOFT - 1.46), (0.13, LOFT - 1.2), (0.05, LOFT - 1.18)], 0xffe2a8, 7, cap=False); H.lamps.append((x + 0.55 * e, v_ - 0.2, LOFT - 1.2, 1.5))
for u in np.arange(-6.2, 6.3, 1.24): i.bar('lit wood', (u, V0 - 1.7, LOFT - 0.42), (u, V0, LOFT - 0.42), 0.12, 0.14, BLUEG, 't')
for u in np.arange(-3.6, 3.7, 1.2): i.bar('lit wood', (u, V0, LOFT - 0.42), (u, -1.4, LOFT - 0.42), 0.12, 0.14, 0x7a6a60, 't')
ORG = Line((-4.0, -3.4), (4.0, -3.4), (0, -1)); ORG.block(i, 'lit wood', 0.2, 7.8, -1.3, 0.05, LOFT, LOFT + 1.5, 0x9da3a6, 'ib'); ORG.sheet(i, 'lit render', 0.2, 7.8, LOFT + 1.5, LOFT + 6.0, 0x3b3c40, -0.5)
for a, b, h0, h1, way, o in ((0.45, 1.55, 3.3, 3.6, 0, 0.0), (1.62, 2.72, 3.9, 5.5, 1, 0.12), (2.86, 5.14, 6.2, 7.5, 0, 0.3), (5.28, 6.38, 3.9, 5.5, -1, 0.12), (6.45, 7.55, 3.3, 3.6, 0, 0.0)):       # (the pipes: grey, tallest in the middle, stepping down to each side)
    n = round((b - a) / 0.19)
    for j in range(n):
        t = (j + 0.5) / n; q = 1 - abs(2 * t - 1) if way == 0 else t if way > 0 else 1 - t; top = LOFT + 0.9 + h0 + (h1 - h0) * q; p = ORG.p(a + (b - a) * t, o - 0.1); g = dim(0xb4b9c0, 0.92 + 0.14 * rnd.random())
        i.lathe('lit metal', *p, [(0.035, LOFT + 1.5), (0.085, LOFT + 1.95), (0.085, top)], g, 7, cap=False); i.lathe('lit render', *ORG.p(a + (b - a) * t, o - 0.02), [(0.012, LOFT + 2.02), (0.03, LOFT + 2.1), (0.0, LOFT + 2.22)], 0x2f3034, 4, cap=False)
    for x in (a - 0.03, b + 0.03): ORG.block(i, 'lit wood', x - 0.035, x + 0.035, o - 0.3, o, LOFT + 1.5, LOFT + 0.9 + (h0 if way == 0 or (way > 0) == (x < a + 0.1) else h1) + 0.25, 0xc9ccd0, 'ib')
for n, u in enumerate((-3.72, 3.72)):                                  # (boards that tell of the church, black, to each side of the door)
    q = Line((u, -5.6), (u, -2.2), (-1 if u > 0 else 1, 0))
    for a, b in ((0.1, 1.05), (1.15, 2.1), (2.2, 3.15)): panel(i, q, (a + b) / 2, Y + 0.35, b - a, 1.95, 0, 0x26262a, 0.02, 'flat', lambda x, y: 0xe9e2d0 if y > 0.86 and x < 0.6 else 0x4b5563 if y < 0.35 else 0x33343a if int(y * 16) % 2 else 0x26262a)
for u in (-3.0, 0.0, 3.0): H.lamps.append((u, V0 - 1.0, LOFT + 2.6, 2.2))

# ---------------------------------------------------------------- pews with a broad way between them and a cross way at the south door; the pulpit, the font, the altar
CROSS = (MIDS[2] - 2.3, MIDS[2] + 2.3)
for u0, u1 in ((-6.35, -1.95), (1.95, 6.35)): pews(i, u0, u1, CROSS[1], V0 - 3.4, (0, -1), step=1.0, col=CREAM, trim=0xe3d6b8); pews(i, u0, u1, V1 + 3.0, CROSS[0], (0, -1), step=1.0, col=CREAM, trim=0xe3d6b8)
carpet(i, box(-0.85, V1, 0.85, -2.2), Y + 0.012, 0xa02f1e, 0xb9512c)
pu, pv = -5.55, V1 + 1.35                                                  # (the pulpit, by the arch: a carved tub on one leg, its roof with a crown)
i.lathe('lit wood', pu, pv, [(0.16, Y), (0.16, Y + 1.3), (0.35, Y + 1.7), (0.82, Y + 2.05), (0.86, Y + 3.1), (0.95, Y + 3.18), (0.8, Y + 3.18), (0.78, Y + 2.1)], DARKW, 8, cap=False); i.lathe('lit wood', pu, pv, [(0.0, Y + 4.95), (1.1, Y + 5.0), (1.15, Y + 5.22), (0.6, Y + 5.5), (0.45, Y + 5.95), (0.0, Y + 6.5)], DARKW, 8, cap=False)
for j in range(8):
    t = math.pi * (j + 0.5) / 4; c, s = math.cos(t), math.sin(t); i.bar('lit render', (pu + c * 0.86, pv + s * 0.86, Y + 2.12), (pu + c * 0.9, pv + s * 0.9, Y + 3.05), 0.07, 0.07, GILT); i.lathe('lit render', pu + c * 1.05, pv + s * 1.05, [(0.05, Y + 5.22), (0.09, Y + 5.32), (0.0, Y + 5.55)], GILT, 5, cap=False)
Line((-HALF, V0), (-HALF, V1), (1, 0)).block(i, 'lit wood', V0 - pv - 0.7, V0 - pv + 0.7, 0, 0.05, Y + 3.1, Y + 5.0, DARKW, 'i'); post(pu, pv, 0.8, 0.8, Y + 3.2)
i.lathe('lit render', 5.3, V1 + 1.4, [(0.42, Y), (0.2, Y + 0.25), (0.17, Y + 0.7), (0.5, Y + 0.98), (0.48, Y + 1.04), (0.0, Y + 0.92)], 0xcfc4b2, 10, cap=False); post(5.3, V1 + 1.4, 0.45, 0.45, Y + 1.1)

al = Line((-CK, -44.3), (CK, -44.3), (0, 1)); ac = CK                       # (the altar: a dais, the table, a carved front of two storeys, its columns turned and gilded)
i.box('lit slabs', -3.2, 3.2, -45.0, -41.4, Y, Y + 0.16, 0xc3b8a6); i.box('lit render', -1.6, 1.6, -43.6, -42.7, Y + 0.16, Y + 1.12, 0xf4f0e6); i.box('lit render', -1.7, 1.7, -43.66, -42.64, Y + 1.12, Y + 1.2, 0xe9dcc4)
block = lambda s0, s1, o0, o1, y0, y1, c, part='lit wood', skip='i': al.block(i, part, ac + s0, ac + s1, o0, o1, Y + y0, Y + y1, c, skip)
block(-2.35, 2.35, -0.4, 0.1, 0.16, 2.0, DARKW); block(-2.1, 2.1, -0.4, 0.0, 2.0, 5.5, 0x4f6b74); block(-2.5, 2.5, -0.4, 0.45, 5.5, 5.85, DARKW, skip=''); block(-1.3, 1.3, -0.4, 0.0, 5.85, 7.7, 0x4f6b74); block(-1.55, 1.55, -0.4, 0.35, 7.7, 7.92, DARKW, skip='')
night = lambda a, b: mixed(0x54506a, 0xe0a58e, max(0.0, min(1.0, 1.3 * (0.75 - b))))
cross_ = lambda a, b: 0x6a4a35 if (abs(a - 0.5) < 0.05 and b > 0.12) or (abs(b - 0.7) < 0.04 and abs(a - 0.5) < 0.3) else night(a, b)
def fine_panel(s, y, w, h, pic, n, m):
    o = Op(s, w, y, y + h, 0.3); sheet(i, 'lit render', al, o.poly(0.12, 0.12).difference(o.poly()), GILT, 0.09, size=9)
    for a in range(n):
        for b in range(m):
            q = o.poly().intersection(box(s - w / 2 + w * a / n, y + h * b / m, s - w / 2 + w * (a + 1) / n, y + h * (b + 1) / m))
            if not q.is_empty and q.geom_type == 'Polygon': sheet(i, 'lit render', al, q, pic((a + 0.5) / n, (b + 0.5) / m), 0.05, size=9)
fine_panel(ac, Y + 2.3, 1.9, 2.95, cross_, 10, 14); panel(i, al, ac, Y + 6.1, 1.2, 1.35, 0xe9c98e, GILT, 0.0, 0.3, lambda a, b: mixed(0xfff0c8, 0xd59a78, min(1.0, 2.2 * math.hypot(a - 0.5, b - 0.55))))
for e in (-1, 1):
    for d in (1.4, 1.9):
        c = al.p(ac + e * d, 0.22); i.lathe('lit wood', *c, [(0.17, Y + 2.0), (0.12, Y + 2.15), (0.13, Y + 2.7), (0.1, Y + 3.2), (0.13, Y + 3.7), (0.1, Y + 4.2), (0.13, Y + 4.7), (0.1, Y + 5.1), (0.19, Y + 5.45)], GILT if d < 1.6 else 0xe7ddca, 8, cap=False)
    c = al.p(ac + e * 1.0, 0.18); i.lathe('lit wood', *c, [(0.11, Y + 5.85), (0.08, Y + 6.0), (0.08, Y + 7.3), (0.13, Y + 7.65)], GILT, 7, cap=False)
    q = [(ac + e * 2.15, Y + 2.1), (ac + e * 2.95, Y + 2.3), (ac + e * 2.6, Y + 3.2), (ac + e * 2.9, Y + 4.1), (ac + e * 2.15, Y + 5.4)]; sheet(i, 'lit render', al, Polygon(q).buffer(0), GILT, 0.02, size=9); q = [(ac + e * 1.35, Y + 5.85), (ac + e * 2.3, Y + 5.85), (ac + e * 1.8, Y + 6.5), (ac + e * 1.35, Y + 7.5)]; sheet(i, 'lit render', al, Polygon(q).buffer(0), GILT, 0.02, size=9)
    for s in (0.45, 1.1): c = (e * s, -43.35); i.lathe('lit render', *c, [(0.09, Y + 1.2), (0.03, Y + 1.27), (0.03, Y + 1.6)], GILT, 6, cap=False); i.lathe('lamp', *c, [(0.028, Y + 1.6), (0.028, Y + 1.9)], 0xfff0d2, 5)
    i.lathe('lit render', e * 2.7, -42.2, [(0.3, Y + 0.16), (0.26, Y + 0.6)], 0xb98f76, 8, cap=False); plant(i, e * 2.7, -42.2, 1.3)
i.bar('lamp', (0, -44.2, Y + 7.95), (0, -44.2, Y + 8.75), 0.09, 0.05, 0xffe9b8); i.bar('lamp', (-0.25, -44.2, Y + 8.45), (0.25, -44.2, Y + 8.45), 0.09, 0.05, 0xffe9b8)
post(0, -44.2, 2.6, 0.8, Y + 7); post(0, -43.15, 1.7, 0.55, Y + 1.25); H.lamps += [(e * 1.9, -41.9, Y + 3.4, 2.2) for e in (-1, 1)]
rail = Line((-CH, -40.9), (CH, -40.9), (0, 1))                               # (the rail before it, open in the middle)
for s0, s1 in ((0.3, 4.0), (8.1, 11.8)):
    rail.block(i, 'lit wood', s0, s1, -0.12, 0.12, Y + 0.84, Y + 0.94, DARKW); rail.block(i, 'lit wood', s0, s1, -0.08, 0.08, Y, Y + 0.1, DARKW); post(*rail.p((s0 + s1) / 2), (s1 - s0) / 2, 0.13, Y + 1.0, rail.d)
    for s in np.arange(s0 + 0.12, s1, 0.33): i.lathe('lit render', *rail.p(s), [(0.05, Y + 0.1), (0.03, Y + 0.34), (0.065, Y + 0.58), (0.03, Y + 0.84)], 0xe3d6c2, 5, cap=False)

# the lights: crowns down the middle, a lamp on each pier; tablets in the aisles, the numbers of the hymns
def great(u, v, y, r, up, power):
    """The gilded chandelier: a great chased ball, two tiers of curling arms with candles."""
    i.lathe('lit metal', u, v, [(0.0, y - 0.72), (0.08, y - 0.66), (0.14, y - 0.55), (0.34, y - 0.4), (0.42, y - 0.12), (0.36, y + 0.14), (0.16, y + 0.32), (0.1, y + 0.6), (0.18, y + 0.75), (0.05, y + 0.95)], GILT, 12, cap=False); i.bar('lit render', (u, v, y + 0.9), (u, v, up), 0.025, 0.025, 0x5a4a35, 'az')
    for n, q, h in ((10, r, 0.0), (8, r * 0.62, 0.62)):
        for j in range(n):
            t = 2 * math.pi * (j + (0.5 if h else 0)) / n; c, s_ = math.cos(t), math.sin(t); i.tube('lit metal', [(u + c * d, v + s_ * d, y + h + g) for d, g in ((0.2, 0.05), (q * 0.45, -0.2), (q * 0.62, 0.06), (q * 0.8, -0.12), (q, 0.02))], 0.028, GILT, 4)
            i.lathe('lit metal', u + c * q, v + s_ * q, [(0.03, y + h), (0.1, y + h + 0.06), (0.04, y + h + 0.08)], GILT, 6, cap=False); i.box('lamp', u + c * q - 0.024, u + c * q + 0.024, v + s_ * q - 0.024, v + s_ * q + 0.024, y + h + 0.08, y + h + 0.34, 0xf3f1ea, 'b')
    [H.lamps.append((u + r * 0.6 * math.cos(2.1 * j), v + r * 0.6 * math.sin(2.1 * j), y - 0.7, power)) for j in range(3)]
for n, m in enumerate(MIDS): great(0, m, Y + 6.4, 1.45, vault_(0), 4.4) if n in (1, 3) else chandelier(i, 0, m, Y + 6.8, 0.85, 10, vault_(0), col=GILT, power=4.0)
chandelier(i, 0, -39.0, Y + 6.8, 0.95, 10, dome(0, -39.0), power=3.0)
for e in (-1, 1):
    for a, b in BAYS[:3]:
        c = (e * (HALF - 0.42), b); i.bar('lit render', (e * (HALF - 0.2), b, Y + 2.9), (*c, Y + 2.9), 0.04, 0.04, GILT); i.lathe('lamp', *c, [(0.06, Y + 2.9), (0.11, Y + 3.15), (0.04, Y + 3.35)], 0xffe9c4, 6, cap=False); H.lamps.append((e * (HALF - 0.8), b, Y + 3.2, 1.3))
    for m in MIDS: H.lamps.append((e * 8.4, m, AISLE_Y - 1.2, 1.4))
for l in (SOUTH, NORTH):
    for a, b in BAYS[:3]: s = l.at(l.a[0], b); panel(i, room(l), s, Y + 1.7, 0.95, 1.5, 0x55525a if l is SOUTH else 0x7d4a44, GILT, 0.0, 'round')
hymn = Line((HALF, V0), (HALF, V1), (-1, 0)); s = V0 - (V1 + 0.95); hymn.block(i, 'lit wood', s - 0.35, s + 0.35, 0, 0.06, Y + 2.3, Y + 3.5, DARKW, 'i')
for j, t in enumerate(('217', '84', '391')): letters(i, hymn, s - width(t, 0.26) / 2, Y + 3.14 - 0.36 * j, t, 0.26, 0xf4ecd8, 0.07, 'lit paint', 0.01)
for e in (-1, 1): post(e * 2.2, 1.0, 0.5, 1.0, E0 + 0.6); post(e * 2.02, -0.15, 0.24, 0.4, E0 + 5)      # (outside: the steps beside the ramp, the porch's cheeks)
for l, o in ((NORTH, None), (SOUTH, south)):                               # (the aisles' own walls, open at the south door; the towers' feet)
    a, b = sorted((l.at(l.a[0], V0), l.at(l.a[0], V1))); x = a
    if o: wall(l.p(x, -0.9), l.p(o.s - 1.35, -0.9), l.I, AISLE_Y); x = o.s + 1.35; wall(l.p(o.s - 1.35), l.p(o.s - 1.35, -0.9), l.E, AISLE_Y); wall(l.p(x), l.p(x, -0.9), l.W, AISLE_Y); wall(l.p(o.s - 1.35, -0.9), l.p(x, -0.9), l.I, AISLE_Y, o.spring + 0.12)
    wall(l.p(x, -0.9), l.p(b, -0.9), l.I, AISLE_Y)
s = WEST.at(0, 0); wall(WEST.p(s - 4.0, -0.9), WEST.p(s - 1.5, -0.9), WEST.I, LOFT); wall(WEST.p(s + 1.5, -0.9), WEST.p(s + 4.0, -0.9), WEST.I, LOFT); [wall(WEST.p(s + d * 1.5), WEST.p(s + d * 1.5, -0.9), WEST.E if d < 0 else WEST.W, LOFT) for d in (-1, 1)]
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(free=H.poly.buffer(1.8, join_style=2), power=1.35)
