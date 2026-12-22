"""What handground.mjs wrote down of the hand-made places' own ground, as polygons for pave.py: tools/tln/handground.json.

    python3 tools/tln/handground.py <cells.json> [<cells.json> ...]

Gaps of up to 12 m closed (a walk between two painted lawns is the place's too), what is narrower than 3 m or smaller than 80 m2 left
out, the outline a metre wider and within half a metre of the cells.
"""
import json
import os
import sys

import numpy as np
import shapely
from scipy import ndimage

cells = set()
for f in sys.argv[1:]:
    for got in json.load(open(f)).values(): cells |= {tuple(int(v) for v in c.split(',')) for c in got}
C = np.array(sorted(cells)); lo = C.min(0) - 20; size = C.max(0) - lo + 21
M = np.zeros(size[::-1], bool); M[C[:, 1] - lo[1], C[:, 0] - lo[0]] = True
disc = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + 0.3
lab, n = ndimage.label(ndimage.binary_dilation(M, disc(6)))                 # (one place at a time: the whole city is a large picture)
out = []
for i, at in enumerate(ndimage.find_objects(lab), 1):
    z, x = (max(0, s.start - 4) for s in at)
    w = (slice(z, at[0].stop + 4), slice(x, at[1].stop + 4))
    m = ndimage.binary_erosion(lab[w] == i, disc(6)) | (M[w] & (lab[w] == i))
    m = ndimage.binary_opening(ndimage.binary_fill_holes(m), disc(1))
    if m.sum() < 80: continue
    rows = []
    for j in range(m.shape[0]):
        d = np.diff(np.r_[0, m[j].astype(int), 0])
        rows += [shapely.box(lo[0] + x + a, lo[1] + z + j, lo[0] + x + b, lo[1] + z + j + 1) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))]
    g = shapely.union_all(rows).buffer(1, join_style='mitre').simplify(0.6)
    for p in getattr(g, 'geoms', [g]):
        if p.area >= 80: out.append([[round(a, 1), round(b, 1)] for a, b in p.exterior.coords[:-1]])
here = os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(here, 'handground.json'), 'w'), separators=(',', ':'))
print(len(cells), 'm2 laid by hand;', len(out), 'polygons,', round(sum(shapely.Polygon(p).area for p in out)), 'm2')
