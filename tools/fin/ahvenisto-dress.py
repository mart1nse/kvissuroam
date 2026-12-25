"""Ahvenisto's guard rails, walls and kerbs: src/world/hml/ahvenisto-rails.json.

  python3 tools/fin/ahvenisto-dress.py /path/track.json

Every run is a line of WOOD_RUNS or STADIUM_RUNS below: metres along the lap, the driver's side, metres past the
tarmac's edge. In the wooded lap they stood by a rule until 23 Dec 2026 (a rail wherever the scan has trees within 14 m
of the tarmac, for the open scan shows no rail). That day the lap was gone through against two in-car recordings Martin
had found, and he picked what to mend ("do all except for 18 , 23, 33, 34"): the rule had put rails below banks that have
none, so those are gone, the concrete wall outside the bend at 1,510 to 1,570 m is new, and everything is painted blue
and white. The recordings said where a barrier begins and ends (good to some 10 m); how far from the tarmac it stands is
still the rule's figure (behind the mown strip, before the first trees) where the ground allows it. No picture of theirs
is kept here or anywhere in the game.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, crossing_widths

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tr = json.load(open(sys.argv[1]))
p = np.array(tr['p']); p = np.c_[p[:, 0] - E0, N0 - p[:, 1]]
n = len(p); step = tr['step']
L, R = crossing_widths(tr)
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
rt = np.c_[-t[:, 1], t[:, 0]]

def along(a, b, side, d, kind, by='photo', **more):
    """a run from station a to b; d: its distances past the edge, evenly spread along it; more: `fence` the catch fence
    stands behind it, `tyres` stacks of tyres before it, `deck` it goes over a bridge, `paint` one colour of its own"""
    k = [(a + j) % n for j in range((b - a) % n + 1)]
    W = L if side < 0 else R
    out = np.interp(np.linspace(0, 1, len(k)), np.linspace(0, 1, len(d)), d)
    pts = np.array([p[i] + rt[i] * side * (W[i] + dd) for i, dd in zip(k, out)])
    return {'by': by, 'kind': kind, 'side': side, 'from': int(a), 'pts': np.round(pts[::2], 2).tolist(), **more}

def line(pts, side, kind, by='photo', **more):
    """a run along points read off the air photo of 2026 (game metres), a point every 4 m or so"""
    q = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    at_ = np.linspace(0, s[-1], max(2, round(s[-1] / 4) + 1))
    out = np.c_[np.interp(at_, s, q[:, 0]), np.interp(at_, s, q[:, 1])]
    a = int(np.argmin(np.linalg.norm(p - out[0], axis=1)))
    return {'by': by, 'kind': kind, 'side': side, 'from': a, 'pts': np.round(out, 2).tolist(), **more}

# round the wood: (from m, to m, side: -1 left, 1 right, metres past the edge along it, kind)
WOOD_RUNS = [
    (1000, 1130, -1, (4.2, 3.87, 3.53, 3.2, 2.6, 2.0, 1.4, 1.12, 0.83, 0.55, 0.55, 0.55, 0.55, 1.23), 'rail', {'deck': 1}),   # and over the
    # bridge; the left-hander after it is open grass on its inside (Martin's pictures from the car, 26 Dec 2026)
    (1838, 1942, -1, (6.0, 5.0, 4.0, 3.0, 1.9, 1.5, 1.5), 'rail'),        # and on before the feet of the bridge's legs
    (1922, 1952, 1, (2.2, 1.8, 1.7, 2.2), 'rail', {'paint': 'steel'}),    # the same on the other side, bare steel
    (2100, 2205, -1, (4.0, 4.6, 5.4, 6.0), 'rail'),
    (2290, 2602, -1, (6.0, 5.4, 3.9, 2.1, 2.0, 2.0, 2.0, 2.0), 'rail'),   # along the foot of the white board wall's bank
    (748, 840, 1, (3.6, 2.4, 2.0, 2.0, 4.1), 'rail'),
    (896, 965, 1, (5.7, 3.5, 2.4, 3.8), 'rail'),
    (1066, 1132, 1, (4.0, 2.4, 0.55, 0.55, 0.55, 1.6), 'rail', {'deck': 1}),                   # over the bridge
    (1290, 1508, 1, (3.3, 2.5, 2.1, 2.0, 2.0, 2.0, 2.0, 2.0, 2.1, 2.2, 2.4), 'rail'),          # from where the covered tyre wall ends (seen.js)
    (1508, 1568, 1, (4.2, 5.6, 5.8, 4.6), 'wall'),                        # blue and white blocks behind a strip of sand
    (1568, 1800, 1, (5.2, 6.0, 6.0, 4.2, 5.2, 5.3, 4.0, 3.5, 3.9, 4.2), 'rail'),
    (2545, 2596, 1, (5.8, 6.0, 5.5), 'rail'),
]
# The stadium and the kerbs off the air photos (Martin, 21 Dec 2026: "review the placement and sizing of all the track
# furniture like kerbs barriers etc", with an oblique photo of the whole circuit and his earlier reference photos). Read by
# eye from the lap straightened (2026 and 2018 side by side, every metre along, every quarter metre across): metres along
# the lap, side, metres past the edge. Concrete walls in blue and white panels round the paddock and the hairpin's inside,
# steel rails elsewhere, the stand's fence along the pit straight's left.
STADIUM_RUNS = [
    # (from m, to m, side, past the edge at its start, at its end, kind)
    (350, 480, 1, (2.0, 2.0), 'rail'),
    (480, 590, 1, (1.0, 1.0), 'wall'),     # the wall along the apron's paddock side (its high white fence: src/world/hml/seen.js)
    # (610 to 690 m: the paddock's wall as it really stands, up to the drift layout's link, tools/fin/ahvenisto-drift.py)
    (700, 760, 1, (4.0, 4.0), 'rail'),
    (240, 312, -1, (12.0, 9.5), 'rail'),   # the first hairpin's outside; none further up the climb, whose bank is bare
]
# the kerbs: blue and white, flat, outside the white line (metres along the lap)
KERBS = {-1: [(235, 262), (425, 480), (715, 730), (865, 890), (1232, 1262), (1488, 1530), (1708, 1760), (2228, 2265), (2718, 2795)],
         1: [(775, 808), (995, 1020), (1272, 1312), (1540, 1585), (1840, 1885), (2190, 2210), (2641, 2651)]}
PIT_WALL = ((360391.4, 6765947.8), (360490.5, 6765800.4))       # EPSG:3067, the pit wall's ends from the air photo
STAND_RAIL = ((360358.0, 6765987.0), (360506.3, 6765782.4))
# (stations of the pit straight, found by place: the lap's count changed with the lines Martin drew, ahvenisto-lines.py)
def at(e, n_):
    return int(np.argmin(np.linalg.norm(p - np.array([e - E0, N0 - n_]), axis=1)))
def st(m):
    return int(round(m / step))
runs = [along(st(a), st(b), side, d, kind, 'wood', **(more[0] if more else {})) for a, b, side, d, kind, *more in WOOD_RUNS]
runs.append(along(at(*PIT_WALL[0]), st(350), 1, (0.5, 0.5), 'wall', fence=1))   # the pit wall, on round the paddock
runs.append(along(st(2792), at(*STAND_RAIL[1]), -1, (4.4, 3.0), 'rail'))
# outside the last bend, behind its wide strip of sand: a low dark wall with a white pipe railing on it, a gap where the
# yard behind drives in, and blue and white blocks closing it to the straight's rail
runs += [line(((-8.5, -49.9), (1, -49.5)), -1, 'rail'),
         line(((1.5, -49.3), (10, -44), (17, -38), (24, -31), (29, -25.6)), -1, 'wall', paint='dark'),
         line(((36.5, -20), (40, -10), (45, 0), (51, 9), (57, 19), (61.5, 27.5)), -1, 'wall', paint='dark'),
         line(((61.8, 28), (64.2, 33.5), runs[-1]['pts'][0]), -1, 'wall')]
# the first hairpin's way in: a rail hard by the tarmac before the tall board wall, over the access road's tunnel, then out
# along the paved run-off with stacks of tyres before it
runs.append(along(st(154), st(196), -1, (3.4, 1.0, 0.75, 0.75, 0.8, 1.9), 'rail', deck=1))
runs.append(along(st(196), st(240), -1, (1.9, 4.3, 7.4, 10.0, 11.8, 12.2, 12.0, 12.0), 'rail', tyres=1))
for a, b, side, d, kind in STADIUM_RUNS:
    runs.append(along(st(a), st(b), side, d, kind))
kerbs = [[side, st(m0), st(m1)] for side in (-1, 1) for m0, m1 in KERBS[side]]
json.dump({'runs': runs, 'kerbs': kerbs}, open(f'{ROOT}/src/world/hml/ahvenisto-rails.json', 'w'), separators=(',', ':'))
m = sum(np.linalg.norm(np.diff(np.array(r['pts']), axis=0), axis=1).sum() for r in runs)
print('%d runs, %.0f m of rail and wall, %d kerbs' % (len(runs), m, len(kerbs)))
