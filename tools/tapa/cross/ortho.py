"""The Land Board's straight-down air photos of the track, for paint.py: the summer flight the town's map is made of (2025)
and the one of spring 2022, bare earth after the track was dug. Each is asked for three times, a little shifted, and the
middle value of the three kept: the service writes its own name across every picture it gives out.
"""
import os
import urllib.request

import numpy as np
from PIL import Image

E0, N0 = 596193, 6573785
CACHE = os.environ.get('TAPA_LAZ', '/tmp/laz')
WMS = 'https://kaart.maaamet.ee/wms/ajalooline?service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301&format=image/png'


def one(layer, x0, z0, w, h, px):
    f = f'{CACHE}/{layer}_{x0:.4f}_{z0:.4f}_{w}_{px}.png'
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True)
        urllib.request.urlretrieve(f'{WMS}&layers={layer}&bbox={E0 + x0},{N0 - z0 - h},{E0 + x0 + w},{N0 - z0}&width={px}&height={px * h // w}', f)
    return np.asarray(Image.open(f).convert('RGB'))


def photo(layer, x0, z0, w, h, px):
    """w x h metres from (x0, z0), px wide"""
    r, out = w / px, []
    for a, b in ((0, 0), (160, 96), (-128, -176)):              # (pixels)
        p = one(layer, x0 - 200 * r + a * r, z0 - 200 * r + b * r, w + round(400 * r), h + round(400 * r), px + 400)
        out.append(p[200 - b:200 - b + px * h // w, 200 - a:200 - a + px])
    return np.median(np.stack(out), 0).astype('uint8')
