"""The course of the Biķernieki rallycross track (tools/riga/bikernieki/README.md, "The rallycross track").

    python3 tools/riga/bikernieki/rx/course.py [look.jpg rgb.tif]

LINE is its middle, corner by corner the way it is driven, read off the air photo of the year it was graded in and set right by the three
recordings; for each point the half widths to the left and to the right, metres. The real lap is 1,295 m by the works teams' own track sheet.
Writes src/race/bikrx.json (a point a metre with both borders, as src/race/rxrules.js wants a course; two checkpoints, spawn) and src/world/riga/bikrx-shape.json (both borders at each
station; ground.py puts the heights in). With a name it draws the course over the photo to look at.
"""
import json
import os
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator, splev, splprep
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f'{HERE}/../../../..')
STEP = 2.0
# x, z, metres to the left border, metres to the right border
LINE = [
    (7937.97, -1480.69, 9.0, 9.0),     # the line under the beam
    (7922.3, -1513.1, 9.0, 9.0),
    (7906.2, -1545.3, 8.5, 8.5),
    (7895.5, -1566.0, 7.0, 6.5),
    (7885, -1579.0, 4.8, 5.5),         # left onto the short link
    (7873.5, -1582.3, 4.3, 4.3),
    (7863.5, -1587, 4.3, 4.2),         # right again up to the straight by the stand
    (7858.8, -1598, 4.8, 4.6),
    (7857.5, -1613, 6.0, 5.4),
    (7855.3, -1634, 6.4, 6.4),
    (7849, -1658, 6.4, 6.4),
    (7836.4, -1684.7, 6.7, 6.7),
    (7825, -1706.5, 6.5, 6.8),
    (7814, -1724, 5.6, 6.6),           # left onto the road through the wood
    (7800.5, -1733.6, 4.8, 5.4),
    (7787, -1735.4, 4.4, 4.6),
    (7770, -1731.8, 4.3, 4.4),
    (7750, -1725.4, 4.1, 4.1),
    (7730, -1719.4, 4.1, 4.1),
    (7700, -1715.6, 4.1, 4.1),
    (7680, -1713, 4.2, 4.2),
    (7664, -1708, 4.8, 4.8),           # the hairpin round the wood's corner
    (7654.6, -1700.3, 5.2, 4.8),
    (7652.2, -1689.6, 5.6, 4.4),
    (7657.6, -1680.6, 5.6, 4.4),         # (the circuit's tyres and wall stand close outside)
    (7667.4, -1675.6, 5.5, 5.0),         # the pale bed begins
    (7679, -1672.2, 5.5, 5.5),
    (7694, -1666, 5.5, 5.5),
    (7709, -1652, 5.8, 5.8),
    (7717, -1634, 6.0, 6.0),
    (7715, -1615, 6.0, 6.0),
    (7705, -1599, 5.8, 5.8),
    (7693, -1585, 5.5, 5.5),
    (7685, -1568, 5.5, 5.5),
    (7684, -1548, 5.5, 5.5),
    (7688, -1520, 5.5, 5.5),
    (7692, -1490, 5.5, 5.5),
    (7696, -1460, 5.5, 5.5),
    (7699, -1430, 5.5, 5.5),
    (7702, -1407, 5.8, 5.8),           # left round the tip of the wood
    (7710.5, -1391, 6.0, 6.0),
    (7724.5, -1386, 6.0, 6.0),
    (7737, -1394, 6.0, 6.0),
    (7741, -1411, 5.8, 5.8),
    (7739.5, -1435, 5.5, 5.5),
    (7738, -1465, 5.5, 5.5),
    (7740.5, -1486, 5.5, 5.5),         # right, on tarmac, into the south lane
    (7752.5, -1498, 5.5, 5.5),
    (7771, -1499.3, 5.4, 5.4),
    (7790, -1496.8, 5.3, 5.3),
    (7815, -1492.5, 5.3, 5.3),
    (7845, -1487, 5.4, 5.4),
    (7864, -1481.3, 5.8, 5.4),
    (7876.5, -1469.5, 6.0, 5.4),       # right again, over the tarmac behind the pits
    (7884, -1452, 5.8, 5.4),
    (7892, -1431, 5.8, 5.6),
    (7901.5, -1412.5, 6.0, 6.0),
    (7915.5, -1402.6, 6.2, 6.0),       # left round the nose of the pit wall
    (7934, -1401, 6.4, 6.0),
    (7951.5, -1406, 6.6, 6.0),
    (7963.5, -1418, 7.4, 6.6),
    (7964, -1434, 8.8, 7.0),
    (7955.5, -1450, 9.0, 8.0),
    (7947, -1463, 9.0, 8.8),
]


SPAWN = 1129         # m: where a car is put for the lap, 154 m before the line, ahead of the last hairpin (100 m further back since 30 Dec 2026, Martin)


def course():
    a = np.array(LINE)
    p = np.r_[a, a[:1]]
    tck, u = splprep(p[:, :2].T, s=len(p) * 0.35, per=1, k=3)
    t = np.linspace(0, 1, 20001)
    q = np.array(splev(t, tck)).T
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = round(s[-1] / STEP)
    at = np.arange(n) * s[-1] / n
    P = np.c_[np.interp(at, s, q[:, 0]), np.interp(at, s, q[:, 1])]
    su = np.interp(u, t, s)
    W = np.c_[[gaussian_filter1d(PchipInterpolator(su, p[:, k])(at), 1.5, mode='wrap') for k in (2, 3)]].T
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    NR = np.c_[-T[:, 1], T[:, 0]]                 # (x right, z down: to the right of the way driven)
    return P, W, NR, s[-1]


def main():
    P, W, NR, length = course()
    L, R = P - NR * W[:, :1], P + NR * W[:, 1:]
    M, hw = (L + R) / 2, W.sum(1) / 2
    n = len(P)
    far = np.hypot(*(np.roll(M, -1, 0) - M).T).sum()
    v, b = np.roll(M, -3, 0) - M, M - np.roll(M, 3, 0)
    turn = np.arctan2(b[:, 0] * v[:, 1] - b[:, 1] * v[:, 0], (b * v).sum(1))
    rad = 6 / np.maximum(np.abs(gaussian_filter1d(turn, 1.5, mode='wrap')), 1e-3)
    print(f'{n} stations, {far:.1f} m; tightest {rad.min():.1f} m, width {2 * hw.min():.1f} to {2 * hw.max():.1f}')
    on = rad < 60
    k0 = int(np.argmin(on))
    start = None
    for j in range(k0, k0 + n + 1):
        i = j % n
        if on[i] and start is None:
            start = j
        if not on[i] and start is not None:
            q = np.arange(start, j) % n
            print(f"  {'R' if turn[q].mean() > 0 else 'L'} point {start % n}-{j % n}, tightest {rad[q].min():.0f} m at {tuple(np.round(M[q[rad[q].argmin()]]).astype(int))}")
            start = None
    fine = lambda V: np.round(metres(V), 2).tolist()
    lap = {'name': 'Bikernieki RX', 'length': round(float(far), 1), 'pts': fine(M), 'L': fine(L), 'R': fine(R), 'finish': 0, 'checkpoints': [428, 856], 'spawn': SPAWN}
    json.dump(lap, open(f'{ROOT}/src/race/bikrx.json', 'w'), separators=(',', ':'))
    f = f'{ROOT}/src/world/riga/bikrx-shape.json'
    was = json.load(open(f)) if os.path.exists(f) else {}
    kept = {k: v for k, v in was.items() if k not in 'LR' and len(v) == n}                  # (the heights and tilts ground.py put there)
    json.dump({'L': np.round(L, 2).tolist(), 'R': np.round(R, 2).tolist(), 'y': [6.5] * n, **kept}, open(f, 'w'), separators=(',', ':'))
    if len(sys.argv) > 2:
        look(sys.argv[1], sys.argv[2], L, R, M)


def metres(V):
    """the stations of 2 m and a point half way between each two, on the curve through its neighbours"""
    half = (9 * (V + np.roll(V, -1, 0)) - np.roll(V, 1, 0) - np.roll(V, -2, 0)) / 16
    return np.stack([V, half], 1).reshape(-1, 2)


def look(out, tif, L, R, M):
    import rasterio
    from PIL import Image, ImageDraw
    from rasterio.windows import Window
    x0, z0, x1, z1, k = 7630, -1755, 8010, -1365, 5
    with rasterio.open(tif) as f:
        a = f.read([1, 2, 3], window=Window((x0 - 6500) / .25, (z0 + 3000) / .25, (x1 - x0) / .25, (z1 - z0) / .25)).transpose(1, 2, 0)
    im = Image.fromarray(a).resize(((x1 - x0) * k, (z1 - z0) * k))
    d = ImageDraw.Draw(im)
    for q, c in ((L, (0, 255, 255)), (R, (255, 60, 200)), (M, (255, 255, 0))):
        d.line([((x - x0) * k, (z - z0) * k) for x, z in [*q, q[0]]], fill=c, width=2)
    for i in range(0, len(M), 25):
        d.text(((M[i, 0] - x0) * k, (M[i, 1] - z0) * k), str(i), fill=(255, 0, 0))
    im.save(out, quality=88)


if __name__ == '__main__':
    main()
