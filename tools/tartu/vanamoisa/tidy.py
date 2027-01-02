"""What of today's map stands on the Vanamõisa ringrada, moved or cut back (README.md here): after every new bake of the east's squares,
or of its props, fences and roads. Can be run again.

 - the cycle path where the old straight lay (vectors.json: the piece on the course goes, the rest stays);
 - the ruin's wall across the track by the field road, cut back to its two ends;
 - arrow signs, lamps and posts within 1.5 m of the tarmac: a sign on it is left out (kind -1), one beside it moved out to 2.2 m;
 - fences and hedges within 1.2 m of the tarmac (public/data/green), a point at a time.

  python3 tools/tartu/vanamoisa/tidy.py [check]
"""
import gzip
import json
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

from common import DATA, lap, squares

CHECK = 'check' in sys.argv[1:]
RUIN = 7.0                                                           # metres kept free of the ruin's walls: cars run wide in Põvvatu kurv
P, W, N = lap()
TREE = cKDTree(P)


def out(q):
    """metres past the tarmac's edge, and the nearest metre of the lap"""
    d, i = TREE.query(q)
    return d - W[i], i


def dump(path, d):
    if not CHECK:
        open(path, 'w').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))


def cut_line(pts, far):
    """the runs of a line that lie over `far` metres off the tarmac, its points kept"""
    a = np.array(pts, float)
    runs, run = [], []
    for p, q in zip(a[:-1], a[1:]):
        m = max(1, int(np.hypot(*(q - p)) / 0.5))
        for k in range(m):
            e = p + (q - p) * k / m
            if out(e)[0] > far:
                if k == 0 or not run:
                    run.append(e)
                last = e
            elif run:
                if np.hypot(*(last - run[-1])) > 0.1:
                    run.append(last)
                runs.append(run)
                run = []
    if out(a[-1])[0] > far:
        run.append(a[-1])
    if run:
        runs.append(run)
    return [[[round(float(x), 1), round(float(z), 1)] for x, z in r] for r in runs if len(r) > 1 and sum(np.hypot(*(np.array(r[i + 1]) - r[i])) for i in range(len(r) - 1)) > 3]


def vectors():
    path = f'{DATA}/vectors.json'
    v = json.load(open(path))
    new = []
    for r in v['roads']:
        p = np.array(r['pts'], float)
        if r['type'] == 'Kergliiklustee' and p[:, 0].max() > 7380 and p[:, 0].min() < 7700 and p[:, 1].max() > 3300 and p[:, 1].min() < 3560:
            s = cut_line(r['pts'], 1.4 + r['w'] / 2)
            if s != [r['pts']] and out(p)[0].min() < 12:
                print('path', r['name'], r['pts'][0], '->', [(q[0], q[-1]) for q in s])
                if s:
                    r['pts'] = s[0]
                    new += [{**r, 'pts': q} for q in s[1:]]
                else:
                    r['pts'] = [r['pts'][0], r['pts'][0]]
    v['roads'] += new
    walls = []
    for w in v['walls']:
        a = np.array(w, float)
        if a[:, 0].max() > 7300 and a[:, 1].min() > 2950 and a[:, 1].max() < 4500:
            s = cut_line(w, RUIN)
            if s != [w] and min(out(a[i] + (a[i + 1] - a[i]) * t)[0] for i in range(len(a) - 1) for t in np.linspace(0, 1, 30)) < RUIN:
                print('wall', w, '->', s)
                walls += s
                continue
        walls.append(w)
    v['walls'] = walls
    dump(path, v)


def props():
    path = f'{DATA}/props.json'
    d = json.load(open(path))
    n = d['stride']
    for name in squares(P):
        s = d['sectors'].get(name)
        for k in range(0, len(s or []), n):
            if s[k] < 0:
                continue
            e, i = out(np.array(s[k + 1:k + 3]))
            if e > 1.5:
                continue
            q = np.array(s[k + 1:k + 3]) - P[i]
            if e < 0:
                print(f'{name} row {k // n}: kind {s[k]} on the track, left out')
                s[k] = -1
            else:
                to = P[i] + q / np.hypot(*q) * (W[i] + 2.2)
                print(f'{name} row {k // n}: kind {s[k]} moved {np.hypot(*(to - s[k + 1:k + 3])):.1f} m out')
                s[k + 1], s[k + 2] = round(float(to[0]), 1), round(float(to[1]), 1)
    dump(path, d)


def green():
    for name in squares(P):
        path = f'{DATA}/green/{name}.bin'
        try:
            r = gzip.decompress(open(path, 'rb').read())
        except FileNotFoundError:
            continue
        head, o, body, count, gone = r[:8], 8 + 25600, bytearray(), 0, 0
        cell = np.dtype([('x', '<i2'), ('z', '<i2'), ('h', 'u1')])
        for _ in range(struct.unpack_from('<H', r)[0]):
            x, z, n, kind, v = struct.unpack_from('<2iH2B', r, o)
            p = np.frombuffer(r, cell, n, o + 12)
            o += 12 + n * 5
            c = np.c_[x + np.cumsum(p['x'].astype(int)), z + np.cumsum(p['z'].astype(int))]
            ok = out(c / 100)[0] > 1.2
            gone += int((~ok).sum())
            for run in np.split(np.arange(n), np.nonzero(np.diff(ok))[0] + 1):
                if not ok[run[0]] or (len(run) < 2 and not ok.all()):
                    continue
                step = np.diff(c[run], axis=0, prepend=c[run[:1]])
                if ok.all():
                    step[0] = p['x'][0], p['z'][0]
                    first = (x, z)
                else:
                    first = tuple(int(t) for t in c[run[0]])
                body += struct.pack('<2iH2B', *first, len(run), kind, v) + b''.join(struct.pack('<2hB', int(a), int(b), int(e)) for (a, b), e in zip(step, p['h'][run]))
                count += 1
        if o != len(r):
            raise SystemExit(f'{path}: {len(r) - o} bytes not read')
        if gone:
            print(f'{name}: {gone} points of fences and hedges gone')
            if not CHECK:
                open(path, 'wb').write(gzip.compress(struct.pack('<H', count) + head[2:8] + r[8:8 + 25600] + bytes(body), 9, mtime=0))


vectors()
props()
green()
