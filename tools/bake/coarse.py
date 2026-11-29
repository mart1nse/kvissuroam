#!/usr/bin/env python3
"""The far scenery of a big map: coarse.bin (heights on the coarse grid) and ortho/overview.jpg (the picture over it)
for the whole of config.py's coarse rectangle, without a 1 m grid over all of it (the Tallinn suburbs ring, 28 Nov
2026: 63 x 44 km). Reads the terrain model sheets at 8 m, averages a 24 m box at each node.

  CITY=tallinn python3 tools/bake/coarse.py SRC_DIR public/data/tln [--no-picture]
"""
import glob
import io
import json
import os
import sys
import time
import urllib.request

import numpy as np
import rasterio
from rasterio.enums import Resampling
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CX0, CX1, CZ0, CZ1, COARSE_RES, E0, N0, H0, OVERVIEW_PX  # noqa

SRC, OUT = sys.argv[1], sys.argv[2]
R = 8.0
cw, ch = int((CX1 - CX0) / R), int((CZ1 - CZ0) / R)
D = np.full((ch, cw), np.nan, 'float32')
for path in sorted(glob.glob(f'{SRC}/dtm_*.tif')):
    with rasterio.open(path) as ds:
        b = ds.bounds
        xa, xb = max(E0 + CX0, b.left), min(E0 + CX1, b.right)
        ya, yb = max(N0 - CZ1, b.bottom), min(N0 - CZ0, b.top)
        if xa >= xb or ya >= yb:
            continue
        c0, r0 = int(round((xa - (E0 + CX0)) / R)), int(round(((N0 - CZ0) - yb) / R))
        w, h = int(round((xb - xa) / R)), int(round((yb - ya) / R))
        win = rasterio.windows.from_bounds(xa, ya, xb, yb, ds.transform)
        a = ds.read(1, window=win, out_shape=(h, w), resampling=Resampling.average, masked=True).astype('float32').filled(np.nan)
        a[a < -100] = np.nan
        cur = D[r0:r0 + h, c0:c0 + w]
        D[r0:r0 + h, c0:c0 + w] = np.where(np.isnan(a), cur, a)
print('sheets read, missing (sea)', round(float(np.isnan(D).mean()) * 100, 1), '%')
# where no sheet was read (open sea, and land past the ring): the nearest height read, so the sea lies at its
# shore's height (about 0) and the land past the last sheets carries on level instead of dropping to 0
miss = np.isnan(D)
if miss.any():
    idx = ndimage.distance_transform_edt(miss, return_distances=False, return_indices=True)
    D = D[idx[0], idx[1]]
    del idx
D = ndimage.uniform_filter(D, 3, mode='nearest')
step = int(COARSE_RES / R)
nx, nz = int((CX1 - CX0) / COARSE_RES) + 1, int((CZ1 - CZ0) / COARSE_RES) + 1
ri = np.minimum(np.arange(nz) * step, ch - 1)
ci = np.minimum(np.arange(nx) * step, cw - 1)
Ds = D[np.ix_(ri, ci)]
Q = 0.01
np.clip(np.round((Ds - H0 + 100.0) / Q), 0, 65535).astype('<u2').tofile(f'{OUT}/coarse.bin')
meta = json.load(open(f'{OUT}/meta.json'))
meta['coarse'] = {'x0': CX0, 'z0': CZ0, 'x1': CX1, 'z1': CZ1, 'res': COARSE_RES, 'nx': nx, 'nz': nz}
json.dump(meta, open(f'{OUT}/meta.json', 'w'), ensure_ascii=False)
print('coarse', nx, 'x', nz, os.path.getsize(f'{OUT}/coarse.bin') / 1e6, 'MB')

if '--no-picture' not in sys.argv:
    WMS = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap'
           '&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/jpeg')

    def fetch(x0, z0, x1, z1, w, h):
        url = f'{WMS}&bbox={E0 + x0},{N0 - z1},{E0 + x1},{N0 - z0}&width={w}&height={h}'
        for attempt in range(6):
            try:
                return Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=180).read())).convert('RGB')
            except Exception as e:  # noqa
                print('retry', e, flush=True)
                time.sleep(3 + attempt * 5)
        raise SystemExit('failed ' + url)

    W, H = OVERVIEW_PX
    ov = Image.new('RGB', (W, H))
    n = 4                                              # 4 x 4 pieces
    for j in range(n):
        for i in range(n):
            xa, xb = CX0 + (CX1 - CX0) * i / n, CX0 + (CX1 - CX0) * (i + 1) / n
            za, zb = CZ0 + (CZ1 - CZ0) * j / n, CZ0 + (CZ1 - CZ0) * (j + 1) / n
            ov.paste(fetch(xa, za, xb, zb, W // n, H // n), (i * W // n, j * H // n))
    ov.save(f'{OUT}/ortho/overview.jpg', quality=84)
    print('overview', W, 'x', H, os.path.getsize(f'{OUT}/ortho/overview.jpg') / 1e6, 'MB')
