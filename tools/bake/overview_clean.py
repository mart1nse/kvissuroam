#!/usr/bin/env python3
"""The far picture (ortho/overview.jpg) without the Land Board's stamped name (Pärnu, 5 Dec 2026): asked of the WMS in
pieces of 400 x 300 pixels, of which only the part right of the stamp (x from 170) is kept.

  CITY=parnu python3 tools/bake/overview_clean.py public/data/prn/ortho
"""
import io, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CX0, CX1, CZ0, CZ1, E0, N0, OVERVIEW_PX  # noqa

WMS = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap'
       '&layers=EESTIFOTO&styles=&srs=EPSG:3301&format=image/png')
W, H = OVERVIEW_PX
mx, mz = (CX1 - CX0) / W, (CZ1 - CZ0) / H
RW, RH, SKIP = 400, 300, 170
KW = RW - SKIP


def piece(job):
    c, r = job                       # the kept part's top left pixel in the overview
    x0, z0 = CX0 + (c - SKIP) * mx, CZ0 + r * mz
    url = f'{WMS}&bbox={E0 + x0},{N0 - (z0 + RH * mz)},{E0 + x0 + RW * mx},{N0 - z0}&width={RW}&height={RH}'
    for k in range(6):
        try:
            return c, r, Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=120).read())).convert('RGB').crop((SKIP, 0, RW, RH))
        except Exception as ex:  # noqa
            time.sleep(2 + 3 * k)
    raise SystemExit('failed ' + url)


ov = Image.new('RGB', (W, H))
jobs = [(c, r) for r in range(0, H, RH) for c in range(0, W, KW)]
with ThreadPoolExecutor(6) as ex:
    for c, r, im in ex.map(piece, jobs):
        ov.paste(im, (c, r))
ov.save(os.path.join(sys.argv[1], 'overview.jpg'), quality=84)
print('overview', W, H, len(jobs), 'pieces')
