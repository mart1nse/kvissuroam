"""Everything the Vantaa kart track's tools read, into VK (a scratch folder, common.py), some 60 MB:

 k26hd.jpg   the City of Vantaa's air photo of spring 2026, 5 cm a pixel, round the track          (gis.vantaa.fi, CC BY 4.0)
 k23hd.jpg   the Helsinki region's of June 2023 (HSY), the same box                                (kartta.hsy.fi, CC BY 4.0)
 w23hd.jpg   the same flight over the whole box, 20 cm a pixel (paint.py)
 w2020.png   the National Land Survey's air photo of 2020, 0.5 m                                   (CC BY 4.0; by hand, see below)
 dem.npy     its height model, 2 m, cut from its sheets L4143A and L4143C                          (CC BY 4.0; by hand, see below)

  python3 tools/hel/vantaa/fetch.py

The Land Survey's sheets are big, so they are fetched by hand into VK first, from the mirror of the Finnish universities,
mirrors.nic.funet.fi/index/geodata/mml/: dem2m/2008_latest/L4/L41/L4143A.tif and L4143C.tif, and the photo sheet of
orto/normal_color_3067/ (flight smk_v_15000_50, 2020), saved as o2020.jp2. What is not there is left out with a word.
"""
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

from common import E0, E1, N0, N1, NEAR, VK

E, N, TILE = 386000, 6690000, 2048
HSY = ('https://kartta.hsy.fi/geoserver/wms', 'taustakartat_ja_aluejaot:Ortoilmakuva_2023')
VANTAA = ('https://gis.vantaa.fi/geoserver/wms', 'taustakartta:orto_2026')


def picture(name, source, box, px):
    """a map server's picture of the box, asked for in tiles"""
    (url, layer), (e0, e1, n0, n1) = source, box
    w, h = round((e1 - e0) / px), round((n1 - n0) / px)
    big = np.zeros((h, w, 3), np.uint8)

    def tile(at):
        x, y = at
        tw, th = min(TILE, w - x), min(TILE, h - y)
        b = (E + e0 + x * px, N + n1 - (y + th) * px, E + e0 + (x + tw) * px, N + n1 - y * px)
        ask = f'{url}?service=WMS&version=1.1.1&request=GetMap&layers={layer}&styles=&srs=EPSG:3067&bbox={",".join(map(str, b))}&width={tw}&height={th}&format=image/jpeg'
        for _ in range(4):
            with tempfile.NamedTemporaryFile(suffix='.jpg') as f:
                subprocess.run(['curl', '-sS', '-m', '90', '-o', f.name, ask], check=False)
                im = cv2.imread(f.name)
            if im is not None:
                big[y:y + th, x:x + tw] = im
                return
        raise SystemExit(f'{name}: no answer for the tile at {x}, {y}')

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(tile, [(x, y) for y in range(0, h, TILE) for x in range(0, w, TILE)]))
    cv2.imwrite(f'{VK}/{name}', big, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(name, w, 'x', h)


def sheets():
    """the Land Survey's sheets cut to the box"""
    import rasterio
    from rasterio.windows import from_bounds
    need = [f'{VK}/{f}' for f in ('L4143A.tif', 'L4143C.tif')]
    if all(map(os.path.exists, need)):
        out = np.zeros((round((N1 - N0) / 2), round((E1 - E0) / 2)))
        for f, a, b in ((need[0], E0, 0), (need[1], 0, E1)):
            with rasterio.open(f) as d:
                r = d.read(1, window=from_bounds(E + a, N + N0, E + b, N + N1, d.transform))
            k = round((a - E0) / 2)
            out[:, k:k + r.shape[1]] = r
        np.save(f'{VK}/dem.npy', out)
        print('dem.npy', out.shape, f'{out.min():.1f} to {out.max():.1f} m')
    else:
        print('no height model: fetch', *need)
    if os.path.exists(f'{VK}/o2020.jp2'):
        with rasterio.open(f'{VK}/o2020.jp2') as d:
            r = d.read([3, 2, 1], window=from_bounds(E + E0, N + N0, E + E1, N + N1, d.transform), boundless=True, fill_value=0)
        cv2.imwrite(f'{VK}/w2020.png', np.moveaxis(r, 0, 2))
        print('w2020.png', r.shape[2], 'x', r.shape[1])
    else:
        print('no photo of 2020: fetch it as', f'{VK}/o2020.jp2')


if __name__ == '__main__':
    os.makedirs(VK, exist_ok=True)
    sheets()
    picture('k26hd.jpg', VANTAA, NEAR, 0.05)
    picture('k23hd.jpg', HSY, NEAR, 0.05)
    picture('w23hd.jpg', HSY, (E0, E1, N0, N1), 0.2)
