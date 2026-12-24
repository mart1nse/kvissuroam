"""Akmens tilts (1957), the Stone Bridge: granite piers with their cutwaters, steel girders between them, eight granite candelabra with crowns of bronze lamps on
half-round balconies, a cast iron railing with balls on its posts, two tracks of the trams in the middle.

    /tmp/bv/bin/python tools/riga/blender/akmens.py       (after a change of vectors.json's decks)

Measured on the laser scan (s from the Old Town's bank, o to the north): the candelabra at s 23, 162, 398 and 512, their tops 9.3 m over the pavement. The lamp
posts and the wires are the city's own.
"""
from bridgekit import *

B = Bridge('akmens', (354, 597), (-33, 947), [(156, 766.5), (165, 777.8)])
GRANITE, GIRDER, IRON, WAY = 0xc2bab1, 0xb4b2ad, 0x78837d, 0xc0bab0
L, R = B.left, B.right
gl, gr = B.rail(0, 2.4), B.rail(1, 3.1)
PIERS, CROWNS = piers(B), (23, 162, 398, 512)


def candelabrum(m, f, s, o, e):
    """A needle of granite blocks on a stepped foot; e the side the river is on."""
    Y = B.Y(s, o); sq = lambda r, c=0.3: [(s + a * r, o + b * r) for a, b in ((-1, -1 + c), (-1 + c, -1), (1 - c, -1), (1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c))]
    m.prism('stone', sq(1.16, 0.22), Y - 0.1, Y + 0.42, dim(GRANITE, 0.95)); m.prism('stone', sq(1.04, 0.22), Y + 0.42, Y + 0.95, GRANITE)
    y = Y + 0.95
    for i in range(3): m.prism('ashlar', sq(0.9 - 0.02 * i), y, y + 0.66, dim(GRANITE, (1.0, 0.94, 1.02)[i]), top=i == 2, grow=0.02); y += 0.66
    m.prism('stone', sq(0.99), y, y + 0.2, mixed(GRANITE, 0xffffff, 0.15), bottom=True); y += 0.2
    for i in range(6): r = 0.7 - 0.035 * i; m.prism('ashlar', sq(r - 0.035), y, y + 0.6, dim(GRANITE, (1.02, 0.95)[i % 2]), top=i == 5, grow=0.035); y += 0.6
    m.prism('stone', sq(0.66), y, y + 0.17, mixed(GRANITE, 0xffffff, 0.15), bottom=True); y += 0.17
    u, v = m.P(s, o, 0, 0)[:2]; BR = 0x5b665f
    m.k.lathe('paint', u, v, [(0.44, y), (0.34, y + 0.25), (0.2, y + 0.4), (0.24, y + 0.8), (0.11, y + 0.95), (0.09, y + 1.6)], BR, 7)
    for i in range(8):
        a = math.pi * i / 4 + 0.2; r, h = (1.22, 0.95) if i % 2 else (0.86, 1.3); p = lambda d, z: (u + math.cos(a) * d, v + math.sin(a) * d, z)
        m.k.tube('paint', [p(0.15, y + 0.45), p(r * 0.62, y + 0.32), p(r, y + h - 0.22)], 0.055, BR, 4)
        m.k.lathe('paint', *p(r, 0)[:2], [(0.24, y + h - 0.02), (0.29, y + h + 0.06), (0.1, y + h + 0.16)], BR, 7); m.k.lathe('lamp', *p(r, 0)[:2], [(0.04, y + h - 0.2), (0.2, y + h - 0.12), (0.23, y + h - 0.02)], 0xfff0cf, 7)
    m.k.lathe('lamp', u, v, [(0.09, y + 1.6), (0.21, y + 1.75), (0.2, y + 1.9), (0.0, y + 2.02)], 0xfff0cf, 7)
    # the balcony it stands on
    n = 8; arc = [(s + 2.7 * math.cos(math.pi * i / n), (L if e < 0 else R)(s) + e * 1.5 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (s0, o0), (s1, o1) in zip(arc, arc[1:]):
        w = m.way((s0 + s1) / 2 - s, e * abs((o0 + o1) / 2 - o) + e * 0.6)
        m.k.face('stone', [m.P(s0, o0, 0.13, Y), m.P(s1, o1, 0.13, Y), m.P(s, (L if e < 0 else R)(s), 0.13, Y)], WAY, (0, 0, 1))
        m.k.face('stone', [m.P(s0, o0, -0.55, Y), m.P(s1, o1, -0.55, Y), m.P(s1, o1, 0.13, Y), m.P(s0, o0, 0.13, Y)], GRANITE, w)
        m.k.face('stone', [m.P(s0, o0, -0.55, Y), m.P(s1, o1, -0.55, Y), m.P(s + (s1 - s) * 0.5, o1 - e * 0.9, -1.6, Y), m.P(s + (s0 - s) * 0.5, o0 - e * 0.9, -1.6, Y)], dim(GRANITE, 0.85), (*w[:2], -0.6))
        for y0, y1, r in ((0.98, 1.1, 0.09), (0.26, 0.34, 0.04)): m.k.bar('paint', m.P(s0, o0 - e * 0.12, (y0 + y1) / 2, Y), m.P(s1, o1 - e * 0.12, (y0 + y1) / 2, Y), 2 * r, y1 - y0, IRON, 'az')
        for t in (0.0, 0.25, 0.5, 0.75): f.post('paint', s0 + (s1 - s0) * t, o0 + (o1 - o0) * t - e * 0.12, 0.13, 1.0, 0.07, 0.07, IRON, y=Y, top=False)
    S_ = m.S; x, z = B.xz(s, o); S_.solid(x, z, math.degrees(math.atan2(B.d[1], B.d[0])), 1.1, 1.1, Y + 7, Y - 0.6)


def railing(m, f, S, o, e, skip):
    """Cast iron: a broad hand rail, posts with a ball every 4 m, bars between them, by every other post a panel with a ring and a cross."""
    m.rib('paint', S, o, 0.19, 0.98, 1.1, IRON); m.rib('paint', S, o, 0.09, 0.24, 0.33, IRON, 'tlr'); s = math.ceil(S[0] / 4.0) * 4.0; n = int(s / 4)
    while s < S[-1] - 0.01:
        if not any(abs(s - c) < 1.9 for c in CROWNS):
            m.post('paint', s, o(s), 0.1, 1.2, 0.24, 0.24, IRON); u, v, y = f.P(s, o(s), 1.2); f.k.lathe('paint', u, v, [(0.06, y), (0.05, y + 0.05), (0.14, y + 0.13), (0.15, y + 0.2), (0.09, y + 0.29), (0.0, y + 0.31)], IRON, 7, cap=False)
            if n % 2 == 0:
                for d in (-0.5, 0.5):
                    c = s + d; q = lambda a, r: f.P(c + r * math.cos(a), o(c), 0.65 + r * math.sin(a))
                    for w in (-1, 1):
                        for i in range(8): a, b = math.pi * i / 4, math.pi * (i + 1) / 4; f.k.face('paint', [q(a, 0.3), q(b, 0.3), q(b, 0.22), q(a, 0.22)], dim(IRON, 1.12), f.way(0, w))
                        for a in (math.pi / 4, 3 * math.pi / 4): x, y_ = math.cos(a), math.sin(a); f.k.face('paint', [f.P(c - x * 0.45 - y_ * 0.03, o(c), 0.65 - y_ * 0.45 + x * 0.03), f.P(c + x * 0.45 - y_ * 0.03, o(c), 0.65 + y_ * 0.45 + x * 0.03), f.P(c + x * 0.45 + y_ * 0.03, o(c), 0.65 + y_ * 0.45 - x * 0.03), f.P(c - x * 0.45 + y_ * 0.03, o(c), 0.65 - y_ * 0.45 - x * 0.03)], IRON, f.way(0, w))
                    f.post('paint', s + d * 1.95, o(s), 0.13, 1.0, 0.07, 0.1, IRON, top=False)
        s += 4.0; n += 1
    s = math.ceil(S[0] / 0.4) * 0.4
    while s < S[-1] - 0.01:                                                      # (its bars, a foot and a flared head)
        near = abs((s + 4) % 8 - 4)
        if near > 1.05 and not any(abs(s - c) < 2.7 for c in CROWNS):
            for w in (-1, 1): f.k.face('paint', [f.P(s - 0.035, o(s) + w * 0.035, 0.3), f.P(s + 0.035, o(s) + w * 0.035, 0.3), f.P(s + 0.035, o(s) + w * 0.035, 0.84), f.P(s - 0.035, o(s) + w * 0.035, 0.84)], IRON, f.way(0, w)); f.k.face('paint', [f.P(s - 0.035, o(s) + w * 0.04, 0.84), f.P(s + 0.035, o(s) + w * 0.04, 0.84), f.P(s + 0.09, o(s) + w * 0.05, 0.99), f.P(s - 0.09, o(s) + w * 0.05, 0.99)], IRON, f.way(0, w))
        s += 0.4


for S, m, f, a, b in B.pieces(140, at=4.0):
    T = m.steps(a, b, 8.8)
    if a == B.s0: B.take(S)
    shell(m, T, L, R, [(0, 0), (0, 0.55), (0.25, 0.62), (1.5, 0.9), (1.9, 2.5)], GIRDER, lip=mixed(GRANITE, 0xffffff, 0.2), part='paint', under=1.0)
    for i, (side, g, e) in enumerate(((L, gl, 1), (R, gr, -1))): t = B.side(m, i, a, b, 8.8); footway(m, t, side, e, lambda s: g(s) - e * 0.1, WAY); guard(m, f, t, g, e, h=0.68, step=3.0, col=0xc9c4b6); m.wall(t, g, top=0.95)
    for i, (side, e) in enumerate(((L, 1), (R, -1))):                                            # (left out where a balcony has its own)
        cuts = [a] + [q for c in CROWNS if a - 2.7 < c < b + 2.7 for q in (c - 2.7, c + 2.7)] + [b]
        for p, q in zip(cuts[::2], cuts[1::2]):
            p, q = max(p, a, B.whole[i][0]), min(q, b, B.whole[i][1])
            if q - p > 0.5: railing(m, f, m.steps(p, q, 8.8), lambda s: side(s) + e * 0.16, e, ())
    for c in CROWNS:
        if a <= c < b: candelabrum(m, f, c, L(c) - 0.05, -1); candelabrum(m, f, c, R(c) + 0.05, 1)
    for s in PIERS:
        if a <= s < b: masonry(m, s, L(s) + 2.2, R(s) - 2.2, 4.4, 2.9, bed(B, s, (L(s), 4, R(s))), B.Y(s, 4) - 2.9, 0xa19e9a, 5); m.box('paint', s - 1.5, s + 1.5, L(s) + 2.4, R(s) - 2.4, B.Y(s, 4) - 2.9, B.Y(s, 4) - 2.45, 0x83817d, 'tb')
    for s, e in ((B.s0, -1), (B.s1, 1)):
        if a <= s <= b: g = min(B.ground(s, o) for o in (L(s), 0, 8, R(s))); end(m, s, e, L, R, min(g, B.Y(s, 0) - 3) - 0.8, GRANITE, 'stone')
B.save()
