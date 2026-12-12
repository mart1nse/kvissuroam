#!/usr/bin/env python3
"""A plan picture of a piece of Rapla for hand work: python3 tools/rpl/plan.py X Z R OUT.png [OSM.json]
The air photo (Maa-amet WMS, kept in $WMS_CACHE or /tmp) under the map's own blocks: each block's wall lines in
yellow with its square and base id (the id houseskin and addHouseColours ask for), a 20 m grid with game coordinates,
and with an OSM extract (nodes/ways in game coordinates) the road names and house numbers.
Prints one line per block: square base | centre | size | foot eaves top.
MARK="x,z;x,z x,z;..." in the environment draws red marks: a point as a cross, several points as a line (to check
where a pylon, a wall or a parapet of a hand-made place stands against the roads and paths on the photo)."""
import sys, os, gzip, json, io, urllib.request
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
X, Z, R, OUT = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
OSM = sys.argv[5] if len(sys.argv) > 5 else None
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DATA = os.path.join(ROOT, 'public', 'data', 'rpl')
META = json.load(open(f'{DATA}/meta.json'))
E0, N0 = META['origin']['e'], META['origin']['n']
S, G0 = META['sector']['size'], META['sector']['grid0']
hn, sn, dn = META['height']['n'], META['surface']['n'], META['sdf']['n']
PX = 1400
K = PX / (2 * R)
cache = os.environ.get('WMS_CACHE', '/tmp')
f = f'{cache}/rpl_{X:.0f}_{Z:.0f}_{R:.0f}.jpg'
if not os.path.exists(f):
    bbox = f'{E0 + X - R},{N0 - Z - R},{E0 + X + R},{N0 - Z + R}'
    url = ('https://kaart.maaamet.ee/wms/fotokaart?service=WMS&version=1.1.1&request=GetMap&layers=EESTIFOTO&styles='
           f'&srs=EPSG:3301&bbox={bbox}&width={PX}&height={PX}&format=image/jpeg')
    open(f, 'wb').write(urllib.request.urlopen(url, timeout=120).read())
im = Image.open(f).convert('RGB').resize((PX, PX))
d = ImageDraw.Draw(im)
px = lambda x, z: ((x - X + R) * K, (z - Z + R) * K)
step = 20 if R <= 260 else 50
for g in np.arange(np.ceil((X - R) / step) * step, X + R, step):
    d.line([px(g, Z - R), px(g, Z + R)], fill=(255, 255, 255) if g % (step * 5) == 0 else (150, 150, 150), width=1)
    if g % (step * 5) == 0: d.text((px(g, 0)[0] + 2, 2), f'x{g:.0f}', fill=(255, 255, 255))
for g in np.arange(np.ceil((Z - R) / step) * step, Z + R, step):
    d.line([px(X - R, g), px(X + R, g)], fill=(255, 255, 255) if g % (step * 5) == 0 else (150, 150, 150), width=1)
    if g % (step * 5) == 0: d.text((2, px(0, g)[1] + 2), f'z{g:.0f}', fill=(255, 255, 255))
def rd(sx, sz):
    p = f'{DATA}/sec/{sx}_{sz}.kvs'
    if not os.path.exists(p): return None
    raw = gzip.decompress(open(p, 'rb').read())
    nv = int(np.frombuffer(raw, '<u4', 8)[4]); o = 32 + hn * hn * 2 + sn * sn + dn * dn
    pq = np.frombuffer(raw, '<i2', nv * 3, o).reshape(nv, 3); o += nv * 6
    o += nv * 3; o += nv * 3
    kind = np.frombuffer(raw, 'u1', nv, o); o += nv
    base = np.frombuffer(raw, '<i2', nv, o)
    return pq, kind, base
labels = []
for sx in range(int((X - R - 40 - G0) // S), int((X + R + 40 - G0) // S) + 1):
    for sz in range(int((Z - R - 40 - G0) // S), int((Z + R + 40 - G0) // S) + 1):
        r = rd(sx, sz)
        if r is None: continue
        pq, kind, base = r
        xs, zs = G0 + sx * S, G0 + sz * S
        for b in np.unique(base):
            m0 = np.flatnonzero(base == b)
            _, inv = np.unique(pq[m0], axis=0, return_inverse=True)
            inv = inv.reshape(-1, 3)
            g = coo_matrix((np.ones(len(inv) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(inv.max() + 1,) * 2)
            nc, lab = connected_components(g, directed=False)
            tl = lab[inv[:, 0]]
            for c in range(nc):
                t = m0.reshape(-1, 3)[tl == c]
                P = pq[t.ravel()]; x = P[:, 0] * 0.05 + xs; y = P[:, 1] * 0.01; z = P[:, 2] * 0.05 + zs
                cx, cz = (x.min() + x.max()) / 2, (z.min() + z.max()) / 2
                if abs(cx - X) > R + 30 or abs(cz - Z) > R + 30: continue
                if x.max() - x.min() < 1.5 and z.max() - z.min() < 1.5: continue      # a canopy's post
                k = kind[t.ravel()]; ry = y[k == 1]
                eav = ry.min() if len(ry) else y.max()
                tri = np.stack([x, z], 1).reshape(-1, 3, 2); kk = k.reshape(-1, 3)[:, 0]
                for T in tri[kk != 1]:
                    for i in range(3):
                        a, bb = T[i], T[(i + 1) % 3]
                        if abs(a[0] - bb[0]) + abs(a[1] - bb[1]) > 0.2: d.line([px(*a), px(*bb)], fill=(255, 230, 0), width=2)
                labels.append((cx, cz, f'{sx}_{sz} {int(b)}'))
                print(f'{sx}_{sz} {int(b):5d} | {cx:8.1f} {cz:8.1f} | {x.max()-x.min():5.1f} {z.max()-z.min():5.1f} | {b*0.01:5.1f} {eav:5.1f} {y.max():5.1f}')
if OSM:
    o = json.load(open(OSM))
    for w in o['ways']:
        t = w['t']; p = w['p']
        if 'highway' in t and t.get('name'):
            pts = [q for q in p if abs(q[0] - X) < R and abs(q[1] - Z) < R]
            if len(pts) >= 2:
                d.line([px(*q) for q in pts], fill=(0, 255, 255), width=1)
                m = pts[len(pts) // 2]; d.text(px(*m), t['name'], fill=(0, 255, 255))
        if t.get('addr:housenumber') and 'building' in t:
            cx, cz = np.mean([q[0] for q in p]), np.mean([q[1] for q in p])
            if abs(cx - X) < R and abs(cz - Z) < R:
                d.text((px(cx, cz)[0] - 14, px(cx, cz)[1] + 6), f"{t.get('addr:street', '')[:9]} {t['addr:housenumber']}", fill=(255, 150, 255))
    for n in o['nodes']:
        t = n['t']; q = n['p']
        if abs(q[0] - X) < R and abs(q[1] - Z) < R and (t.get('name') and (t.get('shop') or t.get('amenity') or t.get('tourism') or t.get('historic'))):
            d.ellipse([px(q[0] - 1, q[1] - 1), px(q[0] + 1, q[1] + 1)], outline=(255, 80, 80)); d.text(px(q[0] + 1.5, q[1] - 2), t['name'][:18], fill=(255, 120, 120))
for cx, cz, s in labels:
    xy = px(cx, cz); d.rectangle([xy[0] - 2, xy[1] - 1, xy[0] + len(s) * 6 + 2, xy[1] + 11], fill=(0, 0, 0)); d.text(xy, s, fill=(255, 255, 0))
for m in filter(None, os.environ.get('MARK', '').split(';')):
    q = [px(*map(float, v.split(','))) for v in m.split()]
    if len(q) == 1: d.line([(q[0][0] - 7, q[0][1]), (q[0][0] + 7, q[0][1])], fill=(255, 0, 0), width=2); d.line([(q[0][0], q[0][1] - 7), (q[0][0], q[0][1] + 7)], fill=(255, 0, 0), width=2)
    else: d.line(q, fill=(255, 0, 0), width=2)
im.save(OUT)
