#!/usr/bin/env python3
"""Hämeenlinna's buildings in the building register (Ryhti, Finnish Environment Institute, open data CC BY 4.0), what
tools/fin/houses.py reads (FIN_HOUSES, /tmp/fin): ryhti/pts.json, a row a building that still stands:
[x, z, use, year built, storeys, facade material, floor area, built how].

    python3 tools/fin/register.py                  # two minutes, once

The register's address answers 2000 buildings at a time, so the city's outline is asked for in strips."""
import json
import os
import time
import urllib.request

from pyproj import Transformer

E0, N0 = 360365.0, 6765950.0
SRC = os.environ.get('FIN_HOUSES', '/tmp/fin')
URL = 'https://paikkatiedot.ymparisto.fi/geoserver/ryhti_building/ogc/features/v1/collections/avoimet_rakennukset/items'
X, Z = (-3400, 7560), (-2120, 5000)


def get(url):
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(url, timeout=120))
        except OSError as e:
            err = e
            time.sleep(3 + 3 * k)
    raise err


def main():
    back, to = Transformer.from_crs(3067, 4326, always_xy=True), Transformer.from_crs(4326, 3067, always_xy=True)
    seen, rows = set(), []
    for x0 in range(X[0], X[1], 1370):
        (a, b), (c, d) = back.transform(E0 + x0, N0 - Z[1]), back.transform(E0 + x0 + 1370, N0 - Z[0])
        url = f'{URL}?bbox={min(a, c) - 0.002:.5f},{min(b, d) - 0.001:.5f},{max(a, c) + 0.002:.5f},{max(b, d) + 0.001:.5f}&limit=2000&f=application%2Fgeo%2Bjson'
        while url:
            r = get(url)
            for f in r['features']:
                p = f['properties']
                if f['id'] in seen or not f.get('geometry') or p.get('elinkaaren_tila') not in ('Käytössä', 'Rakenteilla', None):
                    continue
                seen.add(f['id'])
                e, n = to.transform(*f['geometry']['coordinates'])
                rows.append([round(e - E0, 1), round(N0 - n, 1), p.get('paaasiallinen_kayttotarkoitus'), int((p.get('valmistumispaivamaara') or '0')[:4]), p.get('kerrosluku') or 0,
                             p.get('julkisivumateriaali'), p.get('kerrosala') or p.get('kokonaisala') or 0, p.get('rakentamistapa')])
            url = next((q['href'] for q in r.get('links', []) if q.get('rel') == 'next'), None)
        print(x0, len(rows), flush=True)
    os.makedirs(os.path.join(SRC, 'ryhti'), exist_ok=True)
    json.dump(rows, open(os.path.join(SRC, 'ryhti', 'pts.json'), 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main()
