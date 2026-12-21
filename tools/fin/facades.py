#!/usr/bin/env python3
"""What Hämeenlinna's houses are built of (21 Dec 2026), for the building shader (src/world/scenery.js setFacades), as
Tallinn's tools/tln/facades.py: per map square ("sx_sz") a flat list [x, z, kind, rgb, ...] of a point inside each
house (game metres, one decimal), its kind and its wall colour (-1: none known).

    python3 tools/fin/facades.py [cache.json]      -> public/data/hml/facades.json

Source: the building register's open points (Ryhti, Finnish Environment Institute, CC BY 4.0), the OGC API's
avoimet_rakennukset over the squares' box, fetched once into the cache (default /tmp/fin/ryhti/box.json). Each point is a
building's centre; its julkisivumateriaali (facade material) gives the kind: Puu (wood) 1, Tiili (brick) 3, Lasi (glass)
4. Concrete, metal sheet, stone, "other" and none keep the game's own look (kind 0 with no colour is left out). The
register has no wall colour. Demolished buildings (elinkaaren_tila Purettu) are left out.
"""
import json, os, ssl, sys, urllib.request
from collections import defaultdict
from pyproj import Transformer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public', 'data', 'hml', 'facades.json')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0
S, G0 = 640.0, -800.0
BOX = (E0 - 800, N0 - 1760, E0 + 3680, N0 + 800)          # the squares' box (tools/fin/wide.py)
CACHE = sys.argv[1] if len(sys.argv) > 1 else '/tmp/fin/ryhti/box.json'
KIND = {'Puu': 1, 'Tiili': 3, 'Lasi': 4}

if not os.path.exists(CACHE):
    t = Transformer.from_crs(3067, 4326, always_xy=True)
    lo0, la0 = t.transform(BOX[0], BOX[1]); lo1, la1 = t.transform(BOX[2], BOX[3])
    url = ('https://paikkatiedot.ymparisto.fi/geoserver/ryhti_building/ogc/features/v1/collections/avoimet_rakennukset/items'
           f'?bbox={lo0:.5f},{la0:.5f},{lo1:.5f},{la1:.5f}&limit=2000&f=application%2Fgeo%2Bjson')
    feats = []
    while url:
        d = json.load(urllib.request.urlopen(url, timeout=120))
        feats += d['features']
        url = next((l['href'] for l in d.get('links', []) if l.get('rel') == 'next'), None)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(feats, open(CACHE, 'w'))
feats = json.load(open(CACHE))
T = Transformer.from_crs(4326, 3067, always_xy=True)
out = defaultdict(list)
n = defaultdict(int)
for f in feats:
    p = f['properties']
    if p.get('elinkaaren_tila') == 'Purettu':
        continue
    k = KIND.get(p.get('julkisivumateriaali'))
    if not k:
        continue
    e, nn = T.transform(*f['geometry']['coordinates'])
    x, z = e - E0, N0 - nn
    if not (-800 <= x < 3680 and -800 <= z < 1760):
        continue
    out[f'{int((x - G0) // S)}_{int((z - G0) // S)}'] += [round(x, 1), round(z, 1), k, -1]
    n[k] += 1
json.dump(out, open(OUT, 'w'), separators=(',', ':'))
print('houses by kind', dict(n), 'squares', len(out), os.path.getsize(OUT), 'bytes')
