"""The Mud Baths in Pärnu, their rooms one drives into. Run: <venv python> tools/prn/blender/mudin.py

Their outside stays tools/prn/blender/mud.py's. The way in is the real one: up the steps, between the two middle columns of the portico and through the door in
the middle of its back wall. For a car a ramp lies on the steps, the two middle columns stand 0.6 m further apart to each side and the door is 3 m wide (1.4 in
life). Inside: the walls and heights follow the survey's roofs (the block under the drum and the long wing behind it); no plan was found, so what stands in
them is made up after what the house was built for in 1927: a round hall under the dome, and behind it the baths, a pool down the middle and tubs of mud in
stalls along both sides."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

PINK, CREAM, WHITE, BLUE, ROSE, MUD, TILE_ = 0xe6c4ae, 0xf1e7d6, 0xf6f1e8, 0xa9cbd2, 0xe9cbbb, 0x4b3d36, 0xd9ece8
G, Y, BEAM = 1.9, 2.72, 8.1                                             # (the unit's own zero; the floor; the portico's beam)
HW, FR, BACK, MID, END = 8.73, 0.12, -4.1, -20.0, -52.6                 # half its width, the columns' front, the portico's back wall, where the long wing begins and ends
OUT = [(-HW, FR), (HW, FR), (HW, MID), (8.55, MID), (8.55, END), (-8.55, END), (-8.55, MID), (-HW, MID)]
begin('mudin', (2737.5, 3086.9), (2729.0, 3081.7), OUT, Y, 8.9, 5.6, 6.6, city='prn')      # (u: to the left as one comes in, v: out to the street)
kept(); thick(0.45)
side = lambda u, v: front(u, v, H.F)
F, E1, E2, B, W2, W1 = (side(*q) for q in ((0, FR), (HW, -12), (8.55, -40), (0, END), (-8.55, -40), (-HW, -12)))
over = roof_over(-862, 2737, 3087, 90); i, k = kit('in'), kit('shell')

# ---------------------------------------------------------------- the way in: a ramp over the steps, the door in the portico's back wall
D = door('portico', F.p(F.at(0, FR)), 3.0, 3.8, BEAM, line=F); D['op'] = Op(D['s'], 3.0, Y, BEAM - 0.3, 'flat'); ramp(F, D['s'] - 1.62, D['s'] + 1.62, 3.8, Y, D['g'] - 0.04)
P = Line((-8.28, BACK), (8.28, BACK), (0, 1)); op = Op(P.at(0, 0), 3.0, Y, Y + 4.3, 'round')
way_in(P, op, 0.5, box(P.at(0, 0) - 1.74, Y - 0.02, P.at(0, 0) + 1.74, G + 6.19), PINK, CREAM, WHITE, wood=0x6a7f74)
# ---------------------------------------------------------------- rooms
PORT, HALL, BATH = box(-8.7, BACK, 8.7, FR), box(-8.28, -19.6, 8.28, BACK - 0.5), box(-8.1, -52.15, 8.1, -20.1)
C, R, SPRING = (0.0, -10.05), 3.6, 12.2; ringed = Point(*C).buffer(R, 12)
hall(PORT.union(box(-1.5, BACK - 0.55, 1.5, BACK + 0.05)), None, ceil=None, cy=BEAM)
hall(HALL, 'lit slabs', 0xe6ddcc, None, 1.2, cy=8.9); tiles(i, 'lit render', HALL.difference(ringed), 8.9, 1.7, WHITE, -1)
under(over, 'the round hall', HALL, 8.9); dome = lambda u, v: SPRING + 3.0 * math.sqrt(max(0.0, 1 - ((u - C[0]) ** 2 + (v - C[1]) ** 2) / R ** 2)); under(over, 'the dome', ringed, dome, 0.6)
NAVE, LOW, bow = 5.92, 5.45, lambda u: 7.2 + 1.5 * math.sqrt(max(0.0, 1 - (u / 5.92) ** 2)); bath_y = lambda u, v: bow(u) if abs(u) < NAVE else LOW; hall(BATH, None, ceil=None, cy=5.4); under(over, 'the baths', BATH, bath_y, 0.8)
CURVE = [-NAVE + NAVE * q / 6 for q in range(13)]; PROF = [(-8.1, LOW), (-NAVE, LOW)] + [(u, bow(u)) for u in CURVE] + [(NAVE, LOW), (8.1, LOW)]       # (a low aisle to each side, a vault over the middle)
hall(box(-2.2, -20.15, 2.2, -19.55), 'lit slabs', 0xe6ddcc, None, 1.2, cy=6.4)
# the dome: a ring of eight columns, a lantern of windows over the cornice, ribs up to a glazed eye
n = 32; ang = [2 * math.pi * q / n for q in range(n + 1)]; at = lambda a, r, y: (C[0] + r * math.cos(a), C[1] + r * math.sin(a), y)
for a, b in zip(ang, ang[1:]):
    m = (a + b) / 2; inn = (-math.cos(m), -math.sin(m), 0); lit = 3 <= (round(m / (math.pi / 16) - 0.5) % 4) + 2 <= 4
    i.face('lit render', [at(a, R, 8.9), at(b, R, 8.9), at(b, R, 9.9), at(a, R, 9.9)], ROSE, inn)
    i.face('lamp' if lit else 'lit render', [at(a, R, 9.9), at(b, R, 9.9), at(b, R, 11.7), at(a, R, 11.7)], 0xe9c0a8 if lit else WHITE, inn)
    i.face('lit render', [at(a, R, 11.7), at(b, R, 11.7), at(b, R, SPRING), at(a, R, SPRING)], WHITE, inn)
    for y, w in ((8.86, 0.28), (9.84, 0.12), (11.66, 0.12), (12.16, 0.16)): i.bar('lit wood', at(a, R - 0.02, y), at(b, R - 0.02, y), w, 0.12, CREAM, 'az')
    for r0, r1 in ((1.0, 0.86), (0.86, 0.66), (0.66, 0.42), (0.42, 0.18)):
        q = [at(a, R * r0, 0), at(b, R * r0, 0), at(b, R * r1, 0), at(a, R * r1, 0)]; q = [(x, z, dome(x, z)) for x, z, _ in q]
        i.face('lit render', q, mixed(BLUE, 0xf3d9c4, (1 - r0) * 1.3), (-math.cos(m) * 0.6, -math.sin(m) * 0.6, -0.8))
i.face('lamp', [at(a, R * 0.18, dome(0, C[1] + R * 0.18)) for a in ang[:-1]][::-1], 0xffe6c4, (0, 0, -1))
for q in range(8):
    a = math.pi / 8 + q * math.pi / 4; path = [(x, z, dome(x, z) - 0.03) for x, z, _ in (at(a, R * r, 0) for r in (1.0, 0.86, 0.66, 0.42, 0.18))]; [i.bar('lit wood', p, q, 0.12, 0.1, CREAM, 'az') for p, q in zip(path, path[1:])]
    u, v = C[0] + 4.55 * math.cos(a), C[1] + 4.55 * math.sin(a); column(i, u, v, 0.24, WHITE, y0=Y, y1=8.6); post(u, v, 0.28, 0.28, 8.9)
    i.box('lit wood', u - 0.36, u + 0.36, v - 0.36, v + 0.36, 8.55, 8.9, CREAM, 't'); i.box('lit wood', u - 0.34, u + 0.34, v - 0.34, v + 0.34, Y, Y + 0.22, CREAM)
tiles(i, 'lit slabs', ringed.buffer(1.7, 12).difference(ringed.buffer(1.3, 12)), Y + 0.012, 1.2, 0x9db7b4, 1); tiles(i, 'lit slabs', Point(*C).buffer(1.6, 8), Y + 0.012, 0.8, 0xd8a894, 1)
chandelier(i, *C, 7.4, 1.5, 12, 15.0, BRASS, power=5.0)
# its walls: high windows in two rows as the street sees them, doors to the wings
OPS = {id(l): [] for l in H.F}
def win(l, s, w, y0, y1, kind='flat', **o): q = Op(s, w, y0, y1, kind); OPS[id(l)].append(q); window(l, q, WHITE, frame=0x7f8f86, across=2, rows=0.62, out=False, inwall=WHITE, din=0.24, **o)
for l in (E1, W1):
    win(l, l.at(l.p(0)[0], -6.9), 1.12, G + 1.28, G + 3.47); win(l, l.at(l.p(0)[0], -6.9), 1.12, G + 4.55, G + 5.8)
SP = lambda l: (l.at(l.p(0)[0], BACK - 0.5), l.at(l.p(0)[0], -19.6)); DADO = (1.3, 0xc4d9d5, 'lit pavers')
for l in (E1, W1): a, b = sorted(SP(l)); lining(l, OPS[id(l)], Y, 8.9, WHITE, dado=DADO, s0=a, s1=b)
INNER = Line(P.p(0, -0.5), P.p(P.L, -0.5), (0, -1)); inner(INNER, [Op(INNER.at(0, 0), 3.0, Y, Y + 4.3, 'round')], Y, 8.9, WHITE, DADO)
for u in (-6.75, -4.05, -1.95, 1.95, 4.05, 6.75): post(u, -0.45, 0.42, 0.42, BEAM)
for s in (-1, 1): post(s * (1.5 + 8.28) / 2, BACK - 0.25, (8.28 - 1.5) / 2, 0.25, 8.9)
# the wall between the round hall and the baths: one wide arch
arches(Line((-8.28, -19.6), (8.28, -19.6), (0, 1)), 0.5, [Op(8.28, 4.4, Y, Y + 3.5, 1.3)], Y, 8.9, [(u + 8.28, y) for u, y in PROF], WHITE, trim=CREAM, band=0.3)
for s, v in ((-1, -15.6), (1, -15.6)):
    l = E1 if E1.p(0)[0] * s > 0 else W1; w = Line(l.p(0, -0.45), l.p(l.L, -0.45), (-l.n[0], -l.n[1])); q = w.at(s * 8.28, v); panel(i, w, q, Y, 1.7, 2.9, 0x7f9a92, CREAM, 0.0, 'flat'); [w.block(i, 'lit wood', q + t - 0.02, q + t + 0.02, 0.05, 0.08, Y + 0.1, Y + 2.8, 0x5f7a72, 'i') for t in (-0.42, 0.0, 0.42)]; w.block(i, 'lit wood', q - 1.05, q + 1.05, 0.0, 0.16, Y + 2.95, Y + 3.15, CREAM, 'i')
    q = w.at(s * 8.28, -11.4); panel(i, w, q, Y + 1.9, 2.0, 2.4, 0xd9c3a8, BRASS, 0.0, 'flat', lambda a, b, s=s: mixed(0x88a9a4 if s > 0 else 0xd9a08c, 0xf3e6cf, max(0.0, 1 - 2.2 * math.hypot(a - 0.5, (b - 0.55) * 1.3))))
# what stands in it: a counter by the door, seats between the columns and the wall, palms
counter(i, Line((-8.2, -7.2), (-8.2, -13.4), (1, 0)), 0.4, 5.4, 0x6f8c86, 0xf0e7da, 0.7, 1.35, 1.1, 'lit boards', solid=True)
sofa(i, 7.6, -11.4, (-1, 0), 2.4, 0x86a39c); post(7.6, -11.4, 0.5, 1.2, Y + 0.8)
for u, v in ((-7.5, -5.4), (7.5, -5.4), (7.5, -18.8), (-7.5, -18.8), (7.5, -13.6), (7.5, -9.2)): plant(i, u, v, 1.9)

# ---------------------------------------------------------------- the baths
vault(box(-NAVE, -52.15, NAVE, -20.1), bath_y, 1.5, WHITE)
for e in (-1, 1):
    tiles(i, 'lit render', box(min(e * NAVE, e * 8.1), -52.15, max(e * NAVE, e * 8.1), -20.1), LOW, 1.7, WHITE, -1); q = Line((e * NAVE, -52.15), (e * NAVE, -20.1), (-e, 0)); inner(q, [], LOW, bow(NAVE), CREAM); q.block(i, 'lit wood', 0, q.L, -0.02, 0.16, LOW - 0.02, LOW + 0.2, WHITE, 'i')
for v in range(8):
    z = -22.1 - 4.0 * v; rib(i, [(u, z, bow(u) - 0.05) for u in CURVE], 0.24, 0.14, CREAM)
for v in range(7):
    z = -24.1 - 4.0 * v
    for u in (-3.0, 3.0): H.lamps.append((u, z, 7.2, 3.0)); i.lathe('lamp', u, z, [(0.0, 7.2), (0.2, 7.26), (0.28, 7.48), (0.16, 7.72)], 0xffeed2, 10, cap=False); i.bar('lit render', (u, z, 7.72), (u, z, bath_y(u, z)), 0.03, 0.03, BRASS, 'az')
def tub(k, u, v, x, z, fill):
    ring = lambda s, y: [(u + x * s * math.cos(a), v + z * s * math.sin(a), y) for a in (2 * math.pi * q / 14 for q in range(14))]
    A, T, I, W = ring(0.72, Y + 0.12), ring(1.0, Y + 0.62), ring(0.9, Y + 0.62), ring(0.86, Y + 0.5)
    for q in range(14):
        p = (q + 1) % 14; m = 2 * math.pi * (q + 0.5) / 14; out = (math.cos(m), math.sin(m), -0.2)
        k.face('lit render', [A[q], A[p], T[p], T[q]], WHITE, out); k.face('lit render', [T[q], T[p], I[p], I[q]], WHITE, (0, 0, 1)); k.face('lit render', [I[q], I[p], W[p], W[q]], 0xe4ded2, (-out[0], -out[1], 0))
    k.face('lit render', W, fill, (0, 0, 1)); [k.box('lit wood', u + a * x * 0.5 - 0.05, u + a * x * 0.5 + 0.05, v + b * z * 0.5 - 0.05, v + b * z * 0.5 + 0.05, Y, Y + 0.14, BRASS) for a in (-1, 1) for b in (-1, 1)]
POOL = [(-2.2, -47.0), (2.2, -47.0), (2.2, -25.4), (-2.2, -25.4)]; basin(POOL, 0.45, 1.5, 0x9ad3da, 0x7fb3b4)
tiles(i, 'lit pavers', BATH.difference(Polygon(POOL).buffer(0.4, join_style=2)), Y, 1.1, 0xe9e3d6, 1)
for s, l in ((-1, W2 if W2.p(0)[0] < 0 else E2), (1, E2 if E2.p(0)[0] > 0 else W2)):
    for j in range(8):
        v = -22.1 - 4.0 * j; lo, hi = sorted((s * 5.95, s * 8.1)); i.box('lit pavers', lo, hi, v - 0.08, v + 0.08, Y, Y + 1.75, BLUE); i.box('lit wood', lo, hi, v - 0.12, v + 0.12, Y + 1.75, Y + 1.83, CREAM, ''); i.lathe('lit wood', s * 5.95, v, [(0.09, Y), (0.09, Y + 2.0), (0.14, Y + 2.05), (0.0, Y + 2.2)], CREAM, 8, cap=False)
        if j < 7: win(l, l.at(s * 8.55, v - 2.0), 1.3, Y + 1.05, Y + 2.35)
    for j in range(7):
        v = -24.1 - 4.0 * j; u = s * 7.15; tub(i, u, v, 0.45, 0.95, MUD if (j + (s > 0)) % 3 else 0x8fc3c9); i.bar('lit render', (u + s * 0.75, v - 1.3, Y + 0.4), (u + s * 0.75, v - 1.3, Y + 1.5), 0.04, 0.04, BRASS, 'az'); i.bar('lit render', (u + s * 0.75, v - 1.3, Y + 1.5), (u + s * 0.35, v - 1.15, Y + 1.5), 0.04, 0.04, BRASS, 'az')
    post(s * 7.05, -36.1, 1.15, 14.2, Y + 1.7)
    lining(l, OPS[id(l)], Y, 5.45, WHITE, dado=(1.75, TILE_, 'lit pavers'), s0=min(l.at(s * 8.55, -20.1), l.at(s * 8.55, -52.15)), s1=max(l.at(s * 8.55, -20.1), l.at(s * 8.55, -52.15)))
a = B.at(0, END); lining(B, [], Y, [(a + u, y) for u, y in PROF], WHITE, dado=(1.75, TILE_, 'lit pavers')); bl = Line(B.p(0, -0.45), B.p(B.L, -0.45), (0, 1))
sun = lambda x, y: mixed(0xe7a58d, 0xf4dcb6, min(1.0, 1.5 * math.hypot(x - 0.5, y - 0.35))) if y > 0.36 else mixed(0x6fa9b4, 0xb7dadb, 0.5 + 0.5 * math.sin(y * 60)); panel(i, bl, bl.at(0, 0), Y + 2.1, 5.2, 2.9, 0xe7a58d, BRASS, 0.0, 'flat', sun)
sofa(i, 0, -51.2, (0, 1), 3.2, 0x86a39c); post(0, -51.2, 1.6, 0.5, Y + 0.8)
for u in (-4.4, 4.4): plant(i, u, -51.2, 1.8)
solid(9.0)
finish(power=1.35)
