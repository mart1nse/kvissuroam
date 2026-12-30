"""Where the Toomemägi lap's racing line is worn, as a picture the ground's program reads, so the dry tarmac's gloss can
be less on the line than off it (Martin 15 Dec 2026, of Tartu's trial of the richer look: "on the track the ideal line
less glossyness slider would also be perfect").

  python3 tools/race/toome-gloss.py

Reads the worn line's bake (public/data/toome-line.json, tools/race/lap-line-bake.py toome) and the lap
(src/race/track.json), and writes public/data/toome-gloss.png, 1024 px over 1300 m (X0, Z0 below; DAMP_PIC in
src/main.js): red 0.305 where nothing is worn, down to 0.02 on the line's middle (the damp picture's red at Rapla says the
same, "where the drives do not go", from 1 to 0); green and blue 0, so the ground's program finds no puddles and no damp gravel in it.
Run it again after the line's bake.
"""
import base64, json, os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
X0, Z0, SIZE, N = 500.0, 2170.0, 1300.0, 1024
PX = N / SIZE
TURN_M = 8.0
LAP = json.load(open(ROOT + 'src/race/track.json'))
LINE = json.load(open(ROOT + 'public/data/toome-line.json'))
P = np.array(LAP['pts'], float)
seg = np.hypot(*(np.roll(P, -1, 0) - P).T)
SS = np.concatenate([[0], np.cumsum(seg)])
LEN = SS[-1]


def centre(s):
    s = np.mod(s, LEN)
    i = np.clip(np.searchsorted(SS, s, 'right') - 1, 0, len(P) - 1)
    a, b = P[i], P[(i + 1) % len(P)]
    t = ((s - SS[i]) / np.where(seg[i] > 0, seg[i], 1))[:, None]
    return a + (b - a) * t


band = np.frombuffer(base64.b64decode(LINE['band']), np.uint8).reshape(LINE['rows'], LINE['cols']).astype(np.float32) / 255
rows, cols, os_, od, e = LINE['rows'], LINE['cols'], LINE['os'], LINE['od'], LINE['e']
s = np.arange(rows) * os_
c = centre(s)
a, b = centre(s - TURN_M), centre(s + TURN_M)
t = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
d = -e + np.arange(cols) * od
x = c[:, 0][:, None] - t[:, 1][:, None] * d[None, :]
z = c[:, 1][:, None] + t[:, 0][:, None] * d[None, :]
# splat the wear into the picture's pixels, the most worn wins
wear = np.zeros((N, N), np.float32)
ix = np.clip(((x - X0) * PX).astype(int), 0, N - 1)
iz = np.clip(((z - Z0) * PX).astype(int), 0, N - 1)
np.maximum.at(wear, (iz.ravel(), ix.ravel()), band.ravel())
im = Image.fromarray(np.uint8(np.clip(wear, 0, 1) * 255)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.6))
w = np.asarray(im, np.float32) / 255
w = np.clip(w / max(1e-6, np.percentile(w[w > 0.02], 95)), 0, 1)     # the line's middle at full
# (the ground's program goes from the line's shine to the road's between 0.02 and 0.3: the whole slope of the wear is laid between those two, so the shine goes over
# along with the wear and has no edge of its own; before, only the last third of it did. Martin, 30 Dec 2026: "less shiny, by 50% with smooth transition")
red = np.uint8(np.round((0.02 + 0.285 * (1 - w)) * 255))
rgb = np.zeros((N, N, 3), np.uint8)
rgb[..., 0] = red
Image.fromarray(rgb, 'RGB').save(ROOT + 'public/data/toome-gloss.png', optimize=True)
print(f'worn pixels {int((w > 0.1).sum())}, bytes {os.path.getsize(ROOT + "public/data/toome-gloss.png")}')
