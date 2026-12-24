"""The real fronts of a city's new houses, read off the slanted air photographs into its slant.json.gz (frame.py OWN) for houses.py (23 Dec
2026; Martin, of Kvissentali: "the architecture ... is more funk style"). The site lets
everybody ask about 240 things a minute (photos.py), so a cell of 300 m takes one to three minutes; its tiles go as they get old.

    TT=/tmp/tt python3 tools/tartu/slant/run.py cells 0 3      (process 0 of 3; the cells with the most new houses first; those the file has are left)
    TT=/tmp/tt python3 tools/tartu/slant/run.py pack           (what the cells say, into the file)
    CITY=parnu TT=/tmp/pt python3 tools/tartu/slant/run.py cells 0 3 at=1200,3400      (another city; at= the one cell with that place in it, a try first)
    ... cells 0 3 over=0                                        (lonely houses too: cells with more than so many new houses, 2 without it)
    ... cells 0 3 every                                         (all houses but those looks.txt has, the older ones from their two sunny sides: for a town with few street photographs)

A house in the file: k its square, b its base (cm), x, z, its wall's and its second stuff's colour, and w: a wall's number in
walls_of, its length, its openings and its panels, each [from, to along the wall, foot, head over the sea], cm; g: its gables' colour where
they are of another stuff than the walls."""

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
from read import PX, lab, read, sun
from straight import walls_in

CELL, CELLS = 300, os.path.join(TMP, 'cells')
FILE = os.path.join(W.frame.OWN, 'slant.json.gz')


def houses_of(every=False):
    """[(footprint, of this century)] of the houses of this century (ages.json.gz, or a sure year of the building register's,
    ehr.json.gz), or with `every` of all but those whose looks a street photograph has told already (looks.txt); sheds apart."""
    f, g = (os.path.join(W.frame.OWN, n) for n in ('ages.json.gz', 'ehr.json.gz'))
    ages = {i: a for a, l in enumerate(json.load(gzip.open(f))) for i in l}
    reg = json.load(gzip.open(g)) if os.path.exists(g) else {}
    told = [Point(*[float(v) for v in ln.split()[:2]]).buffer(1) for ln in open(W.frame.LOOKS) if every and ln[0] in '-0123456789']
    told = STRtree(told)
    here = {tuple(s) for s in W.frame.SQUARES}      # (the topographic data reaches further than the city's map)
    out = []
    for q in W.frame.etak():
        year = reg.get(str(q.get('ehr_gid')).split('-')[0], [0])[0]
        new = year > 2003 if year > 0 else ages.get(q['etak_id'], 0) > 2
        if (every or new) and q['tyyp'] not in ('30', '40') and (every or q['tyyp'] != '20') and len(q['ring']) > 3:
            p = Polygon(q['ring'])
            p = p if p.is_valid else p.buffer(0)
            if (int((p.centroid.x + 800) // 640), int((p.centroid.y + 800) // 640)) not in here:
                continue
            if p.area >= (90 if q['tyyp'] == '20' else 40) and not len(told.query(p, predicate='intersects')):
                out.append((p, new and q['tyyp'] != '20'))
    return out


def lit(F):
    """Of the photographs of a cell the two that show its walls in the sun: from the south, and from the west or the east."""
    side = [d for d, s in (('E', -1), ('W', 1)) if d in F and F[d][0] >= 0.4 and sun(F[d][3]['name'])[0] * s > 0.15]
    side = side or [d for d in 'EW' if d in F]
    return {'N' if 'N' in F and F['N'][0] >= 0.4 else 'S', max(side, key=lambda d: F[d][0]) if side else 'S'}


def held():
    """The houses the file has already."""
    return json.load(gzip.open(FILE)) if os.path.exists(FILE) else []


def packed(p):
    d, pic, seen, cos, foot, top = p
    b = io.BytesIO()
    Image.fromarray(pic).save(b, 'JPEG', quality=92)
    return d, b.getvalue(), np.packbits(seen), pic.shape, cos, foot, top


def cells(me, of, at=None, every=False, least=2):
    G, new = zip(*houses_of(every))
    n = defaultdict(int)
    for p in G:
        n[(int(p.centroid.x // CELL), int(p.centroid.y // CELL))] += 1
    tree = STRtree(G)
    at_ = lambda x, z: [i for i in tree.query(Point(x, z).buffer(1)) if G[i].distance(Point(x, z)) < 1]
    want = lambda h: len(at_(h[3][0], h[3][2])) > 0
    # (an old house from two sides, for its colours: its windows are its kind's, houses.py)
    ways = lambda h, F: 'NESW' if any(new[i] for i in at_(h['c'][0], h['c'][2])) else lit(F)
    known = Counter((int(h['x'] // CELL), int(h['z'] // CELL)) for h in held())
    os.makedirs(CELLS, exist_ok=True)
    for c in [tuple(int(v // CELL) for v in at)] if at else sorted((c for c in n if n[c] > (1 if every else least)), key=lambda c: -n[c])[me::of]:
        f, t = f'{CELLS}/{c[0]}_{c[1]}.pkl', time.time()
        if not at and (os.path.exists(f) or known[c] * 3 > n[c]):
            continue
        try:
            hs = walls_in((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL, CELL / 2, want, ways)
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


def most(A):
    """The colour most of a patch has (lab), and how much of it."""
    m = np.median(A, 0)
    for r in (30, 20, 16):
        d = np.linalg.norm((A - m) * [0.8, 1.2, 1.2], axis=1) < r
        m = np.median(A[d], 0) if d.any() else m
    return m, (np.linalg.norm((A - m) * [0.8, 1.2, 1.2], axis=1) < 16).mean()


def gable_of(ws, wall):
    """The colour of a house's gables where they are of another stuff than the walls under them (boards over brick or plaster, as on
    most private houses of 1955 to 1990), or None."""
    best = None
    for q in ws:
        y = [p[1] for p in q['w']['pts']]
        e = max(y[0], y[-1])
        if max(y) - e < 1.6 or q['green'] > 0.3:
            continue
        up = q['top'] - (np.arange(q['mask'].shape[0]) + 0.5) * PX
        m = q['s'] & q['m']                        # (its windows with it: a dark gable over a white wall reads as one big window)
        a, b = m & (up > e + 0.4)[:, None], m & ((up < e - 0.3) & (up > q['foot'] + 0.7))[:, None]
        if min(a.sum(), b.sum()) * PX * PX < 1.2:
            continue
        (ma, na), (mb, nb) = most(lab(q['even'][a])), most(lab(q['even'][b]))
        # (each mostly of one colour, and those two apart: no tree's shade, no window)
        if min(na, nb) < 0.45 or np.linalg.norm((ma - mb) * [0.8, 1.2, 1.2]) < 18:
            continue
        s = a.sum() * (3 if q['lit'] > 0.12 else 1)
        if best is None or s > best[0]:
            of = lambda P, m: np.median(P[np.linalg.norm((lab(P) - m) * [0.8, 1.2, 1.2], axis=1) < 14], 0)
            g, u = of(q['even'][a], ma), of(q['even'][b], mb)
            if np.linalg.norm((lab(u) - lab(wall)) * [0.8, 1.2, 1.2]) > 14:      # (a wall in the shade: by what its own lower half is in truth)
                g = np.clip(wall * np.clip(g / np.maximum(u, 1), 0.1, 1.2), 0, 255) if u.max() > 45 and g.sum() < u.sum() else None
            # (near black, or blue in the shade: that is no paint)
            if g is None or lab(g)[0] < 14 or q['lit'] <= 0.12 and g[2] > g[0] * 1.08:
                continue
            if np.linalg.norm((lab(g) - lab(wall)) * [0.8, 1.2, 1.2]) > 17:
                best = (s, g)
    return best and best[1]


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
        g = gable_of(ws, col['wall']) if col else None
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
                    **({} if g is None else dict(g=rgb(g))),
                )
            )
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'cells':
        at = next((a[3:].split(',') for a in sys.argv[4:] if a.startswith('at=')), None)
        least = next((int(a[5:]) for a in sys.argv[4:] if a.startswith('over=')), 2)
        cells(int(sys.argv[2]), int(sys.argv[3]), at and [float(v) for v in at], 'every' in sys.argv[4:], least)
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
