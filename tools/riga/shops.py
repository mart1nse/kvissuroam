"""Riga's shops, cafés, hotels, stores and fuel stations on their houses (24 Dec 2026, Martin: "signage, etc. Main gas stations stores").

    RIGA_SRC=... python3 -I tools/riga/shops.py          (after bake.py and roofs.py; 6 minutes)
    ... shops.py marks                                   (no sign where a landmark of Blender's stands: that step alone)

They are OpenStreetMap's (osm.py): each with its name as it is written on the wall and its brand's colours (the ids are STYLES in
src/world/signs.js). Then the tools every city has: tools/realism/signs.py puts each on the street side of its house (signs.json),
fuel.py gives the stations their canopies and shops (fuel.json), stores.py the Rimi, Maxima and Lidl halls their fronts (stores.json).
A station's canopy is one of the city's own open roofs (houses.pkl), its height from the laser flight: fuel.py is given the list.
"""
import collections
import json
import os
import pickle
import re
import subprocess
import sys
import zlib

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import hollow  # noqa: E402
import osm  # noqa: E402

PLAIN = 67                                                         # any other: a dark board with white letters
# brand or name -> (as it reads, style)
BRANDS = [
    (r'^circle k', 'Circle K', 7), (r'^neste', 'Neste', 8), (r'^virši', 'Virši', 89), (r'^viada', 'Viada', 90), (r'^kool$', 'KOOL', 91),
    (r'^st(r)?aujupīte', 'Straujupīte', 92), (r'^latvijas nafta', 'Latvijas Nafta', PLAIN), (r'^gotika', 'Gotika Auto', PLAIN), (r'^astarte', 'Astarte Nafta', PLAIN),
    (r'^rimi', None, 4), (r'^maxima', None, 5), (r'^lidl', 'Lidl', 6), (r'^mego', 'mego', 93), (r'^top!?$', 'top!', 94), (r'^spar\b', 'SPAR', 94),
    (r'^forevers', 'Forevers', 94), (r'^(e?lats|€lats)$', None, 95), (r'^elvi', 'ELVI', 96), (r'^aibe', 'aibe', 97), (r'^beta$', 'Beta', PLAIN),
    (r'^depo\b', 'DEPO', 98), (r'^(kurši|k-?senukai|k senukai)', None, 99), (r'^drogas', 'DROGAS', 100), (r'^narvesen', 'Narvesen', 101),
    (r'^mēness aptieka', 'Mēness aptieka', 102), (r'^latvijas aptieka', 'Latvijas Aptieka', 103), (r'^benu', 'BENU Aptieka', 104), (r'^apotheka', 'Apotheka', 12),
    (r'^euroaptieka', 'EUROAPTIEKA', 68), (r'aptieka', None, 68), (r'^latvijas balzams', 'Latvijas Balzams', 105), (r'^banknote', 'Banknote', 106),
    (r'^caffeine', 'Caffeine', 107), (r'^double coffee', 'Double Coffee', 80), (r'^lido\b', 'LIDO', 108), (r'^citadele', 'Citadele', 109), (r'^luminor', 'Luminor', 110),
    (r'^swedbank', 'Swedbank', 15), (r'^seb$', 'SEB', 16), (r'^latvijas pasts', 'Latvijas Pasts', 111), (r'^pica lulū', 'Pica Lulū', 112), (r'^jānis roze', 'Jānis Roze', 113),
    (r'^pepco', 'PEPCO', 114), (r'^bite\b', 'Bite', 115), (r'^costa\b', 'COSTA', 116), (r'^fix price', 'Fix Price', 117), (r'^dino ?zoo', 'Dino Zoo', 15),
    (r'^hesburger', 'Hesburger', 13), (r"^mcdonald", "McDonald's", 14), (r'^kfc', 'KFC', 86), (r'^burger king', 'Burger King', 41), (r'^subway', 'Subway', 40),
    (r'^jysk', 'JYSK', 17), (r'^h&m', 'H&M', 19), (r'^euronics', 'Euronics', 36), (r'^rd electronics', 'RD Electronics', 18), (r'^ikea', 'IKEA', 82), (r'^lindex', 'Lindex', 53),
]
FOOD = {'restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'bank', 'pharmacy', 'cinema', 'theatre', 'nightclub', 'ice_cream', 'post_office'}
NOT = {'vacant', 'no', 'yes', 'storage_rental', 'boat', 'funeral_directors', 'erotic', 'ticket', 'pawnbroker', 'money_lender', 'bookmaker', 'lottery', 'fuel'}
KEEP = ('addr:street', 'addr:housenumber')


def read(t):
    """-> (as it reads, style, what it is) of a shop, or None"""
    shop, am, tour = t.get('shop'), t.get('amenity'), t.get('tourism')
    if am == 'fuel': kind = 'fuel'
    elif shop and shop not in NOT: kind = shop
    elif am in FOOD: kind = am
    elif tour in ('hotel', 'hostel'): kind = tour
    else: return None
    name, brand = (t.get('name') or '').strip(), (t.get('brand') or (t.get('operator') if am == 'fuel' else '') or '').strip()
    for pat, text, style in BRANDS:
        for s in (name, brand) if style in (4, 5) else (brand, name):
            if s and re.search(pat, s.lower()):
                if style == 4:
                    text = 'Rimi'
                elif style == 5:                                   # (its size is on the board: X, XX, XXX)
                    m = re.search(r'\bx{1,3}\b', name.lower())
                    text = 'Maxima ' + m.group(0).upper() if m else 'Maxima'
                return text or (name if 0 < len(name) <= 24 else s if len(s) <= 24 else 'Aptieka'), style, kind
    if kind == 'fuel': return None                                 # (gas pumps, a company's own, a boat harbour's)
    text = (brand if brand and len(brand) <= len(name or brand) else name).split(';')[0].strip()
    text = re.sub(r'^(Restorāns|Kafejnīca|Viesnīca|Bārs|Veikals|Frizētava|Skaistumkopšanas salons|Hotel) (?=\S{4})', '', text).strip(' "„“”')
    if not 2 <= len(text) <= 22: return None
    return text, PLAIN, kind


def canopies(fuel):
    """The open roof by each pump: its corners at its underside and its top, as fuel.py takes them."""
    H = pickle.load(open(C.work('houses.pkl'), 'rb'))
    O = [i for i, h in enumerate(H) if h.get('open') and 40 <= h['g'].area <= 1100]
    tree, q = shapely.STRtree([H[i]['g'] for i in O]), np.load(C.work('scan.npz'))
    same = int(q['keys']) == zlib.crc32('|'.join(f"{h['key']} {h['at'][0]:.1f} {h['at'][1]:.1f}" for h in H).encode())    # (cut for this very list, as roofs.py asks)
    if not same: print('the laser points are another list of houses: canopies 5.2 m over the ground', flush=True)
    out, seen, told = [], set(), 0
    for x, z in fuel:
        p = shapely.Point(x, z)
        for k in tree.query(p.buffer(42)):
            i = O[k]
            if i in seen: continue
            seen.add(i); h = H[i]; up = None
            if same:
                y = q['y'][q['at'][i]:q['at'][i + 1]]
                if len(y) >= 8:
                    up = float(np.median(y)) - h['low']
                    if 3.6 <= up <= 8.5: told += 1
                    else: up = None if up < 2.0 or up > 12 else -1  # (as low as a shed's: no canopy over cars)
            if up == -1: continue
            top = h['low'] + (up or 5.2)
            c = shapely.get_coordinates(h['g'].exterior)[:-1]
            out.append([[round(a, 2), round(y, 2), round(b, 2)] for y in (top - 0.4, top) for a, b in c])
    print(len(out), 'canopies,', told, 'with their height from the laser flight', flush=True)
    return out


def main():
    d = osm.read()
    area, track = C.outline().buffer(100), shapely.Polygon(json.load(open(os.path.join(C.HERE, 'track.json')))).buffer(0)   # (the race track has its own)
    shapely.prepare(area)
    pois, fuel = [], []

    def add(x, z, t, key):
        r = read(t)
        p = shapely.Point(x, z)
        if r is None or not area.contains(p) or track.contains(p): return
        text, style, kind = r
        p = {'e': C.E0 + x, 'n': C.N0 - z, 'osm': key, 'sign': text, 'style': style, **{k: t[k] for k in KEEP if k in t}}
        if style != PLAIN: p['brand'] = text
        if kind == 'fuel':
            if any((x - a) ** 2 + (z - b) ** 2 < 45 ** 2 for a, b in fuel): return      # (a station's pumps for lorries, its gas pump)
            fuel.append((x, z)); p['amenity'] = 'fuel'
        else: p['shop'] = kind
        pois.append(p)
    for i, (x, z, t) in enumerate(d['n']): add(x, z, t, f'n{i}')
    for i, (p, t, _) in enumerate(d['w']):
        if len(p) > 3: add(sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p), t, f'w{i}')
    path, roofs = C.work('shops.json'), C.work('fuelroofs.json')
    json.dump(pois, open(path, 'w'), ensure_ascii=False)
    print(len(pois), 'shops,', len(fuel), 'fuel stations', collections.Counter(p['style'] for p in pois).most_common(40), flush=True)
    json.dump(canopies(fuel), open(roofs, 'w'))
    env = dict(os.environ, CITY='riga', FUEL_ROOFS=roofs)
    for tool, *a in (('signs.py', path), ('fuel.py',), ('stores.py',)):
        subprocess.run([sys.executable, os.path.join(C.ROOT, 'tools', 'realism', tool), *a], env=env, check=True)
    totems()
    off_landmarks()


def totems():
    """The pylons on the verge of the nearest street, faces across it: a Rimi's, Maxima's or Lidl's before its front (OpenStreetMap has none
    of them), and a station's, whose place there is the middle of its pumps."""
    F, H = C.hel('furniture'), pickle.load(open(C.work('houses.pkl'), 'rb'))
    tree, half, res = shapely.STRtree([h['g'] for h in H]), 110, 0.5
    roads = [r for r in json.load(open(os.path.join(C.OUT, 'vectors.json')))['roads'] if r.get('name') and r['w'] >= 5]
    lines = shapely.STRtree([shapely.LineString([q[:2] for q in r['pts']]) for r in roads])
    # (the trams' and trains' tracks, rails.py: each a kind, its first point in tenths of a metre, then the steps to the next)
    tracks = shapely.STRtree([shapely.LineString(np.cumsum(np.reshape(t[1:], (-1, 2)), 0) / 10) for t in json.load(open(os.path.join(C.OUT, 'rails.json')))['t']])

    def verge(mx, mz, most, front=None):
        """-> [x, z, yaw], or None: up to `most` metres off, on the front's side (its way out: x, z)"""
        sq, x0, z0, best = (int((mx - C.G0) // C.S), int((mz - C.G0) // C.S)), mx - half, mz - half, None
        N, f = int(2 * half / res), f'{C.OUT}/bm/{sq[0]}_{sq[1]}.json'
        if not os.path.exists(f): return None
        D = F.drawn(sq, 'drive', x0, z0, res, N)
        L = json.load(open(f)).get('lamps') or []
        lamps = np.reshape(L, (-1, 5))[:, 1:3] if L else np.zeros((0, 2))
        wood = hollow.stems(*sq)
        for i in lines.query(shapely.box(mx - most - 5, mz - most - 5, mx + most + 5, mz + most + 5)):
            g = lines.geometries[i]
            for t in np.arange(1, g.length, 4.0):
                a, b = g.interpolate(t - 0.5), g.interpolate(t + 0.5)
                u = np.array([b.x - a.x, b.y - a.y]); m = np.hypot(*u)
                if m < 0.2: continue
                u /= m; q = np.array([(a.x + b.x) / 2, (a.y + b.y) / 2])
                s = np.array([u[1], -u[0]]); s = s if s @ (np.array([mx, mz]) - q) > 0 else -s
                for off in (4.5, 6.5, 9):
                    x, z = q + s * (roads[i]['w'] / 2 + off)
                    far = np.hypot(x - mx, z - mz)
                    if far > most or front and (x - mx) * front[0] + (z - mz) * front[1] < 11 or best and far >= best[0]: continue
                    c, r = int((x - x0) / res), int((z - z0) / res)
                    if not (4 <= c < N - 4 and 4 <= r < N - 4) or D[r - 3:r + 4, c - 3:c + 4].any(): continue
                    if len(lamps) and np.hypot(lamps[:, 0] - x, lamps[:, 1] - z).min() < 2: continue
                    if len(wood) and np.hypot(wood[:, 0] - x, wood[:, 1] - z).min() < 4: continue         # (nor in a tree's crown)
                    if len(tree.query(shapely.Point(x, z).buffer(3), predicate='intersects')): continue
                    if len(tracks.query(shapely.Point(x, z).buffer(4), predicate='intersects')): continue               # (a Maxima's stood on the tram's track by Latgales iela)
                    best = far, x, z, np.degrees(np.arctan2(u[0], u[1]))
        return best and [round(float(v), 1 if k == 2 else 2) for k, v in enumerate(best[1:])]

    def kept(name, d):
        with open(os.path.join(C.OUT, name), 'w') as fh: json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))

    d, n = json.load(open(os.path.join(C.OUT, 'stores.json'))), 0
    for e in d['st']:
        w = e['w'][e['f']]
        q = verge((w[0] + w[2]) / 2, (w[1] + w[3]) / 2, 90, (w[4], w[5]))
        if q: e['q'], n = q, n + 1
    kept('stores.json', d)
    print(n, 'of', len(d['st']), 'stores have their pylon by the street')
    d, n = json.load(open(os.path.join(C.OUT, 'fuel.json'))), 0
    was = []
    for e in d['st']:
        q = verge(*(e['c'][:2] if 'c' in e else e['p'][:2]), 75)
        if q:
            was.append(e['p'][:2])
            e['p'], n = q, n + 1
    kept('fuel.json', d)
    print(n, 'of', len(d['st']), 'stations have their pylon by the street')
    # (signs.js's plain pylon stood at the old place and is left out by that: it goes from the list)
    d, w = json.load(open(os.path.join(C.OUT, 'signs.json'))), np.array(was or [(1e9, 1e9)])
    k = d['stride']
    for key, v in d['sectors'].items():
        d['sectors'][key] = [a for i in range(0, len(v), k) if not (v[i] == 1 and np.hypot(w[:, 0] - v[i + 1], w[:, 1] - v[i + 3]).min() < 2) for a in v[i:i + k]]
    kept('signs.json', d)


def off_landmarks():
    """No sign where a landmark of Blender's stands: it hung on the map's own house, whose place that took."""
    f = os.path.join(C.ROOT, 'src', 'world', 'riga', 'plan.json')
    if not os.path.exists(f): return
    P = [shapely.Polygon(list(zip(c[::2], c[1::2]))).buffer(0.8) for p in json.load(open(f)).values() for c in p.get('clear', [])]
    path = os.path.join(C.OUT, 'signs.json')
    d, gone = json.load(open(path)), []
    for k, v in d['sectors'].items():
        keep = []
        for i in range(0, len(v), d['stride']):
            q = shapely.Point(v[i + 1], v[i + 3])
            if any(p.contains(q) for p in P): gone.append(d['texts'][v[i + 7]])
            else: keep += v[i:i + d['stride']]
        d['sectors'][k] = keep
    d['sectors'] = {k: v for k, v in d['sectors'].items() if v}
    with open(path, 'w') as fh: json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(len(gone), 'signs off the landmarks:', gone)


if __name__ == '__main__':
    off_landmarks() if sys.argv[1:] == ['marks'] else main()
