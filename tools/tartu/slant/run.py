"""The real fronts of a city's new houses, read off the slanted air photographs into its slant.json.gz (frame.py OWN) for houses.py (23 Dec
2026; Martin, of Kvissentali: "the architecture ... is more funk style"). A cell of 300 m takes about half a minute and half a gigabyte
of tiles, which go as they get old.

    TT=/tmp/tt python3 tools/tartu/slant/run.py cells 0 3      (process 0 of 3; the cells with the most new houses first; those the file has are left)
    TT=/tmp/tt python3 tools/tartu/slant/run.py pack           (what the cells say, into the file)
    CITY=parnu TT=/tmp/pt python3 tools/tartu/slant/run.py cells 0 3 at=1200,3400      (another city; at= the one cell with that place in it, a try first)
    ... cells 0 3 every                                         (all houses of the cells, not only this century's: what a town with few street photographs has)

A house in the file: k its square, b its base (cm), x, z, its wall's and its second stuff's colour, and w: a wall's number in
walls_of, its length, its openings and its panels, each [from, to along the wall, foot, head over the sea], cm."""

import glob
import gzip
import io
import json
import os
import pickle
import sys
import time
import traceback
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
from photos import TMP, W
from read import read
from straight import walls_in

CELL, CELLS = 300, os.path.join(TMP, 'cells')
FILE = os.path.join(W.frame.OWN, 'slant.json.gz')


def new_houses(every=False):
    """The footprints of the houses of this century (ages.json.gz), or of every house, sheds apart."""
    ages = {} if every else {i: a for a, l in enumerate(json.load(gzip.open(os.path.join(W.frame.OWN, 'ages.json.gz')))) for i in l}
    out = []
    for q in W.frame.etak():
        if (every or ages.get(q['etak_id'], 0) > 2) and q['tyyp'] not in ('20', '30', '40') and len(q['ring']) > 3:
            p = Polygon(q['ring'])
            if p.area >= 40:
                out.append(p if p.is_valid else p.buffer(0))
    return out


def held():
    """The houses the file has already."""
    return json.load(gzip.open(FILE)) if os.path.exists(FILE) else []


def packed(p):
    d, pic, seen, cos, foot, top = p
    b = io.BytesIO()
    Image.fromarray(pic).save(b, 'JPEG', quality=92)
    return d, b.getvalue(), np.packbits(seen), pic.shape, cos, foot, top


def cells(me, of, at=None, every=False):
    G = new_houses(every)
    n = defaultdict(int)
    for p in G:
        n[(int(p.centroid.x // CELL), int(p.centroid.y // CELL))] += 1
    tree = STRtree(G)
    want = lambda h: any(G[i].distance(Point(h[3][0], h[3][2])) < 1 for i in tree.query(Point(h[3][0], h[3][2]).buffer(1)))
    known = Counter((int(h['x'] // CELL), int(h['z'] // CELL)) for h in held())
    os.makedirs(CELLS, exist_ok=True)
    for c in [tuple(int(v // CELL) for v in at)] if at else sorted((c for c in n if n[c] > 2), key=lambda c: -n[c])[me::of]:
        f, t = f'{CELLS}/{c[0]}_{c[1]}.pkl', time.time()
        if os.path.exists(f) or known[c] * 3 > n[c]:
            continue
        try:
            hs = walls_in((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL, CELL / 2, want)
            for h in hs:
                h.pop('q')
                for w in h['ws']:
                    w.pop('t', None)
                    w['pics'] = [packed(p) for p in w.get('pics', [])]
            pickle.dump(hs, open(f + '.t', 'wb'))
            os.replace(f + '.t', f)
            print(c, len(hs), 'houses', round(time.time() - t), 's', flush=True)
        except Exception:
            print(c, 'FAILED', traceback.format_exc()[-300:], flush=True)


def said(f):
    out = []
    cm = lambda o, foot: [round(o[0] * 100), round(o[1] * 100), round((o[2] + foot) * 100), round((o[3] + foot) * 100)]
    rgb = lambda v: None if v is None else [int(x) for x in v]
    for h, col, ws in read(f):
        W = [
            [q['j'], round(float(q['w']['L']), 2), [cm(o, q['foot']) for o in q['ops']] if q['ok'] else None, [cm(o, q['foot']) for o in q['pan']]]
            for q in ws
            if q['ok'] or len(q['pan'])
        ]
        if col or W:
            out.append(
                dict(
                    k=[int(v) for v in h['key']],
                    b=int(h['base']),
                    x=round(float(h['c'][0]), 1),
                    z=round(float(h['c'][2]), 1),
                    wall=rgb(col['wall']) if col else None,
                    second=rgb(col['second']) if col and col['f2'] > 0.045 else None,
                    w=W,
                )
            )
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'cells':
        at = next((a[3:].split(',') for a in sys.argv[4:] if a.startswith('at=')), None)
        cells(int(sys.argv[2]), int(sys.argv[3]), at and [float(v) for v in at], 'every' in sys.argv[4:])
    else:
        files = sorted(glob.glob(CELLS + '/*.pkl'))
        with ProcessPoolExecutor(3) as ex:
            A = [h for l in ex.map(said, files) for h in l]
        # (what an earlier run read stays, where this one has not looked again)
        name = lambda h: (*h['k'], h['b'], round(h['x']), round(h['z']))
        again = {name(h) for h in A}
        A += [h for h in held() if name(h) not in again]
        with open(FILE, 'wb') as f:
            f.write(gzip.compress(json.dumps(A, separators=(',', ':')).encode(), 9, mtime=0))
        print(len(files), 'cells', len(A), 'houses', sum(len(h['w']) for h in A), 'walls', os.path.getsize(FILE) // 1024, 'KB')
