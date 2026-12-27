"""The water park of Tervise Paradiis in Pärnu, its lobby and the round hall of pools one drives through. Run: <venv python> tools/prn/blender/vesi.py

Its outside stays as places.js paints it. No street photograph shows its doors and no plan was found: that the front is the orange one to the car park, beside the hotel, is
sure, the metre is a guess; the other door is on the garden's paths, in the south lobe. The shapes are the roofs' own (four lobes round a dome); where its slides come in is
where they stand outside. What is in it goes by the house's own photographs: pale grey tiles, white columns, timber beams that spread from one column like an umbrella over the
blue spiral pool, a wall of dark slate with water falling down it, the grey steps of the mountain river, black tubes and a yellow slide, the children's pool with its rainbow,
palms, columns clad as rock, a red bar with yellow parasols, a sauna of slats lit green. Where each stands in the hall is a guess, and so is the lobby. The pools are shallow
and one drives through them, as in Aura."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from furnish import *                                                  # noqa: E402,F403

ORANGE, WHITE_, FROST, BLUE_, STONEY, SLATY, TIMB, AQUA, SUNNY = 0xf0a45c, 0xf1f1ec, 0xaebcc4, 0x3f6fae, 0xc9c8c1, 0x34373c, 0xcf9a5e, 0x49b9ca, 0xf0c02c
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
DECK = lambda a, b: dim(0xcfcdc7, 0.97 + 0.02 * ((a * 7 + b * 3) % 4))
hall(LOBBY, 'lit polished', 0xcac4ba, None, 1.5, cy=LOB); tiles(i, 'lit render', LOBBY, LOB, 1.8, WHITE_, -1)
hall(PLAY, 'lit glazed', DECK, None, 1.5, cy=RING); tiles(i, 'lit render', PLAY.difference(ROUND), RING, 1.7, lambda a, b: dim(0xa9a69e, 0.96 + 0.04 * ((a + b) % 2)), -1); under(over, 'the lobby', LOBBY, LOB, 1.0); under(over, 'the ring', PLAY.difference(ROUND), RING, 1.0)
cone = lambda u, v: 15.6 + (DOME - 15.6) * (1 - min(1.0, math.dist((u, v), C) / R)); under(over, 'the dome', ROUND, cone, 1.0)
c = list(ROUND.exterior.coords)                                        # (the drum of glass under the dome, its white cone in panels)
for n, (a, b) in enumerate(zip(c, c[1:])):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = math.dist(m, C); q = Line(a, b, ((C[0] - m[0]) / l, (C[1] - m[1]) / l)); y1 = min(cone(*a), cone(*b))
    q.block(i, 'lit boards', 0, q.L, -0.02, 0.24, RING - 0.12, 13.0, TIMB, 'i'); q.sheet(i, 'lit render', 0, q.L, 13.0, 13.2, WHITE_); q.sheet(i, 'lamp', 0, q.L, 13.2, 14.3, lambda u, v, y: DUSK[0] if y < 13.3 else DUSK[1], lit=True); q.sheet(i, 'lamp', 0, q.L, 14.3, y1, lambda u, v, y: DUSK[1] if y < 14.4 else DUSK[2], lit=True)
    q.block(i, 'lit render', -0.06, 0.06, 0.0, 0.12, 13.2, y1, WHITE_, 'itb'); H.lamps.append((*q.p(q.L / 2, 1.2), 14.2, 2.2))
    for j in range(5):
        P = [(C[0] + (p[0] - C[0]) * t, C[1] + (p[1] - C[1]) * t) for p, t in ((a, 1 - j / 5), (b, 1 - j / 5), (b, max(0.0, 0.8 - j / 5)), (a, max(0.0, 0.8 - j / 5)))]; P = P[:3] if j == 4 else P
        i.face('lit render', [(*p, cone(*p)) for p in P], dim(0xa9a69e, 0.94 + 0.05 * ((n + j) % 3)), (0, 0, -1))
for n in range(0, 360, 12):                                            # (the timber that spreads from the middle column under the dome, and goes on over the ring to the glass)
    a, b = at(n, 0.5), at(n, R - 0.1); i.bar('lit wood', (*a, cone(*a) - 0.5), (*b, cone(*b) - 0.22), 0.16, 0.34, dim(TIMB, 0.93 + 0.12 * rnd.random()), 'b')
    g = LineString([at(n, R + 0.05), at(n, 60)]).intersection(PLAY.difference(ROUND))
    for g_ in getattr(g, 'geoms', [g]):
        if g_.length > 1.2 and n % 24 == 0: a, b = g_.coords[0], g_.coords[-1]; i.bar('lit wood', (*a, RING - 0.16), (*b, RING - 0.16), 0.16, 0.32, dim(TIMB, 0.93 + 0.12 * rnd.random()), 'ab')
i.lathe('lit render', *C, [(0.42, Y - 0.45), (0.42, 15.9), (0.8, 16.7)], WHITE_, 16, cap=False); post(*C, 0.45, 0.45, 15.0)
ROCKY = (2, 5)
def pillar(n, u, v, y1=RING + 0.4):
    """A round column: white over a painted foot, or clad as rock with green hanging over its rim."""
    i.lathe('lit render', u, v, [(0.4, Y), (0.4, y1)], WHITE_, 16, cap=False); post(u, v, 0.4, 0.4, y1)
    if n % 12 in ROCKY:
        R_ = [[(u + q * (0.92 + 0.16 * rnd.random()) * math.cos(t), v + q * (0.92 + 0.16 * rnd.random()) * math.sin(t), Y + h) for t in np.linspace(0, 2 * math.pi, 10)[:-1]] for h, q in ((0, 1.12), (1.1, 1.0), (2.2, 1.06), (3.2, 0.98), (4.0, 1.08))]
        for A, B in zip(R_, R_[1:]):
            for j in range(9): t = 2 * math.pi * (j + 0.5) / 9; i.face('lit render', [A[j], A[(j + 1) % 9], B[(j + 1) % 9], B[j]], dim(0x77787c, 0.8 + 0.35 * rnd.random()), (math.cos(t), math.sin(t), 0))
        i.face('lit render', R_[-1], 0x5b5c58, (0, 0, 1)); post(u, v, 1.0, 1.0, Y + 4.0); [leaves(i, u + 0.95 * math.cos(t), v + 0.95 * math.sin(t), Y + 3.5, 1.0, 9) for t in np.arange(0, 6.2, 0.9)]
    else:
        for h0, h1, c0 in ((0.0, 0.7, 0x5aa9c9), (0.7, 1.5, 0x9fd3dd), (1.5, 2.1, 0xd9ecec)): i.lathe('lit render', u, v, [(0.412, Y + h0), (0.412, Y + h1)], c0, 16, cap=False)
        for t, h, c0 in ((0.4, 1.5, 0xc9343c), (2.1, 1.1, 0x86b84a), (3.6, 1.7, 0xc9343c), (5.1, 1.25, 0x86b84a)): i.lathe('lit render', u + 0.36 * math.cos(t), v + 0.36 * math.sin(t), [(0.0, Y + h - 0.17), (0.12, Y + h), (0.07, Y + h + 0.12), (0.0, Y + h + 0.15)], c0, 7, cap=False)
for n in range(12):                                                    # (what carries it: round columns, a beam over them, lamps)
    p = at(n * 30 + 8, R - 0.5)
    if PLAY.buffer(-1.6).contains(Point(p)): pillar(n, *p)
for a in range(0, 360, 20): p = at(a, R - 0.7); (can(i, *p, 12.3, 5.5, WHITE_, r=0.16, h=0.3, up=RING), H.lamps.append((*at(a, 9.0), 13.6, 3.0)))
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
lining(F, [main, *fo], Y, LOB, WHITE_, dado=(0.7, STONEY))
for a, b, y, col in ((A0, W_(3580.5, 3337.2), LOB, WHITE_), (B0, E1, LOB, WHITE_), (E1, W_(3613.0, 3351.2), LOB, WHITE_)):
    m = LOBBY.centroid; q = Line(a, b, (1, 0)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (-1, 0)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (0, 1)); q = q if q.off(m.x, m.y) > 0 else Line(a, b, (0, -1)); inner(q, [], Y, y, col, dado=(1.2, STONEY)); wall(a, b, q.n, 10.0)
def inward(a, b, m): n = (b[1] - a[1], a[0] - b[0]); return Line(a, b, n if n[0] * (m[0] - a[0]) + n[1] * (m[1] - a[1]) > 0 else (-n[0], -n[1]))
for a, b in [*zip(BK, BK[1:]), *zip(LOW, LOW[1:])]:                     # (the hall's closed side: pale stone)
    q = inward(a, b, C)
    for s0 in np.arange(0, q.L, 1.2):
        for y0 in np.arange(Y, 11.0, 0.9): q.sheet(i, 'lit slabs', s0, min(q.L, s0 + 1.2), y0, min(11.0, y0 + 0.9), dim(0xd6d4cd, 0.97 + 0.05 * rnd.random()))
    q.sheet(i, 'lit render', 0, q.L, 11.0, RING, WHITE_)
    wall(a, b, q.n, 12.0)
AB = inward(A0, B0, (LOBBY.centroid.x, LOBBY.centroid.y)); ways_ = [Op(AB.L * t, 4.4, Y, Y + 3.4, 'flat') for t in (0.27, 0.73)]
arches(AB, 0.4, ways_, Y, LOB, RING, WHITE_, trim=STONEY, band=0.18, bcol=WHITE_); [hall(Polygon([AB.p(o.s - 2.3, 0.05), AB.p(o.s + 2.3, 0.05), AB.p(o.s + 2.3, -0.45), AB.p(o.s - 2.3, -0.45)]).difference(PLAY.union(LOBBY)), 'lit pavers', 0xcac4ba, None, 1.5, first=True) for o in ways_]
BAR = inward(B0, A0, C); BAR.sheet(i, 'lamp', 2.0, BAR.L - 2.0, 10.3, 12.2, lambda u, v, y: 0xf0cdb4, 0.44, True); [BAR.block(i, 'lit render', s - 0.05, s + 0.05, 0.42, 0.5, 10.2, 12.3, FROST, 'i') for s in np.arange(2.0, BAR.L - 1.9, 1.85)]; BAR.block(i, 'lit render', 1.8, BAR.L - 1.8, 0.4, 0.56, 9.7, 10.25, STONEY, 'itb')      # (the restaurant's windows over the hall)
letters(i, AB, AB.L / 2, Y + 3.75, 'VEEKESKUS', 0.78, BLUE_, 0.05, 'lit paint', 0.07)

# ---------------------------------------------------------------- the lobby: a long desk, doors of the changing rooms, wrist bands and towels, sofas
m = Line(AB.p(AB.L / 2 - 3.0, 2.2), AB.p(AB.L / 2 + 3.0, 2.2), AB.n); counter(i, m, 0, 6.0, TIMB, WHITE_, solid=True); m.block(i, 'lamp', 0.1, 5.9, 0.36, 0.39, Y + 0.1, Y + 0.16, 0xffe2b0, 'i')
back = inward(B0, E1, (LOBBY.centroid.x, LOBBY.centroid.y))
for n, s in enumerate(np.arange(1.2, back.L - 0.6, 1.25)): back.block(i, 'lit render', s - 0.46, s + 0.46, 0.0, 0.05, Y, Y + 2.15, (0xe6e4dd, 0x9fc4d6)[n // 3 % 2], 'ib'); back.block(i, 'lit render', s + 0.3, s + 0.36, 0.05, 0.1, Y + 0.95, Y + 1.15, STEEL, 'i')
for t, col in ((0.16, BLUE_), (0.84, 0x8e9aa0)): u, v = F.p(f0 + (f1 - f0) * (0.12 if t < 0.5 else 0.42), -3.2); sofa(i, u, v, F.d, 3.4, col)
for s in (0.06, 0.62, 0.95): plant(i, *F.p(f0 + (f1 - f0) * s, -1.5), 2.0)
for t in (0.2, 0.5, 0.8): a, b = F.p(f0 + (f1 - f0) * t - 3.5, -5.5), F.p(f0 + (f1 - f0) * t + 3.5, -5.5); strip(i, a, b, LOB - 0.02, 0.16, 1.4); a, b = F.p(f0 + (f1 - f0) * t - 3.5, -10.5), F.p(f0 + (f1 - f0) * t + 3.5, -10.5); (strip(i, a, b, LOB - 0.02, 0.16, 1.4) if LOBBY.contains(Point(a)) and LOBBY.contains(Point(b)) else None)

# ---------------------------------------------------------------- the pools: a great one under the dome round an island, lanes in the east lobe, the children's in the west, the slides' in the north
blob = lambda o, f, n: [(o[0] + f(2 * math.pi * k_ / n) * math.cos(2 * math.pi * k_ / n), o[1] + f(2 * math.pi * k_ / n) * math.sin(2 * math.pi * k_ / n)) for k_ in range(n)]
BIG = blob(C, lambda a: 11.2 + 0.8 * math.cos(3 * a), 15); basin(BIG, 0.45, 1.8, AQUA, 0xe3e2dd)
def ribbon(P, w, y0, y1, col, top):
    """A low wall that follows a line."""
    for j, (a, b) in enumerate(zip(P, P[1:])):
        q = Line(a, b, (b[1] - a[1], a[0] - b[0])); q.block(i, 'lit pavers', -0.02, q.L + 0.02, -w / 2, w / 2, y0, y1 - 0.06, col, 'tb'); q.block(i, 'lit render', -0.02, q.L + 0.02, -w / 2 - 0.04, w / 2 + 0.04, y1 - 0.06, y1, top, 'b')
spiral = [at(math.degrees(t), 4.3 - 2.5 * t / 11.0) for t in np.arange(0, 11.01, 0.42)]; ribbon(spiral, 0.42, Y - 0.45, Y + 0.62, BLUE_, 0x7fb4dc); post(*C, 3.9, 3.9, Y + 1.6)       # (the blue spiral round the column, its own water a little higher)
tiles(i, 'pool', Point(*C).buffer(4.0, 8).difference(Point(*C).buffer(0.42, 6)), Y + 0.42, 1.5, 0x7fd0da, 1)
def palm(u, v, y, h, solid_=True):
    p = [(u + 0.5 * math.sin(t * 1.3) * t, v + 0.2 * t * t, y + h * t) for t in np.linspace(0, 1, 6)]; i.tube('lit wood', p, 0.13, 0xb08a62, 7); q = p[-1]
    for n in range(15):
        a = n * 2.4; d = (math.cos(a), math.sin(a)); L = 1.75 + 0.4 * (n % 3); K = [(0.0, 0.0, 0.05), (0.45 * L, 0.42, 0.24), (0.85 * L, 0.2, 0.2), (1.12 * L, -0.45, 0.03)]
        for (r0, z0, w0), (r1, z1, w1) in zip(K, K[1:]):
            f = [(q[0] + d[0] * r0 - d[1] * w0, q[1] + d[1] * r0 + d[0] * w0, q[2] + z0), (q[0] + d[0] * r0 + d[1] * w0, q[1] + d[1] * r0 - d[0] * w0, q[2] + z0), (q[0] + d[0] * r1 + d[1] * w1, q[1] + d[1] * r1 - d[0] * w1, q[2] + z1), (q[0] + d[0] * r1 - d[1] * w1, q[1] + d[1] * r1 + d[0] * w1, q[2] + z1)]
            for s in (1, -1): i.face('lit render', f, dim(0x7da34e, (0.85 + 0.3 * rnd.random()) * (1 if s > 0 else 0.7)), (0.01 * d[0], 0.01 * d[1], s))
    if solid_: post(u, v, 0.4, 0.4, y + h)
dl = Line(W_(3590.0, 3358.6), W_(3576.0, 3383.0), (1, 0)); L0 = [dl.p(s, o) for s, o in ((3.2, 1.2), (3.2, -8.6), (24.6, -8.6), (24.6, 1.2))]
LAN = Polygon(L0).intersection(PLAY.buffer(-0.9)).simplify(0.4); basin(list(LAN.exterior.coords)[:-1], 0.45, 1.2, AQUA, 0xe3e2dd)
sl = inward(BK[0], BK[1], C); post(*sl.p(10.6, 0.7), 8.4, 0.8, Y + 4.3, sl.d)         # (the wall of dark slate, water falling down it in two sheets)
for s0 in np.arange(2.2, 18.9, 1.2):
    for y0 in np.arange(Y - 0.45, Y + 4.0, 0.6): sl.sheet(i, 'lit slabs', s0, s0 + 1.2, y0, y0 + 0.6, dim(SLATY, 0.9 + 0.25 * rnd.random()), 1.35)
sl.block(i, 'lit slabs', 2.2, 19.0, 0.0, 1.35, Y + 4.35, Y + 4.42, 0x4a4d52, 'b'); [sl.block(i, 'lit slabs', s0, s0 + 0.02, 0.0, 1.35, Y, Y + 4.35, SLATY, 'iotb') for s0 in (2.18, 19.0)]
for a, b in ((3.4, 9.6), (11.4, 17.6)):
    sl.block(i, 'lit render', a - 0.1, b + 0.1, 1.2, 1.62, Y + 4.3, Y + 4.5, 0x8e979c, '')
    for s0 in np.arange(a, b, 0.17): sl.sheet(i, 'lit render', s0, s0 + 0.17, Y - 0.05, Y + 4.32, mixed(0xa9c2cc, 0xf2f8f8, 0.5 + 0.35 * math.sin(s0 * 9) + 0.3 * (rnd.random() - 0.5)), 1.52 + 0.05 * math.sin(s0 * 23))
    [H.lamps.append((*sl.p(s0, 3.2), Y + 3.6, 2.6)) for s0 in np.arange(a + 0.8, b, 2.2)]
    for s0 in np.arange(a, b, 0.8): sl.block(i, 'lit render', s0, s0 + 0.7, 1.4, 2.1 + 0.5 * rnd.random(), Y - 0.08, Y + 0.02, 0xdceef2, 'b')
KID = W_(3537.0, 3368.5); basin(blob(KID, lambda a: 4.6, 12), 0.3, 1.4, 0xa9dcd6, 0xf1f0ea, size=1.1); LAND = W_(3557.6, 3349.6); basin(blob(LAND, lambda a: 4.4, 12), 0.45, 1.5, AQUA, 0xe3e2dd); JAC = (22.4, -27.2); basin(blob(JAC, lambda a: 3.3, 14), 0.45, 1.0, 0x2f8fb4, 0xf1f0ea, size=1.1)
q = Line((KID[0] - 1.7, KID[1]), (KID[0] + 1.7, KID[1]), (0, 1)); f = Y - 0.1                # (the children's slide: a rainbow on each side, yellow steps up and a red chute down between them)
for o in (-0.62, 0.62):
    for (r0, r1), col in zip(((0.62, 0.84), (0.84, 1.06), (1.06, 1.28), (1.28, 1.5), (1.5, 1.74)), (0x8a6cb8, 0x3f8fd0, 0x64b05a, SUNNY, 0xd8403a)):
        for t0, t1 in zip(np.linspace(0, math.pi, 13), np.linspace(0, math.pi, 13)[1:]):
            P = [q.P(1.7 + r_ * math.cos(t), o + 0.05 * (1 if o > 0 else -1), f + r_ * math.sin(t)) for r_, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]; i.face('lit paint', P, col, (0, 1 if o > 0 else -1, 0)); i.face('lit paint', P, dim(col, 0.9), (0, -1 if o > 0 else 1, 0))
for n in range(5): i.box('lit paint', q.P(0.15 + 0.27 * n, 0, 0)[0], q.P(1.75, 0, 0)[0], KID[1] - 0.58, KID[1] + 0.58, f + 0.3 * n, f + 0.3 * (n + 1), 0xf2b632, 'b')
P = [(2.0, 1.5), (2.6, 1.05), (3.1, 0.45), (3.7, 0.12)]; [i.face('lit paint', [q.P(a, -0.58, f + b), q.P(a, 0.58, f + b), q.P(c_, 0.58, f + d_), q.P(c_, -0.58, f + d_)], 0xd8403a, (0.6, 0, 0.8)) for (a, b), (c_, d_) in zip([(1.75, 1.5), *P], P)]; post(*KID, 1.9, 0.75, Y + 2)
for u, v, y in ((KID[0] - 2.2, KID[1] + 2.4, 0.5), (KID[0] + 1.8, KID[1] - 2.6, 0.4)): i.lathe('lit render', u, v, [(0.5, Y - 0.12), (0.18, Y - 0.02), (0.1, Y + y), (0.0, Y + y + 0.1)], 0xe6f3f5, 9, cap=False)

# ---------------------------------------------------------------- the slides: two tubes that come in through the glass where they stand outside, wind down to their pool; the stair tower
def tube_(path, r, col, n=12):
    """A closed slide: the pipe, a collar where its pieces are bolted together."""
    i.tube('lit paint', path, r, col, n); [i.tube('lit paint', [lerp(a, b, 0.44), lerp(a, b, 0.56)], r + 0.05, dim(col, 1.25), n) for a, b in zip(path[1::2], path[2::2])]
def flume(path, r, col, n=8):
    """An open slide: half a pipe."""
    R_ = []
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]; d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; w = (-d[1] / l, d[0] / l); R_.append([(p[0] + w[0] * r * math.cos(t), p[1] + w[1] * r * math.cos(t), p[2] - r * math.sin(t) * (1.0 if 0.1 < t < 3.0 else 0) + (0.12 if not 0.1 < t < 3.0 else 0)) for t in np.linspace(0, math.pi, n + 1)])
    for (A, B), p in zip(zip(R_, R_[1:]), path):
        for j in range(n): F_ = [A[j], A[j + 1], B[j + 1], B[j]]; m = [sum(x[c_] for x in F_) / 4 for c_ in range(3)]; o = (p[0] - m[0], p[1] - m[1], p[2] + 0.2 - m[2]); i.face('lit paint', F_, col, o); i.face('lit paint', F_, dim(col, 0.88), (-o[0], -o[1], -o[2]))
wx, wz = W_(3549.8, 3344.4); tw = W_(3553.2, 3356.5)
def helix(c0, r, y0, y1, turns, a0, k0=26): N = int(turns * k0); return [(c0[0] + r * math.cos(a0 + 2 * math.pi * turns * t / N), c0[1] + r * math.sin(a0 + 2 * math.pi * turns * t / N), y0 + (y1 - y0) * t / N) for t in range(N + 1)]
h1 = helix(LAND, 3.1, 11.2, 7.0, 1.3, math.atan2(wz - LAND[1], wx - LAND[0]) + 0.5); tube_([(wx, wz, 11.4), *h1[:14]], 0.62, 0x2b2d31); flume(h1[13:], 0.85, SUNNY); e = h1[-1]; d = (h1[-1][0] - h1[-2][0], h1[-1][1] - h1[-2][1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); flume([e, (e[0] + d[0] * 1.0, e[1] + d[1] * 1.0, 6.7), (e[0] + d[0] * 1.9, e[1] + d[1] * 1.9, 6.45)], 0.85, SUNNY)
for n in (6, 14, 22, 30):
    if n < len(h1): p = h1[n]; i.lathe('lit render', p[0], p[1], [(0.09, Y - 0.4), (0.09, p[2] - 0.6)], WHITE_, 8, cap=False); post(p[0], p[1], 0.12, 0.12, p[2])
for y in (8.4, 11.0):                                                  # (the tower: two floors on four posts, a stair between them)
    i.box('lit boards', tw[0] - 1.4, tw[0] + 1.4, tw[1] - 1.4, tw[1] + 1.4, y - 0.16, y, STONEY, ''); [i.bar('lit render', (tw[0] + a * 1.4, tw[1] + b * 1.4, y + 1.0), (tw[0] + c_ * 1.4, tw[1] + d_ * 1.4, y + 1.0), 0.06, 0.06, WHITE_) for a, b, c_, d_ in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): i.box('lit render', tw[0] + a * 1.4 - 0.08, tw[0] + a * 1.4 + 0.08, tw[1] + b * 1.4 - 0.08, tw[1] + b * 1.4 + 0.08, Y, 12.0, WHITE_, 'b')
for n in range(14): i.box('lit boards', tw[0] - 0.9, tw[0] + 0.9, tw[1] + 1.4 + 0.24 * (14 - n) - 0.24, tw[1] + 1.4 + 0.24 * (14 - n), Y + 0.2 * n + 0.1, Y + 0.2 * n + 0.2, STONEY, 'b')
post(tw[0], tw[1] + 1.7, 1.6, 3.2, 12.0)
tube_([(tw[0], tw[1] - 1.2, 11.7), (tw[0] * 0.6 + LAND[0] * 0.4, tw[1] * 0.6 + LAND[1] * 0.4, 9.6), (LAND[0] + 0.4, LAND[1] + 0.4, 7.4)], 0.55, 0x2b2d31)
h2 = helix((37.5, -27.5), 4.2, 11.6, 9.2, 1.25, 0.3); tube_([(tw[0] - 1.4, tw[1], 11.9), *h2], 0.6, 0x2b2d31); e = h2[-1]; flume([(e[0], e[1], e[2]), *[(p[0], p[1], p[2]) for p in helix((37.5, -27.5), 4.2, 9.1, 6.5, 0.8, 0.3 + 2.5 * math.pi)]], 0.85, SUNNY)       # (the long one: a black tube that turns round over the hall, yellow where it opens)
for t in (0.3, 1.9, 3.5, 5.1): u, v = 37.5 + 4.2 * math.cos(t), -27.5 + 4.2 * math.sin(t); i.lathe('lit render', u, v, [(0.11, Y), (0.11, 8.9)], WHITE_, 8, cap=False); post(u, v, 0.14, 0.14, 9)

# ---------------------------------------------------------------- the mountain river: grey walls that step down from the north corner, green water between them
def terrace(P, y1, col=STONEY, y0=Y):
    g = orient(Polygon(P)); tiles(i, 'lit slabs', g, y1, 1.2, lambda a, b: dim(col, 0.97 + 0.03 * ((a + b) % 2)), 1); c = g.representative_point()
    for l in sides(list(g.exterior.coords)[:-1]):
        for a in np.arange(0, l.L, 1.2): [l.sheet(i, 'lit slabs', a, min(l.L, a + 1.2), y, min(y1, y + 0.9), dim(col, 0.93 + 0.06 * rnd.random()), 0.0) for y in np.arange(y0, y1, 0.9)]
    a0, b0, a1, b1 = g.bounds; [post((a + min(a1, a + 1.5)) / 2, b, min(0.75, (a1 - a) / 2), 0.75, y1) for a in np.arange(a0, a1, 1.5) for b in np.arange(b0 + 0.75, b1, 1.5) if g.buffer(0.2).contains(Point((a + min(a1, a + 1.5)) / 2, b))]
arc = lambda o, r0, r1, a0, a1, n=7: [(o[0] + r1 * math.cos(math.radians(a)), o[1] + r1 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)] + [(o[0] + r0 * math.cos(math.radians(a)), o[1] + r0 * math.sin(math.radians(a))) for a in np.linspace(a1, a0, n)]
RO = (34.2, -12.6)
for r0, r1, a0, a1, h in ((3.6, 4.1, 186, 300, 2.6), (3.6, 4.1, 300, 350, 1.7), (0.0, 1.5, 0, 340, 3.4), (1.5, 3.6, 150, 205, 2.5), (1.5, 3.6, 205, 262, 1.9), (1.5, 3.6, 262, 318, 1.2)): terrace(arc(RO, max(0.05, r0), r1, a0, a1), Y + h, STONEY if r1 > 3.7 or r1 < 2 else 0xb9bab2)
for a0, a1, h in ((152, 203, 2.5), (207, 260, 1.9), (264, 316, 1.2)): tiles(i, 'pool', Polygon(arc(RO, 1.6, 3.55, a0, a1)), Y + h + 0.12, 1.5, 0x8fd6c9, 1)
for a, h0, h1_ in ((205, 1.95, 2.62), (262, 1.25, 2.02), (318, 0.0, 1.32)):       # (the water that falls from one step to the next)
    q = Line((RO[0] + 1.6 * math.cos(math.radians(a)), RO[1] + 1.6 * math.sin(math.radians(a))), (RO[0] + 3.5 * math.cos(math.radians(a)), RO[1] + 3.5 * math.sin(math.radians(a))), (-math.sin(math.radians(a)), math.cos(math.radians(a))))
    [q.sheet(i, 'lit render', s0, s0 + 0.16, Y + h0, Y + h1_, mixed(0x9fc3d0, 0xe6f3f5, rnd.random()), 0.05) for s0 in np.arange(0, 1.8, 0.2)]
for n in range(9): a = 352 + 4.5 * n; terrace(arc(RO, 2.0, 4.1, a, a + 4.6, 2), Y + 0.3 * (n + 1), 0xd9d8d2)       # (stairs up beside it, a rail of steel)
RL = [(RO[0] + 4.05 * math.cos(math.radians(352 + 4.5 * n)), RO[1] + 4.05 * math.sin(math.radians(352 + 4.5 * n)), Y + 0.3 * n + 1.2) for n in range(10)]; i.tube('lit render', RL, 0.03, STEEL, 5); [i.bar('lit render', (p[0], p[1], p[2] - 1.1), p, 0.035, 0.035, STEEL, 'az') for p in RL[::2]]

# ---------------------------------------------------------------- the bar in its red drum, tables under yellow parasols
KI = (21.2, -59.6); i.lathe('lit paint', *KI, [(1.75, Y), (1.75, Y + 1.1)], 0xa3171e, 22, cap=False); i.lathe('lit render', *KI, [(1.95, Y + 1.1), (1.95, Y + 1.17), (0.0, Y + 1.17)], WHITE_, 22, cap=False); i.lathe('lit paint', *KI, [(1.2, Y + 1.17), (1.2, Y + 2.3)], 0xf3e6d0, 18, cap=False)
i.lathe('lit paint', *KI, [(0.0, Y + 2.28), (1.75, Y + 2.3), (1.75, Y + 2.95)], 0xa3171e, 22, cap=False); i.lathe('lit render', *KI, [(1.76, Y + 2.95), (1.76, Y + 3.1)], WHITE_, 22, cap=False); i.lathe('lit paint', *KI, [(1.75, Y + 3.1), (1.75, Y + 3.7), (0.0, Y + 3.7)], 0x274f94, 22, cap=False); post(*KI, 1.7, 1.7, Y + 3.7)
for t in np.arange(0, 6.2, 0.7): i.lathe('lamp', KI[0] + 1.5 * math.cos(t), KI[1] + 1.5 * math.sin(t), [(0.0, Y + 2.25), (0.08, Y + 2.27)], 0xfff0d2, 8, cap=False)
H.lamps.append((KI[0] + 1.6, KI[1] + 1.2, Y + 2.0, 1.6)); H.lamps.append((KI[0] - 1.6, KI[1] + 1.0, Y + 2.0, 1.6))
for u, v in ((20.0, -54.4), (24.6, -62.4)):
    i.bar('lit render', (u, v, Y), (u, v, Y + 2.9), 0.06, 0.06, WHITE_, 'az'); i.lathe('lit render', u, v, [(1.75, Y + 2.2), (1.7, Y + 2.42), (0.0, Y + 2.95)], SUNNY, 8, cap=False); i.lathe('lit render', u, v, [(0.0, Y + 2.9), (1.7, Y + 2.4)], dim(SUNNY, 0.8), 8, cap=False); cafe(i, u, v, 0xd4601c, 4)

# ---------------------------------------------------------------- loungers and palms by the glass, a sauna of slats
lay = PLAY.buffer(-1.9); edge_ = lay.exterior; busy = unary_union([Polygon(BIG).buffer(3.6), LAN.buffer(3.4), Point(*KID).buffer(8.2), Point(*LAND).buffer(8.0), Point(*lawn_) .buffer(4.5) if (lawn_ := G.p(G.L / 2, -1.5)) else Polygon(), Point(*tw).buffer(6), *[Point(*AB.p(o.s, -1)).buffer(5) for o in ways_], Point(*JAC).buffer(4.6), Point(*RO).buffer(6.4), Point(37.5, -27.5).buffer(5.6), Point(*KI).buffer(3.6), Point(20.0, -54.4).buffer(2.6), Point(24.6, -62.4).buffer(2.6), Polygon([sl.p(1.5, 0), sl.p(19.6, 0), sl.p(19.6, 3), sl.p(1.5, 3)])]); spots_ = 0
for s in np.arange(0, edge_.length, 1.55):
    p, q = edge_.interpolate(s), edge_.interpolate(s + 0.3)
    if busy.contains(p): continue
    spots_ += 1; d = ((q.x - p.x) / 0.3, (q.y - p.y) / 0.3); n = (-d[1], d[0]); n = n if lay.contains(Point(p.x + n[0], p.y + n[1])) else (-n[0], -n[1])
    if spots_ % 6 == 0: palm(p.x, p.y, Y + 0.45, 3.4); i.lathe('lit render', p.x, p.y, [(0.36, Y), (0.56, Y + 0.4), (0.44, Y + 0.72), (0.0, Y + 0.66)], INKY, 10, cap=False); continue
    if spots_ % 6 == 3: continue
    c_ = (WHITE_, 0xd4601c, WHITE_)[spots_ % 3]; a, b, e = (p.x - n[0] * 0.8, p.y - n[1] * 0.8), (p.x - n[0] * 0.1, p.y - n[1] * 0.1), (p.x + n[0] * 1.1, p.y + n[1] * 1.1); w = (d[0] * 0.3, d[1] * 0.3)
    i.face('lit render', [(a[0] - w[0], a[1] - w[1], Y + 0.85), (a[0] + w[0], a[1] + w[1], Y + 0.85), (b[0] + w[0], b[1] + w[1], Y + 0.4), (b[0] - w[0], b[1] - w[1], Y + 0.4)], c_, (n[0] * 0.5, n[1] * 0.5, 0.8)); i.face('lit render', [(b[0] - w[0], b[1] - w[1], Y + 0.4), (b[0] + w[0], b[1] + w[1], Y + 0.4), (e[0] + w[0], e[1] + w[1], Y + 0.36), (e[0] - w[0], e[1] - w[1], Y + 0.36)], c_, (0, 0, 1))
    i.bar('lit render', (b[0], b[1], Y + 0.2), (e[0], e[1], Y + 0.2), 0.5, 0.26, WHITE_)
q = inward(BK[1], BK[2], C); q.block(i, 'lit render', 0.6, q.L - 0.6, 0.0, 2.1, Y, Y + 2.7, 0x23402c, 'ib'); q.block(i, 'lit wood', 0.4, q.L - 0.4, 0.0, 2.45, Y + 2.7, Y + 2.9, 0x8a5a38, 'i'); post(*q.p(q.L / 2, 1.1), q.L / 2 - 0.6, 1.1, Y + 2.8, q.d)      # (the sauna, green light between its slats)
q.sheet(i, 'lamp', 0.9, q.L - 3.0, Y + 0.12, Y + 2.6, lambda u, v, y: 0x4fd070 if y < Y + 1 else 0xc98a4a, 2.12, True); slats(i, q, 0.7, q.L - 2.7, Y, Y + 2.7, 0xa8683c, 2.14, 0.2, 0.13, 0.1); H.lamps.append((*q.p(q.L / 2, 3.0), Y + 0.8, 1.2))
leafdoor(i, q.shifted(2.12), q.L - 1.7, 1.1, Y, 2.2, 0x8a5a38, panes=1)
spots(i, PLAY.difference(ROUND).buffer(-1.5), 4.6, 6.5, r=0.26, y=RING)       # (round lamps in the ring's ceiling)
solid(11.0)
H.bright, H.open = 0.55, True      # (the low evening sun comes in at the windows)
finish(power=1.2)
