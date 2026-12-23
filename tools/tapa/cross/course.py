#!/usr/bin/env python3
"""The Tapa autocross lap's course (Martin 23 Dec 2026: "recreate the 2023 autokross tapa etapp track, its layout, the look
and feel of the whole track with all the details ... i was not able to understand what is the layout exactly as there
seems to be quite a few different roads there").

Which roads the lap of June 2023 took was read off his two in-car recordings, bend by bend against the clock: the big outer
ring, clockwise, with the diagonal at its west end (three plastic barriers shut the lane further west that day). Its
middle line and both edges come from the Land Board's slanted photograph of 8 May 2023, a month before the race, laid flat on
the lidar's ground, and from the lidar's own banks (cross/README.md). They are in course.json by hand:
  line      the lane's middle, roughly, a closed curve through these points
  left, right   [metre along that curve, metres out to that edge], straight between
  straight  the start straight north-east of the lap: [x, z, metres to its left, to its right] down it

  python3 tools/tapa/cross/course.py        writes src/race/tapacross.json (the shape of src/race/audrurx.json)
Needs numpy and scipy. After a change: ground.py, paint.py (this folder), node tools/tapa-cross-test.mjs.
"""
import json, os
import numpy as np
from scipy.interpolate import splprep, splev
from scipy.ndimage import gaussian_filter1d as smooth

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..')
OUT = os.path.join(ROOT, 'src/race/tapacross.json')
OUTLINE = os.path.join(ROOT, 'src/race/tapaline.json')
FINISH_AT = (13573.7, 3432.8)      # the finish: beside the big tyre the flag stood in, the board FINIS by it (his stills)
CHECKPOINTS_AT = [(13307.0, 3544.0), (13262.0, 3438.0)]
STRAIGHT_SPAWN = 1                 # the start straight's point the car is put at


def closed(points, s):
    """a smooth closed curve through the points, a metre a point"""
    q = np.r_[points, points[:1]]
    tck, _ = splprep(q.T, s=s, per=True)
    a = np.array(splev(np.linspace(0, 1, 20001), tck)).T
    along = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]
    n = int(round(along[-1]))
    d = np.arange(n) * along[-1] / n
    return np.stack([np.interp(d, along, a[:, 0]), np.interp(d, along, a[:, 1])], 1), along[-1]


def lefts(c):
    """each point's way to the left (x east, z south)"""
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    return np.stack([t[:, 1], -t[:, 0]], 1)


def reach(p, way, ring, most=30.0):
    """metres from p along `way` to the closed line `ring` (its nearest crossing)"""
    a, b = ring, np.roll(ring, -1, 0)
    e = b - a
    den = way[0] * e[:, 1] - way[1] * e[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = ((a[:, 0] - p[0]) * e[:, 1] - (a[:, 1] - p[1]) * e[:, 0]) / den
        u = ((a[:, 0] - p[0]) * way[1] - (a[:, 1] - p[1]) * way[0]) / den
    ok = (np.abs(den) > 1e-9) & (u >= 0) & (u <= 1) & (t > 0) & (t < most)
    return float(t[ok].min()) if ok.any() else np.nan


def course():
    hand = json.load(open(os.path.join(HERE, 'course.json')))
    rough, _ = closed(np.array(hand['line'], float), 8.0)
    n, s, nn = len(rough), np.arange(len(rough)), lefts(rough)
    w = {k: smooth(np.interp(s, *zip(*hand[k]), period=n), 1.5, mode='wrap') for k in ('left', 'right')}
    A, B = rough + nn * w['left'][:, None], rough - nn * w['right'][:, None]
    # the middle between the edges, then each edge measured square from it
    mid = np.stack([smooth((A + B)[:, k] / 2, 4, mode='wrap') for k in (0, 1)], 1)
    P, length = closed(mid[::3], 2.0)
    nn = lefts(P)
    wl = np.array([reach(p, v, A) for p, v in zip(P, nn)])
    wr = np.array([reach(p, -v, B) for p, v in zip(P, nn)])
    for a in (wl, wr):
        bad = np.isnan(a)
        a[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), a[~bad], period=len(a))
        a[:] = smooth(a, 1.2, mode='wrap')
    return P, length, nn, wl, wr, hand


if __name__ == '__main__':
    P, length, nn, wl, wr, hand = course()
    near = lambda q: int(np.argmin(np.hypot(*(P - np.array(q)).T)))
    r2 = lambda a: [[round(float(x), 2), round(float(z), 2)] for x, z in a]
    st = np.array(hand['straight'], float)
    t = np.gradient(st[:, :2], axis=0)
    t /= np.hypot(*t.T)[:, None]
    out = np.stack([t[:, 1], -t[:, 0]], 1)
    data = {
        'name': 'TAPA AUTOCROSS', 'step': 1, 'length': round(float(length), 1),
        'pts': r2(P), 'L': r2(P + nn * wl[:, None]), 'R': r2(P - nn * wr[:, None]),
        'gravel': [0, len(P)], 'blend': 0,
        'corridor': {'pts': r2(st[:, :2]), 'L': r2(st[:, :2] + out * st[:, 2:3]), 'R': r2(st[:, :2] - out * st[:, 3:4]), 'spawn': STRAIGHT_SPAWN},
        'walls': [], 'finish': near(FINISH_AT), 'checkpoints': [near(q) for q in CHECKPOINTS_AT],
    }
    json.dump(data, open(OUT, 'w'), separators=(',', ':'))
    # the outline the garage's cards draw, from the line on, a point every 8 m: src/race/tapaline.json, in every page's file
    Q = np.roll(P, -data['finish'], axis=0)[::8]
    json.dump({'length': data['length'], 'pts': [[round(float(x), 1), round(float(z), 1)] for x, z in Q]}, open(OUTLINE, 'w'), separators=(',', ':'))
    w = wl + wr
    print(f"{len(P)} points, {length:.1f} m round; {w.min():.1f} to {w.max():.1f} m wide, {np.median(w):.1f} m as a rule; line at {data['finish']}, checkpoints {data['checkpoints']}")
