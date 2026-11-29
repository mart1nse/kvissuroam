"""OpenStreetMap's bridges and tunnels on the map: CITY=tallinn python3 tools/bake/osm_bridges.py ESTONIA.osm.pbf OUT.json

Every road, path and railway way tagged bridge=*, tunnel=* or layer=* that touches the drivable outline, in game
coordinates ({id, hw, rw, br, tu, ly, name, ref, pts}), for lidar_decks.py --osm=OUT.json (29 Nov 2026: the national
road data has no bridge level on many of Tallinn's viaducts). The Estonia extract is in the project's shared folder
(estonia-261115.osm.pbf): no OpenStreetMap server answers the cloud session. Needs pyosmium, pyproj, shapely."""
import json
import sys

import osmium
from pyproj import Transformer
from shapely.geometry import LineString, Polygon
from shapely.prepared import prep

from config import BOUNDARY, E0, N0

tr = Transformer.from_crs(4326, 3301, always_xy=True)
poly = Polygon(BOUNDARY).buffer(0)
pp = prep(poly)
lo = tr.transform(*poly.bounds[:2], direction='INVERSE')
hi = tr.transform(*poly.bounds[2:], direction='INVERSE')
out = []


class H(osmium.SimpleHandler):
    def way(self, w):
        t = w.tags
        hw, rw = t.get('highway'), t.get('railway')
        if not (hw or rw in ('rail', 'tram', 'light_rail', 'subway', 'narrow_gauge')):
            return
        br, tu, ly = t.get('bridge'), t.get('tunnel'), t.get('layer')
        if not (br and br != 'no') and not (tu and tu != 'no') and not (ly and ly != '0'):
            return
        try:
            pts = [(n.lon, n.lat) for n in w.nodes]
        except osmium.InvalidLocationError:
            return
        if not any(lo[0] < a < hi[0] and lo[1] < b < hi[1] for a, b in pts):
            return
        xy = [tr.transform(a, b) for a, b in pts]
        if len(xy) < 2 or not pp.intersects(LineString(xy)):
            return
        out.append(dict(id=w.id, hw=hw, rw=rw, br=br, tu=tu, ly=ly, name=t.get('name', ''), ref=t.get('ref', ''),
                        pts=[[round(x - E0, 1), round(N0 - y, 1)] for x, y in xy]))


H().apply_file(sys.argv[1], locations=True)
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'ways')
