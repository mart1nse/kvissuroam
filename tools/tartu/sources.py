"""What houses.py and walks.py read besides the map: the Land Board's houses (ETAK) and OpenStreetMap's houses, doors, ways and
crossings round the centre and Karlova, in the game's own metres.

    python -I tools/tartu/sources.py <estonia.osm.pbf> <E_401_hoone_ka.shp> [workdir, /tmp/tt]        # a minute and a half

estonia.osm.pbf: Geofabrik's extract (one lies in the project's shared folder); E_401_hoone_ka.shp: ETAK_Eesti_SHP_ehitised.zip
from geoportaal.maaruum.ee. Writes etak.json, osm.json and osmroads.json into the work folder: never part of the build.
Another city: its frame and its box (E and N, in the national grid) in the two lines under this.
"""
import json
import os
import sys

import osmium
import shapefile
from pyproj import Transformer

E0, N0 = 657800, 6477150                                          # the game's x = E - E0, z = N0 - N
BOX = (658150, 6472100, 660750, 6475500)                          # W, S, E, N: the squares and a street more round them


def main():
    pbf, shp = sys.argv[1:3]
    out = sys.argv[3] if len(sys.argv) > 3 else '/tmp/tt'
    inside = lambda x, y, m=0: BOX[0] - m < x < BOX[2] + m and BOX[1] - m < y < BOX[3] + m
    rows = []
    for q in shapefile.Reader(shp, encoding='utf-8').iterShapeRecords():
        b = q.shape.bbox if q.shape.points else None
        if not b or not inside((b[0] + b[2]) / 2, (b[1] + b[3]) / 2):
            continue
        ends = list(q.shape.parts) + [len(q.shape.points)]
        rows.append({'ring': [[round(x - E0, 2), round(N0 - y, 2)] for x, y, *_ in q.shape.points[ends[0]:ends[1]]], **{k: (str(v) if v is not None else None) for k, v in q.record.as_dict().items()}})
    json.dump(rows, open(os.path.join(out, 'etak.json'), 'w'), ensure_ascii=False)
    to = Transformer.from_crs(4326, 3301, always_xy=True)
    ll = Transformer.from_crs(3301, 4326, always_xy=True)
    (w, s), (e, n) = ll.transform(BOX[0] - 500, BOX[1] - 500), ll.transform(BOX[2] + 500, BOX[3] + 500)
    houses, doors, ways, spots = [], [], [], []
    is_house, is_way = ('building', 'shop', 'amenity', 'entrance', 'office'), ('highway', 'barrier', 'kerb', 'area:highway', 'footway')
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter(*is_house, *is_way)):
        tags = dict(o.tags)
        a, b = any(k in tags for k in is_house), any(k in tags for k in is_way)
        if o.is_node():
            if w < o.lon < e and s < o.lat < n:
                x, y = to.transform(o.lon, o.lat)
                if a:
                    doors.append([round(x - E0, 1), round(N0 - y, 1), tags])
                if b:
                    spots.append([round(x - E0, 2), round(N0 - y, 2), tags])
        elif o.is_way():
            q = [(c.lon, c.lat) for c in o.nodes if c.location.valid()]
            if not any(w < c[0] < e and s < c[1] < n for c in q):
                continue
            r = [to.transform(*c) for c in q]
            r = [[round(x - E0, 2), round(N0 - y, 2)] for x, y in r]
            if 'building' in tags:
                houses.append([r, tags])
            if b:
                ways.append([o.id, r, tags])
    json.dump({'b': houses, 'p': doors}, open(os.path.join(out, 'osm.json'), 'w'))
    json.dump({'w': ways, 'p': spots}, open(os.path.join(out, 'osmroads.json'), 'w'))
    print(len(rows), 'ETAK houses;', len(houses), 'OSM houses,', len(doors), 'doors and shops;', len(ways), 'ways,', len(spots), 'crossings')


main()
