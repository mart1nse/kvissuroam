"""Where the air photo round the Toomemägi lap shows trees instead of the ground (the lap's remaster, TOOME_PREVIEW in
src/city.js; Martin, 22 Dec 2026, of the banks by Vallikraavi and Baeri).

The photo was taken in summer from over the trees, so under them the game's ground wore the picture of the crowns from
above: pale tops, and between them gaps and shade that are near black, drawn out into dark smears on every bank. What the
ground is there the photo cannot say. This writes where that is, for the ground's program to lay a park's floor instead
(TOOME_FLOOR in src/world/terrain.js):

  python3 tools/race/toome-cover.py [preview.jpg]      -> public/data/toome-cover.png

in the frame of toome-woods.png (4 m a pixel; run it after tools/race/track-woods.py toome or a new bake of the squares or
the photo): one grey channel, 255 where the photo is a crown or its shade. A cell counts by the map's own crowns over it
(the squares' trees, at the width they were measured) and by how much of the photo in it is as dark as only a crown's
shade is; a crown the map has no tree for counts by its rough green. Read off files the game has; nothing is asked of the network.
"""
import gzip, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
W = json.load(open(ROOT + 'public/data/toome-woods.json'))
X0, Z0, C, NC = W['x0'], W['z0'], W['cell'], W['n']
SIZE = NC * C
meta = json.load(open(ROOT + 'public/data/meta.json'))
S, G0 = meta['sector']['size'], meta['sector']['grid0']
hn, sn, dn = meta['height']['n'], meta['surface']['n'], meta['sdf']['n']
XT = set(meta['ortho'].get('x') or [])
PX = 1664                                      # the photo at 1 m a pixel
photo = Image.new('RGB', (PX, PX))
k = PX / SIZE
trees = []
for sx in range(int((X0 - G0) // S), int((X0 + SIZE - G0) // S) + 1):
    for sz in range(int((Z0 - G0) // S), int((Z0 + SIZE - G0) // S) + 1):
        ox, oz = G0 + sx * S, G0 + sz * S
        for n in (2, 4):
            t = S / n
            for a in range(n):
                for b in range(n):
                    id_ = f'{sx}_{sz}_{a}_{b}'
                    f = ROOT + f'public/data/ortho/{id_}.jpg'
                    if n == 2 and os.path.exists(f):
                        photo.paste(Image.open(f).convert('RGB').resize((int(t * k) + 1,) * 2, Image.BOX), (int((ox + a * t - X0) * k), int((oz + b * t - Z0) * k)))
        f = ROOT + f'public/data/sec/{sx}_{sz}.kvs'
        if not os.path.exists(f):
            continue
        d = open(f, 'rb').read()
        if d[:2] == b'\x1f\x8b':
            d = gzip.decompress(d)
        h = struct.unpack('8I', d[:32]); nv, nt = h[4], h[5]
        o = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15
        trees.append(np.frombuffer(d[o:o + nt * 24], np.float32).reshape(-1, 6))
T = np.concatenate(trees)
T = T[(T[:, 0] > X0 - 15) & (T[:, 0] < X0 + SIZE + 15) & (T[:, 2] > Z0 - 15) & (T[:, 2] < Z0 + SIZE + 15)]
print(len(T), 'trees')


def blur(a, r):
    """the mean over 2 r + 1 pixels each way"""
    n = 2 * r + 1
    p = np.pad(a.astype(np.float64), ((r + 1, r), (r + 1, r)), mode='edge').cumsum(0).cumsum(1)
    return ((p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]) / (n * n)).astype(np.float32)


# the crowns as the map has them, half a metre more
crowns = Image.new('L', (PX, PX))
g = ImageDraw.Draw(crowns)
for x, _, z, _, w, _ in T:
    r = (w / 2 + 0.5) * k
    g.ellipse(((x - X0) * k - r, (z - Z0) * k - r, (x - X0) * k + r, (z - Z0) * k + r), fill=255)
P = np.asarray(photo, np.float32) / 255
lin = np.where(P <= 0.04045, P / 12.92, ((P + 0.055) / 1.055) ** 2.4)
lum = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
# the shade between the crowns: darker than any lit ground, and not the odd dark pixel of a car or a roof's edge
dark = np.asarray(Image.fromarray(((lum < 0.035) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(3)), np.float32) / 255
# crowns the map has no tree for: green, and rough as a crown is where a lawn is even
mean = blur(lum, 4)
rough = np.sqrt(np.maximum(blur(lum * lum, 4) - mean * mean, 0)) / np.maximum(mean, 0.01)
green = blur((lin[..., 1] - 0.5 * (lin[..., 0] + lin[..., 2])) / np.maximum(lum, 0.01), 4)
leafy = np.clip((rough - 0.3) / 0.12, 0, 1) * np.clip((green - 0.06) / 0.08, 0, 1) * np.clip((0.14 - mean) / 0.03, 0, 1)
cover = np.maximum.reduce([np.asarray(crowns, np.float32) / 255, np.clip((dark - 0.35) / 0.3, 0, 1), leafy])
cell = cover.reshape(NC, PX // NC, NC, PX // NC).mean((1, 3))
# (sixteen steps are enough for a soft edge, and pack to a third)
out = Image.fromarray((np.round(np.clip((cell - 0.15) / 0.55, 0, 1) * 15) * 17).astype(np.uint8))
OUT = ROOT + 'public/data/toome-cover.png'
out.save(OUT, optimize=True)
print(f'{(cell > 0.4).mean() * 100:.0f} % of the box under trees, {os.path.getsize(OUT)} B')
if len(sys.argv) > 1:
    show = photo.copy()
    show.paste((255, 60, 60), (0, 0), out.resize((PX, PX), Image.BILINEAR).point(lambda v: v // 2))
    show.save(sys.argv[1], quality=85)
