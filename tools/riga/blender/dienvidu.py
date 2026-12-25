"""Dienvidu tilts (2008), the Southern Bridge: eight hundred metres on low orange pylons, each a slab across the middle strip that opens like a palm to its top, eight
stays over its rounded head down to the road on both sides. Orange marks in the railings, grey poles with a swan's neck.

    /tmp/bv/bin/python tools/riga/blender/dienvidu.py     (after a change of vectors.json's decks)

Measured on the laser scan (s from the right bank, o to the north-west): the pylons at s 129.5 and every 109.6 m, 11.8 m high, how they widen, the stays' feet, the
railings. This bridge has no wires, so its lamps are here.
"""
from bridgekit import *

B = Bridge('dienvidu', (3851, 3683), (3298, 4270), [(3595.4, 3955.3), (3559.6, 3968.2)])
MID, FIRST, GAP = 3.25, 129.5, 109.65
OR, OR2, SLAB, PALE, RAIL, POLE = 0xe0724a, 0xc9603c, 0xbfc0bd, 0xd0d0cb, 0xa4a59f, 0xb7bbbb
L, R = B.left, B.right
il, ir = B.rail(0, 3.0), B.rail(1, 2.9)
PY = [FIRST + GAP * i for i in range(6)]


def pylon(m, f, s):
    Y = B.Y(s, MID); H = [(0.0, 0.66), (2.6, 0.6), (4.6, 0.72), (6.4, 1.05), (8.2, 1.5), (10.0, 1.95), (10.9, 2.12)]; t = lambda y: 1.62 + 0.012 * y
    for (y0, w0), (y1, w1) in zip(H, H[1:]):
        P = lambda y, w: [(s - t(y), MID - w), (s + t(y), MID - w), (s + t(y), MID + w), (s - t(y), MID + w)]; lo, hi = P(y0, w0), P(y1, w1)
        for i, (a, o) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            j = (i + 1) % 4; m.k.face('paint', [m.P(*lo[i], y0, Y), m.P(*lo[j], y0, Y), m.P(*hi[j], y1, Y), m.P(*hi[i], y1, Y)], OR if a else OR2, m.way(a, o, -0.2 if o else 0))
        for i in range(5):                                                   # (the ribs its faces run out in, one under each pair of stays)
            for a in (-1, 1): q = lambda y, w, d: f.P(s + a * (t(y) + d), MID + (i - 2) * 0.42 * w, y, Y); f.k.face('paint', [q(y0, w0, 0.02), q(y0, w0 * 1.12, 0.02), q(y1, w1 * 1.12, 0.02), q(y1, w1, 0.02)], OR2, f.way(a))
    # its round head, and the stays over it
    w = 2.12; n = 6; arc = [(s - 1.75 * math.cos(math.pi * i / n), 10.9 + 0.95 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (s0, h0), (s1, h1) in zip(arc, arc[1:]): m.k.face('paint', [m.P(s0, MID - w, h0, Y), m.P(s1, MID - w, h1, Y), m.P(s1, MID + w, h1, Y), m.P(s0, MID + w, h0, Y)], mixed(OR, 0xffffff, 0.08), m.way(h0 - h1, 0, s1 - s0))
    for e in (-1, 1): m.k.face('paint', [m.P(a, MID + e * w, h, Y) for a, h in arc], OR2, m.way(0, e))
    for i in range(8):
        o = MID - 1.82 + 0.52 * i; u = (32.6, 29.6, 26.6, 23.6, 20.6, 17.6, 14.6, 11.6)[(i * 2 if i < 4 else 15 - i * 2)]
        top = [(s - 1.45, o, Y + 11.5), (s, o, Y + 11.98), (s + 1.45, o, Y + 11.5)]
        for g in (-1, 1):
            foot = (s + g * u, MID + (o - MID) * 0.12, B.Y(s + g * u, MID) + 0.35); m.tube('paint', [top[1], top[1 + g], foot], 0.115, OR, 5)
            d = ((top[1 + g][0] - foot[0]) / 40, (top[1 + g][2] - foot[2]) / 40); f.tube('paint', [foot, (foot[0] + d[0] * 4, foot[1], foot[2] + d[1] * 4)], 0.2, dim(OR2, 0.9), 6)
    x, z = B.xz(s, MID); return x, z, Y


def lamp(m, s, o, e):
    """A grey pole with a swan's neck out over the road (towards e), two flood lamps on it."""
    Y = B.Y(s, o); u, v, _ = m.P(s, o, 0, Y); m.k.lathe('paint', u, v, [(0.2, Y), (0.2, Y + 0.1), (0.13, Y + 0.12), (0.1, Y + 7.2)], POLE, 7, cap=False)
    m.tube('paint', [(s, o, Y + 7.2), (s, o - e * 0.35, Y + 8.0), (s, o - e * 0.25, Y + 8.7), (s, o + e * 0.5, Y + 9.0), (s, o + e * 2.6, Y + 9.05)], 0.07, POLE, 5)
    m.box('paint', s - 0.16, s + 0.16, *sorted((o + e * 2.5, o + e * 3.4)), Y + 8.98, Y + 9.12, POLE, 'b'); m.box('lamp', s - 0.13, s + 0.13, *sorted((o + e * 2.6, o + e * 3.3)), Y + 8.94, Y + 8.98, 0xffefd0, 't')


for S, m, f, a, b in B.pieces(140, at=MID):
    T = m.steps(a, b, 9.0)
    if a == B.s0: B.take(S)
    shell(m, T, L, R, [(0, 0), (0, 0.42), (0.3, 0.55), (4.2, 1.0), (6.2, 2.7)], SLAB, lip=PALE, part='paint', under=1.0)
    TT = [B.side(m, i, a, b, 9.0) for i in (0, 1)]
    for t, side, g, e in ((TT[0], L, il, 1), (TT[1], R, ir, -1)):
        if not t: continue
        footway(m, t, side, e, g, 0xc2c0ba, PALE)
        for r in (lambda s: side(s) + e * 0.3, g):
            m.rib('paint', t, r, 0.1, 1.2, 1.27, RAIL); m.rib('paint', t, r, 0.05, 0.26, 0.32, RAIL, 'lr'); balusters(f, t, r, 0.26, 1.2, 0.36, 0.045, RAIL)
            s = math.ceil(t[0] / 2.4) * 2.4
            while s < t[-1]: f.post('paint', s, r(s), 0.1, 1.2, 0.1, 0.12, dim(RAIL, 0.92), top=False); s += 2.4
        s = math.ceil((a - 12) / 18.27) * 18.27 + 12                        # the orange marks in the outer railing
        while s < b:
            if t[0] <= s <= t[-1]: m.post('paint', s, side(s) + e * 0.26, 0.05, 1.5, 0.34, 0.16, OR)
            s += 18.27
    guard(m, f, TT[0], lambda s: il(s) + 0.12, 1, step=4.0); guard(m, f, TT[1], lambda s: ir(s) - 0.12, -1, step=4.0); m.wall(TT[0], il, top=1.2); m.wall(TT[1], ir, top=1.2)
    for e in (-1, 1): guard(m, f, T, lambda s: MID + e * 0.78, e, step=4.0)
    m.top('concrete', T, lambda s: MID - 0.78, lambda s: MID + 0.78, 0.1, 0xc2c0ba)
    m.wall(T, MID, top=1.1, half=0.82)
    for s in PY:
        if a <= s < b: x, z, Y = pylon(m, f, s); S.solid(x, z, math.degrees(math.atan2(B.d[1], B.d[0])), 1.7, 0.8, Y + 11, Y - 1.2)
    for i in range(23):
        s = FIRST - 109.65 + 18.3 + 36.55 * i
        if a <= s < b:
            for i, (g, e) in enumerate(((il, 1), (ir, -1))):
                if B.whole[i][0] < s < B.whole[i][1]: lamp(m, s, g(s) - e * 0.45, e)
    for s in piers(B):
        if not a <= s < b: continue
        y = B.Y(s, MID) - 2.7; g = bed(B, s, (-6, MID, 12))
        for e in (-1, 1): c = MID + e * 7.2; m.prism('concrete', hexagon(s, c - 2.6, c + 2.6, 2.4, 0.8), max(g, 1.2) if g < 0 else g, y, PALE, grow=0.0, top=False)
        if g < 0: m.prism('concrete', hexagon(s, MID - 11.5, MID + 11.5, 5.0, 2.2), g, 1.7, SLAB, grow=0.3)
    for s, e in ((B.s0, -1), (B.s1, 1)):
        if a <= s <= b: g = min(B.ground(s, o) for o in (L(s), -4, 8, R(s))); end(m, s, e, L, R, min(g, B.Y(s, 0) - 3) - 0.8, SLAB)
B.save()
