#!/usr/bin/env python3
"""The Biķernieki speedway's course (Martin, 27 Dec 2026: "build also the speedway track. go frame by frame and all in blender").

The oval beside the circuit's start straight, anticlockwise as the riders go: 341.7 m round the white line on its inside, shale 10.6 m
wide on the straights and up to 15.6 in the bends. Both edges are edges.json, read off the Latvian state's open air photograph with
the laser flight under it, and seen again in both recordings.

  python3 tools/riga/speedway/course.py       writes src/race/speedway.json (the shape of src/race/audrurx.json)
Point 0 is where the stand side's straight begins, the line is across that straight where the tapes hang. Needs numpy.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
OUT = os.path.join(ROOT, 'src/race/speedway.json')
LINE = ((8060.0, -1529.5), (8071.0, -1534.5))      # the start line, from the white line to the fence
SPAWN_BACK = 46                                    # m before the line: the course's first point, just out of the south bend
SPAWN_M = 97                                       # m before the line: where a car is put, in that bend (50 m further back since 30 Dec 2026, Martin)


def ring(p, n):
    """a closed line as n points an even way apart"""
    q = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(n) * s[-1] / n
    return np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], 1), s[-1]


def even(a, k):
    """each point the mean of k to either side (a gaussian's weights), round the ring"""
    w = np.exp(-0.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); w /= w.sum(); m = 3 * k
    return np.stack([np.convolve(np.r_[a[-m:, j], a[:, j], a[:m, j]], w, 'valid') for j in range(a.shape[1])], 1)


def lefts(c):
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.hypot(*t.T)[:, None]
    return np.stack([t[:, 1], -t[:, 0]], 1)


def reach(p, way, line):
    """m from p along way to a closed line"""
    a, e = line, np.roll(line, -1, 0) - line
    den = way[0] * e[:, 1] - way[1] * e[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = ((a[:, 0] - p[0]) * e[:, 1] - (a[:, 1] - p[1]) * e[:, 0]) / den
        u = ((a[:, 0] - p[0]) * way[1] - (a[:, 1] - p[1]) * way[0]) / den
    return t[(u >= 0) & (u <= 1) & (t > 0) & (t < 30)].min()


def course():
    E = json.load(open(os.path.join(HERE, 'edges.json')))
    I, O = np.array(E['inner'], float), np.array(E['fence'], float)
    # both edges a little evened (the tracing's own steps), then the middle between them
    I, O = (even(ring(q, 1200)[0], 6) for q in (I, O))
    mid = np.array([(p + O[np.argmin(((O - p) ** 2).sum(1))]) / 2 for p in I])
    mid = even(ring(even(mid, 12), 1200)[0], 12)
    n = int(round(ring(mid, 1200)[1])); P, length = ring(mid, n)
    at = np.array([np.interp(.5, [0, 1], [LINE[0][k], LINE[1][k]]) for k in (0, 1)])
    line = int(np.argmin(((P - at) ** 2).sum(1)))
    P = np.roll(P, -(line - SPAWN_BACK), 0); N = lefts(P)
    wl = np.array([reach(p, v, I) for p, v in zip(P, N)]); wr = np.array([reach(p, -v, O) for p, v in zip(P, N)])
    return P, N, wl, wr, length, I, O


if __name__ == '__main__':
    P, N, wl, wr, length, I, O = course(); n = len(P)
    r = lambda a: [[round(float(x), 2), round(float(z), 2)] for x, z in a]
    # (the way of the two straights: the borders have no bends there; the checkpoint is across the far straight's middle)
    out = dict(name='BIKERNIEKI SPEEDWAY', step=1, length=round(float(length), 1), pts=r(P), L=r(P + N * wl[:, None]), R=r(P - N * wr[:, None]),
               gravel=[0, n], blend=0, spawn=(SPAWN_BACK - SPAWN_M) % n, finish=SPAWN_BACK, checkpoints=[(SPAWN_BACK + n // 2) % n], walls=[])
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    h = np.unwrap(np.arctan2(N[:, 0], N[:, 1])); print(n, 'm; turned', round(float(np.degrees(h[-1] - h[0]))), 'width', (wl + wr).min().round(1), (wl + wr).max().round(1))
    print('line', P[SPAWN_BACK], 'spawn', P[out['spawn']], 'cp', P[out['checkpoints'][0]])
