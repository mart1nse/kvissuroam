# The light strip along the rallycross's left edge on the Audru circuit before the junction (Martin 8 Dec 2026 19:08,
# his green ring on a screenshot from course point ~975: "perhaps darken this patch aswell just a touch so it is fairly even
# with the surrounding patches"). The spring flight's photo has the circuit's outer 3 m there paler than the rest of the
# road (about 165 against 150). Its pixels (course points I0..I1, 0.2 to IN m in from the course's left border) are
# scaled down to the brightness of the road beside them (the 4 to 8 m band, each place's own ratio over +-4 points,
# never more than 15 % darker), fading in over FADE m at every side, so the photo's own texture stays.
#   python3 tools/race/rx-patch-darken.py [--check]        RUN ONCE: a second run darkens again
import json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/prn')
ORTHO = f'{OUT}/ortho'
CHECK = '--check' in sys.argv
I0, I1, IN, FADE = 958, 1008, 3.6, 1.2

meta = json.load(open(f'{OUT}/meta.json'))
G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
lists = {(a, b): n for a, b, n in meta['sector']['list']}
RX = json.load(open(os.path.join(ROOT, 'src/race/audrurx.json')))
L, R = np.array(RX['L']), np.array(RX['R'])
U = (R - L) / np.hypot(*(R - L).T)[:, None]              # across, from the left border to the right


def tile_of(x, z):
    sx, sz = int(np.floor((x - G0) / SIZE)), int(np.floor((z - G0) / SIZE))
    n = lists[(sx, sz)]
    t = SIZE / n
    return sx, sz, int((x - G0 - sx * SIZE) // t), int((z - G0 - sz * SIZE) // t), t


cache = {}
def img(k):
    if k not in cache:
        cache[k] = np.asarray(Image.open(f'{ORTHO}/{k[0]}_{k[1]}_{k[2]}_{k[3]}.jpg').convert('RGB')).astype(float)
    return cache[k]


def lum(x, z):
    sx, sz, ti, tj, t = tile_of(x, z)
    im = img((sx, sz, ti, tj))
    p = im.shape[0] / t
    return im[int((z - G0 - sz * SIZE - tj * t) * p), int((x - G0 - sx * SIZE - ti * t) * p)].mean()


# each place's ratio: the road beside (4-8 m in) over the strip (0.2-IN m in), over +-4 points
idx = np.arange(I0 - 6, I1 + 7)
strip, road = [], []
for i in idx:
    strip.append(np.mean([lum(*(L[i] + U[i] * o)) for o in np.arange(0.4, IN, 0.3)]))
    road.append(np.mean([lum(*(L[i] + U[i] * o)) for o in np.arange(4.0, 8.0, 0.3)]))
strip, road = np.array(strip), np.array(road)
k = np.ones(9) / 9
ratio = np.clip(np.convolve(road, k, 'same') / np.convolve(strip, k, 'same'), 0.85, 1.0)
for i in range(I0, I1 + 1, 5):
    print(i, f'strip {strip[i - idx[0]]:.0f} road {road[i - idx[0]]:.0f} ratio {ratio[i - idx[0]]:.3f}')

# the course's left border finely, for each pixel its place along and its distance in
s_i = np.arange(I0 - 3, I1 + 3, 0.05)
B = np.c_[np.interp(s_i, np.arange(len(L)), L[:, 0]), np.interp(s_i, np.arange(len(L)), L[:, 1])]
Ub = np.c_[np.interp(s_i, np.arange(len(U)), U[:, 0]), np.interp(s_i, np.arange(len(U)), U[:, 1])]
tree = cKDTree(B)
x0, x1 = B[:, 0].min() - 6, B[:, 0].max() + 6
z0, z1 = B[:, 1].min() - 6, B[:, 1].max() + 6
done = 0
for (sx, sz), n in lists.items():
    t = SIZE / n
    for ti in range(n):
        for tj in range(n):
            tx0, tz0 = G0 + sx * SIZE + ti * t, G0 + sz * SIZE + tj * t
            if tx0 > x1 or tx0 + t < x0 or tz0 > z1 or tz0 + t < z0:
                continue
            f = f'{ORTHO}/{sx}_{sz}_{ti}_{tj}.jpg'
            if not os.path.exists(f):
                continue
            im = img((sx, sz, ti, tj)).copy()
            p = im.shape[0] / t
            yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
            wx, wz = tx0 + (xx + 0.5) / p, tz0 + (yy + 0.5) / p
            near = (wx > x0) & (wx < x1) & (wz > z0) & (wz < z1)
            if not near.any():
                continue
            q = np.stack([wx[near], wz[near]], 1)
            dist, kk = tree.query(q)
            e = ((q - B[kk]) * Ub[kk]).sum(1)                       # m in from the left border
            si = s_i[kk]
            w = np.clip(np.minimum.reduce([(e - 0.2) / 0.3, (IN - e) / FADE, (si - I0) / FADE, (I1 - si) / FADE]), 0, 1) * (dist < 8)
            if not (w > 0).any():
                continue
            r = np.interp(si, idx, ratio)
            im[near] = im[near] * (1 - w * (1 - r))[:, None]
            done += int((w > 0.5).sum())
            if not CHECK:
                Image.fromarray(np.clip(im, 0, 255).round().astype('uint8')).save(f, quality=88)
                print('wrote', os.path.relpath(f, ROOT))
print(f'{done} pixels darkened' + (' (check only)' if CHECK else ''))
