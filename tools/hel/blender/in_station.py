"""Inside Helsinki's Central Station (Eliel Saarinen, 1919), open to drive through (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every city ...
and make them possible to drive into ... train station in helsinki"): halls.py and naves.py; its outside is station.py, whose doors stand open at the same places.

What is known, from some thirty open photographs of 2014 to 2026 (made again by them the same evening, Martin: "do a realism update to all the insides"): the five doors under
the great window on Kaivokatu with its clock; the hall behind them under its vault of small panels, the deep bay to each side with a half-round arch at its back, the strips
of studs, tall panels and lit ticket windows, the dark green foot of the walls, the wheels of twelve double glass horns, the stairs to the metro in the middle, the floor of
brown-grey slabs; the concourse's brick pillars, windows in pairs, beams with lamps, green slate floor with red lines, kiosks of dark wood under copper roofs, the board
over the doors to the trains; the old ticket hall's dark green tiled pillars, waved beams and studded arch. What is guessed: the depth of the rooms between the measured
walls, which shops stand where, the slope down to the eastern porch (steps in life), the way out of the ticket hall.
u: east along Kaivokatu's front from the middle of the great door; v: south, 0 at the front, the house at minus.
Run: /tmp/bv/bin/python tools/hel/blender/in_station.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

GOLDEN, CREAM, OLIVE, BROWN, STONE, TERR, BRICK, SLATE, DARKWOOD, TAN = 0xd4b981, 0xdfcb9f, 0x34423c, 0x4a3022, 0x8d857b, 0x8f867c, 0x6d4a40, 0x8a8f82, 0x3f2a20, 0xc3a184
OUT = [(-10, 0), (10, 0), (10, -30), (32.7, -30), (32.7, -38.3), (52.8, -38.3), (52.8, -55.3), (32.7, -55.3), (32.7, -53), (-36, -53), (-36, -52.7), (-59.65, -52.7), (-59.65, -35.3), (-44.5, -35.3), (-44.5, -12.2), (-10, -12.2)]
BAY = 14.4; OUT[2:3] = [(10, -14.0), (BAY, -14.0), (BAY, -25.5), (10, -25.5), (10, -30)]                  # (the bay east of the great hall, inside the house)
begin('station', (-214.1, 9793.3), (-204.1, 9793.3), OUT, 4.25, 13.3, 7.2, 15.5, city='hel'); F0 = H.floor
SOUTH, WEST, EAST = front(0, 0), front(-59.65, -44), front(52.8, -46)
north = min((l for l in H.G if abs(l.a[1] + 53) < 0.1 and l.L > 50), key=lambda l: l.L)
for i, (u, w) in enumerate(((-7.9, 3.0), (-4.0, 2.8), (0.0, 3.2), (4.0, 2.8), (7.9, 3.0))): door(f'Kaivokatu {i + 1}', (u, 0), w, 2.6, 7.2, line=SOUTH)
for i in range(5):
    with level(2.62, 13.3): door(f'Rautatientori {i + 1}', (52.8, -40.2 - 3.3 * i), 2.75, 3.4, 11.8, line=EAST)
door('Elielinaukio', (-59.65, -44.0), 4.6, 2.6, 6.8, line=WEST)
for n, u in (('platforms 5 to 8', 0.1), ('platforms 9 to 11', -20.0)): door(n, (u, -53), 3.9, 2.6, 7.0, line=north)
k = kit('in'); parts.hold(0.3)

# ---------------------------------------------------------------- the ways: floors and ceilings
grey = lambda i, j: dim(STONE, 0.94 + 0.05 * ((i * 7 + j * 3) % 3)); VY, VR = 13.6, 7.8
HALL, BACK, OLD, LINK, WESTH, EASTH = box(-10, -29, 10, 0), box(-36, -53, 32.7, -30.6), box(-44.5, -26.8, -BAY, -12.2), box(-44.5, -35.3, -38.3, -26.8), box(-59.65, -52.7, -36, -35.3), box(32.7, -55.3, 52.8, -38.3)
hall(HALL, 'lit polished', STONE, None, 1.6); hall(box(-3.4, -30.6, 3.4, -29), 'lit polished', STONE, cy=9.2); hall(OLD, 'lit polished', 0x3d4045, None, 1.6)
for u in (-BAY, 10): hall(box(u, -25.5, u + BAY - 10, -14), 'lit polished', STONE, GOLDEN, 1.6, cy=VY - 0.5)
# (the concourse: slate with red lines in pairs along it and across, each line a strip of its own)
red = unary_union([box(-36, v - 0.13, 32.7, v + 0.13) for v0 in (-50.6, -46.4, -41.8, -37.2, -33.0) for v in (v0 - 0.3, v0 + 0.3)] + [box(u - 0.13, -53, u + 0.13, -30.6) for i in range(14) for u in (-34.0 + 5.0 * i - 0.3, -34.0 + 5.0 * i + 0.3)]).intersection(BACK)
hall(BACK, None, ceil=0xd9c8ac, csize=2.6, cy=13.3); tiles(k, 'lit terrazzo', red, F0, 3.0, 0x9c5a44, 1); tiles(k, 'lit polished', BACK.difference(red), F0, 2.5, lambda i, j: dim(SLATE, 0.93 + 0.05 * ((i * 5 + j * 3) % 4)), 1)
hall(LINK, 'lit terrazzo', 0x6c6660, cy=9.0); hall(WESTH, 'lit polished', TERR, None, 1.6)
down = lambda u, v: F0 + min(0.0, max(-1.63, (34.0 - u) * 0.1)); S0, S1 = 34.0, 50.3                          # (down to the square, which lies 1.6 m lower)
hall(box(S0, -55.3, S1, -38.3), 'lit polished', col=grey, plane=lambda u, v: F0 + (34.0 - u) * 0.1, cy=12.6, size=1.4); hall(box(32.7, -55.3, S0, -38.3), 'lit polished', col=grey, cy=12.6)
with level(2.62, 13.3): hall(box(S1, -55.3, 52.8, -38.3), 'lit polished', col=grey, cy=12.6)


# ---------------------------------------------------------------- the great hall
def studs(l, s0, s1, y0, y1, nx, ny, col, q=0.2, deep=0.07):
    """The rows of studs in the plaster."""
    for i in range(nx):
        for j in range(ny): s, y = s0 + (s1 - s0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny; l.block(k, 'lit render', s - q / 2, s + q / 2, 0, deep, y - q / 2, y + q / 2, col, 'ib')
def studded(l, s, y, r, n, col, q=0.22, a0=0.0, a1=math.pi):
    """The same round an arch."""
    for i in range(n): a = a0 + (a1 - a0) * (i + 0.5) / n; c = (s + r * math.cos(a), y + r * math.sin(a)); l.block(k, 'lit render', c[0] - q / 2, c[0] + q / 2, 0, 0.09, c[1] - q / 2, c[1] + q / 2, col, 'i')
def horns(u, v, y, top, r=1.15, n=12):
    """A chandelier of the hall: a brass ring, on it twelve pairs of white glass horns, one up and one down, on its long wires."""
    P = [(u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for p, q in zip(P, P[1:] + P[:1]): k.bar('lit metal', (*p, y), (*q, y), 0.05, 0.16, 0xb08a4a, 'az')
    for p in P:
        for e in (1, -1):
            z = [(0.075, y + e * 0.1), (0.12, y + e * 0.35), (0.2, y + e * (0.72 if e > 0 else 0.6))]; k.lathe('lamp', *p, z if e > 0 else z[::-1], 0xffeccb, 7, cap=False)
            for f in k.f[-28:]: f.lit = True
    for i in range(0, n, 3): k.bar('lit metal', (*P[i], y), (u + (P[i][0] - u) * 0.3, v + (P[i][1] - v) * 0.3, top), 0.02, 0.02, INK, 'az')
    H.lamps.append((u, v, y - 0.9, 7.0)); H.lamps.append((u, v, y + 1.1, 5.0))


barrel(k, (0, -29), (0, -1.5), 10, VY, VR, lambda u, v, y: mixed(GOLDEN, CREAM, 0.3 + 0.3 * (y - VY) / VR), n=20, step=2.3, part='lit limestone')
fr = Line((10, -1.5), (-10, -1.5), (0, -1)); W0 = arch(10, 11.4, 8.6, 13.0, n=20)                          # (the wall over the doors, its great window and the clock)
face(k, 'lit render', fr, sheet(0, 20, 7.4, VY).union(lune(0, 20, VY, VR, 20)).difference(W0), 2.6, GOLDEN); band(k, fr, W0, 0.35, CREAM, thick=0.14); window(k, fr, W0, 0.7, CREAM, bars=(19, 11), bar=0x3b3a3c, thick=0.06, glow=5.0)
for i in range(1, 6): s = 10 + (i - 3) * 1.9; fr.block(k, 'lit metal', s - 0.07, s + 0.07, -0.7, -0.5, 8.6, 13 + math.sqrt(max(0, 5.7 ** 2 - (s - 10) ** 2)), 0x3b3a3c, 'itb')
for r, n in ((6.35, 34), (6.85, 37)): studded(fr, 10, 13.0, r, n, CREAM)
for e in (-1, 1):
    for o in (6.35, 6.85): studs(fr, 10 + e * o - 0.2, 10 + e * o + 0.2, 8.5, 13.0, 1, 8, CREAM)
for i in range(9): a = math.pi * (0.08 + 0.105 * i); q = (10 + 7.75 * math.cos(a), 13.0 + 7.45 * math.sin(a)); face(k, 'lit metal', fr, disc(*q, 0.26, 12), 2, 0x55493a, 0.03); face(k, 'lamp', fr, disc(*q, 0.13, 8), 2, 0xffe6b8, 0.05, True)
fr.block(k, 'lit metal', 9.1, 10.9, -0.45, -0.1, 11.0, 12.8, INK, ''); dial(k, fr, 10, 11.9, 0.72, -0.06)
fr.block(k, 'lit wood', 1.2, 18.8, -0.3, 0.12, 7.2, 7.55, DARKWOOD, 'iaz'); fr.block(k, 'lit render', 0, 20, -0.3, 0.2, 7.55, 8.05, CREAM, 'iaz')
for s, w in ((6.3, 2.2), (13.4, 2.6)): fr.block(k, 'paint', s - w / 2, s + w / 2, 0.2, 0.3, 7.62, 7.98, 0x1f5fa8, 'i', True); letters(k, fr, s, 7.72, 'KAIVOKATU' if w < 2.5 else 'METRO  M', 0.17, 0xffffff, 0.31, 'lamp', 0, BOLD, True)
for d in H.doors[:5]:
    a, b = 10 - d['line'].p(d['s'])[0] - d['w'] / 2, 10 - d['line'].p(d['s'])[0] + d['w'] / 2
    for s, e in ((a, -1), (b, 1)): fr.block(k, 'lit wood', s - 0.09, s + 0.09, -1.4, 0.12, F0, 7.2, DARKWOOD, 'tb')
    m = Line(fr.p(a + 0.1, 0.2), fr.p(a + 0.1, 0.2 + d['w'] / 2 - 0.1), (-1, 0)); m2 = Line(fr.p(b - 0.1, 0.2), fr.p(b - 0.1, 0.2 + d['w'] / 2 - 0.1), (1, 0))
    for m in (m, m2):
        m.block(k, 'lit wood', 0, m.L, -0.07, 0, F0 + 0.05, F0 + 0.8, DARKWOOD, 'b')
        for y in (F0 + 0.8, F0 + 1.3, F0 + 1.85, F0 + 2.45): m.block(k, 'lit wood', 0, m.L, -0.07, 0, y, y + 0.12, DARKWOOD, '')
        for i in range(3): s = (m.L - 0.12) * i / 2; m.block(k, 'lit wood', s, s + 0.12, -0.07, 0, F0 + 0.05, F0 + 2.55, DARKWOOD, 'b')
        post(*m.p(m.L / 2, -0.03), m.L / 2, 0.08, F0 + 2.6, m.d)
piers = [-10] + [q for d in H.doors[:5] for q in (d['line'].p(d['s'])[0] - d['w'] / 2, d['line'].p(d['s'])[0] + d['w'] / 2)] + [10]
for a, b in sorted((min(p), max(p)) for p in zip(sorted(piers)[::2], sorted(piers)[1::2])):
    if b - a > 0.1: face(k, 'lit wood' if max(-a, b) < 9 else 'lit render', fr, sheet(10 - b, 10 - a, F0, 7.2), 1.5, DARKWOOD if max(-a, b) < 9 else GOLDEN, 0.02); post((a + b) / 2, -0.75, (b - a) / 2, 0.75, 7.3)
for s0, s1 in ((0, 0.6), (19.4, 20)): fr.block(k, 'lit marble', s0, s1, 0.02, 0.08, F0, F0 + 1.15, OLIVE, 'iaz')
for sg in (-1, 1):
    l = Line((sg * 10, -29), (sg * 10, -1.5), (-sg, 0)); A = sheet(3.5, 15.0, F0, VY - 0.5)                    # (each side: the bay, three tall panels with a lit ticket window under each)
    small = [arch(s, 1.25, F0 + 1.35, F0 + 2.35) for s in (18.1, 20.9, 23.7)]
    face(k, 'lit render', l, sheet(0, 27.5, F0, VY).difference(unary_union([A, *small])), 2.4, GOLDEN); l.block(k, 'lit render', 0, 27.5, 0, 0.22, VY - 0.38, VY, CREAM, 'iaz')
    for i in range(46): s = 0.3 + 0.6 * i; l.block(k, 'lit render', s, s + 0.26, 0, 0.16, VY - 0.66, VY - 0.38, CREAM, 'itb')      # (its row of teeth, along the bay too)
    for a, b in ((2.3, 3.4), (15.1, 16.3), (26.0, 27.3)): l.block(k, 'lit render', a, b, 0, 0.1, F0 + 1.1, VY - 0.7, dim(GOLDEN, 1.04), 'itb'); [l.block(k, 'lit render', a + (b - a) * (i + 0.5) / 3 - 0.1, a + (b - a) * (i + 0.5) / 3 + 0.1, 0.1, 0.17, F0 + 1.4 + 0.42 * j, F0 + 1.62 + 0.42 * j, CREAM, 'ib') for i in range(3) for j in range(17)]
    for w in small:
        c = w.centroid.x; reveal(k, l, w, 0, 0.3, 0x8a6a2c); face(k, 'lamp', l, w, 3, lambda u, v, y: mixed(0xe0a52e, 0xf6d27a, (y - F0 - 1.3) / 2), -0.3, True); band(k, l, w, 0.12, 0x9a7a44, open_foot=False); H.lamps.append((*l.p(c, 0.5), F0 + 2.0, 0.7)); l.block(k, 'lit wood', c - 0.8, c + 0.8, 0, 0.4, F0 + 1.15, F0 + 1.23, DARKWOOD, 'i')
        for x in (c - 1.2, c + 1.2): l.block(k, 'lit render', x - 0.09, x + 0.09, 0, 0.09, F0 + 3.6, VY - 0.7, CREAM, 'itb')      # (a tall panel's frame and its bars)
        l.sheet(k, 'lit render', c - 1.1, c + 1.1, F0 + 3.7, VY - 0.7, dim(GOLDEN, 0.9), 0.012); l.block(k, 'lit render', c - 1.2, c + 1.2, 0, 0.12, F0 + 3.5, F0 + 3.72, CREAM, 'iaz')
        for x in (-0.55, 0, 0.55): l.block(k, 'lit render', c + x - 0.045, c + x + 0.045, 0.01, 0.06, F0 + 3.72, VY - 0.7, CREAM, 'itb')
        for x in (c - 1.35, c + 1.35): l.block(k, 'lit metal', x - 0.09, x + 0.09, 0, 0.22, F0 + 3.0, F0 + 3.3, INK, 'i'); l.sheet(k, 'lamp', x - 0.05, x + 0.05, F0 + 3.05, F0 + 3.25, 0xffd890, 0.23, True)
    for a, b in ((0, 3.5), (15.0, 27.5)): inner(k, l, a, b, F0, F0 + 1.1, 'lit marble', OLIVE, 2.2, (), 0.1); l.block(k, 'lit marble', a, b, 0, 0.14, F0 + 1.1, F0 + 1.18, dim(OLIVE, 1.2), 'iaz')
    for s in (3.5, 15.0):                                                                                   # (the bay's two sides, its flat ceiling with sunk rings)
        m = Line(l.p(s), l.p(s, -(BAY - 10)), (0, 1 if s < 9 else -1)); inner(k, m, 0, BAY - 10, F0, VY - 0.5, 'lit render', GOLDEN); inner(k, m, 0, BAY - 10, F0, F0 + 1.1, 'lit marble', OLIVE, 2, (), 0.06)
        for i in range(2): [m.block(k, 'lit render', 0.4 + 0.45 * i, 0.62 + 0.45 * i, 0, 0.07, F0 + 1.4 + 0.42 * j, F0 + 1.62 + 0.42 * j, CREAM, 'ib') for j in range(17)]
    for v in (-22.4, -19.75, -17.1): ring(k, sg * 12.2, v, VY - 0.6, 0.55, 0xffe6b8, 16, VY - 0.5)
    bk = Line((sg * BAY, -25.5), (sg * BAY, -14.0), (-sg, 0)); B = arch(5.75, 9.6, F0, F0 + 2.9, n=20)            # (the half-round arch at its back)
    face(k, 'lit render', bk, sheet(0, 11.5, F0, VY - 0.5).difference(B), 2.4, GOLDEN); band(k, bk, B, 0.25, CREAM, thick=0.12); studded(bk, 5.75, F0 + 2.9, 5.35, 30, CREAM)
    for a, b in ((0, 0.9), (10.6, 11.5)): inner(k, bk, a, b, F0, F0 + 1.1, 'lit marble', OLIVE, 2, (), 0.06)
    H.lamps.append((sg * 12.0, -19.75, 11.6, 5.0))
    if sg > 0:                                                                                              # (the restaurant behind its dark screen: doors, a red band with its name, slim bars)
        reveal(k, bk, B, 0, 0.6, CREAM, foot=False); face(kit('near'), 'clear', bk, B, 5, 0x5a6f74, -0.5); both(bk.p(0.95), bk.p(10.55), bk.n, 12)
        for i in range(13): s = 0.95 + 9.6 * i / 12; bk.block(k, 'lit metal', s - 0.05, s + 0.05, -0.6, -0.42, F0, F0 + 2.9 + math.sqrt(max(0.02, 4.8 ** 2 - (s - 5.75) ** 2)), INK, 'tb')
        for y in (F0 + 2.55, F0 + 3.35): bk.block(k, 'lit metal', 0.95, 10.55, -0.6, -0.4, y, y + 0.12, INK, 'az')
        for y in (F0 + 4.8, F0 + 6.2): h = math.sqrt(4.8 ** 2 - (y - F0 - 2.9) ** 2); bk.block(k, 'lit metal', 5.75 - h, 5.75 + h, -0.56, -0.44, y, y + 0.08, INK, 'az')
        bk.block(k, 'paint', 1.0, 10.5, -0.4, -0.34, F0 + 2.67, F0 + 3.35, 0x2c211c, 'i'); letters(k, bk, 5.75, F0 + 2.78, 'GRILLI', 0.46, 0xff5a3c, -0.32, 'lamp', 0, HEAVY, True)
        for a in (2.6, 5.75, 8.9):
            for e in (-1, 1): bk.block(k, 'lit wood', a + e * 0.62 - 0.55, a + e * 0.62 + 0.55, -0.62, -0.38, F0, F0 + 0.9, DARKWOOD, 'b')
    else: reveal(k, bk, B, 0, 0.6, CREAM, foot=False)
with level(F0, 9.5): Shop([(BAY + 0.7, -14.9), (BAY + 0.7, -24.6), (27.5, -24.6), (27.5, -14.9)], 'cafe', '', 0xb5653a, looks=('', 'wall', 'wall', 'wall'), floor=0x4e4038, wall=0xb58a62, lamp=1.2)
ba = Line((-10, -29), (10, -29), (0, 1)); D0, D1 = arch(10, 6.8, F0, F0 + 3.6, 0.01, 2), arch(10, 11.4, 10.6, 13.0, n=20)               # (the back wall: the way to the trains under a level head, a blind half-round over it)
face(k, 'lit render', ba, sheet(0, 20, F0, VY).union(lune(0, 20, VY, VR, 20)).difference(D0).difference(D1), 2.6, GOLDEN); band(k, ba, D1, 0.35, CREAM, thick=0.14); window(k, ba, D1, 0.45, CREAM, bars=(19, 9), bar=0x3b3a3c, thick=0.06, tone=(0xc9a878, 0xe8d0a0), glow=2.0)
for r, n in ((6.35, 34), (6.85, 37)): studded(ba, 10, 13.0, r, n, CREAM)
reveal(k, ba, D0, 0, 1.6, CREAM, foot=False); band(k, ba, D0, 0.3, CREAM, thick=0.12); ba.block(k, 'paint', 7.0, 13.0, 0.13, 0.25, F0 + 3.75, F0 + 4.3, 0x1f5fa8, 'i', True); letters(k, ba, 10, F0 + 3.9, 'LAITURIT  PLATFORMS  1-19', 0.24, 0xffffff, 0.26, 'lamp', 0, BOLD, True)
ba.block(k, 'lit render', 0, 20, 0, 0.2, F0 + 4.75, F0 + 5.1, CREAM, 'iaz'); studs(ba, 0.4, 5.8, F0 + 5.2, F0 + 5.9, 12, 2, CREAM); studs(ba, 14.2, 19.6, F0 + 5.2, F0 + 5.9, 12, 2, CREAM)
for a, b in ((0, 6.3), (13.7, 20)): inner(k, ba, a, b, F0, F0 + 1.1, 'lit marble', OLIVE, 2.2, (), 0.1); ba.block(k, 'lit marble', a, b, 0, 0.14, F0 + 1.1, F0 + 1.18, dim(OLIVE, 1.2), 'iaz')
for v in (-5.2, -11.6, -18.0, -24.4): horns(0, v, 11.3, VY + VR - 0.1)
for sg in (-1, 1): horns(sg * 6.6, -19.75, 10.6, VY + 5.6, 0.9, 10)
# (the stairs down to the metro in the middle, moving ones at both sides, between parapets of dark wood: up them one comes out looking at the way to the trains)
W2, V0, V1 = 2.35, -15.6, -7.6; well_ = box(-W2, V0, W2, V1); H.cuts.append(well_); foot = F0 - 0.17 * 18
for i in range(18): z = F0 - 0.17 * (i + 1); k.box('lit polished', -1.1, 1.1, V0 + 0.3 * i, V0 + 0.3 * (i + 1), z - 0.2, z, 0x8d9298, 'wes')
k.box('lit polished', -W2, W2, V0 + 5.4, V1, foot - 0.1, foot, 0x6c6660, 'wensb')
for sg in (-1, 1):
    for i in range(18): z = F0 - 0.17 * (i + 1) + 0.03; k.box('lit metal', sg * 1.3, sg * 2.15, V0 + 0.3 * i, V0 + 0.3 * (i + 1), z - 0.2, z, 0x55585e, 'wes')
    for u in (1.2, 2.25): k.bar('lit wood', (sg * u, V0 + 0.1, F0 + 0.42), (sg * u, V0 + 5.6, foot + 0.55), 0.12, 0.95, DARKWOOD, 'az'); k.bar('lit metal', (sg * u, V0, F0 + 0.95), (sg * u, V0 + 5.6, foot + 1.08), 0.13, 0.07, 0xa8803e, 'az')
    inner(k, Line((sg * W2, V0), (sg * W2, V1), (-sg, 0)), 0, V1 - V0, foot, F0 + 0.05, 'lit render', 0xcfc4ae, 2.0, ()); wood = Line((sg * (W2 + 0.12), V0), (sg * (W2 + 0.12), V1 + 0.1), (sg, 0))
    for y in range(6): wood.block(k, 'lit wood', 0, wood.L, -0.12, 0.1 + 0.02 * (y % 2), F0 + 0.17 * y, F0 + 0.17 * y + 0.16, dim(DARKWOOD, 1.0 + 0.12 * (y % 2)), 'b')
    wood.block(k, 'lit wood', -0.05, wood.L + 0.05, -0.18, 0.2, F0 + 1.02, F0 + 1.1, 0x6b4630); post(*wood.p(wood.L / 2), wood.L / 2, 0.2, F0 + 1.5, wood.d)
hd = Line((-W2 - 0.2, V1 + 0.12), (W2 + 0.2, V1 + 0.12), (0, 1))
for y in range(6): hd.block(k, 'lit wood', 0, hd.L, -0.12, 0.1 + 0.02 * (y % 2), F0 + 0.17 * y, F0 + 0.17 * y + 0.16, dim(DARKWOOD, 1.0 + 0.12 * (y % 2)), 'b')
hd.block(k, 'lit wood', -0.05, hd.L + 0.05, -0.18, 0.2, F0 + 1.02, F0 + 1.1, 0x6b4630); post(0, V1 + 0.12, W2 + 0.2, 0.2, F0 + 1.5); both((-W2, V0), (W2, V0), (0, 1), F0 + 1.5)
sw = Line((-W2, V1), (W2, V1), (0, -1)); inner(k, sw, 0, 2 * W2, foot, F0 + 0.05, 'lit render', 0xcfc4ae, 2.0, ()); sw.block(k, 'lamp', 0.3, 2 * W2 - 0.3, 0.02, 0.08, F0 - 1.2, F0 - 0.4, 0x4f86d8, 'i', True); H.lamps.append((0, V1 - 1.6, F0 - 1.4, 2.5))
for u, v, w in ((7.6, -5.2, (0, 1)), (-7.6, -5.2, (0, 1)), (8.8, -27.3, (1, 0)), (-8.4, -27.3, (1, 0))): bench(k, u, v, w, 2.0, 0x6b4630, True)

# ---------------------------------------------------------------- the old ticket hall, a restaurant now
OY, OR, OE = 8.9, 3.3, -BAY - 0.6; barrel(k, (-44.5, -19.5), (OE, -19.5), 7.3, OY, OR, CREAM, n=14, step=2.4); ol = Line((-44.5, -19.5), (OE, -19.5), (0, 1)); GREEN = 0x2f5e4c; at_ = [1.6 + 5.3 * i for i in range(6)]
for i, s in enumerate(at_):                                                                                 # (the beams: their under side in waves, a hollow every metre or so)
    rib(k, ol, s, 0.85, 7.3, OY, OR, 0xf0e8d2, 28, 0.42); rib(k, ol, s, 0.45, 7.3, OY, OR, 0xf0e8d2, 28, 0.62)
for i in range(5):
    for o in (-3.4, 0, 3.4):
        y = OY + OR * math.sqrt(1 - (o / 7.3) ** 2) - 0.14; k.lathe('lit render', *ol.p(at_[i] + 2.65, o), [(0.95, y), (0.75, y + 0.02), (0.7, y + 0.14)], 0xf0e8d2, 16, cap=False); spots(k, disc(ol.p(at_[i] + 2.65, o)[0], ol.p(at_[i] + 2.65, o)[1], 0.35, 8), 0.6, 4.0, 0.13, y - 0.02) if o or i % 2 else None
    H.lamps += [(*ol.p(at_[i] + 2.65, e * 5.9), OY - 1.9, 1.5) for e in (-1, 1)]
wn = Line((-44.5, -12.2), (OE, -12.2), (0, -1)); no = Line((-44.5, -26.8), (OE, -26.8), (0, 1)); big = lambda W_, l: l.difference(unary_union(W_)) if W_ else l
wins = [arch(s + 2.65, 3.5, F0 + 1.3, OY - 0.35, 0.01, 2) for s in at_[:5]]; face(k, 'lit render', wn, big(wins, sheet(0, wn.L, F0, OY + 1.2)), 2.4, CREAM)
for w in wins: window(k, wn, w, 0.5, CREAM, bars=(5, 7), bar=0xe4dcc8, thick=0.09, glow=1.8)
nich = [arch(s + 2.65, 3.5, F0 + 2.6, OY - 0.35, 0.01, 2) for s in at_[1:5]]; pas = arch(3.4, 5.0, F0, 6.6, 1.6)
face(k, 'lit render', no, big([*nich, pas], sheet(0, no.L, F0, OY + 1.2)), 2.4, CREAM); reveal(k, no, pas, 0, 0.6, CREAM, foot=False)
for w in nich:
    reveal(k, no, w, 0, 0.3, CREAM); face(k, 'lit render', no, w, 2, 0xe2d6bb, -0.3); x0, y0, x1, y1 = w.bounds
    for i in range(9): x = x0 + (x1 - x0) * (i + 0.5) / 9; no.block(k, 'lit render', x - 0.09, x + 0.09, -0.3, -0.18, y0, y1, 0xf0e8d2, 'itb')      # (fluted fields)
for i, s in enumerate(at_):
    for l in (wn, no):                                                                                      # (the pillars: half round, of dark green glazed tiles from the floor to the beams)
        if l is no and 0.9 < s < 5.9: continue
        u, v = l.p(s, 0.12); k.lathe('lit glazed', u, v, [(0.5, F0), (0.5, OY - 0.6)], GREEN, 16, cap=False); k.lathe('lit render', u, v, [(0.5, OY - 0.6), (0.62, OY - 0.45), (0.62, OY - 0.2), (0.8, OY + 0.1)], 0xf0e8d2, 16, cap=False); post(u, v, 0.6, 0.6, OY)
west_ = Line((-44.5, -26.8), (-44.5, -12.2), (1, 0)); WA = arch(7.3, 7.0, 6.2, 8.2)
face(k, 'lit render', west_, sheet(0, 14.6, F0, OY).union(lune(0, 14.6, OY, OR)).difference(WA), 2.4, CREAM); window(k, west_, WA, 0.6, CREAM, bars=(12, 9), bar=0x3b3a3c, thick=0.06, glow=2.4); dial(k, west_, 7.3, 9.9, 0.5, -0.4)
ea = Line((OE, -26.8), (OE, -12.2), (-1, 0)); EA = arch(7.05, 9.6, F0, F0 + 2.9, n=20); face(k, 'lit render', ea, sheet(0, 14.6, F0, OY).union(lune(0, 14.6, OY, OR)).difference(EA), 2.4, CREAM); band(k, ea, EA, 0.25, 0xf0e8d2, thick=0.12)
for r, n in ((5.35, 30), (5.8, 33), (6.25, 36)): studded(ea, 7.05, F0 + 2.9, r, n, 0xf0e8d2, a0=0.05 if r < 6 else 0.12, a1=math.pi - (0.05 if r < 6 else 0.12))
for a, b in ((-26.8, -24.55), (-14.95, -12.2)): both((OE, a), (OE, b), (1, 0), 13); both((-BAY, max(a, -25.5)), (-BAY, min(b, -14)), (1, 0), 13)
bar_ = Line((-37.5, -25.0), (-16.5, -25.0), (0, 1)); counter(k, bar_, 0, bar_.L, 0x5a3c28, 0x2f3134, -0.4, 0.4, 1.1, 'lit boards', True); goods(k, bar_, 0.4, bar_.L - 0.4, -0.2, F0 + 1.12, 0.32, 0.12, (0x7a9a5c, 0xc9a04c, 0x8a4a3a, 0xd8d2c0, 0x4f6a78)); H.lamps += [(-20, -24.2, 6.6, 1.4), (-27, -24.2, 6.6, 1.4), (-34, -24.2, 6.6, 1.4)]
for i in range(8):                                                                                          # (table lamps with cream shades along the bar)
    u, v = bar_.p(1.4 + 2.6 * i); k.lathe('lit metal', u, v, [(0.09, F0 + 1.1), (0.02, F0 + 1.14), (0.02, F0 + 1.45)], 0xa8803e, 6); k.lathe('lamp', u, v, [(0.2, F0 + 1.42), (0.12, F0 + 1.7)], 0xffdf9e, 8, cap=False)
for i in range(5):
    u = -17.6 - 5.3 * i; sofa(k, u, -13.1, (0, -1), 2.6, 0x2f4a40); table(k, u, -14.1, (1, 0), 1.7, 0.8, 0x8a5f3c); [chair(k, u + q, -14.95, (0, 1), 0x5a3c28) for q in (-0.45, 0.45)]; post(u, -13.9, 1.4, 1.3, F0 + 1.1)
for u, v in ((-43.4, -13.6), (-16.2, -26.0)): plant(k, u, v, 1.9)

# ---------------------------------------------------------------- the way from it to the concourse: dark terrazzo, white walls, oak
for a, b, n in (((-44.5, -35.3), (-44.5, -26.8), (1, 0)), ((-38.3, -30.6), (-38.3, -26.8), (-1, 0))): l = Line(a, b, n); inner(k, l, 0, l.L, F0, 9.0, 'lit render', 0xece6da); inner(k, l, 0, l.L, F0, F0 + 1.1, 'lit polished', 0x7c7268, 2, (), 0.05); l.block(k, 'lit wood', 0, l.L, 0, 0.09, F0 + 1.1, F0 + 1.18, 0xa87a4c, 'iaz')
both((-38.3, -30.6), (-38.3, -26.8), (1, 0), 12); both((-38.3, -26.8), (OE, -26.8), (0, 1), 12)
for v in (-28.4, -31.0, -33.6): k.box('lit render', -44.5, -38.3, v - 0.25, v + 0.25, 8.4, 9.0, 0xe2dccf, 'twe'); spots(k, box(-41.9, v + 0.8, -40.9, v + 1.6), 1.0, 1.6, 0.16, 8.98)

# ---------------------------------------------------------------- the concourse: shops along its south side, windows in pairs over them, kiosks beside the doors to the platforms
so = Line((-38.3, -30.6), (32.7, -30.6), (0, -1)); nl = Line((-36, -53), (32.7, -53), (0, 1)); CY = 13.3; OCHRE, COPPER, DARKBRICK = 0xd8c69c, 0xb58460, 0x5c4038
with level(F0, F0 + 3.7):
    arcade(((-10.4, -30.6), (-38.0, -30.6)), ((-10.4, -27.4), (-38.0, -27.4)), [(8, 'books', 'PIHLAJA', 0x3a2a20), (7, 'food', 'LEIPOMO', 0x3a2a20), (6, 'beauty', 'RUUSU', 0x3a2a20), (7, 'phones', 'LINJA', 0x3a2a20)])
    arcade(((32.5, -30.6), (10.6, -30.6)), ((32.5, -26.2), (10.6, -26.2)), [(8, 'grocery', 'KIOSKI', 0x3a2a20), (7, 'toys', 'MATKAMUISTO', 0x3a2a20), (6, 'pharmacy', 'APTEEKKI', 0x3a2a20)])
WY0, WY1, PITCH = F0 + 4.75, CY - 1.05, 2.5
def windows(l, x0, n, but=()):
    """The windows of a long side, two between each pair of brick pillars, with a fluted pier in the middle of the two."""
    W = [arch(x0 + PITCH * i, 1.35, WY0, WY1, 0.01, 2) for i in range(n)]
    for i, w in enumerate(W):
        window(k, l, w, 0.4, OCHRE, bars=(3, 7), bar=0x3f3c3a, thick=0.06, glow=1.1 if i % 3 == 1 else 0)
        s = x0 + PITCH * (i + 0.5)
        if i % 2: l.block(k, 'lit brick', s - 0.36, s + 0.36, 0, 0.3, F0 + 4.6, CY - 0.75, DARKBRICK, 'itb'); l.block(k, 'lit render', s - 0.5, s + 0.5, 0, 0.42, CY - 1.0, CY - 0.7, CREAM, 'i')
        else: [l.block(k, 'lit render', s + q - 0.09, s + q + 0.09, 0, 0.1, F0 + 4.6, CY - 0.75, CREAM, 'itb') for q in (-0.3, 0, 0.3)]
    l.block(k, 'lit render', 0, l.L, 0, 0.32, F0 + 4.25, F0 + 4.6, CREAM, 'iaz'); return W
gap = arch(38.3, 6.8, F0, 8.0, 0.01, 2); W_ = windows(so, 1.8, 28); face(k, 'lit render', so, sheet(0, 71, F0 + 3.7, CY).difference(unary_union([*W_, gap])), 2.6, OCHRE)
for a, b in ((27.9, 34.9), (41.7, 48.9)): face(k, 'lit render', so, sheet(a, b, F0, F0 + 3.7), 2.6, OCHRE); inner(k, so, a, b, F0, F0 + 1.1, 'lit marble', OLIVE, 2, (), 0.05)
band(k, so, gap, 0.3, CREAM, thick=0.12)
both((-38.3, -30.6), (-10, -30.6), (0, 1), 13)
for a in (-6.7, 6.7): post(a, -29.8, 3.3, 0.8, 13)
for a, b in ((0.3, 27.9), (48.9, 70.8)):                                                                    # (the copper roof over the shops' fronts)
    k.face('lit metal', [so.P(a, 0.0, F0 + 4.1), so.P(b, 0.0, F0 + 4.1), so.P(b, 0.85, F0 + 3.72), so.P(a, 0.85, F0 + 3.72)], COPPER, (0, -0.4, 1)); so.block(k, 'lit wood', a, b, 0.05, 0.85, F0 + 3.56, F0 + 3.72, DARKWOOD, 'it')
holes = [arch(d['line'].p(d['s'])[0] + 36, d['w'], F0, 7.0, 0.01, 2) for d in H.doors if d['name'].startswith('platforms')]; W_ = windows(nl, 1.6, 27)
face(k, 'lit render', nl, sheet(0, 68.7, F0, CY).difference(unary_union([*holes, *W_])), 2.6, OCHRE)
for h in holes:                                                                                             # (a way to the trains: its oak frame, the blue sign, the board of departures over it)
    c = (h.bounds[0] + h.bounds[2]) / 2; band(k, nl, h, 0.3, 0x7a5236, part='lit wood'); nl.block(k, 'paint', c - 2.6, c + 2.6, 0.08, 0.2, 7.35, 7.85, 0x1f5fa8, 'i', True); letters(k, nl, c, 7.49, 'LAITURIT  PLATFORMS', 0.22, 0xffffff, 0.21, 'lamp', 0, BOLD, True)
    nl.block(k, 'lit metal', c - 4.4, c + 4.4, 0.32, 0.62, F0 + 4.65, F0 + 6.45, INK, 'i'); H.lamps.append((*nl.p(c, 1.4), F0 + 5.4, 1.6)); nl.sheet(k, 'lamp', c - 4.3, c + 4.3, F0 + 6.17, F0 + 6.38, 0x3a8fd0, 0.63, True); dial(k, nl, c + 1.7, F0 + 5.5, 0.42, 0.64)
    for r in range(8):
        for x0, x1 in ((-4.2, -3.8), (-3.7, -3.2), (-3.0, -1.6), (-1.3, -0.9), (-0.8, -0.3), (-0.1, 1.05), (2.4, 2.8), (2.9, 4.2)): nl.sheet(k, 'lamp', c + x0, c + x0 + (x1 - x0) * (0.6 + 0.4 * rnd.random()), F0 + 4.76 + 0.17 * r, F0 + 4.85 + 0.17 * r, 0xe9eef2 if x1 - x0 < 0.6 else 0xf3e2a8, 0.63, True)
def kiosk(l, s0, s1, name, deep=2.7):
    """A kiosk against the wall: dark wood below, glass with what it sells, its name on a dark band, a copper roof that leans out; its outer corners cut."""
    P = [l.p(*q) for q in ((s0, 0), (s0, deep - 0.8), (s0 + 0.8, deep), (s1 - 0.8, deep), (s1, deep - 0.8), (s1, 0))]
    for f in sides(P):
        if abs(l.off(*f.p(f.L / 2))) < 0.01: continue
        f.block(k, 'lit wood', 0, f.L, -0.1, 0, F0, F0 + 0.95, DARKWOOD, 'iazb'); f.block(k, 'lit wood', -0.03, f.L + 0.03, -0.3, 0.06, F0 + 0.95, F0 + 1.02, 0x7a5236, 'i'); f.sheet(kit('near'), 'clear', 0, f.L, F0 + 1.02, F0 + 2.6, 0x5a6f74, -0.03); both(f.a, f.b, f.n, F0 + 3)
        f.block(k, 'paint', -0.05, f.L + 0.05, -0.1, 0.12, F0 + 2.6, F0 + 3.05, 0x2f211a, 'i'); n = max(1, round(f.L / 1.3))
        for i in range(n + 1): s = f.L * i / n; f.block(k, 'lit wood', s - 0.05, s + 0.05, -0.1, 0.03, F0 + 1.02, F0 + 2.6, 0x7a5236, 'tb')
        k.face('lit metal', [f.P(-0.15, 0.45, F0 + 3.05), f.P(f.L + 0.15, 0.45, F0 + 3.05), f.P(f.L - 0.3, -0.7, F0 + 3.7), f.P(0.3, -0.7, F0 + 3.7)], COPPER, (*f.n, 1.2)); k.face('lit metal', [f.P(-0.15, 0.45, F0 + 3.05), f.P(f.L + 0.15, 0.45, F0 + 3.05), f.P(f.L, 0, F0 + 3.05), f.P(0, 0, F0 + 3.05)], dim(COPPER, 0.8), (0, 0, -1))
        if f.L > 3: letters(k, f, f.L / 2, F0 + 2.7, name, 0.26, 0xffe2a4, 0.13, 'lamp', 0, BOLD, True); goods(k, f, 0.3, f.L - 0.3, -0.28, F0 + 1.03, 0.3, 0.2, SHELVES['food'][2])
    Q = Polygon(P); tiles(k, 'lit metal', Q.buffer(-0.7, join_style=2), F0 + 3.7, 4, COPPER, 1); tiles(k, 'lit render', Q, F0 + 2.62, 4, 0xe6dcc6, -1); l.block(k, 'lit wood', s0, s1, 0.02, 0.3, F0, F0 + 2.6, 0x6b4630, 'iazbt'); c = (s0 + s1) / 2
    for r in range(4): goods(k, l, s0 + 0.3, s1 - 0.3, 0.42, F0 + 0.75 + 0.45 * r, 0.3, 0.16, SHELVES[('food', 'toys', 'books', 'food')[r]][2])
    H.lamps.append((*l.p(c, deep * 0.55), F0 + 2.4, 3.2))
d0, d1 = sorted((h.bounds[0], h.bounds[2]) for h in holes)
for a, b, n in ((d0[0] - 8.3, d0[0] - 1.0, 'KAHVILA'), (d0[1] + 1.0, d0[1] + 7.4, 'LEHTIPISTE'), (d1[0] - 7.6, d1[0] - 1.0, 'KUKKA'), (d1[1] + 1.0, d1[1] + 8.4, 'KAHVI & PULLA')): kiosk(nl, max(0.6, a), b, n)
for s in (50.0, 57.5, 65.0): nl.block(k, 'lit wood', s - 1.9, s + 1.9, 0.02, 0.1, F0 + 0.9, F0 + 3.4, 0x7a5236, 'i'); nl.sheet(k, 'lamp', s - 1.75, s + 1.75, F0 + 1.05, F0 + 3.25, lambda u, v, y: mixed(0x3f6f86, 0xe9d2a0, (y - F0 - 1) / 2.3), 0.11, True); H.lamps.append((*nl.p(s, 0.8), F0 + 2.2, 0.8))
for i in range(28): u = -35.0 + 2.5 * i; k.box('lit render', u - 0.2, u + 0.2, -53, -30.6, CY - 0.75, CY, TAN, 'tns')
for i in range(14):                                                                                         # (between the beams flat lamps, in three rows)
    u = -33.75 + 5.0 * i
    for v in (-36.0, -42.0, -48.0): k.box('lamp', u - 0.22, u + 0.22, v - 0.75, v + 0.75, CY - 0.72, CY - 0.6, 0xfff1d8, 't', True); H.lamps.append((u, v, CY - 1.7, 3.0))
for u, v in ((-9.6, -34.2), (-29.0, -41.8), (12.0, -41.8), (24.0, -41.8)): bench(k, u, v, (1, 0), 3.0, 0x7a5236); bench(k, u, v + 0.6, (1, 0), 3.0, 0x7a5236)
for u in (9.6, 11.0):                                                                                       # (ticket machines, bins)
    k.box('lit metal', u - 0.4, u + 0.4, -33.0, -32.4, F0, F0 + 1.75, 0x2f4a3c); k.box('lamp', u - 0.26, u + 0.26, -33.03, -33.0, F0 + 1.0, F0 + 1.45, 0xbfe0d0, 's', True); post(u, -32.7, 0.45, 0.35, F0 + 1.8)
for u, v in ((-24.5, -34.4), (4.9, -34.6), (17.5, -47.6)): k.lathe('lit metal', u, v, [(0.28, F0), (0.28, F0 + 0.95), (0.2, F0 + 1.0)], 0x2f3134, 10); post(u, v, 0.3, 0.3, F0 + 1)
for u, v in ((-36.8, -51.6), (31.5, -51.6)): plant(k, u, v, 2.1)

# ---------------------------------------------------------------- the hall under the western arch
WY = 9.6; barrel(k, (-59.65, -44.0), (-36, -44.0), 8.65, WY, 5.6, GOLDEN, n=18, step=2.4, part='lit limestone'); wl = Line((-59.65, -44.0), (-36, -44.0), (0, 1))
for s in (6, 12, 18): rib(k, wl, s, 0.8, 8.65, WY, 5.6, CREAM, 14, 0.35)
wd = Line((-58.3, -52.7), (-58.3, -35.3), (1, 0)); DW, GW = arch(8.7, 4.6, F0, 6.8, 0.01, 2), arch(8.7, 8.9, 8.4, 10.3)
face(k, 'lit render', wd, sheet(0, 17.4, F0, WY).union(lune(0.05, 17.35, WY, 5.6)).difference(DW).difference(GW), 2.4, GOLDEN); window(k, wd, GW, 0.4, CREAM, bars=(10, 6), bar=0x4a3b2c, thick=0.1, glow=4.0); band(k, wd, DW, 0.4, BROWN); post(-59.0, -36.0 - 2.85, 0.7, 2.85 + 0.0, 7); post(-59.0, -49.5, 0.7, 3.2, 7)
for l in (Line((-59.65, -35.3), (-44.5, -35.3), (0, -1)), Line((-59.65, -52.7), (-36, -52.7), (0, 1))): inner(k, l, 1.3, l.L, F0, WY, 'lit render', GOLDEN); inner(k, l, 1.3, l.L, F0, F0 + 1.1, 'lit marble', OLIVE, 2, (), 0.08); l.block(k, 'lit render', 1.3, l.L, 0, 0.25, WY - 0.4, WY, CREAM, 'iaz')
lk = Line((-44.5, -35.3), (-36, -35.3), (0, -1)); LK = arch(3.1, 5.2, F0, 6.6, 1.6); face(k, 'lit render', lk, sheet(0, 8.5, F0, WY).difference(LK), 2.4, GOLDEN); band(k, lk, LK, 0.35, CREAM); both((-38.3, -35.3), (-36, -35.3), (0, 1), 12); both((-38.3, -35.3), (-38.3, -30.6), (1, 0), 12); inner(k, Line((-38.3, -35.3), (-38.3, -30.6), (-1, 0)), 0, 4.7, F0, 9.0, 'lit render', CREAM); both((-36, -35.3), (-36, -30.6), (1, 0), 12); inner(k, Line((-36, -35.3), (-36, -30.6), (1, 0)), 0, 4.7, F0, CY, 'lit render', CREAM)
en = Line((-36, -53), (-36, -35.3), (1, 0)); face(k, 'lit render', en, sheet(0, 17.7, WY - 0.2, CY).difference(lune(0.4, 17.6, WY, 5.55).intersection(box(0, 0, 30, CY))), 2.4, CREAM)
for u in (-52.5, -43.5): horns(u, -44.0, 10.4, WY + 5.3, 1.05)

# ---------------------------------------------------------------- the eastern hall, down to the porch
EY = 12.6
for l in (Line((32.7, -38.3), (52.8, -38.3), (0, -1)), Line((32.7, -55.3), (52.8, -55.3), (0, 1))):
    inner(k, l, 0, 20.1, 2.4, EY, 'lit render', CREAM, 2.0, (1.2,)); l.block(k, 'lit render', 0, 20.1, 0, 0.25, EY - 0.5, EY, 0xd9c49c, 'iaz')
    for s in (4.5, 10.0, 15.5): window(k, l, sheet(s - 1.3, s + 1.3, 7.2, 11.2), 0.3, CREAM, o=0.32, bars=(5, 8), bar=0x3f3c3a, thick=0.06, glow=1.2); band(k, l, sheet(s - 1.3, s + 1.3, 7.2, 11.2), 0.22, CREAM, 0.0, 0.32, open_foot=False)
eg = Line((51.8, -38.3), (51.8, -55.3), (-1, 0)); OPE = [arch(1.9 + 3.3 * i, 2.75, 2.4, 11.8, 0.01, 2) for i in range(5)]
face(k, 'lit render', eg, sheet(0, 17, 2.4, EY).difference(unary_union(OPE)), 2.2, 0xcbbfa8)
for i in range(6): s0, s1 = (0 if i == 0 else 1.9 + 3.3 * (i - 1) + 1.375), (17 if i == 5 else 1.9 + 3.3 * i - 1.375); post(*eg.p((s0 + s1) / 2, -0.5), (s1 - s0) / 2, 0.5, 11.9, eg.d)
eb = Line((32.7, -55.3), (32.7, -38.3), (-1, 0)); face(k, 'lit render', eb, sheet(0, 17, 9.6, CY), 2.4, CREAM); inner(k, Line(eb.a, (32.7, -53), (1, 0)), 0, 2.3, F0, 9.6, 'lit render', CREAM); k.box('lit render', 32.5, 32.9, -53, -38.3, 9.2, 9.6, 0xd9c49c, 'we'); face(k, 'lit render', Line(eb.a, eb.b, (1, 0)), sheet(0, 17, 9.6, EY), 2.4, CREAM)
pi_ = Line((32.7, -38.3), (32.7, -30.6), (-1, 0)); inner(k, pi_, 0, 7.7, F0, CY, 'lit render', CREAM); inner(k, pi_, 0, 7.7, F0, F0 + 1.1, 'lit marble', OLIVE, 2, (), 0.08)
for u in (37.5, 44.5):
    for v in (-42.5, -51.0): globes(k, u, v, 9.6, EY, 0.36, power=3.2, col=0xffedcc)

# ---------------------------------------------------------------- from afar: the lit sheets in its doors
for d in H.doors: gate(d, leaves=False, thick=1.4 if d['line'] is SOUTH else 1.0 if d['line'] is EAST else 0.9 if d['line'] is WEST else 0.35, glow=(0x6a4e34, 0xd2a468, 0xb98a50))
end(power=1.35)
