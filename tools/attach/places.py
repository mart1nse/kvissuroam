#!/usr/bin/env python3
"""OpenStreetMap's and Mapillary's things of a city's edge and of the town attached to it, as sources in the city's frame.

  ATTACH=rongu CITY=tartu python3 -I tools/attach/places.py estonia.osm.pbf ETAK_DIR OUT [features]

The baking tools that read them (street_labels.py, busstops.py, osm_pois.py, signs.py, features.py, stream_crossings.py) then
need to know nothing of a town that was moved: the town's things are written with the place they have in the game's map. OUT gets
  area.json      the outline of what is new (the highway's strip and the moved town), L-EST97: AREA= for those tools
  osm.osm.pbf    the extract round both, the town's nodes moved
  nodes.json     its mapped points (lamps, benches, crossings), as features.py's OSM=
  features.json  Mapillary's map features of both (with `features`: asked from its API), as features.py's cache
  etak/          the houses (addresses) and streams of both, as the ETAK layers signs.py and stream_crossings.py read
Data (c) OpenStreetMap contributors, ODbL; (c) Mapillary, CC BY-SA; Maa- ja Ruumiamet.
"""
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import fiona
import osmium
from pyproj import Transformer
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box, mapping, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from town import E0, GRID0, N0, SECTOR, is_town, load  # noqa

PBF, ETAK, OUT = sys.argv[1:4]
T = load()
dE, dN = T['shift']['dE'], T['shift']['dN']
os.makedirs(f'{OUT}/etak', exist_ok=True)
TO, BACK = Transformer.from_crs(4326, 3301, always_xy=True), Transformer.from_crs(3301, 4326, always_xy=True)
sq = lambda s: box(E0 + GRID0 + s[0] * SECTOR, N0 - GRID0 - (s[1] + 1) * SECTOR, E0 + GRID0 + (s[0] + 1) * SECTOR, N0 - GRID0 - s[1] * SECTOR)  # noqa
ALL = [tuple(s) for s in T['new'] + T['touched']]
side = lambda s: bool(is_town(T, GRID0 + (s[0] + .5) * SECTOR, GRID0 + (s[1] + .5) * SECTOR))  # noqa
CITY_A = unary_union([sq(s) for s in ALL if not side(s)])                                  # the city's own ground, real coordinates
TOWN_A = translate(unary_union([sq(s) for s in ALL if side(s)]), -dE, -dN)                 # the town's, its real ones

area = unary_union([Polygon(T['way']), translate(Polygon(T['town']), dE, dN)]).buffer(3).buffer(-3)
json.dump([[round(a, 1), round(b, 1)] for a, b in area.exterior.coords], open(f'{OUT}/area.json', 'w'))


def where(e, n):
    """A real place in the game's map (its own or moved), or None where neither ground has it."""
    p = Point(e, n)
    return (e + dE, n + dN) if TOWN_A.contains(p) else (e, n) if CITY_A.contains(p) else None


# ---- OpenStreetMap: ways that reach either ground, cut to it; relations are not needed
def lonlat(a):
    b = a.buffer(200).bounds
    w, s = BACK.transform(b[0], b[1])
    e, n = BACK.transform(b[2], b[3])
    return w - .003, s - .003, e + .003, n + .003


BOX = [lonlat(CITY_A), lonlat(TOWN_A)]
near = lambda lo, la: any(b[0] < lo < b[2] and b[1] < la < b[3] for b in BOX)  # noqa
t0 = time.time()
at, tags, ways = {}, {}, []
for o in osmium.FileProcessor(PBF, osmium.osm.NODE | osmium.osm.WAY):
    if o.is_node():
        lo, la = o.lon, o.lat
        if near(lo, la):
            q = where(*TO.transform(lo, la))
            if q:
                at[o.id] = BACK.transform(*q)
                if len(o.tags):
                    tags[o.id] = dict(o.tags)
    elif len(o.tags):
        r = [n.ref for n in o.nodes]
        if any(k in at for k in r):
            ways.append((o.id, dict(o.tags), r))
path = f'{OUT}/osm.osm.pbf'
if os.path.exists(path):
    os.remove(path)
w = osmium.SimpleWriter(path)
for k in sorted(at):
    w.add_node(osmium.osm.mutable.Node(id=k, location=at[k], tags=tags.get(k, {})))
nw = 0
for k, t, r in sorted(ways):
    runs, run = [], []                                       # (a way that goes off the ground and comes back: its longest stretch on it)
    for n in r:
        if n in at:
            run.append(n)
        else:
            runs.append(run)
            run = []
    runs.append(run)
    best = max(runs, key=len)
    if len(best) > 1:
        w.add_way(osmium.osm.mutable.Way(id=k, nodes=best, tags=t))
        nw += 1
w.close()
json.dump({'nodes': [{'t': tags[k], 'll': list(at[k])} for k in sorted(tags)]}, open(f'{OUT}/nodes.json', 'w'), ensure_ascii=False)
print('osm', len(at), 'nodes', nw, 'ways', round(time.time() - t0), 's', flush=True)

# ---- ETAK's houses and streams
for name in ('E_401_hoone_ka', 'E_203_vooluveekogu_j'):
    src_path = next((p for p in (f'{d}/{name}.shp' for d in ETAK.split(',')) if os.path.exists(p)), None)
    if not src_path:
        continue
    with fiona.open(src_path) as src:
        with fiona.open(f'{OUT}/etak/{name}.shp', 'w', driver='ESRI Shapefile', crs=src.crs, schema=src.schema, encoding='utf-8') as dst:
            n = 0
            for a, de, dn in ((CITY_A, 0, 0), (TOWN_A, dE, dN)):
                for f in src.filter(bbox=a.bounds):
                    g = shape(f['geometry'])
                    if a.contains(g.representative_point()) if name.startswith('E_401') else a.intersects(g):
                        dst.write({'type': 'Feature', 'geometry': mapping(translate(g, de, dn)), 'properties': dict(f['properties'])})
                        n += 1
    print(name, n, flush=True)

# ---- Mapillary's features, asked where they really are
if 'features' in sys.argv[4:]:
    API = 'https://graph.mapillary.com/map_features?limit=2000&fields=id,object_value,geometry,aligned_direction&bbox='

    def ask(b, deep=0):
        for k in range(5):
            p = subprocess.run(['curl', '-s', '--max-time', '90', API + ','.join(f'{v:.6f}' for v in b)], capture_output=True)
            try:
                d = json.loads(p.stdout)['data']
                break
            except Exception:  # noqa
                time.sleep(2 + 3 * k)
        else:
            print('no reply', b)
            return []
        if len(d) >= 2000 and deep < 3:
            mx, my = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            return [x for c in ((b[0], b[1], mx, my), (mx, b[1], b[2], my), (b[0], my, mx, b[3]), (mx, my, b[2], b[3])) for x in ask(c, deep + 1)]
        return d

    cells = []
    for a in (CITY_A, TOWN_A):
        x0, y0, x1, y1 = a.bounds
        for i in range(math.ceil((x1 - x0) / 700)):
            for j in range(math.ceil((y1 - y0) / 700)):
                c = box(x0 + i * 700, y0 + j * 700, x0 + (i + 1) * 700, y0 + (j + 1) * 700)
                if c.intersects(a):
                    p = [BACK.transform(*q) for q in c.exterior.coords]
                    cells.append((min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)))
    out = {}
    with ThreadPoolExecutor(6) as ex:
        for d in ex.map(ask, cells):
            for x in d:
                q = where(*TO.transform(*x['geometry']['coordinates'][:2]))
                if q:
                    out[x['id']] = [x['object_value'], *BACK.transform(*q), x.get('aligned_direction')]
    json.dump(out, open(f'{OUT}/features.json', 'w'))
    print('features', len(out), round(time.time() - t0), 's')
