"""Every house of the map: its walls' line, storeys, year, use and what its walls are of, and how high they stand until the roofs are measured (roofs.py).

    python3 -I tools/riga/houses0.py        (1 minute; after register.py and ground.py; writes RIGA_SRC/work/houses.pkl)

The land register's buildings (register.py), and what OpenStreetMap knows beside them (built since, or never registered). Its uses are put into the codes
Helsinki's tools know (110 a house for one family, 121 flats, 319 a shop, 400 offices, 1911 a shed ...).
"""
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground  # noqa: E402
import osm  # noqa: E402

high = C.hel('houses0').high
CONCRETE, BRICK, METAL, STONE, WOOD, GLASS, OTHER = 1, 2, 3, 4, 5, 6, 7
USE = {'1110': 110, '1121': 112, '1122': 121, '1130': 130, '1211': 320, '1212': 330, '1220': 400, '1230': 319, '1241': 500, '1242': 512, '1251': 910, '1252': 1210, '1261': 710, '1262': 712,
       '1263': 820, '1264': 610, '1265': 740, '1271': 1910, '1272': 730, '1273': 790, '1274': 1911}
OSM = dict(house=110, detached=110, bungalow=110, cabin=1911, semidetached_house=112, terrace=112, apartments=121, residential=121, dormitory=130, hotel=320, office=400, commercial=319, retail=319, supermarket=319, kiosk=319,
           industrial=910, warehouse=1210, manufacture=910, garage=1911, garages=511, shed=1911, hut=1911, school=820, kindergarten=810, university=820, hospital=610, church=730, cathedral=730, chapel=730, sports_hall=740,
           stadium=740, train_station=500, transportation=500, parking=512, service=1911, roof=1919, carport=1911, greenhouse=1911, civic=710, public=710, grandstand=740)
# (cellars under a yard, tunnels, and what is a hole in the ground)
UNDER = ('pagrabs', 'tunelis', 'bunkur', 'patvertne', 'pazemes')


def main():
    G = ground.Ground(np.load(f'{ground.WORK}/ground.npy', mmap_mode='r'))
    R = pickle.load(open(C.work('register.pkl'), 'rb'))
    d = osm.read()
    O = [(shapely.Polygon(p), t) for p, t, _ in d['w'] if (t.get('building') or 'no') != 'no' and len(p) > 3]
    for o, n, t, _ in d['r']:
        if (t.get('building') or 'no') != 'no':
            O += [(shapely.Polygon(q, [h for h in n if len(h) > 3 and shapely.Polygon(q).contains(shapely.Point(h[0]))]), t) for q in o if len(q) > 3]
    O = [(g if g.is_valid else shapely.make_valid(g), t) for g, t in O]
    og = np.array([g for g, _ in O])
    ot = shapely.STRtree(og)
    zone = shapely.union_all([C.box(i, j) for i, j in C.squares()])
    shapely.prepare(zone)
    out = []

    def add(g, use, n, year, mat, src, key, **more):
        for p in shapely.get_parts(shapely.make_valid(g)):
            if p.geom_type != 'Polygon' or p.area < 5:
                continue
            p = shapely.simplify(shapely.orient_polygons(p), 0.05)
            c = p.representative_point()
            if zone.contains(c):
                out.append({'g': p, 'use': use, 'n': n, 'year': year, 'mat': mat, 'src': src, 'key': key, 'at': (c.x, c.y), **more})
    # ---- the register's
    keep = []
    for r in R:
        name = r['name'].lower()
        if any(w in name for w in UNDER) and r['n'] < 1 or 'zem pagalma' in name or 'tunel' in name:
            continue
        keep.append(r)
    a = shapely.area([r['g'] for r in keep])
    order = np.argsort(-a)                                  # (what lies whole inside a larger one is a part of it)
    keep = [keep[i] for i in order]
    g = np.array([r['g'] for r in keep])
    T = shapely.STRtree(g)
    a = shapely.area(g)
    i, j = T.query(g, predicate='intersects')
    m = i < j
    i, j = i[m], j[m]
    v = shapely.area(shapely.intersection(g[i], g[j])) / a[j]
    gone = set(j[v > 0.6].tolist())
    keep = [r for k, r in enumerate(keep) if k not in gone]
    for r in keep:
        k = ot.query(r['g'], predicate='intersects')
        t = {}
        if len(k):
            s = shapely.area(shapely.intersection(og[k], r['g']))
            if s.max() > 0.4 * r['g'].area or s.max() > 0.5 * og[k][s.argmax()].area:
                t = O[k[s.argmax()]][1]
        use = USE.get(r['use'])
        area, name = r['g'].area, r['name'].lower()
        if use is None:
            use = OSM.get(t.get('building')) or (1911 if area < 60 else 1919)
        if use == 1911 and area > 260:
            use = 1919
        if use == 512 and area < 80:
            use = 511
        n = r['n'] or (int(t['building:levels']) if (t.get('building:levels') or '').isdigit() else 0)
        more = {}
        if 'nojume' in name or t.get('building') in ('roof', 'carport'):
            more['open'] = True                             # (a roof on posts)
        elif 'siltumn' in name:
            more['glass'] = True
        add(r['g'], use, n, r['year'], r['mat'], 'V', r['code'], kind=r['name'].strip(), roof=r['roof'], wall=r['wall'], road=r['road'] or t.get('addr:street', ''), no=r['no'] or t.get('addr:housenumber', ''), tags={k: v for k, v in t.items() if k.startswith(('building', 'roof', 'height', 'name', 'shop', 'amenity', 'brand', 'historic', 'tourism', 'min_'))}, **more)
    n0 = len(out)
    # ---- OpenStreetMap's own
    g = np.array([h['g'] for h in out])
    T = shapely.STRtree(g)
    for q, (p, t) in enumerate(O):
        if t.get('location') == 'underground' or t.get('building') in ('ruins', 'construction') or (t.get('layer') or '0').startswith('-'):
            continue
        k = T.query(p, predicate='intersects')
        if len(k) and shapely.area(shapely.intersection(g[k], p)).sum() > 0.25 * p.area:
            continue
        if len(k):
            p = shapely.difference(p, shapely.union_all(g[k]).buffer(0.05))
            if p.is_empty:
                continue
        b = t.get('building')
        area = p.area
        n = t.get('building:levels') or ''
        n = int(float(n)) if n.replace('.', '', 1).isdigit() else 0
        use = OSM.get(b) or (319 if t.get('shop') else 1911 if area < 60 else 110 if area < 260 and n < 3 else 121 if n > 2 else 1919)
        y = (t.get('start_date') or '')[:4]
        add(p, use, n, int(y) if y.isdigit() else 0, {'brick': BRICK, 'wood': WOOD, 'glass': GLASS, 'metal': METAL, 'concrete': CONCRETE}.get(t.get('building:material'), 0), 'O', f'o{q}', kind=b, road=t.get('addr:street', ''), no=t.get('addr:housenumber', ''),
            tags={k: v for k, v in t.items() if k.startswith(('building', 'roof', 'height', 'name', 'shop', 'amenity', 'brand', 'historic', 'tourism', 'min_'))}, **({'open': True} if b in ('roof', 'carport') else {}))
    for h in out:
        c = shapely.get_coordinates(h['g'])
        y = G.at(c)
        h['y'] = float(np.percentile(y, 15))
        h['low'] = float(y.min())
        h['h'] = high(h['use'], h['n'], h['g'].area)
    pickle.dump(out, open(f'{ground.WORK}/houses.pkl', 'wb'), 5)
    print(len(out), 'houses;', n0, 'of the register,', len(out) - n0, 'of OpenStreetMap;', len(gone), 'parts of a larger one;', sum(bool(h.get('open')) for h in out), 'roofs on posts; tallest', sorted([round(h['h']) for h in out])[-5:])


if __name__ == '__main__':
    main()
