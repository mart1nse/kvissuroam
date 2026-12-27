"""Riga's central station from inside, after three photographs of its halls (seat61.com, 2025; looked at only) and that page's own description. The main hall: its tall glass front to
the square, so clear that the real square stands behind it, the row of shops and glass doors low under it, the white globes hanging at every height from a pale perforated ceiling that
rises to the back, the dark slats of its west end with the departures board, the marble rear wall with its row of square openings and the two flights up to platforms 1 and 2, the brown
floor with its pale bands and their dark zigzag. Past the blue sign band the low passage of shops, then the ticket hall: its gallery, its long roof light in a lattice of steel, its floor
of broken red stones. In by a door of the glass front, out by the second entrance beside the clock tower. No plan with measures was found: lengths are taken from those photographs
(the front's piers are 4.57 m apart), and what stands in the passage, which shops there are and the hall's east end are guessed. The steps and the way to the platforms are not driven.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/stacijain.py"""
from inside import *

parts.hold(0.45)
F0, C2, C3, W_END = 5.9, 14.4, 9.6, 15.0; CEIL = lambda u, v: 15.8 + (v - 13.7) * 1.8 / 23.8
HALL, PASS, LINK, TICK = box(W_END, 13.7, 66.0, 37.5), box(-6.5, 13.7, W_END + 0.05, 30.5), box(-27.5, 3.0, -6.4, 24.0), box(-58.0, -4.4, -27.4, 16.5); VOID = box(-52.0, 2.6, -28.6, 11.4).difference(box(-53.0, 9.4, -46.6, 12.0)); WELL = box(-51.4, 4.4, -29.6, 10.1)
CREAMW, MARB, GRAN, BLACK_, STEEL, WHITE_, BROWN = 0xe9dfcd, 0xf1efea, 0x353a40, 0x2b2f35, 0x9aa3a8, 0xf2f0ea, 0x807472
ALL = unary_union([HALL, PASS, LINK, TICK]); start('stacija', (1290.0, 500.0), 0.0, list(ALL.exterior.coords[:-1]), F0, 15.2, 21.3, sun=330); k = kit('in'); near = kit('near')
front_ = way('hall', (53.85, 13.7), 2.8, 0.6, 3.2, head=2.0, spring=2.0, col=0xc9ccce, seen=0.4)
clock_ = way('clock', (-34.1, -4.4), 2.8, 0.6, 5.4, head=2.4, spring=2.4, col=0xc9ccce, seen=0.4)
hall(ALL, None, ceil=None)
def lit_(n, tone):
    """What was laid since face n shines by itself: tone, or tone(point)."""
    for f in k.f[n:]: GLOW.append((f, [(tone(p) if callable(tone) else tone,) * 3 for p in f.p]))

# ---------------------------------------------------------------- floors: the hall's small brown tiles, two pale bands along it with a dark zigzag; broken red stones past it
BANDS = [box(17.0, v, 64.0, v + 2.3) for v in (19.6, 27.6)]; EDGE = [box(17.0, v, 64.0, v + 0.22) for v in (19.38, 21.9, 27.38, 29.9)] + [box(33.4, 32.2, 39.6, 32.45)]
tiles(k, 'lit pavers', HALL.difference(unary_union(BANDS + EDGE)), F0, 1.7, cells(1.7, (BROWN, dim(BROWN, 0.97), dim(BROWN, 1.03))), 1); [tiles(k, 'lit slabs', e, F0, 2.35, 0xefece6, 1) for e in EDGE]
for g in BANDS:
    u0, v0, u1, v1 = g.bounds; n = 20; w = (u1 - u0) / n; Z = unary_union([Polygon([(u0 + w * (i + a) - 0.26, va), (u0 + w * (i + a) + 0.26, va), (u0 + w * (i + b) + 0.26, vb), (u0 + w * (i + b) - 0.26, vb)]) for i in range(n) for a, b, va, vb in ((0, 0.5, v0, v1), (0.5, 1, v1, v0))]).intersection(g)
    tiles(k, 'lit slabs', g.difference(Z), F0, 1.175, 0xd9d5ce, 1); tiles(k, 'lit pavers', Z, F0, 2.35, 0x4b464b, 1)
RED = unary_union([PASS, LINK, TICK]).difference(HALL); PALE_ = unary_union([Polygon([(u, -5), (u + 1.5, -5), (u + 37.5, 31), (u + 36.0, 31)]) for u in range(-88, 20, 9)]).intersection(RED)
artfloor(k, RED.difference(PALE_), F0, 'crazy', 2.1, 0xd9cfc9); tiles(k, 'lit slabs', PALE_, F0, 2.0, 0xd3c6b9, 1)

# ---------------------------------------------------------------- ceilings: the hall's perforated tiles, rising to the back, with small round lamps and dark grilles; white squares over the low rooms
tiles(k, 'lit slabs', HALL, CEIL, 2.4, 0xeee7d9, -1)
def lampd(u, v, y, r=0.16, col=0xfff4dc): P = [(u + r * math.cos(t * math.pi / 3), v + r * math.sin(t * math.pi / 3), y - 0.03) for t in range(6)]; [k.face('lamp', [P[a] for a in q], col, (0, 0, -1), lit=True) for q in ((0, 1, 2, 3), (0, 3, 4, 5))]
for i in range(12):
    for j in range(5): lampd(17.5 + 4.2 * i, 16.2 + 4.8 * j, CEIL(0, 16.2 + 4.8 * j))
for u, v in ((22, 18.6), (31, 28.4), (40, 18.6), (49, 28.4), (58, 18.6)): k.face('lit paint', [(u, v, CEIL(u, v) - 0.03), (u + 1.6, v, CEIL(u, v) - 0.03), (u + 1.6, v + 1.0, CEIL(u, v + 1) - 0.03), (u, v + 1.0, CEIL(u, v + 1) - 0.03)], 0x6c6a66, (0, 0, -1))
H.lamps += [(18.0 + 6.4 * i, v, 14.2, 3.4) for i in range(8) for v in (19.0, 26.0, 32.5)]
LOW = RED.difference(VOID); tiles(k, 'lit slabs', LOW, C3, 1.8, 0xf7f5f0, -1)
for u0, v0, u1, v1 in ((-5.0, 19.0, 14.0, 27.0), (-26.0, 8.0, -7.5, 20.6), (-57.0, 0.0, -28.2, 2.2)):
    for u in np.arange(u0 + 1.4, u1, 3.2):
        for v in np.arange(v0 + 0.8, v1, 3.2): lampd(u, v, C3, 0.17); H.lamps.append((u, v, C3 - 1.5, 1.5)) if round((u - u0) / 3.2 - 0.4) % 2 == 0 else None

# ---------------------------------------------------------------- walls: the front is glass from pier to pier, nothing before the square but its thin bars
BAY = [5.95 + 4.567 * (i + 0.5) for i in range(2, 12)]; TOP = 15.55; F_ = line((66.0, 13.7), (W_END, 13.7), (0, 1)); P0 = F0 + 3.55
def top(l): u, v = l.p(l.L / 2); return F0 if v > 37 or (abs(v - 13.7) < 0.1 and u > W_END) else C3 if -27.45 < u < W_END + 0.1 else C2 if u < 0 else 17.7
walls_(k, [(-29.9, -4.4, 3.2, F0 + 0.4, C3 - 0.3, dict(rise=0.0, lights=2, plain=True, deep=0.3)), (-39.6, -4.4, 4.0, F0 + 0.4, C3 - 0.3, dict(rise=0.0, lights=3, plain=True, deep=0.3))], top, 'lit render', CREAMW, base=(1.1, 'lit slabs', 0xb9b6b0), holes=[((-34.1, -4.4), clock_)], size=2.4)
s_ = F_.at(53.85, 13.7); G_ = unary_union([box(F_.at(u, 13.7) - 2.1, P0, F_.at(u, 13.7) + 2.1, TOP) for u in BAY])
plate(k, F_, box(0, F0, F_.L, 15.85).difference(G_).difference(box(s_ - 1.4, F0 - 1, s_ + 1.4, F0 + 2.0)), 'lit render', 0xbdb4aa, 2.2)
for u in BAY:
    s = F_.at(u, 13.7)
    for a in (-1, 1): F_.block(k, 'lit render', s + a * 2.28 - 0.32, s + a * 2.28 + 0.32, -0.5, 0.28, P0 - 0.3, 15.8, 0x8d847b, 'tb')                                                  # (its slim grey brown piers)
    for a in (-0.7, 0.7): F_.block(k, 'lit metal', s + a - 0.04, s + a + 0.04, -0.12, 0.0, P0, TOP, 0x5d6469, 'tb')
    for y in (P0 + 3.0, P0 + 5.7): F_.block(k, 'lit metal', s - 2.1, s + 2.1, -0.1, 0.0, y - 0.035, y + 0.035, 0x5d6469, 'az')
    F_.sheet(near, 'clear', s - 2.1, s + 2.1, P0, TOP, 0x8fa6b2, -0.05); H.lamps += [(u, 14.6, y, 2.2) for y in (11.0, 14.0)]

# ---------------------------------------------------------------- low under the glass: a flat roof along the whole front, shops and the glass doors under it
def shop(l, s0, s1, col, text, goods, deep=3.0, h=3.3, ink=0xfdfbf4, stand=True, wall_=0xe9cfa6, size=0.44):
    """A shop open to the way: its shelves in warm light, the band with what it sells, a stand before them."""
    L = s1 - s0; f = F0; m = (s0 + s1) / 2; q = 2.5
    l.sheet(k, 'lit render', s0, s1, f, f + q, wall_, -deep); [(l.block(k, 'lit render', *e, -deep, -0.1, f, f + h, wall_, 'iob'), l.block(k, 'lit render', *e, -0.1, 0.02, f, f + h, col, 'ib'), l.block(k, 'lit render', *o, -deep, -0.1, f, f + h, CREAMW, no)) for e, o, no in (((s0, s0 + 0.12), (s0 - 0.02, s0), 'iobtz'), ((s1 - 0.12, s1), (s1, s1 + 0.02), 'iobta'))]; k.face('lit render', [l.P(s0, -deep, f + q), l.P(s1, -deep, f + q), l.P(s1, 0, f + q), l.P(s0, 0, f + q)], 0xf6e6c8, (0, 0, -1))
    k.face('lit boards', [l.P(s0, -deep, f + 0.02), l.P(s1, -deep, f + 0.02), l.P(s1, -0.05, f + 0.02), l.P(s0, -0.05, f + 0.02)], 0xb99878, (0, 0, 1)); l.block(k, 'lit render', s0, s1, -0.12, 0.1, f + q - 0.05, f + h, col, 'i'); letters(k, l, m, f + q + (h - q - size) / 2, text, size, ink, 0.12, 'lamp', 0.0, BOLD)
    for i, y in enumerate((0.2, 1.3) if goods != 'clothes' else (0.25,)): artband(k, l, s0 + 0.15, s1 - 0.15, f + y, f + y + (1.05 if goods != 'clothes' else 2.1), goods, o=-deep + 0.35); l.block(k, 'lit boards', s0 + 0.15, s1 - 0.15, -deep, -deep + 0.4, f + y - 0.06, f + y, 0xc9a67c, 'iaz')
    if stand and L > 3:
        e = L * 0.22; l.block(k, 'lit boards', m - e, m + e, -1.1, -0.35, f, f + 0.95, 0xd9c2a0, 'b'); artband(k, l, m - e, m + e, f + 0.1, f + 0.9, 'magazines' if goods == 'magazines' else 'jars', o=-0.33)
    H.lamps += [(*l.p(s0 + L * (i + 0.5) / n, -1.1), f + 2.0, 1.7) for n in [max(1, round(L / 3.0))] for i in range(n)]; c = l.p(m, -deep / 2); post(*c, abs(l.d[0]) * L / 2 + abs(l.n[0]) * deep / 2, abs(l.d[1]) * L / 2 + abs(l.n[1]) * deep / 2, f + h)
R_ = line((66.0, 17.2), (W_END, 17.2), (0, 1)); r = lambda u: R_.at(u, 17.2)
k.face('lit metal', [R_.P(0, 0.35, F0 + 3.5), R_.P(R_.L, 0.35, F0 + 3.5), R_.P(R_.L, -3.5, F0 + 3.55), R_.P(0, -3.5, F0 + 3.55)], 0xaeb9bd, (0, 0, 1)); R_.block(k, 'lit metal', 0, R_.L, -3.5, 0.35, F0 + 3.3, F0 + 3.5, 0x596168, 'it')
for a, b, col, text, goods in ((15.2, 21.2, 0x35554a, 'TĒJA', 'jars'), (21.2, 27.0, BLACK_, 'GRĀMATAS', 'books'), (39.6, 45.4, BLACK_, 'SUVENĪRI', 'magazines'), (45.4, 51.4, BLACK_, 'PRESE', 'magazines'), (56.3, 61.4, 0x4a2f2c, 'MAIZE', 'casedeli')): shop(R_, r(b), r(a), col, text, goods)
R_.block(k, 'lit metal', r(50.6), r(48.4), 0.5, 1.5, F0, F0 + 0.85, 0x3f5f86, 'b'); k.face('lit metal', [R_.P(r(50.6), 0.5, F0 + 0.86), R_.P(r(48.4), 0.5, F0 + 0.86), R_.P(r(48.4), 1.5, F0 + 0.86), R_.P(r(50.6), 1.5, F0 + 0.86)], 0xcfe0e8, (0, 0, 1)); post(49.5, 18.2, 1.1, 0.5, F0 + 1)      # (the ice cream chest before it)
for j, u in enumerate((28.6, 32.0, 35.4)):                                                 # (three lobbies of glass doors in dark frames, the evening behind them)
    a, b = r(u + 2.7), r(u); [R_.block(k, 'lit metal', e - 0.07, e + 0.07, -0.12, 0.02, F0, F0 + 2.55, GRAN, 'ib') for e in (a, b)]; R_.block(k, 'lit metal', a, b, -0.1, 0.02, F0 + 2.25, F0 + 2.55, GRAN, 'i'); R_.block(k, 'lit metal', (a + b) / 2 - 0.05, (a + b) / 2 + 0.05, -0.08, 0.02, F0, F0 + 2.25, GRAN, 'ib')
    for e in (0, 1): s0, s1 = (a + 0.07, (a + b) / 2 - 0.05) if e == 0 else ((a + b) / 2 + 0.05, b - 0.07); R_.sheet(near, 'clear', s0, s1, F0 + 0.05, F0 + 2.25, 0x9fb4bd, -0.04); R_.sheet(k, 'lamp', s0, s1, F0, F0 + 1.0, 0xb9a8a4, -2.6); R_.sheet(k, 'lamp', s0, s1, F0 + 1.0, F0 + 2.5, 0xe9cbb6, -2.6); R_.block(k, 'lit metal', s0, s1, -2.6, -2.55, F0 + 0.95, F0 + 1.05, GRAN, 'i')
tiles(k, 'lit slabs', box(W_END, 13.75, 66.0, 17.5), F0 + 3.28, 1.8, 0xe6e2da, -1); H.lamps += [(u, 15.8, F0 + 2.6, 1.6) for u in (30.0, 33.4, 36.8)]; H.lamps += [(53.85, v, F0 + 2.9, 1.8) for v in (14.8, 16.6)]
R_.block(k, 'lit render', r(38.6), r(28.1), -0.12, 0.1, F0 + 2.55, F0 + 3.3, 0x3c4b57, 'i'); letters(k, R_, r(33.4), F0 + 2.75, 'IZEJA  ·  EXIT', 0.34, 0xfdfbf4, 0.12, 'lamp', 0.0, BOLD); post(33.35, 15.5, 5.6, 1.75, F0 + 3)
for a, b in ((27.0, 28.1), (38.6, 39.6), (51.4, 52.2), (55.5, 56.3), (61.4, 66.0)): R_.block(k, 'lit slabs', r(b), r(a), -3.4, 0.0, F0, F0 + 3.3, 0xb9b3ab, 'itb'); post((a + b) / 2, 15.5, (b - a) / 2, 1.75, F0 + 3)
for i in range(2): art('ticket', k, R_, r(62.4 + 1.3 * i), F0 + 0.1, 0.95, 1.9, o=0.5, col=0xffffff); R_.block(k, 'lit metal', r(62.4 + 1.3 * i) - 0.5, r(62.4 + 1.3 * i) + 0.5, 0, 0.48, F0, F0 + 2.05, 0x4a5f78, 'ib')
post(63.05, 17.45, 1.2, 0.3, F0 + 2)

# ---------------------------------------------------------------- the rear wall: marble below, a row of square openings to the platforms' gallery between marble piers, cream above; two flights
B_ = line((66.0, 37.5), (W_END, 37.5), (0, -1)); b_ = lambda u: B_.at(u, 37.5); S0, S1, UP = F0 + 4.3, F0 + 5.8, F0 + 3.9; OPEN = [box(b_(u) - 0.74, S0, b_(u) + 0.74, S1) for u in [16.6 + 2.2835 * i for i in range(22)]]; DOORS = [box(b_(u) - 1.3, y, b_(u) + 1.3, y + 2.4) for u, y in ((35.4, F0),)]
LAND = [box(b_(u) - 1.1, UP, b_(u) + 1.1, UP + 2.35) for u in (17.75, 60.0)]; HOLES = unary_union(OPEN + DOORS + LAND)
artwall(k, B_, box(0, F0, B_.L, S1 + 0.25).difference(HOLES), 'marble', 2.4, y0=F0, col=MARB); plate(k, B_, box(0, S1 + 0.25, B_.L, 17.65), 'lit render', CREAMW, 2.4); B_.block(k, 'lit slabs', 0, B_.L, 0, 0.08, S1 + 0.2, S1 + 0.32, MARB, 'iaz')
B_.sheet(k, 'lit render', 0, B_.L, UP, S1 + 0.5, 0xa38d78, -2.4); tiles(k, 'lit slabs', box(W_END, 37.5, 66.0, 39.9), UP, 2.0, 0xb9aea2, 1)
for i in range(17): a, b = B_.L * i / 17, B_.L * (i + 1) / 17; k.face('lit render', [B_.P(a, -2.4, S1 + 0.3), B_.P(b, -2.4, S1 + 0.3), B_.P(b, -0.4, S1 + 0.3), B_.P(a, -0.4, S1 + 0.3)], 0xc4b299, (0, 0, -1)); H.lamps.append((*B_.p((a + b) / 2, -1.4), S1 - 0.3, 1.0)); B_.block(k, 'lamp', (a + b) / 2 - 0.6, (a + b) / 2 + 0.6, -1.5, -1.36, S1 + 0.24, S1 + 0.29, 0xffeccb, 't')
for q in OPEN + LAND:
    s0, y0, s1, y1 = q.bounds; [k.face('lit slabs', [B_.P(s, 0, y0), B_.P(s, -0.45, y0), B_.P(s, -0.45, y1), B_.P(s, 0, y1)], 0xd6d2cb, tuple(g * t for t in (*B_.d, 0))) for s, g in ((s0, 1), (s1, -1))]; k.face('lit slabs', [B_.P(s0, 0, y1), B_.P(s1, 0, y1), B_.P(s1, -0.45, y1), B_.P(s0, -0.45, y1)], 0xc4c0b9, (0, 0, -1))
    if y1 - y0 < 2: B_.block(near, 'lit metal', s0, s1, -0.3, -0.25, y0 + 0.62, y0 + 0.67, GRAN, 'iaz')
for u, text in ((17.75, '1'), (60.0, '2')): B_.block(k, 'lit paint', b_(u) - 0.42, b_(u) + 0.42, 0, 0.12, UP + 2.45, UP + 3.2, 0x1f3566, 'i'); letters(k, B_, b_(u), UP + 2.58, text, 0.5, 0xffffff, 0.14, 'lamp', 0.0, BOLD)
def passage(l, s, w, h, col=0xa9a49d):
    """A way under the tracks as one looks into it: frame within frame, a lamp in each, down to its far end."""
    n = 7
    for i in range(n):
        a, b = w / 2 * 0.88 ** i, w / 2 * 0.88 ** (i + 1); y0, y1, z0, z1 = F0 + 0.05 * i, F0 + 0.05 * (i + 1), F0 + h - 0.13 * i, F0 + h - 0.13 * (i + 1); t = 1.0 - 0.07 * i; o = -0.05 - 0.35 * i; e = o - 0.35
        for g in (-1, 1): k.face('lamp', [l.P(s + g * a, o, y0), l.P(s + g * b, e, y1), l.P(s + g * b, e, z1), l.P(s + g * a, o, z0)], dim(col, t * (0.86 if i % 2 else 0.8)), tuple(-g * q for q in (*l.d, 0)), lit=True)
        k.face('lamp', [l.P(s - a, o, z0), l.P(s + a, o, z0), l.P(s + b, e, z1), l.P(s - b, e, z1)], dim(0xe6d9c4, t), (0, 0, -1), lit=True); k.face('lamp', [l.P(s - a, o, y0), l.P(s + a, o, y0), l.P(s + b, e, y1), l.P(s - b, e, y1)], dim(0x8f7469, t * 0.9), (0, 0, 1), lit=True); k.face('lamp', [l.P(s - a * 0.3, o - 0.08, z0 - 0.03), l.P(s + a * 0.3, o - 0.08, z0 - 0.03), l.P(s + b * 0.3, e + 0.08, z1 - 0.01), l.P(s - b * 0.3, e + 0.08, z1 - 0.01)], 0xfff1d4, (0, 0, -1), lit=True)
    l.sheet(k, 'lamp', s - b, s + b, y1, z1, 0xa8937c, e)
passage(B_, b_(35.4), 2.6, 2.4); B_.block(k, 'lit paint', b_(35.4) - 1.55, b_(35.4) + 1.55, 0, 0.14, F0 + 2.45, F0 + 2.85, GRAN, 'i'); letters(k, B_, b_(35.4), F0 + 2.53, 'A  PERONI 2–5', 0.24, 0xffe2a0, 0.16, 'lamp', 0.0, BOLD); H.lamps.append((35.4, 36.4, F0 + 2.2, 1.6))
N = 25; A_ = line((66.0, 33.5), (W_END, 33.5), (0, -1)); a_ = lambda u: A_.at(u, 33.5); I_ = line((66.0, 33.9), (W_END, 33.9), (0, 1))
for foot, head, end in ((32.4, 20.9, W_END), (40.6, 52.1, 66.0)):                           # (foot, head, how far its landing goes on)
    d = (head - foot) / N; h = (UP - F0) / N; g = 1 if d > 0 else -1; way_ = (-g, 0, 0)
    for i in range(N): u = foot + d * i; y = F0 + h * i; c = 0xc9c5be if i % 2 else 0xd6d2cb; k.face('lit slabs', [(u, 33.9, y), (u, 37.5, y), (u, 37.5, y + h), (u, 33.9, y + h)], dim(c, 0.9), way_); k.face('lit slabs', [(u, 33.9, y + h), (u, 37.5, y + h), (u + d, 37.5, y + h), (u + d, 33.9, y + h)], c, (0, 0, 1))
    tiles(k, 'lit slabs', box(min(head, end), 33.9, max(head, end), 37.5), UP, 1.8, 0xd6d2cb, 1)
    Q = [(foot - g * 0.5, F0), (end, F0), (end, UP + 1.0), (head, UP + 1.0), (foot, F0 + 1.0), (foot - g * 0.5, F0 + 1.0)]; artwall(k, A_, Polygon([(a_(u), y) for u, y in Q]).buffer(0), 'marble', 2.4, y0=F0, col=MARB)
    for (u0, y0), (u1, y1) in zip(Q[2:], Q[3:]):
        n = max(1, round(abs(u1 - u0) / 2.0)); X = [(lerp((u0, y0, 0), (u1, y1, 0), i / n)[:2]) for i in range(n + 1)]
        for (p, y), (q, z) in zip(X, X[1:]): k.bar('lit render', (p, 33.7, y + 0.05), (q, 33.7, z + 0.05), 0.56, 0.11, GRAN); base = (lambda t: UP if (t - head) * g >= 0 else F0 + (UP - F0) * max(0.0, (t - foot) / (head - foot))); k.face('lit slabs', [(p, 33.9, base(p)), (q, 33.9, base(q)), (q, 33.9, z), (p, 33.9, y)], 0xcfcbc4, (0, 1, 0))
    u = foot - g * 0.5; k.face('lit slabs', [(u, 33.5, F0), (u, 33.9, F0), (u, 33.9, F0 + 1.0), (u, 33.5, F0 + 1.0)], 0xcfcbc4, way_); post((foot - g * 0.5 + end) / 2, 35.5, abs(end - foot + g * 0.5) / 2, 2.05, UP + 1)
    k.bar('lit metal', (foot, 37.38, F0 + 1.0), (head, 37.38, UP + 1.0), 0.07, 0.07, GRAN)
for u, w, h, col in ((44.6, 1.7, 1.3, 0x3a5a92), (47.6, 1.4, 1.9, 0xe9eef2), (57.0, 1.7, 1.3, 0x3a5a92), (28.0, 1.2, 1.9, 0xe9eef2)):    # (the blue and white boards on the marble)
    A_.block(k, 'lit paint', a_(u) - w / 2, a_(u) + w / 2, 0, 0.05, F0 + (1.0 if h < 1.5 else 0.5), F0 + (1.0 if h < 1.5 else 0.5) + h, col, 'i')
    if h > 1.5: art('times', k, A_, a_(u), F0 + 0.58, w - 0.14, h - 0.16, o=0.06)
    else: [A_.block(k, 'lit paint', a_(u) - w * 0.38, a_(u) + w * (0.38 - 0.12 * (j % 3)), 0.05, 0.055, F0 + 2.0 - 0.17 * j, F0 + 2.06 - 0.17 * j, 0xe6ecf4, 'iaztb') for j in range(5)]
bench(k, 52.4, 32.9, (1, 0), 2.6, 0xe6e6e2); bench(k, 24.6, 32.9, (1, 0), 2.6, 0xe6e6e2)
for u in (30.8, 41.8): k.box('lit metal', u - 0.24, u + 0.24, 32.2, 32.5, F0, F0 + 1.75, 0x6d7a86, 'b'); k.face('lamp', [(u - 0.17, 32.19, F0 + 1.05), (u + 0.17, 32.19, F0 + 1.05), (u + 0.17, 32.19, F0 + 1.6), (u - 0.17, 32.19, F0 + 1.6)], 0xbfe0ee, (0, -1, 0)); post(u, 32.35, 0.24, 0.15, F0 + 1.7)      # (where a ticket is stamped)

# ---------------------------------------------------------------- the west end: dark slats, the departures board before them, the white band with its blue signs over the way on
E_ = line((W_END, 37.5), (W_END, 13.7), (1, 0)); e_ = lambda v: E_.at(W_END, v); M0, M1, M2 = F0 + 2.9, F0 + 4.2, F0 + 6.0; W0, W1 = 17.2, 30.5
plate(k, E_, box(0, F0, E_.L, M1).difference(box(e_(W1), F0 - 1, e_(W0), M0)), 'lit render', WHITE_, 2.2); E_.sheet(k, 'lit metal', 0, E_.L, M1, 17.7, 0x4d525a, 0.0)
y = M2
while y < 17.3: s1 = e_(max(13.7, 13.7 + (y + 0.22 - 15.8) * 23.8 / 1.8)); E_.block(k, 'lit metal', 0, s1, 0, 0.16, y, y + 0.22, 0x767c85, 'iazt'); y += 0.36
k.face('lit render', [(W_END - 0.0, W0, M0), (W_END, W1, M0), (W_END - 0.4, W1, M0), (W_END - 0.4, W0, M0)], WHITE_, (0, 0, -1)); art('signs', k, E_, e_(22.6), M0 + 0.3, 9.4, 0.74, o=0.05); n = len(k.f); art('signs', k, E_, e_(22.6), M0 + 0.3, 9.4, 0.74, o=0.06); lit_(n, 1.15)
D_ = line((W_END + 0.9, 37.5), (W_END + 0.9, 13.7), (1, 0)); D_.block(k, 'lit metal', e_(22.6) - 2.6, e_(22.6) + 2.6, -0.24, 0.0, M1 + 0.35, M1 + 2.75, 0xe6e8e8, ''); n = len(k.f); art('departures', k, D_, e_(22.6), M1 + 0.45, 4.9, 2.2, o=0.02); lit_(n, 1.35)
for g in (-1.9, 1.9): k.bar('lit metal', D_.P(e_(22.6) + g, -0.12, M1 + 2.7), D_.P(e_(22.6) + g, -0.12, CEIL(0, 22.6 - g)), 0.04, 0.04, STEEL)
n = len(k.f); art('clothes', k, E_, e_(35.9), UP + 0.05, 3.0, 2.0, o=0.03, n=(2, 1)); lit_(n, 1.2)
E_.block(k, 'lit paint', e_(32.6), e_(31.2), 0, 0.12, F0, F0 + 2.2, 0x3c4b57, 'ib'); E_.sheet(k, 'lamp', e_(32.4), e_(31.4), F0 + 1.55, F0 + 2.1, 0xf6d24a, 0.13); E_.sheet(k, 'lamp', e_(32.3), e_(31.5), F0 + 0.95, F0 + 1.4, 0xbfe0ee, 0.13)

# ---------------------------------------------------------------- the globes: white, each with its cone, on wires of every length
rg = random.Random(19); GL = [(18.6 + 4.1 * i + rg.uniform(-0.9, 0.9), v + rg.uniform(-0.8, 0.8), F0 + rg.uniform(4.9, 8.0) + (0.6 if v > 28 else 0)) for i in range(11) for v in (20.2, 24.0, 27.6, 31.4)]
for u, v, y in GL:
    r_ = 0.36; n = len(k.f); k.lathe('lit render', u, v, [(0.0, y - r_), (r_ * 0.5, y - r_ * 0.87), (r_ * 0.87, y - r_ * 0.5), (r_, y), (r_ * 0.87, y + r_ * 0.5), (r_ * 0.5, y + r_ * 0.87), (r_ * 0.2, y + r_ * 1.35), (0.02, y + r_ * 1.7)], 0xfffaf0, 9, False)
    lit_(n, lambda p, y=y: 0.76 + 0.2 * max(-1.0, min(1.0, (p[1] - y) / 0.36))); t = CEIL(u, v); k.bar('lit paint', (u, v, y + r_ * 1.65), (u, v, t), 0.022, 0.022, 0x8f8d88, 'az')
H.lamps += [(u, v, y - 0.9, 0.8) for u, v, y in GL[::2]]

# ---------------------------------------------------------------- the east end: guessed: marble below, posters, the timetable
X_ = line((66.0, 13.7), (66.0, 33.5), (-1, 0)); [art(n_, k, X_, s, F0 + 1.3, 1.5, h=2.15, o=0.05, frame=('lit metal', GRAN, 0.07, 0.02)) for n_, s in (('poster0', 6.4), ('times', 9.2), ('poster1', 12.0), ('times', 14.8))]; plant(k, 64.6, 26.0, 2.2, 0.5); plant(k, 64.6, 19.4, 2.2, 0.5)

# ---------------------------------------------------------------- the passage: shops on both hands
NL, SL = line((14.6, 16.6), (-6.2, 16.6), (0, 1)), line((-6.2, 27.6), (14.6, 27.6), (0, -1))
for (l, s0, s1, col, text, goods) in ((NL, 0.0, 6.6, 0x5a2f35, 'SALDUMI', 'jars'), (NL, 6.6, 13.2, 0xe9ecec, 'APTIEKA', 'jars'), (NL, 13.2, 20.8, BLACK_, 'APĢĒRBI', 'clothes'), (SL, 0.0, 7.0, BLACK_, 'SOMAS', 'clothes'), (SL, 7.0, 14.0, 0xc98f3c, 'PĪRĀGI', 'casedeli'), (SL, 14.0, 20.8, 0x3f6f64, 'ZIEDI', 'books')): shop(l, s0, s1, col, text, goods, deep=2.9, ink=0x2f6f4a if text == 'APTIEKA' else 0xfdfbf4)
N2, S2 = line((-9.0, 5.9), (-26.0, 5.9), (0, 1)), line((-26.6, 21.4), (-8.6, 21.4), (0, -1))
for (l, s0, s1, col, text, goods) in ((N2, 0.0, 5.6, 0x3a2f4a, 'ROTAS', 'magazines'), (N2, 5.6, 11.2, 0x35554a, 'KAFIJA', 'jars'), (N2, 11.2, 17.0, BLACK_, 'ZEĶES', 'clothes'), (S2, 0.0, 6.0, 0x4a6a94, 'OPTIKA', 'magazines'), (S2, 6.0, 12.0, 0x8a3a3a, 'SUŠI', 'casedeli'), (S2, 12.0, 18.0, BLACK_, 'KURPES', 'clothes')): shop(l, s0, s1, col, text, goods, deep=2.6)
for (a, b) in (((-9.0, 5.9), (-6.4, 5.9)), ((-27.4, 5.9), (-26.0, 5.9)), ((-8.6, 21.4), (-6.4, 21.4))): l = line(a, b, (0, 1) if a[1] < 10 else (0, -1)); l.sheet(k, 'lit render', 0, l.L, F0, C3, CREAMW, 0.0); wall(a, b, l.n, F0 + 3)
P_ = line((W_END - 0.05, 30.5), (W_END - 0.05, 13.7), (-1, 0)); P_.sheet(k, 'lit render', 0, P_.L, M0, C3, WHITE_, 0.35)

# ---------------------------------------------------------------- the ticket hall: two storeys round an open middle, over it the roof light in its lattice
Q_ = line((-27.45, -4.5), (-27.45, 16.5), (-1, 0)); Q_.sheet(k, 'lit render', 0, Q_.L, C3, C2, CREAMW, 0.0); RIM = list(VOID.exterior.coords)[:-1]; ccw = VOID.exterior.is_ccw
for a, b in zip(RIM, RIM[1:] + RIM[:1]):
    d = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); n_ = (-d[1], d[0]) if ccw else (d[1], -d[0]); l = line(a, b, n_); m = max(1, round(l.L / 2.4))
    for i in range(m): l.sheet(k, 'lit render', l.L * i / m, l.L * (i + 1) / m, C3 - 0.02, C3 + 0.5, WHITE_, 0.0)
    n = max(1, round(l.L / 1.5)); [l.block(k, 'lit metal', l.L * i / n - 0.02, l.L * i / n + 0.02, -0.12, -0.08, C3 + 0.5, C3 + 1.3, STEEL, 'itb') for i in range(n)]; [k.bar('lit metal', l.P(0, -0.1, y), l.P(l.L, -0.1, y), 0.045 if y < C3 + 1.2 else 0.08, 0.045, STEEL) for y in (C3 + 0.75, C3 + 1.0, C3 + 1.3)]
UPC = TICK.difference(WELL); tiles(k, 'lit slabs', UPC, C2, 1.8, 0xf4efe6, -1); u0, v0, u1, v1 = WELL.bounds
for v in (0.6, 13.4):
    for u in np.arange(-56, -28.5, 2.6): lampd(u, v, C2, 0.17)
H.lamps += [(u, v, C2 - 2.0, 1.8) for u in np.arange(-54, -29, 5.2) for v in (0.6, 13.6)] + [(u, 7.2, y, 2.6) for u in np.arange(-49, -30, 4.5) for y in (12.6, 17.4)]
for a, b, n_ in (((u0, v0), (u1, v0), (0, 1)), ((u0, v1), (u1, v1), (0, -1)), ((u0, v0), (u0, v1), (1, 0)), ((u1, v0), (u1, v1), (-1, 0))): l = line(a, b, n_); plate(k, l, box(0, C2, l.L, 18.9), 'lit render', 0xf3efe8, 2.4)
RT = 21.4; vm = (v0 + v1) / 2; n = 11
for i in range(n + 1):                                                                  # (a truss each 2 m: the two slopes, the tie, the web between)
    u = u0 + (u1 - u0) * i / n; T3 = [((u, v0, 18.8), (u, vm, RT)), ((u, v1, 18.8), (u, vm, RT)), ((u, v0, 18.8), (u, v1, 18.8)), ((u, vm, 18.8), (u, vm, RT)), ((u, vm, 18.8), (u, (v0 + vm) / 2, (18.8 + RT) / 2)), ((u, vm, 18.8), (u, (v1 + vm) / 2, (18.8 + RT) / 2))]
    [k.bar('lit metal', a, b, 0.1 if j < 3 else 0.06, 0.1 if j < 3 else 0.06, 0x8b9499) for j, (a, b) in enumerate(T3)]
for v, y in ((v0, 18.8), ((v0 + vm) / 2, (18.8 + RT) / 2), (vm, RT), ((v1 + vm) / 2, (18.8 + RT) / 2), (v1, 18.8)): k.bar('lit metal', (u0, v, y), (u1, v, y), 0.09, 0.09, 0x8b9499)
for v, g in ((v0, 1), (v1, -1)): near.face('clear', [(u0, v, 18.85), (u1, v, 18.85), (u1, vm, RT + 0.05), (u0, vm, RT + 0.05)], 0xa9bcc4, (0, g, -1))
for i in range(5): u = u0 + 2.2 + 4.3 * i; k.bar('lit metal', (u, vm, 16.6), (u, vm, 18.8), 0.03, 0.03, STEEL); k.lathe('lamp', u, vm, [(0.0, 16.2), (0.22, 16.25), (0.12, 16.55), (0.0, 16.62)], 0xfff4dc, 8, False)
escalator(k, (-36.4, 10.4), (-47.2, 10.4), F0, C3 + 0.05, 1.2)
UL = line((-28.2, 16.45), (-57.9, 16.45), (0, -1)); UN = line((-57.9, -4.35), (-28.2, -4.35), (0, 1))                                             # (the shops upstairs: their lit windows and names)
for l, names in ((UL, ('FRIZIERIS', 'TĀLRUŅI', 'BANKA', 'TŪRISMS')), (UN, ('ROTAĻLIETAS', 'AUDUMI', 'FOTO', 'PULKSTEŅI'))):
    for i, text in enumerate(names):
        s0 = 0.6 + 7.3 * i; col = (0x3f5a78, 0x7a3a3f, 0x35554a, 0x4a4a52)[(i + (l is UN)) % 4]; l.block(k, 'lit render', s0, s0 + 6.7, 0, 0.1, C3 + 3.0, C3 + 3.8, col, 'i'); letters(k, l, s0 + 3.35, C3 + 3.18, text, 0.42, 0xfdf6e6, 0.12, 'lamp', 0.0, BOLD); n = len(k.f); artband(k, l, s0, s0 + 6.7, C3 + 0.6, C3 + 2.95, ('clothes', 'magazines', 'books', 'jars')[(i + 2 * (l is UN)) % 4], o=0.04); lit_(n, 0.95)

# (below: the grey kiosk by the moving stair, the ticket windows, a sweet shop with its shutters down)
K_ = line((-36.2, 12.6), (-29.6, 12.6), (0, -1)); shop(K_, 0.0, 6.6, 0x767d82, 'AVĪZES', 'magazines', deep=3.6, h=3.4); K_.block(k, 'lit paint', 1.3, 5.3, 0.1, 0.16, F0 + 2.56, F0 + 3.34, 0x24468a, 'i'); letters(k, K_, 3.3, F0 + 2.74, 'AVĪZES', 0.42, 0xffffff, 0.18, 'lamp', 0.0, BOLD); [K_.block(k, 'lit paint', *sorted((3.3 + g * 2.0, 3.3 + g * 2.9)), 0.1, 0.15, F0 + 2.7, F0 + 3.0, 0xe0703a, 'i') for g in (-1, 1)]
J_ = line((-29.6, 16.2), (-29.6, 12.6), (1, 0)); J_.block(k, 'lit metal', 0, J_.L, -0.1, 0.02, F0, F0 + 3.4, 0x767d82, 'i'); artband(k, J_, 0.5, 3.2, F0 + 0.7, F0 + 2.1, 'magazines', o=0.04); J_.sheet(near, 'clear', 0.4, 3.3, F0 + 0.6, F0 + 2.3, 0x8fa6b2, 0.08)
T_ = line((-38.6, 14.4), (-56.8, 14.4), (0, -1)); T_.block(k, 'lit boards', 0, T_.L, -1.9, 0.0, F0, F0 + 1.05, 0x9c7a5e, 'b'); T_.block(k, 'lit render', -0.05, T_.L + 0.05, -0.5, 0.25, F0 + 1.05, F0 + 1.13, 0xf6f3ec, ''); T_.block(k, 'lit render', 0, T_.L, -0.6, 0.1, F0 + 2.6, C3, 0x24468a, 'b'); post(-47.7, 15.4, 9.1, 1.05, F0 + 3)
letters(k, T_, T_.L / 2, F0 + 2.92, 'BIĻETES  ·  TICKETS', 0.42, 0xffffff, 0.12, 'lamp', 0.0, BOLD)
for i in range(8):
    s = T_.L * (i + 0.5) / 8; w = T_.L / 16; T_.block(k, 'lit render', s - w - 0.05, s - w + 0.05, -0.55, 0.05, F0 + 1.1, F0 + 2.6, 0xe9e6df, 'tb'); T_.sheet(near, 'clear', s - w, s + w, F0 + 1.13, F0 + 2.6, 0x8fa6b2, 0.0); T_.sheet(k, 'lit render', s - w, s + w, F0 + 1.1, F0 + 2.6, (0xe3d6c4, 0xcfd6da)[i % 2], -1.9); T_.block(k, 'lit paint', s - 0.45, s + 0.45, -1.2, -0.8, F0 + 1.13, F0 + 1.55, 0x3a4048, 'ib')
    T_.block(k, 'lit paint', s - 0.3, s + 0.3, 0.0, 0.08, F0 + 2.25, F0 + 2.55, BLACK_, 'i'); letters(k, T_, s, F0 + 2.3, str(i + 1), 0.2, 0xff8a6a, 0.09, 'lamp', 0.0, BOLD); H.lamps.append((*T_.p(s, -0.9), F0 + 2.2, 1.0)) if i % 2 == 0 else None
M_ = line((-51.95, 4.0), (-51.95, 9.0), (1, 0)); M_.block(k, 'lit metal', 0.2, 4.8, 0.0, 0.14, C3 - 1.2, C3 + 0.9, BLACK_, ''); n = len(k.f); art('departures', k, M_, 2.5, C3 - 1.1, 4.4, 1.95, o=0.16); lit_(n, 1.35)
Y_ = line((-57.9, -1.0), (-42.0, -1.0), (0, 1)); post(-49.95, -2.7, 7.95, 1.7, F0 + 3)
for i, (text, shut) in enumerate((('SALDUMI', True), ('ROTAS', False), ('DĀVANAS', True))):
    s0, s1 = 5.3 * i, 5.3 * (i + 1)
    if not shut: shop(Y_, s0, s1, 0x5a2f35, text, 'magazines', deep=3.2, h=3.7); continue
    Y_.block(k, 'lit render', s0, s1, -0.1, 0.1, F0 + 2.5, C3, 0x5a2f35, 'i'); letters(k, Y_, (s0 + s1) / 2, F0 + 2.86, text, 0.46, 0xf3e3c4, 0.12, 'lamp', 0.0, BOLD); [Y_.block(k, 'lit render', *e, -0.1, 0.05, F0, F0 + 2.5, 0x5a2f35, 'ib') for e in ((s0, s0 + 0.2), (s1 - 0.2, s1))]
    [Y_.block(k, 'lit metal', s0 + 0.2, s1 - 0.2, -0.08, -0.03 + 0.03 * (j % 2), F0 + 0.139 * j, F0 + 0.139 * (j + 1), 0xa3a8aa if j % 2 else 0x868c90, 'iaz') for j in range(18)]
Y_.block(k, 'lit render', Y_.L, Y_.L + 0.02, -3.3, 0.1, F0, C3, 0x5a2f35, 'itb')
cu, cv = -29.4, 0.8; k.box('lit render', cu - 0.42, cu + 0.42, cv - 0.42, cv + 0.42, F0, F0 + 0.4, 0x3f2024, 'b'); k.box('lit render', cu - 0.32, cu + 0.32, cv - 0.32, cv + 0.32, F0 + 0.4, C3, 0x6a2d33, 'tb'); post(cu, cv, 0.42, 0.42, C3)       # (the square red pillar and its word in cream tiles)
for l in (line((cu - 0.33, cv + 0.32), (cu - 0.33, cv - 0.32), (-1, 0)), line((cu + 0.33, cv - 0.32), (cu + 0.33, cv + 0.32), (1, 0)), line((cu - 0.32, cv + 0.33), (cu + 0.32, cv + 0.33), (0, 1))):
    for j, c in enumerate('GAIDA'): y = F0 + 2.55 - 0.48 * j; l.block(k, 'lit render', 0.07, 0.57, 0, 0.03, y, y + 0.44, 0xefe0bc, 'i'); letters(k, l, 0.32, y + 0.08, c, 0.28, 0x3a2a26, 0.04, 'lit paint', 0.0, BOLD)
for v in (0.6, 4.6): bench(k, -55.0, v + 1.0, (0, 1), 2.6)
for i in range(3): W_ = line((-57.95, 13.4), (-57.95, 6.0), (1, 0)); s = 1.2 + 1.5 * i; W_.block(k, 'lit metal', s - 0.52, s + 0.52, 0, 0.5, F0, F0 + 2.05, 0x4a5f78, 'ib'); art('ticket', k, W_, s, F0 + 0.1, 0.96, 1.9, o=0.52)
post(-57.7, 10.7, 0.3, 2.2, F0 + 2)
# (the hill of the tracks' embankment lies under the map's own house here: lowered below the floors, no further out than the back wall)
H.bright = 0.62
for b, y in ((HALL, 17.0), (PASS, C3), (LINK, C3), (TICK, C2)): shine(b.bounds, y, k=0.6, blur=4)       # (polished tiles and stone)
H.dig.append((ALL.buffer(2.05, join_style=2).intersection(box(-61, -4.4, 68.2, 38.6)).difference(box(-4, -9, 99, 13.7)), F0 - 0.3)); done(power=0.8)
