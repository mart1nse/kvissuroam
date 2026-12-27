"""Oodi, the central library (ALA Architects, 2018): a wave of spruce boards that rises off the square over the doors, a terrace on it, a glass floor over that and
a white roof like a cloud. Its outline off the map and the air photo of 2023, the heights by street photographs. Its doors stand open (27 Dec 2026; two to the square, one at each end, one to the street in the east): in_oodi.py is what is inside, oodishape.py the lines both share, by the
architects' own plan: the glass stands drawn in under the wave, round a porch, and one drives in under the boards.
    <Blender python> tools/hel/blender/oodi.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import skin  # noqa: E402
from oodishape import CLEAR_E, CLEAR_N, CLEAR_S, DOORW, E, END, FL, GLASS as LINE, HEAD, LOW, N, UW, V0, WEST, glass_u, soft, south, st, under  # noqa: E402

O = (-400.0, 9455.0); S = Site('oodi', O, 3.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small()        # (u east, v south)
S.house(310, -396, 9455, hide=True, r=130, reach=80)
OAK, WHITE, GLASS, DARK = 0xe2a769, 0xf4f3ef, 0xc3d2d6, 0x3a3c40
wall_u = lambda t: -11.6 - 1.0 * t                                                             # (the glass floor's west wall)
edge = lambda t: soft(t, [(0, -11.7), (0.2, -15.0), (0.45, -21.5), (0.62, -24.6), (0.7, -24.4), (0.8, -21.8), (1.0, -13.2)])        # (the terrace's edge, over the square)
low_u = lambda t: soft(t, [(0, -11.4), (0.3, -12.4), (0.55, -11.0), (0.8, -12.0), (1.0, -12.6)])
low_y = lambda t: soft(t, LOW)               # (its foot: on the ground towards both ends, high over the doors)
deck = lambda t: soft(t, [(0, 17.6), (0.25, 17.0), (0.55, 16.4), (0.8, 17.6), (1.0, 19.4)])
roof = lambda t: soft(t, [(0, 28.6), (0.22, 25.2), (0.45, 23.6), (0.66, 25.0), (0.86, 28.2), (1.0, 30.4)])
P = lambda i, u, y: (u, st(i, u), y)
BAY = 12
EAST, SOUTH, NORTH = {46: HEAD, 47: HEAD}, {6: HEAD}, {6: HEAD}                                  # (the stations, or the ends' bays, that stand open up to that height)


def wave(i, q):
    """The skin of boards: station i, q of its BAY courses up; it leans out from its foot to the terrace's edge."""
    t, e = i / N, q / BAY; return P(i, low_u(t) + (edge(t) - low_u(t)) * math.sin(e ** 0.8 * math.pi / 2), low_y(t) + (deck(t) + 0.5 - low_y(t)) * e)


louvre = lambda i, j: j in (6, 7) and 0.12 < i / N < 0.93                                      # (a dark band of louvres through it)
skin(T, 'wood', [[wave(i, q) for q in range(BAY + 1)] for i in range(N + 1)], lambda i, j: 0x5a4632 if louvre(i, j) else dim(OAK, 0.985 + 0.03 * ((i * 5 + j * 3) % 4) / 3), (-1, 0, -0.3))
for i in range(N):
    a, b = i / N, (i + 1) / N
    if louvre(i, 6):
        for m in range(5): e = i + (m + 0.5) / 5; p, q = wave(e, 6), wave(e, 8); F.bar('wood', (p[0] - 0.05, p[1], p[2]), (q[0] - 0.05, q[1], q[2]), 0.09, 0.22, OAK, 'az')
    T.face('wood', [P(i, low_u(a), low_y(a)), P(i + 1, low_u(b), low_y(b)), P(i + 1, -9.6, low_y(b) + 0.2), P(i, -9.6, low_y(a) + 0.2)], dim(OAK, 0.92), (0, 0, -1))      # (its underside, a ceiling over the doors)
    va, vb = st(i, UW), st(i + 1, UW); ga, gb = glass_u(va), glass_u(vb)                       # (and on in to the glass, or down to the ground where the wave stands on it)
    for q in range(6):
        c, d = q / 6, (q + 1) / 6; X = [(UW + (ga - UW) * c, va), (UW + (gb - UW) * c, vb), (UW + (gb - UW) * d, vb), (UW + (ga - UW) * d, va)]; T.face('wood', [(*x, under(*x)) for x in X], dim(OAK, 0.92), (0, 0, -1))
    # the terrace, its glass rail, the glass floor and the roof's white edge
    T.face('plaster', [P(i, edge(a), deck(a) + 0.5), P(i + 1, edge(b), deck(b) + 0.5), P(i + 1, wall_u(b), deck(b) + 0.4), P(i, wall_u(a), deck(a) + 0.4)], 0xc9b79c, (0, 0, 1))
    for o in (1, -1): F.face('glass', [P(i, edge(a) + 0.15, deck(a) + 0.5), P(i + 1, edge(b) + 0.15, deck(b) + 0.5), P(i + 1, edge(b) + 0.15, deck(b) + 1.6), P(i, edge(a) + 0.15, deck(a) + 1.6)], 0xb9ccd2, (-o, 0, 0))
    T.face('glass', [P(i, wall_u(a), deck(a) + 0.4), P(i + 1, wall_u(b), deck(b) + 0.4), P(i + 1, wall_u(b), roof(b) - 0.9), P(i, wall_u(a), roof(a) - 0.9)], dim(GLASS, 0.97 + 0.03 * (i % 2)), (-1, 0, 0))
    T.face('glass', [P(i, E(st(i, 22)), 14.6), P(i + 1, E(st(i + 1, 22)), 14.6), P(i + 1, E(st(i + 1, 22)), roof(b) - 0.9), P(i, E(st(i, 22)), roof(a) - 0.9)], dim(GLASS, 0.97 + 0.03 * (i % 2)), (1, 0, 0))
    T.face('wood', [P(i, E(st(i, 22)), 7.6), P(i + 1, E(st(i + 1, 22)), 7.6), P(i + 1, E(st(i + 1, 22)), 14.6), P(i, E(st(i, 22)), 14.6)], dim(OAK, 0.93 + 0.02 * (i % 3)), (1, 0, 0))
    g = EAST.get(i, 2.6)
    if not any(a_ <= i < b_ for a_, b_ in CLEAR_E): T.face('glass', [P(i, E(st(i, 22)), g), P(i + 1, E(st(i + 1, 22)), g), P(i + 1, E(st(i + 1, 22)), 7.6), P(i, E(st(i, 22)), 7.6)], 0x4a5a62, (1, 0, 0))
    for u, o in ((wall_u, -1), (lambda t: E(st(round(t * N), 22)), 1)):
        T.bar('paint', P(i, u(a) + 0.04 * o, (deck(a) + 0.4) if o < 0 else 14.6), P(i, u(a) + 0.04 * o, roof(a) - 0.9), 0.09, 0.1, WHITE, 'az')
        T.face('paint', [P(i, u(a) + 0.5 * o, roof(a) - 1.1), P(i + 1, u(b) + 0.5 * o, roof(b) - 1.1), P(i + 1, u(b) + 0.5 * o, roof(b)), P(i, u(a) + 0.5 * o, roof(a))], WHITE, (o, 0, 0)); T.face('paint', [P(i, u(a) + 0.5 * o, roof(a) - 1.1), P(i + 1, u(b) + 0.5 * o, roof(b) - 1.1), P(i + 1, u(b), roof(b) - 0.9), P(i, u(a), roof(a) - 0.9)], WHITE, (0, 0, -1))
    F.bar('paint', P(i, E(st(i, 22)) + 0.05, g if i in EAST and i - 1 in EAST else 2.8), P(i, E(st(i, 22)) + 0.05, 7.6), 0.1, 0.14, 0x2f3236, 'az'); F.bar('paint', P(i, E(st(i, 22)) + 0.05, g), P(i + 1, E(st(i + 1, 22)) + 0.05, g), 0.16, 0.14, 0x2f3236) if i in EAST else None
    us = [wall_u(a) - 0.5, -3, 6, 15, 23.5]                                                    # (the roof: a little up in its middle)
    for u0, u1 in zip(us, us[1:]):
        up = lambda u: 0.55 * math.sin(math.pi * (u + 12) / 35.5); T.face('paint', [P(i, u0, roof(a) + up(u0)), P(i + 1, u0, roof(b) + up(u0)), P(i + 1, u1, roof(b) + up(u1)), P(i, u1, roof(a) + up(u1))], dim(WHITE, 0.99 + 0.01 * (i % 2)), (0, 0, 1))
for t, i, sg in ((0.0, 0, -1), (1.0, N, 1)):                                                   # (the two ends)
    y = lambda u, w: P(i, u, w); o = (0, -1, 0) if sg < 0 else (0.38, 0.92, 0); us = [low_u(t) + (E(st(i, 22)) - low_u(t)) * q / 8 for q in range(9)]
    for q in range(8):
        a, b = us[q], us[q + 1]; T.face('glass', [y(a, deck(t) + 0.4), y(b, deck(t) + 0.4), y(b, roof(t) - 0.9), y(a, roof(t) - 0.9)], dim(GLASS, 0.97 + 0.03 * (q % 2)), o)
        T.face('paint', [y(a, roof(t) - 0.9), y(b, roof(t) - 0.9), y(b, roof(t) + 0.1), y(a, roof(t) + 0.1)], WHITE, o); T.bar('paint', y(a, deck(t) + 0.4), y(a, roof(t) - 0.9), 0.1, 0.1, WHITE, 'az')
        if sg < 0: g = NORTH.get(q, 2.6); T.face('plaster', [y(a, 8.9), y(b, 8.9), y(b, deck(t) + 0.4), y(a, deck(t) + 0.4)], DARK, o); e_ = min(b, CLEAR_N[0]) if b < CLEAR_N[1] + 0.1 else b; T.face('glass', [y(a, g), y(e_, g), y(e_, 8.0), y(a, 8.0)], 0x4a5a62, o) if e_ > a else None; T.face('paint', [y(a, 8.0), y(b, 8.0), y(b, 8.9), y(a, 8.9)], 0xb9b6ae, o)
        else:
            lo = lambda u: END[0] + (END[1] - END[0]) * (u - us[0]) / (us[8] - us[0]); g = SOUTH.get(q, 2.6); T.face('wood', [y(a, lo(a)), y(b, lo(b)), y(b, deck(t) + 0.4), y(a, deck(t) + 0.4)], dim(OAK, 0.97 + 0.03 * (q % 2)), o)
            T.face('glass', [P(N - 1, a, g), P(N - 1, b, g), P(N - 1, b, lo(b) + 0.2), P(N - 1, a, lo(a) + 0.2)], 0x4a5a62, o) if q < CLEAR_S else None; T.face('wood', [y(a, lo(a)), y(b, lo(b)), P(N - 1, b, lo(b) + 0.2), P(N - 1, a, lo(a) + 0.2)], dim(OAK, 0.8), (0, 0, -1))
for px, py in ((313, 122), (352, 122), (333, 165), (297, 211), (299, 255), (336, 253), (337, 297), (301, 341), (337, 340), (301, 384), (358, 383), (339, 427), (321, 470), (321, 513)):        # (the round skylights)
    u, v = -490 + px * 0.28125 - O[0], 9365 + py * 0.28125 - O[1]; t = (v - V0) / (south(u) - V0); y = roof(t) + 0.55 * math.sin(math.pi * (u + 12) / 35.5); T.lathe('paint', u, v, [(1.5, y - 0.2), (1.45, y + 0.35), (1.15, y + 0.4)], WHITE, 12, False); T.lathe('glass', u, v, [(1.2, y + 0.38), (0.7, y + 0.6), (0.0, y + 0.68)], 0x7d8f98, 12, False)
for a, b in zip(LINE, LINE[1:]):                                                             # (the glass under the wave, round the porch; its doors stand open)
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (-d[1], d[0], 0); n = max(1, round(L / 2.3)); cuts = [L * i / n for i in range(n + 1)]; gap = None
    for u, v in WEST.values():
        w = (u - a[0]) * d[0] + (v - a[1]) * d[1]
        if 0 < w < L and math.dist((u, v), (a[0] + d[0] * w, a[1] + d[1] * w)) < 0.5: gap = (w - DOORW / 2, w + DOORW / 2); cuts = sorted([c for c in cuts if not gap[0] - 0.4 < c < gap[1] + 0.4] + list(gap))
    at = lambda w, y: (a[0] + d[0] * w, a[1] + d[1] * w, y); top = lambda w: under(a[0] + d[0] * w, a[1] + d[1] * w) + 0.1
    for p, q in zip(cuts, cuts[1:]):
        g = HEAD if gap and p == gap[0] else 2.8
        if g < 3: F.face('concrete', [at(p, g), at(q, g), at(q, FL + 0.04), at(p, FL + 0.04)], 0x9a9a98, o)      # (its glass is the hall's, in_oodi.py: clear near by, a lit sheet from afar)
        elif max(top(p), top(q)) > g + 0.2: T.face('glass', [at(p, g), at(q, g), at(q, max(g, top(q))), at(p, max(g, top(p)))], dim(0x5d6f78, 0.97), o)
        if top(p) > 3.6: F.bar('paint', at(p, 2.8 if not (gap and gap[0] < p < gap[1]) else g), at(p, top(p)), 0.07, 0.12, 0x2f3236, 'az')
        if g > 3: F.bar('paint', at(p, g), at(q, g), 0.14, 0.14, 0x2f3236)
W = lambda p: (O[0] + p[0], O[1] + p[1])
S.free(-394.4, 9460.4, 0, 18.6, 76.4);
S.clear(*[W(q) for q in ((-15, -73), (24, -73), (27, 69), (-14, 86), (-28, 32), (-28, 12))])
k.shade(3.0, 24, 0.7); f.shade(0.6, 10, 0.5)
S.save({'main': k, 'fine': f})
