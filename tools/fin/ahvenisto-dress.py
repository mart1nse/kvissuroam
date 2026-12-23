"""Where Ahvenisto's guard rails stand in this first stage: src/world/hml/ahvenisto-rails.json.

  FIN_SRC=/path/to/the/unzipped/pack python3 tools/fin/ahvenisto-dress.py /path/track.json

The open scan (0.5 points a square metre) does not show a rail, and nothing here is copied from a photograph of one. So
the wooded lap's rails are put by a rule that says where a circuit in a wood has them: along each side where the scan has
trees (returns over 3 m above the ground) within 14 m of the tarmac, a metre before the first of them and 2 to 6 m from
the edge, in runs of 30 m and more. Each run is marked `rule`. The stadium's (the pit wall, the rail before the stand)
are read off the air photo by hand and marked `photo`. A later stage replaces the ruled ones with surveyed ones.
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, lidar, crossing_widths

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tr = json.load(open(sys.argv[1]))
p = np.array(tr['p']); p = np.c_[p[:, 0] - E0, N0 - p[:, 1]]
n = len(p); step = tr['step']
L, R = crossing_widths(tr)
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
rt = np.c_[-t[:, 1], t[:, 0]]
iu, il = tr['crossing']['upper'], tr['crossing']['lower']

G = []; V = []
for yr in (20, 26):
    xyz, cls, _ = lidar(yr)
    q = np.c_[xyz[:, 0] - E0, N0 - xyz[:, 1], xyz[:, 2]]
    G.append(q[cls == 2]); V.append(q[cls != 2])
G = np.concatenate(G); V = np.concatenate(V)
gh = LinearNDInterpolator(G[:, :2], G[:, 2])(V[:, :2])
tall = V[np.isfinite(gh) & (V[:, 2] - gh > 3.0)][:, :2]
T = cKDTree(tall)

STADIUM = tuple(tr.get('wood', (385, 1312)))   # stations outside these are the stadium: by hand below
def wooded(i):
    return STADIUM[0] <= i < STADIUM[1] and min(abs(i - iu), abs(i - il)) * step > 22

runs = []
for side, W in ((-1, L), (1, R)):
    off = np.full(n, np.nan)
    for i in range(n):
        if not wooded(i):
            continue
        e = p[i] + rt[i] * side * W[i]
        best = np.inf
        for d in np.arange(1.5, 14.01, 0.5):
            if T.query_ball_point(e + rt[i] * side * d, 1.2):
                best = d; break
        if np.isfinite(best):
            off[i] = min(max(best - 1.0, 2.0), 6.0)
    # close gaps of under 16 m, drop runs of under 30 m, and even the distance out along each run
    ok = np.isfinite(off)
    lab, k = ndimage.label(~ok)
    for j in range(1, k + 1):
        w = np.nonzero(lab == j)[0]
        if len(w) * step < 16 and w[0] > 0 and w[-1] < n - 1 and ok[w[0] - 1] and ok[w[-1] + 1]:
            off[w] = np.interp(w, [w[0] - 1, w[-1] + 1], [off[w[0] - 1], off[w[-1] + 1]])
    ok = np.isfinite(off)
    lab, k = ndimage.label(ok)
    for j in range(1, k + 1):
        w = np.nonzero(lab == j)[0]
        if len(w) * step < 30:
            continue
        o = ndimage.uniform_filter1d(ndimage.minimum_filter1d(off[w], 9, mode='nearest'), 15, mode='nearest')
        pts = p[w] + rt[w] * side * (W[w] + o)[:, None]
        runs.append({'by': 'rule', 'side': side, 'from': int(w[0]), 'pts': np.round(pts[::2], 2).tolist()})

def along(a, b, side, d0, d1, kind):
    k = [(a + j) % n for j in range((b - a) % n + 1)]
    W = L if side < 0 else R
    d = np.linspace(d0, d1, len(k))
    pts = np.array([p[i] + rt[i] * side * (W[i] + dd) for i, dd in zip(k, d)])
    return {'by': 'photo', 'kind': kind, 'side': side, 'from': int(a), 'pts': np.round(pts[::2], 2).tolist()}

# The stadium and the kerbs off the air photos (Martin, 21 Dec 2026: "review the placement and sizing of all the track
# furniture like kerbs barriers etc", with an oblique photo of the whole circuit and his earlier reference photos). Read by
# eye from the lap straightened (2026 and 2018 side by side, every metre along, every quarter metre across): metres along
# the lap, side, metres past the edge. Concrete walls in blue and white panels round the paddock and the hairpin's inside,
# steel rails elsewhere, the stand's fence along the pit straight's left.
STADIUM_RUNS = [
    # (from m, to m, side, past the edge at its start, at its end, kind)
    (116, 350, 1, 0.5, 0.5, 'wall'),       # the paddock's wall on, round the first hairpin's inside
    (350, 480, 1, 2.0, 2.0, 'rail'),
    (480, 590, 1, 1.0, 1.0, 'wall'),       # the wall along the apron's paddock side
    # (610 to 690 m: the paddock's wall as it really stands, up to the drift layout's link, tools/fin/ahvenisto-drift.py)
    (700, 760, 1, 4.0, 4.0, 'rail'),
    (186, 240, -1, 10.0, 12.0, 'rail'),    # the first hairpin's outside, past its paved run-off (from the tunnel's west mouth on)
    (240, 345, -1, 12.0, 6.0, 'rail'),
]
# the kerbs: blue and white, flat, outside the white line (metres along the lap)
KERBS = {-1: [(235, 262), (425, 480), (715, 730), (865, 890), (1232, 1262), (1488, 1530), (1708, 1760), (2228, 2265), (2718, 2795)],
         1: [(775, 808), (995, 1020), (1272, 1312), (1540, 1585), (1840, 1885), (2190, 2210)]}
PIT_WALL = ((360391.4, 6765947.8), (360490.5, 6765800.4))       # EPSG:3067, the pit wall's ends from the air photo
STAND_RAIL = ((360358.0, 6765987.0), (360506.3, 6765782.4))
# (stations of the pit straight, found by place: the lap's count changed with the lines Martin drew, ahvenisto-lines.py)
def at(e, n_):
    return int(np.argmin(np.linalg.norm(p - np.array([e - E0, N0 - n_]), axis=1)))
runs.append(along(at(*PIT_WALL[0]), int(round(350 / step)), 1, 0.5, 0.5, 'wall'))   # the pit wall, on round the paddock
runs.append(along(at(*STAND_RAIL[0]), at(*STAND_RAIL[1]), -1, 5.5, 3.0, 'rail'))
for m0, m1, side, d0, d1, kind in STADIUM_RUNS[1:]:
    runs.append(along(int(round(m0 / step)), int(round(m1 / step)), side, d0, d1, kind))
kerbs = [[side, int(round(m0 / step)), int(round(m1 / step))] for side in (-1, 1) for m0, m1 in KERBS[side]]
json.dump({'runs': runs, 'kerbs': kerbs}, open(f'{ROOT}/src/world/hml/ahvenisto-rails.json', 'w'), separators=(',', ':'))
m = sum(np.linalg.norm(np.diff(np.array(r['pts']), axis=0), axis=1).sum() for r in runs)
print('%d runs, %.0f m of rail and wall (%d by the rule)' % (len(runs), m, sum(r['by'] == 'rule' for r in runs)) + ', %d kerbs' % len(kerbs))
