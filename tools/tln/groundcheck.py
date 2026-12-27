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
P = json.load(open(f'{ROOT}/src/world/{src}/halls/{name}.json')); C, S = math.cos(P['yaw']), math.sin(P['yaw']); ox, oz = P['o']
mapdata.SEC = os.path.join(ROOT, 'public', 'data', data, 'sec')
W = lambda u, v: (ox + u * C + v * S, oz - u * S + v * C)
F = [(Polygon(f['p']).buffer(-0.05), f['y'] if isinstance(f['y'], list) else [f['y'], 0, 0]) for f in P['floors']]; D = [(Polygon(d['p']), d['y'], d.get('up')) for d in P.get('dig', [])]
node = {(i, j): y for i, j, y in P.get('sunk', [])}
def H(i, j):
    if (i, j) not in node:
        x, z = i * 2.0, j * 2.0; h = float(mapdata.ground(x, z)); a, b = x - ox, z - oz; u, v = a * C - b * S, a * S + b * C
        for p, y, up in D:
            if (up or h > y) and contains_xy(p, u, v): h = y
        node[i, j] = h
    return node[i, j]
bad = []
for u in np.arange(min(f[0].bounds[0] for f in F), max(f[0].bounds[2] for f in F), 0.7):
    for v in np.arange(min(f[0].bounds[1] for f in F), max(f[0].bounds[3] for f in F), 0.7):
        y = [q[0] + q[1] * u + q[2] * v for p, q in F if contains_xy(p, u, v)]
        if not y: continue
        x, z = W(u, v); i, j = math.floor(x / 2), math.floor(z / 2); f, g = x / 2 - i, z / 2 - j
        h = (H(i, j) * (1 - f) + H(i + 1, j) * f) * (1 - g) + (H(i, j + 1) * (1 - f) + H(i + 1, j + 1) * f) * g
        if h > max(y) - 0.02: bad.append((round(u), round(v), round(h - max(y), 2)))
print(name, len(bad), 'places where the ground shows'); seen = {}
for u, v, h in bad: k = (u // 5 * 5, v // 5 * 5); seen[k] = max(seen.get(k, 0), h)
for k, h in sorted(seen.items()): print('  u, v', k, 'by', h)
