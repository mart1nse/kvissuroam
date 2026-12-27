"""The Baltic station's house on Toompuiestee, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls.

What is measured: the block, the covered way from it to the commuter trains' hall (paviljon.py), both canopies, the glass bridge to the hotel, their roofs
(the Land Board's laser scanned model and air photo), the ground round them. What street photographs show: limestone, the big window with dark bars to the
street in its frame of stone, the row of tall windows over the platform, the flat pale roofs on round dark posts, old photographs on the platform's wall.
Its tall hall is made after a photograph of October 2006 on the owner's page of the station's history (goproperty.ee): white walls and beams, a floor of grey
tiles, the street's glass in a steel frame with a stair of frosted glass along it, the ticket windows as a warm strip across from it, the board in orange
lights on a balcony at the end. The wall of limestone arches is the station of 1870, which that page says still stands inside. No floor plan was found:
how the low part and the way of shops lie to the hall, and which shop is where, is made up; so are the doors' places but the street's.

  <python with bpy> tools/tln/blender/baltijaam.py    # public/data/tln/bake/halls/baltijaam(in).bin, src/world/tln/halls/baltijaam.json

Frame: u metres along the platforms (to the northeast), v metres towards the street; heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402

O, YAW, F, C, HEAD = (-6172.8, 2646.4), 0.5785, 15.85, 20.4, 19.1
C2, TOP = 25.8, 28.2                                                       # (the tall hall's ceiling, the roof)
U0, U1, UE, VN, VS = -32.8, 31.7, 60.6, -15.0, 15.0                        # (the block; the covered way's end)
P0, P1, PT = -11.6, -4.3, 20.5                                             # (the covered way, its roof)
G = 14.0                                                                   # (as deep as any foot goes)
OUT = [(U0, VN), (U1, VN), (U1, P0), (UE, P0), (UE, P1), (U1, P1), (U1, VS), (U0, VS)]
begin('baltijaam', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C, HEAD, TOP, city='tln'); H.level = True
LIME, LIME2, DARK_, PALE_, ROOF_, POST = 0xd9c7a0, 0xc6b48e, 0x2c3034, 0xdfe0de, 0x565a60, 0x33373c
s, far = kit('shell'), kit('far')
street, rails, west, end = front(0, VS), front(0, VN), front(U0, 0), front(UE, -8)
H0 = 3.3                                                                   # (the hall's west wall)
door('street', (16.0, VS), 6.0, far=3.4, line=street); door('platform', (13.0, VN), 6.0, far=0.6, line=rails, g=F + 0.04); door('west', (U0, 0.5), 6.0, far=0.6, line=west, g=F + 0.04); door('commuter', (UE, -8.0), 5.6, far=3.0, line=end)
A = lambda l, u, v=0.0: l.at(u, v)                                         # (metres along a front of a place on it)
def span(l, a, b): return sorted((A(l, *a), A(l, *b)))

# ================================================================ the outside
def stone(l, x0, x1, y0, y1, opens=(), deep=0.35, k=s, warm=0.3, bay=1.4, o=0.0): pierced(l, x0, x1, y0, y1, list(opens), 'stone', LIME, deep=deep, frame=DARK_, glass=0x59646c, warm=warm, bay=bay, k=k, o=o, step=3.2)
def foot(l, x0, x1): l.block(s, 'stone', x0, x1, -0.05, 0.09, G, F - 0.02, LIME2, 'izb')
# the street's front: a big window in a frame of stone, shops' windows under it to the west, the hall's own glass at the way in
x0, x1 = span(street, (U0, VS), (U1, VS)); wa, wb = x0 + 3.4, x1 - 3.6; m = A(street, H0, VS)
stone(street, x0, wa, F, TOP); stone(street, wb, x1, F, TOP); stone(street, wa, wb, 26.4, TOP); foot(street, x0, x1)
glassfront(street, wa, m, C + 0.1, bay=2.4, foot=1.5, bar=DARK_, band=0x3a3f45); tallfront(street, m, wb, 26.4, sill=0.35, bay=2.4, row=2.15, bar=DARK_, wall=LIME2, band=0.12, out=0.03, foot=1.5)
curtain(street, wa, m, C + 0.1, 26.4, 'windark', 2.4, 1.98, 0x7f8c98)
for a in np.arange(wa, m + 0.1, 4.8): street.block(s, 'paint', a - 0.09, a + 0.09, 0, 0.16, C + 0.1, 26.4, DARK_, 'tb')
board(s, street, A(street, -20.0), 21.3, 'SELVER ABC', 1.1, 0xc22a30, 0xffffff, o=0.16, pad=0.6)
for i, (c, d) in enumerate(((0xe5b95c, 0xb8432f), (0x9cc06a, 0x3f7a45), (0xf0d9b0, 0xc9813f), (0xd9576a, 0x7a2f4a))):      # (food on the panes, large and soft)
    a = wa + 0.9 + 4.8 * i; street.sheet(s, 'paint', a, a + 3.0, F + 2.35, F + 3.1, lambda u, v, y, c=c, d=d: mixed(d, c, (y - F - 2.35) / 0.75), 0.07)
# the platform's front: doors, windows and old photographs under the canopy, a row of tall windows over it
x0, x1 = span(rails, (U0, VN), (U1, VN)); X = lambda u: A(rails, u, VN); foot(rails, x0, x1)
low = sorted(span(rails, (a, VN), (b, VN)) for a, b in ((4.4, 28.6), (-31.4, -25.0), (-22.0, -14.6), (-11.8, -5.4)))
tall = [(a, a + 1.3, 21.9, 25.3) for a in np.arange(x0 + 1.6, x1 - 1.4, 2.33)]
at = x0
for a, b in low: stone(rails, at, a, F, C + 0.4); glassfront(rails, a, b, C + 0.4, bay=1.9, foot=0.6, bar=DARK_, band=LIME2); at = b
stone(rails, at, x1, F, C + 0.4); stone(rails, x0, x1, C + 0.4, TOP, tall, warm=0.45, bay=0.65)
def oldphoto(l, x, w, y, h, kind):
    """A large old photograph on the wall: grey and soft, an engine under steam, a train, the old house."""
    o = 0.07; l.block(s, 'paint', x - 0.08, x + w + 0.08, 0, 0.05, y - 0.08, y + h + 0.08, 0x3a3a3c, 'i'); sh = lambda a, b, p, q, c, d=0.0: l.sheet(s, 'paint', x + w * a, x + w * b, y + h * p, y + h * q, c, o + d)
    l.sheet(s, 'paint', x, x + w, y, y + h, lambda u, v, z: mixed(0x8f8f8d, 0xd9d8d3, min(1, (z - y) / h * 1.3)), o); sh(0, 1, 0, 0.2, 0x6d6c6a, 0.004)
    if kind == 0:
        sh(0.12, 0.62, 0.36, 0.6, 0x2f2f31, 0.008); sh(0.62, 0.86, 0.3, 0.78, 0x3a3a3c, 0.008); sh(0.66, 0.8, 0.52, 0.7, 0xb9b8b3, 0.012); sh(0.2, 0.26, 0.6, 0.82, 0x2a2a2c, 0.008); sh(0.4, 0.47, 0.6, 0.7, 0x2a2a2c, 0.008); sh(0.08, 0.9, 0.27, 0.33, 0x252527, 0.012)
        for a in (0.2, 0.33, 0.46, 0.6, 0.76): s.face('paint', [l.P(x + w * a + h * 0.1 * math.cos(t), o + 0.016, y + h * 0.24 + h * 0.1 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 0x1f1f21, l.N)
        for i, (a, b, r) in enumerate(((0.24, 0.9, 0.07), (0.32, 0.93, 0.09), (0.43, 0.94, 0.1))): s.face('paint', [l.P(x + w * a + h * r * 1.5 * math.cos(t), o + 0.006 + i * 0.002, min(y + h - 0.02, y + h * b + h * r * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 0xe6e5e0, l.N)
    elif kind == 1:
        for i in range(3): sh(0.04 + 0.32 * i, 0.34 + 0.32 * i, 0.26, 0.66, 0x4b4b4c, 0.008); [sh(0.07 + 0.32 * i + 0.065 * j, 0.115 + 0.32 * i + 0.065 * j, 0.45, 0.58, 0xc9c8c2, 0.012) for j in range(4)]
        sh(0.02, 0.98, 0.66, 0.71, 0x333335, 0.012)
    else:
        sh(0.1, 0.9, 0.2, 0.62, 0xa9a8a3, 0.008); sh(0.38, 0.62, 0.2, 0.8, 0xb9b8b3, 0.01); sh(0.08, 0.92, 0.62, 0.68, 0x5b5b5c, 0.012); sh(0.36, 0.64, 0.8, 0.86, 0x5b5b5c, 0.012)
        for a in (0.15, 0.24, 0.33, 0.43, 0.53, 0.64, 0.73, 0.82): sh(a, a + 0.045, 0.3, 0.52, 0x4b4b4c, 0.014)
for i, (a, b) in enumerate(((-25.0, -22.0), (-14.6, -11.8), (-5.4, 4.4))): p, q = span(rails, (a, VN), (b, VN)); w = min(3.6, q - p - 0.5); [oldphoto(rails, (p + q) / 2 - w / 2 + g, w, F + 0.9, w * 0.62, (i + j) % 3) for j, g in enumerate((-2.2, 2.2) if q - p > 8 else (0.0,))]
letters(s, rails, X(-22.0), 26.2, 'TALLINN', 1.05, 0x3b3f45, 0.02, 'paint', 0.12, BOLD)
# the west end: its door, windows over the canopy; the east end over the covered way
x0, x1 = span(west, (U0, VN), (U0, VS)); W_ = lambda v: A(west, U0, v); a, b = span(west, (U0, -4.2), (U0, 5.2)); foot(west, x0, x1)
stone(west, x0, a, F, C + 0.4, [(p, p + 1.3, F + 1.0, F + 3.1) for p in np.arange(x0 + 1.4, a - 1.6, 2.6)]); glassfront(west, a, b, C + 0.4, bay=1.7, foot=0.6, bar=DARK_, band=LIME2); stone(west, b, x1, F, C + 0.4, [(p, p + 1.3, F + 1.0, F + 3.1) for p in np.arange(b + 1.6, x1 - 2.4, 2.6)])
bv = span(west, (U0, 10.4), (U0, 12.9)); stone(west, x0, x1, C + 0.4, TOP, [(p, p + 1.3, 21.9, 25.3) for p in np.arange(x0 + 1.5, x1 - 1.4, 2.6) if p + 1.4 < bv[0] or p > bv[1] + 0.1])
l = Line((U1, VS), (U1, VN), (1, 0)); a, b = sorted((l.at(U1, P0), l.at(U1, P1))); l.block(s, 'stone', 0, l.L, -0.05, 0.09, G, F - 0.02, LIME2, 'izb')
stone(l, 0, a, F, TOP, [(p, p + 1.4, y, y + h) for p in (3.0, 7.2, 11.4, 15.6) for y, h in ((F + 1.0, 2.4), (21.9, 3.4))]); stone(l, a, b, PT - 0.1, TOP); stone(l, b, l.L, F, TOP)
# the covered way: glass on both sides, a pale edge, open at its end
for g in (-1, 1):
    q = front(46, P0 if g < 0 else P1); x0, x1 = 0.0, q.L; glassfront(q, x0, x1, PT - 0.75, bay=2.35, foot=2.0, bar=DARK_, band=DARK_); q.block(s, 'metal', x0, x1, -0.1, 0.35, PT - 0.75, PT + 0.1, PALE_, 'i')
glassfront(end, 0, end.L, PT - 0.75, bay=1.7, foot=1.8, bar=DARK_, band=DARK_); end.block(s, 'metal', -0.35, end.L + 0.35, -0.1, 0.35, PT - 0.75, PT + 0.1, PALE_, 'i'); board(s, end, end.L / 2, 19.25, 'BALTI JAAM', 0.42, 0x23407a, 0xffffff, o=0.36, pad=0.3)
roof([(U1 + 0.05, P0 - 0.3), (UE + 0.3, P0 - 0.3), (UE + 0.3, P1 + 0.3), (U1 + 0.05, P1 + 0.3)], PT, PT + 0.12, ROOF_, PALE_)
# the block's roofs: a raised part along the platform, a sunk strip along the middle, the parapet, what stands up there
S0, S1, R0, R1 = -24.0, 24.0, -0.7, 3.2
for q, y in ((R(U0, VN, S0, VS), TOP - 0.35), (R(S1, VN, U1, VS), TOP - 0.35), (R(S0, R1, S1, VS), TOP - 0.35), (R(S0, R0, S1, R1), 26.4), (R(S0, VN, S1, R0), TOP + 0.6)):
    tiles(s, 'concrete', q, y, 8, dim(ROOF_, 0.94 + 0.05 * (int(y * 10) % 3)), 1); H.roofs.append(dict(p=list(q.exterior.coords[:-1]), y=y))
for a, b, y0, y1, o in (((S0, R0), (S1, R0), 26.4, TOP + 0.8, (0, 1)), ((S0, R1), (S1, R1), 26.4, TOP - 0.2, (0, -1)), ((S0, R0), (S0, R1), 26.4, TOP - 0.2, (1, 0)), ((S1, R0), (S1, R1), 26.4, TOP - 0.2, (-1, 0)), ((S0, VN), (S0, R0), TOP - 0.35, TOP + 0.8, (-1, 0)), ((S1, VN), (S1, R0), TOP - 0.35, TOP + 0.8, (1, 0)), ((S0, VN), (S1, VN), TOP, TOP + 0.8, (0, -1))): q = Line(a, b, o); q.block(s, 'metal', 0, q.L, -0.25, 0, y0, y1, PALE_, 'b')
for l, back in ((street, 0), (rails, 0), (west, 0), (Line((U1, VS), (U1, VN), (1, 0)), 0)): x0, x1 = (0.0, l.L) if l is not street and l is not rails else span(l, (U0, l.a[1]), (U1, l.a[1])); l.block(s, 'metal', x0, x1, -0.3, 0.06, TOP - 0.02, TOP + 0.1, PALE_, 'b'); l.block(s, 'stone', x0, x1, -0.3, -0.28, TOP - 0.35, TOP, LIME2, 'otzb')
for u, v, y in [(u, -13.2, TOP + 0.6) for u in (-14.4, -3.2, 7.6, 18.4)] + [(u, -7.8, TOP + 0.6) for u in (-14.0, -10.6, -1.8, 3.4, 6.0, 17.0, 19.8)] + [(u, 3.8 + 1.0, TOP - 0.35) for u in (-19, -15, -2.4, 7.6, 17.4)] + [(-28.4, v, TOP - 0.35) for v in (-12, -8.5, -5, -1.5, 2, 5.5)]: s.box('metal', u - 0.55, u + 0.55, v - 0.5, v + 0.5, y, y + 1.0, 0xc3c7ca, 'b')
skylight([(25.2, -11.0), (25.2, -3.0), (28.8, -3.0), (28.8, -11.0)], TOP - 0.35, 0.9, 0.3)

# ---------------------------------------------------------------- the flat roofs over the platform, before the door and along the bus stops
def flatroof(P, y0, y1, posts, lines=(), hole=None):
    g = Polygon(P); H.roofs.append(dict(p=list(P), y=y1)); H.under.append((g, y0 - 0.1)); tiles(s, 'concrete', g, y1, 9, ROOF_, 1); tiles(s, 'metal', g.difference(hole) if hole else g, y0, 9, 0xb4b7b9, -1)
    for q in sides(list(P)): q.block(s, 'metal', 0, q.L, -0.12, 0.05, y0 - 0.02, y1 + 0.12, PALE_, 'bz'); q.block(s, 'metal', 0, q.L, -0.12, 0.05, y0 - 0.02, y0, dim(PALE_, 0.8), 'tbio')
    for u, v in posts: s.lathe('metal', u, v, [(0.17, land(u, v) - 0.4), (0.17, y0)], POST, 10, cap=False); post(u, v, 0.18, 0.18, y0)
    for a, b in lines: q = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); n = max(1, round(q.L / 3.2)); [s.box('lamp', *sorted((q.p(q.L * (i + 0.28) / n)[0] - 0.05, q.p(q.L * (i + 0.72) / n)[0] + 0.05)), *sorted((q.p(q.L * (i + 0.28) / n)[1] - 0.05, q.p(q.L * (i + 0.72) / n)[1] + 0.05)), y0 - 0.03, y0, 0xfff0d6, 't', True) for i in range(n)]
E0, W0 = -21.6, -41.0                                                      # (the platform's edge, the canopy's west end)
flatroof([(W0, -22.2), (33.2, -22.2), (33.2, VN - 0.02), (U0 - 0.02, VN - 0.02), (U0 - 0.02, 8.0), (W0, 8.0)], 19.7, 20.5, [(u, -20.7) for u in np.arange(-39.6, 32.5, 9.05)] + [(-39.6, -12.4), (-39.6, -4.6), (-39.6, 6.6)], [((-31, -18.2), (32, -18.2)), ((-36.8, -21), (-36.8, 7))])
FC = [(9.4, VS + 0.02), (23.4, VS + 0.02), (23.4, 22.4), (58.4, 27.2), (58.4, 31.6), (9.4, 31.6)]; hole = R(13.0, 23.0, 19.6, 27.0)
flatroof(FC, 19.0, 19.7, [(10.4, 18.6), (22.4, 18.6), (10.4, 30.6), (22.6, 30.6), (22.8, 24.0)] + [(u, 30.6) for u in (31.4, 40.2, 49.0, 57.4)], [((11.4, 16.4), (11.4, 30)), ((21.0, 16.4), (21.0, 30)), ((25, 28.4), (57, 29.4))], hole)
# (the wide roof from the covered way over the ends of the platforms: the survey has it as a house on posts, one of them in the middle of that way's end)
EC = [(55.3, -62.5), (70.1, -62.5), (70.1, -50.3), (67.25, -50.3), (67.25, P1 + 0.2), (UE + 0.35, P1 + 0.2), (UE + 0.35, P0 - 0.35), (55.3, P0 - 0.35)]      # (to the wall of the hall under the dome, paviljon.py)
flatroof(EC, 19.75, 20.75, [(57.0, v) for v in (-61.0, -51.5, -42.0, -32.5, -23.0, -13.6)] + [(68.4, -61.0), (68.4, -51.5)], [((59.4, -60), (59.4, -14)), ((64.6, -60), (64.6, -14))])
tiles(s, 'lamp', hole, 19.05, 1.1, lambda i, j: mixed(0xc6cdea, 0xf0cfd6, 0.5 + 0.5 * math.sin(j * 0.9 + i * 0.7)), -1, lit=True); [s.box('metal', 13.0 + 1.1 * i - 0.05, 13.0 + 1.1 * i + 0.05, 23, 27, 18.93, 19.05, PALE_, 't') for i in range(7)]; [s.box('metal', 13, 19.6, 23 + v - 0.05, 23 + v + 0.05, 18.93, 19.05, PALE_, 't') for v in (0, 1.33, 2.66, 4)]
tiles(s, 'glass', hole, 19.95, 1.1, lambda i, j: dim(0x6f8fa6, 0.85 + 0.1 * ((i + j) % 3)), 1)
l = Line((9.4, 31.6), (58.4, 31.6), (0, 1)); letters(s, l, 6.8, 19.86, 'BALTI JAAM', 0.95, 0x2b4a86, 0.0, 'paint', 0.14, BOLD); l = Line((9.4, VS + 0.02), (9.4, 31.6), (-1, 0)); letters(s, l, 8.4, 19.86, 'BALTI JAAM', 0.95, 0x2b4a86, 0.0, 'paint', 0.14, BOLD)
# the platform itself: slabs, a pale line, its edge with a low railing, a slope down at each end
PL = R(W0 - 1.0, E0, 34.0, VN); WL = R(W0 - 1.0, VN, U0, 8.0); slab_ = lambda i, j: dim(0xb3b1ac, 0.93 + 0.04 * ((i * 7 + j * 5) % 4))
wx, ex = land(W0 - 5.0, -18.0), land(38.0, -18.0); wy = lambda u, v: F + (wx - F) * (W0 - 1.0 - u) / 4.0; ey = lambda u, v: F + (ex - F) * (u - 34.0) / 4.0
sx = land(-37.0, 11.5); sy = lambda u, v: F + (sx - F) * (v - 8.0) / 3.5
hall(PL.union(WL), None, ceil=None); hall(R(W0 - 5.0, E0, W0 - 1.0, 8.0), None, ceil=None, plane=wy); hall(R(34.0, E0, 38.0, VN), None, ceil=None, plane=ey); hall(R(W0 - 1.0, 8.0, U0, 11.5), None, ceil=None, plane=sy)
tiles(s, 'slabs', PL.union(WL), F, 7, slab_, 1); tiles(s, 'slabs', R(W0 - 5.0, E0, W0 - 1.0, 8.0), wy, 7, slab_, 1); tiles(s, 'slabs', R(34.0, E0, 38.0, VN), ey, 7, slab_, 1); tiles(s, 'slabs', R(W0 - 1.0, 8.0, U0, 11.5), sy, 7, slab_, 1)
s.box('paint', W0 - 1.0, 34.0, E0 + 1.0, E0 + 1.12, F, F + 0.012, 0xe8e2cf, 'bnsew'); q = Line((W0 - 5.0, E0), (38.0, E0), (0, -1)); q.block(s, 'concrete', 0, q.L, -0.3, 0, G - 0.4, F + 0.12, 0xa3a19c, 'b'); both(q.p(0), q.p(q.L), q.n, F + 1.1)
for a, b, o in (((38.0, E0), (38.0, VN), (1, 0)), ((U1 + 0.0, VN), (38.0, VN), (0, 1)), ((W0 - 5, 8.0), (W0 - 1, 8.0), (0, 1))): Line(a, b, o).block(s, 'concrete', 0, math.dist(a, b), -0.2, 0, G, F - 0.15, 0x8f8d89, 'zb')
n = 42
for i in range(n + 1): x = 0.2 + (q.L - 0.4) * i / n; q.block(s, 'metal', x - 0.03, x + 0.03, -0.18, -0.12, F + 0.1, F + 1.0, POST, 'tb')
for y in (0.32, 0.66, 1.0): q.block(s, 'metal', 0, q.L, -0.18, -0.12, F + y - 0.03, F + y + 0.03, POST, '')
for u in (-28.0, -17.5, 21.5, 29.0):                                       # (benches along the wall, out of the doors' way)
    s.box('wood', u - 1.1, u + 1.1, -16.3, -15.85, F + 0.4, F + 0.47, 0x9a6f48, ''); [s.box('metal', u + g - 0.04, u + g + 0.04, -16.25, -15.9, F, F + 0.4, POST, 'tb') for g in (-0.9, 0.9)]; post(u, -16.1, 1.1, 0.25, F + 0.9)
# the glass bridge a floor up to the hotel
B = [(-54.0, 10.5), (U0, 10.5), (U0, 12.8), (-54.0, 12.8)]; H.roofs.append(dict(p=B, y=24.9)); H.under.append((Polygon(B), 21.3))
for v, g in ((10.5, -1), (12.8, 1)): q = Line((-54.0, v), (U0, v), (0, g)); curtain(q, 0, q.L, 21.75, 24.6, 'windark', 1.8, 2.85, 0x7f8c98); [q.block(s, 'metal', 0, q.L, -0.05, 0.08, *y, PALE_, '') for y in ((21.4, 21.8), (24.55, 24.95))]
s.face('metal', [(-54.0, 10.5, 21.4), (U0, 10.5, 21.4), (U0, 12.8, 21.4), (-54.0, 12.8, 21.4)], 0xa9adb0, (0, 0, -1)); s.face('concrete', [(-54.0, 10.5, 24.9), (U0, 10.5, 24.9), (U0, 12.8, 24.9), (-54.0, 12.8, 24.9)], ROOF_, (0, 0, 1))

# ================================================================ inside
CREAM, SAND, GREY, NIGHT, TEAK = 0xdccfb6, 0xd6c6a4, 0x9fa0a3, 0x2a3138, 0x9a6f48
V0, V1 = VN + 0.35, VS - 0.2
floor_ = lambda i, j: dim(0x9a9791, 0.95 + 0.025 * ((i * 7 + j * 3) % 4))
WT, T0 = 3.5, 17.2                                                         # (the wall of the ticket windows, the office behind it from here to the east)
with zone('a'):
    k = kit('in'); X1 = U1 - 0.46; WHITE_, STEEL_, FROST = 0xdcdad4, 0x4a5768, 0xbfd6d2
    # the tall hall along the street's glass, as a photograph of October 2006 has it, and the low part behind its wall, to the platform
    hall(R(H0, WT, X1, V1), 'lit slabs', floor_, None, 1.8, cy=C2); hall(R(H0, V0, X1, WT), 'lit slabs', floor_, 0xe9e6df, 1.8, csize=2.4); hall(R(5.0, VN - 0.05, 29.0, V0 + 0.05), 'lit slabs', floor_, None); hall(R(H0, V1 - 0.05, 28.1, VS + 0.05), 'lit slabs', floor_, None)
    tiles(k, 'lit render', R(H0, WT, X1, V1), C2, 2.4, WHITE_, -1)
    for u in np.arange(H0 + 0.9, X1 - 0.3, 1.28): k.box('lit render', u - 0.09, u + 0.09, WT, V1, C2 - 0.42, C2, WHITE_, 'tns')
    # its wall of ticket windows: a warm strip behind glass from the way in to the east end, white above with narrow lights near the ceiling
    l = Line((H0, WT), (X1, WT), (0, 1)); g0, g1, t0, t1 = l.at(9.6, WT), l.at(16.4, WT), l.at(T0, WT), l.at(30.6, WT); AH = HEAD + 0.25
    inner(k, l, 0, g0, F, C2, 'lit render', WHITE_, 2.4, ()); inner(k, l, g0, g1, AH, C2, 'lit render', WHITE_, 2.4, ()); inner(k, l, g1, l.L, F + 3.05, C2, 'lit render', WHITE_, 2.4, ()); inner(k, l, g1, t0, F, F + 3.05, 'lit render', WHITE_, 2.4, ()); inner(k, l, t1, l.L, F, F + 3.05, 'lit render', WHITE_, 2.4, ())
    both((H0, WT), (9.6, WT), (0, 1), C2); both((16.4, WT), (X1, WT), (0, 1), C2); both((9.6, WT), (16.4, WT), (0, 1), C2, AH + 0.1)
    for x, w in ((g0, 1), (g1, -1)): u = l.p(x)[0]; k.face('lit render', [(u, WT - 0.4, F), (u, WT, F), (u, WT, AH), (u, WT - 0.4, AH)], WHITE_, (w, 0, 0))
    for a in np.arange(1.2, l.L - 0.8, 2.4): l.block(k, 'lit metal', a, a + 0.22, 0, 0.012, 23.4, 25.0, 0x55585e, 'i')
    l.block(k, 'lit metal', t0, t1, -0.05, 0.05, F, F + 0.95, 0x8a8f94, 'i'); l.block(k, 'lit boards', t0, t1, -0.3, 0.32, F + 0.95, F + 1.03, 0xc9a77a, 'b'); l.block(k, 'lit metal', t0 - 0.06, t1 + 0.06, -0.05, 0.16, F + 2.62, F + 3.05, 0x8a8f94, 'i'); l.block(k, 'lamp', t0, t1, 0.02, 0.14, F + 3.06, F + 3.1, 0xffd98a, 'i', True)
    n = 7; w = (t1 - t0) / n; near = kit('near')
    for i in range(n + 1): l.block(k, 'lit metal', t0 + w * i - 0.06, t0 + w * i + 0.06, -0.12, 0.1, F + 1.03, F + 2.62, 0x8a8f94, 'tb')
    for i in range(n):
        x = t0 + w * i; near.face('clear', [l.P(x + 0.06, 0, F + 1.2), l.P(x + w - 0.06, 0, F + 1.2), l.P(x + w - 0.06, 0, F + 2.62), l.P(x + 0.06, 0, F + 2.62)], 0x5a6f74, l.N); letters(k, l, x + w / 2, F + 2.74, str(i + 1), 0.18, 0xfff0d0, 0.17, 'lamp', 0, BOLD, True)
        if i % 3 == 1: l.block(k, 'lit metal', x + w - 0.42, x + w - 0.1, 0.1, 0.2, F + 1.75, F + 2.35, 0x15181d, 'i'); [letters(k, l, x + w - 0.26, F + 2.18 - 0.14 * j, q, 0.08, 0xffa03c, 0.21, 'lamp', 0, BOLD, True) for j, q in enumerate(('NARVA', 'TARTU', 'TAPA'))]
    letters(k, l, (t0 + t1) / 2, F + 3.35, 'PILETID  ·  TICKETS', 0.42, 0x3b4048, 0.03, 'lit render', 0.05, BOLD)
    # the office behind the windows: a yellow wall, desks, screens
    oy = R(T0, -0.2, X1, WT - 0.3); q = Line((T0, -0.1), (X1, -0.1), (0, 1)); inner(k, q, 0, q.L, F, F + 3.05, 'lit render', 0xe8c983, 2.4, ()); [Line((u, -0.1), (u, WT - 0.05), (o, 0)).sheet(k, 'lit render', 0, WT + 0.05, F, F + 3.05, 0xe8c983) for u, o in ((T0, 1), (X1, -1))]; tiles(k, 'lit render', oy, F + 3.05, 2.4, WHITE_, -1); strip(k, (T0 + 0.8, 1.6), (X1 - 0.8, 1.6), F + 3.0, 0.12, 2.2)
    for i in range(n): u = T0 + w * (i + 0.5); k.box('lit render', u - 0.36, u + 0.2, 2.3, 2.36, F + 1.08, F + 1.44, 0x23262e, 'b'); q.block(k, 'lit render', q.at(u, 0) - 0.7, q.at(u, 0) + 0.7, 0, 0.3, F + 0.7, F + 2.1, (0xb98f5c, 0xd8d2c4)[i % 2], 'ib')
    # its far wall behind a balcony, the board of trains in orange lights on the balcony's front, a kiosk's window and a door under it
    l = Line((H0, WT), (H0, V1), (1, 0)); inner(k, l, 0, l.L, F, C2, 'lit render', WHITE_, 2.4, ()); both(l.a, l.b, l.n, C2); L_ = l.L
    k.box('lit render', H0, H0 + 1.7, WT, V1, 20.05, 20.35, WHITE_, 'wns'); l.block(k, 'lit render', 0, L_, 1.62, 1.72, 20.05, 21.75, WHITE_, 'baz'); l.block(k, 'lit metal', 0, L_, 1.6, 1.74, 21.75, 21.81, 0xb9bdc2, 'baz')
    for a, c in ((5.4, 0x9aa0a6), (1.6, 0x9aa0a6)): l.block(k, 'lit metal', a, a + 1.0, 0, 0.04, 20.35, 22.5, c, 'ib')
    m = 5.0; l.block(k, 'lit metal', m - 2.7, m + 2.7, 1.72, 1.92, 20.2, 21.9, 0x14161b, 'i'); letters(k, l, m, 21.6, '14:02', 0.17, 0x7fe08a, 1.94, 'lamp', 0, BOLD, True)
    for j, R_ in enumerate(((('14:05', 'TARTU', 4), ('14:18', 'NARVA', 3), ('14:26', 'PÄÄSKÜLA', 8), ('14:31', 'AEGVIIDU', 9), ('14:40', 'PALDISKI', 8)), (('14:52', 'VILJANDI', 5), ('15:06', 'TURBA', 9), ('15:20', 'KLOOGARANNA', 8), ('15:31', 'RAPLA', 5), ('15:46', 'TARTU', 4)))):
        for i, (h, t, n_) in enumerate(R_): y = 21.32 - 0.22 * i; x0_ = m + (1.35 if j else -1.35); [letters(k, l, x0_ + x, y, w_, 0.135, 0xffa03c, 1.94, 'lamp', 0, BOLD, True) for x, w_ in ((-0.98, h), (0.0, t), (1.05, str(n_)))]
    l.block(k, 'lit metal', 1.0, 4.4, 0, 0.05, F, F + 2.6, 0x3a4048, 'ib'); l.sheet(k, 'lamp', 1.15, 4.25, F + 0.9, F + 2.45, lambda u, v, y: mixed(0xe2b070, 0xffe9c0, (y - F - 0.9) / 1.55), 0.06, True); l.block(k, 'lit metal', 6.4, 8.2, 0, 0.05, F, F + 2.4, 0x7d8894, 'ib'); letters(k, l, 7.3, F + 2.55, 'WC', 0.3, 0x3b4048, 0.03, 'lit render', 0.03, BOLD)
    for v in (5.2, 8.0, 10.8, 13.4): lamp_at(H0 + 1.0, v, 19.7, 7)
    # the steel frame of the street's glass, seen from inside: posts as deep as a hand is long, tubes across
    gl = Line((H0, V1), (X1, V1), (0, -1))
    for a in np.arange(0.6, gl.L, 2.4): gl.block(k, 'lit metal', a - 0.07, a + 0.07, 0.0, 0.32, HEAD + 0.1 if abs(gl.p(a)[0] - 16) < 3.1 else F, C2 - 0.42, STEEL_, 'tbi')
    for y in np.arange(HEAD + 0.15, C2 - 0.6, 1.35): gl.block(k, 'lit metal', 0, gl.L, 0.1, 0.2, y - 0.05, y + 0.05, STEEL_, 'iaz')
    # the stair along the glass: a flight up to the west, a landing, a flight back over it to the floor above, sides of frosted glass with light at their foot
    def flight(v0, v1, u0, y0, u1, y1, n, back=False):
        d = (u1 - u0) / n; h = (y1 - y0) / n
        for i in range(n): a, b = sorted((u0 + d * i, u0 + d * (i + 1))); k.box('lit metal', a, b, v0, v1, y0 + h * i + h - 0.05, y0 + h * (i + 1), 0x5c6066, 'ns')
        f = lambda u, q: y0 + (y1 - y0) * (u - u0) / (u1 - u0) + q
        k.face('lit render', [(u0, v0, f(u0, -0.28)), (u1, v0, f(u1, -0.28)), (u1, v1, f(u1, -0.28)), (u0, v1, f(u0, -0.28))], 0x6d6f74, (0, 0, -1))
        for v, o in ((v0, -1), (v1, 1)):
            k.face('lit metal', [(u0, v, f(u0, -0.3)), (u1, v, f(u1, -0.3)), (u1, v, f(u1, 0.06)), (u0, v, f(u0, 0.06))], 0x4a4d53, (0, o, 0)); m_ = max(1, round(abs(u1 - u0) / 1.2)); k.bar('lit metal', (u0, v, f(u0, 1.12)), (u1, v, f(u1, 1.12)), 0.05, 0.05, 0xb9bdc2, 'az')
            for g in (1, -1):
                for i in range(m_): a, b = u0 + (u1 - u0) * (i + 0.03) / m_, u0 + (u1 - u0) * (i + 0.97) / m_; k.face('lamp', [(a, v + 0.01 * g, f(a, 0.08)), (b, v + 0.01 * g, f(b, 0.08)), (b, v + 0.01 * g, f(b, 1.05)), (a, v + 0.01 * g, f(a, 1.05))], lambda p_, q_, y_, f=f: mixed(0xf6f0d0, FROST, min(1, max(0, (y_ - f(p_, 0.08)) / 0.6))), (0, g, 0), lit=True)
    ym = F + 3.3; flight(13.0, 14.3, 30.2, F, 22.4, ym, 20); flight(11.3, 12.6, 22.4, ym, X1, 22.4, 20); k.box('lit metal', 20.8, 22.4, 11.3, 14.3, ym - 0.3, ym, 0x5c6066, ''); [k.box('lit metal', u - 0.09, u + 0.09, v - 0.09, v + 0.09, F, ym - 0.3, STEEL_, 'tb') for u in (21.0, 22.2) for v in (11.5, 14.1)]
    q = Line((20.8, 11.3), (20.8, 14.3), (-1, 0)); [q.block(k, 'lamp', a, a + 0.94, -0.02, 0.02, ym + 0.08, ym + 1.05, FROST, '', True) for a in (0.03, 1.03, 2.03)]; post(25.6, 12.8, 4.9, 1.55, F + 2.4); lamp_at(26.5, 12.8, F + 2.2, 5)
    # the east wall: a door up there at the stair's end, the way to the commuter trains below in the low part, its stones those of the station of 1870
    ea = Line((X1, WT), (X1, V1), (-1, 0)); inner(k, ea, 0, ea.L, F, C2, 'lit render', WHITE_, 2.4, ()); both(ea.a, ea.b, ea.n, C2); x = ea.at(X1, 11.95); ea.block(k, 'lit metal', x - 0.6, x + 0.6, 0, 0.04, 22.4, 24.6, 0x9aa0a6, 'ib')
    a0, a1 = P0 + 0.35, P1 - 0.35; OLD = 0xd8c6a2; ea = Line((X1, V0), (X1, WT), (-1, 0)); ga = sorted((ea.at(X1, a0), ea.at(X1, a1))); run((X1, V0), (X1, WT), (-1, 0), F, C, 'lit ashlar', OLD, k=k, gaps=[(*ga, HEAD + 0.3)], size=2.4)
    for z, w in ((a0, 1), (a1, -1)): k.face('lit ashlar', [(X1, z, F), (U1 + 0.1, z, F), (U1 + 0.1, z, HEAD + 0.3), (X1, z, HEAD + 0.3)], OLD, (0, w, 0))
    letters(k, ea, sum(ga) / 2, 19.62, 'LINNALÄHIRONGID  ·  COMMUTER TRAINS', 0.27, 0xffe6bd, 0.04, 'lamp', 0, BOLD, True); k.face('lit render', [(X1, a0, HEAD + .3), (U1 + .1, a0, HEAD + .3), (U1 + .1, a1, HEAD + .3), (X1, a1, HEAD + .3)], CREAM, (0, 0, -1))
    # the platform's side: glass below under a pale band
    pd = Line((H0, V0), (X1, V0), (0, 1)); dr = pd.at(13.0, V0); glassy(k, (H0, V0), (X1, V0), (0, 1), F + 0.35, HEAD, C, gaps=[(dr - 3.0, dr + 3.0)], col=CREAM); pd.sheet(k, 'lit render', dr - 3, dr + 3, HEAD, C, CREAM)
    # the old station's own wall between the two parts of the low hall: limestone blocks, five round-headed openings
    ow = Line((H0, -4.35), (X1, -4.35), (0, 1)); arched(ow, F, C, [(0.7, 5.0, F + 1.7, 1.75), (6.5, 12.9, F + 1.9, 2.0), (14.4, 18.8, F + 1.7, 1.75), (20.2, 24.6, F + 1.7, 1.75)], 'lit ashlar', OLD, th=0.7, k=k, foot=False)
    bw = Line((H0, WT - 0.4), (X1, WT - 0.4), (0, -1)); [inner(k, bw, bw.at(p, 0), bw.at(q, 0), F, C, 'lit ashlar', OLD, 2.4, ()) for p, q in ((16.4, T0), (9.6, H0)) if bw.at(p, 0) < bw.at(q, 0)]; inner(k, bw, *sorted((bw.at(9.6, 0), bw.at(16.4, 0))), AH, C, 'lit ashlar', OLD, 2.4, ())
    ob = Line((X1, -0.35), (T0, -0.35), (0, -1)); inner(k, ob, 0, ob.L, F, C, 'lit ashlar', OLD, 2.4, ()); both(ob.a, ob.b, ob.n, C); oe = Line((T0, -0.35), (T0, WT), (-1, 0)); inner(k, oe, 0, oe.L, F, C, 'lit ashlar', OLD, 2.4, ()); both(oe.a, oe.b, oe.n, C)
    for i, a in enumerate((1.4, 5.0, 8.6, 12.2) if ob.L > 13 else (1.4, 5.0, 8.6)):                                              # (old photographs of it, in plain frames)
        if a + 2.2 < ob.L: ob.block(k, 'lit wood', a - 0.07, a + 2.27, 0, 0.05, F + 1.15, F + 2.75, 0x3b2f28, 'i'); ob.sheet(k, 'lit render', a, a + 2.2, F + 1.22, F + 2.68, lambda u, v, y: mixed(0x8f887c, 0xd9d2c2, min(1, (y - F - 1.22) / 1.1)), 0.055); [ob.sheet(k, 'lit render', a + p, a + q, F + 1.22 + r, F + 1.22 + t, c, 0.06) for p, q, r, t, c in ((0.2, 2.0, 0.3, 0.85, 0xa9a191), (0.8, 1.4, 0.3, 1.1, 0xb8b0a0), (0.0, 2.2, 0.0, 0.3, 0x6d675e), (0.3 + 0.3 * i % 1.0, 1.5, 0.22, 0.42, 0x3b3833))]
    lw = Line((H0, V0), (H0, -4.0), (1, 0)); inner(k, lw, 0, lw.L, F, C, 'lit ashlar', OLD, 2.4, ()); both(lw.a, lw.b, lw.n, C)
    # what stands about: black benches, tall green plants, machines, cases; lamps
    for u, v, w_, n_ in ((21.6, 8.6, (1, 0), 7), (26.8, 8.6, (1, 0), 7), (26.4, -12.6, (1, 0), 7), (22.4, -2.4, (1, 0), 6)): seats(k, u, v, w_, n_, 0x2b2e33)
    for u, v, h in ((9.4, 13.2, 3.4), (8.0, 13.4, 3.0), (6.8, 13.0, 3.6), (19.6, 13.7, 2.6), (29.9, -1.4, 1.8), (4.6, -13.6, 2.0)): plant(k, u, v, h, 0.42)
    [case(k, u, v, F, t) for u, v, t in ((19.0, 8.3, 0.3), (24.2, 8.9, 1.2), (24.1, -13.4, 0.6))]
    for i, c in enumerate((0xb8502a, 0x2f6a72, 0x2f5fa8)): u = 4.6 + 1.15 * i; k.box('lit metal', u - 0.42, u + 0.42, WT + 0.02, WT + 0.78, F, F + 1.95, 0x30353f, 'b'); q = Line((u - 0.42, WT + 0.79), (u + 0.42, WT + 0.79), (0, 1)); q.sheet(k, 'lamp', 0.08, 0.76, F + 0.95, F + 1.75, mixed(c, 0xffe9c8, 0.55), 0.01, True); q.sheet(k, 'lit render', 0.06, 0.78, F + 0.1, F + 0.85, c, 0.01)
    post(5.75, WT + 0.4, 1.6, 0.4, F + 2)
    for u in (7.0, 12.6, 18.2, 23.8, 29.0):
        for v in (6.4, 11.2): lamp_at(u, v, 24.9, 20)
    for u in np.arange(H0 + 2.4, X1 - 1, 4.6): strip(k, (u, -9.4), (u + 2.4, -9.4), power=1.7); strip(k, (u, -2.2), (u + 2.4, -2.2), power=1.5)
    sign(k, 13.0, 1.6, 19.3, 'VÄLJAPÄÄS  ·  TOOMPUIESTEE', 0.26, 0x2f6a4a, up=C, way=(1, 0)); sign(k, 13.0, -12.4, 19.3, 'PERROONID  1 – 7  ·  PLATFORMS', 0.26, 0x23407a, up=C, way=(1, 0))
    # the covered way: glass on both sides, seats in the sun, the way's own colour on the floor
    with level(F, 19.75, HEAD):
        cw = R(U1 - 0.4, a0, UE + 0.02, a1); hall(cw, 'lit slabs', lambda i, j: dim(floor_(i, j), 0.98), 0xe9e6df, 1.8, csize=2.6)
        for v, g in ((a0, 1), (a1, -1)): glassy(k, (U1, v), (UE, v), (0, g), F + 0.35, HEAD, 19.75, step=2.35, col=CREAM); both((U1 - 0.3, v), (UE, v), (0, g), PT)
        for u in np.arange(U1 + 1.6, UE - 3, 5.0): strip(k, (u, -8.0), (u + 3.4, -8.0), power=1.7); k.box('lit render', u - 0.2, u - 0.02, a0, a1, 19.45, 19.75, PALE_, 'tns')
        for u in (39.0, 50.0): seats(k, u, a0 + 0.5, (1, 0), 7, 0x3f6f78, twin=False)
        for u, h_ in ((35.0, 0xf0b3bd), (45.0, 0x9fc4dc), (55.0, 0xf3e3b3)): k.box('lit render', u - 0.7, u + 0.7, a1 - 0.16, a1 - 0.08, F + 0.7, F + 2.7, NIGHT, ''); k.box('lamp', u - 0.62, u + 0.62, a1 - 0.18, a1 - 0.16, F + 0.78, F + 2.62, h_, 'bstew', True)
        sign(k, 33.6, -8.0, 19.12 - 0.02, 'PERROONID  8 – 9', 0.24, 0x23407a, up=19.75)
# the way of shops to the west end: a grocer's to the street, a cafe, papers, a travel agency and lockers to the platform
with zone('b'):
    k = kit('in'); w0, w1, L0 = -4.0, 5.0, U0 + 0.35
    hall(R(U0 - 0.02, w0, H0 + 0.05, w1), 'lit slabs', floor_, 0xe9e6df, 1.8, csize=2.4)
    Shop([(H0 - 0.1, w1), (L0, w1), (L0, V1), (H0 - 0.1, V1)], 'grocery', 'SELVER ABC', 0xc22a30, looks=('shop', 'wall', '', 'plain'), size=0.62)
    arcade(((L0, w0), (H0 - 0.1, w0)), ((L0, V0), (H0 - 0.1, V0)), [(8.4, 'food', 'PIZZER', 0xa8432f, dict(looks=('shop', 'wall', '', 'wall'))), (9.0, 'desk', 'GO TRAVEL', 0x2f6a72, dict(looks=('shop', 'wall', '', 'wall'))), (8.0, 'books', 'R-KIOSK', 0x2f5fa8, dict(looks=('shop', 'wall', '', 'wall'))), (9.6, 'lockers', 'PAKIHOID', 0x8a7a5a, dict(looks=('shop', 'plain', 'wall', 'wall')))])
    glassy(k, (L0, w0), (L0, w1), (1, 0), F + 0.35, HEAD, C, gaps=[(1.5, 7.5)], col=CREAM); Line((L0, w0), (L0, w1), (1, 0)).sheet(k, 'lit render', 1.5, 7.5, HEAD, C, CREAM)
    for u in np.arange(L0 + 2.2, H0 - 1, 4.6): strip(k, (u, -1.9), (u, 2.9), power=1.6)
    for u in (-24.0, -10.0): bench(k, u, 4.45, (1, 0), 2.6, TEAK); post(u, 4.45, 1.35, 0.3, F + 0.9)
    sign(k, -30.4, 0.5, 19.25, 'VÄLJAPÄÄS  ·  EXIT', 0.24, 0x2f6a4a, up=C); [plant(k, u, 4.4, 1.7, 0.4) for u in (-26.2, -7.8)]

# ---------------------------------------------------------------- hidden of the map: the house with its bridge, both canopies
H.hide = unary_union([Polygon(OUT).buffer(1.3, join_style=2), Polygon([(W0 - 1.2, -23), (35, -23), (35, -14), (-31, -14), (-31, 9), (W0 - 1.2, 9)]), Polygon([(8.6, 14), (24.2, 14), (24.2, 21.6), (59.2, 26.4), (59.2, 32.4), (8.6, 32.4)]), R(-54.2, 10.0, -31, 13.3), Polygon(EC).buffer(0.9, join_style=2)])
if __name__ == '__main__': finish(ground=15.4, power=1.0, zones={'a': (30, -3, 20, 34), 'b': (-15, 0, 18, 25)}, free=unary_union([Polygon(OUT).buffer(1.3, join_style=2), R(-53.0, 9.8, -31, 13.6), Polygon(EC).buffer(0.9, join_style=2)]))
