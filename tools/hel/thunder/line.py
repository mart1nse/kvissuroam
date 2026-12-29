"""Helsinki Thunder's worn racing line and tyre marks, from the laps players drive there (29 Dec 2026; Martin: "perhaps yes use it"; made
up as Ahvenisto's were from 24 Dec until then).

  CITY=helsinki node tools/race/lap-lines.mjs fetch      the drives logged since the last time (a few minutes)
  python3 tools/hel/thunder/line.py        writes public/data/hel/thunder-line.json; LOOK=x.png a picture of it

After a change of the course (lap.py): drives of the old course are no use on the new one (SINCE in tools/race/lap-line-bake.py). That bake makes
the line and the slides' marks; here only the black marks thirty cars leave on the grid go on top, by hand, as a timed lap never stands there.
"""
import base64, json, os, subprocess, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../')
sys.path.insert(0, ROOT + 'tools/race')
from made_line import load_bake, ribbons
subprocess.run([sys.executable, ROOT + 'tools/race/lap-line-bake.py', 'thunder', 'bake'], check=True)
B = load_bake('thunder')
RND = np.random.default_rng(1997)
OUT = ROOT + 'public/data/hel/thunder-line.json'
o = json.load(open(OUT)); marks = o['marks']
rs = np.arange(o['rows']) * o['os']; cs = np.arange(o['cols']) * o['od'] - o['e']; out = np.frombuffer(base64.b64decode(o['band']), np.uint8).reshape(o['rows'], o['cols']) / 255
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
json.dump(o, open(OUT, 'w'), separators=(',', ':'))
print(len(marks), 'marks with the grid\'s')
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
