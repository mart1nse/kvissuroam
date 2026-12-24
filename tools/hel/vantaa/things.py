"""What stands by the Vantaa kart lap, from things.json (by eye) to the game's metres: src/world/hel/vantaathings.json.

The tyre walls are drawn roughly in things.json and laid here on the dark line the air photo of June 2023 has there (its sun stood
high in the south-east: a wall and its shadow are one band, whose middle lies a hand's breadth north-west of the wall).

And the ground's outlines from ground.json (the paddock, the lanes, the car circuit beside, the gravel), for the game to paint the
tarmac by: src/world/hel/vantaaground.json.

  python3 tools/hel/vantaa/things.py [picture.png]      (with a name: what is drawn over the photo, to look at)
"""
import json
import os
import sys

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, NEAR, ROOT, game, lefts, photo  # noqa: E402

SHADE = (0.18, -0.16)                 # m: from the band's middle to the wall's


def spaced(P, step):
    P = np.array(P, float)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.linspace(0, L[-1], max(2, int(round(L[-1] / step)) + 1))
    return np.stack([np.interp(q, L, P[:, k]) for k in (0, 1)], 1)


def laid(ph, P, reach, wide, step=0.5):
    """the line moved to the middle of the dark band `wide` metres across that runs within `reach` of it"""
    C = spaced(P, step)
    C = np.stack([gaussian_filter1d(C[:, k], 1.5, mode='nearest') for k in (0, 1)], 1)
    T = np.gradient(C, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    v = np.arange(-reach - 1, reach + 1.01, 0.1)
    s = ph(C[:, :1] + N[:, :1] * v, C[:, 1:] + N[:, 1:] * v).mean(-1)
    s = uniform_filter1d(uniform_filter1d(s, int(wide * 10), axis=1), 3, axis=0)
    ok = np.abs(v) <= reach + 1e-6
    v, c = v[ok], s[:, ok] / 30 + 0.14 * (v[ok] / reach) ** 2
    n, m = c.shape
    D, B = c.copy(), np.zeros((n, m), int)
    for i in range(1, n):
        best = np.full(m, np.inf)
        for k in range(-3, 4):
            q = np.full(m, np.inf)
            q[max(0, -k):min(m, m - k)] = D[i - 1][max(0, k):min(m, m + k)] + 0.12 * k * k
            B[i] = np.where(q < best, np.arange(m) + k, B[i])
            best = np.minimum(best, q)
        D[i] += best
    o = np.zeros(n, int)
    o[-1] = D[-1].argmin()
    for i in range(n - 1, 0, -1):
        o[i - 1] = B[i][o[i]]
    return C + N * gaussian_filter1d(v[o], 1.2, mode='nearest')[:, None] + SHADE


def thinned(P, tol=0.05):
    """the fewest points of the line that keep within tol of it"""
    keep, stack = {0, len(P) - 1}, [(0, len(P) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        d = P[b] - P[a]
        l = np.hypot(*d) or 1
        off = np.abs(d[0] * (P[a + 1:b, 1] - P[a, 1]) - d[1] * (P[a + 1:b, 0] - P[a, 0])) / l
        k = int(off.argmax())
        if off[k] > tol:
            keep.add(a + 1 + k)
            stack += [(a, a + 1 + k), (a + 1 + k, b)]
    return P[sorted(keep)]


def clear(P, least):
    """the line (game metres) with every point at least that far past the lap's borders: what stands right on one stops a car there"""
    V = json.load(open(f'{ROOT}/src/race/vantaa.json'))
    L, R, P = np.array(V['L'], float), np.array(V['R'], float), np.array(P, float)
    for E, side in ((L, 1), (R, -1)):
        out = (L - R) * side / np.hypot(*(L - R).T)[:, None]
        for _ in range(3):
            i = np.hypot(P[:, None, 0] - E[None, :, 0], P[:, None, 1] - E[None, :, 1]).argmin(1)
            d = ((P - E[i]) * out[i]).sum(1)
            near = np.hypot(*(P - E[i]).T) < 3
            P += out[i] * np.where(near, np.maximum(0, least - d), 0)[:, None]
    return [[round(float(x), 2), round(float(z), 2)] for x, z in P]


def outlines():
    """ground.json in the game's metres: each piece of tarmac [outer, hole...], the gravel, and the site's own outline"""
    G = json.load(open(f'{HERE}/ground.json'))
    xz = lambda P: [[round(float(x), 1), round(float(z), 1)] for x, z in game(np.asarray(P, float))]
    C, S = np.array(G['circuit']['pts'], float), np.array(G['circuit']['spur'], float)
    t = np.gradient(S, axis=0)
    n, m = lefts(C) * np.array(G['circuit']['w'])[:, None] / 2, np.stack([-t[:, 1], t[:, 0]], 1) / np.hypot(*t.T)[:, None] * G['circuit']['spurw'] / 2
    a, b = sorted((C + n, C - n), key=lambda q: -np.ptp(q[:, 0]) * np.ptp(q[:, 1]))          # (the outer one first)
    out = {'paved': {'circuit': [xz(a), xz(b)], 'spur': [xz(np.r_[S + m, (S - m)[::-1]])], **{k: [xz(P)] for k, P in G['paved'].items()}},
           'gravel': {k: xz(P) for k, P in G['gravel'].items()}, 'site': xz(G['site'])}
    s = json.dumps(out, separators=(',', ':'))
    open(f'{ROOT}/src/world/hel/vantaaground.json', 'w').write(s + '\n')
    print(len(s), 'bytes of outlines')


def main():
    d, ph = json.load(open(f'{HERE}/things.json')), photo(2023)
    xz = lambda P: [[round(float(x), 2), round(float(z), 2)] for x, z in game(np.asarray(P, float).reshape(-1, 2))]
    turn = lambda deg: round(float(np.radians(deg)), 4)          # (a turn to the left seen from above is the game's own way about y)
    walls = [(w, laid(ph, w['line'], 1.6, 0.9)) for w in d['walls']]
    screens = [(w, laid(ph, w['line'], 1.0, 0.4)) for w in d['screen']]
    out = {
        'walls': [{'name': w['name'], 'tyres': w['tyres'], 'pts': xz(thinned(P))} for w, P in walls],
        'screens': [xz(thinned(P)) for _, P in screens],
        'barrier': thinned(np.array(clear(xz(spaced(d['barrier'], 0.5)), 0.7)), 0.03).tolist(),
        'kerbs': d['kerbs'], 'pavers': d['pavers'], 'loose': d['loose'],
        'huts': [{'at': xz(h['at'])[0], 'yaw': turn(h['yaw']), 'no': h['no'], **({'ring': [*xz(h['ring'][:2])[0], h['ring'][2], turn(h['ring'][3]), turn(h['ring'][4])]} if h['ring'] else {})} for h in d['huts']],
        'masts': [[*xz(m[:2])[0], m[2]] for m in d['masts']],
        'tall': [[*xz(m[:2])[0], m[2]] for m in d['tall']],
        'houses': [{'kind': h['kind'], 'at': xz(h['at'])[0], 'yaw': turn(h['yaw']), 'size': h['size']} for h in d['houses']],
        'boards': [xz(b) for b in d['boards']],
    }
    to = f'{ROOT}/src/world/hel/vantaathings.json'
    os.makedirs(os.path.dirname(to), exist_ok=True)
    s = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
    open(to, 'w').write(s + '\n')
    print(len(s), 'bytes;', ', '.join(f"{w['name']} {np.hypot(*np.diff(P, axis=0).T).sum():.0f} m" for w, P in walls))
    outlines()
    if len(sys.argv) > 1:
        im = cv2.cvtColor(ph.im, cv2.COLOR_RGB2BGR)
        px = lambda P: np.round((np.asarray(P, float).reshape(-1, 2) * [1, -1] + [-NEAR[0], NEAR[3]]) / ph.px * 8).astype(int)
        for _, P in walls:
            cv2.polylines(im, [px(P)], False, (0, 255, 255), 1, cv2.LINE_AA, 3)
        for _, P in screens:
            cv2.polylines(im, [px(P)], False, (255, 0, 255), 1, cv2.LINE_AA, 3)
        for h in d['huts'] + d['houses']:
            a, (w, l) = np.radians(h['yaw']), h.get('size', [3.4, 2.4])
            q = np.array([[-w, -l], [w, -l], [w, l], [-w, l]]) / 2 @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + h['at']
            cv2.polylines(im, [px(q)], True, (60, 255, 60), 1, cv2.LINE_AA, 3)
        for m in d['masts'] + d['tall']:
            cv2.circle(im, tuple(px(m[:2])[0] // 8), 6, (0, 128, 255), 2)
        cv2.imwrite(sys.argv[1], im)


if __name__ == '__main__':
    main()
