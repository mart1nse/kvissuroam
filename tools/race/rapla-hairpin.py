#!/usr/bin/env python3
"""The Rapla lap's inside (left) edge round the last hairpin, made a smooth curve (Martin, 13 Dec 2026, on the kerbs
drawn over the air photo: "this kerb should not be cut in the middle. make it reach fuly from one end to another. make
the corner nice and round").

tools/race/rapla-edges.py follows the white line, and round this hairpin the line is under the kerb's pale blocks and
the photo's two flights meet: the traced edge had straight pieces and corners of up to 0.3 m where the tarmac's own
edge is one arc. This runs after it (a run of rapla-edges.py --write needs this again): a smoothing spline through
the left edge of lap points FROM..TO, the right edge kept where it is, and the lap's points and half widths there
set so that their edges are those two. A second run moves nothing much (a smooth line stays).

  python3 tools/race/rapla-hairpin.py [--write]
"""
import json, os, sys
import numpy as np
from scipy.interpolate import splprep, splev

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src/race/rapla.json')
FROM, TO, SM = 450, 474, 0.2            # lap points, and how far (m) a point may be moved for smoothness, about
L = json.load(open(F)); P = np.array(L['pts'], float); HW = np.array(L['hw'], float); N = len(P)


def norm(Q):
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    return np.stack([-T[:, 1], T[:, 0]], 1)


NR = norm(P); left = P - NR * HW[:, None]; right = P + NR * HW[:, None]
idx = np.arange(FROM, TO + 1); w = np.ones(len(idx)); w[:3] = w[-3:] = 20      # (the ends stay)
tck, u = splprep(left[idx].T, w=w, s=len(idx) * SM ** 2)
goal = left.copy(); goal[idx] = np.array(splev(u, tck)).T
print('the left edge moved by at most %.2f m' % np.linalg.norm(goal - left, axis=1).max())
P2 = P.copy(); H2 = HW.copy(); m = np.zeros(N, bool); m[idx] = True
for _ in range(400):                    # (a point's way across comes from its neighbours, so step by step)
    n = norm(P2); eL = goal - (P2 - n * H2[:, None]); eR = right - (P2 + n * H2[:, None])
    P2[m] += 0.4 * ((eL + eR) / 2)[m]; H2[m] += 0.4 * (((eR - eL) / 2) * n).sum(1)[m]
L['pts'] = [[round(float(x), 2), round(float(z), 2)] for x, z in P2]; L['hw'] = [round(float(h), 2) for h in H2]
L['length'] = round(float(np.linalg.norm(np.roll(P2, -1, 0) - P2, axis=1).sum()), 1)
print('lap', L['length'], 'm')
if '--write' in sys.argv: json.dump(L, open(F, 'w'), separators=(',', ':'))
