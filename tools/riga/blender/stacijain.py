"""Riga's central station from inside: in from the square by a door of the long glass front into the main hall, under the departures board into the ticket hall on the right, out by the
second entrance beside the clock tower. That way round, the broad steps up to platforms 1 and 2 at the hall's rear and the passages A, B and C under the tracks are as travellers
describe the real one (seat61.com); no plan with measures was found, so the rooms' sizes, the shops, the ticket windows and the benches are guessed. The steps and the passages are not driven.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/stacijain.py"""
from inside import *

F0, C1, C2, C3 = 5.9, 15.2, 10.0, 9.6; HALL, LINK, TICK = box(-6.5, 13.7, 66.0, 37.5), box(-27.5, 3.0, -6.4, 24.0), box(-58.0, -4.4, -27.4, 16.5); STAIR = (19.0, 37.0, 29.6)
WALL_, SAND, INK, SKYB, ROSE, MINT, LILAC = 0xdfd6ca, 0xe3d6c4, 0x37424e, 0xa9c4dc, 0xe3b1ab, 0xb4d3c4, 0xc6b9dd
ALL = unary_union([HALL, LINK, TICK]); start('stacija', (1290.0, 500.0), 0.0, list(ALL.exterior.coords[:-1]), F0, C1, 21.3, sun=330); k = kit('in')
front_ = way('hall', (53.85, 13.7), 2.8, 0.6, 3.2, head=2.0, spring=2.0, col=0xc9ccce, seen=0.4)
clock_ = way('clock', (-34.1, -4.4), 2.8, 0.6, 5.4, head=2.4, spring=2.4, col=0xc9ccce, seen=0.4)

# ---------------------------------------------------------------- floors and ceilings: pale stone with a broad darker way through all three rooms
WAY_ = unary_union([box(51.6, 13.7, 56.1, 24.6), box(-10, 17.0, 56.1, 24.6), box(-24.5, 9.0, -9.9, 24.0).intersection(box(-24.5, 9, -9.9, 23)), box(-36.4, 5.0, -24.4, 12.5), box(-36.4, -4.4, -31.8, 12.5)])
hall(ALL, None, ceil=None)
tiles(k, 'lit slabs', ALL.difference(WAY_), F0, 1.5, cells(1.5, (0xc9c1b6, 0xbdb5ab)), 1); tiles(k, 'lit slabs', WAY_, F0, 1.5, cells(1.5, (0x93909c, 0x888593)), 1)
tiles(k, 'lit boards', HALL, C1, 3.0, 0xd9b48c, -1); tiles(k, 'lit render', LINK, C3, 2.4, 0xf6f3ee, -1); tiles(k, 'lit boards', TICK, C2, 2.4, 0xe2bf94, -1)

# ---------------------------------------------------------------- walls: the front's tall panes, the band of windows over the tracks
BAY = [5.95 + 4.567 * (i + 0.5) for i in range(12)]; plainw = dict(rise=0.0, lights=3, plain=True, deep=0.3, power=3.2)
WINS = [(u, 13.7, 4.1, F0 + (3.0 if abs(u - 53.85) < 1.5 else 0.5), 14.6, plainw) for u in BAY] + [(u, 37.5, 4.6, 11.9 if STAIR[0] - 2 < u < STAIR[1] + 2 else 10.4, 14.4, dict(rise=0.0, lights=3, plain=True, deep=0.3, power=2.0)) for u in [-2.5 + 5.6 * i for i in range(12)]]
WINS += [(-45.6 + 5.2 * i, -4.4, w, F0 + (3.0 if i == 2 else 0.4), 9.3, dict(rise=0.0, lights=2, plain=True, deep=0.3, power=2.4)) for i, w in ((1, 4.0), (2, 2.8))] + [(-29.9, -4.4, 3.2, F0 + 0.4, 9.3, dict(rise=0.0, lights=2, plain=True, deep=0.3, power=2.0))]
def top(l): u, v = l.p(l.L / 2); return C1 if u > -6.6 else C3 if u > -27.45 else C2
walls_(k, WINS, top, 'lit render', WALL_, base=(1.1, 'lit slabs', 0x9ba3a8), holes=[((53.85, 13.7), front_), ((-34.1, -4.4), clock_)], size=2.4)
P = line((-6.45, 24.0), (-6.45, 13.7), (1, 0)); P.sheet(k, 'lit render', 0, P.L, C3, C1, WALL_, 0.0); P.block(k, 'lit metal', 0, P.L, 0, 0.3, C3 - 0.02, C3 + 0.3, 0x8d959b, '')
Q = line((-27.45, 3.0), (-27.45, 16.5), (-1, 0)); Q.sheet(k, 'lit render', 0, Q.L, C3, C2, WALL_, 0.0)

# ---------------------------------------------------------------- the departures board over the way to the ticket hall, the hall's clock
P.block(k, 'lit metal', 0.7, 9.6, 0.05, 0.45, 10.3, 14.7, 0x2e3640, 'i'); letters(k, P, 5.15, 14.05, 'ATIET', 0.42, 0xf6e3b4, 0.47, 'lamp', 0.0, BOLD)
for j, (when, to, no) in enumerate((('12:05', 'JELGAVA', '3'), ('12:18', 'SIGULDA', '2'), ('12:27', 'TUKUMS', '5'), ('12:41', 'SKULTE', '1'), ('13:02', 'AIZKRAUKLE', '4'), ('13:20', 'DAUGAVPILS', '6'))):
    y = 13.4 - 0.52 * j; P.block(k, 'lit paint', 1.0, 9.3, 0.45, 0.46, y - 0.08, y + 0.36, 0x3b4652 if j % 2 else 0x333c47, 'i')
    for s, text in ((1.95, when), (5.4, to), (8.8, no)): letters(k, P, s, y, text, 0.28, 0xffe2a0 if s < 2 else 0xf4f2ea, 0.48, 'lamp', 0.0, MED if 'MED' in globals() else BOLD)
H.lamps += [(-4.6, 15.5, 12.4, 3.0), (-4.6, 21.5, 12.4, 3.0)]
def clock(l, s, y, r, h=(10, 9)):
    """A round white dial, twelve marks, two hands."""
    n = 28; o = 0.14; D = [l.P(s + r * math.cos(2 * math.pi * i / n), o, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]; m = l.P(s, o, y)
    for i in range(n): a, b = D[i], D[(i + 1) % n]; k.face('lit render', [m, a, b], 0xfffdf6, l.N); k.bar('lit metal', a, b, 0.16, 0.2, INK)
    hand = lambda a, d0, d1, w, e: k.bar('lit paint', l.P(s + d0 * math.sin(a), o + e, y + d0 * math.cos(a)), l.P(s + d1 * math.sin(a), o + e, y + d1 * math.cos(a)), w, 0.03, INK)
    for i in range(12): hand(math.pi * i / 6, r * 0.78, r * 0.92, 0.07 if i % 3 else 0.13, 0.02)
    hand(2 * math.pi * (h[0] + h[1] / 60) / 12, -0.1, r * 0.5, 0.13, 0.04); hand(2 * math.pi * h[1] / 60, -0.15, r * 0.74, 0.09, 0.06)

# ---------------------------------------------------------------- the steps up to the platforms, with a moving stair on each hand
S0, S1, V0 = STAIR; N = 18; UP = 11.5; run = (37.4 - V0 - 1.6) / N; rear = line((66.0, 37.5), (-6.5, 37.5), (0, -1))
for i in range(N): v = V0 + run * i; k.box('lit slabs', S0, S1, v, v + run + 0.02, F0, F0 + (UP - F0) * (i + 1) / N, 0xcfc8bd if i % 2 else 0xd9d2c7, 'b')
k.box('lit slabs', S0 - 3.4, S1 + 3.4, V0 + run * N, 37.45, F0, UP, 0xd4cdc2, 'b'); post((S0 + S1) / 2, 33.6, (S1 - S0) / 2 + 3.4, 4.0, UP)
for u in (S0, (S0 + S1) / 2, S1):
    k.bar('lit metal', (u, V0, F0 + 1.25), (u, V0 + run * N, UP + 1.0), 0.09, 0.09, 0x8d959b); [k.box('lit metal', u - 0.03, u + 0.03, V0 + run * i + 0.1, V0 + run * i + 0.16, F0 + (UP - F0) * i / N, F0 + (UP - F0) * i / N + 1.2, 0x8d959b, 'bt') for i in range(0, N, 3)]
for u in (S0 - 1.7, S1 + 1.7): escalator(k, (u, V0 - 0.6), (u, V0 + run * N), F0, UP, 1.4)
for i, (u, text) in enumerate(((23.5, '1'), (32.5, '2'))):                                 # (the doors to the platforms, the evening light behind them)
    s = rear.at(u, 37.5); rear.block(k, 'lit metal', s - 2.3, s + 2.3, 0, 0.18, UP, UP + 2.7, 0x7e878e, 'i'); [rear.sheet(k, 'lamp', s + e - 0.98, s + e + 0.98, UP + 0.15, UP + 2.4, 0xf3cfae, 0.2) for e in (-1.08, 1.08)]
    rear.block(k, 'lit paint', s - 0.6, s + 0.6, 0.0, 0.3, UP + 2.75, UP + 3.6, 0x3e5c86, 'i'); letters(k, rear, s, UP + 2.9, text, 0.55, 0xffffff, 0.32, 'lamp', 0.0, BOLD); H.lamps.append((u, 36.2, UP + 1.6, 3.0))
clock(rear, rear.at(28.0, 37.5), 13.4, 0.95)

# ---------------------------------------------------------------- the passages under the tracks, left and right of the steps
for u, text in ((8.6, 'A'), (46.6, 'B')):
    s = rear.at(u, 37.5); rear.block(k, 'lit slabs', s - 3.4, s + 3.4, 0, 0.5, F0, F0 + 4.2, 0xa9b0b4, 'i'); rear.sheet(k, 'lamp', s - 2.5, s + 2.5, F0, F0 + 3.1, 0x6c7786, 0.52)
    for i in range(6): e = 0.41 * i; h = 0.27 * i; [rear.sheet(k, 'lamp', *sorted((s + g * (2.5 - e), s + g * (2.5 - e - 0.41))), F0 + h * 0.5, F0 + 3.1 - h, mixed(0xd9d2c8, 0x6c7786, i / 6), 0.53) for g in (-1, 1)]; rear.sheet(k, 'lamp', s - 2.5 + e, s + 2.5 - e, F0 + 3.1 - h - 0.27, F0 + 3.1 - h, mixed(0xffedd0, 0x7c8696, i / 6), 0.54); rear.sheet(k, 'lamp', s - 2.5 + e, s + 2.5 - e, F0 + h * 0.5, F0 + h * 0.5 + 0.14, mixed(0xb9b2aa, 0x5c6675, i / 6), 0.54)
    rear.block(k, 'lit paint', s - 0.7, s + 0.7, 0.5, 0.62, F0 + 3.25, F0 + 4.1, 0xe0b04e, 'i'); letters(k, rear, s, F0 + 3.4, text, 0.55, INK, 0.64, 'lit paint', 0.0, BOLD); H.lamps.append((u, 35.6, F0 + 2.6, 3.0)); wall((u - 3.4, 36.9), (u + 3.4, 36.9), (0, -1), F0 + 4)

# ---------------------------------------------------------------- the small shops: a row of kiosks at the east end, one by the board
def kiosk(a, b, n, col, text, kind, h=3.3):
    """A shop in the hall: its lit window and shelf behind a counter, a band with what it sells, an awning of its colour."""
    l = line(a, b, n); L = l.L; l.block(k, 'lit render', 0, L, -2.4, -2.3, F0, F0 + h, dim(col, 0.92), 'b'); [l.block(k, 'lit render', e, e + 0.12, -2.4, 0.2, F0, F0 + h, dim(col, 0.85), 'b') for e in (0, L - 0.12)]; l.block(k, 'lit render', 0, L, -2.4, 0.35, F0 + h - 0.8, F0 + h, col, '')
    letters(k, l, L / 2, F0 + h - 0.62, text, 0.42, INK, 0.38, 'lit paint', 0.0, BOLD); l.block(k, 'lit boards', 0.12, L - 0.12, -0.75, 0.0, F0, F0 + 1.05, 0xc79a6c, 'b'); l.block(k, 'lit render', 0.1, L - 0.1, -0.8, 0.08, F0 + 1.05, F0 + 1.12, 0xffffff, '')
    shelf(k, line(l.p(0, -2.3), l.p(L, -2.3), n), 0.2, L - 0.2, kind, 0.4, 5); m = l.p(L / 2, -1.0); H.lamps += [(*l.p(L * t, -0.9), F0 + h - 1.1, 1.6) for t in (0.25, 0.75)]; post(*m, abs(l.d[0]) * L / 2 + abs(n[0]) * 1.4, abs(l.d[1]) * L / 2 + abs(n[1]) * 1.4, F0 + h)
kiosk((62.8, 14.8), (62.8, 21.6), (-1, 0), ROSE, 'ZIEDI', 'books'); kiosk((62.8, 22.6), (62.8, 29.4), (-1, 0), MINT, 'GRĀMATAS', 'books'); kiosk((62.8, 30.4), (62.8, 37.0), (-1, 0), SKYB, 'KAFIJA', 'books')
kiosk((-1.6, 34.4), (3.4, 34.4), (0, -1), LILAC, 'PRESE', 'books')

# ---------------------------------------------------------------- posts, benches, lamps
for u in (2.0, 14.5, 41.5, 60.0): [column(k, u, v, 0.45, 0xb9c4cf) for v in ((16.2, 27.6) if u != 60.0 else (16.2,))]
for u in np.arange(-2, 60, 6.2): strip(k, (u, 15.0), (u, 36.6), C1 - 0.03, 0.22, 3.0)
for v in (6.0, 12.5, 19.0): strip(k, (-26.5, v), (-7.5, v), C3 - 0.03, 0.18, 2.0)
for u in np.arange(-55.5, -28, 5.4): strip(k, (u, -3.4), (u, 15.5), C2 - 0.03, 0.18, 2.4)
for u in (6.4, 10.2, 45.6, 49.0): bench(k, u, 28.4, (1, 0), 2.6)
for u in (22, 28, 34): bench(k, u, 15.6, (1, 0), 2.6)
for u, v in ((4.4, 15.0), (18.6, 15.0), (43.4, 15.0), (58.6, 28.6), (-25.9, 22.6), (-56.6, -3.0), (-41.6, -3.0), (-9.0, 4.4)): plant(k, u, v, 2.0, 0.45)
L_ = line((-6.6, 3.05), (-27.4, 3.05), (0, 1))                                              # (pictures of the towns the trains go to, along the link)
for i, (c, d) in enumerate(((SKYB, 0x8fb39a), (ROSE, 0x9a86b8), (0xf0d3a4, 0x7fa5b8), (LILAC, 0xc98f80))): s = 3.0 + 4.9 * i; L_.block(k, 'lit metal', s - 1.7, s + 1.7, 0, 0.08, F0 + 1.2, F0 + 3.5, 0xf6f3ee, 'i'); L_.sheet(k, 'lamp', s - 1.55, s + 1.55, F0 + 2.2, F0 + 3.35, dim(c, 0.95), 0.09); L_.sheet(k, 'lamp', s - 1.55, s + 1.55, F0 + 1.35, F0 + 2.2, dim(d, 0.85), 0.09); L_.sheet(k, 'lamp', s + 0.3, s + 0.9, F0 + 2.55, F0 + 3.0, 0xfff0cf, 0.1)
wall((-27.8, 24.0), (-27.8, 16.4), (-1, 0), 13.0)
R_ = line((-27.4, 23.95), (-6.6, 23.95), (0, -1)); [bench(k, u, 23.0, (1, 0), 2.6) for u in (-21, -14)]

# ---------------------------------------------------------------- the ticket hall: windows with their numbers, a desk for asking, the machines
T = line((-28.6, 14.2), (-56.8, 14.2), (0, -1)); T.block(k, 'lit boards', 0, T.L, -2.2, 0.0, F0, F0 + 1.05, 0xb98a63, 'b'); T.block(k, 'lit render', -0.05, T.L + 0.05, -0.5, 0.25, F0 + 1.05, F0 + 1.13, 0xffffff, ''); T.block(k, 'lit render', 0, T.L, -0.6, 0.1, F0 + 2.7, F0 + 3.6, 0x4a6a94, ''); post(-42.7, 15.2, 14.2, 1.15, F0 + 3)
letters(k, T, T.L / 2, F0 + 2.92, 'BIĻETES', 0.5, 0xffffff, 0.12, 'lamp', 0.0, BOLD)
for i in range(10):
    s = 1.4 + 2.82 * i; T.block(k, 'lit render', s - 1.41 - 0.05, s - 1.41 + 0.05, -0.55, 0.05, F0 + 1.1, F0 + 2.7, 0xe9e6df, 'tb'); T.sheet(kit('near'), 'clear', s - 1.35, s + 1.35, F0 + 1.13, F0 + 2.7, 0x7f98a4, 0.0); T.sheet(k, 'lit render', s - 1.35, s + 1.35, F0 + 1.1, F0 + 2.7, (SAND, 0xd9ccd8)[i % 2], -2.2)
    if abs(s - T.L / 2) > 2.2: letters(k, T, s, F0 + 2.98, str(i + 1), 0.36, 0xffe6a8, 0.12, 'lamp', 0.0, BOLD)
    H.lamps.append((*T.p(s, -0.9), F0 + 2.4, 1.4)) if i % 2 == 0 else None
W_ = line((-57.95, 13.0), (-57.95, -4.0), (1, 0))
for i in range(5): s = 2.4 + 1.7 * i; W_.block(k, 'lit metal', s - 0.55, s + 0.55, 0, 0.6, F0, F0 + 1.9, 0x4a6a94, 'ib'); W_.sheet(k, 'lamp', s - 0.36, s + 0.36, F0 + 1.05, F0 + 1.6, 0xcfe4ee, 0.61); W_.block(k, 'lit paint', s - 0.3, s + 0.3, 0.6, 0.66, F0 + 0.55, F0 + 0.75, 0xe0b04e, 'i')
post(-57.6, 7.2, 0.65, 4.2, F0 + 2); clock(W_, 14.0, F0 + 2.6, 0.8)
k.lathe('lit boards', -48.5, 3.4, [(1.6, F0), (1.6, F0 + 1.05)], 0xb98a63, 18, False); k.lathe('lit render', -48.5, 3.4, [(1.75, F0 + 1.05), (1.75, F0 + 1.13), (0.02, F0 + 1.13)], 0xffffff, 18, False); k.lathe('lit metal', -48.5, 3.4, [(0.08, F0 + 1.1), (0.08, F0 + 3.0)], 0x8d959b, 7, False); ring(k, -48.5, 3.4, F0 + 3.1, 0.9, up=C2); post(-48.5, 3.4, 1.7, 1.7, F0 + 1.4)
for v in (0.2, 7.6): bench(k, -42.0, v, (0, 1), 2.6)
# (the hill of the tracks' embankment lies under the map's own house here: lowered below the floors, no further out than the back wall)
H.dig.append((ALL.buffer(2.05, join_style=2).intersection(box(-61, -4.4, 68.2, 38.6)).difference(box(-4, -9, 99, 13.7)), F0 - 0.3)); done(power=0.8)
