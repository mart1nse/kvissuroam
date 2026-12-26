"""The Helsinki Thunder lap for the game, from the course's two edges (tools/hel/thunder/course.json).

    python3 tools/hel/thunder/lap.py

course.json is the 1997 street circuit drawn over Helsinki's own air photo of that year (0.25 m), its corners and its last chicane put
where today's houses leave room (README.md here): L and R the driver's left and right edge, where the concrete stood, in game metres.
Drawn by hand a corner at a time, those lines swung a little to and fro all the way round (Martin, 24 Dec 2026: "review all the barrier placements. in some
parts it is somewhat wavy"). `fair` takes that out: of all lines within a metre or so of the drawn one the one whose bend changes least often, which is straights
and even arcs, as men set concrete out; it keeps to the drawn line within 0.6 m in a bend and within 0.25 m where a house is close (`close`,
from place to place), and stands `inward` where a house of today reaches past the old wall (place, metres to the right, over how many).
Writes src/race/thunder.json (the lap as every city's: points every 2 m half way between the edges, half widths, two checkpoints, the
spawn) and src/world/hel/thunder-shape.json (both edges at each station, its height and its tilt as the map squares have them: ground.py writes those two
again from the ground it lays, so it runs after this where an edge has moved over a metre).
"""
import gzip
import json
import os

import numpy as np
import scipy.sparse as sp
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.linalg import splu
from shapely.geometry import LineString, Point

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
c = json.load(open(os.path.join(HERE, 'course.json')))
STATIONS, REACH = 1526, 24.0            # (some 2 m each; the lists of src/world/hel/thunderplan.js count in them, so their number stays)


def even(p, n=STATIONS):
    """The closed line p again with n points as far from one another."""
    q = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(n) * s[-1] / n; return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]


def fair(p, close, inward, stiff=400.0, far=1.6, bend=0.6):
    """The closed line p, a point a metre, with its small swings to and fro gone: the third differences are few and whole (each a place where the bend changes), not small and many."""
    p = even(p, round(LineString(p).length)); n = len(p); way = np.roll(p, -4, 0) - np.roll(p, 4, 0); way = np.c_[-way[:, 1], way[:, 0]] / np.hypot(*way.T)[:, None]
    for x, z, m, wide in inward: p = p + way * (m * np.exp(-((p - (x, z)) ** 2).sum(1) / (2 * wide ** 2)))[:, None]
    f = np.c_[[gaussian_filter1d(p[:, i], 8, mode='wrap') for i in (0, 1)]].T; u, v = f - np.roll(f, 1, 0), np.roll(f, -1, 0) - f
    k = np.abs(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1))); tol = np.interp(k, (0.01, 0.02), (far, bend))
    near = np.zeros(n, bool)
    for a, b in close: near |= np.hypot(*(p[:, None] - np.array(LineString([a, b]).segmentize(1.0).coords)[None]).transpose(2, 0, 1)).min(1) < 2.0
    tol = gaussian_filter1d(np.where(near, 0.25, tol), 3, mode='wrap'); i = np.arange(n); d1 = sp.csr_matrix((np.r_[-np.ones(n), np.ones(n)], (np.r_[i, i], np.r_[i, (i + 1) % n])), shape=(n, n)); d3 = d1 @ d1 @ d1
    q, hold = p.copy(), np.ones(n)
    for _ in range(80):
        w = 1 / np.maximum(np.hypot(*(d3 @ q).T), 1e-5); s = splu((d3.T @ sp.diags(w) @ d3 * stiff + sp.diags(hold)).tocsc()); q = np.c_[s.solve(hold * p[:, 0]), s.solve(hold * p[:, 1])]
        d = np.hypot(*(q - p).T); hold = np.where(d > tol, hold * (d / tol) ** 1.5, np.maximum(1, hold * 0.9))
    print(f'an edge of {n} m set out anew: {d.max():.2f} m off the drawn one at most, {np.sqrt((d ** 2).mean()):.2f} on average'); return q


LL, RR = (LineString(np.r_[e, e[:1]]) for e in (fair(np.array(c[k]), c['close'][k], c['inward'][k]) for k in 'LR'))


def ground(q):
    """The map's own heights at places."""
    m = json.load(open(f'{ROOT}/public/data/hel/meta.json')); n, res, g0, S = m['height']['n'], m['height']['res'], m['sector']['grid0'], m['sector']['size']; sec = {}; out = []
    for x, z in q:
        a, b = int((x - g0) // S), int((z - g0) // S)
        if (a, b) not in sec: sec[a, b] = np.frombuffer(gzip.open(f'{ROOT}/public/data/hel/sec/{a}_{b}.kvs').read(), '<u2', n * n, 32).reshape(n, n) * m['height']['scale'] + m['height']['offset']
        h, u, v = sec[a, b], (x - g0 - a * S) / res, (z - g0 - b * S) / res; i, j = int(u), int(v); u, v = u - i, v - j; out.append((h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v)
    return np.array(out)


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
def onward(p, line):
    """The stations' places on an edge, never one behind the one before: at a hairpin's nose the square lines of neighbours cross, and a wall set out by them turned back on itself there."""
    s = np.array([line.project(Point(a)) for a in p]); t = np.r_[0, np.cumsum((np.diff(s) + line.length / 2) % line.length - line.length / 2)] ; up = np.maximum.accumulate(t); down = np.minimum.accumulate(t[::-1])[::-1]
    t = (up + down) / 2; t = np.where(np.abs(t - gaussian_filter1d(t, 2, mode='nearest')) > 0.02, gaussian_filter1d(t, 2, mode='nearest'), t) if (up > down).any() else t; q = [line.interpolate((s[0] + v) % line.length) for v in t]; return np.array([[a.x, a.y] for a in q])


L, R = onward(mid - n * l[:, None], LL), onward(mid + n * r[:, None], RR); length = float(np.hypot(*(np.roll(mid, -1, 0) - mid).T).sum())


def lonely(i):
    """How far a station is from every other stretch of the lap."""
    k = np.abs(((np.arange(N) - i + N // 2) % N) - N // 2); return float(np.hypot(*(mid[k > 40] - mid[i]).T).min())


# where START, H and DRIVE put the car: in the bend before the green footbridge by the stand, 496 m from the line (Martin, 26 Dec 2026, his car standing
# there: "Move thunder track spawn further back"; 44 m before)
SPAWN = N - 248
cps = [max(range(a - 90, a + 90), key=lonely) for a in (N // 4, 3 * N // 4)]
lap = {'name': 'Helsinki Thunder', 'length': round(length, 1), 'pts': np.round(mid, 2).tolist(), 'hw': np.round(hw, 2).tolist(), 'checkpoints': cps, 'spawn': SPAWN}
json.dump(lap, open(f'{ROOT}/src/race/thunder.json', 'w'), separators=(',', ':'))
shape = {'L': np.round(L, 2).tolist(), 'R': np.round(R, 2).tolist(), 'y': np.round(ground(mid), 3).tolist()}
q = 0.9 * np.minimum(hw, 6.0)[:, None]; shape['tilt'] = np.round(gaussian_filter1d((ground(mid + n * q) - ground(mid - n * q)) / (2 * q[:, 0]), 1.5, mode='wrap'), 4).tolist()
os.makedirs(f'{ROOT}/src/world/hel', exist_ok=True); json.dump(shape, open(f'{ROOT}/src/world/hel/thunder-shape.json', 'w'), separators=(',', ':'))
w = np.hypot(*(R - L).T); v = np.roll(mid, -4, 0) - mid; u = mid - np.roll(mid, 4, 0); a = np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1)); rad = 8 / np.maximum(np.abs(a), 1e-3)
print(f'{N} stations, {length:.1f} m, width {w.min():.1f} / {np.median(w):.1f} / {w.max():.1f}, checkpoints {cps} ({lonely(cps[0]):.0f}, {lonely(cps[1]):.0f} m from the rest)')
print('tightest', sorted({round(float(q), 1) for q in rad})[:6], ' first points', mid[:2].round(1).tolist(), ' uneven sides', float(np.abs(r - l).max().round(2)), 'at', int(np.argmax(np.abs(r - l))))
corner = [i for i in range(N) if rad[i] < 45 and rad[i] == rad[np.arange(i - 8, i + 9) % N].min()]; print('corners', [(i, round(float(rad[i])), 'R' if a[i] > 0 else 'L') for i in corner])
