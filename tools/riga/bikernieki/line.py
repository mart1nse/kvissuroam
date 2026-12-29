"""Biķernieki's worn racing line and tyre marks (24 Dec 2026): made up as Ahvenisto's and Thunder's are, for no laps are logged in a hidden city.

  python3 tools/riga/bikernieki/line.py        writes public/data/riga/bikernieki-line.json; LOOK=x.png a picture of it

After a change of the course (lap.py) or the plan's tyre marks (plan.py). By hand on top of the made-up drives: the grid's launches, and the arcs a
drift or a spin has left where the recordings show them (`tarmac` of kind `tyremarks` in survey/, by metres along the lap and off its middle).
When real laps have been driven: `node tools/race/lap-lines.mjs fetch` for the city and tools/race/lap-line-bake.py with them, and this file goes.
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../')
sys.path.insert(0, ROOT + 'tools/race')
import made_line
from made_line import ease, load_bake, make, ribbons, write
from scipy.sparse.linalg import splu


def quick(A, b, bounds, **_):
    """scipy's lsq_linear for the line of least bend, in a second for its ten minutes on a lap of 3.6 km: which places lie at the road's
    edge is guessed, the rest solved outright, and the guess mended by the push each edge then takes"""
    H, g, (lo, hi) = (A.T @ A).tocsc(), A.T @ b, bounds
    x, mu, was, best = np.zeros(len(lo)), np.zeros(len(lo)), None, (np.inf, None)
    for _ in range(200):
        up, dn = mu + (x - hi) > 0, mu + (x - lo) < 0
        held, free = up | dn, ~(up | dn)
        if was is not None and (up == was[0]).all() and (dn == was[1]).all():
            break
        was = up, dn
        x = np.where(up, hi, np.where(dn, lo, 0.0))
        keep = np.flatnonzero(free)
        x[keep] = splu(H[keep][:, keep]).solve((g - H @ x)[keep])
        mu = np.where(held, g - H @ x, 0.0)
        c = np.clip(x, lo, hi)
        cost = float(np.sum((A @ c - b) ** 2))
        if cost < best[0]:
            best = cost, c
    return type('R', (), {'x': best[1]})


made_line.lsq_linear = quick
B = load_bake('bikernieki')
RND = np.random.default_rng(1966)
DAY = '2026-12-24'
# From the last corner over the start straight to the first right-hander the line is his (29 Dec 2026, Martin, a pink line on the picture from above: "just a
# few touches. the corner before the main sstraight, the main straight itself and then the turnin point to the first corner"), read off it every 10 m
# (metres along the lap, metres right of its middle): wide out of the corner to the kerb on the right by 3440 m, then slowly over to the left, hard by the
# barrier until 200 m and only there across to the kerb inside. HELD are single places after it: outside on the left before the righthander.
DRAWN = [(3370, -2.7), (3380, -2.8), (3390, -1.7), (3400, 0.3), (3410, 1.8), (3420, 3.0), (3430, 4.1), (3440, 4.5), (3450, 4.4),
         (3460, 3.9), (3470, 3.2), (3480, 2.9), (3490, 2.7), (3500, 2.4), (3510, 1.6), (3520, 1.3), (3530, 0.8), (3540, 0.3),
         (3550, -0.1), (3560, -0.4), (3570, -0.8), (3580, -1.2), (3590, -1.3), (3600, -1.5), (3610, -1.8), (3620, -2.2), (3630, -2.4),
         (3640, -2.8), (3650, -3.1), (0, -3.3), (10, -3.5), (20, -3.8), (30, -4.1), (40, -4.4), (50, -4.6), (60, -4.8),
         (70, -5.1), (80, -5.3), (90, -5.4), (100, -5.5), (110, -5.7), (120, -5.9), (130, -6.0), (140, -6.3), (150, -6.6),
         (160, -6.9), (170, -6.6), (180, -6.5), (190, -6.2), (200, -5.7), (210, -4.8), (220, -3.3), (230, -1.4), (240, 0.8),
         (250, 2.8), (260, 4.3), (270, 4.9), (280, 5.0), (290, 5.1), (300, 4.9), (310, 4.6)]
HELD = [(420, -1, 1.4), (436, -1, 1.3)]
used, marks, rs, cs, out = make(B, RND, 48, room=1.3, clear=1.0, day=DAY, near=0.55, held=HELD, drawn=DRAWN)
ribbon = ribbons(B, marks)
# A line one sees (27 Dec 2026; Martin: "also perhaps add the ideal line too?", of a circuit that had one, 8 m wide, its edges lost in the
# damp road's own blotches): whole over the 3 m or so where nearly every car runs, over within a metre to each side, with a faint
# skirt where a few go; four fifths as dark on a straight as where cars brake and turn.
top = np.maximum(out.max(1, keepdims=True), 0.05)
firm = lambda a, b, x: ease((x - a) / (b - a))
hard = B.blur1(firm(0.66, 0.8, top[:, 0]), 14.0, B.OS, 0, True)[:, None]
out = np.maximum(0.35 * out, (0.8 + 0.2 * hard) * B.blur1(firm(0.35, 0.8, out / top), 0.4, B.OD, 1, False))


def at(m, q):
    """a place m metres along the lap (the plan's: a station is 2 m), q right of the middle"""
    s = float(np.interp((m / 2) % B.N, np.arange(B.N + 1), B.SS)); x, z = B.centre(np.array([s])); tx, tz = B.frame(np.array([s]))
    return float(x[0] - tz[0] * q), float(z[0] + tx[0] * q)


# into each bend: pairs of tyre marks along the line where cars brake for it, more of them the tighter it is
mid = (out ** 2 * cs).sum(1) / np.maximum((out ** 2).sum(1), 1e-6); mid = B.blur1(mid, 4.0, B.OS, 0, True); M = len(rs)
lx, lz = B.centre(rs); tx, tz = B.frame(rs); lx, lz = lx - tz * mid, lz + tx * mid
way = np.unwrap(np.arctan2(np.roll(lx, -4) - np.roll(lx, 4), np.roll(lz, -4) - np.roll(lz, 4))); turn = np.abs(np.gradient(way)); turn[:9] = turn[9]; turn[-9:] = turn[-10]
turn = B.blur1(turn, 5.0, B.OS, 0, True)
for i in [i for i in range(M) if turn[i] > 0.007 and turn[i] == turn[np.arange(i - 45, i + 46) % M].max()]:
    for _ in range(int(round(2 + 4 * min(1, turn[i] / 0.03)))):
        L_ = RND.uniform(12, 38); s = np.arange(i - RND.uniform(18, 62) - L_ / 2, i, 0.8)[:int(L_ / 0.8)]; o = RND.normal(0, 0.45); dark = RND.uniform(0.35, 0.8)
        j = np.round(s).astype(int) % M; w = RND.uniform(0.68, 0.76); x, z = B.centre(np.mod(s, B.LEN)); fx, fz = B.frame(np.mod(s, B.LEN))
        for side in (-w, w):
            q = mid[j] + o + side
            ribbon(x - fz * q, z + fx * q, 0.21, dark * RND.uniform(0.75, 1), 5, 3)

# the grid's launches: two staggered columns (src/race/grid.js), two streaks a car
for row in range(12):
    for col, q0 in ((0, -3.0), (6, 4.5)):
        if RND.random() < 0.25: continue
        m0 = -(6 + row * 12 + col); L_ = RND.uniform(5, 16); dark = RND.uniform(0.18, 0.42); bend = RND.normal(0, 0.3)
        for side in (-0.74, 0.74):
            u = np.linspace(0, 1, max(8, int(L_ / 0.7))); p = np.array([at(m0 + v * L_, q0 + side + bend * v * v) for v in u])
            ribbon(p[:, 0], p[:, 1], 0.23, dark * RND.uniform(0.8, 1), 0.6, 4)
# where the recordings show rubber: pairs of arcs that leave their bend's inside and swing out
seen = json.load(open(os.path.join(HERE, 'marks.json')))         # (tools/riga/bikernieki/plan.py)
for m0, m1, q0, q1, dark in seen['tyremarks']:
    for _ in range(max(1, int((m1 - m0) / 26))):
        a = RND.uniform(m0, m1); L_ = RND.uniform(12, min(46, max(14, m1 - m0))); s0, s1 = RND.uniform(q0, q1, 2); bow = RND.normal(0, 0.12) * L_ / 6; w = RND.uniform(0.9, 1.7)
        u = np.linspace(0, 1, max(10, int(L_ / 0.8)))
        for side in (-0.5, 0.5):
            q = np.clip(s0 + (s1 - s0) * u + bow * 4 * u * (1 - u) + side * w * (0.6 + 0.4 * u), q0 - 0.3, q1 + 0.3)
            p = np.array([at(a + v * L_, k) for v, k in zip(u, q)])
            ribbon(p[:, 0], p[:, 1], 0.2, (0.22 + 0.4 * dark) * RND.uniform(0.7, 1.05), 4, 4)

# sealed cracks: thin dark seams that wander along the road or across it, a few of them forking
for m0, m1, q0, q1, dark in seen['cracks']:
    wide, long = abs(q1 - q0), m1 - m0; across = wide > long
    for _ in range(max(1, int(min(6, (long / 14 if not across else 1) * max(1, wide / 3))))):
        L_ = wide if across else RND.uniform(min(long, 8), min(long, 34)); n = max(8, int(L_ / 0.7)); u = np.linspace(0, 1, n)
        w = np.cumsum(RND.normal(0, 0.09, n)); w -= np.linspace(w[0], w[-1], n) * 0.8
        if across: p = np.array([at((m0 + m1) / 2 + k, q0 + v * wide) for v, k in zip(u, w)])
        else:
            a = RND.uniform(m0, max(m0 + 0.1, m1 - L_)); s0 = RND.uniform(q0, q1); p = np.array([at(a + v * L_, float(np.clip(s0 + k, q0, q1))) for v, k in zip(u, w)])
        ribbon(p[:, 0], p[:, 1], 0.07, 0.5 + 0.3 * abs(dark), 0.6, 0.6)

write(B, ROOT + 'public/data/riga/bikernieki-line.json', used, marks, rs, cs, out, DAY)
if os.environ.get('LOOK'):
    from PIL import Image, ImageDraw
    X0, Z0 = B.P.min(0) - 20; W, H = B.P.max(0) + 20 - np.array([X0, Z0]); k = 2.0
    I = Image.new('RGB', (int(W * k), int(H * k)), (190, 186, 196)); d = ImageDraw.Draw(I, 'RGBA')
    x, z = B.centre(rs); tx, tz = B.frame(rs)
    for j, c in enumerate(cs):
        for i in range(len(rs)):
            if out[i, j] > 0.03: d.point(((x[i] - tz[i] * c - X0) * k, (z[i] + tx[i] * c - Z0) * k), fill=(40, 38, 46, int(170 * out[i, j])))
    for m in marks:
        q = np.array(m[1:], float).reshape(-1, 4)
        for u, v in zip(q[:-1], q[1:]): d.line([((u[0] / 100 + B.P[0, 0] - X0) * k, (u[1] / 100 + B.P[0, 1] - Z0) * k), ((v[0] / 100 + B.P[0, 0] - X0) * k, (v[1] / 100 + B.P[0, 1] - Z0) * k)], fill=(30, 28, 34, int(2.2 * v[3])), width=1)
    I.save(os.environ['LOOK'])
