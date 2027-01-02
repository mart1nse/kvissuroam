"""Where the map's own ground stands up through the floor of a house one drives into, after what its plan digs away.
    /tmp/bv/bin/python tools/tln/groundcheck.py linnahall [city folder, src/world folder]        # nothing printed but the first line: none"""
import json, math, os, sys
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/blender')
import mapdata
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
name, data, src = (sys.argv[1:] + ['tln', 'tln'][len(sys.argv) - 2:])[:3]
P = json.load(open(f'{ROOT}/src/world/tartu/{name}plan.json' if src == 'tartu' else f'{ROOT}/src/world/{src}/halls/{name}.json')); C, S = math.cos(P['yaw']), math.sin(P['yaw']); ox, oz = P['o']
mapdata.SEC = os.path.join(ROOT, 'public', 'data', *([] if data == 'tartu' else [data]), 'sec')
def high(y):
    """A plan's height as f(u, v): a number, a plane's [a, b, c], or by the way from a middle (halls.py, Round)."""
    if isinstance(y, dict): d, h = zip(*y['t']); return lambda u, v: float(np.interp(math.hypot((u - y['c'][0]) * y['w'][0], (v - y['c'][1]) * y['w'][1]), d, h))
    return (lambda u, v: y[0] + y[1] * u + y[2] * v) if isinstance(y, list) else lambda u, v: y
W = lambda u, v: (ox + u * C + v * S, oz - u * S + v * C)
F = [(Polygon(f['p']).buffer(-0.05), high(f['y'])) for f in P['floors'] + P.get('decks', [])]; D = [(Polygon(d['p']), d['y'], d.get('up')) for d in P.get('dig', [])]
node = {(i, j): y for i, j, y in P.get('sunk', [])}
def H(i, j):
    if (i, j) not in node:
        x, z = i * 2.0, j * 2.0; h = float(mapdata.ground(x, z)); a, b = x - ox, z - oz; u, v = a * C - b * S, a * S + b * C
        for p, y, up in D:
            if (up or h > y) and contains_xy(p, u, v): h = y
        node[i, j] = h
    return node[i, j]
step = 4 if os.environ.get('PHONE') else 2; k = step // 2; cut = [Polygon([c[0:2], c[2:4], c[4:6], c[6:8]]).buffer(0.02) for c in P.get('phonecut', [])] if step == 4 else []; bad = []      # (PHONE=1: a phone draws the ground in triangles of 4 m)
for u in np.arange(min(f[0].bounds[0] for f in F), max(f[0].bounds[2] for f in F), 0.7):
    for v in np.arange(min(f[0].bounds[1] for f in F), max(f[0].bounds[3] for f in F), 0.7):
        y = [q(u, v) for p, q in F if contains_xy(p, u, v)]
        if not y: continue
        x, z = W(u, v); i, j = math.floor(x / step) * k, math.floor(z / step) * k; f, g = x / step - i / k, z / step - j / k
        a, b, c, d = H(i, j), H(i + k, j), H(i, j + k), H(i + k, j + k)      # (what a wheel feels, and what is drawn: two triangles, cut from b to c)
        h = a + (b - a) * f + (c - a) * g if f + g <= 1 else d + (c - d) * (1 - f) + (b - d) * (1 - g)
        if step == 2: h = max(h, (a * (1 - f) + b * f) * (1 - g) + (c * (1 - f) + d * f) * g)
        if h > min(y) - 0.02 and not any(contains_xy(c, u, v) for c in cut): bad.append((round(u), round(v), round(h - min(y), 2)))
print(name, len(bad), 'places where the ground shows'); seen = {}
for u, v, h in bad: k = (u // 5 * 5, v // 5 * 5); seen[k] = max(seen.get(k, 0), h)
for k, h in sorted(seen.items()): print('  u, v', k, 'by', h)
