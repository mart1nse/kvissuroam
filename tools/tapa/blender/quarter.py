"""The rest of what Martin's street pictures of Tapa show, made in Blender (23 Dec 2026: "every other house in finer detail that you see in
pics"): the flats behind Üleviste 10 with the yard between the two, the new shop hall and the old shop beside it, and round the station
the cobbled island of the roundabout with its tall lamp, the park of red paths and low lamps, the timber fence of the yard on Lai.
The same tools and rules as houses.py, station.py and town.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/quarter.py [yleviste12] [rimi] [park]
"""
import math
import sys

import numpy as np
import shapely

from houses import PVC, Polygon, balcony, bands, flat, floors, mid, sheetroof, stoop, unary_union, well  # noqa: F401  (its first lines find Tallinn's tools)
import mapdata as M
import place
from parts import Kit, dim, mixed  # noqa: F401
from station import lay, text
from town import blooms, sprays

LineString = shapely.LineString


def drape(k, PL, part, poly, col, lift, cell=4.0, dome=None):
    """A flat thing over the ground, cut in the map's own squares, so that it lies as they do; dome(x, z): how much higher it stands there."""
    up = dome or (lambda x, z: 0.0); x0, z0, x1, z1 = poly.bounds
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(z0 / cell), math.ceil(z1 / cell)):
            q = poly.intersection(shapely.box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type != 'Polygon' or g.area < 0.003: continue
                for t in shapely.constrained_delaunay_triangles(g).geoms: k.face(part, [(*PL.uv(p), M.ground(*p) + lift + up(*p)) for p in list(t.exterior.coords)[:-1]], col, (0, 0, 1), lit=True)


# ------------------------------------------------------------------ Üleviste 12: four storeys of pale brick panels, brown window frames, two stairs set back in
# the yard's front, steel sheets with six vents; and the yard: the frame for beating carpets, the washing lines, benches, the bins
def yleviste12():
    B, X, Z = 5270, 15145.7, 3809.2; G = 52.95; EV, RG = 66.05, 67.8; PL = place.Place('tapa-yleviste12', (X, Z), G); k = Kit(PL.y0, 121)
    SE, NE, NW, SW = (15151.51, 3828.61), (15152.14, 3790.0), (15139.79, 3789.79), (15139.16, 3828.42); COL, BR = 0xcdc3ae, 0x5d4a45; Y = [G + 1.95 + 2.82 * i for i in range(4)]; o = dict(frame=BR, sill=0xb5ada0, h=1.42)
    def front(a, b, top, seed, col=COL): return PL.front(k, a, b, top, col, proud=0.02, seed=seed, lit=0.16, part='brick')
    def seams(f, at):                                                  # (the joints between the storeys' panels and the stairs' bays)
        for s in at: f.box('plaster', s - 0.03, s + 0.03, 0, 0.012, G + 0.7, EV, dim(COL, 0.8), 'bt')
        for y in Y[1:]: f.box('plaster', 0, f.L, 0, 0.01, y - 0.62, y - 0.57, dim(COL, 0.84), '')
    def foot(f): f.zone(f.y0, G + 0.75, 0x9b958d, 'concrete'); f.band(-0.03, f.L + 0.03, G + 0.7, 0.07, 0.04, 0x8d877f, 'concrete')
    f = front(SE, NE, EV, 1); L = f.L; E = (4.8, 7.9, 11.3, 14.2, 17.1); foot(f)
    for s in (*E, *(L - q for q in E)): floors(f, s, 2.0 if s in (4.8, 14.2, L - 4.8, L - 14.2) else 1.45, Y, **o)
    seams(f, (9.6, 19.3, 29.0)); [f.win(s, 0.8, G + 0.22, G + 0.55, panes=(1, 1), frame=BR, sill=None, depth=0.1, lit=0.0) for s in (6.2, 15.8, 23.0, 32.4)]; f.pipe(0.3, G + 0.1, EV - 0.15, 0x9ea3a3); f.pipe(L - 0.3, G + 0.1, EV - 0.15, 0x9ea3a3); f.done()
    f = front(NW, SW, EV, 2); foot(f)
    for c in (8.5, L - 8.5): well(f, c - 1.35, c + 1.35, EV - 0.5, Y, 1.42, 2.82, 1.5, 0x8f8378, 'brick', deep=0.6, frame=BR, door=0x6a4a40, band=0x9b9086, pane=1.5)
    for s, w in ((3.4, 2.0), (6.05, 1.1), (12.0, 1.45), (14.6, 1.45), (17.3, 1.45)):
        for q in (s, L - s): floors(f, q, w, Y, **o)
    seams(f, (10.2, 19.3, L - 10.2)); f.pipe(0.3, G + 0.1, EV - 0.15, 0x9ea3a3); f.pipe(L - 0.3, G + 0.1, EV - 0.15, 0x9ea3a3); f.done()
    for a, b, s, i in ((NE, NW, 3.6, 3), (SW, SE, 8.77, 4)):           # (the ends: one window a floor, nearer the garden's side)
        f = front(a, b, [(0, EV), (6.18, RG), (12.36, EV)], i, dim(COL, 1.02)); foot(f); floors(f, s, 1.45, Y, **o); seams(f, (6.18,)); f.done()
    PL.house(B, X, Z, COL, hide=True)
    sheetroof(k, PL, [NE, NW, SW, SE], ((*mid(NE, NW), RG), (*mid(SW, SE), RG)), EV, 0xb4b9b9, over=0.45, pitch=0.62, gut=0x8f9494, soffit=0xb9b2a4)
    v = np.array(SW) - NW; v = v / np.hypot(*v); u = np.array((v[1], -v[0])); P = lambda s, t: np.array(NW) + v * s + u * t
    for s, t in ((7.4, 3.9), (9.6, 3.9), (9.6, 9.0), (L - 7.4, 3.9), (L - 9.6, 3.9), (L - 9.6, 9.0)):
        c = PL.uv(P(s, t)); y = EV + (RG - EV) * (1 - abs(t - 6.18) / 6.18); e = Kit(k.y0, 5); e.box('metal', -0.65, 0.65, -0.32, 0.32, -0.3, 0.75, 0xc3c6c4, 'b'); e.box('metal', -0.75, 0.75, -0.42, 0.42, 0.86, 0.93, 0x9aa0a0, ''); [e.box('metal', a, a + 0.05, b, b + 0.05, 0.75, 0.86, 0x7d8282, 'tb') for a in (-0.6, 0.55) for b in (-0.28, 0.23)]; lay(k, e, c, tuple(v), y)
    # the yard
    g = lambda x, z: M.ground(x, z); IR = 0x6f7a72
    def pipe(P_, r=0.04, c=IR): k.tube('metal', [(*PL.uv(p[:2]), p[2]) for p in P_], r, c, 6)
    for x, z in ((15137.6, 3838.5), (15140.6, 3838.5)):                # (two frames for beating carpets)
        y = g(x, z); pipe([(x, z, y - 0.2), (x, z, y + 2.0), (x, z + 2.4, y + 2.0), (x, z + 2.4, y - 0.2)]); pipe([(x, z, y + 1.1), (x, z + 2.4, y + 1.1)], 0.03)
    for x in (15155.5, 15158.7, 15161.9):                              # (the washing lines behind the house)
        y = g(x, 3806); pipe([(x, 3800.0, y - 0.2), (x, 3800.0, y + 1.95)]); pipe([(x, 3812.0, y - 0.2), (x, 3812.0, y + 1.95)]); [pipe([(x - 0.7, z, y + 1.93), (x + 0.7, z, y + 1.93)], 0.03) for z in (3800.0, 3812.0)]
        for q in (-0.6, -0.2, 0.2, 0.6): k.tube('metal', [(*PL.uv((x + q, 3800.0)), y + 1.93), (*PL.uv((x + q, 3806.0)), y + 1.84), (*PL.uv((x + q, 3812.0)), y + 1.93)], 0.006, 0xd9dcd8, 3)
    for x, z, d in ((15137.9, 3801.6, (0, 1)), (15137.9, 3815.2, (0, 1))):      # (benches by the doors)
        e = Kit(k.y0, 9)
        for q in (-0.7, 0.7): e.box('concrete', q - 0.06, q + 0.06, -0.2, 0.2, -0.1, 0.42, 0xa6a097, 't')
        for i in range(3): e.box('wood', -0.95, 0.95, -0.2 + 0.14 * i, -0.08 + 0.14 * i, 0.42, 0.47, 0x9c7a58, '')
        lay(k, e, PL.uv((x, z)), d, g(x, z))
    for i, c in enumerate((0x5f8f6a, 0x5f8f6a, 0x6b93b8, 0xd8b95a)):   # (the bins on their slab by the lane's end)
        x, z = 15128.0 + 1.75 * i, 3837.0; y = g(x, z); e = Kit(k.y0, 20 + i); e.box('metal', -0.68, 0.68, -0.5, 0.5, 0.16, 1.12, c, ''); e.box('metal', -0.73, 0.73, -0.56, 0.56, 1.12, 1.2, dim(c, 0.86), ''); e.box('metal', -0.68, 0.68, 0.5, 0.56, 0.95, 1.05, dim(c, 0.8), '')
        for a in (-0.55, 0.55):
            for b in (-0.4, 0.4): e.lathe('metal', a, b, [(0.09, -0.02), (0.09, 0.16)], 0x3d3b42, 6)
        for a in (-0.35, 0.0, 0.35): e.box('metal', a - 0.03, a + 0.03, -0.53, -0.5, 0.25, 1.05, dim(c, 0.9), '')
        lay(k, e, PL.uv((x, z)), (1, 0), y)
    drape(k, PL, 'concrete', shapely.box(15126.9, 3836.1, 15134.4, 3838.0), 0xaaa59c, 0.05)
    PL.block(15130.6, 3837.0, 0.0, 6.7, 1.1, g(15130, 3837) - 0.6, g(15130, 3837) + 1.2)
    k.shade(1.2, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the new shop hall by Sauna, graphite sheets with a red box over its glass corner (it is not on the
# map yet: PL.block gives a car its walls and roof), and the old shop beside it, a white hall with its tall front half and red panels
def rimi():
    X, Z = 15858.0, 2568.0; G = 50.85; PL = place.Place('tapa-rimi', (X, Z), G); k = Kit(PL.y0, 131); RED, WH, GR = 0xc23f38, 0xf1ede4, 0x55535c
    def front(a, b, top, col, seed, part='plaster', **o): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.0), part=part, **o)
    def word(f, s, y, h, col=WH, o=0.0):
        e = Kit(k.y0, 8); text(e, 'RIMI', 0, 0, 0, h, col, part='metal'); lay(k, e, f.P(s, o, 0)[:2], (f.d[0], f.d[1]), y)
    def cased(f, s0, s1, y0, y1, p=0.16): f.box('metal', s0, s1, 0, p, y0, y1, RED, 'b'); f.box('metal', s0 - 0.04, s1 + 0.04, 0, p + 0.03, y1, y1 + 0.07, dim(RED, 0.8), '')
    # the hall
    NW, NE, SE, SW = (15837.1, 2536.9), (15860.4, 2540.9), (15855.9, 2568.2), (15832.0, 2564.0); T = 57.9
    f = front(NW, SW, T, GR, 1, 'metal'); L = f.L; y = f.yg(6) + 0.05; f.zone(f.y0, y + 0.35, 0x8c8a88, 'concrete')
    f.shop(4.2, 6.6, y + 0.06, y + 3.1, nx=4, frame=0x3b3a42, riser=0.12, rc=0x3b3a42, trans=0.78, lit=True); f.shop(10.6, 5.2, y + 0.5, y + 3.1, nx=3, frame=0x3b3a42, riser=0.0, trans=0.8, lit=True)
    f.box('metal', 0.0, 13.8, 0, 1.6, y + 3.35, y + 3.75, 0x44434b, ''); cased(f, 1.0, 8.4, y + 4.05, y + 6.45, 0.22); word(f, 4.7, y + 4.6, 1.25, WH, 0.24); bands(f, y + 3.8, T - 0.1, GR, s0=8.5, s1=L, step=0.4, p=0.03); bands(f, y + 0.36, y + 3.8, GR, s0=13.9, s1=L, step=0.4, p=0.03)
    for i in range(3): s = 15.6 + 3.6 * i; f.box('metal', s, s + 2.9, 0.06, 0.12, y + 0.9, y + 3.0, (0xd9c79a, 0xa9bb98, 0xd8a79a)[i], ''); f.box('metal', s - 0.05, s + 2.95, 0.03, 0.08, y + 0.85, y + 3.05, 0x3b3a42, '')       # (three panels with pictures of food)
    for q in (0.4, 13.4): f.box('metal', q - 0.06, q + 0.06, 1.35, 1.47, f.y0, y + 3.35, 0x3b3a42, 'tb')
    f.done()
    f = front(NE, NW, T, 0xbfc3c4, 2, 'metal'); L = f.L; y = f.yg(12); f.zone(f.y0, y + 0.4, 0x8c8a88, 'concrete'); bands(f, y + 0.41, T - 0.1, 0xbfc3c4, s0=0, s1=L - 7.0, step=0.4, p=0.03); f.shop(L - 3.5, 6.0, y + 0.5, y + 3.1, nx=4, frame=0x3b3a42, riser=0.0, trans=0.8, lit=True)
    cased(f, L - 6.6, L - 0.6, y + 4.05, y + 6.45, 0.22); word(f, L - 3.6, y + 4.6, 1.2, WH, 0.24); f.done()
    f = front(SW, SE, T, GR, 3, 'metal'); L = f.L; y = f.yg(12); bands(f, y + 0.36, T - 0.1, GR, s0=0, s1=L, step=0.4, p=0.03); f.zone(f.y0, y + 0.35, 0x8c8a88, 'concrete'); f.door(19.0, 1.0, y + 0.1, y + 2.2, col=0x77757d, leaves=1, depth=0.05); f.done()
    f = front(SE, NE, T, GR, 4, 'metal'); L = f.L; bands(f, G + 3.9, T - 0.1, GR, s0=0, s1=L, step=0.4, p=0.03); f.done()
    # (the lower strip behind it: goods in, the coolers behind slats)
    u = (np.array(NE) - SE) / np.hypot(*(np.array(NE) - SE)); n = np.array((-u[1], u[0])); n = n if n[0] > 0 else -n; O = lambda s, t: tuple(np.array(SE) + u * s + n * t); LL = L
    f = front(O(0, 3.0), O(LL, 3.0), G + 4.0, 0x6a6871, 5, 'metal'); y = f.yg(10); [f.door(s, 3.0, y + 0.9, y + 3.6, col=0xb9bcc0, leaves=1, kind='plank', depth=0.12) for s in (5.0,)]; f.box('concrete', 3.0, 7.0, 0, 1.2, y - 0.4, y + 0.85, 0xa39e96, ''); f.door(9.6, 1.0, y + 0.1, y + 2.2, col=0x8b8a92, leaves=1, depth=0.06)
    for q in np.arange(G + 0.9, G + 3.9, 0.22): f.box('metal', 12.5, f.L - 0.4, 0, 0.09, q, q + 0.1, 0x7f7d86, '')
    f.done()
    for a, b, i in ((O(LL, 3.0), O(LL, 0.0), 6), (O(0, 0.0), O(0, 3.0), 7)): f = front(a, b, G + 4.0, 0x6a6871, i, 'metal'); f.done()
    flat(k, PL, Polygon([NW, NE, SE, SW]), T, 0xd6d4ce, 0x4a4951, lip=0.45, vents=[(15853.0, 2543.4, 3.0, 2.0, 1.1, 0.17), (15851.6, 2562.6, 2.2, 1.6, 0.9, 0.17), *((x, z, 0.9, 0.9, 0.5, 0.17) for x, z in ((15842.0, 2542.5), (15847.0, 2551.0), (15839.0, 2556.0)))])
    flat(k, PL, Polygon([O(0, 0), O(0, 3.0), O(LL, 3.0), O(LL, 0)]), G + 4.0, 0x8a8890, 0x4a4951, w=0.2, lip=0.2, vents=[(*O(16 + 3 * i, 1.5), 1.1, 1.8, 0.9, 0.17) for i in range(3)])
    c = mid(mid(NW, SE), mid(NE, SW)); a = math.atan2(NE[1] - NW[1], NE[0] - NW[0]); PL.block(*c, a, 23.9, 27.5, G - 0.8, T); PL.block(*O(LL / 2, 1.5), a, 3.0, LL, G - 0.8, G + 4.0)
    # the trolleys in their glass bay
    p = O(0, 0); q0 = np.array(SW) - NW; q0 = q0 / np.hypot(*q0); w = np.array((-q0[1], q0[0])); w = w if w[0] < 0 else -w; Q = lambda s, t: PL.uv(tuple(np.array(NW) + q0 * s + w * t)); y = M.ground(*(np.array(NW) + q0 * 18 + w * 3.5))
    for s in (15.4, 20.6): [k.tube('metal', [(*Q(s, t), y - 0.1), (*Q(s, t), y + 2.2)], 0.03, 0x8f949a, 5) for t in (3.0, 5.0)]
    k.face('metal', [(*Q(15.2, 2.8), y + 2.24), (*Q(20.8, 2.8), y + 2.24), (*Q(20.8, 5.2), y + 2.34), (*Q(15.2, 5.2), y + 2.34)], RED, (0, 0, 1), lit=True); k.face('metal', [(*Q(15.2, 2.8), y + 2.2), (*Q(20.8, 2.8), y + 2.2), (*Q(20.8, 5.2), y + 2.3), (*Q(15.2, 5.2), y + 2.3)], dim(RED, 0.8), (0, 0, -1))
    for i in range(9):
        s = 15.9 + 0.5 * i; R = lambda a, b, h: (*Q(s + a, 3.6 + b), y + h); k.tube('metal', [R(0.1, -0.05, 0.12), R(0.1, -0.05, 0.95), R(0.0, 0.0, 1.0), R(0.0, 0.5, 1.0), R(0.1, 0.55, 0.95), R(0.1, 0.55, 0.12)], 0.016, 0xb9bdc2, 4)
        k.tube('metal', [R(0.45, 0.05, 0.85), R(0.45, 0.45, 0.85)], 0.016, 0xb9bdc2, 4); [k.tube('metal', [R(0.0, b, 0.98), R(0.45, b, 0.85), R(0.4, b, 0.45), R(0.1, b, 0.4)], 0.012, 0xb9bdc2, 4) for b in (0.05, 0.45)]
    # the old shop
    B, OX, OZ = 5046, 15862.6, 2586.9; A0, A1, A2, A3 = (15846.1, 2574.4), (15870.6, 2578.9), (15868.7, 2589.4), (15844.0, 2584.7); TT_ = 58.35; LO = 55.0
    C0, C3 = (15842.42, 2573.65), (15840.5, 2583.96); E0, E1, W1 = (15884.85, 2581.5), (15881.39, 2600.2), (15842.41, 2592.93)
    f = front(A1, A0, TT_, WH, 11); y = f.yg(12); f.plinth(0.4, 0x9b968e, 0.03, 'concrete'); f.box('metal', 1.0, 6.4, 0, 0.1, 53.0, 57.7, 0xa9b694, ''); f.box('metal', 1.3, 6.1, 0.1, 0.12, 54.2, 56.6, 0xd9a38c, ''); f.done()
    f = front(A0, A3, TT_, WH, 12, lit=0.3); y = f.yg(5); f.shop(5.2, 8.6, y + 0.1, y + 2.75, nx=5, frame=0xe8e5de, riser=0.2, trans=0.8, lit=True); cased(f, 0.3, f.L - 0.3, 54.7, 57.6); word(f, f.L / 2, 55.4, 1.35, WH, 0.18); f.done()
    f = front(A3, A2, TT_, dim(WH, 0.96), 13); cased(f, 0.3, 14.0, 55.3, 57.7); word(f, 7.0, 55.85, 1.3, WH, 0.18); f.done(); f = front(A2, A1, TT_, dim(WH, 0.96), 14); f.done()
    flat(k, PL, Polygon([A0, A1, A2, A3]), TT_, 0x84888f, 0xe6e2d8, lip=0.4)
    f = front(A3, W1, LO, WH, 15, lit=0.3); y = f.yg(4); [f.shop(s, 2.3, y + 0.7, y + 2.6, nx=2, frame=0xe8e5de, riser=0.0, trans=0.8) for s in (2.2, 5.6)]; f.box('metal', 0.4, f.L - 0.4, 0, 0.08, 53.75, 54.6, 0xe6d9bd, ''); f.done()
    f = front(W1, E1, LO, dim(WH, 0.97), 16); [f.win(s, 1.5, f.yg(s) + 1.6, f.yg(s) + 2.6, panes=(2, 1), frame=PVC) for s in (4, 9, 14, 24, 29, 34)]; f.door(19.0, 1.1, f.yg(19) + 0.1, f.yg(19) + 2.2, col=0x8f8c88, leaves=1); f.done()
    f = front(E1, E0, LO, dim(WH, 0.95), 17); f.door(6.0, 2.6, f.yg(6) + 0.1, f.yg(6) + 2.9, col=0x9b9da0, leaves=2, kind='plank'); f.door(12.5, 1.1, f.yg(12) + 0.1, f.yg(12) + 2.2, col=0x8f8c88, leaves=1); f.done()
    f = front(E0, A1, LO, WH, 18); f.plinth(0.4, 0x9b968e, 0.03, 'concrete'); f.done()
    flat(k, PL, Polygon([A1, E0, E1, W1, A3, A2]), LO, 0x6f6d74, 0xe6e2d8, w=0.25, lip=0.25, vents=[(15874.0, 2594.0, 1.6, 1.2, 0.8, 0.18), (15856.0, 2591.5, 1.2, 1.0, 0.7, 0.18)])
    # (the red roof over its door, on four posts)
    q = [PL.uv(p) for p in (C0, A0, A3, C3)]; k.face('metal', [(*p, 54.2) for p in q], 0x8a8890, (0, 0, 1), lit=True); k.face('plaster', [(*p, 53.75) for p in q], 0xd9d5cc, (0, 0, -1))
    for a, b, o in ((q[3], q[0], (-1, 0.2, 0)), (q[0], q[1], (0.2, -1, 0)), (q[2], q[3], (-0.2, 1, 0))): k.face('metal', [(*a, 53.7), (*b, 53.7), (*b, 54.25), (*a, 54.25)], RED, o, lit=True)
    for t in (0.04, 0.35, 0.65, 0.96): p = mid(C0, C3, t); p = (p[0] + 0.25, p[1] + 0.05); k.lathe('metal', *PL.uv(p), [(0.07, M.ground(*p) - 0.2), (0.07, 53.75)], 0xb0473f, 8)
    PL.house(B, OX, OZ, WH, hide=True); PL.bare(15828, 2530, 15886, 2602)
    k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ round the station: the roundabout's island of cobbles with the tall lamp and its basket of flowers,
# the arrows; the park's paths of red stones with their low lamps, benches and bed; the timber fence round the yard on Lai
def park():
    X, Z = 15660.0, 2455.0; PL = place.Place('tapa-park', (X, Z), 50.4); k = Kit(PL.y0, 141); g = lambda p: M.ground(*p); U = lambda p, y: (*PL.uv(p), y); ST, RED = 0xc3c7c9, 0xc8574c
    C = (15670.7, 2538.4); R = 5.8; H = lambda x, z: 0.17 * max(0.0, 1 - (math.dist((x, z), C) / R) ** 2)
    circle = lambda r, n=36: [(C[0] + r * math.cos(2 * math.pi * i / n), C[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    drape(k, PL, 'cobbles', Polygon(circle(R)), 0xb0a89c, 0.05, 2.0, H)
    a, b = circle(R), circle(R + 0.22)
    for i in range(36): j = (i + 1) % 36; k.face('concrete', [U(a[i], g(a[i]) + 0.06), U(a[j], g(a[j]) + 0.06), U(b[j], g(b[j]) + 0.03), U(b[i], g(b[i]) + 0.03)], 0xa8a39a, (0, 0, 1), lit=True)
    y = g(C) + 0.2; k.lathe('concrete', *PL.uv(C), [(0.42, y - 0.15), (0.42, y + 0.12), (0.12, y + 0.13)], 0xa8a39a, 12); k.lathe('metal', *PL.uv(C), [(0.13, y), (0.11, y + 4.5), (0.07, y + 11.0)], ST, 10)
    for i in range(3):
        t = 0.5 + i * 2 * math.pi / 3; c, s = math.cos(t), math.sin(t); q = lambda r, h, o=0.0: U((C[0] + c * r - s * o, C[1] + s * r + c * o), y + h)
        k.tube('metal', [q(0, 10.7), q(0.5, 11.15), q(1.3, 11.45)], 0.04, ST, 6); P = [(1.2, -0.14), (2.05, -0.11), (2.05, 0.11), (1.2, 0.14)]
        k.face('metal', [q(r, 11.56, o) for r, o in P], 0x8b8f94, (0, 0, 1), lit=True); k.face('lamp', [q(r, 11.44, o) for r, o in P], 0xfff0d2, (0, 0, -1), lit=True)
        for (r0, o0), (r1, o1) in zip(P, P[1:] + P[:1]): k.face('metal', [q(r0, 11.44, o0), q(r1, 11.44, o1), q(r1, 11.56, o1), q(r0, 11.56, o0)], 0x8b8f94, (c * (r0 + r1 - 3.2) - s * (o0 + o1), s * (r0 + r1 - 3.2) + c * (o0 + o1), 0))
    k.lathe('metal', *PL.uv(C), [(0.14, y + 2.55), (0.5, y + 2.75), (0.55, y + 2.95)], 0x6b7a5c, 10, False); u, v = PL.uv(C); blooms(k, u - 0.5, u + 0.5, v - 0.5, v + 0.5, y + 2.86, (0xe39ab0, 0xd2566a, 0xf0d9e0), 5, 0.14); sprays(k, u, v, y + 2.55, 0.42, 0.62, 0x7d9a68, 3, 3, soft_=0.4)
    def arrows(t):                                                    # (the red and white arrows, seen by who comes in from the bearing t)
        c, s = math.cos(t), math.sin(t); e = Kit(k.y0, 7); at = (C[0] + c * 2.3, C[1] + s * 2.3); yy = g(at) + 0.2
        for a in (-0.85, 0.85): e.box('metal', a - 0.03, a + 0.03, -0.03, 0.03, -0.2, 1.4, ST, 'b')
        e.box('metal', -1.1, 1.1, 0.03, 0.06, 0.95, 1.4, 0xf2efe8, '')
        for i in range(4):
            a = -1.05 + 0.55 * i
            for h0, h1, s0, s1 in ((0.97, 1.175, 0.0, 0.2), (1.175, 1.38, 0.2, 0.0)): e.face('metal', [(a + s0, 0.064, h0), (a + s0 + 0.26, 0.064, h0), (a + s1 + 0.26, 0.064, h1), (a + s1, 0.064, h1)], RED, (0, 1, 0), lit=True)
        lay(k, e, PL.uv(at), (s, -c), yy)
    for t in (math.atan2(-3.4, -15.2), math.atan2(-9.0, 12.0), math.atan2(10.0, 13.5)): arrows(t)
    def keep(at, to):                                                 # (a striped post with the blue arrow on an island's nose, facing who comes)
        d = np.array(to, float) - at; d /= np.hypot(*d); e = Kit(k.y0, 6)
        for i in range(5): e.lathe('metal', 0, 0, [(0.13, 0.02 + 0.17 * i), (0.13, 0.19 + 0.17 * i)], (0x4a78c2, 0xf2efe8)[i % 2], 10)
        e.box('metal', -0.02, 0.02, -0.02, 0.02, 0.85, 1.05, ST, ''); n = 14; P = [(0.3 * math.cos(2 * math.pi * i / n), 0.03, 1.3 + 0.3 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(1, n - 1): e.face('metal', [P[0], P[i], P[i + 1]], 0x4a78c2, (0, 1, 0), lit=True); e.face('metal', [(p[0], 0.0, p[2]) for p in (P[0], P[i], P[i + 1])], 0x9aa0a4, (0, -1, 0))
        w = 0.05; q = lambda a, b: (a * math.cos(-0.8) - b * math.sin(-0.8), 0.036, 1.3 + a * math.sin(-0.8) + b * math.cos(-0.8))
        for T in ([(-0.2, -w), (0.06, -w), (0.06, w), (-0.2, w)], [(0.04, -0.13), (0.22, 0.0), (0.04, 0.13)]): e.face('metal', [q(*p) for p in T], 0xf5f3ee, (0, 1, 0), lit=True)
        lay(k, e, PL.uv(at), (d[1], -d[0]), g(at) + 0.08)
    for at, to in (((15655.4, 2534.6), (15640, 2530)), ((15682.6, 2528.7), (15700, 2521)), ((15683.7, 2546.9), (15697, 2562))): keep(at, to)
    # the park
    PAV = 0xb98476; hub = Polygon([(15661.2, 2495.2), (15671.6, 2502.0), (15671.4, 2506.6), (15667.0, 2512.4), (15664.0, 2513.2), (15655.8, 2509.2), (15654.6, 2503.2)]); bed = shapely.Point(15662.7, 2504.3).buffer(2.7, 6)
    ways = [LineString(p).buffer(0.95, cap_style=2) for p in ([(15606.0, 2497.2), (15656.0, 2503.9)], [(15669.6, 2501.6), (15703.0, 2479.4)], [(15670.0, 2506.0), (15709.0, 2512.0)], [(15657.0, 2508.5), (15642.0, 2518.4)], [(15661.8, 2497.0), (15660.2, 2486.5)])]
    drape(k, PL, 'setts', unary_union([hub, *ways]).difference(bed), PAV, 0.045); rim = list(bed.exterior.coords)[:-1]; n = len(rim); inn = list(shapely.Point(15662.7, 2504.3).buffer(2.45, 6).exterior.coords)[:-1]
    for i in range(n):
        j = (i + 1) % n; a, b, c, d = rim[i], rim[j], inn[j], inn[i]; h = 0.34; k.face('ashlar', [U(a, g(a)), U(b, g(b)), U(b, g(b) + h), U(a, g(a) + h)], 0xb5ada0, (a[0] - 15662.7, a[1] - 2504.3, 0)); k.face('ashlar', [U(a, g(a) + h), U(b, g(b) + h), U(c, g(c) + h), U(d, g(d) + h)], 0xc3bbae, (0, 0, 1), lit=True); k.face('ashlar', [U(d, g(d) + 0.2), U(c, g(c) + 0.2), U(c, g(c) + h), U(d, g(d) + h)], 0xa39b8f, (15662.7 - d[0], 2504.3 - d[1], 0))
        k.face('plaster', [U(d, g(d) + 0.24), U(c, g(c) + 0.24), U((15662.7, 2504.3), g((15662.7, 2504.3)) + 0.34)], 0x6a5a48, (0, 0, 1))
    u, v = PL.uv((15662.7, 2504.3)); yb = g((15662.7, 2504.3)) + 0.26
    for i, (r, cols) in enumerate(((2.05, (0xe3a0b4, 0xf0dce2)), (1.35, (0xd8667a, 0xe08a6a)), (0.6, (0xefd27e, 0xf3e6b8)))):
        m = round(2 * math.pi * r / 0.42)
        for j in range(m): t = 2 * math.pi * (j + 0.3 * i) / m; blooms(k, u + r * math.cos(t) - 0.2, u + r * math.cos(t) + 0.2, v + r * math.sin(t) - 0.2, v + r * math.sin(t) + 0.2, yb, cols, 40 * i + j, 0.2)
    sprays(k, u, v, yb - 0.05, 1.5, 0.42, 0x6f8f62, 8, 6)
    for x, z in ((15617.8, 2496.9), (15625.2, 2501.6), (15632.0, 2498.9), (15639.0, 2503.4), (15646.0, 2500.8), (15652.6, 2505.2), (15673.2, 2497.4), (15678.6, 2497.4), (15684.4, 2490.0), (15690.4, 2489.6), (15696.4, 2482.0), (15702.2, 2481.8), (15674.2, 2504.9), (15680.6, 2509.3), (15687.6, 2507.0), (15694.6, 2511.4), (15701.6, 2509.2), (15653.4, 2508.9), (15648.2, 2515.8), (15641.8, 2516.6), (15659.4, 2491.6), (15662.5, 2487.0)):
        y = g((x, z)); q = PL.uv((x, z)); k.lathe('metal', *q, [(0.07, y - 0.15), (0.07, y + 0.68)], 0x4f525a, 8); k.lathe('milk', *q, [(0.065, y + 0.68), (0.065, y + 0.86)], 0xf4ead0, 8, False); k.lathe('metal', *q, [(0.1, y + 0.86), (0.1, y + 0.9), (0.0, y + 0.95)], 0x4f525a, 8)
    for x, z in ((15657.6, 2500.4), (15666.6, 2499.6), (15670.4, 2504.2), (15666.0, 2511.0), (15658.9, 2509.6)):          # (benches that look at the bed)
        d = np.array((15662.7 - x, 2504.3 - z)); d /= np.hypot(*d); e = Kit(k.y0, 9)
        for q in (-0.75, 0.75): e.box('metal', q - 0.03, q + 0.03, -0.25, 0.25, 0.36, 0.42, 0x4a4850, ''); [e.box('metal', q - 0.03, q + 0.03, a, a + 0.05, -0.05, 0.36, 0x4a4850, 't') for a in (-0.22, 0.18)]; e.box('metal', q - 0.03, q + 0.03, -0.3, -0.24, 0.4, 0.88, 0x4a4850, '')
        for i in range(4): e.box('wood', -0.95, 0.95, -0.2 + 0.115 * i, -0.105 + 0.115 * i, 0.42, 0.46, 0xa8815e, '')
        for h in (0.58, 0.75): e.box('wood', -0.95, 0.95, -0.24, -0.205, h, h + 0.1, 0xa8815e, '')
        lay(k, e, PL.uv((x, z)), (d[1], -d[0]), g((x, z)) + 0.05)
    # the yard on Lai: four old brown boards from post to post
    FP = [(15661.2, 2359.4), (15661.8, 2366.6), (15663.3, 2377.2), (15664.5, 2384.3), (15644.9, 2386.5), (15643.5, 2377.6), (15641.4, 2366.4)]; rnd = np.random.default_rng(4); BW = 0x86695a
    for p, q in zip(FP, FP[1:]):
        m = max(1, round(math.dist(p, q) / 2.6)); T = [mid(p, q, i / m) for i in range(m + 1)]; d = np.array(q) - p; d /= np.hypot(*d); o = np.array((-d[1], d[0]))
        for i, t in enumerate(T):
            if i == m and q != FP[-1]: continue
            y = g(t); e = Kit(k.y0, 3); e.box('wood', -0.06, 0.06, -0.06, 0.06, -0.3, 1.2 + rnd.uniform(-0.03, 0.05), dim(BW, rnd.uniform(0.8, 0.95)), 'b'); lay(k, e, PL.uv(t), tuple(d), y)
        for a, b in zip(T, T[1:]):
            for h in (0.2, 0.47, 0.74, 1.01):
                c = mixed(dim(BW, rnd.uniform(0.85, 1.12)), 0x9a9a8a, rnd.uniform(0, 0.4)); s0, s1 = rnd.uniform(-0.025, 0.025), rnd.uniform(-0.025, 0.025); A, B_ = np.array(a) + o * 0.075, np.array(b) + o * 0.075; ya, yb_ = g(a) + h + s0, g(b) + h + s1; w = o * 0.028
                for z in (1, -1): k.face('wood', [U(A + w * z, ya), U(B_ + w * z, yb_), U(B_ + w * z, yb_ + 0.13), U(A + w * z, ya + 0.13)], c, (o[0] * z, o[1] * z, 0))
                k.face('wood', [U(A + w, ya + 0.13), U(B_ + w, yb_ + 0.13), U(B_ - w, yb_ + 0.13), U(A - w, ya + 0.13)], dim(c, 1.05), (0, 0, 1))
        c = mid(p, q); PL.block(*c, math.atan2(d[1], d[0]), math.dist(p, q), 0.16, g(c) - 0.6, g(c) + 1.1)
    k.shade(0.9, 20, 0.7); PL.save({'maa': k})


ALL = ('yleviste12', 'rimi', 'park')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
