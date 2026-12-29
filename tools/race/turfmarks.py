"""What a tyre does to turf, as one picture (29 Dec 2026, Martin: "rethink tracks on grass ... a lot of realism and natural variety"), read by turfMark in
src/skidmarks.js: public/data/litter/turf.webp, 256 px across a mark (0.65 m) by 2048 along it (5.2 m), and turf-s.webp, half that, for phones.

  python3 tools/race/turfmarks.py        (numpy, scipy, opencv, pillow; some seconds)

Nothing in it is a mark by itself: how much is torn, how deep and how dry is the car's to say, point by point.
  red    how high the bare soil stands: crumbs, clods and what the tread has dragged
  green  the order in which the turf goes: blade by blade, in tufts, 0 the first to go. An edge cut out of it is an edge of blades, wherever it lies
  blue   how light each blade is, those under the tyre laid along the way it went
All of it runs on over its two ends."""
import os
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter

W, H, S = 256, 2048, 3
R = np.random.default_rng(1229)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/litter/turf')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def noise(su, sv):
    """soft noise, su px across and sv along, spread evenly over 0 to 1"""
    a = gaussian_filter(R.normal(size=(H, W)), (sv, su), mode='wrap'); r = np.empty(a.size); r[np.argsort(a.ravel())] = np.linspace(0, 1, a.size)
    return r.reshape(H, W)


# the turf, blade by blade: a tuft goes as one, more or less
tuft = 0.5 * noise(9, 11) + 0.3 * noise(26, 40) + 0.2 * noise(4, 5)
patch = noise(14, 22)
order = np.zeros((H * S, W * S), np.float32); tone = np.full((H * S, W * S), 0.3, np.float32)
order[:] = cv2.resize(tuft.astype(np.float32), (W * S, H * S)) * 0.7
n = 46000
xs, ys = R.uniform(-8, W + 8, n), R.uniform(0, H, n)
for x, y in zip(xs, ys):
    mid = 1 - ss(0.3, 0.62, abs(x / W * 2 - 1))
    lie = R.normal(0, 0.45) if R.random() < 0.85 * mid else R.uniform(-np.pi, np.pi)
    L = R.uniform(9, 30); w = R.uniform(0.9, 2.0); bend = R.normal(0, 0.5)
    xi, yi = min(W - 1, max(0, int(x))), int(y) % H
    o = float(np.clip(0.72 * tuft[yi, xi] + 0.28 * R.random() + 0.0, 0, 1)); t = float(np.clip(0.18 + 0.5 * R.random() ** 1.3 + 0.3 * patch[yi, xi], 0, 1))
    k = np.linspace(0, 1, 5); a = lie + bend * k
    px = x + np.cumsum(np.sin(a)) * L / 5; py = y + np.cumsum(np.cos(a)) * L / 5
    nx, ny = np.cos(a), -np.sin(a); hw = w / 2 * (1 - k ** 2 * 0.85)
    P = np.concatenate([np.stack([px + nx * hw, py + ny * hw], 1), np.stack([px - nx * hw, py - ny * hw], 1)[::-1]])
    for dy in ((0, -H) if y > H - 40 else (0, H) if y < 40 else (0,)):
        q = np.round((P + [0, dy]) * S * 16).astype(np.int32)
        cv2.fillPoly(order, [q], o, shift=4); cv2.fillPoly(tone, [q], t, shift=4)
order = cv2.resize(order, (W, H), interpolation=cv2.INTER_AREA); tone = cv2.resize(tone, (W, H), interpolation=cv2.INTER_AREA)
r = np.empty(order.size); r[np.argsort((order + R.random(order.shape) * 1e-4).ravel())] = np.linspace(0, 1, order.size); order = r.reshape(H, W)

# the soil: soft ground with a drag along the way, then crumbs and clods lying in it
soil = 0.2 * noise(16, 30) + 0.12 * noise(2.2, 24) + 0.1 * noise(1.3, 1.6)
for rad, m in ((1.1, 9000), (2.0, 3200), (3.6, 800), (6.5, 170), (10, 34)):
    for x, y in zip(R.uniform(0, W, m), R.uniform(0, H, m)):
        a, b, th = rad * R.uniform(0.7, 1.3), rad * R.uniform(0.7, 1.5), R.uniform(0, np.pi); q = int(max(a, b)) + 2
        X, Y = np.meshgrid(np.arange(-q, q + 1), np.arange(-q, q + 1)); c, s = np.cos(th), np.sin(th)
        d = ((X * c + Y * s) / a) ** 2 + ((Y * c - X * s) / b) ** 2
        lump = np.sqrt(np.clip(1 - d, 0, 1)) * (0.1 + 0.06 * rad) * R.uniform(0.7, 1.15)
        i = np.arange(int(y) - q, int(y) + q + 1) % H; j = np.arange(int(x) - q, int(x) + q + 1); ok = (j >= 0) & (j < W)
        g = np.ix_(i, j[ok]); lp = lump[:, ok]; soil[g] = np.maximum(soil[g], np.where(lp > 0, soil[g] * 0.45 + lp, 0))
soil = np.clip(soil / 0.95, 0, 1)
img = (np.stack([soil, order, tone], 2) * 255 + 0.5).astype(np.uint8)
im = Image.fromarray(img)


def save(im, name):
    # (each channel is a list of its own, which a photo's packing would run together: few levels, and nothing lost)
    a = np.asarray(im).astype(float); q = np.array([17, 9, 28.0])
    Image.fromarray(np.clip(np.round(a / q) * q, 0, 255).astype(np.uint8)).save(name, lossless=True, quality=100, method=6)


save(im, OUT + '.webp'); save(im.resize((W // 2, H // 2), Image.BOX), OUT + '-s.webp')
print(os.path.getsize(OUT + '.webp'), os.path.getsize(OUT + '-s.webp'))
