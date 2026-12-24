"""The colours of Tartu's walls as street photographs show them, house by house, for the houses nobody has looked at one by one
(22 Dec 2026, Martin: "feel free to tackle all the rest of the city too").

    python3 tools/tartu/seen.py <images.jsonl> <workdir>        # ten minutes; images.jsonl: tools/realism/list_images.py

The photographs (Mapillary contributors, CC BY-SA, 256 px each) are fetched into the work folder and never go into the build;
which of them sees which wall and the colour that fills it are tools/realism/colours.py's. Writes the city's seen.json (frame.py: tools/tartu, tools/hel ...): by
square the house's base (cm), its middle in the square (dm), 0xRRGGBB, for tools/tartu/houses.py."""
import json
import os
import pickle
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
import colours                                                    # noqa: E402
sys.path.insert(0, HERE)
import frame                                                      # noqa: E402
import world                                                      # noqa: E402

G = {}


def seen(at):
    """The houses of a part of the town: which photographs see them (the others' walls stand in the way)."""
    B = [b if at <= i < at + 1500 else dict(b, quiet=True) for i, b in G['near'](at)]
    return at, colours.select(B, G['heights'], G['im'])


def main():
    images, work = sys.argv[1:3]
    os.makedirs(work, exist_ok=True)
    B, heights = world.all_buildings()
    im = colours.load_images(images)
    # (a city photographed in its middle alone, as Helsinki: only the houses some photograph may see)
    from scipy.spatial import cKDTree
    d = cKDTree(np.c_[im['x'], im['z']]).query([[(b['x0'] + b['x1']) / 2, (b['z0'] + b['z1']) / 2] for b in B], distance_upper_bound=140)[0]
    B = [b for b, far in zip(B, np.isinf(d)) if not far]
    print(len(B), 'houses,', len(im['id']), 'photographs with a pose', flush=True)
    # side by side: lots of neighbours, west to east in bands, each with the walls round it
    S, G0 = colours.S, colours.G0
    c = np.array([[(b['x0'] + b['x1']) / 2, (b['z0'] + b['z1']) / 2] for b in B])
    order = np.lexsort((c[:, 0], np.floor(c[:, 1] / 900)))
    B, c = [B[i] for i in order], c[order]

    def near(at):
        q = c[at:at + 1500]
        lo, hi = q.min(0) - 90, q.max(0) + 90
        k = np.flatnonzero(((c > lo) & (c < hi)).all(1))
        return [(int(i), B[i]) for i in k]
    G.update(near=near, heights=heights, im=im)
    picks = [[] for _ in B]
    with Pool(int(os.environ.get("N", 4))) as pool:
        for at, p in pool.imap_unordered(seen, range(0, len(B), 1500)):
            for (i, _), q in zip(near(at), p):
                if at <= i < at + 1500:
                    picks[i] = q
            print('looked', at, sum(1 for q in picks if q), flush=True)
    need = sorted({i for ch in picks for i, _, _ in ch})
    print(sum(1 for ch in picks if ch), 'houses a photograph sees,', len(need), 'photographs', flush=True)
    colours.download(im, need, os.path.join(work, 'thumbs'))
    est = colours.estimate(B, heights, im, picks, os.path.join(work, 'thumbs'))
    out = {}
    for i, (lab, w, n) in est.items():
        b = B[i]
        r, g, u = (int(v) for v in colours.to_rgb(np.array([lab]))[0])
        out.setdefault(f"{b['sx']}_{b['sz']}", []).extend([int(b['bq']), int(round(b['cx'] * 10)), int(round(b['cz'] * 10)), r << 16 | g << 8 | u])
    json.dump(out, open(getattr(frame, 'SEEN', os.path.join(HERE, 'seen.json')), 'w'), separators=(',', ':'))
    pickle.dump(est, open(os.path.join(work, 'est.pkl'), 'wb'))
    print(len(est), 'walls with a colour')


if __name__ == '__main__':
    main()
