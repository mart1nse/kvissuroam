"""Where Tallinn's two laps' racing lines are worn, the Pirita-Kose lap's and the velodrome's, as one picture the ground's
program reads (and the velodrome's own track, src/world/tln/velodroom.js), so the dry tarmac's gloss and its thin mirror can
be other on the line than off it: Tartu's toome-gloss.png for Tallinn (Martin 15 Dec 2026: "in the way we have added the new
look in tartu, add everything in the same way to tallinn too ... track specific stuff both for velodrome and pirita kose").

  python3 tools/race/pirita-gloss.py

Reads the worn lines' bakes (public/data/tln/pirita-line.json and velo-line.json, tools/race/lap-line-bake.py pirita and
velo) and their laps (src/race/pirita.json, src/race/velopath.json), and writes public/data/tln/pirita-gloss.png, 2048 by
1024 px over 2432 by 1216 m (X0, Z0 below; DAMP_PIC in src/main.js, whose `asp` is the height to the width): red 1 where
nothing is worn, down to 0 on a line's middle, as toome-gloss.png; green and blue 0, so the ground's program finds no
puddles and no damp gravel in it. Run it again after either line's bake.
"""
import base64, json, os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
X0, Z0, W, NX, NZ = -1125.0, -650.0, 2432.0, 2048, 1024
PX = NX / W
TURN_M = 8.0
wear = np.zeros((NZ, NX), np.float32)
for lap_f, line_f in (('src/race/pirita.json', 'public/data/tln/pirita-line.json'), ('src/race/velopath.json', 'public/data/tln/velo-line.json')):
    LAP = json.load(open(ROOT + lap_f))
    LINE = json.load(open(ROOT + line_f))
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
    # (each line at full on its own middle: the velodrome's few hundred drives against the lap's 727)
    band = np.clip(band / max(1e-6, np.percentile(band[band > 0.02], 95)), 0, 1)
    if 'velo' in line_f:
        # (the velodrome's bake wears the banked bends and hardly the straights, where nothing slides: Martin 16 Dec 2026,
        # "velodrome could use the ideal line less mirroring to work on the straights as well". So the line's middle,
        # where the drives' wear has it, evened along the oval and carried over the straights, is worn at full there too,
        # as wide as the bends' line is, and the bake's own wear stays where it is more)
        col = np.arange(cols, dtype=float)
        rowmax = band.max(1)
        mid = np.where(rowmax > 0.25, (band * col).sum(1) / np.maximum(band.sum(1), 1e-6), np.nan)
        ok = ~np.isnan(mid)
        ii = np.arange(rows)
        mid = np.interp(ii, ii[ok], mid[ok], period=rows)
        k = 15
        mid = np.convolve(np.concatenate([mid[-k:], mid, mid[:k]]), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
        sig = 1.6 / od                                   # cells: about the bends' worn width at half strength
        band = np.maximum(band, np.exp(-0.5 * ((col[None, :] - mid[:, None]) / sig) ** 2))
    # (rows every os_ metres; sampled twice as finely across and along, so a 1.19 m pixel misses no cell)
    s = np.arange(rows * 2) * os_ / 2
    c = centre(s)
    a, b = centre(s - TURN_M), centre(s + TURN_M)
    t = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-6)[:, None]
    d = -e + np.arange(cols * 2) * od / 2
    x = c[:, 0][:, None] - t[:, 1][:, None] * d[None, :]
    z = c[:, 1][:, None] + t[:, 0][:, None] * d[None, :]
    bb = np.repeat(np.repeat(band, 2, 0), 2, 1)
    ix = np.clip(((x - X0) * PX).astype(int), 0, NX - 1)
    iz = np.clip(((z - Z0) * PX).astype(int), 0, NZ - 1)
    np.maximum.at(wear, (iz.ravel(), ix.ravel()), bb.ravel())
im = Image.fromarray(np.uint8(np.clip(wear, 0, 1) * 255)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
w = np.asarray(im, np.float32) / 255
w = np.clip(w / max(1e-6, np.percentile(w[w > 0.02], 95)), 0, 1)     # the line's middle at full
red = np.uint8(np.round((1 - w) * 255))
rgb = np.zeros((NZ, NX, 3), np.uint8)
rgb[..., 0] = red
Image.fromarray(rgb, 'RGB').save(ROOT + 'public/data/tln/pirita-gloss.png', optimize=True)
print(f'worn pixels {int((w > 0.1).sum())}, bytes {os.path.getsize(ROOT + "public/data/tln/pirita-gloss.png")}')
