"""The Helsinki Thunder lap for the game, from the course's two edges (tools/hel/thunder/course.json).

    python3 tools/hel/thunder/lap.py [heights.npz]

course.json is the 1997 street circuit drawn over Helsinki's own air photo of that year (0.25 m), its corners and its last chicane put
where today's houses leave room (README.md here): L and R the driver's left and right edge, where the concrete stood, in game metres.
Writes src/race/thunder.json (the lap as every city's: points every 2 m half way between the edges, half widths, two checkpoints, the
spawn) and src/world/hel/thunder-shape.json (both edges at each station, its height and its tilt once the squares' ground is made).
"""
import json
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LineString

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
c = json.load(open(os.path.join(HERE, 'course.json')))
LL, RR = (LineString(np.r_[np.array(c[k]), np.array(c[k][:1])]) for k in 'LR')
STEP, REACH = 2.0, 24.0


def even(p):
    """The closed line p again with a point every STEP metres."""
    q = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = round(s[-1] / STEP); t = np.arange(n) * s[-1] / n; return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]


def right_of(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; t = gaussian_filter1d(t, 1.0, axis=0, mode='wrap'); t /= np.linalg.norm(t, axis=1)[:, None]; return np.c_[-t[:, 1], t[:, 0]]


def hits(p, n, line):
    """How far each station's square line goes to an edge."""
    out = np.zeros(len(p))
    for i, (a, d) in enumerate(zip(p, n)):
        g = LineString([a, a + d * REACH]).intersection(line); P = [q for q in ([g] if g.geom_type == 'Point' else getattr(g, 'geoms', [])) if q.geom_type == 'Point']
        out[i] = min((np.hypot(q.x - a[0], q.y - a[1]) for q in P), default=np.nan)
    bad = np.isnan(out); x = np.arange(len(p)); out[bad] = np.interp(x[bad], x[~bad], out[~bad]); return out


mid = even(np.array(c['mid']))
for _ in range(6):
    n = right_of(mid); r, l = hits(mid, n, RR), hits(mid, -n, LL); m = mid + n * ((r - l) / 2)[:, None]; k = int(np.argmin(np.hypot(*(m - mid[0]).T)))
    mid = even(np.c_[gaussian_filter1d(m[:, 0], 0.8, mode='wrap'), gaussian_filter1d(m[:, 1], 0.8, mode='wrap')])
n = right_of(mid); r, l = hits(mid, n, RR), hits(mid, -n, LL); hw = np.minimum(r, l); N = len(mid)
L, R = mid - n * l[:, None], mid + n * r[:, None]; length = float(np.hypot(*(np.roll(mid, -1, 0) - mid).T).sum())


def lonely(i):
    """How far a station is from every other stretch of the lap."""
    k = np.abs(((np.arange(N) - i + N // 2) % N) - N // 2); return float(np.hypot(*(mid[k > 40] - mid[i]).T).min())


cps = [max(range(a - 90, a + 90), key=lonely) for a in (N // 4, 3 * N // 4)]
lap = {'name': 'Helsinki Thunder', 'length': round(length, 1), 'pts': np.round(mid, 2).tolist(), 'hw': np.round(hw, 2).tolist(), 'checkpoints': cps, 'spawn': N - 22}
json.dump(lap, open(f'{ROOT}/src/race/thunder.json', 'w'), separators=(',', ':'))
shape = {'L': np.round(L, 2).tolist(), 'R': np.round(R, 2).tolist()}
if len(sys.argv) > 1:
    g = np.load(sys.argv[1]); H, x0, z0, st = g['h'], float(g['x0']), float(g['z0']), float(g['step'])
    def at(q):
        u, v = (q[:, 0] - x0) / st, (q[:, 1] - z0) / st; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b
    y = at(mid)
    # (the height model has today's bridges over the road as ground: three footbridges, the viaduct with the metro, the station with
    # its viaducts. The road under them is taken straight from one side to the other)
    for a, b in ((109, 121), (308, 317), (638, 650), (766, 790), (1046, 1076)): y[a:b + 1] = np.linspace(y[a], y[b], b - a + 1)
    shape['y'] = np.round(y, 3).tolist()
os.makedirs(f'{ROOT}/src/world/hel', exist_ok=True); json.dump(shape, open(f'{ROOT}/src/world/hel/thunder-shape.json', 'w'), separators=(',', ':'))
w = np.hypot(*(R - L).T); v = np.roll(mid, -4, 0) - mid; u = mid - np.roll(mid, 4, 0); a = np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1)); rad = 8 / np.maximum(np.abs(a), 1e-3)
print(f'{N} stations, {length:.1f} m, width {w.min():.1f} / {np.median(w):.1f} / {w.max():.1f}, checkpoints {cps} ({lonely(cps[0]):.0f}, {lonely(cps[1]):.0f} m from the rest)')
print('tightest', sorted({round(float(q), 1) for q in rad})[:6], ' first points', mid[:2].round(1).tolist(), ' uneven sides', float(np.abs(r - l).max().round(2)), 'at', int(np.argmax(np.abs(r - l))))
corner = [i for i in range(N) if rad[i] < 45 and rad[i] == rad[np.arange(i - 8, i + 9) % N].min()]; print('corners', [(i, round(float(rad[i])), 'R' if a[i] > 0 else 'L') for i in corner])
