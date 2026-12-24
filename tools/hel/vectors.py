"""The map's lists: roads, waters, bridges, the far ground and its picture, and meta.json.

    python3 -I tools/hel/vectors.py        (2 minutes; after bake.py)

Then: node tools/bake/ortho-ktx2.mjs public/data/hel/ortho; python3 tools/bake/overview-small.py.
"""
import glob
import json
import os
import pickle
import sys

import numpy as np
import rasterio
import shapely
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402

FAR = (-12000, -14000, 12000, 16000)      # the far ground's box: the sheets of the elevation model
RES = 48


def rows(p, k=1):
    return [[round(float(x), k), round(float(z), k)] for x, z in p]


def ring(r, k=1):
    c = np.asarray(r.coords)[:-1]
    return rows(c, k)


def roads(links):
    ok = [r for r in links if not r['foot'] and len(r['pts']) > 1]
    G = U.Ground(U.dem())
    out = []
    for r in ok:                                    # (a tunnel in the rock: not on the map)
        if r['lvl'] == -11 or r['lvl'] < 0:
            m = r['pts'][len(r['pts']) // 2]
            if G.at(m[:2])[0] - m[2] > 1.8:
                continue
        r['deck'] = r['lvl'] >= 1
        out.append(r)
    same = lambda a, b: a['name'] == b['name'] and a['type'] == b['type'] and a['deck'] == b['deck'] and a['one'] == b['one'] and a['gravel'] == b['gravel'] and abs(a['w'] - b['w']) < 1.0 and a.get('lanes') == b.get('lanes') and a['cls'] == b['cls']
    ch = U.chains(out, same)
    # the photo's own tone along a road, for its tarmac
    P = []
    for i, (ks, pts) in enumerate(ch):
        d, p, _ = U.along(pts, 6.0)
        P.append(np.c_[p[:, :2], np.full(len(p), i)])
    P = np.concatenate(P)
    sq = np.floor((P[:, :2] - C.G0) / C.S).astype(int)
    col = np.full((len(P), 3), np.nan)
    for sx, sz in C.squares():
        m = np.flatnonzero((sq[:, 0] == sx) & (sq[:, 1] == sz))
        f = f'{C.OUT}/ortho/{sx}_{sz}_0_0.jpg'
        if len(m) and os.path.exists(f):
            a = np.asarray(Image.open(f).convert('RGB'))
            c = np.clip(((P[m, 0] - C.G0 - sx * C.S) * 1.6).astype(int), 0, 1023), np.clip(((P[m, 1] - C.G0 - sz * C.S) * 1.6).astype(int), 0, 1023)
            col[m] = a[c[1], c[0]]
    first = np.searchsorted(P[:, 2], np.arange(len(ch) + 1))
    lines = []
    for i, (ks, pts) in enumerate(ch):
        r = out[ks[0]]
        L = [np.hypot(*np.diff(out[k]['pts'][:, :2], axis=0).T).sum() for k in ks]
        w = float(np.average([out[k]['w'] for k in ks], weights=np.maximum(L, 0.1)))
        g = shapely.simplify(shapely.LineString(pts[:, :2]), 0.25)
        q = {'name': r['name'], 'type': r['type'], 'w': round(w, 1), 'pts': rows(shapely.get_coordinates(g), 1)}
        if r['deck']:
            q['e'] = 1
        if r['gravel']:
            q['s'] = 2
        else:
            c = col[first[i]:first[i + 1]]
            c = c[np.isfinite(c[:, 0])]
            if len(c):
                sat = (c.max(1) - c.min(1)) / np.maximum(c.max(1), 1)
                c = c[sat < 0.16] if (sat < 0.16).sum() >= 4 else c
                q['c'] = [int(v) for v in np.median(c, 0)]
        n = r.get('lanes') or (max(1, round(w / 3.7)) if r['one'] else 2)
        if r['type'] == 'Muu tee' or r['cls'] >= 5 and n <= 2 or r['one'] and n < 2 or w < 5.4:
            q['nomark'] = True
        elif n > 2 or r['one']:
            q['l'] = -n if r['one'] else n
        if r['ty'] in (1, 2) and r['cls'] <= 2 and not r['real']:
            q['edges'] = True
        lines.append(q)
    print(len(ok), 'links,', len(lines), 'roads,', sum(len(q['pts']) for q in lines), 'points')
    return lines


STONE = {'sett', 'cobblestone', 'unhewn_cobblestone', 'paving_stones', 'cobblestone:flattened', 'bricks', 'granite:plates'}


def unpainted(lines):
    """No painted line on a street laid in stone (the setts of Kruununhaka and Bulevardi), as OpenStreetMap has their surface."""
    W = [(shapely.LineString(p), t['surface'] in STONE) for p, t in pickle.load(open(f'{C.SRC}/osm/hel.pkl', 'rb'))['w'] if len(p) > 1 and 'surface' in t and t.get('highway', 'footway') not in ('footway', 'cycleway', 'path', 'steps', 'platform')]
    T = shapely.STRtree([g for g, _ in W])
    n = 0
    for q in lines:
        if q.get('nomark'):
            continue
        g = shapely.LineString(q['pts'])
        at = shapely.line_interpolate_point(g, np.arange(3, max(3.1, g.length), 8.0))
        i, j = T.query_nearest(at, max_distance=max(4.0, q['w'] / 2), all_matches=False)
        if len(j) and np.mean([W[k][1] for k in j]) > 0.5 and len(j) > 0.4 * len(at):
            q['nomark'] = True
            n += 1
    print(n, 'streets of stone without a painted line')
    return lines


def waters(net):
    """The sea and every pond and river: whole in the squares, coarse beyond them."""
    zone = shapely.union_all([C.box(i, j, 30) for i, j in C.squares()])
    sea = []
    near = shapely.simplify(net['sea'].intersection(zone), 0.5)
    far = shapely.simplify(net['sea'].difference(zone).intersection(shapely.box(*FAR)), 12)
    for g in (near, far):
        # (in blocks: a hole in each of a thousand islands in one ring takes an age to cut into triangles)
        x0, z0, x1, z1 = g.bounds
        for x in np.arange(x0 // 1280 * 1280 - 160, x1, 1280):
            for z in np.arange(z0 // 1280 * 1280 - 160, z1, 1280):
                for p in U.pieces(g.intersection(shapely.box(x, z, x + 1280, z + 1280))):
                    if p.area > 4:
                        sea.append(p)
    out = [{'level': U.SEA, 'river': True, 'polys': [poly(p) for p in sea]}]
    for y, g in net['ponds']:
        q = [poly(p) for p in U.pieces(shapely.simplify(g, 0.3)) if p.area > 6]
        if q:
            out.append({'level': y, 'river': False, 'polys': q})
    print(len(sea), 'pieces of sea,', len(out) - 1, 'other waters')
    return out


def poly(p):
    return {'outer': ring(p.exterior), 'holes': [ring(r) for r in p.interiors if shapely.Polygon(r).area > 6]}


def decks(net):
    out = []
    for d in net['decks']:
        p, hw = d['pts'], d['hw']
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
        # (points where the line, its height or its width needs one)
        keep = [0]
        for i in range(1, len(p) - 1):
            j = keep[-1]
            f = (s[j + 1:i + 1] - s[j]) / max(s[i + 1] - s[j], 1e-6)
            e = lambda a: np.abs(a[j + 1:i + 1] - (a[j] + (a[i + 1] - a[j]) * f)).max()
            if max(e(p[:, 0]), e(p[:, 1])) > 0.06 or e(p[:, 2]) > 0.02 or e(hw) > 0.15 or s[i + 1] - s[j] > 12:
                keep.append(i)
        keep.append(len(p) - 1)
        q = {'k': 1, 'hw': round(float(np.median(hw)), 2), 'pts': [[round(float(p[i, 0]), 2), round(float(p[i, 1]), 2), round(float(p[i, 2]), 2), round(float(p[i, 2]), 2)] for i in keep], 'rs': [3] * len(keep), 'n': d['name'] or 'silta'}
        if np.ptp(hw) > 0.3:
            q['ws'] = [round(float(hw[i]), 2) for i in keep]
        if d.get('fw'):
            q['fw'] = d['fw']                             # (its footways, left and right: slabs.py)
        q['b'] = 'girder' if not d['foot'] or d['len'] > 25 else 'small'
        if d['wet']:
            q['w'] = 1
        else:
            q['land'] = 1
        out.append(q)
    return out


def far():
    """The far ground: heights every 48 m."""
    x0, z0, x1, z1 = FAR
    nx, nz = (x1 - x0) // RES + 1, (z1 - z0) // RES + 1
    a = np.zeros((nz * 4, nx * 4), 'float32')
    for f in glob.glob(f'{C.SRC}/dem/*.tif'):
        with rasterio.open(f) as d:
            t = d.read(1, out_shape=(d.height // 6, d.width // 6), resampling=rasterio.enums.Resampling.average)     # 12 m
            c, r = int(round((d.bounds.left - C.E0 - x0 + RES / 2) / 12)), int(round((C.N0 - d.bounds.top - z0 + RES / 2) / 12))
        r1, c1 = min(r + t.shape[0], a.shape[0]), min(c + t.shape[1], a.shape[1])
        if r1 > max(r, 0) and c1 > max(c, 0):
            a[max(r, 0):r1, max(c, 0):c1] = t[max(-r, 0):r1 - r, max(-c, 0):c1 - c]
    h = ndimage.gaussian_filter(a.reshape(nz, 4, nx, 4).mean((1, 3)), 0.7)
    np.clip(np.round((h + 100) / 0.01), 0, 65535).astype('<u2').tofile(f'{C.OUT}/coarse.bin')
    return nx, nz


def overview():
    """The far ground's picture: the region's photo at 7 m a pixel (HEL_SRC/orto/far_*.jpg, tools/hel/fetch.py), the squares' own over it."""
    x0, z0, x1, z1 = FAR
    N = 4096
    w, h = N, N
    im = Image.new('RGB', (w, h), (96, 110, 92))
    kx, kz = w / (x1 - x0), h / (z1 - z0)
    for f in glob.glob(f'{C.SRC}/orto/far_*.jpg'):
        i, j = (int(v) for v in os.path.basename(f)[4:-4].split('_'))
        t = Image.open(f).convert('RGB')
        s = 6000
        im.paste(t.resize((round((i + 1) * s * kx) - round(i * s * kx), round((j + 1) * s * kz) - round(j * s * kz)), Image.LANCZOS), (round(i * s * kx), round(j * s * kz)))
    for sx, sz in C.squares():
        f = f'{C.OUT}/ortho/{sx}_{sz}_0_0.jpg'
        if os.path.exists(f):
            a, b = round((C.G0 + sx * C.S - x0) * kx), round((C.G0 + sz * C.S - z0) * kz)
            c, d = round((C.G0 + (sx + 1) * C.S - x0) * kx), round((C.G0 + (sz + 1) * C.S - z0) * kz)
            im.paste(Image.open(f).convert('RGB').resize((c - a, d - b), Image.LANCZOS), (a, b))
    im.save(f'{C.OUT}/ortho/overview.jpg', quality=85)


def boundary():
    g = shapely.simplify(C.drivable(), 3)
    return rows(shapely.get_coordinates(max(shapely.get_parts(g), key=lambda p: p.area).exterior)[:-1])


def main():
    links = pickle.load(open(f'{U.WORK}/links.pkl', 'rb'))
    net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
    v = {'water': waters(net), 'roads': unpainted(roads(links)), 'areas': [], 'walls': [], 'decks': decks(net)}
    json.dump(v, open(f'{C.OUT}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print({k: len(json.dumps(q, separators=(',', ':'))) // 1000 for k, q in v.items()}, 'KB')
    nx, nz = far()
    overview()
    sq = [q for q in C.squares() if os.path.exists(f'{C.OUT}/sec/{q[0]}_{q[1]}.kvs')]
    old = json.load(open(f'{C.OUT}/meta.json')) if os.path.exists(f'{C.OUT}/meta.json') else {}
    meta = {
        **old,
        'origin': {'e': C.E0, 'n': C.N0, 'h': 0.0, 'crs': 'EPSG:3067'},
        'sector': {**old.get('sector', {}), 'size': 640.0, 'grid0': -800.0, 'list': [[i, j, 1] for i, j in sq], 'bm': [f'{i}_{j}' for i, j in sq]},
        'coarse': {'x0': FAR[0], 'z0': FAR[1], 'x1': FAR[2], 'z1': FAR[3], 'res': float(RES), 'nx': nx, 'nz': nz},
        'height': {'res': 2.0, 'n': 321, 'scale': 0.01, 'offset': -100.0},
        'surface': {'res': 1.0, 'n': 640, 'classes': ['grass', 'paved', 'gravel', 'dirt', 'water']},
        'sdf': {'res': 0.5, 'n': 1281, 'min': -4.0, 'max': 12.0},
        'ortho': {**old.get('ortho', {}), 'px': 1024, 'x': []},
        'lowres': 0.5,
        'boundary': boundary(),
        'riverLevel': U.SEA,
        'start': old.get('start', {'x': 1100.0, 'z': 8372.0, 'heading': 0.0}),
        'attribution': 'Katu- ja viheralueet, puut, rakennukset: Helsingin kaupunki; rakennukset, tiet: Vantaan kaupunki; ortokuva 2023 ja maanpeite 2024: HSY ja alueen kunnat; korkeusmalli, Maastotietokanta: Maanmittauslaitos; Digiroad 2025: Väylävirasto; CC BY 4.0; © OpenStreetMap contributors (ODbL)',
    }
    json.dump(meta, open(f'{C.OUT}/meta.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for f, d in (('props', {'faces': ['speed', 'prohibit', 'noentry', 'mandatory', 'warning', 'yield', 'priority', 'crossing', 'info', 'stop'], 'stride': 5, 'sectors': {}}), ('signs', {'stride': 9, 'credit': '', 'texts': [], 'sectors': {}}), ('fuel', {'brands': [], 'st': []}), ('stores', {'brands': [], 'st': []})):
        if not os.path.exists(f'{C.OUT}/{f}.json'):
            json.dump(d, open(f'{C.OUT}/{f}.json', 'w'))
    print(len(sq), 'squares')


if __name__ == '__main__':
    main()
