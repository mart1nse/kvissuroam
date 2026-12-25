"""Pavement and kerbs taken out of places in a city's written files (public/data/{hel,tln}/pave, tools/tln/pave.py says what is in one), where the ground was made anew
after the tool that wrote them: a tunnel's mouth and the street before it (tunnels.py). What is left ends there level with the road.

    cut(folder, [polygons in the map's metres])  -> how many squares were written
"""
import math
import os
import struct

import numpy as np
import shapely

S, G0, T = 640, -800, 160


def read(b, o):
    """A tile's record: (its own numbers, the grid of what the ground keeps, pavements, kerb lines, ramps, guides, where the next begins)."""
    tx, tz, nw, nk, nr, ng, size = struct.unpack_from('<BBHHHHI', b, o)
    end, o = o + 14 + size, o + 14
    keep, o = b[o:o + 1682], o + 1682

    def points(n):
        nonlocal o
        q = np.frombuffer(b, '<i2', n * 2, o).reshape(-1, 2) / 100.0
        o += n * 4
        return q

    def flags(n):
        nonlocal o
        q = np.frombuffer(b, 'u1', n, o)
        o += n + (n & 1)
        return q
    walks, kerbs = [], []
    for _ in range(nw):
        kind, shade, n = struct.unpack_from('<BBH', b, o)
        o += 4
        rings = []
        for _ in range(n):
            m, = struct.unpack_from('<H', b, o)
            o += 2
            p = points(m)
            rings.append((p, flags(m)))
        walks.append((kind, shade, rings))
    for _ in range(nk):
        m, e = struct.unpack_from('<HB', b, o)
        o += 4
        p = points(m)
        kerbs.append((p, flags(m), e))
    ramps, guides = points(nr * 2).reshape(-1, 4), points(ng * 2).reshape(-1, 4)
    assert o == end, 'a tile read wrong'
    return (tx, tz), keep, walks, kerbs, ramps, guides, end


def pack(at, keep, walks, kerbs, ramps, guides):
    cm = lambda p: np.clip(np.round(np.asarray(p).reshape(-1, 2) * 100), -32768, 32767).astype('<i2').tobytes()
    odd = lambda n: b'\0' if n % 2 else b''
    b = keep
    for kind, shade, rings in walks:
        b += struct.pack('<BBH', kind, shade, len(rings))
        for p, f in rings:
            b += struct.pack('<H', len(p)) + cm(p) + f.astype('u1').tobytes() + odd(len(p))
    for p, f, e in kerbs:
        b += struct.pack('<HBB', len(p), e, 0) + cm(p) + f.astype('u1').tobytes() + odd(len(p))
    b += cm(ramps) + cm(guides)
    return struct.pack('<BBHHHHI', *at, len(walks), len(kerbs), len(ramps), len(guides), len(b)) + b


def area2(p):
    q = np.roll(p, -1, 0)
    return float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum())


def less(rings, out):
    """A pavement without a shape: [rings with their edges' kinds], and the new edges, level with the road."""
    old = np.concatenate([np.concatenate([p, np.roll(p, -1, 0)], 1) for p, _ in rings])
    kinds, sign = np.concatenate([f for _, f in rings]), np.sign(area2(rings[0][0]))
    g = shapely.make_valid(shapely.Polygon(rings[0][0], [p for p, _ in rings[1:]])).difference(out)
    tree = shapely.STRtree(shapely.linestrings(old.reshape(-1, 2, 2)))
    got, new = [], []
    for q in shapely.get_parts(g):
        if q.geom_type != 'Polygon' or q.area < 0.4 or q.buffer(-0.12).is_empty:
            continue
        rs = []
        for k, r in enumerate([q.exterior, *q.interiors]):
            p = np.round(np.asarray(r.coords)[:-1] * 100) / 100
            p = p[np.hypot(*(p - np.roll(p, 1, 0)).T) > 0.005]
            if len(p) < 3:
                continue
            if np.sign(area2(p)) != (sign if k == 0 else -sign):
                p = p[::-1]
            e = np.roll(p, -1, 0)
            i, d = tree.query_nearest(shapely.points((p + e) / 2), return_distance=True, all_matches=False)
            f = np.where(d < 0.03, kinds[i[1]], 0).astype('u1')
            new += [(*a, *b) for a, b, far in zip(p, e, d) if far >= 0.03]
            rs.append((p, f))
        if rs:
            got.append(rs)
    return got, new


def cut(folder, shapes):
    U = shapely.union_all(shapes)
    n = 0
    for k in sorted({(math.floor((x - G0) / S), math.floor((z - G0) / S)) for g in shapes for x in (g.bounds[0], g.bounds[2]) for z in (g.bounds[1], g.bounds[3])}):
        path = os.path.join(folder, f'{k[0]}_{k[1]}.bin')
        if not os.path.exists(path):
            continue
        b = open(path, 'rb').read()
        m, o = struct.unpack_from('<H', b)[0], 4
        for _ in range(m):
            o += 2 + 4 * struct.unpack_from('<H', b, o)[0]
        nt, = struct.unpack_from('<H', b, o)
        o += 2
        head, tiles, moved = b[:o], [], False
        for _ in range(nt):
            at, keep, walks, kerbs, ramps, guides, end = read(b, o)
            x0, z0 = G0 + k[0] * S + at[0] * T, G0 + k[1] * S + at[1] * T
            out = shapely.transform(U.intersection(shapely.box(x0 - 1, z0 - 1, x0 + T + 1, z0 + T + 1)), lambda q: q - [x0, z0])
            if out.is_empty:
                tiles.append(b[o:end])
                o = end
                continue
            W, K, R = [], [], [tuple(r) for r in ramps]
            for kind, shade, rings in walks:
                if not shapely.make_valid(shapely.Polygon(rings[0][0])).intersects(out):
                    W.append((kind, shade, rings))
                    continue
                got, new = less(rings, out)
                W += [(kind, shade, rs) for rs in got]
                R += new
            for p, f, e in kerbs:
                ln = shapely.LineString(p)
                if not ln.intersects(out):
                    K.append((p, f, e))
                    continue
                for q in shapely.get_parts(ln.difference(out)):
                    c = np.round(np.asarray(q.coords) * 100) / 100
                    if q.length < 0.3:
                        continue
                    near = np.abs(c[:, None] - p[None]).sum(-1)
                    a, z = near[0].min() < 0.02 and near[0].argmin() == 0, near[-1].min() < 0.02 and near[-1].argmin() == len(p) - 1
                    K.append((c, f[near.argmin(1)], (e & 1 if a else 1) | (e & 2 if z else 2)))
            tiles.append(pack(at, keep, W, K, np.array(R).reshape(-1, 4), guides))
            moved = True
            o = end
        assert o == len(b)
        if moved:
            open(path, 'wb').write(head + b''.join(tiles))
            n += 1
    return n


if __name__ == '__main__':                                 # (reads and packs every file again: the same bytes)
    import sys
    for f in sorted(os.listdir(sys.argv[1])):
        b = open(os.path.join(sys.argv[1], f), 'rb').read()
        m, o = struct.unpack_from('<H', b)[0], 4
        for _ in range(m):
            o += 2 + 4 * struct.unpack_from('<H', b, o)[0]
        nt, = struct.unpack_from('<H', b, o)
        o += 2
        for _ in range(nt):
            *t, end = read(b, o)
            assert pack(*t) == b[o:end], f
            o = end
    print('all read and packed the same')
