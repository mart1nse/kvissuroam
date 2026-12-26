"""The Swedish Gate (Torņa iela 11 and 13), the one gate left of Riga's town wall: an arch of 1698 broken through the house between two others, open again for whoever drives there;
grey green Torņa 13 with its white corner stones and iron bound windows, rough brown Torņa 11 with geraniums, the small houses of Aldaru iela behind. The plan and the roofs off the
city's 3D model (all one house to it, 498), the fronts on Torņa iela off street photographs; the backs, which none shows, made up in the same kind.

    /tmp/bv/bin/python tools/riga/blender/zviedruvarti.py
"""
import math

from shapely.geometry import Polygon

from riga import Kit, Site, dim
import parts
from brickwork import big, brickwork, ring_, small
from flatwork import fill, letters, plate
from squarekit import drape
from oldhouse import IRON, LEADEN, NIGHT, TILE, WHITE, oldhouse

parts.hold(0.9)
O = (466.0, 13.0); FOOT = 4.6; PI = math.pi; NORTH, SOUTH = 6.27, 5.25                                 # (the ground before Torņa iela and behind)
S = Site('zviedruvarti', O, 5.7); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 0, f)               # (u to the east, v to the south)
W_ = brickwork(S, t, FOOT=FOOT); wall = W_.wall; H = oldhouse(k, f, t); casements, pitch = H.casements, H.pitch
w = lambda x, z, *y: (x - O[0], z - O[1], *y)
GREY, BAND, BASE, BROWN, RUBBLE, CREAM, OCHRE, PEACH, BARN = 0x9fa899, 0xcbc6b6, 0x687468, 0xa88a74, 0x9a8e7c, 0xd9cfb9, 0xd3bd8e, 0xcfa98c, 0x7d7668
S.house(498, 460, 12, hide=True, r=30); S.house(498, 483, 26, hide=True, r=12)


def shut(F, s, wd, y0, y1, n=2, m=2, apron=None, lit=False):
    """No 13's windows: white sashes in a dark frame bound with iron, a pale band round them and a pale panel below."""
    o = casements(F, s, wd, y0, y1, n, m, case=0.17, cc=BAND, dark=True, lit=lit); F.casing(o, 0.075, 0x4b413b, 0.05, bottom=True)
    if apron: F.box('plaster', s - wd / 2 + 0.05, s + wd / 2 - 0.05, 0, 0.02, apron, y0 - 0.3, BAND, ''); F.box('plaster', s - wd / 2 - 0.05, s + wd / 2 + 0.05, 0, 0.02, apron + 0.1, y0 - 0.4, BAND, '')


def hatch(F, s, wd, y0, y1, rise, chevron=False):
    """An arched door of boards, its boards slanted from the middle, on iron straps."""
    o = F.cut(s, wd, y0, y1, 'seg', rise, 0.1); F.pane(o, o['s0'], o['s1'], y0, y1, 0.1, BARN, 'boards'); small(F)
    if chevron:
        F.box('wood', s - 0.02, s + 0.02, -0.1, -0.08, y0, y1 - 0.02, dim(BARN, 0.6), '')
        for i in range(int((y1 - y0 + wd / 2) / 0.24)):
            for g in (-1, 1):
                a, b = y0 - wd / 2 + 0.24 * i, y0 + 0.24 * i; p, q = (0.0, b), (wd / 2 - 0.03, a)
                if a < y0: p, q = p, (min(wd / 2 - 0.03, b - y0), max(y0, a))
                if b < y1 - 0.05: F.k.bar('wood', F.P(s + g * p[0], -0.085, p[1]), F.P(s + g * q[0], -0.085, q[1]), 0.018, 0.018, dim(BARN, 0.62))
    for y in ((y0 + (y1 - y0) * 0.28, y0 + (y1 - y0) * 0.6)):
        for g in (-1, 1): F.box('metal', *sorted((s + g * (wd / 2 + 0.04), s + g * wd * 0.14)), -0.09, -0.05, y, y + 0.06, IRON, '')
    big(F)


def front(a, b, y1, col, foot=None, base=None, seed=1, **o):
    F = wall(w(*a), w(*b), y1, FOOT, col, 'plaster', seed=seed, **o)
    if foot: F.zone(FOOT, foot, base, 'plaster')
    return F


# ---------------------------------------------------------------- Torņa 13, grey green, two storeys and five dormers
EV = 15.35; F = front((469.15, 6.0), (444.2, 3.5), EV, GREY, 7.3, BASE, 2); X = (2.35, 5.9, 9.1, 11.7, 17.5, 20.3, 23.1)
for i, s in enumerate(X): shut(F, s, 1.22, 8.35, 10.15, apron=7.45, lit=i in (1, 4)); shut(F, s, 1.18, 12.0, 13.7, 2, 1, apron=11.1, lit=i == 5)
shut(F, 14.6, 1.18, 12.0, 13.7, 2, 1, apron=11.1); hatch(F, 5.9, 1.25, 5.9, 7.95, 0.22, True); hatch(F, 2.35, 1.1, 6.3, 7.05, 0.4)
for s in (11.7, 20.3): hatch(F, s, 1.1, 6.3, 7.0, 0.4)
F.box('plaster', 0.4, F.L, 0, 0.03, 10.6, 10.98, BAND, ''); F.quoins(0.0, 1, 7.3, 14.4, BAND, 0.5, 0.42); F.quoins(F.L, -1, 7.3, 14.4, BAND, 0.5, 0.42)
F.mould(0, F.L, 14.45, [(0, 0), (0.06, 0.02), (0.08, 0.16), (0.2, 0.3), (0.22, 0.46), (0.36, 0.62), (0.38, 0.78), (0.0, 0.9)], BAND); [F.pipe(s, 6.35, 14.5, 0x5a4d49) for s in (7.5, 16.0)]
o = F.cut(14.6, 1.35, 6.2, 9.75, 'round', 0.675, 0.3, BAND); F.pane(o, o['s0'], o['s1'], 6.2, 8.95, 0.3, 0x6b4a34, 'wood'); F.pane(o, o['s0'], o['s1'], 8.95, 9.75, 0.3, 0xffd9a0, 'glass', True); F.bars(o, 0.3, 0.2, 0x5a3c2a, [(14.6, 0.06)], [(8.95, 0.12)], 0.08, 'wood'); ring_(F, 14.6, 9.075, 0.675, 1.0, 0, PI, 0.12, BAND, 12, 'plaster')      # (its stone doorway)
for g in (-1, 1): F.box('plaster', *sorted((14.6 + g * 0.675, 14.6 + g * 1.0)), 0, 0.12, 6.2, 8.95, BAND, 'b'); F.box('plaster', *sorted((14.6 + g * 0.62, 14.6 + g * 1.08)), 0, 0.2, 8.9, 9.1, dim(BAND, 1.06), ''); [F.box('wood', *sorted((14.6 + g * 0.1, 14.6 + g * 0.56)), -0.3, -0.26, a, b, 0x7d5840, '') for a, b in ((6.4, 7.2), (7.4, 8.7))]
F.box('stone', 13.7, 15.5, 0, 0.5, 5.8, 6.4, 0xa9a398, 'b')
for s in (0.95, 10.4, 16.55): H.lamp(F, s, 9.75)
for i, s in enumerate((3.4, 8.0, 12.6, 17.2, 21.8)): H.dormer(F, s, 0.75, 1.5, 15.7, 17.5, 1.9, CREAM, TILE, lit=i == 2)
F.box('paint', 1.35, 1.95, 0, 0.03, 8.9, 9.08, 0x3a3c40, ''); F.done(ends='', cap=False)
G = front((465.45, 16.8), (468.7, 10.55), [(0, 14.3), (5.85, 21.7), (7.045, 20.6)], CREAM, seed=3); G.done(ends='', cap=False); G = front((468.7, 10.55), (469.15, 6.0), [(0, 20.6), (4.572, EV)], CREAM, 7.3, BASE, 4); G.quoins(G.L, -1, 7.3, 14.4, BAND, 0.42, 0.42); H.anchor(G, 3.4, 11.6, 0.6); G.done(ends='', cap=False)
pitch(w(469.15, 6.0, EV), w(444.2, 3.5, EV), w(468.15, 11.55, 21.7), w(444.4, 11.4, 21.7)); pitch(w(465.45, 16.8, 14.3), w(444.5, 16.8, 14.3), w(468.15, 11.55, 21.7), w(444.4, 11.4, 21.7)); H.ridge(w(468.15, 11.55, 21.7), w(444.4, 11.4, 21.7))
for x, z in ((463, 10.2), (456.6, 12.2), (449.5, 10.4)): H.stack(*w(x, z), 1.0, 0.6, 19.0, 23.0)
F = front((444.5, 16.8), (465.45, 16.8), 14.3, CREAM, 5.9, 0x8b857a, 5)                                # (its back, on Trokšņu iela)
for i in range(6):
    s = 1.9 + i * 3.45
    if i != 3: casements(F, s, 1.05, 6.85, 8.35, 2, 2, lit=i == 4, box=i in (1, 4))
    casements(F, s, 1.05, 10.1, 11.5, 2, 1, lit=i == 1)
hatch(F, 12.25, 1.5, 5.0, 7.5, 0.3, True); H.lamp(F, 10.6, 7.7); F.pipe(20.6, 5.3, 14.1, LEADEN); F.mould(0, F.L, 13.7, [(0, 0), (0.05, 0.02), (0.08, 0.2), (0.24, 0.4), (0.26, 0.55), (0, 0.6)], CREAM); F.done(ends='', cap=False)

# ---------------------------------------------------------------- its western neighbour, three storeys
F = front((444.15, 5.15), (433.35, 5.35), 17.5, OCHRE, 7.2, 0x6f6a62, 6)
for i in range(4): s = 1.4 + i * 2.65; casements(F, s, 1.05, 8.3, 9.9, 2, 2, lit=i == 2); casements(F, s, 1.05, 11.5, 13.1, 2, 2, lit=i == 0); casements(F, s, 1.0, 14.6, 16.0, 2, 1)
F.box('plaster', 0, F.L, 0, 0.04, 10.7, 10.95, WHITE, ''); F.mould(0, F.L, 16.7, [(0, 0), (0.06, 0.02), (0.08, 0.2), (0.3, 0.45), (0.32, 0.7), (0, 0.8)], WHITE); F.pipe(0.15, 6.3, 16.9, LEADEN); F.done(ends='', cap=False)
G = front((444.2, 3.5), (444.5, 16.8), [(0, EV), (7.9, 21.7), (13.303, 14.3)], CREAM, 7.3, BASE, 7); G.done(ends='', cap=False); G = front((433.35, 5.35), (432.6, 18.35), [(0, 17.5), (6.9, 20.4), (13.0216, 13.0)], OCHRE, seed=8); G.done(ends='', cap=False)
F = front((432.6, 18.35), (444.5, 16.8), 13.0, OCHRE, 5.9, 0x8b857a, 9); [(casements(F, 1.6 + 2.9 * i, 1.0, 6.9, 8.4, 2, 2, lit=i == 1), casements(F, 1.6 + 2.9 * i, 1.0, 10.0, 11.5, 2, 2)) for i in range(4)]; F.done(ends='', cap=False)
pitch(w(444.15, 5.15, 17.5), w(433.35, 5.35, 17.5), w(444.45, 12.1, 20.4), w(433.1, 12.2, 20.4)); pitch(w(444.5, 16.8, 13.0), w(432.6, 18.35, 13.0), w(444.45, 12.1, 20.4), w(433.1, 12.2, 20.4)); H.ridge(w(444.45, 12.1, 20.4), w(433.1, 12.2, 20.4)); H.stack(*w(439, 11), 1.0, 0.6, 19.0, 22.2)

# ---------------------------------------------------------------- the gate: a rough wall over a low arch, a passage of old plaster, a steep red roof
N = front((473.3, 10.8), (469.05, 10.6), 15.0, RUBBLE, seed=10); Z = front((465.46, 16.6), (473.55, 16.88), 14.6, CREAM, seed=11); HALF, SPR, RISE = 1.68, 8.55, 1.05
MN, MS = 2.1, 5.5                                                                # (the arch's middle on either wall)
def bow(m, n=12, half=HALF, rise=RISE, spr=SPR): r = (half * half + rise * rise) / (2 * rise); a = math.asin(half / r); return [(m + r * math.sin(-a + 2 * a * i / n), spr + rise - r + r * math.cos(-a + 2 * a * i / n)) for i in range(n + 1)]
for F, m in ((N, MN), (Z, MS)): F.cut(m, 2 * HALF, 4.6, SPR + RISE, 'seg', RISE, 0.02)
P0, P1 = [N.P(s, 0, 0)[:2] for s in (MN + HALF, MN - HALF)], [Z.P(s, 0, 0)[:2] for s in (MS - HALF, MS + HALF)]          # (the passage's two edges: west, east)
for p, q, g in ((P0[0], P1[0], 1), (P0[1], P1[1], -1)):
    k.face('ashlar', [(*p, 4.6), (*q, 4.6), (*q, SPR), (*p, SPR)], 0xa99d8a, (g, 0, 0)); a, b = [(e[0] + O[0], e[1] + O[1]) for e in (p, q)]; S.wall(a, b, top=14.0, both=True)
VN, VS = bow(MN), bow(MS)
for i in range(12): a, b, c, d = N.P(VN[i][0], 0, VN[i][1]), N.P(VN[i + 1][0], 0, VN[i + 1][1]), Z.P(VS[11 - i][0], 0, VS[11 - i][1]), Z.P(VS[12 - i][0], 0, VS[12 - i][1]); k.face('plaster', [a, b, c, d], 0xb7aa94, (0.2 * (6 - i) * -1, 0, -1))
def arch(F, m, col, big_=0.46, o=0.05):
    A, B = bow(m, 13), bow(m, 13, HALF + big_, RISE + big_ * 0.72, SPR)
    for i in range(13):
        j = 0.012 * (1 if i % 2 else -1); c = dim(col, 0.94 + 0.05 * (i * 5 % 3)); q = [A[i], A[i + 1], B[i + 1], B[i]]; ex = 0.1 * (i % 2); q[2], q[3] = [(m + (x - m) * (1 + ex / 3), y + ex * 0.6) for x, y in q[2:]]; plate(F, 'stone', Polygon(q).buffer(-0.012), 0, o + j, c)
    for g in (-1, 1):
        for i in range(8): y0 = 4.95 + 0.45 * i; F.box('stone', *sorted((m + g * HALF, m + g * (HALF + (0.42 if i % 2 else 0.3)))), 0, o + 0.01 * (i % 3), y0 + 0.012, y0 + 0.44, dim(col, 0.93 + 0.05 * (i * 3 % 4) / 2), 'b')
arch(N, MN, 0xa39a86, 0.44); arch(Z, MS, 0xb5aa93, 0.5, 0.1)
sh = Polygon([(MN - 0.3, 10.95), (MN - 0.3, 10.5), (MN - 0.18, 10.3), (MN, 10.2), (MN + 0.18, 10.3), (MN + 0.3, 10.5), (MN + 0.3, 10.95)]); plate(N, 'stone', sh, 0, 0.1, 0xb3a88f); plate(N, 'stone', sh.buffer(-0.08), 0.1, 0.13, 0x8d8470)
casements(N, 3.55, 0.8, 13.0, 13.75, 2, 1, case=0.07, low=0.45); N.box('metal', -0.05, N.L + 0.05, 0.28, 0.36, 14.8, 14.9, LEADEN, ''); H.lamp(N, 4.02, 10.0, 0.5, 0.85); N.done(ends='', cap=False)
for g in (-1, 1): ring_(Z, MS + g * 2.0, SPR + 0.12, 0.0, 0.2, 0, 2 * PI, 0.17, 0x9f947e, 10, 'stone'); ring_(Z, MS + g * 2.0, SPR + 0.12, 0.2, 0.29, 0, 2 * PI, 0.13, 0xc3b8a2, 10, 'stone')      # (the two lions' heads, worn round)
casements(Z, 1.6, 1.0, 10.9, 12.4, 2, 1, box=True); casements(Z, MS - 1.0, 1.0, 11.2, 12.7, 2, 1, lit=True, box=True); casements(Z, MS + 1.0, 1.0, 11.2, 12.7, 2, 1, box=True); casements(Z, 1.6, 1.0, 6.9, 8.4, 2, 2); H.lamp(Z, MS, 10.15, 0.55, 1.05); Z.pipe(7.9, 5.3, 14.4, LEADEN); Z.done(ends='', cap=False)
R0, R1 = w(467.0, 13.6, 19.1), w(477.0, 13.2, 19.1); pitch(w(468.9, 10.6, 15.0), w(473.45, 10.8, 15.0), R0, R1); pitch(w(465.3, 16.65, 14.6), w(479.0, 17.1, 14.8), R0, R1); H.ridge(R0, R1)
S.free(471.1, 13.7, 0, HALF - 0.02, 3.9)
WAY = [(469.3, 10.3), (473.2, 10.4), (472.9, 17.3), (468.9, 17.2)]; drape(S, k, WAY, 0xa39a92, 'setts', 1.2, 0.03); S.clear(*WAY)

# ---------------------------------------------------------------- Torņa 11, rough and brown, low at the gate and higher to the east, geraniums at its windows
F = front((488.85, 8.65), (473.6, 6.85), [(0, 15.2), (7.6, 15.2), (7.6, 12.5), (15.356, 12.5)], BROWN, 6.55, dim(BROWN, 0.8), 12)
casements(F, 10.4, 2.5, 7.5, 8.95, 2, 2, case=0.06, low=0.36, box=True, lit=True); casements(F, 13.25, 0.95, 7.55, 8.65, 2, 1, case=0.05, low=0.36, box=True); casements(F, 10.6, 1.3, 10.35, 11.7, 2, 1, case=0.05); casements(F, 13.2, 1.15, 10.35, 11.7, 2, 1, case=0.05, lit=True)
casements(F, 1.4, 1.5, 7.5, 9.0, 2, 2, case=0.06, box=True); casements(F, 1.4, 1.35, 11.0, 13.3, 2, 3, case=0.06, low=0.3); casements(F, 5.4, 1.35, 11.0, 13.3, 2, 3, case=0.06, low=0.3, lit=True); H.lamp(F, 14.85, 9.7); H.lamp(F, 3.0, 9.3)
o = F.cut(5.4, 1.15, 6.25, 8.7, 'seg', 0.2, 0.26, 0xbcae96); F.pane(o, o['s0'], o['s1'], 6.25, 8.7, 0.26, 0x6b4630, 'wood'); small(F); [F.box('wood', 5.4 + a, 5.4 + b, -0.26, -0.22, y0, y1, 0x84593e, '') for a, b in ((-0.48, -0.06), (0.06, 0.48)) for y0, y1 in ((6.45, 7.15), (7.3, 8.35))]; big(F)
plate(F, 'stone', Polygon([(4.45, 6.2), (4.45, 8.9), (4.6, 9.05), (4.6, 9.45), (6.2, 9.45), (6.2, 9.05), (6.35, 8.9), (6.35, 6.2), (5.975, 6.2), (5.975, 8.52), (5.7, 8.65), (5.4, 8.7), (5.1, 8.65), (4.825, 8.52), (4.825, 6.2)]), 0, 0.1, 0xc4b79e); F.box('stone', 4.4, 6.4, 0, 0.22, 9.45, 9.6, 0xcfc3ab, ''); small(F)
for g in (-1, 1): ring_(F, 5.4 + g * 0.42, 9.08, 0.07, 0.15, 0, 2 * PI, 0.13, 0xa99c84, 8, 'stone'); F.box('stone', *sorted((5.4 + g * 0.62, 5.4 + g * 0.9)), 0.1, 0.16, 6.3, 8.4, 0xb4a78f, '')
big(F); F.box('stone', 4.7, 6.1, 0, 0.35, 5.9, 6.35, 0x9f978a, 'b'); F.box('paint', 7.0, 7.3, 0, 0.03, 7.9, 8.25, 0x6a5b48, '')
F.box('stone', 0.5, 2.5, 0, 0.95, 10.35, 10.55, 0xb3a68f, ''); [F.k.bar('stone', F.P(s, 0, 9.7), F.P(s, 0.8, 10.35), 0.16, 0.16, 0xa6997f) for s in (0.8, 2.2)]; small(F)          # (the little balcony, the flag of Latvia on it)
for a, b in (((0.55, 0.9), (2.45, 0.9)), ((0.55, 0.0), (0.55, 0.9)), ((2.45, 0.9), (2.45, 0.0))):
    F.k.bar('metal', F.P(*a, 11.45), F.P(*b, 11.45), 0.05, 0.05, IRON); n = 14 if a[1] == b[1] else 6
    for i in range(n): u = (i + 0.5) / n; p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); F.k.bar('metal', F.P(*p, 10.55), F.P(*p, 11.45), 0.022, 0.022, IRON)
big(F); F.k.bar('metal', F.P(2.45, 0.9, 11.4), F.P(2.7, 1.75, 12.6), 0.045, 0.045, 0x5b4a3c)
for c0, c1, col in ((0, 0.4, 0x8a1f33), (0.4, 0.6, 0xf1ece4), (0.6, 1.0, 0x8a1f33)):
    fl = lambda e, c: F.P(2.5 + 0.2 * e + 0.08 * math.sin(3 * c + 2 * e), 1.05 + 0.68 * e, 11.6 + 0.97 * e - 1.1 * c); [f.face('sheet', [fl(0, c0), fl(1, c0), fl(1, c1), fl(0, c1)], col, (F.d[0] * g, F.d[1] * g, 0)) for g in (1, -1)]
F.mould(0, 7.6, 14.75, [(0, 0), (0.05, 0.02), (0.08, 0.16), (0.24, 0.32), (0.26, 0.45), (0, 0.5)], dim(BROWN, 1.1)); K, F.k = F.k, F.kf; F.box('paint', 14.1, 14.38, 0, 0.03, 9.0, 9.25, 0x2f3f66, ''); letters(F, 14.24, 9.05, '11', 0.15, 0xe8e6e0, 0.035, 'paint'); F.k = K; F.done(ends='', cap=False)
G = front((473.6, 6.85), (473.3, 10.8), 12.5, BROWN, 6.55, dim(BROWN, 0.8), 13); G.box('plaster', 1.3, 1.5, 0, 0.03, 8.0, 9.4, dim(BROWN, 0.86), ''); G.pipe(3.75, 6.3, 12.3, LEADEN); G.done(ends='', cap=False)
pitch(w(481.3, 7.76, 12.5), w(473.6, 6.85, 12.5), w(481.3, 12.7, 19.0), w(477.0, 13.0, 19.0)); pitch(w(473.6, 6.85, 12.5), w(473.3, 10.8, 12.5), w(477.0, 13.0, 19.0), w(477.0, 13.0, 19.0)); pitch(w(488.85, 8.65, 15.2), w(481.3, 7.76, 15.2), w(488.3, 12.5, 18.6), w(481.3, 12.6, 18.6)); [k.face('plaster', [w(473.4, 10.8, 12.4), w(473.4, 10.8, 15.0), w(477.0, 13.1, 19.0)], BROWN, (g * 0.5, -g, 0)) for g in (1, -1)]
[k.face('plaster', [w(481.3, 7.76, 12.4), w(481.3, 7.76, 15.2), w(481.3, 12.6, 19.0)], BROWN, (g, 0, 0)) for g in (1, -1)]; H.ridge(w(477.0, 13.1, 19.05), w(481.3, 12.7, 19.05)); H.ridge(w(481.3, 12.6, 18.6), w(488.3, 12.5, 18.6)); H.stack(*w(484, 11.6), 0.9, 0.6, 17.4, 20.6); H.stack(*w(475.6, 14.4), 0.7, 0.6, 17.0, 20.4)
G = front((487.75, 16.15), (488.85, 8.65), [(0, 17.6), (3.7, 18.6), (7.58, 15.2)], BROWN, seed=14); casements(G, 5.2, 1.0, 11.0, 12.6, 2, 2); G.done(ends='', cap=False)
F = front((473.55, 16.88), (479.02, 17.1), 14.8, PEACH, 5.9, 0x8b7f74, 15); casements(F, 1.5, 1.1, 6.9, 8.4, 2, 2, lit=True, box=True); casements(F, 3.9, 1.1, 6.9, 8.4, 2, 2, box=True); casements(F, 1.5, 1.05, 10.4, 11.9, 2, 2); casements(F, 3.9, 1.05, 10.4, 11.9, 2, 2); F.done(ends='', cap=False)
F = front((479.02, 17.1), (478.9, 18.45), 15.0, PEACH, seed=16); F.done(ends='', cap=False); F = front((478.9, 18.45), (496.55, 20.9), 15.0, OCHRE, 5.9, 0x8b857a, 17)
for i in range(6):
    s = 1.6 + 2.93 * i
    if i != 2: casements(F, s, 1.1, 6.9, 8.4, 2, 2, lit=i == 3, box=i in (1, 4))
    casements(F, s, 1.05, 10.3, 11.8, 2, 2, lit=i == 5); casements(F, s, 0.8, 13.0, 13.8, 2, 1, case=0.09)
F.door(1.6 + 2.93 * 2, 1.25, 5.3, 7.9, 'seg', 0.2, 0x4c5c50, 2, False); H.lamp(F, 5.6, 8.0); F.mould(0, F.L, 14.45, [(0, 0), (0.05, 0.02), (0.08, 0.2), (0.24, 0.4), (0.26, 0.5), (0, 0.55)], WHITE); F.pipe(0.2, 5.3, 14.5, LEADEN); F.done(ends='', cap=False)
G = front((496.55, 20.9), (497.05, 17.65), [(0, 15.0), (3.288, 17.4)], OCHRE, seed=18); G.done(ends='', cap=False); G = front((497.05, 17.65), (487.75, 16.15), 17.5, OCHRE, seed=19); [casements(G, 1.6 + 3.0 * i, 1.0, y, y + 1.5, 2, 2) for i in range(3) for y in (7.5, 11.0)]; G.done(ends='', cap=False)
pitch(w(478.9, 18.45, 15.0), w(496.55, 20.9, 15.0), w(479.8, 14.8, 18.4), w(497.05, 17.65, 17.5)); pitch(w(479.02, 17.0, 14.8), w(479.8, 14.8, 17.3), w(481.3, 12.7, 19.0), w(481.3, 12.7, 19.0), over=0, gutter=False); t.face('pantiles', [w(479.6, 14.8, 18.3), w(488.2, 15.6, 18.0), w(488.3, 12.5, 18.6), w(481.3, 12.6, 18.7)], TILE, (0, 0.2, 1)); [k.face('plaster', [w(497.05, 17.65, 17.4), w(487.75, 16.15, 17.4), w(487.9, 15.6, 18.2)], OCHRE, (0, g, 0)) for g in (-1, 1)]

# ---------------------------------------------------------------- the low houses of Aldaru iela
F = front((474.15, 22.45), (474.2, 30.05), [(0, 9.6), (4.95, 12.8), (7.6, 11.2)], PEACH, 5.75, 0x8b7f74, 20); casements(F, 1.5, 1.1, 6.6, 8.1, 2, 2, box=True, lit=True); casements(F, 5.9, 1.1, 6.6, 8.1, 2, 2, box=True); F.door(3.7, 1.05, 5.25, 7.6, 'seg', 0.18, 0x55684f, 1, False); casements(F, 4.6, 0.95, 9.4, 10.6, 2, 1); H.lamp(F, 2.75, 7.9); F.done(ends='', cap=False)
F = front((488.15, 23.4), (474.15, 22.45), 9.6, PEACH, 5.75, 0x8b7f74, 21); [casements(F, 1.7 + 2.65 * i, 1.05, 6.6, 8.0, 2, 2, lit=i == 3, box=i in (1, 3)) for i in range(5) if i != 2]; F.door(7.0, 1.2, 5.25, 7.7, None, 0, 0x5b4335, 2, False); F.done(ends='', cap=False)
F = front((492.1, 24.1), (488.15, 23.4), 8.8, CREAM, 5.75, 0x8b857a, 22); hatch(F, 2.0, 2.0, 5.1, 7.7, 0.4, True); F.done(ends='', cap=False); F = front((491.05, 29.85), (492.1, 24.1), 8.8, CREAM, seed=23); F.done(ends='', cap=False)
F = front((474.2, 30.05), (491.05, 29.85), [(0, 11.2), (9.2, 11.2), (9.2, 8.8), (16.85, 8.8)], PEACH, seed=24); F.done(ends='', cap=False); F = front((483.4, 29.95), (483.4, 23.1), [(0, 11.2), (2.6, 12.8), (6.85, 9.6)], PEACH, seed=25); F.done(ends='', cap=False)
pitch(w(474.15, 22.45, 9.6), w(483.5, 23.1, 9.6), w(474.15, 27.4, 12.8), w(483.5, 27.4, 12.8)); pitch(w(474.2, 30.05, 11.2), w(483.5, 29.95, 11.2), w(474.15, 27.4, 12.8), w(483.5, 27.4, 12.8)); H.ridge(w(474.1, 27.4, 12.8), w(483.5, 27.4, 12.8)); H.stack(*w(480, 26.6), 0.8, 0.6, 12.0, 14.0)
t.face('sheet', [w(483.4, 23.0, 9.6), w(488.2, 23.35, 9.6), w(488.2, 29.9, 9.3), w(483.4, 29.95, 9.3)], 0x8b6a5a, (0, 0, 1)); t.face('sheet', [w(488.1, 23.35, 8.85), w(492.2, 24.05, 8.85), w(491.1, 29.95, 8.85), w(488.1, 29.9, 8.85)], 0x8b6a5a, (0, 0, 1)); k.face('plaster', [w(488.15, 23.4, 8.7), w(488.15, 29.9, 8.7), w(488.15, 29.9, 9.3), w(488.15, 23.4, 9.6)], PEACH, (1, 0, 0))
S.save(dict(main=k, fine=f))
