"""The houses of Tallinn's outer parts and the villages round it in their own wall colours, read off street photographs
(22 Dec 2026). The centre's were read before (public/data/tln/walls.json, tools/realism/colours.py), and many of the outer squares' (their own files in sv/); this is
the squares walls.json has nothing of, for the houses that pass did not see, for tools/tartu/houses.py alone (?city=tallinn&fin=1).

    python tools/tln/house-colours.py list /tmp/tl/images.jsonl       # every photo there since 2016: hours of small requests
    python tools/tln/house-colours.py /tmp/tl/images.jsonl /tmp/tl/col  # 4 processes

tools/realism/colours.py's way (the part of a wall over car and hedge height as a photo with a known pose sees it, its
dominant colour, photos of different days agreeing), as tools/fin/house-colours.py. Writes tools/tln/house-colours.json:
[x, z, colour] a house, x and z the middle of its box, the lightness spread over what painted walls really have (a dash
camera exposes for the sky). Photos (c) Mapillary contributors, CC BY-SA: only a colour a house is kept.
"""
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

os.environ['CITY'] = 'tallinn'
import numpy as np                                # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'realism'))
import world                                      # noqa: E402
import colours as C                               # noqa: E402

G = {}
HAVE = {tuple(int(v) for v in k.split('_')) for k in json.load(open(os.path.join(world.DATA, 'walls.json')))['sectors']}
SQUARES = [(x, z) for x, z, *_ in world.META['sector']['list'] if (x, z) not in HAVE and os.path.exists(os.path.join(world.DATA, 'sec', f'{x}_{z}.kvs'))]


def fetch_list(out_path):
    """Every photo of those squares with a pose, one a line as list_images.py writes them: small boxes, for a large one's answer
    is only part of what it holds."""
    import threading
    import list_images as L
    size, x0, z0 = world.S, world.G0, world.G0
    seen, lock, pending, done = set(), threading.Lock(), [0], threading.Event()
    out, pool = open(out_path, 'w'), ThreadPoolExecutor(24)

    def submit(*bb):
        with lock:
            pending[0] += 1
        pool.submit(fetch, *bb)

    def fetch(w, s, e, n):
        try:
            big = n - s > 0.003
            d = None if big else L.get(f'{L.API}/images?bbox={w:.6f},{s:.6f},{e:.6f},{n:.6f}&limit=2000&is_pano=false&start_captured_at=2016-01-01T00:00:00Z&fields={L.FIELDS}')
            if big or d is None or (len(d) >= 300 and n - s > 0.0005):
                mx, my = (w + e) / 2, (s + n) / 2
                for bb in ((w, s, mx, my), (mx, s, e, my), (w, my, mx, n), (mx, my, e, n)):
                    submit(*bb)
                return
            with lock:
                for q in d:
                    if q['id'] in seen or 'thumb_256_url' not in q or not q.get('computed_rotation'):
                        continue
                    seen.add(q['id'])
                    g = (q.get('computed_geometry') or q['geometry'])['coordinates']
                    out.write(json.dumps([q['id'], round(g[0], 7), round(g[1], 7), 'computed_geometry' in q, q.get('computed_compass_angle', q.get('compass_angle')), q.get('camera_type'),
                                          q.get('camera_parameters'), q.get('computed_rotation'), q.get('captured_at'), q.get('sequence'), q['thumb_256_url'], q.get('width'), q.get('height')]) + '\n')
        finally:
            with lock:
                pending[0] -= 1
                if not pending[0]:
                    done.set()

    for x, z in SQUARES:
        e0, n1 = C.E0 + x0 + x * size, C.N0 - z0 - z * size
        (a, b), (c, d) = L.TO_LL.transform(e0, n1 - size), L.TO_LL.transform(e0 + size, n1)
        submit(a, b, c, d)
    while not done.wait(30):
        print(len(seen), 'photos,', pending[0], 'boxes pending', flush=True)
    out.close()


def thinned(path, out):
    """Two million photos are far more than the houses need: of each spot of 8 m and each eighth of the compass the two latest of
    different drives."""
    best = {}
    for line in open(path):
        try: r = json.loads(line)
        except ValueError: continue                                          # (a line still being written)
        if not r[3] or not r[7] or not r[11]: continue
        k = (round(r[1] * 7000), round(r[2] * 14000), round((r[4] or 0) / 45) % 8)
        got = best.setdefault(k, [])
        t, q = r[8] or 0, r[9]
        same = next((g for g in got if g[1] == q), None)
        if same:
            if t <= same[0]: continue
            got.remove(same)
        got.append((t, q, line)); got.sort(key=lambda g: -g[0]); del got[2:]
    with open(out, 'w') as f:
        for got in best.values(): f.writelines(g[2] for g in got)
    return out


def picks(part):
    k, n = part
    B, im = G['B'], G['im']
    # (a strip of the city each, the walls round it kept for the sight lines)
    order = np.argsort([b['x0'] for b in B])
    mine = order[len(B) * k // n:len(B) * (k + 1) // n]
    x0, x1 = min(B[i]['x0'] for i in mine) - 60, max(B[i]['x1'] for i in mine) + 60
    isme = set(int(i) for i in mine)
    near = list(mine) + [i for i in range(len(B)) if i not in isme and B[i]['x1'] > x0 and B[i]['x0'] < x1]
    idx = np.flatnonzero((im['x'] > x0) & (im['x'] < x1))
    if not len(idx):
        return []
    sub = {q: (v[idx] if isinstance(v, np.ndarray) else [v[i] for i in idx]) for q, v in im.items()}
    got = C.select([B[i] for i in mine] + [dict(B[i], quiet=True) for i in near[len(mine):]], G['heights'], sub)
    return [(int(i), [(int(idx[a]), w, s) for a, w, s in ch]) for i, ch in zip(mine, got)]


def guess(part):
    k, n = part
    ids = [i for i in range(len(G['B'])) if G['P'][i]][k::n]
    e = C.estimate([G['B'][i] for i in ids], G['heights'], G['im'], [G['P'][i] for i in ids], G['thumbs'])
    return {ids[q]: v for q, v in e.items()}


def main():
    if sys.argv[1] == 'list':
        return fetch_list(sys.argv[2])
    images, work = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    G['B'], G['heights'] = [], {}
    for x, z in SQUARES:
        b, H = world.buildings(x, z)
        G['B'] += [q for q in b if q['area'] > 40]
        G['heights'][(x, z)] = H
    G['im'] = C.load_images(thinned(images, os.path.join(work, 'images.jsonl')))
    print(len(G['B']), 'houses', len(G['im']['id']), 'photos with a pose', flush=True)
    pp, n = os.path.join(work, 'picks.pkl'), 32
    if os.path.exists(pp):
        G['P'] = pickle.load(open(pp, 'rb'))
    else:
        P = [[] for _ in G['B']]
        with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
            for part in ex.map(picks, [(k, n) for k in range(n)]):
                for i, ch in part:
                    P[i] = ch
        pickle.dump(P, open(pp, 'wb'))
        G['P'] = P
    need = sorted({i for ch in G['P'] for i, _, _ in ch})
    print(sum(1 for ch in G['P'] if ch), 'houses seen,', len(need), 'photos wanted', flush=True)
    G['thumbs'] = os.path.join(work, 'thumbs')
    C.download(G['im'], need, G['thumbs'])
    est = {}
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        for e in ex.map(guess, [(k, 16) for k in range(16)]):
            est.update(e)
    print(len(est), 'houses with a colour', flush=True)
    ids = sorted(est)
    lab = np.array([est[i][0] for i in ids], float)
    lab[:, 0] = np.interp(lab[:, 0], np.percentile(lab[:, 0], [0, 5, 25, 50, 75, 95, 100]), [30, 40, 56, 67, 77, 88, 93])
    lab[:, 1:] *= 1.35
    rgb = C.to_rgb(lab)
    out = [[round((G['B'][i]['x0'] + G['B'][i]['x1']) / 2, 1), round((G['B'][i]['z0'] + G['B'][i]['z1']) / 2, 1), int(r) << 16 | int(g) << 8 | int(b)] for i, (r, g, b) in zip(ids, rgb)]
    json.dump(out, open(os.path.join(HERE, 'house-colours.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()
