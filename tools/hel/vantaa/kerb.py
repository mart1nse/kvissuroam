"""The kerbs' picture of Vantaa's kart track (public/data/hel/vantaa-kerbs.jpg, src/world/hel/vantaakerbs.js): a metre of kerb a square, four
kinds across (smooth red, smooth white, ribbed red, ribbed white) and four of each down, u across the kerb from the track's side. As Martin's onboard
video of September 2026 has them: the smooth ones freshly painted, crisp, dusty at the track's side; the ribbed ones old, bars a hand wide with dark
troughs between, the red gone from every other bar. The concrete under the paint is ambientCG's Concrete034 (CC0, https://ambientcg.com/a/Concrete034).

    python3 tools/hel/vantaa/kerb.py <folder of Concrete034_1K-JPG>
"""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'public', 'data', 'hel', 'vantaa-kerbs.jpg'))
T, NO = 256, 4
read = lambda n: cv2.imread(os.path.join(sys.argv[1], f'Concrete034_1K-JPG_{n}.jpg')).astype(np.float32) / 255
photo, relief = read('Color')[..., ::-1], read('Displacement')[..., 0]
rng = np.random.default_rng(19); step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
soft = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
RED, WHITE, DUST, MOSS = (np.array(c, np.float32) / 255 for c in ((196, 44, 52), (226, 226, 222), (150, 143, 130), (92, 98, 56)))


def noise(cells, across=None):
    g = rng.random((cells + 1, (across or cells) + 1), np.float32); return cv2.resize(g, (T, T), interpolation=cv2.INTER_CUBIC)


v, u = np.mgrid[0:T, 0:T].astype(np.float32) / T
sheet = np.zeros((T * NO, T * 4, 3), np.float32)
for kind in range(4):
    for no in range(NO):
        paint, ribbed = (RED, WHITE)[kind % 2], kind > 1
        y, x = rng.integers(0, 1024 - T * 2, 2); con = cv2.resize(photo[y:y + T * 2, x:x + T * 2], (T, T), interpolation=cv2.INTER_AREA); bump = cv2.resize(relief[y:y + T * 2, x:x + T * 2], (T, T), interpolation=cv2.INTER_AREA)
        con = con / con.mean() * 0.62 * np.array([1.03, 1.0, 0.94], np.float32)
        h = (bump - bump.mean()) * 1.2 + 0.25 * soft(noise(40), 0.8)
        if ribbed:                                                 # four bars a metre: level tops, a trough of a third
            q = (v * 4 + 0.05 * (noise(5) - 0.5) * 2) % 1; bar = step(0.04, 0.12, q) * (1 - step(0.76, 0.86, q)); h = h * 0.6 + bar * 2.6
            gone = np.stack([rng.random() < (0.45 if kind == 2 else 0.15) for _ in range(4)])[np.minimum((v * 4).astype(int), 3)]
            left = step(0.42, 0.62, 0.4 * noise(9) + 0.6 * noise(44) + 0.16 - 0.55 * gone - 0.18 * (1 - np.abs(u - 0.5) * 2)) * bar
        else:
            left = step(0.13, 0.3, 0.45 * noise(7) + 0.55 * noise(48) - 0.32 * step(0.2, 0.0, u) * noise(12) - 0.1 * step(0.93, 1.0, u))
            joint = np.minimum(v, 1 - v) * T; h = h - 1.6 * (1 - step(0.8, 2.6, joint))
        gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8)
        light = np.clip(1 + 0.5 * gx - 0.75 * gy, 0.45, 1.4) * np.clip(1 + 0.32 * (h - soft(h, 5)) + 0.18 * (h - soft(h, 14)), 0.35, 1.15)
        coat = paint * (0.9 + 0.16 * noise(6)[..., None] + 0.1 * (con - con.mean())) * (0.93 + 0.1 * noise(60)[..., None])
        c = con * (0.8 if ribbed else 1) + (coat - con * (0.8 if ribbed else 1)) * (left * (0.86 if ribbed else 0.97))[..., None]
        dirt = np.clip((1 - bar) * 0.75 + 0.2 * noise(8), 0, 1) if ribbed else np.clip(0.55 * step(0.16, 0.0, u + 0.05 * noise(9)) + 0.16 * step(0.45, 0.8, noise(4)), 0, 1)
        c = c + (DUST * (0.6 if ribbed else 0.95) - c) * dirt[..., None]
        edge = step(0.965, 1.0, u + 0.03 * noise(30)) * step(0.3, 0.6, noise(24)); c = c + (MOSS - c) * edge[..., None] * 0.85               # (grass creeping over the back)
        for _ in range(3):                                         # tyres' rubber along it
            at = rng.uniform(0.1, 0.8) + 0.05 * (v - 0.5) * rng.uniform(-1, 1); c = c * (1 - 0.1 * np.exp(-((u - at) / rng.uniform(0.02, 0.06)) ** 2))[..., None]
        sheet[no * T:no * T + T, kind * T:kind * T + T] = np.clip(c * light[..., None], 0, 1)
cv2.imwrite(OUT, (sheet[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86]); print(os.path.getsize(OUT) // 1024, 'KB')
