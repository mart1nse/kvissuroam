"""Which of the map's trees are in bloom: horse chestnuts and lilacs (Martin, 25 Dec 2026, of twenty ideas for Riga: "Do ... 16", lilac and chestnut in bloom, petals over the
road). Written into the squares (public/data/riga/sec), where a tree says its kind: 16 + its number in src/trees/kinds.js, so 36 a chestnut and 37 a lilac. What they look like
is tools/trees (crown.py, sprays.py), the petals under them src/world/riga/petals.js.

    <python with numpy scipy> tools/riga/bloom.py          (after every bake of the squares, some 40 s; a second run changes nothing)
    <the same, pyproj too> -I tools/riga/bloom.py --known osm.json dizkoki.gpkg          (chestnuts.json anew: OpenStreetMap's trees as Overpass gives them, the city's old trees)

Chestnuts: the 240 somebody has written down (chestnuts.json), each at the map's own tree beside it; and of the maples in the middle of the city, which nobody has named and the
bake picked by the street, a third, whole rows and corners of parks at a time. Lilacs: the bushes the laser scan has in the gardens (the map's rowans under 5.5 m), a third of them
and half in the wooden districts; and there new ones behind the garden fences, over which they hang towards the street, as they do. A new one stands on a garden's grass, 1.2 m and
more from its fence, 2 m from a wall, 2.5 from another tree: nothing on a street or a pavement. Not in the Bikernieki circuit's squares, whose trees are that lap's.
"""
import glob
import gzip
import json
import math
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', '..', 'public', 'data', 'riga')
KNOWN = os.path.join(HERE, 'chestnuts.json')
S, G0, CELL = 640, -800, 4
MAPLE, ROWAN, CHESTNUT, LILAC = 23, 24, 36, 37
LAP = {(12, -3), (12, -2), (13, -3), (13, -2), (13, -1)}
MIDDLE = (1000, 100, 2600)                                # x, z, m: the maples of the middle
HOME, GRASS, HEDGE = 5, 0, 9
ADDED = 0.8037                                             # a new lilac is as wide as this much of its height, exactly: how a second run knows it


def h01(*k):
    s = math.sin(k[0] * 12.9898 + k[1] * 78.233 + (k[2] if len(k) > 2 else 0) * 37.719) * 43758.5453
    return s - math.floor(s)


def clump(x, z, m, seed):
    """A number that all trees of one clump of some m metres share, clumps of odd shapes."""
    i, j, best, u = math.floor(x / m), math.floor(z / m), 1e9, 0.0
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            d = (x / m - a - h01(a, b, seed)) ** 2 + (z / m - b - h01(a, b, seed + 1)) ** 2
            if d < best:
                best, u = d, h01(a, b, seed + 2)
    return u


def known(osm, old):
    """[[x, z] ...] of every horse chestnut and of every tree somebody calls a maple."""
    import sqlite3
    from pyproj import Transformer
    to = Transformer.from_crs(4326, 3059, always_xy=True).transform
    out = {'chestnut': [], 'maple': []}
    for e in json.load(open(osm))['elements']:
        t = e.get('tags', {})
        g = (t.get('genus') or t.get('species') or t.get('taxon') or '').split(' ')[0]
        # (Castanea there is the horse chestnut by its Latvian name, kastaņa: the sweet one does not stand Riga's winters)
        k = 'chestnut' if g in ('Castanea', 'Aesculus') else 'maple' if g == 'Acer' else None
        if k and 'lat' in e:
            x, y = to(e['lon'], e['lat'])
            out[k].append([round(x - 506000, 1), round(312000 - y, 1)])
    for name, b in sqlite3.connect(old).execute('select suga, geom from rigas_dizkoku_datubaze'):
        k = 'chestnut' if 'zirgkast' in (name or '').lower() else 'maple' if re.search('k[ļl]ava', (name or '').lower()) else None
        if k and b:
            at = 8 + (0, 32, 48, 48, 64)[b[3] >> 1 & 7]                                    # (a GeoPackage's own head before the plain geometry; a point, or a list of one)
            at += 9 if struct.unpack_from('<I', b, at + 1)[0] % 1000 == 4 else 0
            x, y = struct.unpack_from('<2d', b, at + 5)
            out[k].append([round(x - 506000, 1), round(312000 - y, 1)])
    for k in out:
        out[k].sort()
    json.dump(out, open(KNOWN, 'w'), separators=(',', ':'))
    print({k: len(v) for k, v in out.items()})


def timber():
    """Where the wooden houses stand (town/houses; its kinds 1 and 3 are boards)."""
    d = os.path.join(DATA, 'town', 'houses')
    b = gzip.open(os.path.join(d, 'looks.bin')).read()
    n = struct.unpack_from('<I', b, 4)[0]
    first = {(x, z): f for x, z, f in struct.iter_unpack('<2iI', b[8:8 + n * 12])}
    kind = np.frombuffer(b, 'u1', offset=8 + n * 12 + 4).reshape(-1, 32)[:, 3]
    out = []
    for q, f in first.items():
        p = os.path.join(d, '%d_%d.bin' % q)
        if os.path.exists(p):
            h = gzip.open(p).read()
            c = struct.unpack_from('<2I', h, 4)[1]
            row = np.frombuffer(h, '<i4', c * 3, 28).reshape(-1, 3)[:, 2]
            mid = np.frombuffer(h, '<i2', c * 4, 28 + c * 12).reshape(-1, 4)[:, 2:] * 0.05 + (G0 + q[0] * S, G0 + q[1] * S)
            out.append(mid[np.isin(kind[f + row], (1, 3))])
    return np.vstack(out)


def fences(q):
    """The square's fences as lines, and what the land is in cells of 4 m (green.py)."""
    p = os.path.join(DATA, 'green', '%d_%d.bin' % q)
    if not os.path.exists(p):
        return [], None
    b = gzip.open(p).read()
    n, o = struct.unpack_from('<H', b)[0], 8 + 160 * 160
    out = []
    for _ in range(n):
        kind, m = b[o], b[o + 2]
        if kind < HEDGE:
            out.append(np.frombuffer(b, '<u2', m * 2, o + 4).reshape(-1, 2) / 100 + (G0 + q[0] * S, G0 + q[1] * S))
        o += 4 + m * 4
    return out, np.frombuffer(b, 'u1', 160 * 160, 8).reshape(160, 160)


def main():
    from scipy.spatial import cKDTree
    said = json.load(open(KNOWN))
    maple, wood = cKDTree(said['maple']), cKDTree(timber())
    chest, hit = cKDTree(said['chestnut']), 0
    tell = dict(chestnuts=0, lilacs=0, new=0, squares=0)
    for f in sorted(glob.glob(os.path.join(DATA, 'sec', '*.kvs'))):
        q = tuple(int(v) for v in os.path.basename(f)[:-4].split('_'))
        if q in LAP:
            continue
        b = gzip.open(f).read()
        hn, sn, dn, nv, nt, nb, nf = struct.unpack_from('<7I', b, 4)
        at = len(b) - nf * 6 - nb * 6 - nt * 24
        was = b[at:at + nt * 24]
        T = np.frombuffer(was, '<f4').reshape(-1, 6).copy()
        T = T[~((T[:, 5] == LILAC) & (T[:, 4] == (T[:, 3] * np.float32(ADDED))))]
        x0, z0 = G0 + q[0] * S, G0 + q[1] * S
        lines, land = fences(q)
        if len(T):
            p = T[:, [0, 2]].astype(float)
            # the chestnuts that are known: the tree nearest to each, within 3 m
            near = [c for c in said['chestnut'] if x0 <= c[0] < x0 + S and z0 <= c[1] < z0 + S]
            if near:
                d, i = cKDTree(p).query(near)
                T[i[d < 3], 5] = CHESTNUT
                hit += int((d < 3).sum())
            for i in np.flatnonzero((T[:, 5] == MAPLE) & (T[:, 3] > 6) & (np.hypot(*(p - MIDDLE[:2]).T) < MIDDLE[2])):
                if clump(*p[i], 45, 71) < 0.34 and maple.query(p[i])[0] > 4:
                    T[i, 5] = CHESTNUT
            i = np.flatnonzero((T[:, 5] == ROWAN) & (T[:, 3] < 5.5) & (T[:, 3] > 2.2))
            if land is not None and len(i):
                c = np.clip(((p[i] - (x0, z0)) // CELL).astype(int), 0, 159)
                i = i[land[c[:, 1], c[:, 0]] == HOME]
                for k, old in zip(i, wood.query_ball_point(p[i], 60, return_length=True) >= 4 if len(i) else []):
                    if clump(*p[k], 24, 91) < (0.5 if old else 0.3):
                        T[k, 5] = LILAC
        new = []
        if lines and land is not None:
            H = np.frombuffer(b, '<u2', hn * hn, 32).reshape(hn, hn)
            G = np.frombuffer(b, 'u1', sn * sn, 32 + hn * hn * 2).reshape(sn, sn)
            D = np.frombuffer(b, 'u1', dn * dn, 32 + hn * hn * 2 + sn * sn).reshape(dn, dn)
            trees = cKDTree(T[:, [0, 2]]) if len(T) else None
            for a in lines:
                run, k = 0.0, 0
                for (ax, az), (bx, bz) in zip(a[:-1], a[1:]):
                    l = math.hypot(bx - ax, bz - az)
                    while l > 0 and k * 7 + 3 < run + l:
                        t = (k * 7 + 3 - run) / l + (h01(ax + k, az, 5) - 0.5) * 3 / max(l, 3)
                        k += 1
                        x, z = ax + (bx - ax) * t, az + (bz - az) * t
                        if not 0 <= t <= 1 or clump(x, z, 30, 131) > 0.42 or h01(x, z, 7) > 0.8:
                            continue
                        nx, nz = -(bz - az) / l, (bx - ax) / l
                        g = lambda u, v: G[min(sn - 1, max(0, int(v - z0))), min(sn - 1, max(0, int(u - x0)))]
                        out = [any(g(x + s * nx * m, z + s * nz * m) in (1, 2) for m in (1.5, 3, 4.5)) for s in (1, -1)]      # (a street, a pavement or a path on this side of it?)
                        if out[0] == out[1]:
                            continue
                        s, off = -1 if out[0] else 1, 1.2 + 0.9 * h01(x, z, 9)
                        x, z = x + s * nx * off, z + s * nz * off
                        i, j = int((x - x0) // CELL), int((z - z0) // CELL)
                        if not (2 < x - x0 < S - 2 and 2 < z - z0 < S - 2) or land[j, i] != HOME or len(wood.query_ball_point((x, z), 60)) < 3:
                            continue
                        if any(g(x + u, z + v) != GRASS for u in (-0.7, 0, 0.7) for v in (-0.7, 0, 0.7)):
                            continue
                        if D[min(dn - 1, int(round((z - z0) * 2))), min(dn - 1, int(round((x - x0) * 2)))] / 255 * 16 - 4 < 2:      # (m from the nearest wall)
                            continue
                        if trees is not None and trees.query((x, z))[0] < 2.5 or any(math.hypot(x - o[0], z - o[2]) < 2.5 for o in new):
                            continue
                        u, v = (x - x0) / 2, (z - z0) / 2
                        i, j = int(u), int(v)
                        u, v = u - i, v - j
                        y = (H[j, i] * (1 - u) * (1 - v) + H[j, i + 1] * u * (1 - v) + H[j + 1, i] * (1 - u) * v + H[j + 1, i + 1] * u * v) * 0.01 - 100
                        h = np.float32(3.0 + 1.7 * h01(x, z, 11))
                        new.append((x, y, z, h, h * np.float32(ADDED), LILAC))
                    run += l
            if new:
                T = np.vstack([T, np.array(new, np.float32)])
        tell['chestnuts'] += int((T[:, 5] == CHESTNUT).sum())
        tell['lilacs'] += int((T[:, 5] == LILAC).sum())
        tell['new'] += len(new)
        now = T.astype('<f4').tobytes()
        if now != was:
            tell['squares'] += 1
            head = bytearray(b[:at])
            struct.pack_into('<I', head, 20, len(T))
            open(f, 'wb').write(gzip.compress(bytes(head) + now + b[at + nt * 24:], 9, mtime=0))
    print('%d of the %d known chestnuts found;' % (hit, chest.n), '%(chestnuts)d chestnuts, %(lilacs)d lilacs (%(new)d of them new), %(squares)d squares written' % tell)


if __name__ == '__main__':
    known(*sys.argv[2:4]) if sys.argv[1:2] == ['--known'] else main()
