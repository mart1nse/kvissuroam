"""The forest round the Biķernieki lap, tree by tree (tools/riga/bikernieki/README.md, step 3).

    python3 -I tools/riga/bikernieki/trees.py heights.npz cir.tif trees.npz

The laser flight of 2016 (laser.py's grids) has each crown's top; the infrared air photo of 2016-18 (LGIA, 0.25 m, sheet 4311-33_4) is dark over
needles and bright over leaves. Inside the track's outline (box.json) a tree stands where a crown has its top, as high as it was then and nine
summers more, as wide as its crown. Writes x, z, height, crown's width, kind (the game's kinds: 0 lime, 1 birch, 2 oak, 3 aspen, 4 spruce, 5 pine,
7 maple, 8 rowan and hazel, 9 alder and elm).
"""
import json
import os
import sys

import numpy as np
import rasterio
import shapely
from rasterio.windows import Window
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from scipy.spatial import cKDTree

OUTLINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'box.json')
g = np.load(sys.argv[1])
X0, Z0, ST = float(g['x0']), float(g['z0']), float(g['step'])
high = np.maximum(g['veg'] - g['h'], 0)
high[high > 45] = 0
top = maximum_filter(high, 3)                         # (4 to 6 points a square metre leave holes in a crown)
even = gaussian_filter(top, 1.1)
nz, nx = top.shape
P = []
for lo, hi, r in ((3, 7, 3), (7, 13, 4), (13, 19, 5), (19, 45, 6)):          # (the taller, the wider apart two tops of two trees are)
    peak = (even >= maximum_filter(even, 2 * r - 1) - 1e-6) & (even >= lo * 0.8) & (even < hi * 0.8 if hi < 45 else True)
    j, i = np.nonzero(peak)
    P.append(np.c_[i, j, top[j, i], np.full(len(i), r)])
P = np.concatenate(P)
P = P[np.argsort(-P[:, 2])]
keep = np.ones(len(P), bool)
for a, b in cKDTree(P[:, :2]).query_pairs(4.2, output_type='ndarray'):
    keep[max(a, b)] = False
P = P[keep]
x, z = X0 + P[:, 0] * ST, Z0 + P[:, 1] * ST
area = shapely.Polygon(json.load(open(OUTLINE))['poly'])
m = shapely.contains_xy(area, x, z)
P, x, z = P[m], x[m], z[m]
d = cKDTree(np.c_[x, z]).query(np.c_[x, z], 4)[0][:, 1:].mean(1)        # (a crown is about as wide as its neighbours let it be)
h = P[:, 2] * 1.0 + np.where(P[:, 2] < 14, 2.2, 1.2)
wide = np.clip(np.minimum(d * 1.05, 0.42 * h + 1.0), 1.8, 11)
# needles or leaves: the infrared band over the crown, evened over a metre, against its red one
with rasterio.open(sys.argv[2]) as f:
    c0, r0 = int((X0 - 6500) * 4), int((Z0 + 3000) * 4)
    a = f.read(window=Window(c0, r0, (nx - 1) * 2, (nz - 1) * 2)).astype('f4')
ir, red = (gaussian_filter(k, 3) for k in a[:2])
at = lambda k: map_coordinates(k, [(z - Z0) * 4 - 0.5, (x - X0) * 4 - 0.5], order=1, mode='nearest')
ir, red = at(ir), at(red)
green = ir / np.maximum(red, 25)                        # (leaves in June give back far more infrared light than needles)
dice = np.modf(np.abs(np.sin(x * 12.9898 + z * 78.233)) * 43758.5453)[0]
leafy = (ir > 142) & (green > 1.75)
kind = np.full(len(x), 5)                               # (a pine wood: Scots pine is what stands unless something says otherwise)
kind[~leafy & (h < 21) & (h > 5) & (dice < 0.34)] = 4   # (what is lower and dark under old pines there is mostly spruce)
low, mid, tall = leafy & (h < 9), leafy & (h >= 9) & (h < 18), leafy & (h >= 18)
kind[low] = np.array([8, 7, 8, 2, 1])[(dice[low] * 5).astype(int)]
kind[mid] = np.array([1, 7, 1, 2, 0, 8, 9])[(dice[mid] * 7).astype(int)]
kind[tall] = np.array([1, 2, 1, 7, 0, 3])[(dice[tall] * 6).astype(int)]
kind[(kind == 5) & (h < 5)] = 8
np.savez(sys.argv[3], x=x, z=z, h=h, wide=wide, kind=kind, ir=ir, red=red)
print(len(x), 'trees, heights', np.percentile(h, [5, 25, 50, 75, 95]).round(1), 'widths', np.percentile(wide, [5, 50, 95]).round(1))
print('kinds', dict(zip(*[k.tolist() for k in np.unique(kind, return_counts=True)])))
