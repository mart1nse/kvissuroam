#!/usr/bin/env python3
"""The iron covers and drains of Finland's and Estonia's cities (tools/riga/covers.py wrote them) taken off the race tracks: a circuit has none in its course by
rule, Helsinki Thunder has its own, laid by hand (src/world/hel/thunderwear.js `iron`), which steam as the town's do (src/north/), and nothing is to smoke before a
driver on a timed lap, on streets neither (Toomemägi, Majoraadi, Pirita-Kose).

  python3 tools/north/covers-clear.py [city ...]      after a city's covers.py (all of them without a name); some seconds; a second run changes nothing; covers-paved.py after it

How they were asked for (Mapillary's own list of what its street photographs show; 5 to 20 minutes a city; needs requests and pyproj):
  CITY=hel EPSG=3067 E0=386000 N0=6682000 python3 tools/riga/covers.py CACHE.json
  CITY=hml EPSG=3067 E0=360365 N0=6765950 python3 tools/riga/covers.py CACHE.json
  CITY=.   EPSG=3301 E0=657800 N0=6477150 ...      (Tartu, whose folder is public/data itself)
  CITY=tln EPSG=3301 E0=548000 N0=6592000 ...
  CITY=prn EPSG=3301 E0=526300 N0=6473800 ...
  CITY=rpl EPSG=3301 E0=548400 N0=6543000 ...
"""
import json
import os
import struct
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
S, G0 = 640, -800
# (the course's file, how far from its middle line none may lie, m)
TRACKS = {
    'hel': [('thunder', 12), ('vantaa', 26)], 'hml': [('ahvenisto', 14)],
    '.': [('track', 11), ('raadi', 11), ('dragpath', 16)], 'tln': [('pirita', 13), ('velopath', 60), ('tapacross', 40)], 'prn': [('audru', 22), ('audrurx', 22)], 'rpl': [('rapla', 26), ('raplasm', 20)],
}


def off(line, r, x, z):
    for i in range(len(line)):
        (ax, az), (bx, bz) = line[i - 1], line[i]
        if i == 0 and (ax - bx) ** 2 + (az - bz) ** 2 > 3600: continue      # (a stage from here to there: no way back)
        if min(ax, bx) - r > x or max(ax, bx) + r < x or min(az, bz) - r > z or max(az, bz) + r < z: continue
        dx, dz = bx - ax, bz - az
        t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz or 1)))
        if (ax + dx * t - x) ** 2 + (az + dz * t - z) ** 2 < r * r: return False
    return True


for city, tracks in TRACKS.items():
    if sys.argv[1:] and city not in sys.argv[1:]: continue
    lines = [([p[:2] for p in json.load(open(os.path.join(ROOT, 'src', 'race', f + '.json')))['pts']], r) for f, r in tracks]
    folder, gone = os.path.join(ROOT, 'public', 'data', city, 'covers'), 0
    if not os.path.isdir(folder): sys.exit(f'{folder}: run covers.py first')
    for name in sorted(os.listdir(folder)):
        sx, sz = map(int, name[:-4].split('_'))
        x0, z0 = G0 + sx * S, G0 + sz * S
        near = [(l, r) for l, r in lines if any(x0 - 40 < x < x0 + S + 40 and z0 - 40 < z < z0 + S + 40 for x, z in l)]
        if not near: continue
        path = os.path.join(folder, name)
        b = open(path, 'rb').read()
        v = struct.unpack(f'<{len(b) // 2}H', b)
        at = [(v[i], v[i + 1]) for i in range(1, len(v), 2)]
        keep = [all(off(l, r, x0 + a * 0.01, z0 + c * 0.01) for l, r in near) for a, c in at]
        if all(keep): continue
        lids = [p for i, p in enumerate(at) if keep[i] and i < v[0]]
        rest = [p for i, p in enumerate(at) if keep[i] and i >= v[0]]
        gone += len(at) - len(lids) - len(rest)
        flat = [len(lids)] + [n for p in lids + rest for n in p]
        open(path, 'wb').write(struct.pack(f'<{len(flat)}H', *flat))
    print(city, gone, 'taken off the tracks')
