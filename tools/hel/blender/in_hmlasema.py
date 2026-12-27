"""Inside Hämeenlinna's railway station (Bruno Granholm, 1921), open to drive through from the forecourt to the platform (27 Dec 2026; in_station.py has Martin's words): halls.py and
naves.py; its outside is hmlasema.py, whose two doorways stand open at the same places.

What is known, from photographs and from the building's history study (2017, on the town's own pages): one tall waiting hall straight through the house under a round vault of wooden coffers, grey
bars on a pale yellow ground, lit from behind a dark green cornice, pale green walls, cream ends with the half round window in three parts over the doors, its glass fluted, the board of
trains over the platform's doors, straight dark benches back to back beside the way through, limestone in squares of 44 cm with a strip of concrete along the walls, two lamps of the early
1950s on long rods, the radiators set by the walls, the restaurant to the north and the kiosk to the south behind white lattice panes; the restaurant's brick arches and leather benches.
Its width and length are the survey's outline of the bay less the walls.
What is guessed: how deep the restaurant goes, the kiosk's shelves. The two doors at each end are one doorway of 3.2 m, the restaurant's opening as wide, so a car gets in.
u: along the tracks to the south-east, v: to the forecourt.
Run: /tmp/bv/bin/python tools/hel/blender/in_hmlasema.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
from hmlart import R as ART                                                 # noqa: E402

GREEN, DEEP, CREAM_, COFFER, WHITE_, DOOR, DARKW, BRK, LEATHER = 0xc2cfb6, 0x3f5f49, 0xe9e0c0, 0xeee3bd, 0xd3d8d3, 0x2c6440, 0x3a302e, 0xa8654a, 0xa87648
FL, H0, MID, U0, U1, V0, V1 = -15.6, -12.1, 2.9, -2.1, 7.9, -10.2, 5.4                 # (the floor, the cornice's top; the hall)
RU, RV0, RV1, RC = -12.4, -10.1, 2.7, -12.15                                           # (the restaurant: how far it goes, its ceiling)
VY, VH, VR = H0 + 0.1, 4.62, 4.05                                                      # (the vault's springing, half its width, its rise)
a = math.radians(45.2); O_ = (3265.0, 276.0)
out = [(-19.1, 3.2), (-2.6, 3.2), (-2.6, 5.9), (8.4, 5.9), (8.4, 3.2), (25.8, 3.2), (25.8, -10.75), (-19.1, -10.75)]
begin('hmlasema', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), out, FL, H0, FL + 2.9, -4.2, city='hml')
k = kit('in'); street = door("the forecourt's door", (MID, 5.9), 3.1, 2.6, FL + 2.88, g=FL); track = door("the platform's door", (MID, -10.75), 3.1, 1.2, FL + 2.88, g=FL)
gate(street, None, DOOR, 0.5, dim(GREEN, 1.02), leaves='flat'); gate(track, None, DOOR, 0.55, dim(GREEN, 1.02), leaves='flat')

# ---------------------------------------------------------------- the floor: limestone in squares of 44 cm, a strip of concrete along the walls; the restaurant's boards, the kiosk's
PANE = (0x9fadbd, 0xc6ccd0)                                              # (fluted glass that lets the light in and nothing else)
slate = lambda i, j: (0x9a9388, 0x918b81, 0xa39b8f, 0x968e85, 0x9d978d)[(i * 7 + j * 13 + i * j) % 5]
hall(unary_union([box(U0, V0, U1, V1), box(MID - 1.55, V1 - 0.1, MID + 1.55, 5.9), box(MID - 1.55, -10.75, MID + 1.55, V0 + 0.1), box(-2.7, -3.75, U0 + 0.1, -0.55)]), col=slate, ceil=None, size=0.44, cy=-8.2); shine((U0, V0, U1, V1), H0 + 2.5, k=0.5, blur=5)
for q in ((U0, V0, U0 + 0.3, -3.75), (U0, -0.55, U0 + 0.3, V1), (U1 - 0.3, V0, U1, -6.2), (U1 - 0.3, -2.4, U1, V1)): tiles(k, 'lit concrete', box(*q), FL + 0.006, 1.5, 0xaaa69c, 1)
hall(box(RU, RV0, -2.6, RV1), part='lit boards', col=0x8a5f44, ceil=WHITE_, size=1.5, cy=RC); halls.tiles(k, 'lit slabs', box(U1, -6.2, 9.9, -2.4), FL, 1.0, 0xb8b2a8, 1)

# ---------------------------------------------------------------- the vault: boards, arches of wood across it and bars along it
c = Line((MID, V0), (MID, V1), (-1, 0)); barrel(k, (MID, V0), (MID, V1), VH, VY, VR, COFFER, n=14, step=1.9, part='lit boards')
q = lambda t: (-VH * math.cos(math.pi * t), VY + VR * math.sin(math.pi * t)); g_ = lambda t: (q(t)[0] * (1 - 0.2 / VH), VY + (q(t)[1] - VY) * (1 - 0.2 / VR)); NR, NB = 15, 13
for i in range(NR + 1): s = c.L * i / NR; rib(k, c, min(max(s, 0.08), c.L - 0.08), 0.17, VH, VY, VR, WHITE_, 14, 0.2)
for j in range(1, NB):
    t = j / NB; d = 0.012; p0, p1, g0, g1 = q(t - d), q(t + d), g_(t - d), g_(t + d); n = 5; ca, sa = math.cos(math.pi * t), math.sin(math.pi * t)
    for i in range(n):
        s0, s1 = c.L * i / n, c.L * (i + 1) / n
        k.face('lit render', [c.P(s0, *g0), c.P(s1, *g0), c.P(s1, *g1), c.P(s0, *g1)], WHITE_, (c.n[0] * ca, c.n[1] * ca, -sa))
        k.face('lit render', [c.P(s0, *p0), c.P(s1, *p0), c.P(s1, *g0), c.P(s0, *g0)], dim(WHITE_, 0.95), (-c.n[0] * sa, -c.n[1] * sa, -ca)); k.face('lit render', [c.P(s0, *p1), c.P(s1, *p1), c.P(s1, *g1), c.P(s0, *g1)], dim(WHITE_, 0.95), (c.n[0] * sa, c.n[1] * sa, ca))

# ---------------------------------------------------------------- its long walls, the cornice with the light behind it, the ends with their half round windows
def cornice(l):
    l.block(k, 'lit wood', 0, l.L, 0, 0.1, H0 - 0.62, H0 - 0.5, DEEP, 'iaz'); l.block(k, 'lit wood', 0, l.L, 0, 0.22, H0 - 0.32, H0 - 0.18, dim(DEEP, 1.15), 'iaz'); l.block(k, 'lit wood', 0, l.L, 0, 0.42, H0 - 0.18, H0, DEEP, 'iaz'); l.block(k, 'lit wood', 0, l.L, 0, 0.03, H0 - 0.5, H0 - 0.32, dim(DEEP, 1.4), 'iaztb')
def base(l, s0, s1): l.block(k, 'lit wood', s0, s1, 0, 0.04, FL, FL + 0.2, DEEP, 'iaz')
REST, KIOSK = Line((U0, V0), (U0, V1), (1, 0)), Line((U1, V0), (U1, V1), (-1, 0)); ends = [Line((U0, V1), (U1, V1), (0, -1)), Line((U0, V0), (U1, V0), (0, 1))]
def span(l, v0, v1): s = sorted((l.at(l.a[0], v0), l.at(l.a[0], v1))); return s
for l, (v0, v1), h in ((REST, (-3.75, -0.55), FL + 2.75), (KIOSK, (-6.0, -2.6), FL + 2.6)):
    s0, s1 = span(l, v0, v1); face(k, 'lit render', l, sheet(0, l.L, FL, H0).difference(sheet(s0, s1, FL - 1, h)), 1.7, GREEN); cornice(l); base(l, 0, s0); base(l, s1, l.L)
    both(l.p(0), l.p(s0), l.n, H0); both(l.p(s1), l.p(l.L), l.n, H0)
HW, SILL, RISE = 2.75, FL + 3.55, 2.85; HALF = Polygon([(5 - HW * math.cos(math.pi * i / 24), SILL + RISE * math.sin(math.pi * i / 24)) for i in range(25)])
for l, d in zip(ends, (street, track)):
    m = l.L / 2; face(k, 'lit render', l, sheet(0, l.L, FL, H0).difference(sheet(m - 1.55, m + 1.55, FL - 1, FL + 2.88)), 1.7, GREEN); L_ = lune(m - VH, m + VH, VY, VR, 28).union(sheet(m - VH, m + VH, H0 - 0.02, VY + 0.01)); parts = [HALF.intersection(box(*b)) for b in ((0, SILL, 5 - 1.18, 0), (5 - 0.92, SILL, 5 + 0.92, 0), (5 + 1.18, SILL, 10, 0))]
    face(k, 'lit render', l, L_.difference(unary_union(parts)), 1.6, CREAM_)
    for i, p in enumerate(parts): window(k, l, p, 0.3, WHITE_, bars=(5 if i == 1 else 4, 6), bar=0xf6f3ea, tone=PANE, thick=0.04, glow=1.4)
    l.block(k, 'lit wood', 0, l.L, 0, 0.16, H0 - 0.18, H0, DEEP, 'iaz'); l.block(k, 'lit wood', 0, l.L, 0, 0.06, H0 - 0.62, H0 - 0.5, DEEP, 'iaz'); base(l, 0, m - 1.55); base(l, m + 1.55, l.L)
    for s0, s1 in ((0, m - 1.55), (m + 1.55, l.L)): both(l.p(s0), l.p(s1), l.n, H0)
    for e in (-1, 1): p = l.p(m + e * 1.55); both(p, (p[0], p[1] - l.n[1] * 0.5), (1, 0), H0)
    for e in (-1, 1): l.block(k, 'lit wood', m + e * 1.62 - 0.07, m + e * 1.62 + 0.07, 0, 0.06, FL, FL + 2.98, DOOR, 'ib')
    l.block(k, 'lit wood', m - 1.69, m + 1.69, 0, 0.06, FL + 2.88, FL + 3.0, DOOR, 'i')
for u in (U0 + 0.32, U1 - 0.32):                                       # (the light behind the cornice, up into the coffers)
    for v in np.arange(V0 + 1.0, V1, 1.95): H.lamps.append((u + (0.35 if u < MID else -0.35), float(v), H0 + 0.6, 1.0))
    l = Line((u, V0), (u, V1), (1, 0)); l.block(k, 'lamp', 0.1, l.L - 0.1, -0.05, 0.05, H0 + 0.01, H0 + 0.05, 0xfff2d6, 'baz', True)
    e = -1 if u < MID else 1; k.face('lit render', [(MID + e * 5.0, V0, H0), (MID + e * 5.0, V1, H0), (MID + e * VH, V1, VY), (MID + e * VH, V0, VY)], WHITE_, (-e, 0, -1))

# ---------------------------------------------------------------- the board of trains over the platform's doors, the benches, the radiators, lamps, a clock, the machine for tickets
l = ends[1]; m = l.L / 2
l.block(k, 'lit metal', m - 0.98, m + 0.98, 0.08, 0.2, FL + 3.04, FL + 3.92, 0x15171c, 'i'); painted(k, 'hml', ART['times'], l, sheet(m - 0.94, m + 0.94, FL + 3.09, FL + 3.87), 0.21, lit=True)
def settle(u, v, way, w, col, twin=False, stop=True):
    """A bench of slats with arms; twin: two of them back to back."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0]))
    for g in (1, -1) if twin else (1,):
        o = 0.05 * g; b = lambda s0, s1, o0, o1, y0, y1, sk='': l.block(k, 'lit wood', s0, s1, min(o + g * o0, o + g * o1), max(o + g * o0, o + g * o1), y0, y1, col, sk)
        b(0, w, 0.02, 0.5, FL + 0.4, FL + 0.45); b(0, w, 0.0, 0.05, FL + 0.9, FL + 0.98); b(0, w, 0.0, 0.05, FL + 0.5, FL + 0.55)
        for s in np.arange(0.1, w - 0.05, 0.16): b(s, s + 0.06, 0.01, 0.035, FL + 0.55, FL + 0.9, 'tb')
        for s in (0.0, w - 0.08, *([w / 2 - 0.04] if w > 2.5 else [])): b(s, s + 0.08, 0.42, 0.5, FL, FL + 0.66, 'b'); b(s, s + 0.08, 0.0, 0.5, FL + 0.62, FL + 0.68, '')
    if stop: post(u, v, w / 2, 0.55 if twin else 0.3, FL + 1.0, way)
settle(0.35, -7.0, (0, 1), 3.8, DARKW, True); settle(5.45, -5.0, (0, 1), 3.8, DARKW, True); settle(5.45, 1.2, (0, 1), 3.0, DARKW, True)
settle(U0 + 0.12, 2.8, (0, -1), 2.6, DARKW); settle(U1 - 0.12, -8.0, (0, 1), 2.4, DARKW); settle(U1 - 0.12, 0.6, (0, 1), 2.4, DARKW); settle(0.0, V1 - 0.12, (1, 0), 2.6, 0xb9ccb6); settle(6.2, V1 - 0.12, (1, 0), 2.2, 0xb9ccb6)
for l, s in ((REST, span(REST, 4.7, 4.7)[0]), (KIOSK, span(KIOSK, 3.6, 3.6)[0]), (KIOSK, span(KIOSK, -9.6, -9.6)[0])):
    l.block(k, 'lit render', s - 0.5, s + 0.5, 0, 0.26, FL, FL + 1.15, WHITE_, 'ib'); l.block(k, 'lit render', s - 0.58, s + 0.58, 0, 0.32, FL + 1.15, FL + 1.24, WHITE_, 'i'); [l.block(k, 'lit render', s - 0.4 + 0.1 * i, s - 0.35 + 0.1 * i, 0.26, 0.28, FL + 0.15, FL + 1.0, dim(WHITE_, 0.82), 'i') for i in range(9)]; post(*l.p(s, 0.15), 0.5, 0.2, FL + 1.2, l.d)
for l, v in ((REST, 0.55), (REST, -4.9), (KIOSK, -1.6), (KIOSK, 4.6)):
    s = l.at(l.a[0], v); p = l.p(s, 0.22); l.block(k, 'lit metal', s - 0.05, s + 0.05, 0, 0.18, FL + 2.18, FL + 2.26, BRASS, 'i'); k.lathe('lamp', *p, [(0.0, FL + 2.02), (0.12, FL + 2.08), (0.16, FL + 2.2), (0.12, FL + 2.33), (0.0, FL + 2.38)], 0xffefcf, 9, cap=False)
    for f in k.f[-36:]: f.lit = f.lit or f.part == 'lamp'
    H.lamps.append((*l.p(s, 0.5), FL + 2.2, 0.9))
dial(k, KIOSK, KIOSK.at(U1, -7.0), FL + 2.75, 0.32, 0.12, (9, 48)); s = REST.at(U0, -5.9); REST.block(k, 'lit render', s - 0.38, s + 0.38, 0, 0.5, FL, FL + 2.0, 0x3f8a58, 'ib'); REST.block(k, 'lamp', s - 0.28, s + 0.28, 0.5, 0.52, FL + 1.05, FL + 1.6, 0x26406a, 'i', True); REST.block(k, 'lit render', s - 0.38, s + 0.38, 0, 0.53, FL + 1.72, FL + 2.0, 0xe9efe6, 'i'); letters(k, REST, s, FL + 1.8, 'LIPUT', 0.1, 0x2f6e44, 0.54, 'paint', 0); post(*REST.p(s, 0.25), 0.4, 0.3, FL + 2.0, REST.d)
for l, s, n in ((REST, REST.at(U0, 1.35), 'a9'), (KIOSK, KIOSK.at(U1, -9.0), 'notes')):    # (a picture of a shore, a board of notices)
    w, h = ((1.35, 0.9), (1.5, 0.69))[n == 'notes']; q = sheet(s - w / 2, s + w / 2, FL + 1.55, FL + 1.55 + h); painted(k, 'hml', ART[n], l, q, 0.02); band(k, l, q, 0.05, 0x4a3a30, 0.0, 0.05, 'lit wood', False)
for v in (-6.2, 1.4):                                                  # (two lamps of brass and white glass, of the early 1950s)
    k.lathe('lamp', MID, v, [(0.0, H0 - 0.42), (0.16, H0 - 0.36), (0.3, H0 - 0.1), (0.33, H0 + 0.1), (0.3, H0 + 0.16)], 0xfff2d8, 12, cap=False); k.lathe('lit metal', MID, v, [(0.36, H0 + 0.1), (0.36, H0 + 0.16), (0.12, H0 + 0.3), (0.03, H0 + 0.42)], BRASS, 12, cap=False)
    k.bar('lit metal', (MID, v, H0 + 0.4), (MID, v, VY + VR - 0.2), 0.03, 0.03, BRASS, 'az'); H.lamps.append((MID, v, H0 - 0.6, 2.4))
    for f in k.f[-160:]: f.lit = f.lit or f.part == 'lamp'
for p in ((4.35, -3.0), (1.55, -4.9)): k.lathe('lit metal', *p, [(0.19, FL), (0.2, FL + 0.7), (0.17, FL + 0.72), (0.15, FL + 0.6)], 0xb9b9b4, 10, cap=False); post(*p, 0.18, 0.18, FL + 0.8)

# ---------------------------------------------------------------- the two openings in the long walls: white frames, lattice panes, their words; the kiosk's shelves
def lattice(l, s0, s1, y0, y1, o=-0.12):
    l.block(k, 'lit wood', s0, s1, o - 0.04, o + 0.04, y0, y0 + 0.5, 0x6a4a34, 'i')
    for x in (s0, s1 - 0.07): l.block(k, 'lit wood', x, x + 0.07, o - 0.05, o + 0.05, y0, y1, WHITE_, 'b')
    n = 3; h = (y1 - y0 - 0.5) / n
    for i in range(n):
        a, b = y0 + 0.5 + h * i, y0 + 0.5 + h * (i + 1); m = (s0 + s1) / 2; l.block(k, 'lit wood', s0, s1, o - 0.04, o + 0.04, a, a + 0.05, WHITE_, 'iaz'); w = (s1 - s0) * 0.26
        k.face('lamp', [l.P(s0 + 0.07, o - 0.03, a + 0.05), l.P(s1 - 0.07, o - 0.03, a + 0.05), l.P(s1 - 0.07, o - 0.03, b), l.P(s0 + 0.07, o - 0.03, b)], mixed(0x8a6a4a, 0xe0b078, 0.35 + 0.2 * i), l.N, True)
        for p, r in (((m - w, (a + b) / 2), (m, b - 0.08)), ((m, b - 0.08), (m + w, (a + b) / 2)), ((m + w, (a + b) / 2), (m, a + 0.12)), ((m, a + 0.12), (m - w, (a + b) / 2)), ((s0, (a + b) / 2), (m - w, (a + b) / 2)), ((m + w, (a + b) / 2), (s1, (a + b) / 2))): k.bar('lit wood', l.P(p[0], o + 0.01, p[1]), l.P(r[0], o + 0.01, r[1]), 0.05, 0.04, WHITE_, 'az')
s0, s1 = span(REST, -3.75, -0.55); h = FL + 2.75
for x in (s0 - 0.09, s1): REST.block(k, 'lit wood', x, x + 0.09, -0.5, 0.05, FL, h + 0.1, WHITE_, 'b')
REST.block(k, 'lit wood', s0, s1, -0.5, 0.05, h, h + 0.1, WHITE_, ''); board(k, REST, (s0 + s1) / 2, h + 0.14, 'RAVINTOLA', 0.18, 0x3b6ea8, 0xf6f2e6, 0.2, 0.3, 0.1)      # (before the cornice's middle moulding, or it hides the letters' heads)
for x in (s0, s1): p = REST.p(x); both(p, (p[0] - 0.5, p[1]), (0, 1), H0)
for a_, b_ in ((s0 - 1.0, s0 - 0.1), (s1 + 0.1, s1 + 1.0)): lattice(REST, a_, b_, FL, h, 0.05)
s0, s1 = span(KIOSK, -6.0, -2.6); h = FL + 2.6; KIOSK.block(k, 'lit wood', s0 - 0.08, s1 + 0.08, -0.1, 0.06, h, h + 0.12, WHITE_, 'i'); board(k, KIOSK, (s0 + s1) / 2, h + 0.14, 'KIOSKI', 0.2, 0x3b6ea8, 0xf6f2e6, 0.04, 0.3, 0.1)
for x in (s0 - 0.08, s1): KIOSK.block(k, 'lit wood', x, x + 0.08, -0.5, 0.06, FL, h, WHITE_, 'b')
b = Line((9.9, -6.2), (9.9, -2.4), (-1, 0)); face(k, 'lit render', b, sheet(0, b.L, FL, h + 0.3), 1.3, 0xe6e2d6); shelf(k, b, 0.1, b.L - 0.1, 'home', 0.4, 5); k.face('lit render', [(U1, -6.2, h + 0.02), (9.9, -6.2, h + 0.02), (9.9, -2.4, h + 0.02), (U1, -2.4, h + 0.02)], WHITE_, (0, 0, -1))
for v, o in ((-6.2, 1), (-2.4, -1)): z = Line((U1, v), (9.9, v), (0, o)); face(k, 'lit render', z, sheet(0, z.L, FL, h + 0.02), 1.0, 0xe6e2d6)
z = Line((8.35, -5.95), (8.35, -3.6), (-1, 0)); z.block(k, 'lit wood', 0, z.L, -0.3, 0.3, FL, FL + 1.0, 0xc9a274, 'b'); z.block(k, 'lit render', -0.04, z.L + 0.04, -0.35, 0.35, FL + 1.0, FL + 1.06, 0xf2eee4); goods(k, z, 0.2, z.L - 0.2, 0.0, FL + 1.06, 0.2, 0.16, (0xd46a5a, 0xe9c25a, 0x6a9ac0, 0x7ab07a)); both((U1 - 0.02, -6.2), (U1 - 0.02, -2.4), (1, 0), H0); H.lamps += [(8.9, -5.2, h - 0.3, 1.3), (8.9, -3.4, h - 0.3, 1.3)]

# ---------------------------------------------------------------- the restaurant: brick round its windows, leather benches along the walls, tables, a bar at its end; the middle is free
A, B, C_, D = Line((RU, RV1), (-2.6, RV1), (0, -1)), Line((RU, RV0), (-2.6, RV0), (0, 1)), Line((RU, RV0), (RU, RV1), (1, 0)), Line((-2.6, RV0), (-2.6, RV1), (-1, 0)); WARM_ = 0xe9d9bc
for l, wins in ((A, [(u, 1.3, FL + 1.3, FL + 3.4) for u in (-11.2, -7.5, -5.7)]), (B, [(u, 1.15, FL + 1.0, FL + 2.95) for u in (-4.6, -6.3, -8.0)])):
    sh = [arch(l.at(u, l.a[1]), w, y0, y1 - w * 0.42, w * 0.42) for u, w, y0, y1 in wins]; face(k, 'lit render', l, sheet(0, l.L, FL, RC).difference(unary_union(sh)), 1.7, WARM_)
    for w in sh: window(k, l, w, 0.34, BRK, bars=(3, 5), bar=WHITE_, tone=(0x6f86ad, 0x9aa6c4), thick=0.045, glow=0.6, part='lit brick'); band(k, l, w, 0.26, BRK, 0.0, 0.04, 'lit brick', False)
face(k, 'lit brick', C_, sheet(0, C_.L, FL, RC), 1.7, BRK); s0, s1 = span(D, -3.75, -0.55); face(k, 'lit render', D, sheet(0, D.L, FL, RC).difference(sheet(s0, s1, FL - 1, FL + 2.75)), 1.7, WARM_)
for l in (A, B): l.block(k, 'lit wood', 0, l.L, 0, 0.05, FL, FL + 0.95, 0x6a4632, 'iaz')
fence = [((RU, RV1), (-2.6, RV1)), ((RU, RV0), (-2.6, RV0)), ((RU, RV0), (RU, RV1)), ((-2.6, RV0), (-2.6, -3.75)), ((-2.6, -0.55), (-2.6, RV1))]
for p, r in fence: both(p, r, (0, 1) if p[1] == r[1] else (1, 0), RC)
for l, S_ in ((A, (1.6, 4.2, 6.8)), (B, (4.2, 6.6))):
    for s in S_:
        l.block(k, 'lit render', s - 1.0, s + 1.0, 0.06, 0.62, FL + 0.12, FL + 0.46, LEATHER, 'ib'); l.block(k, 'lit render', s - 1.0, s + 1.0, 0.06, 0.24, FL + 0.46, FL + 1.12, dim(LEATHER, 0.94), 'ib'); post(*l.p(s, 0.6), 1.0, 0.6, FL + 1.1, l.d); table(k, *l.p(s, 0.98), l.d, 1.4, 0.6, 0x7a4c34)
z = Line((RU + 1.15, -9.4), (RU + 1.15, -4.6), (1, 0)); z.block(k, 'lit wood', 0, z.L, -0.28, 0.28, FL, FL + 1.06, 0x6a4632, 'b'); z.block(k, 'lit wood', -0.05, z.L + 0.05, -0.34, 0.36, FL + 1.06, FL + 1.12, 0x3f2c24); both((RU + 1.45, -9.7), (RU + 1.45, -4.3), (1, 0), FL + 1.3); shelf(k, Line((RU, -9.4), (RU, -4.8), (1, 0)), 0.1, 4.4, 'home', 0.3, 5)
for v in (-8.6, -7.4, -6.2, -5.2): globes(k, RU + 1.2, v, FL + 2.3, RC, 0.13, 1, power=1.0, col=0xffd9a0)
for u in (-9.8, -5.6):
    for v in (-6.4, -1.8, 1.2): globes(k, u, v, FL + 2.85, RC, 0.17, 1, power=1.3, col=0xffe2b4)
end(1.25, clear=0.3)
