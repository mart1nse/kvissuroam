"""Trees of the laser's list that stand where none can, off Tapa's map: on the school's pitch and its running track, on four streets' tarmac (a crown
over the road read as a stem in it) and what is named in OFF. The list and the field of distances the cars meet are both written again, the
field only where the tree was the nearest thing.

    python3 tools/tapa/trees_off.py           (after a bake of the squares or tools/attach/laser_trees.py; a second run changes nothing)
"""
import gzip
import json
import math
import os
import struct

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.join(HERE, '../../public/data/tln')
OFF = [(16051.7, 2940.5, 1.5), (16052.0, 2566.8, 1.5), (16052.2, 2571.8, 1.5), (16439.8, 4065.8, 1.5)]      # x, z, within m


def on_pitch(x, z):
    """The stadium's ground with its lanes (tools/tapa/blender/town.py, staadion: the same frame)."""
    a, b = (x - 15274.5) * 0.8080 - (z - 2761.5) * 0.5892, (x - 15274.5) * 0.5892 + (z - 2761.5) * 0.8080
    past = np.maximum(np.maximum(a - 33.0, -28.0 - a), 0.0)
    return (np.hypot(past, b - 0.6) < 28.5) | ((np.abs(a - 5) < 61) & (b > 22.5) & (b < 29)) | ((np.abs(a - 3) < 49) & (b < -21) & (b > -29))


def stem(h):
    return np.clip(0.035 * h, 0.14, 0.45)


def main():
    meta = json.load(open(os.path.join(CITY, 'meta.json')))
    size, g0 = meta['sector']['size'], meta['sector']['grid0']
    HN, SN, DN = meta['height']['n'], meta['surface']['n'], meta['sdf']['n']
    dmin, span = meta['sdf']['min'], meta['sdf']['max'] - meta['sdf']['min']
    res, top = size / (DN - 1), meta['sdf']['max']
    spots = OFF + [(15274.5, 2761.5, 80.0)]
    keys = {(int((x + a - g0) // size), int((z + e - g0) // size)) for x, z, r in spots for a in (-r - top - 1, 0, r + top + 1) for e in (-r - top - 1, 0, r + top + 1)}
    S = {}
    for k in sorted(keys):
        p = os.path.join(CITY, 'sec', f'{k[0]}_{k[1]}.kvs')
        if not os.path.exists(p):
            continue
        b = gzip.open(p).read()
        h = list(struct.unpack('<4s7I', b[:32]))
        o = 32 + HN * HN * 2 + SN * SN
        t0 = o + DN * DN + h[4] * 15
        S[k] = dict(p=p, b=b, h=h, o=o, t0=t0, d=np.frombuffer(b, 'u1', DN * DN, o).reshape(DN, DN).copy(), t=np.frombuffer(b, '<f4', h[5] * 6, t0).reshape(-1, 6))
    gone, kept = [], []
    for q in S.values():
        x, z = q['t'][:, 0], q['t'][:, 2]
        m = on_pitch(x, z)
        for a, e, r in OFF:
            m |= np.hypot(x - a, z - e) < r
        gone.append(q['t'][m])
        kept.append(q['t'][~m])
        q['m'] = m
    gone, kept = np.concatenate(gone), np.concatenate(kept)
    print(len(gone), 'trees off:', ', '.join(f'({t[0]:.1f}, {t[2]:.1f}) {t[3]:.0f} m' for t in gone[:30]))
    if not len(gone):
        return
    for k, q in S.items():
        ox, oz = g0 + k[0] * size, g0 + k[1] * size
        d = dmin + q['d'] / 255 * span
        near = [t for t in gone if ox - top - 1 < t[0] < ox + size + top + 1 and oz - top - 1 < t[2] < oz + size + top + 1]
        for i, t in enumerate(near):
            lx, lz, rad = (t[0] - ox) / res, (t[2] - oz) / res, float(stem(t[3]))
            R = int(top / res) + 2
            W = 2 * R                                            # (what else is near: looked for twice as far out)
            ca, cb, ra, rb = max(int(lx) - W, 0), min(int(lx) + W + 2, DN), max(int(lz) - W, 0), min(int(lz) + W + 2, DN)
            if ca >= cb or ra >= rb:
                continue
            gx, gz = ox + np.arange(ca, cb) * res, oz + np.arange(ra, rb) * res
            X, Z = np.meshgrid(gx, gz)
            mine = np.hypot(X - t[0], Z - t[2]) - rad
            old = d[ra:rb, ca:cb]
            others = kept[(np.abs(kept[:, 0] - t[0]) < 4 * top) & (np.abs(kept[:, 2] - t[2]) < 4 * top)]
            free = np.full(old.shape, float(top))
            for a in np.concatenate([others, np.array(near[i + 1:]).reshape(-1, 6)]):
                free = np.minimum(free, np.hypot(X - a[0], Z - a[2]) - float(stem(a[3])))
            walls = (old < 0.3) & (free > 0.6) & (mine > 0.6)       # (what is solid and no tree's stem)
            if walls.any():
                free = np.minimum(free, ndimage.distance_transform_edt(~walls) * res)
            it = (np.abs(old - mine) < 0.45) & (mine < top)          # (where this stem was the nearest thing; the bakes drew stems on the 0.5 m grid)
            old[it] = np.maximum(old[it], np.minimum(free[it], top))
            d[ra:rb, ca:cb] = old
        new = np.clip(np.round((d - dmin) / span * 255), 0, 255).astype('u1')
        new = np.where(np.abs(new.astype(int) - q['d']) > 1, new, q['d'])
        t = q['t'][~q['m']]
        h = q['h']
        rest = q['b'][q['t0'] + h[5] * 24:]
        h[5] = len(t)
        data = struct.pack('<4s7I', *h) + q['b'][32:q['o']] + new.tobytes() + q['b'][q['o'] + DN * DN:q['t0']] + t.astype('<f4').tobytes() + rest
        if data != q['b']:
            open(q['p'], 'wb').write(gzip.compress(data, 9, mtime=0))
            print(k, 'trees', len(q['t']), '->', len(t), 'cells', int((new != q['d']).sum()))


if __name__ == '__main__':
    main()
