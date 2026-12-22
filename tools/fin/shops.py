"""Hämeenlinna's shop signs on their buildings (Martin, 21 Dec 2026: "look up more and more detailed pictures of facades,
shop names and logos. Finland stores, gas stations details etc").

    python3 tools/fin/shops.py

OpenStreetMap is out of reach from here, so the shops come from the street photos: Mapillary's map features of the kind
`object--sign--store` over the map (graph.mapillary.com, the proxy signs the requests) give where each shop sign stands,
and each was read off the photo that saw it largest (scratch, not kept): `tools/fin/shops.json`, one row a sign,
[x, z, text as it reads, brand style or null, kind]. Same text within 60 m is one row. No picture of Mapillary's goes into
the build: the boards are painted by src/world/signs.js in the brand's colours, the text as it reads on the wall.
Then tools/realism/signs.py puts each on the street side of its building (CITY=hameenlinna), and tools/realism/fuel.py
dresses the fuel stations (`FUEL` below: pylons by the road, read off the same photos).
"""
import json
import os
import subprocess
import sys

from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
E0, N0 = 360365.0, 6765950.0
# brand style keys -> style ids in src/world/signs.js STYLES (keep in step)
STYLE = {
    'lidl': 6, 'neste': 8, 'apteekki': 68, 'hesburger': 13, 'mcd': 14, 'hm': 19,
    'kmarket': 20, 'kcity': 21, 'krauta': 22, 'ksuper': 23, 'smarket': 24, 'sale': 25, 'tokmanni': 26, 'rkioski': 27,
    'op': 28, 'sp': 29, 'teboil': 30, 'abc': 31, 'puuilo': 32, 'motonet': 33, 'intersport': 34, 'danske': 35, 'euronics': 36,
    'power': 37, 'musti': 38, 'kotipizza': 39, 'subway': 40, 'bk': 41, 'vianor': 42, 'mehi': 43, 'terveystalo': 44,
    'pihlaja': 45, 'lahitapiola': 46, 'nordea': 47, 'toyota': 48, 'europcar': 49, 'euromaster': 50, 'marimekko': 51,
    'stadium': 52, 'lindex': 53, 'dressmann': 54, 'goodman': 55, 'clasohlson': 56, 'hankkija': 57, 'posti': 58,
    'turva': 59, 'rosso': 60, 'kodak': 61, 'kia': 62, 'mitsubishi': 63, 'honda': 64, 'citroen': 65, 'peugeot': 66,
    'st1': 69, 'closed': 70,
    None: 67,       # any other shop in Finland: a plain dark board, not the Estonian towns' neon
}
# fuel stations seen in the street photos: [x, z, style key]; the pylon by the road (signs.py), the kit (fuel.py)
FUEL = [
    [2297, 1321, 'neste'],      # Neste Express by Goodman (2021)
    [2360, 1281, 'closed'],     # Hämeensaarentie 6: Teboil until it shut on 20 Nov 2025 (Yle, via ChatGPT 22 Dec 2026)
    [15, -1180, 'abc'],         # ABC Tiiriö
    [3586, 207, 'teboil'],      # Hätilä, Aulangontie 3a: Teboil Express, still listed while Teboil closes its stations
    # (ChatGPT, 22 Dec 2026: three more, placed by their addresses on Digiroad's links and the air photo)
    [47, -489, 'st1'],          # St1 Tiiriö, Tiiriönsuontie 1
    [135, -330, 'neste'],       # Neste Express Tiiriönsuo, Katsastusmiehentie 6
    [3779, 465, 'neste'],       # Neste Express Hätilä, Liikekatu 1
]


# the canopies the map has none of (its buildings have no roofed areas), read off the 2026 air photo:
# [cx, cz, length, width, yaw (rad, the length along (cos yaw, -sin yaw))], 4.6 m clear under them
CANOPY = [
    [2278.8, 1321.3, 21.0, 19.0, 0.331],     # Neste Express by Goodman
    [2358.0, 1285.0, 18.0, 14.0, -1.326],    # Hämeentie
    [26.4, -1191.5, 21.0, 16.0, 0.806],      # ABC Tiiriö
    [3578.0, 196.0, 17.0, 10.0, -1.499],     # Aulangontie
    [135.0, -331.0, 13.0, 12.0, 0.0],        # Neste Express Tiiriönsuo
    [3779.0, 464.0, 10.0, 8.0, 0.0],         # Neste Express Liikekatu
]


def ground(x, z):
    sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
    import world
    S, G0 = world.S, world.G0
    sx, sz = int((x - G0) // S), int((z - G0) // S)
    H = world.read_sector(sx, sz)[0]
    n = H.shape[0] - 1
    i, j = (z - (G0 + sz * S)) / S * n, (x - (G0 + sx * S)) / S * n
    return float(H[int(round(i)), int(round(j))])


def canopies():
    path = os.path.join(HERE, '..', '..', 'public', 'data', 'hml', 'fuel.json')
    d = json.load(open(path))
    for e in d['st']:
        if 'c' in e: continue
        c = min(CANOPY, key=lambda c: (c[0] - e['p'][0]) ** 2 + (c[1] - e['p'][1]) ** 2)
        if (c[0] - e['p'][0]) ** 2 + (c[1] - e['p'][1]) ** 2 > 60 ** 2: continue
        if 's' in e:       # the map has this canopy as a block of its own (the register's roofed area): its band is the kit's
            xs = [w[k] for w in e['s']['w'] for k in (0, 2)]; zs = [w[k] for w in e['s']['w'] for k in (1, 3)]
            if min(xs) - 2 < c[0] < max(xs) + 2 and min(zs) - 2 < c[1] < max(zs) + 2: continue
        g = ground(c[0], c[1]) + 4.6
        e['c'] = [c[0], c[1], c[2], c[3], c[4], round(g, 2), round(g + 0.9, 2)]
    json.dump(d, open(path, 'w'), separators=(',', ':'))
    print(sum(1 for e in d['st'] if 'c' in e), 'of', len(d['st']), 'stations with a canopy')


def main():
    to = Transformer.from_crs(3067, 4326, always_xy=True)
    rows = json.load(open(os.path.join(HERE, 'shops.json')))
    # a big store's signs seen from several sides are one store: one row within 160 m, at their middle
    BIGK = ('supermarket', 'department_store', 'mall', 'hardware', 'doityourself', 'furniture', 'electronics', 'sports', 'car')
    merged = []
    for r in rows:
        for m in merged:
            if r[4] in BIGK and m[2] == r[2] and (m[0] - r[0]) ** 2 + (m[1] - r[1]) ** 2 < 160 ** 2:
                m[5] += 1; m[0] += (r[0] - m[0]) / m[5]; m[1] += (r[1] - m[1]) / m[5]; break
        else: merged.append(list(r) + [1])
    pois = []
    for i, (x, z, text, key, kind, _) in enumerate(merged):
        # (a big store's sign point may stand out on its car park: look for its building 45 m round, as for a mapped area)
        p = {'e': E0 + x, 'n': N0 - z, 'osm': f"{'w' if kind in BIGK else 'n'}{i}", 'sign': text, 'style': STYLE[key], 'shop': kind}
        if key: p['brand'] = text
        if kind == 'fuel_shop': p['shop'] = 'convenience'
        pois.append(p)
    for j, (x, z, key) in enumerate(FUEL):
        pois.append({'e': E0 + x, 'n': N0 - z, 'osm': f'n{len(merged) + j}', 'sign': {'abc': 'ABC', 'st1': 'St1', 'closed': ''}.get(key, key.capitalize()),
                     'style': STYLE[key], 'amenity': 'fuel', 'brand': key})
    path = '/tmp/hml-pois.json'
    json.dump(pois, open(path, 'w'), ensure_ascii=False)
    env = dict(os.environ, CITY='hameenlinna', SIGN_CREDIT='Shops read off street photos (Mapillary, CC BY-SA 4.0)')
    subprocess.run([sys.executable, os.path.join(HERE, '..', 'realism', 'signs.py'), path], env=env, check=True)
    subprocess.run([sys.executable, os.path.join(HERE, '..', 'realism', 'fuel.py')], env=env, check=True)
    os.environ['CITY'] = 'hameenlinna'
    canopies()


if __name__ == '__main__':
    main()
