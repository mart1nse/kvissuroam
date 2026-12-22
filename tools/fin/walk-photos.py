"""Where Hämeenlinna's streets have a kerb and a walk beside them, as street photographs show it (22 Dec 2026).

    CITY=hameenlinna python tools/realism/list_images.py /tmp/fin/images.jsonl      # every photo of the town, once
    python tools/fin/walk-photos.py /tmp/fin/images.jsonl /tmp/fin/det.jsonl        # some 2 minutes
    python tools/fin/walks.py                                                       # which lays the walks

No open data has the city's sidewalks. Mapillary marks the road, the kerb and the walk in its photos of 2020 and later;
those marks (not the photos) are asked for every photo taken from a street, and read across the street 6 to 13 m ahead of
the camera, from the road's own edge in the picture (a phone's place is metres off to the side, so nothing is read by
where a thing would stand on the map). Writes tools/fin/walk-photos.json: a stretch of 16 m and a side of it a row,
[x, z, side, walk, kerb, photos]: how many of its photos have a walk within 2.5 m of the road's edge, and a kerb.
Marks (c) Mapillary contributors, CC BY-SA.
"""
import base64
import collections
import functools
import json
import math
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

os.environ['CITY'] = 'hameenlinna'
import mapbox_vector_tile as mvt                  # noqa: E402
import numpy as np                                # noqa: E402
from PIL import Image, ImageDraw                  # noqa: E402
from pyproj import Transformer                    # noqa: E402
from scipy.spatial import cKDTree                 # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
import colours as C                               # noqa: E402
import world                                      # noqa: E402

DATA = os.path.join(HERE, '..', '..', 'public', 'data', 'hml')
NOT = ('Rada', 'Kergliiklustee', 'Muu tee')
WANT = ('road', 'sidewalk', 'curb')


def stations(roads, step=2.0):
    """[x, z, tx, tz, w, road, m along it] every `step` m of every paved street"""
    out = []
    for ri, q in enumerate(roads):
        if q.get('e') or q['type'] in NOT or q.get('s') in (2, 3):
            continue
        p, s0 = q['pts'], 0
        for a, b in zip(p, p[1:]):
            l = math.dist(a, b)
            if l < 0.01:
                continue
            n = max(1, int(round(l / step)))
            ux, uz = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            out += [(a[0] + ux * l * k / n, a[1] + uz * l * k / n, ux, uz, q['w'], ri, s0 + l * k / n) for k in range(n)]
            s0 += l
    return np.array(out)


def fetch(images, path, tree):
    rows = [json.loads(l) for l in open(images)]
    rows = [r for r in rows if r[3] and r[7] and r[11] and r[5] != 'spherical' and 1970 + (r[8] or 0) / 3.156e10 >= 2019.95]
    E, N = Transformer.from_crs(4326, 3067, always_xy=True).transform([r[1] for r in rows], [r[2] for r in rows])
    X, Z = np.array(E) - 360365, 6765950 - np.array(N)
    sel = np.flatnonzero(tree.query(np.c_[X, Z])[0] < 9)
    print(len(rows), 'photos of 2020 and later,', len(sel), 'from a street', flush=True)
    lock, key = threading.Lock(), os.environ.get('MAPILLARY_TOKEN', 'MLY|0|0')
    with open(path + '.part', 'w') as out:
        def one(i):
            r = rows[i]
            for k in range(4):
                try:
                    q = urllib.request.Request(f'https://graph.mapillary.com/{r[0]}/detections?fields=value,geometry', headers={'Authorization': 'OAuth ' + key})
                    d = json.load(urllib.request.urlopen(q, timeout=60))['data']
                    break
                except Exception:
                    time.sleep(1 + 2 * k)
            else:
                return
            o = []
            for x in d:
                v = x['value'].split('--')[-1]
                if v not in WANT:
                    continue
                for q in mvt.decode(base64.b64decode(x['geometry'])).values():
                    for f in q['features']:
                        c = f['geometry']['coordinates']
                        o += [[v, q['extent'], ring] for ring in ([c[0]] if f['geometry']['type'] == 'Polygon' else [a[0] for a in c])]
            if o:
                with lock:
                    out.write(json.dumps([float(X[i]), float(Z[i]), r[5], r[6], r[7], r[11], r[12], o]) + '\n')
        with ThreadPoolExecutor(24) as ex:
            list(ex.map(one, sel))
    os.replace(path + '.part', path)


@functools.lru_cache(300)
def heights(sx, sz):
    try:
        return world.read_sector(sx, sz)[0]
    except Exception:
        return None


def ground(x, z):
    sx, sz = int((x - world.G0) // world.S), int((z - world.G0) // world.S)
    h = heights(sx, sz)
    if h is None:
        return 0.0
    r = world.META['height']['res']
    return float(h[min(h.shape[0] - 1, int((z - world.G0 - sz * world.S) / r)), min(h.shape[1] - 1, int((x - world.G0 - sx * world.S) / r))])


def main():
    images, path = sys.argv[1], sys.argv[2]
    S = stations(json.load(open(os.path.join(DATA, 'vectors.json')))['roads'])
    tree = cKDTree(S[:, :2])
    if not os.path.exists(path):
        fetch(images, path, tree)
    ds = np.arange(-10, 10.01, 0.15)
    seen = collections.defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        x, z, ct, cp, rot, w, h, marks = r if len(r) == 8 else (r[1], r[2], r[4], r[5], r[6], r[8], r[9], r[10])
        d, j = tree.query([x, z])
        if d > 7:
            continue
        Rw = C.rodrigues(rot)
        R = np.stack([Rw[:, 0], Rw[:, 2], -Rw[:, 1]], 1)
        f = (cp or [0.85, 0, 0])[:3]
        fw = R.T @ np.array([0, 0, 1.0])
        c = (fw[0] * S[j, 2] + fw[2] * S[j, 3]) / max(1e-6, math.hypot(fw[0], fw[2]))
        if abs(c) < 0.85:                                 # (looking along the street only)
            continue
        sg, W = 1 if c > 0 else -1, 512
        H = max(64, int(W * h / w))
        m = {}
        for nm in WANT:
            im = Image.new('L', (W, H))
            dr = ImageDraw.Draw(im)
            for k, ext, ring in marks:
                if k == nm and len(ring) > 2:
                    dr.polygon([(a / ext * W, (1 - b / ext) * H) for a, b in ring], fill=1)
            m[nm] = np.asarray(im)
        if m['road'].sum() < 800:
            continue
        g0 = ground(x, z) + C.CAM_H
        for ahead in (6, 8, 10, 13):
            k = j + sg * int(round(ahead / 2))
            if not 0 <= k < len(S) or S[k, 5] != S[j, 5]:
                break
            px, pz, ux, uz = S[k, :4]
            P = np.stack([px - uz * ds, np.full(len(ds), ground(px, pz)), pz + ux * ds], 1) - np.array([x, g0, z])
            U, V, ok = C.project(P, R, f[0], f[1], f[2], ct == 'fisheye', w / h)
            ok = ok & (U > 0) & (U < 1) & (V > 0) & (V < 1)
            a, b = np.clip((U * W).astype(int), 0, W - 1), np.clip((V * H).astype(int), 0, H - 1)
            ro, sw, cu = ((m[nm][b, a] > 0) & ok for nm in WANT)
            if ro.sum() < 10:
                continue
            mid = int(np.median(np.flatnonzero(ro)))
            for side in (-1, 1):
                e, gap = mid, 0
                for q in range(mid, len(ds) if side > 0 else -1, side):
                    if ro[q]:
                        e, gap = q, 0
                    else:
                        gap += 1
                        if gap > 6:
                            break
                far = e + side * 20
                if not 0 <= far < len(ds) or not ok[far]:     # (the ground 3 m past the edge is in the picture)
                    continue
                near = [e + side * q for q in range(28) if 0 <= e + side * q < len(ds)]
                ss = [q for q, i in enumerate(near) if sw[i]]
                seen[(int(S[k, 5]), int(round(S[k, 6] / 16)), side)].append((len(ss) > 5 and ss[0] * 0.15 < 2.5, any(cu[i] for i in near), px, pz))
    out = []
    for (ri, b, side), l in sorted(seen.items()):
        if len(l) < 2:
            continue
        out.append([round(float(np.mean([q[2] for q in l])), 1), round(float(np.mean([q[3] for q in l])), 1), side, round(float(np.mean([q[0] for q in l])), 2), round(float(np.mean([q[1] for q in l])), 2), len(l)])
    json.dump(out, open(os.path.join(HERE, 'walk-photos.json'), 'w'), separators=(',', ':'))
    print(len(out), 'stretches seen,', sum(q[3] >= 0.4 for q in out), 'with a walk,', sum(q[4] >= 0.4 for q in out), 'with a kerb')


if __name__ == '__main__':
    main()
