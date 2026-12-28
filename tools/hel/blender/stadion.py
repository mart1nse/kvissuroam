"""The Olympic Stadium (Yrjö Lindegren and Toivo Jäntti, 1938; made new with a roof over all its stands in 2020) and its tower, 72.7 m: the plan and the
heights of the stands' rim off the laser scan of 2008, the roof's inner edge, the pitch and the track off the air photo of 2023, the look off street photographs.
One drives in beside the tower, past the main stand's south end, onto the running track.
    <Blender python> tools/hel/blender/stadion.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402

S = Site('stadion', (-950.0, 7958.0), 10.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 81.0, f); F = T.small()        # (u runs south along the pitch, v west to the main stand)
S.house(824, -962, 7960, hide=True, r=200, reach=130)
PL, WOOD, LID, SHADE, SEAT, STEP = 0xf0ede6, 0x6c6650, 0xe6e4df, 0x5c564f, 0xd9d6cf, 0xb9b3aa
W = lambda u, v: (S.o[0] + T.P(u, v)[0], S.o[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v))
FLOOR = 10.14


def look(t, x):
    for (a, p), (b, q) in zip(t, t[1:]):
        if a <= x <= b: return p + (q - p) * (x - a) / (b - a)
    return t[0][1] if x < t[0][0] else t[-1][1]


# ---- the ring: round two middles, how far the rim stands from them by the way it is seen (the scan), each 10 degrees
RN = [(90, 77.0), (105, 76.0), (125, 74.1), (135, 72.3), (145, 70.3), (155, 68.7), (165, 67.6), (175, 66.7), (205, 66.7), (215, 67.4), (225, 69.0), (235, 71.7), (245, 73.0), (255, 74.6), (270, 77.0)]
RS = [(-90, 77.0), (-65, 76.6), (-55, 75.6), (-45, 74.6), (-35, 73.8), (-25, 73.1), (-5, 72.6), (15, 73.4), (25, 74.7), (35, 75.5), (45, 76.7), (55, 77.9), (75, 79.2)]
at = lambda c, r, a: (c + r * math.cos(math.radians(a)), -5 + r * math.sin(math.radians(a)))
RIM = [at(-54, look(RN, a), a) for a in [98 + (270 - 98) * i / 35 for i in range(36)]] + [(-54 + 106 * i / 17, -82.0) for i in range(1, 17)] + [at(52, look(RS, a), a) for a in [-90 + (69 + 90) * i / 33 for i in range(34)]]
L = [0.0]
for p, q in zip(RIM, RIM[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
N = len(RIM)


def inward(i):
    a, b = RIM[max(0, i - 1)], RIM[min(N - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
    m = (max(-54, min(52, RIM[i][0])) - RIM[i][0], -5 - RIM[i][1]); return n if n[0] * m[0] + n[1] * m[1] > 0 else (-n[0], -n[1])


IN = [inward(i) for i in range(N)]
# (its two ends: cut as the roof's are, a little towards the main stand)
IN[0] = (0.12, -0.9928); IN[-1] = (-0.51, -0.86)
for i, w in ((1, 0.6), (2, 0.3), (N - 2, 0.6), (N - 3, 0.3)):
    e = IN[0] if i < 9 else IN[-1]; a = (IN[i][0] * (1 - w) + e[0] * w, IN[i][1] * (1 - w) + e[1] * w); l = math.hypot(*a); IN[i] = (a[0] / l, a[1] / l)
east = [max(0.0, -(RIM[i][1] + 5) / 77) for i in range(N)]
H = [26.9 - 0.056 * RIM[i][1] for i in range(N)]                                              # (the rim, 23 m in the west and 31.5 in the east)
gr = [G(RIM[i][0] - IN[i][0] * 1.5, RIM[i][1] - IN[i][1] * 1.5) for i in range(N)]
gr = [sum(gr[max(0, i - 3):i + 4]) / len(gr[max(0, i - 3):i + 4]) for i in range(N)]
foot = [min(H[i] - 5.0, gr[i] + 5.9) for i in range(N)]                                       # (where the wooden band begins)
deep = [35.0 + 7 * east[i] for i in range(N)]                                                # (from the rim to the first row)
if deep[0]: deep[0] = deep[-1] = 25.0; deep[1] = deep[-2] = 28.0; deep[2] = deep[-3] = 32.0
lid = [min(deep[i] - 2.0, 33.0 + 8 * east[i]) for i in range(N)]
P = lambda i, d: (RIM[i][0] + IN[i][0] * d, RIM[i][1] + IN[i][1] * d)
out3 = lambda i, y=0.0: (-(IN[i][0] + IN[i + 1][0]) / 2, -(IN[i][1] + IN[i + 1][1]) / 2, y)
in3 = lambda i, y=0.0: tuple(-q for q in out3(i)[:2]) + (y,)


def strip(t, part, i, d0, y0, d1, y1, col, out):
    """A face between two stations: d how far in from the rim, y the height; both as functions of the station."""
    t.face(part, [(*P(i, d0(i)), y0(i)), (*P(i + 1, d0(i + 1)), y0(i + 1)), (*P(i + 1, d1(i + 1)), y1(i + 1)), (*P(i, d1(i)), y1(i))], col, out)


c_ = lambda x: (lambda i: x)
TOP = [H[i] + 2.7 for i in range(N)]; ROWS = 13; FIRST = 11.5
for i in range(N - 1):
    tone = 1.0 + 0.03 * math.sin(i * 1.9)
    # the white frame below: a dark wall set back, its floor slab, and the wooden band over it
    strip(T, 'plaster', i, c_(3.4), lambda j: gr[j] - 1.0, c_(3.4), lambda j: foot[j], SHADE, out3(i)); strip(T, 'plaster', i, c_(0.0), lambda j: foot[j], c_(3.4), lambda j: foot[j], dim(PL, 0.8), (0, 0, -1))
    strip(T, 'plaster', i, c_(-0.15), lambda j: foot[j] - 0.75, c_(-0.15), lambda j: foot[j], PL, out3(i)); strip(T, 'plaster', i, c_(-0.15), lambda j: foot[j], c_(0.0), lambda j: foot[j], PL, (0, 0, 1))
    strip(T, 'plaster', i, c_(-0.15), lambda j: foot[j] - 0.75, c_(0.5), lambda j: foot[j] - 0.75, dim(PL, 0.8), (0, 0, -1))
    if gr[i] + 3.6 < foot[i] - 1: strip(T, 'plaster', i, c_(0.1), lambda j: gr[j] + 2.75, c_(0.1), lambda j: gr[j] + 3.2, PL, out3(i)); strip(T, 'plaster', i, c_(0.1), lambda j: gr[j] + 3.2, c_(3.4), lambda j: gr[j] + 3.2, dim(PL, 0.9), (0, 0, 1))
    mid = [foot[j] + (TOP[j] - foot[j]) * 0.5 for j in range(N)]
    strip(T, 'wood', i, c_(0.05), lambda j: foot[j], c_(0.05), lambda j: mid[j], dim(WOOD, tone * 0.96), out3(i)); strip(T, 'wood', i, c_(0.05), lambda j: mid[j], c_(0.05), lambda j: TOP[j], dim(WOOD, tone), out3(i))
    strip(T, 'paint', i, c_(0.0), lambda j: TOP[j], c_(1.2), lambda j: TOP[j] + 0.05, dim(LID, 0.9), (0, 0, 1))
    # the roof: thin at its inner edge, which stands a little higher
    a = lambda j: 1.2 + (lid[j] - 1.2) * 0.5; ya = lambda j: TOP[j] + 0.75; ye = lambda j: TOP[j] + 1.3
    strip(T, 'paint', i, c_(1.2), lambda j: TOP[j] + 0.05, a, ya, dim(LID, 0.985 + 0.015 * (i % 2)), (0, 0, 1)); strip(T, 'paint', i, a, ya, lambda j: lid[j], ye, dim(LID, 0.985 + 0.015 * (i % 2)), (0, 0, 1))
    strip(T, 'paint', i, lambda j: lid[j], lambda j: ye(j) - 0.55, lambda j: lid[j], ye, PL, in3(i)); u_ = 0xcdb9a0
    strip(T, 'wood', i, c_(1.2), lambda j: TOP[j] - 1.5, a, lambda j: ya(j) - 1.1, u_, (0, 0, -1)); strip(T, 'wood', i, a, lambda j: ya(j) - 1.1, lambda j: lid[j], lambda j: ye(j) - 0.55, dim(u_, 0.95), (0, 0, -1))
    # behind the last row, and the rows themselves
    strip(T, 'plaster', i, c_(1.2), lambda j: H[j] - 0.6, c_(1.2), lambda j: TOP[j] - 1.5, dim(PL, 0.92), in3(i))
    for r in range(ROWS):
        d0, d1 = (lambda j, q=r: 1.2 + 3.2 * (q > 0) + (deep[j] - 4.4) * q / ROWS), (lambda j, q=r: 4.4 + (deep[j] - 4.4) * (q + 1) / ROWS); y = lambda j, q=r: H[j] - 0.6 - (H[j] - 0.6 - FIRST) * q / ROWS; y1 = lambda j, q=r: y(j, q + 1)
        strip(T, 'plaster', i, d0, y, d1, y, STEP, (0, 0, 1)); strip(T, 'paint', i, d1, y1, d1, y, SEAT if (i // 4 + r // 5) % 3 else 0xb9a48c, in3(i))
    strip(T, 'plaster', i, lambda j: deep[j], c_(FLOOR - 0.4), lambda j: deep[j], c_(FIRST), dim(PL, 0.95), in3(i))
for i in range(N):                                                                            # (the frame's posts, the roof's, and the flags round the rim)
    if i % 1 == 0 and i < N:
        a = P(i, 0.35); d = IN[i]; q = lambda s, w: (a[0] - d[1] * s - d[0] * w, a[1] + d[0] * s - d[1] * w); w = 0.36
        for s0, w0, s1, w1, o in ((-w, 0.45, w, 0.45, (-d[0], -d[1], 0)), (-w, -0.45, -w, 0.45, (d[1], -d[0], 0)), (w, -0.45, w, 0.45, (-d[1], d[0], 0))):
            T.face('plaster', [(*q(s0, w0), gr[i] - 0.8), (*q(s1, w1), gr[i] - 0.8), (*q(s1, w1), foot[i] - 0.7), (*q(s0, w0), foot[i] - 0.7)], PL, o)
    if i % 2 == 0 and 2 < i < N - 3:
        p = P(i, 9.0); T.lathe('paint', *p, [(0.2, H[i] - 6.5), (0.2, TOP[i] - 0.7)], PL, 6, False)
FLAGS = [(0xf2f0ea, 0x4a6fb0), (0x4a76b8, 0xf0ce5a), (0xf2f0ea, 0xc85a5a), (0x5f86c0, 0x3a3a40), (0xc85a5a, 0xf2f0ea), (0x5a9a72, 0xf2f0ea), (0xf0ce5a, 0xc85a5a), (0xf2f0ea, 0x5a9a72)]
for m in range(int(L[-1] / 5.2)):
    s = 3.0 + m * 5.2; i = max(j for j in range(N - 1) if L[j] <= s); t = (s - L[i]) / (L[i + 1] - L[i]); p, q = P(i, 0.6), P(i + 1, 0.6); x = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); y = TOP[i] + (TOP[i + 1] - TOP[i]) * t
    T.lathe('paint', *x, [(0.055, y), (0.035, y + 5.4)], PL, 4, False); a, b = FLAGS[(m * 5 + m // 7) % len(FLAGS)]; w = lambda e: (x[0] + 0.05 + 1.6 * e, x[1] + 0.35 * e + 0.12 * math.sin(e * 5 + m))
    for e0, e1 in ((0, 0.35), (0.35, 0.68), (0.68, 1.0)):
        for y0, y1, c in ((4.25, 4.6, a), (4.6, 4.95, b), (4.95, 5.3, a)):
            for o in (1, -1): T.face('sheet', [(*w(e0), y + y0 - 0.1 * e0), (*w(e1), y + y0 - 0.1 * e1), (*w(e1), y + y1 - 0.1 * e1), (*w(e0), y + y1 - 0.1 * e0)], dim(c, 1.0 if o > 0 else 0.94), (0.2 * o, -o, 0))
for i, sg in ((0, 1), (N - 1, -1)):                                                           # (the stands' two ends: plastered walls under the roof's)
    d = IN[i]; o = (-sg * d[1], sg * d[0], 0); o = o if (o[0] > 0) == (i == 0) else (-o[0], -o[1], 0)
    pts = [(*P(i, 0.0), gr[i] - 1), (*P(i, deep[i]), FLOOR - 0.6), (*P(i, deep[i]), FIRST), (*P(i, 4.4), H[i] - 0.6), (*P(i, 0.0), TOP[i])]
    for t in range(1, len(pts) - 1): T.face('plaster', [pts[0], pts[t], pts[t + 1]], PL, o)
    r = [(*P(i, 0.0), TOP[i] - 1.6), (*P(i, lid[i]), TOP[i] + 0.75), (*P(i, lid[i]), TOP[i] + 1.3), (*P(i, 0.0), TOP[i] + 0.05)]; T.face('paint', r, PL, o); T.face('paint', r, dim(PL, 0.9), (-o[0], -o[1], 0))
S.wall(*[W(*P(i, 0.0)) for i in range(N)][::1], top=30.0, both=True)
S.wall(*[W(*P(i, deep[i] + 0.1)) for i in range(N)], top=FIRST, both=True)
for i in (0, N - 1): S.wall(W(*P(i, 0.0)), W(*P(i, deep[i])), top=20.0, both=True)

# ---- the main stand: 104 m long, white over two rows of windows and a dark planted wall
U0, U1, V0, V1, RT = -50.0, 54.0, 51.5, 73.0, 27.5
T.box('plaster', U0, U1, V1 - 0.5, V1, 19.0, RT + 0.35, PL, 'bn'); T.face('plaster', [(U0, V1 - 0.5, 19.0), (U1, V1 - 0.5, 19.0), (U1, V1, 19.0), (U0, V1, 19.0)], dim(PL, 0.8), (0, 0, -1))
for u0, u1 in [(U0 + 13 * i, U0 + 13 * (i + 1)) for i in range(8)]:
    for y0, y1 in ((13.1, 15.8), (16.3, 19.0)): T.face('glass', [(u0, V1 - 0.45, y0), (u1, V1 - 0.45, y0), (u1, V1 - 0.45, y1), (u0, V1 - 0.45, y1)], 0x44535c, (0, 1, 0))
T.box('plaster', U0, U1, V1 - 0.5, V1 + 0.02, 15.8, 16.3, PL, ''); T.box('plaster', U0, U1, V1 - 0.5, V1 + 0.9, 12.85, 13.1, PL, '')
for i in range(33):
    u = U0 + 0.4 + (U1 - U0 - 0.8) * i / 32; T.box('plaster', u - 0.4, u + 0.4, V1 - 0.45, V1, 13.1, 19.0, PL, 'btn')
    if i < 32:
        m = u + (U1 - U0 - 0.8) / 64
        for y0, y1 in ((13.1, 15.8), (16.3, 19.0)): F.box('metal', m - 0.04, m + 0.04, V1 - 0.45, V1 - 0.38, y0, y1, 0xe6e4df, 'btn'); F.box('metal', u + 0.4, u + 2.9, V1 - 0.45, V1 - 0.38, y0 + 0.85, y0 + 0.92, 0xe6e4df, 'btnew')
for i in range(26):                                                                            # (the planted wall: slats before a dark one, green in them)
    u0, u1 = U0 + 4 * i, U0 + 4 * (i + 1); g = min(G(u0, V1 + 1.4), G(u1, V1 + 1.4)); T.face('plaster', [(u0, V1 + 0.6, g - 0.6), (u1, V1 + 0.6, g - 0.6), (u1, V1 + 0.6, 12.9), (u0, V1 + 0.6, 12.9)], 0x4c4a47, (0, 1, 0)); y = 12.35
    while y > g + 0.25: T.box('wood', u0, u1, V1 + 0.6, V1 + 0.85, y, y + 0.26, dim(0x8a8378, 0.95 + 0.08 * ((i * 3 + int(y * 7)) % 5) / 4), 'nb' + ('w' if i else '') + ('e' if i < 25 else '')); y -= 0.52
T.box('plaster', U0, U1, V0, V1, RT - 0.7, RT, 0x65646a, 'bs'); T.face('plaster', [(U0, V0, RT - 0.7), (U1, V0, RT - 0.7), (U1, V1, RT - 0.7), (U0, V1, RT - 0.7)], dim(PL, 0.9), (0, 0, -1))
T.box('plaster', U0, U1, V0 - 0.02, V0 + 0.3, RT - 0.75, RT + 0.1, PL, 'b')
for u0, u1, v0, v1 in ((-36, -26, 64, 69), (-2, 8, 63, 68), (28, 36, 64, 69)): T.box('plaster', u0, u1, v0, v1, RT, RT + 1.6, 0x8d8c8c)
for u, sg in ((U0, -1), (U1, 1)):
    for q in ([(u, V1, 8.8), (u, V1, RT), (u, 60.0, RT), (u, 45.0, FLOOR - 0.4)], [(u, 60.0, RT), (u, V0, RT), (u, V0, RT - 0.7), (u, 58.5, RT - 0.7)]): T.face('plaster', q, PL, (sg, 0, 0))
n = 14
for r in range(n):
    v, y = 70.0 - (70.0 - 45.0) * r / n, 22.5 - (22.5 - FIRST) * r / n; w, z = 25.0 / n, (22.5 - FIRST) / n
    for q in range(8):
        a, b = U0 + 13 * q, U0 + 13 * (q + 1); T.face('plaster', [(a, v, y), (b, v, y), (b, v - w, y), (a, v - w, y)], STEP, (0, 0, 1)); T.face('paint', [(a, v - w, y - z), (b, v - w, y - z), (b, v - w, y), (a, v - w, y)], SEAT if (q + r // 5) % 3 else 0xb9a48c, (0, -1, 0))
T.face('plaster', [(U0, 45.0, FLOOR - 0.4), (U1, 45.0, FLOOR - 0.4), (U1, 45.0, FIRST), (U0, 45.0, FIRST)], dim(PL, 0.95), (0, -1, 0))
T.face('glass', [(U0, 70.0, 22.5), (U1, 70.0, 22.5), (U1, 70.0, RT - 0.7), (U0, 70.0, RT - 0.7)], 0x4a565e, (0, -1, 0))
for i in range(9): T.lathe('paint', U0 + 4 + (U1 - U0 - 8) * i / 8, 58.0, [(0.22, 17.2), (0.22, RT - 0.7)], PL, 8, False)
S.wall(W(U1, 45), W(U0, 45), top=FIRST, both=True); S.wall(W(U0, V1 + 0.6), W(U1, V1 + 0.6), W(U1, 45), top=RT, both=True); S.wall(W(U0, 45), W(U0, V1), top=RT, both=True)
# (the glass link over the way in to the north stand, and what stands between the main stand and the tower)
T.box('glass', -63.0, U0, 60.0, 61.0, 11.0, 22.0, 0x7f96a2, 'b'); T.box('plaster', -63.0, U0, 57.0, 72.0, 22.0, 22.6, PL, ''); S.wall(W(-66, 60.5), W(U0, 60.5), top=22.0, both=True)
T.box('plaster', U1, 60.0, 62.0, 76.0, 8.5, 18.4, PL, 'bw'); T.box('glass', U1 + 0.8, 59.2, 75.95, 76.06, 13.4, 16.8, 0x44535c, 'bn'); S.wall(W(U1, 76), W(60, 76), W(60, 62), W(U1, 62), top=18.4, both=True)

# ---- the tower: a white slab with an open landing of its stairs on every floor towards the street
a0, a1, b0, b1, TT = 57.6, 65.1, 75.7, 80.3, 82.7; g = min(G(a0, b1), G(a1, b1)) - 0.8
for i in range(7):
    y0, y1 = g + (79.4 - g) * i / 7, g + (79.4 - g) * (i + 1) / 7; T.box('plaster', a0, a1, b0, b1 - 1.5, y0, y1, dim(PL, 0.99 + 0.01 * (i % 2)), 'bt' + 's')
    T.box('plaster', a0, a0 + 4.6, b1 - 1.5, b1, y0, y1, PL, 'btn')
    T.face('plaster', [(a0 + 4.6, b1 - 1.5, y0), (a1, b1 - 1.5, y0), (a1, b1 - 1.5, y1), (a0 + 4.6, b1 - 1.5, y1)], 0x8b8882, (0, 1, 0))
for i in range(23):                                                                            # (the landings, their parapets)
    y = 12.6 + 2.93 * i; T.box('plaster', a0 + 4.6, a1 + 0.35, b1 - 1.5, b1 + 0.35, y, y + 1.25, PL, 'nw')
T.box('plaster', a0 - 0.0, a1, b0, b1, 79.4, 80.6, PL, 'b'); T.box('plaster', a0 + 0.9, a1 - 0.9, b0 + 0.7, b1 - 0.7, 80.6, 82.0, 0x77736d, 'bt'); T.box('plaster', a0 + 0.2, a1 - 0.2, b0 + 0.2, b1 - 0.2, 82.0, TT, PL, '')
for i in range(5): T.box('plaster', a0 + 0.3 + 1.6 * i, a0 + 0.7 + 1.6 * i, b1 - 0.55, b1 - 0.25, 80.6, 82.0, PL, 'bt'); T.box('plaster', a0 + 0.3 + 1.6 * i, a0 + 0.7 + 1.6 * i, b0 + 0.25, b0 + 0.55, 80.6, 82.0, PL, 'bt')
T.lathe('paint', (a0 + a1) / 2, (b0 + b1) / 2, [(0.16, TT), (0.09, TT + 6.5)], PL, 6); T.box('plaster', a0 - 0.5, a1 + 0.5, b0, b1 + 0.6, g - 1, 10.2, 0xb8b2a8)
for i in range(9): y = 17 + 7 * i; F.box('glass', a0 - 0.03, a0 + 0.1, b0 + 1.6, b0 + 2.2, y, y + 2.6, 0x44535c, 'eb')
S.wall(W(a0, b0), W(a0, b1), W(a1, b1), W(a1, b0), W(a0, b0), top=TT, both=True)

# ---- the houses at the north-west corner
for u0, u1, v0, v1, y1, c in ((-104.0, -63.0, 84.0, 111.0, 20.8, PL), (-63.0, U0, 73.0, 110.0, 18.4, PL)):
    g = min(G(u, v) for u in (u0, u1) for v in (v0, v1)) - 0.8; T.box('plaster', u0, u1, v0, v1, g, y1, c, 'bt'); T.box('plaster', u0 + 0.4, u1 - 0.4, v0 + 0.4, v1 - 0.4, y1 - 0.4, y1 - 0.3, 0x5e5d62, 'bnsew')
    for a, b, o in (((u0, v0), (u1, v0), (0, -1, 0)), ((u0, v1), (u1, v1), (0, 1, 0)), ((u0, v0), (u0, v1), (-1, 0, 0)), ((u1, v0), (u1, v1), (1, 0, 0))):
        T.face('plaster', [(*a, y1 - 0.4), (*b, y1 - 0.4), (*b, y1), (*a, y1)], c, (-o[0], -o[1], 0)); l = math.hypot(b[0] - a[0], b[1] - a[1]); m = max(1, int(l / 3.4)); q = lambda s, e: (a[0] + (b[0] - a[0]) * s / l + o[0] * e, a[1] + (b[1] - a[1]) * s / l + o[1] * e)
        for i in range(m):
            s = l * (i + 0.5) / m; T.face('glass', [(*q(s - 1.35, 0.03), y1 - 3.6), (*q(s + 1.35, 0.03), y1 - 3.6), (*q(s + 1.35, 0.03), y1 - 1.6), (*q(s - 1.35, 0.03), y1 - 1.6)], 0x44535c, o)
    S.wall(W(u0, v0), W(u0, v1), W(u1, v1), W(u1, v0), W(u0, v0), top=y1, both=True)

# ---- the field: the running track, the pitch, their lines
RED, GREEN, LINE = 0xb3645a, 0x82ab62, 0xf4f1ea; from shapely.geometry import LineString, Polygon, box as sbox; from shapely.ops import triangulate, unary_union  # noqa: E402
field = Polygon([P(i, deep[i] + 0.05) for i in range(N)] + [(66.5, 47.5), (60.0, 44.9), (54.0, 44.9), (-50.0, 44.9), (-60.0, 47.0)]).buffer(0); pitch = sbox(-56.0, -32.0, 54.0, 44.0)
gate = Polygon([(54.0, 44.8), (54.0, 62.0), (60.0, 62.0), (60.0, 70.0), (76.0, 66.5), (66.4, 47.4)])


def lay(part, poly, y, col, t=T):
    for q in getattr(poly, 'geoms', [poly]):
        if q.is_empty or q.geom_type != 'Polygon': continue
        for a in triangulate(q):
            if q.contains(a.representative_point()): t.face(part, [(x, z, y) for x, z in list(a.exterior.coords)[:3]], col, (0, 0, 1))


oval = lambda r: LineString([(-42.2, 6.0), (42.2, 6.0)]).buffer(r, 20)
for i in range(11):                                                                            # (in squares, or the shade at a corner is drawn out over the whole pitch)
    for j in range(8): lay('paint', sbox(-56.0 + 10 * i, -32.0 + 9.5 * j, -46.0 + 10 * i, -22.5 + 9.5 * j).intersection(field), FLOOR + 0.012, dim(GREEN, 1.0 if i % 2 else 0.91))
for i in range(22):
    for j in range(16): a = sbox(-132.0 + 12 * i, -96 + 12 * j, -120.0 + 12 * i, -84 + 12 * j); lay('paint', field.difference(pitch).intersection(a), FLOOR, dim(RED, 1.0 + 0.01 * ((i + j) % 2)))
lay('slabs', gate, FLOOR - 0.01, 0xc9c2b8)
for i in range(9):
    o = oval(36.5 + 1.22 * i); ring = o.boundary.buffer(0.045).intersection(field).difference(pitch.buffer(-0.1))
    c = list(o.exterior.coords)
    for (x0, z0), (x1, z1) in zip(c, c[1:]):
        m = ((x0 + x1) / 2, (z0 + z1) / 2); l = math.hypot(x1 - x0, z1 - z0)
        if l < 0.01 or pitch.contains(LineString([(x0, z0), (x1, z1)])) or not field.contains(LineString([(x0, z0), (x1, z1)])): continue
        n_ = (-(z1 - z0) / l * 0.045, (x1 - x0) / l * 0.045); e = max(1, round(l / 12))
        for j in range(e):
            A, B = (x0 + (x1 - x0) * j / e, z0 + (z1 - z0) * j / e), (x0 + (x1 - x0) * (j + 1) / e, z0 + (z1 - z0) * (j + 1) / e)
            F.face('paint', [(A[0] - n_[0], A[1] - n_[1], FLOOR + 0.03), (B[0] - n_[0], B[1] - n_[1], FLOOR + 0.03), (B[0] + n_[0], B[1] + n_[1], FLOOR + 0.03), (A[0] + n_[0], A[1] + n_[1], FLOOR + 0.03)], LINE, (0, 0, 1))
MU, MV = -1.0, 6.0; LN = lambda u0, v0, u1, v1: lay('paint', sbox(min(u0, u1) - 0.06, min(v0, v1) - 0.06, max(u0, u1) + 0.06, max(v0, v1) + 0.06), FLOOR + 0.035, LINE, F)
for s in (-1, 1):
    LN(MU - 52.5, MV + 34 * s, MU + 52.5, MV + 34 * s); e = MU + 52.5 * s; LN(e, MV - 34, e, MV + 34)
    for d, w in ((16.5, 20.15), (5.5, 9.16)): LN(e, MV - w, e - d * s, MV - w); LN(e, MV + w, e - d * s, MV + w); LN(e - d * s, MV - w, e - d * s, MV + w)
    for v in (-3.66, 3.66): F.lathe('paint', e, MV + v, [(0.06, FLOOR), (0.06, FLOOR + 2.44)], LINE, 6)
    F.bar('paint', (e, MV - 3.66, FLOOR + 2.44), (e, MV + 3.66, FLOOR + 2.44), 0.12, 0.12, LINE)
LN(MU, MV - 34, MU, MV + 34)
for i in range(32):
    a, b = 2 * math.pi * i / 32, 2 * math.pi * (i + 1) / 32; F.face('paint', [(MU + r * math.cos(t), MV + r * math.sin(t), FLOOR + 0.035) for r, t in ((9.09, a), (9.21, a), (9.21, b), (9.09, b))], LINE, (0, 0, 1))
S.free(*W(67.0, 56.5), 81.0, 13.0, 16.5)                                                          # (the map's own round of walls crosses the way in)
S.slab([W(*p) for p in list(unary_union([field.buffer(0.3), gate.buffer(0.2)]).simplify(0.4).exterior.coords)[:-1]], FLOOR)
# (its roofs, for a car that jumps off the tower's deck and does not reach the pitch: src/world/hel/stadiontower.js)
S.slab([W(U0, V0), W(U1, V0), W(U1, V1), W(U0, V1)], RT)
for i in range(N - 1): p, q, e = W(*P(i, 0.0)), W(*P(i + 1, 0.0)), W(*P(i, lid[i])); S.slab([p, q, W(*P(i + 1, lid[i + 1])), e], [(*p, TOP[i]), (*q, TOP[i + 1]), (*e, TOP[i] + 1.3)])
S.clear(*[W(*P(i, -4.0)) for i in range(0, N, 2)], W(82, 72), W(68, 84), W(54, 80), W(-50, 80), W(-64, 76))
k.shade(2.5, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
