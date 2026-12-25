"""The road network with its widths, lanes and bridges, out of OpenStreetMap.

    python3 -I tools/riga/roads.py          (half a minute; after osm.py; writes RIGA_SRC/work/links.pkl)

A link is a road's middle line as the map has it, with its name, class, direction, lanes and what it is laid of. No register gives a
width in Riga: a carriageway is as wide as its lanes and its parking lanes are together, and never wider than where the pavements beside
it leave room (the map has both sides' as lines of their own on most main streets). Heights are 0 here: ground.py gives them, the laser
scan the bridges'.
"""
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import osm  # noqa: E402

LINKS = C.work('links.pkl')
CLS = {'motorway': 1, 'trunk': 1, 'primary': 2, 'secondary': 3, 'tertiary': 4, 'unclassified': 5, 'residential': 5, 'busway': 5, 'living_street': 6, 'pedestrian': 6, 'service': 7}
FOOT = {'footway', 'path', 'cycleway', 'steps', 'bridleway', 'track'}
LANE = {1: 3.6, 2: 3.4, 3: 3.3, 4: 3.2, 5: 3.0, 6: 2.8, 7: 2.9}                       # a lane's width by the road's class
LOOSE = {'gravel', 'fine_gravel', 'compacted', 'unpaved', 'ground', 'dirt', 'sand', 'earth', 'grass', 'pebblestone', 'mud', 'grass_paver'}
STONE = {'sett', 'cobblestone', 'unhewn_cobblestone', 'paving_stones', 'cobblestone:flattened', 'bricks'}
PARK = {'lane': 2.2, 'marked': 2.2, 'yes': 2.0, 'half_on_kerb': 1.2, 'on_kerb': 0.0, 'street_side': 0.0}


def num(v, d=None):
    try:
        return float(str(v).split(';')[0].replace(',', '.').split()[0])
    except (ValueError, IndexError):
        return d


def level(t):
    """Above the ground, on it or under it."""
    k = num(t.get('layer'), 0)
    if t.get('bridge', 'no') not in ('no', ''):
        return max(1, int(k))
    if t.get('tunnel') == 'yes' or t.get('covered') == 'yes' and k < 0:
        return min(-1, int(k))
    return 0


def kind(h, t):
    if h.endswith('_link'):
        return 'Ramp või ühenduste'
    if h in ('motorway', 'trunk') and num(t.get('maxspeed'), 50) >= 70:
        return 'Põhimaantee'
    if h in ('motorway', 'trunk', 'primary'):
        return 'Tugimaantee'
    return 'Muu tee' if h == 'service' else 'Tänav'


def width(h, t, one, n):
    """A carriageway's width by what the map says of it."""
    c = CLS[h.replace('_link', '')]
    w = num(t.get('width'))
    if w and 2.4 <= w <= 24 and h != 'service':
        return w
    fast = num(t.get('maxspeed'), 50) >= 70
    if h == 'service':
        return {'driveway': 3.0, 'parking_aisle': 5.4, 'alley': 3.2, 'drive-through': 3.2, 'fuel': 5.0, 'emergency_access': 3.4}.get(t.get('service'), 3.6 if one else 4.6)
    if h == 'pedestrian':
        return 5.0
    if h == 'living_street':
        w = 3.6 if one or n == 1 else 5.0
    elif h.endswith('_link'):
        w = 5.0 if n < 2 else 3.5 * n
    else:
        w = n * (3.75 if h == 'motorway' else LANE[c] + (0.15 if fast else 0)) + (0.6 if n > 1 else 1.0)
        if fast and c <= 2:                                       # (a main road's hard edge past its lines)
            w += 1.6
    for side in ('left', 'right'):
        p = t.get('parking:' + side) or t.get('parking:both')
        if p in PARK:
            deep = {'perpendicular': 4.8, 'diagonal': 4.4}.get(t.get(f'parking:{side}:orientation') or t.get('parking:both:orientation'), None)
            w += deep if deep and p == 'lane' else PARK[p]
        elif p is None and c in (4, 5) and h != 'busway' and one and n == 1:
            w += 1.1                                            # (a one way street has cars along one kerb)
    return w


def room(links, walks):
    """No carriageway wider than the pavements beside it leave it: half a pavement's width past its line is the kerb."""
    T = shapely.STRtree(walks)
    n = 0
    for r in links:
        if r['foot'] or r['lvl'] or r['h'] in ('service', 'pedestrian'):
            continue
        g = shapely.LineString(r['pts'][:, :2])
        if g.length < 12:
            continue
        d = np.arange(6, g.length - 4, 6.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, d))
        q = shapely.get_coordinates(shapely.line_interpolate_point(g, d + 0.5)) - p
        q /= np.maximum(np.hypot(*q.T), 1e-9)[:, None]
        side = []
        for sd in (1, -1):
            e = np.c_[p[:, 0] - sd * q[:, 1] * 13, p[:, 1] + sd * q[:, 0] * 13]
            ray = shapely.linestrings(np.stack([p, e], 1))
            i, j = T.query(ray, predicate='intersects')
            far = np.full(len(p), np.nan)
            if len(i):
                x = shapely.distance(shapely.points(p[i]), shapely.intersection(ray[i], walks[j]))
                for a, b in zip(i, x):
                    far[a] = np.fmin(far[a], b)
            side.append(far)
        s = np.nansum([np.nanpercentile(v, 30) if np.isfinite(v).mean() > 0.5 else np.nan for v in side])
        both = all(np.isfinite(v).mean() > 0.5 for v in side)
        if both:
            most = s - 2 * 1.2
            if 2.8 <= most < r['w']:
                r['w'] = float(most)
                n += 1
    print(n, 'streets narrowed to what their pavements leave')


def main():
    d = osm.read()
    zone = shapely.union_all([C.box(i, j) for i, j in C.squares()]).buffer(-0.01)
    shapely.prepare(zone)
    lots = [shapely.Polygon(p) for p, t, _ in d['w'] if t.get('amenity') == 'parking' and t.get('parking', 'surface') in ('surface', 'lane', 'street_side') and len(p) > 3]
    lots = np.array([q if q.is_valid else q.buffer(0) for q in lots])
    LT = shapely.STRtree(lots)
    links, areas = [], 0
    for p, t, i in d['w']:
        h = t.get('highway')
        if not h or h.replace('_link', '') not in CLS and h not in FOOT or t.get('area') == 'yes' or t.get('indoor') == 'yes':
            areas += t.get('area') == 'yes'
            continue
        p = p[np.r_[True, np.any(np.abs(np.diff(p, axis=0)) > 0.01, axis=1)]]
        if len(p) < 2:
            continue
        g = shapely.LineString(p)
        if not zone.intersects(g):
            continue
        foot, lvl = h in FOOT, level(t)
        if h == 'track':
            foot = False
        surf = t.get('surface') or ''
        r = {'name': t.get('name') or '', 'sv': '', 'ty': 1 if h == 'motorway' else 6 if h.endswith('_link') else 8 if foot else 10 if h == 'service' else 3, 'cls': CLS.get(h.replace('_link', ''), 8), 'h': h,
             'lvl': lvl, 'one': t.get('oneway') in ('yes', '-1') or t.get('junction') == 'roundabout', 'town': 0, 'mtk': 0, 'foot': foot, 'gravel': surf in LOOSE, 'stone': surf in STONE, 'surf': surf, 'id': i,
             'real': False, 'tags': {k: v for k, v in t.items() if k.split(':')[0] in ('service', 'sidewalk', 'cycleway', 'turn', 'maxspeed', 'lit', 'embedded_rails', 'trolley_wire', 'lane_markings', 'tunnel', 'junction', 'access', 'ref', 'footway', 'width', 'layer', 'psv', 'lanes', 'parking', 'segregated', 'shoulder')}}
        if t.get('oneway') == '-1':
            p = p[::-1]
        if foot:
            r['w'] = min(num(t.get('width'), 0) or {'cycleway': 2.4, 'steps': 2.4, 'path': 1.4}.get(h, 2.0), 8)
        elif h == 'track':
            r.update(type='Muu tee', w=3.0, gravel=surf not in ('asphalt', 'paved', 'concrete'), cls=7)
        else:
            if h == 'service' and not lvl:
                if t.get('service') == 'driveway' and g.length < 26:
                    continue                                    # (a drive up to a door: painted with the ground, no road of the map)
                k = LT.query(g, predicate='intersects')
                if t.get('service') == 'parking_aisle' and len(k) and shapely.length(shapely.intersection(shapely.union_all(lots[k]), g)) > 0.8 * g.length:
                    continue                                    # (inside a car park, which is paved whole)
            n = num(t.get('lanes'))
            r['lanes'] = int(n) if n and 1 <= n <= 8 else (1 if r['one'] or h in ('service', 'living_street', 'pedestrian') else 2)
            r['told'] = bool(n)
            r.update(type=kind(h, t), w=width(h, t, r['one'], r['lanes']))
        r['pts'] = np.c_[p, np.zeros(len(p))]
        links.append(r)
    walks = np.array([shapely.LineString(r['pts'][:, :2]) for r in links if r['foot'] and r['h'] in ('footway', 'cycleway', 'path') and r['tags'].get('footway') not in ('crossing', 'traffic_island', 'link')])
    room(links, walks)
    pickle.dump(links, open(LINKS, 'wb'), 5)
    drive = [r for r in links if not r['foot']]
    km = lambda q: round(sum(shapely.LineString(r['pts'][:, :2]).length for r in q) / 1000)
    print(len(links), 'links;', len(drive), 'to drive,', km(drive), 'km;', len([r for r in links if r['lvl'] > 0]), 'on bridges,', len([r for r in links if r['lvl'] < 0]), 'under ground;', areas, 'areas left to the cover')
    for h in CLS:
        q = [r['w'] for r in drive if r['h'] == h]
        if q:
            print(' ', h, len(q), 'w', np.percentile(q, [5, 25, 50, 75, 95]).round(1))


if __name__ == '__main__':
    main()
