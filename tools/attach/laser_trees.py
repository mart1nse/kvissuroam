"""Single trees off the Land Board's low laser flight, where its own list of them has none (23 Dec 2026, Rõngu: the list of
Elva's municipality ends at N 6 446 853, so the church, the castle's ruin and the north half of the town stood bare).

    python tools/attach/laser_trees.py grid OUT <sheet>_2022_madal.laz ...        # a sheet of 1 km: OUT/<sheet>.npz (half a minute each)
    python tools/attach/laser_trees.py check OUT TOWN.json trees.npy              # what it finds against the list where both have trees
    python tools/attach/laser_trees.py write OUT TOWN.json CITY_DATA <z where the list begins>      # into the town's new squares (sec/*.kvs)

A tree is a top of the crowns' surface (half metre cells over the ground); its crown is the cells nearer to it than to any other
top, as far as they are over two fifths of its height (`check`: as high and as wide as the list has them). Whether it is a conifer
neither the points nor the photo's colour could say (tried on the 3,700 trees whose kind the list tells: hardly better than a guess), so it is
guessed, in patches, one in five as in the list. Trees over a road move to its verge or go (tools/bake/trees.py), none stands in a
house; a trunk goes into the square's distance field, as the bake has it.
Square files keep everything else as it was. Data: Maa- ja Ruumiamet.
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
G, N = 0.5, 2000                                              # a cell, cells a sheet
LOW = 3.6                                                     # the lowest tree, m


def grid(path, out):
    import laspy
    with laspy.open(path) as f:
        x0, y0 = (round(v / 1000) * 1000 for v in f.header.mins[:2])
        low, top = np.full(N * N, 1e9, 'float32'), np.full(N * N, -1e9, 'float32')
        house = np.zeros(N * N, 'uint16')
        for c in f.chunk_iterator(5_000_000):
            x, y, z, k = np.asarray(c.x) - x0, np.asarray(c.y) - y0, np.asarray(c.z, 'float32'), np.asarray(c.classification)
            ok = (x >= 0) & (x < 1000) & (y >= 0) & (y < 1000)
            i, z, k = (y[ok] / G).astype('int32') * N + (x[ok] / G).astype('int32'), z[ok], k[ok]
            np.minimum.at(low, i[k == 2], z[k == 2])
            np.add.at(house, i[k == 6], 1)
            u = np.isin(k, (1, 3, 4, 5))
            np.maximum.at(top, i[u], z[u])
    low, top = low.reshape(N, N), top.reshape(N, N)
    i = ndimage.distance_transform_edt(low > 1e8, return_distances=False, return_indices=True)
    h = np.where(top > -1e8, top - ndimage.uniform_filter(low[tuple(i)], 5), 0).clip(0, 60)
    np.savez_compressed(out, x0=x0, y0=y0, h=(h * 4).astype('uint8'), b=np.minimum(house.reshape(N, N), 255).astype('uint8'))


def sheets(folder):
    """All the grids as one: the west and south edge (L-EST97), crown heights, houses, where there is a sheet; rows go north."""
    S = [np.load(os.path.join(folder, f)) for f in sorted(os.listdir(folder)) if f.endswith('.npz')]
    x0, y0 = min(int(s['x0']) for s in S), min(int(s['y0']) for s in S)
    w, d = max(int(s['x0']) for s in S) + 1000 - x0, max(int(s['y0']) for s in S) + 1000 - y0
    out = [np.zeros((int(d / G), int(w / G)), 'uint8') for _ in range(3)]
    for s in S:
        at = np.s_[int((int(s['y0']) - y0) / G):, int((int(s['x0']) - x0) / G):]
        for o, k in zip(out, ('h', 'b')):
            o[at][:N, :N] = s[k]
        out[2][at][:N, :N] = 1
    return x0, y0, *out


def trees(folder):
    """E, N, height, crown's width."""
    x0, y0, h, house, had = sheets(folder)
    roof = ndimage.binary_dilation(house > 2, iterations=2)
    H = np.where(roof, 0, h).astype('float32') / 4
    flat = ndimage.gaussian_filter(ndimage.maximum_filter(H, 3), 1.5)
    # a wire or a mast is a thin line of cells: what is left of the crowns when they are opened by a metre
    body = ndimage.binary_opening(ndimage.binary_closing(H > 2.2, iterations=1), iterations=1)
    peak = (flat == ndimage.maximum_filter(flat, 5)) & (flat > LOW * 0.8) & body
    r, c = np.nonzero(peak)
    t = flat[r, c]
    order = np.argsort(-t)                                    # the tallest first: none nearer to a taller one than its crown reaches
    r, c, t = r[order], c[order], t[order]
    near = cKDTree(np.c_[r, c] * G)
    gone = np.zeros(len(t), bool)
    for i, js in enumerate(near.query_ball_point(np.c_[r, c] * G, 1.1 + 0.095 * t)):
        if not gone[i]:
            js = np.asarray(js)
            gone[js[js > i]] = True
    r, c, t = r[~gone], c[~gone], t[~gone]
    rr, cc = np.nonzero(body)
    far, own = cKDTree(np.c_[r, c] * G).query(np.c_[rr, cc] * G, distance_upper_bound=7.0, workers=-1)
    ok = np.isfinite(far)
    rr, cc, far, own = rr[ok], cc[ok], far[ok], own[ok]
    ok = flat[rr, cc] > 0.4 * t[own]
    rr, cc, own = rr[ok], cc[ok], own[ok]
    cells = np.bincount(own, minlength=len(t))
    tops = ndimage.maximum(H[rr, cc], own, np.arange(len(t)))
    T = np.c_[x0 + (c + 0.5) * G, y0 + (r + 0.5) * G, tops, 2 * np.sqrt(cells * G * G / np.pi)]
    return T[(tops >= LOW) & (cells >= 8)], (x0, y0, had)


def frame(town):
    sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
    import config
    T = json.load(open(town))
    return T, config.E0 - T['shift']['dE'], config.N0 - T['shift']['dN']


def check(folder, town, known):
    _, e0, n0 = frame(town)
    A, (x0, y0, had) = trees(folder)
    K = np.load(known)                                        # x, z, height, crown, 1 a conifer: the list's, the game's frame
    a = np.c_[A[:, 0] - e0, n0 - A[:, 1], A[:, 2:]]
    r, c = ((n0 - K[:, 1] - y0) / G).astype(int), ((K[:, 0] + e0 - x0) / G).astype(int)
    ok = (r >= 0) & (c >= 0) & (r < had.shape[0]) & (c < had.shape[1])
    K = K[ok][had[r[ok], c[ok]] > 0]
    z = K[:, 1].min()
    a = a[a[:, 1] > z]
    print('the list', len(K), 'found', len(a))
    for n, i in (('height', 2), ('crown', 3)):
        print(n, 'the list', np.percentile(K[:, i], [10, 50, 90]).round(1), 'found', np.percentile(a[:, i], [10, 50, 90]).round(1))
    d, j = cKDTree(K[:, :2]).query(a[:, :2])
    m = d < 1.5
    print('found trees with one of the list within 1.5 m:', round(m.mean(), 2))


def conifers(x, z, h):
    """One in five, in patches some 40 m wide, more among the tall."""
    rng = np.random.default_rng(23)
    k = ndimage.gaussian_filter(rng.standard_normal((512, 512)), 1.2, mode='wrap')
    k /= k.std()
    p = ndimage.map_coordinates(k, [z / 40, x / 40], order=1, mode='grid-wrap')
    return p + 0.7 * rng.standard_normal(len(x)) + np.clip((h - 10) / 14, -0.4, 0.6) > 1.05


def write(folder, town, city, north):
    sys.path.insert(0, HERE)
    from town import is_town
    T, e0, n0 = frame(town)
    import trees as rules
    north = float(north)
    A, _ = trees(folder)
    x, z = A[:, 0] - e0, n0 - A[:, 1]
    ok = (z < north) & is_town(T, x, z)
    for cx, cz, r in T.get('notrees', ()):                    # (a ruin's wall, a stage's roof: no house to the flight's classes)
        ok &= np.hypot(x - cx, z - cz) > r
    meta = json.load(open(os.path.join(city, 'meta.json')))
    size, g0 = meta['sector']['size'], meta['sector']['grid0']
    HN, SN, DN = meta['height']['n'], meta['surface']['n'], meta['sdf']['n']
    dmin, dspan = meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
    res = size / (DN - 1)
    A = np.c_[x, z, A[:, 2], np.clip(A[:, 3], 1.5, 12), conifers(x, z, A[:, 2])][ok]
    total = [0, 0]
    solid = {}
    files = {tuple(s): os.path.join(city, 'sec', f'{s[0]}_{s[1]}.kvs') for s in T['new']}
    sec = {k: gzip.open(p).read() for k, p in files.items()}
    for k, b in sec.items():
        solid[k] = np.frombuffer(b, 'u1', DN * DN, 32 + HN * HN * 2 + SN * SN).reshape(DN, DN).copy()
    put = {}
    for (sx, sz), b in sec.items():
        ox, oz = g0 + sx * size, g0 + sz * size
        if oz >= north:
            continue
        surf = np.frombuffer(b, 'u1', SN * SN, 32 + HN * HN * 2).reshape(SN, SN)
        m = (A[:, 0] >= ox) & (A[:, 0] < ox + size) & (A[:, 1] >= oz) & (A[:, 1] < oz + size)
        d = dmin + solid[sx, sz] / 255 * dspan                  # (metres to a wall, a pole, the map's edge)
        blocked = d[:-1:2, :-1:2][:SN, :SN] < 1.0
        t = A[m]
        r, c = np.clip((t[:, 1] - oz).astype(int), 0, SN - 1), np.clip((t[:, 0] - ox).astype(int), 0, SN - 1)
        t = t[~blocked[r, c]]
        t, _ = rules.clear_roads(t, surf, ox, oz, blocked=blocked)
        hq = np.frombuffer(b, '<u2', HN * HN, 32).reshape(HN, HN) * meta['height']['scale'] + meta['height']['offset']
        y = ndimage.map_coordinates(hq, [(t[:, 1] - oz) / size * (HN - 1), (t[:, 0] - ox) / size * (HN - 1)], order=1, mode='nearest')
        put[sx, sz] = np.c_[t[:, 0], y, t[:, 1], t[:, 2:]].astype('<f4')
        total[0] += len(t)
        for tx, tz, h in t[:, :3]:                              # its trunk, in the squares it is within reach of
            rad = min(0.45, max(0.14, 0.035 * h))
            for k in {(int((tx + a - g0) // size), int((tz + e - g0) // size)) for a in (-12.5, 12.5) for e in (-12.5, 12.5)}:
                if k not in solid:
                    continue
                lx, lz = (tx - g0 - k[0] * size) / res, (tz - g0 - k[1] * size) / res
                R = 12.5 / res
                ca, cb, ra, rb = max(int(lx - R), 0), min(int(lx + R) + 2, DN), max(int(lz - R), 0), min(int(lz + R) + 2, DN)
                if ca < cb and ra < rb:
                    q = np.hypot(np.arange(ca, cb)[None, :] - lx, np.arange(ra, rb)[:, None] - lz) * res - rad
                    q = np.clip(np.round((q - dmin) / dspan * 255), 0, 255).astype('uint8')
                    solid[k][ra:rb, ca:cb] = np.minimum(solid[k][ra:rb, ca:cb], q)
    for k, b in sec.items():
        head = list(struct.unpack('<4s7I', b[:32]))
        o = 32 + HN * HN * 2 + SN * SN
        t0 = o + DN * DN + head[4] * 15
        old = np.frombuffer(b, '<f4', head[5] * 6, t0).reshape(-1, 6)
        new = np.concatenate([old[old[:, 2] >= north], put[k]]) if k in put else old
        rest = b[t0 + head[5] * 24:]
        head[5] = len(new)
        total[1] += len(new)
        data = struct.pack('<4s7I', *head) + b[32:o] + solid[k].tobytes() + b[o + DN * DN:t0] + new.astype('<f4').tobytes() + rest
        if data != b:
            open(files[k], 'wb').write(gzip.compress(data, 9, mtime=0))
    print('trees off the laser flight', total[0], 'in the town now', total[1])


if __name__ == '__main__':
    if sys.argv[1] == 'grid':
        for f in sys.argv[3:]:
            grid(f, os.path.join(sys.argv[2], os.path.basename(f).split('_')[0] + '.npz'))
    elif sys.argv[1] == 'check':
        check(*sys.argv[2:5])
    elif sys.argv[1] == 'write':
        write(*sys.argv[2:6])
