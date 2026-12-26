"""The rubber on Ahvenisto's drift course: public/data/hml/drift-rubber.webp (Martin, 26 Dec 2026: "drift, bake heavy driftin lines to the
drift track, shown at all times ... reference the drift build thread pics and videos on how the line exactly looks").

    python3 tools/fin/ahvenisto-drift-rubber.py [look.png]        (numpy, scipy, Pillow; after ahvenisto-drift.py; some seconds)

What the recordings show from the first bend to the finish: tarmac black over the width two or three cars slide side by side, made of hundreds of
broad soft streaks, each a tyre a hand and a half wide, all of them running a little their own way, so the black frays into single lines at its
sides; two straight pairs out of the start boxes; the grey tarmac beside it nearly bare. Where across the road the black lies is read off the 2026
air photo laid out straight along the course (BAND below, m to the right of the course's middle); every streak in it is made here.

One picture, grey, laid out along the course: a column is LONG / W m of the way (from `mid`'s first point), a row WIDE / H m across it, 0 no
rubber, 255 as black as it gets. src/world/hml/driftrubber.js lays it on the road and has the same figures.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LONG, WIDE, W, H, UP = 860.0, 16.0, 2048, 256, 3           # (UP: rows drawn finer by so much, then brought together)
# along the course: the black's middle and half its width, m, + to the right (from the photo; bare between 70 and 100 m, where the cars only roll on)
BAND = [(0, -2.6, 2.4), (50, -2.4, 2.6), (90, 0.6, 2.4), (130, 0.0, 3.0), (150, -1.8, 2.8), (170, -2.6, 2.6), (190, -1.8, 2.9), (202, -0.5, 3.0), (215, 0.9, 3.4), (226, 0.0, 3.5),
        (240, -1.3, 3.6), (252, -2.2, 3.2), (290, -2.5, 3.1), (302, -2.4, 3.4), (320, -1.3, 3.7), (340, -0.3, 3.3), (360, 0.8, 2.6), (380, 1.1, 2.3), (400, 0.2, 2.3), (420, -0.6, 2.6),
        (450, -1.5, 2.5), (470, -1.3, 2.3), (490, -0.3, 2.3), (510, 0.5, 2.4), (530, 1.0, 2.4), (550, 0.5, 2.4), (570, -0.3, 2.7), (590, -0.7, 3.5), (620, -1.3, 3.0), (640, -1.6, 3.1),
        (660, -2.1, 2.7), (690, -2.2, 2.6), (703, -0.9, 2.5), (715, -0.2, 2.6), (730, 0.8, 3.0), (745, 0.8, 2.9), (760, 0.7, 2.6), (780, 0.1, 2.3), (800, 0.4, 2.7), (830, 1.2, 3.4), (860, 1.6, 3.6)]
# how black it is there, all streaks together: rolling to the bend, thrown sideways by the cone, held to the finish, let go after it
BLACK = [(0, 0), (92, 0), (118, 0.18), (142, 0.6), (165, 1), (290, 1.05), (340, 0.95), (400, 0.95), (452, 0.9), (480, 0.72), (505, 0.85), (580, 0.9), (600, 0.7), (622, 0.9), (650, 1.15), (760, 1.1), (792, 0.8), (815, 0.4), (846, 0)]
# the slide's angle, degrees, + the nose to the right
ANGLE = [(0, 0), (140, 0), (152, -14), (163, 24), (180, 36), (300, 34), (440, 32), (472, 24), (486, 0), (500, -28), (570, -30), (592, -14), (603, 8), (618, 32), (700, 38), (780, 34), (800, 14), (815, 0), (860, 0)]
TRACK, REAR, TYRE = 1.5, 1.3, 0.3                          # m between the rear wheels, from the car's middle to their axle, a tyre's mark

rnd = np.random.default_rng(1967)
s = (np.arange(W) + 0.5) * LONG / W
of = lambda t, k=1: np.interp(s, [q[0] for q in t], [q[k] for q in t])
centre, half, black, angle = gaussian_filter1d(of(BAND), 9), gaussian_filter1d(of(BAND, 2), 9), of(BLACK), np.radians(gaussian_filter1d(of(ANGLE), 7))
# the road's own edges, eased (9: none near)
D = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-drift.json'))
M = np.array(D['mid']); at = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; E = np.array(D['edge']); at = at[:len(E)]
left, right = (np.minimum(v, gaussian_filter1d(np.minimum(v, WIDE / 2), 14)) for v in (np.interp(s, at, E[:, 0]), np.interp(s, at, E[:, 1])))


def wander(long, much, n=1):
    """a smooth way of its own: `much` m from side to side, over some `long` m"""
    w = gaussian_filter1d(rnd.normal(size=(n, W + 800)), long * W / LONG / 2, axis=1)[:, 400:-400]
    return much * w / w.std()


rows = (np.arange(H * UP) + 0.5) * WIDE / H / UP - WIDE / 2
heap = np.zeros((H * UP, W), np.float32)


def streak(o, a, wide=TYRE):
    """one tyre's mark: its middle o (m to the right) and how black, by the way; darker along both its shoulders"""
    r = np.abs(rows[:, None] - o[None]) / (wide / 2)
    heap[:] += (a * np.clip((1.18 - r) / 0.36, 0, 1) * (0.72 + 0.28 * np.clip(r, 0, 1) ** 2)).astype(np.float32)


# ---- the slides: each car its own way through, now harder on the throttle, now less, some of them only for a part of the course
for k in range(150):
    way = centre + half * (rnd.normal(0, 0.30) + wander(38, 0.34)[0]) + wander(9, 0.10)[0] + (wander(16, 0.8)[0] if k % 11 == 0 else 0)
    beta = angle * rnd.uniform(0.75, 1.25) + np.radians(wander(22, 5)[0])
    hard = np.clip(0.55 + wander(14, 0.42)[0], 0, None) * rnd.uniform(0.4, 1.0) ** 1.6 * 0.42
    if k % 9 == 0: hard *= 2.1                                              # (the freshest ones, single black lines over all of it)
    a0, a1 = (0, LONG) if k % 4 else np.sort(rnd.uniform(130, 820, 2)); hard = hard * np.clip((s - a0) / 12, 0, 1) * np.clip((a1 - s) / 18, 0, 1) * black
    for side in (-1, 1): streak(way - REAR * np.sin(beta) * 0.35 + side * TRACK / 2 * np.cos(beta), hard * rnd.uniform(0.75, 1.1))
    if k % 3 == 0:                                                         # (the front wheels, turned the other way: thin and faint)
        for side in (-1, 1): streak(way + REAR * np.sin(beta) + side * TRACK / 2 * np.cos(beta), hard * 0.3, 0.16)
# ---- out of the start boxes, wheels spinning: straight pairs, blackest where the car stood
for k in range(26):
    lead = k % 2; o = -3.3 + rnd.normal(0, 0.22) if lead else 0.4 + rnd.normal(0, 0.25); s0 = (7 if lead else 15) + rnd.normal(0, 0.5); far = rnd.uniform(18, 62)
    way = o + (s - s0) * rnd.normal(0, 0.006) + wander(30, 0.08)[0]; hard = rnd.uniform(0.1, 0.3) * np.clip((s - s0) / 0.6, 0, 1) * np.clip(1 - (s - s0) / far, 0, 1) ** 0.8 * np.clip(0.8 + wander(8, 0.25)[0], 0, None)
    for side in (-1, 1): streak(way + side * TRACK / 2, hard, 0.27)

# what lies there: never past the road's painted edge, thinned to a stain where the streaks lie over each other
r = rows[:, None]
heap *= np.clip((right[None] + 0.15 - r) / 0.5, 0, 1) * np.clip((left[None] + 0.15 + r) / 0.5, 0, 1) * np.clip((WIDE / 2 - 0.1 - np.abs(r)) / 0.6, 0, 1)
g = 1 - np.exp(-0.92 * heap.reshape(H, UP, W).mean(1))
print(f'  mean {g.mean():.2f}, in the bend {g[H // 2 - 40:H // 2 + 20, int(180 / LONG * W):int(300 / LONG * W)].mean():.2f}, the blackest {g.max():.2f}')
im = Image.fromarray((g * 255 + 0.5).astype(np.uint8))
out = f'{ROOT}/public/data/hml/drift-rubber.webp'
im.convert('RGB').save(out, quality=82, method=6)
print(f'  {out[len(ROOT) + 1:]}: {os.path.getsize(out) / 1024:.0f} KB')
# ---- the bits a slide sheds, for src/world/hml/tracklitter.js: every STEP m the black's two sides (m to the right of the course's middle) and how much
# lies heaped along each: most on the side the tail hangs out to, a third as much on the other
STEP = 5; q = (np.arange(0, 846, STEP) * W / LONG).astype(int)
slide = np.clip(np.abs(np.degrees(angle)) / 26, 0, 1) * np.clip(black, 0, 1); out_ = np.sign(angle)
bits = [[round(float(centre[i] - half[i] * 0.95), 2), round(float(centre[i] + half[i] * 0.95), 2), round(float(slide[i] * (1 if out_[i] > 0 else 0.34)), 2), round(float(slide[i] * (1 if out_[i] < 0 else 0.34)), 2)] for i in q]
json.dump({'note': 'written by tools/fin/ahvenisto-drift-rubber.py: every `step` m of the drift course the black\'s left and right side, m to the right of its middle, and how much rubber lies heaped along each',
           'step': STEP, 'sides': bits}, open(f'{ROOT}/src/world/hml/drift-rubber.json', 'w'), separators=(',', ':'))
if len(sys.argv) > 1:
    K = 700; Image.fromarray(np.vstack([np.pad(255 - np.asarray(im)[:, a:a + K], ((0, 4), (0, K - len(range(a, min(W, a + K)))))) for a in range(0, W, K)])).resize((K * 2, 260 * 3)).save(sys.argv[1])
