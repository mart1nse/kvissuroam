"""Rapla's church of Mary Magdalene from inside: its nave between two rows of arches, the choir and the organ loft, driven into. Run: <venv python> tools/rpl/blender/kirikin.py,
then landmarks.py --file kirik

Its outside is landmarks.py's, in the same frame (u along the west front to the south, v out to the street), its two doors opened there. Both are the real ones: the west portal
between the towers and the side door in the south aisle's third bay, each about a metre wider than in life. No plan was found. What the outside tells is kept: the four bays, the high
nave over its narrow aisles, every window, the choir's five sides. The altar and the pulpit are of Ackermann's and Rabe's workshops and the organ is the Kriisa brothers' (written so
of the church); how they look here, the pews and where each thing stands are made up, with ways left for a car."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

PLASTER, PIER, HONEY, DADO, DARKW, GILT, DOORC = 0xf0eadc, 0xe3dacb, 0xd3b68c, 0xcfc3b4, 0x6b4a3a, 0xc9a45c, 0x8a3a3e
O, E0 = (-2743.8, 1751.78), 63.4                                          # (where landmarks.py's front has its middle and its y 0)
P0 = [(-4.77, -0.5), (4.77, -0.5), (4.77, -0.25), (11.07, -0.25), (11.07, -6.55), (9.95, -6.55), (9.95, -36.2), (9.45, -36.2), (9.45, -46.0), (6.7, -48.75)]
RIM = P0 + [(-u, v) for u, v in P0[:1:-1]]
Y, SPRING, RISE, AISLE_Y = 63.75, E0 + 13.0, 3.9, E0 + 10.2                # (the floor; where the nave's vault begins and how much it rises; the aisles' ceiling)
begin('kirik', O, (O[0] + 0.0245, O[1] + 0.9997), RIM, Y, AISLE_Y, 6.0, E0 + 13.9, city='rpl')
kept(0.02); thick(0.9); i = kit('in')
side = lambda u, v: front(u, v, H.F)
WEST, SOUTH, NORTH = side(0, -0.5), side(9.95, -20), side(-9.95, -20)
HALF, BACK, V0, V1 = 6.9, 7.8, -6.9, -35.5                                 # the nave: half its width, the arches' other face, its two ends
BAYS = [(-6.9, -13.75), (-13.75, -20.6), (-20.6, -27.5), (-27.5, -34.6)]; MIDS = [(a + b) / 2 for a, b in BAYS]
vault_ = lambda u, v=0: SPRING + RISE * math.sqrt(max(0.0, 1 - min(1.0, abs(u) / HALF) ** 2))
curve = lambda l, n=16: [(l.L * j / n, vault_(l.p(l.L * j / n)[0])) for j in range(n + 1)]

# ---------------------------------------------------------------- the doors
west = gate('the west portal', WEST, WEST.at(0, 0), 3.0, 4.55, far=3.2, wood=DOORC, trim=None, wall=0xd8d1c3, inwall=PLASTER, col2=DOORC, deep=0.3)
south = gate('the south door', SOUTH, SOUTH.at(9.95, MIDS[2]), 2.7, 3.75, far=2.4, wood=DOORC, trim=None, wall=0xd8d1c3, inwall=PLASTER, col2=DOORC, deep=0.3)

# ---------------------------------------------------------------- the floors: the porch under the towers, nave, aisles, choir
flags = lambda a, b: (0xd9cfbf, 0xbfb1a0)[(a + b) % 2]
NAVE = box(-HALF, V1, HALF, V0)
CH = 6.05; CV, CK, C1 = -45.1, CH * 0.4142, -36.6; OCT = [(CH, C1), (CH, CV + CH * 0.5858), (CK, CV), (-CK, CV), (-CH, CV + CH * 0.5858), (-CH, C1)]; CHOIR = Polygon(OCT)
LOFT = Y + 4.1                                                             # (the organ loft's floor)
hall(NAVE, 'lit slabs', flags, None, 1.2, cy=SPRING); vault(NAVE, vault_, 1.6, HONEY, 'lit boards')
hall(box(-4.0, V0, 4.0, -1.4), 'lit slabs', flags, 0xe9e0cf, 1.2, cy=LOFT - 0.35, csize=1.4)
for a, b in ((-9.05, -HALF), (HALF, 9.05)): hall(box(a, V1, b, V0), 'lit slabs', 0xcabda9, PLASTER, 1.2, cy=AISLE_Y)
hall(box(-4.9, C1, 4.9, V1), 'lit slabs', flags, None, 1.2, cy=SPRING); hall(CHOIR, 'lit slabs', lambda a, b: (0xd8c3b0, 0xa98c80)[(a + b) % 2], None, 1.2, cy=E0 + 12)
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
    course(l.shifted(-0.9), E0 + 4.6, [(0.08, 0.1), (0.14, 0.06)], PIER, a, b, 'lit render', i)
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
for v in [b for a, b in BAYS[:3]] + [V0 - 0.35, V1 + 0.35]:
    rib(i, [(HALF * math.cos(t) * 0.985, v, SPRING + RISE * math.sin(t) - 0.06) for t in np.linspace(0, math.pi, 17)], 0.36, 0.2, PLASTER)

# the west wall: the towers' feet, between them the porch below and the loft over it; the wall with the arch to the choir
W_ = Line((HALF, V0), (-HALF, V0), (0, -1)); wide = Op(HALF, 8.0, Y, Y + 11.6); arches(W_, 0.6, [wide], Y, curve(W_), [(0, SPRING), (W_.L, SPRING)], PLASTER, trim=PIER, band=0.3)
for e in (-1, 1): z = Line((e * 4.0, -1.4), (e * 4.0, V0 + 0.61), (-e, 0)); inner(z, [], Y, E0 + 12.4, PLASTER, dado=dado); wall(z.a, z.b, z.n, LOFT)
gable = [Op(WEST.at(d, 0), 0.6, E0 + 11.5, E0 + 13.0) for d in (-2.34, 0.0, 2.34)]; lining(WEST, [west], Y, E0 + 12.4, PLASTER, s0=WEST.at(-4.0, 0), s1=WEST.at(4.0, 0), dado=dado); tiles(i, 'lit render', box(-4.0, V0 + 0.6, 4.0, -1.4), E0 + 12.4, 1.5, PLASTER, -1)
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
tiles(i, 'lit boards', over_, LOFT - 0.35, 1.5, 0xe9e0cf, -1); tiles(i, 'lit boards', unary_union([over_, box(-4.0, V0, 4.0, -1.4)]), LOFT, 2.4, OAK2, 1)
hall(over_, None, None, cy=LOFT - 0.35)
front_.block(i, 'lit boards', 0, front_.L, -0.12, 0.0, LOFT - 0.5, LOFT + 1.0, 0xe6dac4, 'az'); front_.block(i, 'lit wood', 0, front_.L, -0.22, 0.1, LOFT + 1.0, LOFT + 1.1, DARKW, 'az'); front_.block(i, 'lit wood', 0, front_.L, 0.0, 0.08, LOFT - 0.5, LOFT - 0.38, DARKW, 'iaz')
for j in range(11): o = Op(0.65 + j * 1.25, 0.8, LOFT - 0.2, LOFT + 0.82); sheet(i, 'lit render', front_, o.poly(0.07).difference(o.poly()), GILT, 0.03, size=9); sheet(i, 'lit render', front_, o.poly(), 0xb9cbd6, 0.012, size=9)
for u in (-4.6, 4.6): column(i, u, V0 - 1.35, 0.19, PIER, y1=LOFT - 0.35)
organ(i, Line((-4.0, -3.2), (4.0, -3.2), (0, -1)), 4.0, LOFT, 6.8, 7.4, 0x8a5f42, GILT)
for u in (-2.6, 2.6): H.lamps.append((u, -5.6, LOFT - 0.6, 2.4)); i.lathe('lamp', u, -5.6, [(0.0, LOFT - 0.6), (0.2, LOFT - 0.5), (0.12, LOFT - 0.36)], 0xfff0d2, 8, cap=False)
for u in (-3.0, 0.0, 3.0): H.lamps.append((u, V0 - 1.0, LOFT + 2.6, 1.0))

# ---------------------------------------------------------------- pews with a broad way between them and a cross way at the south door; the pulpit, the font, the altar
CROSS = (MIDS[2] - 2.3, MIDS[2] + 2.3)
for u0, u1 in ((-6.35, -1.95), (1.95, 6.35)): rows(i, u0, u1, CROSS[1], V0 - 3.4, (0, -1), step=1.0, col=0x8d6a4c); rows(i, u0, u1, V1 + 3.0, CROSS[0], (0, -1), step=1.0, col=0x8d6a4c)
tiles(i, 'lit render', box(-0.75, V1, 0.75, -2.2), Y + 0.012, 1.6, 0x9d4c55, 1)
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
for m in MIDS: chandelier(i, 0, m, Y + 6.6, 1.3, 14, vault_(0), power=4.2)
chandelier(i, 0, -39.0, Y + 6.8, 0.95, 10, dome(0, -39.0), power=3.0)
for e in (-1, 1):
    for a, b in BAYS[:3]:
        c = (e * (HALF - 0.42), b); i.bar('lit render', (e * (HALF - 0.2), b, Y + 2.9), (*c, Y + 2.9), 0.04, 0.04, GILT); i.lathe('lamp', *c, [(0.06, Y + 2.9), (0.11, Y + 3.15), (0.04, Y + 3.35)], 0xffe9c4, 6, cap=False); H.lamps.append((e * (HALF - 0.8), b, Y + 3.2, 1.3))
    for m in MIDS: H.lamps.append((e * 8.4, m, AISLE_Y - 1.2, 1.4))
for l in (SOUTH, NORTH):
    for a, b in BAYS[:3]: s = l.at(l.a[0], b); panel(i, l.shifted(-0.9), s, Y + 1.7, 0.95, 1.5, 0x55525a if l is SOUTH else 0x7d4a44, GILT, 0.0, 'round')
hymn = Line((HALF, V0), (HALF, V1), (-1, 0)); s = V0 - (V1 + 0.95); hymn.block(i, 'lit wood', s - 0.35, s + 0.35, 0, 0.06, Y + 2.3, Y + 3.5, DARKW, 'i')
for j, t in enumerate(('217', '84', '391')): letters(i, hymn, s - width(t, 0.26) / 2, Y + 3.14 - 0.36 * j, t, 0.26, 0xf4ecd8, 0.07, 'lit paint', 0.01)
for e in (-1, 1): post(e * 2.2, 1.0, 0.5, 1.0, E0 + 0.6); post(e * 2.02, -0.15, 0.24, 0.4, E0 + 5)      # (outside: the steps beside the ramp, the porch's cheeks)
for l, o in ((NORTH, None), (SOUTH, south)):                               # (the aisles' own walls, open at the south door; the towers' feet)
    a, b = sorted((l.at(l.a[0], V0), l.at(l.a[0], V1))); x = a
    if o: wall(l.p(x, -0.9), l.p(o.s - 1.35, -0.9), l.I, AISLE_Y); x = o.s + 1.35; wall(l.p(o.s - 1.35), l.p(o.s - 1.35, -0.9), l.E, AISLE_Y); wall(l.p(x), l.p(x, -0.9), l.W, AISLE_Y); wall(l.p(o.s - 1.35, -0.9), l.p(x, -0.9), l.I, AISLE_Y, o.spring + 0.12)
    wall(l.p(x, -0.9), l.p(b, -0.9), l.I, AISLE_Y)
s = WEST.at(0, 0); wall(WEST.p(s - 4.0, -0.9), WEST.p(s - 1.5, -0.9), WEST.I, LOFT); wall(WEST.p(s + 1.5, -0.9), WEST.p(s + 4.0, -0.9), WEST.I, LOFT); [wall(WEST.p(s + d * 1.5), WEST.p(s + d * 1.5, -0.9), WEST.E if d < 0 else WEST.W, LOFT) for d in (-1, 1)]
finish(free=H.poly.buffer(1.8, join_style=2), power=1.35)
