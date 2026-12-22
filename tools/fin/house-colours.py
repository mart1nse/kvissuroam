"""Hämeenlinna's houses in their own wall colours, read off street photographs (22 Dec 2026).

    CITY=hameenlinna python tools/realism/list_images.py /tmp/fin/images.jsonl          # every photo of the town, once
    python tools/fin/house-colours.py /tmp/fin/images.jsonl /tmp/fin/col                # some 6 minutes, 4 processes
    python tools/fin/houses.py 4                                                        # which paints the walls with them

tools/realism/colours.py's way (the part of a wall over car and hedge height as a photo with a known pose sees it, its
dominant colour, photos of different days agreeing), on the plain boxes of the bake (FIN_BOXES, a folder with meta.json
and sec/ as bake.py writes them). Writes tools/fin/house-colours.json: [x, z, L, a, b] a house, spread over the
lightness painted walls really have (a dash camera exposes for the sky). Photos (c) Mapillary contributors, CC BY-SA:
only a colour a house is kept.
"""
import json
import math
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ['CITY'] = 'hameenlinna'
import numpy as np                                # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
import world                                      # noqa: E402
world.DATA = os.environ.get('FIN_BOXES', '/tmp/fin/boxes')
import colours as C                               # noqa: E402

G = {}


def picks(part):
    k, n = part
    B, heights, im = G['B'], G['heights'], G['im']
    # (a strip of the town each, the walls round it kept for the sight lines)
    order = np.argsort([b['x0'] for b in B])
    mine = order[len(B) * k // n:len(B) * (k + 1) // n]
    x0, x1 = min(B[i]['x0'] for i in mine) - 60, max(B[i]['x1'] for i in mine) + 60
    isme = set(int(i) for i in mine)
    near = list(mine) + [i for i in range(len(B)) if i not in isme and B[i]['x1'] > x0 and B[i]['x0'] < x1]
    keep = (im['x'] > x0) & (im['x'] < x1)
    idx = np.flatnonzero(keep)
    sub = {q: (v[idx] if isinstance(v, np.ndarray) else [v[i] for i in idx]) for q, v in im.items()}
    got = C.select([B[i] for i in mine] + [dict(B[i], quiet=True) for i in near[len(mine):]], heights, sub)
    return [(int(i), [(int(idx[a]), w, s) for a, w, s in ch]) for i, ch in zip(mine, got)]


def guess(part):
    k, n = part
    ids = [i for i in range(len(G['B'])) if G['P'][i]][k::n]
    e = C.estimate([G['B'][i] for i in ids], G['heights'], G['im'], [G['P'][i] for i in ids], G['thumbs'])
    return {ids[q]: v for q, v in e.items()}


def main():
    images, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    G['B'], G['heights'] = world.all_buildings()
    G['im'] = C.load_images(images)
    print(len(G['B']), 'houses', len(G['im']['id']), 'photos with a pose', flush=True)
    pp, n = os.path.join(work, 'picks.pkl'), 12
    if os.path.exists(pp):
        G['P'] = pickle.load(open(pp, 'rb'))
    else:
        P = [[] for _ in G['B']]
        with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
            for l in ex.map(picks, [(k, n) for k in range(n)]):
                for i, ch in l:
                    P[i] = ch
        pickle.dump(P, open(pp, 'wb'))
        G['P'] = P
    need = sorted({i for ch in G['P'] for i, _, _ in ch})
    print(sum(1 for ch in G['P'] if ch), 'houses seen,', len(need), 'photos wanted', flush=True)
    G['thumbs'] = os.path.join(work, 'thumbs')
    C.download(G['im'], need, G['thumbs'])
    est = {}
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        for e in ex.map(guess, [(k, 8) for k in range(8)]):
            est.update(e)
    print(len(est), 'houses with a colour', flush=True)
    lab = {i: np.array(v[0], float) for i, v in est.items()}
    Ls = np.array([v[0] for v in lab.values()])
    src, dst = np.percentile(Ls, [0, 5, 25, 50, 75, 95, 100]), [30, 40, 56, 67, 77, 88, 93]
    out = []
    for i in sorted(lab):
        b, v = G['B'][i], lab[i]
        out.append([round((b['x0'] + b['x1']) / 2, 1), round((b['z0'] + b['z1']) / 2, 1), round(float(np.interp(v[0], src, dst)), 1), round(float(v[1]) * 1.35, 1), round(float(v[2]) * 1.35, 1)])
    json.dump(out, open(os.path.join(HERE, 'house-colours.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()
