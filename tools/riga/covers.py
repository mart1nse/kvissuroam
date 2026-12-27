#!/usr/bin/env python3
"""Where Riga's street drains and iron covers lie: what Mapillary's pictures showed (object--manhole, object--catch-basin), for the steam that rises from
them after rain (src/world/riga/steamplaces.js; Martin, 26 Dec 2026: "17 (BIG YES, try to add ato as many places as possible)").

  python3 tools/riga/covers.py CACHE.json      (some 5 minutes the first time, seconds from the cache; needs MAPILLARY_TOKEN unless a proxy gives it)

Another city: CITY=<folder of public/data; . for Tartu's> EPSG=<its grid> E0= N0= (its map's origin) and the squares it has (public/data/<city>/meta.json).
Writes public/data/<city>/covers/<sx>_<sz>.bin, a file a map square (1 KB or so): how many covers (uint16), then x and z of each in centimetres from the
square's corner (uint16), the covers first, then the drains.
Where no photograph has been (the old town's lanes that nobody drives) a street gets them by the city's own habit: a cover every 26 m (a lane 14), off its middle,
and a drain at its edge between two of them; never close to one that was seen.
Then tools/north/covers-clear.py (none by a lap) and tools/north/covers-paved.py (none on gravel, in parks and few outside the town).
Data (c) Mapillary, CC BY-SA.
"""
import json, math, os, struct, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests
from pyproj import Transformer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
CITY, EPSG = os.environ.get('CITY', 'riga'), int(os.environ.get('EPSG', 3059))
E0, N0 = float(os.environ.get('E0', 506000)), float(os.environ.get('N0', 312000))
OUT = os.path.join(ROOT, 'public', 'data', CITY)
S, G0 = 640, -800
TO, BACK = Transformer.from_crs(4326, EPSG, always_xy=True), Transformer.from_crs(EPSG, 4326, always_xy=True)
TOKEN = os.environ.get('MAPILLARY_TOKEN')


def ask(x0, z0, s, deep=0):
    a, b = BACK.transform(E0 + x0, N0 - z0 - s), BACK.transform(E0 + x0 + s, N0 - z0)
    q = {'fields': 'id,object_value,geometry', 'object_values': 'object--manhole,object--catch-basin', 'limit': 2000, 'bbox': ','.join(f'{v:.6f}' for v in (*a, *b))}
    if TOKEN: q['access_token'] = TOKEN
    d = {}
    for k in range(4):
        try:
            d = requests.get('https://graph.mapillary.com/map_features', params=q, timeout=60).json()
            if 'data' in d: break
        except (requests.RequestException, ValueError):
            pass
        time.sleep(1 + 2 * k)
    # (a box with too many, or one the server gives up on: asked for in quarters)
    if ('data' not in d or len(d['data']) >= 1900) and deep < 3:
        out = {}
        for i in (0, 1):
            for j in (0, 1): out.update(ask(x0 + i * s / 2, z0 + j * s / 2, s / 2, deep + 1))
        return out
    if 'data' not in d: print('no answer:', x0, z0, s); return {}
    out = {}
    for f in d['data']:
        e, n = TO.transform(*f['geometry']['coordinates'])
        out[f['id']] = [int(f['object_value'].endswith('basin')), round(e - E0, 2), round(N0 - n, 2)]
    return out


def main():
    cache = sys.argv[1]
    if os.path.exists(cache):
        got = json.load(open(cache))
    else:
        got = {}
        sq = [tuple(map(int, f[:-4].split('_'))) for f in os.listdir(os.path.join(OUT, 'sec')) if f.endswith('.kvs')]
        with ThreadPoolExecutor(6) as ex:
            for i, r in enumerate(ex.map(lambda k: ask(G0 + k[0] * S, G0 + k[1] * S, S), sq)):
                got.update(r)
                if i % 40 == 0: print(i, len(sq), len(got), flush=True)
        json.dump(got, open(cache, 'w'))
    # one picture's guess and another's of the same cover: the first within 1.2 m stands
    out, grid, n = {}, {}, [0, 0]
    for k in sorted(got):
        kind, x, z = got[k]
        c = (int(x // 1.2), int(z // 1.2))
        if any((x - p) ** 2 + (z - q) ** 2 < 1.44 for i in (-1, 0, 1) for j in (-1, 0, 1) for p, q in grid.get((c[0] + i, c[1] + j), ())): continue
        grid.setdefault(c, []).append((x, z))
        sx, sz = int((x - G0) // S), int((z - G0) // S)
        out.setdefault((sx, sz), ([], []))[kind].append((round((x - G0 - sx * S) * 100), round((z - G0 - sz * S) * 100)))
        n[kind] += 1
    # the streets nobody photographed
    far = lambda x, z, r: not any((x - p) ** 2 + (z - q) ** 2 < r * r for i in range(-11, 12) for j in range(-11, 12) for p, q in grid.get((int(x // 1.2) + i, int(z // 1.2) + j), ()))
    ruled = [0, 0]
    for r in json.load(open(os.path.join(OUT, 'vectors.json')))['roads']:
        if r.get('s') in (2, 3, 4): continue                 # (gravel and earth: no sewer under it)
        w = r['w']; stone = w < 5.6
        if r['type'] != 'Tänav': continue
        step, s0, i = (14 if stone else 26), 4.0, 0
        for a, b in zip(r['pts'], r['pts'][1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dz)
            while l > 0 and s0 <= l:
                k, side = s0 / l, 1 if i % 4 < 2 else -1
                off = (w / 2 - 0.45 if i % 2 else w * (0.12 + 0.08 * (i % 3))) * side
                x, z = a[0] + dx * k - dz / l * off, a[1] + dz * k + dx / l * off
                if far(x, z, ((7.0 if stone else 12.0) if i % 2 == 0 else (5.0 if stone else 8.0))):
                    grid.setdefault((int(x // 1.2), int(z // 1.2)), []).append((x, z))
                    sx, sz = int((x - G0) // S), int((z - G0) // S)
                    out.setdefault((sx, sz), ([], []))[i % 2].append((round((x - G0 - sx * S) * 100), round((z - G0 - sz * S) * 100)))
                    ruled[i % 2] += 1
                s0 += step / 2
                i += 1
            s0 -= l
    to = os.path.join(OUT, 'covers')
    os.makedirs(to, exist_ok=True)
    size = 0
    for (sx, sz), (covers, drains) in out.items():
        if not os.path.exists(os.path.join(OUT, 'sec', f'{sx}_{sz}.kvs')): continue
        b = struct.pack(f'<{1 + 2 * (len(covers) + len(drains))}H', len(covers), *(v for p in covers + drains for v in p))
        open(os.path.join(to, f'{sx}_{sz}.bin'), 'wb').write(b)
        size += len(b)
    print(len(got), 'seen;', n[0], 'covers,', n[1], 'drains; by rule', *ruled, ';', size // 1024, 'KB')


main()
