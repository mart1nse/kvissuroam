"""What a tyre leaves on the rallycross's firm bed, as one picture (29 Dec 2026): public/data/riga/bake/rxmarks.webp, 512 px square, three patterns, a channel each.

  python3 tools/riga/bikernieki/rx/markpaint.py

Read by firmMark in src/skidmarks.js, for the cars' own marks and for those worn in by the races (marks.py). After Martin's recordings, for looking at only.
  red    the tread's rubber across one tyre (u) and 3.3 m along it (v): five ribs, their stripes dragged long and torn, blocks standing at the ends
  green  loose grit on the bed, 1.2 m: 0.5 where there is none, over it a stone's lit side, under it its shade
  blue   where rubber took and where it did not: soft patches, drawn out along the way
All of it runs on over its edges but the red across the tyre."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

N = 512; RND = np.random.default_rng(29)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../public/data/riga/bake/rxmarks.webp')


def noise(su, sv, wrap=True):
    """soft noise, su px across and sv px along, 0 to 1 evenly"""
    a = gaussian_filter(RND.normal(size=(N, N)), (sv, su), mode='wrap'); r = np.empty(N * N); r[np.argsort(a.ravel())] = np.linspace(0, 1, N * N)
    return r.reshape(N, N)


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
u = (np.arange(N) + 0.5) / N; v = u[:, None]
# the ribs: each its own weight, the shoulders heavier, the grooves between them clean
ribs = np.zeros(N); edges = [0.05, 0.225, 0.39, 0.6, 0.77, 0.95]; weight = [1.0, 0.72, 0.82, 0.68, 0.95]
for a, b, w in zip(edges, edges[1:], weight): ribs = np.maximum(ribs, w * ss(a, a + 0.03, u) * ss(b - 0.012, b - 0.042, u))
drag = noise(1.6, 60); fine = noise(0.8, 16); tear = noise(9, 26); grain = noise(1.0, 1.4)
# (the tread's blocks, slanted, show where it hardly slid)
block = ss(0.1, 0.2, np.abs(((v * 74 + np.abs(u - 0.5) * 3) % 1) - 0.5) * 2)
stripes = ss(0.16, 0.6, 0.55 * drag + 0.3 * fine + 0.15 * grain)
red = ribs * stripes * (0.55 + 0.45 * ss(0.12, 0.5, tear)) * (0.72 + 0.28 * np.where(noise(30, 22) > 0.6, block, 1)) * (0.8 + 0.2 * grain)
# grit: stones of 3 to 26 mm, lit from one side
h = np.zeros((N, N)); px = N / 1.2
for r, n in ((0.0022, 2600), (0.0042, 900), (0.007, 230), (0.012, 40)):
    R = r * px
    for x, y, k, t in zip(RND.uniform(0, N, n), RND.uniform(0, N, n), RND.uniform(0.7, 1.4, n), RND.uniform(0, np.pi, n)):
        q = int(R * k * 1.4) + 2; g = np.arange(-q, q + 1); X, Y = np.meshgrid(g - (x % 1), g - (y % 1)); c, s = np.cos(t), np.sin(t)
        d = np.sqrt(((X * c + Y * s) / (R * k * 1.25)) ** 2 + ((Y * c - X * s) / (R * k * 0.85)) ** 2)
        i = (int(y) + g) % N; j = (int(x) + g) % N; at = np.ix_(i, j); h[at] = np.maximum(h[at], R * k * np.sqrt(np.clip(1 - d ** 2, 0, 1)))
lit = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 + (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.25
shade = np.clip(gaussian_filter(np.roll(h, (2, 4), (0, 1)), 1.6, mode='wrap') - h, 0, None)
green = np.clip(0.5 + np.where(h > 0.3, 0.1 + 0.17 * np.clip(lit, -1.5, 1.8), 0) - 0.13 * shade, 0.05, 1)
blue = 0.6 * noise(22, 46) + 0.4 * noise(7, 13); blue = (blue - blue.min()) / (blue.max() - blue.min())
im = Image.fromarray((np.dstack([red, green, blue]) * 255 + 0.5).astype(np.uint8)); im.save(OUT, quality=88, method=6)
print(os.path.getsize(OUT) // 1024, 'KB', 'red', red.mean().round(2), 'green', green.mean().round(3))
if len(sys.argv) > 1: Image.fromarray(np.hstack([(c * 255).astype(np.uint8) for c in (red, green, blue)])).save(sys.argv[1])
