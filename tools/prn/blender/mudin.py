"""The Mud Baths in Pärnu, their rooms one drives into. Run: <venv python> tools/prn/blender/mudin.py

Their outside stays tools/prn/blender/mud.py's. The way in is the real one: up the steps, between the two middle columns of the portico and through the door in
the middle of its back wall. For a car a ramp lies on the steps, the two middle columns stand 0.6 m further apart to each side and the door is 3 m wide (1.4 in
life).

Inside it is the architects' ground plan of the restoration (published with it, 1 plan px = 5.8 cm, laid on the survey's outline to within 10 cm) and the
photographs of it: a square vestibule under a shallow dome with an eye of coloured glass, a hall of four columns with a coffered vault and a white statue in its
apse, a dark room of white baths, the long mud corridor between raw brick walls under its row of high windows, and small treatment rooms along it. Wider than
in life, for a car: the way past the statue (two narrow doors made one of 3.8 m) and the corridor (4.6 m for 2.6). The corridor's last bay is the house's
relaxation room, which lies in the north wing in life; the wings, the pool in their apse and the hotel behind are not opened."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                  # noqa: E402,F403

PINK, CREAM, WHITE, PLASTER, SKIRT, DARK_, OLIVE = 0xe6c4ae, 0xf1e7d6, 0xf6f1e8, 0xf0e8d6, 0xa9a5a4, 0x6b6663, 0x55574f
RED, FLOOR_, RUN = 0xb0785e, 0x5b534f, 0x4a4240
G, Y, BEAM = 1.9, 2.72, 8.1                                             # (the unit's own zero; the floor; the portico's beam)
HW, FR, BACK, MID, END = 8.73, 0.12, -4.1, -20.0, -52.6                 # half its width, the columns' front, the portico's back wall, where the long wing begins and ends
OUT = [(-HW, FR), (HW, FR), (HW, MID), (8.55, MID), (8.55, END), (-8.55, END), (-8.55, MID), (-HW, MID)]
begin('mudin', (2737.5, 3086.9), (2729.0, 3081.7), OUT, Y, 8.9, 5.6, 6.6, city='prn')      # (u: to the left as one comes in, v: out to the street)
kept(); thick(0.45)
side = lambda u, v: front(u, v, H.F)
F = side(0, FR); over = roof_over(-862, 2737, 3087, 90); i, k = kit('in'), kit('shell')

# ---------------------------------------------------------------- the way in: a ramp over the steps, the door in the portico's back wall
D = door('portico', F.p(F.at(0, FR)), 3.0, 3.8, BEAM, line=F); D['op'] = Op(D['s'], 3.0, Y, BEAM - 0.3, 'flat'); ramp(F, D['s'] - 1.62, D['s'] + 1.62, 3.8, Y, D['g'] - 0.04)
P = Line((-8.28, BACK), (8.28, BACK), (0, 1)); op = Op(P.at(0, 0), 3.0, Y, Y + 4.3, 'round')
way_in(P, op, 0.5, box(P.at(0, 0) - 1.74, Y - 0.02, P.at(0, 0) + 1.74, G + 6.19), PINK, CREAM, WHITE, wood=0x6a7f74, leaf=False)
for u in (-6.75, -4.05, -1.95, 1.95, 4.05, 6.75): post(u, -0.45, 0.42, 0.42, BEAM)
for s in (-1, 1): post(s * (1.5 + 8.28) / 2, BACK - 0.25, (8.28 - 1.5) / 2, 0.25, 8.9)

# ---------------------------------------------------------------- the rooms
V, W1, W2, W3 = 4.1, -13.55, -13.95, -19.1                              # half the vestibule; its back wall's two faces; the hall's back wall
A, C4, BR = -19.5, -28.2, 2.3                                           # the room of baths from A to C4; half the corridor
LAST = -45.0
PORT, VEST, HALL, TUBS, MUDWAY, REST = box(-8.7, BACK, 8.7, FR), box(-V, W1, V, BACK - 0.5), box(-8.28, W3, 8.28, W2), box(-8.1, C4, 8.1, A), box(-BR, LAST, BR, C4), box(-7.9, -52.15, 7.9, LAST - 0.3)
hall(PORT.union(box(-1.5, BACK - 0.55, 1.5, BACK + 0.05)), None, ceil=None, cy=BEAM)
RING, EYE, CORN = 3.95, 1.75, Y + 5.3; C = (0.0, (W1 + BACK - 0.5) / 2); ringed = Point(*C).buffer(RING, 12)
saucer = lambda r: CORN + 0.25 + 1.75 * math.sqrt(max(0.0, 1 - (r / RING) ** 2)); dome = lambda u, v: saucer(math.hypot(u - C[0], v - C[1]))
for q, cy in ((VEST, CORN), (HALL, Y + 4.2), (TUBS, 5.4), (MUDWAY, Y + 5.2), (REST, 5.4)): hall(q, None, ceil=None, cy=cy)
hall(box(-1.95, W2 - 0.05, 1.95, W1 + 0.05), 'lit slabs', 0xddd6c6, None, 1.2, cy=Y + 4.0); hall(box(2.4, A - 0.05, 6.2, W3 + 0.05), 'lit slabs', 0x8d8782, None, 1.2, cy=Y + 2.7)
hall(box(-1.6, LAST - 0.35, 1.6, LAST + 0.05), 'lit slabs', FLOOR_, None, 1.2, cy=Y + 2.6)
under(over, 'the vestibule', ringed, lambda u, v: dome(u, v) + 0.4)
def tiled_floor(room, pale=0xe9e2d2, dark=0x9c948c, q=0.62):
    """Pale tiles, a small dark one across each second corner, a dark band along the walls."""
    tiles(i, 'lit slabs', room, Y, 1.24, pale, 1); a, b, c, d = room.bounds; n, m = int((c - a - 1.0) / q), int((d - b - 1.0) / q)
    for x in range(n):
        for z in range(m):
            if (x + z) % 2: p, r = (a + c) / 2 + (x - (n - 1) / 2) * q, (b + d) / 2 + (z - (m - 1) / 2) * q; i.face('lit slabs', [(p - 0.13, r, Y + 0.012), (p, r - 0.13, Y + 0.012), (p + 0.13, r, Y + 0.012), (p, r + 0.13, Y + 0.012)], dark, (0, 0, 1))
    tiles(i, 'lit slabs', room.buffer(-0.3, join_style=2).difference(room.buffer(-0.42, join_style=2)), Y + 0.014, 1.6, dark, 1)
tiled_floor(VEST); tiled_floor(HALL)

# the vestibule: corners over a cornice of beads, a saucer up to a ring, the eye of coloured glass over it
tiles(i, 'lit render', VEST.difference(ringed), CORN + 0.25, 1.2, PLASTER, -1)
n = 32; ang = [2 * math.pi * q / n for q in range(n + 1)]; at = lambda a, r, y: (C[0] + r * math.cos(a), C[1] + r * math.sin(a), y); STEPS = (RING, 3.6, 3.1, 2.5, EYE + 0.35)
for q, (a, b) in enumerate(zip(ang, ang[1:])):
    m = (a + b) / 2; inn = lambda z: (-math.cos(m), -math.sin(m), z)
    for r0, r1 in zip(STEPS, STEPS[1:]): i.face('lit render', [at(a, r0, saucer(r0)), at(b, r0, saucer(r0)), at(b, r1, saucer(r1)), at(a, r1, saucer(r1))], dim(PLASTER, 0.97 + 0.05 * rnd.random()), inn(-1.2))
    y = saucer(EYE + 0.35); i.face('lit render', [at(a, EYE + 0.35, y), at(b, EYE + 0.35, y), at(b, EYE, y), at(a, EYE, y)], CREAM, (0, 0, -1)); i.face('lit render', [at(a, EYE, y), at(b, EYE, y), at(b, EYE, y + 0.42), at(a, EYE, y + 0.42)], CREAM, inn(0))
    for r, y_, w in ((RING - 0.04, CORN + 0.22, 0.14), (EYE + 0.32, y - 0.05, 0.12)): i.bar('lit wood', at(a, r, y_), at(b, r, y_), w, 0.1, WHITE, 'az')
    t = y + 0.4; star = (0xd98c86, 0x3f7a68)[(q // 2) % 2]; f0, f1 = (1.55, 0.75) if q % 2 == 0 else (0.75, 1.55)      # (a star of rose on green, blue in the outer field)
    i.face('lamp', [at(a, EYE, t), at(b, EYE, t), at(b, f1, t), at(a, f0, t)], 0x4d86a8 if (q // 4) % 2 else 0x3f7a68, (0, 0, -1), True); i.face('lamp', [at(a, f0, t), at(b, f1, t), at(b, 0.42, t), at(a, 0.42, t)], star, (0, 0, -1), True); i.face('lamp', [at(a, 0.42, t), at(b, 0.42, t), at(m, 0.0, t)], 0xf0d57a, (0, 0, -1), True)
    if q % 4 == 0: i.bar('lit wood', at(a, 0.1, t - 0.02), at(a, EYE, t - 0.02), 0.05, 0.04, WHITE, 'az')
for q in range(8): a = math.pi / 8 + q * math.pi / 4; i.lathe('lamp', *at(a, 1.3, 0)[:2], [(0.0, saucer(EYE + 0.35) + 0.36), (0.16, saucer(EYE + 0.35) + 0.37)], 0xf3dc7c, 8, cap=False)
lamp(*C, saucer(EYE) - 0.5, 4.2); [lamp(C[0] + 2.2 * math.cos(a), C[1] + 2.2 * math.sin(a), Y + 4.4, 0.8) for a in (0.8, 2.4, 3.9, 5.5)]
Vf, Vb = Line((V, BACK - 0.5), (-V, BACK - 0.5), (0, -1)), Line((-V, W1), (V, W1), (0, 1)); SK = (0.42, SKIRT, 'lit render')
inner(Vf, [Op(V, 3.0, Y, Y + 4.3, 'round')], Y, CORN + 0.25, PLASTER, SK); ARCH = Op(V, 3.9, Y, Y + 4.75, 'round')
arches(Vb, 0.4, [ARCH], Y, CORN + 0.25, [(0, Y + 4.8), (2 * V, Y + 4.8)], PLASTER, trim=WHITE, band=0.22)
fan(i, Vb, ARCH, -0.2, WHITE, 6, 0.05, rings=2)                         # (the glazed screen: its fan stays up, its doors stand open)
for s in (-1.95, 1.95): Vb.block(i, 'lit wood', V + s - 0.06, V + s + 0.06, -0.26, -0.14, Y, ARCH.spring, WHITE, 'tb')
for e in (-1, 1):
    l = Line((e * V, W1), (e * V, BACK - 0.5), (-e, 0)); wall(l.a, l.b, l.n, 8.9); q = [Op(l.at(e * V, v), 1.75, Y, Y + 3.7, 'round') for v in (-12.2, -9.08, -5.96)]
    inner(l, q, Y, CORN + 0.25, PLASTER, SK); [niche(i, l, o, 0.16, dim(PLASTER, 0.98)) for o in q]
    for j, o in enumerate(q):
        glazed(i, l, o.s, 1.5, Y, 2.35, 0xf0ebdf, -0.15, 0xe3cfa8 if j < 2 else 0x8d8476); i.lathe('lit render', *l.p(o.s, -0.14), [(0.0, Y + 2.85), (0.16, Y + 2.95), (0.05, Y + 3.15), (0.12, Y + 3.3), (0.0, Y + 3.5)], WHITE, 6, cap=False)
    for v in (-10.64, -7.52): sconce(i, l, l.at(e * V, v), Y + 2.45)
for l in (Vf, Vb, *(Line((e * V, W1), (e * V, BACK - 0.5), (-e, 0)) for e in (-1, 1))): cornice(i, l, CORN - 0.05, [(0.08, 0.1), (0.2, 0.12), (0.14, 0.08)], WHITE)
for u in (-3.3, 3.3): i.lathe('lit wood', u, BACK - 1.35, [(0.3, Y), (0.42, Y + 0.3), (0.45, Y + 0.7), (0.4, Y + 0.72), (0.34, Y + 0.4), (0.0, Y + 0.38)], 0x9a7350, 10, cap=False); post(u, BACK - 1.35, 0.42, 0.42, Y + 1.0)

# the hall of four columns: a coffered vault over its middle, flat bays to the sides, the statue in its apse
SP = Y + 3.05; HALF = 2.05
for u in (-2.3, 2.3):
    for v in (W2 - 0.3, W3 + 0.3): i.lathe('lit render', u, v, [(0.3, Y), (0.3, Y + 0.1), (0.22, Y + 0.24), (0.21, Y + 1.6), (0.19, SP - 0.45), (0.24, SP - 0.4), (0.3, SP - 0.24)], WHITE, 14, cap=False); i.box('lit render', u - 0.32, u + 0.32, v - 0.32, v + 0.32, SP - 0.24, SP - 0.1, WHITE); post(u, v, 0.2, 0.2, SP)
    s = 1 if u > 0 else -1; i.box('lit render', min(u - s * 0.25, u + s * 0.25), max(u - s * 0.25, u + s * 0.25), W3, W2, SP - 0.1, SP + 0.35, WHITE, 't')
m, N_ = 6, 10
for q in range(N_):
    t0, t1 = math.pi * q / N_, math.pi * (q + 1) / N_; a, b = ((-HALF * math.cos(t), SP + 0.3 + 1.45 * math.sin(t)) for t in (t0, t1)); nn = (-(a[0] + b[0]), 0, -2.0)
    for j in range(m):
        z0, z1 = W3 + (W2 - W3) * j / m, W3 + (W2 - W3) * (j + 1) / m; i.face('lit render', [(a[0], z0, a[1]), (b[0], z0, b[1]), (b[0], z1, b[1]), (a[0], z1, a[1])], PLASTER, nn)
        w = lambda p, r, z: ((p[0] * (1 - r) + (a[0] + b[0]) / 2 * r) * 0.985, z, (p[1] * (1 - r) + (a[1] + b[1]) / 2 * r) - 0.02); d = (z1 - z0) * 0.16
        i.face('lit render', [w(a, 0.32, z0 + d), w(b, 0.32, z0 + d), w(b, 0.32, z1 - d), w(a, 0.32, z1 - d)], dim(PLASTER, 0.86), nn)
        c = ((a[0] + b[0]) / 2 * 0.975, (z0 + z1) / 2, (a[1] + b[1]) / 2 - 0.05); i.box('lit render', c[0] - 0.09, c[0] + 0.09, c[1] - 0.09, c[1] + 0.09, c[2] - 0.05, c[2] + 0.03, WHITE, 't')
for e in (-1, 1): tiles(i, 'lit render', box(min(e * 2.5, e * 8.28), W3, max(e * 2.5, e * 8.28), W2), Y + 4.2, 1.5, PLASTER, -1); l = Line((e * 2.55, W3), (e * 2.55, W2), (e, 0)); inner(l, [], SP + 0.3, Y + 4.2, WHITE)
Hf, Hb = Line((8.28, W2), (-8.28, W2), (0, -1)), Line((-8.28, W3), (8.28, W3), (0, 1)); [post(s * (1.95 + 8.28) / 2, (W1 + W2) / 2, (8.28 - 1.95) / 2, 0.2, 8.9) for s in (-1, 1)]
for e in (-1, 1): sheet(i, 'lit render', Hf, box(*sorted((Hf.at(e * V, 0), Hf.at(e * 8.28, 0)))[:1], Y, max(Hf.at(e * V, 0), Hf.at(e * 8.28, 0)), Y + 4.2), PLASTER)
apse, WAY = Op(8.28, 2.7, Y, Y + 4.35, 'round'), Op(8.28 + 4.3, 3.8, Y, Y + 2.72, 'flat')
inner(Hb, [apse, WAY], Y, [(0, Y + 4.2), (8.28 - 2.3, Y + 4.2), (8.28 - 2.05, Y + 4.8), (8.28 + 2.05, Y + 4.8), (8.28 + 2.3, Y + 4.2), (16.56, Y + 4.2)], PLASTER, SK); edge(i, 'lit render', Hb, WAY.pts(), 0, -0.4, WHITE, foot=False)
for s in (-1, 1): Hb.block(i, 'lit wood', WAY.s + s * 1.98 - 0.09, WAY.s + s * 1.98 + 0.09, 0, 0.07, Y, Y + 2.8, WHITE, 'ib')
Hb.block(i, 'lit wood', WAY.s - 2.07, WAY.s + 2.07, 0, 0.07, Y + 2.72, Y + 2.9, WHITE, 'i'); glazed(i, Hb, 8.28 - 4.3, 2.0, Y, 2.5, 0xf0ebdf)
for a, b in ((-8.28, 2.4), (6.2, 8.28)): post((a + b) / 2, (W3 + A) / 2, (b - a) / 2, 0.2, 8.9)
for e in (-1, 1): l = Line((e * 8.28, W3), (e * 8.28, W2), (-e, 0)); inner(l, [], Y, Y + 4.2, PLASTER, SK); wall(l.a, l.b, l.n, 8.9); glazed(i, l, l.L / 2, 1.7, Y, 2.5, 0xf0ebdf); [sconce(i, l, l.L / 2 + q, Y + 2.3) for q in (-1.7, 1.7)]
niche(i, Hb, apse, 0.36, dim(PLASTER, 0.95))
u, v = 0.0, W3 + 0.75; i.lathe('lit render', u, v, [(1.0, Y), (1.0, Y + 0.16), (0.8, Y + 0.18), (0.8, Y + 0.34), (0.42, Y + 0.36), (0.42, Y + 1.3), (0.5, Y + 1.38), (0.0, Y + 1.4)], 0xcfc6b4, 16, cap=False); post(u, v, 0.8, 0.75, Y + 3.0)
WH = 0xf7f3ea; i.lathe('lit render', u, v, [(0.27, Y + 1.4), (0.24, Y + 1.75), (0.17, Y + 2.0), (0.2, Y + 2.2), (0.16, Y + 2.45), (0.22, Y + 2.72), (0.2, Y + 2.86), (0.06, Y + 2.92), (0.06, Y + 2.99)], WH, 9, cap=False)      # (the white marble figure on its block)
i.lathe('lit render', u, v, [(0.0, Y + 2.96), (0.1, Y + 3.04), (0.115, Y + 3.14), (0.0, Y + 3.27)], WH, 8, cap=False); i.tube('lit render', [(u - 0.2, v, Y + 2.82), (u - 0.3, v + 0.06, Y + 2.5), (u - 0.12, v + 0.2, Y + 2.3)], 0.045, WH, 5); i.tube('lit render', [(u + 0.2, v, Y + 2.82), (u + 0.32, v, Y + 2.52), (u + 0.24, v + 0.05, Y + 2.15)], 0.045, WH, 5)
lamp(0, W3 + 3.2, Y + 3.6, 1.7); lamp(0, W3 + 1.7, Y + 3.4, 1.5); [lamp(e * 5.2, (W2 + W3) / 2, Y + 3.7, 2.1) for e in (-1, 1)]
[i.lathe('lamp', e * 5.2, (W2 + W3) / 2, [(0.0, Y + 3.85), (0.3, Y + 3.95), (0.34, Y + 4.12)], 0xffe9c6, 12, cap=False) for e in (-1, 1)]
pot(i, -7.4, W3 + 0.7, 2.1); pot(i, 7.5, W2 - 0.7, 2.0); sofa(i, -5.2, W2 - 0.75, (-1, 0), 2.0, 0x9a8f80)

# ---------------------------------------------------------------- the room of white baths, dark walls, one lamp to each
bow = lambda u: 7.2 + 1.5 * math.sqrt(max(0.0, 1 - (u / 5.92) ** 2)); LOW, TOP = 5.42, 7.95; tiles(i, 'lit slabs', TUBS, Y, 1.5, FLOOR_, 1)
UP = box(-5.7, C4, 5.7, A); tiles(i, 'lit render', TUBS.difference(UP), LOW, 1.7, DARK_, -1); under(over, 'the room of baths', box(-5.7, C4, 5.7, -20.6), 7.1); H7 = 7.0; tiles(i, 'lit render', UP, H7, 1.7, dim(DARK_, 1.15), -1)
Tb, Tf = Line((8.1, A), (-8.1, A), (0, -1)), Line((-8.1, C4), (8.1, C4), (0, 1)); prof = [(0, LOW), (2.4, LOW), (2.4, H7), (13.8, H7), (13.8, LOW), (16.2, LOW)]
inner(Tb, [Op(8.1 - 4.3, 3.8, Y, Y + 2.72, 'flat')], Y, prof, DARK_); GATE = Op(8.1, 2 * BR - 0.03, Y, H7 - 0.35, 0.55)
inner(Tf, [GATE], Y, prof, DARK_); edge(i, 'lit brick', Tf, GATE.pts(), 0, -0.4, RED, foot=False)
for e in (-1, 1):
    l = Line((e * 8.1, C4), (e * 8.1, A), (-e, 0)); inner(l, [], Y, LOW, DARK_); wall(l.a, l.b, l.n, 8.9); q = Line((e * 5.7, C4), (e * 5.7, A), (-e, 0)); inner(q, [], LOW, H7, DARK_); q.block(i, 'lit wood', 0, q.L, -0.12, 0.12, LOW - 0.02, LOW + 0.3, INKY, '')
    post(e * (BR + 8.1) / 2, C4 - 0.2, (8.1 - BR) / 2, 0.2, 8.9)
    for s in (0.35, 0.75): sheet(i, 'lit brick', Tf, box(*sorted((8.1 + e * BR, 8.1 + e * (BR + s))), Y, Y + 2.6 - s), RED, 0.012 + 0.02 * s, size=1.0)      # (the brick laid bare round the corridor's mouth)
    for y in (1.9,): Tf.block(i, 'lit render', 8.1 + e * 4.2 - 0.06, 8.1 + e * 4.2 + 0.06, 0, 0.14, Y + y, Y + y + 0.3, INKY, 'i'); lamp(*Tf.p(8.1 + e * 4.2, 0.4), Y + 2.6, 2.6); lamp(*Tf.p(8.1 + e * 4.2, 0.45), Y + 1.6, 1.8)
for v in (-22.6, -25.4): rib(i, [(5.7 * math.cos(math.pi * q / 10) * -1, v, H7 - 0.55 + 0.45 * math.sin(math.pi * q / 10)) for q in range(11)], 0.3, 0.5, INKY)
for u, v in ((-4.9, -26.5), (-2.9, -26.0), (-6.9, -26.7), (-5.0, -23.2), (-7.0, -23.2), (6.6, -26.6), (4.7, -26.9)): tub(i, u, v, (0.25 if u < 0 else -0.25, 0.968), 1.8, 0.82, 0xf8f6f0); can(i, u, v, 4.9, 3.0, up=LOW if abs(u) > 5.7 else H7)
glazed(i, Line((-8.1, C4), (-8.1, A), (1, 0)), 1.6, 1.3, Y, 2.2, DARK_, glow=0xcdb48a); pot(i, -7.3, -20.4, 2.1); track(i, (3.6, -20.6), (0.4, -27.2), H7 - 0.5, 4, 3.4, up=H7); [sconce(i, Tb, q, Y + 2.0, 0.0, 2.2, 0.3, INKY) for q in (8.4, 11.0, 13.4)]; [sconce(i, Line((e * 8.1, C4), (e * 8.1, A), (-e, 0)), 5.2, Y + 1.9, 0.0, 2.2, 0.3, INKY) for e in (-1, 1)]

# ---------------------------------------------------------------- the mud corridor
LEDGE, CEIL = Y + 2.65, Y + 4.85; tiles(i, 'lit slabs', MUDWAY, Y, 1.5, FLOOR_, 1); tiles(i, 'lit boards', box(-1.05, LAST, 1.05, C4 - 0.3), Y + 0.012, 1.8, RUN, 1); under(over, 'the corridor', MUDWAY, CEIL); tiles(i, 'lit render', MUDWAY, CEIL, 1.7, 0x8a837b, -1); inner(Line((BR, C4), (-BR, C4), (0, -1)), [Op(BR, 2 * BR, Y, H7 - 0.35, 0.55)], Y, CEIL, 0x4f4a47)
[tiles(i, 'lit render', box(min(e * 1.05, e * 1.11), LAST, max(e * 1.05, e * 1.11), C4 - 0.3), Y + 0.016, 3.0, 0x2f2a29, 1) for e in (-1, 1)]
ROOMS = {1: (-31.4, -36.6), -1: (-34.0, -39.2)}                         # (the treatment rooms whose doors stand open)
for e in (-1, 1):
    l = Line((e * BR, LAST), (e * BR, C4), (-e, 0)); wall(l.a, l.b, l.n, 8.9); o = [Op(l.at(e * BR, v), 1.1, Y, Y + 2.15, 'flat') for v in ROOMS[e]]; inner(l, o, Y, LEDGE, RED, part='lit brick', size=1.1)
    patches(i, l, 26, Y, LEDGE, 0xcfae92, o)                               # (what is left of the plaster on it)
    l.block(i, 'lit wood', 0, l.L, -0.06, 0.16, LEDGE, LEDGE + 0.26, INKY, 'i'); wins = [Op(l.L * (j + 0.5) / 12 + d, 0.52, LEDGE + 0.5, CEIL - 0.45, 'flat') for j in range(12) for d in (-0.36, 0.36)]
    inner(l, wins, LEDGE + 0.2, CEIL, 0x4f4a47)
    for w in wins: edge(i, 'lit render', l, w.pts(), 0, -0.22, 0x5d5753); l.sheet(i, 'lamp', w.s - 0.26, w.s + 0.26, w.y0, w.y1, lambda u, v, y, w=w: mixed(DUSK[1], DUSK[2], (y - w.y0) / 1.3), -0.22, True)
    for j in range(12):
        s = l.L * (j + 0.5) / 12; l.block(i, 'lit render', s - 0.05, s + 0.05, 0.1, 0.2, LEDGE - 0.16, LEDGE, INKY, 't'); i.face('lamp', [l.P(s - 0.045, 0.105, LEDGE - 0.165), l.P(s + 0.045, 0.105, LEDGE - 0.165), l.P(s + 0.045, 0.195, LEDGE - 0.165), l.P(s - 0.045, 0.195, LEDGE - 0.165)], 0xffe3b0, (0, 0, -1), True)
        lamp(*l.p(s, 0.26), LEDGE - 0.3, 0.85); lamp(*l.p(s, 0.34), Y + 1.4, 0.35); lamp(*l.p(s, 0.5), LEDGE + 0.8, 0.3)
    for v in (-29.6, -33.0 + e * 1.2, -37.9 + e * 1.3, -41.8, -43.8):     # (low hollows, each with an edge of light)
        s = l.at(e * BR, v)
        if any(abs(s - x.s) < 1.3 for x in o): continue
        for x0, x1, y0, y1 in ((s - 0.52, s - 0.45, 0.25, 1.02), (s + 0.45, s + 0.52, 0.25, 1.02), (s - 0.52, s + 0.52, 1.02, 1.09)): l.sheet(i, 'lamp', x0, x1, Y + y0, Y + y1, 0xf6e08a, 0.03, True)
        l.sheet(i, 'lit render', s - 0.45, s + 0.45, Y + 0.25, Y + 1.02, 0x2a2625, 0.03); lamp(*l.p(s, 0.4), Y + 0.6, 0.3)
    for x, v in zip(o, ROOMS[e]):
        q = box(min(e * (BR + 0.2), e * 6.1), v - 1.65, max(e * (BR + 0.2), e * 6.1), v + 1.65); edge(i, 'lit render', l, x.pts(), 0, -0.2, 0xe9e2d4, foot=False); hall(q.union(box(min(e * BR, e * (BR + 0.3)), v - 0.55, max(e * BR, e * (BR + 0.3)), v + 0.55)), None, ceil=None, cy=Y + 2.5)
        tiles(i, 'lit slabs', q.union(box(min(e * BR, e * (BR + 0.3)), v - 0.55, max(e * BR, e * (BR + 0.3)), v + 0.55)), Y, 1.1, 0xb9b1a6, 1); tiles(i, 'lit render', q, Y + 2.55, 1.7, WHITE, -1)
        for w in sides([tuple(p) for p in orient(q).exterior.coords[:-1]]): w = Line(w.a, w.b, w.I[:2]); near_ = abs(abs(w.p(w.L / 2)[0]) - (BR + 0.2)) < 0.01; inner(w, [Op(w.at(e * BR, v), 1.1, Y, Y + 2.15, 'flat')] if near_ else [], Y, Y + 2.55, 0xe7dfd0)
        w = Line((e * 6.1, v - 1.65), (e * 6.1, v + 1.65), (-e, 0)); shutters(i, w, 0.8, 2.5, Y + 0.95, Y + 2.1, light=0.9); lamp(e * 4.2, v, Y + 2.3, 1.4); post(e * 4.2, v, 1.6, 1.5, 8.9)
        if v in (-36.6, -34.0): tub(i, e * 4.7, v - 0.8, (1, 0), solid=False); tub(i, e * 4.7, v + 0.8, (1, 0), solid=False)
        else: i.box('lit render', min(e * 3.6, e * 5.5), max(e * 3.6, e * 5.5), v - 0.36, v + 0.36, Y + 0.45, Y + 0.72, 0xf2ede2); i.box('lit wood', min(e * 3.8, e * 5.3), max(e * 3.8, e * 5.3), v - 0.3, v + 0.3, Y, Y + 0.45, 0x8f7355, 't')
for j in range(1, 7): v = C4 + (LAST - C4) * j / 6.5; rib(i, [(-BR * math.cos(math.pi * q / 10), v, CEIL - 0.6 + 0.5 * math.sin(math.pi * q / 10)) for q in range(11)], 0.28, 0.4, INKY); can(i, 0, v + 1.3, CEIL - 0.5, 0.7, up=CEIL)

# ---------------------------------------------------------------- the relaxation room at its end
E0, E1_ = LAST - 0.3, -52.15; tiles(i, 'lit slabs', REST, Y, 1.5, 0x857b72, 1); tiles(i, 'lit render', REST, LOW, 1.7, 0x8f7f6d, -1); DECK = box(-7.9, E1_, 7.9, E1_ + 1.95); WOODY = 0x7a5136
Rf, Rb = Line((7.9, E0), (-7.9, E0), (0, -1)), Line((-7.9, E1_), (7.9, E1_), (0, 1)); GO = Op(7.9, 3.2, Y, Y + 2.6, 'flat'); inner(Rf, [GO], Y, LOW, OLIVE)
arches(Line((-BR, LAST), (BR, LAST), (0, 1)), 0.3, [Op(BR, 3.2, Y, Y + 2.6, 'flat')], Y, CEIL, [(0, Y + 0.1), (2 * BR, Y + 0.1)], 0x4f4a47); [post(e * (1.6 + 7.9) / 2, LAST - 0.15, (7.9 - 1.6) / 2, 0.15, 8.9) for e in (-1, 1)]
inner(Rb, [], Y, LOW, OLIVE); wall(Rb.a, Rb.b, Rb.n, 8.9)
for e in (-1, 1): l = Line((e * 7.9, E1_), (e * 7.9, E0), (-e, 0)); inner(l, [], Y, LOW, OLIVE); wall(l.a, l.b, l.n, 8.9); shutters(i, l, 2.6, 5.6, Y + 0.95, Y + 2.35)
tiles(i, 'lit boards', DECK, Y + 0.3, 1.6, WOODY, 1); q = Line((-7.9, E1_ + 1.95), (7.9, E1_ + 1.95), (0, 1)); q.sheet(i, 'lit wood', 0, q.L, Y + 0.08, Y + 0.3, dim(WOODY, 0.8)); q.sheet(i, 'lamp', 0, q.L, Y, Y + 0.08, 0xffb877, 0.0, True); both(q.a, q.b, q.n, Y + 1.0); [lamp(u, E1_ + 2.4, Y + 0.3, 0.7) for u in (-6, -3, 0, 3, 6)]
Rb.block(i, 'lit boards', 0, Rb.L, 0, 0.1, Y + 0.3, Y + 0.85, WOODY, 'ib'); [shutters(i, Rb, a, a + 3.4, Y + 1.0, Y + 2.35) for a in (1.1, 6.2, 11.3)]
for u in (-6.3, -4.9, -2.0, 2.0, 4.9, 6.3): lounger(i, u, E1_ + 1.0, (0, -1), y=Y + 0.3)
for u in (-7.4, -3.5, 3.5, 7.4): k_ = H.floor; H.floor = Y + 0.3; pot(i, u, E1_ + 0.5, 1.95, 0.27, solid=False); H.floor = k_
i.lathe('lit render', 0, E1_ + 1.0, [(0.62, Y + 0.3), (0.72, Y + 0.62), (0.66, Y + 0.64), (0.0, Y + 0.6)], 0x4a3a30, 18, cap=False); i.lathe('lamp', 0, E1_ + 1.0, [(0.55, Y + 0.63), (0.0, Y + 0.635)], 0x6f5a45, 18, cap=False)
for e in (-1, 1): sheet(i, 'lit brick', Rf, box(*sorted((7.9 + e * 3.2, 7.9 + e * 5.0))[:1], Y, max(7.9 + e * 3.2, 7.9 + e * 5.0), LOW), RED, 0.012, size=1.0); lamp(*Rf.p(7.9 + e * 4.1, 0.5), Y + 0.5, 1.2); lamp(e * 4.5, -48.0, LOW - 0.3, 1.6)
Rf.block(i, 'lit render', 1.0, 2.6, 0, 0.3, Y, Y + 0.95, INKY, 'ib'); Rf.sheet(i, 'lamp', 1.15, 2.45, Y + 0.35, Y + 0.62, 0xff7a3a, 0.31, True); lamp(*Rf.p(1.8, 0.7), Y + 0.5, 0.7); post(*Rf.p(1.8, 0.15), 0.8, 0.15, Y + 1.2)
solid(9.0)
H.bright, H.open = 0.5, True      # (the low evening sun comes in at the windows)
finish(power=1.35)
