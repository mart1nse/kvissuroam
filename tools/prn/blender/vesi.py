"""The water park of Tervise Paradiis in Pärnu, its lobby and the round hall of pools one drives through. Run: <venv python> tools/prn/blender/vesi.py

Its outside stays as places.js paints it. No street photograph shows its doors and no plan was found: that the front is the orange one to the car park, beside the hotel, is
sure, the metre is a guess; the other door is on the garden's paths, in the south lobe. The shapes are the roofs' own (four lobes round a dome); where its slides come in is
where they stand outside. The pools, the lobby and the rest are made up in that. The pools are shallow and one drives through them, as in Aura."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

ORANGE, SKYB, WHITE_, FROST, SANDY, BLUE_ = 0xf0a45c, 0x9fd0dc, 0xf1f1ec, 0xaebcc4, 0xd8cdb8, 0x5f8fb8
RIM = [(3580.5, 3336.9), (3568.8, 3321.9), (3560.9, 3337.8), (3556.5, 3338.3), (3551.0, 3341.3), (3549.3, 3342.9), (3544.9, 3350.0), (3538.5, 3355.6), (3534.6, 3357.4), (3530.3, 3361.6), (3528.2, 3365.6), (3528.2, 3372.4), (3531.1, 3378.4), (3536.2, 3382.2),
       (3538.8, 3388.9), (3540.5, 3391.6), (3543.8, 3395.1), (3546.1, 3396.6), (3553.7, 3399.0), (3557.0, 3399.3), (3561.5, 3398.3), (3562.6, 3400.7), (3564.3, 3402.6), (3567.3, 3404.25), (3571.2, 3405.0), (3574.9, 3404.3), (3577.2, 3403.0), (3580.5, 3399.5), (3581.3, 3397.3), (3618.2, 3392.9), (3613.4, 3350.8)]
O, Q0 = (3608.0, 3348.65), (3580.5, 3336.9); Y, LOB, RING, DOME = 5.62, 10.4, 12.7, 17.6
W_ = lambda x, z: uv(x, z)
begin('vesi', O, Q0, [(0, 0), (1, 0), (1, -1)], Y, LOB, 9.4, 13.0, city='prn'); PTS = [W_(*p) for p in RIM]
begin('vesi', O, Q0, PTS, Y, LOB, 9.4, 13.0, city='prn')               # (u: along the orange front towards the pools, v: out to the car park)
kept(); thick(0.45); i = kit('in'); over = roof_over(164, 3570, 3372, 90); IN = H.poly.buffer(-0.45, join_style=2)
F = front(*W_(3597, 3343.9), H.F); G = front(*W_(3569.25, 3404.6), H.F)
main = gate('front door', F, F.at(0, 0), 4.0, 3.2, 'flat', far=1.6, wood=0x9aa4aa, trim=WHITE_, wall=ORANGE, inwall=WHITE_, band=0.16, leaf=False, stone=0xb5b2ab, deep=0.2)
lawn = gate('garden door', G, G.L / 2, 3.3, 3.2, 'flat', far=1.4, wood=0x9aa4aa, trim=WHITE_, wall=FROST, inwall=WHITE_, band=0.12, leaf=False, stone=0xb5b2ab, deep=0.2)

# ---------------------------------------------------------------- the ground: a lobby along the front, the deck of the round hall
A0, B0 = W_(3577.0, 3351.2), W_(3598.7, 3362.9); BK = [B0, W_(3587.9, 3381.5), W_(3582.4, 3390.2), W_(3580.6, 3397.6)]; LOW = [W_(3561.0, 3338.1), W_(3568.4, 3340.4), A0]
E0, E1 = W_(3580.2, 3337.4), W_(3614.5, 3363.6)
LOBBY = Polygon([A0, B0, E1, W_(3613.0, 3351.2), W_(3580.5, 3337.2)]).intersection(IN); PLAY = Polygon([W_(*p) for p in RIM[2:29]] + BK[::-1] + LOW[::-1]).buffer(0).intersection(IN)
C = W_(3556.3, 3379.0); R = 19.3; ROUND = Point(*C).buffer(R, 9).intersection(PLAY.buffer(-0.3)); at = lambda a, r: (C[0] + r * math.cos(math.radians(a)), C[1] + r * math.sin(math.radians(a)))
DECK = lambda a, b: (0xe4dcc8, 0xdcd3bd, 0xe9e2d0, 0xd8d3c4)[(a * 7 + b * 3) % 4] if (a + 2 * b) % 9 else 0xf0b98a
hall(LOBBY, 'lit slabs', 0xcac4ba, None, 1.5, cy=LOB); tiles(i, 'lit render', LOBBY, LOB, 1.8, WHITE_, -1)
hall(PLAY, 'lit pavers', DECK, None, 1.5, cy=RING); tiles(i, 'lit boards', PLAY.difference(ROUND), RING, 1.7, 0xd9b48a, -1); under(over, 'the lobby', LOBBY, LOB, 1.0); under(over, 'the ring', PLAY.difference(ROUND), RING, 1.0)
cone = lambda u, v: 15.6 + (DOME - 15.6) * (1 - min(1.0, math.dist((u, v), C) / R)); under(over, 'the dome', ROUND, cone, 1.0)
c = list(ROUND.exterior.coords)                                        # (the drum of glass under the dome, its white cone in panels)
for n, (a, b) in enumerate(zip(c, c[1:])):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = math.dist(m, C); q = Line(a, b, ((C[0] - m[0]) / l, (C[1] - m[1]) / l)); y1 = min(cone(*a), cone(*b))
    q.sheet(i, 'lit render', 0, q.L, RING, 13.2, WHITE_); q.sheet(i, 'lamp', 0, q.L, 13.2, 14.3, lambda u, v, y: DUSK[0] if y < 13.3 else DUSK[1], lit=True); q.sheet(i, 'lamp', 0, q.L, 14.3, y1, lambda u, v, y: DUSK[1] if y < 14.4 else DUSK[2], lit=True)
    q.block(i, 'lit render', -0.06, 0.06, 0.0, 0.12, 13.2, y1, WHITE_, 'itb'); H.lamps.append((*q.p(q.L / 2, 1.2), 14.2, 2.2))
    for j in range(5):
        P = [(C[0] + (p[0] - C[0]) * t, C[1] + (p[1] - C[1]) * t) for p, t in ((a, 1 - j / 5), (b, 1 - j / 5), (b, max(0.0, 0.8 - j / 5)), (a, max(0.0, 0.8 - j / 5)))]; P = P[:3] if j == 4 else P
        i.face('lit render', [(*p, cone(*p)) for p in P], mixed(0xbfe0e6, WHITE_, 0.25 * j) if n % 2 else WHITE_, (0, 0, -1))
for n in range(12):                                                    # (what carries it: round columns, a beam over them, lamps)
    p = at(n * 30 + 8, R - 0.5)
    if PLAY.buffer(-1.6).contains(Point(p)): column(i, *p, 0.34, WHITE_, y0=Y, y1=RING + 0.4); i.lathe('lit pavers', *p, [(0.36, Y), (0.36, Y + 1.2)], BLUE_ if n % 2 else ORANGE, 14, cap=False)
for r, y, n in ((5.2, 14.6, 1), (11.5, 13.8, 1)): ring(i, *C, y, r, up=cone(*C), n=40); [H.lamps.append((*at(a, r), y - 0.5, 5.0)) for a in range(0, 360, 45 if r > 8 else 90)]

# ---------------------------------------------------------------- the outer wall from inside: glass from knee to ceiling round the pools
for l in H.F:
    p, q = H.span.get(id(l), (0.4, l.L - 0.4)); m = Point(l.p(l.L / 2, -0.7))
    if PLAY.buffer(0.35).contains(m) and l.L < 12:
        ops = [lawn, Op(lawn.s, 3.0, 9.3, RING - 0.3, 'flat')] if l is G else [Op((p + q) / 2, q - p - 0.34, Y + 0.45, RING - 0.3, 'flat')] if q - p > 1.0 else []
        for o in ops:
            if o is not lawn: window(l, o, FROST, frame=0xe4e8ea, across=2 if o.w > 1.7 else 1, rows=1.7, out=False, inwall=WHITE_, din=0.16, power=0.4)
        lining(l, ops, Y, RING, WHITE_)
f0, f1 = sorted((F.at(*E0), F.at(*W_(3613.2, 3351.0)))); fo = [Op(s, 3.0, Y + 0.7, Y + 3.2, 'flat') for s in np.arange(f0 + 2.4, f1 - 1.5, 3.7) if abs(s - main.s) > 3.8]
for o in fo: window(F, o, WHITE_, frame=0xe4e8ea, across=2, rows=1.3, out=False, inwall=WHITE_, din=0.16, power=0.5)
lining(F, [main, *fo], Y, LOB, WHITE_, dado=(0.7, ORANGE))
for a, b, y, col in ((A0, W_(3580.5, 3337.2), LOB, WHITE_), (B0, E1, LOB, WHITE_), (E1, W_(3613.0, 3351.2), LOB, WHITE_)):
    m = LOBBY.centroid; q = Line(a, b, (1, 0)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (-1, 0)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (0, 1)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (0, -1)); inner(q, [], Y, y, col, dado=(1.2, SKYB)); wall(a, b, q.n, 10.0)
def inward(a, b, m): n = (b[1] - a[1], a[0] - b[0]); return Line(a, b, n if n[0] * (m[0] - a[0]) + n[1] * (m[1] - a[1]) > 0 else (-n[0], -n[1]))
for a, b in [*zip(BK, BK[1:]), *zip(LOW, LOW[1:])]:                     # (the hall's closed side: tiles in waves of blue)
    q = inward(a, b, C); wave = lambda s, y: BLUE_ if y < 7.6 + 0.7 * math.sin(s * 0.9) else SKYB if y < 9.2 + 0.8 * math.sin(s * 0.7 + 1) else 0xf6d9b4 if y < 11.0 else WHITE_
    for s0 in np.arange(0, q.L, 0.8):
        for y0 in np.arange(Y, RING, 0.6): q.sheet(i, 'lit pavers', s0, min(q.L, s0 + 0.8), y0, min(RING, y0 + 0.6), wave(s0 + q.a[0], y0 + 0.3))
    wall(a, b, q.n, 12.0)
AB = inward(A0, B0, (LOBBY.centroid.x, LOBBY.centroid.y)); ways_ = [Op(AB.L * t, 4.4, Y, Y + 3.4, 'flat') for t in (0.27, 0.73)]
arches(AB, 0.4, ways_, Y, LOB, RING, WHITE_, trim=ORANGE, band=0.18, bcol=SKYB); [hall([AB.p(o.s - 2.3, 0.05), AB.p(o.s + 2.3, 0.05), AB.p(o.s + 2.3, -0.45), AB.p(o.s - 2.3, -0.45)], 'lit pavers', 0xcac4ba, None, 1.5, first=True) for o in ways_]
letters(i, AB, AB.L / 2, Y + 3.75, 'VEEKESKUS', 0.78, ORANGE, 0.05, 'lit paint', 0.07)

# ---------------------------------------------------------------- the lobby: a long desk, doors of the changing rooms, wrist bands and towels, sofas
m = Line(AB.p(AB.L / 2 - 3.0, 2.2), AB.p(AB.L / 2 + 3.0, 2.2), AB.n); counter(i, m, 0, 6.0, ORANGE, WHITE_, solid=True); m.block(i, 'lamp', 0.1, 5.9, 0.36, 0.39, Y + 0.1, Y + 0.16, 0xffe2b0, 'i')
back = inward(B0, E1, (LOBBY.centroid.x, LOBBY.centroid.y))
for n, s in enumerate(np.arange(1.2, back.L - 0.6, 1.25)): back.block(i, 'lit render', s - 0.46, s + 0.46, 0.0, 0.05, Y, Y + 2.15, (ORANGE, BLUE_, 0xf3d9a8, SKYB)[n % 4], 'ib'); back.block(i, 'lit render', s + 0.3, s + 0.36, 0.05, 0.1, Y + 0.95, Y + 1.15, STEEL, 'i')
for t, col in ((0.16, BLUE_), (0.84, ORANGE)): u, v = lerp(E0, A0, t) if False else F.p(f0 + (f1 - f0) * (0.12 if t < 0.5 else 0.42), -3.2); sofa(i, u, v, F.d, 3.4, col)
for s in (0.06, 0.62, 0.95): plant(i, *F.p(f0 + (f1 - f0) * s, -1.5), 2.0)
for t in (0.2, 0.5, 0.8): a, b = F.p(f0 + (f1 - f0) * t - 3.5, -5.5), F.p(f0 + (f1 - f0) * t + 3.5, -5.5); strip(i, a, b, LOB - 0.02, 0.16, 1.4); a, b = F.p(f0 + (f1 - f0) * t - 3.5, -10.5), F.p(f0 + (f1 - f0) * t + 3.5, -10.5); (strip(i, a, b, LOB - 0.02, 0.16, 1.4) if LOBBY.contains(Point(a)) and LOBBY.contains(Point(b)) else None)
for n in range(7):                                                     # (glass fish on wires over it)
    u, v = F.p(f0 + (f1 - f0) * (0.12 + 0.13 * n), -7.2 + 1.2 * math.sin(n * 2.1)); y = Y + 3.7 + 0.35 * math.sin(n * 1.7); q = Line((u - 0.6 * F.d[0], v - 0.6 * F.d[1]), (u + 0.6 * F.d[0], v + 0.6 * F.d[1]), F.n)
    if LOBBY.buffer(-1).contains(Point(u, v)): cutout(i, q, [(0.0, y - Y + 0.0), (0.25, y - Y + 0.18), (0.7, y - Y + 0.24), (1.05, y - Y + 0.02), (0.7, y - Y - 0.2), (0.25, y - Y - 0.12), (0.0, y - Y - 0.24)], (ORANGE, SKYB, BLUE_)[n % 3], t=0.05); i.bar('lit render', (u, v, y + 0.2), (u, v, LOB), 0.012, 0.012, STEEL, 'az')

# ---------------------------------------------------------------- the pools: a great one under the dome round an island, lanes in the east lobe, the children's in the west, the slides' in the north
blob = lambda o, f, n: [(o[0] + f(2 * math.pi * k_ / n) * math.cos(2 * math.pi * k_ / n), o[1] + f(2 * math.pi * k_ / n) * math.sin(2 * math.pi * k_ / n)) for k_ in range(n)]
BIG = blob(C, lambda a: 11.2 + 0.8 * math.cos(3 * a), 15); basin(BIG, 0.45, 1.8, 0x72c4d2, 0xf0b98a)
ISL = Point(*C).buffer(2.6, 6); i.lathe('lit rubble' if False else 'lit render', *C, [(3.0, Y - 0.45), (2.7, Y - 0.1), (2.3, Y + 0.5), (1.5, Y + 0.95), (0.0, Y + 1.15)], 0xc9b79c, 14, cap=False); post(*C, 2.3, 2.3, Y + 3.0)
def palm(u, v, y, h, solid_=True):
    p = [(u + 0.5 * math.sin(t * 1.3) * t, v + 0.2 * t * t, y + h * t) for t in np.linspace(0, 1, 6)]; i.tube('lit wood', p, 0.13, 0xb08a62, 7); q = p[-1]
    for n in range(11):
        a = n * 2.4; d = (math.cos(a), math.sin(a)); L = 1.5 + 0.35 * (n % 3); K = [(0.0, 0.0, 0.05), (0.45 * L, 0.42, 0.24), (0.85 * L, 0.2, 0.2), (1.12 * L, -0.45, 0.03)]
        for (r0, z0, w0), (r1, z1, w1) in zip(K, K[1:]):
            f = [(q[0] + d[0] * r0 - d[1] * w0, q[1] + d[1] * r0 + d[0] * w0, q[2] + z0), (q[0] + d[0] * r0 + d[1] * w0, q[1] + d[1] * r0 - d[0] * w0, q[2] + z0), (q[0] + d[0] * r1 + d[1] * w1, q[1] + d[1] * r1 - d[0] * w1, q[2] + z1), (q[0] + d[0] * r1 - d[1] * w1, q[1] + d[1] * r1 + d[0] * w1, q[2] + z1)]
            for s in (1, -1): i.face('lit render', f, dim(0x7fa86a, (0.85 + 0.3 * rnd.random()) * (1 if s > 0 else 0.7)), (0.01 * d[0], 0.01 * d[1], s))
    if solid_: post(u, v, 0.4, 0.4, y + h)
palm(C[0] - 0.6, C[1] + 0.3, Y + 0.9, 4.6, False); palm(C[0] + 0.8, C[1] - 0.4, Y + 0.8, 3.6, False); [leaves(i, C[0] + 1.5 * math.cos(a), C[1] + 1.5 * math.sin(a), Y + 0.7, 0.9, 9) for a in (0.4, 1.9, 3.3, 4.8)]
for a in (75, 195, 315):                                               # (water mushrooms: a stem, a cap, the veil that falls from it)
    p = at(a, 7.0); i.lathe('lit render', *p, [(0.14, Y - 0.45), (0.12, Y + 2.1)], WHITE_, 10, cap=False); i.lathe('lit paint', *p, [(1.25, Y + 2.0), (1.2, Y + 2.16), (0.75, Y + 2.5), (0.0, Y + 2.62)], ORANGE, 18, cap=False); i.lathe('lit paint', *p, [(0.0, Y + 2.02), (1.25, Y + 2.0)], 0xd98f4c, 18, cap=False); post(*p, 0.2, 0.2, Y + 2.6)
    for n in range(26): t = 2 * math.pi * n / 26; u, v = p[0] + 1.27 * math.cos(t), p[1] + 1.27 * math.sin(t); i.bar('lit render', (u, v, Y - 0.05), (u, v, Y + 2.0), 0.035, 0.035, 0xd9eef2, 'az')
dl = Line(W_(3590.0, 3358.6), W_(3576.0, 3383.0), (1, 0)); L0 = [dl.p(s, o) for s, o in ((3.2, 1.2), (3.2, -7.4), (24.6, -7.4), (24.6, 1.2))]; L0 = [p for p in L0]
LAN = Polygon(L0); LAN = LAN if PLAY.contains(LAN) else LAN.intersection(PLAY.buffer(-1.6)); LAN = LAN.simplify(0.4); basin(list(LAN.exterior.coords)[:-1], 0.45, 1.5, 0x8ed0dc, BLUE_)
for o in (-1.0, -3.1, -5.2):
    for n, s in enumerate(np.arange(5.4, 22.6, 1.5)):
        a, b = dl.p(s, o), dl.p(s + 1.4, o)
        if LAN.buffer(-1.3).contains(Point(a)) and LAN.buffer(-1.3).contains(Point(b)): i.bar('lit render', (*a, Y - 0.05), (*b, Y - 0.05), 0.09, 0.09, (0xe58a78, WHITE_, 0x7fb6d8)[n % 3])
KID = W_(3537.0, 3368.5); basin(blob(KID, lambda a: 4.6, 10), 0.3, 1.4, 0xb8e2de, 0xf3d9a8, size=1.1); LAND = W_(3557.6, 3349.6); basin(blob(LAND, lambda a: 4.4, 10), 0.45, 1.5, 0x72c4d2, ORANGE)
for n, (a, r) in enumerate(((20, 3.0), (140, 3.0), (255, 3.0))):       # (arches of water and a small slide in the children's pool)
    u, v = KID[0] + r * math.cos(math.radians(a)), KID[1] + r * math.sin(math.radians(a)); t = math.radians(a + 90); P = [(u + math.cos(t) * 1.2 * math.cos(w), v + math.sin(t) * 1.2 * math.cos(w), Y - 0.3 + 2.1 * math.sin(w)) for w in np.linspace(0, math.pi, 9)]; i.tube('lit paint', P, 0.09, (ORANGE, BLUE_, 0xf3d07a)[n], 7); [post(*q[:2], 0.12, 0.12, Y + 1.0) for q in (P[0], P[-1])]
i.box('lit paint', KID[0] - 0.5, KID[0] + 0.5, KID[1] - 0.5, KID[1] + 0.5, Y - 0.3, Y + 1.3, BLUE_, 'b'); i.face('lit paint', [(KID[0] + 0.5, KID[1] - 0.45, Y + 1.3), (KID[0] + 0.5, KID[1] + 0.45, Y + 1.3), (KID[0] + 2.4, KID[1] + 0.45, Y - 0.05), (KID[0] + 2.4, KID[1] - 0.45, Y - 0.05)], ORANGE, (0.5, 0, 0.8)); i.lathe('lit paint', *KID, [(1.0, Y + 2.7), (0.0, Y + 3.5)], ORANGE, 12, cap=False); i.bar('lit render', (*KID, Y + 1.3), (*KID, Y + 2.8), 0.08, 0.08, WHITE_, 'az'); post(*KID, 0.9, 0.7, Y + 2)

# ---------------------------------------------------------------- the slides: two tubes that come in through the glass where they stand outside, wind down to their pool; the stair tower
def tube_(path, r, col, n=12):
    i.tube('lit paint', path, r, col, n)
wx, wz = W_(3549.8, 3344.4); tw = W_(3553.2, 3356.5)
def helix(c0, r, y0, y1, turns, a0, k0=26): N = int(turns * k0); return [(c0[0] + r * math.cos(a0 + 2 * math.pi * turns * t / N), c0[1] + r * math.sin(a0 + 2 * math.pi * turns * t / N), y0 + (y1 - y0) * t / N) for t in range(N + 1)]
h1 = helix(LAND, 3.1, 11.2, 7.0, 1.3, math.atan2(wz - LAND[1], wx - LAND[0]) + 0.5); tube_([(wx, wz, 11.4), *h1], 0.62, ORANGE); e = h1[-1]; d = (h1[-1][0] - h1[-2][0], h1[-1][1] - h1[-2][1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); tube_([e, (e[0] + d[0] * 1.0, e[1] + d[1] * 1.0, 6.5), (e[0] + d[0] * 1.9, e[1] + d[1] * 1.9, 6.15)], 0.62, 0xf3bd6a)
for n in (6, 14, 22, 30):
    if n < len(h1): p = h1[n]; i.lathe('lit render', p[0], p[1], [(0.09, Y - 0.4), (0.09, p[2] - 0.6)], WHITE_, 8, cap=False); post(p[0], p[1], 0.12, 0.12, p[2])
for y in (8.4, 11.0):                                                  # (the tower: two floors on four posts, a stair between them)
    i.box('lit boards', tw[0] - 1.4, tw[0] + 1.4, tw[1] - 1.4, tw[1] + 1.4, y - 0.16, y, 0xd9b48a, ''); [i.bar('lit render', (tw[0] + a * 1.4, tw[1] + b * 1.4, y + 1.0), (tw[0] + c_ * 1.4, tw[1] + d_ * 1.4, y + 1.0), 0.06, 0.06, WHITE_) for a, b, c_, d_ in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): i.box('lit render', tw[0] + a * 1.4 - 0.08, tw[0] + a * 1.4 + 0.08, tw[1] + b * 1.4 - 0.08, tw[1] + b * 1.4 + 0.08, Y, 12.0, WHITE_, 'b')
for n in range(14): i.box('lit boards', tw[0] - 0.9, tw[0] + 0.9, tw[1] + 1.4 + 0.24 * (14 - n) - 0.24, tw[1] + 1.4 + 0.24 * (14 - n), Y + 0.2 * n + 0.1, Y + 0.2 * n + 0.2, 0xd9b48a, 'b')
post(tw[0], tw[1] + 1.7, 1.6, 3.2, 12.0)
tube_([(tw[0], tw[1] - 1.2, 11.7), (tw[0] * 0.6 + LAND[0] * 0.4, tw[1] * 0.6 + LAND[1] * 0.4, 9.6), (LAND[0] + 0.4, LAND[1] + 0.4, 7.4)], 0.55, BLUE_)

# ---------------------------------------------------------------- loungers and palms by the glass, a hut that sells juice, saunas of dark timber
lay = PLAY.buffer(-1.9); edge_ = lay.exterior; busy = unary_union([Polygon(BIG).buffer(3.6), LAN.buffer(3.4), Point(*KID).buffer(8.2), Point(*LAND).buffer(8.0), Point(*lawn_) .buffer(4.5) if (lawn_ := G.p(G.L / 2, -1.5)) else Polygon(), Point(*tw).buffer(6), *[Point(*AB.p(o.s, -1)).buffer(5) for o in ways_]]); spots_ = 0
for s in np.arange(0, edge_.length, 1.55):
    p, q = edge_.interpolate(s), edge_.interpolate(s + 0.3)
    if busy.contains(p): continue
    spots_ += 1; d = ((q.x - p.x) / 0.3, (q.y - p.y) / 0.3); n = (-d[1], d[0]); n = n if lay.contains(Point(p.x + n[0], p.y + n[1])) else (-n[0], -n[1])
    if spots_ % 6 == 0: palm(p.x, p.y, Y + 0.45, 3.4); i.lathe('lit render', p.x, p.y, [(0.42, Y), (0.55, Y + 0.6), (0.0, Y + 0.56)], WHITE_, 10, cap=False); continue
    if spots_ % 6 == 3: continue
    c_ = (ORANGE, SKYB, 0xf3d9a8)[spots_ % 3]; a, b, e = (p.x - n[0] * 0.8, p.y - n[1] * 0.8), (p.x - n[0] * 0.1, p.y - n[1] * 0.1), (p.x + n[0] * 1.1, p.y + n[1] * 1.1); w = (d[0] * 0.3, d[1] * 0.3)
    i.face('lit render', [(a[0] - w[0], a[1] - w[1], Y + 0.85), (a[0] + w[0], a[1] + w[1], Y + 0.85), (b[0] + w[0], b[1] + w[1], Y + 0.4), (b[0] - w[0], b[1] - w[1], Y + 0.4)], c_, (n[0] * 0.5, n[1] * 0.5, 0.8)); i.face('lit render', [(b[0] - w[0], b[1] - w[1], Y + 0.4), (b[0] + w[0], b[1] + w[1], Y + 0.4), (e[0] + w[0], e[1] + w[1], Y + 0.36), (e[0] - w[0], e[1] - w[1], Y + 0.36)], c_, (0, 0, 1))
    i.bar('lit render', (b[0], b[1], Y + 0.2), (e[0], e[1], Y + 0.2), 0.5, 0.26, WHITE_)
for t in (0.45,):                                                      # (two saunas against the closed side, light in their windows)
    q = inward(BK[1], BK[2], C); q.block(i, 'lit boards', 0.6, q.L - 0.6, 0.0, 2.2, Y, Y + 2.7, 0x9a6f4c, 'ib'); q.block(i, 'lit render', 0.4, q.L - 0.4, 0.0, 2.45, Y + 2.7, Y + 2.86, WHITE_, 'i'); post(*q.p(q.L / 2, 1.1), q.L / 2 - 0.6, 1.1, Y + 2.8, q.d)
    for s in (2.6, q.L - 2.6): q.block(i, 'lamp', s - 0.5, s + 0.5, 2.2, 2.23, Y + 0.9, Y + 2.0, 0xffcf8a, 'i'); q.block(i, 'lit wood', s + 0.8, s + 1.55, 2.2, 2.26, Y, Y + 2.05, 0x6f4e36, 'i'); H.lamps.append((*q.p(s, 3.0), Y + 1.5, 1.6))
for r in np.arange(6, 60, 7.5):                                        # (round lamps in the ring's timber ceiling)
    for a in np.arange(0, 360, 24):
        p = at(a, 14 + r * 0.5)
        if PLAY.difference(ROUND).buffer(-1.4).contains(Point(p)) and int(a / 24 + r / 7.5) % 2: i.lathe('lamp', *p, [(0.0, RING - 0.05), (0.3, RING - 0.04)], 0xfff0d2, 12, cap=False); H.lamps.append((*p, RING - 0.6, 5.0))
solid(11.0)
finish(power=1.2)
