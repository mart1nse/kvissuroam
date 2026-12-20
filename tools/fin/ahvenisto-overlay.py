"""The game's track edges over the air photo, to judge them by eye.

  FIN_SRC=<unzipped pack> python3 tools/fin/ahvenisto-overlay.py /path/track.json <out dir>

Writes whole.jpg (the lap, 2 px a metre) and zoom-<station>.jpg (120 by 80 m at 10 px a metre, every 120 m of the lap
and at the stations where the edges as read differ most from the evened ones): the edges as each station read them in
red, the evened edges the game uses in cyan. Evidence only, nothing of it ships.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import raster, crossing_widths
import json

tr = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
rgb, b, res = raster('rgb26'); rgb = np.moveaxis(rgb[:3], 0, 2)
p = np.array(tr['p']); n = len(p)
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
rt = np.c_[t[:, 1], -t[:, 0]]                       # the driver's right, in E, N
def edges(even):
    # after ahvenisto-refit.py: red is the first reading, evened (what the game had before it), cyan the refit
    L, R = crossing_widths(tr, even=even) if even or 'L0' not in tr else crossing_widths({**tr, 'L': tr['L0'], 'R': tr['R0'], 'refit': None})
    return p - rt * L[:, None], p + rt * R[:, None], L, R
rawL, rawR, rl, rr = edges(False); evL, evR, el, er = edges(True)
def draw(name, e0, n0, w, h, ppm, marks=True):
    x0 = int((e0 - b.left) / res); y0 = int((b.top - (n0 + h)) / res)
    im = Image.fromarray(rgb[max(0, y0):y0 + int(h / res), max(0, x0):x0 + int(w / res)]).resize((int(w * ppm), int(h * ppm)), Image.BICUBIC)
    d = ImageDraw.Draw(im)
    px = lambda q: [((x - e0) * ppm, (n0 + h - y) * ppm) for x, y in q]
    for E, col, wd in ((rawL, (255, 60, 60), 1), (rawR, (255, 60, 60), 1), (evL, (0, 255, 255), 2), (evR, (0, 255, 255), 2)):
        q = px(np.r_[E, E[:1]])
        for a, c in zip(q[:-1], q[1:]):
            if max(abs(a[0] - c[0]), abs(a[1] - c[1])) < 60 * ppm: d.line([a, c], fill=col, width=wd)
    if marks:
        for i in range(0, n, 10 if ppm > 4 else 50):
            x, y = px([p[i]])[0]
            if 0 <= x < im.width and 0 <= y < im.height: d.text((x + 3, y - 5), str(i * 2), fill=(255, 255, 0))
    im.save(f'{out}/{name}.jpg', quality=88)
draw('whole', b.left, b.bottom, b.right - b.left, b.top - b.bottom, 2)
dif = np.maximum(np.abs(rl - el), np.abs(rr - er))
worst = []
for i in np.argsort(-dif):
    if all(abs(((i - j + n // 2) % n) - n // 2) > 40 for j in worst): worst.append(int(i))
    if len(worst) == 6: break
for i in sorted(set(list(range(0, n, 60)) + worst)):
    draw('zoom-%04d' % (i * 2), p[i][0] - 60, p[i][1] - 40, 120, 80, 10)
print('worst stations (m): %s; edge moved by evening: mean %.2f m, p95 %.2f, max %.2f' % ([w * 2 for w in worst], dif.mean(), np.percentile(dif, 95), dif.max()))
