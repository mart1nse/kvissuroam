"""St Olaf's church on Lai street, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to
drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls. Its spire, the gallery round its foot and
the bell openings are src/world/tln/oleviste.js's, as they were; everything under them is this recipe's.

What is measured: the outline, the tower, every eave and ridge (the Land Board's laser scanned model), where the walls, the porch and the chapel stand (its air
photo). What is known of its plan (medievalheritage.eu, St Olaf's church): a basilica with a nave of four bays on four-sided pillars, aisles a bay longer that
hold the tower between them, walls of 3.2 m round the tower's ground floor, a wide arch from there to the nave, a choir of seven sides whose vaults two pairs
of slender eight-sided pillars carry, star vaults, whitewashed walls. The great west doorway stands in the tower on Lai, the porch on the south side is the
other way in. After some fifty photographs of the inside (Wikimedia Commons; for looking at only): the walls cream above and white below a man's height
and a half, the brown ribs, the dark polished planks and the closed oak pews on both sides of the middle way, the stone gallery on two thin pillars and the
organ over it with its pipes, the pulpit with its stone beasts and red cloth, the white screen, the dark lamps with their arms, the altar's stone portal round
a Crucifixion within a round rail, the red-brown altar of the Lady chapel.
Made up: how thick the other walls are, the arches from the Lady chapel to the choir and to the south aisle, the floors without the choir's steps, the gap
across between the pews, the middle way as wide as a car needs, and what the paintings show but in broad strokes. Both doors are widened to
4.4 m and their steps are slopes.

  python3 tools/tln/blender/oleviart.py              # its painted pieces: public/data/tln/bake/halls/olevisteart.webp
  <python with bpy> tools/tln/blender/oleviste.py    # public/data/tln/bake/halls/oleviste(in).bin, src/world/tln/halls/oleviste.json

Frame: u metres east along the nave, v metres south, both the map's own ways; heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tartu", "blender"))
from inside import edge, head, jambs, pane, pew, pier, plate, rect         # noqa: E402
from fronts import Front                                                  # noqa: E402

O, F, G, VA = (-5562.0, 2488.0), 16.4, 14.2, -3.3                          # (VA: the nave's axis)
LIME, LIME2, STONE, ROOF, ROOF2, RED = 0xe9e6de, 0xd9d5cb, 0xb9b2a6, 0x4f5458, 0x5b6064, 0x8a5a4c
CH = [(21.0, -14.4), (27.4, -11.5), (31.3, -7.2), (31.3, -1.6), (28.6, 4.4), (22.0, 8.6)]     # (the choir's far sides)
OUT = [(-37, -12), (-31.4, -12), (-31.4, -20.8), (20.6, -20.8), (20.6, -14.4), *CH, (22.0, 14.5), (17.2, 20.8), (6, 20.8), (6, 14.6), (-7, 14.6), (-7, 23.2), (-18.8, 23.2), (-18.8, 14.6), (-32.4, 14.6), (-32.4, 4), (-37, 4)]
begin('oleviste', O, (O[0] + 1, O[1]), OUT, F, 30.0, F + 4.4, 72.3, city='tln'); H.level = True
DW, DU = 4.4, -12.9
west, south = door('west', (-37, VA - 0.2), DW, far=6.5), door('south', (DU, 23.2), DW, far=4.0)

# ================================================================ outside: whitewashed limestone under dark roofs
s = kit('shell')
def fr(a, b, top, y0=G, seed=1, foot=0.9, col=LIME): f = Front(s, a, b, top, y0, col, proud=0.0, seed=seed, lit=0.0, foot=foot); f.yf = y0; return f
def end(f, ends=''):
    if f.yf == G: f.plinth(F + 1.1 - G, LIME2, 0.14)
    f.done((), ends, cap=False)
def tall(f, x, w, y0, y1, n=3):
    """A pointed window of n lights in its deep splay."""
    f.win(x, w, y0, y1, panes=(n, max(3, round((y1 - y0) / 1.3))), head='point', rise=w * 0.85, frame=LIME2, fw=0.12, mull=0.14, depth=0.55, sill=LIME2, curtain=False, tone=0x4b5561)
def buttress(u0, u1, v0, v1, y, out):
    """A buttress with a sloping top, stepped once; out: the way it stands out."""
    s.box('plaster', u0, u1, v0, v1, G, y, LIME, 'bt'); q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; h = lambda p: y + (0.0 if (p[0] - (u0 + u1) / 2) * out[0] + (p[1] - (v0 + v1) / 2) * out[1] > 0 else 1.5)
    s.face('metal', [(*p, h(p)) for p in q], ROOF2, (out[0], out[1], 1.2))
    for p, r in zip(q, q[1:] + q[:1]):
        n = (r[1] - p[1], p[0] - r[0], 0); s.face('plaster', [(*p, y), (*r, y), (*r, h(r)), (*p, h(p))], LIME, n) if h(p) + h(r) > 2 * y else None
def portal_(f, x, w, head_, rise, steps=3):
    """A doorway in stepped stone: each step wider and nearer than the last."""
    o = f.cut(x, w, F - 1.2, head_, 'point', rise, 1.0, STONE, floor=False)
    for i in range(steps): f.casing(o, 0.34 + 0.34 * i, mixed(STONE, LIME, 0.2 + 0.25 * i), 0.4 - 0.11 * i, part='stone')
    return o
# the tower: its shaft up to the cornice that the spire's own file draws
T0, T1, TV0, TV1, TT = -37.0, -22.0, -12.0, 4.0, 72.0
f = fr((T0, TV0), (T0, TV1), TT, seed=2, foot=0.96); m = VA - 0.2 - TV0; portal_(f, m, DW, F + 5.4, 2.9); tall(f, m, 2.6, 26.5, 36.5, 3); [f.win(m + d, 0.6, y, y + 2.0, panes=(1, 2), frame=LIME2, depth=0.5, tone=0x3a4048, curtain=False) for d, y in ((-4.6, 43.0), (4.6, 43.0), (0, 50.0), (0, 57.0))]
for y in (24.6, 40.0): f.string(0, f.L, y, LIME2, 0.3, 0.16)
end(f, 'lr')
for a, b in (((-31.4, TV0), (T0, TV0)), ((T0, TV1), (-32.4, TV1))): end(fr(a, b, 30.0, seed=3), 'lr')      # (further in the aisles stand against it)
for a, b, sd in (((T1, TV0), (T0, TV0), 3), ((T0, TV1), (T1, TV1), 4), ((T1, TV1), (T1, TV0), 5)):
    f = fr(a, b, TT, y0=30.0, seed=sd)
    if sd != 5: [f.win(f.L / 2 + d, 0.7, y, y + 2.2, panes=(1, 2), frame=LIME2, depth=0.5, tone=0x3a4048, curtain=False) for d, y in ((0, 44.0), (-3.4, 53.0), (3.4, 53.0))]; f.string(0, f.L, 40.0, LIME2, 0.3, 0.16)
    end(f, 'lr')
# the aisles, a bay longer than the nave: windows between buttresses, their lean-to roofs
BAY = [-29.4, -22.0, -14.6, -7.2, 0.2, 7.6]; MID = [(a + b) / 2 for a, b in zip(BAY, BAY[1:])]
f = fr((7.6, -20.8), (-31.4, -20.8), 31.0, seed=6); [tall(f, 7.6 - u, 2.5, 20.6, 28.4) for u in MID]; f.cornice(0, f.L, 30.5, LIME2, 0.5, 0.3); end(f)
for u in BAY[1:-1]: buttress(u - 0.75, u + 0.75, -22.1, -20.7, 27.6, (0, -1))
for a, b in ((-32.4, -18.8), (-7.0, 6.0)):
    f = fr((a, 14.6), (b, 14.6), 30.6, seed=7); [tall(f, u - a, 2.5, 20.6, 28.0) for u in MID if a + 2 < u < b - 2]; f.cornice(0, f.L, 30.1, LIME2, 0.5, 0.3); end(f)
for u in (-31.6, -25.6, 0.2): buttress(u - 0.75, u + 0.75, 14.5, 15.9, 27.0, (0, 1))
f = fr((-31.4, -20.8), (-31.4, -12.0), [(0, 31.0), (8.8, 38.9)], seed=8); tall(f, 4.4, 1.8, 20.6, 28.0, 2); end(f); f = fr((-32.4, 4.0), (-32.4, 14.6), [(0, 38.9), (10.6, 30.6)], seed=9); tall(f, 5.6, 1.8, 20.6, 28.0, 2); end(f)
# the high nave over them: a row of windows, its east gable with steps
f = fr((7.6, -10.8), (-22.0, -10.8), 46.0, y0=39.0, seed=10); [tall(f, 7.6 - u, 2.0, 40.6, 44.8, 2) for u in MID[1:]]; f.cornice(0, f.L, 45.5, LIME2, 0.5, 0.3); end(f)
f = fr((-22.0, 4.6), (7.6, 4.6), 45.4, y0=37.0, seed=11); [tall(f, u + 22.0, 2.0, 39.4, 44.2, 2) for u in MID[1:]]; f.cornice(0, f.L, 44.9, LIME2, 0.5, 0.3); end(f)
RV = -3.5                                                                  # (the nave's ridge)
f = fr((8.0, 4.8), (8.0, -11.0), [(0, 46.2), (8.3, 56.4), (15.8, 47.0)], y0=30.0, seed=12); [f.win(8.3 + d, 1.0, 49.0, 51.6, panes=(1, 2), head='point', rise=0.8, frame=LIME2, depth=0.3, tone=0x3a4048, curtain=False) for d in (-1.6, 1.6)]; f.copings(LIME2, 0.4, 0.25, -0.5); end(f, 'lr')
f = fr((7.5, -11.0), (7.5, 4.8), [(0, 47.0), (7.5, 56.4), (15.8, 46.2)], y0=44.0, seed=13); f.done((), '', cap=False)
s.box('plaster', 7.3, 8.3, RV - 0.5, RV + 0.5, 56.2, 58.2, LIME, 'b')
# the choir: tall windows on seven sides, a buttress at each corner
P_ = [(22.0, 8.6), (28.6, 4.4), (31.3, -1.6), (31.3, -7.2), (27.4, -11.5), (21.0, -14.4), (8.0, -14.4)]
for i, (a, b) in enumerate(zip(P_, P_[1:])):
    f = fr(a, b, 32.4, seed=20 + i)
    for x in ((f.L / 2,) if i < 5 else (3.4, 9.6)): tall(f, x, 2.7 if i < 5 else 2.5, 20.8 if i < 5 else 25.6, 30.4, 3)
    f.cornice(0, f.L, 31.9, LIME2, 0.5, 0.3); end(f, 'lr')
f = fr((6.0, 8.2), (22.0, 8.6), 33.4, y0=30.0, seed=27); end(f)
for (a, b), c in zip(zip(P_, P_[1:]), P_[2:]):
    if b == P_[-1]: break
    n = np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b) + np.array((c[1] - b[1], b[0] - c[0])) / math.dist(b, c); n = -n / np.linalg.norm(n) if n @ np.array((b[0] - 18, b[1] + 3)) < 0 else n / np.linalg.norm(n)
    t = (-n[1], n[0]); q = [(b[0] + n[0] * o + t[0] * w, b[1] + n[1] * o + t[1] * w) for o, w in ((-0.4, -0.6), (1.5, -0.6), (1.5, 0.6), (-0.4, 0.6))]
    for y0, y1, z in ((G, 28.6, 0),): s.face('metal', [(*q[0], 30.2), (*q[1], 28.6), (*q[2], 28.6), (*q[3], 30.2)], ROOF2, (n[0], n[1], 1.2)); [s.face('plaster', [(*p, G), (*r, G), (*r, h1), (*p, h0)], LIME, (*o_, 0)) for p, r, h0, h1, o_ in ((q[0], q[1], 30.2, 28.6, (-t[0], -t[1])), (q[1], q[2], 28.6, 28.6, tuple(n)), (q[2], q[3], 28.6, 30.2, t))]
    H.posts.append([round(float(w), 3) for w in (b[0] + n[0] * 0.75, b[1] + n[1] * 0.75, 0.75, 0.6, 28.0, n[0], n[1])])
# the sacristy, the chapel, the porch
f = fr((20.6, -20.8), (7.6, -20.8), 22.2, seed=30); [f.win(x, 1.0, 18.6, 20.6, panes=(2, 2), head='seg', rise=0.2, frame=LIME2, depth=0.35, curtain=False) for x in (3.2, 6.5, 9.8)]; end(f); f = fr((20.6, -14.4), (20.6, -20.8), [(0, 25.0), (6.4, 22.2)], seed=31); end(f)
CP = [(6.0, 20.8), (17.2, 20.8), (22.0, 14.5), (22.0, 8.6)]
for i, (a, b) in enumerate(zip(CP, CP[1:])):
    f = fr(a, b, 32.6, seed=33 + i); [tall(f, x, 2.5, 20.0, 29.6, 3) for x in ((3.0, 8.0) if i == 0 else (f.L / 2,))]; f.cornice(0, f.L, 32.1, LIME2, 0.5, 0.3); end(f, 'lr')
for a, b in ((5.4, 6.6), (11.0, 12.2), (16.6, 17.8)): buttress(a, b, 20.7, 22.0, 28.0, (0, 1))
for a, b, tops, y0 in ((8.2, 14.6, [(0, 34.5), (5.8, 43.8), (6.4, 42.8)], 30.0), (14.6, 20.8, [(0, 42.8), (6.2, 32.6)], G)): f = fr((6.0, a), (6.0, b), tops, y0=y0, seed=37); f.copings(LIME2, 0.35, 0.2, -0.4); end(f, 'r' if a > 9 else 'l')      # (under the roofs the aisle goes on through here)
f = fr((-18.8, 23.2), (-7.0, 23.2), [(0, 30.6), (5.9, 38.6), (11.8, 30.6)], seed=40); portal_(f, DU + 18.8, DW, F + 5.2, 2.8); tall(f, 5.9, 2.2, 25.4, 30.6, 2); f.copings(LIME2, 0.35, 0.2, -0.4); end(f, 'lr')
f = fr((-18.8, 14.6), (-18.8, 23.2), 30.6, seed=41); tall(f, 4.8, 1.8, 20.6, 27.0, 2); f.cornice(0, f.L, 30.1, LIME2, 0.5, 0.3); end(f); f = fr((-7.0, 23.2), (-7.0, 14.6), 30.6, seed=42); tall(f, 3.8, 1.8, 20.6, 27.0, 2); f.cornice(0, f.L, 30.1, LIME2, 0.5, 0.3); end(f)
# the roofs: a car that lands on one stands on the same plane
def plane(p, col=ROOF, drive=True):
    a, b, c = (np.array(q, float) for q in p[:3]); n = np.cross(b - a, c - a); n = n if n[2] > 0 else -n; s.face('metal', [tuple(q) for q in p], col, tuple(n)); g = lambda u, v: float(a[2] - (n[0] * (u - a[0]) + n[1] * (v - a[1])) / n[2])
    if drive: H.roofs.append(dict(p=[tuple(q[:2]) for q in p], y=g))
for g, v, y in ((-1, -11.4, 45.4), (1, 5.2, 44.7)): plane([(-22.0, v, y), (7.6, v, y), (7.6, RV, 55.4), (-22.0, RV, 55.4)])
plane([(-31.6, -21.3, 30.6), (7.6, -21.3, 30.6), (7.6, -10.8, 40.0), (-31.6, -10.8, 40.0)]); plane([(-32.6, 15.1, 30.2), (-11.5, 15.1, 30.2), (-11.5, 4.4, 38.6), (-32.6, 4.4, 38.6)], RED); plane([(-11.5, 15.1, 30.2), (7.0, 15.1, 30.2), (7.0, 4.4, 38.6), (-11.5, 4.4, 38.6)])
AP = (19.4, -3.1, 47.6); W0 = (8.0, -3.1, 47.6); EV = [(8.0, 9.0, 32.0), (22.3, 9.0, 32.0), (29.0, 4.7, 32.0), (31.8, -1.5, 32.0), (31.8, -7.4, 32.0), (27.7, -11.9, 32.0), (21.1, -14.9, 32.0), (8.0, -14.9, 32.0)]
plane([EV[0], EV[1], AP, W0]); plane([EV[6], EV[7], W0, AP]); [plane([a, b, AP]) for a, b in zip(EV[1:6], EV[2:7])]
for v, y in ((21.3, 32.2), (7.4, 33.0)): plane([(5.8, v, y), (17.4 if v > 9 else 22.4, v, y), (15.4, 14.0, 43.4), (5.8, 14.0, 43.4)], ROOF2)
plane([(17.4, 21.3, 32.2), (22.5, 14.6, 32.2), (15.4, 14.0, 43.4)], RED); plane([(22.5, 14.6, 32.2), (22.4, 7.4, 33.0), (15.4, 14.0, 43.4)], RED)
for u, w in ((-19.2, -1), (-6.6, 1)): plane([(u, 23.4, 30.2), (DU, 23.4, 38.3), (DU, 4.6, 38.3), (u, 14.0, 30.2)])
plane([(7.6, -21.2, 21.8), (21.0, -21.2, 21.8), (21.0, -14.3, 25.4), (7.6, -14.3, 25.4)], ROOF2)
H.roofs.append(dict(p=[(T0 - 0.3, TV0 - 0.3), (T1 + 0.3, TV0 - 0.3), (T1 + 0.3, TV1 + 0.3), (T0 - 0.3, TV1 + 0.3)], y=72.8))
# the steps before the doors, felt as slopes
for d in (west, south):
    l, w, far = d['line'], DW / 2 + 0.5, d['far']; y = lambda t, d=d: F + (d['g'] - F) * t / d['far']; n = max(2, round(far / 0.7)); m = d['s']
    for i in range(n): a, b = far * i / n, far * (i + 1) / n; s.face('stone', [l.P(m - w, a, y(a)), l.P(m + w, a, y(a)), l.P(m + w, b, y(b)), l.P(m - w, b, y(b))], dim(0xa8a196, 0.94 + 0.09 * (i % 2)), (0, 0, 1))
    for g in (-1, 1): a, b = sorted((m + g * w, m + g * (w + 0.45))); l.block(s, 'stone', a, b, 0, far * 0.55, G, F + 0.5, STONE, 'b'); post(*l.p((a + b) / 2, far * 0.28), 0.25, far * 0.28, F + 0.5, l.d)

# ================================================================ inside, by some fifty photographs that anybody may look at (Wikimedia Commons)
import oleviart as pic                                                     # noqa: E402
import naves as nv                                                         # noqa: E402
Z = pic.R; art('oleviste'); k = kit('in'); parts.hold(0.12)
CREAM, WH, WH2, RIB, RIBC, SLAB, PLANK, CARPET, OAK_, OAKD, IRON, GILT, STONE_, MAHOG = 0xf3eee2, 0xf6f5f1, 0xe9e4d8, 0x8f6256, 0xe6dfd0, 0xa8a196, 0x6b3a29, 0x3f4047, 0x854d30, 0x4c2d1e, 0x342c27, 0xc49a4c, 0xa39f96, 0x7a4029
N0, N1 = -9.4, 2.8                                                         # (the nave from pillar to pillar)
AN, AS_ = -19.7, 13.5                                                      # (the aisles' outer walls inside)
A0, NW, NE_, LOW = -30.2, -21.0, 7.6, F + 3.3                              # (LOW: the walls are whiter up to here)
CW, DOORW = 3.3, 4.6                                                       # (half the chancel arch; the doorway from the tower)
stone = lambda i, j: dim(mixed(SLAB, 0x9c9ca6, 0.5 * ((i * 7 + j * 11) % 4) / 3), 0.94 + 0.03 * ((i * 5 + j * 3) % 4))
IC = [(9.2, -13.1), (20.7, -13.1), (26.7, -10.4), (30.0, -6.7), (30.0, -2.0), (27.7, 3.4), (21.7, 7.3), (9.2, 7.3)]
MC = [(8.7, 8.4), (20.8, 8.4), (20.8, 14.1), (16.6, 19.6), (8.7, 19.6)]    # (the Lady chapel)
CA, CB = (11.4, 17.0), (9.2, 13.3)                                         # (its two arches: to the choir, to the south aisle)
naves_ = unary_union([R(A0, AN, NE_, -12.1), R(A0, 4.1, NE_, AS_), R(NW, -12.2, NE_, 4.2)])
hall(R(-36.9, VA - 2.4, NW, VA + 2.4).union(R(-33.8, -8.7, -25.2, 1.9)), 'lit slabs', stone, None, 1.7, cy=29.0, name='tower'); hall(R(-17.5, AS_, -8.3, 23.1), 'lit slabs', stone, None, 1.7, cy=29.0, name='porch')
hall(R(NE_, VA - CW, 9.2, VA + CW).union(Polygon(IC)), 'lit render', CARPET, None, 1.9, cy=31.0, name='choir'); hall(Polygon(MC).union(R(CA[0], 7.2, CA[1], 8.5)).union(R(NE_, CB[0], 8.8, CB[1])), 'lit slabs', stone, None, 1.7, cy=30.0, name='chapel')
hall(naves_, 'lit boards', PLANK, None, 1.9, cy=44.0, name='nave')
def bay(u0, u1, v0, v1, y0, rise, col=CREAM, n=6, mask=None, rib=RIB, star=True, w=0.2):
    """A vault over a bay, its ribs along the diagonals and, for a star, from the middle of each side to them; only over `mask`."""
    f = lambda t: math.sqrt(max(0.0, 1 - abs(2 * t - 1) ** 1.7)); z = lambda a, b: y0 + rise * max(f(a), f(b)); p = lambda a, b: (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, z(a, b)); g_ = [0.5 - 0.5 * math.cos(math.pi * i / n) for i in range(n + 1)]; ok = lambda q: mask is None or mask.intersects(Polygon([x[:2] for x in q]).buffer(0))
    for i in range(n):
        for j in range(n):
            a, b, c, d = g_[i], g_[i + 1], g_[j], g_[j + 1]; m = ((a + b) / 2, (c + d) / 2); e = 0.02; nr = ((z(m[0] + e, m[1]) - z(m[0] - e, m[1])) / (2 * e * (u1 - u0)), (z(m[0], m[1] + e) - z(m[0], m[1] - e)) / (2 * e * (v1 - v0)), -1); q = [p(a, c), p(b, c), p(b, d), p(a, d)]
            if ok(q): [k.face('lit render', [q[x] for x in t], col, nr) for t in ([(0, 1, 2), (0, 2, 3)] if (m[0] - 0.5) * (m[1] - 0.5) > 0 else [(0, 1, 3), (1, 2, 3)])]
    L_ = [[(t, t) for t in g_], [(t, 1 - t) for t in g_]]
    if star: L_ += [[(0.5, 0.0), (0.27, 0.27)], [(0.5, 0.0), (0.73, 0.27)], [(0.5, 1.0), (0.27, 0.73)], [(0.5, 1.0), (0.73, 0.73)], [(0.0, 0.5), (0.27, 0.27)], [(0.0, 0.5), (0.27, 0.73)], [(1.0, 0.5), (0.73, 0.27)], [(1.0, 0.5), (0.73, 0.73)]]
    for L in L_:
        q = [(*p(*t)[:2], p(*t)[2] - 0.07) for t in L]
        for a, b in zip(q, q[1:]):
            if mask is None or mask.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): k.bar('lit render', a, b, w, w, rib, 'az')
    c = p(0.5, 0.5)
    if mask is None or mask.contains(Point(c[:2])): k.lathe('lit render', c[0], c[1], [(0.0, c[2] - 0.3), (0.2, c[2] - 0.26), (0.26, c[2] - 0.06)], rib, 8, cap=False)
def stone_(l, x, y0, y1, o0, o1, col): k.face('lit render', [l.P(x, o0, y0), l.P(x, o1, y0), l.P(x, o1, y1), l.P(x, o0, y1)], col[0], tuple(c * col[1] for c in l.E))
def rim(l, x, w, top, rise, o0, o1, col=CREAM, foot=False, y0=F):
    """The depth of an arch from o0 to o1: its sides white below as the walls are, its head."""
    q = head(x, w, y0, top, rise); sp = top - rise; edge(k, l, q[1:-1], o0, o1, 'lit render', col, 1.4); lo = max(y0, min(LOW, sp))
    for a, g in ((x - w / 2, 1), (x + w / 2, -1)):
        [stone_(l, a, p, r, o0, o1, (c, g)) for p, r, c in ((y0, lo, WH), (lo, sp, col)) if r - p > 0.05]
    if foot: k.face('lit render', [l.P(x - w / 2, o0, y0), l.P(x + w / 2, o0, y0), l.P(x + w / 2, o1, y0), l.P(x - w / 2, o1, y0)], WH2, (0, 0, 1))
    return Polygon(q)
def walled(l, y0, y1, holes, solid=True, top=60.0, size=2.4, gaps=(), col=CREAM):
    """A limewashed wall, whiter as high as a hand with a brush gets, its openings cut out; gaps [(from, to, a head's height)]: what of it a car drives through."""
    cut_ = unary_union(holes) if holes else Polygon()
    for a, b, c in ((y0, LOW, WH), (LOW, y1, col)) if y0 < LOW - 0.5 else ((y0, y1, col),): plate(k, l, rect(0, l.L, a, b).difference(cut_), 'lit render', c, size)
    x = 0.0
    for a, b, h in [*sorted(gaps), (l.L, l.L, 0)]:
        if a - x > 0.05:
            if y0 < F + 1: l.block(k, 'lit render', x, a, 0, 0.05, F, F + 0.3, 0xc9c4b8, 'azbi')
            if solid: both(l.p(x), l.p(a), l.n, top)
        if b > a and solid: both(l.p(a), l.p(b), l.n, top, h - 1.2)
        x = b
def win(l, x, w, y0, y1, n=3, power=9.0, r=None, deep=0.6):
    """A leaded window deep in its wall, daylight behind it; returns what it takes out of the wall."""
    q = head(x, w, y0, y1, w * 0.85); r = r or Z['win' if n == 3 else 'win2' if n == 1 else 'winm']; edge(k, l, q[1:-1], -deep, 0, 'lit render', WH2, 1.4); e = y1 - w * 0.85
    for a, g in ((x - w / 2, 1), (x + w / 2, -1)): stone_(l, a, y0, e, -deep, 0, (WH2, g))
    k.face('lit render', [l.P(x - w / 2, -deep, y0 + 0.25), l.P(x + w / 2, -deep, y0 + 0.25), l.P(x + w / 2, 0, y0), l.P(x - w / 2, 0, y0)], WH2, (l.N[0], l.N[1], 1.0))
    sh = lambda s, y: (0.5 + (s - x) / w * (1 if l.r else -1), (y - y0) / (y1 - y0)); m = max(2, round((e - y0) / 1.6)); f = lambda a, y: l.P(a, -deep + 0.02, y); uv = lambda a, y: ((r[0] + r[2] * sh(a, y)[0]) / 1024, (r[1] + r[3] * (1 - sh(a, y)[1])) / 1024)
    for i in range(m): p = [(x - w / 2, y0 + (e - y0) * i / m), (x + w / 2, y0 + (e - y0) * i / m), (x + w / 2, y0 + (e - y0) * (i + 1) / m), (x - w / 2, y0 + (e - y0) * (i + 1) / m)]; k.face(PART[0], [f(*c) for c in p], parts.PAINT, l.N, True, uv=[uv(*c) for c in p])
    for a, b in zip(q[1:-1], q[2:-1]): p = [(x, e), a, b]; k.face(PART[0], [f(*c) for c in p], parts.PAINT, l.N, True, uv=[uv(*c) for c in p])
    c = max(1, round((y1 - y0) / 2.6)); [H.lamps.append((*l.p(x, 0.35), y0 + (y1 - y0) * (i + 0.5) / c, power / c * 1.6)) for i in range(c)]
    return Polygon(q)
def moulding(l, x, w, top, rise, y0=F, wide=0.34, o=0.06, col=WH2):
    """A flat band round an arch."""
    plate(k, l, Polygon(head(x, w + 2 * wide, y0, top + wide * 1.1, rise + wide * 0.5)).difference(Polygon(head(x, w, y0, top, rise))), 'lit render', col, 1.7, o)
def niche(l, x, w, y0, top, rise, deep=0.4, col=WH2):
    """A blind arch; returns what it takes out of the wall."""
    q = head(x, w, y0, top, rise); edge(k, l, q[1:-1], -deep, 0, 'lit render', col, 1.4); [stone_(l, a, y0, top - rise, -deep, 0, (col, g)) for a, g in ((x - w / 2, 1), (x + w / 2, -1))]; plate(k, l, Polygon(q), 'lit render', col, 2.2, -deep); return Polygon(q)
def bracket(l, s, y, o=0.0, power=2.2):
    """A wrought iron arm on a wall with two candle lamps on it."""
    l.block(k, 'lit metal', s - 0.05, s + 0.05, o, o + 0.03, y - 0.45, y + 0.12, IRON, 'i'); k.bar('lit metal', l.P(s, o + 0.03, y), l.P(s, o + 0.95, y), 0.035, 0.035, IRON, 'z'); k.tube('lit metal', [l.P(s, o + 0.03, y - 0.42), l.P(s, o + 0.3, y - 0.34), l.P(s, o + 0.55, y - 0.12), l.P(s, o + 0.8, y)], 0.018, IRON, 4)
    k.bar('lit metal', l.P(s - 0.3, o + 0.95, y), l.P(s + 0.3, o + 0.95, y), 0.03, 0.03, IRON, '')
    for g in (-0.28, 0.28): c = l.p(s + g, o + 0.95); k.lathe('lit metal', *c, [(0.03, y), (0.075, y + 0.04), (0.03, y + 0.05)], IRON, 6); k.lathe('lamp', *c, [(0.022, y + 0.05), (0.022, y + 0.22), (0.032, y + 0.27), (0.0, y + 0.34)], 0xffe2b0, 6, cap=False)
    H.lamps.append((*l.p(s, o + 0.95), y + 0.4, power))
def crown_(u, v, y, r, top, n=12, tiers=2, power=1.0): nv.lustre(k, u, v, y, r, top, n, 0x75592f, power, tiers, 0.62 if r > 1 else 0.4, 1.7 if r > 1 else 0.9, 0.24)
def impost(u0, u1, v0, v1, y): k.box('lit render', u0 - 0.07, u1 + 0.07, v0 - 0.07, v1 + 0.07, y, y + 0.2, WH2, 't'); k.box('lit render', u0 - 0.15, u1 + 0.15, v0 - 0.15, v1 + 0.15, y + 0.2, y + 0.42, WH2)

# ---- the tower's ground floor: thick walls, the great doorway, the doorway to the nave
TW = Line((-33.8, -8.7), (-33.8, 1.9), (1, 0)); m = VA - 0.2 + 8.7; walled(TW, F, 29, [rim(TW, m, DW, F + 5.4, 2.9, -3.1, 0, WH2)], gaps=[(m - DW / 2, m + DW / 2, F + 5.4)]); jambs(TW, m - DW / 2, m + DW / 2, -3.1, 0, 50)
for g in (-1, 1): leaf_open(k, Line((-36.9, VA - 9), (-36.9, VA + 9), (-1, 0)), 9.2 + g * 2.2 if g < 0 else 8.8 + g * 2.2, 2.1, F + 0.02, F + 3.4, OAK_, 'lit wood')
TE = Line((-25.2, 1.9), (-25.2, -8.7), (-1, 0)); m = 1.9 - VA; D2 = DOORW / 2; walled(TE, F, 29, [rim(TE, m, DOORW, F + 5.0, 2.5, -4.2, 0, WH2)], gaps=[(m - D2, m + D2, F + 5)]); moulding(TE, m, DOORW, F + 5.0, 2.5, col=STONE_)
for v, g in ((-8.7, 1), (1.9, -1)): l = Line((-33.8, v), (-25.2, v), (0, g)); walled(l, F, 29, [niche(l, 4.3, 4.6, F + 1.2, 25.0, 3.4)]); paint(l, 3.6, 5.0, F + 2.2, F + 4.18, Z['epi' if g > 0 else 'epi2'], -0.35)
bay(-33.8, -25.2, -8.7, 1.9, 23.4, 5.2, col=WH2, rib=WH2); crown_(-29.5, VA, 21.6, 0.95, 28.4, 10, 1, 1.1)
for v in (-7.6, 0.8): bench(k, -28.6, v, (1, 0), 3.0, OAK_)
jambs(Line((-21.0, 1.9), (-21.0, -8.7), (-1, 0)), m - D2, m + D2, -0.0, 4.2, 50)

# ---- the nave: heavy pillars, pointed arches, small windows under the vault, thin brown ribs 28 m up
w_ = Line((NW, N0), (NW, N1), (1, 0)); m = VA - N0; walled(w_, F, 45, [Polygon(head(m, DOORW, F, F + 5.0, 2.5)), niche(w_, m, 7.8, 27.2, 42.4, 6.2)], gaps=[(m - D2, m + D2, F + 5)]); moulding(w_, m, DOORW, F + 5.0, 2.5, col=STONE_)
for g in (-1, 1): l = Line((-24.6, VA + g * D2), (NW, VA + g * D2), (0, -g)); paint(l, 1.1, 3.2, F + 0.04, F + 3.1, Z['door'], 0.06); l.block(k, 'lit wood', 1.08, 3.22, 0, 0.05, F + 0.02, F + 3.12, OAKD)      # (its oak leaves stand open against the thick wall)
e_ = Line((NE_, N1), (NE_, N0), (-1, 0)); m = N1 - VA; TA = 29.4; walled(e_, F, 45, [rim(e_, m, 2 * CW, TA, 5.6, -1.7, 0), niche(e_, m, 5.4, 32.6, 42.2, 5.0, 0.3)], gaps=[(m - CW, m + CW, TA)]); jambs(e_, m - CW, m + CW, -1.7, 0, 50); moulding(e_, m, 2 * CW, TA, 5.6, 22.0, 0.3, 0.05, CREAM)
B4 = BAY[1:]
for v, g, u_ in ((N0, 1, -12.1), (N1, -1, 4.1)):
    l = Line((NW, v), (NE_, v), (0, g)); b = Line((NW, u_), (NE_, u_), (0, -g)); H_ = []; hb = []; d_ = abs(u_ - v)
    for i, (a, c) in enumerate(zip(B4, B4[1:])):
        a, c = max(a + 1.05, NW + 0.6), min(c - 1.05, NE_ - 0.4); x, w = (a + c) / 2 - NW, c - a; q = rim(l, x, w, 27.4, 4.6, -d_, 0); H_ += [q, win(l, MID[i + 1] - NW, 1.5, 39.2, 43.2, 1, 15)]; hb.append(q); moulding(l, x, w, 27.4, 4.6, 22.8, 0.26, 0.05, CREAM)
        [post(NW + x + e * (w / 2 + 0.05), (v + u_) / 2, 0.06, d_ / 2, 45) for e in (-1, 1)]
    walled(l, F, 45, H_, solid=False, size=2.6); walled(b, F, 29.5, hb, solid=False)
    for u in B4[1:-1]: post(u, (v + u_) / 2, 1.05, d_ / 2, 45); impost(u - 1.05, u + 1.05, min(v, u_), max(v, u_), 22.5); bracket(l, u - NW, F + 2.75); [k.lathe('lit render', u, v + g * 0.1, [(0.0, 34.6), (0.12, 34.9), (0.34, 35.5), (0.4, 35.8)], WH2, 8, cap=False)]
for a, b in zip(B4, B4[1:]): bay(max(a, NW), b, N0, N1, 35.6, 8.4, n=7, w=0.15)
crown_(-11.0, VA, F + 6.4, 1.75, 43.4, 14, 2, 1.8); crown_(-0.4, VA, F + 6.9, 1.6, 43.4, 12, 2, 1.7)

# ---- the aisles, a bay longer beside the tower
for v0, v1, g in ((-12.1, AN, 1), (4.1, AS_, -1)):
    l = Line((A0, v1), (NE_, v1), (0, g)); H_, gap = [], []
    for i, u in enumerate(MID):
        if g < 0 and i in (1, 2): continue
        H_.append(win(l, u - A0, 2.4, 20.8, 27.8, 3, 17))
    if g < 0: x = DU - A0; H_.append(rim(l, x, 6.0, 25.4, 4.2, -1.1, 0)); gap = [(x - 3.0, x + 3.0, 25)]; jambs(l, x - 3, x + 3, -1.1, 0, 50)
    walled(l, F, 29.5, H_, gaps=gap); t = Line((A0, v0), (NW, v0), (0, -g)); walled(t, F, 29.5, []); a = Line((A0, v0), (A0, v1), (1, 0)); walled(a, F, 29.5, [win(a, a.L / 2, 1.7, 20.8, 27.4, 2, 9)]); a = Line((NE_, v0), (NE_, v1), (-1, 0))
    if g > 0: walled(a, F, 29.5, [niche(a, a.L / 2, 4.4, F + 1.0, 25.4, 3.6)])
    else: x = (CB[0] + CB[1]) / 2 - v0; w = CB[1] - CB[0]; walled(a, F, 29.5, [rim(a, x, w, F + 6.6, 3.0, -1.1, 0)], gaps=[(x - w / 2, x + w / 2, F + 6.4)]); jambs(a, x - w / 2, x + w / 2, -1.1, 0, 40); moulding(a, x, w, F + 6.6, 3.0, wide=0.42, col=0x8d867b)      # (the Lady chapel's doorway: grey stone)
    for a, b in zip(BAY, BAY[1:]): bay(max(a, A0), b, min(v0, v1), max(v0, v1), 22.6, 5.6, star=False, rib=RIBC, w=0.2)
    for u in BAY[1:-1]: l.block(k, 'lit render', u - A0 - 0.5, u - A0 + 0.5, 0, 0.42, F, LOW, WH, 'bi'); l.block(k, 'lit render', u - A0 - 0.5, u - A0 + 0.5, 0, 0.42, LOW, 22.8, CREAM, 'bi'); post(u, v1 + g * 0.21, 0.5, 0.21, 40)
    for u in MID[1:]: crown_(u, (v0 + v1) / 2, F + 5.4, 0.72, 28.0, 7, 1, 0.8)
    for i, u in enumerate(MID):                                             # (along its wall: a bench, a marble tablet over some)
        if g > 0 or i not in (1, 2, 4): l.block(k, 'lit wood', u - A0 - 2.4, u - A0 + 2.4, 0.12, 0.5, F + 0.4, F + 0.47, OAK_, 'bi'); l.block(k, 'lit wood', u - A0 - 2.4, u - A0 + 2.4, 0.04, 0.12, F + 0.1, F + 1.0, OAK_, 'i'); post(u, v1 + g * 0.26, 2.4, 0.26, F + 1)
t = Line((-24.6, -12.1), (-24.6 + 3.0, -12.1), (0, -1)); paint(t, 0.4, 1.7, F + 1.8, F + 3.64, Z['epi'], 0.05); t = Line((-28.6, -12.1), (-25.6, -12.1), (0, -1)); paint(t, 0.4, 1.7, F + 1.8, F + 3.53, Z['epi2'], 0.05)
# ---- the south porch
for u, g in ((-17.5, 1), (-8.3, -1)): l = Line((u, 14.6), (u, 22.1), (g, 0)); walled(l, F, 29, [win(l, 3.8, 1.7, 20.8, 26.4, 2, 14)])
l = Line((-17.5, 22.1), (-8.3, 22.1), (0, -1)); x = DU + 17.5; walled(l, F, 29, [rim(l, x, DW, F + 5.2, 2.8, -1.0, 0, WH2)], gaps=[(x - DW / 2, x + DW / 2, F + 5.2)]); l = Line((-17.5, 14.6), (-8.3, 14.6), (0, 1)); walled(l, F, 29, [Polygon(head(x, 6.0, F, 25.4, 4.2))], solid=False)
for g in (-1, 1): leaf_open(k, Line((-18.8, 23.1), (-7.0, 23.1), (0, 1)), DU + 18.8 + g * 2.15, 2.1, F + 0.02, F + 3.4, OAK_, 'lit wood')
bay(-17.5, -8.3, 14.6, 22.1, 22.8, 5.6, rib=RIBC); crown_(DU, 18.4, F + 5.0, 0.8, 28.2, 8, 1, 0.9)

# ---- the choir: a hall on slender pillars, seven sides of tall leaded windows, a carpet as dark as slate
cw = Line((9.2, -13.1), (9.2, 7.3), (1, 0)); walled(cw, F, 32, [Polygon(head(VA + 13.1, 2 * CW, F, TA, 5.6))], gaps=[(VA + 13.1 - CW, VA + 13.1 + CW, TA)]); moulding(cw, VA + 13.1, 2 * CW, TA, 5.6, 22.0, 0.3, 0.05, CREAM)
for i, (a, b) in enumerate(zip(IC, IC[1:])):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = Line(a, b, (19 - m[0], -3 - m[1])); gap = ()
    W_ = [win(l, l.L / 2, 2.5, 20.8, 30.0, 3, 24)] if 0 < i < 6 else [win(l, x, 2.2, 25.6, 30.0, 2, 14) for x in (3.4, 8.6)] if i == 0 else []
    if i == 6: x, w = 21.7 - (CA[0] + CA[1]) / 2, CA[1] - CA[0]; W_ = [rim(l, x, w, F + 7.2, 3.6, -1.1, 0)]; gap = [(x - w / 2, x + w / 2, F + 7)]; jambs(l, x - w / 2, x + w / 2, -1.1, 0, 40); moulding(l, x, w, F + 7.2, 3.6, wide=0.42, col=0x8d867b)
    walled(l, F, 32, W_, gaps=gap)
MK = Polygon(IC); PV = (-6.6, 0.4)
for u0, u1 in ((9.2, 14.8), (14.8, 21.0), (21.0, 30.4)):
    for v0, v1 in ((-13.1, PV[0]), PV, (PV[1], 7.3)): bay(u0, u1, v0, v1, 23.4, 7.8, mask=MK, star=v0 == PV[0], n=6, rib=RIBC, w=0.16)
for u in (14.8, 21.0):
    for v in PV: k.lathe('lit render', u, v, [(0.75, F), (0.75, F + 0.5), (0.55, F + 0.7), (0.54, LOW)], WH, 8, cap=False); k.lathe('lit render', u, v, [(0.54, LOW), (0.52, 22.6), (0.72, 23.0), (0.85, 23.5)], CREAM, 8, cap=False); post(u, v, 0.6, 0.6, 45)
crown_(12.0, VA + 0.2, F + 6.2, 1.25, 31, 12, 2, 1.3); crown_(18.0, VA + 0.2, F + 6.6, 1.1, 31, 10, 2, 1.2)
[H.lamps.append((u, v, 22, 5)) for u, v in ((18, 4.2), (18, -10.2), (25.0, -3.1))]
for u, v in ((12.4, -12.3), (16.4, -12.3)): l = Line((u - 1.6, v), (u + 1.6, v), (0, 1)); [l.block(k, 'lit wood', x - 0.24, x + 0.24, 0, 0.46, F + 0.42, F + 0.47, 0x3a2c24, 'bi') or l.block(k, 'lit wood', x - 0.24, x + 0.24, -0.05, 0.0, F + 0.05, F + 1.0, 0x3a2c24, '') for x in np.arange(0.3, 3.2, 0.62)]; post(u, v + 0.2, 1.6, 0.3, F + 1)

# ---- the altar: a red ring on the carpet, a round rail of dark oak, two steps, the table with its candles, a stone portal round the great painting
AC = (28.6, VA + 0.2); RR = 3.3; arc = lambda r, n=11, w=1.62: [(AC[0] - r * math.cos(t), AC[1] + r * math.sin(t)) for t in np.linspace(-w, w, n)]
for y, r0, r1, c in ((F + 0.1, 0.0, RR + 0.55, 0x8a1f2c), (F + 0.24, 0.0, RR - 0.9, 0x6f1a26)):
    P = arc(r1, 13); [k.face('lit render', [(*AC, y), (*a, y), (*b, y)], c, (0, 0, 1)) for a, b in zip(P, P[1:])]; [k.face('lit render', [(*a, y - 0.12), (*b, y - 0.12), (*b, y), (*a, y)], dim(c, 0.8), ((a[0] + b[0]) / 2 - AC[0], (a[1] + b[1]) / 2 - AC[1], 0)) for a, b in zip(P, P[1:])]
P = arc(RR, 11, 1.5)
for i, (a, b) in enumerate(zip(P, P[1:])):
    m = ((a[0] + b[0]) / 2 - AC[0], (a[1] + b[1]) / 2 - AC[1]); l = Line(a, b, m); both(a, b, l.n, F + 1.1)
    if i in (4, 5): continue                                                # (open in its middle)
    for f in (l, Line(l.p(0, -0.06), l.p(l.L, -0.06), (-m[0], -m[1]))): paint(f, 0, f.L, F + 0.2, F + 0.86, Z['rail'], 0.0)
    l.block(k, 'lit wood', -0.02, l.L + 0.02, -0.17, 0.11, F + 0.86, F + 0.95, OAKD)
for i in (0, 1, 2, 3, 4, 6, 7, 8, 9, 10): k.box('lit wood', P[i][0] - 0.07, P[i][0] + 0.07, P[i][1] - 0.07, P[i][1] + 0.07, F + 0.1, F + 1.02, OAKD, 'b')
v0 = VA + 0.2; k.box('lit render', 27.5, 28.4, v0 - 1.35, v0 + 1.35, F + 0.24, F + 1.24, 0xf4f1ea, 'b'); k.box('lit render', 27.42, 28.48, v0 - 1.42, v0 + 1.42, F + 1.24, F + 1.3, 0xfaf8f4); post(28.2, v0, 0.9, 1.6, F + 1.4)
for d, h in ((-1.15, .5), (-0.85, .62), (-0.55, .74), (0.55, .74), (0.85, .62), (1.15, .5)): k.lathe('lit metal', 28.1, v0 + d, [(0.07, F + 1.3), (0.02, F + 1.36), (0.02, F + 1.3 + h * 0.6), (0.05, F + 1.32 + h * 0.6)], GILT, 6); k.lathe('lamp', 28.1, v0 + d, [(0.02, F + 1.32 + h * 0.6), (0.02, F + 1.3 + h), (0.032, F + 1.36 + h), (0.0, F + 1.43 + h)], 0xffe4b4, 6, cap=False)
k.box('lit metal', 28.06, 28.12, v0 - 0.03, v0 + 0.03, F + 1.3, F + 2.05, GILT); k.box('lit metal', 28.06, 28.12, v0 - 0.17, v0 + 0.17, F + 1.76, F + 1.82, GILT); H.lamps += [(27.0, v0 - 0.8, F + 1.9, 2.5), (27.0, v0 + 0.8, F + 1.9, 2.5), (26.0, v0, F + 5.0, 4.0)]
PL = Line((28.85, v0 - 3.4), (28.85, v0 + 3.4), (-1, 0)); c = 3.4; k.box('lit render', 28.87, 29.4, v0 - 2.6, v0 + 2.6, F, F + 9.6, STONE_, 'bi'); post(29.1, v0, 0.4, 3.0, F + 9)
for i in range(4): w = 3.0 + 0.36 * i; plate(k, PL, Polygon(head(c, w + 0.36, F + 1.0, F + 8.3 + 0.22 * i, 3.2 + 0.2 * i)).difference(Polygon(head(c, w, F + 0.9, F + 8.05 + 0.22 * i, 3.05 + 0.2 * i))), 'lit render', dim(STONE_, 1.06 - 0.07 * (i % 2)), 1.5, 0.05 + 0.09 * i); edge(k, PL, head(c, w + 0.0, F + 1.0, F + 8.05 + 0.22 * i, 3.05 + 0.2 * i), -0.02 + 0.09 * i, 0.05 + 0.09 * i, 'lit render', dim(STONE_, 0.8), 1.5)      # (a doorway in four steps of moulded stone, blind)
paint(PL, c - 1.36, c + 1.36, F + 1.75, F + 5.64, Z['cross'], 0.09, step=1.3)
for a, b, y, z in ((c - 1.46, c - 1.34, F + 1.65, F + 5.74), (c + 1.34, c + 1.46, F + 1.65, F + 5.74), (c - 1.46, c + 1.46, F + 1.65, F + 1.77), (c - 1.46, c + 1.46, F + 5.62, F + 5.74)): PL.block(k, 'lit metal', a, b, 0.02, 0.15, y, z, GILT, 'i')
q = head(0.5, 1.0, 0.0, 1.0, 0.98); paint_shape(PL, c, F + 5.86, 2.9, 2.1, Z['relief'], [(0.5, 0.3), *q[1:-1], q[1]], 0.08)
paint_shape(PL, c, F + 8.2, 6.0, 5.1, Z['gable'], [(0.5, 0.3), (0.0, 0.0), (1.0, 0.0), (0.5, 1.0), (0.0, 0.0)], 0.42, back=(STONE_, 0.3))
for g in (-1, 1):                                                          # (a stepped pier with a spire at each side)
    s_ = c + g * 2.7; PL.block(k, 'lit render', s_ - 0.42, s_ + 0.42, 0.0, 0.6, F, F + 5.2, STONE_, 'bi'); PL.block(k, 'lit render', s_ - 0.34, s_ + 0.34, 0.0, 0.5, F + 5.2, F + 9.0, STONE_, 'bi'); PL.block(k, 'lit render', s_ - 0.24, s_ + 0.24, 0.05, 0.42, F + 9.0, F + 11.0, STONE_, 'b'); [PL.block(k, 'lit render', s_ - r, s_ + r, 0.0, o_, y, y + 0.14, WH2, '') for r, o_, y in ((0.52, 0.72, F + 1.2), (0.5, 0.68, F + 5.1), (0.42, 0.6, F + 8.9))]
    u, v = PL.p(s_, 0.24); k.lathe('lit render', u, v, [(0.3, F + 11.0), (0.2, F + 11.5), (0.02, F + 13.2)], STONE_, 6, cap=False); [k.lathe('lit render', u, v, [(0.02, y), (0.13 - 0.02 * i, y + 0.1), (0.02, y + 0.2)], dim(STONE_, 1.1), 6) for i, y in enumerate((F + 11.7, F + 12.3, F + 12.9))]; paint(PL, s_ - 0.3, s_ + 0.3, F + 5.9, F + 8.3, Z['lion'], 0.53)
u, v = PL.p(c, 0.4); k.lathe('lit render', u, v, [(0.02, F + 13.1), (0.16, F + 13.3), (0.05, F + 13.5), (0.02, F + 14.2)], STONE_, 6)

# ---- the Lady chapel: its red-brown altar before a window, the way through to both sides
for i, (a, b) in enumerate(zip(MC, MC[1:] + MC[:1])):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = Line(a, b, (14 - m[0], 13 - m[1])); W_, gap = [], ()
    if i == 0: x, w = (CA[0] + CA[1]) / 2 - 8.7, CA[1] - CA[0]; W_ = [Polygon(head(x, w, F, F + 7.2, 3.6))]; gap = [(x - w / 2, x + w / 2, F + 7)]
    elif i == 4: x, w = 19.6 - (CB[0] + CB[1]) / 2, CB[1] - CB[0]; W_ = [Polygon(head(x, w, F, F + 6.6, 3.0))]; gap = [(x - w / 2, x + w / 2, F + 6.4)]
    else: W_ = [win(l, x, 2.4, 20.0 if i != 1 else F + 8.0, 28.6, 3 if i != 1 else 2, 18) for x in ((2.6, 6.2) if i == 3 else (l.L / 2,))]
    walled(l, F, 31, W_, gaps=gap)
bay(8.7, 20.8, 8.4, 19.6, 22.6, 7.6, mask=Polygon(MC), n=7, rib=RIBC, w=0.17)
ML = Line((20.72, 8.6), (20.72, 13.9), (-1, 0)); c = 2.65; [ML.block(k, 'lit wood', c - w, c + w, 0, o, y, z, MAHOG, 'bi') for w, o, y, z in ((1.5, 1.0, F, F + 1.1), (1.6, 1.1, F + 1.1, F + 1.2), (1.35, 0.4, F + 1.2, F + 1.9), (1.3, 0.3, F + 1.9, F + 5.3))]
paint(ML, c - 1.3, c + 1.3, F + 1.45, F + 1.82, Z['vine'], 0.43); q = head(0.5, 1.0, 0.0, 1.0, 0.2, 'round'); paint_shape(ML, c, F + 2.1, 1.75, 2.7, Z['risen'], [(0.5, 0.5), *q, q[0]], 0.37); plate(k, ML, Polygon(head(c, 2.0, F + 2.0, F + 4.96, 0.66, 'round')).difference(Polygon(head(c, 1.72, F + 2.12, F + 4.8, 0.55, 'round'))), 'lit metal', GILT, 1.4, 0.4)
paint_shape(ML, c, F + 5.2, 3.3, 2.9, Z['mgab'], [(0.5, 0.35), (0.0, 0.0), (1.0, 0.0), (0.5, 1.0), (0.0, 0.0)], 0.36, back=(MAHOG, 0.3))
for g in (-1, 1): ML.block(k, 'lit wood', c + g * 1.42 - 0.16, c + g * 1.42 + 0.16, 0.0, 0.46, F + 1.2, F + 5.6, dim(MAHOG, 0.92), 'bi'); u, v = ML.p(c + g * 1.42, 0.23); k.lathe('lit wood', u, v, [(0.2, F + 5.6), (0.12, F + 6.0), (0.02, F + 7.5)], MAHOG, 6, cap=False)
k.box('lit wood', 20.4, 20.5, ML.p(c)[1] - 0.05, ML.p(c)[1] + 0.05, F + 8.0, F + 8.8, MAHOG); k.box('lit wood', 20.4, 20.5, ML.p(c)[1] - 0.25, ML.p(c)[1] + 0.25, F + 8.4, F + 8.5, MAHOG); post(20.2, ML.p(c)[1], 0.75, 1.65, F + 5); crown_(16.4, 14.6, F + 4.6, 0.8, 29.8, 8, 1, 0.9)
for r in range(3):                                                          # (chairs before it, in the corner a car does not need)
    for i in range(4): u, v = 11.0 + i * 0.75, 16.6 + r * 0.95; k.box('lit wood', u - 0.22, u + 0.22, v - 0.22, v + 0.22, F + 0.42, F + 0.47, 0x4a2c22, 'b'); k.box('lit wood', u - 0.26, u - 0.21, v - 0.22, v + 0.22, F + 0.05, F + 0.95, 0x4a2c22, 'b')
post(12.1, 17.6, 1.4, 1.3, F + 1.0)

# ---- closed pews of dark oak both sides of the middle way, open where the porch's way crosses and before the chancel
for v0, v1 in ((N0 + 0.15, VA - 2.0), (VA + 2.0, N1 - 0.15)):
    for u0, u1 in ((-17.2, -13.5), (-8.5, 1.4)): nv.boxpews(k, u0, u1, v0, v1, (1, 0), 0.95, OAK_, 0.95)
# ---- the pulpit in the corner by the chancel arch: carved grey stone, a red cloth, a spired canopy; a white screen on the other side
pu, pv = 6.35, -8.15; k.lathe('lit render', pu, pv, [(0.62, F), (0.62, F + 0.2), (0.34, F + 0.35), (0.3, F + 1.0), (0.5, F + 1.5), (1.02, F + 1.95), (1.08, F + 2.1)], WH2, 8, cap=False); post(pu, pv, 0.62, 0.62, F + 3)
for i in range(8):
    t0, t1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8; p = lambda r, t: (pu + r * math.cos(t), pv + r * math.sin(t)); l = Line(p(0.96, t0), p(0.96, t1), (math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)))
    if l.d[0] < 0.5: paint(l, 0, l.L, F + 2.1, F + 3.15, Z['lion' if i % 2 else 'eagle'], 0.0); f = Line(p(1.06, t0), p(1.06, t1), l.d); paint(f, 0, f.L, F + 2.95, F + 3.5, Z['shade'], 0.0)
k.lathe('lit render', pu, pv, [(1.06, F + 3.5), (0.9, F + 3.52), (0.0, F + 3.52)], 0x8c1420, 8); k.box('lit render', pu - 0.5, pu - 0.1, pv - 0.3, pv + 0.3, F + 3.5, F + 3.72, 0x8c1420, 'b')
k.lathe('lit render', pu, pv, [(0.0, F + 5.3), (0.5, F + 5.25), (1.2, F + 5.75), (1.25, F + 6.1), (1.1, F + 6.12), (0.45, F + 6.3), (0.4, F + 6.9), (0.12, F + 7.5), (0.03, F + 8.2)], WH2, 8, cap=False)
for i in range(8): t = 2 * math.pi * (i + 0.5) / 8; k.lathe('lit render', pu + 1.14 * math.cos(t), pv + 1.14 * math.sin(t), [(0.07, F + 6.1), (0.06, F + 6.5), (0.0, F + 6.75)], STONE_, 5, cap=False)
k.box('lit metal', pu - 0.03, pu + 0.03, pv - 0.03, pv + 0.03, F + 8.1, F + 8.8, STONE_); k.box('lit metal', pu - 0.03, pu + 0.03, pv - 0.22, pv + 0.22, F + 8.45, F + 8.52, STONE_); k.box('lit render', 6.9, 7.6, pv - 0.5, pv + 0.5, F + 2.2, F + 3.0, WH2, ''); H.lamps.append((5.2, pv, F + 4.6, 1.6))
e_.block(k, 'lit render', 0.18, 2.74, 0.0, 0.07, F + 2.9, F + 4.85, 0x4a4b50, 'i'); e_.sheet(k, 'lit render', 0.24, 2.68, F + 2.96, F + 4.79, 0xf5f6f8, 0.11)
# ---- over the way in: a gallery of carved grey stone on two thin pillars, over it the organ, dark oak and tin
GU, GY = -18.1, F + 7.1; GL = Line((GU, N0), (GU, N1), (1, 0)); c = VA - N0; HO = [head(c, 5.0, F, F + 6.4, 2.4), head(1.72, 3.1, F, F + 6.0, 1.9), head(2 * c - 1.72, 3.1, F, F + 6.0, 1.9)]
k.box('lit render', NW, GU, N0, N1, GY - 0.12, GY, WH2, 'eiaz'); band = rect(0, GL.L, F + 3.95, GY).difference(unary_union([Polygon(h) for h in HO]))
for o, l in ((0.0, GL), (0.0, Line((GU - 0.3, N1), (GU - 0.3, N0), (-1, 0)))): plate(k, l, band, 'lit render', STONE_, 1.5, o)
for h in HO:
    edge(k, GL, h[1:-1], -0.3, 0.0, 'lit render', dim(STONE_, 0.9), 1.4); q = Polygon(h).intersection(rect(0, GL.L, F + 3.9, GY)); inner_ = q.buffer(-0.24); plate(k, GL, q.difference(inner_), 'lit render', dim(STONE_, 1.1), 1.4, 0.07)
for s_ in (5.2, 2 * c - 5.2): paint(GL, s_ - 1.45, s_ - 0.75, F + 6.2, F + 6.9, Z['cusp'], 0.05)
for g in (-1, 1):
    v = VA + g * 2.76; k.lathe('lit render', GU - 0.15, v, [(0.36, F), (0.36, F + 0.5), (0.22, F + 0.65), (0.2, F + 3.7), (0.34, F + 3.95), (0.34, F + 4.1)], STONE_, 8, cap=False); post(GU - 0.15, v, 0.27, 0.27, F + 6)
paint(GL, 0, GL.L, GY + 0.1, GY + 1.12, Z['quat'], 0.06, wm=1.55, hm=1.02); GL.block(k, 'lit render', 0, GL.L, -0.12, 0.16, GY + 1.12, GY + 1.24, STONE_, ''); GL.block(k, 'lit render', 0, GL.L, -0.02, 0.2, GY - 0.12, GY + 0.1, STONE_, 'i'); GL.block(k, 'lit render', 0, GL.L, -0.12, 0.0, GY, GY + 1.12, STONE_, 'o')
for g in (-1, 1): nv.sconce(k, w_, c + g * 3.6, F + 2.5, 0.0, 2.4); nv.sconce(k, w_, c + g * 4.9, F + 2.5, 0.0, 2.0)
Y0 = 28.6; OP = [(-3.3, 0.9), (-2.4, 2.0), (-0.95, 2.6), (0.95, 2.6), (2.4, 2.0), (3.3, 0.9)]                         # (the organ's foot, seen from above: out from the wall over the gallery)
P = [(NW + o, VA + a) for a, o in OP]; low = [(NW + 0.1 + (o - 0.1) * 0.35, VA + a * 0.72) for a, o in OP]
for (a, b), (c_, d) in zip(zip(P, P[1:]), zip(low, low[1:])):
    n = (b[1] - a[1], a[0] - b[0]); n = n if n[0] > 0 else (-n[0], -n[1]); [k.face('lit wood', t, OAK_, (n[0], n[1], -1.2)) for t in ([(*c_, Y0 - 1.7), (*d, Y0 - 1.7), (*b, Y0)], [(*c_, Y0 - 1.7), (*b, Y0), (*a, Y0)])]; l = Line(a, b, n); l.block(k, 'lit wood', 0, l.L, -0.1, 0.06, Y0, Y0 + 0.16, dim(OAK_, 1.15), ''); l.sheet(k, 'lit wood', 0, l.L, Y0 + 0.16, Y0 + 1.7, OAKD, 0.0); paint(l, 0.08, l.L - 0.08, Y0 + 0.5, Y0 + 1.35, Z['crest'], 0.03, wm=1.3); l.block(k, 'lit wood', 0, l.L, -0.1, 0.05, Y0 + 1.7, Y0 + 1.84, dim(OAK_, 1.15), 'b')
tiles(k, 'lit wood', Polygon([(NW, VA - 2.38), *low, (NW, VA + 2.38)]), Y0 - 1.7, 2.0, OAK_, -1); tiles(k, 'lit wood', Polygon([(NW, VA - 3.3), *P, (NW, VA + 3.3)]), Y0 + 1.84, 2.0, OAKD, 1)
TOPS = (36.0, 34.6, 38.2, 34.6, 36.0)
for i, ((a, b), t) in enumerate(zip(zip(P, P[1:]), TOPS)):
    n = (b[1] - a[1], a[0] - b[0]); n = n if n[0] > 0 else (-n[0], -n[1]); l = Line(a, b, n); y = Y0 + 1.84; big = i % 2 == 0; m = l.L / 2
    l.sheet(k, 'lit wood', 0, l.L, y, t, OAKD, -0.5); r = Z['pipes']; paint(l, 0.1, l.L - 0.1, y + 0.1, t - 0.2, (r[0], r[1], r[2] * min(1.0, l.L / 2.2), r[3]), -0.32, step=2.4) if not big else None
    if big:                                                                # (its three towers: round pipes, the longest in the middle)
        for j in range(7): x = l.L * (j + 0.75) / 7.5; d = 1 - abs(j - 3) / 3; rr = 0.075 + 0.045 * d; q = l.p(x, -0.28 + 0.2 * d); z = t - 0.5 - (1 - d) * 1.3; k.lathe('lit metal', *q, [(0.02, y), (rr, y + 0.55), (rr, z)], 0xd9dcde, 8, cap=False)
    for x in (0.0, l.L): u, v = l.p(x, -0.05); k.box('lit wood', u - 0.09, u + 0.09, v - 0.09, v + 0.09, y, t + 0.1, OAK_, 'b'); k.lathe('lit wood', u, v, [(0.14, t + 0.1), (0.1, t + 0.4), (0.02, t + 1.5)], OAK_, 5, cap=False); k.lathe('lit metal', u, v, [(0.0, t + 1.45), (0.05, t + 1.55), (0.0, t + 1.7)], GILT, 5, cap=False)
    paint(l, 0.05, l.L - 0.05, t - 0.75, t + 0.1, Z['crest'], 0.02, wm=1.3)
    if big: h = 2.6 if i == 2 else 1.7; q = [(m - l.L / 2, t + 0.1), (m + l.L / 2, t + 0.1), (m, t + 0.1 + h)]; plate(k, l, Polygon(q).difference(Polygon(q).buffer(-0.2)), 'lit wood', OAK_, 1.5, 0.02); [k.bar('lit metal', l.P(*a_[:1], 0.06, a_[1]), l.P(*b_[:1], 0.06, b_[1]), 0.04, 0.04, GILT, '') for a_, b_ in ((q[0], q[2]), (q[1], q[2]))]; u, v = l.p(m, 0.02); k.lathe('lit metal', u, v, [(0.0, t + h), (0.09, t + h + 0.16), (0.03, t + h + 0.3), (0.0, t + h + 0.9)], GILT, 6, cap=False)
for v in (VA - 3.3, VA + 3.3): g = 1 if v > VA else -1; k.face('lit wood', [(NW - 0.4, v, Y0), (NW + 0.9, v, Y0), (NW + 0.9, v, 36), (NW - 0.4, v, 36)], OAK_, (0, g, 0))
H.lamps += [(NW + 5.5, VA - 2, 33.5, 4.0), (NW + 5.5, VA + 2, 33.5, 4.0)]

# (what is polished: the nave's planks, most of all)
shine((NW, N0, NE_, N1), 43.0, k=0.95, blur=5); shine((A0, 4.1, NE_, AS_), 27.5, k=0.6, blur=6); shine((A0, AN, NE_, -12.1), 27.5, k=0.6, blur=6); shine((-33.8, -8.7, NW, 1.9), 28.0, k=0.4, blur=7)

# ================================================================ from afar: the warm church behind its two doors
far = kit('far')
for d, h, r, o in ((west, F + 2.5, 2.9, 0.95), (south, F + 2.4, 2.8, 0.95)): plate(far, d['line'], Polygon(head(d['s'], DW, F, h + r, r)), 'lamp', lambda a, y: dim(0xf0c896, 0.42 if y < F + 1 else 0.66), 1.6, -o, True)
H.hide = unary_union([Polygon(OUT).buffer(1.3, join_style=2), Point(24.2, 16.2).buffer(2.4), Point(31.5, 1.5).buffer(1.2)])      # (the survey's own walls stand up to a metre further out; two trees reach into the choir)
H.bright = 0.85
if __name__ == '__main__': finish(ground=16.0, power=0.34, zones={'a': (-4, -3, 30, 40)}, free=Polygon(OUT).buffer(1.3, join_style=2))
