"""The rubber on Biķernieki's drift course: public/data/riga/drift-rubber.webp (Martin, 1 Jan 2027: "investigate every small detail"; the way of
tools/fin/ahvenisto-drift-rubber.py, whose streaks these are).

    python3 tools/riga/bikernieki/drift/rubber.py [look.png]        (numpy, scipy, Pillow; after course.py; some seconds)

What the four recordings show: pairs out of the start, then black that swings over to the outside of each bend, where the zones are, and back across the
road where a car changes over; broad arcs over all the square and right round the loop, blackest a car's width from its wall, grey between.
In the loop's clipping zone, between its white line and the concrete, it is half as black: single lines beside the wall, a pale strip along the rubber heaped
at its foot, and a hand's breadth behind the white line dust and dragged paint (Martin's stills of 2 Jan 2027).
One picture as there: a column is LONG / W m of the way, a row WIDE / H m across it; src/world/driftrubber.js lays it on the road."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import corner as C
LONG, WIDE, W, H, UP = 560.0, 22.0, 1408, 352, 3          # (the concrete stands 10.1 m from the course's middle at the most)
# along the course: the black's middle and half its width, m, + to the right (the zones' places; frames of the recordings between them)
BAND = [(0, 0, 2), (30, -0.5, 2.0), (50, -1.9, 2.1), (75, -2.6, 2.1), (100, -2.9, 2.1), (130, -2.5, 2.3), (152, 0.0, 2.6), (175, 2.2, 2.2), (200, 2.5, 2.1), (222, 0.8, 2.7), (247, -1.8, 2.7), (270, 0.6, 3.6),
        (294, 3.6, 2.9), (320, 3.7, 2.6), (344, 4.3, 2.7), (364, 1.0, 3.2), (388, -2.6, 2.7), (402, -1.6, 2.8), (420, 0.4, 2.6), (446, 1.3, 2.6), (471, 4.0, 3.0), (490, 4.3, 3.0), (506, 2.9, 3.2), (520, 2.6, 3.4), (560, 0.4, 3.2)]
BLACK = [(0, 0), (40, 0), (56, 0.35), (80, 0.85), (135, 0.95), (152, 0.7), (180, 0.95), (205, 0.95), (225, 0.75), (250, 0.95), (300, 1.05), (345, 1.0), (362, 0.75), (388, 1.0), (410, 0.8), (440, 0.72), (512, 0.72), (522, 0.6), (545, 0.1), (560, 0)]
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

# the loop's concrete: how far to the right of the course's middle it stands at each column, and which metre of it that is (../corner.py's LOOP); none elsewhere
mids = lambda v: np.c_[np.interp(v, at, M[:len(at), 0]), np.interp(v, at, M[:len(at), 1])]
way = mids(np.minimum(s + 6, at[-1])) - mids(np.maximum(s - 6, 0)); way /= np.maximum(np.hypot(*way.T), 1e-6)[:, None]
here, out_ = mids(s), np.c_[-way[:, 1], way[:, 0]]
A, B = C.LOOP[:-1], np.diff(C.LOOP, axis=0); run = np.r_[0, np.cumsum(np.hypot(*B.T))]
wall, metre = np.full(W, np.nan), np.full(W, np.nan)
for i in np.nonzero((s > D['fork'] + 20) & (s < at[-1]))[0]:
    o, e = out_[i], A - here[i]; den = o[0] * B[:, 1] - o[1] * B[:, 0]; den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    far, k = (e[:, 0] * B[:, 1] - e[:, 1] * B[:, 0]) / den, (e[:, 0] * o[1] - e[:, 1] * o[0]) / den
    ok = np.nonzero((far > 0) & (far < WIDE / 2) & (k >= 0) & (k <= 1))[0]
    if len(ok): j = ok[np.argmin(far[ok])]; wall[i], metre[i] = far[j], run[j] + k[j] * np.hypot(*B[j])
in_zone = np.nan_to_num(np.clip((metre - C.ZONE_OFF[0][0] + 0.5) / 2.5, 0, 1) * np.clip((C.ZONE_OFF[-1][0] + 3 - metre) / 4, 0, 1))
off = np.nan_to_num(wall, nan=99.0)                                     # (99: no wall)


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

# ---- round the loop: broad arcs all over its road, from whoever cut in by the inside edge and was carried out to the wall, each its own way, so told by metres from the wall, whose
# bend is even (his stills from the wall's end: hardly a hand of that road is bare, a few single arcs the blackest of all)
have = off < 50; foot = gaussian_filter1d(np.interp(s, s[have], off[have]), 5)
white = np.interp(np.nan_to_num(metre, nan=-9.0), *zip(*C.ZONE_OFF)) * in_zone     # (the white line stands so far from it; none past the zone's end)
for k in range(120):
    d = np.interp(s, [400, 432, rnd.uniform(452, 466), rnd.uniform(474, 492), 508, 536], [rnd.uniform(3, 9), rnd.uniform(1.6, 8.5), *(2.3 + 14 * rnd.beta(1.15, 1.7, 2)), 0.9 + 7.5 * rnd.uniform() ** 1.3, rnd.uniform(1.5, 11)])
    way = foot - gaussian_filter1d(np.maximum(gaussian_filter1d(d, 20), white + 0.8) + wander(30, 0.16)[0], 9)
    hard = (0.12 + 0.55 * rnd.uniform() ** 3) * (1 if k % 8 else 2.4) * np.clip(0.75 + wander(15, 0.4)[0], 0, None) * np.clip((s - rnd.uniform(402, 474)) / 9, 0, 1) * np.clip((rnd.uniform(470, 534) - s) / 12, 0, 1)
    for side in (-1, 1): streak(way + side * rnd.uniform(0.5, 0.62), hard * rnd.uniform(0.6, 1.1), rnd.uniform(0.28, 0.5))

# ---- in the loop's clipping zone: a rear wheel now and then, along the wall for some metres each
for k in range(120):
    a0 = rnd.uniform(-6, 78); long = rnd.uniform(6, 30); o = off - np.clip(1.15 + rnd.normal(0, 0.45) + wander(26, 0.12)[0], 0.62, 2.3)
    m = np.nan_to_num(metre, nan=-99.0) - C.ZONE_OFF[0][0]; hard = rnd.uniform(0.15, 1.0) ** 1.4 * 0.75 * np.clip((m - a0) / 3, 0, 1) * np.clip((a0 + long - m) / 5, 0, 1) * np.clip(0.8 + wander(7, 0.3)[0], 0, None)
    streak(np.where(off < 50, o, 99.0), hard, rnd.uniform(0.18, 0.3))

# what lies there: never past the road's painted edge (in the zone: the rubber at the concrete's foot), thinned to a stain where the streaks lie over each other
r = rows[:, None]
by = np.maximum(in_zone, np.nan_to_num(np.clip((metre - 100) / 5, 0, 1) * np.clip((140 - metre) / 8, 0, 1)))      # (and to its foot past the zone's end, where the cars come off it)
to = right * (1 - by) + np.where(off < 50, off - 0.42, 0) * by
heap *= np.clip((to[None] + 0.15 - r) / 0.5, 0, 1) * np.clip((left[None] + 0.15 + r) / 0.5, 0, 1) * np.clip((WIDE / 2 - 0.1 - np.abs(r)) / 0.6, 0, 1)
from_wall, line = off[None] - r, np.interp(np.nan_to_num(metre), *zip(*C.ZONE_OFF))[None]
grain = np.clip(1 + gaussian_filter1d(gaussian_filter1d(rnd.normal(size=heap.shape), 2.2, axis=0), 1.1, axis=1) * 1.6, 0.3, 1.7)
inside = np.clip((line - from_wall) / 0.12, 0, 1)                       # (behind the white line: thinner all over, bare in the dust beside it, pale along the heap)
thin = 0.8 * (1 - 0.6 * np.exp(-((line - 0.3 - from_wall) / 0.2) ** 2) * grain) * (1 - 0.5 * np.exp(-((from_wall - 0.66) / 0.13) ** 2) * grain)
heap *= 1 - in_zone[None] * inside * (1 - np.clip(thin, 0, 1))
g = 1 - np.exp(-0.92 * heap.reshape(H, UP, W).mean(1))
print(f'  mean {g.mean():.2f}, in the bend {g[H // 2 - 40:H // 2 + 20, int(300 / LONG * W):int(345 / LONG * W)].mean():.2f}, in the loop {g[H // 2 - 48:H // 2 + 96, int(460 / LONG * W):int(495 / LONG * W)].mean():.2f}, the blackest {g.max():.2f}')
im = Image.fromarray((g * 255 + 0.5).astype(np.uint8))
out = f'{ROOT}/public/data/riga/drift-rubber.webp'
im.convert('RGB').save(out, quality=82, method=6)
print(f'  {out[len(ROOT) + 1:]}: {os.path.getsize(out) / 1024:.0f} KB')
if len(sys.argv) > 1:
    K = 700; Image.fromarray(np.vstack([np.pad(255 - np.asarray(im)[:, a:a + K], ((0, 4), (0, K - len(range(a, min(W, a + K)))))) for a in range(0, W, K)])).resize((K * 2, 260 * 3)).save(sys.argv[1])
