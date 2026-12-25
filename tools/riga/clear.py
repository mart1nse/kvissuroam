"""What stands in a street's roadway, or comes up through a bridge, taken out of Riga's map squares.

    python3 -I tools/riga/clear.py [all] [look]     (30 s, all: 2 min; after `ends.py write`; again after bake.py, treekinds.py or roofs.py have written squares)

The trees are the laser's of 2015 to 2018 and stand in streets built since (Malu iela, Zemgala gatve's new end, the yards by Tornakalns), and crowns come up through
bridges that are newer or wider than they were; a car stops at a stem that nobody expects on the tarmac. And three houses of the register lie under or in a bridge's
ramp (GONE: the rain water's pumping stations by Akmens tilts, a hut by J. Cakstes gatve) and came up through its roadway. Here a tree goes whose stem stands on a street
(service ways: within a metre of the middle) near a bridge (NEAR; `all`: anywhere), or whose top reaches a bridge over it; every tree left stands on the ground as it is
now (lower.py moved it), and what stops a car (sec/'s field) is worked out again for a square that lost something. The race track's five squares are left alone.
"""
import gzip
import json
import os
import pickle
import struct
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402

NEAR = 70.0                                                # m from a bridge
GONE = {'01000492026001', '01000492026002', 'o45873'}      # houses.pkl `key`
PATHS = ('Rada', 'Kergliiklustee')
LAYOUT = (0, 6), (6, 3), (9, 3), (12, 1), (13, 2)              # (a square's walls, list after list: place, normal, colour, kind, base; bytes a corner)
TRACK = {(12, -3), (12, -2), (13, -3), (13, -2), (13, -1)}


def spans(decks):
    """[(piece of a bridge, its lowest height there)]"""
    out = []
    for d in decks:
        P = np.array([[p[0], p[1], min(p[2:])] for p in d['pts']])
        W = d.get('ws') or [d['hw']] * len(P)
        for a, b, w, v in zip(P, P[1:], W, W[1:]):
            t = (b - a)[:2]
            n = np.array([-t[1], t[0]]) / max(np.hypot(*t), 1e-6)
            out.append((shapely.Polygon([a[:2] + n * w, b[:2] + n * v, b[:2] - n * v, a[:2] - n * w]), min(a[2], b[2])))
    return out


def main(all_, look):
    import bake
    V = json.load(open(f'{C.OUT}/vectors.json'))
    G = U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r'))
    S = spans(V['decks'])
    ST, SY = shapely.STRtree([g for g, _ in S]), np.array([y for _, y in S])
    area = shapely.union_all([g for g, _ in S]).buffer(NEAR)
    shapely.prepare(area)
    R = [(shapely.LineString([p[:2] for p in r['pts']]), 1.0 if r['type'] == 'Muu tee' else max(r['w'] / 2 - 0.2, 1.0)) for r in V['roads'] if r['type'] not in PATHS and len(r['pts']) > 1]
    RT = shapely.STRtree([g.buffer(w, cap_style='flat') for g, w in R])
    H = pickle.load(open(C.work('houses.pkl'), 'rb'))
    HT = shapely.STRtree([h['g'] for h in H])
    lost = set(json.load(open(C.work('nothere.json')))) | GONE
    mine = {(int((h['g'].centroid.x + 800) // 640), int((h['g'].centroid.y + 800) // 640), round(h['low'] * 100)): h['g'].centroid for h in H if h['key'] in GONE}
    out = C.drivable()
    n = dict(street=0, bridge=0, moved=0, walls=0, squares=0)
    for sx, sz in C.squares():
        f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
        if (sx, sz) in TRACK or not os.path.exists(f) or not all_ and not area.intersects(C.box(sx, sz)):
            continue
        d = gzip.open(f).read()
        hn, sn, nd, nv, nt = struct.unpack('<5I', d[4:24])
        o = 32 + hn * hn * 2 + sn * sn
        v0, t0 = o + nd * nd, o + nd * nd + nv * 15
        T = np.frombuffer(d, '<f4', nt * 6, t0).reshape(-1, 6).copy()
        p = shapely.points(T[:, 0], T[:, 2])
        off = np.zeros(nt, bool)
        off[np.unique(RT.query(p, predicate='intersects')[0])] = True
        if not all_:
            off &= shapely.contains(area, p)
        n['street'] += int(off.sum())
        i, j = ST.query(p, predicate='intersects')
        up = np.zeros(nt, bool)
        up[i[T[i, 1] + T[i, 3] > SY[j] - 0.6]] = True
        n['bridge'] += int((up & ~off).sum())
        off |= up
        y = G.at(T[:, [0, 2]]).astype('float32') if nt else np.zeros(0, 'float32')
        sunk = ~off & (np.abs(y - T[:, 1]) > 0.25)
        n['moved'] += int(sunk.sum())
        T[sunk, 1] = y[sunk]
        # the walls of the houses that are not there: three corners each, known by the height they stand on
        keep = np.ones(nv, bool)
        q, base = np.frombuffer(d, '<i2', nv * 3, v0).reshape(-1, 3), np.frombuffer(d, '<i2', nv, v0 + nv * 13)
        for (a, b, low), c in mine.items():
            if (a, b) == (sx, sz):
                x, z = q[:, 0] / 20 - 800 + 640 * sx, q[:, 2] / 20 - 800 + 640 * sz
                m = (np.abs(base - low) < 3) & (np.hypot(x - c.x, z - c.y) < 12)
                keep[(m.reshape(-1, 3).all(1)).repeat(3)] = False
        n['walls'] += int((~keep).sum() // 3)
        field = d[o:v0]
        wide = C.box(sx, sz, 40)
        hs = [H[k] for k in HT.query(wide, predicate='intersects')]
        if off.any() or any(h['key'] in GONE for h in hs):
            field = bake.walls_near(sx, sz, [h['g'] for h in hs if not h.get('open') and h['key'] not in lost], T[~off][:, [0, 2, 3]], out).tobytes()
        elif not sunk.any():
            continue
        n['squares'] += 1
        if look:
            old = np.frombuffer(d, 'u1', nd * nd, o).astype(int).reshape(nd, nd)
            new = np.frombuffer(field, 'u1').astype(int).reshape(nd, nd)
            w = np.argwhere(new < old - 3)                 # (nearer to something than it was: somebody else has let a car through there)
            print(sx, sz, int(off.sum()), 'trees,', int(sunk.sum()), 'moved,', len(w), 'points nearer', [(round(-800 + 640 * sx + c / 2), round(-800 + 640 * sz + r / 2)) for r, c in w[::max(1, len(w) // 4)][:4]])
            continue
        parts = [np.frombuffer(d, 'u1', nv * k, v0 + nv * at).reshape(nv, k)[keep].tobytes() for at, k in LAYOUT]
        head = bytearray(d[:32])
        struct.pack_into('<2I', head, 16, int(keep.sum()), int((~off).sum()))
        open(f + '.new', 'wb').write(gzip.compress(bytes(head) + d[32:o] + field + b''.join(parts) + T[~off].astype('<f4').tobytes() + d[t0 + nt * 24:], 6, mtime=0))
        os.replace(f + '.new', f)
    print(n['street'], 'trees out of roadways,', n['bridge'], 'that came up through a bridge,', n['walls'], 'triangles of', len(GONE), 'houses in a ramp;', n['moved'], 'trees put on the ground;', n['squares'], 'squares written' if not look else 'squares')


if __name__ == '__main__':
    main('all' in sys.argv, 'look' in sys.argv)
