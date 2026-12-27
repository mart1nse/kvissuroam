"""Inside the Vanemuine concert house (Vanemuise 6, 1970): off the terrace by any of its three glass doors into the foyer, by one of two doors into the great hall,
down the aisle beside the seats, up a ramp onto the stage, past the piano and back up the other aisle (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks
in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan"). Its outside is landmarks.py's kh_block, its
terrace, ramp and steps are src/world/kontserdimaja.js's and stay as they were.
Known: the three doors and the terrace (street photographs), the block over them and the brick box of the hall behind it (the survey: 20 by 40 m, 17 m high); from the
house's own pages (vanemuine.concert.ee, its halls to let and its catering): a hall of 400 m2, 11 m high, for up to 900, and how all of it looks: dark walls with pale panels
under lamps, green seats, balconies that fall along the sides, the organ on its red wall over a pale stage, black beams of stage lamps; the white foyer with light out of a
long hollow in the ceiling, mirrors, green benches, oak desks before the cloakrooms; the café. No floor plan was found. Guessed: that hall and foyer lie level with the
terrace, what lies where in the foyer (the cloakroom is a floor down in life), the stage's size, its two ramps for its steps.
Run: /tmp/bv/bin/python tools/tartu/blender/vanemuinehall.py (then landmarks.py --file kontserdimaja, if its doors changed)"""
from inside import *

DS, DV = (0.770, -0.637), (0.637, 0.770); AT = lambda s, v: (1485.0 + DS[0] * s + DV[0] * v, 3237.5 + DS[1] * s + DV[1] * v)      # (kontserdimaja.js's own frame)
FL, CE, HEAD, HI = 20.0, 23.7, 22.86, 31.0
U1, VB, H0, H1, VE = 37.0, -13.8, 9.7, 30.3, -41.2                      # (the foyer's end by the yard and its back, the hall's sides and its end)
OUT = [(0.3, 0), (U1, 0), (U1, VB), (H1, VB), (H1, VE), (H0, VE), (H0, VB), (0.3, VB)]
begin('vanemuinehall', AT(41, 5.6), AT(0, 5.6), OUT, FL, CE, HEAD, 28.0); H.banked = True
DOORS = ((25.1, 4.5, 'the west door'), (14.2, 5.3, 'the middle door'), (5.5, 3.5, 'the east door'))
for u, w, n in DOORS: door(n, (u, 0), w, 0.4, g=FL)
GATES, GW = (12.5, 27.5), 4.6; A0, A1 = 10.0, 30.0; S0, S1 = 15.0, 25.0   # (the doors from the foyer into the hall; its inner sides; the seats' block)
STAGE, RISE, RAMP, LIP = 0.85, 5.0, -34.6, -33.2; HB = -40.9; V0 = VB - 0.5
OAKY, WHITE_, INK, COAL, STEELY = 0xa8713f, 0xeceae5, 0x2c2a2e, 0x34353a, 0xb4b8bb
PLUM, PIERS, WASH, GREEN, PALEWOOD, STAGEWOOD, GILT = 0x554a55, 0x453c46, 0x7d746d, 0x42665f, 0xc99c62, 0xd3b48c, 0xc79a4a       # (the hall's dark walls and piers, the panels under their lamps, the seats)
parts.hold(0.2)                                                         # (a hall this dark is its own colours, not the town's pastel)
k = kit('in')

# ---------------------------------------------------------------- floors and ceilings
FOYER, HALL_ = box(0.3, VB, U1, 0), box(H0, VE, H1, VB)
CAFE, BAND = box(0.3, VB, 9.2, -8.9), box(1.9, -11.9, 32.0, -1.9)       # (the café's carpet; the dark strip that frames the pale tiles)
COFFER = box(11.0, -8.5, 30.0, -5.3)                                    # (the long hollow in the ceiling the light comes out of)
tone = lambda c, q=0.06: (lambda i, j: dim(c, 1 - q / 2 + q * ((i * 5 + j * 3) % 4) / 3))
hall(BAND.buffer(-0.62, join_style=2).difference(CAFE), 'lit slabs', tone(0xe0dccf, 0.05), None, size=1.2)
hall(BAND.difference(BAND.buffer(-0.62, join_style=2)).difference(CAFE), 'lit polished', 0x4a4b50, None, size=0.62)
hall(FOYER.difference(BAND).difference(CAFE), 'lit terrazzo', tone(0x9d9c99), None, size=1.2)
hall(CAFE, 'lit cloth', tone(0xc79a3c, 0.05), None, size=2.0)
tiles(k, 'lit render', FOYER.difference(COFFER), CE, 2.25, WHITE_, -1); tiles(k, 'lit render', COFFER, CE + 0.5, 1.9, WHITE_, -1)
for l in sides([(11.0, -8.5), (30.0, -8.5), (30.0, -5.3), (11.0, -5.3)]):
    m = l if l.off(20.5, -6.9) > 0 else Line(l.a, l.b, (-l.n[0], -l.n[1])); inner(k, m, 0, m.L, CE, CE + 0.5, 'lit render', WHITE_, 1.9, ())
    for i in range(max(1, round(m.L / 2.7))): n = max(1, round(m.L / 2.7)); H.lamps.append((*m.p(m.L * (i + 0.5) / n, 0.3), CE + 0.28, 3.0))
    m.block(k, 'lamp', 0.1, m.L - 0.1, 0.0, 0.05, CE + 0.12, CE + 0.2, 0xffffff, 'iaz', True)
up = lambda v: FL + STAGE * (RAMP + RISE - v) / RISE
wood = lambda i, j: dim(0xa87c50, 0.9 + 0.16 * ((i * 5 + j * 3) % 4) / 3)
aisles = [box(H0, RAMP, S0, RAMP + RISE), box(S1, RAMP, H1, RAMP + RISE)]
with level(FL + STAGE, HI):
    hall(box(H0, VE, H1, RAMP).union(box(S0, RAMP, S1, LIP)), 'lit boards', lambda i, j: dim(STAGEWOOD, 0.94 + 0.1 * ((i * 5 + j * 3) % 4) / 3), None, size=1.6, cy=HI)
with level(FL, HI):
    for q in aisles: hall(q, 'lit boards', wood, None, size=1.6, plane=lambda u, v: up(v), cy=HI)
    hall(HALL_.difference(unary_union(aisles + [box(H0, VE, H1, RAMP), box(S0, RAMP, S1, LIP)])), 'lit boards', wood, None, size=1.6, cy=HI)
H.sunk = [(q, FL) for q in aisles]
H.base = [([(0.3, VB), (U1, VB), (U1, 0), (0.3, 0)], FL, CE)]
shine((2.5, -11.3, 31.4, -2.5), CE, FL, 0.42, 5); shine((A0, HB, A1, RAMP), HI, FL + STAGE, 0.22, 9)


def clad(l, holes, y0, y1, low, high, at=2.4, part='lit boards', size=1.7):
    gone = unary_union(holes) if holes else Polygon()
    plate(k, l, rect(0, l.L, y0, min(y1, FL + at)).difference(gone), part, low, size)
    if y1 > FL + at: plate(k, l, rect(0, l.L, FL + at, y1).difference(gone), 'lit render', high, size)


def words(l, s, y, text, h, col=INK, o=0.05): letters(k, l, s, y, text, h, col, o, 'lit render')


def sconce(l, s):
    """The foyer's wall lamps: a black trough with light standing out of it."""
    l.block(k, 'lit metal', s - 0.06, s + 0.06, 0, 0.1, FL + 1.7, FL + 2.45, INK, 'i'); l.block(k, 'lamp', s - 0.045, s + 0.045, 0.02, 0.09, FL + 2.0, FL + 2.52, 0xfff2dc, 'i', True); H.lamps.append((*l.p(s, 0.4), FL + 2.6, 0.9))


def mirror(l, s, w, y0, y1):
    """A gilt frame and what the glass shows: the pale floor with its dark strip, the white wall across with a cloakroom's opening, the light in the ceiling."""
    for a, d, p, q in ((-w / 2 - 0.12, w / 2 + 0.12, y1, y1 + 0.12), (-w / 2 - 0.12, w / 2 + 0.12, y0 - 0.12, y0), (-w / 2 - 0.12, -w / 2, y0, y1), (w / 2, w / 2 + 0.12, y0, y1)): l.block(k, 'lit wood', s + a, s + d, 0, 0.07, p, q, GILT, 'i')
    h = y1 - y0; f = lambda x, y: l.P(s + x * w, 0.03, y0 + y * h); F = lambda P, c, o=0.0: k.face('lamp', [l.P(s + x * w, 0.03 + o, y0 + y * h) for x, y in P], dim(c, 0.72), l.N, True)
    F([(-0.5, 0), (0.5, 0), (0.5, 0.36), (-0.5, 0.36)], 0xbdbab0); F([(-0.5, 0.36), (0.5, 0.36), (0.5, 0.8), (-0.5, 0.8)], 0xcfd0cd); F([(-0.5, 0.8), (0.5, 0.8), (0.5, 1), (-0.5, 1)], 0xdcdcd8)
    F([(-0.5, 0.1), (0.5, 0.2), (0.5, 0.25), (-0.5, 0.17)], 0x5b5c60, 0.004); F([(-0.32, 0.36), (-0.04, 0.36), (-0.04, 0.72), (-0.32, 0.72)], 0x3a3b41, 0.004); F([(0.05, 0.34), (0.36, 0.34), (0.36, 0.48), (0.05, 0.48)], dim(OAKY, 0.9), 0.004); F([(-0.1, 0.86), (0.5, 0.9), (0.5, 0.96), (0.02, 0.9)], 0xffffff, 0.004)


def couch(l, s0, s1, o0=0.12, o1=0.72):
    """The long upholstered bench along a wall, green velvet on short steel legs."""
    n = max(1, round((s1 - s0) / 1.7))
    for i in range(n):
        a, d = s0 + (s1 - s0) * i / n + 0.01, s0 + (s1 - s0) * (i + 1) / n - 0.01; l.block(k, 'lit cloth', a, d, o0, o1, FL + 0.16, FL + 0.47, dim(GREEN, 0.96 + 0.08 * (i % 2)))
        for x in (a + 0.15, d - 0.15): l.block(k, 'lit metal', x - 0.03, x + 0.03, o1 - 0.12, o1 - 0.06, FL, FL + 0.16, STEELY, 'tb')


# ---------------------------------------------------------------- the foyer: white walls, pale tiles, light out of the ceiling (the house's own photographs)
f = Line((0.6, -0.3), (U1 - 0.3, -0.3), (0, -1)); b = Line((0.6, VB + 0.02), (U1 - 0.3, VB + 0.02), (0, 1)); e = Line((0.6, VB), (0.6, -0.3), (1, 0)); w_ = Line((U1 - 2.7, VB), (U1 - 2.7, -0.3), (-1, 0))
hf = [rect(f.at(u, 0) - w / 2, f.at(u, 0) + w / 2, FL - 0.1, HEAD) for u, w, _ in DOORS]


def white(l, holes, y1=CE):
    clad(l, holes, FL + 0.14, y1, WHITE_, WHITE_, 2.95, 'lit render'); gone = unary_union(holes) if holes else Polygon(); plate(k, l, rect(0, l.L, FL, FL + 0.14).difference(gone), 'lit render', 0x6d6e70, 1.7, 0.012)


white(f, hf)
for u, w, n in DOORS:
    s = f.at(u, 0); edge(k, f, head(s, w, FL - 0.05, HEAD, 0, None), 0.0, 0.02, 'lit metal', COAL)
    out = front(u, 0)
    for i in range(3): out.sheet(kit('far'), 'lit render', out.at(u, 0) - w / 2, out.at(u, 0) + w / 2, FL + (HEAD - FL) * i / 3, FL + (HEAD - FL) * (i + 1) / 3, (0x9b978c, 0xd6d3ca, 0xf2efe6)[i], -0.3)
    for g in (-1, 1):                                                   # (its glass leaves, folded back into the foyer)
        x = u + g * (w / 2 - 0.03); m = Line((x, -0.32), (x, -1.5), (-g, 0)); m.sheet(kit('near'), 'clear', 0, m.L, FL + 0.05, HEAD - 0.06, 0x5a6f74, -0.02)
        for a, c, y0, y1 in ((0, 0.07, FL, HEAD - 0.04), (m.L - 0.07, m.L, FL, HEAD - 0.04), (0.07, m.L - 0.07, FL + 0.02, FL + 0.16), (0.07, m.L - 0.07, HEAD - 0.12, HEAD - 0.04)): m.block(k, 'lit metal', a, c, -0.05, 0.0, y0, y1, COAL)
        m.block(k, 'lit metal', m.L - 0.2, m.L - 0.16, 0, 0.06, FL + 0.8, FL + 1.6, STEELY, 'i')
    k.box('lit cloth', u - w / 2 + 0.2, u + w / 2 - 0.2, -3.0, -0.35, FL, FL + 0.012, 0x3f4045, 'b')
for u in (1.9, 9.0, 18.9, 21.0, 29.4): sconce(f, f.at(u, 0))
couch(f, f.at(8.6, 0), f.at(10.2, 0)); couch(f, f.at(28.8, 0), f.at(32.2, 0)); post(30.5, -0.72, 1.7, 0.3, FL + 0.7)
hb = [rect(b.at(u, 0) - GW / 2, b.at(u, 0) + GW / 2, FL - 0.1, HEAD + 0.1) for u in GATES]
white(b, hb)
for u in GATES:                                                         # (the doors into the hall, of oak, folded back into it)
    s = b.at(u, 0); edge(k, b, head(s, GW, FL - 0.05, HEAD + 0.1, 0, None), -0.55, 0.1, 'lit wood', OAKY)
    for g in (-1, 1):
        x = u + g * (GW / 2 - 0.02); m = Line((x, V0 - 0.02), (x, V0 - 2.2), (-g, 0)); m.block(k, 'lit wood', 0, m.L, -0.06, 0.0, FL + 0.02, HEAD, 0xb9793f, 'b'); m.block(k, 'lit metal', m.L - 0.2, m.L - 0.15, 0, 0.07, FL + 0.8, FL + 1.7, STEELY, 'i')
    words(b, s, HEAD + 0.27, 'SAAL', 0.26, 0x8f9194, 0.03); [sconce(b, s + g * (GW / 2 + 0.5)) for g in (-1, 1)]
for u in (17.1, 20.0, 22.9): mirror(b, b.at(u, 0), 1.7, FL + 0.62, FL + 2.75)
couch(b, b.at(16.0, 0), b.at(24.0, 0)); post(20.0, VB + 0.45, 4.0, 0.33, FL + 0.8)
# the park's end: glass from side to side, the café before it: an ochre carpet, a long green bench under small pictures
WP = [pane(k, e, s, 2.35, FL + 0.12, CE - 0.35, 0, None, 0.25, 'lit metal', COAL, 2, 9, DUSK, 3.2, COAL) for s in (1.6, 4.2, 6.8, 9.4, 12.0)]
clad(e, WP, FL, CE, WHITE_, WHITE_, 3.4, 'lit render')
couch(b, 0.6, 8.0, 0.1, 0.75); b.block(k, 'lit cloth', 0.6, 8.0, 0.02, 0.16, FL + 0.47, FL + 0.95, GREEN, 'i'); post(4.9, VB + 0.45, 3.7, 0.33, FL + 0.8)
for i, (c1, c2) in enumerate(((0xb9c4c9, 0x55707e), (0xd9c9a8, 0x9c6b4a), (0xc9d0bd, 0x6c7f58), (0xe0d3cf, 0x9a5a5a), (0xc7c4d6, 0x5d5a86), (0xe3dcc4, 0xb08a3c), (0xc2cdd0, 0x3f5b62))):
    s = 1.0 + 1.1 * i; w = 0.3 + 0.08 * (i % 3); y = FL + 1.75; b.block(k, 'lit wood', s - w - 0.03, s + w + 0.03, 0, 0.03, y - 0.29, y + 0.29, 0x4b4038, 'i'); b.sheet(k, 'lit render', s - w, s + w, y - 0.26, y + 0.26, c1, 0.034)
    k.face('lit render', [b.P(s - w, 0.037, y - 0.26), b.P(s + w, 0.037, y - 0.26), b.P(s + w, 0.037, y - 0.1 + 0.06 * (i % 3)), b.P(s + 0.1, 0.037, y + 0.02), b.P(s - w, 0.037, y - 0.12)], c2, b.N)
    b.block(k, 'lit metal', s - 0.04, s + 0.04, 0.55, 0.63, CE - 0.3, CE - 0.12, INK); H.lamps.append((*b.p(s, 0.6), CE - 0.36, 0.8))
b.block(k, 'lit metal', 0.6, 8.2, 0.57, 0.61, CE - 0.12, CE - 0.07, INK)
for u, v in ((2.3, -12.2), (4.9, -12.2), (7.5, -12.2), (1.75, -9.6), (1.75, -6.8)):
    k.lathe('lit wood', u, v, [(0.42, FL + 0.7), (0.44, FL + 0.73), (0.0, FL + 0.74)], 0x5b4334, 12, cap=False); k.lathe('lit metal', u, v, [(0.24, FL), (0.04, FL + 0.04), (0.04, FL + 0.7)], INK, 5, cap=False); post(u, v, 0.45, 0.45, FL + 1.0)
    for x, y in ((0, 0.78),) if v < -12 else ((0.78, 0), (0, 0.78)): chair(k, u + x, v + y, (-1, 0) if x == 0 else (0, 1), 0x3a2c26)
words(b, 4.4, FL + 2.75, 'KOHVIK', 0.24, 0x8f9194, 0.03)
# the yard's end: a white wall with the cloakrooms behind dark openings, an oak desk before each
hw = [rect(s - 1.05, s + 1.05, FL + 0.0, FL + 2.6) for s in (2.4, 6.6, 10.8)]; white(w_, hw); r = random.Random(4)
for i, s in enumerate((2.4, 6.6, 10.8)):
    edge(k, w_, head(s, 2.1, FL, FL + 2.6, 0, None), -0.22, 0.0, 'lit render', WHITE_); m = w_.shifted(-0.2); u, v = m.p(s, -1.2)
    for a, c, y0, y1, o, q in ((-1.05, 1.05, FL, FL + 2.7, -2.0, 0x2f3136),): m.sheet(k, 'lit render', s + a, s + c, y0, y1, q, o)
    for g in (-1, 1): x = s + g * 1.05; k.face('lit render', [m.P(x, 0, FL), m.P(x, -2.0, FL), m.P(x, -2.0, FL + 2.7), m.P(x, 0, FL + 2.7)], 0x3b3d42, (0, -g if m.d[1] > 0 else g, 0))
    k.face('lit render', [m.P(s - 1.05, 0, FL + 2.62), m.P(s + 1.05, 0, FL + 2.62), m.P(s + 1.05, -2.0, FL + 2.62), m.P(s - 1.05, -2.0, FL + 2.62)], 0x3b3d42, (0, 0, -1))
    m.block(k, 'lit metal', s - 1.05, s + 1.05, -0.92, -0.88, FL + 1.76, FL + 1.8, STEELY, 'ab')
    for j in range(9):
        x = s - 1.0 + 0.23 * j
        if r.random() < 0.7: m.block(k, 'lit cloth', x, x + 0.17, -1.1, -0.7, FL + 0.65 + 0.25 * r.random(), FL + 1.72, dim(CLOTH[r.randrange(len(CLOTH))], 0.8), 'b')
    H.lamps.append((*m.p(s, -0.45), FL + 2.4, 1.1))
    w_.block(k, 'lit boards', s - 0.95, s + 0.95, 0.35, 1.05, FL, FL + 0.92, 0xb98548, 't'); w_.block(k, 'lit wood', s - 0.97, s + 0.97, 0.33, 1.07, FL + 0.92, FL + 0.98, 0xc79556); post(*w_.p(s, 0.7), 0.37, 0.97, FL + 1.1)
    words(w_, s + 1.6, FL + 2.15, ('1-320', '321-640', '641-900')[i], 0.2, 0x8f9194, 0.02); sconce(w_, s + 2.35)
both(w_.a, w_.b, w_.n, 28.0)
# round pillars of dark speckled granite with steel feet, in the terrace's own rhythm; small round lamps over the edges
for u in (6.2, 19.7, 33.2):
    column(k, u, -7.0, 0.33, 0x74747a, 'lit terrazzo'); k.lathe('lit metal', u, -7.0, [(0.42, FL), (0.42, FL + 0.1), (0.34, FL + 0.16)], STEELY, 14, cap=False)
for i in range(8):
    for v in (-2.6, -11.6):
        u = 3.2 + 4.3 * i
        k.face('lamp', [(u + 0.16 * math.cos(q), v + 0.16 * math.sin(q), CE - 0.012) for q in (math.pi * j / 5 for j in range(10))], 0xfff3df, (0, 0, -1), True); H.lamps.append((u, v, CE - 0.15, 2.6))
for u, v in ((9.7, -1.0), (31.9, VB + 0.8)): plant(k, u, v, 1.6)

# ---------------------------------------------------------------- the great hall: dark walls, panels under their own lamps, green seats, the organ on its red wall
back = Line((A0, V0), (A1, V0), (0, -1)); end_ = Line((A0, HB), (A1, HB), (0, 1)); west, east = Line((A1, HB), (A1, V0), (-1, 0)), Line((A0, HB), (A0, V0), (1, 0))
BY, BV = FL + 4.6, V0 - 4.4; SD, SE_, SF = 2.5, -27.5, -32.0             # (the balcony's floor and front; the side balconies: how deep, where they begin to fall, where they end)
hs = [rect(back.at(u, 0) - GW / 2, back.at(u, 0) + GW / 2, FL - 0.1, HEAD + 0.1) for u in GATES]
clad(back, hs, FL, HI, PLUM, PLUM, 4.2, 'lit render', size=2.0)
sy = lambda v: BY - 1.1 * max(0.0, min(1.0, (SE_ - v) / (SE_ - SF)))    # (the side balcony's floor)


def seat(u, v, y, way, low=False, c=None):
    """A folding seat, green velvet between two arms of pale wood; `way`: where it looks."""
    n = way; d = (-n[1], n[0]); P = lambda s, o, y_: (u + d[0] * s + n[0] * o, v + d[1] * s + n[1] * o, y_); c = c or dim(GREEN, 0.9 + 0.2 * rnd.random())
    k.face('lit cloth', [P(-0.24, -0.2, y + 0.42), P(0.24, -0.2, y + 0.42), P(0.24, -0.27, y + 0.86), P(0.14, -0.28, y + 0.95), P(-0.14, -0.28, y + 0.95), P(-0.24, -0.27, y + 0.86)], dim(c, 0.86), (-n[0], -n[1], 0.1))
    k.face('lit cloth', [P(-0.24, -0.12, y + 0.42), P(0.24, -0.12, y + 0.42), P(0.24, -0.19, y + 0.86), P(0.14, -0.2, y + 0.95), P(-0.14, -0.2, y + 0.95), P(-0.24, -0.19, y + 0.86)], c, (n[0], n[1], 0.1))
    k.face('lit cloth', [P(-0.24, -0.27, y + 0.86), P(-0.14, -0.28, y + 0.95), P(0.14, -0.28, y + 0.95), P(0.24, -0.27, y + 0.86), P(0.24, -0.19, y + 0.86), P(0.14, -0.2, y + 0.95), P(-0.14, -0.2, y + 0.95), P(-0.24, -0.19, y + 0.86)], c, (0, 0, 1))
    if not low: k.face('lit cloth', [P(-0.24, -0.12, y + 0.46), P(0.24, -0.12, y + 0.46), P(0.24, 0.26, y + 0.5), P(-0.24, 0.26, y + 0.5)], c, (0, 0, 1)); k.face('lit cloth', [P(-0.24, 0.26, y + 0.36), P(0.24, 0.26, y + 0.36), P(0.24, 0.26, y + 0.5), P(-0.24, 0.26, y + 0.5)], dim(c, 0.8), (n[0], n[1], 0))
    for q in ((-0.29, -0.25),) if low else ((-0.3, -0.245), (0.245, 0.3)): Line(P(q[0], 0, 0)[:2], P(q[1], 0, 0)[:2], n).block(k, 'lit wood', 0, 0.055, -0.3, 0.16, y + (0.0 if not low else 0.4), y + 0.64, PALEWOOD, 'b')


for l, g in ((west, -1), (east, 1)):
    at = lambda v: l.at(0, v)
    plate(k, l, rect(0, l.L, FL, HI), 'lit render', PLUM, 2.0); U = A1 if g < 0 else A0
    # pale panels between dark piers, a lamp over each: once under the side balcony and once over it
    for i in range(9):
        v = -16.2 - 2.35 * i
        for y0, y1 in ((FL + 0.12, FL + 3.0), (FL + 5.0, FL + 7.7)):
            if v < SF + 1.5 and y0 > FL + 3: continue
            s = at(v)
            if y0 < FL + 1 and i in (2, 6):                             # (a pair of doors of oak instead, the green running man over it)
                l.block(k, 'lit wood', s - 0.92, s + 0.92, 0, 0.06, FL, FL + 2.3, 0xb0702f, 'ib'); l.block(k, 'lit wood', s - 0.012, s + 0.012, 0.06, 0.07, FL, FL + 2.3, INK, 'itb'); [l.block(k, 'lit metal', s + q - 0.02, s + q + 0.02, 0.06, 0.12, FL + 0.9, FL + 1.4, STEELY, 'i') for q in (-0.12, 0.12)]
                l.block(k, 'lamp', s - 0.17, s + 0.17, 0, 0.05, FL + 2.45, FL + 2.6, 0x9fe0b4, 'i', True)
            else: l.sheet(k, 'lit render', s - 0.78, s + 0.78, y0, y1, WASH, 0.03)
            l.block(k, 'lit metal', s - 0.1, s + 0.1, 0.32, 0.5, y1 + 0.32, y1 + 0.5, INK); l.block(k, 'lamp', s - 0.07, s + 0.07, 0.34, 0.48, y1 + 0.29, y1 + 0.32, 0xffe6bd, 't', True); H.lamps.append((*l.p(s, 0.42), y1 + 0.24, 2.4))
        for y0, y1 in ((FL, FL + 3.4), (FL + 4.6, HI)): l.block(k, 'lit render', at(v - 1.17) - 0.18, at(v - 1.17) + 0.18, 0, 0.26, y0, y1, PIERS, 'itb')
    # the side balcony: level from the rear one, then falling towards the stage, its end cut aslant; a closed front with a rail of thin bars
    ks = [BV, -23.0, SE_, SF]; ue = [SD, SD, SD, 0.9]
    for (v0, v1), (d0, d1) in zip(zip(ks, ks[1:]), zip(ue, ue[1:])):
        a, c = (U + g * d0, v0), (U + g * d1, v1); y0, y1 = sy(v0), sy(v1); n = (g, 0)
        k.face('lit boards', [(U, v0, y0), a + (y0,), c + (y1,), (U, v1, y1)], 0x4a4046, (0, 0, 1)); k.face('lit render', [(U, v0, y0 - 0.4), a + (y0 - 0.4,), c + (y1 - 0.4,), (U, v1, y1 - 0.4)], 0xb8aca4, (0, 0, -1))
        for q0, q1, c_ in ((-0.4, 0.3, PLUM), (0.3, 0.85, dim(PLUM, 1.08))): k.face('lit render', [a + (y0 + q0,), c + (y1 + q0,), c + (y1 + q1,), a + (y0 + q1,)], c_, (g, -0.3 if d1 < d0 else 0, 0)); k.face('lit render', [a + (y0 + q0,), c + (y1 + q0,), c + (y1 + q1,), a + (y0 + q1,)], PIERS, (-g, 0, 0))
        for q in (0.95, 1.05, 1.15): k.bar('lit metal', a + (y0 + q,), c + (y1 + q,), 0.03, 0.02, STEELY)
        k.bar('lit metal', a + (y0 + 1.26,), c + (y1 + 1.26,), 0.06, 0.05, INK)
        m = max(1, round(abs(v1 - v0) / 1.4))
        for i in range(m): p = lerp(a + (y0,), c + (y1,), i / m); k.bar('lit metal', (p[0], p[1], p[2] + 0.8), (p[0], p[1], p[2] + 1.28), 0.04, 0.04, STEELY, 'az')
        for i in range(m):                                              # (small lamps in its underside)
            p = lerp(a + (y0,), c + (y1,), (i + 0.5) / m); w = U + g * (abs(p[0] - U) * 0.55)
            if i % 2 == 0: k.face('lamp', [(w + 0.08 * math.cos(q), p[1] + 0.08 * math.sin(q), p[2] - 0.415) for q in (math.pi * j / 3 for j in range(6))], 0xffe6bd, (0, 0, -1), True); H.lamps.append((w, p[1], p[2] - 0.5, 1.6))
    k.face('lit render', [(U, SF, sy(SF) - 0.4), (U + g * 0.9, SF, sy(SF) - 0.4), (U + g * 0.9, SF, sy(SF) + 0.85), (U, SF, sy(SF) + 0.85)], PLUM, (0, -1, 0))
    for i in range(13):
        v = BV - 0.6 - 0.72 * i
        for o, h in ((1.75, 0.0), (0.75, 0.3)): seat(U + g * o, v, sy(v) + h, (g * 0.42, -0.9075), True)
    # a black stack of loudspeakers hung before the stage
    x = U + g * 5.0
    for i in range(5): k.box('lit metal', x - 0.35, x + 0.35, LIP - 0.2 - 0.05 * i, LIP + 0.35 - 0.05 * i, FL + 4.0 + 0.42 * i, FL + 4.39 + 0.42 * i, INK)
    k.bar('lit metal', (x, LIP, FL + 6.1), (x, LIP, HI), 0.03, 0.03, INK, 'az')
# the wall behind the stage: the dark front of the platform, on it the organ, gold pipes between red ones; a door on either side
plate(k, end_, rect(0, end_.L, FL + STAGE, HI), 'lit render', PLUM, 2.0); Y = FL + STAGE; MID = end_.at(20, 0)
end_.block(k, 'lit render', MID - 5.4, MID + 5.4, 0, 0.55, Y, Y + 2.7, 0x4b4147, 'ib'); end_.block(k, 'lit render', MID - 5.4, MID + 5.4, 0.55, 0.58, Y + 2.62, Y + 2.7, 0x7a6e70, 'i')
for i in range(6): s = MID - 3.1 + 1.24 * i; end_.sheet(k, 'lit render', s - 0.19, s + 0.19, Y + 0.8, Y + 1.02, 0x1f1c20, 0.556)
O0, O1 = Y + 2.95, Y + 8.1; end_.block(k, 'lit wood', MID - 5.1, MID + 5.1, 0, 0.12, Y + 2.7, O1 + 0.15, 0x8e2f1c, 'ib'); end_.block(k, 'lit wood', MID - 2.95, MID + 2.95, 0.12, 0.42, Y + 2.7, O0, 0xa03a20, 'ib')


def pipe(s, y0, y1, r, col, o):
    """An organ pipe: a tapered foot, the mouth's dark line, a half-round body."""
    A = [math.pi * j / 4 for j in range(5)]; f_ = 0.55
    for a, c in zip(A, A[1:]):
        m = (a + c) / 2; N = (end_.d[0] * -math.cos(m) + end_.n[0] * math.sin(m), end_.d[1] * -math.cos(m) + end_.n[1] * math.sin(m), 0); Q = lambda t, R, y: end_.P(s - R * math.cos(t), o + R * math.sin(t), y)
        k.face('lit metal', [Q(a, r, y0 + f_), Q(c, r, y0 + f_), Q(c, r, y1), Q(a, r, y1)], col, N); k.face('lit metal', [Q(a, r * 0.3, y0), Q(c, r * 0.3, y0), Q(c, r, y0 + f_), Q(a, r, y0 + f_)], dim(col, 0.9), (N[0], N[1], -0.2))
    end_.sheet(k, 'lit render', s - r * 0.55, s + r * 0.55, y0 + f_ + 0.03, y0 + f_ + 0.12, 0x3a2418, o + r + 0.004)


for i in range(21): pipe(MID - 2.75 + 0.275 * i, O0, O1 - 0.02 * abs(i - 10), 0.1, dim(0xf0c878, 0.94 + 0.12 * (i % 2)), 0.26)
for y in (O0 + 1.9, O0 + 3.6): end_.block(k, 'lit wood', MID - 2.95, MID + 2.95, 0.12, 0.2, y, y + 0.1, 0xa03a20, 'i')
for g in (-1, 1):
    for i in range(9): pipe(MID + g * (3.2 + 0.215 * i), Y + 2.75 + 0.75 * (1 - abs(i - 4) / 4 if i < 4 else 1 - (i - 4) / 5), O1 + 0.05 - 0.07 * i, 0.09, dim(0xc05a34, 0.92 + 0.14 * (i % 2)), 0.3)
    for i in range(5): end_.block(k, 'lit wood', MID + g * (3.1 + 0.4 * i) - 0.2, MID + g * (3.1 + 0.4 * i) + 0.2, 0.12, 0.5, O1 - 0.5 + 0.14 * i, O1 + 0.18, 0x7c2716, 'i')
    s = MID + g * 6.9; end_.block(k, 'lit wood', s - 0.55, s + 0.55, 0, 0.06, Y, Y + 2.15, 0xa8623f, 'ib'); [end_.sheet(k, 'lit render', s + q - 0.09, s + q + 0.09, Y + 1.5, Y + 1.75, 0x2a2325, 0.065) for q in (-0.25, 0.25)]; end_.block(k, 'lamp', s - 0.17, s + 0.17, 0, 0.05, Y + 2.3, Y + 2.45, 0x9fe0b4, 'i', True)
    for x in (5.75, 8.2): end_.block(k, 'lit render', MID + g * x - 0.2, MID + g * x + 0.2, 0, 0.3, Y, HI, PIERS, 'itb')
    H.lamps += [(*end_.p(MID + g * q, 1.5), Y + 3.1, 5.0) for q in (1.4, 4.0)]                                                       # (lamps on the platform that light the pipes from below)
a = Line((26.0, HB + 1.5), (28.6, HB + 1.5), (0, 1))                     # (the organist's little balcony)
a.block(k, 'lit render', 0, a.L, -1.5, 0, Y + 2.9, Y + 3.7, PLUM, 'i'); [a.block(k, 'lit metal', 0, a.L, -0.03, 0, Y + 3.8 + 0.14 * i, Y + 3.83 + 0.14 * i, STEELY) for i in range(3)]; a.block(k, 'lit wood', 0.7, 1.9, -1.1, -0.5, Y + 3.7, Y + 4.75, 0x6d3a24, 'b')
# the ceiling: dark, small round lamps in it, black lattice beams with stage lamps hung under it, a swagged blue curtain before the stage
tiles(k, 'lit render', box(A0, HB, A1, V0), HI, 2.5, 0x3a3338, -1)
for i in range(6):
    for j in range(8):
        u, v = A0 + 1.9 + 3.24 * i, V0 - 1.6 - 2.5 * j; k.face('lamp', [(u + 0.13 * math.cos(q), v + 0.13 * math.sin(q), HI - 0.012) for q in (math.pi * n / 4 for n in range(8))], 0xfff0da, (0, 0, -1), True)
        if (i + j) % 2 == 0: H.lamps.append((u, v, HI - 0.4, 5.5))


def truss(u0, u1, v, y, h=0.42):
    for q, z in ((-0.2, 0), (0.2, 0), (-0.2, h), (0.2, h)): k.bar('lit metal', (u0, v + q, y + z), (u1, v + q, y + z), 0.05, 0.05, INK)
    n = round((u1 - u0) / 0.8)
    for i in range(n):
        a, c = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        for q in (-0.2, 0.2): k.bar('lit metal', (a, v + q, y + (h if i % 2 else 0)), (c, v + q, y + (0 if i % 2 else h)), 0.03, 0.03, INK, 'az')
    for u in (u0 + 1.5, u1 - 1.5): k.bar('lit metal', (u, v, y + h), (u, v, HI), 0.02, 0.02, INK, 'az')


HUES = (0xffd9a0, 0xffe9cf, 0x9a7bff, 0xffd9a0, 0x6f7dff)
for j, (v, y, n, a, c) in enumerate(((-22.6, HI - 1.5, 7, 13.0, 27.0), (-31.6, HI - 2.1, 9, 11.6, 28.4), (-35.2, HI - 2.4, 9, 11.6, 28.4), (-38.2, HI - 2.4, 7, 13.0, 27.0))):
    truss(a, c, v, y)
    for i in range(n):
        u = a + 0.6 + (c - a - 1.2) * i / (n - 1); h = HUES[(i * 3 + j) % 5]; k.lathe('lit metal', u, v, [(0.17, y - 0.62), (0.17, y - 0.3), (0.08, y - 0.12), (0.03, y)], INK, 8, cap=False)
        k.face('lamp', [(u + 0.15 * math.cos(q), v + 0.15 * math.sin(q), y - 0.6) for q in (math.pi * n_ / 4 for n_ in range(8))], h, (0, 0, -1), True)
        if i % 2 == j % 2: H.lamps.append((u, v, y - 0.75, 4.5 if j else 3.0))
for i in range(12):                                                     # (the curtain's swags)
    u0, u1 = 11.0 + 1.5 * i, 11.0 + 1.5 * (i + 1); Q = lambda t, y: (u0 + 1.5 * t, -33.6 + 0.12 * math.sin(6.28 * t), y)
    for a, c in zip((0, 0.25, 0.5, 0.75), (0.25, 0.5, 0.75, 1)):
        z = lambda t: HI - 1.75 - 0.34 * math.sin(math.pi * t)
        for g in (-1, 1): k.face('lit cloth', [Q(a, z(a)), Q(c, z(c)), Q(c, HI), Q(a, HI)], dim(0x332c80, 0.86 + 0.28 * abs(a - 0.4)), (0, g, 0))
# the balcony over the doors
tiles(k, 'lit render', box(A0, BV, A1, V0), BY - 0.4, 2.2, 0xb8aca4, -1); spots(k, box(A0, BV, A1, V0), 2.2, 2.0, 0.1, BY - 0.41); tiles(k, 'lit boards', box(A0, BV, A1, V0), BY, 2.2, 0x4a4046, 1)
l = Line((A0, BV), (A1, BV), (0, -1)); plate(k, l, rect(0, l.L, BY - 0.4, BY + 0.85), 'lit render', PLUM, 1.8, 0.0, False, 1.4); l.block(k, 'lit metal', 0, l.L, -0.05, 0.03, BY + 1.18, BY + 1.26, INK); [l.block(k, 'lit metal', 0, l.L, -0.02, 0, BY + q, BY + q + 0.03, STEELY) for q in (0.95, 1.06)]
for i in range(3): [seat(A0 + 0.75 + 0.6 * j, V0 - 3.4 + 1.0 * i, BY + 0.2 + 0.3 * i, (0, -1), True) for j in range(32) if j not in (10, 21)]
# the stalls: three blocks with two ways between
for i in range(13): [seat(S0 + 0.42 + 0.573 * j, -16.4 - 0.96 * i, FL, (0, -1)) for j in range(17) if j not in (5, 11)]
post((S0 + S1) / 2, -22.4, 5.0, 6.2, FL + 1.0)

# ---------------------------------------------------------------- the stage
l = Line((S0, LIP), (S1, LIP), (0, 1)); inner(k, l, 0, l.L, FL, Y, 'lit render', 0x8f8a86, 1.6, ()); both(l.a, l.b, l.n, Y + 0.05)
for i in range(7): l.block(k, 'lit render', 0.1, l.L - 0.1, 0, 0.05, FL + 0.08 + 0.1 * i, FL + 0.145 + 0.1 * i, 0xd8d2ca, 'i')
l.block(k, 'lit wood', 0, l.L, 0, 0.08, Y - 0.07, Y + 0.012, STAGEWOOD, 'i')
for i in range(5): l.block(k, 'lit metal', 0.9 + 1.95 * i, 1.3 + 1.95 * i, -0.4, -0.12, Y, Y + 0.2, INK, 'b')
for u, g in ((S0, -1), (S1, 1)):                                        # (the ramps' inner sides: a kerb along them, seen from the seats as the stage's own wood)
    for i in range(5): v0, v1 = RAMP + RISE - i, RAMP + RISE - i - 1; k.face('lit wood', [(u, v0, FL), (u, v1, FL), (u, v1, up(v1) + 0.16), (u, v0, up(v0) + 0.16)], PALEWOOD, (-g, 0, 0)); k.face('lit wood', [(u, v0, up(v0)), (u, v1, up(v1)), (u, v1, up(v1) + 0.16), (u, v0, up(v0) + 0.16)], PALEWOOD, (g, 0, 0))
    both((u, RAMP + RISE), (u, LIP), (1, 0), Y + 0.5)


def prism(P, y0, y1, col, part='lit wood', top=None):
    for l in sides(P): inner(k, l, 0, l.L, y0, y1, part, col, 9, ())
    tiles(k, part, Polygon(P), y1, 9, top or col, 1); tiles(k, part, Polygon(P), y0, 9, col, -1)


def piano(u, v):
    """A concert grand, its lid up, its stool before it."""
    curve = [(-0.78, 0.0), (0.78, 0.0), (0.78, 1.05), (0.7, 1.45), (0.42, 1.75), (0.2, 2.1), (0.05, 2.5), (-0.25, 2.72), (-0.58, 2.66), (-0.78, 2.4)]; T = lambda a, c: (u + c, v + a)       # (its keys to smaller u, the lid open to the seats)
    P = [T(a, c) for a, c in curve]; prism(P, Y + 0.66, Y + 1.0, 0x26242a, top=0xb98a4e); lid = [(u + c, v + a, Y + 1.03 + (0.78 - a) * 0.72) for a, c in curve]
    for i in range(1, len(lid) - 1): [k.face('lit wood', [lid[0], lid[i], lid[i + 1]], 0x2c2a31, (0, g * 0.72, g)) for g in (-1, 1)]
    k.box('lit wood', u - 0.3, u + 0.02, v - 0.78, v + 0.78, Y + 0.6, Y + 0.72, 0x26242a); k.box('lit render', u - 0.27, u - 0.1, v - 0.68, v + 0.68, Y + 0.72, Y + 0.745, 0xfaf6ec, 'b')
    for i in range(36):
        if i % 7 not in (2, 6): q = v - 0.66 + 0.0373 * i; k.box('lit render', u - 0.19, u - 0.1, q, q + 0.018, Y + 0.745, Y + 0.76, INK, 'b')
    for a, c in ((-0.6, 0.35), (0.6, 0.35), (-0.35, 2.3)): k.box('lit wood', *(u + c - 0.06, u + c + 0.06), v + a - 0.06, v + a + 0.06, Y, Y + 0.66, 0x26242a, 'tb')
    k.bar('lit metal', (u + 1.0, v + 0.7, Y + 1.0), (u + 1.0, v + 0.05, Y + 1.52), 0.03, 0.03, GILT); k.box('lit cloth', u - 0.95, u - 0.6, v - 0.38, v + 0.38, Y + 0.42, Y + 0.52, INK); [k.box('lit metal', u - 0.8, u - 0.75, v + z, v + z + 0.05, Y, Y + 0.42, STEEL, 'tb') for z in (-0.3, 0.25)]
    post(u + 0.95, v, 1.9, 0.85, Y + 1.3)


piano(18.9, -34.15)
post(20.0, HB + 0.28, 5.4, 0.3, Y + 2.7)

# ---------------------------------------------------------------- what a car meets between foyer and hall
x = 0.3
for a, d in [(u - GW / 2, u + GW / 2) for u in GATES] + [(U1, U1)]:
    if a > H0 and x < H0 or a < H1 or a == U1:
        both((x, VB), (a, VB), (0, 1), 28.0)
    if d > a: wall((a, VB), (d, VB), (0, 1), 28.0, HEAD + 0.12); wall((a, V0), (d, V0), (0, -1), 28.0, HEAD + 0.12); wall((a, VB), (a, V0), (1, 0), 28.0); wall((d, VB), (d, V0), (-1, 0), 28.0)
    x = d
inner_ = [(A0, V0), (GATES[0] - GW / 2, V0), (GATES[0] + GW / 2, V0), (GATES[1] - GW / 2, V0), (GATES[1] + GW / 2, V0), (A1, V0)]
for a, d in zip(inner_[::2], inner_[1::2]): wall(a, d, (0, -1), 28.0)
finish(ground=19.6)
