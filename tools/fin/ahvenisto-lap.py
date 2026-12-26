"""The Ahvenisto lap for the game, from the measured track (tools/fin/ahvenisto-ground.py's track.json).

  python3 tools/fin/ahvenisto-lap.py /path/track.json

Writes src/race/ahvenisto.json (the lap as every city's: points every 2 m in the game's frame, half widths, two
checkpoints, the spawn) and src/world/hml/ahvenisto-shape.json (both edges, each station's height and tilt, the crossing
and how each edge was found, for the place's own file). The lap's points are the middle between the two measured edges,
so a half width is exact on both sides. Nothing is scaled: the length is what the trace measures.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, H0, crossing_widths

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tr = json.load(open(sys.argv[1]))
p = np.array(tr['p']); p = np.c_[p[:, 0] - E0, N0 - p[:, 1]]
n = len(p)
L, R = crossing_widths(tr)
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
rt = np.c_[-t[:, 1], t[:, 0]]                       # the driver's right (z runs south)
left = p - rt * L[:, None]; right = p + rt * R[:, None]
mid = (left + right) / 2
hw = (L + R) / 2
length = float(np.linalg.norm(np.roll(mid, -1, 0) - mid, axis=1).sum())
# heights at the middle: the fitted plane's, moved with the point
h = np.array(tr['h']) + np.array(tr['cross']) * ((R - L) / 2) - H0
iu, il = tr['crossing']['upper'], tr['crossing']['lower']
# checkpoints far from the crossing and from any other stretch of the lap
def lonely(i):
    d = np.linalg.norm(mid - mid[i], axis=1)
    k = np.abs(((np.arange(n) - i + n // 2) % n) - n // 2)
    return float(d[k > 40].min())
cps = [max(range(a, b), key=lonely) for a, b in ((n // 4 - 60, n // 4 + 60), (3 * n // 4 - 60, 3 * n // 4 + 60))]
# the general spawn: out of the last hairpin, 580 m before the line (Martin, 25 Dec 2026, with a picture of the very spot: "in
# order to have a nice run in to the lap, put the spawn in this place"; on the main straight, 44 m before the line, until then)
SPAWN = min(range(n), key=lambda i: math.hypot(mid[i][0] + 400.9, mid[i][1] - 78.9))
lap = {'name': 'Ahvenisto', 'length': round(length, 1), 'pts': np.round(mid, 2).tolist(), 'hw': np.round(hw, 2).tolist(),
       'checkpoints': cps, 'spawn': SPAWN}
json.dump(lap, open(f'{ROOT}/src/race/ahvenisto.json', 'w'), separators=(',', ':'))
shape = {'L': np.round(left, 2).tolist(), 'R': np.round(right, 2).tolist(), 'y': np.round(h, 2).tolist(),
         'tilt': np.round(np.array(tr['cross']), 4).tolist(), 'upper': iu, 'lower': il,
         'srcL': tr['srcL'], 'srcR': tr['srcR'], 'wood': tr.get('wood', [385, 1312])}
json.dump(shape, open(f'{ROOT}/src/world/hml/ahvenisto-shape.json', 'w'), separators=(',', ':'))
print('lap %.1f m, %d points, half width %.2f..%.2f, checkpoints %s (%.0f and %.0f m clear), spawn %d'
      % (length, n, hw.min(), hw.max(), cps, lonely(cps[0]), lonely(cps[1]), SPAWN))
