"""The Baltic station's house on Toompuiestee, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them
possible to drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls.

What is measured: the block, the covered way from it to the commuter trains' pavilion, both canopies, the glass bridge to the hotel, their roofs (the Land
Board's laser scanned model and air photo), the ground round them. What street photographs show: limestone, the big window with dark bars to the street in
its frame of stone, the row of tall windows over the platform, the flat pale roofs on round dark posts, old photographs on the platform's wall. What is
written of it (seat61.com, lgt.ru): the side to the old town was the hall for the long-distance trains, a supermarket, a travel agency and offices now; its
halls had new stairs and hung ceilings in 1967; food and Elron's ticket windows are by the commuter trains. No floor plan was found, so all inside is made
up: a hall of two storeys behind the street door, a way of shops to the west end, the ticket windows, the board, and the doors' own places but the street's.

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
EC = [(55.3, -62.5), (70.1, -62.5), (70.1, P0 - 0.35), (67.5, P0 - 0.35), (67.5, P1 + 0.2), (UE + 0.35, P1 + 0.2), (UE + 0.35, P0 - 0.35), (55.3, P0 - 0.35)]
flatroof(EC, 19.75, 20.75, [(u, v) for v in (-61.0, -51.5, -42.0, -32.5, -23.0) for u in (57.0, 68.4)] + [(57.0, -13.6), (69.2, -13.6)], [((59.4, -60), (59.4, -14)), ((66.0, -60), (66.0, -14))])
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
floor_ = lambda i, j: dim(0x8f7f74 if i % 6 == 0 or j % 6 == 0 else mixed(0xb9a68c, 0xc9bba6, 0.33 * ((i * 7 + j * 3) % 4)), 0.94 + 0.02 * ((i * 5 + j) % 4))
with zone('a'):
    k = kit('in'); X1 = U1 - 0.35
    hall(R(H0, V0, X1, V1), 'lit slabs', floor_, 0xe9e6df, 1.8, csize=2.4, cy=C2); hall(R(5.0, VN - 0.05, 29.0, V0 + 0.05), 'lit slabs', floor_, None); hall(R(H0, V1 - 0.05, 28.1, VS + 0.05), 'lit slabs', floor_, None)
    # its west wall: the way to the shops, a clock over it, a gallery's windows above
    l = Line((H0, V0), (H0, V1), (1, 0)); inner(k, l, 0, l.L, C, C2, 'lit render', CREAM, 2.4, ()); both((H0, V0), (H0, V1), (1, 0), C2, C + 0.1)
    l.block(k, 'lit metal', 0, l.L, 0, 0.12, C - 0.05, C + 0.3, NIGHT, 'b'); c0 = l.at(H0, 0.5)
    for g in (-1, 1):
        for i in range(4): a = c0 + g * (3.2 + 2.9 * i) - 1.2; l.sheet(k, 'lamp', a, a + 2.4, 21.6, 24.6, lambda u, v, y: dim(mixed(0xe9c594, 0xfff0d4, (y - 21.6) / 3), 0.86), 0.02, True); [l.block(k, 'lit metal', a + q - 0.04, a + q + 0.04, 0.02, 0.09, 21.6, 24.6, NIGHT, 'tbi') for q in (0, 0.8, 1.6, 2.4)]; l.block(k, 'lit metal', a, a + 2.4, 0.02, 0.08, 22.7, 22.78, NIGHT, 'b')
    dial = [l.P(c0 + 1.35 * math.cos(t), 0.12, 23.0 + 1.35 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]]; k.face('lamp', dial, 0xfff4e2, l.N, lit=True)
    for i in range(12): t = math.pi * i / 6; k.bar('lit metal', l.P(c0 + 1.12 * math.cos(t), 0.15, 23 + 1.12 * math.sin(t)), l.P(c0 + 1.27 * math.cos(t), 0.15, 23 + 1.27 * math.sin(t)), 0.05, 0.03, NIGHT)
    for t, r, w in ((2.05, 0.75, 0.09), (0.35, 1.08, 0.06)): k.bar('lit metal', l.P(c0, 0.17, 23.0), l.P(c0 + r * math.cos(t), 0.17, 23 + r * math.sin(t)), w, 0.03, NIGHT)
    for a, b in zip(dial, dial[1:] + dial[:1]): k.bar('lit metal', a, b, 0.09, 0.09, NIGHT, 'az')
    # the platform's side: glass below, the tall windows with the evening in them, the board of trains
    pd = Line((H0, V0), (X1, V0), (0, 1)); dr = pd.at(13.0, V0); glassy(k, (H0, V0), (X1, V0), (0, 1), F + 0.35, HEAD, C2, gaps=[(dr - 3.0, dr + 3.0)], col=CREAM); pd.sheet(k, 'lit render', dr - 3, dr + 3, HEAD, C2, CREAM)
    for u in np.arange(H0 + 1.1, X1 - 1.4, 2.33):
        if not 7.2 < u + 0.65 < 18.8: a = pd.at(u, V0); pd.sheet(k, 'lamp', a, a + 1.3, 21.9, 25.2, lambda u_, v_, y: mixed(0xf0c3a8, 0xa9b4dc, (y - 21.9) / 3.3), 0.02, True); [pd.block(k, 'lit metal', a + q - 0.035, a + q + 0.035, 0.02, 0.1, 21.9, 25.2, NIGHT, 'tbi') for q in (0, 0.65, 1.3)]; lamp_at(u + 0.65, V0 + 0.9, 23.4, 9)
    pd.block(k, 'lit metal', dr - 5.4, dr + 5.4, 0.03, 0.34, 20.9, 24.9, 0x171b22, 'i'); letters(k, pd, dr, 24.3, 'VÄLJUVAD RONGID  ·  DEPARTURES', 0.32, 0xfff0d6, 0.36, 'lamp', 0, BOLD, True)
    for i, (h, t, n_) in enumerate((('14:05', 'TARTU', 4), ('14:18', 'NARVA', 3), ('14:26', 'PÄÄSKÜLA', 8), ('14:31', 'AEGVIIDU', 9), ('14:40', 'PALDISKI', 8), ('14:52', 'VILJANDI', 5), ('15:06', 'TURBA', 9), ('15:20', 'KLOOGARANNA', 8))):
        y = 23.78 - 0.38 * i; [letters(k, pd, dr + x, y, w_, 0.23, 0xffc56a, 0.36, 'lamp', 0, BOLD, True) for x, w_ in ((-4.3, h), (0.2, t), (4.4, str(n_)))]; pd.block(k, 'lit metal', dr - 5.1, dr + 5.1, 0.34, 0.345, y - 0.09, y - 0.07, 0x3a424e, 'ztb')
    # the east wall: the way to the commuter trains, the lines of the country's railways in lit threads
    a0, a1 = P0 + 0.35, P1 - 0.35; ea = Line((X1, V0), (X1, V1), (-1, 0)); ga = sorted((ea.at(X1, a0), ea.at(X1, a1))); run((X1, V0), (X1, V1), (-1, 0), F, C2, 'lit render', CREAM, k=k, gaps=[(*ga, HEAD + 0.3)], size=2.4)
    for z, w in ((a0, 1), (a1, -1)): k.face('lit render', [(X1, z, F), (U1 + 0.1, z, F), (U1 + 0.1, z, HEAD + 0.3), (X1, z, HEAD + 0.3)], CREAM, (0, w, 0))
    letters(k, ea, sum(ga) / 2, 19.75, 'LINNALÄHIRONGID  ·  COMMUTER TRAINS', 0.3, 0xffe6bd, 0.04, 'lamp', 0, BOLD, True); k.face('lit render', [(X1, a0, HEAD + .3), (U1 + .1, a0, HEAD + .3), (U1 + .1, a1, HEAD + .3), (X1, a1, HEAD + .3)], CREAM, (0, 0, -1))
    mu, my, M_ = ea.at(X1, 5.0), 20.6, dict(TALLINN=(-4.6, 3.9), TAPA=(0.4, 3.4), NARVA=(6.4, 3.9), TARTU=(3.4, 1.1), VALGA=(2.8, -0.2), VILJANDI=(0.4, 0.9), TÜRI=(-0.8, 2.1), PALDISKI=(-7.0, 3.6), TURBA=(-6.4, 2.6)); mp = lambda n_, o=0.05: ea.P(mu + M_[n_][0], o, my + M_[n_][1])
    ea.block(k, 'lit render', mu - 8.2, mu + 7.6, 0, 0.03, my - 0.7, my + 4.9, 0x44606a, 'i')
    for a, b, c in (('TALLINN', 'TAPA', 0xffb45c), ('TAPA', 'NARVA', 0xffb45c), ('TAPA', 'TARTU', 0xffb45c), ('TARTU', 'VALGA', 0xffb45c), ('TALLINN', 'TÜRI', 0x9fd8c8), ('TÜRI', 'VILJANDI', 0x9fd8c8), ('TALLINN', 'PALDISKI', 0xf09ab0), ('TALLINN', 'TURBA', 0xf09ab0)): p, q = mp(a), mp(b); d = np.subtract(q, p); d = d / np.linalg.norm(d); n_ = np.cross(d, ea.N) * 0.05; k.face('lamp', [tuple(p + n_), tuple(q + n_), tuple(q - n_), tuple(p - n_)], c, ea.N, lit=True)
    for n_ in M_: p = mp(n_, 0.06); k.face('lamp', [(p[0], p[1] + 0.13 * math.cos(t), p[2] + 0.13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 0xfff4e2, ea.N, lit=True); letters(k, ea, mu + M_[n_][0], my + M_[n_][1] + 0.2, n_, 0.2 if n_ != 'TALLINN' else 0.3, 0xfff0d6, 0.06, 'lamp', 0, BOLD, True)
    # ticket windows in the corner by the street
    t0, t1 = Line((26.6, 1.4), (26.6, 12.4), (-1, 0)), Line((26.6, 1.4), (X1, 1.4), (0, -1)); counter(k, t0, 0, 11, TEAK, 0xe6dfd2, h=1.05); t1.block(k, 'lit boards', 0, t1.L, -0.12, 0, F, F + 3.1, TEAK, 'b'); k.box('lit metal', 26.5, 26.75, 1.4, 12.4, F + 2.35, F + 3.1, NIGHT, ''); k.box('lit render', 26.75, X1, 1.4, 12.4, F + 3.0, F + 3.1, CREAM, ''); Line((26.6, 12.4), (X1, 12.4), (0, 1)).block(k, 'lit boards', 0, X1 - 26.6, -0.12, 0, F, F + 3.1, TEAK, 'b')
    letters(k, t0, 5.5, F + 2.55, 'PILETID  ·  TICKETS', 0.36, 0xffb45c, 0.12, 'lamp', 0, BOLD, True); post((26.4 + X1) / 2, 6.9, (X1 - 26.1) / 2, 5.6, F + 3.1)
    for i in range(5): v = 2.5 + 2.2 * i; k.box('lit metal', 26.55, 26.62, v - 1.06, v - 1.0, F + 1.05, F + 2.35, NIGHT, 'tb'); kit('near').face('clear', [(26.58, v - 1.0, F + 1.25), (26.58, v + 1.1, F + 1.25), (26.58, v + 1.1, F + 2.35), (26.58, v - 1.0, F + 2.35)], 0x5a6f74, (-1, 0, 0)); Line((28.6, v - 0.8), (28.6, v + 0.9), (-1, 0)).sheet(k, 'lamp', 0, 1.7, F + 1.3, F + 2.4, mixed(0xffe0b0, (0x9fc4dc, 0xf0b3bd, 0xb3d6c2)[i % 3], 0.45), 0, True); letters(k, t0, t0.at(26.6, v), F + 2.12, str(i + 1), 0.2, 0xffe6bd, 0.03, 'lamp', 0, BOLD, True)
    for v in (3.6, 8.0): strip(k, (28.6, v), (28.6, v + 3.0), F + 2.98, 0.12, 1.0)
    # the stair up along the west wall's south end, its columns, lamps, what people sit on
    n = 24; st = Line((4.2, 13.6), (12.9, 13.6), (0, -1))
    for i in range(n): a, b, y = 8.7 * i / n, 8.7 * (i + 1) / n, F + (C + 0.3 - F) * (n - i) / n; st.block(k, 'lit slabs', a, b, -0.9, 0.9, y - 0.45, y, 0xbab2a4, 'iz')
    q = lambda x, o, d: st.P(x, o, F + (C + 0.3 - F) * (1 - x / 8.7) + d)
    for o in (-0.95, 0.95): k.bar('lit metal', q(0, o, 0.95), q(8.7, o, 0.95), 0.07, 0.07, TEAK); kit('near').face('clear', [q(0, o, 0.0), q(8.7, o, 0.0), q(8.7, o, 0.9), q(0, o, 0.9)], 0x5a6f74, (0, -1, 0)); k.face('lit render', [q(0, o, -0.55), q(8.7, o, -0.35), q(8.7, o, 0.02), q(0, o, 0.02)], CREAM, (0, 1 if o < 0 else -1, 0))
    k.box('lit slabs', H0, 4.25, 12.6, 14.6, C - 0.1, C + 0.3, 0xbab2a4, ''); post(8.2, 13.6, 4.5, 1.0, F + 3.0)
    for u, v in ((6.9, -8.4), (6.9, 8.6), (22.4, -1.4), (22.4, 8.4)): column(k, u, v, 0.42, 0xcfc3a8, y1=C2); k.lathe('lit metal', u, v, [(0.47, F), (0.47, F + 0.35), (0.42, F + 0.38)], NIGHT, 14, cap=False)
    for u in (9.2, 15.6, 22.0, 28.0):
        for v in (-10.2, -3.4, 3.4, 10.2): ring(k, u, v, 24.6, 1.15, up=C2); lamp_at(u, v, 24.2, 24)
    for u, v, w in ((22.4, 3.6, (0, 1)), (6.9, 0.0 - 4.4, (0, 1))): seats(k, u, v, w, 6, 0x9a6f48) if u > 10 else None
    seats(k, 21.0, -11.6, (1, 0), 7, 0x3f6f78); [plant(k, u, v, 2.0, 0.42) for u, v in ((4.4, -13.4), (4.6, -5.6), (30.2, -2.8), (30.2, 13.6), (22.4, 11.4))]; [case(k, u, v, F, t) for u, v, t in ((18.9, -12.6, 0.3), (23.9, -12.5, 1.2), (21.6, 1.9, 0.6))]
    sign(k, 16.0, 11.6, 19.3, 'VÄLJAPÄÄS  ·  TOOMPUIESTEE', 0.3, 0x2f6a4a, up=C2, way=(1, 0)); sign(k, 13.0, -11.4, 19.3, 'PERROONID  1 – 7  ·  PLATFORMS', 0.3, 0x23407a, up=C2, way=(1, 0))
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
    arcade(((L0, w0), (H0 - 0.1, w0)), ((L0, V0), (H0 - 0.1, V0)), [(8.4, 'cafe', 'KOHVIK', 0x7a4a34, dict(looks=('shop', 'wall', '', 'wall'))), (9.0, 'desk', 'REISIBÜROO', 0x2f6a72, dict(looks=('shop', 'wall', '', 'wall'))), (8.0, 'books', 'R-KIOSK', 0x2f5fa8, dict(looks=('shop', 'wall', '', 'wall'))), (9.6, 'lockers', 'PAKIHOID', 0x8a7a5a, dict(looks=('shop', 'plain', 'wall', 'wall')))])
    glassy(k, (L0, w0), (L0, w1), (1, 0), F + 0.35, HEAD, C, gaps=[(1.5, 7.5)], col=CREAM); Line((L0, w0), (L0, w1), (1, 0)).sheet(k, 'lit render', 1.5, 7.5, HEAD, C, CREAM)
    for u in np.arange(L0 + 2.2, H0 - 1, 4.6): strip(k, (u, -1.9), (u, 2.9), power=1.6)
    for u in (-24.0, -10.0): bench(k, u, 0.5, (1, 0), 2.6, TEAK); post(u, 0.5, 1.35, 0.3, F + 0.9)
    sign(k, -30.4, 0.5, 19.25, 'VÄLJAPÄÄS  ·  EXIT', 0.24, 0x2f6a4a, up=C); [plant(k, u, 0.5, 1.7, 0.4) for u in (-26.0, -8.0)]

# ---------------------------------------------------------------- hidden of the map: the house with its bridge, both canopies
H.hide = unary_union([Polygon(OUT).buffer(1.3, join_style=2), Polygon([(W0 - 1.2, -23), (35, -23), (35, -14), (-31, -14), (-31, 9), (W0 - 1.2, 9)]), Polygon([(8.6, 14), (24.2, 14), (24.2, 21.6), (59.2, 26.4), (59.2, 32.4), (8.6, 32.4)]), R(-54.2, 10.0, -31, 13.3), Polygon(EC).buffer(0.9, join_style=2)])
if __name__ == '__main__': finish(ground=15.4, power=1.0, zones={'a': (30, -3, 20, 34), 'b': (-15, 0, 18, 25)}, free=unary_union([Polygon(OUT).buffer(1.3, join_style=2), R(-53.0, 9.8, -31, 13.6), Polygon(EC).buffer(0.9, join_style=2)]))
