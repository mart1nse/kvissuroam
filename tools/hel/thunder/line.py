"""Helsinki Thunder's worn racing line and tyre marks (24 Dec 2026): made up as Ahvenisto's are, for no laps are logged in the hidden city.

  python3 tools/hel/thunder/line.py        writes public/data/hel/thunder-line.json; LOOK=x.png a picture of it

After a change of the course (lap.py). By hand on top of the made-up drives: the black marks thirty cars leave on the grid, and
where the race's cars went straight on, locked, towards the tyres or down the escape road. When real laps have been driven:
`node tools/race/lap-lines.mjs fetch` for the city and tools/race/lap-line-bake.py with them, and this file goes.
"""
import math, os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../')
sys.path.insert(0, ROOT + 'tools/race')
from made_line import load_bake, make, ribbons, write
B = load_bake('thunder')
RND = np.random.default_rng(1997)
DAY = '2026-12-24'
# (walls instead of grass: the line keeps 1.7 m from them, no drive comes nearer than 1.35)
used, marks, rs, cs, out = make(B, RND, 48, room=1.7, clear=1.35, day=DAY)
ribbon = ribbons(B, marks)


def at(st, lat):
    """a place at a station, `lat` metres right of the middle"""
    s = float(np.interp(st % B.N, np.arange(B.N + 1), B.SS)); x, z = B.centre(np.array([s])); tx, tz = B.frame(np.array([s]))
    return float(x[0] - tz[0] * lat), float(z[0] + tx[0] * lat)


# the grid's launches: rows 5.4 m apart from 4 m behind the line, three abreast (src/race/grid.js), two streaks a car
for row in range(10):
    for lane in (-2.5, 0, 2.5):
        if RND.random() < 0.3: continue
        s0 = -(4.6 + row * 5.4) / 2; L = RND.uniform(4, 13); dark = RND.uniform(0.2, 0.5); bend = RND.normal(0, 0.25)
        for side in (-0.76, 0.76):
            q = np.linspace(0, 1, max(8, int(L / 0.7))); p = np.array([at(s0 + u * L / 2, lane + side + bend * u * u) for u in q])
            ribbon(p[:, 0], p[:, 1], 0.24, dark * RND.uniform(0.8, 1), 0.6, 4)
# straight on: [station the wheels lock at, metres right of the middle there, metres of it]
for st, lat, L in ((186, 1.5, 26), (188, -0.8, 20), (690, -1.0, 34), (694, 1.6, 24), (786, 2.4, 30), (787, 3.6, 24), (936, 0.4, 24), (1018, 1.2, 26), (1264, -0.6, 30), (1396, 1.0, 26)):
    (x0, z0), (x1, z1) = at(st - 1, lat), at(st + 1, lat); h = math.atan2(x1 - x0, z1 - z0) + RND.normal(0, 0.02)
    hw = float(np.interp((st + np.arange(0, L / 2, 0.5)) % B.N, np.arange(B.N), B.HW).min())
    q = np.arange(0, L, 0.7); x = x0 + np.sin(h) * q; z = z0 + np.cos(h) * q
    # (only as far as it stays 1.3 m inside the walls)
    i = np.array([int(np.argmin((B.P[:, 0] - a) ** 2 + (B.P[:, 1] - b) ** 2)) for a, b in zip(x, z)]); d = np.hypot(B.P[i, 0] - x, B.P[i, 1] - z); n = int(np.argmax(np.r_[d > B.HW[i] - 1.7, True]))
    if n < 12: continue
    for side in (-0.76, 0.76): ribbon(x[:n] + np.cos(h) * side, z[:n] - np.sin(h) * side, 0.22, RND.uniform(0.35, 0.6), 5, 1.5)

write(B, ROOT + 'public/data/hel/thunder-line.json', used, marks, rs, cs, out, DAY)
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
