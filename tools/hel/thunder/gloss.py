"""Where the Helsinki Thunder circuit's racing line is worn, as one picture the ground's program reads, so the tarmac mirrors a little less there (Martin, 30 Dec 2026:
"perhaps a bit less of mirroring on the ideal line with a smooth transition"): Tallinn's pirita-gloss.png for this lap.

  python3 tools/hel/thunder/gloss.py            (numpy and Pillow; run it again after line.py)

Reads public/data/hel/thunder-line.json and src/race/thunder.json, writes public/data/hel/thunder-gloss.png, 1024 px square over 1080 m (DAMP_PIC in src/main.js): the red goes
from 0.02 on the line's middle to 0.3 where nothing is worn, the two ends between which the program eases (`smoothstep(0.02, 0.3, dm.r)` in src/world/terrain.js), so the
whole way out is the soft edge, some 3 m of it; the other cities' pictures go to 1 and have that edge in their last half metre. Green and blue 0: no puddles, no damp.
"""
import base64, json, os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../')
X0, Z0, W, NX = 786.0, 7724.0, 1080.0, 1024
PX, TURN_M, FINE = NX / W, 8.0, 3
P = np.array(json.load(open(ROOT + 'src/race/thunder.json'))['pts'], float)[:, :2]
L = json.load(open(ROOT + 'public/data/hel/thunder-line.json'))
seg = np.hypot(*(np.roll(P, -1, 0) - P).T); SS = np.concatenate([[0], np.cumsum(seg)]); LEN = SS[-1]

def centre(s):
    s = np.mod(s, LEN); i = np.clip(np.searchsorted(SS, s, 'right') - 1, 0, len(P) - 1)
    return P[i] + (P[(i + 1) % len(P)] - P[i]) * ((s - SS[i]) / np.where(seg[i] > 0, seg[i], 1))[:, None]

band = np.frombuffer(base64.b64decode(L['band']), np.uint8).reshape(L['rows'], L['cols']).astype(np.float32) / 255
# (each stretch by its own wear, evened over 60 m, so the line is there on a straight too, a little weaker)
k = 30; top = band.max(1); top = np.convolve(np.concatenate([top[-k:], top, top[:k]]), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
band = np.clip(band / np.maximum(0.25, 0.5 * top + 0.5 * np.percentile(top, 90))[:, None], 0, 1)
s = np.arange(L['rows'] * FINE) * L['os'] / FINE; d = -L['e'] + np.arange((L['cols'] - 1) * FINE + 1) * L['od'] / FINE
c, t = centre(s), centre(s + TURN_M) - centre(s - TURN_M); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
rows = np.repeat(band, FINE, 0); u = np.arange(len(d)) / FINE; j = np.minimum(u.astype(int), L['cols'] - 2); f = u - j
bb = rows[:, j] * (1 - f) + rows[:, j + 1] * f
ix = ((c[:, :1] - t[:, 1:] * d[None, :] - X0) * PX).astype(int); iz = ((c[:, 1:] + t[:, :1] * d[None, :] - Z0) * PX).astype(int)
assert ix.min() > 4 and iz.min() > 4 and ix.max() < NX - 4 and iz.max() < NX - 4, 'the lap runs out of the picture'
wear = np.zeros((NX, NX), np.float32); np.maximum.at(wear, (iz.ravel(), ix.ravel()), bb.ravel())
im = Image.fromarray(np.uint8(wear * 255)).filter(ImageFilter.GaussianBlur(1.6))
w = np.asarray(im, np.float32) / 255; w = np.clip(w / np.percentile(w[w > 0.3], 80), 0, 1)
rgb = np.zeros((NX, NX, 3), np.uint8); rgb[..., 0] = np.uint8(np.round((0.02 + 0.285 * (1 - w)) * 255))
out = ROOT + 'public/data/hel/thunder-gloss.png'; Image.fromarray(rgb).save(out, optimize=True)
print(f'{os.path.getsize(out) // 1024} KB; {int((w > 0.5).sum() / PX ** 2)} m2 of line, {int((w > 0.05).sum() / PX ** 2)} with its edges, over {LEN:.0f} m')
if os.environ.get('LOOK'): Image.fromarray(np.uint8(w * 255)).save(os.environ['LOOK'])
