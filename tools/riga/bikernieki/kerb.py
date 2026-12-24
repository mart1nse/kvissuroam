"""The kerbs' picture of the Biķernieki circuit (public/data/riga/bake/bik-kerbs.jpg, src/world/riga/bikkerbs.js): a metre of kerb a square, five
kinds across (red, white, bare concrete, yellow, red bleached to pink) and three of each down, u across the kerb from the track's side. As both onboard videos have them:
flat concrete kerbs painted many times over, the paint chalky and worn through where the wheels go, black rubber along the track's side, a joint a
metre, moss and pine needles at the back. All of it painted here, no photograph in it.

    python3 tools/riga/bikernieki/kerb.py        (then: basisu -ktx2 -mipmap -q 255 -comp_level 2 bik-kerbs.jpg -output_file bik-kerbs.ktx2)
"""
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'riga', 'bake', 'bik-kerbs.jpg')
T, NO = 256, 3
rng = np.random.default_rng(66)
RED, WHITE, YELLOW, PINK, STONE, DUST, MOSS, NEEDLE = (np.array(c, float) / 255 for c in ((182, 72, 76), (222, 220, 214), (226, 214, 112), (212, 156, 150), (150, 146, 142), (148, 140, 128), (96, 100, 66), (132, 104, 74)))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(cells, across=None):
    g = rng.random((cells + 3, (across or cells) + 3))
    return np.clip(zoom(g, (T / cells, T / (across or cells)), order=3)[:T, :T], 0, 1)


v, u = np.mgrid[0:T, 0:T] / T
KINDS = 5
sheet = np.zeros((T * NO, T * KINDS, 3))
for kind in range(KINDS):
    for no in range(NO):
        paint = (RED, WHITE, None, YELLOW, PINK)[kind]
        grain = gaussian_filter(rng.random((T, T)), 0.7)
        grain = (grain - grain.mean()) / grain.std()
        h = 0.9 * noise(9) + 0.6 * noise(34) + 0.12 * grain - 1.2 * (rng.random((T, T)) > 0.994)
        joint = np.minimum(v, 1 - v) * T
        h = gaussian_filter(h, 0.6) - 1.5 * (1 - step(1.0, 3.4, joint + 1.5 * (noise(20) - 0.5)))
        crack = np.abs(u - (0.2 + 0.6 * rng.random()) - 0.16 * (noise(6) - 0.5) - 0.25 * (v - 0.5)) * T
        if no % 2:
            h -= 1.0 * (1 - step(0.6, 1.8, crack))
        c = STONE * (0.86 + 0.16 * noise(5) + 0.1 * noise(26) + 0.035 * grain)[..., None]
        if paint is not None:
            # (thinnest where the wheels go, over the kerb's track side, and along the joints)
            worn = 0.36 + 0.34 * np.exp(-((u - 0.28) / 0.22) ** 2) * noise(7) + 0.3 * noise(48) + 0.22 * noise(14) - 0.25 * step(6, 0, joint)
            left = 1 - (step(0.6, 0.9, worn) if kind == 4 else step(0.76, 0.93, worn))
            coat = paint * (0.9 + 0.1 * noise(6) + 0.07 * noise(40) + 0.03 * grain)[..., None]
            under = (WHITE if kind in (0, 4) else STONE) * 0.92
            thin = step(0.6, 0.76, worn) * 0.35
            coat = coat * (1 - thin[..., None]) + under * thin[..., None]
            c = c * (1 - 0.95 * left[..., None]) + coat * 0.95 * left[..., None]
        gy, gx = np.gradient(gaussian_filter(h, 0.5))
        light = np.clip(1 + 0.42 * gx - 0.6 * gy, 0.5, 1.32) * np.clip(1 + 0.2 * (h - gaussian_filter(h, 6)), 0.5, 1.12)
        dirt = np.clip(0.5 * step(0.2, 0.0, u + 0.06 * noise(9)) + 0.2 * step(0.5, 0.9, noise(4)) + 0.55 * (1 - step(0.5, 4, joint)), 0, 0.85)
        c = c + (DUST * 0.8 - c) * dirt[..., None]
        back = step(0.9, 1.0, u + 0.1 * noise(18)) * step(0.35, 0.65, noise(22))
        c = c + (MOSS - c) * back[..., None] * 0.8
        for _ in range(4):                                         # the tyres' rubber along it
            where = rng.uniform(0.02, 0.6) + 0.12 * (v - 0.5) * rng.uniform(-1, 1)
            c = c * (1 - rng.uniform(0.1, 0.32) * np.exp(-((u - where) / rng.uniform(0.02, 0.07)) ** 2) * (0.6 + 0.4 * noise(30, 8)))[..., None]
        c = c * light[..., None]
        for _ in range(rng.integers(5, 14)):                       # a few pine needles
            x, y, a, l = rng.uniform(0.3, 1) * T, rng.random() * T, rng.random() * 6.28, rng.uniform(5, 13)
            for t in np.linspace(0, l, 18):
                i, j = int(y + np.sin(a) * t), int(x + np.cos(a) * t)
                if 0 <= i < T and 0 <= j < T:
                    c[i, j] = NEEDLE * 0.95
        sheet[no * T:no * T + T, kind * T:kind * T + T] = np.clip(c, 0, 1)
Image.fromarray((sheet * 255).astype(np.uint8)).save(OUT, quality=86)
print(os.path.getsize(OUT) // 1024, 'KB')
