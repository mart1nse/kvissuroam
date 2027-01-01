"""The Biķernieki lap for the game, from the track's two borders (tools/riga/bikernieki/course.json).

    python3 tools/riga/bikernieki/lap.py heights.npz

course.json holds the outer side of both white border lines as the national air photo has them (0.25 m), from the start line on, a point a
metre, in game metres. heights.npz is the laser flight's ground (laser.py). Writes src/race/bikernieki.json (the lap as every city's: points
every 2 m half way between the borders, half widths, two checkpoints, the spawn) and src/world/riga/bikernieki-shape.json (both borders at
each station, the ground's height there and its tilt, fitted to the laser's ground across the track).
"""
import json
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
from shapely.geometry import LineString

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
STEP, REACH = 2.0, 24.0
ALONG = (1.6, 3.5, 6.0)         # stations the height, the tilt and the hollow are evened over


def even(p):
    q = np.r_[p, p[:1]]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = round(s[-1] / STEP)
    t = np.arange(n) * s[-1] / n
    return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]


def right_of(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    t = gaussian_filter1d(t, 1.0, axis=0, mode='wrap')
    t /= np.linalg.norm(t, axis=1)[:, None]
    return np.c_[-t[:, 1], t[:, 0]]


def hits(p, n, line):
    """How far each station's square line goes to a border."""
    out = np.zeros(len(p))
    for i, (a, d) in enumerate(zip(p, n)):
        g = LineString([a, a + d * REACH]).intersection(line)
        P = [q for q in ([g] if g.geom_type == 'Point' else getattr(g, 'geoms', [])) if q.geom_type == 'Point']
        out[i] = min((np.hypot(q.x - a[0], q.y - a[1]) for q in P), default=np.nan)
    bad = np.isnan(out)
    x = np.arange(len(p))
    out[bad] = np.interp(x[bad], x[~bad], out[~bad])
    return out


def fitted(L, R, at):
    """The ground across the track at each station: y = c0 + c1 q + c2 q2, q metres to the right of the middle."""
    n = len(L)
    M, w = (L + R) / 2, np.hypot(*(R - L).T)
    u = (R - L) / w[:, None]
    c = np.zeros((n, 3))
    for i in range(n):
        q = np.linspace(-w[i] / 2 + 0.3, w[i] / 2 - 0.3, 41)
        y = at(np.c_[M[i, 0] + u[i, 0] * q, M[i, 1] + u[i, 1] * q])
        A = np.c_[np.ones_like(q), q, q * q]
        g = np.ones_like(q)
        for _ in range(8):
            k = np.linalg.lstsq(A * g[:, None] ** 0.5, y * g ** 0.5, rcond=None)[0]
            g = 1 / np.maximum(np.abs(A @ k - y), 0.02)
        c[i] = k
    c[:, 2] = np.clip(c[:, 2], -0.006, 0.006)
    return M, u, w, np.stack([gaussian_filter1d(c[:, k], s, mode='wrap') for k, s in enumerate(ALONG)], 1)


def ground(path):
    g = np.load(path)
    H, x0, z0, st = g['h'].astype(float), float(g['x0']), float(g['z0']), float(g['step'])
    return lambda q: map_coordinates(H, [(q[:, 1] - z0) / st, (q[:, 0] - x0) / st], order=1, mode='nearest')


def main():
    c = json.load(open(f'{HERE}/course.json'))
    LL, RR = (LineString(np.r_[np.array(c[k]), np.array(c[k][:1])]) for k in 'LR')
    mid = even(np.array(c['mid']))
    first = mid[0].copy()
    for _ in range(6):
        n = right_of(mid)
        r, l = hits(mid, n, RR), hits(mid, -n, LL)
        m = mid + n * ((r - l) / 2)[:, None]
        mid = even(np.c_[gaussian_filter1d(m[:, 0], 0.8, mode='wrap'), gaussian_filter1d(m[:, 1], 0.8, mode='wrap')])
    n = right_of(mid)
    r, l = hits(mid, n, RR), hits(mid, -n, LL)
    hw = np.minimum(r, l)
    N = len(mid)
    L, R = mid - n * l[:, None], mid + n * r[:, None]
    length = float(np.hypot(*(np.roll(mid, -1, 0) - mid).T).sum())

    def lonely(i):
        k = np.abs(((np.arange(N) - i + N // 2) % N) - N // 2)
        return float(np.hypot(*(mid[k > 40] - mid[i]).T).min())
    cps = [max(range(a - 90, a + 90), key=lonely) for a in (N // 3, 2 * N // 3)]
    lap = {'name': 'Bikernieki', 'length': round(length, 1), 'pts': np.round(mid, 2).tolist(), 'hw': np.round(hw, 2).tolist(), 'checkpoints': cps, 'spawn': N - 255}
    json.dump(lap, open(f'{ROOT}/src/race/bikernieki.json', 'w'), separators=(',', ':'))
    at = ground(sys.argv[1])
    M, u, w, k = fitted(L, R, at)
    y = k[:, 0] + 0 * w
    shape = {'L': np.round(L, 2).tolist(), 'R': np.round(R, 2).tolist(), 'y': np.round(y, 3).tolist(), 'tilt': np.round(k[:, 1], 4).tolist()}
    os.makedirs(f'{ROOT}/src/world/riga', exist_ok=True)
    json.dump(shape, open(f'{ROOT}/src/world/riga/bikernieki-shape.json', 'w'), separators=(',', ':'))
    v, b = np.roll(mid, -4, 0) - mid, mid - np.roll(mid, 4, 0)
    a = np.arctan2(b[:, 0] * v[:, 1] - b[:, 1] * v[:, 0], (b * v).sum(1))
    rad = 8 / np.maximum(np.abs(a), 1e-3)
    print(f'{N} stations, {length:.1f} m, width {w.min():.1f} / {np.median(w):.1f} / {w.max():.1f}, checkpoints {cps} ({lonely(cps[0]):.0f}, {lonely(cps[1]):.0f} m from the rest), first point moved {np.hypot(*(mid[0] - first)):.2f} m')
    print(f'height {y.min():.2f} to {y.max():.2f}, steepest {np.gradient(gaussian_filter1d(y, 2, mode="wrap")).max() / 2 * 100:.1f} % up, {-np.gradient(gaussian_filter1d(y, 2, mode="wrap")).min() / 2 * 100:.1f} % down; the fit against the laser {np.sqrt(((at(M) - y) ** 2).mean()) * 100:.1f} cm')
    turn = gaussian_filter1d(a, 3, mode='wrap')
    on = np.abs(turn) > 8 / 160
    i = 0
    while on[i]:
        i += 1
    for j in range(i, i + N + 1):       # (each bend: metres, side, tightest, how much it falls to its inside)
        if on[j % N] and not on[(j - 1) % N]:
            s0 = j
        if not on[j % N] and on[(j - 1) % N]:
            q = np.arange(s0, j) % N
            side = 1 if turn[q].mean() > 0 else -1
            t = -k[q, 1] * side * 100
            if len(q) > 8:
                print(f"  {'R' if side > 0 else 'L'} {s0 * 2 % (2 * N)}-{j * 2 % (2 * N)} m, radius {rad[q].min():.0f}, falls to its inside {t.mean():.1f} % on average, {t.min():.1f} to {t.max():.1f}")


if __name__ == '__main__':
    main()
