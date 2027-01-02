"""The rubber on Biķernieki's drift course: public/data/riga/drift-rubber.webp (Martin, 1 Jan 2027: "investigate every small detail"; the way of
tools/fin/ahvenisto-drift-rubber.py, whose streaks these are).

    python3 tools/riga/bikernieki/drift/rubber.py [look.png]        (numpy, scipy, Pillow; after course.py; some seconds)

What the four recordings show: pairs out of the start, then black that swings over to the outside of each bend, where the zones are, and back across the
road where a car changes over; broad arcs over all the square and right round the loop, blackest a car's width from its wall, grey between.
One picture as there: a column is LONG / W m of the way, a row WIDE / H m across it; src/world/driftrubber.js lays it on the road."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
LONG, WIDE, W, H, UP = 560.0, 20.0, 1408, 320, 3
# along the course: the black's middle and half its width, m, + to the right (the zones' places; frames of the recordings between them)
BAND = [(0, 0, 2), (30, -0.5, 2.0), (50, -1.9, 2.1), (75, -2.6, 2.1), (100, -2.9, 2.1), (130, -2.5, 2.3), (152, 0.0, 2.6), (175, 2.2, 2.2), (200, 2.5, 2.1), (222, 0.8, 2.7), (247, -1.8, 2.7), (270, 0.6, 3.6),
        (294, 3.6, 2.9), (320, 3.7, 2.6), (344, 4.3, 2.7), (364, 1.0, 3.2), (388, -2.6, 2.7), (402, -1.6, 2.8), (420, 0.4, 2.6), (446, 1.3, 2.6), (471, 4.0, 3.0), (490, 4.3, 3.0), (506, 2.4, 2.8), (520, 2.4, 3.2), (560, 0.4, 3.2)]
BLACK = [(0, 0), (40, 0), (56, 0.35), (80, 0.85), (135, 0.95), (152, 0.7), (180, 0.95), (205, 0.95), (225, 0.75), (250, 0.95), (300, 1.05), (345, 1.0), (362, 0.75), (388, 1.0), (410, 0.8), (440, 1.15), (512, 1.15), (522, 0.7), (545, 0.1), (560, 0)]
# the slide's angle, degrees, + the nose to the right: a right-hander's, over to the left-hander's, back for the square, over again for the loop
ANGLE = [(0, 0), (44, 0), (52, -8), (62, 30), (135, 34), (160, 6), (176, -30), (250, -36), (335, -30), (352, 0), (366, 34), (396, 32), (414, 0), (428, -36), (505, -40), (520, -20), (540, 0), (560, 0)]
TRACK, REAR, TYRE = 1.5, 1.3, 0.3                          # m between the rear wheels, from the car's middle to their axle, a tyre's mark

rnd = np.random.default_rng(1967)
s = (np.arange(W) + 0.5) * LONG / W
of = lambda t, k=1: np.interp(s, [q[0] for q in t], [q[k] for q in t])
centre, half, black, angle = gaussian_filter1d(of(BAND), 9), gaussian_filter1d(of(BAND, 2), 9), of(BLACK), np.radians(gaussian_filter1d(of(ANGLE), 7))
# the road's own edges, eased (9: none near)
D = json.load(open(f'{ROOT}/src/world/riga/bikernieki-drift.json'))
M = np.array(D['mid']); at = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; E = np.array(D['edge']); at = at[:len(E)]
left, right = (np.minimum(v, gaussian_filter1d(np.minimum(v, WIDE / 2), 6)) for v in (np.interp(s, at, E[:, 0]), np.interp(s, at, E[:, 1])))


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
    a0, a1 = (0, LONG) if k % 4 else np.sort(rnd.uniform(50, 540, 2)); hard = hard * np.clip((s - a0) / 12, 0, 1) * np.clip((a1 - s) / 18, 0, 1) * black
    for side in (-1, 1): streak(way - REAR * np.sin(beta) * 0.35 + side * TRACK / 2 * np.cos(beta), hard * rnd.uniform(0.75, 1.1))
    if k % 3 == 0:                                                         # (the front wheels, turned the other way: thin and faint)
        for side in (-1, 1): streak(way + REAR * np.sin(beta) + side * TRACK / 2 * np.cos(beta), hard * 0.3, 0.16)
# ---- out of the start boxes, wheels spinning: straight pairs, blackest where the car stood
for k in range(22):
    lead = k % 2; o = -1.9 + rnd.normal(0, 0.25) if lead else 1.5 + rnd.normal(0, 0.25); s0 = (27 if lead else 30) + rnd.normal(0, 0.6); far = rnd.uniform(18, 62)
    way = o + (s - s0) * rnd.normal(0, 0.006) + wander(30, 0.08)[0]; hard = rnd.uniform(0.1, 0.3) * np.clip((s - s0) / 0.6, 0, 1) * np.clip(1 - (s - s0) / far, 0, 1) ** 0.8 * np.clip(0.8 + wander(8, 0.25)[0], 0, None)
    for side in (-1, 1): streak(way + side * TRACK / 2, hard, 0.27)

# what lies there: never past the road's painted edge, thinned to a stain where the streaks lie over each other
r = rows[:, None]
heap *= np.clip((right[None] + 0.15 - r) / 0.5, 0, 1) * np.clip((left[None] + 0.15 + r) / 0.5, 0, 1) * np.clip((WIDE / 2 - 0.1 - np.abs(r)) / 0.6, 0, 1)
g = 1 - np.exp(-0.92 * heap.reshape(H, UP, W).mean(1))
print(f'  mean {g.mean():.2f}, in the bend {g[H // 2 - 40:H // 2 + 20, int(300 / LONG * W):int(345 / LONG * W)].mean():.2f}, the blackest {g.max():.2f}')
im = Image.fromarray((g * 255 + 0.5).astype(np.uint8))
out = f'{ROOT}/public/data/riga/drift-rubber.webp'
im.convert('RGB').save(out, quality=82, method=6)
print(f'  {out[len(ROOT) + 1:]}: {os.path.getsize(out) / 1024:.0f} KB')
if len(sys.argv) > 1:
    K = 700; Image.fromarray(np.vstack([np.pad(255 - np.asarray(im)[:, a:a + K], ((0, 4), (0, K - len(range(a, min(W, a + K)))))) for a in range(0, W, K)])).resize((K * 2, 260 * 3)).save(sys.argv[1])
