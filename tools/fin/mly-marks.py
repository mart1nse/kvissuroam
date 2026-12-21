"""Road markings Mapillary found in its street photos over the map's box: zebra crossings and stop lines (Martin, 21 Dec
2026: "What about roads and white lines and tile roads").

    python3 tools/fin/mly-marks.py tools/fin/marks.json

Mapillary's map features (graph.mapillary.com/map_features; the environment's proxy signs the requests, no token
here), in tiles of 0.008 by 0.015 degrees over the outline's box. Detections of one crossing within 6 m are one
(single linkage), placed at their mean. Writes [[x, z, kind], ...] in game metres, kind 'z' a zebra, 's' a stop line;
tools/fin/bake.py lays them across the street they stand on. Positions only: no picture of Mapillary's is used.
"""
import json
import sys
import time
import urllib.request

import numpy as np
from pyproj import Transformer
from scipy.cluster.hierarchy import fcluster, linkage

E0, N0 = 360365.0, 6765950.0
KINDS = {'marking--discrete--crosswalk-zebra': 'z', 'marking--discrete--stop-line': 's'}
to3067 = Transformer.from_crs(4326, 3067, always_xy=True)
seen = {}
for la in np.arange(60.957, 61.025, 0.008):
    for lo in np.arange(24.359, 24.556, 0.015):
        u = (f'https://graph.mapillary.com/map_features?bbox={lo:.4f},{la:.4f},{lo + 0.015:.4f},{la + 0.008:.4f}'
             f'&object_values={",".join(KINDS)}&fields=id,geometry,object_value&limit=2000')
        d = []
        for _ in range(3):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'Authorization': 'OAuth MLY|x'}), timeout=60))['data']
                break
            except Exception:
                time.sleep(3)
        for e in d:
            seen[e['id']] = e
out = []
for k in KINDS.values():
    pts = []
    for e in seen.values():
        if KINDS[e['object_value']] == k:
            E, N = to3067.transform(*e['geometry']['coordinates'])
            pts.append((E - E0, N0 - N))
    if len(pts) < 2:
        out += [[round(x, 1), round(z, 1), k] for x, z in pts]
        continue
    P = np.array(pts)
    c = fcluster(linkage(P, 'single'), 6.0, 'distance')
    for i in range(1, c.max() + 1):
        x, z = P[c == i].mean(0)
        out.append([round(float(x), 1), round(float(z), 1), k])
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
print(len(seen), 'detections ->', len(out), 'markings')
