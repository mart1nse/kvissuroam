#!/usr/bin/env python3
"""A piece of the Land Board's air photo (Maa- ja Ruumiamet) with the game's own grid over it, to read places off:
     python3 tools/prn/airview.py X0 Z0 X1 Z1 OUT.jpg [step=10] [ppm=20] [layer=EESTIFOTO]
   x = E - 526300, z = 6473800 - N, as everywhere in Pärnu."""
import io, ssl, sys, urllib.request
from PIL import Image, ImageDraw

arg = {k: v for k, v in (a.split('=') for a in sys.argv[6:])}
x0, z0, x1, z1 = map(float, sys.argv[1:5])
step, ppm = float(arg.get('step', 10)), float(arg.get('ppm', 20))
W, H = round((x1 - x0) * ppm), round((z1 - z0) * ppm)
url = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap&styles=&srs=EPSG:3301&format=image/jpeg'
       f"&layers={arg.get('layer', 'EESTIFOTO')}&bbox={526300 + x0},{6473800 - z1},{526300 + x1},{6473800 - z0}&width={W}&height={H}")
im = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=60).read())).convert('RGB')
d = ImageDraw.Draw(im, 'RGBA')
k = -(-x0 // step) * step
while k <= x1:
    d.line([((k - x0) * ppm, 0), ((k - x0) * ppm, H)], fill=(255, 255, 0, 110)); d.text(((k - x0) * ppm + 2, 2), f'{k:g}', fill=(255, 255, 0)); k += step
k = -(-z0 // step) * step
while k <= z1:
    d.line([(0, (k - z0) * ppm), (W, (k - z0) * ppm)], fill=(0, 255, 255, 110)); d.text((2, (k - z0) * ppm + 2), f'{k:g}', fill=(0, 255, 255)); k += step
im.save(sys.argv[5], quality=90)
