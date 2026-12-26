"""The rubber on the start of Malmi's drag strip: public/data/hel/malmi-rubber.webp (Martin, 26 Dec 2026: "Perhaps add some worn in tyre marks to the
start", then "It can be afresh approach too, I like the" Ahvenisto "drift marks perhaps use that approach").

    python3 tools/hel/malmi-rubber.py [look.png]        (numpy, scipy, Pillow; some seconds)

Made as the black on Ahvenisto's drift course is (tools/fin/ahvenisto-drift-rubber.py): hundreds of broad soft streaks lying over each other, each a tyre a
hand and a half wide and running a little its own way, so the black frays into single lines at its sides and up the strip. Here they are launches: blackest from
where the driven wheels stand to some 20 m past the line, let go by 40 to 60, a few held past 100; and tyres warmed behind the line, some of them all the way up to it.

One picture, grey, of both lanes laid out straight: a column is LONG / W m down the strip (from D0, the line is 0), a row WIDE / H m across it from the
left, 0 no rubber, 255 as black as it gets. src/race/malmirubber.js lays it on the runway and has the same figures.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
D0, LONG, WIDE, W, H, UP = -20.0, 128.0, 12.8, 1024, 512, 2       # (UP: rows drawn finer by so much, then brought together)
LANES = (-3.7, 3.7)                                               # m across, + to the right (src/race/dragrules.js MALMI)
TYRE = 0.29

rnd = np.random.default_rng(1938)                                 # (the year the airfield opened)
s = D0 + (np.arange(W) + 0.5) * LONG / W
rows = (np.arange(H * UP) + 0.5) * WIDE / H / UP - WIDE / 2
heap = np.zeros((H * UP, W), np.float32)


eased = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def wander(long, much):
    """a smooth way of its own: `much` m from side to side, over some `long` m"""
    pad = int(long * W / LONG * 3); w = gaussian_filter1d(rnd.normal(size=W + 2 * pad), long * W / LONG / 2)[pad:W + pad]
    return much * w / w.std()


def streak(o, a, wide=TYRE):
    """one tyre's mark: its middle o (m to the right) and how black, by the way; darker along both its shoulders"""
    r = np.abs(rows[:, None] - o[None]) / (wide / 2)
    heap[:] += (a * np.clip((1.18 - r) / 0.36, 0, 1) * (0.72 + 0.28 * np.clip(r, 0, 1) ** 2)).astype(np.float32)


for lane in LANES:
    # ---- the launches: straight off the line, then each its own way; every sixth steps out and is caught, every ninth is a fresh black one
    for k in range(96):
        front = k % 4 == 3; s0 = -(rnd.uniform(0.7, 1.1) if front else rnd.uniform(3.0, 4.1)) - rnd.gamma(1.4, 0.8) * (k % 3 == 0)      # (the car's nose is what stands at the line)
        far = min(118.0, 14 + rnd.gamma(1.8, 17)) if k % 9 and k % 6 else rnd.uniform(55, 115); on = s - s0; loose = eased(on / 26)
        way = lane + rnd.normal(0, 0.33) + on * rnd.normal(0, 0.008) + wander(24, 0.24) * loose + (wander(15, 0.6) * eased(on / 18) if k % 6 == 0 else 0)
        way = np.clip(way, lane - 2.3, lane + 2.3)
        hard = rnd.uniform(0.3, 1.0) ** 2.2 * 0.27 * (2.6 if k % 9 == 0 else 1.7 if k % 6 == 0 else 1) * np.clip(0.75 + wander(8, 0.4), 0, None) * np.clip(on / 0.5, 0, 1) * np.clip(1 - on / far, 0, 1)
        track = rnd.uniform(1.38, 1.6)
        for side in (-1, 1):
            if k % 11 != 5 or side > 0: streak(way + side * track / 2, hard * rnd.uniform(0.75, 1.1), TYRE * rnd.uniform(0.8, 1.15))     # (some lit up one wheel only)
    # ---- tyres warmed behind the line, the tail wagging a little; a third of them held right up to it
    for k in range(38):
        s0 = rnd.uniform(-17.5, -9.5); on = s - s0; far = rnd.uniform(5, 13) + (6 if k % 3 == 0 else 0)
        way = lane + rnd.normal(0, 0.32) + wander(9, 0.2) * eased(on / 5)
        hard = rnd.uniform(0.4, 1.0) ** 1.6 * 0.42 * np.clip(0.8 + wander(4, 0.3), 0, None) * np.clip(on / 0.4, 0, 1) * np.clip(1 - on / far, 0, 1) ** 0.8
        for side in (-1, 1): streak(way + side * 0.75, hard * rnd.uniform(0.75, 1.1))

# what lies there: thinned to a stain where the streaks lie over each other, its borders bare
heap *= np.clip((s - D0 - 0.3) / 1.2, 0, 1) * np.clip((D0 + LONG - 1 - s) / 12, 0, 1) * np.clip((WIDE / 2 - 0.1 - np.abs(rows[:, None])) / 0.4, 0, 1)
# and drawn out in fine lines a finger or two wide, as rubber lies on stones, so the thickest of it is still lines and no painted band
fine = sum(k * (lambda n: n / n.std())(gaussian_filter(rnd.normal(size=(H * UP, W)), (wide, long))) for k, wide, long in ((0.6, 1.5, 60), (0.6, 4, 110), (0.35, 9, 160)))
heap *= np.exp(0.42 * fine)
g = 1 - np.exp(-0.88 * heap.reshape(H, UP, W).mean(1)); g *= 0.93 + 0.07 * np.clip(1 - g, 0, 1)
lane = lambda d, k=1.2: float(np.mean([g[int((v - k + WIDE / 2) * H / WIDE):int((v + k + WIDE / 2) * H / WIDE), int((d - D0) * W / LONG)].mean() for v in LANES]))
print('  a lane\'s middle 2.4 m:', ', '.join(f'{d} m {lane(d):.2f}' for d in (-14, -7, -2, 3, 12, 25, 40, 60, 90)), f'; the blackest {g.max():.2f}')
im = Image.fromarray((g * 255 + 0.5).astype(np.uint8))
out = f'{ROOT}/public/data/hel/malmi-rubber.webp'
im.convert('RGB').save(out, quality=82, method=6)
print(f'  {out[len(ROOT) + 1:]}: {os.path.getsize(out) / 1024:.0f} KB')
if len(sys.argv) > 1: Image.fromarray((168 * (1 - 0.64 * g)).astype(np.uint8)).resize((2048, 410), Image.LANCZOS).save(sys.argv[1])
