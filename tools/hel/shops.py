"""Helsinki's and Vantaa's shops, cafés, hotels and fuel stations on their houses (24 Dec 2026, Martin: "Check main gas station
brands and stores etc").

    python3 tools/hel/shops.py [workdir]        # after bake.py, vectors.py and osm.py; 5 minutes

They are OpenStreetMap's (tools/hel/osm.py): each with its name as it is written on the wall and its brand's colours (the ids are
STYLES in src/world/signs.js). Then the tools every city has: tools/realism/signs.py puts each on the street side of its house
(public/data/hel/signs.json), tools/realism/fuel.py gives the stations their canopies and shops (fuel.json).
Shell is gone from Finland: its stations are St1's (moottori.fi, 2026)."""
import collections
import json
import os
import pickle
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C                                                 # noqa: E402

# brand or name -> (as it reads, style)
BRANDS = [
    (r'^k-?market', 'K-Market', 20), (r'^k-?citymarket', 'K-Citymarket', 21), (r'^k-?rauta', 'K-Rauta', 22), (r'^k-?supermarket', 'K-Supermarket', 23),
    (r'^s-market', 'S-market', 24), (r'^sale$', 'Sale', 25), (r'^tokmanni', 'Tokmanni', 26), (r'^(r-?kioski|ärrä)', 'R-kioski', 27),
    (r'^(op|osuuspankki)\b', 'OP', 28), (r'^s-?pankki', 'S-Pankki', 24), (r'^teboil', 'Teboil', 30), (r'^abc\b', 'ABC', 31), (r'^(st1|shell|helmisimpukka)', 'St1', 69), (r'^puuilo', 'Puuilo', 32),
    (r'^motonet', 'Motonet', 33), (r'^intersport', 'Intersport', 34), (r'^danske', 'Danske Bank', 35), (r'^euronics', 'Euronics', 36),
    (r'^power$', 'Power', 37), (r'^musti ja mirri', 'Musti ja Mirri', 38), (r'^kotipizza', 'Kotipizza', 39), (r'^subway', 'Subway', 40),
    (r'^burger king', 'Burger King', 41), (r'^vianor', 'Vianor', 42), (r'^mehiläinen', 'Mehiläinen', 43), (r'^terveystalo', 'Terveystalo', 44),
    (r'^nordea', 'Nordea', 47), (r'^toyota', 'Toyota', 48), (r'^europcar', 'Europcar', 49), (r'^euromaster', 'Euromaster', 50), (r'^marimekko', 'Marimekko', 51),
    (r'^stadium', 'Stadium', 52), (r'^lindex', 'Lindex', 53), (r'^dressmann', 'Dressmann', 54), (r'^clas ohlson', 'Clas Ohlson', 56),
    (r'^posti$', 'Posti', 58), (r'^rosso', 'Rosso', 60), (r'^kia$', 'Kia', 62), (r'^honda', 'Honda', 64), (r'^citro', 'Citroën', 65), (r'^peugeot', 'Peugeot', 66),
    (r'^lidl', 'Lidl', 6), (r'^neste', 'Neste', 8), (r'^hesburger', 'Hesburger', 13), (r"^mcdonald", "McDonald's", 14), (r'^jysk', 'JYSK', 17),
    (r'^h&m', 'H&M', 19), (r'^prisma', 'Prisma', 3), (r'apteekki', None, 68),
    (r'^alepa', 'alepa', 71), (r'^alko$', 'Alko', 72), (r'^espresso house', 'Espresso House', 73), (r'^stockmann', 'Stockmann', 74), (r'^gigantti', 'Gigantti', 75),
    (r'^(scandic)', 'Scandic', 76), (r'sokos hotel', None, 77), (r'^sokos$', 'Sokos', 77), (r'^fazer', 'Fazer', 78), (r'^verkkokauppa', 'Verkkokauppa.com', 79), (r"^robert'?s coffee", "Robert's Coffee", 80),
    (r'^normal$', 'Normal', 81), (r'^ikea', 'IKEA', 82), (r'^bauhaus', 'BAUHAUS', 83), (r'^biltema', 'Biltema', 84), (r'^taco bell', 'Taco Bell', 85),
    (r'^kfc', 'KFC', 86), (r'^huili', 'Huili', 8), (r'^gasum', 'Gasum', 87), (r'^seo\b', 'SEO', 88),
]
PLAIN = 67                                                         # any other: a dark board with white letters
FOOD = {'restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'bank', 'pharmacy', 'cinema', 'theatre', 'nightclub', 'ice_cream'}
NOT = {'vacant', 'no', 'yes', 'storage_rental', 'boat', 'kiosk_closed', 'funeral_directors', 'erotic', 'ticket'}
KEEP = ('addr:street', 'addr:housenumber')


def read(t):
    """-> (as it reads, style, what it is) of a shop, or None"""
    shop, am, tour = t.get('shop'), t.get('amenity'), t.get('tourism')
    if am == 'fuel': kind = 'fuel'
    elif shop and shop not in NOT: kind = shop
    elif am in FOOD: kind = am
    elif tour in ('hotel', 'hostel'): kind = tour
    else: return None
    name, brand = (t.get('name') or '').strip(), (t.get('brand') or t.get('operator') if am == 'fuel' else t.get('brand') or '') or ''
    for pat, text, style in BRANDS:
        for s in (brand, name):
            if s and re.search(pat, s.lower()):
                text = text or (name if len(name) <= 24 else 'Apteekki')
                return text, style, kind
    if kind == 'fuel': return None                                 # (a company's own pump, a boat harbour's)
    text = (brand if brand and len(brand) <= len(name or brand) else name).split(';')[0].strip()
    text = re.sub(r'^(Ravintola|Kahvila|Hotel|Hotelli|Parturi-kampaamo|Kampaamo|Restaurant) (?=\S{4})', '', text)
    if not 2 <= len(text) <= 22: return None
    return text, PLAIN, kind


def main():
    work = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.SRC, 'osm')
    d = pickle.load(open(os.path.join(C.SRC, 'osm', 'hel.pkl'), 'rb'))
    pois, fuel = [], []

    def add(x, z, t, osm):
        r = read(t)
        if r is None: return
        text, style, kind = r
        p = {'e': C.E0 + x, 'n': C.N0 - z, 'osm': osm, 'sign': text, 'style': style, **{k: t[k] for k in KEEP if k in t}}
        if style != PLAIN: p['brand'] = text
        if kind == 'fuel':
            if any((x - a) ** 2 + (z - b) ** 2 < 45 ** 2 for a, b in fuel): return      # (a station's pumps for lorries, its gas pump)
            fuel.append((x, z)); p['amenity'] = 'fuel'
        else: p['shop'] = kind
        pois.append(p)
    for i, (x, z, t) in enumerate(d['n']): add(x, z, t, f'n{i}')
    for i, (p, t) in enumerate(d['w']):
        if len(p) > 3: add(sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p), t, f'w{i}')
    # (a door of an underground passage or a shopping centre's inner street has no wall of its own: signs.py keeps a house's best)
    path = os.path.join(work, 'shops.json')
    json.dump(pois, open(path, 'w'), ensure_ascii=False)
    print(len(pois), 'shops,', len(fuel), 'fuel stations', collections.Counter(p['style'] for p in pois).most_common(12), flush=True)
    env = dict(os.environ, CITY='helsinki')
    for tool, *a in (('signs.py', path), ('fuel.py',)):
        subprocess.run([sys.executable, os.path.join(HERE, '..', 'realism', tool), *a], env=env, check=True)
    off_landmarks()


PARK = [(-345, 7738), (-262, 7702), (-226, 7696), (-160, 7735), (-140, 7702), (-108, 7718), (-12, 7780), (-12, 7845), (-70, 7862), (-90, 7892), (-131, 7932), (-160, 7990), (-345, 7990), (-382, 7850)]      # Linnanmäki: every name there is lettered on its own house (linna*.py)


def off_landmarks():
    """No sign where a landmark of Blender's stands: it hung on the map's own house, whose place that took (`shops.py marks` after a new one: this alone)."""
    from shapely.geometry import Point, Polygon
    P = [Polygon(PARK)] + [Polygon(list(zip(c[::2], c[1::2]))).buffer(0.8) for p in json.load(open(os.path.join(HERE, '..', '..', 'src', 'world', 'hel', 'plan.json'))).values() for c in p.get('clear', [])]
    path = os.path.join(HERE, '..', '..', 'public', 'data', 'hel', 'signs.json'); d = json.load(open(path)); gone = []
    for k, v in d['sectors'].items():
        keep = []
        for i in range(0, len(v), d['stride']):
            q = Point(v[i + 1], v[i + 3])
            if any(p.contains(q) for p in P): gone.append(d['texts'][v[i + 7]])
            else: keep += v[i:i + d['stride']]
        d['sectors'][k] = keep
    d['sectors'] = {k: v for k, v in d['sectors'].items() if v}
    with open(path, 'w') as fh: json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(len(gone), 'signs off the landmarks:', gone)


if __name__ == '__main__':
    off_landmarks() if sys.argv[1:] == ['marks'] else main()
