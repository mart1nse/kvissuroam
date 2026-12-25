"""OpenStreetMap over the city, in game metres (c OpenStreetMap contributors, ODbL): streets, waters, houses with their storeys, lamps, shops.

    RIGA_SRC=... python3 -I tools/riga/osm.py            (some minutes; pip install shapely pyproj; writes RIGA_SRC/osm/riga.pkl)

Asked of overpass.openstreetmap.fr a box of 3 km at a time and kept as it came in osm/raw; what is there is not asked for again. The file is a
dict: n, a list of (x, z, tags); w, a list of (points, tags, id); r, a list of (outer rings, inner rings, tags, id).
"""
import json
import os
import pickle
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

URL, T = 'https://overpass.openstreetmap.fr/api/interpreter', 3000
RAW, FILE = os.path.join(C.SRC, 'osm', 'raw'), os.path.join(C.SRC, 'osm', 'riga.pkl')


def read():
    return pickle.load(open(FILE, 'rb'))


def ask(q, f, tries=6):
    if os.path.exists(f):
        return True
    for k in range(tries):
        try:
            r = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'map-build/1.0'})
            b = urllib.request.urlopen(r, timeout=300).read()
            if 'remark' in json.loads(b):
                raise ValueError('cut short')
            open(f + '.part', 'wb').write(b)
            os.rename(f + '.part', f)
            return True
        except Exception as e:                       # (too busy, or cut off: again a little later)
            print('again', os.path.basename(f), str(e)[:80], flush=True)
            time.sleep(8 + 12 * k)
    return False


def fetch():
    import shapely
    from pyproj import Transformer
    back = Transformer.from_crs(C.EPSG, 4326, always_xy=True)
    a = C.outline().buffer(700)
    x0, z0, x1, z1 = a.bounds
    os.makedirs(RAW, exist_ok=True)
    jobs = []
    for i, x in enumerate(np.arange(x0, x1, T)):
        for j, z in enumerate(np.arange(z0, z1, T)):
            if a.intersects(shapely.box(x, z, x + T, z + T)):
                lo, la = back.transform([C.E0 + x, C.E0 + x + T, C.E0 + x, C.E0 + x + T], [C.N0 - z, C.N0 - z, C.N0 - z - T, C.N0 - z - T])
                b = f'({min(la):.5f},{min(lo):.5f},{max(la):.5f},{max(lo):.5f})'
                q = f'[out:json][timeout:280];(node{b}(if:count_tags()>0);way{b}(if:count_tags()>0);rel{b}[type~"^(multipolygon|building|bridge)$"];);out geom qt;'
                jobs.append((q, os.path.join(RAW, f'{i}_{j}.json')))
    with ThreadPoolExecutor(2) as ex:
        ok = sum(ex.map(lambda t: ask(*t), jobs))
    print(ok, 'of', len(jobs), 'boxes')
    return ok == len(jobs)


def rings(lines):
    """Rings out of the pieces of a relation's border, whichever way each piece runs."""
    out, left = [], [list(map(tuple, q)) for q in lines if len(q) > 1]
    while left:
        r = left.pop()
        grew = True
        while r[0] != r[-1] and grew:
            grew = False
            for k, q in enumerate(left):
                if q[0] == r[-1]:
                    r += q[1:]
                elif q[-1] == r[-1]:
                    r += q[::-1][1:]
                else:
                    continue
                left.pop(k)
                grew = True
                break
        if r[0] == r[-1] and len(r) > 3:
            out.append(np.array(r))
    return out


def main():
    from pyproj import Transformer
    if not fetch():
        sys.exit('some boxes did not come: run it again')
    to = Transformer.from_crs(4326, C.EPSG, always_xy=True)

    def xz(g):
        e, n = to.transform([p['lon'] for p in g], [p['lat'] for p in g])
        return np.c_[np.asarray(e) - C.E0, C.N0 - np.asarray(n)].round(2)
    n, w, r = {}, {}, {}
    for f in sorted(os.listdir(RAW)):
        if not f.endswith('.json'):
            continue
        for o in json.load(open(os.path.join(RAW, f)))['elements']:
            t, i = o.get('tags') or {}, o['id']
            if o['type'] == 'node':
                n.setdefault(i, (o['lon'], o['lat'], t))
            elif o['type'] == 'way' and i not in w and len(o.get('geometry') or []) > 1:
                w[i] = (xz(o['geometry']), t, i)
            elif o['type'] == 'relation' and i not in r:
                part = {'outer': [], 'inner': []}
                for m in o['members']:
                    if m['type'] == 'way' and m.get('geometry') and all(m['geometry']):
                        part['inner' if m['role'] == 'inner' else 'outer'].append(xz(m['geometry']))
                r[i] = (rings(part['outer']), rings(part['inner']), t, i)
    P = np.array([q[:2] for q in n.values()])
    e, m = to.transform(P[:, 0], P[:, 1])
    N = [(round(a - C.E0, 2), round(C.N0 - b, 2), q[2]) for a, b, q in zip(e, m, n.values())]
    pickle.dump(dict(n=N, w=list(w.values()), r=list(r.values())), open(FILE, 'wb'), 5)
    print(len(N), 'points,', len(w), 'lines,', len(r), 'relations')


if __name__ == '__main__':
    main()
