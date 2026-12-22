"""Finnish bake adapter, first stage: the Ahvenisto circuit's map squares from the supplied open-data pack.

    FIN_SRC=<unzipped pack> python3 tools/fin/bake.py /path/to/track.json public/data/hml
    node tools/bake/ortho-ktx2.mjs public/data/hml/ortho       (after every run: this writes meta.json without ortho.ktx2)
    (between them, for the circuit's ground: ahvenisto-aprons.py and ahvenisto-photo.py, then ahvenisto-grass.py last; README)

Writes what tools/bake/bake.py writes for an Estonian city (meta.json, vectors.json, coarse.bin, sec/*.kvs, ortho
tiles, overview.jpg), from National Land Survey of Finland open data (CC BY 4.0): the 2026 orthophoto, the 2020 and
2026 open laser scans, the Topographic Database 2025. Same frame, same file layouts, the game's loader untouched.

What is the place's own here:
  - the ground is gridded from the scans' ground returns at 1 m (0.67 returns a square metre: finer than the 2 m
    national model), the track's own fitted surface (tools/fin/ahvenisto-ground.py: height, grade, crossfall at
    every 2 m) written into it between the edges and 2 m past them, fading into the scanned ground over 4 m more.
    Nothing levels the track across: the generic road levelling of the Estonian bake is not run at all here.
  - the crossing: the scans class the bridge's deck as ground. Its returns are taken out, the lower road is cut
    through as a trench at its own fitted height, and the upper road over it is a deck (vectors.json decks, k 1)
    with the fitted heights of both its edges.
  - trees from the scans' canopy (returns over 3 m above the ground): the tops of crowns, a tree each.
  - houses: Topographic Database footprints raised to the height of the returns over them, flat-roofed.
  - outside the pack's 900 x 700 m: with FIN_SRC a wider copy made by tools/fin/wide.py, the squares' whole box (1.92
    km) has the 2026 photo, the 2008 open scan's ground and canopy (trees only where the 2026 photo shows plants) and
    the Topographic Database's houses, roads and water; the drivable outline ends 8 m inside the photo's box. With the
    plain pack the ground and the photo past it are its own edge drawn out.
"""
import gzip
import json
import os
import struct
import sqlite3
import sys

import numpy as np
import rasterio
import rasterio.features
from rasterio.transform import from_origin
from PIL import Image
from scipy import ndimage
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.spatial import cKDTree
from shapely import wkb
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import E0, N0, H0, lidar, raster, src_dir, crossing_widths

TRACK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(f'{OUT}/sec', exist_ok=True); os.makedirs(f'{OUT}/ortho', exist_ok=True)
SECTOR, GRID0, Q = 640.0, -800.0, 0.01
HI = {(0, 1), (1, 1)}                               # the circuit's two squares: 2 x 2 tiles of 1024 px (0.31 m; the photo is 0.5 m)
PE0, PN1 = 359780.0, 6766180.0                      # the pack: west and north edges, 900 x 700 m, its 2020 and 2026 scans
SX0, SZ0, SX1, SZ1 = PE0 - E0, N0 - PN1, PE0 + 900 - E0, N0 - PN1 + 700
# the photo's box: the pack's own, or the squares' whole box from tools/fin/wide.py
with rasterio.open(f'{src_dir()}/Ahvenisto/geo/rgb26.tif') as _d:
    PX0, PZ0, PX1, PZ1 = _d.bounds.left - E0, N0 - _d.bounds.top, _d.bounds.right - E0, N0 - _d.bounds.bottom
# the squares: whole squares of 640 m on the grid from -800 over the photo's box, at least the circuit's 3 x 3 (x and z
# -800 to 1120); with the outline of the city Martin drew (tools/fin/outline.json, 21 Dec 2026: the town's whole outline
# in game metres, read off his map by the Topographic Database's roads) only the squares within 150 m of it. (3 x 3 to 20
# Dec, 7 x 4 to x 3680 and z 1760 the morning of 21 Dec.)
def _grid(v, up):
    return GRID0 + SECTOR * (np.ceil if up else np.floor)((v - GRID0) / SECTOR - (1e-6 if up else -1e-6))
X0, Z0 = min(-800.0, float(_grid(PX0, False))), min(-800.0, float(_grid(PZ0, False)))
X1, Z1 = max(1120.0, float(_grid(PX1, True))), max(1120.0, float(_grid(PZ1, True)))
_OUTLINE = f'{HERE}/outline.json'
CITY_LINE = Polygon(json.load(open(_OUTLINE))) if os.path.exists(_OUTLINE) else None
_sx0, _sz0 = int(round((X0 - GRID0) / SECTOR)), int(round((Z0 - GRID0) / SECTOR))
SECS = [(sx, sz) for sz in range(_sz0, _sz0 + int((Z1 - Z0) / SECTOR)) for sx in range(_sx0, _sx0 + int((X1 - X0) / SECTOR))
        if CITY_LINE is None or -1 <= sx <= 1 and 0 <= sz <= 2 or
        box(GRID0 + sx * SECTOR, GRID0 + sz * SECTOR, GRID0 + (sx + 1) * SECTOR, GRID0 + (sz + 1) * SECTOR).intersects(CITY_LINE.buffer(150))]
W, H = int(X1 - X0), int(Z1 - Z0)
WIDE = os.path.exists(f'{src_dir()}/Ahvenisto/geo/lidar08.npz')
GRASS, PAVED, GRAVEL, DIRT, WATER = 0, 1, 2, 3, 4
rng = np.random.default_rng(7)


def rast(shapes, res=1.0, all_touched=False, x0=X0, z0=Z0, nx=None, nz=None):
    """Shapes in game coordinates (x, z) -> grid, out[r, c] the cell at x0 + c*res, z0 + r*res."""
    nx = nx or int(W / res); nz = nz or int(H / res)
    shapes = [(mapping(g), 1) for g in shapes if not g.is_empty]
    if not shapes:
        return np.zeros((nz, nx), 'uint8')
    return rasterio.features.rasterize(shapes, out_shape=(nz, nx), transform=(res, 0, x0, 0, res, z0), fill=0, dtype='uint8', all_touched=all_touched)


def gpkg(layer):
    """(attributes, shapely geometry in game coordinates) of one Topographic Database layer of the pack."""
    c = sqlite3.connect(f'{src_dir()}/Ahvenisto/geo/circuit.gpkg')
    out = []
    have = [x[1] for x in c.execute(f'pragma table_info("{layer}")')]
    vs, pa, yk = ('VERSUH' if 'VERSUH' in have else '0'), ('PAALLY' if 'PAALLY' in have else '0'), ('YKSSUU' if 'YKSSUU' in have else '0')
    for fid, blob, luokka, tastar, versuh, paally, ykssuu in c.execute(f'select fid, geom, LUOKKA, TASTAR, {vs}, {pa}, {yk} from "{layer}"'):
        flags = blob[3]; env = [0, 32, 48, 48, 64][(flags >> 1) & 7]
        g = wkb.loads(bytes(blob[8 + env:]))
        from shapely import transform
        g = transform(g, lambda a: np.c_[a[:, 0] - E0, N0 - a[:, 1]])
        out.append(({'fid': fid, 'luokka': luokka, 'tastar': tastar, 'versuh': versuh or 0, 'paally': paally or 0, 'oneway': ykssuu or 0}, g))
    return out


# ---------------------------------------------------------------- the track
tr = json.load(open(TRACK))
tp = np.array(tr['p']); tp = np.c_[tp[:, 0] - E0, N0 - tp[:, 1]]            # game x, z
n = len(tp); step = tr['step']
tL, tR, th, tc = (np.array(tr[k]) for k in ('L', 'R', 'h', 'cross'))
tt = np.roll(tp, -1, 0) - np.roll(tp, 1, 0); tt /= np.linalg.norm(tt, axis=1)[:, None]
trt = np.c_[-tt[:, 1], tt[:, 0]]                    # the driver's right in (x, z): z runs south
tg = np.gradient(np.r_[th[-1], th, th[0]], step)[1:-1]
iu, il = tr['crossing']['upper'], tr['crossing']['lower']
tL, tR = crossing_widths(tr)                        # (the edges read at the bridge are not the roads' own)
left = tp - trt * tL[:, None]; right = tp + trt * tR[:, None]
track_poly = [Polygon([left[i], left[(i + 1) % n], right[(i + 1) % n], right[i]]).buffer(0.01) for i in range(n)]
track_u = unary_union(track_poly)
print('track', n, 'stations, length', tr['length'])

# ---------------------------------------------------------------- ground
print('ground')
G = []; VEG = []
for yr in (20, 26):
    xyz, cls, it = lidar(yr)
    x, z, y = xyz[:, 0] - E0, N0 - xyz[:, 1], xyz[:, 2]
    G.append(np.c_[x, z, y][cls == 2]); VEG.append(np.c_[x, z, y][cls != 2])
if WIDE:
    # outside the pack's scans: the 2008 open scan (0.5 p), the only one there (tools/fin/wide.py)
    w08 = np.load(f'{src_dir()}/Ahvenisto/geo/lidar08.npz')
    x, z, y, cls = w08['xyz'][:, 0] - E0, N0 - w08['xyz'][:, 1], w08['xyz'][:, 2], w08['cls']
    out08 = ~((x > SX0 + 1) & (x < SX1 - 1) & (z > SZ0 + 1) & (z < SZ1 - 1))
    # (its ground is the 2 m elevation model's cells, a regular lattice: read by bilinear steps below, and only those
    # within 60 m of the pack go into the triangulation with the pack's scans; the outline's 17 million cells would not fit it)
    DEM = np.c_[x, z, y][out08 & (cls == 2)]
    if os.environ.get('FIN_DROP_DEM'):          # (a test of the gap check below: a sheet's box taken out, 'x0,z0,x1,z1')
        _b = [float(v) for v in os.environ['FIN_DROP_DEM'].split(',')]
        DEM = DEM[~((DEM[:, 0] > _b[0]) & (DEM[:, 0] < _b[2]) & (DEM[:, 1] > _b[1]) & (DEM[:, 1] < _b[3]))]
    near08 = (DEM[:, 0] > SX0 - 60) & (DEM[:, 0] < SX1 + 60) & (DEM[:, 1] > SZ0 - 60) & (DEM[:, 1] < SZ1 + 60)
    G.append(DEM[near08]); VEG.append(np.c_[x, z, y][out08 & (cls != 2)])
    print(' 2008 scan outside the pack: %d ground, %d other' % ((out08 & (cls == 2)).sum(), (out08 & (cls != 2)).sum()))
    del x, z, y, cls, w08
G = np.concatenate(G); VEG = np.concatenate(VEG)
# the deck's returns: on the upper road within 16 m of the crossing and over 2.5 m above the lower road there
cxz = tp[iu]
d = G[:, :2] - cxz; u = d @ tt[iu]; v = d @ trt[iu]
deck_pts = (np.abs(u) < 16) & (v > -tL[iu] - 1.5) & (v < tR[iu] + 1.5) & (G[:, 2] > th[il] + 2.5)
# ...of which only those over the lower road's trench go: the rest is the embankment the upper road stands on
TRENCH = 0.8                                        # m past the lower road's edge: the abutments' faces (src/world/hml/ahvenisto.js draws them)
BEHIND = 2.2                                        # m more of low ground behind a face: the 2 m grid's ramp up is hidden by the wall
low = np.abs(((np.arange(n) - il + n // 2) % n) - n // 2) * step < 30
lowpoly = unary_union([Polygon([left[i] - trt[i] * TRENCH, left[(i + 1) % n] - trt[(i + 1) % n] * TRENCH,
                                right[(i + 1) % n] + trt[(i + 1) % n] * TRENCH, right[i] + trt[i] * TRENCH]).buffer(0.01) for i in np.nonzero(low)[0]])
from shapely import contains_xy
# ---------------------------------------------------------------- the deck over the lower road
span = [i for i in range(iu - 12, iu + 13) if lowpoly.buffer(0.6).contains(Point(tp[i % n]))]
a, b = span[0] - 2, span[-1] + 2
deck_pts_out = []
hw = float(max(tL[a:b + 1].max(), tR[a:b + 1].max())) + 0.5      # (the parapets stand half a metre past the tarmac)
for i in range(a, b + 1):
    # heights at the deck's two edges, the game's order: lat = +hw first (onDeck in src/world/data.js)
    y_r = th[i] + tc[i] * hw; y_l = th[i] - tc[i] * hw
    deck_pts_out.append([round(float(tp[i, 0]), 2), round(float(tp[i, 1]), 2), round(float(y_r - H0), 2), round(float(y_l - H0), 2)])
deck = {'k': 1, 'hw': round(hw, 2), 'pts': deck_pts_out, 'rs': [3] * len(deck_pts_out), 'b': 'girder', 'n': 'Ahvenisto'}
print(' deck: %d stations, %.1f m long, half width %.2f, top %.2f over the road under it' % (len(deck_pts_out), (b - a) * step, hw, th[iu] - th[il]))

deckpoly = Polygon([*(tp[i] - trt[i] * hw for i in range(a, b + 1)), *(tp[i] + trt[i] * hw for i in range(b, a - 1, -1))])

in_tr = contains_xy(lowpoly.buffer(1.0), G[:, 0], G[:, 1])
drop = deck_pts & in_tr
print(' deck returns taken out of the ground', int(drop.sum()))
Gg = G[~drop]
gx, gz = np.meshgrid(np.arange(W + 1) + X0, np.arange(H + 1) + Z0)
if WIDE:
    # the elevation model's lattice over the whole box, then the pack and 60 m round it from the triangulation
    xo, zo = DEM[:, 0].min(), DEM[:, 1].min()
    ci_, ri_ = np.round((DEM[:, 0] - xo) / 2).astype(int), np.round((DEM[:, 1] - zo) / 2).astype(int)
    # (every cell on one lattice: a sheet half a cell off lost its cells here and the ground there was drawn out, 21 Dec)
    assert np.abs((DEM[:, 0] - xo) / 2 - ci_).max() < 0.01 and np.abs((DEM[:, 1] - zo) / 2 - ri_).max() < 0.01, 'elevation model cells off the lattice: run tools/fin/wide.py again'
    lat = np.full((ri_.max() + 1, ci_.max() + 1), np.nan, 'float32'); lat[ri_, ci_] = DEM[:, 2]
    D = ndimage.map_coordinates(lat, [(gz - zo) / 2, (gx - xo) / 2], order=1, cval=np.nan).astype('float64')
    del lat, ci_, ri_
    # A sheet missing from the elevation model (ChatGPT's follow-up to #2269, agents/from-chatgpt.md, 21 Dec 2026): the
    # lattice check above holds a sheet half a cell off, but a sheet left out altogether leaves only empty cells, which the
    # fill below draws out from the nearest ground without a word. So the biggest stretch of empty cells inside the
    # outline and off the pack (worked at 8 m) is said and stops the bake past 200 by 200 m: lakes have the model's cells too.
    _hole = ~np.isfinite(D[::8, ::8])
    if CITY_LINE is not None:
        _hole &= rast([CITY_LINE], res=8.0, nx=_hole.shape[1], nz=_hole.shape[0]) > 0
    _hole &= ~(rast([box(SX0 - 50, SZ0 - 50, SX1 + 50, SZ1 + 50)], res=8.0, nx=_hole.shape[1], nz=_hole.shape[0]) > 0)   # (the pack's scans, triangulated below)
    _lab, _n = ndimage.label(_hole)
    _sz = ndimage.sum(_hole, _lab, np.arange(1, _n + 1)) * 64 if _n else np.zeros(1)
    _big = int(np.argmax(_sz)) if _n else 0
    _c = ndimage.center_of_mass(_hole, _lab, _big + 1) if _n else (0, 0)
    print(' elevation model gaps inside the outline: %d, the biggest %.0f m2 at x %.0f z %.0f' % (_n, _sz.max(), X0 + _c[1] * 8, Z0 + _c[0] * 8))
    assert _sz.max() < 40000, 'a stretch of the outline with no elevation model under it: a sheet missing? run tools/fin/wide.py again'
    if os.environ.get('FIN_GROUND_ONLY'):
        sys.exit(0)
    del _hole, _lab
    near = (gx > SX0 - 50) & (gx < SX1 + 50) & (gz > SZ0 - 50) & (gz < SZ1 + 50)
    lin = LinearNDInterpolator(Gg[:, :2], Gg[:, 2])
    D[near] = lin(gx[near], gz[near])
else:
    lin = LinearNDInterpolator(Gg[:, :2], Gg[:, 2])
    D = lin(gx, gz)
inside = (gx >= PX0 + 2) & (gx <= PX1 - 2) & (gz >= PZ0 + 2) & (gz <= PZ1 - 2) & np.isfinite(D)
# outside the pack: the nearest edge's ground, calmer the further out
idx = ndimage.distance_transform_edt(~inside, return_distances=True, return_indices=True)
dist, (ri, ci) = idx
D = D[ri, ci]
blur = ndimage.gaussian_filter(D, 12)
k = np.clip(dist / 60.0, 0, 1)
D = D * (1 - k) + blur * k
D = np.where(inside, D, D)
del idx, dist, ri, ci, blur, k, inside
Dg = D.copy()                                       # scanned ground, before the track is written in

# the track's own surface: every cell within reach takes the nearest station's plane
T = cKDTree(tp)
# (only the cells round the track are asked: the outline's box has 77 million)
_gxr, _gzr = gx.ravel(), gz.ravel()
_lo, _hi = tp.min(0) - 30, tp.max(0) + 30
_w = np.nonzero((_gxr >= _lo[0]) & (_gxr <= _hi[0]) & (_gzr >= _lo[1]) & (_gzr <= _hi[1]))[0]


class _Cells:
    def __getitem__(self, i):
        return np.c_[_gxr[i], _gzr[i]]


cells = _Cells()
dd, ii = T.query(cells[_w], distance_upper_bound=24.0)
m = np.isfinite(dd)
sel = _w[m]
cm = cells[sel]; im = ii[m]
du = np.einsum('ij,ij->i', cm - tp[im], tt[im]); dv = np.einsum('ij,ij->i', cm - tp[im], trt[im])
zs = th[im] + tg[im] * du + tc[im] * dv
past = np.where(dv < 0, -dv - tL[im], dv - tR[im])            # m past the edge (negative: on the track)
wgt = 1 - np.clip((past - 2.0) / 4.0, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)
flat = D.ravel().copy()
# near the crossing the two roads' reaches overlap: the upper road first, then the lower road's trench over it
near_x = np.linalg.norm(cm - cxz, axis=1) < 40
is_low = low[im]
ord1 = ~(near_x & is_low)
flat[sel[ord1]] = flat[sel[ord1]] * (1 - wgt[ord1]) + zs[ord1] * wgt[ord1]
# the lower road by its own stations only, hard-edged at the trench's walls under the upper road
dl, jl = cKDTree(tp[low]).query(cells[sel[near_x]])
lowi = np.nonzero(low)[0][jl]
cl = cells[sel[near_x]]
du2 = np.einsum('ij,ij->i', cl - tp[lowi], tt[lowi]); dv2 = np.einsum('ij,ij->i', cl - tp[lowi], trt[lowi])
z2 = th[lowi] + tg[lowi] * du2 + tc[lowi] * dv2
past2 = np.where(dv2 < 0, -dv2 - tL[lowi], dv2 - tR[lowi])
# under the deck the cutting is hard-edged (and BEHIND wider than the walls drawn in it); outside the deck it eases
# into the scanned banks, and never onto the upper road itself: its approach stands up to a metre past its own edge
under = contains_xy(deckpoly.buffer(0.3), cl[:, 0], cl[:, 1])
upi = np.arange(iu - 40, iu + 41) % n
du_, ju = cKDTree(tp[upi]).query(cl)
ui = upi[ju]
dvu = np.einsum('ij,ij->i', cl - tp[ui], trt[ui])
past_u = np.where(dvu < 0, -dvu - tL[ui], dvu - tR[ui])
# (beside the bridge the level strip past the lower road's edge narrows to the wing walls' line, so the bank stands behind them)
marg = TRENCH + (2.0 - TRENCH) * np.clip((past_u - 6.0) / 6.0, 0, 1)
soft = 1 - np.clip((past2 - marg) / 4.0, 0, 1); soft = soft * soft * (3 - 2 * soft)
soft = np.where(past2 < TRENCH, 1.0, soft * np.clip((past_u - 1.0) / 3.0, 0, 1))     # (the lower road itself, to the walls' line, whole)
w2 = np.where(under, (past2 < TRENCH + BEHIND).astype(float), soft)
tgt = sel[near_x]
flat[tgt] = flat[tgt] * (1 - w2) + z2 * w2
# ---- the access road's tunnel under the first hairpin's entry (Martin's photo of the portal, "Ahvenisto 1967"): the
# street from Poltinahontie into the paddock goes under the track at stations 83 to 89; the scans have the track's top as
# the ground there. Its middle line from the Topographic Database, its height the scans' road on both sides (-2.70 at
# the east mouth, -2.70 at the west: the tunnel's floor level with them), hard-edged walls 3.4 m from its middle under the
# deck, and the road's own level to 6.5 m past the deck's edges, where the wing walls hold the banks.
TUN_LINE = np.array([[186.6, 189.3], [179.2, 189.6], [166.1, 192.4], [147.6, 201.4], [138.5, 206.8]])
TUN_Y = np.array([-1.30, -2.20, -2.95, -2.90, -2.60]) + H0                    # (the scans' road at each point, outside the deck)
TUN_HW = 3.4
tline = LineString(TUN_LINE)
tun_st = [i for i in range(60, 110) if tline.distance(Point(tp[i])) < max(tL[i], tR[i]) + 1.2]
ta_, tb_ = tun_st[0] - 1, tun_st[-1] + 1
thw = float(max(tL[ta_:tb_ + 1].max(), tR[ta_:tb_ + 1].max())) + 0.5
tdeck = {'k': 1, 'hw': round(thw, 2), 'b': 'girder', 'n': 'Ahvenisto tunnel', 'rs': [3] * (tb_ - ta_ + 1),
         'pts': [[round(float(tp[i, 0]), 2), round(float(tp[i, 1]), 2), round(float(th[i] + tc[i] * thw - H0), 2), round(float(th[i] - tc[i] * thw - H0), 2)] for i in range(ta_, tb_ + 1)],
         'under': [[round(float(x), 2), round(float(z), 2), round(float(y - H0), 2)] for (x, z), y in zip(TUN_LINE, TUN_Y)], 'uhw': TUN_HW}
tdeckpoly = Polygon([*(tp[i] - trt[i] * thw for i in range(ta_, tb_ + 1)), *(tp[i] + trt[i] * thw for i in range(tb_, ta_ - 1, -1))])
cw_ = cells[_w]
near_t = _w[(np.abs(cw_[:, 0] - TUN_LINE[:, 0].mean()) < 40) & (np.abs(cw_[:, 1] - TUN_LINE[:, 1].mean()) < 30)]
cl_ = cells
from shapely import distance as _dist, points as _pts, line_locate_point
pp = _pts(cl_[near_t])
dt = _dist(tline, pp)
along = line_locate_point(tline, pp)
ty = np.interp(along, np.r_[0, np.cumsum(np.linalg.norm(np.diff(TUN_LINE, axis=0), axis=1))], TUN_Y)
outd = _dist(tdeckpoly, pp)
w_t = np.where(outd <= 0.3, (dt < TUN_HW + 2.2).astype(float), np.clip(TUN_HW + 1.0 - dt, 0, 1) * (outd < 6.5))   # (the track's own surface reaches 6 m past its edge: the road wins there)
flat[near_t] = flat[near_t] * (1 - w_t) + ty * w_t
print(' tunnel: track stations %d..%d on a deck %.1f m wide, floor %.2f m, %.2f m under the track' % (ta_, tb_, 2 * thw, TUN_Y[2] - H0, th[(ta_ + tb_) // 2] - TUN_Y[2]))
D = flat.reshape(D.shape)
hN = D
print(' ground %.1f .. %.1f m' % (D.min(), D.max()))
gx1, gz1 = gx[0].copy(), gz[:, 0].copy()           # (the grid's own x and z, kept without its two full planes)
del gx, gz, _gxr, _gzr, cells, cl_, flat, dd, ii, m

# ---------------------------------------------------------------- photo, masks
print('photo')
rgbr, _, _ = raster('rgb26'); rgb = np.moveaxis(rgbr, 0, 2)
cir, _, _ = raster('cir26')
ndvi = (cir[0].astype('float32') - cir[1]) / np.maximum(cir[0].astype('float32') + cir[1], 1)
lum = rgb.mean(2, dtype=np.float32); sat = (rgb.max(2).astype('float32') - rgb.min(2)) / np.maximum(rgb.max(2), 1)


def pack_to_grid(a, res=1.0, fill=0):
    """A pack raster (0.5 m, north up) resampled onto the bake's grid (res m), `fill` outside the pack."""
    nx, nz = int(W / res), int(H / res)
    out = np.full((nz, nx) + a.shape[2:], fill, a.dtype)
    cx = ((np.arange(nx) + 0.5) * res + X0 - PX0) * 2; cz = ((np.arange(nz) + 0.5) * res + Z0 - PZ0) * 2
    okx = (cx >= 0) & (cx < a.shape[1]); okz = (cz >= 0) & (cz < a.shape[0])
    out[np.ix_(okz, okx)] = a[np.ix_(cz[okz].astype(int), cx[okx].astype(int))]
    return out


# canopy: the highest return over the ground in each 1 m cell
chm = np.zeros((H, W), 'float32')
c_ = np.clip((VEG[:, 0] - X0).astype(int), 0, W - 1); r_ = np.clip((VEG[:, 1] - Z0).astype(int), 0, H - 1)
hag = VEG[:, 2] - Dg[r_, c_]
np.maximum.at(chm, (r_, c_), np.clip(hag, 0, 60).astype('float32'))
gcount = np.zeros((H, W), 'float32')
np.add.at(gcount, (np.clip((G[:, 1] - Z0).astype(int), 0, H - 1), np.clip((G[:, 0] - X0).astype(int), 0, W - 1)), 1)
if WIDE:                                            # (the elevation model's cells count as ground found, as before 21 Dec)
    np.add.at(gcount, (np.clip((DEM[:, 1] - Z0).astype(int), 0, H - 1), np.clip((DEM[:, 0] - X0).astype(int), 0, W - 1)), 1)
in_pack = rast([box(PX0, PZ0, PX1, PZ1)]) > 0

HAND = {8334, 8387, 8465, 8466}          # built by hand: src/world/hml/paddock.js (race control, the hall, the garages, the south building)
houses = [(p, g) for p, g in gpkg('r_M4131L_p') if p['luokka'] != 44300 and g.area > 12]
house_m = rast([g.buffer(1.0) for p, g in houses]) > 0
houses = [(p, g) for p, g in houses if p['fid'] not in HAND]
lum1, sat1, ndvi1 = pack_to_grid(lum.astype('float32')), pack_to_grid(sat), pack_to_grid(ndvi, fill=1)
ndvi8 = ndvi[::8, ::8].copy(); del lum, sat, ndvi
tall = ndimage.maximum_filter(chm, 3) > 2.0
asph = in_pack & (lum1 >= 62) & (sat1 < 0.16) & (lum1 < 215) & (ndvi1 < 0.08) & ~tall & ~house_m
asph = ndimage.binary_opening(asph, iterations=2)
bare = in_pack & (lum1 >= 110) & (ndvi1 < 0.05) & ~asph & ~tall & ~house_m & (sat1 < 0.35)
bare = ndimage.binary_opening(bare, iterations=2)
# water: the Topographic Database's lake, and open water the scans got no ground from (dark, no plants, nothing over it)
lake = [g for p, g in gpkg('m_M4131L_p') if p['luokka'] == 36200]
# the pond inside the bend at 1,300 to 1,500 m (ChatGPT's review, 21 Dec 2026: "the pond side should read open on the left
# with low reeds and an irregular water edge"): a reedy pond the scans see the bottom of, so the test below finds no water
# there; its open water read off the 2026 photo and infrared (dark and not green), in game metres
_POND = f'{HERE}/../../src/world/hml/ahvenisto-pond.json'   # (the game's reeds read it too)
if os.path.exists(_POND):
    lake.append(Polygon(json.load(open(_POND))))
nog = ndimage.uniform_filter(gcount, 7) < 0.02
pond = in_pack & nog & (lum1 < 80) & (ndvi1 < 0.12) & ~tall
pond = ndimage.binary_opening(pond, iterations=2)
lab, nl = ndimage.label(pond)
sizes = ndimage.sum(pond, lab, np.arange(1, nl + 1))
pond = np.isin(lab, 1 + np.nonzero(sizes > 250)[0])
water_m = pond | (rast(lake) > 0)
water = []
for geom, _ in rasterio.features.shapes(water_m.astype('uint8'), mask=water_m, transform=(1, 0, X0, 0, 1, Z0)):
    g = Polygon(geom['coordinates'][0], geom['coordinates'][1:]).buffer(1.5).buffer(-1.0).simplify(1.0)
    if g.is_empty or g.area < 200:
        continue
    for part in (g.geoms if hasattr(g, 'geoms') else [g]):
        mm = rast([part]) > 0
        lvl = float(np.percentile(Dg[:-1, :-1][ndimage.binary_dilation(mm, iterations=4) & ~mm & (gcount > 0)], 8)) if mm.any() else 0
        water.append({'level': round(lvl - H0, 2), 'river': False,
                      'polys': [{'outer': [[round(x, 1), round(z, 1)] for x, z in part.exterior.coords], 'holes': []}]})
        hN[:-1, :-1][mm] = np.minimum(hN[:-1, :-1][mm], lvl - 0.8)          # a bed under the level
print(' water bodies', len(water), [w['level'] for w in water])

# ---------------------------------------------------------------- roads
KIND = {12111: ('Põhimaantee', 9.0), 12112: ('Põhimaantee', 8.0), 12121: ('Tugimaantee', 7.6), 12122: ('Kõrvalmaantee', 6.6),
        12131: ('Tänav', 6.0), 12132: ('Tänav', 4.6), 12141: ('Muu tee', 3.6), 12314: ('Kergliiklustee', 2.8), 12316: ('Rada', 2.4), 12313: ('Rada', 1.2)}
roads = []; bridges = []; RP = {}                  # (RP: each road line's database row)
keep_out = track_u.buffer(3.0)
for p, g in gpkg('l_M4131L_v'):
    if p['luokka'] not in KIND:
        continue
    g = g.intersection(box(PX0, PZ0, PX1, PZ1))
    for part in (g.geoms if hasattr(g, 'geoms') else [g]):
        if part.is_empty or part.geom_type != 'LineString' or part.length < 4:
            continue
        on_track = part.intersection(keep_out).length / part.length
        if on_track > 0.5:
            continue                                 # the database's own line of the circuit: the place draws the track
        if p['versuh'] <= -11:
            continue                                 # in a tunnel (E12's under the centre): nothing on the ground over it
        if p['versuh'] == 1 and part.length >= 6:
            bridges.append((p['luokka'], part))      # on a bridge: a deck, not paint on what it crosses
            continue
        roads.append((p['luokka'], part)); RP[id(part)] = p
print(' road lines', len(roads), 'bridges', len(bridges))
# The roads' own widths (Martin, 21 Dec 2026: "What about roads and white lines and tile roads"): the Finnish Transport
# Infrastructure Agency's road register, Digiroad (CC BY 4.0; its Kanta-Häme shapefiles from
# mirrors.nic.funet.fi/index/geodata/vayla/digiroad/2025/Digiroad_K/shp/KANTA-HAME/, DR_LEVEYS_K in the folder FIN_DR):
# the paved width of each stretch in centimetres. A database line takes the median of the register's widths found
# along it (within 4 m and turned under 25 degrees, at every 8 m), when they cover half its length; else its kind's.
# In the outline's box the register measured the main roads (motorway carriageways 7 m, regional roads 6.5) and only one
# town street in fifty: the streets keep their kind's width.
RW = {}
_dr = os.environ.get('FIN_DR')
if _dr and os.path.exists(f'{_dr}/DR_LEVEYS_K.shp'):
    import shapefile as _shp
    from shapely import STRtree
    _segs, _wv = [], []
    for s_, rec_ in zip(_shp.Reader(f'{_dr}/DR_LEVEYS_K.shp').iterShapes(), _shp.Reader(f'{_dr}/DR_LEVEYS_K.shp').iterRecords()):
        if not s_.points or rec_['ARVO'] in (None, 0, 250, 400):     # (250 and 400: the register's bulk defaults for paths and streets, not measured)
            continue
        q_ = [(e - E0, N0 - n_) for e, n_, *_ in s_.points]
        if max(x for x, _ in q_) < PX0 or min(x for x, _ in q_) > PX1 or max(z for _, z in q_) < PZ0 or min(z for _, z in q_) > PZ1:
            continue
        for a_, b_ in zip(q_, q_[1:]):
            if a_ != b_:
                _segs.append(LineString([a_, b_])); _wv.append(rec_['ARVO'] / 100.0)
    _tree = STRtree(_segs); _wv = np.array(_wv)
    _dirs = np.array([[s_.coords[1][0] - s_.coords[0][0], s_.coords[1][1] - s_.coords[0][1]] for s_ in _segs])
    _dirs /= np.maximum(np.linalg.norm(_dirs, axis=1), 1e-6)[:, None]
    hit = 0
    for k, g in roads + bridges:
        if k in (12314, 12316, 12313):
            continue                                 # (a path beside a street would take the street's)
        ds_ = np.arange(2.0, max(g.length - 2.0, 2.01), 8.0)
        got = []
        for d in ds_:
            p_ = g.interpolate(float(d)); p2 = g.interpolate(float(min(d + 1.0, g.length)))
            t_ = np.array([p2.x - p_.x, p2.y - p_.y]); t_ /= max(np.linalg.norm(t_), 1e-6)
            near = _tree.query(p_.buffer(4.0))
            best = None
            for j in near:
                if abs(float(_dirs[j] @ t_)) < 0.906:            # (25 degrees)
                    continue
                dd_ = _segs[j].distance(p_)
                if dd_ <= 4.0 and (best is None or dd_ < best[0]):
                    best = (dd_, _wv[j])
            if best:
                got.append(best[1])
        if len(got) >= max(1, len(ds_) / 2):
            RW[id(g)] = float(np.clip(np.median(got), 2.5, 16.0)); hit += 1
    print(' road widths from the register: %d of %d lines, median %.1f m' % (hit, len(roads) + len(bridges), np.median(list(RW.values()) or [0])))


def road_w(k, g):
    return RW.get(id(g), KIND[k][1])


# streets laid in stone, read from street photos (Mapillary, 21 Dec 2026; OpenStreetMap's surfaces were out of reach):
# Raatihuoneenkatu from the town hall along the market square's north side (setts) and on west as the walking street
# (granite pavers); and the market square itself (setts). Game metres.
STONE_STREET = LineString([(2627.8, 906.3), (2561.2, 928.5), (2495.4, 952.9), (2496.7, 958.6), (2437.9, 981.0), (2374.9, 1003.5)]).buffer(4.0)
# (and Palokunnankatu between Linnankatu and Rauhankatu, grey setts in Martin's street pictures of 22 Dec 2026)
STONE_STREET = STONE_STREET.union(LineString([(2662.9, 1004.4), (2732.9, 977.1), (2785.9, 957.9)]).buffer(4.0))
STONE_SQUARE = Polygon([(2468.5, 865.5), (2593.0, 817.5), (2623.0, 903.5), (2498.0, 948.0)])
def stone(g):
    return g.within(STONE_STREET)


def unpaved(k, g):
    """A road the database has as unpaved (PAALLY 1; paths are the photo's anyway)."""
    return k in (12111, 12112, 12121, 12122, 12131, 12132, 12141) and RP.get(id(g), {}).get('paally') == 1
surf = np.zeros((H, W), 'uint8')
surf[bare] = GRAVEL
surf[asph] = PAVED
for cls, kinds in ((GRAVEL, (12316,)), (PAVED, (12111, 12112, 12121, 12122, 12131, 12132, 12141, 12314))):
    shp = [g.buffer(road_w(k, g) / 2, cap_style=1) for k, g in roads if k in kinds and not unpaved(k, g)]
    # (a path through the woods is whatever the photo shows; a street is paved even under a crown)
    if cls == PAVED:
        road_pav = rast(shp) > 0
        surf[road_pav] = PAVED
# the database's unpaved roads (PAALLY 1): gravel where the photo does not show tarmac
_ug = [g.buffer(road_w(k, g) / 2, cap_style=1) for k, g in roads if unpaved(k, g)]
if _ug:
    surf[(rast(_ug) > 0) & (surf != PAVED)] = GRAVEL
_trk = rast([track_u]) > 0
# bare ground the photo shows beside the circuit (21 Dec 2026, the realism run against Martin's photos: green verges to the
# tarmac's edge, no gravel traps): grass within 8 m of the tarmac, bare earth past that (the sand and rock cuts of the
# banks), never the pale gravel it was, which read as frost beside the road
_near = ndimage.binary_dilation(_trk, iterations=8) & ~_trk
surf[(surf == GRAVEL) & bare & _near] = GRASS
surf[(surf == GRAVEL) & bare] = DIRT
surf[_trk] = PAVED
surf[water_m] = WATER
print(' classes', np.bincount(surf.ravel(), minlength=5).tolist())

# ---------------------------------------------------------------- trees: the tops of the crowns
print('trees')
cs_ = ndimage.gaussian_filter(np.where(chm > 0, chm, 0), 1.0)
peak = (cs_ == ndimage.maximum_filter(cs_, 5)) & (cs_ > 4.0) & in_pack & ~house_m
# (outside the pack the canopy is 2008's: a tree only where the 2026 photo still shows plants)
scan_m = rast([box(SX0, SZ0, SX1, SZ1)]) > 0
peak &= scan_m | (ndimage.maximum_filter(ndvi1, 3) > 0.12)
blockers = (surf == PAVED) | (surf == WATER) | (rast([track_u.buffer(2.5)]) > 0) | (rast([g.buffer(2.0) for p, g in houses]) > 0)
peak &= ~ndimage.binary_dilation(blockers, iterations=1)
rr, cc = np.nonzero(peak)
T_ = []
nir1 = pack_to_grid(cir[0])
for r, c in zip(rr, cc):
    hgt = float(chm[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2].max())
    # crown: how far the canopy stays within 60 % of the top
    win = chm[max(r - 4, 0):r + 5, max(c - 4, 0):c + 5]
    crown = float(np.clip(2.0 * np.sqrt((win > 0.6 * hgt).sum() / np.pi) * 0.9, 2.5, 9.0))
    conifer = 0.0 if (nir1[r, c] > 150 and hgt < 22) else 1.0           # bright in near infrared and not tall: a broadleaf
    T_.append((X0 + c + 0.5 + rng.uniform(-0.3, 0.3), Z0 + r + 0.5 + rng.uniform(-0.3, 0.3), hgt, crown, conifer))
T_ = np.array(T_).reshape(-1, 5)
print(' trees', len(T_), 'conifers %.0f %%' % (100 * T_[:, 4].mean()), 'median height %.1f' % np.median(T_[:, 2]))
t_ground = Dg[np.clip((T_[:, 1] - Z0).astype(int), 0, H), np.clip((T_[:, 0] - X0).astype(int), 0, W)]

# ---------------------------------------------------------------- houses
print('houses')
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
os.environ['CITY'] = 'hameenlinna'
import buildings as B
mos = pack_to_grid(rgb, 1.0)
bsec = {}
vt = cKDTree(VEG[:, :2])
nb = 0
for p, g in houses:
    g = g.simplify(0.3)
    if g.geom_type != 'Polygon' or not box(PX0, PZ0, PX1, PZ1).contains(g.centroid):
        continue
    c = g.centroid
    j = vt.query_ball_point([c.x, c.y], np.sqrt(g.area) * 0.9)
    j = [k for k in j if g.contains(Point(VEG[k, 0], VEG[k, 1]))]
    # (its cells in a window round it: a raster of the whole box a house took a third of a second over the outline)
    bx0_, bz0_, bx1_, bz1_ = g.bounds
    c0_, r0_ = max(0, int(bx0_ - X0) - 1), max(0, int(bz0_ - Z0) - 1)
    c1_, r1_ = min(W, int(bx1_ - X0) + 2), min(H, int(bz1_ - Z0) + 2)
    mm = rast([g], 1.0, False, X0 + c0_, Z0 + r0_, c1_ - c0_, r1_ - r0_) > 0
    base = float(np.percentile(Dg[r0_:r1_, c0_:c1_][mm], 20)) if mm.any() else float(Dg[int(c.y - Z0), int(c.x - X0)])
    top = float(np.percentile(VEG[j, 2], 80)) if len(j) >= 4 else base + 3.2
    hgt = float(np.clip(top - base, 2.4, 30))
    ring = list(g.exterior.coords)[:-1]
    if Polygon(ring).exterior.is_ccw:               # in (x, z) with z south: counter-clockwise here is clockwise seen from above
        ring = ring[::-1]
    k = len(ring)
    V = np.array([[x + E0, N0 - z, base] for x, z in ring] + [[x + E0, N0 - z, base + hgt] for x, z in ring])
    tris = []
    for i in range(k):
        j2 = (i + 1) % k
        tris += [(i, j2, k + j2), (i, k + j2, k + i)]
    # the roof: ear-clipped by shapely's triangulation kept inside the outline
    from shapely.ops import triangulate
    for t3 in triangulate(Polygon(ring)):
        if not Polygon(ring).contains(t3.representative_point()):
            continue
        pts = np.array(t3.exterior.coords)[:3]
        idx3 = [int(np.argmin(np.linalg.norm(np.array(ring) - q, axis=1))) + k for q in pts]
        a3, b3, c3 = (np.array(ring)[i - k] for i in idx3)
        # counter-clockwise seen from above in (E, N)
        cr = (b3[0] - a3[0]) * (-(c3[1] - a3[1])) - (-(b3[1] - a3[1])) * (c3[0] - a3[0])
        tris.append(tuple(idx3) if cr > 0 else (idx3[0], idx3[2], idx3[1]))
    roof = mos[r0_:r1_, c0_:c1_][mm]
    roof_rgb = tuple(np.median(roof.reshape(-1, 3), 0)) if mm.any() else (120, 120, 125)
    key = B.sector_of(c.x + E0, N0 - c.y)
    if key not in SECS:
        continue
    wall = B.WALLS[(int(c.x * 7) ^ int(c.y * 13)) % len(B.WALLS)]
    B.emit(bsec, key, V, tris, wall, roof_rgb)
    nb += 1
print(' houses', nb)

# ---------------------------------------------------------------- photo tiles
print('tiles')
# beyond the pack: the pack's own border drawn out and blurred to a wood's tone
full = np.zeros((H * 2, W * 2, 3), 'uint8')            # 0.5 m over the whole rectangle
ox, oz = int((PX0 - X0) * 2), int((PZ0 - Z0) * 2)
full[oz:oz + rgb.shape[0], ox:ox + rgb.shape[1]] = rgb
have = np.zeros(full.shape[:2], bool); have[oz:oz + rgb.shape[0], ox:ox + rgb.shape[1]] = True
wood = np.median(rgb[::8, ::8].reshape(-1, 3)[(ndvi8.ravel() > 0.3)], 0)
del rgb, rgbr, cir
# (worked at 4 m a pixel and laid over the missing parts only: at 0.5 m the outline's box is 300 million pixels)
QF = 8
fs, hs = full[::QF, ::QF], have[::QF, ::QF]
_, (ri, ci) = ndimage.distance_transform_edt(~hs, return_distances=True, return_indices=True)
dist2 = np.hypot(ri - np.arange(fs.shape[0])[:, None], ci - np.arange(fs.shape[1])[None, :]) * QF
es = fs[ri, ci]
soft = np.stack([ndimage.gaussian_filter(es[..., k].astype('float32'), 14 / QF) for k in range(3)], -1)
kk = np.clip(dist2 / 80.0, 0, 1)[..., None]
es = (soft * (1 - kk) + wood * kk).astype('uint8')
miss = np.nonzero(~have)
ext = full
ext[miss] = es[np.minimum(miss[0] // QF, es.shape[0] - 1), np.minimum(miss[1] // QF, es.shape[1] - 1)]
del miss, es, soft, kk, dist2, ri, ci, fs, hs
# The cutting's banks by the bridge (Martin, 20 Dec 2026, of the first pictures under it: "review all under and oerpasses
# so that they make sense"): the photo there is the upper road, its shadow and the crowns over it, smeared down a bank
# cut steeper than the land was. Within 45 m of the crossing, ground steeper than 1 in 3 that is neither road is given
# a mown bank's tone with a third of the photo's own light and dark left in it, eased in over 2 m.
gz_, gx_ = np.gradient(D, gz1, gx1)
steep = np.hypot(gz_, gx_)
fx = (np.arange(full.shape[1]) + 0.5) / 2 + X0; fz = (np.arange(full.shape[0]) + 0.5) / 2 + Z0
c0 = tp[iu]; bx0, bx1 = np.searchsorted(fx, [c0[0] - 45, c0[0] + 45]); bz0, bz1 = np.searchsorted(fz, [c0[1] - 45, c0[1] + 45])
FX, FZ = np.meshgrid(fx[bx0:bx1], fz[bz0:bz1])
st = ndimage.map_coordinates(steep, [(FZ - gz1[0]) / (gz1[1] - gz1[0]), (FX - gx1[0]) / (gx1[1] - gx1[0])], order=1, mode='nearest')
dq, jq = cKDTree(tp).query(np.c_[FX.ravel(), FZ.ravel()])
dvq = np.einsum('ij,ij->i', np.c_[FX.ravel(), FZ.ravel()] - tp[jq], trt[jq])
offq = np.where(dvq < 0, -dvq - tL[jq], dvq - tR[jq]).reshape(FX.shape)
kb = np.clip((st - 0.33) / 0.2, 0, 1) * np.clip((offq - 0.6) / 2.0, 0, 1) * np.clip((45 - np.hypot(FX - c0[0], FZ - c0[1])) / 10.0, 0, 1)
kb = ndimage.gaussian_filter(kb, 2)[..., None]
patch = ext[bz0:bz1, bx0:bx1].astype('float32')
lumq = patch.mean(2, keepdims=True); lumq = lumq - ndimage.gaussian_filter(lumq[..., 0], 8)[..., None]
bank = wood * np.array([1.12, 1.18, 0.95]) + lumq * 0.33
ext[bz0:bz1, bx0:bx1] = np.clip(patch * (1 - kb) + bank * kb, 0, 255).astype('uint8')
print(' banks toned: %.0f m2' % (kb.sum() / 4))

# ---- pavements, yards, squares and car parks off the 2026 photo (Martin, 21 Dec 2026, of the town between the streets:
# "Regular land needs perhaps some realism all over?", "Zigzaggy road edges in city, also on track", "Do you have info on
# kerbs and sidewalks? All the area between houses is flat"). Neither Digiroad (walkways along a tenth of the centre's
# streets) nor the Topographic Database has the pavements, so the photo says where the ground is hard: grey and not green,
# lit (or in a house's shadow beside such ground), within 40 m of a house, under no crown, off water and the railway. The
# pieces are drawn as the game's tarmac in each piece's own photo tone with rounded edges (`areas`, t 1), and the 1 m
# surface grid is paved only inside them, so neither the photo's 0.6 m pixels nor the grid's 1 m cells show as steps. In
# the circuit's pack the photo's tarmac (`asph`, read there with the infrared) goes the same way: its aprons and paddock
# edges were the grid's stepped cells.
print('pavements')
PV = np.zeros((H, W), bool); SH = np.zeros((H, W), bool)
CR = np.zeros((H, W, 3), 'uint8')
for z0_ in range(0, H, 256):
    z1_ = min(H, z0_ + 256)
    blk = ext[z0_ * 2:z1_ * 2, :W * 2].reshape(z1_ - z0_, 2, W, 2, 3).mean((1, 3), dtype=np.float32)
    CR[z0_:z1_] = blk.astype('uint8')
    r_, g_, b_ = blk[..., 0], blk[..., 1], blk[..., 2]
    mx_, mn_ = blk.max(2), blk.min(2); lm_ = blk.mean(2)
    ng_ = (g_ - (r_ + b_) / 2) < 4
    PV[z0_:z1_] = ((mx_ - mn_) / np.maximum(mx_, 1) < 0.15) & (lm_ > 85) & (lm_ < 225) & ng_
    SH[z0_:z1_] = (lm_ <= 85) & (lm_ > 45) & ng_ & (b_ >= r_)
    del blk
rails = [g for p, g in gpkg('l_M4131L_v') if 14000 <= (p['luokka'] or 0) < 15000]
foot = rast([g for p, g in gpkg('r_M4131L_p') if p['luokka'] != 44300]) > 0
# within 40 m of a house (worked at 4 m), off crowns, water, the railway and the circuit's pack
near = ndimage.binary_dilation(foot.reshape(H // 4, 4, W // 4, 4).any((1, 3)), iterations=10)
near = np.repeat(np.repeat(near, 4, 0), 4, 1)
off = (ndimage.maximum_filter(chm, 3) > 2.0) | ndimage.binary_dilation(water_m, iterations=2) | (rast([g.buffer(3.0) for g in rails]) > 0) | foot
town_ok = near & ~off & ~in_pack
SH &= ndimage.binary_dilation(PV, iterations=4)
cand = (PV | SH) & town_ok
cand = ndimage.binary_closing(cand, iterations=2) & town_ok
cand = ndimage.binary_opening(cand, iterations=1)
# the pack's own reading, with the circuit's track left to its own edges
cand |= asph & ~(rast([track_u.buffer(0.3)]) > 0)
cand &= ~road_pav | in_pack
lab, nl = ndimage.label(cand)
idx = np.arange(1, nl + 1)
big = ndimage.sum(cand, lab, idx); lit = ndimage.sum(PV & cand, lab, idx)
keep_ = (big >= 30) & (lit / np.maximum(big, 1) > 0.45)
lab[~np.isin(lab, idx[keep_])] = 0
cols = np.stack([ndimage.mean(CR[..., k], lab * (PV & cand), idx) for k in range(3)], 1)
del PV, SH, near, off, town_ok, CR
# the old stepped reading of the pack's tarmac out of the grid; paved again below inside the smooth pieces
surf[asph & (surf == PAVED) & ~road_pav & ~(rast([track_u]) > 0)] = GRASS
pave_polys, npts = [], 0
for geom, v in rasterio.features.shapes(lab.astype('int32'), mask=lab > 0, transform=(1, 0, X0, 0, 1, Z0)):
    g = Polygon(geom['coordinates'][0], geom['coordinates'][1:])
    g = g.buffer(0.8, join_style=1).buffer(-1.4, join_style=1).buffer(0.6, join_style=1).simplify(0.35)
    if g.is_empty or g.area < 25:
        continue
    c_ = cols[int(v) - 1]
    for part in (g.geoms if hasattr(g, 'geoms') else [g]):
        if part.area < 25:
            continue
        a = {'t': 1, 'c': [int(c_[0]), int(c_[1]), int(c_[2])],
             'outer': [[round(x, 1), round(z, 1)] for x, z in part.exterior.coords[:-1]]}
        hl = [[[round(x, 1), round(z, 1)] for x, z in h.coords[:-1]] for h in part.interiors if Polygon(h).area > 6]
        if hl:
            a['holes'] = hl
        pave_polys.append(a); npts += len(a['outer']) + sum(len(h) for h in hl)
pm = rast([Polygon(a['outer'], a.get('holes', [])) for a in pave_polys]) > 0
surf[pm & (surf != WATER)] = PAVED
del lab, cand, pm
print(' pavements: %d pieces, %d points, %.2f km2' % (len(pave_polys), npts, sum(Polygon(a['outer']).area for a in pave_polys) / 1e6))
# ---- the circuit's daylight structure (ChatGPT's dry plan of 21 Dec 2026, #2274: "Estimate sky exposure from 8 directions
# with 2, 4, 8 and 16 m taps ... Separate close contact occlusion from broad canopy shade ... Check the orthophoto's existing
# shadows first to avoid double darkening"). The photo was flown at midday with the crowns' shade in it, so the crowns are
# left out (their shade is the photo's own) and what is added is the ground's own: the foot of a cut or a bank, a ditch's
# bottom, the lower road's trench at the crossing, the tunnel's approaches. For each 1 m node the steepest rise in 8
# bearings, near (2 and 4 m) and broad (8 and 16 m) apart, the mean of their sines the share of sky the ground hides; the
# photo darkened by at most a quarter there (near 0.5, broad 0.25, the broad blurred 1.5 m), eased out over the pack's last
# 40 m. A ground photo that already shows a shadow there is darkened less (by its own brightness against the 15 m mean).
ox_, oz_ = int(SX0 - 20 - X0), int(SZ0 - 20 - Z0)
hb = hN[oz_:oz_ + int(SZ1 - SZ0 + 40), ox_:ox_ + int(SX1 - SX0 + 40)].astype('float32')
near_o = np.zeros_like(hb); broad_o = np.zeros_like(hb)
for b_ in range(8):
    a_ = b_ * np.pi / 4; dx_, dz_ = np.cos(a_), np.sin(a_)
    for taps, acc in (((2, 4), near_o), ((8, 16), broad_o)):
        best = np.zeros_like(hb)
        for t_ in taps:
            sh = ndimage.shift(hb, (-dz_ * t_, -dx_ * t_), order=1, mode='nearest')
            best = np.maximum(best, np.arctan(np.maximum(sh - hb, 0) / t_))
        acc += np.sin(best) / 8
broad_o = ndimage.gaussian_filter(broad_o, 1.5)
canopy = ndimage.binary_dilation(chm[oz_:oz_ + hb.shape[0], ox_:ox_ + hb.shape[1]] > 2.0, iterations=2)
dark = np.clip(0.5 * near_o + 0.25 * broad_o, 0, 0.25) * ~canopy
_ry, _rx = np.arange(hb.shape[0])[:, None], np.arange(hb.shape[1])[None, :]
ex_ = np.minimum(np.minimum(_rx - 20, hb.shape[1] - 21 - _rx), np.minimum(_ry - 20, hb.shape[0] - 21 - _ry)).astype('float32')
dark *= np.clip(ex_ / 40.0, 0, 1)
dark2 = np.repeat(np.repeat(dark, 2, 0), 2, 1)
r0e, c0e = oz_ * 2, ox_ * 2
pe = ext[r0e:r0e + dark2.shape[0], c0e:c0e + dark2.shape[1]]
lumP = pe.mean(2); rel = lumP / np.maximum(ndimage.uniform_filter(lumP, 30), 1)
dark2 = dark2[:pe.shape[0], :pe.shape[1]] * np.clip(rel, 0.4, 1.0)          # (a shadow the photo already has: less)
ext[r0e:r0e + pe.shape[0], c0e:c0e + pe.shape[1]] = np.clip(pe * (1 - dark2[..., None]), 0, 255).astype('uint8')
print(' daylight structure: %.0f m2 darkened over 3 %%, mean %.1f %%, most %.0f %%' % ((dark > 0.03).sum(), 100 * dark[dark > 0.03].mean() if (dark > 0.03).any() else 0, 100 * dark.max()))
del hb, near_o, broad_o, canopy, dark, dark2, pe, lumP, rel, ex_
sec_meta = []
for sx, sz in SECS:
    div = 2 if (sx, sz) in HI else 1
    sec_meta.append([sx, sz, div])
    t = SECTOR / div
    for j in range(div):
        for i in range(div):
            x0 = GRID0 + sx * SECTOR + i * t; z0 = GRID0 + sz * SECTOR + j * t
            c0, r0 = int((x0 - X0) * 2), int((z0 - Z0) * 2)
            im = Image.fromarray(ext[r0:r0 + int(t * 2), c0:c0 + int(t * 2)]).resize((1024, 1024), Image.LANCZOS)
            im.save(f'{OUT}/ortho/{sx}_{sz}_{i}_{j}.jpg', quality=88)

# ---------------------------------------------------------------- the roads' bridges
# (the database's level 1, 21 Dec 2026, with the town; Martin, the same afternoon: "check all the lessons learned from
# pärnu ... regarding over and underpasses. shaping, paint on wrong layers, wideness ... gaps and jumps"). Each a deck
# along its line; the elevation model has the bridges taken out, so the ground under a span is the road or the river
# below, and the 2 m model falls off an abutment's face over its last metres: a deck's end takes the road's own height
# 4 to 10 m out on its approach (the embankment's top), the approach's ground within the road's width plus 2 m is
# graded to meet the deck at the deck's own slope (Hermite, 18 m; Pärnu's Papiniidu, 14 Dec), and the deck's first
# 2.5 m have the ground just under it, so no step or gap shows at a joint. Done before the squares are written.
road_decks = []; road_bridges = []
APPROACH, JOINT = 18.0, 2.5
def ground_at(x, z):
    return float(hN[int(np.clip(round(z - Z0), 0, hN.shape[0] - 1)), int(np.clip(round(x - X0), 0, hN.shape[1] - 1))])      # (1 m nodes)
_graded = 0
_wet = unary_union([Polygon(pl['outer']) for w_ in water for pl in w_['polys']]).buffer(0) if water else None
for k, g in bridges:
    L_ = g.length
    if L_ < 3.0:
        continue
    ds = np.linspace(0, L_, max(2, int(np.ceil(L_ / 2.0)) + 1))
    p0, p1 = np.array(g.coords[0]), np.array(g.coords[-1])
    u0 = p0 - np.array(g.interpolate(min(1.0, L_ / 2)).coords[0]); u0 /= max(np.linalg.norm(u0), 1e-6)
    u1 = p1 - np.array(g.interpolate(max(0.0, L_ - 1.0)).coords[0]); u1 /= max(np.linalg.norm(u1), 1e-6)
    # the approach's own height: the median of the ground 4 to 10 m out, or nearer if that is higher (a ramp up to it)
    def end_y(p, u):
        far = float(np.median([ground_at(*(p + u * s_)) for s_ in (4, 5, 6, 7, 8, 9, 10)]))
        return max(far, ground_at(*(p + u * 1.5)))
    y0, y1 = end_y(p0, u0), end_y(p1, u1)
    hw_ = road_w(k, g) / 2 + 0.4
    crest = min(1.2, L_ / 80)
    pts_ = []
    for d in ds:
        q = g.interpolate(float(d)); f = d / L_
        y = y0 + (y1 - y0) * f + crest * np.sin(np.pi * f)
        pts_.append([round(q.x, 2), round(q.y, 2), round(float(y - H0), 2), round(float(y - H0), 2)])
    dk_ = {'k': 1, 'hw': round(hw_, 2), 'pts': pts_, 'rs': [3] * len(pts_), 'b': 'girder', 'n': 'silta'}
    if _wet is not None and g.intersection(_wet).length > max(8.0, 0.3 * L_):
        dk_['w'] = 1                                   # (over water: piers and a beam, src/world/decks.js; not a span over land)
    road_decks.append(dk_)
    road_bridges.append((k, g))
    # the approaches and the joints: cells within the road's half width plus 2 m of the line's straight run outwards
    for p, u, ye, sl in ((p0, u0, y0, ((y0 - y1) / L_ - crest * np.pi / L_)), (p1, u1, y1, ((y1 - y0) / L_ - crest * np.pi / L_))):
        # sl: the deck's rise per metre going outwards from this end (its crest falls towards the ends)
        nrm = np.array([-u[1], u[0]])
        x0_, x1_ = int(np.floor(min(p[0], p[0] + u[0] * APPROACH, p[0] - u[0] * JOINT) - hw_ - 3)), int(np.ceil(max(p[0], p[0] + u[0] * APPROACH, p[0] - u[0] * JOINT) + hw_ + 3))
        z0_, z1_ = int(np.floor(min(p[1], p[1] + u[1] * APPROACH, p[1] - u[1] * JOINT) - hw_ - 3)), int(np.ceil(max(p[1], p[1] + u[1] * APPROACH, p[1] - u[1] * JOINT) + hw_ + 3))
        c0_, c1_ = max(0, x0_ - int(X0)), min(hN.shape[1], x1_ - int(X0) + 1)
        r0_, r1_ = max(0, z0_ - int(Z0)), min(hN.shape[0], z1_ - int(Z0) + 1)
        if c1_ <= c0_ or r1_ <= r0_:
            continue
        cx_, cz_ = np.meshgrid(np.arange(c0_, c1_) + X0, np.arange(r0_, r1_) + Z0)
        along = (cx_ - p[0]) * u[0] + (cz_ - p[1]) * u[1]          # metres out from the deck's end
        side = np.abs((cx_ - p[0]) * nrm[0] + (cz_ - p[1]) * nrm[1])
        cur = hN[r0_:r1_, c0_:c1_]
        yA = ground_at(*(p + u * APPROACH))
        # Hermite from the deck's end (its height and slope) to the ground at APPROACH m (level there)
        t_ = np.clip(along / APPROACH, 0, 1)
        h00, h10, h01 = 2 * t_ ** 3 - 3 * t_ ** 2 + 1, t_ ** 3 - 2 * t_ ** 2 + t_, -2 * t_ ** 3 + 3 * t_ ** 2
        ramp = h00 * ye + h10 * sl * APPROACH + h01 * yA
        wside = np.clip((hw_ + 2.0 - side) / 2.0, 0, 1)            # whole over the road and a metre past, 2 m out
        wout = np.where(along >= 0, np.clip((APPROACH - along) / 4.0, 0, 1), 0) * wside
        tgt = np.where(along >= 0, ramp, ye - 0.3)
        wjoint = np.where((along < 0) & (along > -JOINT), np.clip((hw_ + 0.5 - side) / 1.0, 0, 1), 0)
        new_ = cur * (1 - wout) + tgt * wout
        new_ = new_ * (1 - wjoint) + (ye - 0.3) * wjoint
        hN[r0_:r1_, c0_:c1_] = new_
        _graded += 1
# the roads and paths under the spans: the elevation model keeps some bridges as a bank (a path's underpass under a short
# road bridge came out as a 4 m hump over the road, 21 Dec): each line that crosses a span runs under it at the
# height of its own ground 3 to 6 m outside the span on either side, straight between, where that leaves 2.2 m under the deck
from shapely import STRtree as _STR
_low = [(k, g) for k, g in roads]
_lt = _STR([g for _, g in _low])
_carved = 0
for (kb, gb), dk in zip(road_bridges, road_decks):
    foot = gb.buffer(dk['hw'] + 0.3, cap_style=2)
    ytop = min(min(p_[2], p_[3]) for p_ in dk['pts']) + H0
    # (the database splits a path where it meets another under the span: the lines near it joined end to end first)
    _near = [(k, g.intersection(foot.buffer(14.0))) for k, g in (_low[j] for j in _lt.query(foot.buffer(14.0)))]
    _kw = {}
    for k, g in _near:
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type == 'LineString' and part.length > 0:
                _kw[part.wkb] = k
    from shapely.ops import linemerge as _lm
    _m = _lm([wkb.loads(w_) for w_ in _kw]) if _kw else None
    for g in (getattr(_m, 'geoms', [_m]) if _m is not None and not _m.is_empty else []):
        k = max((_kw[w_] for w_ in _kw if wkb.loads(w_).distance(g) < 0.01), key=lambda k_: KIND[k_][1], default=12316)
        cut = g.intersection(foot)
        if cut.is_empty or cut.length < 1.0:
            continue
        for part in getattr(cut, 'geoms', [cut]):
            if part.length < 1.0:
                continue
            t0, t1 = sorted((g.project(Point(part.coords[0])), g.project(Point(part.coords[-1]))))
            if t0 < 3.0 or t1 > g.length - 3.0:
                continue                                   # (a line that ends under the span: not through it)
            # (its own ground 3 to 6 m out, or 10 to 13 m out where the model's bank reaches further: the lower)
            OUT_ = lambda t, sg, ss: float(np.median([ground_at(*g.interpolate(float(np.clip(t + sg * s_, 0, g.length))).coords[0]) for s_ in ss]))
            ya = min(OUT_(t0, -1, (3, 4, 5, 6)), OUT_(t0, -1, (10, 11, 12, 13)))
            yb = min(OUT_(t1, 1, (3, 4, 5, 6)), OUT_(t1, 1, (10, 11, 12, 13)))
            if ytop - max(ya, yb) < 2.2:
                continue                                   # (no room: at the deck's level, not under it)
            hw_l = road_w(k, g) / 2 + 1.0
            ta_, tb_ = max(0.0, t0 - 12.0), min(g.length, t1 + 12.0)
            seg = LineString([g.interpolate(float(t)).coords[0] for t in np.r_[np.arange(ta_, tb_, 1.0), tb_]])
            bx0, bz0, bx1, bz1 = seg.buffer(hw_l + 2).bounds
            c0_, c1_ = max(0, int(bx0 - X0)), min(hN.shape[1], int(bx1 - X0) + 2)
            r0_, r1_ = max(0, int(bz0 - Z0)), min(hN.shape[0], int(bz1 - Z0) + 2)
            from shapely import points as _pp, distance as _dd, line_locate_point as _llp
            cx_, cz_ = np.meshgrid(np.arange(c0_, c1_) + X0, np.arange(r0_, r1_) + Z0)
            pts_c = _pp(cx_.ravel(), cz_.ravel())
            dl = _dd(seg, pts_c).reshape(cx_.shape)
            tt_ = (_llp(g, pts_c).reshape(cx_.shape) - ta_) / max(tb_ - ta_, 1e-6)
            ya, yb = ground_at(*g.interpolate(ta_).coords[0]), ground_at(*g.interpolate(tb_).coords[0])
            want = ya + (yb - ya) * np.clip(tt_, 0, 1)
            w_ = np.clip((hw_l + 2.0 - dl) / 2.0, 0, 1)
            cur = hN[r0_:r1_, c0_:c1_]
            hN[r0_:r1_, c0_:c1_] = np.where(want < cur, cur * (1 - w_) + want * w_, cur)
            _carved += 1
print(' lines under the spans cut through their banks', _carved)
print(' road bridges', len(road_decks), 'longest %.0f m, approaches graded %d' % (max([b_[1].length for b_ in bridges] or [0]), _graded))

# ---------------------------------------------------------------- sectors
print('sectors')
os.environ.setdefault('CITY', 'hameenlinna')
bnd = box(PX0 + 8, PZ0 + 8, PX1 - 8, PZ1 - 8)
if CITY_LINE is not None:            # the map's edge: the outline 150 m out, inside the squares baked and the photo
    _sq = unary_union([box(GRID0 + sx * SECTOR, GRID0 + sz * SECTOR, GRID0 + (sx + 1) * SECTOR, GRID0 + (sz + 1) * SECTOR) for sx, sz in SECS])
    _b = CITY_LINE.buffer(150).intersection(_sq.buffer(-8, join_style=2)).intersection(bnd)
    bnd = max(getattr(_b, 'geoms', [_b]), key=lambda g: g.area).simplify(4)
S, FINE, MARGIN, SDF_RES = int(SECTOR), 0.25, 16.0, 0.5
solid = [g for p, g in houses]
trunks = cKDTree(T_[:, :2]) if len(T_) else None
t_sec = np.floor((T_[:, :2] - GRID0) / SECTOR).astype(int)
total = 0
for sx, sz in SECS:
    x0, z0 = GRID0 + sx * SECTOR, GRID0 + sz * SECTOR
    c0, r0 = int(x0 - X0), int(z0 - Z0)
    hm = hN[r0:r0 + S + 1:2, c0:c0 + S + 1:2]
    hq = np.clip(np.round((hm - H0 + 100.0) / Q), 0, 65535).astype('<u2')
    sf = surf[r0:r0 + S, c0:c0 + S]
    wb = box(x0 - MARGIN, z0 - MARGIN, x0 + SECTOR + MARGIN, z0 + SECTOR + MARGIN)
    shapes = [g for g in solid if g.intersects(wb)]
    if trunks is not None:
        for i in trunks.query_ball_point([x0 + SECTOR / 2, z0 + SECTOR / 2], (SECTOR / 2 + MARGIN) * 1.42):
            shapes.append(Point(T_[i, 0], T_[i, 1]).buffer(min(0.45, max(0.14, 0.035 * T_[i, 2])), 6))
    outside = wb.difference(bnd)
    if not outside.is_empty:
        shapes.append(outside)
    nf = int((SECTOR + 2 * MARGIN) / FINE)
    occ = rast(shapes, FINE, True, x0 - MARGIN, z0 - MARGIN, nf, nf) > 0
    sd = (ndimage.distance_transform_edt(~occ) - ndimage.distance_transform_edt(occ)) * FINE if occ.any() else np.full(occ.shape, 99.0)
    s4 = (sd[:-1, :-1] + sd[1:, :-1] + sd[:-1, 1:] + sd[1:, 1:]) / 4.0
    b_ = int(MARGIN / FINE) - 1
    nd = int(SECTOR / SDF_RES) + 1
    sdq = np.clip(np.round((s4[b_:b_ + 2 * nd - 1:2, b_:b_ + 2 * nd - 1:2] + 4.0) / 16.0 * 255), 0, 255).astype('uint8')
    assert sdq.shape == (nd, nd) and hq.shape == (S // 2 + 1,) * 2
    m_ = (t_sec[:, 0] == sx) & (t_sec[:, 1] == sz)
    rec = np.zeros(int(m_.sum()), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('h', '<f4'), ('c', '<f4'), ('k', '<f4')])
    rec['x'] = T_[m_, 0]; rec['z'] = T_[m_, 1]; rec['y'] = t_ground[m_] - H0
    rec['h'] = T_[m_, 2]; rec['c'] = np.clip(T_[m_, 3], 1.5, 16); rec['k'] = T_[m_, 4]
    nv, bbytes = B.pack(bsec, (sx, sz), x0, z0)
    head = struct.pack('<4s7I', b'KVS1', hq.shape[0], sf.shape[0], nd, nv, len(rec), 0, 0)
    blob = gzip.compress(head + hq.tobytes() + sf.tobytes() + sdq.tobytes() + bbytes + rec.tobytes(), 6)
    open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(blob)
    total += len(blob)
    print(f'  {sx},{sz}  {len(blob) / 1e6:.2f} MB  trees {len(rec)}  tris {nv // 3}')

# ---------------------------------------------------------------- far scenery, vectors, meta
CRES = 32.0
CX0 = CZ0 = min(-2720.0, X0 - 1920.0, Z0 - 1920.0)
CX1 = CZ1 = max(2400.0, X1 + 2400.0, Z1 + 2400.0)    # (square: the far picture is one square picture over it)
cnx, cnz = int((CX1 - CX0) / CRES) + 1, int((CZ1 - CZ0) / CRES) + 1
cxs = np.clip(((np.arange(cnx) * CRES + CX0) - X0).astype(int), 0, W); czs = np.clip(((np.arange(cnz) * CRES + CZ0) - Z0).astype(int), 0, H)
far_ = ndimage.gaussian_filter(Dg, 8)[np.ix_(czs, cxs)]
far_ = ndimage.gaussian_filter(far_, 1.0)
np.clip(np.round((far_ - H0 + 100.0) / Q), 0, 65535).astype('<u2').tofile(f'{OUT}/coarse.bin')
# the far ground's picture: the photo where there is one, the wood's tone beyond
OVN = 1024 if CX1 - CX0 <= 5120 else 2048 if CX1 - CX0 <= 10240 else 4096   # (the outline's box: 4096 px, some 3.7 m a pixel)
ov = np.zeros((OVN, OVN, 3), 'float32') + wood
sc = OVN / (CX1 - CX0)
sm_ = Image.fromarray(ext).resize((int(W * sc), int(H * sc)), Image.LANCZOS)
ov_im = Image.fromarray(ov.astype('uint8')); ov_im.paste(sm_, (int((X0 - CX0) * sc), int((Z0 - CZ0) * sc)))
ov_im.save(f'{OUT}/ortho/overview.jpg', quality=85)


def tone(xs, zs):
    c = ext[np.clip(((np.asarray(zs) - Z0) * 2).astype(int), 0, ext.shape[0] - 1), np.clip(((np.asarray(xs) - X0) * 2).astype(int), 0, ext.shape[1] - 1)].astype(float)
    s_ = (c.max(1) - c.min(1)) / np.maximum(c.max(1), 1)
    g = c[s_ < 0.16] if (s_ < 0.16).sum() >= 6 else c
    return [int(round(v)) for v in np.median(g, 0)] if len(g) >= 6 else None


road_lines = []
for k, g in roads:
    w_ = round(road_w(k, g), 1)
    un = unpaved(k, g)
    row = RP.get(id(g), {})
    st = stone(g)
    g = g.simplify(0.4)
    r = {'name': '', 'type': KIND[k][0], 'w': w_, 'pts': [[round(x, 1), round(z, 1)] for x, z in g.coords]}
    if st:                                          # setts or pavers, no lines (tools/fin/README.md)
        r['s'] = 1; r['nomark'] = True
        road_lines.append(r)
        continue
    # Finland's lines: all white since the end of May 2023 (the Road Traffic Act of 2018 and its three years' change; the
    # yellow centre lines were painted over, Yle 12 Jun 2023): a dashed centre, solid on four lanes; the main and
    # regional roads carry solid white edge lines. (`yc`, a yellow centre, stays in src/world/roads.js for a road that
    # is to keep one.)
    if not un and k in (12111, 12112, 12121, 12122) and w_ >= 5.5:
        r['edges'] = True
    if k == 12316 or k == 12313 or un:
        r['s'] = 2 if (k == 12316 or un) else 3
    elif g.length > 6:
        d_ = np.arange(2.0, g.length - 1.0, 3.0)
        q = [g.interpolate(float(v)) for v in d_]
        c = tone([p_.x for p_ in q], [p_.y for p_ in q]) if q else None
        if c:
            r['c'] = c
    road_lines.append(r)
# the roads on the bridges: their lines drawn on the deck (e 1, src/world/roads.js), nothing painted on the ground or the
# lower road under them (src/world/roadtex.js); tools/bake/under_decks.py then gives a span over land its own top
for k, g in road_bridges:
    w_ = round(road_w(k, g), 1)
    r = {'name': '', 'type': KIND[k][0], 'w': w_, 'e': 1, 'pts': [[round(x, 1), round(z, 1)] for x, z in g.simplify(0.4).coords]}
    if unpaved(k, g):
        r['s'] = 2
    elif k in (12111, 12112, 12121, 12122) and w_ >= 5.5:
        r['edges'] = True
    road_lines.append(r)
meta = {
    'origin': {'e': E0, 'n': N0, 'h': H0, 'crs': 'EPSG:3067'},
    'sector': {'size': SECTOR, 'grid0': GRID0, 'list': sec_meta},
    'coarse': {'x0': CX0, 'z0': CZ0, 'x1': CX1, 'z1': CZ1, 'res': CRES, 'nx': cnx, 'nz': cnz},
    'height': {'res': 2.0, 'n': S // 2 + 1, 'scale': Q, 'offset': -100.0},
    'surface': {'res': 1.0, 'n': S, 'classes': ['grass', 'paved', 'gravel', 'dirt', 'water']},
    'sdf': {'res': SDF_RES, 'n': int(SECTOR / SDF_RES) + 1, 'min': -4.0, 'max': 12.0},
    'ortho': {'px': 1024, 'x': []},
    'lowres': 0.5,
    'boundary': [[round(x, 1), round(z, 1)] for x, z in bnd.exterior.coords],
    'riverLevel': min([w['level'] for w in water] or [0]),
    'start': {'x': round(float(tp[0, 0]), 1), 'z': round(float(tp[0, 1]), 1), 'heading': 0.0},
    'attribution': 'Ortokuva 2026, laserkeilausaineisto 0,5 p (%s), Maastotietokanta 2025: Maanmittauslaitos, CC BY 4.0' % ('2008, 2020, 2026' if WIDE else '2020, 2026') + ('; Digiroad 2025: Väylävirasto, CC BY 4.0' if os.environ.get('FIN_DR') else ''),
    'stage': {'by': 'tools/fin/bake.py', 'pack': [SX0, SZ0, SX1, SZ1], 'photo': [PX0, PZ0, PX1, PZ1], 'note': 'the 2008 scan outside the pack (tools/fin/wide.py)' if WIDE else 'ground and photo beyond the pack are its edge drawn out'},
}
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False)
# the track's tarmac as painted ground: runs of 24 stations (the lap crosses itself, so not one outline)
OUT_PAINT = 0.15                                    # m past the measured edge: the painted line's outer side
areas = []
areas += pave_polys            # (painted first: the track's runs and the stone square over them)
for i0 in range(0, n, 24):
    k = [(i0 + j) % n for j in range(26)]
    lo = left[k] - trt[k] * OUT_PAINT; ro = right[k] + trt[k] * OUT_PAINT
    areas.append({'t': 1, 'outer': [[round(float(x), 2), round(float(z), 2)] for x, z in np.r_[lo, ro[::-1]]]})
if STONE_SQUARE.intersects(bnd):
    areas.append({'t': 2, 'outer': [[round(x, 1), round(z, 1)] for x, z in STONE_SQUARE.exterior.coords]})
# Palokunnankatu's parking bay on its south side, setts, between the kerb's bulges at the crossings (Martin's street
# pictures of 22 Dec 2026; the kerb itself is src/world/hml/kerbwalk.js, whose `bays` this follows: keep the two alike)
def _bay(line, a, b, depth, run, hw=3.0):
    import math as _m
    segs, acc = [], 0.0
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        l = _m.hypot(bx - ax, bz - az); segs.append((ax, az, (bx - ax) / l, (bz - az) / l, acc, l)); acc += l
    def at(s):
        g = next((q for q in segs if s <= q[4] + q[5]), segs[-1]); u = s - g[4]
        return g[0] + g[2] * u, g[1] + g[3] * u, g[2], g[3]
    inner, outer = [], []
    for i in range(int(b - a) + 3):
        s = a - 1 + i; x, z, tx, tz = at(s); t = min(1, max(0, min(s - a, b - s) / run)); d = depth * t * t * (3 - 2 * t)
        inner.append([round(x - tz * (hw - 0.3), 1), round(z + tx * (hw - 0.3), 1)])
        outer.append([round(x - tz * (hw + d + 0.15), 1), round(z + tx * (hw + d + 0.15), 1)])
    return inner + outer[::-1] + [inner[0]]
_BAY_LINE = [(2662.9, 1004.4), (2732.9, 977.1), (2785.9, 957.9)]
if LineString(_BAY_LINE).intersects(bnd):
    areas.append({'t': 2, 'bay': 1, 'outer': _bay(_BAY_LINE, 20, 112, 2.2, 3.5)})
# Traffic signs and signals from Digiroad (tools/fin/signs.py); the game asks every city's map for these files
import signs as _signs
_DRD = os.environ.get('FIN_DR')
if _DRD:
    _signs.write(_DRD, OUT, lambda x, z: bnd.contains(Point(x, z)) and not keep_out.contains(Point(x, z)))
else:
    json.dump({'faces': _signs.FACES, 'stride': 5, 'sectors': {}}, open(f'{OUT}/props.json', 'w'))
json.dump({'stride': 9, 'credit': '', 'texts': [], 'sectors': {}}, open(f'{OUT}/signs.json', 'w'))
for f in ('fuel', 'stores'):
    json.dump({'brands': [], 'st': []}, open(f'{OUT}/{f}.json', 'w'))
# Zebra crossings and stop lines where Mapillary's street photos found them (tools/fin/mly-marks.py -> marks.json), laid
# across the street they stand on: a Finnish zebra is bars 0.5 m wide and 0.5 m apart along the road, 3 m long, across the
# whole carriageway; a stop line 0.5 m wide across the half of the road the point is on. Only on driving roads that are
# paved and on the ground, within 5 m of the carriageway's edge.
bars_ = []
_mk = f'{HERE}/marks.json'
if os.path.exists(_mk):
    from shapely import STRtree
    _dr_ = [(k, g) for k, g in roads if k in (12111, 12112, 12121, 12122, 12131, 12132, 12141) and not unpaved(k, g) and not stone(g)]
    _rt = STRtree([g for _, g in _dr_])
    nz_, ns_ = 0, 0
    _mks = json.load(open(_mk))
    if _DRD:      # Digiroad's crossings where the street photos found none within 8 m (a crossing they could not see)
        _zt = cKDTree([(m[0], m[1]) for m in _mks if m[2] == 'z'])
        _mks += [[x, z, 'z'] for x, z in _signs.crossings(_DRD) if not _zt.query_ball_point((x, z), 8.0)]
        _zt = None
    for x, z, kind in _mks:
        pt = Point(x, z)
        if not bnd.contains(pt) or keep_out.contains(pt):
            continue
        best = None
        for j in _rt.query(pt.buffer(12.0)):
            k, g = _dr_[j]; dd_ = g.distance(pt); hw = road_w(k, g) / 2
            if dd_ <= hw + 5.0 and (best is None or dd_ - hw < best[0]):
                best = (dd_ - hw, k, g, hw)
        if best is None:
            continue
        _, k, g, hw = best
        t0 = g.project(pt); c_ = g.interpolate(t0)
        a_, b_ = g.interpolate(max(0.0, t0 - 1.0)), g.interpolate(min(g.length, t0 + 1.0))
        ux, uz = b_.x - a_.x, b_.y - a_.y; ln = max(np.hypot(ux, uz), 1e-6); ux, uz = ux / ln, uz / ln
        nx_, nz_v = -uz, ux                                  # across the road
        if kind == 'z':
            n_ = max(2, int((2 * hw - 0.3) // 1.0))
            for i in range(n_):
                o = (i - (n_ - 1) / 2) * 1.0
                cx, cz = c_.x + nx_ * o, c_.y + nz_v * o
                bars_ += [round(cx - ux * 1.5, 2), round(cz - uz * 1.5, 2), round(cx + ux * 1.5, 2), round(cz + uz * 1.5, 2), 0.5, 0]
            nz_ += 1
        else:
            side = 1.0 if (pt.x - c_.x) * nx_ + (pt.y - c_.y) * nz_v >= 0 else -1.0
            bars_ += [round(c_.x + nx_ * side * 0.15, 2), round(c_.y + nz_v * side * 0.15, 2),
                      round(c_.x + nx_ * side * (hw - 0.3), 2), round(c_.y + nz_v * side * (hw - 0.3), 2), 0.5, 0]
            ns_ += 1
    print(' zebra crossings %d, stop lines %d (Mapillary)' % (nz_, ns_))
json.dump({'water': water, 'roads': road_lines, 'areas': areas, 'walls': [], 'decks': [deck, tdeck] + road_decks, 'extraBars': bars_}, open(f'{OUT}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('sector data %.2f MB' % (total / 1e6))
