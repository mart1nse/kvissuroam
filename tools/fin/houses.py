#!/usr/bin/env python3
"""Hämeenlinna's houses with their real roofs, in place of the bake's flat-topped blocks (22 Dec 2026, Martin: "go all in
on the city aswell and start doing the whole city, use blender for immersion").

  python3 tools/fin/houses.py [workers]        (FIN_HOUSES = the scratch folder, below; after tools/fin/bake.py)

It rewrites only the houses of public/data/hml/sec/*.kvs (the ground, the surfaces and the trees stay as they are, byte
for byte) and can be run again as often as wanted: which houses there are, where they stand, their foot and their roof's
colour are read from the squares, and all the rest is worked out anew.
What it reads, all open data (credits in tools/fin/README.md), none of it in the build:
  mtk/<sheet>/r_<sheet>_p.shp   the Topographic Database's footprints
  ryhti/pts.json                the building register: [x, z, use, year, floors, facade, floor area, built how]
  lid.npy                       the 2008 laser scan's returns over the ground: x, z, height (N2000), game metres (scan.py)
  looks.txt, plans.txt, roofs.txt, house-colours.json   beside this file: how the houses built since 1990 look (`styles`)
What comes out of it for each house:
  - its footprint cut into the rectangles it is made of (an L is two), each with the roof that fits the scan's points
    best: flat, a gable along or across it, a hip, or one slope; a wing's roof runs into the main one's ridge
  - walls to the eaves, gables, roofs with their overhang, boards along the edges, a chimney
  - what kind of house it is (RECIPES), its floors, which wall has its door, its balconies or its shop windows
The record a corner's `kind` byte keeps: the part in its low three bits, the recipe over them.
  parts: 0 plain wall, 1 roof, 2 wall with windows, 3 trim in its own colour, 4 gable, 5 wall with the door,
         6 wall with balconies, 7 wall over shop windows.
A wall's floors are in its normal's y (a number of 127ths, always under 32: no roof, no slope).
A wall is always two triangles: foot left, foot right, top right; foot left, top right, top left (seen from outside).
The second one's normal's y says the wall's second colour (TWO, 1 to 31; 0 none): over 0 the storeys over the ground floor
have it, under 0 the boarded or painted fields between the windows.
The game's side of it is src/world/hml/houses.js.
"""
import gzip
import json
import math
import os
import struct
import sys
from multiprocessing import Pool

import mapbox_earcut as earcut
import numpy as np
import shapefile
from scipy.spatial import cKDTree
from shapely import affinity, contains_xy
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', '..', 'public', 'data', 'hml')
SRC = os.environ.get('FIN_HOUSES', '/tmp/fin')
E0, N0, H0, GRID0, S = 360365.0, 6765950.0, 100.0, -800.0, 640.0

# ---- the kinds of house. eaves: the roof's reach past the wall; edge: the board along it; fh: a storey
RECIPES = ['shed', 'villa', 'rinta', 'brick', 'modern', 'mbrick', 'oldblock', 'fifties', 'element', 'eighties', 'newblock', 'hall', 'public', 'church', 'office',
           'board', 'batten', 'boardd', 'battend', 'rend', 'rendd', 'mbrickd']
# (the last seven are the houses built since 1990, by their walls and windows: level or upright boards with white casings,
# the same with slim dark frames, render with white and with dark frames, brick with dark frames; white-framed brick is mbrick)
NEW = {'b': ('board', 'boardd'), 'u': ('batten', 'battend'), 'r': ('rend', 'rendd'), 'k': ('mbrick', 'mbrickd'), 'v': ('villa', 'villa')}
SMALL = ('villa', 'rinta', 'brick', 'modern', 'mbrick', 'board', 'batten', 'boardd', 'battend', 'rend', 'rendd', 'mbrickd')
R = {n: i for i, n in enumerate(RECIPES)}
# a wall's second colour, by number (src/world/hml/houses.js has the same list): less red and less blue than by day, as
# the evening's light gives both back (TWO_REAL in `paint` below: the colours by day)
TWO = [None, 'ecece8', 'ece4d0', 'd8bc98', 'd6ac6c', 'dcb85c', 'c0896e', 'ae8858', 'a0805a', 'a07a64', '96695a', '8e4e46', '7e5a4c', '6a4a42', '75604c', '66574a', '4c423c', 'a8a46c', 'a0a2a4', '9cb2c8', '929088', '706e6a', '444444', '2e2d2c', '363e4c', 'd0d8d6', '8e7466', '5a4e46', '7a604c']
EAVES = dict(shed=0.25, villa=0.5, rinta=0.4, brick=0.65, modern=0.5, mbrick=0.5, oldblock=0.4, fifties=0.45, element=0.12, eighties=0.4, newblock=0.1, hall=0.12, public=0.2, church=0.4, office=0.1, board=0.55, batten=0.55, boardd=0.4, battend=0.4, rend=0.5, rendd=0.35, mbrickd=0.4)
EDGE = dict(shed=0.14, villa=0.2, rinta=0.18, brick=0.32, modern=0.2, mbrick=0.22, oldblock=0.28, fifties=0.25, element=0.45, eighties=0.3, newblock=0.35, hall=0.35, public=0.45, church=0.3, office=0.5, board=0.22, batten=0.22, boardd=0.2, battend=0.2, rend=0.22, rendd=0.2, mbrickd=0.2)
FH = dict(shed=2.4, villa=3.0, rinta=2.7, brick=2.75, modern=2.8, mbrick=2.8, oldblock=3.4, fifties=2.9, element=2.8, eighties=2.9, newblock=3.0, hall=5.0, public=3.5, church=6.0, office=3.4, board=2.8, batten=2.8, boardd=2.85, battend=2.85, rend=2.8, rendd=2.9, mbrickd=2.85)
# the walls' colours a kind has where no street photograph has said (tools/realism/colours.py says it for many)
PAL = dict(
    shed=[(140, 86, 72), (168, 150, 120), (196, 190, 176), (120, 92, 70), (206, 190, 150), (150, 146, 138)],
    villa=[(224, 196, 130), (232, 216, 168), (236, 230, 212), (178, 186, 184), (190, 198, 172), (218, 188, 160), (146, 90, 74), (206, 200, 186)],
    rinta=[(236, 232, 218), (232, 216, 168), (222, 200, 150), (196, 204, 182), (188, 196, 202), (206, 200, 188), (214, 184, 150), (150, 92, 76)],
    brick=[(150, 88, 68), (166, 104, 80), (226, 220, 206), (214, 204, 184), (138, 80, 62), (206, 186, 150)],
    modern=[(232, 226, 210), (222, 206, 166), (196, 200, 198), (214, 196, 172), (176, 170, 160), (238, 236, 228), (152, 96, 80), (188, 196, 178)],
    mbrick=[(172, 110, 84), (214, 196, 164), (226, 216, 198), (186, 130, 98), (150, 92, 72)],
    oldblock=[(232, 214, 170), (226, 204, 182), (222, 206, 160), (214, 200, 184), (206, 190, 160), (236, 226, 204)],
    fifties=[(226, 208, 168), (218, 196, 164), (210, 188, 150), (222, 214, 196), (206, 176, 146), (200, 196, 178)],
    element=[(214, 212, 204), (226, 222, 212), (196, 190, 180), (206, 196, 176), (178, 116, 90), (220, 214, 196)],
    eighties=[(176, 106, 82), (160, 92, 70), (206, 180, 142), (190, 128, 98), (222, 208, 184)],
    newblock=[(232, 230, 224), (222, 214, 200), (200, 198, 192), (188, 124, 98), (236, 232, 220), (170, 168, 164)],
    hall=[(202, 204, 204), (186, 190, 194), (216, 212, 200), (170, 176, 184), (160, 96, 76), (196, 186, 166)],
    public=[(172, 104, 82), (206, 198, 184), (216, 208, 190), (184, 176, 164), (224, 220, 210), (154, 92, 72)],
    church=[(232, 222, 196), (226, 214, 186)],
    office=[(214, 214, 210), (196, 196, 192), (86, 88, 94)])
TRIMS = dict(shed=(214, 208, 196), villa=(238, 234, 222), rinta=(236, 232, 222), brick=(92, 72, 62), modern=(236, 234, 228), mbrick=(232, 228, 218),
             oldblock=(222, 212, 192), fifties=(226, 218, 200), element=(120, 120, 122), eighties=(224, 220, 210), newblock=(96, 98, 102), hall=(120, 124, 130), public=(110, 108, 108), church=(236, 230, 214), office=(74, 76, 80),
             board=(240, 239, 233), batten=(240, 239, 233), boardd=(66, 68, 72), battend=(66, 68, 72), rend=(236, 234, 228), rendd=(66, 68, 72), mbrickd=(60, 60, 62))


# The centre's houses as the street photographs show them (Mapillary, 2017 to 2021, looked at one by one on 21 Dec 2026):
# [a point in the house, its floors, office (bands of glass) / brick / None as the register has it, the wall's colour, shops]
LOOKS = [
    (2548, 994, 6, None, (236, 226, 194), True),
    (2611, 932, 6, 'office', (86, 88, 94), True),
    (2515, 828, 3, None, (234, 216, 162), False),
    (2562, 809, 8, 'office', (232, 234, 236), True),
    (2478, 840, 4, 'office', (74, 80, 92), True),
    (2629, 899, 5, 'office', (186, 186, 184), True),
    (2473, 950, 3, 'brick', (140, 72, 52), True),
    (2491, 1003, 5, None, (232, 220, 168), True),
    (2482, 998, 5, None, (228, 214, 160), True),
    (2446, 889, 7, None, (160, 142, 126), True),
    (2646, 920, 6, 'office', (210, 212, 214), True),
    (2553, 1028, 6, None, (196, 190, 178), True),
    (2507, 1040, 5, None, (236, 234, 228), True),
    (2441, 999, 5, None, (224, 214, 190), True),
    (2422, 958, 3, 'office', (226, 226, 222), True),
    (2437, 839, 5, 'office', (214, 216, 218), True),
    (2712, 961, 3, None, (205, 180, 140), True),
    (2527, 1083, 8, None, (200, 200, 198), True),
    (2462, 1062, 5, 'office', (196, 192, 184), True),
    (2411, 1009, 5, 'office', (228, 228, 226), True),
    (2456, 796, 4, 'office', (214, 212, 206), True),
    (2502, 763, 5, 'office', (222, 224, 224), True),
    (2641, 768, 5, 'office', (72, 110, 180), True),
    (2387, 868, 4, 'office', (170, 172, 172), True),
    (2553, 745, 5, 'office', (70, 100, 175), True),
    (2486, 1105, 8, None, (190, 182, 168), True),
    (2420, 797, 6, None, (226, 222, 210), True),
    (2751, 903, 5, 'brick', (150, 70, 50), True),
    (2583, 735, 5, 'office', (235, 238, 242), True),
    (2362, 885, 5, None, (216, 216, 212), True),
    (2764, 939, 4, 'brick', (120, 58, 44), True),
    (2757, 989, 6, None, (190, 180, 110), True),
    (2379, 806, 5, None, (232, 232, 228), True),
    (2763, 843, 3, None, (214, 176, 70), True),
    (2338, 938, 5, None, (196, 196, 190), True),
    (2777, 864, 6, 'office', (80, 80, 84), True),
    (2740, 790, 5, None, (214, 196, 160), True),
]


def recipe(use, year, floors, mat, lk, area):
    """The kind of house: the register's use, year and facade, or the map's class where the register has none."""
    if use is None:
        use = {42211: 'Pientalo', 42212: 'Pientalo', 42210: 'Pientalo', 42231: 'Vapaa-ajan asuinrakennus', 42232: 'Vapaa-ajan asuinrakennus'}.get(lk)
        if use is None:
            use = 'Kerrostalo' if False else 'Julkinen rakennus' if lk in (42221, 42222, 42220) else 'hall' if lk in (42241, 42242, 42240) else 'church' if lk in (42251, 42270) else 'Talousrakennus'
    y = year or 1975
    if lk == 42270:
        return 'church'
    if use in ('Talousrakennus', 'Saunarakennus'):
        return 'hall' if area > 260 else 'shed'
    if use == 'Vapaa-ajan asuinrakennus':
        return 'villa' if y < 1960 else 'modern' if area > 45 else 'shed'
    if use == 'Pientalo':
        if area < 28:
            return 'shed'
        if y <= 1939:
            return 'villa'
        if y <= 1959:
            return 'rinta'
        if y <= 1989:
            return 'modern' if mat == 'Puu' and y > 1978 else 'brick'
        return 'mbrick' if mat == 'Tiili' else 'modern'
    if use == 'Kerrostalo':
        if mat == 'Puu' and (floors or 2) <= 2:
            return 'villa' if y < 1960 else 'modern'
        return 'oldblock' if y <= 1945 else 'fifties' if y <= 1961 else 'element' if y <= 1979 else 'eighties' if y <= 1999 else 'newblock'
    if use == 'Julkinen rakennus':
        return 'oldblock' if y <= 1945 and mat != 'Puu' else 'villa' if y <= 1945 else 'public'
    # offices, works, halls
    if lk in (42221, 42222) or (floors or 1) >= 2:
        return 'oldblock' if y <= 1945 and area < 1500 else 'public'
    return 'hall' if area > 90 else 'shed'


# ---------------------------------------------------------------- a footprint's rectangles
def main_axis(ring):
    d = np.diff(np.vstack([ring, ring[:1]]), axis=0)
    L = np.hypot(d[:, 0], d[:, 1])
    a = np.arctan2(d[:, 1], d[:, 0])
    # (the walls' directions four times over, so a right angle is no turn)
    t = np.angle(np.sum(L * L * np.exp(4j * a))) / 4
    return t


def cuts(v, w, tol=0.7):
    """The lines a footprint's corners stand on along one axis; of those close together the one with the most wall."""
    o = np.argsort(v)
    out, grp = [], [o[0]]
    for i in o[1:]:
        if v[i] - v[grp[0]] < tol:
            grp.append(i)
        else:
            out.append(grp)
            grp = [i]
    out.append(grp)
    r = []
    for g in out:
        best = max(g, key=lambda i: w[i])
        r.append(v[best])
    return np.array(r)


def rects(ring, area):
    """[(u0, u1, v0, v1)] in the footprint's own axes, the biggest first, and how much of it they cover."""
    t = main_axis(ring)
    c, s = math.cos(t), math.sin(t)
    q = np.stack([ring[:, 0] * c + ring[:, 1] * s, -ring[:, 0] * s + ring[:, 1] * c], 1)
    nx = np.roll(q, -1, 0)
    ex = np.abs(nx - q)
    # how much wall stands on a corner's u (walls along v) and v (walls along u)
    wu = np.where(ex[:, 0] < 0.35 * ex[:, 1], ex[:, 1], 0)
    wv = np.where(ex[:, 1] < 0.35 * ex[:, 0], ex[:, 0], 0)
    us = cuts(q[:, 0], wu + np.roll(wu, 1))
    vs = cuts(q[:, 1], wv + np.roll(wv, 1))
    poly = Polygon(q)
    if len(us) < 2 or len(vs) < 2 or len(us) > 40 or len(vs) > 40:
        return t, [], 0.0
    nu, nv = len(us) - 1, len(vs) - 1
    full = np.zeros((nu, nv))
    A = np.zeros((nu, nv))
    # (a few points a cell say how much of it is house)
    for i in range(nu):
        for j in range(nv):
            gu = us[i] + (us[i + 1] - us[i]) * np.array([0.12, 0.37, 0.63, 0.88])
            gv = vs[j] + (vs[j + 1] - vs[j]) * np.array([0.12, 0.37, 0.63, 0.88])
            X, Y = np.meshgrid(gu, gv)
            full[i, j] = contains_xy(poly, X.ravel(), Y.ravel()).mean()
            A[i, j] = (us[i + 1] - us[i]) * (vs[j + 1] - vs[j])
    inside = full > 0.55
    left = inside.copy()
    out = []
    I = np.zeros((nu + 1, nv + 1))
    I[1:, 1:] = np.cumsum(np.cumsum(~inside, 0), 1)
    for _ in range(5):
        if A[left].sum() < max(0.05 * area, 4.0):
            break
        J = np.zeros((nu + 1, nv + 1))
        J[1:, 1:] = np.cumsum(np.cumsum(A * left, 0), 1)
        best, bs = None, 0
        for i0 in range(nu):
            for i1 in range(i0 + 1, nu + 1):
                bad = I[i1] - I[i0]
                gain = J[i1] - J[i0]
                for j0 in range(nv):
                    for j1 in range(j0 + 1, nv + 1):
                        if bad[j1] - bad[j0] > 0:
                            break
                        g = gain[j1] - gain[j0]
                        lu, lv = us[i1] - us[i0], vs[j1] - vs[j0]
                        if min(lu, lv) < 1.8:
                            g *= 0.3
                        sc = g + 0.08 * lu * lv
                        if sc > bs and g > 0:
                            bs, best = sc, (i0, i1, j0, j1)
        if best is None:
            break
        i0, i1, j0, j1 = best
        if A[i0:i1, j0:j1][left[i0:i1, j0:j1]].sum() < max(0.04 * area, 3.0):
            break
        left[i0:i1, j0:j1] = False
        out.append((us[i0], us[i1], vs[j0], vs[j1]))
    if not out:
        return t, [], 0.0
    U = unary_union([box(a, c_, b, d) for a, b, c_, d in out])
    iou = U.intersection(poly).area / U.union(poly).area
    return t, out, iou


# ---------------------------------------------------------------- the roof over a rectangle
def irls(M, z, it=6):
    w = np.ones(len(z))
    x = None
    for _ in range(it):
        W = w[:, None]
        try:
            x = np.linalg.lstsq(M * W, z * w, rcond=None)[0]
        except np.linalg.LinAlgError:
            return None, 9.0
        r = z - M @ x
        # (what stands over a roof is a crown, a chimney or a mast: it counts for less than what lies under it)
        k = np.where(r > 0, 0.25, 0.35)
        w = 1.0 / np.maximum(1.0, np.abs(r) / k)
    r = np.abs(z - M @ x)
    return x, float(np.mean(np.minimum(r, 1.5)))


def fit(u, v, z, a, b):
    """u, v: the points from the rectangle's middle, a >= b its halves. {type, c (ridge or level), s (slope)}"""
    o = np.ones(len(z))
    res = {}
    x, e = irls(o[:, None], z)
    res['flat'] = (e, x[0], 0.0)
    for name, f in (('gable', np.abs(v)), ('cross', np.abs(u)), ('hip', np.maximum(np.abs(v), np.abs(u) - (a - b))), ('shedv', v), ('shedu', u)):
        x, e = irls(np.stack([o, -f], 1), z)
        if x is None:
            continue
        s = x[1]
        if name[:4] != 'shed' and not 0.05 < s < 1.9:
            continue
        if name[:4] == 'shed' and not 0.04 < abs(s) < 0.7:
            continue
        res[name] = (e, x[0], s)
    # a simpler roof unless another fits clearly better
    pen = dict(flat=0.0, gable=0.05, cross=0.09, hip=0.10, shedv=0.09, shedu=0.12)
    n = max(0.6, min(1.0, 40 / max(len(z), 1)))
    best = min(res, key=lambda k: res[k][0] + pen[k] * n)
    return best, res[best]


# ---------------------------------------------------------------- one house's triangles
class Out:
    def __init__(self):
        self.p, self.n, self.c, self.k = [], [], [], []

    def tri(self, a, b, c, col, kind, ny=None):
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
        if l < 2e-3:
            return
        n = [n[0] / l, n[1] / l, n[2] / l]
        if ny is not None:
            n[1] = ny / 127
        self.p.append((a, b, c)); self.n.append(n); self.c.append(col); self.k.append(kind)

    def quad(self, a, b, c, d, col, kind, ny=None, ny2=None):
        self.tri(a, b, c, col, kind, ny)
        self.tri(a, c, d, col, kind, ny if ny2 is None else ny2)


def hexc(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    return tuple(max(0, min(255, c[i] * f)) for i in range(3))


def scanned(h):
    """whether the 2008 scan's returns are this house's: not a later one's, with bare ground there then or a wood's crowns
    (553 sheds stood as towers of up to 23 m by the crowns before, 23 Dec 2026)"""
    P, name = h['pts'], h['rec']
    if P is None or len(P) < max(6, 0.18 * h['area']) or (h['year'] or 0) >= 2008:
        return False
    tall = 5.4 if name == 'shed' else 10.8 if name == 'villa' else 9.4 if name in SMALL else 1e9
    if np.percentile(P[:, 2], 70) < h['base'] + 1.9:
        return False
    return np.percentile(P[P[:, 2] > h['base'] + 1.6, 2], 50) < h['ground'] + tall


def build(h):
    """h: dict(ring, base, roof, rec, floors, year, pts, roads, seed, centre) -> arrays for the square's file"""
    ring, base, name = h['ring'], h['base'], h['rec']
    rid = R[name] << 3
    area = h['area']
    pal = PAL.get(name) or PAL['modern']
    wall = h.get('wall') or pal[h['seed'] % len(pal)]
    trim = TRIMS[name]
    two, over = h.get('two') or 0, h.get('over')
    roofc = h['roof']
    eo, ed, fh = EAVES[name], EDGE[name], FH[name]
    foot = base - 2.0
    g1 = h['ground']                                   # the highest ground round it: its floor stands on that
    plinth = 0.12 if name in ('shed', 'hall') else 0.45
    o = Out()
    t, rs, iou = rects(ring, area)
    c, s = math.cos(t), math.sin(t)
    back = lambda u, v: (u * c - v * s, u * s + v * c)
    P = h['pts']
    enough = scanned(h)
    floors = h['floors']
    level = None                                       # eaves over the foot, for houses the scan does not know
    if not enough:
        n = floors or (1 if name in ('shed', 'hall', 'brick', 'mbrick') or R[name] >= R['board'] else 2 if name in ('villa', 'rinta', 'modern', 'public') else 3)
        level = g1 + plinth + n * fh + (0.1 if name != 'shed' else 0)
    if not rs or iou < 0.72:
        rs = []
    out = []                                           # the rectangles with their roofs
    if enough:
        pu, pv = P[:, 0] * c + P[:, 1] * s, -P[:, 0] * s + P[:, 1] * c
        used = np.zeros(len(P), bool)
    for i, (u0, u1, v0, v1) in enumerate(rs):
        sw = (v1 - v0) > (u1 - u0)
        a, b = max(u1 - u0, v1 - v0) / 2, min(u1 - u0, v1 - v0) / 2
        mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
        r = dict(a=a, b=b, mu=mu, mv=mv, sw=sw, box=(u0, u1, v0, v1))
        got = None
        if enough:
            m = (pu > u0 + 0.15) & (pu < u1 - 0.15) & (pv > v0 + 0.15) & (pv < v1 - 0.15)
            m2 = m & ~used
            if m2.sum() < 6 and i == 0:
                m2 = m
            if m2.sum() >= 6:
                q = P[m2]
                zz = q[:, 2]
                lo = zz > base + 1.6
                if lo.sum() >= 6:
                    du, dv = pu[m2][lo] - mu, pv[m2][lo] - mv
                    if sw:
                        du, dv = dv, -du
                    ty, (e, ridge, sl) = fit(du, dv, zz[lo], a, b)
                    got = (ty, ridge, sl, e)
                    if i and sl > 1.3 and name in SMALL:             # (a wing steeper than any roof: a crown or a dormer in its returns)
                        got = None
                    elif name == 'shed' and ridge > g1 + 6.6:          # (a crown over it, still)
                        got, level = None, g1 + plinth + fh
            used |= m
        if got is None:
            if i and out:
                m0 = out[0]
                ty, sl = ('flat', 0.0) if m0['ty'] == 'flat' else ('gable', max(0.25, min(1.0, abs(m0['s']))))
                eav = m0['eav'] if enough else level
                got = (ty, eav + sl * b, sl, 1.0)
            else:
                flat = name in ('element', 'newblock', 'hall', 'public', 'office') or area > 900
                sl = 0.0 if flat else dict(villa=0.7, rinta=1.0, brick=0.33, modern=0.45, mbrick=0.4, shed=0.4).get(name, 0.45)
                eav = level if level is not None else max(base + 2.4, h['top'] - sl * b * 0.6)
                got = ('flat', eav, 0.0, 1.0) if flat else ('gable', eav + sl * b, sl, 1.0)
                if h.get('cover') and area < 900 and (not flat or h['cover'][0] == 'shedv'):
                    # (as the air photo or its district's guide has it; one slope is highest on its sunny side)
                    ty, sl = h['cover']
                    if ty == 'cross' and a > 1.5 * b:
                        sl = min(sl, 0.3)
                    if ty == 'shedv':
                        across = (-math.sin(t), math.cos(t)) if not sw else (-math.cos(t), -math.sin(t))
                        got = (ty, eav + sl * b, -sl if across[1] > -0.2 else sl, 1.0)
                    else:
                        got = (ty, eav + sl * (a if ty == 'cross' else b), sl, 1.0)
        ty, ridge, sl, e = got
        reach = dict(flat=0, gable=b, cross=a, hip=b, shedv=b, shedu=a)[ty]
        eav = ridge - abs(sl) * reach
        # (a steep little roof fitted to a crown over it: no eaves under a door's height)
        low = g1 + (1.9 if name == 'shed' else 2.3)
        if eav < low:
            if ty != 'flat' and ridge > low + 0.4:
                sl = math.copysign(max(0.12, (ridge - low) / max(reach, 0.5)), sl)
            else:
                ty, sl = 'flat', 0.0
                ridge = max(ridge, low)
            eav = low if ty != 'flat' else ridge
        r.update(ty=ty, ridge=ridge, s=sl, eav=eav, err=e)
        out.append(r)
    if out:
        m0 = out[0]
        # walls that end on whole storeys where the scan is within reach of it, and wings level with the main house
        n = floors
        if enough and name not in ('hall', 'church'):
            span = m0['eav'] - g1 - plinth
            if not n or abs(span / n - fh) > 1.1:
                n = max(1, round(span / fh))
        n = n or 1
        for r in out[1:]:
            if abs(r['eav'] - m0['eav']) < 0.7:
                d = m0['eav'] - r['eav']
                r['eav'] += d; r['ridge'] += d
        floors = int(max(1, min(24, n)))
        eav0 = m0['eav']
    else:
        eav0 = level if level is not None else (float(np.percentile(P[:, 2], 55)) if enough else h['top'])
        eav0 = min(max(eav0, g1 + 2.4), g1 + (4.5 if name == 'shed' else 1e3))
        floors = int(max(1, min(24, floors if floors and abs((eav0 - g1 - plinth) / floors - fh) < 1.1 else round((eav0 - g1 - plinth) / fh))))
    if name in ('shed', 'hall', 'church') and not (name == 'hall' and h['floors'] and h['floors'] > 1):
        floors = 1
    # ---- walls: the footprint's own edges, each as high as the rectangle it belongs to
    k = len(ring)
    edges = []
    for i in range(k):
        a_, b_ = ring[i], ring[(i + 1) % k]
        L = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        if L < 0.12:
            continue
        mx, mz = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
        nx, nz = -(b_[1] - a_[1]) / L, (b_[0] - a_[0]) / L          # outward (the ring runs so)
        top, own = eav0, None
        if out:
            iu, iv = (mx - nx * 0.4) * c + (mz - nz * 0.4) * s, -(mx - nx * 0.4) * s + (mz - nz * 0.4) * c
            bd = 1e9
            for r in out:
                u0, u1, v0, v1 = r['box']
                d = max(u0 - iu, iu - u1, v0 - iv, iv - v1, 0)
                if d < bd - 1e-6 or (d < bd + 1e-6 and own is not None and r['eav'] > own['eav']):
                    bd, own = d, r
            top = own['eav']
        edges.append([a_, b_, L, mx, mz, nx, nz, top, own])
    # which wall has the door, which the balconies, which the shops
    roads = h['roads']
    windows = name not in ('shed',) and area > 28
    door = balc = None
    if edges:
        def near(e):
            if roads is None:
                return 30.0
            q = Point(e[3] + e[5] * 1.5, e[4] + e[6] * 1.5)
            return min((q.distance(g) for g in roads), default=40.0)
        L1 = max(e[2] for e in edges)
        cand = [e for e in edges if e[2] > min(3.0, 0.5 * L1)] or edges
        block = name in ('oldblock', 'fifties', 'element', 'eighties', 'newblock')
        if block:
            cand = [e for e in cand if e[2] > 0.6 * L1]
            door = min(cand, key=lambda e: near(e))
            if name != 'oldblock' and floors >= 2:
                other = [e for e in cand if e is not door and e[5] * door[5] + e[6] * door[6] < -0.7]
                balc = max(other, key=lambda e: e[2]) if other else None
        else:
            door = min(cand, key=lambda e: near(e) - 0.6 * min(e[2], 14))
    for e in edges:
        a_, b_, L, mx, mz, nx, nz, top, own = e
        kind = 0
        if windows and L > 1.7 and top - g1 > 2.0:
            kind = 2
        if e is door:
            kind = 5
        elif e is balc:
            kind = 6
        elif kind == 2 and balc is not None and L > 9 and nx * balc[5] + nz * balc[6] > 0.9:
            kind = 6
        if kind and h['centre'] and name in ('oldblock', 'fifties', 'element', 'eighties', 'newblock', 'public', 'office') and floors >= 2 and L > 5 and roads is not None:
            q = Point(mx + nx, mz + nz)
            if min((q.distance(g) - w for g, w in zip(roads, h['widths'])), default=40) < 7:
                kind = 7
        o.quad((a_[0], foot, a_[1]), (b_[0], foot, b_[1]), (b_[0], top, b_[1]), (a_[0], top, a_[1]), wall, rid | kind, floors, 0 if not kind and not over else two if over else -two)
    # ---- roofs
    tc = roofc
    # a brick house's second colour is its boards: the upper storey and the gables
    gwall, grid = wall, rid
    if two and name in ('brick', 'mbrick', 'mbrickd'):
        gwall, grid = hexc(TWO[two]), R['board' if name == 'mbrick' else 'boardd'] << 3
    soff = shade(trim, 0.86)

    def lid(poly, y, over, under=None):
        """a flat roof: a slab past the walls with its edge board"""
        g = poly.buffer(over, join_style=2, mitre_limit=2.0) if over > 0.01 else poly
        if g.geom_type != 'Polygon':
            g = poly
        rr = np.array(g.exterior.coords)[:-1]
        if not Polygon(rr).exterior.is_ccw:
            rr = rr[::-1]
        # (wanted: outward = (-dz, dx), as the walls' ring)
        rr = orient(rr)
        idx = earcut.triangulate_float64(rr, np.array([len(rr)], 'uint32')).reshape(-1, 3)
        yt = y + ed * 0.7
        for i, j, l in idx:
            A, B, C = rr[i], rr[j], rr[l]
            cr = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
            if cr > 0:                                 # up is where x to z turns the other way
                B, C = C, B
            o.tri((A[0], yt, A[1]), (B[0], yt, B[1]), (C[0], yt, C[1]), tc, rid | 1)
            if over > 0.2 if under is None else under:
                o.tri((A[0], yt - ed, A[1]), (C[0], yt - ed, C[1]), (B[0], yt - ed, B[1]), soff, rid | 3)
        for i in range(len(rr)):
            A, B = rr[i], rr[(i + 1) % len(rr)]
            if math.hypot(*(B - A)) < 0.05:
                continue
            o.quad((A[0], yt - ed, A[1]), (B[0], yt - ed, B[1]), (B[0], yt, B[1]), (A[0], yt, A[1]), trim, rid | 3)

    if not out:
        lid(Polygon(ring), eav0, eo)
    else:
        polyq = Polygon(ring)
        walls = [Polygon([back(u, v) for u, v in ((r['box'][0], r['box'][2]), (r['box'][1], r['box'][2]), (r['box'][1], r['box'][3]), (r['box'][0], r['box'][3]))]) for r in out]
        for i, r in enumerate(out):
            a, b, ty, sl, ridge, eav = r['a'], r['b'], r['ty'], abs(r['s']), r['ridge'], r['eav']
            sw = r['sw']
            if ty == 'cross':
                a, b, sw = b, a, not sw
                ty = 'gable'
            if ty == 'shedu':
                a, b, sw = b, a, not sw
                # (after the turn the slope runs along the new v)
            # local (p along the ridge, q across, y) -> game
            def W(p, q, y, r=r, sw=sw):
                u, v = (r['mu'] - q, r['mv'] + p) if sw else (r['mu'] + p, r['mv'] + q)
                x, z = back(u, v)
                return (x, y, z)
            p0, p1 = -a, a
            in0 = in1 = False
            # a wing's end inside an earlier rectangle stops at that one's middle
            for e in out[:i]:
                for side in (0, 1):
                    pt = W(p0 if side == 0 else p1, 0, 0)
                    iu, iv = pt[0] * c + pt[2] * s, -pt[0] * s + pt[2] * c
                    u0, u1, v0, v1 = e['box']
                    # (its end lies in or on the other: a step inwards from it is inside)
                    st = W((p0 + 0.5) if side == 0 else (p1 - 0.5), 0, 0)
                    ju, jv = st[0] * c + st[2] * s, -st[0] * s + st[2] * c
                    if u0 - 0.3 < ju < u1 + 0.3 and v0 - 0.3 < jv < v1 + 0.3 and e['eav'] >= eav - 1.0:
                        # how far along p the other's middle is
                        o0 = W(0, 0, 0)
                        ax = W(1, 0, 0)
                        dx, dz = ax[0] - o0[0], ax[2] - o0[2]
                        cx, cz = back(e['mu'], e['mv'])
                        pm = (cx - o0[0]) * dx + (cz - o0[2]) * dz
                        if side == 0 and p0 < pm < p1 - 0.8:
                            p0, in0 = pm, True
                        elif side == 1 and p0 + 0.8 < pm < p1:
                            p1, in1 = pm, True
            # the parts whose walls stand higher than this roof: no eaves come out through those walls
            high = [q for j, q in enumerate(walls) if j != i and out[j]['eav'] > max(eav + 0.8, ridge - 0.3)]
            high = unary_union(high) if high else None
            if high is not None and walls[i].difference(high.buffer(0.1)).area < 0.08 * walls[i].area:
                continue
            by = lambda A, B: high is not None and LineString([(A[0], A[2]), (B[0], B[2])]).intersection(high.buffer(0.35)).length > 0.5 * math.hypot(A[0] - B[0], A[2] - B[2])
            if ty == 'flat':
                q0, q1 = -b, b
                cor = [W(p0, q0, 0), W(p1, q0, 0), W(p1, q1, 0), W(p0, q1, 0)]
                pol = Polygon([(x, z) for x, y, z in cor])
                if high is None:
                    lid(pol, eav, eo)
                else:
                    g = pol.difference(high).union(pol.buffer(eo, join_style=2, mitre_limit=2.0).difference(high.buffer(eo + 0.05, join_style=2)))
                    g = g.buffer(-0.04, join_style=2).buffer(0.04, join_style=2)
                    for part in (g.geoms if hasattr(g, 'geoms') else [g]):
                        if part.area > 0.8:
                            lid(Polygon(part.exterior), eav, 0, eo > 0.2)
            elif ty == 'gable':
                g = eo * 0.9
                e0, e1 = p0 - (0 if in0 else g), p1 + (0 if in1 else g)
                ye = eav - sl * eo
                th = ed
                lift = 0.06 + 0.02 * i                    # (the roof lies over the walls' tops)
                for sg in (-1, 1):
                    A, B = (e1, e0) if sg < 0 else (e0, e1)
                    # seen from outside: eave left, eave right, ridge right, ridge left
                    L_, R_ = A, B
                    eo_ = -0.05 if by(W(p0, sg * b, 0), W(p1, sg * b, 0)) else eo
                    qe, ye = sg * (b + eo_), eav - sl * eo_
                    a1, b1 = W(L_, qe, ye + lift), W(R_, qe, ye + lift)
                    c1, d1 = W(R_, 0, ridge + lift), W(L_, 0, ridge + lift)
                    face(o, a1, b1, c1, d1, tc, rid | 1, up=True)
                    dn = lambda p_: (p_[0], p_[1] - th, p_[2])
                    face(o, dn(a1), dn(b1), dn(c1), dn(d1), soff, rid | 3, up=False)
                    vert(o, dn(a1), dn(b1), b1, a1, trim, rid | 3, W(0, 0, 0))
                    for end, p_, inn in ((a1, d1, None), (b1, c1, None)):
                        at0 = abs(((end[0] - W(e0, qe, 0)[0]) ** 2 + (end[2] - W(e0, qe, 0)[2]) ** 2)) < 1e-6
                        if (at0 and in0) or (not at0 and in1):
                            continue
                        vert(o, dn(end), dn(p_), p_, end, trim, rid | 3, W(0, qe * 0.5, 0))
                for side, inn in ((p0, in0), (p1, in1)):
                    if inn and not any(ridge > e['ridge'] + 0.15 for e in out[:i]):
                        continue
                    A, B, C = W(side, -b, eav), W(side, b, eav), W(side, 0, ridge)
                    gable(o, A, B, C, W(0, 0, 0), gwall, grid | (4 if windows or name == 'shed' else 0), floors)
            elif ty == 'hip':
                ye = eav - sl * eo
                A, B = a + eo, b + eo
                rl = max(0.0, a - b)
                lift = 0.06 + 0.02 * i
                cs = [W(-A, -B, ye + lift), W(A, -B, ye + lift), W(A, B, ye + lift), W(-A, B, ye + lift)]
                r0, r1 = W(-rl, 0, ridge + lift), W(rl, 0, ridge + lift)
                dn = lambda p_: (p_[0], p_[1] - ed, p_[2])
                face(o, cs[0], cs[1], r1, r0, tc, rid | 1, up=True)
                face(o, cs[2], cs[3], r0, r1, tc, rid | 1, up=True)
                face(o, cs[1], cs[2], r1, None, tc, rid | 1, up=True)
                face(o, cs[3], cs[0], r0, None, tc, rid | 1, up=True)
                for q in range(4):
                    e0, e1 = cs[q], cs[(q + 1) % 4]
                    vert(o, dn(e0), dn(e1), e1, e0, trim, rid | 3, W(0, 0, 0))
                face(o, dn(cs[0]), dn(cs[1]), dn(cs[2]), dn(cs[3]), soff, rid | 3, up=False)
            else:                                          # one slope: high along one long side
                mid = r['ridge']
                yy = lambda q: mid - r['s'] * (q if ty == 'shedv' else -q) + 0.06
                q0, q1 = -(b + eo), b + eo
                cs = [W(p0 - eo, q0, yy(q0)), W(p1 + eo, q0, yy(q0)), W(p1 + eo, q1, yy(q1)), W(p0 - eo, q1, yy(q1))]
                dn = lambda p_: (p_[0], p_[1] - ed, p_[2])
                face(o, cs[0], cs[1], cs[2], cs[3], tc, rid | 1, up=True)
                face(o, dn(cs[0]), dn(cs[1]), dn(cs[2]), dn(cs[3]), soff, rid | 3, up=False)
                for q in range(4):
                    e0, e1 = cs[q], cs[(q + 1) % 4]
                    vert(o, dn(e0), dn(e1), e1, e0, trim, rid | 3, W(0, 0, 0))
                # the wall over the low eaves: the high side and the two wedges
                hi = q0 + eo if yy(q0) > yy(q1) else q1 - eo
                lo = -hi
                yh = yy(hi) - 0.06
                Ah, Bh = W(p0, hi, eav), W(p1, hi, eav)
                vert(o, Ah, Bh, (Bh[0], yh, Bh[2]), (Ah[0], yh, Ah[2]), wall, rid, W(0, 0, 0))
                for side in (p0, p1):
                    A, B, C = W(side, lo, eav), W(side, hi, eav), W(side, hi, yh)
                    gable(o, A, B, C, W(0, 0, 0), wall, rid, floors)
            # a taller part's own walls over a lower one's roof
            low = [e['eav'] for j, e in enumerate(out) if j != i and e['eav'] < eav - 0.4]
            if low:
                y0 = min(low) - 0.3
                aa, bb = r['a'] - 0.03, r['b'] - 0.03
                Wc = lambda p, q, y: (lambda u, v: (back(u, v)[0], y, back(u, v)[1]))(*((r['mu'] - q, r['mv'] + p) if r['sw'] else (r['mu'] + p, r['mv'] + q)))
                cc = [(-aa, -bb), (aa, -bb), (aa, bb), (-aa, bb)]
                for q in range(4):
                    A, B = cc[q], cc[(q + 1) % 4]
                    vert(o, Wc(*A, y0), Wc(*B, y0), Wc(*B, eav), Wc(*A, eav), wall, rid, Wc(0, 0, 0))
        # what no rectangle covers gets a lid at the eaves
        cov = unary_union([Polygon([back(u, v) for u, v in ((r['box'][0], r['box'][2]), (r['box'][1], r['box'][2]), (r['box'][1], r['box'][3]), (r['box'][0], r['box'][3]))]).buffer(EAVES[name]) for r in out])
        rest = polyq.difference(cov)
        if rest.area > 1.0:
            for g in (rest.geoms if hasattr(rest, 'geoms') else [rest]):
                if g.geom_type == 'Polygon' and g.area > 1.0:
                    g = Polygon(g.exterior).simplify(0.1)
                    if g.geom_type == 'Polygon' and g.area > 1:
                        lid(g, min(r['eav'] for r in out) - 0.1, 0.1)
        # chimneys: one by the ridge of a small house, some for a block
        m0 = out[0]
        if name in SMALL and m0['ty'] in ('gable', 'cross', 'hip') and area > 45 and h['seed'] % 10 != 0:
            sw, a, b = m0['sw'], m0['a'], m0['b']
            if m0['ty'] == 'cross':
                a, b, sw = b, a, not sw
            off = 0.0 if name == 'rinta' else ((h['seed'] >> 4) % 5 - 2) * 0.15 * max(0, a - b)
            q = 0.35 * (1 if h['seed'] & 8 else -1)
            u, v = (m0['mu'] - q, m0['mv'] + off) if sw else (m0['mu'] + off, m0['mv'] + q)
            chimney(o, back(u, v), t, m0['ridge'] - 0.6, m0['ridge'] + (0.85 if name in ('villa', 'rinta') else 0.65), 0.34 if name != 'villa' else 0.4, 0.28,
                    (150, 86, 68) if name in ('villa', 'brick') and h['seed'] & 1 else (176, 170, 160) if name in ('rinta', 'modern', 'board', 'batten', 'rend') else (74, 74, 76) if R[name] >= R['board'] else (128, 116, 108), rid | 3)
        elif name in ('oldblock', 'fifties') and m0['ty'] in ('gable', 'cross', 'hip'):
            a, b, sw = m0['a'], m0['b'], m0['sw']
            if m0['ty'] == 'cross':
                a, b, sw = b, a, not sw
            for j in range(max(1, int(a * 2 // 14))):
                p = -a + (j + 0.5) * 2 * a / max(1, int(a * 2 // 14))
                u, v = (m0['mu'] - 0.5, m0['mv'] + p) if sw else (m0['mu'] + p, m0['mv'] + 0.5)
                chimney(o, back(u, v), t, m0['ridge'] - 0.8, m0['ridge'] + 1.1, 0.75, 0.32, (166, 118, 96), rid | 3)
    if not o.p:
        return None
    p = np.array(o.p, 'float32')
    p[:, :, 1] -= H0
    m = len(p)
    return p, np.array(o.n, 'float32'), np.array(o.c, 'float32'), np.array(o.k, 'uint8'), np.full(m, base - H0), dict(rec=name, ty=[r['ty'] for r in out], s=[round(abs(r['s']), 2) for r in out], iou=iou, err=out[0]['err'] if out else None, floors=floors, eav=eav0 - g1, scan=bool(enough))


def orient(rr):
    """a ring that runs so that (-dz, dx) of an edge looks out of it"""
    a = 0.0
    for i in range(len(rr)):
        x0, z0 = rr[i]
        x1, z1 = rr[(i + 1) % len(rr)]
        a += x0 * z1 - x1 * z0
    return rr if a < 0 else rr[::-1]


def face(o, a, b, c, d, col, kind, up):
    """a roof's face, turned up or down as asked, its first two corners the eave"""
    u = np.subtract(b, a); v = np.subtract(c, a)
    ny = u[2] * v[0] - u[0] * v[2]
    if (ny > 0) != up:
        a, b = b, a
        if d is not None:
            c, d = d, c
    o.tri(a, b, c, col, kind)
    if d is not None:
        o.tri(a, c, d, col, kind)


def vert(o, a, b, c, d, col, kind, inside):
    """an upright board or wall that looks away from `inside`"""
    nx, nz = -(b[2] - a[2]), b[0] - a[0]
    if nx * ((a[0] + b[0]) / 2 - inside[0]) + nz * ((a[2] + b[2]) / 2 - inside[2]) < 0:
        a, b, c, d = b, a, d, c
    o.tri(a, b, c, col, kind)
    o.tri(a, c, d, col, kind)


def gable(o, a, b, c, inside, col, kind, floors):
    nx, nz = -(b[2] - a[2]), b[0] - a[0]
    if nx * ((a[0] + b[0]) / 2 - inside[0]) + nz * ((a[2] + b[2]) / 2 - inside[2]) < 0:
        a, b = b, a
    o.tri(a, b, c, col, kind, floors)


def chimney(o, at, t, y0, y1, w, d, col, kind):
    c, s = math.cos(t), math.sin(t)
    q = [(at[0] + x * c - z * s, at[1] + x * s + z * c) for x, z in ((-w, -d), (w, -d), (w, d), (-w, d))]
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        vert(o, (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), col, kind, (at[0], 0, at[1]))
    face(o, (q[0][0], y1, q[0][1]), (q[1][0], y1, q[1][1]), (q[2][0], y1, q[2][1]), (q[3][0], y1, q[3][1]), (70, 66, 64), kind, True)


# ---------------------------------------------------------------- the squares
CENTRE = (2560.0, 930.0, 480.0)                     # the market square and the streets round it: shops on the ground floor
G = {}


def lab(c):
    q = [(v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c]
    f = [(0.4124 * q[0] + 0.3576 * q[1] + 0.1805 * q[2]) / 0.9505, 0.2126 * q[0] + 0.7152 * q[1] + 0.0722 * q[2], (0.0193 * q[0] + 0.1192 * q[1] + 0.9505 * q[2]) / 1.089]
    f = [v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116 for v in f]
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def rgb(l):
    y = (l[0] + 16) / 116
    f = [v ** 3 if v ** 3 > 0.008856 else (v - 16 / 116) / 7.787 for v in (y + l[1] / 500, y, y - l[2] / 200)]
    x, y, z = f[0] * 0.9505, f[1], f[2] * 1.089
    q = [3.2406 * x - 1.5372 * y - 0.4986 * z, -0.9689 * x + 1.8758 * y + 0.0415 * z, 0.0557 * x - 0.2040 * y + 1.0570 * z]
    return tuple(int(round(255 * min(1, max(0, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)))) for v in q)


def pale(c):
    """a blue no stronger than its blue is a sixth over its red: the evening's shade makes light blue boards a strong blue"""
    r, g, b = c
    if b <= r * 1.17:
        return c
    m = (r + g + b) / 3
    k = max(0.0, 0.17 * m / (b - r - 0.17 * (r - m)))       # (m + (b - m) k = 1.17 (m + (r - m) k))
    return tuple(round(m + (v - m) * k) for v in c)


def seen_wall(rec, x, z):
    """the wall's colour where street photographs saw the house (house-colours.py): towards the nearest one its kind is painted in"""
    if G['seen'] is None or rec == 'shed':
        return None
    d, i = G['stree'].query([x, z])
    if d > 3:
        return None
    s = np.array(G['seen'][i][2:], float)
    p = min((lab(c) for c in PAL.get(rec) or PAL['modern']), key=lambda q: (q[0] - s[0]) ** 2 * 0.5 + ((q[1:] - s[1:]) ** 2).sum() * 2)
    return pale(rgb(p * 0.55 + s * 0.45))


# ---------------------------------------------------------------- the houses built since 1990 as they are, or as they were asked to be
# (23 Dec 2026, Martin, of Tartu's new districts: "can you check perhaps detailplaneerings ... and let that guide the
# architecture?", then "same approach could be done for other cities as well? Check if you have mapillary or land board
# photos or just photo search and do your best?")
def notes(name):
    with open(os.path.join(HERE, name)) as f:
        return [q for q in (l.split('#')[0].strip() for l in f) if q]


TWO_REAL = 'ecece8 ece4d0 d8b890 d8a458 e0b84c c86e4a b87030 a86c30 a8583c a04a38 9c2c28 8a3a2c 6c2622 7a4630 6a4430 4a3a34 a8a460 9aa2ac 94b0d0 8e9094 6a6e74 3c444a 2c2c2e 2c3c54 d0dcdc 96604e 5a4a40 7c4428'.split()       # (TWO as they are by day)


def paint(words):
    """'b 6e6a62 w a84c2c' -> (walls, colour, windows, number of the second colour)"""
    two = 0
    if len(words) > 3:
        c = lab(hexc(words[3]))
        two = 1 + int(np.argmin([((lab(hexc(t)) - c) ** 2).sum() for t in TWO_REAL]))
    r, g, b = hexc(words[1])
    # (the evening's light reddens a brick or a brown board, its shade turns a graphite wall navy and a light blue one strong)
    if r > g * 1.25:
        g, b, r = g + 0.25 * (r - g), b + 0.17 * (r - b), r - 0.04 * (r - g)
    elif max(r, g, b) < 150 and max(r, g, b) - min(r, g, b) < 26:
        m = (r + g + b) / 3
        r, g, b = m * 0.65 + r * 0.35 + 2, m * 0.65 + g * 0.35, m * 0.65 + b * 0.35 - 4
    m = (r + g + b) / 3
    k = 0.48 if b > r * 1.06 else 0.8 if r > 1.3 * b and g > 0.7 * r else 1
    r, g, b = (m + (v - m) * k for v in (r, g, b))
    return words[0], (round(r), round(g), round(b)), words[2], two


def plans():
    out = []
    for l in notes('plans.txt'):
        k, _, v = l.partition(' ')
        if k == 'plan':
            out.append(dict(name=v, box=[], roof=None, use='Pientalo', paint=[]))
        elif k == 'box':
            out[-1]['box'].append([float(t) for t in v.split()])
        elif k == 'of':
            out[-1]['use'] = 'Kerrostalo'
        elif k == 'roof':
            a, b = v.split()
            out[-1]['roof'] = ('shedv' if a == 'pent' else a, float(b))
        elif k == 'paint':
            out[-1]['paint'] += [paint(t.split()) for t in v.split(',')]
    return out


STUFF = dict(Puu='bu')                                 # (what a guide's paints can be for a house of the register's wood; any for the rest)


def styles():
    """by footprint: dict(rec, wall, two, over, cover) for the houses built since 1990.
    1. a house read by eye off a photograph (looks.txt) is as it was read;
    2. one of the same company (built within a year of it, of the same stuff and size, within 60 m) is its twin;
    3. the rest take after a photographed house of their own stuff and years, or what their district's guide lists
       (plans.txt); where the photographs gave a colour (house-colours.json) the likest of those, drawn towards it.
    Houses of one company take after the same one."""
    read = {}
    pts, val = [], []
    for l in notes('looks.txt'):
        a, *w = l.split()
        pts.append([float(t) for t in a.split(',')]); val.append(paint(w))
    tree = STRtree([Point(p) for p in pts])
    new = []
    for n, (g, lk) in enumerate(G['foot']):
        q = register(g)
        if not q or q[2] not in ('Pientalo', 'Kerrostalo') or (q[3] or 0) < 1990 or g.area < 28:
            continue
        c = g.centroid
        new.append((n, c.x, c.y, q[3], q[5], q[2], g.area, q[4] or 1))
        near = [i for i in tree.query(g.buffer(2)) if math.hypot(pts[i][0] - c.x, pts[i][1] - c.y) < 1 or g.distance(Point(pts[i])) < 0.5]
        if near:
            read[n] = val[near[0]]
    by = {e[0]: e for e in new}
    at = cKDTree([(e[1], e[2]) for e in new])
    # companies: chains of houses alike
    lead = {}
    for k, e in enumerate(new):
        if e[0] in lead:
            continue
        todo, all_ = [k], []
        lead[e[0]] = e[0]
        while todo:
            a = new[todo.pop()]
            all_.append(a[0])
            for j in at.query_ball_point(a[1:3], 60):
                b = new[j]
                if b[0] not in lead and abs(b[3] - a[3]) <= 1 and b[4] == a[4] and b[5] == a[5] and b[7] == a[7] and abs(b[6] - a[6]) < 0.1 * a[6]:
                    lead[b[0]] = e[0]
                    todo.append(j)
        known = [m for m in all_ if m in read]
        for m in all_:                                 # (its nearest photographed neighbour of the same company)
            if known and m not in read:
                o = min(known, key=lambda i: math.hypot(by[i][1] - by[m][1], by[i][2] - by[m][2]))
                if math.hypot(by[o][1] - by[m][1], by[o][2] - by[m][2]) < 60:
                    read[m] = read[o]
    seen_n = len(read)
    P = plans()
    pool = [(by[m][3], by[m][4], by[m][5], by[m][1], by[m][2], v) for m, v in read.items()]
    out, told = {}, {}
    for e in new:
        n, x, z, y, mat, use, area, fl = e
        seed = (lead[n] * 7919 + 13) & 0xffff
        plan = next((p for p in P if p['use'] == use and any(b[0] < x < b[2] and b[1] < z < b[3] and y >= b[4] for b in p['box'])), None)
        look = read.get(n)
        if look is None:
            like = []
            if plan:
                like = [p for p in plan['paint'] if p[0] in STUFF.get(mat, 'bukr')]
                like += [v for a, m, u, px, pz, v in pool if m == mat and u == use and any(b[0] < px < b[2] and b[1] < pz < b[3] and a >= b[4] for b in plan['box'])]
            span = 2
            while len(like) < 6 or (not plan and len(like) < 12 and span < 6):
                like = [v for a, m, u, px, pz, v in pool if u == use and abs(a - y) <= span and (m == mat or span > 7)]
                span += 1
                if span > 40:
                    break
            col = None
            d, i = G['stree'].query([x, z]) if G['seen'] else (9, 0)
            if d < 3:
                col = np.array(G['seen'][i][2:], float)
                like = sorted(like, key=lambda p: ((lab(p[1]) - col) ** 2 * [0.5, 2, 2]).sum())[:3]
            look = like[seed % len(like)]
            if col is not None:
                look = (look[0], rgb(lab(look[1]) * 0.6 + col * 0.4), *look[2:])
            elif n != lead[n] or len(like) > 3:        # (no two streets of quite the same tin of paint)
                l = lab(look[1]); l[0] = min(96, l[0] + (seed >> 5) % 7 - 3); l[2] += (seed >> 8) % 5 - 2
                look = (look[0], rgb(l), *look[2:])
        s, wall, frame, two = look
        wall = pale(wall)
        rec = NEW[s][frame == 'd']
        if use == 'Kerrostalo' and not (s in 'bu' and fl <= 2):
            rec = 'eighties' if s == 'k' and wall[0] > wall[2] * 1.4 else 'newblock'
        elif rec == 'mbrickd' and y < 2005:
            rec = 'brick'
        cover = told_roof(x, z)
        slope = plan['roof'][1] if plan and plan['roof'] else (0.45 if y < 2010 else 0.38)
        if cover:
            cover = ('shedv', 0.13) if cover == 'pent' else ('cross', slope)
        else:
            cover = plan['roof'] if plan and plan['roof'] else ('gable', slope)
        out[n] = dict(rec=rec, wall=wall, two=two, over=bool(two) and s == 'k' and use == 'Pientalo' and fl >= 2, cover=cover)
        key = plan['name'].split(' http')[0] if plan and n not in read else 'as photographed' if n in read else 'as its likes'
        told[key] = told.get(key, 0) + 1
    print('built since 1990', len(new), told)
    return out


def told_roof(x, z):
    """what roofs.py saw on the air photo"""
    if 'rooftree' not in G:
        q = [l.split() for l in notes('roofs.txt')]
        G['rooftree'], G['roofis'] = cKDTree([[float(t) for t in a.split(',')] for a, b in q]), [b for a, b in q]
    d, i = G['rooftree'].query([x, z])
    return G['roofis'][i] if d < 0.3 else None


def register(g):
    """the building register's record inside the footprint: the largest"""
    c = g.centroid
    q = [G['reg'][i] for i in G['rtree'].query_ball_point([c.x, c.y], math.sqrt(g.area) + 12) if g.buffer(1.5).contains(Point(G['reg'][i][0], G['reg'][i][1]))]
    return max(q, key=lambda q: q[6] or 0) if q else None


def footprints():
    """[(ring, class)] of every house the map can have, in game metres"""
    out, seen = [], set()
    for z in ('M4131L', 'L4242L'):
        r = shapefile.Reader(os.path.join(SRC, 'src', 'mtk', z, f'r_{z}_p'))
        for s in r.iterShapeRecords():
            lk = int(s.record['LUOKKA'])
            b = s.shape.bbox
            if lk == 44300 or b[2] < E0 - 3400 or b[0] > E0 + 7560 or b[3] < N0 - 5000 or b[1] > N0 + 2120:
                continue
            g = shape(s.shape.__geo_interface__)
            g = affinity.affine_transform(g, [1, 0, 0, -1, -E0, N0]).simplify(0.3)
            if g.geom_type != 'Polygon' or g.area <= 12:
                continue
            c = (round(g.centroid.x, 1), round(g.centroid.y, 1))
            if c in seen:
                continue
            seen.add(c)
            out.append((g, lk))
    return out


def square(key):
    path = G['sec'][key]
    d = gzip.open(path).read()
    head = list(struct.unpack('<4s7I', d[:32]))
    hn, sn, dn, nv, nt = head[1:6]
    H = np.frombuffer(d, '<u2', hn * hn, 32).reshape(hn, hn) * 0.01
    o = 32 + hn * hn * 2 + sn * sn + dn * dn
    x0, z0 = GRID0 + key[0] * S, GRID0 + key[1] * S
    if nv == 0:
        return key, 0, 0, 0, []
    pq = np.frombuffer(d, '<i2', nv * 3, o).reshape(-1, 3)
    cq = np.frombuffer(d, 'u1', nv * 3, o + nv * 9).reshape(-1, 3)
    kq = np.frombuffer(d, 'u1', nv, o + nv * 12)
    bq = np.frombuffer(d, '<i2', nv, o + nv * 13)
    # the feet of the walls that stand there, each with its house's base and the colour of its roof
    foot = np.abs(pq[:, 1] - (bq.astype(int) - 200)) <= 1
    ft = cKDTree(np.stack([pq[foot, 0] * 0.05 + x0, pq[foot, 2] * 0.05 + z0], 1))
    fb = bq[foot]
    roofs = {}
    rf = (kq & 7) == 1
    for b in np.unique(bq[rf]):
        m = rf & (bq == b)
        roofs[int(b)] = tuple(np.median(cq[m], 0))
    pts = [np.zeros((0, 3), 'f4')]                    # its returns, and those just over its borders
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            a, b = G['at'].get((key[0] + i, key[1] + j), (0, 0))
            q = G['lid'][a:b]
            if i or j:
                q = q[(q[:, 0] > x0 - 40) & (q[:, 0] < x0 + S + 40) & (q[:, 1] > z0 - 40) & (q[:, 1] < z0 + S + 40)]
            pts.append(q)
    pts = np.concatenate(pts)
    ptree = cKDTree(pts[:, :2]) if len(pts) else None

    def ground(x, z):
        i, j = int(round((x - x0) / 2)), int(round((z - z0) / 2))
        return float(H[min(hn - 1, max(0, j)), min(hn - 1, max(0, i))])
    parts, info, used, miss = [], [], set(), 0
    for n in G['by'].get(key, []):
        g, lk = G['foot'][n]
        ring = orient(np.array(g.exterior.coords)[:-1])
        dist, at = ft.query(ring)
        if np.median(dist) > 0.4:
            miss += 1
            continue
        bs = fb[at[dist < 0.4]]
        base = int(np.bincount(bs.astype(int) + 32768).argmax()) - 32768
        roof = roofs.get(base, (120, 120, 125))
        c = g.centroid
        q = register(g)
        area = g.area
        rec = recipe(q[2] if q else None, q[3] if q else 0, q[4] if q else None, q[5] if q else None, lk, area)
        look = next((l for l in LOOKS if abs(l[0] - c.x) < 60 and abs(l[1] - c.y) < 60 and area > 200 and g.distance(Point(l[0], l[1])) < 1.0), None)
        if look:
            rec = 'office' if look[3] == 'office' else rec if rec in ('oldblock', 'fifties', 'eighties', 'newblock') else 'fifties'
        style = {} if look else G['style'].get(n, {})
        rec = style.get('rec', rec)
        P = None
        if ptree is not None:
            idx = ptree.query_ball_point([c.x, c.y], float(np.hypot(*(ring - [c.x, c.y]).T).max()))
            if idx:
                P = pts[idx]
                P = P[contains_xy(g, P[:, 0], P[:, 1])]
        gs = [ground(x, z) for x, z in ring]
        b2 = base
        while b2 in used:
            b2 += 1
        used.add(b2)
        near = G['roads'].query(Point(c.x, c.y).buffer(60 + math.sqrt(area)))
        near = near[:40]
        h = dict(ring=ring, base=b2 * 0.01 + H0, roof=roof, rec=rec, floors=look[2] if look else int(q[4]) if q and q[4] else None, year=q[3] if q else None,
                 pts=P, seed=(int(c.x * 7) ^ int(c.y * 13)) & 1023, area=area, ground=float(np.percentile(gs, 80)),
                 roads=[G['rl'][i] for i in near] or None, widths=[G['rw'][i] for i in near],
                 centre=look[5] if look else math.hypot(c.x - CENTRE[0], c.y - CENTRE[1]) < CENTRE[2], two=style.get('two'), over=style.get('over'), cover=style.get('cover'),
                 wall=look[4] if look else style['wall'] if style else seen_wall(rec, (g.bounds[0] + g.bounds[2]) / 2, (g.bounds[1] + g.bounds[3]) / 2), top=0.0)
        # a house the register does not know and the scan did not see is a new one: it takes after the nearest new one
        if not q and not look and rec == 'brick' and not scanned(h):
            far, i = G['newtree'].query([c.x, c.y])
            if far < 200:
                h.update(G['style'][G['newis'][i]])
        # (what the bake raised it to, for a house nothing else says the height of)
        m = bq == base
        h['top'] = float(np.percentile(pq[m, 1], 99)) * 0.01 + H0 if m.any() else h['base'] + 4
        r = build(h)
        if r is None:
            miss += 1
            continue
        parts.append(r[:5])
        info.append(dict(r[5], wall=h['wall'], x=round(c.x, 1), z=round(c.y, 1), area=round(area)))
    n2 = 0
    body = b''
    if parts:
        pos = np.concatenate([p[0] for p in parts]).reshape(-1, 3)
        nrm = np.repeat(np.concatenate([p[1] for p in parts]), 3, 0)
        col = np.repeat(np.concatenate([p[2] for p in parts]), 3, 0)
        kind = np.repeat(np.concatenate([p[3] for p in parts]), 3, 0)
        bas = np.repeat(np.concatenate([p[4] for p in parts]), 3, 0)
        n2 = len(pos)
        q = np.zeros((n2, 3), '<i2')
        q[:, 0] = np.clip(np.round((pos[:, 0] - x0) / 0.05), -32767, 32767)
        q[:, 1] = np.clip(np.round(pos[:, 1] / 0.01), -32767, 32767)
        q[:, 2] = np.clip(np.round((pos[:, 2] - z0) / 0.05), -32767, 32767)
        body = q.tobytes() + np.clip(np.round(nrm * 127), -127, 127).astype('i1').tobytes() + np.clip(col, 0, 255).astype('u1').tobytes() + kind.tobytes() + np.clip(np.round(bas / 0.01), -32767, 32767).astype('<i2').tobytes()
    head[4] = n2
    blob = gzip.compress(struct.pack('<4s7I', *head) + d[32:o] + body + d[o + nv * 15:], 6, mtime=0)
    if not os.environ.get('DRY'):
        open(path, 'wb').write(blob)
    return key, nv, n2, miss, info


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    G['sec'] = {tuple(map(int, f[:-4].split('_'))): os.path.join(DATA, 'sec', f) for f in sorted(os.listdir(os.path.join(DATA, 'sec'))) if f.endswith('.kvs')}
    G['foot'] = footprints()
    G['by'] = {}
    for n, (g, lk) in enumerate(G['foot']):
        c = g.centroid
        G['by'].setdefault((int((c.x - GRID0) // S), int((c.y - GRID0) // S)), []).append(n)
    print('footprints', len(G['foot']))
    G['reg'] = json.load(open(os.path.join(SRC, 'ryhti', 'pts.json')))
    G['rtree'] = cKDTree([(q[0], q[1]) for q in G['reg']])
    f = os.path.join(HERE, 'house-colours.json')
    G['seen'] = json.load(open(f)) if os.path.exists(f) else None
    G['stree'] = cKDTree([q[:2] for q in G['seen']]) if G['seen'] else None
    G['style'] = styles()
    G['newis'] = [n for n, s in G['style'].items() if s['rec'] in SMALL]
    G['newtree'] = cKDTree([(G['foot'][n][0].centroid.x, G['foot'][n][0].centroid.y) for n in G['newis']])
    v = json.load(open(os.path.join(DATA, 'vectors.json')))
    rl = [(LineString(r['pts']), r['w'] / 2) for r in v['roads'] if r['type'] not in ('Kergliiklustee', 'Rada') and len(r['pts']) > 1]
    G['rl'], G['rw'] = [a for a, b in rl], [b for a, b in rl]
    G['roads'] = STRtree(G['rl'])
    # the scan's returns by square (a house on a square's border reaches 30 m into the next)
    lid = np.load(os.path.join(SRC, 'lid.npy'), mmap_mode='r')
    k = np.floor((lid[:, 0] - GRID0) / S).astype('i4') * 1000 + np.floor((lid[:, 1] - GRID0) / S).astype('i4')
    o = np.argsort(k, kind='stable')
    lid, k = np.array(lid[o]), k[o]
    G['lid'] = lid
    cuts_ = np.flatnonzero(np.diff(k)) + 1
    st = np.concatenate([[0], cuts_]); en = np.concatenate([cuts_, [len(k)]])
    G['at'] = {}
    for a, b in zip(st, en):
        q = int(k[a]); sx = round(q / 1000)
        G['at'][(sx, q - sx * 1000)] = (int(a), int(b))
    only = os.environ.get('ONLY')
    keys = [tuple(map(int, only.split('_')))] if only else sorted(G['sec'], key=lambda q: -os.path.getsize(G['sec'][q]))
    was = now = miss = 0
    info = []
    with Pool(workers) as pool:
        for key, a, b, m, inf in pool.imap_unordered(square, keys):
            was += a; now += b; miss += m; info += inf
    print('houses', len(info), 'not found', miss, 'corners', was, '->', now)
    import collections
    print(collections.Counter(q['rec'] for q in info).most_common())
    print(collections.Counter(q['ty'][0] if q['ty'] else 'outline' for q in info).most_common())
    print('fitted to the scan', sum(q['scan'] for q in info), 'median miss %.2f m' % np.median([q['err'] for q in info if q['scan'] and q['err'] is not None]))
    json.dump(info, open(os.path.join(SRC, 'houses-info.json'), 'w'))


if __name__ == '__main__':
    main()
