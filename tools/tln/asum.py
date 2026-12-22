"""The parts of Tallinn (asumid) and the villages round it, off the open map's own boundaries: tools/tln/asum.json, which
tools/tartu/houses.py asks what kind of houses a part of the city has.

    python -I tools/tln/asum.py <estonia.osm.pbf>
"""
import json
import os
import sys

import numpy as np
import osmium
import shapely
import shapely.wkb
from pyproj import Transformer

T = Transformer.from_crs(4326, 3301, always_xy=True)
FAB = osmium.geom.WKBFactory()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'asum.json')
got = {}


class Parts(osmium.SimpleHandler):
    def area(self, a):
        t = a.tags
        if t.get('boundary') != 'administrative' or t.get('admin_level') not in ('9', '10') or 'linnaosa' in t.get('name', ''):
            return
        g = shapely.wkb.loads(FAB.create_multipolygon(a), hex=True)
        c = g.centroid
        if not (24.4 < c.x < 25.05 and 59.3 < c.y < 59.6):
            return
        g = shapely.transform(g, lambda p: np.stack(T.transform(p[:, 0], p[:, 1]), 1))
        g = shapely.transform(g, lambda p: np.stack([p[:, 0] - 548000, 6592000 - p[:, 1]], 1)).simplify(4)
        got[t.get('name')] = [int(t.get('admin_level')), [[[round(x), round(z)] for x, z in q.exterior.coords] for q in getattr(g, 'geoms', [g])]]


Parts().apply_file(sys.argv[1], locations=True, filters=[osmium.filter.KeyFilter('boundary')])
json.dump(dict(sorted(got.items())), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(got), 'parts,', os.path.getsize(OUT) // 1024, 'KB')
