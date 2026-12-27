"""St Olaf's church on Lai street, outside and in (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to
drive into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls. Its spire, the gallery round its foot and
the bell openings are src/world/tln/oleviste.js's, as they were; everything under them is this recipe's.

What is measured: the outline, the tower, every eave and ridge (the Land Board's laser scanned model), where the walls, the porch and the chapel stand (its air
photo). What is known of its plan (medievalheritage.eu, St Olaf's church): a basilica with a nave of four bays on four-sided pillars, aisles a bay longer that
hold the tower between them, walls of 3.2 m round the tower's ground floor, a wide arch from there to the nave, a choir of seven sides whose vaults two pairs
of slender eight-sided pillars carry, star vaults, whitewashed walls. The great west doorway stands in the tower on Lai, the porch on the south side is the
other way in. Made up: the thickness of the other walls, the windows' own widths, the ribs' pattern, benches, pulpit, organ, altar. Both doors are widened to
4.4 m and their steps are slopes.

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

# ================================================================ inside
k = kit('in'); WH, WH2, RIB, SLAB, OAK_, GILT, DUSK, ROSE = 0xf4f1ea, 0xe6e1d6, 0xd9c9b2, 0xb5aea3, 0x7a5c44, 0xcfa14a, 0x9fb0dc, 0xf3c3a0
N0, N1 = -9.4, 2.8                                                         # (the nave from pillar to pillar)
AN, AS_ = -19.7, 13.5                                                      # (the aisles' outer walls inside)
A0, NW, NE_ = -30.2, -21.0, 7.6
stone = lambda i, j: dim(mixed(SLAB, 0x9c9ca6, 0.5 * ((i * 7 + j * 11) % 4) / 3), 0.94 + 0.03 * ((i * 5 + j * 3) % 4))
IC = [(9.2, -13.1), (20.7, -13.1), (26.7, -10.4), (30.0, -6.7), (30.0, -2.0), (27.7, 3.4), (21.7, 7.3), (9.2, 7.3)]
floor_ = unary_union([R(-36.9, VA - 2.4, NE_, VA + 2.0), R(-33.8, -8.7, -25.2, 1.9), R(A0, AN, NE_, -12.1).difference(R(-40, -12.1, -40, -12)), R(A0, 4.1, NE_, AS_), R(NW, -12.2, NE_, 4.2), R(-17.5, AS_ - 0.1, -8.3, 23.1), R(NE_ - 0.1, -7.9, 9.3, 1.3), Polygon(IC)])
hall(floor_, 'lit slabs', stone, None, 1.7, cy=29.0, name='church')
def bay(u0, u1, v0, v1, y0, rise, col=WH, n=6, mask=None, rib=RIB, star=True, w=0.2):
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
    if mask is None or mask.contains(Point(c[:2])): k.lathe('lit render', c[0], c[1], [(0.0, c[2] - 0.42), (0.34, c[2] - 0.34), (0.42, c[2] - 0.1)], GILT, 10, cap=False)
def walled(l, y0, y1, holes, solid=True, top=60.0, size=2.4, gaps=()):
    """A whitewashed wall with its openings cut out, a stone foot; gaps [(from, to, a head's height)]: what of it a car drives through."""
    plate(k, l, rect(0, l.L, y0, y1).difference(unary_union(holes)) if holes else rect(0, l.L, y0, y1), 'lit render', WH, size); x = 0.0
    for a, b, h in [*sorted(gaps), (l.L, l.L, 0)]:
        if a - x > 0.05:
            if y0 < F + 1: l.block(k, 'lit render', x, a, 0, 0.07, F, F + 0.5, WH2, 'azbi')
            if solid: both(l.p(x), l.p(a), l.n, top)
        if b > a and solid: both(l.p(a), l.p(b), l.n, top, h - 1.2)
        x = b
win = lambda l, x, w, y0, y1, n=3, sky=DUSK, power=9.0: pane(k, l, x, w, y0, y1, w * 0.85, 'point', 0.55, 'lit render', WH2, n, 1.3, sky, power, RIB)
def arch(l, x, w, top, rise, deep, col=WH2, rim=0.35):
    """An open pointed arch: its depth, a rim of stone round it; returns what it takes out of the wall."""
    q = head(x, w, F, top, rise); edge(k, l, q, -deep, 0, 'lit render', col); p = Polygon(q); plate(k, l, Polygon(head(x, w + 2 * rim, F, top + rim, rise + rim * 0.6)).difference(p), 'lit render', RIB, 1.8, 0.06); return p

# ---- the tower's ground floor: thick walls, the great doorway, the arch to the nave
TW = Line((-33.8, -8.7), (-33.8, 1.9), (1, 0)); m = VA - 0.2 + 8.7; q = head(m, DW, F, F + 5.4, 2.9); edge(k, TW, q, -3.1, 0, 'lit render', WH2); walled(TW, F, 29, [Polygon(q)], gaps=[(m - DW / 2, m + DW / 2, F + 5.4)]); jambs(TW, m - DW / 2, m + DW / 2, -3.1, 0, 50)
for g in (-1, 1): leaf_open(k, Line((-36.9, VA - 9), (-36.9, VA + 9), (-1, 0)), 9.2 + g * 2.2 if g < 0 else 8.8 + g * 2.2, 2.1, F + 0.02, F + 3.4, OAK_, 'lit wood')
TE = Line((-25.2, 1.9), (-25.2, -8.7), (-1, 0)); m = 1.9 - VA; p = arch(TE, m, 7.2, 27.0, 5.2, 4.2); walled(TE, F, 29, [p], gaps=[(m - 3.6, m + 3.6, 26)])
for v, g in ((-8.7, 1), (1.9, -1)): l = Line((-33.8, v), (-25.2, v), (0, g)); q = head(4.3, 4.6, F + 1.2, 25.0, 3.4); edge(k, l, q, -0.5, 0, 'lit render', WH2, foot=True); plate(k, l, Polygon(q), 'lit render', WH2, 2.2, -0.5); walled(l, F, 29, [Polygon(q)])
bay(-33.8, -25.2, -8.7, 1.9, 23.4, 5.2); chandelier(k, -29.5, VA, 23.0, 1.1, 28.6, 1, GILT, 60, 10)
for v in (-7.6, 0.8): bench(k, -28.6, v, (1, 0), 3.0, OAK_)
jambs(Line((-21.0, 1.9), (-21.0, -8.7), (-1, 0)), m - 3.6, m + 3.6, -0.0, 4.2, 50)

# ---- the nave: pillars, pointed arches, a row of windows, star vaults 28 m up
w_ = Line((NW, N0), (NW, N1), (1, 0)); m = VA - N0; p = head(m, 7.2, F, 27.0, 5.2); walled(w_, F, 45, [Polygon(p), win(w_, m, 2.6, 33.5, 41.0, 3, ROSE, 20)], gaps=[(m - 3.6, m + 3.6, 26)])
e_ = Line((NE_, N1), (NE_, N0), (-1, 0)); m = N1 - VA; TA = 30.0; p = arch(e_, m, 9.0, TA, 6.4, 1.7); walled(e_, F, 45, [p], gaps=[(m - 4.5, m + 4.5, TA)]); jambs(e_, m - 4.5, m + 4.5, -1.7, 0, 50)
B4 = BAY[1:]
for v, g, u_ in ((N0, 1, -12.1), (N1, -1, 4.1)):
    l = Line((NW, v), (NE_, v), (0, g)); b = Line((NW, u_), (NE_, u_), (0, -g)); H_ = []; hb = []
    for i, (a, c) in enumerate(zip(B4, B4[1:])):
        a, c = max(a + 1.05, NW + 0.6), min(c - 1.05, NE_ - 0.4); x, w = (a + c) / 2 - NW, c - a; q = Polygon(head(x, w, F, 27.4, 4.6)); edge(k, l, head(x, w, F, 27.4, 4.6), -abs(u_ - v), 0, 'lit render', WH2); H_ += [q, win(l, MID[i + 1] - NW, 2.0, 39.6, 43.6, 2, ROSE if g < 0 else DUSK, 16)]; hb.append(q)
        plate(k, l, Polygon(head(x, w + 0.7, F, 27.8, 4.9)).difference(q), 'lit render', RIB, 1.9, 0.05); [post(NW + x + e * (w / 2 + 0.05), (v + u_) / 2, 0.06, abs(u_ - v) / 2, 45) for e in (-1, 1)]
    walled(l, F, 45, H_, solid=False, size=2.6); walled(b, F, 29.5, hb, solid=False)
    l.block(k, 'lit render', 0, l.L, 0, 0.16, 30.2, 30.5, RIB, 'i')
    for u in B4[1:-1]: post(u, (v + u_) / 2, 1.05, abs(u_ - v) / 2, 45); l.block(k, 'lit render', u - NW - 0.22, u - NW + 0.22, 0, 0.22, 27.6, 36.2, WH2, 'i'); l.block(k, 'lit render', u - NW - 0.36, u - NW + 0.36, 0, 0.36, 35.8, 36.2, RIB, 'i')
for a, b in zip(B4, B4[1:]): bay(max(a, NW), b, N0, N1, 35.6, 8.4, n=7)
for u in (-17.6, -10.9, -3.5, 3.8): chandelier(k, u, VA, 25.4, 1.25, 43.6, 2 if u > -6 else 1, GILT, 105, 14)

# ---- the aisles, a bay longer beside the tower
for v0, v1, g in ((-12.1, AN, 1), (4.1, AS_, -1)):
    l = Line((A0, v1), (NE_, v1), (0, g)); H_, gap = [], []; sky = ROSE if g < 0 else DUSK
    for i, u in enumerate(MID):
        if g < 0 and i in (1, 2): continue
        H_.append(win(l, u - A0, 2.4, 20.8, 27.8, 3, sky, 17))
    if g < 0: x = DU - A0; H_.append(arch(l, x, 6.0, 25.4, 4.2, 1.1)); gap = [(x - 3.0, x + 3.0, 25)]; jambs(l, x - 3, x + 3, -1.1, 0, 50)
    walled(l, F, 29.5, H_, gaps=gap); t = Line((A0, v0), (NW, v0), (0, -g)); walled(t, F, 29.5, []); a = Line((A0, v0), (A0, v1), (1, 0)); walled(a, F, 29.5, [win(a, a.L / 2, 1.7, 20.8, 27.4, 2, ROSE, 9)]); a = Line((NE_, v0), (NE_, v1), (-1, 0)); q = head(a.L / 2, 4.4, F + 1.0, 25.4, 3.6); edge(k, a, q, -0.5, 0, 'lit render', WH2, foot=True); plate(k, a, Polygon(q), 'lit render', WH2, 2.0, -0.5); walled(a, F, 29.5, [Polygon(q)])
    for a, b in zip(BAY, BAY[1:]): bay(max(a, A0), b, min(v0, v1), max(v0, v1), 22.6, 5.6, star=False)
    for u in BAY[1:-1]: l.block(k, 'lit render', u - A0 - 0.5, u - A0 + 0.5, 0, 0.42, F, 22.8, WH2, 'bi'); post(u, v1 + g * 0.21, 0.5, 0.21, 40)
    for u in MID: pendant(k, u, (v0 + v1) / 2, 22.2, 28.0, 0.42, GILT, 52)
# ---- the south porch
for u, g in ((-17.5, 1), (-8.3, -1)): l = Line((u, 14.6), (u, 22.1), (g, 0)); walled(l, F, 29, [win(l, 3.8, 1.7, 20.8, 26.4, 2, DUSK if g > 0 else ROSE, 14)])
l = Line((-17.5, 22.1), (-8.3, 22.1), (0, -1)); x = DU + 17.5; q = head(x, DW, F, F + 5.2, 2.8); edge(k, l, q, -1.0, 0, 'lit render', WH2); walled(l, F, 29, [Polygon(q)], gaps=[(x - DW / 2, x + DW / 2, F + 5.2)]); l = Line((-17.5, 14.6), (-8.3, 14.6), (0, 1)); walled(l, F, 29, [Polygon(head(x, 6.0, F, 25.4, 4.2))], solid=False)
for g in (-1, 1): leaf_open(k, Line((-18.8, 23.1), (-7.0, 23.1), (0, 1)), DU + 18.8 + g * 2.15, 2.1, F + 0.02, F + 3.4, OAK_, 'lit wood')
bay(-17.5, -8.3, 14.6, 22.1, 22.8, 5.6); pendant(k, DU, 18.4, 22.4, 28.2, 0.55, GILT, 60)

# ---- the choir: a hall on slender pillars, seven sides of tall windows
cw = Line((9.2, -13.1), (9.2, 7.3), (1, 0)); walled(cw, F, 32, [Polygon(head(VA + 13.1, 9.0, F, TA, 6.4))], gaps=[(VA + 13.1 - 4.5, VA + 13.1 + 4.5, TA)])
for i, (a, b) in enumerate(zip(IC, IC[1:])):
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = Line(a, b, (19 - m[0], -3 - m[1])); at = lambda x: x
    W_ = [win(l, l.L / 2, 2.5, 20.8, 30.0, 3, mixed(DUSK, ROSE, i / 6), 24)] if 0 < i < 6 else [win(l, x, 2.2, 25.6, 30.0, 3, DUSK, 14) for x in (3.4, 8.6)] if i == 0 else []
    if i == 6: q = head(6.0, 5.0, F + 1.0, 26.6, 4.0); edge(k, l, q, -0.5, 0, 'lit render', WH2, foot=True); plate(k, l, Polygon(q), 'lit render', WH2, 2.0, -0.5); W_ = [Polygon(q)]
    walled(l, F, 32, W_)
MK = Polygon(IC); PV = (-6.6, 0.4)
for u0, u1 in ((9.2, 14.8), (14.8, 21.0), (21.0, 30.4)):
    for v0, v1 in ((-13.1, PV[0]), PV, (PV[1], 7.3)): bay(u0, u1, v0, v1, 23.4, 7.8, mask=MK, star=v0 == PV[0], n=6)
for u in (14.8, 21.0):
    for v in PV: k.lathe('lit render', u, v, [(0.75, F), (0.75, F + 0.5), (0.55, F + 0.7), (0.52, 22.6), (0.72, 23.0), (0.85, 23.5)], WH2, 8); k.lathe('lit render', u, v, [(0.8, F), (0.8, F + 0.5), (0.6, F + 0.62)], RIB, 8, cap=False); post(u, v, 0.6, 0.6, 45)
chandelier(k, 12.0, VA + 0.2, 23.0, 1.2, 31, 1, GILT, 80, 12); chandelier(k, 18.0, VA + 0.2, 23.6, 1.2, 31, 1, GILT, 80, 12); [lamp_at(u, v, 22, 60) for u, v in ((18, 4.2), (18, -10.2), (25.6, -3.1), (12, 4.2), (12, -10.2))]
# the altar: two steps, a table, a picture in a pointed gilded frame, candles
for i in range(2): k.box('lit slabs', 26.0 + i * 0.5, 29.4, -7.0 + i * 0.6, 0.8 - i * 0.6, F + 0.16 * i, F + 0.16 * (i + 1), RIB, 'b')
k.box('lit render', 27.2, 28.4, -5.2, -1.0, F + 0.32, F + 1.3, WH, 'b'); k.box('lit wood', 27.1, 28.5, -5.35, -0.85, F + 1.3, F + 1.42, OAK_); post(27.9, -3.1, 1.95, 3.9, F + 1.4); l = Line((28.9, -5.6), (28.9, -0.6), (-1, 0)); q = head(2.5, 3.6, F + 1.6, F + 8.2, 2.8); plate(k, l, Polygon(head(2.5, 4.3, F + 1.3, F + 8.8, 3.1)), 'lit render', GILT, 1.4, 0.0)
plate(k, l, Polygon(q), 'lit render', lambda a, y: mixed(0x54607c, 0xe6c9a0, max(0, min(1, (y - F - 2.4) / 4.5))), 0.7, 0.05); l.block(k, 'lit render', 2.36, 2.64, 0.05, 0.16, F + 2.6, F + 7.2, 0x6a4b38, 'i'); l.block(k, 'lit render', 1.5, 3.5, 0.05, 0.16, F + 5.6, F + 5.86, 0x6a4b38, 'i')
plate(k, Line((28.95, -0.6), (28.95, -5.6), (1, 0)), Polygon(head(2.5, 4.3, F, F + 8.8, 3.1)), 'lit wood', OAK_, 2.0)
for v in (-4.7, -4.3, -1.9, -1.5): k.lathe('lit render', 27.6, v, [(0.05, F + 1.42), (0.05, F + 1.85)], WH, 6); k.lathe('lamp', 27.6, v, [(0.035, F + 1.87), (0.05, F + 1.93), (0.005, F + 2.05)], 0xffd890, 6)

# ---- benches, the pulpit at a pillar, the organ on its gallery over the arch from the tower
for v0, v1 in ((-9.0, -5.9), (-0.8, 2.5)):
    for i in range(9): pew(k, -6.4 + i * 1.25, v0, v1, -1, OAK_)
    post(-1.4, (v0 + v1) / 2, 5.4, abs(v1 - v0) / 2, F + 1.1)
pu, pv = -7.2, -9.0; k.lathe('lit wood', pu + 0.2, pv + 0.9, [(0.3, F), (0.24, F + 1.4), (0.9, F + 2.0), (0.95, F + 3.1), (1.02, F + 3.2)], OAK_, 8); k.lathe('lit wood', pu + 0.2, pv + 0.9, [(1.2, F + 5.2), (1.15, F + 5.5), (0.4, F + 6.3), (0.05, F + 7.4)], OAK_, 8, cap=False); post(pu + 0.2, pv + 0.9, 0.5, 0.5, F + 3)
y = 28.0; k.box('lit wood', NW, NW + 2.8, N0 + 0.1, N1 - 0.1, y, y + 0.45, OAK_, 'w'); k.box('lit boards', NW + 2.66, NW + 2.8, N0 + 0.1, N1 - 0.1, y + 0.45, y + 1.5, dim(OAK_, 1.25), 'b')
for v in np.arange(N0 + 0.8, N1, 1.2): k.box('lit render', NW + 2.8, NW + 2.86, v - 0.4, v + 0.4, y + 0.6, y + 1.35, RIB, 'w')
for v0, v1, t in ((-8.6, -6.9, 37.6), (-6.7, -5.4, 35.2), (-1.2, 0.1, 35.2), (0.3, 2.0, 37.6)):
    k.box('lit wood', NW + 0.02, NW + 1.2, v0, v1, y + 0.45, y + 2.1, dim(OAK_, 1.1), 'bw'); k.box('lit wood', NW + 0.02, NW + 1.2, v0, v1, t, t + 0.3, GILT, 'w'); n = round((v1 - v0) / 0.22)
    for i in range(n): a = abs(2 * (i + 0.5) / n - 1); k.lathe('lit metal', NW + 0.95, v0 + (v1 - v0) * (i + 0.5) / n, [(0.02, y + 2.1), (0.09, y + 2.6), (0.09, t - 0.3 - (1 - a) * 1.4)], 0xdfe2e6, 6)
    for v in (v0, v1 - 0.09): k.box('lit wood', NW + 0.02, NW + 1.2, v, v + 0.09, y + 2.1, t, dim(OAK_, 1.1), 'btw')
lamp_at(NW + 5.5, VA, 33.5, 130)

# ================================================================ from afar: the warm church behind its two doors
far = kit('far')
for d, h, r, o in ((west, F + 2.5, 2.9, 0.95), (south, F + 2.4, 2.8, 0.95)): plate(far, d['line'], Polygon(head(d['s'], DW, F, h + r, r)), 'lamp', lambda a, y: dim(0xf0c896, 0.42 if y < F + 1 else 0.66), 1.6, -o, True)
H.hide = unary_union([Polygon(OUT).buffer(1.3, join_style=2), Point(24.2, 16.2).buffer(2.4), Point(31.5, 1.5).buffer(1.2)])      # (the survey's own walls stand up to a metre further out; two trees reach into the choir)
finish(ground=16.0, power=0.34, zones={'a': (-4, -3, 30, 40)}, free=Polygon(OUT).buffer(1.3, join_style=2))
