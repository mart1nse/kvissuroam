"""The air photo (LGIA, sixth cycle, 2016 to 2018, 0.25 m) cut to any box of the map: crop('rgb' or 'cir', x0, z0, x1, z1, pixels)."""
import os
import sys

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import from_bounds

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OPEN = {}


def sheet(kind, qe, qn):
    k = kind, qe, qn, os.getpid()
    if k not in OPEN:
        f = os.path.join(C.SRC, 'orto', f'{kind}_{qe}_{qn}.tif')
        OPEN[k] = rasterio.open(f) if os.path.exists(f) else None
    return OPEN[k]


def crop(kind, x0, z0, x1, z1, px):
    """The photo over a box of game metres, px rows and columns of (r, g, b); black where there is no sheet."""
    out = np.zeros((px, px, 3), 'uint8')
    e0, e1, n0, n1 = C.E0 + x0, C.E0 + x1, C.N0 - z1, C.N0 - z0
    k = px / (e1 - e0)
    for qe in range(int(e0 // 2500), int((e1 - 1e-6) // 2500) + 1):
        for qn in range(int(n0 // 2500), int((n1 - 1e-6) // 2500) + 1):
            q = sheet(kind, qe, qn)
            if q is None:
                continue
            a, b = max(e0, qe * 2500), min(e1, qe * 2500 + 2500)
            c, d = max(n0, qn * 2500), min(n1, qn * 2500 + 2500)
            i0, i1, j0, j1 = round((a - e0) * k), round((b - e0) * k), round((n1 - d) * k), round((n1 - c) * k)
            if i1 <= i0 or j1 <= j0:
                continue
            t = q.read((1, 2, 3), window=from_bounds(a, c, b, d, q.transform), out_shape=(3, j1 - j0, i1 - i0), resampling=Resampling.average if k < 1 / q.res[0] else Resampling.bilinear)
            out[j0:j1, i0:i1] = np.moveaxis(t, 0, 2)
    return out
