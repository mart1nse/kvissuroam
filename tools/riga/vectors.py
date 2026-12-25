"""The map's lists: roads, waters, bridges, the far ground and its picture, and meta.json.

    python3 -I tools/riga/vectors.py        (2 minutes; after bake.py)

Then: node tools/bake/ortho-ktx2.mjs public/data/riga/ortho; python3 tools/bake/overview-small.py. Helsinki's tool (tools/hel/vectors.py) does the
roads, waters and bridges; here is what differs: the far ground is the laser scan's as far as that goes, its picture the same air photo's.
"""
import json
import os
import pickle
import sys

import numpy as np
import shapely
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ends  # noqa: E402
import ground as U  # noqa: E402
import osm  # noqa: E402
import photo  # noqa: E402
import scan  # noqa: E402

V = C.hel('vectors')
FAR = V.FAR = (-13200, -10080, 16080, 9120)      # the far ground's box: 2.5 km past the last streets
RES = V.RES
STONE = V.STONE


def unpainted(lines):
    """No painted line on a street laid in stone, as OpenStreetMap has their surface."""
    W = [(shapely.LineString(p), t['surface'] in STONE) for p, t, _ in osm.read()['w'] if len(p) > 1 and 'surface' in t and t.get('highway', 'footway') not in ('footway', 'cycleway', 'path', 'steps', 'platform')]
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


def far():
    """The far ground: heights every 48 m, the scan's own where it was read, evened out from there past it."""
    x0, z0, x1, z1 = FAR
    nx, nz = (x1 - x0) // RES + 1, (z1 - z0) // RES + 1
    h, n = np.load(f'{U.WORK}/dem.npy'), np.load(f'{U.WORK}/dem_n.npy')
    r, c = np.nonzero(n)
    i = np.round((U.Z0 + 2 * r - z0) / RES).astype(int) * nx + np.round((U.X0 + 2 * c - x0) / RES).astype(int)
    k = np.bincount(i, minlength=nx * nz)[:nx * nz].reshape(nz, nx)
    s = np.bincount(i, h[r, c], nx * nz)[:nx * nz].reshape(nz, nx)
    a = scan.filled((s / np.maximum(k, 1)).astype('float32'), k)
    a = ndimage.gaussian_filter(a, 0.7)
    np.clip(np.round((a + 100) / 0.01), 0, 65535).astype('<u2').tofile(f'{C.OUT}/coarse.bin')
    return nx, nz


def overview():
    """The far ground's picture: the air photo at 7 m a pixel, the squares' own over it."""
    import bake
    x0, z0, x1, z1 = FAR
    N = 4096
    im = Image.new('RGB', (N, N), (104, 118, 88))
    kx, kz = N / (x1 - x0), N / (z1 - z0)

    def put(a, X0, Z0, X1, Z1):
        l, t, r, b = round((X0 - x0) * kx), round((Z0 - z0) * kz), round((X1 - x0) * kx), round((Z1 - z0) * kz)
        im.paste(a.resize((r - l, b - t), Image.LANCZOS), (l, t))
    for X in range(int(x0 // 2500 * 2500), x1, 2500):
        for Z in range(int(z0 // 2500 * 2500), z1, 2500):
            # (whole sheets: their corners are at whole 2500 m of the national grid, not ours)
            qe, qn = int((C.E0 + X + 1250) // 2500), int((C.N0 - Z - 1250) // 2500)
            f = os.path.join(C.SRC, 'orto', f'rgb_{qe}_{qn}.tif')
            if os.path.exists(f):
                a = photo.crop('rgb', qe * 2500 - C.E0, C.N0 - (qn + 1) * 2500, (qe + 1) * 2500 - C.E0, C.N0 - qn * 2500, 625)
                put(Image.fromarray(bake.grade(a)), qe * 2500 - C.E0, C.N0 - (qn + 1) * 2500, (qe + 1) * 2500 - C.E0, C.N0 - qn * 2500)
    for sx, sz in C.squares():
        f = f'{C.OUT}/ortho/{sx}_{sz}_0_0.jpg'
        if os.path.exists(f):
            put(Image.open(f).convert('RGB'), C.G0 + sx * C.S, C.G0 + sz * C.S, C.G0 + (sx + 1) * C.S, C.G0 + (sz + 1) * C.S)
    im.save(f'{C.OUT}/ortho/overview.jpg', quality=85)


def bridges(net):
    """Helsinki's list of them, each end level with the street it comes down to (ends.py)."""
    out = ends.eased(V.decks(net), [d['foot'] for d in net['decks']], U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r')), ends.beyond(U.WORK))[0]
    return [{k: v for k, v in d.items() if k != 'cut'} for d in out]


def main():
    links = pickle.load(open(f'{U.WORK}/links.pkl', 'rb'))
    net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
    v = {'water': V.waters(net), 'roads': unpainted(V.roads(links)), 'areas': [], 'walls': [], 'decks': [{**d, 'n': 'tilts'} if d['n'] == 'silta' else d for d in bridges(net)]}
    json.dump(v, open(f'{C.OUT}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print({k: len(json.dumps(q, separators=(',', ':'))) // 1000 for k, q in v.items()}, 'KB')
    nx, nz = far()
    overview()
    sq = [q for q in C.squares() if os.path.exists(f'{C.OUT}/sec/{q[0]}_{q[1]}.kvs')]
    old = json.load(open(f'{C.OUT}/meta.json')) if os.path.exists(f'{C.OUT}/meta.json') else {}
    meta = {
        **old,
        'origin': {'e': C.E0, 'n': C.N0, 'h': 0.0, 'crs': 'EPSG:3059'},
        'sector': {**old.get('sector', {}), 'size': 640.0, 'grid0': -800.0, 'list': [[i, j, 1] for i, j in sq], 'bm': [f'{i}_{j}' for i, j in sq]},
        'coarse': {'x0': FAR[0], 'z0': FAR[1], 'x1': FAR[2], 'z1': FAR[3], 'res': float(RES), 'nx': nx, 'nz': nz},
        'height': {'res': 2.0, 'n': 321, 'scale': 0.01, 'offset': -100.0},
        'surface': {'res': 1.0, 'n': 640, 'classes': ['grass', 'paved', 'gravel', 'dirt', 'water']},
        'sdf': {'res': 0.5, 'n': 1281, 'min': -4.0, 'max': 12.0},
        'ortho': {**old.get('ortho', {}), 'px': 1024, 'x': []},
        'lowres': 0.5,
        'boundary': V.boundary(),
        'riverLevel': U.SEA,
        'start': old.get('start', {'x': 1010.0, 'z': 236.0, 'heading': 0.0}),
        'attribution': 'Lāzerskenēšana, ortofoto: LĢIA (CC0); ēku modeļi, dižkoki: Rīgas valstspilsētas pašvaldība (CC BY 4.0); ēkas: Valsts zemes dienests, Kadastrs (CC BY 4.0); © OpenStreetMap contributors (ODbL)',
    }
    json.dump(meta, open(f'{C.OUT}/meta.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    # (walls.json, empty as it is, must be there: without it no house gives way to the one made in Blender in its place)
    for f, d in (('walls', {'stride': 4, 'credit': '', 'sectors': {}}), ('props', {'faces': ['speed', 'prohibit', 'noentry', 'mandatory', 'warning', 'yield', 'priority', 'crossing', 'info', 'stop'], 'stride': 5, 'sectors': {}}), ('signs', {'stride': 9, 'credit': '', 'texts': [], 'sectors': {}}), ('fuel', {'brands': [], 'st': []}), ('stores', {'brands': [], 'st': []})):
        if not os.path.exists(f'{C.OUT}/{f}.json'):
            json.dump(d, open(f'{C.OUT}/{f}.json', 'w'))
    print(len(sq), 'squares')


if __name__ == '__main__':
    main()
