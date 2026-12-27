"""Tartu Airport's terminal (Lennu 44, Ülenurme), open to drive through (halls.py): in by the glass porch under the canopy, past the check-in desks, through the
departures' sliding doors and security, out by the gate onto the apron, and back by the arrivals' gate past the baggage belt (Martin, 27 Dec 2026: "Let's do them!
Find inside pics too, use whatever resource needed").
Known: the outline and heights (the Land Board's laser flight; the low box under the balcony, the porch), the roof, the canopy and the letters on it (its slanted air
photographs), the apron's side with its two roller gates, four white posts and the balcony (the airport's own picture), and the check-in hall (a newspaper's picture of
December 2009, when it opened): the two violet desks with their belts, the blue band with black and yellow signs over them, the frosted sliding doors, the white
columns, the box of wood upstairs, the tall black glass at the end of the row.
Guessed, for no plan was found: which way round the row stands in the house, everything behind it (security, the waiting room, the baggage belt), which of the two
gates is for whom; the doors are wider than they are, and the café upstairs is only seen from below.
u: along the front from its west corner; v: into the house, to the apron. What stands round it is still src/world/lennujaam.js.
Run: /tmp/bv/bin/python tools/tartu/blender/lennujaam.py"""
from inside import *

parts.hold(0.5)
FL, LC, HD, CL, TOP = 30.36, 33.5, 33.4, 37.9, 39.75                         # (the floor, the low rooms' ceiling, the doors' heads, the hall's ceiling, its roof)
W, D, VR, MZ, VB = 24.9, 27.0, 13.0, 34.0, 30.6                              # (the hall; the desks' row; the floor over it; the apron's front under the balcony)
PU0, PU1, PV = 9.0, 15.3, -8.6                                              # (the porch)
LU0, LU1 = 3.1, 21.1                                                        # (the low box)
HALL, PORCH, LOW = box(0, 0, W, D), box(PU0, PV, PU1, 0), box(LU0, D, LU1, VB)
ALL = unary_union([HALL, PORCH, LOW]); ring_ = lambda g: list(orient(g, -1).exterior.coords)[:-1]
begin('lennujaamhall', (-130.1, 10687.8), (-106.0, 10686.0), ring_(ALL), FL, LC, HD, TOP)
MID, G1, G2, AR = 12.15, 6.0, 18.4, 20.4                                     # (the porch's middle, the two gates', the arrivals' doors')
DP, GATE_ = 5.7, 0x8f949b
D0 = door('the porch', (MID, PV), 4.6, 2.6, col=0x3a3e45); D1 = door('the departures gate', (G1, VB), 4.2, 3.0, col=GATE_); D2 = door('the arrivals gate', (G2, VB), 4.2, 3.0, col=GATE_)
F = lambda a, b, n: Line(a, b, n)
s, fine, near, far, k = kit('shell'), kit('fine'), kit('near'), kit('far'), kit('in')
MULL, BLUE, WHITE_, BLACKG, GATE, STEEL_, FACE = 0x25282d, 0x2f5ea8, 0xeef0f1, 0x1d2127, 0xa9adb3, 0xb9bec4, 0xd6d8da
SIGN, YEL, VIO, BAND, CREAM = 0x17181b, 0xf4c531, 0x4f58bf, 0x5f7796, 0xe4dcc4
span = lambda l, a, b, v, u=None: tuple(sorted((l.at(a, v), l.at(b, v)))) if u is None else tuple(sorted((l.at(u, a), l.at(u, b))))


# ---------------------------------------------------------------- outside
def dark(l, s0, s1, y0, y1, bay, rows, clear=True, holes=(), tone=(0x6b6a66, 0x55585c, 0x3d434b)):
    """The black glass: dark mullions, one looks in from near by; from afar it is dark with the hall's light behind it."""
    n = max(1, round((s1 - s0) / bay)); X = [s0 + (s1 - s0) * i / n for i in range(n + 1)]; Y = [y0, *[y for y in rows if y0 + 0.2 < y < y1 - 0.2], y1]
    out = lambda a, b, c, d: any(a < q - 0.02 and b > p + 0.02 and c < h - 0.02 for p, q, h in holes)
    for i in range(n):
        for j, (c, d) in enumerate(zip(Y, Y[1:])):
            for p, q in [(X[i], X[i + 1])]:
                cut = [(a, b) for a, b, h in holes if c < h - 0.05 and a < q and b > p]
                for a, b in ([(p, min(q, cut[0][0])), (max(p, cut[0][1]), q)] if cut else [(p, q)]):
                    if b - a < 0.05: continue
                    if clear: l.sheet(near, 'clear', a, b, c, d, 0x4c5a62); l.sheet(far, 'lit render', a, b, c, d, dim(tone[min(2, j)], 0.8 + 0.35 * rnd.random()))
                    else: l.sheet(s, 'glass', a, b, c, d, dim(0x3a444f, 0.8 + 0.35 * rnd.random()))
    for x in X:
        h = max((h for a, b, h in holes if a - 0.02 < x < b + 0.02), default=y0); l.block(s, 'paint', x - 0.04, x + 0.04, -0.12, 0.07, max(y0, h), y1, MULL, 'tb')
    for y in Y:
        x = s0
        for a, b in [*sorted((a, b) for a, b, h in holes if y < h - 0.05), (s1, s1)]:
            if a - x > 0.05: l.block(s, 'paint', x, a, -0.1, 0.06, y - 0.04, y + 0.04, MULL, 'az')
            x = b
def ribs(l, a, b, y0, y1, col=BLUE, step=0.5):
    """Ribbed sheet."""
    skin(l, 'metal', a, b, y0, y1, col, 0, 3.0, vary=0.04); n = round((b - a) / step)
    for i in range(n): x = a + (b - a) * (i + 0.5) / n; l.block(fine, 'metal', x - 0.05, x + 0.05, 0, 0.035, y0, y1, dim(col, 0.93), 'itb')
def shut(l, a=0.0, b=None, gaps=(), top=TOP):
    x, b = a, l.L if b is None else b
    for p, q in [*sorted(gaps), (b, b)]:
        if p - x > 0.05: both(l.p(x), l.p(p), l.n, top)
        x = q
R4, GB = (33.75, 35.3, 36.85, 38.4), 29.9
NF, EF, SF, WF = F((0, 0), (W, 0), (0, -1)), F((W, 0), (W, D), (1, 0)), F((0, D), (W, D), (0, 1)), F((0, 0), (0, D), (-1, 0))
ph = (*span(NF, PU0, PU1, 0), 33.75); dark(NF, 0, W, GB + 0.3, TOP - 0.35, 1.66, R4, holes=[ph])
for a, b in ((0, ph[0]), (ph[1], W)): NF.block(s, 'concrete', a, b, 0, 0.08, 29.6, FL - 0.02, 0x7c7f83, 'ib')
VG = 6.4                                                                    # (how far the glass goes on round the corners)
for l, u in ((EF, W), (WF, 0)):
    a, b = span(l, 0, VG, 0, u); dark(l, a, b, GB + 0.3, TOP - 0.35, 1.6, R4); a, b = span(l, VG, D, 0, u); ribs(l, a, b, 29.6, TOP - 0.1)
    l.block(s, 'concrete', *span(l, 0, VG, 0, u), 0, 0.08, 29.6, FL - 0.02, 0x7c7f83, 'ib')
dark(SF, 0.4, W - 0.4, 33.9, TOP - 0.5, 1.72, (35.8, 37.6), clear=False)
for a, b in ((0, 0.4), (W - 0.4, W)): SF.block(s, 'metal', a, b, -0.02, 0.5, 29.6, TOP + 0.15, BLUE, 'b')
for a, b in ((0, LU0), (LU1, W)): x0, x1 = span(SF, a, b, D); ribs(SF, x0, x1, 29.6, 33.9)
for l in (NF, EF, SF, WF): l.block(s, 'metal', -0.12, l.L + 0.12, -0.35, 0.28, TOP - 0.38, TOP + 0.15, 0xa9b0b8 if l is NF else 0x4a4f57, 'i')
roof(ring_(HALL), TOP - 0.3, TOP + 0.12, 0x6a6863, 0x8f959c, s, 0.35)
for u, v in ((4, 6), (20, 7), (5, 19), (12, 14), (20, 21)): s.lathe('metal', u, v, [(0.13, TOP - 0.3), (0.13, TOP + 0.35), (0.2, TOP + 0.4), (0.0, TOP + 0.5)], 0x4a4c50, 7)
# the letters on their frames
def sign_(l, x, text, h, col, wide, n):
    for i in range(n): q = x - wide / 2 + wide * i / (n - 1); l.block(s, 'metal', q - 0.03, q + 0.03, -0.12, -0.06, TOP, TOP + 0.55 + h, 0x8f98a2, 'b'); s.bar('metal', l.P(q, -0.1, TOP + 0.5 + h * 0.8), l.P(q, -1.3, TOP), 0.05, 0.05, 0x8f98a2)
    for y in (TOP + 0.5, TOP + 0.45 + h): l.block(s, 'metal', x - wide / 2, x + wide / 2, -0.12, -0.07, y, y + 0.05, 0x8f98a2, '')
    letters(s, l, x, TOP + 0.5, text, h, col, 0.0, 'paint', 0.16, BOLD, back=0x8f98a2, space=1.12)
sign_(NF, NF.at(13.3, 0), 'LENNUJAAM', 1.25, 0xf4f6f8, 10.4, 6); sign_(SF, SF.at(12.4, D), 'TARTU', 1.25, 0xf4f6f8, 6.0, 4)
for u in (9.6, 11.3, 13.0, 14.7): x = NF.at(u, 0); NF.block(s, 'paint', x - 0.07, x + 0.07, 0.3, 0.46, 34.2, TOP + 0.2, WHITE_, ''); [s.bar('metal', NF.P(x, 0, y), NF.P(x, 0.32, y), 0.05, 0.05, WHITE_) for y in (35.4, 37.6, 39.2)]

# the canopy, the porch under it
CAN = [(5.3, -9.7), (19.3, -9.7), (19.3, 0.0), (5.3, 0.0)]; CY = 33.82
tiles(s, 'metal', Polygon(CAN), CY + 0.42, 5, 0x5b5e62, 1); tiles(s, 'paint', Polygon(CAN).difference(PORCH), CY, 2.4, 0xd3d6d9, -1); H.under.append((Polygon(CAN), CY)); H.roofs.append(dict(p=CAN, y=CY + 0.42))
for l in sides(CAN): l.block(s, 'paint', 0, l.L, -0.06, 0.05, CY - 0.05, CY + 0.5, WHITE_, 'i')
for v in (-9.0, -1.6):                                                      # (the slanting legs at its east end)
    s.bar('paint', (17.2, v, 29.9), (18.9, v, CY), 0.24, 0.24, WHITE_, 'az'); post(17.7, v, 0.45, 0.16, CY)
for u in np.arange(6.4, 19, 2.2):
    for v in (-8.2, -5.0, -1.8):
        if not PU0 - 0.3 < u < PU1 + 0.3: s.box('lamp', u - 0.13, u + 0.13, v - 0.13, v + 0.13, CY - 0.03, CY - 0.01, 0xfff0d2, 't')
PF, PW, PE = F((PU0, PV), (PU1, PV), (0, -1)), F((PU0, PV), (PU0, 0), (-1, 0)), F((PU1, PV), (PU1, 0), (1, 0))
hp = (PF.at(MID, PV) - 2.3, PF.at(MID, PV) + 2.3, HD); dark(PF, 0, PF.L, GB, CY, 1.6, (33.2,), holes=[hp]); portal(D0, MULL)
for l in (PW, PE): dark(l, 0, l.L, GB, CY, 1.45, (33.0,)); l.block(s, 'concrete', 0, l.L, 0, 0.08, 29.5, FL + 0.02, 0x7c7f83, 'ib')
x = PF.at(14.6, PV) if PF.at(14.6, PV) > 0 else 1; RD = F((5.3, -9.7), (19.3, -9.7), (0, -1)); x = RD.at(14.6, -9.7)
disk_ = lambda l, x, y, r, o, col, kk=s, part='paint', n=24: kk.face(part, [l.P(x + r * math.cos(2 * math.pi * i / n), o, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, l.N)
disk_(RD, x, CY + 0.25, 0.62, 0.09, 0xffffff); disk_(RD, x, CY + 0.25, 0.56, 0.1, 0x2b8be0)
PLANE = Polygon([(0, .42), (.07, .1), (.36, -.07), (.36, -.13), (.07, -.05), (.04, -.3), (.14, -.38), (.14, -.42), (0, -.38), (-.14, -.42), (-.14, -.38), (-.04, -.3), (-.07, -.05), (-.36, -.13), (-.36, -.07), (-.07, .1)])
for q in convexes(PLANE): s.face('paint', [RD.P(x + p[0], 0.11, CY + 0.25 + p[1]) for p in q], 0xffffff, RD.N)

# the apron's side: two roller gates under the balcony on its four white posts
BF, BW, BE = F((LU0, VB), (LU1, VB), (0, 1)), F((LU0, D), (LU0, VB), (-1, 0)), F((LU1, D), (LU1, VB), (1, 0)); bx = lambda u: BF.at(u, VB)
gates = [(bx(c) - 2.1, bx(c) + 2.1, HD) for c in (G1, G2)];
x0 = 0.0
for a, b, h in [*sorted(gates), (BF.L, BF.L, 0)]:
    if a - x0 > 0.1: skin(BF, 'metal', x0, a, GB - 0.4, 33.95, 0x3b424c, 0, 2.0, vary=0.05)
    if b > a: BF.sheet(s, 'metal', a, b, HD, 33.95, 0x3b424c)
    x0 = b
for l in (BW, BE): ribs(l, 0, l.L, GB - 0.3, 33.95)
for d, t, e in ((D1, 'VÄRAV 1', 'GATE 1'), (D2, 'SAABUJAD', 'ARRIVALS')):
    portal(d, MULL); a, b = d['s'] - 2.1, d['s'] + 2.1
    BF.block(s, 'metal', a - 0.1, b + 0.1, 0.0, 0.22, HD, HD + 0.32, GATE, 'i')                       # (the roller's case)
    BF.block(s, 'paint', b + 0.25, b + 1.65, 0, 0.08, 32.3, 33.0, SIGN, 'i'); letters(s, BF, b + 0.95, 32.7, t, 0.17, YEL, 0.09, 'paint'); letters(s, BF, b + 0.95, 32.42, e, 0.17, 0xf2f2ee, 0.09, 'paint')
xa, xb = sorted((bx(9.0), bx(14.4))); dark(BF, xa, xb, GB + 0.2, 33.3, 1.35, (32.6,), clear=False)
BAL = [(2.3, D), (21.9, D), (21.9, 34.0), (2.3, 34.0)]; tiles(s, 'concrete', Polygon(BAL), 34.0, 4, 0x8d8a84, 1); tiles(s, 'paint', Polygon(BAL).difference(LOW), 33.62, 3, 0xd9dcde, -1); H.under.append((Polygon(BAL), 33.62)); H.roofs.append(dict(p=BAL, y=34.0))
for l in sides(BAL):
    if abs(l.p(l.L / 2)[1] - D) < 0.1: continue
    l.block(s, 'paint', 0, l.L, -0.06, 0.06, 33.55, 34.12, WHITE_, 'i'); n = round(l.L / 1.6)
    for i in range(n + 1): x = l.L * i / n; l.block(s, 'metal', x - 0.025, x + 0.025, -0.05, 0.0, 34.1, 35.0, STEEL_, 'b')
    for y in (34.5, 34.95): l.block(s, 'metal', 0, l.L, -0.05, 0.0, y, y + 0.05, STEEL_, '')
for u in (9.4, 10.9, 12.4, 13.9): s.box('paint', u - 0.14, u + 0.14, 33.1, 33.4, 29.6, 33.6, WHITE_, 'tb'); post(u, 33.25, 0.16, 0.17, 33.6)
for u in np.arange(3.6, 21, 2.4): s.box('lamp', u - 0.13, u + 0.13, 32.0, 32.26, 33.59, 33.61, 0xfff0d2, 't')

# ---------------------------------------------------------------- inside
def room(l, y0, y1, part, col, gaps=(), a=0.0, b=None, top=TOP, size=1.8, walls=True):
    """A wall of a room, open at its gaps (from, to, head)."""
    b = l.L if b is None else b; got = [rect(p, q, y0 - 1, h) for p, q, h in gaps]
    plate(k, l, rect(a, b, y0, y1).difference(unary_union(got)) if got else rect(a, b, y0, y1), part, col, size); shut(l, a, b, [(p, q) for p, q, h in gaps], top) if walls else None
def neck(l, c, w, h, deep, col, part='lit render'): edge(k, l, head(c, w, FL - 0.05, h, 0, None), -deep, 0, part, col); return (c - w / 2, c + w / 2, h)
def sign(l, x, y, w, rows, h=0.42, o=0.12, deep=0.1, arrow=None):
    """A black sign with yellow and white words, as over the desks."""
    l.block(k, 'lit render', x - w / 2, x + w / 2, o - deep, o, y, y + h, SIGN, 'i'); n = len(rows)
    for i, (t, c) in enumerate(rows): letters(k, l, x + (0.16 if arrow else 0), y + h - (i + 1) * h / n + 0.05 * h, t, 0.62 * h / n, c, o + 0.012, 'lit render')
    if arrow:
        q, m, z = x - w / 2 + 0.06, h - 0.12, y + 0.06; l.sheet(k, 'lit render', q, q + m, z, z + m, YEL, o + 0.01); g = {'d': ((0.5, 0.15), (0.85, 0.5), (0.15, 0.5)), 'l': ((0.15, 0.5), (0.5, 0.15), (0.5, 0.85)), 'r': ((0.85, 0.5), (0.5, 0.85), (0.5, 0.15))}[arrow]
        k.face('lit render', [l.P(q + a * m, o + 0.02, z + b * m) for a, b in g], SIGN, l.N); a = dict(d=(0.42, 0.58, 0.5, 0.88), l=(0.5, 0.88, 0.42, 0.58), r=(0.12, 0.5, 0.42, 0.58))[arrow]; l.sheet(k, 'lit render', q + a[0] * m, q + a[1] * m, z + a[2] * m, z + a[3] * m, SIGN, o + 0.02)
def panel_(u, v, y, r=0.3, p=5.0, col=0xf6f7ff): k.box('lamp', u - r, u + r, v - r, v + r, y - 0.03, y - 0.01, col, 't'); H.lamps.append((u, v, y - 0.25, p))
STONE = lambda i, j: (0xb9b6ae, 0xb3b0a8, 0xbebbb3, 0xb6b3ac)[(i * 3 + j * 5 + (i * j) % 3) % 4]
GREYW, SILVER, WOODP = 0xc3c6c9, 0xaeb4ba, (0xa58a6a, 0x9c8162, 0xad9272)

# ---- the check-in hall, two floors high
with level(FL, CL, HD): hall(box(0, 0, W, VR), 'lit slabs', STONE, 0xe9e9e6, size=1.2, csize=1.2)
hall(box(PU0, PV, PU1, 0), 'lit slabs', lambda i, j: (0x5c5f63, 0x585b5f)[(i + j) % 2], None, size=1.2); tiles(k, 'lit render', PORCH, CY - 0.03, 1.6, 0xe4e6e8, -1)
tiles(k, 'lit render', box(0, VR, W, 20.0), CL, 1.2, 0xe9e9e6, -1); tiles(k, 'lit slabs', box(0, VR + 0.2, W, 20.0), MZ, 1.6, 0x8f9296, 1)
IE, IW, UB = F((W - 0.35, 0), (W - 0.35, 20), (-1, 0)), F((0.35, 0), (0.35, 20), (1, 0)), F((0, 20.0), (W, 20.0), (0, -1))
for l, u in ((IE, W - 0.35), (IW, 0.35)):
    a, b = span(l, VG, 20, 0, u); plate(k, l, rect(a, b, FL, CL), 'lit render', GREYW, 2.0); q = l.at(u, VG); L2 = F((min(u, W if u > 9 else 0), VG), (max(u, W if u > 9 else 0), VG), (0, -1)); plate(k, L2, rect(0, L2.L, FL, CL), 'lit render', GREYW, 2.0)
    n = 5
    for i in range(1, n): y = FL + (CL - FL) * i / n; l.block(k, 'lit render', a, b, 0, 0.012, y - 0.01, y + 0.01, 0x9a9ea3, 'i')
plate(k, UB, rect(0, W, MZ, CL), 'lit render', 0xd7d9da, 2.0)
R = F((0, VR), (W, VR), (0, -1)); r = lambda u: R.at(u, VR)
DOOR1, DOOR2 = (r(DP) - 2.1, r(DP) + 2.1, HD), (r(AR) - 2.1, r(AR) + 2.1, HD); AL = (*sorted((r(10.7), r(15.9))), LC - 0.12); ST = (*sorted((r(0.35), r(2.75))), 40)
WN1, WN2 = tuple(sorted((r(8.4), r(10.3)))), tuple(sorted((r(16.3), r(17.8))))
room(R, FL, LC, 'lit render', SILVER, [DOOR1, DOOR2, AL, ST], walls=False); shut(R, 0, W, [DOOR1[:2], DOOR2[:2]])
x0, x1 = sorted((r(2.75), r(W - 0.35)))
R.block(k, 'lit render', x0, x1, 0.0, 0.1, LC, 34.75, BAND, 'i'); R.block(k, 'lit metal', x0, x1, 0.1, 0.55, LC - 0.02, LC + 0.12, 0xb9bdc2, 'i'); R.block(k, 'lit metal', x0, x1, -0.25, 0.12, 34.75, 34.82, 0xc5c9cd, '')
back = F((2.75, VR + 0.25), (W - 0.35, VR + 0.25), (0, 1)); plate(k, back, rect(0, back.L, MZ, 34.75), 'lit render', BAND, 2.0)
for i in range(1, 9): x = x0 + (x1 - x0) * i / 9; R.block(k, 'lit render', x - 0.008, x + 0.008, 0.1, 0.106, LC + 0.12, 34.75, 0x4d627e, 'i')
for u in (8.1, 10.5, 16.1, 18.05): x = r(u); R.block(k, 'lit render', x - 0.16, x + 0.16, 0, 0.12, FL, LC, 0xd3d6d8, 'i')
for u in (8.1, 16.1): k.box('lit render', u - 0.24, u + 0.24, 13.5, 13.98, MZ, CL, 0xf0f0ee, 'tb')
for (a, b), t in ((WN1, 0), (WN2, 1)):                                       # (the ticket office and the office at the other end: violet below, a window over it)
    R.block(k, 'lit render', a + 0.05, b - 0.05, 0, 0.05, FL + 0.25, FL + 1.25, VIO, 'i'); R.block(k, 'lit metal', a + 0.05, b - 0.05, 0, 0.06, FL, FL + 0.25, 0xa7abb0, 'i'); R.block(k, 'lit render', a + 0.05, b - 0.05, 0, 0.03, FL + 1.25, FL + 2.55, 0x6f6a58, 'i')
    R.block(k, 'lit metal', a + 0.05, b - 0.05, 0, 0.2, FL + 1.22, FL + 1.28, 0xc5c9cd, 'i'); R.block(k, 'lit render', a + 0.05, a + 0.13, 0, 0.06, FL + 1.25, FL + 2.6, VIO, 'i'); R.block(k, 'lit render', b - 0.13, b - 0.05, 0, 0.06, FL + 1.25, FL + 2.6, VIO, 'i')
    R.sheet(k, 'lamp', a + 0.3, b - 0.3, FL + 2.3, FL + 2.36, 0xfff1d0, 0.05)
# the alcove with the two desks and their belts
c0, c1 = 10.7, 15.9; AV = 15.9
tiles(k, 'lit slabs', box(c0, VR, c1, AV), FL, 1.2, STONE, 1); tiles(k, 'lit render', box(c0, VR, c1, AV), LC - 0.12, 1.4, 0xe8e6de, -1)
for l in (F((c0, AV), (c1, AV), (0, -1)), F((c0, VR), (c0, AV), (1, 0)), F((c1, VR), (c1, AV), (-1, 0))): plate(k, l, rect(0, l.L, FL, LC - 0.12), 'lit render', CREAM, 1.8)
l = F((c0, AV), (c1, AV), (0, -1)); x = l.at(15.1, AV); l.block(k, 'lit render', x - 0.5, x + 0.5, 0, 0.05, FL, FL + 2.15, 0x55585e, 'ib'); l.block(k, 'lit metal', x + 0.32, x + 0.42, 0.05, 0.1, FL + 1.02, FL + 1.07, STEEL_, 'i')
for u in (14.25, 11.95):                                                    # (a desk, its belt on the right of who stands before it: towards the smaller u)
    k.box('lit render', u - 0.7, u + 0.7, 13.05, 13.75, FL + 0.16, FL + 1.12, 0xe7e4da, ''); fr = F((u - 0.7, 13.05), (u + 0.7, 13.05), (0, -1)); fr.block(k, 'lit render', 0.1, fr.L - 0.02, 0, 0.03, FL + 0.2, FL + 1.0, VIO, 'i'); fr.block(k, 'lit metal', 0.0, fr.L, 0, 0.025, FL, FL + 0.2, 0xb0b4b9, 'i'); fr.block(k, 'lit metal', 0.25, fr.L - 0.25, 0.03, 0.08, FL + 0.7, FL + 0.74, 0xd5d9dd, 'i')
    k.box('lit render', u - 0.32, u + 0.02, 13.25, 13.3, FL + 1.12, FL + 1.45, 0x202226, 'b'); k.box('lit render', u + 0.25, u + 0.5, 13.1, 13.12, FL + 1.12, FL + 1.38, 0xf4f1e8, 'b'); chair(k, u, 14.4, (0, -1), 0x34373d)
    b0, b1 = u - 1.42, u - 0.82; k.box('lit metal', b0, b1, 12.8, 15.7, FL, FL + 0.28, 0x6d7177, 'b'); k.box('lit render', b0 + 0.07, b1 - 0.07, 12.85, 15.7, FL + 0.28, FL + 0.3, 0x2d2f33, 'b'); [k.box('lit metal', e - 0.03, e + 0.03, 12.8, 15.7, FL + 0.28, FL + 0.42, 0xa4a8ad, 'b') for e in (b0, b1)]
    k.box('lit render', b0 + 0.12, b1 - 0.1, 13.6, 14.3, FL + 0.3, FL + 0.3 + (0.62 if u > 13 else 0.45), 0x7c3a3a if u > 13 else 0x3c5a7c, 'b'); k.bar('lit metal', (b0 + 0.2, 13.95, FL + 0.95), (b1 - 0.2, 13.95, FL + 0.95), 0.03, 0.03, SIGN) if u > 13 else None
strip(k, (11.2, 14.4), (15.4, 14.4), LC - 0.15, 0.14, 2.2)
y = LC + 0.3; W_ = 0xf2f2ee
for u, w, t, a in ((17.0, 1.5, [('Info', W_), ('Info', YEL)], 'd'), (14.4, 1.9, [('Registreerimine', W_), ('Check in', YEL)], 'd'), (11.8, 1.9, [('Registreerimine', W_), ('Check in', YEL)], 'd'), (9.35, 1.9, [('Piletikassa', W_), ('Ticket office', YEL)], 'd'), (DP, 2.4, [('Väljuvad lennud', W_), ('Departures', YEL)], 'd'), (AR, 2.4, [('Saabuvad lennud', W_), ('Arrivals', YEL)], 'l')): sign(R, r(u), y, w, t, 0.5, 0.2, 0.1, a)
x = r(13.1); [R.block(k, 'lit render', x + g - 0.62, x + g + 0.62, 0.1, 0.2, LC + 0.95, LC + 1.7, 0x101114, 'i') for g in (-0.64, 0.64)]
for g, rows in ((-0.64, ('12:05 HELSINKI', '17:40 HELSINKI')), (0.64, ('11:35 HELSINKI', '17:10 HELSINKI'))):
    R.sheet(k, 'lit render', x + g - 0.58, x + g + 0.58, LC + 1.5, LC + 1.66, 0x2f5ea8, 0.21); [letters(k, R, x + g, LC + 1.3 - 0.2 * i, t, 0.1, 0xffe9a0, 0.215, 'lamp') for i, t in enumerate(rows)]
for d, c in ((DOOR1, DP), (DOOR2, AR)):                                       # (the sliding doors, open: frosted leaves on both sides, a white frame)
    neck(R, (d[0] + d[1]) / 2, 4.2, HD, 0.3, 0xe3e6e8); R.block(k, 'lit metal', d[0] - 0.1, d[1] + 0.1, 0, 0.14, HD, HD + 0.1, 0xe6e8ea, 'i')
    for a in (d[0] - 0.02, d[1] - 0.08): R.block(k, 'lit metal', a, a + 0.1, 0, 0.1, FL, HD, 0xe6e8ea, 'i')
# the stair at the end of the row, up to the box of wood
n = 20; h_ = (MZ - FL) / n
for i in range(n): v = 9.6 + i * 0.29; k.box('lit slabs', 0.4, 2.6, v, v + 0.29, FL, FL + h_ * (i + 1), 0xa9a7a1, 'b')
post(1.5, 11.4, 1.15, 1.8, 36.0)
sw = F((2.75, VR), (2.75, 20), (-1, 0)); plate(k, sw, rect(0, sw.L, FL, MZ), 'lit render', SILVER, 1.8); sb = F((0.35, 15.6), (2.75, 15.6), (0, -1)); plate(k, sb, rect(0, sb.L, FL, MZ), 'lit render', SILVER, 1.8)
for y in (0.55, 0.95): k.bar('lit metal', (2.62, 9.6, FL + y), (2.62, 15.4, MZ + y), 0.05, 0.05, STEEL_)
for i in range(0, n + 1, 2): v = 9.6 + i * 0.29; k.bar('lit metal', (2.62, v, FL + h_ * i), (2.62, v, FL + h_ * i + 0.95), 0.035, 0.035, STEEL_, 'az')
WB = F((0.35, 16.2), (8.6, 16.2), (0, -1)); WS = F((8.6, 16.2), (8.6, 20), (1, 0))
for l in (WB, WS):
    for j in range(12): y0, y1 = MZ + 2.2 * j / 12, MZ + 2.2 * (j + 1) / 12; plate(k, l, rect(0, l.L, y0, y1 - 0.015), 'lit wood', WOODP[(j * 7) % 3], 3.0); plate(k, l, rect(0, l.L, y1 - 0.015, y1), 'lit render', 0x5a4c3c, 3.0)
    l.sheet(k, 'lit render', 0, l.L, MZ + 2.2, MZ + 3.1, 0xc9d3d0, 0.0); l.sheet(k, 'lamp', 0.1, l.L - 0.1, MZ + 2.95, MZ + 3.02, 0xfff0d0, 0.01); n = round(l.L / 1.4)
    for i in range(n + 1): x = l.L * i / n; l.block(k, 'lit metal', x - 0.03, x + 0.03, -0.05, 0.05, MZ + 2.2, MZ + 3.1, 0x8d9298, 'b')
    for y in (MZ + 2.18, MZ + 3.08): l.block(k, 'lit metal', 0, l.L, -0.05, 0.07, y, y + 0.08, 0xb9bdc2, '')
sign(WB, WB.at(4.6, 16.2), MZ + 1.3, 2.2, [('Ootesaal | Kohvik', W_), ('Waiting room | Café', YEL)], 0.5, 0.12, 0.1, 'r')
tiles(k, 'lit render', box(0.35, 16.2, 8.6, 20), MZ + 3.14, 2.0, 0xd3d5d6, 1)
for u in (3.6, 7.6, 12.45, 17.3, 21.3):
    for v in (2.6, 6.2, 9.8, 15.0): panel_(u, v, CL, 0.32, 9.0) if v < 14 or u > 9 else None
# along the glass: seats, plants, a stand of leaflets, a pair of trolleys
def seats(u, v, n, way, col=0x2f3238, back=True):
    """A row of airport seats on a beam."""
    a = (u - way[0] * n * 0.3, v - way[1] * n * 0.3); q = (-way[1], way[0]); L_ = F(a, (u + way[0] * n * 0.3, v + way[1] * n * 0.3), q); L_.block(k, 'lit metal', 0.1, n * 0.6 - 0.1, -0.04, 0.04, FL + 0.32, FL + 0.38, 0x8d9298, '')
    for x in (0.4, n * 0.6 - 0.4): L_.block(k, 'lit metal', x - 0.03, x + 0.03, -0.28, 0.28, FL, FL + 0.05, 0x8d9298, 'b'); L_.block(k, 'lit metal', x - 0.03, x + 0.03, -0.03, 0.03, FL, FL + 0.34, 0x8d9298, 'tb')
    for i in range(n):
        x = 0.05 + i * 0.6; L_.block(k, 'lit render', x, x + 0.5, -0.22, 0.26, FL + 0.4, FL + 0.46, col, ''); L_.block(k, 'lit render', x, x + 0.5, -0.27, -0.21, FL + 0.46, FL + 0.95, col, 'b')
    post(u, v, n * 0.3, 0.32, FL + 0.95, way)
for u in (4.2, 20.4): seats(u, 1.35, 6, (1, 0))
for u in (1.2, 7.6, 16.7, 23.6): k.lathe('lit render', u, 1.3, [(0.26, FL), (0.34, FL + 0.55), (0.3, FL + 0.55), (0, FL + 0.5)], 0xe6e4dd, 12); leaves(k, u, 1.3, FL + 0.5, 1.15, 13); post(u, 1.3, 0.34, 0.34, FL + 1.2)
E1 = F((W - 0.35, VG), (W - 0.35, VR), (-1, 0)); e = lambda v: E1.at(W - 0.35, v)
for v, cols in ((8.2, (0xe9dcc0, 0x2f5ea8, 0xf4c531)), (10.6, (0x9fc3d8, 0xf3efe2, 0x5f8f6a))):                 # (two big pictures: Tartu's river and arches, made up)
    x = e(v); E1.block(k, 'lit render', x - 0.95, x + 0.95, 0, 0.05, FL + 0.9, FL + 2.7, 0x2a2c30, 'i'); E1.sheet(k, 'lit render', x - 0.88, x + 0.88, FL + 0.97, FL + 2.63, cols[0], 0.06); E1.sheet(k, 'lit render', x - 0.88, x + 0.88, FL + 0.97, FL + 1.45, cols[1], 0.065); disk_(E1, x + 0.3, FL + 2.05, 0.28, 0.066, cols[2], k, 'lit render', 18)
    for g in (-0.5, 0.05): P_ = [E1.P(x + g + 0.27 * math.cos(t) - 0.0, 0.07, FL + 1.45 + 0.34 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]; k.face('lit render', P_, dim(cols[1], 0.82), E1.N)
for i in range(3): v = 7.3 + i * 0.28; k.box('lit metal', 23.2, 23.9, v, v + 0.05, FL + 0.35, FL + 0.9, STEEL_, ''); k.box('lit metal', 23.2, 23.9, v, v + 0.25, FL + 0.18, FL + 0.23, STEEL_, '')
post(23.55, 7.65, 0.5, 0.5, FL + 1)
stand = F((23.0, 11.7), (24.4, 11.7), (0, -1)); counter(k, stand, 0.0, 1.4, 0x5b5fc0, 0xe7e4da, solid=True)
for v in (-6.6, -2.4): panel_(MID, v, CY, 0.2, 4.0, 0xfff3dc)

# ---- the departures: security and the waiting room by gate 1
with zone('b'):
    k = kit('in'); L0, L1 = 3.45, 12.3
    DEP = unary_union([box(L0, VR, 8.3, 16.3), box(L0, 16.3, L1, VB)]); hall(DEP, 'lit slabs', lambda i, j: (0x8f9499, 0x898e93, 0x959a9f)[(i * 2 + j) % 3], 0xe9e9e6, size=1.2, csize=1.2)
    lw, lb, le, lf, lg = F((L0, VR + 0.3), (L0, VB - 0.3), (1, 0)), F((8.3, 16.3), (L1, 16.3), (0, 1)), F((L1, 16.3), (L1, VB - 0.3), (-1, 0)), F((L0, VB - 0.3), (L1, VB - 0.3), (0, -1)), F((8.3, VR + 0.3), (8.3, 16.3), (-1, 0))
    g = neck(lf, lf.at(G1, VB - 0.3), 4.2, HD, 0.3, 0xb9bdc2); room(lw, FL, LC, 'lit render', 0xdcdfe0); room(lb, FL, LC, 'lit render', 0xdcdfe0); room(le, FL, LC, 'lit render', 0x7f93ad); room(lg, FL, LC, 'lit render', 0xdcdfe0); room(lf, FL, LC, 'lit render', 0xdcdfe0, [g])
    rb = F((L0, VR + 0.3), (8.3, VR + 0.3), (0, 1)); q = rb.at(DP, VR + 0.3); plate(k, rb, rect(0, rb.L, FL, LC).difference(rect(q - 2.1, q + 2.1, FL - 1, HD)), 'lit render', 0xdcdfe0, 1.8)
    # (the X-ray machine on its rollers, trays, the arch one goes through)
    k.box('lit render', 8.95, 10.05, 18.0, 20.1, FL + 0.35, FL + 1.5, 0xd8dcdf, ''); k.box('lit render', 8.94, 10.06, 18.5, 19.6, FL + 0.9, FL + 1.2, 0x2f5ea8, 'tb')
    for v0, v1 in ((16.9, 18.0), (20.1, 21.9)):
        k.box('lit metal', 9.0, 10.0, v0, v1, FL + 0.68, FL + 0.74, 0x9da2a8, ''); [k.box('lit metal', 9.05, 9.95, v, v + 0.06, FL + 0.74, FL + 0.77, 0xd0d4d8, 'b') for v in np.arange(v0 + 0.05, v1 - 0.05, 0.14)]; [k.box('lit metal', u, u + 0.05, v, v + 0.05, FL, FL + 0.68, 0x8d9298, 'tb') for u in (9.05, 9.9) for v in (v0 + 0.1, v1 - 0.15)]
    for v, c in ((17.2, 0x7a7f86), (20.7, 0x7a7f86), (21.3, 0x7a7f86)): k.box('lit render', 9.15, 9.85, v, v + 0.45, FL + 0.77, FL + 0.87, c, 'b')
    for v in (18.02, 20.08): fc = F((9.2, v), (9.8, v), (0, -1 if v < 19 else 1)); fc.sheet(k, 'lit render', 0, 0.6, FL + 0.78, FL + 1.2, 0x17181b, 0.03)
    post(9.5, 19.4, 0.56, 2.55, FL + 1.5); k.box('lit render', 10.5, 11.6, 18.6, 19.3, FL, FL + 0.95, 0xc9c6bc, 'b'); k.box('lit render', 10.8, 11.35, 18.75, 18.8, FL + 0.95, FL + 1.35, 0x202226, 'b'); post(11.05, 18.95, 0.6, 0.4, FL + 1.3); chair(k, 11.05, 19.9, (0, -1), 0x34373d)
    for u in (3.72, 8.28): k.box('lit render', u - 0.13, u + 0.13, 18.7, 19.4, FL, HD - 0.12, 0xd8dcdf, 'b'); post(u, 19.05, 0.16, 0.38, HD); fc = F((u - 0.13, 18.7), (u + 0.13, 18.7), (0, -1)); fc.sheet(k, 'lamp', 0.08, 0.18, FL + 0.4, FL + 2.6, 0x8fe0a0, 0.01)
    k.box('lit render', 3.6, 8.4, 18.7, 19.4, HD - 0.12, HD + 0.06, 0xd8dcdf, ''); ar = F((3.6, 18.7), (8.4, 18.7), (0, -1)); letters(k, ar, ar.L / 2, HD - 0.085, 'TURVAKONTROLL  SECURITY', 0.11, 0x2a2c30, 0.02, 'lit render')
    for v in (24.0, 26.6): seats(10.6, v, 5, (1, 0)); seats(10.6, v + 0.72, 5, (-1, 0))
    k.lathe('lit render', 11.6, 29.5, [(0.26, FL), (0.34, FL + 0.55), (0.3, FL + 0.55), (0, FL + 0.5)], 0xe6e4dd, 12); leaves(k, 11.6, 29.5, FL + 0.5, 1.2, 13); post(11.6, 29.5, 0.34, 0.34, FL + 1.2)
    x = lf.at(9.7, VB - 0.3); sign(lf, x, FL + 1.9, 1.9, [('Värav 1', W_), ('Gate 1', YEL)], 0.55, 0.1, 0.1, 'r' if lf.at(G1, VB) > x else 'l'); lf.block(k, 'lit render', x - 0.95, x + 0.95, 0, 0.03, FL + 0.75, FL + 1.75, 0x5d7488, 'i')
    for v, c in ((17.5, 0xe9b44c), (22.4, 0x9fc3d8), (25.4, 0xd9a088)): x = lw.at(L0, v); lw.block(k, 'lit render', x - 0.8, x + 0.8, 0, 0.05, FL + 0.95, FL + 2.45, 0x2a2c30, 'i'); lw.sheet(k, 'lit render', x - 0.74, x + 0.74, FL + 1.0, FL + 2.4, c, 0.06); lw.sheet(k, 'lit render', x - 0.74, x + 0.74, FL + 1.0, FL + 1.35, 0xf3efe2, 0.065); disk_(lw, x + 0.2, FL + 1.85, 0.3, 0.066, 0xf6ead2, k, 'lit render', 18)
    x = le.at(L1, 22.6); le.block(k, 'lit render', x - 0.7, x + 0.7, 0, 0.09, FL + 1.75, FL + 2.55, 0x101114, 'i'); le.sheet(k, 'lit render', x - 0.64, x + 0.64, FL + 2.36, FL + 2.5, 0x2f5ea8, 0.1); letters(k, le, x, FL + 2.12, '12:05 HELSINKI', 0.12, 0xffe9a0, 0.1, 'lamp'); letters(k, le, x, FL + 1.88, 'GATE 1', 0.12, 0x9fe0a8, 0.1, 'lamp')
    for v in (14.8, 17.4, 20.4, 23.2, 26.0, 28.8):
        for u in (5.9, 10.4): panel_(u, v, LC, 0.3, 3.4) if v > 16 or u < 8 else None

# ---- the arrivals: the baggage belt between gate and hall
with zone('c'):
    k = kit('in'); A0, A1 = 12.7, W - 0.35
    ARR = unary_union([box(18.05, VR, A1, 16.3), box(A0, 16.3, A1, 26.7), box(A0, 26.7, 20.8, VB)]); hall(ARR, 'lit slabs', lambda i, j: (0xb0aca2, 0xaaa69c, 0xb6b2a8)[(i * 2 + j) % 3], 0xe9e9e6, size=1.2, csize=1.2)
    W1, W2, W3, W4, W5, W6, W7 = F((A0, 16.3), (A0, VB - 0.3), (1, 0)), F((A0, 16.3), (18.05, 16.3), (0, 1)), F((18.05, VR + 0.3), (18.05, 16.3), (1, 0)), F((A1, VR + 0.3), (A1, 26.7), (-1, 0)), F((20.8, 26.7), (A1, 26.7), (0, -1)), F((20.8, 26.7), (20.8, VB - 0.3), (-1, 0)), F((A0, VB - 0.3), (20.8, VB - 0.3), (0, -1))
    g = neck(W7, W7.at(G2, VB - 0.3), 4.2, HD, 0.3, 0xb9bdc2)
    for l in (W1, W2, W3, W4, W5, W6): room(l, FL, LC, 'lit render', 0x7f93ad if l is W2 else 0xe0ddd4)
    room(W7, FL, LC, 'lit render', 0xe0ddd4, [g]); rb = F((18.05, VR + 0.3), (A1, VR + 0.3), (0, 1)); q = rb.at(AR, VR + 0.3); plate(k, rb, rect(0, rb.L, FL, LC).difference(rect(q - 2.1, q + 2.1, FL - 1, HD)), 'lit render', 0xe0ddd4, 1.8)
    # (the belt goes round a long island)
    cu, v0, v1, ro, ri = 14.35, 18.6, 24.4, 1.25, 0.5; nn = 12
    def loop(r): return [(cu + r * math.cos(math.pi + math.pi * i / nn), v0 + r * math.sin(math.pi + math.pi * i / nn)) for i in range(nn + 1)] + [(cu + r * math.cos(math.pi * i / nn), v1 + r * math.sin(math.pi * i / nn)) for i in range(nn + 1)]
    O_, I_ = loop(ro), loop(ri)
    for i in range(len(O_)):
        a, b, c, d = O_[i], O_[(i + 1) % len(O_)], I_[(i + 1) % len(O_)], I_[i]; m = ((a[0] + b[0]) / 2 - cu, (a[1] + b[1]) / 2 - min(v1, max(v0, (a[1] + b[1]) / 2)), 0)
        if math.dist(a, b) < 1e-3: continue
        n_ = max(1, round(math.dist(a, b) / 0.5))
        for j in range(n_):
            t0, t1 = j / n_, (j + 0.94) / n_; k.face('lit render', [(*lerp(a, b, t0), FL + 0.42), (*lerp(a, b, t1), FL + 0.42), (*lerp(d, c, t1), FL + 0.5), (*lerp(d, c, t0), FL + 0.5)], 0x26282c, (0, 0, 1))
        k.face('lit metal', [(*a, FL), (*b, FL), (*b, FL + 0.44), (*a, FL + 0.44)], 0xb4b8bd, m); k.face('lit metal', [(*d, FL + 0.48), (*c, FL + 0.48), (*c, FL + 0.95), (*d, FL + 0.95)], 0xc9ccd0, m)
    k.face('lit metal', [(*p, FL + 0.95) for p in I_], 0xd5d8db, (0, 0, 1)); post(cu, (v0 + v1) / 2, ro + 0.05, (v1 - v0) / 2 + ro + 0.05, FL + 1.0)
    for t, h, w, l_, c in ((0.08, 0.6, 0.4, 0.62, 0x34507c), (0.3, 0.45, 0.35, 0.5, 0x7c3a3a), (0.62, 0.62, 0.42, 0.65, 0x2d2f33), (0.86, 0.4, 0.35, 0.55, 0x5a7a5a)): v = v0 + (v1 - v0) * t; u = cu + (0.88 if t < 0.5 else -0.88); k.box('lit render', u - w / 2, u + w / 2, v - l_ / 2, v + l_ / 2, FL + 0.46, FL + 0.46 + h * 0.6, c, 'b'); k.box('lit render', u - 0.03, u + 0.03, v - 0.1, v + 0.1, FL + 0.46 + h * 0.6, FL + 0.5 + h * 0.6, SIGN, 'b')
    for v in (20.0, 23.0): k.box('lit render', cu - 0.35, cu + 0.35, v - 0.03, v + 0.03, FL + 0.95, FL + 1.75, 0x2f5ea8, 'b'); [letters(k, F((cu - 0.35, v + g_ * 0.03), (cu + 0.35, v + g_ * 0.03), (0, g_)), 0.35, FL + 1.2, '1', 0.4, 0xf4f6f8, 0.01, 'lit render') for g_ in (-1, 1)]
    x = W2.at(15.2, 16.3); sign(W2, x, FL + 2.0, 2.4, [('Pagas', W_), ('Baggage', YEL)], 0.6, 0.1, 0.1, 'd')
    for i in range(6): v = 18.4 + i * 0.3; k.box('lit metal', 23.45, 24.15, v, v + 0.05, FL + 0.35, FL + 0.95, STEEL_, ''); k.box('lit metal', 23.45, 24.15, v, v + 0.27, FL + 0.18, FL + 0.23, STEEL_, '')
    post(23.8, 19.25, 0.42, 1.0, FL + 1)
    for v, c in ((21.8, 0x7fa98a), (24.4, 0xe9b44c), (15.0, 0x9fc3d8)): x = W4.at(A1, v); W4.block(k, 'lit render', x - 0.95, x + 0.95, 0, 0.06, FL + 0.85, FL + 2.55, 0x2a2c30, 'i'); W4.sheet(k, 'lit render', x - 0.88, x + 0.88, FL + 0.92, FL + 2.48, c, 0.07); W4.sheet(k, 'lit render', x - 0.88, x + 0.88, FL + 0.92, FL + 1.3, 0xf3efe2, 0.075); disk_(W4, x - 0.3, FL + 1.9, 0.3, 0.077, 0xf6ead2, k, 'lit render', 18)
    x = W4.at(A1, 21.8); letters(k, W4, x, FL + 1.02, 'TERE TULEMAST TARTUSSE', 0.115, 0x2a2c30, 0.08, 'lit render')
    for u, v in ((20.3, 14.8), (14.4, 17.6), (18.4, 17.6), (22.6, 17.6), (14.4, 21.4), (18.4, 21.0), (22.6, 21.0), (18.4, 24.4), (22.6, 24.4), (14.4, 25.4), (15.0, 28.4), (18.6, 28.4)): panel_(u, v, LC, 0.3, 3.4)

shine((0.4, 0.4, W - 0.4, VR), CL, FL, 0.5, 5); shine((3.5, 13.3, 12.3, 30.3), LC, FL, 0.45, 5); shine((12.7, 16.3, W - 0.4, 30.3), LC, FL, 0.45, 5)
H.bright = 0.62
H.base = [([(0, 0), (W, 0), (W, VR), (0, VR)], FL, CL), ([(0, VR), (W, VR), (W, D), (0, D)], FL, LC), (ring_(LOW), FL, LC), (ring_(PORCH), FL, CY - 0.05)]; H.banked = True
H.hide = unary_union([HALL.buffer(0.3, join_style=2), box(1.9, 26, 22.3, 34.4), box(PU0 - 0.6, -9.9, PU1 + 0.6, 0.5)])
finish(ground=30.1, power=1.25, free=H.hide, zones={'a': (12.4, 5, 33, 20), 'b': (7.8, 22, 32, 13), 'c': (18.6, 22, 32, 13)})
