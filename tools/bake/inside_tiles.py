"""Floors and walls of the halls one drives into, as they are laid inside: polished terrazzo, big granite and marble slabs, oak parquet, strips and herringbone, small glazed tiles, limestone
(src/world/tiles.js; the pictures tools/tln/blender/tiles.py makes are what lies out in the street). 27 Dec 2026, Martin: "a realism update to all the insides".
From ambientCG.com's scans, all CC0. Each a square whose edges meet, 256 px, near grey (mean 0.52 in linear light), a third of its own colours left.

  mkdir <dir>; for a in Terrazzo013 Granite002A Marble012 WoodFloor071 WoodFloor051 Tiles133A Tiles139 Rock028 Rock050: <dir>/<a>.zip from https://ambientcg.com/get?file=<a>_1K-JPG.zip
  <python with numpy, pillow> tools/bake/inside_tiles.py <dir>"""
import io
import math
import os
import sys
import zipfile

import numpy as np
from PIL import Image, ImageDraw

OUT, N, MEAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data', 'tiles'), 256, 0.52
lin = lambda s: np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
srgb = lambda s: np.where(s <= 0.0031308, 12.92 * s, 1.055 * s ** (1 / 2.4) - 0.055)


def scan(name):
    z = zipfile.ZipFile(os.path.join(sys.argv[1], name + '.zip')); f = next(n for n in z.namelist() if n.endswith('_Color.jpg'))
    return lin(np.asarray(Image.open(io.BytesIO(z.read(f))).convert('RGB').resize((1024, 1024)), np.float32) / 255)


def small(a, n=N): k = a.shape[0] // n; return a[:n * k, :n * k].reshape(n, k, n, k, 3).mean((1, 3))


def laid(a, n, joint, tone, dark, seed, turn=True):
    """n x n slabs of a scan without joints, each from elsewhere in it, with a tone of its own."""
    r = np.random.default_rng(seed); w = 1024 // n; out = np.zeros((w * n, w * n, 3), np.float32)
    for i in range(n):
        for j in range(n):
            y, x = r.integers(0, 1024 - w, 2) if w < 1024 else (0, 0); c = a[y:y + w, x:x + w]; c = np.rot90(c, r.integers(0, 4)) if turn else c; c = c * (1 + r.uniform(-tone, tone)); out[i * w:(i + 1) * w, j * w:(j + 1) * w] = c
    e = np.minimum(np.arange(w) + 0.5, w - np.arange(w) - 0.5); e = np.tile(np.clip(e / joint, 0, 1), n); return out * (dark + (1 - dark) * np.minimum(e[:, None], e[None])[..., None])


def stacked(a, rows, seed, flat=1.7):
    """A dry wall of broken stones: cells round scattered points (flat: how much longer than high), each a piece of a scan with a tone and a lean of its own, dark between."""
    r = np.random.default_rng(seed); n = 512; cols = int(rows / flat + 0.5); P = np.array([((j + 0.5 + r.uniform(-0.42, 0.42) + 0.5 * (i % 2)) / cols % 1, (i + 0.5 + r.uniform(-0.36, 0.36)) / rows) for i in range(rows) for j in range(cols)])
    y, x = np.mgrid[0:n, 0:n] / n; d = np.full((2, n, n), 9.0); who = np.zeros((n, n), int)
    for q, (u, v) in enumerate(P):
        e = np.abs(x - u); e = np.minimum(e, 1 - e); f = np.abs(y - v); f = np.minimum(f, 1 - f); g = np.maximum(np.hypot(e, f * flat), 0.92 * (e * 0.8 + f * flat * 0.75)); near = g < d[0]
        d[1] = np.where(near, d[0], np.minimum(d[1], g)); who[near] = q; d[0] = np.where(near, g, d[0])
    edge = (d[1] - d[0]) * cols; out = np.zeros((n, n, 3), np.float32); b = a[::2, ::2]
    for q in range(len(P)):
        m = who == q; oy, ox = r.integers(0, n, 2); lean = 0.35 * ((x[m] - P[q, 0] + 0.5) % 1 - 0.5) * cols * r.uniform(-1, 1) + 0.3 * ((y[m] - P[q, 1] + 0.5) % 1 - 0.5) * rows * r.uniform(-1.4, 0.3)
        i, j = np.nonzero(m); out[m] = b[(i + oy) % n, (j + ox) % n] * (r.uniform(0.62, 1.38) * (1 + lean))[:, None] * (1 + r.uniform(-1, 1) * np.array([0.09, 0.0, -0.09]))
    return out * (0.16 + 0.84 * np.clip((edge - 0.05) / 0.16, 0, 1) ** 0.7)[..., None]


def stencilled(seed=4):
    """A church's painted vault: eight-pointed fields in double lines, a cross in each and a flower between them, worn."""
    n = 1024; m = Image.new('RGB', (n, n), (134, 128, 124)); d = ImageDraw.Draw(m); h = n // 2; dark, pale, blue, gold, red = (88, 80, 80), (176, 164, 146), (92, 112, 142), (196, 164, 104), (142, 92, 82)
    def turned(q, cx, cy, f, c, w=0):
        for k in range(4):
            co, si = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; r = [(cx + (x * co - y * si) * h, cy + (x * si + y * co) * h) for x, y in q]
            for ox in (-n, 0, n):
                for oy in (-n, 0, n): t = [(x + ox, y + oy) for x, y in r]; f == 'p' and d.polygon(t, c) or f == 'l' and d.line(t, c, w)
    for i in range(2):
        for j in range(2):
            cx, cy = (i + 0.5) * h, (j + 0.5) * h
            turned([(0.41, -0.17), (0.41, 0.17), (0.17, 0.41)], cx, cy, 'l', dark, 34); turned([(0.41, -0.17), (0.41, 0.17), (0.17, 0.41)], cx, cy, 'l', pale, 14); turned([(0.41, 0), (0.6, 0)], cx, cy, 'l', dark, 22); turned([(0.41, 0), (0.6, 0)], cx, cy, 'l', gold, 8)
            turned([(0.3, -0.12), (0.3, 0.12), (0.12, 0.3)], cx, cy, 'l', blue if (i + j) % 2 else red, 12); turned([(0.03, -0.03), (0.17, -0.075), (0.23, 0), (0.17, 0.075), (0.03, 0.03)], cx, cy, 'p', dark); turned([(0.03, -0.02), (0.15, -0.05), (0.19, 0), (0.15, 0.05), (0.03, 0.02)], cx, cy, 'p', gold); turned([(0.08, 0.08), (0.17, 0.12), (0.12, 0.17)], cx, cy, 'p', blue)
            X, Y = i * h, j * h; turned([(0.0, 0.0), (0.1, -0.05), (0.15, 0), (0.1, 0.05)], X, Y, 'p', red if (i + j) % 2 else blue); turned([(0.0, 0.0), (0.05, 0.02), (0.07, 0.07), (0.02, 0.05)], X, Y, 'p', pale)
    a = lin(np.asarray(m, np.float32) / 255); r = np.random.default_rng(seed); w = np.asarray(Image.fromarray((r.random((17, 17)) * 255).astype(np.uint8)).resize((n, n), 3), np.float32) / 255; e = np.linspace(0, 1, n)[None]; w = w * (1 - e) + w[:, ::-1] * e; w = w * (1 - e.T) + w[::-1] * e.T
    return a * (0.86 + 0.28 * w)[..., None]


def herring(a, w=0.12, n=5, seed=8, tone=0.3):
    """Boards of w by n * w metres laid as a fish's bones, at 45 degrees to the square: each a piece of a floor's scan along its grain, a tone of its own, a thin dark joint. The square is 2 * sqrt(2) * n * w wide (1.7 m)."""
    N2 = 1024; r = np.random.default_rng(seed); S = 2 * math.sqrt(2) * n; y, x = (np.mgrid[0:N2, 0:N2] + 0.5) / N2 * S; X, Y = (x + y) / math.sqrt(2), (y - x) / math.sqrt(2); i, j = np.floor(X).astype(int), np.floor(Y).astype(int); k = (i - j) % (2 * n); flat = k < n
    k2 = (j - i) % (2 * n) - 1; along = np.where(flat, k + X - i, k2 + Y - j); across = np.where(flat, Y - j, X - i); i0, j0 = np.where(flat, i - k, i), np.where(flat, j, j - k2); m = 4 * n; q = ((i0 + j0) % m) * m * 2 + ((i0 - j0) % m) * 2 + flat
    T = r.uniform(1 - tone, 1 + tone, q.max() + 1); O = r.integers(0, 1024, (q.max() + 1, 2)); g = 1024 / 2.0 * w; c = a[(O[q, 1] + across * g * 0.55).astype(int) % 1024, (O[q, 0] + along * g).astype(int) % 1024]
    e = np.minimum(np.minimum(across, 1 - across), np.minimum(along, n - along)); return c * (T[q] * (0.42 + 0.58 * np.clip(e / 0.045, 0, 1)))[..., None]


def save(name, a, hold=1.0, colour=0.35, q=84):
    """hold: how much of its light and dark is kept."""
    a = small(a) if a.shape[0] > N else a; g = a.mean(-1, keepdims=True); a = g + (a / a.mean((0, 1)) * g.mean() - g) * colour; a = a / a.mean() * MEAN; a = MEAN + (a - MEAN) * hold; a = np.clip(a, 0, 1); a *= MEAN / a.mean()
    f = os.path.join(OUT, name + '.jpg'); Image.fromarray((srgb(np.clip(a, 0, 1)) * 255 + 0.5).astype(np.uint8)).save(f, quality=q, optimize=True); print(name, os.path.getsize(f) // 1024, 'KB, mean', round(float(a.mean()), 3))


def bricks(seed=5):
    """An old brick wall in its own colours: burnt bricks of 24 by 8 cm, each a red of its own, wide near-white joints. 1.8 m, 6 by 20 of them, in the monks' bond (two long, one short)."""
    n = 1024; r = np.random.default_rng(seed); out = np.empty((n, n, 3), np.float32); out[:] = lin(np.array([206, 198, 186]) / 255); w = n / 20; fine = r.random((n, n))
    for i in range(20):
        x, k, off = 0.0, 0, (0.37 if i % 2 else 0) * n / 3 + r.uniform(-8, 8)
        while x < n - 1:
            L = n / 3 * (0.4 if k % 3 < 2 else 0.2); red = lin(np.array([[150, 86, 68], [140, 78, 64], [162, 98, 76], [122, 70, 60], [98, 62, 56]][r.choice(5, p=[0.36, 0.28, 0.2, 0.11, 0.05])]) / 255) * r.uniform(0.86, 1.14)
            a, b, c, d = x + off + 4 + r.uniform(0, 3), x + off + L - 4 - r.uniform(0, 3), i * w + 4.5 + r.uniform(0, 2), (i + 1) * w - 4.5 - r.uniform(0, 2); X, Y = np.arange(int(a), int(b)), np.arange(int(c), int(d))
            tone = 0.86 + 0.28 * fine[np.ix_(Y % n, X % n)]; tone[-3:] *= 0.72; tone[:2] *= 1.12; out[np.ix_(Y % n, X % n)] = red * tone[..., None]; x += L; k += 1
    return out


def quarry(seed=6):
    """A floor of small red-brown clay tiles laid slantwise, in their own colours: 14 cm, thin pale joints. 1.2 m."""
    n = 1024; r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n * 6; p, q = x + y, x - y; i, j = np.floor(p).astype(int), np.floor(q).astype(int); e = np.minimum(np.minimum(p % 1, 1 - p % 1), np.minimum(q % 1, 1 - q % 1))
    tone = r.uniform(0.72, 1.28, (12, 12)); a, b = (i + j) % 12, (i - j) % 12; t = tone[a, b] * (0.9 + 0.2 * r.random((n, n))); red = lin(np.array([126, 86, 74]) / 255); m = np.clip((e - 0.03) / 0.02, 0, 1)[..., None]
    return red * t[..., None] * m + lin(np.array([168, 150, 136]) / 255) * (1 - m)


def own(name, a, q=86):
    """A picture that keeps its own colours (tilelist.js: own)."""
    a = small(a); f = os.path.join(OUT, name + '.jpg'); Image.fromarray((srgb(np.clip(a, 0, 1)) * 255 + 0.5).astype(np.uint8)).save(f, quality=q, optimize=True, subsampling=0); print(name, os.path.getsize(f) // 1024, 'KB, mean', a.mean((0, 1)).round(3).tolist())


own('oldbrick', bricks())                                                  # 1.8 m: a church's bricks (lightmap.py, OWN: their mean)
own('quarry', quarry())                                                    # 1.2 m
if len(sys.argv) < 2: sys.exit()                                            # (those two are painted: no scan is asked for)
save('terrazzo', scan('Terrazzo013'), 0.55)                                 # 1.2 m
save('polished', laid(scan('Granite002A'), 4, 5, 0.09, 0.45, 3), 0.42)      # 3.2 m: slabs of 80 cm
save('marble', laid(scan('Marble012'), 4, 4, 0.05, 0.7, 5), 0.9)            # 2.4 m: slabs of 60 cm
save('parquet', scan('WoodFloor071'), 0.8, 0.5)                             # 1.6 m
save('strips', scan('WoodFloor051'), 0.8, 0.5)                              # 2.0 m, along u
save('herring', herring(scan('WoodFloor051')), 0.8, 0.5)                    # 1.7 m: boards laid as a fish's bones
save('glazed', scan('Tiles133A'), 0.9, 0.1)                                 # 1.2 m
save('limestone', scan('Tiles139'), 0.75)                                   # 2.4 m
save('rock', scan('Rock028'), 1.0, 0.3)                                     # 3.0 m: a face of blasted granite
save('stacked', stacked(scan('Rock050'), 8, 7), 0.9, 0.6)                   # 2.4 m: a dry wall of its stones
save('stencil', stencilled(), 0.7, 0.8)                                     # 2.6 m: a painted vault
