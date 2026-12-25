"""Each kind's bark: 0.9 m round and 4 m high, met at its own edges both ways, as its relief lights it. Three pictures: how bright (the cracks in
their own shade), what it is (0 the crack's colour to 1 the ridge's) and how it is tilted (for the light along the stem)."""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt

H, W = 1024, 256


def noise(rng, lx, ly, sharp=2.0):
    """Even noise with features of lx by ly pixels, without a seam."""
    f = np.fft.rfft2(rng.normal(size=(H, W))); ky = np.fft.fftfreq(H)[:, None] * ly; kx = np.fft.rfftfreq(W)[None] * lx
    k = np.sqrt(kx * kx + ky * ky); n = np.fft.irfft2(f * np.exp(-(k * 1.2) ** sharp) * (1 - np.exp(-(k * 3) ** 2)), s=(H, W)); return n / n.std()


def bend(a, dx, dy):
    y, x = np.mgrid[0:H, 0:W]; return a[(y + dy).astype(int) % H, (x + dx).astype(int) % W]


def ridges(rng, lx, ly):
    """Long ridges that meet and part, as an old lime's or oak's."""
    n = noise(rng, lx, ly); m = bend(noise(rng, lx, ly * 0.8), noise(rng, 60, 120) * 7, noise(rng, 60, 90) * 12)
    return np.clip(np.minimum(np.abs(n), np.abs(m) + 0.12) * 1.5, 0, 1) ** 0.7


def plates(rng, wide, high, crack):
    """Cells with cracks between them (a pine's plates, a spruce's scales)."""
    n = int(H * W / (wide * high)); p = np.stack([rng.uniform(0, H, n), rng.uniform(0, W, n)], 1); P = np.vstack([p + (a, b) for a in (-H, 0, H) for b in (-W, 0, W)])
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:H, 0:W].astype(float); x = x + noise(rng, 26, 40) * 3.0; y = y + noise(rng, 30, 40) * 6.0; s = np.array([wide / high, 1.0]); d, i = cKDTree(P * s).query(np.stack([y, x], -1).reshape(-1, 2) * s, k=2)
    e = ((d[:, 1] - d[:, 0]) / (crack)).reshape(H, W); return np.clip(e, 0, 1), (i[:, 0] % n).reshape(H, W), rng.uniform(0, 1, n)


def bark(kind):
    rng = np.random.default_rng(sum(map(ord, kind)) * 7); fine = noise(rng, 3, 7) * 0.5 + noise(rng, 2, 3) * 0.5; spots = noise(rng, 50, 90)
    if kind in ('lime', 'maple', 'oak', 'elm', 'ash', 'chestnut', 'lilac'):
        lx, ly, deep = dict(lime=(9, 95, 0.75), maple=(8, 120, 0.6), oak=(15, 110, 1.0), elm=(13, 80, 0.95), ash=(11, 62, 0.8), chestnut=(17, 46, 0.7), lilac=(8, 70, 0.5))[kind]
        h = ridges(rng, lx, ly) * 0.8 + ridges(rng, lx * 0.5, ly * 0.4) * 0.2; h = h + fine * 0.05; tone = np.clip(h * 1.1 + spots * 0.08, 0, 1); rel = 7 * deep
    elif kind == 'pine':
        e, i, r = plates(rng, 23, 58, 6.5); layers = np.sin(noise(rng, 16, 26) * 1.7) * 0.07; h = e ** 0.6 * (0.70 + 0.30 * r[i]) + layers * e + fine * 0.06; tone = np.clip(0.22 + e * (0.36 + 0.40 * r[i]) + layers + spots * 0.05, 0, 1); rel = 6
    elif kind == 'spruce':
        e, i, r = plates(rng, 15, 19, 5.0); h = e * (0.5 + 0.5 * r[i]) + fine * 0.07; tone = np.clip(0.25 + e * (0.3 + 0.45 * r[i]) + spots * 0.08, 0, 1); rel = 4
    else:                                                        # the smooth ones: birch, aspen, rowan
        h = 0.8 + noise(rng, 30, 12) * 0.04 + fine * 0.03; tone = np.clip(0.80 + spots * 0.05 + noise(rng, 34, 7) * 0.05, 0, 1); rel = 2.2
        n = dict(birch=620, aspen=300, rowan=420)[kind]; y, x = np.mgrid[0:H, 0:W]; mark = np.zeros((H, W))
        for _ in range(n):                                       # lenticels: a birch's and a rowan's long and level, an aspen's small diamonds
            cy, cx = rng.uniform(0, H), rng.uniform(0, W); a, b = (rng.uniform(3, 6), rng.uniform(3, 6)) if kind == 'aspen' else (rng.gamma(2.0, 5.5) + 3, rng.uniform(0.7, 1.7))
            r0, r1 = int(max(4, b * 2 + 3)), int(a + 4); yy = np.arange(int(cy) - r0, int(cy) + r0 + 1); xx = np.arange(int(cx) - r1, int(cx) + r1 + 1)
            d = (np.abs((yy[:, None] - cy) / b) + np.abs((xx[None] - cx) / a)) if kind == 'aspen' else np.sqrt(((yy[:, None] - cy) / b) ** 2 + ((xx[None] - cx) / a) ** 2)
            np.maximum.at(mark, (yy[:, None] % H, xx[None] % W), np.clip(1.5 - d, 0, 1) * rng.uniform(0.45, 1))
        if kind != 'rowan':                                      # and the scars where limbs were: a dark eye under a brow
            for _ in range(7 if kind == 'birch' else 9):
                cy, cx, s = rng.uniform(0, H), rng.uniform(0, W), rng.uniform(7, 15); dy = (y - cy + H / 2) % H - H / 2; dx = (x - cx + W / 2) % W - W / 2
                eye = np.clip(1.4 - np.sqrt((dx / s) ** 2 + (dy / (s * 0.55)) ** 2) + noise(rng, 8, 8) * 0.10, 0, 1); brow = np.clip(1.2 - np.abs(dy + s * 1.0 - np.abs(dx) * 0.55) / (s * 0.22), 0, 1) * np.clip(1.4 - np.abs(dx) / (s * 1.9), 0, 1); mark = np.maximum(mark, np.maximum(eye, brow))
        tone = tone * (1 - 0.92 * mark); h = h - mark * 0.25
        if kind == 'birch':                                      # peeling: long pale edges with a thin shade under them
            p = np.clip(noise(rng, 46, 9) - 1.55, 0, 1); h = h + p * 0.5; tone = np.clip(tone + p * 0.3, 0, 1)
    big = np.pad(h, 48, mode='wrap'); ao = (big - gaussian_filter(big, 9))[48:-48, 48:-48] * 0.9 + (big - gaussian_filter(big, 3))[48:-48, 48:-48] * 0.6
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    light = np.clip(0.74 + ao * 0.9 * rel / 5 - gy * 0.30 * rel / 5, 0.12, 1.0); tilt = np.clip(0.5 + gx * 0.5 * rel, 0, 1)
    return light, tone, tilt
