"""Vansu tilts (1981): 28 m of deck hung from one pylon of 109 m on the left bank, its two legs drawn together over the road, fifteen cables in three bunches out over
the river and a harp of sixteen back to the bank, all in the one plane between the carriageways.

    /tmp/bv/bin/python tools/riga/blender/vansu.py        (after a change of public/data/riga/vectors.json's decks: they are read each time)

Measured on the laser scan (s from the Old Town's end, o towards the north): the legs at s 565.5 to 570, the cables' feet and heads, the deck's piers. Looked at
on street photographs: concrete legs with the marks of their casting, the steel box the cables end in, a dark steel girder with brackets, guard rails with two waves,
the footway led round the legs' feet, its railing of flat bars. The lamps and the trolley wires' poles are the city's own (tools/riga/rails.py, furniture.py).
"""
from bridgekit import *

B = Bridge('vansu', (150, -72), (-484.6, 153), [(-168.4, 33.6), (-163.6, 46.7)])
MID, PYLON = 4.05, 567.7                       # the cables' plane, the pylon's middle
CONC, LIGHT, GIRDER, CABLE, RAIL = 0xc8c4ba, 0xd4d0c6, 0xa09a90, 0x6d645c, 0xa39e92
L, R = lambda s: B.left(s), lambda s: B.right(s)
gl, gr = B.rail(0, 2.45), B.rail(1, 2.45)                       # the guard rails before the footways, clear of the street
BOW = (560.0, 575.4)                           # where the footways go round the legs
PROF = [(0, 0), (0, 0.38), (0.5, 0.46), (5.2, 0.8), (6.4, 3.0)]
PIERS = piers(B)

for S, m, f, a, b in B.pieces(140, at=MID):
    T = m.steps(a, b, 9.0)
    if a == B.s0: B.take(S)
    shell(m, T, L, R, PROF, GIRDER, lip=LIGHT, part='paint', under=0.8)
    # the brackets under the footways
    s = math.ceil(a / 6.0) * 6.0
    while s < b:
        for side, e in ((L, 1), (R, -1)):
            Y = B.Y(s, side(s)); q = [m.P(s, side(s) + e * 0.6, -0.46, Y), m.P(s, side(s) + e * 5.25, -0.8, Y), m.P(s, side(s) + e * 6.1, -2.6, Y)]
            for w in (-1, 1): m.k.face('paint', q, dim(GIRDER, 0.9), m.way(w))
        s += 6.0
    # footways, 12 cm up behind their kerb
    TT = [B.side(m, i, a, b, 9.0) for i in (0, 1)]
    for i, (side, g, e) in enumerate(((L, gl, 1), (R, gr, -1))): footway(m, TT[i], side, e, lambda s: g(s) - e * 0.1); guard(m, f, TT[i], g, e, step=3.0); m.wall(TT[i], g, top=0.95)
    # the outer railings: a round hand rail, a low rail, flat bars between; round the legs they go out in a bow
    for S_, side, e in ((TT[0], L, 1), (TT[1], R, -1)):
        if not S_: continue
        r = lambda s: side(s) + e * 0.12 - e * 3.0 * max(0.0, min(1.0, (s - BOW[0] + 3) / 3, (BOW[1] + 3 - s) / 3))
        t = sorted(set(S_) | {s for s in (BOW[0] - 3, BOW[0], BOW[1], BOW[1] + 3) if a < s < b})
        m.rib('paint', t, r, 0.11, 1.12, 1.2, RAIL); m.rib('paint', t, r, 0.05, 0.24, 0.3, RAIL, 'lr'); balusters(f, t, r, 0.24, 1.13, 0.42, 0.055, RAIL)
        s = math.ceil(S_[0] / 3.0) * 3.0
        while s < S_[-1]: f.post('paint', s, r(s), 0.1, 1.13, 0.08, 0.1, dim(RAIL, 0.9), top=False); s += 3.0
    # the strip between the carriageways: two guard rails back to back
    if b > 44:
        q = m.steps(max(a, 44), b, 9.0)
        for e in (-1, 1): guard(m, f, q, lambda s: MID + e * 0.42, e, step=4.0)
        m.top('concrete', q, lambda s: MID - 0.42, lambda s: MID + 0.42, 0.06, 0xb5b0a6)
        m.wall(q, MID, top=1.0, half=0.45)
    # its piers: a wall of concrete with rounded ends, wider under the girder
    for s in PIERS:
        if not a <= s < b or abs(s - PYLON) < 8: continue
        g = bed(B, s, [MID + d for d in (-9, 0, 9)]); top = B.Y(s, MID) - 3.0; w = 2.6 if abs(s - 251) < 4 else 1.6
        c0, c1 = MID - 8.2, MID + 8.2; cut = [(s - w / 2, c0), (s - w / 4, c0 - w / 2), (s + w / 4, c0 - w / 2), (s + w / 2, c0), (s + w / 2, c1), (s + w / 4, c1 + w / 2), (s - w / 4, c1 + w / 2), (s - w / 2, c1)]
        m.prism('concrete', cut, g, top - 0.5, CONC, grow=0.25, top=False); m.prism('concrete', [(s + (p - s) * 1.3, MID + (o - MID) * 1.02) for p, o in cut], top - 0.5, top, LIGHT)
    for s, e in ((B.s0, -1), (B.s1, 1)):
        if a <= s <= b: g = min(B.ground(s, o) for o in (L(s), 0, 8, R(s))); end(m, s, e, L, R, min(g, B.Y(s, 0) - 3) - 0.8, CONC)

# ---------------------------------------------------------------- the pylon and what hangs over the river
S, m, f = B.area(455.0, MID, 40.0)
C = B.Y(PYLON, MID)
half = lambda y: 2.2 - 0.25 * min(1, max(0, (y - 13) / 60))                      # half of a leg along the bridge
line = lambda y: 14.25 - (y - 13) * (14.25 - 3.95) / (72 - 13) if y < 72 else 3.95 - 0.9 * min(1, (y - 72) / 3)      # its outer face from the middle
thick = lambda y: 2.15 if y < 60 else 2.15 + 0.35 * min(1, (y - 60) / 12)
YS = [3.2, 13, 24, 36, 48, 60, 72, 75, 90, 107.5]
for e in (-1, 1):
    for y0, y1 in zip(YS, YS[1:]):
        P = lambda y: [(PYLON - half(y), line(y)), (PYLON + half(y), line(y)), (PYLON + half(y), line(y) - thick(y)), (PYLON - half(y), line(y) - thick(y))]
        lo, hi = P(y0), P(y1)
        for i, w in enumerate(((0, e), (1, 0), (0, -e), (-1, 0))):
            j = (i + 1) % 4; c = CONC if i % 2 else (LIGHT if i == 0 else dim(CONC, 0.9))
            m.k.face('concrete', [m.P(lo[i][0], MID + e * lo[i][1], 0, y0), m.P(lo[j][0], MID + e * lo[j][1], 0, y0), m.P(hi[j][0], MID + e * hi[j][1], 0, y1), m.P(hi[i][0], MID + e * hi[i][1], 0, y1)], c, m.way(*w))
    y = 107.5; m.k.face('concrete', [m.P(p, MID + e * o, 0, y) for p, o in P(y)], LIGHT, (0, 0, 1))
    # the joints of its casting, a groove every 4 m; five round windows and a door on the side a driver meets
    for y in range(17, 72, 4):
        for w in (-1, 1): h = half(y) + 0.015; f.k.face('paint', [f.P(PYLON + w * h, MID + e * (line(y) - 0.03), 0, y - 0.05), f.P(PYLON + w * h, MID + e * (line(y) - thick(y) + 0.03), 0, y - 0.05), f.P(PYLON + w * h, MID + e * (line(y) - thick(y) + 0.03), 0, y + 0.05), f.P(PYLON + w * h, MID + e * (line(y) - 0.03), 0, y + 0.05)], dim(CONC, 0.8), f.way(w))
    for y in (22.0, 34.0, 46.0, 58.0):
        for w in (-1, 1):
            c = (PYLON + w * (half(y) + 0.02), MID + e * (line(y) - thick(y) / 2)); ring = lambda r, d: [f.P(c[0] + w * d, c[1] + r * math.cos(math.pi * i / 5), 0, y + r * math.sin(math.pi * i / 5)) for i in range(10)]
            o, n = ring(0.42, 0.05), ring(0.29, 0.05)
            for i in range(10): f.k.face('paint', [o[i], o[(i + 1) % 10], n[(i + 1) % 10], n[i]], 0x9c978d, f.way(w))
            for i in range(1, 9): f.k.face('paint', [n[0], n[i], n[i + 1]], 0x4a4c52, f.way(w))
    d = line(C + 1) - thick(C + 1); f.post('paint', PYLON, MID + e * (d - 0.02), 0.1, 2.1, 0.9, 0.06, 0x6f7470)
    # where the leg goes down into the water: its block, stepped, and the footway's bow round it
    q = line(3.2) - 1.0
    m.prism('concrete', hexagon(PYLON, MID + e * q - 4.6, MID + e * q + 4.6, 10.6, 2.0), -2.0, 2.4, CONC, grow=0.3); m.prism('concrete', hexagon(PYLON, MID + e * q - 3.4, MID + e * q + 3.4, 7.6, 1.6), 2.4, 3.4, LIGHT)
    side = L if e < 0 else R; bow = [(BOW[0] - 3, 0.0), (BOW[0], 3.1), (BOW[1], 3.1), (BOW[1] + 3, 0.0)]
    P = lambda s, d, u: m.P(s, side(s) + e * d, u, B.Y(s, side(s)))
    for (s0, d0), (s1, d1) in zip(bow, bow[1:]):
        q = [(s0, 0.0), (s1, 0.0), (s1, d1), (s0, d0)]; q = [p for i, p in enumerate(q) if p not in q[:i]]
        m.k.face('concrete', [P(s, d, 0.12) for s, d in q], 0xb9b4aa, (0, 0, 1)); m.k.face('concrete', [P(s, d, -0.35) for s, d in q], dim(GIRDER, 0.8), (0, 0, -1))
        m.k.face('concrete', [P(s0, d0, -0.35), P(s1, d1, -0.35), P(s1, d1, 0.12), P(s0, d0, 0.12)], LIGHT, m.way(d0 - d1, e * (s1 - s0)))
    # what a car meets of it
    x, z = B.xz(PYLON, MID + e * (line(C + 1) - 1.05)); S.solid(x, z, math.degrees(math.atan2(B.d[1], B.d[0])), 2.3, 1.25, C + 40, C - 1.4)
    x, z = B.xz(PYLON, MID + e * (line(3.2) - 1.0)); S.solid(x, z, math.degrees(math.atan2(B.d[1], B.d[0])), 5.3, 4.6, 3.4)
# the head: the ties between its halves, the steel box with the anchors in steps, the mast
for y, h in ((71.0, 1.6), (105.2, 1.1)): m.box('concrete', PYLON - 1.8, PYLON + 1.8, MID - 2.6, MID + 2.6, y, y + h, LIGHT, '')
m.box('concrete', PYLON - 1.0, PYLON + 1.0, MID - 0.62, MID + 0.62, 72.6, 105.2, dim(CONC, 0.86), 'tb')
STEEL = 0x8f8a82
for i in range(9):
    y = 74.2 + 3.05 * i
    m.box('paint', PYLON - 4.7, PYLON - 1.0, MID - 0.58, MID + 0.58, y, y + 2.75, STEEL, 'e'); m.box('paint', PYLON + 1.0, PYLON + 4.8, MID - 0.58, MID + 0.58, y, y + 2.75, STEEL, 'w')
m.tube('paint', [(PYLON, MID, 106), (PYLON, MID, 113.6)], 0.09, 0xb9b6ae, 5); m.box('paint', PYLON - 0.8, PYLON + 0.8, MID - 1.2, MID + 1.2, 106.3, 108.6, 0xb9b6ae, 'b')
for e in (-1, 1): m.k.lathe('lamp', *m.P(PYLON, MID + e * 2.2, 0, 0)[:2], [(0.2, 107.6), (0.24, 107.9), (0.0, 108.1)], 0xf0705c, 6)


def cable(m, f, s0, y0, s1, y1, sag):
    """Four strands from the pylon's box to the strip between the roads, their clamps, and the foot they end in."""
    n = 3; P = [(s0 + (s1 - s0) * i / n, y0 + (y1 - y0) * i / n - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for a in (-0.17, 0.17):
        for b in (-0.17, 0.17): m.tube('paint', [(s, MID + a, y + b) for s, y in P], 0.082, CABLE, 3)
    l = math.hypot(s1 - s0, y1 - y0); w = ((s1 - s0) / l, (y1 - y0) / l)
    for i in range(1, int(l / 14)):
        t = i * 14 / l; f.box('paint', s1 + (s0 - s1) * t - 0.12, s1 + (s0 - s1) * t + 0.12, MID - 0.23, MID + 0.23, y1 + (y0 - y1) * t - sag * 4 * t * (1 - t) - 0.23, y1 + (y0 - y1) * t - sag * 4 * t * (1 - t) + 0.23, dim(CABLE, 0.8), '')
    a, b = (s1 - w[0] * 3.2, y1 - w[1] * 3.2), (s1 + w[0] * 0.6, y1 + w[1] * 0.6)
    m.bar('paint', (a[0], MID, a[1]), (b[0], MID, b[1]), 0.62, 0.62, 0x8b857c)


for n, (d0, d1, t0, t1) in enumerate(((341, 353, 94, 101), (393, 402, 84, 92), (447, 457, 74.8, 82))):
    for i in range(5):
        s = d0 + (d1 - d0) * i / 4; cable(m, f, PYLON - 4.7, t1 - (t1 - t0) * i / 4, s, B.Y(s, MID) + 0.6, 0.9 - 0.25 * n)
m.k.shade(6.0, 14, 0.42)

# ---------------------------------------------------------------- the harp back to the bank
S, m, f = B.area(632.0, MID, 40.0)
END = B.Y(B.s1, MID)
for i in range(16):
    s = 688.0 - 28.0 * i / 15; y = B.Y(min(s, B.s1), MID); cable(m, f, PYLON + 4.8, 101 - 26.4 * i / 15, s, y + 0.7, 0.5)
m.box('concrete', B.s1 - 13, 691.0, MID - 0.95, MID + 0.95, END - 2.5, END + 0.75, CONC, 'b')
x, z = B.xz((B.s1 + 691) / 2, MID); S.solid(x, z, math.degrees(math.atan2(B.d[1], B.d[0])), (691 - B.s1) / 2, 0.95, END + 1.2, END - 2)
B.save()
