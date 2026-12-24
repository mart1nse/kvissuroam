"""The tiling picture of blasted granite (public/data/tiles/granite.jpg, 512 px over 4.4 m; src/world/tiles.js), for the rock face behind
Vantaa's kart track: ambientCG's Rock030 (CC0, https://ambientcg.com/a/Rock030, its 1K-JPG files unzipped into a folder of their own), its light and
dark, its cracks' shade and a little light from above laid together and drawn near grey, so the model's own corner colours give it its pink and grey.

    python3 tools/hel/vantaa/granite.py <folder of Rock030_1K-JPG>
"""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'public', 'data', 'tiles', 'granite.jpg'))
PX, MEAN = 512, 0.52                                               # (src/world/tiles.js: the mean of every such picture, in linear light)
D = sys.argv[1]; read = lambda n, how=cv2.IMREAD_COLOR: cv2.resize(cv2.imread(os.path.join(D, f'Rock030_1K-JPG_{n}.jpg'), how), (PX, PX), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
col, ao, nor = read('Color') ** 2.2, read('AmbientOcclusion', cv2.IMREAD_GRAYSCALE), read('NormalGL') * 2 - 1       # (cv2: blue, green, red)
soft = lambda a, r: cv2.blur(cv2.blur(np.tile(a, (3, 3) + (1,) * (a.ndim - 2)), (r, r)), (r, r))[PX:2 * PX, PX:2 * PX]
lum = col @ np.array([0.07, 0.72, 0.21], np.float32); lum = lum / soft(lum, 181)                                       # (its broad patches evened, or the wall repeats itself)
hue = col / (col.mean(2, keepdims=True) + 1e-4); hue = 1 + (hue / soft(hue, 181) - 1) * 0.5
light = 0.35 + 0.65 * np.clip(nor[..., 0] * 0.78 + nor[..., 1] * 0.45 + nor[..., 2] * -0.3, 0, 1) / 0.78
g = (lum ** 0.55)[..., None] * hue * (light * (0.25 + 0.75 * ao ** 1.3))[..., None]
for _ in range(6): g = np.clip(g * MEAN / g.mean(), 0.03, 0.97)
cv2.imwrite(OUT, (g ** (1 / 2.2) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82]); print(os.path.getsize(OUT) // 1024, 'KB, mean', round(float(g.mean()), 3))
