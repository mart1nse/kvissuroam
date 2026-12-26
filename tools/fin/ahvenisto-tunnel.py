#!/usr/bin/env python3
"""The first corner's bridge over the access road as wide as the real one: from the outer rail to the inner wall.

bake.py lays the lid over the access road's tunnel half a metre past the tarmac on both sides, where the barriers stood by the first
guess. Martin's recording and the drone model of the place (26 Dec 2026, ahvenisto-dress.py FIRST_WALL and FIRST_OUT) have the concrete wall 2 to
3.6 m past the tarmac there, on the bridge's own edge, and the outer rail 1.2 to 1.4 m past it: the lid ended short of both, and
the wall stood down in the cutting. Here the lid's edges are laid to them, each station's middle moved sideways, its top the
same tilted plane, so the road on it keeps its heights to the last centimetre. Nothing else of the map changes.

  python3 tools/fin/ahvenisto-tunnel.py        (a second; after bake.py and ahvenisto-dress.py, any number of times)
"""
import json, os
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
VECTORS = os.path.join(ROOT, 'public/data/hml/vectors.json')
INSIDE = 0.12                     # m the lid ends before the middle of the wall and of the rail
NAME = '"n":"Ahvenisto tunnel"'

text = open(VECTORS, encoding='utf-8').read()
key = text.index(NAME); a = text.rindex('{"k":', 0, key)
deck, used = json.JSONDecoder().raw_decode(text[a:])
runs = json.load(open(os.path.join(ROOT, 'src/world/hml/ahvenisto-rails.json')))
runs = runs['runs'] if isinstance(runs, dict) else runs
shape = json.load(open(os.path.join(ROOT, 'src/world/hml/ahvenisto-shape.json')))
L, R = np.array(shape['L'])[:, :2], np.array(shape['R'])[:, :2]
wall = next(r['pts'] for r in runs if r['kind'] == 'wall' and r.get('fence'))
rail = next(r['pts'] for r in runs if r['from'] == 80 and r['side'] == -1)


def reach(line, p, way):
    """how far from p along `way` the line is crossed (m)"""
    best = None
    for (x0, z0), (x1, z1) in zip(np.array(line)[:-1, :2], np.array(line)[1:, :2]):
        m = np.array([[way[0], x0 - x1], [way[1], z0 - z1]])
        if abs(np.linalg.det(m)) < 1e-9: continue
        t, f = np.linalg.solve(m, [x0 - p[0], z0 - p[1]])
        if 0 <= f <= 1 and 0 < t < 20 and (best is None or t < best): best = t
    return best


pts, hw = np.array(deck['pts']), deck['hw']
mid = (L + R) / 2
first = int(np.argmin(np.hypot(*(mid - pts[0, :2]).T)))
rows = []
for k, (x, z, hr, hl) in enumerate(pts):
    i = first + k
    way = R[i] - L[i]; way /= np.hypot(*way)                              # (to the driver's right)
    off = float(np.dot([x, z] - mid[i], way))                            # (where the lid's middle is now)
    slope, level = (hr - hl) / (2 * hw), (hr + hl) / 2 - off * (hr - hl) / (2 * hw)
    rows.append((mid[i], way, slope, level, reach(rail, mid[i], -way), reach(wall, mid[i], way)))
known = [k for k, r in enumerate(rows) if r[4] and r[5]]
left = np.interp(range(len(rows)), known, [rows[k][4] for k in known]) - INSIDE
right = np.interp(range(len(rows)), known, [rows[k][5] for k in known]) - INSIDE
new_hw = round(float(np.min(left + right)) / 2, 2)
new = []
for (m, way, slope, level, _, _), lo, ro in zip(rows, left, right):
    c = ro - new_hw                                                       # (its right edge on the wall, its left one at the rail or a little short of it)
    q = m + way * c
    new.append([round(float(v), 2) for v in (*q, level + slope * (c + new_hw), level + slope * (c - new_hw))])
print('stations %d to %d: %.2f m wide, now %.2f; the edges before the wall and the rail by %.2f and %.2f to %.2f m' % (
    first, first + len(rows) - 1, 2 * hw, 2 * new_hw, INSIDE, INSIDE + min(left + right - 2 * new_hw), INSIDE + max(left + right - 2 * new_hw)))
deck.update(hw=new_hw, pts=new)
open(VECTORS, 'w', encoding='utf-8').write(text[:a] + json.dumps(deck, separators=(',', ':'), ensure_ascii=False) + text[a + used:])
