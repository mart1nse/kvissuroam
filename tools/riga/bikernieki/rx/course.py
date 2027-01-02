"""The course of the Biķernieki rallycross track (tools/riga/bikernieki/README.md, "The rallycross track").

    python3 tools/riga/bikernieki/rx/course.py [look.jpg rgb.tif]

LINE is its middle, corner by corner the way it is driven, read off the air photo of the year it was graded in and set right by the three
recordings; for each point the half widths to the left and to the right, metres; the first bend is laid between its two painted borders (FIRST). The real lap is 1,294 m by the organisers' sheet, this one 1,312.
Writes src/race/bikrx.json (a point a metre with both borders, as src/race/rxrules.js wants a course; two checkpoints, spawn), src/race/bikrxline.json and src/world/riga/bikrx-shape.json (both borders at each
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


# The first bend goes through the loop that the drift course shares with it, not over the short link of LINE (Martin, 2 Jan 2027, of a whole audit of this corner; all three of his
# recordings drive it so): off the start straight past the pit wall's end, round the near wall's end and north between the kerb of the two greens and the access road. LINE keeps its
# points over the short link for one reason: every station from the last of FIRST on stays where it was, to the last figure. The two borders here are what is painted and built there, off the
# photo of 2016 and the drone's film of 2023 laid on it by its white paint; WAY is only where the search for the middle between them begins.
FIRST = (10, 108)      # the stations of LINE's course between which it lies
LEFT = [(7907.1, -1523.5), (7904.6, -1529.5), (7902.6, -1532.2), (7899.5, -1532.7), (7893, -1529.8), (7885, -1525.9), (7876.5, -1523.7), (7870, -1523.4), (7864.5, -1524.7), (7860, -1526.9),      # round the pit wall's end, along the painted line before the loop's wall
        (7856, -1530.1), (7852.6, -1534.3), (7850.2, -1538.8), (7848.6, -1543.8), (7847.7, -1548.7), (7847.6, -1553.5), (7848.5, -1560), (7850.3, -1567.5), (7852, -1574.5), (7853.2, -1580.5), (7853.9, -1587),
        (7854.3, -1593.8), (7854.9, -1601.2), (7855.3, -1606), (7854.7, -1613.3), (7852.8, -1622.2), (7851.1, -1628.1), (7848.9, -1636.5), (7846.2, -1644.0), (7843.61, -1652.55)]      # over the access road's mouth and along the west wall
RIGHT = [(7930.6, -1516), (7927.3, -1519.6), (7890.6, -1555.4),                                          # the line slanting over the start straight to the near wall's far end
         (7884.2, -1552.6), (7878.2, -1550), (7873.7, -1546.6), (7870.1, -1544.9), (7866, -1543.9), (7862.6, -1544.1), (7860.2, -1545.6), (7859.2, -1547.7), (7859.7, -1551),      # the near wall, half a metre off, and its round end
         (7861.4, -1557.7), (7864.7, -1577.9),                                                            # the lower green's kerb
         (7865.0, -1584.0), (7865.9, -1588.1), (7868.7, -1607.7),                                         # over the side road's mouth, the upper green's one straight kerb (his yellow line)
         (7869.4, -1615), (7869.7, -1619.6), (7869.3, -1626.5),                                           # the painted curve over to the stands' side
         (7866.71, -1635.39), (7865.86, -1637.16), (7865.03, -1638.93), (7864.18, -1640.7), (7863.34, -1642.46), (7862.53, -1644.24), (7861.77, -1646.03), (7861.0, -1647.79), (7860.19, -1649.5),
         (7859.37, -1651.2), (7858.53, -1652.93), (7857.66, -1654.73), (7856.77, -1656.59), (7855.87, -1658.45), (7854.98, -1660.28), (7854.07, -1662.08), (7853.18, -1663.88), (7852.31, -1665.69),
         (7851.46, -1667.53)]                                                                             # 0.6 m inside the circuit's own border there, which is the kerb
WAY = [(7922.3, -1513.1), (7911, -1529), (7899, -1540), (7885, -1539.5), (7870, -1537), (7858, -1535), (7853.5, -1541), (7854.5, -1557), (7858.5, -1577), (7860, -1590), (7861.5, -1607), (7860, -1625),
       (7855, -1643)]

SPAWN = 1159         # m: where a car is put for the lap, 154 m before the line, ahead of the last hairpin (100 m further back since 30 Dec 2026, Martin)
CHECKPOINTS = [436, 874]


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
    L, R = P - NR * W[:, :1], P + NR * W[:, 1:]
    return through((L + R) / 2, L, R)


def even(p, step):
    p = np.asarray(p, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    a = np.linspace(0, s[-1], max(2, round(s[-1] / step)) + 1)
    return np.c_[np.interp(a, s, p[:, 0]), np.interp(a, s, p[:, 1])]


def soft(p, times):
    p = p.copy()
    for _ in range(times):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p


def reach(p, d, line):
    """Metres from p along d to the line (nan: it is not met)."""
    a, b = line[:-1], np.diff(line, axis=0)
    q, den = a - p, d[0] * b[:, 1] - d[1] * b[:, 0]
    den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    t, u = (q[:, 0] * b[:, 1] - q[:, 1] * b[:, 0]) / den, (q[:, 0] * d[1] - q[:, 1] * d[0]) / den
    ok = (u >= -1e-6) & (u <= 1 + 1e-6) & (t > -1.5)
    return t[ok].min() if ok.any() else np.nan


def through(M, L, R):
    """The course with its first bend through the loop: M, L, R at each station. A middle is moved square to itself until it lies between the two borders."""
    a, b = FIRST
    left, right = (soft(even(np.vstack([B[a - 3:a + 1], line, B[b:b + 4]]), 0.5), 6) for B, line in ((L, LEFT), (R, RIGHT)))
    mid = even(np.vstack([M[a], WAY, M[b]]), STEP)

    def across(mid):
        q = np.vstack([M[a - 1], mid, M[b + 1]])
        T = q[2:] - q[:-2]
        T /= np.linalg.norm(T, axis=1)[:, None]
        N = np.c_[-T[:, 1], T[:, 0]]
        d = np.array([[reach(p, -n, left), reach(p, n, right)] for p, n in zip(mid, N)])
        return N, np.where(d > 30, np.nan, d)

    for k in range(300):                          # (first with the middle itself evened, so it gets round the wall's end whole, then by the distances alone, until it stands square)
        N, d = across(mid)
        ok, i = np.isfinite(d).all(1), np.arange(len(mid))
        d = np.c_[[np.interp(i, i[ok], d[ok, side]) for side in (0, 1)]].T
        mid = mid + N * gaussian_filter1d((d[:, 1] - d[:, 0]) / 2, 1, mode='nearest')[:, None] * (0.5 if k < 120 else 0.35)
        mid[0], mid[-1] = M[a], M[b]
        mid = even(soft(mid, 3) if k < 120 else mid, STEP)
    N, d = across(mid)
    assert np.isfinite(d).all()
    # where it turns tighter than it is wide the stations' ends would fall over one another on the inside: each border's places are evened along it, and the middles between them set 2 m apart again
    i, sides = np.arange(len(mid)), []
    whole = np.clip(np.minimum(i, i[::-1]) / 6, 0, 1)
    for line, p in ((left, mid - N * d[:, :1]), (right, mid + N * d[:, 1:])):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
        q = np.array([s[:-1][k] + t for k, t in (foot(v, line) for v in p)])
        sides.append((line, s, q + whole * (gaussian_filter1d(q, 4, mode='nearest') - q)))
    u = np.linspace(0, len(mid) - 1, 20 * len(mid))
    on = lambda u: [np.c_[[np.interp(np.interp(u, i, q), s, line[:, k]) for k in (0, 1)]].T for line, s, q in sides]
    far = np.r_[0, np.cumsum(np.hypot(*np.diff(sum(on(u)) / 2, axis=0).T))]
    l, r = on(np.interp(np.linspace(0, far[-1], len(mid)), far, u))
    wide, step = np.hypot(*(r - l).T), [np.hypot(*np.diff(e, axis=0).T).min() for e in (l, r)]
    print(f'first bend: {len(mid)} stations of {far[-1] / (len(mid) - 1):.3f} m for {b - a + 1}, {wide.min():.1f} to {wide.max():.1f} m wide, its borders\' least steps {step[0]:.2f} and {step[1]:.2f} m')
    put = lambda old, new: np.vstack([old[:a], new, old[b + 1:]])
    return put(M, (l + r) / 2), put(L, l), put(R, r)


def foot(p, line):
    """The piece of the line nearest to p, and the metres along it."""
    a, v = line[:-1], np.diff(line, axis=0)
    far = np.hypot(*v.T)
    t = np.clip(((p - a) * v).sum(1) / far ** 2, 0, 1)
    k = int(np.argmin(np.hypot(*(a + v * t[:, None] - p).T)))
    return k, t[k] * far[k]


def main():
    M, L, R = course()
    hw = np.hypot(*(R - L).T) / 2
    n = len(M)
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
    lap = {'name': 'Bikernieki RX', 'length': round(float(far), 1), 'pts': fine(M), 'L': fine(L), 'R': fine(R), 'finish': 0, 'checkpoints': CHECKPOINTS, 'spawn': SPAWN}
    json.dump(lap, open(f'{ROOT}/src/race/bikrx.json', 'w'), separators=(',', ':'))
    # the same lap a point every 6 m, for telling which track a drive was on (src/race/trackpick.js, tools/track-heights.mjs)
    short = {'length': round(float(far)), 'pts': [[round(x, 1), round(z, 1)] for x, z in lap['pts'][::6]]}
    json.dump(short, open(f'{ROOT}/src/race/bikrxline.json', 'w'), separators=(',', ':'))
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
