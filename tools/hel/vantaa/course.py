"""The Vantaa kart track's course, off the air photos: src/race/vantaa.json (and the finer edges, VK/edges.npz).

Both white edge lines are followed along the whole lap on the photos of 2026, 2023 and 2020 (the lines new), which agree to
0.2 m: the photo is straightened along a rough line drawn by hand (line.json), and the lightest unbroken line within reach on
each side, with blue-grey tarmac inside it and earth or grass outside, is the edge. Where a link road or the pit road leaves the track the line is
helped by a hand-drawn guide (line.json, half a metre either way). The middle is half way between them, taken again twice.
The lap starts at the white line across the start straight.

  python3 tools/hel/vantaa/course.py [overlay.png]
"""
import json
import sys

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, median_filter

from common import HERE, NEAR, ROOT, VK, closed, game, lefts, photo, straightened

REACH, DV = 9.0, 0.05
WEIGHT = {2026: (1.0, 0.3), 2023: (0.6, 0.3), 2020: (0.5, 0.8)}      # a year's say, and how far to each side of a line it is darker, m
LINE = json.load(open(f'{HERE}/line.json'))
START = (86.0, 312.5)                 # the white line across the straight, its middle
YELLOW = (67.0, 295.6)                # the yellow one the video shows before it (painted, no part of the timing)


def score(C, photos):
    line = warm = 0
    for y, (w, d) in WEIGHT.items():
        S, v = straightened(photos[y], C, REACH, DV)
        g = gaussian_filter(S.mean(-1), (2, (0.08 if y != 2020 else 0.2) / DV), mode=('wrap', 'nearest'))
        k = int(d / DV)
        line = line + w * np.clip(g - np.maximum(np.roll(g, k, 1), np.roll(g, -k, 1)), -12, 20)
        if y != 2020:
            q = S[:, :, 0] - S[:, :, 2]                              # red over blue: under nothing on tarmac, over it on earth and grass
            warm = warm + gaussian_filter(q, (2, 0.15 / DV), mode=('wrap', 'nearest')) / 2
    return line, warm, v


def follow(E, lo, hi, v, turn=1.0):
    """the best line along the lap through E, within lo..hi, giving up `turn` for each cell it moves sideways"""
    n, m = E.shape
    E = np.where((v[None] < lo[:, None]) | (v[None] > hi[:, None]), -1e4, E)
    ext = n // 5
    I = np.r_[np.arange(n - ext, n), np.arange(n), np.arange(ext)]
    D, B, off = np.zeros(m), np.zeros((len(I), m), np.int16), np.arange(-4, 5)
    for t, i in enumerate(I):
        c = np.stack([np.r_[np.full(max(0, -o), -1e9), D[max(0, o):m + min(0, o)], np.full(max(0, o), -1e9)] - turn * abs(o) for o in off])
        k = c.argmax(0)
        D, B[t] = c.max(0) + E[i], off[k]
    j, out = int(D.argmax()), np.zeros(len(I))
    for t in range(len(I) - 1, -1, -1):
        out[t] = v[j]
        j = min(m - 1, max(0, j + B[t, j]))
    return out[ext:ext + n]


def guided(C, side, lo, hi):
    N = lefts(C)
    T = np.stack([N[:, 1], -N[:, 0]], 1)
    for g in LINE['guides'][side]:
        g = np.array(g, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]
        q = np.arange(0, L[-1], 0.2)
        p = np.stack([np.interp(q, L, g[:, 0]), np.interp(q, L, g[:, 1])], 1)
        for i in range(len(C)):
            d = p - C[i]
            a, o = d @ T[i], d @ N[i]
            k = (abs(a) < 0.15) & (abs(o) < REACH)
            if k.any():
                m = o[k][abs(o[k]).argmin()]
                lo[i], hi[i] = m - 0.5, m + 0.5
    return lo, hi


def trace():
    photos = {y: photo(y) for y in WEIGHT}
    C, _ = closed(np.array(LINE['rough'], float), 60.0)
    for it, W in enumerate((3.6, 2.0, 1.5)):
        tot, warm, v = score(C, photos)
        k, n = int(0.35 / DV), len(C)
        a, b = np.roll(warm, k, 1), np.roll(warm, -k, 1)            # to its right, to its left
        L = follow(tot + np.clip(b - a, -20, 20), *guided(C, 'L', np.full(n, 4 - W), np.full(n, 4 + W)), v)
        R = follow(tot + np.clip(a - b, -20, 20), *guided(C, 'R', np.full(n, -4 - W), np.full(n, -4 + W)), v)
        if it == 2:
            break
        N = lefts(C)
        M = C + N * ((L + R) / 2)[:, None]
        C, _ = closed(M[::4], len(M[::4]) * 0.02)
    return C + lefts(C) * evened(C, L)[:, None], C + lefts(C) * evened(C, R)[:, None], C


def evened(C, q):
    """an edge without the ragged tarmac's wobble: evened over some 9 m where the lap runs straight, 1.5 m in its bends"""
    T = np.roll(C, -6, 0) - np.roll(C, 6, 0)
    h = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
    bend = np.abs(np.angle(np.exp(1j * (np.roll(h, -8) - np.roll(h, 8))))) / 8            # over 8 m, 1/m
    w = gaussian_filter1d(np.clip((bend - 1 / 90) / (1 / 35 - 1 / 90), 0, 1), 6, mode='wrap')
    a, b = gaussian_filter1d(q, 3, mode='wrap'), gaussian_filter1d(gaussian_filter1d(median_filter(q, 25, mode='wrap'), 9, mode='wrap'), 3, mode='wrap')
    return a * w + b * (1 - w)


def course(A, B, C):
    """a point a metre from the start line round, the borders on the middle line's own normals"""
    M, length = closed(((A + B) / 2)[::3], len(A) / 3 * 0.01, step=1.0)
    i0 = int(np.hypot(*(M - START).T).argmin())
    M = np.roll(M, -i0, 0)
    N = lefts(M)

    def border(Q, sign):
        out = np.zeros(len(M))
        for i in range(len(M)):
            d = Q - M[i]
            a, o = d @ np.array([N[i, 1], -N[i, 0]]), (d @ N[i]) * sign
            k = np.nonzero((abs(a) < 0.6) & (o > 1) & (o < 8))[0]
            j = k[abs(a[k]).argsort()[:3]]
            out[i] = o[j].min()
        return gaussian_filter1d(out, 0.8, mode='wrap')
    l, r = border(A, 1), border(B, -1)
    return M + N * l[:, None], M - N * r[:, None], M, l, r, length


def main():
    A, B, C = trace()
    L, R, M, l, r, length = course(A, B, C)
    n = len(M)
    np.savez(f'{VK}/edges.npz', L=L, R=R, M=M)
    w = l + r
    print(f'{length:.1f} m round, {n} points; wide {w.min():.1f} to {w.max():.1f} m, {np.median(w):.1f} on the median')
    old = {}
    try:
        old = json.load(open(f'{ROOT}/src/race/vantaa.json'))
    except FileNotFoundError:
        pass
    r2 = lambda P: [[round(float(x), 2), round(float(z), 2)] for x, z in game(P)]
    d = {'pts': r2(M), 'L': r2(L), 'R': r2(R), 'finish': 0, 'checkpoints': [430, 860]}
    for k in old:
        d.setdefault(k, old[k])
    with open(f'{ROOT}/src/race/vantaa.json', 'w') as f:
        f.write('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(q, separators=(",", ":"))}' for k, q in d.items()) + '}\n')
    # the outline the garage's cards draw, from the line on, a point every 6 m: every page's file
    Q = (d['pts'][d['finish']:] + d['pts'][:d['finish']])[::6]
    with open(f'{ROOT}/src/race/vantaaline.json', 'w') as f:
        json.dump({'length': round(length), 'pts': [[round(x, 1), round(z, 1)] for x, z in Q]}, f, separators=(',', ':'))
    if len(sys.argv) > 1:
        k, (e0, _, _, n1) = 10, NEAR
        c = photo(2026).im[:, :, ::-1].copy()
        for Q, col in ((L, (0, 0, 255)), (R, (255, 0, 0))):
            cv2.polylines(c, [np.round(np.stack([(Q[:, 0] - e0) * k, (n1 - Q[:, 1]) * k], 1) * 8).astype(int)], True, col, 1, cv2.LINE_AA, 3)
        for i in range(0, n, 10):
            q = (int((M[i, 0] - e0) * k), int((n1 - M[i, 1]) * k))
            cv2.circle(c, q, 2, (0, 255, 255), -1)
            if i % 50 == 0:
                cv2.putText(c, str(i), (q[0] + 4, q[1]), 0, 0.5, (0, 255, 255), 1)
        cv2.imwrite(sys.argv[1], c)


if __name__ == '__main__':
    main()
